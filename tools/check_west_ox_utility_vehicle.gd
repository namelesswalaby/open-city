extends Node
## Run this scene with -- --solo --map=base:region. Repeat with --host --with-guest
## and --join=127.0.0.1 on a second copy, both on base:region. --break-wheel tests failure.
const MODEL := "west_ox_utility_vehicle"
const ID := "base:west_ox_utility_vehicle"
const AT := Vector3(2198, 0.8, -400)
var guest_ready := false
var guest_saw_damage := false


func _ready() -> void:
	var figures: Dictionary = Mods.data("figures")
	var spec: Dictionary = figures["base:sedan"].duplicate(true)
	spec.model = "models/" + MODEL + ".glb"
	figures[ID] = spec
	var truck: Dictionary = Mods.defs["base:army_truck"].duplicate(true)
	truck.merge({"id": ID, "figure": ID, "color": "#838b66", "roof_color": "#aba786",
		"body_at": 0.32, "body": [1.9, 0.87, 4.9], "cabin": [1.8, 0.76, 2.0], "cabin_at": 0.0,
		"solid": [{"size": [1.8, 0.85, 1.4], "pos": [0, 1.6, -1.75]}]}, true)
	Mods.defs[ID] = truck
	call_deferred("_run")
	get_tree().create_timer(90).timeout.connect(func(): _finish(false))


func _finish(ok: bool) -> void:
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
	if not parts.has("steering_wheel"):
		return false
	var masks := {}
	var shell: MeshInstance3D = parts.chassis
	for i in shell.mesh.get_surface_count():
		if shell.get_active_material(i) == car.figure.roles.paint:
			for c: Color in shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
				masks[roundi(c.a * 2)] = true
	return masks.has_all([0, 1, 2])


func _run() -> void:
	var main: Node = get_parent()
	while main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var far := load("res://mods/base/models/" + MODEL + "_far.glb") as PackedScene
	if far == null:
		_finish(false)
		return
	var lod := far.instantiate()
	var meshes := lod.find_children("*", "MeshInstance3D", true, false)
	var valid: bool = meshes.size() == 1 and meshes[0].mesh.get_surface_count() == 1 and meshes[0].mesh.get_faces().size() <= 300
	lod.free()
	if not valid:
		_finish(false)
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
	if not _inspect(car):
		_finish(false)
		return
	if host:
		await get_tree().create_timer(2).timeout
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await get_tree().create_timer(1).timeout
		if me.vehicle != car or car.figure.parts.steering_wheel.visible:
			_finish(false)
			return
		me.auto_drive = Vector3(1, 0, 0)
		await get_tree().create_timer(3).timeout
		me.auto_drive = Vector3(0, 0, 1)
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
	_finish(ok)
