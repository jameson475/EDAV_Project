"""Final presentation figures, one per key takeaway.

fig_A_seasonal.png  <- output/daily_by_group.csv  (CBD vs outer trips, two seasons overlaid)
fig_B_effects.png   <- output/estimates.csv       (seasonally adjusted effects, 95% CIs)
fig_C_rider_cost.png<- output/rider_cost.csv      (what a rider pays per CBD trip)
"""
import pathlib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

root = pathlib.Path(__file__).resolve().parents[1]
out = root / "output"
RED, GREY, DARK = "#C8102E", "#8A8A8A", "#222222"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left"})

# ---------- Fig A: the January drop happens every year ----------
d = pd.read_csv(out / "daily_by_group.csv", parse_dates=["d"])
w = d.pivot_table(index="d", columns="grp", values="trips")
r = (w["cbd"] / w["outer"]).rename("ratio").reset_index()
r["season"] = np.where(r.d >= "2024-11-01", "2024-25", "2023-24")
r["x"] = r.d + pd.to_timedelta((r.season == "2023-24") * 366, unit="D")  # 2023-24 on the 2024-25 calendar
# Thanksgiving week (Wed-Sun) is removed, as in 03_estimates.py
r.loc[r.d.between("2023-11-22", "2023-11-26") | r.d.between("2024-11-27", "2024-12-01"), "ratio"] = np.nan
est = pd.read_csv(out / "estimates.csv").set_index("measure").loc["Trips (CBD vs outer)"]

fig, ax = plt.subplots(figsize=(10, 4.6))
for s, col, lab, ch, ylab in [("2023-24", GREY, "2023-24 (no policy)", est.change_2023_24, 107.6),
                              ("2024-25", RED, "2024-25 (fee from Jan 5)", est.change_2024_25, 110.6)]:
    t = r[r.season == s].set_index("x").ratio
    base = t["2024-11-01":"2024-12-19"].mean()
    y = (100 * t / base).rolling(7, center=True, min_periods=4).mean()
    y[t.isna()] = np.nan
    ax.plot(y.index, y, color=col, lw=2.5)
    ax.text(pd.Timestamp("2025-01-08"), ylab, f"{lab}:  {ch:+.1f}%",
            color=col, va="center", fontsize=12, fontweight="bold")
ax.axvline(pd.Timestamp("2025-01-05"), color=DARK, ls="--", lw=1)
ax.text(pd.Timestamp("2025-01-08"), 104.6, "change in Jan-Feb vs Nov-Dec", fontsize=10, color="#555", va="center")
ax.text(pd.Timestamp("2025-01-04"), 86, "Jan 5:\n$1.50 fee\nstarts", fontsize=10, ha="right", va="bottom")
ax.axvspan(pd.Timestamp("2024-12-20"), pd.Timestamp("2025-01-05"), color="grey", alpha=0.12, lw=0)
ax.text(pd.Timestamp("2024-12-28"), 111, "holidays\n(excluded)", ha="center", va="top", fontsize=9, color="#555")
ax.axhline(100, color="#bbb", lw=0.8)
ax.set_ylim(85, 112)
ax.set_xlim(pd.Timestamp("2024-11-01"), pd.Timestamp("2025-02-28"))
ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.set_ylabel("CBD trips per outer-borough trip\n(Nov 1-Dec 19 average = 100)")
ax.set_title("The post-January drop in CBD ride-hail trips happens every year")
fig.text(0.01, 0.01, "7-day rolling average; Thanksgiving week removed. 2023-24 is shifted one year so the same "
         "calendar dates line up. Source: NYC TLC HVFHV trip records.", fontsize=8.5, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(out / "fig_A_seasonal.png", dpi=200); plt.close(fig)

# ---------- Fig B: seasonally adjusted effects ----------
e = pd.read_csv(out / "estimates.csv")
pct = e[e.unit == "%"].iloc[::-1]
wait = e[e.measure.str.startswith("Median wait")]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [2.2, 1]})
for ax, sub, unit, lim in [(a1, pct, "%", (-12, 8)), (a2, wait, "min", (-0.6, 0.6))]:
    yy = np.arange(len(sub))
    ax.hlines(yy, sub.ci_low, sub.ci_high, color=RED, lw=3, alpha=0.5)
    ax.scatter(sub.effect, yy, color=RED, s=70, zorder=3)
    for yi, (_, row) in zip(yy, sub.iterrows()):
        ax.text(row.effect, yi + 0.18, f"{row.effect:+.1f}", ha="center", fontsize=11, color=RED)
    ax.axvline(0, color=DARK, lw=1)
    ax.set_yticks(yy)
    ax.set_yticklabels([m.replace(" (CBD vs outer)", "").replace(", CBD minus outer", "\n(CBD minus outer)")
                        for m in sub.measure])
    ax.set_xlim(*lim); ax.set_ylim(-0.6, len(sub) - 0.4)
    ax.set_xlabel(f"Effect ({unit}), 95% CI")
a1.set_title("Adjusted for the season, no measure moved significantly", x=0, ha="left")
fig.text(0.01, 0.01, "Effect = change in CBD-vs-outer gap from Nov-Dec to Jan-Feb in 2024-25, minus the same change "
         "in 2023-24. OLS on 196 days, Newey-West SEs.", fontsize=8.5, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(out / "fig_B_effects.png", dpi=200); plt.close(fig)

# ---------- Fig C: what a rider pays per CBD trip ----------
c = pd.read_csv(out / "rider_cost.csv")
c["other"] = c.tolls + c.black_car_fund + c.sales_tax + c.airport_fee
c["label"] = c.season + "\n" + c.win.map({"before": "Nov 1-Dec 19", "after": "Jan 6-Feb 28"})
c = c.iloc[::-1].reset_index(drop=True)
parts = [("base_fare", "Base fare", "#9BB7D4"), ("other", "Tolls, taxes, other fees", "#D0D0D0"),
         ("congestion_surcharge", "Existing NYS congestion surcharge", "#7F7F7F"), ("cbd_fee", "New CBD fee", RED)]
fig, ax = plt.subplots(figsize=(10, 4.2))
left = np.zeros(len(c))
for col, lab, colr in parts:
    ax.barh(c.label, c[col], left=left, color=colr, label=lab, height=0.6)
    left += c[col].values
for i, tot in enumerate(left):
    ax.text(tot + 0.4, i, f"${tot:.2f}", va="center", fontsize=11, fontweight="bold")
i_fee = c.index[c.cbd_fee > 0][0]
ax.annotate(f"${c.cbd_fee[i_fee]:.2f}", xy=(left[i_fee] - c.cbd_fee[i_fee] / 2, i_fee + 0.3),
            xytext=(left[i_fee] + 3, i_fee + 0.55), color=RED, fontsize=11, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=RED))
ax.set_xlim(0, 52); ax.set_xlabel("Average amount per CBD trip, before tips ($)")
ax.legend(ncol=4, frameon=False, fontsize=9.5, loc="upper center", bbox_to_anchor=(0.45, -0.18))
ax.set_title("The fee was charged, but winter fares fell by more")
fig.tight_layout(); fig.savefig(out / "fig_C_rider_cost.png", dpi=200); plt.close(fig)
print("saved fig_A, fig_B, fig_C")
