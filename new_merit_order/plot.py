"""Figures for the new merit order comparison.

    python new_merit_order/run.py
    python new_merit_order/plot.py

Writes new_merit_order/figures/:
    01_price_comparison.png   price received by wind and price paid by consumers,
                              four methods x three scenarios, against the wind
                              LCOE threshold
    02_price_duration_90.png  hourly market price, sorted, at wind 90%
    03_side_effects.png       CO2 and real operating cost of the dispatch
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "data_analysis"))
from analysis import AXIS, INK, INK2, MUTED, save  # noqa: E402  (shared style)

RES = HERE / "results"
FIG = HERE / "figures"
SCENARIOS = {"baseline": "Baseline\n(wind 47%)", "wind_share_70": "Wind 70%",
             "wind_share_90": "Wind 90%"}
METHODS = {  # categorical slots 1-4, adjacent bars only
    "srmc": ("Today: SRMC", "#2a78d6"),
    "A": ("A: SRMC + fixed O&M", "#eb6834"),
    "B": ("B: full cost (LCOE) bids", "#1baf7a"),
    "D": ("D: two-sided CfD", "#eda100"),
}


def grouped_bars(ax, table: pd.DataFrame, col: str, threshold: float) -> None:
    x = np.arange(len(SCENARIOS))
    width = 0.2
    for i, (m, (label, colour)) in enumerate(METHODS.items()):
        vals = [table.loc[(s, m), col] for s in SCENARIOS]
        pos = x + (i - 1.5) * (width + 0.01)
        ax.bar(pos, vals, width, color=colour, label=label, zorder=2)
        for p, v in zip(pos, vals):
            ax.text(p, v + 2, f"{v:.0f}", ha="center", va="bottom", fontsize=7.5, color=INK2)
    ax.axhline(threshold, color=INK, lw=1.2, ls="--", zorder=3,
               label=f"Minimum price for new wind ({threshold:.0f} €/MWh)")
    ax.set_xticks(x, SCENARIOS.values())
    ax.set_ylabel("€/MWh")
    ax.grid(axis="x", visible=False)


def fig_price(table: pd.DataFrame, threshold: float) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    grouped_bars(axes[0], table, "wind_revenue_eur_mwh", threshold)
    axes[0].set_title("Price received by wind (€ per MWh produced)", loc="left")
    grouped_bars(axes[1], table, "consumer_price_eur_mwh", threshold)
    axes[1].set_title("Price paid by consumers (€ per MWh consumed, incl. CfD levy)", loc="left")
    axes[0].set_ylim(0, 165)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 1.04))
    fig.text(0.01, -0.04,
             "Dashed line: generation-weighted LCOE of Danish wind (DEA Technology Data, "
             "7% real discount rate). Below it, wind does not recover its investment.\n"
             "D: market price unchanged; wind gets its strike price (= LCOE), "
             "and consumers pay the wholesale price plus the net CfD payment.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout()
    save(fig, FIG, "01_price_comparison")


def fig_duration(threshold: float) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    hours = None
    for m in ["srmc", "A", "B"]:
        p = pd.read_csv(RES / f"wind_share_90_{m}" / "hourly.csv", index_col=0)["price"]
        p = np.sort(p.clip(upper=300).to_numpy())[::-1]
        hours = np.arange(1, len(p) + 1)
        label, colour = METHODS[m]
        ax.plot(hours, p, color=colour, lw=2, label=label)
    ax.axhline(threshold, color=INK, lw=1.2, ls="--")
    ax.text(1750, threshold - 5, f"Minimum for new wind: {threshold:.0f} €/MWh "
            "(= what wind receives under D)", ha="left", va="top", fontsize=8, color=INK,
            fontweight="bold")
    ax.set_xlim(0, hours[-1])
    ax.set_ylim(-60, 300)
    ax.set_xlabel("Hours of the year, sorted by price")
    ax.set_ylabel("Market price (€/MWh)")
    ax.set_title("Wind 90%: hourly market price, sorted (D has the same market price as today)",
                 loc="left")
    ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.88))
    fig.tight_layout()
    save(fig, FIG, "02_price_duration_90")


def fig_side_effects(table: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, col, title, fmt in [
        (axes[0], "co2_mt", "CO₂ emissions (Mt)", "{:.1f}"),
        (axes[1], "operating_cost_meur", "Real operating cost of dispatch (M€: fuel, CO₂, var. O&M)",
         "{:.0f}"),
    ]:
        x = np.arange(len(SCENARIOS))
        width = 0.2
        for i, (m, (label, colour)) in enumerate(METHODS.items()):
            vals = [table.loc[(s, m), col] for s in SCENARIOS]
            pos = x + (i - 1.5) * (width + 0.01)
            ax.bar(pos, vals, width, color=colour, label=label, zorder=2)
            for p, v in zip(pos, vals):
                ax.text(p, v * 1.01, fmt.format(v), ha="center", va="bottom", fontsize=7,
                        color=INK2)
        ax.set_xticks(x, SCENARIOS.values())
        ax.set_title(title, loc="left")
        ax.grid(axis="x", visible=False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 1.05))
    fig.tight_layout()
    save(fig, FIG, "03_side_effects")


def main() -> None:
    FIG.mkdir(exist_ok=True)
    table = pd.read_csv(RES / "comparison.csv", index_col=[0, 1])
    threshold = pd.read_csv(RES / "threshold.csv", index_col=0)["value"][
        "wind_lcoe_threshold_eur_mwh"]
    fig_price(table, threshold)
    fig_duration(threshold)
    fig_side_effects(table)


if __name__ == "__main__":
    main()
