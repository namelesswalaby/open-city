extends Node
## Check: the arterial road's look (item 282, from walaby's photo of a suburban crossroads).
##     -- --host --arterial --map=base:region --port=N
##     ... --arterial-break=plain   the map's "masts" emptied and the signals stood again: A1 must FAIL
##     ... --arterial-shots         (with a window) pictures into .test/arterial/, each with its frame time
##     ... --arterial-old-look      the look before item 282 (plain posts, the avenue's own lamps), to
##                                  compare frame times with --arterial-shots (A1 and A3 FAIL then)
## What the checks expect is worked out from the text of the files (the map's traffic_lights.masts,
## ways/ways_look.json, districts/*.json), never asked of the code under test.
##   A1 masts    every traffic light post stands the model the map's "masts" rule gives its road (the
##               first entry whose kinds hold the way's kind and whose min_width it reaches; a post on
##               no way, or none fitting, the plain post), and at least one post wears a mast arm
##   A2 lamps    the mast posts' lamps are lit by the same rule as the plain posts': every set of
##               lights shows exactly one colour (city.signals_shown()), and each mast model carries
##               the three lamp roles
##   A3 poles    avenue pieces in the districts that name "avenue_suburb" are drawn with it, others
##               with "avenue"; both are found on the region; the look's lamps name the utility pole,
##               whose wires reach `every` metres from end to end (so pole meets pole), and the cobra lamp
## Ends with ARTERIAL: PASS or ARTERIAL: FAIL (n).

var main: Node
var failed := 0
var old_look := false
var mast_wanted: Array = []        # the posts the rule gives a mast arm (the pictures pick one, even with the old look)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("ARTERIAL %s: %s" % ["ok" if ok else "FAIL", what])


func _text(rel: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join(rel)))


func _model_file(id: String) -> String:
	return id.trim_prefix("base:")


func run(m: Node) -> void:
	main = m
	var args := Array(OS.get_cmdline_user_args())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	var city = main.city
	var map_text: Dictionary = _text("maps/region.json")
	var masts: Array = (map_text.get("traffic_lights", {}) as Dictionary).get("masts", [])
	old_look = args.has("--arterial-old-look")
	if old_look:                        # (for the frame times: the plain posts and the avenue's own lamps, as before item 282)
		city.ways.look_of("avenue")
		city.ways._looks["avenue_suburb"] = city.ways._looks["avenue"]
	if args.has("--arterial-break=plain") or old_look:
		city.map["traffic_lights"]["masts"] = []
		city._stand_signals()
		await get_tree().process_frame

	# A1: which model each post wears.
	var wrong: Array = []
	var by_model := {}
	var posts: Array = get_tree().get_nodes_in_group("traffic_lights")
	for node: Node in posts:
		var bits := str(node.name).split(" ")      # "Light jx jy from nx ny"
		var j := Vector2i(int(bits[1]), int(bits[2]))
		var n := Vector2i(int(bits[4]), int(bits[5]))
		var w = city.way_of(n, j)
		var want := ""
		if w != null:
			for ms: Dictionary in masts:
				var kinds: Array = ms.get("kinds", [])
				if (kinds.is_empty() or kinds.has(str(w["kind"]))) and float(w["width"]) >= float(ms.get("min_width", 0.0)):
					want = _model_file(str(ms["model"]))
					break
		var has := _model_file(str(node.get_meta("mast", ""))).get_file()
		if has != "":
			has = "models/" + has
		by_model[has if has != "" else "plain"] = int(by_model.get(has if has != "" else "plain", 0)) + 1
		if want != "":
			mast_wanted.append(node)
		if has != want:
			wrong.append("%s wants '%s' has '%s'" % [node.name, want, has])
	var masted := posts.size() - int(by_model.get("plain", 0))
	_say(wrong.is_empty() and masted > 0 and not posts.is_empty(),
		"A1 %d posts, %s; %d wear the wrong model %s" % [posts.size(), by_model, wrong.size(), wrong.slice(0, 4)])

	# A2: the lamps.
	var shown: Array = city.signals_shown()
	var roles_ok := true
	for ms: Dictionary in masts:
		var model: Node3D = Mods.model(city.model_path(str(ms["model"]), str(city.map.get("mod_dir", Mods.dir_of("base")))))
		var roles := {}
		if model != null:
			for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
				for i in mi.mesh.get_surface_count():
					var mat: Material = mi.mesh.surface_get_material(i)
					if mat:
						roles[str(mat.resource_name)] = true
			model.free()
		if not (roles.has("lamp_red") and roles.has("lamp_amber") and roles.has("lamp_green")):
			roles_ok = false
	_say(roles_ok and not shown.is_empty() and not shown.has(""), "A2 every set of lights shows one colour %s; the mast models carry the three lamp roles: %s" % [shown, roles_ok])

	# A3: the avenues' poles.
	var looks: Dictionary = _text("ways/ways_look.json")
	var suburb: Dictionary = looks.get("avenue_suburb", {})
	var pole_every := 0.0
	var pole_id := ""
	var cobra := false
	for l: Dictionary in suburb.get("lamps", []):
		if str(l.get("model", "")).ends_with("utility_pole.glb"):
			pole_every = float(l.get("every", 0.0))
			pole_id = str(l["model"])
		elif str(l.get("model", "")).ends_with("cobra_lamp.glb"):
			cobra = true
	var span := 0.0
	if pole_id != "":
		var pole: Node3D = Mods.model(city.model_path(pole_id, str(city.map.get("mod_dir", Mods.dir_of("base")))))
		if pole != null:
			var box := AABB()
			for mi: MeshInstance3D in pole.find_children("*", "MeshInstance3D", true, false):
				box = box.merge(mi.get_aabb()) if box.size != Vector3.ZERO else mi.get_aabb()
			span = box.size.x
			pole.free()
	var counts := {}
	var ways = city.ways
	for id in ways.seg_keys.size():
		var w: Dictionary = ways.list[ways.seg_way[id]]
		if str(w["kind"]) != "avenue":
			continue
		var look: String = ways.look_name_at(ways.seg_keys[id][0], ways.seg_keys[id][1])
		counts[look] = int(counts.get(look, 0)) + 1
	_say(int(counts.get("avenue_suburb", 0)) > 0 and int(counts.get("avenue", 0)) > 0 and cobra and pole_every > 0.0 and absf(span - pole_every) < 1.0,
		"A3 avenue stretches by look %s; the utility pole every %.1f m, its wires %.2f m end to end; a cobra lamp: %s" % [counts, pole_every, span, cobra])

	print("ARTERIAL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if args.has("--arterial-shots"):
		await _shots(posts)
	get_tree().quit(0)


## --arterial-shots (with a window): pictures of a mast-arm junction past the old centre, its avenue's
## poles and wires, and Mega Mart's pylon, by day and at night, into .test/arterial/ (the game alone).
func _shots(posts: Array) -> void:
	var city = main.city
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var player: Node3D = main.local_player()
	if player is CharacterBody3D or player is RigidBody3D:
		player.set_physics_process(false)
	var centre := Vector3(-250, 0, -450)
	var far: Node3D = null              # the mast post nearest 450 m out from the circle: past the old centre, on the suburbs' look
	var far_d := INF
	for node: Node3D in posts:
		var d := absf(Vector2(node.global_position.x - centre.x, node.global_position.z - centre.z).length() - 450.0)
		if mast_wanted.has(node) and d < far_d:
			far = node
			far_d = d
	var dir := ProjectSettings.globalize_path("res://.test/arterial")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 3000.0
	city.add_child(cam)
	var views: Array = []
	if far != null:
		var b: Basis = far.global_transform.basis
		var at: Vector3 = far.global_position
		views.append(["01_mast_arm_junction_day", at, at + b.z * 30.0 - b.x * 4.0 + Vector3.UP * 1.7, at - b.x * 4.0 + Vector3.UP * 5.0, 13.0])
		views.append(["02_mast_arm_junction_night", at, at + b.z * 30.0 - b.x * 4.0 + Vector3.UP * 1.7, at - b.x * 4.0 + Vector3.UP * 5.0, 22.5])
		views.append(["03_poles_along_the_avenue", at, at + b.z * 14.0 + b.x * 2.0 + Vector3.UP * 1.7, at + b.z * 80.0 + b.x * 6.0 + Vector3.UP * 5.0, 13.0])
		views.append(["04_pole_close", at, at - b.z * 6.0 + b.x * 3.0 + Vector3.UP * 1.7, at - b.z * 40.0 + b.x * 6.0 + Vector3.UP * 7.0, 13.0])
	var mart := Vector3(8.5 * city.cell_size, 0, -2.5 * city.cell_size)
	for k in city.cells:
		var cell: Dictionary = city.cells[k]
		if str(cell.get("block_id", "")).ends_with("mega_mart"):
			mart = Vector3(k.x * city.cell_size, 0, k.y * city.cell_size)
	views.append(["05_mega_mart_pylon", mart, Vector3.ZERO, Vector3.ZERO, 13.0])
	views.append(["06_mega_mart_pylon_night", mart, Vector3.ZERO, Vector3.ZERO, 22.5])
	for v in views:
		var near: Vector3 = v[1]
		player.global_position = near + Vector3(0, city.surface(near.x, near.z) + 2.0, 0)
		cam.look_at_from_position(near + Vector3(30, 20, 30), near, Vector3.UP)     # (the squares are built round the camera as well)
		cam.current = true
		for i in 240:
			await get_tree().physics_frame
		var eye: Vector3 = v[2]
		var look: Vector3 = v[3]
		if eye == Vector3.ZERO:          # the pylon: found in the built square, seen from the road before it
			var sign: Node3D = null       # (the block's pieces are stood again by the city, under names of its own: found by the tenants' panels)
			for n: Node in get_tree().root.find_children("*", "MeshInstance3D", true, false):
				var mi := n as MeshInstance3D
				if mi.mesh == null or mi.global_position.distance_to(near) > 150.0:
					continue
				for i in mi.mesh.get_surface_count():
					var mat := mi.mesh.surface_get_material(i)
					if mat != null and mat.resource_name == "tenant_0":
						sign = mi
			if sign == null:
				var seen := []
				for n: Node in get_tree().root.find_children("*", "MeshInstance3D", true, false):
					if (n as Node3D).global_position.distance_to(near) < 80.0 and seen.size() < 30:
						var m0: Material = (n as MeshInstance3D).mesh.surface_get_material(0) if (n as MeshInstance3D).mesh != null else null
						seen.append("%s/%s %s" % [n.get_parent().name, n.name, m0.resource_name if m0 else ""])
				_say(false, "picture %s: no pylon found near %s; meshes near: %s; the square %s" % [v[0], near, seen, city.cells.get(Vector2i(roundi(near.x / city.cell_size), roundi(near.z / city.cell_size)), {}).get("root")])
				continue
			var p := sign.global_position
			var face := sign.global_transform.basis.x.normalized()
			eye = p + face * 22.0 + sign.global_transform.basis.z * 8.0 + Vector3.UP * 1.7
			look = p + Vector3.UP * 9.0
		eye.y = maxf(eye.y, city.surface(eye.x, eye.z) + 1.5)
		Rules.set_value("base:time_of_day", float(v[4]))
		cam.look_at_from_position(eye, look, Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/arterial/" % v[0])
		var t0 := Time.get_ticks_usec()
		for i in 120:
			await get_tree().process_frame
		print("ARTERIAL frame %s: %.2f ms a frame over 120 (%s)" % [v[0], (Time.get_ticks_usec() - t0) / 120000.0, "the old look" if old_look else "item 282's look"])
