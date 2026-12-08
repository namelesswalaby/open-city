extends Node
## The testers' debug menu (item 293, part one): overlays that show why.
##
## Off unless the host turns on the rule "Testers' debug menu (cheat)" (base:debug_menu), as the
## map's teleport is (core/map_view.gd). Then the action "debug_menu" (F7) opens a small panel of
## toggles at the top right; F7 again, or Esc, puts it away. The overlays that are on stay on.
##
## Each overlay is a script of its own: every .gd file in core/debug/, then in each mod's debug/
## folder (a mod adds one by dropping a file there; a file of the same name as one before it takes
## its place). An overlay script:
##     extends Node3D (or Node)
##     const TITLE := "What it shows"         the menu's words
##     const ORDER := 10                      where it stands in the menu, smallest first
##     func start(main: Node) -> void         called once it is in the tree, turned on
##     func panel() -> Control                (optional) more controls, shown under its toggle while on
##     func report() -> Dictionary            (optional) what it shows, as numbers, for the checks
## Turning one off frees it, so an overlay that is off costs nothing: with all off, nothing of
## this menu runs a frame (the menu itself has no _process).
##
## Headless and for the checks: -- --debug=labels,networks turns those on at once (the cheat
## is set on first, on the host), and tools/debug_menu.gd checks each.

const DIR := "res://core/debug/"
const RULE := "base:debug_menu"

var main: Node
var found: Array = []            # [{id, path, title, order}], in menu order
var on: Dictionary = {}          # id -> the overlay's node
var _layer: CanvasLayer
var _panel: PanelContainer
var _list: VBoxContainer
var _boxes: Dictionary = {}      # id -> CheckBox
var _extras: Dictionary = {}     # id -> the overlay's own panel, while on
var _mouse_was := Input.MOUSE_MODE_VISIBLE


func setup(m: Node) -> void:
	main = m
	name = "DebugMenu"
	m.add_child(self)
	found = scan()
	Rules.changed.connect(_on_rule)
	_from_args.call_deferred()


func _from_args() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--debug="):
			if multiplayer.is_server():
				Rules.set_value(RULE, true)
			for id in arg.get_slice("=", 1).split(",", false):
				turn(id, true)


## Every overlay script there is: core/debug/ first, then each mod's debug/ folder.
static func scan() -> Array:
	var by_id: Dictionary = {}
	var dirs: Array = [DIR]
	for root in Mods.mod_roots():
		var r := str(root)
		var da := DirAccess.open(r)
		if da == null:
			continue
		for mod_dir in da.get_directories():
			dirs.append(r.path_join(mod_dir).path_join("debug") + "/")
	for d: String in dirs:
		var da := DirAccess.open(d)
		if da == null:
			continue
		for f in da.get_files():
			if f.ends_with(".gd"):
				var path := d.path_join(f)
				var script = load(path)
				if script == null:
					continue
				var consts: Dictionary = script.get_script_constant_map()
				by_id[f.get_basename()] = {"id": f.get_basename(), "path": path,
						"title": str(consts.get("TITLE", f.get_basename())), "order": int(consts.get("ORDER", 100))}
	var out := by_id.values()
	out.sort_custom(func(a, b): return [a["order"], a["id"]] < [b["order"], b["id"]])
	return out


func allowed() -> bool:
	return bool(Rules.get_value(RULE, false))


## Turn an overlay on or off. Returns true if it is on afterwards.
func turn(id: String, want: bool) -> bool:
	if want and not allowed():
		return false
	if not want:
		if on.has(id):
			var n: Node = on[id]
			on.erase(id)
			if _extras.has(id):
				(_extras[id] as Control).queue_free()
				_extras.erase(id)
			n.queue_free()
		_tick_box(id, false)
		return false
	if on.has(id):
		return true
	for e: Dictionary in found:
		if e["id"] == id:
			var n: Node = load(e["path"]).new()
			n.name = "Debug_" + id
			main.add_child(n)
			on[id] = n
			if n.has_method("start"):
				n.start(main)
			if _list and n.has_method("panel"):
				_add_extra(id, n.panel())
			_tick_box(id, true)
			return true
	return false


func _on_rule(id: String, value) -> void:
	if id == RULE and not bool(value):
		for o in on.keys():
			turn(o, false)
		close()


func _unhandled_input(event: InputEvent) -> void:
	if not InputMap.has_action("debug_menu"):
		return
	if event.is_action_pressed("debug_menu"):
		if is_open():
			close()
		elif allowed():
			open()
		else:
			main.toast("The debug menu is a cheat: the host turns it on in the rules (R)")
		get_viewport().set_input_as_handled()
	elif is_open() and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func is_open() -> bool:
	return _layer != null and _layer.visible


func open() -> void:
	if _layer == null:
		_build()
	_layer.visible = true
	_mouse_was = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	if is_open():
		_layer.visible = false
		Input.mouse_mode = _mouse_was


func _build() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 90
	add_child(_layer)
	_panel = PanelContainer.new()
	_panel.anchor_left = 1.0
	_panel.anchor_right = 1.0
	_panel.offset_left = -360
	_panel.offset_right = -12
	_panel.offset_top = 12
	_layer.add_child(_panel)
	_list = VBoxContainer.new()
	_panel.add_child(_list)
	var head := Label.new()
	head.text = "Debug (cheat)    F7 or Esc: put away"
	_list.add_child(head)
	for e: Dictionary in found:
		var box := CheckBox.new()
		box.text = e["title"]
		box.button_pressed = on.has(e["id"])
		var id: String = e["id"]
		box.toggled.connect(func(p: bool) -> void: turn(id, p))
		_list.add_child(box)
		_boxes[id] = box
		if on.has(id) and (on[id] as Node).has_method("panel"):
			_add_extra(id, on[id].panel())


func _add_extra(id: String, c: Control) -> void:
	if c == null or not _boxes.has(id):
		return
	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 24)
	margin.add_child(c)
	_list.add_child(margin)
	_list.move_child(margin, (_boxes[id] as Control).get_index() + 1)
	_extras[id] = margin


func _tick_box(id: String, p: bool) -> void:
	if _boxes.has(id):
		(_boxes[id] as CheckBox).set_pressed_no_signal(p)
