# Smart Treaties: next build

Locked 2026-11-05. Measurement run done 2026-11-10 (section 1, Results). Goal (Damien): bigger numbers and more
people enjoying the mod. Findings behind this: smart-trade-investigation.md.

## Order

Revised 2026-11-10 after the measurement run (Damien):

1. Measurement build (dev only): done for AI deals; v0.03 logs Damien's Spain
   1836 campaign for player-sized deals.
2. ~~"Treaty turned negative" alert~~: dropped, the outliner already shows
   each treaty's net.
3. Trade recommender: the top 5 goods transfers to make, in the Trade tab.
4. Opportunity alert: a rare toast from the recommender's own result.

The predictor stays as it is for now. Any change to it later must keep the
goods cards' frame rate.

## Open (2026-12-10): happiness on cards, import partners, flicker

Damien's three ideas. Priority (his): the first. **All three built
2026-12-10. First run the same day: loads clean, recipe below not played
yet, no version bump.**

Run of 2026-12-10 (Khalsa Raj, November 1906 to October 1911):
- Seen: no error naming the mod. The thumbs draw on goods coming from Carnatic
  (dye +6, luxury clothes +5, tea +2), their signs match its market. The
  monthly import scan (rubber) ran once a month, 3 countries each time.
- Not seen: any figure against the game's own acceptance, a click on a card or
  the thumbs-up, the list of goods we send, a good's own panel open while time
  runs, a "Get" row, frame rate.
- To look at: ammunition read thumbs-down with Carnatic's balance at 0.
- Damien: frame rate the same (capped at 30), the menu a little slower to open.

Review after it (same day):
- A suspected bug that was not one: the engine documents `market_goods_delta`
  (what the AI scores) as production + imports - consumption - exports, which
  is not the orders our GUI uses. The second run measured it: the trigger IS
  sell orders minus buy orders (engine-notes.md). The buttons were right, the
  export ones included. The import ones now read the trigger itself, same
  number.
- Each card computed its figure three times, now once: about 37,400 script
  steps for a list of 50 goods, down to 12,500 (interpreter count, not time).
- The game now checks itself: `ST_HAPPY|CARD_OK` or `_OFF` on picking a card
  the partner sends, `BTN_OK` or `_OFF` on the thumbs-up (both directions),
  `ROW` on a "Get" pick. **Temporary: take out `happy_log`, its call sites and
  the `st_happy_*_sgui` before any release.**

Second run, the evening (November 1911 to November 1917, archived in
`logs/st_happy_2026-12-10`):
- No error naming the mod. The grain panel opened once: one scan, 3 countries
  (288 from Hungary, 213 from Russia, 58 from Kokand), then one refresh a
  month and no other, so the rescans behind the flicker are gone.
- War goal screen: no thumbs on the cards, as meant, but the thumbs-up button
  showed. Hidden there since (nobody to please).
- Not used: any card with a thumbs-up, the thumbs-up button, a "Get" row. So
  no `ST_HAPPY` line, and the figures are still unconfirmed.
- Ammunition's thumbs-down at a balance of 0 is unexplained.

What changed against the plan below (his calls the same day):

- The thumb and number replace vanilla's on BOTH lists, goods we send too:
  the same meaning on each, the most acceptance the good can buy. Goods we
  send keep their money figure and still start at Best, which can read less
  than the thumb's number; the thumbs-up button gets it.
- The import thumbs-up button is now the export one's search
  (`accept_search(sends=False)`), not a jump to the top of the partner's
  range. The cards cannot use that search (it reads the acceptance of the one
  good in the draft), so they use the formula, and the button checks it.
- Vanilla's score is copied from its file at generation time, not rewritten
  (`tools/st_happy.py`). `tools/check_st_happy.py` interprets the result
  against vanilla's own text: 6,000 random markets, 785 with a thumbs-up, card
  points 0 wrong, quantity within one unit, button 0 wrong of 240. It caught
  +10 reading +9 from decimal rounding, fixed before any run.
- Import rows take the quantity of the import Max button (our shortage + 10,
  within what the partner fully values), not the smallest happy quantity:
  that list is about getting the good.
- GUI file 6.26 to 6.55 MB (the import button's search).

**Confirmation run (one launch, dev copies).** Any save with a few partners.
1. Game at speed 5, open the panel of a good you are short of (steel, tools)
   and leave it open 20 seconds. Pass: up to 3 "Get ... from ..." rows or the
   "You are short" line, and the text never blinks. Log: one `ONE_OPEN`, no
   `ONE_SWITCH`, `ONE_MONTH` once a month. Screenshot.
2. Pause, click a "Get" row's treaty button, add a Goods Transfer from them.
   Pass: the good picks itself at the row's quantity.
3. In that same list, screenshot, then click another card with a thumbs-up.
   Hover the thumb on the picked card. Pass: the number equals the one the
   card showed. Click the thumbs-up button: number unchanged, quantity within
   one unit.
4. The list of goods you send: screenshot. Pick one, click its thumbs-up
   button. Pass: the picked card's hover reads the number the card showed.
Then Claude reads error.log for st_happy, st_imp, st_hm, st_ho, st_hc.
If every card still shows vanilla's bare thumb, the creation step never set
the figure; if cards show a grey face everywhere, the script value reads 0.

### A. What makes the partner happiest, on each goods card they would send

Cards for goods the player receives show no figure today (the chain stops
after 5 steps). Proposal: top right, in place of vanilla's thumb, "thumb +12":
the most acceptance that good can buy. Hover: the quantity. Click: picks the
good at that quantity. Points and not units on the card, because 300 tools
and 40 art cannot be compared and +12 and +5 can.

- **Exact, not a search.** `13_goods_transfer.txt`, source_country branch:
  with E = `ai_treaty_export_value:partner` / 6, cap = 0.3 x surplus + 10,
  P = max(production, 10): score(q) = min(min(q, cap) x E / P, min(E, 10)),
  x (1 + cheaper / 2) when the good is over 10% cheap there, x 1.25 for a
  matching AI strategy, minus a penalty past the cap. Smallest quantity with
  the full score: max(10, min(cap, P x min(1, 10 / E))). Checked against brute
  force on 5,000 random shapes: 0 misses (the formula as read from the file,
  not the game itself).
- **Never a crazy quantity:** at most 30% of their surplus + 10, less when
  fewer units already buy the full score. Cap it by the slider's maximum
  (`market_import_cap`, `market_export_cap`) too.
- **Ceilings:** one good gives at most +17.2 (10 x 1.375 x 1.25); all goods
  transfers in one treaty at most +25 (`combined_acceptance_cap_max`). The
  tooltip should say the second.
- **Why vanilla's thumb is replaced:** it is scored at a quantity the engine
  picks, so it can be red on a good that is green at the right quantity. Two
  thumbs that disagree on one card would be worse than none.
- **Correction to run 12's note:** the AI's export/import wish is not
  engine-only. Script reads it (`reference/script_docs/event_targets.log`,
  `ai_treaty_export_value`, `ai_treaty_import_value`, input market_goods). The
  GUI cannot; a script value called with scopes can (the `st_draft_q0` form).
  Later, the same closed form could replace the send side's thumbs-up search
  (638 statements, twice), 1.37 of the GUI file's 6.26 MB (22%).
- **Build:** script values `st_happy_q` and `st_happy_pts` (root = partner,
  `scope:st_pg` = good, generated `mg:<good>` branches, since no link takes a
  good as a scope); a receive branch in `lazy_widgets` storing both as text;
  the card chip; the receive pick and the receive thumbs-up set `st_happy_q`;
  loc in 11 languages; a static check that the copied constants (0.3, 10, / 6,
  0.1, 1.25 lists, 0.25 and the food multipliers) still match vanilla's file.
- **Cost:** work only when the list opens, 2 script-value reads a card (not
  measured). Reference: a paying send card runs 2,161 to 2,436 steps, and one
  for a good already sent up to 56 script-value reads. Per frame: reading a
  stored text, measured 2026-10-16 at 74 fps against 78 with no figure, and
  vanilla's 3 acceptance calls per card per frame go away on these cards.

Accepted when: picking a card gives the draft row exactly the acceptance the
card showed (dev build prints both; 3 goods, one of them a food); one unit
less reads lower or equal, 20% more never reads higher; send cards are
unchanged; fps with the receive list open is at least today's.

### B. Best countries to get a good from

In the good's own panel, when our market has under 10 to spare. The section is
empty there today: the archived logs hold 24 viewings of a good's panel (Damien's sessions, some of
them test runs), 17 with no surplus at home. Rows, made-up figures: "Get 120 Steel
from Prussia (+4): +9". Same 3 rows, same header, one list or the other, never both.

- **Which partners:** the mirror of `st_rec_pair_ok`, market surplus of 10 or
  more, base acceptance + article score at least 0. Quantity: `st_happy_q`
  capped by our shortage + 10. Rank by quantity, then acceptance.
- **Demand is thin:** two Steam threads, two posters asking (Candidates, item
  2); most replies say trade centers import on their own. The case rests on
  military goods, early industry, and the empty section.
- **Depends on A** for the quantity and the score. No profit search, so it is
  cheaper than the send list's scan.
- **The treaty button** must open the draft on a transfer the partner sends;
  `REC_PICK_COND` tests `C_MINE` and needs a receive twin.
- **Cost:** one scan per opening or switch; nothing per frame beyond the 3
  rows that exist.

Accepted when: a good we are short of lists up to 3 countries; for the top
one, the draft at that quantity reads the same article score; a good we have
spare still lists who to send to.

### C. Flicker in a good's panel: cause found

`ONE_KEY` = good + today's date. Each new day the key no longer matches: the
rows or "No partner would pay" hide, "Looking for partners..." shows, its
`_show` rescans, the line comes back. The log archives show it: steel, 39
scans in 6 s (13 July to 20 August 1856), all with nothing to suggest; 75 in
21 s in 1860. Of 331 archived panel scans, 24 were a new viewing; the other
307 were mostly this. Each one also recomputes every market owner's base
acceptance (`st_rec_acc_fresh` lasts 1 day).

Fix: key on the good alone. Rescan on opening, on switching good, on the
refresh button, and in place on the monthly pulse (the last good viewed,
`st_rec_xk`). Static check: `ONE_KEY` holds no `GetCurrentDate`.

Accepted when: steel's panel open at speed 5 for 30 days logs one `ONE_OPEN`,
no `ONE_SWITCH`, at most one monthly scan, and the text never changes to
"Looking for partners...".

## Open (2026-12-02): E&F's "Global" tab disappears with Smart Treaties

Report: 我的奶糖, Smart Treaties' Discussions page, 28 Nov 2026 (the only
thread there, no replies; translated): with E&F, "E&F's global tab does not
appear. The global tab is for buying other countries' bonds, money or goods;
without it E&F is half broken." Posted against 0.14 or 0.15.

E&F = "Economic and Financial Mod (E&F) - V4", EBTX_, Workshop 3143591632:
32,009 current subscribers, 112,512 unique visitors, 1,020 ratings, updated
27 Nov 2026, 2.014 GB, requires Expanded Topbar Framework (3508296963) and
Community Mod Framework (3385002128, 161,823 subscribers; its description
lists no market-panel hook). Page stats read 2026-12-02. Smart Treaties then:
5,587. The overlap between the two is unknown; one report in about five
weeks. A large ecosystem around E&F: dozens of compatches, Russian, Chinese
and Korean versions.

### What E&F does (read 2026-12-02, its Workshop copy updated 27 Nov 2026)

Line numbers below are in that copy
(`steamapps/workshop/content/529340/3143591632/`), and in vanilla 1.15.3 for
`vanilla`.

- E&F replaces vanilla's whole `gui/market_panel.gui` by filename (its own
  `gui/market_panel.gui`, 3,008 lines). It does not go through Community Mod
  Framework or Expanded Topbar Framework: neither has `market_panel` in any
  .gui file.
- Its `market_panel` type (`market_panel.gui:14`) is vanilla 1.15's with three
  additions. Found by diffing the two types with comments and whitespace
  stripped: 881 vs 882 lines, 72 diff lines, nothing else changed.
  1. Two states, `update_cache` and `build_list` (:49-56), calling the scripted
     GUI `market_gui_market_financial_product_list`. No other E&F .gui file
     names either state or reads the list they fill: they look unused.
  2. The tab button: `fifth_button`, loc key `global`, tab id `msa`
     (:206-219).
  3. The tab's content: `market_global_panel_content`, gated on `msa`
     (:1130-1133). The type is in `00_ef_deported_gui_1.gui:37` (a
     228,464-line file) and reads the panel's `Market` datacontext.
- To make room it deletes vanilla's Straits tab (button and
  `market_panel_straits_content`) and moves Food Security and States up a
  slot. The tab bar has five slots (`tab_buttons`, vanilla
  `gui/shared/tab_bars.gui:47`, blocks up to `fifth_button`, no sixth) and
  vanilla 1.15 uses all five. So E&F on its own hides vanilla's Straits tab.
- The same file carries E&F's versions of vanilla's other types there:
  `goods_filters` (10 extra onclicks), `goods_entry_button` (hides 103 E&F
  financial goods from the list), `market_panel_details_content` (19 extra
  lines). Those keep working with Smart Treaties loaded, since we redefine
  only `market_panel`.
- Cause confirmed from the files (not run in game): `00_smart_trade_market.gui`
  sorts before `market_panel.gui`, so our `market_panel` is read first and
  kept. E&F's tab button and content are never drawn; the player sees
  vanilla's five tabs, Straits included, plus our suggestions.
- No other overlap. None of the other vanilla types Smart Treaties redefines
  (`goods_panel`, `goods_transfer_article`, `total_influence_cost`,
  `article_draft_influence_cost`, `outliner_treaties`,
  `outliner_compact_treaty_item`, `article_input_goods_list`,
  `selected_goods_and_amount`) is defined by E&F or its two frameworks.

### Verdict on the options

The rule underneath: a GUI type has one owner. When two mods both edit
`market_panel`, both edits survive only if the winner carries the loser's.
No file name or load order gives both. There is no generic fix.

**(b) Redefine a smaller type: not possible.** Vanilla's `market_panel`
(vanilla `market_panel.gui:14-1072`) holds the whole Trade tab inline: the
trade capacity box (:229-335), filters (:336-560), charts (:561-748), then the
goods list header. Only the other tabs have their content in types of their
own (`market_panel_details_content` :945, Food Security, States, Straits
:1012-1040). Inside the Trade section every named widget is a shared type
used across the game (`section_header_button`, `compact_chart`, `search_bar`,
`building_browser_filter_line`), except `goods_filters` (:401), which sits in
the collapsible Filters block shown on both the Market and Trade tabs, and
which E&F redefines too. The Trade tab button's onclick and both Trade
Partners hooks also sit in `market_panel` itself. So none of our five
insertions has a smaller vanilla type to hang on. The only generic variant
left is to leave the market panel entirely and show the suggestions
somewhere else: a product change for all 5,587 subscribers (it would also
retire the Trade Partners hooks). Not worth it for one report.

**(a) Carry E&F's tab in our panel: feasible, not recommended.** On top of
the Trade Partners pattern (a fallback `market_global_panel_content` in a
`zz_` file covers the content), it needs two things vanilla does not give:
- A tab slot. All five are taken: drop Straits when E&F is loaded, as E&F
  does, or add a sixth button outside the tab bar.
- An E&F-present switch for the button. Nothing E&F defines can be tested
  from the GUI without errors when E&F is absent. The closest is stand-ins
  for its scripted GUIs `ef_msa_own_market` / `ef_msa_foreign_market`
  (`common/scripted_guis/zz_ef_mp_market.txt:2,9`), which depends on a
  precedence rule for duplicate scripted GUIs that nobody has measured (Trade
  Partners' Run A measured macros).

It would tie the main mod to four E&F names (`msa`, the content type, two
scripted GUIs) and to E&F's Straits choice, ship to every player, and need an
exploration run for the switch plus a both-ways confirmation run. Against
Damien's stance and the evidence both.

**(c) A separate compatibility patch (new option).** A small mod requiring
both, loaded after Smart Treaties, whose `gui/00_smart_trade_market.gui`
replaces ours by filename (same-path files: the later mod in the playset
wins; not yet tested in this repo). It holds our generated panel with E&F's
three additions applied E&F's way (Straits out, global in). No presence
switch and no stand-in, since only players with both mods subscribe, and
nothing changes for anyone else. `gen_st_recommender.py` would write it as a
second output. This is how the E&F ecosystem already handles conflicts
(dozens of compatches). Cost: a second Workshop item to keep in step with
every Smart Treaties and E&F update, which players have to find and order.

### Recommendation

No code now. One report in about five weeks, overlap between the two
audiences unknown, does not pay for (a) or (c). Next step: Damien replies on
the thread (the reporter wrote in Chinese), along these lines: "Both mods
replace the market panel and the game keeps only one copy. Smart Treaties'
copy wins, so E&F's global tab disappears, and load order cannot change
that. To use the global tab, disable Smart Treaties for now. If more E&F
players ask, I will publish a small compatibility patch." Build (c) when a
second, independent E&F report arrives (threshold is my assumption).

Accepted when, for (c) if built:
- Smart Treaties, the patch and E&F loaded: the market panel's tab bar shows
  Market, Trade, Food Security, States and E&F's `global` tab. Clicking it on
  a foreign market shows E&F's comparison of countries; on our own market,
  E&F's `select_a_foreign_market` text. The Trade tab still shows Smart
  Treaties' suggestions.
- Without the patch, Smart Treaties' own generated files are byte-identical
  to today's (`gen_st_recommender.py --check` passes unchanged).
- Static: generation asserts that E&F's `market_panel` differs from vanilla's
  by exactly the additions above plus the Straits removal, so an E&F update
  that changes its panel fails generation instead of shipping a stale tab.

## Open (2026-12-02): a second deal on a good already sent

xh (Workshop, 27-28 Nov): a new transfer of a good we already send a partner
lowers the partner's price and raises ours, so the existing transfer earns
less. The figure ignored that; with Qing, two deals often earned less than
one. Since 0.14 the suggestions offer exactly these deals.

The fix, with Q0 = what we already send that partner (summed over treaties)
and spread(t) = partner price - our price after t more units:

    joint gain(t) = (t + Q0) x spread(t) - t x shipping - Q0 x spread(0)

the extra weekly profit both deals make together. It equals the best TOTAL
searched on the market without the existing deal, minus what that deal earns
alone (xh's "merge and recompute"), and is the old gain when Q0 = 0. The
marginal becomes spread - shipping - (t + Q0) x slopes. Cap, kinks and the
climb's limit stay in t (they read today's orders, which hold Q0 already).
Left out: our other partners' transfers of the good (xh: negligible for a
large home market; it would cost work at every step).

Measured 2026-12-02 (scratchpad cross_partner.py, the mod's price model,
before shipping). A deal to B raises our price, so deals of the same good to
other partners earn Q_other x (our price after t - today's) less; only our
side moves, unlike the same-partner case. Spain, every month in the observer
archives (1841-1867) where it sent one good to 2+ partners, each deal taken in
turn as the new one with its own effect on the orders undone: 776
deal-months, 12 pairs. Where the deal showed a profit (570), the missed cost
was a median 22% of the shown figure (p90 158%), and 78 would lose money.
By pair, at its median month: 1-4% for coffee and tobacco to Hungary (our
sell orders 973-2,607), 11-21% for meat to France, silk and the other tobacco
pairs, 63% for meat to Prussia (40 units beside 84 to France) and hardwood to
Qing (sell orders 139); hardwood to France and silk to France (1846-55, sell
orders 77) already showed a loss. Signings only: 3 of 34 Spain deals had the good
already going elsewhere (silk 18%, coffee 4%, hardwood already negative).
xh's "negligible for a large home market" holds; small home markets and a
small deal beside a large one do not. Caveat: the price rule overstates the
spread's fall (median real change 0.78-0.93 of predicted, see "Observed
stacked deals"), so these figures lean high. Random shapes (selftest
distribution, our price off the rule's floor and ceiling): median 82%, too
extreme to quote as typical. A fix: the Q0 walk without the partner filter
gives Q_other, and the cost is our side only.

Built 2026-12-02 (Damien: "build it"), as QX. Joint gain now
(t + Q0) x spread(t) - t x shipping - Q0 x spread(0) - QX x (ph(t) - ph today);
marginal adds -QX x our slope. Every gate that opened on Q0 > 0 opens on
Q0 + QX > 0 (stacked() in the mirror). Scan: st_rec_in_qall once per good,
QX = that minus Q0. GUI: st_draft_qx walks the player's treaties (scope:st_pp
= GetPlayer), not the partner's; 0 when the partner is the player. The
goods cards gate on st_draft_qsent (Q0 + QX, one walk, replacing the Q0
read). Tooltip lines ST_D_CROSS (+_R) and ST_C_CROSS, 11 languages.
ST_REC|STACK lines gain |qx= and fire when Q0 + QX > 0.

Accepted when:
1. Mirror (--selftest): joint gain = own gain - both losses, 0 of 5000
   differ; port() 0 shapes more than 2% short with QX only, Q0 only, both.
2. check_price_model: script and GUI gain, marginal, card shortcuts and the
   draft net under the quantity equal the mirror with QX (section 1c is new:
   nothing checked the draft net before; without the QX term it misses by
   0.37 of the price, so the check can fail); suggestions, Best, card and
   renegotiation within their usual bars on stacked shapes, a third each Q0
   only, QX only, both. QX = 0 leaves every figure unchanged.
3. In game (confirmation run, human look): the Spain 1904 save, which sends
   Germany meat (533), clothes (1,549) and luxury furniture (125). Draft a
   Goods Transfer of meat to another country. Pass: the tooltip has "Already
   sent to other countries: 533 a week" (or whatever the treaty sends then)
   and the meat card's tooltip the matching ST_C_CROSS line; the next scan's
   `ST_REC|STACK|meat|<that country>|q0=0|qx=533` agrees; a draft where the
   player RECEIVES meat shows no such line; no st_draft_qx / st_draft_qsent
   error in error.log (scope:st_pp in a value is new: st_rec_in_vmax_p is
   the precedent).

Confirmation run, 2026-12-03 12:22-12:28 (Spain 1904 save). The save sends
no meat by then: the Convention of Toledo (Germany, signed 10 September 1904)
sends clothes 1,546, luxury furniture 124 and paper 606. Paper to France at
117 (17 September): the net's tooltip reads "Already sent to other
countries: 606 a week. This deal changes what those transfers earn by -118",
sale minus purchase +266, net +147 (266 - 118 = 148, display rounding). Meat
to France (sent nowhere): no such line. After the Llanes Agreement (France,
paper 117, signed 19 September) the scan reads paper|German Empire|q0=606|
qx=117 and every other partner qx=723 (606 + 117); clothes qx=1546 and
luxury furniture qx=124 for every partner but Germany. error.1.log
(12:22:28-12:27:49, covering every draft): nothing from st_draft_qx,
st_draft_qsent or scope:st_pp; one startup notice, "st_rec_k used but never
set" (the cleanup of a retired variable). Not seen: the card's ST_C_CROSS
line (no shot of a card hover) and a receive draft's net tooltip (the coal
shot hovers the vanilla article tooltip). Both hold by construction: the
card reads the same value, and a received good's GetSecondOrTarget is the
player, so st_draft_qx is 0.

Measured: the full check passes 30 of 31. The one failure is the card on a
shape where Q0 is the partner's whole supply (162.6 a week possible, card
145): HEAD shows the same 145, and QX = 0 gives the same, so it is the card's
8-point grid in a tiny market (check_price_model section 4's comment: 2 of
764 such shapes), reached now because
stacked_shape draws more random numbers. Best lands on the peak. Left failing
rather than loosened. Cost: a card for a good sent nowhere 2,402 -> 2,405
steps; the stacked card path 1,654-4,470 -> 2,273-5,872 steps and up to 38 ->
56 script-value reads, and it now runs for every good sent to anyone, not
only to this partner. GUI file 5.11 -> 6.26 MB.

Measured with the price model on a 36-shape grid (Spain coffee orders, partner
and Q0 assumed): the old figure is 1.03-1.89x the real one with 22 already
sent, 1.18-11.94x with 100, and 10 of 36 suggested deals lose money overall.

Accepted when:
1. Suggestions (Trade tab top 5, a good's top 3): for a pair with Q0 > 0 the
   row's quantity is the top-up and its figure the joint gain; a pair whose
   existing deal is already at or past the best total shows no row. With
   Q0 = 0 every row is unchanged. Verdict line: `ST_REC|STACK|<good>|<partner>|q0=|q=|gain=`
   in debug.log for every stacked pair searched, read with scan_logs.
2. `gen_st_recommender.py --selftest`: the search on the joint gain is within
   2% of brute force on random shapes with Q0 > 0, and the joint gain equals
   "new deal's gain minus the existing deal's loss" to 1e-6.
3. Goods cards, Best button, the goods pick default, the draft's net and its
   tooltip: the joint gain, Q0 read through `st_draft_q0` (the probe's
   candidate A). With Q0 = 0 every figure equals the old one. A card for a
   good not already sent pays one Q0 read (2,383 -> 2,402 steps, st_card_cost);
   one already sent runs its own chain (tag k). check_price_model: Best 0 of
   690 stacked shapes more than 2% short, never above the best within the
   limit; card figure 690 of 690 stored, worst 2.63% short.
   In game (confirmation run, human look): Spain 1894, a new treaty with
   Hungary, Goods Transfer, tobacco (153 already sent). Pass: the tobacco
   card reads about +90 (the scan's STACK line: 50.67 for +90.20), not +567;
   picking it lands near 51; the net under the quantity reads about +90; its
   tooltip has the line "Already sent to Hungary: 153 a week". The
   `ST_REC|STACK` lines name the partner. Then renegotiate the existing
   Hungary treaty (the one holding the 153): its tobacco article shows the
   figure it showed before Q0 existed, the stack tooltip line is absent, and
   Best does not cut the 153 to about 51.

Confirmation run, 2026-12-02 evening (Spain 1894; shipped as 0.17): the
tobacco card +88 (scan +90.20, 2.4% low: whole units and the card's grid);
picking it landed on 50; net +90.2; the tooltip reads "Already sent to
Hungary: 153 a week. This deal changes what that transfer earns by -351"
(976 - 535 - 351 = 90); `ST_REC|STACK|tobacco|Hungary|q0=153.00|q=50.67|gain=90.20`.
Renegotiating that treaty: no stack line, the old figure (+669 at 153), and
Best went to 72, not 51. All pass.

**Confirmed in game 2026-12-02, 22:12 (Spain 1894, December Convention
renegotiated; 06958eb):** the tooltip reads "This treaty sends 153 a week
today", sale minus purchase +3.33K at 42.06 vs 20.23, shipping -1.63K, net
+1.70K (the outliner's own figure for the signed treaty: +1.70K). At 203:
+3.96K at 39.93 vs 20.40, -2.17K, net +1.79K. Best back to 153 (that build's
keep-today step, dropped afterwards, see below). The AI's
breakdown at 203: +5 from quantity, -43 from too high, -38 in all, exactly
the stand-in. New treaty unchanged (card +88, pick 50, net +90.2). error.log:
nothing from the mod in play (startup notice "st_pt used but never set";
1,021 key-reference and 47 vanilla script errors at the load of a save made
with the Workshop copies, "missing mods"; animation bursts at each goods-list
opening, 67 each).

**Built 2026-12-02 (after the 0.17 run): a renegotiation draft's rows.** The Market takes a base (QA, `qa_expr`: what the amended
treaty sends of the good, `st_draft_qa` with the treaty passed as a scope
from `TreatyDraft.GetAmendedTreaty.MakeScope`). The row's quantity moves
prices by (quantity - QA) from today's orders; K stays on today's real
prices, the AI's cap on today's orders (vanilla scores acceptance from them:
the run's +1 at 72 with cap 58 fits -0.3 a unit past it). Other treaties'
transfers stay q0. Renegotiation-only twins: the margin, stack and net lines
(`_R` loc keys), both row nets, Best and Accept; the normal ones get
`Not(IsRenegotiation)`. Cards and
the pick are NOT renegotiation-aware on purpose: a good picked there is a new
article beside the amended one, so it stacks on everything already sent
(q0 = all treaties; 0.17 read 0 there). Known limitation: vanilla refuses
to ratify a second article of the same good from the same sender in one
treaty (13_goods_transfer.txt, DUPLICATE_ARTICLE_SAME_INPUTS), so a card for
a good the amended treaty already sends describes an article that cannot
ratify; deleting the row and picking the good again lands on the stacked
top-up, and the row's Best then corrects it.

Evidence from the 0.17 run's screenshots for the acceptance stand-in (+5 at
the cap, -0.3 a unit past it, scored on today's orders): the renegotiated
tobacco article read +1 at 72 and -23 at 153, both exactly as predicted
(cap 58), and -38 at 203 in the confirmation run.

**Best always lands on a quantity the AI accepts (Damien, 2026-12-02).** In a
renegotiation that can mean below what the treaty sends today (tobacco: to
74, earning 1,141 against today's 1,698, check_price_model): the lower figure says
not to renegotiate that deal. A "keep today's quantity if it earns more"
step shipped in 06958eb (Best back to 153 in the run) and was dropped the
same evening; the generated GUI differs from the tested build by that one
line, inside the renegotiation-only Best button. check_price_model: no
renegotiation Best ending where the stand-in refuses; tobacco lands at 70 to
75 with acceptance above 0.

Confirmed in game 2026-12-02, 22:42 (bc6efdf): renegotiated tobacco, Best to
72 at +1, net +1.12K (the game refused 73: the stand-in's rounding put the
limit at 74); 72 typed: +1.89K at 46.24 vs 19.96, shipping -770, net +1.12K
(predicted 1,889 / -770 / 1,119); thumbs-up 58 at +5, net +954 (predicted
952). Tea, which the treaty does not send: card +106, pick 20, net +107 at
52.92 vs 36.82, no "This treaty sends" line, identical in a new treaty with
Hungary (sugar +95, tobacco +88 too). error.log: nothing from the mod in play
(load noise of a save made with the Workshop copies; 24 vanilla errors from
00_ai_triggers.txt:165, law against law_type, once time ran).

Static guard: check_references.check_st_amended_read_only_in_renegotiation
(every amended-treaty read under a renegotiation-only ancestor, or in a
renegotiation-only button's onclick; it fails on the layout of 7dd8fc7).
Per frame in a renegotiation: a row's net is 210 calls with 9 amended-treaty
reads and 1 already-sent read (a normal row: 165 and 1).

Found on the way, fixed in the same change: Best's climb past the cap
(past_cap) stepped on a positive slope alone and could climb past a sharp
peak, 2 of 734 plain shapes more than 90% short with the AI accepting past
the cap; it now also needs the step to earn more, and ends with "one more
unit if it pays" (then back if the AI refuses). check_price_model section 5
stands in the AI's acceptance as +5 at the cap, -0.3 a unit past it, and
holds Best to 5% (Damien's bar, 2026-12-02) of the best it can reach.

Accepted when (confirmation run, Spain 1894, renegotiate the Hungary treaty
holding 153 tobacco):
(expected figures computed from the generated expressions on the market
rebuilt from the run's tooltip, inputs rounded to 3 figures, so within ~1%)
1. The tobacco row's net reads about +1.70K, not +669. Its tooltip's first
   line reads "This treaty sends 153 a week today." (if that line is
   missing, the amended treaty is not being read: stop there); then
   sale minus purchase about +3.34K at 42.00 vs 20.20, shipping about
   -1.64K, net about +1.70K.
2. Type 203: net about +1.79K (39.87 vs 20.37). Type 72: about +1.12K
   (46.17 vs 19.93).
3. Best returns to 153 (the AI scores 72 at +1 and 153 at -23; nothing it
   accepts earns more than the 153). Superseded: Best now goes to about 74,
   the most the AI accepts.
4. A new treaty with Hungary: the tobacco card still reads about +88,
   picking it lands near 50, its tooltip says 153 already sent (unchanged
   from 0.17).
5. error.log after the whole run: only "Animation triggered has no valid
   state properties" lines, in bursts at goods-list openings (tonight's
   baseline: 48 at one opening), and nothing else. Any other line, above
   all one naming GetAmendedTreaty, st_draft_qa or a treaty scope, fails.

**Found in that run (the fix is built, see above): renegotiation priced the
existing transfer as new.** Older than Q0, so 0.17 did not cause it. The draft starts from today's
orders, which already hold the 153, and adds the article's quantity on top.
Rebuilt from the run's tooltip (the model reproduces its 39.93/20.40 to
0.2%): the 153 earn about 1,698 a week now, the draft says +669; Best's 72
would really earn 1,119 (-579 a week against now); the real best is a total
of about 203 (+90, the same answer as the stacked top-up of 50). Fix: in a
renegotiation, a good the amended treaty already sends moves prices by
(quantity - what that treaty sends), not by the quantity. Needs that
treaty's own amount (TreatyDraft.GetAmendedTreaty, untested as a scope).
Smaller, also older: Best's tooltip figure is the best within the AI's
acceptance cap (491 at 58 here), while Best itself climbs past the cap while
acceptance stays positive (72), so the two can differ.

Code review (independent agent, 2026-12-02), all fixed the same day:
- A renegotiation draft counted the amended treaty's own transfer twice
  (once as Q0, once as the draft's quantity), so Best would cut 153 to about
  51. Q0 now reads 0 when `TreatyDraft.IsRenegotiation` (q0_expr), the old
  figure. That function is in the engine's list but no vanilla file calls it:
  the renegotiation step above confirms it.
- "Loses at 10 units" no longer meant "loses everywhere" with Q0: the joint
  gain can dip below zero while our price reaches its ceiling, then rise. 2
  of 20,000 realistic stacked shapes (orders holding Q0), missing 12,422 and
  22,812 a week. The scan (`st_rec_gate`), the stacked card and port() now
  also try the limit, the cap and each kink within the limit; both shapes are
  pinned in check_price_model section 4. The draft's "no quantity pays" hint
  keeps the 10-unit test and stays hidden with Q0 (the full test is 933 calls
  a frame).
- Best and the pick ran their Q0-only steps for every good (Q0 is an
  expression even when it reads 0): 1 of 1,057 goods not sent landed 5.25%
  short of the scan's quantity. Gated on Q0 > 0. check_price_model now runs
  Best and the pick as generated (G.DB, G.CP); it had rebuilt them with no Q0.
- Left: the live fallback card chain (no creation hook ran) has no Q0; GUI
  kinks below 10 now floor at 10 as the script does.

Observed stacked deals (observer logs, all archives, 2026-12-02;
scratchpad stack_eval2.py). 7 overlapping pairs: Spain to the German Empire
tobacco (300 sent, 224 added, Dec 1869) is the only genuine player-size one;
Spain's coffee "stack" was a renewal (the 1863 deal of 22 ended the day the
1866 one of 22 began); 5 are AI deals of 10 units. Tobacco: the joint gain
predicted -531 a week, the two deals together earned +334 to +1,413 more than
deal 1 alone (1 to 12 months, before shipping); the old figure said +1,122.
The 300 already sent did lose 540 to 1,158 a week, so the effect is real, but
the price rule overstated the spread's fall here (real change 0.33 to 0.70 of
predicted), and the joint gain multiplies that error by (Q0 + t) / t. The old
figure equals assuming a real change of t / (Q0 + t) of predicted, 0.43 here:
right by coincidence. Across the non-stacked deals (378 deal-horizons, 1 to
12 months) the real spread change was a median 0.78 to 0.93 of predicted, and
the joint gain beats the old one whenever it exceeds (1 + w) / 2, w = t / (Q0 +
t): 42 of 67 player-size deal-horizons for tobacco's shape, 44 of 67 for xh's
(153 + 51), 32 of 67 when the new deal is three times the old. Caveat: deal 1
was six weeks old and its spread still recovering (8.80 to 10.62 in a month),
so tobacco's baseline is too low and flatters the real figure. Open: damping
the price response by the measured median would cut the bias in every
prediction, stacked ones most; a separate change.

Cards: exploration probe `python tools/gen_smart_trade_gui.py --probe-q0`
(dev only; a normal build deletes it, and `--check` calls a probe build
stale). Four candidates in one run, each on its own line in the tooltip of a
"dev Q0" button under the draft's quantity: A, a script value through
GuiScope with real scopes and no .End; B, per-good variables on the partner
read with a computed name; C, a scripted GUI's IsValid with the goods passed
as a scope; D, the treaty list's own articles (GetQuantity). Recipe and
details: PROBE_Q0 in the generator. Pass for a candidate: its number equals
the q0 of the same pair's `ST_REC|STACK` line. Result (2026-12-02, Spain
1894, tobacco to Hungary, scan q0 = 153): A1 = 11, A = 153.0, B1 = 7,
B = 153.0, C = yes, Dn = 1, D = 153.0. All four pass; A is used (live, one
call, nothing stored). GUI file 2.83 MB -> 3.22 MB.

## Open (2026-11-19)

- **Solved: coffee to the North German Federation missing from the
  suggestions** (Damien's Spain run, 17 Nov 1861). Spain already sent it 22
  coffee a week (treaty of 26 Aug 1859), and `st_rec_pair_ok` refused any
  treaty moving the good either way. Vanilla only refuses one where the
  partner sends us the good, so the rule now matches vanilla. The probe
  (`PROBE_GOODS`, now empty) read Spain's coffee as 748 buy / 1041 sell orders,
  the same figures the screenshot's tooltip implied.
- **Hardwood to the federation suggested at ~334 a week, earning 58.5: cause
  found, fix on branch `st-price-ratio`** (rollback tag `st-before-price-ratio`).
  Not displacement (an earlier guess). The cards and suggestions rebuilt each
  price from orders with vanilla's rule; Spain's real hardwood price sits
  12.7% above that rule (38.34 vs 34.03), the draft tooltip used the real
  price. One model now: real price today x the rule's relative change. As a
  ratio it predicts 1.10 a unit on the signed deal (real 1.08); a fixed gap
  gave 1.67. Checked without the game by tools/check_price_model.py.
- **Open: why real prices sit off the rule.** Leading hypothesis, unconfirmed:
  monopolies. 00_defines.txt `MONOPOLY_PRICE_IMPACT = 0.2`, "the price of a
  good is increased by this multiplier based on how much of its supply is
  considered to be under a monopoly"; the GUI has
  `Goods.GetMarketMonopolyPriceImpact`. Fits: multiplicative, capped at +20%
  (seen: Spain hardwood 9-13%, Prussia artillery 16%, German Empire 14%),
  switches on and off abruptly, sender side only (monopolies sit on
  production). Confirm from the game's own price breakdown (hover the
  price), and with a good that has no monopoly matching the rule.
- **~0.3 s stall when opening the goods transfer list: cut on branch
  `claude/goofy-yalow-84dc26` (2026-11-20), not run in game yet** (Damien,
  0.14, 2026-11-19). The 40 goods cards each compute their figure once on
  creation (st_perf counted 40 per opening, none while the game runs), so the
  stall is a one-off per opening: FPS dipped to 71 on opening and came back to
  140 paused, 110 unpaused (baseline 110).

  What changed in a card's creation chain (tools/gen_smart_trade_gui.py,
  `lazy_widgets`):
  1. The decade test compares the gain at the decade's first two grid points,
     written as one difference so each side's K is built once (`rises`): 244
     steps against 441 for the marginal it replaced.
  2. A decade's figure first picks its half (one more such test, `half_up`)
     and runs 4 or 5 grid points instead of 9.
  3. Dropped from the figure, provably without changing it: the cap (it is
     the limit when within our ceiling; past it the gain is negative unless a
     real price sits 1.75 times further off the rule than ours), and the
     decade's first point above decade 0 (the decade test already shows the
     second beats it). The kinks use their closed form (one side's ratio is
     exactly +1 or -1 there). "Past the limit" for a literal quantity skips
     building the limit (`over_lim`, 31 steps against 51).
  4. Earlier exits: the player-sends test runs before the border tests (a list
     the player receives from costs 5 steps a card), and a card whose first
     unit already loses after shipping stops before the 10-unit test (exact:
     the margin per unit only falls).
  5. The route (land, near sea, far sea) is stored per partner and day
     (`ROUTE_KEY`): only the list's first card runs the two IsValid border
     tests (about 45 steps each, 2026-10-16 fit).

  Data-function steps per card, static count (`python tools/st_card_cost.py`,
  plumbing excluded, IsValid counted as 2), a card the player sends by sea:

  | Card | 0.14 | Now, list's first card | Now, other cards |
  |---|---|---|---|
  | best quantity 10-100 | 3,367 | 2,170-2,346 (-30%) | 2,139-2,315 (-31%) |
  | 100-1,000 | 3,808 | 2,414 (-37%) | 2,383 (-37%) |
  | 1,000-10,000 | 4,249 | 2,414 (-43%) | 2,383 (-44%) |
  | above 10,000 | 4,690 | 2,414 (-49%) | 2,383 (-49%) |
  | first unit loses | 170 | 80 | 49 |
  | 10 units lose | 170 | 219 | 188 |
  | player receives | 170 | 5 | 5 |

  Every card also made 2 IsValid calls in 0.14; now only the list's first
  does. The "10 units lose" card costs more steps (the first-unit test comes
  first) but, after the list's first card, 28% less once its two IsValid
  are counted at 45. Before the price model a paying card cost 2,811 at
  best quantity 10-100. The paying rows include the fix below, +38 steps.

  Figures: the speed-up alone left every card's whole-unit figure as in 0.14
  on 2,786 random paying shapes (compared directly against the 0.14
  generator), and `tools/check_price_model.py` at worst 2.03% (prices on the
  rule) and 2.00% (off) below brute force. With the fix below, 104 of those
  2,786 cards read lower (the ones 0.14 overstated) and the worst is 2.03%
  both ways. The GUI file shrank from 3.64 to 2.83 MB.

  The search now stops at 10,000 units (`CHAIN_DECADES` 3, was 5 to
  1,000,000; Damien, 2026-11-20). None of the 111 goods transfers in the
  observer logs (1836-1909, mostly AI deals) went past 157 units, and a card
  only pays for the decades it climbs through: cards below 1,000 cost the
  same, cards from 1,000 up save one decade test (244 steps), and the GUI
  file lost 0.63 MB. Cost: where the best
  quantity really is above 10,000, the card shows the best of what it
  tries up to 10,000 plus the limit and the kinks. On deliberately
  oversized markets (`st_card_cost.big_shape`, 443 such shapes) the median
  card loses nothing, 99 read more than 2% low, worst 94%.

  Measured and not done: 7 points per decade leaves the dearest path
  unchanged and the worst figure 2.60% low; 6 points fails the 3% bound
  (3.56%). Skipping goods with no partner shortage would hide goods that pay
  because our own price is lower; the first-unit test is the exact form of
  that idea. Trying the kinks and the limit only near the best grid point
  saved little (they are needed in most shapes) and was 12.65% low on shapes
  where the gain has two peaks. Only the cards on screen, or spreading the 40
  over several frames: not built, the total work stays the same and it needs
  engine behaviour nobody has confirmed (`PdxGuiWidget.GetIndexInDataModel`
  exists, for staggering by index, if the run shows the stall still matters).

  **First timing run, 2026-11-20: no reading.** Two instruments failed, the
  build itself worked (40 cards logged per opening, figures shown). The
  card's mode button never took a click, and the frame-time meter never
  wrote, not even the FPS bucket under 120 that a 0.3 s stall at 140 fps
  should fill. Most likely cause, not confirmed: a state with no animated
  property logs "Animation triggered has no valid state properties" (107
  per opening) and never reaches its `next`, so the looping sampler never
  ran.

  **Timing run dropped (Damien, 2026-11-20).** The first run already showed
  the new search working in game (figures on every card), and it does the
  same kinds of steps as 0.14, fewer of them, so it is faster without a
  measurement. What stays unknown is how much of the 0.3 s it removes: the
  list's own card building is part of the stall and is untouched. Run the
  build below only if the stall still bothers anyone. The in-game check
  that replaces it: open the list (Spain 1861, Goods Transfer to the North
  German Federation), pick a card with a figure, click Best. Pass: the net
  after Best is at or a little above the card's figure (the card may read
  up to about 2% below, never above). **Passed 2026-11-20** (screenshots
  20261120153842-153902): Coffee card +655, Best 71 a week at net +664,
  the card 9 (1.37%) below.

  **Shelved timing build (second try, never run), acceptance criteria
  first.** Pass: `python tools/st_perf_report.py` lists 6 openings of 40
  cards each, every one with "all" repeats ran; `new` takes fewer seconds
  than `old` in both rounds, by more than 2 s (the timestamps are whole
  seconds); `off` is the lowest. The steps predict `new` at roughly 0.5 to
  0.7 of `old` once `off` is subtracted. The screenshots of openings 1 and
  2 show the same figures, except any card 0.14 overstated (lower in `new`).
  Broken instrument, not a result: any "NOT" in the repeats column (the
  engine skipped re-triggered states), or every mode at 0-1 s (debug.log
  stamps a frame's lines with one time).

  Setup (Claude): bring this branch into the checkout the `smart_trade`
  junction points to, then `python tools/gen_smart_trade_gui.py --perf`. In
  that build the modes take turns by themselves, one per opening of the
  list: new, old (0.14's chain, built from git), off (no figure at all),
  then again. Each card runs its figure search 100 times, so an opening
  freezes the game for seconds (up to about 30 s for `old` if the whole
  0.3 s stall is the search), and logs ST_PERF begin and end lines that
  `tools/st_perf_report.py` turns into seconds per opening. A label at each
  card's top right reads the mode and a repeat counter ("new t2" when all
  100 ran). After the run, rerun the generator without --perf
  (validate_syntax flags a --perf build as stale on purpose).

  Recipe (Damien): Spain 1861 save, game paused.
  1. Treaty draft with the North German Federation, add a Goods Transfer
     that Spain sends. The game freezes, then the list appears; cards read
     "new t2" top right. F12.
  2. Close the goods list and open it again. Wait for it, F12. (old)
  3. Same again. (off: no freeze, no figures)
  4. Same again three more times (new, old, off).
  Six openings, one screenshot each. Count the seconds of each freeze
  roughly, as a fallback if the log has no timing. Then say done.
- **Fixed on the same branch, run in game 2026-11-20 on an ordinary card
  (Coffee, below Best by 1.37%; no shape 0.14 overstated was seen in game):
  the card figure could
  promise more than Best reaches** (found 2026-11-20 while checking the
  stall work; the same in 0.14). The card tried the kink where the partner
  leaves its price ceiling anywhere up to the AI's cap, even past our own
  price ceiling, where the Best button and the suggestions stop. 104 of
  2,786 random paying shapes showed more than 1% above the best gain within
  the limit; worst case +96,967 a week on the card against 394 (a tiny home
  market, sh 20, against a partner short by about 7,900). Now that kink is
  tested against the limit (`Market.kink_gains`, +38 steps a paying card;
  our own kink always sits 1.5 sh below our ceiling, so it keeps the
  cheaper cap test). Exactly those 104 cards change, all lower, each now
  within 2% below the best within the limit. check_price_model now fails
  any search showing more than the best within the limit (it read 6,714%
  above on the old code). The Best button and the suggestions may go one
  unit past it, by design ("one more unit if it pays", run 11): at very
  small quantities that unit can cross our ceiling, worth up to 6.7% in the
  random shapes. Left as is.
- **Done: the losing-transfer toast opens its treaty** (type = treaty, posted
  from the treaty), confirmed in game 2026-11-19 with the observer's one-time
  test toast, since removed (observer v0.05).

## 1. Measurement build

Replaces the Reddit idea and the manual Austria check. One deal proved little:
Linz drew -35.5 in the draft, +275 on 22 July, -23.9 by January, with sell
orders flat and buy orders falling, against a model that assumed the opposite.

A dev-only mod logs every goods transfer in the world, AI deals included:
- when a treaty enters into force (`on_treaty_entered_into_force`, root is the
  treaty): both markets' price, buy orders, sell orders, imports and exports
  (`market_goods_imports`, `market_goods_exports`), plus good, quantity and
  whether it has a lane
- on `on_monthly_pulse`, the same fields for each live goods transfer

Run as an observer for about 20 game years, using `tools/log_archiver.py`,
since debug.log rotates, and an `ST_OBS|` tag added to `tools/scan_logs.py`.
`tools/build_census_mod.py` is the worked example. Python then replays the
draft's price rule on each deal's signing data and compares it to the price at
1, 3, 6, 12 and 24 months.

Questions it answers: how long until the market reacts, whether the rule's size
is right, how far ×1.25 is off with 1.15's hubs (it ran 1.31× high on the one
French lane), and whether a transfer adds to trade or just replaces what trade
centers were already moving (cf section 3). Unknown until run: how many goods
transfers the AI signs.

Accepted when: the report covers at least 30 deals, each with a signing row and
at least 6 monthly rows. Fewer than 30 means the AI rarely signs them, and the
fallback is a player run with several deals.

Same run, tagged probe: does a treaty hold a variable? Law scopes do not, and
the docs do not say for treaties. If not, the alert uses
`add_to_variable_list` on the player's country with the treaty as target.

**Built 2026-11-10, not yet run.** Mod `smart_trade_observer/` (dev only,
junctioned into the game's mod folder like the others), report
`tools/treaty_obs_report.py` (`--selftest` passes on synthetic data). Lines:
`ST_OBS|SIGN|MON|END|...` per goods transfer article, read through script
values that copy the shipped mod's proven market reads. Two more answers
ride on it: `inscope=` says whether the sender's `every_scope_treaty` still
finds a treaty after its binding period (the alert iterates that way), and
the one-off `PROBE` line tests the lane's real merchant marine demand, which
would measure the ×1.25 route guess directly. Not measurable: the lane cost
through script values (no script link exists), so the route question rests
on that probe. Unknowns that could break it, all visible in the first game
year: `market_goods_imports`/`_exports` as values (vanilla never uses them
that way; a load error names the file), and the date and number formats
(the report parses the common ones).

Damien, 2026-11-10: in game a treaty stays listed after its binding period
and disappears only when a signatory cancels it. `inscope=` checks that the
script iterator agrees with the UI.

**First run, 2026-11-10 (v0.01, stopped after 21 game months):**
- A treaty cannot hold a variable ("This scope doesn't support variables.
  Scope: Treaty"). The alert keeps its state in a variable list on the
  player's country.
- Numbers print plain (123456.78). Prices, orders, imports and exports all
  resolved, so the market reads are sound.
- Sender, receiver and goods printed empty, with no error: names read
  through `save_scope_as` + `SCOPE.sC(...)` inside the effect came back
  blank. v0.02 reads them straight off the article
  (`THIS.GetTreatyArticle.GetSourceCountry...`), the chain that resolved in
  the probe, and logs the goods key and treaty start date.
- The lane's merchant marine demand resolved, so v0.02 logs it for every
  lane article and the report computes the real route factor against ×1.25.
- Pace: 0.94 minutes per game year at the start (computed from log
  timestamps). AI signing rate: 2 goods transfers in 21 months, about 1.1 a
  year, but with 2 events the 95% interval is 0.14 to 4.13 a year, so
  30 deals could take 7 to 217 game years. Run to the end of the game unless
  the report reaches 30 first; the plan's fallback (a player run with several
  deals) stands if the AI turns out to rarely sign them.

**Results, v0.02 observer game, 1836 to April 1869** (archive
`logs/treaty_obs_archive`; 1869 to 1892 lost when the Claude session
restarted and its archiver tab died; 1892 on is in `treaty_obs_rotated_1300`
and `treaty_obs_archive2`). All figures computed by `treaty_obs_report.py`
and two scratch scripts over 10,004 monthly rows.

| Claim | Evidence | Caveat |
|---|---|---|
| The AI signed 66 goods transfers, about 2 a year | SIGN rows with hist=0, May 1836 to Nov 1868 | 65 of 66 are 10 units, the minimum; receivers' median buy orders 19, so 10 units is about half their demand |
| The price rule reproduces each logged price | receiver side median error 0.011%, 99th pct 0.58% (n=10,078); sender median 0.009%, 99th pct 13% | a few sender rows are off by up to 24%; cause unknown |
| Goods start moving within a week of signing | sender exports up by 0.9 q at the first monthly snapshot: 55 of 55 snapshots taken 5 or more days after signing, 2 of 11 taken 1 to 4 days after | an earlier "median 19 days" read the receiver's imports, which trade-center cutbacks mask, at monthly resolution: wrong, withdrawn |
| The draft is pessimistic on both sides | orders move as the draft assumes (sender buy +1.00 per unit sent, receiver sell +1.00, medians). Mean miss, % of base: receiver price +13 to +23 above prediction, sender −6 to −18 below, horizons 1 to 24 months; split by order type (Shapley, means): the receiver's rising buy orders give +8 to +18 points of its miss, the sender's rising sell orders −3 to −11 of its miss; the rest is deals where q had not started flowing or orders moved for other reasons | medians showed the sender at 0 because most sender deals miss by nothing and a few by a lot; 19 of 66 predicted receiver prices sat on the price floor, 26 of 66 sender prices on the ceiling; tiny markets dominate |
| A predicted profit holds | 69 of 71 checks across the five horizons stayed profitable (17 distinct deals) | a predicted loss turned out profitable in 5 to 12 deals per horizon |
| Treaties stay in `every_scope_treaty` after binding ends | 5,232 of 5,235 rows with left=0 had inscope=1 | matches what Damien sees in the UI |
| ×1.25 overstates the usual sea lane | per lane: 24 of 40 at ×1.00, 11 between 1.01 and 1.25, 5 above 1.25, highest 1.63 | 40 lanes, all sea (a lane exists only when the markets do not touch; touching markets are predicted at zero shipping, `st_markets_adjacent_sgui`); AI routes, likely shorter than a player's |
| Partial, temporary displacement of trade-center imports, maybe | receivers that already imported the good (n=19 to 23): other imports fell by a median 0.4 to 0.6 per unit sent at 3 to 12 months, 0 at 24 months (n=12) | small n, means swing from −1.08 to +0.36; not a finding yet |

What it changes:
- Alert (section 2): unblocked. Iterate `every_scope_treaty`; keep the
  once-per-treaty memory in a variable list on the player's country.
- Opportunity alert (section 4): predicted profits held for small AI deals.
  Still untested at player sizes, where one deal is 50 to 500 units into a
  big market. Next: a player run signing 4 or 5 such deals, logged by the
  same observer.
- Draft route default: the data favours ×1.00 over ×1.25, with the hover
  range kept. Damien's call.
- Draft prices: both ends move less than the rule predicts, always in the
  player's favour. Not tuned until the player-size run says the same.

Run recipe:
1. Claude starts `python tools/log_archiver.py --out <logs>/treaty_obs_archive`
   from the repo root in a Terminal panel tab; the app must stay open.
2. Launcher: a playset with only "ZZ Smart Treaties observer". No
   `-debug_mode`: `debug_log` writes without it.
3. New game 1836, started directly in observe mode, speed 5.
4. After one game year: Claude reads the log (`treaty_obs_report.py` on the
   archive) and confirms every field resolves. A broken field costs a restart
   now instead of a 20-year run.
5. Leave it running, quit when the report reaches 30 deals or the game
   ends, Ctrl+C the archiver, run the report.

**Spain 1836 campaign (v0.03, from 2026-11-10).** Damien plays normally with
Smart Treaties and the observer both loaded. Monthly lines cover only his own
transfers; signings and endings cover everyone; `adj=` flags touching markets,
and the report counts any lane between touching markets as a contradiction of
the predictor's zero-shipping rule. The archiver runs as a hidden background
process into `logs/treaty_obs_spain`, so it survives the Claude app and
session restarts, but not a reboot. Useful once he has signed about 5 deals of
50 units or more, at least 2 by sea and 2 overland, each with 6 months of data.
The archiver was found stopped on 2026-11-20 (capture ended 2026-11-13); it
was restarted into a new folder, `logs/treaty_obs_spain_2026-11-20`, so a
restart never moves the first archive aside. A full report reads both
folders.

## 2. "Goods transfer losing money" alert (built 2026-11-13, not yet run in game)

Revived after the long run: the Great Qing hardwood deal lost money every
month from September 1842 to April 1851 and Damien did not notice, although
the outliner shows each treaty's net. Rules (Damien, chosen on that run's
data): per goods article the player sends; fires after 6 monthly checks in a
row with an estimated weekly net below -100 (Damien's bar; 50 at first);
then quiet until 6 checks in a row at or above -100 (once per losing
streak); a treaty coming into force, renegotiation included, starts its
articles afresh. On the 1836-1851 data: Qing hardwood Nov 1837 and Feb 1843,
France hardwood Mar 1848, nothing for silk (lost 13-24 a week at worst) or
tobacco. "Once per treaty" was rejected: it would have warned in 1837 and
stayed silent through 1842-1851. Spain campaign 1865-1872 (archive
treaty_obs_spain_2026-11-20): it fired 3 times (paper, coal, fruit) and
Damien dropped each good within 2-3 weeks; hardwood to Germany lost below
-100 a week in 50 of 56 logged months with no alert, its streak having
fired before the save was loaded and never recovered for 6 months. A yearly
repeat while the streak lasts was offered; Damien kept once per streak
(2026-11-20). The FIRE and CHECK log lines leave the treaty and good fields
blank. Files: common/script_values/st_alert_values.txt,
common/scripted_effects/st_alert_effects.txt, common/on_actions/st_alert_on_actions.txt,
common/messages/st_alert_messages.txt; state in variable lists on the
player (check_st_tna_lists_created). Shipping is estimated (script cannot
read a lane): quantity / traded quantity x a route factor by continent,
x1.25 when both capitals share one of vanilla's five geographic regions,
x1.6 when not (st_tna_route; the suggestions use the same, st_rec_route;
within a continent x1.0 since run 8, see below).
Measured on Spain's lanes, real demand per estimated unit, constant over
time: Sardinia-Piedmont 1.00, Siam 1.52, Great Qing 1.56, Japan 1.62. The
first version used 1.25 everywhere and missed Japan small arms losing 166 to
260 a week in 1864 (its estimate: -55 to +34; Damien's screenshots, outliner
-216). Replayed on 1836-1865: the new estimate fires in the same months as
the real net for Japan (1856, 1858, 1864), Qing, Siam and France hardwood,
plus two early warnings for Sardinia tobacco (1854, 1865) where x1.25 runs
above that lane's real 1.00. Run 8 confirmed one: the toast fired for
Sardinia tobacco at about -127 (real -77 to -97) while Japan, the real loser,
did not. So within a continent the factor is now 1.0, and the draft in the
treaty panel uses the same continent rule (st_far_route_sgui, D_FAR in
tools/gen_smart_trade_gui.py; the range in its hover now runs x1.0 to x1.7).
Replayed: alerts in exactly the months the real net gives, nothing for
Sardinia. The draft's per-frame figure under the Best tooltip now tests the
border and the continent once (4 IsValid instead of 68). Toast text
shortened (the "an estimate" remark dropped, Damien).

Accepted when: an article losing more than 100 a week for 6 monthly checks
posts one toast naming the good, partner and weekly loss (ST_TNA|FIRE), and
nothing more until it recovers for 6 checks (ST_TNA|REARM); no toast for an
article losing less, for goods the player receives, or twice in one streak;
ST_TNA|RESET shows whether a renegotiation fires on_treaty_entered_into_force.

### Earlier spec (dropped 2026-11-10, kept for reference)

The outliner already shows each treaty's net. Kept for reference:

A monthly check on `on_monthly_pulse_country`, player only. Mods get decade,
five-year, half-yearly, yearly and monthly pulses, no weekly one, so "N weeks"
means consecutive monthly checks. Monthly suits this anyway.

- Judged on goods only, using the treasury line's shipping estimate. Money
  articles are ignored, or Zhytomyr (-£5.9K, a £6K gift) would always fire.
- Only goods the player sends, because only those touch the treasury.
- Significantly negative: losing at least £100 a week (Damien, 2026-11-05).
  Linz at £23.9 stays silent, by design.
- Fires on the 3rd consecutive negative check, 9 to 13 weeks. Any good check
  resets the count, so a one-week dip cannot fire it.
- Fires even while the treaty is bound: renegotiating can reduce the quantity.
- Once per treaty, never again.
- A toast, muteable through its own "(ST) ..." group in Message Settings.
  Body: the treaty, net per week, binding time left (`remaining_binding_period`).
- All 11 languages.

Accepted when: a goods treaty that loses over the threshold for 3 monthly
checks posts one toast. Nothing appears for: a treaty that recovers before the
3rd check, a second time on the same treaty, AI-only treaties, a treaty where
only the money article loses, goods the player receives. Verified by tagged
`debug_log` lines through scan_logs, then one look at the toast.

`check_no_cheat_verbs` must still pass: this adds notifications and bookkeeping
variables, and nothing that changes the game.

## 3. Trade recommender (decided 2026-11-10, replaces the best partner panel)

Up to 5 rows at the top of the market panel's Trade tab (1.15): "Send 40 Wine
to Austria: about £180 a week". Deal view, not country view: the goods picker
already answers "what should I send to this country".

- **Goods:** only goods the player's market can spare: sell orders above buy
  orders by at least 10 (vanilla's minimum transfer). A good shows only if its
  best deal is meaningful (below).
- **Quantity:** the draft's own best-profit quantity, capped by what the AI
  accepts (its shortage + 10) and by the player's surplus. That computation
  lives in GUI formulas today, and the GUI cannot hand numbers to script
  (engine-notes.md § The GUI cannot pass a number to a script value), so it is
  ported to script values. A Python check compares the port with the GUI
  method on random market shapes before it ships; target within 2%.
- **Meaningful:** the list has no bar since 2026-11-13 (Damien): the top 5
  profitable deals show, however small. In his Spain game, tobacco to France
  at £486 a week mattered against a net income of −£2.3K. The alert's bar
  (start 5% of weekly income, `income`) is still an assumption.
- **Empty states:** before the first scan (mod just added to a save) the
  block says it computes when the month turns and points at the refresh
  button; after a scan with no profitable deal it says so.
- **Game start and load (Damien, 2026-11-13):** a scan from
  `on_game_started_after_lobby` ran before the markets were filled in
  (pairs=0, 8 s after the lobby; a refresh 33 s later on the same day found
  378) and was dropped. Hooks on zero-size widgets in the market block (a
  `trigger_on_create` state, then a `_show` state) never fired either (no
  INIT lines, runs 3 and 4). Now a forced scan each time the Trade tab
  opens (Damien's call), two ways, each tagged: `OPEN_TAB`, an extra
  onclick on vanilla's Trade tab button, and `OPEN_SHOW`, a `_show` state
  on vanilla's Trade section, whose visibility flips with the tab. No
  on_action fires on load; the save holds the last scan.
- **Scan dates (Damien, run 4):** the "monthly" pulse runs every 30 days
  from the country's own offset (Spain 1836: 23 Jan, 22 Feb, 24 Mar ... 20
  Oct, 19 Nov), so updates drift through the month. Expected; the tab-open
  scan makes it matter less.
- **Base acceptance (Damien, 2026-11-13):** after the partner's name, in
  brackets: "Great Britain (-33)". Vanilla's `static_treaty_acceptance`
  evaluated from the partner's side (`st_rec_acc`), the player passed as
  `scope:other_country` through `global_var:st_rec_player`. Confirmed run 3:
  the value matches the draft's (Great Britain -31 to -33 in 1836); run 4:
  the hover shows vanilla's lines. The filter first read a value each AI
  country stored on its own monthly pulse, which lagged (Great Britain at
  -41 still listed on 23 January). Now the scan computes each market
  owner's acceptance itself at its start: `st_rec_acc_scan`, vanilla's
  formula copied at generation time with its `root` references read from
  `scope:st_rec_eval` (the partner). Per good, the best partner at or above
  -10 is kept, so a good loses its partner and not its row: coffee went
  from Great Britain (847/week) to Portugal or Russia (about 250).
- **Churn (Damien's question, run 3):** the January to February change was
  mostly that filter taking effect (Great Britain and France stored their
  values on 30 and 26 January, after the 23 January scan). February to
  April the top 4 held: sugar to Austria, tobacco and coffee to Russia, wine
  to Brazil. Candidate pairs fell 378 to 248 (-34%) as the 1836 economy
  settled.
- **Section (Damien, 2026-11-13):** a collapsible section header (vanilla's
  `section_header_button`, as Build All's), open by default, so the goods
  list below can get the room back. The refresh button sits on the header.
- **Rows (Damien, 2026-11-13):** a treaty button, then "Send 55 [icon]
  Coffee to [flag] Great Britain (-33): ~£866/week", on one line. `GetName`
  draws the flag and the clickable name (engine-notes § `GetName`). The
  button opens a new treaty draft with the partner
  (`OpenTreatyDraftPanelForNewDraft`, vanilla's "Draft a treaty" entry,
  same icon).
- **Pre-selecting the good in the draft, last try (Damien, 2026-11-13):**
  the treaty button leaves the good in the GUI variable `st_rec_good`; the
  goods picker (a) selects that good's card at the best quantity when it is
  created in a Goods Transfer the player sends (`ST_REC|PICK|go` logs it),
  and (b) outlines the card with vanilla's selection frame while the key is
  set. The first try also matched the partner by `GetIDString`; run 3
  probes showed the right card, source and target, and that check never
  passing, so it is gone. If neither works, drop it for good.
- **Acceptance:** vanilla's `static_treaty_acceptance` (root = partner,
  `scope:other_country` = player; its treaty-options lookups are guarded with
  `exists`/`?=`) plus the goods article's own score at that quantity
  (`13_goods_transfer.txt`, `inherent_accept_score`), total at least 0.
  Relations alone are the wrong filter: the Netherlands at Poor relations and
  Cautious attitude scored −7 base, and 109 furniture added +7 (Damien's
  screenshots, 2026-11-10). Computed only for the most profitable candidates,
  in order, until 5 pass, because it is the expensive part.
- **Partner:** one country per good. Within a market, the member with the
  highest acceptance (usually the owner); prices are per market.
- **Nice to have:** the same good again if the surplus left after the first
  deal still supports a meaningful one, assuming deals are made in order.
- **When:** once a month for the player (`on_monthly_pulse_country`), stored in
  variables on the player's country, plus a refresh button. The GUI reads
  stored values only, so nothing runs per frame (engine-notes.md § GUI
  expressions run every frame).
- **Cost:** pre-filter each (good, market) pair on its first-unit margin
  (partner price above ours plus shipping) before the full search, and
  measure the monthly tick with the tick probe before shipping.

**Built 2026-11-10, not yet run in game.** `tools/gen_st_recommender.py`
writes the script (values, trigger, scan effect with one block per good, the
monthly hook, the refresh button's scripted GUI) and forks vanilla's
`market_panel` type into `gui/00_smart_trade_market.gui` with the block under
the trade capacity line (since 1.15.1, which replaced the country's trade
capacity line with a market-wide box: at the end of the Trade tab's capacity
section, under that box or the selected hub's). Changes from the spec above, all Damien's
(2026-11-10): acceptance is not computed (partners only need to be at peace
with the player); everything vanilla's goods_transfer article requires is
checked (reachable market, ports or touching markets, supply network, customs
union, import and export caps, no duplicate good between the two). The port
of the Best search matches brute force: 0 of 1,426 profitable random market
shapes more than 2% short, worst 0.99% (`--selftest`). It stops at the AI's
shortage + 10, where the Best button can climb further by reading the draft's
live acceptance, which script cannot see. Each scan writes
`ST_REC|SCAN|...` (pairs checked, pairs searched, threshold) and one
`ST_REC|ROW|...` per suggestion, for checking against the draft. Not built
yet: the opportunity alert, the same good twice. Before release: the Workshop
description's "stores nothing in your save" stops being true (the player's
country keeps the 5 suggestions in variables). Removing the mod mid-campaign
leaves those variables unread in the save, the same as Smart Notifications'
country variables, whose description already says "safe to add or remove
mid-campaign". Suggested wording: "Save-safe. Add or remove it mid-campaign;
it keeps its suggestions in your save, and they sit there unused if you
remove it."

Next iterations (Damien, 2026-11-10), after the first in-game check:
- A smarter "enough surplus" than 10 units, which is small for most goods.
- Allow a partner already receiving that good when adding volume is the
  best option (today any existing transfer of the good between the two
  excludes the pair).

Accepted when: in the Spain campaign the tab shows at most 5 rows; for each,
the draft with that partner and quantity shows the same weekly profit within
2% and a thumbs-up; no row for a good with under 10 surplus, a loss, or a
profit under the threshold; the monthly tick stays within noise of the mod
without it. Checked by a tagged `debug_log` per row (script's figures) against
one look at the draft for the top row.

**Trade centers against treaties (Damien's question, open).** He prefers £100
to the government over £100 to trade centers. What the game says: trade revenue
goes to the trade center, set by the price difference and volume, and tariffs
reduce it. So a trade center pays the treasury through tariffs and tax on what
it earns; a goods transfer pays the treasury the whole margin. A transfer also
costs treasury cash up front, needs no trade capacity, and binds for years,
while a trade center adapts by itself. Austria's sell orders staying at 10
after Linz hints that a transfer may displace trade-center imports: then part
of a treaty's profit is moved from your own trade centers to the treasury, and
is not new money. Measurement answers that. The Trade tab keeps vanilla's
import and export rows below the suggestions, so existing trade stays visible.

**Run 5 (2026-11-13):** rows filled on opening the Trade tab (OPEN_TAB
scanned, OPEN_SHOW skipped the same day: both hooks work, the guard holds),
the treaty button's draft opened with the good selected (PICK|go x3), 60 fps
capped throughout. Then (Damien): partner cutoff raised from -10 to 0, since
no partner under it could be brought to accept; and a good's own panel, on
the player's market tab, lists that good's 3 best partners, same rows and
section UX. That list is computed for one good when its panel shows it
(`st_rec_scan_one`, about 1/50 of a full scan; partners' acceptance is
computed at most once a day, `st_rec_acc_fresh`), keyed on good and day in
the GUI variable `st_rec_one_key`, so switching goods or a new day rescans.
Hooks, run 6: neither fired on opening (only a refresh click scanned); the
`trigger_on_create` state fired once at startup, with no good, and logged
"Promote 'AddScope' returned nullptr". The same lesson as the market panel:
panels are built at startup, so only a real visibility change fires. Now
three tagged routes: ONE_OPEN, a `_show` state in the window's
`animation_state_block` (vanilla fills that slot the same way in
building_browser_panel.gui, a second `_show` with an on_start next to the
window's own); ONE_SWITCH, the "Looking for partners" line's `_show`, for a
switch of good in the open panel; ONE_REFRESH, the button. Not yet run.

**Long run, 1836 to August 1851 (2026-11-13), from the observer archive:**
- Acceptance filter: Great Britain was listed only on 1 January 1836 and
  then not until 1839 (the 23 January 1836 scan already left it out), and
  Damien sees the row figures match the treaty draft. A first reading that
  the scan-time copy computes too high compared France's figure with run 3,
  a different campaign: wrong, withdrawn. Open: why the 1 January scan of a
  new game let Great Britain through (first day only).
- Goods panel scans on opening: 3 of 3 (ONE_OPEN). Trade tab: OPEN_TAB.
- Suggestions churn about 1 row in 5 per monthly scan; steadiest picks tea
  to Russia, wine to Brazil, tobacco and sugar to France.
- The suggested Great Qing hardwood deal ("44, about 535 a week", April
  1836, signed 5 May): recomputed from the observer's monthly rows as the
  outliner computes net, 134 of 184 monthly snapshots negative; positive on
  balance to August 1842 (about +9K), then negative every month from
  September 1842 (Qing's price fell from the 70.00 ceiling to 42.70) until
  Damien cancelled it after April 1851: 109 months, median -477 a week,
  about -264K (monthly snapshots x 52/12 weeks, an estimate). He did not
  notice it was negative although the outliner shows each treaty's net.
  The route cost on this lane ran 1.56x the draft's per-unit estimate
  (draft assumes 1.25).
- So the dropped "treaty turned negative" alert (section 2) is back on the
  table, with one change: as specced (once per treaty) it would have fired
  in August 1837 and stayed silent through the 9-year loss. It needs to
  re-arm after a recovery, or be a persistent alert while the loss lasts.

**Save safety, confirmed 2026-11-13 (Damien):** a save made with the mod loads
and plays with the mod disabled. The Workshop line changes anyway, since the
mod now keeps values in the save (WORKSHOP_UPDATE_DRAFT.md, edit 5).

**Performance review before release (2026-11-13, Damien: fans run a lot with
the game on).** Read from the code, nothing measured yet:
- Script, per in-game month: every monthly hook in the three published mods
  checks `is_player` first, so about 200 AI countries cost one check each.
  The recommender scans once a month for the player, plus on opening the
  Trade tab; a same-day guard (`st_rec_fresh`, 1 day) stops a second scan
  from the second hook or a reopened tab, and the refresh button always
  scans. The observer (dev only) walks the world's treaties once a month.
  Earlier tick-probe result: no measurable cost from the published mods
  (2026-10-07, see smart-trade-investigation.md).
- Per frame (every binding of a visible widget reruns each frame, paused or
  not): the outliner's treaty rows, on screen whenever the Treaties
  group is expanded, evaluate the per-treaty script values
  (`st_treaty_margin`, `st_treaty_money`, `st_treaty_has_lane`) 32 times
  per row per frame, 42 if hidden widgets' text also evaluates (counted
  2026-11-16 by script over `outliner_compact_treaty_item`: 12 `visible`
  bindings carry 30 calls, 6 texts carry 2 each), where 3 would do. Cause:
  12 widgets each repeat the "has a figure" test, and there is no
  short-circuit. Each value walks the treaty's few articles. Cost range
  over 3 to 20 rows, 5 to 30 steps per call (assumption) and the picker's
  fitted 1 to 6 us per step: 0.48 to 151 ms per frame, too wide to call,
  so it gets measured (perf run, below). The top of that range is
  contradicted by play: nobody has reported low FPS with treaties open.
  Fixable by nesting the branches so the test runs once per row, which
  only helps if a hidden parent stops its children's bindings (untested).
- Fixed: the suggestion rows showed acceptance through a live ScriptValue
  (vanilla's formula, 5 rows, every frame while the Trade tab is open); they
  now read the value the scan stores on each partner.
- Fine: the draft panel's large bindings are almost all onclick and
  creation-state code (run once), and its per-frame text runs only while a
  Goods Transfer draft is open.

**Decided 2026-11-18 (Damien): a plain A/B first.** One run with no mods,
one with all of his mods, same save, same screens, fps uncapped. Only if
they differ: find which mod, then why. The perf build below stays shelved
until then. Reading the outliner with the Treaties group expanded and
collapsed in both runs isolates the treaty rows at no extra cost.

**Result 2026-11-18 (Damien):** Spain 1960 save, fps uncapped, about 1 min
13 s per game year with and without his mods: no measurable difference.
This times the simulation, not the frame rate on a given screen, and one
year per side cannot rule out a cost under about 5% (identical mod-free
sessions differed by 5.4% on 2026-10-07). Logs checked: both mod sessions
(11:34, 11:40) mounted the Workshop copies of all four published mods,
each at the repo's version (Build All 0.06, Smart Notifications 0.44,
Reorder Research Queue 0.10, Smart Treaties 0.13); the 11:38 session
mounted none. No mod error beyond Smart Notifications' load-time "set but
never used" note on `smart_notifications_player_country`. Closed: no fix to the outliner
rows unless a player reports low FPS with treaties open.

Perf run (proposed 2026-11-16, shelved 2026-11-18). An FPS counter capped at 60 (or
30) hides a few ms, which is likely why earlier with/without runs showed
nothing. A dev-only copy of the mod, loaded instead of Smart Treaties,
adds an overlay reading the engine's own `GetCurrentFps` (vanilla uses it
in gui/error_deer.gui) and `PdxProfilerGetFrameTimeMs`, plus buttons that
switch the treaty rows between modes through a GUI variable: rows off,
as shipped, fixed (test once per row), and shipped with 10 extra hidden
copies of the test. One launch answers: the shipped cost, the fix's
saving, the cost per call (slope from the 10x mode), and whether hidden
widgets still evaluate (10x hidden against 10x shown). Needs vsync and any
frame cap off, a save with 10 or more treaties, the Treaties group open,
paused. One more launch without the mod on the same save is the baseline
if hidden widgets turn out to evaluate.

## 4. Opportunity alert

From the recommender's monthly result, no extra search. A toast in its own
"(ST) ..." Message Settings group, all 11 languages:
- at most once a year (Damien: once a month is spam; 6 to 12 months);
- only when the top suggestion clears the alert threshold (start 5% of weekly
  income);
- never twice for the same good and partner.

The AI run supports it with a caveat: predicted profits held in 69 of 71
checks, but on 10-unit deals. The Spain run checks player-sized deals.

**Frequency, simulated 2026-11-16** on the Spain campaign's recommender
log (`treaty_obs_spain`, 376 monthly scans, January 1836 to August 1867,
last scan of each month, top row only, never twice for one good and
partner). Absolute thresholds stand in for "5% of weekly income", which
the log does not carry. Fires per 10 game years:

| Weekly gain at least | 6-month cooldown | 12-month cooldown |
|---|---|---|
| 250 | 12.0 | 8.5 |
| 500 | 9.2 | 6.3 |
| 750 | 7.6 | 5.4 |
| 1000 | 5.4 | 3.8 |

A 12-month cooldown meets "at most 10 in 10 years" at every threshold
tried. Caveats: the log spans several code versions (the acceptance filter
changed mid-campaign), and one simulated alert names "Swedish Radical
Revolt" (1860, fabric), so revolt countries can be suggested partners:
check whether they can sign a treaty at all.

Accepted when: over 10 game years of the Spain campaign it fires at most 10
times, never twice for one good and partner, and every alert matches a row
the recommender showed that month.

## Candidates from player demand (researched 2026-11-18, not decided)

Sources: Steam discussions for app 529340 (20 queries) and all 16 comments on
the Smart Treaties page. Reddit and the Paradox forum could not be read
(403 / bot check), so this is Steam-only. Thread URLs are
`steamcommunity.com/app/529340/discussions/0/<id>/`. The 16 comments hold two
fixed bugs and praise, no feature request. No source asked for the
opportunity alert (section 4).

1. **Merchant marine view.** Merchant marine per treaty lane, the total
   against supply, and a warning before signing if a draft would cause a
   shortage. Threads 840629289175015722 (2026-05-25, 6 replies: one lane
   needed 368 merchant marine) and 841753826211045524 (2026-05-12, 5 replies;
   a reply asks for an overview after overdoing treaties). Today the mod shows
   shipping in £ only.
2. **Import finder: who will send me good X.** The suggestions cover goods
   the player sends only (section 3). Threads 684112501454998485 (2025-11-23,
   20 replies) and 841753396007528425 (2026-05-07, 13 replies). Read
   2026-11-18: only two posters actually ask (the first OP, both directions;
   one reply in the second complaining about clicking through treaty menus
   to buy a good). Most replies answer "trade centers import automatically,
   use goods transfers for military goods or as a sweetener", which argues
   against this one.
3. **Cheapest sweetener.** While drafting another treaty, the goods
   transfers that buy the most acceptance for the least money. Replies in 3
   threads advise doing this by hand; one 2025-07 reply asks for "a button to
   ask the AI what it wants". Unverified: 1.12 capped goods-transfer
   acceptance per article (seen only in a search snippet of Dev Diary #171).
4. Lower: a renegotiation hint (the cap is the partner's shortage after the
   current transfer; 1 thread), why acceptance moves when an article is added
   (2 threads from 2025, engine-side), reopening a refused proposal (1 thread,
   0 replies), tariff revenue (out of scope).

Demand signal for trade information in the UI: "Trade Partners" (Workshop,
13,611 subscribers on 2026-11-18, created 2026-05-26).

## Rejected (Damien, 2026-11-05)

- Prediction on signed treaties: keeps the issue top of mind for little value.
- A treaty ledger: the outliner already shows each net.
- `[1.15]` in the title.
- Changing the draft hover's wording.
- A wider `1.*` version string.

## Not builds

- **Chinese description:** Steam's edit page has a language selector (Damien's
  screenshot, Build All). Paste a Simplified Chinese title and description
  there; English stays as it is. Steam's API docs confirm per-language text
  but not which language a viewer gets. Check after pasting: the page with
  `?l=schinese`, and the normal page still English. Conversion is 45 to 52%
  and the sheet cannot split by language, so compare 7 days before and after
  and expect a noisy read.
- **Reddit:** shelved. Revisit when measurement has a finding worth posting.
- **Launch hypothesis (Damien):** first-week downloads depend on placement in
  the Workshop's "Items in the past week" carousel. Check on the next launch.
- **Ratings:** Damien is open to one line in the description asking for a
  rating. Whether ratings feed the ranking is unverified.
- **Rank tracking:** dropped (Damien, 2026-11-05). The Most Popular list is on
  steamcommunity.com, which cloud routines cannot reach, and he wants this
  flow in the cloud. `api.steampowered.com` does work there, so a Steam Web API
  key might get a ranking through `IPublishedFileService/QueryFiles`, but
  nobody has checked that it matches the Workshop home page. The
  `/filedetails/stats/` page is not public either.
