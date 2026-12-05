# Tech priority for GDP: first pass

`tools/tech_priority.py`, 2026-12-04. Outcome 4 in `outcomes.md`. Scores in
`tech_priority.json` (for the tech tree visual).

**Score:** the % of country GDP a tech adds once every building it improves
uses the method it unlocks:

    sum over buildings b of  share_b x gain per level / GDP per level of b before the step

- gain per level: the method step the tech unlocks, at the era's observed
  prices (`pm_rank_prices.py`) **[calc on observed data]**.
- GDP per level before the step: the building's best method combination
  minus that gain. (Revised 2026-12-04: the first pass divided by the
  combination after the step, which understated every score.)
- share_b: the building type's share of GDP (`pm_lens1.py`).
- Direct throughput bonuses (cotton gin, sericulture) add share x bonus.
- Economies of scale cap techs (mechanized workshops 20 to 30, shift work
  30 to 50) add the GDP the higher cap gives buildings above it, from their
  real levels.

Worked example, steelworking (era 1, AI weights): logging camps hold 7.57%
of 1836 GDP; saw mills add 401 per level on 663 before the step, so
7.57% x 401 / 663 = +4.58%. Tooling workshops add +1.83% the same way.
Total +6.41%.

Two weight sets **[assumed mapping]**:

| Column | GDP shares | Prices |
|---|---|---|
| AI | era 1: 1836, era 2: 1841 (10 countries each), eras 3-5: 1883-85 AI only | Feb 1836, Feb 1841, Feb 1885 |
| Spain | Damien's 1885 Spain (618 buildings, the only player economy logged), every era | same as AI |

Spain's shares are a late-game player economy used for every era, so its
era 1-2 column says "what these techs would be worth in an economy shaped
like a player's", not "in 1836". The closed-market model replaces both.

## Top techs by era

| Era | Tech | AI | Spain | Mostly through (AI) |
|---|---|---|---|---|
| 1 | steelworking | +6.41% | +10.53% | saw mills 4.58, tooling 1.83 |
| 1 | lathe | +1.63% | +1.50% | furniture 0.81, textiles 0.60 |
| 2 | mechanical tools | +4.44% | +9.25% | tooling 2.37, paper 1.06, ranches 0.74 |
| 2 | mechanized workshops | +2.74% | +4.65% | textiles 1.26, furniture 1.03, scale cap 0.34 |
| 2 | chemical bleaching | +2.51% | +2.12% | paper 1.43, glass 1.08 |
| 2 | watertube boiler | +2.25% | +7.37% | iron mines 1.16, coal 0.66 |
| 2 | bessemer process | +0.77% | +8.43% | steel mills |
| 2 | nitroglycerin | +1.24% | +4.30% | iron 0.66, coal 0.40 |
| 2 | atmospheric engine | +1.20% | +4.01% | iron 0.79, coal 0.30 |
| 3 | pumpjacks | +6.20% | +5.18% | irrigation: silk 2.47, tea 1.51, opium 0.98 |
| 3 | vulcanization | +3.72% | +6.33% | tooling (rubber grips) 3.60 |
| 3 | shift work | +3.29% | +3.22% | scale cap only |
| 3 | electrical generation | +2.96% | +6.34% | tobacco 1.64, logging 1.31 |
| 4 | electric railway | +1.74% | +2.73% | motor industry |
| 4 | mechanized farming | +1.32% | +0.75% | ranches |
| 5 | compression ignition | +7.89% | +11.08% | coal 4.14, iron 2.06, motors 0.91 |

Per research point, overall top 4: AI steelworking, pumpjacks, compression
ignition, mechanical tools; Spain steelworking, mechanical tools, bessemer
process, watertube boiler.

## What the weights change

- **A player economy doubles the value of era 2 techs.** Era 2 scores sum to
  19.5% with AI shares and 42.9% with Spain's. Spain has more of its GDP in
  mines, steel and tooling, the construction loop.
- **Bessemer process and watertube boiler are top 4 for a player**, 20th and
  10th with AI weights. These are the loop-good efficiency techs Damien
  expected near the top; AI economies hide them because they build few
  steel mills and mines.
- **Pumpjacks are the one tech AI weights rank higher** (plantation
  irrigation, where AI GDP sits).
- **Shift work's value is all scale cap:** +3.3% in both sets, from the
  buildings above 30 levels. Mechanized workshops' cap part is small in
  1841 (+0.34%) because few buildings were above 20 levels yet.
- Steelworking leads every set through saw mills. The crude base-price
  measure gave it nothing, because it counts the steel mill unlock as zero.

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
- Automation steps count 0 here; they free workers, which lens 2 values.
- Prerequisites score 0 on their own. A tree visual needs path value: what
  a tech leads to, not only what it does.
- A loop-good tech is worth more than its GDP share says: cheaper steel or
  iron lowers the cost of every construction point (`loop-rule.md`). The
  model values that; this score does not.

## Damien's priors, against this

- **Taxation:** tax capacity techs (centralization, era 1, +25) are
  enablers, not GDP. Their value is money for construction, so they need
  the lens 1 money model, plus the taxation laws (outcome 5).
- **Leaving traditionalism:** a law, outcome 5.
- **Company techs:** outcome 5.
