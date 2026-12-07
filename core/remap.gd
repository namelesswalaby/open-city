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

const Controls := preload("res://core/controls.gd")
const WAIT := 6.0
const NAME_WIDE := 300
const BIND_WIDE := 190

var _rows: Dictionary = {}               # action -> [key button, pad button]
var _wait_action := ""
var _wait_part := ""
var _wait_left := 0.0
var _say: Label


func _ready() -> void:
	name = "Keys"
	add_theme_constant_override("separation", 6)
	_say = Label.new()
	_say.add_theme_font_size_override("font_size", 12)
	_say.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_say.custom_minimum_size.x = 640
	add_child(_say)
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
	for k in keys:
		var def: Dictionary = Controls.remap[k]
		var pairs: Array = []
		for pair in def.get("actions", []):
			if pair is Array and pair.size() >= 2 and Controls.bound.has(str(pair[0])) and not shown.has(str(pair[0])) and not str(pair[0]).begins_with("ui_"):
				pairs.append([str(pair[0]), str(pair[1])])
				shown[str(pair[0])] = true
		if not pairs.is_empty():
			out.append([str(def.get("title", k)), pairs])
	var rest: Array = []
	for a in Controls.bound:
		if not shown.has(str(a)) and not str(a).begins_with("ui_"):
			rest.append([str(a), str(a).replace("_", " ").capitalize()])
	if not rest.is_empty():
		out.append(["Other", rest])
	return out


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
	_say.text = "%s is now %s. It is kept." % [_label_of(action), took if _wait_part == "keys" else Controls.bound_text(action, "pad")]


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
	if _wait_action != "":
		_say.text = "Press the new %s for \"%s\". A click leaves it as it was." % ["key" if _wait_part == "keys" else "pad button or stick", _label_of(_wait_action)]
	elif _say.text == "" or not _say.text.ends_with("It is kept."):
		_say.text = "Click a key or a button, then press the new one. Changes are kept on this machine." if Controls.keep_user else "Click a key or a button, then press the new one. (A test run: changes last until the game is closed.)"
