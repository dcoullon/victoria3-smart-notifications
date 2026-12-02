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
- `data_binding/`: our stand-in for `TradePartnersRecalculate()`. Which
  definition the engine keeps when two mods define one macro is unknown, and
  it matters: if ours wins while Trade Partners is loaded, their refresh on
  opening becomes a no-op, and with `trigger_on_create = no` their charts
  show stale data for 5 seconds each time.
- **Probe (dev only, blocks release):** the stand-in is defined twice,
  `00_st_tp_probe_first.txt` and `zz_st_tp_probe_last.txt`, sorting before
  and after their `trade_partners_gui_macros.txt`. Each calls a scripted GUI
  (`common/scripted_guis/st_tp_probe_sgui.txt`) that logs `ST_TP|MACRO_FIRST`
  or `ST_TP|MACRO_LAST`. Packaging fails on these by design: once
  `debug_log` is stripped the scripted GUIs are empty
  (`check_no_inert_scripted_gui`).

Static checks: `check_st_tp_compat` (both hooks present, a fallback type
sorting after theirs, a macro stand-in) and `check_mod_folders_ship` (every
mod-root folder is in `package_release.SHIP_DIRS`; `data_binding` was
missing, so a release would have dropped our stand-in and every player
without Trade Partners would call an undefined macro).

## Run A (exploration): which macro definition wins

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

## Run B (confirmation), after Run A

The losing-side probe file is deleted, the other keeps its tag.

- Both mods: no `ST_TP` line, and the charts show as soon as the Trade tab
  opens.
- Smart Treaties alone: one `ST_TP` line per panel opening (our stand-in
  runs), the Trade tab looks as before, no `trade_partners` line in
  `error.log`.

Then the stand-in becomes a no-op without a scripted GUI, and the probe
scripted GUI goes.

## Release order

Ship our update only after alcah's version is live. Their current Workshop
version already defines `trade_partners_charts`, without the refresh inside,
so our hook on top of it would draw charts that never update.

Ask alcah to keep `trade_partners_charts` and `TradePartnersRecalculate()`
stable: they are now the contract between the two mods.
