# USE_6 Review #290 — Iter 1171 (`eb2853175`: Threaded Walker Bodies) & Iter 1172 (`8b9b64d3f`: Boxed-In Vehicle Exit)

- **Date / Time**: 2026-12-24 04:26 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `8b9b64d3f` (`origin/main` tip, v0.1.1021)
- **Execution**: Not run in Godot (static code/diff audit only).
- **Verdict**: **ACCEPT** (with 2 non-blocking Low notes; Iter 1170 `3b8221211` queued for `#291`).

## Scope & Read Status
- `[READ]` `core/bodies.gd:1-103`, `core/figure.gd:58-70,152-265`, `core/human_geometry.gd:50-195,492-505`, `core/human_rig.gd:62-115`, `core/main.gd:1-10,2263-2270,4226-4232` (`eb2853175`, Iter 1171)
- `[READ]` `core/combat.gd:836-862`, `core/player.gd:708-715,829-855,2040-2048,2088-2120,2843-2936,3490-3550` (`8b9b64d3f`, Iter 1172)
- `[UNCHECKED]` `tools/body_shapes.gd` (`eb2853175`), `tools/way_out.gd` (`8b9b64d3f`), and Iter 1170 (`3b8221211`, Oxgate smaller arm north under first bridge — queued for `#291`).

## Findings

### 1. Iter 1171 (`eb2853175`, Claude Opus 5.6) — Off-Thread Walker Body Generation — ACCEPT
- **Thread safety (`core/bodies.gd:1-103`, `core/human_geometry.gd:75-190`)**:
  - `HumanGeometry._can_make()` pre-loads `wardrobe[folder]` on the main thread before `WorkerThreadPool.add_task()`.
  - `_work_out(job)` reads only `job` and `job.stem` via `FileAccess.get_file_as_string()`, returns raw `Mesh.ARRAY_MAX` surface arrays (`finish() -> Array`), touches zero shared state or renderer objects, and `ArrayMesh.new()` runs strictly on the main thread in `Bodies._put_by()`.
  - `Bodies.finish()` is hooked in `core/main.gd:_exit_tree()` (`:4230-4231`) so no worker task outlives scene exit.
- **Lazy materialization & eviction (`core/figure.gd:63-67,160-210,259-262`, `core/bodies.gd:88-103`)**:
  - `figure.human` getter calls `_body_now()` if `_coming` is non-empty, clearing `_coming = {}` before `_put_on(how)` (no recursion) and preserving fade-in transparency (`:207-209`).
  - LRU cache (`keep = 120`) evicts only entries whose `near + far` refcount `<= _unworn`, never evicting a mesh currently worn by any active figure.
- **Low note #1**: When `Bodies.finish()` clears `making` during `leave_to_title()`, `_look` stays connected to `process_frame` for 1 frame and then self-disconnects cleanly (`:61-62`); harmless.

### 2. Iter 1172 (`8b9b64d3f`, Claude Opus 5.6) — Boxed-In Vehicle Exit (`core/player.gd`) — ACCEPT
- **No-room refusal & forced-exit separation (`core/player.gd:2040-2046,2092-2115,2928-2933`)**:
  - `_use(must := false)` computes `exit_spot(vehicle, side, must)` *before* firing `request_leave_seat`/`request_exit`. When blocked (`Vector3.INF`), `_no_way_out()` keeps the player safely seated, plays `_thud()`, tells `"No room to get out"`, and `_leave_step` aborts bail-out cleanly (`:2043-2044`).
  - All forced exits (death `:711`, host seat/wheel revocation `:832,834`, drowning `:851`, `knock_down` `:3493`, `teleport` `:3545`) pass `must = true`, widening search to a 2–15 m 8-direction ring and falling back to `v.global_position + Vector3.UP * (tall + 0.05)` instead of inside the hull.
- **Hull-aware & wall-aware checks (`core/player.gd:2853-2923`)**:
  - Computes `_solid_box(v)` from active child `CollisionShape3D`s so side/fore/aft/roof offsets scale to buses/large vehicles, removes `v.get_rid()` from `query.exclude` (`:2898`) so the vehicle's own solid rejects interior spots, casts a wall/ceiling ray for `k < near` (`:2905-2908`), and tries `[0.0, 0.35, 0.7]` vertical lifts for bridge/car-park decks.
- **Clean `core/combat.gd:838-861`**: Drops the `--bikeboat-break=deck` test flag while retaining the `p.aboard == String(v.name)` guard for walkable decks.
- **Low note #2**: `core/player.gd:2894-2895` retains pre-existing `0.3 / 1.7` capsule in `exit_spot()` (slightly slimmer than player `0.35 / 1.8`); mitigated by `clear = 0.4` and `+ 0.2` lift.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
