extends Node
## Drive the downtown turns on a pin. The two faults close a turn or raise a single deck place.
## godot --headless --path . tools/downtown_turns.tscn -- --solo --map=base:region --no-capture --weather=clear --rule=base:traffic=0

const ARMS := ["west", "north", "east", "south"]
const ROADS := ["east_west", "north_south", "east_west", "north_south"]
const OUT := [Vector2(-440, 205), Vector2(419, -730), Vector2(1430, 120), Vector2(376, 1120)]
const PINS := [Vector3(-440, 2, 193), Vector3(430, 8, -740), Vector3(1670, 5, 107), Vector3(360, 2, 1320)]
const FIRST := "downtown_south_to_west"
var failures := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> void:
	print("DOWNTOWN ", "ok " if ok else "FAIL ", label)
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
	if "--downtown-pictures" in OS.get_cmdline_user_args():
		await _pictures(city, me)
		return
	if "--downtown-under" in OS.get_cmdline_user_args():
		await _trip(main, city, me, "", "east_west", Vector2(-170, 194), 1, Vector3(680, 2, 149), "east_west")
		await _trip(main, city, me, "", "north_south", Vector2(412, -386), 1, Vector3(380, 4, 910), "north_south")
		print("DOWNTOWN UNDER: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	var turns: Array = []
	for i in 4:
		for delta in [1, 3]:
			var j: int = (i + delta) % 4
			var name := "downtown_%s_to_%s" % [ARMS[i], ARMS[j]]
			if not _way(city, name).is_empty():
				turns.append([name, i, j])
	_check(not turns.is_empty(), "at least one downtown turn")
	if turns.is_empty():
		print("DOWNTOWN: FAIL")
		get_tree().quit(2)
		return
	var fault := FIRST
	if _way(city, fault).is_empty():
		fault = turns[0][0]
	var args := OS.get_cmdline_user_args()
	if "--downtown-break=grade" in args:
		var way := _way(city, fault)
		var k: Vector2i = way.keys[way.keys.size() / 2]
		city.ways.given[k] += 3.0
		var raised: Vector3 = city.ways.place[k]
		raised.y = city.ways.given[k]
		city.ways.place[k] = raised
		for id in way.segs:
			if city.ways.seg_keys[id].has(k):
				var st: PackedFloat32Array = city.ways.seg[id]
				st[4] = NAN
				st[5] = NAN
				city.ways.seg[id] = st
		print("DOWNTOWN raised ", fault, " by 3 m")
	if "--downtown-break=close" in args:
		var keys: Array = _way(city, fault).keys
		for i in keys.size() - 1:
			city.traffic_closures[Vector4i(keys[i].x, keys[i].y, keys[i + 1].x, keys[i + 1].y)] = true
		print("DOWNTOWN closed ", fault)
	for turn in turns:
		await _grade(city, me, turn[0])
	_crossings(city, turns)
	await _supports(city, turns)
	for turn in turns:
		var i: int = turn[1]
		var j: int = turn[2]
		await _trip(main, city, me, turn[0], ROADS[i], OUT[i], 1 if i < 2 else -1, PINS[j], ROADS[j])
	print("DOWNTOWN: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)


func _crossings(city: Node, turns: Array) -> void:
	var names := [ROADS[0], ROADS[1]]
	for turn in turns:
		names.append(turn[0])
	var count := 0
	for crossing: Dictionary in city.ways.crossings():
		var at: Vector3 = crossing.at
		if Vector2(at.x - 398, at.z - 164).length() > 900:
			continue
		if not names.has(crossing.ways[0]) and not names.has(crossing.ways[1]):
			continue
		if not names.has(crossing.ways[0]) or not names.has(crossing.ways[1]):
			if not crossing.ways[0].begins_with("downtown_") and not crossing.ways[1].begins_with("downtown_"):
				continue
		count += 1
		_check(crossing.gap >= 6.7, "%s at %.2f, %.2f gap %.4f m, under slab %.4f m" %
			[", ".join(crossing.ways), at.x, at.z, crossing.gap, crossing.gap - city.ways.DECK_THICK])
	_check(count > 0, "%d crossings" % count)


func _supports(city: Node, turns: Array) -> void:
	var ways: RefCounted = city.ways
	ways.keep_piers = true
	ways.keep_sweeps = true
	ways.piers_made.clear()
	ways.sweeps_made.clear()
	var squares := {}
	for turn in turns:
		for id in _way(city, turn[0]).segs:
			if ways.seg[id][7] > 0.5:
				for k in ways.in_cell:
					if ways.in_cell[k].has(id):
						squares[k] = true
	for k in squares:
		var root := Node3D.new()
		root.position = city.origin(k)
		add_child(root)
		ways.build(k, root)
		root.free()
	ways.keep_piers = false
	ways.keep_sweeps = false
	var counts := {}
	for pier in ways.piers_made:
		var p: Vector3 = pier.at
		print("DOWNTOWN pier %s %.3f %.3f %.3f %.3f" % [pier.name, p.x, p.z, p.y, pier.top])
		counts[pier.name] = counts.get(pier.name, 0) + 1
	for turn in turns:
		_check(counts.has(turn[0]), "%s has %d columns" % [turn[0], counts.get(turn[0], 0)])
	print("DOWNTOWN rail runs ", ways.sweeps_made.size())


# paved_at chooses the nearest centre in plan. At a crossing, compare the
# wheel with the road or shoulder at its own height, including at named joins.
func _off_paving(city: Node, at: Vector3) -> float:
	var ways: RefCounted = city.ways
	var p := Vector2(at.x, at.z)
	var cell := Vector2i((p / float(city.cell_size)).round())
	var best := 2.0
	var candidates := PackedInt32Array()
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			candidates.append_array(ways.in_cell.get(cell + Vector2i(dx, dz), PackedInt32Array()))
	for id in candidates:
		var keys: Array = ways.seg_keys[id]
		var a: Vector2 = city.corner_flat(keys[0])
		var b: Vector2 = city.corner_flat(keys[1])
		var q := Geometry2D.get_closest_point_to_segment(p, a, b)
		var width: float = ways.paved_of(ways.list[ways.seg_way[id]])
		var gap := maxf(0.0, p.distance_to(q) - width)
		if gap >= best:
			continue
		var y: float = city.road_height(keys[0], keys[1], at.x, at.z)
		if absf(y - at.y) < 0.5:
			best = gap
	return best


func _trip(main: Node, city: Node, me: Node, label: String, way_name: String, near: Vector2, dir: int, pin: Vector3, destination: String) -> void:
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
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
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
	# With the older, shorter right turns still open, pin the deck first.
	var pending := label != ""
	var via := pin
	if pending:
		var turn := _way(city, label)
		var middle: int = turn.keys.size() / 2
		via = city.corner_pos(turn.keys[middle])
	main.map_view.set_waypoint(via)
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
	var through: Array = []
	var low := INF
	var high := -INF
	var wheel_samples := 0
	var worst_off := 0.0        # how far outside the paving a wheel has touched the ground, metres, and where
	var off_at := ""
	var hit := false
	var t := 0.0
	var most := 150.0
	while t < most:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if me.self_drive == null:
			break
		if pending and drive.way_name == label:
			main.map_view.set_waypoint(pin)
			pending = false
		if drive.way_name != "" and (through.is_empty() or through.back() != drive.way_name):
			through.append(drive.way_name)
		low = minf(low, car.global_position.y)
		high = maxf(high, car.global_position.y)
		for wheel: VehicleWheel3D in car._wheels.values():
			if wheel.is_in_contact():
				wheel_samples += 1
				var at := wheel.get_contact_point()
				var out := _off_paving(city, at)
				if out > 1.0 and worst_off <= 1.0:
					print("DOWNTOWN wheel ", at, " ", city.ways.paved_at(at.x, at.z), " ", city.on_road(at))
				if out > worst_off:
					worst_off = out
					off_at = "(%.1f, %.1f) on %s" % [at.x, at.z, drive.way_name]
		for body in car.get_colliding_bodies():
			if body is RigidBody3D:
				hit = true
		if car.linear_velocity.length() < 0.5:
			still += dt
			worst_still = maxf(still, worst_still)
		else:
			still = 0.0
	var gap := Vector2(car.global_position.x, car.global_position.z).distance_to(Vector2(pin.x, pin.z))
	var names := through
	var ok: bool = drive.ended == "Waypoint reached" and gap < 25.0
	if label == "":
		label = "Under on " + way_name
		ok = ok and names == [way_name] and high < 11.0
	else:
		var peak := 0.0
		for key in _way(city, label).keys:
			peak = maxf(peak, city.corner_pos(key).y)
		ok = ok and names == [way_name, label, destination] and high >= peak - 0.5
	ok = ok and worst_still <= 8.0 and car.health >= car.full_health
	ok = ok and wheel_samples > 0 and worst_off <= 1.0 and not hit
	_check(ok, "%s %s by %s, %.1f m from pin, %.2f to %.2f m, health %.0f, still %.2f s, wheels %d, off %.1f m %s, hit %s" %
		[label, drive.ended, ", ".join(names), gap, low, high, car.health, worst_still, wheel_samples, worst_off, off_at, hit])


func _grade(city: Node, me: Node, nm: String) -> void:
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
		for j in range(n + int(i == keys.size() - 2)):
			var x := lerpf(a.x, b.x, float(j) / n)
			var z := lerpf(a.z, b.z, float(j) / n)
			var h: float = city.road_height(keys[i], keys[i + 1], x, z)
			var here := Vector2(x, z)
			if not is_nan(last) and here.distance_to(last_at) > 0.01:
				# (the distance from the last sample, across a seam between stretches too: Gemini's review 71)
				var g := (h - last) / here.distance_to(last_at)
				if absf(g) > 0.06 and j == 0:
					print("DOWNTOWN seam ", last, " to ", h, " at ", here)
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
	_check(up <= 0.05 and down >= -0.06, "%s %d samples, up %.4f%% at %s, down %.4f%% at %s" %
		[nm, samples, up * 100.0, up_at, down * 100.0, down_at])


func _pictures(city: Node, me: Node) -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.far = 4500.0
	var centre := Vector3(398.4001, 10, 164.2974)
	var forward := Vector3(0.035, 0, -1).normalized()
	var pitch := deg_to_rad(37.0)
	var air := centre - forward * (1640 * cos(pitch)) + Vector3.UP * (1640 * sin(pitch))
	var west := Vector3(0.998648, 0, -0.051982)
	var car := Vector3(centre.x, 3.2, centre.z) - west * 235 + west.cross(Vector3.UP) * 10.75
	var views := [["air", air, forward.rotated(forward.cross(Vector3.UP), -pitch), 51.0, -0.038889],
		["car", car, west, 65.0, 0.051852]]
	var bridge := _way(city, FIRST)
	if not bridge.is_empty():
		var index: int = bridge.keys.size() / 2
		var point: Vector3 = city.corner_pos(bridge.keys[index])
		var next: Vector3 = city.corner_pos(bridge.keys[index + 1])
		views.append(["top", point + Vector3.UP * 1.2, (next - point).normalized(), 65.0, 0.051852])
	for view in views:
		var eye: Vector3 = view[1]
		me.global_position = centre if view[0] == "air" else eye
		city.refresh(true)
		for frame in 1800:
			await get_tree().physics_frame
			if city._to_build.is_empty() and city._to_wake.is_empty():
				break
		cam.position = eye
		cam.look_at(eye + view[2], Vector3.UP)
		cam.fov = view[3]
		cam.v_offset = 0
		cam.make_current()
		# The drawing places the horizon away from the middle of the frame.
		var tilt := atan(2.0 * float(view[4]) * tan(deg_to_rad(cam.fov / 2)) * 9.0 / 16.0)
		cam.rotate_object_local(Vector3.RIGHT, tilt)
		await get_tree().create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		var path := "res://../townjob/downtown_%s.png" % view[0]
		var error := get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(path))
		_check(error == OK, path)
	get_tree().quit(0 if failures == 0 else 2)
