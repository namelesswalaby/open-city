extends Node
## Drive one surveyed road with the actual player, pin and N.
## godot --headless --fixed-fps 60 --path . tools/oxgate_drive.tscn -- --solo --map=base:region --trip=row_2_1 --no-capture
## For consecutive drives, use comma-separated names. Add --reverse for the opposite direction.

func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


var failed := false


func finish(ok: bool, message: String) -> void:
	print("OXGATE_DRIVE: ", "PASS " if ok else "FAIL ", message)
	failed = failed or not ok


func run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node = main.local_player()
	var city: Node = main.city
	var name_of_road := "row_2_1"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trip="):
			name_of_road = arg.get_slice("=", 1)
	for trip in name_of_road.split(","):
		await drive_road(main, me, city, trip)
	get_tree().quit(1 if failed else 0)


func drive_road(main: Node, me: Node, city: Node, name_of_road: String) -> void:
	var road: Dictionary = {}
	for w: Dictionary in city.ways.list:
		if w.name == name_of_road:
			road = w
	if road.is_empty():
		finish(false, "missing " + name_of_road)
		return
	var keys: Array = road["keys"].duplicate()
	if "--reverse" in OS.get_cmdline_user_args():
		keys.reverse()
	var a: Vector3 = city.corner_pos(keys[0])
	var b: Vector3 = city.corner_pos(keys[1])
	var along := ((b - a) * Vector3(1, 0, 1)).normalized()
	var side := along.cross(Vector3.UP)
	var spawn := a.lerp(b, 0.58) + side * float(city.ways.lane_offset(road, 1))
	spawn.y = city.road_height(keys[0], keys[1], spawn.x, spawn.z) + 0.9
	me.velocity = Vector3.ZERO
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
	if me.vehicle != car:
		finish(false, "could not enter sedan")
		return
	if me.cam == null:
		me.make_view()
	var pin: Vector3 = city.corner_pos(keys[-1]).lerp(city.corner_pos(keys[-2]), 0.35)
	main.map_view.set_waypoint(pin)
	var n := InputEventKey.new()
	n.keycode = KEY_N
	n.physical_keycode = KEY_N
	n.pressed = true
	me._unhandled_input(n)
	var drive = me.self_drive
	if drive == null:
		finish(false, "N did not engage")
		return
	car.body_entered.connect(func(other: Node):
		if other.get("def_id") != null:
			print("OXGATE_CONTACT ", other.get("def_id"), " at ", car.global_position, " ", drive.state))
	var seen := {}
	var peak_at := spawn
	var wheel_limit: float = road.width * 0.5 + road.get("shoulder", 0.0)
	var start_health: float = car.health
	var longest := 0.0
	var metres := 0.0
	var previous := car.global_position
	for frame in 60 * 600:
		await get_tree().physics_frame
		var pos: Vector3 = car.global_position
		metres += pos.distance_to(previous)
		previous = pos
		var hit: Dictionary = city.on_road(pos)
		if not hit.is_empty():
			if hit.off > longest:
				longest = hit.off
				peak_at = pos
				if longest > wheel_limit:
					print("OXGATE_EDGE ", frame, " ", pos, " ", drive.state, " ", longest)
			if keys.has(hit.ends[0]) and keys.has(hit.ends[1]):
				seen[mini(keys.find(hit.ends[0]), keys.find(hit.ends[1]))] = true
		if frame % 1800 == 0:
			print("OXGATE_TRIP ", frame, " ", pos, " ", drive.state, " ", seen.size())
			if drive.state == "WAIT":
				var lead = drive.get("_ahead")
				print("OXGATE_WAIT room ", drive.get("_room"), " solid ", city.solid_at(pos + car.global_basis.z * 10.0),
					" lead ", lead.get("def_id") if is_instance_valid(lead) else "none",
					" at ", lead.global_position if is_instance_valid(lead) else Vector3.ZERO)
		if me.self_drive == null:
			break
	var gap := pin.distance_to(car.global_position)
	var result := "%s %s %.0f m, %d/%d stretches, %.1f m from pin, max offset %.2f m, health %.0f to %.0f" % [
		name_of_road, drive.ended, metres, seen.size(), keys.size()-1, gap, longest, start_health, car.health]
	print("OXGATE_PEAK ", peak_at)
	finish(drive.ended == "Waypoint reached" and gap < 18.0 and seen.size() == keys.size()-1
		and longest < wheel_limit and car.health >= start_health, result)
	main.map_view.clear_waypoint()
	if me.vehicle == car:
		me._use(true)
	await get_tree().physics_frame
	if is_instance_valid(car):
		car.queue_free()
	await get_tree().physics_frame
