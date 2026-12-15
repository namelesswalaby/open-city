extends RefCounted
## Rigid skin. Each vertex is authored in its joint's local coordinates. The
## high and low meshes share the same bind, bone order and colour slots.
const Look := preload("res://core/look.gd")
const BONES := ["hips", "waist", "chest", "neck", "head",
	"collar_l", "upper_l", "fore_l", "hand_l", "thigh_l", "shin_l", "shoe_l",
	"collar_r", "upper_r", "fore_r", "hand_r", "thigh_r", "shin_r", "shoe_r"]
const ROLES := ["", "skin", "shirt", "trousers", "shoes", "hair", "hat"]
const CODE := """
shader_type spatial;
render_mode cull_disabled;
uniform vec4 skin : source_color;
uniform vec4 shirt : source_color;
uniform vec4 trousers : source_color;
uniform vec4 shoes : source_color;
uniform vec4 hair : source_color;
uniform vec4 hat : source_color;
uniform vec4 light_color : source_color;
instance uniform bool hide_head = false;
instance uniform float seat_plane = -5.0;
uniform float light_amount;
void vertex(){
	// Only the hips and thighs rest on the boards. Ease out at the knees.
	if (UV.x > 15.5 && hide_head) VERTEX = vec3(0.0);
	if (UV.x > 7.5 && UV.x < 15.5 && seat_plane > 0.0) {
		VERTEX.y += max(0.0, seat_plane - VERTEX.y) * (1.0 - smoothstep(0.265, 0.38, VERTEX.z));
	}
	//@snap
	int slot = int(UV.x + 0.5) % 8;
	vec4 swatch = vec4(0.0);
	if (slot == 1) swatch = skin;
	if (slot == 2) swatch = shirt;
	if (slot == 3) swatch = trousers;
	if (slot == 4) swatch = shoes;
	if (slot == 5) swatch = hair;
	if (slot == 6) swatch = hat;
	if (swatch.a > 0.5) COLOR.rgb = swatch.rgb * UV.y * UV.y;
}
void fragment(){
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.91;
	if (int(UV.x + 0.5) % 8 == 2) EMISSION = light_color.rgb * light_amount;
}
"""
static var shader: Shader
static var cache := {}
static var wardrobe := {}
static var plain: ShaderMaterial

static func material(roles: Dictionary, painted: bool, fixed := {}) -> ShaderMaterial:
	if shader == null:
		shader = Shader.new()
		shader.code = Look.with_snap(CODE)
	var shared := not painted and fixed.is_empty()
	if shared and plain != null:
		return plain
	var mat := ShaderMaterial.new()
	mat.shader = shader
	for role in ROLES.slice(1):
		var src = roles.get(role)
		var c = src.get_shader_parameter("albedo") if src != null and (painted or fixed.has(role)) else null
		mat.set_shader_parameter(role, c if c is Color else Color.TRANSPARENT)
	if shared:
		plain = mat
	return mat

static func load_design(folder: String, id: int, choices: Dictionary, cabin := false, fit: Array = []) -> Dictionary:
	var stem := folder.path_join("%02d.json" % id)
	var pieces := []
	if id == 0:
		for key in ["hair", "beard"]:
			if choices.get(key, "") != "":
				pieces.append(choices[key])
	var key_name := stem + "|" + ",".join(pieces) + ("|cab" if cabin else "")
	if not fit.is_empty():
		key_name += str(fit)
	if cache.has(key_name):
		return cache[key_name]
	if not FileAccess.file_exists(stem):
		return {}
	var item = JSON.parse_string(FileAccess.get_file_as_string(stem))
	if not item is Dictionary:
		return {}
	if not pieces.is_empty() and not wardrobe.has(folder):
		wardrobe[folder] = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("pieces.json")))
	# Fit once per design, before computing face normals. Keep the same
	# pivots and upper body taper across both levels of detail.
	var span_ratio := 1.0
	var sleeve := 1.0
	item.slope = 0.04
	if fit.size() == 2:
		span_ratio = float(fit[0]) / item.span
		sleeve = float(fit[1])
		item.span = float(fit[0])
		item.slope = 0.14
	for level in ["near", "far"]:
		var builder = new()
		builder.span_ratio = span_ratio
		builder.sleeve = sleeve
		var names := BONES.duplicate()
		if cabin:
			for side in ["_l", "_r"]:
				for part in ["thigh", "shin", "shoe"]:
					names.erase(part + side)
		if not builder.add_parts(item[level], names):
			return {}
		if not pieces.is_empty() and not builder.add_parts(wardrobe[folder], pieces, BONES.find("head")):
			return {}
		if level == "near" and not cabin:
			item.bounds = builder.bounds
		item[level] = builder.finish()
	cache[key_name] = item
	return item

var span_ratio := 1.0
var sleeve := 1.0
var bounds := {}
var points := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var tags := PackedVector2Array()
var bones := PackedInt32Array()
var weights := PackedFloat32Array()

func add_parts(src: Dictionary, names: Array, mount := -1) -> bool:
	var palette := []
	var uv := []
	for row in src.colors:
		palette.append(Color.html(row[0]).srgb_to_linear())
		uv.append(Vector2(row[1], row[2]))
	for name in names:
		if not src.parts.has(name):
			return false
		var data: Array = src.parts[name]
		var xyz: Array = data[0]
		var triangles: Array = data[1]
		var joint := mount if mount >= 0 else BONES.find(name)
		var plane := Vector2(8, 0) if name in ["hips", "thigh_l", "thigh_r"] else Vector2.ZERO
		if joint == BONES.find("head"):
			plane = Vector2(16, 0)
		var vertices := PackedVector3Array()
		var part := str(name).trim_suffix("_l").trim_suffix("_r")
		var box := AABB()
		for i in range(0, xyz.size(), 3):
			var v := Vector3(xyz[i], xyz[i+1], xyz[i+2]) * 0.0001
			if span_ratio != 1.0:
				match part:
					"collar":
						v.x *= span_ratio
					"chest":
						v.x *= lerpf(1.0, maxf(0.85, span_ratio), smoothstep(0.06, 0.23, v.y))
					"upper", "fore":
						var width := sleeve if part == "upper" else lerpf(1.0, sleeve, smoothstep(-0.26, 0.0, v.y))
						v.x *= width
						v.z *= width
			vertices.append(v)
			box = AABB(v, Vector3.ZERO) if i == 0 else box.expand(v)
		bounds[name] = box
		var first := points.size()
		var end := first + (triangles.size() >> 2) * 3
		points.resize(end)
		normals.resize(end)
		colors.resize(end)
		tags.resize(end)
		bones.resize(end * 4)
		weights.resize(end * 4)
		var k := first
		for j in range(0, triangles.size(), 4):
			var material_id := int(triangles[j])
			var a := vertices[int(triangles[j+1])]
			var b := vertices[int(triangles[j+2])]
			var c := vertices[int(triangles[j+3])]
			var normal := (c-a).cross(b-a).normalized()
			points[k] = a
			points[k+1] = b
			points[k+2] = c
			for t in 3:
				normals[k] = normal
				colors[k] = palette[material_id]
				tags[k] = uv[material_id] + plane
				bones[4*k] = joint
				weights[4*k] = 1.0
				k += 1
	return true

func finish() -> ArrayMesh:
	var array := []
	array.resize(Mesh.ARRAY_MAX)
	array[Mesh.ARRAY_VERTEX] = points
	array[Mesh.ARRAY_NORMAL] = normals
	array[Mesh.ARRAY_COLOR] = colors
	array[Mesh.ARRAY_TEX_UV] = tags
	array[Mesh.ARRAY_BONES] = bones
	array[Mesh.ARRAY_WEIGHTS] = weights
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, array)
	return mesh
