extends Node
## Development tool: the map's ways, tightened. Finds the three faults walaby saw on the new
## map (2026-12-06 09:23: "Many intersections need to be tailored so that sidewalks aren't in
## the middle of the road, and many bridges dip into the water or are missing guard rails").
##     -- --host --tighten --map=base:region          (no window; a few minutes)
##     -- --host --tighten                             the game's own map (city.json)
##     ... --tighten-make=pavement,block,water,rail,strip,unfit,uncarried   made faults, each must be found (below)
##     ... --tighten-way=NAME                           each piece of one way: is it a deck, the rails near it
## Every square a way's middle line crosses has its ways built as the game builds them
## (core/ways.gd build(), into a node of this tool's own, freed again), and each piece is
## walked every STEP metres:
##   1. pavement: a kerb or pavement of one way inside another way's lanes, or inside a
##      town street's lanes (the squares' own roads), at the same height; and any way whose
##      lanes lie on a block's ground (its pavement or lot: inside the square, less the street);
##   2. water: anywhere water lies within REACH of a way's edge (a deck, its approach, the
##      land between), its road top less than FREEBOARD above that water;
##   3. rails (the bridge rule, B6 to B8): an edge of a deck, or of an approach to one that
##      core/ways.gd approach() names (B7), with no rail body RAIL_HIGH m high or more within
##      RAIL_NEAR of it, where the edge does not meet another way. A deck's kind whose look
##      gives it no rail is railed by the map's "rail" (B8); with the fitting off
##      (--tighten-make=unfit, core/ways.gd fit_rails) it is listed as the look's.
## Faults are gathered into places (a run of samples of one fault on one way within JOIN m),
## each listed with where it is, the way's name and the other's (a way, a street, a block).
## Counts by kind and by district (the block's id, or "country:<land>" in open country).
## Ends TIGHTEN: PASS or TIGHTEN: FAIL (n). With --tighten-make each made fault must be
## among those found: "TIGHTEN made <kind>: found" or "MISSED" (and then the run fails).
## The whole list is written to .test/tighten_<map>.txt as well.

const STEP := 2.0                # metres between samples along a piece
const FREEBOARD := 1.5           # a road's top must be this far above water lying near it
const REACH := 6.0               # water this far past a way's outer edge counts as near it
const SAME_HEIGHT := 3.0         # two surfaces this close in height meet (closer is a fault)
const RAIL_NEAR := 2.5           # a rail piece this near a deck edge's sample counts...
const RAIL_HIGH := 0.9           # ...if its body's top is this far above the road or more (B6)
const JOIN := 20.0               # samples of one fault this near each other are one place
const END_SKIP := 1.0            # a deck edge's first and last metre are not looked at

var main: Node
var city: Node
var W                            # city.ways
var places: Array = []           # each {kind, who, way, other, at: Vector2, n, worst, district}
var _open_place: Dictionary = {} # kind|way|other -> the place last added to (to join runs)
var made: Array = []
var squares := 0
var pieces_seen := 0
var samples := 0
var kerb_points := 0             # corners and middles of drawn kerb and pavement pieces looked at
var line_points := 0             # ends and middles of drawn dashes of paint looked at
var _rails_of: Dictionary = {}   # square -> the rails built in it (the middles of their bodies' tops)
var _pieces_of: Dictionary = {}  # square -> its pieces of ways (W.strips)
var made_bare_seen := false      # the made bare deck (--tighten-make=rail) was sampled
var lowest: Dictionary = {}      # way -> [its road top's least height above water lying near it, where, on a deck]


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	W = city.ways
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--tighten-make="):
			made = Array(arg.get_slice("=", 1).split(","))
	if made.has("uncarried") and W != null:
		W.carry_rails = false            # B7 off: no rail carries on along an approach, and the approaches must be found bare
	if made.has("unfit") and W != null:
		W.fit_rails = false              # the bridge rule's fitting off (B6 to B8): the rails as they were, and must be found missing
	if OS.get_cmdline_user_args().has("--tighten-uncut") and W != null:
		W.cut_junctions = false          # the junction cut off: the kerbs run on through the junctions, and must be found
	var began := Time.get_ticks_msec()
	if W == null or W.list.is_empty():
		print("TIGHTEN: PASS (the map %s has no ways: nothing to tighten; its streets are the squares' own, drawn by the ground)" % main.map_id)
		get_tree().quit()
		return
	var keys: Array = W.in_cell.keys()
	keys.sort()
	for k: Vector2i in keys:
		_square(k)
		squares += 1
		if squares % 40 == 0:
			await get_tree().process_frame
	# Then each square's pieces, against the rails of its own square and the eight round it: a
	# rail piece stands in the square its middle is in, so near a square's edge the one that
	# covers it may be the next square's (Iteration 154: read square by square, every fitted
	# deck showed a gap at each square's edge).
	var n := 0
	for k: Vector2i in keys:
		if not _pieces_of.has(k):
			continue
		var near := PackedVector3Array()
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				near.append_array(_rails_of.get(k + Vector2i(dx, dz), PackedVector3Array()))
		for p: Dictionary in _pieces_of[k]:
			pieces_seen += 1
			_piece(p, near)
		n += 1
		if n % 200 == 0:
			await get_tree().process_frame
	_report(began)


## One square: its ways built, read, and taken away again.
func _square(k: Vector2i) -> void:
	var list: Array = W.strips(k)
	if list.is_empty():
		return
	var root := Node3D.new()
	root.position = city.origin(k)
	add_child(root)
	W.keep_drawn = true
	W.drawn.clear()
	W.build(k, root)
	# 1. pavement, as drawn (Ada's J1): every kept kerb and pavement piece's corners and
	# middle, against another way's lanes and the squares' streets at its height.
	# And (J5) every dash of lane and centre line's ends and middle: none in another road's lanes.
	for d: Dictionary in W.drawn:
		for q: Vector3 in d["points"]:
			if d["what"] == "line":
				line_points += 1
			else:
				kerb_points += 1
			# (A line is looked for in another stretch's lanes between its two ends only, not in
			# a round end past its place: a road that ends where another carries on straight,
			# or that joins one, does not reach across the other's middle line.)
			var hit := _in_lanes_of(int(d["own"]), q, d["what"] == "line")
			if hit != "":
				_add("pavement", str(d["what"]), str(d["name"]), hit, Vector2(q.x, q.z), 0.0)
	W.drawn.clear()
	# Rails as built: their solid shapes (a multimesh keeps no copies' places in a run with
	# no window, so the shapes are what can be read). A rail's shape is a box 4 m long; a
	# rail's place here is the middle of its box's top.
	var rails := PackedVector3Array()
	for body: Node in root.find_children("WayThings", "", true, false):
		for cs: Node in body.get_children():
			if cs is CollisionShape3D and cs.shape is BoxShape3D and absf(cs.shape.size.x - 4.0) < 0.01:
				if made.has("strip") and absf(cs.shape.size.y - 1.2) < 0.01:
					continue             # (--tighten-make=strip: every parapet, 1.2 m high, taken away)
				rails.append((root.transform * body.transform * cs.transform).origin + Vector3.UP * cs.shape.size.y * 0.5)
	_rails_of[k] = rails
	_pieces_of[k] = list
	root.free()


func _piece(p: Dictionary, rails: PackedVector3Array) -> void:
	var look: Dictionary = W.look_of(str(p["kind"]))
	var kerb: Dictionary = look["kerb"] if look.get("kerb") is Dictionary else {}
	var lanes_half: float = float(p["width"]) * 0.5
	var paved: float = lanes_half + float(look.get("shoulder", W.VERGE)) if not look.is_empty() else lanes_half + W.VERGE
	var kerb_w := float(kerb.get("width", 0.3)) if not kerb.is_empty() else 0.0
	var kerb_h := float(kerb.get("height", 0.15)) if not kerb.is_empty() else 0.0
	var outer: float = paved + (kerb_w + float(kerb.get("pavement", 0.0)) if not kerb.is_empty() else 0.0)
	var deck: bool = p["deck"]
	var line: PackedVector3Array = p["line"]
	var across: PackedVector3Array = p["across"]
	var own: int = W.edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	var name := str(p["name"])
	var length := Vector2(line[0].x, line[0].z).distance_to(Vector2(line[1].x, line[1].z))
	var n_steps := maxi(1, ceili(length / STEP))
	var rail_given := _rail_given(look)
	var stretch_len: float = W.flat(p["ends"][0]).distance_to(W.flat(p["ends"][1]))
	var span: Vector2 = Vector2(0.0, stretch_len) if deck else W.approach(own)     # B6 a deck, B7 its approach
	if not W.fit_rails and not deck:
		span = Vector2.ZERO              # (the approaches are the fitting's: without it only decks are asked)
	if deck and p["kind"] == "made_bare":
		made_bare_seen = true
	if OS.get_cmdline_user_args().has("--tighten-way=" + name):
		var e0 := line[0].lerp(line[1], 0.5) + across[0] * outer
		var best := INF
		var best_r := Vector3.ZERO
		for r: Vector3 in rails:
			if Vector2(r.x, r.z).distance_to(Vector2(e0.x, e0.z)) < best:
				best = Vector2(r.x, r.z).distance_to(Vector2(e0.x, e0.z))
				best_r = r
		print("TIGHTEN way %s piece %s deck %s rails in square %d, right edge mid %s, nearest rail %.1f m at %s" % [name, p["ends"], deck, rails.size(), e0.round(), best, best_r.round()])
	if deck and not rail_given and not W.fit_rails and length > 2.0 * END_SKIP:
		var mid0 := line[0].lerp(line[1], 0.5)
		_add("rail", "look", name, "its kind '%s' is given no rail for decks on both edges" % p["kind"], Vector2(mid0.x, mid0.z), 0.0)
	for n in n_steps + 1:
		var t := float(n) / n_steps
		var mid := line[0].lerp(line[1], t)
		var side := across[0].lerp(across[1], t)
		var top := mid.y
		if not deck:
			var l := mid - side * outer
			var r := mid + side * outer
			top = maxf(city.height(mid.x, mid.z), maxf(city.height(l.x, l.z), city.height(r.x, r.z))) + W.LIFT
		samples += 1
		var flat := Vector2(mid.x, mid.z)
		# 1. pavement: (kerbs in another's lanes are read from what was drawn: _square)
		# this way's lanes on a block's ground.
		if not deck or top - city.height(mid.x, mid.z) < SAME_HEIGHT:
			for off: float in [-lanes_half * 0.9, 0.0, lanes_half * 0.9]:
				var q := mid + side * off
				var b := _on_block(Vector2(q.x, q.z))
				if b != "":
					_add("pavement", "block", name, b, Vector2(q.x, q.z), 0.0)
		# 2. water near the road, and the road's top above it.
		var wl: float = city.water_at(mid.x, mid.z)
		if top < wl + FREEBOARD + 3.0:
			var wet := false
			for f: float in [-1.0, -0.5, 0.0, 0.5, 1.0]:
				var q := mid + side.normalized() * (outer + REACH) * f
				if city.height(q.x, q.z) < city.water_at(q.x, q.z):
					wet = true
					break
			if wet and top - wl < float(lowest.get(name, [INF])[0]):
				lowest[name] = [top - wl, flat, deck]
			if wet and top < wl + FREEBOARD:
				_add("water", "deck" if deck else "land", name, "%.2f m above the water (%s)" % [top - wl, "deck" if deck else "on the land"], flat, top - wl)
		# 3. rails along both edges of a deck and of its approaches (B6 to B8).
		var along: float = lerpf(float(p["t"][0]), float(p["t"][1]), t) * stretch_len
		if (rail_given or W.fit_rails) and along > span.x + END_SKIP and along < span.y - END_SKIP:
			for s: float in [-1.0, 1.0]:
				var e := mid + side * outer * s
				var seen := false
				for r: Vector3 in rails:
					if Vector2(r.x, r.z).distance_squared_to(Vector2(e.x, e.z)) < RAIL_NEAR * RAIL_NEAR and r.y - top >= RAIL_HIGH and r.y - top < SAME_HEIGHT + 1.2:
						seen = true
						break
				if not seen and not W._on_another(own, Vector3(e.x, top, e.z)):
					var near := INF
					var dy := 0.0
					for r: Vector3 in rails:
						var dd := Vector2(r.x, r.z).distance_to(Vector2(e.x, e.z))
						if dd < near:
							near = dd
							dy = r.y - top
					_add("rail", "built" if deck else "approach", name, "no rail built on its %s edge%s (the nearest %.1f m away, its top %.1f m above the road)" % ["left" if s < 0.0 else "right", "" if deck else " of the approach", near, dy], Vector2(e.x, e.z), 0.0)


## Does the look give a rail along both edges of a deck?
func _rail_given(look: Dictionary) -> bool:
	var left := false
	var right := false
	for spec in look.get("pieces", []):
		if not spec is Dictionary or str(spec.get("where", "edge")) != "edge" or str(spec.get("on", "both")) == "land":
			continue
		if not Mods.data("street").has(str(spec.get("id", ""))):
			continue
		match str(spec.get("sides", "both")):
			"left": left = true
			"right": right = true
			_:
				left = true
				right = true
	return left and right


## The way or street whose lanes a point lies in, at its height ("" for none): any stretch
## near it but `own` and the stretches of the same way that touch `own`; then the squares'
## own streets (no way along them) on the land.
func _in_lanes_of(own: int, at: Vector3, square_ends := false) -> String:
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	var keys: Array = W.seg_keys[own] if own >= 0 else []
	var p := Vector2(at.x, at.z)
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for id in W.in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				if id == own:
					continue
				if own >= 0 and W.seg_way[id] == W.seg_way[own] and (keys.has(W.seg_keys[id][0]) or keys.has(W.seg_keys[id][1])):
					continue
				var s: PackedFloat32Array = W._ready_seg(id)
				var a := Vector2(s[0], s[1])
				var b := Vector2(s[2], s[3])
				var ab := b - a
				var t_raw := (p - a).dot(ab) / maxf(0.0001, ab.length_squared())
				if square_ends and (t_raw <= 0.0 or t_raw >= 1.0):
					continue
				var t := clampf(t_raw, 0.0, 1.0)
				var w: Dictionary = W.list[W.seg_way[id]]
				var y: float = lerpf(s[4], s[5], t) if s[7] > 0.5 else city.height(a.lerp(b, t).x, a.lerp(b, t).y)
				if p.distance_to(a + ab * t) < float(w["width"]) * 0.5 and absf(y - at.y) < SAME_HEIGHT:
					return "way " + str(w["name"])
	# The squares' own streets: an edge of the square that city.roads lists and no way runs along.
	var c := [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]
	for e in [[0, 1], [0, 2], [1, 3], [2, 3]]:
		var a: Vector2i = c[e[0]]
		var b: Vector2i = c[e[1]]
		if not city.roads.get(a, []).has(b) and not city.roads.get(b, []).has(a):
			continue
		if W.edges.has(city._road_key(a, b)):
			continue
		var fa: Vector2 = city.corner_flat(a)
		var fb: Vector2 = city.corner_flat(b)
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, fa, fb)) < city.ROAD_HALF - 0.3 and absf(city.height(at.x, at.z) - at.y) < SAME_HEIGHT:
			return "street %s-%s" % [a, b]
	return ""


## The block whose ground (pavement or lot) a point is on, or "".
func _on_block(p: Vector2) -> String:
	var k := Vector2i(roundi(p.x / city.cell_size), roundi(p.y / city.cell_size))
	if not city.cells.has(k):
		return ""
	if city.cells[k]["block"].get("ways_through", false):      # a block made for a way to cross (the avenue squares, the circle's greens: tools/make_green_blocks.py), as tools/check_ways.py reads it
		return ""
	var inner: float = city.cell_size * 0.5 - city.ROAD_HALF
	if absf(p.x - k.x * city.cell_size) < inner and absf(p.y - k.y * city.cell_size) < inner:
		return "block %s %s" % [city.cells[k]["block_id"], k]
	return ""


## One sample of a fault: joined to the place it continues, or a new place.
func _add(kind: String, sub: String, way: String, other: String, at: Vector2, value: float) -> void:
	var other_key := other if kind != "water" else ""
	if kind == "pavement" and sub == "block":
		other_key = other
	var key := "%s|%s|%s|%s" % [kind, sub, way, other_key]
	var last = _open_place.get(key)
	if last != null and last["last"].distance_to(at) < JOIN:
		last["n"] += 1
		last["last"] = at
		if kind == "water" and value < last["worst"]:
			last["worst"] = value
			last["other"] = other
			last["at"] = at
		return
	var place := {"kind": kind, "sub": sub, "way": way, "other": other, "at": at, "last": at, "n": 1, "worst": value, "district": _district(at)}
	places.append(place)
	_open_place[key] = place


func _district(at: Vector2) -> String:
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.y / city.cell_size))
	if city.cells.has(k):
		return str(city.cells[k]["block_id"])
	return "country:" + str(city.land_at(k).get("name", "?"))


## Whose a fault is to mend: the map and look are the PC's; core/ways.gd's drawing the Mac's.
static func whose(place: Dictionary) -> String:
	match "%s/%s" % [place["kind"], place["sub"]]:
		"pavement/kerb": return "Mac (core/ways.gd draws a way's kerb and pavement on through the junction)" if str(place["other"]).begins_with("way ") else "PC (a way laid along a square's street; or the Mac, if the street should give way)"
		"pavement/line": return "Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)"
		"pavement/block": return "PC (the map: a way over a block's ground)"
		"water/deck", "water/land": return "PC (the map: the way's heights)"
		"rail/look": return "PC (the look: ways_look.json gives the kind no deck rail)"
		"rail/built": return "Mac (core/ways.gd: no rail 0.9 m high was built on a deck's edge, B6 and B8)"
		"rail/approach": return "Mac (core/ways.gd: the rail does not carry on along the approach, B7)"
	return "?"


func _report(began: int) -> void:
	var by_kind: Dictionary = {}
	var by_sub: Dictionary = {}
	var by_district: Dictionary = {}
	var text := PackedStringArray()
	places.sort_custom(func(a, b): return [a["kind"], a["sub"], a["way"], a["at"].x] < [b["kind"], b["sub"], b["way"], b["at"].x])
	for pl: Dictionary in places:
		by_kind[pl["kind"]] = int(by_kind.get(pl["kind"], 0)) + 1
		var ks := "%s/%s" % [pl["kind"], pl["sub"]]
		by_sub[ks] = int(by_sub.get(ks, 0)) + 1
		if not by_district.has(pl["district"]):
			by_district[pl["district"]] = {}
		by_district[pl["district"]][pl["kind"]] = int(by_district[pl["district"]].get(pl["kind"], 0)) + 1
		var line := "TIGHTEN fault %s/%s at (%.0f, %.0f) [%s]: way %s; %s; %d samples (%.0f m); whose: %s" % [pl["kind"], pl["sub"], pl["at"].x, pl["at"].y, pl["district"], pl["way"], pl["other"], pl["n"], pl["n"] * STEP, whose(pl)]
		text.append(line)
		print(line)
	var bad := places.size()
	print("TIGHTEN looked at %d squares, %d pieces, %d samples, %d drawn kerb points and %d drawn line points of %d ways in %.0f s" % [squares, pieces_seen, samples, kerb_points, line_points, W.list.size(), (Time.get_ticks_msec() - began) / 1000.0])
	print("TIGHTEN by kind: %s" % JSON.stringify({"pavement": by_kind.get("pavement", 0), "water": by_kind.get("water", 0), "rail": by_kind.get("rail", 0)}))
	print("TIGHTEN by kind and part: %s" % JSON.stringify(by_sub))
	var carried: Array = []
	for id in W._approaches:
		var sp: Vector2 = W._approaches[id]
		if sp.y > sp.x:
			carried.append(sp.y - sp.x)
	carried.sort()
	if not carried.is_empty():
		print("TIGHTEN rails carried off the deck (B7): %d approaches, %.0f to %.0f m, half of them %.0f m or less" % [carried.size(), carried[0], carried[-1], carried[carried.size() / 2]])
	var low_ways: Array = lowest.keys()
	low_ways.sort_custom(func(a, b): return lowest[a][0] < lowest[b][0])
	for w: String in low_ways.slice(0, 8):
		print("TIGHTEN nearest the water: %s, its top %.2f m above it at (%.0f, %.0f)%s" % [w, lowest[w][0], lowest[w][1].x, lowest[w][1].y, " (deck)" if lowest[w][2] else ""])
	var dkeys: Array = by_district.keys()
	dkeys.sort()
	for d: String in dkeys:
		print("TIGHTEN by district %s: %s" % [d, JSON.stringify(by_district[d])])
	# Made faults: each must be among those found.
	var missed := 0
	for what: String in made:
		var want: Callable
		match what:
			"pavement": want = func(pl): return pl["kind"] == "pavement" and str(pl["way"]).begins_with("made_x")
			"block": want = func(pl): return pl["kind"] == "pavement" and pl["sub"] == "block" and str(pl["way"]).begins_with("made_x")
			"water": want = func(pl): return pl["kind"] == "water" and pl["way"] == made_water_way(main.map)
			"rail": want = func(pl): return pl["kind"] == "rail" and pl["sub"] == "look" and pl["way"] == "made_bare_deck"
			"uncarried": want = func(pl): return pl["kind"] == "rail" and pl["sub"] == "approach"
			"unfit": want = func(pl): return pl["kind"] == "rail" and pl["sub"] == "built" and not str(pl["way"]).begins_with("made_")
			"strip": want = func(pl): return pl["kind"] == "rail" and pl["sub"] == "built"
			_: want = func(_pl): return false
		var n := places.filter(want).size()
		if what == "rail" and W.fit_rails:
			# B8: a deck of a kind no look gives a rail is railed by the map's "rail", so the
			# made bare deck must be built, sampled, and found with no rail missing.
			var bare := places.filter(func(pl): return pl["kind"] == "rail" and pl["way"] == "made_bare_deck").size()
			var ok := made_bare_seen and bare == 0
			print("TIGHTEN made rail: %s (the bare kind's deck %s, %d rail places on it; B8 rails it)" % ["railed" if ok else "MISSED", "seen" if made_bare_seen else "NOT SEEN", bare])
			if not ok:
				missed += 1
			continue
		print("TIGHTEN made %s: %s (%d places)" % [what, "found" if n > 0 else "MISSED", n])
		if n == 0:
			missed += 1
	var path := "res://.test/tighten_%s.txt" % str(main.map_id).replace(":", "_")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test"))
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string("\n".join(text) + "\n")
		f.close()
	if missed > 0:
		print("TIGHTEN: FAIL (%d made faults missed; %d places)" % [missed, bad])
	elif bad == 0:
		print("TIGHTEN: PASS")
	else:
		print("TIGHTEN: FAIL (%d) pavement %d, water %d, rail %d" % [bad, by_kind.get("pavement", 0), by_kind.get("water", 0), by_kind.get("rail", 0)])
	get_tree().quit()


# --- made faults (--tighten-make=...), put into the map before the city reads it ---

## The way whose deck is lowered for the made water fault: the first that crosses the main
## river (mill_town_bridge on region.json), or the first way with a height anywhere.
static func made_water_way(map: Dictionary) -> String:
	var first := ""
	for w in map.get("ways", []):
		if not w is Dictionary:
			continue
		var high: bool = (w.get("run", []) as Array).any(func(p): return p is Array and p.size() >= 3)
		if high and str(w.get("name", "")) == "mill_town_bridge":
			return "mill_town_bridge"
		if high and first == "":
			first = str(w.get("name", ""))
	return first


static func made_map(base: Dictionary) -> Dictionary:
	var what: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--tighten-make="):
			what = Array(arg.get_slice("=", 1).split(","))
	var map: Dictionary = base.duplicate(true)
	var cs := float(map.get("cell_size", 100.0))
	var ways: Array = map.get("ways", [])
	map["ways"] = ways
	# A block square: the first one the grid lists.
	var k := Vector2i.ZERO
	var grid = map.get("grid")
	if grid is Dictionary:
		var o: Array = grid.get("origin", [0, 0])
		var rows: Array = grid.get("rows", [])
		var done := false
		for j in rows.size():
			for i in str(rows[j]).length():
				if str(rows[j])[i] != ".":
					k = Vector2i(int(o[0]) + i, int(o[1]) + j)
					done = true
					break
			if done:
				break
	var x := k.x * cs
	var z := k.y * cs
	if what.has("pavement") or what.has("block"):
		# Two avenues crossing in an X in the middle of a block: each one's pavement runs on
		# through the other's lanes, and both lie on the block's ground.
		ways.append({"name": "made_x_we", "kind": "avenue", "run": [[x - 40.0, z + 3.0], [x, z + 3.0], [x + 40.0, z + 3.0]], "lanes": 2})
		ways.append({"name": "made_x_ns", "kind": "avenue", "run": [[x + 3.0, z - 40.0], [x, z + 3.0], [x + 3.0, z + 40.0]], "lanes": 2})
	if what.has("water"):
		var name := made_water_way(map)
		var wl := float(map.get("water_level", 0.0))
		for w in ways:
			if w is Dictionary and str(w.get("name", "")) == name:
				for p in w["run"]:
					if p is Array and p.size() >= 3:
						p[2] = wl + 0.5
	if what.has("rail"):
		# A deck of a kind no look lists: nothing gives it a rail.
		ways.append({"name": "made_bare_deck", "kind": "made_bare", "run": [[x - 30.0, z - 25.0, 30.0], [x + 30.0, z - 25.0, 30.0]], "lanes": 2})
	return map
