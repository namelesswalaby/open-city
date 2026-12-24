extends SceneTree
# PC checker: switch one script's physics off at a time and count the step (not game code). See slow_spot_bisect.md.
#   godot --path <copy> --windowed --resolution 1920x1080 -s res://tools/slow_spot_bisect.gd -- --host --map=base:region --time=13 --weather=clear --bisect-out=<folder>
const SPOT := Vector2(-6343, 7800)
const OPEN := Vector2(-6900, 7350)
const MAIN6 := Vector2(-7262, 7962)        # the pavement corner of Main (z 7950) and Sixth (x -7250)
const SECS := 120.0


func _initialize() -> void:
	change_scene_to_file("res://core/main.tscn")
	_go()


func _go() -> void:
	var out := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bisect-out="):
			out = a.substr(13)
	var main: Node = null
	while main == null or not main.get("in_game") or main.local_player() == null:
		await physics_frame
		main = current_scene
	print("BISECT in game, version %s" % ProjectSettings.get_setting("application/config/version"))
	DirAccess.make_dir_recursive_absolute(out)
	main.lag_recorder.folder = out + "/"
	main.lag_recorder.player_run = true
	main.lag_recorder.break_top = true                # its own 4 s look would share the marks with ours
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for stand in [["S0", SPOT, ""], ["S1", OPEN, ""], ["S6", MAIN6, ""], ["S2", SPOT, "vehicle.gd"], ["S3", SPOT, "trains.gd"], ["S4", SPOT, "ambient.gd"], ["S5", SPOT, "npc.gd"]]:
		var name: String = stand[0]
		var p: Vector2 = stand[1]
		var off: String = stand[2]
		me.teleport.rpc_id(1, Vector3(p.x, maxf(city.height(p.x, p.y), 0.0) + 1.0, p.y))
		await _wait(45.0)
		var stopped: Array = []
		if off != "":
			stopped = _stop(off)
			await _wait(5.0)
		var sys: Node = load("res://tools/step_systems.gd").new()
		main.add_child(sys)
		await _wait(1.0)
		sys.reset()
		var frames := 0
		var t0 := Time.get_ticks_usec()
		var again := t0
		var steps0 := Engine.get_physics_frames()
		var process_us := 0.0                        # "its scripts and what they put off", the recorder's own, a frame
		var cars := 0.0
		var people := 0.0
		var looks := 0
		var counted := 0
		while Time.get_ticks_usec() - t0 < SECS * 1000000.0:
			await process_frame
			frames += 1
			process_us += float(main.lag_recorder._rest[0])
			if Time.get_ticks_usec() - counted > 1000000:
				counted = Time.get_ticks_usec()
				cars += float(main.lag_recorder._near("vehicles", me.global_position))
				people += float(main.lag_recorder._near("npcs", me.global_position))
				looks += 1
			if off != "" and Time.get_ticks_usec() - again > 1000000:
				again = Time.get_ticks_usec()
				for n in _stop(off):
					if not stopped.has(n):
						stopped.append(n)
		var took := (Time.get_ticks_usec() - t0) / 1000000.0
		var ms: Array = sys.step_ms.duplicate()
		ms.sort()
		var total := 0.0
		for v in ms:
			total += v
		print("BISECT %s %s off=%s (%d nodes): %.2f ms of scripts a step (median %.2f, %d steps), %.1f fps" % [name, p, off if off != "" else "nothing", stopped.size(), total / maxi(1, ms.size()), ms[ms.size() / 2] if not ms.is_empty() else 0.0, ms.size(), frames / took])
		var steps_a_frame := float(Engine.get_physics_frames() - steps0) / maxi(1, frames)
		print("BISECT %s frame %.2f ms mean, %.2f physics steps a frame, process-time scripts %.2f ms a frame, cars near %.1f, people near %.1f" % [name, took * 1000.0 / maxi(1, frames), steps_a_frame, process_us / 1000.0 / maxi(1, frames), cars / maxi(1, looks), people / maxi(1, looks)])
		for row in sys.table().slice(0, 12):
			print("BISECT %s   %s (%d) %.2f ms" % [name, row[0], int(row[1]), float(row[2]) / 1000.0])
		main.remove_child(sys)
		sys.queue_free()
		for n in stopped:
			if is_instance_valid(n):
				n.set_physics_process(true)
	var f := FileAccess.open(out + "/lag_report.txt", FileAccess.WRITE)
	f.store_string(main.lag_recorder.copy_text())
	f.close()
	print("BISECT done, %d lag rows" % main.lag_recorder.rows)
	main.quit_quietly()


func _wait(secs: float) -> void:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		await process_frame


## Turns off the physics step of every node of that script that has one on; returns those it turned off.
func _stop(script_name: String) -> Array:
	var found: Array = []
	for n in root.find_children("*", "Node", true, false):
		var s: Script = n.get_script()
		if s != null and s.resource_path.get_file() == script_name and n.is_physics_processing():
			n.set_physics_process(false)
			found.append(n)
	return found
