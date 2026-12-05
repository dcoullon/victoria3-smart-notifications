# Production buildings and methods at observed prices

`tools/pm_rank_prices.py`, 2026-12-04. Same questions as the base-price pass
(`base-price-pass.md`), at prices logged in real games. GDP per the game's
rule (insights.md, How the game counts GDP): output minus inputs at market
prices, a loss counting as zero. Per building level per week, fully staffed,
before throughput. Tags as in insights.md.

**Prices.** For each good, the median market price over the 10 largest
markets by GDP **[observed]**:

| Set | Snapshot | Source | Tech cap |
|---|---|---|---|
| 1836 | Feb 1836 | Lucca run, AI countries at game start | era 1 |
| 1841 | Feb 1841 | Lucca run, AI countries | era 2 |
| 1885 | Feb 1885 | Damien's Spain save | era 4 |

The tech caps are my assumption of what is researched by then
**[assumed]**. Caveats:

- A median across markets is no one's actual price.
- Your own buildings push the price of what they make down, so a ranking
  holds only at the margin.
- A good nobody trades sits at base. Steel shows exactly 1.00 in 1836 and
  1841.

The script checks itself against the base-price pass: tobacco plantation
2,160 per level and 432 per 1,000 workers, chemical plant 1,500. (Revised
2026-12-04: both passes had taken radio stations as tobacco's law-neutral
labour method; it is the default one, which makes 5 less tobacco.)

## 1. Which buildings are best

By GDP per construction point, max-GDP methods **[calc on observed
prices]**:

| Rank | 1836 | 1841 | 1885 |
|---|---|---|---|
| 1 | coffee plantation 9.37 | coffee plantation 11.19 | logging camp 8.21 |
| 2 | tobacco plantation 7.41 | tobacco plantation 6.79 | tobacco plantation 7.95 |
| 3 | tea plantation 6.27 | logging camp 6.36 | glassworks 7.77 |
| 4 | dye plantation 5.70 | iron mine 5.75 | coffee plantation 7.66 |
| 5 | logging camp 5.32 | opium plantation 5.53 | sugar plantation 7.15 |

- **Resource buildings hold 9 or 10 of the top 10 in every set.** That
  matches the base-price pass. Construction is cheap for them (200 points
  against 800 for heavy industry). The limit is state resources and arable
  land, not the ranking.
- **Prices reorder the middle, not the top.** Rank correlation with the
  base-price ranking is 0.93 in 1836, 0.72 in 1841 and 0.79 in 1885
  **[calc]**.
- **Vineyards are a trap.** Wine is the cheapest good against base in all
  three sets (0.56, 0.35, 0.42). Vineyards drop from 4th at base prices to
  15th of 36, 34th of 40 and 40th of 46 **[calc]**.
- **Industries that prices lift**:
  - tooling workshop, 1841: 29th at base, 9th here. Tools sell at 1.50x base.
  - glassworks, 1885: 21st at base, 3rd here. Glass sells at 1.49x base.
  - food industry: higher than at base in all three sets.

When workers bind rather than construction, by GDP per 1,000 workers:

| 1836 | 1841 | 1885 |
|---|---|---|
| textile mill 319 | tooling workshop 628 | explosives factory 920 |
| tooling workshop 275 | glassworks 495 | glassworks 848 |
| food industry 258 | paper mill 444 | chemical plant 651 |
| furniture manufactory 235 | iron mine 438 | motor industry 599 |

So the pattern for a player: resource buildings for every construction
point you can spare while state resources last, then move workers into the
industries above.

## 2. Biggest method jumps

GDP per level added over the previous method in the same group, at observed
prices, staff change in brackets **[calc]**:

| 1836 (era 1) | 1841 (era 2) | 1885 (era 4) |
|---|---|---|
| craftsman sewing, textile mill +667 (+500) | bone china, glassworks +1,479 (+250) | houseware plastics, glassworks +1,886 |
| pig iron, tooling workshop +540 | steel tools, tooling workshop +1,295 | electric engines, motor industry +1,583 |
| luxury furniture +442 (+500) | rifles, arms industry +1,061 | combustion derricks, oil rig +1,348 |
| saw mills, logging camp +401 | baking powder, food industry +927 | brine electrolysis, explosives +1,111 (-500) |
| ceramics, glassworks +383 (+250) | bleached paper, paper mill +766 | rubber grips, tooling workshop +994 |

Most big jumps add no workers. The ones that add 250 to 500 (luxury
secondaries) trade workers for GDP, so they're worth it only when workers
are spare.

## 3. Bad steps

GDP down or flat with no workers freed, at observed prices **[calc]**:

| Step | 1836 | 1841 | 1885 |
|---|---|---|---|
| Pot stills, food industry (+350 staff) | -103 | -97 | -219 |
| Aeroplane line, automotive (+250 staff) | | | -462 |
| Sugar beets on rye and wheat farms (lateral swap) | | -74 | -79 |
| Soil enriching after herring meal, rice farm | | -56 | -55 |
| Hardwood, logging camp | -100 | | -36 |
| Metal shipbuilding, shipyard (+5 ship construction) | | | -90 |
| Ceramics, glassworks (+250 staff) | +383 | | -52 |

Rework candidates for the last post: pot stills, which lose GDP in every
set while adding 350 workers. Then sugar beets and soil enriching, both
negative at every price set where they're available. The aeroplane and
shipbuilding steps buy military output, so they stay out of the GDP verdict.

Automation steps (workers cut, inputs added) are not in this list. They
are judged by the break-even rule in insights.md.

## Not done yet

- Development buildings (railways, ports, power plants): separate lens,
  per Damien (2026-12-04).
- Price per player market: a ranking on one country's own prices, which
  differ from the cross-market median.
- Techs: rank by the jumps in section 2 weighted by the levels players hold,
  plus laws (traditionalism, taxation) and company techs.
