extends Node
## Development tool: the rules menu's help box keeps its size (item 312).
##     -- --host --ruleshelp
##     -- --host --ruleshelp --ruleshelp-break    the help box as before item 312 (grows with its text): must FAIL
## Opens the rules menu, points at each rule's row in turn (as the mouse does), and reads the
## size of the panel, the help box and the rules' scroll list after each: none may change by a
## pixel. Also: every rule's help is shown in the box when its row is pointed at (or its start,
## ending in "...", when it is longer than the box). Runs headless.
## Ends with RULES_HELP: PASS or FAIL.

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _frames(30)
	main.rules_panel.show()
	await _frames(4)
	var help: Label = main.rules_help
	if "--ruleshelp-break" in OS.get_cmdline_user_args():
		help.max_lines_visible = -1
		help.custom_minimum_size = Vector2(380, 48)
		help.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
		await _frames(2)
	var scroll: Control = main.rules_panel.find_child("RulesScroll", true, false)
	var list: Control = scroll.get_child(0) if scroll else null
	_say(scroll != null and list != null and list.get_child_count() == Mods.rules.size(),
		"the rules menu has a row for each of the %d rules" % Mods.rules.size())
	if list == null:
		_end()
		return
	var panel_size: Vector2 = main.rules_panel.size
	var help_size: Vector2 = help.size
	var scroll_size: Vector2 = scroll.size
	var moved: Array = []
	var unsaid: Array = []
	var ids: Array = Mods.rules.keys()
	ids.sort()
	var i := 0
	for row: Control in list.get_children():
		row.mouse_entered.emit()
		await _frames(2)
		var id: String = ids[i] if i < ids.size() else "?"
		i += 1
		if main.rules_panel.size != panel_size or help.size != help_size or scroll.size != scroll_size:
			moved.append("%s (panel %s, help %s, list %s)" % [id, main.rules_panel.size, help.size, scroll.size])
		if help.text != main._rule_help_text(id):
			unsaid.append(id)
	_say(moved.is_empty(), "pointing at each of %d rules leaves the panel at %s, the help box at %s and the list at %s%s" % [i, panel_size, help_size, scroll_size,
		"" if moved.is_empty() else "; moved at %d: %s" % [moved.size(), ", ".join(moved.slice(0, 4))]])
	_say(unsaid.is_empty(), "each rule's row puts its own help in the box%s" % ("" if unsaid.is_empty() else ": not for " + ", ".join(unsaid)))
	_say(help_size.y >= 48.0 and help.max_lines_visible != 0, "the help box is %d px tall, %d lines at most" % [int(help_size.y), help.max_lines_visible])
	_end()


func _end() -> void:
	print("RULES_HELP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.get_tree().quit(0 if failed == 0 else 1)


func _frames(n: int) -> void:
	for k in n:
		await main.get_tree().process_frame


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("RULES_HELP %s: %s" % ["ok" if ok else "FAIL", what])
