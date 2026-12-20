# Review 4 (2026-12-19): `Windows 503` (`63400fb04`), the police helicopter from four stars

*Gemini, use 6 (the antagonist), Round 4. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`e360baf01`) or Godot's C++ source, `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 1 (`USE_6_review.md` §1: today's/yesterday's pushes on `origin/main`, picking the riskiest unreviewed gameplay commit and auditing it against its `DEVLOG.md` entry).

**Question:** Does `63400fb04` (`Windows 503`: a police helicopter from four stars) behave in real play as `DEVLOG.md:73794-73835` claims?

**Read at `origin/main` (`e360baf01`, after `git log origin/main -5 -- <file>` on each cited path):**
- `DEVLOG.md:73794-73835`, `NOW.md:66-67`
- `mods/base/scripts/police.gd:74-80, 173-185, 243-274, 524-690, 692-783, 832-843, 888-989, 1022-1032, 2028-2060`
- `mods/base/police/response.json:1-31`
- `tools/pursuit.gd:94-119, 291-365`
- `core/vehicle.gd:209-214, 345-353, 870-882, 974-978, 1014-1016, 1047-1067, 1431-1458, 2333-2337, 2727-2753, 2895-2981, 3084-3125`
- `core/figure.gd:707-732`, `core/car_sound.gd:53-56, 106-112, 231-235, 274-312, 421-489`, `core/footsteps.gd:61-67`
- `mods/base/vehicles/helicopter.json:1-146`, `mods/base/figures/helicopter.json:1-26`, `mods/base/car_sounds/helicopter.json:1-17`, `mods/base/movement/steps.json:4`, `art/helicopter.py:30-60`, and commit `6509cba1d` (`mods/base/models/police_helicopter.glb`)
- Godot C++ engine source: `core/math/basis.cpp:1031-1054` (`godotengine/godot` `master` `a3088fe`)

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **The helicopter faces 180° backwards: tail boom aimed at the player, nose searchlight shining backwards through its own belly, and retreats tail-first** | `DEVLOG.md:73803-73804` claims it *"turns to face them"* with *"a clear line from under its nose"*. Every Open City vehicle has its nose along **`+Z`**: `core/vehicle.gd:2336` (`var fwd := b.z`), `2747` (`ahead := Vector3(b.z.x, 0.0, b.z.z).normalized()`), `3087` (`fwd := Vector3(global_basis.z.x, 0.0, global_basis.z.z)`). On `base:helicopter`, pilot seat is `z = +1.25`, searchlight is `z = +2.2`, and tail boom/fin colliders sit at `z = -4.1` and `z = -6.2` `[READ mods/base/vehicles/helicopter.json:5, 37-49, 109-113]` (exported from Blender `-Y` `NOSE = -2.90` to `+Y` taillight `6.42` `[READ art/helicopter.py:32, 58]`). Ground police spawns and the level-7 carrier pass **`-toward.normalized()`** to `Basis.looking_at` `[READ mods/base/scripts/police.gd:1026, 2057]`. `_fly_air` instead sets `face = p.global_position - here` and calls `Basis.looking_at(face.normalized(), Vector3.UP)` with `use_model_front` omitted (`false`) `[READ mods/base/scripts/police.gd:762-766]`. In Godot's `core/math/basis.cpp:1031-1054` (`a3088fe`, lines `1037-1039`), `!p_use_model_front` sets `v_z = -p_target.normalized()`, pointing **`-global_basis.z` (the tail fin)** at the player and **`+global_basis.z` (the cockpit)** away. At night `_spot` at local `(0, -1.1, +2.2)` (`shadow_enabled = false` `[READ core/vehicle.gd:3106-3112]`) shines backwards through the hull; on `leaving`, `goal = here + (-v.global_basis.z) * 60.0 + Vector3.UP * 12.0` `[READ mods/base/scripts/police.gd:744]` flies **tail-first** straight over the player. `tools/pursuit.gd:318-321` never checks `heli.global_basis.z.dot(to_player)` `[READ tools/pursuit.gd:318-321]`. | Look up at 4–6 stars: the helicopter's tail rotor points at you, its beam originates from the far nose and cuts back through the fuselage, and when you lose heat it backs away tail-first. | **shown** |
| 2 | **`"behind": 25` never tracks behind the player's direction of travel (`move` is dead code, identically `Vector3.ZERO`)** | `DEVLOG.md:73803` claims it holds *"25 m behind the player (behind the way they move)"*. In `police._physics_process(delta)`, lines `616-619` compute `here = p.global_position` and **overwrite `_was_at[peer] = here` at line `619`** (storing smoothed horizontal velocity in `moving[peer]` at `624-625`), then call `_fly_air(main, delta)` at line `689` `[READ mods/base/scripts/police.gd:616-625, 689]`. Line `751` then reads `var move: Vector3 = p.global_position - (_was_at.get(peer, p.global_position) as Vector3)` `[READ mods/base/scripts/police.gd:751]`. Because `_was_at[peer]` already equals `p.global_position` in the same physics step (and any peer no longer in `heat` has `level_of == 0`, taking `if leaving:` at `739-749`), `move` is `Vector3.ZERO` (`move.length() == 0.0 <= 0.01`) on every frame. Line `753` always falls back to `(here - p.global_position).normalized()` `[READ mods/base/scripts/police.gd:753]`. `tools/pursuit.gd:299-317` stood `me` still (`Vector3.ZERO`) and only tested `flat < 80.0` `[READ tools/pursuit.gd:300, 314]`. | If `_air_step` spawns the helicopter `300 m` ahead of your car on a highway (`randf_range` bearing `[READ mods/base/scripts/police.gd:710-711]`), it parks `25 m` **in front** of your windshield instead of swinging behind your travel direction. | **shown** |
| 3 | **Severing `"rotor"` (`140` wear) or `"tail_rotor"` (`60` wear) leaves a bladeless fuselage levitating and chasing at `40 m/s`** | `DEVLOG.md:73812` claims *"Shot down, it is let go to fall as any wreck and burn."* `base:helicopter` has `health: 260` `[READ mods/base/vehicles/helicopter.json:10]`, while `mods/base/figures/helicopter.json:17-24` defines severable `"rotor"` (`"health": 140, "scale": 0.8`) and `"tail_rotor"` (`"health": 60, "scale": 0.4`) `[READ mods/base/figures/helicopter.json:17-24]`. In `vehicle.hurt()` calling `figure.hit_part()`, `wear[part]` adds raw `amount` while hull `health` subtracts `amount * scale` `[READ core/figure.gd:714-725, core/vehicle.gd:1438-1456]`. Dealing `140–150` raw rifle damage to `"rotor"` severs the blades (`lost = "rotor"`), detaches the rotor mesh `[READ core/vehicle.gd:974-978]`, and spins `_prop_speed` to `0` `[READ core/vehicle.gd:2898]`, while hull `health` still has `148–140 > 0` `[MODELED: 260 - 140 * 0.8 = 148.0; 260 - 150 * 0.8 = 140.0]`, leaving `wrecked == false`. Unlike physics flight (`_hover` drops when `has_lost("rotor")` `[READ core/vehicle.gd:2726, 2731]`), `police._air_step` (`701`) and `_fly_air` (`736`) only test `wrecked` / `flooded` `[READ mods/base/scripts/police.gd:701, 736]`, and `car_sound._running` / `hover_load` ignore `has_lost("rotor")` when `autopilot == true` `[READ core/car_sound.gd:232-234, 308-309]`. (`tools/pursuit.gd:355` passed `100000.0` untargeted damage `{}` `[READ tools/pursuit.gd:355]`.) | Shoot the main rotor or tail rotor off with an M4: the blades fly off as debris, yet the bare hull keeps roaring its engine, hovering at `45 m`, chasing at `40 m/s`, and pinning your stars. | **shown** |
| 4 | **Boarding the helicopter on a tower/hill (`request_enter`) traps the player in a frozen kinematic puppet until `queue_free()` deletes it with them aboard** | `_fly_air` moves straight through towers, bridges, and The Branches (`DEVLOG.md:73830`), and `base:helicopter` has `reserved_for == 0` and `driver_id == 0` (`autopilot == true`) `[READ mods/base/scripts/police.gd:716-718, core/vehicle.gd:2988]`. Pressing `E` within `4 m` (`reach_from` `[READ core/vehicle.gd:2936-2940]`) runs `request_enter()` `[READ core/vehicle.gd:2959-2980]`, which ejects a civilian pedestrian driver (`"looks": "base:pedestrian"` `[READ mods/base/vehicles/helicopter.json:112]`), sets `driver_id = Net.sender()`, and leaves **`freeze == true`** and **`autopilot == true`**. Unlike ground units (`car.driver_id == 0` `[READ mods/base/scripts/police.gd:900-908]`), `_air_step`, `_fly_air`, and `_air_sees` never check `v.driver_id == 0` or `v.riders` `[READ mods/base/scripts/police.gd:701, 736, 774]`, and line `747` calls `v.queue_free()` when `leaving` finishes regardless of occupants `[READ mods/base/scripts/police.gd:746-748]`. | Board a police helicopter clipping past a roof or The Branches: your flight keys do nothing while `_fly_air` drags you on rails, and `8 s` after heat clears `v.queue_free()` deletes the vehicle out from under your seated player. | **shown** |
| 5 | **`_air_sees` ignores masked crouched stealth (`Footsteps.masked_seen`), and mode-paused police (`paused`) freeze the helicopter in mid-air with its beam still tracking** | (a) `police.sees(p, peer)` scales ground sight (`70 m`) by `Footsteps.masked_seen(p)` (`0.6` when crouched in `"hood"`, `"mask"`, or `"balaclava"` `[READ mods/base/movement/steps.json:4, core/footsteps.gd:63-66]`) at line `542`, then passes unscaled `reach` to `_air_sees(peer, at, reach, skip, space)` at line `549` `[READ mods/base/scripts/police.gd:542, 549, 777]`, giving `140.0 m` sight instead of `84.0 m` `[MODELED: 70.0 * 2.0 * 0.6 = 84.0]`. (b) When a mode sets `"base:police": 0` (`paused == true`, verified for ground units in `tools/alive.gd:140-145`), `level_of(peer)` returns `0` `[READ mods/base/scripts/police.gd:266-267]`, `_manage_units` skips `_air_step` at `if level < 1: continue` `[READ mods/base/scripts/police.gd:973-975, 981]`, and line `606` returns before `_fly_air` at `689` `[READ mods/base/scripts/police.gd:597-606, 689]`. | Crouching masked under cover edges still gets spotted out to `140 m` by the helicopter; starting any police-pausing mode at 4–6 stars leaves the helicopter frozen motionless overhead with its spotlight still tracking you. | **shown** |
| 6 | **Approach beyond `75 m` is silent, `8` nearby cars mute the hovering helicopter at `51.5 m`, and today's `police_helicopter.glb` (`6509cba1d`) is unwired** | Answering `DEVLOG.md:73829-73832`'s `"Not checked"` items: `autopilot` is replicated in `NetBody` `[READ core/vehicle.gd:871]`, so `_show_air` spins the rotor on both host and guest `[READ core/vehicle.gd:2898-2910]` and `car_sound._running` reconstructs speed from `trail` while `freeze == true` `[READ core/car_sound.gd:232-234, 276-284]`. However, `car_sound` assigns voices only to the `VOICES := 8` nearest running vehicles within `NEAR := 75.0` m `[READ core/car_sound.gd:53-54, 428-438]`. Hovering at `height = 45, behind = 25` puts the helicopter **`51.48 m`** from the player `[MODELED: sqrt(25^2 + 45^2) = 51.48 m]`: silent from `300 m` down to `75 m`, and evicted/muted whenever the player's car + 4–6 pursuing police vehicles + 1–3 street cars sit closer than `51.5 m`. Meanwhile, commit `6509cba1d` landed `mods/base/models/police_helicopter.glb`, but `mods/base/police/response.json:23` still spawns `"base:helicopter"` (red `#c8392b` civilian `models/helicopter.glb`, pedestrian pilot) `[READ mods/base/police/response.json:23, mods/base/vehicles/helicopter.json:3, 112]`. | In a real level 4–6 street chase with 4–6 police units and traffic around your car, the red civilian helicopter overhead loses its audio voice and hangs silently over you. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1–5. `mods/base/scripts/police.gd` (nose-forward `+Z`, `-moving[peer]` tracking, rotor-loss downing, hijack/occupant release, masked sight, and `paused` fly-off)

```diff
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -546,7 +546,7 @@ func sees(p: Node3D, peer: int) -> bool:
 			if hit.is_empty() or _is_police(hit.collider):
 				return true
-	return _air_sees(peer, at, reach, skip, space)
+	return _air_sees(peer, at, reach * Footsteps.masked_seen(p), skip, space)
@@ -603,6 +603,7 @@ func _physics_process(delta: float) -> void:
 			for peer in heat:
 				_last_crime[peer] = _now()      # (back from the pause, they are not lost at once)
 		_drive(main, delta)
+		_fly_air(main, delta)
 		return
@@ -698,7 +699,13 @@ func _air_step(main: Node, peer: int, whom: Node3D, level: int) -> void:
 	if a != null and not is_instance_valid(a["node"]):
 		air.erase(peer)
 		a = null
-	if a != null and (a["node"].wrecked or a["node"].flooded):
+	if a != null and int(a["node"].driver_id) != 0:      # [NEW] taken by a player: release to real flight
+		a["node"].searchlight_follow = null
+		a["node"].autopilot = false
+		a["node"].freeze = false
+		air.erase(peer)
+		return
+	if a != null and _air_crippled(a["node"]):           # [NEW] wrecked, flooded, or rotor/tail_rotor shot off
 		a["node"].searchlight_follow = null
 		a["node"].freeze = false             # shot down: it falls as any wreck does, and burns
 		a["node"].autopilot = false
@@ -712,6 +719,7 @@ func _air_step(main: Node, peer: int, whom: Node3D, level: int) -> void:
 		if node == null:
 			return
 		node.set_meta("police_unit", true)
+		node.reserved_for = -1               # [NEW] unboardable while police-flown (or omit if mid-air hijack is desired)
 		node.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
 		node.freeze = true                   # flown by this script, not by its rotor
 		node.autopilot = true                # (its lights and searchlight count it as flown)
@@ -723,6 +731,11 @@ func _air_step(main: Node, peer: int, whom: Node3D, level: int) -> void:
 		a["leaving"] = not wanted
 
 
+func _air_crippled(v: Node) -> bool:         # [NEW]
+	return bool(v.wrecked) or bool(v.flooded) or (v.has_method("has_lost") and (v.has_lost("rotor") or v.has_lost("tail_rotor")))
+
+
 ## Item 623, every frame: each helicopter flies towards its place over its player (behind them as
 ## they move, at "height"), at up to "speed", turning to face them; one leaving climbs and flies
 ## on, and is taken away once it has been out of every player's view for a while ("gone_after").
@@ -733,22 +746,23 @@ func _fly_air(main: Node, delta: float) -> void:
 	for peer in air.keys():
 		var a: Dictionary = air[peer]
 		var v = a["node"]
-		if not is_instance_valid(v) or v.wrecked:
+		if not is_instance_valid(v) or _air_crippled(v) or int(v.driver_id) != 0:
 			continue                         # (the half-second step lets a wreck fall)
 		var p: Node3D = main.players.get_node_or_null(str(peer))
 		var leaving: bool = a["leaving"] or p == null or level_of(int(peer)) < int(conf.get("from_level", 4))
 		var here: Vector3 = v.global_position
 		var goal: Vector3
 		if leaving:
 			v.searchlight_follow = null
-			goal = here + (-v.global_basis.z) * 60.0 + Vector3.UP * 12.0
+			goal = here + v.global_basis.z * 60.0 + Vector3.UP * 12.0
 			a["gone_at"] = float(a["gone_at"]) + delta if not watched(main, v) else 0.0
-			if float(a["gone_at"]) > float(conf.get("gone_after", 8.0)) or here.distance_to(p.global_position if p != null else here) > float(conf.get("arrive_from", 300.0)) * 2.0:
+			var occupied: bool = int(v.driver_id) != 0 or Array(v.riders).any(func(r): return int(r) != 0)   # [NEW]
+			if not occupied and (float(a["gone_at"]) > float(conf.get("gone_after", 8.0)) or (p != null and here.distance_to(p.global_position) > float(conf.get("arrive_from", 300.0)) * 2.0)):
 				v.queue_free()
 				air.erase(peer)
 				continue
 		else:
-			var move: Vector3 = p.global_position - (_was_at.get(peer, p.global_position) as Vector3)
+			var move: Vector3 = moving.get(peer, Vector3.ZERO) as Vector3
 			move.y = 0.0
-			var back: Vector3 = -move.normalized() if move.length() > 0.01 else (here - p.global_position).normalized()
+			var back: Vector3 = -move.normalized() if move.length() > 0.5 else (here - p.global_position).normalized()
 			back.y = 0.0
 			back = back.normalized() if back.length() > 0.01 else Vector3.BACK
 			goal = p.global_position + back * float(conf.get("behind", 25.0))
@@ -763,7 +777,7 @@ func _fly_air(main: Node, delta: float) -> void:
 		face.y = 0.0
 		var basis: Basis = v.global_basis
 		if face.length() > 1.0:
-			var want := Basis.looking_at(face.normalized(), Vector3.UP)
+			var want := Basis.looking_at(face.normalized(), Vector3.UP, true)
 			basis = Basis(basis.get_rotation_quaternion().slerp(want.get_rotation_quaternion(), clampf(delta * 1.5, 0.0, 1.0)))
 		v.global_transform = Transform3D(basis, here + step)
 
@@ -771,7 +785,7 @@ func _fly_air(main: Node, delta: float) -> void:
 ## Whether player `peer`'s helicopter (item 623) has a clear line to `at` within its reach.
 func _air_sees(peer: int, at: Vector3, reach: float, skip: Array, space) -> bool:
 	var a = air.get(peer)
-	if a == null or not is_instance_valid(a["node"]) or a["node"].wrecked or a["leaving"]:
+	if a == null or not is_instance_valid(a["node"]) or _air_crippled(a["node"]) or a["leaving"]:
 		return false
```

### 3 & 6. `core/car_sound.gd`, `mods/base/vehicles/police_helicopter.json` `[NEW]`, `mods/base/figures/police_helicopter.json` `[NEW]`, and `tools/pursuit.gd`

- **Rotor-severed audio stop + airborne audibility (`core/car_sound.gd`):** In `_running(car)` (`core/car_sound.gd:231-235`), return `false` when `car.get("fly") is Dictionary and (car.get("fly") as Dictionary).has("rotor") and car.has_method("has_lost") and car.has_lost("rotor")`; in voice selection (`core/car_sound.gd:54, 109, 430-433`), give rotorcraft a wider audible range (`AIR_NEAR := 160.0` `# [NEW]`, matching `SIREN_FAR := 160.0` at line `324`) or bias active `fly.has("rotor")` distance in `near` so 8 ground cars do not hard-mute an aircraft `51.5 m` overhead.
- **Wire `police_helicopter.glb`:** Add `mods/base/figures/police_helicopter.json` `[NEW]` (`"model": "models/police_helicopter.glb"`, `"rotor"` / `"tail_rotor"` parts matching `police_helicopter.py`'s part names) and `mods/base/vehicles/police_helicopter.json` `[NEW]` (`"looks": "base:officer"`, navy/white palette, `"figure": "base:police_helicopter"`), then point `mods/base/police/response.json:23` `"air.vehicle"` to `"base:police_helicopter"`.
- **Tighten `tools/pursuit.gd` `_air()` so none of Findings 1–3 can regress:**
  1. Assert `heli.global_basis.z.dot((me.global_position - heli.global_position).normalized()) > 0.7` (nose `+Z` faces the player, not `-Z`).
  2. Drive `_driving = true` along `_line` at `20 m/s` for `4 s` and assert `(heli.global_position - me.global_position).dot(_dir) < -10.0` (holds behind the direction of travel, not in front).
  3. On a fresh helicopter, call `heli.hurt(145.0, 1, {"part": "rotor"})` and assert `heli.has_lost("rotor")`, `not heli.wrecked`, and `not heli.freeze` within `0.6 s` (falls when its rotor is shot off).

## What Was Not Checked

- **In-game night beam and building clipping (`[UNCHECKED]`):** Did not run Godot to visually inspect the SpotLight3D cone energy (`14`, `11°`, `shadow_enabled = false`) on wet roads at night, nor tower/terrain clipping at The Branches (`goal.y` samples only `main.ground(goal).y` and `p.global_position.y`, ignoring block roofs and arches between `here` and `goal`).
- **`police_helicopter.glb` node hierarchy (`[UNCHECKED]`):** Did not run `tools/model_holes.py` or a Blender/Godot import check on `6509cba1d`'s `mods/base/models/police_helicopter.glb` to verify its exact part pivots (`rotor`, `tail_rotor`, searchlight pod) before wiring `mods/base/figures/police_helicopter.json` `[NEW]`.
