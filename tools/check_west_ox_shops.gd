extends Node3D

const PREFIX := "res://mods/base/models/west_ox_shops_"
const ITEMS := ["garage", "diner", "hardware", "parking"]
var failed := false


func require(ok: bool, detail: String) -> void:
	if not ok:
		print("WEST_OX_SHOPS fault ", detail)
		failed = true


func inspect_model(item: String, far: bool, offset: float) -> void:
	var path := PREFIX + item + ("_far" if far else "") + ".glb"
	if not ResourceLoader.exists(path):
		require(false, path)
		return
	var scene := load(path) as PackedScene
	if scene == null:
		require(false, path)
		return
	var model := scene.instantiate() as Node3D
	add_child(model)
	model.position.x = offset
	var outside := 0
	var inside := 0
	var paint: Material
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := part.mesh
		require(mesh.get_surface_count() == 1, path + " surfaces")
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and mat.albedo_texture != null, path + " paint")
		if paint == null:
			paint = mat
		require(mat == paint, path + " shared sheet")
		var count := mesh.get_faces().size() / 3.0
		if part.name == &"inside":
			inside += int(count)
		else:
			outside += int(count)
	var limit := 100 if far else (300 if item == "parking" else 600)
	require(outside > 0 and outside <= limit, path + " budget")
	require((inside > 0) == (not far and item != "parking"), path + " interior")
	require(model.find_children("*", "CollisionShape3D", true, false).is_empty() == far, path + " solid")
	print(path, " outside ", outside, " inside ", inside)


func hit(a: Vector3, b: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(a, b)
	return not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _ready() -> void:
	for i in ITEMS.size():
		inspect_model(ITEMS[i], false, i * 40.0)
		inspect_model(ITEMS[i], true, i * 40.0 + 400.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	for i in 3:
		var x := i * 40.0
		var half := 1.95 if i == 0 else 0.55
		for dx in [-half, 0.0, half]:
			for y in [0.15, 1.1, 3.4 if i == 0 else 2.05]:
				require(not hit(Vector3(x+dx, y, 9), Vector3(x+dx, y, 0)), ITEMS[i] + " entry")
		require(hit(Vector3(x, 1, 0), Vector3(x, -1, 0)), ITEMS[i] + " floor")
		require(hit(Vector3(x, 1, 0), Vector3(x, 1, -10)), ITEMS[i] + " back")
		require(hit(Vector3(x+3, 1, 9), Vector3(x+3, 1, 2)), ITEMS[i] + " front")
	for x in [115, 120, 125]:
		require(hit(Vector3(x, 0.14, -7), Vector3(x, 0.14, -10)), "wheel stop")
		require(not hit(Vector3(x, 1, 12), Vector3(x, 1, -7)), "truck space")
	print("WEST_OX_SHOPS: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)
