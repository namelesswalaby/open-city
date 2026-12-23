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


## How far inside a closed line a point is: positive inside, negative outside (metres).
static func depth_in(line: PackedVector2Array, p: Vector2) -> float:
	var best := INF
	var n := line.size()
	for i in n:
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % n])))
	var d := sqrt(best)
	return d if Geometry2D.is_point_in_polygon(p, line) else -d


## Square k's plan: [any bare (bool), [[bare, first level's step, level steps, ramp steps, the
## first level's place in the steps or -1], ...]], only what reaches the square. A level's step:
## [how, y, face, line, near edges, whole, tiles, tiles' near edges, the square's corner, a
## tile's size]: whole is t for the whole square, or -1; each tile's the same for the tile, its
## near edges the edges within `face` of it. A ramp's: [half, run, near segment indices].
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
	var size := rect.size.x / TILES
	if near.is_empty():           # no edge within face of the square: all of it inside (1) or outside (0)
		whole = 1.0 if _inside(rect.get_center(), rect.size.x, line) else 0.0
	else:
		tiles.resize(TILES * TILES)
		for j in TILES:
			for i in TILES:
				var tile := Rect2(rect.position + Vector2(i, j) * size, Vector2(size, size))
				var grown_tile := tile.grow(face + 0.01)
				var mine := PackedVector2Array()
				for n2 in range(0, near.size(), 2):
					var a := near[n2]
					var b := near[n2 + 1]
					if _segment_meets(a, b, grown_tile):
						mine.append(a)
						mine.append(b)
				tile_near.append(mine)
				tiles[j * TILES + i] = -1.0 if not mine.is_empty() else (1.0 if _inside(tile.get_center(), size, line) else 0.0)
	return [l["how"], l["y"], face, line, near, whole, tiles, tile_near, rect.position, size]


## Is a place of a tile that no edge comes near inside the line? Geometry2D.is_point_in_polygon triangulates the
## polygon, and on a long line (the Oxgate water's, 397 places) the triangulation can hold a sliver outside it, so
## that one tile in a thousand answered "inside" (a dry place painted as water on the big map, at (-3580, 9780)).
## All of such a tile is on one side, so two other places of it are asked too, and the answer is the two that agree.
static func _inside(c: Vector2, size: float, line: PackedVector2Array) -> bool:
	var a := Geometry2D.is_point_in_polygon(c, line)
	if a == Geometry2D.is_point_in_polygon(c + Vector2(0.31, 0.17) * size, line):
		return a
	return Geometry2D.is_point_in_polygon(c + Vector2(-0.23, 0.29) * size, line)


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
	var line: PackedVector2Array = step[3]
	if not Geometry2D.is_point_in_polygon(p, line):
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
	for e: Dictionary in list:
		if e["bare"] and Geometry2D.is_point_in_polygon(Vector2(x, z), e["levels"][0]["line"]):
			return true
	return false


## The bare earthwork whose first line holds square k's middle, or {}: its land takes the field.
func bare_square(k: Vector2i) -> Dictionary:
	if not touch.has(k):
		return {}
	for e: Dictionary in list:
		if e["bare"] and Geometry2D.is_point_in_polygon(Vector2(k.x * cs, k.y * cs), e["levels"][0]["line"]):
			return e
	return {}
