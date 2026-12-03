Bulk Construction — spec
========================

Written 2026-09-16. Supersedes the entry-point question left open in
[electrification-mod-spec.md](electrification-mod-spec.md) §1b, and widens that
mod's scope from power plants to every building type. That document stays as
the record of the power-plant-specific engine findings (there is only one power
plant; fuel is a production method, not a build-time choice); this one is the
design we build.

**Separate mod, sibling folder in this repo** (`bulk_construction/`, alongside
`smart_notifications/`), own `metadata.json`, own Workshop entry, shares
`tools/` and `reference/`.

## 1. What it does

In the construction panel the player already uses — pick a building from the
bottom bar, the "select in which State to build" list opens — add:

- a **level stepper** (1 / 5 / 10) below the existing filters,
- a **bulk build button** reading *"Queue N levels in the M states below"*,

which queues N levels of the selected building in every state the panel is
currently listing as valid, through the normal construction queue, at normal
cost.

## 1a. The no-cheat guarantee

**Hard rule, restated by the user 2026-09-16 and binding on every version of
this mod: we fix the UX, we do not change the rules of the game.** No
`create_building`, no instant buildings, no free buildings, no bypassing tech,
laws, cost or the queue.

The architecture makes this structural rather than a promise. The action we
fire, `MapListOption.OnClick`, is *literally the same call the row's **+**
button makes* — `gui/map_list_panel.gui:230`, inherited unchanged by the
construction row. We do not reimplement building, pricing, funding or
eligibility, so there is nothing to get wrong in our favour: N clicks of our
button and N clicks of the player's **+** are the same N calls.

### Where it could have leaked, and why it does not — settled in game

The **+** button is gated by `enabled = "[MapListOption.CanClick]"` (`:229`),
and **`enabled` is a widget property, not an engine check**. It stops a human
clicking a greyed-out row; it does not stop us calling `OnClick` from a widget
state. The obvious mitigation — put `visible = "[MapListOption.CanClick]"` on
the firing widget — turned out not to work either: `visible` gates nothing at
all (§3).

So for a while this mod had an ungated action and a fake guard. What resolves
it is not a guard we wrote but a fact about the engine, measured in a live
game on 2026-09-16:

> The button offered **44** states. **39** were queued. The 5 skipped were rows
> whose `+` is greyed out because they are at their level cap.

**`MapListOption.OnClick` validates internally and silently refuses an option
the player could not click.** Vanilla's own `+` greys out on existing *plus
queued* levels, so that check already accounts for pending queue items, and a
multi-level press cannot overshoot a cap either.

That is a stronger guarantee than anything we could have written, and it is the
reason the design survives: we iterate `AccessValidOptions`, never the Failed
or Invalid lists, and the engine refuses whatever is left that it should.

Two consequences that still bind:

- The level stepper repeats the *same* call N times. It never reaches for a
  "build N levels" shortcut that would skip the engine's per-call check.
- Nothing in this mod touches the treasury, construction points or build time
  — not to charge, and not to discount. Whatever the **+** costs is what our
  button costs.

### Locked scope (user decisions, 2026-09-16)

| question | decision |
|---|---|
| Where it lives | Sibling folder in this repo, separate Workshop entry |
| Semantics | **Add N levels everywhere** the player could build it — not "top up to N", not "only empty states" |
| First shippable build | Button + all building types + level stepper + live count |
| Abroad / foreign states | **In**, by reusing the panel's own valid-option list rather than re-deriving eligibility |

The abroad decision is the one that sets the architecture: we do not write our
own eligibility rules, we drive the list the game already computed.

## 2. Engine findings (verified 2026-09-16 against the 1.13 game files)

### One 35-line type, redefined from our own file — the filename is load-bearing

The window is `build_building_map_list_panel`
(`gui/map_list_panel.gui:1091-1123`), a derived type of `map_list_panel` with
just two blockoverrides, `headers` and `item`. The filters the player sees
(Location All/Domestic/Abroad, List item, Workforce) are `construction_filters`
(`:2433`).

**A mod can redefine that one type from its own `.gui` file — if its filename
sorts first.** The engine keeps the FIRST definition of a type that it reads,
and files are read in name order. `00_bulk_construction_map_list.gui` sorts
ahead of vanilla's `map_list_panel.gui` and wins.

This cost two playtests to learn. An identical earlier attempt named
`zz_bulk_construction_types.gui` sorted *after* vanilla and silently lost: it
parsed with zero errors, was the only mod enabled, and the panel simply
rendered vanilla's version — no warning, no duplicate-type error, nothing. The
conclusion drawn at the time ("there is no partial `.gui` override in this
engine") was **wrong**, and a whole-file override of all 5,212 lines was
written and shipped before the real rule was found.

What found it was reading the **Community Mod Framework**, which does exactly
this and names its files `00_MPM_building_browser_panel.gui`. The lesson is
cheap to state: before inventing a mechanism, look at what a shipped framework
already does.

The whole-file override is gone. The patch-fragility surface is now this one
type. `check_bc_gui_filename_still_sorts_first` fails the build if the file is
ever renamed, because a rename is the one edit that breaks this mod without
breaking anything else.

### The game hands us the eligibility list for free

`MapListPanel.AccessValidOptions` is a datamodel of `MapListOption`, and each
option carries:

- `MapListOption.OnClick` — the exact thing the row's **+** button calls, i.e.
  "queue this building in this state";
- `MapListOption.CanClick`, `GetStateData.GetState`, `GetBuildingData`.

The panel also separates `AccessFailedOptions` and `AccessInvalidOptions` —
states where the build is not currently possible. **Valid = what the player
could click right now**, which is exactly the chosen semantics, and it already
accounts for domestic vs. abroad, investment rights, technology, laws,
resources and urbanisation without us restating any of it.

`GetDataModelSize(MapListPanel.AccessValidOptions)` gives M for the button
label. `MapListBuildingPanel.GetBuildingType` gives the selected building, and
`MapListBuildingPanel.HasFilter` / `SetFilter` expose the panel's own filter
state.

### Firing must be hand-triggered, never on creation

A widget state can run a datafunction, and the tempting form is
`state = { trigger_on_create = yes  on_finish = "[...]" }` (vanilla:
`gui/journal_entry_widgets/ep2_japan_widgets.gui:561`). **Do not use it here.**
Items in a live datamodel are recreated whenever the panel rebuilds, so that
form fires on every rebuild, unprompted — measured at 777 firings in one short
session (§3).

The working form is a *named* state with `on_start` and no `trigger_on_create`,
fired by the button with `PdxGuiTriggerAllAnimations('<name>')` (vanilla:
`gui/character_panel.gui:582`). Measured: one press, one pass, 123 firings
against a panel reading "valid 123", nothing before or after.

The level stepper is built on this directly: each row carries states
`bc_build_1 … bc_build_10`, and the button for N triggers the first N of them.
Because a trigger sweeps all rows before the next one fires, levels are queued
**level-by-level across states** rather than state-by-state — every state gets
its first level before any gets its second. Confirmed in game, and the better
behaviour: a bulk order cancelled halfway leaves the empire evenly covered.

### What the script route would have cost

Worth recording, because it is the fallback if the above misbehaves.
`start_building_construction = building_X`
(`common/effect_localization/00_state_region_effects_loc.txt:27`, used in
`events/agitators_events/agitators_election_events.txt:6841`) takes a **bare
literal key** — it cannot take a variable. Since `can_construct_building` is
likewise literal-only, a script implementation needs **one generated scripted
GUI per building type** (104 building types in `common/buildings/`) plus 104
`EqualTo_string(BuildingType.GetKey, ...)` dispatch branches in the `.gui`, and
`every_scope_state` only ever iterates states you own — so the abroad case would
be out of reach anyway. The GUI-native route is strictly better if it works.

## 3. The one real risk: runaway iteration

`AccessValidOptions` is a live datamodel. Queueing a building changes the panel,
the datamodel refreshes, widgets are recreated, `trigger_on_create` fires
again — and the mod queues buildings every frame until the treasury is gone.
`datamodel_reuse_widgets = yes` on this panel makes the recreation behaviour
less predictable, not more.

This is the thing that could damage a player's save, so it is designed for
before it is written:

- the auto-click container is **only instantiated while a one-shot GUI variable
  is set**, and the container's own creation clears that variable
  (`GetVariableSystem.Clear`) — a latch, not a flag;
- the N-level repeat is N sequential passes of the same latch, never a
  free-running loop;
- first test is on a throwaway save, paused, with a small country.

If the latch cannot be made reliable, fall back to the script route in §2 and
drop the abroad case to Phase 2. **Do not ship a version that can fire twice.**

## 4. Acceptance criteria — confirmed in-game 2026-09-16

All verified by the user in a live game, against a real construction queue.

1. **Queues exactly the chosen levels, in the government queue.** Levels = 1
   queued one level per buildable state, in the right order. Confirmed.
2. **Level stepper works, and interleaves.** Levels = 5 queued 5 per state,
   ordered level-by-level across states rather than all of one state then the
   next — i.e. every state gets its first level before any gets its second.
   That falls out of triggering `bc_build_1` across all rows, then
   `bc_build_2`, and it is the behaviour we want: a bulk order that is
   cancelled halfway still leaves the empire evenly covered.
3. **It cannot build where the player could not.** The button offered 44
   states; 39 were queued. The 5 skipped were rows whose `+` is greyed out
   because they are at their level cap. **`MapListOption.OnClick` validates
   internally** — it silently refuses an option the player could not click.

   This is the finding that retires the guard problem in §1a. `visible` never
   gated anything (see §3), so no GUI-side guard was available — and none is
   needed, because the engine enforces it. Vanilla's own `+` greys out on
   existing *plus queued* levels, so the cap check already accounts for
   pending queue items and a multi-level press cannot overshoot a cap.
4. **The displayed count is a ceiling, not a promise.** 44 shown, 39 built;
   and in an Abroad-filtered panel on 2026-09-18, 6 shown and 1 built. A
   listed row can still refuse: `MapListPanel.AccessValidOptions` is what the
   panel lists, but `MapListOption.CanClick` is the per-row "this one will
   actually build" flag, and it can be false on a listed row.

   **A filtered count is impossible in GUI. Settled 2026-09-18 against the
   engine's own datafunction dump** (`reference/data_types/`), which replaced
   the earlier inference from vanilla usage. The complete datamodel API is
   nine functions and not one folds a predicate over the rows; `SkipLast`
   was the only one the vanilla-usage survey had missed, and it does not
   help. Accumulating per row fails too: `GetVariableSystem` has no
   arithmetic, and a widget `state` has no condition field, so "run only
   where `CanClick`" has no form. See engine-notes § The GUI layer cannot
   count a filtered datamodel.

   So the button reads **"Queue N levels in up to M states"** (changed
   2026-09-18 after the user pointed out that "in 6 states" oversells a panel
   where 5 are locked), and the tooltip names what gets skipped and why. The
   number is honest as a ceiling; there is no honest exact number available.
5. **One press is one pass.** Measured before `OnClick` was wired in: 123
   firings against a panel reading "valid 123", in a single burst, nothing
   before or after. See §3 for what the rejected design did instead.
6. Zero `error.log` lines attributable to this mod.
7. **The build order follows the panel's current sort.** Confirmed in game
   2026-09-18. Sort the list by Earnings and the queue comes out
   richest-first; change the sort and the order changes with it. This falls
   out of the architecture rather than being designed: the per-row worker
   container iterates `MapListPanel.AccessValidOptions`, the same datamodel
   the visible list renders from (vanilla `gui/map_list_panel.gui:626`), so
   our sweep walks the rows in exactly the order the player is looking at.

   Worth stating as a criterion because it is a *feature* -- the player
   chooses build priority by choosing the sort -- and because it is now
   claimed in the Workshop description, so a future change that breaks it
   would make the store page wrong.
8. **The localization loads in every shipped language.** Confirmed in
   Japanese 2026-09-18 against a 123-state panel: CJK glyphs render from a
   mod-supplied `.yml`, and the 500px button holds a three-digit count in a
   non-Latin script.

## 5. Explicitly out of the first build

- Any new filter of our own (the "Incorporated only" toggle, a nice-to-have) —
  the panel's existing Location filter comes for free, ours would not.
  **Superseded 2026-11-12 by §5a** (the efficiency filter), once the
  computed-name trigger made a per-row condition possible. The toggle itself
  was then added on 2026-12-03 (§5b).
- **A "Max" level option.** Deferred 2026-09-16 by the user: wait until the
  mod has been used in a real game and players have asked for it after public
  launch, rather than guess at the right ceiling now. There is also no GUI
  path to a per-state cap, so it would have to be an arbitrary large number.
- A queue-cost preview or treasury warning. The player can cancel a queue.
- Private-funding variant (`start_privately_funded_building_construction`
  exists, but the GUI-native route inherits whatever funding the row's **+**
  uses, which is the correct default).
- Touching Smart Notifications in any way.

## 5a. Efficiency filter, queue cap, own section (shipped 0.06, 2026-11-12)

Asked for on the Workshop page by the same player twice: a 1 Nov crash from
spamming the 10-level button with an auto-clicker, and on 12 Nov, Build All
queueing in freshly conquered states at 5% construction efficiency.

**What changed since §4 said a per-row condition had no form.** Smart
Treaties found one (engine-notes § GUI expressions run every frame, "Branches
must be separate states"): a state triggers a child state whose name is
computed, `PdxGuiWidget.FindChild('x').TriggerAnimation(Select_CString(cond,
'go', 'skip'))`. Each row's `bc_build_N` now does that, into `bc_do_N` (which
calls `OnClick`) or `bc_skip` (which does nothing). The no-cheat property is
untouched: we click fewer rows, never different ones.

**The filter.** A tickbox plus a "Max. construction penalty" stepper, 0% to
90% in 10% steps, default 30%: build only in states whose construction
efficiency penalty for this building is that or less, inclusive (user
decisions 2026-11-12). Worded as a penalty because that is how the game
describes it ("-30% Construction Efficiency"); an earlier "min. efficiency
70%" wording needed a tooltip to translate it. Unticked, it has no effect. It compares `State.GetConstructionEfficiencyForBuildingType`:
a state value plus building-group modifiers (unincorporated: -50% heavy and
military industry, -30% light industry and government, -20% infrastructure
and extraction; `00_code_static_modifiers.txt:262-267`), so it is the figure that applies to this
building. It does not change as levels are queued, so every level of one
press gets the same verdict. No arithmetic exists in the variable system, so
the stepper walks a fixed ladder of strings and the comparison maps the
string back through a `Select_CFixedPoint` chain.

**That value is a signed modifier, not a multiplier.** 0 is normal, -0.30 a
30% penalty, -0.95 the floor (`MIN_CONSTRUCTION_EFFICIENCY = 0.05`). Vanilla
compares it to 0 and prints it as "-30% Construction Efficiency"
(`gui/construction_queue.gui:462`). The first build compared it to 0.35 and
so skipped every row: ticked, nothing was queued (playtest 2026-11-12, Power
Plants and Sugar Plantations). Max penalty P maps to the modifier -P, and a
row passes when its modifier is >= -P. The build list does not print this
figure on its rows (the one vanilla binding, `map_list_panel.gui:1753`, is
for military buildings only); the player sees it in the state's tooltips.

**Placement (user decision 2026-11-12).** The controls sit in their own
collapsible "Build All" section under vanilla's Filters, built from the same
`section_header_button`, collapsed by default and remembered for the session.
The header names the mod once and, while the penalty limit is ticked, its
right side shows it ("Max. penalty 30%"; the level count was dropped from it
after the second run, since nothing can be pressed until the section opens); the labels underneath carry no "(Build All)" tag.
This replaces the always-visible rows of 0.01-0.05: Build All is not the most
frequent action when building, and the tag repeated on every label read as
noise.

**The queue fills slowly after a big press, and that limits the cap.**
Measured 2026-11-12: a 10-level press over 337 states (3,370 clicks), game
paused, the top-bar queue count went from +4,704 to +4,784 between two
screenshots one second apart (filename timestamps, so 0.5 to 1.5 s): about 80
per second, roughly 42 s to land the whole press. Our sweep fires every click
in one frame (§4.5), so the likely cause is the engine applying the queued
construction commands at about one per frame; vanilla's + button pays the
same cost per click, a human just never clicks 3,370 times. Not fixable from
the GUI; the script route (§2) would queue in one command but loses the
abroad case and needs one scripted GUI per building type. Consequence for the
10,000 cap: it reads the queue as applied, not the clicks still pending, so
presses made during that window are not counted yet. A fast auto-clicker can
still pile up a large backlog before the button greys out; accepted as the
edge case it is (user decision, no cooldown).

**error.log noise.** A triggered state with no property logs "Animation
triggered has no valid state properties or sound effects" once per row per
level: 580 lines in the first run. Every row-worker state now carries
`duration = 0  alpha = 1`, a no-op on a 1x1 widget.

## 5b. Incorporated states only (shipped 0.07, 2026-12-03)

Confirmed in game 2026-12-03 (Spain 1910): ticked, Darfur and Equatoria
leave the Power Plants list; Iron Mine at 0% then Power Plants shows each
building's own rows, so reused rows do get fresh verdicts; presses queued
only in listed states; error.log clean. Which of the two refresh paths does
the work on a building switch was not isolated: both stay.

**Why the efficiency filter does not cover it.** The unincorporated modifier
(`common/static_modifiers/00_code_static_modifiers.txt:262-267`) penalises
six building groups: -50% heavy and military industry, -30% light industry
and government, -20% infrastructure and extraction. Agriculture and power
(`bg_power`, Power Plants) get nothing. So at the default 30% limit,
unincorporated states still pass for railways, ports, mines and logging
camps (-20%), and for farms and Power Plants nothing marks them at all. A
player who wants no investment in colonies had no way to say so. (The first
version of this section said only heavy industry and extraction were hit;
corrected 2026-12-03 from the file.)

**What it does.** A tickbox in the Build All section, "Incorporated states
only" ('bc_inc_on'). Ticked, a row is skipped unless
`State.IsIncorporated` (vanilla's own test, `gui/popups.gui:1323`). A state
mid-incorporation is skipped, because the label says incorporated (assumed:
`IsIncorporated` is false while incorporating, since vanilla tests
`IsIncorporating` separately; the playtest confirms it). The clause is
ANDed in front of the efficiency condition in every `bc_build_N`, so the two
filters combine. For an abroad row it reads the foreign state's own status.
The header's right side lists it ("Incorporated only, Max. penalty 30%"), and
the build tooltip adds a line.

**Both filters also hide the rows (2026-12-03, after the first playtest).**
The first build only skipped rows on a press. With the box ticked, Fez
(incorporating, 84%) and Darfur (not incorporating) still sat in the list, and
the player read that as the filter not working. The penalty filter now hides
its rows too (user call, same day), so the two behave alike. Vanilla's
valid-options list is a vertical flowcontainer (`map_list_panel.gui:628`),
where a hidden child takes no space.

**Computed once per row, not per frame.** The full condition is 49
data-function steps (counted by script: identifiers outside string literals).
As a `visible` binding it would run every frame on every row, ticked or not,
since every argument of `Or`/`Select` is evaluated: 1,274 steps per frame at
26 rows, 6,272 at 128, 16,513 at 337, or 16.5 to 99 ms per frame at 337
rows using the 1 to 6 µs per step fitted on Smart Treaties (engine-notes "GUI
expressions run every frame"). Instead each row carries a `bc_eval` state on
its outer container (always visible, so a hidden row can come back). It runs
on creation, so every list rebuild recomputes it (a new building, a vanilla
filter change), and from the two tickboxes' and the stepper's onclick
(`PdxGuiTriggerAllAnimations('bc_eval')`, after their `Set`, which takes
effect at once). It stores `bc_h_<state id>` = '1' to hide or '0' to show,
and the inner container's `visible` reads that back in 8 steps (9 for the
incorporated-only binding it replaced).

The key reads the state through `MapListOption.AccessBuildingData.AccessState`:
the first build used `GetBuildingData.GetState`, which is const, the engine
rejected `GetIDString` on it, and every row disappeared while the press still
built in the right states (playtest 2026-12-03; engine-notes "GetIDString
needs a non-const object").

**Reused rows.** The list sets `datamodel_reuse_widgets`, and whether a
reused row re-runs `trigger_on_create` was not known (Smart Treaties'
evidence that it re-fires came from a list without reuse). If it did not,
switching building would keep the previous building's penalty verdicts. A
second path covers it: `bc_eval_all`, a 1x1 widget in the headers with its
own `trigger_on_create`, recomputes every row whenever the panel is built.
The 2026-12-03 run showed fresh verdicts after Iron Mine to Power Plants;
it did not isolate which path did it, so both stay.

**Not ours: one Location filter flip.** In one of several fast-clicked
runs the vanilla Location filter changed by itself, and it did not recur.
Nothing in our file calls `MapListBuildingPanel.SetFilter` or triggers a
vanilla state, and no log line was written. Taken as a double-registered
click under lag.

The press stays live: `bc_build_N` re-evaluates the same condition, so the
stored verdict can only drift from it if a state's efficiency changes while
the list stays open with the game running. Then a shown row may be skipped,
or a hidden one built in, until the list rebuilds. Accepted.

What stays wrong: the build button's "up to N states" counts the whole
datamodel, hidden rows included, because the GUI cannot count a filtered
list.

**Layout.** The three rows (levels, incorporated, penalty) sit on the block's
left edge, flush with the build button, rather than each being centred on its
own width (user call 2026-12-03).

**Why not in vanilla's Location row** (the user's first idea). That row is
an engine filter, `MapListBuildingPanel.SetFilter('all'|'domestic'|'abroad')`,
which decides which rows are listed. We cannot add a value to it; a button of
ours there could only change which rows we click, while unincorporated states
stayed on screen.

**Acceptance criteria.** Ticked, unincorporated and incorporating states
disappear from the list, and a press queues one level in every remaining
state and none in the hidden ones; the header reads "Incorporated only".
With the penalty limit on, states over the limit disappear too, and moving
the stepper shows or hides rows at once. Unticking both brings every row
back. Unticked, a press queues in every listed state, as
before. Ticked together with the penalty filter, a state must pass both.
`check_bc_efficiency_ladder` asserts the clause is in all ten row workers and
the tooltip line in every language.

**The cap.** The build buttons are disabled at 10,000 or more government
constructions (`GetPlayer.GetNumGovernmentConstructionsInQueue`), with a
tooltip line saying why. 10,000 is arbitrary by the user's call: no published
late-game queue sizes exist, and one press can overshoot it by up to one
press (about 2,000 entries at 200 states x 10 levels), which is accepted. A
cooldown was considered for the auto-clicker case and dropped: it hurts every
player for a once-reported edge case. Whether the 1 Nov crash came from queue
length at all is unknown.

**Not done:** the button count still reads "up to M" unfiltered (the GUI
cannot count a filtered datamodel, §4.4); rows below the threshold are not
marked in the list (it would re-run the comparison on every row every frame);
the setting resets when the game restarts (the variable system is not saved).

### Acceptance criteria (confirmed in game 2026-11-12, shipped as 0.06)

0. **The section starts collapsed** with a "Build All" header under Filters;
   clicking it shows the controls, clicking again hides them. No label below
   the header says "(Build All)". *Confirmed. The header's final form (penalty
   only, no level count, `aa34a7f`) was not itself seen in game before
   upload.*
1. **Unticked, nothing changes.** A 1-level press queues exactly what it did
   before: one level in every clickable listed state. *Confirmed.*
2. **Ticked at 30%, penalised rows are skipped.** A state whose construction
   efficiency penalty for this building is above 30% gets no level; every
   other state (including exactly 30%) gets its level, as before. *First
   build failed this (nothing queued, wrong scale); confirmed after the fix.*
3. **The stepper moves 10% per click and stops at the ends.** `-` from 30%
   gives 20%; `+` gives 40%; `-` is disabled at 0% and `+` at 90%; both are
   disabled while the box is unticked. *Confirmed.*
4. **A 5-level press still interleaves** level-by-level across states (§4.2)
   with the filter ticked. *Confirmed.*
5. **At 10,000+ government constructions the build button is disabled** and
   its tooltip says why; below that it is enabled. *Confirmed.*
6. Zero `error.log` lines attributable to this mod. *Confirmed after the
   `duration = 0  alpha = 1` fix (the first run logged 580 warnings).*

## 6. Naming and distribution

**Title, chosen 2026-09-16: `Build All: Bulk Construction, One Click`.**
(Mod id stays `bulk_construction` — internal, and painful to change after a
publish.)

Why, from a Workshop search survey the same day:

- *"build all button"* is the community's own phrase for this feature — it is
  the wording of the most-linked request thread on the Vic3 forums, and the
  Gemini report independently surfaced it. Nothing on the Workshop claims it.
  `Build All`, `Bulk Build` and `Mass Construction` were all unclaimed.
- The category's top mods (`Auto-Apply PMs`, `Controllable Private
  Construction`, `Supply Chain Semi-Auto Builder`, `Expanded Building List`)
  all use plain functional names. Clever names lose here.
- The subtitle earns the other high-traffic keywords (*bulk*, *construction*)
  and, deliberately, pushes back on the category's autobuild association:
  this shelf is crowded with `Autobuild` and `Semi-Auto Builder` entries, and
  anything that reads as automated invites "is this a cheat?". *One Click*
  says player-driven. §1a says the rest.
- The title is pure ASCII on purpose. The launcher's metadata parser is the
  one component here already known to be picky about encoding (a BOM breaks
  it outright), so no em dash.

Remaining distribution work:

- ~~`tools/package_release.py` is hardcoded to `REPO_ROOT`~~ — **fixed
  2026-09-16.** `python tools/package_release.py bulk_construction` now stages
  this mod into `bulk_construction_release`. (It also turned up a separate
  pre-existing blocker: Smart Notifications could not be packaged at all,
  because the census-freshness check rejected the release staging copy. Also
  fixed.)
- **Mod tag: `(Build All) `**, decided 2026-09-16, on the stepper label and on
  the build button — the two labels this mod adds to a vanilla panel. Not
  `(SN) `, which belongs to Smart Notifications (CLAUDE.md §3).
  **Superseded 2026-11-12:** the controls now sit under one "Build All"
  section header (§5a), which names the mod once; the labels inside are
  untagged.
  **Parentheses, never square brackets.** `[Build All]` was the first
  proposal, and a literal `[...]` in loc is always parsed as a dynamic-text
  call with no escape available — it would have rendered the button blank,
  the same failure as the nested arithmetic in §4. Guarded by
  `check_bc_loc_has_no_bracket_decoration`.
- Release via `package_release.py`, never the dev junction.
