extends SceneTree
## Development tool: opens the preview scenes (see tools/preview.gd) with none of the game
## running, the way the editor opens them, counts what is in each and saves a picture.
##     godot --path <project> -s tools/preview_look.gd                  every scene in res://preview
##     godot --path <project> -s tools/preview_look.gd -- hangars city  only these
## Pictures go to .test/preview/. Prints one LOOK line per scene and ends with LOOK: PASS or FAIL.
## A scene passes if it loads, holds meshes with triangles in them, carries no scripts, and
## something is drawn in the picture (a good part of it is not sky).

var failed := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var names: Array = Array(OS.get_cmdline_user_args())
	if names.is_empty():
		names = ["city"]
		for f in DirAccess.get_files_at("res://preview/blocks"):
			if f.ends_with(".scn"):
				names.append(f.get_basename())
	var dir := ProjectSettings.globalize_path("res://.test/preview")
	DirAccess.make_dir_recursive_absolute(dir)
	await process_frame
	var numbers: Array = []
	for number in ["oc_snap", "oc_lines", "oc_night"]:
		if ProjectSettings.has_setting("shader_globals/" + number):
			numbers.append(number)
	_say(numbers.size() == 3, "project.godot lists the numbers every material reads (%s), so the materials draw with no game running" % ", ".join(numbers))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.68, 0.82)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.8, 0.8, 0.85)
	env.environment.ambient_light_energy = 0.6
	root.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	root.add_child(sun)
	var cam := Camera3D.new()
	cam.far = 9000.0
	root.add_child(cam)
	cam.current = true
	for scene_name: String in names:
		var path := "res://preview/city.scn" if scene_name == "city" else "res://preview/blocks/%s.scn" % scene_name
		var packed: PackedScene = ResourceLoader.load(path) if ResourceLoader.exists(path) else null
		if packed == null:
			_say(false, "%s: no scene at %s" % [scene_name, path])
			continue
		var inst: Node3D = packed.instantiate()
		root.add_child(inst)
		var meshes := 0
		var triangles := 0
		var lamps := 0
		var scripts := 0
		var box := AABB()
		var first := true
		for n in [inst] + inst.find_children("*", "", true, false):
			if n.get_script() != null:
				scripts += 1
			if n is Light3D:
				lamps += 1
			var tris := 0
			var bounds := AABB()
			if n is MeshInstance3D and n.mesh != null:
				tris = _triangles(n.mesh)
				bounds = n.global_transform * n.mesh.get_aabb()
			elif n is MultiMeshInstance3D and n.multimesh != null and n.multimesh.mesh != null:
				tris = _triangles(n.multimesh.mesh) * n.multimesh.instance_count
				bounds = n.global_transform * n.multimesh.get_aabb()
			else:
				continue
			meshes += 1
			triangles += tris
			box = bounds if first else box.merge(bounds)
			first = false
		var middle := box.get_center()
		var reach: float = minf(maxf(box.size.x, box.size.z), 3600.0)      # (the sea goes on much further than the land)
		if scene_name == "city":
			cam.look_at_from_position(middle + Vector3(-reach * 0.25, reach * 0.55, reach * 0.6), middle, Vector3.UP)
		else:
			cam.look_at_from_position(Vector3(40, 48, 70), Vector3(0, 2, 0), Vector3.UP)
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		image.save_png(dir.path_join(scene_name + ".png"))
		# Is anything drawn? On a coarse grid of the picture, how much is not the sky's colour
		# (a runway or a beach is one flat slab, so counting colours would not do).
		var sky := image.get_pixel(2, 2)
		var drawn := 0
		var looked := 0
		for y in range(0, image.get_height(), 16):
			for x in range(0, image.get_width(), 16):
				var c := image.get_pixel(x, y)
				looked += 1
				if absf(c.r - sky.r) + absf(c.g - sky.g) + absf(c.b - sky.b) > 0.08:
					drawn += 1
		var share := 100.0 * drawn / maxi(looked, 1)
		_say(meshes > 0 and triangles > 0 and scripts == 0 and share >= 8.0,
			"%s: %d meshes, %d triangles, %d lamps, %d scripts, %.0f by %.0f m, %d KB; %.0f%% of the picture is drawn on" % [
				scene_name, meshes, triangles, lamps, scripts, box.size.x, box.size.z, FileAccess.get_file_as_bytes(path).size() / 1024, share])
		root.remove_child(inst)
		inst.free()
	print("LOOK: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	quit()


func _triangles(mesh: Mesh) -> int:
	var total := 0
	for s in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(s)
		if arrays.is_empty():
			continue
		var index = arrays[Mesh.ARRAY_INDEX]
		var verts = arrays[Mesh.ARRAY_VERTEX]
		total += (index.size() if index != null and index.size() > 0 else (verts.size() if verts != null else 0)) / 3
	return total


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("LOOK ", "ok" if ok else "FAIL", ": ", what)
