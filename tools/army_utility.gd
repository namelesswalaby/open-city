extends Node
## --host --map=base:region [--break=wheel|guest]. --pictures on a rendered run
## records the lamps and matched frame samples under .test, outside the commit.
const ID := "base:army_utility"
const TRUCK := "base:army_truck"
const Vehicle := preload("res://core/vehicle.gd")
const DOORS := ["door_fl", "door_fr", "door_rl", "door_rr"]
var pad: Vector3
var main: Node
var failures := 0
var checks := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> bool:
	checks += 1
	print("ARMY_UTILITY ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1
	return ok


func _finish() -> void:
	print("ARMY_UTILITY: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)


func _steps(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _ground(parent: Node, at: Vector3, basis: Basis, size: Vector3) -> void:
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	floor_body.add_child(shape)
	floor_body.transform = Transform3D(basis, at - basis.y * size.y * .5)
	parent.add_child(floor_body)
	if DisplayServer.get_name() != "headless":
		var slab := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = size
		slab.mesh = mesh
		var surface := StandardMaterial3D.new()
		surface.albedo_color = Color("#666866")
		slab.material_override = surface
		floor_body.add_child(slab)


func _spawn(id: String, at: Vector3, basis := Basis.IDENTITY) -> Vehicle:
	return main.spawn_entity({"id": id, "xform": Transform3D(basis, at + basis.y*.09), "transient": true})


func _run() -> void:
	if not _check(Mods.defs.has(ID) and Mods.menu_entries().has(Mods.defs[ID]) and
			Mods.defs[ID].get("no_ambient", false), "menu vehicle registered, ambient off"):
		_finish()
		return
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	pad = main.local_player().position
	pad.y = 320
	_ground(main, pad, Basis.IDENTITY, Vector3(170, 1, 200))
	var car := _spawn(ID, pad)
	await _steps(75)
	if not _check(car != null and car.figure != null and car.figure.parts.size() >= 21, "spawn with figure"):
		_finish()
		return
	_paint(car)
	if "--pictures" in OS.get_cmdline_user_args():
		await _pictures(car)
		_finish()
		return
	await _entries(car)
	car.queue_free()
	await _steps(3)
	await _road()
	await _guest()
	await _damage()
	# A script error in a coroutine must not let an incomplete run pass.
	_check(checks == 21, "completed %d of 21 checks" % checks)
	_finish()


func _paint(car: Vehicle) -> void:
	var mask := [0, 0, 0]
	var shell: MeshInstance3D = car.figure.parts["chassis"]
	var mat: ShaderMaterial = car.figure.roles.get("paint")
	for i in shell.mesh.get_surface_count():
		if shell.get_active_material(i) == mat:
			var colors = shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
			if colors != null:
				for c: Color in colors:
					mask[roundi(c.a*2)] += 1
	_check(mat != null and mat.shader.code.contains("roof.rgb") and not mask.has(0)
		and car.figure.roles.has_all(["glass", "headlight", "taillight"]) and car._lamps.size() == 4,
		"paint corners plain/roof/body %s, glass, lamps and roof bar" % [mask])


func _entries(car: Vehicle) -> void:
	var me = main.local_player()
	if not _check(car.entrances.size() == 4 and car.seats.size() == 3, "four entrances and three riders"):
		return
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
		if me.in_car:
			me._use()
		await _steps(12)
		var offered: bool = offer[1] == car and offer[0] == ("car" if i == 0 else "ride")
		_check(offered and opened and panel.visible and boarded and not me.in_car, "%s opens, enters as %s and exits" %
			[DOORS[i], "driver" if i == 0 else "rider"])
	me.global_position = pad + Vector3(0, .2, -15)


func _road() -> void:
	var car := _spawn(ID, pad)
	var truck := _spawn(TRUCK, pad + Vector3(-28, 0, 0))
	var roll := _spawn(ID, pad + Vector3(36, 0, 0))
	# Start at a speed between the expected terminal speeds. Full throttle
	# should slow the utility down and accelerate the lighter sports coupe.
	var runway := pad + Vector3(-120, 0, 0)
	_ground(main, runway + Vector3(0, 0, 175), Basis.IDENTITY, Vector3(35, 1, 400))
	var fast := _spawn("base:switchback", runway)
	var tender := _spawn(ID, runway + Vector3(9, 0, 0))
	var slope := Basis(Vector3.RIGHT, deg_to_rad(-39))
	var hill := pad + Vector3(58, 28, 0)
	_ground(main, hill, slope, Vector3(24, 1, 64))
	var climber := _spawn(ID, hill, slope)
	var sedan := _spawn("base:sedan", hill + Vector3(8, 0, 0), slope)
	await _steps(50)
	for v in [sedan, climber]:
		v.linear_velocity = Vector3.ZERO
		v.angular_velocity = Vector3.ZERO
	var start := climber.position
	var other := sedan.position
	for v in [fast, tender]:
		v.linear_velocity = Vector3(0, 0, 77)
	for v in [car, truck, climber, sedan, fast, tender]:
		v.autopilot = true
		v.in_throttle = 1.0
	roll.linear_velocity = Vector3(-4, 5.4, 0)
	roll.angular_velocity = Vector3(0, 0, 6.2)
	var low := 1.0
	var arcs := [0.0, 0.0]
	var bends := [0.0, 0.0]
	var pair := [car, truck]
	for tick in 250:
		await get_tree().physics_frame
		low = minf(low, roll.global_basis.y.y)
		if tick == 65:
			_check(car.position.z-pad.z > 2 and car.linear_velocity.z > 4, "drives %.2f m" % (car.position.z-pad.z))
		if tick >= 65 and tick < 145:
			for i in 2:
				var v: Vehicle = pair[i]
				v.in_throttle = clampf((5.0-v.linear_velocity.length())*.4, 0, 1)
				v.in_steer = 1
				if tick >= 95:
					arcs[i] += v.linear_velocity.length()
					bends[i] += absf(v.angular_velocity.y)
		if tick == 145:
			for v in pair:
				v.in_throttle = 0
				v.in_brake = 1
				v.in_steer = 0
	var radius: float = arcs[0]/maxf(bends[0], .001)
	var wide: float = arcs[1]/maxf(bends[1], .001)
	_check(bends.min() > 5 and radius < wide, "turn radii utility %.2f m, truck %.2f m" % [radius, wide])
	_check(car.linear_velocity.length() < .5, "brakes to %.2f m/s" % car.linear_velocity.length())
	var rise := climber.position.y-start.y
	var saloon := sedan.position.y-other.y
	_check(rise > 1 and saloon < .2, "39 degree rise utility %.2f m, sedan %.2f m" % [rise, saloon])
	_check(low < -.7 and roll.global_basis.y.y > .92 and not roll.wrecked,
		"roll and recovery min up %.2f, final %.2f" % [low, roll.global_basis.y.y])
	_check(tender.linear_velocity.z < 76.5 and fast.linear_velocity.z > 77.5 and tender.linear_velocity.z > 65,
		"full throttle from 77 m/s, utility %.2f m/s, Switchback %.2f m/s" % [tender.linear_velocity.z, fast.linear_velocity.z])
	for v in [car, truck, roll, sedan, climber, fast, tender]:
		v.queue_free()
	await _steps(4)


func _damage() -> void:
	var v := _spawn(ID, pad)
	await _steps(45)
	v.hurt(45, 1, {"part":"bonnet"})
	v.hurt(26, 1, {"part":"door_fr"})
	await _steps(8)
	_check(v.figure.dented.has("bonnet") and v.figure.paneless.has("door_fr"), "bonnet dents, door glass breaks")
	v.hurt(150, 1, {"part":"door_fl"})
	var wheel: VehicleWheel3D = v._wheels["wheel_rl"]
	var hit := 10 if "--break=wheel" in OS.get_cmdline_user_args() else 160
	v.hurt(hit, 1, {"part":"wheel_rl"})
	await _steps(10)
	_check(v.has_lost("door_fl") and not v.figure.parts.has("door_fl"), "door comes off")
	_check(v.has_lost("wheel_rl") and not v.figure.parts.has("wheel_rl") and not wheel.use_as_traction
		and wheel.has_meta("bare"), "wheel comes off and loses drive")
	v.hurt(v.full_health*2, 1, {"part":"chassis"})
	await _steps(8)
	_check(v.wrecked and v.fire == 1, "burns")


# Exercise the real vehicle RPCs and NetBody synchronizers over loopback. Net.sender()
# reads its own MultiplayerAPI, so root the private host branch at Net. Only this
# pair of cars is replicated. The guest's predicted wheels need their own world.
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
	_ground(view, pad, Basis.IDENTITY, Vector3(170, 1, 200))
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
		for i in 85:
			if "--break=guest" not in OS.get_cmdline_user_args():
				copy.drive(.85, .12, 0)
			await get_tree().physics_frame
		drove = body.driver_id == peer and copy.driver_id == peer and body.seat_of(peer) == -1 and body.net_seq > 0 and body.position.distance_to(start) > 2 and copy.position.distance_to(start) > 2
		copy.rpc_id(1, "request_exit")
		await _steps(15)
	_check(connected and rode and drove and body.driver_id == 0, "guest rides and drives (connected %s ride %s drive %s)" % [connected, rode, drove])
	# Only damage the authoritative car. Check the passenger-side glass and the
	# actual meshes on the other peer as well as the synchronized properties.
	body.hurt(45, peer, {"part":"bonnet"})
	body.hurt(26, peer, {"part":"door_fr"})
	body.hurt(150, peer, {"part":"door_fl"})
	body.hurt(160, peer, {"part":"wheel_rl"})
	await _steps(30)
	var damaged: bool = copy.health == body.health and copy.health < copy.full_health \
		and copy.figure.dented.has("bonnet") and copy.figure.paneless.has("door_fr") \
		and copy.has_lost("door_fl") and not copy.figure.parts.has("door_fl") \
		and copy.has_lost("wheel_rl") and not copy.figure.parts.has("wheel_rl")
	body.hurt(body.full_health*2, peer, {"part":"chassis"})
	await _steps(30)
	_check(damaged and copy.wrecked and copy.fire == 1, "guest sees dent, broken pane, lost door and wheel, then fire")
	guest.free()
	copy.free()
	body.free()
	client.close()
	server.close()
	get_tree().set_multiplayer(null, Net.get_path())
	get_tree().set_multiplayer(null, remote.get_path())
	view.queue_free()


func _pictures(car: Vehicle) -> void:
	var camera := Camera3D.new()
	main.add_child(camera)
	camera.fov = 39
	camera.look_at_from_position(pad + Vector3(4.95, 2.93, 6.2), pad + Vector3.UP*.94)
	camera.make_current()
	main.local_player().position = pad + Vector3(-15, .12, 0)
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var truck := _spawn(TRUCK, pad + Vector3(12, 0, 0))
	car.autopilot = true
	truck.autopilot = true
	await _steps(70)
	for hour in [13.0, 23.0]:
		Rules.set_value("base:time_of_day", hour)
		main.apply_light(hour)
		await _steps(45)
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "res://.test/utility_%s.png" % ("day" if hour < 18 else "night")
		_check(img.save_png(file) == OK and car.lights_on == (hour > 18), "lamp picture " + file)
	Rules.set_value("base:time_of_day", 13.0)
	main.apply_light(13)
	for v in [truck, car]:
		var triangles := 0
		for piece in v.figure.parts.values():
			if piece is MeshInstance3D:
				triangles += piece.mesh.get_faces().size()/3
		for other in [truck, car]:
			other.visible = other == v
		camera.position = v.position + Vector3(4.95, 2.93, 6.2)
		for i in 45:
			await RenderingServer.frame_post_draw
		var times := []
		var last := Time.get_ticks_usec()
		for i in 120:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			times.append((now-last)*.001)
			last = now
		times.sort()
		print("ARMY_UTILITY frame %s %d model triangles, median %.3f ms p95 %.3f ms" % [v.def_id, triangles, times[60], times[114]])
