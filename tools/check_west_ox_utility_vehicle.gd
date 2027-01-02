extends Node
## Run this scene with -- --solo --map=base:region. Repeat with --host --with-guest
## and --join=127.0.0.1 on a second copy, both on base:region. Use --farcar-make
## for headless checks (--farcar alone starts the game's own check, which quits). Faults: --break-wheel, --break=guest, --break=impact.
## Rendered runs: --pictures-before (legacy preview) or --pictures (registered truck).
const Vehicle := preload("res://core/vehicle.gd")
const Look := preload("res://core/look.gd")
const DOORS := ["door_fl", "door_fr", "door_rl", "door_rr"]
const MODEL := "west_ox_utility_vehicle"
const ID := "base:west_ox_utility_vehicle"
const AT := Vector3(2198, 0.8, -400)
var guest_ready := false
var guest_saw_damage := false
var main: Node
var pad: Vector3
var failures := 0
var finished := false


func _ready() -> void:
	Net.no_capture = true
	if "--pictures-before" in OS.get_cmdline_user_args():
		_legacy_preview()
	else:
		var def: Dictionary = Mods.defs.get(ID, {})
		var spec: Dictionary = Mods.data("figures").get(ID, {})
		if not _check(def.get("figure") == ID and def.get("color") == "#4a5233"
				and def.get("no_ambient", false) and Mods.menu_entries().has(def)
				and spec.get("model") == "models/" + MODEL + ".glb",
				"registered West Ox vehicle and own figure, olive paint, menu only"):
			_finish(false)
			return
	call_deferred("_run")
	get_tree().create_timer(90).timeout.connect(func(): _finish(false))


# Only the before pictures use the old stand-in. The playable checks require
# the definitions loaded by the game, including on a joining machine.
func _legacy_preview() -> void:
	var figures: Dictionary = Mods.data("figures")
	var spec: Dictionary = figures["base:sedan"].duplicate(true)
	spec.model = "models/" + MODEL + ".glb"
	figures[ID] = spec
	var truck: Dictionary = Mods.defs["base:army_truck"].duplicate(true)
	truck.merge({"id": ID, "figure": ID, "color": "#4a5233", "roof_color": "#aba786",
		"body_at": 0.32, "body": [1.9, 0.87, 4.9], "cabin": [1.8, 0.76, 2.0], "cabin_at": 0.0,
		"solid": [{"size": [1.8, 0.85, 1.4], "pos": [0, 1.6, -1.75]}]}, true)
	Mods.defs[ID] = truck


func _check(ok: bool, label: String) -> bool:
	print("WEST_OX ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1
	return ok


func _finish(ok: bool) -> void:
	if finished:
		return
	finished = true
	ok = ok and failures == 0
	print("WEST_OX_UTILITY_VEHICLE: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)


@rpc("any_peer", "reliable")
func _observe(damaged: bool) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() > 1:
		if damaged:
			guest_saw_damage = true
		else:
			guest_ready = true


func _inspect(car: Node) -> bool:
	if car.figure == null:
		return false
	var parts: Dictionary = car.figure.parts.duplicate()
	if "--break-wheel" in OS.get_cmdline_user_args():
		parts.erase("wheel_fl")
	for key in Mods.data("figures")[ID].parts:
		if not parts.get(key) is MeshInstance3D or parts[key].mesh == null:
			print("Missing ", key)
			return false
		if key.begins_with("wheel_"):
			if not parts[key].get_parent() is VehicleWheel3D:
				return false
		elif key != "chassis" and parts[key].get_parent() != parts.chassis:
			return false
	for key in Mods.data("figures")[ID].wheels:
		var signs: Array = Mods.data("figures")[ID].wheels[key]
		# Vehicle reparents the wheel and resets its transform during setup.
		var joint: Vector3 = parts.chassis.position + car.figure.rest_of(key).origin
		if joint.distance_to(Vector3(signs[0] * 0.84, 0.4, signs[1] * 1.55)) > 0.002:
			return false
	for role in ["paint", "glass", "headlight", "taillight"]:
		if not car.figure.roles.has(role):
			return false
	if not parts.has_all(["steering_wheel", "boot", "rear_window", "windscreen", "bonnet"] + DOORS):
		return false
	if car._wheels.size() != 4 or car._lamp_mats.size() != 2 or car._door_panels.size() != 4:
		return false
	for key in DOORS + ["windscreen", "rear_window"]:
		if car.figure.glass_of(key).is_empty():
			return false
	var masks := {}
	var shell: MeshInstance3D = parts.chassis
	for i in shell.mesh.get_surface_count():
		if shell.get_active_material(i) == car.figure.roles.paint:
			for c: Color in shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
				masks[roundi(c.a * 2)] = true
	var paint: ShaderMaterial = car.figure.roles.paint
	return masks.has_all([0, 1, 2]) and paint.get_shader_parameter("albedo") == Color("#4a5233")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var far := load("res://mods/base/models/" + MODEL + "_far.glb") as PackedScene
	if far == null:
		_finish(false)
		return
	var lod := far.instantiate()
	var meshes := lod.find_children("*", "MeshInstance3D", true, false)
	var valid: bool = meshes.size() == 1 and meshes[0].mesh.get_surface_count() == 1 and meshes[0].mesh.get_faces().size() <= 300
	if valid:
		print("WEST_OX far model ", meshes[0].mesh.get_faces().size() / 3, " triangles, one surface")
	lod.free()
	if not valid:
		_finish(false)
		return
	if "--pictures-before" in OS.get_cmdline_user_args() or "--pictures" in OS.get_cmdline_user_args():
		await _pictures()
		_finish(true)
		return
	me.position = main.ground(AT + Vector3(4, 1, 6))
	await get_tree().create_timer(2).timeout
	var at: Vector3 = main.ground(AT)
	var host := multiplayer.is_server()
	var paired := "--with-guest" in OS.get_cmdline_user_args()
	if host:
		while paired and not guest_ready:
			await get_tree().physics_frame
		main.spawn_entity({"id": ID, "xform": Transform3D(Basis(Vector3.UP, -PI / 2), at), "transient": true})
	else:
		_observe.rpc_id(1, false)
	var car: Node3D
	while car == null:
		await get_tree().physics_frame
		car = main.find_entity(ID, at, 6.0)
	if not _check(_inspect(car), "parts, joints, steering wheel, doors, panes, lamps and paint masks"):
		_finish(false)
		return
	if host:
		await get_tree().create_timer(2).timeout
		me.global_position = car.to_global(car.entrances[0]) + Vector3.UP*.12
		me.velocity = Vector3.ZERO
		me._use()
		await get_tree().create_timer(1).timeout
		if me.vehicle != car or car.figure.parts.steering_wheel.visible:
			_finish(false)
			return
		me.auto_drive = Vector3(1, 0, 0)
		await get_tree().create_timer(3).timeout
		me.auto_drive = Vector3(0, 0, 1)
		_check(at.x - car.global_position.x > 3, "player drove %.2f m" % (at.x - car.global_position.x))
		await _steps(45)
		me.auto_drive = null
		me._use()
		await _steps(12)
		_check(not me.in_car and car.figure.parts.steering_wheel.visible, "driver exits, parked wheel returns")
		car.hurt(60.0, 1, {"part": "windscreen"})
		car.hurt(300.0, 1, {"part": "door_rl"})
	while car.figure.parts.has("windscreen") or car.figure.parts.has("door_rl"):
		await get_tree().physics_frame
	var ok: bool = at.x - car.global_position.x > 3 and car.figure.parts.has("door_fl")
	if host:
		while paired and not guest_saw_damage:
			await get_tree().physics_frame
	elif ok:
		_observe.rpc_id(1, true)
		await get_tree().create_timer(0.5).timeout
	if ok and host and not paired:
		await _exercise()
	_finish(ok)


func _box(parent: Node, center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	body.position = center
	parent.add_child(body)


func _road(parent: Node) -> void:
	_box(parent, pad - Vector3.UP*.5, Vector3(50, 1, 100))
	var distance := 40 if "--break=impact" in OS.get_cmdline_user_args() else 12
	_box(parent, pad + Vector3(0, 1.5, distance), Vector3(24, 3, .5))


func _exercise() -> void:
	var me = main.local_player()
	pad = Vector3(AT.x, 320, AT.z)
	_road(main)
	var car: Vehicle = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.IDENTITY, pad + Vector3.UP*.09), "transient": true})
	await _steps(100)
	if not _check(car.entrances.size() == 4 and car.seats.size() == 3, "four entrances and three riders"):
		return
	var far = car.far_car
	_check(far != null and far.on and far.far.mesh.get_surface_count() == 1
		and far.far.visibility_range_begin == 60 and car.figure.parts.chassis.visibility_range_end == 60,
		"parked far copy at 60 m")
	for i in 4:
		var panel: Node3D = car.figure.parts[DOORS[i]]
		var door := car.to_global(car.entrances[i])
		me.global_position = door + Vector3.UP*.12 + car.global_basis.x * signf(car.entrances[i].x)*.3
		me.velocity = Vector3.ZERO
		me.look_at(Vector3(door.x, me.global_position.y, door.z))
		car.doors_open = true
		var opened := not panel.visible
		var offer = me.use_pick()
		me._use()
		await _steps(24)
		car.doors_open = false
		var boarded: bool = me.in_car and me.vehicle == car and (car.driver_id == 1 if i == 0 else car.seat_of(1) >= 0)
		if i == 0:
			_check(far != null and not far.on, "occupied truck uses full figure")
		if me.in_car:
			me._use()
		await _steps(12)
		var offered: bool = offer[1] == car and offer[0] == ("car" if i == 0 else "ride")
		_check(offered and opened and panel.visible and boarded and not me.in_car, DOORS[i] + " opens, boards and exits")
	me.global_position = pad + Vector3(0, .2, -15)
	car.autopilot = true
	for hour in [13.0, 23.0]:
		Rules.set_value("base:time_of_day", hour)
		main.apply_light(hour)
		await _steps(12)
		var lit: bool = hour == 23
		_check(car.lights_on == lit and car._beam.visible == lit and Look.is_glowing(car.figure.roles.headlight) == lit
			and Look.is_glowing(car.figure.roles.taillight) == lit, "headlights, tails and beam at %d:00" % hour)
	# 135 steps left the truck 0.3 m short of the wall, still rolling, so it waits for the blow itself.
	# With the wall moved (--break=impact) it runs on past the 11 m below.
	car.in_throttle = 1.0
	for i in 240:
		await get_tree().physics_frame
		if car.health < car.full_health:
			break
	await _steps(30)
	_check(car.health < car.full_health and car.position.z - pad.z > 3 and car.position.z - pad.z < 11,
		"wall impact at %.2f m, health %.1f" % [car.position.z - pad.z, car.health])
	_damage(car, 1)
	await _steps(12)
	_check(_broken(car) and not car._wheels.wheel_rl.use_as_traction, "broken glass, lost door and disabled wheel")
	car.queue_free()
	await _steps(4)
	await _guest()


func _damage(car: Vehicle, by: int) -> void:
	car.hurt(26, by, {"part": "door_fr"})
	car.hurt(60, by, {"part": "windscreen"})
	car.hurt(300, by, {"part": "door_rl"})
	car.hurt(160, by, {"part": "wheel_rl"})


func _broken(car: Vehicle) -> bool:
	return car.figure.paneless.has("door_fr") and car.figure.parts.has("door_fl") \
		and car.has_lost("windscreen") and car.has_lost("door_rl") and car.has_lost("wheel_rl") \
		and not car.figure.parts.has("windscreen") and not car.figure.parts.has("door_rl") \
		and not car.figure.parts.has("wheel_rl")


func _guest() -> void:
	var server := ENetMultiplayerPeer.new()
	server.set_bind_ip("127.0.0.1")
	var client := ENetMultiplayerPeer.new()
	if not _check(server.create_server(0, 1) == OK and client.create_client("127.0.0.1", server.host.get_local_port()) == OK, "guest loopback"):
		return
	var view := SubViewport.new()
	view.own_world_3d = true
	add_child(view)
	var remote := preload("res://core/net.gd").new()
	view.add_child(remote)
	var host_api := SceneMultiplayer.new()
	var guest_api := SceneMultiplayer.new()
	get_tree().set_multiplayer(host_api, Net.get_path())
	get_tree().set_multiplayer(guest_api, remote.get_path())
	host_api.multiplayer_peer = server
	guest_api.multiplayer_peer = client
	_road(view)
	var body := Vehicle.new()
	var copy := Vehicle.new()
	for v in [body, copy]:
		v.setup(Mods.defs[ID], {"xform": Transform3D(Basis.IDENTITY, pad + Vector3.UP*.09)})
	Net.add_child(body)
	remote.add_child(copy)
	copy.remove_from_group("vehicles")
	var peer := client.get_unique_id()
	var guest = main._spawn_player([peer, pad.x+1.6, pad.y+.1, pad.z])
	main.players.add_child(guest)
	guest.collision_layer = 0
	guest.collision_mask = 0
	body.set_meta("spawned_by", 1)
	await _steps(50)
	var connected := host_api.get_peers().has(peer) and guest_api.get_peers().has(1)
	var rode := false
	var drove := false
	var impact := false
	if connected:
		var me = main.local_player()
		me.position = body.to_global(body.entrances[0])
		me._get_in(body, false)
		await _steps(16)
		copy.rpc_id(1, "request_ride", 2)
		await _steps(24)
		me.auto_drive = Vector3(.7, 0, 0)
		await _steps(60)
		me.auto_drive = Vector3(0, 0, 1)
		await _steps(35)
		rode = body.seat_of(peer) == 2 and copy.seat_of(peer) == 2 and copy.driver_id == 1 and copy.position.z-pad.z > .6 and copy.position.distance_to(body.position) < 1.0
		copy.rpc_id(1, "request_leave_seat")
		me.auto_drive = null
		if me.in_car:
			me._use()
		me.position = pad + Vector3(0, .2, -15)
		await _steps(20)
		guest.position = body.to_global(body.entrances[0])
		copy.rpc_id(1, "request_enter")
		await _steps(25)
		var start := body.position
		var health := body.health
		for i in 135:
			if "--break=guest" not in OS.get_cmdline_user_args():
				copy.drive(1.0, 0, 0)
			await get_tree().physics_frame
		drove = body.driver_id == peer and copy.driver_id == peer and body.seat_of(peer) == -1 and body.net_seq > 0 and body.position.distance_to(start) > 2 and copy.position.distance_to(start) > 2
		impact = body.health < health and copy.health == body.health and copy.lost == body.lost
		_check(impact and copy.lights_on and copy._beam.visible, "guest sees impact and lights, health %.1f" % copy.health)
		copy.rpc_id(1, "request_exit")
		await _steps(15)
	_check(connected and rode and drove and body.driver_id == 0, "guest rides and drives (connected %s ride %s drive %s)" % [connected, rode, drove])
	# Only damage the authoritative car. Check the passenger-side glass and the
	# actual meshes on the other peer as well as the synchronized properties.
	_damage(body, peer)
	await _steps(30)
	var damaged := copy.health == body.health and _broken(copy) and _broken(body)
	body.hurt(body.full_health*2, peer, {"part":"chassis"})
	await _steps(30)
	_check(damaged and copy.wrecked and copy.fire == 1, "guest sees broken panes, lost door and wheel, then fire")
	guest.free()
	copy.free()
	body.free()
	client.close()
	server.close()
	get_tree().set_multiplayer(null, Net.get_path())
	get_tree().set_multiplayer(null, remote.get_path())
	view.queue_free()


func _steps(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _pictures() -> void:
	if not _check(DisplayServer.get_name() != "headless", "rendered viewport"):
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	main.local_player().position = main.ground(AT + Vector3(-12, 1, 0))
	await _steps(120)
	var at: Vector3 = main.ground(AT)
	var car: Vehicle = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.IDENTITY, at + Vector3.UP*.09), "transient": true})
	if not _check(car != null and car.figure != null, "picture vehicle"):
		return
	car.autopilot = true
	await _steps(60)
	car.freeze = true      # it rolled downhill between the day and the night picture
	var camera := Camera3D.new()
	main.add_child(camera)
	camera.fov = 39
	camera.look_at_from_position(at + Vector3(4.95, 2.93, 6.2), at + Vector3.UP*.94)
	camera.make_current()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var stage := "before" if "--pictures-before" in OS.get_cmdline_user_args() else "after"
	for hour in [13.0, 23.0]:
		Rules.set_value("base:time_of_day", hour)
		main.apply_light(hour)
		await _steps(75)
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "res://.test/west_ox_%s_%d.png" % [stage, hour]
		_check(img.save_png(file) == OK and car.lights_on == (hour > 18), file)
		var times := []
		var last := Time.get_ticks_usec()
		for i in 60:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			times.append((now-last)*.001)
			last = now
		times.sort()
		print("WEST_OX ", hour, " median frame ms ", times[30], " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
