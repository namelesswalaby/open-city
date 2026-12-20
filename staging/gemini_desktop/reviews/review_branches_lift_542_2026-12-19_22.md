# Antagonistic Review — Round 22 (Kind 1: `Windows 542` & `Windows 547` Branches East 1 Lift, Service Calls, Visit Mode & Garage Signage vs. `DEVLOG.md`)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and scenes at `main` (`a86c8db96f40a20146e1e93e5bab609ff630b059`), `[MODELED]` with explicit arithmetic, or tagged `[UNCHECKED]` where runtime or GPU rendering verification is required.*

## Single Review Question

Do the Branches East 1 vertical-access, lift-call, visit-walkthrough, and garage-signage changes landed in `Windows 542` and `Windows 547` (`DEVLOG.md:74734-74748, 74819-74835`; `mods/base/sets/branches_trail_lift.gd`, `mods/base/sets/branches_lift.gd`, `mods/base/scripts/branches_service.gd`, `tools/branches_visit.gd`, `mods/base/sets/branches_garage.gd`, `mods/base/sets/branches_access_faces.tscn`) hold up under multiplayer dispatch, non-trail shaft doors, `--visit --solo` cab geometry, and retro/night rendering?

## Summary Verdict

Four newly verified defects (`3` P1, `1` P2; `4` `shown`, `0` `guess`), none queued in `NOW.md`:

1. **`R22-1` (P1, `shown`) — `branches_service.gd` exposes an unthrottled `"any_peer"` RPC + unbounded `branches_calls` dictionary, dispatches against `lift.now()` while `_physics_process` renders a lagged `_ride_time`, lets dead player corpses lock out lift calls while ignoring all `32` Branches crowd NPCs, and introduces British `"Lift"` HUD strings contrary to `NOW.md:323` item `601`.**
2. **`R22-2` (P1, `shown`) — Only `TrailLift` enforces the `0.025 m` sill-height interlock and `gap > 0.9` door-collision lock tested by `tools/branches_trail.gd:230-232`; all `12` other Branches lifts (`branches_lift.gd` via `core/blocks/lift.gd:_place`) disable landing-door collision at `open > 0.5` (`63 cm` gap) with zero sill check against `car.global_position.y`.**
3. **`R22-3` (P1, `shown`) — `tools/branches_visit.gd:_inside()` hardcodes a `-0.36 m` X-inset that shrinks East 1 `TrailLift`'s `1.5 m`-deep cab to a `+-0.39 m` zone (`5 cm` past the player capsule against the rear wall), treating the entire front half of the cab as outside and canceling rides during door close.**
4. **`R22-4` (P2, `shown`) — East 1's `27` unshaded `StandardMaterial3D` garage sign plates (`branches_garage.gd:122-130`) and `23` custom-shader SVG blades (`branches_access_faces.tscn:16-18`) omit `Look.with_snap()` (`oc_snap`) and `oc_night`, glowing at full daylight brightness at night and floating unsnapped over retro geometry.**

## Detailed Findings

### `R22-1` (P1, `shown`) — Unthrottled `branches_service.request` RPC, `_ride_time` vs. `lift.now()` Dispatch Split, Dead/Below-Cab/NPC Occupant Misclassification, and `"Lift"` HUD Strings

- **Evidence:**
  - `[READ mods/base/scripts/branches_service.gd:26-55]` `request(key: String, level: int)` is `@rpc("any_peer", "call_local", "reliable")` with zero `Net.guest_may` or per-peer cooldown. Every accepted call duplicates `Net.shared.get("branches_calls", {})`, writes `plans[key] = ...` (keyed by `"%d,%d,%d"` decimeter world coordinates `[READ mods/base/sets/branches_lift.gd:95-97]`, never pruned across the session), and broadcasts the entire dictionary to every peer via `Net.share("branches_calls", plans)` plus reliable `_notice.rpc_id(id, ...)`.
  - `[READ mods/base/sets/branches_lift.gd:79-91]` Each machine steps `_ride_time` toward `t = now()` by at most `1.5 * delta` (`+0.5 s` catch-up per real second) whenever `absf(t - _ride_time) < dwell` (`6.0 s` on `TrailLift` and `PairedLifts` `[READ mods/base/sets/branches_trail_access.tscn:28]`, `[READ mods/base/sets/branches_tower_lifts.tscn:15]`, `8.0 s` default `[READ core/blocks/lift.gd:20]`), and calls `serve(_ride_time, plan)`. Yet `branches_service.gd:41, 44, 52` computes `t = lift.now()` and `lift.dispatch(level, t, ...)`. `[MODELED]` After a `2.5 s` block-streaming hitch (`< 6.0 s` `dwell`), `_ride_time` lags `lift.now()` for `5.0` real seconds; a call placed during that window schedules `plan.start` and `plan.arrival` on `lift.now()`, so `serve(_ride_time, plan)` (`[READ mods/base/sets/branches_lift.gd:132]`: `t < plan.start`) keeps running the old timetable past the host's departure time and then snaps into the smoothstep mid-run.
  - `[READ mods/base/scripts/branches_service.gd:33, 47-51]` Line `33` excludes dead callers (`main.combat.is_dead(id)`), whereas the cab-occupancy loop (`lines 47-51`) iterates `for passenger in main.players.get_children():` without checking `passenger.dead` or `main.combat.is_dead(int(passenger.peer_id))`, tests `absf(at.y) < 1.5` instead of `at.y >= -0.15 and at.y < lift.car_size.y`, and never checks `Npc` bodies (`32` Branches crowd walkers `[READ tools/branches_crowd.gd:1-30]`). `[MODELED]` A dead player lying on the cab floor blocks every external call with `"Lift occupied"`; a living player (`at.y` measured at feet/origin) standing on the landing directly below a descending cab within `1.5 m` of `car.position.y` falsely triggers `"Lift occupied"`; a jumping passenger near the top of a `2.4–2.5 m` cab (`at.y >= 1.5 m`) is missed; and any Branches NPC riding the cab has the car yanked away mid-trip.
  - `[READ mods/base/scripts/branches_service.gd:17, 45, 50, 54]` & `[READ NOW.md:323]` Item `601` explicitly specifies `"lift" is an elevator` for player-visible prompts and toasts, yet `Windows 547` shipped `"Call lift"`, `"Lift on its way"`, `"Lift busy"`, `"Lift occupied"`, and `"Lift called"`.
- **Minimal Fix (`mods/base/scripts/branches_service.gd` & `mods/base/sets/branches_lift.gd`):**
  ```gdscript
  # mods/base/scripts/branches_service.gd
  var _next_ask: Dictionary = {} # [NEW] peer_id mapped to msec

  # Inside offers_for():
  		out.append({"verb":"call_lift","label":"Call elevator","at":d.body.global_position,

  # Inside request(key: String, level: int):
  	var now_ms := Time.get_ticks_msec() # [NEW]
  	if now_ms < int(_next_ask.get(id, 0)): # [NEW]
  		return
  	_next_ask[id] = now_ms + 350 # [NEW]
  ...
  		for passenger in main.players.get_children():
  			if passenger.get("dead") or main.combat.is_dead(int(passenger.peer_id)): # [NEW]
  				continue
  			var at: Vector3 = lift.car.to_local(passenger.global_position)
  			if absf(at.x) < lift.car_size.x * 0.5 and absf(at.z) < lift.car_size.z * 0.5 and at.y >= -0.2 and at.y < lift.car_size.y:
  				_notice.rpc_id(id, "Elevator occupied · following regular stops")
  				return
  		for npc in get_tree().get_nodes_in_group("npcs"): # [NEW]
  			if not is_instance_valid(npc) or npc.get("dead"):
  				continue
  			var nat: Vector3 = lift.car.to_local((npc as Node3D).global_position)
  			if absf(nat.x) < lift.car_size.x * 0.5 and absf(nat.z) < lift.car_size.z * 0.5 and nat.y >= -0.2 and nat.y < lift.car_size.y:
  				_notice.rpc_id(id, "Elevator occupied · following regular stops")
  				return
  ```
  *(Update lines `45` and `54` to `"Elevator on its way"`, `"Elevator busy · call again shortly"`, and `"Elevator called · arriving in %d s"`, and evaluate `t = lift._ride_time` on single-player/host or expose `clock_time()` `# [NEW]` so dispatch and local `serve()` stay aligned.)*

### `R22-2` (P1, `shown`) — Twelve Non-Trail Branches Lifts Lack `TrailLift`'s Sill Interlock and Unlock Shaft Doors at `open > 0.5`

- **Evidence:**
  - `[READ tools/branches_trail.gd:225-233]` The East 1 check enforces that whenever `d.shape.disabled` is `true`, `absf(lift.car.global_position.y - DECKS[d.level]) <= 0.035`.
  - `[READ mods/base/sets/branches_trail_lift.gd:65-71]` `TrailLift._sync_leaves()` satisfies that invariant by clamping `d.leaf.position.z = 0.0` whenever `absf(car.global_position.y - d.body.global_position.y) > 0.025` and setting `d.shape.disabled = gap > 0.9` (matching `dock()`'s `fraction > 0.90` `[READ mods/base/sets/branches_lift.gd:75]`).
  - `[READ mods/base/sets/branches_lift.gd:131-135]` & `[READ core/blocks/lift.gd:132-139]` Every other Branches lift (`8` `through_car` estate lifts in `branches_north.tscn:301-448` and `branches_south.tscn:137-284`, `2` 13-floor `hall` tower lifts in `branches_tower_lifts.tscn:9-32`, and `2` lifts in `branches_lifts.tscn:12-21`) runs `branches_lift.gd` directly without `branches_trail_lift.gd`. In `serve()`, both `t < plan.start` and `t >= plan.arrival` call `core/blocks/lift.gd:_place()`, which disables `d["shape"]` at `open > 0.5` (`63 cm` opening on a `1.2 m` leaf, `0.5 s` after arrival and up to `0.5 s` before departure) with **no** check on `absf(car.position.y - d.body.position.y)`. When `branches_calls` shifts phase or `_ride_time` snaps across `>= dwell` (`[READ mods/base/sets/branches_lift.gd:82-84]`), `d.shape.disabled` relies solely on `open_at(t)` before `AnimatableBody3D`'s physics transform syncs.
- **Minimal Fix (`mods/base/sets/branches_lift.gd`):**
  Override `_place(t: float)` in `mods/base/sets/branches_lift.gd` so all Branches lifts share the sill interlock and `> 0.9` threshold:
  ```gdscript
  func _place(t: float) -> void: # [NEW]
  	super._place(t)
  	for d: Dictionary in doors:
  		if not doors_stuck_open and absf(car.position.y - d.body.position.y) > 0.025:
  			(d.leaf as Node3D).position.z = 0.0
  		var gap: float = (d.leaf as Node3D).position.z / maxf(door_width * 1.05, 0.01)
  		(d.shape as CollisionShape3D).disabled = doors_stuck_open or gap > 0.9
  ```

### `R22-3` (P1, `shown`) — `tools/branches_visit.gd:_inside()` Hardcodes `-0.36 m` X-Margin, Shrinking East 1 `TrailLift` to a `+-0.39 m` Sliver and Aborting Rides

- **Evidence:**
  - `[READ tools/branches_visit.gd:131-134]` `_inside()` returns `absf(p.x) < cab.car_size.x * 0.5 - 0.36 and absf(p.z) < cab.car_size.z * 0.5 and absf(p.y) < 0.25`.
  - `[READ mods/base/sets/branches_trail_access.tscn:23-24]` `TrailLift` has `car_size = Vector3(1.5, 2.4, 1.98)` and `door_x = -0.86` (whereas standard tower/station cars use `car_size.x = 2.4 m` `[READ core/blocks/lift.gd:24]`).
  - `[MODELED]` On `TrailLift`, `cab.car_size.x * 0.5 - 0.36 = 0.75 - 0.36 = 0.39 m`. The rear wall collision box sits at `x = +0.72` with thickness `0.06` (`inner face = +0.69 m` `[READ mods/base/sets/branches_lift.gd:35]`), so a player capsule (`0.35 m` radius) pressed flat against the rear wall has center `p.x <= +0.34 m`, leaving only `5 cm` to `+0.39 m`, while the entire front half of the interior floor (`p.x` from `-0.75 m` to `-0.39 m`) evaluates `_inside() == false`.
  - `[READ tools/branches_visit.gd:223, 296, 337-343]` While `p.x <= -0.39 m` inside `TrailLift`, `hint.text` stays locked on `"Step inside"` (`:343`), `Up`/`Down`/`Enter` floor selection is dropped (`:223`), and if a rider selects a floor from the back wall and steps `6 cm` forward (`p.x = -0.40 m`, still `46 cm` behind the `-0.86 m` landing door) or hops (`p.y >= 0.25 m`) during the `1.0 s` door close, line `296` (`if riding and not _inside(): target = level; riding = false`) cancels the ride.
- **Minimal Fix (`tools/branches_visit.gd:131-134`):**
  Test asymmetric doorway clearance on the open side(s) of the cab rather than subtracting `0.36 m` from both walls in a `1.5 m` cab, and allow full standing/hop headroom inside the cab:
  ```gdscript
  func _inside() -> bool:
  	var p: Vector3 = cab.car.to_local(player.global_position)
  	var half_x: float = cab.car_size.x * 0.5
  	var sill_margin := minf(0.22, cab.car_size.x * 0.15) # [NEW]
  	var max_x: float = half_x - (sill_margin if cab.through_car else 0.04) # [NEW]
  	var min_x: float = -half_x + sill_margin # [NEW]
  	return p.x > min_x and p.x < max_x and absf(p.z) < cab.car_size.z * 0.5 - 0.04 and p.y > -0.25 and p.y < cab.car_size.y - 0.3
  ```

### `R22-4` (P2, `shown`) — East 1 Garage Plates and SVG Trail Blades Bypass `Look.with_snap()` and `oc_night`

- **Evidence:**
  - `[READ mods/base/sets/branches_garage.gd:122-130]` `_ink()` creates `27` MultiMesh quads (`Height`, `Level0`, `Level1`, `Van`) with `StandardMaterial3D` and `BaseMaterial3D.SHADING_MODE_UNSHADED`.
  - `[READ mods/base/sets/branches_access_faces.tscn:16-18]` The `23` streamed SVG directional blades use `shader_type spatial; render_mode unshaded; ...` with neither `Look.with_snap()` (`//@snap` `[READ core/look.gd:26-39, 236-242]`) nor `global uniform float oc_night` (`[READ core/look.gd:252-254]`).
  - `[MODELED]` When retro vertex snapping (`oc_snap > 0`) is active, surrounding converted `GarageFinish` walls and columns (`BlockScene.pieces_more` calling `Look.convert` `[READ core/block_scene.gd:253]`) snap vertices to the retro screen grid while all `50` sign quads glide at floating-point clip coordinates, causing Z-fighting and edge shear; at night (`oc_night = 1`), unshaded sign backgrounds stay at `100%` daylight brightness instead of matching interior SpotLight/OmniLight exposure.
- **Minimal Fix (`mods/base/sets/branches_garage.gd` & `mods/base/sets/branches_access_faces.tscn`):**
  Route `_ink()` and `branches_access_faces.tscn`'s `type` shader through a snapped `ShaderMaterial` built via `Look.with_snap(...)` with `mix(1.0, 0.72, clamp(oc_night, 0.0, 1.0))` luminance scaling (keeping `tools/branches_trail.gd:56-68`'s `ShaderMaterial` + `shader_parameter/ink` check intact; update `tools/branches_trail.gd:116-118` so it inspects either `StandardMaterial3D` or `ShaderMaterial` `ink` texture aspect without loosening the `0.01` aspect tolerance).

## What Was Not Checked

- `[UNCHECKED]` Headless vs. Vulkan rasterization of the `19` `.svg` textures across mip levels at steep grazing angles inside the East 1 parking aisles (`Godot` was not run per Rule 6).
- `[UNCHECKED]` Live two-process host+guest latency feel when calling `TrailLift` across a `150 ms` simulated link (`--lag=150`).
