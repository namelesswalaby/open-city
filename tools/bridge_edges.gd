extends Node
## Check: what lies and stands along the edges of every road bridge of region.json (walaby, 2027-01-01: "no bridges
## should have grass on em"; the lamps at the bridge's side, a barrier, and the whole kerb a sidewalk).
##     -- --host --bridgeedges --map=base:region      (no window; quits)
##     ... --bridgeedges-break=grass                   a look's verge lies on its decks again: must FAIL
##     ... --bridgeedges-break=lamps                   the decks' lamps stand on the sidewalk again: must FAIL
##     ... --bridgeedges-break=barrier                 the barriers on the decks' kerbs left out: must FAIL
##     ... --bridgeedges-break=gaps                    the barriers' solids as first built, every 4 m of each stretch, with
##                                                     holes at the joints that look like solid rail: must FAIL
##     ... --bridgeedges-break=nolamps                 the lamps taken out of what was built: must FAIL
##     ... --bridgeedges-break=walk                    the left sidewalk taken out of what was built: must FAIL
##     ... --bridgeedges-break=ends                    the solids upright to a bridge's end, over the rail turned down: must FAIL
## Each square with a deck in it has its ways built as the game builds them (core/ways.gd build_begin, build_more) and
## what came out is looked at, over each deck stretch:
##   grass     no triangle drawn on the deck is green;
##   beside    nor is any on the land beside a bridge, as far as its wall runs on along the road there (ways.approach);
##   sidewalk  on a deck with one, it is drawn on both sides, over WALK_LEAST of its length and width;
##   lamps     on such a deck none stands inside the parapet, on the sidewalk or the road, and where the look lights its
##             decks there are LAMPS_LEAST of those its spacing makes, less one a side;
##   barrier   on a deck whose look has a sidewalk and rails of its own, a barrier is drawn on the kerb all along both
##             sides, and a place every STEP m of its line lies in one of the solid boxes as built, across the joints of
##             stretches and squares: no hole over HOLE_MOST; no box stands OVER_MOST over the rail drawn there (a rail may
##             be turned down into the deck before a bridge's end), and none goes on over PAST_MOST past the deck's own end
##             (a bridge railed by a model, "deck_rail": false, is its model's: Oxgate's at Main Street);
##   looks     every look with a sidewalk, laid in turn on one bridge, has no grass there either, nor between its two
##             directions if it draws a median: a bridge yet to come.
## Ends BRIDGEEDGES: PASS or FAIL.

const PARAPET := 0.6             # the parapet's inner face lies at most this far in from the deck's edge
const BACK := -0.2                # a barrier's middle from the kerb's back edge (ways_look.json)
const STEP := 0.02               # metres between the places asked along a barrier
const LAPPED := [12, 16]            # the points of a rail piece lapped at one end, and at both
const HOLE_MOST := 0.12          # the longest part of a barrier that may be drawn and not solid, or not drawn
const OVER_MOST := 0.2           # a solid may stand this far over the top of the rail as drawn: the box is 0.07 taller than the rail, and the rail, drawn from a place every 2 m, cuts the corner where it turns down by up to 0.09
const PAST_MOST := 0.3           # a solid may go on this far past a deck's end
const WALL_ON := 0.45            # metres a wall's last piece may stand on past the part it is laid over
const WALK_LEAST := 0.9          # the least part of a deck's sidewalk that must be drawn, each side
const LAMPS_LEAST := 0.7         # the least part of the lamps a look's spacing makes on a bridge
const ON_DECK := 0.6             # a triangle this near the deck's top is on it (not the river bank under it)

var main: Node
var city: Node
var ways: RefCounted
var fault := ""
var _lines: Array = []           # each side of each deck piece a barrier is asked of: [key, from, to, its end is the deck's own: [at from, at to]]
var _boxes := {}                 # the ways' solid boxes as built, by 10 m squares: [inverse of its place, half its size]


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bridgeedges-break="):
			fault = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	city = main.city
	ways = city.ways
	if main.map_id != "base:region" or ways == null:
		print("BRIDGEEDGES: FAIL: needs --map=base:region (on %s)" % main.map_id)
		get_tree().quit(1)
		return
	ways.look_of("avenue")
	var table: Dictionary = ways._looks
	if fault == "lamps" or fault == "barrier":
		_break(table)
	ways.keep_sweeps = true
	ways.sweeps_made.clear()
	var seen := {}               # a way's name -> {look, metres, green, lamps, bare}
	var beside := {}             # a way's name -> Vector2(metres of road beside a wall carried on, triangles of grass there)
	var suburb := Vector2i.ZERO  # a square with a deck of the grassy look, for the last part
	var suburb_at := ""
	for k: Vector2i in ways.in_cell:
		var decks: Array = ways.strips(k).filter(func(p: Dictionary) -> bool: return p["deck"])
		var walled: Array = ways.strips(k).filter(func(p: Dictionary) -> bool: return not p["deck"] and _walled(p).y > _walled(p).x)
		if decks.is_empty() and walled.is_empty():
			continue
		var job := _built(k)
		for p: Dictionary in walled:
			var got := _beside(job, p, _walled(p))
			beside[p["name"]] = (beside.get(p["name"], Vector2.ZERO) as Vector2) + got
		for p: Dictionary in decks:
			var look_name: String = city.districts.look_name(p) if city.districts != null else str(p["kind"])
			var one := _look_at(job, p, ways.look_of(look_name))
			var key := "%s (%s)" % [p["name"], look_name]
			var sum: Dictionary = seen.get_or_add(key, {"metres": 0.0, "drawn": 0, "green": 0, "lamps": {}, "lamps_due": 0.0, "on_walk": 0, "walk": false, "walk_due": 0.0, "walk_left": 0.0, "walk_right": 0.0, "asked": false, "bare": []})
			for what in ["metres", "drawn", "green", "lamps_due", "on_walk", "walk_due", "walk_left", "walk_right"]:
				sum[what] += one[what]
			for at: Vector3 in one["at"]:
				sum["lamps"][at] = true
			sum["walk"] = one["walk"]
			sum["asked"] = one["asked"]
			for l: Array in one["lines"]:
				_lines.append([key] + l)
			if look_name == "avenue_suburb" and one["metres"] > 30.0:
				suburb = k
				suburb_at = look_name
		_keep_boxes(job)
		_drop(job)
		await get_tree().process_frame
	_barriers(seen)
	ways.keep_sweeps = false
	var fails := 0
	for key: String in seen:
		var s: Dictionary = seen[key]
		var sides: Vector2 = Vector2(s["walk_left"], s["walk_right"]) / maxf(s["walk_due"], 0.001)
		var walk_ok: bool = not s["walk"] or minf(sides.x, sides.y) >= WALK_LEAST
		var lamps_ok: bool = s["on_walk"] == 0 and (not s["walk"] or s["lamps"].size() >= s["lamps_due"] * LAMPS_LEAST - 2.0)
		var ok: bool = s["drawn"] > 0 and s["green"] == 0 and walk_ok and lamps_ok and (s["bare"] as Array).is_empty()
		if not ok:
			fails += 1
		print("BRIDGEEDGES %s: %s: %.0f m of deck, %s, %d triangles of grass on it; %s%s" % [key, "ok" if ok else "FAIL", s["metres"], "drawn" if s["drawn"] > 0 else "NOT DRAWN", s["green"],
			"a sidewalk, %.0f%% of it drawn on the left and %.0f%% on the right, %d lamps in the parapet of %.1f by their spacing, %d inside it" % [sides.x * 100.0, sides.y * 100.0, s["lamps"].size(), s["lamps_due"], s["on_walk"]] if s["walk"] else "no sidewalk",
			("; the barrier on its kerb: %s" % ("whole" if (s["bare"] as Array).is_empty() else "%d FAULTS: %s" % [(s["bare"] as Array).size(), "; ".join((s["bare"] as Array).slice(0, 12))])) if s["asked"] else ""])
	var laid := 0
	var grassy: Array = []
	if suburb_at != "":
		var own: Dictionary = table[suburb_at]
		for name: String in table.keys():
			if not (table[name] as Dictionary).get("kerb") is Dictionary:
				continue
			var look: Dictionary = table[name]
			table[suburb_at] = look
			var was := {}            # (the bridge's own way given a median for a look that paints one)
			if look.has("median_color"):
				for p: Dictionary in ways.strips(suburb):
					if p["deck"] and city.districts.look_name(p) == suburb_at:
						was[p["way"]] = ways.list[p["way"]]["median"]
				for w: int in was:
					ways.list[w]["median"] = 4.0
			var job := _built(suburb)
			for p: Dictionary in ways.strips(suburb):
				if p["deck"] and city.districts.look_name(p) == suburb_at and _look_at(job, p, look)["green"] > 0 and not grassy.has(name):
					grassy.append(name)
			for w: int in was:
				ways.list[w]["median"] = was[w]
			table[suburb_at] = own
			_drop(job)
			laid += 1
	var looks_ok := laid > 0 and grassy.is_empty()
	print("BRIDGEEDGES looks: %s: %d looks with a sidewalk laid on a bridge, grass on %s" % ["ok" if looks_ok else "FAIL", laid, grassy])
	var walls := 0.0
	var green_by: Array = []
	for name: String in beside:
		walls += beside[name].x
		if beside[name].y > 0.0:
			green_by.append("%s (%d triangles)" % [name, beside[name].y])
	var beside_ok := walls > 0.0 and green_by.is_empty()
	print("BRIDGEEDGES beside: %s: %.0f m of road on land with a bridge's wall along it, on %d ways; grass on %s" % ["ok" if beside_ok else "FAIL", walls, beside.size(), green_by])
	var good := fails == 0 and looks_ok and beside_ok and not seen.is_empty()
	print("BRIDGEEDGES: %s (%d bridges and ramps, %d at fault)" % ["PASS" if good else "FAIL", seen.size(), fails])
	get_tree().quit(0 if good else 1)


func _built(k: Vector2i) -> Dictionary:
	var root := Node3D.new()
	root.position = Vector3(k.x * city.cell_size, 0.0, k.y * city.cell_size)
	add_child(root)
	var job: Dictionary = ways.build_begin(k, root)
	while not job.is_empty() and not ways.build_more(job, 0):
		pass
	return job


func _drop(job: Dictionary) -> void:
	if not job.is_empty():
		job["root"].queue_free()


## The metres along its stretch where a bridge's wall runs on beside a piece of road on land, or an empty span.
func _walled(p: Dictionary) -> Vector2:
	var look: Dictionary = ways.look_of(city.districts.look_name(p) if city.districts != null else str(p["kind"]))
	if look.get("deck_rail", true) is bool and not look.get("deck_rail", true):
		return Vector2.ZERO
	var span: Vector2 = ways.approach(ways.edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1))
	return span + Vector2(-WALL_ON, WALL_ON) if span.y > span.x else span


## Vector2(metres of this piece beside the wall, triangles of grass drawn there).
func _beside(job: Dictionary, p: Dictionary, span: Vector2) -> Vector2:
	var a := Vector2(p["line"][0].x - job["off"].x, p["line"][0].z - job["off"].z)
	var b := Vector2(p["line"][1].x - job["off"].x, p["line"][1].z - job["off"].z)
	var whole: float = ways.flat(p["ends"][0]).distance_to(ways.flat(p["ends"][1]))
	var from: float = float(p["t"][0]) * whole
	var to: float = float(p["t"][1]) * whole
	var d := (b - a).normalized()
	var wide: float = float(p["width"]) * 0.5 + ways.outside(city.districts.look_name(p) if city.districts != null else str(p["kind"]))
	var green := 0
	for name in ["mesh", "pmesh"]:
		var vs: PackedVector3Array = job[name]["v"]
		var cs: PackedColorArray = job[name]["c"]
		for i in range(0, vs.size() - 2, 3):
			if not (cs[i].g > cs[i].r * 1.05 and cs[i].g > cs[i].b * 1.2):
				continue
			var mid := (vs[i] + vs[i + 1] + vs[i + 2]) / 3.0
			var q := Vector2(mid.x, mid.z) - a
			var near := INF          # where the triangle begins and ends along the road: one that reaches in under the wall counts
			var far := -INF
			for j in 3:
				var along := from + (Vector2(vs[i + j].x, vs[i + j].z) - a).dot(d)
				near = minf(near, along)
				far = maxf(far, along)
			if far > maxf(span.x, from) + 0.02 and near < minf(span.y, to) - 0.02 and absf(q.cross(d)) < wide:
				green += 1
	return Vector2(maxf(0.0, minf(span.y, to) - maxf(span.x, from)), green)


## What lies and stands on one deck piece of a built square.
func _look_at(job: Dictionary, p: Dictionary, look: Dictionary) -> Dictionary:
	var off: Vector3 = job["off"]
	var a: Vector3 = p["line"][0] - off
	var b: Vector3 = p["line"][1] - off
	var run := Vector2(b.x - a.x, b.z - a.z)
	var long := run.length()
	var d := run / maxf(long, 0.001)
	var right := Vector2(-d.y, d.x)
	var kerb = look.get("kerb")
	var paved: float = float(p["width"]) * 0.5 + float(look.get("shoulder", 1.0))
	var outer := paved
	if kerb is Dictionary:
		outer += float(kerb.get("width", 0.3)) + float(kerb.get("pavement", 0.0))
	var out := {"metres": long, "drawn": 0, "green": 0, "at": [], "lamps_due": 0.0, "on_walk": 0, "walk": kerb is Dictionary, "walk_due": 0.0, "walk_left": 0.0, "walk_right": 0.0, "asked": false, "lines": []}
	var inner := outer - float(kerb.get("pavement", 0.0)) if kerb is Dictionary else outer
	out["walk_due"] = long * (outer - inner)
	# (where v is along the piece, across it and over its top)
	var place := func(v: Vector3) -> Vector3:
		var q := Vector2(v.x - a.x, v.z - a.z)
		var al := q.dot(d)
		return Vector3(al, v.y - lerpf(a.y, b.y, clampf(al / maxf(long, 0.001), 0.0, 1.0)), q.dot(right))
	for name in ["mesh", "pmesh"]:
		var vs: PackedVector3Array = job[name]["v"]
		var cs: PackedColorArray = job[name]["c"]
		for i in range(0, vs.size() - 2, 3):
			var c := cs[i]
			var green := c.g > c.r * 1.05 and c.g > c.b * 1.2
			var at: Vector3 = place.call((vs[i] + vs[i + 1] + vs[i + 2]) / 3.0)
			if at.x < 0.0 or at.x > long or absf(at.z) > outer or absf(at.y) > ON_DECK:
				continue
			out["drawn"] += 1
			if green:
				out["green"] += 1
			elif absf(at.z) > inner and at.y > 0.05:      # (the sidewalk lies a kerb's height over the road)
				var flat := absf((Vector2(vs[i + 1].x, vs[i + 1].z) - Vector2(vs[i].x, vs[i].z)).cross(Vector2(vs[i + 2].x, vs[i + 2].z) - Vector2(vs[i].x, vs[i].z))) * 0.5
				if at.z > 0.0:
					out["walk_right"] += flat
				elif fault != "walk":
					out["walk_left"] += flat
	if not kerb is Dictionary:
		return out
	var land_ends := [false, false]      # where this part ends at its stretch's end, and no deck of its own way goes on
	var own: int = ways.edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	for e in 2:
		if absf(float(p["t"][e]) - e) < 0.0001:
			var other: int = ways._next_of_way(own, e)
			land_ends[e] = other < 0 or ways.seg[other][7] < 0.5
	for key: String in (job["lamps"] if fault != "nolamps" else {}):
		for xf: Transform3D in job["lamps"][key][2]:
			var at: Vector3 = place.call(xf.origin)
			if at.x < -0.05 or at.x > long + 0.05 or absf(at.z) > outer + 1.0 or absf(at.y) > 1.0:
				continue
			if at.x < 0.05 and land_ends[0] or at.x > long - 0.05 and land_ends[1]:
				continue                 # (the land's last lamp stands right at a deck's end, on the land's pavement: the walkers' line keeps off it)
			if absf(at.z) < outer - PARAPET:
				out["on_walk"] += 1
			else:
				out["at"].append((xf.origin + off).snapped(Vector3.ONE * 0.1))      # (one right at two stretches' joint is seen from both)
	for l: Dictionary in look.get("lamps", []):
		if str(l.get("on", "both")) != "land" and not l.has("district"):
			out["lamps_due"] += long / maxf(float(l.get("every", 30.0)), 1.0) * (2.0 if str(l.get("sides", "both")) == "both" else 1.0)
	out["asked"] = not (look.get("deck_rail", true) is bool and not look.get("deck_rail", true))
	if out["asked"]:
		var reach := paved + float(kerb.get("width", 0.3)) + BACK
		for s: float in [-1.0, 1.0]:
			var ends: Array = []
			for e in 2:
				ends.append((p["line"][e] as Vector3) + (p["across"][e] as Vector3) * reach * s + Vector3.UP * (float(kerb.get("height", 0.15)) + ways.deck_lift))
			(out["lines"] as Array).append([ends[0], ends[1], land_ends])
	return out


## The solid boxes of a built square's ways' things, kept in the world's places.
func _keep_boxes(job: Dictionary) -> void:
	var body: Node = (job["root"] as Node).get_node_or_null("WayThings") if not job.is_empty() else null
	if body == null:
		return
	for cs: Node in body.get_children():
		if not (cs is CollisionShape3D):
			continue
		var half := Vector3.ZERO
		var mid := Vector3.ZERO      # (a piece lapped at one end is longer that way)
		if cs.shape is BoxShape3D:
			half = (cs.shape as BoxShape3D).size * 0.5
		elif cs.shape is ConvexPolygonShape3D and (cs.shape as ConvexPolygonShape3D).points.size() in LAPPED:      # (a piece of a deck's rail that runs on into the next: core/ways.gd _lapped)
			var lo := Vector3.INF
			var hi := -Vector3.INF
			for v: Vector3 in (cs.shape as ConvexPolygonShape3D).points:
				lo = lo.min(v)
				hi = hi.max(v)
			half = (hi - lo) * 0.5
			mid = (hi + lo) * 0.5
			if half.y > 0.5 or half.z > 0.3:      # (something else: a kerb)
				continue
		else:
			continue
		var xf: Transform3D = (body.get_parent() as Node3D).transform * (body as Node3D).transform * (cs as Node3D).transform * Transform3D(Basis(), mid)
		var box := [xf.affine_inverse(), half]
		var far := half.length()
		for x in range(floori((xf.origin.x - far) / 10.0), floori((xf.origin.x + far) / 10.0) + 1):
			for z in range(floori((xf.origin.z - far) / 10.0), floori((xf.origin.z + far) / 10.0) + 1):
				(_boxes.get_or_add(Vector2i(x, z), []) as Array).append(box)


func _solid_at(q: Vector3) -> bool:
	for box: Array in _boxes.get(Vector2i(floori(q.x / 10.0), floori(q.z / 10.0)), []):
		var l: Vector3 = (box[0] as Transform3D) * q
		if absf(l.x) <= box[1].x + 0.01 and absf(l.y) <= box[1].y and absf(l.z) <= box[1].z + 0.15:
			return true
	return false


## Every asked line walked: drawn, solid, and not solid past a deck's own end.
func _barriers(seen: Dictionary) -> void:
	for l: Array in _lines:
		var bare: Array = seen[l[0]]["bare"]
		var from: Vector3 = l[1]
		var to: Vector3 = l[2]
		var long := from.distance_to(to)
		if long < 0.01:
			continue
		var dir := (to - from) / long
		var row: Array = []          # the swept rail as drawn along this line: [metres from, metres to, its top there, and there]
		for sw: Dictionary in ways.sweeps_made:
			var pts: Array = sw["row"]
			for i in range(1, pts.size()):
				var q0: Vector3 = pts[i - 1][0]
				var q1: Vector3 = pts[i][0]
				var a := (q0 - from).dot(dir)
				var b := (q1 - from).dot(dir)
				if maxf(a, b) < -0.05 or minf(a, b) > long + 0.05 or (q0 - from - dir * a).length() > 1.0 or (q1 - from - dir * b).length() > 1.0:
					continue
				var t0: float = q0.y + float(sw["top"]) - float(pts[i - 1][1])
				var t1: float = q1.y + float(sw["top"]) - float(pts[i][1])
				row.append([a, b, t0, t1] if a <= b else [b, a, t1, t0])
		var n := ceili(long / STEP)
		var open := {"not solid": -1.0, "not drawn": -1.0, "solid over the rail drawn there": -1.0}
		for i in n + 1:
			var x := minf(i * STEP, long)
			var q := from + dir * x
			var tip := NAN           # how high over the kerb the rail is drawn here
			for r: Array in row:
				if x >= r[0] - 0.05 and x <= r[1] + 0.05:
					var up := lerpf(r[2], r[3], clampf((x - r[0]) / maxf(r[1] - r[0], 0.001), 0.0, 1.0)) - q.y
					tip = up if is_nan(tip) else maxf(tip, up)      # (the rail's own, or its end post's over it)
			var bad := {"not drawn": is_nan(tip),
				"not solid": (is_nan(tip) or tip > 0.1) and not _solid_at(q + Vector3.UP * (0.35 if is_nan(tip) else minf(0.35, tip * 0.5))),
				"solid over the rail drawn there": not is_nan(tip) and _solid_at(q + Vector3.UP * (maxf(tip, 0.0) + OVER_MOST))}
			for what: String in bad:
				if bad[what] and open[what] < 0.0:
					open[what] = x
				if open[what] >= 0.0 and (not bad[what] or i == n):
					# (a part that runs up to a joint may go on over it: each side of one is allowed half)
					# (measured from the last good place to the next one, so the real part is never longer than it is said to be)
					if x - maxf(open[what] - STEP, 0.0) > (HOLE_MOST * 0.5 if open[what] <= 0.0 and not l[3][0] or bad[what] and not l[3][1] else HOLE_MOST):
						bare.append("%s, %.1f m %s" % [(from + dir * open[what]).snapped(Vector3.ONE * 0.1), x - open[what], what])
					open[what] = -1.0
		for e in 2:
			if not l[3][e]:
				continue
			var out := -dir if e == 0 else dir
			var far := 0.0
			for i in range(1, ceili(3.0 / STEP) + 1):
				if _solid_at((from if e == 0 else to) + out * i * STEP + Vector3.UP * 0.35) or _solid_at((from if e == 0 else to) + out * i * STEP + Vector3.UP * 0.1):
					far = i * STEP
			if far > PAST_MOST:
				bare.append("%s, solid %.1f m on past the deck's end" % [(from if e == 0 else to).snapped(Vector3.ONE * 0.1), far])


## The made faults: the lamps of every look back on its decks' sidewalks, or its barriers on the kerb gone.
func _break(table: Dictionary) -> void:
	for name: String in table:
		var look: Dictionary = table[name]
		if fault == "lamps":
			for l in look.get("lamps", []):
				if str(l.get("on", "both")) == "deck":
					l["where"] = "pavement"
					l["back"] = 0.4
		elif look.get("pieces") is Array:
			look["pieces"] = (look["pieces"] as Array).filter(func(q) -> bool: return not (str(q.get("on", "")) == "deck" and str(q.get("where", "")) == "pavement"))
