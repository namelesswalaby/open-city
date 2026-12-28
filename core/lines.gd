extends RefCounted
## A map's "lines": railways that are not ways (DEVLOG, Iteration 228, the metro; step L1).
## Read from the map's "lines" record and the kind's file (mods/<mod>/lines/<kind>.json,
## read with Mods.data_by_id("lines")). Nothing here is drawn or solid: L2 lays the open
## and deck stretches through core/ways.gd, L3 builds the box under the land.
##
## The record (Part 3):
##     { "name": "ditch_line", "title": "The Ditch Line", "kind": "metro",
##       "run": [[x, z, y], ...],                 every place with the height of the rail's floor
##       "lie": [["open", 0, 9], ["under", 9, 21], ["deck", 21, 40]],   by place numbers
##       "stations": [{ "name": ..., "title": ..., "at": 15, "block": "base:station_under" }],
##       "headway": 40, "speed": 22,            (both optional: the kind's are used)
##       "color": "#d9534f" }                   (its colour on the map; optional: the kind's "map_color")
##
## M1: city.height() goes on meaning the land's top. Whether a point is inside a line's box
## is the one other question, under_at(), asked only by what puts a thing where a body is.
## M3: a line is never one of the map's "ways", and nothing here touches them.
##
## The map's rules (slope, bends, the water, cover, crossings) are tools/check_lines.py's,
## which reads the same file in plain Python. This reader refuses only what it cannot read:
## a place with no height, an unknown kind, a lie that does not cover the run, a station
## that is not a place of it. A refused line is left out and named in `faults`.

const LIES := ["open", "deck", "under"]
const Batch := preload("res://core/batch.gd")
const Look := preload("res://core/look.gd")
const Dry := preload("res://core/dry.gd")

## P3, the look's models (the PC's lane: art/tunnel.py): a ref ("base:models/x.glb") with its glowing
## roles -> the model flattened once, each glowing role a surface of its own that glows. Kept.
static var _dressed: Dictionary = {}
## The render layer of what is under the land (the box and its bays): the sun and moon leave it out
## (core/main.gd), so a box in the day reads dark, lit by the sky's fill and its lamps' glow.
const UNDER_LAYER := 1 << 19
var bays := 0                       # bays dressed so far (the checks read it)

## Every line read: name -> {
##   "name", "title", "kind" (the kind's id), "form" (the kind's file),
##   "run": PackedVector3Array (x, the rail's floor, z),
##   "dist": PackedFloat32Array (metres along the run to each place),
##   "length", "lie": [[how, from place, to place], ...],
##   "stations": [{name, title, at, block, dist}], "headway", "speed", "color" (on the map) }
var list: Dictionary = {}
var faults: Array = []
## The under stretches as segments, for under_at(): [line name, a: Vector3, b: Vector3,
## half inside width, clear, roof, a box round it in x and z (Rect2)].
var _under: Array = []


## kinds: Mods.data_by_id("lines"), id ("base:metro") -> the file.
func setup(records: Array, kinds: Dictionary) -> void:
	list.clear()
	faults.clear()
	_under.clear()
	_index_stale()
	_over.clear()
	_over_made = false
	for rec in records:
		if not rec is Dictionary:
			faults.append("a line that is not a record: %s" % str(rec).left(60))
			continue
		var line := _read(rec, kinds)
		if not line.is_empty():
			list[line["name"]] = line
	for name: String in list:
		var line: Dictionary = list[name]
		var box: Dictionary = line["form"]["box"]
		for span: Array in line["lie"]:
			if span[0] != "under":
				continue
			for n in range(int(span[1]), int(span[2])):
				var a: Vector3 = line["run"][n]
				var b: Vector3 = line["run"][n + 1]
				var half := float(box["inside_width"]) / 2.0
				var r := Rect2(Vector2(minf(a.x, b.x), minf(a.z, b.z)), Vector2(absf(a.x - b.x), absf(a.z - b.z))).grow(half)
				_under.append([name, a, b, half, float(box["clear"]), float(box["roof"]), r, line["dist"][n], line["dist"][n + 1]])
	_join()


## L10, one ride (DEVLOG, Iteration 228, L10; the quarry branch, Windows 100): a line whose first
## place is another line's last place (within JOIN_GAP in x and z, and in height), of the same kind,
## carries on from it. The trains run them as one ride, named by the first: the Ditch Line's trains
## go on past College Hill to Stanehollow Quarry, each stretch at its own record's speed, at the
## first record's headway. The records stay as they are for everything else (drawn, the boxes, the
## stations' scenes, the map); `rides` is what core/trains.gd runs. A line with nothing after it is
## its own ride (the same dictionary as its record).
const JOIN_GAP := 0.5
## ride name -> a line's dictionary (as `list`'s) with "parts" (the records' names, in order) and
## "speeds" ([[from metres, to metres, m/s], ...] along the ride, one a record).
var rides: Dictionary = {}
## record name -> the ride it is run in.
var ride_of: Dictionary = {}


func _join() -> void:
	rides.clear()
	ride_of.clear()
	var next: Dictionary = {}           # record -> the record that carries on from its end
	var after: Dictionary = {}          # record -> the record it carries on from
	var unjoined := OS.get_cmdline_user_args().has("--quarryride-break=join")    # (the made fault: tools/quarry_ride.gd must FAIL)
	for a: String in ([] if unjoined else list.keys()):
		var end: Vector3 = list[a]["run"][list[a]["run"].size() - 1]
		for b: String in list:
			if b == a or after.has(b) or next.has(a) or list[b]["kind"] != list[a]["kind"]:
				continue
			var p: Vector3 = list[b]["run"][0]
			if Vector2(p.x - end.x, p.z - end.z).length() <= JOIN_GAP and absf(p.y - end.y) <= JOIN_GAP:
				next[a] = b
				after[b] = a
	for a: String in list:
		if after.has(a):
			continue
		var parts: Array = [a]
		while next.has(parts[-1]) and not next[parts[-1]] in parts:
			parts.append(next[parts[-1]])
		var first: Dictionary = list[a]
		if parts.size() == 1:
			first["parts"] = parts
			first["speeds"] = [[0.0, float(first["length"]), float(first["speed"])]]
			rides[a] = first
			ride_of[a] = a
			continue
		var run := PackedVector3Array()
		var dist := PackedFloat32Array()
		var lie: Array = []
		var stations: Array = []
		var speeds: Array = []
		for name: String in parts:
			var line: Dictionary = list[name]
			var base := run.size() - 1 if run.size() > 0 else 0       # (the joint is one place, not two)
			var from_m := dist[dist.size() - 1] if dist.size() > 0 else 0.0
			var lrun: PackedVector3Array = line["run"]
			for n in lrun.size():
				if n == 0 and run.size() > 0:
					continue
				var v := lrun[n]
				dist.append(0.0 if run.is_empty() else dist[dist.size() - 1] + Vector2(v.x - run[run.size() - 1].x, v.z - run[run.size() - 1].z).length())
				run.append(v)
			for span: Array in line["lie"]:
				lie.append([span[0], int(span[1]) + base, int(span[2]) + base])
			for s: Dictionary in line["stations"]:
				var t := s.duplicate()
				t["at"] = int(s["at"]) + base
				t["dist"] = dist[int(t["at"])]
				t["line"] = name
				stations.append(t)
			speeds.append([from_m, dist[dist.size() - 1], float(line["speed"])])
			ride_of[name] = a
		var ride := first.duplicate()
		ride.merge({"run": run, "dist": dist, "length": dist[dist.size() - 1], "lie": lie, "stations": stations,
			"parts": parts, "speeds": speeds, "speed": speeds.map(func(s): return s[2]).max()}, true)
		rides[a] = ride


## m/s allowed this far along a ride (its stretch's record's speed; at a joint, the slower).
func speed_at(name: String, along: float) -> float:
	var ride: Dictionary = rides.get(name, list.get(name, {}))
	var best := INF
	for s: Array in ride.get("speeds", [[0.0, INF, float(ride.get("speed", 22.0))]]):
		if along >= float(s[0]) - 0.001 and along <= float(s[1]) + 0.001:
			best = minf(best, float(s[2]))
	return best if best < INF else float(ride.get("speed", 22.0))


## L10, what a train meets on a deck: is a line's deck or open stretch over (x, z) (within its half
## width and `margin`) with its deck's underside between y and y + reach? core/ways.gd asks it of every
## street lamp, so none stands up through a deck (tools/quarry_ride.gd's "clear" found one under the
## branch's deck over the ring road). The stretches are kept in 50 m buckets on first asking.
var _over: Dictionary = {}
var _over_made := false
const OVER_CELL := 50.0


func overhead(x: float, z: float, y: float, reach: float, margin := 0.5) -> bool:
	if not _over_made:
		_over_made = true
		for name: String in list:
			var line: Dictionary = list[name]
			var half := float(line["form"]["box"]["inside_width"]) / 2.0
			var depth := float(line["form"].get("deck_depth", 1.0))
			for span: Array in line["lie"]:
				if span[0] == "under":
					continue
				for n in range(int(span[1]), int(span[2])):
					var a: Vector3 = line["run"][n]
					var b: Vector3 = line["run"][n + 1]
					var seg := [a, b, half, depth]
					var r := Rect2(Vector2(minf(a.x, b.x), minf(a.z, b.z)), Vector2(absf(a.x - b.x), absf(a.z - b.z))).grow(half + 2.0)
					for i in range(floori(r.position.x / OVER_CELL), floori(r.end.x / OVER_CELL) + 1):
						for j in range(floori(r.position.y / OVER_CELL), floori(r.end.y / OVER_CELL) + 1):
							var key := Vector2i(i, j)
							if not _over.has(key):
								_over[key] = []
							_over[key].append(seg)
	for seg: Array in _over.get(Vector2i(floori(x / OVER_CELL), floori(z / OVER_CELL)), []):
		var a: Vector3 = seg[0]
		var b: Vector3 = seg[1]
		var ab := Vector2(b.x - a.x, b.z - a.z)
		var t := clampf((Vector2(x - a.x, z - a.z)).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		if Vector2(x, z).distance_to(Vector2(a.x, a.z) + ab * t) > float(seg[2]) + margin:
			continue
		var under := lerpf(a.y, b.y, t) - float(seg[3])
		if under > y - 0.5 and under < y + reach:
			return true
	return false


## A ride or a record by name (a ride wins: it starts with its first record's places).
func _line(name: String) -> Dictionary:
	return rides[name] if rides.has(name) else list[name]


## The kind's file for a record's "kind": "base:metro", or "metro" (the last mod's file of
## that name wins, as a file with "id" replaces another's whole).
static func kind_of(kind: String, kinds: Dictionary) -> String:
	if kinds.has(kind):
		return kind
	var found := ""
	for id: String in kinds:
		if id.get_slice(":", 1) == kind:
			found = id
	return found


func _read(rec: Dictionary, kinds: Dictionary) -> Dictionary:
	var name := str(rec.get("name", ""))
	if name == "":
		faults.append("a line with no name")
		return {}
	if list.has(name):
		faults.append("%s: a second line of that name" % name)
		return {}
	var kind := kind_of(str(rec.get("kind", "")), kinds)
	if kind == "":
		faults.append("%s: no file for its kind \"%s\" in any mod's lines/" % [name, rec.get("kind", "")])
		return {}
	var form: Dictionary = kinds[kind]
	if not form.get("box") is Dictionary:
		faults.append("%s: its kind %s has no \"box\"" % [name, kind])
		return {}
	var raw = rec.get("run", [])
	if not raw is Array or raw.size() < 2:
		faults.append("%s: a run of fewer than two places" % name)
		return {}
	var run := PackedVector3Array()
	var dist := PackedFloat32Array()
	for n in raw.size():
		var p = raw[n]
		if not p is Array or p.size() < 3:
			faults.append("%s: place %d has no height (a line never lies on the land by default)" % [name, n])
			return {}
		var v := Vector3(float(p[0]), float(p[2]), float(p[1]))
		dist.append(0.0 if n == 0 else dist[n - 1] + Vector2(v.x - run[n - 1].x, v.z - run[n - 1].z).length())
		run.append(v)
	var lie: Array = []
	var upto := 0
	for span in rec.get("lie", [["open", 0, raw.size() - 1]]):
		if not (span is Array and span.size() == 3 and str(span[0]) in LIES and int(span[1]) == upto and int(span[2]) > upto and int(span[2]) < raw.size()):
			faults.append("%s: the lie %s does not go on from place %d (each span is [open|deck|under, from, to], in order, covering the run)" % [name, str(span), upto])
			return {}
		lie.append([str(span[0]), int(span[1]), int(span[2])])
		upto = int(span[2])
	if upto != raw.size() - 1:
		faults.append("%s: the lie ends at place %d, the run at %d" % [name, upto, raw.size() - 1])
		return {}
	var stations: Array = []
	for s in rec.get("stations", []):
		var at := int(s.get("at", -1)) if s is Dictionary else -1
		if at < 0 or at >= raw.size():
			faults.append("%s: a station at %s, not a place of the run" % [name, str(s.get("at")) if s is Dictionary else str(s)])
			return {}
		stations.append({"name": str(s.get("name", "")), "title": str(s.get("title", s.get("name", ""))), "at": at,
			"block": str(s.get("block", "")), "dist": dist[at]})
	return {"name": name, "title": str(rec.get("title", name)), "kind": kind, "form": form, "run": run, "dist": dist,
		"length": dist[dist.size() - 1], "lie": lie, "stations": stations,
		"color": str(rec.get("color", form.get("map_color", "#2f6fd0"))),
		"headway": float(rec.get("headway", form.get("headway", 40.0))), "speed": float(rec.get("speed", form.get("speed", 22.0)))}


## The place on a line (or a ride) this far along it (metres), the rail's floor's height in y.
func place_at(name: String, along: float) -> Vector3:
	var line: Dictionary = _line(name)
	var dist: PackedFloat32Array = line["dist"]
	var run: PackedVector3Array = line["run"]
	along = clampf(along, 0.0, line["length"])
	var n := dist.bsearch(along, true) - 1
	n = clampi(n, 0, run.size() - 2)
	var span := dist[n + 1] - dist[n]
	return run[n].lerp(run[n + 1], 0.0 if span <= 0.0 else (along - dist[n]) / span)


## How the line lies this far along it: "open", "deck" or "under".
func lie_at(name: String, along: float) -> String:
	var line: Dictionary = _line(name)
	var dist: PackedFloat32Array = line["dist"]
	for span: Array in line["lie"]:
		if along <= dist[span[2]]:
			return span[0]
	return line["lie"][-1][0]


## The nearest point of a line to (x, z): {along, off (metres sideways, + to the right of
## the way the run goes), floor (the rail's floor there)}.
func nearest(name: String, x: float, z: float) -> Dictionary:
	var line: Dictionary = list[name]
	var run: PackedVector3Array = line["run"]
	var dist: PackedFloat32Array = line["dist"]
	var best := {"along": 0.0, "off": INF, "floor": run[0].y}
	var q := Vector2(x, z)
	for n in run.size() - 1:
		var a := Vector2(run[n].x, run[n].z)
		var b := Vector2(run[n + 1].x, run[n + 1].z)
		var ab := b - a
		var t := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		var at := a + ab * t
		var d := q.distance_to(at)
		if d < absf(best["off"]):
			var side := signf(ab.cross(q - a))
			best = {"along": dist[n] + (dist[n + 1] - dist[n]) * t, "off": d * (side if side != 0.0 else 1.0), "floor": lerpf(run[n].y, run[n + 1].y, t)}
	return best


## M1's one question: is this point inside a line's box? {} if not, else {line, floor, roof}
## (floor: the rail's floor under the point; roof: the underside of the box's roof). A
## station's hall counts too from step L4, when its marker exists.
func under_at(p: Vector3) -> Dictionary:
	if _idx_under_n != _under.size() or _idx_halls_n != halls.size():
		_index()
	var cell := Vector2i(floori(p.x / IDX_CELL), floori(p.z / IDX_CELL))
	if not halls.is_empty():
		var hh := _hall_in(p, _idx_halls.get(cell, PackedInt32Array()))
		if not hh.is_empty():
			return hh
	var q := Vector2(p.x, p.z)
	for i: int in _idx_under.get(cell, PackedInt32Array()):
		var u: Array = _under[i]
		if not (u[6] as Rect2).has_point(q):
			continue
		var a := Vector2(u[1].x, u[1].z)
		var b := Vector2(u[2].x, u[2].z)
		var ab := b - a
		var t := (q - a).dot(ab) / maxf(ab.length_squared(), 0.0001)
		# (Not clamped: the box ends square at the portal. On the outside of a bend a sliver
		# between two stretches is missed; tools/check_lines.py holds bends to 150 m, where it
		# is 2 cm at 20 m a place. L3's box is built from the same stretches.)
		if t < 0.0 or t > 1.0 or q.distance_to(a + ab * t) > u[3]:
			continue
		var floor_y := lerpf(u[1].y, u[2].y, t)
		if p.y >= floor_y - 0.05 and p.y <= floor_y + u[4]:
			return {"line": u[0], "floor": floor_y, "roof": floor_y + u[4]}
	return {}


## under_at()'s grid (perf/overnight): which stretches and halls reach each IDX_CELL square, in their own order,
## so a point is tried against the few near it, not every one on the map (it was some 35 µs a call, and every car
## asks it each step through the water's question). The same first match as the whole list: a stretch or hall that
## can hold the point has a box that holds it, and so is in the point's square. Made again whenever either list's
## length changes (setup, a station's hall, a tool's clear()); _index_stale() for a change that keeps the length.
const IDX_CELL := 64.0
var _idx_under: Dictionary = {}       # Vector2i -> PackedInt32Array of _under's indices
var _idx_halls: Dictionary = {}       # Vector2i -> PackedInt32Array of halls' indices
var _idx_under_n := -1
var _idx_halls_n := -1


func _index_stale() -> void:
	_idx_under_n = -1


func _index() -> void:
	_idx_under.clear()
	_idx_halls.clear()
	for i in _under.size():
		_idx_add(_idx_under, (_under[i][6] as Rect2), i)
	for i in halls.size():
		var h: Dictionary = halls[i]
		var xf: Transform3D = h["xf"]
		var size: Vector3 = h["size"]
		var r := Rect2()
		var first := true
		for cx in [-0.5, 0.5]:
			for cz in [-0.5, 0.5]:
				for cy in [-200.0, 200.0]:
					var w: Vector3 = xf * Vector3(size.x * cx, cy, size.z * cz)
					if first:
						r = Rect2(Vector2(w.x, w.z), Vector2.ZERO)
						first = false
					else:
						r = r.expand(Vector2(w.x, w.z))
		_idx_add(_idx_halls, r.grow(1.0), i)
	_idx_under_n = _under.size()
	_idx_halls_n = halls.size()


static func _idx_add(idx: Dictionary, r: Rect2, i: int) -> void:
	for x in range(floori(r.position.x / IDX_CELL), floori(r.end.x / IDX_CELL) + 1):
		for z in range(floori(r.position.y / IDX_CELL), floori(r.end.y / IDX_CELL) + 1):
			var k := Vector2i(x, z)
			if not idx.has(k):
				idx[k] = PackedInt32Array()
			var list: PackedInt32Array = idx[k]
			list.append(i)
			idx[k] = list        # (a packed array held in a dictionary is a copy: put it back)


# --- L3: the box under the land, by squares (M6) ---

## Build the under stretches' box that lie in square k (x and z within half a square of its
## middle) under a child `Lines` of the square's root `root` (placed at o): one mesh in two
## surfaces (the lining; the rails) and one solid body, `LineBox`, of four boxes a stretch
## (floor, two walls, roof). Each stretch's middle line is clipped to the square as a way's strips
## are, so a stretch that crosses a square's edge is built half by each. Returns what it made:
## {pieces, shapes, surfaces}. Nothing at all (no `Lines`) in a square no box reaches.
## Built after the square's own pieces whichever way they were made (live or from the kept
## file), and never read into the file: core/city.gd's "lines" piece.
func build_box(k: Vector2i, root: Node3D, o: Vector3, cell_size: float) -> Dictionary:
	_make(cell_size)
	var lo := Vector2(k.x * cell_size - cell_size * 0.5, k.y * cell_size - cell_size * 0.5)
	var hi := lo + Vector2(cell_size, cell_size)
	var sq := Rect2(lo, hi - lo)
	var lining := SurfaceTool.new()
	var rails := SurfaceTool.new()
	var body: StaticBody3D = null
	var pieces := 0
	var shapes := 0
	var dress: Dictionary = {}          # P3: a bay model's ref -> [its look entry, [transforms]]
	var fill := 1.0                     # P3: how much of the sky's fill light reaches in (the look's "fill")
	for u: Array in _under:
		if not (u[6] as Rect2).intersects(sq):
			continue
		var a3: Vector3 = u[1]
		var b3: Vector3 = u[2]
		var t := _clip(Vector2(a3.x, a3.z), Vector2(b3.x, b3.z), lo, hi)
		if t.is_empty():
			continue
		for tt: Array in _carved(u, t):
			var line: Dictionary = list[u[0]]
			var form: Dictionary = line["form"]
			var box: Dictionary = form["box"]
			var look: Dictionary = form.get("look", {}) if form.get("look") is Dictionary else {}
			fill = clampf(float(look.get("fill", 1.0)), 0.0, 1.0)
			var a := a3.lerp(b3, tt[0]) - o
			var b := a3.lerp(b3, tt[1]) - o
			if a.distance_to(b) < 0.01:
				continue
			if pieces == 0:
				lining.begin(Mesh.PRIMITIVE_TRIANGLES)
				rails.begin(Mesh.PRIMITIVE_TRIANGLES)
				body = StaticBody3D.new()
				body.name = "LineBox"
			pieces += 1
			var half := float(box["inside_width"]) * 0.5
			var clear := float(box["clear"])
			var wall := float(box["wall"])
			var roof := float(box["roof"])
			var z := (b - a).normalized()
			var x := Vector3(z.z, 0.0, -z.x).normalized()
			var y := z.cross(x)
			var basis := Basis(x, y, z)
			var mid := (a + b) * 0.5
			var length := a.distance_to(b) + 0.2       # (a little past each end: no seam at a bend's inside)
			var outer := half * 2.0 + wall * 2.0
			for part: Array in [[Vector3(outer, wall, length), -y * wall * 0.5], [Vector3(wall, clear, length), x * (half + wall * 0.5) + y * clear * 0.5],
					[Vector3(wall, clear, length), -x * (half + wall * 0.5) + y * clear * 0.5], [Vector3(outer, roof, length), y * (clear + roof * 0.5)]]:
				var shape := BoxShape3D.new()
				shape.size = part[0]
				var cs := CollisionShape3D.new()
				cs.shape = shape
				cs.transform = Transform3D(basis, mid + part[1])
				body.add_child(cs)
				shapes += 1
			# The lining, seen from inside: the floor, the two walls, the roof's underside.
			var bed := Color(str(look.get("bed_color", "#57524a")))
			var side := Color(str(look.get("wall_color", "#8a877f")))
			var c := [a - x * half, a + x * half, b + x * half, b - x * half]     # the floor's corners
			_quad(lining, c[0], c[1], c[2], c[3], y, bed)
			_quad(lining, c[1], c[1] + y * clear, c[2] + y * clear, c[2], -x, side)
			_quad(lining, c[3], c[3] + y * clear, c[0] + y * clear, c[0], x, side)
			_quad(lining, c[3] + y * clear, c[2] + y * clear, c[1] + y * clear, c[0] + y * clear, -y, side)
			# The rails: each track's two, 7 cm wide and 15 cm high, their tops and both faces.
			var steel := Color(str(look.get("rail_color", "#6f6e6a")))
			var tracks := int(form.get("tracks", 2))
			var apart := float(form.get("track_apart", 3.6))
			var gauge := float(form.get("track_gauge", 1.435))
			for n in tracks:
				var at := (n - (tracks - 1) * 0.5) * apart
				for s: float in [-0.5, 0.5]:
					var r := x * (at + s * gauge)
					var w := x * 0.035
					var h := y * 0.15
					_quad(rails, a + r - w + h, a + r + w + h, b + r + w + h, b + r - w + h, y, steel)
					_quad(rails, a + r - w, a + r - w + h, b + r - w + h, b + r - w, -x, steel)
					_quad(rails, b + r + w, b + r + w + h, a + r + w + h, a + r + w, x, steel)
			# P3: the look's bay (sleepers, cable runs, lamps, the lining's ribs), one every `every`
			# metres along the stretch, owned by the square its middle is in, never into a hall.
			var bay: Dictionary = look.get("bay", {}) if look.get("bay") is Dictionary else {}
			var da: float = u[7]
			var db: float = u[8]
			var every := float(bay.get("every", 0.0))
			if str(bay.get("model", "")) != "" and every > 0.5 and db - da > 0.01:
				var d0 := da + (db - da) * float(tt[0])
				var d1 := da + (db - da) * float(tt[1])
				var kk := ceili(d0 / every - 0.5)
				while (kk + 0.5) * every < d1:
					var d := (kk + 0.5) * every
					kk += 1
					if not (_boxed(u[0], d - every * 0.5) and _boxed(u[0], d + every * 0.5)):
						continue          # (past the stretch's end: out of a portal's face)
					var clear_of_hall := true
					for cv: Array in _carve.get(u[0], []):
						if d + every * 0.5 > float(cv[0]) and d - every * 0.5 < float(cv[1]):
							clear_of_hall = false
					if not clear_of_hall:
						continue
					var ref := str(bay["model"])
					if not dress.has(ref):
						dress[ref] = [bay, []]
					dress[ref][1].append(Transform3D(basis, a3.lerp(b3, (d - da) / (db - da)) - o))
	if pieces == 0:
		return {"pieces": 0, "shapes": 0, "surfaces": 0}
	var holder := Node3D.new()
	holder.name = "Lines"
	var mesh := ArrayMesh.new()
	lining.commit(mesh)
	rails.commit(mesh)
	for i in mesh.get_surface_count():
		mesh.surface_set_material(i, under_material(fill, 0.95 if i == 0 else 0.5, 0.0 if i == 0 else 0.6))
	var mi := MeshInstance3D.new()
	mi.name = "Box"
	mi.mesh = mesh
	mi.layers = UNDER_LAYER
	holder.add_child(mi)
	holder.add_child(body)
	for ref: String in dress:
		var dm := _dress_mesh(dress[ref][0], fill)
		if dm != null:
			var mmi := Batch.many(dm, dress[ref][1])
			mmi.name = "Bays"
			mmi.layers = UNDER_LAYER
			holder.add_child(mmi)
			bays += (dress[ref][1] as Array).size()
	root.add_child(holder)
	return {"pieces": pieces, "shapes": shapes, "surfaces": mesh.get_surface_count()}


## The model files square k's box and portals will draw (the look's bay, a portal's headwall), so
## the city asks for them on another thread when it begins the square (core/square.gd,
## _models_want; item 38's rule: no model read first on the main thread). Item 114: without it
## the tunnel's two models were read on the main thread (tools/models.gd, M2).
func models_in(k: Vector2i, cell_size: float) -> Array:
	_make(cell_size)
	var lo := Vector2(k.x * cell_size - cell_size * 0.5, k.y * cell_size - cell_size * 0.5)
	var sq := Rect2(lo, Vector2(cell_size, cell_size))
	var out: Array = []
	for u: Array in _under:
		if not (u[6] as Rect2).intersects(sq):
			continue
		var form: Dictionary = list[u[0]]["form"]
		var look: Dictionary = form.get("look", {}) if form.get("look") is Dictionary else {}
		var bay: Dictionary = look.get("bay", {}) if look.get("bay") is Dictionary else {}
		_model_ref(str(bay.get("model", "")), out)
	for p: Dictionary in portals:
		if p["k"] == k:
			var form: Dictionary = list[p["line"]]["form"]
			var pf: Dictionary = form.get("portal", {}) if form.get("portal") is Dictionary else {}
			_model_ref(str(pf.get("model", "")), out)
	return out


## A look's model ref ("base:models/x.glb") as the full path _dress_mesh reads, added once.
static func _model_ref(ref: String, out: Array) -> void:
	if ref == "":
		return
	var path := _ref_path(ref)
	if not out.has(path):
		out.append(path)


static func _ref_path(ref: String) -> String:
	var mod := Mods.dir_of(ref.get_slice(":", 0)) if ref.contains(":") else Mods.dir_of("base")
	return mod.path_join(ref.get_slice(":", 1) if ref.contains(":") else ref)


## P3: the material of what is under the land: vertex colours (a batch's tint as Batch's own, when
## `batch`), with only `fill` of the sky's fill light (ambient occlusion, which leaves direct light and
## glow alone): the sky's fill reaches into a box the way it reaches an open street, so without this a
## tunnel reads as a lit room. Kept, one for each set of numbers.
static var _under_mats: Dictionary = {}
static func under_material(fill: float, rough: float, metal: float, batch := false) -> ShaderMaterial:
	var key := "%s|%s|%s|%s" % [fill, rough, metal, batch]
	if _under_mats.has(key):
		return _under_mats[key]
	var sh := Shader.new()
	sh.code = Look.with_snap("""shader_type spatial;
void vertex() {
	%s
	//@snap
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = %.3f;
	METALLIC = %.3f;
	AO = %.3f;
	AO_LIGHT_AFFECT = 0.0;
}
""" % ["COLOR.rgb *= mix(vec3(1.0), INSTANCE_CUSTOM.rgb, COLOR.a);" if batch else "", rough, metal, fill])
	var m := ShaderMaterial.new()
	m.shader = sh
	_under_mats[key] = m
	return m


## P3: whether the line's box runs at `along` metres (an under stretch covers it).
func _boxed(name: String, along: float) -> bool:
	for u: Array in _under:
		if u[0] == name and along >= float(u[7]) - 0.01 and along <= float(u[8]) + 0.01:
			return true
	return false


## P3: the model a look entry names ({"model": "base:models/x.glb", "glow": {role: "#rrggbb"},
## "glow_power": n}), flattened, each glowing role a surface lit by Look (no light of its own:
## a lamp that glows, not one that lights). null when none is named or the file is missing.
static func _dress_mesh(e: Dictionary, fill := 1.0) -> ArrayMesh:
	var ref := str(e.get("model", ""))
	if ref == "":
		return null
	var glow: Dictionary = e.get("glow", {}) if e.get("glow") is Dictionary else {}
	var power := float(e.get("glow_power", 3.0))
	var key := "%s|%s|%s|%s" % [ref, str(glow), power, fill]
	if _dressed.has(key):
		return _dressed[key]
	var model: Node3D = Mods.model(_ref_path(ref))
	var roles: Array = glow.keys()
	var mesh := Batch.flatten(model, {"separate": roles}) if model != null else null
	if model != null:
		model.free()
	else:
		push_warning("Lines: the look's model '%s' was not found; the plain box is drawn." % ref)
	if mesh != null:
		if fill < 1.0:
			mesh.surface_set_material(0, under_material(fill, 0.95, 0.0, true))
		for i in roles.size():
			var c := Color(str(glow[roles[i]]))
			mesh.surface_set_material(i + 1, Look.mat(c, {"rough": 0.4, "glow": c, "glow_power": power}))
	_dressed[key] = mesh
	return mesh


## The parts of [t0, t1] of an under stretch `u` where its box is built: a station's hall stands
## in the rest (L4).
func _carved(u: Array, t: Array) -> Array:
	var out: Array = [t]
	var da: float = u[7]
	var db: float = u[8]
	if db - da <= 0.0:
		return out
	for c: Array in _carve.get(u[0], []):
		var c0 := (float(c[0]) - da) / (db - da)
		var c1 := (float(c[1]) - da) / (db - da)
		var next: Array = []
		for piece: Array in out:
			if c1 <= piece[0] or c0 >= piece[1]:
				next.append(piece)
				continue
			if c0 > piece[0]:
				next.append([piece[0], c0])
			if c1 < piece[1]:
				next.append([c1, piece[1]])
		out = next
	return out


## Two triangles, a b c d round, facing `n`.
static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
	var tri := [a, b, c, a, c, d]
	if (b - a).cross(c - a).dot(n) > 0.0:
		tri = [a, c, b, a, d, c]          # (Godot's front faces wind clockwise seen from the front)
	for v: Vector3 in tri:
		st.set_color(col)
		st.set_normal(n)
		st.add_vertex(v)


## The part [t0, t1] of the segment a-b inside the rectangle lo-hi (in x and z), or [] (Liang-Barsky).
static func _clip(a: Vector2, b: Vector2, lo: Vector2, hi: Vector2) -> Array:
	var t0 := 0.0
	var t1 := 1.0
	var d := b - a
	for e: Array in [[-d.x, a.x - lo.x], [d.x, hi.x - a.x], [-d.y, a.y - lo.y], [d.y, hi.y - a.y]]:
		var p: float = e[0]
		var q: float = e[1]
		if absf(p) < 1e-9:
			if q < 0.0:
				return []
			continue
		var r := q / p
		if p < 0.0:
			t0 = maxf(t0, r)
		else:
			t1 = minf(t1, r)
		if t0 > t1:
			return []
	return [t0, t1]


# --- L4: the ground opened (M5), the portal, and the stations ---
#
# Holes come from the map's lines and nothing else: a station's `mouth` markers and each portal
# (an under stretch meeting an open one). Every 2 m square of the ground whose middle is inside a
# hole is left out, drawn and solid (core/square.gd, ground_holes); what stands in the hole (the
# stair's surround, the portal's headwall) reaches 1.5 m past it. A station is the scene of its
# block (mods/<mod>/blocks/<name>.tscn, with core/blocks/ mouth, hall, platform and board) if one
# exists, else a stand-in of plain grey boxes from the kind's "stand_in". Worked out the first time
# a square asks (the stand-in's stair reaches the land, so the land must be there to ask): `land`.

const MARKER_KINDS := ["mouth", "hall", "platform", "board"]

## The land's top at (x, z) (the city's height): set by the city before the first square asks.
var land: Callable
const STREET_HALF := 7.0           # a square street's half width, kerb to kerb (tools/portal_clear.gd: ROAD_HALF)
const SLOT_MOST := 40.0            # item 460: a portal's open slot (its ground hole and U-trough) runs out no farther than this
## The made fault (tools/portal_clear.gd's "bore" must FAIL outside the mouth): every slot only `reach` long, as before item 460.
var slot_short := OS.get_cmdline_user_args().has("--portal-clear-break=short")


## Item 460: how far a portal's open slot (its ground hole and U-trough) runs out from the headwall along -Z:
## at least the portal's `reach`, and on through any ground that stands over the rail's floor across the bore
## (the land pulled up across the mouth on the approach), up to the first street (never torn: a road crossing
## the line at grade is the map's to bridge) and SLOT_MOST. Read once the land is known; `reach` before.
func slot_of(p: Dictionary) -> float:
	if p.has("slot"):
		return float(p["slot"])
	var reach := float(p["reach"])
	if not land.is_valid() or slot_short:
		return reach
	var w: Transform3D = p.get("out", p["xf"])
	var slot := reach
	var s := 2.0
	while s <= SLOT_MOST:
		var at: Vector3 = w * Vector3(0.0, 0.0, -s)
		if _on_street(at.x, at.z):
			break
		if s > reach and float(land.call(at.x, at.z)) - w.origin.y > 0.5:
			slot = minf(s + 2.0, SLOT_MOST)
		s += 2.0
	slot = minf(slot, s - 1.0) if s <= SLOT_MOST else slot
	p["slot"] = slot
	return slot


## Item 460: is (x, z) on a street: a way's carriageway, shoulder, kerb or pavement (ways.paved_at), a square
## street within its half width (city.on_road), or any carriageway (ways.in_any_carriageway)? A portal's ground
## hole leaves such a 2 m square whole. The city is `land`'s object (core/square.gd sets `land` to its height).
func _on_street(x: float, z: float) -> bool:
	var city: Object = land.get_object() if land.is_valid() else null
	if city == null:
		return false
	var ways: Object = city.get("ways")
	if ways != null:
		var pv: Dictionary = ways.paved_at(x, z)
		if not pv.is_empty() and pv["part"] != "rail":
			return true
	if city.has_method("on_road"):
		var rd: Dictionary = city.on_road(Vector3(x, 0.0, z))
		if not rd.is_empty() and float(rd["off"]) < STREET_HALF:
			return true
	return ways != null and bool(ways.in_any_carriageway(Vector3(x, float(land.call(x, z)), z)))


## The made fault (tools/portal_clear.gd's "hole" must FAIL): a portal's hole over the box's roof, streets and all, as before item 460.
var hole_into_box := OS.get_cmdline_user_args().has("--portal-clear-break=hole")
var _made := false
## Each station read: {line, name, block, source ("scene <path>", "stand-in", or "open: none"),
## xf (world: origin on the rail's floor at its place, +z along the line), k (its square), drop,
## markers: {mouth: [...], hall: [...], platform: [...], board: [...]} each {at (station space), size}}
var stations: Array = []
## Each hole: {kind ("mouth" or "portal"), of, c: Vector2, ax, az (unit across and along), half:
## Vector2 (across, along), aabb: Rect2}
var holes: Array = []
## Each hall, for under_at: {line, station, xf (world), inv, size, stair: {} or {x0, x1, z0, z1, y0, slope, top}}
var halls: Array = []
## Each portal: {line, xf (world: origin on the floor at the portal, +z into the box), reach, past, k}
var portals: Array = []
## line -> [[from, to], ...] metres along it where its box is not built (a station's hall stands there)
var _carve: Dictionary = {}


func _make(cell_size: float) -> void:
	if _made or not land.is_valid():
		return
	_made = true
	for name: String in list:
		var line: Dictionary = list[name]
		var form: Dictionary = line["form"]
		var box: Dictionary = form["box"]
		var run: PackedVector3Array = line["run"]
		# portals: an under stretch's end that meets an open one
		var pf: Dictionary = form.get("portal", {}) if form.get("portal") is Dictionary else {}
		var reach := float(pf.get("reach", 12.0))
		var past := float(pf.get("past", 1.5))
		var lie: Array = line["lie"]
		for i in lie.size():
			if lie[i][0] != "under":
				continue
			for end: Array in [[i - 1, int(lie[i][1]), 1], [i + 1, int(lie[i][2]), -1]]:
				if end[0] < 0 or end[0] >= lie.size() or lie[end[0]][0] != "open":
					continue
				var at: Vector3 = run[end[1]]
				var into: Vector3 = run[end[1] + end[2]] - at
				into.y = 0.0
				var xf := _frame(at, into)
				# (item 460: the open stretch's own way at the portal, for the trough and its hole: a line may bend at its portal)
				var back: Vector3 = at - run[end[1] - end[2]]
				back.y = 0.0
				var out := _frame(at, back)
				portals.append({"line": name, "xf": xf, "out": out, "reach": reach, "past": past, "k": Vector2i(roundi(at.x / cell_size), roundi(at.z / cell_size))})
				var half := float(box["inside_width"]) * 0.5 + float(box["wall"]) + past
				# Item 460: the hole is the open approach's slot, from the headwall (z 0) out along -Z (slot_of), where the
				# trough stands (_build_portal); not over the buried box's roof (+Z), where a street may run above.
				if hole_into_box:
					_hole("portal", name, xf * Vector3(0.0, 0.0, reach * 0.5), xf.basis, Vector2(half, reach * 0.5))
				else:          # (as long as a slot can be; holes_quads keeps the squares within slot_of(p))
					_hole("portal", name, out * Vector3(0.0, 0.0, -SLOT_MOST * 0.5), out.basis, Vector2(half, SLOT_MOST * 0.5))
					holes[-1]["portal"] = portals[-1]
					# ...and over the box's first `reach` metres, only the ground squares whose land lies below the
					# box's roof (dug into the bore by the open stretch's round end in core/ways.gd's shaping), never a
					# street's: where the land stands over the roof (the street, a square end) nothing is left out.
					_hole("portal", name, xf * Vector3(0.0, 0.0, reach * 0.5), xf.basis, Vector2(half, reach * 0.5))
					holes[-1]["dug"] = {"floor": at.y, "roof": float(box["clear"]) + float(box["roof"])}
		# stations
		for st: Dictionary in line["stations"]:
			var n := int(st["at"])
			var a: Vector3 = run[maxi(n - 1, 0)]
			var b: Vector3 = run[mini(n + 1, run.size() - 1)]
			var xf := _frame(run[n], Vector3(b.x - a.x, 0.0, b.z - a.z))
			var made := {"line": name, "name": st["name"], "block": st["block"], "xf": xf, "k": Vector2i(roundi(run[n].x / cell_size), roundi(run[n].z / cell_size)),
				"drop": 0.0, "markers": {"mouth": [], "hall": [], "platform": [], "board": []}, "stand": {}}
			var path := _scene_path(str(st["block"]))
			if path != "":
				made["source"] = "scene " + path
				_read_scene(made, path)
				var fit := _scene_misfit(made)
				if fit != "" and lie_at(name, float(st["dist"])) == "under":
					# (the PC's scene is built for one drop, Windows 94: where the land at its mouth does not fit it, the stand-in, which reaches any land)
					print("LINES: %s: the scene %s %s; the stand-in is built" % [made["name"], path, fit])
					made["source"] = "stand-in (the scene %s)" % fit
					made["scene"] = ""
					made["markers"] = {"mouth": [], "hall": [], "platform": [], "board": []}
					_stand_in(made, form)
			elif lie_at(name, float(st["dist"])) != "under":
				made["source"] = "open: none"          # (an open station's stand-in is not made: Part 5's station_open is the PC's)
			else:
				made["source"] = "stand-in"
				_stand_in(made, form)
			stations.append(made)
			for m: Dictionary in made["markers"]["mouth"]:
				var at: Transform3D = xf * m["at"]
				_hole("mouth", made["name"], at.origin, at.basis, m["size"] * 0.5)
			for m: Dictionary in made["markers"]["hall"]:
				var at: Transform3D = xf * m["at"]
				var hall := {"line": name, "station": made["name"], "xf": at, "inv": at.affine_inverse(), "size": m["size"], "stair": made["stand"].get("stair", made.get("stair", {})),
					"ramp": float(made["stand"].get("ramp", made.get("ramp", 0.0))), "gap": float(made["stand"].get("gap", made.get("gap", 0.0))), "ticket": made.get("ticket", {})}
				hall["stairs"] = stairs_of(hall["stair"], bool(made.get("twin", false)))
				halls.append(hall)
				# the line's box is not built where the hall stands: the stretch of it the hall's length covers
				var mid := nearest(name, at.origin.x, at.origin.z)
				_carve[name] = _carve.get(name, []) + [[float(mid["along"]) - m["size"].z * 0.5, float(mid["along"]) + m["size"].z * 0.5]]


## A frame on the ground: origin `at`, +z along `along` (flat), +x to its right (as build_box's x).
static func _frame(at: Vector3, along: Vector3) -> Transform3D:
	var z := along.normalized() if along.length() > 0.001 else Vector3.BACK
	var x := Vector3(z.z, 0.0, -z.x)
	return Transform3D(Basis(x, Vector3.UP, z), at)


func _hole(kind: String, of: String, c: Vector3, basis: Basis, half: Vector2) -> void:
	var ax := Vector2(basis.x.x, basis.x.z).normalized()
	var az := Vector2(basis.z.x, basis.z.z).normalized()
	var c2 := Vector2(c.x, c.z)
	var r := Rect2(c2, Vector2.ZERO)
	for s: Vector2 in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
		r = r.expand(c2 + ax * half.x * s.x + az * half.y * s.y)
	holes.append({"kind": kind, "of": of, "c": c2, "ax": ax, "az": az, "half": half, "aabb": r})


## Is (x, z) inside a hole? The hole, or {}.
func hole_at(x: float, z: float) -> Dictionary:
	var q := Vector2(x, z)
	for h: Dictionary in holes:
		if not (h["aabb"] as Rect2).has_point(q):
			continue
		var d: Vector2 = q - h["c"]
		if absf(d.dot(h["ax"])) <= h["half"].x and absf(d.dot(h["az"])) <= h["half"].y:
			return h
	return {}


## M5: which of square k's 2 m ground squares a hole leaves out: {quad index (j * quads + i): true},
## quads = cell_size / step a side, each quad's middle tested. {} for a square no hole reaches.
func holes_quads(k: Vector2i, cell_size: float, step: float) -> Dictionary:
	_make(cell_size)
	var out := {}
	var lo := Vector2(k.x * cell_size - cell_size * 0.5, k.y * cell_size - cell_size * 0.5)
	var sq := Rect2(lo, Vector2(cell_size, cell_size))
	var mine: Array = holes.filter(func(h): return (h["aabb"] as Rect2).intersects(sq))
	if mine.is_empty():
		return out
	var quads := int(cell_size / step)
	for h: Dictionary in mine:
		var r: Rect2 = (h["aabb"] as Rect2).intersection(sq)
		var i0 := clampi(floori((r.position.x - lo.x) / step) - 1, 0, quads - 1)
		var i1 := clampi(ceili((r.end.x - lo.x) / step) + 1, 0, quads - 1)
		var j0 := clampi(floori((r.position.y - lo.y) / step) - 1, 0, quads - 1)
		var j1 := clampi(ceili((r.end.y - lo.y) / step) + 1, 0, quads - 1)
		for j in range(j0, j1 + 1):
			for i in range(i0, i1 + 1):
				var d: Vector2 = lo + Vector2((i + 0.5) * step, (j + 0.5) * step) - h["c"]
				if absf(d.dot(h["ax"])) <= h["half"].x and absf(d.dot(h["az"])) <= h["half"].y:
					var m: Vector2 = d + h["c"]
					if h["kind"] == "portal" and not hole_into_box and _on_street(m.x, m.y):
						continue          # (item 460: a portal's hole never tears a street's carriageway or pavement)
					if h.has("portal") and SLOT_MOST * 0.5 - d.dot(h["az"]) > slot_of(h["portal"]):
						continue          # (past the slot's far end: the open rail bed's own ground)
					if h.has("dug") and not (land.is_valid() and float(land.call(m.x, m.y)) - float(h["dug"]["floor"]) < float(h["dug"]["roof"]) - 0.1):
						continue          # (over the box, the land standing over its roof: whole)
					out[j * quads + i] = true
	return out


## The scene of a station's block ("base:station_under" -> res://mods/base/blocks/station_under.tscn), or "".
static func _scene_path(block: String) -> String:
	if block == "" or not block.contains(":"):
		return ""
	var path := "res://mods/%s/blocks/%s.tscn" % [block.get_slice(":", 0), block.get_slice(":", 1)]
	return path if ResourceLoader.exists(path) else ""


## The markers of a station's scene (core/blocks/ mouth, hall, platform, board), in the station's space.
func _read_scene(made: Dictionary, path: String) -> void:
	var packed := load(path) as PackedScene
	if packed == null:
		return
	var top := packed.instantiate()
	var stack: Array = [[top, Transform3D()]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var node: Node = it[0]
		var at: Transform3D = it[1]
		for c in node.get_children():
			var cat: Transform3D = at * (c as Node3D).transform if c is Node3D else at
			if c.has_method("marker"):
				var m: Dictionary = c.marker(cat)
				if str(m.get("kind", "")) in MARKER_KINDS:
					made["markers"][m["kind"]].append(m)
			stack.append([c, cat])
	var more = top.get("more")
	made["drop"] = float(top.get_meta("drop", more.get("drop", 0.0) if more is Dictionary else 0.0))
	made["scene"] = path
	# the stair, for under_at (Windows 94): the scene says where it runs, as the stand-in's own numbers
	var sr = top.get_meta("stair", {})
	if sr is Dictionary and not sr.is_empty():
		made["stair"] = sr
		made["twin"] = bool(top.get_meta("twin", false))      # item 235: the same stair turned half round, from the other platform
		made["ramp"] = float(top.get_meta("ramp", 0.0))
		made["gap"] = float(top.get_meta("gap", 0.0))
		var tk = top.get_meta("ticket", {})
		if tk is Dictionary and not tk.is_empty():
			made["ticket"] = tk                # item 352's ticket hall, in the right stair's space (core/trains.gd stair_way, item 409)
	top.free()


## Why a scene's station does not fit the land where it stands ("" if it does): its drop against the
## land over each mouth, to 0.3 m (the surround is 0.6 m thick, level with the land).
func _scene_misfit(made: Dictionary) -> String:
	var xf: Transform3D = made["xf"]
	for m: Dictionary in made["markers"]["mouth"]:
		var at: Vector3 = xf * (m["at"] as Transform3D).origin
		var land_drop := float(land.call(at.x, at.z)) - xf.origin.y
		if absf(land_drop - float(made["drop"])) > 0.3:
			return "is for a drop of %.2f m, the land at its mouth gives %.2f" % [made["drop"], land_drop]
	return ""


## The stand-in's markers, from the kind's "stand_in" and the land at the stair's top.
func _stand_in(made: Dictionary, form: Dictionary) -> void:
	var s: Dictionary = form.get("stand_in", {})
	var hs: Array = s.get("hall", [14.4, 5.0, 80.0])
	var hall := Vector3(float(hs[0]), float(hs[1]), float(hs[2]))
	var pl: Dictionary = s.get("platform", {})
	var edge := float(pl.get("edge", 4.2))
	var width := float(pl.get("width", 3.0))
	var ph := float(pl.get("height", 1.0))
	var ramp := float(pl.get("end_ramp", 4.0))
	var gap := float(pl.get("end_clear", 2.0))
	var sr: Dictionary = s.get("stair", {})
	var sw := float(sr.get("width", width))
	var slope := float(sr.get("slope", 0.5))
	var z0 := float(sr.get("from", 8.0))
	var margin := float(s.get("margin", 1.2))
	var xf: Transform3D = made["xf"]
	var x0 := edge + (width - sw) * 0.5
	var x1 := x0 + sw
	# the stair's top: on the land over its far end (the stand-in's stair reaches the land; the PC's scene says its drop)
	var guess := xf * Vector3((x0 + x1) * 0.5, 0.0, z0 + 10.0)
	var top := float(land.call(guess.x, guess.z)) - xf.origin.y
	var run := maxf(top - ph, 0.5) / slope
	var z1 := z0 + run
	var far := xf * Vector3((x0 + x1) * 0.5, 0.0, z1)
	top = float(land.call(far.x, far.z)) - xf.origin.y       # (once more, at the top it now reaches)
	run = maxf(top - ph, 0.5) / slope
	z1 = z0 + run
	made["drop"] = top                  # (the surround's top is level with the land there: no edge to trip on, the player does not step up)
	made["stand"] = {"hall": hall, "edge": edge, "width": width, "ph": ph, "ramp": ramp, "gap": gap, "margin": margin, "surround": float(s.get("surround", 1.5)),
		"color": str(s.get("color", "#9a9a98")), "board_color": str(s.get("board_color", "#202326")),
		"stair": {"x0": x0, "x1": x1, "z0": z0, "z1": z1, "y0": ph, "slope": slope, "top": top}}
	var mk: Dictionary = made["markers"]
	mk["hall"].append({"kind": "hall", "at": Transform3D(), "size": hall})
	var flat := hall.z - (ramp + gap) * 2.0
	mk["platform"].append({"kind": "platform", "at": Transform3D(Basis(), Vector3(edge, ph, 0.0)), "size": Vector2(flat, width)})
	mk["platform"].append({"kind": "platform", "at": Transform3D(Basis(Vector3.UP, PI), Vector3(-edge, ph, 0.0)), "size": Vector2(flat, width)})
	mk["mouth"].append({"kind": "mouth", "at": Transform3D(Basis(), Vector3((x0 + x1) * 0.5, top, (z0 + z1) * 0.5)), "size": Vector2(sw + margin * 2.0, run + margin * 2.0)})
	for sgn: float in [1.0, -1.0]:
		mk["board"].append({"kind": "board", "at": Transform3D(Basis(Vector3.UP, PI * 0.5 * sgn), Vector3(-sgn * (hall.x * 0.5 - 0.06), ph + 2.4, -hall.z * 0.25)), "size": Vector2(2.0, 0.6)})


## The stations and portal pieces whose place is in square k, under the square's `Lines` child
## (made if the box did not make one). {stations, portals, shapes}.
func build_stations(k: Vector2i, root: Node3D, o: Vector3, cell_size: float) -> Dictionary:
	_make(cell_size)
	var said := {"stations": 0, "portals": 0, "shapes": 0}
	var holder: Node3D = null
	for p: Dictionary in portals:
		if p["k"] != k:
			continue
		holder = _holder(root, holder)
		said["shapes"] += _build_portal(p, holder, o)
		said["portals"] += 1
	for s: Dictionary in stations:
		if s["k"] != k:
			continue
		if str(s.get("scene", "")) != "":
			# a scene's station (the PC's P2, Windows 94): stood on the line at its place, turned to the line
			var packed := load(str(s["scene"])) as PackedScene
			if packed == null:
				continue
			holder = _holder(root, holder)
			var made: Node3D = packed.instantiate()
			made.name = "Station_" + str(s["name"])
			var f: Transform3D = s["xf"]
			f.origin -= o
			made.transform = f
			holder.add_child(made)
			for n: Node in made.find_children("*", "Node3D", true, false):
				if n.has_meta("dry"):
					Dry.hold(n)          # (item 352: a station scene's own dry boxes, its passage under the tracks: core/dry.gd)
			said["stations"] += 1
			continue
		if s["stand"].is_empty():
			continue
		holder = _holder(root, holder)
		said["shapes"] += _build_stand_in(s, holder, o)
		said["stations"] += 1
	return said


static func _holder(root: Node3D, holder: Node3D) -> Node3D:
	if holder != null:
		return holder
	holder = root.get_node_or_null("Lines")
	if holder == null:
		holder = Node3D.new()
		holder.name = "Lines"
		root.add_child(holder)
	return holder


## A box `size` placed by `at` (its middle and turn, in the holder's space): solid in `body` unless
## body is null, drawn with outward faces into `st`.
static func _part(st: SurfaceTool, body: StaticBody3D, at: Transform3D, size: Vector3, col: Color) -> int:
	var h := size * 0.5
	var bx := at.basis
	for f: Array in [[Vector3.RIGHT, Vector3.UP, Vector3.BACK], [Vector3.LEFT, Vector3.UP, Vector3.FORWARD], [Vector3.UP, Vector3.BACK, Vector3.RIGHT],
			[Vector3.DOWN, Vector3.FORWARD, Vector3.RIGHT], [Vector3.BACK, Vector3.UP, Vector3.LEFT], [Vector3.FORWARD, Vector3.UP, Vector3.RIGHT]]:
		var n: Vector3 = f[0]
		var u: Vector3 = f[1]
		var v: Vector3 = f[2]
		var c := n * h
		var uu := u * h
		var vv := v * h
		_quad(st, at * (c - uu - vv), at * (c - uu + vv), at * (c + uu + vv), at * (c + uu - vv), (bx * n).normalized(), col)
	if body == null:
		return 0
	var shape := BoxShape3D.new()
	shape.size = size
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.transform = at
	body.add_child(cs)
	return 1


## A box from lo to hi in a frame `f` (the holder's space).
static func _span(st: SurfaceTool, body: StaticBody3D, f: Transform3D, lo: Vector3, hi: Vector3, col: Color) -> int:
	return _part(st, body, Transform3D(f.basis, f * ((lo + hi) * 0.5)), (hi - lo).abs(), col)


static func _commit(st: SurfaceTool, name: String, holder: Node3D, body: StaticBody3D) -> void:
	var mesh := ArrayMesh.new()
	st.commit(mesh)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.9
	if mesh.get_surface_count() > 0:
		mesh.surface_set_material(0, m)
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	holder.add_child(mi)
	if body != null:
		holder.add_child(body)


## The portal's stand-in headwall (P3 is its look): a slab over the box's roof and a block each
## side of the box, along the hole and 1.5 m past it, so the ragged edge of the ground is hidden.
func _build_portal(p: Dictionary, holder: Node3D, o: Vector3) -> int:
	var form: Dictionary = list[p["line"]]["form"]
	var box: Dictionary = form["box"]
	var pf: Dictionary = form.get("portal", {}) if form.get("portal") is Dictionary else {}
	var col := Color(str(pf.get("color", "#8f8d88")))
	var f: Transform3D = p["xf"]
	f.origin -= o
	var inner := float(box["inside_width"]) * 0.5 + float(box["wall"])
	var top := float(box["clear"]) + float(box["roof"])
	var out := inner + float(p["past"]) * 2.0
	var z1 := float(p["reach"]) + float(p["past"])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var body := StaticBody3D.new()
	body.name = "PortalWall"
	var n := 0
	n += _span(st, body, f, Vector3(-out, top, 0.0), Vector3(out, top + 0.5, z1), col)
	n += _span(st, body, f, Vector3(inner, -0.5, 0.0), Vector3(out, top, z1), col)
	n += _span(st, body, f, Vector3(-out, -0.5, 0.0), Vector3(-inner, top, z1), col)
	# Item 460: the precast U-trough in the open approach's slot (the ground's hole, -Z from the headwall out
	# `reach`): a floor, an upright retaining wall each side up to the land along the slot's edge (never lower
	# than the headwall), and a coping over each wall out to past the hole's edge. Drawn, and solid.
	var reach := slot_of(p)          # (the slot's length: the hole's, so the trough holds its sides all the way)
	var w: Transform3D = p.get("out", p["xf"])
	var g: Transform3D = w
	g.origin -= o
	var wall_top := top
	if land.is_valid():
		for sg: float in [-1.0, 1.0]:
			for i in 9:
				var at: Vector3 = w * Vector3(sg * out, 0.0, -reach * i / 8.0)
				wall_top = maxf(wall_top, float(land.call(at.x, at.z)) - w.origin.y)
	wall_top = minf(wall_top, top + 3.0)
	var bore := float(box["inside_width"]) * 0.5
	var tr := SurfaceTool.new()          # (drawn on its own: with a model, `st` is the headwall's solids only)
	tr.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tcol := Color(str(pf.get("trough_color", pf.get("color", "#8f8d88"))))
	n += _span(tr, body, g, Vector3(-inner, -0.5, -reach), Vector3(inner, -0.05, 0.0), tcol)                    # the floor
	for sg: float in [-1.0, 1.0]:
		n += _span(tr, body, g, Vector3(minf(sg * bore, sg * inner), -0.5, -reach), Vector3(maxf(sg * bore, sg * inner), wall_top, 0.0), tcol)   # a wall
		n += _span(tr, body, g, Vector3(minf(sg * bore, sg * out), wall_top, -reach), Vector3(maxf(sg * bore, sg * out), wall_top + 0.3, 0.0), tcol)   # its coping
	_commit(tr, "PortalTrough", holder, null)
	# P3: the look's headwall drawn in place of the grey boxes; the solids above stay as they are.
	var dm := _dress_mesh(pf) if str(pf.get("model", "")) != "" else null
	if dm == null:
		_commit(st, "Portal", holder, body)
		return n
	var mmi := Batch.many(dm, [f])
	mmi.name = "Portal"
	holder.add_child(mmi)
	holder.add_child(body)
	return n


## The stand-in station: the hall (floor, walls, roof open over the stair, the ends round the
## box's opening), two platforms with a ramp at each end, the stair up to the land, its well's
## walls and the surround on the street, and the boards.
func _build_stand_in(s: Dictionary, holder: Node3D, o: Vector3) -> int:
	var d: Dictionary = s["stand"]
	var form: Dictionary = list[s["line"]]["form"]
	var box: Dictionary = form["box"]
	var col := Color(str(d["color"]))
	var f: Transform3D = s["xf"]
	f.origin -= o
	var hall: Vector3 = d["hall"]
	var w := hall.x * 0.5
	var c := hall.y
	var l := hall.z * 0.5
	var t := float(box["wall"])
	var r := float(box["roof"])
	var bi := float(box["inside_width"]) * 0.5
	var edge: float = d["edge"]
	var pw: float = d["width"]
	# A flush boarding lip extends just the flat slab (mesh and solid together).
	# Waiting marks, the ramps, and the stair stay on the original platform.
	var platform: Dictionary = form.get("stand_in", {}).get("platform", {})
	var lips: Dictionary = platform.get("boarding_lip_by_block", {})
	var lip := float(lips.get(s["block"], 0.0))
	var ph: float = d["ph"]
	var ramp: float = d["ramp"]
	var gap: float = d["gap"]
	var sr: Dictionary = d["stair"]
	var x0: float = sr["x0"]
	var x1: float = sr["x1"]
	var z0: float = sr["z0"]
	var z1: float = sr["z1"]
	var top: float = sr["top"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var body := StaticBody3D.new()
	body.name = "Station"
	var n := 0
	n += _span(st, body, f, Vector3(-w - t, -t, -l), Vector3(w + t, 0.0, l), col)                 # the floor
	for sg: float in [1.0, -1.0]:
		n += _span(st, body, f, Vector3(sg * w, 0.0, -l), Vector3(sg * (w + t), c, l), col)     # the side walls
		for e: float in [1.0, -1.0]:                                                             # the ends, round the box's opening
			n += _span(st, body, f, Vector3(sg * bi, 0.0, e * l), Vector3(sg * (w + t), c + r, e * (l + t)), col)
		# the platforms, flat, and the ramp down to the floor at each end
		var flat := l - ramp - gap        # (and the floor clear past each ramp's foot, to the hall's end: a way off the track onto it)
		n += _span(st, body, f, Vector3(sg * (edge - lip), 0.0, -flat), Vector3(sg * (edge + pw), ph, flat), col)
		for e: float in [1.0, -1.0]:
			var len := sqrt(ramp * ramp + ph * ph)
			var b := Basis(Vector3.RIGHT, atan2(ph, ramp) * e)          # (its top falls from the platform's end to the floor at the hall's end)
			var mid := Vector3(sg * (edge + pw * 0.5), ph * 0.5, e * (flat + ramp * 0.5)) + b * Vector3(0.0, -0.15, 0.0)
			n += _part(st, body, Transform3D(f.basis * b, f * mid), Vector3(pw, 0.3, len), col)
	for e: float in [1.0, -1.0]:
		n += _span(st, body, f, Vector3(-bi, float(box["clear"]), e * l), Vector3(bi, c + r, e * (l + t)), col)   # the lintel over the box's opening
	# the roof, open over the stair
	n += _span(st, body, f, Vector3(-w - t, c, -l), Vector3(w + t, c + r, z0), col)
	n += _span(st, body, f, Vector3(-w - t, c, z1), Vector3(w + t, c + r, l), col)
	n += _span(st, body, f, Vector3(-w - t, c, z0), Vector3(x0, c + r, z1), col)
	n += _span(st, body, f, Vector3(x1, c, z0), Vector3(w + t, c + r, z1), col)
	# the stair: a ramp underfoot, from the platform up to the street
	var rise: float = top - ph
	var len2 := sqrt((z1 - z0) * (z1 - z0) + rise * rise)
	var b2 := Basis(Vector3.RIGHT, -atan2(rise, z1 - z0))
	var mid2 := Vector3((x0 + x1) * 0.5, (ph + top) * 0.5, (z0 + z1) * 0.5) + b2 * Vector3(0.0, -0.15, 0.0)
	var stair := StaticBody3D.new()
	stair.name = "StationStair"
	var sst := SurfaceTool.new()
	sst.begin(Mesh.PRIMITIVE_TRIANGLES)
	n += _part(sst, stair, Transform3D(f.basis * b2, f * mid2), Vector3(x1 - x0, 0.3, len2), col.darkened(0.15))
	# the well's walls, up to the street, and the surround on it: 1.5 m past the hole on every side
	var m: float = d["margin"]
	var sur: float = d["surround"]
	n += _span(st, body, f, Vector3(x0 - 0.25, ph, z0), Vector3(x0, top, z1), col)
	n += _span(st, body, f, Vector3(x1, c + r, z0), Vector3(x1 + 0.25, top, z1), col)
	var ox0 := x0 - m - sur
	var ox1 := x1 + m + sur
	var oz0 := z0 - m - sur
	var oz1 := z1 + m + sur
	var surround := StaticBody3D.new()
	surround.name = "StationSurround"
	var ust := SurfaceTool.new()
	ust.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part: Array in [[Vector3(ox0, top - 0.6, oz0), Vector3(x0 - 0.25, top, oz1)], [Vector3(x1 + 0.25, top - 0.6, oz0), Vector3(ox1, top, oz1)],
			[Vector3(x0 - 0.25, top - 0.6, oz0), Vector3(x1 + 0.25, top, z0)], [Vector3(x0 - 0.25, top - 0.6, z1), Vector3(x1 + 0.25, top, oz1)]]:
		n += _span(ust, surround, f, part[0], part[1], col)
	# the boards (dark panels, not solid: L5 writes on them)
	var bst := SurfaceTool.new()
	bst.begin(Mesh.PRIMITIVE_TRIANGLES)
	for bm: Dictionary in s["markers"]["board"]:
		var at: Transform3D = f * (bm["at"] as Transform3D)
		_part(bst, null, at, Vector3(bm["size"].x, bm["size"].y, 0.08), Color(str(d["board_color"])))
	_commit(st, "Station", holder, body)
	_commit(sst, "Stair", holder, stair)
	_commit(ust, "Surround", holder, surround)
	_commit(bst, "Boards", holder, null)
	return n


## Item 235: a hall's stairs, each as its stair dict (x0, x1, z0, z1, y0, slope, top); with `twin` a second,
## the same turned half round about the hall's middle ("turn": true: in its own space x and z are negated).
static func stairs_of(sr: Dictionary, twin: bool) -> Array:
	if sr.is_empty():
		return []
	var out: Array = [sr]
	if twin:
		var t := sr.duplicate()
		t["turn"] = true
		out.append(t)
	return out


## A point in a hall's space, in the space of stair `sr` (turned half round for a twin).
static func stair_space(sr: Dictionary, q: Vector3) -> Vector3:
	return Vector3(-q.x, q.y, -q.z) if sr.get("turn", false) else q


## Under a station's hall (or on its stair, in the well): {line, station, floor, roof}, else {}.
func _hall_at(p: Vector3) -> Dictionary:
	if _idx_under_n != _under.size() or _idx_halls_n != halls.size():
		_index()
	return _hall_in(p, _idx_halls.get(Vector2i(floori(p.x / IDX_CELL), floori(p.z / IDX_CELL)), PackedInt32Array()))


## _hall_at() over the halls `near` (indices into halls, in order).
func _hall_in(p: Vector3, near: PackedInt32Array) -> Dictionary:
	for i: int in near:
		var h: Dictionary = halls[i]
		var q: Vector3 = (h["inv"] as Transform3D) * p
		var size: Vector3 = h["size"]
		if absf(q.z) > size.z * 0.5 or absf(q.x) > size.x * 0.5:
			continue
		var fl := 0.0
		var roof := size.y
		var sr: Dictionary = h["stair"]
		var on_stair := false
		for s2: Dictionary in h.get("stairs", [sr] if not sr.is_empty() else []):
			var qs := stair_space(s2, q)
			if qs.x >= float(s2["x0"]) and qs.x <= float(s2["x1"]) and qs.z >= float(s2["z0"]) and qs.z <= float(s2["z1"]):
				on_stair = true
				fl = float(s2["y0"]) + (qs.z - float(s2["z0"])) * float(s2["slope"])
				roof = maxf(size.y, float(s2["top"]) + 2.0)
				break
		if not on_stair and not sr.is_empty() and absf(q.x) >= float(sr["x0"]) - 0.01:
			var flat := size.z * 0.5 - float(h["ramp"]) - float(h["gap"])
			fl = float(sr["y0"]) * clampf(1.0 - (absf(q.z) - flat) / maxf(float(h["ramp"]), 0.01), 0.0, 1.0)      # (a platform, its end ramps, the floor past them)
		if q.y >= fl - 0.3 and q.y <= roof:
			return {"line": h["line"], "station": h["station"], "floor": (h["xf"] as Transform3D).origin.y + fl, "roof": (h["xf"] as Transform3D).origin.y + roof}
	return {}
