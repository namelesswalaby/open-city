extends Node
## Check: the worked-out pit by the dirt track on the real map (the PC's item 60; DEVLOG, Windows 84,
## Part 2; the map's OLD_PIT in tools/make_region.py, its record checked on paper by
## tools/check_earth.py). In the game, with the squares built:
##     -- --host --oldpit --map=base:region --port=24611       (needs no window; under a minute)
## Verdicts:
##   P1 block   the map lists base:old_pit_track on [60, 46], the city has it, and the pit's nine
##              squares are built
##   P2 floor   every 10 m on the floor (inside the line by face + 2 m or more, 15 m or more off the
##              pit's ways and the ramp: a way shapes the ground for some 14 m each side, its bank),
##              the land is the level's height to 0.1 m
##   P3 rim     every 10 m along the line, 3 m outside it (15 m or more off the pit's ways and
##              ramp, which cut the rim on purpose), the land stands 2 m or more above the floor (a
##              pit, not a dip), least and greatest printed
##   P4 oval    the ground at each of the oval's places is the floor's height to 0.35 m
##   P5 way in  every 2 m along the way in the ground steps less than 0.5 m, no 10 m of it is
##              steeper than 1 in 7, and it goes from the road's height to the floor's
##   P6 solid   rays down every 10 m over the pit (15 m or more off its ways, where the ground is
##              plain, and off the face: a face drops up to 10 m in 3 m, and the ground is drawn in
##              2 m steps) and every 6 m along the way in's middle meet the ground at height() to 0.15 m
##   P7 things  the block's hut and its twelve things are in the square
## Made fault: --oldpit-break shifts what is measured 40 m south (the floor's places onto the rim
## and the land outside): P2, P4 must FAIL. Ends with OLDPIT: PASS or OLDPIT: FAIL.

const CELL := Vector2i(60, 46)
const BLOCK := "base:old_pit_track"
const NAME := "old_pit"

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	var shift := Vector2(0, 40.0) if "--oldpit-break" in OS.get_cmdline_user_args() else Vector2.ZERO
	while not main.in_game:
		await get_tree().physics_frame
	var city = main.city
	var map: Dictionary = city.map
	var e: Dictionary = {}
	for one in map.get("earthworks", []):
		if str(one.get("name", "")) == NAME:
			e = one
	var listed := false
	for c in map.get("cells", []):
		if Vector2i(int(c["at"][0]), int(c["at"][1])) == CELL and str(c["block"]) == BLOCK:
			listed = true
	if e.is_empty():
		_say(false, "the map has no earthwork %s" % NAME)
		_end()
		return
	var lv: Dictionary = e["levels"][0]
	var line := PackedVector2Array()
	for p in lv["line"]:
		line.append(Vector2(float(p[0]), float(p[1])))
	var floor_y := float(lv["y"])
	var face := float(e.get("face", 3.0))
	var ways: Dictionary = {}
	for w in map.get("ways", []):
		if (e.get("ways", []) as Array).has(w["name"]):
			ways[str(w["name"])] = w
	var ramp: Array = e.get("ramps", [])[0]["run"] if not (e.get("ramps", []) as Array).is_empty() else []

	# P1: build the pit's squares, and the way in's.
	var squares: Array = []
	for j in range(45, 48):
		for i in range(59, 62):
			squares.append(Vector2i(i, j))
	squares.append(Vector2i(60, 47))
	city.extra_anchors = [city.origin(CELL), city.origin(Vector2i(61, 47))]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	var all_built := func() -> bool:
		for k in squares:
			if not city.is_loaded(k):
				return false
		return city.is_live(CELL)
	while Time.get_ticks_msec() - began < 90000 and not all_built.call():
		await get_tree().process_frame
	for i in 10:
		await get_tree().physics_frame
	_say(listed and city.cells.has(CELL) and str(city.cells[CELL]["block_id"]) == BLOCK and all_built.call(),
		"the map lists %s on %s, the city has it, the pit's squares built (%.1f s)" % [BLOCK, CELL, (Time.get_ticks_msec() - began) / 1000.0])

	# P2: the floor.
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in line:
		lo = lo.min(p)
		hi = hi.max(p)
	var worst := 0.0
	var worst_at := Vector2.ZERO
	var count := 0
	var x := lo.x
	while x <= hi.x:
		var z := lo.y
		while z <= hi.y:
			var q := Vector2(x, z)
			if _inside_by(line, q) >= face + 2.0 and _off_ways(ways, ramp, q) >= 15.0:
				var s := q + shift
				var d := absf(city.height(s.x, s.y) - floor_y)
				if d > worst:
					worst = d
					worst_at = s
				count += 1
			z += 10.0
		x += 10.0
	_say(count > 200 and worst <= 0.1, "the floor: %d places, the land at most %.3f m off the level's %.1f (at %.0f, %.0f)" % [count, worst, floor_y, worst_at.x, worst_at.y])

	if "--oldpit-why" in OS.get_cmdline_user_args():
		for zz in range(4620, 4660, 5):
			var row: Array = []
			for xx in range(6020, 6075, 5):
				row.append("%.2f" % city.height(xx, zz))
			print("OLDPIT ground at z %d, x 6020 to 6070 every 5 m: %s" % [zz, " ".join(row)])
	# P3: the rim.
	var rims: Array = []
	for n in line.size():
		var a := line[n]
		var b := line[(n + 1) % line.size()]
		var out := (b - a).orthogonal().normalized()        # (the line runs clockwise on the map, x east and z south: this points out)
		var steps := maxi(1, ceili(a.distance_to(b) / 10.0))
		for k in steps:
			var p := a.lerp(b, float(k) / steps) + out * 3.0
			if _inside_by(line, p) > 0.0:
				p = a.lerp(b, float(k) / steps) - out * 3.0
			if _off_ways(ways, ramp, p) >= 15.0:        # (where the way in comes down, the rim is cut on purpose)
				rims.append(city.height(p.x, p.y) - floor_y)
	var rim_lo: float = rims.min() if not rims.is_empty() else -99.0
	_say(rims.size() > 60 and rim_lo >= 2.0, "the rim: %d places 3 m outside the line, %.1f to %.1f m above the floor" % [rims.size(), rim_lo, rims.max() if not rims.is_empty() else -99.0])

	# P4: the oval.
	var off := 0.0
	var track: Dictionary = ways.get("old_pit_track", {})
	for p in track.get("run", []):
		var s := Vector2(float(p[0]), float(p[1])) + shift
		off = maxf(off, absf(city.height(s.x, s.y) - floor_y))
	_say(not track.is_empty() and off <= 0.35, "the oval: %d places, the ground at most %.2f m off the floor" % [(track.get("run", []) as Array).size(), off])

	# P5: the way in.
	var lane: Dictionary = ways.get("old_pit_lane", {})
	var hs: Array = []
	var pts: Array = []
	var run: Array = lane.get("run", [])
	for n in run.size() - 1:
		var a := Vector2(float(run[n][0]), float(run[n][1]))
		var b := Vector2(float(run[n + 1][0]), float(run[n + 1][1]))
		var steps := maxi(1, ceili(a.distance_to(b) / 2.0))
		for k in steps:
			pts.append(a.lerp(b, float(k) / steps))
	if not run.is_empty():
		pts.append(Vector2(float(run[-1][0]), float(run[-1][1])))
	for p in pts:
		hs.append(city.height(p.x, p.y))
	if "--oldpit-why" in OS.get_cmdline_user_args():
		print("OLDPIT way in, every 2 m: ", " ".join(hs.map(func(h): return "%.2f" % h)))
	var step := 0.0
	var grade := 0.0
	for n in range(1, hs.size()):
		step = maxf(step, absf(hs[n] - hs[n - 1]))
	for n in range(5, hs.size()):
		grade = maxf(grade, absf(hs[n] - hs[n - 5]) / maxf(0.1, (pts[n] as Vector2).distance_to(pts[n - 5])))
	var ok5: bool = hs.size() > 10 and step < 0.5 and grade <= 1.0 / 7.0 and absf(hs[-1] - floor_y) <= 0.35 and hs[0] > floor_y + 6.0
	_say(ok5, "the way in: %d places, from %.2f at the road to %.2f at the oval, the biggest step %.2f m, the steepest 10 m 1 in %.1f" % [
		hs.size(), hs[0] if hs.size() > 0 else 0.0, hs[-1] if hs.size() > 0 else 0.0, step, 1.0 / grade if grade > 0.0 else 0.0])

	# P6: the ground's solid.
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var tally := [0, 0, 0.0, Vector2.ZERO]        # rays, missed, the worst (a lambda copies plain numbers, so they live in an array)
	var probe := func(p: Vector2) -> void:
		var h: float = city.height(p.x, p.y)
		var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, h + 20.0, p.y), Vector3(p.x, h - 5.0, p.y))
		var hit := space.intersect_ray(q)
		tally[0] += 1
		if hit.is_empty():
			tally[1] += 1
		elif not (hit["collider"] is RigidBody3D) and _off_things(p):
			if absf(hit["position"].y - h) > tally[2]:
				tally[2] = absf(hit["position"].y - h)
				tally[3] = p
	x = lo.x
	while x <= hi.x:
		var z := lo.y
		while z <= hi.y:
			var band := _inside_by(line, Vector2(x, z))
			if _off_ways(ways, ramp, Vector2(x, z)) >= 15.0 and (band >= face + 1.0 or band <= -1.0):
				probe.call(Vector2(x, z))
			z += 10.0
		x += 10.0
	for n in range(0, pts.size(), 3):
		probe.call(pts[n])
	_say(tally[0] > 200 and tally[1] == 0 and tally[2] <= 0.15, "the ground's solid: %d rays, %d missed, the worst %.3f m from height() (at %.0f, %.0f)" % [tally[0], tally[1], tally[2], tally[3].x, tally[3].y])

	# P7: the things.
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var hut: Node = root.find_child("Hut", true, false) if root != null else null
	var things: Array = city.cells[CELL]["block"].get("entities", []) if city.cells.has(CELL) else []
	_say(hut != null and things.size() >= 12,
		"the block's hut %s, its things (the block's entities, which the host puts there) %d" % ["is there" if hut != null else "is missing", things.size()])
	_end()


# How far inside the closed line p is (negative outside).
func _inside_by(line: PackedVector2Array, p: Vector2) -> float:
	var d := INF
	for n in line.size():
		var q := Geometry2D.get_closest_point_to_segment(p, line[n], line[(n + 1) % line.size()])
		d = minf(d, q.distance_to(p))
	return d if Geometry2D.is_point_in_polygon(p, line) else -d


func _off_ways(ways: Dictionary, ramp: Array, p: Vector2) -> float:
	var best := INF
	for w: Dictionary in ways.values():
		var run: Array = w["run"].duplicate()
		if w.get("closed", false):
			run.append(run[0])
		for n in run.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(p, Vector2(run[n][0], run[n][1]), Vector2(run[n + 1][0], run[n + 1][1]))
			best = minf(best, q.distance_to(p))
	for n in ramp.size() - 1:
		var q := Geometry2D.get_closest_point_to_segment(p, Vector2(ramp[n][0], ramp[n][1]), Vector2(ramp[n + 1][0], ramp[n + 1][1]))
		best = minf(best, q.distance_to(p))
	return best


# The block's own things and hut are solid too: rays near them are not the ground's.
func _off_things(p: Vector2) -> bool:
	var mid := Vector2(main.city.origin(CELL).x, main.city.origin(CELL).z)
	var local := p - mid
	return local.distance_to(Vector2(-30, 41)) > 6.0 and not (local.y > 34.0 and local.y < 40.0 and local.x > -22.0 and local.x < -2.0)


func _end() -> void:
	main.city.extra_anchors = []
	print("OLDPIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("OLDPIT %s: %s" % ["ok" if ok else "FAIL", what])
