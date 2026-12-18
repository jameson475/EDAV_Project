"""Seasonally adjusted (difference-in-differences) estimates of the congestion-pricing effect.

For each day we compare CBD trips with outer-borough trips (outer = control group).
For each season (2023-24 = no policy, 2024-25 = policy) we take the change in that
CBD-vs-outer gap from the "before" window (Nov 1 - Dec 19) to the "after" window
(Jan 6 - Feb 28). The policy effect is the 2024-25 change minus the 2023-24 change,
so the normal holiday-to-winter seasonal swing cancels out.

Estimated by OLS on daily data:  y = season + after + season:after + day-of-week,
where y is the daily CBD-vs-outer gap. The season:after coefficient is the effect.
Newey-West (HAC, 7 lags) standard errors allow for correlation between nearby days.
Thanksgiving week (Wed-Sun) is dropped in both seasons.

Outputs:
  output/estimates.csv             main results (slides 3-4)
  output/estimates_robustness.csv  the same model on other samples and windows:
    - after window Jan 6-31 or Feb 1-28 only (Lyft credited riders the fee until Jan 31, 2025)
    - Uber only / Lyft only        (needs daily_by_group_company.csv from 01_aggregate.py)
    - outer group without JFK/LGA  (needs daily_by_group_noairport.csv from 01_aggregate.py)
    - spillover check: outer-borough trips, fares and waits on their own (not relative to the CBD),
      2024-25 change minus 2023-24 change. If the fee pushed drivers or riders into the outer
      boroughs, these would move.
"""
import pathlib
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

root = pathlib.Path(__file__).resolve().parents[1]
out = root / "output"

# measure -> (label, unit, is_log)
MAIN = {
    "trips": ("Trips (CBD vs outer)", "%", True),
    "fare_per_trip": ("Base fare per trip (CBD vs outer)", "%", True),
    "pay_per_trip": ("Driver pay per trip (CBD vs outer)", "%", True),
    "wait_gap": ("Median wait gap, CBD minus outer", "min", False),
    "pay_share_cbd": ("Driver pay share of fare, CBD trips", "pp", False),
}
SPILLOVER = {
    "outer_trips": ("Outer-borough trips (level)", "%", True),
    "outer_fare_per_trip": ("Outer-borough base fare per trip (level)", "%", True),
    "outer_wait": ("Outer-borough median wait (level)", "min", False),
}
WINDOWS = {"Jan 6-Feb 28": ("01-06", "02-28"), "Jan 6-31": ("01-06", "01-31"), "Feb 1-28": ("02-01", "02-28")}


def daily_measures(d):
    w = d.pivot_table(index="d", columns="grp", values=["trips", "median_wait", "fare", "driver_pay"])
    day = pd.DataFrame({
        # log ratio, so 100 * coefficient is roughly a % change
        "trips": np.log(w["trips"]["cbd"] / w["trips"]["outer"]),
        "fare_per_trip": np.log((w["fare"]["cbd"] / w["trips"]["cbd"])
                                / (w["fare"]["outer"] / w["trips"]["outer"])),
        "pay_per_trip": np.log((w["driver_pay"]["cbd"] / w["trips"]["cbd"])
                               / (w["driver_pay"]["outer"] / w["trips"]["outer"])),
        # differences in minutes / percentage points
        "wait_gap": w["median_wait"]["cbd"] - w["median_wait"]["outer"],
        "pay_share_cbd": 100 * w["driver_pay"]["cbd"] / w["fare"]["cbd"],
        # outer-borough levels, for the spillover check
        "outer_trips": np.log(w["trips"]["outer"]),
        "outer_fare_per_trip": np.log(w["fare"]["outer"] / w["trips"]["outer"]),
        "outer_wait": w["median_wait"]["outer"],
    }).reset_index()
    day["season"] = np.where(day.d >= "2024-11-01", "2024-25", "2023-24")
    return day


def select_window(day, after_from="01-06", after_to="02-28"):
    md = day.d.dt.strftime("%m-%d")
    before = (md >= "11-01") & (md <= "12-19")
    after = (md >= after_from) & (md <= after_to)
    thanksgiving = day.d.between("2023-11-22", "2023-11-26") | day.d.between("2024-11-27", "2024-12-01")
    x = day[(before | after) & ~thanksgiving].copy()
    x["after"] = (x.d.dt.month <= 2).astype(int)
    x["policy_season"] = (x.season == "2024-25").astype(int)
    x["dow"] = x.d.dt.day_of_week
    return x


def estimate(x, y, lab, unit, is_log):
    m = smf.ols(f"{y} ~ policy_season * after + C(dow)", data=x).fit(
        cov_type="HAC", cov_kwds={"maxlags": 7})
    k = "policy_season:after"
    est, lo, hi = m.params[k], *m.conf_int().loc[k]
    # raw changes in each season (before -> after), for the slides
    g = x.groupby(["season", "after"])[y].mean()
    ch_23, ch_24 = g["2023-24"][1] - g["2023-24"][0], g["2024-25"][1] - g["2024-25"][0]
    f = (lambda v: 100 * (np.exp(v) - 1)) if is_log else (lambda v: v)
    return {"measure": lab, "unit": unit,
            "change_2023_24": f(ch_23), "change_2024_25": f(ch_24),
            "effect": f(est), "ci_low": f(lo), "ci_high": f(hi),
            "p_value": m.pvalues[k], "n_days": int(m.nobs)}


pd.set_option("display.width", 200)
main_daily = pd.read_csv(out / "daily_by_group.csv", parse_dates=["d"])

# ---------- main results (unchanged) ----------
x = select_window(daily_measures(main_daily))
res = pd.DataFrame([estimate(x, y, *v) for y, v in MAIN.items()])
res.to_csv(out / "estimates.csv", index=False)
print(res.round(2).to_string(index=False))

# ---------- robustness ----------
samples = {"All trips": main_daily}
if (out / "daily_by_group_noairport.csv").exists():
    samples["All trips, outer excludes JFK/LGA"] = pd.read_csv(out / "daily_by_group_noairport.csv", parse_dates=["d"])
if (out / "daily_by_group_company.csv").exists():
    co = pd.read_csv(out / "daily_by_group_company.csv", parse_dates=["d"])
    for c in ["Uber", "Lyft"]:
        samples[f"{c} only"] = co[co.company == c].drop(columns="company")
else:
    print("\n(daily_by_group_company.csv not found: rerun 01_aggregate.py for the Uber/Lyft split)")

rows = []
for sample, d in samples.items():
    day = daily_measures(d)
    for win, (a, b) in WINDOWS.items():
        xw = select_window(day, a, b)
        measures = {k: MAIN[k] for k in ["trips", "fare_per_trip", "pay_per_trip", "wait_gap"]}
        if sample == "All trips":
            measures |= SPILLOVER
        for y, v in measures.items():
            rows.append({"sample": sample, "after_window": win, **estimate(xw, y, *v)})
rob = pd.DataFrame(rows)
rob.to_csv(out / "estimates_robustness.csv", index=False)
cols = ["sample", "after_window", "measure", "effect", "ci_low", "ci_high", "p_value", "n_days"]
print("\nRobustness (effect, 95% CI):")
print(rob[cols].round(2).to_string(index=False))
