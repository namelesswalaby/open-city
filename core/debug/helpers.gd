extends Node
## Debug overlay 6 (core/debug_menu.gd): helpers for playing a test (item 294; walaby, 2026-12-08).
## Its panel: freeze, step one frame, slow motion; god mode; traffic off; a vehicle of any kind in
## data spawned in front of you; the weather held, the hour set or the clock sped up; and "save this
## place" with a note. Every one but the last asks the host (debug_menu.help), which does it only
## while the cheat is on. Turning this overlay off only hides the panel: what the helpers changed
## stays until changed back, or until the host turns the cheat off (debug_menu.put_back).

const TITLE := "Helpers for playing a test"
const ORDER := 60
const SLOW := [1.0, 0.5, 0.25, 0.1]
const FASTER := [1, 10, 60, 240]                 # the clock this many times faster than the day's length
const WEATHER := ["turns by itself", "clear", "overcast", "drizzle", "rain", "storm", "fog"]   # (weather_hold's order)

var main: Node
var menu: Node


func start(m: Node) -> void:
	main = m
	menu = m.debug_menu


## Every vehicle in data, by name: [[id, name]], the spawn menu's own hidden ones left out.
static func vehicles() -> Array:
	var out: Array = []
	for id in Mods.defs:
		var d: Dictionary = Mods.defs[id]
		if str(d.get("kind", "")) == "vehicle" and not d.get("hidden", false):
			out.append([str(id), str(d.get("name", id))])
	out.sort_custom(func(a, b): return a[1] < b[1])
	return out


## Spawn the vehicle `id` in front of this machine's player (the host makes it, if the cheat is on).
func spawn(id: String) -> void:
	var p: Node = main.local_player()
	if p:
		menu.help("spawn", [id, p.spawn_transform()])


func panel() -> Control:
	var box := VBoxContainer.new()
	# The pace
	var row := HBoxContainer.new()
	box.add_child(row)
	var freeze := CheckBox.new()
	freeze.text = "Freeze"
	freeze.button_pressed = menu.time_scale() == 0.0
	row.add_child(freeze)
	var step := Button.new()
	step.text = "Step a frame"
	step.pressed.connect(func() -> void: menu.help("step", 1))
	row.add_child(step)
	var slow := OptionButton.new()
	for s in SLOW:
		slow.add_item("x%s" % str(s))
	slow.selected = maxi(0, SLOW.find(menu.time_scale()))
	slow.item_selected.connect(func(i: int) -> void:
		freeze.set_pressed_no_signal(false)
		menu.help("time", SLOW[i]))
	freeze.toggled.connect(func(p: bool) -> void: menu.help("time", 0.0 if p else SLOW[slow.selected]))
	row.add_child(slow)
	# God mode and the traffic
	row = HBoxContainer.new()
	box.add_child(row)
	var god := CheckBox.new()
	god.text = "God mode"
	god.button_pressed = menu.has_god(multiplayer.get_unique_id())
	god.toggled.connect(func(p: bool) -> void: menu.help("god", p))
	row.add_child(god)
	var traffic := CheckBox.new()
	traffic.text = "Traffic"
	traffic.button_pressed = int(Rules.get_value("base:traffic", 16)) > 0
	traffic.toggled.connect(func(p: bool) -> void: menu.help("traffic", p))
	row.add_child(traffic)
	# A vehicle
	row = HBoxContainer.new()
	box.add_child(row)
	var pick := OptionButton.new()
	var list := vehicles()
	for v in list:
		pick.add_item(v[1])
	pick.custom_minimum_size.x = 170
	row.add_child(pick)
	var make := Button.new()
	make.text = "Spawn in front"
	make.pressed.connect(func() -> void:
		if pick.selected >= 0:
			spawn(list[pick.selected][0]))
	row.add_child(make)
	# The weather and the hour
	row = HBoxContainer.new()
	box.add_child(row)
	var sky := OptionButton.new()
	for w in WEATHER:
		sky.add_item(w)
	sky.selected = clampi(int(Rules.get_value("base:weather_hold", 0)), 0, 6)
	sky.item_selected.connect(func(i: int) -> void: menu.help("weather", i))
	row.add_child(sky)
	var fast := OptionButton.new()
	for f in FASTER:
		fast.add_item("clock x%d" % f)
	fast.item_selected.connect(func(i: int) -> void: menu.help("clock", FASTER[i]))
	row.add_child(fast)
	row = HBoxContainer.new()
	box.add_child(row)
	var hour := HSlider.new()
	hour.min_value = 0.0
	hour.max_value = 23.75
	hour.step = 0.25
	hour.value = float(Rules.get_value("base:time_of_day", 13.0))
	hour.custom_minimum_size.x = 180
	var said := Label.new()
	said.text = "%05.2f" % hour.value
	hour.value_changed.connect(func(h: float) -> void: said.text = "%05.2f" % h)
	hour.drag_ended.connect(func(_c: bool) -> void: menu.help("hour", hour.value))
	row.add_child(hour)
	row.add_child(said)
	# Save this place
	row = HBoxContainer.new()
	box.add_child(row)
	var note := LineEdit.new()
	note.placeholder_text = "a note for this place"
	note.custom_minimum_size.x = 170
	row.add_child(note)
	var save := Button.new()
	save.text = "Save this place"
	save.pressed.connect(func() -> void:
		main.play_info.save_place(note.text)
		note.text = "")
	row.add_child(save)
	return box


func report() -> Dictionary:
	return {"scale": menu.time_scale(), "god": menu.has_god(multiplayer.get_unique_id()), "vehicles": vehicles().size()}
