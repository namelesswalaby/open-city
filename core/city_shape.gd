extends "res://core/square.gd"
## What the map makes each square of: the part of the city's start that shapes a square, and the
## lookups a square's shaping asks of it (item 392). core/city.gd extends this script, and this
## one extends core/square.gd, so every function here is the city's own and is called as before.
##
## Moved here from core/city.gd word for word (item 392), so that a kept square's stamp holds this
## file's code and not the whole city's (core/baked.gd, SHAPERS): until then every change to
## city.gd (the queue, the reach, traffic, people, 15 changes in two days) made every kept square on
## every player's machine stale, and the first drive after each update built the city live again.
## What is here: setup()'s reading of the map (_shape: the cells, the corners' heights, the waters,
## open country), the compounds' fences, the roads, the earthworks, the ways, the districts' dress,
## the traffic lights (the junctions' records are drawn from them), the stretches of road near a
## place (core/ways.gd cuts a rail wall's parapet where a road crosses), a block scene's pieces
## stood on the land, and the heights worked out on the main thread (--heights=main).
## What stays in core/city.gd: when a square is built, kept, read, woken or freed, and in what
## order its pieces come (_build_step: a change there that changes what a piece makes must raise
## core/baked.gd's FORM), traffic, routes, people, the signals' posts and the far levels.
## A new function that changes what a square holds goes here or in core/square.gd, not in city.gd.

const BuildingDetail := preload("res://core/building_detail.gd")
const Districts := preload("res://core/districts.gd")
const Dry := preload("res://core/dry.gd")
const STOP_LINE_AT := 11.6       # a stop line is this far from the middle of its junction (as the ground shader paints it and the traffic script expects it)
var waters: Array = []           # the map's "waters": water standing above the sea, each {name, level, cells}
var lo := Vector2i.ZERO          # the map reaches from this square...
var hi := Vector2i.ZERO          # ...to this one: its "extent", and every listed block
var districts: RefCounted        # which district each square is in, and the look its ways wear there (core/districts.gd; the map's "districts", mods/*/districts/)
var _segments: Array = []
var _seg_mid := PackedVector2Array()  # each stretch's middle, flat, in road_segments() order (road_segments_near)
var _seg_grid := {}                   # Vector2i bucket of SEG_BUCKET metres -> PackedInt32Array of stretches whose middle is in it
const SEG_BUCKET := 200.0
var fault_longdrive := false          # tools/longdrive.gd --longdrive-fault: road_segments_near looks at every stretch on the map again, as before Iteration 262 (D3 must fail)
var signal_ways: Dictionary = {} # a junction with lights where a way crosses the squares' streets (two way arms, four street arms) -> true: it has three phases, the way's arms, then north-south, then east-west


## What the map makes each square of, read once at the start (moved from setup(), item 392): the
## cells and their blocks, the corners' heights, the waters, open country, the compounds' fences,
## the roads, the earthworks, the ways, the districts' dress and the traffic lights.
func _shape() -> void:
	cell_size = float(map.get("cell_size", 100.0))
	water_level = float(map.get("water_level", 0.0))
	seabed = float(map.get("seabed", water_level - 6.0))
	waters = map.get("waters", [])
	for fault in Dry.read_map(map.get("dry", [])):
		push_warning("City: %s" % fault)        # (item 354: the map's sealed volumes, never water: core/dry.gd)
	for w in waters:
		for c in w.get("cells", []):
			_water_of[Vector2i(int(c[0]), int(c[1]))] = float(w.get("level", water_level))
		if w.has("banks"):
			var bounds: Array = w.get("keep", [0, 0, 0, 0])
			var start := Vector2(bounds[0], bounds[1])
			var keep := Rect2(start, Vector2(bounds[2], bounds[3]) - start)
			for tile in w["banks"]:
				if tile.size() != 3 or tile[2].size() != 441:
					push_error("Lake bank must contain a 21 x 21 distance grid")
					continue
				_lake_banks[Vector2i(tile[0], tile[1])] = [PackedInt32Array(tile[2]), keep, float(w["level"])]
	_noise = FastNoiseLite.new()
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX
	_noise.seed = int(map.get("seed", 7))
	_noise.frequency = 1.0 / float(map.get("rough_size", 55.0))
	_noise.fractal_octaves = 2
	var heights: Dictionary = map.get("heights", {})
	var first: Array = heights.get("origin", [0, 0])
	var rows: Array = heights.get("rows", [])
	for j in rows.size():
		for i in rows[j].size():
			corner_h[Vector2i(int(first[0]) + i, int(first[1]) + j)] = float(rows[j][i])
	var blocks: Dictionary = BlockScene.merge(Mods.data("blocks"))      # data files, and blocks made as scenes in the editor
	BuildingDetail.set_facades(Mods.data("facades"))
	var listed: Dictionary = {}          # Vector2i -> what the map says about that cell
	var grid: Dictionary = map.get("grid", {})
	var legend: Dictionary = map.get("legend", {})
	var g0: Array = grid.get("origin", [0, 0])
	var g_rows: Array = grid.get("rows", [])
	var g_turns: Array = grid.get("turns", [])
	for j in g_rows.size():
		var row := str(g_rows[j])
		for i in row.length():
			if not legend.has(row[i]):
				if row[i] != " " and row[i] != ".":
					push_warning("City: the map's grid uses '%s', which is not in its legend." % row[i])
				continue
			var entry := {"block": str(legend[row[i]])}
			if j < g_turns.size() and i < str(g_turns[j]).length():
				entry["turn"] = int(str(g_turns[j])[i])
			listed[Vector2i(int(g0[0]) + i, int(g0[1]) + j)] = entry
	for c in map.get("cells", []):
		var at: Array = c.get("at", [0, 0])
		listed[Vector2i(int(at[0]), int(at[1]))] = c
	for k: Vector2i in listed:
		var c: Dictionary = listed[k]
		var id := str(c.get("block", ""))
		if not blocks.has(id):
			push_warning("City: block '%s' is not installed." % id)
			continue
		var block: Dictionary = MapBuilder.turned(blocks[id], int(c.get("turn", 0)))
		var pad := (corner_height(k) + corner_height(k + Vector2i(1, 0)) + corner_height(k + Vector2i(0, 1)) + corner_height(k + Vector2i(1, 1))) * 0.25
		cells[k] = {
			"block_id": id, "block": block, "turn": int(c.get("turn", 0)), "root": null, "live": false, "stash": [], "visited": false,
			"pad": float(c.get("height", block.get("height", pad))), "level": bool(block.get("level", false)),
			"rough": float(block.get("rough", 0.0)),
		}
	lo = Vector2i(1 << 20, 1 << 20)
	hi = Vector2i(-(1 << 20), -(1 << 20))
	for k: Vector2i in cells:
		lo = lo.min(k)
		hi = hi.max(k)
	# Open country: "extent": [west, north, east, south] in squares, both ends counted, and
	# "country": a block's id, or a block written out there. Streets and pavements are the
	# listed blocks'; open country never asks for one.
	var ext = map.get("extent")
	if ext is Array and ext.size() == 4:
		_ext_lo = Vector2i(int(ext[0]), int(ext[1]))
		_ext_hi = Vector2i(int(ext[2]), int(ext[3]))
		var given = map.get("country", {})
		if given is String and not blocks.has(given):
			push_warning("City: the map's country block '%s' is not installed." % given)
		var def: Dictionary = blocks.get(given, {}) if given is String else (given if given is Dictionary else {})
		country = def.duplicate()
		country["roads"] = false
		country["pavement_ring"] = false
		country.erase("compound")
		country_id = str(given) if given is String else "open country"
		has_country = _ext_hi.x >= _ext_lo.x and _ext_hi.y >= _ext_lo.y
		if has_country:
			lo = lo.min(_ext_lo)
			hi = hi.max(_ext_hi)
	if cells.is_empty() and not has_country:
		lo = Vector2i.ZERO
		hi = Vector2i.ZERO
	_fence_compounds()
	_build_roads()


## Junctions where a way crosses the squares' streets: exactly two arms of a way (its
## two directions through) and four of streets. They get lights of three phases.
func six_arm_corners() -> Array:
	var out: Array = []
	for j: Vector2i in roads:
		if j.y == Ways.ROW:
			continue
		var on_way := 0
		var streets := 0
		for n: Vector2i in arms(j):
			if is_way(n, j):
				on_way += 1
			elif n.y != Ways.ROW and (n - j).length_squared() == 1:
				streets += 1
		if on_way == 2 and streets == 4 and arms(j).size() == 6:
			out.append(j)
	return out


# Does a spot (y ignored) lie on the road of any arm of junction j but `own`, out from j's
# middle, within its half width and a metre? (Only where a way comes in: the squares'
# streets meet square, and their posts stand clear of each other already.)
func _in_other_road(j: Vector2i, own: Vector2i, spot: Vector3) -> bool:
	if not arms(j).any(func(m): return is_way(j, m)):
		return false
	var mid := Vector2(corner_pos(j).x, corner_pos(j).z)
	var p := Vector2(spot.x, spot.z) - mid
	for m: Vector2i in arms(j):
		if m == own:
			continue
		var along := Vector2(corner_pos(m).x, corner_pos(m).z) - mid
		var reach := along.length()
		var dir := along / maxf(reach, 0.001)
		var t := clampf(p.dot(dir), 0.0, reach)
		var w = way_of(j, m)
		var half: float = float(w["width"]) * 0.5 if w != null else ROAD_HALF
		if p.distance_to(dir * t) < half + 1.0:
			return true
	return false


## Every stretch of road as [junction_a, junction_b], each listed once. (Not a ramp's named
## join, item 707: nothing is drawn there, nobody is put on it, no place is found on it.)
func road_segments() -> Array:
	if _segments.is_empty():
		for a in roads:
			for b in roads[a]:
				if ways != null and ways.joined.has(a) and ways.joins.has(_road_key(a, b)):
					continue
				if a < b or not roads.get(b, []).has(a):      # (a one-way stretch is listed from its near end only)
					_segments.append([a, b])
	return _segments


## The stretches of road whose middle is within a distance of any of some points, in
## road_segments() order. The traffic asks this every half second: until Iteration 262 it looked
## at every stretch on the map, 4 to 12 ms on base:region (tools/longdrive.gd); now only those
## whose middle lies in a bucket of SEG_BUCKET metres within reach.
func road_segments_near(points: Array, within: float) -> Array:
	var all := road_segments()
	if fault_longdrive:
		var slow: Array = []
		for seg in all:
			var mid: Vector2 = corner_flat(seg[0]).lerp(corner_flat(seg[1]), 0.5)
			for p: Vector3 in points:
				if Vector2(mid.x - p.x, mid.y - p.z).length() <= within:
					slow.append(seg)
					break
		return slow
	if _seg_mid.size() != all.size():
		_seg_mid.resize(all.size())
		_seg_grid.clear()
		for i in all.size():
			var m: Vector2 = corner_flat(all[i][0]).lerp(corner_flat(all[i][1]), 0.5)
			_seg_mid[i] = m
			var b := Vector2i(floori(m.x / SEG_BUCKET), floori(m.y / SEG_BUCKET))
			if not _seg_grid.has(b):
				_seg_grid[b] = PackedInt32Array()
			_seg_grid[b].append(i)
	var found := {}
	for p: Vector3 in points:
		var lo := Vector2i(floori((p.x - within) / SEG_BUCKET), floori((p.z - within) / SEG_BUCKET))
		var hi := Vector2i(floori((p.x + within) / SEG_BUCKET), floori((p.z + within) / SEG_BUCKET))
		for bx in range(lo.x, hi.x + 1):
			for bz in range(lo.y, hi.y + 1):
				var list = _seg_grid.get(Vector2i(bx, bz))
				if list == null:
					continue
				for i: int in list:
					if not found.has(i) and Vector2(_seg_mid[i].x - p.x, _seg_mid[i].y - p.z).length() <= within:
						found[i] = true
	var idx: Array = found.keys()
	idx.sort()
	var out: Array = []
	for i: int in idx:
		out.append(all[i])
	return out


## A block scene's pieces, made by BlockScene.pieces_more over frames, stood on the land where
## the block puts them (as square.gd's _place_pieces does with BlockScene.pieces in one go).
func _stand_pieces(k: Vector2i, root: Node3D, made_list: Array) -> void:
	var cell: Dictionary = cell_at(k)
	var o := origin(k)
	for made in made_list:
		var p: Array = made[0]["pos"]
		var lift: float = 0.0 if cell["level"] else height(o.x + float(p[0]), o.z + float(p[2])) - o.y
		var node: Node3D = made[1]
		node.transform = Transform3D(made[0]["basis"], Vector3(p[0], float(p[1]) + lift, p[2]))
		node.add_to_group("scene_pieces")
		root.add_child(node, true)
	stats["scene_pieces"] = int(stats.get("scene_pieces", 0)) + cell["block"].get("pieces", []).size()


## A big place made of many blocks (an airport, a barracks, a prison) is a "compound":
## every block of it says  "compound": "its name".  The game fences each side of such a
## block that does not face another block of the same compound, so the fence follows the
## outline whatever shape the map gives the place, and nobody has to draw one block for
## every kind of edge and corner.
##   "compound_open": ["north"]      sides of the block (as drawn, before the map turns it) left unfenced
##   "compound_fence": {"height": 2.6, "color": "#6f7478", "inset": 41}      (all three optional)
## A fence of the block's own that is meant to meet that outline says  "compound_run": true:
## where it would run on past the outline (out into a street) it is cut back to it.
func _fence_compounds() -> void:
	var names := ["north", "east", "south", "west"]
	var step := [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
	var half := cell_size * 0.5
	for k: Vector2i in cells:
		var block: Dictionary = cell_at(k)["block"]
		var compound := str(block.get("compound", ""))
		if compound == "":
			continue
		var look: Dictionary = block.get("compound_fence", {})
		var inset := float(look.get("inset", 41.0))
		var tall := float(look.get("height", 2.6))
		var open: Array = []
		for side_name in block.get("compound_open", []):
			open.append(posmod(names.find(str(side_name)) + int(cell_at(k)["turn"]), 4))      # each quarter turn takes north to east
		var added: Array = []
		for side in 4:
			if open.has(side) or in_compound(k + step[side], compound):
				continue
			# The fence runs along this side, `inset` from the middle. At each end it stops at the
			# corner of the compound, runs on to the block's edge if the compound goes on that way,
			# or runs a little past it where the outline turns outwards.
			var along_x := side == 0 or side == 2
			var back := Vector2i(-1, 0) if along_x else Vector2i(0, -1)
			var ends := [-inset, inset]
			for e in 2:
				var next: Vector2i = k + (back if e == 0 else -back)
				if in_compound(next, compound):
					ends[e] = (half + (half - inset if in_compound(next + step[side], compound) else 0.0)) * (-1.0 if e == 0 else 1.0)
			var mid: float = (ends[0] + ends[1]) * 0.5
			var length: float = ends[1] - ends[0]
			var off := inset * (-1.0 if side == 0 or side == 3 else 1.0)
			added.append({
				"id": "compound_fence_%s" % names[side], "pos": [mid if along_x else off, 0, off if along_x else mid],
				"size": [length if along_x else 0.3, tall, 0.3 if along_x else length], "color": str(look.get("color", "#6f7478")),
				"windows": false, "detail": false, "pad": false, "clutter": false, "compound_fence": true,
			})
		var runs: bool = block.get("buildings", []).any(func(b): return b.get("compound_run", false))
		if added.is_empty() and not runs:
			continue
		block = block.duplicate(true)      # (an unturned block is the mod's own copy: leave that as it was)
		for b in block.get("buildings", []):
			if not b.get("compound_run", false):
				continue
			var size: Array = b["size"]
			var axis := 0 if float(size[0]) >= float(size[2]) else 2      # it runs west to east, or north to south
			var from: float = float(b["pos"][axis]) - float(size[axis]) * 0.5
			var to: float = float(b["pos"][axis]) + float(size[axis]) * 0.5
			if not in_compound(k + step[3 if axis == 0 else 0], compound):
				from = maxf(from, -inset)
			if not in_compound(k + step[1 if axis == 0 else 2], compound):
				to = minf(to, inset)
			b["pos"][axis] = (from + to) * 0.5
			size[axis] = maxf(to - from, 0.3)
		block["buildings"] = block.get("buildings", []) + added
		cells[k]["block"] = block


## Is this cell part of the compound of that name?
func in_compound(k: Vector2i, compound: String) -> bool:
	return cells.has(k) and str(cells[k]["block"].get("compound", "")) == compound


## Does this cell want streets along its sides? (Shore and open country say no.)
func _wants_roads(k: Vector2i) -> bool:
	return cells.has(k) and cells[k]["block"].get("roads", true)


func _add_road(a: Vector2i, b: Vector2i) -> void:
	for pair in [[a, b], [b, a]]:
		if not roads.has(pair[0]):
			roads[pair[0]] = []
		if not roads[pair[0]].has(pair[1]):
			roads[pair[0]].append(pair[1])


func _build_roads() -> void:
	var beside := [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]
	for k in cells:
		for side in 4:
			if _wants_roads(k) or _wants_roads(k + beside[side]):
				var ends := _side_ends(k, side)
				_add_road(ends[0], ends[1])
	# The map's own "roads": runs of junctions, joined by straight lines along the grid.
	for run in map.get("roads", []):
		for n in run.size() - 1:
			var at := Vector2i(int(run[n][0]), int(run[n][1]))
			var to := Vector2i(int(run[n + 1][0]), int(run[n + 1][1]))
			if at.x != to.x and at.y != to.y:
				push_warning("City: a road from %s to %s is not straight along the grid; skipped." % [at, to])
				continue
			while at != to:
				var next := at + Vector2i(signi(to.x - at.x), signi(to.y - at.y))
				_add_road(at, next)
				at = next
	# The map's "main_roads": the same kind of runs. They are roads too, and they outrank the rest.
	_ranks.clear()
	for entry in map.get("main_roads", []):
		var run: Array = entry.get("run", []) if entry is Dictionary else entry
		var rank := maxi(1, int(entry.get("rank", 1))) if entry is Dictionary else 1
		var speed := float(entry.get("speed", 0.0)) if entry is Dictionary else 0.0
		for n in run.size() - 1:
			var at := Vector2i(int(run[n][0]), int(run[n][1]))
			var to := Vector2i(int(run[n + 1][0]), int(run[n + 1][1]))
			if at.x != to.x and at.y != to.y:
				push_warning("City: a main road from %s to %s is not straight along the grid; skipped." % [at, to])
				continue
			while at != to:
				var next := at + Vector2i(signi(to.x - at.x), signi(to.y - at.y))
				_add_road(at, next)
				_ranks[_road_key(at, next)] = {"rank": rank, "speed": speed}
				at = next
	_take_store_roads()
	# The map's "earthworks": the land cut, filled or set over an area (core/earthworks.gd), read
	# before the ways, which take their heights from the shaped land (its rule 5).
	earth = Earthworks.new()
	earth.break_flat = "--earth-break=flat" in OS.get_cmdline_user_args()
	earth.break_wide = "--earth-break=wide" in OS.get_cmdline_user_args()
	earth.lowest = _earth_lowest
	earth.setup(map.get("earthworks", []), cell_size)
	for fault in earth.faults:
		push_warning("City: earthworks: %s." % fault)
	# The map's "ways": roads that lie anywhere. Their junctions join the rest (core/ways.gd).
	ways = Ways.new()
	ways.setup(self, map.get("ways", []))
	for fault in ways.faults:
		push_warning("City: ways: %s." % fault)
	districts = Districts.new()
	districts.fault_younger = "--districtlook-fault" in OS.get_cmdline_user_args()
	districts.setup(map.get("districts", {}), Mods.data_by_id("districts"), cell_size, func(n: String) -> bool: return not ways.look_of(n).is_empty())
	for fault in districts.faults:
		push_warning("City: districts: %s." % fault)
	# Each square's block wears its district's dress (rules 3, 4 and 5; Iteration 252), before
	# anything of it is built, stood on the land or stamped for the kept city.
	districts.fault_dress = "--dress-fault" in OS.get_cmdline_user_args()
	var street_defs: Dictionary = Mods.data("street")
	districts.has_thing = func(id: String) -> bool: return street_defs.has(id)
	districts.mix_default = map.get("street_mix", {}) if map.get("street_mix", {}) is Dictionary else {}
	if districts.count() > 0:
		for k: Vector2i in cells:
			var cell: Dictionary = cells[k]
			var worn: Dictionary = districts.dress(cell["block"], k)
			if not is_same(worn, cell["block"]):
				cell["block"] = worn
				cell.erase("on_land")
	# Traffic lights where main roads meet, if the map wants them.
	signals.clear()
	signal_ways.clear()
	var lights = map.get("traffic_lights")
	if lights is Dictionary:
		if lights.get("main_roads", true):
			for j: Vector2i in roads:
				var main_arms := 0
				for n: Vector2i in roads[j]:
					if road_rank(n, j) > 0:
						main_arms += 1
					if is_way(n, j):
						main_arms = -99          # (lights stand square to the grid and show by north-south or east-west: none where a way comes in. There traffic gives way by rank: line_at says "give_way" to the lesser road)
				if main_arms >= 3:
					signals[j] = posmod(j.x + j.y, 2) == 1
		var six: Array = six_arm_corners()
		if lights.get("six_arms", true):          # (a six-arm corner: lights of three phases, the way's arms first)
			for j: Vector2i in six:
				signals[j] = false
				signal_ways[j] = true
		for at in lights.get("also", []):
			var j := Vector2i(int(at[0]), int(at[1]))
			if six.has(j):
				signals[j] = false
				signal_ways[j] = true
			elif roads.get(j, []).size() >= 3:
				signals[j] = posmod(j.x + j.y, 2) == 1
		for at in lights.get("not", []):
			signals.erase(Vector2i(int(at[0]), int(at[1])))
			signal_ways.erase(Vector2i(int(at[0]), int(at[1])))
	# Where each light stands: beside the stop line, on the driver's own side of the road.
	signal_posts.clear()
	for j: Vector2i in signals:
		var mid := corner_pos(j) * Vector3(1, 0, 1)
		for n: Vector2i in arms(j):
			if not roads.get(n, []).has(j):
				continue                         # (a one-way stretch out of j: no traffic comes in along it)
			var going := ((corner_pos(j) - corner_pos(n)) * Vector3(1, 0, 1)).normalized()
			var back := STOP_LINE_AT + 0.4
			var aside := ROAD_HALF + 1.0
			var w = way_of(n, j)
			if w != null:                        # (a way: its own width)
				aside = float(w["width"]) * 0.5 + 1.0
			var spot := mid - going * back + going.cross(Vector3.UP) * aside
			while back < 60.0 and _in_other_road(j, n, spot):
				back += 1.0                      # (where a way crosses, a post by the stop line would stand in its lanes: back along the arm until it is clear)
				spot = mid - going * back + going.cross(Vector3.UP) * aside
			signal_posts.append([j, n, spot, going])
		# A store's road comes in at the lights too. No traffic is listed along it, but whoever drives out of the lot sees a light.
		for sr: Dictionary in store_roads:
			if sr["from"] == j:
				var along := ((corner_pos(j) - corner_pos(sr["to"])) * Vector3(1, 0, 1)).normalized()
				signal_posts.append([j, sr["to"], mid - along * (STOP_LINE_AT + 0.4) + along.cross(Vector3.UP) * (STORE_ROAD_HALF + 1.0), along])
	ways.junction_records()                  # the junctions' records, which the ways are drawn from (core/junctions.gd; needs the lights above)
	# N9: at a junction the ways draw, its lights stand in its "signal" slots, not where the search
	# above put them: level with the middle of the waiting line, 0.65 m behind the kerb's face,
	# on its pavement's top (the fifth entry: metres above the land).
	if ways.junctions != null and ways.slot_lamps:
		var kept: Array = []
		for post: Array in signal_posts:
			if not ways.junctions.records.get(post[0], {}).get("drawn", false):
				kept.append(post)
		for j: Vector2i in signals:
			var rec: Dictionary = ways.junctions.records.get(j, {})
			if not rec.get("drawn", false):
				continue
			for s: Dictionary in rec["slots"]:
				if s["what"] != "signal":
					continue
				var a: Dictionary = rec["arms"][s["arm"]]
				var lift: float = ways.LIFT + float(a["kerb_h"]) if float(a["outer"]) > float(a["paved"]) + 0.01 and float(a["kerb_h"]) > 0.0 else 0.0
				var u: Vector2 = a["dir"]
				kept.append([j, a["to"], Vector3(s["at"].x, 0.0, s["at"].y), Vector3(-u.x, 0.0, -u.y), lift])
		signal_posts = kept
	_segments.clear()
	_seg_mid.clear()
	_seg_grid.clear()
	_lines.clear()


## The map's "store_roads": streets given over to the store beside them, [{"from": [x, z], "to": [x, z], "lot": [x, z]}].
## "from" is the junction the store's road is driven in from, "to" the one where it used to come out (a truck gate stands
## there now, in the store's own block), "lot" the store's square. The stretch is no street any more: no traffic, no bus and no
## route is listed along it, and the ground draws a narrower road in its place (core/square.gd, GROUND_SHADER).
func _take_store_roads() -> void:
	store_roads.clear()
	for e: Dictionary in map.get("store_roads", []):
		var a := Vector2i(int(e["from"][0]), int(e["from"][1]))
		var b := Vector2i(int(e["to"][0]), int(e["to"][1]))
		var lot := Vector2i(int(e["lot"][0]), int(e["lot"][1]))
		if absi(a.x - b.x) + absi(a.y - b.y) != 1 or not roads.get(a, []).has(b) or not cells_beside(a, b).has(lot):
			push_warning("City: no street from %s to %s beside square %s to make a store's road of; skipped." % [a, b, lot])
			continue
		roads[a].erase(b)
		roads[b].erase(a)
		_ranks.erase(_road_key(a, b))
		store_roads.append({"from": a, "to": b, "lot": lot})


## The shape of a cell's land is the longest piece of building it, so the piece-by-piece
## builder works it out in two halves. (Anything that asks in between works it all out at once.)
func _heights_half(k: Vector2i, second: bool) -> void:
	var cell: Dictionary = cell_at(k)
	if cell.has("heights"):
		return
	var wide := int(cell_size / STEP) + 1 + 6
	if not second:
		var fresh := PackedFloat32Array()
		fresh.resize(wide * wide)
		cell["heights_half"] = _height_rows(k, fresh, wide, 0, wide >> 1)
	elif cell.has("heights_half"):
		cell["heights"] = _height_rows(k, cell["heights_half"], wide, wide >> 1, wide)
		cell.erase("heights_half")
