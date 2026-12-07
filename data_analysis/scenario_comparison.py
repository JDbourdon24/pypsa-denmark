"""Compare the baseline with the wind scenarios.

Run after the model runs:
    python main.py
    python main.py --wind-share 0.7
    python main.py --wind-share 0.9
    python data_analysis/scenario_comparison.py

Figures and a comparison table go to data_analysis/figures/scenarios/.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import logging  # noqa: E402

logging.getLogger("matplotlib.category").setLevel(logging.WARNING)
from analysis import (AXIS, GROUPS, INK, INK2, MONTHS, SURFACE, TECH,  # noqa: E402
                      save)

SCENARIOS = {  # folder -> (label, colour); categorical slots 1-3 (pass all-pairs checks)
    "baseline": ("Baseline (wind 47%)", "#2a78d6"),
    "wind_share_70": ("Wind 70%", "#eb6834"),
    "wind_share_90": ("Wind 90%", "#1baf7a"),
}
VRE = ["onshore", "offshore", "solar"]


def load() -> tuple[dict, pd.DataFrame]:
    hourly, summary = {}, {}
    for name in SCENARIOS:
        folder = ROOT / "results" / name
        h = pd.read_csv(folder / "hourly.csv", index_col=0, parse_dates=True)
        h.index = h.index.tz_localize("UTC").tz_convert("Europe/Copenhagen").tz_localize(None)
        hourly[name] = h
        summary[name] = pd.read_csv(folder / "summary.csv", index_col=0)["value"]
    return hourly, pd.DataFrame(summary)


def available_vre(name: str, index: pd.DatetimeIndex) -> pd.DataFrame:
    """Available wind and solar (MW) = p_max_pu x p_nom, read from the solved network."""
    import pypsa
    n = pypsa.Network(ROOT / "results" / name / "network.nc")
    avail = n.generators_t.p_max_pu[VRE] * n.generators.p_nom[VRE]
    avail.index = index
    return avail


def duration_curves(out, hourly) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.4))
    actual = hourly["baseline"]["actual_price"]
    hours = np.arange(1, len(actual) + 1)
    ax.plot(hours, np.sort(actual.values)[::-1], color=INK2, linestyle="--", linewidth=1.4,
            label="Actual 2025")
    for name, (label, color) in SCENARIOS.items():
        ax.plot(hours, np.sort(hourly[name]["model_price"].values)[::-1], color=color, label=label)
    ax.axhline(0, color=AXIS, linewidth=0.8)
    ax.set_xlim(0, len(actual))
    ax.set_ylim(-60, 250)
    ax.set_xlabel("Hours of the year, sorted from highest to lowest price")
    ax.set_ylabel("€/MWh")
    ax.set_title("Price duration curves (y-axis cut at 250 €/MWh)")
    ax.legend(loc="upper right")
    save(fig, out, "s1_price_duration_curves")


def monthly_prices(out, hourly) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    act = hourly["baseline"]["actual_price"]
    ax.plot(MONTHS, act.groupby(act.index.month).mean(), color=INK2, linestyle="--",
            linewidth=1.4, label="Actual 2025")
    for name, (label, color) in SCENARIOS.items():
        p = hourly[name]["model_price"]
        ax.plot(MONTHS, p.groupby(p.index.month).mean(), color=color, marker="o",
                markersize=5, label=label)
    ax.set_ylim(0, None)
    ax.set_ylabel("€/MWh")
    ax.set_title("Average monthly price by scenario")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1))
    save(fig, out, "s2_monthly_prices")


def indicators(out, summary) -> None:
    panels = [
        ("model_avg_price_eur_mwh", "Average price (€/MWh)", "{:.1f}"),
        ("model_hours_price_le_0", "Hours at price ≈ 0", "{:,.0f}"),
        ("curtailment_pct_of_available", "Wind + solar curtailed (%)", "{:.1f}"),
        ("wind_capture_price_eur_mwh", "Wind capture price (€/MWh)", "{:.1f}"),
        ("thermal_twh", "Thermal generation (TWh)", "{:.2f}"),
        ("co2_mt", "CO₂ emissions (Mt)", "{:.2f}"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.2))
    x = np.arange(len(SCENARIOS))
    colors = [c for _, c in SCENARIOS.values()]
    for ax, (key, title, fmt) in zip(axes.flat, panels):
        vals = summary.loc[key, list(SCENARIOS)].astype(float).values
        ax.bar(x, vals, color=colors, width=0.6)
        for xi, v in zip(x, vals):
            ax.text(xi, v, fmt.format(v), ha="center", va="bottom", fontsize=8, color=INK2)
        ax.set_xticks(x, ["Baseline", "Wind 70%", "Wind 90%"])
        ax.set_ylim(0, vals.max() * 1.18)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Key indicators by scenario", x=0.01, ha="left", fontweight="bold", fontsize=11)
    fig.tight_layout()
    save(fig, out, "s3_key_indicators")


def energy_balance(out, hourly, avail) -> None:
    rows = {}
    for name in SCENARIOS:
        h = hourly[name]
        r = {tech: h[[f"p_{g}" for g in gens]].sum().sum() / 1e6 for tech, gens in GROUPS.items()}
        r["Curtailed wind + solar"] = (avail[name].sum().sum()
                                       - h[[f"p_{g}" for g in VRE]].sum().sum()) / 1e6
        rows[name] = r
    df = pd.DataFrame(rows).T
    fig, ax = plt.subplots(figsize=(9, 4.6))
    y = np.arange(len(df))
    left = np.zeros(len(df))
    for tech in df.columns:
        color = TECH.get(tech, SURFACE)
        kwargs = ({"color": SURFACE, "edgecolor": INK2, "hatch": "///", "linewidth": 0.6}
                  if tech not in TECH else {"color": color, "edgecolor": SURFACE, "linewidth": 0.8})
        ax.barh(y, df[tech], left=left, height=0.55, label=tech, **kwargs)
        left += df[tech].values
    for yi, total in zip(y, left):
        ax.text(total + 0.3, yi, f"{total:.1f} TWh", va="center", fontsize=8, color=INK2)
    ax.set_yticks(y, [SCENARIOS[n][0] for n in df.index])
    ax.invert_yaxis()
    ax.set_xlim(0, left.max() * 1.12)
    ax.set_xlabel("TWh")
    ax.grid(axis="y", visible=False)
    ax.set_title("Annual energy: what is produced, and what is curtailed")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1))
    save(fig, out, "s4_energy_balance")
    df.round(2).to_csv(out / "energy_balance_twh.csv")


def dispatch_week(out, hourly, avail, start: str, name: str, title: str) -> None:
    sl = slice(start, pd.Timestamp(start) + pd.Timedelta(days=7) - pd.Timedelta(hours=1))
    fig, axes = plt.subplots(len(SCENARIOS), 1, figsize=(11, 9), sharex=True, sharey=True,
                             gridspec_kw={"hspace": 0.35})
    for ax, (scen, (label, _)) in zip(axes, SCENARIOS.items()):
        h = hourly[scen].loc[sl]
        g = pd.DataFrame({tech: h[[f"p_{x}" for x in gens]].sum(axis=1) for tech, gens in GROUPS.items()})
        ax.stackplot(g.index, g.T.values, labels=g.columns, colors=list(TECH.values()),
                     edgecolor=SURFACE, linewidth=0.5)
        a = avail[scen].loc[sl]
        thermal = g[["Waste", "Biomass", "Coal", "Gas & oil"]].sum(axis=1)
        ax.plot(a.index, thermal + a.sum(axis=1), color=INK, linewidth=1.2, linestyle=":",
                label="Available wind + solar\n(gap = curtailment)")
        p = h["model_price"]
        ax.set_title(f"{label}: average price this week {p.mean():.0f} €/MWh, "
                     f"{(p <= 0.01).sum()} of 168 h at ≈ 0", fontsize=10)
        ax.set_ylabel("MW")
    axes[0].legend(*[x[::-1] for x in axes[0].get_legend_handles_labels()],
                   loc="upper left", bbox_to_anchor=(1.01, 1))
    axes[-1].xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%a %d %b"))
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold", fontsize=11, y=0.95)
    save(fig, out, name)


def daily_profile(out, hourly) -> None:
    fig, ax = plt.subplots(figsize=(8, 4))
    for name, (label, color) in SCENARIOS.items():
        p = hourly[name]["model_price"]
        ax.plot(range(24), p.groupby(p.index.hour).mean(), color=color, label=label)
    act = hourly["baseline"]["actual_price"]
    ax.plot(range(24), act.groupby(act.index.hour).mean(), color=INK2, linestyle="--",
            linewidth=1.4, label="Actual 2025")
    ax.set_ylim(0, None)
    ax.set_xticks([0, 6, 12, 18, 23])
    ax.set_xlabel("Hour of day (Danish time)")
    ax.set_ylabel("€/MWh")
    ax.set_title("Average price by hour of day")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1))
    save(fig, out, "s6_daily_price_profile")


def main() -> None:
    out = HERE / "figures" / "scenarios"
    out.mkdir(parents=True, exist_ok=True)
    print(f"Writing figures to {out.relative_to(ROOT)}")
    hourly, summary = load()
    avail = {name: available_vre(name, hourly[name].index) for name in SCENARIOS}

    duration_curves(out, hourly)
    monthly_prices(out, hourly)
    indicators(out, summary)
    energy_balance(out, hourly, avail)
    dispatch_week(out, hourly, avail, "2025-01-13", "s5a_dispatch_winter_week",
                  "Dispatch by scenario, winter week (13–19 Jan 2025)")
    dispatch_week(out, hourly, avail, "2025-06-16", "s5b_dispatch_summer_week",
                  "Dispatch by scenario, summer week (16–22 Jun 2025)")
    daily_profile(out, hourly)

    summary.round(2).to_csv(out / "scenario_summary.csv")
    print("\n" + summary.round(2).to_string())


if __name__ == "__main__":
    main()
