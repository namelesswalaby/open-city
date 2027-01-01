extends Node
## Development tool: open country's land by rule, the game's reader (core/land.gd and the
## land functions of core/city.gd) against the design (DEVLOG.md, "Windows 28", part 3:
## the numbers to check a copy against) and against tools/check_scatter.py, the kept Python
## copy of the same arithmetic.
##     -- --host --map=base:region --land         (no window; about half a minute)
## Until region.json's "country" holds the rules (the PC's step 3), the tool lends it the
## list kept under "region_rules"."scatter" (made_map), so it reads exactly what will stand
## there. It prints part 3's numbers as the game works them out and checks them:
##   hash:    h32 and unit of five triples;
##   band:    seven bands;
##   floor:   floor(i / n) on negative squares (GDScript's int / rounds towards zero);
##   patch:   the wood patch at four places, to 6 places;
##   squares: land_at on part 3's eleven squares, names, plots and colours;
##   hedge:   the hedge entry's channel and its two lines at square (-30, 5);
##   table:   every open square's land, against part 4's table (and check_scatter.py's), and
##            the hedged lines between them; at least 90 in 100 of the map open, and no open square
##            lost without an approved change (tools/built_squares.py; --land-break=lots must FAIL);
##   planted: a wood's trees stand in wood and not in a field, none nearer a way's edge than
##            its "ways" band lets, rocks only on the moor, hedges on the squares' lines and
##            clear of the ways;
##   colour:  a square's ground takes its land's colour, and so do the far sheet and the map;
##   within:  (item 348) with the map's "lands_within", open squares in its sections have their land
##            and trees by rule, and open squares outside them are rough and bare.
## Ends LAND: PASS or LAND: FAIL.

static var WITHIN: Dictionary = {}     # the map's own "lands_within", taken off by made_map (item 348)
var main: Node
var city: Node
var failed: Array = []
var said := 0


## The map this tool runs on: region.json, with the rules moved into "country" if they are not there yet.
static func made_map(base: Dictionary) -> Dictionary:
	var country = base.get("country", {})
	if country is Dictionary and country.has("patches"):
		if not country.has("lands_within"):
			return base
		# Item 348: the map lays its land by rule one section at a time ("lands_within"); this tool checks
		# the rules' arithmetic over every open square, as Ada's table and check_scatter.py count them, so it
		# runs on a copy with the whole country laid, and checks lands_within itself in the verdict "within".
		var whole: Dictionary = base.duplicate(true)
		WITHIN = (whole["country"] as Dictionary)["lands_within"]
		(whole["country"] as Dictionary).erase("lands_within")
		print("LAND: the map's land by rule is laid in %s only; checked over the whole country, and the sections apart" % str(WITHIN.get("sections", [])))
		return whole
	var rules = (base.get("region_rules", {}) as Dictionary).get("scatter")
	if not rules is Dictionary or not country is Dictionary:
		return base
	var m: Dictionary = base.duplicate(true)
	(m["country"] as Dictionary).merge((rules as Dictionary).duplicate(true), true)
	print("LAND: the map's \"country\" has no rules yet: lent region_rules.scatter (%d entries)" % (rules.get("scatter", []) as Array).size())
	return m


func _verdict(what: String, ok: bool, detail: String) -> void:
	said += 1
	print("LAND %s %s: %s" % ["ok  " if ok else "FAIL", what, detail])
	if not ok:
		failed.append(what)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	if not city.has_lands():
		_verdict("rules", false, "the map's open country has no land by rule (run it with --map=base:region)")
		_end()
		return
	var Land = city.Land
	var near := func(a: float, b: float, tol: float) -> bool: return absf(a - b) <= tol

	# hash
	var want_h := [[0, 0, 0, 0, 0.0], [1, 2, 3, 2699582742, 0.628545587], [-1, -1, 5, 904086015, 0.210498929],
		[-100, 103, 80016, 3550121010, 0.826576960], [12345, -6789, 7, 2967130361, 0.690838872]]
	var bad: Array = []
	var shown: Array = []
	for w in want_h:
		var h: int = Land.h32(w[0], w[1], w[2])
		var u: float = Land.unit(w[0], w[1], w[2])
		shown.append("(%d, %d, %d) %d %.9f" % [w[0], w[1], w[2], h, u])
		if h != w[3] or not near.call(u, w[4], 5e-10):
			bad.append(shown[-1])
	_verdict("hash", bad.is_empty(), "; ".join(shown) + ((" WRONG: " + "; ".join(bad)) if not bad.is_empty() else ""))

	# band
	var want_b := [[4.0, [3, 5], 0.5], [6.0, [0.3, 0.3, 5, 7], 0.5], [0.3, [0.3, 0.3, 5, 7], 1.0], [50.0, [5, 7, 40, 45], 0.0],
		[5.0, [5, 5], 1.0], [7.5, [0.3, 0.3, 5, 7], 0.0], [2.0, [3, 5], 0.0]]
	bad = []
	shown = []
	for w in want_b:
		var got: float = Land.band(w[0], w[1])
		shown.append("band(%s, %s) %s" % [w[0], w[1], got])
		if not near.call(got, w[2], 1e-12):
			bad.append(shown[-1])
	_verdict("band", bad.is_empty(), "; ".join(shown) + ((" WRONG: " + "; ".join(bad)) if not bad.is_empty() else ""))

	# floor
	var downs := [Land.down(-1, 2), Land.down(-3, 2), Land.down(-4, 4), Land.down(3, 2), Land.down(-30, 4)]
	@warning_ignore("integer_division")
	var truncated := -1 / 2
	_verdict("floor", downs == [-1, -2, -1, 1, -8], "down(-1, 2) %d, down(-3, 2) %d, down(-4, 4) %d, down(3, 2) %d, down(-30, 4) %d (want -1 -2 -1 1 -8; int / gives -1 / 2 = %d)" % (downs + [truncated]))

	# patch
	var wood: Dictionary = city.country["patches"].get("wood", {})
	var s_wood := int(city.country.get("seed", 0)) * 1000 + int(wood.get("seed", 0))
	var want_p := [[-8334.0, -4044.0, 0.520493], [-7964.0, -3859.0, 0.196624], [-6891.0, -3322.5, 1.0], [0.0, 0.0, 0.0]]
	bad = []
	shown = []
	for w in want_p:
		var got: float = city.patch_at("wood", w[0], w[1])
		shown.append("(%s, %s) %.6f" % [w[0], w[1], got])
		if not near.call(got, w[2], 5e-7):
			bad.append(shown[-1])
	_verdict("patch", s_wood == 5001 and bad.is_empty(), "wood, S = %d: " % s_wood + "; ".join(shown) + ((" WRONG: " + "; ".join(bad)) if not bad.is_empty() else ""))

	# squares
	var fc: Array = []
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) == "land" and str(e.get("name", "")) == "field":
			fc = e.get("colors", [])
	if fc.size() < 4:
		fc = ["?", "?", "?", "?"]
	var want_l := [[Vector2i(0, 20), "meadow"], [Vector2i(-30, 5), "field", ["plot", -15, 2], fc[2]], [Vector2i(-29, 5), "field", ["plot", -15, 2], fc[2]],
		[Vector2i(20, -13), "field", ["plot", 10, -7], fc[2]], [Vector2i(-66, 12), "field", ["plot", -33, 6], fc[0]],
		[Vector2i(-64, 11), "field", ["plot", -32, 5], fc[3]], [Vector2i(-60, -60), "rough"], [Vector2i(-57, 14), "rough"], [Vector2i(90, 40), "rough"],
		[Vector2i(47, -90), "moor"], [Vector2i(70, -85), "moor"]]
	bad = []
	shown = []
	for w in want_l:
		var l: Dictionary = city.land_at(w[0])
		shown.append("%s %s %s %s" % [w[0], l["name"], l["plot"], l["color"]])
		if l["name"] != w[1] or (w.size() > 2 and (l["plot"] != w[2] or l["color"] != w[3])):
			bad.append(shown[-1])
	_verdict("squares", bad.is_empty(), "; ".join(shown) + ((" WRONG: " + "; ".join(bad)) if not bad.is_empty() else ""))

	# hedge
	var hedge: Dictionary = {}
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) == "hedge" and hedge.is_empty():
			hedge = e                            # the first (item 348 put the dry walls after it; check_scatter.py takes the first too)
	var hc := (int(city.country.get("seed", 0)) * 1000 + int(hedge.get("seed", -1))) * 16
	var west: float = Land.unit(-30, 5, hc)
	var north: float = Land.unit(-30, 5, hc + 1)
	_verdict("hedge", hc == 80064 and near.call(west, 0.976515, 5e-7) and near.call(north, 0.116613, 5e-7),
		"channel base %d, square (-30, 5): west %.6f, north %.6f (want 80064, 0.976515, 0.116613)" % [hc, west, north])

	# table
	var map_path := ProjectSettings.globalize_path("res://mods/base/maps/region.json")
	var lots: Array = []                          # --land-break=lots: 150 wood squares built on, for the game and the Python copy alike
	if "--land-break=lots" in OS.get_cmdline_user_args():
		for j in range(city._ext_lo.y, city._ext_hi.y + 1):
			for i in range(city._ext_lo.x, city._ext_hi.x + 1):
				if lots.size() < 150 and city.is_open_country(Vector2i(i, j)) and city.land_at(Vector2i(i, j))["name"] == "wood":
					lots.append(Vector2i(i, j))
		var more := ""
		for k: Vector2i in lots:
			city.cells[k] = {}
			more += '{"at":[%d,%d],"block":"base:houses"},' % [k.x, k.y]
		# (put into the file's own text: read and written again by Godot its whole numbers would be 1.0, not 1)
		var built_on := FileAccess.get_file_as_string(map_path)
		built_on = built_on.insert(built_on.find('"cells":[{"at"') + 9, more)
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/land"))
		map_path = ProjectSettings.globalize_path("res://.test/land/lots.json")
		var lots_file := FileAccess.open(map_path, FileAccess.WRITE)
		lots_file.store_string(built_on)
		lots_file.close()
	city._lands.clear()                           # (the far sheet filled it at setup: time it from cold)
	var began := Time.get_ticks_msec()
	var count: Dictionary = {}
	var big := 0
	var total := 0
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k):
				continue
			var l: Dictionary = city.land_at(k)
			count[l["name"]] = int(count.get(l["name"], 0)) + 1
			if l["name"] == "field" and l["plot"][0] == "joined":
				big += 1
			total += 1
	var land_ms := Time.get_ticks_msec() - began
	var hedged := 0
	var between := 0
	var lands: Array = hedge.get("lands", [])
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k):
				continue
			var a: Dictionary = city.land_at(k)
			for side in 2:
				var nb := k + (Vector2i(-1, 0) if side == 0 else Vector2i(0, -1))
				if not city.is_open_country(nb):
					continue
				between += 1
				var b: Dictionary = city.land_at(nb)
				if a["name"] == b["name"] and not (a["plot"] as Array).is_empty() and a["plot"] == b["plot"]:
					continue
				if a["name"] == "water" or b["name"] == "water" or not (lands.has(a["name"]) or lands.has(b["name"])):
					continue
				if Land.unit(i, j, hc + side) < float(hedge.get("share", 1.0)):
					hedged += 1
	# Ada's table (Windows 28, part 4) is for the map as it was then, 41,183 open squares; the
	# map has changed since (Windows 32 built 109 of them), so the table is compared square for
	# square with the Python copy run on the map as it is now (tools/land_compare.py).
	var table: Array = []
	for name in ["field", "rough", "wood", "meadow", "moor", "forest", "water"]:
		table.append("%s %d" % [name, int(count.get(name, 0))])
	var listing := PackedStringArray()
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k):
				continue
			var l: Dictionary = city.land_at(k)
			var plot: Array = l["plot"]
			listing.append("%d %d %s %s %s %s %s" % [i, j, l["name"], plot[0] if plot.size() == 3 else "-", plot[1] if plot.size() == 3 else "-",
				plot[2] if plot.size() == 3 else "-", l["color"] if l["color"] != "" else "-"])
	var dir := ProjectSettings.globalize_path("res://.test/land")
	DirAccess.make_dir_recursive_absolute(dir)
	var path := dir.path_join("game_lands.txt" if lots.is_empty() else "game_lands_lots.txt")
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string("\n".join(listing) + "\n")
	f.close()
	var said_back: Array = []
	var code := -1
	for python in ["python3", "python"]:
		said_back = []
		code = OS.execute(python, [ProjectSettings.globalize_path("res://tools/land_compare.py"), path, str(hedged), map_path], said_back, true)
		if code != -1 and code != 127 and not "\n".join(said_back).contains("not found"):
			break
	var answer := "\n".join(said_back).strip_edges()
	for line in answer.split("\n"):
		print("  " + line)
	for k: Vector2i in lots:
		city.cells.erase(k)
	if not lots.is_empty():
		city._lands.clear()
	# At least 90 in 100 of the map is open, as tools/check_scatter.py asks; and no open square is lost unless
	# tools/built_squares.json has it approved (tools/land_compare.py). (NAM-90: it was a flat 40,000.)
	var whole: int = (city._ext_hi.x - city._ext_lo.x + 1) * (city._ext_hi.y - city._ext_lo.y + 1)
	_verdict("table", code == 0 and answer.ends_with("LANDCOMPARE: PASS") and total * 10 >= whole * 9,
		"%d open squares: %s; 400 m fields %d; %d of %d lines hedged; every square's land in %d ms from cold (the far sheet took %d ms in all); the same as tools/check_scatter.py square for square, and none lost unapproved: %s" % [
		total, ", ".join(table), big, hedged, between, land_ms, int(city.stats.get("far_country_ms", -1)), "yes" if code == 0 else "NO (exit %d)" % code])

	# planted
	_planted(hedge)

	# colour
	_colours(fc)

	# within
	_crops()
	_fields()
	_fencerows()
	_within()
	_end()


## The trees, rocks and hedges the rules plant, by the city's own scatter_spots and street things.
func _planted(hedge: Dictionary) -> void:
	var entries: Array = city.country.get("scatter", [])
	var wood_tree: Dictionary = {}
	for e in entries:
		if str(e.get("kind", "")) == "tree" and str((e.get("where", {}) as Dictionary).get("patch", "")) == "wood":
			wood_tree = e
	var deep := Vector2i(1 << 20, 0)              # a wood square deep inside its patch, no way near
	var field := Vector2i(1 << 20, 0)
	var by_ways: Array = []                       # wood and forest squares with a way in or beside them
	var farmland: Array = []
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k):
				continue
			var name: String = city.land_at(k)["name"]
			var ways_near: bool = not city.ways.strips(k).is_empty() if city.ways != null else false
			if name == "wood" and deep.x == 1 << 20 and city.patch_at("wood", i * city.cell_size, j * city.cell_size) >= 1.0 and not ways_near:
				deep = k
			if name == "field" and field.x == 1 << 20 and not ways_near and _no_wood(k):
				field = k
			if (name == "wood" or name == "forest") and ways_near and by_ways.size() < 200:
				by_ways.append(k)
			if (name == "field" or name == "meadow") and ways_near and farmland.size() < 300:
				farmland.append(k)
	var in_wood: int = city.scatter_spots(deep, wood_tree).size() if deep.x != 1 << 20 else 0
	var in_field: int = city.scatter_spots(field, wood_tree).size() if field.x != 1 << 20 else -1
	var too_near := 0
	var near_trees := 0
	var worst := ""
	for k: Vector2i in by_ways:
		for e in entries:
			if str(e.get("kind", "")) != "tree" or not (e.get("where", {}) as Dictionary).has("ways"):
				continue
			var lowest := float(e["where"]["ways"][0])
			for spot in city.scatter_spots(k, e):
				near_trees += 1
				var d: float = city.way_edge_distance(k, spot[0].x, spot[0].z)
				if d < lowest:
					too_near += 1
					worst = "%s at (%.1f, %.1f): %.2f m from a way's edge, its band starts at %s" % [k, spot[0].x, spot[0].z, d, lowest]
	var rocks_off_moor := 0
	var rocks := 0
	var pieces := 0
	var off_line := 0
	var hedge_near_way := 0
	var gates := 0
	var hedge_squares := 0
	var half: float = city.cell_size * 0.5
	var hedge_room := float((hedge.get("where", {}) as Dictionary).get("ways", [2, 2])[0])
	var squares: Array = farmland.duplicate()
	for j in range(0, 10):                        # Ada's piece of farmland (Windows 28, part 4), no way in it
		for i in range(-70, -30):
			squares.append(Vector2i(i, j))
	for k: Vector2i in squares:
		if not city.is_open_country(k):
			continue
		var any := false
		for t: Dictionary in city.street_things(k):
			if t.get("placed", "") == "hedge":
				pieces += 1
				any = true
				var p: Vector3 = t["xform"].origin
				if absf(p.x + half) > 0.01 and absf(p.z + half) > 0.01:
					off_line += 1
				if city.way_edge_distance(k, p.x, p.z) < hedge_room:
					hedge_near_way += 1
				if t["id"] != str(hedge.get("thing", "")):
					gates += 1
			elif t.get("placed", "") == "scatter" and str(t["id"]).begins_with("base:rock"):
				rocks += 1
				if city.land_at(k)["name"] != "moor":
					rocks_off_moor += 1
		if any:
			hedge_squares += 1
	for k in [Vector2i(47, -90), Vector2i(70, -85)]:  # two moor squares: the rocks are allowed there
		for t: Dictionary in city.street_things(k):
			if t.get("placed", "") == "scatter" and str(t["id"]).begins_with("base:rock"):
				rocks += 1
	var count_cap := int(wood_tree.get("count", 0))
	_verdict("planted", in_wood * 3 > count_cap and in_wood <= count_cap and in_field == 0 and near_trees > 0 and too_near == 0
		and rocks_off_moor == 0 and pieces > 0 and off_line == 0 and hedge_near_way == 0,
		"a wood square deep in its patch %s: %d of %d tries stand; a field square the wood patch never reaches %s: %d wood trees; %d trees by rule in %d wooded squares by a way, %d nearer its edge than their band lets%s; %d rocks, %d off the moor; %d hedge pieces (%d gates) in %d of %d farm squares, %d off the squares' lines, %d within %s m of a way's edge" % [
			deep, in_wood, count_cap, field, in_field, near_trees, by_ways.size(), too_near, (" (" + worst + ")") if worst != "" else "",
			rocks, rocks_off_moor, pieces, gates, hedge_squares, squares.size(), off_line, hedge_near_way, hedge_room])


## Does the wood patch stay out of square k everywhere (5 by 5 places over it)? A wood's trees
## follow its patch's round edge, so a field beside a wood may hold some of them, by design.
func _no_wood(k: Vector2i) -> bool:
	for u in 5:
		for v in 5:
			if city.patch_at("wood", (k.x - 0.5 + u * 0.25) * city.cell_size, (k.y - 0.5 + v * 0.25) * city.cell_size) > 0.0:
				return false
	return true


## A square's ground, the far sheet and the map take the land's colour.
func _colours(fc: Array) -> void:
	var field := Vector2i(1 << 20, 0)
	var rough := Vector2i(1 << 20, 0)
	var expected_far := 0
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k):
				continue
			var l: Dictionary = city.land_at(k)
			if l["color"] != "" and city._rgb(l["color"]) != city._rgb(city.country.get("ground_color", "#77736b")):
				var top := maxf(maxf(city.corner_height(k), city.corner_height(k + Vector2i(1, 0))), maxf(city.corner_height(k + Vector2i(0, 1)), city.corner_height(k + Vector2i(1, 1))))
				if top > city.seabed + 0.01:
					expected_far += 1
			var clear: bool = city._way_bands(k).is_empty()
			if l["name"] == "field" and field.x == 1 << 20 and clear and city.land_height(k) > city.water_of(k) + 3.0:
				field = k
			if l["name"] == "rough" and rough.x == 1 << 20 and clear:
				rough = k
	var want: Color = city._rgb(city.land_at(field)["color"])
	var got: Color = city._ground_material(field, city.cell_at(field)["block"]).get_shader_parameter("lot")
	var plain: Color = city._ground_material(rough, city.cell_at(rough)["block"]).get_shader_parameter("lot")
	var plain_want: Color = city._rgb(city.country.get("ground_color", "#77736b"))
	var far_lands := int(city.stats.get("far_country_lands", -1))
	var mv: Node = main.map_view
	var paper := Color(str(mv.style["paper"]))
	var soften := clampf(float(mv.style["soften"]), 0.0, 1.0)
	var px := Vector2i(((Vector2(field) * city.cell_size - mv.from) * mv.per_metre).floor())
	var on_map: Color = mv.image.get_pixelv(px) if Rect2i(Vector2i.ZERO, mv.image.get_size()).has_point(px) else Color.BLACK
	var map_want: Color = want.lerp(paper, soften)
	var map_ok := absf(on_map.r - map_want.r) < 0.02 and absf(on_map.g - map_want.g) < 0.02 and absf(on_map.b - map_want.b) < 0.02
	_verdict("colour", got.is_equal_approx(want) and plain.is_equal_approx(plain_want) and fc.has(city.land_at(field)["color"])
		and far_lands == expected_far and far_lands > 0 and map_ok,
		"field square %s: ground %s (its land %s); rough square %s: ground %s (the block's %s); far sheet: %d squares in their land's colour (want %d); map at %s: %s (want %s)" % [
			field, got.to_html(false), want.to_html(false), rough, plain.to_html(false), plain_want.to_html(false), far_lands, expected_far, px, on_map.to_html(false), map_want.to_html(false)])


## Windows 384: a land entry's "colors_within" gives the fields inside its boxes of squares other colours (the crops
## of the country round Oxgate), and changes nothing else: every field inside takes one of them, every field outside one
## of the entry's own. --land-break=crops takes the key off first, so the fields inside keep the old colours.
func _crops() -> void:
	var entry: Dictionary = {}
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) == "land" and not (e.get("colors_within", []) as Array).is_empty():
			entry = e
	if entry.is_empty():
		_verdict("crops", false, "no land entry has \"colors_within\"")
		return
	var kept: Array = entry["colors_within"]
	if "--land-break=crops" in OS.get_cmdline_user_args():
		entry.erase("colors_within")
	city._lands.clear()
	var inside := 0
	var outside := 0
	var wrong: Array = []
	var seen: Dictionary = {}
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			var l: Dictionary = city.land_at(k)
			if l["name"] != str(entry.get("name", "")):
				continue
			var want: Array = entry.get("colors", [])
			var within := false
			for w in kept:
				if city._in_boxes(w.get("squares", []), k):
					want = w.get("colors", [])
					within = true
			if within:
				inside += 1
				seen[l["color"]] = int(seen.get(l["color"], 0)) + 1
			else:
				outside += 1
			if not want.has(l["color"]) and wrong.size() < 4:
				wrong.append("%s %s" % [k, l["color"]])
	entry["colors_within"] = kept      # (the squares' lands are left worked out: _within, next, reads their names)
	_verdict("crops", wrong.is_empty() and inside > 100 and outside > 1000,
		"%d field squares inside the boxes, by colour %s; %d outside in the entry's own%s" % [inside, seen, outside, (" WRONG: " + "; ".join(wrong)) if not wrong.is_empty() else ""])


## Item 556: inside a land entry's "fields_within" box the fields are long rectangles (staging/gemini_desktop/reply_3.md,
## Job 2): every field is one of the listed sizes (cut only by a square that is not open country or another land took),
## none is one square, by area 45 / 35 / 20 in 100 large / 4 by 4 and 2 by 4 / rough, each within 8 points, and in each
## 8 by 8 quarter from the box's corner the 2 by 4 fields lie the same way. The same verdict as tools/check_scatter.py's.
## --land-break=fields takes the key off first, so the fields inside are the old squares again.
const FIELD_SIZES := [Vector2i(2, 4), Vector2i(4, 2), Vector2i(4, 4), Vector2i(4, 8), Vector2i(8, 4), Vector2i(8, 8), Vector2i(4, 12), Vector2i(12, 4)]
func _fields() -> void:
	var entry: Dictionary = {}
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) == "land" and not (e.get("fields_within", []) as Array).is_empty():
			entry = e
	if entry.is_empty():
		_verdict("fields", false, "no land entry has \"fields_within\"")
		return
	var kept: Array = entry["fields_within"]
	if "--land-break=fields" in OS.get_cmdline_user_args():
		entry.erase("fields_within")
	city._lands.clear()
	var cut := func(k: Vector2i) -> bool:
		return not city.is_open_country(k) or not ["field", "rough"].has(city.land_at(k)["name"])
	var fields: Dictionary = {}      # its plot -> its squares
	var inside := 0
	var bad: Array = []
	var boxes: Array = []
	for w in kept:
		boxes.append_array(w.get("squares", []))
	for b in boxes:
		for j in range(int(b[1]), int(b[3]) + 1):
			for i in range(int(b[0]), int(b[2]) + 1):
				var k := Vector2i(i, j)
				if cut.call(k):
					continue
				inside += 1
				var l: Dictionary = city.land_at(k)
				var plot: Array = l["plot"]
				if plot.size() == 3 and plot[0] == "field":
					if not fields.has(plot):
						fields[plot] = []
					fields[plot].append(k)
				elif l["name"] == "field" and bad.size() < 4:
					bad.append("%s is a field of plot %s" % [k, plot])
	var large := 0
	var medium := 0
	var size_of: Dictionary = {}
	for f in fields:
		var sq: Array = fields[f]
		if sq.size() < 2:
			bad.append("%s is one square" % [f])
		var corner := Vector2i(int(f[1]), int(f[2]))
		var got := Vector2i.ZERO
		var sizes := FIELD_SIZES.duplicate()
		sizes.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.x * a.y < b.x * b.y)
		for d: Vector2i in sizes:
			var fits := true
			for k: Vector2i in sq:
				if k.x < corner.x or k.y < corner.y or k.x >= corner.x + d.x or k.y >= corner.y + d.y:
					fits = false
					break
			if fits:
				for i in range(corner.x, corner.x + d.x):
					for j in range(corner.y, corner.y + d.y):
						var k := Vector2i(i, j)
						if city.land_at(k)["plot"] != f and not cut.call(k):
							fits = false
			if fits:
				got = d
				break
		if got == Vector2i.ZERO:
			if bad.size() < 4:
				bad.append("%s (%d squares) is no listed rectangle" % [f, sq.size()])
			continue
		size_of[f] = got
		if got.x * got.y >= 32:
			large += sq.size()
		else:
			medium += sq.size()
	var woven: Array = []
	for b in boxes:
		for qu in range(0, int(b[2]) - int(b[0]) + 1, 8):
			for qv in range(0, int(b[3]) - int(b[1]) + 1, 8):
				var q0 := Vector2i(int(b[0]) + qu, int(b[1]) + qv)
				var ways: Dictionary = {}
				for f in size_of:
					var d: Vector2i = size_of[f]
					if d.x * d.y != 8:
						continue
					for k: Vector2i in fields[f]:
						if k.x >= q0.x and k.y >= q0.y and k.x < q0.x + 8 and k.y < q0.y + 8:
							ways[d] = true
							break
				if ways.size() > 1:
					woven.append(str(q0))
	var lp := 100.0 * large / maxi(1, inside)
	var mp := 100.0 * medium / maxi(1, inside)
	var rp := 100.0 - lp - mp
	var in_mix := absf(lp - 45.0) <= 8.0 and absf(mp - 35.0) <= 8.0 and absf(rp - 20.0) <= 8.0
	entry["fields_within"] = kept
	city._lands.clear()
	_verdict("fields", not fields.is_empty() and bad.is_empty() and woven.is_empty() and in_mix,
		"%d fields over %d open squares in %s: large %.1f%%, 4 by 4 and 2 by 4 %.1f%%, rough %.1f%% (want 45, 35, 20, within 8)%s%s" % [
			fields.size(), inside, str(boxes), lp, mp, rp, (" WRONG: " + "; ".join(bad)) if not bad.is_empty() else "",
			(" WOVEN: quarters at " + ", ".join(woven)) if not woven.is_empty() else ""])


## Windows 385: a hedge entry's "within" gives the field lines inside its boxes of squares other keys (round Oxgate, a
## farm's wire fence in 20 m runs where the country has hedges and dry-stone walls). Inside the boxes every piece is
## one of the things "within" names and neither of its ends is on a way; outside, none is.
## --land-break=fencerows takes the key off every entry first, so the walls stand there again.
func _fencerows() -> void:
	var boxes: Array = []
	var things: Array = []
	var kept: Array = []
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) != "hedge" or (e.get("within", []) as Array).is_empty():
			continue
		kept.append([e, e["within"]])
		for w in e["within"]:
			if w.has("thing") or w.has("share"):      # (a box that only says how near a way its walls may come, as the one at Main Street's bridge, keeps the country's own walls)
				boxes.append_array(w.get("squares", []))
			if w.has("thing") and not things.has(str(w["thing"])):
				things.append(str(w["thing"]))
	if kept.is_empty() or things.is_empty():
		_verdict("fencerows", false, "no hedge entry has a \"within\" that names a thing")
		return
	if "--land-break=fencerows" in OS.get_cmdline_user_args():
		for pair in kept:
			(pair[0] as Dictionary).erase("within")
	var kinds: Dictionary = Mods.data("street")
	var inside := 0
	var other := 0
	var on_way := 0
	var squares_in := 0
	var outside := 0
	var wrong: Array = []
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			var within: bool = city._in_boxes(boxes, k)
			if not city.is_open_country(k) or (not within and (i * 7 + j * 13) % 23 != 0):      # (outside: one square in 23)
				continue
			if within:
				squares_in += 1
			for e in city.country.get("scatter", []):
				if str(e.get("kind", "")) != "hedge":
					continue
				for t: Dictionary in city._hedge_pieces(k, e, kinds):
					var is_one: bool = things.has(str(t["id"]))
					if not within:
						outside += 1 if is_one else 0
						continue
					if not is_one:
						other += 1
						if wrong.size() < 3:
							wrong.append("%s %s" % [k, t["id"]])
						continue
					inside += 1
					var x: Transform3D = t["xform"]
					var reach: float = float((kinds[t["id"]]["solid"][0]["size"] as Array)[0]) * 0.5
					for end: float in [-reach, reach]:
						var p: Vector3 = x.origin + x.basis.x.normalized() * end
						if city.way_edge_distance(k, p.x, p.z) < 0.5:
							on_way += 1
							if wrong.size() < 3:
								wrong.append("%s an end on a way" % k)
	for pair in kept:
		(pair[0] as Dictionary)["within"] = pair[1]
	# (at least as many to an open square as this asked for when it was written, 200 over 921: the town is built over the boxes a piece at a time)
	_verdict("fencerows", squares_in > 0 and inside * 921 > 200 * squares_in and other == 0 and on_way == 0 and outside == 0,
		"%d open squares in the boxes: %d pieces of %s, %d of another thing, %d ends on a way; %d of them on the squares sampled outside%s" % [
			squares_in, inside, things, other, on_way, outside, (" WRONG: " + "; ".join(wrong)) if not wrong.is_empty() else ""])


## Item 348: the map's "lands_within" put back on the city for a moment. Every open square inside its
## "in" boxes and outside its "out" ones keeps its land (the same as the whole country's) and its wood
## trees; every open square outside is "rough", plants no wood tree and stands no hedge. Then it is taken
## off again and the squares' lands forgotten, so nothing after this sees it.
func _within() -> void:
	if WITHIN.is_empty():
		_verdict("within", false, "the map has no \"lands_within\" (item 348 lays the land by rule section by section)")
		return
	var whole: Dictionary = {}
	for k: Vector2i in city._lands:
		whole[k] = city._lands[k]["name"]
	var wood_tree: Dictionary = {}
	var hedge: Dictionary = {}
	for e in city.country.get("scatter", []):
		if str(e.get("kind", "")) == "tree" and str((e.get("where", {}) as Dictionary).get("patch", "")) == "wood" and wood_tree.is_empty():
			wood_tree = e
		if str(e.get("kind", "")) == "hedge" and hedge.is_empty():
			hedge = e
	city.country["lands_within"] = WITHIN
	if "--land-break=within" in OS.get_cmdline_user_args():
		city.country["lands_within"] = {"in": [[-100000, -100000, 100000, 100000]], "out": []}      # as if the game ignored it
	city._lands.clear()
	var kinds: Dictionary = Mods.data("street")
	var inside := 0
	var outside := 0
	var wrong: Array = []
	var trees_in := 0
	var trees_out := 0
	var hedges_out := 0
	var n := 0
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if not city.is_open_country(k) or not whole.has(k):
				continue
			var want_in: bool = city._in_boxes(WITHIN.get("in", []), k) and not city._in_boxes(WITHIN.get("out", []), k)
			var got: String = city.land_at(k)["name"]
			var ok: bool = (got == whole[k]) if want_in else (got == "rough" or got == "water" or got == "earthwork")
			if want_in:
				inside += 1
			else:
				outside += 1
			if not ok and wrong.size() < 4:
				wrong.append("%s %s (want %s)" % [k, got, whole[k] if want_in else "rough"])
			n += 1
			if n % 97 == 0 and whole[k] == "wood":      # a sample of wooded squares, both sides, for the trees and hedges
				var spots: int = city.scatter_spots(k, wood_tree).size()
				if want_in:
					trees_in += spots
				else:
					trees_out += spots
					hedges_out += city._hedge_pieces(k, hedge, kinds).size()
	city.country.erase("lands_within")
	city._lands.clear()
	_verdict("within", wrong.is_empty() and inside > 1000 and outside > 1000 and trees_in > 0 and trees_out == 0 and hedges_out == 0,
		"sections %s: %d open squares inside keep their land, %d outside are rough%s; wood trees in sampled wood squares: %d inside, %d outside; hedge pieces outside %d" % [
			str(WITHIN.get("sections", [])), inside, outside, "" if wrong.is_empty() else " (wrong: " + ", ".join(wrong) + ")", trees_in, trees_out, hedges_out])


func _end() -> void:
	print("LAND: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)
