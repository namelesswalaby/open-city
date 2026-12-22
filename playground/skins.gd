extends RefCounted

# Read the original GLBs once, including embedded materials. This keeps
# a fresh checkout playable before editor import and shares mesh resources.
static var catalog: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://playground/skins.json"))
static var cache := {}

static func collect(root: Node, pose: Transform3D, model: Dictionary):
	if root is Node3D:
		pose = pose * root.transform
	if root is MeshInstance3D and root.mesh:
		model.meshes.append([batch(root.mesh),pose])
		var box: AABB = pose * root.mesh.get_aabb()
		model.box = box if model.meshes.size() == 1 else model.box.merge(box)
	for child in root.get_children():
		collect(child,pose,model)

static func vec(a: Array) -> Vector3:
	return Vector3(a[0],a[1],a[2])

static func dress(p) -> Node3D:
	var key: String = p.kind
	var entry: Dictionary = catalog[key]
	if not cache.has(key):
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		var bytes := FileAccess.get_file_as_bytes("res://playground/stock/" + entry.asset)
		if bytes.is_empty() or doc.append_from_buffer(bytes,"",state) != OK:
			return null
		var root := doc.generate_scene(state)
		var model := {"meshes":[],"box":AABB()}
		collect(root,Transform3D(Basis.from_euler(vec(entry.rotation)*PI/180),Vector3.ZERO),model)
		root.free()
		if model.meshes.is_empty() or not model.box.has_volume():
			return null
		cache[key] = model
	var art: Dictionary = cache[key]
	var shell := Node3D.new()
	shell.name = key
	var scale: Vector3 = vec(entry.get("dimensions",p.spec.size)) / art.box.size
	var offset := vec(entry.get("offset",[0,0,0]))
	for layer in art.meshes:
		var m := MeshInstance3D.new()
		m.mesh = layer[0]
		m.transform = Transform3D(Basis.from_scale(scale),offset - art.box.get_center()*scale) * layer[1]
		shell.add_child(m)
	return shell

# All current park exports have flat, untextured two-sided surfaces.
# Preserve normals and indices, moving the material constants to vertices.
# Unfamiliar materials or topology keep their imported draw path.
static var finish: ShaderMaterial

static func batch(source: Mesh) -> Mesh:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var finish_uv := PackedVector2Array()
	var indices := PackedInt32Array()
	for i in source.get_surface_count():
		var mat := source.surface_get_material(i) as StandardMaterial3D
		if not mat or mat.albedo_texture or mat.emission_enabled or mat.normal_enabled or mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			return source
		var a := source.surface_get_arrays(i)
		if a[Mesh.ARRAY_INDEX] == null or a[Mesh.ARRAY_NORMAL] == null or a[Mesh.ARRAY_COLOR] != null or a[Mesh.ARRAY_TEX_UV] != null:
			return source
		var base := points.size()
		points.append_array(a[Mesh.ARRAY_VERTEX])
		normals.append_array(a[Mesh.ARRAY_NORMAL])
		for idx in a[Mesh.ARRAY_INDEX]:
			indices.append(base + idx)
		for k in range(base,points.size()):
			colors.append(mat.albedo_color)
			finish_uv.append(Vector2(mat.metallic,mat.roughness))
	if not finish:
		finish = ShaderMaterial.new()
		finish.shader = Shader.new()
		finish.shader.code = """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
void vertex() {
	if (!OUTPUT_IS_SRGB) COLOR.rgb = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), COLOR.rgb));
}
void fragment() {
	ALBEDO = COLOR.rgb;
	METALLIC = UV.x;
	ROUGHNESS = UV.y;
}"""
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = finish_uv
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,finish)
	return mesh
