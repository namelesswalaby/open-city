extends Node3D

const DOT := 2.93
const PLAN := {
	"barracks": Vector2(24, 9), "motor_pool": Vector2(46, 16),
	"warehouse": Vector2(43, 15), "command": Vector2(12, 11),
	"helipad": Vector2(25, 25)
}
var failures := 0

func require(ok: bool, reason: String) -> void:
	if not ok:
		print("FAULT ", reason)
		failures += 1

func _ready() -> void:
	for kind in PLAN:
		for far in [false, true]:
			var label: String = kind + ("_far" if far else "")
			var path := "res://mods/base/models/west_ox_fob_halls_" + label + ".glb"
			if not ResourceLoader.exists(path):
				require(false, label + " missing")
				continue
			var scene := load(path) as PackedScene
			require(scene != null, label + " load")
			if scene == null:
				continue
			var model := scene.instantiate() as Node3D
			add_child(model)
			await get_tree().physics_frame
			await get_tree().physics_frame
			var outside := 0
			var inside := 0
			var material: Material
			var bounds := AABB()
			for part in model.find_children("*", "MeshInstance3D", true, false):
				var mesh: Mesh = part.mesh
				bounds = bounds.merge(part.global_transform * part.get_aabb())
				require(mesh.get_surface_count() == 1, label + " surfaces")
				var mat := mesh.surface_get_material(0) as StandardMaterial3D
				require(mat != null and mat.albedo_texture != null, label + " paint")
				if material == null:
					material = mat
				require(material == mat, label + " shared material")
				if part.name == &"inside":
					inside += mesh.get_faces().size() / 3
				else:
					outside += mesh.get_faces().size() / 3
			print(label, " outside=", outside, " inside=", inside, " bounds=", bounds)
			require(outside > 0 and outside <= (100 if far else 600), label + " budget")
			require((inside > 0) == (not far and kind != "helipad"), label + " rooms")
			var size: Vector2 = PLAN[kind] * DOT
			require(Vector2(bounds.size.x, bounds.size.z).distance_to(size) < 0.1, label + " scale")
			var shapes := model.find_children("*", "CollisionShape3D", true, false)
			require(shapes.is_empty() == far, label + " solids")
			if not far:
				var space := get_world_3d().direct_space_state
				var ground := PhysicsRayQueryParameters3D.create(Vector3.UP, Vector3.DOWN)
				require(not space.intersect_ray(ground).is_empty(), label + " floor")
				if kind != "helipad":
					var lanes := [0.0]
					if kind == "motor_pool":
						lanes = [-54, -36, -18, 0, 18, 36, 54]
					elif kind == "warehouse":
						lanes = [-36, 0, 36]
					for x in lanes:
						var box := BoxShape3D.new()
						box.size = Vector3(6, 4.5, 6) if kind == "motor_pool" or x != 0 else Vector3(1.2, 2.1, 6)
						var query := PhysicsShapeQueryParameters3D.new()
						query.shape = box
						query.transform.origin = Vector3(x, box.size.y / 2 + 0.12, size.y / 2 - 1)
						require(space.intersect_shape(query).is_empty(), label + " blocked at " + str(x))
						query.transform.origin = Vector3(x, box.size.y / 2 + 0.12, -size.y / 2)
						var point := Vector3(x, 1.4, -size.y / 2)
						var ray := PhysicsRayQueryParameters3D.create(point + Vector3.BACK, point + Vector3.FORWARD)
						require(not space.intersect_ray(ray).is_empty(), label + " rear ray " + str(x))
						require(not space.intersect_shape(query).is_empty(), label + " back wall " + str(x))
			model.free()
	print("WEST_OX_FOB_HALLS: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
