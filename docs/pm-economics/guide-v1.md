# GDP-max guide v1: rules to test in a real game

2026-12-04. Built from base prices (`loop-rule.md`), AI and Spain 1885 GDP
shares (`tech-priority.md`). Not yet from a player's game played start to
finish: Damien's next game is the test. Each rule says what would prove it
wrong.

## Building

1. **Fix shortages first.** A good below half its demand cuts output up to
   50% on every building that uses it (game defines).
2. **Keep construction goods at or below base price.** They set what a
   construction point costs: wood 75% of it in era 1, iron 56% with iron
   frame, steel 46% and glass 30% with steel frame. At 1.75x across the
   board the same money buys 43% fewer points.
   *Wrong if:* construction goods sit above base for years and your GDP
   growth keeps pace with a game where they don't.
3. **Otherwise build the most GDP per construction point at today's
   prices,** which early is a cash crop: tobacco 6.80 a week per point,
   coffee 6.25, logging 5.00, a steel mill under 2 (base prices).
4. **Stop on a cash crop when its price falls below its threshold**, where
   a logging camp pays as well: tobacco 0.74x base, coffee 0.80x (0.65x
   from era 2), dye 0.83x, sugar 0.93x.
   *Wrong if:* cash crops above these prices still lose you GDP growth
   against loop buildings.
5. **Stack levels in few states.** Economies of scale give +1% per level up
   to 20, 30 with mechanized workshops, 50 with shift work. In 1885 Spain
   35% of GDP sat in buildings above 20 levels.

What this challenges in your current play: "highest price first" ignores
construction cost. A steel mill on steel at 1.5x still makes less per point
than tobacco at base. Rule 2 is why you build it anyway, and rule 2 only
asks for base price, not a surplus.

## Techs, in order (Spain-weighted GDP added)

| When | Tech | GDP added | Why |
|---|---|---|---|
| era 1 | steelworking | +10.5% | saw mills on logging camps, tooling workshops |
| era 2 | mechanical tools | +9.3% | tooling workshops, paper |
| era 2 | bessemer process | +8.4% | steel mills |
| era 2 | watertube boiler | +7.4% | iron and coal mines |
| era 2 | mechanized workshops | +4.7% | textiles, furniture, scale cap 30 |
| era 2 | nitroglycerin, atmospheric engine | +4.3%, +4.0% | mines |
| era 3 | vulcanization | +6.3% | rubber grips in tooling, needs rubber |
| era 3 | electrical generation | +6.3% | electric saw mills, tobacco |
| era 3 | shift work | +3.2% | only once buildings pass 30 levels |
| era 5 | compression ignition | +11.1% | diesel pumps in coal and iron mines |

Scores assume every level switches and the inputs can be bought. Tax
capacity, construction and company techs are not scored yet; keep your
current priority on them.

*Wrong if:* in your game these techs, researched in this order, don't show
as GDP jumps of roughly these sizes once the methods switch.

## What the observed game must log

Yearly: every building of yours (level, method, revenue, inputs, wages),
local prices, construction points and their cost, treasury and investment
pool. The observer only logs a player's buildings in countries of three
states or fewer today; that needs changing before the game starts.
