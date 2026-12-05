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
## A pad's right stick, kept with them: "pad_look" (look speed, a multiplier on the
## controls file's, 0.25 to 2.5), "pad_dead" (the stick's dead zone, also a multiplier,
## 0.5 to 3) and "pad_invert" (up and down swapped). See core/controls.gd.
##
## "pad_kind" is which pad's buttons the hints and the list of controls draw: "" for
## whatever pad is in the hand, or a kind from the controls files ("xbox", "playstation").
##
## And how running works: "run_toggle" off, the run key is held; on, a press switches
## running on and another switches it off (it also drops when you stand still).
##
## A sound joins in by playing on a bus made with Options.bus(): anything else that
## makes a sound, a mod included, picks one of the names "Cars", "Effects", "Voices".

const Controls := preload("res://core/controls.gd")
const LEAST := -41.0
const MOST := 6.0
const PATH := "user://options.cfg"
const LABEL_WIDE := 100
const ROWS := [["master", "Master"], ["radio", "Radio"], ["cars", "Cars"], ["effects", "Effects"], ["voices", "Voices"]]
const SHIPPED := {"master": 0.0, "radio": -5.0, "cars": 0.0, "effects": 0.0, "voices": 0.0}

static var values: Dictionary = SHIPPED.duplicate()
static var keep := false                 # write changes to `path` (switched on by start())
static var path := PATH
static var hints_on := true              # show the control hints (core/hints.gd)
static var hints_seen: Dictionary = {}   # hint id -> times shown on this machine
static var pad_look := 1.0               # right stick turn speed, times the controls file's
static var pad_dead := 1.0               # right stick dead zone, times the controls file's
static var pad_invert := false           # push up to look down
static var pad_kind := ""                # draw this kind of pad's buttons ("" = the pad in use)
static var run_toggle := false           # the run key switches running on and off instead of being held
static var writes := 0                   # times the file was written (for tests)
static var _buses: Dictionary = {}       # bus name -> [group, the level it has with the group at 0]

var _sliders: Dictionary = {}
var _readouts: Dictionary = {}
var _hints_box: CheckBox
var _pad_sliders: Dictionary = {}         # "look" / "dead" -> [slider, readout]
var _invert_box: CheckBox
var _run_box: CheckBox
var _kind_pick: OptionButton
var show_help: Callable                  # called when "Every control" is pressed
var closed: Callable                     # called when Resume is pressed
var leave: Callable                      # called when "Leave to the title screen" is pressed


## Read the file (if `use_file`) and make the buses that have no other owner.
static func start(use_file: bool) -> void:
	values = SHIPPED.duplicate()
	hints_on = true
	hints_seen = {}
	pad_look = 1.0
	pad_dead = 1.0
	pad_invert = false
	pad_kind = ""
	run_toggle = false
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
			pad_look = clampf(float(file.get_value("pad", "look", 1.0)), 0.25, 2.5)
			pad_dead = clampf(float(file.get_value("pad", "dead", 1.0)), 0.5, 3.0)
			pad_invert = bool(file.get_value("pad", "invert", false))
			pad_kind = str(file.get_value("pad", "kind", ""))
			run_toggle = bool(file.get_value("controls", "run_toggle", false))
	Controls.kind_forced = pad_kind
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
	file.set_value("pad", "look", pad_look)
	file.set_value("pad", "dead", pad_dead)
	file.set_value("pad", "invert", pad_invert)
	file.set_value("pad", "kind", pad_kind)
	file.set_value("controls", "run_toggle", run_toggle)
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


## Set one of the pad's numbers ("look", "dead", or "invert" as 0 or 1) and keep it.
static func set_pad(key: String, v: float, write: bool = true) -> void:
	match key:
		"look": pad_look = clampf(v, 0.25, 2.5)
		"dead": pad_dead = clampf(v, 0.5, 3.0)
		"invert": pad_invert = v >= 0.5
		_: return
	if write:
		save()


## Which pad's buttons to draw: "" for the one in use, or a kind the controls files know.
static func set_pad_kind(k: String, write: bool = true) -> void:
	pad_kind = k if Controls.pads.has(k) else ""
	Controls.kind_forced = pad_kind
	if write:
		save()


static func set_run_toggle(on: bool, write: bool = true) -> void:
	run_toggle = on
	if write:
		save()


static func text_of(db: float) -> String:
	return "off" if db <= LEAST else "%+d dB" % roundi(db)


# --- the panel ---

func _ready() -> void:
	hide()
	var pad := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 14)
	add_child(pad)
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 8)
	pad.add_child(all)
	var heading := Label.new()
	heading.text = "OPTIONS"
	all.add_child(heading)
	var note := Label.new()
	note.text = "This machine's own settings. They are remembered."
	note.add_theme_font_size_override("font_size", 12)
	all.add_child(note)
	# Two columns: sound and hints on the left, the controls and the pad on the right.
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 28)
	all.add_child(columns)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	columns.add_child(list)
	_section(list, "SOUND")
	for row_def in ROWS:
		var group: String = row_def[0]
		var row := HBoxContainer.new()
		list.add_child(row)
		var label := Label.new()
		label.text = row_def[1]
		label.custom_minimum_size.x = LABEL_WIDE
		row.add_child(label)
		var slider := HSlider.new()
		slider.min_value = LEAST
		slider.max_value = MOST
		slider.step = 1.0
		slider.custom_minimum_size.x = 280
		slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		slider.focus_mode = Control.FOCUS_ALL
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
	_section(list, "HINTS")
	var hint_row := HBoxContainer.new()
	list.add_child(hint_row)
	_hints_box = CheckBox.new()
	_hints_box.text = "Show control hints"
	_hints_box.focus_mode = Control.FOCUS_ALL
	_hints_box.toggled.connect(func(on: bool): set_hints(on))
	hint_row.add_child(_hints_box)
	var again := Button.new()
	again.text = "Show them all again"
	again.focus_mode = Control.FOCUS_ALL
	again.pressed.connect(func():
		set_hints(true, true)
		refresh())
	hint_row.add_child(again)
	var every := Button.new()
	every.text = "Every control (F1)"
	every.focus_mode = Control.FOCUS_ALL
	every.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	every.pressed.connect(func():
		if show_help.is_valid():
			show_help.call())
	list.add_child(every)
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	columns.add_child(list)
	_section(list, "CONTROLS")
	_run_box = CheckBox.new()
	_run_box.text = "Run: one press switches it on, another off (instead of holding)"
	_run_box.focus_mode = Control.FOCUS_ALL
	_run_box.toggled.connect(func(on: bool): set_run_toggle(on))
	list.add_child(_run_box)
	var auto := Label.new()
	auto.text = "N walks on by itself; forward or back stops it. With the run switch on, it runs."
	auto.add_theme_font_size_override("font_size", 12)
	list.add_child(auto)
	_section(list, "PAD")
	for pad_def in [["look", "Look speed", 0.25, 2.5], ["dead", "Dead zone", 0.5, 3.0]]:
		var key: String = pad_def[0]
		var row := HBoxContainer.new()
		list.add_child(row)
		var label := Label.new()
		label.text = pad_def[1]
		label.custom_minimum_size.x = LABEL_WIDE
		row.add_child(label)
		var slider := HSlider.new()
		slider.min_value = pad_def[2]
		slider.max_value = pad_def[3]
		slider.step = 0.05
		slider.custom_minimum_size.x = 280
		slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		slider.focus_mode = Control.FOCUS_ALL
		row.add_child(slider)
		var readout := Label.new()
		readout.custom_minimum_size.x = 64
		readout.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(readout)
		_pad_sliders[key] = [slider, readout]
		slider.value_changed.connect(func(v: float):
			set_pad(key, v)
			readout.text = "x%.2f" % v)
	_invert_box = CheckBox.new()
	_invert_box.text = "Push up to look down"
	_invert_box.focus_mode = Control.FOCUS_ALL
	_invert_box.toggled.connect(func(on: bool): set_pad("invert", 1.0 if on else 0.0))
	list.add_child(_invert_box)
	var kind_row := HBoxContainer.new()
	list.add_child(kind_row)
	var kind_label := Label.new()
	kind_label.text = "Buttons shown as"
	kind_label.custom_minimum_size.x = LABEL_WIDE
	kind_row.add_child(kind_label)
	_kind_pick = OptionButton.new()
	_kind_pick.focus_mode = Control.FOCUS_ALL
	_kind_pick.add_item("The pad in use")
	_kind_pick.set_item_metadata(0, "")
	for k in Controls.kinds():
		_kind_pick.add_item(str(Controls.pads[k].get("name", k)))
		_kind_pick.set_item_metadata(_kind_pick.item_count - 1, k)
	_kind_pick.item_selected.connect(func(i: int): set_pad_kind(str(_kind_pick.get_item_metadata(i))))
	kind_row.add_child(_kind_pick)
	list = all
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	list.add_child(buttons)
	var reset := Button.new()
	reset.text = "As shipped"
	reset.focus_mode = Control.FOCUS_ALL
	reset.pressed.connect(func():
		for group in SHIPPED:
			set_value(group, SHIPPED[group])
		set_pad("look", 1.0)
		set_pad("dead", 1.0)
		set_pad("invert", 0.0)
		set_pad_kind("")
		set_run_toggle(false)
		refresh())
	buttons.add_child(reset)
	var resume := Button.new()
	resume.text = "Back to the game (Esc, or Start)"
	resume.focus_mode = Control.FOCUS_ALL
	resume.pressed.connect(func():
		if closed.is_valid():
			closed.call())
	buttons.add_child(resume)
	var quit_row := HBoxContainer.new()
	quit_row.alignment = BoxContainer.ALIGNMENT_END
	list.add_child(quit_row)
	var leave_btn := Button.new()
	leave_btn.text = "Leave to the title screen"
	leave_btn.focus_mode = Control.FOCUS_ALL
	leave_btn.pressed.connect(func():
		if leave.is_valid():
			leave.call())
	quit_row.add_child(leave_btn)
	var quit_btn := Button.new()
	quit_btn.text = "Quit"
	quit_btn.focus_mode = Control.FOCUS_ALL
	quit_btn.pressed.connect(func(): get_tree().quit())
	quit_row.add_child(quit_btn)
	visibility_changed.connect(refresh)
	refresh()


## A heading for a group of settings.
func _section(list: Control, title: String) -> void:
	var label := Label.new()
	label.text = title
	label.add_theme_font_size_override("font_size", 12)
	label.modulate = Color(1.0, 0.95, 0.75)
	list.add_child(label)


## Show the numbers as they are now (the radio's may have been moved from the car).
func refresh() -> void:
	for group in _sliders:
		_sliders[group].set_value_no_signal(value(group))
		_readouts[group].text = text_of(value(group))
	if _hints_box != null:
		_hints_box.set_pressed_no_signal(hints_on)
	for key in _pad_sliders:
		_pad_sliders[key][0].set_value_no_signal(pad_look if key == "look" else pad_dead)
		_pad_sliders[key][1].text = "x%.2f" % (pad_look if key == "look" else pad_dead)
	if _invert_box != null:
		_invert_box.set_pressed_no_signal(pad_invert)
	if _run_box != null:
		_run_box.set_pressed_no_signal(run_toggle)
	if _kind_pick != null:
		for i in _kind_pick.item_count:
			if str(_kind_pick.get_item_metadata(i)) == pad_kind:
				_kind_pick.select(i)


func _process(_delta: float) -> void:
	if visible and not is_equal_approx(_sliders["radio"].value, value("radio")):
		refresh()
