extends SceneTree
## Check: the family house's scene on its own (the PC's item 316), no game and no port:
##     godot --headless --path . -s tools/house_scene.gd [-- --break=roller]
##   S1 it loads and stands: its solids (more than 50), its model, its garage door with its leaf
##   S2 the garage's roller door (core/homes/garage_door.gd) is down with no car near, rolls right up
##      with a driven car 6 m off within 2.5 s, and is right down again 6 s after the car has gone
##   S3 an empty car kept in the garage, 3 m inside the door, leaves it down (a kept car must not hold it up)
##   S4 (item 336) rolled up, the roller leaves 2.6 m or more clear over the garage's floor (a van is some
##      2.3 m) across 5 m or more (two cars)
##   S5 (item 336) the front door's leaf (core/homes/front_door.gd) is shut with nobody near, swings open
##      (80 degrees or more) for a body 1 m outside it, and shuts again after it has gone
##   S6 (item 345) from inside the garage the roller opens for a body on foot near one side, and for a driven car
##   S7 (item 345) the model and the scene agree: rays through every opening of the plan's walls (the scene's
##      Openings: doors, the garage, windows) meet no face of the Model
## `--break=opening` puts a box in the front door's opening in the Model (S7 must FAIL).
## `--break=roller` gives the door a reach of 1 m, so the car never opens it (S2 must FAIL);
## `--break=frontdoor` gives the front door a reach of 0.1 m (S5 must FAIL).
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
	# (item 336) a stand-in for the game's main, with its homes (none taken: every door is free) and its
	# players, so the doors find who is near as they do in a game
	var ms := GDScript.new()
	ms.source_code = "extends Node3D
var homes: Node
var players: Node3D
"
	ms.reload()
	var hs := GDScript.new()
	hs.source_code = "extends Node
var places := {}
"
	hs.reload()
	var fake_main := Node3D.new()
	fake_main.set_script(ms)
	var fake_homes := Node.new()
	fake_homes.set_script(hs)
	fake_main.add_child(fake_homes)
	var players := Node3D.new()
	fake_main.add_child(players)
	fake_main.set("homes", fake_homes)
	fake_main.set("players", players)
	root.add_child(fake_main)
	fake_main.add_child(node)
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
	# S4: the roller's clear height and width, rolled up
	gd._roll_to(1.0)
	var leaf_bottom: float = (gd.get_node("GarageLeaf") as Node3D).global_position.y - gd.DRUM * 0.5
	var clear: float = leaf_bottom - (gd.global_position.y - gd.size.y * 0.5)
	ok = clear >= 2.6 and gd.size.x >= 5.0
	print("  %s  S4 rolled up, the roller leaves %.2f m clear (2.6 wanted) across %.1f m (5 wanted)" % ["ok  " if ok else "FAIL", clear, gd.size.x])
	failed += 0 if ok else 1
	# S5: the front door's leaf
	var fd = node.get_node_or_null("FrontDoor")
	if fd == null:
		print("  FAIL  S5 the house has no FrontDoor")
		failed += 1
	else:
		if "--break=frontdoor" in OS.get_cmdline_user_args():
			fd.reach = 0.1
		var bs := GDScript.new()
		bs.source_code = "extends Node3D
var vehicle = null
var peer_id := 1
"
		bs.reload()
		var body := Node3D.new()
		body.set_script(bs)
		players.add_child(body)
		body.global_position = fd.middle() + Vector3(0, 0, 20)
		for i in 60:
			await physics_frame
		var shut0: float = fd.open
		body.global_position = fd.middle() + Vector3(0, -1.0, 1.0)
		for i in 90:
			await physics_frame
		var opened: float = fd.open
		var turned: float = absf(rad_to_deg(fd.transform.basis.get_euler().y - fd._base.basis.get_euler().y))
		body.global_position = fd.middle() + Vector3(0, 0, 20)
		for i in 240:
			await physics_frame
		var shut1: float = fd.open
		ok = shut0 == 0.0 and opened == 1.0 and turned >= 80.0 and shut1 == 0.0
		print("  %s  S5 the front door: shut with nobody near (%.2f), open for a body 1 m out (%.2f, turned %.0f degrees), shut after it went (%.2f)" % ["ok  " if ok else "FAIL", shut0, opened, turned, shut1])
		failed += 0 if ok else 1
	# S6 (item 345: "won't open for player on foot while inside"): from inside the garage, a body on foot
	# 1 m in and 2.6 m to one side of the door's middle opens it, and so does a driven car 5 m in
	gd._roll_to(0.0)
	gd._want_until = 0.0
	var ibs := GDScript.new()
	ibs.source_code = "extends Node3D
var vehicle = null
var peer_id := 1
"
	ibs.reload()
	var inner := Node3D.new()
	inner.set_script(ibs)
	players.add_child(inner)
	inner.global_position = gd.to_global(Vector3(-2.6, -gd.size.y * 0.5, -1.0))
	for i in 150:
		await physics_frame
	var foot_open: float = gd.open
	inner.global_position = gd.global_position + Vector3(0, 0, 40)
	for i in 360:
		await physics_frame
	var shut_again: float = gd.open
	car.set("driver_id", 1)
	car.global_position = gd.to_global(Vector3(0.0, -gd.size.y * 0.5, -5.0))
	for i in 150:
		await physics_frame
	var car_open: float = gd.open
	car.global_position = gd.global_position + Vector3(0, 0, 40)
	ok = foot_open == 1.0 and shut_again == 0.0 and car_open == 1.0
	print("  %s  S6 from inside the garage: up for a body on foot 1 m in, 2.6 m to one side (%.2f), down after (%.2f), up for a driven car 5 m in (%.2f)" % ["ok  " if ok else "FAIL", foot_open, shut_again, car_open])
	failed += 0 if ok else 1
	# S7 (item 345: "some geometery blocking the door although it has no collision"): the model and the
	# scene agree. Through every opening in the plan's walls (the scene's Openings), rays across the wall
	# meet no face of the Model: a door's at waist height, at its middle and near both sides; a window's
	# a third of the way up, a quarter in from each side (clear of its glazing bars).
	if "--break=opening" in OS.get_cmdline_user_args():
		var plug := MeshInstance3D.new()
		var pm := BoxMesh.new()
		pm.size = Vector3(1.0, 2.0, 0.3)
		plug.mesh = pm
		model.add_child(plug)
		var fd0 = node.get_node("Openings").get_child(0)
		for o in node.get_node("Openings").get_children():
			if not bool(o.get_meta("window")):
				fd0 = o
				break
		plug.global_position = (fd0 as Node3D).global_position
	var tris := _model_triangles(model)
	var blocked: Array[String] = []
	var rays := 0
	var openings = node.get_node_or_null("Openings")
	var n_open := 0
	if openings != null:
		for o in openings.get_children():
			n_open += 1
			var om := o as Node3D
			var gap: Vector2 = o.get_meta("gap")
			var along := Vector3(1, 0, 0) if str(o.get_meta("axis")) == "x" else Vector3(0, 0, 1)
			var across := Vector3(0, 0, 1) if str(o.get_meta("axis")) == "x" else Vector3(1, 0, 0)
			var pts := []
			var base := om.global_position - Vector3(0, gap.y * 0.5, 0)
			if bool(o.get_meta("window")):
				for u in [-0.25, 0.25]:
					pts.append(base + along * gap.x * u + Vector3(0, gap.y * 0.3, 0))
			else:
				for u in [0.0, -(gap.x * 0.5 - 0.15), gap.x * 0.5 - 0.15]:
					pts.append(base + along * u + Vector3(0, minf(1.0, gap.y * 0.5), 0))
			for p in pts:
				rays += 1
				var hit := _hit(tris, p - across * 0.6, p + across * 0.6)
				if hit:
					blocked.append("%s at (%.2f, %.2f, %.2f)" % [o.name, p.x, p.y, p.z])
	ok = n_open >= 10 and blocked.is_empty()
	print("  %s  S7 the model draws nothing in an opening: %d rays through %d openings, %d blocked%s" % ["ok  " if ok else "FAIL", rays, n_open, blocked.size(), (": " + ", ".join(blocked.slice(0, 8))) if not blocked.is_empty() else ""])
	failed += 0 if ok else 1
	print("HOUSESCENE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	quit(0 if failed == 0 else 1)


## The Model's triangles in the world, bucketed by 1 m squares of x and z (each in every square its box covers).
func _model_triangles(model: Node) -> Dictionary:
	var grid := {}
	if model == null:
		return grid
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = (mi as MeshInstance3D).mesh
		if m == null:
			continue
		var xf: Transform3D = (mi as MeshInstance3D).global_transform
		var f := m.get_faces()
		for i in range(0, f.size(), 3):
			var a := xf * f[i]
			var b := xf * f[i + 1]
			var c := xf * f[i + 2]
			var t := [a, b, c]
			for gx in range(floori(minf(a.x, minf(b.x, c.x))), floori(maxf(a.x, maxf(b.x, c.x))) + 1):
				for gz in range(floori(minf(a.z, minf(b.z, c.z))), floori(maxf(a.z, maxf(b.z, c.z))) + 1):
					var k := Vector2i(gx, gz)
					if not grid.has(k):
						grid[k] = []
					grid[k].append(t)
	return grid


func _hit(grid: Dictionary, a: Vector3, b: Vector3) -> bool:
	for gx in range(floori(minf(a.x, b.x)), floori(maxf(a.x, b.x)) + 1):
		for gz in range(floori(minf(a.z, b.z)), floori(maxf(a.z, b.z)) + 1):
			for t in grid.get(Vector2i(gx, gz), []):
				if Geometry3D.segment_intersects_triangle(a, b, t[0], t[1], t[2]) != null:
					return true
	return false
