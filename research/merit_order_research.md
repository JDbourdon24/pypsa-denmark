# The merit order under high renewables: why prices fall to zero and how pricing could change

Research for the final section of the project. It explains why the model price
collapses when wind is added, reviews what is being done about it in Europe
today, and defines the three alternative pricing rules we will test:

- **Option A:** short-run marginal cost + fixed O&M (single market, merit order changed)
- **Option B:** long-run cost / LCOE bidding (single market, merit order changed)
- **Option D:** two-sided contract for difference (merit order unchanged, settlement changed)

Cost data come from the Danish Energy Agency's Technology Data catalogue; see
[`technology_costs.py`](technology_costs.py) and
[`technology_costs.csv`](technology_costs.csv).

---

## 1. Starting point: what our model showed

| | Baseline (wind 47%) | Wind 70% | Wind 90% |
|---|---|---|---|
| Average price | 79.8 €/MWh | 25.7 €/MWh | 16.2 €/MWh |
| Hours at price ≈ 0 | 937 (11%) | 6,234 (71%) | 7,161 (82%) |
| Wind capture price | 76.7 €/MWh | 11.4 €/MWh | 5.5 €/MWh |
| Wind + solar curtailed | 0.3% | 19.9% | 34.5% |

New wind costs about 45–60 €/MWh onshore and 58–77 €/MWh offshore to build
and run (section 5). At a capture price of 5–11 €/MWh it can never recover
that cost. **The more wind is built, the less each turbine earns.** That is
the problem this section studies.

## 2. How the merit order works

### 2.1 The mechanism

The day-ahead market (EU-wide price coupling, SDAC) runs a **uniform-price
auction** every hour (every 15 minutes since October 2025):

1. Each generator offers a quantity and a price.
2. Offers are sorted from cheapest to most expensive: the **merit order**.
3. The market goes up the merit order until supply meets demand.
4. **Every** accepted generator is paid the price of the **last** offer needed
   (the marginal unit), not its own offer.

In a competitive market, the best strategy is to offer at your **short-run
marginal cost (SRMC)**: the extra cost of producing one more MWh. Offering
higher risks not being dispatched; offering lower risks running at a loss.

### 2.2 How SRMC is calculated

SRMC (€/MWh) = (fuel price + CO₂ price × emission factor) ÷ efficiency + variable O&M

This is exactly the formula in our model (`production/thermal.py`, H5.5). It
contains only costs that change with output: fuel, CO₂ allowances and variable
maintenance. It **excludes** everything that is paid whether the plant runs or
not:

| Cost | In SRMC? |
|---|---|
| Fuel | Yes |
| CO₂ allowances | Yes |
| Variable O&M (wear, consumables) | Yes |
| Fixed O&M (staff, insurance, scheduled maintenance, land rent) | **No** |
| Investment (capital cost, interest, return to investors) | **No** |

### 2.3 Why the price goes to zero

Wind and solar burn no fuel and emit no CO₂, so their SRMC is only variable
O&M, about 0–4 €/MWh (and 0 in our model, H4.1). When wind and solar alone
can cover demand, the marginal unit is a wind farm and the price is ≈ 0. In
practice it can even go negative, when producers receive a subsidy per MWh
produced, or when inflexible plants pay to keep running.

Plants earn money only from the **inframarginal rent**: the gap between the
market price and their own SRMC. That rent is what has to pay for fixed costs
and investment.

- With a mix of fuel-based plants, the rent comes from hours when a more
  expensive plant sets the price (and from scarcity hours).
- With a lot of wind, most hours are set by wind itself. The rent of wind is
  then zero in exactly the hours when wind produces most.

This is the **merit-order effect** (Sensfuß et al., 2008): renewables push
expensive plants out of the merit order and lower the price. Its downside for
renewables is **cannibalisation**: Hirth (2013) estimates that the value of
wind falls from about 110% of the average price to 50–80% when wind reaches
30% of consumption, and solar reaches similar levels at about 15%. Our 2025
data show the same thing: wind earned 85% of the average price, solar 62%.

### 2.4 Is a zero price "wrong"?

Not in the short run. In an hour with surplus wind, one more MWh really costs
nothing to produce, so a price of zero gives the right signal for using
electricity (and for curtailing). The flaw is in the long run:

- **Missing money:** an energy-only market priced at SRMC does not, on its
  own, raise enough revenue to pay for the capacity the system needs. Joskow
  (2008) and Cramton, Ockenfels & Stoft (2013) discuss this for thermal plants
  and scarcity pricing. Hogan (2005) argues that correct scarcity prices could
  close the gap.
- **For wind and solar the gap is structural.** Almost all of their cost is
  investment, almost none is SRMC. A price based on SRMC pays them back only
  if enough other hours are set by expensive fuel plants, and adding more wind
  removes exactly those hours.

So the research question is: **SRMC pricing dispatches plants efficiently,
but it does not recover the cost of zero-marginal-cost technologies. Can a
different pricing rule do both?**

## 3. What is being done about it

### 3.1 European Union

| Measure | What it does | Status |
|---|---|---|
| **Electricity market design reform**, Regulation (EU) 2024/1747 | Keeps the uniform SRMC-based day-ahead market. Requires **direct price support for new wind, solar, geothermal, run-of-river hydro and nuclear to take the form of two-sided CfDs** (or equivalent), Article 19d. Promotes long-term PPAs (power purchase agreements). | In force since 16 July 2024. CfD obligation applies after a three-year transition, i.e. from July 2027. Commission guidance on CfD design: C/2025/6701 (December 2025). |
| **Inframarginal revenue cap**, Council Regulation (EU) 2022/1854 | During the 2022 energy crisis, capped the market revenue of "inframarginal" producers (renewables, nuclear, lignite) at **180 €/MWh**; the excess was collected by states. Did not change the market price itself. | Temporary emergency measure (from December 2022, 2023). |
| **Iberian exception** (Spain, Portugal) | Capped the gas price used by power plants, lowering the marginal price; consumers paid the compensation to gas plants. | Temporary, 2022–2023. |
| **Greek "split market" proposal** | Two pools: renewables, hydro and nuclear paid at their levelised cost through CfDs; fossil plants in a separate market at SRMC. | Proposed to the EU Council in July 2022; not adopted. |

The EU chose **not** to change the merit order itself. It keeps SRMC pricing
for dispatch and changes **how renewables are paid** (CfDs, PPAs).

### 3.2 Denmark

- **2024:** the 3 GW offshore wind tender (without subsidy, with mandatory
  state co-ownership) **received no bids**.
- **2025:** relaunched as a **two-sided CfD** tender for at least 2.8 GW over
  three sites (Hesselø, North Sea I Mid, North Sea South). The CfD scheme was
  approved by the European Commission in March 2026.
- **August 2026:** Vattenfall won two sites, about 1.8 GW in total, at strike
  prices of **DKK 504/MWh (≈ 67.6 €/MWh) for North Sea I Mid** and **DKK
  542/MWh (≈ 72.7 €/MWh) for Hesselø**, guaranteed for 20 years.
- **December 2026:** a further 1 GW tender was reported cancelled while the
  government adjusts conditions and raises the subsidy ceiling.

These strike prices are close to our estimated offshore full cost (58–77
€/MWh, section 5). **Danish offshore wind is now financed at its long-run
cost, not at the SRMC market price.**

### 3.3 Germany and the United Kingdom

- **Germany:** the EEG 2027, passed by the Bundestag on 10 December 2026,
  moves from a one-sided market premium to a **two-sided CfD** for new
  renewables. Pending EU state-aid approval.
- **United Kingdom:** two-sided CfDs for renewables since 2014. In July 2025
  the government's REMA review decided to keep a single national wholesale
  market priced as today ("reformed national pricing") and rejected zonal
  pricing.

### 3.4 Academic proposals

- **Two-market approach** (Keay & Robinson, 2017): an "as-available" market
  for wind and solar, paid at their levelised cost, and an "on-demand" market
  for dispatchable plants at SRMC. Similar to the Greek proposal.
- **Long-term contracts plus short-term market**: Newbery et al. (2018) and
  Fabra (2023) argue for keeping SRMC spot markets for efficient dispatch,
  while financing investment through long-term contracts (CfDs, PPAs).
- **Capacity mechanisms** pay for available capacity rather than energy. They
  are aimed at firm (dispatchable) capacity and do not solve the
  wind cannibalisation problem directly.

**What emerges:** the consensus in policy and research is to keep SRMC for
dispatch and change the remuneration (option D). Changing the merit order
itself (options A and B) is not what anyone is doing in practice. Testing it is
still useful, because it shows **why** the consensus went the other way.

## 4. The three options

### Option A: SRMC + fixed O&M

**Rule:** each plant offers SRMC + fixed O&M ÷ expected full-load hours.

**Idea:** include all operating costs, so plants at least cover what it costs
to keep them open, not just to run them.

**Expected effect:**
- The price floor in surplus hours rises from ≈ 0 to the fixed O&M adder of
  wind and solar: about **9–13 €/MWh**.
- That is still far below wind's full cost (45–77 €/MWh). **Investment is
  still not recovered.**
- Thermal offers rise by 5–40 €/MWh (gas engines least, small biomass most).

### Option B: long-run cost (LCOE) bidding

**Rule:** each plant offers SRMC + (annualised investment + fixed O&M) ÷
full-load hours. For wind and solar this is their LCOE.

**Idea:** the price covers the full cost of the marginal plant, so no
technology runs at a loss.

**Expected effect:**
- The price floor in surplus hours becomes the LCOE of the marginal wind or
  solar plant: about **40–58 €/MWh**.
- Thermal offers rise by 37–100 €/MWh, so the price in calm hours also rises
  sharply (coal ≈ 132 €/MWh, large biomass ≈ 151 €/MWh at 4%).
- The order between plants changes. Waste moves from −45 to +51 €/MWh, small
  biomass becomes the most expensive CHP, and offshore wind (58 €/MWh) is now
  more expensive than onshore (45) and solar (40). In surplus hours, offshore
  would be curtailed first.

**Problems to show in the results:**
1. **Not stable without regulation.** In an open market, any plant offering
   above its SRMC is undercut by a competitor still making money at a lower
   offer. LCOE bidding needs a **regulator imposing cost-based offers** (as in
   some Latin American cost-based pools, which audit costs rather than accept
   bids).
2. **Uniform price + LCOE = windfall.** All plants are paid the LCOE of the
   most expensive plant needed, including old plants whose investment is
   already paid back.
3. **Curtailment raises the real LCOE.** LCOE assumes full-load hours. At 90%
   wind, 34% of output is curtailed, so the real cost per MWh produced is much
   higher than the bid.

### Option D: two-sided contract for difference

**Rule:** the merit order and the market price stay on SRMC (dispatch is
unchanged). Each wind or solar plant has a **strike price** K:
- when the market price is below K, the state (or consumers through a levy)
  pays the plant K − price;
- when the market price is above K, the plant pays back price − K.

**Expected effect:**
- Dispatch, curtailment and the hourly price are **identical** to our current
  scenarios.
- Wind and solar receive K per MWh (e.g. 67.6–72.7 €/MWh, the Danish offshore
  strike prices).
- The cost moves to consumers: **total consumer cost = wholesale cost + net
  CfD payments**. At 90% wind, with a market capture price of 5.5 €/MWh, the
  CfD pays most of K.

**Design questions** (from the EU reform and the Commission guidance):
- Whether the reference price is hourly or averaged over a period (hourly
  reference removes the incentive to produce at the right time).
- What happens during zero and negative prices (pay or not pay).
- Who pays for the top-up: taxpayers or a levy on consumers.

### Comparison

| | A: SRMC + fixed O&M | B: LCOE bidding | D: two-sided CfD |
|---|---|---|---|
| Merit order changed | Yes, slightly | Yes, strongly | No |
| Dispatch efficiency | Small loss | Possible large loss (offshore curtailed before solar) | Unchanged (efficient) |
| Price in surplus hours | 9–13 €/MWh | 40–58 €/MWh | ≈ 0 (market), K for the producer |
| Investment recovered | No | Yes, for the marginal plant | Yes, if K is set right |
| Who pays | Consumers, via price | Consumers, via a much higher price | Consumers or taxpayers, via a levy |
| Used in practice | No | No (only cost-based pools) | **Yes: EU rule from 2027, Denmark, UK, Germany** |

## 5. Cost data (Danish Energy Agency, Technology Data v0019)

Full-cost adder = (investment × CRF + fixed O&M) ÷ full-load hours, with CRF
the capital recovery factor at a real discount rate of 4% (socio-economic)
and 7% (typical investor). Full-load hours are those of the actual Danish
fleet in 2025 for wind and solar, and assumed for thermal plants.

| Group | Investment (M€/MW) | Fixed O&M (€/MW/yr) | Lifetime (yr) | Full-load hours | Fixed O&M adder (€/MWh) | Full-cost adder 4% (€/MWh) | Full-cost adder 7% (€/MWh) |
|---|---|---|---|---|---|---|---|
| Onshore wind | 1.18 | 17,387 | 27 | 2,015 | 8.6 | 44.6 | 57.7 |
| Offshore wind | 2.78 | 44,000 | 30 | 3,504 | 12.6 | 58.4 | 76.5 |
| Solar (utility-scale) | 0.60 | 10,030 | 40 | 999 | 10.0 | 40.2 | 54.8 |
| Coal CHP | 2.15 | 35,054 | 25 | 4,000 | 8.8 | 43.1 | 54.9 |
| Large biomass CHP (wood pellets) | 2.39 | 65,929 | 25 | 4,000 | 16.5 | 54.8 | 67.8 |
| Small biomass CHP (wood chips) | 3.76 | 158,443 | 25 | 4,000 | 39.6 | 99.9 | 120.4 |
| Gas CHP, combined cycle | 0.94 | 31,157 | 25 | 2,000 | 15.6 | 45.5 | 55.7 |
| Gas engines | 1.01 | 10,368 | 25 | 2,000 | 5.2 | 37.5 | 48.5 |
| Waste CHP | 8.25 | 197,787 | 25 | 7,500 | 26.4 | 96.8 | 120.8 |
| Oil gas turbine | 0.40 | 0 | 25 | 500 | 0.0 | 51.7 | 69.3 |

Resulting average offers (2025), in €/MWh:

| Group | Today: SRMC | Option A | Option B (4%) |
|---|---|---|---|
| Waste CHP | −45.5 | −19.1 | 51.3 |
| Onshore wind | 0 | 8.6 | 44.6 |
| Solar | 0 | 10.0 | 40.2 |
| Offshore wind | 0 | 12.6 | 58.4 |
| Small biomass CHP | 88.3 | 127.9 | 188.2 |
| Coal (Nordjyllandsværket) | 88.8 | 97.6 | 131.9 |
| Coal (Fynsværket) | 95.2 | 104.0 | 138.3 |
| Large biomass CHP | 96.1 | 112.6 | 150.9 |
| Gas, large | 120.0 | 135.6 | 165.5 |
| Gas, small | 138.2 | 143.4 | 175.7 |
| Oil/gas peakers | 238.5 | 238.5 | 290.2 |

**Caveats:**
- Costs are in 2020 euros (solar in 2025 euros). They are not inflated.
- The DEA costs are for **new** plants. Existing plants have partly or fully
  paid back their investment; using new-build costs is the "long-run" view.
- Thermal full-load hours (4,000 h for CHP, 2,000 h for gas, 500 h for peakers,
  7,500 h for waste) are assumptions; the adder is inversely proportional to
  them.
- Onshore full-load hours are low (2,015 h) because the 2025 fleet includes
  many old, small turbines. A new turbine would reach about 3,500 h (DEA), with
  a lower full-cost adder of about 26 €/MWh at 4%.

## 6. Next steps for the model (not started)

1. **Option A and B:** add each plant's adder to its marginal cost in the
   optimisation, re-run baseline, wind 70% and wind 90%.
2. **Option D:** keep the current runs, and compute CfD payments afterwards:
   for each wind and solar MWh, payment = K − market price.
3. For all three, report: average price, hours at ≈ 0, curtailment, revenue
   compared with full cost for each technology, total consumer cost, CO₂.

## References

- Sensfuß, F., Ragwitz, M., Genoese, M. (2008). The merit-order effect: A
  detailed analysis of the price effect of renewable electricity generation on
  spot market prices in Germany. *Energy Policy*, 36(8), 3086–3094.
- Hirth, L. (2013). [The market value of variable renewables](https://econpapers.repec.org/RePEc:eee:eneeco:v:38:y:2013:i:c:p:218-236). *Energy Economics*, 38, 218–236.
- Joskow, P. (2008). Capacity payments in imperfect electricity markets: Need and design. *Utilities Policy*, 16(3), 159–170.
- Hogan, W. (2005). On an "energy only" electricity market design for resource adequacy. Harvard University working paper.
- Cramton, P., Ockenfels, A., Stoft, S. (2013). Capacity market fundamentals. *Economics of Energy & Environmental Policy*, 2(2), 27–46.
- Keay, M., Robinson, D. (2017). The decarbonised electricity system of the future: The "two market" approach. Oxford Institute for Energy Studies. [Summary](https://www.scipedia.com/public/Keay_Robinson_2018a).
- Newbery, D., Pollitt, M., Ritz, R., Strielkowski, W. (2018). Market design for a high-renewables European electricity system. *Renewable and Sustainable Energy Reviews*, 91, 695–707.
- Fabra, N. (2023). Reforming European electricity markets: Lessons from the energy crisis. *Energy Economics*, 126.
- [Regulation (EU) 2024/1747](https://eur-lex.europa.eu/eli/reg/2024/1747) on the Union's electricity market design.
- [Commission guidance on two-way contracts for difference, C/2025/6701](https://eur-lex.europa.eu/eli/C/2025/6701/oj).
- [Council Regulation (EU) 2022/1854](https://eur-lex.europa.eu/eli/reg/2022/1854/oj/eng) on an emergency intervention to address high energy prices.
- [Greece unveils plan to split surging gas costs from power prices](https://www.bloomberg.com/news/articles/2022-07-26/greece-unveils-plan-to-split-surging-gas-costs-from-power-prices), Bloomberg, July 2022; [Greece proposes day-ahead market split](https://energypress.eu/greece-proposes-day-ahead-market-split-for-res-thermal-units/), energypress.
- Danish Energy Agency: [tenders for three new offshore wind farms](https://ens.dk/en/press/danish-energy-agency-opens-tenders-three-new-danish-offshore-wind-farms); [Denmark opens 2.8 GW CfD-based offshore wind tender](https://www.offshorewind.biz/2025/11/20/denmark-opens-2-8-gw-cfd-based-offshore-wind-tender/), offshoreWIND.biz.
- [Vattenfall awarded Hesselø and North Sea I Mid](https://group.vattenfall.com/press-and-media/pressreleases/2026/vattenfall-awarded-hesselo-and-north-sea-i-mid-offshore-wind-projects-in-danish-tender/), Vattenfall, August 2026; [Danish Ministry announcement](https://www.en.kefm.dk/news/news-archive/2026/aug/vattenfall-vindkraft-as-to-build-off-shore-wind-farms-in-the-north-sea-and-kattegat).
- [Denmark cancels 1 GW offshore wind tender, raises subsidy ceiling](https://www.offshorewind.biz/2026/12/9/denmark-cancels-1-gw-offshore-wind-tender-as-govt-adjusts-conditions-raises-subsidy-ceiling), offshoreWIND.biz, December 2026.
- [German parliament passes EEG 2027](https://www.eversheds-sutherland.com/en/asia/insights/german-parliament-passes-eeg-2027), Eversheds Sutherland; [Modo Energy analysis](https://modoenergy.com/research/en/germany-eeg-2027-two-sided-cfd-solar-bids-bess-co-location).
- [REMA summer update 2025](https://www.gov.uk/government/publications/review-of-electricity-market-arrangements-rema-summer-update-2025/review-of-electricity-market-arrangements-rema-summer-update-2025-accessible-webpage), UK Department for Energy Security and Net Zero.
- Danish Energy Agency, [Technology Data for Generation of Electricity and District Heating](https://ens.dk/en/node/3449), data sheet version 0019.
