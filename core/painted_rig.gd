extends "res://core/human_rig.gd"
## A painted person: one smooth skin on the same nineteen bones, each point tied to up to four of them,
## drawn with one small image (art/town_woman.py is the first; walaby, 2026-12-22: "they dont look like
## 2004 characters"). A figure asks for it in its data:
##
##     "human_rig": {"rig": "res://core/painted_rig.gd", "skin": "models/people_painted/town_woman.json",
##                   "distance": 15.0, "step": 0.635}
##
## Everything a person does (walking, sitting, holding, falling, getting up) is human_rig.gd's own: this
## script only loads the skin, binds it to where the body was modelled, and stands her feet under her hips.
## The image is the one inside the figure's own model (the eleven parts a body is hit and cut by), so the
## skin and a severed limb are painted alike.

const Look := preload("res://core/look.gd")
const SKIN_CODE := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D image : source_color, filter_linear_mipmap, repeat_disable;
instance uniform bool hide_head = false;
instance uniform float seat_plane = -5.0;
varying float gone;
void vertex(){
	// COLOR.r: how much of the point rests on a seat (hips and thighs). COLOR.g: how much is head.
	gone = hide_head ? COLOR.g : 0.0;
	if (seat_plane > 0.0) {
		VERTEX.y += max(0.0, seat_plane - VERTEX.y) * COLOR.r * (1.0 - smoothstep(0.265, 0.38, VERTEX.z));
	}
	//@snap
}
void fragment(){
	if (gone > 0.5) discard;
	ALBEDO = texture(image, UV).rgb;
	ROUGHNESS = 0.91;
}
"""
static var skin_shader: Shader
static var skins := {}          # a skin's file -> its design, shared by every copy
static var materials := {}      # a skin's file -> the one material every copy draws with
var stance := Vector2(0.145, 0.0983)     # metres from the middle to each ankle: standing, walking


static func load_skin(path: String) -> Dictionary:
	if skins.has(path):
		return skins[path]
	var d = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
	if not d is Dictionary or not d.has("near"):
		return {}
	var body: Dictionary = d.body
	var out := {"near": mesh_of(d.near), "far": mesh_of(d.far), "bounds": {}, "rest": {},
		"hips": float(body.hips), "span": float(body.span), "leg": float(body.leg), "lean": float(body.lean),
		"clearance": float(body.clearance), "slope": float(body.slope),
		"stance": Vector2(float(body.stance[0]), float(body.stance[1]))}
	for key in d.bounds:
		var b: Array = d.bounds[key]
		out.bounds[key] = AABB(Vector3(b[0], b[1], b[2]), Vector3(b[3], b[4], b[5]))
	for key in d.rest:
		var p: Array = d.rest[key][0]
		var t: Array = d.rest[key][1]
		# The file writes the turn a column at a time: x, then y, then z.
		out.rest[key] = Transform3D(Basis(Vector3(t[0], t[1], t[2]), Vector3(t[3], t[4], t[5]), Vector3(t[6], t[7], t[8])), Vector3(p[0], p[1], p[2]))
	skins[path] = out
	return out


static func mesh_of(m: Dictionary) -> ArrayMesh:
	var n := int(m.points.size() / 3)
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var flags := PackedColorArray()
	points.resize(n)
	normals.resize(n)
	uv.resize(n)
	flags.resize(n)
	for i in n:
		points[i] = Vector3(m.points[3 * i], m.points[3 * i + 1], m.points[3 * i + 2])
		normals[i] = Vector3(m.normals[3 * i], m.normals[3 * i + 1], m.normals[3 * i + 2])
		uv[i] = Vector2(m.uv[2 * i], m.uv[2 * i + 1])
		flags[i] = Color(m.flags[2 * i], m.flags[2 * i + 1], 0.0)
	# The file's triangles wind the other way from the ones Godot draws as fronts.
	var index := PackedInt32Array()
	index.resize(m.triangles.size())
	for i in range(0, m.triangles.size(), 3):
		index[i] = int(m.triangles[i])
		index[i + 1] = int(m.triangles[i + 2])
		index[i + 2] = int(m.triangles[i + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_COLOR] = flags
	arrays[Mesh.ARRAY_BONES] = PackedInt32Array(m.bones)
	arrays[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(m.weights)
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## The image the figure's own model was converted with (Look.convert keeps a painted model's image).
static func image_of(model: Node3D) -> Texture2D:
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		for s in (mi.mesh.get_surface_count() if mi.mesh else 0):
			var mat := mi.get_active_material(s) as ShaderMaterial
			if mat != null and mat.get_shader_parameter("image") is Texture2D:
				return mat.get_shader_parameter("image")
	return null


static func skin_material(path: String, model: Node3D) -> ShaderMaterial:
	if materials.has(path):
		return materials[path]
	if skin_shader == null:
		skin_shader = Shader.new()
		skin_shader.code = Look.with_snap(SKIN_CODE)
	var mat := ShaderMaterial.new()
	mat.shader = skin_shader
	mat.set_shader_parameter("image", image_of(model))
	materials[path] = mat
	return mat


func install(f, config: Dictionary, _street: bool, _fixed: Dictionary) -> bool:
	wardrobe = false
	style = 0
	var path: String = f.mod_dir.path_join(str(config.skin))
	design = load_skin(path)
	if design.is_empty():
		surface.free()
		return false
	name = "HumanRig"
	cutoff = float(config.distance)
	leg = float(design.leg)
	lean = deg_to_rad(design.lean)
	stance = design.stance
	step_length = float(config.step) * leg
	var settings := Kinds.sit_conf()
	seat_drop = float(settings.get("drop", 0.82))
	seat_time = maxf(0.12, float(settings.get("time", 0.35)))
	scale = f.size
	clock = (f.pick % 101) * 0.237
	build_skin(skin_material(path, f._model))
	for node in f._model.find_children("*", "MeshInstance3D", true, false):
		original[node] = node.layers
		_set_layers(node, 0)
	fit_limp(f)
	f.process_priority = 1 # Read the part transforms after Limp has stepped this frame.
	walk(0.0, 0.0, false)
	apply_pose(frames)
	return true


## Each bone is bound where the body was modelled, so a pose the rig sets moves the skin from there.
func build_skin(material: ShaderMaterial) -> void:
	var bind := Skin.new()
	for key in Geometry.BONES:
		add_bone(key)
		bind.add_bind(get_bone_count() - 1, (design.rest[key] as Transform3D).affine_inverse())
		frames.append(Transform3D.IDENTITY)
	surface.name = "Skin"
	surface.mesh = design.near
	surface.material_override = material
	surface.skin = bind
	surface.skeleton = NodePath("..")
	surface.custom_aabb = AABB(Vector3(-1.1, -0.8, -1.1), Vector3(2.2, 3.4, 2.2))
	add_child(surface)


## The rig's own walk, with her feet as far apart as her data says and not the rig's 0.145 and 0.098.
func walk(phase: float, moving: float, terrain: bool, individual := true) -> void:
	super(phase, moving, terrain, individual)
	for i in 2:
		var shoe: Transform3D = frames[Geometry.BONES.find("shoe" + SIDES[i])]
		shoe.origin.x = (1.0 if i == 0 else -1.0) * lerpf(stance.x, stance.y, moving)
		frames[Geometry.BONES.find("shoe" + SIDES[i])] = shoe
	var hips: Transform3D = frames[Geometry.BONES.find("hips")]
	legs(hips.origin, hips.basis)
