extends Node
## Check: Oxgate's east side (tools/make_oxgate_east.py) in the real game, on the squares the city builds:
##   E1 a person's capsule goes in at every door of every building, 2 m, over floor with no step above STEP;
##   E2 every way in off a road is felt every 20 cm from the road's middle to the lot: no kerb, ditch or ledge;
##   E3 Main at the mile road has its lights on all four arms, and with traffic on nobody stands at a green with the
##      road clear ahead (LONG seconds), while cars get through from every arm.
##   E5 South-east School's lane has a crossing on the mile road on both sides of it, its kerbs down at each, and a person's
##      capsule goes from the school's walk over the road to the ballfield's walk with no step above LEDGE.
##   E4 every building's painted windows have their night mask (core/blocks/night_glass.gd): they light after dusk.
##     godot --headless --path . tools/oxgate_east.tscn -- --solo --map=base:region [--part=doors | corner | crossing]
## Ends with OXGATE_EAST_WALK: PASS or FAIL. Made faults, each must FAIL: --break=shut (a pane across one door, E1),
## --break=ledge (the lots read 0.4 m higher, E2), --break=stuck (every light read as green, E3),
## --break=dark (one building more expected to light, E4), --break=bare (the lane's junction read as unpainted, E5); several in one run: --break=shut,ledge,stuck,dark.

const STEP := 0.3
const LEDGE := 0.14         # the most a drive may rise in 20 cm (a kerb is 0.15)
const LONG := 9.0
const WATCH := 320.0       # twice round
const LOOK_ROUND := 40.0   # ...a quarter turn of the head each so many seconds
const CORNER := Vector2i(-48, 80)
const MID := Vector3(-4850, 0, 7950)

var main: Node
var failed := 0
var broke := ""
var part := ""
var crossed := false         # the crossing's check ran to its end (a script error in it is a fault too)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.trim_prefix("--break=")
		if a.begins_with("--part="):
			part = a.trim_prefix("--part=")
	run()


func _say(ok: bool, text: String) -> void:
	failed += 0 if ok else 1
	print("%s %s" % ["  pass" if ok else "  FAIL", text])


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.4, p + Vector3.DOWN * 2.5, 1)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## In at a door from a step outside it: "" or what is wrong.
## (`side`: the door is in a wall that faces along x, not z.)
func _goes_in(node: Node3D, at: Vector2, side := false, steps := 41) -> String:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4                        # (from a step's height up to 1.7 m)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.collision_mask = 1
	var last := -INF
	for i in steps:
		var p: Vector3 = node.global_transform * (Vector3(at.x - signf(at.x) * i * 0.05, 0.0, at.y) if side else Vector3(at.x, 0.0, at.y - signf(at.y) * i * 0.05))
		p.y = last if last > -INF else node.global_position.y
		var y := _floor(p)
		if y == -INF:
			return "no floor %.2f m in" % (i * 0.05)
		if last > -INF and absf(y - last) > STEP:
			return "a step of %.2f m, %.2f m in" % [y - last, i * 0.05]
		last = y
		q.transform = Transform3D(Basis.IDENTITY, Vector3(p.x, y + 0.31 + 0.7, p.z))
		var hits: Array = main.get_world_3d().direct_space_state.intersect_shape(q, 1)
		if not hits.is_empty():
			return "%s in the way %.2f m in" % [(hits[0]["collider"] as Node).get_path(), i * 0.05]
	return ""


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var n := 0
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if not nm.begins_with("oxgate_east_") or part in ["corner", "crossing"]:
			continue
		n += 1
		var k := Vector2i(int(c["at"][0]), int(c["at"][1]))
		var mid := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(Vector3(mid.x + 47.0, 0, 7950.0 if absf(mid.z - 7950.0) < 60.0 else mid.z + 47.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.0).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		var doors := 0
		var bad: Array = []
		for b: Node3D in (root as Node).find_children("*", "Node3D", true, false).filter(func(x): return x.has_meta("doors")):
			for d: Array in b.get_meta("doors"):
				if "shut" in broke and n == 2 and doors == 0:
					_block(b.global_transform * Transform3D(Basis.IDENTITY, Vector3(d[0], 1.0, d[1] - signf(d[1]) * 0.9)))
					await get_tree().physics_frame
					await get_tree().physics_frame
				doors += 1
				var why := _goes_in(b, Vector2(d[0], d[1]), d.size() > 2)
				if why != "":
					bad.append("%s's door at (%.1f, %.1f): %s" % [b.name, d[0], d[1], why])
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var ways: Array = scene.get_meta("ways", [])
		var open: bool = scene.get_meta("open_ground", false)      # (a field, a green: no building, and maybe no way in for a car)
		scene.free()
		if open and doors == 0 and ways.is_empty():
			continue
		_say((doors > 0 or open) and bad.is_empty(), "E1 %s: %d doors walked in at%s" % [nm, doors, "" if bad.is_empty() else "; " + "; ".join(bad)])
		var masks := {}                      # the painted buildings whose windows light: each model has its own mask
		for mesh: MeshInstance3D in (root as Node).find_children("*", "MeshInstance3D", true, false):
			for i in (mesh.mesh.get_surface_count() if mesh.mesh != null else 0):
				var mat: Material = mesh.get_active_material(i)
				if mat is ShaderMaterial and mat.get_shader_parameter("lit_mask") != null:
					masks[mat.get_shader_parameter("lit_mask")] = true
		var built: int = (root as Node).find_children("*", "Node3D", true, false).filter(func(x): return x.has_meta("doors")).size() + (1 if "dark" in broke else 0)
		_say((built > 0 or open) and masks.size() >= built * 2, "E4 %s: %d sets of windows that light at night, for %d buildings near and far" % [nm, masks.size(), built])
		var most := 0.0
		var where := ""
		for w: Array in ways:
			var a := Vector2((w[0] + w[2]) * 0.5, (w[1] + w[3]) * 0.5)
			var out := Vector2(signf(w[2] if w[2] >= 46.0 else w[0]), 0) if maxf(absf(w[0]), absf(w[2])) >= 46.0 else Vector2(0, signf(w[3] if w[3] >= 46.0 else w[1]))
			var from := Vector2(a.x if out.x == 0 else out.x * 50.0, a.y if out.y == 0 else out.y * 50.0)
			var last := -INF
			for i in 75:
				var p := from - out * i * 0.2
				var y := _floor(main.ground(mid + Vector3(p.x, 0, p.y)))
				if "ledge" in broke and i > 60:
					y += 0.4
				if last > -INF and absf(y - last) > most:
					most = absf(y - last)
					where = "(%.1f, %.1f)" % [p.x, p.y]
				last = y
		_say(not ways.is_empty() and most <= LEDGE, "E2 %s: %d ways in off the road, the highest step %.2f m at %s" % [nm, ways.size(), most, where])
	if part != "doors":
		await _crossing(me, city)
		_say(crossed, "E5 was judged")
		if part != "crossing":
			await _corner(me, city)
	if part not in ["corner", "crossing"]:
		var written: int = Array(DirAccess.get_files_at("res://mods/base/blocks")).filter(func(f): return f.begins_with("oxgate_east_") and f.ends_with(".tscn")).size()
		_say(n >= 3 and n == written, "E0 %d of the %d places written are on the map" % [n, written])
	print("OXGATE_EAST_WALK: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


func _block(at: Transform3D) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = Vector3(4, 2, 0.1)
	b.add_child(c)
	main.add_child(b)
	b.global_transform = at


## From the school's walk over the mile road to the ballfield's, on the crossing north of the school's lane.
func _crossing(me: Node3D, city: Node) -> void:
	var at := Vector3(-4850, 0, 8900)
	me.global_position = main.ground(at + Vector3(20, 0, 8)) + Vector3.UP * 0.5
	var t := 0.0
	while t < 90.0 and not (city.is_loaded(Vector2i(-48, 89)) and city.is_loaded(Vector2i(-49, 89))):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(2.0).timeout
	var stripes := {}
	var mid := Vector2.ZERO
	for rec: Dictionary in city.ways.junction_records().records.values():
		if (rec["at"] as Vector2).distance_to(Vector2(at.x, at.z)) > 1.0:
			continue
		for one: Dictionary in city.ways.junction_paint_of(rec):
			if one["what"] == "crossing" and not "bare" in broke:
				var q: Vector2 = (one["poly"][0] + one["poly"][2]) * 0.5
				var side := "north" if q.y < at.z else "south"
				stripes[side] = int(stripes.get(side, 0)) + 1
				if side == "north":
					mid.y = q.y
	_say(stripes.size() == 2 and stripes.values().min() >= 4, "E5 the school's lane: painted crossings on the mile road %s" % stripes)
	var last := -INF
	var most := 0.0
	var blocked := ""
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = body
	query.collision_mask = 1
	for i in 241:
		var p: Vector3 = main.ground(Vector3(at.x + 12.0 - i * 0.1, 0, mid.y))
		var y := _floor(p)
		if last > -INF:
			most = maxf(most, absf(y - last))
		last = y
		query.transform = Transform3D(Basis.IDENTITY, Vector3(p.x, y + 0.31 + 0.7, p.z))
		var hits: Array = main.get_world_3d().direct_space_state.intersect_shape(query, 1)
		if not hits.is_empty() and hits[0]["collider"] != me and blocked == "":
			blocked = "; %s in the way at x %.1f" % [(hits[0]["collider"] as Node).get_path(), p.x - at.x]
	_say(most <= LEDGE and blocked == "", "E5 over the mile road on foot at z %.1f, 24 m: the highest step %.2f m%s" % [mid.y, most, blocked])
	crossed = true


func _corner(me: Node3D, city: Node) -> void:
	var posts: Array = city.signal_posts.filter(func(p): return p[0] == CORNER)
	_say(posts.size() == 4, "E3 lights on %d arms of Main at the mile road" % posts.size())
	var arm := {}                            # which way its traffic goes -> the place it comes from
	for p: Array in posts:
		arm[Vector2i(roundi(p[3].x), roundi(p[3].z))] = p[1]
	me.global_position = main.ground(MID + Vector3(16, 0, 16)) + Vector3.UP * 0.5
	Rules.set_value("base:traffic", 40)
	var seen := {}                           # car -> [the arm it came in by, where it last was, seconds stood at a green]
	var through := {}
	var stood: Array = []
	var t := 0.0
	while t < (WATCH if broke == "" else 120.0):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
		me.rotation.y = floorf(t / LOOK_ROUND) * PI * 0.5      # (mods/base/scripts/ambient.gd puts no car on within 100 m in sight: facing north all the while, 102 of 104 cars came from the south)
		me.global_position = main.ground(MID + Vector3(16, 0, 16)) + Vector3.UP * 0.5
		var cars: Array = get_tree().get_nodes_in_group("vehicles")
		for v: Node3D in cars:
			var off := (v.global_position - MID) * Vector3(1, 0, 1)
			var id := v.get_instance_id()
			if off.length() > 60.0:
				seen.erase(id)
				continue
			var along := Vector2i(-signi(roundi(off.x)), 0) if absf(off.x) > absf(off.z) else Vector2i(0, -signi(roundi(off.z)))
			var aside := absf(off.z) if along.x != 0 else absf(off.x)
			if not seen.has(id):
				if off.length() > 25.0 and aside < 8.0:
					seen[id] = [along, off, 0.0]
				continue
			var s: Array = seen[id]
			var moved: float = off.distance_to(s[1])
			var before: float = (s[1] as Vector3).length()
			s[1] = off
			if off.length() < 9.0 and before >= 9.0:
				through[s[0]] = through.get(s[0], 0) + 1
			if along != s[0] or off.length() < 9.0 or off.length() > 26.0 or not arm.has(along):
				continue
			var green: bool = "stuck" in broke or city.light_for(arm[along], CORNER) == "green"
			var ahead: bool = cars.any(func(o: Node3D) -> bool:
				var d := (o.global_position - v.global_position) * Vector3(1, 0, 1)
				return o != v and d.length() < 14.0 and d.dot(Vector3(along.x, 0, along.y)) > 0.0)
			s[2] = s[2] + 0.5 if green and moved < 0.15 and not ahead else 0.0
			if s[2] == LONG:
				stood.append("at (%.0f, %.0f) after %.0f s" % [off.x, off.z, t])
	var names := {Vector2i(1, 0): "west", Vector2i(-1, 0): "east", Vector2i(0, 1): "north", Vector2i(0, -1): "south"}
	var told: Array = []
	for d: Vector2i in names:
		told.append("%s %d" % [names[d], through.get(d, 0)])
	_say(through.size() == 4, "E3 cars through the corner in %.0f s, by the arm they came in by: %s" % [t, ", ".join(told)])
	_say(stood.is_empty(), "E3 stood %.0f s at a green with the road clear: %s" % [LONG, "nobody" if stood.is_empty() else ", ".join(stood)])
