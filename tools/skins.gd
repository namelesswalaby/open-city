extends Node
## Check: people's skins are shaped on other threads (core/human_geometry.gd ask/done/take, core/figure.gd
## _skin_waits), come out exactly as the main thread shapes them, and nothing breaks when people are
## taken away, hurt or looked at while theirs is still being shaped.
##     godot --headless --path . res://tools/skins.tscn -- --solo --map=base:region --no-capture
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/skins.tscn -- --solo --map=base:region --no-capture --skins-worn
## The first needs no window: every design on threads against the main thread, vertex for vertex, and ROUNDS rounds
## of skins wanted at once, some waited for and some left. The second (--skins-worn, a window: a headless machine dresses
## nobody) puts people out in rounds, frees some, throws some down, takes an arm off some, all while their skins wait.
## Verdicts: SKINS: PASS or FAIL. --skins-break=main (shaped on the main thread, as before) must FAIL both.
const Geometry := preload("res://core/human_geometry.gd")
const ROUNDS := 25
var main: Node
var failed := false
var worn := OS.get_cmdline_user_args().has("--skins-worn")


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func check(ok: bool, what: String) -> void:
	print("SKINS %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed = true


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if worn:
		if DisplayServer.get_name() == "headless":
			check(false, "--skins-worn needs a window: a headless machine dresses nobody")
		else:
			await _worn()
	else:
		_same()
		await _rounds()
	print("SKINS: FAIL" if failed else "SKINS: PASS")
	main.quit_quietly()


# --- as the main thread shapes them ---

func _arrays_of(design: Dictionary) -> Array:
	var out := []
	for level in ["near", "far"]:
		out.append((design[level] as ArrayMesh).surface_get_arrays(0))
	for key in design.keys():
		if not key in ["near", "far"]:
			out.append([key, design[key]])
	return out


func _wants() -> Array:
	var folder: String = Mods.dir_of("base").path_join("models/people")
	var config: Dictionary = Mods.data("figures")["base:person"]["human_rig"]
	var out := [[folder, 0, {}, true], [folder, 0, {}, false]]
	var pieces = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("pieces.json")))
	for piece in (pieces.parts.keys() as Array).slice(0, 4):
		out.append([folder, 0, {"hair": piece}, false])
	for style in range(1, int(config.count) + 1):
		var id := "%02d" % style
		var fit: Array = config.get("shoulder_fit", {}).get(id, [])
		var form := float(config.get("forms", {}).get(id, 0.0))
		out.append([folder, style, {}, false, fit, Vector2(0.12, 0.94), form, Vector3(1.3, 1.2, 1.0) if form > 0.0 else Vector3.ONE, 1.2])
	return out


func _same() -> void:
	Geometry.wait_all()
	Geometry.cache.clear()
	Geometry.wardrobe.clear()
	var before: int = Geometry.stats["threads"]
	var was: bool = Geometry.on_main
	var began := Time.get_ticks_usec()
	var keys: Array = _wants().map(func(w): return Geometry.ask.callv(w))
	var asked := (Time.get_ticks_usec() - began) / 1000.0
	var threads: int = Geometry.stats["threads"] - before
	check(threads == keys.size(), "%d designs asked for, %d given to threads" % [keys.size(), threads])
	while not keys.all(func(k): return Geometry.done(k)):
		OS.delay_msec(2)
	var waited: int = Geometry.stats["waited"]
	var on_threads: Array = keys.map(func(k): return _arrays_of(Geometry.take(k)))
	check(Geometry.stats["waited"] == waited, "none waited for")
	Geometry.cache.clear()
	Geometry.wardrobe.clear()
	Geometry.on_main = true
	began = Time.get_ticks_usec()
	var here: Array = _wants().map(func(w): return _arrays_of(Geometry.load_design.callv(w)))
	var main_ms := (Time.get_ticks_usec() - began) / 1000.0
	Geometry.on_main = was
	var same := 0
	for i in keys.size():
		if on_threads[i] == here[i] and not on_threads[i].is_empty():
			same += 1
		else:
			print("SKINS differs: ", keys[i])
	check(same == keys.size(), "%d of %d the same, vertex for vertex" % [same, keys.size()])
	check(asked < main_ms * 0.25, "asking took the main thread %.1f ms; shaping them there took %.1f ms" % [asked, main_ms])
	Geometry.cache.clear()


func _rounds() -> void:
	var wants := _wants()
	var got := 0
	var empty := 0
	for r in ROUNDS:
		Geometry.cache.clear()
		if r % 3 == 0:
			Geometry.wardrobe.clear()
		wants.shuffle()
		var keys: Array = wants.slice(0, 24).map(func(w): return Geometry.ask.callv(w))
		for i in keys.size():
			match i % 4:
				0, 1:                   # wanted at once, begun or not
					got += 1
					if Geometry.take(keys[i]).is_empty():
						empty += 1
				2:                      # asked for twice: the same job
					Geometry.ask.callv(wants[i])
		await get_tree().process_frame
		for i in range(3, keys.size(), 8):
			got += 1
			if Geometry.take(keys[i]).is_empty():
				empty += 1
		if r % 5 == 4:                  # as a quit does, with skins under way
			Geometry.wait_all()
			check(Geometry.jobs.is_empty() and Geometry._spare.is_empty(), "round %d: none left running" % (r + 1))
	check(empty == 0 and got > 0, "%d skins taken in %d rounds, %d of them empty; the longest wait %.1f ms" % [got, ROUNDS, empty, Geometry.stats["worst_wait_ms"]])
	Geometry.wait_all()
	check(Geometry.take(Geometry.ask("res://nowhere", 3, {})).is_empty(), "a design whose file is missing gives nothing, and no error")


# --- on people, in a window ---

func _put(pick: int, at: Vector3) -> Node:
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	return main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin), "path": [origin, origin + Vector3.FORWARD * 40.0],
		"pick": pick, "nerve": 0.97, "temper": 0.1, "fighter": false, "armed": false, "transient": true})


func _worn() -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var me: Node3D = main.local_player()
	var home := me.global_position + Vector3(8, 0, 0)
	for i in 60:
		await get_tree().process_frame
	# Out of sight: nobody waits, the plain body walks, the skin is put on when it is ready.
	cam.look_at_from_position(home + Vector3(0, 3, 0), home + Vector3(0, 3, 30))
	await get_tree().process_frame
	Geometry.stall_ms = 60
	var waited: int = Geometry.stats["waited"]
	var on_main: int = Geometry.stats["main"]
	var people: Array = []
	for i in 12:
		people.append(_put(9100 + i * 7, home + Vector3((i % 4) * 1.5, 0, -8 - (i >> 2) * 1.5)))
	await get_tree().process_frame
	await get_tree().process_frame
	var waiting := people.filter(func(p): return not p.figure._skin_ask.is_empty()).size()
	check(waiting > 0, "%d of 12 people out of sight wait for a skin while it is shaped" % waiting)
	var plain := people.filter(func(p): return p.figure._skin_ask.is_empty() or _shown(p.figure) > 5).size()
	check(plain == 12, "...and are drawn in their plain bodies meanwhile (%d of 12)" % plain)
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 8000 and people.any(func(p): return is_instance_valid(p) and not p.figure._skin_ask.is_empty()):
		await get_tree().process_frame
	var dressed := people.filter(func(p): return p.figure._skin_ask.is_empty() and p.figure.human != null and _shown(p.figure) == 0).size()
	check(dressed == 12, "all dressed in the end, their plain bodies hidden (%d of 12, %d ms)" % [dressed, Time.get_ticks_msec() - t])
	check(Geometry.stats["waited"] == waited and Geometry.stats["main"] == on_main, "the main thread neither waited for a skin nor shaped one (%d, %d)" % [Geometry.stats["waited"] - waited, Geometry.stats["main"] - on_main])
	for p in people:
		p.queue_free()
	# In sight and near: never seen in the plain body.
	cam.look_at_from_position(home + Vector3(0, 1.6, 6), home + Vector3.UP)
	await get_tree().process_frame
	var seen := _put(9901, home)
	await get_tree().process_frame
	await get_tree().process_frame
	check(seen.figure._skin_ask.is_empty() and seen.figure.human != null, "someone put out in plain view is dressed at once")
	seen.queue_free()
	# Taken away, thrown down, an arm off, while theirs is shaped.
	cam.look_at_from_position(home + Vector3(0, 3, 0), home + Vector3(0, 3, 30))
	var n := 0
	var finished := 0
	for r in ROUNDS:
		Geometry.stall_ms = [0, 5, 20, 45][r % 4]
		Geometry.cache.clear()
		people.clear()
		for i in 8:
			people.append(_put(20000 + r * 131 + i * 17, home + Vector3((i % 4) * 1.6, 0, -8 - (i >> 2) * 1.6)))
			n += 1
		people[0].free()
		people[1].queue_free()
		people[2]._limp.start()
		finished += 1 if people[2].figure._skin_ask.is_empty() and people[2].figure.human != null else 0
		people[3].figure.sever("forearm_l")
		finished += 1 if people[3].figure._skin_ask.is_empty() else 0
		people[4].figure.hold(MeshInstance3D.new())
		await get_tree().physics_frame
		people[5].queue_free()
		for f in 1 + r % 5:
			await get_tree().process_frame
		if is_instance_valid(people[4]) and people[4].figure.human != null and is_instance_valid(people[4].figure.held):
			finished += 1 if (people[4].figure.held as MeshInstance3D).layers != 0 else 0
		for p in people:
			if is_instance_valid(p) and not p.is_queued_for_deletion():
				p.queue_free()
		await get_tree().process_frame
	check(finished == ROUNDS * 3, "%d people in %d rounds, some freed, thrown down or hurt while waiting; %d of %d as they should be" % [n, ROUNDS, finished, ROUNDS * 3])
	Geometry.stall_ms = 30          # and the game quits with skins still being shaped
	Geometry.cache.clear()
	for i in 8:
		_put(50000 + i * 13, home + Vector3((i % 4) * 1.6, 0, -8 - (i >> 2) * 1.6))


# How many of the plain body's own meshes are drawn.
func _shown(f) -> int:
	return f._model.find_children("*", "MeshInstance3D", true, false).filter(func(m): return m.layers != 0).size()
