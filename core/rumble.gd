extends RefCounted
## The pad's rumble and its light bar, for this machine's own player.
##
## What is felt is data: "rumble" in a controls file (mods/base/controls/rumble.json is the
## base game's), read by core/controls.gd into Controls.rumble:
##     "events": { "shot": { "weak": 0.3, "strong": 0.6, "seconds": 0.08 }, ... }
##         a jolt: the two motors' strengths (0 to 1) and how long. weak is the small fast
##         motor in the right grip, strong the heavy one in the left. Asked for with
##         play(name, amount): amount (0 to 1, or more) scales both strengths.
##     "vehicle_damage_fraction": 0.20   vehicle feedback only on health loss, with a full
##         crash pulse at this share of maximum health. Zero or absent uses the road effects below.
##     "crash":  { "from": 25, "full": 220 }   a car's speed lost in a second (m/s a second)
##         that starts to be felt, and that is felt at full strength
##     "hum":    { "idle": [0.03, 0.0], "speed": [0.10, 0.04], "top": 40, "rough": [0.0, 0.16], "slip": [0.10, 0.22] }
##         felt all the time in a vehicle with its engine on: idle at a standstill, more of
##         speed toward `top` m/s, rough while a wheel is on a kerb, slip while a tyre slides
##     "light":  { "off": "#000000", "colors": ["#ff2020", "#2040ff"], "flash": [0, 1.2, 1.8, 2.6, 3.6, 5.0] }
##         a light bar (a DualSense's): dark when nobody wants you; the police's colours in
##         turn at flash[stars] changes a second when you are wanted
## The options menu's rumble slider multiplies every strength (0 is off) and its light bar
## box turns the light off. Nothing is sent to a pad the player has not touched last, so a
## pad lying on the desk while someone plays with the keys stays still; on a machine with
## no pad nothing is sent at all.
##
## Godot 4.7 reaches the two grip motors (Input.start_joy_vibration) and a light bar
## (Input.set_joy_light); it has no call for an Xbox pad's trigger motors or a DualSense's
## adaptive triggers, so those are not used (DEVLOG, Iteration of the pad).

const Controls := preload("res://core/controls.gd")
const SEND_EVERY := 0.1          # seconds between messages to the pad while it hums
const LAST := 0.15               # how long each such message lasts (a little more than SEND_EVERY: no gaps)

static var strength := 1.0       # the options' slider (0 off, up to 1.5)
static var light_on := true      # the options' box
static var asked: Array = []     # every jolt asked for: [name, weak, strong, seconds] (for tests; kept short)
static var sent := 0             # messages that reached a pad (for tests)
static var felt := Vector2.ZERO  # what the motors were last asked to do, weak and strong, after the slider (for tests)
static var _jolts: Array = []    # [weak, strong, until msec]
static var _hum := Vector2.ZERO  # this step's hum: weak, strong
static var _next_send := 0.0
static var _was := Vector2(-1.0, -1.0)
static var _light_t := 0.0
static var _light_was := Color(-1, -1, -1)


## A jolt, by its name in "events", scaled by `amount`.
static func play(event_name: String, amount: float = 1.0) -> void:
	var def = Controls.rumble.get("events", {}).get(event_name)
	if not def is Dictionary or amount <= 0.0:
		return
	var weak := clampf(float(def.get("weak", 0.0)) * amount, 0.0, 1.0)
	var strong := clampf(float(def.get("strong", 0.0)) * amount, 0.0, 1.0)
	var secs := maxf(0.01, float(def.get("seconds", 0.1)))
	asked.append([event_name, weak, strong, secs])
	if asked.size() > 64:
		asked.pop_front()
	_jolts.append([weak, strong, Time.get_ticks_msec() + int(secs * 1000.0)])


## How hard a crash is felt, from the speed lost in a second (0 below "from", 1 at "full").
static func crash_amount(lost_per_second: float) -> float:
	var c: Dictionary = Controls.rumble.get("crash", {})
	var from := float(c.get("from", 25.0))
	var full := maxf(from + 1.0, float(c.get("full", 220.0)))
	if lost_per_second <= from:
		return 0.0
	return clampf((lost_per_second - from) / (full - from), 0.0, 1.0)


## The hum of a vehicle this step: speed in m/s, and whether a wheel is on a kerb or sliding.
static func hum(speed: float, rough: bool, slip: bool) -> void:
	var h: Dictionary = Controls.rumble.get("hum", {})
	var idle := _pair(h.get("idle", [0.0, 0.0]))
	var fast := _pair(h.get("speed", [0.0, 0.0]))
	var k := clampf(absf(speed) / maxf(1.0, float(h.get("top", 40.0))), 0.0, 1.0)
	var v := idle + fast * k
	if rough:
		v += _pair(h.get("rough", [0.0, 0.0]))
	if slip:
		v += _pair(h.get("slip", [0.0, 0.0]))
	_hum = Vector2(maxf(_hum.x, v.x), maxf(_hum.y, v.y))


## Every physics step on this machine's own player: send what is felt now to the pad in
## the hand, and the wanted level to its light bar.
static func step(delta: float, stars: int) -> void:
	var now := Time.get_ticks_msec()
	var w := _hum.x
	var s := _hum.y
	_hum = Vector2.ZERO
	var keep: Array = []
	for j in _jolts:
		if now < int(j[2]):
			keep.append(j)
			w = maxf(w, float(j[0]))
			s = maxf(s, float(j[1]))
	_jolts = keep
	felt = Vector2(clampf(w * strength, 0.0, 1.0), clampf(s * strength, 0.0, 1.0))
	_next_send -= delta
	var pads := _pads()
	if felt != _was and (felt == Vector2.ZERO or _next_send <= 0.0 or felt.length() > _was.length() + 0.05):
		_next_send = SEND_EVERY
		for dev in pads:
			if felt == Vector2.ZERO:
				Input.stop_joy_vibration(dev)
			else:
				Input.start_joy_vibration(dev, felt.x, felt.y, LAST)
				sent += 1
		_was = felt
	elif felt != Vector2.ZERO and _next_send <= 0.0:
		_next_send = SEND_EVERY
		for dev in pads:
			Input.start_joy_vibration(dev, felt.x, felt.y, LAST)
			sent += 1
	_light(delta, stars, pads)


## The colour the light bar shows for `stars` at time `t` (seconds).
static func light_color(stars: int, t: float) -> Color:
	var l: Dictionary = Controls.rumble.get("light", {})
	var off := Color.from_string(str(l.get("off", "#000000")), Color.BLACK)
	if stars <= 0 or not light_on:
		return off
	var colors: Array = l.get("colors", ["#ff2020", "#2040ff"])
	var flash: Array = l.get("flash", [0.0, 1.2, 1.8, 2.6, 3.6, 5.0])
	if colors.is_empty():
		return off
	var rate := float(flash[clampi(stars, 0, flash.size() - 1)]) if not flash.is_empty() else 1.0
	var i := int(floor(t * rate)) % colors.size()
	return Color.from_string(str(colors[i]), off)


static func _light(delta: float, stars: int, pads: Array) -> void:
	_light_t += delta
	var c := light_color(stars, _light_t)
	if c == _light_was:
		return
	_light_was = c
	for dev in pads:
		if Input.has_joy_light(dev):
			Input.set_joy_light(dev, c)


## The pads to send to: the one this player touched last, if a pad was touched last.
static func _pads() -> Array:
	if strength <= 0.0 and not light_on:
		return []
	if not Controls.pad:
		return []
	var out: Array = []
	for dev in Input.get_connected_joypads():
		if dev == Controls.last_device or Controls.last_device < 0:
			out.append(dev)
	return out


static func _pair(v) -> Vector2:
	if v is Array and v.size() >= 2:
		return Vector2(float(v[0]), float(v[1]))
	return Vector2.ZERO
