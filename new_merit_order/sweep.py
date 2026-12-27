"""Wind-share sweep: the four pricing methods from 2025 wind (47%) up to 100%.

    python new_merit_order/run.py      # first: writes threshold.csv
    python new_merit_order/sweep.py    # 12 wind shares x 3 solves
    python new_merit_order/plot.py

Writes new_merit_order/results/sweep.csv (one row per wind share and method).
No hourly files are kept.
"""

from __future__ import annotations

import logging

import pandas as pd

from run import OUT, configure, indicators, load_config, load_costs, log, solve

SHARES = [None] + [round(0.50 + 0.05 * i, 2) for i in range(11)]  # None = 2025 actual


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name in ("linopy", "pypsa"):
        logging.getLogger(name).setLevel(logging.ERROR)

    base_cfg = load_config()
    costs = load_costs(base_cfg["new_merit_order"]["discount_rate"])
    rows = []
    for share in SHARES:
        name = "baseline" if share is None else f"wind_share_{round(100 * share)}"
        cfg = configure(base_cfg, share, name)
        for method in ["srmc", "A", "B"]:
            log.info("solving %s / %s", name, method)
            n, inputs = solve(cfg, method, costs)
            wind_avail = (n.generators_t.p_max_pu[["onshore", "offshore"]]
                          * n.generators.p_nom[["onshore", "offshore"]]).sum().sum()
            share_pct = 100 * wind_avail / inputs["national"]["consumption"].sum()
            for m in (["srmc", "D"] if method == "srmc" else [method]):
                s, _ = indicators(cfg, n, inputs, m, costs)
                rows.append({"wind_share_pct": share_pct, "method": m, **s.to_dict()})

    table = pd.DataFrame(rows).sort_values(["method", "wind_share_pct"])
    table.to_csv(OUT / "sweep.csv", index=False)
    log.info("\n%s", table.pivot(index="wind_share_pct", columns="method",
                                 values="wind_revenue_eur_mwh").round(1).to_string())


if __name__ == "__main__":
    main()
