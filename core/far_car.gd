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
## A painted model's colours are in its picture, not in its materials (whose own colour is white):
## each of its triangles takes the picture's colour at its middle, times what the shader would.
##
## --farcar-break=flat: the materials' own colours, as before painted cars (tools/car_body.gd must FAIL).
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
static var _pictures: Dictionary = {}     # a painted model's image -> its pixels, read back once
static var _means: Dictionary = {}     # [picture, shape] -> the mean colour under each triangle
static var break_flat := "--farcar-break=flat" in OS.get_cmdline_user_args()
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
		var g = e[0]        # (untyped: a car's one-piece body is freed when it is hurt, core/car_body.gd)
		if is_instance_valid(g):
			g.visibility_range_end = FROM if float(e[1]) <= 0.0 else minf(float(e[1]), FROM)
			g.visibility_range_end_margin = MARGIN
	far.visible = true
	on = true
	swaps += 1


func _off() -> void:
	for e in parts:
		var g = e[0]        # (untyped: a car's one-piece body is freed when it is hurt, core/car_body.gd)
		if is_instance_valid(g):
			g.visibility_range_end = float(e[1])
			g.visibility_range_end_margin = float(e[2])
	if far:
		far.visible = false
	on = false
	swaps += 1


## The car's own parts as one mesh, each corner painted its part's colour, in the car's own space.
## Parts that are hidden (lost) or end nearer than FROM (a cab's inside, the "near" of a figure) are
## left out: they are not seen from there anyway.
func _build() -> void:
	var figure: Node3D = car.get("figure")
	if figure == null:
		return
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var indices := PackedInt32Array()
	var to_car: Transform3D = car.global_transform.affine_inverse()
	var whole = car.get("car_body")          # (its one-piece body ends where the parts do: core/car_body.gd)
	if whole != null:
		for g: MeshInstance3D in whole.made:
			parts.append([g, 0.0, g.visibility_range_end_margin])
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
			if m is ShaderMaterial and m.get_shader_parameter("image") is Texture2D and not break_flat:
				_add_painted(m, mi.mesh.surface_get_arrays(i), xf, verts, normals, colours, indices)
				continue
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
	if bool(figure.get("def").get("thin", false)):       # (core/figure.gd)
		far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	car.add_child(far)


## A painted surface, triangle by triangle: its picture's colour at the middle of each, times the tint
## (by the corner's alpha on a car's "paint": core/look.gd, PAINT_MASK_ALBEDO) and the baked shade.
## The mean of 36 places spread evenly over the triangle. One place in the middle (the first try) landed on a
## dark line or a wheel arch as often as not, and the car was blotched with dark triangles from far off.
static func _mean(picture: Image, a: Vector2, b: Vector2, c: Vector2) -> Color:
	var sum := Color(0, 0, 0, 0)
	var w := picture.get_width()
	var h := picture.get_height()
	for i in 8:
		for j in 8 - i:
			var u := (i + 1.0 / 3.0) / 8.0
			var v := (j + 1.0 / 3.0) / 8.0
			var uv := a * (1.0 - u - v) + b * u + c * v
			var p := picture.get_pixel(int(fposmod(uv.x, 1.0) * w) % w, int(fposmod(uv.y, 1.0) * h) % h).srgb_to_linear()
			sum += p
	return sum / 36.0


func _add_painted(m: ShaderMaterial, arrays: Array, xf: Transform3D, verts: PackedVector3Array,
		normals: PackedVector3Array, colours: PackedColorArray, indices: PackedInt32Array) -> void:
	var tex: Texture2D = m.get_shader_parameter("image")
	if not _pictures.has(tex):
		var img := tex.get_image()
		if img != null and img.is_compressed():
			img.decompress()
		_pictures[tex] = img
	var picture: Image = _pictures[tex]
	var sv: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var sn = arrays[Mesh.ARRAY_NORMAL]
	var uvs = arrays[Mesh.ARRAY_TEX_UV]
	var shades = arrays[Mesh.ARRAY_COLOR]
	var si = arrays[Mesh.ARRAY_INDEX]
	var count: int = si.size() if si != null and si.size() > 0 else sv.size()
	var masked := m.get_shader_parameter("roof") is Color
	var albedo = m.get_shader_parameter("albedo")
	var use_shade := masked or float(m.get_shader_parameter("use_vertex")) > 0.0 if m.get_shader_parameter("use_vertex") != null else masked
	var clear := Look.is_clear(m)
	# the picture's mean colour under each triangle (linear), worked out once for each shape and picture
	var key := [tex, hash(uvs), hash(si)]
	if not _means.has(key):
		var means := PackedColorArray()
		for t in range(0, count - 2, 3):
			var corner := [t, t + 1, t + 2]
			if si != null and si.size() > 0:
				corner = [si[t], si[t + 1], si[t + 2]]
			means.append(Color.WHITE if picture == null or uvs == null else _mean(picture, uvs[corner[0]], uvs[corner[1]], uvs[corner[2]]))
		_means[key] = means
	var texels: PackedColorArray = _means[key]
	for t in range(0, count - 2, 3):
		var corner := [t, t + 1, t + 2]
		if si != null and si.size() > 0:
			corner = [si[t], si[t + 1], si[t + 2]]
		var texel: Color = texels[t / 3]
		var shade: Color = shades[corner[0]] if shades != null and shades.size() > 0 else Color.WHITE
		var tint: Color = albedo if albedo is Color else Color.WHITE
		if masked and shade.a <= 0.75:
			tint = m.get_shader_parameter("roof") if shade.a > 0.25 else m.get_shader_parameter("bare")
		var c := tint.srgb_to_linear() * texel
		if use_shade:
			c *= Color(shade.r, shade.g, shade.b)
		if clear:
			c = c.lerp(Color(0.06, 0.07, 0.08).srgb_to_linear(), 1.0 - tint.a * texel.a)
		c.a = 1.0
		for k in 3:
			var v: int = corner[k]
			indices.append(verts.size())
			verts.append(xf * sv[v])
			normals.append((xf.basis * sn[v]).normalized() if sn != null and v < sn.size() else Vector3.UP)
			colours.append(c)
