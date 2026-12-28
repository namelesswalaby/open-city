## Run with -- --break=solid or -- --break=triangles to exercise the two guards.
extends Node3D

# Godot width, height, depth. The floating mat has no thickness.
const SIZES := {
	"snag_a": Vector3(3, 9, 3),
	"snag_b": Vector3(2, 6, 2),
	"scrub": Vector3(4, 2.4, 4),
	"duckweed": Vector3(6, 0, 6),
	"lodge": Vector3(5, 1.8, 5),
	"johnboat": Vector3(4.2, 0.8, 1.6),
	"rope": Vector3(4, 7, 5),
	"flood_post": Vector3(0.4, 4, 0.4),
}
const LIMITS := {"snag_a": 160, "snag_b": 160, "scrub": 120, "duckweed": 40}
const EPS := 0.005
var faults := 0


func require(ok: bool, message: String) -> void:
	if not ok:
		faults += 1
		print("WEST_OX_SLOUGH: FAIL ", message)


func obstacle(stage: Node3D, shape: Shape3D, at := Vector3.ZERO) -> void:
	var body := StaticBody3D.new()
	var part := CollisionShape3D.new()
	part.shape = shape
	body.add_child(part)
	body.position = at
	stage.add_child(body)


func can_cross() -> bool:
	var walker := CapsuleShape3D.new()
	walker.radius = 0.32
	walker.height = 1.8
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = walker
	query.transform = Transform3D(Basis.IDENTITY, Vector3(0, 0.9, -3.5))
	query.motion = Vector3(0, 0, 7)
	return get_world_3d().direct_space_state.cast_motion(query)[0] == 1.0


func surface(x: float, z: float, start := 10.0) -> float:
	var ray := PhysicsRayQueryParameters3D.create(Vector3(x, start, z), Vector3(x, -0.2, z))
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	return -1.0 if hit.is_empty() else hit.position.y


func imported_solid(path: String, expected: bool) -> void:
	# In an imported checkout, also check Godot turned the suffix into a body.
	var config := ConfigFile.new()
	if not FileAccess.file_exists(path + ".import") or config.load(path + ".import") != OK:
		return
	if not FileAccess.file_exists(config.get_value("remap", "path", "")):
		return
	var packed := load(path) as PackedScene
	require(packed != null, path + " import")
	if packed == null:
		return
	var instance := packed.instantiate()
	var shapes := instance.find_children("*", "CollisionShape3D", true, false)
	require((shapes.size() == 1 and shapes[0].shape != null) if expected else shapes.is_empty(),
			path + " imported collision")
	instance.free()


func inspect(key: String, far: bool) -> void:
	var id := "west_ox_slough_" + key + ("_far" if far else "")
	var path := "res://mods/base/models/" + id + ".glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(path) or doc.append_from_file(path, state) != OK:
		require(false, id + " missing or unreadable")
		return
	imported_solid(path, not far and key != "duckweed")
	var scene := doc.generate_scene(state)
	if scene == null:
		require(false, id + " no scene")
		return
	var stage := Node3D.new()
	add_child(stage)
	var nodes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		nodes.append(scene)
	var bounds := AABB()
	var tris := 0
	var solid := 0
	var draws := 0
	var materials := state.get_materials()
	var args := OS.get_cmdline_user_args()
	for node: MeshInstance3D in nodes:
		var xf := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			xf = parent.transform * xf
			parent = parent.get_parent()
		var mesh := node.mesh
		var faces := xf * mesh.get_faces()
		if node.name == &"solid-colonly":
			solid += faces.size() / 3
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces(faces)
			obstacle(stage, shape)
			continue
		if key == "scrub" and not far and "--break=triangles" in args and not faces.is_empty():
			while faces.size() <= 120 * 3:
				faces.append_array(faces.slice(0, 3))
		if key == "johnboat":
			var colors: PackedColorArray = mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			var hull := false
			var bare := false
			for color in colors:
				hull = hull or color.a > 0.99
				bare = bare or color.a < 0.01
			require(hull and bare, id + " hull and bare trim tint mask")
		var box := xf * mesh.get_aabb()
		bounds = box if tris == 0 else bounds.merge(box)
		tris += faces.size() / 3
		draws += mesh.get_surface_count()
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and materials.has(mat) and mat.resource_name == ("paint" if key == "johnboat" else "painted")
				and mat.albedo_texture != null and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0
				and (not mat.emission_enabled or mat.emission_texture != null), id + " painted surface")
	var size: Vector3 = SIZES[key]
	var foot := 0.02 if key == "duckweed" else 0.0
	require(bounds.size.distance_to(size) < EPS and bounds.get_center().distance_to(
			Vector3.UP * (foot + size.y / 2)) < EPS, id + " bounds " + str(bounds))
	var limit: int = LIMITS.get(key, 300)
	if far:
		limit = mini(limit, 100)
	require(tris > 0 and tris <= limit, "%s triangles %d (limit %d)" % [id, tris, limit])
	require(draws == 1 and materials.size() == 1 and state.json.get("images", []).size() == 1,
			id + " expected one painted sheet, material and surface")
	require(solid == 0 if far or key == "duckweed" else solid > 0, id + " solid-colonly")
	print(id, " triangles=", tris, " solid=", solid, " materials=", materials.size())
	if "--pictures" in args:
		await pictures(scene, key, far)
	scene.free()
	if not far:
		if key == "duckweed" and "--break=solid" in args:
			var barrier := BoxShape3D.new()
			barrier.size = Vector3(1, 1, 0.2)
			obstacle(stage, barrier, Vector3(0, 0.5, 0))
		await get_tree().physics_frame
		await get_tree().physics_frame
		if key == "duckweed":
			require(can_cross(), id + " solid stops a walker")
		elif key == "lodge":
			for i in range(-5, 6):
				require(absf(surface(i * 0.12, 0) - 1.8) < EPS, id + " broken walking surface at %d" % i)
		else:
			var trunk := Vector2(-1.5, -1.9) if key == "rope" else Vector2.ZERO
			require(surface(trunk.x, trunk.y) > 0.15, id + " missing solid at base")
		if key in ["snag_a", "snag_b", "scrub", "lodge", "rope", "johnboat"]:
			require(surface(size.x * 0.48, size.z * 0.48, 2.0 if key == "rope" else 10.0) < 0, id + " solid fills open corner")
		if key == "rope":
			var step := surface(-1.4, -1.25, 1.5)
			require(step > 0.85 and step < 1.05, id + " missing step at " + str(step))
	stage.free()


func _ready() -> void:
	for key: String in SIZES:
		await inspect(key, false)
		await inspect(key, true)
	print("WEST_OX_SLOUGH: PASS" if faults == 0 else "WEST_OX_SLOUGH: FAIL (%d)" % faults)
	get_tree().quit(0 if faults == 0 else 1)


# Optional non-headless run with -- --pictures. Same framing for both meshes.
func pictures(scene: Node3D, key: String, far: bool) -> void:
	var size: Vector3 = SIZES[key]
	var viewport := SubViewport.new()
	viewport.size = Vector2i(960, 800)
	viewport.own_world_3d = true
	viewport.msaa_3d = Viewport.MSAA_4X
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(viewport)
	viewport.add_child(scene)
	for node in scene.find_children("solid-colonly", "MeshInstance3D", true, false):
		node.hide()
	var camera := Camera3D.new()
	viewport.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = maxf(size.y * 1.18, size.x * 1.13)
	var target := Vector3.UP * size.y * 0.5
	var elevation := 0.22 if size.y >= 4 else (1.3 if key == "duckweed" else 0.63)
	camera.position = target + Vector3(0.4, elevation, 1).normalized() * 18
	camera.look_at(target)
	var world := Environment.new()
	world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	camera.environment = world
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	viewport.add_child(sun)
	var water := MeshInstance3D.new()
	water.mesh = PlaneMesh.new()
	water.scale = Vector3(120, 1, 120)
	water.position.y = 0.31 if key == "johnboat" else 0.0
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("345958")
	water.material_override = mat
	viewport.add_child(water)
	var path := ProjectSettings.globalize_path("res://.test/slough/")
	DirAccess.make_dir_recursive_absolute(path)
	for mode in (["far"] if far else ["day", "night"]):
		var night: bool = mode == "night"
		world.ambient_light_color = Color("7292ca") if night else Color("dfeafa")
		world.ambient_light_energy = 0.76 if night else 0.58
		sun.rotation_degrees = Vector3(-38, 128, 0) if night else Vector3(-49, -39, 0)
		sun.light_color = Color("94bbff") if night else Color("ffedcd")
		sun.light_energy = 1.6 if night else 1.62
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var image := viewport.get_texture().get_image()
		require(image.save_png(path + key + "_" + mode + ".png") == OK, key + " picture")
	viewport.remove_child(scene)
	viewport.free()
