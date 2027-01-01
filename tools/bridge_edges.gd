extends Node
## Check: what lies and stands along the edges of every road bridge of region.json (walaby, 2027-01-01: "no bridges
## should have grass on em"; the lamps at the bridge's side, a barrier, and the whole kerb a sidewalk).
##     -- --host --bridgeedges --map=base:region      (no window; quits)
##     ... --bridgeedges-break=grass                   a look's verge lies on its decks again: must FAIL
##     ... --bridgeedges-break=lamps                   the decks' lamps stand on the sidewalk again: must FAIL
##     ... --bridgeedges-break=barrier                 the barriers on the decks' kerbs left out: must FAIL
## Each square with a deck in it has its ways built as the game builds them (core/ways.gd build_begin, build_more) and
## what came out is looked at, over each deck stretch:
##   grass     no triangle drawn on the deck is green;
##   lamps     on a deck with a sidewalk, no lamp stands between the kerb and the parapet;
##   barrier   on a deck whose look has a sidewalk and rails of its own, solid pieces of a barrier stand on the kerb
##             all along both sides, no gap over GAP_MOST (a bridge railed by a model, "deck_rail": false, is its model's:
##             Oxgate's at Main Street);
##   looks     every look with a sidewalk, laid in turn on one bridge, has no grass there either: a bridge yet to come.
## Ends BRIDGEEDGES: PASS or FAIL.

const PARAPET := 0.6             # the parapet's inner face lies at most this far in from the deck's edge
const GAP_MOST := 4.5            # pieces are 4 m long
const ON_DECK := 0.6             # a triangle this near the deck's top is on it (not the river bank under it)

var main: Node
var city: Node
var ways: RefCounted
var fault := ""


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
	var seen := {}               # a way's name -> {look, metres, green, lamps, bare}
	var suburb := Vector2i.ZERO  # a square with a deck of the grassy look, for the last part
	var suburb_at := ""
	for k: Vector2i in ways.in_cell:
		var decks: Array = ways.strips(k).filter(func(p: Dictionary) -> bool: return p["deck"])
		if decks.is_empty():
			continue
		var job := _built(k)
		for p: Dictionary in decks:
			var look_name: String = city.districts.look_name(p) if city.districts != null else str(p["kind"])
			var one := _look_at(job, p, ways.look_of(look_name))
			var key := "%s (%s)" % [p["name"], look_name]
			var sum: Dictionary = seen.get_or_add(key, {"metres": 0.0, "drawn": 0, "green": 0, "lamps": 0, "on_walk": 0, "walk": false, "asked": false, "bare": []})
			for what in ["metres", "drawn", "green", "lamps", "on_walk"]:
				sum[what] += one[what]
			sum["walk"] = one["walk"]
			sum["asked"] = one["asked"]
			(sum["bare"] as Array).append_array(one["bare"])
			if look_name == "avenue_suburb" and one["metres"] > 30.0:
				suburb = k
				suburb_at = look_name
		_drop(job)
		await get_tree().process_frame
	var fails := 0
	for key: String in seen:
		var s: Dictionary = seen[key]
		var ok: bool = s["drawn"] > 0 and s["green"] == 0 and s["on_walk"] == 0 and (s["bare"] as Array).is_empty()
		if not ok:
			fails += 1
		print("BRIDGEEDGES %s: %s: %.0f m of deck, %s, %d triangles of grass on it; %s%s" % [key, "ok" if ok else "FAIL", s["metres"], "drawn" if s["drawn"] > 0 else "NOT DRAWN", s["green"],
			"a sidewalk, %d lamps, %d of them standing on it" % [s["lamps"], s["on_walk"]] if s["walk"] else "no sidewalk",
			("; the barrier on its kerb: %s" % ("whole" if (s["bare"] as Array).is_empty() else "MISSING at %s" % [(s["bare"] as Array).slice(0, 3)])) if s["asked"] else ""])
	var laid := 0
	var grassy: Array = []
	if suburb_at != "":
		var own: Dictionary = table[suburb_at]
		for name: String in table.keys():
			if not (table[name] as Dictionary).get("kerb") is Dictionary:
				continue
			var look: Dictionary = table[name]
			table[suburb_at] = look
			var job := _built(suburb)
			for p: Dictionary in ways.strips(suburb):
				if p["deck"] and city.districts.look_name(p) == suburb_at and _look_at(job, p, look)["green"] > 0 and not grassy.has(name):
					grassy.append(name)
			table[suburb_at] = own
			_drop(job)
			laid += 1
	var looks_ok := laid > 0 and grassy.is_empty()
	print("BRIDGEEDGES looks: %s: %d looks with a sidewalk laid on a bridge, grass on %s" % ["ok" if looks_ok else "FAIL", laid, grassy])
	var good := fails == 0 and looks_ok and not seen.is_empty()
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
	var out := {"metres": long, "drawn": 0, "green": 0, "lamps": 0, "on_walk": 0, "walk": kerb is Dictionary, "asked": false, "bare": []}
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
			if not green and out["drawn"] > 0:
				continue                 # (one triangle of the deck's own is enough to know it was drawn)
			var at: Vector3 = place.call((vs[i] + vs[i + 1] + vs[i + 2]) / 3.0)
			if at.x < 0.0 or at.x > long or absf(at.z) > outer or absf(at.y) > ON_DECK:
				continue
			out["drawn"] += 1
			if green:
				out["green"] += 1
	if not kerb is Dictionary:
		return out
	var land_ends := [false, false]      # where this part ends at its stretch's end, and no deck of its own way goes on
	var own: int = ways.edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	for e in 2:
		if absf(float(p["t"][e]) - e) < 0.0001:
			var other: int = ways._next_of_way(own, e)
			land_ends[e] = other < 0 or ways.seg[other][7] < 0.5
	for key: String in job["lamps"]:
		for xf: Transform3D in job["lamps"][key][2]:
			var at: Vector3 = place.call(xf.origin)
			if at.x < -0.05 or at.x > long + 0.05 or absf(at.z) > outer + 1.0 or absf(at.y) > 1.0:
				continue
			if at.x < 0.05 and land_ends[0] or at.x > long - 0.05 and land_ends[1]:
				continue                 # (the land's last lamp stands right at a deck's end, on the land's pavement: the walkers' line keeps off it)
			out["lamps"] += 1
			if absf(at.z) > paved and absf(at.z) < outer - PARAPET:
				out["on_walk"] += 1
	out["asked"] = not (look.get("deck_rail", true) is bool and not look.get("deck_rail", true))
	if out["asked"]:
		for s: float in [-1.0, 1.0]:
			var stands: Array = [-0.5, long + 0.5]      # (pieces stand every 4 m of the stretch, so the first is at most 4 m in from this part's end)
			for r: Array in job["rail_solids"]:
				var at: Vector3 = place.call(r[1].origin)
				if at.x >= 0.0 and at.x <= long and absf(at.y) < 1.0 and at.z * s > paved - 0.3 and at.z * s < paved + 0.6:
					stands.append(at.x)
			stands.sort()
			for i in range(1, stands.size()):
				if stands[i] - stands[i - 1] > GAP_MOST:
					(out["bare"] as Array).append("%s, %.1f m" % [(Vector3(a.x, a.y, a.z) + off + Vector3(d.x, 0, d.y) * clampf(stands[i - 1], 0.0, long)).round(), stands[i] - stands[i - 1]])
	return out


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
