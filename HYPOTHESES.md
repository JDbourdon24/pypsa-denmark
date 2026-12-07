# Modelling hypotheses: baseline 2025

Every assumption in the baseline model, grouped by type. Each one is marked
with where it comes from:

- **Data**: taken directly from a downloaded dataset
- **Estimate**: chosen by us; check and replace with better numbers if available
- **Simplification**: a deliberate modelling choice that leaves something out

## 1. Market and economic hypotheses

| # | Hypothesis | Type | Effect on results |
|---|---|---|---|
| E1 | **Perfect competition:** every plant bids its marginal cost, and the price each hour is the marginal cost of the last plant needed (the shadow price of the energy balance). | Simplification | No strategic bidding or scarcity mark-ups, so price spikes are missed. |
| E2 | **Demand is inelastic:** consumption is fixed each hour and does not react to price. | Simplification | Electric boilers, heat pumps and flexible industry can't shift. |
| E3 | **No taxes, subsidies or support schemes** in plant costs. | Simplification | Renewable subsidies that make plants keep producing at negative prices aren't represented. |
| E4 | **Wind and solar cost 0 €/MWh** to run. | Simplification | When wind and solar are in surplus the price falls to ≈ 0, not below zero. |
| E5 | **Value of lost load = 3,000 €/MWh:** a "load shedding" generator at this price guarantees the model always solves. | Estimate | Never used in the 2025 baseline. |

## 2. System and network hypotheses

| # | Hypothesis | Type | Effect on results |
|---|---|---|---|
| S1 | **One node for all of Denmark:** DK1 and DK2 are merged, and the Great Belt link (600 MW) is not modelled. | Simplification | One national price. Compared with the consumption-weighted average of DK1 and DK2. |
| S2 | **Net imports are fixed** at their actual hourly 2025 values (Norway, Sweden, Germany, Netherlands, Great Britain). | Simplification | **The main limitation.** Imports don't react to price, so hourly prices are flat (correlation 0.33 with actual). Replaced by interconnectors in step 3. |
| S3 | **No grid constraints inside Denmark.** | Simplification | No internal congestion. |
| S4 | **Hourly resolution,** 8,760 hours in UTC, all hours solved at once. | Simplification | The real day-ahead market moved to 15-minute steps on 1 Oct 2025; those prices are averaged to the hour for comparison. |
| S5 | **No storage** (batteries, pumped hydro, heat storage). | Simplification | Denmark has very little; hours are effectively independent. |
| S6 | **No reserves or balancing markets.** | Simplification | Capacity held back for reserves is not removed. |

## 3. Demand hypotheses

| # | Hypothesis | Type |
|---|---|---|
| D1 | Demand on Danish plants = **gross consumption − net imports − hydro and unclassified production**, from Energinet `ProductionConsumptionSettlement`. | Data |
| D2 | Gross consumption already includes grid losses, power-to-heat (electric boilers and heat pumps, 2.7 TWh) and self-consumed production. | Data |
| D3 | Self-consumed production is counted as supply (thermal or solar). Without it the balance does not close; with it, the remaining gap is 3.7 MW on average. | Data |

## 4. Wind and solar hypotheses

| # | Hypothesis | Type | Effect on results |
|---|---|---|---|
| R1 | Hourly output = **measured 2025 production** (Energinet), not simulated from weather. | Data | Reproduces 2025 exactly. |
| R2 | Installed capacity = Energinet `CapacityPerMunicipality`, monthly. Year-end: onshore 4,878 MW, offshore 2,648 MW, solar 4,956 MW. | Data | |
| R3 | Model availability per hour = actual output ÷ year-end capacity. Capacity growth during the year is folded into the profile. | Simplification | Output matches 2025 when the scale factor is 1. |
| R4 | Measured output **already includes real curtailment** (e.g. offshore farms stopping at negative midday prices in spring and summer). | Simplification | Slightly understates available wind, especially offshore at midday. |
| R5 | Scaling wind (`--wind-scale`) multiplies the **same 2025 hourly profile.** | Simplification | Assumes new turbines have the same profile and output as existing ones, and that 2025 weather is representative. |

## 5. Thermal plant hypotheses

### 5.1 Fleet (`production/thermal_fleet.csv`)

Group totals are matched to Energinet's thermal capacity data: units of
100 MW and above total 3,722 MW until March and 3,072 MW from April; units
below 100 MW total about 2,395 MW. How that capacity is split into groups is
our estimate.

| Group | MW | Fuel | Efficiency | Variable O&M (€/MWh) | CHP must-run | Type |
|---|---|---|---|---|---|---|
| Coal: Nordjyllandsværket 3 | 410 | Coal | 43% | 3.5 | Yes | Estimate |
| Coal: Fynsværket 7 | 362 | Coal | 40% | 3.5 | Yes | **Estimate:** assumed to close 31 Mar 2025 |
| Large biomass CHP (Avedøre, Studstrup 3, Amager, Skærbæk) | 1,700 | Wood pellets/chips | 38% | 4.0 | Yes | Estimate |
| Large gas (Avedøre 2 gas, Silkeborg…) | 600 | Gas | 45% | 2.5 | No | Estimate |
| Oil/gas peakers (Kyndby, Masnedø…) | 354 | Oil | 32% | 5.0 | No | Estimate |
| Large units closed 31 Mar | 296 | Gas | 38% | 3.0 | No | **Estimate:** unidentified units |
| Waste-to-energy CHP | 350 | Waste | 22% | 0 | Yes | Estimate |
| Small biomass/biogas CHP | 650 | Wood chips/straw/biogas | 30% | 5.0 | Yes | Estimate |
| Small gas CHP and industrial | 1,395 | Gas | 40% | 6.0 | Yes | Estimate |

Further hypotheses:

- **T1:** plants are aggregated into groups. There is no unit commitment:
  no start-up costs, minimum up/down times or ramp limits. (Simplification)
- **T2:** no planned or unplanned outages. Full capacity is available every
  hour, except the units closed on 31 March. (Simplification)
- **T3:** constant efficiency at all output levels. (Simplification)

### 5.2 Marginal cost

Marginal cost (€/MWh of electricity) = (fuel price + CO₂ price × emission factor) ÷ efficiency + variable O&M

| Input | Value | Type |
|---|---|---|
| Natural gas | Daily Danish gas price (EEX spot index), 30–53 €/MWh monthly average in 2025 | Data (Energinet `GasDailyBalancingPrice`) |
| Coal | 11.5 €/MWh fuel (API2 ≈ 100 $/t) | Estimate |
| Large biomass | 35 €/MWh fuel | Estimate |
| Small biomass | 25 €/MWh fuel | Estimate |
| Waste | −10 €/MWh fuel (plants are paid to take waste) | Estimate |
| Oil | 55 €/MWh fuel | Estimate |
| CO₂ price | Monthly, 65–82 €/t (Jan 78, Feb 75, Mar 68, Apr 65, May 70, Jun 73, Jul 70, Aug 71, Sep 76, Oct 78, Nov 80, Dec 82) | **Estimate:** check against EEX monthly averages |
| Emission factors (t CO₂ per MWh fuel) | Coal 0.341, gas 0.202, oil 0.267, biomass 0, waste 0 | Data (Danish Energy Agency standard factors) |

Resulting 2025 average marginal costs: waste −45, small biomass 88, coal 89–95,
large biomass 96, large gas 120, small gas 138, oil peakers 238 €/MWh.

- **T4:** **no heat credit for CHP.** The full fuel cost is charged to
  electricity, although CHP plants also sell heat. This overstates CHP
  electricity costs. (Simplification)
- **T5:** biomass and waste are treated as CO₂-neutral (outside the EU ETS
  cost). (Simplification)

### 5.3 CHP must-run

- **M1:** each month, thermal plants must produce at least the **5th
  percentile of their actual output in that month.** This floor represents
  heat-driven generation (heat demand is not modelled directly). (Estimate,
  calibrated on data)
- **M2:** waste plants cover the floor first, up to 85% of their capacity. The
  rest is shared among the other CHP groups in proportion to their capacity.
  (Estimate)
- **M3:** the floor is never higher than demand in that hour. (Simplification,
  keeps the model solvable)

## 6. Validation hypotheses

| # | Hypothesis | Type |
|---|---|---|
| V1 | Actual price = Energinet `Elspotprices` (hourly, Jan–Sep) and `DayAheadPrices` (15-minute, averaged to hourly, Oct–Dec). | Data |
| V2 | National actual price = DK1 and DK2 prices weighted by each area's gross consumption in that hour. | Simplification |
| V3 | The model is judged on annual and monthly averages, hourly correlation, mean absolute error, zero-price hours and thermal output. | Choice |

## Most important to check

1. **CO₂ prices (monthly):** they move coal against gas and biomass, and so
   the price level.
2. **Biomass fuel price:** biomass sets the price 43% of the time.
3. **Which units closed on 1 April 2025** (Fynsværket 7 assumed).
4. **Fixed net imports (S2):** this structural limit is the reason hourly
   prices don't match, and step 3 will remove it.
5. **No CHP heat credit (T4):** a more realistic CHP cost would lower the
   price in winter.
