extends Node3D
## --host --map=base:region [--break=wheel|--break=guest]
## Flat, equal lanes for handling. A second physics world and an ENet peer in
## this process exercise the real vehicle RPCs, Sync, NetBody and prediction.
## Windowed --pictures instead uses the live region and writes under .test/.
const Vehicle := preload("res://core/vehicle.gd")
const HATCH := "base:hatchback"
const SALOON := "base:sedan"
var players := Node.new()
var failed := false
var args := OS.get_cmdline_user_args()


class Occupant extends CharacterBody3D:
	var figure: Node3D
	var in_car := false  # the witness check reads this as the guest gets in


func check(label: String, ok: bool) -> void:
	print("HATCHBACK ", label, ": ", "PASS" if ok else "FAIL")
	failed = failed or not ok


func finish() -> void:
	print("HATCHBACK: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	if "--pictures" in args:
		players.free()
		await pictures()
		return
	add_child(players)
	check("registered vehicle and figure", Mods.defs.has(HATCH) and Mods.data("figures").has(HATCH))
	if failed:
		finish()
		return
	var spec: Dictionary = Mods.defs[HATCH]
	check("traffic", spec.kind == "vehicle" and not spec.has("no_ambient") and is_equal_approx(spec.get("traffic_share", 0), 0.4))
	road(self)
	var car := spawn(self, HATCH)
	if car.figure == null:
		check("spawn with model", false)
		finish()
		return
	check("sound and mass", car.sound_set == "base:car" and is_equal_approx(car.sound_pitch, 1.12) and absf(car.mass - 880) < 10)
	var parts: Dictionary = Mods.data("figures")[SALOON].parts
	check("sedan part set", car.figure.parts.has_all(parts.keys()) and car._wheels.size() == 4)
	if failed:
		finish()
		return
	inspect_paint(car)
	var doors := ["door_fl", "door_fr", "door_rl", "door_rr"]
	car.doors_open = true
	var open := doors.all(func(k): return not car.figure.parts[k].visible)
	car.doors_open = false
	check("four doors open and close", open and doors.all(func(k): return car.figure.parts[k].visible))
	await ticks(45)
	check("driver door", car.door_role(car.to_global(Vector3(1.25, 0.7, 0.2))) == "drive")
	check("passenger door", car.door_role(car.to_global(Vector3(-1.25, 0.7, 0.2))) == "ride")
	car.queue_free()
	await ticks(2)
	# Preserve the normal 1/60 s step while speeding up the straight.
	Engine.physics_ticks_per_second = 480
	Engine.time_scale = 8
	var sedan := await trial(SALOON)
	var hatch := await trial(HATCH)
	Engine.time_scale = 1
	Engine.physics_ticks_per_second = 60
	check("lower terminal speed", hatch.top > 20 and hatch.top < sedan.top * 0.94)
	check("tighter turn", hatch.radius > 1 and hatch.radius < sedan.radius * 0.9)
	check("faster steering response", hatch.lock > sedan.lock * 1.1)
	check("shorter stop", hatch.stop > 0 and hatch.stop < sedan.stop * 0.95)
	check("guest rides and drives", await guest())
	await damage(spawn(self, HATCH))
	# Let the glass sound and particles finish before quitting.
	await ticks(135)
	finish()


func ticks(count: int) -> void:
	for i in count:
		await get_tree().physics_frame


func road(parent: Node) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 8000)
	shape.shape = box
	body.add_child(shape)
	body.position.y = -0.5
	parent.add_child(body)


func spawn(parent: Node, id: String) -> Vehicle:
	var car := Vehicle.new()
	car.setup(Mods.defs[id], {"id": id, "xform": Transform3D(Basis.IDENTITY, Vector3.UP * 0.15)})
	parent.add_child(car)
	return car


func inspect_paint(car: Vehicle) -> void:
	var fig := car.figure
	var mask := [0, 0, 0]
	var shell: MeshInstance3D = fig.parts.chassis
	var paint: ShaderMaterial = fig.roles.get("paint")
	for i in shell.mesh.get_surface_count():
		if shell.get_active_material(i) == paint:
			for c: Color in shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
				mask[roundi(c.a * 2)] += 1
	check("bare, roof, body corners %s" % str(mask), not mask.has(0) and paint.get_shader_parameter("roof") is Color)
	check("lamp and glass roles", fig.roles.has_all(["headlight", "taillight", "glass"]) and car.lights_look.cones.size() == 2)
	var far := Mods.model(Mods.model_path(Mods.defs[HATCH].mod_dir, "models/hatchback_far.glb"))
	check("far model", far != null and far.find_children("*", "MeshInstance3D", true, false).size() == 1)
	if far:
		far.free()


func trial(id: String) -> Dictionary:
	var car := spawn(self, id)
	await ticks(60)
	car.request_enter()
	check(id + " enters", car.driver_id == 1)
	car.drive(1, 0, 0)
	await ticks(60 * 40)
	var before := car.linear_velocity.z
	await ticks(60 * 5)
	var top := car.linear_velocity.z
	check(id + " reaches steady speed", absf(top - before) < 1.0 and top > 20)
	car.queue_free()
	await ticks(2)
	car = spawn(self, id)
	await ticks(60)
	car.request_enter()
	car.drive(1, 0, 0)
	for i in 300:
		await ticks(1)
		if car.linear_velocity.z >= 12:
			break
	check(id + " drives to 12 m/s", absf(car.linear_velocity.z - 12) < 0.2)
	var start := car.position
	car.drive(0, 0, 1)
	for i in 240:
		await ticks(1)
		if car.linear_velocity.length() < 0.1:
			break
	var stop := car.position.distance_to(start)
	check(id + " stops", car.linear_velocity.length() < 0.1)
	# Same corner entry speed, compare arc length per radian after turn-in.
	car.drive(1, 0, 0)
	for i in 180:
		await ticks(1)
		if car.linear_velocity.z >= 5:
			break
	car.drive(0.25, 1, 0)
	await ticks(10)
	var lock := car.steering
	await ticks(20)
	var arc := 0.0
	var angle := 0.0
	for i in 60:
		arc += car.linear_velocity.length() / 60
		angle += car.angular_velocity.y / 60
		await ticks(1)
	check(id + " turns upright", angle > 0.5 and car.basis.y.y > 0.9)
	var radius := arc / maxf(0.001, angle)
	print("%s: %.2f m/s terminal, %.2f m stop, %.2f m radius, %.3f rad after 10 ticks" % [id, top, stop, radius, lock])
	car.queue_free()
	await ticks(2)
	return {"top": top, "radius": radius, "stop": stop, "lock": lock}


func damage(car: Vehicle) -> void:
	var fig := car.figure
	car.hurt(35, 1, {"part": "bonnet"})
	await ticks(3)
	check("bonnet dent", fig.dented.get("bonnet", 0) == 1)
	car.hurt(45, 1, {"part": "door_fr"})
	car.hurt(60, 1, {"part": "windscreen"})
	await ticks(3)
	check("glass breaks", fig.paneless.has("door_fr") and not fig.parts.has("windscreen") and fig.shattered > 0)
	car.hurt(100, 1, {"part": "door_fl"})
	check("door detaches", car.has_lost("door_fl") and not fig.parts.has("door_fl"))
	var wheel: VehicleWheel3D = car._wheels.wheel_rl
	car.hurt(100, 1, {"part": "wheel_rl", "sever": not "--break=wheel" in args})
	check("wheel detaches", car.has_lost("wheel_rl") and not fig.parts.has("wheel_rl") and wheel.has_meta("bare") and not wheel.use_as_traction)
	car.hurt(car.full_health, 1, {})
	check("wreck burns", car.wrecked and car.fire == 1)


func guest() -> bool:
	# A dedicated default API keeps Net.sender() on the host while leaving
	# the lobby's autoload handshake out of this vehicle-only fixture.
	var server := ENetMultiplayerPeer.new()
	server.set_bind_ip("127.0.0.1")
	if server.create_server(0, 1) != OK:
		return false
	var host := SceneMultiplayer.new()
	get_tree().set_multiplayer(host)
	host.multiplayer_peer = server
	var viewport := SubViewport.new()
	viewport.own_world_3d = true
	add_child(viewport)
	var remote := SceneMultiplayer.new()
	get_tree().set_multiplayer(remote, viewport.get_path())
	var scene := Node3D.new()
	scene.name = name
	viewport.add_child(scene)
	road(scene)
	var car := spawn(self, HATCH)
	var peer := ENetMultiplayerPeer.new()
	if peer.create_client("127.0.0.1", server.host.get_local_port()) != OK:
		return false
	remote.multiplayer_peer = peer
	var copy := spawn(scene, HATCH)
	var who := peer.get_unique_id()
	var rider := Occupant.new()
	rider.name = str(who)
	players.add_child(rider)
	rider.position = Vector3(-1.25, 0.7, 0.2)
	await ticks(60)
	if not host.get_peers().has(who):
		return false
	car.request_enter()
	copy.rpc_id(1, "request_ride", 0)
	await ticks(24)
	var rides := car.seat_of(who) == 0 and copy.seat_of(who) == 0 and copy.driver_id == 1
	car.drive(1, 0, 0)
	await ticks(65)
	rider.in_car = rides
	var moved := car.position.z > 1 and copy.position.distance_to(car.position) < 1.5 and copy.has_node("Rider0")
	car.drive(0, 0, 1)
	await ticks(60)
	copy.rpc_id(1, "request_leave_seat")
	car.request_exit()
	await ticks(20)
	rider.in_car = false
	rider.position = car.to_global(Vector3(1.25, 0.7, 0.2))
	copy.rpc_id(1, "request_enter")
	await ticks(20)
	rider.in_car = car.driver_id == who
	var start := car.position
	for i in 90:
		copy.drive(0 if "--break=guest" in args else 1, 0.15, 0)
		await ticks(1)
	var travel := start.distance_to(car.position)
	var error := car.position.distance_to(copy.position)
	var drives := car.driver_id == who and copy.driver_id == who and copy.predicting and car.net_seq > 0 and travel > 2 and error < 1.5
	print("ENet passenger seat %s moving %s, driver seq %d, travel %.2f m, guest offset %.2f m" % [rides, moved, car.net_seq, travel, error])
	# Damage is authoritative too. Inspect the remote meshes after replication.
	car.hurt(35, 1, {"part": "bonnet"})
	car.hurt(60, 1, {"part": "windscreen"})
	await ticks(24)
	check("guest sees bonnet dent and shattered screen", copy.figure.dented.get("bonnet", 0) == 1
		and copy.has_lost("windscreen") and not copy.figure.parts.has("windscreen") and copy.figure.shattered > 0)
	# End both peers before the next poll can send a delta to a freed viewport.
	peer.close()
	server.close()
	var remote_path := viewport.get_path()
	viewport.free()
	get_tree().set_multiplayer(null, remote_path)
	car.free()
	rider.free()
	Net.host_offline()
	return rides and moved and drives


func pictures() -> void:
	const Weather := preload("res://core/weather.gd")
	Net.no_capture = true
	var main: Node = load("res://core/main.tscn").instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	while not main.in_game or main.local_player() == null:
		await ticks(1)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:day_length"]:
		Rules.set_value(rule, 0)
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	Rules.set_value("base:time_of_day", 13.0)
	await ticks(150)
	var me: Node3D = main.local_player()
	me.visible = false
	for layer in main.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var camera := Camera3D.new()
	camera.fov = 35
	main.add_child(camera)
	# Fixed stretch of the road south of spawn, clear of the platform benches.
	var center: Vector3 = main.ground(Vector3(-215, 0.15, -550))
	var cars := []
	for id in [SALOON, HATCH]:
		var car: Vehicle = main.spawn_entity({"id": id, "xform": Transform3D(Basis.IDENTITY, center), "transient": true})
		car.autopilot = true
		cars.append(car)
	var sedan: Vehicle = cars[0]
	var hatch: Vehicle = cars[1]
	sedan.add_collision_exception_with(hatch)
	hatch.add_collision_exception_with(sedan)
	await ticks(100)
	for car: Vehicle in cars:
		car.freeze = true
		car.visible = false
	var at := hatch.global_position + Vector3.UP * 0.7
	camera.look_at_from_position(at + Vector3(3.6, 1.15, 3.5), at)
	camera.current = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	# Two passes in reverse order reduce the effect of streaming and warm-up.
	for car: Vehicle in [sedan, hatch, hatch, sedan]:
		car.visible = true
		for i in 40:
			await RenderingServer.frame_post_draw
		var times := []
		for i in 120:
			var start := Time.get_ticks_usec()
			await RenderingServer.frame_post_draw
			times.append((Time.get_ticks_usec() - start) * 0.001)
		times.sort()
		print("FRAME %s %.3f ms median, %d draws, %s" % [car.def_id, times[60], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), get_viewport().get_texture().get_size()])
		car.visible = false
	hatch.visible = true
	for hour in [13, 23]:
		Rules.set_value("base:time_of_day", hour)
		await ticks(75)
		for side in [1, -1]:
			camera.look_at_from_position(at + Vector3(3.6, 1.15, 3.5 * side), at)
			camera.current = true
			await ticks(24)
			await RenderingServer.frame_post_draw
			var path := "res://.test/hatchback_%d_%s.png" % [hour, "front" if side == 1 else "rear"]
			var frame := get_viewport().get_texture().get_image()
			var mid := frame.get_size() / 2
			var clear_view := frame.get_pixelv(mid) != frame.get_pixelv(Vector2i(0, 0))
			check(path, frame.save_png(path) == OK and clear_view and hatch.lights_on == (hour == 23))
	main.quit_quietly(1 if failed else 0)
