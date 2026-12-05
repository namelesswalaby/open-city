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
## Files are read in mod order; a later mod's action replaces the earlier one whole, so a
## mod can move one control without touching the rest. (Bindings are only ever added: an
## action made by an earlier run of setup keeps what it was given then.) The mouse's buttons, wheel and
## movement stay in code (core/player.gd) and are not rebound here.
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
## and the list of every control that F1 shows (core/help_view.gd):
##     "help": { "car": { "order": 40, "title": "In a car", "rows": [
##                 { "what": "horn", "keys": "[H]", "pad": "{b}", "actions": ["horn"] } ] } }
##   keys, pad    a line with buttons in it: [Text] is a keyboard key, {name} a pad's button
##                (a b x y lb rb lt rt back start l3 r3 up down left right, and ls rs for
##                the sticks, dpad for the whole d-pad). Hints (core/hints.gd) are written the same way.
##   actions      (optional) the actions the row speaks of: a tool checks that every key
##                and button the row shows really is bound to one of them
## A later mod's pad or help section of the same name replaces the earlier one whole.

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

static var pad := false                 # the last thing this machine's player touched was a pad
static var look: Dictionary = LOOK.duplicate()
static var bound: Dictionary = {}       # action -> its definition as read (for tests and the help list)
static var problems: Array = []         # names in the files that mean nothing (for the load check)
static var pads: Dictionary = {}        # kind of pad -> what the files say of it
static var help: Dictionary = {}        # section -> its title and rows, for the list of every control
static var kind := ""                   # the kind of the pad last touched ("" until one is)
static var kind_forced := ""            # from the options: draw this kind's buttons whatever is plugged in
static var _kinds: Dictionary = {}      # device number -> [its name, its kind] (worked out once for each name)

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
	problems = []
	pads = {}
	help = {}
	for id in files:              # (in the order the mods were loaded: Mods.data keeps it)
		var f: Dictionary = files[id]
		for part in [["pads", pads], ["help", help]]:
			if f.get(part[0]) is Dictionary:
				for key in f[part[0]]:
					if f[part[0]][key] is Dictionary:
						part[1][key] = f[part[0]][key]
		var acts = f.get("actions", {})
		if acts is Dictionary:
			for a in acts:
				actions[a] = acts[a]
		if f.get("look") is Dictionary:
			look.merge(f["look"], true)
		if f.has("trigger"):
			trigger_dead = clampf(float(f["trigger"]), 0.05, 0.95)
	bound = actions
	for action in actions:
		var def: Dictionary = actions[action] if actions[action] is Dictionary else {}
		var on_trigger := false
		for ax in def.get("axes", []):
			on_trigger = on_trigger or str(ax).begins_with("lt") or str(ax).begins_with("rt")
		var dead := float(def.get("dead_zone", trigger_dead if on_trigger else STICK_DEAD))
		if not InputMap.has_action(action):
			InputMap.add_action(action, clampf(dead, 0.01, 0.99))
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



# --- kinds of pad, and lines with buttons drawn in them ---

static func _touched(device: int) -> void:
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
