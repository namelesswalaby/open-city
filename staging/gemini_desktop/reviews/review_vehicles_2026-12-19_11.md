# Review 11 (2026-12-19): Vehicles (`core/vehicle.gd`)

*Gemini, use 6 (the antagonist), Round 11. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #5, vehicles: `core/vehicle.gd`, excluding `NOW.md` item `672`'s driverless bus `put_out_driver` and item `682`'s `_trip()` mass ratio).

**Question:** Outside `NOW.md` items `672` and `682`, where do `core/vehicle.gd` fire-engine dousing (`item 616`), upside-down roof fires (`item 606`), motorcycle crash ejection (`item 611`), and driver boarding (`request_enter`) fail in play?

**Read at `origin/main` (`dd727dcab`):**
- `core/vehicle.gd:1250-1620, 2037-2460, 2958-3260`
- `core/player.gd:3374-3398`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`_hose_step` (`item 616` fire engine) sets `to.y = 0.0` and performs zero line-of-sight raycast, extinguishing burning vehicles through solid brick buildings and 30 m highway bridges overhead** | `core/vehicle.gd:1508-1523` runs `_hose_step()` four times a second while `siren and fire == 0 and not wrecked` `[READ core/vehicle.gd:1510, 2153-2154]`. For every burning vehicle (`v.get("fire") == 1`), lines `1518-1521` compute `var to: Vector3 = v.global_position - front; to.y = 0.0; if to.length() <= reach and (to.length() < 0.5 or fwd.angle_to(to) <= half): v.douse()` `[READ core/vehicle.gd:1518-1521]`. Because `to.y` is zeroed unconditionally and no physics raycast checks for walls, floors, or bridge decks between `front` and `v`, the hose cone is an infinite vertical cylinder piercing every wall and floor! | Drive a fire engine with its siren on underneath a highway overpass, past The Branches' multi-story parking decks, or along the street outside an enclosed courtyard/garage: burning wrecks 25 meters overhead on the overpass or behind a solid concrete building wall instantly extinguish. | **shown** |
| 2 | **`request_enter()` allows boarding `wrecked`, `flooded`, and `fire == 1` burning vehicles as driver (and spawns a fresh living driver out of a sunken/wrecked autopilot car)** | Passenger boarding `request_ride()` explicitly refuses wrecked vehicles (`if ... or wrecked or not _may_board(who): return` `[READ core/vehicle.gd:3161-3164]`). By contrast, driver boarding `request_enter()` (`core/vehicle.gd:2958-2980`) checks only `if multiplayer.is_server() and driver_id == 0 and seat_of(Net.sender()) < 0:` and `_may_board` `[READ core/vehicle.gd:2960-2964]`—never testing `not wrecked`, `not flooded`, or `fire == 0`! Worse: if an autopilot car flooded in a river (`flooded = true` at `line 2149` leaves `autopilot == true`!) or wrecked without clearing `autopilot`, pressing `E` executes `if autopilot and ...: put_out_driver(Net.sender())` (`lines 2966-2967`), spawning a brand-new pedestrian out of a submerged or burnt-out hulk, and emits `"vehicle_stolen"` / `"police_car_stolen"` (`lines 2971-2974`) for sitting in a dead burnt-out shell! | Press `E` at a burnt-out (`fire == 2`) or burning (`fire == 1`) wreck or a flooded car in the river: you climb into the dead driver's seat (catching a stolen-car crime on a burnt shell, or watching a fresh pedestrian pop out of a sunken car). | **shown** |
| 3 | **`_throw_rider()` (`item 611` motorcycle crash) leaves passengers (`riders`) glued upright to a tumbling riderless bike and waits a network round-trip to clear `driver_id` on the host** | When a motorcycle crashes past `throw_from` (`9 m/s`), `core/vehicle.gd:1496-1505` `_throw_rider(dv)` fetches **only** `driver_id` (`main.players.get_node_or_null(str(driver_id))`) and calls `rider.knock_down.rpc_id(driver_id, v)` `[READ core/vehicle.gd:1498-1505]`. Two bugs follow: (a) Any passenger riding pillion in `riders` (`seat_of(peer) >= 0`) is never sent `knock_down` and never dropped via `drop_rider`, staying seated upright on the crashing riderless motorcycle; and (b) `_throw_rider` never calls `clear_driver()` on the host—it relies on the guest receiving `knock_down` (`core/player.gd:3378-3382`), calling `_use()`, and sending `request_exit.rpc_id(1)` back across the network! While that round-trip is in flight (or permanently until respawn if the guest died in the same frame, since `knock_down` returns early on `if ... or dead: return` at `core/player.gd:3379`!), `driver_id` stays non-zero on the host so `_balance()` (`core/vehicle.gd:2434`: `var manned := driver_id != 0 or autopilot`) keeps balancing the empty motorcycle upright! | Ride a two-seat motorcycle with a co-op passenger into a wall at 25 mph: the driver flies off over the handlebars while the passenger stays glued to the bike, and if the guest driver dies on impact or has high ping, the empty bike holds itself upright via `_balance()`. | **shown** |
| 4 | **`_roof_step()` (`item 606` rolled car fire) loses culprit attribution (`_fire_by == 0`) once the driver exits, and leaves stale `_fire_by` on already-wrecked cars** | `NOW.md:36` item `606` tests: *"roll a car onto its roof and get out: about 5 s later it catches fire, and it bursts 6 s after that."* Look at `core/vehicle.gd:1483-1489`: when the overturned car has not wrecked yet, line `1488` calls `hurt(health + 1.0, driver_id, {"roof": true})` `[READ core/vehicle.gd:1488]`. Because the player got out of the rolled car before the `5.0 s` timer expired, `driver_id` is **`0`** (`clear_driver()` erased it on exit, though `last_driver` / `_bumped_by` or `taken_by` saw who flipped it)! Consequently `_fire_by` is set to **`0`** (`line 1454`), so when `_burst()` explodes `6 s` later (`lines 1542-1565`) and kills bystanders or blows up police cruisers, `by` is `0`—zero crimes, zero heat, and `"Killed by something"` instead of `"you"`. Conversely, if the car was already `wrecked` while wet (`_wet > 0.3` prevented fire at `1451`) and later rolls/dries (`lines 1483-1486`), `_roof_step` sets `fire = 1` without updating `_fire_by` at all. | Flip a stolen car onto its roof in a crowd and hop out (`driver_id` becomes `0`): 11 seconds later the car explodes and kills five people around you while police stand watching and assign you zero stars. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1, 2, 3 & 4. `core/vehicle.gd` (bound `_hose_step` in `y` + line-of-sight ray, block `request_enter` on `wrecked`/`flooded`/`fire != 0`, eject all bike occupants + `clear_driver()` on host in `_throw_rider`, and remember `_last_driver` for `_roof_step`)

```diff
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -1481,11 +1481,13 @@ func _roof_step(delta: float) -> void:
 		return
 	_roof_for = 0.0
+	var culprit := driver_id if driver_id != 0 else int(get_meta("last_driver", 0))   # [NEW] blame the driver who rolled and exited it
 	if wrecked:                       # (a wreck that has not burned yet: alight now)
 		fire = 1
 		_burn_left = float(burn.get("time", 6.0))
+		_fire_by = culprit
 		_warn()
 	else:
-		hurt(health + 1.0, driver_id, {"roof": true})
+		hurt(health + 1.0, culprit, {"roof": true})
 	Hooks.emit("vehicle_roof_fire", {"vehicle": self})
@@ -1495,14 +1497,23 @@ static var bike_throw_break := OS.get_cmdline_user_args().has("--bikethrow-break
 func _throw_rider(dv: Vector3) -> void:
 	var main := get_tree().current_scene
-	var rider: Node = main.players.get_node_or_null(str(driver_id)) if main != null and main.get("players") != null else null
-	if rider == null or not rider.has_method("knock_down"):
+	if main == null or main.get("players") == null:
 		return
 	var k: Dictionary = Movement.conf()["knocked_down"]
 	var before := linear_velocity - dv
 	var v := Vector3(before.x, 0.0, before.z) * float(k["keep"]) + Vector3.UP * float(k["lift"])
-	rider.knock_down.rpc_id(driver_id, v)
-	Hooks.emit("rider_thrown", {"vehicle": self, "id": driver_id, "speed": dv.length()})
+	var thrown_ids: Array = [driver_id] + riders.filter(func(r): return int(r) > 0)   # [NEW] throw driver and any pillion passenger
+	if driver_id != 0:
+		Hooks.emit("vehicle_exited", {"vehicle": self, "driver": driver_id})
+		clear_driver()
+	for pid in thrown_ids:
+		if int(pid) <= 0:
+			continue
+		drop_rider(int(pid))
+		var p_node: Node = main.players.get_node_or_null(str(pid))
+		if p_node != null and p_node.has_method("knock_down"):
+			p_node.knock_down.rpc_id(int(pid), v)
+		Hooks.emit("rider_thrown", {"vehicle": self, "id": int(pid), "speed": dv.length()})
@@ -1512,13 +1523,19 @@ func _hose_step() -> void:
 	var front := global_position + fwd * body_size.z * 0.5
 	var reach := float(hose.get("reach", 8.0))
 	var half := deg_to_rad(float(hose.get("half_angle", 30.0)))
+	var space := get_world_3d().direct_space_state
 	for v in get_tree().get_nodes_in_group("vehicles"):
 		if v == self or v.get("fire") != 1:
 			continue
 		var to: Vector3 = v.global_position - front
+		if absf(to.y) > 4.0:                     # [NEW] do not douse cars on 25 m bridges overhead
+			continue
 		to.y = 0.0
 		if to.length() <= reach and (to.length() < 0.5 or fwd.angle_to(to) <= half):
+			var ray := PhysicsRayQueryParameters3D.create(front + Vector3.UP * 1.2, v.global_position + Vector3.UP * 0.8, 1, [get_rid(), v.get_rid()])
+			if not space.intersect_ray(ray).is_empty():   # [NEW] solid walls/decks block the hose stream
+				continue
 			v.douse()
 			Hooks.emit("vehicle_hosed", {"vehicle": v, "by": self})
@@ -2957,7 +2974,7 @@ func enter_kind(p: Vector3) -> String:
 @rpc("any_peer", "call_local", "reliable")
 func request_enter() -> void:
-	if multiplayer.is_server() and driver_id == 0 and seat_of(Net.sender()) < 0:
+	if multiplayer.is_server() and driver_id == 0 and seat_of(Net.sender()) < 0 and not wrecked and not flooded and fire == 0:   # [NEW]
 		if not _may_board(Net.sender()):
 			return
@@ -2966,6 +2983,7 @@ func request_enter() -> void:
 		if autopilot and bool(Rules.get_value("base:drivers_put_out", true)):
 			put_out_driver(Net.sender())
 		driver_id = Net.sender()
+		set_meta("last_driver", driver_id)       # [NEW]
```

*(Note: verify whether any existing test boards a `wrecked` vehicle via `request_enter`—recall `ambient.gd:140` mentions `"A wreck a player gets into is theirs, and stays"`; if boarding cold `fire == 2` wrecks is intentional, block only `fire == 1` burning cars in `request_enter` and clear `autopilot = false` whenever `wrecked` or `flooded` becomes `true` so `put_out_driver` never spawns a living pedestrian from a sunken/wrecked car!)*

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Running `godot --headless -- --carfire`, `--blaze`, and bike-throw / fire-engine checks on the Windows PC or the Mac.
