extends Node3D

# Front door center and wall plane in local X,Z. All floors are 45 cm above grade.
const HOMES := {
	"shotgun": Vector2(1.05, 5.25),
	"cottage": Vector2(-1.65, 3.6),
	"bungalow": Vector2(0, 4.1),
	"mill": Vector2(1.85, 3.3),
	"trailer_rust": Vector2(-1.4, 1.95),
	"trailer_porch": Vector2(1.6, 2.1),
	"trailer_double": Vector2(-2.1, 3.05),
}
var failed := false


func require(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func inspect_meshes(home: Node, label: String, far: bool) -> void:
	var material: Material
	var outside := 0
	var inside := 0
	for child in home.find_children("*", "MeshInstance3D", true, false):
		var mesh := (child as MeshInstance3D).mesh
		if mesh == null:
			require(false, label + " empty mesh")
			continue
		require(mesh.get_surface_count() == 1, label + " surface count")
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i)
			if material == null:
				material = mat
			require(mat == material and mat is BaseMaterial3D and (mat as BaseMaterial3D).albedo_texture != null,
					label + " expected one painted material")
		var count := int(mesh.get_faces().size() / 3)
		if child.name == &"inside":
			inside += count
		else:
			outside += count
	require(outside > 0 and outside <= (100 if far else 600), label + " exterior budget")
	require((inside == 0) if far else (inside > 0), label + " inside mesh")
	require(home.find_children("*", "CollisionShape3D", true, false).is_empty() == far,
			label + " collision")
	print(label, " outside ", outside, " inside ", inside)


func blocked(a: Vector3, b: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(a, b)
	ray.hit_back_faces = true
	return not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _ready() -> void:
	for key in HOMES:
		for far in [false, true]:
			var label := "west_ox_toad_hop_" + str(key) + ("_far" if far else "")
			var scene := load("res://mods/base/models/" + label + ".glb") as PackedScene
			if scene == null:
				require(false, label + " missing")
				continue
			var home := scene.instantiate()
			add_child(home)
			inspect_meshes(home, label, far)
			if not far:
				await get_tree().physics_frame
				await get_tree().physics_frame
				var door: Vector2 = HOMES[key]
				var at := Vector3(door.x, 0.45, door.y)
				for dx in [-0.5, 0.0, 0.5]:
					for dy in [0.04, 1.0, 2.0]:
						var p := at + Vector3(dx, dy, 0)
						require(not blocked(p + Vector3.BACK * 0.5, p + Vector3.FORWARD * 1.1),
								label + " blocked entry")
				for dx in [-0.85, 0.85]:
					var p := at + Vector3(dx, 1, 0)
					require(blocked(p + Vector3.BACK * 0.2, p + Vector3.FORWARD * 0.4),
							label + " missing wall")
				var floor_point := at + Vector3.FORWARD
				require(blocked(floor_point + Vector3.UP, floor_point + Vector3.DOWN * 0.1),
						label + " missing floor")
			home.free()
	print("WEST_OX_TOAD_HOP: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)
