extends CanvasLayer
## How to play: the essentials on one card, about a dozen lines in groups (on foot, cars,
## fighting, the toybox, more), shown the first time a player spawns in a game on this
## machine (single player, host or guest alike), and again from the title screen's
## "How to play" and the options menu's. Esc or Start puts it away (on the title, a click
## or B too); F1 puts it away and shows every control (core/help_view.gd).
##
## The card is data: the "howto" part of a controls file (mods/base/controls/howto.json,
## core/controls.gd reads it):
##     "howto": { "title": "HOW TO PLAY", "note": "...", "close": { row },
##                "foot": { "order": 10, "title": "On foot", "rows": [ row, ... ] }, ... }
##   a row      { "what": "move", "actions": ["move_fwd", ...], "also": "Mouse", "pad_also": "" }
##   actions    the actions it speaks of: its keys and pad buttons are read from what they are
##              bound to now, so a mod that moves a control moves the card's line with it
##   also       markup put before the keys, for what no controls file binds (the mouse, F1)
##   pad_also   the same for a pad
## A row with no pad binding shows its keys on a pad too, as the list of every control does.
## Seen once, it is remembered with the options (core/options.gd, "howto").
##
##     howto.visible_now()   is it up?
##     howto.text            what is on it, as plain words (for tests)
##     howto.lines           each row as plain words, "what  keys"
##     howto.why             "first", "title" or "menu": what last brought it up

const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")
const Ui := preload("res://core/ui.gd")
const WHAT_MIN := 190.0
## How a key's name in a controls file is written on its keycap.
const CAP := {"Escape": "Esc", "Period": ".", "Comma": ",", "Slash": "/", "Semicolon": ";", "Apostrophe": "'", "Minus": "-", "Equal": "="}
## Which pad drawing an axis is: the sticks as a whole, the triggers as themselves.
const AXIS_TOKEN := {"left_x": "ls", "left_y": "ls", "right_x": "rs", "right_y": "rs", "lt": "lt", "rt": "rt"}

var main: Node
var text := ""
var lines: Array = []
var why := ""
var shown_count := 0             # times it came up this run (for tests)
var pending := false             # show it when this machine's player is first in the game
var force_first := false         # (tests) show it at the next first spawn though the options say seen
var _panel: PanelContainer
var _body: VBoxContainer
var _shown := ""                 # the device it was last built for


func setup(m: Node) -> void:
	main = m
	name = "HowTo"
	layer = 6                    # over the HUD and the title (the options menu is on 5)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(middle)
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", Ui.box(18, 14, Color(Ui.BACK, 0.88)))
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.theme = Ui.theme()
	middle.add_child(_panel)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 6)
	_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(_body)
	_panel.hide()
	build()


func visible_now() -> bool:
	return _panel.visible


## Bring it up. `reason`: "first" (a player's first spawn), "title" or "menu".
func show_card(reason: String) -> void:
	why = reason
	build()
	_panel.show()
	shown_count += 1


func hide_card() -> void:
	if not _panel.visible:
		return
	_panel.hide()
	if main != null and main.in_game and main.hints != null:
		main.hints.card_closed()


## A new game: the card comes up when this machine's player is first there, unless it has
## been seen (or `force`, for tests; a test run never reads the options file).
func begin(force: bool = false) -> void:
	pending = force or (Options.keep and not Options.howto_seen)


func _process(_delta: float) -> void:
	if (pending or force_first) and main.in_game and main.local_player() != null:
		pending = false
		force_first = false
		show_card("first")
		Options.card_seen()
	if _panel.visible and _device() != _shown:
		build()


func _input(event: InputEvent) -> void:
	if not _panel.visible:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_F1:
		hide_card()                       # (and the game's F1 shows every control)
		return
	var on_title: bool = main == null or not main.in_game
	if event.is_action_pressed("pause") or (on_title and (event.is_action_pressed("ui_cancel") or (event is InputEventMouseButton and event.pressed))):
		hide_card()
		get_viewport().set_input_as_handled()


func _device() -> String:
	return Controls.kind_now() if Controls.pad else "keys"


## The groups in order, each [id, definition].
static func groups() -> Array:
	var out: Array = []
	for id in Controls.howto:
		var g = Controls.howto[id]
		if g is Dictionary and g.get("rows") is Array:
			out.append([id, g])
	out.sort_custom(func(a, b): return float(a[1].get("order", 50)) < float(b[1].get("order", 50)) or (float(a[1].get("order", 50)) == float(b[1].get("order", 50)) and str(a[0]) < str(b[0])))
	return out


## Every row on the card, the close line last.
static func rows() -> Array:
	var out: Array = []
	for pair in groups():
		out.append_array(pair[1]["rows"])
	if Controls.howto.get("close") is Dictionary:
		out.append(Controls.howto["close"])
	return out


## A row's keys or pad buttons as markup, read from what its actions are bound to now.
static func row_line(row: Dictionary, on_pad: bool) -> String:
	var parts: Array = []
	var also := str(row.get("pad_also" if on_pad else "also", ""))
	if also != "":
		parts.append(also)
	for action in row.get("actions", []):
		var def: Dictionary = Controls.bound.get(str(action), {}) if Controls.bound.get(str(action)) is Dictionary else {}
		if on_pad:
			for b in def.get("buttons", []):
				var t := "{%s}" % str(b)
				if not parts.has(t):
					parts.append(t)
			for ax in def.get("axes", []):
				var t := "{%s}" % str(AXIS_TOKEN.get(str(ax).trim_suffix("-").trim_suffix("+"), ""))
				if t != "{}" and not parts.has(t):
					parts.append(t)
		else:
			for k in def.get("keys", []):
				var t := "[%s]" % str(CAP.get(str(k), str(k)))
				if not parts.has(t):
					parts.append(t)
	if on_pad and parts.is_empty():
		return row_line(row, false)      # nothing on the pad: the keyboard's keys, which are still there
	return " ".join(parts)


## What is wrong with the card's rows against the controls as bound: an action no file
## makes, an action bound to nothing, a row that shows nothing, a pad button no pad has.
## `in_code`: keys the game reads in code, which a row may show with no action (F1, the mouse).
static func problems(in_code: Array) -> Array:
	var out: Array = []
	var all := rows()
	if all.is_empty():
		out.append("the card has no rows")
	for row in all:
		var what := str(row.get("what", "?"))
		for action in row.get("actions", []):
			var def = Controls.bound.get(str(action))
			if not (def is Dictionary) or not InputMap.has_action(str(action)):
				out.append("%s: no action called %s" % [what, action])
			elif (def.get("keys", []) as Array).is_empty() and (def.get("buttons", []) as Array).is_empty() and (def.get("axes", []) as Array).is_empty():
				out.append("%s: %s is bound to nothing" % [what, action])
		if (row.get("actions", []) as Array).is_empty():
			for piece in Controls.pieces(str(row.get("also", ""))):
				if piece[0] == "key" and not in_code.has(str(piece[1])):
					out.append("%s: key %s is bound to no action" % [what, piece[1]])
		if row_line(row, false) == "":
			out.append("%s: shows no key" % what)
		out.append_array(Controls.odd_tokens(row_line(row, true)).map(func(t): return "%s: no pad button %s" % [what, t]))
	return out


func build() -> void:
	_shown = _device()
	var on_pad := _shown != "keys"
	var kind := _shown if on_pad else ""
	for old in _body.get_children():
		_body.remove_child(old)
		old.queue_free()
	var title := str(Controls.howto.get("title", "HOW TO PLAY"))
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_body.add_child(head)
	head.add_child(Ui.label(title, Ui.BIG, Ui.GOLD))
	var note := Ui.label(str(Controls.howto.get("note", "")), Ui.SMALL, Ui.DIM)
	note.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(note)
	var words: Array = [title]
	lines = []
	for pair in groups():
		_body.add_child(Ui.label(str(pair[1].get("title", pair[0])).to_upper(), Ui.SMALL, Ui.GOLD))
		words.append(str(pair[1].get("title", pair[0])))
		for row in pair[1]["rows"]:
			words.append(_add_row(row, on_pad, kind))
	if Controls.howto.get("close") is Dictionary:
		var gap := Control.new()
		gap.custom_minimum_size.y = 4
		_body.add_child(gap)
		words.append(_add_row(Controls.howto["close"], on_pad, kind, Ui.DIM))
	text = "\n".join(words)
	Ui.hush(_panel)


func _add_row(row: Dictionary, on_pad: bool, kind: String, colour: Color = Ui.TEXT) -> String:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 10)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var what := Ui.label(str(row.get("what", "")), Ui.SIZE, colour)
	what.custom_minimum_size.x = WHAT_MIN
	line.add_child(what)
	var markup := row_line(row, on_pad)
	line.add_child(Ui.line(markup, Ui.SIZE, kind, colour))
	_body.add_child(line)
	var plain := "%s  %s" % [str(row.get("what", "")), Controls.plain(markup, kind)]
	lines.append(plain)
	return plain
