extends SceneTree
## Check: the family house's scene on its own (the PC's item 316), no game and no port:
##     godot --headless --path . -s tools/house_scene.gd [-- --break=roller]
##   S1 it loads and stands: its solids (more than 50), its model, its garage door with its leaf
##   S2 the garage's roller door (core/homes/garage_door.gd) is down with no car near, rolls right up
##      with a driven car 6 m off within 2.5 s, and is right down again 6 s after the car has gone
##   S3 an empty car kept in the garage, 3 m inside the door, leaves it down (a kept car must not hold it up)
## `--break=roller` gives the door a reach of 1 m, so the car never opens it (S2 must FAIL).
## The walk through its rooms is tools/check_homes.py H7 (the sweep's homes_walk).
## Ends HOUSESCENE: PASS or HOUSESCENE: FAIL (n).

func _initialize() -> void:
	var failed := 0
	var packed = load("res://mods/base/homes/house.tscn")
	if not packed is PackedScene:
		print("HOUSESCENE: FAIL (no scene)")
		quit(1)
		return
	var node: Node3D = packed.instantiate()
	root.add_child(node)
	var solids := 0
	for c in node.get_node("Solids").get_children():
		solids += 1 if c is CollisionShape3D else 0
	var gd = node.get_node_or_null("GarageDoor")
	var model = node.get_node_or_null("Model")
	var meshes := 0
	if model != null:
		meshes = model.find_children("*", "MeshInstance3D", true, false).size()
	await process_frame
	await physics_frame
	var leaf = gd.get_node_or_null("GarageLeaf") if gd != null else null
	var ok := solids > 50 and leaf != null and meshes > 0
	print("  %s  S1 it stands: %d solids, model meshes %d, garage door %s" % ["ok  " if ok else "FAIL", solids, meshes, "with its leaf" if leaf != null else "missing"])
	failed += 0 if ok else 1
	if gd == null:
		print("HOUSESCENE: FAIL (%d)" % (failed + 1))
		quit(1)
		return
	if "--break=roller" in OS.get_cmdline_user_args():
		gd.reach = 1.0
	var gs := GDScript.new()
	gs.source_code = "extends Node3D\nvar driver_id := 1\n"
	gs.reload()
	var car := Node3D.new()
	car.set_script(gs)
	car.add_to_group("vehicles")
	root.add_child(car)
	car.global_position = gd.global_position + Vector3(0, 0, 30)
	for i in 60:
		await physics_frame
	var far_open: float = gd.open
	car.global_position = gd.global_position + Vector3(0, 0, 6)
	for i in 150:
		await physics_frame
	var near_open: float = gd.open
	car.global_position = gd.global_position + Vector3(0, 0, 40)
	for i in 360:
		await physics_frame
	var gone_open: float = gd.open
	ok = far_open == 0.0 and near_open == 1.0 and gone_open == 0.0
	print("  %s  S2 the roller: down with the car 30 m off (%.2f), up with it 6 m off (%.2f), down 6 s after it went (%.2f)" % ["ok  " if ok else "FAIL", far_open, near_open, gone_open])
	failed += 0 if ok else 1
	car.set("driver_id", 0)
	car.global_position = gd.global_position + Vector3(0, 0, -3)
	for i in 150:
		await physics_frame
	ok = gd.open == 0.0
	print("  %s  S3 an empty car kept in the garage, 3 m inside the door, leaves it down (%.2f)" % ["ok  " if ok else "FAIL", gd.open])
	failed += 0 if ok else 1
	print("HOUSESCENE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	quit(0 if failed == 0 else 1)
