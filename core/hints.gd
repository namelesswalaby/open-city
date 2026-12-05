extends Label
## Controls taught a few at a time: one short line at the bottom of the screen when a
## thing first becomes possible, in place of every control at once. F1 shows them all.
##
## A hint is a file in a mod's hints/ folder:
##     { "when": "near_car", "order": 20, "times": 3, "seconds": 6, "text": "E  get in" }
##   when      the situation it belongs to (below); it is shown only while that holds
##   order     the lowest order that fits goes first
##   times     how many times it is ever shown on this machine (it is remembered); and
##             never twice in a row: only again when the situation has ended and come back
##   seconds   how long it stays up
##   pad       (optional) the same line for someone playing with a pad, shown instead of
##             "text" while the pad is what they last touched (core/controls.gd)
## Situations this file knows: always, on_foot, near_car, in_car, has_siren, in_aircraft,
## in_water, near_loose (bare hands, a loose thing in reach), carrying, armed, bare_hands.
## A script adds its own by setting a flag: Hints.flags["wanted"] = true (the police do).
##
## How often each was shown is kept with the options (core/options.gd), where they can
## also be switched off or started again.

const Options := preload("res://core/options.gd")
const Controls := preload("res://core/controls.gd")
const GAP := 2.5                 # seconds with nothing up between two hints
const FIRST := 3.0               # seconds into a game before the first

static var flags: Dictionary = {}       # situation -> true, set by scripts

var main: Node
var showing := ""                # the hint that is up, "" for none
var shown_log: Array = []        # every hint shown this run, in order (for tests)
var _hints: Array = []           # [id, def], lowest order first
var _until := 0.0
var _quiet_until := 0.0
var _tick := 0.0
var _spent: Dictionary = {}      # hints shown since their situation last began


func setup(m: Node) -> void:
	main = m
	var all: Dictionary = Mods.data("hints")
	for id in all:
		_hints.append([id, all[id]])
	_hints.sort_custom(func(a, b): return float(a[1].get("order", 50)) < float(b[1].get("order", 50)) or (float(a[1].get("order", 50)) == float(b[1].get("order", 50)) and a[0] < b[0]))
	set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -112
	offset_bottom = -82
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_font_size_override("font_size", 19)
	add_theme_color_override("font_color", Color(1.0, 0.95, 0.75))
	add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	add_theme_constant_override("outline_size", 6)
	modulate.a = 0.0
	_quiet_until = FIRST
	main.hud.add_child(self)


## Which situations hold for this machine's player right now.
func situations() -> Dictionary:
	var out := {}
	for flag in flags:
		if flags[flag]:
			out[flag] = true
	var me: Node3D = main.local_player()
	if me == null or me.dead:
		return out
	out["always"] = true
	var car: Node = me.vehicle if me.in_car and is_instance_valid(me.vehicle) else null
	if car != null:
		if (car.get("fly") as Dictionary).is_empty():
			out["in_car"] = true
			if car.get("siren_file") != null and not car._lamps.is_empty():
				out["has_siren"] = true
		else:
			out["in_aircraft"] = true
		return out
	if me.stance == "swim" or me.stance == "dive":
		out["in_water"] = true
		return out
	out["on_foot"] = true
	if is_instance_valid(me.held):
		out["carrying"] = true
	elif me.weapon != "":
		out["armed"] = true
	else:
		out["bare_hands"] = true
		for thing in get_tree().get_nodes_in_group("grabbable"):
			if thing.global_position.distance_to(me.global_position) < 3.0:
				out["near_loose"] = true
				break
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id == 0 and not v.wrecked and v.global_position.distance_to(me.global_position) < 4.0:
			out["near_car"] = true
			break
	return out


func _process(delta: float) -> void:
	modulate.a = move_toward(modulate.a, 1.0 if showing != "" else 0.0, delta * 4.0)
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 0.2
	var now := Time.get_ticks_msec() / 1000.0 - _started
	if not main.in_game or not Options.hints_on or Net.ui_open:
		showing = ""
		return
	var holds := situations()
	for id in _spent.keys():           # a hint may come again once its situation has been left and come back to
		if not holds.has(str(_def(id).get("when", "always"))):
			_spent.erase(id)
	if showing != "":
		var def: Dictionary = _def(showing)
		text = line_of(def)             # (the player may have put the pad down, or picked it up)
		if now >= _until or not holds.has(str(def.get("when", "always"))):
			showing = ""
			_quiet_until = now + GAP
		return
	if now < _quiet_until:
		return
	for pair in _hints:
		var def: Dictionary = pair[1]
		if holds.has(str(def.get("when", "always"))) and not _spent.has(pair[0]) and int(Options.hints_seen.get(pair[0], 0)) < int(def.get("times", 2)):
			showing = pair[0]
			_spent[pair[0]] = true
			text = line_of(def)
			_until = now + float(def.get("seconds", 7.0))
			shown_log.append(pair[0])
			Options.hint_shown(pair[0])
			return


var _started := Time.get_ticks_msec() / 1000.0

## Count the time before the first hint from now (when a game starts).
func begin() -> void:
	_started = Time.get_ticks_msec() / 1000.0
	_quiet_until = FIRST
	showing = ""
	_spent.clear()


## A hint's words for the device in use.
static func line_of(def: Dictionary) -> String:
	if Controls.pad and def.has("pad"):
		return str(def["pad"])
	return str(def.get("text", ""))


func _def(id: String) -> Dictionary:
	for pair in _hints:
		if pair[0] == id:
			return pair[1]
	return {}
