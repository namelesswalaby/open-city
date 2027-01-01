extends Node
## Check (NAM-124): the old highway's lanes are 4.25 m with a 1.5 m shoulder, and what is painted, paved,
## driven and drawn far off sits where such a lane puts it; a way whose record gives no "lane_width" is
## still 3.5 m. Read from the running city, not from the map file alone. About a minute and a half:
##     godot --headless --path . tools/highway_lane.tscn -- --solo --map=base:region
## Faults: --highwaylane-break=nofield, edge, centre, bare, surface or fade. Each must fail.
## --highwaylane-badwidths also loads two broken records in isolation and checks the defaults.
## Ends HIGHWAY_LANE: PASS or FAIL.
const SelfDrive := preload("res://core/self_drive.gd")
const Ways := preload("res://core/ways.gd")
const WaysTool := preload("res://tools/ways.gd")
const FarView := preload("res://core/far_view.gd")
const NEAR_AT := Vector2(-7500.0, -8260.0)   # the open highway where walaby's pictures were taken
const STRETCHES := 6                         # how many stretches from there are drawn and measured
const MAX_BUILD_STEPS := 4096               # build_more(job, 0) does one part per call
const EPS := 0.03
var failed := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _say(ok: bool, what: String) -> void:
	print("HIGHWAY_LANE ", "ok: " if ok else "FAIL: ", what)
	failed += 0 if ok else 1


func _run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var city: Node = main.city
	var named := {}
	for w: Dictionary in city.ways.list:
		named[w["name"]] = w
	var highway: Dictionary = named["old_highway"]
	if OS.get_cmdline_user_args().has("--highwaylane-badwidths"):
		_bad_widths()
	_ground(city.ways, highway, named["row_-6_1"])
	if OS.get_cmdline_user_args().has("--highwaylane-break=nofield"):
		highway["lane_width"] = Ways.LANE
		highway["width"] = int(highway["lanes"]) * Ways.LANE
		highway.erase("shoulder")
	# The old highway: lane, width, shoulder, lane centre, paint, paving.
	_way(main, highway, 4.25, 8.5, 5.75, 2.125, 4.15)
	_hedges(city, highway)
	# A country road that gives no lane of its own: exactly as before.
	_way(main, named["row_-6_1"], 3.5, 7.0, 3.8, 1.75, 3.4)
	var others: Array = []
	for w: Dictionary in city.ways.list:
		if w["name"] != "old_highway" and (absf(Ways.lane_width(w) - 3.5) > 0.0001 or w.has("shoulder")):
			others.append(w["name"])
	_say(others.is_empty(), "every other way has 3.5 m lanes and its look's shoulder (%d ways; not so: %s)" % [city.ways.list.size() - 1, str(others.slice(0, 5))])
	print("HIGHWAY_LANE: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	get_tree().quit(0 if failed == 0 else 1)


func _bad_widths() -> void:
	var stub := WaysTool.Stub.new()
	var ways := Ways.new()
	stub.ways = ways
	ways.setup(stub, [
		{"name": "zero", "kind": "country", "run": [[0, 0], [100, 0]], "lane_width": 0, "shoulder": 0},
		{"name": "negative", "kind": "country", "run": [[0, 100], [100, 100]], "lane_width": -1, "shoulder": -1},
	])
	var ok := ways.list.size() == 2
	for w: Dictionary in ways.list:
		ok = ok and w["lane_width"] == 3.5 and w["width"] == 7.0
	_say(ok and ways.list[0].get("shoulder") == 0 and not ways.list[1].has("shoulder")
		and absf(ways.paved_of(ways.list[1]) - 3.8) < EPS, "bad widths use defaults, zero shoulder stays zero")
	stub.ways = null
	stub.free()


func _ground(ways, highway: Dictionary, row: Dictionary) -> void:
	var tool := WaysTool.new()
	var side: Vector3 = tool._ground_side(highway, Vector3.ZERO, Vector3.RIGHT)
	_say(absf(side.length() - 5.75) < EPS, "highway ground probe %.2f m" % side.length())
	var checked := false
	for id: int in row["segs"]:
		var a: Vector2 = ways.flat(ways.seg_keys[id][0])
		var b: Vector2 = ways.flat(ways.seg_keys[id][1])
		var mid := (a + b) * 0.5
		if mid.distance_to(Vector2(-9413, -9650)) < EPS:
			side = tool._ground_side(row, Vector3(a.x, 0, a.y), Vector3(b.x, 0, b.y))
			checked = not tool._beside_another(ways, id, mid, Vector2(side.x, side.z))
			break
	_say(checked, "row_-6_1 midpoint at (-9413, -9650) gets the 3 cm verdict")
	tool.free()


## One way held to its numbers, at STRETCHES stretches clear of junctions.
func _way(main: Node, w: Dictionary, lane: float, width: float, paved: float, centre: float, edge: float) -> void:
	var city: Node = main.city
	var ways = city.ways
	var name_: String = w["name"]
	_say(absf(Ways.lane_width(w) - lane) < EPS and absf(float(w["width"]) - width) < EPS,
		"%s: lane %.3f m (want %.3f), width %.3f (want %.3f)" % [name_, Ways.lane_width(w), lane, float(w["width"]), width])
	_say(absf(ways.paved_of(w) - paved) < EPS, "%s: paved %.3f m each side (want %.3f)" % [name_, ways.paved_of(w), paved])
	# Stretches between two places where only this way runs, nearest NEAR_AT first.
	var keys: Array = w["keys"]
	var plain: Array = []
	for n in range(1, keys.size() - 2):
		if city.arms(keys[n]).size() == 2 and city.arms(keys[n + 1]).size() == 2 and not ways.is_deck(keys[n], keys[n + 1]):
			plain.append([ways.flat(keys[n]).distance_to(NEAR_AT), n])
	plain.sort_custom(func(p, q): return p[0] < q[0])
	plain = plain.slice(0, STRETCHES)
	_say(plain.size() == STRETCHES, "%s: %d plain stretches measured" % [name_, plain.size()])
	# Traffic and self drive, both directions.
	var ambient: Node = Hooks.get_node("base_ambient")
	var driver = SelfDrive.new()
	driver.city = city
	var worst := 0.0
	for e: Array in plain:
		var a: Vector2i = keys[e[1]]
		var b: Vector2i = keys[e[1] + 1]
		for got: float in [ambient._lane_off(city, a, b, 0), ambient._lane_off(city, b, a, 0), driver._lane(a, b), driver._lane(b, a)]:
			worst = maxf(worst, absf(got - centre))
	_say(worst < EPS, "%s: traffic and self drive keep %.3f m right of the middle both ways (worst out by %.3f)" % [name_, centre, worst])
	# Build every square each selected stretch crosses, including pieces beyond its midpoint.
	var squares := {}
	var ribbons := {}
	for e: Array in plain:
		var id: int = ways.edges[city._road_key(keys[e[1]], keys[e[1] + 1])]
		ribbons[id] = []
		for k: Vector2i in ways.in_cell:
			if ways.in_cell[k].has(id):
				squares[k] = true
	var was: bool = ways.keep_drawn
	var saved: Array = ways.drawn
	ways.keep_drawn = true
	ways.drawn = []
	for k: Vector2i in squares:
		var root := Node3D.new()
		main.add_child(root)
		var job: Dictionary = ways.build_begin(k, root)
		# The cell index includes stretches that only touch a square's boundary.
		if not job.is_empty():
			job["ribbons"] = ribbons
			var done := false
			for step in MAX_BUILD_STEPS:
				if ways.build_more(job, 0):
					done = true
					break
			if not done:
				_say(false, "%s square %s unfinished after %d build steps" % [name_, k, MAX_BUILD_STEPS])
		root.queue_free()
	var drawn: Array = ways.drawn
	ways.drawn = saved
	ways.keep_drawn = was
	var look: Dictionary = ways.look_of(str(w["kind"]))
	if name_ == "old_highway" and not ribbons.is_empty():
		_break_paint(ribbons.values()[0], edge)
	for id: int in ribbons:
		_stretch(ways, id, ribbons[id], drawn, look, paved, edge)
	_far(city, w, look, lane, centre, edge)


## The hedges and walls across the fields keep as far from the highway's paving as from any country
## road's: the middle of a piece 2 m from the lanes of a road whose shoulder is 0.3 m, so 1.7 m.
func _hedges(city: Node, w: Dictionary) -> void:
	var ways = city.ways
	var squares := {}
	for k: Vector2i in ways.in_cell:
		for id: int in w["segs"]:
			if ways.in_cell[k].has(id):
				squares[k] = true
				break
	var paved: float = ways.paved_of(w)
	var count := 0
	var nearest := INF
	var where := Vector2.ZERO
	for k: Vector2i in squares:
		for thing: Dictionary in city.street_things(k):
			if str(thing.get("placed", "")) != "hedge":
				continue
			var at: Vector3 = thing["xform"].origin
			var p := Vector2(at.x + k.x * city.cell_size, at.z + k.y * city.cell_size)
			var off := INF
			for id: int in w["segs"]:
				var a: Vector2 = ways.flat(ways.seg_keys[id][0])
				var b: Vector2 = ways.flat(ways.seg_keys[id][1])
				off = minf(off, p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) - paved)
			if off < 20.0:
				count += 1
			if off < nearest:
				nearest = off
				where = p
	_say(count > 0 and nearest >= 1.7 - EPS, "%d pieces of hedge and wall within 20 m of the highway's paving, the nearest %.2f m from it at %s (want 1.70)" % [count, nearest, where.round()])


func _break_paint(pieces: Array, edge: float) -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--highwaylane-break=bare"):
		pieces.clear()
		return
	for piece: Dictionary in pieces:
		if args.has("--highwaylane-break=surface"):
			piece["surface"] = PackedVector3Array()
		if not args.has("--highwaylane-break=edge") and not args.has("--highwaylane-break=centre"):
			continue
		for strip: Dictionary in piece["paint"].duplicate():
			var vertices: PackedVector3Array = strip["vertices"]
			if vertices.size() < 3:
				continue
			var mid: Vector3 = piece["stations"][0][0]
			var side: Vector3 = piece["stations"][0][1]
			var offset := ((vertices[0] + vertices[2]) * 0.5 - mid).dot(side)
			if (args.has("--highwaylane-break=edge") and offset > edge * 0.5
					or args.has("--highwaylane-break=centre") and absf(offset) < edge * 0.5):
				piece["paint"].erase(strip)


func _stretch(ways, id: int, pieces: Array, drawn: Array, look: Dictionary, paved: float, edge: float) -> void:
	var w: Dictionary = ways.list[ways.seg_way[id]]
	var a: Vector2i = ways.seg_keys[id][0]
	var b: Vector2i = ways.seg_keys[id][1]
	var origin: Vector2 = ways.flat(a)
	var delta: Vector2 = ways.flat(b) - origin
	# Ways._right in the XZ plane. Positive paint offsets are on this side.
	var right := Vector2(-delta.y, delta.x).normalized()
	var label := "%s stretch %d" % [w["name"], ways.seg_at[id]]
	# Keep the nominal samples as a separate check on the finder's boundary and dash centres.
	var nominal := [0, 0, 0]
	var paving := 0
	var good := true
	for d: Dictionary in drawn:
		if d["own"] != id or d["what"] not in ["line", "paving"]:
			continue
		for p: Vector3 in d["points"]:
			var offset := (Vector2(p.x, p.z) - origin).dot(right)
			if d["what"] == "paving":
				paving += 1
				good = good and absf(absf(offset) - paved) < EPS
			elif absf(offset) < EPS:
				nominal[1] += 1
			elif absf(absf(offset) - edge) < EPS:
				nominal[0 if offset < 0.0 else 2] += 1
			else:
				good = false
	_say(good and paving > 0 and nominal.min() > 0, "%s nominal paving %d points, paint left/centre/right %s" % [label, paving, nominal])

	# A missing square, a duplicate, or a hole in either side of the surface must fail.
	pieces.sort_custom(func(x, y): return x["span"][0] < y["span"][0])
	var end := 0.0
	var vertices := 0
	var surface_ok := true
	var paint_ok := true
	var counts := [0, 0, 0]
	for piece: Dictionary in pieces:
		var span: Array = piece["span"]
		surface_ok = surface_ok and absf(span[0] - end) < EPS and span[1] > span[0]
		end = span[1]
		vertices += piece["surface"].size()
		if not _triangles(ways, piece["stations"], span, piece["surface"], -paved, paved, float(look.get("ragged", 0.0)), 0.0):
			surface_ok = false
		if not _paint(ways, w, a, piece, look, edge, counts):
			paint_ok = false
	_say(surface_ok and vertices > 0 and absf(end - delta.length()) < EPS,
		"%s surface %d vertices, %.2f of %.2f m, both ragged edges" % [label, vertices, end, delta.length()])
	_say(paint_ok and counts.min() > 0 and counts == nominal,
		"%s paint left/centre/right %s points, including wear and gaps" % [label, counts])


# Match the six emitted vertices of each quad to its four expected corners. The station's
# across vector includes the mitre. Evaluate the two ragged edges at the unshifted middle.
func _triangles(ways, stations: Array, span: Array, vertices: PackedVector3Array, left: float, right: float, rag: float, lift: float) -> bool:
	var ends := [span[0]]
	for station: Array in stations:
		if station[2] > span[0] and station[2] < span[1]:
			ends.append(station[2])
	ends.append(span[1])
	if vertices.size() != (ends.size() - 1) * 6:
		return false
	var previous := []
	for n in ends.size():
		var at: Array = ways._station(stations, ends[n])
		var mid: Vector3 = at[0] + Vector3.UP * lift
		var side: Vector3 = at[1]
		var l := left - rag * (0.5 + 0.5 * sin(mid.x * 0.37 + mid.z * 0.23) * cos(mid.x * 0.11 - mid.z * 0.31))
		var r := right + rag * (0.5 + 0.5 * sin(mid.x * 0.29 - mid.z * 0.41) * cos(mid.x * 0.17 + mid.z * 0.13))
		var current := [mid + side * l, mid + side * r]
		if n > 0:
			var corners := previous + current
			var order := [0, 3, 1, 0, 2, 3]
			var second := vertices[(n - 1) * 6 + 1]
			if second.distance_to(corners[1]) < second.distance_to(corners[3]):
				order = [0, 1, 3, 0, 3, 2]
			for i in 6:
				var p := vertices[(n - 1) * 6 + i]
				if p.distance_to(corners[order[i]]) >= EPS:
					return false
		previous = current
	return true


# The country look drops individual dashes deterministically. Require each surviving
# interval on each side, even when a dash is split across squares.
func _paint(ways, w: Dictionary, a: Vector2i, piece: Dictionary, look: Dictionary, edge: float, counts: Array) -> bool:
	var span: Array = piece["span"]
	var actual: Array = piece["paint"]
	var index := 0
	for paint: Dictionary in look["paint"]:
		var offsets := [0.0] if paint["at"] == "centre" else [edge, -edge]
		var dash: Array = paint.get("dash", [2.0, 0.0])
		var period := float(dash[0]) + float(dash[1])
		var half := float(paint["width"]) * 0.5
		for line in offsets.size():
			var c: float = offsets[line]
			for n in range(floori(span[0] / period), ceili(span[1] / period)):
				if Ways._hash01(w["index"], n * 31 + line + 1, a.x * 7 + a.y) < float(paint.get("wear", 0.0)):
					continue
				var want := [maxf(span[0], n * period), minf(span[1], n * period + float(dash[0]))]
				if want[1] <= want[0]:
					continue
				if index >= actual.size():
					return false
				var strip: Dictionary = actual[index]
				index += 1
				if absf(want[0] - strip["span"][0]) >= EPS or absf(want[1] - strip["span"][1]) >= EPS:
					return false
				if not _triangles(ways, piece["stations"], want, strip["vertices"], c - half, c + half, 0.0, 0.02):
					return false
				counts[1 + int(signf(c))] += 3
	return index == actual.size()


func _far(city: Node, w: Dictionary, look: Dictionary, lane: float, centre: float, edge: float) -> void:
	var mids: Array = FarView.lane_middles(w)
	mids.sort()
	var ok := mids.size() == 2 and absf(mids[0] + centre) < EPS and absf(mids[1] - centre) < EPS
	var edges := [0, 0]
	for strip: Array in FarView._ways_strips(w, look, Color.BLACK):
		var offset := (float(strip[0]) + float(strip[1])) * 0.5
		if absf(absf(offset) - edge) < EPS:
			edges[0 if offset < 0.0 else 1] += 1
	_say(ok and edges == [1, 1], "%s far lane middles %s, left/right edges %s" % [w["name"], mids, edges])
	var far: Dictionary = city.far_ways
	if far.is_empty():
		_say(false, "far ways mesh missing")
		return
	var node: MeshInstance3D = far["node"]
	var arrays := node.mesh.surface_get_arrays(0)
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var shader: String = (node.material_override as ShaderMaterial).shader.code
	ok = shader.contains("lane_px = abs(UV2.x)") and shader.contains("sign(UV2.x)")
	var start := 0
	var checked := 0
	var ways = city.ways
	var break_fade := OS.get_cmdline_user_args().has("--highwaylane-break=fade")
	for id in ways.seg.size():
		var seg: PackedFloat32Array = ways.seg[id]
		var road: Dictionary = ways.list[ways.seg_way[id]]
		var length := Vector2(seg[0], seg[1]).distance_to(Vector2(seg[2], seg[3]))
		var rows := 2 if seg[7] > 0.5 else maxi(1, ceili(length / FarView.WAYS_STEP)) + 1
		var half := float(road["width"]) * 0.5 + Ways.shoulder_of(road, ways.look_of(road["kind"]))
		var strips := FarView._ways_strips(road, ways.look_of(road["kind"]), Color.BLACK, half)
		var finish := start + rows * (3 + 2 * strips.size())
		if finish > uv.size():
			ok = false
			break
		if road["index"] == w["index"]:
			for i in range(start + rows * 3, finish):
				var signed_lane := -lane if (i - start - rows * 3) % 2 == 0 else lane
				if break_fade:
					uv[i].x = signf(uv[i].x) * Ways.LANE
				ok = ok and absf(uv[i].x - signed_lane) < EPS and uv[i].y > 0.0
				checked += 1
		start = finish
	_say(ok and checked > 0 and start == uv.size(), "%s far fade %.2f m lanes, %d strip vertices" % [w["name"], lane, checked])
