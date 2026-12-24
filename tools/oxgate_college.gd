extends Node
## Check: the second college's ground (tools/make_oxgate_college.py, from art/map/plan_oxgate_campus.py), in the real game on the
## squares the city builds. Every way comes from tools/oxgate_college_ways.json, which the generator writes:
##   C1 each square and each building stands;
##   C2 every walk and worn short cut: a person's own capsule goes the length of it, half a metre at a time, with nothing in the
##      way, a floor under every step, and no step up or down over STEP;
##   C3 every door that stands open: the same, from outside it to 3 m past the wall it is in (the north hall's passage, through it);
##   C4 every drive: a pickup's box goes the length of it and meets nothing that stays put;
##   C5 the truck's way, once the yard stands: an articulated truck's outline goes in by one gate, round the yard and out by the other;
##   C6 what is laid on the land lies on it: no corner of it under the ground or more than HIGH over it;
##   C7 at night each building's own windows light, near and far off, and nothing of its rooms does: their paint is a second picture,
##      which the windows' places mean nothing on (core/blocks/night_glass.gd, paint_windows, leaves out a surface called "inside").
##   C8 Main's crossing by the students' path: striped from curb to curb, every stripe there and on top of the road as it is drawn, and a person goes
##      from sidewalk to sidewalk on either edge and down the middle of it, nothing in the way, no step over the curb's own.
##     godot --headless --path . tools/oxgate_college.tscn -- --solo --map=base:region
## Ends with OXGATE_COLLEGE: PASS or FAIL. To see it fail: --break=wall (a wall across the first walk, C2), --break=shut (a pane across
## the first door, C3), --break=inside (a low wall a metre inside every door, C3: each of them must be named), --break=post (a post in the first drive, C4), --break=sunk (the laid ground read 0.2 m lower, C6),
## --break=gate (a car's length of wall in the truck's way, C5), --break=dark (the lists of windows read as empty, C7), --break=bars (all but the outer stripes of Main's crossing left out, C8), --break=under (its stripes read 0.05 m lower, C8), --break=crossing
## (a post in the middle of Main's crossing, C8).

const STEP := 0.3
const HIGH := 0.14
const FIXED := 1
const CURB := 0.2                    # the curb as built, 0.19 on foot: no ramp can be had there (core/ways.gd drops curbs only at junctions)
const ROAD_OVER := 0.08              # how far over the land a road is drawn (core/ways.gd): a stripe lower than that is under it
const CROSSING := Rect2(-3212.0, 7943.3, 4.0, 14.0)

var main: Node
var failed := 0
var broke := ""
var plan: Dictionary = {}
var faults: Dictionary = {}         # what it is -> [words]
var metres: Dictionary = {}
var highest := 0.0
var lowest_laid := INF
var highest_laid := -INF
var lit_near := 0
var lit_far := 0
var curb := 0.0
var stripes := Vector2(INF, -INF)
var bars := {}                      # Main's crossing: the stripes seen, by where each begins, a quarter of a metre to a place


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_COLLEGE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _space() -> PhysicsDirectSpaceState3D:
	return main.get_world_3d().direct_space_state


func _goes(shape: Shape3D, a: Vector3, b: Vector3, turn := Basis.IDENTITY) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.exclude = [main.local_player().get_rid()]
	for t: float in [0.0, 1.0]:
		q.transform = Transform3D(turn, a.lerp(b, t))
		for hit: Dictionary in _space().intersect_shape(q, 1):
			var n: Node = hit["collider"]
			return "%s/%s at (%.1f, %.1f)" % [n.get_parent().name, n.name, q.transform.origin.x, q.transform.origin.z]
	q.transform = Transform3D(turn, a)
	q.motion = b - a
	var part: float = _space().cast_motion(q)[0]
	return "" if part >= 1.0 else "something at (%.1f, %.1f)" % [lerpf(a.x, b.x, part), lerpf(a.z, b.z, part)]


## The floor under a place: the first solid thing down from a metre and a half over `near`.
func _floor(x: float, z: float, near: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, near + 1.5, z), Vector3(x, near - 2.5, z), FIXED)
	q.exclude = [main.local_player().get_rid()]
	var hit: Dictionary = _space().intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


func _wall(at: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_position = at


func _fault(kind: String, words: String) -> void:
	if not faults.has(kind):
		faults[kind] = []
	if faults[kind].size() < 12:
		faults[kind].append(words)


func _places(line: Array, step: float) -> Array:
	var out: Array = []
	for i in line.size() - 1:
		var a := Vector2(line[i][0], line[i][1])
		var b := Vector2(line[i + 1][0], line[i + 1][1])
		var n := maxi(1, ceili(a.distance_to(b) / step))
		for j in n:
			out.append(a.lerp(b, float(j) / n))
	out.append(Vector2(line[-1][0], line[-1][1]))
	return out


## Follows one line on foot, only where it lies in square k.
func _walk(kind: String, nm: String, line: Array, k: Vector2i) -> void:
	var body := CapsuleShape3D.new()
	body.radius = 0.35                              # (the player's own: core/player.gd)
	body.height = 1.8
	var last := Vector3.INF
	for p: Vector2 in _places(line, 0.25):
		if Vector2i(roundi(p.x / 100.0), roundi(p.y / 100.0)) != k and not kind in ["C3", "C8"]:
			last = Vector3.INF
			continue
		var y := _floor(p.x, p.y, last.y if last != Vector3.INF else main.ground(Vector3(p.x, 0, p.y)).y)
		if y == -INF:
			_fault(kind, "%s: no floor at (%.1f, %.1f)" % [nm, p.x, p.y])
			last = Vector3.INF
			continue
		var here := Vector3(p.x, y, p.y)
		if last != Vector3.INF:
			metres[kind] = float(metres.get(kind, 0.0)) + Vector2(here.x - last.x, here.z - last.z).length()
			highest = maxf(highest, absf(here.y - last.y))
			if absf(here.y - last.y) > STEP:
				_fault(kind, "%s: a step of %.2f m at (%.1f, %.1f)" % [nm, here.y - last.y, p.x, p.y])
			if kind == "C8":
				curb = maxf(curb, absf(here.y - last.y))
				if absf(here.y - last.y) > CURB:
					_fault(kind, "%s: a step of %.2f m, over the curb's, at (%.1f, %.1f)" % [nm, here.y - last.y, p.x, p.y])
			var up := maxf(here.y, last.y) + STEP + body.height * 0.5      # (its feet a step up: what is lower is stepped on)
			var met := _goes(body, Vector3(last.x, up, last.z), Vector3(here.x, up, here.z))
			if met != "":
				_fault(kind, "%s: %s" % [nm, met])
		last = here


func _drive(line: Array, k: Vector2i, n: int) -> void:
	var box := BoxShape3D.new()
	box.size = Vector3(2.1, 1.3, 5.2)
	var pts := _places(line, 1.0)
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		if Vector2i(roundi(a.x / 100.0), roundi(a.y / 100.0)) != k:
			continue
		var turn := Basis(Vector3.UP, atan2(b.x - a.x, b.y - a.y))
		var y := maxf(main.ground(Vector3(a.x, 0, a.y)).y, main.ground(Vector3(b.x, 0, b.y)).y) + 1.05
		metres["C4"] = float(metres.get("C4", 0.0)) + a.distance_to(b)
		var met := _goes(box, Vector3(a.x, y, a.y), Vector3(b.x, y, b.y), turn)
		if met != "":
			_fault("C4", "drive %d: %s" % [n, met])


## A cab 2.6 x 6 m drawing a trailer 2.6 x 13 m, its pin over the cab's back wheels: the cab's nose keeps to the line, the trailer
## follows on its wheels (no slip), and both outlines are looked at every half metre. [[cab, its turn, trailer, its turn], ...]
func _truck(line: Array) -> Array:
	var out: Array = []
	var pts := _places(line, 0.25)
	var pin: Vector2 = pts[0]
	var dir: Vector2 = (pts[8] as Vector2 - pts[0] as Vector2).normalized()
	pin -= dir * 4.0
	var tail := pin - dir * 10.0
	for p: Vector2 in pts:
		pin = p + (pin - p).normalized() * 4.0             # (the cab's wheels are 4 m apart)
		tail = pin + (tail - pin).normalized() * 10.0      # (the trailer's are 10 m behind the pin)
		var c := (p - pin).normalized()
		var t := (pin - tail).normalized()
		out.append([pin + c * 1.9, atan2(c.x, c.y), pin - t * 5.4, atan2(t.x, t.y)])
	return out


## The surfaces of one building that light windows at night: its near ones, its far ones, and those of its rooms, which must not.
func _lights(house: Node, k: String) -> void:
	var seen := {"near": 0, "far": 0, "rooms": 0}
	for mi: MeshInstance3D in house.find_children("*", "MeshInstance3D", true, false):
		var far: Node = house.get_node_or_null("Far")
		for i in (mi.mesh.get_surface_count() if mi.mesh != null else 0):
			var m := mi.get_surface_override_material(i) as ShaderMaterial
			if m == null or m.get_shader_parameter("lit_mask") == null or broke == "dark":
				continue
			var own: Material = mi.mesh.surface_get_material(i)
			seen["rooms" if own != null and own.resource_name == "inside" else ("far" if far != null and far.is_ancestor_of(mi) else "near")] += 1
	lit_near += seen["near"]
	lit_far += seen["far"]
	if seen["near"] == 0 or seen["far"] == 0 or seen["rooms"] > 0:
		_fault("C7", "%s: %d near surfaces, %d far, %d of its rooms" % [k, seen["near"], seen["far"], seen["rooms"]])


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://tools/oxgate_college_ways.json"))
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var standing: Array = []
	var built := 0
	var broken := false
	var rolled: Array = _truck(plan["truck"]) if plan["truck"].size() > 1 else []
	for at: Array in plan["squares"]:
		var k := Vector2i(int(at[0]), int(at[1]))
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 30.0
		me.set_physics_process(false)
		var t := 0.0
		var round_it: Array = []
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				round_it.append(k + Vector2i(dx, dz))
		while t < 120.0 and not round_it.all(func(n): return city.is_loaded(n)):
			await get_tree().create_timer(0.25).timeout
			t += 0.25
		await get_tree().create_timer(0.5).timeout
		var root: Node3D = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "C1 square %s was not built" % k)
			continue
		built += 1
		for h: String in plan["houses"]:
			if root.find_child(h, true, false) != null:
				standing.append(h)
				_lights(root.find_child(h, true, false), h)
		if not broken and broke in ["wall", "shut", "post", "gate"]:
			var line: Array = {"wall": plan["walks"].values()[0], "shut": plan["doors"].values()[0]["line"], "post": plan["drives"][0], "gate": plan["truck"]}[broke]
			@warning_ignore("integer_division")
			var m: Array = line[line.size() / 2]
			_wall(main.ground(Vector3(m[0], 0, m[1])) + Vector3.UP * (1.5 if broke != "shut" else 2.0), Vector3(6, 3, 0.2) if broke != "post" else Vector3(0.3, 2, 0.3))
			broken = true
		await get_tree().physics_frame
		await get_tree().physics_frame
		for nm: String in plan["walks"]:
			_walk("C2", nm, plan["walks"][nm], k)
		for i in plan["cuts"].size():
			_walk("C2", "short cut %d" % (i + 1), plan["cuts"][i], k)
		for d: String in plan["doors"]:
			if Vector2i(plan["doors"][d]["square"][0], plan["doors"][d]["square"][1]) == k:
				if broke == "inside":
					var q: Array = plan["doors"][d]["line"]
					var end := Vector2(q[-1][0], q[-1][1])
					var back := (Vector2(q[-2][0], q[-2][1]) - end).normalized()
					var spot := end + back * 2.0
					_wall(Vector3(spot.x, _floor(spot.x, spot.y, main.ground(Vector3(spot.x, 0, spot.y)).y + 1.0) + 0.4, spot.y), Vector3(0.6, 0.8, 0.6))
					await get_tree().physics_frame
					await get_tree().physics_frame
				_walk("C3", d, plan["doors"][d]["line"], k)
		for i in plan["drives"].size():
			_drive(plan["drives"][i], k, i + 1)
		for i in range(0, rolled.size(), 2):
			var r: Array = rolled[i]
			for part: Array in [[r[0], r[1], Vector3(2.6, 2.6, 6.0)], [r[2], r[3], Vector3(2.6, 3.0, 13.4)]]:
				var c: Vector2 = part[0]
				if Vector2i(roundi(c.x / 100.0), roundi(c.y / 100.0)) != k:
					continue
				var box := BoxShape3D.new()
				box.size = part[2]
				var p: Vector3 = main.ground(Vector3(c.x, 0, c.y)) + Vector3.UP * (0.55 + part[2].y * 0.5)
				metres["C5"] = float(metres.get("C5", 0.0)) + 0.25
				var met := _goes(box, p, p, Basis(Vector3.UP, part[1]))
				if met != "":
					_fault("C5", met)
		var crossing := k == Vector2i(-32, 79)
		if crossing:
			if broke == "crossing":
				_wall(main.ground(Vector3(-3210, 0, 7950.3)) + Vector3.UP, Vector3(0.3, 2, 0.3))
				await get_tree().physics_frame
			for x: float in [-3211.6, -3210.0, -3208.4]:
				_walk("C8", "the crossing at x %.1f" % x, [[x, 7941.0], [x, 7959.5]], k)
		var laid := root.find_child("Laid", true, false)
		var shown: MeshInstance3D = laid.find_child("Laid", true, false) if laid != null else null
		if laid != null and shown == null:
			_fault("C6", "nothing laid on %s" % k)
		elif shown != null:
			for v: Vector3 in shown.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var w := shown.global_transform * v
				var over: float = w.y - main.ground(Vector3(w.x, 0, w.z)).y - (0.2 if broke == "sunk" else 0.0)
				lowest_laid = minf(lowest_laid, over)
				highest_laid = maxf(highest_laid, over)
				if crossing and CROSSING.grow(0.05).has_point(Vector2(w.x, w.z)):
					var inner: bool = w.z > CROSSING.position.y + 1.0 and w.z < CROSSING.end.y - 1.0
					if broke == "bars" and inner:
						continue
					stripes = Vector2(minf(stripes.x, w.z), maxf(stripes.y, w.z))
					bars[roundi(w.z * 4.0)] = w.z
					if over - (0.05 if broke == "under" else 0.0) < ROAD_OVER + 0.003:
						_fault("C8", "a stripe is %.3f m over the land at (%.1f, %.1f), under the road's own surface" % [over, w.x, w.z])
					if w.y < _floor(w.x, w.z, w.y) + 0.003:
						_fault("C8", "a stripe is under the road at (%.1f, %.1f): %.3f m" % [w.x, w.z, w.y - _floor(w.x, w.z, w.y)])
				if over < 0.005 or over > HIGH:
					_fault("C6", "%.2f m over the land at (%.1f, %.1f)" % [over, w.x, w.z])
	_say(built == plan["squares"].size() and standing.size() == plan["houses"].size(), "C1 %d of %d squares and %d of %d buildings stand" % [built, plan["squares"].size(), standing.size(), plan["houses"].size()])
	if stripes.x > CROSSING.position.y + 0.1 or stripes.y < CROSSING.end.y - 0.1:
		_fault("C8", "striped from z %.1f to %.1f only" % [stripes.x, stripes.y])
	var edges: Array = bars.values()
	edges.sort()
	for i in edges.size() - 1:
		if edges[i + 1] - edges[i] > 1.0:                # (0.8 m of paint, 0.85 m between)
			_fault("C8", "no stripe from z %.1f to %.1f" % [edges[i], edges[i + 1]])
	var words := {"C8": "Main's crossing, striped z %.1f to %.1f, the highest step %.2f m" % [stripes.x, stripes.y, curb], "C2": "the walks", "C3": "the %d doors" % plan["doors"].size(), "C4": "the drives", "C5": "the truck's way", "C6": "what is laid, %.3f to %.3f m over the land" % [lowest_laid, highest_laid], "C7": "the windows at night, %d near surfaces and %d far" % [lit_near, lit_far]}
	for kind: String in words:
		if kind == "C5" and rolled.is_empty():
			print("OXGATE_COLLEGE note: C5 the yard does not stand yet")
			continue
		var bad: Array = faults.get(kind, [])
		_say(bad.is_empty() and (kind in ["C6", "C7"] or float(metres.get(kind, 0.0)) > 1.0), "%s %s%s%s" % [kind, words[kind], "" if kind in ["C6", "C7"] else ", %.0f m" % metres.get(kind, 0.0), "" if bad.is_empty() else ": %s" % "; ".join(bad)])
	print("OXGATE_COLLEGE note: the highest step on foot %.2f m" % highest)
	print("OXGATE_COLLEGE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
