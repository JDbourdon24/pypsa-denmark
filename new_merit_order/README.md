# New merit order

The last part of the project. With more wind, the model price falls toward zero
and wind cannot pay back its investment (see
[`research/merit_order_research.md`](../research/merit_order_research.md)).
This folder re-runs the three wind scenarios under four pricing methods and
compares them against one threshold: **the price new wind needs to recover its
cost.**

## How to run

```bash
python data/download.py
python research/technology_costs.py
python new_merit_order/run.py
python new_merit_order/sweep.py
python new_merit_order/plot.py
```

`run.py` solves 9 models (3 scenarios × methods SRMC, A, B; D re-uses the SRMC
dispatch). `sweep.py` solves 36 more (12 wind shares from 47% to 100% × 3) for
the line chart. Results go to `results/`, figures to `figures/`.

## The four methods

| Method | What each plant offers | Market price | What wind is paid |
|---|---|---|---|
| **Today: SRMC** | Short-run marginal cost: fuel + CO₂ + variable O&M (wind, solar: 0) | Marginal offer | Market price |
| **A: SRMC + fixed O&M** | SRMC + fixed O&M ÷ full-load hours | Marginal offer | Market price |
| **B: full cost (LCOE) bids** | SRMC + (annualised investment + fixed O&M) ÷ full-load hours | Marginal offer | Market price |
| **D: two-sided CfD** | SRMC (same dispatch as today) | Same as today | Strike price K = LCOE: topped up when the price is below K, paid back when above |

A and B change the merit order itself. D keeps the merit order and changes
the payment afterwards; the net CfD payment is added to the consumer bill.

**Threshold: 70 €/MWh**, the wind LCOE weighted by onshore and offshore
output. It comes from DEA Technology Data v0019, a 7% real discount rate and
the 2025 Danish full-load hours. It is close to the strike prices of Denmark's
2026 offshore CfD tender (67.6 and 72.7 €/MWh).

Cost adders per technology are in
[`research/technology_costs.csv`](../research/technology_costs.csv). The
discount rate is in `config/config.yaml` (`new_merit_order.discount_rate`).

## Main figure

![Price comparison](figures/01_price_comparison.png)

| €/MWh | Baseline (wind 47%) | Wind 70% | Wind 90% |
|---|---|---|---|
| **Price received by wind** | | | |
| Today: SRMC | 77 | 11 | 5 |
| A: SRMC + fixed O&M | 91 | 24 | 17 |
| B: full cost bids | 142 | 86 | 77 |
| D: two-sided CfD | 70 | 72 | 71 |
| **Price paid by consumers** | | | |
| Today: SRMC | 80 | 19 | 11 |
| A: SRMC + fixed O&M | 95 | 32 | 23 |
| B: full cost bids | 145 | 92 | 82 |
| D: two-sided CfD | 73 | 64 | 62 |

### Prices as wind grows (line chart)

![Price vs wind share](figures/04_price_vs_wind_share.png)

Each point is a full-year model run. What it shows:

- **SRMC and A** fall below the threshold almost immediately, from about 50%
  wind. The largest fall is between 47% and 55%: at 2025 levels, demand is
  just covered by must-run plants and fixed imports, so a little more wind
  pushes many hours into surplus (zero-price hours go from 937 to 4,292).
- **B** stays above the threshold up to 100% wind, but it gets there by
  charging consumers the most (77–145 €/MWh).
- **D** keeps wind at about 70 €/MWh at every share, and consumers pay 59–73
  €/MWh. Wind's average dips slightly below 70 at 95–100% only because of
  the output mix: more offshore (strike 81) is curtailed than onshore (strike
  60).

![Price duration at wind 90%](figures/02_price_duration_90.png)

![Side effects](figures/03_side_effects.png)

## What works

| Criterion | Today: SRMC | A | B | D |
|---|---|---|---|---|
| Wind paid at least 70 €/MWh at 70–90% wind | ✗ (5–11) | ✗ (17–24) | ✓ (77–86) | ✓ (71–72) |
| Price paid by consumers at 90% wind | 11 | 23 | 82 | 62 |
| Efficient dispatch: same CO₂ and operating cost as today | ✓ | ✗ CO₂ +23 to +50% | ✗ CO₂ +23 to +54% | ✓ |
| No windfall to plants that are already paid off | n/a | partial | ✗ every plant paid the marginal LCOE | ✓ clawback above K |
| Wind fleet cost recovery at 90% wind (revenue ÷ full cost) | 5% | 16% | 71% | 70% |
| Stable in a competitive market | ✓ | ✗ needs a regulator | ✗ needs a regulator | ✓ |
| Used in practice | ✓ EU day-ahead market | ✗ | ✗ cost-based pools only | ✓ EU rule from 2027, DK, UK, DE |

### Findings

1. **SRMC cannot finance wind at high shares.** Wind earns 11 €/MWh at 70%
   and 5 €/MWh at 90%, far below its 70 €/MWh cost. Consumers pay very little,
   but nobody would build the wind farms that make the low price possible.
2. **A does not solve the problem.** Fixed O&M is a small part of wind's cost
   (9–13 €/MWh). The price floor rises, but wind still earns a quarter of
   what it needs.
3. **B pays wind enough, but it is the most expensive method and it breaks
   dispatch.**
   - The price is set by the full cost of the marginal plant, and every plant
     is paid that. In the baseline, wind earns 211% of its cost.
   - Adding investment cost changes the order between plants. Coal has a low
     investment cost per MWh and biomass a high one. Under A and B, coal runs
     more and small biomass CHP less, so **CO₂ rises by up to half** and the
     real operating cost rises, although nothing physical has changed.
4. **D works best.** Dispatch, CO₂ and curtailment are identical to today
   (efficient). Wind receives its strike price, and when market prices are
   high it pays back (baseline: wind 70 instead of 77 €/MWh, consumers 73
   instead of 80). At 90% wind consumers pay 62 €/MWh, 20 less than under B,
   and the gap between the market price and the strike price is paid through
   a CfD levy of 1.7 bn€ a year.
5. **Even B and D recover only about 70% of wind's cost at 90% wind.** A
   third of wind output is curtailed, and a curtailed MWh earns nothing. The
   LCOE assumes every available MWh is sold, so a strike price set at the
   uncurtailed LCOE is too low. **Curtailment is a cost of building more
   wind than the system can use**, whatever the pricing rule. Storage,
   electrification of heat and transport, and interconnection would reduce it.

## Hypotheses and limits

- Costs are new-build costs (DEA Technology Data v0019, 2020 euros; solar
  2025 euros), applied to the whole fleet: a long-run view. Existing plants
  have partly paid off their investment.
- Thermal full-load hours used for the adders are assumptions (CHP 4,000 h,
  gas 2,000 h, waste 7,500 h, oil 500 h). Wind and solar use their 2025 real
  capacity factors.
- The CfD covers all wind and solar, with an hourly reference price and
  payment also during zero and negative prices. No payment for curtailed
  energy.
- Wind and solar offer 0 in the SRMC run (H4.1), so how curtailment is split
  between onshore, offshore and solar is arbitrary. Compare wind as a whole,
  not onshore against offshore.
- CHP heat revenue is not modelled, so thermal cost recovery (11–74%) is
  understated.
- Must-run (H5.6), fixed net imports and the 2025 weather are kept as in the
  main model.

## Files

| File | Content |
|---|---|
| `run.py` | Builds the network from `main.py`, applies each method, solves, computes indicators |
| `sweep.py` | Wind-share sweep 47–100% for the line chart |
| `plot.py` | Figures 01–04 |
| `results/comparison.csv` | All indicators, scenario × method |
| `results/cost_recovery.csv` | Revenue, full cost and cost recovery per technology |
| `results/sweep.csv` | All indicators, wind share × method (line chart data) |
| `results/threshold.csv` | Discount rate, LCOE per technology, the threshold |
| `results/<scenario>_<method>/` | Summary, cost recovery and hourly price and dispatch for each run |
