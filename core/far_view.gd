extends RefCounted
## The far view: a rough model of the whole map, seen through the haze.
##
## Real blocks are only built near a player. Beyond them, this stands in: for every cell,
## the land as a coarse sheet, each building as a plain box in its own colour, and each
## scattered tree as one box of leaves (in the tree's own colour, and as slim as its kind). The city hides a cell's stand-in the moment the
## real block is built and shows it again when the block is taken down, so hills and the
## skyline are always there and nothing appears out of thin air.
##
## Far-off cells are drawn in groups (GROUP cells a side): one sheet of land and one batch
## of boxes for the whole group, two draws however many cells. Only a group with a real
## block built somewhere in it is drawn cell by cell (two draws a cell), so that the built
## cells can be left out. On a map of a thousand cells that is a few hundred draws, not
## two thousand. Nothing here is ever lit by lamps or given shadows.

const BuildingDetail := preload("res://core/building_detail.gd")
const Ways := preload("res://core/ways.gd")

## The colour of ground seen through water: sand at the shore, and from 0.5 m down it goes over, by 3 m, to the seabed's own colour,
## because the seabed plane (core/city.gd _build_sea) is what a player sees under the water wherever no ground mesh stands, and the
## far stand-ins of the lake's bed were a darkened sand: three surfaces, three shades, hard-edged bands across open water.
static func under(sand: Color, bed: Color, wet: float, y: float) -> Color:
	var base := sand.darkened(clampf((wet - y) / 4.0, 0.0, 1.0) * 0.5)
	return base.lerp(bed, clampf((wet - y - 0.5) / 2.5, 0.0, 1.0))


const SQUARE := 20.0             # size of one square of the coarse land
const SMALLEST := 2.5            # a building lower than this is not worth a box
const GROUP := 4                 # a far-off group is this many cells a side
const FAR_PAINT := 8.0           # a block with "far_paint" shows its slabs of paint at least this wide

const SHADER := """
shader_type spatial;
void vertex() {
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
"""

# --- item 241: the far city's lit windows at night ---
#
# A building's box carries its share of lit windows in its colour's alpha (_box_list: 0.5 x lit,
# so below 0.5); a tree's, a slab's and the land's alpha is 1 and they stay dark. On its walls the
# box is cut into bays and floors (the near walls' 2.8 m and 3.2 m), and each window is lit or dark
# by a hash, at the near shader's share and from its lamps (BuildingDetail.far_lit). Far off, where
# one dot of the picture holds several windows, it settles to their average glow, so it does not
# shimmer. No light is cast: it is only an emissive. with_windows() puts it into a box shader.
const NIGHT_HEAD := """
global uniform float oc_night;
global uniform float oc_dark_share;
uniform vec4 lights[8];
uniform vec3 mean_lamp = vec3(1.0, 0.85, 0.6);
uniform float window_share = 0.206;      // the glass's share of a bay times a lit window's mean brightness (0.52 x 0.46 x 0.86)
uniform vec2 window_cell = vec2(2.8, 3.2);
varying vec3 win_p;
varying float win_lit;
varying float win_seed;
float win_hash(vec2 p, float seed) {
	return fract(sin(dot(p, vec2(127.1, 311.7)) + seed * 17.0) * 43758.5453);
}
"""
const NIGHT_VERTEX := """
	win_lit = COLOR.a < 0.75 ? COLOR.a * 2.0 : 0.0;
	win_p = vec3(0.0);
	win_seed = 0.0;
	if (win_lit > 0.0 && abs(NORMAL.y) < 0.5) {
		vec3 sc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
		bool on_x = abs(NORMAL.x) > 0.5;
		float across = on_x ? (VERTEX.z + 0.5) * sc.z : (VERTEX.x + 0.5) * sc.x;
		float side = on_x ? (NORMAL.x > 0.0 ? 1.0 : 2.0) : (NORMAL.z > 0.0 ? 3.0 : 4.0);
		win_p = vec3(across / window_cell.x, (VERTEX.y + 0.5) * sc.y / window_cell.y, side);
		win_seed = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.9898, 78.233))) * 437.5453) + side * 0.37;
	} else {
		win_lit = 0.0;
	}
"""
const NIGHT_FRAGMENT := """
	vec3 win_glow = vec3(0.0);
	if (win_lit > 0.0 && oc_night > 0.0) {
		vec2 id = floor(win_p.xy);
		vec2 f = fract(win_p.xy);
		float share = win_lit * (1.0 - oc_dark_share);
		vec3 one = vec3(0.0);
		if (win_hash(id, win_seed) > 1.0 - share && f.x > 0.24 && f.x < 0.76 && f.y > 0.34 && f.y < 0.80) {
			float pick = win_hash(id + 7.0, win_seed);
			vec3 lamp = lights[7].rgb;
			for (int i = 0; i < 8; i++) {
				if (pick <= lights[i].a) {
					lamp = lights[i].rgb;
					break;
				}
			}
			one = lamp * (0.55 + 0.9 * win_hash(id + 3.0, win_seed)) * 0.86;
		}
		float fw = max(fwidth(win_p.x), fwidth(win_p.y));
		win_glow = mix(one, mean_lamp * share * window_share, smoothstep(0.3, 0.9, fw)) * oc_night;
	}
	EMISSION = win_glow;
"""


## A box shader with the night windows put in (its code must have "void vertex() {" and end its
## fragment with "}\n" as the last line). The material made from it is handed to BuildingDetail.far_lit.
static func with_windows(code: String) -> String:
	var at := code.find("void vertex() {")
	code = code.substr(0, at) + NIGHT_HEAD + "void vertex() {" + NIGHT_VERTEX + code.substr(at + "void vertex() {".length())
	var last := code.rstrip("\n").rfind("}")
	return code.substr(0, last) + NIGHT_FRAGMENT + "}\n"


## Which group a cell is in.
static func group_of(k: Vector2i) -> Vector2i:
	return Vector2i(floori(k.x / float(GROUP)), floori(k.y / float(GROUP)))


## Builds the stand-in for every cell. Returns Vector2i -> Node3D (the cell's own stand-in),
## and fills `groups` with group -> [the node holding its cells' own stand-ins, the node
## holding the whole group as two draws, the cells in it]. To begin with every group is
## shown whole; the city switches a group to cell by cell when a block in it is built.
static func build(city: Node3D, parent: Node3D, groups: Dictionary = {}) -> Dictionary:
	var shader := Shader.new()
	shader.code = with_windows(SHADER)
	var mat := ShaderMaterial.new()
	mat.shader = shader
	BuildingDetail.far_lit(mat)
	var box := BoxMesh.new()
	var head := lamp_head()
	var lamp_mat: Material = city.lamp_material() if city.has_method("lamp_material") else null
	var out: Dictionary = {}
	var gathered: Dictionary = {}        # group -> [land arrays, the list of boxes]
	for k: Vector2i in city.cells:
		var g := group_of(k)
		if not groups.has(g):
			var holder := Node3D.new()
			holder.name = "Group_%d_%d" % [g.x, g.y]
			parent.add_child(holder)
			var by_cell := Node3D.new()
			by_cell.name = "Cells"
			by_cell.visible = false
			holder.add_child(by_cell)
			var whole := Node3D.new()
			whole.name = "Whole"
			holder.add_child(whole)
			groups[g] = [by_cell, whole, []]
			gathered[g] = [[PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array()], [], []]
		var node := Node3D.new()
		node.name = "Far_%d_%d" % [k.x, k.y]
		groups[g][0].add_child(node)
		groups[g][2].append(k)
		var land := _land_arrays(city, k)
		node.add_child(_land_mesh(land, mat))
		var into: Array = gathered[g][0]
		var first: int = into[0].size()
		into[0].append_array(land[0])
		into[1].append_array(land[1])
		into[2].append_array(land[2])
		for i: int in land[3]:
			into[3].append(first + i)
		var list := _box_list(city, k)
		if not list.is_empty():
			node.add_child(_box_batch(list, box, mat))
			gathered[g][1].append_array(list)
		var heads := lamp_list(city, k)
		if not heads.is_empty() and lamp_mat != null:
			var hb := _box_batch(heads, head, lamp_mat)
			hb.name = "Lamps"
			node.add_child(hb)
			gathered[g][2].append_array(heads)
		out[k] = node
	for g: Vector2i in gathered:
		groups[g][1].add_child(_land_mesh(gathered[g][0], mat))
		if not gathered[g][1].is_empty():
			groups[g][1].add_child(_box_batch(gathered[g][1], box, mat))
		if not gathered[g][2].is_empty():
			var hb := _box_batch(gathered[g][2], head, lamp_mat)
			hb.name = "Lamps"
			groups[g][1].add_child(hb)
	return out


# Item 241: far off, a square's street lamps are their lit heads alone, in the near lamps' own
# material (city.lamp_material()), so they come on and go off with them (city.set_lamps) and glow
# in the same colour. A head is bigger than the near lens (LAMP_HEAD), so that it is still a dot
# of light a kilometre off; it casts no light.
const LAMP_HEAD := Vector3(1.1, 0.35, 1.1)
const LAMP_LENS := 5.2           # the lens's height on the post (as square.gd's _stand_lamps when the model gives none)


## --far-lights-break: the far view as before item 241 (no lit windows, no lamp heads), for
## tools/far_lights.gd to show that it fails.
static func broken() -> bool:
	return OS.get_cmdline_user_args().has("--far-lights-break")


static func lamp_head() -> BoxMesh:
	var m := BoxMesh.new()
	m.size = LAMP_HEAD
	return m


## Where a square's lamp heads are, far off: [[Transform3D, Color], ...] (one per post of
## city.lamp_spots: its pavement ring and the block's own lamps). Empty where the map has none.
static func lamp_list(city: Node3D, k: Vector2i) -> Array:
	if broken() or not city.has_method("lamp_spots") or not city.map.get("street_lamps", true):
		return []
	var o: Vector3 = city.origin(k)
	var out: Array = []
	var spots: Array = city.lamp_spots(k)
	for part: Array in spots:
		for xf: Transform3D in part:
			out.append([Transform3D(Basis(), o + xf.origin + Vector3.UP * LAMP_LENS), Color.WHITE])
	return out


## One cell's coarse land: [points, normals, colours, the triangles' corners].
static func _land_arrays(city: Node3D, k: Vector2i) -> Array:
	var cell: Dictionary = city.cells[k]
	var block: Dictionary = cell["block"]
	var map: Dictionary = city.map
	var size: float = city.cell_size
	var n := int(size / SQUARE) + 1
	var x0 := k.x * size - size * 0.5
	var z0 := k.y * size - size * 0.5
	var lot := Color.from_string(str(block.get("ground_color", map.get("lot_color", "#77736b"))), Color.GRAY)
	if block.get("land_ground", false):
		lot = city.land_color(k, lot)            # (a block standing in its field: core/square.gd, _ground_look)
	var road := Color.from_string(str(map.get("road_color", "#3a3a3d")), Color.DIM_GRAY)
	var sand := Color.from_string(str(map.get("sand_color", "#b9ad86")), Color.KHAKI)
	var bed_c := Color.from_string(str(map.get("seabed_color", "#3d4a44")), Color.DARK_SLATE_GRAY)
	var streets: Array = []
	for side in 4:
		streets.append(city._side_has_road(k, side))
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var indices := PackedInt32Array()
	for j in n:
		for i in n:
			var x := x0 + i * SQUARE
			var z := z0 + j * SQUARE
			var y: float = city.height(x, z)
			verts.append(Vector3(x, y, z))
			normals.append(Vector3(city.height(x - 4.0, z) - city.height(x + 4.0, z), 8.0, city.height(x, z - 4.0) - city.height(x, z + 4.0)).normalized())
			var c := lot
			if (i == 0 and streets[0]) or (i == n - 1 and streets[1]) or (j == 0 and streets[2]) or (j == n - 1 and streets[3]):
				c = road
			var wet: float = city.water_of(k)
			if y < wet + 1.2:
				c = under(sand, bed_c, wet, y)
			colours.append(c.srgb_to_linear())      # colours stored in a mesh are read as light, not as paint
	for j in n - 1:
		for i in n - 1:
			var a := j * n + i
			indices.append_array([a, a + 1, a + n + 1, a, a + n + 1, a + n])
	return [verts, normals, colours, indices]


static func _land_mesh(land: Array, mat: Material) -> MeshInstance3D:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = land[0]
	arrays[Mesh.ARRAY_NORMAL] = land[1]
	arrays[Mesh.ARRAY_COLOR] = land[2]
	arrays[Mesh.ARRAY_INDEX] = land[3]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.name = "Land"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## One cell's buildings and trees as boxes: [[Transform3D, Color], ...].
static func _box_list(city: Node3D, k: Vector2i) -> Array:
	var o: Vector3 = city.origin(k)
	var list: Array = []                 # [Transform3D, Color]
	var land: Dictionary = city._on_land(k)
	var offered: Array = land.get("facades", [])
	for b in land.get("buildings", []):
		var size: Array = b.get("size", [10, 4, 10])
		if float(size[1]) < SMALLEST or maxf(size[0], size[2]) < 3.0:
			continue
		var pos: Array = b.get("pos", [0, 0, 0])
		# A little taller than the walls, to stand for the roof the real building will have.
		var tall: float = float(size[1]) + BuildingDetail.roof_height(b, Vector3(size[0], size[1], size[2])) * 0.6
		var at := o + Vector3(pos[0], float(pos[1]) + tall * 0.5, pos[2])
		var col := Color.from_string(str(b.get("color", "#9a8f7d")), Color.GRAY).srgb_to_linear()
		if not broken():
			col.a = 0.5 * BuildingDetail.lit_share(b, Vector3(size[0], size[1], size[2]), offered)    # item 241: its lit windows at night
		list.append([Transform3D(Basis().scaled(Vector3(size[0], tall, size[2])), at), col])
	# "far_paint": true in a block file: its big slabs of paint are seen from far off too (a
	# runway, an apron), as thin sheets just above the land, later slabs above earlier ones.
	if city.cells[k]["block"].get("far_paint", false):
		var lift := 0.1
		for slab in city.cells[k]["block"].get("paint", []):
			var size: Array = slab.get("size", [1, 0, 1])
			if minf(float(size[0]), float(size[2])) < FAR_PAINT:
				continue
			var p: Array = slab.get("pos", [0, 0, 0])
			var at := o + Vector3(p[0], 0.0, p[2])
			at.y = city.height(at.x, at.z) + lift
			lift += 0.04
			list.append([Transform3D(Basis().scaled(Vector3(size[0], 0.04, size[2])), at), Color.from_string(str(slab.get("color", "#8d8d88")), Color.GRAY).srgb_to_linear()])
	for s in city.cells[k]["block"].get("scatter", []):
		var kinds: Array = city.tree_kinds(k, s)
		var slim: Array = []              # per kind: how wide its box is, as a share of the tree's height
		for kind in kinds:
			var mesh: ArrayMesh = city.flat_model(kind["path"], city.TREE_FLAT)
			slim.append(0.46 if mesh == null else mesh.get_aabb().size.x / mesh.get_aabb().end.y * 0.66 * kind["width"])
		var spots: Array = city.scatter_spots(k, s)
		for n in spots.size():
			var h: float = spots[n][1]
			var w: float = h * slim[n % kinds.size()]
			var at: Vector3 = o + spots[n][0] + Vector3.UP * h * 0.66
			list.append([Transform3D(Basis(Vector3.UP, spots[n][2]).scaled(Vector3(w, h * 0.64, w)), at), city.tree_tint(kinds, n).srgb_to_linear()])
	return list


static func _box_batch(list: Array, box: Mesh, mat: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = box
	mm.instance_count = list.size()
	for i in list.size():
		mm.set_instance_transform(i, list[i][0])
		mm.set_instance_color(i, list[i][1])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Boxes"
	mmi.multimesh = mm
	mmi.material_override = mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi


# --- the far ways (Ada's design, iteration 135, part 1, 1) ---
#
# The map's ways seen from far off: one mesh for the whole map, made once at start. For
# each stretch a flat ribbon as wide as its carriageway (lanes, median and shoulder: what
# the near view paves, so nothing changes width at the swap), in its kind's surface colour
# (ways_look.json; the map's way_color otherwise). On the land it lies WAYS_LIFT above
# whichever is higher, the road or the coarse far land under it (which does not know
# cuttings); a deck lies on its own heights. No paint, kerbs, barriers or lamps. A square's
# part is left out while the real square is built (mask_ways(), from city._far_show), as
# the far sheet of open country is. Something is always drawn (docs/lessons/streaming.md,
# row 3).

const WAYS_STEP := 20.0          # a ribbon on the land follows it in pieces this long (the far land's own square)
const WAYS_LIFT := 0.5           # metres above the far land (or the road, if higher)
const DECK_LIFT := 0.05          # metres above a deck's top
const PAINT_LIFT := 0.06         # a far line above its ribbon (the median half this): far off, less fights the ribbon

const WAYS_SHADER := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D built : filter_nearest, repeat_disable;
uniform vec4 box;
uniform float min_px = 1.0;
uniform float screen_h = 1080.0;
uniform float lane = 3.5;               // a lane's width (Ways.LANE): paint keeps its floor while a lane is 2 pixels or more
varying vec2 place;
varying vec3 surf;
varying float paint_k;
void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	place = (wp.xz - box.xy) * box.zw;
	surf = CUSTOM0.rgb;
	paint_k = 1.0;
	// Item 348: a strip of paint (UV2.y its width in metres, UV2.x its side, -1 or 1; UV the ribbon's
	// across, flat) thinner than min_px on the screen lit a pixel here and there and none between: far
	// off the lines sparkled white and the road read pale. Such a strip is widened to min_px and its
	// paint thinned by as much, so a pixel shows the share of it that is paint, as the eye would.
	if (UV2.y > 0.0) {
		vec3 to_cam = CAMERA_POSITION_WORLD - wp;
		float dist = max(length(to_cam), 0.01);
		vec3 across = vec3(UV.x, 0.0, UV.y);
		float c = dot(across, to_cam / dist);
		float seen = UV2.y * sqrt(max(0.02, 1.0 - c * c));
		// (VIEWPORT_SIZE is not to be trusted in vertex() on every renderer: screen_h stands in where it reads none)
		float high = VIEWPORT_SIZE.y > 1.0 ? VIEWPORT_SIZE.y : screen_h;
		float pixel = 2.0 * dist / (abs(PROJECTION_MATRIX[1][1]) * high);
		float f = clamp(min_px * pixel / seen, 1.0, 400.0);
		VERTEX += across * (UV2.x * UV2.y * 0.5 * (f - 1.0));
		// Item 386 (walaby: the far motorway "a slab, not a road", with no lane lines): thinned by f alone, a
		// 0.2 m line is 7 % paint at a kilometre and the lines are gone. A strip keeps at least its floor
		// (CUSTOM0.a, from the look's far_floor) while its lanes still stand apart on the screen (a lane 2
		// pixels wide or more), fading to nothing by 1 pixel, where lines would run together into a pale band.
		float lane_px = lane * sqrt(max(0.02, 1.0 - c * c)) / pixel;
		paint_k = max(1.0 / f, CUSTOM0.a * smoothstep(1.0, 2.0, lane_px));
	}
}
void fragment() {
	if (texture(built, place).r > 0.5) {
		discard;
	}
	// Item 28: the ribbon's triangles are wound facing down, and a two-sided material turns a
	// back face's normal over: the sun never lit it, and it read darker and greyer than the
	// near road it stands for. A far way lies flat, so its normal is the world's up.
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = mix(surf, COLOR.rgb, paint_k);
	ROUGHNESS = 0.95;
}
"""


## The height of the coarse far land at a place, as it is drawn: a listed cell's 20 m
## squares (from city.height), open country's one square a cell (from its corners), or the
## land's own shape where neither is drawn.
static func far_land(city: Node3D, x: float, z: float, cache: Dictionary = {}) -> float:
	var size: float = city.cell_size
	var k := Vector2i(roundi(x / size), roundi(z / size))
	if city.cells.has(k):
		var x0 := k.x * size - size * 0.5
		var z0 := k.y * size - size * 0.5
		var fi := (x - x0) / SQUARE
		var fj := (z - z0) / SQUARE
		var last := int(size / SQUARE) - 1
		var i := clampi(floori(fi), 0, last)
		var j := clampi(floori(fj), 0, last)
		var u := clampf(fi - i, 0.0, 1.0)
		var v := clampf(fj - j, 0.0, 1.0)
		var h00 := _grid_h(city, x0 + i * SQUARE, z0 + j * SQUARE, cache)
		var h11 := _grid_h(city, x0 + (i + 1) * SQUARE, z0 + (j + 1) * SQUARE, cache)
		# The square's two triangles, as _land_arrays makes them: (a, a+1, a+n+1) and (a, a+n+1, a+n).
		if u >= v:
			var h10 := _grid_h(city, x0 + (i + 1) * SQUARE, z0 + j * SQUARE, cache)
			return h00 + (h10 - h00) * u + (h11 - h10) * v
		var h01 := _grid_h(city, x0 + i * SQUARE, z0 + (j + 1) * SQUARE, cache)
		return h00 + (h11 - h01) * u + (h01 - h00) * v
	if city.has_country and k.x >= city._ext_lo.x and k.x <= city._ext_hi.x and k.y >= city._ext_lo.y and k.y <= city._ext_hi.y:
		var sb: float = city.seabed
		var a: float = city.corner_h.get(k, sb)
		var b: float = city.corner_h.get(k + Vector2i(1, 0), sb)
		var c: float = city.corner_h.get(k + Vector2i(1, 1), sb)
		var d: float = city.corner_h.get(k + Vector2i(0, 1), sb)
		var u := clampf((x - (k.x - 0.5) * size) / size, 0.0, 1.0)
		var v := clampf((z - (k.y - 0.5) * size) / size, 0.0, 1.0)
		# Its two triangles, as _build_far_country makes them: (a, b, c) and (a, c, d).
		if u >= v:
			return a + (b - a) * u + (c - b) * v
		return a + (c - d) * u + (d - a) * v
	return city.height(x, z)


static func _grid_h(city: Node3D, x: float, z: float, cache: Dictionary) -> float:
	var key := Vector2i(roundi(x), roundi(z))
	if not cache.has(key):
		cache[key] = city.height(x, z)
	return cache[key]


## Builds the far ways. Returns {} for a map with no ways, else {"node": the MeshInstance3D,
## "mask": Image (one dot a square, white where the real square is built), "tex", "lo": the
## mask's first square, "stale", "triangles", "ms"}.
static func build_ways(city: Node3D, parent: Node3D) -> Dictionary:
	var ways = city.ways
	if ways == null or ways.seg.is_empty():
		return {}
	var began := Time.get_ticks_msec()
	var size: float = city.cell_size
	var lo := Vector2i(1 << 30, 1 << 30)
	var hi := -lo
	for k: Vector2i in ways.near:
		lo = lo.min(k)
		hi = hi.max(k)
	var mask := Image.create_empty(hi.x - lo.x + 1, hi.y - lo.y + 1, false, Image.FORMAT_R8)
	var tex := ImageTexture.create_from_image(mask)
	var shader := Shader.new()
	shader.code = WAYS_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("built", tex)
	mat.set_shader_parameter("lane", Ways.LANE)
	mat.set_shader_parameter("box", Vector4((lo.x - 0.5) * size, (lo.y - 0.5) * size, 1.0 / (mask.get_width() * size), 1.0 / (mask.get_height() * size)))
	var plain := Color.from_string(str(city.map.get("way_color", city.map.get("road_color", "#3a3a3d"))), Color.DIM_GRAY)
	var verts := PackedVector3Array()
	var colours := PackedColorArray()
	var indices := PackedInt32Array()
	# (item 348) per vertex: the surface under it, the strip's across, and its side and width. Plain arrays,
	# packed at the end: a packed array held in a dictionary is copied by append(), and the copy thrown away.
	var extra := {"surf": [], "uv": [], "uv2": []}
	var cache: Dictionary = {}
	for id in ways.seg.size():
		var s: PackedFloat32Array = ways._ready_seg(id)
		var w: Dictionary = ways.list[ways.seg_way[id]]
		var look: Dictionary = ways.look_of(str(w["kind"]))
		var half: float = float(w["width"]) * 0.5 + (float(look.get("shoulder", ways.VERGE)) if not look.is_empty() else ways.VERGE)
		var surface: Dictionary = look["surface"] if look.get("surface") is Dictionary else {}
		var col := Color.from_string(str(surface.get("color", "")), plain).srgb_to_linear()
		var deck: bool = s[7] > 0.5
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var steps := 1 if deck else maxi(1, ceili(a.distance_to(b) / WAYS_STEP))
		var first := verts.size()
		var rows: Array = []              # per station: [left, middle, right] points of the ribbon
		for n in steps + 1:
			var t := float(n) / steps
			var p := a.lerp(b, t)
			var side: Vector3 = ways._across(id, t) if (n == 0 or n == steps) else ways._right(id)
			# Three points across (left, middle, right), each above the road and the far land
			# at its own spot, so a far land that rises at one edge does not lift the middle.
			var road: float = city.height(p.x, p.y)
			var row: Array = []
			for o: float in [-half, 0.0, half]:
				var at := Vector3(p.x, 0.0, p.y) + side * o
				if deck:
					at.y = lerpf(s[4], s[5], t) + DECK_LIFT
				else:
					at.y = maxf(road, far_land(city, at.x, at.z, cache)) + WAYS_LIFT
				verts.append(at)
				colours.append(col)
				extra["surf"].append_array([col.r, col.g, col.b, 0.0])
				extra["uv"].append(Vector2.ZERO)
				extra["uv2"].append(Vector2.ZERO)
				row.append(at)
			rows.append(row)
		for n in steps:
			var l0 := first + n * 3
			for c in 2:
				var q := l0 + c
				indices.append_array([q, q + 1, q + 4, q, q + 4, q + 3])
		# Item 28 (Windows 56: "the ring's marked lanes stop, and the far ribbon goes on as one
		# plain dark band"): the median and the look's lines, as the near view lays them
		# (Ways.paint_lines), each a strip just above the ribbon. A dashed line is drawn whole,
		# in its colour mixed with the road's by the share of it that is paint: from as far as
		# the far ways are seen, a pixel holds several dashes, and that is what the near view's
		# dashes come to there.
		for strip: Array in _ways_strips(w, look, col, half):
			_ways_strip(rows, half, strip, verts, colours, indices, extra, col)
	var normals := PackedVector3Array()
	normals.resize(verts.size())
	normals.fill(Vector3.UP)
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colours
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array(extra["uv"])
	arrays[Mesh.ARRAY_TEX_UV2] = PackedVector2Array(extra["uv2"])
	arrays[Mesh.ARRAY_CUSTOM0] = PackedFloat32Array(extra["surf"])
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var mi := MeshInstance3D.new()
	mi.name = "FarWays"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return {"node": mi, "mask": mask, "tex": tex, "lo": lo, "stale": false, "triangles": indices.size() / 3, "ms": Time.get_ticks_msec() - began}


## The strips a way's far ribbon carries over its plain surface: [from, to (metres right of
## its middle), colour, lift, floor (item 386: the least share of its colour it keeps far off)].
## The median in its colour, the shoulders, the tyres' wear and the barrier, then every paint line.
static func _ways_strips(w: Dictionary, look: Dictionary, surface: Color, half: float = 0.0) -> Array:
	var out: Array = []
	var m := float(w["median"])
	if m > 0.0 and look.has("median_color"):
		out.append([-m * 0.5, m * 0.5, Color.from_string(str(look["median_color"]), Color.GRAY).srgb_to_linear(), PAINT_LIFT * 0.5, 0.0])
	# Item 386: the hard shoulder, from the outer lane's edge to the barrier, in the look's "far_shoulder"
	# (unworn, so a shade paler than the lanes). Laid first, under the barrier's line and the edge line.
	var sh: Dictionary = look["far_shoulder"] if look.get("far_shoulder") is Dictionary else {}
	var lanes_half := float(w["width"]) * 0.5
	if not sh.is_empty() and half > lanes_half + 0.5:
		var sc := Color.from_string(str(sh.get("color", "#424345")), surface).srgb_to_linear()
		out.append([lanes_half, half, sc, PAINT_LIFT * 0.25, 0.0])
		out.append([-half, -lanes_half, sc, PAINT_LIFT * 0.25, 0.0])
	# Item 348 (walaby, from the helicopter: the far motorway "a slab, not a road"): the look's "far_wear",
	# the tyres' darker tracks down each lane, two to a lane "apart" metres between them; and its
	# "far_edge", the crash barrier's line along each side of the ribbon. Laid before the paint, under it.
	var wear: Dictionary = look["far_wear"] if look.get("far_wear") is Dictionary else {}
	if not wear.is_empty():
		var wc := Color.from_string(str(wear.get("color", "#2b2c2e")), surface).srgb_to_linear()
		var ww := float(wear.get("width", 0.7))
		var apart := float(wear.get("apart", 1.8))
		for mid: float in lane_middles(w):
			for o: float in [-apart * 0.5, apart * 0.5]:
				out.append([mid + o - ww * 0.5, mid + o + ww * 0.5, wc, PAINT_LIFT * 0.5, float(wear.get("far_floor", 0.0))])
	var edge: Dictionary = look["far_edge"] if look.get("far_edge") is Dictionary else {}
	if not edge.is_empty() and half > 0.0:
		var ec := Color.from_string(str(edge.get("color", "#8d8e8a")), surface).srgb_to_linear()
		var ew := float(edge.get("width", 0.4))
		out.append([half - ew, half, ec, PAINT_LIFT, float(edge.get("far_floor", 0.0))])
		out.append([-half, -half + ew, ec, PAINT_LIFT, float(edge.get("far_floor", 0.0))])
	for paint in look.get("paint", []):
		if not paint is Dictionary:
			continue
		var wide := float(paint.get("width", 0.15))
		var dash: Array = paint.get("dash", []) if paint.get("dash") is Array else []
		var share := 1.0
		if dash.size() >= 2 and float(dash[0]) + float(dash[1]) > 0.0:
			share = float(dash[0]) / (float(dash[0]) + float(dash[1]))
		share *= 1.0 - clampf(float(paint.get("wear", 0.0)), 0.0, 1.0)
		var c := surface.lerp(Color.from_string(str(paint.get("color", "#e8e6df")), Color.WHITE).srgb_to_linear(), share)
		var fl := float(paint.get("far_floor", look.get("far_paint_floor", 0.0)))
		for at: float in Ways.paint_lines(w, paint):
			out.append([at - wide * 0.5, at + wide * 0.5, c, PAINT_LIFT, fl])
	return out


## One strip along a ribbon's stations, its height read off the ribbon's own three points
## across (so it lies on the ribbon, however the far land tilts it), lifted by strip[3].
static func _ways_strip(rows: Array, half: float, strip: Array, verts: PackedVector3Array, colours: PackedColorArray, indices: PackedInt32Array, extra: Dictionary = {}, surface: Color = Color.BLACK) -> void:
	var first := verts.size()
	var wide := absf(float(strip[1]) - float(strip[0]))
	for row: Array in rows:
		var a: Vector3 = row[2] - row[0]
		var across := Vector2(a.x, a.z).normalized()
		for n in 2:
			var o: float = strip[n]
			var f := clampf(o / half, -1.0, 1.0)
			var at: Vector3 = row[1].lerp(row[2], f) if f >= 0.0 else row[1].lerp(row[0], -f)
			verts.append(at + Vector3.UP * float(strip[3]))
			colours.append(strip[2])
			if not extra.is_empty():
				extra["surf"].append_array([surface.r, surface.g, surface.b, float(strip[4]) if strip.size() > 4 else 0.0])
				extra["uv"].append(across)
				extra["uv2"].append(Vector2(-1.0 if n == 0 else 1.0, wide))
	for n in rows.size() - 1:
		var q := first + n * 2
		indices.append_array([q, q + 1, q + 3, q, q + 3, q + 2])


## (Item 348) the middles of a way's lanes, in metres right of its middle, as Ways.paint_lines lays the lanes.
static func lane_middles(w: Dictionary) -> Array:
	var out: Array = []
	var m := float(w["median"])
	var lanes := int(w.get("lanes", 2))
	if w.get("one_way", false):
		for i in lanes:
			out.append(-lanes * Ways.LANE * 0.5 + (i + 0.5) * Ways.LANE)
	else:
		for i in Ways.lanes_each_way(w):
			out.append(m * 0.5 + (i + 0.5) * Ways.LANE)
			out.append(-(m * 0.5 + (i + 0.5) * Ways.LANE))
	return out


## Leave a square's part of the far ways out while its real square is built, or show it again.
static func mask_ways(fw: Dictionary, k: Vector2i, built: bool) -> void:
	var mask: Image = fw["mask"]
	var at: Vector2i = k - fw["lo"]
	if at.x < 0 or at.y < 0 or at.x >= mask.get_width() or at.y >= mask.get_height():
		return
	mask.set_pixel(at.x, at.y, Color.WHITE if built else Color.BLACK)
	fw["stale"] = true


## Is a square's part of the far ways left out just now?
static func ways_hidden(fw: Dictionary, k: Vector2i) -> bool:
	var mask: Image = fw["mask"]
	var at: Vector2i = k - fw["lo"]
	if at.x < 0 or at.y < 0 or at.x >= mask.get_width() or at.y >= mask.get_height():
		return false
	return mask.get_pixel(at.x, at.y).r > 0.5
