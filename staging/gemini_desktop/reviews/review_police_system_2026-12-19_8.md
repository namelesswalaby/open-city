# Review 8 (2026-12-19): The police system (`mods/base/scripts/police.gd`, ground pursuit, roadblocks, remounts, and shooting)

*Gemini, use 6 (the antagonist), Round 8. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #2, the police: `mods/base/scripts/police.gd`, complementing Round 4's helicopter audit with ground units, roadblocks, remounting, partner rescue, and vehicle gunfire).

**Question:** Outside the 4–6 star helicopter (`Round 4`), where do ground police pursuit, roadblocks, remounting, partner rescue, and gunfire break in real play?

**Read at `origin/main` (`dd727dcab`):**
- `mods/base/scripts/police.gd:390-690, 790-1620, 1720-2256`
- `core/npc.gd:930-962, 3190-3206, 3236-3342`
- `core/city.gd:384-387, 800-817`
- `core/main.gd:6200-6203`, `mods/base/scripts/ambient.gd:620-622`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **A wanted player sitting in any passenger seat (`riders`) is 100% immune to all police vehicle gunfire and all on-foot officer/NPC gunfire** | When a police cruiser shoots at a wanted player (`mods/base/scripts/police.gd:1396-1409`), `shoot_from` casts a ray from the cruiser to `p.global_position + Vector3.UP * (0.6 if p.in_car else 1.0)` and aborts on `if hit and hit.collider != p and hit.collider.get("driver_id") != p.peer_id: return false` `[READ mods/base/scripts/police.gd:1405]`. Identically, on-foot officers and armed NPCs (`core/npc.gd:3193-3201`) abort `_gunfight` on `if hit and hit.collider != who and (foe == 0 or hit.collider.get("driver_id") != foe): _no_view = 0.8; _next_strike = now + 0.2; return` `[READ core/npc.gd:3198-3201]`. When the wanted player rides in a **passenger** seat (`v.seat_of(peer) >= 0`, `v.driver_id != peer`, e.g., riding shotgun with a co-op driver, or sitting in a passenger seat of a parked car or bus), the ray hits the vehicle hull (`hit.collider == v`), sees `driver_id != peer`, treats the player's own vehicle as a solid wall, and never fires a shot. | At 3–7 stars, hop into a passenger seat (`riders`) of a friend's getaway car or a stopped car: every pursuing cruiser and every surrounding officer holds fire indefinitely, unable to shoot at you at all. | **shown** |
| 2 | **Roadblocks and ground unit spawns on river bridges, flyovers, and elevated highway decks spawn under the bridge on bare terrain or in the water** | `ambient.gd:621` places traffic on elevated decks via `city.road_height(a, b, spot.x, spot.z)` because `city.height()` knows only bare terrain `[READ mods/base/scripts/ambient.gd:26, 621]`. By contrast, `police.roadblock_place` (`mods/base/scripts/police.gd:1116`) and `put_roadblock` (`line 1146`) compute `main.ground(Vector3(at.x, 0.5, at.z))` `[READ mods/base/scripts/police.gd:1116, 1146]`, where `main.ground(v)` returns `Vector3(v.x, v.y + city.height(v.x, v.z), v.z)` `[READ core/city.gd:385-386, core/main.gd:6201-6202]`, and never test `city.water_depth_at`. Likewise, `_manage_units` spawns pursuing ground units (`line 1026`) at `main.ground(Vector3(at.x, 0.5, at.z))`—stripping the deck elevation `at.y` even when `_arrival_point` picked an elevated `corner_pos(a)`—while `city.road_points_near` (`core/city.gd:809-815`) places mid-segment points on `ground(...)` and scans every segment in `road_segments()` across the whole map instead of `road_segments_near` `[READ mods/base/scripts/police.gd:1026, core/city.gd:806-815]`. | Drive across a river bridge or elevated motorway flyover at 3–6 stars (`>= 12 m/s`): the roadblock's two cruisers and four dismounted officers spawn underneath the bridge—either drowning/flooding straight in the river below or standing trapped between underpass pillars while the road deck above is empty. | **shown** |
| 3 | **`_manage_units` calls `o.go_after(u["target"], 5.0)` every `0.5 s` on every crew member, preventing officers from ever helping a downed partner and re-aggroing downed officers** | Every `0.5 s`, `_manage_units` loops `for o in u["crew"]: o.hold_fire = not may_shoot(u["target"]); if not u.get("roadblock", false) or u.get("met", false): o.go_after(u["target"], 5.0)` `[READ mods/base/scripts/police.gd:940-944]`. Three bugs result: (a) Because every unit officer has `o.angry` pinned at `4.5..5.0 > 0.0`, `npc._call_helper()` (`core/npc.gd:3297`) skips every partner in the force (`if ... or o.angry > 0.0 ... or o._helping != null: continue` `[READ core/npc.gd:3297]`), so no pursuing officer ever kneels to bind a downed partner's wounds (`core/body_health.gd:20` dead feature for police). (b) Even if an un-aggroed officer began `_helping`, the next `0.5 s` `_manage_units` tick sets `o.angry = 5.0`, causing `_help_step` to abort immediately (`var over: bool = ... or angry > 0.0` `[READ core/npc.gd:3322]`). (c) `npc.go_after()` (`core/npc.gd:934-944`) checks `if dead or legless: return` without checking `or downed`, setting `angry = 5.0` back onto a `downed` officer who was just calmed in `_go_down()` (`core/npc.gd:3243`) and re-emitting `npc_angry` hooks on a crawling casualty. | Shoot an officer into the downed state beside his partner: instead of the documented partner rescue (`"their partner kneels by them"`), the partner ignores him, and if any officer ever starts kneeling, the `0.5 s` dispatch tick yanks them off their knees. | **shown** |
| 4 | **Driving `> remount_beyond` from a parked cruiser whose officers chased `>= 12 m` on foot wipes `u["crew"] = []` with `crew_in == 0`, destroying the unit and abandoning a healthy cruiser** | At `mods/base/scripts/police.gd:950-964`, when `car.global_position.distance_to(quarry.global_position) > float(response["remount_beyond"])`, `_manage_units` loops over `u["crew"]`: officers within `12.0 m` and `_able(o)` are freed and increment `u["crew_in"] += 1`, while officers `>= 12.0 m` away (or knocked/downed) are pushed to `strays` (`30 s` despawn), and line `961` **unconditionally sets `u["crew"] = []`** `[READ mods/base/scripts/police.gd:955-961]`. Whenever all dismounted officers have chased more than `12 m` from their cruiser's doors, `0` officers remount (`u["crew_in"] == 0`) while `u["crew"]` becomes empty; on the next `0.5 s` tick, line `902` (`if (u["crew_in"] == 0 or not car_ok) and u["crew"].is_empty():`) switches off `siren`, `beacons`, and `autopilot` and erases the unit `[READ mods/base/scripts/police.gd:902-909]`. | Let two officers chase you `15 m` away from their cruiser, then sprint or drive past `remount_beyond`: instead of running back to their car or staying on your tail as a unit, the cruiser goes dark and derelict in the lane and both officers become `30 s` strays. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1, 2, 3 & 4. `mods/base/scripts/police.gd` and `core/npc.gd`

```diff
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -938,9 +938,11 @@ func _manage_units(main: Node, strength: float) -> void:
 			stats["held_dead"] = int(stats.get("held_dead", 0)) + 1
 			continue
 		for o in u["crew"]:
 			o.hold_fire = not may_shoot(u["target"])
+			if o.downed or o._helping != null:       # [NEW] let downed officers stay calm and helpers finish binding wounds
+				continue
 			if not u.get("roadblock", false) or u.get("met", false):
 				o.go_after(u["target"], 5.0)
 			else:
 				o.scared = 0.0
@@ -952,13 +954,15 @@ func _manage_units(main: Node, strength: float) -> void:
 			if u.get("roadblock", false) and not u.get("met", false) and _now() - float(u.get("born", 0.0)) < float(response["roadblock"].get("lasts", 45.0)):
 				far = false
 			if far and not u["crew"].is_empty() and float(car.health) / _full_health(car) >= float(response["bail_at"]):
-				for o in u["crew"]:
-					if o.global_position.distance_to(car.global_position) < 12.0 and _able(o):
+				var near_car: Array = u["crew"].filter(func(o): return o.global_position.distance_to(car.global_position) < 12.0 and _able(o) and not o.downed)   # [NEW]
+				if not near_car.is_empty():
+					for o in u["crew"]:
+						if near_car.has(o):
+							o.queue_free()
+							u["crew_in"] += 1
+						else:
+							strays.append([o, _now() + 30.0])
+					u["crew"] = []
+					stats["remounts"] += 1
@@ -1023,7 +1027,7 @@ func _manage_units(main: Node, strength: float) -> void:
 		if toward.length() < 1.0:
 			continue
-		var xform := Transform3D(Basis.looking_at(-toward.normalized(), Vector3.UP), main.ground(Vector3(at.x, 0.5, at.z)))
+		var xform := Transform3D(Basis.looking_at(-toward.normalized(), Vector3.UP), Vector3(at.x, at.y + 0.5, at.z))   # [NEW] preserve deck/bridge elevation from road_points_near
@@ -1113,7 +1117,9 @@ func roadblock_place(main: Node, target: Vector3, vel: Vector3) -> Dictionary:
 			if along < near_m or along > far_m or absf(off.cross(dir)) > float(rb.get("on_road", 10.0)) or along >= best_along:
 				continue
-			var at3: Vector3 = main.ground(Vector3(pt.x, 0.5, pt.y))
+			var at3 := Vector3(pt.x, city.road_height(seg[0], seg[1], pt.x, pt.y) + 0.5, pt.y)   # [NEW] deck height on bridges/overpasses
+			if city.water_depth_at(at3) > 0.2:
+				continue
 			var blocked := false
@@ -1122,7 +1128,7 @@ func roadblock_place(main: Node, target: Vector3, vel: Vector3) -> Dictionary:
 			if blocked:
 				continue
 			best_along = along
-			best = {"at": at3, "along": way if way.dot(dir) > 0.0 else -way}
+			best = {"at": at3, "along": way if way.dot(dir) > 0.0 else -way, "a": seg[0], "b": seg[1]}
 	return best
@@ -1143,7 +1149,8 @@ func put_roadblock(main: Node, peer: int, target: Vector3, vel: Vector3, level:
 	for i in n:
 		var at: Vector3 = place["at"] + across * (float(i) - float(n - 1) * 0.5) * float(rb.get("gap", 4.6))
-		var xform := Transform3D(Basis.looking_at(across, Vector3.UP), main.ground(Vector3(at.x, 0.5, at.z)))
+		var y: float = main.city.road_height(place["a"], place["b"], at.x, at.z) + 0.5           # [NEW]
+		var xform := Transform3D(Basis.looking_at(across, Vector3.UP), Vector3(at.x, y, at.z))
@@ -1402,7 +1409,8 @@ func shoot_from(main: Node, car: Node3D, p: Node3D) -> bool:
 	var q := PhysicsRayQueryParameters3D.create(from, aim)
 	q.exclude = exclude
 	var hit := car.get_world_3d().direct_space_state.intersect_ray(q)
-	if hit and hit.collider != p and hit.collider.get("driver_id") != p.peer_id:
+	var in_hit_car: bool = hit and (hit.collider.get("driver_id") == p.peer_id or (hit.collider.has_method("seat_of") and hit.collider.seat_of(p.peer_id) >= 0))   # [NEW]
+	if hit and hit.collider != p and not in_hit_car:
 		return false
```

In `core/npc.gd`:
- Line `935` (`go_after`): guard `if dead or legless or downed: return` `# [NEW]`.
- Line `3198` (`_gunfight`): treat `hit.collider` as the target's vehicle when `hit.collider.get("driver_id") == foe or (hit.collider.has_method("seat_of") and hit.collider.seat_of(foe) >= 0)` `# [NEW]`.
- Line `3297` (`_call_helper`): allow an officer partner (`officer == true`) to help a downed officer when no other non-angry helper is within range (clearing `best.angry = 0.0` when `best._helping = self`).
- In `core/city.gd:809-814` (`road_points_near`), iterate `road_segments_near([pos], within + cell_size)` and lift `mid.y` with `road_height(seg[0], seg[1], flat.x, flat.y)`.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Headless `wanted`, `pursuit`, `police_ahead`, and `police_guns` runs after applying the diff (requires running Godot on the Windows PC or the Mac).
