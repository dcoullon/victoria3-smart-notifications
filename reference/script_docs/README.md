Engine script documentation (game 1.15.2)
=========================================

The script-side half of the engine's own documentation; `reference/data_types/`
is the GUI and dynamic-text half. Generated 2026-11-30 by Damien in a
`-debug_mode` launch with the console command `script_docs`. The game wrote
six files to `Documents/Paradox Interactive/Victoria 3/docs/` (OneDrive
Documents on this machine) and `event_scopes.log` to `logs/`; copied here
unchanged.

| File | What it lists |
|---|---|
| `triggers.log` | 2048 triggers: syntax, comparison traits, supported scopes |
| `effects.log` | 3667 effects, with supported scopes |
| `event_targets.log` | 384 links (`owner`, `capital`, `b:`, `mg:`, `modifier:`...): input and output scopes |
| `modifiers.log` | every modifier type, with its mask (which scope it applies to) |
| `on_actions.log` | on_actions, and which are fired from code |
| `event_scopes.log` | scope types, and whether each evaluates triggers and runs effects |
| `custom_localization.log` | custom loc keys and the scopes they take |

```bash
# which scopes does a trigger accept?
awk '$0=="## has_building"{f=1;next} f&&/^## /{exit} f' reference/script_docs/triggers.log

# what does a link take and return?
awk '$0=="### b"{f=1;next} f&&/^###/{exit} f' reference/script_docs/event_targets.log
```

Same rule as the data-types dump: absence is conclusive, presence is not. A
comparison trigger with `Traits: <, <=, ...` (`bureaucracy_usage`,
`produced_bureaucracy`) also works as a value in a script value (vanilla
does `value = bureaucracy_usage`), though `event_targets.log` does not list it.

First use (2026-11-30): every trigger and link in Build All's
`bc_admin_roi_values.txt` was checked here for the scope it runs in.

Regenerate after a game patch, in the same debug launch as `dump_data_types`.
