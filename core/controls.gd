extends RefCounted
## The controls: every key and pad button the game listens for, read from the mods'
## controls/ folder, and which kind of device this machine's player used last.
##
## A file in controls/ (mods/base/controls/default.json is the base game's):
##     "actions": { "jump": { "keys": ["Space"], "buttons": ["a"] },
##                  "move_fwd": { "keys": ["W"], "axes": ["left_y-"], "dead_zone": 0.2 } }
##     "look":    { "speed": 3.2, "curve": 2.0, "dead_zone": 0.15, "invert_y": false }
##     "trigger": 0.35
##   keys       key names as Godot writes them ("W", "Space", "Shift", "Up", "Comma")
##   buttons    a b x y back start l3 r3 lb rb up down left right (an Xbox pad's names;
##              Godot gives other pads the same positions)
##   axes       left_x left_y right_x right_y lt rt, with + or - for the direction
##              (on a stick, - is left and up); a trigger has no sign
##   dead_zone  how far a stick or trigger must move before the action counts (0 to 1)
##   look       the right stick: turn speed in radians a second at full push, the curve
##              (1 straight, 2 gentle near the middle), its dead zone, and up and down
##   trigger    the dead zone for every action on lt or rt that names none of its own
##     "sticks":   { "steer": { "dead_zone": 0.08, "curve": 1.5 }, "move": {...}, "pitch": {...}, "trigger": {...} }
##   sticks     how far a stick or trigger is pushed becomes how much: nothing inside the
##              dead zone, then from 0 to 1 along the curve (1 straight, above 1 finer near
##              the middle). move: walking; steer: a car, a bike, a tank, a board, an
##              aircraft's roll; pitch: an aircraft's nose; trigger: throttle and brake.
##              Read from the pad's raw travel, so an action's own dead_zone above only
##              says when it counts as pressed. A key is all or nothing and gives 1.
##     "steering": { "rate": 1.4, "rate_max": 9.0, "follow": 1.2, "key_jump": 0.4,
##                   "slow": 8, "fast": 32,"fast_rate": 0.45, "fast_rate_max": 1.5, "fast_lock": 0.4, "centre": 1.5 }
##   steering   how fast a vehicle's wheels turn toward the stick, in radians a second:
##              rate when the stick is still or a key is pressed, up to rate_max when the
##              stick moves fast (follow: how much of the stick's own speed the wheels
##              keep up with); a change of more than key_jump in one step is a key's
##              press, not a stick's speed. Those hold up to "slow" m/s; by "fast" m/s
##              (in between, in between) the rates are fast_rate and fast_rate_max and the
##              wheels turn no further than fast_lock of the car's lock (item 628: "way too
##              jerky on both keyboard and controller"); a bike keeps its own limit. Going
##              back toward the middle they move "centre" times as fast. A player's car
##              only: the game's own drivers steer as before. A vehicle file's "steering"
##              replaces any of these for that vehicle (mods/base/vehicles/README.md).
##     "rumble":   see core/rumble.gd (mods/base/controls/rumble.json)
## Files are read in mod order; a later mod's action replaces the earlier one whole, so a
## mod can move one control without touching the rest. Each run of setup gives an action it
## made exactly what the files (and the player's own changes) say now. The mouse's buttons,
## wheel and movement stay in code (core/player.gd) and are not rebound here.
##
## The player's own changes (the Keys tab of the options, core/remap.gd) are kept in
## USER_PATH, apart from the mods' files:
##     { "form": 1, "actions": { "jump": { "keys": ["J"] }, "fire": { "buttons": ["rb"], "axes": [] } } }
## A part named there (keys, or buttons and axes for a pad) replaces the files' part of that
## action; a part not named keeps the files'. load_user reads it (a window's run only, as the
## options are); a file that cannot be used is said in a `FILES dropped: controls.json` line
## and the files' controls are used, and a binding that names no key is dropped and named.
## `-- --host --remap` (tools/remap.gd) checks it.
##
## The look speed and the dead zone of the sticks can also be set in the options menu
## (core/options.gd keeps them as "pad_look" and "pad_dead", multipliers on these numbers).
##
## The same files say what each kind of pad calls its buttons and how they are drawn:
##     "pads": { "playstation": { "name": "PlayStation", "order": 20,
##                 "match": ["ps5", "dualsense", "sony"], "vendors": [1356],
##                 "glyphs": { "a": { "draw": "shape", "shape": "cross", "color": "#7c9ef0", "say": "Cross" },
##                             "rt": { "draw": "pill", "text": "R2" } } } }
##   match, vendors   a pad is of this kind if its name (as the machine gives it, any case)
##                    holds one of the words, or its maker's USB number is one of these
##   default          true on the kind used for a pad that fits none
##   glyphs           for each button's name above (and lt rt for the triggers), what
##                    core/pad_glyph.gd draws; "say" is its name in words
## An action with no pad button or axis says how a pad does it another way, "pad_route": "...",
## or plainly that a pad cannot yet, "pad_gap": "..."; one with no key says how a keyboard does
## it, "key_route": "the mouse: ...". A "raw" part lists each key or mouse button a script reads
## itself: { "file": "core/x.gd", "inputs": ["KEY_F1"], "what": "...", "pad_route" or "pad_gap" }.
## Only words for tools/padmap.py (PADMAP: PASS), which fails on any action or raw input left unsaid.
## and the list of every control that F1 shows (core/help_view.gd):
##     "help": { "car": { "order": 40, "title": "In a car", "rows": [
##                 { "what": "horn", "keys": "[H]", "pad": "{b}", "actions": ["horn"] } ] } }
##   keys, pad    a line with buttons in it: [Text] is a keyboard key, {name} a pad's button
##                (a b x y lb rb lt rt back start l3 r3 up down left right, and ls rs for
##                the sticks, dpad for the whole d-pad). Hints (core/hints.gd) are written the same way.
##   actions      (optional) the actions the row speaks of: a tool checks that every key
##                and button the row shows really is bound to one of them
## A later mod's pad or help section of the same name replaces the earlier one whole.
## The how-to-play card (core/howto.gd) is the "howto" part, read the same way.
## The Keys tab (core/remap.gd) is the "remap" part:
##     "remap": { "foot": { "order": 10, "title": "On foot", "with": ["hands"], "actions": [["jump", "Jump, climb"]] } }
## an action no section names is still shown, under "Other", by its own name. "with" names the
## sections whose controls work at the same time as this one's ("*": every section; either side
## naming the other is enough): two of them on one key or button, where the files do not put them
## together, is a clash the tab warns of. An action under "Other" is with every section.

const BUTTONS := {
	"a": JOY_BUTTON_A, "b": JOY_BUTTON_B, "x": JOY_BUTTON_X, "y": JOY_BUTTON_Y,
	"back": JOY_BUTTON_BACK, "start": JOY_BUTTON_START, "guide": JOY_BUTTON_GUIDE,
	"l3": JOY_BUTTON_LEFT_STICK, "r3": JOY_BUTTON_RIGHT_STICK,
	"lb": JOY_BUTTON_LEFT_SHOULDER, "rb": JOY_BUTTON_RIGHT_SHOULDER,
	"up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN,
	"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT,
}
const AXES := {
	"left_x": JOY_AXIS_LEFT_X, "left_y": JOY_AXIS_LEFT_Y,
	"right_x": JOY_AXIS_RIGHT_X, "right_y": JOY_AXIS_RIGHT_Y,
	"lt": JOY_AXIS_TRIGGER_LEFT, "rt": JOY_AXIS_TRIGGER_RIGHT,
}
const STICK_DEAD := 0.2
const LOOK := {"speed": 3.2, "curve": 2.0, "dead_zone": 0.15, "invert_y": false}
## How a stick or a trigger's travel becomes a control (see "sticks" in the file below).
const STICKS := {
	"move": {"dead_zone": 0.08, "curve": 1.0},
	"steer": {"dead_zone": 0.08, "curve": 1.5},
	"pitch": {"dead_zone": 0.1, "curve": 1.4},
	"trigger": {"dead_zone": 0.04, "curve": 1.0},
}
## How fast the wheels follow the stick (see "steering").
const STEERING := {"rate": 1.4, "rate_max": 9.0, "follow": 1.2, "key_jump": 0.4,
	"slow": 8.0, "fast": 32.0, "fast_rate": 0.45, "fast_rate_max": 1.5, "fast_lock": 0.4, "centre": 1.5}

static var pad := false                 # the last thing this machine's player touched was a pad
static var look: Dictionary = LOOK.duplicate()
static var sticks: Dictionary = STICKS.duplicate(true)
static var steering: Dictionary = STEERING.duplicate()
static var rumble: Dictionary = {}      # what core/rumble.gd plays, as the files say
static var dead_scale := 1.0            # from the options: every stick's dead zone times this
static var curve_scale := 1.0           # from the options: the steering curve times this
static var rate_scale := 1.0            # from the options: the steering rates times this
static var bound: Dictionary = {}       # action -> its definition as read (for tests and the help list)
static var problems: Array = []         # names in the files that mean nothing (for the load check)
static var pads: Dictionary = {}        # kind of pad -> what the files say of it
static var help: Dictionary = {}        # section -> its title and rows, for the list of every control
static var remap: Dictionary = {}       # the Keys tab's groups: section -> its title, order and [action, name] pairs (core/remap.gd)
static var howto: Dictionary = {}       # the how-to-play card's parts (core/howto.gd, mods/base/controls/howto.json)
static var kind := ""                   # the kind of the pad last touched ("" until one is)
static var last_device := -1            # the pad touched last (its rumble and light: core/rumble.gd)
static var kind_forced := ""            # from the options: draw this kind's buttons whatever is plugged in
static var _kinds: Dictionary = {}      # device number -> [its name, its kind] (worked out once for each name)
const USER_PATH := "user://controls.json"
const USER_FORM := 1
static var user: Dictionary = {}        # action -> the parts the player changed ({"keys": [...]}, {"buttons": [...], "axes": [...]})
static var keep_user := false           # changes are written to user_path (a window's run: load_user)
static var user_path := USER_PATH
static var user_writes := 0             # times the file was written (for tests)
static var dropped: Array = []         # why load_user set the file (or some of it) aside, as said in the log (for tests)
static var listening := false           # the Keys tab waits for a key or button: nothing else takes it
static var _made: Dictionary = {}       # actions setup made (so a later setup may clear them)
static var _trigger_dead := 0.35

## Buttons every kind of pad draws the same way, unless its file says otherwise.
const GENERIC := {
	"ls": {"draw": "stick", "text": "L", "say": "Left stick"},
	"rs": {"draw": "stick", "text": "R", "say": "Right stick"},
	"l3": {"draw": "stick", "text": "L", "press": true, "say": "Left stick pressed in"},
	"r3": {"draw": "stick", "text": "R", "press": true, "say": "Right stick pressed in"},
	"dpad": {"draw": "dpad", "arm": "", "say": "D-pad"},
	"up": {"draw": "dpad", "arm": "up", "say": "D-pad up"},
	"down": {"draw": "dpad", "arm": "down", "say": "D-pad down"},
	"left": {"draw": "dpad", "arm": "left", "say": "D-pad left"},
	"right": {"draw": "dpad", "arm": "right", "say": "D-pad right"},
}
const TOKENS := ["a", "b", "x", "y", "back", "start", "guide", "l3", "r3", "lb", "rb", "lt", "rt", "up", "down", "left", "right", "ls", "rs", "dpad"]


## Make every action in the files. An action that already exists (Godot's own ui_accept
## and ui_cancel, which have no pad buttons in 4.7) keeps what it has and gains the file's.
static func setup(files: Dictionary) -> void:
	var actions := {}
	var trigger_dead := 0.35
	look = LOOK.duplicate()
	sticks = STICKS.duplicate(true)
	steering = STEERING.duplicate()
	rumble = {}
	problems = []
	pads = {}
	help = {}
	remap = {}
	howto = {}
	for id in files:              # (in the order the mods were loaded: Mods.data keeps it)
		var f: Dictionary = files[id]
		for part in [["pads", pads], ["help", help], ["remap", remap]]:
			if f.get(part[0]) is Dictionary:
				for key in f[part[0]]:
					if f[part[0]][key] is Dictionary:
						part[1][key] = f[part[0]][key]
		if f.get("howto") is Dictionary:
			for key in f["howto"]:
				howto[key] = f["howto"][key]
		var acts = f.get("actions", {})
		if acts is Dictionary:
			for a in acts:
				actions[a] = acts[a]
		if f.get("look") is Dictionary:
			look.merge(f["look"], true)
		if f.get("sticks") is Dictionary:
			for part in f["sticks"]:
				if f["sticks"][part] is Dictionary:
					var was: Dictionary = sticks.get(part, {}).duplicate()
					was.merge(f["sticks"][part], true)
					sticks[part] = was
		if f.get("steering") is Dictionary:
			steering.merge(f["steering"], true)
		if f.get("rumble") is Dictionary:
			for key in f["rumble"]:
				rumble[key] = f["rumble"][key]
		if f.has("trigger"):
			trigger_dead = clampf(float(f["trigger"]), 0.05, 0.95)
	bound = actions
	_trigger_dead = trigger_dead
	for action in actions:
		_bind(action)


## Give one action what the files and the player's changes say, and nothing else.
static func _bind(action: String) -> void:
	var def := def_of(action)
	var on_trigger := false
	for ax in def.get("axes", []):
		on_trigger = on_trigger or str(ax).begins_with("lt") or str(ax).begins_with("rt")
	var dead := clampf(float(def.get("dead_zone", _trigger_dead if on_trigger else STICK_DEAD)), 0.01, 0.99)
	if not InputMap.has_action(action):
		InputMap.add_action(action, dead)
		_made[action] = true
	elif (_made.has(action) or user.has(action)) and OS.get_environment("OC_REMAP_FAULT") != "erase":
		InputMap.action_erase_events(action)      # (Godot's own ui_ actions keep theirs: the player cannot change them)
		InputMap.action_set_deadzone(action, dead)
	for key in def.get("keys", []):
		var code := OS.find_keycode_from_string(str(key))
		if code == KEY_NONE:
			problems.append("%s: no key called %s" % [action, key])
			continue
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		_add(action, ev)
	for b in def.get("buttons", []):
		if not BUTTONS.has(str(b)):
			problems.append("%s: no pad button called %s" % [action, b])
			continue
		var ev := InputEventJoypadButton.new()
		ev.device = -1
		ev.button_index = BUTTONS[str(b)]
		_add(action, ev)
	for ax in def.get("axes", []):
		var s := str(ax)
		var way := -1.0 if s.ends_with("-") else 1.0
		var axis_name := s.trim_suffix("-").trim_suffix("+")
		if not AXES.has(axis_name):
			problems.append("%s: no pad axis called %s" % [action, s])
			continue
		var ev := InputEventJoypadMotion.new()
		ev.device = -1
		ev.axis = AXES[axis_name]
		ev.axis_value = way
		_add(action, ev)


## An action as it is bound now: the files' definition with the player's changed parts over it.
static func def_of(action: String) -> Dictionary:
	var def: Dictionary = (bound[action] as Dictionary).duplicate() if bound.get(action) is Dictionary else {}
	for part in user.get(action, {}):
		def[part] = user[action][part]
	return def


## The key or button an action is on now, as a prompt shows it (item 193: a new player asked
## what "Use" is): "[E]" from the keyboard's binding, or on a pad (the last thing touched, or
## `on_pad` 1; 0 the keyboard) the pad's own name for its button, "[Y]" or "[Triangle]". An action with neither
## falls back to its key_route's words or its name, so a prompt never goes blank.
static func key_cap(action: String, on_pad: int = -1) -> String:
	var use_pad: bool = pad if on_pad < 0 else on_pad == 1
	var def := def_of(action)
	var buttons: Array = def.get("buttons", []) if def.get("buttons") is Array else []
	var keys: Array = def.get("keys", []) if def.get("keys") is Array else []
	if use_pad and not buttons.is_empty():
		return "[%s]" % plain("{%s}" % str(buttons[0]))
	if not keys.is_empty():
		return "[%s]" % str(keys[0])
	if not buttons.is_empty():
		return "[%s]" % plain("{%s}" % str(buttons[0]))
	return "[%s]" % str(def.get("key_route", action))


## A prompt's line with every <action> in it written as the key or button it is on now:
## "Hold <use> to take it" reads "Hold [E] to take it", and "Hold [Y] to take it" on a pad.
## Every prompt a player reads in the world goes through this (tools/prompt_keys.py checks
## that none says "Use" or "Interact" with no key), so a mod that moves a control moves it
## in every prompt too.
static func say_keys(line: String, on_pad: int = -1) -> String:
	var out := ""
	var i := 0
	while i < line.length():
		var end := line.find(">", i + 1) if line[i] == "<" else -1
		var name := line.substr(i + 1, end - i - 1) if end > i + 1 else ""
		if name != "" and name.is_valid_identifier() and (bound.has(name) or user.has(name)):
			out += key_cap(name, on_pad)
			i = end + 1
		else:
			out += line[i]
			i += 1
	return out


## The player's own controls: read user_path if `use_file` (a window's run), else none.
static func load_user(use_file: bool) -> void:
	user = {}
	dropped = []
	keep_user = use_file
	if not use_file:
		return
	var quiet := OS.get_environment("OC_FILES_FAULT") == "controls"
	var why := ""
	var wrong: Array = []
	if DirAccess.dir_exists_absolute(user_path):
		why = "a folder where the file goes; the files' controls used, and nothing rebound will be kept"
		keep_user = false
	elif FileAccess.file_exists(user_path):
		var text := FileAccess.get_file_as_string(user_path)
		var json := JSON.new()                  # (not JSON.parse_string, which puts an engine ERROR line in the log for a broken file)
		var data = json.data if text.strip_edges() != "" and json.parse(text) == OK else null
		if text.strip_edges() == "":
			why = "it is empty; the files' controls used"
		elif not (data is Dictionary):
			why = "it could not be read; the files' controls used, and the next change writes it anew"
		elif not (data.get("actions") is Dictionary):
			why = "it has no list of actions; the files' controls used"
		else:
			for a in data["actions"]:
				var d = data["actions"][a]
				if not (d is Dictionary) or str(a).begins_with("ui_"):
					wrong.append(str(a))
					continue
				var kept := {}
				for part in ["keys", "buttons", "axes"]:
					if not d.has(part):
						continue
					if not (d[part] is Array):
						wrong.append("%s/%s" % [a, part])
						continue
					var list: Array = []
					for v in d[part]:
						if v is String and named(part, v):
							list.append(v)
						else:
							wrong.append("%s/%s %s" % [a, part, v])
					if not list.is_empty() or (d[part] as Array).is_empty():      # (an empty list: the player cleared it; all wrong: the files' kept)
						kept[part] = list
				if not kept.is_empty():
					user[str(a)] = kept
	if not wrong.is_empty():
		why += ("; " if why != "" else "") + "%d binding(s) this game cannot read, the files' used for them: %s" % [wrong.size(), ", ".join(wrong)]
	if why != "" and not quiet:
		dropped.append(why)
		print("FILES dropped: controls.json: " + why)


## Whether `v` is a name the files may use in `part` ("keys", "buttons" or "axes").
static func named(part: String, v: String) -> bool:
	match part:
		"keys":
			return OS.find_keycode_from_string(v) != KEY_NONE
		"buttons":
			return BUTTONS.has(v)
		"axes":
			return AXES.has(v.trim_suffix("-").trim_suffix("+"))
	return false


## The player changes one action: `part` "keys" (key names) or "pad" (button and axis names,
## each sorted into its own list). Bound at once, and kept.
static func rebind(action: String, part: String, names: Array) -> void:
	if not bound.has(action) or action.begins_with("ui_"):
		return
	var own: Dictionary = user.get(action, {})
	if part == "keys":
		own["keys"] = names.filter(func(n): return named("keys", str(n)))
	else:
		own["buttons"] = names.filter(func(n): return named("buttons", str(n)))
		own["axes"] = names.filter(func(n): return not BUTTONS.has(str(n)) and named("axes", str(n)))
	user[action] = own
	_bind(action)
	save_user()


## Back to what the files say: one action, or every one ("").
static func reset(action: String = "") -> void:
	var which: Array = user.keys() if action == "" else [action]
	for a in which:
		user.erase(a)
		if bound.has(a):
			_bind(a)
	save_user()


## Write the player's changes (only a window's run keeps them).
static func save_user() -> bool:
	if not keep_user or OS.get_environment("OC_REMAP_FAULT") == "keep":
		return false
	var f := FileAccess.open(user_path, FileAccess.WRITE)
	if f == null:
		print("FILES dropped: controls.json: it could not be written (%s); the change holds until the game is closed" % error_string(FileAccess.get_open_error()))
		return false
	f.store_string(JSON.stringify({"form": USER_FORM, "actions": user}, "\t") + "\n")
	f.close()
	user_writes += 1
	return true


## What an action is bound to now, in words: its keys ("keys") or its pad's ("pad").
static func bound_text(action: String, part: String) -> String:
	var def := def_of(action)
	var out: Array = []
	if part == "keys":
		out = (def.get("keys", []) as Array).duplicate()
	else:
		for b in def.get("buttons", []):
			out.append(plain("{%s}" % b))
		for ax in def.get("axes", []):
			var s := str(ax)
			var n := s.trim_suffix("-").trim_suffix("+")
			if n == "lt" or n == "rt":
				out.append(plain("{%s}" % n))
			else:
				var stick := "left stick" if n.begins_with("left") else "right stick"
				var way := ("left" if s.ends_with("-") else "right") if n.ends_with("_x") else ("up" if s.ends_with("-") else "down")
				out.append("%s %s" % [stick, way])
	return " / ".join(out) if not out.is_empty() else "-"


## A pad's button or stick as a name rebind takes ("" for one that is not).
static func pad_name(event: InputEvent) -> String:
	if event is InputEventJoypadButton:
		for n in BUTTONS:
			if BUTTONS[n] == event.button_index and n != "guide":
				return n
	elif event is InputEventJoypadMotion and absf(event.axis_value) > 0.6:
		for n in AXES:
			if AXES[n] == event.axis:
				return n if n == "lt" or n == "rt" else n + ("-" if event.axis_value < 0.0 else "+")
	return ""


## Add a binding once. (setup runs again each time the game goes back to the title screen.)
static func _add(action: String, ev: InputEvent) -> void:
	if not InputMap.action_has_event(action, ev):
		InputMap.action_add_event(action, ev)


## Note which kind of device an event came from. A stick resting a little off centre
## does not count, and neither does a mouse that moved a pixel.
static func note(event: InputEvent) -> void:
	if event is InputEventJoypadButton and event.pressed:
		pad = true
		_touched(event.device)
	elif event is InputEventJoypadMotion and absf(event.axis_value) > 0.5:
		pad = true
		_touched(event.device)
	elif (event is InputEventKey and event.pressed) or (event is InputEventMouseButton and event.pressed):
		pad = false
	elif event is InputEventMouseMotion and event.relative.length() > 4.0:
		pad = false


## The right stick, after its dead zone and curve: radians to turn this frame (x: right, y: down).
static func look_step(delta: float, speed_scale: float = 1.0, dead_scale: float = 1.0) -> Vector2:
	if not InputMap.has_action("look_left"):
		return Vector2.ZERO
	var dead := clampf(float(look.get("dead_zone", 0.15)) * dead_scale, 0.0, 0.9)
	# Raw strengths, so the dead zone is ours (round, and set in the options), not the actions'.
	var v := Vector2(
		Input.get_action_raw_strength("look_right") - Input.get_action_raw_strength("look_left"),
		Input.get_action_raw_strength("look_down") - Input.get_action_raw_strength("look_up"))
	var push := v.length()
	if push <= dead:
		return Vector2.ZERO
	var amount := pow(clampf((push - dead) / (1.0 - dead), 0.0, 1.0), float(look.get("curve", 2.0)))
	var out := v / push * amount * float(look.get("speed", 3.2)) * speed_scale * delta
	if bool(look.get("invert_y", false)):
		out.y = -out.y
	return out


## A stick or trigger's travel (0 to 1) as a control: nothing inside the dead zone, then
## 0 to 1 along the curve of `part` in "sticks" (with the options' dead zone and curve).
static func shape(raw: float, part: String) -> float:
	var def: Dictionary = sticks.get(part, {})
	var dead := clampf(float(def.get("dead_zone", 0.1)) * dead_scale, 0.0, 0.9)
	var a := absf(raw)
	if a <= dead:
		return 0.0
	var curve := maxf(0.2, float(def.get("curve", 1.0)) * (curve_scale if part == "steer" or part == "pitch" else 1.0))
	return signf(raw) * pow(clampf((a - dead) / (1.0 - dead), 0.0, 1.0), curve)


## One action's strength, shaped: a key gives 1, a stick or trigger how far it is pushed.
static func strength(action: String, part: String) -> float:
	if not InputMap.has_action(action):
		return 0.0
	return shape(Input.get_action_raw_strength(action), part)


## Two actions as one axis from -1 to 1 (positive is `pos`), each side shaped by `part`.
static func axis(neg: String, pos: String, part: String) -> float:
	return clampf(strength(pos, part) - strength(neg, part), -1.0, 1.0)


## The left stick (or the keys) for walking: a round dead zone and the "move" curve.
## x is right, y is back, as Input.get_vector gives them; at most 1 long.
static func move_vector() -> Vector2:
	if not InputMap.has_action("move_fwd"):
		return Vector2.ZERO
	var v := Vector2(
		Input.get_action_raw_strength("move_right") - Input.get_action_raw_strength("move_left"),
		Input.get_action_raw_strength("move_back") - Input.get_action_raw_strength("move_fwd"))
	var push := v.length()
	if push < 0.0001:
		return Vector2.ZERO
	return v / push * shape(minf(push, 1.0), "move")


## The driving controls this step: throttle (-1 brake or reverse to 1), steer (1 left), pitch (1 nose up).
static func driving() -> Dictionary:
	return {
		"throttle": axis("drive_back", "drive_fwd", "trigger"),
		"push": strength("drive_fwd", "trigger"),
		"brake": strength("drive_back", "trigger"),
		"steer": axis("steer_right", "steer_left", "steer"),
		"pitch": axis("pitch_down", "pitch_up", "pitch"),
	}


## How far the wheels may turn this step, in radians, toward `want` from `now`: the rate
## follows how fast the stick itself moved (`stick_speed`, travel a second); a key's jump is
## not a stick's speed and keeps the slow rate. `max_steer` turns the stick's speed into radians.
## `speed` (m/s) slows both rates (see "steering": slow, fast); `own` is the vehicle file's
## "steering", which wins over the controls file's numbers.
static func steer_step(stick_speed: float, max_steer: float, delta: float, speed := 0.0, own := {}) -> float:
	var share := speed_share(speed, own)
	var rate := lerpf(steer_num("rate", own), steer_num("fast_rate", own), share) * rate_scale
	var top := maxf(rate, lerpf(steer_num("rate_max", own), steer_num("fast_rate_max", own), share) * rate_scale)
	var follow := stick_speed * max_steer * steer_num("follow", own)
	return clampf(follow, rate, top) * delta


## One of the "steering" numbers: the vehicle file's (`own`), else the controls files', else the default.
static func steer_num(key: String, own := {}) -> float:
	return float(own.get(key, steering.get(key, STEERING.get(key, 0.0))))


## How far `speed` (m/s) is from "slow" (0) to "fast" (1), eased so the change has no corner.
static func speed_share(speed: float, own := {}) -> float:
	var slow := steer_num("slow", own)
	var fast := maxf(slow + 0.1, steer_num("fast", own))
	return smoothstep(slow, fast, absf(speed))



# --- kinds of pad, and lines with buttons drawn in them ---

static func _touched(device: int) -> void:
	last_device = device
	var joy_name := Input.get_joy_name(device)       # (a pad unplugged and another put in its place may be another kind)
	if not _kinds.has(device) or _kinds[device][0] != joy_name:
		_kinds[device] = [joy_name, kind_for(joy_name, Input.get_joy_info(device))]
	kind = _kinds[device][1]


## The kinds in the files, the order they are tried in.
static func kinds() -> Array:
	var out: Array = pads.keys()
	out.sort_custom(func(a, b): return float(pads[a].get("order", 50)) < float(pads[b].get("order", 50)) or (float(pads[a].get("order", 50)) == float(pads[b].get("order", 50)) and str(a) < str(b)))
	return out


## Which kind a pad is, from the name the machine gives it and what else it says of it.
static func kind_for(joy_name: String, info: Dictionary = {}) -> String:
	var said := (joy_name + " " + str(info.get("raw_name", ""))).to_lower()
	var maker = info.get("vendor_id", 0)
	var vendor: int = int(maker) if (maker is int or maker is float) else str(maker).to_int()
	var fallback := ""
	for k in kinds():
		var def: Dictionary = pads[k]
		if fallback == "" or (bool(def.get("default", false)) and not bool(pads[fallback].get("default", false))):
			fallback = k
		if vendor != 0:
			for v in def.get("vendors", []):
				if int(v) == vendor:
					return k
		for word in def.get("match", []):
			if str(word) != "" and said.contains(str(word).to_lower()):
				return k
	return fallback


## The kind whose buttons are drawn now: the options' choice, else the pad last touched,
## else the kind used when nothing is known.
static func kind_now() -> String:
	if pads.has(kind_forced):
		return kind_forced
	if pads.has(kind):
		return kind
	return kind_for("")


## What to draw for one of a pad's buttons (core/pad_glyph.gd). `k` is a kind ("" = the one in use).
static func glyph(token: String, k: String = "") -> Dictionary:
	var which := k if pads.has(k) else kind_now()
	var own = (pads.get(which, {}) as Dictionary).get("glyphs", {})
	if own is Dictionary and own.get(token) is Dictionary:
		return own[token]
	if GENERIC.has(token):
		return GENERIC[token]
	return {"draw": "pill", "text": token.to_upper()}


## A line cut into its pieces: ["text", words], ["pad", a button's name], ["key", a key's name].
static func pieces(markup: String) -> Array:
	var out: Array = []
	var words := ""
	var i := 0
	while i < markup.length():
		var c := markup[i]
		if markup.substr(i, 3) == "[]]":       # the ] key's cap (the [ key's, "[[]", reads as it is)
			if words != "":
				out.append(["text", words])
				words = ""
			out.append(["key", "]"])
			i += 3
			continue
		var close := "}" if c == "{" else ("]" if c == "[" else "")
		var end := markup.find(close, i + 1) if close != "" else -1
		if end > i + 1:
			if words != "":
				out.append(["text", words])
				words = ""
			out.append(["pad" if c == "{" else "key", markup.substr(i + 1, end - i - 1)])
			i = end + 1
		else:
			words += c
			i += 1
	if words != "":
		out.append(["text", words])
	return out


## The same line as plain words: a key by its name, a pad's button by what that pad calls it.
static func plain(markup: String, k: String = "") -> String:
	var out := ""
	for piece in pieces(markup):
		if piece[0] == "pad":
			var g := glyph(str(piece[1]), k)
			out += str(g.get("say", g.get("text", str(piece[1]).to_upper())))
		else:
			out += str(piece[1])
	return out


## Pad buttons a line names that no pad has (a slip of the pen in a hint or the list).
static func odd_tokens(markup: String) -> Array:
	var out: Array = []
	for piece in pieces(markup):
		if piece[0] == "pad" and not TOKENS.has(str(piece[1])):
			out.append(str(piece[1]))
	return out
