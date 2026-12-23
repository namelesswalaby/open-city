extends VBoxContainer
## The options' Keys tab: every control the game listens for, its key and its pad button,
## and each one changed by clicking it and pressing the new one. What is changed is kept
## (core/controls.gd, USER_PATH) and read the next time the game starts.
##
## The rows come from the controls files' "remap" part, in its order; an action no section
## names is shown under "Other", so every action can be changed. Godot's own ui_accept and
## ui_cancel (the menus' choose and back) are not here: a menu must always be leavable.
## While a row waits, the next key (or, in the pad column, the next button or stick pushed
## well over) is taken, and nothing else in the game sees it; a mouse click or WAIT seconds
## of nothing leave it as it was. The mouse's own buttons and wheel are not rebound.
##
## Two actions on one key or pad button are warned of (the "Clashes" line, and both rows' key
## turns orange) when their sections work at the same time (the remap part's "with") and the
## files do not ship them together (the shipped pairs, W walking and W accelerating, or rb for
## the next weapon and the tank's gun, are the game's own and not warned of). The change is
## still made: it is the player's to keep. OC_REMAP_FAULT=clash hides the warning (for the check).

const Controls := preload("res://core/controls.gd")
const WAIT := 6.0
const NAME_WIDE := 300
const BIND_WIDE := 190

var _rows: Dictionary = {}               # action -> [key button, pad button]
var _wait_action := ""
var _wait_part := ""
var _wait_left := 0.0
var _say: Label
var clash_label: Label                   # what is shared, in words ("" when nothing is)
var shown_clashes: Array = []            # what the tab warns of now: clashes() at the last refresh

const CLASH_COLOUR := Color(1.0, 0.62, 0.3)


func _ready() -> void:
	name = "Keys"
	add_theme_constant_override("separation", 6)
	_say = Label.new()
	_say.add_theme_font_size_override("font_size", 12)
	_say.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_say.custom_minimum_size.x = 640
	add_child(_say)
	clash_label = Label.new()
	clash_label.name = "Clashes"
	clash_label.add_theme_font_size_override("font_size", 12)
	clash_label.add_theme_color_override("font_color", CLASH_COLOUR)
	clash_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	clash_label.custom_minimum_size.x = 640
	clash_label.visible = false
	add_child(clash_label)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(760, 360)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 2)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for group in groups():
		var head := Label.new()
		head.text = str(group[0]).to_upper()
		head.add_theme_font_size_override("font_size", 12)
		head.modulate = Color(1.0, 0.95, 0.75)
		list.add_child(head)
		for pair in group[1]:
			list.add_child(_row(str(pair[0]), str(pair[1])))
			_last_row = str(pair[0])
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	add_child(buttons)
	var all := Button.new()
	all.name = "AllShipped"
	all.text = "Every key as shipped"
	all.focus_mode = Control.FOCUS_ALL
	all.pressed.connect(func():
		_stop()
		Controls.reset()
		refresh())
	buttons.add_child(all)
	visibility_changed.connect(func():
		if not is_visible_in_tree():
			_stop())
	refresh()


## The sections to show: [title, [[action, its name], ...]], every action the files bind once.
static func groups() -> Array:
	var keys: Array = Controls.remap.keys()
	keys.sort_custom(func(a, b): return float(Controls.remap[a].get("order", 50)) < float(Controls.remap[b].get("order", 50)))
	var out: Array = []
	var shown := {}
	var hide := "gun" if OS.get_environment("OC_REMAP_FAULT") == "hide" else ""    # (the check's fault: one action the tab cannot reach)
	for k in keys:
		var def: Dictionary = Controls.remap[k]
		var pairs: Array = []
		for pair in def.get("actions", []):
			if pair is Array and pair.size() >= 2 and Controls.bound.has(str(pair[0])) and not shown.has(str(pair[0])) and not str(pair[0]).begins_with("ui_"):
				shown[str(pair[0])] = true
				if str(pair[0]) != hide:
					pairs.append([str(pair[0]), str(pair[1])])
		if not pairs.is_empty():
			out.append([str(def.get("title", k)), pairs])
	var rest: Array = []
	for a in Controls.bound:
		if not shown.has(str(a)) and not str(a).begins_with("ui_"):
			rest.append([str(a), str(a).replace("_", " ").capitalize()])
	if not rest.is_empty():
		out.append(["Other", rest])
	return out


## The remap section an action is shown under ("" for "Other").
static func section_of(action: String) -> String:
	var best := ""
	var best_order := INF
	for k in Controls.remap:
		var def: Dictionary = Controls.remap[k]
		for pair in def.get("actions", []):
			if pair is Array and pair.size() >= 2 and str(pair[0]) == action and float(def.get("order", 50)) < best_order:
				best = str(k)
				best_order = float(def.get("order", 50))
	return best


## Whether two sections' controls work at the same time (the remap part's "with").
static func together(s1: String, s2: String) -> bool:
	if s1 == s2 or s1 == "" or s2 == "":
		return true
	for pair in [[s1, s2], [s2, s1]]:
		var with = Controls.remap.get(pair[0], {}).get("with", [])
		if with is Array and (with.has("*") or with.has(pair[1])):
			return true
	return false


## Every key, pad button and stick direction of a definition, as "keys:W", "buttons:a", "axes:rt".
static func inputs_of(def: Dictionary) -> Array:
	var out: Array = []
	for part in ["keys", "buttons", "axes"]:
		var list = def.get(part, [])
		if list is Array:
			for v in list:
				if not out.has("%s:%s" % [part, v]):
					out.append("%s:%s" % [part, v])
	return out


## An input of inputs_of in words.
static func input_text(id: String) -> String:
	var part := id.get_slice(":", 0)
	var v := id.substr(part.length() + 1)
	if part == "keys":
		return v
	if part == "buttons":
		return Controls.plain("{%s}" % v)
	var n := v.trim_suffix("-").trim_suffix("+")
	if n == "lt" or n == "rt":
		return Controls.plain("{%s}" % n)
	var stick := "left stick" if n.begins_with("left") else "right stick"
	return "%s %s" % [stick, ("left" if v.ends_with("-") else "right") if n.ends_with("_x") else ("up" if v.ends_with("-") else "down")]


## What is shared that should not be: [input id, action, other action], one for each pair of
## actions on one input whose sections work together and that the files do not put there both.
static func clashes() -> Array:
	var on: Dictionary = {}                 # input id -> [actions on it now]
	for a in Controls.bound:
		if str(a).begins_with("ui_"):
			continue
		for id in inputs_of(Controls.def_of(str(a))):
			if not on.has(id):
				on[id] = []
			on[id].append(str(a))
	var out: Array = []
	var ids: Array = on.keys()
	ids.sort()
	for id in ids:
		var list: Array = on[id]
		for i in list.size():
			for j in range(i + 1, list.size()):
				var a: String = list[i]
				var b: String = list[j]
				var shipped: bool = inputs_of(Controls.bound[a] if Controls.bound[a] is Dictionary else {}).has(id) and inputs_of(Controls.bound[b] if Controls.bound[b] is Dictionary else {}).has(id)
				if not shipped and together(section_of(a), section_of(b)):
					out.append([id, a, b])
	return out


## Every key row's buttons (keys, pad, as shipped), in order, for the options to chain focus through.
func row_buttons() -> Array:
	var out: Array = []
	for action in _rows:
		var row: Node = find_child(str(action), true, false)
		if row == null:
			continue
		var bs: Array = []
		for b in row.get_children():
			if b is Button:
				bs.append(b)
		out.append(bs)
	return out


var _last_row := ""


func _row(action: String, label_text: String) -> Control:
	var row := HBoxContainer.new()
	row.name = action
	var label := Label.new()
	label.text = label_text
	label.custom_minimum_size.x = NAME_WIDE
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(label)
	var pair: Array = []
	for part in ["keys", "pad"]:
		var b := Button.new()
		b.name = part
		b.custom_minimum_size.x = BIND_WIDE
		b.clip_text = true
		b.focus_mode = Control.FOCUS_ALL
		b.pressed.connect(func(): listen(action, part))
		row.add_child(b)
		pair.append(b)
	var back := Button.new()
	back.name = "shipped"
	back.text = "As shipped"
	back.focus_mode = Control.FOCUS_ALL
	back.pressed.connect(func():
		_stop()
		Controls.reset(action)
		refresh())
	row.add_child(back)
	_rows[action] = pair
	return row


## Wait for the new key ("keys") or pad button ("pad") of `action`.
func listen(action: String, part: String) -> void:
	_wait_action = action
	_wait_part = part
	_wait_left = WAIT
	Controls.listening = true
	refresh()


func _stop() -> void:
	_wait_action = ""
	Controls.listening = false


func _input(event: InputEvent) -> void:
	if _wait_action == "" or not is_visible_in_tree():
		return
	var took := ""
	if event is InputEventMouseButton and event.pressed:
		_stop()                         # a click leaves it as it was
		refresh()
		get_viewport().set_input_as_handled()
		return
	if _wait_part == "keys" and event is InputEventKey and event.pressed and not event.echo:
		took = OS.get_keycode_string(event.physical_keycode if event.physical_keycode != 0 else event.keycode)
	elif _wait_part == "pad":
		took = Controls.pad_name(event)
	if event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion:
		get_viewport().set_input_as_handled()      # (nothing else sees what was pressed while it waits)
	if took == "" or not Controls.named("keys" if _wait_part == "keys" else ("buttons" if event is InputEventJoypadButton else "axes"), took):
		return
	var action := _wait_action
	_stop()
	Controls.rebind(action, _wait_part, [took])
	refresh()
	var also: Array = []
	for c in shown_clashes:
		if (c[1] == action or c[2] == action) and str(c[0]).ends_with(":" + took):
			also.append(_label_of(c[2] if c[1] == action else c[1]))
	_say.text = "%s is now %s.%s It is kept." % [_label_of(action), took if _wait_part == "keys" else Controls.bound_text(action, "pad"),
			(" %s is also %s." % [took if _wait_part == "keys" else Controls.bound_text(action, "pad"), ", ".join(also)]) if not also.is_empty() else ""]


func _process(delta: float) -> void:
	if _wait_action == "":
		return
	_wait_left -= delta
	if _wait_left <= 0.0:
		_stop()
		refresh()


func _label_of(action: String) -> String:
	for g in groups():
		for pair in g[1]:
			if pair[0] == action:
				return pair[1]
	return action


## Show what every action is bound to now.
func refresh() -> void:
	if _say == null:
		return
	for action in _rows:
		var pair: Array = _rows[action]
		for i in 2:
			var part: String = ["keys", "pad"][i]
			var waiting: bool = action == _wait_action and part == _wait_part
			pair[i].text = ("Press a key..." if part == "keys" else "Press a button...") if waiting else Controls.bound_text(action, part)
			pair[i].remove_theme_color_override("font_color")
			pair[i].tooltip_text = ""
	shown_clashes = [] if OS.get_environment("OC_REMAP_FAULT") == "clash" else clashes()
	var words: Array = []
	for c in shown_clashes:
		words.append("%s is both %s and %s" % [input_text(c[0]), _label_of(c[1]), _label_of(c[2])])
		for k in [1, 2]:
			if _rows.has(c[k]):
				var b: Button = _rows[c[k]][0 if str(c[0]).begins_with("keys:") else 1]
				b.add_theme_color_override("font_color", CLASH_COLOUR)
				b.tooltip_text = "Shared: " + words[-1]
	clash_label.visible = not words.is_empty()
	clash_label.text = "Shared, and both work at the same time: %s. Both still answer it; change one if that is not what you want." % "; ".join(words) if not words.is_empty() else ""
	if _wait_action != "":
		_say.text = "Press the new %s for \"%s\". A click leaves it as it was." % ["key" if _wait_part == "keys" else "pad button or stick", _label_of(_wait_action)]
	elif _say.text == "" or not _say.text.ends_with("It is kept."):
		_say.text = "Click a key or a button, then press the new one. Changes are kept on this machine." if Controls.keep_user else "Click a key or a button, then press the new one. (A test run: changes last until the game is closed.)"
