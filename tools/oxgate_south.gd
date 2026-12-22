extends "res://tools/oxgate_main.gd"
## Check: Oxgate's south side and the fairgrounds (tools/make_oxgate_south.py), in the real game on the squares the city builds:
##   W1 every building there is walked into through its front, 5 m deep: a person's own capsule, floor under it all the way
##      and no step over STEP (the grandstand, the sheds, garages and food stands are walked up to only, OPEN);
##   W2 from the road to each door a person walks with nothing in the way, over the ground as it lies;
##   W3 out of every drive, and out of every street of the town onto a country road, a car's nose gets to the middle of the
##      road, over no step higher than 0.35 m (parked cars are looked past);
##   W4 people have somewhere to walk in every square a town street passes, and nothing solid stands on it.
##     godot --headless --path . tools/oxgate_south.tscn -- --solo --map=base:region
## --squares=74_98,68_97 for those only. Ends with OXGATE_SOUTH_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across
## the first house, W1), --break=hedge (a wall before the first door, W2), --break=post (a post in the first drive, W3),
## --break=foot (a post on the first pavement, W4).

const OPEN := ["LotBays", "Backstop", "Bleachers", "Shed", "Garage", "Yard", "Bays", "Food", "Table", "Bales", "Grandstand", "StripShed", "PlotShed"]
## From a building's middle to its front wall, where a porch, a shelter or a sign stands before it.
const WALLS := {"School": 8.0}
var cars: Array[RID] = []       # the parked cars, which are looked past: a car in its own drive is no fault
const LEG := 2.0                # m of a walk at a time, so that it follows the ground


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
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if nm.begins_with("oxgate_south_") and (only.is_empty() or nm.trim_prefix("oxgate_south_") in only):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() > 0, "W0 %d of the south side's squares are on the map" % squares.size())
	var spoilt := broke
	var tally := [0, 0, 0, 0]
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
		var loops: Array = city._foot_loops(k, city.cells[k], 41.0)
		if spoilt == "foot" and not loops.is_empty():
			_block(Transform3D(Basis.IDENTITY, _on_land((loops[0][0] as Vector3).lerp(loops[0][1], 0.4)) + Vector3.UP), Vector3(0.5, 2, 0.5))
			spoilt = ""
		await get_tree().physics_frame
		await get_tree().physics_frame
		cars.clear()
		for v: Node in main.get_node("Entities").find_children("*", "VehicleBody3D", true, false):
			cars.append((v as VehicleBody3D).get_rid())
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
			var met := _walks(body, 0.3, out, door)
			tally[1] += 1
			if met != "":
				barred.append("%s (%s)" % [w[0], met])
		_say(shut.is_empty(), "W1 %s: %d of %d buildings walked into, the narrowest way in %.1f m%s" % [nm, fronts.size() + missing.size() - shut.size(), fronts.size() + missing.size(), narrowest if narrowest < INF else 0.0, "" if shut.is_empty() else "; shut: " + ", ".join(shut)])
		_say(barred.is_empty(), "W2 %s: a walk from the road to each of %d doors%s" % [nm, walks.size(), "" if barred.is_empty() else "; barred: " + ", ".join(barred)])
		var stuck: Array = []
		var nose := BoxShape3D.new()
		nose.size = Vector3(1.9, 1.2, 1.9)
		for w: Array in ways:
			var met := _walks(nose, 0.35, at.call(w[1], w[2]), at.call(w[3], w[4]))
			tally[2] += 1
			if met != "":
				stuck.append("%s (%s)" % [w[0], met])
		_say(stuck.is_empty(), "W3 %s: a car gets out of its %d drives%s" % [nm, ways.size(), "" if stuck.is_empty() else "; stuck: " + ", ".join(stuck)])
		var on: Array = []
		for loop: Array in loops:
			for i in loop.size():
				var a: Vector3 = _on_land(loop[i])                     # (the loop's own heights may lie under the street)
				var b: Vector3 = _on_land(loop[(i + 1) % loop.size()])
				var met := _walks(body, 0.3, a, b) if a.distance_to(b) > 1.0 else ""
				tally[3] += 1
				if met != "":
					on.append("(%.0f, %.0f) to (%.0f, %.0f): %s" % [a.x, a.z, b.x, b.z, met])
		_say(on.is_empty() and (paved == not loops.is_empty()), "W4 %s: people walk %d of its pavements%s%s" % [nm, loops.size(), "" if paved == not loops.is_empty() else " though it %s" % ("has some" if paved else "has none"), "" if on.is_empty() else "; in the way from " + ", ".join(on)])
	print("OXGATE_SOUTH_WALK: %s (%d squares, %d buildings, %d walks, %d drives, %d stretches of pavement, %d failed)" % ["PASS" if failed == 0 else "FAIL", squares.size(), tally[0], tally[1], tally[2], tally[3], failed])
	main.quit_quietly(0 if failed == 0 else 1)


## A point put on the land. (main.ground() adds the land's height to the point's own, so its own is taken off first.)
func _on_land(p: Vector3) -> Vector3:
	return main.ground(Vector3(p.x, 0, p.z))


## The ground at a place, cars looked past.
func _land(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 1.5, FIXED, cars)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## A shape taken from a to b along the ground, `up` m over it: "" if it gets there, or what is in the way and where.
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
		if absf(y - last.y) > 0.9:
			return "%.2f m up or down in %.1f m at (%.1f, %.1f)" % [y - last.y, LEG, p.x, p.z]
		p.y = y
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


## A building's own bounds, in its own metres.
func _bounds(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = (n.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out
