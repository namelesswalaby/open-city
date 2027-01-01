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
	var root: Node3D
	if "--raw" in OS.get_cmdline_user_args():
		# Inspect the current export directly, including before the editor reimports it.
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(path, state) == OK:
			root = document.generate_scene(state) as Node3D
			var solid := root.find_child("solid-colonly", true, false) as MeshInstance3D
			if solid:
				solid.create_trimesh_collision()
				solid.hide()
	elif ResourceLoader.exists(path):
		var scene := load(path) as PackedScene
		if scene:
			root = scene.instantiate() as Node3D
	if root == null:
		require(false, "Can't load " + path)
		return null
	var materials := {}
	var panes := 0
	var shop := part in ["market", "tackle"] and not far
	var outside := 0
	var inside := 0
	for node in root.find_children("*", "MeshInstance3D", true, false):
		if node.name == "solid-colonly":
			continue
		var mesh: Mesh = node.mesh
		var count := mesh.get_faces().size() / 3
		if node.name == &"inside":
			inside += count
		else:
			outside += count
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as BaseMaterial3D
			require(mat != null and mat.albedo_texture != null, path + " missing paint")
			if shop and node.name == &"glass":
				panes += count
				require(mat != null and mat.resource_name == "glass_clear" and
						mat.transparency in [BaseMaterial3D.TRANSPARENCY_ALPHA, BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS]
						and mat.cull_mode == BaseMaterial3D.CULL_DISABLED, path + " wrong glass")
				continue
			materials[mat] = true
	if shop:
		require(panes == 4, path + " expected two panes")
		check_faces(part, root)
	var limit := 100 if far else (300 if part == "tower" else 600)
	require(materials.size() == 1 and outside > 0 and outside <= limit, path + " material or budget")
	require((inside > 0) == (part in ["market", "tackle", "hall"] and not far), path + " interior")
	var shapes := root.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, path + " collision")
	print(path, " exterior ", outside, " inside ", inside)
	return root

func hits(mesh: MeshInstance3D, point: Vector3, axis: Vector3, underside := false) -> bool:
	if mesh == null:
		return false
	var faces := mesh.mesh.get_faces()
	for i in range(0, faces.size(), 3):
		var a := mesh.transform * faces[i]
		var b := mesh.transform * faces[i+1]
		var c := mesh.transform * faces[i+2]
		if underside and (c-a).cross(b-a).y >= 0:
			continue
		if Geometry3D.segment_intersects_triangle(point - axis * 0.01, point + axis * 0.01, a, b, c) != null:
			return true
	return false

func check_faces(part: String, root: Node3D) -> void:
	var outside := root.find_child("west_ox_strip_" + part, true, false) as MeshInstance3D
	var inside := root.find_child("inside", true, false) as MeshInstance3D
	var glass := root.find_child("glass", true, false) as MeshInstance3D
	for side in [-1, 1]:
		var x: float = side * (3.25 if part == "market" else 2.75)
		require(not hits(outside, Vector3(x, 1.65, 6), Vector3.BACK), part + " blocked street window " + str(x))
		require(not hits(inside, Vector3(x, 1.65, 5.76), Vector3.BACK), part + " blocked room window " + str(x))
		require(hits(glass, Vector3(x, 1.65, 5.88), Vector3.BACK), part + " missing pane " + str(x))
	var bottoms := {"price card": Vector3(0, 1.55, -5.79)} if part == "market" else {
		"fish plaque": Vector3(0, 1.65, -5.75), "lower rack": Vector3(-4.21, 0.35, 0),
		"upper rack": Vector3(-4.21, 1.45, 0)}
	for label in bottoms:
		require(hits(inside, bottoms[label], Vector3.UP, true), part + " missing underside " + label)

func walk(part: String, shop: Node3D) -> void:
	add_child(shop)
	if "--wall" in OS.get_cmdline_user_args():
		var wall := StaticBody3D.new()
		var panel := CollisionShape3D.new()
		var block := BoxShape3D.new()
		block.size = Vector3(1.3, 2.46, 0.24)
		panel.shape = block
		wall.add_child(panel)
		shop.add_child(wall)
		wall.position = Vector3(0, 1.23, 5.88)
	var person := CharacterBody3D.new()
	var body := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.32
	capsule.height = 1.8
	body.shape = capsule
	body.position.y = 0.91
	person.add_child(body)
	shop.add_child(person)
	person.position = Vector3(0, 0.035, 8)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space := get_world_3d().direct_space_state
	var clearance := PhysicsShapeQueryParameters3D.new()
	var opening := BoxShape3D.new()
	opening.size = Vector3(1, 2, 0.6)
	clearance.shape = opening
	clearance.transform = Transform3D(Basis.IDENTITY, Vector3(0, 1.04, 5.9))
	clearance.exclude = [person.get_rid()]
	require(space.intersect_shape(clearance).is_empty(), part + " blocked doorway")
	var walls := [
		[Vector3(-1, 1, 7), Vector3(-1, 1, 5)],
		[Vector3(1, 1, 7), Vector3(1, 1, 5)],
		[Vector3(0, 3, 7), Vector3(0, 3, 5)],
		[Vector3(0, 1, -7), Vector3(0, 1, -5)],
		[Vector3(-6, 1, 0), Vector3(-3, 1, 0)],
		[Vector3(6, 1, 0), Vector3(3, 1, 0)],
		[Vector3(0, 0.6, 2), Vector3(0, 0.6, 0)],
	]
	walls.append([Vector3(-0.85, 1.1, 0.6), Vector3(-0.85, 1.1, 0)])
	if part == "market":
		for z in [-2.4, 1.2]:
			walls.append([Vector3(-5.1, 1, z+1.5), Vector3(-5.1, 1, z)])
	else:
		walls.append([Vector3(4.1, 1, -4.7), Vector3(4.1, 1, -5.3)])
	for segment in walls:
		var ray := PhysicsRayQueryParameters3D.create(segment[0], segment[1])
		ray.exclude = clearance.exclude
		require(not space.intersect_ray(ray).is_empty(), part + " missing solid from " + str(segment[0]))
	var route := [Vector2(0, 2), Vector2(-2, 2), Vector2(-2, -2), Vector2(2, -2),
			Vector2(2, 2), Vector2(0, 2), Vector2(0, 8)]
	var distance := 0.0
	for corner in route:
		var delta := Vector3(corner.x, person.position.y, corner.y) - person.position
		var steps := ceili(delta.length() / 0.1)
		for step in steps:
			if person.move_and_collide(delta / steps):
				require(false, part + " walk blocked at " + str(person.position))
				shop.free()
				return
			distance += delta.length() / steps
			# Sample the floor at the step's midpoint. A ray exactly on the
			# threshold can miss the last triangle through rounding alone.
			var sample := person.position - delta / (2 * steps)
			if absf(sample.z) < 6:
				var floor_ray := PhysicsRayQueryParameters3D.create(sample, sample - Vector3.UP * 0.06)
				floor_ray.exclude = clearance.exclude
				require(not space.intersect_ray(floor_ray).is_empty(), part + " missing floor at " + str(sample))
	print(part, " sidewalk to sidewalk ", roundi(distance), " m")
	shop.free()

func preview(part: String, shop: Node3D) -> void:
	var model := "west_ox_strip_" + part
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/data/" + model + "_lit.json"))
	var lit: Dictionary = data.models[model].lit
	var mask := Image.create(lit.image[0], lit.image[1], false, Image.FORMAT_L8)
	for rect in lit.windows:
		mask.fill_rect(Rect2i(rect[0], rect[1], rect[2]-rect[0], rect[3]-rect[1]), Color.WHITE)
	var window_mask := ImageTexture.create_from_image(mask)
	mask.fill(Color.BLACK)
	for room in lit.rooms:
		for rect in room:
			mask.fill_rect(Rect2i(rect[0], rect[1], rect[2]-rect[0], rect[3]-rect[1]), Color.WHITE)
	var room_mask := ImageTexture.create_from_image(mask)
	var rig := Node3D.new()
	add_child(rig)
	rig.add_child(shop)
	var pavement := MeshInstance3D.new()
	var slab := BoxMesh.new()
	slab.size = Vector3(40, 0.2, 40)
	pavement.mesh = slab
	pavement.position.y = -0.1
	rig.add_child(pavement)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	rig.add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.shadow_enabled = true
	rig.add_child(sun)
	var camera := Camera3D.new()
	rig.add_child(camera)
	camera.current = true
	var phase := "after" if shop.find_child("inside", true, false) else "before"
	for night in [false, true]:
		sky.environment.background_color = Color("192539" if night else "b5d3e0")
		sky.environment.ambient_light_color = Color("566583" if night else "ffe9d3")
		sky.environment.ambient_light_energy = 0.45 if night else 0.65
		sun.light_energy = 0.14 if night else 0.95
		for node in shop.find_children("*", "MeshInstance3D", true, false):
			if node.name in ["solid-colonly", "glass"]:
				continue
			var mat: BaseMaterial3D = node.mesh.surface_get_material(0).duplicate()
			mat.emission_enabled = night
			mat.emission_texture = room_mask if node.name == "inside" else window_mask
			mat.emission = Color(lit.lamp)
			mat.emission_energy_multiplier = lit.power * (0.55 if node.name == "inside" else 1.0)
			node.material_override = mat
		for view in ["street", "door"]:
			camera.position = Vector3(2.6, 1.65, 15) if view == "street" else Vector3(0, 1.6, 6.7)
			camera.look_at(Vector3(0, 2.1, 6) if view == "street" else Vector3(0, 1.25, 0))
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			var path := "res://.test/strip/%s_%s_%s_%s.png" % [part, phase, view, "2300" if night else "day"]
			require(get_viewport().get_texture().get_image().save_png(path) == OK, "Missing " + path)
	rig.free()

func _ready() -> void:
	var hall: Node3D
	for part in PARTS:
		for far in [false, true]:
			var root := inspect(part, far)
			if root == null:
				continue
			if part in ["market", "tackle"] and not far:
				if "--preview" in OS.get_cmdline_user_args():
					await preview(part, root)
				else:
					await walk(part, root)
			elif part == "hall" and not far:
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
