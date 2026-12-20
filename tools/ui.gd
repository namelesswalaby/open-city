extends Node
## Development tool: what is drawn over the game (core/ui.gd, core/pad_glyph.gd,
## core/help_view.gd, and the parts of the overlay built in core/main.gd).
##     -- --host --ui
## The version is on the screen and keeps step with the DEVLOG; a pad's kind is told from
## its name; hints and the list of controls name only buttons a pad has, and the list
## shows only keys and buttons that are really bound; everything on the overlay stays on
## the screen, takes no clicks, and no two things lie over each other, with keys, an Xbox
## pad and a PlayStation pad, at the longest hint, with every bar showing; the health,
## the weapons and the wanted line follow the game.
## Needs a window. It saves pictures in .test/ui/. Ends with UI: PASS or FAIL.

const Options := preload("res://core/options.gd")
const Controls := preload("res://core/controls.gd")
const Hints := preload("res://core/hints.gd")
const Ui := preload("res://core/ui.gd")
const Glyph := preload("res://core/pad_glyph.gd")
const HelpView := preload("res://core/help_view.gd")
const DRAWS := ["face", "shape", "pill", "stick", "dpad", "lines", "squares", "key"]
const SHAPES := ["cross", "circle", "square", "triangle"]
const EXPECT := 15               # checks (12 single, the layout one for each of 3 devices): a script error stops one part way, and that must not pass
## Keys the list writes shorter than Godot names them.
const KEY_NAMES := {"Esc": "Escape", ",": "Comma", ".": "Period"}
## Keys the game reads in code, not through a controls file (core/player.gd, core/radio.gd, core/main.gd).
const IN_CODE := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "F1"]
## What a pad's button is called in a controls file's "buttons" and "axes".
const BOUND_AS := {"lt": ["lt"], "rt": ["rt"], "ls": ["left_x-", "left_x+", "left_y-", "left_y+"], "rs": ["right_x-", "right_x+", "right_y-", "right_y+"]}

var main: Node
var failed := 0
var said := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	if DisplayServer.get_name() == "headless":
		print("UI: FAIL (started headless: this tool needs a window, nothing is laid out or drawn without one)")
		get_tree().quit(1)
		return
	dir = ProjectSettings.globalize_path("res://.test/ui")
	DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(2.0)
	var me: Node3D = main.local_player()

	# --- the version ---
	var version := str(ProjectSettings.get_setting("application/config/version", ""))
	var first: Label = main.status_box.get_child(0)
	var problem := _version_problem(version)
	_say(version != "" and first.text.contains("v" + version) and main.mode_label.get_index() == 1 and main.mode_label.text == Modes.display_name()
			and problem == "",
		"the version (%s) is the first line of the panel at the top left ('%s'), the mode the second ('%s'); %s" % [version, first.text, main.mode_label.text, problem if problem != "" else "it is 0.stage.build and agrees with the DEVLOG's newest recorded version"])

	# --- a pad's kind from its name ---
	var names := {
		"Xbox Series Controller": "xbox", "XInput Gamepad": "xbox", "Xbox 360 Controller": "xbox", "Microsoft X-Box One pad": "xbox",
		"PS5 Controller": "playstation", "PS4 Controller": "playstation", "DualSense Wireless Controller": "playstation",
		"Sony Interactive Entertainment Wireless Controller": "playstation", "Logitech Gamepad F310": "xbox", "": "xbox"}
	var wrong: Array = []
	for n in names:
		if Controls.kind_for(n) != names[n]:
			wrong.append("%s -> %s" % [n, Controls.kind_for(n)])
	var by_maker: String = Controls.kind_for("Wireless Controller", {"vendor_id": 1356})
	_say(wrong.is_empty() and by_maker == "playstation" and Controls.kinds() == ["xbox", "playstation"],
		"%d names of pads are each taken for the right kind (wrong: %s); a pad that says only 'Wireless Controller' is known by its maker's number (%s); one that fits nothing is drawn as an Xbox pad" % [names.size(), wrong, by_maker])

	# --- lines with buttons in them ---
	var cut: Array = Controls.pieces("{rt}  drive        [W] or [Up]  too {")
	var as_xbox: String = Controls.plain("{y}  get in, {start} then {l3}", "xbox")
	var as_ps: String = Controls.plain("{y}  get in, {start} then {l3}", "playstation")
	_say(cut == [["pad", "rt"], ["text", "  drive        "], ["key", "W"], ["text", " or "], ["key", "Up"], ["text", "  too {"]]
			and as_xbox == "Y  get in, Menu then Left stick pressed in" and as_ps == "Triangle  get in, Options then L3",
		"a line is cut into buttons, keys and words; in words it reads '%s' for an Xbox pad and '%s' for a PlayStation pad" % [as_xbox, as_ps])

	# --- nothing names a button no pad has, or asks for a drawing nobody can make ---
	var odd: Array = []
	var all_hints: Dictionary = Mods.data("hints")
	for id in all_hints:
		for part in ["text", "pad"]:
			for t in Controls.odd_tokens(str(all_hints[id].get(part, ""))):
				odd.append("%s: {%s}" % [id, t])
	var rows := 0
	for pair in HelpView.sections():
		for row in pair[1].get("rows", []):
			rows += 1
			for part in ["keys", "pad"]:
				for t in Controls.odd_tokens(str(row.get(part, ""))):
					odd.append("%s, %s: {%s}" % [pair[0], row.get("what", ""), t])
	var undrawn: Array = []
	for k in Controls.kinds():
		for t in Controls.TOKENS:
			var g: Dictionary = Controls.glyph(t, k)
			if not DRAWS.has(str(g.get("draw", ""))) or (g.get("draw") == "shape" and not SHAPES.has(str(g.get("shape", "")))):
				undrawn.append("%s %s" % [k, t])
	_say(odd.is_empty() and undrawn.is_empty() and rows >= 30,
		"%d hints and %d rows of the list name only buttons a pad has (odd: %s), and every button of every kind of pad has a drawing (without: %s)" % [all_hints.size(), rows, odd, undrawn])

	# --- the list shows only what is bound ---
	var lies: Array = []
	var held_to := 0
	for pair in HelpView.sections():
		for row in pair[1].get("rows", []):
			if not row.has("actions"):
				continue
			held_to += 1
			lies.append_array(_unbound(row))
	_say(lies.is_empty() and held_to >= 25, "%d rows of the list say which actions they speak of, and every key and button they show is bound to one of them (not so: %s)" % [held_to, lies])

	# --- nothing on the overlay takes a click ---
	var takes: Array = []
	_clickers(main.hud, takes)
	_say(takes.is_empty(), "nothing on the overlay takes a click from the game (%d things looked at would: %s)" % [takes.size(), takes.slice(0, 5)])

	# --- the health, the weapons and the wanted line follow the game ---
	var combat: Node = main.combat
	# The base game's health bar is seen while it means something (hud/health.json, item 457; tools/hudbars.gd checks when).
	var bar_off: bool = combat.health_mode == "relevant"
	combat.show_health_bar(true)
	await _wait(0.3)
	_say(bar_off and combat._health_bar != null and combat._health_bar.is_inside_tree(), "the health bar is seen while relevant, as the base game has it (%s), and on once a mod turns it on" % bar_off)
	var full: String = combat._health_label.text
	var full_bar: float = combat._health_bar.value
	# Fixture: health must not climb back while the bar is read (item 702: 25 read 28 after 0.4 s).
	var regen_was = Rules.get_value("base:health_regen", 1.0)
	Rules.set_value("base:health_regen", 0)
	combat.health[me.peer_id] = 25.0
	me.weapon = combat.order[1]
	Net.share("heat", {multiplayer.get_unique_id(): 2})
	await _wait(0.4)
	var low_bar: float = combat._health_bar.value
	var low_text: String = combat._health_label.text
	var low_red: bool = combat._health_bar.colour == Ui.WARN
	var held: String = str(combat.hud_weapons[combat.hud_current]) if combat.hud_current < combat.hud_weapons.size() else "?"
	var wanted: Label = main._status_lines.get("wanted")
	var wanted_text: String = wanted.text if wanted != null and wanted.visible else ""
	combat.health[me.peer_id] = combat.max_health()
	Rules.set_value("base:health_regen", regen_was)
	_say(full == "100" and is_equal_approx(full_bar, 1.0) and low_text == "25" and is_equal_approx(low_bar, 0.25) and low_red
			and combat.hud_weapons.size() == combat.order.size() + 1 and held == str(combat.weapons[combat.order[1]].get("name", ""))
			and wanted_text == "WANTED 2 / 7" and wanted.get_parent() == main.status_box,
		"health reads %s with a full bar, then %s with the bar at %.2f, in the warning colour (%s); %d weapons in the row, the one in hand lifted ('%s'); wanted, the panel at the top left says '%s'" % [full, low_text, low_bar, low_red, combat.hud_weapons.size(), held, wanted_text])

	# --- everything stays apart and on the screen: keys, then each kind of pad ---
	main.hints.set_process(false)
	main.hints.modulate.a = 1.0
	main.hints.show()
	main.flight_view._words.text = "Airspeed 121 knots    Height  787 ft    Climb  +689 ft/min    Throttle 100%    STALL: let the nose down"
	main.flight_view._panel.show()
	main.toast("Caught by the police: back to the start, patched up, your slate clean")
	var longest := {}
	for device in ["keys", "xbox", "playstation"]:
		Controls.pad = device != "keys"
		Options.set_pad_kind(device if device != "keys" else "", false)
		var worst := ""
		var widest := 0.0
		var trouble: Array = []
		for id in all_hints:
			main.hints._write(all_hints[id])
			for i in 3:
				me.stamina = 0.5
				me.breath = 0.5
				await get_tree().process_frame
			if main.hints.size.x > widest:
				widest = main.hints.size.x
				worst = id
			for found in _clashes():
				if not trouble.has(found):
					trouble.append(found)
		longest[device] = [worst, widest]
		main.hints._write(all_hints[worst])
		main.toast("Caught by the police: back to the start, patched up, your slate clean")
		await _wait(0.3)
		me.stamina = 0.5
		me.breath = 0.5
		await get_tree().process_frame
		var bars: bool = main.stamina_view.bar.get_parent().visible and main.water_view.bar.get_parent().visible
		var shown: Array = _parts().keys()
		await _picture("layout_" + device)
		_say(trouble.is_empty() and bars and shown.size() == 7,
			"%s: with a message up, wanted, both bars showing, the flying line and each of %d hints in turn, the %d things on the overlay stay on the screen and clear of each other (trouble: %s); the widest hint is %s at %.0f px of %.0f" % [
				device, all_hints.size(), shown.size(), trouble.slice(0, 4), worst, widest, main.hud.size.x])
	main.flight_view._panel.hide()

	# --- a hint's buttons are drawn, and follow the pad ---
	var get_in: Dictionary = all_hints["base:get_in"]
	Controls.pad = false
	main.hints._write(get_in)
	await get_tree().process_frame
	var keys_text: String = main.hints.text
	var keys_drawn: Array = _glyphs(main.hints)
	Controls.pad = true
	Options.set_pad_kind("playstation", false)
	main.hints._write(get_in)
	await get_tree().process_frame
	var ps_text: String = main.hints.text
	var ps_drawn: Array = _glyphs(main.hints)
	Options.set_pad_kind("", false)
	Controls.kind = ""
	await _press(JOY_BUTTON_A)
	main.hints._write(get_in)
	await get_tree().process_frame
	var pad_text: String = main.hints.text
	var pad_drawn: Array = _glyphs(main.hints)
	var joy := Input.get_joy_name(0)
	_say(keys_text == "E  get in" and keys_drawn == ["key"] and ps_text == "Triangle  get in" and ps_drawn == ["shape"]
			and Controls.pad and Controls.kind == Controls.kind_for(joy, Input.get_joy_info(0)) and pad_drawn.size() == 1 and pad_drawn[0] != "key",
		"the hint by a car draws a keycap for the keyboard ('%s'), a triangle for a PlayStation pad ('%s'), and after a press on the pad plugged in here (it calls itself '%s': %s) that pad's button ('%s')" % [keys_text, ps_text, joy, Controls.kind, pad_text])
	main.hints.set_process(true)

	# --- the weapons with a pad: the bumpers at the ends, no numbers ---
	Controls.pad = true
	Options.set_pad_kind("xbox", false)
	await _wait(0.3)
	var row: Node = combat._weapon_row
	var ends: bool = row.get_child_count() == combat.hud_weapons.size() + 2 and _glyphs(row.get_child(0)) == ["pill"] and _glyphs(row.get_child(row.get_child_count() - 1)) == ["pill"]
	var bare: String = (row.get_child(1).get_child(0) as Label).text
	Controls.pad = false
	await _wait(0.3)
	var numbered: String = (row.get_child(0).get_child(0) as Label).text
	_say(ends and bare == "Hands" and numbered == "1 Hands" and row.get_child_count() == combat.hud_weapons.size(),
		"with a pad the row of weapons has a bumper at each end and no numbers ('%s'); with keys each has its number ('%s')" % [bare, numbered])

	# --- the list of every control ---
	main.toast("")
	var per_device := {}
	var fits := true
	var help_trouble: Array = []
	for device in ["keys", "xbox", "playstation"]:
		Controls.pad = device != "keys"
		Options.set_pad_kind(device if device != "keys" else "", false)
		main.help.show()
		await _wait(0.3)
		per_device[device] = main.help.text
		fits = fits and main.hud.get_global_rect().encloses(main.help.get_global_rect()) and main.help.columns >= 3
		for found in _clashes():
			if not help_trouble.has(found):
				help_trouble.append(found)
		await _picture("list_" + device)
	var titles := true
	for pair in HelpView.sections():
		titles = titles and str(per_device["keys"]).contains(str(pair[1].get("title", "?")))
	_say(fits and help_trouble.is_empty() and titles and str(per_device["keys"]).contains("jump, climb  Space") and str(per_device["xbox"]).contains("jump, climb  A")
			and str(per_device["playstation"]).contains("jump, climb  Cross") and str(per_device["playstation"]).contains("walk on by itself  N"),
		"the list of every control is three columns or more (%d), all on the screen and clear of the rest (trouble: %s), every section in it; it shows keys, then an Xbox pad's buttons, then a PlayStation pad's, and a row with no pad button keeps its key" % [main.help.columns, help_trouble])

	# --- the ways to open and shut it ---
	main.help.hide()
	Controls.pad = false
	Options.set_pad_kind("", false)
	main.options_panel.show()
	main._set_ui_open(true)
	await _wait(0.2)
	main.options_panel.show_help.call()
	await _wait(0.2)
	var from_options: bool = main.help.visible and not main.options_panel.visible and not Net.ui_open
	var shut := InputEventAction.new()
	shut.action = "pause"
	shut.pressed = true
	Input.parse_input_event(shut)
	await _wait(0.3)
	var put_away: bool = not main.help.visible and not main.options_panel.visible
	Input.parse_input_event(shut)
	await _wait(0.3)
	var then_options: bool = main.options_panel.visible
	var on_screen: bool = main.hud.get_global_rect().encloses(main.options_panel.get_global_rect())
	await _picture("options")
	main.options_panel.closed.call()
	_say(from_options and put_away and then_options and on_screen and main.options_panel._kind_pick.item_count == Controls.kinds().size() + 1,
		"the options menu's button shows the list and closes the menu (%s); Esc or Start then puts the list away (%s) and only the next press opens the options (%s), which fit on the screen (%s) and offer %d kinds of pad" % [
			from_options, put_away, then_options, on_screen, Controls.kinds().size()])

	# --- every button of every pad, large, to look at ---
	await _sheet()

	if said != EXPECT:
		_say(false, "%d checks ran, not %d (a script error stopped one?)" % [said, EXPECT])
	print("UI: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The things on the overlay that are up now, each with where it is.
func _parts() -> Dictionary:
	var out := {}
	for part in [main.status_panel, main.toast_panel, main.hints, main.flight_view._panel, main.vitals_panel, main.weapons_panel, main.map_view.mini, main.help]:
		var c: Control = part
		if c.is_visible_in_tree():
			out[str(c.name)] = c.get_global_rect()
	return out


## Pairs that lie over each other, and things not wholly on the screen.
func _clashes() -> Array:
	var out: Array = []
	var parts := _parts()
	var screen: Rect2 = main.hud.get_global_rect()
	var keys: Array = parts.keys()
	for i in keys.size():
		if not screen.encloses(parts[keys[i]]):
			out.append("%s off the screen" % keys[i])
		for j in range(i + 1, keys.size()):
			if (parts[keys[i]] as Rect2).intersects(parts[keys[j]]):
				# How much they share, so a failure says by how far, not only that.
				var shared: Rect2 = (parts[keys[i]] as Rect2).intersection(parts[keys[j]])
				out.append("%s over %s by %dx%d px" % [keys[i], keys[j], shared.size.x, shared.size.y])
	return out


## What the drawn buttons under a node are, in order ("key", "pill", "face", ...).
func _glyphs(node: Node) -> Array:
	var out: Array = []
	if node.get_script() == Glyph:
		out.append(str(node.spec.get("draw", "key")))
	for c in node.get_children():
		out.append_array(_glyphs(c))
	return out


func _clickers(node: Node, out: Array) -> void:
	if node is Control and (node as Control).mouse_filter != Control.MOUSE_FILTER_IGNORE:
		out.append(str(main.hud.get_path_to(node)))
	for c in node.get_children():
		_clickers(c, out)


## What a row of the list shows that is not bound to any of the actions it names.
func _unbound(row: Dictionary) -> Array:
	var out: Array = []
	var keys: Array = []
	var buttons: Array = []
	for action in row["actions"]:
		var def: Dictionary = Controls.bound.get(action, {})
		if not InputMap.has_action(action):
			out.append("%s: no action called %s" % [row.get("what", ""), action])
		for k in def.get("keys", []):
			keys.append(OS.find_keycode_from_string(str(k)))
		buttons.append_array(def.get("buttons", []))
		buttons.append_array(def.get("axes", []))
	for piece in Controls.pieces(str(row.get("keys", ""))):
		if piece[0] != "key" or IN_CODE.has(str(piece[1])):
			continue
		var code := OS.find_keycode_from_string(str(KEY_NAMES.get(piece[1], piece[1])))
		if code != KEY_NONE and not keys.has(code):       # (a cap that is no key at all is the mouse, which no file binds)
			out.append("%s: key %s" % [row.get("what", ""), piece[1]])
	for piece in Controls.pieces(str(row.get("pad", ""))):
		if piece[0] != "pad":
			continue
		var found := false
		for as_bound in BOUND_AS.get(piece[1], [piece[1]]):
			found = found or buttons.has(as_bound)
		if not found:
			out.append("%s: button %s" % [row.get("what", ""), piece[1]])
	return out


## The number of the last "## Iteration N" in the DEVLOG, or -1 with no DEVLOG to read.
## What is wrong with the label, or "" (item 634; the same rule as tools/version_check.py): it is
## 0.stage.build, and it is the newest `**Version.** 0.S.B` the DEVLOG records or the very next build.
## An exported copy without the DEVLOG is held to the format only.
func _version_problem(version: String) -> String:
	var rx := RegEx.new()
	rx.compile("^0\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$")
	var m := rx.search(version)
	if m == null:
		return "malformed label '%s' (want 0.stage.build)" % version
	var file := FileAccess.open("res://DEVLOG.md", FileAccess.READ)
	if file == null:
		return ""
	var line_rx := RegEx.new()
	line_rx.compile("^\\*\\*Version\\.\\*\\* 0\\.(\\d+)\\.(\\d+)")
	var last := Vector2i(-1, -1)
	while not file.eof_reached():
		var line := file.get_line()
		if line.begins_with("## walaby's direction"):
			break
		var v := line_rx.search(line)
		if v:
			last = Vector2i(int(v.get_string(1)), int(v.get_string(2)))
	if last.x < 0:
		return ""
	var cur := Vector2i(int(m.get_string(1)), int(m.get_string(2)))
	if cur == last or cur == Vector2i(last.x, last.y + 1) or cur == Vector2i(last.x + 1, 0):
		return ""
	return "stale or skipped label; the DEVLOG's newest recorded version is 0.%d.%d" % [last.x, last.y]


## A picture of every button of every kind of pad, and some keys, drawn large.
func _sheet() -> void:
	var sheet := Ui.place(Ui.panel(20, 16, Color(Ui.BACK, 0.95)), Ui.MID, Ui.MID)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 12)
	sheet.add_child(list)
	for k in Controls.kinds():
		list.add_child(Ui.label(str(Controls.pads[k].get("name", k)), Ui.SIZE, Ui.GOLD))
		for size in [28, Ui.SIZE, Ui.SMALL]:
			var markup := ""
			for t in Controls.TOKENS:
				if t != "guide":
					markup += "{%s} " % t
			list.add_child(Ui.line(markup, size, k))
	list.add_child(Ui.label("Keys", Ui.SIZE, Ui.GOLD))
	for size in [28, Ui.SIZE, Ui.SMALL]:
		list.add_child(Ui.line("[W] [A] [S] [D]  move    [Shift]  run    [Space]  jump    [Left mouse]  punch    [F1]  [Esc]", size))
	main.frame.add_child(sheet)
	await _wait(0.3)
	await _picture("buttons")
	sheet.queue_free()


func _press(button: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.device = 0
		e.button_index = button
		e.pressed = down
		e.pressure = 1.0 if down else 0.0
		Input.parse_input_event(e)
		await _wait(0.12)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("UI %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
