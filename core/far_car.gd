extends RefCounted
## A car seen from far off is one plain mesh: standing (item 799), or driven by the game by day (NAM-93).
##
## A saloon is about 49 pieces and a pickup 65, each a draw of its own and drawn again for its
## shadow: on Oxgate's Main by day about half of all draws were parked cars (Windows 664). Past
## FROM metres a car that stands (nobody at the wheel, not moved for a moment, lamps off, not hurt
## in any way), and one the game drives with its lamps and siren off and no player aboard, is drawn as one mesh: every part it shows, flattened in
## its own colours (the paint, the roof, the glass darkened, the tyres), with no lamps, glass or
## wheels of their own, and one shadow. Nearer than FROM, nothing changes: the parts are drawn as
## ever. The swap is Godot's own visibility range (a part's "end" and the far mesh's "begin" at the
## same distance, with the same margin), so no script runs for it each frame and every machine,
## host or guest, swaps by its own camera.
##
## The moment the car is driven by a player, pushed, hurt or lit the far mesh is dropped and the parts are drawn at
## every distance again; a hurt car never goes back (its dents and lost parts are its own).
##
##     const FarCar := preload("res://core/far_car.gd")
##     var far := FarCar.new(vehicle)          # once, after its figure is built and its wheels hung
##     far.step(delta, standing, hurt, cruising)   # every frame from the vehicle's _process
##
## --farcar-break=keep: the far mesh is kept when the car is driven, hurt or lit (tools/far_car.gd
## must FAIL). --farcar-break=parked: a car the game drives is drawn whole, as before NAM-93 (FC6 must FAIL).

const Look := preload("res://core/look.gd")

const FROM := 60.0            # metres from the camera: past this a standing car is one mesh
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
	ROUGHNESS = 0.7;
}
"""

static var _material: ShaderMaterial
static var _shapes := {}            # a kind of car (its visible parts' meshes) -> its shape, see _shape()
static var _meshes := {}            # that and its colours -> the one mesh every such car shares
static var made := 0                # how many of those were made (tools/far_car.gd)
static var break_parked := "--farcar-break=parked" in OS.get_cmdline_user_args()
static var break_own := "--farcar-break=own" in OS.get_cmdline_user_args()      # every car makes a mesh of its own (FC7 must FAIL)
static var break_keep := "--farcar-break=keep" in OS.get_cmdline_user_args()
static var break_gone := "--farcar-break=gone" in OS.get_cmdline_user_args()    # a part is not asked whether it is still there (FC8 must FAIL)

var car: Node3D
var far: MeshInstance3D = null      # the one mesh, made the first time the car stands
var parts: Array = []               # [GeometryInstance3D, its own range end, its own end margin] for each part handed over
var on := false                     # the far mesh is in use (the parts end at FROM)
var spoilt := false                 # hurt: never again
var _still := 0.0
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
## `cruising`: the game drives it, unlit, with no player aboard.
func step(delta: float, standing: bool, hurt: bool, cruising := false) -> void:
	if hurt and not break_keep:
		spoilt = true
	var p := car.global_position
	if _last == Vector3.INF or p.distance_to(_last) > STILL_BY:
		_last = p
		_still = 0.0
	else:
		_still += delta
	var want := not spoilt and (cruising and not break_parked or (standing or break_keep) and _still >= STILL_FOR)
	if on and not want and not break_keep:
		_off()
	elif want and not on:
		_on()


func _on() -> void:
	if far == null:
		_build()
		if far == null:
			spoilt = true
			return
	for e in parts:
		if is_instance_valid(e[0]):          # (asked before it is put in a typed variable: a part knocked off and gone made that an error)
			var g: GeometryInstance3D = e[0]
			g.visibility_range_end = FROM if float(e[1]) <= 0.0 else minf(float(e[1]), FROM)
			g.visibility_range_end_margin = MARGIN
	far.visible = true
	on = true
	swaps += 1


func _off() -> void:
	for e in parts:
		if is_instance_valid(e[0]) or break_gone:
			var g: GeometryInstance3D = e[0]
			g.visibility_range_end = float(e[1])
			g.visibility_range_end_margin = float(e[2])
	if far:
		far.visible = false
	on = false
	swaps += 1


## The car's own parts as one mesh, each corner painted its part's colour, in the car's own space.
## Parts that are hidden (lost) or end nearer than FROM (a cab's inside, the "near" of a figure) are
## left out: they are not seen from there anyway. The shapes are read back from the graphics card, which
## stalls it (docs/lessons/what_we_missed.md, row 26), so a kind's are read once and kept, and two cars
## of one kind in one paint share one mesh.
func _build() -> void:
	var figure: Node3D = car.get("figure")
	if figure == null:
		return
	var shown: Array[MeshInstance3D] = []
	var colours: Array[Color] = []
	var kind := ""
	var dict: Dictionary = figure.get("parts")
	for n in dict.values():
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.is_inside_tree():
			continue
		var end := mi.visibility_range_end
		parts.append([mi, end, mi.visibility_range_end_margin])
		if not mi.is_visible_in_tree() or (end > 0.0 and end < FROM):
			continue
		shown.append(mi)
		kind += "%d " % mi.mesh.get_instance_id()
		for i in mi.mesh.get_surface_count():
			colours.append(_colour(mi, i))
	if shown.is_empty():
		return
	var paint := kind
	for c in colours:
		paint += c.to_html(false)
	if break_own:
		paint += " %d" % car.get_instance_id()
	if not _meshes.has(paint):
		if not _shapes.has(kind):
			_shapes[kind] = _shape(shown)
		var shape: Array = _shapes[kind]
		var corners := PackedColorArray()
		for i in colours.size():
			var some := PackedColorArray()
			some.resize(shape[3][i])
			some.fill(colours[i])
			corners.append_array(some)
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = shape[0]
		arrays[Mesh.ARRAY_NORMAL] = shape[1]
		arrays[Mesh.ARRAY_INDEX] = shape[2]
		arrays[Mesh.ARRAY_COLOR] = corners
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(0, material())
		_meshes[paint] = mesh
		made += 1
	far = MeshInstance3D.new()
	far.name = "FarCar"
	far.mesh = _meshes[paint]
	far.visibility_range_begin = FROM
	far.visibility_range_begin_margin = MARGIN
	far.visible = false
	car.add_child(far)


func _colour(mi: MeshInstance3D, i: int) -> Color:
	var m: Material = mi.get_surface_override_material(i)
	if m == null:
		m = mi.mesh.surface_get_material(i)
	var c := Color.GRAY
	if m is ShaderMaterial and m.get_shader_parameter("albedo") is Color:
		c = m.get_shader_parameter("albedo")
	elif m is BaseMaterial3D:
		c = (m as BaseMaterial3D).albedo_color
	if c.a < 1.0:           # glass: what is seen through it from outside is mostly the dark inside
		c = c.lerp(Color(0.06, 0.07, 0.08), 1.0 - c.a)
	c = c.srgb_to_linear()
	c.a = 1.0
	return c


## [corners, normals, indices, how many corners each surface has] of these parts, where they stand on the car.
func _shape(shown: Array[MeshInstance3D]) -> Array:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var indices := PackedInt32Array()
	var counts := PackedInt32Array()
	var to_car: Transform3D = car.global_transform.affine_inverse()
	for mi in shown:
		var xf: Transform3D = to_car * mi.global_transform
		var turn := Transform3D(xf.basis.orthonormalized(), Vector3.ZERO)
		for i in mi.mesh.get_surface_count():
			var arrays: Array = mi.mesh.surface_get_arrays(i)
			var sv: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var first := verts.size()
			verts.append_array(xf * sv)
			var sn = arrays[Mesh.ARRAY_NORMAL]
			if sn != null and sn.size() == sv.size():
				normals.append_array(turn * (sn as PackedVector3Array))
			else:
				for v in sv.size():
					normals.append(Vector3.UP)
			counts.append(sv.size())
			var si = arrays[Mesh.ARRAY_INDEX]
			if si != null and si.size() > 0:
				for k in si:
					indices.append(first + k)
			else:
				for v in sv.size():
					indices.append(first + v)
	return [verts, normals, indices, counts]
