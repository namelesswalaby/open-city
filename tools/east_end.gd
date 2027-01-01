extends Node
## The east end of East-West, driven (item 647; walaby, 2026-12-19: "we need to start making highway ramps
## accessible from both lanes of traffic. why dont you start putting roundabouts at the top"). A sedan on
## self-drive (N) with a map pin makes three trips through the cut-down interchange and its two roundabouts:
##   E1 off: eastbound from the city, off at the exit, round the south roundabout, south down col_6_2_south;
##   E2 on from the north: southbound on col_6_2, round the north roundabout, down the entrance, west;
##   E3 on from the south: northbound on col_6_2_south, through the south roundabout, over the bridge,
##      round the north roundabout, down the entrance, west.
## Each must reach its pin with the car whole, never standing still more than 8 s on the way.
## First (item 660), E0: each ramp's road as the game draws it (city.road_height along its middle line every
## 0.5 m) is no steeper than 5% up or 6% down anywhere (Indiana Design Manual 48-5.04(01), docs/ramps.md).
## --eastend-break=grade lifts one place of the exit's climb 3 m before it is measured, and E0 must FAIL.
## Run:  godot --headless --path . tools/east_end.tscn -- --solo --map=base:region --no-capture --weather=clear --rule=base:traffic=0
## Ends "EASTEND: PASS" or "FAIL". --eastend-break=exit closes the exit ramp to traffic and self-drive alike,
## and E1 must FAIL.

const STOP_RAMPS := ["road_stop_off_north", "road_stop_off_south", "road_stop_on_north", "road_stop_on_south"]
var failures := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> void:
	print("EASTEND ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


func _way(city: Node, name: String) -> Dictionary:
	for w: Dictionary in city.ways.list:
		if w.name == name:
			return w
	return {}


func _run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	var me: Node = main.local_player()
	var city: Node = main.city
	if "--road-stop" in OS.get_cmdline_user_args() or "--road-stop-lanes" in OS.get_cmdline_user_args():
		await _road_stop(main, city, me)
		print("ROAD_STOP: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	for need in ["east_west", "col_6_2", "col_6_2_bridge", "col_6_2_south", "roundabout_east_end_north", "roundabout_east_end_south", "east_west_to_col_6_2_1", "col_6_2_to_east_west_1"]:
		_check(not _way(city, need).is_empty(), "the map has %s" % need)
	if failures:
		print("EASTEND: FAIL")
		get_tree().quit(2)
		return
	if "--eastend-why" in OS.get_cmdline_user_args():
		for nm in ["col_6_2_to_east_west_1", "east_west_to_col_6_2_1", "roundabout_east_end_north"]:
			var kk: Array = _way(city, nm)["keys"]
			print("EASTEND keys %s: first %s last %s (%d), first at ring %s, last at ring %s" % [nm, kk[0], kk[kk.size() - 1], kk.size(), city.ways._at_roundabout(kk[0]), city.ways._at_roundabout(kk[kk.size() - 1])])
	await _grades(main, city, me)
	if "--eastend-break=exit" in OS.get_cmdline_user_args():
		var ex: Array = _way(city, "east_west_to_col_6_2_1")["keys"]
		for i in ex.size() - 1:
			city.traffic_closures[Vector4i(ex[i].x, ex[i].y, ex[i + 1].x, ex[i + 1].y)] = true
		print("EASTEND break: the exit ramp closed")
	var only := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--eastend-only="):
			only = arg.split("=")[1]
	if only != "":
		if only == "3":
			await _trip(main, city, me, "E3 from the south, both roundabouts and the bridge, on westbound", "col_6_2_south", Vector2(9550, 400), -1, Vector3(8700, 0, -330))
		print("EASTEND: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	# E1: from x about 8600 eastbound, pin 300 m down col_6_2_south
	await _trip(main, city, me, "E1 off at the exit, round the south roundabout, south", "east_west", Vector2(8600, 0), 1, Vector3(9550, 0, 170))
	# E2: from the north, southbound on col_6_2, pin on East-West westbound at x 8700
	await _trip(main, city, me, "E2 from the north, round the north roundabout, on westbound", "col_6_2", Vector2(9550, -1100), 1, Vector3(8700, 0, -330))
	# E3: from the south, northbound on col_6_2_south, pin on East-West westbound at x 8700
	await _trip(main, city, me, "E3 from the south, both roundabouts and the bridge, on westbound", "col_6_2_south", Vector2(9550, 400), -1, Vector3(8700, 0, -330))
	print("EASTEND: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)


## --road-stop drives both round trips. The southbound trips cross both rings.
## --road-stop-lanes starts on the entry and checks the pump aisles alone.
func _road_stop(main: Node, city: Node, me: Node) -> void:
	for need in STOP_RAMPS + ["north_south", "row_3_1_bridge", "row_3_1_east", "walabys_entry", "walabys_service", "col_1_2", "roundabout_road_stop_west", "roundabout_road_stop_east"]:
		_check(not _way(city, need).is_empty(), "the map has %s" % need)
	if failures:
		return
	# The lane check starts on the entry for a shorter run through the pumps.
	if "--road-stop-lanes" in OS.get_cmdline_user_args():
		await _trip(main, city, me, "Pump approach", "walabys_entry", Vector2(665, 4900), 1, Vector3(665, 0, 4982))
		if failures == 0:
			await _pump_lanes(me)
		return
	await _grades(main, city, me, STOP_RAMPS)
	if "--road-stop-break" in OS.get_cmdline_user_args():
		var keys: Array = _way(city, STOP_RAMPS[0])["keys"]
		for i in keys.size() - 1:
			city.traffic_closures[Vector4i(keys[i].x, keys[i].y, keys[i + 1].x, keys[i + 1].y)] = true
	var entry: Array = _way(city, "walabys_entry")["keys"]
	var row: Array = _way(city, "row_3_1_east")["keys"]
	var service: Array = _way(city, "walabys_service")["keys"]
	var join: Vector3 = city.corner_pos(entry[0])
	var pumps: Vector3 = city.corner_pos(entry[-1])
	var land: float = city.graded_height(join.x, join.z)
	var road: float = city.road_height(entry[0], entry[1], join.x, join.z)
	_check(join.is_equal_approx(Vector3(665, 14.2, 4750)) and row.has(entry[0])
			and not city.ways.is_deck(entry[0], entry[1]) and absf(land - road) < 0.05,
			"entry on the land at %s, land %.2f m, road %.2f m, lot %.2f m" % [join, land, road, pumps.y])
	_check(pumps.is_equal_approx(Vector3(665, 14.2, 4982)), "the road reaches the pumps at %s" % pumps)
	var delivery: Vector3 = city.corner_pos(service[0])
	var apron: Vector3 = city.corner_pos(service[-1])
	_check(_way(city, "col_1_2")["keys"].has(service[0]) and Vector2(delivery.x, delivery.z) == Vector2(1550, 5200)
			and Vector2(apron.x, apron.z) == Vector2(930, 5200),
			"the rear drive joins col_1_2 and reaches the apron")
	if failures:
		return
	for direction in [0, 1]:
		var north: bool = direction == 0
		var label := "northbound" if north else "southbound"
		var start := Vector2(325, 5800) if north else Vector2(335, 3700)
		var finish := Vector3(345, 0, 3500) if north else Vector3(315, 0, 6000)
		var before := failures
		await _trip(main, city, me, "Off " + label, "north_south", start, -1 if north else 1, pumps, STOP_RAMPS[direction])
		if failures != before:
			if "--road-stop-break" in OS.get_cmdline_user_args():
				return
			continue
		if await _pump_lanes(me):
			await _trip(main, city, me, "On " + label, "walabys_entry", Vector2(665, 4940), -1, finish, STOP_RAMPS[direction + 2], true)


## Keep the same car. Pass the pumps between the islands, turn on the open
## apron beyond the canopy, then come back up the third aisle east to the road.
func _pump_lanes(me: Node) -> bool:
	var car: Node3D = me.vehicle
	var path := [Vector2(663.2, 4982), Vector2(663.2, 5038)]
	for n in range(1, 13):
		var angle := PI * n / 12.0
		path.append(Vector2(677.0 - 13.8 * cos(angle), 5038 + 13.8 * sin(angle)))
	path.append_array([Vector2(690.8, 4970), Vector2(666.75, 4940), Vector2(666.75, 4920)])
	var next := 1
	var hit := false
	var still := 0.0
	for frame in 60 * 90:
		await get_tree().physics_frame
		var at := Vector2(car.global_position.x, car.global_position.z)
		# Aim along the curve as in tools/looks_robot.gd. Aiming at each
		# point in isolation left the sedan wide of the aisle on the return.
		while next < path.size() and (at - path[next]).dot(path[next] - path[next - 1]) >= 0:
			next += 1
		if next == path.size():
			break
		var aim: Vector2 = Geometry2D.get_closest_point_to_segment(at, path[next - 1], path[next])
		var ahead := 4.5
		for i in range(next, path.size()):
			var room := aim.distance_to(path[i])
			if room >= ahead or i == path.size() - 1:
				aim += (path[i] - aim).normalized() * ahead
				break
			ahead -= room
			aim = path[i]
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var turn := atan(5.2 * local.x / maxf(local.x * local.x + local.z * local.z, 0.5))
		var speed: float = car.linear_velocity.dot(car.global_basis.z)
		me.auto_drive = Vector3(clampf((3.0 - speed) * 0.55, 0.0, 0.65), clampf(turn / float(car.max_steer), -1.0, 1.0), clampf((speed - 3.25) * 0.6, 0.0, 1.0))
		for body in car.get_colliding_bodies():
			if body is RigidBody3D:
				hit = true
		still = still + get_physics_process_delta_time() if speed < 0.4 else 0.0
		if hit or car.health < 300 or still > 8.0:
			break
	me.auto_drive = null
	var ok: bool = next == path.size() and not hit and car.health >= 300 and car.global_basis.z.z < -0.9 and absf(car.global_position.x - 666.75) < 1.5
	_check(ok, "through the pumps and back to the northbound lane, %d/%d places, at %s, health %.0f, hit %s, still %.1f s" % [next, path.size(), car.global_position, car.health, hit, still])
	return ok


## How far (metres, in steps of 0.1, 2 at most) a place is from the nearest paving, road or shoulder; 0 on it.
func _off_paving(city: Node, x: float, z: float) -> float:
	if city.ways.paved_at(x, z).get("part", "") in ["road", "shoulder"]:
		return 0.0
	for ring in range(1, 20):
		for n in 24:
			var a := TAU * n / 24.0
			if city.ways.paved_at(x + cos(a) * ring * 0.1, z + sin(a) * ring * 0.1).get("part", "") in ["road", "shoulder"]:
				return ring * 0.1
	return 2.0


## A sedan on `way_name` at the stretch nearest `near`, heading along its keys (dir 1) or against them (-1),
## in the right-hand lane; N with a pin at `pin`; up to 150 s to stop near it (240 for the road stop's).
func _trip(main: Node, city: Node, me: Node, label: String, way_name: String, near: Vector2, dir: int, pin: Vector3, ramp := "", returning := false) -> void:
	var car: Node3D = me.vehicle
	if not returning:
		var w := _way(city, way_name)
		var keys: Array = w["keys"]
		var best := 0
		for i in keys.size() - 1:
			var p: Vector3 = city.corner_pos(keys[i])
			if Vector2(p.x, p.z).distance_to(near) < Vector2(city.corner_pos(keys[best]).x, city.corner_pos(keys[best]).z).distance_to(near):
				best = i
		best = clampi(best, 1, keys.size() - 3)
		var a: Vector3 = city.corner_pos(keys[best] if dir > 0 else keys[best + 1])
		var b: Vector3 = city.corner_pos(keys[best + 1] if dir > 0 else keys[best])
		var along := ((b - a) * Vector3(1, 0, 1)).normalized()
		var side := along.cross(Vector3.UP)
		var spawn := a.lerp(b, 0.4) + side * float(city.ways.lane_offset(w, 0))
		if me.vehicle != null:          # out of the last trip's car, which is left where it stopped
			me._use()
			await get_tree().create_timer(0.8).timeout
		me.global_position = spawn + side * 3.0 + Vector3(0, 2, 0)
		city.refresh(true)
		for frame in 2400:
			if city.ground_ready(spawn):
				break
			await get_tree().physics_frame
		await get_tree().create_timer(1.3).timeout
		spawn.y = city.road_height(keys[best], keys[best + 1], spawn.x, spawn.z) + 0.9
		var xf := Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), spawn)
		car = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
		await get_tree().create_timer(0.75).timeout
		me.global_position = car.global_position + side * 2.3
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await get_tree().create_timer(0.5).timeout
		if me.vehicle != car:
			_check(false, "%s: driver in seat" % label)
			return
	if me.cam == null:
		me.make_view()
	main.map_view.set_waypoint(pin)
	var n := InputEventKey.new()
	n.keycode = KEY_N
	n.physical_keycode = KEY_N
	n.pressed = true
	me._unhandled_input(n)
	if me.self_drive == null:
		_check(false, "%s: N engages self-drive with the pin" % label)
		return
	var drive = me.self_drive
	var still := 0.0
	var worst_still := 0.0
	var through := {}
	var worst_off := 0.0        # how far outside the paving a wheel has touched the ground, metres, and where
	var off_at := ""
	var hit := false
	var t := 0.0
	var stop_at := ""
	var most := 240.0 if ramp != "" else 150.0       # the road stop's last trip is over 2 km
	while t < most:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if me.self_drive == null:
			break
		through[str(drive.way_name)] = true
		for wheel: VehicleWheel3D in car._wheels.values():
			if wheel.is_in_contact():
				var at := wheel.get_contact_point()
				var out := _off_paving(city, at.x, at.z)
				if out > worst_off:
					worst_off = out
					off_at = "(%.1f, %.1f) on %s" % [at.x, at.z, drive.way_name]
		if ramp != "":
			for body in car.get_colliding_bodies():
				if body is RigidBody3D and not hit:
					print("EASTEND hit first: %s with %s at (%.1f, %.1f)" % [label, body.name, car.global_position.x, car.global_position.z])
					hit = true
		if car.linear_velocity.length() < 0.5:
			still += dt
			if still > 3.0 and int(still * 60) % 60 == 0 and "--eastend-why" in OS.get_cmdline_user_args():
				var sp := car.get_world_3d().direct_space_state
				var fr: Vector3 = car.to_global(Vector3(0, 0.45, 2.0))
				var rq := PhysicsRayQueryParameters3D.create(fr, fr + car.global_basis.z * 20.0)
				rq.exclude = [car.get_rid()]
				var hh := sp.intersect_ray(rq)
				if not hh.is_empty():
					print("EASTEND hit: %s (%s) at %.1f m, at %s, normal %s, parent %s, heading %s" % [hh.collider.name, hh.collider.get_class(), fr.distance_to(hh.position), hh.position, hh.normal, hh.collider.get_parent().name if hh.collider.get_parent() else "-", car.global_basis.z])
					for ch in hh.collider.get_children():
						if ch is Node3D and (ch as Node3D).global_position.distance_to(hh.position) < 4.0:
							print("EASTEND near the hit: %s %s at %s shape %s" % [ch.name, ch.get_class(), (ch as Node3D).global_position, (ch.shape if ch is CollisionShape3D else null)])
					for sx in [-0.9, 0.9]:
						var f2: Vector3 = car.to_global(Vector3(sx, 0.45, 2.0))
						var r2 := PhysicsRayQueryParameters3D.create(f2, f2 + car.global_basis.z * 20.0)
						r2.exclude = [car.get_rid()]
						var h2 := sp.intersect_ray(r2)
						if not h2.is_empty():
							print("EASTEND side %.1f hit at %s, %.1f m, normal %s, %s" % [sx, h2.position, f2.distance_to(h2.position), h2.normal, h2.collider.name])
				print("EASTEND why: still %.0f s at (%.1f, %.1f) way %s state %s a %s b %s onward %s waited %.1f room %.1f blocked %s ahead %s ended %s" % [still, car.global_position.x, car.global_position.z, drive.way_name, drive.state, drive.a, drive.b, drive.onward, drive.waited, drive._room, drive._blocked, drive._ahead, drive.ended])
			if still > worst_still:
				worst_still = still
				stop_at = "(%.0f, %.0f) on %s, %s" % [car.global_position.x, car.global_position.z, drive.way_name, drive.state]
		else:
			still = 0.0
	var gap := Vector2(car.global_position.x, car.global_position.z).distance_to(Vector2(pin.x, pin.z))
	var ended: String = drive.ended if drive != null else ""
	if ramp != "":
		var rings := through.has("roundabout_road_stop_east")
		if ramp.ends_with("_south"):
			rings = rings and through.has("roundabout_road_stop_west") and through.has("row_3_1_bridge")
		_check(through.has(ramp) and rings and through.has("walabys_entry"), "%s: via %s and the rings" % [label, ramp])
		_check(not hit, "%s: nothing hit" % label)
		# A car cuts the corner a little where a road meets a ring, whose mouth has no flare; at the east end up to 0.8 m.
		_check(worst_off <= 1.0, "%s: no wheel more than 1 m outside the paving (%.1f m, %s)" % [label, worst_off, off_at])
	print("EASTEND wheels: %s, at most %.1f m outside the paving, at %s" % [label, worst_off, off_at])
	_check(ended == "Waypoint reached" and gap < 25.0 and worst_still <= 8.0 and car.health >= 300,
		"%s: %s, %.0f m from the pin in %.0f s, longest stop %.1f s at %s, health %.0f, by %s" % [label, ended if ended != "" else "not ended", gap, t, worst_still, stop_at, car.health, ", ".join(through.keys())])


## E0 (item 660): each ramp's drawn road every 0.5 m along its middle line, its steepest grade over each half metre.
## Its squares are built first (the player is taken over each place), as the heights are the built land's.
func _grades(main: Node, city: Node, me: Node, ramps := ["east_west_to_col_6_2_1", "col_6_2_to_east_west_1"]) -> void:
	if "--eastend-break=grade" in OS.get_cmdline_user_args():
		var kk: Array = _way(city, "east_west_to_col_6_2_1")["keys"]
		var k: Vector2i = kk[kk.size() - 5]
		city.ways.given[k] = city.ways.pos(k).y + 3.0
		city.ways.place[k] = Vector3(city.ways.place[k].x, NAN, city.ways.place[k].z)
		for other: Vector2i in [kk[kk.size() - 6], kk[kk.size() - 4]]:      # its two stretches work their heights out again
			var id: int = city.ways.edges.get(city._road_key(k, other), -1)
			if id >= 0:
				var st: PackedFloat32Array = city.ways.seg[id]
				st[4] = NAN
				st[5] = NAN
				city.ways.seg[id] = st
		print("EASTEND break: a place of the exit's climb lifted 3 m")
	for nm in ramps:
		var keys: Array = _way(city, nm)["keys"]
		var up := 0.0
		var down := 0.0
		var up_at := Vector2.ZERO
		var down_at := Vector2.ZERO
		var last := NAN
		var last_at := Vector2.ZERO
		var samples := 0
		for i in keys.size() - 1:
			var a: Vector3 = city.corner_pos(keys[i])
			var b: Vector3 = city.corner_pos(keys[i + 1])
			me.global_position = Vector3(a.x, a.y + 30.0, a.z)
			city.refresh(true)
			for f in 2400:
				if city.ground_ready(a) and city.ground_ready(b):
					break
				await get_tree().physics_frame
			var n := int(ceil(Vector2(b.x - a.x, b.z - a.z).length() / 0.5))
			for j in n:
				var x := lerpf(a.x, b.x, float(j) / n)
				var z := lerpf(a.z, b.z, float(j) / n)
				var h: float = city.road_height(keys[i], keys[i + 1], x, z)
				var here := Vector2(x, z)
				if not is_nan(last) and here.distance_to(last_at) > 0.01:
					# (the distance from the last sample, across a seam between stretches too: Gemini's review 71)
					var g := (h - last) / here.distance_to(last_at)
					if g > up:
						up = g
						up_at = here
					if g < down:
						down = g
						down_at = here
				last = h
				last_at = here
				samples += 1
		# Up and down judged apart (Gemini's review 71): a legal 5.8% descent must not hide a 5.5% climb.
		var limit := 0.05 if nm.begins_with("road_stop_") else 0.06
		_check(up <= 0.05 and down >= -limit, "E0 %s: %d samples every 0.5 m, steepest up %.2f%% at (%.1f, %.1f), steepest down %.2f%% at (%.1f, %.1f) (5%% up, %.0f%% down at most)" % [nm, samples, up * 100.0, up_at.x, up_at.y, down * 100.0, down_at.x, down_at.y, limit * 100.0])

