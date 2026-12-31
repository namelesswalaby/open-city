extends Node3D

const PREFIX := "res://mods/base/models/west_ox_strip_"
const PARTS := ["market", "tackle", "boarded", "hall", "tower"]
var errors := 0

func require(ok: bool, message: String) -> void:
	if not ok:
		print(message)
		errors += 1

func inspect(part: String, far: bool) -> Node3D:
	var path := PREFIX + part + ("_far" if far else "") + ".glb"
	if not ResourceLoader.exists(path):
		require(false, "Missing " + path)
		return null
	var scene := load(path) as PackedScene
	if scene == null:
		require(false, "Can't load " + path)
		return null
	var root := scene.instantiate() as Node3D
	var materials := {}
	var outside := 0
	var inside := 0
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = node.mesh
		var count := mesh.get_faces().size() / 3
		if node.name == &"inside":
			inside += count
		else:
			outside += count
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as BaseMaterial3D
			require(mat != null and mat.albedo_texture != null, path + " missing paint")
			materials[mat] = true
	var limit := 100 if far else (300 if part == "tower" else 600)
	require(materials.size() == 1 and outside > 0 and outside <= limit, path + " material or budget")
	require((inside > 0) == (part == "hall" and not far), path + " interior")
	var shapes := root.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, path + " collision")
	print(path, " exterior ", outside, " inside ", inside)
	return root

func _ready() -> void:
	var hall: Node3D
	for part in PARTS:
		for far in [false, true]:
			var root := inspect(part, far)
			if root == null:
				continue
			if part == "hall" and not far:
				hall = root
				add_child(hall)
			else:
				root.free()
	if hall:
		await get_tree().physics_frame
		await get_tree().physics_frame
		var space := get_world_3d().direct_space_state
		var box := BoxShape3D.new()
		box.size = Vector3(1.2, 2.1, 0.5)
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = box
		for step in range(-28, 51):
			query.transform = Transform3D(Basis.IDENTITY, Vector3(0, 1.13, step * 0.25))
			require(space.intersect_shape(query).is_empty(), "Blocked aisle at step %d" % step)
		for x in [-2, 2]:
			var ray := PhysicsRayQueryParameters3D.create(Vector3(x, 1, 12), Vector3(x, 1, 9))
			require(not space.intersect_ray(ray).is_empty(), "Missing wall beside entrance")
		var floor_ray := PhysicsRayQueryParameters3D.create(Vector3.UP, Vector3.DOWN)
		require(not space.intersect_ray(floor_ray).is_empty(), "Missing floor")
	print("WEST_OX_STRIP: ", "PASS" if errors == 0 else "FAIL")
	get_tree().quit(0 if errors == 0 else 1)
