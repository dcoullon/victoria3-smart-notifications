# Where profit goes: dividends, reinvestment, taxes (game files, 1.15.3)

2026-12-04. Read from `common/laws/01_economic_system.txt`,
`01_taxation.txt`, `static_modifiers/00_code_static_modifiers.txt`,
`defines/00_defines.txt` and the modifier descriptions **[sourced]**.
Seeds outcome 5 (laws) and the model's money split.

## Private buildings

Profit is paid to the owning pops as dividends, taxed by the dividends tax.
Each profession reinvests a share into the investment pool:

| Profession | Base share reinvested |
|---|---|
| capitalists | 0.30 |
| shopkeepers, clergymen, aristocrats | 0.20 |
| engineers, bureaucrats | 0.15 |
| machinists, farmers | 0.10 |

That share is then scaled by the economic system's efficiency modifier
(table below), cut by up to half when the owners' levels are subsistence
buildings (`REINVESTMENT_SUBSISTENCE_FRACTION_REDUCTION = 0.5`), and cut
again in large economies. The game describes this last cut in
`concept_reinvestment_desc` and `concept_government_dividends_desc`, but its
formula is not in the defines: hard-coded, unknown **[unknown]**.

The pool pays only for private construction. When the treasury builds
something the pool is allowed to fund, the pool refunds the treasury
(investment income).

## Government-owned buildings

Their dividends are split: a fraction (the "reinvestment" modifier) goes
into the investment pool, and the rest, times the "efficiency" modifier
(base +0.25), goes to the treasury as government dividends.

## By economic system

| Law | Gov. dividends to pool | Gov. dividends efficiency | Private construction allocation | Reinvestment efficiency by profession |
|---|---|---|---|---|
| traditionalism | +0.25 | | +0.25 | shopkeepers, bureaucrats, capitalists, farmers, clergy, aristocrats -50%; also tax capacity -25% |
| interventionism | +0.50 | +0.25 | +0.50 | |
| agrarianism | +0.50 | +0.30 | +0.50 | aristocrats, clergy, farmers +50%; capitalists -25% |
| industry banned | +0.25 | +0.30 | +0.50 | aristocrats contribute +0.25 |
| extraction economy | | | +0.50 | shopkeepers, bureaucrats -50%; capitalists -25%; farmers, clergy, aristocrats -75% |
| laissez-faire | +1.00 | | +0.75 | shopkeepers, capitalists +25% |
| cooperative ownership | +1.00 | | +0.35 | shopkeepers, farmers +25%; workers get +0.75 of company dividends |
| command economy | | +0.40 | +0.10 | pool disabled and seized; bureaucrats +25%; government gets +0.75 of company dividends |

Traditionalism halves every private reinvestment and cuts tax capacity a
quarter, which is the mechanism behind "get out of traditionalism first".

## Taxes on the money that funds construction

| Law | Income tax (very low to very high) | Dividends tax |
|---|---|---|
| proportional | 10% to 30% | 2.5% to 20% |
| graduated | 10% to 20% | 10% to 30% |
| per capita | 5% to 15% | none |
| land-based, consumption-based | none | none |

Consumption tax: 15% to 35% under every law listed.

## Welfare laws and wages

`common/laws/02_welfare.txt`, `institutions`, `modifiers_l_english.yml`:

| Law | Wage target ("minimum wage") | Other |
|---|---|---|
| no social security | | |
| poor laws | | welfare political strength -15% |
| wage subsidies | +10% | |
| old age pension | +15% | welfare payments +0.10, dependents' wage +20% |

"Building wage target" is what a building treats as an acceptable wage:
raising it raises average wages over time. The social security
institution adds welfare payments +0.20 per level. Hard floor in the
defines: a wage rate never drops below 10 a week per 1,000 workers
(`MINIMUM_WAGE_RATE`). Unincorporated states get -20% wage target.

Higher wages cut profit (less dividends and reinvestment) and raise income
and consumption tax and pop demand. Which wins is what a mid-campaign
switch shows: the yearly logs carry the law (C6), every building's wage
rate and wage bill (B2), and the pool and taxes (C4, C5), so the year
before and after the switch can be compared.

## GDP-linked rules in the current files

- Minting: +1 per 1,000 GDP (`country_gdp` static modifier, multiplier
  capped at 200,000).
- Free construction: `country_gdp_construction` gives 10 points, scaled by
  GDP (defines: base 0.2, scaled 0.8, divisor 2,000,000, max 1.0). The
  direction is not confirmed: Lucca, with a GDP of 57,658 in Feb 1836,
  logged 10.00 base construction, which does not fit "small GDP gets 2".
- The large-economy cut on reinvestment above.

Damien recalls an older boost below a GDP threshold. The installed files
only show the rules above; I could not check older versions **[unknown]**.

## What the observed campaign measures

The observer (v5) logs yearly for the player: laws (C6), investment pool,
its weekly change, government dividends, construction spending (C4), each
tax (C5), and the pool's reinvestment breakdown by building (C7 to C9,
untested functions). Starting under traditionalism or extraction economy
and switching laws shows each law's effect on reinvestment in one campaign.
