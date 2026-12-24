extends Node
## Run tools/pass_check.tscn -- --solo --map=base:region --no-capture --seed=716 --weather=clear --rule=base:traffic=0
## A stalled car on the Collar, both other lanes occupied, then free the passing lane.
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
	var spawn := a.lerp(b, 0.18) + side * float(city.ways.lane_offset(ring, 1))
	spawn.y = city.road_height(keys[34], keys[35], spawn.x, spawn.z) + 0.9
	me.global_position = spawn + side * 2.3
	city.refresh(true)
	for frame in 1800:
		if city.ground_ready(spawn):
			break
		await get_tree().physics_frame
	await get_tree().create_timer(1.3).timeout
	var xf := Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), spawn)
	var car: Node3D = main.spawn_entity({"id": "base:borg_220" if "--borg" in OS.get_cmdline_user_args() else "example_car:kestrel", "xform": xf, "transient": true})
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
	var stops := []
	for lane in [0,1,2]:
		var p := a.lerp(b,0.75) + side * float(city.ways.lane_offset(ring,lane))
		p.y = city.road_height(keys[34],keys[35],p.x,p.z)+0.44
		var obstacle = main.spawn_entity({"id":"base:sedan","transient":true,"xform":Transform3D(xf.basis,p)})
		obstacle.freeze = true
		stops.append(obstacle)
	me._unhandled_input(n)
	var pilot = me.self_drive
	_check(pilot != null,"driver engaged")
	if pilot == null:
		get_tree().quit(2)
		return
	var previous := ""
	var blocker: Vector3 = stops[1].global_position
	var offset := 0.0
	var nearest := INF
	var hp = car.health
	for frame in 60*25:
		await get_tree().physics_frame
		var delta_pos: Vector3 = car.global_position - blocker
		var x := delta_pos.dot(along)
		var y := delta_pos.dot(side)
		nearest = minf(nearest,delta_pos.length())
		if frame % 120 == 0 or pilot.state != previous:
			print("LANE %5.2f %s  forward %.1f lateral %.1f speed %.1f health %.0f"%[frame/60.0,pilot.state,x,y,car.linear_velocity.length(),car.health])
			previous = pilot.state
		if frame == 60*10:
			_check(x < -4.0 and absf(y) < 1.0 and car.linear_velocity.length() < 0.6, "waits with both other lanes blocked")
			stops[2].queue_free()
		if absf(x) < 2.5:
			offset = maxf(offset,-y)
		if x > 34.0:
			break
	var end: Vector3 = car.global_position-blocker
	_check(offset > 2.6 and nearest>2.5 and hp==car.health,"passes the obstacle undamaged, nearest centres %.2f"%nearest)
	_check(end.dot(along)>30 and absf(end.dot(side))<1.6 and me.self_drive!=null,"back in the through lane")
	print("PASSING: ", "PASS" if failures == 0 else "FAIL")
	main.quit_quietly(0 if failures == 0 else 2)
