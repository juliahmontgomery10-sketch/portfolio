"""Draws the two README charts from the saved results. Run from this folder."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BLUE, NAVY, GREY = "#4B9CD3", "#13294B", "#C3C7CC"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False})
Path("charts").mkdir(exist_ok=True)

# Chart 1: average forecast error across the three holdout tests
backtest = pd.read_csv("results/backtest_results.csv")
labels = {
    "template_constant_hazard": "Example model\n(same churn every month)",
    "sbg_plain": "Churn falls with tenure",
    "sbg_calendar": "+ spending trends over time",
    "sbg_effects20_calendar": "+ differences between\nsignup months",
    "ENS_orig+rw50struct": "Final: average of two models",
}
error = backtest.groupby("model").contribution_wape.mean().loc[list(labels)] * 100
fig, ax = plt.subplots(figsize=(8.5, 4.4))
bars = ax.barh(list(labels.values()), error, height=0.6, color=[GREY] * 4 + [BLUE])
ax.bar_label(bars, [f"{v:.1f}%" for v in error], padding=5)
ax.invert_yaxis()
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(length=0)
fig.suptitle("Forecast error fell from 28.5% to 4.2%", x=0.02, ha="left", weight="bold", color=NAVY)
ax.set_title("Average error on contribution across three holdout tests, lower is better",
             loc="left", fontsize=11, color="#555", x=-0.42)
fig.tight_layout()
fig.savefig("charts/01_forecast_error.png", dpi=160)

# Chart 2: adjusted churn odds with 95% intervals
seg = pd.read_csv("results/segment_insights.csv").dropna(subset=["churn_odds_ratio"])
names = {
    "save_time": "Joined to save time\n(vs build a skill)",
    "search": "Came from search\n(vs a partner)",
    "18_34": "Age 18–34 (vs 35+)",
    "solo": "Lives alone (vs shared)",
    "west": "West (vs East)",
    "premium": "Premium plan (vs standard)",
}
seg = seg.set_index("level").loc[list(names)]
clear = (seg.churn_odds_ratio_lo > 1) | (seg.churn_odds_ratio_hi < 1)
fig, ax = plt.subplots(figsize=(8.5, 4.8))
for y, (level, r) in enumerate(seg.iterrows()):
    color = BLUE if clear[level] else "#9AA0A6"
    ax.plot([r.churn_odds_ratio_lo, r.churn_odds_ratio_hi], [y, y], color=color, lw=3)
    ax.plot(r.churn_odds_ratio, y, "o", color=color, ms=9)
    ax.text(r.churn_odds_ratio_hi + 0.03, y, f"{r.churn_odds_ratio:.2f}x", va="center")
ax.axvline(1, color=NAVY, ls="--", lw=1)
ax.set_yticks(range(len(seg)), list(names.values()))
ax.invert_yaxis()
ax.set_xlim(0.8, 2.45)
ax.set_xlabel("Churn odds compared with the other group (1 = no difference)")
ax.tick_params(axis="y", length=0)
fig.suptitle("Why people joined predicts churn. Demographics don't.", x=0.02, ha="left",
             weight="bold", color=NAVY)
fig.tight_layout()
fig.savefig("charts/02_churn_drivers.png", dpi=160)
