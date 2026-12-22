extends Node
## Check: the shops on Oxgate's highway outside the strip (tools/make_oxgate_highway.py), in the real game on the squares
## the city builds. The ways are the generator's own (tools/oxgate_highway_routes.json); what stands in them is the game's:
##   H0 every one of its squares is on the map and is built, with its buildings;
##   H1 a car's width goes from the highway up every drive, round every lane and to the far end of every car park, over
##      ground that never steps more than STEP in a metre, and meets nothing solid;
##   H2 a person's capsule goes through every door on the ground floor, in and out, with a floor under it;
##   H4 every building with painted windows wears the material that lights them, near and far, and a plain one has lit panes;
##   H3 a truck's height and width go the whole way round where there is one.
##     godot --headless --path . tools/oxgate_highway.tscn -- --solo --map=base:region
## Ends with OXGATE_HIGHWAY_GAME: PASS or FAIL. To see it fail: --break=door (a pane across the first door), --break=post (a post in
## the first drive), --break=gone (a building read as missing), --break=dark (one building's lit material read as missing).

const STEP := 0.3
const FIXED := 1
const ROUTES := "res://tools/oxgate_highway_routes.json"

var main: Node
var failed := 0
var broke := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_HIGHWAY_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _ground(x: float, z: float) -> float:
	return (main.ground(Vector3(x, 0, z)) as Vector3).y


## What a shape meets where it stands ("" for nothing).
func _met(shape: Shape3D, at: Vector3) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, at)
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 4):
		return "%s at (%.1f, %.1f)" % [(hit["collider"] as Node).get_path(), at.x, at.z]
	return ""


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.2, p + Vector3.DOWN * 1.2, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


func _block(at: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_position = at


## A way gone along: what is wrong with it, in words ("" for nothing).
func _along(way: Array, radius: float, height: float, over: float) -> String:
	var body := CylinderShape3D.new()
	body.radius = radius
	body.height = height
	var last := INF
	for p: Array in way:
		var y := _ground(p[0], p[1])
		if last < INF and absf(y - last) > STEP:
			return "a step of %.2f m at (%.1f, %.1f)" % [absf(y - last), p[0], p[1]]
		last = y
		var met := _met(body, Vector3(p[0], y + over + height * 0.5, p[1]))
		if met != "":
			return met
	return ""


## What of a building would stay dark at night: its near meshes, or its far version's.
func _dark(node: Node, label: String, first: bool) -> Array:
	var far := node.get_node_or_null("Far")
	var lit := {"near": 0, "far": 0}
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i)
			if m is ShaderMaterial and m.shader != null and (m.shader.code.contains("oc_window_light") or m.shader.code.contains("uniform vec3 lamp")):
				lit["far" if far != null and (mi == far or far.is_ancestor_of(mi)) else "near"] += 1
	if broke == "dark" and first:
		lit["near"] = 0
	var out: Array = []
	if lit["near"] == 0:
		out.append("%s has no lit window near by" % label)
	if far != null and lit["far"] == 0:
		out.append("%s has none far off" % label)
	return out


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var on_map: Dictionary = {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		if str(c.get("block", "")).begins_with("base:oxgate_highway_"):
			on_map[Vector2i(int(c["at"][0]), int(c["at"][1]))] = str(c["block"]).trim_prefix("base:")
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	var seen: Dictionary = {}
	var first := true
	for nm: String in places:
		var place: Dictionary = places[nm]
		var roots: Array = []
		var missing: Array = []
		for sq: Array in place["squares"]:
			var k := Vector2i(int(sq[0]), int(sq[1]))
			seen[k] = true
			if not on_map.has(k):
				missing.append("%s is not on the map" % k)
				continue
			me.global_position = main.ground(Vector3(k.x * 100.0 + (45.0 if k.x == -65 else -45.0), 0, k.y * 100.0)) + Vector3.UP * 0.5
			var t := 0.0
			while t < 90.0 and not city.is_loaded(k):
				await get_tree().create_timer(0.5).timeout
				t += 0.5
			await get_tree().create_timer(1.0).timeout
			var root = city.cells.get(k, {}).get("root")
			if root == null:
				missing.append("%s was not built" % on_map[k])
			else:
				roots.append(root)
		for b: String in place["buildings"]:
			if (broke == "gone" and first) or not roots.any(func(r): return is_instance_valid(r) and (r as Node).find_child(b, true, false) != null):
				missing.append("%s does not stand" % b)
		_say(missing.is_empty(), "H0 %s: %d squares and %d buildings%s" % [nm, place["squares"].size(), place["buildings"].size(), "" if missing.is_empty() else ": " + "; ".join(missing)])
		if broke == "post" and first:
			var at: Array = place["drives"][0][place["drives"][0].size() / 2]
			_block(Vector3(at[0], _ground(at[0], at[1]) + 1.0, at[1]), Vector3(0.3, 2.0, 0.3))
		if broke == "door" and first:
			var w: Array = place["walks"][0]
			_block(Vector3((w[1][0] + w[2][0]) * 0.5, _ground(w[1][0], w[1][1]) + 1.2, (w[1][1] + w[2][1]) * 0.5), Vector3(0.3, 2.4, 0.3))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var bad: Array = place["drives"].map(func(w): return _along(w, 1.0, 1.1, 0.35)).filter(func(e): return e != "")
		_say(bad.is_empty(), "H1 %s: %d drives and lanes%s" % [nm, place["drives"].size(), "" if bad.is_empty() else ": " + "; ".join(bad)])
		var shut: Array = []
		var body := CapsuleShape3D.new()
		body.radius = 0.3
		body.height = 1.6
		for w: Array in place["walks"]:
			var a := Vector3(w[1][0], _ground(w[1][0], w[1][1]), w[1][1])
			var b := Vector3(w[2][0], _ground(w[2][0], w[2][1]), w[2][1])
			var y := maxf(_floor(a), _floor(b))
			if y == -INF or _floor(a) == -INF or _floor(b) == -INF or absf(_floor(a) - _floor(b)) > STEP:
				shut.append("%s has no level floor at (%.1f, %.1f): %.2f and %.2f" % [w[0], a.x, a.z, _floor(a) - a.y, _floor(b) - b.y])
				continue
			for i in 9:
				var p := a.lerp(b, i / 8.0)
				var met := _met(body, Vector3(p.x, y + 0.25 + 0.8, p.z))
				if met != "":
					shut.append("%s: %s" % [w[0], met])
					break
		_say(shut.is_empty(), "H2 %s: %d doors%s" % [nm, place["walks"].size(), "" if shut.is_empty() else ": " + "; ".join(shut)])
		if not place["trucks"].is_empty():
			var stuck: Array = place["trucks"].map(func(w): return _along(w, 1.5, 3.4, 0.5)).filter(func(e): return e != "")
			_say(stuck.is_empty(), "H3 %s: the trucks' way round%s" % [nm, "" if stuck.is_empty() else ": " + "; ".join(stuck)])
		var dark: Array = []
		for b: String in place["buildings"]:
			for root in roots:
				var node: Node = (root as Node).find_child(b, true, false) if is_instance_valid(root) else null
				if node != null:
					dark.append_array(_dark(node, b, first))
		_say(dark.is_empty(), "H4 %s: its windows at night%s" % [nm, "" if dark.is_empty() else ": " + "; ".join(dark)])
		first = false
	var left: Array = on_map.keys().filter(func(k): return not seen.has(k))
	print("OXGATE_HIGHWAY_GAME squares of ground alone, not visited: %s" % [left])
	print("OXGATE_HIGHWAY_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
