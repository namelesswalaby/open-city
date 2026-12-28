extends "res://tools/oxgate_east.gd"
## Check: Oxgate's streets of homes (tools/make_oxgate_streets.py) in the real game, square by square as the city builds them:
##   S1 a person's capsule goes in at every front door, DEEP m, over floor with no step above STEP;
##   S2 every drive: a car's box goes from the drive out on to the road with nothing in its way, no step above KERB
##     (the square it drives out into is waited for first: its ground is part of the way);
##   S3 people's own paths along the sidewalks: a person's capsule is swept from each point to the next, both taken from the
##      ground itself, a few metres at a time so that it follows the land;
##   S4 every painted house has its night mask, near and far;
##   S0 every square written is on the map.
##     godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region [--squares=57_77,56_79]
## With --memory=x,z it only stands there until every square near is up and prints the memory in use (OXGATE_STREETS_MEMORY).
## Ends with OXGATE_STREETS_WALK: PASS or FAIL. Made faults, each must FAIL: --break=shut (a pane across one door),
## --break=wall (a wall across one drive), --break=post (a post on one sidewalk), --break=dark (one more house expected to light).

const DEEP := 72            # steps of 5 cm in at a door
const KERB := 0.17


func _wait_for(city: Node, k: Vector2i) -> Node:
	var t := 0.0
	while t < 90.0 and not city.is_loaded(k):
		await get_tree().create_timer(0.25).timeout
		t += 0.25
	await get_tree().create_timer(0.6).timeout
	return city.cells.get(k, {}).get("root")


func _free(shape: Shape3D, at: Transform3D) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = 1
	q.transform = at
	q.exclude = [(main.local_player() as CollisionObject3D).get_rid()]
	var hits: Array = main.get_world_3d().direct_space_state.intersect_shape(q, 1)
	return "" if hits.is_empty() else str((hits[0]["collider"] as Node).get_path())


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--squares="):
			only = Array(a.trim_prefix("--squares=").split(","))
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--memory="):
			await _memory(me, city, a.trim_prefix("--memory=").split_floats(","))
			return
	var person := CapsuleShape3D.new()
	person.radius = 0.3
	person.height = 1.4
	var car := BoxShape3D.new()
	car.size = Vector3(1.8, 0.9, 1.8)
	var n := 0
	var doors := 0
	var drives := 0
	var paths := 0
	var homes := 0
	var step := 0.0
	var made := false                       # the pane or the wall stands
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if not nm.begins_with("oxgate_st_") or not only.is_empty() and not only.has(nm.trim_prefix("oxgate_st_")):
			continue
		n += 1
		var k := Vector2i(int(c["at"][0]), int(c["at"][1]))
		var mid := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(mid + Vector3(47, 0, 47)) + Vector3.UP * 0.5
		var root: Node = await _wait_for(city, k)
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		var bad: Array = []
		var kinds := {}
		for b: Node3D in root.find_children("*", "Node3D", true, false).filter(func(x): return x.has_meta("doors")):
			homes += 1
			kinds[b.scene_file_path] = true
			for d: Array in b.get_meta("doors"):
				if "shut" in broke and not made:
					made = true
					_block(b.global_transform * Transform3D(Basis.IDENTITY, Vector3(d[0], 1.4, d[1] - 1.2)))
					await get_tree().physics_frame
					await get_tree().physics_frame
				doors += 1
				var why := _goes_in(b, Vector2(d[0], d[1]), false, DEEP)
				if why != "":
					bad.append("S1 %s at (%.1f, %.1f), door %.1f: %s" % [b.name, b.position.x, b.position.z, d[0], why])
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		for w: Array in scene.get_meta("ways_out", []):
			drives += 1
			var from := mid + Vector3(w[1], 0, w[2])
			var out := (mid + Vector3(w[3], 0, w[4]) - from).normalized()
			var far := from + out * 4.8                # (a drive runs out into the road, which may be the next square's ground)
			var next := Vector2i(roundi(far.x / 100.0), roundi(far.z / 100.0))
			if next != k:
				await _wait_for(city, next)
				if not city.is_loaded(next):
					bad.append("S2 %s: the square it drives into was not built" % w[0])
			if "wall" in broke and not made:
				made = true
				_block(Transform3D(Basis.looking_at(out), main.ground(from + out * 2.0) + Vector3.UP))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var last := -INF
			for i in 30:
				var p: Vector3 = main.ground(from + out * (-1.0 + i * 0.2))
				var y := _floor(p)
				if last > -INF:
					step = maxf(step, absf(y - last))
					if absf(y - last) > KERB:
						bad.append("S2 %s: a step of %.2f m" % [w[0], y - last])
						break
				last = y
				var met := _free(car, Transform3D(Basis.looking_at(out), Vector3(p.x, y + 0.75, p.z)))
				if met != "" and i > 2:
					bad.append("S2 %s: %s in the way at (%.1f, %.1f)" % [w[0], met, p.x, p.z])
					break
		scene.free()
		for loop: Array in [_path_of(nm, mid)]:
			paths += 1 if loop.size() > 1 else 0
			for i in loop.size() - 1:
				var legs := maxi(1, ceili(loop[i].distance_to(loop[i + 1]) / 4.0))
				if "post" in broke and not made:
					made = true
					_block(Transform3D(Basis.IDENTITY, main.ground(loop[i].lerp(loop[i + 1], 0.4)) + Vector3.UP))
					await get_tree().physics_frame
					await get_tree().physics_frame
				for g in legs:
					var a: Vector3 = main.ground(loop[i].lerp(loop[i + 1], float(g) / legs))
					var b: Vector3 = main.ground(loop[i].lerp(loop[i + 1], float(g + 1) / legs))
					var q := PhysicsShapeQueryParameters3D.new()
					q.shape = person
					q.collision_mask = 1
					q.exclude = [(me as CollisionObject3D).get_rid()]
					var y := maxf(a.y, b.y) + 0.31 + 0.7
					q.transform = Transform3D(Basis.IDENTITY, Vector3(a.x, y, a.z))
					q.motion = Vector3(b.x - a.x, 0, b.z - a.z)
					if main.get_world_3d().direct_space_state.cast_motion(q)[0] < 1.0:
						bad.append("S3 the sidewalk is blocked between (%.0f, %.0f) and (%.0f, %.0f)" % [a.x, a.z, b.x, b.z])
						break
		var masks := {}
		for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			for i in (mesh.mesh.get_surface_count() if mesh.mesh != null else 0):
				var mat: Material = mesh.get_active_material(i)
				if mat is ShaderMaterial and mat.get_shader_parameter("lit_mask") != null:
					masks[mat.get_shader_parameter("lit_mask")] = true
		if masks.size() < (kinds.size() + (1 if "dark" in broke else 0)) * 2:
			bad.append("S4 %d sets of windows that light, for %d kinds of house near and far" % [masks.size(), kinds.size()])
		if not bad.is_empty():
			_say(false, "%s: %s" % [nm, "; ".join(bad.slice(0, 6))])
	_say(n > 0 and doors >= homes and drives >= homes and homes > 0, "S1 to S4: %d squares, %d homes, %d doors walked in at, %d drives driven out of (the highest step %.2f m), %d sidewalks walked" % [n, homes, doors, drives, step, paths])
	print("  note: %.0f MB of static memory and %d nodes at the end of the walk" % [OS.get_static_memory_usage() / 1048576.0, get_tree().get_node_count()])
	var written: int = Array(DirAccess.get_files_at("res://mods/base/blocks")).filter(func(f): return f.begins_with("oxgate_st_") and f.ends_with(".tscn")).size()
	_say(n == written or not only.is_empty(), "S0 %d of the %d squares written are on the map" % [n, written])
	print("OXGATE_STREETS_WALK: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


## The sidewalks people walk in a square, as its scene gives them, on the map.
func _path_of(nm: String, mid: Vector3) -> Array:
	var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
	var path: Array = (scene.get("more") as Dictionary).get("paths", {}).get("pavement", [])
	scene.free()
	return path.map(func(p): return mid + Vector3(p[0], 0, p[2]))


## The memory in use with every square near a place up, and how many of the squares up are streets of homes.
func _memory(me: Node3D, city: Node, at: PackedFloat64Array) -> void:
	var quiet := 0
	var waited := 0
	while quiet < 180 and waited < 7200:
		me.global_position = main.ground(Vector3(at[0], 0, at[1])) + Vector3.UP * 0.5
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() == 0 else 0
	var of: Dictionary = {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		of[Vector2i(int(c["at"][0]), int(c["at"][1]))] = str(c.get("block", ""))
	var homes := 0
	for k: Vector2i in city.cells:
		homes += 1 if str(of.get(k, "")).begins_with("base:oxgate_st_") else 0
	print("OXGATE_STREETS_MEMORY: %.1f MB static, %.1f MB of it at most, %d nodes, %d squares up, %d of them streets of homes, after %d frames" % [OS.get_static_memory_usage() / 1048576.0, OS.get_static_memory_peak_usage() / 1048576.0, get_tree().get_node_count(), city.cells.size(), homes, waited])
	main.quit_quietly(0)
