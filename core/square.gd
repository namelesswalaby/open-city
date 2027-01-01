extends Node3D
## A square of the city: its shape and the pieces it is built from (the kept city, step 3:
## Ada's design, Iteration 175, section 10). core/city.gd extends this script, so every
## function here is the city's own and is called as before (city.height(), city.street_things(),
## a tool's city.STEP); this file holds only what makes a square: the land's height and how it
## is worked out (on the main thread and as a job on another thread), the ground's mesh, its
## solid piece and its material, the lamps, the street things, the trees and scattered things,
## a scene block's pieces, and the road rules they are drawn from (a lane, a stop line, a rank).
## What decides when a square is built, kept, woken, put to sleep or freed (the queue, the
## reach, the heights' threads), the traffic and the routes stay in core/city.gd.
##
## Moved here from core/city.gd unchanged (Iteration 193), so that a square's kept files can be
## stamped by this file's text rather than the whole city's (core/baked.gd, SHAPERS): a change to
## the queue or the reach moves no triangle. The variables are declared here because these
## functions read them; core/city.gd sets them (setup()).

const MapBuilder := preload("res://core/map_builder.gd")
const Look := preload("res://core/look.gd")
const Batch := preload("res://core/batch.gd")
const BlockScene := preload("res://core/block_scene.gd")
const Ways := preload("res://core/ways.gd")
const StreetPiece := preload("res://core/street_piece.gd")
const Land := preload("res://core/land.gd")
const Earthworks := preload("res://core/earthworks.gd")
const HeldWater := preload("res://core/held_water.gd")
const ROAD_HALF := 7.0           # half the width of the road between two blocks
const PAD := 34.0                # a "level" block is level out to this far from its centre...
const BANK := 39.5               # ...and has met the pavement by here
const PAD_MARGIN := 1.0          # the ground is level this far past a building's walls...
const PAD_HOLD := 3.0            # ...or this far, round a building you can walk into (a full square of the ground mesh, corner to corner)
const PAD_BLEND := 5.0           # ...and has rejoined the land this much further out
const PAD_EDGE := 38.5           # patches fade out between here...
const PAD_EDGE_END := 42.5       # ...and here, so pavements and streets keep their own shape
const PAD_BUCKET := 10.0
const ROUGH_FLAT := 9.0          # rolling ground stays this far back from the edge of a block
const RAMP_EASE := 0.14          # how much of a street's length is spent easing into and out of its slope
const FENCE_PIECE := 5.0         # long thin things (fences, hedges) step down a slope in pieces this long
const LOT := 39.0                # the block's own ground colour reaches this far
const TREE_MODELS := ["base:models/tree_oak.glb"]      # what a scatter plants if it names no "models" and the map has no "tree_models"
const TREE_FLAT := {"tinted": ["leaves", "leaves_dark"]}
const STREET_SLOTS := [-33.0, -22.0, -11.0, 11.0, 22.0, 33.0]      # places along one side of a block's pavement where the street mix may stand something (lamp posts have the middle and the corners)
const KERB_LINE := 0.65          # things on the kerb line stand this far in from the kerb...
const BACK_LINE := 3.45          # ...and things on the back line this far, against the lot
const SCATTER_ROOM := 0.7        # a scattered tree stands at least this far from a building's wall (half that from a fence or a hedge)
const WAY_ROOM := 2.0           # ...and at least this far past the edge of a way's strip (half its width from its middle line)
const KEEP_OFF_WAY := 0.5       # J6: a block's things stand this far outside a way's outer edge (its pavement's back), or WAY_ROOM past its strip, whichever is further (on_way_strip)
const SCATTER_DOOR := 3.0        # ...and this much ground outside a door is kept clear of them
const STEP := 2.0                # size of one square of the ground mesh
const MAX_PAINT := 40
const MAX_FLOORS := 16           # buildings of one block with a way in, whose floors the streets' wear leaves alone (GROUND_SHADER, "floors")
const MAX_DRIVEWAYS := 8         # ways in for cars a block can have (its "driveways", core/blocks/driveway.gd)
const STORE_ROAD_HALF := 5.5      # half the width of a store's own road where it meets the street: a lane in and two out (GROUND_SHADER draws it)
const DRIVEWAY_FLARE := 2.0      # a driveway's corners open out this much each side, over the last this far to the road
const WIRE_PIECES := 6           # a wire between two poles hangs in this many straight pieces
var map: Dictionary = {}
var cell_size := 100.0
var water_level := 0.0
var seabed := -6.0
var _lake_banks: Dictionary = {}  # Vector2i -> [signed distances, protected rectangle, level], immutable after _shape
var _water_of: Dictionary = {}   # Vector2i cell -> the level of the water lying in it (only cells of "waters")
var _lands: Dictionary = {}      # Vector2i square -> land_at(), worked out once each
var cells: Dictionary = {}       # Vector2i -> {block_id, block, root, live, stash, visited, pad, level; building, waking while under way}
## Open country: every square inside the map's "extent" that the map lists no block for.
## It has no entry in `cells`. Its entry is made the first time something asks about the
## square (cell_at()), kept in _open while anything is built or left there, and dropped
## again when everyone has gone: a map of forty thousand squares costs what its listed
## blocks cost, and what stands near the players.
var country: Dictionary = {}     # the block open country is made of (the map's "country"); empty when the map has none
var country_id := ""             # ...and what it is called in logs
var has_country := false
var _ext_lo := Vector2i.ZERO     # the "extent" alone: open country is from here...
var _ext_hi := Vector2i(-1, -1)  # ...to here
var _open: Dictionary = {}       # Vector2i -> the entries of open country that exist just now (the same form as in `cells`)
var corner_h: Dictionary = {}    # Vector2i junction -> height
var roads: Dictionary = {}       # Vector2i junction -> Array of junctions it connects to (those you may drive to from it: see arms())
var earth: RefCounted            # the map's "earthworks": the land cut, filled or set over an area (core/earthworks.gd); set before the ways, which take their heights from the shaped land
var ways: RefCounted             # the map's "ways": roads that lie anywhere (core/ways.gd). Their junctions are keys in `roads` too; corner_pos() says where each is.
var stats := {"loads": 0, "unloads": 0, "wakes": 0, "sleeps": 0, "stashed": 0, "restored": 0}
var lamps_lit := false
var keep_off_ways := true        # J6 (on_way_strip); tools/tighten.gd's --tighten-make=lamps turns it off
var street_corners_kept := not "--streets-break" in OS.get_cmdline_user_args()      # (the flag: tools/forest_streets.gd's fault, trees on a street's corner as before)
var fault_heights := false       # --heights-fault: a made fault, a heights job is handed its squares without the ways (tools/heights.gd must FAIL)
var _lamp_mat: ShaderMaterial
var _flat: Dictionary = {}       # model file -> the model flattened for drawing in batches (null if missing)
var _flat_trees: Dictionary = {} # model files flattened as trees (TREE_FLAT): core/baked.gd names their batches "tree:<file>"
var _see_through: Dictionary = {}  # colour -> the see-through material for it (a shelter's glass)
var _solid_shapes: Dictionary = {} # street thing id -> its collision boxes, made once
var _wire_mats: Dictionary = {}    # colour and thickness -> the material telegraph wires of that colour are drawn with
static var wire_break := false     # tests only (--looklessons-break=wires): the wires drawn whole at every distance, as before item 296
## Item 296 (the PC, Windows 174): a wire is a line one pixel wide at any distance, so a wire of two
## centimetres 60 m off was drawn thirty times its width, and as the camera moved its pixels broke and
## crawled (the flicker a remaster's thin wires and pylons had). Here a wire shows as much of itself as
## it covers of a pixel ("wire_thick", the kind's, metres; never under a fifth), and goes into the air
## by "wire_fade" metres (the kind's, default 220).
## The material wires of `key` are drawn with: "colour/thick/fade" (a bake's older "colour" alone takes
## the defaults). core/baked.gd asks for it by the same key when it puts a block's wires back.
func wire_mat_named(key: String) -> Material:
	if _wire_mats.has(key):
		return _wire_mats[key]
	var parts := key.split("/")
	var colour := parts[0]
	if wire_break:
		_wire_mats[key] = Look.mat(colour, {"unshaded": true})
		return _wire_mats[key]
	var sh := Shader.new()
	sh.code = WIRE_SHADER
	var wm := ShaderMaterial.new()
	wm.shader = sh
	wm.set_shader_parameter("color", Color.from_string(colour, Color(0.1, 0.1, 0.12)))
	wm.set_shader_parameter("thick", float(parts[1]) if parts.size() > 1 else 0.02)
	wm.set_shader_parameter("fade", float(parts[2]) if parts.size() > 2 else 220.0)
	_wire_mats[key] = wm
	return wm


const WIRE_SHADER := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec4 color : source_color = vec4(0.1, 0.1, 0.12, 1.0);
uniform float thick = 0.02;
uniform float fade = 220.0;
void fragment() {
	float dist = length(VERTEX);
	float px = thick * 0.5 * VIEWPORT_SIZE.y * PROJECTION_MATRIX[1][1] / max(dist, 0.1);
	ALBEDO = color.rgb;
	ALPHA = clamp(px, 0.2, 1.0) * (1.0 - smoothstep(fade * 0.6, fade, dist));
}
"""
var broken_things: Dictionary = {} # "cx,cz,n" -> true: street things broken this game (the host's word, shared; see break_thing)
var _ground_shader: Shader
const WORN_IMAGE := "res://mods/base/textures/ground_worn.png"   # the wear of the streets (art/ground_worn.py)
var _ground_indices := PackedInt32Array()
var hole_off := OS.get_cmdline_user_args().has("--lines-break=hole")   # made fault: the metro's holes (M5) not cut, the ground left whole (tools/lines.gd's "mouth" and "the way down" must FAIL)
var _ranks: Dictionary = {}      # a stretch of road (see _road_key) -> {"rank", "speed"}, for the map's main roads
var store_roads: Array = []      # streets given over to a store: {"from", "to", "lot"} (core/city_shape.gd, _take_store_roads)
var signal_posts: Array = []     # every traffic light post: [junction, the junction its road comes from, where it stands (y 0), the way its traffic is going]
var signals: Dictionary = {}     # a junction with traffic lights -> true if east-west goes first there (so not every light in town changes as one)
var _lines: Dictionary = {}      # a lane into a junction (Vector4i: from x, y, into x, y) -> [what is painted across it, has it the right of way]
var _noise: FastNoiseLite
var far: Dictionary = {}         # Vector2i -> the cell's stand-in, seen through the haze (see far_view.gd)


# --- the shape of the land ---

## How high the water stands over a point: the sea's level, or the level of the map's own
## water there (see "waters"), or a block scene's held sheet above either (a mill's pool behind its
## dam: core/held_water.gd). The ground may well be above it; that is dry land.
func water_at(x: float, z: float) -> float:
	return HeldWater.level_at(x, z, _base_water(x, z))


## The cell is a broad test. On a graded bank the final bed, including works,
## decides where the lake ends. height() uses water_of, never this point test.
func _base_water(x: float, z: float) -> float:
	if _water_of.is_empty():
		return water_level
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	var level := water_of(k)
	if level != water_level and _lake_banks.has(k) and height(x, z) >= level:
		return water_level
	return level


## The same for a whole cell.
func water_of(k: Vector2i) -> float:
	return _water_of.get(k, water_level)


func corner_height(n: Vector2i) -> float:
	return corner_h.get(n, seabed)


# --- the land of open country by rule (DEVLOG.md, "Windows 28"; the arithmetic is core/land.gd) ---
#   "country": { ..., "seed": 5,
#     "patches": { "wood": { "seed": 1, "every": 600, "chance": 0.5, "across": [220, 420], "lobes": 3, "edge": 30 } },
#     "scatter": [ { "kind": "land", "name": "field", "seed": 3, "plot": 2, "join": 0.3, "share": 0.8,
#                    "where": { "height": [5, 7, 40, 45] }, "colors": ["#6b7a45", ...] },
#                  { "kind": "hedge", "seed": 4, "thing": "base:hedge", "every": 5.0, "share": 0.7, "lands": ["field"],
#                    "gate": { "thing": "base:field_gate", "chance": 0.5 }, "holes": 0.06, "where": { "ways": [2, 2] } },
#                  { "kind": "tree", ..., "lands": ["field"], "where": { "patch": "wood", "ways": [6, 15] } } ] }
# A band is [a, b] or [a, b, c, d] (Land.band); "where" names bands of "height", "patch",
# "ways" (metres from a way's edge), "water" (metres above the water lying in the square) and
# "steep" (how far the ground falls in a metre); its share at a place is the least of them.

## Has the map's open country land by rule (a "seed" and "patches")?
func has_lands() -> bool:
	return country.has("patches")


## Item 348 (the PC, Windows 205): the land by rule is laid one map section at a time (CLAUDE.md, the
## map's lane). "lands_within": {"in": [[i0, j0, i1, j1], ...], "out": [...]}, boxes of squares (both
## ends counted, as tools/map_sections.json has them): a square of open country has its land, hedges,
## trees and things by rule only inside an "in" box and outside every "out" one (the sections listed
## before it, which claim their squares first). Without the key the rules hold everywhere. Anything
## that is not open country (a block's own scatter) is not asked.
func lands_here(k: Vector2i) -> bool:
	var within = country.get("lands_within")
	if not within is Dictionary or not is_open_country(k):
		return true
	return _in_boxes(within.get("in", []), k) and not _in_boxes(within.get("out", []), k)


static func _in_boxes(boxes: Array, k: Vector2i) -> bool:
	for b in boxes:
		if b is Array and b.size() >= 4 and k.x >= int(b[0]) and k.y >= int(b[1]) and k.x <= int(b[2]) and k.y <= int(b[3]):
			return true
	return false


## The value of one of the country's "patches" at a place in the world, 0 outside to 1 well inside.
func patch_at(patch_name: String, x: float, z: float) -> float:
	var p = (country.get("patches", {}) as Dictionary).get(patch_name)
	if not p is Dictionary:
		return 0.0
	return Land.patch(p, int(country.get("seed", 0)) * 1000 + int(p.get("seed", 0)), x, z)


## A square's height for its land: the mean of its four corners in the map's heights (no
## rolling), the sum rounded to the millimetre.
func land_height(k: Vector2i) -> float:
	return Land.mean4(corner_height(k), corner_height(k + Vector2i(1, 0)), corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1)))


## What square k's land is, from the map alone (built or not, anywhere):
## {"name": the land entry's name, or "rough" (no entry took it) or "water", "plot": ["plot"
## or "joined", u, v] (empty for rough and water), "color": its colour ("" for rough and
## water: the block's own ground_color)}. Every square of a plot has the same answer.
func land_at(k: Vector2i) -> Dictionary:
	var got = _lands.get(k)
	if got != null:
		return got
	var out := {"name": "rough", "plot": [], "color": ""}
	var dug: Dictionary = earth.bare_square(k) if earth != null else {}
	if not dug.is_empty():
		out = {"name": "earthwork", "plot": [], "color": str(dug["color"])}      # rule 6: a bare earthwork takes the field
	elif has_lands() and lands_here(k):
		var h := land_height(k)
		if h < water_of(k) + 0.3:
			out = {"name": "water", "plot": [], "color": ""}
		else:
			var seed_all := int(country.get("seed", 0))
			for e in country.get("scatter", []):
				if str(e.get("kind", "")) != "land" or _land_share(e, k, h) < 0.5:
					continue
				var n := int(e.get("plot", 1))
				var c := (seed_all * 1000 + int(e.get("seed", 0))) * 16
				var laid := _laid_field(e, k, c)
				if not laid.is_empty():      # item 556: inside a "fields_within" box the field is a rectangle of a layout, or rough
					if laid[0] == "rough":
						continue
					var cols: Array = e.get("colors", ["#5f6e48"])
					for w in e.get("colors_within", []):
						if w is Dictionary and _in_boxes(w.get("squares", []), k):
							cols = w.get("colors", cols)
					var lc := Land.unit(int(laid[1]), int(laid[2]), c + 6)
					out = {"name": str(e.get("name", "")), "plot": laid, "color": str(cols[mini(floori(lc * cols.size()), cols.size() - 1)])}
					break
				var gu := Land.down(k.x, 2 * n)
				var gv := Land.down(k.y, 2 * n)
				var plot: Array
				var keep: float
				var col: float
				if Land.unit(gu, gv, c + 1) < float(e.get("join", 0.0)):
					plot = ["joined", gu, gv]
					keep = Land.unit(gu, gv, c + 2)
					col = Land.unit(gu, gv, c + 3)
				else:
					var pu := Land.down(k.x, n)
					var pv := Land.down(k.y, n)
					plot = ["plot", pu, pv]
					keep = Land.unit(pu, pv, c + 4)
					col = Land.unit(pu, pv, c + 5)
				if keep < float(e.get("share", 1.0)):
					var colours: Array = e.get("colors", ["#5f6e48"])
					for w in e.get("colors_within", []):      # (the PC's Windows 384: a piece of the country with crops of its own: the same fields, other colours)
						if w is Dictionary and _in_boxes(w.get("squares", []), k):
							colours = w.get("colors", colours)
					out = {"name": str(e.get("name", "")), "plot": plot, "color": str(colours[mini(floori(col * colours.size()), colours.size() - 1)])}
					break
	_lands[k] = out
	return out


## Item 556: a land entry's "fields_within": [{"squares": [[i0, j0, i1, j1]], "every": 16, "layouts": [[[x, y, w, h], ...], ...]}].
## Inside a box, each section of "every" squares from the box's corner takes a layout by hash (c + 7) and one of the eight
## turns and mirrors of it (c + 8). Square k's answer: ["field", i, j] (the world square at its field's least corner), or
## ["rough"] when no field of the layout holds it; [] outside every box (land_at as before). tools/check_scatter.py, field_in.
func _laid_field(e: Dictionary, k: Vector2i, c: int) -> Array:
	for w in e.get("fields_within", []):
		if not w is Dictionary:
			continue
		for b in w.get("squares", []):
			if not (b is Array and b.size() >= 4 and k.x >= int(b[0]) and k.y >= int(b[1]) and k.x <= int(b[2]) and k.y <= int(b[3])):
				continue
			var every := int(w.get("every", 16))
			var su := Land.down(k.x - int(b[0]), every)
			var sv := Land.down(k.y - int(b[1]), every)
			var layouts: Array = w.get("layouts", [])
			if layouts.is_empty():
				return ["rough"]
			var lay: Array = layouts[mini(floori(Land.unit(su, sv, c + 7) * layouts.size()), layouts.size() - 1)]
			var turn := mini(floori(Land.unit(su, sv, c + 8) * 8.0), 7)
			var ox := int(b[0]) + su * every
			var oy := int(b[1]) + sv * every
			for r in lay:
				var x := int(r[0])
				var y := int(r[1])
				var rw := int(r[2])
				var rh := int(r[3])
				if turn & 4:      # turned: x and y swap, then each may be mirrored
					var t := x; x = y; y = t
					t = rw; rw = rh; rh = t
				if turn & 1:
					x = every - x - rw
				if turn & 2:
					y = every - y - rh
				if k.x >= ox + x and k.x < ox + x + rw and k.y >= oy + y and k.y < oy + y + rh:
					return ["field", ox + x, oy + y]
			return ["rough"]
	return []


## A land entry's share at the middle of square k: the least of its "height" (the square's
## land_height, h) and "patch" bands. Height first: it is cheap, and a patch is not.
func _land_share(e: Dictionary, k: Vector2i, h: float) -> float:
	var where: Dictionary = e.get("where", {})
	var share := 1.0
	if where.has("height"):
		share = Land.band(h, where["height"])
	if share >= 0.5 and where.has("patch"):
		share = minf(share, patch_at(str(where["patch"]), k.x * cell_size, k.y * cell_size))
	return share


## The colour square k's ground takes from its land, or `otherwise` when it has none of its own.
func land_color(k: Vector2i, otherwise: Color) -> Color:
	var c := str(land_at(k)["color"])
	return otherwise if c == "" else _rgb(c)


## A scatter entry's share at a place (x, z from square k's middle): the least of its "where"
## bands there (1 when it has none).
func where_share(s: Dictionary, k: Vector2i, x: float, z: float) -> float:
	var o := origin(k)
	if earth != null and earth.bare_at(o.x + x, o.z + z):
		return 0.0                               # rule 6: nothing by rule inside a bare earthwork's first line
	var where: Dictionary = s.get("where", {})
	if where.is_empty():
		return 1.0
	var share := 1.0
	var y := height(o.x + x, o.z + z)
	for band_name in where:
		var b = where[band_name]
		match band_name:
			"height":
				share = minf(share, Land.band(y, b))
			"patch":
				share = minf(share, patch_at(str(b), o.x + x, o.z + z))
			"ways":
				share = minf(share, Land.band(way_edge_distance(k, x, z), b))
			"water":
				share = minf(share, Land.band(y - water_of(k), b))
			"steep":
				var fall := Vector2(height(o.x + x + 1.0, o.z + z) - height(o.x + x - 1.0, o.z + z), height(o.x + x, o.z + z + 1.0) - height(o.x + x, o.z + z - 1.0)).length() * 0.5
				share = minf(share, Land.band(fall, b))
			_:
				push_warning("City: a scatter's where has '%s', which is not known." % band_name)
		if share <= 0.0:
			break
	return share


## Metres from a place (from square k's middle) to the edge of the nearest way in this
## square or the eight round it (its middle line, less half its width; decks too). 1e9 when
## there is none that near.
func way_edge_distance(k: Vector2i, x: float, z: float) -> float:
	var p := Vector2(x, z)
	var best := 1.0e9
	for band: Array in _way_bands(k):
		best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, band[0], band[1])) - (float(band[2]) - WAY_ROOM))
	return best


## Does a scatter entry plant in square k at all? Not when it names "lands" and k's land is none of them.
func _in_lands(s: Dictionary, k: Vector2i) -> bool:
	return not s.has("lands") or (s["lands"] as Array).has(land_at(k)["name"])


## Is square k open country (no block listed there, inside the extent)?
func is_open_country(k: Vector2i) -> bool:
	return has_country and not cells.has(k) and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y


## How high the ground is at a point. Works anywhere, loaded or not.
func height(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	return _cell_height(k, x - k.x * cell_size, z - k.y * cell_size)


## Which way is up from the ground at a point (for standing things on a slope).
func normal(x: float, z: float) -> Vector3:
	return Vector3(height(x - 1.0, z) - height(x + 1.0, z), 2.0, height(x, z - 1.0) - height(x, z + 1.0)).normalized()


func _cell_height(k: Vector2i, u: float, v: float) -> float:
	var h := _block_height(k, u, v)
	if ways != null and ways.near.has(k):
		return ways.shaped(k, k.x * cell_size + u, k.y * cell_size + v, h)     # a way on the land has the last word
	return h


## The lowest the land of an earthwork's rule 1 can be in square k (core/earthworks.gd, lowest):
## its lowest corner less its roll; -INF under a level block or a building's patch.
func _earth_lowest(k: Vector2i) -> float:
	var cell = cells.get(k)
	if cell == null and has_country:
		cell = cell_at(k)
	if _lake_banks.has(k):
		return -INF  # the cut can lie below every corner
	var lo := minf(minf(corner_height(k), corner_height(k + Vector2i(1, 0))), minf(corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1))))
	if cell == null:
		return lo
	if cell["level"]:
		return -INF
	if not cell.has("pads"):
		_make_pads(k)
	if not (cell["pads"] as Array).is_empty():
		return -INF
	return lo - float(cell["rough"]) - 0.01


## How high the ground would be at a point if no way ran near it (a way on the land takes
## its heights from this).
func base_height(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	return _block_height(k, x - k.x * cell_size, z - k.y * cell_size)


## The same land without the open country's roll: what a road is graded to. A way took its places' heights from the
## rolled land, so a road across a square's middle went up and down 2 m from place to place (walaby, 2027-01-01, of the
## road to Walaby's: "on a really bumpy road"). tools/way_smooth.gd; its --smooth-break is the old road.
func graded_height(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	return _block_height(k, x - k.x * cell_size, z - k.y * cell_size, fault_rolling_ways)


var fault_rolling_ways: bool = "--smooth-break" in OS.get_cmdline_user_args()


func _block_height(k: Vector2i, u: float, v: float, rolls := true) -> float:
	var plan: Array = []
	if earth != null and earth.touch.has(k):     # the earthworks after the blocks, before the ways (core/earthworks.gd)
		plan = earth.plan(k)
		var fixed: float = Earthworks.fast_at(plan, k.x * cell_size + u, k.y * cell_size + v)
		if is_inf(fixed) or (plan[1] as Array).is_empty():
			plan = []                            # (the earthworks leave the land as it is here)
		elif not is_nan(fixed):
			return fixed                         # a cut's floor: its height alone
	var cell = cells.get(k)
	if cell == null and has_country:
		cell = cell_at(k)
	if cell != null and not cell["level"] and not cell.has("pads") and maxf(absf(u), absf(v)) < PAD_EDGE_END:
		_make_pads(k)
	if plan.is_empty():
		return _block_of(cell_size, u, v, cell, _land(k, u, v) if rolls else _plain_land(k, u, v))
	var x := k.x * cell_size + u
	var z := k.y * cell_size + v
	var tb: float = Earthworks.bare_t(plan, x, z)
	var h: float
	if not rolls:
		h = _block_of(cell_size, u, v, cell, _plain_land(k, u, v))
	elif tb > 0.0 and cell != null and cell["rough"] > 0.0:      # rule 6: no roll inside a bare earthwork's first line
		var plain := _block_of(cell_size, u, v, cell, _plain_land(k, u, v))
		h = plain if tb >= 1.0 else lerpf(_block_of(cell_size, u, v, cell, _land(k, u, v)), plain, tb)
	else:
		h = _block_of(cell_size, u, v, cell, _land(k, u, v))
	return Earthworks.shape_from(plan, x, z, h)


# _land with no roll.
func _plain_land(k: Vector2i, u: float, v: float) -> float:
	return _land_of(cell_size, k, u, v, corner_height(k), corner_height(k + Vector2i(1, 0)), corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1)), null, water_of(k), _noise, _lake_banks.get(k))


# --- the shape of the land as arithmetic alone (item 23) ---
# _ramp_of, _land_of and _block_of (and Ways.shape_from) are static: they cannot read a member
# of the city or make anything on the way, only what they are handed. The main thread hands
# them the city's own caches, made first if missing (_land, _block_height); a heights job on
# another thread hands them its own copies (_heights_snap, _heights_job).

## A block's levelling of `land` at (u, v) from its middle. `cell` may be null (past the map),
## and must have its "pads" made if it is not "level" and (u, v) is inside PAD_EDGE_END.
static func _block_of(cs: float, u: float, v: float, cell, land: float) -> float:
	if cell == null:
		return land
	var d := maxf(absf(u), absf(v))
	if cell["level"]:
		return lerpf(cell["pad"], land, smoothstep(PAD, BANK, d))
	if d >= PAD_EDGE_END:
		return land
	var pads: Array = cell["pads"]
	if pads.is_empty():
		return land
	var half := cs * 0.5
	var across := int(cs / PAD_BUCKET)
	var list: PackedInt32Array = cell["pad_grid"][clampi(int((v + half) / PAD_BUCKET), 0, across - 1) * across + clampi(int((u + half) / PAD_BUCKET), 0, across - 1)]
	if list.is_empty():
		return land
	# Each patch nearby pulls the ground to its own level: wholly, right by its building,
	# and less and less out to PAD_BLEND. Between two patches the nearer one wins.
	var pull := 0.0
	var level := 0.0
	var most := 0.0
	for i in list:
		var p: PackedFloat32Array = pads[i]         # centre x, centre z, half x, half z, height, margin, strength
		var dx := maxf(absf(u - p[0]) - p[2], 0.0)
		var dz := maxf(absf(v - p[1]) - p[3], 0.0)
		var away := maxf(sqrt(dx * dx + dz * dz) - p[5], 0.0)
		if away >= PAD_BLEND:
			continue
		var f := 1.0 - smoothstep(0.0, PAD_BLEND, away)
		var w := p[6] * f / maxf(away, 0.001)
		pull += w
		level += w * p[4]
		most = maxf(most, f)
	if pull == 0.0:
		return land
	return lerpf(land, level / pull, most * (1.0 - smoothstep(PAD_EDGE, PAD_EDGE_END, d)))


## The land before any building has levelled it: junctions, the streets between them, and
## a block's own rolling ground.
func _land(k: Vector2i, u: float, v: float) -> float:
	var cell = cells.get(k)
	if cell == null and has_country:
		cell = cell_at(k)
	if cell != null and cell["rough"] > 0.0 and not cell.has("rough_at"):
		_make_rough(k)
	return _land_of(cell_size, k, u, v, corner_height(k), corner_height(k + Vector2i(1, 0)), corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1)), cell, water_of(k), _noise, _lake_banks.get(k))


## _land from what it is handed: the square's four corner heights (north-west, north-east,
## south-west, south-east), its entry (null, or with "rough_at" made where "rough" > 0), the
## water lying in it and the noise the ground rolls by.
static func _land_of(cs: float, k: Vector2i, u: float, v: float, nw: float, ne: float, sw: float, se: float, cell, water: float, noise: FastNoiseLite, bank = null) -> float:
	var ru := _ramp_of(cs, u)
	var rv := _ramp_of(cs, v)
	var north := lerpf(nw, ne, ru)
	var south := lerpf(sw, se, ru)
	var land := lerpf(north, south, rv)
	if bank != null:
		land = _basin(bank, cs, k, u, v, land)
	if cell == null or cell["rough"] <= 0.0:
		return land
	# How strongly the ground rolls here: full in the middle of the block, and at each edge
	# and corner whatever both sides agree on (nothing, where there is a street).
	var half := cs * 0.5
	var a := clampf((half - absf(u) - ROUGH_FLAT) / (half - ROUGH_FLAT), 0.0, 1.0)
	var b := clampf((half - absf(v) - ROUGH_FLAT) / (half - ROUGH_FLAT), 0.0, 1.0)
	a = a * a * (3.0 - 2.0 * a)
	b = b * b * (3.0 - 2.0 * b)
	var r: PackedFloat32Array = cell["rough_at"]
	var su := 0 if u < 0.0 else 2
	var sv := 0 if v < 0.0 else 6
	var amp := lerpf(lerpf(r[sv + su], r[sv + 1], a), lerpf(r[3 + su], r[4], a), b)
	amp = minf(amp, maxf(land - water - 1.0, 0.0) * 0.8)      # never dig a pond
	return land + amp * noise.get_noise_2d(k.x * cs + u, k.y * cs + v)


## One field for normal queries, worker snapshots and the far bank. Distances
## are decimetres at 21 x 21 shared knots, including the last row and column.
## Keep the old shoreline on the apron and fade out on the high slopes.
static func _basin(bank: Array, cs: float, k: Vector2i, u: float, v: float, land: float) -> float:
	var grid: PackedInt32Array = bank[0]
	var x := clampf((u / cs + 0.5) * 20.0, 0.0, 20.0)
	var z := clampf((v / cs + 0.5) * 20.0, 0.0, 20.0)
	var i := mini(int(x), 19)
	var j := mini(int(z), 19)
	var a := j * 21 + i
	var d := lerpf(lerpf(grid[a], grid[a + 1], x - i), lerpf(grid[a + 21], grid[a + 22], x - i), z - j) * 0.1
	if d >= 100.0:
		return land
	var keep: Rect2 = bank[1]
	var share := 1.0 - smoothstep(35.0, 100.0, d)
	if keep.has_area():
		var p := Vector2(k.x * cs + u, k.y * cs + v)
		share *= smoothstep(0.0, 65.0, p.distance_to(p.clamp(keep.position, keep.end)))
	return lerpf(land, float(bank[2]) + maxf(-12.0, 0.19 * d), share)


static func _ramp_of(cs: float, s: float) -> float:
	var t := clampf((s + cs * 0.5 - ROAD_HALF) / (cs - ROAD_HALF * 2.0), 0.0, 1.0)
	var q := RAMP_EASE
	if t < q:
		return t * t / (2.0 * q * (1.0 - q))
	if t > 1.0 - q:
		return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * q * (1.0 - q))
	return (t - q * 0.5) / (1.0 - q)


## How strongly the ground rolls at a cell's nine key points (corners, sides, middle),
## north-west first. A side or corner takes the least of the cells that share it, and
## nothing at all where a road runs, so neighbours always meet exactly.
func _make_rough(k: Vector2i) -> void:
	var out := PackedFloat32Array()
	out.resize(9)
	var own: float = cell_at(k)["rough"]
	for j in 3:
		for i in 3:
			var least := own
			if i != 1 and j != 1:
				var junction := k + Vector2i(i / 2, j / 2)
				if roads.has(junction):
					least = 0.0
				for off in [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(-1, 0), Vector2i(0, 0)]:
					least = minf(least, _rough_of(junction + off))
			elif i != 1:
				least = 0.0 if _side_has_road(k, i / 2) else minf(own, _rough_of(k + Vector2i(i - 1, 0)))
			elif j != 1:
				least = 0.0 if _side_has_road(k, 2 + j / 2) else minf(own, _rough_of(k + Vector2i(0, j - 1)))
			out[j * 3 + i] = least
	var cell: Dictionary = cell_at(k)
	cell["rough_at"] = out


func _rough_of(k: Vector2i) -> float:
	var cell = cell_at(k)
	return float(cell["rough"]) if cell != null else 0.0


## Does this building get a level patch of ground under it?
func _wants_pad(b: Dictionary) -> bool:
	var pad = b.get("pad", true)
	if pad is bool and not pad:
		return false
	var size: Array = b.get("size", [10, 4, 10])
	if float(b.get("pos", [0, 0, 0])[1]) > 0.5:
		return false                          # it stands on something else
	return b.get("enterable", false) or pad is String or minf(size[0], size[2]) >= 3.0


## Work out the level patches under a block's buildings, and which part of the block each reaches.
func _make_pads(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	var pads: Array = []
	var named: Dictionary = {}                # "pad" name -> indices of the buildings sharing it
	var walk_in: Array = []
	cell["pads"] = pads
	for b in cell["block"].get("buildings", []):
		if not _wants_pad(b):
			continue
		var pos: Array = b.get("pos", [0, 0, 0])
		var size: Array = b.get("size", [10, 4, 10])
		var at := Vector2(pos[0], pos[2])
		var enter: bool = b.get("enterable", false) or b.get("walk_in", false)      # (walk_in: a model in a block scene that people walk into)
		if enter:
			# A building you walk into sits at the height of the land at its doors.
			var doors := Vector2.ZERO
			var count := 0
			for w in MapBuilder._walls(Vector3(size[0], size[1], size[2])):
				for o in b.get("openings", []):
					if str(o.get("wall", "south")) == w["name"] and float(o.get("sill", 0.0)) <= 0.0:
						var door: Vector3 = w["at"] + w["along"] * float(o.get("center", 0))
						doors += at + Vector2(door.x, door.z)
						count += 1
			if count > 0:
				at = doors / count
			walk_in.append(pads.size())
		if b.get("pad") is String:
			if not named.has(b["pad"]):
				named[b["pad"]] = []
			named[b["pad"]].append(pads.size())
		pads.append(PackedFloat32Array([pos[0], pos[2], size[0] * 0.5, size[2] * 0.5, _land(k, at.x, at.y), PAD_HOLD if enter else PAD_MARGIN, 1000.0 if enter else 1.0]))
	# Rooms that all but touch share one level, or the ground of one would poke into the other.
	for n in walk_in.size():
		for m in n:
			var p: PackedFloat32Array = pads[walk_in[n]]
			var q: PackedFloat32Array = pads[walk_in[m]]
			if absf(p[0] - q[0]) < p[2] + q[2] + PAD_HOLD * 2.0 and absf(p[1] - q[1]) < p[3] + q[3] + PAD_HOLD * 2.0:
				var tag := "_rooms_%d" % walk_in[m]
				for key in named:
					if named[key].has(walk_in[m]):
						tag = str(key)
				if not named.has(tag):
					named[tag] = [walk_in[m]]
				if not named[tag].has(walk_in[n]):
					named[tag].append(walk_in[n])
	for key in named:
		var mean := 0.0
		for i in named[key]:
			mean += pads[i][4]
		for i in named[key]:
			pads[i][4] = mean / named[key].size()
	var across := int(cell_size / PAD_BUCKET)
	var grid: Array = []
	for n in across * across:
		grid.append(PackedInt32Array())
	var half := cell_size * 0.5
	for i in pads.size():
		var p: PackedFloat32Array = pads[i]
		var reach := p[5] + PAD_BLEND
		for j in range(clampi(int((p[1] - p[3] - reach + half) / PAD_BUCKET), 0, across - 1), clampi(int((p[1] + p[3] + reach + half) / PAD_BUCKET), 0, across - 1) + 1):
			for c in range(clampi(int((p[0] - p[2] - reach + half) / PAD_BUCKET), 0, across - 1), clampi(int((p[0] + p[2] + reach + half) / PAD_BUCKET), 0, across - 1) + 1):
				grid[j * across + c].append(i)
	cell["pad_grid"] = grid


# --- where things are ---

## The centre of a cell, at the height of its pad.
func origin(k: Vector2i) -> Vector3:
	var cell = cell_at(k)
	return Vector3(k.x * cell_size, cell["pad"] if cell else seabed, k.y * cell_size)


## Is this square part of the map: a listed block, or open country?
func in_map(k: Vector2i) -> bool:
	return cells.has(k) or (has_country and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y)


## What the city knows about a square: its entry in `cells`, or for open country the
## entry made for it the first time this is asked (and dropped again when nothing is
## built or left there and no player is near: it is the same when made again). null
## past the edge of the map. For script mods and tools too: `cells` holds only the
## blocks the map lists.
func cell_at(k: Vector2i):
	var cell = cells.get(k)
	if cell != null or not has_country:
		return cell
	cell = _open.get(k)
	if cell != null:
		return cell
	if k.x < _ext_lo.x or k.x > _ext_hi.x or k.y < _ext_lo.y or k.y > _ext_hi.y:
		return null
	var pad := (corner_height(k) + corner_height(k + Vector2i(1, 0)) + corner_height(k + Vector2i(0, 1)) + corner_height(k + Vector2i(1, 1))) * 0.25
	cell = {
		"block_id": country_id, "block": _country_block(k), "turn": 0, "root": null, "live": false, "stash": [], "visited": false,
		"pad": pad, "level": false, "rough": float(country.get("rough", 0.0)), "open": true,
	}
	_open[k] = cell
	stats["country_made"] = int(stats.get("country_made", 0)) + 1
	return cell


## Optional local tree variations. Only copy the matching scatter, so unchanged
## squares share their block and keep the same baked fingerprint. Bounds inclusive.
func _country_block(k: Vector2i) -> Dictionary:
	for stand in map.get("tree_stands", []):
		var bounds: Array = stand.get("cells", [])
		if bounds.size() != 4 or k.x < bounds[0] or k.y < bounds[1] or k.x > bounds[2] or k.y > bounds[3]:
			continue
		var entries: Array = country.get("scatter", [])
		for i in entries.size():
			var entry: Dictionary = entries[i]
			if entry.get("kind") != "tree" or entry.get("seed") != stand.get("seed"):
				continue
			var block := country.duplicate()
			var trees := entry.duplicate()
			for field in ["height", "models"]:
				if stand.has(field):
					trees[field] = stand[field]
			if float(stand.get("blend_m", 0.0)) > 0.0 and entry.has("height"):
				trees["_blend"] = [bounds, stand["blend_m"], entry["height"]]
			block["scatter"] = entries.duplicate()
			block["scatter"][i] = trees
			return block
	return country


## A road junction. Junctions sit on the corners of the cells.
## Most are, and their key is which corner. A junction of a "way" that lies somewhere else
## has a key the game made for it (core/ways.gd), and this is the only way to know where it is.
func corner_pos(n: Vector2i) -> Vector3:
	if n.y == Ways.ROW:
		return ways.pos(n)
	return Vector3((n.x - 0.5) * cell_size, corner_height(n), (n.y - 0.5) * cell_size)


## The two cells either side of the stretch of road between two neighbouring junctions.
## (None for a stretch of a way: it lies where it likes.)
func cells_beside(a: Vector2i, b: Vector2i) -> Array:
	if is_way(a, b):
		return []
	var low := Vector2i(mini(a.x, b.x), mini(a.y, b.y))
	return [low + Vector2i(-1, 0), low] if a.x == b.x else [low + Vector2i(0, -1), low]


## Is the road between two junctions a town street: pavement on both sides, and so
## painted with crossings and stop lines? (The paint itself is in GROUND_SHADER.)
func street_marked(a: Vector2i, b: Vector2i) -> bool:
	if is_way(a, b):
		return false
	for k in cells_beside(a, b):
		if not cells.has(k) or not cells[k]["block"].get("pavement_ring", true):      # (open country has no pavement)
			return false
	return true


## Is the road between two junctions a stretch of one of the map's "ways"?
func is_way(a: Vector2i, b: Vector2i) -> bool:
	return ways != null and not ways.edges.is_empty() and ways.edges.has(_road_key(a, b))


## The way that the road between two junctions is a stretch of: {name, kind, lanes,
## median, speed, rank, one_way, closed, width, ...}; null for a street of the squares.
func way_of(a: Vector2i, b: Vector2i):
	return ways.way_of(a, b) if ways != null else null


## The pieces of ways that lie in a square, for whatever draws roads: see strips() in core/ways.gd.
func way_strips(k: Vector2i) -> Array:
	return ways.strips(k) if ways != null else []


## Every junction joined to this one by a road, whichever way its traffic runs. (`roads`
## lists only those you may drive to: a one-way stretch is missing from its far end.)
func arms(j: Vector2i) -> Array:
	var out: Array = roads.get(j, [])
	if ways != null and ways.joined.has(j):          # (a ramp's named join is driven, not drawn: no arm of a junction, item 707)
		out = out.filter(func(n): return not ways.joins.has(_road_key(j, n)))
	if ways != null and ways.into.has(j):
		return out + ways.into[j]
	return out


func _road_key(a: Vector2i, b: Vector2i) -> Vector4i:
	return Vector4i(a.x, a.y, b.x, b.y) if a < b else Vector4i(b.x, b.y, a.x, a.y)


## How much the road between two junctions matters: 0 for an ordinary street, 1 or more
## for one of the map's "main_roads".
func road_rank(a: Vector2i, b: Vector2i) -> int:
	return int(_ranks.get(_road_key(a, b), {}).get("rank", 0))


## What is painted across the lane that runs from junction a into junction b:
##   "stop"      a stop line: every road here is as important as the next, so all stop and take turns;
##   "give_way"  a broken line: a more important road crosses here, and its traffic does not stop;
##   "light"     a stop line under a traffic light: stop or go as light_for() says;
##   ""          nothing: this road has the right of way, or there is nothing to give way to
##               (the road only bends or carries on), or it is open country with no lines.
func line_at(a: Vector2i, b: Vector2i) -> String:
	return _lane(a, b)[0]


## Does traffic running from a into b have the right of way there: it need not slow down
## to go straight on? True where the road only carries on or bends, and on the most
## important road at a junction of unequal roads.
func right_of_way(a: Vector2i, b: Vector2i) -> bool:
	return _lane(a, b)[1]


# Traffic asks about its lane every step, so each lane is worked out once.
func _lane(a: Vector2i, b: Vector2i) -> Array:
	var key := Vector4i(a.x, a.y, b.x, b.y)
	if not _lines.has(key):
		_lines[key] = [_line_at(a, b), _right_of_way(a, b)]
	return _lines[key]


## How much the road from a matters where it comes into b, for who gives way there: its
## rank, doubled, and one less where it is a one-way way that ends at b. A slip road that
## ends on a corner of the town gives way to the road of its own rank it comes onto (and
## still outranks the streets), as a car leaving a motorway does; a slip that starts at b
## takes nobody's priority, since no traffic arrives along it.
func _rank_into(a: Vector2i, b: Vector2i) -> int:
	var r := road_rank(a, b) * 2
	var w = way_of(a, b)
	if w != null and w["one_way"] and w["keys"][-1] == b:
		r -= 1
	return r


func _line_at(a: Vector2i, b: Vector2i) -> String:
	if signals.has(b):
		return "light"
	var others: Array = arms(b)
	if others.size() <= 2:
		return ""
	var mine := _rank_into(a, b)
	var best := mine
	var least := mine
	for n in others:
		var r := _rank_into(n, b)
		best = maxi(best, r)
		least = mini(least, r)
	if best > least:
		return "give_way" if mine < best else ""
	return "stop" if street_marked(a, b) else ""


func _right_of_way(a: Vector2i, b: Vector2i) -> bool:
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


## Where a junction is on the flat (x east, z south), without asking how high it is.
func corner_flat(n: Vector2i) -> Vector2:
	if n.y == Ways.ROW:
		return ways.flat(n)
	return Vector2((n.x - 0.5) * cell_size, (n.y - 0.5) * cell_size)


## A block made as a scene: each thing in it that just stands there (a model, a mesh, a
## light) is copied out of the scene and stood on the land where the block puts it, turned
## as the map turns the block. See core/block_scene.gd.
func _place_pieces(k: Vector2i, root: Node3D) -> void:
	var cell: Dictionary = cell_at(k)
	var o := origin(k)
	for made in BlockScene.pieces(cell["block"]):
		var p: Array = made[0]["pos"]
		var lift: float = 0.0 if cell["level"] else height(o.x + float(p[0]), o.z + float(p[2])) - o.y
		var node: Node3D = made[1]
		node.transform = Transform3D(made[0]["basis"], Vector3(p[0], float(p[1]) + lift, p[2]))
		node.add_to_group("scene_pieces")
		root.add_child(node, true)
	stats["scene_pieces"] = int(stats.get("scene_pieces", 0)) + cell["block"].get("pieces", []).size()


## The two junctions at the ends of one side of a cell. side: 0 = west, 1 = east, 2 = north, 3 = south.
func _side_ends(k: Vector2i, side: int) -> Array:
	return [
		[k, k + Vector2i(0, 1)], [k + Vector2i(1, 0), k + Vector2i(1, 1)],
		[k, k + Vector2i(1, 0)], [k + Vector2i(0, 1), k + Vector2i(1, 1)],
	][side]


## Is there a street along this side of a cell?
func _side_has_road(k: Vector2i, side: int) -> bool:
	var ends := _side_ends(k, side)
	return roads.has(ends[0]) and roads[ends[0]].has(ends[1])


## Does a square paint a street's asphalt along this side? Not under a country road with open country on both sides of it:
## the road lays its own paving and is narrower than a street, so the street's asphalt stood 3 m out beside it and
## stopped short wherever the road left the squares' lines for a curve. Beside a town's square it stays, on both sides.
func _side_painted(k: Vector2i, side: int) -> bool:
	if not _side_has_road(k, side):
		return false
	var ends := _side_ends(k, side)
	return not (_country_road(ends[0], ends[1]) and is_open_country(k) and is_open_country(k + [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)][side]))


func _country_road(a: Vector2i, b: Vector2i) -> bool:
	var w = ways.way_of(a, b) if ways != null else null
	return w != null and w["kind"] == "country"


## Does a square paint a crossing's asphalt at this corner? Not in open country where a country road only runs on, bends
## or ends: the road paves that itself.
func _corner_painted(n: Vector2i) -> bool:
	if not roads.has(n):
		return false
	var ends: Array = arms(n)
	if ends.is_empty() or ends.size() > 2:
		return true
	for e: Vector2i in ends:
		if not _country_road(n, e):
			return true
	for c in [n, n - Vector2i(1, 0), n - Vector2i(0, 1), n - Vector2i(1, 1)]:
		if not is_open_country(c):
			return true
	return false


## A block's data with every building and thing stood on the ground where it is. (A
## "level" block needs none of this: everything in it stands on its one pad.) Long thin
## things such as fences and hedges are cut into short pieces that step down a slope.
func _on_land(k: Vector2i) -> Dictionary:
	var cell: Dictionary = cell_at(k)
	if cell["level"]:
		if not _square_has_hole(k):
			return cell["block"]
		if not cell.has("on_land"):          # (a level square a line's opening reaches: its buildings kept out of it, item 352)
			var o0 := origin(k)
			var lb: Dictionary = cell["block"].duplicate(true)
			lb["buildings"] = (lb.get("buildings", []) as Array).filter(func(b): return not _building_off_hole(o0, b))
			cell["on_land"] = lb
		return cell["on_land"]
	if not cell.has("on_land"):
		var o := origin(k)
		var block: Dictionary = cell["block"].duplicate(true)
		var buildings: Array = []
		for b in block.get("buildings", []):
			var p: Array = b.get("pos", [0, 0, 0])
			var size: Array = b.get("size", [10, 4, 10])
			var long := 0 if size[0] >= size[2] else 2
			var pieces := 1
			if not b.get("enterable", false) and not _wants_pad(b) and float(p[1]) <= 0.5 and size[long] > FENCE_PIECE * 1.2:
				pieces = ceili(size[long] / FENCE_PIECE)
			for n in pieces:
				var piece: Dictionary = b if pieces == 1 else b.duplicate(true)
				var at: Array = [p[0], p[1], p[2]]
				if pieces > 1:
					var part: Array = size.duplicate()
					part[long] = size[long] / pieces
					at[long] = p[long] - size[long] * 0.5 + part[long] * (n + 0.5)
					piece["size"] = part
					piece["id"] = "%s_%d" % [b.get("id", "piece"), n]
				at[1] = p[1] + height(o.x + at[0], o.z + at[2]) - o.y
				piece["pos"] = at
				piece["on_pad"] = _wants_pad(b)
				if _building_off_hole(o, piece):
					continue
				buildings.append(piece)
		block["buildings"] = buildings
		for item in block.get("entities", []):
			var p: Array = item.get("pos", [0, 0, 0])
			item["pos"] = [p[0], p[1] + height(o.x + p[0], o.z + p[2]) - o.y, p[2]]
		cell["on_land"] = block
	return cell["on_land"]


## Item 352: a block's buildings are not put up in a line's opening in the ground (a station's stair well, its
## lift's shaft and glass box, a tunnel's mouth), nor within HOLE_KEEP of one: a long wall or fence is cut there
## (its FENCE_PIECE pieces that meet the opening are left out), a building's side is drawn back clear of it (a
## works yard's shed reached 0.5 m into a well), and one that would lose more than half is left out.
## (A works yard's west fence crossed South Ditch's right stair and ran through its lift's box, Windows 202.)
## Made fault --station-break=built: they are put up anyway (tools/station.gd's "built" FAILS).
const HOLE_KEEP := 0.2
const HOLE_THIN := 1.0          # a building no thicker than this is a wall or a fence: its pieces in an opening are left out
var _built_break := OS.get_cmdline_user_args().has("--station-break=built")
func _building_off_hole(o: Vector3, b: Dictionary) -> bool:
	var p: Array = b.get("pos", [0, 0, 0])
	var size: Array = b.get("size", [10, 4, 10])
	var h := building_in_hole(o.x + float(p[0]), o.z + float(p[2]), float(size[0]) * 0.5, float(size[2]) * 0.5)
	if h.is_empty() or _built_break:
		return false
	if minf(float(size[0]), float(size[2])) > HOLE_THIN:
		# a building, not a fence: its side towards the opening drawn back clear of it (square to the world, so
		# by the opening's bounding box), the least of the four ways; left out only if half of it would go
		var r: Rect2 = (h["aabb"] as Rect2).grow(HOLE_KEEP + 0.05)
		var x := o.x + float(p[0])
		var z := o.z + float(p[2])
		var hx := float(size[0]) * 0.5
		var hz := float(size[2]) * 0.5
		var best := [INF, 0, 0.0]          # [cut, axis (0 x, 2 z), which way the middle moves]
		for c: Array in [[x + hx - r.position.x, 0, -1.0], [r.end.x - (x - hx), 0, 1.0], [z + hz - r.position.y, 2, -1.0], [r.end.y - (z - hz), 2, 1.0]]:
			if float(c[0]) > 0.0 and float(c[0]) < float(best[0]):
				best = c
		var axis: int = best[1]
		if float(best[0]) < float(size[axis]) * 0.5:
			var ns: Array = size.duplicate()
			var np: Array = p.duplicate()
			ns[axis] = float(size[axis]) - float(best[0])
			np[axis] = float(p[axis]) + float(best[2]) * float(best[0]) * 0.5
			b["size"] = ns
			b["pos"] = np
			stats["buildings_drawn_off_holes"] = int(stats.get("buildings_drawn_off_holes", 0)) + 1
			return false
	stats["buildings_left_off_holes"] = int(stats.get("buildings_left_off_holes", 0)) + 1
	return true


## The line's opening an upright box (middle x, z in the world, half sizes hx, hz, square to the world) stands in,
## or within HOLE_KEEP of; {} if none. (tools/station.gd's "built" asks it of every block's buildings.)
func building_in_hole(x: float, z: float, hx: float, hz: float, keep := HOLE_KEEP) -> Dictionary:
	if ways == null or ways.lines == null:
		return {}
	if not ways.lines.land.is_valid():
		ways.lines.land = height          # (as ground_holes: the lines learn the land the first time they are asked)
	ways.lines._make(cell_size)
	var me := Rect2(x - hx, z - hz, hx * 2.0, hz * 2.0)
	for h: Dictionary in ways.lines.holes:
		if not (h["aabb"] as Rect2).grow(keep).intersects(me):
			continue
		var d: Vector2 = Vector2(x, z) - (h["c"] as Vector2)
		var ax: Vector2 = h["ax"]
		var az: Vector2 = h["az"]
		var hh: Vector2 = (h["half"] as Vector2) + Vector2(keep, keep)
		# two rectangles meet unless one of their four sides' directions parts them
		if absf(d.x) > hx + absf(ax.x) * hh.x + absf(az.x) * hh.y:
			continue
		if absf(d.y) > hz + absf(ax.y) * hh.x + absf(az.y) * hh.y:
			continue
		if absf(d.dot(ax)) > hh.x + hx * absf(ax.x) + hz * absf(ax.y):
			continue
		if absf(d.dot(az)) > hh.y + hx * absf(az.x) + hz * absf(az.y):
			continue
		return h
	return {}


## Does any line's opening reach square k? (A level square's block is shared, so it is copied only then.)
func _square_has_hole(k: Vector2i) -> bool:
	if ways == null or ways.lines == null:
		return false
	if not ways.lines.land.is_valid():
		ways.lines.land = height
	ways.lines._make(cell_size)
	var sq := Rect2(k.x * cell_size - cell_size * 0.5, k.y * cell_size - cell_size * 0.5, cell_size, cell_size).grow(HOLE_KEEP)
	for h: Dictionary in ways.lines.holes:
		if (h["aabb"] as Rect2).intersects(sq):
			return true
	return false


## "scatter" in a block file plants many of one thing at random. The same seed gives the
## same result on every machine, and each cell of the map gets its own arrangement.
##   "scatter": [ { "kind": "tree", "count": 40, "area": [-40, -40, 40, 40], "gap": 4,
##                  "height": [5, 9], "seed": 1, "leaves": ["#3f6b3a", "#4a7a40"],
##                  "clear": [[x, z, radius], [x0, z0, x1, z1], ...],      (circles and rectangles kept empty)
##                  "anywhere": true,                                      (see below; leave it out)
##                  "models": ["models/tree_oak.glb", ...] } ]              (see _plant_trees)
func _scatter(k: Vector2i, root: Node3D) -> void:
	for s in cell_at(k)["block"].get("scatter", []):
		var kind := str(s.get("kind", "tree"))
		if kind == "thing" or kind == "hedge":
			continue                             # street things: stood with the rest of them (see _scattered_things)
		if kind == "land":
			continue                             # what a square of open country is (land_at): its ground's colour
		if kind != "tree":
			push_warning("City: scatter kind '%s' is not known." % s.get("kind"))
			continue
		_plant_trees(k, root, scatter_spots(k, s), s)


## Where one "scatter" entry puts its things in one cell: [[foot, height, turn], ...], with
## foot relative to the cell's origin. Always the same for the same cell and seed.
## Nothing is planted where the block has stood something else: in or against a building,
## a wall or a hedge, on a car or a prop, by a lamp, in a doorway, on ground painted as
## anything but grass (a car park, a drive, a track; a paint entry that is not green but
## can be planted says "plant": true), or out on a pavement that has a road.
## "clear" is for what the block's data cannot show; "anywhere": true turns all of this off.
func scatter_spots(k: Vector2i, s: Dictionary) -> Array:
	if str(s.get("kind", "tree")) != "tree":
		return []
	var by_rule: bool = s.has("where") or s.has("lands")      # (Windows 28: "count" tries, five draws each)
	if by_rule and (not _in_lands(s, k) or not lands_here(k)):
		return []
	var o := origin(k)
	var taken: Array = [] if s.get("anywhere", false) else _taken(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(s.get("seed", 0)) * 83492791)
	var area: Array = s.get("area", [-40, -40, 40, 40])
	var gap := float(s.get("gap", 4.0))
	var tall: Array = s.get("height", [5, 9])
	var spots: Array = []
	for attempt in int(s.get("count", 10)) * (1 if by_rule else 6):
		if spots.size() >= int(s.get("count", 10)):
			break
		var x := rng.randf_range(area[0], area[2])
		var z := rng.randf_range(area[1], area[3])
		var keep := 0.0
		var high := 0.0
		var turn := 0.0
		if by_rule:                              # all five drawn, whether the tree stands or not
			keep = rng.randf()
			high = rng.randf_range(tall[0], tall[1])
			turn = rng.randf() * TAU
		var ok := true
		for c in s.get("clear", []):
			if c.size() >= 4:
				if x > minf(c[0], c[2]) and x < maxf(c[0], c[2]) and z > minf(c[1], c[3]) and z < maxf(c[1], c[3]):
					ok = false
			elif Vector2(x - c[0], z - c[1]).length() < float(c[2]):
				ok = false
		for spot in spots:
			if Vector2(x - spot[0].x, z - spot[0].z).length() < gap:
				ok = false
		for r: Rect2 in taken:
			if r.has_point(Vector2(x, z)):
				ok = false
				break
		if ok and not s.get("anywhere", false) and on_way_strip(k, x, z):
			ok = false
		var y := height(o.x + x, o.z + z)
		if by_rule:
			if ok and y > water_of(k) + 0.3 and keep < where_share(s, k, x, z):
				if s.has("_blend") and tall[1] > tall[0]:
					# Keep each pine's percentile and the same random sequence across the stand.
					var blend: Array = s["_blend"]
					var b: Array = blend[0]
					var dx := minf((k.x - b[0] + 0.5) * cell_size + x, (b[2] - k.x + 0.5) * cell_size - x)
					var dz := minf((k.y - b[1] + 0.5) * cell_size + z, (b[3] - k.y + 0.5) * cell_size - z)
					var outside := remap(high, tall[0], tall[1], blend[2][0], blend[2][1])
					high = lerpf(outside, high, smoothstep(0.0, blend[1], minf(dx, dz)))
				spots.append([Vector3(x, y - o.y, z), high, turn])
		elif ok and y > water_of(k) + 0.3:
			spots.append([Vector3(x, y - o.y, z), rng.randf_range(tall[0], tall[1]), rng.randf() * TAU])
	return spots


## The parts of a cell where a scatter plants nothing (see scatter_spots), as rectangles
## from the cell's middle. Worked out once for each cell.
func _taken(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("taken"):
		return cell["taken"]
	var block: Dictionary = cell["block"]
	var out: Array = []
	for b in block.get("buildings", []):
		var p: Array = b.get("pos", [0, 0, 0])
		var size: Array = b.get("size", [10, 4, 10])
		if float(p[1]) > 3.0:
			continue                             # a canopy: a tree can stand under it
		var room := SCATTER_ROOM if minf(size[0], size[2]) >= 1.0 else SCATTER_ROOM * 0.75
		out.append(Rect2(p[0] - size[0] * 0.5, p[2] - size[2] * 0.5, size[0], size[2]).grow(room))
		if b.get("enterable", false):
			for w in MapBuilder._walls(Vector3(size[0], 0, size[2])):
				for op in b.get("openings", []):
					if str(op.get("wall", "south")) != w["name"] or float(op.get("sill", 0.0)) > 0.3:
						continue
					var way: Vector3 = (w["at"] as Vector3).normalized()
					var mid: Vector3 = Vector3(p[0], 0, p[2]) + w["at"] + (w["along"] as Vector3) * float(op.get("center", 0)) + way * SCATTER_DOOR * 0.5
					var half := float(op.get("width", 1.4)) * 0.5 + SCATTER_ROOM
					var span := Vector2(half, SCATTER_DOOR * 0.5) if absf(way.z) > 0.5 else Vector2(SCATTER_DOOR * 0.5, half)
					out.append(Rect2(Vector2(mid.x, mid.z) - span, span * 2.0))
	for e in block.get("entities", []):
		var p: Array = e.get("pos", [0, 0, 0])
		var def: Dictionary = Mods.defs.get(str(e.get("id", "")), {})
		var reach := 3.0 if def.has("body") else 1.2      # a vehicle, or a prop
		if def.get("size") is Array:
			reach = maxf(reach, maxf(float(def["size"][0]), float(def["size"][2])) * 0.5 + 0.6)
		out.append(Rect2(p[0] - reach, p[2] - reach, reach * 2.0, reach * 2.0))
	for p in block.get("lamps", []):
		out.append(Rect2(p[0] - 1.0, p[1] - 1.0, 2.0, 2.0))
	if block.get("street_things", []) is Array:
		for t in block.get("street_things", []):
			if t is Array and t.size() >= 3:
				out.append(Rect2(float(t[1]) - 1.5, float(t[2]) - 1.5, 3.0, 3.0))
	for q in block.get("paint", []):
		var c := _rgb(q.get("color", "#808080"))
		if q.get("plant", c.g > maxf(c.r, c.b) * 1.08):
			continue                             # grass, or paint that says "plant": true (peat, a crop)
		var p: Array = q.get("pos", [0, 0, 0])
		var size: Array = q.get("size", [1, 0, 1])
		out.append(Rect2(p[0] - size[0] * 0.5, p[2] - size[2] * 0.5, size[0], size[2]).grow(0.3))
	var edge := cell_size * 0.5 - ROAD_HALF - (BACK_LINE + 0.6)      # the pavement, from its back line out
	var far := cell_size                                             # (well past the cell)
	for side in 4:
		if not _side_has_road(k, side):
			continue
		match side:
			0: out.append(Rect2(-far, -far, far - edge, far * 2.0))
			1: out.append(Rect2(edge, -far, far - edge, far * 2.0))
			2: out.append(Rect2(-far, -far, far * 2.0, far - edge))
			3: out.append(Rect2(-far, edge, far * 2.0, far - edge))
	if street_corners_kept:
		for corner in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:      # a street that turns or ends at the cell's corner, along none of its sides
			if _side_has_road(k, corner.x) or _side_has_road(k, 2 + corner.y):
				continue
			if roads.get(k + corner, []).any(func(n: Vector2i): return n.y != Ways.ROW and not is_way(k + corner, n)):      # (a way keeps its own room: on_way_strip)
				var at := (Vector2(corner) - Vector2(0.5, 0.5)) * cell_size
				var room := cell_size * 0.5 - edge
				out.append(Rect2(at - Vector2(room, room), Vector2(room, room) * 2.0))
	cell["taken"] = out
	return out


## Is a place (from the cell's middle) on or beside a way (see core/ways.gd), so that a
## scatter plants nothing there? "Beside" is within half the way's width plus WAY_ROOM of
## its middle line, decks included (a tree would stand up through the bridge). The ways
## of the eight squares round this one count too: a way often runs along a square's edge,
## and a scatter's "area" can reach past it. Worked out once for each cell.
## J6 (Ada's junction rule, Iteration 135; Iteration 162): a block's things are kept out of a
## way's `outer + KEEP_OFF_WAY` (its lanes, shoulder, kerb and pavement, and half a metre more),
## where that reaches further than WAY_ROOM past its strip: the scatter's trees and hedges, the
## block's ring of lamps and lot lamps (lamp_spots), the street mix and the roadside runs
## (street_things). `keep_off_ways` false is the rule switched off (tools/tighten.gd's made fault).
func on_way_strip(k: Vector2i, x: float, z: float) -> bool:
	var p := Vector2(x, z)
	for band: Array in _way_bands(k):
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, band[0], band[1])) < (band[3] if keep_off_ways else band[2]):
			return true
	return false


## Is a place (from square k's middle) one J6 keeps a block's lamps and street things off?
## Never with the rule off (they stand where they did before it).
func kept_off_way(k: Vector2i, x: float, z: float) -> bool:
	if not keep_off_ways:
		return false
	if on_way_strip(k, x, z):
		return true
	return ways != null and ways.in_drawn_ground(Vector3(k.x * cell_size + x, 0.0, k.y * cell_size + z))      # N9's keep-out: a drawn junction's ground and half a metre more; its slots stand its things


## The middle lines of the ways near a cell, from its middle, as [a, b, reach, keep out]
## (see on_way_strip): reach is half the width and WAY_ROOM; keep out is J6's, the larger.
func _way_bands(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("taken_ways"):
		return cell["taken_ways"]
	var out: Array = []
	if ways != null:
		var mid := Vector2(k.x * cell_size, k.y * cell_size)
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for st: Dictionary in ways.strips(k + Vector2i(dx, dz)):
					var line: PackedVector3Array = st["line"]
					var half := float(st["width"]) * 0.5
					var look: Dictionary = ways.look_of(str(st["kind"]))
					var wider: float = ways.shoulder_of(st, look) - ways.shoulder_of({}, look)      # (a way's own shoulder over its look's: a hedge keeps as far from its paving as from any other way's)
					out.append([Vector2(line[0].x, line[0].z) - mid, Vector2(line[1].x, line[1].z) - mid, half + wider + WAY_ROOM, half + maxf(wider + WAY_ROOM, ways.outside_of(st, str(st["kind"])) + KEEP_OFF_WAY)])
	cell["taken_ways"] = out
	return out


## The full path of a model named in a block or map file. "mod:file" looks in that mod;
## anything else is looked for in `dir` (the folder of the mod the block came from).
func model_path(ref: String, dir: String) -> String:
	var mod := Mods.dir_of(ref.get_slice(":", 0)) if ref.contains(":") else ""
	return mod.path_join(ref.get_slice(":", 1)) if mod != "" else dir.path_join(ref)


## A model flattened for drawing in batches (see batch.gd). Made once and kept; null if
## the file is missing.
func flat_model(path: String, o: Dictionary = {}) -> ArrayMesh:
	if o == TREE_FLAT:
		_flat_trees[path] = true
	if not _flat.has(path):
		var model: Node3D = Mods.model(path)
		_flat[path] = Batch.flatten(model, o)
		if model:
			model.free()
		else:
			push_warning("City: model '%s' not found; a plain stand-in is drawn." % path)
	return _flat[path]


## The kinds of tree one "scatter" entry plants: [{path, leaves, width}, ...]. Tree number
## n is kind n % size on every machine, so everyone (and the far view) sees the same wood.
func tree_kinds(k: Vector2i, s: Dictionary) -> Array:
	var dir := str(cell_at(k)["block"].get("mod_dir", Mods.dir_of("base")))
	var kinds: Array = []
	var models: Array = s.get("models", map.get("tree_models", TREE_MODELS))
	for m in (models if not models.is_empty() else TREE_MODELS):
		var d: Dictionary = m if m is Dictionary else {"model": m}
		kinds.append({
			"path": model_path(str(d.get("model", "")), dir),
			"leaves": d.get("leaves", s.get("leaves", ["#3f6b3a", "#4a7a40", "#356034"])),
			"width": float(d.get("width", 1.0)),
		})
	return kinds


## The leaf colour of tree number n of a scatter.
func tree_tint(kinds: Array, n: int) -> Color:
	var leaves: Array = kinds[n % kinds.size()]["leaves"]
	@warning_ignore("integer_division")
	return Color.from_string(str(leaves[(n / kinds.size()) % leaves.size()]), Color.DARK_GREEN)


## Trees. Each is one of the scatter's models, scaled to the tree's height, turned its own
## way, a little fatter or thinner than the next, and given its own leaf colour. All the
## trees of one kind in a block are a single draw. Trunks are solid.
##   "models": ["models/tree_oak.glb",
##              {"model": "base:models/tree_pine.glb", "leaves": ["#27503a"], "width": 1.1}]
## A model is built at any height (the game scales it), with its foot at 0 and material
## roles "bark", "leaves" and "leaves_dark"; the two leaf roles take the tree's colour.
var plant_old_order := false


func _plant_trees(k: Vector2i, root: Node3D, spots: Array, s: Dictionary) -> void:
	if spots.is_empty():
		return
	var body := StaticBody3D.new()
	var group_no := 1                    # a block with several scatters has "Trees", "Trees2", ... (two children of one name would have the second renamed to nothing readable)
	while root.has_node("Trees" if group_no == 1 else "Trees%d" % group_no):
		group_no += 1
	body.name = "Trees" if group_no == 1 else "Trees%d" % group_no
	if plant_old_order:
		root.add_child(body)             # only tools/forest_plant.gd --plant-break: the old order, which must fail
	var kinds := tree_kinds(k, s)
	var batches: Array = []              # per kind: [transforms, leaf colours]
	for kind in kinds:
		batches.append([[], []])
	var plain: Array = []                # trees whose model is missing
	for n in spots.size():
		var foot: Vector3 = spots[n][0]
		var h: float = spots[n][1]
		var kind: Dictionary = kinds[n % kinds.size()]
		var mesh := flat_model(kind["path"], TREE_FLAT)
		_trunk(body, foot, h)
		if mesh == null:
			plain.append(spots[n])
			continue
		var grow: float = h / mesh.get_aabb().end.y
		var wide: float = grow * kind["width"] * (0.86 + 0.28 * fposmod(sin(n * 12.9898 + h) * 43758.5453, 1.0))
		batches[n % kinds.size()][0].append(Transform3D(Basis(Vector3.UP, spots[n][2]).scaled(Vector3(wide, grow, wide)), foot))
		batches[n % kinds.size()][1].append(tree_tint(kinds, n))
	for i in kinds.size():
		if batches[i][0].is_empty():
			continue
		var mmi := Batch.many(flat_model(kinds[i]["path"], TREE_FLAT), batches[i][0], batches[i][1])
		mmi.name = "Kind%d" % i
		body.add_child(mmi)
	if not plain.is_empty():
		_plain_trees(body, plain, s)
	if not plant_old_order:
		root.add_child(body)             # last: a body that goes in whole costs 10 ms a tile, trunk by trunk in the world 60 (item 840)


## The part of a tree you can walk into.
func _trunk(body: Node3D, foot: Vector3, h: float) -> void:
	var trunk_h := h * 0.42
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.4, trunk_h + 0.6, 0.4)
	cs.shape = bs
	cs.position = foot + Vector3.UP * (trunk_h * 0.5 - 0.3)
	body.add_child(cs)


## Trees as three boxes each, for when a tree model cannot be found.
func _plain_trees(body: Node3D, spots: Array, s: Dictionary) -> void:
	var box := BoxMesh.new()
	var leaves: Array = s.get("leaves", ["#3f6b3a", "#4a7a40", "#356034"])
	var groups: Array = [[]]             # [0] trunks, then one list per leaf colour
	for c in leaves:
		groups.append([])
	for n in spots.size():
		var foot: Vector3 = spots[n][0]
		var h: float = spots[n][1]
		var turn := Basis(Vector3.UP, spots[n][2])
		var trunk_h := h * 0.42
		groups[0].append(Transform3D(turn.scaled(Vector3(0.34, trunk_h + 0.6, 0.34)), foot + Vector3.UP * (trunk_h * 0.5 - 0.3)))
		var w := h * 0.48
		var shade: Array = groups[1 + n % leaves.size()]
		shade.append(Transform3D(turn.scaled(Vector3(w, h * 0.36, w)), foot + Vector3.UP * (trunk_h + h * 0.16)))
		shade.append(Transform3D(Basis(Vector3.UP, spots[n][2] + 0.7).scaled(Vector3(w * 0.62, h * 0.3, w * 0.62)), foot + Vector3.UP * (trunk_h + h * 0.45)))
	for g in groups.size():
		var list: Array = groups[g]
		if list.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = box
		mm.instance_count = list.size()
		for i in list.size():
			mm.set_instance_transform(i, list[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = MapBuilder._mat(s.get("trunk", "#5b4632") if g == 0 else leaves[g - 1])
		body.add_child(mmi)


## Heights over one cell (plus `extra` squares past each edge), relative to the cell's pad.
## Returns [points_per_side, PackedFloat32Array].
func _height_grid(k: Vector2i, extra: int) -> Array:
	# Worked out once, at the widest anything asks for, and kept: the mesh, the surface
	# you stand on and the route-finding all read the same numbers.
	var widest := 3
	var cell: Dictionary = cell_at(k)
	var wide := int(cell_size / STEP) + 1 + widest * 2
	if not cell.has("heights"):
		var all := PackedFloat32Array()
		all.resize(wide * wide)
		cell["heights"] = _height_rows(k, all, wide, 0, wide)
		cell.erase("heights_half")
	var kept: PackedFloat32Array = cell["heights"]
	if extra == widest:
		return [wide, kept]
	var n := int(cell_size / STEP) + 1 + extra * 2
	var skip := widest - extra
	var out := PackedFloat32Array()
	out.resize(n * n)
	for j in n:
		for i in n:
			out[j * n + i] = kept[(j + skip) * wide + i + skip]
	return [n, out]


## Rows `from` up to `to` of a cell's heights (see _height_grid, whose widest grid this fills).
func _height_rows(k: Vector2i, all: PackedFloat32Array, wide: int, from: int, to: int) -> PackedFloat32Array:
	var widest := (wide - int(cell_size / STEP) - 1) >> 1
	var base: float = cell_at(k)["pad"]
	var x0 := k.x * cell_size - cell_size * 0.5 - widest * STEP
	var z0 := k.y * cell_size - cell_size * 0.5 - widest * STEP
	for j in range(from, to):
		for i in wide:
			all[j * wide + i] = height(x0 + i * STEP, z0 + j * STEP) - base
	return all


## The model files square k's building and things will need that are not read yet; each one
## asked for on another thread.
func _models_want(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	var block: Dictionary = cell["block"]
	BlockScene.request(block)
	var paths: Array = []
	var dir := str(map.get("mod_dir", Mods.dir_of("base")))
	if map.get("street_lamps", true):        # (as _street_lamps decides)
		if block.get("pavement_ring", true):
			paths.append(model_path(str(map.get("lamp_model", "base:models/lamp_post.glb")), dir))
		if not block.get("lamps", []).is_empty():
			paths.append(model_path(str(map.get("lot_lamp_model", "base:models/lamp_lot.glb")), dir))
	if ways != null and ways.in_cell.has(k):  # the lamps along the ways that cross it (core/ways.gd, build)
		var kinds := {}
		for s: int in ways.in_cell[k]:
			kinds[str(ways.list[ways.seg_way[s]]["kind"])] = true
		for kind: String in kinds:
			for spec in ways.look_of(kind).get("lamps", []):
				if spec is Dictionary and str(spec.get("model", "")) != "":
					paths.append(model_path(str(spec["model"]), dir))
	if ways != null and ways.lines != null and not get("lines_box_off"):   # the metro's box and portals (core/lines.gd, models_in; item 114)
		if not ways.lines.land.is_valid():
			ways.lines.land = height
		paths.append_array(ways.lines.models_in(k, cell_size))
	for s in block.get("scatter", []):
		if str(s.get("kind", "tree")) == "tree":
			for kind: Dictionary in tree_kinds(k, s):
				paths.append(kind["path"])
	var ids: Array = []
	for e in block.get("entities", []):
		ids.append(str(e.get("id", "")))
	for b in block.get("buildings", []):
		if b.get("enterable", false):
			for e in b.get("interior", []):
				ids.append(str(e.get("id", "")))
	paths.append_array(_thing_models(ids))
	var out: Array = []
	for p: String in paths:
		if not _flat.has(p) and not out.has(p):
			Mods.model_request(p)
			out.append(p)
	return out


## The model files of the things with these ids (their definitions' "model").
func _thing_models(ids: Array) -> Array:
	var out: Array = []
	for id in ids:
		var def: Dictionary = Mods.defs.get(str(id), {})
		var p := ""
		var m := str(def.get("model", ""))
		if m.get_extension().to_lower() in ["glb", "gltf"]:
			p = str(def.get("mod_dir", "")).path_join(m)
		elif def.has("figure"):              # a vehicle wears a figure (core/figure.gd, build)
			var fid := str(def["figure"])
			var fig: Dictionary = Mods.data("figures").get(fid, {})
			if fig.has("model"):
				p = Mods.dir_of(fid.get_slice(":", 0)).path_join(str(fig["model"]))
		if p != "" and not out.has(p):
			out.append(p)
	return out


## Copies of everything square k's heights are read from (see the note above), the caches made first.
func _heights_snap(k: Vector2i) -> Dictionary:
	var t0 := Time.get_ticks_usec()
	var t_cache := 0
	var t_ways := 0
	var wide := int(cell_size / STEP) + 1 + 6
	var near := {}
	var segs := {}
	for j in range(-1, 2):
		for i in range(-1, 2):
			var q := k + Vector2i(i, j)
			var cell = cells.get(q)
			if cell == null and has_country:
				cell = cell_at(q)
			var e := {"c": PackedFloat64Array([corner_height(q), corner_height(q + Vector2i(1, 0)), corner_height(q + Vector2i(0, 1)), corner_height(q + Vector2i(1, 1))]),
				"water": water_of(q), "bank": _lake_banks.get(q), "cell": null, "grid": null, "earth": null}
			if cell != null:
				var tc := Time.get_ticks_usec()
				if cell["rough"] > 0.0 and not cell.has("rough_at"):
					_make_rough(q)
				if not cell["level"] and not cell.has("pads"):
					_make_pads(q)
				t_cache += Time.get_ticks_usec() - tc
				var own := {"level": cell["level"], "pad": float(cell["pad"]), "rough": float(cell["rough"])}
				if cell.has("rough_at"):
					own["rough_at"] = cell["rough_at"]
				if cell.has("pads"):
					own["pads"] = (cell["pads"] as Array).duplicate()
					own["pad_grid"] = (cell["pad_grid"] as Array).duplicate()
				e["cell"] = own
			if earth != null and earth.touch.has(q):
				var plan: Array = earth.shape_copy(q)
				if not (plan[1] as Array).is_empty():
					e["earth"] = plan
			if ways != null and ways.near.has(q) and not fault_heights:
				var tw := Time.get_ticks_usec()
				var got: Array = ways.shape_copy(q)
				t_ways += Time.get_ticks_usec() - tw
				if not (got[0] as Array).is_empty():
					e["grid"] = got[0]
					segs.merge(got[1])
			near[q] = e
	var all_ms := (Time.get_ticks_usec() - t0) / 1000.0
	if all_ms > float(stats.get("snap_most_ms", 0.0)):   # (item 537: the main thread's share of a square's heights, by part)
		stats["snap_most_ms"] = all_ms
		stats["snap_most"] = "%s: caches (rough, pads) %.1f ms, ways' shape copies %.1f ms, the rest %.1f ms" % [str(k), t_cache / 1000.0, t_ways / 1000.0, all_ms - (t_cache + t_ways) / 1000.0]
	return {"k": k, "cs": cell_size, "wide": wide, "base": float(cell_at(k)["pad"]), "near": near, "segs": segs, "noise": _noise.duplicate()}


## A square's heights from a job's copies alone: what _height_rows works out on the main
## thread, number for number (tools/heights.gd holds the two the same). Runs on another thread.
static func _heights_job(job: Dictionary) -> void:
	var began := Time.get_ticks_usec()
	var cs: float = job["cs"]
	var k: Vector2i = job["k"]
	var wide: int = job["wide"]
	var base: float = job["base"]
	var near: Dictionary = job["near"]
	var segs: Dictionary = job["segs"]
	var noise: FastNoiseLite = job["noise"]
	var widest := (wide - int(cs / STEP) - 1) >> 1
	var x0 := k.x * cs - cs * 0.5 - widest * STEP
	var z0 := k.y * cs - cs * 0.5 - widest * STEP
	var out := PackedFloat32Array()
	out.resize(wide * wide)
	for j in wide:
		for i in wide:
			var x := x0 + i * STEP
			var z := z0 + j * STEP
			var q := Vector2i(roundi(x / cs), roundi(z / cs))
			var u := x - q.x * cs
			var v := z - q.y * cs
			var e: Dictionary = near[q]
			var shaped: bool = e["earth"] != null
			if shaped:                             # (Earthworks.fast_at, written out: this loop is the job's whole cost)
				var plan_e: Array = e["earth"]
				var fast: PackedFloat32Array = plan_e[2]
				var fc: Vector2 = plan_e[3]
				var fs: float = plan_e[4]
				var fixed := fast[clampi(int((q.y * cs + v - fc.y) / fs), 0, Earthworks.TILES - 1) * Earthworks.TILES + clampi(int((q.x * cs + u - fc.x) / fs), 0, Earthworks.TILES - 1)]
				if is_inf(fixed):
					shaped = false
				elif not is_nan(fixed):
					out[j * wide + i] = (Ways.shape_from(e["grid"], segs, cs, q, q.x * cs + u, q.y * cs + v, fixed) if e["grid"] != null else fixed) - base
					continue
			var c: PackedFloat64Array = e["c"]     # (64-bit, as the city keeps its corners: 32 would not give the same numbers)
			var h: float
			if shaped:                             # (as _block_height, number for number)
				var plan: Array = e["earth"]
				var tb := Earthworks.bare_t(plan, q.x * cs + u, q.y * cs + v)
				if tb > 0.0 and e["cell"] != null and e["cell"]["rough"] > 0.0:
					var plain := _block_of(cs, u, v, e["cell"], _land_of(cs, q, u, v, c[0], c[1], c[2], c[3], null, e["water"], noise, e["bank"]))
					h = plain if tb >= 1.0 else lerpf(_block_of(cs, u, v, e["cell"], _land_of(cs, q, u, v, c[0], c[1], c[2], c[3], e["cell"], e["water"], noise, e["bank"])), plain, tb)
				else:
					h = _block_of(cs, u, v, e["cell"], _land_of(cs, q, u, v, c[0], c[1], c[2], c[3], e["cell"], e["water"], noise, e["bank"]))
				h = Earthworks.shape_from(plan, q.x * cs + u, q.y * cs + v, h)
			else:
				h = _block_of(cs, u, v, e["cell"], _land_of(cs, q, u, v, c[0], c[1], c[2], c[3], e["cell"], e["water"], noise, e["bank"]))
			if e["grid"] != null:
				h = Ways.shape_from(e["grid"], segs, cs, q, q.x * cs + u, q.y * cs + v, h)
			out[j * wide + i] = h - base
	job["out"] = out
	job["ms"] = (Time.get_ticks_usec() - began) / 1000.0


## The ground as loose triangles, in the cell's own coordinates.
func _ground_faces(k: Vector2i, extra: int) -> PackedVector3Array:
	var grid := _height_grid(k, extra)
	var n: int = grid[0]
	var h: PackedFloat32Array = grid[1]
	var start := -cell_size * 0.5 - extra * STEP
	var faces := PackedVector3Array()
	faces.resize((n - 1) * (n - 1) * 6)
	var f := 0
	for j in n - 1:
		for i in n - 1:
			var a := Vector3(start + i * STEP, h[j * n + i], start + j * STEP)
			var b := Vector3(start + (i + 1) * STEP, h[j * n + i + 1], start + j * STEP)
			var c := Vector3(start + (i + 1) * STEP, h[(j + 1) * n + i + 1], start + (j + 1) * STEP)
			var d := Vector3(start + i * STEP, h[(j + 1) * n + i], start + (j + 1) * STEP)
			faces[f] = a
			faces[f + 1] = b
			faces[f + 2] = c
			faces[f + 3] = a
			faces[f + 4] = c
			faces[f + 5] = d
			f += 6
	return faces


## The ground of one cell: what you see, and its painted streets.
func _build_terrain(k: Vector2i, root: Node3D, made = null, look = null) -> void:
	var cell: Dictionary = cell_at(k)
	var block: Dictionary = cell["block"]
	if made == null:                        # (the points not made on a thread already: _ground_job)
		var job := {"h": _height_grid(k, 3)[1], "cs": cell_size}
		_ground_job(job)
		made = job["out"]
	var verts: PackedVector3Array = made[0]
	var normals: PackedVector3Array = made[1]
	var side := int(cell_size / STEP) + 1
	# Which corners make which triangle is the same for every block: worked out once.
	if _ground_indices.size() != (side - 1) * (side - 1) * 6:
		_ground_indices.resize((side - 1) * (side - 1) * 6)
		var f := 0
		for j in side - 1:
			for i in side - 1:
				var a := j * side + i
				_ground_indices[f] = a
				_ground_indices[f + 1] = a + 1
				_ground_indices[f + 2] = a + side + 1
				_ground_indices[f + 3] = a
				_ground_indices[f + 4] = a + side + 1
				_ground_indices[f + 5] = a + side
				f += 6
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = _ground_indices
	var holes := ground_holes(k)
	if not holes.is_empty():         # M5: the same squares left out of what is drawn
		var idx := PackedInt32Array()
		for q in _ground_indices.size() / 6:
			if not holes.has(q):
				idx.append_array(_ground_indices.slice(q * 6, q * 6 + 6))
		arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)

	var body := StaticBody3D.new()
	body.name = "Ground"
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _ground_material_of(look if look != null else _ground_look(k, block))
	body.add_child(mi)
	root.add_child(body)


## The ground's points and their normals from a square's widest heights (_height_grid's, 3
## squares past each edge): arithmetic only, so it runs on another thread (F5, core/baked.gd).
## The numbers are the ones _build_terrain worked out on the main thread until Iteration 197.
static func _ground_job(job: Dictionary) -> void:
	var h: PackedFloat32Array = job["h"]
	var cs: float = job["cs"]
	var side := int(cs / STEP) + 1
	var wide := side + 6
	var start := -cs * 0.5
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	verts.resize(side * side)
	normals.resize(side * side)
	for j in side:
		for i in side:
			var gi := (j + 3) * wide + (i + 3)
			verts[j * side + i] = Vector3(start + i * STEP, h[gi], start + j * STEP)
			normals[j * side + i] = Vector3(h[gi - 1] - h[gi + 1], STEP * 2.0, h[gi - wide] - h[gi + wide]).normalized()
	job["out"] = [verts, normals]


## M5 (the metro): which of square k's 2 m ground squares a line's hole leaves out, {quad
## index (row * squares a side + column): true}; {} for almost every square. Holes come from the
## map's lines only (core/lines.gd: a station's mouth, a portal).
func ground_holes(k: Vector2i) -> Dictionary:
	var w = get("ways")
	if w == null or w.lines == null:
		return {}
	if not w.lines.land.is_valid():
		w.lines.land = height
	var q: Dictionary = w.lines.holes_quads(k, cell_size, STEP)
	return {} if hole_off else q     # (the made fault: the stations and portals made as ever, the ground left whole)


## ...and what you stand on: the same triangles, made solid. (A piece of its own: see _build_step.)
func _build_ground_solid(k: Vector2i, root: Node3D) -> void:
	var shape := ConcavePolygonShape3D.new()
	var faces := _ground_faces(k, 0)
	var holes := ground_holes(k)
	if not holes.is_empty():         # M5: a line's hole leaves its 2 m squares out (their two triangles, in _ground_faces' order)
		var kept := PackedVector3Array()
		for q in faces.size() / 6:
			if not holes.has(q):
				kept.append_array(faces.slice(q * 6, q * 6 + 6))
		faces = kept
	shape.set_faces(faces)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	root.get_node("Ground").add_child(cs)


## Streets, pavements, centre lines and the block's own paint are drawn by the ground's
## material, so they follow every slope and never flicker.
func _ground_material(k: Vector2i, block: Dictionary) -> ShaderMaterial:
	return _ground_material_of(_ground_look(k, block))


## The ground's material made from its look (kept in a square's file: core/baked.gd, F5). The
## shader is the one every square shares; only the values are the square's own.
func _ground_material_of(look: Dictionary) -> ShaderMaterial:
	if _ground_shader == null:
		_ground_shader = Shader.new()
		_ground_shader.code = Look.with_snap(GROUND_SHADER)
		# The wear's picture belongs to the shader, not to each square's material: a kept square's file (core/baked.gd) holds plain values only.
		_ground_shader.set_default_texture_parameter("worn_image", load(WORN_IMAGE))
	var m := ShaderMaterial.new()
	m.shader = _ground_shader
	for p: String in look:
		m.set_shader_parameter(p, look[p])
	return m


## The values square k's ground material is given: its colours, which sides have roads, the
## lines and stops painted on them, the junctions and the block's paint. Plain values only.
func _ground_look(k: Vector2i, block: Dictionary) -> Dictionary:
	var m := {}
	var lot: String = block.get("ground_color", map.get("lot_color", "#77736b"))
	# Open country: its land's own colour, if it has one. So does a block that says "land_ground": true (the
	# PC's Windows 380: a square at a town's edge, a yard or a house stood in the field that was there, so it
	# does not show as a square of another green); its ground_color is for where the country has no land by rule.
	m["lot"] = (land_color(k, _rgb(lot)) if is_open_country(k) or block.get("land_ground", false) else _rgb(lot))
	m["verge"] = (_rgb(block.get("verge_color", map.get("verge_color", "#5f6e48"))))
	m["asphalt"] = (_rgb(map.get("road_color", "#3a3a3d")))
	m["pavement"] = (_rgb(map.get("pavement_color", "#8d8d88")))
	m["line"] = (_rgb(map.get("line_color", "#c9b037")))
	m["sand"] = (_rgb(map.get("sand_color", "#b9ad86")))
	m["ring"] = (1.0 if block.get("pavement_ring", true) else 0.0)
	m["half_size"] = (cell_size * 0.5)
	m["road_half"] = (ROAD_HALF)
	# The streets and sidewalks are worn by where they are on the map, so the wear runs on from square to square.
	# A map that says "worn_streets": false has them clean.
	m["worn"] = Vector4(k.x * cell_size, k.y * cell_size, 1.0 if map.get("worn_streets", true) else 0.0, 0.0)
	m["lot_half"] = (float(block.get("paint_reach", LOT)))      # ("paint_reach": 50 paints a block to its very edge)
	m["pad_y"] = (float(cell_at(k)["pad"]))
	m["water_y"] = (water_of(k))
	var sides := Vector4()
	for side in 4:
		sides[side] = 1.0 if _side_painted(k, side) else 0.0
	m["sides"] = (sides)
	var marked := Vector4()
	var beside := [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]
	for side in 4:
		var other = cells.get(k + beside[side])      # (open country has no pavement, made or not)
		marked[side] = 1.0 if sides[side] > 0.5 and block.get("pavement_ring", true) and other != null and other["block"].get("pavement_ring", true) else 0.0
	m["marked"] = (marked)
	# The lane that arrives along each side (traffic keeps right): west side northbound,
	# east side southbound, north side eastbound, south side westbound.
	var arriving := [[k + Vector2i(0, 1), k], [k + Vector2i(1, 0), k + Vector2i(1, 1)], [k, k + Vector2i(1, 0)], [k + Vector2i(1, 1), k + Vector2i(0, 1)]]
	var stops := Vector4()
	var mains := Vector4()
	for side in 4:
		if sides[side] > 0.5:
			var kind := line_at(arriving[side][0], arriving[side][1])
			stops[side] = 2.0 if kind == "stop" or kind == "light" else (1.0 if kind == "give_way" else 0.0)
			mains[side] = 1.0 if road_rank(arriving[side][0], arriving[side][1]) > 0 else 0.0
	m["stops"] = (stops)
	m["mains"] = (mains)
	var corners := Vector4()
	var which := [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]
	for c in 4:
		corners[c] = 1.0 if _corner_painted(which[c]) else 0.0
	m["junctions"] = (corners)
	var owned := Vector4()
	if ways != null and ways.junctions != null and ways.junction_paint:
		for c in 4:
			owned[c] = 1.0 if ways.junctions.records.get(which[c], {}).get("drawn", false) else 0.0
	m["owned"] = (owned)
	# The block's "paint": flat coloured rectangles, later ones on top.
	var rects := PackedVector4Array()
	var colours := PackedColorArray()
	var lines := PackedVector4Array()      # each slab's stripes, if it has them: (period, line width, 1 if they repeat along x, 0)
	for slab in block.get("paint", []):
		if rects.size() >= MAX_PAINT:
			push_warning("City: block '%s' has more than %d paint slabs; the rest are skipped." % [cell_at(k)["block_id"], MAX_PAINT])
			break
		var at: Array = slab.get("pos", [0, 0, 0])
		var size: Array = slab.get("size", [1, 0, 1])
		rects.append(Vector4(at[0], at[2], size[0] * 0.5, size[2] * 0.5))
		colours.append(_rgb(slab.get("color", "#8d8d88")))
		var st = slab.get("stripes")       # [period, line width]: lines across the slab's longer side, one every period, from its first edge (core/blocks/paint.gd)
		lines.append(Vector4(float(st[0]), float(st[1]), 1.0 if float(size[0]) >= float(size[2]) else 0.0, 0.0) if st is Array and st.size() >= 2 and float(st[0]) > 0.0 else Vector4())
		lines[-1].w = float(slab.get("feather", 0.0))
	m["rect_count"] = (rects.size())
	rects.resize(MAX_PAINT)
	colours.resize(MAX_PAINT)
	lines.resize(MAX_PAINT)
	m["rects"] = (rects)
	m["rect_cols"] = (colours)
	m["rect_lines"] = (lines)
	# Under a building people walk into, the block's own ground may be the floor: the streets' wear stays off it.
	var floors := PackedVector4Array()
	for b: Dictionary in block.get("buildings", []):
		if (b.get("enterable", false) or b.get("walk_in", false)) and floors.size() < MAX_FLOORS:
			var on: Array = b.get("pos", [0, 0, 0])
			var wide: Array = b.get("size", [10, 4, 10])
			floors.append(Vector4(on[0], on[2], wide[0] * 0.5, wide[2] * 0.5))
	m["floor_count"] = (floors.size())
	floors.resize(MAX_FLOORS)
	m["floors"] = (floors)
	# A store's own road along one of its sides (left out where there is none).
	var own := store_road_by(k)
	if not own.is_empty():
		m["store_at"] = Vector4(own["at"].x, own["at"].y, own["dir"].x, own["dir"].y)
		m["store_out"] = Vector4(own["out"].x, own["out"].y, 1.0, 0.0)
	# Its ways in for cars (left out where it has none: the shader's own count is 0).
	var mouths := PackedVector4Array()
	for d: Dictionary in block.get("driveways", []):
		if mouths.size() >= MAX_DRIVEWAYS:
			push_warning("City: block '%s' has more than %d driveways; the rest are skipped." % [cell_at(k)["block_id"], MAX_DRIVEWAYS])
			break
		mouths.append(Vector4(d["pos"][0], d["pos"][2], float(d["width"]) * 0.5, DRIVEWAY_FLARE))
	if not mouths.is_empty():
		m["driveway_count"] = mouths.size()
		mouths.resize(MAX_DRIVEWAYS)
		m["driveways"] = mouths
	return m


## The store's road along one of square k's sides, or {}: "at" the junction it is driven in from, "dir" the way in along it, "out"
## the way across it from the lot, all from the square's middle; "side" the side it lies on; "lot" whether k is the store's own.
func store_road_by(k: Vector2i) -> Dictionary:
	for sr: Dictionary in store_roads:
		for side in 4:
			var ends := _side_ends(k, side)
			if ends.has(sr["from"]) and ends.has(sr["to"]):
				var mine: bool = sr["lot"] == k
				var face := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)][side] as Vector2
				return {"at": (Vector2(sr["from"] - k) - Vector2(0.5, 0.5)) * cell_size, "dir": Vector2(sr["to"] - sr["from"]), "out": face if mine else -face, "side": side, "lot": mine}
	return {}


## What is underfoot on a store's road or the grass beside it, as the shader draws them: "road", "grass" or "pavement"; "" off it.
func store_road_under(k: Vector2i, x: float, z: float) -> String:
	var own := store_road_by(k)
	if own.is_empty():
		return ""
	var p: Vector2 = Vector2(x, z) - own["at"]
	var s: float = p.dot(own["dir"])
	var t: float = p.dot(own["out"])
	if s < ROAD_HALF or s > cell_size - ROAD_HALF or t > ROAD_HALF or t < LOT - cell_size * 0.5:
		return ""
	if t < -ROAD_HALF and (s < cell_size * 0.5 - LOT or s > cell_size * 0.5 + LOT):
		return ""
	if s > cell_size * 0.5 + LOT:
		return "pavement"
	var near := -STORE_ROAD_HALF + 2.1 * clampf((s - 41.5) / 10.5, 0.0, 1.0) + 2.2 * clampf((s - 80.0) / 9.0, 0.0, 1.0)
	if t > near and t < STORE_ROAD_HALF:
		return "road"
	if t < 0.0 and own["lot"]:
		for d: Dictionary in cell_at(k)["block"].get("driveways", []):
			var at := Vector2(d["pos"][0], d["pos"][2])
			if at.dot(own["out"]) > LOT and absf((Vector2(x, z) - at).dot(own["dir"])) < float(d["width"]) * 0.5 + DRIVEWAY_FLARE:
				return "road"
	return "pavement" if s < cell_size * 0.5 - LOT else "grass"


## Is a place on square k's pavement (from its middle) in one of its block's driveways, or within `room` of one?
## The ring's lamp posts and the street mix keep out of them.
func in_driveway(k: Vector2i, x: float, z: float, room := 0.6) -> bool:
	for d: Dictionary in cell_at(k)["block"].get("driveways", []):
		var at := Vector2(d["pos"][0], d["pos"][2])
		var out := Vector2(signf(at.x), 0.0) if absf(at.x) > absf(at.y) else Vector2(0.0, signf(at.y))
		var p := Vector2(x, z)
		if p.dot(out) > LOT - room and absf((p - at).dot(Vector2(-out.y, out.x))) < float(d["width"]) * 0.5 + DRIVEWAY_FLARE + room:
			return true
	return false


func _rgb(c) -> Color:
	return Color.from_string(str(c), Color.GRAY)


const GROUND_SHADER := """
shader_type spatial;
uniform vec3 lot : source_color = vec3(0.45);
uniform vec3 verge : source_color = vec3(0.35, 0.42, 0.28);
uniform vec3 asphalt : source_color = vec3(0.22);
uniform vec3 pavement : source_color = vec3(0.55);
uniform vec3 line : source_color = vec3(0.8, 0.7, 0.2);
uniform vec3 sand : source_color = vec3(0.72, 0.68, 0.52);
uniform vec4 sides;         // is there a street on the west, east, north, south side
uniform vec4 junctions;     // is there a junction at the NW, NE, SW, SE corner
uniform vec4 owned;         // ...one the ways draw (core/ways.gd, N8): it paints its own crossings and lines, so these are left out there
uniform float ring = 1.0;
uniform vec4 marked;        // does that side's street have pavement both sides (so it gets striped crossings)
uniform vec4 stops;         // what is painted across the lane arriving along that side: 0 nothing, 1 a broken give-way line, 2 a stop line
uniform vec4 mains;         // is that side's street a main road (a double line down its middle)
uniform float half_size = 50.0;
uniform float road_half = 7.0;
uniform float lot_half = 39.0;
uniform float pad_y = 0.0;
uniform float water_y = 0.0;
uniform int rect_count = 0;
uniform vec4 rects[40];
uniform vec4 rect_cols[40] : source_color;
uniform vec4 store_at = vec4(0.0);      // a store's own road along one side: the junction it is driven in from (x, z), and the way in along it
uniform vec4 store_out = vec4(0.0);     // ...the way across it, from the lot; and 1 if there is one
uniform int driveway_count = 0;
uniform vec4 driveways[8];     // a way in for cars: its place on the kerb (x, z), half its width, how far its corners open out
uniform sampler2D worn_image : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 worn = vec4(0.0);  // the streets' wear: the square's middle on the map (x, z), 1 worn or 0 clean
uniform vec4 rect_lines[40];   // a slab's stripes: (period, line width, 1 along x / 0 along z, feather); period 0 is a plain slab
uniform int floor_count = 0;   // the buildings with a way in: middle x, z and half sizes, as rects
uniform vec4 floors[16];
varying vec3 lp;

void vertex() {
	lp = VERTEX;
	//@snap
}

void fragment() {
	vec2 p = lp.xz;
	float m = max(abs(p.x), abs(p.y));
	float world_y = lp.y + pad_y;
	vec3 col = verge;
	int laid = 0;          // what a store's road or a driveway laid here, for the wear: 1 street, 2 pavement or kerb, 3 the lot's own ground, 4 grass
	float kerb_off = 99.0; // ...and how far the store's road is from its kerb here
	if (m < lot_half) {
		col = lot;
		for (int i = 0; i < rect_count; i++) {
			vec4 r = rects[i];
			vec4 stripe = rect_lines[i];
			vec2 edge = r.zw - abs(p - r.xy);
			if (stripe.w > 0.0) {
				// Break up the boundary of a worn lot, keeping the middle solid.
				float wear = sin(p.x * 1.7 + p.y * 0.8) * 0.24 + sin(p.y * 2.3 - p.x * 0.6) * 0.16;
				wear += sin(p.x * 8.0 + p.y * 11.0) * 0.08;
				float distance = min(edge.x, edge.y) + wear * stripe.w;
				col = mix(col, rect_cols[i].rgb, smoothstep(-stripe.w * 0.5, stripe.w * 0.5, distance));
			} else if (edge.x > 0.0 && edge.y > 0.0) {
				if (stripe.x > 0.0) {
					// stripes: a line stripe.y wide every stripe.x metres from the slab's first edge, and what is under it between them
					float t = stripe.z > 0.5 ? p.x - (r.x - r.z) : p.y - (r.y - r.w);
					if (abs(t - stripe.x * round(t / stripe.x)) < stripe.y * 0.5) {
						col = rect_cols[i].rgb;
					}
				} else {
					col = rect_cols[i].rgb;
				}
			}
		}
	} else if (ring > 0.5 && m < half_size - road_half) {
		col = pavement;
		vec2 slab = fract(p / 2.0);
		if (min(slab.x, slab.y) < 0.035) {
			col *= 0.9;                                   // joints between paving slabs
		}
		if (m > half_size - road_half - 0.3) {
			col = min(pavement * 1.22, vec3(1.0));        // the kerb stone
		}
		// Beside a store's own road its lot has grass, not a pavement.
		if (store_out.z > 0.5) {
			float along = dot(p - store_at.xy, store_at.zw);
			if (dot(p - store_at.xy, store_out.xy) < 0.0 && dot(p, store_out.xy) > lot_half && along > half_size - lot_half && along < half_size + lot_half) {
				col = verge;
				laid = 4;
			}
		}
		// A driveway: the lot's ground runs out through the pavement and the kerb, its corners opening to
		// the road, with a kerb stone down each side.
		for (int i = 0; i < driveway_count; i++) {
			vec4 d = driveways[i];
			bool side_on = abs(d.x) > abs(d.y);
			float outward = side_on ? p.x * sign(d.x) : p.y * sign(d.y);
			float beside = abs(side_on ? p.y - d.y : p.x - d.x);
			float reach = d.z + d.w * clamp((outward - (half_size - road_half - d.w)) / d.w, 0.0, 1.0);
			if (outward >= lot_half && beside < reach + 0.3) {
				col = beside < reach ? lot : min(pavement * 1.22, vec3(1.0));
				laid = beside < reach ? 3 : 2;
			}
		}
	}
	// Beach: land near the waterline turns to sand, and darkens with depth below it.
	float beach = clamp((water_y + 1.2 - world_y) / 1.0, 0.0, 1.0);
	col = mix(col, sand, beach);

	float west = p.x + half_size;
	float east = half_size - p.x;
	float north = p.y + half_size;
	float south = half_size - p.y;
	bool on_x = (west < road_half && sides.x > 0.5) || (east < road_half && sides.y > 0.5);
	bool on_z = (north < road_half && sides.z > 0.5) || (south < road_half && sides.w > 0.5);
	bool corner = min(west, east) < road_half && min(north, south) < road_half;
	float junction = p.x < 0.0 ? (p.y < 0.0 ? junctions.x : junctions.z) : (p.y < 0.0 ? junctions.y : junctions.w);
	// Where the ways draw the junction and this square has no street on either side of that corner, its quarter
	// of a crossing is not painted: it stuck out into the grass past a road the streets end on (Farm Road at
	// Station Street).
	float drawn_here = p.x < 0.0 ? (p.y < 0.0 ? owned.x : owned.z) : (p.y < 0.0 ? owned.y : owned.w);
	if (drawn_here > 0.5 && (p.x < 0.0 ? sides.x : sides.y) < 0.5 && (p.y < 0.0 ? sides.z : sides.w) < 0.5) {
		junction = 0.0;
	}
	if (corner ? junction > 0.5 : (on_x || on_z)) {
		col = asphalt;
		// The line down the middle of the road (each block paints its half): single, or double on a main road.
		bool mark_x = (sides.x > 0.5 && (mains.x > 0.5 ? (west > 0.1 && west < 0.3) : west < 0.12)) || (sides.y > 0.5 && (mains.y > 0.5 ? (east > 0.1 && east < 0.3) : east < 0.12));
		bool mark_z = (sides.z > 0.5 && (mains.z > 0.5 ? (north > 0.1 && north < 0.3) : north < 0.12)) || (sides.w > 0.5 && (mains.w > 0.5 ? (south > 0.1 && south < 0.3) : south < 0.12));
		if (!corner && (mark_x || mark_z)) {
			col = line;
		}
		if (!corner) {
			// A town street has a striped crossing at each junction. The lane that arrives at
			// a junction (traffic keeps right) may have a line just before it: solid to stop,
			// broken to give way.
			bool run_z = on_x;                             // this strip runs north to south
			float across = run_z ? min(west, east) : min(north, south);
			float to_a = (run_z ? north : west) - road_half;   // metres to the junction at its north or west end
			float to_b = (run_z ? south : east) - road_half;   // ...and at its south or east end
			bool low = run_z ? west < road_half : north < road_half;   // the strip on the west or north side of this block
			float is_marked = run_z ? (low ? marked.x : marked.y) : (low ? marked.z : marked.w);
			float at_a = run_z ? (low ? junctions.x : junctions.y) : (low ? junctions.x : junctions.z);
			float at_b = run_z ? (low ? junctions.z : junctions.w) : (low ? junctions.y : junctions.w);
			at_a *= 1.0 - (run_z ? (low ? owned.x : owned.y) : (low ? owned.x : owned.z));
			at_b *= 1.0 - (run_z ? (low ? owned.z : owned.w) : (low ? owned.y : owned.w));
			if (is_marked > 0.5) {
				float near = min(at_a > 0.5 ? to_a : 99.0, at_b > 0.5 ? to_b : 99.0);
				if (near > 0.7 && near < 3.3 && fract(across / 1.4 + 0.25) < 0.5) {
					col = vec3(0.80);
				}
			}
			// West strip: northbound, stops at the north end. East strip: southbound.
			// North strip: eastbound, stops at the east end. South strip: westbound.
			float lined = run_z ? (low ? stops.x : stops.y) : (low ? stops.z : stops.w);
			float stop = run_z ? (low ? (at_a > 0.5 ? to_a : 99.0) : (at_b > 0.5 ? to_b : 99.0)) : (low ? (at_b > 0.5 ? to_b : 99.0) : (at_a > 0.5 ? to_a : 99.0));
			if (lined > 0.5 && stop > 4.3 && stop < 4.75 && across > 0.35 && (lined > 1.5 || fract(across / 1.3 + 0.2) < 0.55)) {
				col = vec3(0.80);
			}
		}
	}
	// A store's own road, where a street was given over to it (core/city_shape.gd, _take_store_roads). Measured along
	// it from the junction it is driven in from, and across it from its middle, + away from the lot. At the far end the cross
	// street's pavement and kerb run straight on, with a flat drive over them for the store's trucks.
	if (store_out.z > 0.5 && !corner) {
		float s = dot(p - store_at.xy, store_at.zw);
		float t = dot(p - store_at.xy, store_out.xy);
		float end = half_size * 2.0 - road_half;
		float walk = half_size - lot_half;          // where the cross street's pavement ends, from the junction
		if (abs(t) < road_half && s > road_half && s < end) {
			vec3 kerb = min(pavement * 1.22, vec3(1.0));
			vec2 slab = fract(p / 2.0);
			vec3 paved = pavement * (min(slab.x, slab.y) < 0.035 ? 0.9 : 1.0);
			float flare = 1.5 * clamp((walk - s) / (walk - road_half), 0.0, 1.0);
			float near = -5.5 + 2.1 * clamp((s - 41.5) / 10.5, 0.0, 1.0) + 2.2 * clamp((s - 80.0) / 9.0, 0.0, 1.0) - flare;
			float far = 5.5 + flare;
			if (s > half_size + lot_half) {
				col = s > end - 0.3 ? kerb : paved;
				laid = 2;
				if (t > -1.6 && t < 5.5) {
					col *= 0.86;
				}
			} else if (t > near && t < far) {
				col = asphalt;
				laid = 1;
				kerb_off = min(t - near, far - t);
				float left = t + 0.25;                 // the lane out to the left is the middle one
				float right = t + 3.75;
				if (s > 7.7 && s < 10.3) {
					if (fract((t + road_half) / 1.4 + 0.25) < 0.5) {
						col = vec3(0.80);
					}
				} else if (s > 11.3 && s < 34.0) {
					// The yellow line between the way in and the ways out, the white one between the two lanes out, their stop
					// lines (the left one 3 m back: a truck turning in swings over there) and their arrows.
					if (abs(t - 1.5) < 0.07) {
						col = line;
					}
					if (abs(t + 2.0) < 0.06 && s < 31.0) {
						col = vec3(0.80);
					}
					if ((t < -2.1 && t > -5.2 && s < 11.75) || (t > -1.9 && t < 1.4 && s > 14.3 && s < 14.75)) {
						col = vec3(0.80);
					}
					for (int i = 0; i < 2; i++) {
						float across = i == 0 ? left : -right;       // + to the side the arrow turns
						float from = s - 19.0;
						bool shaft = abs(across) < 0.09 && from > 0.0 && from < 2.6;
						bool arm = abs(from) < 0.09 && across > -0.09 && across < 0.6;
						bool head = across >= 0.6 && across < 1.15 && abs(from) < (1.15 - across) * 0.75;
						if (shaft || arm || head) {
							col = vec3(0.80);
						}
					}
				}
			} else if (t > near - 0.3 && t < far + 0.3) {
				col = kerb;
				laid = 2;
			} else {
				col = s < walk ? paved : verge;
				laid = s < walk ? 2 : 4;
			}
			// The lot's ways in cross the grass to the road.
			if (t < near) {
				for (int i = 0; i < driveway_count; i++) {
					vec4 d = driveways[i];
					float beside = abs(dot(p - d.xy, store_at.zw));
					if (dot(d.xy, store_out.xy) > lot_half && beside < d.z + d.w + 0.3) {
						col = beside < d.z + d.w ? lot : kerb;
						laid = beside < d.z + d.w ? 3 : 2;
					}
				}
			}
		}
	}
	if (worn.z > 0.5) {
		// Wear (art/ground_worn.py): r asphalt, g concrete, b cracks and tar. The picture is 8 m across; a second,
		// slow look at it makes the patches and keeps the repeat from showing. Grass, sand and coloured slabs stay as they are.
		vec2 q = worn.xy + p;
		vec3 wear = texture(worn_image, q / 8.0).rgb;
		float slow = texture(worn_image, q.yx / 61.0 + 0.37).r + texture(worn_image, q / 37.0).g - 1.0;
		float blur = smoothstep(0.3, 1.2, max(fwidth(q.x), fwidth(q.y)));          // one slab is under a pixel far off: no shimmer
		bool street = laid == 1 || (laid == 0 && (corner ? junction > 0.5 : (on_x || on_z)));
		bool in_lot = laid == 3 || (laid == 0 && m < lot_half);
		vec3 seen = OUTPUT_IS_SRGB ? col : pow(col, vec3(1.0 / 2.2));             // as the map's files write a color: what a thing is must not hang on the renderer
		float bright = max(max(seen.r, seen.g), seen.b);
		float grey = bright - min(min(seen.r, seen.g), seen.b);
		bool tarred = in_lot && bright < 0.4 && grey < 0.04;     // a lot laid in asphalt...
		for (int i = 0; tarred && i < floor_count; i++) {
			tarred = abs(p.x - floors[i].x) > floors[i].z || abs(p.y - floors[i].y) > floors[i].w;   // ...out of doors
		}
		vec3 unworn = col;
		if (street || tarred) {
			col *= (1.0 + (wear.r - 0.5) * 2.4) * (1.0 + slow * 1.5) * (1.0 + (wear.b - 0.5) * 2.0);
			if (street) {
				// A hole dug and filled again, darker with a tarred edge, in about half the 12 m pieces of street.
				vec2 piece = floor(q / 12.0);
				vec4 luck = fract(sin(vec4(dot(piece, vec2(12.9898, 78.233)), dot(piece, vec2(39.346, 11.135)), dot(piece, vec2(73.156, 52.235)), dot(piece, vec2(26.651, 91.17)))) * 43758.5453);
				vec2 half_hole = vec2(0.5 + 1.3 * luck.y, 0.4 + 1.3 * luck.z);
				vec2 in_hole = half_hole - abs(q - piece * 12.0 - mix(half_hole, 12.0 - half_hole, luck.zw));
				float hole = min(in_hole.x, in_hole.y);
				float soft = 0.02 + max(fwidth(q.x), fwidth(q.y)) * 0.7;
				float dug = smoothstep(-soft, soft, hole) * step(luck.x, 0.5);
				col *= 1.0 - dug * (0.17 + 0.18 * (1.0 - smoothstep(0.03, 0.03 + soft * 2.0, hole)));
				float off = half_size - m;             // metres from the road's middle: two paler wheel tracks a lane, oil between them, dirt at the curb
				float tracks = corner ? smoothstep(4.0, 7.0, half_size - min(abs(p.x), abs(p.y))) : 1.0;   // they fade out across a junction
				col *= 1.0 + tracks * (0.10 * (exp(-pow((off - 2.3) / 0.45, 2.0)) + exp(-pow((off - 4.1) / 0.45, 2.0))) - 0.12 * exp(-pow((off - 3.2) / 0.40, 2.0)));
				col *= mix(0.62, 1.0, smoothstep(0.0, 0.7, laid == 1 ? kerb_off : road_half - off));
			}
			if (street && bright > 0.58) {
				col = mix(asphalt, col, smoothstep(0.36, 0.47, wear.r + slow * 0.6));  // the paint is worn through in places
			}
		} else if ((laid == 2 || (laid == 0 && ring > 0.5 && m >= lot_half && m < half_size - road_half))) {
			float one = mix(fract(sin(dot(mod(floor(q / 2.0), 512.0), vec2(12.9898, 78.233))) * 43758.5453), 0.5, blur);   // every slab was poured on its own day
			col *= (0.80 + 0.14 * one) * vec3(1.0, 0.985, 0.95);
			col *= (1.0 + (wear.g - 0.5) * 2.6) * (1.0 + slow * 2.0) * (1.0 + (wear.b - 0.5) * (one > 0.6 ? 1.3 : 0.0));
			col *= mix(0.72, 1.0, smoothstep(0.0, 0.9, m - lot_half));                  // dirt along the foot of the walls
		}                                                                          // (a lot laid in concrete stays clean: such ground is the floor of Oxgate's mall and of other big rooms)
		if (!street) {
			col = mix(col, unworn, beach);                                              // sand lies over it, as much of it as there is
		}
	}
	col *= mix(1.0, 0.5, clamp((water_y - world_y) / 4.0, 0.0, 1.0));
	ALBEDO = col;
	ROUGHNESS = 0.95;
}
"""


## Street lamps. Round a block with a pavement stands a ring of posts, each with its arm
## out over the road; a block adds its own inside its lot with "lamps": [[x, z], ...]
## (or [x, z, turn in degrees]), and those are lanterns on shorter posts. The models are
## the map's "lamp_model" and "lot_lamp_model"; the surface with the role "lamp" glows
## at night and the light hangs just under it. A block's posts are one draw per kind.
func _street_lamps(k: Vector2i, root: Node3D) -> void:
	if not map.get("street_lamps", true):
		return
	var spots := lamp_spots(k)
	var street: Array = spots[0]
	var lot: Array = spots[1]
	var bare: Array = (cell_at(k)["block"].get("lamps", []) as Array).filter(func(p): return p.size() > 4)
	if street.is_empty() and lot.is_empty() and bare.is_empty():
		return
	lamp_material()
	var body := StaticBody3D.new()
	body.name = "Lamps"
	root.add_child(body)
	var dir := str(map.get("mod_dir", Mods.dir_of("base")))
	_stand_lamps(body, street, model_path(str(map.get("lamp_model", "base:models/lamp_post.glb")), dir), "Street")
	_stand_lamps(body, lot, model_path(str(map.get("lot_lamp_model", "base:models/lamp_lot.glb")), dir), "Lot")
	var o := origin(k)
	for p in bare:                   # (no post: [x, z, turn, height, energy], core/blocks/lamp.gd)
		_hang_light(body, Vector3(p[0], height(o.x + p[0], o.z + p[1]) - o.y + p[3], p[1]))
		(body.get_child(body.get_child_count() - 1) as OmniLight3D).light_energy = float(p[4])


const LAMP_POSTS := {"n": Vector2(0, -1), "e": Vector2(1, 0), "s": Vector2(0, 1), "w": Vector2(-1, 0), "ne": Vector2(1, -1), "se": Vector2(1, 1), "sw": Vector2(-1, 1), "nw": Vector2(-1, -1)}
var _lamps_out_told: Dictionary = {}      # "block|token" already reported

## The ring posts a block leaves out ("lamps_out": ["n", "e", "se"], compass names in the block's own
## frame), as the world-frame directions they stand in once the cell's "turn" is applied (each quarter
## turn takes north to east). An unknown name is reported once per block.
func _lamps_out(k: Vector2i, block: Dictionary) -> Array:
	var named: Array = block.get("lamps_out", [])
	if named.is_empty():
		return []
	var out: Array = []
	var turns := posmod(int(cell_at(k).get("turn", 0)), 4)
	for token in named:
		var v: Variant = LAMP_POSTS.get(str(token).to_lower())
		if v == null:
			var key := "%s|%s" % [block.get("name", "?"), token]
			if not _lamps_out_told.has(key):
				_lamps_out_told[key] = true
				push_warning("lamps_out of block %s: unknown post '%s' (use n e s w ne se sw nw)" % [block.get("name", "?"), token])
			continue
		var d: Vector2 = v
		for i in turns:
			d = Vector2(-d.y, d.x)
		out.append(d)
	return out


## Where a block's lamps stand, from the square's origin: [street ring, lot], each a list of
## Transform3D turned about the vertical only (the arm along +Z). None within a way's
## `outer + KEEP_OFF_WAY` (J6, on_way_strip). Worked out from the map alone (tools/tighten.gd
## asks it of squares it does not build).
func lamp_spots(k: Vector2i) -> Array:
	var block: Dictionary = cell_at(k)["block"]
	var o := origin(k)
	var street: Array = []
	var lot: Array = []
	if block.get("pavement_ring", true):
		var r := cell_size * 0.5 - ROAD_HALF - 0.4
		var out := _lamps_out(k, block)
		for p in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]:
			if out.has(p) or in_driveway(k, p.x * r, p.y * r):
				continue                         # the block's "lamps_out" (item 839), or a way in for cars
			if kept_off_way(k, p.x * r, p.y * r):
				continue                         # J6
			if keep_off_ways and ways != null and ways.thing_on_paving(Vector3(o.x + p.x * r, height(o.x + p.x * r, o.z + p.y * r), o.z + p.y * r)):
				continue                         # (Iteration 165: within a metre of a carriageway at its height, a deck's too, which J6's flat test does not weigh)
			street.append(Transform3D(Basis(Vector3.UP, atan2(p.x, p.y)), Vector3(p.x * r, height(o.x + p.x * r, o.z + p.y * r) - o.y, p.y * r)))
	for p in block.get("lamps", []):
		if p.size() <= 4 and not kept_off_way(k, float(p[0]), float(p[1])):
			lot.append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[2])) if p.size() > 2 else 0.0), Vector3(p[0], height(o.x + p[0], o.z + p[1]) - o.y, p[1])))
	return [street, lot]


## The glass of every street lamp: one material, lit at night.
func lamp_material() -> ShaderMaterial:
	if _lamp_mat == null:
		_lamp_mat = Look.mat(Color(0.9, 0.88, 0.8), {"glow": map.get("lamp_color", "#ffd28c"), "glow_power": 3.0, "glow_on": lamps_lit})
	return _lamp_mat


## One kind of lamp at each of `spots`: the posts as one draw, a light under each lens
## (or at each of `lights`, in the model's own metres), and a post you can walk into.
func _stand_lamps(body: Node3D, spots: Array, path: String, label: String, lights: Array = []) -> void:
	if spots.is_empty():
		return
	var mesh := flat_model(path, {"separate": ["lamp"]})
	var tall := 5.2
	var lens := Vector3(0, 5.2, 0)
	if mesh:
		mesh.surface_set_material(1, _lamp_mat)
		tall = mesh.get_aabb().end.y
		lens = mesh.get_meta("centres", {}).get("lamp", lens)
		var posts := Batch.many(mesh, spots)
		posts.name = label
		body.add_child(posts)
	for xf: Transform3D in spots:
		if mesh == null:                 # no model: a stick with a slab on top
			MapBuilder._box(body, xf.origin + Vector3(0, 2.6, 0), Vector3(0.16, 5.2, 0.16), MapBuilder._mat("#3b3d40"), false)
			MapBuilder._box(body, xf.origin + Vector3(0, 5.28, 0), Vector3(0.7, 0.16, 0.7), _lamp_mat, false)
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(0.22, tall, 0.22)
		cs.shape = bs
		cs.position = xf.origin + Vector3.UP * tall * 0.5
		body.add_child(cs)
		var hang: Array = []
		for at in lights:
			if at is Array and at.size() >= 3:
				hang.append(Vector3(at[0], at[1], at[2]))
		if hang.is_empty():
			hang = [lens]
		for at: Vector3 in hang:
			_hang_light(body, xf * (at - Vector3(0, 0.3, 0)))


func _hang_light(body: Node3D, where: Vector3) -> void:
	var light := OmniLight3D.new()
	light.position = where
	light.light_color = Look.glow_color(_lamp_mat)
	light.light_energy = 7.0
	light.omni_range = 15.0
	light.omni_attenuation = 1.6      # (the look of the night, Windows: bright under the lamp, a pool, not an even wash)
	light.distance_fade_enabled = true
	light.distance_fade_begin = 90.0
	light.distance_fade_length = 25.0
	light.visible = false             # switched on by _light_cell when a player is near
	light.add_to_group("street_lights")
	body.add_child(light)


# --- street things ---

## Small fixed things on pavements and in lots: benches, bins, hydrants, post boxes, signs,
## bus shelters. Each kind is a file in a mod's street/ folder:
##     { "name": "Bench", "model": "models/bench.glb",
##       "line": "back",       where on the pavement the street mix stands it: "kerb" (default) or "back"
##       "faces": "road",      which way its front looks there: "road" (default), "pavement", or
##                             "traffic" (at the cars coming along the near lane)
##       "share": 2,           how often the mix picks it (0 or missing: only where a block places it)
##       "tilts": 1.6,         it leans to follow sloping ground along this much of its width (metres)
##       "solid": [{"size": [1.7, 0.5, 0.5], "pos": [0, 0.25, 0]}],     what you bump into ("pos" is
##                             the box's middle; left out, the box stands on the ground at the thing's foot)
##       "tinted": ["bin"], "tints": ["#2f5a41", "#4a4f55"],            roles each copy colours its own
##                             way, and the colours it picks from
##       "see_through": {"glass": "#8fb4c870"},                         roles drawn see-through
##       "breaks": {"health": 45, "rammed": 4.0} }                      it can be broken: by damage, or a
##                             car this fast; then it is gone for the game (core/street_piece.gd)
## A block places its own: "street_things": [["base:bench", x, z, turn], ...] (turn in degrees;
## 0 looks south, +Z). Round every block with a pavement the map's "street_mix" stands a
## scatter of them, the same on every machine:
##     "street_mix": { "fill": 0.5, "kinds": {"base:bin": 3, "base:bench": 1} }
## Out of town, runs of them line the roads (poles, fences: _roadside) and a block can
## scatter them (rocks along a shore: _scattered_things).
## "fill" is the chance that each of the six places along a side has something; "kinds"
## (optional) replaces the kinds' own shares. A block can give its own "street_mix", or
## false for none. "street_things": false in the map file leaves them all out.
##
## Returns what stands in one cell: [{id, xform (relative to the cell's middle), tint}, ...].
## Worked out from the map alone, so it can be asked of a cell that is not built.
func street_things(k: Vector2i) -> Array:
	var out: Array = []
	if not in_map(k) or map.get("street_things", true) is bool and not map.get("street_things", true):
		return out
	var kinds: Dictionary = Mods.data("street")
	var block: Dictionary = cell_at(k)["block"]
	var o := origin(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(map.get("seed", 7)) * 40503)
	var placed = block.get("street_things", [])
	if placed is Array:
		for t in placed:
			if t is Array and t.size() >= 3 and kinds.has(str(t[0])):
				var turn := deg_to_rad(float(t[3])) if t.size() > 3 else 0.0
				out.append({"id": str(t[0]), "xform": _stood(kinds[str(t[0])], o, Vector2(t[1], t[2]), turn), "tint": rng.randi()})
	for t: Dictionary in _roadside(k):
		var at: Vector3 = t["xform"].origin
		if not kept_off_way(k, at.x, at.z):          # J6
			out.append(t)
	out.append_array(_scattered_things(k))
	var mix = block.get("street_mix", map.get("street_mix", {}))
	if not mix is Dictionary or not block.get("pavement_ring", true):
		return out
	var ids: Array = kinds.keys()
	ids.sort()
	var shares: Array = []
	var total := 0.0
	for id in ids:
		var share := float(mix["kinds"].get(id, 0.0)) if mix.has("kinds") else float(kinds[id].get("share", 0.0))
		shares.append(share)
		total += share
	if total <= 0.0:
		return out
	var fill := float(mix.get("fill", 0.5))
	var kerb := cell_size * 0.5 - ROAD_HALF
	var outward := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]      # west, east, north, south
	for side in 4:
		var n: Vector2 = outward[side]
		var has_road := _side_has_road(k, side)
		for slot: float in STREET_SLOTS:
			# Every number is drawn whether or not it is used, so one side cannot shift the next.
			var chance := rng.randf()
			var pick := rng.randf() * total
			var along := slot + rng.randf_range(-2.5, 2.5)
			var tint := rng.randi()
			if not has_road or chance >= fill:
				continue
			var spot := n * (kerb - 1.0) + Vector2(-n.y, n.x) * along        # nothing where a traffic light stands
			var taken := false
			for post in signal_posts:
				if Vector2(post[2].x - o.x - spot.x, post[2].z - o.z - spot.y).length() < 5.0:
					taken = true
			if taken:
				continue
			var id: String = ids[-1]
			for i in ids.size():
				pick -= shares[i]
				if pick < 0.0:
					id = ids[i]
					break
			var def: Dictionary = kinds[id]
			var at := n * (kerb - (BACK_LINE if str(def.get("line", "kerb")) == "back" else KERB_LINE)) + Vector2(-n.y, n.x) * along
			if kept_off_way(k, at.x, at.y) or in_driveway(k, at.x, at.y):
				continue                         # J6: nothing of the block's within a way's outer edge and half a metre; nor across a way in for cars
			var face := n
			match str(def.get("faces", "road")):
				"pavement":
					face = -n
				"traffic":
					face = Vector2(n.y, -n.x)      # traffic keeps right, so the near lane comes from this way
			out.append({"id": id, "xform": _stood(def, o, at, atan2(face.x, face.y)), "tint": tint})
	return out


const SIDE_NAMES := ["west", "east", "north", "south"]
const SIDE_OUT := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]


## What lines the roads out of town: runs of street things along the sides of blocks that
## have no pavement. The map file gives the runs every such block gets:
##     "roadside": [ { "id": "base:telegraph_pole",
##                     "every": 33.333,          metres from one to the next
##                     "reach": 50,              the run covers this far either way from the middle of the side
##                     "back": 0.7,              how far in from the road's edge
##                     "turn": 90,               degrees; 0 has its front to the road
##                     "sides": ["west", "north"],      which sides of a block (all four if left out)
##                     "always": true,           even on a side with no road (a field's boundary)
##                     "wired": true,            wires are strung from each to the next (the kind's "wires")
##                     "gate": { "id": "base:field_gate", "at": [-20, 10, 25] } } ]
##                                               one piece of each run, the nearest to one of these
##                                               places along it, is this kind instead
## A block takes them with "roadside": true, or with a list of its own runs, which are added
## to the map's (and are turned with the block). Nothing is stood in water or on a traffic
## light. Returns the same as street_things.
func _roadside(k: Vector2i) -> Array:
	var out: Array = []
	var kinds: Dictionary = Mods.data("street")
	var o := origin(k)
	var kerb := cell_size * 0.5 - ROAD_HALF
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ 0x5bd1e995
	for e in _roadside_runs(k):
		for side in 4:
			var gate_pick := rng.randi()
			if not _run_on_side(k, e, side):
				continue
			var def: Dictionary = kinds[str(e["id"])]
			var n: Vector2 = SIDE_OUT[side]
			var turn := atan2(n.x, n.y) + deg_to_rad(float(e.get("turn", 0.0)))
			var every := maxf(float(e.get("every", 10.0)), 0.5)
			var reach := float(e.get("reach", cell_size * 0.5))
			var count := maxi(1, roundi(reach * 2.0 / every))
			var gate_at := -1
			var gate: Dictionary = e.get("gate", {})
			if kinds.has(str(gate.get("id", ""))) and not (gate.get("at", []) as Array).is_empty():
				gate_at = clampi(roundi((float(gate["at"][gate_pick % gate["at"].size()]) + reach) / every - 0.5), 0, count - 1)
			var last := -1                       # the one before this in the run, if a wire is to be strung from it
			for i in count + 1:
				var along := -reach + every * (i + 0.5)
				var at := n * (kerb - float(e.get("back", 1.0))) + Vector2(-n.y, n.x) * along
				var tint := rng.randi()
				if i == count:                   # one past the end: the first of the next block's run, for the wire to reach
					var next := k + Vector2i(roundi(-n.y), roundi(n.x))
					var joins := false
					for other in _roadside_runs(next):
						if str(other["id"]) == str(e["id"]) and _run_on_side(next, other, side):
							joins = true
					if last >= 0 and joins and height(o.x + at.x, o.z + at.y) >= water_of(next) + 0.3:
						out[last]["wire_to"] = _stood(def, o, at, turn)
					break
				var stood := not (height(o.x + at.x, o.z + at.y) < water_of(k) + 0.3)
				for post in signal_posts:
					if Vector2(post[2].x - o.x - at.x, post[2].z - o.z - at.y).length() < every * 0.5 + 0.6:
						stood = false
				if not stood:
					last = -1
					continue
				var piece := {"id": str(gate["id"]) if i == gate_at else str(e["id"]), "tint": tint, "placed": "roadside"}
				piece["xform"] = _stood(kinds[piece["id"]], o, at, turn)
				if e.get("wired", false):
					if last >= 0:
						out[last]["wire_to"] = piece["xform"]
					last = out.size()
				out.append(piece)
	return out


## The runs a cell's block has along its sides (see _roadside): the map's and its own.
func _roadside_runs(k: Vector2i) -> Array:
	var out: Array = []
	if not in_map(k):
		return out
	var own = cell_at(k)["block"].get("roadside", false)
	if own is bool and not own:
		return out
	var kinds: Dictionary = Mods.data("street")
	for e in (map.get("roadside", []) as Array) + (own if own is Array else []):
		if e is Dictionary and kinds.has(str(e.get("id", ""))):
			out.append(e)
	return out


func _run_on_side(k: Vector2i, e: Dictionary, side: int) -> bool:
	return (e.get("sides", SIDE_NAMES) as Array).has(SIDE_NAMES[side]) and (e.get("always", false) or _side_has_road(k, side))


## Street things a block scatters: a "scatter" entry with "kind": "thing".
##     { "kind": "thing", "things": ["base:rock_a", "base:rock_b"],     one of these each time
##       "count": 9, "tries": 260,          how many, and how many places are tried for them
##       "area": [-50, -50, 50, 50], "gap": 3, "seed": 31, "clear": [...],     as for trees
##       "water": [-0.8, 1.6],              only where the ground is this far above the water (the
##                                          shoreline, wherever it runs in this cell)
##       "chance": 0.3,                     only this share of cells have any
##       "steep": 0.35,                     not where the ground falls more than this in a metre
##       "turn": "downhill", "turned": 180, its front looks down the slope (and is then turned this
##                                          many degrees); left out, it is turned any way
##       "level": 0.5,                      it stands this far above the water, not on the ground
##       "over": [12, 1.0] }                with "turn": the ground this far ahead of it is at least
##                                          this far under water (a jetty reaches deep water)
## A kind whose file says "lies": true is laid flat on the slope. Things keep clear of what
## trees keep clear of, of roads, and of things scattered before them in the same block.
## Worked out once for each cell; returns the same as street_things.
func _scattered_things(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("scattered"):
		return cell["scattered"]
	var out: Array = []
	cell["scattered"] = out
	var kinds: Dictionary = Mods.data("street")
	var o := origin(k)
	var water := water_of(k)
	var half := cell_size * 0.5
	var used: Array = []                 # [where, how much room it wants], of everything stood so far
	var span: Array = []                 # the lowest and highest ground in the cell, roughly; found when first wanted
	for s in cell["block"].get("scatter", []):
		if str(s.get("kind", "tree")) == "hedge":
			out.append_array(_hedge_pieces(k, s, kinds))
			continue
		if str(s.get("kind", "tree")) != "thing":
			continue
		var by_rule: bool = s.has("where") or s.has("lands")      # (Windows 28: "count" tries, six draws each)
		if not lands_here(k) or (by_rule and not _in_lands(s, k)):
			continue
		var ids: Array = (s.get("things", []) as Array).filter(func(id): return kinds.has(str(id)))
		var rng := RandomNumberGenerator.new()
		rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(s.get("seed", 0)) * 83492791)
		if ids.is_empty() or (s.has("chance") and rng.randf() >= float(s["chance"])):
			continue
		var band: Array = s.get("water", [0.3, 1.0e6])
		if span.is_empty():
			span = [INF, -INF]
			for ix in 6:
				for iz in 6:
					var h := height(o.x - half + ix * cell_size / 5.0, o.z - half + iz * cell_size / 5.0)
					span = [minf(span[0], h), maxf(span[1], h)]
		if span[0] - 1.0 > water + float(band[1]) or span[1] + 1.0 < water + float(band[0]):
			continue                             # open sea, or dry land: no shoreline here to look along
		var taken: Array = [] if s.get("anywhere", false) else _taken(k)
		var area: Array = s.get("area", [-40, -40, 40, 40])
		var gap := float(s.get("gap", 4.0))
		var count := int(s.get("count", 10))
		var made := 0
		for attempt in (count if by_rule else int(s.get("tries", count * 6))):
			if made >= count:
				break
			var x := rng.randf_range(area[0], area[2])
			var z := rng.randf_range(area[1], area[3])
			var id := str(ids[rng.randi() % ids.size()])
			var turn := rng.randf() * TAU
			var tint := rng.randi()
			var keep := rng.randf() if by_rule else 0.0
			if by_rule and keep >= where_share(s, k, x, z):
				continue
			var y := height(o.x + x, o.z + z)
			if y < water + float(band[0]) or y > water + float(band[1]):
				continue
			var ok := true
			for c in s.get("clear", []):
				if c.size() >= 4:
					if x > minf(c[0], c[2]) and x < maxf(c[0], c[2]) and z > minf(c[1], c[3]) and z < maxf(c[1], c[3]):
						ok = false
				elif Vector2(x - c[0], z - c[1]).length() < float(c[2]):
					ok = false
			for u in used:
				if Vector2(x, z).distance_to(u[0]) < maxf(gap, u[1]):
					ok = false
			for r: Rect2 in taken:
				if r.has_point(Vector2(x, z)):
					ok = false
					break
			if ok and not s.get("anywhere", false) and on_way_strip(k, x, z):
				ok = false
			for corner in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:      # the junctions at the cell's corners
				if roads.has(k + corner) and maxf(absf(x - (corner.x - 0.5) * cell_size), absf(z - (corner.y - 0.5) * cell_size)) < ROAD_HALF + 3.0:
					ok = false
			if ok and s.has("steep") and Vector2(height(o.x + x + 1.0, o.z + z) - height(o.x + x - 1.0, o.z + z), height(o.x + x, o.z + z + 1.0) - height(o.x + x, o.z + z - 1.0)).length() * 0.5 > float(s["steep"]):
				ok = false
			if not ok:
				continue
			var def: Dictionary = kinds[id]
			var up := normal(o.x + x, o.z + z)
			var down := Vector2(up.x, up.z)
			if str(s.get("turn", "")) == "downhill":
				if down.length() < 0.02:
					continue                         # level ground: no way is down
				down = down.normalized()
				if s.has("over"):
					var reach := float(s["over"][0])
					if height(o.x + x + down.x * reach, o.z + z + down.y * reach) > water - float(s["over"][1]) or height(o.x + x + down.x * reach * 0.5, o.z + z + down.y * reach * 0.5) > water - 0.2:
						continue
				turn = atan2(down.x, down.y) + deg_to_rad(float(s.get("turned", 0.0)))
			var xform := _stood(def, o, Vector2(x, z), turn)
			if def.get("lies", false):
				xform.basis = Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, turn)
			if s.has("level"):
				xform = Transform3D(Basis(Vector3.UP, turn), Vector3(x, water + float(s["level"]) - o.y, z))
			out.append({"id": id, "xform": xform, "tint": tint, "placed": "scatter"})
			used.append([Vector2(x, z), float(s.get("room", gap))])
			if s.has("over"):                    # something long: its whole length is kept clear
				for step in range(1, 5):
					used.append([Vector2(x, z) + down * float(s["over"][0]) * step / 4.0, float(s.get("room", gap))])
			made += 1
	return out


## A "hedge" scatter entry's pieces in square k: runs of a street thing on the square's west
## and north lines (each square answers for those two, so no line is stood twice). A line is
## hedged when the squares either side are both open country, are not one plot of one land,
## one of them is a land in "lands", neither is water, and the line's hash is under "share"
## (Windows 28, part 2). It is cell_size / "every" pieces end to end along the line, less
## those where "where" is under 0.5 and one in "holes"; with "gate"'s chance one piece is
## that thing instead. A line that ends at a street's corner stops at the edge of its junction (item
## 826: a dry wall crossed the lanes at the corners of Oxgate's river flats; "ways" only knows the ways).
## Returns the same as street_things.
func _hedge_pieces(k: Vector2i, s: Dictionary, kinds: Dictionary) -> Array:
	var out: Array = []
	for w in s.get("within", []):      # (the PC's Windows 385: a piece of the country with field lines of its own: its keys take the entry's place there)
		if w is Dictionary and _in_boxes(w.get("squares", []), k):
			s = s.merged(w, true)
	var id := str(s.get("thing", "base:hedge"))
	if not kinds.has(id) or not is_open_country(k) or not lands_here(k):
		return out
	var here := land_at(k)
	var lands: Array = s.get("lands", [])
	var channel := (int(country.get("seed", 0)) * 1000 + int(s.get("seed", 0))) * 16
	var every := float(s.get("every", 5.0))
	var pieces := maxi(1, roundi(cell_size / every))
	var half := cell_size * 0.5
	var o := origin(k)
	var gate: Dictionary = s.get("gate", {})
	var gate_id := str(gate.get("thing", ""))
	for side in 2:
		var other := k + (Vector2i(-1, 0) if side == 0 else Vector2i(0, -1))
		if not is_open_country(other):
			continue
		var there := land_at(other)
		if here["name"] == there["name"] and not (here["plot"] as Array).is_empty() and here["plot"] == there["plot"]:
			continue                             # one field: no hedge across it
		if here["name"] == "water" or there["name"] == "water" or not (lands.has(here["name"]) or lands.has(there["name"])):
			continue
		if Land.unit(k.x, k.y, channel + side) >= float(s.get("share", 1.0)):
			continue
		var rng := RandomNumberGenerator.new()
		rng.seed = Land.h32(k.x, k.y, channel + 8 + side)
		var gate_at := -1
		if kinds.has(gate_id) and rng.randf() < float(gate.get("chance", 0.0)):
			gate_at = rng.randi() % pieces
		var turn := PI * 0.5 if side == 0 else 0.0          # along the line: the west line runs north-south
		var from := ROAD_HALF - half if _street_corner(k) else -half
		var to := half - ROAD_HALF if _street_corner(k + (Vector2i(0, 1) if side == 0 else Vector2i(1, 0))) else half
		for n in pieces:
			var worn := rng.randf() < float(s.get("holes", 0.0))
			var tint := rng.randi()
			var t := -half + every * (n + 0.5)
			var at := Vector2(-half, t) if side == 0 else Vector2(t, -half)
			if worn and n != gate_at:
				continue
			if t - every * 0.5 < from - 0.01 or t + every * 0.5 > to + 0.01:
				continue                             # it would stand in a street's junction
			if where_share(s, k, at.x, at.y) < 0.5:
				continue                             # a way across the line, or the water's edge
			var piece := gate_id if n == gate_at else id
			if piece == gate_id and _gate_leaf_in_way(s, k, at, turn):
				piece = id                           # (Q63: its open leaf, 3.7 m of it, would stand in a way's lane; a hedge's own length stands here)
			out.append({"id": piece, "xform": _stood(kinds[piece], o, at, turn), "tint": tint, "placed": "hedge"})
	return out


## Q63: a field gate's open leaf swings out along the line (the thing's own +x, "field_gate.json": 2.0 to 5.7 m from its middle).
## Is any of that over a place `s`'s "where" keeps clear of ways?
func _gate_leaf_in_way(s: Dictionary, k: Vector2i, at: Vector2, turn: float) -> bool:
	var band = s.get("where", {}).get("ways")
	if band == null:
		return false                                  # (only a way's lane matters: not water, height or bare earth, which would shut a gate on a slope)
	var along := Vector2(cos(turn), -sin(turn))
	var across := Vector2(sin(turn), cos(turn))       # (the leaf's solid stands 0.22 to 0.30 m to one side of the line: "field_gate.json" pos z -0.26)
	for i in 15:                                      # (a probe every 0.27 m of its 3.7 m: the way's edge is found within 0.14 m of the leaf's)
		var d := 2.0 + 3.7 * i / 14.0
		for z in [-0.30, -0.22]:
			var p: Vector2 = at + along * d + across * z
			if Land.band(way_edge_distance(k, p.x, p.y), band) < 0.5:
				return true
	return false


## Does a street of the squares (not a way) meet this corner?
func _street_corner(c: Vector2i) -> bool:
	for b: Vector2i in roads.get(c, []):
		if not is_way(c, b):
			return true
	return false


## Where a street thing stands: on the ground at `at` (x, z from the cell's middle), turned,
## and leaning with the slope along its width if its file says it "tilts".
func _stood(def: Dictionary, o: Vector3, at: Vector2, turn: float) -> Transform3D:
	var basis := Basis(Vector3.UP, turn)
	var foot := Vector3(at.x, height(o.x + at.x, o.z + at.y) - o.y, at.y)
	var span := float(def.get("tilts", 0.0))
	if span > 0.0:
		var side := basis.x * span * 0.5
		var rise := height(o.x + at.x + side.x, o.z + at.y + side.z) - height(o.x + at.x - side.x, o.z + at.y - side.z)
		basis = basis * Basis(Vector3.BACK, atan2(rise, span))
		foot.y = (height(o.x + at.x + side.x, o.z + at.y + side.z) + height(o.x + at.x - side.x, o.z + at.y - side.z)) * 0.5 - o.y
	return Transform3D(basis, foot)


## One kind of street thing as a single mesh ready to draw in batches, its see-through
## parts given their material. Made once (all of them when the city is set up, so the first
## block to show a bus shelter does not pay for it); null if its model file is missing.
func street_mesh(id: String) -> ArrayMesh:
	var def: Dictionary = Mods.data("street").get(id, {})
	var clear: Dictionary = def.get("see_through", {})
	var path := model_path(str(def.get("model", "")), Mods.dir_of(id.get_slice(":", 0)))
	var fresh := not _flat.has(path)
	var mesh := flat_model(path, {"tinted": def.get("tinted", []), "separate": clear.keys()})
	if mesh and fresh:
		var roles: Array = clear.keys()
		for i in roles.size():
			var colour := str(clear[roles[i]])
			if not _see_through.has(colour):
				_see_through[colour] = Look.mat(Color.from_string(colour, Color(0.6, 0.7, 0.8, 0.45)), {"rough": 0.2})
			mesh.surface_set_material(i + 1, _see_through[colour])
	return mesh


## Builds a cell's street things: one draw for each kind, and boxes to bump into.
## (core/ways.gd hands it the things along a way, with a body name of its own.)
## A street thing's batch drawn only as far as its kind's "seen_to" (metres, in its file in
## mods/base/street/; none or 0: as far as the view). From 300 m up the city's middle drew every
## square's bins, hydrants and benches, a draw a kind a square, each a pixel or two (P34). Godot
## measures to the batch's middle, so a copy at the square's near edge goes up to half a square
## sooner. SEEN_MARGIN is the hysteresis, so that one does not blink at the line.
const SEEN_MARGIN := 25.0
static var seen_fault := false        # --draws-fault=seen: no kind's seen_to is kept (tools/draws.gd must FAIL)
static var seen_kept_fault := false   # --draws-fault=kept: none for a piece put back from its file (FAILs once the files are kept)

static func _seen_to(copies: GeometryInstance3D, def: Dictionary) -> void:
	var to := float(def.get("seen_to", 0.0))
	if to <= 0.0 or seen_fault:
		return
	copies.visibility_range_end = to
	copies.visibility_range_end_margin = SEEN_MARGIN


## The same for a street or street things' piece put back from its kept file (core/baked.gd keeps
## nodes, not this setting, so the kept city's stamps are not touched): every batch under a body
## named Street or WayThings whose name is a street kind's.
func seen_to_kept(top: Array) -> void:
	if seen_kept_fault:
		return
	var by_name: Dictionary = {}
	var kinds: Dictionary = Mods.data("street")
	for id: String in kinds:
		var short := id.get_slice(":", 1)
		if not by_name.has(short):
			by_name[short] = kinds[id]
	for n in top:
		if not (n is StaticBody3D and (String(n.name).begins_with("Street") or String(n.name).begins_with("WayThings"))):
			continue
		for c in (n as Node).get_children():
			if c is MultiMeshInstance3D and by_name.has(String(c.name)):
				_seen_to(c, by_name[String(c.name)])


func _stand_street_things(k: Vector2i, root: Node3D, given = null, label := "Street") -> void:
	var things: Array = given if given is Array else street_things(k)
	if things.is_empty():
		return
	var kinds: Dictionary = Mods.data("street")
	var by_kind: Dictionary = {}          # id -> [[where], [colour]]
	var breakable: Array = []             # [key, id, its copy's number in the batch, where]
	for n in things.size():
		var t: Dictionary = things[n]
		# The road and the block each number their copies from zero. Keep the
		# block's saved keys and give road pieces their own negative indices.
		var key := "%d,%d,%d" % [k.x, k.y, -1 - n if label == "WayThings" else n]
		if broken_things.has(key):
			continue                     # broken earlier this game
		if not by_kind.has(t["id"]):
			by_kind[t["id"]] = [[], [], []]
		by_kind[t["id"]][0].append(t["xform"])
		if not t.get("bare", false):     # (a "bare" one brings its solid another way: a bridge's rail, core/ways.gd _fitted_solids)
			by_kind[t["id"]][2].append(t["xform"])
		if kinds[t["id"]].has("breaks"):
			breakable.append([key, t["id"], by_kind[t["id"]][0].size() - 1, t["xform"]])
		var tints: Array = kinds[t["id"]].get("tints", [])
		if not tints.is_empty():
			by_kind[t["id"]][1].append(Color.from_string(str(tints[int(t["tint"]) % tints.size()]), Color.GRAY))
	var body := StaticBody3D.new()
	body.name = label
	root.add_child(body)
	for id: String in by_kind:
		var def: Dictionary = kinds[id]
		var mesh := street_mesh(id)
		if mesh == null:
			continue                         # (flat_model has said which file is missing)
		var copies := Batch.many(mesh, by_kind[id][0], by_kind[id][1])
		copies.name = id.get_slice(":", 1)
		_seen_to(copies, def)
		body.add_child(copies)
		if not _solid_shapes.has(id):
			var made: Array = []
			for s in def.get("solid", []):
				var size: Array = s.get("size", [0.4, 1.0, 0.4])
				var box := BoxShape3D.new()
				box.size = Vector3(size[0], size[1], size[2])
				var pos: Array = s.get("pos", [0, float(size[1]) * 0.5, 0])
				made.append([box, Vector3(pos[0], pos[1], pos[2])])
			_solid_shapes[id] = made
		if def.has("breaks"):
			continue                         # each has a body of its own, below
		for xf: Transform3D in by_kind[id][2]:
			for pair in _solid_shapes[id]:
				var cs := CollisionShape3D.new()
				cs.shape = pair[0]
				cs.transform = xf.orthonormalized() * Transform3D(Basis(), pair[1])     # (a rail fitted to its stretch is drawn shrunk: its solid keeps its size and overlaps the next)
				body.add_child(cs)
	# Things that can be broken (a wooden fence): a body each, so a shot or a car finds which.
	var pieces: Dictionary = root.get_meta("street_pieces", {})   # key -> [the batch, the copy's number, its body] (added to: until Iteration 199 the square's own street things replaced the ways' list)
	for b in breakable:
		var copies: Node = body.get_node_or_null(NodePath(str(b[1]).get_slice(":", 1)))
		if copies == null or not _solid_shapes.has(b[1]):
			continue
		var piece := StaticBody3D.new()
		piece.set_script(StreetPiece)
		piece.name = "Piece_%s" % str(b[0]).replace(",", "_")
		piece.key = b[0]
		piece.thing_id = b[1]
		piece.city = self
		piece.health = float(kinds[b[1]]["breaks"].get("health", 40.0))
		var size: Array = (kinds[b[1]].get("solid", [{}])[0] as Dictionary).get("size", [1, 1, 1])
		piece.body_size = Vector3(size[0], size[1], size[2])
		piece.transform = b[3]
		for pair in _solid_shapes[b[1]]:
			var cs := CollisionShape3D.new()
			cs.shape = pair[0]
			cs.position = pair[1]
			piece.add_child(cs)
		root.add_child(piece)
		pieces[b[0]] = [copies, b[2], piece]
	root.set_meta("street_pieces", pieces)
	# Wires, from each pole to the next: lines, hanging a little, all of a block's in one draw.
	var lines := PackedVector3Array()
	var wire_color := "#1b1c1e"
	var wire_thick := 0.02
	var wire_fade := 220.0
	for t in things:
		if not t.has("wire_to"):
			continue
		var def: Dictionary = kinds[t["id"]]
		wire_color = str(def.get("wire_color", wire_color))
		wire_thick = float(def.get("wire_thick", wire_thick))
		wire_fade = float(def.get("wire_fade", wire_fade))
		for at in def.get("wires", []):
			var from: Vector3 = t["xform"] * Vector3(at[0], at[1], at[2])
			var to: Vector3 = t["wire_to"] * Vector3(at[0], at[1], at[2])
			for i in WIRE_PIECES:
				for f: float in [float(i) / WIRE_PIECES, float(i + 1) / WIRE_PIECES]:
					lines.append(from.lerp(to, f) - Vector3(0, float(def.get("wire_sag", 0.6)) * 4.0 * f * (1.0 - f), 0))
	if not lines.is_empty():
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = lines
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arrays)
		var wires := MeshInstance3D.new()
		wires.name = "Wires"
		wires.mesh = mesh
		wires.material_override = wire_mat_named("%s/%.3f/%.0f" % [wire_color, wire_thick, wire_fade])
		wires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(wires)
