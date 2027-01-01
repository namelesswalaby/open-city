extends Node
## Four takes in the city. Run the scene with --fixed-fps 30 --write-movie and -- --solo.
const Figure := preload("res://core/figure.gd")
const Movement := preload("res://core/movement.gd")
const FPS := 30
var main: Node
var player: Node3D
var camera: Camera3D
var subject: Node3D
var car: RigidBody3D
var origin: Vector3
var frame := 0
var take := 0
var start := 0
var ready_to_shoot := false
var hit := false
var fired := false
var fell := false
var launched := false
var failed := 0


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:traffic", "base:police", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Net.ui_open = false
	player = main.local_player()
	if OS.get_cmdline_user_args().has("--falls-before"):
		# The first hard fall used the ordinary bail, with loose joints
		# throughout. Only this recording's in-memory data changes.
		Movement.conf()["fall"].erase("landing")
		var person: Dictionary = Mods.data("figures")["base:person"]
		person.erase("brace")
		person.poses.fall = {"upper_arm_r": [-2.3, 0.55, 0], "forearm_r": -0.3, "upper_arm_l": [-2.3, -0.55, 0],
			"forearm_l": -0.3, "thigh_r": -0.5, "shin_r": 0.8, "thigh_l": 0.15, "shin_l": 0.5}
	await get_tree().create_timer(2.0).timeout
	var start_at: Vector3 = player.global_position
	origin = main.ground(Vector3(start_at.x, 0, start_at.z))
	var road := PhysicsRayQueryParameters3D.create(origin + Vector3.UP * 2, origin - Vector3.UP * 2, 1, [player.get_rid()])
	var surface := player.get_world_3d().direct_space_state.intersect_ray(road)
	if not surface.is_empty():
		origin = surface.position
	camera = Camera3D.new()
	main.add_child(camera)
	camera.make_current()
	ready_to_shoot = true
	_next()


func _person(at: Vector3, older: bool) -> Node3D:
	var conf: Dictionary = Mods.data("figures")["base:person"].human_rig
	for pick in 1000:
		var look := Figure.painted_for(conf, pick)
		if not look.is_empty() and (look.name == "town_older_woman") == older:
			print("CLIP %d %s" % [take, look.name])
			return main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3.UP * 0.9),
				"path": [at], "pick": pick, "nerve": 0.9, "temper": 0.1, "armed": false, "fighter": false, "transient": true})
	return null


func _block(at: Vector3, size: Vector3) -> void:
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	wall.add_child(shape)
	var mesh := MeshInstance3D.new()
	var stone := BoxMesh.new()
	stone.size = size
	mesh.mesh = stone
	wall.add_child(mesh)
	main.add_child(wall)
	wall.global_position = at


func _next() -> void:
	take += 1
	start = frame
	fired = false
	fell = false
	print("CLIP %d START %d" % [take, frame])
	player.global_position = origin + Vector3(0, 0.1, 8)
	player.velocity = Vector3.ZERO
	player.rotation.y = PI
	main.combat.heal(player.peer_id)
	camera.fov = 48.0
	match take:
		1:
			subject = player
			player.global_position = origin + Vector3.UP * 10.0
			camera.fov = 58.0
		2:
			subject = _person(origin, false)
			car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5),
				origin + Vector3(-7, 0.8, 0)), "transient": true})
		3:
			for i in 10:
				var height := (10 - i) * 0.18
				_block(origin + Vector3(0, height * 0.5, 0.28 * i), Vector3(3, height, 0.28))
			_block(origin + Vector3(0, 0.9, -1.64), Vector3(3, 1.8, 3))
			subject = _person(origin + Vector3(0, 1.8, -0.4), true)
		4:
			subject = player
			var at := origin + Vector3(0, 0, -8)
			_block(at + Vector3(0, 1.5, 2.5), Vector3(8, 3, 0.3))
			car = main.spawn_entity({"id": "base:motorcycle", "xform": Transform3D(Basis(), at + Vector3.UP * 0.8), "transient": true})
			player.global_position = at + Vector3(-1.5, 0.1, 0)


func _physics_process(_delta: float) -> void:
	if not ready_to_shoot:
		return
	var elapsed := frame - start
	if take == 2 and elapsed >= 12 and not hit:
		car.linear_velocity = Vector3(10, car.linear_velocity.y, 0)
		if subject.knocked > 0.0:
			hit = true
			car.linear_velocity = Vector3.ZERO
	if take == 3 and elapsed >= 12 and not fired:
		fired = true
		player.foot_v = Vector3.BACK * 7.0
		subject._bump_down(player)
		subject._bump_by = 0
		subject.linear_velocity = Vector3(0, 0.5, 3.5)
		subject.angular_velocity = Vector3.RIGHT * 2.8
	if take == 4:
		if elapsed >= 3 and not fired:
			fired = true
			player.pending_vehicle = car
			car.request_enter()
		if elapsed >= 15 and player.in_car and not launched:
			launched = true
			# Stage the last step of the collision at the wall. A parked
			# bike coasts too slowly to throw a rider in this short take.
			car.global_position = origin + Vector3(0, 0.8, -7)
			car.linear_velocity = Vector3.ZERO
			car.angular_velocity = Vector3.ZERO
			car._crash(Vector3.FORWARD * 15.0)


func _process(_delta: float) -> void:
	if not ready_to_shoot:
		return
	main.hud.hide()
	var centre: Vector3 = subject.global_position
	fell = fell or subject.limp
	if subject == player:
		centre.y += 0.85
	var offset := Vector3(4.1, 0.8, -1.4) if take != 2 else Vector3(1.8, 0.8, -4.5)
	if take == 1:
		centre.y -= minf(0.25, maxf(0.0, centre.y - origin.y - 1.0))
	camera.look_at_from_position(centre + offset, centre)
	frame += 1
	if frame - start < FPS * 5:
		return
	if not fell or subject.limp or subject.dead or (take == 4 and player.in_car):
		failed += 1
		print("CLIP FAIL %d: fell=%s down=%s dead=%s" % [take, fell, subject.limp, subject.dead])
		if take == 4:
			print("CLIP bike: launched=%s driver=%d at=%s" % [launched, car.driver_id, car.global_position])
	print("CLIP %d END %d" % [take, frame - 1])
	if take == 4:
		get_tree().quit(1 if failed else 0)
		return
	if car:
		car.queue_free()
		car = null
	if subject != player:
		subject.queue_free()
	_next()
