extends RefCounted
## Ways: roads that can lie anywhere on the map, not only along the sides of its squares.
##
## A map file lists them beside "roads" and "main_roads", which go on meaning what they mean:
##     "ways": [
##       { "name": "ring", "kind": "motorway", "run": [[3520.0, 0.0], [3506.6, 296.3], ...],
##         "closed": true, "lanes": 6, "median": 4.0, "speed": 31, "rank": 3 },
##       { "name": "ring_off_12", "kind": "ramp", "run": [...], "lanes": 1, "one_way": true, "speed": 16 } ]
##   run      places in metres, x east and z south. A third number is the height of the road
##            there ([x, z, y]); with two numbers the road lies on the land.
##   closed   the last place joins the first
##   lanes    all of them, both directions together; a lane is 3.5 m
##   median   metres between the two directions (0 if absent)
##   one_way  traffic goes in the order of the places only
##   speed    metres a second; rank: as for "main_roads" (1 if absent)
##   kind     the map's to name; handed to whatever draws the road
##
## Junctions. The city knows a junction by a key (a Vector2i) and asks where it is
## (city.corner_pos). A corner of the squares keeps its key [i, j]. Every other place of a
## run gets a key made here, (its number, ROW), numbered in the order of the file, so every
## machine makes the same ones. Two places within a metre of each other are one junction
## (so two runs meet by giving the same place), and a place within a metre of a corner of
## the squares is that corner. Runs that cross anywhere else do not meet: one goes over
## the other (crossings() lists them, with how far apart in height they are).
##
## The ground. A stretch between two places on the land (either end given with two numbers)
## shapes the land: level from side to side out to LEVEL past the road's edge, a straight
## slope from one place's height to the next, and back to the land's own shape over BLEND.
## Where two roads run side by side (a ramp joining at a shallow angle) the one of higher
## rank keeps its own surface and the other is bent to meet it, so near a meeting a road's
## ground can be a little off its straight slope: draw on city.height(), not on the slope.
## A stretch whose two ends are both given a height is a deck: the land is left alone and
## the road is solid by itself (a bridge; a ramp climbing to one).
##
## What is drawn here is a plain strip, so that a way can be driven the day it is read.
## Whatever draws roads properly asks city.way_strips(cell) and draws its own.

const ROW := 1 << 20        # a made junction's key is (its number, ROW)
const JOIN := 1.0           # places this close are one junction
const LANE := 3.5
const VERGE := 1.0          # the plain strip is this much wider than the lanes, each side
const LEVEL := 3.0          # the land is level this far past the strip's edge...
const BLEND := 8.0          # ...and is its own shape again this much further out
const BUCKET := 10.0
const OUTRANKS := 40.0      # where two ways shape the same ground, each rank counts this many times the one below
const LIFT := 0.08          # the plain strip lies this far above the ground it is drawn on
const STRIP_STEP := 4.0     # ...and follows it in pieces this long
const DECK_THICK := 0.6
const NEAREST := 20.0       # places of a run should be at least this far apart...
const FURTHEST := 150.0     # ...at most this far...
const SHARPEST := 20.0      # ...and bend no more than this many degrees at one place

var city: Node
var list: Array = []                 # each way: {index, name, kind, lanes, median, speed, rank, one_way, closed, width, keys, segs}
var place: Dictionary = {}           # a made key -> where it is (y is NAN until somebody asks: see pos())
var given: Dictionary = {}           # a made key -> the height the map gives the road there
var edges: Dictionary = {}           # a stretch (city._road_key) -> its number in the lists below
var into: Dictionary = {}            # a junction -> the junctions a one-way stretch comes in from (they are not in city.roads[junction])
var seg: Array = []                  # stretch -> PackedFloat32Array [ax, az, bx, bz, height at a, at b (NAN until asked), half the levelled width, 1 if a deck, how much its pull on the land counts]
var seg_keys: Array = []             # stretch -> [key a, key b], in the order of the run
var seg_way := PackedInt32Array()    # stretch -> which way
var seg_at := PackedInt32Array()     # stretch -> which place of its way it starts at
var in_cell: Dictionary = {}         # square -> PackedInt32Array: the stretches whose middle line crosses it
var near: Dictionary = {}            # square -> true: a way may shape the land here
var faults: Array = []               # what is wrong with the map's ways, in words
var _grid: Dictionary = {}           # square -> its stretches by 10 m bucket (made when first asked for)
var _material: StandardMaterial3D


func setup(c: Node, defs) -> void:
	city = c
	if not defs is Array:
		return
	var cs: float = city.cell_size
	var found: Dictionary = {}       # a metre of the map -> the made keys there
	for d in defs:
		if not d is Dictionary or not d.get("run") is Array or d["run"].size() < 2:
			faults.append("a way with no run of two places or more")
			continue
		var lanes := maxi(1, int(d.get("lanes", 2)))
		var median := maxf(0.0, float(d.get("median", 0.0)))
		var w := {
			"index": list.size(), "name": str(d.get("name", "way %d" % list.size())), "kind": str(d.get("kind", "")),
			"lanes": lanes, "median": median, "speed": maxf(1.0, float(d.get("speed", city.map.get("road_speed", 9.0)))),
			"rank": maxi(1, int(d.get("rank", 1))), "one_way": bool(d.get("one_way", false)), "closed": bool(d.get("closed", false)),
			"width": lanes * LANE + median, "keys": [], "segs": PackedInt32Array(),
		}
		var keys: Array = []
		var high: Array = []
		for p in d["run"]:
			if not p is Array or p.size() < 2:
				faults.append("%s: a place that is not [x, z] or [x, z, y]" % w["name"])
				continue
			var key := _key_at(float(p[0]), float(p[1]), found)
			if p.size() >= 3 and key.y == ROW:
				if not given.has(key):
					given[key] = float(p[2])
				elif absf(float(given[key]) - float(p[2])) > 0.05:
					faults.append("%s: its height at (%.1f, %.1f) is %.2f, and another run says %.2f there" % [w["name"], float(p[0]), float(p[1]), float(p[2]), float(given[key])])
			keys.append(key)
			high.append(p.size() >= 3)
		if w["closed"] and keys.size() > 2:
			keys.append(keys[0])
			high.append(high[0])
		w["keys"] = keys
		list.append(w)
		for n in keys.size() - 1:
			var a: Vector2i = keys[n]
			var b: Vector2i = keys[n + 1]
			if a == b:
				faults.append("%s: places %d and %d are within a metre of each other" % [w["name"], n, n + 1])
				continue
			var edge: Vector4i = city._road_key(a, b)
			if edges.has(edge):
				faults.append("%s: the stretch from place %d is already a stretch of %s" % [w["name"], n, list[seg_way[edges[edge]]]["name"]])
				continue
			var pa := flat(a)
			var pb := flat(b)
			var id := seg.size()
			edges[edge] = id
			seg.append(PackedFloat32Array([pa.x, pa.y, pb.x, pb.y, NAN, NAN, w["width"] * 0.5 + VERGE + LEVEL, 1.0 if high[n] and high[n + 1] else 0.0, pow(OUTRANKS, mini(int(w["rank"]), 4) - 1)]))
			seg_keys.append([a, b])
			seg_way.append(w["index"])
			seg_at.append(n)
			w["segs"].append(id)
			_join(a, b, w["one_way"])
			city._ranks[edge] = {"rank": w["rank"], "speed": w["speed"]}
			# Which squares its middle line crosses, and which it may shape the land of.
			var reach: float = seg[id][6] + BLEND
			var lo := Vector2i(roundi((minf(pa.x, pb.x) - reach) / cs), roundi((minf(pa.y, pb.y) - reach) / cs))
			var hi := Vector2i(roundi((maxf(pa.x, pb.x) + reach) / cs), roundi((maxf(pa.y, pb.y) + reach) / cs))
			for j in range(lo.y, hi.y + 1):
				for i in range(lo.x, hi.x + 1):
					var k := Vector2i(i, j)
					near[k] = true
					var cut := _clip(pa, pb, k)
					if cut.x <= cut.y:
						if not in_cell.has(k):
							in_cell[k] = PackedInt32Array()
						in_cell[k].append(id)


# A place's key: the corner of the squares it sits on, a made key that is already there, or a new one.
func _key_at(x: float, z: float, found: Dictionary) -> Vector2i:
	var cs: float = city.cell_size
	var corner := Vector2i(roundi(x / cs + 0.5), roundi(z / cs + 0.5))
	if Vector2(x - (corner.x - 0.5) * cs, z - (corner.y - 0.5) * cs).length() <= JOIN:
		return corner
	var at := Vector2i(floori(x), floori(z))
	for j in range(-1, 2):
		for i in range(-1, 2):
			for key: Vector2i in found.get(at + Vector2i(i, j), []):
				var p: Vector3 = place[key]
				if Vector2(p.x - x, p.z - z).length() <= JOIN:
					return key
	var made := Vector2i(place.size(), ROW)
	place[made] = Vector3(x, NAN, z)
	if not found.has(at):
		found[at] = []
	found[at].append(made)
	return made


func _join(a: Vector2i, b: Vector2i, one_way: bool) -> void:
	for key in [a, b]:
		if not city.roads.has(key):
			city.roads[key] = []
	if not city.roads[a].has(b):
		city.roads[a].append(b)
	if not one_way:
		if not city.roads[b].has(a):
			city.roads[b].append(a)
	elif not city.roads[b].has(a):
		if not into.has(b):
			into[b] = []
		if not into[b].has(a):
			into[b].append(a)


## Where a junction is, flat: x east, z south. Any key, made or a corner of the squares.
func flat(key: Vector2i) -> Vector2:
	if key.y == ROW:
		var p: Vector3 = place[key]
		return Vector2(p.x, p.z)
	return Vector2((key.x - 0.5) * city.cell_size, (key.y - 0.5) * city.cell_size)


## Where a made junction is, with its height: what the map gives, or the land's own there.
func pos(key: Vector2i) -> Vector3:
	var p: Vector3 = place[key]
	if is_nan(p.y):
		p.y = float(given[key]) if given.has(key) else city.base_height(p.x, p.z)
		place[key] = p
	return p


## Is the road between two junctions a stretch of a way?
func has(a: Vector2i, b: Vector2i) -> bool:
	return edges.has(city._road_key(a, b))


## The way a stretch belongs to (its entry in `list`), or null.
func way_of(a: Vector2i, b: Vector2i):
	var id: int = edges.get(city._road_key(a, b), -1)
	return list[seg_way[id]] if id >= 0 else null


## How long a stretch is, on the flat.
func length(a: Vector2i, b: Vector2i) -> float:
	return flat(a).distance_to(flat(b))


# --- what traffic needs ---

## How many lanes a way has in each direction it may be driven (all of them if one way).
static func lanes_each_way(w: Dictionary) -> int:
	return int(w["lanes"]) if w["one_way"] else maxi(1, int(w["lanes"]) / 2)


## How far right of a way's middle line the middle of a lane is, for traffic going along
## it (in the order of its run, or against it on a two-way road: it is always the right of
## the driver's own direction). Lane 0 is the kerb lane, the right-hand one; a lane past
## the last is the last. On a two-way road the median and the oncoming lanes are to the left.
static func lane_offset(w: Dictionary, lane: int) -> float:
	var each := lanes_each_way(w)
	var n := clampi(lane, 0, each - 1)
	if w["one_way"]:
		return each * LANE * 0.5 - LANE * (n + 0.5)
	return float(w["median"]) * 0.5 + LANE * (each - n - 0.5)


## How high the road is at a place along the stretch between two junctions: a deck's own
## height (it stands clear of the land, so the land says nothing about it), and the land's
## anywhere else (which the way has already shaped to the road).
func height_on(a: Vector2i, b: Vector2i, x: float, z: float) -> float:
	var id: int = edges.get(city._road_key(a, b), -1)
	if id < 0 or seg[id][7] < 0.5:
		return city.height(x, z)
	var s := _ready_seg(id)
	var d := Vector2(s[2] - s[0], s[3] - s[1])
	var t := clampf((Vector2(x - s[0], z - s[1])).dot(d) / maxf(d.length_squared(), 0.001), 0.0, 1.0)
	return lerpf(s[4], s[5], t)


## Is the stretch between two junctions a deck?
func is_deck(a: Vector2i, b: Vector2i) -> bool:
	var id: int = edges.get(city._road_key(a, b), -1)
	return id >= 0 and seg[id][7] > 0.5


## How wide the widest road into a junction is, half of it: traffic waits this far out
## (plus a little) and counts as in the junction this near its middle. 0 for no way.
func half_width_at(j: Vector2i) -> float:
	var most := 0.0
	for n: Vector2i in city.arms(j):
		var id: int = edges.get(city._road_key(j, n), -1)
		if id >= 0:
			most = maxf(most, float(list[seg_way[id]]["width"]) * 0.5)
	return most


# A stretch with its two heights worked out.
func _ready_seg(id: int) -> PackedFloat32Array:
	var s: PackedFloat32Array = seg[id]
	if is_nan(s[4]):
		s[4] = city.corner_pos(seg_keys[id][0]).y
		s[5] = city.corner_pos(seg_keys[id][1]).y
		seg[id] = s
	return s


# The part of the line from a to b that lies in a square, as (from, to) along it, 0 to 1;
# from is greater than to if none of it does.
func _clip(a: Vector2, b: Vector2, k: Vector2i) -> Vector2:
	var cs: float = city.cell_size
	var t0 := 0.0
	var t1 := 1.0
	var d := b - a
	for side in 4:
		var p: float = [-d.x, d.x, -d.y, d.y][side]
		var q: float = [a.x - (k.x - 0.5) * cs, (k.x + 0.5) * cs - a.x, a.y - (k.y - 0.5) * cs, (k.y + 0.5) * cs - a.y][side]
		if absf(p) < 0.000001:
			if q < 0.0:
				return Vector2(1.0, 0.0)
		elif p < 0.0:
			t0 = maxf(t0, q / p)
		else:
			t1 = minf(t1, q / p)
	return Vector2(t0, t1)


# --- the land under a way ---

## The land at a place, as the ways near it shape it. `land` is what it would be without them.
func shaped(k: Vector2i, x: float, z: float, land: float) -> float:
	var g = _grid.get(k)
	if g == null:
		g = _make_grid(k)
	if g.is_empty():
		return land
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var here: PackedInt32Array = g[clampi(int((z - (k.y - 0.5) * cs) / BUCKET), 0, n - 1) * n + clampi(int((x - (k.x - 0.5) * cs) / BUCKET), 0, n - 1)]
	if here.is_empty():
		return land
	# Like the level patch under a building: each stretch pulls the land to its own slope,
	# wholly under the road, less and less out to BLEND; between two the nearer wins.
	var pull := 0.0
	var level := 0.0
	var most := 0.0
	for id in here:
		var s: PackedFloat32Array = seg[id]
		var dx := s[2] - s[0]
		var dz := s[3] - s[1]
		var far2 := dx * dx + dz * dz
		var along := ((x - s[0]) * dx + (z - s[1]) * dz) / far2
		var t := clampf(along, 0.0, 1.0)
		var ox := x - s[0] - dx * t
		var oz := z - s[1] - dz * t
		var away := sqrt(ox * ox + oz * oz) - s[6]
		if away >= BLEND:
			continue
		away = maxf(away, 0.0)
		var f := 1.0 - smoothstep(0.0, BLEND, away)
		# Past its own end a stretch still holds the ground level (a round end), but says
		# less and less about how high: the next stretch of the road knows that better.
		var w := s[8] * f / maxf(away, 0.01) / (1.0 + 4.0 * (along - t) * (along - t) * far2)
		pull += w
		level += w * lerpf(s[4], s[5], t)
		most = maxf(most, f)
	if pull == 0.0:
		return land
	return lerpf(land, level / pull, most)


func _make_grid(k: Vector2i) -> Array:
	_grid[k] = []                    # (so that asking for a height while this is made finds no way here, and does not come back in)
	var ids: Dictionary = {}
	for j in range(-1, 2):
		for i in range(-1, 2):
			for id in in_cell.get(k + Vector2i(i, j), PackedInt32Array()):
				if seg[id][7] < 0.5:
					ids[id] = true
	if ids.is_empty():
		return _grid[k]
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var out: Array = []
	var any := false
	for id in ids:
		_ready_seg(id)
	for j in n:
		for i in n:
			var mid := Vector2((k.x - 0.5) * cs + (i + 0.5) * BUCKET, (k.y - 0.5) * cs + (j + 0.5) * BUCKET)
			var here := PackedInt32Array()
			for id in ids:
				var s: PackedFloat32Array = seg[id]
				var a := Vector2(s[0], s[1])
				var d := Vector2(s[2], s[3]) - a
				var t := clampf((mid - a).dot(d) / d.length_squared(), 0.0, 1.0)
				if mid.distance_to(a + d * t) < s[6] + BLEND + BUCKET * 0.75:
					here.append(id)
					any = true
			out.append(here)
	_grid[k] = out if any else []
	return _grid[k]


# --- what a way looks like in one square ---

## The pieces of ways whose middle line lies in a square, for whatever draws roads. Each:
##   way, name, kind, lanes, median, one_way, speed, rank   the way's own
##   width     of the lanes and the median together, in metres
##   deck      true: it stands clear of the land and is solid by itself
##   line      the middle line of the piece, two places in the world, with the road's height
##   across    for each of them, which way is across the road, to the right of the run. Its
##             length is 1 except at a bend, where it is a little more, so that
##             place +/- across * width / 2 is the road's edge and pieces meet with no gap
##   ends, t   the two junctions of the stretch it is a piece of, and how far along it the piece runs
## A stretch that crosses three squares is three pieces, one in each, cut at the edges.
func strips(k: Vector2i) -> Array:
	var out: Array = []
	for id in in_cell.get(k, PackedInt32Array()):
		var s := _ready_seg(id)
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var cut := _clip(a, b, k)
		if cut.y - cut.x < 0.000001:
			continue
		var mid := a.lerp(b, (cut.x + cut.y) * 0.5)
		if Vector2i(roundi(mid.x / city.cell_size), roundi(mid.y / city.cell_size)) != k:
			continue                 # (it runs along the edge: the square next door has it)
		var w: Dictionary = list[seg_way[id]]
		var line := PackedVector3Array()
		var across := PackedVector3Array()
		for t in [cut.x, cut.y]:
			var p := a.lerp(b, t)
			line.append(Vector3(p.x, lerpf(s[4], s[5], t), p.y))
			across.append(_across(id, t))
		out.append({
			"way": w["index"], "name": w["name"], "kind": w["kind"], "lanes": w["lanes"], "median": w["median"], "one_way": w["one_way"],
			"speed": w["speed"], "rank": w["rank"], "width": w["width"], "deck": s[7] > 0.5, "line": line, "across": across,
			"ends": seg_keys[id], "t": [cut.x, cut.y],
		})
	return out


# Which way is across a stretch, to the right of its run: square to it along its length,
# and at an end where its way carries on, half way between the two stretches.
func _across(id: int, t: float) -> Vector3:
	var own := _right(id)
	if t > 0.000001 and t < 0.999999:
		return own
	var w: Dictionary = list[seg_way[id]]
	var keys: Array = w["keys"]
	var at: int = seg_at[id] + (0 if t < 0.5 else 1)
	var other := -1                  # the stretch of the same way on the other side of this place
	var steps := keys.size() - 1
	var n: int = at - 1 if t < 0.5 else at
	if w["closed"]:
		n = posmod(n, steps)
	if n >= 0 and n < steps:
		other = edges.get(city._road_key(keys[n], keys[n + 1]), -1)
	if other < 0 or other == id or seg_way[other] != seg_way[id]:
		return own
	var both := own + _right(other)
	if both.length() < 0.2:
		return own                   # (it doubles back on itself)
	both = both.normalized()
	return both / maxf(0.5, both.dot(own))


func _right(id: int) -> Vector3:
	var s: PackedFloat32Array = seg[id]
	return Vector3(-(s[3] - s[1]), 0.0, s[2] - s[0]).normalized()


## The plain strips of one square, and its decks made solid: under the square's own node.
func build(k: Vector2i, root: Node3D) -> void:
	var pieces := strips(k)
	if pieces.is_empty():
		return
	if _material == null:
		_material = StandardMaterial3D.new()
		_material.albedo_color = Color(str(city.map.get("way_color", city.map.get("road_color", "#3a3a3d"))))
		_material.roughness = 0.95
	var off: Vector3 = root.position
	var verts := PackedVector3Array()
	var decks: StaticBody3D = null
	for p: Dictionary in pieces:
		var line: PackedVector3Array = p["line"]
		var across: PackedVector3Array = p["across"]
		var half: float = float(p["width"]) * 0.5 + VERGE
		if p["deck"]:
			# A slab, solid: its top is the road.
			var corners := PackedVector3Array()
			for n in 2:
				for side in [-1.0, 1.0]:
					corners.append(line[n] + across[n] * half * side - off)
			var under := Vector3.DOWN * DECK_THICK
			_quad(verts, corners[0], corners[1], corners[2], corners[3])
			_quad(verts, corners[1] + under, corners[0] + under, corners[3] + under, corners[2] + under)
			_quad(verts, corners[0] + under, corners[0], corners[2] + under, corners[2])
			_quad(verts, corners[1], corners[1] + under, corners[3], corners[3] + under)
			if decks == null:
				decks = StaticBody3D.new()
				decks.name = "WayDecks"
				root.add_child(decks)
			var shape := ConvexPolygonShape3D.new()
			var points := PackedVector3Array()
			for c in corners:
				points.append(c)
				points.append(c + under)
			shape.points = points
			var cs := CollisionShape3D.new()
			cs.shape = shape
			decks.add_child(cs)
			continue
		# On the land: a strip that follows the ground, a little above it.
		var steps := maxi(1, ceili(line[0].distance_to(line[1]) / STRIP_STEP))
		var before_l := Vector3.ZERO
		var before_r := Vector3.ZERO
		for n in steps + 1:
			var t := float(n) / steps
			var mid := line[0].lerp(line[1], t)
			var side := across[0].lerp(across[1], t) * half
			var l := mid - side
			var r := mid + side
			var y: float = maxf(city.height(mid.x, mid.z), maxf(city.height(l.x, l.z), city.height(r.x, r.z))) + LIFT
			l = Vector3(l.x, y, l.z) - off
			r = Vector3(r.x, y, r.z) - off
			if n > 0:
				_quad(verts, before_l, before_r, l, r)
			before_l = l
			before_r = r
	var normals := PackedVector3Array()
	normals.resize(verts.size())
	for n in range(0, verts.size(), 3):
		var up := (verts[n + 2] - verts[n]).cross(verts[n + 1] - verts[n]).normalized()
		normals[n] = up
		normals[n + 1] = up
		normals[n + 2] = up
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.name = "Ways"
	mi.mesh = mesh
	mi.material_override = _material
	root.add_child(mi)


# Two triangles: left and right at one end, left and right at the other, facing up when the run goes away from you.
func _quad(verts: PackedVector3Array, l0: Vector3, r0: Vector3, l1: Vector3, r1: Vector3) -> void:
	verts.append_array(PackedVector3Array([l0, r1, r0, l0, l1, r1]))


# --- looking the map's ways over ---

## Every place where two stretches cross without meeting: {"at", "ways": [name, name],
## "gap": how far apart in height the two roads are there}. One should be a bridge.
func crossings() -> Array:
	var out: Array = []
	var seen: Dictionary = {}
	for k: Vector2i in in_cell:
		var here: PackedInt32Array = in_cell[k]
		for i in here.size():
			for j in range(i + 1, here.size()):
				var p: int = here[i]
				var q: int = here[j]
				var pair := Vector2i(mini(p, q), maxi(p, q))
				if seen.has(pair):
					continue
				seen[pair] = true
				if seg_keys[p].has(seg_keys[q][0]) or seg_keys[p].has(seg_keys[q][1]):
					continue
				var a := Vector2(seg[p][0], seg[p][1])
				var b := Vector2(seg[p][2], seg[p][3])
				var c := Vector2(seg[q][0], seg[q][1])
				var d := Vector2(seg[q][2], seg[q][3])
				var den := (b - a).cross(d - c)
				if absf(den) < 0.000001:
					continue
				var t := (c - a).cross(d - c) / den
				var u := (c - a).cross(b - a) / den
				if t < 0.0 or t > 1.0 or u < 0.0 or u > 1.0:
					continue
				var sp := _ready_seg(p)
				var sq := _ready_seg(q)
				var at := a.lerp(b, t)
				var yp := lerpf(sp[4], sp[5], t)
				var yq := lerpf(sq[4], sq[5], u)
				var names: Array = [list[seg_way[p]]["name"], list[seg_way[q]]["name"]]
				var said := false            # (a road crossed exactly at one of its places crosses two of its stretches: that is one crossing)
				for prior: Dictionary in out:
					if prior["ways"] == names and Vector2(prior["at"].x - at.x, prior["at"].z - at.y).length() <= JOIN:
						said = true
				if not said:
					out.append({"at": Vector3(at.x, maxf(yp, yq), at.y), "ways": names, "gap": absf(yp - yq)})
	return out


## The map's ways in numbers: how many, how many places and junctions, and how many
## stretches are shorter, longer or more sharply bent than the form asks for.
func report() -> Dictionary:
	var out := {"ways": list.size(), "stretches": seg.size(), "made": place.size(), "corners": 0, "meetings": 0, "short": 0, "long": 0, "sharp": 0, "decks": 0, "faults": faults.size()}
	var keys: Dictionary = {}
	for id in seg.size():
		for key: Vector2i in seg_keys[id]:
			keys[key] = true
		var far := Vector2(seg[id][0], seg[id][1]).distance_to(Vector2(seg[id][2], seg[id][3]))
		if far < NEAREST - 0.5:
			out["short"] += 1
		if far > FURTHEST + 0.5:
			out["long"] += 1
		if seg[id][7] > 0.5:
			out["decks"] += 1
	for key: Vector2i in keys:
		if key.y != ROW:
			out["corners"] += 1
		if city.arms(key).size() >= 3:
			out["meetings"] += 1
	for w: Dictionary in list:
		var segs: PackedInt32Array = w["segs"]
		for n in segs.size():
			if n == 0 and not w["closed"]:
				continue
			var before: int = segs[posmod(n - 1, segs.size())]
			if seg_keys[before][1] == seg_keys[segs[n]][0] and rad_to_deg(_right(before).angle_to(_right(segs[n]))) > SHARPEST + 0.5:
				out["sharp"] += 1
	return out
