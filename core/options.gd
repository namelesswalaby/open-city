extends PanelContainer
## The options menu (Esc), and what it keeps: this machine's own settings, which are not
## the game's rules and are never sent to anyone. Three tabs: "Sound", the mixer, "Game"
## (hints, controls, the pad) and "Keys" (every control rebound: core/remap.gd).
##
## The mixer: a level each, in dB, every one on buses of its own (MIX below):
##
##     Master               everything (bus 0)
##     Engines              cars', bikes' and aircraft's engines            bus Engines
##     Sirens               police, ambulance and fire sirens               bus Sirens
##     Horns                                                                bus Horns
##     Tyres and crashes    skids, crashes, breaking glass                  bus Crashes
##     Gunfire              every shot, a launcher's too                    bus Gunfire
##     Explosions           blasts, a tank's shell, a burning car           bus Explosions
##     Voices               what people say and shout                       bus Voices
##     Footsteps            the body: steps, falls, splashes, being hurt,
##                          a board's roll                                  bus Foley
##     Ambience             the city's and the country's air: the weather's
##                          beds and thunder, places' loops, machines, bells bus Ambience
##     Radio                the car radio as a whole, its own level (-5 as shipped); the
##                          up and down arrows in a car move the same number
##                                                         buses Radio, RadioOutside
##     Radio music          the radio's songs          buses RadioMusic, RadioOutsideMusic
##     Radio hosts          the radio's talk           buses RadioHosts, RadioOutsideHosts
##                          (which is which: core/radio.gd, a track's "kind")
##
## The car buses send to "Cars" (the --car-volume trim, no slider of its own) and the rest
## to "Effects" (0 dB): the two old names, which a mod's sound may still pick, and then
## only Master moves it. Everything but Radio is a trim: 0 is the level the game was mixed
## at. At the bottom of a slider (LEAST) the thing is muted. They are written to PATH when
## they change and read when the game starts; a test run neither reads nor writes it. A
## file from before the mixer ("cars", "effects") is read into the levels that replaced them,
## and one from before Ambience had a level of its own (item 238: it was "Footsteps, city air",
## the key "foley") has that one level read into both "foley" and "ambience".
##
## A pad's right stick, kept with them: "pad_look" (look speed, a multiplier on the
## controls file's, 0.25 to 2.5), "pad_dead" (the stick's dead zone, also a multiplier,
## 0.5 to 3, every stick and trigger) and "pad_invert" (up and down swapped). See core/controls.gd.
## "pad_curve" and "pad_rate" (0.5 to 2): the steering curve and how fast the wheels follow
## the stick, multipliers on the file's; "pad_rumble" (0 off to 1.5) and "pad_light" (the
## light bar shows the wanted level): core/rumble.gd.
##
## "pad_kind" is which pad's buttons the hints and the list of controls draw: "" for
## whatever pad is in the hand, or a kind from the controls files ("xbox", "playstation").
##
## And how running works: "run_toggle" off, the run key is held; on, a press switches
## running on and another switches it off (it also drops when you stand still).
##
## "speed_unit": the driving HUD's speed (core/drive_hud.gd), "km/h" or "mph"; "" = what
## hud/driving.json says.
##
## "hud_bars" (item 457): when the player's health bar and the vehicle's bar are seen, "auto"
## (they hide while they say nothing: whole and calm), "always" or "off". core/combat.gd and
## core/drive_hud.gd read it every frame, so a change shows at once.
##
## "flashes": how lightning lights the world on this machine (core/lightning.gd), "full", "soft"
## or "off": flashing light harms some people, and a look is each player's to turn down.
##
## "play_log": the play log (core/play_info.gd), a line a second of frames, place and what is
## going on, to user://playlog_<date>.txt. On by default in a debug build, off in an exported one.
##
## A sound joins in by playing on one of the buses in MIX (a mod's sound too: pick the
## name that says what it is). `-- --host --options` fails if any sound plays elsewhere.
##
## "text_size": how big everything drawn over the game is, on top of its growing with the
## window (item 216): "small", "normal", "large" or "larger", TEXT_SIZES times what the
## window gives. It is the root's content scale (project.godot stretches canvas items, so a
## 1080p screen already draws the 1152x648 layout 1.67 times as big): every menu, card, hint
## and HUD line grows together and keeps its place. tools/text_size.gd holds the floors.
##
## "window": how the game's window opens, "maximized" (as shipped), "fullscreen" or
## "windowed": as the player last left it, read back at the next start. Only a real play
## (start(true), with a window) sets or keeps it; a test's window is left as Godot opens it.

const Controls := preload("res://core/controls.gd")
const Rumble := preload("res://core/rumble.gd")
const MenuTheme := preload("res://core/menu_theme.gd")
const Remap := preload("res://core/remap.gd")
const WRAP_WIDE := 520                   # the longest a line of the Game tab runs before it wraps
const LEAST := -41.0
const MOST := 6.0
const PATH := "user://options.cfg"
const FLASHES := ["full", "soft", "off"]
const HUD_BARS := ["auto", "always", "off"]
const TEXT_SIZES := {"small": 0.92, "normal": 1.0, "large": 1.3, "larger": 1.6}
const TEXT_NAMES := ["small", "normal", "large", "larger"]
const WINDOWS := ["windowed", "maximized", "fullscreen"]
const RENDER_CAPS := ["720p", "1080p", "native"]
const RENDER_HEIGHTS := {"720p": 720, "1080p": 1080, "native": 0}
const LABEL_WIDE := 180                  # (the menus' pixel font runs wide: Windows 63)
const MIX_LABEL_WIDE := 232
## [level, its name in the menu, the buses it moves]. start() makes these buses in this
## order (a bus sends only to one made before it), all but the radio's: core/radio.gd
## makes Radio and RadioOutside (with the muffle), then the music and hosts buses under them.
const MIX := [
	["master", "Master", []],
	["engines", "Engines", ["Engines"]],
	["sirens", "Sirens", ["Sirens"]],
	["horns", "Horns", ["Horns"]],
	["crashes", "Tyres and crashes", ["Crashes"]],
	["gunfire", "Gunfire", ["Gunfire"]],
	["explosions", "Explosions", ["Explosions"]],
	["voices", "Voices", ["Voices"]],
	["foley", "Footsteps", ["Foley"]],
	["ambience", "Ambience", ["Ambience"]],
	["radio", "Radio", ["Radio", "RadioOutside"]],
	["music", "Radio music", ["RadioMusic", "RadioOutsideMusic"]],
	["hosts", "Radio hosts", ["RadioHosts", "RadioOutsideHosts"]],
]
const CAR_BUSES := ["Engines", "Sirens", "Horns", "Crashes"]
const OLD := {"cars": ["engines", "sirens", "horns", "crashes"], "effects": ["gunfire", "explosions", "foley", "ambience"]}
const SHIPPED := {"master": 0.0, "engines": 0.0, "sirens": 0.0, "horns": 0.0, "crashes": 0.0, "gunfire": 0.0,
	"explosions": 0.0, "voices": 0.0, "foley": 0.0, "ambience": 0.0, "radio": -5.0, "music": 0.0, "hosts": 0.0}

static var values: Dictionary = SHIPPED.duplicate()
static var keep := false                 # write changes to `path` (switched on by start())
static var path := PATH
static var hints_on := true              # show the control hints (core/hints.gd)
static var hints_seen: Dictionary = {}   # hint id -> times shown on this machine
static var howto_seen := false           # the how-to-play card has come up on this machine (core/howto.gd)
static var mouse_look := 1.0             # mouse turn speed, times LOOK in core/player.gd
static var pad_look := 1.0               # right stick turn speed, times the controls file's
static var pad_dead := 1.0               # right stick dead zone, times the controls file's
static var pad_invert := false           # push up to look down
static var pad_curve := 1.0              # the steering curve, times the controls file's (core/controls.gd, "sticks")
static var pad_rate := 1.0               # how fast the wheels follow the stick, times the file's ("steering")
static var pad_rumble := 1.0             # the rumble's strength, 0 off to 1.5 (core/rumble.gd)
static var pad_light := true             # a light bar shows the wanted level
static var pad_kind := ""                # draw this kind of pad's buttons ("" = the pad in use)
static var run_toggle := false           # the run key switches running on and off instead of being held
static var speed_unit := ""              # the driving HUD's speed: "km/h", "mph", "" = the HUD file's
static var hud_bars := "auto"            # HUD_BARS: the health and vehicle bars hide themselves, are always seen, or never
static var flashes := "full"             # lightning's flash: "full", "soft", "off" (core/lightning.gd)
static var play_log := OS.is_debug_build()   # write the play log (core/play_info.gd)
static var text_size := "normal"         # TEXT_SIZES: how big menus, cards and the HUD are drawn
static var window := "maximized"         # WINDOWS: how the window opens, as it was last left
static var render_cap := "1080p"         # RENDER_CAPS: tallest 3D view drawn (2D menus and HUD stay sharp at window size)
static var fault_render_cap := false     # tools/text_size.gd --textsize-break=cap: the setting is kept but never drawn
static var fault_text_scale := false     # tools/text_size.gd --textsize-break=scale: the setting is kept but never drawn (as before item 216)
static var _window_watched := false
static var writes := 0                   # times the file was written (for tests)
static var _buses: Dictionary = {}       # bus name -> [group, the level it has with the group at 0]

var tabs: TabContainer                   # "Sound" (the mixer), "Game" and "Keys"
var keys_tab: Control                    # core/remap.gd
var _sliders: Dictionary = {}
var _readouts: Dictionary = {}
var _hints_box: CheckBox
var _pad_sliders: Dictionary = {}         # "look" / "dead" -> [slider, readout]
var _invert_box: CheckBox
var _light_box: CheckBox
var _run_box: CheckBox
var _mph_box: CheckBox
var _flash_pick: OptionButton
var _bars_pick: OptionButton             # "HUD bars" (item 457)
var _text_pick: OptionButton             # "Text size" (item 216)
var _render_pick: OptionButton           # "3D resolution"
var _window_pick: OptionButton           # "Window"
var _log_box: CheckBox
var _kind_pick: OptionButton
var show_help: Callable                  # called when "Every control" is pressed
var show_howto: Callable                 # called when "How to play" is pressed
var show_rules: Callable                 # called when "Rules of the game" is pressed (a pad has no R: tools/padmap.py)
var closed: Callable                     # called when Resume is pressed
var leave: Callable                      # called when "Leave to the title screen" is pressed
var on_title := false                    # opened from the title screen: no game to go back to (set_title)
var _resume: Button
var _game_only: Array = []               # the buttons that mean nothing on the title screen
var report_bug: Callable                 # called when "Report a bug" is pressed (core/bug_report.gd)
var copy_drive: Callable
var copy_lag: Callable                   # called when "Copy lag report" is pressed (core/lag_recorder.gd): the text copied
var copy_harm: Callable                  # called when "Copy harm report" is pressed (core/harm_recorder.gd, item 621): the text copied
var copy_log: Callable                   # called when "Copy log" is pressed (core/watchdog.gd): the text copied


## Read the file (if `use_file`) and make the buses that have no other owner.
static func start(use_file: bool) -> void:
	values = SHIPPED.duplicate()
	hints_on = true
	hints_seen = {}
	howto_seen = false
	mouse_look = 1.0
	pad_look = 1.0
	pad_dead = 1.0
	pad_invert = false
	pad_curve = 1.0
	pad_rate = 1.0
	pad_rumble = 1.0
	pad_light = true
	pad_kind = ""
	run_toggle = false
	speed_unit = ""
	hud_bars = "auto"
	flashes = "full"
	play_log = OS.is_debug_build()
	text_size = "normal"
	window = "maximized"
	render_cap = "1080p"
	keep = use_file
	if use_file:
		var file := ConfigFile.new()
		_wrong = []
		var why := ""                  # (said in the log when the file could not be used: pool P11, tools/files.py)
		if DirAccess.dir_exists_absolute(path):
			why = "a folder where the file goes; the shipped settings used, and nothing changed will be kept"
		elif FileAccess.file_exists(path):
			var err := file.load(path)
			if err != OK:
				why = "it could not be read (%s); the shipped settings used" % error_string(err)
			elif file.get_sections().is_empty():
				why = "it is empty; the shipped settings used"
		if why != "" and OS.get_environment("OC_FILES_FAULT") != "options":
			print("FILES dropped: options.cfg: " + why)
		elif FileAccess.file_exists(path):
			for old in OLD:            # a file from before the mixer
				if file.has_section_key("volume", old):
					for group in OLD[old]:
						values[group] = clampf(_num(file, "volume", old, values[group]), LEAST, MOST)
			if file.has_section_key("volume", "foley") and not file.has_section_key("volume", "ambience"):
				values["ambience"] = clampf(_num(file, "volume", "foley", values["ambience"]), LEAST, MOST)     # (item 238: one slider was both)
			for group in SHIPPED:
				values[group] = clampf(_num(file, "volume", group, values[group]), LEAST, MOST)
			hints_on = _flag(file, "hints", "on", true)
			var seen = file.get_value("hints", "seen", {})
			if seen is Dictionary:
				for id in seen:
					if (seen[id] is int or seen[id] is float) and str(id) != "":
						hints_seen[str(id)] = int(seen[id])
			elif file.has_section_key("hints", "seen"):
				_wrong.append("hints/seen")
			howto_seen = _flag(file, "howto", "seen", false)
			mouse_look = clampf(_num(file, "mouse", "look", 1.0), 0.25, 2.5)
			pad_look = clampf(_num(file, "pad", "look", 1.0), 0.25, 2.5)
			pad_dead = clampf(_num(file, "pad", "dead", 1.0), 0.5, 3.0)
			pad_invert = _flag(file, "pad", "invert", false)
			pad_curve = clampf(_num(file, "pad", "curve", 1.0), 0.5, 2.0)
			pad_rate = clampf(_num(file, "pad", "rate", 1.0), 0.5, 2.0)
			pad_rumble = clampf(_num(file, "pad", "rumble", 1.0), 0.0, 1.5)
			pad_light = _flag(file, "pad", "light", true)
			pad_kind = _text(file, "pad", "kind", "")
			run_toggle = _flag(file, "controls", "run_toggle", false)
			speed_unit = _text(file, "hud", "speed_unit", "")
			if not speed_unit in ["", "km/h", "mph"]:
				speed_unit = ""
			hud_bars = _text(file, "hud", "bars", "auto")
			if not hud_bars in HUD_BARS:
				hud_bars = "auto"
			flashes = _text(file, "look", "flashes", "full")
			if not flashes in FLASHES:
				flashes = "full"
			play_log = _flag(file, "debug", "play_log", OS.is_debug_build())
			text_size = _text(file, "look", "text_size", "normal")
			if not text_size in TEXT_SIZES:
				text_size = "normal"
			window = _text(file, "look", "window", "maximized")
			if not window in WINDOWS:
				window = "maximized"
			render_cap = _text(file, "look", "render_cap", "1080p")
			if not render_cap in RENDER_CAPS:
				render_cap = "1080p"
			var text := FileAccess.get_file_as_string(path)
			if text != "" and not text.ends_with("\n") and OS.get_environment("OC_FILES_FAULT") != "options":     # (the game writes whole lines: one not whole was cut short)
				print("FILES dropped: options.cfg: its end (the last line is not whole, so it was cut short): what was read is used, the shipped value for the rest")
			elif not file.has_section_key("debug", "play_log") and Array(file.get_sections()).all(func(s): return s in ["volume", "hints", "howto", "mouse", "pad", "controls", "hud", "look"]) and OS.get_environment("OC_FILES_FAULT") != "options":     # (save() writes it last: a file cut on a line's end has whole lines but not it; item 216's two settings moved tools/files.py's cut onto one)
				print("FILES dropped: options.cfg: its end (the last setting the game writes is not there, so it was cut short): what was read is used, the shipped value for the rest")
			if not _wrong.is_empty() and OS.get_environment("OC_FILES_FAULT") != "options":
				print("FILES dropped: options.cfg: %d setting(s) of a kind this game does not read, the shipped value used: %s" % [_wrong.size(), ", ".join(_wrong)])
	Controls.kind_forced = pad_kind
	_pad_apply()
	bus("Cars", "", float(_buses.get("Cars", ["", -3.0])[1]))
	bus("Effects", "", 0.0)
	for row in MIX:
		for bus_name: String in row[2]:
			if not bus_name.begins_with("Radio"):
				bus(bus_name, row[0], 0.0, null, "Cars" if bus_name in CAR_BUSES else "Effects")
	_apply()
	apply_text_size()
	apply_render_cap()
	if keep and DisplayServer.get_name() != "headless":
		_apply_window()
		apply_render_cap()
		var root := _root()
		if root != null and not _window_watched:        # (the player maximizes, restores or goes full screen: kept for the next start)
			_window_watched = true
			root.size_changed.connect(_window_moved)
			root.get_tree().create_timer(1.0).timeout.connect(func():         # (said once in the log, for a bug report)
				apply_render_cap()
				print("OPTIONS window: %s asked, %s now, %dx%d, 3d %s (%.2fx), text %s" % [window, window_now(), root.size.x, root.size.y, render_cap, root.scaling_3d_scale, text_size]))


static var _wrong: Array = []          # the settings start() found of the wrong kind (said in the log)


## A setting read from the file: a number (or yes/no, or text) as it should be, else `fallback` and noted.
static func _num(file: ConfigFile, section: String, key: String, fallback: float) -> float:
	var v = file.get_value(section, key, fallback)
	if OS.get_environment("OC_FILES_FAULT") == "options":     # (the made fault, tools/files.py: read as before P11)
		return float(v)
	if v is float or v is int:
		return float(v)
	_wrong.append(section + "/" + key)
	return fallback


static func _flag(file: ConfigFile, section: String, key: String, fallback: bool) -> bool:
	var v = file.get_value(section, key, fallback)
	if OS.get_environment("OC_FILES_FAULT") == "options":
		return bool(v)
	if v is bool:
		return v
	_wrong.append(section + "/" + key)
	return fallback


static func _text(file: ConfigFile, section: String, key: String, fallback: String) -> String:
	var v = file.get_value(section, key, fallback)
	if v is String:
		return v
	_wrong.append(section + "/" + key)
	return fallback


## Every bus a sound may play on: the mixer's, and the two old names.
static func mixer_buses() -> Array:
	var out := ["Cars", "Effects"]
	for row in MIX:
		out.append_array(row[2])
	return out


## Make a bus (once), sending to `send`, and put it under one of the levels ("" for none:
## it stays at `base_db`). `base_db` is where it sits with that level at 0.
static func bus(bus_name: String, group: String, base_db: float, effect: AudioEffect = null, send: String = "Master") -> void:
	var i := AudioServer.get_bus_index(bus_name)
	if i == -1:
		AudioServer.add_bus()
		i = AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus_name)
		AudioServer.set_bus_send(i, send if AudioServer.get_bus_index(send) != -1 else "Master")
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
	file.set_value("howto", "seen", howto_seen)
	file.set_value("mouse", "look", mouse_look)
	file.set_value("pad", "look", pad_look)
	file.set_value("pad", "dead", pad_dead)
	file.set_value("pad", "invert", pad_invert)
	file.set_value("pad", "curve", pad_curve)
	file.set_value("pad", "rate", pad_rate)
	file.set_value("pad", "rumble", pad_rumble)
	file.set_value("pad", "light", pad_light)
	file.set_value("pad", "kind", pad_kind)
	file.set_value("controls", "run_toggle", run_toggle)
	file.set_value("hud", "speed_unit", speed_unit)
	file.set_value("hud", "bars", hud_bars)
	file.set_value("look", "flashes", flashes)
	file.set_value("debug", "play_log", play_log)
	file.set_value("look", "text_size", text_size)
	file.set_value("look", "window", window)
	file.set_value("look", "render_cap", render_cap)
	file.save(path)
	writes += 1


static func hint_shown(id: String) -> void:
	hints_seen[id] = int(hints_seen.get(id, 0)) + 1
	save()


## The how-to-play card has been shown at a spawn: not again by itself on this machine.
static func card_seen() -> void:
	howto_seen = true
	save()


static func set_hints(on: bool, forget: bool = false) -> void:
	hints_on = on
	if forget:
		hints_seen = {}
		howto_seen = false               # (and the how-to-play card comes up at the next spawn)
	save()


static func _apply() -> void:
	AudioServer.set_bus_volume_db(0, value("master"))
	AudioServer.set_bus_mute(0, value("master") <= LEAST)
	for bus_name in _buses:
		var i := AudioServer.get_bus_index(bus_name)
		if i == -1:
			continue
		var group: String = _buses[bus_name][0]
		var level := value(group) if group != "" else 0.0
		AudioServer.set_bus_volume_db(i, float(_buses[bus_name][1]) + level)
		AudioServer.set_bus_mute(i, group != "" and level <= LEAST)


## Set one of the pad's numbers ("look", "dead", "curve", "rate", "rumble", or "invert" and
## "light" as 0 or 1) and keep it.
static func set_pad(key: String, v: float, write: bool = true) -> void:
	match key:
		"mouse": mouse_look = clampf(v, 0.25, 2.5)
		"look": pad_look = clampf(v, 0.25, 2.5)
		"dead": pad_dead = clampf(v, 0.5, 3.0)
		"invert": pad_invert = v >= 0.5
		"curve": pad_curve = clampf(v, 0.5, 2.0)
		"rate": pad_rate = clampf(v, 0.5, 2.0)
		"rumble": pad_rumble = clampf(v, 0.0, 1.5)
		"light": pad_light = v >= 0.5
		_: return
	_pad_apply()
	if write:
		save()


## Hand the pad's numbers to the code that reads the sticks and drives the motors.
## One of the pad's numbers by its key.
static func pad_value(key: String) -> float:
	return {"mouse": mouse_look, "look": pad_look, "dead": pad_dead, "curve": pad_curve, "rate": pad_rate, "rumble": pad_rumble}.get(key, 1.0)


static func _pad_apply() -> void:
	Controls.dead_scale = pad_dead
	Controls.curve_scale = pad_curve
	Controls.rate_scale = pad_rate
	Rumble.strength = pad_rumble
	Rumble.light_on = pad_light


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


## The driving HUD's speed: "km/h", "mph", or "" for what hud/driving.json says.
static func set_speed_unit(u: String, write: bool = true) -> void:
	speed_unit = u if u in ["km/h", "mph"] else ""
	if write:
		save()


## The play log on this machine (core/play_info.gd).
static func set_play_log(on: bool, write: bool = true) -> void:
	play_log = on
	if write:
		save()


## Lightning's flash on this machine: "full", "soft" or "off".
## When the health and vehicle bars are seen: "auto", "always" or "off" (HUD_BARS).
static func set_hud_bars(how: String, write: bool = true) -> void:
	hud_bars = how if how in HUD_BARS else "auto"
	if write:
		save()


static func set_flashes(how: String, write: bool = true) -> void:
	flashes = how if how in FLASHES else "full"
	if write:
		save()


static func _root() -> Window:
	var tree := Engine.get_main_loop() as SceneTree
	return tree.root if tree != null else null


## How many times the text size draws everything, over what the window's size gives.
static func text_scale(setting: String = "") -> float:
	return float(TEXT_SIZES.get(setting if setting != "" else text_size, 1.0))


## The height in screen pixels a font size is drawn at, with a window of `screen` pixels and
## a text size setting: the stretch project.godot asks for (canvas items, "expand": the
## smaller of the two ratios to the base size) times the setting.
static func text_px(font_size: float, screen: Vector2, setting: String = "") -> float:
	var base := Vector2(float(ProjectSettings.get_setting("display/window/size/viewport_width", 1152)),
		float(ProjectSettings.get_setting("display/window/size/viewport_height", 648)))
	return font_size * minf(screen.x / base.x, screen.y / base.y) * text_scale(setting)


static func apply_text_size() -> void:
	var root := _root()
	if root != null:
		root.content_scale_factor = 1.0 if fault_text_scale else text_scale()


## The text size: "small", "normal", "large" or "larger".
static func set_text_size(setting: String, write: bool = true) -> void:
	text_size = setting if setting in TEXT_SIZES else "normal"
	apply_text_size()
	if write:
		save()


## The scale of the 3D view in a window of `screen` pixels, under a 3D resolution setting.
static func render_scale(screen: Vector2, setting: String = "") -> float:
	var cap := int(RENDER_HEIGHTS.get(setting if setting != "" else render_cap, 1080))
	if fault_render_cap or cap <= 0 or screen.y <= float(cap):
		return 1.0
	return clampf(float(cap) / screen.y, 0.25, 1.0)


static func apply_render_cap() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var root := _root()
	if root != null:
		root.scaling_3d_scale = render_scale(Vector2(root.size))


## Tallest 3D view drawn: "720p", "1080p" (as shipped) or "native".
static func set_render_cap(setting: String, write: bool = true) -> void:
	render_cap = setting if setting in RENDER_CAPS else "1080p"
	apply_render_cap()
	if write:
		save()


## How the window opens: "windowed", "maximized" or "fullscreen"; set now, kept for the next start.
static func set_window(mode: String, write: bool = true) -> void:
	window = mode if mode in WINDOWS else "maximized"
	if keep and DisplayServer.get_name() != "headless":
		_apply_window()
	if write:
		save()


static func _apply_window() -> void:
	var want := DisplayServer.WINDOW_MODE_MAXIMIZED
	if window == "windowed":
		want = DisplayServer.WINDOW_MODE_WINDOWED
	elif window == "fullscreen":
		want = DisplayServer.WINDOW_MODE_FULLSCREEN
	if DisplayServer.window_get_mode() != want:
		DisplayServer.window_set_mode(want)


## The window's mode as WINDOWS says it ("" while minimized: that is not kept).
static func window_now() -> String:
	match DisplayServer.window_get_mode():
		DisplayServer.WINDOW_MODE_WINDOWED:
			return "windowed"
		DisplayServer.WINDOW_MODE_MAXIMIZED:
			return "maximized"
		DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN:
			return "fullscreen"
	return ""


static func _window_moved() -> void:
	apply_render_cap()
	var now := window_now()
	if keep and now != "" and now != window:
		window = now
		save()


static func text_of(db: float) -> String:
	return "off" if db <= LEAST else "%+d dB" % roundi(db)


# --- the panel ---

func _ready() -> void:
	hide()
	# A window, as the title screen is (core/menu_theme.gd): the title bar, its last button
	# Resume, over the settings.
	var frame := VBoxContainer.new()
	frame.add_theme_constant_override("separation", 0)
	add_child(frame)
	frame.add_child(MenuTheme.title_bar("Options", func():
		if closed.is_valid():
			closed.call()))
	var pad := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 12)
	frame.add_child(pad)
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 8)
	pad.add_child(all)
	var note := Label.new()
	note.text = "This machine's own settings. They are remembered."
	note.add_theme_font_size_override("font_size", 12)
	all.add_child(note)
	# Two tabs: the mixer, and the rest (hints, the mouse and the pad on the left, the controls on the right).
	tabs = TabContainer.new()
	tabs.focus_mode = Control.FOCUS_ALL
	all.add_child(tabs)
	var mixer := VBoxContainer.new()
	mixer.name = "Sound"
	mixer.add_theme_constant_override("separation", 3)
	tabs.add_child(mixer)
	for row_def in MIX:
		var group: String = row_def[0]
		if group == "radio" or group == "engines":
			mixer.add_child(HSeparator.new())
		var row := HBoxContainer.new()
		mixer.add_child(row)
		var label := Label.new()
		label.text = row_def[1]
		label.custom_minimum_size.x = MIX_LABEL_WIDE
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
	var columns := HBoxContainer.new()
	columns.name = "Game"
	columns.add_theme_constant_override("separation", 28)
	tabs.add_child(columns)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	columns.add_child(list)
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
	var how := Button.new()
	how.name = "HowToButton"
	how.text = "How to play"
	how.focus_mode = Control.FOCUS_ALL
	how.pressed.connect(func():
		if show_howto.is_valid():
			show_howto.call())
	var rules := Button.new()
	rules.name = "RulesButton"
	rules.text = "Rules of the game (R)"
	rules.focus_mode = Control.FOCUS_ALL
	rules.pressed.connect(func():
		if show_rules.is_valid():
			show_rules.call())
	_game_only.append_array([how, every, rules])     # (the title has its own How to play; F1's list and the rules belong to a game)
	var every_row := HBoxContainer.new()
	every_row.add_child(how)
	every_row.add_child(every)
	list.add_child(every_row)
	rules.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	list.add_child(rules)
	_section(list, "MOUSE")
	for pad_def in [["mouse", "Look speed", 0.25, 2.5], ["look", "Look speed", 0.25, 2.5], ["dead", "Dead zone", 0.5, 3.0], ["curve", "Steering curve", 0.5, 2.0], ["rate", "Steering speed", 0.5, 2.0], ["rumble", "Rumble (0 off)", 0.0, 1.5]]:
		var key: String = pad_def[0]
		if key == "look":
			_section(list, "PAD")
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
		slider.custom_minimum_size.x = 200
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
	var light_box := CheckBox.new()
	_light_box = light_box
	light_box.text = "Light bar shows the wanted level (a pad that has one)"
	light_box.focus_mode = Control.FOCUS_ALL
	light_box.set_pressed_no_signal(pad_light)
	light_box.toggled.connect(func(on: bool): set_pad("light", 1.0 if on else 0.0))
	list.add_child(light_box)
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
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	columns.add_child(list)
	_section(list, "CONTROLS")
	_run_box = CheckBox.new()
	_run_box.text = "Run: one press switches it on, another off (instead of holding)"
	_run_box.focus_mode = Control.FOCUS_ALL
	_run_box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART      # (the menus' pixel font runs wide: core/menu_theme.gd)
	_run_box.custom_minimum_size.x = WRAP_WIDE
	_run_box.toggled.connect(func(on: bool): set_run_toggle(on))
	list.add_child(_run_box)
	_mph_box = CheckBox.new()
	_mph_box.text = "Speed in kilometers an hour (instead of mph) while driving"
	_mph_box.focus_mode = Control.FOCUS_ALL
	_mph_box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_mph_box.custom_minimum_size.x = WRAP_WIDE
	_mph_box.toggled.connect(func(on: bool): set_speed_unit("km/h" if on else "mph"))
	list.add_child(_mph_box)
	var flash_row := HBoxContainer.new()
	var flash_label := Label.new()
	flash_label.text = "Lightning flashes"
	flash_label.custom_minimum_size.x = LABEL_WIDE
	flash_row.add_child(flash_label)
	_flash_pick = OptionButton.new()
	_flash_pick.focus_mode = Control.FOCUS_ALL
	for word in ["Full", "Soft", "Off"]:
		_flash_pick.add_item(word)
	_flash_pick.item_selected.connect(func(i: int): set_flashes(FLASHES[i]))
	flash_row.add_child(_flash_pick)
	list.add_child(flash_row)
	_bars_pick = _pick_row(list, "HUD bars", ["Auto", "Always", "Off"],
		func(i: int): set_hud_bars(HUD_BARS[i]))
	_text_pick = _pick_row(list, "Text size", ["Small", "Normal", "Large", "Larger"],
		func(i: int): set_text_size(TEXT_NAMES[i]))
	_render_pick = _pick_row(list, "3D resolution", ["720p", "1080p", "Native"],
		func(i: int): set_render_cap(RENDER_CAPS[i]))
	_window_pick = _pick_row(list, "Window", ["Windowed", "Maximized", "Full screen"],
		func(i: int): set_window(WINDOWS[i]))
	_log_box = CheckBox.new()
	_log_box.text = "Play log: a line a second of frames a second and where you are, kept in the game's own folder (F8 marks a moment; F3 shows it on the screen)"
	_log_box.focus_mode = Control.FOCUS_ALL
	_log_box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log_box.custom_minimum_size.x = WRAP_WIDE
	_log_box.toggled.connect(func(on: bool): set_play_log(on))
	list.add_child(_log_box)
	var auto := Label.new()
	auto.text = "N walks on by itself; forward or back stops it. With the run switch on, it runs."
	auto.add_theme_font_size_override("font_size", 12)
	auto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	auto.custom_minimum_size.x = WRAP_WIDE
	list.add_child(auto)
	keys_tab = Remap.new()
	tabs.add_child(keys_tab)
	list = all
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	list.add_child(buttons)
	var reset := Button.new()
	reset.name = "AsShipped"
	reset.text = "As shipped"
	reset.tooltip_text = "Every setting on the Sound and Game tabs back to how the game ships (the Keys tab has its own)."
	reset.focus_mode = Control.FOCUS_ALL
	reset.pressed.connect(func():
		as_shipped()
		refresh())
	buttons.add_child(reset)
	var resume := Button.new()
	resume.name = "Resume"
	_resume = resume
	resume.text = "Back to the game (Esc, or Start)"
	resume.focus_mode = Control.FOCUS_ALL
	resume.pressed.connect(func():
		if closed.is_valid():
			closed.call())
	buttons.add_child(resume)
	var quit_row := HBoxContainer.new()
	quit_row.alignment = BoxContainer.ALIGNMENT_END
	list.add_child(quit_row)
	var bug_btn := Button.new()
	bug_btn.name = "ReportBug"
	_game_only.append(bug_btn)
	bug_btn.text = "Report a bug"
	bug_btn.focus_mode = Control.FOCUS_ALL
	bug_btn.pressed.connect(func():
		if report_bug.is_valid():
			report_bug.call())
	quit_row.add_child(bug_btn)
	var copy_btn := Button.new()
	copy_btn.name = "CopyLog"
	copy_btn.text = "Copy log"
	copy_btn.tooltip_text = "The game's last lines, for pasting into a message to us. No folders or names in them."
	copy_btn.focus_mode = Control.FOCUS_ALL
	copy_btn.pressed.connect(func():
		if copy_log.is_valid():
			copy_log.call())
	quit_row.add_child(copy_btn)
	var lag_btn := Button.new()
	lag_btn.name = "CopyLag"
	lag_btn.text = "Copy lag report"
	lag_btn.tooltip_text = "The worst moments of lag written down, with where you were and the likely cause, for pasting into a message to us. No folders or names in it."
	lag_btn.focus_mode = Control.FOCUS_ALL
	lag_btn.pressed.connect(func():
		if copy_lag.is_valid():
			copy_lag.call())
	quit_row.add_child(lag_btn)
	var drive_btn := Button.new()
	drive_btn.name = "CopyDrive"
	drive_btn.text = "Copy self-drive report"
	drive_btn.tooltip_text = "Save the last minute locally and copy a short summary."
	_game_only.append(drive_btn)
	drive_btn.pressed.connect(func():
		if copy_drive.is_valid():
			copy_drive.call())
	quit_row.add_child(drive_btn)
	var harm_btn := Button.new()
	harm_btn.name = "CopyHarm"
	harm_btn.text = "Copy harm report"
	harm_btn.tooltip_text = "In god mode (F7), every hit you were spared is still counted: how fast you would have died at each wanted level, for tuning the police."
	harm_btn.focus_mode = Control.FOCUS_ALL
	harm_btn.pressed.connect(func():
		if copy_harm.is_valid():
			copy_harm.call())
	quit_row.add_child(harm_btn)
	var leave_btn := Button.new()
	leave_btn.name = "Leave"
	_game_only.append(leave_btn)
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
	_chain_keys_end.call_deferred(resume, reset, copy_btn)
	visibility_changed.connect(refresh)
	set_title(false)
	refresh()


## The d-pad down and up through the Keys tab's end: last key row, "Every key as shipped",
## As shipped and Back, then the report row, in that order (the nearest-below guess skipped the button).
func _chain_keys_end(resume: Button, reset: Button, report: Button) -> void:
	var all: Control = keys_tab.find_child("AllShipped", true, false)
	if all == null:
		return
	var rows: Array = keys_tab.row_buttons()
	for i in rows.size():
		for c in rows[i].size():
			var b: Control = rows[i][c]
			if i + 1 < rows.size():
				var nxt: Control = rows[i + 1][mini(c, rows[i + 1].size() - 1)]
				b.focus_neighbor_bottom = b.get_path_to(nxt)
				nxt.focus_neighbor_top = nxt.get_path_to(b)
			else:
				b.focus_neighbor_bottom = b.get_path_to(all)
	if not rows.is_empty():
		all.focus_neighbor_top = all.get_path_to(rows[rows.size() - 1][0])
	all.focus_neighbor_bottom = all.get_path_to(reset)
	reset.focus_neighbor_top = reset.get_path_to(all)
	resume.focus_neighbor_top = resume.get_path_to(all)
	reset.focus_neighbor_bottom = reset.get_path_to(report)
	resume.focus_neighbor_bottom = resume.get_path_to(report)
	report.focus_neighbor_top = report.get_path_to(resume)


## Opened from the title screen (on) or in a game: on the title there is no game to go back
## to, to leave or to report on, so those buttons go and Resume says only "Back".
func set_title(on: bool) -> void:
	on_title = on
	for b: Button in _game_only:
		b.visible = not on
	if _resume != null:
		_resume.text = "Back (Esc)" if on else "Back to the game (Esc, or Start)"


## Every setting of the Sound and Game tabs as the game ships ("As shipped"; the Keys tab has its own).
## The control hints come back on, but the ones already seen stay seen ("Show them all again" forgets those).
static func as_shipped() -> void:
	for group in SHIPPED:
		set_value(group, SHIPPED[group], false)
	for key in ["mouse", "look", "dead", "curve", "rate", "rumble"]:
		set_pad(key, 1.0, false)
	set_pad("invert", 0.0, false)
	set_pad("light", 1.0, false)
	set_pad_kind("", false)
	set_run_toggle(false, false)
	set_speed_unit("", false)
	set_flashes("full", false)
	set_hud_bars("auto", false)
	set_play_log(OS.is_debug_build(), false)
	set_text_size("normal", false)
	set_render_cap("1080p", false)
	hints_on = true
	save()


## A row of a name and a pick of words; `chosen` is called with the word's place.
func _pick_row(list: Control, title: String, words: Array, chosen: Callable) -> OptionButton:
	var row := HBoxContainer.new()
	var label := Label.new()
	label.text = title
	label.custom_minimum_size.x = LABEL_WIDE
	row.add_child(label)
	var pick := OptionButton.new()
	pick.name = title.replace(" ", "")
	pick.focus_mode = Control.FOCUS_ALL
	for word in words:
		pick.add_item(word)
	pick.item_selected.connect(chosen)
	row.add_child(pick)
	list.add_child(row)
	return pick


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
		_pad_sliders[key][0].set_value_no_signal(pad_value(key))
		_pad_sliders[key][1].text = "x%.2f" % pad_value(key)
	if _invert_box != null:
		_invert_box.set_pressed_no_signal(pad_invert)
	if _light_box != null:
		_light_box.set_pressed_no_signal(pad_light)
	if _run_box != null:
		_run_box.set_pressed_no_signal(run_toggle)
	if _mph_box != null:
		_mph_box.set_pressed_no_signal(speed_unit == "km/h")
	if _flash_pick != null:
		_flash_pick.select(FLASHES.find(flashes))
	if _bars_pick != null:
		_bars_pick.select(HUD_BARS.find(hud_bars))
	if _text_pick != null:
		_text_pick.select(TEXT_NAMES.find(text_size))
	if _render_pick != null:
		_render_pick.select(RENDER_CAPS.find(render_cap))
	if _window_pick != null:
		var now := window_now() if keep and DisplayServer.get_name() != "headless" else ""
		_window_pick.select(WINDOWS.find(now if now != "" else window))
	if _log_box != null:
		_log_box.set_pressed_no_signal(play_log)
	if keys_tab != null:
		keys_tab.refresh()
	if _kind_pick != null:
		for i in _kind_pick.item_count:
			if str(_kind_pick.get_item_metadata(i)) == pad_kind:
				_kind_pick.select(i)


## A pad changes tab (pool P92: it could not, the focus sat on the TabContainer and its left and
## right did nothing): LB and RB anywhere in the menu, or left and right with the tabs themselves in
## focus; down from the tabs goes into the tab, not to the buttons at the bottom. Not while the Keys
## tab waits for a button to bind (core/remap.gd).
func _input(event: InputEvent) -> void:
	if not visible or tabs == null or Controls.listening or event.is_echo() or not event.is_pressed():
		return
	var step := 0
	if event is InputEventJoypadButton:
		if event.button_index == JOY_BUTTON_LEFT_SHOULDER:
			step = -1
		elif event.button_index == JOY_BUTTON_RIGHT_SHOULDER:
			step = 1
	var on_tabs := get_viewport().gui_get_focus_owner() == tabs
	if step == 0 and on_tabs:
		if event.is_action("ui_left"):
			step = -1
		elif event.is_action("ui_right"):
			step = 1
		elif event.is_action("ui_down"):
			_focus_in_tab()
			get_viewport().set_input_as_handled()
			return
	if step == 0:
		return
	tabs.current_tab = wrapi(tabs.current_tab + step, 0, tabs.get_tab_count())
	if on_tabs:
		tabs.grab_focus()
	else:
		_focus_in_tab()
	get_viewport().set_input_as_handled()


## The first control of the open tab that takes the focus, as the tab is read.
func _focus_in_tab() -> void:
	var stack: Array = [tabs.get_current_tab_control()]
	while not stack.is_empty():
		var c: Node = stack.pop_back()
		if c is Control and (c as Control).focus_mode == Control.FOCUS_ALL and (c as Control).is_visible_in_tree() and c != tabs.get_current_tab_control():
			(c as Control).grab_focus()
			return
		var kids := c.get_children()
		kids.reverse()
		stack.append_array(kids)


func _process(_delta: float) -> void:
	if visible and not is_equal_approx(_sliders["radio"].value, value("radio")):
		refresh()
