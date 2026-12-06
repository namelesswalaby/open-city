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
const EXPECT := {"": 4, "host": 1, "guest": 1, "hosted": 1, "solo": 4}


func run(m: String) -> void:
	mode = m
	name = "TitleTool"
	await _wait(1.0)
	if mode == "guest":
		await _guest()
	elif mode == "host":
		await _host_then_leave()
	elif mode == "solo":
		await _solo()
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
	var buttons: Array = []
	for c in main.start_menu.find_child("Menu", true, false).get_children():      # (the title's buttons, in their window: Windows 63)
		if c is Button:
			buttons.append(c)
	var first: Button = buttons[0] if not buttons.is_empty() else null
	await _wait(0.2)
	_say(first != null and first.text == "Single player" and buttons.size() >= 3 and buttons[1].text == "Host a game" and first.has_focus(),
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
