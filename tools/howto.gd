extends Node
## Development tool: the how-to-play card (core/howto.gd, mods/base/controls/howto.json).
##     -- --host --howto --port=24611                      (alone: the guest's verdict fails)
##     -- --join=127.0.0.1 --howto --port=24611            (beside it: the guest's half)
##     -- --host --howto --howto-alone                     (the host's checks only)
## Checks: every row of the card names actions that are bound, and shows a key; a row for
## an action no file makes, or for one bound to nothing, is found (made here, then taken
## out); the card says the essentials (move, get in, drive and brake, handbrake, shoot and
## aim, the spawn menu, the map, the skateboard, F1); a control moved by a mod moves the
## card's line; with a pad the card shows that pad's names; it comes up at a player's first
## spawn, is remembered in the options file and does not come up again, and comes up from
## the title's and the options menu's buttons; while it is up no hint shows, and when it is
## put away the next hint says where every control is; Esc puts it away without opening
## the options; the guest's card names the same lines as the host's, and came up at the
## guest's spawn. With a window it saves pictures of the card in .test/howto/ (keys, and
## each kind of pad). Ends with HOWTO: PASS or FAIL.

const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")
const HowTo := preload("res://core/howto.gd")
const HelpView := preload("res://core/help_view.gd")
const IN_CODE := ["F1", "Left mouse", "Right mouse", "Wheel", "Mouse"]      # read by the game's code, not a controls file
## The essentials the card must speak of: an action it must name, or a word for the rest.
const ESSENTIAL := {"move": "move_fwd", "get in": "use", "drive": "drive_fwd", "brake": "drive_back",
	"handbrake": "handbrake", "shoot": "fire", "aim": "aim", "spawn menu": "menu", "map": "map"}

var main: Node
var howto: Node
var failed := 0
var guest_report: Array = []      # [lines hash, came up at its spawn], sent by the guest


func run(m: Node) -> void:
	main = m
	name = "HowToTool"            # (the same path on both copies, for the guest's report)
	howto = main.howto
	howto.force_first = true      # (a test run never reads the options file, so it would not come up)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(0.5)
	var came_up: bool = howto.why == "first" and howto.visible_now()
	await _picture("card_keys")
	var digest := _digest()
	print("HOWTO lines %s (%d rows): %s" % [digest, HowTo.rows().size(), " | ".join(_key_lines())])
	if not multiplayer.is_server():
		_say(came_up, "the card came up at the guest's first spawn")
		report.rpc_id(1, digest, came_up)
		await _wait(1.0)
		_end()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	_say(came_up and howto.shown_count == 1, "the card came up at the host's first spawn (why '%s', %d times)" % [howto.why, howto.shown_count])
	_bindings()
	_finds_faults()
	_help_covers()
	_moved_control()
	await _pad()
	await _hints_wait()
	await _esc()
	await _once()
	await _menus()
	await _guest(digest)
	_end()


## Every row's keys as the keyboard shows them, one line each.
func _key_lines() -> Array:
	var out: Array = []
	for row in HowTo.rows():
		out.append("%s  %s" % [row.get("what", ""), Controls.plain(HowTo.row_line(row, false))])
	return out


func _digest() -> String:
	return ("\n".join(_key_lines()) + "\n" + "\n".join(HowTo.rows().map(func(r): return Controls.plain(HowTo.row_line(r, true), "xbox")))).md5_text().substr(0, 12)


func _bindings() -> void:
	var problems: Array = HowTo.problems(IN_CODE)
	var rows: Array = HowTo.rows()
	var named: Array = []
	for row in rows:
		named.append_array(row.get("actions", []))
	var missing: Array = []
	for what in ESSENTIAL:
		if not named.has(ESSENTIAL[what]):
			missing.append(what)
	var words: String = howto.text.to_lower()
	for word in ["skateboard", "every control"]:
		if not words.contains(word):
			missing.append(word)
	if not words.contains("f1"):
		missing.append("F1")
	_say(problems.is_empty() and rows.size() >= 8 and rows.size() <= 18 and HowTo.groups().size() >= 4,
		"%d rows in %d groups, each naming only bound actions and showing a key (wrong: %s)" % [rows.size(), HowTo.groups().size(), problems])
	_say(missing.is_empty(), "the card speaks of every essential: %s (missing: %s)" % [ESSENTIAL.keys() + ["skateboard", "F1"], missing])


## A row for an action no file makes, and one for an action bound to nothing, must be found.
func _finds_faults() -> void:
	var kept: Dictionary = Controls.howto.duplicate()
	var kept_bound: Dictionary = Controls.bound.duplicate()
	InputMap.add_action("howto_test_unbound")
	Controls.bound["howto_test_unbound"] = {}
	Controls.howto["test"] = {"order": 99, "title": "Test", "rows": [
		{"what": "no such", "actions": ["howto_no_such_action"]},
		{"what": "unbound", "actions": ["howto_test_unbound"]},
		{"what": "a stray key", "also": "[F9]"}]}
	var found: Array = HowTo.problems(IN_CODE)
	Controls.howto = kept
	Controls.bound = kept_bound
	InputMap.erase_action("howto_test_unbound")
	var each := found.size() == 5 and str(found).count("shows no key") == 2 and str(found).contains("no action called howto_no_such_action") and str(found).contains("bound to nothing") and str(found).contains("key F9")
	_say(each and HowTo.problems(IN_CODE).is_empty(), "made faults are found: an action no file makes, one bound to nothing, a key no action has (%s), and the card is clean again" % [found])


## The list of every control (F1, core/help_view.gd) has a line for every action in the input
## map, and the things players had to be told by hand have theirs (walaby, 2026-12-06: "the
## controls need to be explained better"). An action made here with no line must be found.
func _help_covers() -> void:
	var missing: Array = HelpView.unlisted()
	InputMap.add_action("help_test_unlisted")
	Controls.bound["help_test_unlisted"] = {"keys": ["F10"]}
	var found: Array = HelpView.unlisted()
	InputMap.erase_action("help_test_unlisted")
	Controls.bound.erase("help_test_unlisted")
	var clean: bool = HelpView.unlisted() == missing
	var words := ""
	for pair in HelpView.sections():
		for row in pair[1].get("rows", []):
			words += str(row.get("what", "")).to_lower() + "\n"
	var untold: Array = []
	for topic in ["lock a person", "home", "door", "bed", "chest", "berth", "houseboat", "metro", "ticket", "lever", "report a bug", "aim down the sights", "gauges"]:
		if not words.contains(topic):
			untold.append(topic)
	# Up, it has the screen to itself; put away, what it hid is back as it was.
	var status: Control = main.status_panel
	var was: bool = status.visible
	main.help.show()
	var hid: bool = not status.visible and not main.help.covers.is_empty()
	main.help.hide()
	var back: bool = status.visible == was
	_say(hid and back and main.help.columns >= 3, "the list hides the overlay's parts while it is up (%s) and gives them back as they were when put away (%s); %d columns" % [hid, back, main.help.columns])
	_say(missing.is_empty() and found == ["help_test_unlisted"] and clean and untold.is_empty(),
		"every action in the input map has a line in the list of every control (%d actions; without one: %s); an action made with no line is found (%s); the list tells of %s (untold: %s)"
			% [InputMap.get_actions().size(), missing, found, "locking a person, homes, the metro, the mill's lever, bug reports, the sights, the gauges", untold])


## A mod that moves a control moves the card's line.
func _moved_control() -> void:
	var row := {"what": "jump", "actions": ["jump"]}
	var before: String = HowTo.row_line(row, false)
	var kept: Dictionary = Controls.bound["jump"]
	Controls.bound["jump"] = {"keys": ["J"], "buttons": ["y"]}
	var moved: String = HowTo.row_line(row, false)
	var moved_pad: String = HowTo.row_line(row, true)
	Controls.bound["jump"] = kept
	_say(before == "[Space]" and moved == "[J]" and moved_pad == "{y}", "the card reads the bindings: jump is %s, moved by a mod %s and %s on a pad" % [before, moved, moved_pad])
	_player_moved()


## The player moves controls in the Keys tab (Controls.rebind): the [F1] list and the card show the
## keys and buttons they are bound to now, the list keeping the mouse's buttons its line shows, and
## both go back to the file's lines when the controls are reset (pool P83). A test run keeps no
## controls file (keep_user is off), so nothing here is written.
func _player_moved() -> void:
	var jump_row := _help_row(["jump"])
	var horn_row := _help_row(["horn"])
	var card_row := {"what": "jump", "actions": ["jump"]}
	var file_keys: String = HelpView.line_of(jump_row, false)
	var file_pad: String = HelpView.line_of(jump_row, true)
	var file_horn: String = HelpView.line_of(horn_row, false)
	Controls.rebind("jump", "keys", ["J"])
	Controls.rebind("jump", "pad", ["y"])
	Controls.rebind("horn", "keys", ["J"])
	var keys_now: String = HelpView.line_of(jump_row, false)
	var pad_now: String = HelpView.line_of(jump_row, true)
	var horn_now: String = HelpView.line_of(horn_row, false)
	var card_now: String = HowTo.row_line(card_row, false) + " " + HowTo.row_line(card_row, true)
	main.help.build()
	var listed: bool = main.help.text.contains("%s  J" % jump_row.get("what", "?")) and not main.help.text.contains("%s  Space" % jump_row.get("what", "?"))
	Controls.reset("jump")
	Controls.reset("horn")
	main.help.build()
	var back: bool = HelpView.line_of(jump_row, false) == file_keys and HelpView.line_of(jump_row, true) == file_pad and HelpView.line_of(horn_row, false) == file_horn and Controls.user.is_empty()
	_say(file_keys == "[Space]" and file_pad == "{a}" and keys_now == "[J]" and pad_now == "{y}" and horn_now == "[Left mouse] [J]" and listed and card_now == "[J] {y}" and back,
		"moved in the Keys tab, the list says what jump is bound to now: %s -> %s, %s -> %s on a pad, and the horn %s -> %s (on the list: %s); the card %s; reset, the file's lines again (%s)"
			% [file_keys, keys_now, file_pad, pad_now, file_horn, horn_now, listed, card_now, back])


## The [F1] list's row that names exactly these actions ({} if none).
func _help_row(actions: Array) -> Dictionary:
	for pair in HelpView.sections():
		for row in pair[1].get("rows", []):
			if row.get("actions", []) == actions:
				return row
	return {}


## With a pad, the pad's own names.
func _pad() -> void:
	var was_pad: bool = Controls.pad
	var was_kind: String = Controls.kind_forced
	Controls.pad = true
	var seen := {}
	for k in ["playstation", "xbox"]:
		Controls.kind_forced = k
		howto.build()
		seen[k] = howto.lines.duplicate()
		if DisplayServer.get_name() != "headless":
			howto.show_card("menu")
			await _picture("card_" + k)
			howto.hide_card()
	Controls.pad = was_pad
	Controls.kind_forced = was_kind
	howto.build()
	var ps: String = "\n".join(seen["playstation"])
	var xb: String = "\n".join(seen["xbox"])
	var keys_left := ps.contains("[W]") or ps.contains("Shift")
	_say(ps.contains("move  Left stick") and ps.contains("Cross") and ps.contains("R2") and xb.contains("RT") and not xb.contains("Cross") and not keys_left,
		"with a pad the card names its buttons: PlayStation '%s', '%s'; Xbox '%s'" % [_row_of(seen["playstation"], "run"), _row_of(seen["playstation"], "drive"), _row_of(seen["xbox"], "drive")])


func _row_of(lines: Array, start: String) -> String:
	for l in lines:
		if str(l).begins_with(start):
			return l
	return "?"


## While the card is up no hint shows; put away, the next one says where every control is.
func _hints_wait() -> void:
	var hints: Node = main.hints
	Options.hints_seen = {}
	Options.hints_on = true
	hints.begin()
	if not howto.visible_now():
		howto.show_card("first")
	await _wait(5.0)
	var quiet: bool = hints.showing == ""
	howto.hide_card()
	var waited := 0.0
	while hints.showing == "" and waited < 4.0:
		await _wait(0.2)
		waited += 0.2
	_say(quiet and hints.showing == "base:more" and str(hints.text).contains("F1"), "no hint while the card is up; put away, the next hint (%.1f s later) is '%s'" % [waited, hints.text])


## Esc (the pause action) puts the card away and does not open the options.
func _esc() -> void:
	howto.show_card("menu")
	await _wait(0.2)
	await _key("pause")
	await _wait(0.2)
	_say(not howto.visible_now() and not main.options_panel.visible, "Esc puts the card away and does not open the options (options open: %s)" % main.options_panel.visible)


## Shown once per player: the flag is written to the options file; a new game does not show it again.
func _once() -> void:
	var file := ProjectSettings.globalize_path("res://.test/howto_options.cfg")
	DirAccess.make_dir_recursive_absolute(file.get_base_dir())
	var kept_path: String = Options.path
	var kept_keep: bool = Options.keep
	DirAccess.remove_absolute(file)
	Options.path = file
	Options.keep = true
	Options.howto_seen = false
	var before: int = howto.shown_count
	howto.begin()                  # a first game on this machine
	await _wait(0.5)
	var first: bool = howto.shown_count == before + 1 and howto.why == "first" and howto.visible_now()
	howto.hide_card()
	var cfg := ConfigFile.new()
	var written: bool = cfg.load(file) == OK and bool(cfg.get_value("howto", "seen", false))
	Options.howto_seen = false
	Options.start(true)            # read back, as the next run would
	var read_back: bool = Options.howto_seen
	howto.begin()                  # the next game
	await _wait(0.5)
	var again: bool = howto.shown_count != before + 1 or howto.visible_now()
	Options.path = kept_path
	Options.keep = kept_keep
	Options.start(false)
	DirAccess.remove_absolute(file)
	_say(first and written and read_back and not again, "a first game shows it (%s), the options file keeps it as seen (%s, read back %s), and the next game does not show it (%s)" % [first, written, read_back, not again])


## From the options menu and the title's button.
func _menus() -> void:
	main.options_panel.show()
	main.options_panel.show_howto.call()
	await _wait(0.2)
	var menu: bool = howto.visible_now() and howto.why == "menu" and not main.options_panel.visible
	howto.hide_card()
	var btn: Button = main.start_menu.find_child("HowToButton", true, false)
	var title := false
	if btn != null:
		btn.pressed.emit()
		await _wait(0.2)
		title = howto.visible_now() and howto.why == "title"
		howto.hide_card()
	var opt_btn: Node = main.options_panel.find_child("HowToButton", true, false)
	_say(menu and title and opt_btn != null, "it comes up from the options menu's button (%s) and the title's (%s)" % [menu, title])


@rpc("any_peer", "call_remote", "reliable")
func report(digest: String, came_up: bool) -> void:
	guest_report = [digest, came_up]


func _guest(digest: String) -> void:
	if "--howto-alone" in OS.get_cmdline_user_args():
		print("HOWTO the guest's half skipped (--howto-alone)")
		return
	var waited := 0.0
	while guest_report.is_empty() and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	_say(not guest_report.is_empty() and guest_report[0] == digest and guest_report[1], "a guest's card names the same lines as the host's (guest %s, host %s) and came up at its spawn (%s)" % [guest_report[0] if not guest_report.is_empty() else "none after %.0f s" % waited, digest, guest_report[1] if not guest_report.is_empty() else "?"])


func _key(action: String) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = (InputMap.action_get_events(action)[0] as InputEventKey).physical_keycode
		e.keycode = e.physical_keycode
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.12)


func _say(ok: bool, what: String) -> void:
	print("HOWTO %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("HOWTO: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


## With a window, a picture of the screen in .test/howto/ (the game alone).
func _picture(file: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await _wait(0.4)
	var dir := ProjectSettings.globalize_path("res://.test/howto")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, file])
	print("HOWTO picture .test/howto/%s.png" % file)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
