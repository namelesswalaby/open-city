extends "res://tools/oxgate_field_gate.gd"
## Run after tools/oxgate_railings.py --probes .test/rail-probes.json.
## --map=base:region --bake=off --rails-route walks the signal tower stair with the walk key.
## Otherwise check the GLB samples against the built squares, one square at a time.

var space: PhysicsDirectSpaceState3D
var query := PhysicsShapeQueryParameters3D.new()
var tested := 0
var places := 0
var findings := {}


func run() -> void:
	tag = "RAILINGS"
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if "--rails-route" in OS.get_cmdline_user_args():
		await route()
	else:
		await scan()
	_done()


func route() -> void:
	var square: Node = await _go(Vector2i(-73, 79), Vector2(-27, 20))
	if not _say(square != null, "Main Street square"):
		return
	var tower: Node3D = square.find_child("Tower", true, false)
	if not _say(tower != null, "signal tower"):
		return
	var at := tower.global_transform
	print("RAILINGS tower origin %s" % at.origin)
	_hold(at * Vector3(-2.12, 0.56, -2.85))
	await _wait(0.5)
	var goal := at * Vector3(2.35, 3.54, -2.85)
	var stopped := await _walk(_flat(goal))
	var feet := at.affine_inverse() * me.global_position
	if not _say(stopped.is_empty() and absf(feet.y - 3.54) < 0.2, "up the stair to %s %s" % [feet, stopped]):
		return
	for target: Vector3 in [Vector3(2.45, 3.54, -4.5), Vector3(4.2, 3.54, -2.8)]:
		_hold(goal + Vector3.UP * 0.1)
		await _wait(0.25)
		var dest := at * target
		var way := _flat(dest - goal)
		me.rotation.y = atan2(-way.x, -way.y)
		Input.action_press("move_fwd")
		await _wait(1.2)
		Input.action_release("move_fwd")
		feet = at.affine_inverse() * me.global_position
		_say(feet.y > 3.4 and feet.z > -3.45 and feet.x < 3.20 and feet.distance_to(Vector3(2.35, 3.54, -2.85)) > 0.08,
			"against %s stopped at %s" % [target, feet])


func scan() -> void:
	var path := "res://.test/rail-probes.json"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rails-probes="):
			path = arg.get_slice("=", 1)
	var file := FileAccess.get_file_as_string(path)
	var samples = JSON.parse_string(file)
	if not _say(samples is Dictionary and not samples.is_empty(), "GLB samples"):
		return
	space = main.get_world_3d().direct_space_state
	query.shape = me.col.shape
	query.collision_mask = 1
	query.exclude = [me.get_rid()]
	var city: Node = main.city
	city.set_physics_process(false)
	me.set_physics_process(false)
	var seen := {}
	var expected := 0
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cell_at(k)
		var block := str(cell.get("block_id", ""))
		if not block.begins_with("base:oxgate_"):
			continue
		if not cell["block"].has("scene"):
			_say(false, "missing scene for %s" % block)
			continue
		var scene: PackedScene = load(cell["block"]["scene"])
		var state := scene.get_state()
		var wanted := false
		for i in state.get_node_count():
			var instance := state.get_node_instance(i)
			if instance != null and instance.resource_path.get_file().get_basename() in samples:
				wanted = true
				expected += 1
		if not wanted:
			continue
		if cell["root"] == null:
			for step in 20000:
				if city._build_step(k, true):
					break
		var square: Node3D = cell["root"]
		if not _say(square != null, block):
			continue
		await get_tree().physics_frame
		for node: Node3D in square.find_children("*", "Node3D", true, false):
			var model := node.scene_file_path.get_file().get_basename()
			if not model in samples:
				continue
			seen[model] = true
			places += 1
			for sample: Array in samples[model]:
				var edge := node.global_transform * Vector3(sample[0], sample[1], sample[2])
				var way := (node.global_basis * Vector3(sample[3], sample[4], sample[5])).normalized()
				probe(model, edge, way)
		city._unload(k, false)
		while not city._to_free.is_empty():
			city._free_one()
	for model in samples:
		if not seen.has(model):
			_say(false, "missing %s" % model)
	_say(tested > 0 and places >= expected, "%s models, %s of %s placements, %s capsule sweeps" % [seen.size(), places, expected, tested])


func probe(model: String, edge: Vector3, way: Vector3) -> void:
	var start := edge - way * 0.41
	var ray := PhysicsRayQueryParameters3D.create(start - Vector3.UP * 0.501, start - Vector3.UP * 1.35, 1)
	var hit := space.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y < 0.65:
		return
	var feet: Vector3 = hit.position
	query.transform = Transform3D(Basis.IDENTITY, feet + Vector3.UP * 0.92)
	query.motion = Vector3.ZERO
	if not space.intersect_shape(query, 1).is_empty():
		return
	tested += 1
	query.motion = way * 0.82
	var travel := space.cast_motion(query)
	if travel.size() != 2 or travel[0] < 0.999:
		return
	var key := [model, edge.snapped(Vector3.ONE * 0.05)]
	if not findings.has(key):
		findings[key] = true
		_say(false, "%s through %s from %s" % [model, edge, feet])
