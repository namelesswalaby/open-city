extends "res://tools/oxgate_main.gd"
## Check: Oxgate's south side and the fairgrounds (tools/make_oxgate_south.py), in the real game on the squares the city builds:
##   W0 the map has all SQUARES of them, and each scene file stands on it;
##   W1 every building there is walked into through its front, 5 m deep: a person's own capsule, floor under it all the way
##      and no step over STEP (the grandstand, the sheds, garages and food stands are walked up to only, OPEN);
##   W2 from the road to each door a person walks with nothing in the way, over the ground as it lies, no step over STEP;
##   W3 out of every drive, and out of every street of the town onto a country road, a car's nose gets to the middle of the
##      road, over no step higher than CAR_STEP; and again with the parked cars there but the household's
##      own, in line in its drive one behind the other (_in_line), so that no other stands in a drive's way;
##   W4 people have somewhere to walk in every square a town street passes, and nothing solid stands on it;
##   W5 a car's nose drives every street of STREETS from end to end, on each side of its middle line where a square
##      of ours lies, and each of our lanes that bend (LANES) down its middle;
##   W6 what a shed and a garage are like at the front, one of each model: a line to read, not judged (a scene marks them walk_in so
##      that the ground is held at their floor, core/square.gd, not as a promise that somebody can go in).
## No walk or drive may climb or fall more than STEEP over LEG metres.
##     godot --headless --path . tools/oxgate_south.tscn -- --solo --map=base:region
## --squares=74_98,68_97 for those only. Ends with OXGATE_SOUTH_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across
## the first house, W1), --break=hedge (a wall before the first door, W2), --break=post (a post in the first drive, W3),
## --break=kerb (a block 0.3 m high across the first drive, W3), --break=parked (a car's box in the first drive, W3),
## --break=foot (a post on the first pavement, W4), --break=street (a wall across Saddler Street, W5), --break=lost (a square less, W0),
## --break=park (a wall across Viaduct Park's path to the sand, PARK).

const SQUARES := 148             # as many as the map has (tools/make_oxgate_south.py, ON_THE_MAP): a new piece puts its own to it
## The town's streets as long as they are now: corner to corner, corner (i, j) at ((i - .5) * 100, (j - .5) * 100).
const STREETS := {"Seventh Street": [-67, 88, -67, 93], "Ninth Street": [-69, 91, -69, 96], "Tenth Street": [-66, 91, -66, 96], "Viaduct Street": [-72, 88, -64, 88],
		"Forge Street": [-67, 89, -65, 89], "Saddler Street": [-75, 91, -65, 91], "Turner Street": [-75, 93, -67, 93], "Wheeler Street": [-69, 94, -64, 94],
		"Sixth Street": [-72, 88, -72, 93], "College Avenue": [-71, 88, -71, 89], "Brine Street": [-73, 89, -73, 94], "Hatter Street": [-74, 89, -70, 89],
		"Chandler Street": [-73, 92, -69, 92]}
## The step a car takes, metres. Its wheels roll up anything lower than its sill; a higher one meets the box of its body, whose underside is
## 0.25 m over the ground (core/vehicle.gd, body_at). A person's is STEP, as at a door: well under the 0.5 m their legs lift (movement/on_foot.json).
const CAR_STEP := 0.25
const LANES := ["oxgate_kiln_end", "oxgate_bottom_street", "oxgate_heron_lane", "oxgate_withy_lane"]     # (those the map has)
const STEEP := 0.9              # m up or down in LEG
const OPEN := ["LotBays", "Backstop", "Bleachers", "Shed", "Garage", "Yard", "Bays", "Food", "Table", "Bales", "Grandstand", "StripShed", "PlotShed"]
## From a building's middle to its front wall, where a porch, a shelter or a sign stands before it.
const WALLS := {"School": 8.0}
var cars: Array[RID] = []       # the parked cars, which are looked past, but for W3's second time out of each drive
var parked := RID()             # --break=parked: a made one
var most := [0.0, 0.0]          # the biggest step a person's walk and a car's drive went over
const LEG := 2.0                # m of a walk at a time, so that it follows the ground
## Viaduct Park's path: [square, piece, from, to] down the middle of each, through its joins, bends and seams.
## Sweep from Hatter pavement through TurnHere, so PathIn contains the end of the first leg.
const PARK_PATH := [["71_89", "PathIn", Vector2(-7051.2, 8859.0), Vector2(-7051.2, 8873.2)],
		["70_89", "Path", Vector2(-7051.2, 8873.2), Vector2(-6950.0, 8873.2)],
		["69_89", "Path_70_89", Vector2(-6950.0, 8873.2), Vector2(-6944.2, 8873.2)],
		["69_89", "PathDown", Vector2(-6944.2, 8873.2), Vector2(-6944.2, 8950.0)],
		["69_90", "PathDown_69_89", Vector2(-6944.2, 8950.0), Vector2(-6944.2, 9040.0)],
		["69_89", "PathSwings", Vector2(-6944.2, 8909.0), Vector2(-6931.0, 8909.0)]]


func _say(ok: bool, what: String) -> void:
	print("OXGATE_SOUTH_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--squares="):
			only = Array(a.get_slice("=", 1).split(","))
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var whole: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	for c: Dictionary in whole["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if nm.begins_with("oxgate_south_") and (only.is_empty() or nm.trim_prefix("oxgate_south_") in only):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	if broke == "lost":
		squares.erase(squares.keys()[0])
	var files := Array(DirAccess.get_files_at("res://mods/base/blocks")).filter(func(f): return str(f).begins_with("oxgate_south_") and str(f).ends_with(".tscn"))
	_say(squares.size() == (SQUARES if only.is_empty() else only.size()) and files.size() == SQUARES, "W0 %d of the south side's %d squares are on the map, %d scenes in the folder" % [squares.size(), SQUARES if only.is_empty() else only.size(), files.size()])
	var units := {}                 # each 100 m of a street still to be driven: [vertical?, i, j] -> its street
	for n: String in STREETS:
		var c: Array = STREETS[n]
		for d in maxi(c[2] - c[0], c[3] - c[1]):
			units[[1, c[0], c[1] + d] if c[0] == c[2] else [0, c[0] + d, c[1]]] = n
	var bends := []                 # [name, from, to] along the lanes
	for w: Dictionary in whole["ways"]:
		if w["name"] in LANES:
			for i in w["run"].size() - 1:
				bends.append([w["name"], Vector3(w["run"][i][0], 0, w["run"][i][1]), Vector3(w["run"][i + 1][0], 0, w["run"][i + 1][1])])
	var driven := {}
	var kinds := {}
	var spoilt := broke
	var tally := [0, 0, 0, 0, 0]
	var queued := 0
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.0).timeout
		me.global_position += Vector3.UP * 60.0                  # out of the way of the sweeps
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var walks: Array = scene.get_meta("walks", [])
		var ways: Array = scene.get_meta("ways_out", [])
		var paved: bool = scene.more.has("paths")
		var names: Array = scene.get_node("Buildings").get_children().map(func(n): return str(n.name))
		scene.free()
		var here := Vector3(k.x * 100.0, 0, k.y * 100.0)
		var at := func(x: float, z: float) -> Vector3: return main.ground(here + Vector3(x, 0, z))
		var built := {}
		for n: Node in (root as Node).find_children("*", "Node3D", true, false):
			if str(n.name) in names and not built.has(str(n.name)):
				built[str(n.name)] = n
		var missing := names.filter(func(n): return not built.has(n) and not OPEN.any(func(o): return str(n).begins_with(o)))
		var fronts: Array = names.filter(func(n): return built.has(n) and not OPEN.any(func(o): return str(n).begins_with(o)))
		if spoilt == "shut" and not fronts.is_empty():
			var n: Node3D = built[fronts[0]]
			_block(n.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, _bounds(n).end.z + 0.2)), Vector3(16, 3, 0.2))
			spoilt = ""
		if spoilt == "hedge" and not walks.is_empty():
			var w: Array = walks[0]
			_block(Transform3D(Basis.IDENTITY, at.call((w[1] + w[3]) * 0.5, (w[2] + w[4]) * 0.5) + Vector3.UP * 0.7), Vector3(1.4, 1.4, 1.4))
			spoilt = ""
		if spoilt == "post" and not ways.is_empty():
			var w: Array = ways[0]
			_block(Transform3D(Basis.IDENTITY, at.call((w[1] + w[3]) * 0.5, (w[2] + w[4]) * 0.5) + Vector3.UP), Vector3(0.6, 2, 0.6))
			spoilt = ""
		if spoilt in ["kerb", "parked"] and not ways.is_empty():
			var w: Array = ways[0]
			var a: Vector3 = at.call(w[1], w[2])
			var b: Vector3 = at.call(w[3], w[4])
			var face := Basis.looking_at(Vector3(b.x - a.x, 0, b.z - a.z).normalized())
			if spoilt == "kerb":
				_block(Transform3D(face, a.lerp(b, 0.5) + Vector3.UP * 0.15), Vector3(4, 0.3, 0.4))
			else:
				parked = _block(Transform3D(face, a.lerp(b, 0.5) + Vector3.UP * 0.8), Vector3(1.8, 1.2, 4.2))
			spoilt = ""
		if spoilt == "street" and k in [Vector2i(-68, 90), Vector2i(-68, 91)]:
			_block(Transform3D(Basis.IDENTITY, main.ground(Vector3(-6800, 0, 9050)) + Vector3.UP), Vector3(0.6, 2, 16))
			spoilt = ""
		if spoilt == "park" and nm == "oxgate_south_69_89":
			_block(Transform3D(Basis.IDENTITY, main.ground(Vector3(-6937.5, 0, 8909)) + Vector3.UP), Vector3(0.6, 2, 6))
			spoilt = ""
		var loops: Array = city._foot_loops(k, city.cells[k], 41.0)
		if spoilt == "foot" and not loops.is_empty():
			_block(Transform3D(Basis.IDENTITY, _on_land((loops[0][0] as Vector3).lerp(loops[0][1], 0.4)) + Vector3.UP), Vector3(0.5, 2, 0.5))
			spoilt = ""
		await get_tree().physics_frame
		await get_tree().physics_frame
		cars.clear()
		var stands := {}
		for v: Node in main.get_node("Entities").find_children("*", "VehicleBody3D", true, false):
			cars.append((v as VehicleBody3D).get_rid())
			stands[(v as VehicleBody3D).get_rid()] = (v as VehicleBody3D).global_transform
		if parked.is_valid():
			cars.append(parked)
		var body := CapsuleShape3D.new()
		body.radius = 0.3
		body.height = 1.7
		var shut: Array = missing.map(func(n): return "%s is not there" % n)
		var barred: Array = []
		var narrowest := INF
		var way_to := {}
		for id: String in fronts:
			var n: Node3D = built[id]
			var bounds: AABB = _bounds(n)
			var half: float = maxf(absf(bounds.position.x), bounds.end.x)
			var front: float = WALLS.get(id, bounds.end.z)
			var w := _way_in(n, half, front, 5.0)
			var u := _underfoot(n, w[0], front + 1.2, front - 5.0, front)
			tally[0] += 1
			if w[1] < 0.7 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s, %s (%.1f m wide at %.1f, a step of %.2f m, %.2f m with no floor)" % [id, str(n.scene_file_path).get_file(), w[1], w[0], u[0], u[1]])
				continue
			narrowest = minf(narrowest, w[1])
			way_to[id] = n.global_transform * Vector3(w[0], 0, front + 1.0)
		for w: Array in walks:
			var out: Vector3 = at.call(w[3], w[4])
			var door: Vector3 = way_to.get(str(w[0]), at.call(w[1], w[2]))
			var met := _walks(body, STEP, out, door)
			tally[1] += 1
			if met != "":
				barred.append("%s (%s)" % [w[0], met])
		_say(shut.is_empty(), "W1 %s: %d of %d buildings walked into, the narrowest way in %.1f m%s" % [nm, fronts.size() + missing.size() - shut.size(), fronts.size() + missing.size(), narrowest if narrowest < INF else 0.0, "" if shut.is_empty() else "; shut: " + ", ".join(shut)])
		_say(barred.is_empty(), "W2 %s: a walk from the road to each of %d doors%s" % [nm, walks.size(), "" if barred.is_empty() else "; barred: " + ", ".join(barred)])
		var stuck: Array = []
		var nose := BoxShape3D.new()
		nose.size = Vector3(1.9, 1.2, 1.9)
		for w: Array in ways:
			var met := _walks(nose, CAR_STEP, at.call(w[1], w[2]), at.call(w[3], w[4]))
			tally[2] += 1
			if met != "":
				stuck.append("%s (%s)" % [w[0], met])
				continue
			var all := cars
			var from: Vector3 = at.call(w[1], w[2])
			var to: Vector3 = at.call(w[3], w[4])
			cars = all.filter(func(c): return stands.has(c) and _in_line(stands[c], from, to))
			queued += maxi(0, cars.size() - 1)
			met = _walks(nose, CAR_STEP, at.call(w[1], w[2]), at.call(w[3], w[4]))
			cars = all
			if met != "":
				stuck.append("%s, a parked car in the way (%s)" % [w[0], met])
		_say(stuck.is_empty(), "W3 %s: a car gets out of its %d drives%s" % [nm, ways.size(), "" if stuck.is_empty() else "; stuck: " + ", ".join(stuck)])
		var blocked: Array = []
		for u: Array in units:
			var side := 0
			if u[0] == 1 and u[2] == k.y and u[1] in [k.x, k.x + 1]:
				side = 1 if u[1] == k.x else -1
			if u[0] == 0 and u[1] == k.x and u[2] in [k.y, k.y + 1]:
				side = 1 if u[2] == k.y else -1
			if side == 0:
				continue
			var x0: float = (u[1] - 0.5) * 100.0
			var z0: float = (u[2] - 0.5) * 100.0
			var a: Vector3 = Vector3(x0 + 3.0 * side, 0, z0 + 1.0) if u[0] == 1 else Vector3(x0 + 1.0, 0, z0 + 3.0 * side)
			var b: Vector3 = a + (Vector3(0, 0, 98.0) if u[0] == 1 else Vector3(98.0, 0, 0))
			var met := _walks(nose, CAR_STEP, _on_land(a), _on_land(b))
			driven[u] = true
			tally[4] += 98
			if met != "":
				blocked.append("%s (%s)" % [units[u], met])
		for b: Array in bends:
			var mid: Vector3 = (b[1] as Vector3).lerp(b[2], 0.5)
			if Vector2i(roundi(mid.x / 100.0), roundi(mid.z / 100.0)) != k:
				continue
			var met := _walks(nose, CAR_STEP, _on_land(b[1]), _on_land(b[2]))
			driven[b] = true
			tally[4] += roundi((b[1] as Vector3).distance_to(b[2]))
			if met != "":
				blocked.append("%s (%s)" % [b[0], met])
		_say(blocked.is_empty(), "W5 %s: a car drives its streets%s" % [nm, "" if blocked.is_empty() else "; stopped: " + ", ".join(blocked)])
		for id: String in built:
			var n: Node3D = built[id]
			var g := str(n.scene_file_path).get_file().get_basename()
			if (id.begins_with("Shed") or id.begins_with("Garage")) and not kinds.has(g):
				var bounds: AABB = _bounds(n)
				var w := _way_in(n, maxf(absf(bounds.position.x), bounds.end.x), bounds.end.z, 1.5)
				kinds[g] = "a way in %.1f m wide (%s, %s)" % [w[1], nm, id] if w[1] >= 0.7 else "shut at the front (%s, %s)" % [nm, id]
		var on: Array = []
		for loop: Array in loops:
			for i in loop.size():
				var a: Vector3 = _on_land(loop[i])                     # (the loop's own heights may lie under the street)
				var b: Vector3 = _on_land(loop[(i + 1) % loop.size()])
				var met := _walks(body, STEP, a, b) if a.distance_to(b) > 1.0 else ""
				tally[3] += 1
				if met != "":
					on.append("(%.0f, %.0f) to (%.0f, %.0f): %s" % [a.x, a.z, b.x, b.z, met])
		_say(on.is_empty() and (paved == not loops.is_empty()), "W4 %s: people walk %d of its pavements%s%s" % [nm, loops.size(), "" if paved == not loops.is_empty() else " though it %s" % ("has some" if paved else "has none"), "" if on.is_empty() else "; in the way from " + ", ".join(on)])
	if only.is_empty() or "69_89" in only:
		var walked: int = await _park(city, me, whole["cells"])
		tally[1] += walked
	if only.is_empty():
		var left: Array = units.keys().filter(func(u): return not driven.has(u)).map(func(u): return "%s at %d, %d" % [units[u], u[1], u[2]])
		_say(left.is_empty(), "W5 every 100 m of the %d streets was driven (%d)%s" % [STREETS.size(), units.size(), "" if left.is_empty() else "; not: " + ", ".join(left)])
		for n: String in LANES:
			var of: Array = bends.filter(func(b): return b[0] == n)
			if not of.is_empty():
				print("OXGATE_SOUTH_WALK %s: %d of its %d bits lie in squares of ours and were driven" % [n, of.filter(func(b): return driven.has(b)).size(), of.size()])
	for g: String in kinds:
		print("OXGATE_SOUTH_WALK W6 %s: %s" % [g, kinds[g]])
	print("OXGATE_SOUTH_WALK %d second cars of a household stand in their own drive behind the first: whoever wants out shifts one" % queued)
	print("OXGATE_SOUTH_WALK biggest step met: a person's %.2f m of %.2f, a car's %.2f m of %.2f" % [most[0], STEP, most[1], CAR_STEP])
	print("OXGATE_SOUTH_WALK: %s (%d squares, %d buildings, %d walks, %d drives, %d stretches of pavement, %d m of street, %d failed)" % ["PASS" if failed == 0 else "FAIL", squares.size(), tally[0], tally[1], tally[2], tally[3], tally[4], failed])
	main.quit_quietly(0 if failed == 0 else 1)


## Viaduct Park on foot, from Hatter Street to Saddler Street's pavement and the sand: how many of PARK_PATH were walked.
func _park(city: Node, me: Node3D, cells: Array) -> int:
	var keys: Array = PARK_PATH.map(func(p): return Vector2i(-int(str(p[0]).get_slice("_", 0)), int(str(p[0]).get_slice("_", 1))))
	me.global_position = main.ground(Vector3(-7000, 0, 8900)) + Vector3.UP * 0.5     # (70_89: all four squares are next to it)
	var t := 0.0
	while t < 90.0 and not keys.all(func(k): return city.is_loaded(k)):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(1.0).timeout
	me.global_position += Vector3.UP * 60.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	cars.clear()
	for v: Node in main.get_node("Entities").find_children("*", "VehicleBody3D", true, false):
		cars.append((v as VehicleBody3D).get_rid())
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var bad: Array = []
	var walked := 0
	for i in PARK_PATH.size():
		var p: Array = PARK_PATH[i]
		var k: Vector2i = keys[i]
		var nm := "oxgate_south_" + str(p[0])
		var a: Vector2 = p[2]
		var b: Vector2 = p[3]
		var named: bool = cells.any(func(c): return str(c.get("block", "")) == "base:" + nm and Vector2i(int(c["at"][0]), int(c["at"][1])) == k)
		var file := "res://mods/base/blocks/%s.tscn" % nm
		var painted := false
		if ResourceLoader.exists(file):
			var scene: Node = (load(file) as PackedScene).instantiate()
			var piece: Node3D = scene.get_node_or_null("Paint/" + str(p[1])) as Node3D
			if piece != null:
				var size: Vector2 = piece.get("size")
				painted = Rect2(Vector2(k) * 100.0 + Vector2(piece.position.x, piece.position.z) - size * 0.5, size).has_point(b if p[1] == "PathIn" else (a + b) * 0.5)
			scene.free()
		if not named or not painted or not city.is_loaded(k):
			bad.append("%s (%s: missing, misnamed or not loaded)" % [p[1], nm])
			continue
		var met := _walks(body, STEP, _on_land(Vector3(a.x, 0, a.y)), _on_land(Vector3(b.x, 0, b.y)))
		walked += 1
		if met != "":
			bad.append("%s (%s)" % [p[1], met])
	_say(walked == 6 and bad.is_empty(), "PARK Viaduct Park: %d of %d path pieces walked%s" % [walked, PARK_PATH.size(), "" if bad.is_empty() else "; in the way: " + ", ".join(bad)])
	return walked


## A point put on the land. (main.ground() adds the land's height to the point's own, so its own is taken off first.)
func _on_land(p: Vector3) -> Vector3:
	return main.ground(Vector3(p.x, 0, p.z))


## The ground at a place, cars looked past.
func _land(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 1.5, FIXED, cars)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## A shape taken from a to b along the ground, `up` m over it, over no step higher than `up`: "" if it gets there, or what is in the way and where.
func _walks(shape: Shape3D, up: float, a: Vector3, b: Vector3) -> String:
	var tall: float = shape.height if shape is CapsuleShape3D else shape.size.y
	var legs := maxi(1, ceili(Vector2(b.x - a.x, b.z - a.z).length() / LEG))
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.exclude = cars
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var last := a
	last.y = _land(a)
	if last.y == -INF:
		return "no ground at (%.1f, %.1f)" % [a.x, a.z]
	if last.y - a.y > 0.5:                     # (a is on the land as it is given: else the walk would begin on top of what is in the way)
		return "something %.1f m high stands at (%.1f, %.1f), where it starts" % [last.y - a.y, a.x, a.z]
	for i in legs:
		var p := a.lerp(b, float(i + 1) / legs)
		p.y = last.y
		var y := _land(p)
		if y == -INF:
			return "no ground at (%.1f, %.1f)" % [p.x, p.z]
		if absf(y - last.y) > STEEP:
			return "%.2f m up or down in %.1f m at (%.1f, %.1f)" % [y - last.y, LEG, p.x, p.z]
		p.y = y
		var foot := last.y                          # every 10 cm of it: a step is what the ground does between two of them
		var bits := maxi(1, ceili(Vector2(p.x - last.x, p.z - last.z).length() / 0.1))
		for n in bits:
			var g := _land(last.lerp(p, float(n + 1) / bits))
			var up_here := absf(g - foot) if g > -INF else INF
			if up_here > up:
				return "a step of %.2f m at (%.1f, %.1f)" % [g - foot, lerpf(last.x, p.x, float(n + 1) / bits), lerpf(last.z, p.z, float(n + 1) / bits)]
			most[1 if shape is BoxShape3D else 0] = maxf(most[1 if shape is BoxShape3D else 0], up_here)
			foot = g
		var lift := Vector3.UP * (up + tall * 0.5 + 0.02)
		q.motion = p - last
		q.transform = Transform3D(Basis.IDENTITY, last + lift)
		if space.cast_motion(q)[0] < 1.0 or not space.intersect_shape(q, 1).is_empty():
			q.transform.origin = last.lerp(p, minf(1.0, space.cast_motion(q)[1] + 0.02)) + lift
			q.motion = Vector3.ZERO
			var hits := space.intersect_shape(q, 1)
			return "%s at (%.1f, %.1f)" % [str((hits[0]["collider"] as Node).get_path()).trim_prefix("/root/Main/World/") if not hits.is_empty() else "something", q.transform.origin.x, q.transform.origin.z]
		last = p
	return ""


## Does a parked car stand in a drive as its household's own do: on its middle line, pointing along it, in its first 8 m?
func _in_line(car: Transform3D, a: Vector3, b: Vector3) -> bool:
	var way := Vector2(b.x - a.x, b.z - a.z).normalized()
	var to := Vector2(car.origin.x - a.x, car.origin.z - a.z)
	return absf(to.cross(way)) < 0.4 and to.dot(way) > -3.0 and to.dot(way) < 8.0 and absf(Vector2(car.basis.z.x, car.basis.z.z).normalized().dot(way)) > 0.97


## A building's own bounds, in its own metres.
func _bounds(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = (n.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out
