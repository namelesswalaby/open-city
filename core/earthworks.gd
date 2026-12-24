extends RefCounted
## Earthworks: the land cut, filled or set to a level over an area (Windows 84, Part 1; the
## Mac's half, Iteration 239). The map's record, beside "heights" and "waters":
##
##     "earthworks": [
##       { "name": "stanehollow_quarry", "face": 3.0, "bare": true,
##         "color": "#8b8780", "face_color": "#77736b",
##         "levels": [ { "y": 58.0, "how": "cut", "line": [[x, z], ...] }, ... ],
##         "ramps":  [ { "width": 10.0, "run": [[x, z, y], [x, z, y], ...] } ] } ]
##
## name        what logs and checks call it
## face        metres over which a level's edge goes from the land to its own height (default 3)
## bare        inside the first level's line: no roll, and no field, hedge, wood or tree by rule
## color       the ground's colour of a square whose middle is inside the first line ("" none)
## face_color  for where the ground is steeper than 50 degrees (read and kept; not drawn yet)
## levels      in the order written; "how" is "cut", "fill" or "set"; "line" is closed (the last
##             place is not the first again), 3 places or more
## ramps       "width" metres across; "run" places [x, z, y], straight between them
##
## The rules (the design's 1 to 7):
## 1. Start from the land as made today, a block's patches and roll included.
## 2. Each level in order: d is how far inside its line a point is, t = smoothstep(0, face, d)
##    (0 outside); "cut": h = lerp(h, min(h, y), t); "fill": lerp(h, max(h, y), t); "set":
##    lerp(h, y, t).
## 3. Lines may touch: where two run together their faces add up into one.
## 4. Each ramp after the levels: within half its width of its run the land is the run's own
##    height; back at rule 2's height 2 m (RAMP_BLEND) further out.
## 5. Ways go last (core/square.gd hands the shaped land to core/ways.gd as before).
## 6. `bare`, above: its share (bare_t) is taken before any level, every bare earthwork's at once.
## 7. Plain arithmetic on the map's numbers: every machine makes the same land.
##
## shape_from() is static and reads only what it is handed, so a heights job on another thread
## calls it with a copy (shape_copy), as Ways.shape_from is called.

const RAMP_BLEND := 2.0
const TILES := 25           # a square's plan splits it into TILES x TILES tiles, each answered at once where no edge comes within `face` of it
const HOWS := {"cut": 0, "fill": 1, "set": 2}

var list: Array = []        # the records, read: {name, face, bare, color, face_color, levels: [{y, how, line, lo, hi}], ramps: [{half, run, lo, hi}]}
var faults: Array = []
var touch: Dictionary = {}  # Vector2i square -> true: some earthwork reaches into it
var _edges: Dictionary = {} # Vector2i square -> {a level's step in the whole list: the edges of its line that come near the square}: part_of()
var _plans: Dictionary = {} # Vector2i square -> its plan (plan()), made when first asked
var cs := 100.0
var break_flat := false     # --earth-break=flat: the levels and ramps are read and left out (tools/earth.gd must FAIL)
var break_wide := false     # --earth-break=wide: every face 20 m (tools/earth.gd's E3 must FAIL)
## The lowest the land of rule 1 can be anywhere in square k (its corners less its roll), or -INF
## when it cannot be said (a level block, a building's patch): set by the city (core/square.gd).
var lowest: Callable = func(_k: Vector2i) -> float: return -INF


func setup(records, cell_size: float) -> void:
	cs = cell_size
	list.clear()
	faults.clear()
	touch.clear()
	_edges.clear()
	_plans.clear()
	if not records is Array:
		if records != null:
			faults.append("earthworks is not a list")
		return
	for r in records:
		if not r is Dictionary:
			faults.append("an earthwork is not a record")
			continue
		var e := {"name": str(r.get("name", "earthwork %d" % list.size())), "face": maxf(float(r.get("face", 3.0)), 0.1),
			"bare": bool(r.get("bare", false)), "color": str(r.get("color", "")), "face_color": str(r.get("face_color", "")),
			"levels": [], "ramps": []}
		if break_wide:
			e["face"] = 20.0
		for l in r.get("levels", []):
			var line := PackedVector2Array()
			for p in l.get("line", []):
				if p is Array and p.size() >= 2:
					line.append(Vector2(float(p[0]), float(p[1])))
			var how := str(l.get("how", "cut"))
			if line.size() < 3 or not HOWS.has(how) or not l.has("y"):
				faults.append("%s: a level needs a line of 3 places or more, a y, and how cut, fill or set" % e["name"])
				continue
			var lo := line[0]
			var hi := line[0]
			for p in line:
				lo = lo.min(p)
				hi = hi.max(p)
			e["levels"].append({"y": float(l["y"]), "how": int(HOWS[how]), "line": line, "lo": lo, "hi": hi})
		for rp in r.get("ramps", []):
			var run := PackedVector3Array()
			for p in rp.get("run", []):
				if p is Array and p.size() >= 3:
					run.append(Vector3(float(p[0]), float(p[2]), float(p[1])))     # (x, y, z)
			if run.size() < 2:
				faults.append("%s: a ramp needs a run of 2 places [x, z, y] or more" % e["name"])
				continue
			var lo := Vector2(run[0].x, run[0].z)
			var hi := lo
			for p in run:
				lo = lo.min(Vector2(p.x, p.z))
				hi = hi.max(Vector2(p.x, p.z))
			e["ramps"].append({"half": maxf(float(rp.get("width", 8.0)), 1.0) * 0.5, "run": run, "lo": lo, "hi": hi})
		if (e["levels"] as Array).is_empty():
			faults.append("%s: no level" % e["name"])
			continue
		list.append(e)
		var reach: float = e["face"] + RAMP_BLEND + 1.0
		var boxes: Array = []
		for l: Dictionary in e["levels"]:
			boxes.append([l["lo"], l["hi"]])
		for rp: Dictionary in e["ramps"]:
			boxes.append([rp["lo"] - Vector2.ONE * (rp["half"] + RAMP_BLEND), rp["hi"] + Vector2.ONE * (rp["half"] + RAMP_BLEND)])
		for b in boxes:
			for j in range(roundi((b[0].y - reach) / cs), roundi((b[1].y + reach) / cs) + 1):
				for i in range(roundi((b[0].x - reach) / cs), roundi((b[1].x + reach) / cs) + 1):
					touch[Vector2i(i, j)] = true
	_sort_edges()


## Each level's edges by the squares they come near (within the level's face): part_of() asks a square's
## own, not the whole line, which on a river or a lake is hundreds of places long.
func _sort_edges() -> void:
	var at := 0
	for e: Dictionary in list:
		var reach: float = e["face"] + 0.05
		for l: Dictionary in e["levels"]:
			var line: PackedVector2Array = l["line"]
			var a := line[line.size() - 1]
			for n in line.size():
				var b := line[n]
				var lo := (a.min(b) - Vector2.ONE * reach) / cs
				var hi := (a.max(b) + Vector2.ONE * reach) / cs
				for j in range(roundi(lo.y), roundi(hi.y) + 1):
					for i in range(roundi(lo.x), roundi(hi.x) + 1):
						var here: Dictionary = _edges.get_or_add(Vector2i(i, j), {})
						if not here.has(at):
							here[at] = PackedVector2Array()
						here[at].append(a)
						here[at].append(b)
				a = b
			at += 1


## What of the earthworks reaches square k, for the stamp of a kept square (core/baked.gd): every number
## plan(k) is made from, and nothing of what lies elsewhere. So a dig is felt by the squares it comes to,
## and a line drawn further along at its other end is not. Each level: is it the first (rule 6), its how,
## its height, the edges near the square, and whether the square's middle is inside the line (with the
## edges, that settles the side of every place in it). [] where no earthwork comes.
func part_of(k: Vector2i) -> Array:
	var out: Array = []
	if not touch.has(k) or break_flat:
		return out
	var here: Dictionary = _edges.get(k, {})
	var mid := Vector2(k) * cs
	var rect := Rect2(mid - Vector2.ONE * (cs * 0.5 + 0.01), Vector2.ONE * (cs + 0.02))
	var at := 0
	for e: Dictionary in list:
		var rows: Array = []
		for n in (e["levels"] as Array).size():
			var l: Dictionary = e["levels"][n]
			var near = here.get(at)
			var in_box: bool = mid.x >= l["lo"].x and mid.x <= l["hi"].x and mid.y >= l["lo"].y and mid.y <= l["hi"].y
			var within := in_box and inside(l["line"], mid)
			if near != null or within:
				rows.append([n == 0, l["how"], l["y"], within, near])
			at += 1
		for rp: Dictionary in e["ramps"]:
			var run: PackedVector3Array = rp["run"]
			var grown := rect.grow(rp["half"] + RAMP_BLEND)
			for i in run.size() - 1:
				var a := Vector2(run[i].x, run[i].z)
				var b := Vector2(run[i + 1].x, run[i + 1].z)
				if grown.intersects(Rect2(a.min(b), a.max(b) - a.min(b)).grow(0.01)):
					rows.append(["ramp", rp["half"], run[i], run[i + 1]])
		if not rows.is_empty():
			out.append([e["name"], e["face"], e["bare"], e["color"], e["face_color"], rows])
	return out


## Can an earthwork take the land in `rect` under `level`? Some cut or set lower than it whose line's box meets the
## rect, or a ramp that goes lower whose reach does. A quick test from the boxes alone (core/city.gd _far_cut_points).
func may_go_under(rect: Rect2, level: float) -> bool:
	for e: Dictionary in list:
		for l: Dictionary in e["levels"]:
			if int(l["how"]) != HOWS["fill"] and float(l["y"]) < level and rect.intersects(Rect2(l["lo"], l["hi"] - l["lo"]), true):
				return true
		for rp: Dictionary in e["ramps"]:
			var low := INF
			for p: Vector3 in rp["run"]:
				low = minf(low, p.y)
			var grow: float = rp["half"] + RAMP_BLEND
			if low < level and rect.intersects(Rect2(rp["lo"], rp["hi"] - rp["lo"]).grow(grow), true):
				return true
	return false


## How far inside a closed line a point is: positive inside, negative outside (metres).
static func depth_in(line: PackedVector2Array, p: Vector2) -> float:
	var best := INF
	var n := line.size()
	for i in n:
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % n])))
	var d := sqrt(best)
	return d if inside(line, p) else -d


## Square k's plan: [any bare (bool), [[bare, first level's step, level steps, ramp steps, the
## first level's place in the steps or -1], ...]], only what reaches the square. A level's step:
## [how, y, face, line, near edges, whole, tiles, tiles' near edges, the square's corner, a
## tile's size, tiles' sides, tiles' own edges]: whole is t for the whole square, or -1; each tile's the
## same for the tile, its near edges the edges within `face` of it; its side is 1 when its middle is inside
## the line, its own edges the near ones that come into it. A ramp's: [half, run, near segment indices].
func plan(k: Vector2i) -> Array:
	var got = _plans.get(k)
	if got != null:
		return got
	var out: Array = [false, [], PackedFloat32Array(), Vector2.ZERO, cs / TILES]
	if touch.has(k) and not break_flat:
		var lo := Vector2((k.x - 0.5) * cs - 0.01, (k.y - 0.5) * cs - 0.01)
		var hi := Vector2((k.x + 0.5) * cs + 0.01, (k.y + 0.5) * cs + 0.01)
		var rect := Rect2(lo, hi - lo)
		for e: Dictionary in list:
			var face: float = e["face"]
			var steps: Array = []
			var first = null
			var first_at := -1
			for l: Dictionary in e["levels"]:
				var step := _level_step(l, face, rect)
				if first == null:
					first = step
					if step[5] != 0.0:
						first_at = 0
				if step[5] != 0.0:
					steps.append(step)
			var ramps: Array = []
			for rp: Dictionary in e["ramps"]:
				var segs := PackedInt32Array()
				var run: PackedVector3Array = rp["run"]
				var grown := rect.grow(rp["half"] + RAMP_BLEND)
				for i in run.size() - 1:
					var a := Vector2(run[i].x, run[i].z)
					var b := Vector2(run[i + 1].x, run[i + 1].z)
					if grown.intersects(Rect2(a.min(b), (a.max(b) - a.min(b))).grow(0.01)):
						segs.append(i)
				if not segs.is_empty():
					ramps.append([rp["half"], run, segs])
			var bare: bool = e["bare"] and first[5] != 0.0
			if steps.is_empty() and ramps.is_empty() and not bare:
				continue
			out[0] = out[0] or bare
			out[1].append([bare, first, steps, ramps, first_at])
		if not (out[1] as Array).is_empty():
			out[3] = lo
			out[2] = _fast_tiles(out[1], rect, float(lowest.call(k)))
	_plans[k] = out
	return out


## Each tile's answer where every point of it gets the same whatever the land below: INF where
## no earthwork changes anything in it (every line wholly outside, no ramp near); a height where
## every level is wholly in or out of it, no ramp is near, and the land (never under `low`) is
## above each cut it is wholly inside. NAN where the points must be worked out.
static func _fast_tiles(entries: Array, rect: Rect2, low: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(TILES * TILES)
	var size := rect.size.x / TILES
	for j in TILES:
		for i in TILES:
			var at := j * TILES + i
			var tile := Rect2(rect.position + Vector2(i, j) * size, Vector2(size, size))
			var known := false
			var touched := false
			var v := 0.0
			var ok := true
			for e: Array in entries:
				if e[0]:
					var first: Array = e[1]
					var tf: float = first[5] if first[5] >= 0.0 else (first[6] as PackedFloat32Array)[at]
					if tf != 0.0:
						touched = true
						if tf != 1.0:
							ok = false
				for step: Array in e[2]:
					var t: float = step[5] if step[5] >= 0.0 else (step[6] as PackedFloat32Array)[at]
					if t == 0.0:
						continue
					touched = true
					if t != 1.0:
						ok = false
						break
					var y: float = step[1]
					match int(step[0]):
						0:
							if known:
								v = minf(v, y)
							elif low >= y:
								known = true
								v = y
							else:
								ok = false
						1:
							if known:
								v = maxf(v, y)
							else:
								ok = false
						_:
							known = true
							v = y
					if not ok:
						break
				for r: Array in e[3]:
					var run: PackedVector3Array = r[1]
					var grown := tile.grow(float(r[0]) + RAMP_BLEND + 0.01)
					for n: int in r[2]:
						if _segment_meets(Vector2(run[n].x, run[n].z), Vector2(run[n + 1].x, run[n + 1].z), grown):
							touched = true
							ok = false
				if not ok:
					break
			if not touched:
				out[at] = INF
			elif ok and known:
				out[at] = v
			else:
				out[at] = NAN
	return out


## The height at (x, z) from its square's plan when its tile has one (_fast_tiles), INF where
## the earthworks leave the land as it is there, or NAN.
static func fast_at(p_plan: Array, x: float, z: float) -> float:
	var fast: PackedFloat32Array = p_plan[2]
	if fast.is_empty():
		return NAN
	var corner: Vector2 = p_plan[3]
	var size: float = p_plan[4]
	return fast[clampi(int((z - corner.y) / size), 0, TILES - 1) * TILES + clampi(int((x - corner.x) / size), 0, TILES - 1)]


## A copy of square k's plan for a job on another thread.
func shape_copy(k: Vector2i) -> Array:
	return plan(k).duplicate(true)


static func _level_step(l: Dictionary, face: float, rect: Rect2) -> Array:
	var line: PackedVector2Array = l["line"]
	var near := PackedVector2Array()
	var n := line.size()
	var grown := rect.grow(face)
	for i in n:
		var a := line[i]
		var b := line[(i + 1) % n]
		if grown.intersects(Rect2(a.min(b), a.max(b) - a.min(b)).grow(0.01)):
			near.append(a)
			near.append(b)
	var whole := -1.0
	var tiles := PackedFloat32Array()
	var tile_near: Array = []
	var sides := PackedByteArray()
	var tile_own: Array = []
	var size := rect.size.x / TILES
	if near.is_empty():           # no edge within face of the square: all of it inside (1) or outside (0)
		whole = 1.0 if inside(line, rect.get_center()) else 0.0
	else:
		tiles.resize(TILES * TILES)
		sides.resize(TILES * TILES)
		# (the edges sorted out by row and then by column before one is asked of a tile: a plan is made on the main
		# thread, and where many lines come near a square, as in the gorge, this is most of its cost)
		var m := near.size() >> 1
		var x_lo := PackedFloat64Array()
		var x_hi := PackedFloat64Array()
		var z_lo := PackedFloat64Array()
		var z_hi := PackedFloat64Array()
		for e in m:
			var a := near[e * 2]
			var b := near[e * 2 + 1]
			x_lo.append(minf(a.x, b.x))
			x_hi.append(maxf(a.x, b.x))
			z_lo.append(minf(a.y, b.y))
			z_hi.append(maxf(a.y, b.y))
		var off := face + 0.02
		for j in TILES:
			var mz := rect.position.y + (j + 0.5) * size
			var across := PackedFloat64Array()
			var met := PackedVector2Array()              # (the edge of each)
			var last := line[n - 1]
			for b in line:
				if (last.y > mz) != (b.y > mz):
					across.append(last.x + (mz - last.y) * (b.x - last.x) / (b.y - last.y))
					met.append(last)
					met.append(b)
				last = b
			var z0 := rect.position.y + j * size
			var row := PackedInt32Array()
			for e in m:
				if z_hi[e] >= z0 - off and z_lo[e] <= z0 + size + off:
					row.append(e)
			for i in TILES:
				var x0 := rect.position.x + i * size
				var tile := Rect2(rect.position + Vector2(i, j) * size, Vector2(size, size))
				var grown_tile := tile.grow(face + 0.01)
				var own_tile := tile.grow(0.01)
				var mine := PackedVector2Array()
				var own := PackedVector2Array()
				for e in row:
					if x_hi[e] < x0 - off or x_lo[e] > x0 + size + off:
						continue
					var a := near[e * 2]
					var b := near[e * 2 + 1]
					if _segment_meets(a, b, grown_tile):
						mine.append(a)
						mine.append(b)
						if x_hi[e] >= x0 - 0.02 and x_lo[e] <= x0 + size + 0.02 and _segment_meets(a, b, own_tile):
							own.append(a)
							own.append(b)
				tile_near.append(mine)
				tile_own.append(own)
				var past := 0
				var mx := rect.position.x + (i + 0.5) * size
				for c in across.size():
					if absf(across[c] - mx) > 1e-6:
						past += int(across[c] > mx)
					else:        # (an edge through the middle itself: the side _t() will take it for)
						past += int(_left_of(met[c * 2], met[c * 2 + 1], mx, mz) == (met[c * 2 + 1].y > met[c * 2].y))
				sides[j * TILES + i] = past & 1
				# (no edge in the tile: all of it is on its middle's side, and outside nothing is to be worked out)
				tiles[j * TILES + i] = -1.0 if not own.is_empty() or (past & 1 == 1 and not mine.is_empty()) else float(past & 1)
	return [l["how"], l["y"], face, line, near, whole, tiles, tile_near, rect.position, size, sides, tile_own]


## Where a closed line crosses the level z: the x of each crossing. An edge has its lower end and not its upper one, so
## a corner exactly at z is crossed once or not at all. (Not Geometry2D.is_point_in_polygon, which is wrong at the odd
## place: one such answer left a corner of the ground at the height of the land before the cut, or cut dry land to the bed.)
static func crossings(line: PackedVector2Array, z: float) -> PackedFloat64Array:
	var out := PackedFloat64Array()
	var a := line[line.size() - 1]
	for b in line:
		if (a.y > z) != (b.y > z):
			out.append(a.x + (z - a.y) * (b.x - a.x) / (b.y - a.y))
		a = b
	return out


## Is p inside a closed line? (The whole line is gone through, some 30 microseconds for 500 places: not for every
## place of the ground; _t() asks its tile.)
static func inside(line: PackedVector2Array, p: Vector2) -> bool:
	var past := 0
	for x in crossings(line, p.y):
		past += int(x > p.x)
	return past & 1 == 1


## Does a segment come into a rectangle (or within it)? Clipped against it, Liang-Barsky.
static func _segment_meets(a: Vector2, b: Vector2, r: Rect2) -> bool:
	var t0 := 0.0
	var t1 := 1.0
	var d := b - a
	var lo := r.position
	var hi := r.end
	for axis in 2:
		var p0 := a[axis]
		var dp := d[axis]
		if absf(dp) < 1e-9:
			if p0 < lo[axis] or p0 > hi[axis]:
				return false
			continue
		var ta := (lo[axis] - p0) / dp
		var tb := (hi[axis] - p0) / dp
		if ta > tb:
			var sw := ta
			ta = tb
			tb = sw
		t0 = maxf(t0, ta)
		t1 = minf(t1, tb)
		if t0 > t1:
			return false
	return true


## Which side of the edge a to b is (x, z) on? A place exactly on it is taken a hair on along x, and a far smaller hair
## along z, as crossings() takes it.
static func _left_of(a: Vector2, b: Vector2, x: float, z: float) -> bool:
	var dx: float = b.x - a.x
	var dz: float = b.y - a.y
	var c := dx * (z - a.y) - dz * (x - a.x)
	if c != 0.0:
		return c > 0.0
	return dz < 0.0 or (dz == 0.0 and dx > 0.0)


## How far a level's step takes a point: t of rule 2.
static func _t(step: Array, p: Vector2) -> float:
	var whole: float = step[5]
	if whole >= 0.0:
		return whole
	var corner: Vector2 = step[8]
	var size: float = step[9]
	var at := clampi(int((p.y - corner.y) / size), 0, TILES - 1) * TILES + clampi(int((p.x - corner.x) / size), 0, TILES - 1)
	var tiles: PackedFloat32Array = step[6]
	if tiles[at] >= 0.0:
		return tiles[at]
	# The side p is on: its tile's middle's, turned over at each of the tile's own edges met on the way there, along x
	# to the turn and then along z. An edge is met on a leg when the leg's two ends are on two sides of it, and the turn
	# is asked once for both legs: a line that runs exactly through the turn is then met on one of them, never on both or
	# on neither. (Two crossings worked out apart, the x on one leg and the z on the other, each took the turn for a
	# place a hair to a different side: the quarry's edges at 45 degrees go through such turns.)
	var side: int = step[10][at]
	var own: PackedVector2Array = step[11][at]
	if not own.is_empty():
		var mx := corner.x + (at % TILES + 0.5) * size
		var mz := corner.y + (at / TILES + 0.5) * size
		for i in range(0, own.size(), 2):
			var a := own[i]
			var b := own[i + 1]
			var on_x := (a.y > p.y) != (b.y > p.y)
			var on_z := (a.x > mx) != (b.x > mx)
			if on_x or on_z:
				var turn := _left_of(a, b, mx, p.y)
				if on_x:
					side ^= int(_left_of(a, b, p.x, p.y) != turn)
				if on_z:
					side ^= int(_left_of(a, b, mx, mz) != turn)
	if side == 0:
		return 0.0
	var near: PackedVector2Array = step[7][at]
	var best := INF
	for i in range(0, near.size(), 2):
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, near[i], near[i + 1])))
	var face: float = step[2]
	return smoothstep(0.0, face, sqrt(best))


## Rule 6's share at (x, z): the most of each bare earthwork's first-line t (0 to 1). The caller
## takes the roll out by that much before shape_from (all bare earthworks first, then the levels).
static func bare_t(p_plan: Array, x: float, z: float) -> float:
	if not p_plan[0]:
		return 0.0
	var p := Vector2(x, z)
	var most := 0.0
	for e: Array in p_plan[1]:
		if e[0]:
			most = maxf(most, _t(e[1], p))
	return most


## The land at (x, z) shaped by a square's plan: `h` is the land of rule 1, its roll already
## taken out by bare_t where an earthwork is bare.
static func shape_from(p_plan: Array, x: float, z: float, h: float) -> float:
	var p := Vector2(x, z)
	for e: Array in p_plan[1]:
		for step: Array in e[2]:
			var t := _t(step, p)
			if t <= 0.0:
				continue
			var y: float = step[1]
			match int(step[0]):
				0: h = lerpf(h, minf(h, y), t)
				1: h = lerpf(h, maxf(h, y), t)
				_: h = lerpf(h, y, t)
		for r: Array in e[3]:
			var half: float = r[0]
			var run: PackedVector3Array = r[1]
			var best := INF
			var at := 0.0
			for i: int in r[2]:
				var a := Vector2(run[i].x, run[i].z)
				var b := Vector2(run[i + 1].x, run[i + 1].z)
				var ab := b - a
				var s := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
				var d := p.distance_to(a + ab * s)
				if d < best:
					best = d
					at = lerpf(run[i].y, run[i + 1].y, s)
			if best < half + RAMP_BLEND:
				h = lerpf(h, at, 1.0 - smoothstep(half, half + RAMP_BLEND, best))
	return h


## Is (x, z) inside the first line of a bare earthwork (rule 6: nothing planted by rule there)?
func bare_at(x: float, z: float) -> bool:
	var k := Vector2i(roundi(x / cs), roundi(z / cs))
	if not touch.has(k):
		return false
	return bare_t(plan(k), x, z) > 0.0      # (asked for each planted thing: the plan knows it, the line is not gone through)


## The bare earthwork whose first line holds square k's middle, or {}: its land takes the field.
func bare_square(k: Vector2i) -> Dictionary:
	if not touch.has(k):
		return {}
	var mid := Vector2(k.x * cs, k.y * cs)
	for e: Dictionary in list:
		var l: Dictionary = e["levels"][0] if e["bare"] else {}
		if e["bare"] and mid.x >= l["lo"].x and mid.x <= l["hi"].x and mid.y >= l["lo"].y and mid.y <= l["hi"].y and inside(l["line"], mid):
			return e
	return {}
