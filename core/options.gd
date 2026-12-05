extends PanelContainer
## The options menu (Esc), and what it keeps: this machine's own settings, which are not
## the game's rules and are never sent to anyone. So far: five levels, in dB.
##
##     Master    everything (bus 0)
##     Radio     the car radio, as its own level (-5 as shipped); the up and down arrows
##               in a car move the same number
##     Cars      engines, tyres, horns, sirens, crashes, breaking glass
##     Effects   gunshots, blows, falls, splashes
##     Voices    what people say and shout
##
## Master, Cars, Effects and Voices are trims: 0 is the level the game was mixed at. At
## the bottom of a slider (LEAST) the thing is muted. They are written to PATH when they
## change and read when the game starts; a test run neither reads nor writes it.
##
## A sound joins in by playing on a bus made with Options.bus(): anything else that
## makes a sound, a mod included, picks one of the names "Cars", "Effects", "Voices".

const LEAST := -41.0
const MOST := 6.0
const PATH := "user://options.cfg"
const ROWS := [["master", "Master"], ["radio", "Radio"], ["cars", "Cars"], ["effects", "Effects"], ["voices", "Voices"]]
const SHIPPED := {"master": 0.0, "radio": -5.0, "cars": 0.0, "effects": 0.0, "voices": 0.0}

static var values: Dictionary = SHIPPED.duplicate()
static var keep := false                 # write changes to `path` (switched on by start())
static var path := PATH
static var hints_on := true              # show the control hints (core/hints.gd)
static var hints_seen: Dictionary = {}   # hint id -> times shown on this machine
static var writes := 0                   # times the file was written (for tests)
static var _buses: Dictionary = {}       # bus name -> [group, the level it has with the group at 0]

var _sliders: Dictionary = {}
var _readouts: Dictionary = {}
var _hints_box: CheckBox
var closed: Callable                     # called when Resume is pressed


## Read the file (if `use_file`) and make the buses that have no other owner.
static func start(use_file: bool) -> void:
	values = SHIPPED.duplicate()
	hints_on = true
	hints_seen = {}
	keep = use_file
	if use_file:
		var file := ConfigFile.new()
		if file.load(path) == OK:
			for group in SHIPPED:
				values[group] = clampf(float(file.get_value("volume", group, SHIPPED[group])), LEAST, MOST)
			hints_on = bool(file.get_value("hints", "on", true))
			var seen = file.get_value("hints", "seen", {})
			if seen is Dictionary:
				hints_seen = seen
	bus("Effects", "effects", 0.0)
	bus("Voices", "voices", 0.0)
	_apply()


## Make a bus (once) and put it under one of the levels. `base_db` is where it sits with that level at 0.
static func bus(bus_name: String, group: String, base_db: float, effect: AudioEffect = null) -> void:
	var i := AudioServer.get_bus_index(bus_name)
	if i == -1:
		AudioServer.add_bus()
		i = AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus_name)
		AudioServer.set_bus_send(i, "Master")
		if effect:
			AudioServer.add_bus_effect(i, effect)
	_buses[bus_name] = [group, base_db]
	_apply()


static func value(group: String) -> float:
	return float(values.get(group, 0.0))


static func set_value(group: String, db: float, write: bool = true) -> void:
	db = clampf(db, LEAST, MOST)
	if not values.has(group) or is_equal_approx(db, float(values[group])):
		return
	values[group] = db
	_apply()
	if write:
		save()


## Write everything to the file (if this run keeps one).
static func save() -> void:
	if not keep:
		return
	var file := ConfigFile.new()
	for g in values:
		file.set_value("volume", g, values[g])
	file.set_value("hints", "on", hints_on)
	file.set_value("hints", "seen", hints_seen)
	file.save(path)
	writes += 1


static func hint_shown(id: String) -> void:
	hints_seen[id] = int(hints_seen.get(id, 0)) + 1
	save()


static func set_hints(on: bool, forget: bool = false) -> void:
	hints_on = on
	if forget:
		hints_seen = {}
	save()


static func _apply() -> void:
	AudioServer.set_bus_volume_db(0, value("master"))
	AudioServer.set_bus_mute(0, value("master") <= LEAST)
	for bus_name in _buses:
		var i := AudioServer.get_bus_index(bus_name)
		if i == -1:
			continue
		var level := value(_buses[bus_name][0])
		AudioServer.set_bus_volume_db(i, float(_buses[bus_name][1]) + level)
		AudioServer.set_bus_mute(i, level <= LEAST)


static func text_of(db: float) -> String:
	return "off" if db <= LEAST else "%+d dB" % roundi(db)


# --- the panel ---

func _ready() -> void:
	hide()
	var pad := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 14)
	add_child(pad)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	pad.add_child(list)
	var heading := Label.new()
	heading.text = "OPTIONS"
	list.add_child(heading)
	var note := Label.new()
	note.text = "This machine's own settings. They are remembered."
	note.add_theme_font_size_override("font_size", 12)
	list.add_child(note)
	for row_def in ROWS:
		var group: String = row_def[0]
		var row := HBoxContainer.new()
		list.add_child(row)
		var label := Label.new()
		label.text = row_def[1]
		label.custom_minimum_size.x = 90
		row.add_child(label)
		var slider := HSlider.new()
		slider.min_value = LEAST
		slider.max_value = MOST
		slider.step = 1.0
		slider.custom_minimum_size.x = 280
		slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		slider.focus_mode = Control.FOCUS_NONE
		row.add_child(slider)
		var readout := Label.new()
		readout.custom_minimum_size.x = 64
		readout.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(readout)
		_sliders[group] = slider
		_readouts[group] = readout
		slider.value_changed.connect(func(v: float):
			set_value(group, v)
			readout.text = text_of(v))
	var hint_row := HBoxContainer.new()
	list.add_child(hint_row)
	_hints_box = CheckBox.new()
	_hints_box.text = "Show control hints"
	_hints_box.focus_mode = Control.FOCUS_NONE
	_hints_box.toggled.connect(func(on: bool): set_hints(on))
	hint_row.add_child(_hints_box)
	var again := Button.new()
	again.text = "Show them all again"
	again.focus_mode = Control.FOCUS_NONE
	again.pressed.connect(func():
		set_hints(true, true)
		refresh())
	hint_row.add_child(again)
	var f1 := Label.new()
	f1.text = "F1 in the game lists every control."
	f1.add_theme_font_size_override("font_size", 12)
	list.add_child(f1)
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	list.add_child(buttons)
	var reset := Button.new()
	reset.text = "As shipped"
	reset.focus_mode = Control.FOCUS_NONE
	reset.pressed.connect(func():
		for group in SHIPPED:
			set_value(group, SHIPPED[group])
		refresh())
	buttons.add_child(reset)
	var resume := Button.new()
	resume.text = "Back to the game (Esc)"
	resume.focus_mode = Control.FOCUS_NONE
	resume.pressed.connect(func():
		if closed.is_valid():
			closed.call())
	buttons.add_child(resume)
	visibility_changed.connect(refresh)
	refresh()


## Show the numbers as they are now (the radio's may have been moved from the car).
func refresh() -> void:
	for group in _sliders:
		_sliders[group].set_value_no_signal(value(group))
		_readouts[group].text = text_of(value(group))
	if _hints_box != null:
		_hints_box.set_pressed_no_signal(hints_on)


func _process(_delta: float) -> void:
	if visible and not is_equal_approx(_sliders["radio"].value, value("radio")):
		refresh()
