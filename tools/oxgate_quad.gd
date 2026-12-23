extends "res://tools/oxgate_main.gd"
## Check: Oxgate's university north of Elm walk (tools/make_oxgate_quad.py), in the real game on the squares the city builds:
##   Q0 every square stands with the buildings it was written with, on ground with no hole in it, and its streets go on or turn;
##   Q1 a person's own capsule walks every way each square lists ("foot"): the sidewalks and walks, between the bollards, the worn paths, and
##      in at every door, front, back and side, over a floor with no step higher than STEP;
##   Q2 a pickup drives every line it lists ("drives"): the alley, its turns, the empty parking places, up to both dumpster pens;
##   Q3 every painted building's windows are ready to light at night, close by and in its far version (mods/base/painted.json);
##   Q4 people have somewhere to walk there, and what is laid on the ground (worn paths, stripes) is drawn.
##     godot --headless --path . tools/oxgate_quad.tscn -- --solo --map=base:region
## Ends with OXGATE_QUAD_WALK: PASS or FAIL. To see it fail: --break=post (a post on Station Street's sidewalk, Q1), --break=shut (a pane
## across the library's west door, Q1), --break=drive (a post before a pen, Q2), --break=dark (one building's windows read as missing, Q3),
## --break=gone (a building read as missing, Q0).

const NightGlass := preload("res://core/blocks/night_glass.gd")
const OLD_MAIN := Vector2i(-72, 78)      # Sixth Street goes on south from here once Old Main's squares stand (tools/make_oxgate_campus.py)


func _say(ok: bool, what: String) -> void:
	print("OXGATE_QUAD_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A person along a line of places (metres from a square's middle), a quarter of a metre at a time. Each step takes its height from
## main.ground() at both its ends; in a building, from the floor felt under it. What stops them, or "".
func _walk(middle: Vector3, line: Array) -> String:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7 - STEP
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var last := -INF
	var long := 0.0
	for n in line.size() - 1:
		var a := middle + Vector3(line[n][0], 0, line[n][1])
		var b := middle + Vector3(line[n + 1][0], 0, line[n + 1][1])
		var parts := maxi(1, ceili(a.distance_to(b) / 0.25))
		long += a.distance_to(b)
		for i in parts:
			var p: Vector3 = main.ground(a.lerp(b, float(i) / parts))
			var q: Vector3 = main.ground(a.lerp(b, float(i + 1) / parts))
			if last == -INF:
				last = p.y
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, maxf(last, q.y) + 0.9, q.z), Vector3(q.x, minf(last, q.y) - 0.9, q.z), FIXED))
			if hit.is_empty():
				return "no floor at (%.1f, %.1f)" % [q.x - middle.x, q.z - middle.z]
			var y: float = hit["position"].y
			if absf(y - last) > STEP:
				return "a step of %.2f m at (%.1f, %.1f)" % [y - last, q.x - middle.x, q.z - middle.z]
			var up := maxf(last, y) + STEP + body.height * 0.5 + 0.02
			if _goes(body, Basis.IDENTITY, Vector3(p.x, up, p.z), Vector3(q.x, up, q.z)) < 1.0:
				return "at (%.1f, %.1f) %s" % [q.x - middle.x, q.z - middle.z, _met(body, Vector3(q.x, up, q.z))]
			last = y
	return "" if long > 1.5 else "a line of %.1f m: nobody walked" % long


## A pickup's box along a line, every 2 m, turned the way it goes: what it meets.
func _drive(middle: Vector3, line: Array) -> String:
	var truck := BoxShape3D.new()
	truck.size = Vector3(2.1, 1.4, 5.2)
	var long := 0.0
	for n in line.size() - 1:
		var a := Vector3(line[n][0], 0, line[n][1])
		var b := Vector3(line[n + 1][0], 0, line[n + 1][1])
		var basis := Basis.looking_at((b - a).normalized())
		var parts := ceili(a.distance_to(b) / 2.0)
		long += a.distance_to(b)
		for i in parts:
			var p: Vector3 = main.ground(middle + a.lerp(b, float(i) / parts))
			var q: Vector3 = main.ground(middle + a.lerp(b, float(i + 1) / parts))
			var y := maxf(p.y, q.y) + 1.1
			if _goes(truck, basis, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
				return "at (%.1f, %.1f) %s" % [q.x - middle.x, q.z - middle.z, _met(truck, Vector3(q.x, y, q.z))]
	return "" if long > 4.0 else "a line of %.1f m: nobody drove" % long


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var old_main := false
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var at := Vector2i(int(c["at"][0]), int(c["at"][1]))
		old_main = old_main or at == OLD_MAIN
		if str(c.get("block", "")).begins_with("base:oxgate_quad_"):
			squares[str(c["block"]).trim_prefix("base:")] = at
	_say(squares.size() == 6, "Q0 %d squares on the map" % squares.size())
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		var middle := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(middle + Vector3(0, 0, -46)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.5).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "Q0 %s was not built" % nm)
			continue
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var foot: Array = scene.get_meta("foot", [])
		var drives: Array = scene.get_meta("drives", [])
		var holds: int = scene.get_meta("holds", 0)
		var laid: bool = scene.has_node("Laid")
		scene.free()
		var stand: Array = (root as Node).find_children("*", "Node3D", true, false).filter(func(n): return n.has_meta("about"))
		if broke == "gone" and nm.contains("_67_"):
			stand.pop_back()
		var holes := 0
		for x in range(-48, 49, 6):
			for z in range(-48, 49, 6):
				if _floor(main.ground(middle + Vector3(x, 0, z)) + Vector3.UP * 0.5) == -INF:
					holes += 1
		var stops: Array = []
		for corner: Vector2i in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			if (city.roads.get(corner, []) as Array).size() == 1 and (old_main or corner != OLD_MAIN):
				stops.append(corner)
		_say(stand.size() == holds and holes == 0 and stops.is_empty(), "Q0 %s: %d buildings and pens stand (written with %d), %d holes in the ground, streets that stop: %s" % [nm, stand.size(), holds, holes, "none" if stops.is_empty() else str(stops)])
		if broke == "post" and nm.contains("_69_"):
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(12, 0, -41)) + Vector3.UP * 0.5), Vector3(0.12, 1.0, 0.12))
		if broke == "shut" and nm.contains("_70_"):
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(-33.6, 0, 3)) + Vector3.UP * 1.5), Vector3(0.2, 4, 6))
		if broke == "drive" and nm.contains("_68_"):
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(38, 0, 5.9)) + Vector3.UP), Vector3(0.3, 2, 0.3))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var stopped: Array = []
		var far := 0.0
		for f: Array in foot:
			var met := _walk(middle, f[1])
			if met != "":
				stopped.append("%s: %s" % [f[0], met])
			for n in (f[1] as Array).size() - 1:
				far += Vector2(f[1][n][0], f[1][n][1]).distance_to(Vector2(f[1][n + 1][0], f[1][n + 1][1]))
		_say(stopped.is_empty() and foot.size() >= 4, "Q1 %s: %d ways walked, %.0f m, doors and all%s" % [nm, foot.size() - stopped.size(), far, "" if stopped.is_empty() else "; stopped on %s" % "; ".join(stopped)])
		if not drives.is_empty():
			var held: Array = []
			for d: Array in drives:
				var met := _drive(middle, d)
				if met != "":
					held.append("from %s: %s" % [d[0], met])
			_say(held.is_empty(), "Q2 %s: %d ways driven%s" % [nm, drives.size() - held.size(), "" if held.is_empty() else "; held up %s" % "; ".join(held)])
		var dark: Array = []
		var lit := 0
		for b: Node in stand:
			var model := b.scene_file_path.get_file().get_basename()
			if not model.contains("_painted") or str(b.name) == "Pen":
				continue
			var near := 0
			var away := 0
			for mi: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false):
				for s in mi.mesh.get_surface_count() if mi.mesh else 0:
					var m := mi.get_active_material(s) as ShaderMaterial
					if m != null and m.shader != null and m.shader.code.contains("oc_window_light"):
						if b.has_node("Far") and (mi == b.get_node("Far") or b.get_node("Far").is_ancestor_of(mi)):
							away += 1
						else:
							near += 1
			if near == 0 or away == 0 or not NightGlass.painted(model).has("lit") or (broke == "dark" and lit + dark.size() == 0):
				dark.append("%s (%s, %d near, %d far)" % [b.name, model, near, away])
			else:
				lit += 1
		if lit + dark.size() > 0:
			_say(dark.is_empty(), "Q3 %s: %d painted buildings with windows to light, near and far%s" % [nm, lit, "" if dark.is_empty() else "; dark: %s" % ", ".join(dark.slice(0, 5))])
		var loops: Array = city._foot_loops(k, city.cells[k], 41.0)
		var sheet: Array = (root as Node).find_children("Laid", "MeshInstance3D", true, false)
		_say(not loops.is_empty() and sheet.is_empty() != laid, "Q4 %s: %d loops for people to walk; laid on the ground: %s" % [nm, loops.size(), "%d triangles" % ((sheet[0] as MeshInstance3D).mesh.get_faces().size() / 3) if not sheet.is_empty() else "nothing" if not laid else "MISSING"])
	print("OXGATE_QUAD_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
