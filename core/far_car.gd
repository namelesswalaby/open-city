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
##
##     const FarCar := preload("res://core/far_car.gd")
##     var far := FarCar.new(vehicle)          # once, after its figure is built and its wheels hung
##     far.step(delta, standing)               # every frame from the vehicle's _process
##
## --farcar-break=keep: the far mesh is kept when the car is driven, hurt or lit (tools/far_car.gd
## must FAIL).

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
static var break_keep := "--farcar-break=keep" in OS.get_cmdline_user_args()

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
		var g: GeometryInstance3D = e[0]
		if is_instance_valid(g):
			g.visibility_range_end = FROM if float(e[1]) <= 0.0 else minf(float(e[1]), FROM)
			g.visibility_range_end_margin = MARGIN
	far.visible = true
	on = true
	swaps += 1


func _off() -> void:
	for e in parts:
		var g: GeometryInstance3D = e[0]
		if is_instance_valid(g):
			g.visibility_range_end = float(e[1])
			g.visibility_range_end_margin = float(e[2])
	if far:
		far.visible = false
	on = false
	swaps += 1


## A figure whose file names a "far" model (a painted car: its one surface would flatten to one colour
## below) shows that instead: one surface on the near model's picture made small, in the car's own paint.
func _model(figure: Node3D) -> bool:
	var file := str((figure.get("def") as Dictionary).get("far", ""))
	if file == "":
		return false
	var root: Node3D = Mods.model(str(figure.get("mod_dir")).path_join(file))
	if root == null:
		return false
	var colours := {}
	var paint = (figure.get("roles") as Dictionary).get(Look.MASKED_ROLE)
	if paint is ShaderMaterial and paint.get_shader_parameter("albedo") is Color:
		colours[Look.MASKED_ROLE] = paint.get_shader_parameter("albedo")
		if paint.get_shader_parameter("roof") is Color:
			colours["roof"] = paint.get_shader_parameter("roof")
	Look.convert(root, colours)
	var found: Array = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		found.push_front(root)
	if found.is_empty():
		root.free()
		return false
	var src: MeshInstance3D = found[0]
	var dict: Dictionary = figure.get("parts")
	for n in dict.values():
		var mi := n as MeshInstance3D
		if mi != null and mi.mesh != null:
			parts.append([mi, mi.visibility_range_end, mi.visibility_range_end_margin])
	far = MeshInstance3D.new()
	far.name = "FarCar"
	far.mesh = src.mesh
	for i in src.mesh.get_surface_count():
		far.set_surface_override_material(i, src.get_surface_override_material(i))
	far.transform = (figure.transform if figure.get_parent() == car else Transform3D.IDENTITY) * src.transform
	far.visibility_range_begin = FROM
	far.visibility_range_begin_margin = MARGIN
	far.visible = false
	car.add_child(far)
	root.free()
	return true


## The car's own parts as one mesh, each corner painted its part's colour, in the car's own space.
## Parts that are hidden (lost) or end nearer than FROM (a cab's inside, the "near" of a figure) are
## left out: they are not seen from there anyway.
func _build() -> void:
	var figure: Node3D = car.get("figure")
	if figure == null:
		return
	if _model(figure):
		return
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var indices := PackedInt32Array()
	var to_car: Transform3D = car.global_transform.affine_inverse()
	var dict: Dictionary = figure.get("parts")
	for n in dict.values():
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.is_inside_tree():
			continue
		var end := mi.visibility_range_end
		parts.append([mi, end, mi.visibility_range_end_margin])
		if not mi.is_visible_in_tree() or (end > 0.0 and end < FROM):
			continue
		var xf: Transform3D = to_car * mi.global_transform
		for i in mi.mesh.get_surface_count():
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
			var arrays: Array = mi.mesh.surface_get_arrays(i)
			var sv: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var sn = arrays[Mesh.ARRAY_NORMAL]
			var first := verts.size()
			for v in sv.size():
				verts.append(xf * sv[v])
				normals.append((xf.basis * sn[v]).normalized() if sn != null and v < sn.size() else Vector3.UP)
				colours.append(c)
			var si = arrays[Mesh.ARRAY_INDEX]
			if si != null and si.size() > 0:
				for k in si:
					indices.append(first + k)
			else:
				for v in sv.size():
					indices.append(first + v)
	if verts.is_empty():
		return
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colours
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, material())
	far = MeshInstance3D.new()
	far.name = "FarCar"
	far.mesh = mesh
	far.visibility_range_begin = FROM
	far.visibility_range_begin_margin = MARGIN
	far.visible = false
	car.add_child(far)
