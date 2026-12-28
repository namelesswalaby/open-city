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
	float on = float(oc_lit_hash(id, at) < lit_share * clamp(night * 1.6 - 0.1, 0.0, 1.0));
	@LIFE
	return lit_lamp * lit_power * (0.18 + 1.1 * paint) * on;
}
"""

# --- somebody lives there (item 821) -----------------------------------------------------------
## A painted model whose painted.json entry has "life" (true: every window; or a list of window
## numbers, the homes among them, e.g. the flat above a shop) gets this too, in the same shader:
## no node, draw, light or person is added. From the game's shared clock (oc_life_clock, seconds,
## the host's and sent to every guest: life_tick) and where the building stands, every 15 s one
## slot belongs to one of four buckets of houses; in a house's own slot one of its homes' windows is
## picked and either its light is switched (off, or on, until half way through the eighth slot
## after) or, if it is lit, a soft shadow from the shared picture strip (mods/base/life_strip.png,
## tools/make_life_strip.py: four rows of eight frames) walks one storey of the flat in LIFE_WALK
## seconds, seen through each lit home window it passes (its place is the model's own x and y, so a
## window painted once and used on two storeys does not show it twice; life_geometry). A dark
## pick is skipped. Each home window also has a bedtime and a waking hour (oc_hour, the world's
## hour), and some stay dark between them, switches and shadows too: fewer lights late at night. Nothing happens at dusk and
## dawn (the windows are coming on by themselves then). life_at is the same sums for the checks.
const LIFE_SLOT := 15.0         # seconds a slot
const LIFE_BUCKETS := 4         # houses share the slots four ways: one house's turn comes once a minute
const LIFE_KEEP := 8            # a switched light stays switched until half way through the 8th slot after
const LIFE_WALK := 6.0          # seconds the figure takes to walk the flat (each window it passes: about 2.5)
const LIFE_MAX := 8             # home windows a model may list

const LIFE_CODE := """
global uniform float oc_life_clock;
global uniform float oc_hour;
uniform vec4 life_rects[8];
uniform float life_ids[8];
uniform int life_count = 0;
uniform vec2 life_image = vec2(512.0, 512.0);
uniform float life_rows = 3.0;
uniform vec2 life_storeys[4];
uniform int life_storey_count = 0;
uniform float life_floor_of[8];
uniform vec2 life_span = vec2(0.0, 1.0);
uniform sampler2D life_strip : hint_default_transparent, filter_linear, repeat_disable;
float oc_life_hash(int a, int b, vec3 at) {
	uint k = uint(a) * 747796405u + uint(b) * 2654435761u;
	k ^= uint(int(floor(at.x + 0.5))) * 2891336453u;
	k ^= uint(int(floor(at.z + 0.5))) * 1181783497u;
	k ^= k >> 16u; k *= 2246822519u; k ^= k >> 13u; k *= 3266489917u; k ^= k >> 16u;
	return float(k & 65535u) / 65536.0;
}
float oc_life(float id, vec2 uv, vec3 at, float night, float on) {
	int me = -1;
	for (int i = 0; i < 8; i++) {
		if (i < life_count && abs(life_ids[i] - id) < 0.5) { me = i; }
	}
	if (me < 0) { return on; }
	int iid = int(id + 0.5);
	float dusk = clamp(night * 1.6 - 0.1, 0.0, 1.0);
	float bed = 22.5 + 3.0 * oc_life_hash(iid, 11, at);
	float wake = 5.5 + 2.0 * oc_life_hash(iid, 13, at);
	float past = mod(oc_hour - bed, 24.0);
	if (oc_life_hash(iid, 12, at) < 0.6 && past < wake + 24.0 - bed) { return 0.0; }
	if (dusk < 0.99) { return on; }
	float slot = floor(oc_life_clock / @SLOT);
	float phase = oc_life_clock - slot * @SLOT;
	int bucket = int(oc_life_hash(0, 1, at) * @BUCKETS);
	bool flip = false;
	float shadow = -1.0;
	for (int k = 0; k <= @KEEP; k++) {
		int s = int(slot) - k;
		if (k == @KEEP && phase >= @SLOT * 0.5) { continue; }
		if (int(oc_life_hash(s, 2, at) * @BUCKETS) != bucket) { continue; }
		if (int(oc_life_hash(s, 3, at) * float(life_count)) != me) { continue; }
		float kind = oc_life_hash(s, 4, at);
		if (kind < 0.5) { flip = !flip; }
		else if (k == 0) { shadow = kind; }
	}
	if (flip) { on = 1.0 - on; }
	return on;
}
// The figure: in the slot's house, if the picked home window is lit, somebody walks the length of
// one storey of the flat (the model's own x, `local`), seen through each lit home window passed.
vec3 oc_life_shadow(vec2 uv, vec3 at, vec3 local) {
	if (life_storey_count < 1) { return vec3(0.0); }
	float id = floor(texture(lit_mask, uv).r * 255.0 + 0.5);
	float slot = floor(oc_life_clock / @SLOT);
	float phase = oc_life_clock - slot * @SLOT;
	if (id < 0.5 || phase >= @WALK) { return vec3(0.0); }
	int s = int(slot);
	if (int(oc_life_hash(s, 2, at) * @BUCKETS) != int(oc_life_hash(0, 1, at) * @BUCKETS)) { return vec3(0.0); }
	float kind = oc_life_hash(s, 4, at);
	if (kind < 0.5) { return vec3(0.0); }
	int pick = int(oc_life_hash(s, 3, at) * float(life_count));
	float night = clamp(oc_night, 0.0, 1.0);
	float pid = 0.0;
	for (int i = 0; i < 8; i++) { if (i == pick) { pid = life_ids[i]; } }
	float pon = oc_life(pid, uv, at, night, float(oc_lit_hash(pid, at) < lit_share * clamp(night * 1.6 - 0.1, 0.0, 1.0)));
	float on = oc_life(id, uv, at, night, float(oc_lit_hash(id, at) < lit_share * clamp(night * 1.6 - 0.1, 0.0, 1.0)));
	if (pon < 0.5 || on < 0.5) { return vec3(0.0); }
	vec2 st = vec2(0.0);
	int floor_no = 0;
	for (int i = 0; i < 8; i++) { if (i == pick) { floor_no = int(life_floor_of[i] + 0.5); } }
	for (int i = 0; i < 4; i++) { if (i == floor_no) { st = life_storeys[i]; } }
	float fh = (st.y - st.x) * 0.95;
	float fw = fh * 0.5;
	float t = phase / @WALK;
	bool right = kind < 0.75;
	float x0 = right ? mix(life_span.x - fw, life_span.y, t) : mix(life_span.y, life_span.x - fw, t);
	vec2 f = vec2((local.x - x0) / fw, 1.0 - (local.y - st.x) / fh);
	if (f.x < 0.0 || f.x > 1.0 || f.y < 0.0 || f.y > 1.0) { return vec3(0.0); }
	if (!right) { f.x = 1.0 - f.x; }
	float row = floor(oc_life_hash(s, 5, at) * life_rows);
	float frame = mod(floor(phase * 6.0), 8.0);
	return lit_lamp * lit_power * 0.75 * texture(life_strip, vec2((frame + f.x) / 8.0, (row + f.y) / 4.0)).a;
}
"""

static var life_clock := -1.0           # the shared clock, seconds in the day (oc_life_clock); -1 = not begun
static var _life_hold := "--life-clock-hold" in OS.get_cmdline_user_args()   # (tools/window_life.gd's fault: the clock stands still)
static var _life_strip: Texture2D
static var _life_rows := 3              # rows drawn in the strip (painted.json "life_rows")


## Every frame, on every machine (core/main.gd): the shared clock moves on, and the shaders are
## told it and the world's hour. The host begins it from the real time of day; a guest is put
## right by the host's (Net.shared["life_clock"], sent every 10 s: life_heard).
static func life_tick(delta: float, hour: float) -> float:
	if life_clock < 0.0:
		life_clock = fposmod(Time.get_unix_time_from_system(), 86400.0)
		_life_globals()
	if not _life_hold:
		life_clock = fposmod(life_clock + delta, 86400.0)
	RenderingServer.global_shader_parameter_set("oc_life_clock", life_clock)
	RenderingServer.global_shader_parameter_set("oc_hour", hour)
	return life_clock


static func _life_globals() -> void:
	var look = load("res://core/look.gd")
	look.global_number("oc_life_clock")
	look.global_number("oc_hour")


static func life_heard(value) -> void:
	if value is float or value is int:
		life_clock = fposmod(float(value), 86400.0)


## The home windows of a model: [[window number, [l, t, r, b]], ...] ([] when it has no "life").
static func life_windows(model: String) -> Array:
	var p := painted(model)
	var life = p.get("life")
	var windows: Array = p.get("lit", {}).get("windows", [])
	var out: Array = []
	for i in windows.size():
		if (life is bool and life) or (life is Array and (float(i + 1) in life)):
			out.append([i + 1, windows[i]])
	return out.slice(0, LIFE_MAX)


static var _life_geo := {}             # model -> {"storeys": [Vector2(bottom, top)...], "span": Vector2(left, right)}, its own metres


## Where a model's home windows are in its own space (once a model, from the first copy):
## every triangle whose image falls in a home window's rect; their heights merged into storeys
## (and each home window's storey: the figure walks the storey of the window picked), their x into one span. What the figure walks along (oc_life_shadow).
static func life_geometry(node: Node, model: String) -> Dictionary:
	if _life_geo.has(model):
		return _life_geo[model]
	var homes := life_windows(model)
	var size: Array = painted(model).get("lit", {}).get("image", [512, 512])
	var img := Vector2(float(size[0]), float(size[1]))
	var ys: Array = []
	var span := Vector2(INF, -INF)
	var meshes: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		meshes.append(node)
	for mi: MeshInstance3D in meshes:
		if mi.mesh == null:
			continue
		var to := Transform3D.IDENTITY
		var n: Node = mi
		while n != null and n != node:
			if n is Node3D:
				to = (n as Node3D).transform * to
			n = n.get_parent()
		for si in mi.mesh.get_surface_count():
			var arrays: Array = mi.mesh.surface_get_arrays(si)
			var vs: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var uvs = arrays[Mesh.ARRAY_TEX_UV]
			if uvs == null:
				continue
			var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(vs.size()))
			for t in range(0, idx.size() - 2, 3):
				var mid: Vector2 = (uvs[idx[t]] + uvs[idx[t + 1]] + uvs[idx[t + 2]]) / 3.0
				var px := Vector2(fposmod(mid.x, 1.0), fposmod(mid.y, 1.0)) * img
				for h in homes:
					var r: Array = h[1]
					if px.x >= r[0] and px.x <= r[2] and px.y >= r[1] and px.y <= r[3]:
						var lo := INF
						var hi := -INF
						for c in 3:
							var v: Vector3 = to * vs[idx[t + c]]
							lo = minf(lo, v.y)
							hi = maxf(hi, v.y)
							span = Vector2(minf(span.x, v.x), maxf(span.y, v.x))
						ys.append([Vector2(lo, hi), int(h[0])])
						break
	ys.sort_custom(func(a, b): return a[0].x < b[0].x)
	var storeys: Array = []
	var floor_of := {}                  # a home window's number -> the storey it is first seen on
	for e in ys:
		var y: Vector2 = e[0]
		if not storeys.is_empty() and y.x <= storeys[-1].y + 0.05:
			storeys[-1] = Vector2(storeys[-1].x, maxf(storeys[-1].y, y.y))
		else:
			storeys.append(y)
		if not floor_of.has(e[1]):
			floor_of[e[1]] = storeys.size() - 1
	var floors: Array = []
	for h in homes:
		floors.append(mini(int(floor_of.get(int(h[0]), 0)), 3))
	var geo := {"storeys": storeys, "floor_of": floors, "span": span if span.x < span.y else Vector2(0, 1)}
	_life_geo[model] = geo
	return geo


static func _life_hash(a: int, b: int, at: Vector3) -> float:
	var k := (a * 747796405 + b * 2654435761) & 0xFFFFFFFF
	k ^= (int(floor(at.x + 0.5)) * 2891336453) & 0xFFFFFFFF
	k ^= (int(floor(at.z + 0.5)) * 1181783497) & 0xFFFFFFFF
	k ^= k >> 16
	k = (k * 2246822519) & 0xFFFFFFFF
	k ^= k >> 13
	k = (k * 3266489917) & 0xFFFFFFFF
	k ^= k >> 16
	return float(k & 65535) / 65536.0


## The shader's choice, for the checks: home window `id` (its number; `count` home windows, it the
## `me`th) of a building standing at `at`, at this clock and hour and night: {"on": lit or not,
## "shadow": a figure crossing it now, "row", "right"}. The same sums as oc_life in LIFE_CODE.
static func life_at(id: int, me: int, count: int, at: Vector3, share: float, night: float, hour: float, clock: float) -> Dictionary:
	var dusk := clampf(clampf(night, 0.0, 1.0) * 1.6 - 0.1, 0.0, 1.0)
	var on := window_lit(id, at, share, night)
	var bed := 22.5 + 3.0 * _life_hash(id, 11, at)
	var wake := 5.5 + 2.0 * _life_hash(id, 13, at)
	var out := {"on": on, "shadow": false, "row": -1, "right": true}
	if _life_hash(id, 12, at) < 0.6 and fposmod(hour - bed, 24.0) < wake + 24.0 - bed:
		out["on"] = false               # (asleep: dark, and nothing happens there till morning)
		return out
	if dusk < 0.99:
		return out
	var slot := floorf(clock / LIFE_SLOT)
	var phase := clock - slot * LIFE_SLOT
	var bucket := int(_life_hash(0, 1, at) * LIFE_BUCKETS)
	var flip := false
	var shadow := -1.0
	for k in LIFE_KEEP + 1:
		var s := int(slot) - k
		if k == LIFE_KEEP and phase >= LIFE_SLOT * 0.5:
			continue
		if int(_life_hash(s, 2, at) * LIFE_BUCKETS) != bucket:
			continue
		if int(_life_hash(s, 3, at) * float(count)) != me:
			continue
		var kind := _life_hash(s, 4, at)
		if kind < 0.5:
			flip = not flip
		elif k == 0:
			shadow = kind
	if flip:
		on = not on
	out["on"] = on
	if shadow >= 0.0 and on and phase < LIFE_WALK:
		out["shadow"] = true
		out["right"] = shadow < 0.75
		out["row"] = int(_life_hash(int(slot), 5, at) * float(painted_rows()))
	return out


static func painted_rows() -> int:
	_read_painted()
	return _life_rows


## The shared strip of shadows (one picture for every house), read once.
static func life_strip() -> Texture2D:
	if _life_strip == null:
		var path := ""
		for m in Mods.mods:
			var p := str(m["dir"]).path_join("life_strip.png")
			if FileAccess.file_exists(p):
				path = p                     # (a later mod's picture wins)
		if path != "":
			var img := Image.load_from_file(path)
			if img != null and not img.is_empty():
				_life_strip = ImageTexture.create_from_image(img)
	return _life_strip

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
		if d.get("life_rows") is float:
			_life_rows = int(d["life_rows"])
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
	if not life_windows(model).is_empty():
		life_geometry(node, model)         # (item 821: where the figure walks, before the material is made)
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
	var homes: Array = life_windows(model) if part == "" else []
	var strip := life_strip() if not homes.is_empty() else null
	if strip == null:
		homes = []
	var skey := code + ("|life" if not homes.is_empty() else "")
	if not _lit_shaders.has(skey):
		var add := LIT_CODE.replace("@NIGHT", "1.0" if _lit_break else "clamp(oc_night, 0.0, 1.0)")
		if not homes.is_empty():
			# (item 821: the homes' lights and shadows, in the same function)
			var life := LIFE_CODE.replace("@SLOT", "%.1f" % LIFE_SLOT).replace("@BUCKETS", "%.1f" % LIFE_BUCKETS).replace("@KEEP", str(LIFE_KEEP)).replace("@WALK", "%.2f" % LIFE_WALK)
			add = add.replace("@LIFE", "on = oc_life(id, uv, at, night, on);").replace("vec3 oc_window_light(", "varying vec3 oc_life_local;\n" + life + "\nvec3 oc_window_light(")
		else:
			add = add.replace("@LIFE", "")
		if not code.contains("global uniform float oc_night"):
			add = "global uniform float oc_night;\n" + add
		var s := Shader.new()
		s.code = code.replace("void vertex()", add + "\nvoid vertex()").replace("EMISSION = glow * glow_power;", "EMISSION = glow * glow_power + oc_window_light(UV, NODE_POSITION_WORLD);")
		if not homes.is_empty():
			s.code = s.code.replace("void vertex() {", "void vertex() {\n\toc_life_local = VERTEX;") \
				.replace("+ oc_window_light(UV, NODE_POSITION_WORLD);", "+ oc_window_light(UV, NODE_POSITION_WORLD);\n\tEMISSION -= oc_life_shadow(UV, NODE_POSITION_WORLD, oc_life_local);")
		_lit_shaders[skey] = s
	var out := m.duplicate() as ShaderMaterial
	out.shader = _lit_shaders[skey]
	if not homes.is_empty():
		_life_globals()
		var rects := PackedVector4Array()
		var ids := PackedFloat32Array()
		for i in LIFE_MAX:
			var h: Array = homes[i] if i < homes.size() else [0, [0, 0, 0, 0]]
			ids.append(float(h[0]))
			rects.append(Vector4(float(h[1][0]), float(h[1][1]), float(h[1][2]), float(h[1][3])))
		var size: Array = lit.get("image", [512, 512])
		out.set_shader_parameter("life_rects", rects)
		out.set_shader_parameter("life_ids", ids)
		out.set_shader_parameter("life_count", homes.size())
		out.set_shader_parameter("life_image", Vector2(float(size[0]), float(size[1])))
		out.set_shader_parameter("life_rows", float(painted_rows()))
		out.set_shader_parameter("life_strip", strip)
		var geo: Dictionary = _life_geo.get(model, {})
		var storeys := PackedVector2Array()
		for i in 4:
			storeys.append(geo["storeys"][i] if i < geo.get("storeys", []).size() else Vector2.ZERO)
		out.set_shader_parameter("life_storeys", storeys)
		out.set_shader_parameter("life_storey_count", mini(geo.get("storeys", []).size(), 4))
		var floor_of := PackedFloat32Array()
		for i in LIFE_MAX:
			floor_of.append(float(geo["floor_of"][i]) if i < geo.get("floor_of", []).size() else 0.0)
		out.set_shader_parameter("life_floor_of", floor_of)
		out.set_shader_parameter("life_span", geo.get("span", Vector2(0, 1)))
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
