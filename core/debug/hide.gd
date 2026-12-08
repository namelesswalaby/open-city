extends Node
## Debug overlay 4 (core/debug_menu.gd): "don't draw" toggles by kind, with the frame time beside
## each, so a slow place says which kind costs it (items 262 and 265, the frame rate).
## Hiding only stops the drawing: everything still moves and collides. "Measure each" times the
## frames with all drawn, then with each kind hidden in turn (SETTLE seconds to settle, then
## SAMPLE seconds counted), and writes beside each kind what hiding it saves, in milliseconds a frame.
## The kinds, and how each is found:
##   people     the group "npcs" and the far crowd's people (main.far_crowd)
##   vehicles   the group "vehicles"
##   buildings  the city's built blocks (each cell's "root")
##   stand-ins  the far view (the city's FarView and FarCountry)
##   props      the groups "grabbable" and "debris" that are not people or vehicles
##   water      the city's Water children and the falls

const TITLE := "Don't draw, by kind, with the frame time"
const ORDER := 40
const KINDS := ["people", "vehicles", "buildings", "stand-ins", "props", "water"]
const SETTLE := 0.5
const SAMPLE := 1.0
const EVERY := 0.5

var main: Node
var hidden: Dictionary = {}      # kind -> true while it is not drawn
var saves: Dictionary = {}       # kind -> ms a frame saved by hiding it (from the last measure)
var base_ms := 0.0               # ms a frame with all drawn (from the last measure)
var measuring := false
var _hid: Dictionary = {}        # node -> the kind that hid it (only nodes that were visible)
var _boxes: Dictionary = {}
var _labels: Dictionary = {}
var _t := 0.0
var _due := false                # a node joined the tree while something is hidden: look again before the frame is drawn
var follow := true               # (false only for the check's made fault: things made since wait for the half-second sweep)


func start(m: Node) -> void:
	main = m
	get_tree().node_added.connect(_on_added)
	Hooks.on("cell_loaded", _on_cell_loaded)


## A block finished building: city.gd shows its root (added to the tree hidden, long before) and
## then says so, so a hidden "buildings" is put back on it at once, before the frame is drawn.
func _on_cell_loaded(_info: Dictionary) -> void:
	if follow and hidden.has("buildings"):
		_apply("buildings")


## A car put on the road, a person made, a prop dropped: if its kind is hidden it must come in
## hidden, not be drawn until the next sweep (item 305: a block that loaded mid-check was drawn).
## Deferred calls run after this frame's processing and before it is drawn. (A block is caught by
## _on_cell_loaded: its root joins the tree hidden and is only shown when it is finished.)
func _on_added(_n: Node) -> void:
	if follow and not hidden.is_empty() and not _due:
		_due = true
		_catch_up.call_deferred()


func _catch_up() -> void:
	_due = false
	for k in hidden:
		_apply(k)


func _exit_tree() -> void:
	for k in KINDS:
		set_hidden(k, false)


func _process(delta: float) -> void:
	_t -= delta
	if _t <= 0.0:
		_t = EVERY
		for k in hidden:          # (things made since: a car put on the road, a block built)
			_apply(k)


## The nodes of one kind there are now.
func nodes_of(kind: String) -> Array:
	var out: Array = []
	var city = main.get("city")
	match kind:
		"people":
			out.append_array(get_tree().get_nodes_in_group("npcs"))
			if main.get("far_crowd"):
				out.append(main.far_crowd)
		"vehicles":
			out.append_array(get_tree().get_nodes_in_group("vehicles"))
		"buildings":
			if city:
				for cell in city.cells.values():
					if cell is Dictionary and cell.get("root") is Node3D and is_instance_valid(cell["root"]):
						out.append(cell["root"])
		"stand-ins":
			if city:
				for nm in ["FarView", "FarCountry"]:
					if city.has_node(nm):
						out.append(city.get_node(nm))
		"props":
			for g in ["grabbable", "debris"]:
				for n in get_tree().get_nodes_in_group(g):
					if not n.is_in_group("npcs") and not n.is_in_group("vehicles") and not out.has(n):
						out.append(n)
		"water":
			if city:
				for c in city.get_children():
					if c.name.begins_with("Water") or c.name == "Foam" or c.name == "Sheet":
						out.append(c)
	return out.filter(func(n): return n is Node3D)


## How many of a kind are drawn now (for the checks).
func drawn_of(kind: String) -> int:
	return nodes_of(kind).filter(func(n): return (n as Node3D).is_visible_in_tree()).size()


func set_hidden(kind: String, want: bool) -> void:
	if want:
		hidden[kind] = true
		_apply(kind)
	else:
		hidden.erase(kind)
		for n in _hid.keys():
			if _hid[n] == kind:
				if is_instance_valid(n):
					(n as Node3D).visible = true
				_hid.erase(n)
	if _boxes.has(kind):
		(_boxes[kind] as CheckBox).set_pressed_no_signal(want)


func _apply(kind: String) -> void:
	for n: Node3D in nodes_of(kind):
		if n.visible and not _hid.has(n):
			n.visible = false
			_hid[n] = kind


## The mean frame time over `secs`, in ms.
func _frames(secs: float) -> float:
	var t0 := Time.get_ticks_usec()
	var n := 0
	while float(Time.get_ticks_usec() - t0) / 1e6 < secs:
		await get_tree().process_frame
		n += 1
	return float(Time.get_ticks_usec() - t0) / 1000.0 / maxf(1.0, n)


## Time the frames with all drawn, then with each kind hidden in turn. What was hidden before is
## hidden again after.
func measure() -> void:
	if measuring:
		return
	measuring = true
	var was := hidden.keys()
	for k in KINDS:
		set_hidden(k, false)
	await get_tree().create_timer(SETTLE).timeout
	base_ms = await _frames(SAMPLE)
	for k in KINDS:
		set_hidden(k, true)
		await get_tree().create_timer(SETTLE).timeout
		saves[k] = base_ms - await _frames(SAMPLE)
		set_hidden(k, false)
		_show(k)
	for k in was:
		set_hidden(k, true)
	measuring = false


func _show(kind: String) -> void:
	if _labels.has(kind) and is_instance_valid(_labels[kind]):
		(_labels[kind] as Label).text = "%+.2f ms" % -float(saves[kind]) if saves.has(kind) else "-"


func panel() -> Control:
	var box := VBoxContainer.new()
	for k in KINDS:
		var row := HBoxContainer.new()
		var cb := CheckBox.new()
		cb.text = "hide " + k
		cb.custom_minimum_size.x = 170
		cb.button_pressed = hidden.has(k)
		var kind: String = k
		cb.toggled.connect(func(p: bool) -> void: set_hidden(kind, p))
		row.add_child(cb)
		var l := Label.new()
		row.add_child(l)
		_boxes[k] = cb
		_labels[k] = l
		_show(k)
		box.add_child(row)
	var go := Button.new()
	go.text = "Measure each (frame time saved by hiding it)"
	go.pressed.connect(measure)
	box.add_child(go)
	return box


func report() -> Dictionary:
	var drawn := {}
	for k in KINDS:
		drawn[k] = drawn_of(k)
	return {"hidden": hidden.keys(), "drawn": drawn, "base_ms": base_ms, "saves": saves.duplicate()}
