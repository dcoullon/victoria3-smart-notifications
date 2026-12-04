# Production methods at base prices: first pass

Game 1.15.2, read from the install by `tools/pm_economics.py` (parser) and
`tools/pm_economics_explore.py` (tables). 2026-12-02. Not verified in game
yet: see "Checks before any of this is posted".

**Conventions.** Everything is per building level per week, fully staffed, at
base prices, before throughput bonuses. GDP follows the game's own definition
(`concept_gdp_desc`): market value of goods produced minus market value of
goods used as inputs. Bureaucracy, tax capacity and construction points are
not goods, so they add nothing to GDP. Observed since (insights.md, How the
game counts GDP): a building at a loss counts as zero, not negative, and
ownership buildings and trade centers are left out. Tags: **[file]** read from game files,
**[calc]** computed from those, **[assumed]** my assumption, **[unverified]**
needs an in-game look. `insights.md` splits **[file]** into data values,
in-game text and developer comments, and adds **[observed]**; use its tags
when a claim from here moves into a post.

Scope: 450 production methods parsed. Goods producers, government
administration and the construction sector are analysed (46 goods buildings,
1,334 PM combinations). Infrastructure, urban, military, monuments come later.
(My earlier "381 methods" count was a grep for `pm_` and missed plantation
methods, which are named differently.)

## 1. Almost nothing is "bad" at base prices, if it produces goods

Almost every step from one production method to the next in a goods
building adds GDP at base prices **[calc]**. The few that don't, at equal
staff: shipyard complex to metal shipbuilding (-150, but +5 ship
construction), logging hardwood (-100), tank and aeroplane lines (section
below), and lateral crop swaps on farms (sugar beets -60, apple orchards
-20). Two families lose GDP by design:

- **81 steps trade workers for inputs** (automation, and the same thing under
  other names: farm tools, tractors, fences, refrigeration, steam donkeys,
  bottle blowers). They always lower the building's own GDP. See section 3.
- **Plantation labour regimes** (slave, worker exploitation, default labour)
  lower GDP as you move to better conditions. Those are law and welfare
  choices, not optimisation.

So the devs balanced upgrades to always pay at base prices. The interesting
cases are elsewhere: prices, workers, and the outputs that are not goods.

**Prices decide most choices.** The game caps every price at 0.25x to 1.75x
base (`PRICE_RANGE = 0.75` **[file]**). Testing each of the 190 steps not
unlocked by a law at both ends of that band **[calc]**:

| Result | Steps |
|---|---|
| Better at every possible price | 3 |
| Sign depends on prices | 150 |
| Worse at every possible price | 37: 22 automation-like, 15 labour regimes |

The three that win at any price: sulfur mine diesel pumps, sugar centrifugal
machines, tobacco lectors.

**Low-value upgrades for scarce workers.** Some secondary methods add
qualified staff for little GDP **[calc]**. Pot stills add 100 GDP for 250
machinists + 100 shopkeepers (286 per 1k added workers). Ceramics adds 100 GDP
for 250 shopkeepers (400 per 1k). Tank and aeroplane lines lose 650 and
440 GDP while adding 250 engineers each (military reasons only).

## 2. Peasants produce almost nothing

A subsistence farm level makes 55 GDP with 5,000 peasants **[file]**:
**11 GDP per 1,000 peasants per week [calc]**. Industry jobs make 75 to 800
per 1,000 (tables below). Moving a peasant into almost any building is close
to pure GDP gain. This drives the automation answer.

## 3. Automation: when it pays

An automation method keeps output the same, adds inputs (coal, tools,
engines, electricity) and cuts workers. The building's GDP always falls. It
pays only if the freed workers then produce more GDP elsewhere than the extra
inputs cost.

Break-even = extra input cost / workers freed, per 1,000 freed per week
**[calc]**:

| | Break-even per 1k freed |
|---|---|
| Cheapest: tractors on grain farms | 20 |
| Median of all 81 steps | 150 |
| Steam donkey (iron, lead, sulfur, gold, copper mines) | 180 |
| Rotary valve engine on top of watertube boiler | 300 |
| Assembly lines, automotive industry | 367 |

Rule: **automate only when the freed workers have a better job to go to.** If
they fall back to subsistence (11 per 1k) or unemployment, automation loses
GDP. If you have unfilled jobs in buildings making more than the break-even,
automate, cheapest break-even first. Nearly all freed workers are laborers,
so the open jobs must take laborers.

## 4. Construction

| Method | Points per level | Goods per point | Range over price band | Workers per point |
|---|---|---|---|---|
| Wooden | 2 | 1,000 | 250 to 1,750 | 500 |
| Iron frame | 5 | 720 | 180 to 1,260 | 200 |
| Steel frame | 10 | 540 | 135 to 945 | 100 |
| Arc welded | 15 | 527 | 132 to 922 | 67 |

[file] for points and inputs, [calc] for the rest. Each upgrade is cheaper
per point at base prices and needs fewer workers per point (500 for wooden
down to 67 for arc welded, 7.5x fewer). Wooden
can still be the cheaper method per point if wood and fabric are at the floor
and iron and tools at the ceiling (250 vs 900 per point) **[calc]**.

Two points for the deep dive:

- The construction sector buys goods and produces none, but the game counts
  it as zero, not negative, and it buys nothing when idle (observed in the
  Lucca run, insights.md). Judge it per construction point, never by its own
  GDP.
- A GDP-scaled bonus adds up to 10 free construction points
  (`country_gdp_construction` **[file]**). Small next to 15 per sector level.

**Payback.** Weeks of a building's GDP needed to repay its construction
goods, at the best construction method of the era **[calc]**. Era 3 (steel
frame, 540 per point):

| Building | GDP/level/wk | Workers | GDP per 1k workers | Construction pts | Payback (weeks) |
|---|---|---|---|---|---|
| tobacco plantation | 2280 | 5000 | 456 | 200 | 47 |
| sugar plantation | 1920 | 6500 | 295 | 200 | 56 |
| coffee plantation | 1880 | 6500 | 289 | 200 | 57 |
| vineyard | 1700 | 5000 | 340 | 200 | 64 |
| opium plantation | 1700 | 4500 | 378 | 200 | 64 |
| logging camp | 1450 | 5000 | 290 | 200 | 74 |
| ... | | | | | |
| chemical plant | 1500 | 5000 | 300 | 800 | 288 |
| steel mill | 1500 | 5000 | 300 | 800 | 288 |
| motor industry | 900 | 5000 | 180 | 800 | 480 |
| power plant | 280 | 1000 | 280 | 400 | 771 |

Plantations, farms and logging cost 200 points; heavy industry 800. At base
prices the resource buildings repay construction 3.9 to 16 times faster
than the heavy industries listed. They
are capped by state resources and arable land, which is why the industries
still matter.

## 5. Best GDP per worker, by era

Max-GDP method combination per building, techs up to that era, law-neutral
labour **[calc]**:

| Era 3 | GDP per 1k workers | | Era 5 | GDP per 1k workers |
|---|---|---|---|---|
| tooling workshop | 500 | | power plant | 800 |
| arms industry | 480 | | automotive industry | 720 |
| artillery foundry | 476 | | sulfur mine | 705 |
| sulfur mine | 467 | | arms industry | 680 |
| shipyard | 460 | | oil rig | 680 |
| tobacco plantation | 456 | | explosives factory | 625 |

Bottom in both eras: grain farms and ranches (101 to 170 per 1k). Military
goods rank high at base prices, but only your own army and navy buy them, so
their prices fall fast once you overbuild. The price pass will show it.

## 6. Bureaucracy

Goods cost per extra bureaucracy point, paper at 30 **[calc]**:

| Option | Extra bureaucracy | Extra goods, £/wk | Goods cost per point/wk |
|---|---|---|---|
| Horizontal to vertical filing | +15 | +300 (10 paper) | 20.00 |
| Vertical to switchboards | +35 | +350 (incl. telephones) | 10.00 |
| **One more horizontal level** | +49 net (50 minus 1 upkeep) | +300 (10 paper) | 6.12 |

**GDP view (the series' metric).** Wages are not a GDP cost; only the paper
is, plus whatever the 1,500 workers would otherwise produce. If they would
otherwise be peasants (11 per 1,000 per week), a new level costs 6.35 per point
against 20 for vertical filing **[calc]**. Even if they would otherwise work
a 300-per-1,000 job, it costs 12.24. So by GDP, vertical filing loses to a
new level whenever workers and 100 construction points are available.

Superseded 2026-12-04: the game's GDP does not charge government
administration for its paper (it counts zero, insights.md). In the game's
GDP, vertical filing costs 0 per point and a new level 0.34 to 9.18
(its workers' lost output only) **[calc]**, so vertical filing wins. The
paper cost only shows in the treasury view below.

**Treasury view.** The state pays the wages. A level employs 1,500 to 2,250
workers across its three method groups (500 clerks, plus two 500 to 1,000
groups), 4,000 to 5,000 wage units (pop count times `wage_weight` **[file]**).
A new level is cheaper for the treasury than vertical filing below a wage
rate of **806 to 1,700 [calc]**, depending on the staff groups and on whether
its 100 construction points (at 720 per point) are repaid over 5 years. Wage
rates differ by state and over time, so this needs real wages from the
observer **[unverified]**, as does the wage unit itself (weekly £ per 10,000
workers times weight, from `POP_SIZE_PACKAGE`).

The new level also brings +10 tax capacity against the upgrade's +5, and
government administration gets economies of scale (section 7), so its
marginal level is worth more than a fresh one.

## 7. Economies of scale

Throughput multiplies inputs and outputs together (game text **[file]**), so
it never changes which method wins. It scales GDP per level and per worker.

Economies of scale give +1% throughput per level (`economy_of_scale`
**[file]**), capped at 20 levels in base (+10 from mechanized workshops, +20
from shift work, +10 from a power bloc principle, +10 from a character trait
**[file]**). The building-group file's own comment says the bonus applies
"for each level > 1" **[file]**, but the game counts the first level too:
level-1 buildings sit at +1% (observer run 2026-12-03, see insights.md,
Economies of scale). The table below uses the observed rule. It applies to
agriculture, extraction, plantations, ranching, manufacturing, power,
government (so government administration) and urban buildings, and not to
the construction sector **[file]**.

The bonus applies to every level of the building, so the level that takes a
building to n levels adds its own output plus 1% on each of the n - 1
existing levels: (0.99 + 0.02n) times a fresh level's GDP, up to the cap
**[calc]**. Value of the level that brings the building to n levels:

| n | Cap 20 | Cap 30 | Cap 50 |
|---|---|---|---|
| 10 | 1.19x | 1.19x | 1.19x |
| 20 | 1.39x | 1.39x | 1.39x |
| 30 | 1.20x | 1.59x | 1.59x |
| 50 | 1.20x | 1.30x | 1.99x |

If this holds, the level that takes a building to its cap is worth up to
twice a level spread elsewhere. That's probably the biggest minmax lever in
the dataset, and it needs a look in game first.

## 8. Techs (crude)

GDP gained per level by the methods each tech unlocks, summed over buildings,
per 10,000 research points **[calc]**. This counts one level of each affected
building, so it favours techs that touch many buildings. Weighting by real
building levels (see the questions) will reorder it.

| Tech | Era | Unlocks | GDP/level per 10k RP |
|---|---|---|---|
| compression ignition | 5 | 12 methods | 4,086 |
| pumpjacks | 3 | 10 methods + oil rig | 3,648 |
| watertube boiler | 2 | 7 methods | 3,170 |
| combustion engine | 4 | 3 methods + automotive | 2,400 |
| atmospheric engine | 2 | 6 methods + motor industry | 1,850 |
| nitroglycerin | 2 | 7 methods | 1,790 |

Techs that unlock buildings (manufacturies, enclosure, shaft mining) score 0
here because the value of a new building type needs the construction view.
That comes next.

## Checks before any of this is posted

One debug launch on an existing save covers all of these:

1. Is the construction sector's and government administration's GDP negative
   in the GDP breakdown?
2. A building's "economies of scale" line at a known level count, to confirm
   the formula in section 7.
3. Does the construction sector buy its goods when idle, or only while
   building?
4. Real wages by state and building (decides section 6's treasury view).
5. Every market's prices and every country's building levels over time
   (feeds the price pass and the tech weights).

Items 2, 4 and 5 are now logged by the observer mod's PME snapshot
(`tools/gen_pme_observer.py`); see `insights.md` for the run plan. Items 1
and 3 are answered (Lucca run, 2026-12-04): both count as zero, not
negative, and an idle construction sector buys nothing.
