extends PanelContainer
## Controls taught a few at a time: one short line at the bottom of the screen when a
## thing first becomes possible, in place of every control at once. F1 shows them all.
## The line's keys are drawn as keycaps and a pad's buttons as that pad shows them
## (core/ui.gd, core/pad_glyph.gd): "[E]  get in", "{y}  get in".
##
## A hint is a file in a mod's hints/ folder:
##     { "when": "near_car", "order": 20, "times": 3, "seconds": 6, "text": "E  get in" }
##   when      the situation it belongs to (below); it is shown only while that holds
##   order     the lowest order that fits goes first
##   times     how many times it is ever shown on this machine (it is remembered); and
##             never twice in a row: only again when the situation has ended and come back
##   seconds   how long it stays up
##   text      the line: [Text] is a keyboard key, <action> the key or button that action is
##             bound to now (the Keys tab's, core/controls.gd), the rest is words
##   pad       (optional) the same line for someone playing with a pad, shown instead of
##             "text" while the pad is what they last touched: {a} {rt} {ls} and so on are
##             its buttons (core/controls.gd has the names)
##   keep      (optional) true: besides being shown as a hint, the line stays up, small, under
##             the hints, the whole time its situation holds (not counted, and shown with the
##             hints switched off too): the base game's says how to put a carried thing down
##             (item 231, a playtester carrying a bed: "I can't get rid of this one")
##   after_card  (optional) true: when the how-to-play card (core/howto.gd) is put away in a
##             game, this one comes next, ahead of the order (the base game's says where
##             every control is: F1). While the card is up, no hint shows.
## Situations this file knows: always, on_foot, near_car, in_car, has_siren, in_aircraft (either:
## in_aeroplane, in_helicopter),
## in_water, near_loose (empty hands, a loose thing in reach), carrying, armed, winds_up (armed, with
## a weapon that is held to wind up: the power fist), bare_hands (empty hands,
## the fists up: in combat, core/player.gd armed()), free_hands (empty hands, not in combat: item 613),
## fog (the weather's fog is on this player's eye, core/haze.gd; item 231: "it's all foggy.
## Is it always?"). core/home.gd sets "near_hold" while its prompt asks for the use key held.
## A script adds its own by setting a flag: Hints.flags["wanted"] = true (the police do;
## core/person_card.gd sets "looking_at_person" while somebody is in the middle of the view).
##
## How often each was shown is kept with the options (core/options.gd), where they can
## also be switched off or started again.

const Options := preload("res://core/options.gd")
const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const GAP := 2.5                 # seconds with nothing up between two hints
const FIRST := 3.0               # seconds into a game before the first

static var flags: Dictionary = {}       # situation -> true, set by scripts
static var break_fists := OS.get_cmdline_user_args().has("--hints-break=fists")      # made fault (item 613): empty hands are always bare_hands, as before (tools/hints.gd)

var main: Node
var showing := ""                # the hint that is up, "" for none
var text := ""                   # its line as plain words (a button by its name on the pad in use)
var _drawn := ""                 # the line and device the row was last built for
var _row: Control
var shown_log: Array = []        # every hint shown this run, in order (for tests)
var _hints: Array = []           # [id, def], lowest order first
var _until := 0.0
var _quiet_until := 0.0
var _tick := 0.0
var _spent: Dictionary = {}      # hints shown since their situation last began
var _after_card := false         # the how-to-play card was just put away: an after_card hint goes first
var keep_text := ""              # the "keep" line that is up, as plain words ("" for none; for tests)
var _keep: PanelContainer        # ...its small panel, under the hint
var _keep_drawn := ""


func setup(m: Node) -> void:
	main = m
	var all: Dictionary = Mods.data("hints")
	for id in all:
		_hints.append([id, all[id]])
	_hints.sort_custom(func(a, b): return float(a[1].get("order", 50)) < float(b[1].get("order", 50)) or (float(a[1].get("order", 50)) == float(b[1].get("order", 50)) and a[0] < b[0]))
	name = "Hint"
	add_theme_stylebox_override("panel", Ui.box(14, 6))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	modulate.a = 0.0
	hide()
	_quiet_until = FIRST
	main.bottom.add_child(self)
	main.bottom.move_child(self, 0)        # the top of the stack along the bottom of the screen
	_keep = Ui.panel(10, 4)
	_keep.name = "HintKeep"
	_keep.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_keep.hide()
	main.bottom.add_child(_keep)
	main.bottom.move_child(_keep, 1)


## Put a hint's line on the panel, for the device in use (again when that changes).
func _write(def: Dictionary) -> void:
	var markup := line_of(def)
	var key := "%s|%s" % [markup, Controls.kind_now() if Controls.pad else "keys"]
	if key == _drawn:
		return
	_drawn = key
	text = Controls.plain(markup)
	if _row != null:
		remove_child(_row)
		_row.queue_free()
	_row = Ui.line(markup)
	add_child(_row)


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
	var haze = main.get("haze")
	if haze != null and float(haze.weather_sight) > 0.0 and float(haze.held) > 0.5 and float(haze.weather_sight) < float(haze.view):
		out["fog"] = true
	var car: Node = me.vehicle if me.in_car and is_instance_valid(me.vehicle) else null
	if car != null:
		if (car.get("fly") as Dictionary).is_empty():
			out["in_car"] = true
			if car.get("siren_file") != null and not car._lamps.is_empty():
				out["has_siren"] = true
		else:
			out["in_aircraft"] = true
			out["in_helicopter" if (car.get("fly") as Dictionary).has("rotor") else "in_aeroplane"] = true      # (item 240: a helicopter's keys are its own)
		return out
	if me.stance == "swim" or me.stance == "dive":
		out["in_water"] = true
		return out
	out["on_foot"] = true
	if is_instance_valid(me.held):
		out["carrying"] = true
	elif me.weapon != "":
		out["armed"] = true
		if me.armed() and not main.combat.charge_def(me.weapon).is_empty():
			out["winds_up"] = true               # (a blow that is held and let go: the power fist)
	else:
		# Empty hands: the fists up (in combat, or the rule base:hands_mode off) punch with a click; free
		# hands pick up and use with it, and the hands key puts the fists up (item 613).
		out["bare_hands" if me.armed() or break_fists else "free_hands"] = true
		for thing in get_tree().get_nodes_in_group("grabbable"):
			if thing.global_position.distance_to(me.global_position) < 3.0:
				out["near_loose"] = true
				break
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id == 0 and not v.wrecked and v.reach_from(me.global_position) < 4.0:
			out["near_car"] = true
			break
	return out


func _process(delta: float) -> void:
	var on_screen := showing if showing != "" or fault_fade else _on_screen      # the row drawn, up or still fading (item 718, run 3)
	if on_screen != "" and not fault_both and str(_def(on_screen).get("when", "")) == "near_car" and _offer_is_car():
		if showing != "":
			_quiet_until = Time.get_ticks_msec() / 1000.0 - _started + GAP
		showing = ""                    # the car's offer won: its get-in hint goes this frame, not at the tick nor by fading (item 718, runs 2 and 3)
		_on_screen = ""
		modulate.a = 0.0
		hide()
	modulate.a = move_toward(modulate.a, 1.0 if showing != "" else 0.0, delta * 4.0)
	visible = modulate.a > 0.01
	if not visible and showing == "":
		_on_screen = ""                 # its fade has ended
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 0.2
	var now := Time.get_ticks_msec() / 1000.0 - _started
	_keep_line()
	if not main.in_game or not Options.hints_on or Net.ui_open or main.help.visible or (main.howto != null and main.howto.visible_now()):      # (the list or the card says it all)
		showing = ""
		return
	var holds := situations()
	var near_before := _near_car_held
	_near_car_held = holds.has("near_car")
	if holds.has("near_car") and (_offer_is_car() or not near_before) and not fault_both:      # the use key's own prompt already says "Get in" (item 718); and not on the tick the car came into reach, before the offer (every 0.1 s) has looked (run 2)
		holds.erase("near_car")
	for id in _spent.keys():           # a hint may come again once its situation has been left and come back to
		if not holds.has(str(_def(id).get("when", "always"))):
			_spent.erase(id)
	if showing != "":
		var def: Dictionary = _def(showing)
		_write(def)                     # (the player may have put the pad down, or picked it up)
		if now >= _until or not holds.has(str(def.get("when", "always"))):
			showing = ""
			_quiet_until = now + GAP
		return
	if now < _quiet_until:
		return
	var order: Array = _hints
	if _after_card:
		_after_card = false
		order = _hints.filter(func(p): return bool(p[1].get("after_card", false))) + _hints.filter(func(p): return not bool(p[1].get("after_card", false)))
	for pair in order:
		var def: Dictionary = pair[1]
		if holds.has(str(def.get("when", "always"))) and not _spent.has(pair[0]) and int(Options.hints_seen.get(pair[0], 0)) < int(def.get("times", 2)):
			showing = pair[0]
			_on_screen = pair[0]
			_spent[pair[0]] = true
			_write(def)
			_until = now + float(def.get("seconds", 7.0))
			shown_log.append(pair[0])
			Options.hint_shown(pair[0])
			return


static var break_both := OS.get_cmdline_user_args().has("--hints-break=both")
var fault_both := break_both          # tools/hints.gd --hints-break=both: the hint draws beside the offer (the old way)
var _near_car_held := false           # near_car held at the last tick (item 718, run 2)
var _on_screen := ""                  # the hint whose row is drawn, kept until its fade ends (item 718, run 3)
var fault_fade := OS.get_cmdline_user_args().has("--hints-break=fade")      # tools/hints.gd: a fading row is forgotten when its hint ends (run 2's way: FAIL)


## True while the use key's prompt (core/offers.gd) is offering a car.
func _offer_is_car() -> bool:
	var o = main.get("offers")
	return o != null and not (o.winner as Dictionary).is_empty() and str(o.winner.get("verb", "")) == "car"


## The "keep" line: up while its situation holds and its own hint is not, whatever the options say.
func _keep_line() -> void:
	var want := ""
	if main.in_game and not Net.ui_open and not main.help.visible and not (main.howto != null and main.howto.visible_now()):
		var holds := situations()
		for pair in _hints:
			if bool(pair[1].get("keep", false)) and holds.has(str(pair[1].get("when", "always"))) and showing != pair[0]:
				want = line_of(pair[1])
				break
	var key := "%s|%s" % [want, Controls.kind_now() if Controls.pad else "keys"]
	if key == _keep_drawn:
		return
	_keep_drawn = key
	keep_text = Controls.plain(want) if want != "" else ""
	for c in _keep.get_children():
		_keep.remove_child(c)
		c.queue_free()
	if want != "":
		_keep.add_child(Ui.line(want, Ui.SMALL, "", Ui.DIM))
	_keep.visible = want != ""


var _started := Time.get_ticks_msec() / 1000.0

## Count the time before the first hint from now (when a game starts).
func begin() -> void:
	_started = Time.get_ticks_msec() / 1000.0
	_quiet_until = FIRST
	showing = ""
	_spent.clear()
	_after_card = false


## The how-to-play card was put away: the next hint is one that says where the rest are.
func card_closed() -> void:
	_after_card = true
	if showing == "":
		_quiet_until = minf(_quiet_until, Time.get_ticks_msec() / 1000.0 - _started + 1.0)


## A hint's line (with its buttons still as names in brackets) for the device in use.
static func line_of(def: Dictionary) -> String:
	if Controls.pad and def.has("pad"):
		return keyed(str(def["pad"]), true)
	return keyed(str(def.get("text", "")), false)


## Every <action> in a hint's line written as what it is bound to now (item 231: a first
## player was not told which key gets out, brakes, or puts a thing down; a hint that names
## its key by action follows the Keys tab). On a pad a button is drawn as that pad's
## ({y}); on the keyboard a key as a keycap ([E]); a mouse-only action by its key_route's
## words in a keycap ([Left mouse]). An unknown name is left as it is written.
static func keyed(line: String, on_pad: bool) -> String:
	var out := ""
	var i := 0
	while i < line.length():
		var end := line.find(">", i + 1) if line[i] == "<" else -1
		var name := line.substr(i + 1, end - i - 1) if end > i + 1 else ""
		if name != "" and name.is_valid_identifier() and (Controls.bound.has(name) or Controls.user.has(name)):
			out += _cap(name, on_pad)
			i = end + 1
		else:
			out += line[i]
			i += 1
	return out


static func _cap(action: String, on_pad: bool) -> String:
	var def: Dictionary = Controls.def_of(action)
	var buttons: Array = def.get("buttons", []) if def.get("buttons") is Array else []
	var axes: Array = def.get("axes", []) if def.get("axes") is Array else []
	var keys: Array = def.get("keys", []) if def.get("keys") is Array else []
	if on_pad:
		if not buttons.is_empty():
			return "{%s}" % str(buttons[0])
		for a in axes:
			if str(a) in ["lt", "rt"]:
				return "{%s}" % str(a)
	if not keys.is_empty():
		return "[%s]" % str(keys[0])
	var route := str(def.get("key_route", ""))
	if route.contains("left button"):
		return "[Left mouse]"
	if route.contains("right button"):
		return "[Right mouse]"
	return Controls.key_cap(action, 1 if on_pad else 0)


func _def(id: String) -> Dictionary:
	for pair in _hints:
		if pair[0] == id:
			return pair[1]
	return {}
