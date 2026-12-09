# Claims tables for the two posts

Every figure is derived by code; sources named. Regenerate with
`python tools/pm_post_methods.py && python tools/pm_post_techs.py && python tools/pm_post_charts.py`.

## Techs post (techs-post.md)

| Claim | Source | Check |
|---|---|---|
| Score = sum over improved buildings of share x step gain / value added before | tools/tech_priority.py score(), base prices via tools/pm_post_techs.py | same function as the 2026-12-04 first pass |
| Era weight years 1845, 1868, 1888; era 4-5 use 1901 | techs.json era_year: median first year a method of that era's techs ran in Khalsa Raj buildings | era 4-5 had 0 techs used, so the last logged year is an assumption |
| Steelworking +7.7% campaign (market prices) / +2.9% equal; 4.6-7.7% range | techs.json khalsa_market, khalsa_lower | saw mills already ran in 1836, before the 1845 weight year; lower bound divides by value added after the step |
| Mechanical tools +5.8% (market) / +3.2% equal; 4.4-6.4% at base | techs.json | used from 1858, before the 1868 weight year |
| Logging camps 10.5% of GDP in 1845 | techs.json shares_by_year 1845 | value added, subsistence farms included in GDP (42.0%) |
| Pumpjacks +10.6% equal at base, +4.8% at campaign prices; plantations it improves 21% of 1888 GDP | techs.json | tea irrigation negative at 1888 prices, dropped; reviewer agent got 4.85 independently |
| No building ran a pumpjacks method by 1901 | techs.json first_use null | first_use = first year any logged building ran a method that tech unlocks |
| Over 70% of the tea in my market | observer archive: 78% (method output / sell orders, 1890), 72% (revenue / price, reviewer) | stated as over 70% |
| Compression ignition +8.4% equal / +3.8% campaign; mines 6% of 1901 GDP | techs.json | mines 6.3% |
| Improved fertilizer +4.9% / +0.5%; chemical plants 0.4%, grain farms under 1% of 1888 GDP | techs.json | 0.39% and 0.76% |
| Shift work +4.7%, campaign only | techs.json, economies-of-scale cap gain from that year's levels | equal weights carry no level data, so 0 by construction |
| Automation steps score 0; watertube boiler +5.1% from non-automation steps | tech_priority.score: steps with d <= 0 skipped | reviewer: wording was "techs", fixed to "steps" |

## Methods post (methods-post.md)

| Claim | Source | Check |
|---|---|---|
| Mines x3.8 to x4.6 era 1 to 5; sulfur 800 -> 3,700 | methods.json ladder (P.rank best combination per era cap, base prices) | gold field excluded (not a mine) |
| Plantations x1.0 to x2.6; banana x1.0 | methods.json ladder | rubber shows x1.0 only because it starts in era 3; its irrigation is +500 |
| Per point at era 5: tobacco 10.8, sugar 9.6, coffee 9.4, sulfur 9.25 | methods.json ladder per_cp | base prices, no saturation |
| Average annual wage 3.6, value added per worker 11.0 (Khalsa Raj 1890) | pm_post_methods.khalsa_yardsticks, production buildings excluding admin and construction | annual = weekly x 52; GetAverageAnnualWage equals weekly wages per employee x 52 (median ratio 0.999 over 216 buildings) |
| Steps that would pay at the 3.6 average wage: tractors, threshers, 3 of 4 ranch steps, furniture assembly lines (1.0-3.1) | methods.json automation | 17 steps; freed workers are mostly laborers, paid below average (reviewer) |
| Rail transport and steam donkeys 7.8-9.4; first steam step in tooling, paper, steel, furniture, arms, motor 10.4-18.2 | methods.json automation x 52 | automotive assembly lines 19.1 left out (not a steam step) |
| Admin: 7.5 / 20.0 / 10.0 per point; new horizontal level 11.6; break-even wage 700 | methods.json admin; game file production_methods/07_government.txt | admin wages 278.2 per level per week, Khalsa Raj 1890; tax capacity not priced |
| Construction cost per point 1,041 / 737 / 548 / 532; arc welded 15 points per level, state construction efficiency +1% vs +0.7% per level | methods.json construction; pm_rows.csv state_construction_mult | goods at base + Khalsa Raj 1890 construction wages 82.6 per level |
| Return on extra inputs: pot stills 1.07, radios 1.10, electric arc 1.15, elastics and ceramics 1.17 | methods.json steps (ret) | base prices |
| Bakery steps 550 -> 700 -> 1,100, same staff | docs/pm-economics/pm_rows.csv | 5,000 staff each |

## Reviewer pass (2026-12-08)

A separate agent tried to refute every claim. Changed: pumpjacks headline (base vs market prices), steelworking and mechanical tools ranges, plantation share it improves (21%, not 39%), tea share wording, automation "techs" -> "steps", rubber, owner-pay wording, first industry step range, admin construction and workers caveat, arc welding inputs and efficiency, bakery methods count. Not changed in the posts: Damien's own campaign ran rail transport on several plantations at wages of 3 to 5, under the 7.8 bar (expect the question; reviewer's finding, not rechecked).
