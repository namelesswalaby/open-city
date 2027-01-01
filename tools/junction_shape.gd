extends Node
## Development tool: the junction's record (core/junctions.gd; Ada's design, DEVLOG,
## Iteration 159, Part 1), read and nothing drawn. Both copies run it, the host and a guest:
##     host:  godot --headless --path . -- --host --jshape --map=base:region --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --jshape --map=base:region --port=24611
## (the guest only works out its own record and sends its hash; without one, check 6 fails;
## --jshape-alone on the host does not wait 90 s for one).
## Checks 1 to 5 and 7 are asked of junctions made here on stub maps, from the design's
## table; 2 to 5 again of every junction on the map the game is on; 8 of that map, which must
## be base:region.
##   1. the sums: every mouth, join, corner point, radius, tangent and back corner of the
##      seven junctions in the design's table within 0.01 m of its numbers, and the outline's
##      area at the mouths of its six meetings within 0.5 m2; and wait_at() and inside()
##      reading the record (inside half a metre short of a join, outside a metre past it; a
##      meeting's middle inside, a through road's middle outside) (its arcs and ours are drawn in
##      pieces a little differently) (--jshape-break-radius: corner_radius ignored: FAIL)
##   2. the mouth by brute force: no point of any join's line, every 0.05 m, lies in another
##      arm's lanes (--jshape-break-mouth: a mouth as the widest half-width, and the join
##      from it alone, not pushed out to the back corner: FAIL)
##   3. the outline goes round once: seen from its place no edge turns back, and its
##      triangles' area is the outline's to 0.1 m2 (--jshape-break-outline: one arm crossed
##      the wrong way: FAIL)
##   4. the arc is true: both tangent points r from the arc's centre to 1 mm
##      (--jshape-break-arc: the tangent as r tan(a/2): FAIL)
##   5. a slot is on a pavement or a verge: none within 0.3 m of any arm's lanes or of the
##      ground's outline; each turned about the vertical only (--jshape-break-slot: FAIL)
##   6. the same on every machine: the record hashed, equal on the host and the guest
##      (--jshape-break-guest on the guest: FAIL)
##   7. through or meeting: a slip onto a motorway and a side road onto a main road are
##      through; four streets with lights and the six-arm corner are meetings; the circle's
##      junctions are through exactly where the circle outranks every road joining it and
##      has no lights, meetings elsewhere (the design said meetings: N3 as written says
##      otherwise where a lower road joins; DEVLOG, Iteration 168)
##      (--jshape-break-through: nothing is through: FAIL)
##   8. on the real map: every junction of three arms or more has a record, with no fault in
##      2 to 5; and N11's count, the pairs whose grounds come within 4 m, printed
## Ends with JSHAPE: PASS or JSHAPE: FAIL (n), and exits 0 only on a PASS: all eight verdicts said, none a FAIL
## (--jshape-break-verdict: the seventh is worked out and not said, as a check cut short would leave it: FAIL, exit 1).

const Ways := preload("res://core/ways.gd")
const Junctions := preload("res://core/junctions.gd")

const VERDICTS := 8

var main: Node
var failed := 0
var said := 0
var guest_digest := ""
var args: PackedStringArray


func run(m: Node) -> void:
	main = m
	args = OS.get_cmdline_user_args()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if not multiplayer.is_server():
		await _guest_half()
		return
	var began := Time.get_ticks_msec()
	_stub_checks()
	while not main.in_game or main.city == null:
		await get_tree().physics_frame
	var real := _junctions(main.city)
	_map_checks(real)
	# 6. The guest's hash (it joins and sends it; up to 60 s).
	var waited := 0.0
	while guest_digest == "" and waited < (0.0 if args.has("--jshape-alone") else 90.0):
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	var mine: String = real.digest()
	print("JSHAPE host digest %s; guest %s (after %.1f s)" % [mine, guest_digest if guest_digest != "" else "none", waited])
	_say(guest_digest != "" and guest_digest == mine, "6. the same on every machine: %d records hashed, host %s, guest %s" % [real.records.size(), mine.left(12), guest_digest.left(12) if guest_digest != "" else "(no guest reported)"])
	print("JSHAPE took %.1f s" % ((Time.get_ticks_msec() - began) / 1000.0))
	var passed := failed == 0 and said == VERDICTS
	print("JSHAPE: PASS (%d verdicts)" % said if passed else "JSHAPE: FAIL (%d of %d verdicts)" % [failed + (VERDICTS - said), VERDICTS])
	get_tree().quit(0 if passed else 1)


func _junctions(city) -> RefCounted:
	var j: RefCounted = Junctions.new()
	j.ignore_radius = args.has("--jshape-break-radius")
	j.break_mouth = args.has("--jshape-break-mouth")
	j.break_arc = args.has("--jshape-break-arc")
	j.break_slot = args.has("--jshape-break-slot")
	j.never_through = args.has("--jshape-break-through")
	j.break_outline = args.has("--jshape-break-outline")
	j.setup(city)
	return j


func _say(ok: bool, what: String) -> void:
	if args.has("--jshape-break-verdict") and what.begins_with("7."):
		return
	said += 1
	if not ok:
		failed += 1
	print("JSHAPE %s: %s" % ["ok" if ok else "FAIL", what])


# --- the guest's half ---

func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.city == null) and waited < 120.0:
		await get_tree().create_timer(0.25).timeout
		waited += 0.25
	var j := _junctions(main.city)
	if args.has("--jshape-break-guest"):
		j.break_slot = true
		j.setup(main.city)
	var mine: String = j.digest()
	print("JSHAPE guest: %d records, digest %s, in the game after %.1f s" % [j.records.size(), mine, waited])
	var t := 0.0
	while t < 200.0:
		var peer := multiplayer.multiplayer_peer
		if peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		report.rpc_id(1, mine)
		await get_tree().create_timer(1.0).timeout
		t += 1.0
	print("JSHAPE guest: done")
	get_tree().quit(0)


@rpc("any_peer", "call_remote", "reliable")
func report(digest: String) -> void:
	if multiplayer.is_server():
		guest_digest = digest


# --- the stub maps: the design's table ---

func _looks(street_radius: float, avenue_radius: float) -> Dictionary:
	var crossing := {"where": "meetings"}
	return {
		"street": {"shoulder": 3.5, "kerb": {"height": 0.15, "width": 0.3, "pavement": 3.7}, "corner_radius": street_radius, "crossings": crossing},
		"t_avenue": {"shoulder": 0.5, "kerb": {"height": 0.15, "width": 0.3, "pavement": 3.7}, "corner_radius": avenue_radius, "crossings": crossing},
		"t_motorway": {"shoulder": 3.0, "kerb": null, "corner_radius": 0, "crossings": null},
		"t_ramp": {"shoulder": 1.5, "kerb": null, "corner_radius": 0, "crossings": null},
	}


func _stub(defs: Array, streets: Dictionary, looks: Dictionary, lights: Array) -> Stub:
	var stub := Stub.new()
	stub.take({"cell_size": 100.0, "ways": defs})
	for c: Vector2i in streets:
		for n: Vector2i in streets[c]:
			stub.roads[c] = stub.roads.get(c, []) + [n]
			stub.roads[n] = stub.roads.get(n, []) + [c]
	var w: RefCounted = Ways.new()
	w._looks = looks
	stub.ways = w
	w.setup(stub, defs)
	for c: Vector2i in lights:
		stub.signals[c] = true
	return stub


func _key_near(stub: Stub, x: float, z: float) -> Vector2i:
	for k: Vector2i in stub.ways.place:
		if stub.ways.flat(k).distance_to(Vector2(x, z)) < 1.0:
			return k
	return Vector2i(roundi(x / 100.0 + 0.5), roundi(z / 100.0 + 0.5))


# Each case: [label, stub, the junction, arms' numbers by "kind@bearing" or "kind", corners'
# numbers by "kind_i/kind_j@angle", the outline's area at the mouths, through?]
func _cases() -> Array:
	var c60 := Vector2.from_angle(deg_to_rad(60.0)) * 100.0
	var c10 := Vector2.from_angle(deg_to_rad(10.0)) * 100.0
	var four := {Vector2i(1, 1): [Vector2i(0, 1), Vector2i(2, 1), Vector2i(1, 0), Vector2i(1, 2)]}
	var tee := {Vector2i(1, 1): [Vector2i(0, 1), Vector2i(2, 1), Vector2i(1, 2)]}
	var out: Array = []
	var s := _stub([], four, _looks(0.0, 4.0), [])
	out.append(["four streets, radius 0", s, Vector2i(1, 1),
		{"street": {"mouth": 7.0, "join": 12.0, "wait": 11.5}},
		{"street/street@90": {"d_i": 7.0, "d_j": 7.0, "r": 0.0, "t": 0.0, "back_i": 11.0}}, 196.0, false])
	s = _stub([], four, _looks(4.0, 4.0), [Vector2i(1, 1)])
	out.append(["four streets with lights, radius 4", s, Vector2i(1, 1),
		{"street": {"mouth": 11.0, "join": 16.0, "wait": 15.5}},
		{"street/street@90": {"d_i": 7.0, "r": 4.0, "t": 4.0, "back_i": 11.0}}, 434.2, false])
	s = _stub([], tee, _looks(4.0, 4.0), [])
	out.append(["a street ends on a street, radius 4", s, Vector2i(1, 1),
		{"street": {"mouth": 11.0, "join": 16.0}},
		{"street/street@90": {"d_i": 7.0, "r": 4.0, "t": 4.0}}, 371.1, false])
	s = _stub([
		{"name": "x_we", "kind": "t_avenue", "run": [[-100.0, 0.0], [0.0, 0.0], [100.0, 0.0]], "lanes": 2, "rank": 2},
		{"name": "x_ns", "kind": "t_avenue", "run": [[0.0, -100.0], [0.0, 0.0], [0.0, 100.0]], "lanes": 2, "rank": 2}], {}, _looks(4.0, 4.0), [])
	out.append(["two avenues (4.0, 8.0) at 90, radius 4", s, _key_near(s, 0.0, 0.0),
		{"t_avenue": {"mouth": 8.0, "join": 13.0, "wait": 12.5, "paved": 4.0, "outer": 8.0}},
		{"t_avenue/t_avenue@90": {"d_i": 4.0, "r": 4.0, "t": 4.0}}, 206.2, false])
	s = _stub([
		{"name": "t_main", "kind": "t_avenue", "run": [[900.0, 0.0], [1000.0, 0.0], [1100.0, 0.0]], "lanes": 2, "rank": 2},
		{"name": "t_60", "kind": "t_avenue", "run": [[1000.0 - c60.x, -c60.y], [1000.0, 0.0], [1000.0 + c60.x, c60.y]], "lanes": 2, "rank": 2}], {}, _looks(4.0, 4.0), [])
	out.append(["two avenues at 60, radius 4", s, _key_near(s, 1000.0, 0.0),
		{"t_avenue": {"mouth": 12.93, "join": 17.93, "wait": 17.43}},
		{"t_avenue/t_avenue@60": {"d_i": 6.93, "r": 3.46, "t": 6.0}, "t_avenue/t_avenue@120": {"d_i": 2.31, "r": 4.0, "t": 2.31}}, 358.3, false])
	s = _stub([{"name": "diag", "kind": "t_avenue", "run": [[-30.0, -30.0], [50.0, 50.0], [130.0, 130.0]], "lanes": 2, "rank": 2}],
		four, _looks(4.0, 4.0), [Vector2i(1, 1)])
	out.append(["six arms: four streets, an avenue through at 45, radius 4", s, Vector2i(1, 1),
		{"street": {"mouth": 18.66, "join": 23.66, "wait": 23.16}, "t_avenue": {"mouth": 19.90, "join": 24.90, "wait": 24.40}},
		{"street/t_avenue@45": {"d_i": 12.66, "d_j": 13.90, "r": 2.49, "t": 6.0, "back_i": 22.31, "back_j": 23.56},
		 "t_avenue/street@45": {"d_i": 13.90, "d_j": 12.66, "r": 2.49, "t": 6.0, "back_i": 23.56, "back_j": 22.31},
		 "street/street@90": {"d_i": 7.0, "r": 4.0, "t": 4.0}}, 1014.7, false])
	s = _stub([
		{"name": "r_main", "kind": "t_motorway", "run": [[2900.0, 0.0], [3000.0, 0.0], [3100.0, 0.0]], "lanes": 6, "rank": 3},
		{"name": "r_slip", "kind": "t_ramp", "run": [[3000.0 + c10.x, c10.y], [3000.0, 0.0]], "lanes": 1, "one_way": true, "rank": 1}], {}, _looks(0.0, 0.0), [])
	out.append(["a slip (3.25) onto a motorway (13.5) at 10, radius 0", s, _key_near(s, 3000.0, 0.0),
		{"t_motorway@0": {"mouth": 95.28, "join": 100.28}, "t_ramp": {"mouth": 96.18, "join": 101.18, "paved": 3.25}, "t_motorway@180": {"paved": 13.5}},
		{"t_motorway/t_ramp@10": {"d_i": 95.28, "d_j": 96.18, "r": 0.0, "t": 0.0}}, 2706.4, true])
	s = _stub([
		{"name": "main", "kind": "t_avenue", "run": [[4900.0, 0.0], [5000.0, 0.0], [5100.0, 0.0]], "lanes": 2, "rank": 2},
		{"name": "side", "kind": "t_avenue", "run": [[5000.0, 100.0], [5000.0, 0.0]], "lanes": 2, "rank": 1}], {}, _looks(4.0, 4.0), [])
	out.append(["a side road onto a main road, radius 4", s, _key_near(s, 5000.0, 0.0), {}, {}, -1.0, true])
	return out


func _stub_checks() -> void:
	var worst := 0.0
	var worst_what := ""
	var compared := 0
	var area_worst := 0.0
	var area_said := PackedStringArray()
	var kinds_ok := true
	var kinds_said := PackedStringArray()
	var recs: Array = []
	for case: Array in _cases():
		var stub: Stub = case[1]
		var js := _junctions(stub)
		var rec: Dictionary = js.records.get(case[2], {})
		if rec.is_empty():
			worst = INF
			worst_what = "%s: no record" % case[0]
			continue
		recs.append([case[0], rec])
		var nums := PackedStringArray()
		for a: Dictionary in rec["arms"]:
			var key := "%s@%d" % [a["kind"], roundi(rad_to_deg(float(a["bearing"])))]
			var want: Dictionary = case[3].get(key, case[3].get(str(a["kind"]), {}))
			for f in want:
				var off := absf(float(a[f]) - float(want[f]))
				compared += 1
				if off > worst:
					worst = off
					worst_what = "%s, %s's %s %.2f (the table %.2f)" % [case[0], key, f, float(a[f]), float(want[f])]
			nums.append("%s mouth %.2f join %.2f" % [key, a["mouth"], a["join"]])
			# N10: wait_at() and inside() read the record
			var u: Vector2 = a["dir"]
			var in_ok: bool = js.wait_at(case[2], a["to"]) == float(a["wait"]) and not js.inside(case[2], rec["at"] + u * (float(a["join"]) + 1.0))
			if a["cut"]:
				in_ok = in_ok and js.inside(case[2], rec["at"] + u * (float(a["join"]) - 0.5)) and js.inside(case[2], Vector3(rec["at"].x, 0.0, rec["at"].y)) != rec["through"]
			if not in_ok:
				worst = INF
				worst_what = "%s, %s: wait_at() or inside() does not read the record" % [case[0], key]
		for c: Dictionary in rec["corners"]:
			if c["kind"] != "corner":
				continue
			var key := "%s/%s@%d" % [rec["arms"][c["i"]]["kind"], rec["arms"][c["j"]]["kind"], roundi(rad_to_deg(float(c["angle"])))]
			var want: Dictionary = case[4].get(key, {})
			for f in want:
				var off := absf(float(c[f]) - float(want[f]))
				compared += 1
				if off > worst:
					worst = off
					worst_what = "%s, the corner %s: %s %.2f (the table %.2f)" % [case[0], key, f, float(c[f]), float(want[f])]
			nums.append("%s corner %.2f r %.2f t %.2f back %.2f" % [key, c["d_i"], c["r"], c["t"], c["back_i"]])
		if float(case[5]) > 0.0 and not case[6]:
			var area := absf(_area(js.outline_of(rec, true)))
			area_worst = maxf(area_worst, absf(area - float(case[5])))
			area_said.append("%.1f (%.1f)" % [area, float(case[5])])
		print("JSHAPE %s: %s; %s" % [case[0], "through" if rec["through"] else "a meeting", "; ".join(nums)])
		var through_ok: bool = rec["through"] == case[6]
		kinds_ok = kinds_ok and through_ok
		kinds_said.append("%s %s%s" % [case[0], "through" if rec["through"] else "a meeting", "" if through_ok else " (WRONG)"])
		stub.ways = null
		stub.free()
	_say(worst <= 0.01 and compared >= 150 and area_worst <= 0.5,
		"1. the sums: %d numbers of 8 junctions against the design's table, worst %.3f m off%s; the outline's area at the mouths of the six meetings (arcs in pieces of 1 m at most), worst %.2f m2 off: %s" % [compared, worst, " (%s)" % worst_what if worst > 0.0 else "", area_worst, ", ".join(area_said)])
	var bad := {"mouth": [], "outline": [], "arc": [], "slot": []}
	for pair: Array in recs:
		_record_faults(pair[1], str(pair[0]), bad)
	_say(bad["mouth"].is_empty(), "2. the mouth by brute force (stubs): %s" % _first(bad["mouth"], "no join's line in another arm's lanes"))
	_say(bad["outline"].is_empty(), "3. the outline goes round once (stubs): %s" % _first(bad["outline"], "every piece round once, its triangles' area its own"))
	_say(bad["arc"].is_empty(), "4. the arc is true (stubs): %s" % _first(bad["arc"], "every tangent point r from its centre to 1 mm"))
	_say(bad["slot"].is_empty(), "5. a slot is on a pavement or a verge (stubs): %s" % _first(bad["slot"], "every slot 0.3 m clear of lanes and ground, upright"))
	_through_verdict = [kinds_ok, kinds_said]


var _through_verdict: Array = []


func _first(list: Array, none: String) -> String:
	if list.is_empty():
		return none
	return "%d faults, the first: %s" % [list.size(), list[0]]


static func _area(poly: PackedVector2Array) -> float:
	var s := 0.0
	for i in poly.size():
		s += poly[i].cross(poly[(i + 1) % poly.size()])
	return s * 0.5


# Checks 2 to 5 of one record: each fault in words, under its check.
func _record_faults(rec: Dictionary, label: String, bad: Dictionary) -> void:
	var at: Vector2 = rec["at"]
	var arms: Array = rec["arms"]
	# 2. no point of a join's line in another arm's lanes
	for i in arms.size():
		var a: Dictionary = arms[i]
		if not a["cut"]:
			continue
		var u: Vector2 = a["dir"]
		var nrm := Vector2(-u.y, u.x)
		var c := -float(a["paved"])
		var hit := false
		while c <= float(a["paved"]) + 0.0001 and not hit:
			var q: Vector2 = at + u * float(a["join"]) + nrm * c
			for m in arms.size():
				if m != i and _in_lanes(at, arms[m], q, -0.001):
					bad["mouth"].append("%s: arm %d's join line at %.2f across lies in arm %d's lanes" % [label, i, c, m])
					hit = true
					break
			c += 0.05
	# 3. round once, seen from its place; triangles' area the outline's
	for piece: Dictionary in rec["pieces"]:
		var poly: PackedVector2Array = piece["outline"]
		var from: Vector2 = piece["from"]
		var total := 0.0
		var back := false
		for k in poly.size():
			var step := (poly[k] - from).angle_to(poly[(k + 1) % poly.size()] - from)
			if step < -0.000001:
				back = true
			total += step
		var local := PackedVector2Array()
		for q in poly:
			local.append(q - at)          # (from the junction's middle: far out on the map, Vector2's floats are coarse)
		var tri := Geometry2D.triangulate_polygon(local)
		var tri_area := 0.0
		for k in range(0, tri.size(), 3):
			tri_area += absf((local[tri[k + 1]] - local[tri[k]]).cross(local[tri[k + 2]] - local[tri[k]])) * 0.5
		var area := absf(_area(local))
		if back or absf(total - TAU) > 0.001 or tri.is_empty() or absf(tri_area - area) > 0.1:
			bad["outline"].append("%s: %s, round %.3f turns, triangles %.1f m2 against %.1f; arms %s; outline %s" % [label, "an edge turns back" if back else "no edge turns back", total / TAU, tri_area, area, arms.map(func(a): return "%s %.0f deg p %.1f mouth %.2f join %.2f reach %.1f" % [a["kind"], rad_to_deg(a["bearing"]), a["paved"], a["mouth"], a["join"], a["reach"]]), poly])
	# 4. the arc is true
	for c: Dictionary in rec["corners"]:
		if c["kind"] == "corner" and float(c["r"]) > 0.0:
			var e := maxf(absf((c["tan_i"] - c["centre"]).length() - float(c["r"])), absf((c["tan_j"] - c["centre"]).length() - float(c["r"])))
			if e > 0.001:
				bad["arc"].append("%s: a tangent point %.3f m off the arc of radius %.2f" % [label, e, c["r"]])
	# 5. slots clear of lanes and ground, upright
	for s: Dictionary in rec["slots"]:
		var p: Vector2 = s["at"]
		var b: Basis = s["basis"]
		if not b.y.is_equal_approx(Vector3.UP) or absf(b.x.y) > 0.000001 or absf(b.z.y) > 0.000001:
			bad["slot"].append("%s: a %s not upright" % [label, s["what"]])
		for m in arms.size():
			if _in_lanes(at, arms[m], p, 0.3):
				bad["slot"].append("%s: a %s within 0.3 m of arm %d's lanes" % [label, s["what"], m])
				break
		for piece: Dictionary in rec["pieces"]:
			var poly: PackedVector2Array = piece["outline"]
			if Geometry2D.is_point_in_polygon(p, poly) or _to_outline(poly, p) < 0.3:
				bad["slot"].append("%s: a %s within 0.3 m of the ground's outline" % [label, s["what"]])
				break


# Is a place within `more` metres of an arm's lanes (its carriageway, from the middle out along
# its first stretch)? A negative `more` asks for the place to lie that far inside.
static func _in_lanes(at: Vector2, a: Dictionary, q: Vector2, more: float) -> bool:
	var u: Vector2 = a["dir"]
	var d := q - at
	var s := d.dot(u)
	var x := absf(d.cross(u))
	var ds := maxf(0.0, maxf(-s, s - float(a["reach"])))
	var dx := maxf(0.0, x - float(a["paved"]))
	if more < 0.0:
		return s >= 0.0 and s <= float(a["reach"]) and x < float(a["paved"]) + more
	return Vector2(ds, dx).length() < more


## R2 (item 347, tools/check_section.py): for every junction on the map, how far its ground's
## outline reaches outside every arm's lanes (the wedges of asphalt past the kerbs), its
## sharpest corner and its arms; a junction past the roundabout rule (a corner sharper than
## R2_SKEW_DEG, or R2_ARMS arms or more) that is not on a roundabout is named. One line a
## junction that breaks a rule ("JSHAPE R2 fault: ... at (x, z): ..."), then a count.
## (--jshape-break-r2: every junction's reach read 10 m more: the check must fail.)
const R2_REACH := 4.0        # metres the ground may reach outside the nearest arm's lanes (a corner's arc takes about 2)
const R2_SKEW_DEG := 50.0    # a corner between two arms sharper than this wants a roundabout
const R2_ARMS := 5           # ...and so do this many arms or more
func _r2_lines(js: RefCounted) -> void:
	var ways = main.city.ways
	var breaking := args.has("--jshape-break-r2")
	var n_reach := 0
	var n_round := 0
	var worst := 0.0
	var judged := 0
	var keys: Array = js.records.keys()
	keys.sort()
	for k: Vector2i in keys:
		var rec: Dictionary = js.records[k]
		var at: Vector2 = rec["at"]
		var arms: Array = rec["arms"]
		# A slip road's merge or parting (a ramp's arm) is a gore by design, sharp and long: not judged here.
		var slip := false
		for a: Dictionary in arms:
			slip = slip or str(a["kind"]) == "ramp"
		if slip:
			continue
		var reach := 0.0
		for piece: Dictionary in rec["pieces"]:
			for q: Vector2 in piece["outline"]:
				var near := INF
				for a: Dictionary in arms:
					near = minf(near, _off_lanes(at, a, q))
				reach = maxf(reach, near)
		if breaking:
			reach += 10.0
		worst = maxf(worst, reach)
		var sharp := 360.0
		for c: Dictionary in rec["corners"]:
			if c["kind"] == "corner":
				sharp = minf(sharp, rad_to_deg(float(c["angle"])))
		var round_ := false
		for a: Dictionary in arms:
			if int(a["way"]) >= 0 and ways != null:
				var nm := str(ways.list[int(a["way"])]["name"])
				if nm == "circle" or nm.begins_with("roundabout"):
					round_ = true
		var wants := sharp < R2_SKEW_DEG or arms.size() >= R2_ARMS
		var why := PackedStringArray()
		if reach > R2_REACH:
			why.append("its asphalt reaches %.1f m past its lanes (most %.1f)" % [reach, R2_REACH])
			n_reach += 1
		if wants and not round_:
			why.append("not a roundabout, with %s" % ("%d arms" % arms.size() if arms.size() >= R2_ARMS else "a corner of %.0f deg" % sharp))
			n_round += 1
		judged += 1
		if not why.is_empty():
			var far := 0.0
			for a: Dictionary in arms:
				far = maxf(far, float(a["mouth"]))
			print("JSHAPE R2 fault: %s at (%.1f, %.1f): %d arms (%s), sharpest corner %.0f deg, crossings up to %.1f m out; %s" % [k, at.x, at.y, arms.size(),
				", ".join(arms.map(func(a): return "%s %.0f deg" % [a["kind"], rad_to_deg(a["bearing"])])), sharp, far, "; ".join(why)])
	print("JSHAPE R2: %d junctions judged (%d slip roads' gores left out), %d reach more than %.1f m past their lanes (the most %.1f), %d past the roundabout rule (a corner under %.0f deg or %d arms) are not roundabouts" % [judged, keys.size() - judged, n_reach, R2_REACH, worst, n_round, R2_SKEW_DEG, R2_ARMS])


# How far a place lies outside an arm's lanes (0 inside), along its whole first stretch.
static func _off_lanes(at: Vector2, a: Dictionary, q: Vector2) -> float:
	var u: Vector2 = a["dir"]
	var d := q - at
	var s := d.dot(u)
	var x := absf(d.cross(u))
	var ds := maxf(0.0, maxf(-s, s - float(a["reach"])))
	var dx := maxf(0.0, x - float(a["paved"]))
	return Vector2(ds, dx).length()


static func _to_outline(poly: PackedVector2Array, p: Vector2) -> float:
	var best := INF
	for k in poly.size():
		var c := Geometry2D.get_closest_point_to_segment(p, poly[k], poly[(k + 1) % poly.size()])
		best = minf(best, c.distance_to(p))
	return best


# --- the map the game is on ---

func _map_checks(js: RefCounted) -> void:
	var city = main.city
	var want := 0
	for j: Vector2i in city.roads:
		if js._arm_keys(j).size() >= 3:
			want += 1
	if city.ways != null:
		for j: Vector2i in city.ways.into:
			if not city.roads.has(j) and js._arm_keys(j).size() >= 3:
				want += 1
	var bad := {"mouth": [], "outline": [], "arc": [], "slot": []}
	var through := 0
	var lit := 0
	for j: Vector2i in js.records:
		var rec: Dictionary = js.records[j]
		_record_faults(rec, "%s at (%.1f, %.1f)" % [j, rec["at"].x, rec["at"].y], bad)     # the place, so tools/check_section.py can put it in its section (item 353)
		through += int(rec["through"])
		lit += int(rec["lights"])
	# 7. through or meeting: the stubs, and the circle's arms on the map
	# The circle: Ada's table expected all its junctions to be meetings; under N3 as written a
	# junction where the circle outranks every road joining it (and has no lights) is through.
	# So each is checked against the ranks, worked out here from the map's ranks alone.
	var circle := -1
	var circle_through := 0
	var circle_wrong := 0
	var circle_said := PackedStringArray()
	if city.ways != null:
		for w: Dictionary in city.ways.list:
			if str(w["name"]) != "circle":
				continue
			circle = 0
			var done: Dictionary = {}
			for k: Vector2i in w["keys"]:
				if not js.records.has(k) or done.has(k):
					continue
				done[k] = true
				var rec: Dictionary = js.records[k]
				circle += 1
				circle_through += int(rec["through"])
				var on_circle := 0
				var joining := 0
				var kinds := PackedStringArray()
				for a: Dictionary in rec["arms"]:
					var r := int(a["rank"])
					if int(a["way"]) == int(w["index"]):
						on_circle = maxi(on_circle, r)
					else:
						joining = maxi(joining, r)
						kinds.append("%s %d" % [a["kind"], r])
				var expect: bool = not rec["lights"] and on_circle > joining
				if expect != rec["through"]:
					circle_wrong += 1
				circle_said.append("%s %s (circle %d; %s)" % [k, "through" if rec["through"] else "meeting", on_circle, ", ".join(kinds)])
	print("JSHAPE the circle's junctions: %s" % "; ".join(circle_said))
	var kinds_ok: bool = _through_verdict[0] and circle > 0 and circle_wrong == 0
	_say(kinds_ok, "7. through or meeting: %s; the circle's %s" % [", ".join(_through_verdict[1]), "%d junctions, %d through where the circle outranks every road joining it, %d decided otherwise" % [circle, circle_through, circle_wrong] if circle >= 0 else "(no way named circle on %s)" % main.map_id])
	var faults: int = bad["mouth"].size() + bad["outline"].size() + bad["arc"].size() + bad["slot"].size() + js.faults.size()
	var pairs: Array = js.overlaps(4.0)
	var touching: Array = js.overlaps(0.0)
	var examples := PackedStringArray()
	for p: Array in pairs.slice(0, 40):
		var pa: Vector2 = js.records[p[0]]["at"] if js.records.has(p[0]) else Vector2.ZERO
		examples.append("%s-%s at (%.1f, %.1f) %.1f m apart, grounds %.1f" % [p[0], p[1], pa.x, pa.y, p[2], p[3]])
	print("JSHAPE N11: %d pairs of junctions whose grounds come within 4 m along their road (%d overlap outright)%s" % [pairs.size(), touching.size(), ": " + "; ".join(examples) if not examples.is_empty() else ""])
	for kind in bad:
		for f: String in bad[kind].slice(0, 40):
			print("JSHAPE fault (%s): %s" % [kind, f])
	_r2_lines(js)
	_say(main.map_id == "base:region" and js.records.size() == want and faults == 0,
		"8. on the real map (%s): %d junctions of three arms or more, %d records (%d through, %d with lights), %d faults (mouth %d, outline %d, arc %d, slot %d); N11: %d pairs within 4 m" % [main.map_id, want, js.records.size(), through, lit, faults, bad["mouth"].size(), bad["outline"].size(), bad["arc"].size(), bad["slot"].size(), pairs.size()])


# A city enough for core/ways.gd and core/junctions.gd (as tools/ways.gd's), with lights and
# right of way worked out as core/city.gd does.
class Stub extends Node:
	var cell_size := 100.0
	var map: Dictionary = {}
	var roads: Dictionary = {}
	var _ranks: Dictionary = {}
	var signals: Dictionary = {}
	var ways: RefCounted
	var districts = null             # (city.districts: none here, so a way wears its kind's own look: core/ways.gd look_name_at)
	const ROAD_HALF := 7.0           # (city.ROAD_HALF)
	const LOT := 39.0                # (city.LOT)

	func take(def: Dictionary) -> void:
		map = def
		cell_size = float(def.get("cell_size", 100.0))

	func _road_key(a: Vector2i, b: Vector2i) -> Vector4i:
		return Vector4i(a.x, a.y, b.x, b.y) if a < b else Vector4i(b.x, b.y, a.x, a.y)

	func arms(j: Vector2i) -> Array:
		var out: Array = roads.get(j, [])
		return out + ways.into[j] if ways != null and ways.into.has(j) else out

	func corner_height(_n: Vector2i) -> float:
		return 0.0

	func graded_height(_x: float, _z: float) -> float:
		return 0.0

	func base_height(_x: float, _z: float) -> float:
		return 0.0

	func corner_flat(n: Vector2i) -> Vector2:
		var p := corner_pos(n)
		return Vector2(p.x, p.z)

	func corner_pos(n: Vector2i) -> Vector3:
		if n.y == 1 << 20:           # (Ways.ROW)
			return ways.pos(n)
		return Vector3((n.x - 0.5) * cell_size, 0.0, (n.y - 0.5) * cell_size)

	func road_rank(a: Vector2i, b: Vector2i) -> int:
		return int(_ranks.get(_road_key(a, b), {}).get("rank", 0))

	func _rank_into(a: Vector2i, b: Vector2i) -> int:
		var r := road_rank(a, b) * 2
		var w = ways.way_of(a, b)
		if w != null and w["one_way"] and w["keys"][-1] == b:
			r -= 1
		return r

	func right_of_way(a: Vector2i, b: Vector2i) -> bool:
		var others: Array = arms(b)
		if others.size() <= 2:
			return true
		var mine := _rank_into(a, b)
		var beats := false
		for n in others:
			var r := _rank_into(n, b)
			if r > mine:
				return false
			if r < mine:
				beats = true
		return beats
