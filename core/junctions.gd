extends RefCounted
## Junctions: one record for every place where three roads or more meet (Ada's design,
## DEVLOG, Iteration 159, Part 1: N1 to N5, N9's places, N10's wait_at and inside).
##
## The record is made from the map alone (no chance, no order of loading), so every machine
## makes the same one: tools/junction_shape.gd (-- --host --jshape) checks it, and hashes it
## on a host and a guest. Nothing is drawn from it yet: the drawing, the paint and the
## slots' things come with the queue items after this one, and they read it from here.
##
## A record (records[key]):
##   key, at (Vector2, x east and z south), lights, through (N3), through_arms ([i, k] or []),
##   arms     in order round the place by bearing (N2), each:
##              to (the junction at its far end), dir (Vector2, along its first stretch), bearing,
##              reach (that stretch's length), way (its index in ways.list, -1 for a street of
##              the squares), kind, rank, incoming (traffic comes in along it), median,
##              paved, outer, kerb_w, kerb_h, radius (its look's corner_radius), crossings,
##              mouth (N5), join (N5: mouth + JOIN_PAST, or its furthest back corner),
##              wait (N10: mouth + WAIT_PAST), cut (false for a through road's arm: its own
##              stretches run through), ground (how far along it the junction's ground reaches)
##   corners  one between each arm i and the next round, j (N4), each:
##              i, j, angle, kind ("corner", "mitre" for 150 degrees or more, "open" for 180 or
##              more), d_i, d_j (the corner point along each arm), r, t, tan_i, tan_j (Vector2),
##              centre, arc (PackedVector2Array, tan_i to tan_j), back (the back corner),
##              back_i, back_j (along each arm), point (the corner point; the mitre's)
##   pieces   the ground it owns, each {outline: PackedVector2Array, from: Vector2}: one for a
##            meeting, one for each side of a through road an arm joins (N3). `from` is a place
##            the outline is seen to go round once from: the junction's middle for a meeting;
##            for a side of a through road, just off its edge where its arms' edges meet (or
##            halfway along the gap, where a side arm's edge meets it further in).
##   gaps     a through road's (N3): {side (+1 the side its first arm's left is on, -1 the
##            other), from, to: metres along its first arm's line (from the place; negative is
##            along the other arm)}
##   slots    N9: {what ("signal", "lamp", "sign"), at (Vector2), face (Vector2, the way it
##            faces), basis (turned about the vertical only), arm or corner (index)}
##
## Streets of the squares are arms like any other: paved city.ROAD_HALF, outer the lot's
## edge (cell_size / 2 - city.LOT), kerb height 0 until they become ways (Part 2), and the
## "street" look's corner_radius and crossings.

const Ways := preload("res://core/ways.gd")

const TANGENT_MOST := 6.0     # N4: a corner's radius is never more than this times tan(a / 2) (so its tangent is at most this)
const THROUGH_DEG := 150.0    # N3, N4: arms this far apart or more carry on (no corner)
const OPEN_DEG := 179.9       # ...and this far apart, their edges do not meet in front: the outline goes across the place
const JOIN_PAST := 5.0        # N5: the junction's ground ends this far outside an arm's mouth
const WAIT_PAST := 4.5        # N9, N10: the middle of the line a lane waits at, outside the mouth
const SIGN_PAST := 6.25       # N9: a sign's place, 1.5 m outside the waiting line's far edge (4.75)
const SLOT_BACK := 0.65       # N9: a slot stands this far behind the kerb's face (city.KERB_LINE)
const NO_PAVEMENT_OUT := 1.0  # ...or this far outside the paving where that side has no pavement
const ARC_STEP := 1.0         # an arc is drawn in pieces no longer than this
const CORNER_MOST := 150.0    # a corner point is never further than this along an arm (J3)

var city
var records: Dictionary = {}  # junction key -> its record
var faults: Array = []        # what could not be made, in words
var ignore_radius := false    # --jshape-break-radius: every corner square (check 1 must fail)
var break_mouth := false      # --jshape-break-mouth: a mouth taken as the widest half-width, the old rule, and the join from it alone (check 2 must fail)
var break_arc := false        # --jshape-break-arc: the tangent worked out as r tan(a/2) (check 4 must fail)
var break_slot := false       # --jshape-break-slot: every slot 1 m towards the road (check 5 must fail)
var never_through := false    # --jshape-break-through: every junction a meeting (check 7 must fail)
var break_outline := false    # --jshape-break-outline: each outline's first arm crossed the wrong way (check 3 must fail)
var _grid: Dictionary = {}    # 50 m square -> the junctions whose ground reaches it (ground_of)


## Every junction of three arms or more on the map, made now.
func setup(c) -> void:
	city = c
	records.clear()
	faults.clear()
	_grid.clear()
	var keys: Dictionary = {}
	for j: Vector2i in city.roads:
		keys[j] = true
	if city.ways != null:
		for j: Vector2i in city.ways.into:
			keys[j] = true
	var order: Array = keys.keys()
	order.sort()
	for j: Vector2i in order:
		if _arm_keys(j).size() >= 3:
			records[j] = make(j)


## The other ends of a junction's arms, each once.
func _arm_keys(j: Vector2i) -> Array:
	var out: Array = []
	for n: Vector2i in city.arms(j):
		if n != j and not out.has(n):
			out.append(n)
	return out


## One junction's record, from the map.
func make(j: Vector2i) -> Dictionary:
	var at: Vector2 = city.corner_flat(j)
	var rounded := _corners_on(at)
	var arms: Array = []
	var ways = city.ways
	for n: Vector2i in _arm_keys(j):
		var d: Vector2 = city.corner_flat(n) - at
		var a := {"to": n, "dir": d.normalized(), "bearing": fposmod(atan2(d.y, d.x), TAU), "reach": d.length(),
			"incoming": city.roads.get(n, []).has(j), "rank": int(city.road_rank(j, n))}
		var w = ways.way_of(j, n) if ways != null else null
		var look: Dictionary
		if w != null:
			var dressed: String = ways.look_name_at(j, n)       # (its district's look, as its stretch is drawn: item 80)
			if dressed == "" or ways.look_of(dressed).is_empty():
				dressed = str(w["kind"])
			look = ways.look_of(dressed)
			a["way"] = int(w["index"])
			a["kind"] = str(w["kind"])
			a["look"] = dressed
			a["median"] = float(w["median"])
			a["paved"] = float(ways.paved_of(w, dressed))      # (as wide as it is drawn: Oxgate's Main Street, a country road's way in a street's look, had its lines and crossings 3.2 m out)
			a["outer"] = float(w["width"]) * 0.5 + float(ways.outside_of(w, dressed))
			var kerb = look.get("kerb")
			a["kerb_w"] = float(kerb.get("width", 0.3)) if kerb is Dictionary else 0.0
			a["kerb_h"] = float(kerb.get("height", 0.15)) if kerb is Dictionary else 0.0
		else:
			look = ways.look_of("street") if ways != null else {}
			a["way"] = -1
			a["kind"] = "street"
			a["median"] = 0.0
			a["paved"] = float(city.ROAD_HALF)
			a["outer"] = float(city.cell_size) * 0.5 - float(city.LOT)
			a["kerb_w"] = float(look["kerb"].get("width", 0.3)) if look.get("kerb") is Dictionary else 0.0
			a["kerb_h"] = 0.0             # (until the streets are ways: Part 2)
		a["radius"] = 0.0 if ignore_radius or not rounded else maxf(0.0, float(look.get("corner_radius", 0.0)))
		a["crossings"] = look.get("crossings") is Dictionary
		arms.append(a)
	arms.sort_custom(func(p, q): return p["bearing"] < q["bearing"] or (p["bearing"] == q["bearing"] and p["to"] < q["to"]))
	# CR7 under the gate: a junction the cut does not draw (no way among its arms, a deck, the Circle) is painted by
	# the squares' shader with square corners, so its record keeps them and the lines a car waits at stay where
	# they are painted. (A map with no gate wears its looks everywhere, as the design says.)
	if rounded and _gated() and ways != null and not ways._drawable({"key": j, "arms": arms}):
		for a: Dictionary in arms:
			a["radius"] = 0.0
	var lights: bool = city.signals.has(j) if "signals" in city else false
	var rec := shape(at, arms)
	rec["key"] = j
	rec["lights"] = lights
	# N3: through, or a meeting.
	var through: Array = [] if lights or never_through else _through_pair(j, arms)
	rec["through"] = not through.is_empty()
	rec["through_arms"] = through
	_finish(rec)
	return rec


# The corner radii's roll-out gate (item 384; DEVLOG, Windows 207, CR3): the map's "junctions": {"corners":
# [[i0, j0, i1, j1, on], ...]}, boxes of 100 m squares. A junction takes the first box holding the square its
# middle is in; in one that is off, or in none, its corners are square. A map with no "corners" wears its
# looks' radii everywhere (a modder's map, and ours when the roll-out is over).
func _corners_on(at: Vector2) -> bool:
	if not _gated():
		return true
	var jm: Dictionary = city.map["junctions"]
	var cs := float(city.cell_size)
	var i := int(floor(at.x / cs + 0.5))
	var k := int(floor(at.y / cs + 0.5))
	for b in jm["corners"]:
		if b is Array and b.size() >= 5 and i >= int(b[0]) and i <= int(b[2]) and k >= int(b[1]) and k <= int(b[3]):
			return int(b[4]) == 1
	return false


## Whether the map carries the corners gate at all.
func _gated() -> bool:
	var jm = city.map.get("junctions") if "map" in city and city.map is Dictionary else null
	return jm is Dictionary and jm.get("corners") is Array


# N3: two arms of one way that carry on (150 degrees or more apart) and have the right of
# way over every other arm: [i, k], or [] for a meeting.
func _through_pair(j: Vector2i, arms: Array) -> Array:
	for i in arms.size():
		for k in range(i + 1, arms.size()):
			var ai: Dictionary = arms[i]
			var ak: Dictionary = arms[k]
			if int(ai["way"]) < 0 or ai["way"] != ak["way"]:
				continue
			var apart := absf(angle_difference(float(ai["bearing"]), float(ak["bearing"])))
			if apart < deg_to_rad(THROUGH_DEG):
				continue
			var ok := true
			for m in arms.size():
				var am: Dictionary = arms[m]
				if not am["incoming"]:
					continue
				var has_way: bool = city.right_of_way(am["to"], j)
				if (m == i or m == k) != has_way:
					ok = false
					break
			if ok:
				return [i, k]
	return []


## The sums of N4 and N5 for arms given round a place (each with dir, bearing, paved, outer
## and radius, in order of bearing): the arms' mouths, joins and waiting lines, the corners,
## and the outline of the ground as a meeting. Nothing here asks the map.
func shape(at: Vector2, arms: Array) -> Dictionary:
	var n := arms.size()
	var corners: Array = []
	for i in n:
		var j := (i + 1) % n
		corners.append(_corner(at, arms, i, j))
	for i in n:
		var a: Dictionary = arms[i]
		var mouth := 0.0
		if break_mouth:
			for b: Dictionary in arms:
				mouth = maxf(mouth, float(b["paved"]))
		else:
			# ways.mouth(): each neighbour less than 150 degrees round, J3's sum (and past 90, the far side clear)
			for c: Dictionary in [corners[i], corners[(i - 1 + n) % n]]:
				if c["kind"] != "corner":
					continue
				var other: Dictionary = arms[c["j"]] if c["i"] == i else arms[c["i"]]
				mouth = maxf(mouth, minf(CORNER_MOST, Ways.side_mouth(float(a["paved"]), float(other["paved"]), float(c["angle"]))))
				# N5: and outside both its tangent points
				var dt: float = (float(c["d_i"]) if c["i"] == i else float(c["d_j"])) + float(c["t"])
				mouth = maxf(mouth, dt)
		var join := mouth + JOIN_PAST
		for c: Dictionary in [corners[i], corners[(i - 1 + n) % n]]:
			if c["kind"] == "corner" and not break_mouth:
				join = maxf(join, float(c["back_i"]) if c["i"] == i else float(c["back_j"]))
		a["mouth"] = mouth
		a["join"] = join
		a["wait"] = mouth + WAIT_PAST
		a["cut"] = true
		a["ground"] = join
	return {"at": at, "arms": arms, "corners": corners}


# N4: the corner between arm i and the next round, j.
func _corner(at: Vector2, arms: Array, i: int, j: int) -> Dictionary:
	var ai: Dictionary = arms[i]
	var aj: Dictionary = arms[j]
	var ui: Vector2 = ai["dir"]
	var uj: Vector2 = aj["dir"]
	var li := Vector2(-ui.y, ui.x)       # arm i's side towards j
	var rj := Vector2(uj.y, -uj.x)       # arm j's side towards i
	var a := fposmod(float(aj["bearing"]) - float(ai["bearing"]), TAU)
	if arms.size() == 1:
		a = TAU
	var pi_: float = ai["paved"]
	var pj: float = aj["paved"]
	var c := {"i": i, "j": j, "angle": a, "r": 0.0, "t": 0.0, "arc": PackedVector2Array()}
	if a >= deg_to_rad(OPEN_DEG):
		c["kind"] = "open"
		c["d_i"] = 0.0
		c["d_j"] = 0.0
		c["tan_i"] = at + li * pi_
		c["tan_j"] = at + rj * pj
		c["point"] = c["tan_i"]
		return c
	var s := maxf(sin(a), 0.0001)
	var d_i := minf(CORNER_MOST, (pj + pi_ * cos(a)) / s)
	var d_j := minf(CORNER_MOST, (pi_ + pj * cos(a)) / s)
	c["d_i"] = d_i
	c["d_j"] = d_j
	c["point"] = at + ui * d_i + li * pi_
	if a >= deg_to_rad(THROUGH_DEG):
		c["kind"] = "mitre"
		c["tan_i"] = c["point"]
		c["tan_j"] = at + uj * d_j + rj * pj
		return c
	c["kind"] = "corner"
	var half := a * 0.5
	var r := minf(minf(float(ai["radius"]), float(aj["radius"])), TANGENT_MOST * tan(half))
	var t := (r * tan(half) if break_arc else r / tan(half)) if r > 0.0 else 0.0
	c["r"] = r
	c["t"] = t
	var ti: Vector2 = at + ui * (d_i + t) + li * pi_
	var tj: Vector2 = at + uj * (d_j + t) + rj * pj
	c["tan_i"] = ti
	c["tan_j"] = tj
	var centre: Vector2 = ti + li * r
	c["centre"] = centre
	var arc := PackedVector2Array([ti])
	if r > 0.0:
		var sweep := PI - a
		var from := (ti - centre).angle()
		var sign := 1.0
		# the arc bulges towards the place: its middle is the nearer of the two ways round
		if (centre + Vector2.from_angle(from + sweep * 0.5) * r).distance_to(at) > (centre + Vector2.from_angle(from - sweep * 0.5) * r).distance_to(at):
			sign = -1.0
		var steps := maxi(1, ceili(r * sweep / ARC_STEP))
		for k in range(1, steps):
			arc.append(centre + Vector2.from_angle(from + sign * sweep * k / steps) * r)
		arc.append(tj)
	c["arc"] = arc
	# the back corner: the same sum with `outer`, and sharp
	var oi: float = ai["outer"]
	var oj: float = aj["outer"]
	c["back_i"] = minf(CORNER_MOST, (oj + oi * cos(a)) / s)
	c["back_j"] = minf(CORNER_MOST, (oi + oj * cos(a)) / s)
	c["back"] = at + ui * float(c["back_i"]) + li * oi
	return c


# The ground's pieces, a through road's gaps, and the slots.
func _finish(rec: Dictionary) -> void:
	var arms: Array = rec["arms"]
	var through: Array = rec["through_arms"]
	if through.is_empty():
		rec["pieces"] = [{"outline": outline_of(rec, false), "from": rec["at"]}]
		rec["gaps"] = []
	else:
		_through_ground(rec)
	rec["slots"] = _slots(rec)


## The outline of a junction's ground as a meeting: arm by arm, across it at its join (or at
## its mouth, `at_mouth`, as the design's table measures), along its edge to the tangent
## point, round the arc, along the next arm's edge.
func outline_of(rec: Dictionary, at_mouth: bool) -> PackedVector2Array:
	var arms: Array = rec["arms"]
	var corners: Array = rec["corners"]
	var at: Vector2 = rec["at"]
	var out := PackedVector2Array()
	for i in arms.size():
		var a: Dictionary = arms[i]
		var u: Vector2 = a["dir"]
		var across: float = a["mouth"] if at_mouth else a["join"]
		var right: Vector2 = at + u * across + Vector2(u.y, -u.x) * float(a["paved"])
		var left: Vector2 = at + u * across + Vector2(-u.y, u.x) * float(a["paved"])
		out.append(left if break_outline and i == 0 else right)
		out.append(right if break_outline and i == 0 else left)
		_corner_points(out, corners[i])
	return _tidy(out)


func _corner_points(out: PackedVector2Array, c: Dictionary) -> void:
	if c["kind"] == "corner":
		out.append_array(c["arc"])
	elif c["kind"] == "mitre":
		out.append(c["point"])
	else:
		out.append(c["tan_i"])
		out.append(c["tan_j"])


# Points that fall on the one before them (a join at its tangent point), or on the straight
# line between their neighbours (an open side's edge, across the place), are dropped.
static func _tidy(pts: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in pts:
		if out.is_empty() or out[-1].distance_to(p) > 0.001:
			out.append(p)
	if out.size() > 1 and out[0].distance_to(out[-1]) <= 0.001:
		out.remove_at(out.size() - 1)
	var k := 0
	while out.size() > 3 and k < out.size():
		var a := out[(k - 1 + out.size()) % out.size()]
		var b := out[(k + 1) % out.size()]
		var ab := b - a
		var t := (out[k] - a).dot(ab) / maxf(ab.length_squared(), 0.000001)
		if t > 0.0 and t < 1.0 and absf(ab.cross(out[k] - a)) / maxf(ab.length(), 0.000001) < 0.0005:
			out.remove_at(k)
		else:
			k += 1
	return out


# N3: a through road keeps its carriageway; the junction owns each side's mouths and corners.
# A side runs from the through arm before it round to the one after; its piece is closed
# along the through road's edge on that side (by the mitre of its two arms' edges).
func _through_ground(rec: Dictionary) -> void:
	var arms: Array = rec["arms"]
	var corners: Array = rec["corners"]
	var at: Vector2 = rec["at"]
	var n := arms.size()
	var ia: int = rec["through_arms"][0]
	var ib: int = rec["through_arms"][1]
	var ua: Vector2 = arms[ia]["dir"]
	arms[ia]["cut"] = false
	arms[ib]["cut"] = false
	arms[ia]["ground"] = 0.0
	arms[ib]["ground"] = 0.0
	rec["pieces"] = []
	rec["gaps"] = []
	for side in [[ia, ib], [ib, ia]]:
		var first: int = side[0]
		var last: int = side[1]
		if (first + 1) % n == last:
			continue                         # no arm joins on this side
		var out := PackedVector2Array()
		var k := first
		while k != last:
			if k != first:
				var a: Dictionary = arms[k]
				var u: Vector2 = a["dir"]
				out.append(at + u * float(a["join"]) + Vector2(u.y, -u.x) * float(a["paved"]))
				out.append(at + u * float(a["join"]) + Vector2(-u.y, u.x) * float(a["paved"]))
			_corner_points(out, corners[k])
			k = (k + 1) % n
		# along the through road's edge from the last arm's tangent point back to the first's
		var uf: Vector2 = arms[first]["dir"]
		var ul: Vector2 = arms[last]["dir"]
		var pf: float = arms[first]["paved"]
		var lf := Vector2(-uf.y, uf.x)
		var rl := Vector2(ul.y, -ul.x)
		# (where the two edges meet, unless a side arm's own edge comes to the through road's
		# edge further in than that: a slip's outer edge meets the motorway's ahead of the place)
		var meet: Vector2 = _lines_meet(at + lf * pf, uf, at + rl * float(arms[last]["paved"]), ul)
		var t0: Vector2 = corners[first]["tan_i"]
		var t1: Vector2 = corners[(last - 1 + n) % n]["tan_j"]
		var seen_from := (t0 + t1) * 0.5
		if (t1 - meet).dot(ul) > 0.001 and (t0 - meet).dot(uf) > 0.001:
			out.append(meet)
			seen_from = meet
		var piece := _tidy(out)
		rec["pieces"].append({"outline": piece, "from": seen_from + (lf + rl).normalized() * 0.05})
		# the gap: from the first tangent point to the last, along the first through arm's line
		var s0 := (t0 - at).dot(ua)
		var s1 := (t1 - at).dot(ua)
		rec["gaps"].append({"side": 1 if first == ia else -1, "from": minf(s0, s1), "to": maxf(s0, s1)})
		arms[first]["ground"] = maxf(float(arms[first]["ground"]), (t0 - at).dot(uf))
		arms[last]["ground"] = maxf(float(arms[last]["ground"]), (t1 - at).dot(ul))


# Where two lines meet (a point and a direction each); the first point if they run side by side.
static func _lines_meet(p: Vector2, u: Vector2, q: Vector2, v: Vector2) -> Vector2:
	var den := u.cross(v)
	if absf(den) < 0.0001:
		return (p + q) * 0.5
	return p + u * ((q - p).cross(v) / den)


# N9: where things stand at a junction, and only there.
func _slots(rec: Dictionary) -> Array:
	var out: Array = []
	var arms: Array = rec["arms"]
	var at: Vector2 = rec["at"]
	var towards := -1.0 if break_slot else 0.0
	for i in arms.size():
		var a: Dictionary = arms[i]
		if not a["incoming"] or not a["cut"]:
			continue
		var u: Vector2 = a["dir"]
		var right := Vector2(u.y, -u.x)          # the driver's own side, coming in (traffic keeps right)
		var out_by: float = (SLOT_BACK if float(a["outer"]) > float(a["paved"]) + 0.01 else NO_PAVEMENT_OUT) + towards
		var beside: float = float(a["paved"]) + out_by
		if rec["lights"]:
			out.append(_slot("signal", at + u * float(a["wait"]) + right * beside, u, "arm", i))
		out.append(_slot("sign", at + u * (float(a["mouth"]) + SIGN_PAST) + right * beside, u, "arm", i))
	for ci in rec["corners"].size():
		var c: Dictionary = rec["corners"][ci]
		if c["kind"] != "corner":
			continue
		var ai: Dictionary = arms[c["i"]]
		var aj: Dictionary = arms[c["j"]]
		if float(ai["outer"]) <= float(ai["paved"]) + 0.01 and float(aj["outer"]) <= float(aj["paved"]) + 0.01:
			continue                         # no pavement on either side
		var ui: Vector2 = ai["dir"]
		var uj: Vector2 = aj["dir"]
		var bis := (Vector2(-ui.y, ui.x) + Vector2(uj.y, -uj.x)).normalized()     # away from both roads
		var place: Vector2
		var back := SLOT_BACK + towards
		if float(c["r"]) > 0.0:
			place = c["centre"] - bis * (float(c["r"]) - back)                  # 0.65 m behind the arc's middle
		else:
			place = c["point"] + bis * (back / maxf(sin(float(c["angle"]) * 0.5), 0.05))   # 0.65 m behind both kerbs
		out.append(_slot("lamp", place, -bis, "corner", ci))
	return out


static func _slot(what: String, at: Vector2, face: Vector2, by: String, index: int) -> Dictionary:
	var yaw := atan2(face.x, face.y)
	return {"what": what, "at": at, "face": face, "basis": Basis(Vector3.UP, yaw), by: index}


# --- what traffic and feet read (N10) ---

## Metres out along an arm, from the junction's middle, to the middle of the line its lane
## waits at (mouth + WAIT_PAST); -1 if it is not a junction or not one of its arms.
func wait_at(j: Vector2i, arm: Vector2i) -> float:
	var rec: Dictionary = records.get(j, {})
	for a: Dictionary in rec.get("arms", []):
		if a["to"] == arm:
			return float(a["wait"])
	return -1.0


## Does a place (y ignored) lie within the junction's ground?
func inside(j: Vector2i, place) -> bool:
	var rec: Dictionary = records.get(j, {})
	var p := Vector2(place.x, place.z) if place is Vector3 else Vector2(place)
	for piece: Dictionary in rec.get("pieces", []):
		if Geometry2D.is_point_in_polygon(p, piece["outline"]):
			return true
	return false


## Which junction's ground a place lies in, or null (N9's keep-out reads it).
func ground_of(place):
	if _grid.is_empty():
		for j: Vector2i in records:
			for piece: Dictionary in records[j]["pieces"]:
				var box := Rect2(piece["outline"][0], Vector2.ZERO)
				for q: Vector2 in piece["outline"]:
					box = box.expand(q)
				for gz in range(floori(box.position.y / 50.0), floori(box.end.y / 50.0) + 1):
					for gx in range(floori(box.position.x / 50.0), floori(box.end.x / 50.0) + 1):
						var cell := Vector2i(gx, gz)
						if not _grid.has(cell):
							_grid[cell] = []
						if not _grid[cell].has(j):
							_grid[cell].append(j)
	var p := Vector2(place.x, place.z) if place is Vector3 else Vector2(place)
	for j: Vector2i in _grid.get(Vector2i(floori(p.x / 50.0), floori(p.y / 50.0)), []):
		if inside(j, p):
			return j
	return null


# --- the measures ---

## The records' numbers, to the millimetre, hashed: the same on every machine (check 6).
func digest() -> String:
	var keys: Array = records.keys()
	keys.sort()
	var parts := PackedStringArray()
	for j: Vector2i in keys:
		var rec: Dictionary = records[j]
		parts.append("%d,%d:%d%d" % [j.x, j.y, int(rec["lights"]), int(rec["through"])])
		for a: Dictionary in rec["arms"]:
			parts.append("%d,%d %.3f %.3f %.3f %.3f %.3f" % [a["to"].x, a["to"].y, a["bearing"], a["paved"], a["mouth"], a["join"], a["ground"]])
		for piece: Dictionary in rec["pieces"]:
			for q: Vector2 in piece["outline"]:
				parts.append("%.3f %.3f" % [q.x, q.y])
		for s: Dictionary in rec["slots"]:
			parts.append("%s %.3f %.3f" % [s["what"], s["at"].x, s["at"].y])
	return "|".join(parts).md5_text()


## N11's measure: pairs of junctions nearer each other along their road (through its bends)
## than their two grounds and `margin` metres. Each [key, key, metres apart, grounds' sum].
func overlaps(margin := 4.0) -> Array:
	var out: Array = []
	var seen: Dictionary = {}
	for j: Vector2i in records:
		for a: Dictionary in records[j]["arms"]:
			var prev := j
			var at: Vector2i = a["to"]
			var dist: float = a["reach"]
			var steps := 0
			while not records.has(at) and steps < 64:
				var next := _arm_keys(at)
				if next.size() != 2:
					break
				var on: Vector2i = next[0] if next[0] != prev else next[1]
				dist += city.corner_flat(at).distance_to(city.corner_flat(on))
				prev = at
				at = on
				steps += 1
			if not records.has(at) or at == j:
				continue
			var back := -1.0
			for b: Dictionary in records[at]["arms"]:
				if b["to"] == prev:
					back = float(b["ground"])
			var pair := Vector4i(j.x, j.y, at.x, at.y) if j < at else Vector4i(at.x, at.y, j.x, j.y)
			if seen.has(pair) or back < 0.0:
				continue
			seen[pair] = true
			if dist < float(a["ground"]) + back + margin:
				out.append([j, at, dist, float(a["ground"]) + back])
	return out
