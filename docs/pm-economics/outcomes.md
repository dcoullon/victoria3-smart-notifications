# PM economics: outcomes to lock

Draft 2026-12-04, for Damien to review. Once locked, any further work has to
answer one question: does it change one of these outcomes?

## Growth model

The construction loop is the core. Each arrow is a lever the series can
score.

```mermaid
flowchart LR
  T[Treasury] -->|goods for construction sector| CP[Construction points]
  IP[Investment pool] -->|private construction| CP
  CP --> B[New building levels]
  P[Population] -->|workers, peasants leaving subsistence| B
  B -->|output| G[Goods and prices]
  G -->|revenue minus inputs| B
  B -->|wages| P
  B -->|profit as dividends| P
  P -->|taxes on wages, dividends, consumption| T
  P -->|reinvested share of dividends| IP
  P -->|consumption| G
  G -->|cheaper construction goods| CP
```

How each link works, from the game's text **[text: concepts]** unless noted:

- **Profit:** a privately owned building with a positive balance pays part
  of its profit to its owners as dividends, which are taxed. Nationally
  owned buildings pay government dividends instead.
- **Reinvestment:** part of some professions' dividends goes into the
  investment pool. The share depends on the economic system law and on GDP;
  large economies waste some of it. The pool pays for private construction.
- **Treasury:** pays for the construction sector's goods, government
  buildings' wages and goods, and subsidies.
- **Population:** workers come from pops leaving subsistence or
  unemployment, so once the peasants are gone, growth is limited by births
  and migration. Pops spend wages and dividends on their needs, which sets
  demand and prices for consumer goods.
- **Construction goods:** cheaper construction goods mean each construction
  point costs less, so the same money buys more points.
- **The two lenses are two places where this loop jams.** Lens 1: not
  enough money reaches the treasury and the investment pool. Lens 2: not
  enough people.

## The scoring

GDP maxing advice for players, and anomalies for the developers. A building
is scored through two lenses.

**Lens 1: money is the limit.** This is most of the game: construction money
runs out before peasants do. Two parts, both per construction point:

- **GDP per construction point.** The scoreboard.
- **Money returned per construction point.** The fuel for more construction:
  profit reinvested by owners, dividends and taxes reaching the treasury.
  This is where wages matter. GDP doesn't subtract wages, so a building that
  pays most of its value out in wages scores the same GDP as one that keeps
  it as profit. The profitable one funds more construction. Data: the
  observer logs revenue, inputs and wages per building, so profit per
  building type is computable now. How profit splits into reinvestment,
  dividends and tax depends on laws (logged since observer v4).
- **Construction-loop bonus** for buildings making construction goods (wood,
  iron, tools, steel, glass): each level lowers that good's price in your
  market, so each construction point costs less. Converted into extra
  construction points, then into GDP at the average GDP per point. It depends
  on market size, so it's computed for two or three representative markets.

**Lens 2: workers are the limit.** Late game, after the peasants are gone.
GDP per worker, against what those workers would make elsewhere. Lighter
treatment: one table per era. Minmaxing matters less by then.

**A building must also pass one test:** GDP per worker at or above the going
wage. Below it, the building can't pay its staff, shrinks, or runs at a loss
(a loss counts as zero GDP).

**For techs:** weight each method gain by that building's share of GDP in
the era. The same upgrade on a building making 10% of GDP is worth ten times
one on a building making 1%.

## The five outcomes

### 1. Ten things a player should know

Two versions: basic, and advanced (needs the mechanism). Evidence status in
brackets.

Basic:

1. **What to build first with scarce construction money.** At observed
   prices, the top per construction point in every era: cash-crop
   plantations (coffee and tobacco in all three eras; tea and dye early;
   sugar and opium later) and logging camps. Iron mines only when iron is
   dear (4th in 1841). Not grain farms or ranches; copper and lead mines
   32nd to 34th early. (Ranking done; needs lens 1's money and loop terms
   and the demand check before posting.)
2. **Don't build vineyards.** Wine sells at 0.35 to 0.56 of base in all
   three eras; vineyards fall from 4th at base prices to 40th of 46 in 1885.
   (Done.)
3. **Which method upgrades are the big jumps, by era.** E.g. steel tools
   +1,295 per level in 1841, electric engines +1,583 in 1885. (Done; needs
   GDP-share weighting to say which matter for your economy.)
4. **Automate only when freed workers have a better job.** Peasants make
   about 11 GDP per 1,000 per week. (Done.)
5. **Stack levels in one building.** Economies of scale count from level 1;
   the level that takes a building to 20 is worth 1.39x a fresh one.
   (Observed and calculated.)

Advanced:

6. **How GDP is really counted.** Losses count as zero, market prices,
   government and construction purchases count as the seller's revenue.
   Lucca's GDP moved +33% and -30% when its construction queue started and
   stopped. (Observed.)
7. **Railways are infrastructure.** One steam railway level supports 10
   heavy-industry levels, which stacking needs. (Calculated from game files.)
8. **An idle construction sector buys no goods,** only wages. (Observed.)
9. **Bureaucracy: a new administration level or vertical filing,** decided
   by the wage rate in the treasury view. (Calculated; real wage rates
   observed.)
10. **The construction loop and the price formula.** (Formula observed; loop
    term not computed yet.)

Candidates from laws and companies (outcome 5) may replace weaker items.

### 2. Balance suggestions for the developers

- **Government administration in GDP:** paper is never charged, so in GDP
  terms vertical filing is free.
- **Pot stills:** lose GDP in all three eras while adding 350 workers.
- **Sugar beets and soil-enriching farming:** negative at every price set
  where available.
- **The telegraph:** no economic effect at all. History measures real market
  gains from it.
- **GDP accounting:** subsidised loss-makers count as zero, so GDP never
  shows their cost.
- More expected from the lens 1 profit data: buildings whose GDP per worker
  sits below normal wages, which can never pay their staff.

### 3. Visuals

Static images for Reddit; an interactive page optional.

1. Per building, each method step's GDP gain as a waterfall.
2. Best building and method combination by era: a heatmap of lens 1 score.
3. The tech tree, each tech shaded by priority within its era.

### 4. Tech priority by era (main deliverable)

Score = method gains each tech unlocks, weighted by each building's GDP
share in that era, per research point. Damien's priors to test: leaving
traditionalism, taxation, the company techs.

### 5. Laws and companies

Traditionalism against its alternatives, the taxation laws, and the
company techs, from game files plus the observed law and tax fields.

## Open points from the last review

- **Explosives factories score high per worker** (920 per 1,000 in 1885),
  but players need few of them: demand is narrow, so the price drops fast
  after a few levels. Any ranking needs a demand check: how many levels
  before the price falls. Same fix as GDP-share weighting.
- **"Resource buildings" was too vague;** item 1 above now names them.
- **Unit:** "+1,479 per level" is weekly GDP (£ per week) per building
  level, fully staffed, before throughput, at that era's median market
  prices.

## Work left, judged against the outcomes

| Work | Feeds | Needs the game? |
|---|---|---|
| GDP share by building type per era | 1, 3, 4 | no (1836, 1841, 1885) |
| Profit and money returned per building type (lens 1) | 1, 2, 3 | no, observer data |
| Construction-loop term | 1, 3 | no |
| Demand check (levels before the price drops) | 1, 3 | no |
| Tech priority score | 4, visual 3 | no for 3 eras; the 1860s need the multi-save session |
| Laws and companies | 1, 5 | no |
| Visuals | 3 | no |
| Multi-save session (early, mid, late, end game, about 7 months each) | 4 | yes |

Parked unless they change an outcome: same-month market price checks,
development buildings beyond railways, long-run growth limits, military.

Suggested order: GDP shares, then lens 1 profit data (both feed every
outcome), then the tech score.
