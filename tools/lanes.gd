extends Node
## Check: nothing stands in a lane (item 159; walaby, 2026-12-07 morning: a subway stair blocked a
## road lane).
##     godot --headless --path . -- --host --lanes --map=base:region [--port=N]
##     ... --lanes-at=X,Z        only the lanes in the square holding X,Z, and its neighbours built
##     ... --lanes-only=N        the first N squares only (a quick look)
##     ... --lanes-fault         a 2 m box is put in the first lane asked: it must FAIL, named
##     ... --lanes-all           list every thing found, not only the first LIST
##     ... --lanes-shapes        the first shapes a box meets, with where they lie (to tell a lamp from a kerb)
##     ... --lanes-break=lamps   (read by core/ways.gd) a way's lamps stand under another way's deck again: must FAIL
## Every road a car drives on is asked: each stretch of the map's ways (core/ways.gd: its lanes,
## not its median nor its shoulder) and each street of the squares that no way runs along (its
## ROAD_HALF either side of the middle line). Points every STEP metres along, and across each
## lane every ACROSS metres, MARGIN in from the edge of the lanes (a kerb begins there). With the
## loader held, the squares are built whole by the loader's own steps in rows, each square's
## lanes asked with it and its eight neighbours built (a block's stair, a station's mouth, a
## sign may stand over its edge). At each point:
##   the road's top: a ray down from the road's height (the land's, or a deck's) + FIND to
##     - FIND * 3 on the world's solids;
##   a ray up from it, from LIFT to CAR (hit_from_inside: a box whose foot is under the road is
##     met too), and where the ray meets nothing, a box over the gap to the next points (2 MARGIN
##     across, STEP along: a railing or a post a ray passes by): any fixed solid met there is
##     "in the lane": a car or a person driving meets it;
##   where the ray down finds no road at all: "a hole in the road" (a stairwell, a shaft), named
##     by what lies under it, DEEP at most;
##   then from CAR to BUS: "low over the lane", listed, not failed (a bus or a lorry meets it,
##     a car passes under).
## Under the land is never asked (the rays start on the road), nor over a deck (they stop at
## BUS): a thing there is decoration, and the count of points with nothing met says so.
## Moving things (a car, a prop, a person: anything not a StaticBody3D) are not counted.
## The points one thing blocks make one finding, with its square's block, the thing's name, its
## middle (x, z), the road (way name or street), how many points and the lowest height met over
## the road. Prints LANES lines and ends LANES: PASS or FAIL (n things in lanes).

const STEP := 2.0           # metres between points along a road
const ACROSS := 0.8         # metres between points across a lane (each point's box, 2 MARGIN wide and STEP long, meets the next)
const MARGIN := 0.4         # points are kept this far in from the edge of the lanes
const FIND := 0.5           # the road's top is looked for from this far over its height...
const DEEP := 12.0          # ...and where there is none (a hole in the road), what lies this far under it is named
const LIFT := 0.25         # the ray up starts this far over the road's top...
const CAR := 2.2            # ...a car's roof and a little: a thing up to here is in the lane
const BUS := 4.5            # ...a bus's or a lorry's: a thing between CAR and this is low over it
const LIST := 40
const EDGE := 0.8           # a thing met only in the outermost this much of a lane is "at the edge": listed, not failed (a car keeping a 3.5 m lane has 0.75 m each side)
const OFF := 0.137          # (points set off round metres)
const MASK := 1             # the world's solids (what cars and people meet)

var main: Node
var city: Node
var ways = null             # core/ways.gd (a RefCounted)
var only := 0
var at := Vector2.INF
var fault := false
var list_all := false
var show_shapes := 0        # --lanes-shapes: the first few shapes a box meets, where they lie
var fault_body: StaticBody3D = null
var found := {}             # collider id -> {thing, block, k, road, n, low, mid (sum), kind}
var stats := {"squares": 0, "points": 0, "no_top": 0, "clear": 0, "in_lane": 0, "low": 0, "moving": 0, "built": 0}


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lanes-only="):
			only = int(a.get_slice("=", 1))
		elif a.begins_with("--lanes-at="):
			var v := a.get_slice("=", 1)
			at = Vector2(float(v.get_slice(",", 0)), float(v.get_slice(",", 1)))
		elif a == "--lanes-fault":
			fault = true
		elif a == "--lanes-all":
			list_all = true
		elif a == "--lanes-shapes":
			show_shapes = 12
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	ways = city.ways
	var me: Node3D = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	var by_square := _points()
	var keys: Array = by_square.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i): return a.y < b.y or (a.y == b.y and a.x < b.x))
	if at != Vector2.INF:
		var ak := Vector2i(roundi(at.x / city.cell_size), roundi(at.y / city.cell_size))
		keys = keys.filter(func(k): return k == ak)
	if only > 0:
		keys = keys.slice(0, only)
	var total := 0
	for k in keys:
		total += (by_square[k] as Array).size()
	print("LANES roads: %d squares with lanes, %d points to ask (map %s)" % [keys.size(), total, main.map_id])
	if keys.is_empty():
		print("LANES: FAIL (no lane to ask)")
		get_tree().quit()
		return
	city.set_physics_process(false)          # the loader held: nothing builds or takes down a square but this tool
	me.global_position = Vector3(0, 2000, 0)
	me.set_physics_process(false)
	for k in city.cells.keys() + city._open.keys():
		_take_down(k)
	_free_pile()
	await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	var loaded := {}
	var space := (main.world as Node3D).get_world_3d().direct_space_state
	for ki in keys.size():
		var k: Vector2i = keys[ki]
		# Rows: what lies more than a row behind is taken down; this square and its neighbours built.
		for lk: Vector2i in loaded.keys():
			if lk.y < k.y - 1:
				_take_down(lk)
				loaded.erase(lk)
		_free_pile()
		var built_new := false
		for dz in [-1, 0, 1]:
			for dx in [-1, 0, 1]:
				var nb: Vector2i = k + Vector2i(dx, dz)
				if loaded.has(nb) or city.cell_at(nb) == null:
					continue
				city._load(nb)
				loaded[nb] = true
				built_new = true
				stats["built"] += 1
		var pts: Array = by_square[k]
		if fault and ki == 0:
			var mid_lane: Array = pts[0]
			for pt: Array in pts:
				if float(pt[5]) > float(mid_lane[5]):
					mid_lane = pt
			_make_fault(mid_lane)
			built_new = true
		if built_new:
			await get_tree().physics_frame
			await get_tree().physics_frame
		stats["squares"] += 1
		_ask(space, k, pts)
	for lk: Vector2i in loaded.keys():
		_take_down(lk)
	_free_pile()
	city.set_physics_process(true)
	print("LANES done in %.1f s: %s" % [(Time.get_ticks_msec() - t0) / 1000.0, str(stats)])
	_end()


## Every lane point, by the square it lies in: [x, z, road height, road's name].
func _points() -> Dictionary:
	var out := {}
	var cs: float = city.cell_size
	var done := {}
	if ways != null:
		for id in ways.seg.size():
			var s: PackedFloat32Array = ways._ready_seg(id)
			var w: Dictionary = ways.list[ways.seg_way[id]]
			var half := float(w["width"]) * 0.5 - MARGIN
			var inner := float(w["median"]) * 0.5 + MARGIN if float(w["median"]) > 0.0 else 0.0
			var deck := s[7] > 0.5
			_lay(out, Vector2(s[0], s[1]), Vector2(s[2], s[3]), inner, half, s[4], s[5], deck, "way %s" % str(w["name"]))
			done[city._road_key(ways.seg_keys[id][0], ways.seg_keys[id][1])] = true
	for seg: Array in city.road_segments():
		var key = city._road_key(seg[0], seg[1])
		if done.has(key) or (ways != null and ways.edges.has(key)):
			continue
		done[key] = true
		var a: Vector2 = city.corner_flat(seg[0])
		var b: Vector2 = city.corner_flat(seg[1])
		_lay(out, a, b, 0.0, float(city.ROAD_HALF) - MARGIN, NAN, NAN, false, "street %s-%s" % [seg[0], seg[1]])
	return out


func _lay(out: Dictionary, a: Vector2, b: Vector2, inner: float, half: float, ya: float, yb: float, deck: bool, road: String) -> void:
	var ab := b - a
	var length := ab.length()
	if length < 0.5 or half <= inner:
		return
	var dir := ab / length
	var side := Vector2(-dir.y, dir.x)
	var cs: float = city.cell_size
	var across: Array = []
	var n := maxi(1, int(ceil((half - inner) / ACROSS)))
	for i in n + 1:
		var o := lerpf(inner, half, float(i) / n)
		across.append(o)
		if inner > 0.0 or o > 0.0:
			across.append(-o)
	var steps := int(floor(length / STEP))
	for i in steps + 1:
		var t := (i * STEP + OFF) / length
		if t > 1.0:
			break
		var mid := a + ab * t
		var y := lerpf(ya, yb, t) if not is_nan(ya) else NAN     # (a way at its own height, deck or not: a raised stretch not flagged a deck crosses over another road, and the land's height would ask that one)
		for o: float in across:
			var p: Vector2 = mid + side * o
			var k := Vector2i(roundi(p.x / cs), roundi(p.y / cs))
			if not out.has(k):
				out[k] = []
			var inset := half + MARGIN - absf(o)          # how far in from the lanes' outer edge (or the median's)
			if inner > 0.0:
				inset = minf(inset, absf(o) - inner + MARGIN)
			(out[k] as Array).append([p.x, p.y, y, road, atan2(dir.x, dir.y), inset])


func _ask(space: PhysicsDirectSpaceState3D, k: Vector2i, pts: Array) -> void:
	var down := PhysicsRayQueryParameters3D.new()
	down.collision_mask = MASK
	down.hit_back_faces = false
	var up := PhysicsRayQueryParameters3D.new()
	up.collision_mask = MASK
	up.hit_back_faces = false
	up.hit_from_inside = true
	var slab := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(MARGIN * 2.0, CAR - LIFT, STEP)
	slab.shape = box
	slab.collision_mask = MASK
	for pt: Array in pts:
		var x: float = pt[0]
		var z: float = pt[1]
		var y: float = pt[2]
		if is_nan(y):
			y = city.height(x, z)
		stats["points"] += 1
		down.from = Vector3(x, y + FIND, z)
		down.to = Vector3(x, y - FIND * 3.0, z)
		var d := space.intersect_ray(down)
		if d.is_empty() and not is_nan(pt[2]):
			# (a way on the land whose land is not straight between its places: asked at the land's height)
			y = city.height(x, z)
			down.from = Vector3(x, y + FIND, z)
			down.to = Vector3(x, y - FIND * 3.0, z)
			d = space.intersect_ray(down)
		var top := y
		if d.is_empty():
			# No road here: a hole in the lane (a stairwell, a shaft) a wheel drops into. What is under it names it.
			stats["no_top"] += 1
			down.to = Vector3(x, y - DEEP, z)
			var under := space.intersect_ray(down)
			var hk := "hole %s %s" % [k, pt[3]]
			_found(hk, "a hole in the road (%s)" % (_name(under["collider"]) if not under.is_empty() else "nothing under it"),
				_block_of(under["collider"]) if not under.is_empty() else "square %s" % k, pt[3], k, x, z, 0.0, "in lane", float(pt[5]))
		else:
			top = (d["position"] as Vector3).y
		var hit := _first_fixed(space, up, Vector3(x, top + LIFT, z), Vector3(x, top + CAR, z))
		var kind := "in lane"
		var reach := float(pt[5])                   # how far into the lane the thing is known to reach
		if hit.is_empty():
			reach = maxf(0.0, reach - MARGIN)       # (a box's edge reaches MARGIN further out than its point)
			# Between the rays: a box the size of the gap between points (a railing, a post a ray passes by).
			slab.transform = Transform3D(Basis(Vector3.UP, float(pt[4])), Vector3(x, top + (LIFT + CAR) * 0.5, z))
			for r: Dictionary in space.intersect_shape(slab, 8):
				if r["collider"] is StaticBody3D:
					hit = {"collider": r["collider"], "position": Vector3(x, top + LIFT, z)}
					if show_shapes > 0:
						show_shapes -= 1
						var body := r["collider"] as StaticBody3D
						var owner_id := body.shape_find_owner(int(r["shape"]))
						var sh := body.shape_owner_get_shape(owner_id, 0)
						var xf := body.global_transform * body.shape_owner_get_transform(owner_id)
						var bb := xf * sh.get_debug_mesh().get_aabb()
						print("LANES shape: point (%.2f, %.2f) top %.2f on %s meets %s %s, its box %s to %s" % [x, z, top, pt[3], body.name, sh.get_class(), bb.position, bb.end])
					break
		if hit.is_empty():
			hit = _first_fixed(space, up, Vector3(x, top + CAR, z), Vector3(x, top + BUS, z))
			kind = "low over"
		if hit.is_empty():
			stats["clear"] += 1
			continue
		stats["in_lane" if kind == "in lane" else "low"] += 1
		var col: Object = hit["collider"]
		var h: float = (hit["position"] as Vector3).y - top
		if kind == "in lane" and hit.get("from_inside", false):
			h = 0.0
		_found(col.get_instance_id(), _name(col as Node), _block_of(col as Node), pt[3], k, x, z, h, kind, reach)


func _found(key, thing: String, block: String, road: String, k: Vector2i, x: float, z: float, h: float, kind: String, reach: float) -> void:
	if not found.has(key):
		found[key] = {"thing": thing, "block": block, "road": road, "n": 0, "low": INF, "mid": Vector2.ZERO, "kind": kind, "k": k, "reach": 0.0}
	var f: Dictionary = found[key]
	f["reach"] = maxf(float(f["reach"]), reach)
	f["n"] = int(f["n"]) + 1
	f["mid"] = (f["mid"] as Vector2) + Vector2(x, z)
	f["low"] = minf(float(f["low"]), h)
	if kind == "in lane":
		f["kind"] = "in lane"


## The first solid a ray up meets that is fixed (a StaticBody3D): moving things are passed through.
func _first_fixed(space: PhysicsDirectSpaceState3D, q: PhysicsRayQueryParameters3D, from: Vector3, to: Vector3) -> Dictionary:
	q.from = from
	q.to = to
	var skip: Array[RID] = []
	for tries in 6:
		q.exclude = skip
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			return {}
		if hit["collider"] is StaticBody3D:
			hit["from_inside"] = (hit["position"] as Vector3).is_equal_approx(from)
			return hit
		stats["moving"] += 1
		skip.append(hit["rid"])
	return {}


func _name(n: Node) -> String:
	if n == null:
		return "?"
	var parts: Array = []
	var p := n
	while p != null and p != main.world and parts.size() < 4:
		if str(p.name).begins_with("Cell_"):
			break
		parts.push_front(str(p.name))
		p = p.get_parent()
	return "/".join(parts)


## Which square's block a thing was built by (its Cell_x_z root), "square (x, z) block".
func _block_of(n: Node) -> String:
	var p := n
	while p != null and p != main.world:
		var nm := str(p.name)
		if nm.begins_with("Cell_"):
			var bits := nm.split("_")
			var k := Vector2i(int(bits[1]), int(bits[2]))
			var cell = city.cell_at(k)
			return "%s at square (%d, %d)" % [str(cell["block_id"]) if cell != null else "?", k.x, k.y]
		p = p.get_parent()
	return "not a square's (%s)" % (str(n.get_parent().name) if n != null and n.get_parent() != null else "?")


func _take_down(k: Vector2i) -> void:
	var cell = city.cell_at(k)
	if cell == null:
		return
	if cell.has("building"):
		city._drop_build(k)
	elif cell["root"] != null:
		city._unload(k)


func _free_pile() -> void:
	while not city._to_free.is_empty():
		city._free_one()


## The made fault: a 2 m box stood on the road at a lane point, in the square's root (a block's thing).
func _make_fault(pt: Array) -> void:
	var x: float = pt[0]
	var z: float = pt[1]
	var y: float = pt[2] if not is_nan(pt[2]) else city.height(x, z)
	var k := Vector2i(roundi(x / city.cell_size), roundi(z / city.cell_size))
	var cell = city.cell_at(k)
	var root: Node3D = cell["root"] if cell != null and cell["root"] != null else main.world
	fault_body = StaticBody3D.new()
	fault_body.name = "LanesFaultBox"
	fault_body.collision_layer = MASK
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2, 2, 2)
	cs.shape = box
	fault_body.add_child(cs)
	root.add_child(fault_body)
	fault_body.global_position = Vector3(x, y + 0.9, z)
	print("LANES fault: a 2 m box put in %s at (%.1f, %.1f)" % [pt[3], x, z])


func _end() -> void:
	var all: Array = found.values()
	for f: Dictionary in all:
		f["mid"] = (f["mid"] as Vector2) / maxi(1, int(f["n"]))
	all.sort_custom(func(a, b): return int(a["n"]) > int(b["n"]))
	var real: Array = all.filter(func(f): return f["kind"] == "in lane" and float(f["reach"]) >= EDGE)
	var edge: Array = all.filter(func(f): return f["kind"] == "in lane" and float(f["reach"]) < EDGE)
	var low: Array = all.filter(func(f): return f["kind"] != "in lane")
	var shown := 0
	for f: Dictionary in real:
		if shown >= LIST and not list_all:
			break
		shown += 1
		print("LANES in lane: %s of %s, middle (%.1f, %.1f), on %s, %d points, %.2f m over the road, %.1f m or more into the lane" % [f["thing"], f["block"], f["mid"].x, f["mid"].y, f["road"], f["n"], f["low"], f["reach"]])
	# At the edge: one line a road and thing (a way's parapets are the same on every square of it).
	var by_road := {}
	for f: Dictionary in edge:
		var key := "%s on %s" % [f["thing"], str(f["road"])]
		if not by_road.has(key):
			by_road[key] = {"squares": 0, "n": 0, "first": f["mid"], "block": f["block"]}
		by_road[key]["squares"] += 1
		by_road[key]["n"] += int(f["n"])
	shown = 0
	for key in by_road:
		if shown >= LIST and not list_all:
			break
		shown += 1
		var e: Dictionary = by_road[key]
		print("LANES at the edge: %s, %d places (%d points), the first at (%.1f, %.1f) of %s: less than %.1f m into the lane, not failed" % [key, e["squares"], e["n"], e["first"].x, e["first"].y, e["block"], EDGE])
	shown = 0
	for f: Dictionary in low:
		if shown >= LIST and not list_all:
			break
		shown += 1
		print("LANES low over: %s of %s, middle (%.1f, %.1f), on %s, %d points, %.2f m over the road" % [f["thing"], f["block"], f["mid"].x, f["mid"].y, f["road"], f["n"], f["low"]])
	if stats["points"] > 0 and float(stats["no_top"]) / stats["points"] > 0.05:
		print("LANES: FAIL (%d of %d points found no road under them: the check is not asking the roads)" % [stats["no_top"], stats["points"]])
	elif real.is_empty():
		print("LANES: PASS (%d squares, %d lane points, nothing in a lane; %d things at a lane's edge on %d roads and %d low over a lane, listed)" % [stats["squares"], stats["points"], edge.size(), by_road.size(), low.size()])
	else:
		print("LANES: FAIL (%d things in lanes over %d squares; biggest: %s of %s at (%.0f, %.0f); and %d at a lane's edge, %d low over)" % [real.size(), stats["squares"], real[0]["thing"], real[0]["block"], real[0]["mid"].x, real[0]["mid"].y, edge.size(), low.size()])
	get_tree().quit()
