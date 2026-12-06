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
	"grind": {"snap": 0.3, "above": 0.25, "angle": 50.0, "friction": 1.2, "min": 1.0, "bend": 35.0, "pop": 2.0,
		"balance": {"start": 0.15, "grow": 1.4, "lean": 3.0, "bend_kick": 0.3},
		"sound": "", "sound_gain_db": -6.0},
	"poses": {"ride": "skate", "push": "skate_push", "air": "skate_air", "grind": "skate_grind"}}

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


# --- Grinding: an ollie onto an edge that is marked grindable. ---
#
# An edge is marked by a node in the group "grinds" with a meta "grind": an Array of
# polylines, each an Array (or PackedVector3Array) of points in the node's own space. Who
# marks one: core/prop.gd from a prop file's "grind" key; core/ways.gd for kerbs (the lip
# where a kerb meets the pavement) unless the kerb's look says "grind": false; and a block
# scene by hand (a node's metadata "grind", set in the editor: core/block_scene.gd puts
# every node that has one in the group).

## For the checks only (tools/skate.gd, --skate-nogrind): no edge is ever caught, to show the G cases can fail.
static var no_grind := false


## Every marked polyline whose bounds come within `r` of `at`, in the world: each a PackedVector3Array.
static func edges_near(tree: SceneTree, at: Vector3, r: float) -> Array:
	var out: Array = []
	for n in tree.get_nodes_in_group("grinds"):
		if not n is Node3D or not n.has_meta("grind"):
			continue
		var node := n as Node3D
		var moves := node is RigidBody3D and not (node as RigidBody3D).freeze
		var w: Array
		if moves or not node.has_meta("_grind_world"):
			w = []
			var xf := node.global_transform
			for line in node.get_meta("grind"):
				var pts := PackedVector3Array()
				for p in line:
					pts.append(xf * (p if p is Vector3 else Vector3(float(p[0]), float(p[1]), float(p[2]))))
				if pts.size() >= 2:
					var box := AABB(pts[0], Vector3.ZERO)
					for p in pts:
						box = box.expand(p)
					w.append([pts, box])
			if not moves:
				node.set_meta("_grind_world", w)
		else:
			w = node.get_meta("_grind_world")
		for e: Array in w:
			if (e[1] as AABB).grow(r).has_point(at):
				out.append(e[0])
	return out


## Is an edge caught on this step? `from` the board's feet now, `to` where this step would
## put them, `vel` its velocity. The feet must come down onto the edge from above (no more
## than grind.above over it, no lower than it), within grind.snap of it across, travelling
## within grind.angle degrees of along it, at grind.min or more. {} if none, else {pts, i,
## u (metres from point i), dir (+1 towards the later points, -1 back), at (the point)}.
static func catch_edge(c: Dictionary, edges: Array, from: Vector3, to: Vector3, vel: Vector3) -> Dictionary:
	if no_grind or vel.y > 0.5:
		return {}
	var gr: Dictionary = c["grind"]
	var snap := float(gr["snap"])
	var above := float(gr["above"])
	var cos_max := cos(deg_to_rad(float(gr["angle"])))
	var flat := Vector2(vel.x, vel.z)
	if flat.length() < float(gr["min"]):
		return {}
	var best := {}
	var best_d := INF
	for pts: PackedVector3Array in edges:
		for i in pts.size() - 1:
			var a := pts[i]
			var b := pts[i + 1]
			var ab := Vector2(b.x - a.x, b.z - a.z)
			var len2 := ab.length_squared()
			if len2 < 0.0001:
				continue
			var p := Vector2(to.x - a.x, to.z - a.z)
			var t := clampf(p.dot(ab) / len2, 0.0, 1.0)
			var q := a.lerp(b, t)
			var d := Vector2(to.x - q.x, to.z - q.z).length()
			if d > snap or d >= best_d:
				continue
			if from.y < q.y - 0.02 or to.y > q.y + above:
				continue
			var along := flat.normalized().dot(ab.normalized())
			if absf(along) < cos_max:
				continue
			best_d = d
			best = {"pts": pts, "i": i, "u": a.distance_to(q), "dir": 1 if along >= 0.0 else -1, "at": q}
	return best


## One step of the speed along an edge: friction, and the slope of the way it is going
## (`ty`, the unit tangent's y in the direction of travel).
static func grind_speed(c: Dictionary, v: float, ty: float, g: float, dt: float) -> float:
	return minf(float(c["top"]), v - (float(c["grind"]["friction"]) + g * ty) * dt)


## One step of the balance (-1 to 1; past either the rider is off): it tips further the
## further it leans (balance.grow), and the rider's lean (`steer`, -1 to 1, against the tip)
## brings it back (balance.lean).
static func balance_step(c: Dictionary, b: float, steer: float, dt: float) -> float:
	var bc: Dictionary = c["grind"]["balance"]
	return b + (b * float(bc["grow"]) + steer * float(bc["lean"])) * dt
