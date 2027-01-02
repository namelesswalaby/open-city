extends Node
## The map: a small one in the corner of the screen while playing, and the whole town on M.
##
## Nothing here is drawn by hand. The picture is painted once, when the game starts, from
## the same files the town is built from: the map file's grid and roads, and each block's
## ground colour, painted areas and buildings. A mod that adds a block or a new map gets
## its map for nothing. It is the same picture on every machine (see sync_line()).
##
## How it looks is the map file's business. All of this is optional:
##     "map_view": { "sea": "#3d6f8c", "road": "#e9e5da", "main_road": "#f0c66a",
##                   "paper": "#d9d3c2", "soften": 0.35, "buildings": "",
##                   "last_car": { "color": "#f4f4f4", "shape": "square", "size": 3.5, "edge": true },
##                   "beam": { "color": "#ff40bf", "alpha": 0.5, "radius": 0.9, "height": 140, "far_width": 0.012 } }
##   soften      how far land and painted areas are faded towards "paper" (0 = the colours
##               of the ground itself, 1 = all paper), so roads and buildings stand out
##   buildings   one colour for every building; "" = each its own colour, darkened a little
##   last_car    how the car the player last drove is marked once they are out of it
##               (a mark as in set_mark below; {} = not marked)
##               A car that is put away with its block when the player goes far off stays
##               marked where it stood, and is found again when the block comes back. A car
##               the game does not keep (passing traffic someone took) is unmarked once gone.
##   beam        the column of light standing in the world at the waypoint ({} = none).
##               far_width: from far off it is drawn wider, never narrower on the screen
##               than this much of the distance to it, so it can still be seen
##
## Anything in the world can be on the map: a vehicle, person or prop file may have
##     "map_mark": { "color": "#5b8cff", "shape": "square", "size": 3.5, "edge": false, "when": "wanted" }
##   when   "always" (if not said), or "wanted": only while this machine's player has heat
##          with the police. The base game's patrol cars are marked this way.
## A block file can give "map_color" (its ground on the map, instead of "ground_color"),
## and a building  "on_map": false  to be left off.
##
## Rules: base:map (the map and the corner map can be used), base:map_players (other
## players are shown on them; a game mode about hiding switches it off), base:map_route
## (the way by road to the waypoint is drawn: city.route() works it out), base:map_beam
## (a column of light stands in the world at the waypoint), base:teleport (a cheat, off by
## default: "go there" puts you there; off, it sets the waypoint to walk to: item 232).
##
## For script mods, on every machine, through get_tree().current_scene.map_view:
##     set_mark(id, { "pos": Vector3 or "node": a Node3D to follow, "color": "#ff5040",
##                    "shape": "dot" | "square" | "diamond", "size": 4.0,
##                    "edge": true })        edge: kept on the rim of the corner map when out of its range
##     clear_mark(id)
##     set_waypoint(pos)   clear_waypoint()   waypoint (a Vector3, or null)
##     route               the way by road from the player to the waypoint (points), route_length (metres)
##     to_picture(x, z)    where a place in the world is on the picture, in pixels
## A mark that follows a node goes when the node does.
## On a pad (tools/padmap.py): the left stick moves the whole map, RT closer, LT further, A puts
## the waypoint under the cross in the middle (or takes it away, on it), Y goes there (only with the
## teleport cheat on; otherwise it is a waypoint too: a playtester, "I want to walk over there").
## Events (this machine only): waypoint_set {pos}, waypoint_cleared {reached}.
##
## The corner map widens with speed (walaby, 2026-12-06: "minimap should zoom out depending on
## how fast youre going"). The settings are a data file, hud/minimap.json in a mod; a later
## mod's file of the same name replaces an earlier one's:
##     { "shows": 280, "zoom_from": 6.0, "zoom_full": 55.0, "widest": 900, "ease": 0.7 }
##   shows       metres of town across the corner map at rest (the base view)
##   zoom_from   the speed (m/s, on foot, in a car or in the air) at which it starts to widen
##   zoom_full   the speed at which it is at its widest; between the two it grows smoothly
##   widest      metres across it at that speed and above ("widest" = "shows": it never zooms)
##   ease        seconds the view takes to follow (the time constant of its easing, both ways;
##               0 = it follows at once)
## Script mods read mini_shows (metres across it now) and may set mini_base (the base view).
##
## Roads are drawn by kind (P62): "motorway" (a way of kind motorway or ramp, the widest, edged dark),
## "main_road" (a main road of the grid, a way of rank 2 and up or an avenue, edged dark), "road" (every
## other street) and "track" (a dirt track); each colour is the map file's "map_view", as above, and
## "road_edge" the dark edge. A district's squares are tinted towards its file's "map_color"
## (mods/<mod>/districts/) by "district_tint" (0 = not at all). The map file's "map_view" may name
## places: "places": [{"name": "The mill", "at": [x, z], "kind": "mill" | "pit" | anything (a dot)}],
## and "picture_most": the picture's longest side in dots (2048 if not said; 256 to 8192): a big map
## wants more, or its streets are a dot wide on the corner map.
## The big map's labels (districts' names, places', stations') never cover each other: each is put
## beside its mark where there is room, the districts' first, and one with no room is left off until
## the map is closer (label_boxes() says where each went).
##
## The big map also draws, from the records the game itself reads: every line of the map's
## "lines" (core/lines.gd) in its colour (the record's "color", else its kind's "map_color" in
## mods/<mod>/lines/), paler where it runs under the land, each station its symbol with its
## title (a tile in the line's colour, edged white, with two white rails across it; an arch over
## the rails where the station is under the land; its size the kind's "map_station"); the rim of every pit or quarry (an earthwork not of kind "works" whose first level cuts; its line, core/earthworks.gd) in its face_color;
## and every home a player holds (core/home.gd): green for this machine's player's, amber for
## another's. Script mods read them through map_lines(), map_rims() and map_homes().
## Every bus route too (item 230; mods/base/scripts/buses.gd map_routes(), a route a file in a mod's
## buses/): its loop of streets in the route's colour, dashed, and each stop a round sign in that
## colour with its name beside it when there is room. map_bus_routes() lists them.

const Look := preload("res://core/look.gd")
const Controls := preload("res://core/controls.gd")
const Square := preload("res://core/square.gd")
const Earthworks := preload("res://core/earthworks.gd")
const Baked := preload("res://core/baked.gd")

const MINI := Vector2(192, 144)            # the corner map's size on screen
const MINI_DEFAULTS := {"shows": 280.0, "zoom_from": 6.0, "zoom_full": 55.0, "widest": 900.0, "ease": 0.7}    # (see hud/minimap.json)
const MINI_MARGIN := 12.0
const PICTURE_MOST := 2048     # the picture's longest side, in pixels, at most
const SHORE_STEP := 4.0        # where land meets water the picture is worked out in squares this big (metres)
const ARRIVE := 15.0           # this close to the waypoint, it is reached
const ROUTE_EVERY := 0.5       # the way to the waypoint is worked out again this often (seconds)
const ROUTE_COLOUR := Color(1.0, 0.3, 0.78, 0.9)
const ZOOM_MOST := 8.0
const PAD_PAN := 0.8           # a pad: the left stick held over moves the whole map this many sheets a second
const PAD_ZOOM := 1.6          # ...and a trigger held down zooms by e to this power a second
const STYLE := {"sea": "#3d6f8c", "road": "#e9e5da", "main_road": "#f0c66a", "motorway": "#e8823f", "track": "#b39a72", "road_edge": "#3c3a32",
	"paper": "#d9d3c2", "soften": 0.35, "district_tint": 0.4, "buildings": "", "places": [],
	"last_car": {"color": "#f4f4f4", "shape": "square", "size": 3.5, "edge": true},
	"beam": {"color": "#ff40bf", "alpha": 0.5, "radius": 0.9, "height": 140.0, "far_width": 0.012}}

var main: Node
var city: Node
var style: Dictionary = {}
var image: Image
var texture: ImageTexture
var per_metre := 1.0           # pixels of the picture per metre
var from := Vector2.ZERO       # the world x and z of the picture's top left corner
var extent := Vector2.ZERO     # how much of the world it covers, in metres
var marks: Dictionary = {}     # id -> a mark (see set_mark)
var waypoint = null            # Vector3, or null
var last_car: Node3D           # the car this machine's player last drove (marked on the map once they are out of it), or null
var beam: MeshInstance3D       # the column of light at the waypoint, or null
var _last_car_at := Vector3.ZERO    # where that car was last seen
var _last_car_id := ""              # what kind it is ("base:sedan")
var _last_car_near_at := 0          # when the player came back to where it stood and it was not there (ticks, 0 = not)
var _last_car_kept := false         # the game keeps it when its block is put away (so it will be back where it stood)
var route := PackedVector3Array()   # the way by road to the waypoint, from the player (empty: no waypoint, no way, or the rule is off)
var route_length := 0.0        # metres, the walk to the road and from it included
var _route_wait := 0.0
var _route_from := Vector3.ZERO     # where the player was when it was last worked out
var stats := {"land": 0, "shore": 0, "roads": 0, "main_roads": 0, "buildings": 0, "painted": 0, "ms": 0, "print": 0, "routes": 0, "route_usec": 0}
var mini: Control
var full: Control              # the dark sheet over the screen while the whole map is up
var sheet: Control             # ...and the map on it
var _zoom := 1.0
var _middle := Vector2.ZERO    # the world x and z at the middle of the whole map
var _press_at = null           # where the left button went down on the whole map (Vector2), or null
var _dragged := false
var _font: Font
var mini_conf: Dictionary = MINI_DEFAULTS.duplicate()
var mini_base := 280.0         # metres of town across the corner map at rest
var mini_shows := 280.0        # ...and just now, widened with speed
var frozen_view := false       # (tests: the view is stepped by hand, not by _process)
const SHEET_LIVE := 0.1        # s between redraws of the whole map for its live marks (you, players, the last car) when its view is still (item 462)
var _sheet_seen := []          # the whole map's view at its last redraw: a change redraws it at once
var _sheet_wait := 0.0


func setup(m: Node) -> void:
	main = m
	city = m.city
	name = "MapView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "minimap":
			mini_conf = MINI_DEFAULTS.duplicate()
			mini_conf.merge(found[id], true)
	mini_base = maxf(1.0, float(mini_conf["shows"]))
	mini_shows = mini_base
	style = STYLE.duplicate()
	style.merge(city.map.get("map_view", {}), true)
	if OS.get_cmdline_user_args().has("--mapmarks-break=line"):
		leave_out_line = "ditch_line"
	all_open = OS.get_cmdline_user_args().has("--mapmarks-break=symbol")
	trust_kept = OS.get_cmdline_user_args().has("--mapmarks-break=kept")
	corners_alone = OS.get_cmdline_user_args().has("--mapmarks-break=corners")
	help_one_line = OS.get_cmdline_user_args().has("--mapmarks-break=help")
	card_left = OS.get_cmdline_user_args().has("--mapmarks-break=card")
	all_rims = OS.get_cmdline_user_args().has("--mapmarks-break=rims")
	lay_as_they_come = OS.get_cmdline_user_args().has("--mapshots-break=overlap")
	_paint()
	_font = ThemeDB.fallback_font
	if DisplayServer.get_name() != "headless":
		texture = ImageTexture.create_from_image(image)
	mini = Control.new()
	mini.name = "CornerMap"
	mini.clip_contents = true
	mini.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mini.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mini.anchor_top = 1.0
	mini.anchor_bottom = 1.0
	mini.offset_left = MINI_MARGIN
	mini.offset_right = MINI_MARGIN + MINI.x
	mini.offset_top = -MINI_MARGIN - MINI.y
	mini.offset_bottom = -MINI_MARGIN
	mini.draw.connect(_draw_mini)
	main.hud.add_child(mini)
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	full = Control.new()
	full.name = "WholeMap"
	full.set_anchors_preset(Control.PRESET_FULL_RECT)
	full.draw.connect(_draw_full)
	full.hide()
	layer.add_child(full)
	sheet = Control.new()
	sheet.name = "Sheet"
	sheet.clip_contents = true
	sheet.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.offset_left = 40.0
	sheet.offset_top = 46.0
	sheet.offset_right = -40.0
	sheet.offset_bottom = -34.0
	sheet.draw.connect(_draw_sheet)
	sheet.gui_input.connect(_on_sheet_input)
	full.add_child(sheet)


# --- the picture ---

func _paint() -> void:
	var began := Time.get_ticks_msec()
	var cs: float = city.cell_size
	var lo: Vector2i = city.lo          # (the map's whole extent: its open country as well as its blocks)
	var hi: Vector2i = city.hi
	from = (Vector2(lo) - Vector2(0.5, 0.5)) * cs
	extent = Vector2(hi - lo + Vector2i.ONE) * cs
	per_metre = minf(2.0, float(clampi(int(style.get("picture_most", PICTURE_MOST)), 256, 8192)) / maxf(extent.x, extent.y))
	var sea := Color(str(style["sea"]))
	image = Image.create_empty(maxi(1, ceili(extent.x * per_metre)), maxi(1, ceili(extent.y * per_metre)), false, Image.FORMAT_RGB8)
	image.fill(sea)
	_edge_sea = []                         # (the sea or the land off each edge is read again from this picture)
	var paper := Color(str(style["paper"]))
	var soften := clampf(float(style["soften"]), 0.0, 1.0)
	var water: float = city.water_level
	# The squares an earthwork reaches into (core/earthworks.gd). Their corners say nothing of a
	# cut below the water between them, or of a fill above it, so they are painted from the ground's
	# own heights, as a lake's banks are.
	# Only where the land can be on both sides of the water: the rest the corners or the levels settle.
	var cut_began := Time.get_ticks_usec()
	var cut: Dictionary = {} if city.get("earth") == null or corners_alone else _cut_squares()
	stats["cut_squares"] = cut.size()
	_wet_read(cut)
	stats["cut_ms"] = (Time.get_ticks_usec() - cut_began) / 1000.0
	# Open country first: every square of the extent that is no block, in the country's
	# own colour, from the map's heights alone (ten metres to a dot is all a map of that
	# size has room for, so the rolling of the ground is left out).
	if city.has_country:
		var unsoftened := Color(str(city.country.get("map_color", city.country.get("ground_color", city.map.get("lot_color", "#77736b")))))
		var open := unsoftened.lerp(paper, soften)
		var fine := maxf(SHORE_STEP, 1.0 / per_metre)
		for j in range(lo.y, hi.y + 1):
			for i in range(lo.x, hi.x + 1):
				var k := Vector2i(i, j)
				if city.cells.has(k) or not city.in_map(k):
					continue
				water = city.water_of(k)
				var a: float = city.corner_height(k)
				var b: float = city.corner_height(k + Vector2i(1, 0))
				var c: float = city.corner_height(k + Vector2i(0, 1))
				var d: float = city.corner_height(k + Vector2i(1, 1))
				var bank: bool = city._lake_banks.has(k) or cut.has(k)
				var under := PackedByteArray()
				if not bank and maxf(maxf(a, b), maxf(c, d)) <= water:
					continue                       # open water
				var x0 := (i - 0.5) * cs
				var z0 := (j - 0.5) * cs
				var own: Color = open if not city.has_lands() else city.land_color(k, unsoftened).lerp(paper, soften)      # (its field, wood or moor, when the country has land by rule)
				own = _tinted(own, k)
				if not bank and minf(minf(a, b), minf(c, d)) > water:
					_fill(x0, z0, x0 + cs, z0 + cs, own)
					stats["land"] += 1
					continue
				stats["shore"] += 1
				var n := ceili(cs / fine)
				if cut.has(k):
					under = _wet_of(k, n)
				for v in n:
					for u in n:
						if not under.is_empty():
							if under[v * n + u] == 0:
								_fill_near(x0 + u * cs / n, z0 + v * cs / n, x0 + (u + 1) * cs / n, z0 + (v + 1) * cs / n, own)
							continue
						var fu := (u + 0.5) / n
						var fv := (v + 0.5) / n
						var y: float = city.height(x0 + fu * cs, z0 + fv * cs) if bank else lerpf(lerpf(a, b, fu), lerpf(c, d, fu), fv)
						if y > water:
							_fill(x0 + u * cs / n, z0 + v * cs / n, x0 + (u + 1) * cs / n, z0 + (v + 1) * cs / n, own)
	# The ground: a block's own colour, and what is painted on it.
	for k: Vector2i in city.cells:
		var block: Dictionary = city.cells[k]["block"]
		water = city.water_of(k)                  # (the sea, or the map's own water standing in this cell)
		var ground := _tinted(Color(str(block.get("map_color", block.get("ground_color", city.map.get("lot_color", "#77736b"))))).lerp(paper, soften), k)
		var x0 := (k.x - 0.5) * cs
		var z0 := (k.y - 0.5) * cs
		var wet := 0
		var under: Array = []              # (of a square an earthwork reaches into: the places under water, painted again over the block's own paint)
		if cut.has(k):
			var steps := ceili(cs / maxf(SHORE_STEP, 1.0 / per_metre))
			var step := cs / steps
			var wet_at := _wet_of(k, steps)
			for j in steps:
				for i in steps:
					if wet_at[j * steps + i] == 1:
						under.append(Rect2(x0 + i * step, z0 + j * step, step, step))
			wet = 4 if under.size() == steps * steps else 0
		else:
			for corner in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
				if city.corner_height(corner) <= water:
					wet += 1
		if wet == 4:
			continue                           # open water
		if wet == 0:
			_fill_near(x0, z0, x0 + cs, z0 + cs, ground)
			stats["land" if under.is_empty() else "shore"] += 1
		else:
			# The shore: land wherever the ground stands above the water.
			stats["shore"] += 1
			var n := ceili(cs / SHORE_STEP)
			for j in n:
				for i in n:
					var x := x0 + (i + 0.5) * SHORE_STEP
					var z := z0 + (j + 0.5) * SHORE_STEP
					if city.height(x, z) > water:
						_fill(x - SHORE_STEP * 0.5, z - SHORE_STEP * 0.5, x + SHORE_STEP * 0.5, z + SHORE_STEP * 0.5, ground)
			continue                           # (nothing is painted on a shore)
		for slab in block.get("paint", []):
			if slab.has("stripes"): continue   # (stripes, a row of bays' lines, are a hand wide: the map shows the ground under them, as before them)
			var p: Array = slab.get("pos", [0, 0, 0])
			var size: Array = slab.get("size", [1, 0, 1])
			var c := Color(str(slab.get("color", "#888888"))).lerp(paper, soften)
			_fill(k.x * cs + float(p[0]) - float(size[0]) * 0.5, k.y * cs + float(p[2]) - float(size[2]) * 0.5,
				k.x * cs + float(p[0]) + float(size[0]) * 0.5, k.y * cs + float(p[2]) + float(size[2]) * 0.5, c)
			stats["painted"] += 1
		for r: Rect2 in under:
			_fill_near(r.position.x, r.position.y, r.end.x, r.end.y, sea)
	# Roads by kind (road_kind): first the dark edge of the main roads and motorways, then the
	# streets, the tracks, the main roads and the motorways, each over the last, so that the ones
	# that matter run unbroken through the junctions.
	var edge_px := 1.0 / per_metre
	var edge_c := Color(str(style["road_edge"]))
	for pass_n in 5:
		for seg in city.road_segments():
			var way = city.way_of(seg[0], seg[1])
			var kind := road_kind(way) if way != null else ("main_road" if city.road_rank(seg[0], seg[1]) > 0 else "road")
			var order: int = ROAD_ORDER.find(kind)
			if pass_n == 0:
				if kind != "main_road" and kind != "motorway":
					continue
			elif order != pass_n - 1:
				continue
			var grow := edge_px if pass_n == 0 else 0.0
			var c := edge_c if pass_n == 0 else road_colour(kind)
			if way != null:
				# A way lies anywhere, so it is drawn as a line of its own width (a motorway never under two dots wide).
				var least := (1.0 if kind == "motorway" else 0.5) / per_metre
				_stroke(city.corner_flat(seg[0]), city.corner_flat(seg[1]), maxf(float(way["width"]) * 0.5, least) + grow, c)
				if pass_n > 0:
					stats["ways"] = int(stats.get("ways", 0)) + 1
				continue
			var a: Vector3 = city.corner_pos(seg[0])
			var b: Vector3 = city.corner_pos(seg[1])
			var half: float = city.ROAD_HALF + grow
			_fill(minf(a.x, b.x) - half, minf(a.z, b.z) - half, maxf(a.x, b.x) + half, maxf(a.z, b.z) + half, c)
			if pass_n > 0:
				stats["main_roads" if kind == "main_road" else "roads"] += 1
	# A store's own road: a street's colour, half as wide, from the street it is driven in from to its far gate.
	for sr: Dictionary in city.store_roads:
		var a: Vector2 = city.corner_flat(sr["from"])
		var b: Vector2 = city.corner_flat(sr["to"])
		_stroke(a, b - (b - a).normalized() * (city.cell_size * 0.5 - city.LOT), city.STORE_ROAD_HALF * 0.7, road_colour("road"))
	# Buildings on top. Fences, walls and other thin or low things are left off.
	var one_colour := str(style["buildings"])
	for k: Vector2i in city.cells:
		for b in city.cells[k]["block"].get("buildings", []):
			var size: Array = b.get("size", [10, 4, 10])
			if not b.get("on_map", true) or minf(float(size[0]), float(size[2])) < 2.5 or float(size[1]) < 2.0:
				continue
			var p: Array = b.get("pos", [0, 0, 0])
			var x := k.x * cs + float(p[0])
			var z := k.y * cs + float(p[2])
			if city.height(x, z) <= city.water_at(x, z):
				continue
			var c := Color(one_colour) if one_colour != "" else Color(str(b.get("color", "#8a8a8a"))).darkened(0.18)
			var hx := float(size[0]) * 0.5
			var hz := float(size[2]) * 0.5
			var edge := 1.0 / per_metre
			_fill(x - hx, z - hz, x + hx, z + hz, c.darkened(0.45))
			if hx > edge * 2.0 and hz > edge * 2.0:
				_fill(x - hx + edge, z - hz + edge, x + hx - edge, z + hz - edge, c)
			stats["buildings"] += 1
	stats["print"] = hash(image.get_data())
	image.generate_mipmaps()
	_wet_write()
	stats["ms"] = Time.get_ticks_msec() - began


## The squares an earthwork reaches into whose land can be both over and under their water: from the
## lowest to the highest of the square's corners, its block's level and every level and ramp in it. (What a
## way alone lifts or sinks is not looked for, here or in any other square: the way is drawn over it.)
func _cut_squares() -> Dictionary:
	var out := {}
	for k: Vector2i in city.earth.touch:
		if not city.in_map(k):
			continue
		var water: float = city.water_of(k)
		var lo := INF
		var hi := -INF
		for corner in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			lo = minf(lo, city.corner_height(corner))
			hi = maxf(hi, city.corner_height(corner))
		if city.cells.has(k) and city.cells[k]["level"]:
			lo = minf(lo, city.cells[k]["pad"])
			hi = maxf(hi, city.cells[k]["pad"])
		for e: Array in city.earth.plan(k)[1]:
			for step: Array in e[2]:
				if int(step[0]) != Earthworks.HOWS["fill"]:
					lo = minf(lo, step[1])
				if int(step[0]) != Earthworks.HOWS["cut"]:
					hi = maxf(hi, step[1])
			for ramp: Array in e[3]:
				for p: Vector3 in ramp[1]:
					lo = minf(lo, p.y)
					hi = maxf(hi, p.y)
		if lo <= water and hi > water:
			out[k] = true
	return out


# Asking the ground costs some 3 ms a square, so what it said is kept beside the kept squares
# (core/baked.gd), in one file: a line of what it was worked out from, a line of its own hash, then the
# places. Any line that is not what it should be, and all of it is worked out again.
var _wet: Dictionary = {}          # square -> its places, as _under_water gives them
var _wet_key := ""
var _wet_new := false              # something was worked out that the file does not have

## All that plain open country's height is made from: the map (its earthworks, lakes and roll among it),
## its corners and waters as the city worked them out, the code, and this run's switches. A square that a
## way or a block shapes hangs on more files than are cheap to read here, so it is never kept (_wet_of).
## (core/baked.gd's fed_part reads them all and takes some 350 ms: more than the keeping saves.)
func wet_key() -> String:
	var parts: Array = [Engine.get_version_info().get("string", ""), per_metre, hash(city.map) if not trust_kept else 0, hash(city.corner_h), hash(city._water_of), Baked.args_part()]
	for file in ["map_view", "square", "city_shape", "city", "earthworks", "land"]:
		parts.append(FileAccess.get_md5("res://core/%s.gd" % file))
	return str(parts).sha256_text()


func wet_path() -> String:
	return Baked.dir_of(city).path_join("map_water.bin")


func _wet_read(cut: Dictionary) -> void:
	_wet = {}
	_wet_new = false
	_wet_key = ""
	# (A run with switches of its own keeps nothing, unless it has a folder of its own too: --bake-dir.)
	if cut.is_empty() or not city.bake or not (Baked.args_part().is_empty() or Baked.tag != ""):
		return
	var began := Time.get_ticks_usec()
	_wet_key = wet_key()
	stats["key_ms"] = (Time.get_ticks_usec() - began) / 1000.0
	var f := FileAccess.open(wet_path(), FileAccess.READ)
	if f == null or f.get_length() > 16000000 or f.get_line() != _wet_key:
		return
	var sum := f.get_line()
	var bytes := f.get_buffer(f.get_length() - f.get_position())
	if Baked._sha(bytes) != sum:
		return
	var got = bytes_to_var(bytes)
	if got is Dictionary:
		_wet = got


func _wet_write() -> void:
	if not _wet_new or _wet_key == "":
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(Baked.dir_of(city)))
	var part := "%s.%d" % [wet_path(), OS.get_process_id()]      # (written aside and then put in place: two copies of the game may start at once)
	var f := FileAccess.open(part, FileAccess.WRITE)
	if f == null:
		return
	var bytes := var_to_bytes(_wet)
	f.store_line(_wet_key)
	f.store_line(Baked._sha(bytes))
	f.store_buffer(bytes)
	f.close()
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(part), ProjectSettings.globalize_path(wet_path())) != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(part))
	_wet_new = false


## A square's wet places, from the file when it has them.
func _wet_of(k: Vector2i, n: int) -> PackedByteArray:
	if city.cells.has(k) or (city.ways != null and city.ways.near.has(k)):
		return _under_water(k, n)
	stats["cut_plain"] = int(stats.get("cut_plain", 0)) + 1
	var kept = _wet.get(k)
	if kept is PackedByteArray and kept.size() == n * n:
		stats["cut_kept"] = int(stats.get("cut_kept", 0)) + 1
		return kept
	_wet[k] = _under_water(k, n)
	_wet_new = true
	return _wet[k]


## Which of a square's n x n places lie under its water, row by row: what city.height() says at the
## middle of each. Most need no asking. A cut's floor is one height; and where the earthworks leave
## open country as it is, the corners settle it, because the ground's roll never crosses the water
## (core/square.gd, _land_of: "never dig a pond"). A way, a lake's bank and a block are asked.
func _under_water(k: Vector2i, n: int) -> PackedByteArray:
	var cs: float = city.cell_size
	var water: float = city.water_of(k)
	var x0 := (k.x - 0.5) * cs
	var z0 := (k.y - 0.5) * cs
	var plan: Array = city.earth.plan(k)
	var shaped: bool = city.ways != null and city.ways.near.has(k)
	var land = city.cell_at(k)
	var open: bool = not city.cells.has(k) and not city._lake_banks.has(k) and (land == null or (land["block"].get("buildings", []) as Array).is_empty())
	var nw: float = city.corner_height(k)
	var ne: float = city.corner_height(k + Vector2i(1, 0))
	var sw: float = city.corner_height(k + Vector2i(0, 1))
	var se: float = city.corner_height(k + Vector2i(1, 1))
	var ramp := PackedFloat32Array()
	for i in n:
		ramp.append(Square._ramp_of(cs, (i + 0.5) / n * cs - cs * 0.5))
	var out := PackedByteArray()
	out.resize(n * n)
	for j in n:
		var z := z0 + (j + 0.5) / n * cs
		var west := lerpf(nw, sw, ramp[j])
		var east := lerpf(ne, se, ramp[j])
		for i in n:
			var x := x0 + (i + 0.5) / n * cs
			var y := NAN
			if not shaped:
				y = Earthworks.fast_at(plan, x, z)
				if is_inf(y):
					y = lerpf(west, east, ramp[i]) if open else NAN
			if is_nan(y):
				y = city.height(x, z)
			out[j * n + i] = 1 if y <= water else 0
	return out


const ROAD_ORDER := ["road", "track", "main_road", "motorway"]

## The kind a way is drawn as on the map: "motorway", "main_road", "road" or "track" (see above).
func road_kind(way: Dictionary) -> String:
	var kind := str(way.get("kind", ""))
	if kind == "motorway" or kind == "ramp":
		return "motorway"
	if kind == "dirt_track" or kind == "levee_trail":
		return "track"
	if int(way.get("rank", 1)) > 1 or kind == "avenue":
		return "main_road"
	return "road"


## The colour a kind of road is drawn in.
func road_colour(kind: String) -> Color:
	return Color(str(style.get(kind, style["road"])))


## A colour on square k, tinted towards its district's "map_color" (none: as it is).
func _tinted(c: Color, k: Vector2i) -> Color:
	var d = city.get("districts")
	if d == null:
		return c
	var id: String = d.of_square(k)
	if id == "":
		return c
	var tint := str((d.defs.get(id, {}) as Dictionary).get("map_color", ""))
	if tint == "":
		return c
	stats["district_squares"] = int(stats.get("district_squares", 0)) + 1
	return c.lerp(Color(tint), clampf(float(style["district_tint"]), 0.0, 1.0))


func _fill(x0: float, z0: float, x1: float, z1: float, c: Color) -> void:
	var a := Vector2i(floori((x0 - from.x) * per_metre), floori((z0 - from.y) * per_metre))
	var b := Vector2i(ceili((x1 - from.x) * per_metre), ceili((z1 - from.y) * per_metre))
	var r := Rect2i(a, b - a).intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	if r.size.x > 0 and r.size.y > 0:
		image.fill_rect(r, c)


# The same to the nearest dot and no wider, so that places side by side share none: a strip of water one
# place wide is neither painted over by the land beside it nor made wider than it is.
func _fill_near(x0: float, z0: float, x1: float, z1: float, c: Color) -> void:
	var a := Vector2i(roundi((x0 - from.x) * per_metre), roundi((z0 - from.y) * per_metre))
	var b := Vector2i(roundi((x1 - from.x) * per_metre), roundi((z1 - from.y) * per_metre))
	var r := Rect2i(a, b - a).intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	if r.size.x > 0 and r.size.y > 0:
		image.fill_rect(r, c)


# A line from one place to another, this wide each side of it.
func _stroke(a: Vector2, b: Vector2, half: float, c: Color) -> void:
	var steps := maxi(1, ceili(a.distance_to(b) / maxf(half, 0.5 / per_metre)))
	for n in steps + 1:
		var p := a.lerp(b, float(n) / steps)
		_fill(p.x - half, p.y - half, p.x + half, p.y + half, c)


## Where a place in the world is on the picture, in pixels.
func to_picture(x: float, z: float) -> Vector2:
	return (Vector2(x, z) - from) * per_metre


## The colour of the picture at a place in the world (for tests and for mods that want to know what is there).
func colour_at(x: float, z: float) -> Color:
	var p := Vector2i(to_picture(x, z))
	if p.x < 0 or p.y < 0 or p.x >= image.get_width() or p.y >= image.get_height():
		# Off the edge: the sea where the nearest edge is under water, the borderland where it is dry.
		var e := Vector2i(clampi(p.x, 0, image.get_width() - 1), clampi(p.y, 0, image.get_height() - 1))
		return Color(str(style["sea"])) if _is_sea(image.get_pixel(e.x, e.y)) else borderland()
	return image.get_pixel(p.x, p.y)


# --- off the picture's edge (the map's extent): the sea where the edge is in the water, borderland where it is dry ---
# The picture ends at the extent, and the world goes on past it as water off a lake's or a river's mouth and as
# country off the dry edges (core/city.gd's far ring), so the map says the same: blue only past an edge that is
# under water, a muted, paler country colour with a thin line at the playable edge past a dry one.
const EDGE_STEPS := 64         # how many stretches each edge is read in
var _edge_sea: Array = []      # [top, bottom, left, right]: for each stretch 1 where the picture's edge is sea (read from the picture, so the same on every machine)


func _is_sea(c: Color) -> bool:
	var sea := Color(str(style["sea"]))
	return absf(c.r - sea.r) + absf(c.g - sea.g) + absf(c.b - sea.b) < 0.03


## The colour off a dry edge: the country's own colour paled towards the paper and drained of most of its green.
func borderland() -> Color:
	var paper := Color(str(style["paper"]))
	var base := paper
	if city != null and city.has_country:
		base = Color(str(city.country.get("map_color", city.country.get("ground_color", city.map.get("lot_color", "#77736b")))))
	var c := base.lerp(paper, 0.75)
	c.s *= 0.45
	c.v *= 0.94
	return c


func _edges() -> Array:
	if _edge_sea.is_empty() and image != null:
		var w := image.get_width()
		var h := image.get_height()
		for side in 4:
			var line := PackedByteArray()
			line.resize(EDGE_STEPS)
			for n in EDGE_STEPS:
				var t := (n + 0.5) / EDGE_STEPS
				var px := clampi(int(t * w), 0, w - 1) if side < 2 else (0 if side == 2 else w - 1)
				var py := clampi(int(t * h), 0, h - 1) if side >= 2 else (0 if side == 0 else h - 1)
				line[n] = 1 if _is_sea(image.get_pixel(px, py)) else 0
			_edge_sea.append(line)
	return _edge_sea


## Everything of `bounds` outside `tex` (the picture's rectangle, in the same space): borderland, with the sea
## strips off the edges that are in water carried out to the bounds, and a thin line along the dry edges.
func _draw_outside(on: CanvasItem, bounds: Rect2, tex: Rect2, line_width: float) -> void:
	var edges := _edges()
	var sea := Color(str(style["sea"]))
	if edges.is_empty():
		on.draw_rect(bounds, sea)
		return
	on.draw_rect(bounds, borderland())
	var lo := tex.position
	var hi := tex.end
	var cell := Vector2(tex.size.x / EDGE_STEPS, tex.size.y / EDGE_STEPS)
	# (each strip runs a little over its neighbour's so no hairline shows between them; a corner is the end of the side next to it)
	for n in EDGE_STEPS:
		var a := lo.x + n * cell.x
		var b := lo.y + n * cell.y
		var top0 := n == 0
		var last := n == EDGE_STEPS - 1
		if edges[0][n] == 1:
			var x0 := bounds.position.x if top0 else a
			var x1 := bounds.end.x if last else a + cell.x + 0.5
			on.draw_rect(Rect2(x0, bounds.position.y, x1 - x0, lo.y - bounds.position.y), sea)
		if edges[1][n] == 1:
			var x0 := bounds.position.x if top0 else a
			var x1 := bounds.end.x if last else a + cell.x + 0.5
			on.draw_rect(Rect2(x0, hi.y, x1 - x0, bounds.end.y - hi.y), sea)
		if edges[2][n] == 1:
			var y0 := bounds.position.y if top0 else b
			var y1 := bounds.end.y if last else b + cell.y + 0.5
			on.draw_rect(Rect2(bounds.position.x, y0, lo.x - bounds.position.x, y1 - y0), sea)
		if edges[3][n] == 1:
			var y0 := bounds.position.y if top0 else b
			var y1 := bounds.end.y if last else b + cell.y + 0.5
			on.draw_rect(Rect2(hi.x, y0, bounds.end.x - hi.x, y1 - y0), sea)
	# The playable edge: a thin line only along the dry stretches.
	var edge_col := Color(0.30, 0.28, 0.24, 0.55)
	for n in EDGE_STEPS:
		var a := lo.x + n * cell.x
		var b := lo.y + n * cell.y
		if edges[0][n] == 0:
			on.draw_line(Vector2(a, lo.y), Vector2(a + cell.x, lo.y), edge_col, line_width)
		if edges[1][n] == 0:
			on.draw_line(Vector2(a, hi.y), Vector2(a + cell.x, hi.y), edge_col, line_width)
		if edges[2][n] == 0:
			on.draw_line(Vector2(lo.x, b), Vector2(lo.x, b + cell.y), edge_col, line_width)
		if edges[3][n] == 0:
			on.draw_line(Vector2(hi.x, b), Vector2(hi.x, b + cell.y), edge_col, line_width)


## The same on every machine if the picture is: its size, what went into it, and a fingerprint of every pixel.
func sync_line() -> String:
	var across: PackedVector3Array = city.route(Vector3(from.x, 0, from.y), Vector3(from.x + extent.x, 0, from.y + extent.y))
	return "%dx%d, %d blocks of land, %d of shore, %d streets, %d stretches of main road, %d buildings, fingerprint %d; the way by road from corner to corner has %d points and is %.1f m" % [
		image.get_width(), image.get_height(), stats["land"], stats["shore"], stats["roads"], stats["main_roads"], stats["buildings"], stats["print"], across.size(), length_of(across)]


## How long a line of points is, on the ground.
static func length_of(points: PackedVector3Array) -> float:
	var total := 0.0
	for i in range(1, points.size()):
		total += Vector2(points[i].x - points[i - 1].x, points[i].z - points[i - 1].z).length()
	return total


# --- marks and the waypoint ---

func set_mark(id: String, mark: Dictionary) -> void:
	marks[id] = mark


func clear_mark(id: String) -> void:
	marks.erase(id)


func set_waypoint(pos: Vector3) -> void:
	waypoint = pos
	_find_route()
	_show_beam()
	Hooks.emit("waypoint_set", {"pos": pos})


func clear_waypoint(reached: bool = false) -> void:
	if waypoint == null:
		return
	waypoint = null
	_find_route()
	_show_beam()
	Hooks.emit("waypoint_cleared", {"reached": reached})


## The column of light at the waypoint: there while there is a waypoint, the rule Waypoint
## beam is on and the map is allowed. It stands on the ground and is seen from far off.
func _show_beam() -> void:
	var conf: Dictionary = style.get("beam", {})
	var wanted: bool = waypoint != null and not conf.is_empty() and allowed() and bool(Rules.get_value("base:map_beam", true))
	if not wanted:
		if is_instance_valid(beam):
			beam.queue_free()
		beam = null
		return
	if not is_instance_valid(beam):
		beam = MeshInstance3D.new()
		beam.name = "WaypointBeam"
		var cm := CylinderMesh.new()
		cm.top_radius = float(conf.get("radius", 0.9))
		cm.bottom_radius = cm.top_radius
		cm.height = float(conf.get("height", 140.0))
		cm.radial_segments = 8
		cm.rings = 1
		cm.cap_top = false
		cm.cap_bottom = false
		beam.mesh = cm
		beam.material_override = Look.mat(Color(Color(str(conf.get("color", "#ff40bf"))), float(conf.get("alpha", 0.5))), {"unshaded": true, "snap": false})
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		main.add_child(beam)
	var foot: Vector3 = main.ground(Vector3(waypoint.x, 0.0, waypoint.z))
	beam.global_position = foot + Vector3.UP * (float(conf.get("height", 140.0)) * 0.5 - 1.0)


## Work out the way by road from the player to the waypoint (see city.route).
func _find_route() -> void:
	_route_wait = ROUTE_EVERY
	var me := _me()
	if waypoint == null or me.is_empty() or not bool(Rules.get_value("base:map_route", true)):
		route = PackedVector3Array()
		route_length = 0.0
		return
	var began := Time.get_ticks_usec()
	_route_from = me["at"]
	var drive = main.local_player().get("self_drive")
	var found: PackedVector3Array = drive.route_points() if drive != null and drive.target == waypoint else city.route(me["at"], waypoint)
	route = PackedVector3Array()
	if found.size() >= 2:
		route.append(me["at"])
		route.append_array(found)
		route.append(waypoint)
	route_length = length_of(route)
	stats["routes"] += 1
	stats["route_usec"] = maxi(int(stats["route_usec"]), Time.get_ticks_usec() - began)


func allowed() -> bool:
	return bool(Rules.get_value("base:map", true))


## Where the local player is (their car, if they are in one) and the way they face, on the ground.
func _me() -> Dictionary:
	var me: Node3D = main.local_player()
	if me == null:
		return {}
	var car = me.get("vehicle")
	if car != null and is_instance_valid(car) and car.is_inside_tree():
		return {"at": car.global_position, "way": Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized(), "id": me.peer_id}
	return {"at": me.global_position, "way": Vector2(-me.global_basis.z.x, -me.global_basis.z.z).normalized(), "id": me.peer_id}


## How fast the local player goes over the ground (their car or aircraft, if they are in one), in m/s.
## Over the ground only: a fall or a climb does not widen the map.
func my_speed() -> float:
	var me: Node3D = main.local_player()
	if me == null:
		return 0.0
	var v := Vector3.ZERO
	var car = me.get("vehicle")
	if car != null and is_instance_valid(car) and car.is_inside_tree():
		var lv = car.get("linear_velocity")
		if lv == null:
			lv = car.get("velocity")
		if lv is Vector3:
			v = lv
	else:
		v = me.velocity
	return Vector2(v.x, v.z).length()


## Metres across the corner map that this speed asks for: the base until "zoom_from", the
## widest from "zoom_full", and between them a smooth S (no corner where it starts or stops).
func mini_wanted(speed: float) -> float:
	var lo := float(mini_conf["zoom_from"])
	var hi := maxf(lo + 0.01, float(mini_conf["zoom_full"]))
	var widest := maxf(mini_base, float(mini_conf["widest"]))
	return lerpf(mini_base, widest, smoothstep(lo, hi, speed))


## The corner map's view, one frame on: it eases towards what the speed asks for, the same
## way out as back, so it never jumps.
func mini_step(speed: float, delta: float) -> float:
	var target := mini_wanted(speed)
	var ease_s := float(mini_conf["ease"])
	if ease_s <= 0.0:
		mini_shows = target
	else:
		mini_shows += (target - mini_shows) * (1.0 - exp(-delta / ease_s))
	return mini_shows


func _mark_at(pos: Vector3, mark: Dictionary) -> Dictionary:
	return {"pos": pos, "color": Color(str(mark["color"])) if mark.get("color") is String else mark.get("color", Color.WHITE),
		"shape": str(mark.get("shape", "dot")), "size": float(mark.get("size", 4.0)), "edge": bool(mark.get("edge", false))}


## Everything to mark just now: [{pos, color, shape, size, edge}], the waypoint and other players included.
func _marks_now(own_id: int) -> Array:
	var out: Array = []
	for id in marks.keys():
		var mark: Dictionary = marks[id]
		var pos = mark.get("pos")
		if mark.has("node"):
			var node = mark["node"]
			if not is_instance_valid(node):
				marks.erase(id)                # what it followed is gone
				continue
			if not node.is_inside_tree():
				continue                       # put away with its block
			pos = node.global_position
		if pos is Vector3:
			out.append(_mark_at(pos, mark))
	# Things whose own files put them on the map (patrol cars, while this player is wanted).
	var wanted_now: bool = int(Net.shared.get("heat", {}).get(own_id, 0)) > 0
	for node in get_tree().get_nodes_in_group("map_marked"):
		if not node.is_inside_tree() or node.get("wrecked") == true or node.get("dead") == true:
			continue
		var own: Dictionary = node.get_meta("map_mark", {})
		if str(own.get("when", "always")) == "wanted" and not wanted_now:
			continue
		out.append(_mark_at(node.global_position, own))
	# The car this player last drove, once they are out of it.
	var me: Node3D = main.local_player()
	var driving = me.get("vehicle") if me != null else null
	if driving != null and is_instance_valid(driving):
		last_car = driving
	var here: bool = is_instance_valid(last_car) and last_car.is_inside_tree()
	if here:
		var made_from: Dictionary = last_car.get_meta("data", {})
		_last_car_at = last_car.global_position
		_last_car_id = str(made_from.get("id", ""))
		_last_car_kept = not bool(made_from.get("transient", false)) and last_car.get("wrecked") != true
	elif _last_car_kept:
		# Put away with its block. It will be made again where it stood: find it when it is.
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.is_inside_tree() and v.global_position.distance_to(_last_car_at) < 3.0 and str(v.get_meta("data", {}).get("id", "")) == _last_car_id:
				last_car = v
				here = true
				break
		# Back where it stood, and after a good while it has not come out with its block: it is gone.
		if here or me == null or me.global_position.distance_to(_last_car_at) > 30.0:
			_last_car_near_at = 0
		elif _last_car_near_at == 0:
			_last_car_near_at = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - _last_car_near_at > 8000:
			_last_car_kept = false
	if (driving == null or not is_instance_valid(driving)) and not style.get("last_car", {}).is_empty():
		if here:
			if last_car.get("wrecked") != true and int(last_car.get("driver_id")) == 0:      # (and nobody else has taken it)
				out.append(_mark_at(_last_car_at, style["last_car"]))
		elif _last_car_kept:
			out.append(_mark_at(_last_car_at, style["last_car"]))
	if bool(Rules.get_value("base:map_players", true)):
		for p in main.players.get_children():
			if p.peer_id == own_id or not p.is_inside_tree():
				continue
			out.append({"pos": p.global_position, "color": Color.from_hsv(fmod(float(p.peer_id) * 0.61803, 1.0), 0.65, 0.9), "shape": "dot", "size": 4.0, "edge": false})
	if waypoint != null:
		out.append({"pos": waypoint, "color": Color(1.0, 0.25, 0.75), "shape": "diamond", "size": 6.0, "edge": true})
	return out


func _process(delta: float) -> void:
	if main == null or not main.get("in_game"):
		return
	var on := allowed()
	if not frozen_view:
		mini_step(my_speed(), delta)
	if waypoint != null or not route.is_empty():
		_route_wait -= delta
		if _route_wait <= 0.0:
			# Again only if something has changed: the rule, or the player has moved on.
			var wanted: bool = waypoint != null and bool(Rules.get_value("base:map_route", true))
			var now := _me()
			if wanted != (not route.is_empty()) or (wanted and not now.is_empty() and now["at"].distance_to(_route_from) > 4.0):
				_find_route()
			else:
				_route_wait = ROUTE_EVERY
	if not on and is_open():
		close()
		main.call("_set_ui_open", false)
	if is_instance_valid(beam):
		# From far off the column is drawn wider, so it does not thin away to nothing.
		var view := get_viewport().get_camera_3d()
		if view != null:
			var conf: Dictionary = style.get("beam", {})
			var off := Vector2(view.global_position.x - beam.global_position.x, view.global_position.z - beam.global_position.z).length()
			var wide := maxf(1.0, off * float(conf.get("far_width", 0.012)) / maxf(0.05, float(conf.get("radius", 0.9))))
			beam.scale = Vector3(wide, 1.0, wide)
	if (waypoint != null) != is_instance_valid(beam) or (is_instance_valid(beam) and not (on and bool(Rules.get_value("base:map_beam", true)))):
		_show_beam()                   # a rule changed under it
	if waypoint != null:
		var me := _me()
		# Passing a pin on another leg of a route must not cancel the trip.
		# The driver clears it after braking on the destination road.
		if not me.is_empty() and main.local_player().get("self_drive") == null and Vector2(me["at"].x - waypoint.x, me["at"].z - waypoint.z).length() < ARRIVE:
			clear_waypoint(true)
			main.toast("You have arrived")
	if DisplayServer.get_name() == "headless":
		return
	mini.visible = on and not (main.help != null and main.help.visible)      # the list of every control takes the screen (core/help_view.gd)
	if on:
		mini.queue_redraw()
	if full.visible:
		pad_step(Input.get_vector("move_left", "move_right", "move_fwd", "move_back"),
			Input.get_action_strength("fire") - Input.get_action_strength("aim"), delta)
		# Redrawn when the view, the waypoint or the way to it changes, and otherwise a few times a second
		# for the marks that move (item 462: redrawn every frame, it cost what a whole draw costs, each frame).
		var seen := [_middle, _zoom, sheet.size, waypoint, route.size(), route_length, Controls.pad]
		_sheet_wait -= delta
		if seen != _sheet_seen or _sheet_wait <= 0.0:
			_sheet_seen = seen
			_sheet_wait = SHEET_LIVE
			sheet.queue_redraw()


## A pad (or W A S D) on the whole map: stick moves it, zoom > 0 closer, < 0 further.
func pad_step(stick: Vector2, zoom: float, delta: float) -> void:
	if not is_open() or (stick.length() < 0.05 and absf(zoom) < 0.05):
		return
	_middle += stick * PAD_PAN * delta * sheet.size.x / _scale()
	_zoom = clampf(_zoom * exp(zoom * PAD_ZOOM * delta), 1.0, ZOOM_MOST)
	if _zoom <= 1.0 and absf(zoom) >= 0.05:
		_middle = from + extent * 0.5
	_keep_in()


func _unhandled_input(event: InputEvent) -> void:
	if not is_open() or event.is_echo():
		return
	if event is InputEventJoypadButton and event.is_action_pressed("ui_accept"):
		click(sheet.size * 0.5)              # the waypoint under the cross (or none, on it)
		get_viewport().set_input_as_handled()
	elif event is InputEventJoypadButton and event.is_action_pressed("use"):
		teleport_at(sheet.size * 0.5)
		get_viewport().set_input_as_handled()


# --- the corner map: the town turns, the way you look is up ---

func _draw_mini() -> void:
	var size := mini.size
	var me := _me()
	if me.is_empty() or texture == null:
		mini.draw_rect(Rect2(Vector2.ZERO, size), Color(str(style["sea"])))
		return
	var at := Vector2(me["at"].x, me["at"].z)
	var turn := 0.0
	var cam := mini.get_viewport().get_camera_3d()
	if cam:
		turn = atan2(cam.global_basis.z.x, cam.global_basis.z.z)
	var s := size.x / mini_shows
	var c := size * 0.5
	mini.draw_set_transform(c, turn, Vector2(s, s))
	var reach := size.length() / s       # (far enough, in metres, to cover the corner map's whole square turned any way)
	_draw_outside(mini, Rect2(Vector2(-reach, -reach), Vector2(reach, reach) * 2.0), Rect2(from - at, extent), 1.5 / s)
	mini.draw_texture_rect(texture, Rect2(from - at, extent), false)
	mini.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if route.size() >= 2:
		var line := PackedVector2Array()
		line.append(c)                       # (from where the player is now, not where they were when it was worked out)
		for i in range(1, route.size()):
			line.append(c + ((Vector2(route[i].x, route[i].z) - at) * s).rotated(turn))
		mini.draw_polyline(line, ROUTE_COLOUR, 3.0, true)
	# North, on the rim (under the marks: a mark kept on the rim due north must not be hidden by it).
	var north := _to_rim(c, c + Vector2(0, -1).rotated(turn) * size.x, Rect2(Vector2(9, 9), size - Vector2(18, 18)))
	mini.draw_circle(north, 7.0, Color(0.08, 0.08, 0.1, 0.85))
	mini.draw_string(_font, north + Vector2(-4.0, 4.0), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color.WHITE)
	var inside := Rect2(Vector2(5, 5), size - Vector2(10, 10))
	for mark in _marks_now(int(me["id"])):
		var p: Vector2 = c + ((Vector2(mark["pos"].x, mark["pos"].z) - at) * s).rotated(turn)
		if not inside.has_point(p):
			if not mark["edge"]:
				continue
			p = _to_rim(c, p, inside)
		_draw_mark(mini, p, mark)
	_draw_arrow(mini, c, me["way"].rotated(turn))
	if waypoint != null:
		var far := route_length if route.size() >= 2 else Vector2(me["at"].x - waypoint.x, me["at"].z - waypoint.z).length()
		mini.draw_rect(Rect2(0, size.y - 17, size.x, 17), Color(0.05, 0.05, 0.07, 0.7))
		mini.draw_string(_font, Vector2(0, size.y - 4), "%d m" % int(far), HORIZONTAL_ALIGNMENT_CENTER, size.x, 12, Color(1.0, 0.55, 0.85))
	mini.draw_rect(Rect2(Vector2.ONE, size - Vector2(2, 2)), Color(0.8, 0.87, 0.95, 0.8), false, 1.5)


## The point where the line from c to p leaves a rectangle.
func _to_rim(c: Vector2, p: Vector2, r: Rect2) -> Vector2:
	var d := p - c
	var t := 1.0
	if absf(d.x) > 0.001:
		t = minf(t, ((r.end.x if d.x > 0.0 else r.position.x) - c.x) / d.x)
	if absf(d.y) > 0.001:
		t = minf(t, ((r.end.y if d.y > 0.0 else r.position.y) - c.y) / d.y)
	return c + d * maxf(t, 0.0)


func _draw_mark(on: Control, p: Vector2, mark: Dictionary) -> void:
	var r: float = mark["size"]
	var dark := Color(0.05, 0.05, 0.07)
	match str(mark["shape"]):
		"square":
			on.draw_rect(Rect2(p - Vector2(r + 1, r + 1), Vector2(r + 1, r + 1) * 2.0), dark)
			on.draw_rect(Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0), mark["color"])
		"diamond":
			for grow in [1.6, 0.0]:
				var q: float = r + grow
				on.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -q), p + Vector2(q, 0), p + Vector2(0, q), p + Vector2(-q, 0)]), dark if grow > 0.0 else mark["color"])
		_:
			on.draw_circle(p, r + 1.2, dark)
			on.draw_circle(p, r, mark["color"])


## The local player: an arrow pointing the way they face.
## Three layers so that it reads on any ground: a dark edge, a white edge, and a fill no
## other mark uses. On the whole map it is larger and has a ring round it (big).
const ARROW_FILL := Color(1.0, 0.82, 0.1)
func _draw_arrow(on: Control, p: Vector2, way: Vector2, big: bool = false) -> void:
	if way.length() < 0.5:
		way = Vector2(0, -1)
	var side := Vector2(-way.y, way.x)
	var k := 1.5 if big else 1.15
	if big:
		on.draw_arc(p, 19.0, 0.0, TAU, 40, Color(0.05, 0.05, 0.07), 5.0, true)
		on.draw_arc(p, 19.0, 0.0, TAU, 40, Color.WHITE, 2.0, true)
	for layer in [[3.6, Color(0.05, 0.05, 0.07)], [1.8, Color.WHITE], [0.0, ARROW_FILL]]:
		var grow: float = layer[0]
		var pts := PackedVector2Array([p + way * (8.0 * k + grow * 1.4), p - way * (5.0 * k + grow) + side * (5.5 * k + grow), p - way * (2.0 * k + grow * 0.4), p - way * (5.0 * k + grow) - side * (5.5 * k + grow)])
		on.draw_colored_polygon(pts, layer[1])


# --- the whole map: north is up ---

func is_open() -> bool:
	return full != null and full.visible


func open() -> void:
	if not allowed() or is_open():
		return
	_zoom = 1.0
	_middle = from + extent * 0.5
	_press_at = null
	full.show()
	full.queue_redraw()
	_sheet_seen = []
	_show_card(false)


func close() -> void:
	if full:
		full.hide()
		_show_card(true)


## The version and mode card (top left) would show through behind the map's title, and the bottom
## row's prompts behind its help line. By their alpha, so the list of every control, which hides and
## shows the same parts (core/help_view.gd), is not crossed.
func _show_card(on: bool) -> void:
	for part: CanvasItem in [main.status_panel, main.bottom]:
		if part != null and not (card_left and not on):
			part.modulate.a = 1.0 if on else 0.0


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


## How many pixels of the screen a metre takes on the whole map.
func _scale() -> float:
	return minf(sheet.size.x / extent.x, sheet.size.y / extent.y) * _zoom


## Where a place in the world is on the whole map, and the other way round.
func to_sheet(x: float, z: float) -> Vector2:
	return sheet.size * 0.5 + (Vector2(x, z) - _middle) * _scale()


func from_sheet(p: Vector2) -> Vector2:
	return _middle + (p - sheet.size * 0.5) / _scale()


func _keep_in() -> void:
	_middle = _middle.clamp(from, from + extent)


## The line at the foot of the whole map that says what the buttons do.
func help_text() -> String:
	var cheat := bool(Rules.get_value("base:teleport", false))
	if Controls.pad:
		return Controls.plain("{ls}: move the map    {rt} {lt}: closer, further    {a}: a waypoint at the cross (again on it: clear it)    %s{back} or {b}: back to the game" % ("{y}: teleport (cheat)    " if cheat else ""))
	return "Left mouse: set a waypoint and walk or drive there (again on it, or right mouse: clear it)    %sWheel: closer or further    Drag: move the map    M or Esc: back to the game" % ("Middle mouse: teleport (cheat)    " if cheat else "")


## Where that line is drawn on a screen of this size: it goes onto a second line rather than off the edge.
func help_box(screen: Vector2) -> Rect2:
	var wide := -1.0 if help_one_line else screen.x - 80.0
	var took := _font.get_multiline_string_size(help_text(), HORIZONTAL_ALIGNMENT_LEFT, wide, 13)
	return Rect2(Vector2(40.0, screen.y - 8.0 - took.y), took)


func _draw_full() -> void:
	full.draw_rect(Rect2(Vector2.ZERO, full.size), Color(0.03, 0.04, 0.06, 0.82))
	full.draw_string(_font, Vector2(40, 32), str(city.map.get("name", "MAP")).to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color.WHITE)
	var box := help_box(full.size)
	full.draw_multiline_string(_font, box.position + Vector2(0.0, _font.get_ascent(13)), help_text(), HORIZONTAL_ALIGNMENT_LEFT, -1.0 if help_one_line else full.size.x - 80.0, 13, -1, Color(0.85, 0.85, 0.85))
	var foot := box.position.y - 8.0 - full.size.y      # (the sheet ends over the help, one line or two)
	if not is_equal_approx(sheet.offset_bottom, foot):
		sheet.set_deferred("offset_bottom", foot)


func _draw_sheet() -> void:
	if texture == null:
		sheet.draw_rect(Rect2(Vector2.ZERO, sheet.size), Color(str(style["sea"])))
		return
	var s := _scale()
	_draw_outside(sheet, Rect2(Vector2.ZERO, sheet.size), Rect2(to_sheet(from.x, from.y), extent * s), 1.5)
	sheet.draw_texture_rect(texture, Rect2(to_sheet(from.x, from.y), extent * s), false)
	var me := _me()
	if route.size() >= 2:
		var line := PackedVector2Array()
		for p in route:
			line.append(to_sheet(p.x, p.z))
		sheet.draw_polyline(line, ROUTE_COLOUR, 3.0, true)
	var inside := Rect2(Vector2.ZERO, sheet.size)
	_draw_overlay(inside)                  # the lines and their stations, the earthworks' rims, the places, the homes taken, and every label (below)
	for mark in _marks_now(int(me.get("id", 0))):
		var p := to_sheet(mark["pos"].x, mark["pos"].z)
		if inside.has_point(p):
			_draw_mark(sheet, p, mark)
	if not me.is_empty():
		var p := to_sheet(me["at"].x, me["at"].z)
		if inside.has_point(p):
			_draw_arrow(sheet, p, me["way"], true)
		if waypoint != null:
			var far := route_length if route.size() >= 2 else Vector2(me["at"].x - waypoint.x, me["at"].z - waypoint.z).length()
			var tag := to_sheet(waypoint.x, waypoint.z) + Vector2(10, 4)
			sheet.draw_rect(Rect2(tag + Vector2(-3, -13), Vector2(_font.get_string_size("%d m" % int(far), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 6, 17)), Color(0.05, 0.05, 0.07, 0.7))
			sheet.draw_string(_font, tag, "%d m" % int(far), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color.WHITE)
	# A scale bar: a round number of metres about a sixth of the sheet wide.
	var metres := 50.0
	for step in [100.0, 200.0, 500.0, 1000.0, 2000.0, 5000.0]:
		if step * s < sheet.size.x / 5.0:
			metres = step
	var bar := Vector2(14, sheet.size.y - 14)
	sheet.draw_rect(Rect2(bar + Vector2(-6, -22), Vector2(metres * s + 12, 30)), Color(0.05, 0.05, 0.07, 0.6))
	sheet.draw_line(bar, bar + Vector2(metres * s, 0), Color.WHITE, 2.0)
	sheet.draw_string(_font, bar + Vector2(0, -7), "%d m" % int(metres), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
	sheet.draw_string(_font, Vector2(sheet.size.x - 22, 22), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color.WHITE)
	if Controls.pad:                      # the cross a pad's A and Y act on
		var c := sheet.size * 0.5
		for d in [Vector2(1, 0), Vector2(0, 1)]:
			sheet.draw_line(c - d * 12.0, c + d * 12.0, Color(0.05, 0.05, 0.07, 0.8), 4.0)
			sheet.draw_line(c - d * 12.0, c + d * 12.0, Color.WHITE, 2.0)
	sheet.draw_line(Vector2(sheet.size.x - 17, 44), Vector2(sheet.size.x - 17, 27), Color.WHITE, 2.0)


# --- what the big map draws over the picture: the lines, the earthworks' rims, the homes taken ---
# Each is read from the records the game itself reads (core/lines.gd's list, core/earthworks.gd's
# list, core/home.gd's places), so a mod's line, pit or home is on the map with no code. The
# lines and rims never change in a game, so they are worked out once; the homes at every draw.

var leave_out_bus := false     # tools/busdoor.gd --busdoor-break=map: the bus routes are not on the map (BUSDOOR must FAIL)
var leave_out_line := ""       # tools/mapmarks.gd --mapmarks-break=line: this line is dropped (MAPMARKS must FAIL)
var all_open := false          # --mapmarks-break=symbol: every station drawn as open (MAPMARKS must FAIL)
var corners_alone := false      # tools/mapmarks.gd --mapmarks-break=corners: a square an earthwork reaches into is painted from its corners, as before (MAPMARKS must FAIL "water")
var trust_kept := false        # --mapmarks-break=kept: the kept wet places are believed though the map has changed (MAPMARKS must FAIL "water, kept")
var help_one_line := false     # --mapmarks-break=help: the help stays one line, off the right edge (MAPMARKS must FAIL "help")
var all_rims := false          # --mapmarks-break=rims: every earthwork's rim is drawn, grading's too (MAPMARKS must FAIL "rims")
var card_left := false         # --mapmarks-break=card: the version card stays up behind the map (MAPMARKS must FAIL "card")
var lay_as_they_come := false  # tools/mapshots.gd --mapshots-break=overlap: every label where it first wants to be (MAPSHOTS must FAIL)
const BUS_STOP_R := 4.5        # a bus stop's sign on the big map, pixels from its middle to its rim
const PLACE_R := 6.0           # a place's symbol on the big map, pixels from its middle to its rim
var _lines_cache = null
var _rims_cache = null


## Every line on the map: [{name, title, color, points (world x, z), under (a bool for each stretch
## between two places: under the land, drawn faded), symbol (px, the kind's "map_station"),
## stations: [{name, title, x, z, under (the station's place is in an "under" span)}]}].
func map_lines() -> Array:
	if _lines_cache != null:
		return _lines_cache
	var out: Array = []
	var ways = city.get("ways")
	var lines = ways.get("lines") if ways != null else null
	if lines != null:
		for name: String in lines.list:
			if name == leave_out_line:
				continue
			var line: Dictionary = lines.list[name]
			var pts := PackedVector2Array()
			for p: Vector3 in line["run"]:
				pts.append(Vector2(p.x, p.z))
			var under: Array = []
			under.resize(maxi(0, pts.size() - 1))
			under.fill(false)
			for span: Array in line["lie"]:
				for n in range(int(span[1]), int(span[2])):
					under[n] = span[0] == "under"
			var stations: Array = []
			for st: Dictionary in line["stations"]:
				var n := int(st["at"])
				var at: Vector3 = line["run"][n]
				var below := false
				for span: Array in line["lie"]:
					if span[0] == "under" and n >= int(span[1]) and n <= int(span[2]):
						below = true
				if all_open:
					below = false
				stations.append({"name": st["name"], "title": st["title"], "x": at.x, "z": at.z, "under": below})
			out.append({"name": name, "title": line["title"], "color": Color(str(line.get("color", "#2f6fd0"))),
				"points": pts, "under": under, "stations": stations,
				"symbol": float((line.get("form", {}) as Dictionary).get("map_station", 7.0))})
	_lines_cache = out
	return out


## Every bus route on the map: [{id, title, color, points (world x, z, closed), stops: [{title, x, z}]}]
## (the bus service's own list, mods/base/scripts/buses.gd map_routes(); [] with no service).
func map_bus_routes() -> Array:
	var service: Node = Hooks.get_node_or_null("base_buses")
	if leave_out_bus or service == null or not service.has_method("map_routes"):
		return []
	return service.map_routes(city)


## The rim of every earthwork a player sees as a pit: its first level's line, closed: [{name, color, points (world x, z)}].
## Grading (kind "works") has no edge in the world, and a fill or a set level has no cut face: they get no line
## (the lake and the gorge were outlined round nothing). Read from the earthwork's data, never from a list of names.
func map_rims() -> Array:
	if _rims_cache != null:
		return _rims_cache
	var out: Array = []
	var earth = city.get("earth")
	if earth != null:
		var kinds: Dictionary = {}
		var recs = main.get("map")
		if recs is Dictionary:
			for r in recs.get("earthworks", []):
				kinds[str(r.get("name", ""))] = str(r.get("kind", ""))
		for e: Dictionary in earth.list:
			if not all_rims and (str(kinds.get(e["name"], "")) == "works" or int(e["levels"][0]["how"]) != Earthworks.HOWS["cut"]):
				continue
			var line: PackedVector2Array = e["levels"][0]["line"]
			var pts := line.duplicate()
			pts.append(line[0])
			var c := str(e.get("face_color", ""))
			out.append({"name": e["name"], "color": Color(c if c != "" else "#6e5f49").darkened(0.25), "points": pts})
	_rims_cache = out
	return out


## Every home a player holds: [{id, x, z, mine}] (core/home.gd; a FREE place is left off).
func map_homes() -> Array:
	var out: Array = []
	var homes = main.get("homes")
	if homes == null:
		return out
	var me := multiplayer.get_unique_id()
	for pid: String in homes.places:
		var state: int = homes.state_of(pid)
		if state == homes.FREE:
			continue
		var node = homes.places[pid].get("node")
		if node == null or not is_instance_valid(node):
			continue
		var at: Vector3 = node.global_position if node.is_inside_tree() else node.position
		out.append({"id": pid, "x": at.x, "z": at.z, "mine": state == me})
	return out


func _draw_overlay(inside: Rect2) -> void:
	var dark := Color(0.05, 0.05, 0.07, 0.8)
	var buses := map_bus_routes()           # asked once a draw (item 462)
	for rim: Dictionary in map_rims():
		var pts := PackedVector2Array()
		for p: Vector2 in rim["points"]:
			pts.append(to_sheet(p.x, p.y))
		sheet.draw_polyline(pts, dark, 3.5, true)
		sheet.draw_polyline(pts, rim["color"], 2.0, true)
	for line: Dictionary in map_lines():
		var pts: PackedVector2Array = line["points"]
		var on := PackedVector2Array()
		for p in pts:
			on.append(to_sheet(p.x, p.y))
		sheet.draw_polyline(on, dark, 6.0, true)
		var c: Color = line["color"]
		var faded := c.lerp(Color(0.85, 0.85, 0.85), 0.45)
		for n in on.size() - 1:
			sheet.draw_line(on[n], on[n + 1], faded if line["under"][n] else c, 3.5, true)
	for route: Dictionary in buses:
		var on := PackedVector2Array()
		for p: Vector2 in route["points"]:
			on.append(to_sheet(p.x, p.y))
		if on.size() >= 2:
			sheet.draw_polyline(on, dark, 4.5, true)
			for n in on.size() - 1:
				sheet.draw_dashed_line(on[n], on[n + 1], route["color"].lightened(0.25), 2.5, 7.0, true)
	for line: Dictionary in map_lines():
		for st: Dictionary in line["stations"]:
			var at := to_sheet(st["x"], st["z"])
			if inside.has_point(at):
				_draw_station(at, line["symbol"], line["color"], st["under"], dark)
	for route: Dictionary in buses:
		for st: Dictionary in route["stops"]:
			var at := to_sheet(st["x"], st["z"])
			if inside.has_point(at):
				sheet.draw_circle(at, BUS_STOP_R + 2.0, dark)
				sheet.draw_circle(at, BUS_STOP_R + 1.0, Color.WHITE)
				sheet.draw_circle(at, BUS_STOP_R, route["color"])
				sheet.draw_rect(Rect2(at + Vector2(-BUS_STOP_R * 0.45, -BUS_STOP_R * 0.35), Vector2(BUS_STOP_R * 0.9, BUS_STOP_R * 0.55)), Color.WHITE)
	for p: Dictionary in map_places():
		var at := to_sheet(p["x"], p["z"])
		if inside.has_point(at):
			_draw_place(at, p["kind"], dark)
	for h: Dictionary in map_homes():
		var at := to_sheet(h["x"], h["z"])
		if inside.has_point(at):
			var c := Color(0.35, 0.9, 0.45) if h["mine"] else Color(0.95, 0.75, 0.3)
			var roof := PackedVector2Array([at + Vector2(-6, -1), at + Vector2(0, -7), at + Vector2(6, -1)])
			var body := Rect2(at + Vector2(-4, -1), Vector2(8, 6))
			sheet.draw_rect(body.grow(1.2), dark)
			sheet.draw_colored_polygon(PackedVector2Array([at + Vector2(-7.5, -0.4), at + Vector2(0, -8.6), at + Vector2(7.5, -0.4)]), dark)
			sheet.draw_rect(body, c)
			sheet.draw_colored_polygon(roof, c)
	if _zoom >= FREE_HOMES_FROM:            # a home nobody holds: a pale outline, once the map is close enough to want one
		for h: Dictionary in map_free_homes():
			var at := to_sheet(h["x"], h["z"])
			if inside.has_point(at):
				var house := PackedVector2Array([at + Vector2(-4, 5), at + Vector2(-4, -1), at + Vector2(0, -5), at + Vector2(4, -1), at + Vector2(4, 5), at + Vector2(-4, 5)])
				sheet.draw_polyline(house, dark, 3.5, true)
				sheet.draw_polyline(house, Color(0.92, 0.92, 0.88), 1.6, true)
	for b: Dictionary in label_boxes(buses):
		var r: Rect2 = b["rect"]
		var base := r.position + Vector2(0, _font.get_ascent(b["size"]))
		sheet.draw_string_outline(_font, base, b["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, b["size"], 4 if b["size"] > 13 else 3, dark)
		sheet.draw_string(_font, base, b["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, b["size"], b["color"])


const FREE_HOMES_FROM := 2.0   # the big map shows the homes nobody holds from this zoom in

## Every home nobody holds yet: [{id, x, z}] (core/home.gd's FREE places).
func map_free_homes() -> Array:
	var out: Array = []
	var homes = main.get("homes")
	if homes == null:
		return out
	for pid: String in homes.places:
		if homes.state_of(pid) != homes.FREE:
			continue
		var node = homes.places[pid].get("node")
		if node == null or not is_instance_valid(node):
			continue
		var at: Vector3 = node.global_position if node.is_inside_tree() else node.position
		out.append({"id": pid, "x": at.x, "z": at.z})
	return out


## The places the map file names ("map_view": {"places"}): [{name, x, z, kind}].
func map_places() -> Array:
	var out: Array = []
	for p in style.get("places", []):
		if p is Dictionary and p.get("at") is Array and (p["at"] as Array).size() >= 2:
			out.append({"name": str(p.get("name", "")), "x": float(p["at"][0]), "z": float(p["at"][1]), "kind": str(p.get("kind", ""))})
	return out


## Where each label of the big map goes in the view just now: [{text, rect (on the sheet), size, color}].
## The districts' names first, on their middles or as near as there is room; then each place's and
## station's name beside its mark (right, left, above, below: the first with room). A label covers no
## other, nor a mark not its own; one with no room is left off. A district's name never is: it covers
## a mark before another name, and takes its middle only when there is room nowhere.
func label_boxes(buses = null) -> Array:
	var inside := Rect2(Vector2.ZERO, sheet.size)
	var marks_at: Array = []          # the marks' squares: a name keeps off them
	var wanted: Array = []            # [text, point, gap from the point to the label, font size, colour, a district's]
	if main.get("lore") != null:
		for l in main.lore.labels():
			wanted.append([l["name"], to_sheet(l["x"], l["z"]), 0.0, 15, Color(1.0, 0.95, 0.8), true])
	for p: Dictionary in map_places():
		var at := to_sheet(p["x"], p["z"])
		marks_at.append(Rect2(at - Vector2.ONE * (PLACE_R + 2.0), Vector2.ONE * (PLACE_R + 2.0) * 2.0))
		wanted.append([p["name"], at, PLACE_R + 4.0, 13, Color(1.0, 0.88, 0.7), false])
	for line: Dictionary in map_lines():
		var r: float = line["symbol"]
		for st: Dictionary in line["stations"]:
			var at := to_sheet(st["x"], st["z"])
			marks_at.append(Rect2(at - Vector2.ONE * (r + 2.0), Vector2.ONE * (r + 2.0) * 2.0))
			wanted.append([st["title"], at, r + 4.0, 13, Color(0.85, 0.92, 1.0), false])
	for route: Dictionary in (buses if buses != null else map_bus_routes()):
		for st: Dictionary in route["stops"]:
			var at := to_sheet(st["x"], st["z"])
			marks_at.append(Rect2(at - Vector2.ONE * (BUS_STOP_R + 2.0), Vector2.ONE * (BUS_STOP_R + 2.0) * 2.0))
			wanted.append([st["title"], at, BUS_STOP_R + 4.0, 12, Color(0.8, 0.9, 1.0), false])
	var out: Array = []
	for w: Array in wanted:
		var at: Vector2 = w[1]
		if not inside.has_point(at):
			continue
		var sz := _font.get_string_size(w[0], HORIZONTAL_ALIGNMENT_LEFT, -1, w[3])
		var g: float = w[2]
		var tries: Array = _district_tries(sz) if w[5] \
			else [Vector2(g, -sz.y * 0.5), Vector2(-g - sz.x, -sz.y * 0.5), Vector2(-sz.x * 0.5, -g - sz.y), Vector2(-sz.x * 0.5, g)]
		var placed = null
		for t: Vector2 in tries:
			var box := Rect2(at + t, sz)
			if lay_as_they_come:
				placed = box
				break
			if not inside.encloses(box) or out.any(func(o): return (o["rect"] as Rect2).intersects(box)):
				continue
			if marks_at.any(func(m): return (m as Rect2).intersects(box)):
				continue
			placed = box
			break
		if placed == null and w[5]:                # a district's name is never left off: over a mark before over a name
			for t: Vector2 in tries:
				var box := Rect2(at + t, sz)
				if inside.encloses(box) and not out.any(func(o): return (o["rect"] as Rect2).intersects(box)):
					placed = box
					break
			if placed == null:
				placed = Rect2(at + tries[0], sz)
		if placed != null:
			out.append({"text": w[0], "rect": placed, "size": w[3], "color": w[4]})
	return out


## Where a district's name may go, from its middle: there first, then ever further off, so that
## crowded names spread apart.
func _district_tries(sz: Vector2) -> Array:
	var step := Vector2(sz.x * 0.25, sz.y)
	var offs: Array = []
	for ix in range(-4, 5):
		for iy in range(-4, 5):
			offs.append(Vector2(ix, iy) * step)
	offs.sort_custom(func(a: Vector2, b: Vector2): return a.length_squared() < b.length_squared())
	return offs.map(func(o: Vector2): return o - sz * 0.5)


## A place's symbol on the big map: the mill a wheel, a pit a ring round a hollow, anything else a dot.
func _draw_place(at: Vector2, kind: String, dark: Color) -> void:
	var r := PLACE_R
	match kind:
		"mill":
			sheet.draw_circle(at, r + 2.0, dark)
			sheet.draw_circle(at, r + 1.0, Color.WHITE)
			sheet.draw_circle(at, r, Color(0.55, 0.36, 0.18))
			for n in 4:
				var d := Vector2.RIGHT.rotated(PI * 0.25 * n) * (r - 1.0)
				sheet.draw_line(at - d, at + d, Color.WHITE, 1.4, true)
		"pit":
			sheet.draw_circle(at, r + 2.0, dark)
			sheet.draw_circle(at, r + 1.0, Color.WHITE)
			sheet.draw_circle(at, r, Color(0.45, 0.39, 0.3))
			sheet.draw_colored_polygon(PackedVector2Array([at + Vector2(-r * 0.6, -r * 0.3), at + Vector2(r * 0.6, -r * 0.3), at + Vector2(0, r * 0.55)]), Color.WHITE)
		_:
			sheet.draw_circle(at, r * 0.6 + 1.5, dark)
			sheet.draw_circle(at, r * 0.6, Color.WHITE)


## A station's symbol on the big map, r pixels from its middle to a side: a tile in the line's
## colour, edged white and then dark, two white rails across it; under the land, an arch over them.
func _draw_station(at: Vector2, r: float, c: Color, below: bool, dark: Color) -> void:
	var tile := Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0)
	sheet.draw_rect(tile.grow(2.0), dark)
	sheet.draw_rect(tile.grow(1.0), Color.WHITE)
	sheet.draw_rect(tile, c)
	var w := maxf(1.0, r * 0.22)
	var low := r * 0.45 if below else r * 0.2
	for y: float in [low - r * 0.42, low]:
		sheet.draw_line(at + Vector2(-r * 0.7, y), at + Vector2(r * 0.7, y), Color.WHITE, w, true)
	if below:
		sheet.draw_arc(at + Vector2(0, low - r * 0.42), r * 0.62, PI, TAU, 12, Color.WHITE, w, true)


func _on_sheet_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				if event.pressed:
					_press_at = event.position
					_dragged = false
				elif _press_at != null:
					if not _dragged:
						click(event.position)
					_press_at = null
			MOUSE_BUTTON_RIGHT:
				if event.pressed:
					clear_waypoint()
			MOUSE_BUTTON_MIDDLE:
				if event.pressed:
					teleport_at(event.position)
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				if event.pressed:
					var under := from_sheet(event.position)
					_zoom = clampf(_zoom * (1.25 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.8), 1.0, ZOOM_MOST)
					_middle = under - (event.position - sheet.size * 0.5) / _scale()      # the place under the mouse stays under it
					if _zoom <= 1.0:
						_middle = from + extent * 0.5
					_keep_in()
		sheet.accept_event()
	elif event is InputEventMouseMotion and _press_at != null:
		if _dragged or event.position.distance_to(_press_at) > 5.0:
			_dragged = true
			_middle -= event.relative / _scale()
			_keep_in()


## Go to the place at this point of the whole map: only with the teleport cheat on (base:teleport,
## off by default). Without it the pick is a waypoint to walk or drive to (item 232; a playtester,
## "I don't want to teleport there. I want to walk over there"), never a move of the player.
func teleport_at(at: Vector2) -> void:
	if bool(Rules.get_value("base:teleport", false)):
		var to := from_sheet(at)
		main.rpc_id(1, "request_teleport", to.x, to.y)
		main.toast("Teleported (cheat)")
		return
	var w := from_sheet(at)
	if w.x < from.x or w.y < from.y or w.x > from.x + extent.x or w.y > from.y + extent.y:
		return
	set_waypoint(Vector3(w.x, city.height(w.x, w.y), w.y))
	main.toast("Waypoint set: follow the route")


## A click on the whole map: a waypoint there, or, on the waypoint, no waypoint.
func click(at: Vector2) -> void:
	if waypoint != null and to_sheet(waypoint.x, waypoint.z).distance_to(at) < 12.0:
		clear_waypoint()
		return
	var w := from_sheet(at)
	if w.x < from.x or w.y < from.y or w.x > from.x + extent.x or w.y > from.y + extent.y:
		return
	set_waypoint(Vector3(w.x, city.height(w.x, w.y), w.y))
