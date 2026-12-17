extends Node
## Run tools/self_drive_check.tscn -- --solo --map=base:region --no-capture --seed=716 --weather=clear --rule=base:traffic=0
## Physical car, real entrance, N and map pin. Both directions on every
## segment are also checked without having to wait for two full laps.
var failures := 0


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
	for step in 60 * 20:
		await get_tree().physics_frame
		if me.self_drive == null:
			break
	var metres := spawn.distance_to(car.global_position)
	_check(metres > 145 and drive.way_name == "ring" and me.self_drive != null, "cruise %.0f m" % metres)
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
