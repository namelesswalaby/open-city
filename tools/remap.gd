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
## R8 every action rebound through the tab (in sight, a click, a key of its own and a pad input), the
##    input restarted and a new tab made: every change held, and every shared key the tab warns of is
##    one whose sections work together (the remap part's "with") and that the game does not ship, and
##    every such one is warned of; R9 a clash made, one that cannot happen, and one with options.
## OC_REMAP_FAULT=keep (nothing written), =erase (old bindings never cleared), =clash (no warning
## shown) or =hide (the tank gun's row left out) shows it failing.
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
	_say(_is("move_fwd", _key("W")) and _is("drive_fwd", _key("W")) and _is("crouch", _key("Ctrl")) and Controls.dropped.is_empty(), "R4 the rest as shipped, nothing dropped %s" % [Controls.dropped])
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
	_say(waiting and not Controls.listening and _is("crouch", _key("K")) and not _is("crouch", _key("Ctrl")) and (tab._rows["crouch"][0] as Button).text == "K", "R5 a click on crouch's key, K pressed: crouch is K (the row says %s)" % (tab._rows["crouch"][0] as Button).text)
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
	_say(_is("crouch", _key("Ctrl")) and _is("crouch", _button(JOY_BUTTON_B)) and Controls.user.is_empty(), "R5 Every key as shipped: crouch is Ctrl and B again")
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

	await _every_action(tab)
	await _clash_cases(tab)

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


## R8: every action rebound through the Keys tab, as a player does it: its row in sight and
## clickable, a click, a key (a different one for every action) and a pad button or stick; then
## the input restarted from nothing and a new Keys tab made: every change held, and every pair of
## actions now sharing a key or button is on the tab's warning, and nothing else is.
func _every_action(tab: Node) -> void:
	var shipped_pairs := _shared_pairs()          # (before anything is changed: the game's own)
	var actions: Array = []
	for a in Controls.bound:
		if not str(a).begins_with("ui_"):
			actions.append(str(a))
	var pool: Array = []
	for n in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z",
			"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12",
			"Kp 0", "Kp 1", "Kp 2", "Kp 3", "Kp 4", "Kp 5", "Kp 6", "Kp 7", "Kp 8", "Kp 9", "Kp Add", "Kp Subtract", "Kp Multiply", "Kp Divide", "Kp Period", "CapsLock",
			"Insert", "Home", "End", "PageUp", "PageDown", "Delete", "Backspace", "Semicolon", "Apostrophe", "Slash", "Backslash",
			"Comma", "Period", "Minus", "Equal", "BracketLeft", "BracketRight", "Tab", "Up", "Down", "Left", "Right", "Space", "Shift", "Ctrl", "Alt"]:
		var code := OS.find_keycode_from_string(n)
		if code != KEY_NONE and OS.get_keycode_string(code) == n:
			pool.append(n)
	var pads: Array = ["a", "b", "x", "y", "back", "start", "l3", "r3", "lb", "rb", "up", "down", "left", "right",
			"left_x-", "left_x+", "left_y-", "left_y+", "right_x-", "right_x+", "right_y-", "right_y+", "lt", "rt"]
	_say(pool.size() >= actions.size(), "R8 a different key for each of the %d actions (%d to hand)" % [actions.size(), pool.size()])
	main.options_panel.show()
	main.options_panel.tabs.current_tab = main.options_panel.tabs.get_tab_idx_from_control(tab)
	await get_tree().process_frame
	await get_tree().process_frame
	var scroll: ScrollContainer = tab.find_children("*", "ScrollContainer", true, false)[0]
	var unreached: Array = []
	var unheard: Array = []
	var want: Dictionary = {}                     # action -> [key, pad name]
	for i in actions.size():
		var a: String = actions[i]
		var key: String = pool[i % pool.size()]
		var pad: String = pads[i % pads.size()]
		want[a] = [key, pad]
		if not tab._rows.has(a):
			unreached.append(a + " (no row)")
			continue
		for part in 2:
			var b: Button = tab._rows[a][part]
			scroll.ensure_control_visible(b)
			await get_tree().process_frame
			var in_sight: bool = scroll.get_global_rect().grow(1.0).encloses(b.get_global_rect())
			if not (b.is_visible_in_tree() and not b.disabled and b.focus_mode != Control.FOCUS_NONE and b.mouse_filter != Control.MOUSE_FILTER_IGNORE and in_sight and b.size.x > 4.0):
				unreached.append("%s/%s" % [a, ["keys", "pad"][part]])
				continue
			b.pressed.emit()
			if not (Controls.listening and tab._wait_action == a and tab._wait_part == ["keys", "pad"][part]):
				unheard.append("%s/%s" % [a, ["keys", "pad"][part]])
				tab._stop()
				continue
			tab._input(_key(key, true) if part == 0 else _pad_event(pad))
			if Controls.listening:
				unheard.append("%s/%s still waiting" % [a, ["keys", "pad"][part]])
				tab._stop()
	_say(unreached.is_empty(), "R8 every action's key and pad button are on the tab, in sight and clickable (cannot reach: %s)" % [unreached])
	_say(unheard.is_empty(), "R8 a click on each listens for that action, and a press takes it (not so: %s)" % [unheard])
	main.options_panel.hide()
	main._set_ui_open(false)

	# the input restarted from nothing, the file read again, and a new tab made
	InputMap.load_from_project_settings()
	Controls.user = {}
	Controls.load_user(true)
	Controls.setup(Mods.data("controls"))
	var fresh: Node = load("res://core/remap.gd").new()
	main.add_child(fresh)
	var lost: Array = []
	var stale: Array = []
	var miscount: Array = []
	for a in actions:
		var key: String = want[a][0]
		var pad: String = want[a][1]
		var def: Dictionary = Controls.def_of(a)
		var on_pad: bool = def.get("buttons", []) == ([pad] if Controls.BUTTONS.has(pad) else []) and def.get("axes", []) == ([] if Controls.BUTTONS.has(pad) else [pad])
		if not (def.get("keys", []) == [key] and on_pad and _is(a, _key(key)) and _is(a, _pad_event(pad))):
			lost.append("%s (%s / %s)" % [a, Controls.bound_text(a, "keys"), Controls.bound_text(a, "pad")])
		for old in (Controls.bound[a].get("keys", []) if Controls.bound[a] is Dictionary else []):
			if str(old) != key and _is(a, _key(str(old))):
				stale.append("%s still on %s" % [a, old])
		if not fresh._rows.has(a) or (fresh._rows[a][0] as Button).text != key or (fresh._rows[a][1] as Button).text != Controls.bound_text(a, "pad"):
			miscount.append(a)
	_say(lost.is_empty(), "R8 after the restart every action holds its new key and pad input (lost: %s)" % [lost])
	_say(stale.is_empty(), "R8 and no action still answers its shipped key (%s)" % [stale])
	_say(miscount.is_empty(), "R8 a new Keys tab shows every change (wrong rows: %s)" % [miscount])
	var no_key_clash := true
	for c in fresh.shown_clashes:
		no_key_clash = no_key_clash and not str(c[0]).begins_with("keys:")
	_say(no_key_clash, "R8 every key different: the tab warns of no shared key")
	_audit(fresh, shipped_pairs, "R8 after every action changed")
	fresh.queue_free()
	Controls.reset()


## R9: a clash the player makes is warned of, one that cannot happen (two sections never at work
## together) or that the game ships is not, and the change is made either way.
func _clash_cases(tab: Node) -> void:
	await get_tree().process_frame
	var shipped_pairs := _shared_pairs()
	main.options_panel.show()
	main.options_panel.tabs.current_tab = main.options_panel.tabs.get_tab_idx_from_control(tab)
	tab.refresh()
	_say(tab.shown_clashes.is_empty() and not tab.clash_label.visible, "R9 as shipped, the tab warns of nothing %s" % [tab.shown_clashes])
	tab.listen("crouch", "keys")
	tab._input(_key("K", true))
	var row_orange: bool = (tab._rows["crouch"][0] as Button).has_theme_color_override("font_color") and (tab._rows["hands"][0] as Button).has_theme_color_override("font_color")
	_say(_is("crouch", _key("K")) and tab.clash_label.visible and "Crouch" in tab.clash_label.text and "Combat or free hands" in tab.clash_label.text and row_orange and "also" in tab._say.text,
			"R9 crouch put on K, which is hands: the change is made, and the tab warns of it (%s | %s)" % [tab.clash_label.text, tab._say.text])
	_audit(tab, shipped_pairs, "R9 crouch on K")
	Controls.reset()
	tab.listen("horn", "keys")
	tab._input(_key("Ctrl", true))
	_say(_is("horn", _key("Ctrl")) and tab.shown_clashes.is_empty(), "R9 the horn put on Ctrl, which is crouch and the helicopter's descent: never at work together, not warned %s" % [tab.shown_clashes])
	tab.listen("pause", "pad")
	tab._input(_button(JOY_BUTTON_A))
	var pause_both: int = 0
	for c in tab.shown_clashes:
		if c[1] == "pause" or c[2] == "pause":
			pause_both += 1
	_say(pause_both >= 2, "R9 options put on the pad's A (jump on foot, the handbrake in a car): warned with both, since options work everywhere (%d)" % pause_both)
	_audit(tab, shipped_pairs, "R9 horn on C, options on A")
	Controls.reset()
	tab.refresh()
	main.options_panel.hide()
	main._set_ui_open(false)


## Every pair of actions on one key, button or stick now, as "a|b" (sorted) -> true; found from
## the input itself (each event of one action that another action also answers), not the tab's code.
func _shared_pairs() -> Dictionary:
	var out := {}
	var names: Array = []
	for a in Controls.bound:
		if not str(a).begins_with("ui_") and InputMap.has_action(str(a)):
			names.append(str(a))
	for a in names:
		for ev in InputMap.action_get_events(a):
			for b in names:
				if b != a and InputMap.event_is_action(ev, b, true):
					var pair: Array = [a, b]
					pair.sort()
					out["%s|%s|%s" % [pair[0], pair[1], ev.as_text()]] = true
	return out


## The tab warns of every pair now shared that the game does not ship shared and whose sections
## work at the same time (read from the files' "with"), and of nothing else.
func _audit(tab: Node, shipped_pairs: Dictionary, what: String) -> void:
	tab.refresh()
	var warned := {}
	for c in tab.shown_clashes:
		var pair: Array = [c[1], c[2]]
		pair.sort()
		warned["%s|%s" % pair] = true
	var unwarned: Array = []
	var expected := {}
	for k in _shared_pairs():
		var p: PackedStringArray = k.split("|")
		if shipped_pairs.has(k) or not _live(p[0], p[1]):
			continue
		expected["%s|%s" % [p[0], p[1]]] = true
		if not warned.has("%s|%s" % [p[0], p[1]]):
			unwarned.append(k)
	var false_alarm: Array = []
	for k in warned:
		if not expected.has(k):
			false_alarm.append(k)
	_say(unwarned.is_empty() and false_alarm.is_empty(), "%s: every shared key or button that matters is warned of (%d warned; not warned: %s; warned wrongly: %s)" % [what, warned.size(), unwarned, false_alarm])


## Whether two actions' controls work at the same time, read straight from the files' remap part.
func _live(a: String, b: String) -> bool:
	var sec := {}
	for x in [a, b]:
		var best := ""
		var order := INF
		for k in Controls.remap:
			for pair in Controls.remap[k].get("actions", []):
				if pair is Array and str(pair[0]) == x and float(Controls.remap[k].get("order", 50)) < order:
					best = str(k)
					order = float(Controls.remap[k].get("order", 50))
		sec[x] = best
	var s1: String = sec[a]
	var s2: String = sec[b]
	if s1 == s2 or s1 == "" or s2 == "":
		return true
	var w1: Array = Controls.remap[s1].get("with", [])
	var w2: Array = Controls.remap[s2].get("with", [])
	return w1.has("*") or w2.has("*") or w1.has(s2) or w2.has(s1)


func _pad_event(n: String) -> InputEvent:
	if Controls.BUTTONS.has(n):
		return _button(Controls.BUTTONS[n])
	var ev := InputEventJoypadMotion.new()
	ev.axis = Controls.AXES[n.trim_suffix("-").trim_suffix("+")]
	ev.axis_value = -1.0 if n.ends_with("-") else 1.0
	return ev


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
