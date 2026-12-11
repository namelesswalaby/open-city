# Open City v0.595 — Verified Line-Exact Engine Fixes & Tap-to-Pin `[I]` Inspector

All five root causes below were verified directly against the line-numbered `v0.595` GDScript mirror (`.test/gd_mirror/`).

---

## 1. Fix `934.3 ms` Death/Respawn Freeze (`82 squares waiting` on 143 m Respawn)

### Root Cause (`core/city.gd:144, 1258-1275` & `core/player.gd:3186-3204`)
* Dying at `(197.8, -500.0)` and respawning at `(300.0, -600.0)` moves the player `143.0 m` in one frame.
* Because `143.0 m < TELEPORT` (`const TELEPORT := 250.0` at `core/city.gd:144`), `_track_movers(delta)` does **not** reset anchor velocity.
* Instead, line `1269` computes `step = 143.0 / 0.01667 = 8580 m/s` (`286 m/s` smoothed after `lerp`), causing `_shells()` (`core/city.gd:1315-1319`) to shrink `ahead_reach(v)` to `350 m` and shift the streaming disc centre `175 m` **past** the respawn point (`ahead_lead`). That unloads nearby built squares and queues `82` new squares at once.

### Surgical Change
1. **`core/city.gd` (after line `1254`):** Add an explicit anchor-reset method and tighten the implicit single-step jump guard in `_track_movers`:
   ```gdscript
   func note_teleport(who: Node3D) -> void:
   	if who == null:
   		return
   	_movers["p%d" % who.get_instance_id()] = {"at": who.global_position, "vel": Vector3.ZERO}
   ```
   In `_track_movers(delta)` (`core/city.gd:1266`), change the implicit jump check from `> TELEPORT` to:
   ```gdscript
   var jump_cap := TELEPORT if fault_teleport_lead else maxf(40.0, 140.0 * delta)
   if m.is_empty() or (at - (m["at"] as Vector3)).length() > jump_cap:
   	_movers[key] = {"at": at, "vel": Vector3.ZERO}
   	continue
   ```
2. **`core/player.gd` (`teleport(to)` at line `3203`):** Call `scene_now.city.note_teleport(self)` immediately after `global_position = to` and before `scene_now.city.refresh(false, false)`.
3. **`core/combat.gd` (line `802`):** On the host, after `p.teleport.rpc_id(peer, back_at)`, if `peer != 1` (remote guest), also reset host-side mover tracking once the guest position updates, and add a `140 m` respawn case to `tools/arrive.gd` (`--arrive-break=teleport` sets `fault_teleport_lead = true` and must FAIL).

---

## 2. Fix `LagRecorder.cause()` 1-Frame Physics Monitor Lag & `ads.gd` PNG Hitch

### Root Cause A (`core/lag_recorder.gd:139, 473, 684-709`)
* `LagRecorder` runs at `process_priority = -999` (first in `_process`). Godot updates `Performance.TIME_PHYSICS_PROCESS` at the **end** of the main-loop iteration, so `r["physics_ms"]` (`line 473`) always holds the **previous** render frame's physics time.
* On the `631.3 ms` hitch frame (`step_worst_scripts_ms = 614.0 ms`), `r["physics_ms"]` still read `~8 ms` from the prior calm frame, so `cause(r)` missed `physics > frame * 0.4` and blamed `draw calls 1227`. On the very next `91.6 ms` frame, `r["physics_ms"]` belatedly reported `615 ms`.
* Meanwhile, `_m` (`steps`, `step_scripts_ms`, `step_engine_ms`, `step_worst_ms`, `step_worst_scripts_ms`) is measured live on the exact hitch frame (`lines 214-218`).

### Root Cause B (`core/ads.gd:156-171, 342-364`)
* `ads.gd` checks all `frames` every `0.5 s` (`_tick = 0.5`) and calls `build(i)` -> `_show(i)` -> `texture_of(id)` (`Image.load_from_file` + `img.generate_mipmaps()` + `ImageTexture.create_from_image`) for every billboard that entered `seen_to` (`900 m`) during that half-second, decoding and mipmapping multiple PNGs in one frame.

### Surgical Change
1. **`core/lag_recorder.gd` (`cause(r)` lines `689-695`):** When `str(r.get("steps", "")) != ""` and not `break_steps`, compute live physics time from split-step columns:
   ```gdscript
   var physics := float(r.get("physics_ms", 0))
   var step_n := int(r.get("steps", 0)) if str(r.get("steps", "")) != "" and not break_steps else -1
   if step_n >= 0:
   	var sc_ms := step_n * float(r.get("step_scripts_ms", 0))
   	var en_ms := step_n * float(r.get("step_engine_ms", 0))
   	if sc_ms + en_ms > frame * 0.4:
   		if sc_ms >= en_ms:
   			bits.append("physics scripts (%.0f ms over %d steps, worst %.0f ms)" % [sc_ms, step_n, float(r.get("step_worst_scripts_ms", 0))])
   		else:
   			bits.append("physics engine (%.0f ms, %s bodies awake)" % [en_ms, r.get("bodies_awake", 0)])
   elif physics > frame * 0.4:
   	bits.append("physics (%.0f ms, %s bodies awake)" % [physics, r.get("bodies_awake", 0)])
   ```
   Also append `city.frame_log` into `r["doing"]` (when `doing` is empty and `city.frame_logged >= Engine.get_process_frames() - 1`) so any slow `city._work()` / `_free_one()` piece names itself directly in the hitch row.
2. **`core/ads.gd` (`_process` lines `349-358`):** Cap `build(i)` in `_process` to at most `2` already-cached frames or `1` uncached-texture frame per rendered frame (setting `_tick = 0.0` while more frames within `seen_to` remain unbuilt so they stream across consecutive frames without a multi-PNG hitch).

---

## 3. Fix `bus` Sweep Red — `207 m/s` Disembarking Passenger Launch

### Root Cause (`mods/base/scripts/buses.gd:567-641` & `core/npc.gd:494-502`)
* Riding NPCs are held with `freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC` and `freeze = true` (`core/npc.gd:501-502`).
* In `_alight` (`buses.gd:626-629`), setting `npc.freeze = false` before `npc.global_position = out` without syncing `PhysicsServer3D.body_set_state` moves the body `~3.45 m` from the cabin (`aboard_at`) to the kerb in a single `1/60 s` physics tick (`3.45 m / 0.01667 s = 207.0 m/s` Jolt kinematic velocity!).
* In addition, when all 7 `OUT_ALONG` offsets are occupied (`off_crowded`), `_out_place` (`line 615`) returns `first`, placing two alighting riders into overlapping capsules with no mutual collision exception.

### Surgical Change (`mods/base/scripts/buses.gd`)
1. **In `_out_place` (`lines 597-615`):** Test two lateral offsets (`[side, side + (-0.65 if side < 0.0 else 0.65)]`) across `OUT_ALONG` (`14` candidate spots) before falling back to `first + Vector3(0, 0, 0.75 * float(c.get("off_here", 0)))`.
2. **In `_alight` (`lines 625-639`):** Teleport the `RID` directly in `PhysicsServer3D` before unfreezing, and register mutual collision exceptions with any other riders alighting from the same bus during `ALIGHT_CLEAR`:
   ```gdscript
   var xf := Transform3D(Basis(Vector3.UP, npc.rotation.y), out)
   npc.aboard = ""
   npc.global_transform = xf
   PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, xf)
   PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, Vector3.ZERO)
   PhysicsServer3D.body_set_state(npc.get_rid(), PhysicsServer3D.BODY_STATE_ANGULAR_VELOCITY, Vector3.ZERO)
   npc.freeze = false
   npc.linear_velocity = Vector3.ZERO
   npc.angular_velocity = Vector3.ZERO
   for e: Array in _clear_later:
   	if is_same(e[1], v) and is_instance_valid(e[0]) and e[0] != npc:
   		npc.add_collision_exception_with(e[0])
   		_clear_later.append([npc, e[0], ALIGHT_CLEAR])
   ```

---

## 4. Fix `helland` Sweep Red — `15.2 m/s` Free-Fall Descent

### Root Cause (`core/vehicle.gd:323, 2501-2526` & `core/player.gd:816-819`)
* `15.2 m/s` is zero-lift free-fall from `~11.8 m` (`sqrt(2 * 9.8 * 11.8) = 15.21 m/s`) with `rotor_spin == 0.0`.
* Item `240` set `var engine_on := false` (`core/vehicle.gd:323`), and `core/player.gd:817` only auto-requests `engine_on = true` for scripted `auto_drive` when `throttle > 0.0`.
* Any airborne test or scripted pilot (`tools/heli_land.gd`) that enters or spawns in a helicopter off the ground and commands hover or descent (`throttle <= 0.0`) leaves `engine_on == false` and `rotor_spin == 0.0`, hitting `if rotor_spin <= 0.0: return` (`vehicle.gd:2519`) and dropping in free-fall. Even if `request_engine(true)` fires later, `spin_up = 2.5 s` lets an airborne helicopter fall for 2.5 seconds before full lift.

### Surgical Change
1. **`core/player.gd` (line `817`):** Under `if auto_drive != null:`, change `if throttle > 0.0` to:
   ```gdscript
   if (throttle > 0.0 or vehicle.leave_hold() > 0.0) and vehicle.fly.has("rotor") and not vehicle.engine_on and auto_engine and Time.get_ticks_msec() - _engine_asked > 500:
   ```
2. **`core/vehicle.gd` (`request_engine` line `2985` & `request_enter` line `2737`):**
   * If a driver enters a helicopter that is **already airborne** (`fly.has("rotor") and leave_hold() > 0.0`), set `engine_on = true` and `rotor_spin = 1.0` immediately (a parked helicopter on its skids has `leave_hold() == 0.0`, so grounded cold-start and `tools/heli_keys.gd` behave identically to today).

---

## 5. Evolve `core/person_card.gd` Into Tap-to-Pin Two-Layer `[I]` NPC Inspector

### Compatibility Invariants (`tools/card.gd`)
* Keep `person_card.target`, `person_card.card`, `person_card.hold`, and `person_card.fault` (`"key"`, `"wide"`).
* When `hold == true` (used by `tools/card.gd`), behave exactly as held look-target inspection so every existing check in `tools/card.gd` passes untouched.

### Tap-to-Pin & Layer 2 (`Tab`) Behaviour (`core/person_card.gd` + `mods/base/scripts/people.gd`)
1. **Pin toggle (`_unhandled_input` or edge trigger in `_physics_process`):**
   * When `fault != "key"` and `InputMap.has_action("who")` and `Input.is_action_just_pressed("who")` on foot:
     * Let `hit := _looked_at(me)`.
     * If `hit == null` or `is_same(hit, _pinned)`: clear `_pinned = null`, `_expanded = false`, `_put_away()`.
     * Else: `_pinned = hit`, `_expanded = false` (switches cleanly to the new NPC).
   * Auto-unpin when `_pinned == null`, `not is_instance_valid(_pinned)`, `me.global_position.distance_to(_pinned.global_position) > 45.0`, `me.vehicle != null`, `me.dead`, or `ui_cancel` (`Esc`) pressed while pinned (`get_viewport().set_input_as_handled()` so `Esc` closes the card before opening Options).
   * While `_pinned != null` (or `hold == true` with `target != null`), `Tab` (`InputEventKey` `KEY_TAB` pressed, non-echo, no menu open) toggles `_expanded = not _expanded`, and `1..4` (or `Left`/`Right`) switches tabs (`Bio`, `Health`, `Mind`, `Social`).
2. **Host-Formatted Dossier Payload (`mods/base/scripts/people.gd` `card_for`, line `525`):**
   * Keep raw `nerve`, `temper`, and `regard` floats strictly on the host (`docs/people.md` Section 7).
   * Add formatted word-only fields to `card_for(body, peer)`:
     * `"home_district"`: human district name of `d["home"]` (or `""` for non-residents).
     * `"doing"`: current activity words (`"Walking"`, `"At work"`, `"Heading home"`, `"Sitting"`, `"Fleeing"`, `"Fighting"`, `"Downed"`, or active break words).
     * `"state"`: physical condition pill words (`"Dead"`, `"Downed"`, `"Bleeding"`, `"Limping"`, `"Hurt"`, `"Healthy"`).
     * `"opinion"`: word tier for `body.regard.get(peer, 0.0)` / `cast` grudge (`"Hostile"`, `"Wary"`, `"Cold"`, `"Neutral"`, `"Friendly"`).
     * `"mood_bar"`: `[clampf((body.mood + 100.0) / 200.0, 0.0, 1.0), clampf((-Mood.line(body) + 100.0) / 200.0, 0.0, 1.0)]` plus `"thoughts"`: formatted active thought labels (`Mood` thought words, top 3 on Layer 1, full list on Layer 2 `Mind` tab).
     * `"schedule"`: formatted work hours + evening pastime words from `People.describe(who)` for Layer 2 `Bio` tab.
     * `"medical"`: existing Item `434` `BodyHealth.history_lines(...)` for Layer 2 `Health` tab (and top active wound on Layer 1).
