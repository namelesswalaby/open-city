extends RefCounted
## Riding a board: the numbers and the sums (DEVLOG, Iteration 147, "skateboarding: the design").
##
## A board is a prop whose file has a "ride" section (mods/base/props/skateboard.json is the
## first). Every key is optional: the file's are laid over DEFAULTS below, key by key, so a
## mod's board says only what differs. Riding is the rider's own body (core/player.gd moves
## it, `_skate_step`); this file holds no state and needs no scene, so the checks can hold the
## real run against the arithmetic here (tools/skate.gd, S1).
##
##     const Skate := preload("res://core/skate.gd")
##     var c := Skate.conf(prop_def)
##     v = Skate.step(c, v, t.y, g, dt, kick_accel, braking)

const DEFAULTS := {
	"reach": 2.0,
	"push": {"kick": 1.5, "time": 0.3, "every": 0.5, "top": 7.0, "fast": 9.5},
	"roll": 0.25,
	"drag": 0.004,
	"brake": 5.0,
	"top": 22.0,
	"turn": {"rate": 2.4, "grip": 9.0, "air": 1.0, "lean": 22.0},
	"ollie": {"speed": 3.4, "again": 0.25, "pop": 25.0},
	"land": {"angle": 40.0, "fall": 9.0},
	"bail": {"hit": 4.0, "shove": 3.0, "step_off": 6.0, "water": 0.3, "slide": 6.0, "down": 1.2, "up": 0.6,
		"safe": 6.0, "harm": 3.0, "board_keeps": 0.7, "board_spin": 6.0},
	"body_turn": 70.0,
	"poses": {"ride": "skate", "push": "skate_push", "air": "skate_air"}}

## For the checks only (tools/skate.gd, --skate-flat): the slope's term left out, to show S1 to S3 can fail.
static var no_slope := false

## A kerb's leaning face is met as an upright one this high (mods/base/ways_look.json's kerb).
const KERB_HIGH := 0.15
## Ground whose normal leans more than this, on a body marked "kerbs", is a kerb's face (as core/vehicle.gd's KERB_LEAN).
const KERB_LEAN := 0.2


## The board's numbers: DEFAULTS with the prop file's "ride" laid over them. {} if the prop is not a board.
static func conf(def: Dictionary) -> Dictionary:
	if not def.has("ride") or not def["ride"] is Dictionary:
		return {}
	return _over(DEFAULTS, def["ride"])


static func _over(base: Dictionary, top: Dictionary) -> Dictionary:
	var out := base.duplicate(true)
	for k in top:
		if out.has(k) and out[k] is Dictionary and top[k] is Dictionary:
			out[k] = _over(out[k], top[k])
		else:
			out[k] = top[k]
	return out


## The acceleration along the nose (m/s2) on the ground. `v` is signed (below 0: rolling tail
## first); `ty` is how steeply the nose points up (the nose's direction laid into the ground,
## a unit vector's y); `g` the world's gravity; `kick` the push under way (m/s2, 0 for none);
## `braking` the back key.
static func accel(c: Dictionary, v: float, ty: float, g: float, kick: float, braking: bool) -> float:
	var slope := 0.0 if no_slope else -g * ty
	var roll := float(c["roll"])
	var a := slope - float(c["drag"]) * v * absf(v) + kick
	if braking and v > 0.0:
		a -= float(c["brake"])
	if absf(v) > 0.001:
		a -= roll * signf(v)
	elif absf(a) <= roll:
		return 0.0                     # at rest, a slope gentler than roll / g holds it still
	else:
		a -= roll * signf(a)
	return a


## One step of the speed along the nose.
static func step(c: Dictionary, v: float, ty: float, g: float, dt: float, kick: float, braking: bool) -> float:
	var nv := v + accel(c, v, ty, g, kick, braking) * dt
	# Rolling and braking only ever slow it: they never carry it through zero.
	var slope := 0.0 if no_slope else -g * ty
	if v != 0.0 and signf(nv) != signf(v) and absf(slope) <=float(c["roll"]) + (float(c["brake"]) if braking else 0.0) and kick == 0.0:
		nv = 0.0
	if braking and v > 0.0 and nv < 0.0:
		nv = 0.0                       # a dragged foot stops it; it does not reverse
	var top := float(c["top"])
	return clampf(nv, -top, top)


## The push: the acceleration a kick gives while it is under way, never past the top
## (`fast` with the run key held): a step of `dt` never carries it over.
static func kick_accel(c: Dictionary, v: float, fast: bool, dt: float) -> float:
	var p: Dictionary = c["push"]
	var top := float(p["fast"] if fast else p["top"])
	if v >= top:
		return 0.0
	return minf(float(p["kick"]) / maxf(0.01, float(p["time"])), (top - v) / maxf(0.001, dt))


## The fastest the nose can be turned at this speed (radians a second, at full lean).
static func turn_rate(c: Dictionary, speed: float) -> float:
	var t: Dictionary = c["turn"]
	return minf(float(t["rate"]), float(t["grip"]) / maxf(0.001, absf(speed)))


## A landing: true if it rides on. `angle` is degrees between the nose and the way it is
## travelling over the ground; `fall` how fast it was coming down (m/s).
static func lands(c: Dictionary, angle: float, fall: float) -> bool:
	return angle <= float(c["land"]["angle"]) and fall <= float(c["land"]["fall"])


## Meeting something solid at `into` m/s straight into it: "bail" at bail.hit or more, else "slide".
static func meets(c: Dictionary, into: float) -> String:
	return "bail" if into >= float(c["bail"]["hit"]) else "slide"


## The health a bail costs at this speed (before the "Damage" rule).
static func harm(c: Dictionary, speed: float) -> float:
	var b: Dictionary = c["bail"]
	return maxf(0.0, speed - float(b["safe"])) * float(b["harm"])
