extends Node
## Check: every drawn junction stands on something solid (item 79; walaby, 2026-12-06 20:15:
## "intersections outside the city lose collision").
##     godot --headless --path . -- --host --junctionsolid --map=base:region [--port=N]
##     ... --junctionsolid-only=N        the first N junctions' squares only (a quick look)
##     ... --junctionsolid-way=live      built live only (--bake=off's way); =file: read from files only
##     ... --junctionsolid-fault         every kept file it writes loses its street's convex solids
##                                       (kerbs, pavements, decks; made after it is written): it must FAIL;
##                                       with -drive: the ground's solid off in each junction's squares
##     ... --junctionsolid-drive[=all]   the loader running as in a game: a person and a car at every
##                                       country junction (=all: every junction); see _drive_all
##     ... --junctionsolid-part=i/n      with -drive: every n-th junction from the i-th (several side
##                                       by side, each with --solo and its own --bake-dir=)
## Every junction the ways draw (core/ways.gd, junction_records, "drawn") is taken in turn, with
## the loader held: the square that draws it and every square a point of it lies in are built
## with the loader's own steps up to their street things (core/city.gd, _build_step), then:
##   the surface: a ray down at the junction's place and at each piece of its ground (each
##     outline's middle and its corners pulled a quarter in) must meet a solid no lower than
##     LOW under the drawn surface (city.height + LIFT): a car's wheels or a person's feet there;
##   each kerbed corner: a ray down at the middle of its pavement (half way from the kerb's arc
##     to the back corner) must meet a solid no lower than the drawn pavement less PAVE_LOW
##     (the pavement's own solid, not the ground under it), and at the kerb's line, a solid.
## Built both ways: live (the kept city off) and read from the square's file (the kept city
## on; a square with no file yet is built whole once, so that it writes one, and built again).
## A square that was meant to be read and was not is counted as such ("not read").
## Prints JSOLID lines (counts by way, by town and country, the first of each kind of fault)
## and ends JSOLID: PASS or JSOLID: FAIL (n of m).

const Baked := preload("res://core/baked.gd")

const LOW := 0.5           # the surface: a solid this far under the drawn surface at most
const PAVE_LOW := 0.12     # a kerbed corner's pavement: its solid this far under the drawn top at most
const ABOVE := 1.6         # rays start this far over the drawn surface (a deck overhead is higher)
const BATCH := 24          # junctions a round: their squares built, rayed, taken down

var main: Node
var city: Node
var failed: Array = []
var said := 0
var only := 0
var ways_asked: Array = ["live", "file"]
var fault := false
var drive := ""                          # --junctionsolid-drive[=country|all]: the loader running, a car and a person at each junction
var part := [0, 1]                       # --junctionsolid-part=i/n: every n-th junction from the i-th (runs side by side)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--junctionsolid-only="):
			only = int(a.get_slice("=", 1))
		elif a.begins_with("--junctionsolid-way="):
			ways_asked = [a.get_slice("=", 1)]
		elif a == "--junctionsolid-fault":
			fault = true
		elif a.begins_with("--junctionsolid-drive"):
			drive = a.get_slice("=", 1) if a.contains("=") else "country"
		elif a.begins_with("--junctionsolid-part="):
			part = [int(a.get_slice("=", 1).get_slice("/", 0)), int(a.get_slice("=", 1).get_slice("/", 1))]
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	if city.ways == null or city.ways.list.is_empty():
		_verdict("the map", false, "the map %s has no ways (run it with --map=base:region)" % main.map_id)
		_end()
		return
	var jr = city.ways.junction_records()
	var jobs: Array = []                     # [the square that draws it (or its place's), record]
	var keys: Array = city.ways._junctions_in.keys()
	keys.sort()
	var drawn := 0
	for k: Vector2i in keys:
		for rec: Dictionary in city.ways._junctions_in[k]:
			jobs.append([k, rec])
			drawn += 1
	var rest: Array = []
	for j in jr.records:
		var rec: Dictionary = jr.records[j]
		if not rec.get("drawn", false):
			rest.append([_square_of(rec["at"]), rec])
	rest.sort_custom(func(a, b): return a[0] < b[0])
	jobs.append_array(rest)
	if only > 0:
		jobs = jobs.slice(0, only)
	print("JSOLID junctions: %d records, %d drawn as one piece (in %d squares), %d drawn by their ways' stretches; asked: %d" % [jr.records.size(), drawn, keys.size(), rest.size(), jobs.size()])
	if drive != "":
		await _drive_all(jobs)
		_end()
		return
	city.set_physics_process(false)          # the loader held: nothing builds or takes down a square but this tool
	var me: Node3D = main.local_player()
	me.global_position = Vector3(0, 900, 0)  # (out of the way: the player stands on nothing it is asked about)
	if me is RigidBody3D or me is CharacterBody3D:
		me.set_physics_process(false)
	# Every square the loader had built is taken down: each is built here as asked.
	for k in city.cells.keys() + city._open.keys():
		var cell = city.cell_at(k)
		if cell == null:
			continue
		if cell.has("building"):
			city._drop_build(k)
		elif cell["root"] != null:
			city._unload(k)
	_free_pile()
	await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	for way: String in ways_asked:
		await _round(way, jobs)
		print("JSOLID %s: done in %.1f s" % [way, (Time.get_ticks_msec() - t0) / 1000.0])
	city.bake = true
	city.set_physics_process(true)
	_end()


func _end() -> void:
	print("JSOLID: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("JSOLID %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


func _free_pile() -> void:
	while not city._to_free.is_empty():
		city._free_one()


## What to ask of one junction: [{at: Vector2, kind: "surface" | "pavement" | "kerb", floor: y, corner}].
func _samples(rec: Dictionary) -> Array:
	var out: Array = []
	var at: Vector2 = rec["at"]
	var lift: float = city.ways.LIFT
	out.append({"at": at, "kind": "surface", "y": city.height(at.x, at.y) + lift, "what": "middle"})
	for arm: Dictionary in rec["arms"]:      # along each arm, on its middle line: where a car comes in
		var u: Vector2 = arm["dir"]
		for d in [3.0, 8.0]:
			if d < float(arm["reach"]) - 1.0:
				var p: Vector2 = at + u * d
				out.append({"at": p, "kind": "surface", "y": city.height(p.x, p.y) + lift, "what": "arm to %s at %d m" % [arm["to"], d]})
	if not rec.get("drawn", false):
		return out
	var polys: Array = []
	for piece: Dictionary in rec["pieces"]:
		polys.append(piece["outline"])
	if rec["through"]:
		var strip: PackedVector2Array = city.ways._through_strip(rec)
		var cut: Array = []
		for poly: PackedVector2Array in polys:
			cut.append_array(Geometry2D.clip_polygons(poly, strip))
		polys = cut
	for poly: PackedVector2Array in polys:
		if absf(city.ways._area2(poly)) < 0.01:
			continue
		var mid := Vector2.ZERO
		for q in poly:
			mid += q
		mid /= poly.size()
		if Geometry2D.is_point_in_polygon(mid, poly):
			out.append({"at": mid, "kind": "surface", "y": city.height(mid.x, mid.y) + lift, "what": "piece's middle"})
		for q in poly:
			var p := q.lerp(mid, 0.25)
			if Geometry2D.is_point_in_polygon(p, poly):
				out.append({"at": p, "kind": "surface", "y": city.height(p.x, p.y) + lift, "what": "piece's corner"})
	if not city.ways.corner_pieces:
		return out
	for c: Dictionary in rec["corners"]:
		if c["kind"] != "corner":
			continue
		var pair: Array = city.ways._corner_arms(rec, c)
		if pair.is_empty():
			continue
		var arc: PackedVector2Array = c["arc"]
		if arc.is_empty():
			continue
		var kerb_at: Vector2 = arc[arc.size() / 2]
		var back: Vector2 = c["back"]
		var hw := (float(pair[0]["kerb_h"]) + float(pair[1]["kerb_h"])) * 0.5
		if city.ways.ramped(rec) and (int(pair[0]["way"]) >= 0) != (int(pair[1]["way"]) >= 0):
			hw = 0.0                         # (a corner with ramps is level with the road: ways.gd, _ramp_corners; walked by tools/oxgate_corners.gd)
		var kw := (float(pair[0]["kerb_w"]) + float(pair[1]["kerb_w"])) * 0.5
		var away := (back - kerb_at)
		if away.length() < kw + 0.3:
			continue                         # (a pavement too narrow to stand a ray in)
		var walk_at := kerb_at + away.normalized() * (kw + (away.length() - kw) * 0.5)
		out.append({"at": walk_at, "kind": "pavement", "y": city.height(walk_at.x, walk_at.y) + lift + hw, "what": "corner %d-%d's pavement" % [c["i"], c["j"]]})
		var k_in := kerb_at + away.normalized() * (kw * 0.5)
		out.append({"at": k_in, "kind": "kerb", "y": city.height(k_in.x, k_in.y) + lift + hw, "what": "corner %d-%d's kerb" % [c["i"], c["j"]]})
	return out


func _square_of(p: Vector2) -> Vector2i:
	return Vector2i(roundi(p.x / city.cell_size), roundi(p.y / city.cell_size))


## Build square k up to and with its street things; way "file": from its file (built whole first
## if it has none). Returns "" or why it could not be built as asked.
func _build(k: Vector2i, way: String) -> String:
	var after: int = city.BUILD_PIECES.find("street things")
	city.bake = way == "file"
	var cell = city.cell_at(k)
	if cell == null:
		return "no square"
	if way == "file":
		var p: String = Baked.path_of(city, k)
		var data = Baked.load_file(p)
		if data == null or str(data.stamp) != Baked.expected(city, k):
			var kept0: int = city.bake_stats["kept"]
			city._load(k)                    # (whole: it writes its file at "trees", if it has a street to keep)
			city._unload(k)
			_free_pile()
			if city.bake_stats["kept"] == kept0:
				_nothing_kept[k] = true      # (nothing to keep: a square whose ways draw nothing here)
			if fault and _make_fault(p):
				_faulted += 1
	while true:
		var b: Dictionary = cell.get("building", {})
		if not b.is_empty() and int(b["stage"]) > after:
			break
		if cell["root"] != null:
			break
		city._build_step(k)
	if way == "file" and cell.has("building") and cell["building"].get("file") == null and not _nothing_kept.has(k):
		return "not read"
	return ""


static var _faulted := 0
static var _nothing_kept := {}
var _live_solids := {}
var _compared := {}


## Every solid of square k as built so far: one line a shape (its body's name and layer, whether
## it is off, where it is to the centimetre, its kind and size or its points), sorted.
func _solids(k: Vector2i) -> Array:
	var cell = city.cell_at(k)
	var root: Node3D = cell["building"]["root"] if cell.has("building") else cell["root"]
	var out: Array = []
	if root == null:
		return out
	for n in root.find_children("*", "CollisionShape3D", true, false):
		var cs := n as CollisionShape3D
		var body := cs.get_parent() as CollisionObject3D
		var sh := cs.shape
		var what := ""
		if sh is ConvexPolygonShape3D:
			var pts: PackedVector3Array = (sh as ConvexPolygonShape3D).points
			var mid := Vector3.ZERO
			for q in pts:
				mid += q
			what = "convex %d %s" % [pts.size(), (mid / maxi(1, pts.size())).snapped(Vector3.ONE * 0.01)]
		elif sh is BoxShape3D:
			what = "box %s" % (sh as BoxShape3D).size.snapped(Vector3.ONE * 0.01)
		elif sh is ConcavePolygonShape3D:
			var f := (sh as ConcavePolygonShape3D).get_faces()
			var sum := 0.0
			for q in f:
				sum += q.y
			what = "concave %d %.2f" % [f.size(), sum / maxi(1, f.size())]
		else:
			what = sh.get_class() if sh != null else "none"
		out.append("%s %s %s %s %s" % [body.name if body != null else "-", body.collision_layer if body != null else -1, cs.disabled, cs.global_position.snapped(Vector3.ONE * 0.01), what])
	out.sort()
	return out


func _differ(a: Array, b: Array) -> String:
	if a == b:
		return ""
	var only_a: Array = a.filter(func(x): return not b.has(x))
	var only_b: Array = b.filter(func(x): return not a.has(x))
	return "%d solids live, %d from the file; only live: %s; only from the file: %s" % [a.size(), b.size(), str(only_a.slice(0, 3)), str(only_b.slice(0, 3))]


## The made fault: a kept file's kerbs' and pavements' solids (convex shapes of the street piece) taken out.
func _make_fault(path: String) -> bool:
	var got = Baked.load_file(path)
	if got == null:
		return false
	var drop := {}
	for i in got.street.size():
		var rec: Dictionary = got.street[i]
		if rec.has("shape") and rec["shape"][0] == "convex":
			drop[i] = true
	if drop.is_empty():
		return false
	# (a shape is a leaf: taking it out moves later nodes' parents down)
	var keep: Array = []
	var new_of := {}
	for i in got.street.size():
		if drop.has(i):
			continue
		var rec: Dictionary = got.street[i].duplicate()
		var p := int(rec["parent"])
		if p >= 0:
			rec["parent"] = new_of[p]
		new_of[i] = keep.size()
		keep.append(rec)
	var rows := {}
	for key in got.street_rows:
		var e: Array = got.street_rows[key]
		if new_of.has(int(e[0])) and new_of.has(int(e[2])):
			rows[key] = [new_of[int(e[0])], e[1], new_of[int(e[2])]]
	got.street = keep
	got.street_rows = rows
	Baked.save(got, path)
	if _faulted < 3:
		print("JSOLID fault: %d solid shapes taken out of %s" % [drop.size(), path.get_file()])
	return true


func _take_down(k: Vector2i) -> void:
	var cell = city.cell_at(k)
	if cell == null:
		return
	if cell.has("building"):
		city._drop_build(k)
	elif cell["root"] != null:
		city._unload(k)


func _round(way: String, jobs: Array) -> void:
	var counts := {"junctions": 0, "town": 0, "country": 0, "samples": 0, "bad": 0}
	var by_kind := {}                        # fault kind -> [count, town, country]
	var bad_junctions := {"town": 0, "country": 0}
	var not_read := 0
	var shown := 0
	var solids_differ := 0
	var sunk := 0
	var worst_gap: Array = [-INF, ""]
	var space := (city.get_viewport() as Viewport).world_3d.direct_space_state
	var i := 0
	while i < jobs.size():
		var part: Array = jobs.slice(i, i + BATCH)
		i += BATCH
		var need := {}
		var plans: Array = []
		for job: Array in part:
			var k: Vector2i = job[0]
			need[k] = true
			var ss := _samples(job[1])
			for s: Dictionary in ss:
				need[_square_of(s["at"])] = true
			plans.append([k, job[1], ss])
		for k: Vector2i in need:
			var why := _build(k, way)
			if why == "not read":
				not_read += 1
		await get_tree().physics_frame
		await get_tree().physics_frame
		for k: Vector2i in need:
			var sig := _solids(k)
			if way == "live":
				_live_solids[k] = sig
			elif _live_solids.has(k) and not _compared.has(k):
				_compared[k] = true
				var why := _differ(_live_solids[k], sig)
				if why != "":
					solids_differ += 1
					if solids_differ <= 10:
						print("JSOLID solids differ in %s (%s): %s" % [k, city.cell_at(k)["block_id"], why])
		for plan: Array in plans:
			var rec: Dictionary = plan[1]
			var place := "country" if not city.cells.has(_square_of(rec["at"])) else "town"
			counts["junctions"] += 1
			counts[place] += 1
			var bad := false
			for s: Dictionary in plan[2]:
				counts["samples"] += 1
				var at: Vector2 = s["at"]
				var y: float = s["y"]
				var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, y + ABOVE, at.y), Vector3(at.x, y - 4.0, at.y))
				var hit := space.intersect_ray(q)
				var got_y: float = (hit["position"] as Vector3).y if not hit.is_empty() else NAN
				var kind := ""
				if not hit.is_empty() and s["kind"] == "surface":
					var gap: float = y - got_y            # the drawn surface over the solid under it
					if gap > 0.2:
						sunk += 1
					if gap > worst_gap[0]:
						worst_gap = [gap, "%s (%.1f, %.1f), %s, junction %s" % [place, at.x, at.y, s["what"], rec["key"]]]
				if hit.is_empty() or got_y < y - LOW - (0.3 if s["kind"] != "surface" else 0.0):
					kind = "%s: no solid" % s["kind"]
				elif s["kind"] == "pavement" and city.ways.kerb_solid and got_y < y - PAVE_LOW:
					kind = "pavement: only the ground under it"
				if kind != "":
					bad = true
					counts["bad"] += 1
					if not by_kind.has(kind):
						by_kind[kind] = [0, 0, 0]
					by_kind[kind][0] += 1
					by_kind[kind][1 if place == "town" else 2] += 1
					if shown < 25:
						shown += 1
						print("JSOLID %s fault: %s at %s (%.1f, %.1f), the %s, drawn %.2f, %s; junction %s of square %s, %s" % [way, kind, place, at.x, at.y, s["what"], y,
							"nothing hit" if hit.is_empty() else "hit %.2f on %s" % [got_y, _name_of(hit)], rec["key"], plan[0], city.cell_at(plan[0])["block_id"] if city.cell_at(plan[0]) != null else "?"])
			if bad:
				bad_junctions[place] += 1
		for k: Vector2i in need:
			_take_down(k)
		_free_pile()
		await get_tree().physics_frame
		if (i / BATCH) % 20 == 0:
			print("JSOLID %s: %d of %d junctions" % [way, mini(i, jobs.size()), jobs.size()])
	print("JSOLID %s gaps: %d surface rays met their solid more than 0.2 m under the drawn surface; the most %.2f m, at %s" % [way, sunk, worst_gap[0], worst_gap[1]])
	print("JSOLID %s counts: %d junctions (%d town, %d country), %d rays; junctions with a fault: %d town, %d country; by kind: %s; squares not read from a file: %d" % [
		way, counts["junctions"], counts["town"], counts["country"], counts["samples"], bad_junctions["town"], bad_junctions["country"], str(by_kind), not_read])
	_verdict("%s: every junction's surface and corners solid" % way, counts["bad"] == 0 and counts["junctions"] > 0,
		"%d of %d rays at %d junctions found no solid where one is drawn" % [counts["bad"], counts["samples"], counts["junctions"]])
	if way == "file":
		_verdict("file: the same solids as built live", solids_differ == 0 and not _compared.is_empty(), "%d of %d squares' solids differ" % [solids_differ, _compared.size()])
		_verdict("file: every square read from its file", not_read == 0, "%d squares built live that were to be read" % not_read)


func _name_of(hit: Dictionary) -> String:
	var c = hit.get("collider")
	if c is Node:
		var n := c as Node
		var p := n.get_parent()
		return "%s/%s" % [p.name if p != null else "", n.name]
	return "?"


# --- the drive: the loader running as in a game -------------------------------------------

## Each junction (in the country, or all), the loader running and the kept city as the game has
## it: the player is put on the junction and waits for its squares (as a player arriving does);
## stands on the middle of each kerbed corner's pavement (or, with none, 3 m along an arm) and
## its height is printed (a probe: a person is held at the ground's height even with its solid
## off, so it is not judged); then the player steps aside, and an empty car is set rolling at 10 m/s along an arm,
## from 15 m out, through the junction's middle and 15 m on: its middle must never be more than
## FALL under the ground there. A car that is stopped by something (a post, a kerb) is no fault.
const FALL := 1.0
const SPEED := 10.0

func _drive_all(jobs: Array) -> void:
	var me: Node3D = main.local_player()
	var asked: Array = []
	for n in jobs.size():
		var rec: Dictionary = jobs[n][1]
		var place := "country" if not city.cells.has(_square_of(rec["at"])) else "town"
		if (drive == "all" or place == "country") and n % int(part[1]) == int(part[0]):
			asked.append(jobs[n])
	print("JSOLID drive: %d junctions (%s, part %d of %d)" % [asked.size(), drive, int(part[0]) + 1, int(part[1])])
	var counts := {"junctions": 0, "late": 0, "person": 0, "car": 0, "drops": 0, "drives": 0}
	var shown := 0
	var t0 := Time.get_ticks_msec()
	var n := 0
	for job: Array in asked:
		n += 1
		var rec: Dictionary = job[1]
		var at: Vector2 = rec["at"]
		counts["junctions"] += 1
		me.teleport(Vector3(at.x, city.height(at.x, at.y) + 1.0, at.y))
		# Where the person stands, and where the car runs.
		var stands: Array = []
		for s: Dictionary in _samples(rec):
			if s["kind"] == "pavement":
				stands.append(s)
		if stands.is_empty():
			for s: Dictionary in _samples(rec):
				if s["kind"] == "surface" and str(s["what"]).begins_with("arm"):
					stands.append(s)
					break
		var arm: Dictionary = rec["arms"][0]
		for a: Dictionary in rec["arms"]:
			if float(a["reach"]) > float(arm["reach"]):
				arm = a
		var u: Vector2 = arm["dir"]
		var out := minf(15.0, float(arm["reach"]) - 1.0)
		var from := at + u * out
		var to := at - u * 15.0
		var need: Array = [_square_of(at), _square_of(from), _square_of(to)]
		for s: Dictionary in stands:
			need.append(_square_of(s["at"]))
		var waited := 0.0
		while waited < 10.0:
			var ready := true
			for k: Vector2i in need:
				if not city.is_loaded(k):
					ready = false
			if ready:
				break
			await get_tree().physics_frame
			waited += 1.0 / Engine.physics_ticks_per_second
		if waited >= 10.0:
			counts["late"] += 1
			print("JSOLID drive late: junction %s at (%.0f, %.0f): its squares not built in 10 s" % [rec["key"], at.x, at.y])
			continue
		if fault:                            # (the drive's made fault: the ground's solid off in the junction's squares)
			for k: Vector2i in need:
				var cell = city.cell_at(k)
				var root = cell["root"] if cell != null else null
				if root != null and root.get_node_or_null("Ground") != null:
					for cs in root.get_node("Ground").find_children("*", "CollisionShape3D", false, false):
						cs.disabled = true
			await _frames(2)
		# The person.
		for s: Dictionary in stands:
			var p: Vector2 = s["at"]
			counts["drops"] += 1
			me.teleport(Vector3(p.x, float(s["y"]) + 0.6, p.y))
			await _frames(45)                # (0.75 s: time to fall well past the line if nothing holds them; 24 frames was too short to fail)
			var low: float = me.global_position.y - float(s["y"])
			if fault and counts["drops"] <= 3:
				print("JSOLID drive (fault) person: %.2f m over the drawn surface, on the floor %s, velocity %s" % [low, me.is_on_floor() if me is CharacterBody3D else "?", me.velocity if me is CharacterBody3D else "?"])
			if low < -0.35:
				counts["person"] += 1
				if shown < 25:
					shown += 1
					print("JSOLID drive fault: a person at the %s of junction %s (%.1f, %.1f) stands %.2f m under it (on %s)" % [s["what"], rec["key"], p.x, p.y, low, _under(Vector3(p.x, float(s["y"]), p.y))])
		var aside := at + Vector2(-u.y, u.x) * 25.0
		me.teleport(Vector3(aside.x, city.height(aside.x, aside.y) + 1.0, aside.y))
		# The car.
		counts["drives"] += 1
		var y0: float = city.height(from.x, from.y)
		var head := Vector3(-u.x, 0.0, -u.y)
		var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.z)), Vector3(from.x, y0 + 0.6, from.y)), "transient": true})
		car.autopilot = true
		await _frames(12)
		car.linear_velocity = head * SPEED
		car.set("_last_vel", head * SPEED)
		var deepest := INF
		var where := Vector3.ZERO
		for i in int((out + 15.0) / SPEED * Engine.physics_ticks_per_second):
			await get_tree().physics_frame
			var c: Vector3 = car.global_position
			var d: float = c.y - city.height(c.x, c.z)
			if d < deepest:
				deepest = d
				where = c
		if deepest < -FALL:
			counts["car"] += 1
			if shown < 25:
				shown += 1
				print("JSOLID drive fault: a car through junction %s (%.1f, %.1f) fell %.2f m under the ground at (%.1f, %.1f) (there: %s)" % [rec["key"], at.x, at.y, -deepest, where.x, where.z, _under(Vector3(where.x, city.height(where.x, where.z), where.z))])
		car.queue_free()
		if n % 25 == 0:
			print("JSOLID drive: %d of %d junctions, %.0f s" % [n, asked.size(), (Time.get_ticks_msec() - t0) / 1000.0])
	print("JSOLID drive counts: %d junctions, %d not built in time; a person dropped %d times, %d under the surface; %d cars, %d fell through; %.0f s; bake %s" % [counts["junctions"], counts["late"], counts["drops"], counts["person"], counts["drives"], counts["car"], (Time.get_ticks_msec() - t0) / 1000.0, city.bake_stats])
	# (A probe, not a verdict: with the ground's solid off a person still stood at the ground's
	# height, on the floor, so it could not be made to fail; Iteration 227.)
	print("JSOLID drive person (a probe, not judged): %d of %d drops under the surface" % [counts["person"], counts["drops"]])
	_verdict("drive: no car falls through a junction", counts["car"] == 0 and counts["drives"] > 0, "%d of %d cars fell more than %.1f m under the ground" % [counts["car"], counts["drives"], FALL])
	_verdict("drive: every junction's squares built", counts["late"] == 0, "%d junctions' squares not built in 10 s" % counts["late"])


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


## What a ray down at a place meets, and whether that square is built and its ground solid.
func _under(p: Vector3) -> String:
	var space := (city.get_viewport() as Viewport).world_3d.direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * ABOVE, p + Vector3.DOWN * 4.0))
	var k := _square_of(Vector2(p.x, p.z))
	var cell = city.cell_at(k)
	var state := "no square" if cell == null else "built" if cell["root"] != null else ("building %s" % city.BUILD_PIECES[int(cell["building"]["stage"])]) if cell.has("building") else "not built"
	return "%s; square %s %s" % ["nothing" if hit.is_empty() else "%s at %.2f" % [_name_of(hit), (hit["position"] as Vector3).y], k, state]
