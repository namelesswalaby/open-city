extends Node
## Run tools/self_drive_check.tscn -- --solo --map=base:region --no-capture --seed=716 --weather=clear --rule=base:traffic=0
## Add --recorder to check the local trace, pedestrian, crash, takeover and rolling minute.
## Add --profiles to check the ways of driving (J): careful slower, Fugitive faster, as the traffic's drivers.
## --selfdrive-break=profiles makes them all drive alike, and --profiles must FAIL.
## Add --pass to check passing a slower moving car (item 604): Fugitive gets by and back in, careful stays behind.
## --selfdrive-break=pass turns passing off, and --pass must FAIL.
## Add --lead588 to check braking behind a blocked lane instead of the pin.
## Or run -- --solo --map=base:city --trip591 --no-capture --seed=716 --weather=clear
## Physical car, real entrance, N and map pin. Both directions on every
## segment are also checked without having to wait for two full laps.
var failures := 0
const SelfDrive := preload("res://core/self_drive.gd")


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> void:
	print("SELFDRIVE ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


func _run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	var me: Node = main.local_player()
	var city: Node = main.city
	if "--trip591" in OS.get_cmdline_user_args():
		await _trip(main, city, me)
		return
	var ring: Dictionary = {}
	for way: Dictionary in city.ways.list:
		if way.name == "ring":
			ring = way
	if ring.is_empty():
		_check(false, "needs the region map")
		get_tree().quit(2)
		return
	var keys: Array = ring["keys"]
	var a: Vector3 = city.corner_pos(keys[34])
	var b: Vector3 = city.corner_pos(keys[35])
	var along := ((b - a) * Vector3(1, 0, 1)).normalized()
	var side := along.cross(Vector3.UP)
	var spawn := a.lerp(b, 0.33) + side * float(city.ways.lane_offset(ring, 1))
	spawn.y = city.road_height(keys[34], keys[35], spawn.x, spawn.z) + 0.9
	me.global_position = spawn + side * 2.3
	city.refresh(true)
	for frame in 1800:
		if city.ground_ready(spawn):
			break
		await get_tree().physics_frame
	await get_tree().create_timer(1.3).timeout
	var xf := Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), spawn)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
	await get_tree().create_timer(0.75).timeout
	me.global_position = car.global_position + side * 2.3
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	_check(me.vehicle == car, "driver in seat")
	if me.cam == null:
		me.make_view()
	var n := InputEventKey.new()
	n.keycode = KEY_N
	n.physical_keycode = KEY_N
	n.pressed = true
	me._unhandled_input(n)
	_check(me.self_drive != null, "N engages cruise")
	if me.self_drive == null:
		get_tree().quit(2)
		return
	var drive = me.self_drive
	if "--recorder" in OS.get_cmdline_user_args():
		await _recorder(main, me, car, drive, ring)
		print("SELFDRIVE RECORDER: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	var wrong := 0
	var motorways := {}
	var other := 0
	for u in city.roads:
		for v in city.roads[u]:
			var way = city.way_of(u, v)
			var expected := clampf(city.road_speed(u, v), 4, 21)
			if way != null and way.kind == "motorway":
				motorways[way.name] = true
				expected = 31
			else:
				other += 1
			if not is_equal_approx(drive._limit(u, v), expected):
				wrong += 1
	_check(wrong == 0 and motorways.size() == 3 and other > 0, "motorways %s at 31, %d other directed edges unchanged, %d wrong" % [motorways.keys(), other, wrong])
	var misses := 0
	for direction in [1, -1]:
		for j in keys.size() - 1:
			drive.a = keys[j]
			drive.b = keys[posmod(j + direction, keys.size() - 1)]
			drive._new_edge()
			if drive.onward != keys[posmod(j + direction * 2, keys.size() - 1)]:
				misses += 1
	_check(misses == 0, "both directions across %d stretches, %d misses" % [keys.size() - 1, misses])
	drive.start(city, car, null)
	var samples := 0
	var total := 0.0
	var peak := 0.0
	for step in 60 * 20:
		await get_tree().physics_frame
		if me.self_drive == null:
			break
		var speed: float = car.linear_velocity.length()
		peak = maxf(peak, speed)
		if step >= 60 * 16:
			samples += 1
			total += speed
	var mean := total / maxi(1, samples)
	_check(samples == 240 and mean >= 30.3 and peak < 33 and car.health >= 300, "Collar last four seconds %.2f m/s (%.1f km/h), peak %.2f, health %.0f" % [mean, mean * 3.6, peak, car.health])
	var metres := spawn.distance_to(car.global_position)
	_check(metres > 145 and drive.way_name == "ring" and me.self_drive != null, "cruise %.0f m" % metres)
	if "--profiles" in OS.get_cmdline_user_args():
		await _profiles(me, car, drive, mean)
		print("SELFDRIVE PROFILES: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	if "--pass" in OS.get_cmdline_user_args():
		await _pass_slower(main, me, car, drive, ring)
		print("SELFDRIVE PASS: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	if "--lead588" in OS.get_cmdline_user_args():
		await _stopped_lead(main, car, drive, ring)
		print("SELFDRIVE LEAD: ", "PASS" if failures == 0 else "FAIL")
		get_tree().quit(0 if failures == 0 else 2)
		return
	var destination: Vector3 = city.corner_pos(keys[keys.find(drive.b) + 2])
	main.map_view.set_waypoint(destination)
	for step in 60 * 36:
		await get_tree().physics_frame
		if me.self_drive == null:
			break
	var gap := destination.distance_to(car.global_position)
	_check(drive.ended == "Waypoint reached" and gap < 18.0 and car.linear_velocity.length() < 0.5, "stopped %.1f m from pin" % gap)
	main.map_view.clear_waypoint()
	if me.self_drive != null:
		me._toggle_drive()
	me._unhandled_input(n)
	_check(me.self_drive != null, "restart")
	Input.action_press("drive_back")
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release("drive_back")
	_check(me.self_drive == null, "pedal takeover")
	me._unhandled_input(n)
	me._unhandled_input(n)
	_check(me.self_drive == null, "N disengages")
	me._unhandled_input(n)
	me._use()
	_check(me.self_drive == null, "leaving ends cruise")
	print("SELFDRIVE: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)


# Start facing east with a pin just behind us, then close the first turn.
# The route must go around the block without clearing the nearby pin early.
func _trip(main: Node, city: Node, me: Node) -> void:
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	await get_tree().create_timer(1.5).timeout
	var at: Vector3 = main.ground(Vector3(-5, 0.6, 53.5))
	var xf := Transform3D(Basis(Vector3.UP, PI / 2), at)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
	await get_tree().create_timer(1.0).timeout
	me.global_position = car.global_position + Vector3(0, 0, 2.3)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.8).timeout
	if me.cam == null:
		me.make_view()
	var pin := car.global_position - Vector3(12, 0, 0)
	main.map_view.set_waypoint(pin)
	var n := InputEventKey.new()
	n.keycode = KEY_N
	n.physical_keycode = KEY_N
	n.pressed = true
	me._unhandled_input(n)
	var d = me.self_drive
	if d == null or d.onward == null or d.onward == d.a:
		_check(false, "N plans a forward trip to the pin behind us")
		get_tree().quit(2)
		return
	var closed: Vector2i = d.onward
	var key := Vector4i(d.b.x, d.b.y, closed.x, closed.y)
	city.traffic_closures[key] = true
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check(me.self_drive == d and d.onward != closed and d.onward != d.a and main.map_view.waypoint != null, "pin retained, rerouted at closure")
	var far := 0.0
	var last := -1
	for tick in 60 * 145:
		await get_tree().physics_frame
		if me.self_drive == null:
			break
		far = maxf(far, car.global_position.distance_to(pin))
		if last != d.index or tick % 600 == 0:
			print("TRIP ", tick, " ", d.state, " ", car.global_position, " ", d.a, " -> ", d.b, " route ", d.path)
			last = d.index
	city.traffic_closures.erase(key)
	var gap := pin.distance_to(car.global_position)
	_check(far > 80 and d.ended == "Waypoint reached" and gap < 8.0 and car.linear_velocity.length() < 0.5 and main.map_view.waypoint == null, "drove around the block, %s, %.1f m from pin, %.2f m/s" % [d.ended, gap, car.linear_velocity.length()])
	print("SELFDRIVE TRIP: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)


# --lead588: a parked sedan beyond the old sensor range, around the bend.
func _stopped_lead(main: Node, car: Node3D, drive, ring: Dictionary) -> void:
	var city: Node = main.city
	var keys: Array = ring["keys"]
	var i := keys.find(drive.b)
	var distance := 205.0
	var pos := car.global_position
	var fwd := Vector3.ZERO
	while distance > 0:
		var u: Vector2i = keys[i - 1]
		var v: Vector2i = keys[i]
		fwd = drive._dir(u, v)
		var end: Vector3 = city.corner_pos(v) + fwd.cross(Vector3.UP) * drive._lane(u, v)
		var left := (end - pos).dot(fwd)
		if distance <= left:
			pos = end - fwd * (left - distance)
			pos.y = city.road_height(u, v, pos.x, pos.z) + 0.65
			break
		distance -= left
		pos = end
		i += 1
	var xf := Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), pos)
	var lead: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
	lead.freeze = true
	# Close both passing lanes. An isolated parked car can be overtaken.
	for lane in [0, 2]:
		var side := fwd.cross(Vector3.UP)
		var offset: float = city.ways.lane_offset(ring, lane) - city.ways.lane_offset(ring, 1)
		var parked: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf.translated(side * offset), "transient": true})
		parked.freeze = true
	var detected := 0.0
	var braking := 0.0
	var gap := INF
	var speed: float = car.linear_velocity.length()
	var initial := speed
	var stopped := 0
	for tick in 60 * 18:
		await get_tree().physics_frame
		gap = car.global_position.distance_to(lead.global_position) - car.body_size.z
		speed = car.linear_velocity.length()
		if drive._ahead == lead and detected == 0:
			detected = gap
		if detected > 0 and braking == 0 and speed < initial - 0.4:
			braking = gap
		stopped = stopped + 1 if speed < 0.1 else 0
		if stopped >= 60 or gap < 0 or main.local_player().self_drive == null:
			break
	_check(detected > 160 and braking > 120 and gap > 2 and gap < 14 and stopped >= 60 and car.health == 300 and lead.health == 300 and main.local_player().self_drive == drive,
		"lead seen %.1f m, slowing %.1f m, gap %.1f m at %.2f m/s, health %d/%d" % [detected, braking, gap, speed, car.health, lead.health])


## Item 603: self-drive drives as one of the traffic's drivers, switched with J while it drives.
func _drive_for(car: Node3D, me: Node, secs: float) -> float:
	var total := 0.0
	var samples := 0
	var steps := int(secs * 60)
	for step in steps:
		await get_tree().physics_frame
		if me.self_drive == null:
			return -1.0
		if step >= steps - 240:
			total += car.linear_velocity.length()
			samples += 1
	return total / maxi(1, samples)


func _profiles(me: Node, car: Node3D, drive, steady: float) -> void:
	var all: Array = drive.profiles()
	var names := []
	for p: Dictionary in all:
		names.append(p.get("name", ""))
	print("SELFDRIVE profiles %s, default %d, now %s" % [names, drive.default_profile(), drive.profile_name])
	_check(all.size() == 3 and drive.profile_name == "Steady", "three profiles, steady by default")
	var j := InputEventKey.new()
	j.keycode = KEY_J
	j.physical_keycode = KEY_J
	j.pressed = true
	me._unhandled_input(j)
	_check(drive.profile_name == "Fugitive" and drive._roll and is_equal_approx(drive._gap, 0.8), "J: Fugitive, rolls at stop signs, gap 0.8")
	var recorder = me._main.drive_recorder
	var switched_at: float = recorder.clock
	var fugitive: float = await _drive_for(car, me, 16.0)
	var powered := 0
	var partial := 0
	for frame in recorder.frames:
		if frame.s > switched_at and frame.gas > 0.0:
			powered += 1
			if frame.gas < 1.0:
				partial += 1
	_check(powered > 0 and partial == 0, "Fugitive gas: %d powered samples, %d partial" % [powered, partial])
	me._unhandled_input(j)
	_check(drive.profile_name == "Careful" and is_equal_approx(drive._gap, 1.5) and is_equal_approx(drive._wet_speed, 0.8), "J again: careful, gap 1.5, 0.8 of its speed in the wet")
	var careful: float = await _drive_for(car, me, 20.0)
	var want := 31.3 * (0.74 + 0.9) * 0.5
	print("SELFDRIVE speeds on the Collar: careful %.1f, steady %.1f, Fugitive %.1f m/s (careful wants %.1f)" % [careful, steady, fugitive, want])
	_check(absf(careful - want) < 1.5, "careful keeps to %.1f m/s, near its %.1f" % [careful, want])
	_check(fugitive > steady + 2.0, "Fugitive %.1f m/s, faster than steady %.1f" % [fugitive, steady])
	_check(car.health >= 300 and me.self_drive == drive, "no damage, still driving (health %.0f)" % car.health)
	me._unhandled_input(j)
	_check(me.drive_profile == 1 and drive.profile_name == "Steady", "J round to steady again")


## A point on the ring this far ahead of the car, in self-drive's lane, facing along the ring.
func _ring_ahead(main: Node, car: Node3D, drive, ring: Dictionary, distance: float) -> Transform3D:
	var city: Node = main.city
	var keys: Array = ring["keys"]
	var i := keys.find(drive.b)
	var pos := car.global_position
	var fwd := Vector3.ZERO
	while distance > 0:
		var u: Vector2i = keys[posmod(i - 1, keys.size() - 1)]
		var v: Vector2i = keys[posmod(i, keys.size() - 1)]
		fwd = drive._dir(u, v)
		var end: Vector3 = city.corner_pos(v) + fwd.cross(Vector3.UP) * drive._lane(u, v)
		var left := (end - pos).dot(fwd)
		if distance <= left:
			pos = end - fwd * (left - distance)
			pos.y = city.road_height(u, v, pos.x, pos.z) + 0.65
			break
		distance -= left
		pos = end
		i += 1
	return Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), pos)


## Item 604: a car driven at 20 m/s in the same lane ahead. Fugitive goes round it and back in;
## careful follows it.
func _pass_slower(main: Node, me: Node, car: Node3D, drive, ring: Dictionary) -> void:
	for round in 2:
		var fugitive := round == 0
		me.drive_profile = 1 if fugitive else 2     # J once from here: Fugitive; the second time round: careful
		me.next_drive_profile()
		_check(drive.profile_name == ("Fugitive" if fugitive else "Careful"), "driving as %s" % drive.profile_name)
		var lead: Node3D = main.spawn_entity({"id": "base:sedan", "xform": _ring_ahead(main, car, drive, ring, 160.0), "transient": true})
		lead.autopilot = true
		var other := SelfDrive.new()
		other.use_profile(1)
		other._speed = 20.0 / 31.0
		await get_tree().physics_frame
		_check(other.start(main.city, lead, null), "the slow car drives (%s)" % other.ended)
		var passed_at := -1.0
		var back_in := false
		var behind_most := INF
		var states := {}
		for tick in 60 * 45:
			await get_tree().physics_frame
			var c: Vector3 = other.step(1.0 / 60.0, null)
			lead.in_throttle = c.x
			lead.in_steer = c.y
			lead.in_brake = c.z
			if me.self_drive == null:
				break
			states[drive.state] = true
			var fwd: Vector3 = (car.global_basis.z * Vector3(1, 0, 1)).normalized()
			var ahead_of := (car.global_position - lead.global_position).dot(fwd)
			behind_most = minf(behind_most, -ahead_of)
			if ahead_of > 15.0 and passed_at < 0:
				passed_at = tick / 60.0
			if passed_at > 0 and drive._pass_lane == 0.0 and absf((car.global_position - lead.global_position).dot(fwd.cross(Vector3.UP))) < 1.2:
				back_in = true
				break
			if not fugitive and tick > 60 * 30:
				break
		var speed: float = lead.linear_velocity.length()
		print("SELFDRIVE %s: slow car at %.1f m/s, states %s, passed at %.1f s, back in %s, health %d/%d" % [drive.profile_name, speed, states.keys(), passed_at, back_in, car.health, lead.health])
		if fugitive:
			_check(passed_at > 0 and back_in and states.has("PASS") and states.has("MERGE"), "Fugitive went round the slower car and back into its lane")
		else:
			_check(passed_at < 0 and not states.has("PASS") and behind_most > 3.0, "careful stayed behind it (%.1f m at the nearest)" % behind_most)
		_check(car.health >= 300 and lead.health >= 300 and me.self_drive == drive and speed > 15.0, "nobody touched, still driving")
		lead.queue_free()
		await get_tree().create_timer(1.0).timeout


# Same physical sedan and ring as the cruise check. Hold a real pedestrian
# in the lane, then introduce a solid barrier inside the braking distance.
func _recorder(main: Node, me: Node, car: Node3D, drive, ring: Dictionary) -> void:
	var rec = main.drive_recorder
	rec.folder = "res://.test/drive_%d" % Time.get_ticks_usec()
	var spot := _ring_ahead(main, car, drive, ring, 28.0)
	var person: Node = main.spawn_entity({"id": "base:pedestrian", "xform": spot,
		"path": [spot.origin], "transient": true, "armed": false})
	person._stop_left = 90.0
	for i in 60 * 15:
		await get_tree().physics_frame
		if not rec.events.is_empty() or me.self_drive == null:
			break
	var saw_person := false
	var passed := false
	for frame in rec.frames:
		passed = passed or frame.mode == "PASS"
		for item in frame.near:
			saw_person = saw_person or item.type == "person"
	print("RECORDER pedestrian ", rec.frames.back(), " events ", rec.events)
	_check(saw_person and not passed and drive.state == "WAIT", "pedestrian seen, waiting without passing")
	_check(rec.events.any(func(e): return e.event == "stuck"), "stuck marked")
	person.queue_free()
	for i in 60 * 8:
		await get_tree().physics_frame
		if car.linear_velocity.length() >= 10.0 or me.self_drive == null:
			break
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(10, 2, 0.4)
	wall.add_child(shape)
	main.add_child(wall)
	wall.global_transform = car.global_transform
	wall.global_position += car.global_basis.z * 4.5
	wall.rotate_y(0.25)
	print("RECORDER before impact ", rec.frames.back())
	for i in 60 * 8:
		await get_tree().physics_frame
		if me.self_drive == null:
			break
	print("RECORDER after impact ", rec.frames.back(), " events ", rec.events)
	_check(rec.events.any(func(e): return e.event == "collision"), "collision marked")
	_check(rec.frames.any(func(f): return f.near.any(func(n): return n.type == "wall")), "wall in corridor")
	if me.self_drive:
		Input.action_press("drive_back")
		await get_tree().physics_frame
		await get_tree().physics_frame
		Input.action_release("drive_back")
	_check(rec.events.back().event == "takeover", "pedal takeover marked")
	var report: String = rec.copy_report()
	print(report)
	rec.reap(true)
	var triggers := []
	for file in DirAccess.get_files_at(rec.folder):
		var data = JSON.parse_string(FileAccess.get_file_as_string(rec.folder.path_join(file)))
		if data != null:
			triggers.append(data.trigger)
			_check(not data.frames.is_empty() and data.frames.back().s - data.frames.front().s <= 60.0,
				"bounded %s save" % data.trigger)
	_check("collision" in triggers and "stuck" in triggers and "requested" in triggers, "independent JSON saves")
	_check(report.length() < 700 and report.replace("km/h", "").find("/") == -1 and report.find("\\") == -1,
		"short local report (%d characters)" % report.length())
	_check(rec.frames.size() >= 190 and rec.frames.size() <= 210, "ten samples a second")
	# Advance the recorder clock in a separate instance to exercise rollover without
	# waiting for a second trip. Never alter the saved road evidence.
	var history = preload("res://core/drive_recorder.gd").new()
	history.folder = rec.folder.path_join("rollover")
	history.begin()
	for i in 650:
		history.tick(drive, Vector3.ZERO, 0.1)
	history.reap(true)
	_check(history.frames.size() >= 599 and history.frames.size() <= 601 and history.frames.front().s >= 5.0,
		"rolling minute (%d samples)" % history.frames.size())
	print("RECORDER cost ", rec.total_us, " us total, ", rec.peak_us, " us peak over ", rec.clock, " s")
