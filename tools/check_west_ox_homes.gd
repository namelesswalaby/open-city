extends Node3D

# Half depth, finished floor, front door centers.
const PLANS := {
	"duplex": [4.5, 0.15, [-1.5, 1.5]],
	"trailer": [2.0, 0.45, [-2.0]],
	"laundromat": [4.0, 0.08, [2.5]],
}
var failures := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		print("FAIL ", what)


func hit(a: Vector3, b: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(a, b)
	return not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _ready() -> void:
	for kind in PLANS:
		for suffix in ["", "_far"]:
			var id := "west_ox_homes_%s%s" % [kind, suffix]
			var path := "res://mods/base/models/%s.glb" % id
			if not ResourceLoader.exists(path):
				check(false, id + " missing")
				continue
			var scene := load(path) as PackedScene
			if scene == null:
				check(false, id + " load")
				continue
			var model := scene.instantiate()
			add_child(model)
			var far: bool = suffix != ""
			var meshes := model.find_children("*", "MeshInstance3D", true, false)
			check(meshes.size() == (1 if far else 2), id + " mesh count")
			var paint: Material
			for part in meshes:
				var mesh: Mesh = part.mesh
				check(mesh.get_surface_count() == 1, id + " surface")
				var mat := mesh.surface_get_material(0) as BaseMaterial3D
				check(mat != null and mat.albedo_texture != null, id + " sheet")
				check(paint == null or paint == mat, id + " shared material")
				paint = mat
				var tris := mesh.get_faces().size() / 3
				print(id, " ", part.name, " ", tris)
				check(tris > 0, id + " empty")
				if part.name != &"inside":
					check(tris <= (100 if far else 600), id + " budget")
			var solids := model.find_children("*", "CollisionShape3D", true, false)
			check(solids.is_empty() == far, id + " collision")
			if not far:
				check(model.find_child("inside", true, false) != null, id + " interior")
				await get_tree().physics_frame
				await get_tree().physics_frame
				var plan: Array = PLANS[kind]
				var z: float = plan[0]
				var floor_y: float = plan[1]
				for door in plan[2]:
					for dx in [-0.49, 0.0, 0.49]:
						for dy in [0.05, 1.0, 2.0]:
							var start := Vector3(door + dx, floor_y + dy, z + 1.8)
							check(not hit(start, start - Vector3(0, 0, 3)), id + " passage")
					var p := Vector3(door, floor_y + 1, z - 1)
					check(hit(p, p - Vector3.UP * 1.1), id + " floor")
					check(hit(p, p + Vector3.UP * 4), id + " ceiling")
					var jamb := Vector3(door + 0.8, floor_y + 1, z + 0.4)
					check(hit(jamb, jamb - Vector3.BACK), id + " jamb")
			model.free()
	print("WEST_OX_HOMES: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
