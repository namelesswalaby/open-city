extends Node
## Check: the shops on Oxgate's highway outside the strip (tools/make_oxgate_highway.py), in the real game on the squares
## the city builds. The ways are the generator's own (tools/oxgate_highway_routes.json); what stands in them is the game's:
##   H0 every one of its squares is on the map and is built, with its buildings;
##   H1 a car's width goes from the highway up every drive, round every lane and to the far end of every car park, over
##      ground that never steps more than STEP in a metre, and meets nothing solid;
##   H2 a person's capsule goes through every door on the ground floor, in and out, with a floor under it;
##   H4 every building with painted windows wears the material that lights them, near and far, and a plain one has lit panes;
##   H3 a truck's height and width go the whole way round where there is one;
##   H5 the game's longest truck (base:army_truck, no trailer exists), somebody at its wheel, gets round each of the three
##      tightest corners on those ways: on the paving, meeting nothing solid, unhurt. --truck=bus tries the bus instead.
##     godot --headless --path . tools/oxgate_highway.tscn -- --solo --map=base:region
## Ends with OXGATE_HIGHWAY_GAME: PASS or FAIL. To see it fail: --break=door (a pane across the first door), --break=post (a post in
## the first drive), --break=gone (a building read as missing), --break=dark (one building's lit material read as missing),
## --break=corner (a block in the truck's way out of the first corner).

const STEP := 0.3
const FIXED := 1
const ROUTES := "res://tools/oxgate_highway_routes.json"
const CORNERS := {"Grain elevator": Vector2(-6266, 6235), "Lumber yard": Vector2(-6610, 5497), "Truck stop": Vector2(-6175, 5157)}

var main: Node
var failed := 0
var broke := ""
var truck := "army_truck"


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--truck="):
			truck = a.get_slice("=", 1)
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


## The point of a way a distance along it from one of its points (backwards for less than nothing), run on straight past an end.
func _ahead(line: PackedVector2Array, i: int, far: float) -> Vector2:
	var step := 1 if far >= 0.0 else -1
	var left := absf(far)
	while i + step >= 0 and i + step < line.size():
		var d := line[i].distance_to(line[i + step])
		if d >= left:
			return line[i].move_toward(line[i + step], left)
		left -= d
		i += step
	return line[i] + (line[i] - line[i - step * 8]).normalized() * left


## A real truck driven round one corner of a way, by the same pedals and wheel a player has.
func _corner(nm: String, way: Array, corner: Vector2, paving: Array, post: bool) -> void:
	var line := PackedVector2Array()
	for p: Array in way:
		line.append(Vector2(p[0], p[1]))
	var mid := 0
	for i in line.size():
		if line[i].distance_to(corner) < line[mid].distance_to(corner):
			mid = i
	var from := mid
	var run := 0.0
	while from > 0 and run < 22.0:
		run += line[from].distance_to(line[from - 1])
		from -= 1
	var to := mid
	run = 0.0
	while to < line.size() - 1 and run < 22.0:
		run += line[to].distance_to(line[to + 1])
		to += 1
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var start := line[from]
	var head := (_ahead(line, from, 5.0) - start).normalized()
	var at := Vector3(start.x, _ground(start.x, start.y) + 0.9, start.y)
	var side := Vector3(head.y, 0, -head.x)
	me.global_position = at + side * 2.6
	city.refresh(true)
	var t := 0.0
	while t < 60.0 and not city.ground_ready(at):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(2.0).timeout
	var car: Node3D = main.spawn_entity({"id": "base:" + truck, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "H5 %s: nobody in the seat of the %s" % [nm, truck])
		car.queue_free()
		return
	if post:
		var q := _ahead(line, mid, 9.0)
		_block(Vector3(q.x, _ground(q.x, q.y) + 1.0, q.y), Vector3(4.0, 2.0, 4.0))
	var def: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/%s.json" % truck))
	var half_track: float = float(def.get("track", 1.7)) * 0.5
	var half_base: float = float(def.get("wheel_base", 3.1)) * 0.5
	var box := BoxShape3D.new()
	box.size = Vector3(def["body"][0], 2.2, def["body"][2])
	var health: float = car.health
	var near := from
	var off := 0.0
	var off_at := Vector2.ZERO
	var met := ""
	var still := 0
	var arrived := false
	for frame in 60 * 45:
		var here := Vector2(car.global_position.x, car.global_position.z)
		for i in range(near, mini(near + 12, to + 1)):
			if line[i].distance_to(here) < line[near].distance_to(here):
				near = i
		if near >= to - 1:
			arrived = true
			break
		var aim := _ahead(line, near, 5.0)
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(clampf((2.5 - speed) * 0.8, 0.0, 1.0), clampf(atan2(local.x, local.z) * 1.65, -1.0, 1.0), clampf((speed - 2.9) * 0.75, 0.0, 1.0))
		await get_tree().physics_frame
		still = still + 1 if car.linear_velocity.length() < 0.3 and frame > 180 else 0
		if still > 240:
			break
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				var w3: Vector3 = car.global_transform * Vector3(sx * half_track, 0, sz * half_base)
				var w := Vector2(w3.x, w3.z)
				var out := INF
				for r: Array in paving:
					out = minf(out, w.distance_to(w.clamp(Vector2(r[0], r[1]), Vector2(r[2], r[3]))))
				if out > off:
					off = out
					off_at = w
		if met == "":
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.collision_mask = FIXED
			q.exclude = [car.get_rid()]
			var c: Vector3 = car.global_position
			q.transform = Transform3D(Basis(Vector3.UP, car.global_rotation.y), Vector3(c.x, _ground(c.x, c.z) + 0.55 + box.size.y * 0.5, c.z))
			for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 1):
				met = "%s at (%.1f, %.1f)" % [(hit["collider"] as Node).get_path(), c.x, c.z]
	me.auto_drive = Vector3(0, 0, 1)
	var bad: Array = []
	if not arrived:
		bad.append("stopped at (%.1f, %.1f)" % [car.global_position.x, car.global_position.z])
	if met != "":
		bad.append("met " + met)
	if off > 0.3:
		bad.append("a wheel %.2f m off the paving at (%.1f, %.1f)" % [off, off_at.x, off_at.y])
	if car.health < health:
		bad.append("health %.0f of %.0f" % [car.health, health])
	_say(bad.is_empty(), "H5 %s: the %s round the corner at (%.0f, %.0f), a wheel at most %.2f m off the paving%s" % [nm, truck, corner.x, corner.y, off, "" if bad.is_empty() else ": " + "; ".join(bad)])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()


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
		if CORNERS.has(nm):
			await _corner(nm, place["trucks"][0], CORNERS[nm], place["paving"], broke == "corner" and nm == CORNERS.keys()[0])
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
