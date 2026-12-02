# Smart Treaties + Trade Partners compatibility

Reported 2026-11-27 by Kropotkin on the Smart Treaties Workshop page (they
translate Trade Partners into Spanish and run the "Dense UI" collection).

## The conflict

Trade Partners (Workshop 3733651973, github.com/alcah/victoria3-tradepartners)
and Smart Treaties both redefine vanilla's `market_panel` type, each as a full
copy with its own insertions. The engine keeps the first definition it reads,
in filename order (engine-notes.md, "A partial .gui override works").
`00_smart_trade_market.gui` sorts before `00_trade_partners_market_panel.gui`,
so ours wins and Trade Partners' charts disappear without a log line.

## Their side: alcah's `mod-compat` branch

We proposed one shared type in
[issue #7](https://github.com/alcah/victoria3-tradepartners/issues/7)
(2026-11-27). alcah built a different version on the `mod-compat` branch
(`96b1eee`, `bd6a808`, read 2026-12-02; check with
`gh issue view 7 -R alcah/victoria3-tradepartners --comments`):

- `trade_partners_charts` (in `00_trade_partners_charts.gui`) is the whole
  chart block, with its own 5 second refresh state, now
  `trigger_on_create = no`.
- Their panel draws it at the end of the Trade tab's CHARTS section with
  `visible`, `parentanchor` and `margin_top`, which alcah says must stay in
  the panel for alignment.
- The refresh on opening is a `_show` state at the very top of
  `market_panel`, calling the macro `TradePartnersRecalculate()` from
  `data_binding/trade_partners_gui_macros.txt`. alcah: moving it into the
  chart block makes the charts load late.

Their branch is rebased on 1.15.2. Game 1.15.3 added a Straits tab to the
market panel, which their panel lacks. Worth telling alcah.

## Our side (built 2026-12-02, not yet run in game)

`tools/gen_st_recommender.py` (`tp_hooks` and the `TP_*` constants):

- Our `market_panel` carries both hooks exactly where theirs does (a diff of
  the two panels, ignoring our own insertions and the 1.15.3 Straits tab,
  shows no other difference).
- `gui/zz_smart_trade_tp_fallback.gui`: an empty `trade_partners_charts`
  type. It sorts after their file, so theirs wins when loaded.
- `data_binding/00_st_tp_standin.txt`: our stand-in for
  `TradePartnersRecalculate()`. For macros the last definition read wins
  (Run A below), so it sorts before their `trade_partners_gui_macros.txt`
  and theirs replaces it when loaded.
  It does nothing (`GetVariableSystem.Clear('st_tp_none')`). For Runs A and
  B it logged through a scripted GUI instead, now removed.

Static checks: `check_st_tp_compat` (both hooks present, a fallback type
sorting after theirs, a macro stand-in sorting before theirs) and `check_mod_folders_ship` (every
mod-root folder is in `package_release.SHIP_DIRS`; `data_binding` was
missing, so a release would have dropped our stand-in and every player
without Trade Partners would call an undefined macro).

## Run A (exploration): which macro definition wins

**Result, 2026-12-02 14:19:** the last definition wins, in filename order
across mods. The stand-in was then defined twice, in `00_st_tp_probe_first.txt`
and `zz_st_tp_probe_last.txt`. All rotated logs held exactly one
`ST_TP|MACRO_LAST` line, logged in the same second as `ST_REC|OPEN_TAB`, and no
`MACRO_FIRST` line. Our `zz_` file beat both our `00_` file and Trade Partners'
file, although Trade Partners came last in the playset (`content_load.json`).
So the rule follows filenames, not playset order. The charts were drawn (their
type beat our fallback, as expected) but read "None": our stand-in had
replaced their refresh. No error in `error.log`, so duplicate macros are
allowed.

Also seen: their 5 second loop (`recalc_trade`, now
`trigger_on_create = no`) did not run. The panel stayed open at least 35
seconds (screenshot at 14:20:13), and the loop calls the same macro, yet only
the one `_show` line appeared. Inferred: a state with a custom name only
starts through `trigger_on_create`. What still updates over time (Damien saw
it, Run B) is the amounts: each row computes its script value live, every
frame. The partner LIST is a stored variable list, refreshed only when the
panel opens, so a new partner appears only on reopening. Ask alcah, as a
question.

Setup, done: alcah's branch is installed as the local mod "Trade Partners
(mod-compat branch bd6a808)" (`mod/trade_partners_compat`, a copy, not a
junction).

1. In the launcher, a playset with Smart Treaties (dev) and "Trade Partners
   (mod-compat branch bd6a808)", and the Workshop Trade Partners off.
2. Load any save. Open your market panel, then its Trade tab. Close it, open
   it again.
3. One glance: under the Imports pie chart on the Trade tab, are Trade
   Partners' export and import partner charts there? Is there a Straits tab
   (5 tabs in all)?
4. Claude runs `python tools/scan_logs.py`.

| Log | Meaning | Next |
|---|---|---|
| `ST_TP\|MACRO_FIRST` only | first definition read wins; ours beat theirs | real stand-in goes in a `zz_` file |
| `ST_TP\|MACRO_LAST` only | last definition read wins | real stand-in goes in a `00_` file |
| no `ST_TP` line, no error | theirs won over both of ours: the rule is not filename order (playset order?) | no safe filename; plan B |
| an error naming the macro | duplicate macros rejected | plan B |

Plan B: drop the `_show` hook and our stand-in, and ask alcah to put
`trigger_on_create = yes` back on the chart block's state (one redundant
recalculation for them, charts never stale for users of both mods).

`error.log` must have no line containing `TradePartners` or
`trade_partners` in any case.

## Run B (confirmation)

Same playsets, same steps as Run A (open the market panel, then the Trade
tab, close, reopen).

- Both mods: no `ST_TP` line, and the Export and Import Partners charts list
  partners as soon as the Trade tab opens. **Passed 2026-12-02 14:29**: no
  `ST_TP` line in any rotated log, `ST_REC|OPEN_TAB` at 14:29:23, no error
  naming Trade Partners, charts filled (screenshot 20261202142949: US 4.84K
  exports, GB 3.11K imports), Straits tab present, Smart Treaties
  suggestions above.
- Smart Treaties alone: one `ST_TP|STANDIN` line per panel opening, the
  Trade tab looks as before, no `trade_partners` line in `error.log`.
  **Passed 2026-12-02 14:36**: one `ST_TP|STANDIN` line, no error naming
  Trade Partners or Smart Treaties, Damien saw the Trade tab working.

Then the stand-in became the silent version above. Its expression
(`GetVariableSystem.Clear` on an unset name) has not run in game yet: the
next ordinary launch checks it, with no `error.log` line naming
`00_st_tp_standin` or `st_tp_none` on opening the market panel.

## Release order

Ship our update only after alcah's version is live. Their current Workshop
version already defines `trade_partners_charts`, without the refresh inside,
so our hook on top of it would draw charts that never update.

Ask alcah to keep `trade_partners_charts` and `TradePartnersRecalculate()`
stable: they are now the contract between the two mods.
