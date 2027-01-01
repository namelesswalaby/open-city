extends Node
## Development tool: back to the title screen (main.leave_to_title) and the title screen's
## words on playing together. It hangs on the root, so it outlives the scene being rebuilt.
##     -- --title              alone: host, change a rule, leave by the options menu's button,
##                             find everything as at the start, host again and play on
##     -- --title=host         two copies: host, wait for a guest, then leave
##     -- --title=guest        two copies: join, and land on the title screen told the host left
##     -- --host --title=hosted   started by the --host switch: leaving must stay at the title
##     -- --title=solo --port=N   single player: the title's first button, with the port already
##                             taken (Host fails, Single player starts), then back and Host
##                             (runs headless too)
##     -- --title=pad          the title and its menus by a controller alone (headless)
##     -- --title=padjoin --port=N   a guest by the pad alone; it starts the host itself (headless)
## Needs a window (but solo). Ends with TITLE: PASS or FAIL.

var mode := ""
var failed := 0
var said := 0                    # checks that ran: a script error stops a check part way, and must not pass
const EXPECT := {"": 4, "host": 1, "guest": 1, "hosted": 1, "kept": 4, "refused": 8, "solo": 4, "desktop": 27, "orbit": 6, "tour": 12, "pad": 9, "padjoin": 1}


func run(m: String) -> void:
	mode = m
	name = "TitleTool"
	await _wait(1.0)
	if mode == "desktop":
		await _desktop()
	elif mode == "pad":
		await _pad()
	elif mode == "padjoin":
		await _pad_join()
	elif mode == "tour":
		await _check_tour()
	elif mode == "orbit":
		await _check_orbit()
	elif mode == "guest":
		await _guest()
	elif mode == "host":
		await _host_then_leave()
	elif mode == "solo":
		await _solo()
	elif mode == "kept":
		await _kept()
	elif mode == "refused":
		await _refused()
	elif mode == "hosted":
		var main: Node = get_tree().current_scene
		await _wait(3.0)
		var was_in: bool = main.in_game
		var binds: int = InputMap.action_get_events("jump").size()
		main.leave_to_title()
		await _wait(3.0)
		var fresh: Node = get_tree().current_scene
		_say(was_in and fresh != main and not fresh.in_game and fresh.start_menu.visible and InputMap.action_get_events("jump").size() == binds,
			"started with --host (in a game: %s); after leaving it stays at the title screen, and jump still has %d bindings, not twice as many (%d)" % [was_in, binds, InputMap.action_get_events("jump").size()])
	else:
		await _alone()
	if said != int(EXPECT.get(mode, 1)):
		_say(false, "%d checks ran, not %d (a script error stopped one?)" % [said, int(EXPECT.get(mode, 1))])
	print("TITLE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## Item 688: a kept world played until the hour, the trains' lateness and a broken lock have moved,
## then left to the title: the file holds them as played, not the reset world's 16:30 and nothing.
## `--title-break=kept` leaves the old way (resets, then reload, the exit write after them): must FAIL.
## Run: --host --world-folder=title688 --title=kept
func _kept() -> void:
	var main: Node = get_tree().current_scene
	await _wait(3.0)
	var ws: Node = main.world_save
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 21.25)
	Net.share("trains", {"test": [[0, 12.5]]})
	Net.share("hours_broken", {"lock688": "shop"})
	_say(ws.keep and ws._begun and ws.folder.ends_with("title688/"), "the world is kept in its own folder (%s)" % ws.folder)
	var file: String = ws.folder + "world.json"
	if "--title-break=kept" in OS.get_cmdline_user_args():
		Net.reset()
		Rules.reset()
		get_tree().reload_current_scene()
	else:
		main.leave_to_title()
	await _wait(3.0)
	var d = JSON.parse_string(FileAccess.get_file_as_string(file))
	var ok: bool = d is Dictionary
	_say(ok and absf(float(d["clock"]["hour"]) - 21.25) < 0.01, "the file's hour is as played (%s)" % str(d["clock"].get("hour") if ok else "no file"))
	var late = d["trains"].get("late", {}) if ok and d.get("trains") is Dictionary else {}
	_say(late is Dictionary and late.has("test"), "the trains' lateness is as played (%s)" % str(late))
	_say(ok and d.get("hours_broken") is Dictionary and d["hours_broken"].has("lock688"), "the broken shop lock is as played (%s)" % str(d.get("hours_broken") if ok else ""))


## Item 727: leaving to the title refused twice, by the write (a directory where world.json.new goes) and
## by the reload (the scene's path cleared): each time the running game is unchanged and still keeps its world.
## `--title-break=refused` leaves 743's order (saved, reset, then reload): must FAIL.
## Run: --host --world-folder=title727 --title=refused
func _refused() -> void:
	var main: Node = get_tree().current_scene
	await _wait(3.0)
	var ws: Node = main.world_save
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 21.25)
	Net.share("hours_broken", {"lock727": "shop"})
	var broken: bool = "--title-break=refused" in OS.get_cmdline_user_args()
	var tmp: String = ws.folder + "world.json.new"
	DirAccess.make_dir_recursive_absolute(tmp)
	main.leave_to_title()
	await _wait(1.0)
	_say(get_tree().current_scene == main and ws.keep, "a refused write: the same game is running and still keeps its world")
	_say(is_equal_approx(float(Rules.get_value("base:time_of_day", 0.0)), 21.25) and Net.shared.get("hours_broken", {}).has("lock727"), "a refused write: the hour and the lock are as played")
	DirAccess.remove_absolute(tmp)
	var path: String = main.scene_file_path
	main.scene_file_path = ""
	if broken:
		ws.finish_for_title()
		Net.reset()
		Rules.reset()
		get_tree().reload_current_scene()
	else:
		main.leave_to_title()
	await _wait(1.0)
	main.scene_file_path = "res://missing_729.tscn"     # item 729: a non-empty path to a file that is not there
	if broken:
		ws.finish_for_title()
		Net.reset()
		Rules.reset()
		get_tree().change_scene_to_file("res://missing_729.tscn")
	else:
		main.leave_to_title()
	await _wait(1.0)
	_say(get_tree().current_scene == main and ws.keep, "a missing scene file: the same game is running and still keeps its world")
	_say(is_equal_approx(float(Rules.get_value("base:time_of_day", 0.0)), 21.25) and Net.shared.get("hours_broken", {}).has("lock727"), "a missing scene file: the hour and the lock are as played")
	main.scene_file_path = path
	_say(get_tree().current_scene == main and ws.keep, "a refused reload: the same game is running and still keeps its world")
	_say(is_equal_approx(float(Rules.get_value("base:time_of_day", 0.0)), 21.25), "a refused reload: the hour is as played (%s)" % str(Rules.get_value("base:time_of_day", 0.0)))
	_say(Net.shared.get("hours_broken", {}).has("lock727"), "a refused reload: the broken lock is still there")
	ws.changed()
	var before: int = ws.written
	ws.save()
	_say(ws.written == before + 1, "after both refusals the world still saves")


func _click(control: Control, twice := false) -> void:
	await _click_at(control.get_global_rect().get_center(), twice)


func _click_at(point: Vector2, twice: bool) -> void:
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.position = point
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.double_click = twice and down
		get_viewport().push_input(event, true)
	await _wait(0.1)


func _picture(file: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var dir := ProjectSettings.globalize_path("res://.test/desktop")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _check_orbit() -> void:
	var main: Node = get_tree().current_scene
	var desk = main.start_menu
	var city = main.city
	var anchors: Array = city._anchor_list()
	var before := Vector2i(city._up.size(), city._to_build.size())
	# Headless normally skips drawing. Exercise the same camera without advancing streaming.
	var play_view := float(Rules.get_value("base:view_distance", 800.0))
	if "--title-break=reach" in OS.get_cmdline_user_args():
		desk.config.wallpaper_camera.erase("view_limit_m")
	desk._start_view()
	_say(city.shell_within == minf(play_view, 300.0) and (not main.haze or main.haze.view == city.shell_within)
			and Rules.get_value("base:view_distance", 800.0) == play_view, "title limits streaming without changing the rule")
	var cam: Camera3D = desk.camera
	if "--title-break=orbit" in OS.get_cmdline_user_args():
		desk.background.show()
	_say(cam != null and cam.current and not desk.background.visible, "live camera replaces still wallpaper")
	desk._view_time = 0.0
	desk._dolly()
	var start := cam.transform
	desk._view_time = desk._camera_data.hold_s / 2.0
	desk._dolly()
	var shift := cam.position - start.origin
	var curved: bool = not desk._views.is_empty() and desk._views[0].get("curve_m", 0.0) != 0.0
	_say(shift.length() > 1.0 and (not curved or absf(shift.dot(start.basis.z)) > 0.5)
			and cam.basis.is_equal_approx(start.basis), "title follows a bowed track with a fixed heading")
	var after := Vector2i(city._up.size(), city._to_build.size())
	_say(before == after and anchors == city._anchor_list(), "same anchors, squares built/waiting %s -> %s" % [before, after])
	main._host_solo()
	await _wait(1.0)
	_say(main.in_game and desk.camera == null and not is_instance_valid(cam), "solo releases the title camera")
	_say(city.shell_within == play_view and (not main.haze or main.haze.view == play_view), "play restores the selected view distance")


## Sample the actual dolly, including its bowed ends. Keep a near-plane margin,
## a clear line ahead and space for each actor all the way through the fade.
func _clear_track(desk: Control, city: Node, space: PhysicsDirectSpaceState3D) -> bool:
	var probe := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	probe.shape = ball
	var original: float = desk._view_time
	var clear := not (desk._cast as Array).is_empty()
	var count := 0
	for step in range(81):
		desk._view_time = desk._camera_data.hold_s * step / 80.0
		desk._dolly()
		var pos: Vector3 = desk.camera.position
		if "--title-break=track" in OS.get_cmdline_user_args() and step == 40:
			pos.y = city.height(pos.x, pos.z)
		ball.radius = 0.35
		probe.transform = Transform3D(Basis(), pos)
		var ahead: Vector3 = pos - desk.camera.basis.z * 8.0
		if pos.y - city.height(pos.x, pos.z) < 0.5 or not space.intersect_shape(probe, 1).is_empty() \
				or not space.intersect_ray(PhysicsRayQueryParameters3D.create(pos, ahead)).is_empty():
			print("TITLE obstructed camera ", desk._view_index, " at ", pos)
			clear = false
			break
		for actor in desk._cast:
			ball.radius = 0.7 if actor.radius > 0 else 0.25
			probe.transform = Transform3D(Basis(), actor.body.position + Vector3.UP * 0.95)
			var hit := space.intersect_shape(probe, 1)
			if not hit.is_empty():
				print("TITLE obstructed ", actor.path.kind, " at ", actor.body.position, " by ", hit[0].collider)
				clear = false
				break
		if not clear:
			break
		count += 1
	desk._view_time = original
	desk._dolly()
	print("TITLE track ", desk._view_index, " clear samples ", count, " cast ", desk._cast.size())
	return clear and count == 81


func _check_tour() -> void:
	var main: Node = get_tree().current_scene
	var desk = main.start_menu
	var world_hour := float(Rules.get_value("base:time_of_day", 13.0))
	desk._start_view()
	desk._tick()
	var local := Time.get_time_dict_from_system()
	var expected := float(local.hour) + float(local.minute) / 60.0
	_say(is_equal_approx(main.title_hour, expected) and (DisplayServer.get_name() == "headless" or is_equal_approx(main.night_look._hour, expected))
			and float(Rules.get_value("base:time_of_day", 13.0)) == world_hour, "local lighting at %s leaves world time unchanged" % desk.clock.text)
	var motion := true
	var supported := true
	var clear_stops := 0
	var samples := 0
	for index in range(6):
		var limit := Time.get_ticks_msec() + 30000
		while (desk._view_index != index or desk._fading_in or not main.city.ground_ready(desk._centre)) and Time.get_ticks_msec() < limit:
			await get_tree().process_frame
		_say(desk._view_index == index and main.city.ground_ready(desk._centre), "tour stop %d at %s" % [index, desk._centre])
		await _picture("tour_%d" % index)
		await get_tree().physics_frame
		var space = desk.camera.get_world_3d().direct_space_state
		if index in [1, 3, 4, 5] and _clear_track(desk, main.city, space):
			clear_stops += 1
		for actor in desk._cast:
			if actor.radius > 0:
				continue
			for step in range(41):
				var path: Dictionary = actor.path
				var pos: Vector3 = main.city.ground(Vector3(path.xz[0], 0, path.xz[1]) + actor.velocity * (step * 0.5 - path.at))
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.3, pos - Vector3.UP * 0.3))
				if hit.is_empty() or absf(hit.position.y - pos.y) > 0.15:
					print("TITLE missing footing ",pos," ",hit.get("position"))
					supported = false
				samples += 1
		desk._view_time = desk._camera_data.hold_s * 0.5
		await get_tree().process_frame
		await _picture("dolly_mid_%d" % index)
		desk._view_time = desk._camera_data.hold_s - 1.0
		await get_tree().process_frame
		await _picture("dolly_end_%d" % index)
		# Sample fixed steps so processing order and rendering stalls cannot mask movement.
		desk._view_time = desk._camera_data.hold_s - 0.5
		desk._tour(0.05)
		desk._dolly()
		var before: Vector3 = desk.camera.position
		var alpha: float = desk._fade.color.a
		desk._tour(0.05)
		desk._dolly()
		motion = motion and alpha > 0 and desk._fade.color.a > alpha and before.distance_to(desk.camera.position) > 0.0001
		desk._view_time = desk._camera_data.hold_s
		if index < 5:
			var deadline := Time.get_ticks_msec() + 30000
			while desk._view_index == index and Time.get_ticks_msec() < deadline:
				await get_tree().process_frame
			before = desk.camera.position
			desk._tour(0.05)
			desk._dolly()
			motion = motion and desk._fading_in and desk._fade.color.a < 1 and before.distance_to(desk.camera.position) > 0.0001
	_say(clear_stops == 4, "all four Oxgate tracks and casts clear")
	_say(motion, "camera keeps moving throughout the fades")
	_say(supported and samples > 0, "footing along pedestrian routes (%d samples)" % samples)
	var until := Time.get_ticks_msec() + 10000
	while desk._fade.color.a == 0 and Time.get_ticks_msec() < until:
		await get_tree().process_frame
	var mid_fade: bool = desk._fade.color.a > 0
	main._host_solo()
	await _wait(1.0)
	_say(main.title_hour < 0.0 and (DisplayServer.get_name() == "headless" or is_equal_approx(main.night_look._hour, fposmod(float(Rules.get_value("base:time_of_day", 13.0)), 24.0))), "play restores world lighting")
	_say(mid_fade and main.in_game and desk.camera == null and desk._cast.is_empty() and main.city.extra_anchors.is_empty(), "solo during fade clears title streaming")


## The Start menu by the mouse, as a player finds it: one click, everything in it, and away again.
## `--title-break=start` leaves its button wanting a double-click, as it did until 2026-12-27: must FAIL.
const APPS := ["servers", "game", "mods", "radio", "court"]


func _item(desk, id: String) -> Button:
	return desk.menu.find_child("Start" + id.capitalize(), true, false)


func _inside(desk, id: String) -> bool:
	var win: Control = desk.windows[id]
	return desk.active == id and win.visible and not desk.menu.visible and _held() != null and win.is_ancestor_of(_held()) \
			and desk.tasks.has(id) and desk.tasks[id].text == _item(desk, id).text


func _back_on_start(desk, id: String) -> bool:
	return desk.active == "" and not desk.windows[id].visible and not desk.tasks.has(id) and _held() == desk.shortcuts.start


func _key(key: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = key
		event.pressed = down
		get_viewport().push_input(event, true)
	await _wait(0.1)


func _choose(desk, id: String, pad: bool) -> void:
	var item := _item(desk, id)
	if pad:
		await _tap("a")
	else:
		await _key(KEY_ENTER)
	for i in APPS.size() + 1:
		if _held() == item:
			break
		if pad:
			await _tap("down")
		else:
			await _key(KEY_DOWN)
	if _held() == item:
		if pad:
			await _tap("a")
		else:
			await _key(KEY_ENTER)


func _start_menu(desk) -> bool:
	var main: Node = get_tree().current_scene
	var start: Button = desk.shortcuts.start
	if "--title-break=start" in OS.get_cmdline_user_args():
		for link in start.toggled.get_connections():
			start.toggled.disconnect(link.callable)
		desk._bind_shortcut(start, "start")
	await _click(start)
	var box: Rect2 = desk.menu.get_global_rect()
	_say(desk.menu.visible and start.button_pressed and desk.tasks.is_empty() and absf(box.end.y - desk.bar.get_global_rect().position.y) < 2.0 \
			and desk.get_global_rect().encloses(box), "one click on Start raises its menu from the taskbar, with no task (menu %s, up %s, button down %s, tasks %s, bar at %.0f, desktop %s)" % [box, desk.menu.visible, start.button_pressed, desk.tasks.keys(), desk.bar.get_global_rect().position.y, desk.get_global_rect()])
	if not desk.menu.visible:
		return false
	await _picture("start_menu")
	if DisplayServer.get_name() == "headless":
		# The headless driver ignores --resolution. Resize the root as tools/fit.gd does.
		var window := get_window()
		var original := window.size
		var sizes := [Vector2i(1280, 720), Vector2i(640, 360)]
		if window.min_size != Vector2i.ZERO:
			sizes.append(window.min_size)
		var fits := true
		for target in sizes + [original]:
			window.size = target
			for frame in 3:
				await get_tree().process_frame
			var screen: Rect2 = desk.get_global_rect()
			box = desk.menu.get_global_rect()
			print("TITLE window ", window.size, " desktop ", screen, " menu ", box)
			fits = fits and window.size == target and screen.encloses(box) \
					and absf(box.end.y - desk.bar.get_global_rect().position.y) < 2.0
		_say(fits, "the Start menu fits above the taskbar at each window size")
	else:
		_say(desk.get_global_rect().encloses(box), "the Start menu fits in the window")
	var items: Array = desk.menu.find_children("Start*", "Button", true, false)
	var wanted: Array = desk.config.start_menu.filter(func(e): return e is Dictionary).map(func(e): return e.label)
	_say(items.map(func(b): return b.text) == wanted and wanted.size() >= 9 and items.all(func(b): return b.icon != null), "it holds %s, each with its picture" % ", ".join(wanted))
	var pictures := {}
	var shared := []
	if "--title-break=shared" in OS.get_cmdline_user_args():
		_item(desk, "game").icon = _item(desk, "solo").icon
	for item in items:
		if item.icon == null:
			continue
		var pixels: PackedByteArray = item.icon.get_image().get_data()
		if pictures.has(pixels):
			shared.append("%s and %s" % [pictures[pixels], item.text])
		pictures[pixels] = item.text
	_say(shared.is_empty(), "each Start entry has its own picture (shared: %s)" % ", ".join(shared))
	await _click(start)
	var shut: bool = not desk.menu.visible and not start.button_pressed
	# A click outside the menu must still reach the task under it.
	desk.open_app("game")
	desk.minimize("game")
	await _click(start)
	var again: bool = desk.menu.visible
	var task: Button = desk.tasks.game
	var clear: bool = not desk.menu.get_global_rect().intersects(task.get_global_rect())
	await _click(task)
	_say(shut and again and clear and not desk.menu.visible and desk.active == "game" and desk.windows.game.visible, "Start again puts it away; so does a click on a task, which still restores its window")
	desk.close_app("game")
	var opens: Array = []
	for id in APPS:
		await _click(start)
		var item := _item(desk, id)
		if id == "radio" and "--title-break=click" in OS.get_cmdline_user_args():
			# Require a double-click here alone, then restore the normal handler for the keys.
			var action: Callable = item.pressed.get_connections()[0].callable
			var twice := func(event: InputEvent):
				if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.double_click:
					action.call()
			item.pressed.disconnect(action)
			item.gui_input.connect(twice)
			desk.set_process_input(false)
			await _click(item)
			desk.set_process_input(true)
			item.gui_input.disconnect(twice)
			item.pressed.connect(action)
		else:
			await _click(item)
		var inside := _inside(desk, id)
		await _tap("b")
		if inside and _back_on_start(desk, id):
			opens.append(id)
	await _click(start)
	await _click(desk.menu.find_child("StartOptions", true, false))
	if main.options_panel.visible and not desk.menu.visible:
		opens.append("options")
		main.options_panel.hide()
	await _click(start)
	await _click(desk.menu.find_child("StartHelp", true, false))
	if main.howto.visible_now() and not desk.menu.visible:
		opens.append("help")
		main.howto.hide_card()
	_say(opens.size() == 7, "one click opens each of its seven windows, the five tasks focused inside and back on Start after B (%s)" % ", ".join(opens))
	# Run the menu handler and catch the request that would end the test.
	var quit := _item(desk, "quit")
	var presses := []
	desk._shut_down = func(): presses.append(true)
	await _click(start)
	await _click(quit)
	_say(presses.size() == 1 and not desk.menu.visible, "one click presses Shut Down once (quit intercepted)")
	return true


func _desktop() -> void:
	if DisplayServer.get_name() != "headless":
		await _wait(7.0)
	var desk = get_tree().current_scene.start_menu
	print("TITLE save folder before: ", desk.save_dir_before)
	print("TITLE save folder after: ", desk.save_dir_after)
	_say(desk.save_dir_before == desk.save_dir_after and desk.save_dir_after == OS.get_user_data_dir()
			and ProjectSettings.get_setting("application/config/name") == "Open City", "save folder stays with the original project name")
	if "--title-break=name" in OS.get_cmdline_user_args():
		_item(desk, "game").text = "Open City"
	_say(desk.config.icons.is_empty() and desk.column.get_child_count() == 0 and desk.shortcuts.size() == 1 and desk.shortcuts.has("start"),
			"no desktop icons at boot (shortcuts: %s)" % [desk.shortcuts.keys()])
	_say(desk.active == "" and desk.tabs.get_child_count() == 0 and desk.shortcuts.start.has_focus()
			and desk.windows.values().all(func(w): return not w.visible), "boots with only the taskbar and the focus on Start")
	await _picture("desktop")
	if not await _start_menu(desk):
		return
	var label: String = _item(desk, "radio").text.strip_edges()
	if "--title-break=dial" in OS.get_cmdline_user_args():
		label = "Off the dial 107.3"
	var music: AudioStreamPlayer = desk._music
	var has_mod: bool = get_tree().current_scene.radio.stations.has("namelesswalaby:low_light")
	var expected := "idle_process.mp3" if has_mod else "idle_process.ogg"
	_say(music != null and music.playing and music.bus == "RadioMusic" and music.stream.get("loop") and (music.stream is AudioStreamMP3 if has_mod else music.stream is AudioStreamOggVorbis),
		"the desktop loops %s on the music bus" % expected)
	var on_dial: Array = get_tree().current_scene.radio.stations.values().map(func(s): return "%.1f" % float(s["dial"]))
	var numbers := RegEx.create_from_string("[0-9]+[.][0-9]+").search_all(label).map(func(n): return n.get_string())
	_say(label != "" and not label.to_lower().contains("claudia") and numbers.all(func(n): return n in on_dial), "the radio menu label (%s) names no station that is off the dial (%s)" % [label, ", ".join(on_dial)])
	var opened: Array = []
	var returned: Array = []
	desk.shortcuts.start.grab_focus()
	for id in APPS:
		await _choose(desk, id, false)
		if _inside(desk, id):
			opened.append(id)
			if id == "radio":
				var picker: OptionButton = desk.windows.radio.find_children("*", "OptionButton", true, false)[0]
				var index: int = desk.main.radio.dial.find("base:claude_radio")
				if index >= 0:
					picker.select(index)
					picker.item_selected.emit(index)
					await _picture("radio")
		await _tap("b")
		if _back_on_start(desk, id):
			returned.append(id)
	_say(opened == APPS, "Enter and Down open all five windows focused inside (%s)" % [opened])
	_say(returned == APPS, "B closes each window back onto Start (%s)" % [returned])
	await _click(desk.shortcuts.start)
	await _click(_item(desk, "game"))
	_say(_inside(desk, "game") and desk.tabs.get_child_count() == 1, "one click opens only open-city")
	if desk.active != "game":
		return
	var words := _all_text(desk.windows.game).split("\n")
	var caption: String = _item(desk, "game").text
	_say(caption == "open-city" and desk.tasks.game.text == caption and caption in words
			and caption + " " + desk.main.version_text() + "  -  Sandbox Client" in words
			and desk._strip_title() == caption + " OS 98" and get_window().title == caption,
			"open-city on Start, the task, the game heading, the version bar and the window (Start: %s)" % caption)
	await _picture("game")
	await _click(desk.windows.game.find_child("Minimize", true, false))
	_say(desk.active == "" and not desk.windows.game.visible and desk.tasks.size() == 1, "minimize leaves a task")
	await _click(desk.tasks.game)
	_say(desk.active == "game" and desk.windows.game.visible, "task restores the window")
	await _click(desk.windows.game.find_child("Close", true, false))
	_say(desk.active == "" and desk.tabs.get_child_count() == 0 and desk.shortcuts.start.has_focus(), "close removes the task and returns to Start")
	desk.open_app("game")
	desk.open_app("servers")
	_say(desk.tasks.size() == 2 and not desk.windows.game.visible and desk.windows.servers.visible, "two applications keep two tasks")
	desk.close_app("servers")
	desk.close_app("game")
	await _mod_shortcut(desk)
	await _last_clicks(desk)


func _last_clicks(desk) -> void:
	var main: Node = get_tree().current_scene
	desk.shortcuts.start.grab_focus()
	await _choose(desk, "servers", false)
	var inside := _inside(desk, "servers")
	await _key(KEY_ESCAPE)
	_say(inside and _back_on_start(desk, "servers"), "Escape closes Multiplayer and returns to Start")
	if desk.tasks.has("servers"):
		desk.close_app("servers")
	if "--title-break=repeat" in OS.get_cmdline_user_args():
		desk.set_process_input(false)
	var start: Button = desk.shortcuts.start
	await _click(start)
	await _click(start, true)
	var up: bool = desk.menu.visible
	if not up:
		await _click(start)
	var help := _item(desk, "help")
	var point := help.get_global_rect().get_center()
	await _click(help)
	await _click_at(point, true)
	var card: bool = main.howto.visible_now()
	_say(up and card, "a quick second click leaves Start and How to play open (Start %s, card %s)" % [up, card])
	main.howto.hide_card()
	desk.close_start(true)
	await _click(start)
	var solo := _item(desk, "solo")
	point = solo.get_global_rect().get_center()
	await _click(solo)
	_say(main.in_game and Net.solo and not desk.menu.visible and not desk.visible and main.local_player() != null,
			"one click on Single player starts an offline game and closes Start")
	await _click_at(point, true)
	_say(main.in_game and main.players.get_child_count() == 1, "a quick second click leaves one player in the game")


func _mod_shortcut(desk) -> void:
	# A later mod replaces the whole list. Exercise the same builder after the bare desktop checks.
	var entry := {"id": "mods", "label": "My mods", "icon": "ui/icons/mod_folder.png", "order": 10}
	desk.config.merge({"icons": [entry]}, true)
	desk._add_shortcuts(Mods.dir_of("base"))
	await get_tree().process_frame
	var button: Button = desk.shortcuts.mods
	var art := button.get_child(0) as TextureRect
	var caption: Label = button.get_node("ShortcutLabel")
	if "--title-break=icons" in OS.get_cmdline_user_args():
		art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var box := button.get_global_rect()
	var bounds := caption.get_global_rect()
	_say(desk.column.get_child_count() == 1 and art.texture != null and art.texture.get_size() == Vector2(32, 32) and art.size == Vector2(64, 64) \
			and art.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST and box.encloses(bounds) and box.encloses(art.get_global_rect()) \
			and not bounds.intersects(art.get_global_rect()) and caption.size.x >= caption.get_combined_minimum_size().x \
			and caption.size.y >= caption.get_combined_minimum_size().y and desk.area.get_global_rect().encloses(box),
			"one mod shortcut fits above the taskbar with its nearest-filtered picture and label")
	await _click(button)
	_say(button.has_focus() and desk.active == "" and desk.tasks.is_empty(), "one click selects the mod shortcut without launching")
	await _click(button, true)
	var opened := _inside(desk, "mods")
	await _tap("b")
	_say(opened and button.has_focus() and desk.tasks.is_empty(), "double-click opens the mod folder and B returns to the shortcut")


## Q3: the title and its menus by a controller alone. Pad events only, sent as a pad sends them; the walk over a
## screen puts the focus on a control it has already reached and presses the d-pad from there.
## `--title-break=focus`: the focus is not given back when a window closes: must FAIL.
const PAD := {"up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "a": JOY_BUTTON_A, "b": JOY_BUTTON_B, "start": JOY_BUTTON_START, "rb": JOY_BUTTON_RIGHT_SHOULDER}


func _press(button: String) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = PAD[button]
		e.pressed = down
		e.pressure = 1.0 if down else 0.0
		Input.parse_input_event(e)
		Input.flush_buffered_events()


func _tap(button: String) -> void:
	_press(button)
	await _wait(0.1)


func _held() -> Control:
	var c := get_viewport().gui_get_focus_owner()
	return c if c != null and c.is_visible_in_tree() else null


func _name_of(c: Control) -> String:
	if c == null:
		return "nothing"
	return "%s '%s'" % [c.name if not str(c.name).begins_with("@") else c.get_class(), str(c.get("text")).left(24) if c.get("text") != null else ""]


## Every control in `root` the focus can rest on, those a container keeps to itself too (a number box's field).
func _stops(root: Node, out: Array = []) -> Array:
	if root is Control:
		var c := root as Control
		if not c.visible:
			return out
		if c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree():
			out.append(c)
	for kid in root.get_children(true):
		if not kid is Window:
			_stops(kid, out)
	return out


## Walk with the d-pad from what is focused. Returns [stops never reached, boxes up and down never leave].
func _walk(stops: Array) -> Array:
	var from := _held()
	var seen: Array = [from] if stops.has(from) else []
	var stuck: Array = []
	var next := 0
	while next < seen.size():
		var at: Control = seen[next]
		next += 1
		var left := false
		for way in (["up", "down"] if at is TabContainer or at is TabBar else ["up", "down", "left", "right"]):      # (left and right on the tabs open another tab)
			at.grab_focus()
			var tries := 1 if at is Range else 60          # (a list moves its own mark first; a slider's left and right are its value)
			while _held() == at and tries > 0:
				_press(way)
				tries -= 1
			var to := _held()
			if to != null and to != at:
				left = left or way in ["up", "down"] or stops.size() < 2
				if stops.has(to) and not seen.has(to):
					seen.append(to)
		if not left and stops.size() > 1:
			stuck.append(_name_of(at))
	var missed: Array = stops.filter(func(c): return not seen.has(c)).map(func(c): return _name_of(c))
	if seen.size() > 0:
		seen[0].grab_focus()
	return [missed, stuck]


func _hold(c: Control) -> void:
	c.grab_focus()
	await _wait(0.05)


func _pad() -> void:
	var main: Node = get_tree().current_scene
	var desk = main.start_menu
	if "--title-break=focus" in OS.get_cmdline_user_args():
		desk.set("gives_back", false)
	for quit in desk.find_children("*", "Button", true, false) + main.options_panel.find_children("*", "Button", true, false):
		if quit.text in ["Quit", "Shut Down"]:      # (a press that lands on one is a finding, not the end of this run)
			for link in quit.pressed.get_connections():
				quit.pressed.disconnect(link.callable)
	# P1: the desktop, with one task on the bar.
	var first := _held()
	desk.open_app("game")
	desk.minimize("game")
	desk.shortcuts.start.grab_focus()
	await _wait(0.2)
	var bad: Array = _walk(desk.shortcuts.values() + desk.tasks.values())
	_say(first == desk.shortcuts.start and bad[0].is_empty() and bad[1].is_empty(), "P1 starts on %s; the d-pad reaches the %d desktop buttons and the task (not reached: %s)" % [_name_of(first), desk.shortcuts.size(), bad[0] + bad[1]])
	desk.open_app("game")
	desk.close_app("game")
	# P2, P3, P4: Start itself, then each window by its menu line.
	var outside: Array = []
	var missed: Array = []
	var lost: Array = []
	for id in ["start"] + APPS:
		var win: Control = desk.windows[id]
		if id == "start":
			await _tap("a")
		else:
			await _choose(desk, id, true)
		if not (win.visible and _held() != null and win.is_ancestor_of(_held()) if id == "start" else _inside(desk, id)):
			outside.append("%s: on %s" % [id, _name_of(_held())])
		var stops := _stops(win)
		if not stops.is_empty() and _held() != null and win.is_ancestor_of(_held()):
			bad = _walk(stops)
			for what in bad[0]:
				missed.append("%s: %s not reached" % [id, what])
			for what in bad[1]:
				missed.append("%s: %s not left" % [id, what])
		print("TITLE pad %s: %d stops" % [id, stops.size()])
		await _tap("b")
		if desk.active != "" or win.visible or desk.tasks.has(id) or _held() != desk.shortcuts.start:
			lost.append("%s: '%s' open, on %s" % [id, desk.active, _name_of(_held())])
			if desk.active != "":
				desk.close_app(desk.active)
			desk.shortcuts.start.grab_focus()
	_say(outside.is_empty(), "P2 A opens Start and all five windows with the focus inside (not: %s)" % [outside])
	# A field being typed in (a click does that) must let the d-pad out too.
	desk.open_app("servers")
	for field: LineEdit in [main.port_box.get_line_edit(), main.address]:
		for way in ["up", "down"]:
			field.grab_focus()
			field.edit()
			_press(way)
			if _held() == field or _held() == null:
				missed.append("servers: %s being typed in is not left %s" % [_name_of(field), way])
	desk.close_app("servers")
	_say(missed.is_empty(), "P3 the d-pad reaches every button and leaves every box (not: %s)" % [missed])
	# The radio's list of stations: B closes the list, then the window.
	desk.shortcuts.start.grab_focus()
	await _choose(desk, "radio", true)
	var pick: OptionButton = desk.windows.radio.find_children("*", "OptionButton", true, false)[0]
	pick.grab_focus()
	var station := pick.selected
	await _tap("a")
	await _tap("down")
	await _tap("a")
	var chosen: bool = pick.selected != station and not pick.get_popup().visible and _held() == pick
	await _tap("a")
	var up: bool = pick.get_popup().visible
	await _tap("b")
	_say(chosen and up and not pick.get_popup().visible and desk.active == "radio" and _held() == pick, "P3 the radio's list opens, picks (%s) and closes by B with its window left open ('%s'), the focus on %s" % [chosen, desk.active, _name_of(_held())])
	if desk.active != "":
		desk.close_app(desk.active)
	# P4: a window opened from another one's button.
	for pair in [["Multiplayer", "servers"], ["Mod Manager", "mods"]]:
		desk.open_app("game")
		var opener: Button = null
		for b in desk.windows.game.find_children("*", "Button", true, false):
			if b.text == pair[0]:
				opener = b
		await _hold(opener)
		await _tap("a")
		var was: String = desk.active
		await _tap("b")
		if was != pair[1] or _held() != opener:
			lost.append("%s by '%s': on %s" % [was, pair[0], _name_of(_held())])
		for id in desk.tasks.keys():
			desk.close_app(id)
	_say(lost.is_empty(), "P4 B closes each window and the focus is back on what opened it (not: %s)" % [lost])
	# P5: Options, every tab, and How to play.
	desk.open_app("game")
	var options: Control = main.options_panel
	var options_button: Button = desk.windows.game.find_child("OptionsButton", true, false)
	await _hold(options_button)
	await _tap("a")
	var inside: bool = options.visible and _held() != null and options.is_ancestor_of(_held())
	missed = []
	for tab in options.tabs.get_tab_count():
		var stops := _stops(options)
		print("TITLE pad options %s: %d stops" % [options.tabs.get_tab_title(options.tabs.current_tab), stops.size()])
		if _held() == null or not options.is_ancestor_of(_held()):
			missed.append("tab %d: on %s" % [tab, _name_of(_held())])
			break
		bad = _walk(stops)
		missed.append_array((bad[0] + bad[1]).map(func(w): return "%s: %s" % [options.tabs.get_tab_title(options.tabs.current_tab), w]))
		await _tap("rb")
	await _tap("b")
	_say(inside and missed.is_empty() and not options.visible and desk.active == "game" and _held() == options_button, "P5 Options opens focused (%s), the d-pad reaches all of it (not: %s), B closes it onto %s" % [inside, missed, _name_of(_held())])
	if options.visible:
		options.closed.call()
	var how: Button = desk.windows.game.find_child("HowToButton", true, false)
	var card: Array = []
	for close in ["b", "start", "a"]:
		for way in ["down", "up"]:
			if desk.active != "game":
				desk.open_app("game")
			await _hold(how)
			await _tap("a")
			if not main.howto.visible_now():
				card.append("not opened")
			await _tap(way)
			await _tap(close)
			if main.howto.visible_now() or main.options_panel.visible or desk.active != "game" or _held() != how:
				card.append("%s then %s: card %s, on %s" % [way, close, "up" if main.howto.visible_now() else "away", _name_of(_held())])
			main.howto.hide_card()
			main.options_panel.hide()
	_say(card.is_empty(), "P5 How to play opens and closes by B, Start or A with the focus back on its button (not: %s)" % [card])
	# P6: nothing focused, as after a mouse.
	for id in desk.tasks.keys():
		desk.close_app(id)
	var nothing: Array = []
	for id in ["", "game", "servers", "court"]:
		for way in ["up", "down", "left", "right", "a"]:
			if id != "":
				desk.open_app(id)
			get_viewport().gui_release_focus()
			await _tap(way)
			var root: Control = desk if id == "" else desk.windows[id]
			if _held() == null or not root.is_ancestor_of(_held()) or desk.active != id:
				nothing.append("%s, %s: on %s" % [id if id != "" else "desktop", way, _name_of(_held())])
			if desk.active != "":
				desk.close_app(desk.active)
	desk.open_app("game")
	await _hold(options_button)
	await _tap("a")
	get_viewport().gui_release_focus()
	await _tap("down")
	if _held() == null or not options.is_ancestor_of(_held()):
		nothing.append("options: on %s" % _name_of(_held()))
	options.closed.call()
	for id in desk.tasks.keys():
		desk.open_app(id)
		desk.close_app(id)
	_say(nothing.is_empty(), "P6 with nothing focused the first press focuses something (not: %s)" % [nothing])
	# P7: from the desktop into the game.
	desk.shortcuts.start.grab_focus()
	await _choose(desk, "game", true)
	var early: bool = main.in_game
	await _tap("a")
	await _wait(4.0)
	_say(not early and main.in_game and Net.solo and main.local_player() != null, "P7 Start, open-city, then A on Single player: in the game (%s), alone (%s)" % [main.in_game, Net.solo])


## Q3, the guest: from the desktop to another copy's game by the pad alone, the address already in its box.
## With --title-external-host, start the host separately on the same port.
## `--title-break=address`: the address box is empty: must FAIL.
func _pad_join() -> void:
	var main: Node = get_tree().current_scene
	var desk = main.start_menu
	var args := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--", "--host", "--host-until-alone", "--port=%d" % main._port()]
	var host := -1
	if "--title-external-host" not in OS.get_cmdline_user_args():
		host = OS.create_process(OS.get_executable_path(), args)
	if "--title-break=address" in OS.get_cmdline_user_args():
		main.address.text = ""
	await _tap("a")
	var steps: Array = []
	for want in ["Multiplayer", "Join a game"]:
		for i in range(12):
			if _held() != null and str(_held().get("text")) == want:
				break
			await _tap("down")
		steps.append(_name_of(_held()))
		if want == "Multiplayer":
			await _tap("a")
	var ready_to: bool = desk.active == "servers" and str(steps[1]).contains("Join a game")
	var waited := 0.0
	while ready_to and not main.in_game and waited < 150.0:      # (the host may still be loading: press again, as a player would)
		_press("a")
		var t := 0.0
		while not main.in_game and t < 6.0:
			await _wait(0.2)
			t += 0.2
		waited += t
	await _wait(3.0)
	_say(ready_to and main.in_game and not multiplayer.is_server() and multiplayer.get_peers().has(1) and main.local_player() != null,
		"the pad went by %s and joined the host at %s (in its game: %s, id %d, after %.0f s)" % [steps, main.address.text, main.in_game, multiplayer.get_unique_id(), waited])
	if host > 0 and OS.is_process_running(host):
		OS.kill(host)


func _alone() -> void:
	var main: Node = get_tree().current_scene
	var how := _all_text(main.start_menu)
	_say(main.start_menu.visible and not main.in_game and how.contains("port %d" % Net.PORT) and how.contains("UDP") and how.contains("Leave to the title screen") and main.port_box.value == Net.PORT,
		"the title screen says how to play together: the port (%d, UDP), the address, and the way back" % Net.PORT)
	if DisplayServer.get_name() != "headless":
		var dir := ProjectSettings.globalize_path("res://.test/title")
		DirAccess.make_dir_recursive_absolute(dir)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("title.png"))
	var hook_kids: Array = Hooks.get_children()
	main._host()
	await _wait(4.0)
	var hosted: bool = main.in_game and main.local_player() != null
	Rules.set_value("base:gravity", 3.0)
	Net.share("title_test", 1)
	var changed: bool = float(Rules.get_value("base:gravity", 9.8)) == 3.0 and Net.shared.has("title_test")
	_esc()
	await _wait(0.3)
	var opened: bool = main.options_panel.visible
	main.options_panel.leave.call()
	await _wait(0.5)
	var fresh: Node = get_tree().current_scene
	var waited := 0.0
	while (fresh == null or fresh == main) and waited < 5.0:
		await _wait(0.1)
		waited += 0.1
		fresh = get_tree().current_scene
	await _wait(1.5)
	var new_kids: Array = Hooks.get_children()
	var same_scripts: bool = new_kids.size() == hook_kids.size() and new_kids.size() > 0
	for kid in new_kids:
		same_scripts = same_scripts and not hook_kids.has(kid)
	_say(hosted and changed and opened and fresh != null and fresh != main and not fresh.in_game and fresh.start_menu.visible,
		"hosted a game (%s), changed a rule (%s), opened the options (%s), and their button leads back to the title screen" % [hosted, changed, opened])
	print("TITLE reset: ", Net.shared.keys(), " UI ", Net.ui_open, " gravity restored ", float(Rules.get_value("base:gravity", 0.0)) == 9.8)
	_say(float(Rules.get_value("base:gravity", 0.0)) == 9.8 and Modes.current_id == "" and Net.shared.is_empty() and Net.ui_open \
			and multiplayer.multiplayer_peer is OfflineMultiplayerPeer and same_scripts,
		"back at the title everything is as at the start: gravity %.1f, no mode ('%s'), nothing shared, no link (%s), the mod scripts started again (%d, all new: %s)" % [
			float(Rules.get_value("base:gravity", 0.0)), Modes.current_id, str(multiplayer.multiplayer_peer.get_class()) if multiplayer.multiplayer_peer != null else "none", new_kids.size(), same_scripts])
	fresh._host()
	await _wait(8.0)
	var ambient: Node = null
	for kid in Hooks.get_children():
		if kid.get("walkers") != null:
			ambient = kid
	var people: int = ambient.walkers.size() if ambient != null else 0
	var cars: int = ambient.cars.size() if ambient != null else 0
	_say(fresh.in_game and fresh.local_player() != null and Modes.current_id != "" and people + cars > 0,
		"a second game starts from there: a player, the mode '%s', %d people walking and %d cars driving" % [Modes.current_id, people, cars])


## Single player (item 44): the first button on the title screen, and it starts with the
## port already taken by somebody else (here a server this tool opens on the menu's port).
func _solo() -> void:
	var main: Node = get_tree().current_scene
	var enter := InputEventKey.new()
	enter.keycode = KEY_ENTER
	enter.pressed = true
	get_viewport().push_input(enter, true)
	var release := enter.duplicate() as InputEventKey
	release.pressed = false
	get_viewport().push_input(release, true)
	var buttons: Array = []
	# (Enter on Start raises the Start menu, whose first line is the quickest way in: there are no shortcuts now)
	for c in get_tree().root.find_child("StartSolo", true, false).get_parent().get_children():
		if c is Button:
			buttons.append(c)
	var first: Button = buttons[0] if not buttons.is_empty() else null
	await _wait(0.2)
	_say(first != null and first.text == "Single player" and buttons.size() >= 3 and buttons[1].text == "Multiplayer" and first.has_focus() and first.is_visible_in_tree(),
		"the title's first button is '%s' (then '%s'), and it has the focus" % [first.text if first else "none", buttons[1].text if buttons.size() > 1 else "none"])
	var blocker := ENetMultiplayerPeer.new()
	var blocked: bool = blocker.create_server(main._port(), 2) == OK
	main._host()
	var host_failed: bool = not main.in_game and main.status.text.begins_with("Could not host")
	first.pressed.emit()
	await _wait(4.0)
	var me: Node = main.local_player()
	Net.share("solo_test", 1)
	_say(blocked and host_failed and main.in_game and me != null and Net.solo and multiplayer.multiplayer_peer is OfflineMultiplayerPeer \
			and multiplayer.is_server() and multiplayer.get_unique_id() == 1 and str(me.name) == "1" and multiplayer.get_peers().is_empty() and Net.shared.get("solo_test", 0) == 1,
		"with port %d taken (%s), Host fails (%s) and Single player starts: in a game (%s), a player %s, the offline peer as host (id %d), nobody else, a shared value set (%s)" % [
			main._port(), blocked, host_failed, main.in_game, str(me.name) if me else "none", multiplayer.get_unique_id(), Net.shared.has("solo_test")])
	blocker.close()
	await _wait(1.0)
	_say(not get_tree().paused, "the menu does not pause the world in single player (yet: walaby's to say)")
	main.leave_to_title()
	await _wait(2.0)
	var fresh: Node = get_tree().current_scene
	var waited := 0.0
	while (fresh == null or fresh == main) and waited < 5.0:
		await _wait(0.1)
		waited += 0.1
		fresh = get_tree().current_scene
	var back_solo: bool = Net.solo
	fresh._host()
	await _wait(3.0)
	_say(fresh != main and not back_solo and fresh.in_game and not Net.solo and multiplayer.multiplayer_peer is ENetMultiplayerPeer,
		"back at the title single player is over (%s), and Host a game hosts on the network again (%s)" % [not back_solo, multiplayer.multiplayer_peer.get_class()])


func _host_then_leave() -> void:
	var main: Node = get_tree().current_scene
	main._host()
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 30.0:
		await _wait(0.2)
		waited += 0.2
	var met: bool = not multiplayer.get_peers().is_empty()
	await _wait(5.0)
	main.leave_to_title()
	await _wait(2.0)
	var fresh: Node = get_tree().current_scene
	_say(met and fresh != main and fresh.start_menu.visible, "a guest came (%s), and the host left for its title screen" % met)


func _guest() -> void:
	var main: Node = get_tree().current_scene
	var waited := 0.0
	while not main.in_game and waited < 30.0:
		main._join("127.0.0.1")
		var t := 0.0
		while not main.in_game and t < 3.0:
			await _wait(0.2)
			t += 0.2
		waited += t
	var joined: bool = main.in_game
	waited = 0.0
	while get_tree().current_scene == main and waited < 30.0:
		await _wait(0.2)
		waited += 0.2
	await _wait(1.0)
	var fresh: Node = get_tree().current_scene
	var told: String = fresh.status.text if fresh != null and fresh != main else ""
	_say(joined and told == "The host left the game." and fresh.start_menu.visible and not fresh.in_game,
		"joined (%s); when the host left, this copy went to its title screen and says '%s'" % [joined, told])


func _esc() -> void:
	var e := InputEventAction.new()
	e.action = "pause"
	e.pressed = true
	Input.parse_input_event(e)


func _all_text(node: Node) -> String:
	var out := ""
	if node is Label:
		out += (node as Label).text + "\n"
	for c in node.get_children():
		out += _all_text(c)
	return out


func _say(ok: bool, what: String) -> void:
	said += 1
	print("TITLE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
