# Model hypotheses: PyPSA Denmark, baseline 2025

Type: **Data** = taken from an Energinet dataset; **Assumption** = set by the
author; **Structural** = follows from how the model is built.

## 1. General structure

| ID | Hypothesis | Type |
|---|---|---|
| H1.1 | **Single node** for Denmark: DK1 and DK2 are aggregated; no internal grid and no congestion. | Structural |
| H1.2 | **One year (2025)**, 8,760 hourly time steps. | Structural |
| H1.3 | **Linear optimisation** (HiGHS solver) minimising total production cost. The hourly price is the **marginal cost**, i.e. the dual of the supply–demand balance at the node. | Structural |
| H1.4 | **No link between hours:** no storage, ramping, start-ups or minimum up/down times. | Structural |
| H1.5 | **Perfect competition:** each plant bids its marginal cost; no market power or strategic bidding. | Structural |
| H1.6 | **Perfect information:** wind, solar and demand are known for every hour (no forecast error). | Structural |
| H1.7 | **Day-ahead market only:** no intraday, balancing or ancillary-service markets. | Structural |

## 2. Time and data

| ID | Hypothesis | Type |
|---|---|---|
| H2.1 | Input data come from Energinet's Energi Data Service: `ProductionConsumptionSettlement`, `CapacityPerMunicipality`, `GasDailyBalancingPrice`, `Elspotprices` (Jan–Sep) and `DayAheadPrices` (Oct–Dec). | Data |
| H2.2 | Production and consumption data are **assumed exact and complete**; the code only checks that all 8,760 hours are present. | Assumption |
| H2.3 | Actual prices are used **for validation only**, not to calibrate the model. | Structural |
| H2.4 | The reference price is a **national price**: DK1 and DK2 prices weighted by each zone's hourly gross consumption. | Assumption |

## 3. Demand and exchanges

| ID | Hypothesis | Value | Type |
|---|---|---|---|
| H3.1 | **Model demand = gross consumption − net imports − "other" production.** Other production (hydro and unclassified) is subtracted from demand, not modelled as a plant. | Mean 3,770 MW; max 8,251 MW; min 356 MW; total 33.0 TWh (vs 40.5 TWh gross consumption). Other production: 0.07 TWh | Assumption |
| H3.2 | Gross consumption includes **grid losses, electric boilers, heat pumps and self-consumption**, all treated as fixed demand. | — | Data |
| H3.3 | **Net imports are fixed at their actual 2025 hourly values** (sum of Norway, Sweden, Germany, Netherlands, Great Britain). They do not respond to price or scenario. Imports are treated as a **fixed injection, not as an interconnection**. | 7.4 TWh net import over the year | Assumption |
| H3.4 | The supply–demand gap in the actual data (`balance_residual`) is **not corrected**. | Mean 3.7 MW, max 10.8 MW (0.03 TWh/year) | Assumption |

## 4. Wind and solar

| ID | Hypothesis | Value | Type |
|---|---|---|---|
| H4.1 | Three generators: **onshore wind, offshore wind, solar** (grid-connected + self-consumed), all at **zero marginal cost**. | 0 €/MWh | Assumption |
| H4.2 | **No subsidies and no negative bids:** the model price cannot fall below 0; curtailment is free. | — | Structural |
| H4.3 | **Hourly profile = actual 2025 output ÷ year-end installed capacity**, bounded between 0 and 1. Not a weather simulation. | Onshore 4,878 MW; offshore 2,648 MW; solar 4,956 MW | Assumption |
| H4.4 | At zero price, **the split of curtailment between onshore, offshore and solar is arbitrary** (solver choice); per-technology figures in those hours have no economic meaning. | — | Structural |
| H4.5 | No grid, connection or distance constraints between wind and solar parks. | — | Structural |

## 5. Thermal fleet

| Group | Capacity (MW) | Fuel | Efficiency | Variable O&M (€/MWh) | CHP | Avg. marginal cost (€/MWh) |
|---|---|---|---|---|---|---|
| `waste_chp` | 350 | Waste | 22% | 0 | Yes | −45.5 |
| `biomass_small` | 650 | Decentral biomass | 30% | 5 | Yes | 88.3 |
| `coal_njv3` | 410 | Coal | 43% | 3.5 | Yes | 88.8 |
| `coal_fv7` | 362 | Coal | 40% | 3.5 | Yes | 95.2 |
| `biomass_large` | 1,700 | Central biomass | 38% | 4 | Yes | 96.1 |
| `gas_large` | 600 | Gas | 45% | 2.5 | No | 120.0 |
| `gas_small` | 1,395 | Gas | 40% | 6 | Yes | 138.2 |
| `large_closed_q1` | 296 | Gas | 38% | 3 | No | 142.2 |
| `oil_gas_reserve` | 354 | Oil | 32% | 5 | No | 238.5 |
| **Total** | **6,117** | | | | | |

| ID | Hypothesis | Type |
|---|---|---|
| H5.1 | Plants are **grouped by fuel and size**: one group represents several real units with no distinction between them. | Assumption |
| H5.2 | Group capacities target Energinet's totals: 3,722 MW of units ≥ 100 MW until March and 2,395 MW of smaller units. After the 1 April closures the groups total 3,064 MW vs 3,072 MW published (8 MW unallocated). *To be reviewed with the modelling of closures during the year.* | Assumption |
| H5.3 | **100% availability** while a group is in service: no outages, maintenance or seasonal unavailability. | Assumption |
| H5.4 | **Constant electrical efficiency** at any load level. | Assumption |
| H5.5 | **Marginal cost = (fuel price + CO₂ price × emission factor) ÷ efficiency + variable O&M.** Constant within a day for gas, and over the year for other fuels. | Assumption |
| H5.6 | **No start-up costs, ramp limits, minimum up/down times or technical minimum load**, apart from the must-run floor (H6.1). | Structural |
| H5.7 | **Efficiency covers electricity only:** CHP heat has no value or cost credit, so all fuel use is charged to electricity. CHP marginal costs and CO₂ emissions are therefore overestimated. | Structural |
| H5.8 | **No investment and no endogenous closure:** the fleet is fixed. | Structural |

## 6. Combined heat and power (must-run)

| ID | Hypothesis | Type |
|---|---|---|
| H6.1 | **Heat demand is not modelled.** It is replaced by a **minimum production floor** (`p_min_pu` in PyPSA) on the groups flagged as CHP. `p_min_pu` is the share of a group's capacity it must produce in a given hour: for example, `p_min_pu = 0.2` on a 1,000 MW group forces at least 200 MW of output, whatever the price. This reproduces the electricity CHP plants generate because heat demand keeps them running. | Structural |
| H6.2 | The floor is derived from the **actual 2025 system** (which had already reacted to prices) and stays **identical in every scenario**: it does not adapt when wind capacity increases. | Structural |

## 7. Fuels and CO₂

| ID | Hypothesis | Value | Type |
|---|---|---|---|
| H7.1 | **Gas price:** daily Danish EEX spot index, applied to every hour of the local day. Missing days filled forward then backward. | 29 to 59.9 €/MWh (mean 38) | Data |
| H7.2 | **Coal price** | 11.5 €/MWh (API2 ≈ 100 USD/t, 8.14 MWh/t), constant | Assumption |
| H7.3 | **Central biomass price** | 35 €/MWh, constant | Assumption |
| H7.4 | **Decentral biomass price** | 25 €/MWh, constant | Assumption |
| H7.5 | **Waste price** (gate fee received), giving a **negative** marginal cost of −45.5 €/MWh | −10 €/MWh, constant | Assumption |
| H7.6 | **Oil price** | 55 €/MWh, constant | Assumption |
| H7.7 | **CO₂ price** (EU ETS allowances), one value per month, approximate | Jan–Dec: 78, 75, 68, 65, 70, 73, 70, 71, 76, 78, 80, 82 €/t | Assumption |
| H7.8 | **Emission factors** (Danish Energy Agency standard values) | Coal 0.341; gas 0.202; oil 0.267; biomass 0; waste 0 t CO₂/MWh fuel | Data |
| H7.9 | Fuel prices other than gas **do not vary over the year**; no energy taxes or premiums. | Constant | Assumption |

## 8. Not modelled

| Element | What is excluded |
|---|---|
| Interconnections | No links or neighbouring prices; exchanges are a fixed quantity (H3.3). |
| Storage | Batteries, hydro reservoirs (Norway, Sweden), heat storage, hydrogen. |
| Demand flexibility | Demand response, smart charging, electric boilers, heat pumps. |
| Grid | DK1/DK2 split and the internal grid. |
| Dynamic constraints | Ramping, start-ups, minimum load, reserves. |
| Markets | Intraday, balancing, ancillary services, capacity markets, subsidies. |
| Heat | Heat demand, production and storage (replaced by the must-run floor). |
| Long-term evolution | Investments, closures, demand changes, other weather years. |
| Uncertainty | Deterministic model; no price or weather scenarios. |

## 9. Wind scenario (`--wind-scale`)

| ID | Hypothesis | Type |
|---|---|---|
| H9.1 | **Nothing else changes** when wind is scaled: demand, net imports, thermal fleet, must-run floor, fuel prices and solar stay at baseline values. | Structural |

## 10. Indicators

| ID | Indicator | Definition | Type |
|---|---|---|---|
| H10.1 | **Model price** | Dual of the balance constraint at node `DK` (€/MWh) | Structural |
| H10.2 | **Capture price** | Σ(output × price) ÷ Σ output, on dispatched output (after curtailment). Biased in high-curtailment scenarios because of H4.4. | Structural |
| H10.3 | **Hours at price ≤ 0** | Threshold 0.01 €/MWh for the model; 0 for actual prices | Assumption |
| H10.4 | **Volatility** | Standard deviation of the hourly price only | Assumption |
| H10.5 | **CO₂ emitted** | Σ(thermal output ÷ efficiency × emission factor). Overestimated for CHP (H5.7); biomass emissions not counted. | Structural |

## 11. Parameters to validate

| # | Parameter | Where |
|---|---|---|
| 1 | Coal, biomass (2 levels), waste and oil prices | `config/config.yaml` |
| 2 | Monthly CO₂ prices | `config/config.yaml` (`co2_price_monthly`) |
| 3 | Electrical efficiencies and O&M costs of the 9 groups | `production/thermal_fleet.csv` |
| 4 | Grouping of plants and identity of `large_closed_q1` | `production/thermal_fleet.csv` |
| 5 | Closure of `coal_fv7` on 31 March 2025 | `production/thermal_fleet.csv` |
| 6 | Value of lost load (3,000 €/MWh), no effect while unused | `config/config.yaml` |
