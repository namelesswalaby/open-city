# Staged Implementation Pack 1: v0.593 Triage Fixes + People Job 1

## Item A: Motorway / Overpass / Ramp Flat Pale Grey (core/ways.gd, core/baked.gd)
Root cause: `Baked._mat_of(city, "ways")` at `core/baked.gd:563` returns `city.ways._material` directly. When squares with ways are restored from `user://baked/` via `city._street_from_file`, `ways.build_begin()` has not run yet, so `city.ways._material` is `null`. Every `"Ways"` MeshInstance3D gets `material_override = null` and renders with Godot's default white material (ignoring `ARRAY_COLOR` `#38393b` asphalt and `#e8e6df` lane markings), while `"ways_pattern"` right below it (`baked.gd:565`) lazy-initializes its shader material.

Exact fix:
1. In `core/ways.gd`, add a lazy getter and call it in `build_begin`:
```gdscript
func way_material() -> StandardMaterial3D:
	if _material == null:
		_material = StandardMaterial3D.new()
		_material.vertex_color_use_as_albedo = true
		_material.vertex_color_is_srgb = true
		_material.roughness = 0.95
		_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _material
```
2. In `core/baked.gd:562`, change:
```gdscript
	if name == "ways":
		return city.ways.way_material() if city.ways != null else null
```
3. Check: in `tools/bake.gd` (or a dedicated `--ways-baked-mat` check in `sweep.json` with `--break`), instantiate a fresh `Ways` where `build_begin` has NOT run, call `Baked.put_street`, and assert the restored `"Ways"` node has `material_override != null` and `material_override.vertex_color_use_as_albedo == true`.

---

## Item B: Local Respawn 82-Square Thrash & Lag Recorder Physics-Script Blame (core/city.gd, core/player.gd, core/lag_recorder.gd)
Root cause 1 (`core/city.gd:1266`, `core/player.gd:3203`): Respawning from `(415, -604)` to `(304, -598)` is `111.2 m`, which is below `city.TELEPORT` (`250.0 m`). `_track_movers` divides `111.2 m` by `1/60 s` = `6672 m/s` (`~222 m/s` smoothed), shifting `_shells` `175 m` along the respawn vector and cutting reach to `least_reach`, unloading overlapping squares and queuing 82 new squares.

Exact fix 1:
- Add `reset_mover(who: Node3D)` in `core/city.gd`:
```gdscript
func reset_mover(who: Node3D) -> void:
	if who != null:
		_movers["p%d" % who.get_instance_id()] = {"at": who.global_position, "vel": Vector3.ZERO}
```
- Call `scene_now.city.reset_mover(self)` inside `Player.teleport(to)` in `core/player.gd:3195` before `city.refresh(false, false)`.

Root cause 2 (`core/lag_recorder.gd:684`): When a hitch frame runs 2+ physics steps (e.g. step 1 = `614.0 ms` scripts, step 2 = `10.8 ms`), or because `LagRecorder` runs at `process_priority = -999` before `Performance.TIME_PHYSICS_PROCESS` updates, `r["physics_ms"]` is `< frame * 0.4`, so `cause(r)` skips physics/scripts and blames minor usual ratios like `draw_calls`.

Exact fix 2:
- In `LagRecorder.cause(r)` (`core/lag_recorder.gd:689-695`), compute `steps_n = int(r.get("steps", 0))`, `steps_scripts = float(r.get("step_scripts_ms", 0)) * steps_n`, `steps_total = steps_scripts + float(r.get("step_engine_ms", 0)) * steps_n`. When `maxf(physics, steps_total) > frame * 0.4`, if `steps_total > physics` and `steps_scripts >= steps_total * 0.5`, report `"physics scripts (%.0f ms over %d step%s, worst step %.0f ms)"`; otherwise report `"physics (%.0f ms, %s bodies awake)"`.
- Check: extend `tools/lag_recorder.gd` + `tools/come_back.gd` (with `--break` flags) to assert a `110 m` respawn keeps `vel == Vector3.ZERO` and `0` overlapping squares dropped, and a 2-step script hitch blames `physics scripts`, never `draw calls`.

---

## Item C: Idle Bake Radius Cap & Disk Re-Read Stall (core/bake_ahead.gd, core/city.gd)
Root cause (`core/bake_ahead.gd:143, 171, 267, 314`):
1. `_next_ring` walks out to `_ring_last` (all 20 km / 541 stale squares) while the player stands still at `0.0 km/h`.
2. `idle(left)` calls `_dear(k)` during play, which calls `_build_piece()` without checking `city._fits(k, left)`.
3. `_finished(k)` calls `Baked.load_file(Baked.path_of(city, k))` synchronously on the main thread in the exact same frame `city._build_step(k)` just wrote and compressed the file, plus `city._unload(k, false)`.

Exact fix:
1. Add `"idle_rings": 6.0` to `STREAM` in `core/city.gd` (`0` = unlimited). In `BakeAhead._next_ring`, cap `_ring` to `mini(_ring_last, int(city.stream.get("idle_rings", 6.0)))` when `idle_rings > 0` (title screen and `--bake-title` remain full-map).
2. In `BakeAhead.idle(left)`, when `stage == "dear"`, check `_fresh(k)` and set `mine = k`, then only call `_build_piece()` if `city._fits(k, left)` passes.
3. In `BakeAhead._finished(k)`, verify `FileAccess.file_exists(Baked.path_of(city, k))` and `not city.cell_at(k).has("building")` instead of re-reading and decompressing the newly written `.res` via `Baked.load_file` on the same frame.
4. Check: update/add check in `tools/bake.gd` verifying idle bake stops at `idle_rings` around a stationary player and never exceeds frame ceiling.

---

## Item D: Bus Passenger 207 m/s Alighting Fling (mods/base/scripts/buses.gd)
Root cause (`mods/base/scripts/buses.gd:626-630`): Rider is held with `freeze_mode = FREEZE_MODE_KINEMATIC` and `freeze = true`. Setting `npc.freeze = false` and `npc.global_position = out` (~3.45 m away) in the same step makes Jolt compute a `3.45 / (1/60) = 207 m/s` kinematic sweep.

Exact fix in `buses.gd` `_alight`:
```gdscript
	npc.aboard = ""
	npc.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	npc.global_position = out
	var xf := Transform3D(npc.global_transform.basis, out)
	PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, xf)
	PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, Vector3.ZERO)
	PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_ANGULAR_VELOCITY, Vector3.ZERO)
	npc.freeze = false
	npc.linear_velocity = Vector3.ZERO
	npc.angular_velocity = Vector3.ZERO
```
Check: `python3 tools/check.py bus` passes cleanly across repeated runs with max alighting speed `< 6 m/s`, and fails with `--break=bus`.

---

## Item E: docs/people.md Job 1 -- Gunpoint Reactions (aimed_at), core/reactions.gd, and Shared pose
Critical join in existing code:
- `core/npc.gd:187` and `core/npc.gd:476` ALREADY declare `var pose := ""` and replicate `".:pose"` in `_net_extras()`.
- BUG TO MEND IN `core/npc.gd:708-715`: `_process` computes `wanted` from `guard`, `sitting`, `_umbrella_held`, and `drawn`, ignoring `self.pose`, and overwrites `figure.pose = wanted` every frame! Wire `if wanted == "" and pose != "" and not limp and not dead: wanted = pose` before setting `figure.pose`.
- In `core/figure.gd:500` (`pose_turns()`), look up `def.get("poses", {}).get(pose, {})` first, falling back to `poses.json` (`Mods.data("people")` `"poses"`) so `hands_up` (`{"upper_arm_l": [-2.75, 0.0, -0.18], "upper_arm_r": [-2.75, 0.0, 0.18], "forearm_l": -0.25, "forearm_r": -0.25}`) animates on host and guest without editing `person.glb`.

Files to build per `docs/people.md` Section 4 & Job 1:
1. `mods/base/people/poses.json`: `"poses"` dictionary with `"hands_up"`, `"cower"`, `"phone"`, `"film"`, `"kneel"`, `"talk"`, `"carry"`.
2. `mods/base/people/reactions.json`: `"aimed_at"` with `"within": 14`, `"sight": true`, `"after": 0.4`, `"again_after": 6`, and the 5 ordered answers (`draw`, `hands_up` with `secs: [6, 10]` and `then: "flee"`, `flee` with `calls: 8`, `word`, `back_off`).
3. `core/reactions.gd`: static `answer(event: String, facts: Dictionary, kind_table: Dictionary = {}) -> Dictionary` and `conditions_met(row: Dictionary, facts: Dictionary) -> bool`.
4. `core/npc.gd`: host poll twice a second for players on foot with a ranged weapon drawn (`armed()` and `weapon != ""` with `kind != "melee"`, sights up aiming or weapon raised), 12-degree cone, within `14 m`, clear static-body sight ray, after `0.4 s` hold -> `hands_up` state rung under `angry`/`scared` on P1 ladder, facing player, dropping to `then: "flee"` once aim leaves + `secs` expires; emit `person_reacted {entity, event, do, by, by_who}`.
5. `tools/aimed.gd` + `tools/sweep.json`: host + guest check with 5 deterministic NPCs, wall occlusion check, un-aimed gun check, release-to-flee check, guest `hands_up` sync within `1.0 s`, `CROWD_CAP` regression check, and `--aimed-break=blind` / `--aimed-break=first`.
