extends Node
## Check: how wide the water is open between a bridge's real columns, measured in the built game: the solid shapes a boat would meet,
## not the places a tool meant them to stand at (Codex on Iteration 1074: two piers stood in the opening its entry promised).
##     -- --host --opening --map=base:region                 the bridges of WANT, each held to its width
##     ... --opening-at=x,z[;x,z...]     the decks within 150 m of these places, only measured
##     ... --opening-all                 every road's deck over water on the map, only measured
##     ... --opening-break=column        a made fault: a column 1.4 m thick stood in the middle of each channel: must FAIL
##     ... --opening-break=west, =east   the same 20 m back or on along the deck from the middle: each must FAIL
##     ... --opening-break=ghost         a made fault: the same column with a solid and nothing drawn, 10 m past the last one: must FAIL
## Along a deck, every half metre: is the water under it (over its whole width) open from 0.4 m to 6 m over the surface
## (under a low deck to 1.6 m below its road, and that height is said)? A place is
## shut where a solid of the world stands in it, or where the ground comes up through the water. The open runs lie between columns and banks.
## And each column in the water is as solid as it is drawn: level rays along the deck, 3 m over the water, meet the solid and the drawn
## mesh at the same place, or neither.
## Ends with OPENING: PASS or FAIL.

const WANT := [["row_4_1", Vector2(-8697.0, 6350.0), 87.0, 43.0]]      # the road, where its channel's middle is, the metres it must be open there from column to column, and the metres on its narrow side
const STEP := 0.5
const LOW := 0.4
const HIGH := 6.0
const SIDE := 5.0                # half the width looked at, across the deck
const DEEP := 1.0                # water this deep takes a boat

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0


func run(m: Node) -> void:
	main = m
	name = "BridgeOpening"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var jobs: Array = []             # [road, its deck (x, y, z each), the channel's middle or INF, the width wanted or 0, and on its narrow side]
	var all := "--opening-all" in OS.get_cmdline_user_args()
	var places: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--opening-at="):
			for one in arg.get_slice("=", 1).split(";"):
				places.append(Vector2(float(one.get_slice(",", 0)), float(one.get_slice(",", 1))))
	for w: Dictionary in city.map.get("ways", []) + city.map.get("lines", []):
		for deck: Array in _decks(w.get("run", [])):
			if not _over_water(deck):
				continue
			if all:
				jobs.append([w["name"], deck, Vector2.INF, 0.0])
				continue
			for p: Vector2 in places:
				if _off(deck, p) < 150.0:
					jobs.append([w["name"], deck, Vector2.INF, 0.0])
			if places.is_empty():
				for t: Array in WANT:
					if t[0] == w["name"] and _off(deck, t[1]) < 30.0:
						jobs.append([w["name"], deck, t[1], t[2], t[3]])
	for j: Array in jobs:
		await _measure(j[0], j[1], j[2], j[3], j[4] if j.size() > 4 else 0.0)
	var want: int = WANT.size() if places.is_empty() and not all else 1
	print("OPENING: %s" % ("PASS (%d bridges)" % said if failed == 0 and said >= want else "FAIL (%d failed, %d of %d bridges)" % [failed, said, want]))
	await get_tree().create_timer(0.3).timeout
	get_tree().quit(0 if failed == 0 and said >= want else 1)


## The stretches of a road whose places have heights of their own: its decks.
func _decks(run_: Array) -> Array:
	var out: Array = []
	var now: Array = []
	for p: Array in run_:
		if p.size() > 2:
			now.append(Vector3(float(p[0]), float(p[2]), float(p[1])))
			continue
		if now.size() > 1:
			out.append(now)
		now = []
	if now.size() > 1:
		out.append(now)
	return out


func _off(deck: Array, p: Vector2) -> float:
	var d := INF
	for n in deck.size() - 1:
		d = minf(d, Geometry2D.get_closest_point_to_segment(p, Vector2(deck[n].x, deck[n].z), Vector2(deck[n + 1].x, deck[n + 1].z)).distance_to(p))
	return d


func _over_water(deck: Array) -> bool:
	for n in deck.size() - 1:
		for k in 8:
			var p: Vector3 = (deck[n] as Vector3).lerp(deck[n + 1], k / 8.0)
			if _deep(Vector2(p.x, p.z)):
				return true
	return false


func _deep(p: Vector2) -> bool:
	return float(city.height(p.x, p.y)) < float(city.water_at(p.x, p.y)) - DEEP


func _measure(road: String, deck: Array, channel: Vector2, wanted: float, wanted_side: float) -> void:
	var line: Array = []             # [metres along, the place (Vector3), the way on]
	var total := 0.0
	for n in deck.size() - 1:
		var a: Vector3 = deck[n]
		var b: Vector3 = deck[n + 1]
		var flat := Vector2(b.x - a.x, b.z - a.z)
		var steps := maxi(1, roundi(flat.length() / STEP))
		for k in steps:
			line.append([total + flat.length() * k / steps, a.lerp(b, float(k) / steps), flat.normalized()])
		total += flat.length()
	var middle := -1.0               # (the channel's middle: the place given, else the middle of the deep water under the deck)
	var first := INF
	var last := -INF
	for q: Array in line:
		var p := Vector2(q[1].x, q[1].z)
		if _deep(p):
			first = minf(first, q[0])
			last = maxf(last, q[0])
	middle = (first + last) / 2.0
	if channel != Vector2.INF:
		var best := INF
		for q: Array in line:
			var d := Vector2(q[1].x, q[1].z).distance_to(channel)
			if d < best:
				best = d
				middle = q[0]
	var held := -INF
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var shape := BoxShape3D.new()
	shape.size = Vector3(SIDE * 2.0, HIGH - LOW, STEP)
	var shut: Array = []             # each shut place in the deep water: metres along
	var open: Array = []             # the open runs [from, to]
	var columns: Array = []          # the runs shut by a solid [from, to, its name]
	var from := -1.0
	var room := INF                  # the least height between the water and the deck's underside
	var bare := 0                    # places with no deck overhead: the bridge was not built there when it was looked at
	for q: Array in line:
		var d: float = q[0]
		if d < first - 20.0 or d > last + 20.0:
			continue
		var at: Vector3 = q[1]
		if absf(d - held) > 40.0:
			held = d + 30.0
			await _stand(at)
			var made := {"--opening-break=column": 0.0, "--opening-break=west": -20.0, "--opening-break=east": 20.0}
			for word: String in made:
				if word in OS.get_cmdline_user_args() and not has_node("Made"):
					_column(line, middle + made[word])
					await get_tree().physics_frame
					await get_tree().physics_frame
		var side := Vector2(-q[2].y, q[2].x)
		var p := Vector2(at.x, at.z)
		var water := float(city.water_at(p.x, p.y))
		var over: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 2.0, 0), at - Vector3(0, 3.0, 0), 1, [me.get_rid()]))
		bare += int(over.is_empty())
		var high := minf(HIGH, at.y - 1.6 - water)
		room = minf(room, at.y - 1.6 - water)
		shape.size.y = maxf(high - LOW, 0.1)
		var ask := PhysicsShapeQueryParameters3D.new()
		ask.shape = shape
		ask.transform = Transform3D(Basis(Vector3(side.x, 0, side.y), Vector3.UP, Vector3(side.x, 0, side.y).cross(Vector3.UP)), Vector3(p.x, water + LOW + shape.size.y / 2.0, p.y))
		ask.exclude = [me.get_rid()]
		var hits: Array = space.intersect_shape(ask, 4)
		var land := not (_deep(p) and _deep(p + side * SIDE) and _deep(p - side * SIDE))
		if hits.is_empty() and not land:
			if from < 0.0:
				from = d
			continue
		if from >= 0.0:
			open.append([from, d])
			from = -1.0
		if not hits.is_empty() and not land:
			if columns.is_empty() or d - float(columns[-1][1]) > STEP * 1.5:
				columns.append([d, d, p])
			columns[-1][1] = d
	if from >= 0.0:
		open.append([from, last])
	if has_node("Made"):
		get_node("Made").free()
	var apart := 0.0                 # the most a column's solid and its drawing are from each other, along the rays
	var apart_at := Vector2.ZERO
	var rays := 0
	if channel != Vector2.INF:
		for c: Array in columns:
			var one := await _as_drawn(line, (c[0] + c[1]) / 2.0)
			rays += int(one[1])
			if one[0] >= apart:
				apart = one[0]
				apart_at = c[2]
		if "--opening-break=ghost" in OS.get_cmdline_user_args():
			_column(line, float(columns[-1][1]) + 10.0)
			await get_tree().physics_frame
			await get_tree().physics_frame
			var one := await _as_drawn(line, float(columns[-1][1]) + 10.0)
			rays += int(one[1])
			apart = maxf(apart, one[0])
	var widest := [0.0, 0.0]
	var here := [middle, middle]
	for o: Array in open:
		if o[1] - o[0] > widest[1] - widest[0]:
			widest = o
		if o[0] <= middle and middle <= o[1]:
			here = o
	var even := 2.0 * minf(middle - here[0], here[1] - middle)
	var solid_ok := apart <= 0.05 and (columns.is_empty() or rays > 0)
	var ok: bool = wanted <= 0.0 or (bare == 0 and here[1] - here[0] >= wanted and even / 2.0 >= wanted_side and solid_ok)
	said += 1
	failed += int(not ok)
	var where := func(d: float) -> String:
		for q: Array in line:
			if q[0] >= d:
				return "(%.0f, %.0f)" % [q[1].x, q[1].z]
		return "the end"
	if channel != Vector2.INF:
		print("OPENING %s the columns are as solid as they are drawn: %d rays met one, the solid and the drawing at most %.2f m apart, at (%.0f, %.0f)" % ["ok" if solid_ok else "FAIL", rays, apart, apart_at.x, apart_at.y])
	print("OPENING %s %s at %s: %.0f m of deep water under the deck, %d columns in it%s; the widest open run %.1f m, from %s to %s; about the channel's middle at %s it is open %.1f m, %.1f m on its narrow side%s%s" % ["measured" if wanted <= 0.0 else "ok" if ok else "FAIL",
		road, where.call(middle), last - first, columns.size(), "" if columns.is_empty() else " (at %s)" % ", ".join(columns.map(func(c): return "(%.0f, %.0f) %.1f m thick" % [c[2].x, c[2].y, c[1] - c[0] + STEP])),
		widest[1] - widest[0], where.call(widest[0]), where.call(widest[1]), where.call(middle), here[1] - here[0], even / 2.0,
		("" if wanted <= 0.0 else " (%.1f m wanted, and %.1f m on the narrow side)" % [wanted, wanted_side]) + "; %.1f m of height at the least" % room, "" if bare == 0 else "; %d places WITH NO DECK overhead" % bare])


## Level rays along the deck at a column, every 0.25 m across it: [the most the solid and the drawn are apart, how many rays met either].
func _as_drawn(line: Array, d: float) -> Array:
	var at: Array = line[0]
	for q: Array in line:
		if q[0] <= d:
			at = q
	await _stand(at[1])
	var way := Vector3(at[2].x, 0.0, at[2].y)
	var side := Vector3(-at[2].y, 0.0, at[2].x)
	var from := Vector3(at[1].x, float(city.water_at(at[1].x, at[1].z)) + 3.0, at[1].z) - way * 6.0
	var drawn: Array = []            # [the mesh's triangles, from the world to its own place]
	for m: MeshInstance3D in main.get_tree().root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh != null and m.is_visible_in_tree() and (m.global_transform * m.get_aabb()).grow(0.1).has_point(from + way * 6.0):
			drawn.append([m.mesh.generate_triangle_mesh(), m.global_transform.affine_inverse()])
	var most := 0.0
	var met := 0
	for i in range(-20, 21):
		var a := from + side * (i * 0.25 + 0.01)
		var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + way * 12.0, 1, [me.get_rid()]))
		var solid: float = (hit["position"] as Vector3).distance_to(a) if not hit.is_empty() else 99.0
		var seen := 99.0
		for one: Array in drawn:
			if one[0] == null:
				continue
			var there: Dictionary = (one[0] as TriangleMesh).intersect_segment(one[1] * a, one[1] * (a + way * 12.0))
			if not there.is_empty():
				seen = minf(seen, ((one[1] as Transform3D).affine_inverse() * (there["position"] as Vector3)).distance_to(a))
		if solid < 90.0 or seen < 90.0:
			met += 1
			most = maxf(most, absf(solid - seen))
	return [most, met]


func _column(line: Array, middle: float) -> void:
	for q: Array in line:
		if q[0] >= middle:
			var body := StaticBody3D.new()
			body.name = "Made"
			var s := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(1.4, 30.0, 1.4)
			s.shape = box
			body.add_child(s)
			add_child(body)
			body.global_position = Vector3(q[1].x, 0.0, q[1].z)
			return


func _stand(at: Vector3) -> void:
	var t := 0.0
	while t < 40.0 and (t < 2.5 or not city.ground_ready(at)):
		me.global_position = at + Vector3(0, 1.2, 0)
		me.velocity = Vector3.ZERO
		if t == 0.0:
			city.refresh()
		await get_tree().physics_frame
		t += 1.0 / 60.0
