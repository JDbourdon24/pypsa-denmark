"""New merit order: compare four pricing methods on the three wind scenarios.

    python data/download.py                 # once, raw data
    python research/technology_costs.py     # once, DEA cost data
    python new_merit_order/run.py           # all runs + tables
    python new_merit_order/plot.py          # figures

Pricing methods (see research/merit_order_research.md):

    srmc  Today's rule. Every plant offers its short-run marginal cost (SRMC):
          fuel + CO2 + variable O&M. Wind and solar offer 0.
    A     SRMC + fixed O&M / full-load hours.
    B     SRMC + (annualised investment + fixed O&M) / full-load hours, i.e.
          every plant offers its full cost (LCOE).
    D     Two-sided contract for difference (CfD). Dispatch and market price
          are the SRMC run; afterwards each wind and solar MWh receives its
          strike price K = LCOE: the state pays K - price when the price is
          below K, and the producer pays back price - K when it is above.
          The net payment is passed on to consumers.

A and B change the offers inside the optimisation (the merit order itself).
D changes only who is paid what, after the market has cleared.

Scenarios: baseline 2025 (wind = 47% of consumption), wind 70%, wind 90%.

Results go to new_merit_order/results/<scenario>_<method>/ and the
comparison table to new_merit_order/results/comparison.csv.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import pypsa  # noqa: E402

pypsa.options.api.legacy_string_dtype = True

from config import load_config  # noqa: E402
from data.settlement import national_hourly  # noqa: E402
from main import build_network  # noqa: E402

log = logging.getLogger("new-merit-order")

COSTS_CSV = ROOT / "research" / "technology_costs.csv"
OUT = HERE / "results"
VRE = ["onshore", "offshore", "solar"]
WIND = ["onshore", "offshore"]
SCENARIOS = {"baseline": None, "wind_share_70": 0.70, "wind_share_90": 0.90}
METHODS_SOLVED = ["srmc", "A", "B"]  # D re-uses the srmc dispatch


def crf(rate: float, lifetime: float) -> float:
    return rate / (1 - (1 + rate) ** -lifetime)


def load_costs(rate: float) -> pd.DataFrame:
    """Per model group: fixed O&M adder, full-cost adder, LCOE and annual fixed cost."""
    c = pd.read_csv(COSTS_CSV, index_col="group")
    annuity = c["investment_meur_per_mw"] * 1e6 * c["lifetime_y"].map(lambda L: crf(rate, L))
    c["annual_fixed_eur_per_mw"] = annuity + c["fixed_om_eur_per_mw_y"]
    c["adder_A"] = c["fixed_om_eur_per_mw_y"] / c["full_load_hours_2025"]
    c["adder_B"] = c["annual_fixed_eur_per_mw"] / c["full_load_hours_2025"]
    # Wind and solar SRMC is 0 in the model (H4.1), so their LCOE = full-cost adder
    # + DEA variable O&M. This LCOE is the CfD strike price in option D.
    c["lcoe"] = c["adder_B"] + c["variable_om_eur_per_mwh"]
    return c


def configure(cfg: dict, share: float | None, name: str) -> dict:
    cfg = {**cfg, "scenario": {**cfg["scenario"], "name": name}}
    if share is not None:
        national = national_hourly(cfg)
        scale = share * national["consumption"].sum() / national[WIND].sum().sum()
        cfg["scenario"]["wind_scale"] = {"onshore": scale, "offshore": scale}
    return cfg


def apply_method(n: pypsa.Network, method: str, costs: pd.DataFrame) -> None:
    """Add the method's cost adder to every generator's offer (srmc: no change)."""
    if method == "srmc":
        return
    adder = costs[f"adder_{method}"]
    for g in n.generators.index:
        if g not in adder.index:
            continue  # load shedding keeps the value of lost load
        if g in n.generators_t.marginal_cost.columns:
            n.generators_t.marginal_cost[g] += adder[g]
        else:
            n.generators.loc[g, "marginal_cost"] += adder[g]


def solve(cfg: dict, method: str, costs: pd.DataFrame) -> tuple[pypsa.Network, dict]:
    n, inputs = build_network(cfg)
    srmc = n.get_switchable_as_dense("Generator", "marginal_cost")  # before the adder
    apply_method(n, method, costs)
    status, condition = n.optimize(solver_name=cfg["solver"]["name"],
                                   solver_options=cfg["solver"]["options"],
                                   include_objective_constant=False)
    if status != "ok":
        raise RuntimeError(f"{method}: optimisation failed: {status} / {condition}")
    inputs["srmc"] = srmc
    return n, inputs


def indicators(cfg: dict, n: pypsa.Network, inputs: dict, method: str,
               costs: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    price = n.buses_t.marginal_price["DK"]
    gen = n.generators_t.p
    demand = inputs["demand"]
    fleet = inputs["fleet"]
    wind = gen[WIND].sum(axis=1)
    avail = n.generators_t.p_max_pu[VRE] * n.generators.p_nom[VRE]
    curtailed = (avail - gen[VRE]).sum().sum()

    # Revenue per generator: market revenue, plus the CfD settlement in D.
    revenue = gen.mul(price, axis=0).sum()
    cfd_net = 0.0
    if method == "D":
        strike = costs.loc[VRE, "lcoe"]
        cfd = gen[VRE].mul(strike, axis=1) - gen[VRE].mul(price, axis=0)
        cfd_net = cfd.sum().sum()  # > 0: paid to producers, collected from consumers
        revenue[VRE] += cfd.sum()

    energy = demand.sum()
    wholesale = (price * demand).sum()
    fuel_use = gen[fleet.index] / fleet["efficiency"]
    co2 = (fuel_use * fleet["fuel"].map(cfg["emission_factors"])).sum().sum()
    # Real operating cost of the dispatch (fuel, CO2, variable O&M), whatever was bid.
    operating_cost = (gen * inputs["srmc"]).drop(columns="load_shedding").sum().sum()

    s = pd.Series({
        "avg_market_price": price.mean(),
        "price_std": price.std(),
        "hours_price_below_1": int((price < 1).sum()),
        "wind_revenue_eur_mwh": revenue[WIND].sum() / wind.sum(),
        "solar_revenue_eur_mwh": revenue["solar"] / gen["solar"].sum(),
        "cfd_net_payment_meur": cfd_net / 1e6,
        "consumer_price_eur_mwh": (wholesale + cfd_net) / energy,
        "consumer_cost_meur": (wholesale + cfd_net) / 1e6,
        "operating_cost_meur": operating_cost / 1e6,
        "wind_twh": wind.sum() / 1e6,
        "solar_twh": gen["solar"].sum() / 1e6,
        "thermal_twh": gen[fleet.index].sum().sum() / 1e6,
        "curtailment_pct": 100 * curtailed / avail.sum().sum(),
        "load_shedding_mwh": gen["load_shedding"].sum(),
        "co2_mt": co2 / 1e6,
    })

    # Cost recovery per technology: revenue vs full cost of the capacity in the model.
    groups = [g for g in costs.index if g in gen.columns]
    output = gen[groups].sum()
    fixed = costs.loc[groups, "annual_fixed_eur_per_mw"] * n.generators.p_nom[groups]
    running = (gen[groups] * inputs["srmc"][groups]).sum()
    recovery = pd.DataFrame({
        "output_twh": output / 1e6,
        "revenue_eur_mwh": revenue[groups] / output,
        "full_cost_eur_mwh": (fixed + running) / output,
    })
    recovery["cost_recovery_pct"] = 100 * revenue[groups] / (fixed + running)
    return s, recovery


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name in ("linopy", "pypsa"):
        logging.getLogger(name).setLevel(logging.ERROR)

    base_cfg = load_config()
    rate = base_cfg["new_merit_order"]["discount_rate"]
    costs = load_costs(rate)
    OUT.mkdir(parents=True, exist_ok=True)

    rows, recoveries = {}, []
    for scenario, share in SCENARIOS.items():
        cfg = configure(base_cfg, share, scenario)
        for method in METHODS_SOLVED:
            log.info("solving %s / %s", scenario, method)
            n, inputs = solve(cfg, method, costs)
            for m in (["srmc", "D"] if method == "srmc" else [method]):
                s, rec = indicators(cfg, n, inputs, m, costs)
                rows[(scenario, m)] = s
                recoveries.append(rec.assign(scenario=scenario, method=m))
                out = OUT / f"{scenario}_{m}"
                out.mkdir(exist_ok=True)
                s.to_csv(out / "summary.csv", header=["value"])
                rec.to_csv(out / "cost_recovery.csv")
            hourly = pd.concat([n.buses_t.marginal_price["DK"].rename("price"),
                                n.generators_t.p.add_prefix("p_")], axis=1)
            hourly.to_csv(OUT / f"{scenario}_{method}" / "hourly.csv")

    table = pd.DataFrame(rows).T.rename_axis(["scenario", "method"])
    table.to_csv(OUT / "comparison.csv")
    pd.concat(recoveries).rename_axis("group").to_csv(OUT / "cost_recovery.csv")

    # Threshold: the price new wind needs = generation-weighted wind LCOE.
    rec_base = pd.concat(recoveries).query("scenario == 'baseline' and method == 'srmc'")
    w = rec_base.loc[WIND, "output_twh"]
    threshold = (costs.loc[WIND, "lcoe"] * w).sum() / w.sum()
    pd.Series({"discount_rate": rate, "wind_lcoe_threshold_eur_mwh": threshold,
               **{f"lcoe_{g}": costs.loc[g, "lcoe"] for g in VRE}}).to_csv(
        OUT / "threshold.csv", header=["value"])

    pd.set_option("display.width", 200)
    cols = ["avg_market_price", "consumer_price_eur_mwh", "wind_revenue_eur_mwh",
            "hours_price_below_1", "curtailment_pct", "thermal_twh", "co2_mt",
            "operating_cost_meur", "cfd_net_payment_meur"]
    log.info("\nWind LCOE threshold (%.0f%% discount rate): %.1f EUR/MWh\n\n%s",
             100 * rate, threshold, table[cols].round(1).to_string())


if __name__ == "__main__":
    main()
