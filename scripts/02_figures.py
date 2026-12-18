"""Initial figures for the proposal. Each season (Nov-Feb) is aligned to the 2024-25 calendar
so the policy season (2024-25) can be compared with the year before (2023-24, no policy)."""
import pandas as pd, matplotlib.pyplot as plt, matplotlib.dates as mdates, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
out = root / "output"
d = pd.read_csv(out / "daily_by_group.csv", parse_dates=["d"])
d["season"] = d.d.apply(lambda x: "2024-25" if x >= pd.Timestamp("2024-11-01") else "2023-24")
d["x"] = d.d + pd.to_timedelta((d.season == "2023-24") * 366, unit="D")  # align to 2024-25 calendar
d = d[d.x < "2025-03-01"]
w = d.pivot_table(index=["season", "x"], columns="grp", values=["trips", "median_wait", "driver_pay", "fare"])
START = pd.Timestamp("2025-01-05")
COL = {"2024-25": "#C8102E", "2023-24": "#8A8A8A"}
LAB = {"2024-25": "2024-25 (congestion pricing from Jan 5)", "2023-24": "2023-24 (no policy, same calendar)"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

def style(ax, ylab, title):
    ax.axvline(START, color="black", ls="--", lw=1)
    ax.axvspan(pd.Timestamp("2024-12-20"), pd.Timestamp("2025-01-05"), color="grey", alpha=0.12, lw=0)
    ax.text(START, ax.get_ylim()[1], " Jan 5", va="top", fontsize=8)
    ax.set_ylabel(ylab); ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.legend(frameon=False, fontsize=8, loc="lower right")

def lines(series_fn, ylab, title, fname, index=False):
    fig, ax = plt.subplots(figsize=(6.4, 2.5))
    for s in ["2023-24", "2024-25"]:
        y = series_fn(w.loc[s])
        if index:
            pre = (y.index >= "2024-11-01") & (y.index <= "2024-12-19")
            y = 100 * y / y[pre].mean()
        ax.plot(y.index, y.rolling(7, center=True).mean(), color=COL[s], lw=2, label=LAB[s])
    style(ax, ylab, title)
    fig.tight_layout(); fig.savefig(out / fname, dpi=200); plt.close(fig)

lines(lambda t: t["trips"]["cbd"] / t["trips"]["outer"], "CBD / outer trips\n(Nov 1–Dec 19 = 100)",
      "Fig 1. CBD trip volume relative to outer-borough trips", "fig1_trips.png", index=True)
lines(lambda t: t["median_wait"]["cbd"] - t["median_wait"]["outer"], "CBD minus outer\nmedian wait (min)",
      "Fig 2. Wait-time gap: CBD vs outer-borough pickups", "fig2_wait.png")

# Fig 3: driver pay share of passenger fare, by group, season and period
def per(x):
    if pd.Timestamp("2024-11-01") <= x <= pd.Timestamp("2024-12-19"): return "Nov–Dec"
    if pd.Timestamp("2025-01-06") <= x <= pd.Timestamp("2025-02-28"): return "Jan–Feb"
d["period"] = d.x.apply(per)
p = d.dropna(subset=["period"]).groupby(["grp", "season", "period"])[["driver_pay", "fare"]].sum()
p["share"] = 100 * p.driver_pay / p.fare
fig, ax = plt.subplots(figsize=(6.4, 2.4))
labels, pos = [], 0
for g, gl in [("cbd", "Touches CBD"), ("other", "Other"), ("outer", "Outer borough only")]:
    for s in ["2023-24", "2024-25"]:
        a, b = p.loc[(g, s, "Nov–Dec"), "share"], p.loc[(g, s, "Jan–Feb"), "share"]
        ax.plot([a, b], [pos, pos], color=COL[s], lw=1.5)
        ax.scatter([a], [pos], color="white", edgecolor=COL[s], zorder=3, s=30)
        ax.scatter([b], [pos], color=COL[s], zorder=3, s=30)
        labels.append(f"{gl}, {s}"); pos += 1
    pos += 0.6
ax.set_yticks([0, 1, 2.6, 3.6, 5.2, 6.2])
ax.set_yticklabels(labels); ax.invert_yaxis()
ax.set_xlabel("Driver pay, % of base fare   (open = Nov–Dec, filled = Jan–Feb)", fontsize=8)
fig.suptitle("Fig 3. Drivers keep a smaller share of the fare on CBD trips", x=0.01, ha="left", fontsize=10, fontweight="bold")
fig.tight_layout(); fig.savefig(out / "fig3_driver_pay.png", dpi=200); plt.close(fig)
print(p.round(1))
