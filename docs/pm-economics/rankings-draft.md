# Building and tech rankings: draft from AI markets

2026-12-04. Generated from `observed-price-pass.md` (`pm_rank_prices.py`),
`lens1.json` (`pm_lens1.py`) and `tech_priority.json` (`tech_priority.py`).

**These rankings describe AI economies, not a GDP-maxing player.** The
prices and GDP shares come from AI countries, which under-build
plantations, never replace subsistence farms, and don't run the
construction loop hard. They are the baseline the closed-market model
(`model-spec.md`) has to beat or explain. Don't post them as is.

Two building columns per era, both per construction point per week:

1. **GDP per point, full staffing:** the building's best method combination
   at that date's median market price over the 10 largest markets.
2. **Profit per point, real buildings:** revenue minus inputs minus wages,
   median over the real buildings of that type in the 10 largest countries
   (at least 10 buildings), production buildings only. In 1883-85 input
   costs are estimated from the methods, and one save is Damien's
   late-game Spain.

Known biases, from Damien's review:

- Plantations rank high because AI markets keep their goods dear. A player
  who builds many pushes those prices down; their demand is narrow.
- Wood and the other construction goods hold their price only if you keep
  constructing, which the AI does less than a GDP-maxing player.
- The tech score weights by AI GDP shares, where subsistence farms are 36%
  of GDP in 1836.

## Buildings

### 1836

| Rank | GDP per point, full staffing (1) | Profit per point, real buildings (2) |
|---|---|---|
| 1 | coffee plantation 9.37 | tobacco plantation 4.71 |
| 2 | tobacco plantation 8.10 | tea plantation 3.82 |
| 3 | tea plantation 6.27 | logging camp 3.13 |
| 4 | dye plantation 5.70 | sugar plantation 3.02 |
| 5 | logging camp 5.32 | cotton plantation 2.67 |
| 6 | banana plantation 5.05 | silk plantation 2.33 |
| 7 | opium plantation 5.00 | iron mine 2.18 |
| 8 | whaling station 4.58 | vineyard 2.16 |
| 9 | rice farm 4.06 | rice farm 1.86 |
| 10 | cotton plantation 3.85 | fishing wharf 1.65 |

Bottom 3 of (1): gold field 0.00, steel mill 0.58, copper mine 0.96.

### 1841

| Rank | GDP per point, full staffing (1) | Profit per point, real buildings (2) |
|---|---|---|
| 1 | coffee plantation 11.19 | opium plantation 5.04 |
| 2 | tobacco plantation 7.39 | tobacco plantation 4.22 |
| 3 | logging camp 6.36 | tea plantation 3.59 |
| 4 | iron mine 5.75 | sugar plantation 3.19 |
| 5 | opium plantation 5.53 | cotton plantation 3.09 |
| 6 | tea plantation 5.45 | logging camp 2.99 |
| 7 | sugar plantation 5.35 | iron mine 2.01 |
| 8 | dye plantation 5.35 | silk plantation 1.95 |
| 9 | tooling workshop 5.23 | dye plantation 1.86 |
| 10 | whaling station 5.22 | tooling workshop 1.77 |

Bottom 3 of (1): gold field 0.00, steel mill 0.32, chemical plant 0.94.

### 1883-85

| Rank | GDP per point, full staffing (1) | Profit per point, real buildings (2) |
|---|---|---|
| 1 | tobacco plantation 8.37 | shipyard 5.56 |
| 2 | logging camp 8.21 | banana plantation 4.50 |
| 3 | glassworks 7.77 | coffee plantation 4.12 |
| 4 | coffee plantation 7.66 | cotton plantation 3.96 |
| 5 | sugar plantation 7.15 | opium plantation 3.75 |
| 6 | oil rig 6.80 | sugar plantation 3.50 |
| 7 | silk plantation 6.26 | tobacco plantation 3.45 |
| 8 | opium plantation 5.98 | tea plantation 3.18 |
| 9 | dye plantation 5.94 | dye plantation 2.92 |
| 10 | fishing wharf 5.79 | gold mine 2.43 |

Bottom 3 of (1): gold field 0.00, power plant 0.96, synthetics plant 1.79.

## Techs

### Overall, per research point

| Rank | Tech | Era | GDP added, AI | Per 10k RP, AI | GDP added, Spain | Rank, Spain | Mostly through |
|---|---|---|---|---|---|---|---|
| 1 | steelworking | 1 | +6.41% | 8.54 | +10.53% | 1 | logging camp, tooling workshop |
| 2 | pumpjacks | 3 | +6.19% | 4.95 | +5.14% | 10 | silk plantation, tea plantation |
| 3 | compression ignition | 5 | +7.89% | 4.51 | +11.08% | 5 | coal mine, iron mine |
| 4 | mechanical tools | 2 | +4.44% | 4.44 | +9.25% | 2 | tooling workshop, paper mill |
| 5 | vulcanization | 3 | +3.72% | 2.98 | +6.33% | 6 | tooling workshop, textile mill |
| 6 | mechanized workshops | 2 | +2.74% | 2.74 | +4.65% | 8 | textile mill, furniture manufactory |
| 7 | shift work | 3 | +3.29% | 2.63 | +3.22% | 12 | economies of scale cap |
| 8 | chemical bleaching | 2 | +2.51% | 2.51 | +2.12% | 13 | paper mill, glassworks |
| 9 | electrical generation | 3 | +2.85% | 2.28 | +6.09% | 7 | tobacco plantation, logging camp |
| 10 | watertube boiler | 2 | +2.25% | 2.25 | +7.37% | 4 | iron mine, coal mine |
| 11 | lathe | 1 | +1.63% | 2.17 | +1.50% | 14 | furniture manufactory, textile mill |
| 12 | rifling | 2 | +1.43% | 1.43 | +0.66% | 22 | arms industry |
| 13 | gantry cranes | 3 | +1.64% | 1.31 | +1.75% | 16 | fishing wharf, whaling station |
| 14 | nitroglycerin | 2 | +1.24% | 1.24 | +4.30% | 9 | iron mine, coal mine |
| 15 | atmospheric engine | 2 | +1.20% | 1.20 | +4.01% | 11 | iron mine, coal mine |

Bessemer process is 3rd with Spain's weights (+8.43%) and 20th with AI's
(+0.77%).

Era 1: steelworking +6.41% (Spain +10.53%); lathe +1.63% (Spain +1.50%); distillation +0.61% (Spain +0.11%); cotton gin +0.51% (Spain +0.53%); sericulture +0.37% (Spain +0.78%).

Era 2: mechanical tools +4.44% (Spain +9.25%); mechanized workshops +2.74% (Spain +4.65%); chemical bleaching +2.51% (Spain +2.12%); watertube boiler +2.25% (Spain +7.37%); rifling +1.43% (Spain +0.66%).

Era 3: pumpjacks +6.19% (Spain +5.14%); vulcanization +3.72% (Spain +6.33%); shift work +3.29% (Spain +3.22%); electrical generation +2.85% (Spain +6.09%); gantry cranes +1.64% (Spain +1.75%).

Era 4: electric railway +1.74% (Spain +2.73%); mechanized farming +1.32% (Spain +0.75%); plastics +0.95% (Spain +0.39%); electrical capacitors +0.74% (Spain +0.82%); nitrogen fixation +0.64% (Spain +0.33%).

Era 5: compression ignition +7.89% (Spain +11.08%); arc welding +1.21% (Spain +0.63%).


Tech score: % of GDP added once every building it improves uses the method it unlocks, divided by that building's GDP before the step (revised 2026-12-04), weighted by AI GDP shares or by Damien's 1885 Spain. Techs that unlock buildings, construction, tax capacity or companies are not scored yet (`tech-priority.md`).
