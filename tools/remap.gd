extends Node
## Development tool: every control can be changed, the change is kept, and a broken file of
## changes never stops the game (core/controls.gd, core/remap.gd).
##     -- --host --remap
## R1 every action the files bind (but Godot's ui_ ones) has a row on the options' Keys tab;
## R2 no script in core/ reads a key by its code (a key so read could never be changed);
## R3 jump rebound to J and to a pad's rb: J and rb do it, Space and A no longer do, and the
##    file holds it; R4 the input restarted from nothing (InputMap reloaded, the file read
##    again, setup run again) still has J and rb, and the other actions as shipped; then
##    "As shipped" puts Space back; R5 the Keys tab: a click on a row, a key pressed, and the
##    action is bound to it (a pad's trigger likewise); R6 F1's list follows its rebound key;
## R7 broken files (junk, empty, cut short, a folder, bindings of the wrong kind, a later
##    form): the game goes on with the files' controls, says what it dropped, and keeps what
##    it could read. The test's file is its own (user://remap_test.json), removed at the end.
## OC_REMAP_FAULT=keep (nothing written) or =erase (old bindings never cleared) shows it failing.
## Ends with REMAP: PASS or FAIL.

const Controls := preload("res://core/controls.gd")
const TEST_PATH := "user://remap_test.json"

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	await _wait(1.0)
	var was_path: String = Controls.user_path
	var was_keep: bool = Controls.keep_user
	_clear()
	Controls.user_path = TEST_PATH
	Controls.keep_user = true
	Controls.user = {}

	# --- R1: every action has a row ---
	var tab: Node = main.options_panel.keys_tab
	var missing: Array = []
	for a in Controls.bound:
		if not str(a).begins_with("ui_") and not tab._rows.has(str(a)):
			missing.append(a)
	_say(tab != null and missing.is_empty() and tab._rows.size() >= 50, "R1 every action has a row on the Keys tab (%d rows; missing %s)" % [tab._rows.size(), missing])

	# --- R2: no key read by its code ---
	var by_code: Array = []
	var re := RegEx.create_from_string("(physical_)?keycode\\s*(==|>=|<=|!=)|==\\s*KEY_[A-Z0-9]")
	for f in DirAccess.get_files_at("res://core"):
		if not f.ends_with(".gd") or f == "controls.gd" or f == "remap.gd":
			continue
		var lines := FileAccess.get_file_as_string("res://core/" + f).split("\n")
		for i in lines.size():
			if re.search(lines[i]) != null and not lines[i].strip_edges().begins_with("#"):
				by_code.append("%s:%d" % [f, i + 1])
	_say(by_code.is_empty(), "R2 no script in core/ reads a key by its code %s" % [by_code])

	# --- R3: rebind, at once ---
	_say(_is("jump", _key("Space")) and not _is("jump", _key("J")), "R3 as shipped: Space jumps, J does not")
	Controls.rebind("jump", "keys", ["J"])
	Controls.rebind("jump", "pad", ["rb"])
	_say(_is("jump", _key("J")) and not _is("jump", _key("Space")), "R3 jump rebound: J jumps, Space no longer does")
	_say(_is("jump", _button(JOY_BUTTON_RIGHT_SHOULDER)) and not _is("jump", _button(JOY_BUTTON_A)), "R3 jump's pad button: rb jumps, A no longer does")
	var kept = JSON.parse_string(FileAccess.get_file_as_string(TEST_PATH)) if FileAccess.file_exists(TEST_PATH) else null
	var jump_kept = kept.get("actions", {}).get("jump", {}) if kept is Dictionary else {}
	_say(jump_kept is Dictionary and jump_kept.get("keys") == ["J"] and jump_kept.get("buttons") == ["rb"] and jump_kept.get("axes") == [], "R3 the file holds it: %s" % [kept])
	Input.parse_input_event(_key("J", true))
	await get_tree().process_frame
	var held := Input.is_action_pressed("jump")
	Input.parse_input_event(_key("J", false))
	_say(held, "R3 a J pressed is jump held, through Input")

	# --- R4: the input restarted from nothing ---
	InputMap.load_from_project_settings()
	Controls.user = {}
	_say(not InputMap.has_action("jump"), "R4 the input cleared (no jump action)")
	Controls.load_user(true)
	Controls.setup(Mods.data("controls"))
	_say(_is("jump", _key("J")) and not _is("jump", _key("Space")) and _is("jump", _button(JOY_BUTTON_RIGHT_SHOULDER)), "R4 after the restart, jump is still J and rb (%s / %s)" % [Controls.bound_text("jump", "keys"), Controls.bound_text("jump", "pad")])
	_say(_is("move_fwd", _key("W")) and _is("drive_fwd", _key("W")) and _is("crouch", _key("C")) and Controls.dropped.is_empty(), "R4 the rest as shipped, nothing dropped %s" % [Controls.dropped])
	Controls.reset("jump")
	kept = JSON.parse_string(FileAccess.get_file_as_string(TEST_PATH)) if FileAccess.file_exists(TEST_PATH) else null
	_say(_is("jump", _key("Space")) and not _is("jump", _key("J")) and _is("jump", _button(JOY_BUTTON_A)) and kept is Dictionary and not kept.get("actions", {}).has("jump"), "R4 As shipped: Space and A jump again, and the file forgets it")

	# --- R5: the Keys tab, as a player uses it ---
	main.options_panel.show()
	main.options_panel.tabs.current_tab = main.options_panel.tabs.get_tab_idx_from_control(tab)
	await get_tree().process_frame
	(tab._rows["crouch"][0] as Button).pressed.emit()
	var waiting: bool = Controls.listening and (tab._rows["crouch"][0] as Button).text.begins_with("Press")
	tab._input(_key("K", true))
	_say(waiting and not Controls.listening and _is("crouch", _key("K")) and not _is("crouch", _key("C")) and (tab._rows["crouch"][0] as Button).text == "K", "R5 a click on crouch's key, K pressed: crouch is K (the row says %s)" % (tab._rows["crouch"][0] as Button).text)
	(tab._rows["crouch"][1] as Button).pressed.emit()
	var trigger := InputEventJoypadMotion.new()
	trigger.axis = JOY_AXIS_TRIGGER_RIGHT
	trigger.axis_value = 1.0
	tab._input(trigger)
	_say(_is("crouch", trigger) and not _is("crouch", _button(JOY_BUTTON_B)), "R5 crouch's pad: the right trigger pulled, crouch is on it (%s)" % Controls.bound_text("crouch", "pad"))
	(tab._rows["crouch"][0] as Button).pressed.emit()
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	tab._input(click)
	_say(not Controls.listening and _is("crouch", _key("K")), "R5 a click while it waits leaves it as it was")
	for b in tab.find_children("AllShipped", "Button", true, false):
		b.pressed.emit()
	_say(_is("crouch", _key("C")) and _is("crouch", _button(JOY_BUTTON_B)) and Controls.user.is_empty(), "R5 Every key as shipped: crouch is C and B again")
	main.options_panel.hide()
	main._set_ui_open(false)

	# --- R6: what was a fixed key follows its action ---
	Controls.rebind("help", "keys", ["F2"])
	var help_was: bool = main.help.visible
	main._unhandled_input(_key("F2", true))
	var opened: bool = main.help.visible != help_was
	main._unhandled_input(_key("F1", true))
	var f1_still: bool = main.help.visible != (help_was if not opened else not help_was)
	main.help.visible = help_was
	_say(opened and not f1_still, "R6 F1's list rebound to F2: F2 opens it, F1 no longer does")
	Controls.reset()

	# --- R7: broken files ---
	var cases := {
		"junk": "\u0001\u0002 not json {{{",
		"empty": "",
		"cut short": '{"form": 1, "actions": {"jump": {"keys": ["J"',
		"no actions": '{"form": 1, "keys": 5}',
		"wrong kinds": '{"form": 1, "actions": {"jump": {"keys": ["NoSuchKey", 5]}, "sprint": "x", "ui_accept": {"keys": ["Q"]}, "crouch": {"keys": ["K"], "buttons": "rb"}}}',
		"later form": '{"form": 99, "actions": {"crouch": {"keys": ["K"], "chord": ["Ctrl", "K"]}}, "profiles": {}}',
	}
	for name in cases:
		_clear()
		var f := FileAccess.open(TEST_PATH, FileAccess.WRITE)
		f.store_string(cases[name])
		f.close()
		Controls.load_user(true)
		Controls.setup(Mods.data("controls"))
		var crouch_k: bool = name in ["wrong kinds", "later form"]
		var ok: bool = _is("jump", _key("Space")) and _is("sprint", _key("Shift")) and (_is("crouch", _key("K")) == crouch_k) and _is("crouch", _button(JOY_BUTTON_B))
		var said: bool = not Controls.dropped.is_empty() or name == "later form"
		_say(ok and said, "R7 %s: the game goes on%s, said %s" % [name, " and keeps crouch on K" if crouch_k else " with the files' controls", Controls.dropped])
	_clear()
	DirAccess.make_dir_recursive_absolute(TEST_PATH)
	Controls.load_user(true)
	Controls.setup(Mods.data("controls"))
	Controls.rebind("jump", "keys", ["J"])
	_say(not Controls.keep_user and not Controls.dropped.is_empty() and DirAccess.dir_exists_absolute(TEST_PATH) and _is("jump", _key("J")), "R7 a folder where the file goes: said, left alone, a change holds for the run %s" % [Controls.dropped])
	DirAccess.remove_absolute(TEST_PATH)

	# --- put it back ---
	Controls.user_path = was_path
	Controls.keep_user = false
	Controls.load_user(false)
	Controls.keep_user = was_keep
	Controls.setup(Mods.data("controls"))
	_clear()
	print("REMAP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _clear() -> void:
	if DirAccess.dir_exists_absolute(TEST_PATH):
		DirAccess.remove_absolute(TEST_PATH)
	elif FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(TEST_PATH)


func _key(name: String, pressed: bool = true) -> InputEventKey:
	var ev := InputEventKey.new()
	ev.physical_keycode = OS.find_keycode_from_string(name)
	ev.pressed = pressed
	return ev


func _button(index: int) -> InputEventJoypadButton:
	var ev := InputEventJoypadButton.new()
	ev.button_index = index
	ev.pressed = true
	return ev


func _is(action: String, ev: InputEvent) -> bool:
	return InputMap.has_action(action) and InputMap.event_is_action(ev, action, true)


func _say(ok: bool, what: String) -> void:
	print("REMAP %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
