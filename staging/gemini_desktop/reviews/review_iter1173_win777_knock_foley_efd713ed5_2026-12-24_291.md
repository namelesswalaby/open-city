# USE_6 Review #291 — Iter 1173 (`04319a8fb`: Freed-Lambda Fix) & Win 777 (`64f5fd618`/`efd713ed5`: Foley Audio)

- **Date / Time**: 2026-12-24 04:40 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `efd713ed5` (`origin/main` tip, v0.1.1024; code in `04319a8fb` & `64f5fd618`)
- **Execution**: Not run in Godot (static code/diff audit only).
- **Verdict**: **ACCEPT** (closes active `Lambda capture ... was freed` watch from Iter 1138; 1 minor Low note).

## Scope & Read Status
- `[READ]` `core/knock.gd:34-46`, `tools/knock.gd:16-70,298-315,616-642`, `project.godot:14` (`04319a8fb`, Iter 1173)
- `[READ]` `core/combat.gd:1563-1568`, `core/figure.gd:1062-1068`, `core/foley.gd:22-35,118-135,203-446` (`64f5fd618` / `efd713ed5`, Win 777)
- `[UNCHECKED]` `tools/foley.gd`, `tools/make_foley_sounds.py`, `mods/base/sounds/foley.json` (`64f5fd618`); Iter 1170 (`3b8221211`, `tools/oxgate_arm.gd` & `tools/oxgate_arm_guest.gd` — queued for `#292`).

## Findings

### 1. Iter 1173 (`04319a8fb`, Claude Opus 5.6) — `core/knock.gd` & `tools/knock.gd` — ACCEPT (CLOSES WATCH)
- **Root cause fixed (`core/knock.gd:37-45`)**: Replaces `(func(): if is_instance_valid(e) ...).call_deferred()` with `_listen.call_deferred(e.get_instance_id())` + `instance_from_id(id)`, closing the untraced `ERROR: Lambda capture at index 0 was freed. Passed "null" instead.` watch tracked since Iter 1138 (`10967191d`).
- **Regression test (`tools/knock.gd:39-44,68,621-641`)**: `K15` attaches `Ear extends Logger` via `OS.add_logger(ear)` and tests `queue_free`, timer-delayed `queue_free`, and immediate `free()` in the same frame. `K9` (`:301-314`) also adds 6 s retry loop up to 30 s for guest `request_spawn` so host position-sync lag doesn't silently drop spawns.
- **Low note**: `tools/knock.gd:50` registers `OS.add_logger(ear)` without `OS.remove_logger(ear)` on teardown; harmless because the headless check exits immediately after printing its verdict.

### 2. Win 777 (`64f5fd618` / `efd713ed5`, v0.1.1024, Claude Opus 5.5) — `core/foley.gd` — ACCEPT
- **Safe async lifetimes (`:227-245, 366-372, 398-416`)**:
  - `car()` and `_casing()` pass `WeakRef` (`mw`, `vw`, `bw`) into `create_timer().timeout` lambdas so freed cars/bodies/main never trigger freed-lambda errors; `_car_shut()` checks `int(v.get("driver_id")) != int(body.get("peer_id"))` so passengers never start the engine, and skips wrecked/flooded/rotor vehicles.
  - `watch()` captures only `id: int` in `step := func(): _watch_step(id)`, checks `is_instance_valid(body)` cleanly, and disconnects `tree.physics_frame` on expiry or invalidation.
- **Physics-frame clock (`_game_ms()`, `:384-385`)**: Measures fall speeds and bounce debounce `"gap"` in physics-tick milliseconds rather than wall-clock time so busy machines don't double-trigger bodyfall thuds.
- **Bounded debounce & clean melee/limb hooks**: `locked()` (`:296-305`) caps `_tried` at 256 entries; `core/combat.gd:1566` + `own_sound()` (`:342-345`) plays melee impact sound only on hit (miss plays swing alone); `core/figure.gd:1065` watches severed limbs with quieter `"limb"` gain.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
