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


## Make every action in the files. An action that already exists (Godot's own ui_accept
## and ui_cancel, which have no pad buttons in 4.7) keeps what it has and gains the file's.
static func setup(files: Dictionary) -> void:
	var actions := {}
	var trigger_dead := 0.35
	look = LOOK.duplicate()
	problems = []
	for id in files:              # (in the order the mods were loaded: Mods.data keeps it)
		var f: Dictionary = files[id]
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
	elif event is InputEventJoypadMotion and absf(event.axis_value) > 0.5:
		pad = true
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
