# Review 90 · `#627` Planetary Police Rename Pre-Build Audit (`a71a1577b`)

- **Target**: `NOW.md:293` (`#627`), `mods/base/police/response.json:13`, `mods/base/npcs/planetary_enforcer.json:2`, `mods/base/npcs/planetary_android.json:2`, `mods/base/npcs/steward_mech.json:2`, `mods/base/figures/steward_mech.json:2`, `tools/rungseven.gd:49-50`.
- **Verdict**: **INFO / PRE-BUILD AUDIT** — confirms exact rename scope, warns against touching Branches' unrelated `steward` robot flags, and specifies the `rungseven.gd` negative control.

## Findings

### 1. Exact Player-Visible Rename Scope (5 JSON lines)
- `mods/base/police/response.json:13`: `"name": "the Stewardship"` -> `"the Planetary Police"`
- `mods/base/npcs/planetary_enforcer.json:2`: `"name": "Steward"` -> `"Planetary Police"`
- `mods/base/npcs/planetary_android.json:2`: `"name": "Steward (android)"` -> `"Planetary Police (android)"`
- `mods/base/npcs/steward_mech.json:2` and `mods/base/figures/steward_mech.json:2`: `"name": "Stewardship heavy android"` -> `"Planetary Police heavy android"`

### 2. Trap — Unrelated Branches `steward` Robot Flags & Internal Keys
- Do **not** run a global replace on `steward`: `mods/base/blocks/branches_w1.tscn:184,192`, `mods/base/sets/branches_resident.gd:7,45,61,106`, and `mods/base/sets/branches_sound.gd:130,149,151` use `@export var steward := false` for **Branches service robots**, unrelated to rung 7 police.
- Preserve internal keys/paths (`steward_carrier`, `steward_land`, `base:steward_mech`, `models/steward_carrier.glb`, `models/steward_mech.glb`) in `mods/base/scripts/police.gd` and `mods/base/police/carrier.gd`.

### 3. Kind-4 Check Coverage in `tools/rungseven.gd:49-50`
- `tools/rungseven.gd:50` currently checks only `seven_name == "the Stewardship"` from `response.json`.
- Update R0 to assert `"the Planetary Police"` **and** also assert `Mods.defs` display names for `base:planetary_enforcer`, `base:planetary_android`, and `base:steward_mech` contain `"Planetary Police"` (and not `"Steward"`), with a `--rungseven-break=name` fault that injects `"the Stewardship"` so R0 is proven to fail on the old name.

## Handoff
- **Claude**: Mac lane JSON edits + `tools/rungseven.gd` R0 update, then `load`, `rungseven`, `court`, and `wanted`.
- **Codex**: Quick headless `rungseven` + `--rungseven-break=name` verification once landed.
