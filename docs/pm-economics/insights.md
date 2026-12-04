# PM economics: insights log

Running log for the Reddit series. Game 1.15.2 unless noted; the base-price
pass reran identically on 1.15.3 (2026-12-04).

## Sources

Every claim carries the source it rests on, strongest first:

1. **[observed]** measured in a running game (observer log, screenshot).
   The only source that shows what the engine actually does.
2. **[data]** a value in the game's script files that the engine reads
   (method inputs, modifiers, define values, law rates). The number is real;
   what it does is still read from text or comments, so the effect can be
   misread.
3. **[text]** in-game text: tooltips, concept and modifier descriptions
   (localization files). Written by the devs for players; can be stale or
   simplified.
4. **[comment]** a developer comment inside a game file (defines, building
   groups, static modifiers). Not shown to players; can be stale.

Plus **[calc]** computed by `tools/pm_economics*.py` from the sources named,
**[user]** Damien's call or observation from his games, **[assumed]** my
assumption, **[unverified]** waiting for an in-game check.

Insights that go into a post get a simple in-game verification recipe, written
near the end of the project, not before **[user, 2026-12-02]**.

## Metric

- Country GDP: value of goods produced minus goods used as inputs, at market
  prices **[text: `concept_gdp_desc`]**. Damien flagged that the code may
  not match the text **[user]**. It mostly does, with two rules the text
  leaves out. See "How the game counts GDP" below.
- The `gdp` script value is annual: exactly 52 times the weekly
  `GetMarketGDPValue` in the median market **[observed: Spain save,
  2026-12-04]**.
- Wages are not a GDP cost; they are a treasury or owner cost. Keep the GDP
  view and the treasury view apart **[user, 2026-12-02]**.
- Working metric: **GDP per construction point** for the whole series
  **[user, 2026-12-02]**. Once the big insights are in, recheck each one
  under GDP per worker (likely the late-game metric) and report which flip.
- The constraint that binds picks the ratio: GDP per construction point
  (most of the game), per worker (out of peasants), per qualified worker
  (literacy-bound), per £ of wages (what investors and the treasury see).

## How the game counts GDP

Weekly country GDP = the sum over the country's buildings of (revenue minus
input costs), where **a building running at a loss counts as zero**,
**ownership buildings and trade centers are left out**, and goods are valued
at **market prices**, not local state prices **[observed; calc in
`pme_obs_report.py` section 8]**.

Evidence:

- Lucca, 97 monthly snapshots Feb 1836 to Feb 1844 (Damien's run,
  2026-12-04, log backed up in the game's `logs/pme_run_2026-12-04_lucca/`):
  median 1.001 of the game's weekly GDP, 67 months within 1%, 88 within 3%,
  all between 0.932 and 1.112. Lucca is a one-state market, so local and
  market prices are the same there (all 7 goods checked equal on the one
  same-tick snapshot, Feb 1844).
- Without the loss rule, Lucca fits 17 months within 3% (0.895 median). It
  broke exactly when buildings ran at a loss: the port after Damien switched
  it to basic port (563 a week of clippers against about 300 of sales) and
  the textile mill in mid-1838.
- Ten biggest countries, 20 snapshots (1836 and 1841): 0.781 to 0.929 at the
  local prices their buildings trade at, 0.917 to 1.051 (median 1.010, 17 of
  20 within 5%) revalued at market prices. The market prices are from the
  yearly snapshot, 1 to 5 months older than the building data, so a few %
  of the remaining spread is price drift **[observed; calc]**. Revaluation
  assumes each building's goods are in its active methods' proportions.
- Revenue without subtracting inputs is about 2x GDP in Lucca and 1.5 to
  2.5x in the big countries: GDP is not gross output.

What follows:

- **The construction sector counts as zero.** Lucca, April to September
  1842: 0 revenue, 2,847 to 2,863 a week of goods, fit 0.999 to 1.001 with
  it at zero. Subtracting its spending would give 0.02 to 0.03 **[observed]**.
- **An idle construction sector buys no goods.** Same building, October
  1842 on: inputs 0, still 1,000 workers paid **[observed]**.
- **Government spending on goods raises GDP.** The buyer counts zero and the
  domestic seller's revenue counts. Lucca's GDP rose 33% (+728 a week) the
  month construction started and fell 30% (-888) the month it stopped
  **[observed; calc]**.
- **Government administration counts as zero** and logs no input cost of its
  own (paper is paid from the budget, Lucca had none to buy) **[observed]**.
- **A subsidized loss-maker costs no GDP**: the port's loss was not
  subtracted **[observed]**.
- Consequence for the series: the game's GDP does not charge government or
  construction for the goods they use. Any decision about government
  buildings (bureaucracy, construction) needs the treasury view next to it,
  or GDP calls every paper upgrade free. See Bureaucracy.
- Still open: why trade centers are excluded (one building, so this may not
  generalize); GDP in months of sharp change (Lucca's worst five months are
  its first, the month the furniture manufactory opened, and the month the
  construction queue emptied). The observer logs market prices only yearly;
  logging the building's market prices in the building block would make the
  big-country test same-tick.

## Construction

- Construction methods never change staff count: 1,000 per level for all
  four. The mix shifts: machinists 0, 50, 150, 150; engineers only at arc
  welded (50) **[data: 13_construction.txt]**.
- Per construction sector level, points go 2, 5, 10, 15 **[data]**: iron
  frame +150%, steel frame +100%, arc welded +50% **[calc]**. Per £ of goods
  the gains are smaller: +39%, +33%, +2.5% **[calc]**. So iron and steel frame
  are big techs when sector levels or workers bind, and still +33 to +39%
  when goods money binds. Arc welded is mostly a worker saving.
- Each construction sector level adds `state_construction_mult` +0.002,
  0.004, 0.007, 0.01 per staffed level by method **[data]**, which the
  modifier text calls a bonus to weekly construction progress in that state
  **[text]**. 30 arc welded levels in one state = +30% there **[calc]**.
  Implication to test: put construction sectors where you build most
  **[unverified]**.
- Construction sector throughput techs: reinforced concrete +15% (era 3),
  pneumatic tools +10% (era 4) **[data]**. The construction sector's building
  group has no `economy_of_scale = yes` **[data]**, so no economies of scale
  **[comment: header of 00_building_groups.txt]**.
- A single project progresses at most 10 points per week at start
  (code static modifiers), +30 from five techs **[data]**; "the maximum
  amount of construction that a project can progress in a single week"
  **[text]**. An 800-point building takes at least 80 weeks at start, 20 at
  full cap **[calc]**: early heavy industry is slow even with points to spare.
- The construction sector counts as zero in GDP, not negative, and buys no
  goods when idle **[observed: Lucca 1842, see How the game counts GDP]**.
  Judge it per point, never by own GDP. (Corrects "GDP-negative by
  definition", read from the GDP text.)
- Construction loop **[user]**: goods that feed construction (wood, fabric,
  iron, tools, steel, glass, explosives, electricity, copper **[data]**) are
  better investments than goods with a narrow market, because your own
  construction keeps their price up as you grow. Vineyards and other consumer
  goods hit below-base prices sooner.

## Companies

- A company boosts its building types: +10% throughput and +30%
  construction progress at start **[data: code static modifiers]**, plus a
  prestige-rank modifier of the same size scaled by rank, up to 2x for rank
  1 in the top 10 **[comment on that modifier; data: TOP_PRESTIGE_RANK_BONUS_SCALE]**.
  So +10 to +30% throughput and +30 to +50% construction **[calc]**. +30 to
  +50% progress = 23 to 33% fewer points for what the company builds
  **[calc]**.
- Prosperous companies add their own modifier, often +10% throughput on
  another building type **[data]**; it activates at prosperity 100 and
  stops below 75 **[data, comment in defines]**.
- Company limit techs: corporate charters, joint stock companies, investment
  banks, corporate management, macroeconomics, +1 each **[data]**. Over the
  limit, all company bonuses shrink **[comment in defines; text: alert]**.
- Scope of the bonuses **[user, 2026-12-02]**:
  - Throughput applies only to the company's share: "a multiplier of X from
    N out of M levels owned by the Company Headquarters"
    **[text: `COMPANY_THROUGHPUT_BONUS_MULT`]**. A company owning 5 of 20
    levels gives a quarter of its bonus to that building.
  - Construction applies to progress "added by Companies to their
    associated buildings", i.e. levels the company itself builds through the
    private queue **[text: modifier description]**. So it is not a discount
    on all construction of that type. In-game check: the progress breakdown
    on a company-built queue item **[unverified]**.
  - The construction bonus is multiplied down when the company builds a type
    "not normally available" to it, i.e. one it has by industry charter
    **[text: `COMPANY_CONSTRUCTION_EFFICIENCY_BONUS_MULTIPLIER_DESC`]**. The
    size of the cut is engine code, in no script file **[unverified]**.
- So the real lever is the company's share of the private queue. What the
  investment AI does **[data and comments: 00_ai.txt]**:
  - A building type with an established company gets its score multiplied
    by 1 + 2.0, scaled by the share of the investment pool that comes from
    companies relative to its history
    (`PRODUCTION_BUILDING_AUTONOMOUS_INVESTMENT_COMPANY_MULT`). A monopoly
    raises that to 1 + 3.0; a company's chartered country gets a further x2.
  - Ownership buildings tilt investment toward what they like in proportion
    to their share of the pool (clamped 0.25 to 1.0).
  - Implication: more company-owned levels mean more pool from companies,
    which means more company-built levels, a feedback loop; monopolies
    strengthen it **[calc logic]**. Open question: how much of the private
    queue companies take in practice, and what moves it **[unverified]**.
- The earlier "company slot = up to a third off construction for that type"
  overstated it: it only covers what the company builds itself.

## Economies of scale

- +1% throughput per level (`economy_of_scale` static modifier
  `building_throughput_add = 0.01`), capped at 20 levels, +10 from
  mechanized workshops (era 2), +20 from shift work (era 3) **[data]**.
  Counted "for each level > 1" **[comment: 00_building_groups.txt]**. The
  game counts the first level too. Staffed level-1 buildings with economies
  of scale: 131 of 446 at exactly +1%, 22 at 0. Without economies of scale:
  168 of 337 at exactly 0, 2 at +1% **[observed: Spain save, 9 countries,
  1883 and 1885, 2026-12-04; `tools/pme_obs_report.py` section 2]**. The
  rest carry other bonuses or penalties on top. The first run (4 countries,
  2026-12-03) showed the same. The cap is not visible yet: too few
  high-level buildings without other bonuses.
- Ownership buildings (manor houses, financial districts) never get a
  positive throughput bonus: 500 staffed, none above 0, 5 manor houses
  slightly negative. Their group chain still says `economy_of_scale = yes`
  through `bg_urban_facilities` **[observed, same run; data]**. Subsistence
  buildings are excluded as the header says.
- Plain version, with the first level counted as observed: a 20-level
  building runs at +20% on every level. Building its 20th level adds that
  level's own output plus +1% on the other 19, so 1.39 levels' worth. Past
  the cap a new level is worth 1.20 **[calc; cap assumed to count levels the
  same way, unverified]**. (Under the comment's rule these were +19%, 1.38
  and 1.19.)
  Consequence: stack levels in one building before opening a second site,
  until the cap or the state's resource limit.
- Applies to agriculture, extraction, plantations, ranching, manufacturing,
  power, government and urban buildings; not to construction **[data]**.
  Government administration gets it, which adds to the case for more admin
  levels over vertical filing.
- Throughput scales inputs and outputs together **[text: modifier
  description]**, so it never changes which method wins. The text could be
  wrong **[user]**; the observer data checks it **[unverified]**.

## Bureaucracy

- By GDP, a new horizontal level costs 6.12 to 12.24 goods per point
  depending on what its workers would otherwise make, against 20 for
  vertical filing **[calc from data]**. Vertical filing loses whenever workers
  and 100 construction points are available.
- Correction 2026-12-04: that GDP view charged the paper as a GDP cost. The
  game does not: government administration counts zero whatever it buys
  **[observed, see How the game counts GDP]**. Vertical filing keeps the
  same 500 clerks and adds 10 paper **[data]**, so in the game's GDP it costs
  0 per point. A new level costs only its 1,500 workers' lost output: 0.34
  per point if they were peasants, 9.18 if they had a 300-per-1,000 job
  **[calc]**. By the game's GDP, vertical filing always wins; the paper cost
  only shows in the treasury view. Which view the series uses for government
  buildings is open **[unverified, Damien's call]**.
- Most countries at that stage still have peasants, so the naive "always
  upgrade" is wrong **[user]**. Peasants make 11 GDP per 1,000 per week
  **[calc from data]**.
- Treasury view: a new level is cheaper below a wage rate of 806 to 1,700,
  depending on staff groups and construction repayment **[calc from data]**.
  The wage unit (weekly £ per 10,000 workers times `wage_weight`) was my
  reading of `POP_SIZE_PACKAGE` **[assumed]**. The logged wage bills fit it:
  wage bill / (wage rate x employed / 10,000) comes out as the staff's mean
  wage weight, 0.211 in subsistence farms (peasants 0.2), 3.48 in government
  administration (bureaucrats 4, clerks 1.5) **[observed: 1883 save,
  2026-12-03; calc]**.
- All government administrations in a country share one wage rate
  **[observed]**. 1883: Russia 554, USA 592, France 629 to 642, Germany 664
  to 670, Austria 555, Ottomans 577, Netherlands 744. 1885: Qing 554,
  Russia 554, Britain 790, Spain (Damien) 1,249. Eight of nine sit below
  806, so a new level beats vertical filing for the treasury there. Spain
  sits inside the 806 to 1,700 band, where the answer depends on the staff
  mix and construction repayment **[calc on observed wage rates]**.
- Correction 2026-12-02: a level employs 1,500 to 2,250 workers (three
  staffed groups), not 1,000. The first pass's 2,750 wage units and
  1,466 to 2,473 threshold were wrong.

## Automation

- Rule so far: automate only when freed workers have a better job.
  Break-even per 1,000 freed workers per week ranges 20 (tractors) to 367
  (automotive assembly lines), median 150 over 81 steps **[calc from data]**.
- Owner-profit view **[user idea]**: automation raises a building's profit
  when wages saved exceed extra inputs. For laborers that is a wage rate
  above 10 x the break-even per 1,000 **[calc; wage unit assumed]**. Wages
  rise where workers are scarce, so a wage-rate rule approximates the GDP
  rule without counting peasants.
- By tech (median break-even per 1,000 freed) **[calc from data]**:
  mechanized farming 20, compression ignition tractors 40, threshing machine
  60, railways 150 (19 steps), steam donkey 180, conveyors 180 (50 to 367),
  watertube boiler 233, rotary valve engine 300, electrical capacitors 300.
  Cheap automation sits in farming; factory engines are the expensive end.
  Full list: `automation_steps.json`.
- Chainsaws cut 500 laborers but add 250 engineers, so wage units rise:
  never a wage saving **[calc from data]**.
- Rebalance candidates for the series' last post: the rotary valve and
  capacitor steps.

## Prices and own demand

- Market price = base x (1 + 0.75 x clamped (buy - sell) / min(buy, sell))
  **[observed: Smart Treaties observer, receiver-side median error 0.011%
  over 10,078 logged prices, docs/smart-treaties-next.md]**. Range 0.25x to
  1.75x base (`PRICE_RANGE = 0.75`) **[data]**.
- Your own demand moves your price: in a market balanced 1,000 bought and
  1,000 sold, +200 paper demand moves paper from 30 to 34.50 **[calc]**.
  To model it we need each market's buy and sell orders, which the observer
  now logs.
- GDP subtlety: when a good is made and used as an input inside your own
  market, a higher price adds to the producer's GDP what it takes from the
  user's, so the total barely moves. The price rise counts when the good is
  imported (a loss), exported, or bought by pops rather than buildings (a
  gain) **[calc logic from the GDP text, to check with data]**. The treasury
  still pays more for government paper either way.
- Since buyers that count zero in GDP (government, construction sector, a
  building at a loss) lose nothing in GDP when they pay more, a price rise on
  what they buy is a pure GDP gain for the domestic seller **[calc from the
  observed GDP rule]**.
- 150 of 190 method steps not unlocked by a law change sign somewhere in the
  0.25x to 1.75x price band **[calc from data]**. Real prices decide most
  choices.

- Rankings at observed prices (1836, 1841, 1885): `observed-price-pass.md`.
  Resource buildings hold 9 or 10 of the top 10 per construction point in
  every set; vineyards fall from 4th at base to 40th of 46 in 1885 (wine at
  0.35 to 0.56 of base); pot stills lose GDP in every set **[calc on
  observed prices]**.

- GDP by building type in real countries (`pm_lens1.py`, `lens1.json`)
  **[observed; 1883-85 inputs estimated from methods, median 1.000 of
  logged inputs in 1836-41, 10% of buildings overestimated up to about 2x]**:
  - Subsistence farms hold 36% of GDP in 1836 and 10% in 1883-85; urban
    centers 5% then 11%.
  - Among built types (53 to 56), the top 5 hold 37% of their GDP and the
    top 10 about 60%, in every era. Biggest: logging camps (7.6% in 1836),
    coal mines (7.8%) and tooling workshops (6.8%) in 1883-85.
  - Profit per construction point (lens 1, money): plantations lead every
    era (tobacco 4.71 a week in 1836; opium 5.04 in 1841; cotton 3.96 in
    1883-85), with logging camps near the top early. Shipyards top 1883-85
    at 5.56.
  - Wages take 7% to 38% of value added in the top plantations.
  - 1883-85: the median textile mill, furniture manufactory, rye, wheat and
    rice farm level does not cover its wages **[estimated inputs, check
    before posting]**.
- Tech priority weighted by GDP share: `tech-priority.md`.

## Series scope (Damien, 2026-12-04)

- GDP maxing first; military techs later. GDP at market prices is good
  enough and only feeds the scoreboard; players rarely run buildings at a
  loss outside development buildings **[user]**.
- Production buildings: (1) which are best, to push the economy toward;
  (2) which method steps make the biggest jumps; (3) which "improvements"
  are bad and should be reworked.
- Development buildings (railways, ports, power plants) get their own lens:
  the value of what they enable, or a productivity comparison of their
  methods.
- Then techs: overall and era by era. Damien's priors: leaving
  traditionalism, taxation, and the techs that unlock companies matter most
  **[user]**.

## Market access price impact (MAPI)

- Buildings buy and sell at the local (state) price, set by local
  production and consumption and pulled toward the market price by the
  state's market access and MAPI **[text: `concept_local_price_desc`]**.
  High MAPI means fewer local price distortions **[user]**. The exact blend
  formula is engine code **[unverified]**.
- MAPI starts at 0.75 (code static modifiers) **[data]**. Techs: stock
  exchange +0.10 (era 1), zeppelins +0.05 (era 4), macroeconomics +0.05
  (era 5) **[data]**, so 0.95 with all three **[calc]**. Traditionalism -0.15
  (0.60); unincorporated states -0.10; bankruptcy -0.10; a decree +0.05
  **[data]**.
- Market access starts at 100% and drops when infrastructure usage exceeds
  infrastructure **[text: `concept_market_access_desc`]**: infrastructure is
  the other half of the lever.
- To value these techs we need the spread between local and market prices.
  In Damien's Spain, all 41 states at 100% market access, the median good
  sits 9.2% to 10.4% away from the market price in the median state (4% to
  18% across states) **[observed: three snapshots, Feb 1884 to May 1885]**. That gap is what MAPI and
  market access act on. This save cannot show how access moves it: of 301
  top-10 states with local prices, 293 sit at 100% access in 1883 to 1885
  **[observed]**. Observer v4 logs every state's local prices and market on
  the same tick, for later saves where access varies.
- Prices against base, by building: median revenue is 0.90 of what base
  prices predict for the active methods, over 2,254 goods buildings in 9
  countries. Plantations sit far below (tea 0.34, vineyards 0.44, tobacco
  0.56); shipyards 1.50, railways 1.10 **[observed revenue; calc against
  the base-price pass]**. Fits the construction-loop point: consumer goods
  fall below base first.

## Money into the system

- Construction is only as fast as what pays for it: the treasury
  (taxes, government dividends) and the investment pool **[user]**. The
  recommendations must rank these levers next to method efficiency.
- Economic system laws carry the big money modifiers
  **[data: 01_economic_system.txt]**:
  - Traditionalism: -50% investment pool efficiency for every investing
    class, -25% tax capacity, MAPI -0.15. Leaving it is likely one of the
    biggest single gains **[user, to quantify]**.
  - Unlocking techs: interventionism (manufacturies), agrarianism and
    industry banned (romanticism), laissez-faire (international trade),
    extraction economy (colonization), command economy (central planning).
  - Government dividends efficiency: interventionism +0.25, agrarianism and
    industry banned +0.30, command +0.40; techs central planning and modern
    financial instruments +0.05 each.
  - `country_private_construction_allocation_mult`: traditionalism 0.25,
    command 0.10, cooperative 0.35, interventionism and agrarianism 0.50,
    laissez-faire 0.75. It is "the fraction of weekly construction that will
    be preferentially allocated to private construction" **[text: modifier
    description]**.
  - Government dividends reinvestment (laissez-faire +1.0, others +0.25 to
    +0.5) is the fraction of dividends from state-owned levels paid into the
    investment pool instead of the treasury **[text: modifier description]**.
  - Laissez-faire: +25% pool efficiency for shopkeepers and capitalists,
    dividends reinvestment +1.0.
- Investment pool contribution at start (code static modifiers) **[data]**:
  machinists and farmers 10%, engineers and bureaucrats 15%, shopkeepers,
  clergy and aristocrats 20%, capitalists 30%. What these percentages are a
  share of (income or dividends) is engine code **[unverified]**. Postal
  savings (era 2): +15% pool efficiency for farmers, shopkeepers,
  bureaucrats, engineers, machinists **[data]**.
- Tax laws set the rates per tax level **[data: laws/01_taxation.txt]**.
  Consumption tax is the same in all five (15% to 35%). The rest:
  - land-based: land tax 40% to 100%;
  - per-capita (currency standards): per capita 40% to 100%, land 20% to
    50%, income 5% to 15%;
  - proportional (egalitarianism): income 10% to 30%, dividends 2.5% to 20%;
  - graduated (socialism): income 10% to 20%, dividends 10% to 30%.
- Graduated taxes income less than proportional and dividends more. If the
  rates apply flat, graduated raises more once dividends exceed 0%, 20%,
  33%, 43% or 50% of taxed income, from very low to very high tax
  **[calc; flat application assumed, the engine may scale by wealth]**. That
  fits Damien's runs **[user]**: industrial economies pay a lot of
  dividends. Trade-off to check: dividends tax may come out of what feeds
  the investment pool, so it could move money from private to government
  construction rather than add it **[unverified]**.
- Tax capacity: 10,000 pops taxed efficiently per point
  (`INDIVIDUALS_TAXED_PER_TAX_CAPACITY`) **[data; meaning from its comment]**.
  A horizontal admin level adds 10 points **[data]**, enough for 100,000 pops
  **[calc]**: another link from bureaucracy to construction money.
- The observer logs income, dividends, poll and consumption tax, market fees
  and investment income per country, so a save before and after a tax law
  change would show the real effect.
- Open question, advanced candidate **[user, 2026-12-02]**: when is a £
  worth more left in the economy (lower taxes) than taxed into government
  construction? Working hypothesis **[calc logic, unverified]**:
  - Construction points are shared: the private queue gets its allocation
    first, the government queue the rest **[text]**. Each queue pays its own
    goods: treasury for government, investment pool for private.
  - A taxed £ can buy about £1 of government construction goods. A £ left
    with pops reaches the pool only at its contribution rate (10% to 30% at
    start, times efficiency **[data]**), the rest goes to consumption.
  - So for construction alone, taxing wins by roughly 3 to 10 times, unless
    the private allocation is going unused for lack of pool money while the
    government queue is already funded. Then the next pool £ unlocks points
    that would otherwise sit idle, and lowering taxes (or reinvesting
    government dividends) can win.
  - Other sides to weigh: private builds get the company construction bonus,
    government builds don't **[text]**; consumption raises demand and
    building profits; lower taxes raise living standards.
  - Wealth effect **[user, 2026-12-02]**: money left with pops raises their
    wealth, and richer pops consume more, which feeds demand. Probably
    minor early, bigger late. Parked: out of the optimisation model because
    it makes the simulation too complex; mention it only in the
    advanced post as "when to let your people get richer".
  - Construction use, three snapshots Feb 1884 to May 1885 **[observed]**:
    Damien's Spain uses all of it, split exactly 50/50 between government
    and private (laws not logged; interventionism's private allocation is
    0.50 **[data]**). The AI leaves points idle in 24 of 27 country
    snapshots, Qing most (695 to 961 unused against about 700 used), and
    3 to 6 of the 9 AI countries had no government construction running at
    each snapshot. Why the AI idles (money, queue, AI choice) is not in the
    log **[unverified]**.
- Tech ranking must count these: a tech that unlocks a better economic law
  or adds MAPI can outrank any production method tech **[user]**.

## Long-run limits on growth (parked for the advanced posts)

**[user, 2026-12-02]**. Out of the first quantitative pass; revisit for the
advanced end of the series.

- Population: every method needs workers, so growth stops when people run
  out. Levers: births minus deaths, immigration, and the share of people who
  can work. The observer already logs employed, subsistence and unemployed
  workers per country and state, which shows when labour starts to bind.
- Finite resources: state resource caps, with rubber and oil the usual
  limits in late game. Levers: conquest, foreign investment.

## Post ideas

- Series shape **[user, 2026-12-02]**: start simple, build up, end with an
  advanced-players post. Each insight gets a level when it goes into a post:
  basic (a rule anyone can apply), intermediate (needs the mechanism),
  advanced (non-obvious engine detail most players don't know).
- Advanced candidates so far:
  - Company construction bonus cut on chartered types **[text]**.
  - Company throughput only on the company-owned share of a building's
    levels **[text]**.
  - Investment AI weights company building types up to x3 (x4 with a
    monopoly), scaled by the companies' share of the investment pool
    **[data and comments]**.
  - Each construction sector level speeds construction in its own state
    **[data, text]**.
  - A single project's weekly progress cap (10, up to 40 with techs)
    **[data, text]**.
  - Economies of scale apply to government administration **[data]**.
  - Local prices vs market access price impact; traditionalism's -0.15
    **[text, data]**.
- Building ranking as a frontier: "build X until its good falls to price
  p, then Y" **[user]**. Resource buildings repay construction 3.9 to 16
  times faster than heavy industry at base prices **[calc from data]**.
- Tech ranking two ways: one level of everything (crude), and weighted by the
  levels players actually have early, mid and late **[user]**. Techs are
  era-gated, so weight each tech by the levels present when it is
  researchable. Economic techs first; others later.

## Data we still need

- **[observed]** so far: the price rule, economies of scale from level 1,
  none on ownership buildings, the wage unit, government wage rates, how
  the game counts GDP (Lucca run, 2026-12-04), the construction sector's
  goods use, local price spread in Spain, revenue against base prices, idle
  AI construction. The observer mod's PME snapshot
  (`tools/gen_pme_observer.py`) logs prices over time (market, world,
  local), wages, building levels, throughput and active production methods
  (v2), GDP, budget and tax breakdown.
- 2026-12-04 run (Spain save, archived in the game's
  `logs/pme_run_2026-12-04/`): three yearly snapshots (Feb 1884, Feb 1885,
  May 1885) and 3,936 buildings: ranks 1 to 4 in 1885, 6 to 10 in 1883
  (rank 5, the USA, only in the 12-03 run). Every field
  printed a number, 0 archive gaps over 16 rotations. A number is not proof
  of meaning: investment income equals private construction goods spending
  in most countries, and dividends tax is 0 in 9 of 10 (law-dependent?).
  Check each C4/C5 field against the in-game budget before using it.
- Still missing: the laws in force (they explain the 50/50 construction
  split and the tax fields), and a market access below 100% next to local
  prices (S2 and the
  building-block SP lines of the top 10 may already give it).
- 2026-12-03: the snapshot ran by accident during a Build Forecast playtest,
  without the archiver. Only four countries' buildings survived (1883 save,
  backed up in the game's `logs/pme_run_2026-12-03/`); the first month
  (markets, GDP, countries, states) rotated away. Russia's building block
  alone wrote 375 KB in one second.
- Run recipe: start `python tools/log_archiver.py` first. It recovers
  bursts that rotate debug.log several times between polls (simulated in
  `tools/test_log_archiver.py`). Load a save and run 12 months (prices,
  countries and states log in the first month; buildings go one country per
  month over 11 months). Timers are named per observer version (v3), so a
  save made under an older version restarts the cycle; a save made under
  the same version resumes it. Read with `python tools/pme_obs_report.py`.
