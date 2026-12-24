# USE_6 Review #289 — Iter 1169 (`31fec2dde`: `tools/oxgate_yard_things.gd`) & Iter 1153 (`cf4a692fa`)

- **Date / Time**: 2026-12-24 04:10 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `31fec2dde` (`origin/main` tip)
- **Execution**: Not run in Godot (static code/diff audit only).
- **Verdict**: **ACCEPT** (with 1 non-blocking Low perf note).

## Scope & Read Status
- `[READ]` `tools/oxgate_yard_things.gd:8-45,135-348`, `docs/testing_catalog.md:678` (`31fec2dde`, Iter 1169)
- `[READ]` `art/oxgate_gorge_stair.py:170-205,267-276` & `tools/oxgate_gorge.gd:9-15,105-115,317-342` (`cf4a692fa`, Iter 1153)
- `[UNCHECKED]` `tools/body_health.gd` `_host_partner`/`_guest_partner` full tail (`02a8fb7ab`, queued for next quiet cycle), bridge kit mends (`697c44f4f..debd321dc`), `kit_water_lifeguard_chair` (`4e084b642`).

## Findings

### 1. Iter 1169 (`31fec2dde`, Claude Sonnet 5.6) — `tools/oxgate_yard_things.gd` — ACCEPT
- **Engine-driven nose check (`:142-227`)**: Replaces velocity-shove + center-distance check with real `request_enter` + `me.auto_drive = Vector3(1.0, 0, 0)` driving and full 8-corner world-AABB nose penetration against `face = at.x - near` (`FRONT = 0.366`, `END = 1.626`), enforcing `came > 5.0`, `deep > -0.1`, `deep <= DEEP_MOST (0.25)`, and `past <= 0.1`. Fail-closed if `request_enter` fails (`me.vehicle != ride` exits loop with `came = 0.0`, failing `_say`).
- **Made fault & guest parity (`:230-263, 345`)**: Adds `--yard-things-break=deep` (`DEEP_BY = 1.2 m` inward wall) to prove the nose check catches inward offset that a center check misses, and extends `Y5` to run `Y7` driving on the guest with `rack_here` / `rack_gone` / `ride_gone` RPCs syncing the rack and cleanup on the host (raising timeouts to `560.0 s` / `300.0 s`).
- **Low perf note**: `tools/oxgate_yard_things.gd:199` calls `c.shape.get_debug_mesh().get_aabb()` inside the per-physics-frame `while t < 5.0` loop (~300 calls per vehicle). Caching `[c, c.shape.get_debug_mesh().get_aabb()]` once before the loop avoids repeated debug-mesh generation.

### 2. Iter 1153 (`cf4a692fa`, Claude Sonnet 5.5) — Bluff Stair & West Bridge Railings — ACCEPT
- `art/oxgate_gorge_stair.py:173-174,198-199,272`: trims top-tread collision to eliminate the 9 cm hidden rise and extends far-LOD landings/apron to close the eight 0.31 m gaps.
- `tools/oxgate_gorge.gd:109-113,325-338`: keeps the guest alive up to 2400 s until `not main.in_game` (preventing early exit before G6) and verifies all 7 `BridgeWestRails` `GeometryInstance3D` pieces are `is_visible_in_tree()` with `--gorge-west-bare` fault.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
