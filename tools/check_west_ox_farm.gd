extends Node3D

# Half width and half depth at the wall, excluding the porch.
const PLANS := {
	"house": Vector2(4, 5),
	"ranch": Vector2(6, 4),
	"pole_barn": Vector2(7, 11),
	"corn_crib": Vector2(2, 4),
	"seed_shed": Vector2(3, 3),
}
var failures := 0


func require(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		print("WEST_OX_FARM: ", detail)


func inspect_model(label: String, far: bool, plan: Vector2) -> AABB:
	var path := "res://mods/base/models/west_ox_farm_%s.glb" % label
	var scene := load(path) as PackedScene if ResourceLoader.exists(path) else null
	if not scene:
		require(false, label + " missing or failed import")
		return AABB()
	var building := scene.instantiate()
	add_child(building)
	var bounds := AABB()
	var surfaces := 0
	var triangles := 0
	var materials := {}
	for item in building.find_children("*", "MeshInstance3D", true, false):
		var mesh := (item as MeshInstance3D).mesh
		var box: AABB = item.global_transform * mesh.get_aabb()
		bounds = box if surfaces == 0 else bounds.merge(box)
		surfaces += mesh.get_surface_count()
		triangles += mesh.get_faces().size() / 3
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as BaseMaterial3D
			require(mat != null and mat.albedo_texture != null, label + " missing paint")
			materials[mat] = true
	require(surfaces == (1 if far else 2), label + " surface count")
	require(materials.size() == 1, label + " material count")
	require(triangles > 0 and triangles <= (100 if far else 600), label + " triangle budget")
	require(bounds.size.x >= plan.x * 2 and bounds.size.z >= plan.y * 2, label + " footprint")
	require((building.find_child("inside", true, false) != null) == (not far), label + " inside")
	var shapes := building.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, label + " collision")
	if not far:
		await get_tree().physics_frame
		await get_tree().physics_frame
		var space := get_world_3d().direct_space_state
		var floor_ray := PhysicsRayQueryParameters3D.create(Vector3.UP, Vector3.DOWN)
		require(not space.intersect_ray(floor_ray).is_empty(), label + " missing floor")
		for x in [-0.5, 0.0, 0.5, plan.x - 0.5]:
			for y in [0.25, 1.0, 2.05]:
				var ray := PhysicsRayQueryParameters3D.create(
					Vector3(x, y, plan.y + 0.5), Vector3(x, y, plan.y - 0.5))
				require(space.intersect_ray(ray).is_empty() == (absf(x) <= 0.5),
					"%s front at %s, %s" % [label, x, y])
	print(label, " triangles=", triangles, " bounds=", bounds)
	building.free()
	return bounds


func _ready() -> void:
	for key in PLANS:
		var near_box := await inspect_model(key, false, PLANS[key])
		var far_box := await inspect_model(key + "_far", true, PLANS[key])
		require(near_box.position.distance_to(far_box.position) < 0.1 and
			near_box.end.distance_to(far_box.end) < 0.4, key + " far silhouette")
	print("WEST_OX_FARM: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
