extends SceneTree
## Run with a renderer at 1920x1080, --script tools/check_west_ox_swamp_preview.gd.
## Keep the original cypress and the branch's street tree in .test/tmp as
## west_ox_swamp_old.glb and west_ox_swamp_street.glb.
const Daylight = preload("res://core/daylight.gd")
const OUT := "res://.test/tmp/west_ox_swamp_"
const NEW := "res://mods/base/models/west_ox_swamp_cypress_a.glb"
var camera := Camera3D.new()
var env := Environment.new()
var light := DirectionalLight3D.new()
var stand := Node3D.new()


func tree(path: String) -> Mesh:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		return null
	var model := doc.generate_scene(state)
	var mesh: Mesh
	for node in model.find_children("*", "MeshInstance3D", true, false):
		if not node.name.ends_with("-colonly"):
			mesh = node.mesh
			break
	model.free()
	return mesh


func plant(mesh: Mesh, position: Vector3) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.position = position
	stand.add_child(instance)


func clear_stand() -> void:
	for node in stand.get_children():
		node.free()


func lighting(hour: float) -> void:
	var rule: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/rules/time_of_day.json"))
	var curve := Daylight.curve(rule)
	var day := Daylight.light(hour, curve)
	env.ambient_light_color = Color(0.10, 0.13, 0.22).lerp(Color(0.52, 0.56, 0.64), day)
	env.background_color = Color("17233c").lerp(Color("a9c6d2"), day)
	light.rotation_degrees = Vector3(-60, 140, 0) if day == 0 else Vector3(-90, -35, 0)
	light.light_color = Color("b4cdff") if day == 0 else Daylight.sun_color(hour, curve)
	light.light_energy = float(curve["moonlight"]) if day == 0 else Daylight.sun_height(hour, curve)


func capture(label: String) -> bool:
	for frame in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	return image != null and image.save_png(OUT + label + ".png") == OK


func measure(mesh: Mesh, label: String) -> void:
	clear_stand()
	for i in 200:
		plant(mesh, Vector3((i % 20 - 9.5) * 6, 0, (i / 20 - 4.5) * 6))
	for frame in 30:
		await process_frame
	await RenderingServer.frame_post_draw
	var start := Time.get_ticks_usec()
	for frame in 120:
		await RenderingServer.frame_post_draw
	var ms := (Time.get_ticks_usec() - start) / 120000.0
	print("CYPRESS 200 ", label, " %.3f ms/frame, %d draws, %d primitives" % [
		ms, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var old := tree(OUT + "old.glb")
	var street := tree(OUT + "street.glb")
	var fresh := tree(NEW)
	if not old or not street or not fresh:
		print("CYPRESS_PREVIEW: FAIL missing model")
		quit(1)
		return
	root.add_child(stand)
	root.add_child(camera)
	root.add_child(light)
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	camera.environment = env
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(240, 240)
	var mud := StandardMaterial3D.new()
	mud.albedo_color = Color("716a50")
	plane.material = mud
	ground.mesh = plane
	root.add_child(ground)
	camera.position = Vector3(0, 4, 18)
	camera.look_at(Vector3(0, 5.3, 0))
	camera.fov = 39
	light.shadow_enabled = true
	for hour in [13.0, 23.0]:
		lighting(hour)
		for mode in ["before", "after", "pair"]:
			clear_stand()
			plant(fresh if mode == "after" else old, Vector3(-3.5, 0, 0))
			plant(fresh if mode == "pair" else street, Vector3(3.5, 0, 0))
			if not await capture("%s_%02d" % [mode, hour]):
				print("CYPRESS_PREVIEW: FAIL capture")
				quit(1)
				return
	lighting(13.0)
	light.shadow_enabled = false
	camera.position = Vector3(0, 84, 76)
	camera.look_at(Vector3(0, 5, 0))
	camera.fov = 48
	for trial in 3:
		await measure(old, "old")
		await measure(fresh, "new")
	print("CYPRESS_PREVIEW: PASS")
	quit()
