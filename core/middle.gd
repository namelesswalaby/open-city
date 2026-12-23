extends Resource
## The kept city, step 6: the middle level (Ada's design, the DEVLOG's Iteration 175, section 7).
##
## Three levels, each standing where the next stands: the near squares (inside the reach), this
## (one tile of TILE x TILE squares, out to STREAM.middle_far), and the far view and far sheet
## (far_view.gd, city.gd's _build_far_country) beyond, always in memory.
##
## A tile is made from the squares' own kept files (core/baked.gd), so it cannot drift from them:
##   - the paving: every made mesh of the street piece that wears the ways' material ("ways"),
##     its points put where the square puts them, its colours (the lane markings are colours of
##     the ways' mesh) as they are. The setts' and slabs' pattern ("ways_pattern"), the kerbs'
##     and decks' solids, rails, lamps and street things are left out;
##   - the ground: every GROUND_EVERY-th point of the square's kept heights (8 m on a 2 m grid),
##     in the far view's colours (the block's ground, the country's land by rule, sand by water),
##     each square's edge turned down SKIRT metres so that a near square beside it shows no gap;
##   - the buildings and trees of a listed square as far_view.gd's boxes (from the map, not the
##     file: the far boxes are already the buildings' boxes in their own colours).
## No solid, no node but three a tile (paving, ground, boxes). A square that has no kept file, or
## whose file's stamp is not this machine's, is left out of its tile, and the far level shows there.
##
## The file: user://baked/<map>/mid_<x>_<z>.res, headed like a square's ("OCMIDDLE <form> <engine>
## <length> <sha256>"), stamped by the stamps of the squares it holds (a square's file changing
## makes its tile stale). Made by make() (tools/middle.gd, and tools/bake.py's warm pass), read on
## a worker thread as a tile comes inside middle_far (update(), from city.gd's _process).
##
## The rules (section 7): a level is drawn until the level under it is whole. city.gd's mask (one
## texel a square of the extent): red where the near square's last piece is in (the middle level
## and the far sheet leave it out), green where a middle tile holds the square (the far sheet and
## the far view leave it out). The swap is a switch; a crossfade is the PC's to ask for.

const FORM := 1
const HEAD := "OCMIDDLE"
const TILE := 4
const GROUND_EVERY := 4
const SKIRT := 4.0
const MAX_LOADS := 4               # tiles out on worker threads at once
const CHECK_USEC := 2000           # ...and this long a frame on working out the stamps they must carry (a square's at least)
const PUTS_A_FRAME := 2            # tiles read put in the tree in one frame, at most
const LIFT := 0.0                  # the paving lies at its own heights (K8: within 0.2 m)
const Baked := preload("res://core/baked.gd")
const FarView := preload("res://core/far_view.gd")

const SHADER := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D built : filter_nearest, repeat_disable;
uniform vec4 box;
uniform bool from_srgb = false;
uniform float rough = 1.0;
uniform vec3 paint_under = vec3(0.227, 0.227, 0.239);
uniform float paint_wide = 0.18;
varying vec2 place;
varying vec3 world;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	place = (w.xz - box.xy) * box.zw;
	world = w;
}
void fragment() {
	if (texture(built, place).r > 0.5) {
		discard;
	}
	vec3 c = COLOR.rgb;
	// Item 348 (walaby, from the helicopter: the far motorway "a slab, not a road", pale and speckled): the
	// paving's lane lines are 0.15 to 0.2 m wide, and out here a pixel is metres across, so a line lit a
	// pixel here and there at full white. A pixel of paint (the paving's light colours, as fault "paint"
	// takes them) shows only the share of the pixel a line can cover, over the asphalt (paint_under).
	if (from_srgb && max(c.r, max(c.g, c.b)) > 0.75) {
		float px = max(length(dFdx(world)), length(dFdy(world)));
		c = mix(paint_under, c, clamp(paint_wide / max(px, 1e-4), 0.0, 1.0));
	}
	if (from_srgb) {
		c = mix(pow((c + vec3(0.055)) / vec3(1.055), vec3(2.4)), c / vec3(12.92), lessThan(c, vec3(0.04045)));
	}
	ALBEDO = c;
	ROUGHNESS = rough;
}
"""

@export var form := 0
@export var tile := Vector2i.ZERO
@export var stamp := ""
@export var paving: ArrayMesh
@export var ground: ArrayMesh
@export var boxes := PackedFloat32Array()   # 16 numbers a box: its transform's 12, its colour's 4
@export var squares: Array = []              # the squares it holds (Vector2i)

static var refused := 0           # tile files refused and deleted this run (an old form, cut short or changed)
static var fault := ""             # --middle-fault=height: paving 0.5 m high; =paint: markings painted over; =mask: built squares not left out


static func tile_of(k: Vector2i) -> Vector2i:
	return Vector2i(floori(k.x / float(TILE)), floori(k.y / float(TILE)))


static func squares_of(t: Vector2i) -> Array:
	var out: Array = []
	for j in TILE:
		for i in TILE:
			out.append(Vector2i(t.x * TILE + i, t.y * TILE + j))
	return out


static func path_of(city: Node, t: Vector2i) -> String:
	return Baked.dir_of(city).path_join("mid_%d_%d.res" % [t.x, t.y])


## The tile's centre on the map (metres).
static func centre(city: Node, t: Vector2i) -> Vector2:
	var c: float = city.cell_size
	return Vector2((t.x * TILE + (TILE - 1) * 0.5) * c, (t.y * TILE + (TILE - 1) * 0.5) * c)


## The stamp tile t must carry: its form, and for each of its squares with a kept file, the stamp
## that square must have and the time its file was written (a square baked again, or a file that
## was stale and is now this machine's, makes the tile stale).
static func tile_stamp(city: Node, t: Vector2i) -> String:
	var parts := _stamp_head()
	for k: Vector2i in squares_of(t):
		_stamp_add(city, k, parts)
	return Baked._sha(parts)


static func _stamp_head() -> Array:
	return [FORM, fault if fault != "mask" else ""]   # (a made fault's tiles are stale to a plain run)


static func _stamp_add(city: Node, k: Vector2i, parts: Array) -> void:
	var path := Baked.path_of(city, k)
	if FileAccess.file_exists(path):
		parts.append([k, Baked.expected(city, k), FileAccess.get_modified_time(path)])


## In the game: is it known yet whether tile t's file is fresh (st["checked"])? Its stamp is made of its
## squares' stamps, and on the first start after an update none is known: all sixteen at once, their model
## files read and hashed on the main thread, was one long frame. So a few squares a frame (CHECK_USEC),
## and the files hashed on the other thread (Baked.stamp_ask, as for the loader's squares and the idle
## bake's); until then the far level stays. The loader's squares come first (city.stamps_free).
static func _known(city: Node, st: Dictionary, t: Vector2i, stamp: String) -> bool:
	if st["checked"].has(t):
		return true
	var began := Time.get_ticks_usec()
	if Baked.fault_hash == "main":           # (the made fault: all at once, as before)
		st["checked"][t] = stamp == tile_stamp(city, t)
	elif city.stamps_free():
		if not st["checking"].has(t):
			st["checking"][t] = {"left": squares_of(t), "parts": _stamp_head(), "files": [], "asked": 0}
		var c: Dictionary = st["checking"][t]
		while not c["left"].is_empty() and int(st["check_usec"]) + Time.get_ticks_usec() - began < CHECK_USEC and Baked.hash_ready(c["files"]):
			var k: Vector2i = c["left"][0]
			if FileAccess.file_exists(Baked.path_of(city, k)):
				if int(c["asked"]) < 2:
					c["files"] = Baked.stamp_ask(city, k)
					c["asked"] = int(c["asked"]) + 1
					if not c["files"].is_empty():
						continue
				elif not Baked.warm(city, k, CHECK_USEC):     # (asked for twice and not given back: hashed here, a slice a frame)
					break
				_stamp_add(city, k, c["parts"])
			c["left"].pop_front()
			c["files"] = []
			c["asked"] = 0
		if c["left"].is_empty():
			st["checked"][t] = stamp == Baked._sha(c["parts"])
			st["checking"].erase(t)
	st["check_usec"] = int(st["check_usec"]) + Time.get_ticks_usec() - began
	st["check_most"] = maxf(float(st["check_most"]), int(st["check_usec"]) / 1000.0)
	return st["checked"].has(t)


## Make tile t from its squares' kept files. Returns the tile (not yet saved), or null when none
## of its squares is kept with this machine's stamp.
static func make(city: Node, t: Vector2i) -> Resource:
	var out = load("res://core/middle.gd").new()
	out.form = FORM
	out.tile = t
	var pv := PackedVector3Array()
	var pn := PackedVector3Array()
	var pc := PackedColorArray()
	var pi := PackedInt32Array()
	var gv := PackedVector3Array()
	var gn := PackedVector3Array()
	var gc := PackedColorArray()
	var gi := PackedInt32Array()
	var held: Array = []
	for k: Vector2i in squares_of(t):
		var path := Baked.path_of(city, k)
		if not FileAccess.file_exists(path):
			continue
		var data = Baked.load_file(path)
		if data == null or str(data.stamp) != Baked.expected(city, k):
			continue
		held.append(k)
		_add_paving(city, k, data, pv, pn, pc, pi)
		_add_ground(city, k, data, gv, gn, gc, gi)
		if city.cells.has(k):
			for b: Array in FarView._box_list(city, k):
				var x: Transform3D = b[0]
				var col: Color = b[1]
				out.boxes.append_array([x.basis.x.x, x.basis.y.x, x.basis.z.x, x.origin.x,
					x.basis.x.y, x.basis.y.y, x.basis.z.y, x.origin.y,
					x.basis.x.z, x.basis.y.z, x.basis.z.z, x.origin.z, col.r, col.g, col.b, col.a])
	if held.is_empty():
		return null
	out.squares = held
	out.paving = _mesh(pv, pn, pc, pi)
	out.ground = _mesh(gv, gn, gc, gi)
	out.stamp = tile_stamp(city, t)
	return out


static func _mesh(v: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, i: PackedInt32Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	if v.is_empty():
		return mesh
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_COLOR] = c
	if not i.is_empty():
		arrays[Mesh.ARRAY_INDEX] = i
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## The paving of square k's kept street: each made mesh in the ways' material, its points where
## the square puts them (the root at city.origin(k), then each record's place under its parent).
static func _add_paving(city: Node, k: Vector2i, data, v: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, idx: PackedInt32Array) -> void:
	var recs: Array = data.street
	var at: Array = []                 # each record's place in the world
	var root := Transform3D(Basis(), city.origin(k))
	for r: Dictionary in recs:
		var parent: int = int(r.get("parent", -1))
		var own: Transform3D = r.get("xform", Transform3D())
		var x: Transform3D = (root if parent < 0 else at[parent]) * own
		at.append(x)
		if r.get("kind", "") != "MeshInstance3D" or r.get("material", "") != "ways" or not r.has("made"):
			continue
		if not bool(r.get("visible", true)):
			continue
		var am: ArrayMesh = r["made"]
		for s in am.get_surface_count():
			if am.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var a: Array = am.surface_get_arrays(s)
			var sv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			if sv.is_empty():
				continue
			var sn = a[Mesh.ARRAY_NORMAL]
			var sc = a[Mesh.ARRAY_COLOR]
			var si = a[Mesh.ARRAY_INDEX]
			var lift := Vector3(0.0, 0.5 if fault == "height" else LIFT, 0.0)
			var order: PackedInt32Array = si if si is PackedInt32Array and not si.is_empty() else PackedInt32Array(range(sv.size()))
			for p in order:              # (the ways' mesh has no index: the tile's paving has none either)
				v.append(x * sv[p] + lift)
				n.append((x.basis * sn[p]).normalized() if sn is PackedVector3Array and p < sn.size() else Vector3.UP)
				var col: Color = sc[p] if sc is PackedColorArray and p < sc.size() else Color(0.23, 0.23, 0.24)
				if fault == "paint" and col.v > 0.75:
					col = Color(0.23, 0.23, 0.24)
				c.append(col)


## Square k's ground at every GROUND_EVERY-th point of its kept heights, with its skirt.
static func _add_ground(city: Node, k: Vector2i, data, v: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, idx: PackedInt32Array) -> void:
	var hs: PackedFloat32Array = data.heights
	var size: float = city.cell_size
	var step: float = city.STEP
	var inner := int(size / step)                  # points across the square, less one
	var wide := inner + 1 + 6
	if hs.size() != wide * wide:
		return
	var pad: float = city.origin(k).y
	var x0 := k.x * size - size * 0.5
	var z0 := k.y * size - size * 0.5
	var picks: Array = []
	for i in range(0, inner, GROUND_EVERY):
		picks.append(i)
	picks.append(inner)
	var m := picks.size()
	var block: Dictionary = city.cells[k]["block"] if city.cells.has(k) else {}
	var land := Color.from_string(str(block.get("ground_color", city.map.get("lot_color", "#77736b"))), Color.GRAY)
	if not city.cells.has(k):
		land = city.land_color(k, Color.from_string(str(city.country.get("ground_color", city.map.get("lot_color", "#77736b"))), Color.GRAY))
	elif block.get("land_ground", false):
		land = city.land_color(k, land)          # (a block standing in its field: core/square.gd, _ground_look)
	var sand := Color.from_string(str(city.map.get("sand_color", "#b9ad86")), Color.KHAKI)
	var wet: float = city.water_of(k)
	var first := v.size()
	var tops := PackedVector3Array()
	var cols := PackedColorArray()
	for jj in m:
		for ii in m:
			var i: int = picks[ii]
			var j: int = picks[jj]
			var y := pad + hs[(j + 3) * wide + i + 3]
			var p := Vector3(x0 + i * step, y, z0 + j * step)
			tops.append(p)
			var col := sand.darkened(clampf((wet - y) / 4.0, 0.0, 1.0) * 0.5) if y < wet + 1.2 else land
			cols.append(col.srgb_to_linear())
	for jj in m:
		for ii in m:
			var p := tops[jj * m + ii]
			var l := tops[jj * m + maxi(ii - 1, 0)]
			var r := tops[jj * m + mini(ii + 1, m - 1)]
			var u := tops[maxi(jj - 1, 0) * m + ii]
			var d := tops[mini(jj + 1, m - 1) * m + ii]
			v.append(p)
			n.append((d - u).cross(r - l).normalized() if (r - l).length() > 0.0 and (d - u).length() > 0.0 else Vector3.UP)
			c.append(cols[jj * m + ii])
	for jj in m - 1:
		for ii in m - 1:
			var a := first + jj * m + ii
			idx.append_array([a, a + 1, a + m + 1, a, a + m + 1, a + m])
	# The skirt: each edge's points again, SKIRT lower, joined to the edge, drawn both ways.
	var edges: Array = [[], [], [], []]
	for q in m:
		edges[0].append(q)                 # north row
		edges[1].append((m - 1) * m + q)   # south row
		edges[2].append(q * m)             # west column
		edges[3].append(q * m + m - 1)     # east column
	for e: Array in edges:
		var low := v.size()
		for q: int in e:
			v.append(tops[q] - Vector3(0.0, SKIRT, 0.0))
			n.append(Vector3.UP)
			c.append(cols[q])
		for q in e.size() - 1:
			var t0: int = first + e[q]
			var t1: int = first + e[q + 1]
			var b0 := low + q
			var b1 := low + q + 1
			idx.append_array([t0, t1, b1, t0, b1, b0, t0, b1, t1, t0, b0, b1])


# --- the file ---
## A tile is written as plain arrays (var_to_bytes: no objects inside), so that it is read on a
## worker thread without Godot's resource loader (which, from a thread, failed to open its own part
## file: 11 of the first run's reads), and its meshes are made on the main thread (from_plain).
## Head: "OCMIDDLE <form> <engine> <length> <sha256 of what follows> <length unpacked>".

static func save(data: Resource, path: String) -> int:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var d := {"form": FORM, "tile": data.tile, "stamp": data.stamp, "squares": data.squares, "boxes": data.boxes,
		"paving": _plain_mesh(data.paving), "ground": _plain_mesh(data.ground)}
	var raw := var_to_bytes(d)
	var body := raw.compress(FileAccess.COMPRESSION_ZSTD)
	var part := path.get_basename() + ".%d_%d.part" % [OS.get_process_id(), OS.get_thread_caller_id()]
	var f := FileAccess.open(part, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_buffer(("%s %d %s %d %s %d\n" % [HEAD, FORM, Baked._engine(), body.size(), Baked._sum(body), raw.size()]).to_ascii_buffer())
	f.store_buffer(body)
	f.close()
	var err := DirAccess.rename_absolute(ProjectSettings.globalize_path(part), ProjectSettings.globalize_path(path))
	if err != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(part))
	return err


static func _plain_mesh(m: ArrayMesh) -> Array:
	if m == null or m.get_surface_count() == 0:
		return []
	var a: Array = m.surface_get_arrays(0)
	var i = a[Mesh.ARRAY_INDEX]
	return [a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_COLOR], i if i is PackedInt32Array else PackedInt32Array()]


## The tile's arrays from its file (a Dictionary), or null (missing, or not whole: a file in doubt
## is deleted). Safe on a worker thread: no node, no resource, no static but the file system.
static func load_tile(path: String):
	if not FileAccess.file_exists(path):
		if DirAccess.dir_exists_absolute(path) and refused < 3:     # (not deleted: built again, and not kept)
			refused += 1
			print("FILES dropped: %s: a folder where the middle tile goes; not kept" % path.get_file())
		return null
	var bytes := FileAccess.get_file_as_bytes(path)
	var end := bytes.slice(0, 200).find(10)
	var f := bytes.slice(0, maxi(end, 0)).get_string_from_ascii().split(" ")
	if end < 0 or f.size() != 6 or f[0] != HEAD or int(f[1]) != FORM or f[2] != Baked._engine() \
			or int(f[3]) != bytes.size() - end - 1 or Baked._sum(bytes.slice(end + 1)) != f[4]:
		refused += 1
		if refused <= 3:
			print("MIDDLE file refused and deleted: %s: %s" % [path.get_file(), "no head of this form" if f.size() != 6 or f[0] != HEAD or int(f[1]) != FORM else "cut short or changed"])
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
		return null
	var d = bytes_to_var(bytes.slice(end + 1).decompress(int(f[5]), FileAccess.COMPRESSION_ZSTD))
	if not (d is Dictionary) or int(d.get("form", 0)) != FORM:
		print("MIDDLE file not read: %s" % path.get_file())
		return null
	return d


## The tile from its arrays, its meshes made (on the thread that calls it: the main thread).
static func from_plain(d: Dictionary) -> Resource:
	var out = load("res://core/middle.gd").new()
	out.form = FORM
	out.tile = d["tile"]
	out.stamp = d["stamp"]
	out.squares = d["squares"]
	out.boxes = d["boxes"]
	var p: Array = d["paving"]
	var g: Array = d["ground"]
	out.paving = ArrayMesh.new() if p.is_empty() else _mesh(p[0], p[1], p[2], p[3])
	out.ground = ArrayMesh.new() if g.is_empty() else _mesh(g[0], g[1], g[2], g[3])
	return out


## Make every tile that holds a kept square, and save it. Returns [tiles made, tiles fresh
## already, ms, bytes on disk, paving triangles, ground triangles, boxes].
static func make_all(city: Node, only_stale: bool = true) -> Array:
	var began := Time.get_ticks_msec()
	var tiles := {}
	var dir := DirAccess.open(Baked.dir_of(city))
	if dir == null:
		return [0, 0, 0, 0, 0, 0, 0, 0]
	for f in dir.get_files():
		var m := RegEx.create_from_string("^(-?\\d+)_(-?\\d+)\\.res$").search(f)
		if m != null:
			tiles[tile_of(Vector2i(int(m.get_string(1)), int(m.get_string(2))))] = true
	var made := 0
	var fresh := 0
	var bytes := 0
	var tri := [0, 0, 0]
	var held := 0
	for t: Vector2i in tiles:
		var path := path_of(city, t)
		if only_stale and FileAccess.file_exists(path):
			var old = load_tile(path)
			if old != null and str(old["stamp"]) == tile_stamp(city, t):
				fresh += 1
				held += (old["squares"] as Array).size()
				bytes += FileAccess.get_file_as_bytes(path).size()
				continue
		var tile_data = make(city, t)
		if tile_data == null:
			continue
		if save(tile_data, path) == OK:
			made += 1
			held += tile_data.squares.size()
			bytes += FileAccess.get_file_as_bytes(path).size()
			tri[0] += _tris(tile_data.paving)
			tri[1] += _tris(tile_data.ground)
			tri[2] += int(tile_data.boxes.size() / 16.0)
	return [made, fresh, Time.get_ticks_msec() - began, bytes, tri[0], tri[1], tri[2], held]


static func _tris(m: ArrayMesh) -> int:
	if m == null or m.get_surface_count() == 0:
		return 0
	var a: Array = m.surface_get_arrays(0)
	var i = a[Mesh.ARRAY_INDEX]
	return (i.size() if i is PackedInt32Array and not i.is_empty() else (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3


# --- in the game: which tiles are drawn ---

## The state city.gd keeps (city.middle): made by begin(), worked by update().
static func begin(city: Node) -> Dictionary:
	var st := {"on": false, "tiles": {}, "loading": {}, "checked": {}, "results": {}, "mutex": Mutex.new(),
		"mats": [], "far": float(city.stream.get("middle_far", 2000.0)), "put_ms": 0.0, "put_most": 0.0, "puts": 0, "drops": 0,
		"checking": {}, "check_usec": 0, "check_frame": -1, "check_most": 0.0}     # (tiles whose stamps are being worked out; the time that took this frame, and the most in one, ms)
	if city._built_tex == null:
		return st                      # (no extent, no mask: no middle level)
	for srgb in [true, false]:
		var sh := Shader.new()
		sh.code = SHADER if srgb else FarView.with_windows(SHADER)    # (item 241: the boxes' and ground's material lights a building's windows at night)
		var mat := ShaderMaterial.new()
		mat.shader = sh
		if not srgb:
			load("res://core/building_detail.gd").far_lit(mat)
		mat.set_shader_parameter("built", city._built_tex)
		mat.set_shader_parameter("box", city._mask_box)
		mat.set_shader_parameter("from_srgb", srgb)
		mat.set_shader_parameter("rough", 0.95 if srgb else 1.0)
		var under := Color.from_string(str(city.map.get("way_color", city.map.get("road_color", "#3a3a3d"))), Color.DIM_GRAY)
		mat.set_shader_parameter("paint_under", Vector3(under.r, under.g, under.b))      # (item 348: sRGB, as the paving's colours are before the shader turns them)
		st["mats"].append(mat)
	var holder := Node3D.new()
	holder.name = "Middle"
	city.add_child(holder)
	st["holder"] = holder
	st["box"] = BoxMesh.new()
	st["head"] = FarView.lamp_head()
	st["on"] = true
	return st


## A tile's nodes from its file's data.
static func put(city: Node, st: Dictionary, data) -> Node3D:
	var node := Node3D.new()
	node.name = "Mid_%d_%d" % [data.tile.x, data.tile.y]
	for pair in [[data.paving, 0, "Paving"], [data.ground, 1, "Ground"]]:
		var m: ArrayMesh = pair[0]
		if m == null or m.get_surface_count() == 0:
			continue
		var mi := MeshInstance3D.new()
		mi.name = pair[2]
		mi.mesh = m
		mi.material_override = st["mats"][pair[1]]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(mi)
	var nb: int = data.boxes.size() / 16
	if nb > 0:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = st["box"]
		mm.instance_count = nb
		mm.buffer = _lit_boxes(data.boxes)
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "Boxes"
		mmi.multimesh = mm
		mmi.material_override = st["mats"][1]
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(mmi)
	var heads: Array = []
	for k: Vector2i in data.squares:
		if city.cells.has(k):
			heads.append_array(FarView.lamp_list(city, k))
	if not heads.is_empty() and city.has_method("lamp_material"):
		var hb := FarView._box_batch(heads, st["head"], city.lamp_material())
		hb.name = "Lamps"
		node.add_child(hb)
	st["holder"].add_child(node)
	return node


## Item 241: a tile made before its boxes carried their lit windows (every alpha 1) lights each
## box that stands upright and unturned, taller than SMALLEST, at the plain facade's share; a tree
## is turned and a slab of paint is thin, so they stay dark. A newer tile's own alphas are kept.
static func _lit_boxes(buf: PackedFloat32Array) -> PackedFloat32Array:
	for i in range(0, buf.size(), 16):
		if buf[i + 15] < 0.999:
			return buf
	var out := buf.duplicate()
	for i in range(0, out.size(), 16):
		if absf(out[i + 1]) < 0.0001 and absf(out[i + 2]) < 0.0001 and absf(out[i + 4]) < 0.0001 and absf(out[i + 8]) < 0.0001 and out[i + 5] >= FarView.SMALLEST:
			out[i + 15] = 0.5 * 0.45
	return out


static func _read_job(st: Dictionary, t: Vector2i, path: String) -> void:
	var got = load_tile(path)
	st["mutex"].lock()
	st["results"][t] = got
	st["mutex"].unlock()


## Which tiles should be in: every tile whose centre is within middle_far of an anchor (with a
## tile's half diagonal to spare); out beyond that and a tile more. Reads go to worker threads,
## MAX_LOADS at once; a tile read is put in the tree, and its squares marked green, at once.
static func update(city: Node, st: Dictionary, anchors: Array, plan: bool = true) -> void:
	if not st.get("on", false):
		return
	var size: float = city.cell_size * TILE
	var near_r: float = float(st["far"]) + size * 0.71
	var drop_r := near_r + size
	if plan or not st.has("seen"):
		var want: Array = []           # [distance, tile]
		var seen := {}
		for a in anchors:
			var p := Vector2(a.x, a.z)
			var lo := tile_of(Vector2i(floori((p.x - near_r) / city.cell_size + 0.5), floori((p.y - near_r) / city.cell_size + 0.5)))
			var hi := tile_of(Vector2i(floori((p.x + near_r) / city.cell_size + 0.5), floori((p.y + near_r) / city.cell_size + 0.5)))
			for tz in range(lo.y, hi.y + 1):
				for tx in range(lo.x, hi.x + 1):
					var t := Vector2i(tx, tz)
					var d := centre(city, t).distance_to(p)
					if d <= near_r and (not seen.has(t) or d < seen[t]):
						seen[t] = d
		for t: Vector2i in seen:
			want.append([seen[t], t])
		want.sort()
		st["seen"] = seen
		st["want"] = want
		# Drop what is far.
		for t: Vector2i in st["tiles"].keys():
			var c := centre(city, t)
			var far := true
			for a in anchors:
				if c.distance_to(Vector2(a.x, a.z)) <= drop_r:
					far = false
					break
			if far:
				drop(city, st, t)
	var seen: Dictionary = st["seen"]
	var want: Array = st["want"]
	# Done reads first.
	st["mutex"].lock()
	var done: Dictionary = st["results"].duplicate()
	st["results"].clear()
	st["mutex"].unlock()
	var put_now := 0
	if int(st["check_frame"]) != Engine.get_process_frames():     # (a slow frame runs several steps: one share for them all, as city.gd's _work)
		st["check_frame"] = Engine.get_process_frames()
		st["check_usec"] = 0
	for t: Vector2i in done:
		if put_now >= PUTS_A_FRAME or done[t] != null and seen.has(t) and not st["tiles"].has(t) and not _known(city, st, t, str(done[t]["stamp"])):
			st["mutex"].lock()
			st["results"][t] = done[t]  # (the rest wait for the next frame)
			st["mutex"].unlock()
			continue
		WorkerThreadPool.wait_for_task_completion(st["loading"][t])
		st["loading"].erase(t)
		var plain = done[t]
		if plain == null or not seen.has(t) or st["tiles"].has(t):
			st["checking"].erase(t)
			continue
		if not st["checked"][t]:
			continue                   # stale: the far level stays (the bake makes it again)
		var began := Time.get_ticks_usec()
		put_now += 1
		var data = from_plain(plain)   # (its meshes made here: counted in the put's time)
		st["tiles"][t] = [put(city, st, data), data.squares]
		for k: Vector2i in data.squares:
			city.middle_cover(k, true)
		var ms := (Time.get_ticks_usec() - began) / 1000.0
		st["put_ms"] = float(st["put_ms"]) + ms
		st["put_most"] = maxf(float(st["put_most"]), ms)
		st["puts"] = int(st["puts"]) + 1
	# Ask for what is wanted, nearest first.
	for w: Array in want:
		if st["loading"].size() >= MAX_LOADS:
			break
		var t: Vector2i = w[1]
		if st["tiles"].has(t) or st["loading"].has(t) or st["checked"].get(t, true) == false:
			continue
		if not st.has("exists"):
			st["exists"] = {}
		if not st["exists"].has(t):
			st["exists"][t] = FileAccess.file_exists(path_of(city, t))
		if not st["exists"][t]:
			continue                   # (perf/overnight: known missing, so no path made for it each frame: some 100 a frame downtown)
		st["loading"][t] = WorkerThreadPool.add_task(_read_job.bind(st, t, path_of(city, t)))


static func drop(city: Node, st: Dictionary, t: Vector2i) -> void:
	if not st["tiles"].has(t):
		return
	var e: Array = st["tiles"][t]
	for k: Vector2i in e[1]:
		city.middle_cover(k, false)
	(e[0] as Node).queue_free()
	st["tiles"].erase(t)
	st["drops"] = int(st["drops"]) + 1


## Wait for every read out (before quitting: a task left running is an error at exit).
static func finish(st: Dictionary) -> void:
	for t in st.get("loading", {}):
		WorkerThreadPool.wait_for_task_completion(st["loading"][t])
	st["loading"] = {}
