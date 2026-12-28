# Pack 08 · A guest's distant train

Base `3469442a38da8d7304b0efd95f425fcc40b04afc`, private `codex/audit-08`. Staged proposal only. The transferable `08.patch` covers core/trains.gd, tools/train_through.gd and tools/trains.gd.

**Reproduced.** Real headless host and guest, South Ditch to College Hill. At 8 m the old host accepted car 1, seat 27 and nine riders. Moving out lost the seat and riders. Coming back created different riders. At 1,100 m the old guest walked aboard and changed cars, but the host lacked the body for Aboard.find and could not validate the claim or hold the seat. Both counted zero riders.

```text
SIT refused 962378553 t:Train_ditch_line_14_1:27: no such seat
CHECK FAIL: trainthrough, R2 car handover accepted
```

R3, R4 and R6 failed too. The guest was 20.76 m from the centre. The normal range is 450 + 30.25 m, reduced to 150 + 30.25 m looking down at the tunnel. Host distance here is vertical, following the train. **Refuted** for doors and dispatch. Even on base, _meet and _in_doorways held the open door at 1.0 then released it. Three officers were sent to the correct stop.

**Change.** Host keeps hidden physical cars for guests within the existing 150 m obstacle range plus half-length, capped by reach. Same bodies move into and out of shown. No new claim authority, guest rendering, pursuit, protocol or bus changes. The zero-car fixture now moves both players away before counting. Its expectation remains zero.

**After.** R1–8 and TRAINTHROUGH: PASS both ways at 150 ms. Host accepted Train_ditch_line_14_1. Both recorded seat 27 occupied by 1114140822, nine riders. The same car, sitter and riders survived 1,100 → 8 → 1,100 m. Both alighted at (1192.463, 3.000098, 102.6004), aboard empty, seat free and dispatch cleared. After disconnect the car and riders were gone. Fresh pair on the return trip. The fixture positions the guest in the doorway and near an adjacent exit for the walks. An officer occupied the middle exit on the first trial.

Five-second host samples, all active trains. Old far 0 cars / 0 riders, mean train step 1.166 ms, median script step 3.504 ms (299 frames). New far 6 / 18, 1.631 / 4.150 ms (301). Old near 6 / 18, 2.388 / 7.382 ms (300). Return 3 / 9, 1.360 / 3.458 ms (301). Concurrent loads vary. No rendered frame rate, sustained many-guest cost or historical first bad commit measured.

**Repeat.** Run `godot --headless --path . -- --port=25880 --host --dump=8` first. LOAD fixed=311 roaming=77, clean exit 0. Use tools/sweep.json trainthrough with `--trainthrough-remote` on both ends, add `--near` for the near control or `--back` for return. Host uses `--host --trainthrough --map=base:region --lag=150`, guest replaces --host with --join=127.0.0.1. Limit 360 s. Old and new outbound logs span about 133 and 138 s. Register remote separately. Logs under the worker's staging/chatgpt/.test in near0, far1, far2, return, standard and fixture2.

Direct catalog checks with disposable profiles and stock limits gave TRAINSEATS: PASS, ABOARD: PASS, METROPOLICE: PASS, TRAINS: PASS. Initial trains found six cars with a nearby guest. After moving both away it found zero. Board timing was flaky at 1.34 then 1.00 s, unchanged target. Stock trainthrough initially failed T1 with three handovers and T3 with 271 frames despite correct car order and zero refused claims. A 10.2 s watchdog stall was logged. Unchanged follow-up in quieter, 156 s, TRAINTHROUGH: PASS. Both peers made four handovers. T3 saw 3,340 frames, zero refused claims and at most 0.09 m out. Treat as flaky. No threshold changes. The initial near and far runs are the negative controls.

## Proposed diff

```diff
--- a/core/trains.gd
+++ b/core/trains.gd
@@ -14,7 +14,9 @@
 ## Trains as numbers: a train nobody is near has no node at all. Its cars (AnimatableBody3D,
 ## moved by the clock, never by physics) are made when this machine's player comes within the
 ## car file's `reach` and freed when they go beyond it (a train in its tunnel, for a player above the
-## land: within `tunnel_reach`, item 160). Doors open and shut by the phase of a
+## land: within `tunnel_reach`, item 160). On the host a guest close to a train also needs
+## its walkable cars, seats and riders, even outside the local view and sound range.
+## Doors open and shut by the phase of a
 ## station's stop, on the right of the way the train goes (the platform side of a side
 ## platform; L4's stations decide where platforms are). A board at each station counts down to
 ## the next train each way.
@@ -51,6 +53,7 @@
 ##   h (half a train), cars, car (the car file), apart (track to track), tail, z0, z1}
 var circuits: Dictionary = {}
 var shown: Dictionary = {}          # "line/n" -> [car bodies]
+var _guest_cars: Dictionary = {}   # host only, outside shown; same bodies on crossing the local boundary
 var boards: Array = []              # [Label3D, line, station name]
 var break_clock := 0.0              # made fault (--trains-break=clock): this machine's clock this far out
 var break_patience := false         # made fault (--lines-break=patience): a train held by something heavy never ploughs
@@ -634,6 +637,11 @@
 	# not its whole `reach` (450 m: from the air the trains came and went under the city all the
 	# while, each a frame of 40 to 170 ms making its cars, its riders and their sounds).
 	var eye_up: bool = is_finite(eye.x) and lines.under_at(eye + Vector3.UP * 0.9).is_empty()
+	var guests: Array[Vector3] = []
+	if multiplayer.is_server() and main.get("players") != null:
+		for p in main.players.get_children():
+			if p is Node3D and p != me:
+				guests.append(p.global_position)
 	_step_on = not break_walk
 	_step_at.clear()
 	for line: String in circuits:
@@ -648,25 +656,44 @@
 			var near: bool = d < reach
 			if near and eye_up and d >= tunnel_reach and not lines.under_at(place + Vector3.UP * 1.5).is_empty():
 				near = false                      # (in its tunnel, and this eye is above the land)
-			if near and not shown.has(key):
-				shown[key] = _make_train(line, n)
-				if multiplayer.is_server():
-					_pose(line, at, shown[key])
-					riders[key] = _make_riders(line, n, shown[key])
-			elif not near and shown.has(key):
-				for body: Node in shown[key]:
+			# Keep the host's physical cars within the existing close obstacle range
+			# of a guest, measured from the train ends. Never spawn by an aboard claim.
+			var needed := near
+			if not near:
+				for guest in guests:
+					if place.distance_to(guest) < minf(reach, near_look + float(c["h"])):
+						needed = true
+						break
+			var fleet := shown if near else _guest_cars
+			if needed and not fleet.has(key):
+				# Keep the existing car, occupants and seat reservations when
+				# the host moves into or out of sight of a guest's train.
+				var other := _guest_cars if near else shown
+				if other.has(key):
+					fleet[key] = other[key]
+					other.erase(key)
+				else:
+					fleet[key] = _make_train(line, n)
+					if multiplayer.is_server():
+						_pose(line, at, fleet[key])
+						riders[key] = _make_riders(line, n, fleet[key])
+				for body: Node3D in fleet[key]:
+					body.visible = near
+			elif not needed and (shown.has(key) or _guest_cars.has(key)):
+				for body: Node in shown.get(key, _guest_cars.get(key)):
 					body.queue_free()
 				shown.erase(key)
+				_guest_cars.erase(key)
 				for r in riders.get(key, []):
 					if is_instance_valid(r):
 						r.queue_free()
 				riders.erase(key)
 			if multiplayer.is_server() and _meet(line, n, at):
 				at = train_at(line, n, posed_t)       # (held or let go this step: put where the word says)
-			if shown.has(key):
-				_pose(line, at, shown[key])
+			if needed:
+				_pose(line, at, fleet[key])
 				if multiplayer.is_server() and not break_board:
-					_board_loose(shown[key], absf(float(at["v"])) > 0.05)
+					_board_loose(fleet[key], absf(float(at["v"])) > 0.05)
 	_step_on = false
 	_step_at.clear()
 	if multiplayer.is_server():
--- a/tools/train_through.gd
+++ b/tools/train_through.gd
@@ -71,6 +71,9 @@
 		if not trains.circuits.is_empty():
 			break
 		await get_tree().physics_frame
+	if "--trainthrough-remote" in OS.get_cmdline_user_args():
+		await _remote()
+		return
 	if multiplayer.is_server():
 		if broken:
 			Net.share("thr_break", true)
@@ -378,3 +381,203 @@
 		print("CHECK FAIL: trainthrough, the host gave %d verdicts, 4 expected (a step did not run)" % checks)
 	print("TRAINTHROUGH: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
 	get_tree().quit()
+
+
+# --trainthrough-remote on both peers. The same route with --near on the host
+# is the local control. --back on both peers runs the return service.
+const Seats := preload("res://core/seats.gd")
+const LINE := "ditch_line"
+var far_watch := false
+var host_height := 1100.0
+var host_point := Vector3.ZERO
+var remote_n := -1
+
+
+func _physics_process(_dt: float) -> void:
+	if far_watch:
+		if remote_n >= 0:
+			host_point = trains.lines.place_at(LINE, trains.train_at(LINE, remote_n)["x"])
+		_put(host_point + Vector3.UP * host_height, 0.0)
+
+
+func _remote() -> void:
+	var back := OS.get_cmdline_user_args().has("--back")
+	var leg := "back" if back else "out"
+	var station := "college_hill" if back else "south_ditch"
+	var dest := "south_ditch" if back else "college_hill"
+	var c: Dictionary = trains.circuits[LINE]
+	var stop := {}
+	for seg: Dictionary in c["segs"]:
+		if seg["kind"] == "dwell" and seg["station"] == station and seg["leg"] == leg:
+			stop = {"x": seg["x0"], "station": station, "leg": leg}
+	if multiplayer.is_server():
+		await _remote_host(c, stop)
+	else:
+		await _remote_guest(c, stop, dest)
+
+
+func _remote_host(c: Dictionary, stop: Dictionary) -> void:
+	for rule in ["base:pedestrians", "base:traffic"]:
+		Rules.set_value(rule, 0)
+	var near := OS.get_cmdline_user_args().has("--near")
+	host_height = 8.0 if near else 1100.0
+	host_point = trains.lines.place_at(LINE, stop["x"])
+	far_watch = true
+	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
+	await _wait(4.0)
+	for p in main.players.get_children():
+		if p != me and p.get("peer_id") != null:
+			gp = p
+	if gp == null:
+		print("REMOTE: FAIL no guest")
+		get_tree().quit()
+		return
+	var peer := int(gp.peer_id)
+	var start := float(trains.now())
+	while remote_n < 0 and trains.now() - start < 100.0:
+		for i in int(c["n"]):
+			var a: Dictionary = trains.train_at(LINE, i)
+			if a.station == stop.station and a.leg == stop.leg and a.u < 2.0:
+				remote_n = i
+				break
+		await get_tree().physics_frame
+	if remote_n < 0:
+		print("REMOTE: FAIL no train")
+		get_tree().quit()
+		return
+	var key := "%s/%d" % [LINE, remote_n]
+	var names := ["Train_%s_%d_0" % [LINE, remote_n], "Train_%s_%d_1" % [LINE, remote_n]]
+	var holds := int(trains.meet_stats.door_holds)
+	Net.share("thr_plan", [LINE, remote_n])
+	Net.share("thr", "door")
+	await _until(func(): return trains.meets.get(key, {}).get("why", "") == "door", 13.0)
+	var at: Dictionary = trains.train_at(LINE, remote_n)
+	var door: Array = trains._in_doorways(LINE, at, c)
+	var saw := door.any(func(w): return w[0] == gp)
+	_check(saw and trains.meet_stats.door_holds > holds, "R1 doorway held for guest")
+	print("FAR host=", me.global_position, " train=", host_point, " guest=", gp.global_position, " distance=", host_point.distance_to(me.global_position), " guest_d=", host_point.distance_to(gp.global_position), " reach=", c.car.reach + c.h, " tunnel=", c.car.tunnel_reach + c.h, " under=", not trains.lines.under_at(host_point + Vector3.UP * 1.5).is_empty(), " shown=", trains.shown.has(key), " door=", at.door, " guest aboard=", gp.aboard)
+	Net.share("thr", "walk")
+	await _until(func(): return not trains.meets.has(key) and absf(trains.train_at(LINE, remote_n).v) > 0.5, 9.0)
+	await _until(func(): return report.has("seat"), 13.0)
+	var seat := str(report.get("seat", ""))
+	await _wait(0.6)
+	var car := Aboard.find(get_tree(), names[1])
+	var occupants: Array = trains.riders.get(key, []).duplicate()
+	var expected := int(c.cars) * int(trains.lines.list[LINE].form.aboard.each_car)
+	var claimed: bool = bool(gp._aboard_state.get("claim_ok", false)) and gp._aboard_state.get("claim") == names[1]
+	print("FAR host guest=", gp.global_position, " aboard=", gp.aboard, " claim=", claimed, " riders=", occupants.size(), " seat=", seat, " sitter=", Seats.sitter(seat), " body=", car != null, " speed=", trains.train_at(LINE, remote_n).v)
+	_check(report.get("walk", false) and gp.aboard == names[1] and claimed and gp.aboard_refused == 0, "R2 car handover accepted")
+	_check(car != null and Seats.sitter(seat) == peer and report.get("sat", false) and gp.global_position.distance_to(main.seats.body_at(seat)) < 0.15, "R3 moving seat on both peers")
+	_check(occupants.size() == expected and report.get("npcs", 0) == expected and trains.shown.has(key) == near, "R4 riders on both peers, rendering local")
+	var cops: Node = Hooks.get_node_or_null("base_police")
+	cops.heat[peer] = float(cops.response.level_at[0]) + 0.5
+	cops._last_crime[peer] = cops._now()
+	await _until(func(): return trains.sent.has(peer), 3.0)
+	var rec: Dictionary = trains.sent.get(peer, {})
+	print("FAR sent=", rec.get("station"), " police=", rec.get("officers", []).size())
+	_check(rec.get("officers", []).size() > 0 and rec.get("n") == remote_n, "R5 wanted dispatch")
+	cops.heat[peer] = 0.0
+	var sys: Node = preload("res://tools/step_systems.gd").new()
+	add_child(sys)
+	sys.reset()
+	await _wait(5.0)
+	var step := 0.0
+	for row in sys.table():
+		if row[0] == "trains.gd":
+			step = row[2]
+	var times: Array = sys.step_ms.duplicate()
+	times.sort()
+	sys.queue_free()
+	var bodies := 0
+	for b in get_tree().get_nodes_in_group("walkable"):
+		if str(b.name).begins_with("Train_"):
+			bodies += 1
+	var count := 0
+	for arr in trains.riders.values():
+		count += arr.size()
+	print("FAR cost frames=", times.size(), " train_us=", step, " median_step_ms=", times[times.size()/2], " active_cars=", bodies, " active_riders=", count)
+	var kept := true
+	for height in [8.0, 1100.0, 8.0 if near else 1100.0]:
+		host_height = height
+		await _wait(1.0)
+		var same: bool = is_instance_valid(car) and Aboard.find(get_tree(), names[1]) == car and trains.riders.get(key, []) == occupants
+		var shown := bool(trains.shown.has(key))
+		print("FAR height=", height, " shown=", shown, " same=", same, " sitter=", Seats.sitter(seat), " riders=", trains.riders.get(key, []).size())
+		kept = kept and same and shown == (height < 10.0) and Seats.sitter(seat) == peer
+	_check(kept, "R6 kept seat, riders and car across both boundaries")
+	Net.share("thr", "alight")
+	await _until(func(): return report.has("off"), 105.0)
+	await _wait(0.5)
+	_check(report.get("off", false) and gp.aboard == "" and Seats.sitter(seat) == 0 and not trains.sent.has(peer), "R7 alighted, seat freed, stood down")
+	print("FAR host alight=", gp.global_position, " aboard=", gp.aboard, " sent=", trains.sent.has(peer))
+	host_height = 1100.0
+	Net.share("thr", "done")
+	await _until(func(): return multiplayer.get_peers().is_empty(), 9.0)
+	await _wait(1.0)
+	_check(multiplayer.get_peers().is_empty() and Aboard.find(get_tree(), names[1]) == null and not trains.riders.has(key) and not occupants.any(func(r): return is_instance_valid(r)), "R8 disconnect clears train and riders")
+	print("TRAINTHROUGH: ", "PASS" if failed == 0 and checks == 8 else "FAIL")
+	get_tree().quit()
+
+
+func _remote_guest(c: Dictionary, stop: Dictionary, dest: String) -> void:
+	var tf: Transform3D = trains.car_transform(LINE, stop, 0)
+	var side := 1.0 if stop.leg == "out" else -1.0
+	var floor_y := float(c.car.floor)
+	var platform := tf * Vector3(side * (float(c.car.width) / 2.0 + 1.1), floor_y + 0.1, 0.0)
+	while phase != "door":
+		_put(platform, 0.0)
+		await get_tree().physics_frame
+	var n := int(plan[1])
+	var key := "%s/%d" % [LINE, n]
+	await _until(func(): return trains.shown.has(key) and trains.train_at(LINE, n).door > 0.99, 4.0)
+	var bodies: Array = trains.shown[key]
+	var first: Node3D = bodies[0]
+	var second: Node3D = bodies[1]
+	_put(tf * Vector3(side * (float(c.car.width) / 2.0 - 0.15), floor_y + 0.05, 0.0), 0.0)
+	await _phase_is("walk", 15.0)
+	print("FAR guest door=", trains.train_at(LINE, n).door, " at=", me.global_position, " aboard=", me.aboard)
+	me.rotation.y = Aboard.yaw_of(first.global_basis) + side * PI/2.0
+	me.auto_move = true
+	await _until(func(): return side * first.to_local(me.global_position).x < 0.25, 1.0)
+	me.auto_move = false
+	await _wait(0.4)
+	var entered := str(me.aboard) == str(first.name)
+	me.auto_move = true
+	var start := Time.get_ticks_msec()
+	while Time.get_ticks_msec() - start < 9000 and second.to_local(me.global_position).z > 3.0:
+		var local := first.to_local(me.global_position)
+		me.rotation.y = Aboard.yaw_of(first.global_basis) + atan2(local.x * 0.6, 1.0)
+		await get_tree().physics_frame
+	me.auto_move = false
+	await _wait(0.4)
+	me.rotation.y = Aboard.yaw_of(second.global_basis) + PI/2.0
+	var seat := str(main.seats.offer_for(me)[0])
+	var walk := entered and str(me.aboard) == str(second.name)
+	var sat: bool = seat.begins_with("t:") and me.sit(seat)
+	await _wait(1.2)
+	var npcs := 0
+	for npc in get_tree().get_nodes_in_group("npcs"):
+		if str(npc.get("aboard")).begins_with("Train_%s_%d_" % [LINE, n]):
+			npcs += 1
+	print("FAR guest=", me.global_position, " aboard=", me.aboard, " walk=", walk, " sat=", sat, " seat=", seat, " table=", Seats.sitter(seat), " npcs=", npcs)
+	_report.rpc_id(1, {"seat":seat, "sat":sat and me.seat == seat and Seats.sitter(seat) == multiplayer.get_unique_id(), "walk":walk, "npcs":npcs})
+	await _phase_is("alight", 32.0)
+	if me.seat != "":
+		me.unseat(true)
+	await _until(func():
+		var a: Dictionary = trains.train_at(LINE, n)
+		return a.station == dest and a.door > 0.99, 105.0)
+	var door := float(trains.train_at(LINE, n).door)
+	for o in get_tree().get_nodes_in_group("npcs"):
+		if o.global_position.distance_to(second.global_position) < 4.0:
+			print("FAR middle exit neighbour ", o.name, " ", o.get("kind"), " local=", second.to_local(o.global_position))
+	# Walk through the next door along the same platform, away from the police post.
+	_put(second.global_transform * Vector3(0, floor_y + 0.05, float(c.car.length) / int(c.car.doors)), Aboard.yaw_of(second.global_basis) - side * PI/2.0)
+	me.auto_move = true
+	await _until(func(): return side * second.to_local(me.global_position).x > 2.7, 2.0)
+	me.auto_move = false
+	await _wait(0.5)
+	print("TRAINTHROUGH guest own: alight=", me.global_position, " aboard=", me.aboard, " door=", door, " local=", second.to_local(me.global_position))
+	_report.rpc_id(1, {"off":door > 0.99 and me.aboard == "" and side * second.to_local(me.global_position).x > 2.0})
+	await _phase_is("done", 8.0)
+	get_tree().quit()
--- a/tools/trains.gd
+++ b/tools/trains.gd
@@ -18,7 +18,7 @@
 ##             tunnel_reach, have cars (Iteration 328: a train in its tunnel is not made for an
 ##             eye above the land that cannot see it); the platform, its stair's foot and a
 ##             point in the tunnel all count as under the land, the spot over the station not
-##   far       taken 3 km off, no car is left; back, they are made again
+##   far       both players 3 km off, no car is left; back, they are made again
 ##   doors     a train stopped at the station: the platform side's leaves slid apart by half a
 ##             doorway, the other side's shut; running, every leaf shut
 ##   board     the station's board shows the countdown to the next train each way, and it
@@ -89,6 +89,7 @@
 	var left := get_tree().get_nodes_in_group("walkable").filter(func(b): return str(b.name).begins_with("Train_")).size()
 	_stand(me, st)
 	await _wait(1.0)
+	Net.share("train_far_checked", true)
 	var back := _count_cars()
 	_verdict("far", left == 0 and back > 0, "3 km off, %d cars left (0); back at the station, %d made again" % [left, back])
 	await _board()
@@ -331,7 +332,11 @@
 # --- the guest ---

 func _guest() -> void:
-	await _until(func(): return not trains.circuits.is_empty() and trains.clock_words >= 12, 90.0)
+	# A nearby guest now keeps real cars on the host even with the host away.
+	# Keep both clear for the zero-car check. The remote ride is in train_through.
+	var away: Vector3 = main.local_player().global_position + Vector3.UP * 3000.0
+	_stand(main.local_player(), away)
+	await _until(func(): return Net.shared.get("train_far_checked", false) and not trains.circuits.is_empty() and trains.clock_words >= 12, 90.0)
 	if trains.circuits.is_empty() or trains.clock_words < 12:
 		print("TRAINS guest: no lines or no clock (%d answers)" % trains.clock_words)
 		_send([], {"words": trains.clock_words})
```
