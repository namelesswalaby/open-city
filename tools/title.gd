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
## Needs a window (but solo). Ends with TITLE: PASS or FAIL.

var mode := ""
var failed := 0
var said := 0                    # checks that ran: a script error stops a check part way, and must not pass
const EXPECT := {"": 4, "host": 1, "guest": 1, "hosted": 1, "kept": 4, "refused": 8, "solo": 4, "desktop": 9, "orbit": 6, "tour": 11}


func run(m: String) -> void:
	mode = m
	name = "TitleTool"
	await _wait(1.0)
	if mode == "desktop":
		await _desktop()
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
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.position = control.get_global_rect().get_center()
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
	var samples := 0
	for index in range(6):
		var limit := Time.get_ticks_msec() + 30000
		while (desk._view_index != index or desk._fading_in or not main.city.ground_ready(desk._centre)) and Time.get_ticks_msec() < limit:
			await get_tree().process_frame
		_say(desk._view_index == index and main.city.ground_ready(desk._centre), "tour stop %d at %s" % [index, desk._centre])
		await _picture("tour_%d" % index)
		await get_tree().physics_frame
		var space = desk.camera.get_world_3d().direct_space_state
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


func _desktop() -> void:
	if DisplayServer.get_name() != "headless":
		await _wait(7.0)
	var desk = get_tree().current_scene.start_menu
	_say(desk.active == "" and desk.tabs.get_child_count() == 0 and desk.shortcuts.game.has_focus()
			and desk.windows.values().all(func(w): return not w.visible), "boots with only shortcuts and the taskbar")
	await _picture("desktop")
	# The radio icon opens the guide to every station; a station's name or number on it must be one a player can tune to.
	var label := str(desk.shortcuts.radio.get_node("ShortcutLabel").text).strip_edges()
	if "--title-break=dial" in OS.get_cmdline_user_args():
		label = "Claude Radio 103.5"
	var on_dial: Array = get_tree().current_scene.radio.stations.values().map(func(s): return "%.1f" % float(s["dial"]))
	var numbers := RegEx.create_from_string("[0-9]+[.][0-9]+").search_all(label).map(func(n): return n.get_string())
	_say(label != "" and not label.to_lower().contains("claude") and numbers.all(func(n): return n in on_dial), "the radio icon's label (%s) names no station that is off the dial (%s)" % [label, ", ".join(on_dial)])
	await _click(desk.shortcuts.game)
	_say(desk.active == "" and desk.tasks.is_empty(), "one click selects without launching")
	await _click(desk.shortcuts.game, true)
	_say(desk.active == "game" and desk.tabs.get_child_count() == 1 and desk.windows.game.visible, "double-click opens only Open City")
	if desk.active != "game":
		return
	await _picture("game")
	await _click(desk.windows.game.find_child("Minimize", true, false))
	_say(desk.active == "" and not desk.windows.game.visible and desk.tasks.size() == 1, "minimize leaves a task")
	await _click(desk.tasks.game)
	_say(desk.active == "game" and desk.windows.game.visible, "task restores the window")
	await _click(desk.windows.game.find_child("Close", true, false))
	_say(desk.active == "" and desk.tabs.get_child_count() == 0, "close removes the task")
	var opened := 0
	for id in ["mods", "servers", "court", "radio", "start"]:
		await _click(desk.shortcuts[id], true)
		if desk.active == id and desk.windows[id].visible and desk.tasks.size() == 1:
			opened += 1
			desk.close_app(id)
	_say(opened == 5, "%d other shortcuts opened their windows" % opened)
	desk.open_app("game")
	desk.open_app("servers")
	_say(desk.tasks.size() == 2 and not desk.windows.game.visible and desk.windows.servers.visible, "two applications keep two tasks")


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
	for c in main.start_menu.find_child("Menu", true, false).get_children():      # (the title's buttons, in their window: Windows 63)
		if c is Button:
			buttons.append(c)
	var first: Button = buttons[0] if not buttons.is_empty() else null
	await _wait(0.2)
	_say(first != null and first.text == "Single player" and buttons.size() >= 3 and buttons[1].text == "Multiplayer" and first.has_focus(),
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
