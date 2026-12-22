extends RefCounted
## A standing car seen from far off is one plain mesh (item 799).
##
## A saloon is about 49 pieces and a pickup 65, each a draw of its own and drawn again for its
## shadow: on Oxgate's Main by day about half of all draws were parked cars (Windows 664). Past
## FROM metres a car that stands (nobody at the wheel, the game not driving it, not moved for a
## moment, lamps off, not hurt in any way) is drawn as one mesh: every part it shows, flattened in
## its own colours (the paint, the roof, the glass darkened, the tyres), with no lamps, glass or
## wheels of their own, and one shadow. Nearer than FROM, nothing changes: the parts are drawn as
## ever. The swap is Godot's own visibility range (a part's "end" and the far mesh's "begin" at the
## same distance, with the same margin), so no script runs for it each frame and every machine,
## host or guest, swaps by its own camera.
##
## The moment the car is driven, hurt or lit the far mesh is dropped and the parts are drawn at
## every distance again; a hurt car never goes back (its dents and lost parts are its own).
## Melting the parts into one mesh takes about 13 ms (Windows 695), so cars of one model in one paint share one
## mesh, and the first is melted a few parts a frame, all the cars together within MELT_USEC. Until it is done the
## car is drawn whole. (A car the traffic drives stays whole at every distance: tried with Windows 695, it saved
## 100 to 250 draws of 2,300 and no time that could be measured.)
##
##     const FarCar := preload("res://core/far_car.gd")
##     var far := FarCar.new(vehicle)          # once, after its figure is built and its wheels hung
##     far.step(delta, standing)               # every frame from the vehicle's _process
##
## --farcar-break=keep: the far mesh is kept when the car is driven, hurt or lit (tools/far_car.gd
## must FAIL).

const Look := preload("res://core/look.gd")

const FROM := 30.0            # metres from the camera: past this a standing car is one mesh
const MELT_USEC := 1000        # microseconds a frame, for all the cars together, spent on far meshes: listing the parts, melting them, making the mesh
const MARGIN := 2.0           # the hysteresis either side of FROM (both sides use the same)
const STILL_FOR := 1.0        # seconds a car must not have moved before it is called standing
const STILL_BY := 0.02        # metres it may move in that time and still be standing

const SHADER := """
shader_type spatial;
void vertex() {
	//@snap
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = UV.x;      // (each part as rough and as metal as its own material: paint and glass still catch the sky)
	METALLIC = UV.y;
}
"""

static var _material: ShaderMaterial
static var break_apart := "--farcar-break=apart" in OS.get_cmdline_user_args()      # (each part ends by its own distance, as before Windows 691: between 28 and 32 m a car can be drawn as neither)
static var break_alone := "--farcar-break=alone" in OS.get_cmdline_user_args()      # (each car melts its own mesh, all at once, as before Windows 695)
static var _shapes := {}            # a model in its colours -> its one mesh
static var _frame := -1             # the frame `_spent` counts
static var _spent := 0
static var worst := 0               # the most microseconds a frame spent on far meshes, all of it (tools/far_car.gd)
static var worst_melt := 0          # the longest one surface took to melt
static var break_finish := "--farcar-break=finish" in OS.get_cmdline_user_args()    # (the shared name leaves out how rough and how metal each part is)
static var break_keep := "--farcar-break=keep" in OS.get_cmdline_user_args()

var car: Node3D
var far: MeshInstance3D = null      # the one mesh, made the first time the car stands
var parts: Array = []               # [GeometryInstance3D, its own range end, its own end margin] for each part handed over
var on := false                     # the far mesh is in use (the parts end at FROM)
var spoilt := false                 # hurt: never again
var _still := 0.0
var _work = null                    # the mesh being melted: {key, todo, v, n, c, f, i, back}
var _last := Vector3.INF
var swaps := 0                      # how many times it went to or from the far mesh (tools/far_car.gd)


static func material() -> ShaderMaterial:
	if _material == null:
		var shader := Shader.new()
		shader.code = Look.with_snap(SHADER)
		_material = ShaderMaterial.new()
		_material.shader = shader
	return _material


func _init(v: Node3D) -> void:
	car = v


## Every frame. `standing`: the vehicle's own word that nothing drives, lights or has hurt it.
func step(delta: float, standing: bool, hurt: bool) -> void:
	if hurt and not break_keep:
		spoilt = true
	var p := car.global_position
	if _last == Vector3.INF or p.distance_to(_last) > STILL_BY:
		_last = p
		_still = 0.0
	else:
		_still += delta
	var want := not spoilt and (standing or break_keep) and _still >= STILL_FOR
	if not want:
		_work = null
	if on and not want and not break_keep:
		_off()
	elif want and not on:
		_on()


func _on() -> void:
	if far == null:
		if not _build():               # (not all melted yet: again next frame)
			return
		if far == null:
			spoilt = true
			return
	for e in parts:
		var g: GeometryInstance3D = e[0]
		if is_instance_valid(g):
			g.visibility_parent = NodePath("") if break_apart else g.get_path_to(far)
			if break_apart:
				g.visibility_range_end = FROM if float(e[1]) <= 0.0 else minf(float(e[1]), FROM)
				g.visibility_range_end_margin = MARGIN
	far.visible = true
	on = true
	swaps += 1


func _off() -> void:
	for e in parts:
		var g: GeometryInstance3D = e[0]
		if is_instance_valid(g):
			g.visibility_parent = NodePath("")
			g.visibility_range_end = float(e[1])
			g.visibility_range_end_margin = float(e[2])
	if far:
		far.visible = false
	on = false
	swaps += 1


## The car's own parts as one mesh, each corner painted its part's colour, in the car's own space.
## Parts that are hidden (lost) or end nearer than FROM (a cab's inside, the "near" of a figure) are
## left out: they are not seen from there anyway. False while there is more to do.
## (The place for a model's own far shape, a "<name>_far.glb" beside it, is before the melting, once the
## game can tint it by its corners' mask: item 833.)
func _build() -> bool:
	if _frame != Engine.get_process_frames():
		_frame = Engine.get_process_frames()
		_spent = 0
	if _spent >= MELT_USEC and not break_alone:
		return false
	var t := Time.get_ticks_usec()
	var before := _spent
	var done := _build_on(t, before)
	_spent = before + Time.get_ticks_usec() - t
	worst = maxi(worst, _spent)
	return done


## As much of it as this frame has room for; `t` is when it began and `before` what other cars had spent. True: nothing more to do.
func _build_on(t: int, before: int) -> bool:
	if _work == null:
		_begin()
		if _work == null:
			return true
	var known: Mesh = null if break_alone else _shapes.get(_work["key"])
	while known == null and not (_work["todo"] as Array).is_empty():
		var now := Time.get_ticks_usec()
		if before + now - t >= MELT_USEC and not break_alone:
			return false
		_melt(_work["todo"].pop_back())
		worst_melt = maxi(worst_melt, Time.get_ticks_usec() - now)
	if known == null:
		if _work["v"].is_empty():
			_work = null
			return true
		if before + Time.get_ticks_usec() - t >= MELT_USEC and not break_alone:
			return false
		known = _mesh_of(_work)
		_shapes[_work["key"]] = known
	_work = null
	far = MeshInstance3D.new()
	far.name = "FarCar"
	far.mesh = known
	far.visibility_range_begin = FROM
	far.visibility_range_begin_margin = MARGIN
	far.visible = false
	car.add_child(far)
	return true


## Which parts there are to melt, and the name their mesh is shared by: the model, and each part's paint.
func _begin() -> void:
	var figure: Node3D = car.get("figure")
	if figure == null:
		return
	parts = []
	var key := str(car.get("def_id"))
	var todo: Array = []             # [part, surface]
	for n in (figure.get("parts") as Dictionary).values():
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.is_inside_tree():
			continue
		var end := mi.visibility_range_end
		parts.append([mi, end, mi.visibility_range_end_margin])
		var seen := mi.is_visible_in_tree() and not (end > 0.0 and end < FROM)
		key += "|" if seen else "|-"
		if not seen:
			continue
		for i in mi.mesh.get_surface_count():
			var m := _material_of(mi, i)
			var f := _feel_of(m)      # (paint is glossier in the wet: core/car_lights.gd)
			key += _paint_of(m).to_html() + ("" if break_finish else "%.2f/%.2f" % [f.x, f.y])
			todo.append([mi, i])
	_work = {"key": key, "todo": todo, "v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(),
		"f": PackedVector2Array(), "i": PackedInt32Array(), "back": car.global_transform.affine_inverse()}


static func _material_of(mi: MeshInstance3D, i: int) -> Material:
	var m := mi.get_surface_override_material(i)
	return m if m != null else mi.mesh.surface_get_material(i)


static func _paint_of(m: Material) -> Color:
	if m is ShaderMaterial and m.get_shader_parameter("albedo") is Color:
		return m.get_shader_parameter("albedo")
	return (m as BaseMaterial3D).albedo_color if m is BaseMaterial3D else Color.GRAY


## How rough and how much a metal, to a twentieth: what the shared name says and what the corners carry are this one answer.
static func _feel_of(m: Material) -> Vector2:
	if m is ShaderMaterial and m.get_shader_parameter("rough") != null:
		return Vector2(float(m.get_shader_parameter("rough")), float(m.get_shader_parameter("metal")) if m.get_shader_parameter("metal") != null else 0.0).snapped(Vector2(0.05, 0.05))
	return Vector2(0.7, 0.0)


## One surface of one part, into the work.
func _melt(piece: Array) -> void:
	var mi: MeshInstance3D = piece[0]
	if not is_instance_valid(mi) or mi.mesh == null:
		return
	var xf: Transform3D = _work["back"] * mi.global_transform
	var m := _material_of(mi, piece[1])
	var f := _feel_of(m)
	var c := _paint_of(m)
	if c.a < 1.0:           # glass: what is seen through it from outside is mostly the dark inside
		c = c.lerp(Color(0.16, 0.19, 0.22), 1.0 - c.a)
	c = c.srgb_to_linear()
	c.a = 1.0
	var arrays: Array = mi.mesh.surface_get_arrays(piece[1])
	var sv: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var sn = arrays[Mesh.ARRAY_NORMAL]
	var verts: PackedVector3Array = xf * sv
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var feel := PackedVector2Array()
	normals.resize(sv.size())
	colours.resize(sv.size())
	feel.resize(sv.size())
	normals.fill(Vector3.UP)
	colours.fill(c)
	feel.fill(f)
	if sn != null:
		for v in mini(sn.size(), sv.size()):
			normals[v] = (xf.basis * sn[v]).normalized()
	var first: int = _work["v"].size()
	var indices := PackedInt32Array()
	var si = arrays[Mesh.ARRAY_INDEX]
	if si != null and si.size() > 0:
		indices.resize(si.size())
		for k in si.size():
			indices[k] = first + si[k]
	else:
		indices.resize(sv.size())
		for v in sv.size():
			indices[v] = first + v
	_work["v"] += verts            # (written back: a packed array held in a dictionary drops what is appended to a copy)
	_work["n"] += normals
	_work["c"] += colours
	_work["f"] += feel
	_work["i"] += indices


static func _mesh_of(work: Dictionary) -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = work["v"]
	arrays[Mesh.ARRAY_NORMAL] = work["n"]
	arrays[Mesh.ARRAY_COLOR] = work["c"]
	arrays[Mesh.ARRAY_TEX_UV] = work["f"]
	arrays[Mesh.ARRAY_INDEX] = work["i"]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, material())
	return mesh
