extends Node3D

const BASE := "res://mods/base/models/west_ox_bridge_"
var faults: Array[String] = []


func require(ok: bool, message: String) -> void:
	if not ok:
		faults.append(message)


func inspect(part: String, far: bool) -> Node3D:
	var path := BASE + part + ("_far" if far else "") + ".glb"
	if not ResourceLoader.exists(path):
		faults.append("Missing " + path)
		return null
	var scene := load(path) as PackedScene
	if not scene:
		faults.append("Cannot load " + path)
		return null
	var model := scene.instantiate() as Node3D
	add_child(model)
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	require(meshes.size() == 1, path + " visible mesh count")
	for instance: MeshInstance3D in meshes:
		var mesh := instance.mesh
		require(mesh.get_surface_count() == 1, path + " surface count")
		var material := mesh.surface_get_material(0) as StandardMaterial3D
		require(material != null and material.albedo_texture != null, path + " paint")
		if part == "lamp":
			require(material != null and material.emission_enabled and material.emission_texture != null, path + " lens")
		var tris := mesh.get_faces().size() / 3
		require(tris > 0 and tris <= (100 if far else 300), path + " budget")
		var bounds := instance.get_aabb()
		match part:
			"span", "ramp":
				require(is_equal_approx(bounds.size.x, 25.0) and is_equal_approx(bounds.size.z, 18.0), path + " joins")
				require(bounds.end.y >= 1.25, path + " rails")
			"pier":
				require(bounds.position.y <= -35.2 and is_equal_approx(bounds.end.y, -1.6), path + " footing and bearing")
			"lamp":
				require(bounds.size.y > 6.0, path + " pole")
	if not far:
		require(not model.find_children("*", "CollisionShape3D", true, false).is_empty(), path + " collision")
	return model


func probe(origin: Vector3, target: Vector3, label: String) -> void:
	var query := PhysicsRayQueryParameters3D.create(origin, target - Vector3.UP * 0.1)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	require(not hit.is_empty() and hit.position.distance_to(target) < 0.015, label + str(target))


func _ready() -> void:
	for part in ["span", "ramp", "pier", "lamp"]:
		for far in [true, false]:
			var model := inspect(part, far)
			if model == null:
				continue
			if far:
				model.free()
			else:
				model.position.x = float(["span", "ramp", "pier", "lamp"].find(part)) * 25.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	for x in [-12.45, 0.0, 12.45, 12.55, 25.0, 37.45]:
		var grade := minf(0.0, (12.5 - x) * 0.048)
		for z in [-6.98, -5.25, -1.75, 1.75, 5.25, 6.98, -7.02, 7.02, -8.85, 8.85]:
			var y := grade + (0.0 if absf(z) < 7 else (0.16 if absf(z) < 8.7 else 1.32))
			probe(Vector3(x, 3, z), Vector3(x, y, z), "cross section ")
	probe(Vector3(52, 0, 0), Vector3(52, -33, 0), "footing ")
	probe(Vector3(75.19, 1, 0), Vector3(75.19, 0.55, 0), "lamp base ")
	for fault in faults:
		print(fault)
	print("WEST_OX_BRIDGE: ", "PASS" if faults.is_empty() else "FAIL")
	get_tree().quit(0 if faults.is_empty() else 1)
