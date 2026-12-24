extends Node3D
## In a block scene: a model's window glass lit from inside at night, some panes and not
## others, as the frame houses' windows are (core/building_detail.gd). Windows 111 (P37): the
## mill went black at dusk while every house beside it lit up, and the mill is the picture.
## Name the model with `target` (a path from this node) and the glass's role (the material's
## name in the model, art/): each separate pane (a piece of the surface that shares no corner
## with another) is lit or dark by a hash of where it is, so the same panes are lit on every
## machine, and its glow follows the game's night (the global `oc_night`, 0 by day).

## The model whose glass to light.
@export var target: NodePath
## The glass's role: the material's name in the model.
@export var role := "glass"
## Share of the panes lit at night.
@export_range(0.0, 1.0) var share := 0.45
## The pane's own colour by day, and the lamplight behind a lit one.
@export var glass := Color("#262e34")
@export var lamp := Color(1.0, 0.82, 0.52)
## How bright a lit pane is at full night.
@export var power := 1.0
## Which panes are lit is hashed from where each stands in the world, not in the model's own
## frame: for a model used many times (Stanehollow's cottages, P38), so that twelve cottages in
## a row do not light the same windows. Put the node inside the model (target "..").
@export var by_world := false
var _was := {}               # each changed MeshInstance3D -> its mesh as the model had it
var panes := 0               # how many panes were found (the checks read these)
var lit := 0                 # how many of them are lit at night

const SHADER := """
shader_type spatial;
global uniform float oc_night;
uniform vec3 glass : source_color;
uniform vec3 lamp : source_color;
uniform float power;
void fragment() {
	ALBEDO = glass;
	ROUGHNESS = 0.25;
	// COLOR.r: 1 for a lit pane; COLOR.g: how bright, 0 to 1.
	EMISSION = lamp * power * oc_night * COLOR.r * (0.6 + 0.8 * COLOR.g);
}
"""


func _ready() -> void:
	_light.call_deferred()


## Testing only (`--millplace-noglass`, tools/mill_place.gd): the glass back as the model has it.
func undo() -> void:
	for mi in _was:
		if is_instance_valid(mi):
			mi.mesh = _was[mi]
			for i in mi.mesh.get_surface_count():
				if mi.get_surface_override_material(i) is ShaderMaterial:
					mi.set_surface_override_material(i, null)
	_was.clear()


func _light() -> void:
	var model := get_node_or_null(target)
	if model == null:
		push_warning("night_glass: no model at %s" % target)
		return
	var mat := _glass_mat()
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not (mi.mesh is ArrayMesh):
			continue
		var src: ArrayMesh = mi.mesh
		var out := ArrayMesh.new()
		var changed := false
		for i in src.get_surface_count():
			var m: Material = src.surface_get_material(i)
			var arrays := src.surface_get_arrays(i)
			if m != null and str(m.resource_name) == role:
				arrays[Mesh.ARRAY_COLOR] = _pane_colours(arrays, mi)
				changed = true
			out.add_surface_from_arrays(src.surface_get_primitive_type(i), arrays)
			out.surface_set_material(out.get_surface_count() - 1, mat if m != null and str(m.resource_name) == role else m)
		if changed:
			_was[mi] = src
			out.set_meta("glass_was", src.get_meta("glass_was", src))      # (the kept city keeps the model's own mesh, by its name, and lights it again: core/baked.gd _record)
			mi.mesh = out
			# The game's look (core/look.gd) draws a model's surfaces through overrides of its own,
			# which win over the mesh's material: the glass's override is the night glass too.
			for i in out.get_surface_count():
				if out.surface_get_material(i) == mat:
					mi.set_surface_override_material(i, mat)


## One material for every copy with the same glass, lamp and power (until 2026-12-23 each node made its own, shader and all).
static var _mats := {}
func _glass_mat() -> ShaderMaterial:
	var key := [glass, lamp, power]
	if not _mats.has(key):
		var shader := Shader.new()
		shader.code = SHADER
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("glass", glass)
		mat.set_shader_parameter("lamp", lamp)
		mat.set_shader_parameter("power", power)
		_mats[key] = mat
	return _mats[key]


## Per corner: (1, brightness) on a lit pane's corners, (0, 0) on a dark one's. A pane is a set
## of corners joined by triangles (union-find over the index list); where it stands in the
## model's frame decides whether it is lit.
func _pane_colours(arrays: Array, mi: MeshInstance3D) -> PackedColorArray:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	var n := verts.size()
	var up := PackedInt32Array()
	up.resize(n)
	for v in n:
		up[v] = v
	var find := func(a: int) -> int:
		while up[a] != a:
			up[a] = up[up[a]]
			a = up[a]
		return a
	if index.is_empty():
		for t in range(0, n - 2, 3):
			for k in [1, 2]:
				var a: int = find.call(t)
				var b: int = find.call(t + k)
				up[a] = b
	else:
		for t in range(0, index.size() - 2, 3):
			for k in [1, 2]:
				var a: int = find.call(index[t])
				var b: int = find.call(index[t + k])
				up[a] = b
	# Corners at the same place (a pane's split normals) are one pane too.
	var at_place := {}
	for v in n:
		var key := Vector3i((verts[v] * 1000.0).round())
		if at_place.has(key):
			var a: int = find.call(v)
			var b: int = find.call(at_place[key])
			up[a] = b
		else:
			at_place[key] = v
	var sums := {}
	for v in n:
		var r: int = find.call(v)
		if not sums.has(r):
			sums[r] = [Vector3.ZERO, 0]
		sums[r][0] += verts[v]
		sums[r][1] += 1
	var on := {}
	for r in sums:
		var mid: Vector3 = (mi.global_transform if by_world and mi.is_inside_tree() else mi.transform) * (sums[r][0] / float(sums[r][1]))
		var h := _hash(mid)
		on[r] = Color(1.0 if h < share else 0.0, _hash(mid + Vector3(3.1, 7.7, 1.3)), 0.0, 1.0)
		panes += 1
		if h < share:
			lit += 1
	var colours := PackedColorArray()
	colours.resize(n)
	for v in n:
		colours[v] = on[find.call(v)]
	return colours


static func _hash(p: Vector3) -> float:
	var q := (p * 10.0).round()
	return fposmod(sin(q.x * 12.9898 + q.y * 78.233 + q.z * 37.719) * 43758.5453, 1.0)


# --- painted windows (item 810) ---------------------------------------------------------------
## A painted model (art/MODELLING.md, rule 5) has no glass part: its windows are paint in its
## image. Their places are data (mods/base/painted.json, "lit"): from them a small mask is made
## once per model, each window its own number in it, and the model's painted material gets a
## version of its shader that reads the mask in the same pass (no extra draw call, one material
## shared by every copy). Whether a window is lit is a hash of its number and where the building
## stands (NODE_POSITION_WORLD), so no two buildings light the same windows, every machine lights
## the same ones, and nothing is kept per copy. They come on one by one as oc_night rises at dusk
## and go out the same way by morning.

const LIT_CODE := """
uniform sampler2D lit_mask : filter_nearest, repeat_enable;
uniform vec3 lit_lamp : source_color = vec3(1.0, 0.82, 0.52);
uniform float lit_power = 1.0;
uniform float lit_share = 0.5;
float oc_lit_hash(float id, vec3 at) {
	uint k = uint(int(id)) * 747796405u;
	k ^= uint(int(floor(at.x + 0.5))) * 2891336453u;
	k ^= uint(int(floor(at.z + 0.5))) * 1181783497u;
	k ^= k >> 16u; k *= 2246822519u; k ^= k >> 13u; k *= 3266489917u; k ^= k >> 16u;
	return float(k & 65535u) / 65536.0;
}
vec3 oc_window_light(vec2 uv, vec3 at) {
	float id = floor(texture(lit_mask, uv).r * 255.0 + 0.5);
	if (id < 0.5) { return vec3(0.0); }
	float night = @NIGHT;
	// The light comes through the paint: what stands in a shop window is seen lit, not washed over.
	vec3 paint = texture(image, uv).rgb;
	return lit_lamp * lit_power * (0.18 + 1.1 * paint) * float(oc_lit_hash(id, at) < lit_share * clamp(night * 1.6 - 0.1, 0.0, 1.0));
}
"""

static var _lit_break := "--nightlit-break" in OS.get_cmdline_user_args()   # (tools/painted_night.gd's fault: the windows ignore the night)
const ROOMS_LEVEL := 0.55               # a lit room's light, against a lit window's (the signs lead)
static var _rooms_break := "--rooms-break" in OS.get_cmdline_user_args()   # (item 822's fault: the rooms list is ignored)
static var _shift_break := "--mask-shift-break" in OS.get_cmdline_user_args()   # (its fault: the mask's windows drawn 6 texels right and down, their numbers kept)
static var _thin_break := OS.get_cmdline_user_args().has("--mask-thin-break")     # (each window's rim dark: tools/painted_night.gd N1 must FAIL)
static var _painted_data := {}          # model name -> its entry in the mods' painted.json files
static var _painted_far := {}           # the "far" defaults
static var _painted_read := false
static var _lit_shaders := {}           # a painted shader's code -> its version with windows
static var _lit_mats := {}              # "<material id>|<model>" -> the lit material every copy shares
static var _masks := {}                 # model name -> its mask


## What the mods' painted.json files say about a model ({} if nothing).
static func painted(model: String) -> Dictionary:
	_read_painted()
	return _painted_data.get(model, {})


## The "far" defaults: "at" (metres) and "margin".
static func far_defaults() -> Dictionary:
	_read_painted()
	return _painted_far


static func _read_painted() -> void:
	if _painted_read:
		return
	_painted_read = true
	_painted_far = {"at": 160.0, "margin": 12.0}
	for m in Mods.mods:
		var path := str(m["dir"]).path_join("painted.json")
		if not FileAccess.file_exists(path):
			continue
		var d = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not (d is Dictionary):
			push_warning("night_glass: %s is not a JSON object" % path)
			continue
		if d.get("far") is Dictionary:
			_painted_far.merge(d["far"], true)
		if d.get("models") is Dictionary:
			_painted_data.merge(d["models"], true)


## Lights the painted windows of one copy of `model` (its name, no folder or ending), once the
## game's look is on it (Look.convert). Returns how many surfaces now light their windows.
static func paint_windows(node: Node, model: String) -> int:
	var lit = painted(model).get("lit")
	if not (lit is Dictionary) or not (lit.get("windows") is Array):
		return 0
	var mask := window_mask(model)
	if mask == null:
		return 0
	var rooms_mask: Texture2D = window_mask(model, "rooms") if not _rooms_break else null
	var meshes: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		meshes.append(node)
	var done := 0
	for mi: MeshInstance3D in meshes:
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s)
			if not (m is ShaderMaterial) or m.shader == null or m.get_shader_parameter("image") == null:
				continue
			if _is_inside(mi, node):
				# item 822: the room behind the glass, its goods lit by the rooms list, under the sign
				if rooms_mask != null:
					mi.set_surface_override_material(s, _lit_material(m, model, lit, rooms_mask, "rooms"))
					done += 1
				continue
			if mi.mesh.surface_get_material(s) != null and mi.mesh.surface_get_material(s).resource_name == "inside": continue   # (rooms painted on a picture of their own)
			mi.set_surface_override_material(s, _lit_material(m, model, lit, mask))
			done += 1
	return done


## Is this mesh the "inside" part of a painted shop (the room seen through its glass)?
static func _is_inside(mi: Node, top: Node) -> bool:
	var n: Node = mi
	while n != null:
		if str(n.name).to_lower().begins_with("inside"):
			return true
		if n == top:
			break
		n = n.get_parent()
	return false


static func _lit_material(m: ShaderMaterial, model: String, lit: Dictionary, mask: Texture2D, part := "") -> ShaderMaterial:
	if m.shader.code.contains("oc_window_light"):
		return m
	var key := "%d|%s|%s" % [m.get_instance_id(), model, part]
	if _lit_mats.has(key):
		return _lit_mats[key]
	var code: String = m.shader.code
	if not _lit_shaders.has(code):
		var add := LIT_CODE.replace("@NIGHT", "1.0" if _lit_break else "clamp(oc_night, 0.0, 1.0)")
		if not code.contains("global uniform float oc_night"):
			add = "global uniform float oc_night;\n" + add
		var s := Shader.new()
		s.code = code.replace("void vertex()", add + "\nvoid vertex()").replace("EMISSION = glow * glow_power;", "EMISSION = glow * glow_power + oc_window_light(UV, NODE_POSITION_WORLD);")
		_lit_shaders[code] = s
	var out := m.duplicate() as ShaderMaterial
	out.shader = _lit_shaders[code]
	out.set_shader_parameter("lit_mask", mask)
	out.set_shader_parameter("lit_lamp", Color.from_string(str(lit.get("lamp", "#ffd28a")), Color(1.0, 0.82, 0.52)))
	if part == "rooms":
		# the room's goods glow under the sign: a share of the window light (rooms_power, else ROOMS_LEVEL of power)
		out.set_shader_parameter("lit_power", float(lit.get("rooms_power", float(lit.get("power", 1.0)) * ROOMS_LEVEL)))
		out.set_shader_parameter("lit_share", float(lit.get("rooms_share", 0.85)))
	else:
		out.set_shader_parameter("lit_power", float(lit.get("power", 1.0)))
		out.set_shader_parameter("lit_share", float(lit.get("share", 0.5)))
	_lit_mats[key] = out
	_lit_of[out] = [m, model + ("#" + part if part != "" else "")]
	return out


# --- the kept city's names (item 817) ----------------------------------------------------------
## The kept city (core/baked.gd) keeps a surface's material by name. A lit painted surface wears
## the lit version of Look's shared material `base`, made here: its name is "lit:<model>", and
## kept_material gives the very same one back. "" for a material this file did not make from
## `base`. (Each painted kind answers here in turn, core/baked.gd PAINTED_KINDS: item 819's signs
## are the next.)
static var _lit_of := {}                # a lit material -> [the material it was made from, model]


static func kept_name(o: Material, base: Material) -> String:
	var e = _lit_of.get(o)
	if e is Array and e[0] == base:
		return "lit:" + str(e[1])
	return ""


static func kept_material(name: String, base: Material) -> Material:
	if not name.begins_with("lit:") or not (base is ShaderMaterial):
		return null
	var model := name.substr(4)
	var part := ""
	if model.ends_with("#rooms"):
		model = model.trim_suffix("#rooms")
		part = "rooms"
	var lit = painted(model).get("lit")
	var mask := window_mask(model, part if part != "" else "windows")
	if not (lit is Dictionary) or mask == null:
		return null
	return _lit_material(base, model, lit, mask, part)


## The mask of a model's painted windows: a quarter of the image's size, one channel (64 kB for
## a 512 image), 0 where there is no window and each window's number (1, 2, ...) in its place.
static func window_mask(model: String, list := "windows") -> Texture2D:
	var mkey := model if list == "windows" else model + "#" + list
	if _masks.has(mkey):
		return _masks[mkey]
	var lit = painted(model).get("lit", {})
	var size: Array = lit.get("image", [512, 512])
	var step := maxi(1, int(lit.get("step", 4)))
	var w := maxi(1, int(size[0]) / step)
	var h := maxi(1, int(size[1]) / step)
	var img := Image.create(w, h, false, Image.FORMAT_L8)
	var n := 0
	var rects: Array = []
	if list == "rooms":
		# each inner list is one room: its rects share one number, so a room lights as a whole
		var g_id := 0
		for g in lit.get("rooms", []):
			if (g as Array).is_empty():
				continue
			g_id += 1
			for r in g:
				rects.append([r, g_id])
	else:
		for r in lit.get("windows", []):
			rects.append([r, int(r[4]) if r.size() > 4 else rects.size() + 1])       # (a fifth number: panes of one window share it, and light together)
	for e in rects:
		var r: Array = e[0]
		if e[1] < 1 or e[1] > 255:
			push_warning("night_glass: %s has more than 255 %s; the rest stay dark" % [model, list])
			continue
		n = maxi(n, e[1])
		var x0 := clampi(roundi(float(r[0]) / float(step)), 0, w - 1)
		var y0 := clampi(roundi(float(r[1]) / float(step)), 0, h - 1)
		var x1 := clampi(roundi(float(r[2]) / float(step)), x0 + 1, w)
		var y1 := clampi(roundi(float(r[3]) / float(step)), y0 + 1, h)
		var off := 6 if _shift_break else 0
		img.fill_rect(Rect2i(x0 + off, y0 + off, x1 - x0, y1 - y0), Color8(e[1], e[1], e[1]))
		if _thin_break and x1 - x0 > 2 and y1 - y0 > 2:
			img.fill_rect(Rect2i(x0, y0, x1 - x0, y1 - y0), Color8(0, 0, 0))
			img.fill_rect(Rect2i(x0 + 1, y0 + 1, x1 - x0 - 2, y1 - y0 - 2), Color8(e[1], e[1], e[1]))
	var tex: Texture2D = ImageTexture.create_from_image(img) if n > 0 else null
	_masks[mkey] = tex
	return tex


## The shader's choice, for the checks (tools/painted_night.gd): is window `id` of a building
## standing at `at` lit at this much night (0 by day, 1 at full night)? The same sums as
## oc_lit_hash in LIT_CODE, on 32-bit unsigned numbers.
static func window_lit(id: int, at: Vector3, share: float, night: float) -> bool:
	if _lit_break:
		night = 1.0
	night = clampf(night, 0.0, 1.0)
	var k := (id * 747796405) & 0xFFFFFFFF
	k ^= (int(floor(at.x + 0.5)) * 2891336453) & 0xFFFFFFFF
	k ^= (int(floor(at.z + 0.5)) * 1181783497) & 0xFFFFFFFF
	k ^= k >> 16
	k = (k * 2246822519) & 0xFFFFFFFF
	k ^= k >> 13
	k = (k * 3266489917) & 0xFFFFFFFF
	k ^= k >> 16
	return float(k & 65535) / 65536.0 < share * clampf(night * 1.6 - 0.1, 0.0, 1.0)
