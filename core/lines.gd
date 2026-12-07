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
##       "headway": 40, "speed": 22 }          (both optional: the kind's are used)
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

## Every line read: name -> {
##   "name", "title", "kind" (the kind's id), "form" (the kind's file),
##   "run": PackedVector3Array (x, the rail's floor, z),
##   "dist": PackedFloat32Array (metres along the run to each place),
##   "length", "lie": [[how, from place, to place], ...],
##   "stations": [{name, title, at, block, dist}], "headway", "speed" }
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
				_under.append([name, a, b, half, float(box["clear"]), float(box["roof"]), r])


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
		"headway": float(rec.get("headway", form.get("headway", 40.0))), "speed": float(rec.get("speed", form.get("speed", 22.0)))}


## The place on a line this far along it (metres), the rail's floor's height in y.
func place_at(name: String, along: float) -> Vector3:
	var line: Dictionary = list[name]
	var dist: PackedFloat32Array = line["dist"]
	var run: PackedVector3Array = line["run"]
	along = clampf(along, 0.0, line["length"])
	var n := dist.bsearch(along, true) - 1
	n = clampi(n, 0, run.size() - 2)
	var span := dist[n + 1] - dist[n]
	return run[n].lerp(run[n + 1], 0.0 if span <= 0.0 else (along - dist[n]) / span)


## How the line lies this far along it: "open", "deck" or "under".
func lie_at(name: String, along: float) -> String:
	var line: Dictionary = list[name]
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
	var q := Vector2(p.x, p.z)
	for u: Array in _under:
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
