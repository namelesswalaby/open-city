extends RefCounted

# Read the original GLBs once, including embedded materials. This keeps
# a fresh checkout playable before editor import and shares mesh resources.
static var catalog: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://playground/skins.json"))
static var cache := {}

static func collect(root: Node, pose: Transform3D, model: Dictionary):
	if root is Node3D:
		pose = pose * root.transform
	if root is MeshInstance3D and root.mesh:
		model.meshes.append([root.mesh,pose])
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
