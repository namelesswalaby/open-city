extends Node
## Development tool: the map's ways, tightened. Finds the three faults walaby saw on the new
## map (2026-12-06 09:23: "Many intersections need to be tailored so that sidewalks aren't in
## the middle of the road, and many bridges dip into the water or are missing guard rails").
##     -- --host --tighten --map=base:region          (no window; a few minutes)
##     -- --host --tighten                             the game's own map (city.json)
##     ... --tighten-make=pavement,block,water,rail,strip,unfit,uncarried,lamps,lampway,bare,decklow,deckland   made faults, each must be found (below)
##     ... --tighten-junctions                          every junction count fails the run (_junction_counts), not only lamps, things and tipped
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

const Ways := preload("res://core/ways.gd")
const STEP := 2.0                # metres between samples along a piece
const FREEBOARD := 1.5           # a road's top must be this far above water lying near it
const REACH := 6.0               # water this far past a way's outer edge counts as near it
const SAME_HEIGHT := 3.0         # two surfaces this close in height meet (closer is a fault)
const RAIL_NEAR := 2.5           # a rail piece this near a deck edge's sample counts...
const RAIL_HIGH := 0.9           # ...if its body's top is this far above the road or more (B6)
const JOIN := 20.0               # samples of one fault this near each other are one place
const END_SKIP := 1.0            # a deck edge's first and last metre are not looked at
const DECK_CLEAR := 0.05         # item 28: at a deck's end the land lies at least this far under the deck's drawn top...
const DECK_REACH := 10.0         # ...over this far onto the deck from each end, across the carriageway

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
# The junction counts (item 31; items 32 to 34 are held to them): see _junction_counts.
var _paving_of: Dictionary = {}  # square -> its pieces' paving as drawn: [{own, name, poly, box, y}]
var _walks_of: Dictionary = {}   # square -> its kerb and pavement pieces as drawn, the same
var _way_lamps: Array = []       # the feet of the ways' own lamps, as built
var _ends_of: Dictionary = {}    # stretch -> the across-edges of its drawn paving pieces [[left, right], ...] (the join)
var join_worst := 0.0            # metres: the furthest a drawn junction's join lies from its stretch's drawn end
var joins_seen := 0
var _paint_drawn: Dictionary = {}    # junction key -> how many pieces of paint (crossing stripes, waiting lines) build() drew for it (item 34)
var _built_junctions: Dictionary = {}    # junction key -> true: a drawn junction whose square was built here
var deck_ends_seen := 0         # item 28: the ends of decks looked at (_deck_ends)...
var deck_ends_bad: Array = []    # ...those where the land comes within DECK_CLEAR of the deck's drawn top: [where, way, clearance]
var deck_clear_least := INF      # the least clearance found at any deck end
var _kerbq: Array = []           # item 80: every kerb piece drawn, {own, name, pts (as core/ways.gd _keep), h: [its height over the road at each end], sq}
var all_counted: Array = []      # item 80: every place _count saw, [what, x, z, district, said], for .test/kerbs/
var counts: Dictionary = {}      # name -> places
var count_places: Dictionary = {}    # name -> [where, what] for the first few, to list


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
	if made.has("lamps"):
		city.keep_off_ways = false       # J6 off: the block's lamps and street things stand where they did, and must be found in the road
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
	await _junction_counts(keys)
	await _kerb_counts()
	_deck_ends()
	_report(began)


## 4. Item 28 (Windows 49: "A thin green line across the whole road marks where the deck meets
## the bank: the grass shows through"): every end of every deck, the land under its first
## DECK_REACH metres (or half the deck, if shorter) across its carriageway, every half metre each
## way, against the deck's top as drawn (core/ways.gd deck_top). An end where the land comes
## within DECK_CLEAR of the top anywhere is counted ("deck_ends"), and fails the run.
func _deck_ends() -> void:
	for id in W.seg.size():
		if W.seg[id][7] < 0.5:
			continue
		var s: PackedFloat32Array = W._ready_seg(id)
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var len := a.distance_to(b)
		if len < 0.5:
			continue
		var half := float(W.list[W.seg_way[id]]["width"]) * 0.5
		var name := str(W.list[W.seg_way[id]]["name"])
		for e in 2:
			var from := a if e == 0 else b
			var u := (b - a) / len * (1.0 if e == 0 else -1.0)
			var right := Vector2(-u.y, u.x)
			deck_ends_seen += 1
			var least := INF
			var worst_at := Vector2.ZERO
			var d := 0.05
			while d <= minf(DECK_REACH, len * 0.5):
				var o := -half
				while o <= half + 0.001:
					var q := from + u * d + right * o
					var clear: float = W.deck_top(id, q.x, q.y) - city.height(q.x, q.y)
					if clear < least:
						least = clear
						worst_at = Vector2(d, o)
					o += 0.5
				d += 0.5
			deck_clear_least = minf(deck_clear_least, least)
			if least < DECK_CLEAR:
				var h_end: float = s[4] if e == 0 else s[5]
				var h_far: float = s[5] if e == 0 else s[4]
				deck_ends_bad.append([from, name, least, "worst %.2f m on, %.2f m across; the deck %.2f m at its end, %.2f m at its other end %.0f m off; the land at the end %.2f m" % [worst_at.x, worst_at.y, h_end, h_far, len, city.height(from.x, from.y)]])


## One square: its ways built, read, and taken away again.
func _square(k: Vector2i) -> void:
	var list: Array = W.strips(k)
	if list.is_empty() and not W._junctions_in.has(k):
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
	var paving: Array = []
	var walks: Array = []
	for d: Dictionary in W.drawn:
		if d["what"] == "paving" or d["what"] == "kerb":
			var poly: PackedVector2Array
			var rec: Dictionary
			if d.has("poly"):            # (a junction's surface or corner pavement: a polygon of its own)
				poly = d["poly"]
				rec = {"own": int(d["own"]), "name": str(d["name"]), "poly": poly, "box": _box_of(poly), "y": float(d["y"])}
			else:
				var pts: PackedVector3Array = d["points"]
				poly = PackedVector2Array([Vector2(pts[0].x, pts[0].z), Vector2(pts[1].x, pts[1].z), Vector2(pts[3].x, pts[3].z), Vector2(pts[2].x, pts[2].z)])
				rec = {"own": int(d["own"]), "name": str(d["name"]), "poly": poly, "box": _box_of(poly), "y": (pts[0].y + pts[3].y) * 0.5}
				if d["what"] == "paving" and int(d["own"]) >= 0:
					if not _ends_of.has(int(d["own"])):
						_ends_of[int(d["own"])] = []
					_ends_of[int(d["own"])].append([Vector2(pts[0].x, pts[0].z), Vector2(pts[1].x, pts[1].z)])
					_ends_of[int(d["own"])].append([Vector2(pts[2].x, pts[2].z), Vector2(pts[3].x, pts[3].z)])
			(paving if d["what"] == "paving" else walks).append(rec)
			if d["what"] == "kerb" and d.has("h") and not d.has("poly"):
				_kerbq.append({"own": int(d["own"]), "name": str(d["name"]), "pts": d["points"], "h": d["h"], "sq": k})
		if d["what"] == "cutline":
			# Item 708: a dash left out at a ramp's mouth must have met another road's lanes
			# (one of its ends or its middle): else it was cut where nothing lies across it.
			_dash_cuts += 1
			var met := false
			for q: Vector3 in d["points"]:
				if _in_lanes_of(int(d["own"]), q, false) != "" or _at_street_corner(q):
					met = true
			if not met:
				_dash_stray += 1
				_dash_stray_at.append("%s at (%.0f, %.0f)" % [d["name"], d["points"][1].x, d["points"][1].z])
			continue
		if d["what"] == "paving" or d.has("poly"):
			continue
		for q: Vector3 in d["points"]:
			if d["what"] == "line":
				line_points += 1
			else:
				kerb_points += 1
			# (A line is looked for in another stretch's lanes between its two ends only, not in
			# a round end past its place: a road that ends where another carries on straight,
			# or that joins one, does not reach across the other's middle line.)
			# (A junction's own kerb, as a line, is looked for between a stretch's ends only: an arm
			# that ends at the junction has no lanes past its place, and the kerb opposite its mouth,
			# on the side that carries on, is the junction's to draw: N7.)
			var hit := _in_lanes_of(int(d["own"]), q, d["what"] == "line" or int(d["own"]) <= -1000)
			if hit != "":
				_add("pavement", str(d["what"]), str(d["name"]), hit, Vector2(q.x, q.z), 0.0)
	for d: Dictionary in W.drawn:
		if d.has("key") and (d["what"] == "crossing" or d["what"] == "line"):
			_paint_drawn[d["key"]] = int(_paint_drawn.get(d["key"], 0)) + 1
	for rec: Dictionary in W._junctions_in.get(k, []):
		_built_junctions[rec["key"]] = true
	W.drawn.clear()
	_paving_of[k] = paving
	if made.has("bare"):
		# (--tighten-make=pavement,bare: the made X's kerb and pavement pieces within BARE m of
		# its crossing left out, as if the corners were not paved: its corners must be found)
		walks = walks.filter(func(r): return not _bare_near(r["poly"]))
	_walks_of[k] = walks
	# The way's own lamps as built: their posts' shapes (a box 0.22 m across), each one's foot.
	for body: Node in root.find_children("WayLamps", "", true, false):
		for cs: Node in body.get_children():
			if cs is CollisionShape3D and cs.shape is BoxShape3D and absf(cs.shape.size.x - 0.22) < 0.01:
				_way_lamps.append((root.transform * body.transform * cs.transform).origin - Vector3.UP * cs.shape.size.y * 0.5)
	# Rails as built: their solid shapes (a multimesh keeps no copies' places in a run with
	# no window, so the shapes are what can be read). A rail's shape is a box or lapped piece about 4 m long; a
	# rail's place here is the middle of its box's top.
	var rails := PackedVector3Array()
	for body: Node in root.find_children("WayThings", "", true, false):
		for cs: Node in body.get_children():
			if cs is CollisionShape3D and cs.shape is BoxShape3D and absf(cs.shape.size.x - 4.0) < 0.01:
				if made.has("strip") and absf(cs.shape.size.y - 1.2) < 0.01:
					continue             # (--tighten-make=strip: every parapet, 1.2 m high, taken away)
				rails.append((root.transform * body.transform * cs.transform).origin + Vector3.UP * cs.shape.size.y * 0.5)
			elif cs is CollisionShape3D and cs.shape is ConvexPolygonShape3D and not cs.name.begins_with("Kerb"):      # (not the road's kerbs, which lie in the same body; a piece that runs on into its neighbours: core/ways.gd _lapped)
				var top := 0.0
				for q: Vector3 in cs.shape.points:
					top = maxf(top, q.y)
				if made.has("strip") and absf(top - 0.6) < 0.01:
					continue
				rails.append((root.transform * body.transform * cs.transform).origin + Vector3.UP * top)
	_rails_of[k] = rails
	_pieces_of[k] = list
	root.free()


func _piece(p: Dictionary, rails: PackedVector3Array) -> void:
	var look: Dictionary = W.look_of(str(p["kind"]))
	var kerb: Dictionary = look["kerb"] if look.get("kerb") is Dictionary else {}
	var lanes_half: float = float(p["width"]) * 0.5
	var paved: float = lanes_half + W.shoulder_of(p, look)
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


## The junction counts (item 31, from Ada's Iteration 159: the faults in walaby's photo of
## 12:44), each a number of places on the map:
##   lamps   a block's lamp (its ring or its lot, city.lamp_spots) standing in a carriageway
##           (any way's paving, or a street of the squares'), at its height;
##   way_lamps  a way's own lamp the same (one on its own median is not): N9's keep-out, item 34;
##   things  a block's street thing (the mix, the roadside runs, its own) in a carriageway;
##   posts   a traffic light's post (city.signal_posts) in a carriageway (item 34's slots);
##   tipped  a block's or a way's lamp whose up is not straight up (more than 0.05 degrees);
##   crossings  a striped crossing (the ground's, at a marked street's end) with another
##           road's paving over part of it, so it shows in pieces; or one not square across
##           the road it crosses (none can be yet: the ways draw no crossings);
##   paving  two ways' paving drawn over each other at one height, more than PAVE_MIN m2 (both
##           arms run to the junction's middle: J2, the one surface, not built);
##   corners at a junction of ways, each corner between two neighbouring arms with kerbs (25 to
##           175 degrees apart): points every CORNER_STEP m between where the kerbs meet (the
##           arc, radius 0 today) and where the backs of the pavements meet, any not on a drawn
##           kerb or pavement piece (the pale wedges).
## Each place is listed (the first few) and counted in "TIGHTEN junction counts".
## Item 34 (N8, N9), at every junction the ways draw:
##   crossings  (as well) a junction's own crossing stripe with another way's paving under a
##           corner or its middle;
##   paint   a piece of the junction's paint (junction_paint_of) that build() did not draw;
##   waiting where a lane comes in to a line, a waiting car's front (ambient.gd's line) less
##           than WAIT_LO or more than WAIT_HI m outside the arm's mouth, or inside the surface
##           as it is at the mouths (outline_of);
##   slot_lamps  a corner slot's lamp (slot_lamps_of) with no lamp post built at its foot, or
##           one built more than 0.02 m off the top of what it stands on;
##   kept_out  a way's lamp, or a block's lamp or street thing, inside a drawn junction's
##           ground that is not one of its slot lamps (the keep-out).
const WAIT_LO := 3.5
const WAIT_HI := 5.5
var waiting_seen := 0
var waiting_range := Vector2(INF, -INF)
var slot_lamps_seen := 0
var paint_seen := 0
func _slot_counts() -> void:
	for c in ["paint", "waiting", "slot_lamps", "kept_out"]:
		counts[c] = 0
		count_places[c] = []
	if W.junctions == null:
		return
	var ambient: Node = load("res://mods/base/scripts/ambient.gd").new()
	var slot_feet: Array = []
	for j: Vector2i in W.junctions.records:
		var rec: Dictionary = W.junctions.records[j]
		if not rec.get("drawn", false):
			continue
		var built: bool = _built_junctions.has(j)
		var paint: Array = W.junction_paint_of(rec)
		paint_seen += paint.size()
		if built and W.junction_paint and int(_paint_drawn.get(j, 0)) < paint.size():
			_count("paint", Vector3(rec["at"].x, 0.0, rec["at"].y), "the junction at %s: %d of %d pieces of paint drawn" % [j, int(_paint_drawn.get(j, 0)), paint.size()])
		elif built and not W.junction_paint:
			_count("paint", Vector3(rec["at"].x, 0.0, rec["at"].y), "the junction at %s: its paint left out" % [j])
		for one: Dictionary in paint:
			if one["what"] != "crossing":
				continue
			var a: Dictionary = rec["arms"][one["arm"]]
			var own: int = W.edges.get(city._road_key(j, a["to"]), -1)
			var q: PackedVector2Array = one["poly"]
			var mid := (q[0] + q[1] + q[2] + q[3]) * 0.25
			for p: Vector2 in [mid, q[0].lerp(mid, 0.1), q[1].lerp(mid, 0.1), q[2].lerp(mid, 0.1), q[3].lerp(mid, 0.1)]:
				if W.on_paving_of_another(own, Vector3(p.x, city.height(p.x, p.y), p.y)):
					_count("crossings", Vector3(p.x, 0.0, p.y), "the junction at %s's crossing on the arm to %s, another way's paving under it" % [j, a["to"]])
					break
		# the line a lane waits at, as the traffic reads it
		var surface: PackedVector2Array = W.junctions.outline_of(rec, true)
		for a: Dictionary in rec["arms"]:
			if not a["cut"] or not a["incoming"] or city.line_at(a["to"], j) == "":
				continue
			var front: float = ambient._sizes(city, j, a["to"]).x
			var off: float = front - float(a["mouth"])
			var u: Vector2 = a["dir"]
			var right := Vector2(u.y, -u.x)
			var old_off := minf(float(a["paved"]) - 0.5, maxf(0.35, float(a["median"]) * 0.5) + Ways.LANE * 0.5)
			var nose: Vector2 = rec["at"] + u * front + right * old_off
			var lane_nose := nose
			if a["way"] >= 0:
				lane_nose = rec["at"] + u * front + right * Ways.lane_offset(W.list[a["way"]], 0)
			waiting_seen += 1
			waiting_range = Vector2(minf(waiting_range.x, off), maxf(waiting_range.y, off))
			var inside := Geometry2D.is_point_in_polygon(nose, surface) or Geometry2D.is_point_in_polygon(lane_nose, surface)
			if off < WAIT_LO or off > WAIT_HI or inside:
				_count("waiting", Vector3(lane_nose.x, 0.0, lane_nose.y), "the junction at %s, the lane in from %s: a waiting car's front %.2f m outside the mouth%s" % [j, a["to"], off, ", inside the surface" if inside else ""])
		if not built:
			continue
		for one: Dictionary in W.slot_lamps_of(rec):
			var want: Vector3 = (one["xform"] as Transform3D).origin
			slot_lamps_seen += 1
			slot_feet.append(want)
			var got := false
			var dy := INF
			for foot: Vector3 in _way_lamps:
				if Vector2(foot.x - want.x, foot.z - want.z).length() < 0.1:
					got = true
					dy = minf(dy, absf(foot.y - want.y))
			if not got or not W.slot_lamps:
				_count("slot_lamps", want, "the junction at %s's corner %d: no lamp built in its slot" % [j, one["corner"]])
			elif dy > 0.02:
				_count("slot_lamps", want, "the junction at %s's corner %d: its lamp %.2f m off the top it stands on" % [j, one["corner"], dy])
	ambient.free()
	# The keep-out: nothing but the slots' lamps stands in a drawn junction's ground.
	var is_slot := func(at: Vector3) -> bool:
		for f: Vector3 in slot_feet:
			if Vector2(f.x - at.x, f.z - at.z).length() < 0.1:
				return true
		return false
	var in_ground := func(at: Vector3) -> bool:
		var g = W.junctions.ground_of(Vector2(at.x, at.z))
		return g != null and W.junctions.records[g].get("drawn", false)
	for at: Vector3 in _way_lamps:
		if in_ground.call(at) and not is_slot.call(at):
			_count("kept_out", at, "a way's lamp inside the junction at %s's ground" % [W.junctions.ground_of(Vector2(at.x, at.z))])
	var cells_seen: Dictionary = {}
	for j: Vector2i in _built_junctions:
		var k := Vector2i(roundi(W.junctions.records[j]["at"].x / city.cell_size), roundi(W.junctions.records[j]["at"].y / city.cell_size))
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				if city.cells.has(k + Vector2i(dx, dz)):
					cells_seen[k + Vector2i(dx, dz)] = true
	for c: Vector2i in cells_seen:
		var o: Vector3 = city.origin(c)
		for list: Array in city.lamp_spots(c):
			for spot: Transform3D in list:
				if in_ground.call(o + spot.origin):
					_count("kept_out", o + spot.origin, "the block %s's lamp inside a drawn junction's ground" % city.cells[c]["block_id"])
		for t: Dictionary in city.street_things(c):
			var at: Vector3 = o + (t["xform"] as Transform3D).origin
			if in_ground.call(at):
				_count("kept_out", at, "the block %s's %s inside a drawn junction's ground" % [city.cells[c]["block_id"], t["id"]])
	print("TIGHTEN junction slots: %d pieces of paint, %d lanes to a line (a waiting car's front %.2f to %.2f m outside the mouth), %d slot lamps" % [paint_seen, waiting_seen, waiting_range.x, waiting_range.y, slot_lamps_seen])


const PAVE_MIN := 0.5
const CORNER_STEP := 0.5
const CORNER_MIN := 0.5          # m2 of a corner on no pavement before it counts (one or two points on a piece's very edge are not a wedge)
func _junction_counts(keys: Array) -> void:
	for c in ["lamps", "way_lamps", "things", "posts", "tipped", "crossings", "paving", "corners", "overlap", "join"]:
		counts[c] = 0
		count_places[c] = []
	# Lamps, things and posts.
	var cells_seen: Dictionary = {}
	for k: Vector2i in keys:
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				var c: Vector2i = k + Vector2i(dx, dz)
				if city.cells.has(c):
					cells_seen[c] = true
	var n := 0
	for c: Vector2i in cells_seen:
		var o: Vector3 = city.origin(c)
		var spots: Array = city.lamp_spots(c)
		for list: Array in spots:
			for spot: Transform3D in list:
				var xf := spot
				if made.has("tipped"):
					xf.basis = Basis(Vector3.RIGHT, deg_to_rad(2.0)) * xf.basis      # (--tighten-make=tipped: every block lamp leant 2 degrees, and must be found)
				var at: Vector3 = o + xf.origin
				if W.in_any_carriageway(at):
					_count("lamps", at, "the block %s's lamp" % city.cells[c]["block_id"])
				if rad_to_deg(xf.basis.y.normalized().angle_to(Vector3.UP)) > 0.05:
					_count("tipped", at, "the block %s's lamp, %.2f degrees" % [city.cells[c]["block_id"], rad_to_deg(xf.basis.y.normalized().angle_to(Vector3.UP))])
		for t: Dictionary in city.street_things(c):
			var at: Vector3 = o + (t["xform"] as Transform3D).origin
			if W.in_any_carriageway(at):
				_count("things", at, "the block %s's %s" % [city.cells[c]["block_id"], t["id"]])
		n += 1
		if n % 100 == 0:
			await get_tree().process_frame
	for at: Vector3 in _way_lamps:
		if W.in_any_carriageway(at) and not _on_median(at):
			_count("way_lamps", at, "a way's lamp")
	for post: Array in city.signal_posts:
		var spot: Vector3 = post[2]
		var at := Vector3(spot.x, city.height(spot.x, spot.z), spot.z)
		if W.in_any_carriageway(at):
			_count("posts", at, "the light at %s for the arm from %s" % [post[0], post[1]])
	# Crossings: each marked street's end at a junction, its stripes (0.7 to 3.3 m past the
	# junction's square, the ground shader's) looked at every 0.5 m across, 3 along.
	for j: Vector2i in city.roads:
		if j.y == Ways.ROW:
			continue
		var near_way := false
		for dx in [0, 1]:
			for dz in [0, 1]:
				if W.in_cell.has(j - Vector2i(dx, dz)):
					near_way = true
		if not near_way:
			continue
		if W.junction_paint and W.junctions != null and W.junctions.records.get(j, {}).get("drawn", false):
			continue                     # (item 34: a junction the ways draw paints its own crossings; the ground leaves them out there, city.gd's "owned")
		var mid: Vector2 = city.corner_flat(j)
		for nb: Vector2i in city.roads[j]:
			if nb.y == Ways.ROW or not city.street_marked(j, nb):
				continue
			var go: Vector2 = (city.corner_flat(nb) - mid).normalized()
			var side := Vector2(-go.y, go.x)
			var hit := false
			for along: float in [0.7, 2.0, 3.3]:
				var a: float = city.ROAD_HALF + along
				var s: float = -city.ROAD_HALF + 0.25
				while s < city.ROAD_HALF and not hit:
					var q: Vector2 = mid + go * a + side * s
					if W.on_paving_of_another(-1, Vector3(q.x, city.height(q.x, q.y), q.y)):
						hit = true
					s += 0.5
			if hit:
				_count("crossings", Vector3(mid.x + go.x * (city.ROAD_HALF + 2.0), 0.0, mid.y + go.y * (city.ROAD_HALF + 2.0)), "the crossing at %s on the street to %s, a way's paving over part of it" % [j, nb])
	await get_tree().process_frame
	_slot_counts()
	await get_tree().process_frame
	# Paving on paving, square by square.
	for k: Vector2i in _paving_of:
		var list: Array = _paving_of[k]
		var seen_here: Array = []
		for i in list.size():
			var a: Dictionary = list[i]
			for jj in range(i + 1, list.size()):
				var b: Dictionary = list[jj]
				if a["own"] == b["own"] or not (a["box"] as Rect2).intersects(b["box"]):
					continue
				if absf(float(a["y"]) - float(b["y"])) >= SAME_HEIGHT:
					continue
				if a["own"] >= 0 and b["own"] >= 0 and W.seg_way[a["own"]] == W.seg_way[b["own"]]:
					var ka: Array = W.seg_keys[a["own"]]
					var kb: Array = W.seg_keys[b["own"]]
					if ka.has(kb[0]) or ka.has(kb[1]):
						continue             # (one way's two stretches at a bend: its own joint, not a junction)
				var area := 0.0
				var centre := Vector2.ZERO
				for piece: PackedVector2Array in Geometry2D.intersect_polygons(a["poly"], b["poly"]):
					var pa := absf(_area(piece))
					area += pa
					centre = piece[0]
				if area > 0.05:
					seen_here.append([centre, area, "%s over %s" % [a["name"], b["name"]]])
		# One place for each junction's worth (overlaps within JOIN m of each other).
		var groups: Array = []
		for s: Array in seen_here:
			var joined := false
			for g: Array in groups:
				if (g[0] as Vector2).distance_to(s[0]) < JOIN:
					g[1] += s[1]
					joined = true
					break
			if not joined:
				groups.append([s[0], s[1], s[2]])
		for g: Array in groups:
			if g[1] > PAVE_MIN:
				_count("paving", Vector3(g[0].x, 0.0, g[0].y), "%s, %.1f m2" % [g[2], g[1]])
	await get_tree().process_frame
	# Corner gaps.
	var places_done: Dictionary = {}
	for id in W.seg_keys.size():
		for j: Vector2i in W.seg_keys[id]:
			if places_done.has(j):
				continue
			places_done[j] = true
			_corners_at(j)
	await get_tree().process_frame
	await _junction_ground()


const OVERLAP_STEP := 0.5
const OVERLAP_MIN := 0.5         # m2 of a block's paved ground under a way's pavement at one junction before it counts
const OVERLAP_REACH := 40.0      # a junction's ground is looked at this far from its place at most
const JOIN_TRUE := 0.001         # a stretch's drawn end and its junction's join meet to this (N5)
## At each junction (core/junctions.gd's record): (1) `overlap`, a block's paved ground (the
## ground's pavement ring) and a way's drawn pavement over each other, looked at every 0.5 m
## over the junction's ground and its arms' pavements; (2) `join`, for each arm a stretch is
## drawn on, the stretch's drawn end against the junction's join, both edges, to 1 mm.
func _junction_ground() -> void:
	var J = W.junction_records()
	var n := 0
	for j: Vector2i in J.records:
		var rec: Dictionary = J.records[j]
		var at: Vector2 = rec["at"]
		var y: float = W.pos(j).y if j.y == Ways.ROW else city.height(at.x, at.y)
		var has_street := false
		var has_way := false
		var reach := 0.0
		for a: Dictionary in rec["arms"]:
			has_street = has_street or int(a["way"]) < 0
			has_way = has_way or int(a["way"]) >= 0
			reach = maxf(reach, minf(OVERLAP_REACH, float(a["join"]) + float(a["outer"])))
		if has_street and has_way:
			var area := 0.0
			var steps := ceili(reach * 2.0 / OVERLAP_STEP)
			for u in steps:
				for v in steps:
					var p := at + Vector2(-reach + (u + 0.5) * OVERLAP_STEP, -reach + (v + 0.5) * OVERLAP_STEP)
					if _on_pavement_ring(p) and _on_walk(p, y):
						area += OVERLAP_STEP * OVERLAP_STEP
			if area > OVERLAP_MIN:
				_count("overlap", Vector3(at.x, y, at.y), "the junction at %s: %.1f m2 of a block's paved ground under a way's pavement" % [j, area])
		if rec.get("drawn", false):
			for a: Dictionary in rec["arms"]:
				if not a["cut"] or int(a["way"]) < 0:
					continue
				var id: int = W.edges.get(city._road_key(j, a["to"]), -1)
				if id < 0 or float(a["join"]) >= float(a["reach"]) - 0.01:
					continue
				var u: Vector2 = a["dir"]
				var mid: Vector2 = at + u * float(a["join"])
				var e1: Vector2 = mid + Vector2(u.y, -u.x) * float(a["paved"])
				var e2: Vector2 = mid + Vector2(-u.y, u.x) * float(a["paved"])
				var best := INF
				for e: Array in _ends_of.get(id, []):
					best = minf(best, minf(maxf(e1.distance_to(e[0]), e2.distance_to(e[1])), maxf(e1.distance_to(e[1]), e2.distance_to(e[0]))))
				joins_seen += 1
				if best == INF:
					continue                 # (its stretch lies in no square the finder built: a square with no ways' middle line)
				join_worst = maxf(join_worst, best)
				if best > JOIN_TRUE:
					_count("join", Vector3(mid.x, y, mid.y), "the junction at %s, its arm to %s: the stretch's drawn end is %.3f m from the join" % [j, a["to"], best])
		n += 1
		if n % 100 == 0:
			await get_tree().process_frame


const BARE := 14.0
func _bare_near(poly: PackedVector2Array) -> bool:
	for w in main.map.get("ways", []):
		if w is Dictionary and str(w.get("name", "")) == "made_x_we":
			var c: Array = w["run"][1]
			var mid := (poly[0] + poly[1] + poly[2] + poly[3]) * 0.25
			return mid.distance_to(Vector2(float(c[0]), float(c[1]))) < BARE
	return false


## Item 80 (walaby, 2026-12-06 20:15: "lots of curbs and sidewalks need fixing"): every kerb
## piece a way draws (its stretches' and its junctions' corners), over the whole map:
##   kerb_end     an end of a kerb standing more than END_H over the road where nothing walkable
##                carries on: probes END_PROBE m past the end, at a quarter, half and three
##                quarters across, none on a drawn kerb or pavement piece or a block's paved ring
##                (a kerb that stops in mid-air; a dropped kerb, down to the road at a mouth, is not);
##   kerb_air     on land (not a deck), the land GROUND_OUT m behind the pavement's back more
##                than the back wall's 0.6 m (+ GROUND_TOL) under the pavement's top: a gap under it;
##   kerb_buried  on land, the land at the pavement's middle more than GROUND_TOL over its top:
##                grass through the pavement.
## Made faults, each must be found: --tighten-make=kerbend (every tenth kerb piece left out: its
## neighbours' ends), kerbstop (core/ways.gd drop_bare_ends off: the corners' kerbs end in mid-air
## at a bare street again), kerbsink (pavements read 0.3 m low: buried), kerbfloat (1 m high: air).
const END_H := 0.03
const END_PROBE := 0.15
const GROUND_OUT := 0.3
const GROUND_TOL := 0.05
const KERB_STEP := 0.02                # two kerb ends meeting in an L at tops further apart than this: a step, an end in mid-air
var _dash_cuts := 0                     # dashes of lane and centre line left out at another road's lanes (item 708)
var _dash_stray := 0                    # of those, cut where no end nor the middle meets another road's lanes
var _dash_stray_at: Array = []
var _kerb_steps := 0                    # L joins with a step (_kerb_counts)
var _bare_way_ends := 0                 # ends at a stretch's bare end (core/ways.gd _bare_end)
func _kerb_counts() -> void:
	_kerb_steps = 0
	_bare_way_ends = 0
	for c in ["kerb_end", "kerb_air", "kerb_buried"]:
		counts[c] = 0
		count_places[c] = []
	if made.has("kerbend"):
		var kept: Array = []
		var gone: Array = []
		for i in _kerbq.size():
			if i % 10 == 5:
				gone.append(_kerbq[i])
			else:
				kept.append(_kerbq[i])
		_kerbq = kept
		for g: Dictionary in gone:          # (and out of what the probes look on)
			var list: Array = _walks_of.get(g["sq"], [])
			var p: PackedVector3Array = g["pts"]
			var first := Vector2(p[0].x, p[0].z)
			var last := Vector2(p[3].x, p[3].z)
			_walks_of[g["sq"]] = list.filter(func(r): return not ((r["poly"] as PackedVector2Array).size() == 4 and r["poly"][0].is_equal_approx(first) and r["poly"][2].is_equal_approx(last)))
	var ends_at: Array = []                  # [Vector2] places counted, so one end met twice (two squares) is one
	var air_at: Dictionary = {}              # way name -> [Vector2] places, joined within JOIN
	var n := 0
	# Every kerb end's face corner (its road edge), by metre square: [piece, place, top's height].
	# Where a corner has no radius and the block no pavement ring (Stanehollow), the way's kerb and
	# the junction's corner kerb meet in an L at one point, and the probes straight past either end
	# land in the other road: met, not open, if the two tops are at one height (item 80, second pass).
	var face: Dictionary = {}
	for qi in _kerbq.size():
		var pq: PackedVector3Array = _kerbq[qi]["pts"]
		for e in 2:
			var at := Vector2(pq[0].x, pq[0].z) if e == 0 else Vector2(pq[2].x, pq[2].z)
			var key := Vector2i(floori(at.x), floori(at.y))
			if not face.has(key):
				face[key] = []
			face[key].append([qi, at, pq[0].y if e == 0 else pq[2].y])
	for qi in _kerbq.size():
		var q: Dictionary = _kerbq[qi]
		var p: PackedVector3Array = q["pts"]
		var h: Array = q["h"]
		var a0 := Vector2(p[0].x, p[0].z)
		var a1 := Vector2(p[1].x, p[1].z)
		var b0 := Vector2(p[2].x, p[2].z)
		var b1 := Vector2(p[3].x, p[3].z)
		for e in 2:
			var hh: float = h[e]
			if hh <= END_H:
				continue
			var e0: Vector2 = a0 if e == 0 else b0
			var e1: Vector2 = a1 if e == 0 else b1
			var far: Vector2 = (b0 + b1) * 0.5 if e == 0 else (a0 + a1) * 0.5
			var mid := (e0 + e1) * 0.5
			if mid.distance_to(far) < 0.01:
				continue
			var out := (mid - far).normalized()
			var y: float = p[0].y if e == 0 else p[2].y
			var open := true
			for f: float in [0.25, 0.5, 0.75]:
				var probe: Vector2 = e0.lerp(e1, f) + out * END_PROBE
				if _on_walk(probe, y) or _on_pavement_ring(probe):
					open = false
					break
			if open and _meets_kerb_end(face, qi, e0, y):
				open = false                 # (an L: another kerb's end turns the corner from the same point, at the same height)
			elif open and _meets_kerb_end(face, qi, e0, y, 1.0):
				_kerb_steps += 1           # (an L with a step between the two tops: still an end, and counted apart for --tighten-make=undressed)
			if open and not ends_at.any(func(o): return o.distance_to(mid) < 1.0):
				ends_at.append(mid)
				var own_e: int = q["own"]
				if own_e >= 0 and own_e < W.seg_keys.size():
					for k2 in 2:
						var jk: Vector2i = W.seg_keys[own_e][k2]
						if W.flat(jk).distance_to(mid) < 20.0 and W._bare_end(jk, W.seg_keys[own_e][1 - k2], true):
							_bare_way_ends += 1     # (at a way's end where nothing kerbed carries on: --tighten-make=wayend)
				_count("kerb_end", Vector3(mid.x, y, mid.y), "%s: its kerb ends %.2f m over the road with nothing past it" % [q["name"], hh])
		# The ground at its back, and under its pavement, on land.
		var own: int = q["own"]
		if own < 0 or own >= W.seg.size() or W.seg[own][7] >= 0.5:
			continue
		for e in 2:
			var pr: Vector3 = p[0] if e == 0 else p[2]
			var po: Vector3 = p[1] if e == 0 else p[3]
			var across := Vector2(po.x - pr.x, po.z - pr.z)
			if across.length() < 0.05:
				continue
			var back := Vector2(po.x, po.z) + across.normalized() * GROUND_OUT
			var mid := Vector2(pr.x + po.x, pr.z + po.z) * 0.5
			var top: float = po.y
			if made.has("kerbsink"):
				top -= 0.3                   # (--tighten-make=kerbsink: every pavement read 0.3 m lower: kerb_buried must be found)
			elif made.has("kerbfloat"):
				top += 1.0                   # (--tighten-make=kerbfloat: read 1 m higher: kerb_air must be found)
			var kind := ""
			var by := 0.0
			if city.height(back.x, back.y) < top - 0.6 - GROUND_TOL:
				kind = "kerb_air"
				by = top - 0.6 - city.height(back.x, back.y)
			elif city.height(mid.x, mid.y) > top + GROUND_TOL:
				kind = "kerb_buried"
				by = city.height(mid.x, mid.y) - top
			if kind == "":
				continue
			var key := "%s|%s" % [kind, q["name"]]
			var seen: Array = air_at.get(key, [])
			if seen.any(func(o): return o.distance_to(mid) < JOIN):
				continue
			seen.append(mid)
			air_at[key] = seen
			_count(kind, Vector3(mid.x, top, mid.y), "%s: %s by %.2f m" % [q["name"], "the land under the pavement's back wall" if kind == "kerb_air" else "the land over its pavement", by])
		n += 1
		if n % 500 == 0:
			await get_tree().process_frame
	print("TIGHTEN kerb pieces looked at (item 80): %d" % _kerbq.size())


## One junction's corners (see _junction_counts).
func _corners_at(j: Vector2i) -> void:
	var nbs: Array = city.arms(j)
	if nbs.size() < 3:
		return
	var mid: Vector2 = city.corner_flat(j)
	var arms: Array = []                 # [angle, dir, paved, outer]
	var seen: Dictionary = {}
	for nb: Vector2i in nbs:
		if seen.has(nb):
			continue
		seen[nb] = true
		var id: int = W.edges.get(city._road_key(j, nb), -1)
		var d0: Vector2 = (city.corner_flat(nb) - mid).normalized()
		if id < 0:
			# A street of the squares: its carriageway ROAD_HALF, the block's pavement to the back line.
			arms.append([atan2(d0.y, d0.x), d0, city.ROAD_HALF, city.ROAD_HALF + city.BACK_LINE if city.street_marked(j, nb) else -1.0])
			continue
		var w: Dictionary = W.list[W.seg_way[id]]
		var look: Dictionary = W.look_of(str(w["kind"]))
		var kerb: Dictionary = look["kerb"] if look.get("kerb") is Dictionary else {}
		var paved: float = W.paved_of(w)
		var outer := paved + float(kerb.get("width", 0.3)) + float(kerb.get("pavement", 0.0)) if not kerb.is_empty() else -1.0
		arms.append([atan2(d0.y, d0.x), d0, paved, outer])
	arms.sort_custom(func(a, b): return a[0] < b[0])
	var y: float = W.pos(j).y if j.y == Ways.ROW else city.height(mid.x, mid.y)
	for i in arms.size():
		var A: Array = arms[i]
		var B: Array = arms[(i + 1) % arms.size()]
		if A[3] < 0.0 or B[3] < 0.0:
			continue                     # (an arm with no pavement has no corner to fill)
		var turn := wrapf(B[0] - A[0], 0.0, TAU)
		if turn < deg_to_rad(25.0) or turn > deg_to_rad(175.0):
			continue
		var dA: Vector2 = A[1]
		var dB: Vector2 = B[1]
		var nA := Vector2(-dA.y, dA.x)
		if nA.dot(dB) < 0.0:
			nA = -nA
		var nB := Vector2(-dB.y, dB.x)
		if nB.dot(dA) < 0.0:
			nB = -nB
		var K = Geometry2D.line_intersects_line(mid + nA * A[2], dA, mid + nB * B[2], dB)
		var Q1 = Geometry2D.line_intersects_line(mid + nA * A[2], dA, mid + nB * B[3], dB)
		var Q2 = Geometry2D.line_intersects_line(mid + nA * A[3], dA, mid + nB * B[2], dB)
		if K == null or Q1 == null or Q2 == null:
			continue
		var ea: Vector2 = Q1 - K
		var eb: Vector2 = Q2 - K
		var na := maxi(1, ceili(ea.length() / CORNER_STEP))
		var nb2 := maxi(1, ceili(eb.length() / CORNER_STEP))
		var missing := 0
		for u in na:
			for v in nb2:
				var q: Vector2 = K + ea * ((u + 0.5) / na) + eb * ((v + 0.5) / nb2)
				if not _on_walk(q, y) and not _on_pavement_ring(q) and not W.in_any_carriageway(Vector3(q.x, y, q.y)) and not _on_junction(q):
					missing += 1
		if missing * (ea.length() / na) * (eb.length() / nb2) * sin(turn) > CORNER_MIN:
			_count("corners", Vector3(K.x, y, K.y), "the corner at %s between %s and %s: %d of %d points (%.1f m2) on no pavement" % [j, _arm_name(A), _arm_name(B), missing, na * nb2, missing * (ea.length() / na) * (eb.length() / nb2) * sin(turn)])


## Is a place on a drawn junction's surface (its own ground, N6)?
func _on_junction(q: Vector2) -> bool:
	var J = W.junction_records()
	var j = J.ground_of(q)
	return j != null and J.records[j].get("drawn", false)


func _arm_name(arm: Array) -> String:
	return "the arm at %.0f degrees" % rad_to_deg(arm[0])


## Does another kerb piece's end have its face corner within 5 cm of this one's, its top within
## KERB_STEP (an L join, _kerb_counts; a step between two kerb tops is an end, not a join)?
func _meets_kerb_end(face: Dictionary, qi: int, at: Vector2, y: float, tol := KERB_STEP) -> bool:
	var key := Vector2i(floori(at.x), floori(at.y))
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for o: Array in face.get(key + Vector2i(dx, dz), []):
				if int(o[0]) != qi and (o[1] as Vector2).distance_to(at) < 0.05 and absf(float(o[2]) - y) < tol:
					return true
	return false


## Is a place on any drawn kerb or pavement piece of its square or the eight round it, near this height?
func _on_walk(q: Vector2, y: float) -> bool:
	var k := Vector2i(roundi(q.x / city.cell_size), roundi(q.y / city.cell_size))
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for r: Dictionary in _walks_of.get(k + Vector2i(dx, dz), []):
				if (r["box"] as Rect2).grow(0.01).has_point(q) and absf(float(r["y"]) - y) < SAME_HEIGHT and Geometry2D.is_point_in_polygon(q, r["poly"]):
					return true
	return false


## Is a place on the ground of a block with a pavement round it (inside the square, less the
## street), where the ground draws its pavement? A block made for a way to cross (ways_through:
## the greens) is grass, not pavement.
func _on_pavement_ring(q: Vector2) -> bool:
	var k := Vector2i(roundi(q.x / city.cell_size), roundi(q.y / city.cell_size))
	if not city.cells.has(k):
		return false
	var block: Dictionary = city.cells[k]["block"]
	if (block.get("ways_through", false) and not made.has("overlap")) or not block.get("pavement_ring", true):
		return false                     # (--tighten-make=overlap: a block a way crosses counted as ringed, so the corners the junctions pave there lie on a ring, and must be found)
	var inner: float = city.cell_size * 0.5 - city.ROAD_HALF
	return absf(q.x - k.x * city.cell_size) < inner and absf(q.y - k.y * city.cell_size) < inner


## Is a place on a way's median (within half its width of the middle line), where its own lamps stand?
func _on_median(at: Vector3) -> bool:
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for id in W.in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				var s: PackedFloat32Array = W._ready_seg(id)
				var med := float(W.list[W.seg_way[id]].get("median", 0.0))
				if med <= 0.0:
					continue
				var p := Vector2(at.x, at.z)
				if p.distance_to(Geometry2D.get_closest_point_to_segment(p, Vector2(s[0], s[1]), Vector2(s[2], s[3]))) < med * 0.5 + 0.05:
					return true
	return false


func _count(what: String, at: Vector3, said: String) -> void:
	counts[what] = int(counts[what]) + 1
	all_counted.append([what, at.x, at.z, _district(Vector2(at.x, at.z)), said])
	if (count_places[what] as Array).size() < 40:
		count_places[what].append("(%.0f, %.0f) [%s]: %s" % [at.x, at.z, _district(Vector2(at.x, at.z)), said])


static func _box_of(poly: PackedVector2Array) -> Rect2:
	var r := Rect2(poly[0], Vector2.ZERO)
	for p in poly:
		r = r.expand(p)
	return r


static func _area(poly: PackedVector2Array) -> float:
	# (from its first point: far out on the map a Vector2's products lose the area to rounding,
	# and a sliver with no area at x = -9650 came out as 1 m2)
	var s := 0.0
	for i in range(1, poly.size() - 1):
		s += (poly[i] - poly[0]).cross(poly[i + 1] - poly[0])
	return s * 0.5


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
## Whether a point lies in the 14 m square of a grid corner where a street meets (the squares' own streets
## that no way runs along: a junction's ground, where a dash of another road is cut too).
func _at_street_corner(at: Vector3) -> bool:
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			var c: Vector2i = k + Vector2i(dx, dz)
			if (city.roads.get(c, []) as Array).is_empty():
				continue
			var f: Vector2 = city.corner_flat(c)
			if absf(at.x - f.x) < city.ROAD_HALF and absf(at.z - f.y) < city.ROAD_HALF:
				# Item 708: the ground there must be within 3 m of the dash's height, as core/ways.gd's
				# in_carriageway needs (a ramp stacked over a street corner is not cut by it).
				# (--tighten-stacked: the height not asked, the old 6 m gap: "cut_stray" must come back.)
				if _stacked_fault or absf(city.height(at.x, at.z) - at.y) < 3.0:
					return true
	return false


var _stacked_fault := OS.get_cmdline_user_args().has("--tighten-stacked")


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


## Item 80: the kerb and pavement faults of the whole map, by kind, by way and by place, into
## .test/kerbs/<map>.txt (and every place, one a line, into .test/kerbs/<map>_places.tsv).
const KERB_KINDS := {
	"kerb_gap": "a kerb with a gap (a stretch's end off its junction's join: join)",
	"kerb_in_road": "a kerb that stands in a road (pavement/kerb)",
	"paving": "a pavement or road over another (paving)",
	"overlap": "a way's pavement over a block's paved ring (overlap)",
	"corners": "a corner with no pavement (corners)",
	"kerb_end": "a kerb that ends in mid-air (kerb_end)",
	"kerb_air": "a kerb not touching the ground: land under its back wall (kerb_air)",
	"kerb_buried": "a pavement under the land (kerb_buried)",
}
func _kerb_table() -> void:
	var rows: Array = []                     # [kind, x, z, district, way, said]
	for c: Array in all_counted:
		var kind: String = c[0]
		if kind == "join":
			kind = "kerb_gap"
		if not KERB_KINDS.has(kind):
			continue
		var said: String = c[4]
		rows.append([kind, c[1], c[2], c[3], said.get_slice(":", 0) if kind.begins_with("kerb_") and kind != "kerb_gap" else said.get_slice(",", 0), said])
	for pl: Dictionary in places:
		if pl["kind"] == "pavement" and pl["sub"] == "kerb":
			rows.append(["kerb_in_road", pl["at"].x, pl["at"].y, pl["district"], str(pl["way"]), "%s in %s, %d samples" % [pl["way"], pl["other"], pl["n"]]])
	var by_kind: Dictionary = {}
	var by_way: Dictionary = {}
	var by_place: Dictionary = {}
	for r: Array in rows:
		by_kind[r[0]] = int(by_kind.get(r[0], 0)) + 1
		var wk := "%s | %s" % [r[4], r[0]]
		by_way[wk] = int(by_way.get(wk, 0)) + 1
		var pk := "%s | %s" % [r[3], r[0]]
		by_place[pk] = int(by_place.get(pk, 0)) + 1
	var out: Array = ["Kerbs and pavements over the whole of %s (tools/tighten.gd, item 80)" % main.map_id, "", "By kind:"]
	var summary: Array = []
	for k: String in KERB_KINDS:
		out.append("  %5d  %s" % [int(by_kind.get(k, 0)), KERB_KINDS[k]])
		summary.append("%s %d" % [k, int(by_kind.get(k, 0))])
	out.append("  (driven, not counted: a kerb a car cannot cross, tools/kerbs.gd; a person across a side road, tools/kerb_walk.gd)")
	for title: String in ["By way (way | kind):", "By place (block or country | kind):"]:
		out.append("")
		out.append(title)
		var d: Dictionary = by_way if title.begins_with("By way") else by_place
		var ks: Array = d.keys()
		ks.sort_custom(func(a, b): return d[a] > d[b] or (d[a] == d[b] and a < b))
		for k: String in ks:
			out.append("  %5d  %s" % [d[k], k])
	out.append("")
	out.append("Every place:")
	var tsv: Array = ["kind\tx\tz\tplace\tway\twhat"]
	for r: Array in rows:
		out.append("  %s at (%.0f, %.0f) [%s]: %s" % [r[0], r[1], r[2], r[3], r[5]])
		tsv.append("%s\t%.1f\t%.1f\t%s\t%s\t%s" % [r[0], r[1], r[2], r[3], r[4], r[5]])
	var base := "res://.test/kerbs/%s" % str(main.map_id).replace(":", "_")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/kerbs"))
	for pair: Array in [[base + ".txt", out], [base + "_places.tsv", tsv]]:
		var f := FileAccess.open(pair[0], FileAccess.WRITE)
		if f != null:
			f.store_string("\n".join(pair[1]) + "\n")
			f.close()
	print("TIGHTEN kerbs by kind (item 80): %s; of the ends, %d an L with a step between the two tops, %d at a way's bare end; the table in %s.txt" % [", ".join(summary), _kerb_steps, _bare_way_ends, base])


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
	# The junction counts (item 31). lamps, things and tipped are J6's and the lamps' own, and
	# fail the run now; posts, crossings, paving and corners are what items 32 to 34 take to 0,
	# and fail it only with --tighten-junctions until then.
	var strict := OS.get_cmdline_user_args().has("--tighten-junctions")
	for c: String in counts:
		for said: String in count_places[c]:
			var line := "TIGHTEN junction %s at %s" % [c, said]
			text.append(line)
			print(line)
	print("TIGHTEN junction counts: %s (all but paving and corners fail the run; those %s)" % [JSON.stringify(counts), "too (--tighten-junctions)" if strict else "only with --tighten-junctions, until the circle is drawn"])
	print("TIGHTEN junction joins: %d arms looked at, the furthest a stretch's drawn end lies from its junction's join %.4f m (N5: 1 mm at most)" % [joins_seen, join_worst])
	# Item 33 (junctions drawn from the record) took overlap and the join to 0: they fail the run
	# now. Paving and corners came down to 1 and 4 (the circle's bends, a motorway's off slip):
	# they fail it with --tighten-junctions, as way_lamps, posts and crossings do (item 34's).
	for de: Array in deck_ends_bad:
		var line := "TIGHTEN deck_end at (%.0f, %.0f) [%s]: way %s, the land %.3f m under the deck's top (%s)" % [de[0].x, de[0].y, _district(de[0]), de[1], de[2], de[3]]
		text.append(line)
		print(line)
	print("TIGHTEN deck ends (item 28): %d looked at, %d with the land within %.2f m of the deck's top; the least clearance %.3f m" % [deck_ends_seen, deck_ends_bad.size(), DECK_CLEAR, deck_clear_least])
	var bad_j := int(counts.get("lamps", 0)) + int(counts.get("things", 0)) + int(counts.get("tipped", 0))
	bad_j += int(counts.get("overlap", 0)) + int(counts.get("join", 0))
	bad_j += deck_ends_bad.size()
	bad_j += _dash_stray
	for sa: String in _dash_stray_at.slice(0, 10):
		print("TIGHTEN cut_stray: a dash of %s cut where no road's lanes lie across it" % sa)
	# Item 708, made fault: a point 5 m over a street's corner (a ramp stacked over it) lies in no lane
	# there, so the corner must not forgive it (the map holds no such stack today). --tighten-stacked
	# restores the old gap and this must fail.
	for ck: Vector2i in city.roads:
		if not (city.roads[ck] as Array).is_empty():
			var cf: Vector2 = city.corner_flat(ck)
			var over := Vector3(cf.x, city.height(cf.x, cf.y) + 5.0, cf.y)
			if _at_street_corner(over):
				bad_j += 1
				print("TIGHTEN cut_stray: made stacked corner at (%.0f, %.0f) forgiven 5 m above its street" % [cf.x, cf.y])
			break
	print("TIGHTEN dash cuts (item 708): %d dashes left out at another road's lanes, %d of them with no lanes across them; %d line points drawn intact" % [_dash_cuts, _dash_stray, line_points])
	# Item 34 (paint and slots) took way_lamps, posts and crossings to 0, with its own four: they
	# fail the run now. Paving and corners (the circle) still only with --tighten-junctions.
	for c: String in ["way_lamps", "posts", "crossings", "paint", "waiting", "slot_lamps", "kept_out"]:
		bad_j += int(counts.get(c, 0))
	if strict:
		bad_j += int(counts.get("paving", 0)) + int(counts.get("corners", 0))
		for c: String in ["kerb_end", "kerb_air", "kerb_buried"]:     # (item 80's: with --tighten-junctions, as paving and corners)
			bad_j += int(counts.get(c, 0))
	_kerb_table()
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
		if what == "lamps":
			n = int(counts.get("lamps", 0)) + int(counts.get("things", 0))
		if what == "lampway" and not made.has("lamps"):
			var stood := int(counts.get("lamps", 0)) + int(counts.get("things", 0))
			print("TIGHTEN made lampway: %s (%d of the block's lamps and things in the made avenue's lanes; J6 keeps them out)" % ["kept out" if stood == 0 else "NOT KEPT OUT", stood])
			if stood > 0:
				missed += 1
			continue
		if what == "bare":
			n = int(counts.get("corners", 0))
		if what == "kerbend" or what == "kerbstop":   # (item 80: every tenth kerb piece left out, or the corners' kerbs not brought down to a bare street (core/ways.gd drop_bare_ends): the ends must be found)
			n = int(counts.get("kerb_end", 0))
		if what == "wayend":   # (item 80, second pass: a stretch's kerb not brought down where nothing kerbed carries it on)
			n = _bare_way_ends
		if what == "undressed":   # (item 80, second pass: junction arms in the kind's look, not the district's: the corners' kerbs meet the ways' in an L with a step, which must be found)
			n = _kerb_steps
		if what == "kerbsink":
			n = int(counts.get("kerb_buried", 0))
		if what == "kerbfloat":
			n = int(counts.get("kerb_air", 0))
		if what == "tipped":
			n = int(counts.get("tipped", 0))
		if what == "nocorners":          # (item 33: the junctions' corner pieces left out)
			n = int(counts.get("corners", 0))
		if what == "short":              # (item 33: every stretch drawn 0.1 m short of its join)
			n = int(counts.get("join", 0))
		if what == "nopaint":            # (item 34: the junctions' paint left out: the ground's crossings come back under the ways' paving, and the paint is missed)
			n = mini(int(counts.get("crossings", 0)), int(counts.get("paint", 0)))
		if what == "noslots":            # (item 34: no lamp in the corner slots)
			n = int(counts.get("slot_lamps", 0))
		if what == "nokeepout":          # (item 34: the keep-out off)
			n = int(counts.get("kept_out", 0))
		if what == "waitmouth":            # (item 34: ambient.gd's line at a drawn junction's mouth; run with --wait-at-mouth as well)
			n = int(counts.get("waiting", 0))
		if what == "decklow" or what == "deckland":   # (item 28: the deck drawn at its road's height, level with the land held there; or the land not held under a deck)
			n = deck_ends_bad.size()
		if what == "overlap":            # (item 33: the junctions pave street corners a block's ring paves already)
			n = int(counts.get("overlap", 0))
		if what == "lampway" and made.has("lamps"):
			continue
		if what == "pavement":
			# The made X's crossing: its paving drawn over each other (on a map with no other
			# ways, city.json, this can only be the X's).
			for c: String in ["paving"]:
				print("TIGHTEN made pavement, %s: %s (%d places)" % [c, "found" if int(counts.get(c, 0)) > 0 else "MISSED", int(counts.get(c, 0))])
				if int(counts.get(c, 0)) == 0:
					missed += 1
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
		print("TIGHTEN: FAIL (%d made faults missed; %d places)" % [missed, bad + bad_j])
	elif bad + bad_j == 0:
		print("TIGHTEN: PASS")
	else:
		print("TIGHTEN: FAIL (%d) pavement %d, water %d, rail %d, junction counts %d" % [bad + bad_j, by_kind.get("pavement", 0), by_kind.get("water", 0), by_kind.get("rail", 0), bad_j])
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
	# A town square (a block with a pavement and lamps round it): the first the grid lists of
	# the kinds below, for the faults that need one.
	var town := [x, z]
	if grid is Dictionary:
		var o: Array = grid.get("origin", [0, 0])
		var rows: Array = grid.get("rows", [])
		var legend: Dictionary = map.get("legend", {})
		var found := false
		for j in rows.size():
			for i in str(rows[j]).length():
				if str(legend.get(str(rows[j])[i], "")) in ["base:shops", "base:houses", "base:terrace", "base:block_one", "base:offices"]:
					town = [(int(o[0]) + i) * cs, (int(o[1]) + j) * cs]
					found = true
					break
			if found:
				break
	var tx: float = town[0]
	var tz: float = town[1]
	if what.has("lampway"):
		# An avenue along the block's north pavement, over its ring of lamps: J6 keeps them out
		# (none must be found); with J6 off as well ("lamps") they stand in its lanes.
		ways.append({"name": "made_lamp_way", "kind": "avenue", "run": [[tx - 45.0, tz - cs * 0.5 + 7.4], [tx + 45.0, tz - cs * 0.5 + 7.4]], "lanes": 2})
	if what.has("rail"):
		# A deck of a kind no look lists: nothing gives it a rail.
		ways.append({"name": "made_bare_deck", "kind": "made_bare", "run": [[x - 30.0, z - 25.0, 30.0], [x + 30.0, z - 25.0, 30.0]], "lanes": 2})
	return map
