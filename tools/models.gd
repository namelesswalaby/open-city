extends Node
## Check: a square's models are read on another thread the first time (item 38; Iteration 158:
## "read a thing's model on another thread the first time", base:bunk 78 ms and base:toilet 49 ms
## once each on the main thread).
##
##   godot --headless --path . -- --host --models --models=thread --map=base:region
##   (headless, models are read on the main thread unless --models=thread: core/mod_loader.gd,
##   _model_switches, says why; with a window they go to the other thread anyway)
##   switches: --models-fault   the other thread gives nothing back (a made fault: M2 must FAIL,
##                              every model having fallen back to the main thread, and counted)
##             --models=main    nothing is sent to another thread, as before item 38 (M2 must FAIL)
##
## M1 the same models: every model file of every mod, read on another thread (Mods._model_job)
##    and on the main thread, gives the same nodes, the same meshes (surfaces, vertices, bounds)
##    and the same colours.
## M2 the loader's own: an extra anchor through the city at 31 m/s and over the country at
##    60 m/s. Models and block scenes were read on another thread, none was read for the first
##    time on the main thread, none fell back, and every square built shows every model it asked
##    for read (nothing built half-made while one was out).
## M3 the fallback: a model and a block scene let go and asked for again with the thread made to
##    fail; each is read on the main thread instead, counted as a fallback, and the model is the
##    same as before.
## Ends MODELS: PASS (n verdicts) or MODELS: FAIL (n of m): <which>.

const BlockScene := preload("res://core/block_scene.gd")

var main: Node
var city: Node
var said := 0
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	print("MODELS at the start: %s; block scenes %s" % [Mods.model_stats, BlockScene.stats])
	_m1()
	await _m2()
	await _m3()
	print("MODELS at the end: %s; block scenes %s; squares waited %d (%d frames)" % [Mods.model_stats, BlockScene.stats, int(city.stats.get("model_waited", 0)), int(city.stats.get("model_waits", 0))])
	print("MODELS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("MODELS %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


## What a model is, as text: its nodes, each mesh's surfaces (vertices, bounds) and colours.
static func _sign(n: Node) -> String:
	if n == null:
		return "null"
	var out: PackedStringArray = []
	var all: Array = [n]
	all.append_array(n.find_children("*", "", true, false))
	for c: Node in all:
		var line := "%s:%s" % [c.name, c.get_class()]
		if c is Node3D:
			line += " %s" % str((c as Node3D).transform)
		if c is MeshInstance3D and (c as MeshInstance3D).mesh:
			var mesh: Mesh = (c as MeshInstance3D).mesh
			line += " aabb %s" % str(mesh.get_aabb())
			for s in mesh.get_surface_count():
				var arrays := mesh.surface_get_arrays(s)
				line += " [%d v, %d i" % [(arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(), (arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).size() if arrays[Mesh.ARRAY_INDEX] != null else 0]
				var mat := mesh.surface_get_material(s)
				if mat is BaseMaterial3D:
					line += " %s" % (mat as BaseMaterial3D).albedo_color.to_html()
				line += "]"
		out.append(line)
	return "\n".join(out)


## Every model file of every mod.
func _files() -> Array:
	var out: Array = []
	for mod in Mods.mods:
		var dir := str(mod["dir"]).path_join("models")
		if not DirAccess.dir_exists_absolute(dir):
			continue
		for f in DirAccess.get_files_at(dir):
			if f.get_extension().to_lower() in ["glb", "gltf"]:
				out.append(dir.path_join(f))
	return out


func _m1() -> void:
	var files := _files()
	var bad: Array = []
	var empty: Array = []
	var thread_ms := 0.0
	for path: String in files:
		# One at a time, the thread's read done before the main thread's (as Mods runs them: two
		# threads making materials at once broke the headless renderer's list of them).
		var job := {"path": path, "fault": false}
		WorkerThreadPool.wait_for_task_completion(WorkerThreadPool.add_task(Mods._model_job.bind(job)))
		var there: Node = job.get("out")
		var here: Node = Mods._model_read(str(job["path"]))
		thread_ms += float(job.get("ms", 0.0))
		if there == null:
			empty.append(str(job["path"]).get_file())
		elif _sign(there) != _sign(here):
			bad.append(str(job["path"]).get_file())
		for n in [there, here]:
			if n:
				n.free()
	_verdict("M1 same models", files.size() >= 20 and bad.is_empty() and empty.is_empty(),
		"%d files, %d differ%s, %d gave nothing on the thread%s; %.1f ms a file there" % [files.size(), bad.size(), (": " + ", ".join(bad.slice(0, 5))) if not bad.is_empty() else "", empty.size(), (": " + ", ".join(empty.slice(0, 5))) if not empty.is_empty() else "", thread_ms / maxf(1.0, files.size())])


func _m2() -> void:
	var before: Dictionary = Mods.model_stats.duplicate()
	var scenes: Dictionary = BlockScene.stats.duplicate()
	var main_paths := Mods.model_main_paths.size()
	var seen := {}
	var half: Array = []
	var asked := 0
	for leg in [[Vector3(-3300.0, 0.0, -550.0), 31.0, 14.0], [Vector3(4500.0, 0.0, 6050.0), 60.0, 10.0]]:
		var at: Vector3 = leg[0]
		var t := 0.0
		while t < float(leg[2]):
			var dt := get_physics_process_delta_time()
			at.x += float(leg[1]) * dt
			city.extra_anchors = [city.ground(Vector3(at.x, 2.0, at.z))]
			t += dt
			await get_tree().physics_frame
			# Each square being built past its heights: every model it asked for is back before its ground.
			for k: Vector2i in city._up.keys():
				var cell = city.cell_at(k)
				if cell == null or not cell.has("building"):
					continue
				var b: Dictionary = cell["building"]
				if int(b["stage"]) > city.BUILD_PIECES.find("ground"):
					if not seen.has(k):
						seen[k] = true
						asked += (b.get("models", []) as Array).size()
					for p: String in b.get("models", []):
						if not Mods._models.has(p):
							half.append("%s %s" % [k, p.get_file()])
	city.extra_anchors = []
	var thread := int(Mods.model_stats["thread"]) - int(before["thread"]) + int(BlockScene.stats["thread"]) - int(scenes["thread"])
	var on_main := int(Mods.model_stats["main"]) - int(before["main"]) + int(BlockScene.stats["main"]) - int(scenes["main"])
	var fell := int(Mods.model_stats["fallback"]) - int(before["fallback"]) + int(BlockScene.stats["fallback"]) - int(scenes["fallback"])
	var waited := int(Mods.model_stats["waited"]) - int(before["waited"]) + int(BlockScene.stats["waited"]) - int(scenes["waited"])
	var named: Array = Mods.model_main_paths.slice(main_paths).map(func(p): return str(p).get_file())
	_verdict("M2 the loader's own", thread >= 1 and on_main == 0 and fell == 0 and half.is_empty() and seen.size() >= 40,
		"%d squares past their ground, %d models asked for by them; read on another thread %d (models %d, %.1f ms each there; block scenes %d), first read on the main thread %d%s, fell back %d (%.1f ms there), waited for on the main thread %d; built with one still out %d%s" % [
			seen.size(), asked, thread, int(Mods.model_stats["thread"]) - int(before["thread"]),
			(float(Mods.model_stats["thread_ms"]) - float(before["thread_ms"])) / maxf(1.0, int(Mods.model_stats["thread"]) - int(before["thread"])),
			int(BlockScene.stats["thread"]) - int(scenes["thread"]), on_main, (" (" + ", ".join(named.slice(0, 6)) + ")") if not named.is_empty() else "",
			fell, float(Mods.model_stats["fallback_ms"]) - float(before["fallback_ms"]) + float(BlockScene.stats["fallback_ms"]) - float(scenes["fallback_ms"]),
			waited, half.size(), (": " + ", ".join(half.slice(0, 4))) if not half.is_empty() else ""])


func _m3() -> void:
	# A model: the first one held that has a file, let go and asked for again with the thread failing.
	var path := ""
	for p: String in Mods._models:
		if Mods._models[p] != null and p.get_extension().to_lower() == "glb":
			path = p
			break
	var was := _sign(Mods._models.get(path))
	var fell_before := int(Mods.model_stats["fallback"])
	var thread_before := int(Mods.model_stats["thread"])
	var fault := Mods.models_fault
	if path != "":
		Mods._models[path].free()
		Mods._models.erase(path)
	Mods.models_fault = true
	Mods.model_request(path)
	Mods.models_fault = fault
	var frames := 0
	while not Mods.model_ready(path) and frames < 300:
		frames += 1
		await get_tree().physics_frame
	var now := _sign(Mods._models.get(path))
	var model_ok := path != "" and int(Mods.model_stats["fallback"]) == fell_before + 1 and int(Mods.model_stats["thread"]) == thread_before and now == was and now != "null"
	# A block scene, the same way.
	var scene := ""
	for p: String in BlockScene._packed:
		if BlockScene._packed[p] != null:
			scene = p
			break
	if scene == "":
		for mod in Mods.mods:
			var dir := str(mod["dir"]).path_join("blocks")
			if DirAccess.dir_exists_absolute(dir):
				for f in DirAccess.get_files_at(dir):
					if f.get_extension() == "tscn" and scene == "":
						scene = dir.path_join(f)
	var block := {"scene": scene, "pieces": [{}]}
	var sfell := int(BlockScene.stats["fallback"])
	BlockScene._packed.erase(scene)
	Mods.models_fault = true
	BlockScene.request(block)
	Mods.models_fault = fault
	frames = 0
	while not BlockScene.ready(block) and frames < 300:
		frames += 1
		await get_tree().physics_frame
	var scene_ok := scene != "" and int(BlockScene.stats["fallback"]) == sfell + 1 and BlockScene._packed.get(scene) != null
	_verdict("M3 the fallback", model_ok and scene_ok,
		"model %s: fell back %d, read on the thread %d, the same as before %s; block scene %s: fell back %d, loaded %s" % [
			path.get_file(), int(Mods.model_stats["fallback"]) - fell_before, int(Mods.model_stats["thread"]) - thread_before, now == was,
			scene.get_file(), int(BlockScene.stats["fallback"]) - sfell, BlockScene._packed.get(scene) != null])
