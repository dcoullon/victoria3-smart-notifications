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

| Rank | Tech | Era | GDP added | Per 10k research points | Mostly through |
|---|---|---|---|---|---|
| 1 | steelworking | 1 | +3.96% | 5.28 | logging camp, tooling workshop |
| 2 | pumpjacks | 3 | +3.90% | 3.12 | silk plantation, tea plantation |
| 3 | compression ignition | 5 | +5.41% | 3.09 | coal mine, iron mine |
| 4 | mechanical tools | 2 | +2.98% | 2.98 | tooling workshop, paper mill |
| 5 | vulcanization | 3 | +2.58% | 2.07 | tooling workshop, textile mill |
| 6 | electrical generation | 3 | +2.39% | 1.91 | tobacco plantation, logging camp |
| 7 | mechanized workshops | 2 | +1.79% | 1.79 | textile mill, furniture manufactory |
| 8 | lathe | 1 | +1.26% | 1.68 | furniture manufactory, textile mill |
| 9 | watertube boiler | 2 | +1.62% | 1.62 | iron mine, coal mine |
| 10 | chemical bleaching | 2 | +1.43% | 1.43 | paper mill, glassworks |
| 11 | nitroglycerin | 2 | +1.02% | 1.02 | iron mine, coal mine |
| 12 | atmospheric engine | 2 | +0.98% | 0.98 | iron mine, coal mine |
| 13 | gantry cranes | 3 | +1.07% | 0.85 | fishing wharf, whaling station |
| 14 | mechanized farming | 4 | +1.07% | 0.71 | livestock ranch, livestock ranch |
| 15 | cotton gin | 1 | +0.51% | 0.68 | cotton plantation |

Era 1: steelworking +3.96%; lathe +1.26%; cotton gin +0.51%; distillation +0.47%; sericulture +0.37%.

Era 2: mechanical tools +2.98%; mechanized workshops +1.79%; watertube boiler +1.62%; chemical bleaching +1.43%; nitroglycerin +1.02%.

Era 3: pumpjacks +3.90%; vulcanization +2.58%; electrical generation +2.39%; gantry cranes +1.07%; dynamite +0.72%.

Era 4: mechanized farming +1.07%; electric railway +0.87%; electrical capacitors +0.56%; plastics +0.53%; nitrogen fixation +0.48%.

Era 5: compression ignition +5.41%; arc welding +0.88%; oil turbine +0.00%.


Tech score: % of GDP added once every building it improves uses the method it unlocks, weighted by AI GDP shares. Techs that unlock buildings, construction, tax capacity or companies are not scored yet (`tech-priority.md`).
