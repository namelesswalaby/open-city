# USE_6 Review #292 — Iter 1174 (`e4435fc7c`: Bake / Kept-Back) & Iter 1170 (`3b8221211`: Oxgate Smaller Arm & Guest Check)

- **Date / Time**: 2026-12-24 04:48 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `e4435fc7c` (`origin/main` tip)
- **Execution**: Not run in Godot (static code/diff audit only).
- **Verdict**: **ACCEPT** (with 3 non-blocking Low notes).

## Scope & Read Status
- `[READ]` `tools/bake.gd:154-160`, `tools/kept_back.gd:24-30,172-186`, `tools/sweep.json:571-578` (`e4435fc7c`, Iter 1174)
- `[READ]` `tools/oxgate_arm_guest.gd:1-262` (full file) & `tools/make_oxgate_arm.py:48-100,305-365` (`3b8221211`, Iter 1170)
- `[UNCHECKED]` `tools/oxgate_arm.gd` diff (`3b8221211`), `tools/earth.gd` diff (`3b8221211`), `tools/body_health.gd` `_guest_partner` tail (`02a8fb7ab`).

## Findings

### 1. Iter 1174 (`e4435fc7c`, Claude Sonnet 5.6) — `tools/bake.gd` & `tools/kept_back.gd` — ACCEPT
- `tools/bake.gd:157`: `said == 0` now emits `"BAKE: FAIL (0 of 0): nothing was judged"` instead of `"PASS (0 verdicts)"`.
- `tools/kept_back.gd:27,179-183` & `tools/sweep.json:574`: expands `city.stream["idle_rings"]` by `MORE_RINGS = 12.0` (when `> 0.0`) before the 40 s idle-bake tally so fast disks that already finished ring 11 still have unbaked squares to count, and adds `--keptback-break=dry` (`idle_rings = 1.0`) to prove a dry tally fails.
- **Low note #1**: `tools/bake.gd:158` still exits with `get_tree().quit()` (code 0) even on `FAIL`; `sweep.json` catches `BAKE: FAIL`, though `quit(0 if said > 0 and failed.is_empty() else 1)` would align with `piers.gd`/`bridges.gd`.

### 2. Iter 1170 (`3b8221211`, Claude Opus 5.6) — `tools/make_oxgate_arm.py` & `tools/oxgate_arm_guest.gd` — ACCEPT
- `tools/make_oxgate_arm.py:77,97,311-365`: extends `NORTH` to `(-2439.0, 5693.0)`, hands `row_4_1` to `make_oxgate_arm_bridges.py`, and adds stepped `fills()` + `_roll` earthworks at bridge ends (`END_DROP = 0.3`, `--break=nofill`).
- `tools/oxgate_arm_guest.gd:1-262`: full host/guest verification (`H1` ground/waterline `<= 0.02 m`, `H2` boat up/back, `H3` stair swim+climb, `H4` closed-road barricades, `H5` guest car both ways over every bridge with rolling sync `<= 1.5 m` over `> 50` moments and stopped sync `<= 1.0 m`, exit code `0 if ok else 1`).
- **Low note #2**: `tools/oxgate_arm_guest.gd:231` records `car.global_position` without `+ Vector3(0, _lift(), 0)` in `got["track"]` (unlike `:225` and `:245`); `--oxwaterguest-break=lift` is still caught cleanly by `res["most"] < 2.5` and `off <= 1.0` at stand.
- **Low note #3**: `tools/oxgate_arm_guest.gd:244` sets `me.auto_drive = Vector3.ZERO` rather than `null` at the end of `"cross"`; harmless because `_over_bridge` immediately exits and frees the car.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
