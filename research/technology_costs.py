"""Technology costs from the Danish Energy Agency (DEA) Technology Data catalogue.

Source: "Technology Data for Generation of Electricity and District Heating",
data sheet version 0019, https://ens.dk/en/node/3449 (file
"technology_data_for_el_and_dh - 0019.xlsx").

For each model group this extracts investment cost, fixed and variable O&M,
lifetime and full-load hours, then computes the two cost adders used by the
alternative merit orders studied in research/merit_order_research.md:

    fixed O&M adder (EUR/MWh)   = fixed O&M / full-load hours               (option A)
    full-cost adder (EUR/MWh)   = (investment x CRF + fixed O&M) / full-load hours
                                                                             (option B)
    CRF (capital recovery factor) = r / (1 - (1 + r)^-lifetime)

The adders are added to the short-run marginal cost (SRMC: fuel + CO2 +
variable O&M). For wind and solar SRMC = variable O&M, so SRMC + full-cost
adder is their levelised cost of electricity (LCOE).

Usage:  python research/technology_costs.py
Output: research/technology_costs.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
XLSX_URL = "https://ens.dk/media/8615/download"
XLSX = ROOT / "data" / "raw" / "dea_technology_data_0019.xlsx"
OUT = Path(__file__).with_name("technology_costs.csv")

# Gaps in the DEA sheets, filled by ASSUMPTION: PV has no variable O&M, and
# the oil gas turbine sheet gives no lifetime.
FILL = {"solar": {"variable_om_eur_per_mwh": 0.0}, "oil_gas_reserve": {"lifetime_y": 25.0}}

# Discount rates (real) for the LCOE: the DEA's socio-economic rate and a
# typical private investor rate. ASSUMPTION.
DISCOUNT_RATES = {"4pct": 0.04, "7pct": 0.07}

# Model group -> (DEA worksheet, data year). Thermal plants use the 2020 data
# (closest to the existing fleet); wind and solar use 2025.
MAPPING = {
    "onshore": ("20 Onshore turbines", 2025),
    "offshore": ("21 Offshore Wind AC Fixed", 2025),
    "solar": ("22 Utility-scale PV", 2025),
    "coal_njv3": ("01 Coal CHP", 2020),
    "coal_fv7": ("01 Coal CHP", 2020),
    "biomass_large": ("09b Wood Pellets, Large 40 degr", 2020),
    "biomass_small": ("09a Wood Chips, Medium", 2020),
    "gas_large": ("05 Gas turb. CC, steam extract.", 2020),
    "large_closed_q1": ("05 Gas turb. CC, steam extract.", 2020),
    "gas_small": ("06 Gas engines, natural gas", 2020),
    "waste_chp": ("08 WtE CHP, Large, 40 degree", 2020),
    "oil_gas_reserve": ("52 OCGT - Light fuel oil", 2020),
}

PARAMS = {
    "investment_meur_per_mw": "Nominal investment (*total) [MEUR/MW_e]",
    "fixed_om_eur_per_mw_y": "Fixed O&M (*total) [EUR/MW_e/y]",
    "variable_om_eur_per_mwh": "Variable O&M (*total) [EUR/MWh_e]",
    "lifetime_y": "Technical lifetime [years]",
    "full_load_hours_dea": "Average annual full-load hours [MWh_e/MW_e]",
}

# Full-load hours actually observed for the Danish fleet in 2025 (capacity
# factor x 8760, from data_analysis/figures/baseline/wind_solar_profiles.csv).
# Thermal plants have no single value; ASSUMPTION: 4,000 h for CHP, 500 h for
# peakers, 7,500 h for waste.
FLH_2025 = {
    "onshore": 0.230 * 8760, "offshore": 0.400 * 8760, "solar": 0.114 * 8760,
    "coal_njv3": 4000, "coal_fv7": 4000, "biomass_large": 4000, "biomass_small": 4000,
    "gas_large": 2000, "large_closed_q1": 2000, "gas_small": 2000,
    "waste_chp": 7500, "oil_gas_reserve": 500,
}


def download() -> None:
    if XLSX.exists():
        return
    XLSX.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(XLSX_URL, timeout=300)
    r.raise_for_status()
    XLSX.write_bytes(r.content)


def crf(rate: float, lifetime: float) -> float:
    return rate / (1 - (1 + rate) ** -lifetime)


def main() -> pd.DataFrame:
    download()
    d = pd.read_excel(XLSX, sheet_name="alldata_long", header=1, engine="openpyxl")
    d = d[d["est"] == "ctrl"]  # central estimate
    rows = {}
    for group, (sheet, year) in MAPPING.items():
        s = d[(d["ws"] == sheet) & (d["year"] == year)]
        row = {"dea_sheet": sheet, "data_year": year}
        for key, par in PARAMS.items():
            v = s.loc[s["par"] == par, "val"]
            row[key] = float(v.iloc[0]) if len(v) else float("nan")
        price_year = s.loc[s["par"] == PARAMS["investment_meur_per_mw"], "priceyear"]
        row["price_year"] = int(price_year.iloc[0]) if len(price_year) else None
        rows[group] = row
    t = pd.DataFrame(rows).T
    t["full_load_hours_2025"] = pd.Series(FLH_2025)
    for group, values in FILL.items():
        for key, v in values.items():
            t.loc[group, key] = v

    num = ["investment_meur_per_mw", "fixed_om_eur_per_mw_y", "variable_om_eur_per_mwh",
           "lifetime_y", "full_load_hours_2025"]
    t[num] = t[num].astype(float)
    t["fixed_om_adder_eur_per_mwh"] = t["fixed_om_eur_per_mw_y"] / t["full_load_hours_2025"]
    for name, r in DISCOUNT_RATES.items():
        annuity = t["investment_meur_per_mw"] * 1e6 * [crf(r, L) for L in t["lifetime_y"]]
        t[f"full_cost_adder_{name}_eur_per_mwh"] = (annuity + t["fixed_om_eur_per_mw_y"]) \
            / t["full_load_hours_2025"]
    t.index.name = "group"
    t.round(2).to_csv(OUT)
    return t


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    t = main()
    print(t[["investment_meur_per_mw", "fixed_om_eur_per_mw_y", "variable_om_eur_per_mwh",
             "lifetime_y", "full_load_hours_2025", "fixed_om_adder_eur_per_mwh",
             "full_cost_adder_4pct_eur_per_mwh", "full_cost_adder_7pct_eur_per_mwh",
             "price_year"]].round(1).to_string())
