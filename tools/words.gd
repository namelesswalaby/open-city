extends Node
## Development tool: the game's words and options as a new player meets them (pool P49).
##     -- --words            (headless is fine; it stays on the title screen and starts no game)
## - the title screen has Options and Quit; Options opens the menu with only what means
##   something there (no "Leave", no "Report a bug", no rules), its Resume says "Back", the
##   mouse is not taken, and Esc (or a pad's B) closes it and leaves you on the title;
## - "As shipped" puts back every setting of the Sound and Game tabs, the pad's steering
##   curve, steering speed, rumble and light bar too (it missed those four), and the
##   checkboxes show it;
## - every button and checkbox in the menu has words on it; every rule has a name and a help line;
## - the rules panel fits on the screen however many rules there are, has a Back button,
##   every rule takes a pad's focus, and the one focused says what it does underneath.
## Ends with WORDS: PASS or FAIL.

const Options := preload("res://core/options.gd")

var main: Node
var failed := 0
var said := 0


func run(m: Node) -> void:
	main = m
	await _wait(1.0)
	await _title()
	await _shipped()
	_words()
	await _rules()
	_say(said >= 12, "every part ran (%d checks)" % said)
	print("WORDS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _title() -> void:
	var menu: Node = main.start_menu.find_child("Menu", true, false)
	var opt := menu.find_child("OptionsButton", true, false) as Button if menu else null
	var quit := menu.find_child("QuitButton", true, false) as Button if menu else null
	_say(not main.in_game and opt != null and quit != null and opt.text == "Options" and quit.text == "Quit",
		"the title screen has an Options button (%s) and a Quit button (%s)" % [opt != null, quit != null])
	if opt == null:
		return
	var panel: Control = main.options_panel
	var free_before: bool = Net.ui_open
	opt.pressed.emit()
	await _wait(0.2)
	var hidden_ok := true
	for n in ["Leave", "ReportBug", "RulesButton", "HowToButton"]:
		var b := panel.find_child(n, true, false) as Control
		hidden_ok = hidden_ok and b != null and not b.is_visible_in_tree()
	var resume := panel.find_child("Resume", true, false) as Button
	var screen: Vector2 = get_viewport().get_visible_rect().size
	var fits: bool = Rect2(Vector2.ZERO, screen).encloses(panel.get_global_rect())
	_say(panel.visible and hidden_ok and resume != null and resume.text.begins_with("Back") and not resume.text.contains("game") and Net.ui_open == free_before and fits,
		"Options from the title opens the menu (%s), on the screen (%s in %s), without Leave, Report a bug, the rules or How to play (%s), its Resume reading '%s', the mouse left alone (%s)"
		% [panel.visible, panel.get_global_rect(), screen, hidden_ok, resume.text if resume else "none", Net.ui_open == free_before])
	await _esc()
	_say(not panel.visible and not main.in_game and main.start_menu.visible and Net.ui_open == free_before, "Esc closes it and leaves you on the title screen (%s)" % (not panel.visible))
	panel.set_title(false)
	_say(resume != null and resume.text.contains("game") and (panel.find_child("Leave", true, false) as Control).visible,
		"opened in a game, the menu has Leave again and its Resume says 'Back to the game'")


func _shipped() -> void:
	var panel: Control = main.options_panel
	panel.set_title(false)
	panel.show()
	await _wait(0.1)
	for g in Options.SHIPPED:
		Options.set_value(g, -20.0, false)
	for k in ["look", "dead", "curve", "rate", "rumble"]:
		Options.set_pad(k, 0.5 if k != "rumble" else 0.0, false)
	Options.set_pad("invert", 1.0, false)
	Options.set_pad("light", 0.0, false)
	if not Options.Controls.kinds().is_empty():
		Options.set_pad_kind(str(Options.Controls.kinds()[0]), false)
	Options.set_run_toggle(true, false)
	Options.set_speed_unit("mph", false)
	Options.set_flashes("off", false)
	Options.hints_on = false
	panel.refresh()
	var light_box: CheckBox = panel.get("_light_box")
	var shown_off: bool = light_box != null and not light_box.button_pressed
	var reset := panel.find_child("AsShipped", true, false) as Button
	if reset == null:                 # (before P49 the button had no name: find it by its words)
		for b in panel.find_children("*", "Button", true, false):
			if (b as Button).text == "As shipped":
				reset = b
	reset.pressed.emit()
	await _wait(0.1)
	var left: Array = []
	if Options.values != Options.SHIPPED:
		left.append("levels %s" % [Options.values])
	for k in ["look", "dead", "curve", "rate", "rumble"]:
		if not is_equal_approx(Options.pad_value(k), 1.0):
			left.append("pad %s %.2f" % [k, Options.pad_value(k)])
	if Options.pad_invert: left.append("invert")
	if not Options.pad_light: left.append("light bar")
	if Options.pad_kind != "": left.append("buttons shown as " + Options.pad_kind)
	if Options.run_toggle: left.append("run toggle")
	if Options.speed_unit != "": left.append("speed " + Options.speed_unit)
	if Options.flashes != "full": left.append("flashes " + Options.flashes)
	if not Options.hints_on: left.append("hints off")
	var shown_on: bool = light_box != null and light_box.button_pressed
	_say(left.is_empty() and shown_off and shown_on,
		"'As shipped' puts back every setting of the Sound and Game tabs%s, and the light bar's checkbox shows it (off %s, then on %s)"
		% ["" if left.is_empty() else ": left as they were: " + ", ".join(left), shown_off, shown_on])
	panel.hide()


func _words() -> void:
	var blank: Array = []
	for b in main.options_panel.find_children("*", "BaseButton", true, false):
		if (b is Button) and not (b is OptionButton) and (b as Button).text.strip_edges() == "" and (b as Button).icon == null and not str(b.get_path()).contains("TabBar"):
			blank.append(str(b.name))
	_say(blank.is_empty(), "every button and checkbox in the options has words on it%s" % ("" if blank.is_empty() else ": not " + ", ".join(blank)))
	var bare: Array = []
	for id in Mods.rules:
		var def: Dictionary = Mods.rules[id]
		if str(def.get("name", "")).strip_edges() == "" or str(def.get("help", "")).strip_edges() == "":
			bare.append(str(id))
	_say(bare.is_empty() and Mods.rules.size() > 0, "every one of the %d rules has a name and a help line%s" % [Mods.rules.size(), "" if bare.is_empty() else ": not " + ", ".join(bare)])


func _rules() -> void:
	var panel: Control = main.rules_panel
	panel.show()
	await _wait(0.2)
	var screen: Vector2 = get_viewport().get_visible_rect().size
	var r: Rect2 = panel.get_global_rect()
	_say(Rect2(Vector2.ZERO, screen).grow(1.0).encloses(r), "the rules panel (%d rules) fits on the screen: %s in %s" % [Mods.rules.size(), r, screen])
	var unfocusable: Array = []
	for id in main._rule_controls:
		if (main._rule_controls[id] as Control).focus_mode != Control.FOCUS_ALL:
			unfocusable.append(str(id))
	if main.mode_picker.focus_mode != Control.FOCUS_ALL:
		unfocusable.append("the mode")
	_say(unfocusable.is_empty(), "every rule takes a pad's focus%s" % ("" if unfocusable.is_empty() else ": not %d of them (%s...)" % [unfocusable.size(), ", ".join(unfocusable.slice(0, 3))]))
	var help: Label = main.get("rules_help")
	var said_ok := false
	var id: String = "base:gravity" if main._rule_controls.has("base:gravity") else str(main._rule_controls.keys()[0])
	(main._rule_controls[id] as Control).grab_focus()
	await _wait(0.1)
	if help != null:
		said_ok = help.text.contains(str(Mods.rules[id].get("help", "?"))) and help.is_visible_in_tree()
	_say(said_ok, "the rule with the focus (%s) says what it does under the rules: '%s'" % [id, help.text if help else "no such line"])
	# A smaller screen (720 lines): opened again, it still fits.
	panel.hide()
	var was: Vector2i = get_tree().root.size
	get_tree().root.size = Vector2i(1280, 720)
	await _wait(0.2)
	panel.show()
	await _wait(0.2)
	screen = get_viewport().get_visible_rect().size
	r = panel.get_global_rect()
	_say(screen.y < 800.0 and Rect2(Vector2.ZERO, screen).grow(1.0).encloses(r), "opened on a smaller screen, it still fits: %s in %s" % [r, screen])
	get_tree().root.size = was
	await _wait(0.1)
	var back := panel.find_child("RulesBack", true, false) as Button
	if back != null:
		back.pressed.emit()
		await _wait(0.1)
	_say(back != null and back.is_visible_in_tree() == false and not panel.visible, "the rules panel has a Back button, and it closes the panel (%s)" % (back != null))
	panel.hide()


func _esc() -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = "ui_cancel"
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.1)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("WORDS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
