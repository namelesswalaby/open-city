# Antagonistic Code Review — Round 16: Metro, Trains, Buses & Aboard (`core/trains.gd`, `core/aboard.gd`, `mods/base/scripts/buses.gd`)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`f87cb722f`), `[MODELED]` from deterministic state transitions, or marked `[UNCHECKED]` where two-peer runtime verification is required.*

**Single Question Audited (`USE_6_review.md` §3 — Second-Level Core Subsystem Audit):** How do metro trains, city buses, and the `Aboard` carrier coordinate frame fail under multiplayer host-guest distance separation, track-obstruction clearing, player bus theft, and elevated stops?

## Findings (Ordered Worst First)

### R16-1 (P0, `shown`): Host train cars (`shown[key]`) and passengers (`riders[key]`) only exist within `450 m` of the host's own player (`peer 1`), breaking every guest riding a train `> 450 m` away
- **Evidence:**
  - In `core/trains.gd:630-669`, `_physics_process` computes `var me: Node3D = main.local_player()`, `var eye := me.global_position`, and only instantiates `shown[key] = _make_train(line, n)` and `riders[key] = _make_riders(...)` when `place.distance_to(eye) < reach` (`450 m` + half train length, or `tunnel_reach` when `me` is above ground) `[READ core/trains.gd:630-663]`.
  - When `multiplayer.is_server()` is `true` and a remote guest (`peer != 1`) approaches or boards a metro train more than `450 m` from `peer 1` (or inside a tunnel while `peer 1` is flying/walking above ground beyond `tunnel_reach`):
    1. The guest's client spawns its own local `Train_<line>_<n>_<k>` (`main.local_player()` on the guest is the guest) and replicates `p.aboard = "Train_<line>_<n>_<k>"` and `p.aboard_at` to the host `[READ core/trains.gd:630, 651-652]`, `[READ core/aboard.gd:235-248]`.
    2. On the **host**, `shown.has(key)` is **`false`** (`Train_<line>_<n>_<k>` does not exist in the host's scene tree!). `Aboard.find(p.get_tree(), name_now)` returns **`null`** (`core/aboard.gd:240-241`), leaving the guest's `global_position` on the host frozen at stale world coordinates instead of moving with the train `[READ core/aboard.gd:235-248]`, `[MODELED]`.
    3. The guest sees **zero** NPC train riders (`riders[key]` is only spawned by the host inside `if near and not shown.has(key)` at `core/trains.gd:653-655`) `[READ core/trains.gd:651-656]`.
    4. Worse, `_police_step` (`core/trains.gd:1770-1815`) iterates over **all** wanted players in `main.players` regardless of distance from `peer 1` and spawns station officers at the guest's next stop — yet `_board_loose(shown[key], ...)` (`core/trains.gd:666-669`) never runs because `shown.has(key)` is `false` on the host, so pursuing officers cannot board the train (`npc.board(car)` never executes) `[READ core/trains.gd:666-669]`, `[READ core/npc.gd:660-677]`, `[MODELED]`.
- **Minimal Fix (`core/trains.gd`):** On the host (`multiplayer.is_server()`), evaluate `near` across **all** connected players in `main.players.get_children()` (just as `ambient.gd` builds `anchors` for every player), keeping guest client culling anchored to `me` alone.

```diff
--- a/core/trains.gd
+++ b/core/trains.gd
@@ -633,7 +633,13 @@
 	var me: Node3D = main.local_player()
 	var eye := me.global_position if me != null else Vector3(INF, INF, INF)
-	var eye_up: bool = is_finite(eye.x) and lines.under_at(eye + Vector3.UP * 0.9).is_empty()
+	var eyes: Array = [] # [NEW]
+	if multiplayer.is_server() and main.get("players") != null: # [NEW]
+		for p: Node in main.players.get_children():
+			if p is Node3D and (p as Node3D).global_position.is_finite():
+				var ep := (p as Node3D).global_position
+				eyes.append([ep, lines.under_at(ep + Vector3.UP * 0.9).is_empty()])
+	elif is_finite(eye.x):
+		eyes.append([eye, lines.under_at(eye + Vector3.UP * 0.9).is_empty()])
 	_step_on = not break_walk
 	_step_at.clear()
 	for line: String in circuits:
@@ -644,10 +650,12 @@
 			var key := "%s/%d" % [line, n]
 			var at := train_at(line, n, posed_t)
 			var place: Vector3 = lines.place_at(line, at["x"])
-			var d := place.distance_to(eye)
-			var near: bool = d < reach
-			if near and eye_up and d >= tunnel_reach and not lines.under_at(place + Vector3.UP * 1.5).is_empty():
-				near = false                      # (in its tunnel, and this eye is above the land)
+			var in_tunnel: bool = not lines.under_at(place + Vector3.UP * 1.5).is_empty() # [NEW]
+			var near := false
+			for e: Array in eyes:
+				var d: float = place.distance_to(e[0])
+				if d < reach and not (bool(e[1]) and in_tunnel and d >= tunnel_reach):
+					near = true
+					break
```

### R16-2 (P0, `shown`): Train `_clear()` (`28 s` plough stalemate) frees occupied vehicles without ejecting players (`clear_driver` / `drop_rider`) and spawns a phantom pedestrian out of empty parked cars
- **Evidence:**
  - When a train is blocked for `clear_after` (`28 s`, e.g. by an `>= 8,000 kg` truck/bus/tank or a vehicle wedged within `1.0 m` in `_plough` at `core/trains.gd:1068`), `_clear(body, right, form)` runs `[READ core/trains.gd:1104-1132]`.
  - Lines `1117-1125` iterate over seated players (`driver_id` and `riders`) and call `p.teleport.rpc_id(peer, spot)` followed at line `1131` by `body.queue_free()` — **never calling `body.clear_driver()` or `body.drop_rider(peer)`** `[READ core/trains.gd:1109-1132]`. While `p.in_car == true`, `p.teleport` moves the hidden `CharacterBody3D`, leaving the host's `p.vehicle` / `in_car` bound to a queued-free node during the same physics step (and hurting `p` via `combat.damage` while still flagged in-vehicle).
  - Worse, lines `1126-1127` execute:
    `if body.has_method("put_out_driver") and int(body.get("driver_id") ...) == 0: body.put_out_driver(0)` **without checking `body.get("autopilot") == true`** `[READ core/trains.gd:1126-1127]`. Every unoccupied parked car, spawned truck, or abandoned vehicle left on the rails has `driver_id == 0` and `autopilot == false` — so `_clear()` fabricates a brand-new living pedestrian out of an empty car right before blowing it up!
- **Minimal Fix (`core/trains.gd`):** Eject `driver_id` and `riders` cleanly on the host before `teleport`, and require `bool(body.get("autopilot"))` before calling `put_out_driver(0)`.

```diff
--- a/core/trains.gd
+++ b/core/trains.gd
@@ -1114,6 +1114,10 @@
 			if r > 0:
 				seats.append(r)
+	if body.has_method("clear_driver") and int(body.get("driver_id") if body.get("driver_id") != null else 0) > 0:
+		body.clear_driver()
+	if body.has_method("drop_rider") and riders is PackedInt32Array:
+		for r in riders:
+			if r > 0: body.drop_rider(r)
 	var i := 0
 	for peer: int in seats:
@@ -1123,7 +1127,7 @@
 		if combat != null:
 			combat.damage(p, float(form.get("cleared_harm", 30.0)), 0, {"floors": true})
 		i += 1
-	if body.has_method("put_out_driver") and int(body.get("driver_id") if body.get("driver_id") != null else 0) == 0:
+	if body.has_method("put_out_driver") and bool(body.get("autopilot")) and int(body.get("driver_id") if body.get("driver_id") != null else 0) == 0:
 		body.put_out_driver(0)
```

### R16-3 (P1, `shown`): Stealing a city bus leaks `c` in `buses` and traps `c["riders"]` aboard forever, permanently draining the city's pedestrian budget (`people_out()`)
- **Evidence:**
  - When a player steals an active city bus, `ambient` drops `c` from `ambient.cars` (`in_service == false`) `[READ mods/base/scripts/buses.gd:452-461]`.
  - In `mods/base/scripts/buses.gd:453-461`, `_step` closes `v.doors_open`, increments `stats["stolen"]`, releases `c["boarding"]`, and executes `continue` — **leaving `c` in `buses` and every seated/standing passenger in `c["riders"]` frozen with `npc.aboard = String(v.name)`** `[READ mods/base/scripts/buses.gd:453-461, 587-589]`.
  - In `_keep` (`mods/base/scripts/buses.gd:326-328`), cleanup skips stolen buses completely:
    `if not ambient.cars.has(c): continue # (taken by a player, or wrecked: no longer the service's to take away)` `[READ mods/base/scripts/buses.gd:325-329]`.
  - Unless the player later crashes the bus at `dv > THROW_DV` (`7.0 m/s`, lines `448-450`) or the bus `Node3D` itself is freed, `c["riders"]` are **never** alighted and **never** freed — even if the player parks the stolen bus `5 km` away and walks off — while `people_out()` (`lines 715-721`) keeps counting those trapped riders against the global pedestrian cap forever `[READ mods/base/scripts/buses.gd:448-451, 715-721]`, `[MODELED]`.
- **Minimal Fix (`mods/base/scripts/buses.gd`):** When a bus leaves service (`!in_service`) at low speed (when stolen at a stop or hijacked), alight `c["riders"]` onto the street (or `_throw_all` if moving fast) and erase `c` from `buses` once `c["riders"]` is empty.

```diff
--- a/mods/base/scripts/buses.gd
+++ b/mods/base/scripts/buses.gd
@@ -458,6 +458,14 @@
 				stats["stolen"] += 1
 			c["open"] = false
 			_let_boarding_go(ambient, c)
+			if v.linear_velocity.length() < 3.0:
+				for rd in c["riders"].duplicate():
+					_alight(main, ambient, c, rd)
+			if c["riders"].is_empty():
+				buses.erase(c)
 			continue
```

### R16-4 (P2, `shown`): `buses._seat` stacks newly boarded passengers into occupied `(x, z)` coordinates after an alight, and `_put_waiting` spawns shelter waiters with `city.ground()` under elevated decks
- **Evidence:**
  - In `mods/base/scripts/buses.gd:582-589`, `_seat` picks a standing slot using `var k: int = c["riders"].size()` `[READ mods/base/scripts/buses.gd:582-589]`. When `3` riders board at indices `k = 0, 1, 2`, rider `0` alights at the next stop (`c["riders"].erase(rd)` reduces `c["riders"].size()` to `2`), and a new rider boards, `k` is `2` again — placing the new passenger at the **exact same `aboard_at` `(x, z)` position** already occupied by the third rider `[MODELED]`.
  - In `mods/base/scripts/buses.gd:701`, `_put_waiting` spawns bus-stop waiters at `city.ground(Vector3(s["at"].x, 0, s["at"].z) + ...)` (`city.height()`, raw terrain) instead of probing `city.stand_on(s["at"] + offset)` from the shelter's already-known elevation `s["at"].y` `[READ mods/base/scripts/buses.gd:698-702]`. Note that `_alight_spot` (`lines 602-605`, fixed in `item 257`) explicitly avoids `city.ground()` on built/elevated streets, whereas `_put_waiting` still uses `city.ground()`, dropping waiters onto raw terrain beneath elevated decks or bridges `[READ mods/base/scripts/buses.gd:602-605, 701]`.
- **Minimal Fix (`mods/base/scripts/buses.gd`):** Pick the lowest unused integer `"slot"` `[NEW]` in `c["riders"]` inside `_seat`, and anchor `_put_waiting` to `city.stand_on(Vector3(s["at"].x + dx, s["at"].y + 1.5, s["at"].z + dz))` (falling back to `city.ground`).

```diff
--- a/mods/base/scripts/buses.gd
+++ b/mods/base/scripts/buses.gd
@@ -580,12 +580,17 @@
 	var v = c["node"]
 	npc.add_collision_exception_with(v)
 	var box: AABB = v.get_meta("inside", AABB(Vector3(-0.9, 0.45, -4.0), Vector3(1.8, 2.0, 8.0)))
-	var k: int = c["riders"].size()
+	var used: Dictionary = {} # [NEW]
+	for rd in c["riders"]:
+		used[int(rd.get("slot", -1))] = true
+	var k := 0
+	while used.has(k):
+		k += 1
 	var x := box.position.x + 0.25 if k % 2 == 0 else box.end.x - 0.25
 	var z := box.end.z - 0.8 - fmod(float(k / 2) * 1.3, maxf(1.0, box.size.z - 1.2))
 	npc.aboard_at = Vector3(x, box.position.y, z)
 	npc.aboard_yaw = PI * 0.5 if x < 0.0 else -PI * 0.5
 	npc.aboard = String(v.name)
 	npc.path = []
-	c["riders"].append({"node": npc, "off": off})
+	c["riders"].append({"node": npc, "off": off, "slot": k}) # [NEW]
```

## What Was Not Checked
- Two-process `--host` / `--join` metro ride test with peer `2` boarding a train `> 600 m` from peer `1` while wanted at 2 stars `[UNCHECKED]`.
- `godot --headless -- --trains`, `--trainriders`, `--trainpolice`, and `--buses` regression runs after applying the diffs above `[UNCHECKED]`.
