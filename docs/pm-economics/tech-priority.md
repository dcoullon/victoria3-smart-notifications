# Tech priority for GDP: first pass

`tools/tech_priority.py`, 2026-12-04. Outcome 4 in `outcomes.md`. Scores in
`tech_priority.json` (for the tech tree visual).

**Score:** the % of country GDP a tech adds once every building it improves
uses the method it unlocks. Each method gain is weighted by that building's
share of GDP in the era (`pm_lens1.py`), at the era's observed prices
(`pm_rank_prices.py`) **[calc on observed data]**. Direct throughput bonuses
(cotton gin, sericulture) count the same way.

Data per tech era **[assumed mapping]**:

| Tech era | Prices | GDP shares |
|---|---|---|
| 1 | Feb 1836 | 1836, 10 countries |
| 2 | Feb 1841 | 1841, 10 countries |
| 3 to 5 | Feb 1885 | 1883-85, 9 countries |

There is no mid-game data yet, so era 3 is the weakest estimate. The
multi-save session fixes it.

## Top techs by era

| Era | Tech | GDP added | Mostly through |
|---|---|---|---|
| 1 | steelworking | +3.96% | logging camps (saw mills) 2.85, tooling workshops 1.11 |
| 1 | lathe | +1.26% | furniture 0.59, textiles 0.49 |
| 2 | mechanical tools | +2.98% | tooling 1.39, paper 0.76, ranches 0.58 |
| 2 | mechanized workshops | +1.79% | textiles 0.97, furniture 0.72 |
| 2 | watertube boiler | +1.62% | iron mines 0.84, coal mines 0.48 |
| 2 | chemical bleaching | +1.43% | paper 0.94, glass 0.49 |
| 3 | pumpjacks | +3.90% | irrigation: silk 1.25, tea 0.97, opium 0.58 |
| 3 | vulcanization | +2.58% | tooling (rubber grips) 2.46 |
| 3 | electrical generation | +2.39% | tobacco 1.36, logging 1.03 |
| 4 | mechanized farming | +1.07% | ranches |
| 4 | electric railway | +0.87% | motor industry |
| 5 | compression ignition | +5.41% | coal mines 2.67, iron mines 1.58 |

What changes against the crude base-price ranking (one level of every
building):

- **Steelworking leads era 1, through saw mills.** The crude measure gave
  it nothing, because it counts the steel mill unlock as zero. Logging camps
  hold 7.6% of GDP in 1836.
- **Mechanical tools leads era 2.** Tooling workshops hold 3.4% of 1841 GDP.
- **Watertube boiler and atmospheric engine drop.** Per research point they
  were 3rd and 4th in the crude ranking, and are 9th and 12th of 47 here;
  mines hold less GDP than their breadth suggested. Overall top 4 per
  research point: steelworking, pumpjacks, compression ignition, mechanical
  tools.
  This answers the historical research's question: stationary steam ranks
  below the top once weighted.
- **Pumpjacks and compression ignition stay on top,** but for the reasons
  the history research found: irrigation on plantations, and diesel pumps in
  mines. Not oil, not farm machinery.

## Not in the score, listed by the script

- **Techs that unlock buildings:** enclosure (all farms and plantations),
  manufacturies, shaft mining, steelworking (steel mill), and later the oil
  rig, power plant, chemical plant and others. Their value is the lens 1
  view of the new building, not a method gain. They are prerequisites for
  most of the scores above.
- **Construction:** urbanization, urban planning, modern sewerage, steel
  frame buildings and elevator raise construction sector caps and weekly
  progress; reinforced concrete +15% and pneumatic tools +10% construction
  sector throughput. These feed lens 1 (construction points per money).
- **Money and tax:** centralization, central archives, identification
  documents and later techs each +25 tax capacity; banking and others
  +10% minting; postal savings +15% investment pool efficiency for several
  professions; stock exchange +0.10 market access price impact.
- **Companies:** need outcome 5.

## Caveats

- The score is a ceiling: it assumes every level switches and the new
  inputs can be bought. A tech whose method needs a good you can't get
  (rubber for rubber grips) is worth less to you.
- Shares come from AI economies. A player's economy is less dominated by
  subsistence farms, so production techs are worth more to a player than
  these percentages.
- Automation steps count 0 here; they free workers, which lens 2 values.
- Prerequisites score 0 on their own. A tree visual needs path value: what
  a tech leads to, not only what it does.

## Damien's priors, against this

- **Taxation:** tax capacity techs (centralization, era 1, +25) are
  enablers, not GDP. Their value is money for construction, so they need
  the lens 1 money model, plus the taxation laws (outcome 5).
- **Leaving traditionalism:** a law, outcome 5.
- **Company techs:** outcome 5.
