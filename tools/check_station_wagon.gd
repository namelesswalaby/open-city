extends Node3D
## godot --headless --path . tools/check_station_wagon.tscn -- --host --map=base:region
## Add --break=wheel (strike the wrong corner) or --break=guest (send no throttle).
## One process, two ENet peers, separate physics worlds. --pictures uses the live map.

const Vehicle := preload("res://core/vehicle.gd")
const ID := "base:station_wagon"
const DOORS := ["door_fl", "door_fr", "door_rl", "door_rr"]
var players: Node3D
var failures := 0
var args := OS.get_cmdline_user_args()


class Occupant extends CharacterBody3D:
	var figure: Node3D
	var is_local := false


func _ready() -> void:
	_run.call_deferred()


func _check(label: String, ok: bool) -> bool:
	print("WAGON %s: %s" % [label, "PASS" if ok else "FAIL"])
	if not ok:
		failures += 1
	return ok


func _finish() -> void:
	print("STATION_WAGON: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)


func _steps(count: int) -> void:
	for i in count:
		await get_tree().physics_frame


func _road(parent: Node) -> void:
	var road := StaticBody3D.new()
	var solid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(500, 1, 500)
	solid.shape = box
	road.add_child(solid)
	road.position.y = -0.5
	parent.add_child(road)


func _spawn(parent: Node, id: String, at: Vector3) -> Vehicle:
	var v := Vehicle.new()
	v.setup(Mods.defs[id], {"id": id, "xform": Transform3D(Basis.IDENTITY, at)})
	v.set_meta("spawned_by", 1)
	parent.add_child(v)
	return v


func _person(id: int) -> Occupant:
	var body := Occupant.new()
	body.name = str(id)
	players.add_child(body)
	return body


func _run() -> void:
	if not _check("registered " + ID, Mods.defs.has(ID) and Mods.data("figures").has(ID)):
		_finish()
		return
	if args.has("--pictures"):
		await _pictures()
		return
	# Only the vehicle is replicated here. The menu and world autoloads stay on
	# their original offline connection, with no second game or public server.
	get_tree().set_multiplayer(SceneMultiplayer.new())
	var server := ENetMultiplayerPeer.new()
	server.set_bind_ip("127.0.0.1")
	if not _check("loopback host", server.create_server(0, 1) == OK):
		_finish()
		return
	multiplayer.multiplayer_peer = server
	players = Node3D.new()
	add_child(players)
	_road(self)
	var me := _person(1)
	if args.has("--compare"):
		await _compare()
	var car := _spawn(self, ID, Vector3(0, 0.25, 0))
	await _steps(60)
	if not _check("spawns with figure", car.figure != null and car.def_id == ID and not car.wrecked):
		_finish()
		return
	var d: Dictionary = Mods.defs[ID]
	_check("ambient and sound", is_equal_approx(d.get("traffic_share", 0.0), 0.35) and not d.has("no_ambient")
		and d.get("sounds") == "base:car" and d.get("sound_pitch", 1.0) < 1.0)
	var parts: Dictionary = Mods.data("figures")["base:sedan"]["parts"]
	for key in parts:
		if not _check(key, car.find_child(key, true, false) is MeshInstance3D):
			_finish()
			return
	_paint(car)
	if not _check("four entrances, four seats", car.entrances.size() == 4 and car.seats.size() == 3):
		_finish()
		return
	for i in 4:
		var door: Node3D = car.figure.parts[DOORS[i]]
		me.global_position = car.to_global(Vector3(1.35 if i % 2 == 0 else -1.35, 0, 0.38 if i < 2 else -0.65))
		var role := car.door_role(me.global_position)
		car.doors_open = true
		var open := not door.visible
		car.doors_open = false
		if role == "drive":
			car.request_enter()
		else:
			car.request_ride(i - 1)
		await _steps(2)
		var inside := car.driver_id == 1 if i == 0 else car.seat_of(1) == i - 1
		_check("enter " + DOORS[i], open and door.visible and inside and car.reach_from(me.global_position) < 0.65
			and role == ("drive" if i == 0 else "ride"))
		if car.driver_id == 1:
			car.request_exit()
		else:
			car.request_leave_seat()
		await _steps(2)
		_check("exit " + DOORS[i], car.seated().is_empty())
	await _drive(car)
	await _guest(car, server.host.get_local_port())
	await _damage(car)
	_finish()


func _paint(car: Vehicle) -> void:
	var paint = car.figure.roles.get("paint")
	var shell: MeshInstance3D = car.figure.parts.chassis
	var masks := {}
	for i in shell.mesh.get_surface_count():
		if shell.get_active_material(i) == paint:
			for c: Color in shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
				masks[roundi(c.a * 2)] = true
	_check("paint, roof, untinted trim", masks.size() == 3 and paint is ShaderMaterial
		and paint.get_shader_parameter("image") != null and paint.get_shader_parameter("roof") != null)
	for role in ["glass", "headlight", "taillight"]:
		_check("surface " + role, car.figure.roles.has(role))


func _drive(car: Vehicle) -> void:
	car.request_enter()
	var start := car.position
	for i in 150:
		car.drive(1, 0, 0)
		await get_tree().physics_frame
	var speed := car.linear_velocity.length()
	_check("launch %.2f m/s" % speed, speed > 3 and car.position.z > start.z + 4)
	var roll := 0.0
	for i in 45:
		car.drive(0.5, 0.55, 0)
		await get_tree().physics_frame
		roll = maxf(roll, absf(car.basis.x.y))
	_check("steer and roll %.2f degrees" % rad_to_deg(asin(roll)), absf(car.basis.z.x) > 0.1 and roll > 0.01 and car.basis.y.y > 0.9)
	for i in 110:
		car.drive(0, 0, 1)
		await get_tree().physics_frame
	_check("brakes", car.linear_velocity.length() < 0.5)
	car.request_exit()


func _guest(car: Vehicle, port: int) -> void:
	var view := SubViewport.new()
	view.own_world_3d = true
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(view)
	var api := SceneMultiplayer.new()
	get_tree().set_multiplayer(api, view.get_path())
	var peer := ENetMultiplayerPeer.new()
	if not _check("guest connects", peer.create_client("127.0.0.1", port) == OK):
		return
	api.multiplayer_peer = peer
	# Host path relative to /root and guest path relative to the viewport must agree.
	var world := Node3D.new()
	world.name = name
	view.add_child(world)
	_road(world)
	var mirror := _spawn(world, ID, car.position)
	for i in 180:
		if multiplayer.get_peers().has(api.get_unique_id()) and peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
			break
		await get_tree().physics_frame
	var who := api.get_unique_id()
	if not _check("guest joined", who > 1 and multiplayer.get_peers().has(who)):
		return
	var person := _person(who)
	person.global_position = car.to_global(car.entrances[1])
	car.request_enter()
	mirror.rpc_id(1, "request_ride", 0)
	await _steps(30)
	var start := mirror.position
	for i in 90:
		car.drive(0.8, 0, 0)
		await get_tree().physics_frame
	_check("guest rides", car.seat_of(who) == 0 and mirror.seat_of(who) == 0
		and mirror.driver_id == 1 and mirror.position.distance_to(start) > 1 and mirror.position.distance_to(car.position) < 1)
	mirror.rpc_id(1, "request_leave_seat")
	for i in 60:
		car.drive(0, 0, 1)
		await get_tree().physics_frame
	car.request_exit()
	person.global_position = car.to_global(car.entrances[0])
	mirror.rpc_id(1, "request_enter")
	await _steps(30)
	start = car.position
	for i in 100:
		mirror.drive(0 if args.has("--break=guest") else 1, 0, 0)
		await get_tree().physics_frame
	_check("guest drives", car.driver_id == who and mirror.driver_id == who and car.net_seq > 0
		and car.position.distance_to(start) > 2 and mirror.position.distance_to(start) > 2
		and mirror.position.distance_to(car.position) < 1.5)
	mirror.rpc_id(1, "request_exit")
	await _steps(20)
	_check("guest exits", car.seated().is_empty() and mirror.seated().is_empty())


func _damage(car: Vehicle) -> void:
	car.hurt(35, 1, {"part": "door_fl"})
	await _steps(3)
	_check("dent and break side glass", car.marks.contains("door_fl:1") and car.marks.contains("door_fl:g"))
	car.hurt(65, 1, {"part": "door_fl"})
	_check("door detaches", car.has_lost("door_fl") and not car.figure.parts.has("door_fl"))
	car.hurt(110, 1, {"part": "wheel_fr" if args.has("--break=wheel") else "wheel_fl"})
	_check("wheel detaches", car.has_lost("wheel_fl") and car._wheels.wheel_fl.get_meta("bare", false)
		and car._wheels.wheel_fl.wheel_radius < 0.2)
	for pane in ["windscreen", "rear_window"]:
		car.hurt(50, 1, {"part": pane})
	_check("glass shatters", car.figure.shattered >= 2 and car.has_lost("windscreen") and car.has_lost("rear_window"))
	car.hurt(car.full_health, 1, {})
	await _steps(10)
	_check("burns", car.wrecked and car.fire == 1)
	# A headless track has no listener. Release the glass voices from both peers
	# before shutting down the audio server.
	for voice in get_children():
		if voice is AudioStreamPlayer3D:
			voice.stop()
			voice.queue_free()
	await get_tree().create_timer(0.35).timeout


## Identical inputs on the same flat road. Measure roll at a common speed,
## independent of launch speed, and turn radius at walking pace.
func _compare() -> void:
	var results := {}
	for id in ["base:sedan", "base:van", ID]:
		var v := _spawn(self, id, Vector3(0, 0.25, 0))
		await _steps(60)
		v.request_enter()
		for i in 120:
			v.drive(1, 0, 0)
			await get_tree().physics_frame
		var launch := v.linear_velocity.length()
		v.linear_velocity = v.basis.z * 20
		var start := v.position
		for i in 120:
			v.drive(0.5, 0, 0)
			await get_tree().physics_frame
		var drift := absf(v.position.x - start.x)
		var cruise := v.linear_velocity.length()
		v.linear_velocity = v.basis.z * 18
		var lean := 0.0
		for i in 100:
			v.drive(0.25, 0.14 * sin(TAU * i / 100), 0)
			await get_tree().physics_frame
			lean = maxf(lean, absf(v.basis.x.y))
		for i in 90:
			v.drive(0, 0, 1)
			await get_tree().physics_frame
		for i in 120:
			v.drive(clampf(4.0 - v.linear_velocity.length(), 0, 1), 1, 0)
			await get_tree().physics_frame
		var radius := v.linear_velocity.length() / maxf(absf(v.angular_velocity.y), 0.001)
		print("ROAD %s launch=%.2f m/s cruise=%.2f m/s drift=%.2f m roll=%.2f deg turn=%.2f m" % [
			id, launch, cruise, drift, rad_to_deg(asin(lean)), radius])
		results[id] = [launch, lean, radius]
		if id == ID:
			_check("highway cruise", drift < 0.5 and cruise > 18 and cruise < 23 and v.basis.y.y > 0.9)
		v.request_exit()
		v.queue_free()
		await _steps(3)
	for id in ["base:sedan", "base:van"]:
		_check("slower launch, more roll and wider turn than " + id, results[ID][0] < results[id][0]
			and results[ID][1] > results[id][1] and results[ID][2] > results[id][2])


## Live, identical camera and hour for the two cars. Save only the game viewport.
func _pictures() -> void:
	var game = load("res://core/main.tscn").instantiate()
	get_tree().root.add_child(game)
	get_tree().current_scene = game
	while not game.in_game or game.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:traffic", "base:police", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	var me: Node3D = game.local_player()
	await _steps(480)  # Let initial street streaming settle before measuring the sedan.
	var at := me.global_position + Vector3(6, 0, 6)
	for other in get_tree().get_nodes_in_group("vehicles"):
		if other.global_position.distance_to(at) < 18:
			other.queue_free()
	Rules.set_value("base:day_length", 0.0)
	var camera := Camera3D.new()
	camera.fov = 37
	game.add_child(camera)
	camera.make_current()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/wagon"))
	for id in ["base:sedan", ID]:
		Rules.set_value("base:time_of_day", 13.0)
		var car: Vehicle = game.spawn_entity({"id": id, "xform": Transform3D(Basis.IDENTITY, game.ground(Vector3(at.x, 0.6, at.z))), "transient": true})
		await _steps(90)
		me.global_position = car.to_global(Vector3(1.5, 0.95, 0.3))
		me._get_in(car, false)
		await _steps(90)
		_check("player at wheel " + id, me.vehicle == car and car.driver_id == 1)
		for hour in ([13, 23] if id == ID else [13]):
			Rules.set_value("base:time_of_day", float(hour))
			await _steps(45)
			for angle in ([1, -1] if id == ID else [1]):
				camera.global_position = car.to_global(Vector3(4.7, 2.05, 4.8 * angle))
				camera.look_at(car.to_global(Vector3(0, 0.78, 0)))
				camera.make_current()
				game.hud.hide()
				await _steps(90)
				var label := "%s_%02d_%s" % [id.get_slice(":", 1), hour, "front" if angle > 0 else "rear"]
				var samples := []
				for batch in 5:
					var started := Time.get_ticks_usec()
					for frame in 60:
						await RenderingServer.frame_post_draw
					samples.append((Time.get_ticks_usec() - started) / 60000.0)
				samples.sort()
				print("FRAME %s %.3f ms lamps=%s (median of five 60-frame means %s)" % [label, samples[2], car.lights_on, samples])
				var img := get_viewport().get_texture().get_image()
				_check(label, img.save_png("res://.test/wagon/" + label + ".png") == OK and car.lights_on == (hour == 23))
		car.request_exit()
		await _steps(4)
		car.queue_free()
		await _steps(3)
	print("WAGON PICTURES: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
