extends Node
## Check: what the big map draws over its picture (core/map_view.gd: map_lines, map_rims,
## map_homes), read from the records the game itself reads.
##     -- --host --mapmarks --map=base:region --port=N      (no window; well under two minutes)
##     -- --host --mapmarks --map=base:region --mapmarks-break=line   the Ditch Line dropped from
##                                                         the map's marks: must FAIL "line"
##     -- --host --mapmarks --map=base:region --mapmarks-break=symbol every station drawn as open:
##                                                         must FAIL "symbol"
## Verdicts:
##   line      the map's Ditch Line is on the map: one line of that name, every place of its run,
##             in its kind's map_color (mods/base/lines/metro.json) unless its record gives one
##   stations  its three stations are drawn at their places: each mark within 0.5 m of the run's
##             place its record names (read here from the map file itself, not through
##             core/lines.gd), with its title
##   symbol    each station's symbol says under or open as its place's lie in the map file does
##             (South Ditch under, Yards and College Hill open; read here from the "lie" spans),
##             and its size is the kind's "map_station"
##   sheet     each station lands on the sheet where to_sheet() puts that place, and back again
##   rims      every pit or quarry of the map (not kind "works", first level a cut) has its rim: the first
##             level's line, closed, as many places as the map file gives plus one; grading, fills and sets
##             have none. --mapmarks-break=rims (every earthwork outlined, as before) must FAIL
##   homes     no home is marked while every place is free; a home stood here and taken by this
##             player (its record in the world file) is marked at its place, as this player's;
##             given up, it is gone again
##   water     every 20 m over the squares an earthwork reaches into, where the ground is under water
##             (or over it) for a dot and a half of the picture all round, the picture says so too;
##             a road, a building or the block's own paint drawn there is not counted. With
##             --mapmarks-break=corners (those squares painted from their corners alone, as before) it must FAIL
## And a guest's map (Iteration 924's owed half):
##     -- --host --mapmarks --mapmarks-guest --map=base:region --port=N       the host also waits for a guest
##     -- --join=127.0.0.1 --mapmarks --map=base:region --bake-dir=OTHER --port=N   the guest, beside it
## The guest runs line, stations, symbol, sheet, rims and water on its own map picture, painted from
## its own ground (a bake folder of its own), and tells the host how many failed; the host fails if any did.
## `--mapmarks-break=corners` on the guest alone must FAIL the host's run ("guest").
##   help      the whole map's help line ends inside a 1280x720 and a 1920x1080 window
##             (--mapmarks-break=help: one line, as before, must FAIL)
##   card      the version card and the bottom row are hidden while the whole map is open, and back when
##             it is closed, with the list of every control opened over it too
##             (--mapmarks-break=card must FAIL)
## Ends with MAPMARKS: PASS or FAIL.

const Controls := preload("res://core/controls.gd")
const LINE := "ditch_line"

var main: Node
var failed := 0
var guest_failed := -1                     # what the guest said (-1: nothing yet)
var guest_text := ""
var is_guest := false


func run(m: Node) -> void:
	main = m
	is_guest = not multiplayer.is_server()
	var want_guest: bool = OS.get_cmdline_user_args().has("--mapmarks-guest") and not is_guest
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	if want_guest:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 90.0:
			await get_tree().create_timer(0.5).timeout
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "guest: one joined (%.1f s)" % waited)
	var mv: Node = main.map_view
	var rec: Dictionary = {}
	for r in main.map.get("lines", []):
		if r is Dictionary and str(r.get("name", "")) == LINE:
			rec = r
	if rec.is_empty():
		if is_guest:
			_theirs.rpc_id(1, 99, "")
		print("MAPMARKS: FAIL (the map %s has no line %s: run with --map=base:region)" % [main.map_id, LINE])
		get_tree().quit()
		return

	# line
	var drawn: Dictionary = {}
	for l: Dictionary in mv.map_lines():
		if l["name"] == LINE:
			drawn = l
	var kinds: Dictionary = Mods.data_by_id("lines")
	var want_colour := Color(str(rec.get("color", kinds.get("base:metro", {}).get("map_color", "?"))))
	_say(not drawn.is_empty(), "line: %s is on the map (%d lines in all)" % [LINE, mv.map_lines().size()])
	if drawn.is_empty():
		_end()
		return
	_say(drawn["points"].size() == (rec["run"] as Array).size(), "line: every place of its run (%d of %d)" % [drawn["points"].size(), (rec["run"] as Array).size()])
	_say(drawn["color"].is_equal_approx(want_colour), "line: in its colour (%s, wanted %s)" % [drawn["color"].to_html(false), want_colour.to_html(false)])
	var unders := 0
	for u in drawn["under"]:
		unders += 1 if u else 0
	print("MAPMARKS line: %d stretches, %d of them under the land" % [drawn["under"].size(), unders])

	# stations
	var want: Array = rec.get("stations", [])
	_say(want.size() == 3 and drawn["stations"].size() == want.size(), "stations: %d drawn, %d in the map file (3 wanted)" % [drawn["stations"].size(), want.size()])
	for s: Dictionary in want:
		var p: Array = rec["run"][int(s["at"])]
		var at := Vector2(float(p[0]), float(p[1]))
		var mark: Dictionary = {}
		for d: Dictionary in drawn["stations"]:
			if d["name"] == str(s["name"]):
				mark = d
		if mark.is_empty():
			_say(false, "stations: %s is drawn" % s["name"])
			continue
		var off := Vector2(mark["x"], mark["z"]).distance_to(at)
		_say(off < 0.5 and mark["title"] == str(s.get("title", s["name"])), "stations: %s (\"%s\") at (%.0f, %.0f), %.2f m from its place" % [s["name"], mark["title"], mark["x"], mark["z"], off])
		# symbol
		var below := false
		for span in rec.get("lie", []):
			if str(span[0]) == "under" and int(s["at"]) >= int(span[1]) and int(s["at"]) <= int(span[2]):
				below = true
		var size := float(kinds.get("base:metro", {}).get("map_station", -1.0))
		_say(mark["under"] == below and is_equal_approx(drawn["symbol"], size), "symbol: %s drawn %s (its place is %s), %.1f px (the kind's %.1f)" % [s["name"], "under" if mark["under"] else "open", "under" if below else "open", drawn["symbol"], size])
		# sheet
		var on: Vector2 = mv.to_sheet(mark["x"], mark["z"])
		var back: Vector2 = mv.from_sheet(on)
		_say(back.distance_to(at) < 0.5, "sheet: %s drawn at (%.1f, %.1f) on the sheet, which is (%.0f, %.0f) in the world" % [s["name"], on.x, on.y, back.x, back.y])

	# rims
	var earth: Array = main.map.get("earthworks", [])
	var rims: Array = mv.map_rims()
	var pits := 0
	var graded := 0
	for e in earth:
		if _is_pit(e):
			pits += 1
		else:
			graded += 1
	var over_grading := 0
	for r: Dictionary in rims:
		for e in earth:
			if str(e.get("name", "")) == r["name"] and not _is_pit(e):
				over_grading += 1
	_say(rims.size() == pits and pits >= 1 and over_grading == 0, "rims: %d drawn, %d pits or quarries in the map file, %d graded or filled places left without a line (%d drawn round grading)" % [rims.size(), pits, graded, over_grading])
	for e in earth:
		if not _is_pit(e):
			continue
		var rim: Dictionary = {}
		for r: Dictionary in rims:
			if r["name"] == str(e.get("name", "")):
				rim = r
		var line: Array = e["levels"][0]["line"]
		var ok: bool = not rim.is_empty() and rim["points"].size() == line.size() + 1 and rim["points"][0] == rim["points"][rim["points"].size() - 1] \
			and rim["points"][0].distance_to(Vector2(float(line[0][0]), float(line[0][1]))) < 0.01
		_say(ok, "rims: %s, %d places, closed" % [e.get("name", "?"), 0 if rim.is_empty() else rim["points"].size()])

	_water(mv)
	if is_guest:
		print("MAPMARKS guest: %d failed" % failed)
		_theirs.rpc_id(1, failed, "")
		await get_tree().create_timer(1.0).timeout
		get_tree().quit()
		return
	if want_guest:
		var t := 0.0
		while guest_failed < 0 and t < 120.0:
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		_say(guest_failed == 0, "guest: its own map picture failed %d verdicts (%.1f s)" % [guest_failed, t])

	# homes
	var homes: Node = main.homes
	_say(mv.map_homes().is_empty(), "homes: none marked while every place is free (%d marked)" % mv.map_homes().size())
	var pl: Node3D = main.local_player()
	var spot := pl.global_position + Vector3(30, 0, 0)
	var defs: Array = homes.defs.keys()
	var home_id := "base:houseboat" if homes.defs.has("base:houseboat") else (str(defs[0]) if not defs.is_empty() else "")
	var why: String = homes.place({"id": "mapmarks_1", "home": home_id, "at": [spot.x, spot.z], "height": 0.0})
	_say(why == "", "homes: a place stood (%s)%s" % [home_id, "" if why == "" else ": " + why])
	if why == "":
		var players: Dictionary = main.world_save.data.get("players", {})
		var key := ""
		for k in main.world_save.keys:
			if int(k) == multiplayer.get_unique_id():
				key = main.world_save.keys[k]
		_say(key != "", "homes: this player has a key in the world file")
		if key != "":
			if not players.has(key):
				players[key] = {}
			main.world_save.data["players"] = players
			var was = players[key].get("home", "")
			players[key]["home"] = "mapmarks_1"
			var marked: Array = mv.map_homes()
			var hit: bool = marked.size() == 1 and marked[0]["id"] == "mapmarks_1" and marked[0]["mine"] \
				and Vector2(marked[0]["x"], marked[0]["z"]).distance_to(Vector2(spot.x, spot.z)) < 0.5
			_say(hit, "homes: taken, it is marked at its place as this player's (%s)" % str(marked))
			players[key]["home"] = was
			_say(mv.map_homes().is_empty(), "homes: given up, it is gone (%d marked)" % mv.map_homes().size())
	await _screen(mv)
	_end()


## What the whole map puts on the screen round its picture.
func _screen(mv: Node) -> void:
	var base := Vector2(ProjectSettings.get_setting("display/window/size/viewport_width"), ProjectSettings.get_setting("display/window/size/viewport_height"))
	var had_pad: bool = Controls.pad
	var had_cheat: Variant = Rules.get_value("base:teleport", false)
	for pad: bool in [false, true]:
		for cheat: bool in [false, true]:
			Controls.pad = pad
			Rules.set_value("base:teleport", cheat)
			for window: Vector2 in [Vector2(1280, 720), Vector2(1920, 1080)]:
				# The stretch is canvas_items, expand: the screen is laid out at the window's size over this.
				var screen := window / minf(window.x / base.x, window.y / base.y)
				var box: Rect2 = mv.help_box(screen)
				_say(box.end.x <= screen.x and box.end.y <= screen.y, "help: %s, teleport %s, in a %dx%d window it ends at %.0f across of %.0f, %.0f down of %.0f" % [
					"pad" if pad else "mouse", "on" if cheat else "off", window.x, window.y, box.end.x, screen.x, box.end.y, screen.y])
	Controls.pad = had_pad
	Rules.set_value("base:teleport", had_cheat)
	var parts: Array = [main.status_panel, main.bottom]
	var hidden := func(c: CanvasItem) -> bool: return not c.visible or c.modulate.a == 0.0
	var back := func(c: CanvasItem) -> bool: return c.visible and c.modulate.a == 1.0
	mv.open()
	await get_tree().process_frame
	_say(mv.is_open() and parts.all(hidden), "card: it and the bottom row are hidden while the whole map is open")
	mv.close()
	await get_tree().process_frame
	_say(parts.all(back), "card: back when the map is closed")
	mv.open()
	main.help.visible = true           # the list of every control, opened over the map
	mv.close()
	main.help.visible = false
	await get_tree().process_frame
	_say(parts.all(back), "card: back after the list of controls was opened over the map and the map closed first")


## The picture against the ground, where the land is cut or filled.
## A pit or quarry a player sees as one: not grading (kind "works"), and its first level cuts.
func _is_pit(e: Dictionary) -> bool:
	return str(e.get("kind", "")) != "works" and str(e["levels"][0].get("how", "cut")) == "cut"


func _water(mv: Node) -> void:
	var city: Node = main.city
	var cs: float = city.cell_size
	var sea := _seen_as(Color(str(mv.style["sea"])))
	var roads: Array = []
	for name in ["road", "road_edge", "main_road", "motorway", "track"]:
		if mv.style.has(name):
			roads.append(_seen_as(Color(str(mv.style[name]))))
	var around := 1.5 / float(mv.per_metre)
	var wet := 0
	var dry := 0
	var wet_as_land := 0
	var dry_as_sea := 0
	var at := {}
	for k: Vector2i in city.earth.touch:
		if not city.in_map(k):
			continue
		var level: float = city.water_of(k)
		for v in 5:
			for u in 5:
				var x := (k.x - 0.5 + (u + 0.5) / 5.0) * cs
				var z := (k.y - 0.5 + (v + 0.5) / 5.0) * cs
				var under: bool = city.height(x, z) <= level
				var plain := true                    # (not at the shore, where one dot of the picture holds both)
				for d: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1)]:
					var p: Vector2 = Vector2(x, z) + d * around
					if (city.height(p.x, p.y) <= city.water_of(city.cell_of(Vector3(p.x, 0, p.y)))) != under:
						plain = false
						break
				if not plain:
					continue
				var seen: Color = mv.colour_at(x, z)
				if seen in roads:
					continue
				if under:
					wet += 1
					if seen != sea:
						wet_as_land += 1
						at["land"] = Vector2(x, z)
				else:
					dry += 1
					if seen == sea:
						dry_as_sea += 1
						at["sea"] = Vector2(x, z)
	# The picture's short way of asking (map_view.gd, _under_water) against the ground's own heights.
	var asked := 0
	var wrong := 0
	var shore := 0                       # the same places against the picture, right up to the water's edge (open country, off the roads; not a square's outermost row, which the block next door is painted a dot over)
	var shore_wrong := 0
	for k: Vector2i in mv._cut_squares():
		var n := 20
		var got: PackedByteArray = mv._under_water(k, n)
		for j in n:
			for i in n:
				asked += 1
				if mini(i, j) > 0 and maxi(i, j) < n - 1 and not city.cells.has(k) and not (city.ways != null and city.ways.near.has(k)):
					var seen: Color = mv.colour_at((k.x - 0.5 + (i + 0.5) / n) * cs, (k.y - 0.5 + (j + 0.5) / n) * cs)
					if not seen in roads:
						shore += 1
						if (seen == sea) != (got[j * n + i] == 1):
							shore_wrong += 1
				if (city.height((k.x - 0.5 + (i + 0.5) / n) * cs, (k.y - 0.5 + (j + 0.5) / n) * cs) <= city.water_of(k)) != (got[j * n + i] == 1):
					wrong += 1
	_say(asked > 0 and wrong == 0, "water, the short way: %d of %d places differ from the ground's own height" % [wrong, asked])
	_say(shore == 0 or shore_wrong <= shore / 1000, "water, to its edge: %d of %d places, the shore's among them, are painted as the other (1 in 1000 allowed: a place is a little under a dot)" % [shore_wrong, shore])
	# And what is kept of it on disk: read back the same, and not believed once the map or the file has changed.
	if city.bake and not mv.corners_alone and mv._wet_key != "":
		var cut: Dictionary = mv._cut_squares()
		mv._wet_read(cut)
		var held: Dictionary = mv._wet.duplicate()
		var bad := 0
		for k: Vector2i in held:
			var n := roundi(sqrt(held[k].size()))
			if held[k] != mv._under_water(k, n):
				bad += 1
		city.map["mapmarks_probe"] = 1
		mv._wet_read(cut)
		var after_map: int = mv._wet.size()
		city.map.erase("mapmarks_probe")
		var whole := FileAccess.get_file_as_bytes(mv.wet_path())
		var harmed := whole.duplicate()
		if not harmed.is_empty():
			harmed[-9] = harmed[-9] ^ 1
		_store(mv.wet_path(), harmed)
		mv._wet_read(cut)
		var after_harm: int = mv._wet.size()
		_store(mv.wet_path(), whole)
		mv._wet_read(cut)
		_say(held.size() > 0 and bad == 0 and after_map == 0 and after_harm == 0 and mv._wet.size() == held.size(),
			"water, kept: %d squares read back, %d of them other than the ground; believed after the map changed: %d, after a byte of the file changed: %d (both must be 0)" % [held.size(), bad, after_map, after_harm])
	_say(wet >= 100 and dry >= 100 and wet_as_land == 0 and dry_as_sea == 0,
		"water: %d squares an earthwork reaches into; of %d wet places in them %d are painted as land, of %d dry ones %d as water %s; %d of the squares painted from the ground, %d of the %d that may be kept as kept; the picture took %d ms (%.0f of it choosing them and reading the kept ones, %.0f its key)" % [
			city.earth.touch.size(), wet, wet_as_land, dry, dry_as_sea, at if not at.is_empty() else "", int(mv.stats.get("cut_squares", 0)), int(mv.stats.get("cut_kept", 0)), int(mv.stats.get("cut_plain", 0)), mv.stats["ms"], float(mv.stats.get("cut_ms", 0.0)), float(mv.stats.get("key_ms", 0.0))])


@rpc("any_peer", "reliable")
func _theirs(n: int, text: String) -> void:
	guest_failed = n
	guest_text = text


func _store(path: String, bytes: PackedByteArray) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_buffer(bytes)
		f.close()


## A colour as the picture keeps it (eight bits a channel).
func _seen_as(c: Color) -> Color:
	var dot := Image.create_empty(1, 1, false, Image.FORMAT_RGB8)
	dot.fill(c)
	return dot.get_pixel(0, 0)


func _say(ok: bool, what: String) -> void:
	print("MAPMARKS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("MAPMARKS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()
