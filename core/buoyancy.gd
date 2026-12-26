extends RefCounted
## Boats: a hull that floats on the map's water, and an outboard that pushes it (Iteration
## item 72). A vehicle file with a "boat" section is one (core/vehicle.gd calls step() every
## physics step on the host, and on a guest for the boat it is driving, in place of wheels):
##     "boat": { "draft": 0.32,          metres of hull under the water at rest, laden as made
##               "depth": 0.9,           metres from the hull's bottom to its gunwale: deeper
##                                       than this and no more of it is under to lift it
##               "points": [3, 5],       hull points across and along its bottom (body box) where
##                                       the water is felt; each carries its share of the weight
##               "damp": 0.45,           how much bobbing is damped (1 = it stops dead)
##               "thrust": 9000,         newtons the propeller pushes with at full throttle
##               "reverse": 0.45,        share of that going astern (S, or Space: the brake is reverse)
##               "top_speed": 15,        m/s at full throttle on open water (sets the hull's drag)
##               "still_drag": 0.25,     share of its speed the water takes a second at a crawl, so
##                                       hands off it comes to rest (top_speed still holds)
##               "side_drag": 14,       how much harder the water holds it sideways than end on
##               "turn_damp": 2.2,       how hard the water stops it spinning
##               "prop": [0, 0.15, -2.3],  where the propeller is, in the vehicle's own space: it
##                                       pushes only while it is under water (aground or on the
##                                       bank, it spins in the air)
##               "bow": [0.45, 1.5],     [height, length] of the slope cut under the front of the hull's
##                                       box, as the model's keel rises to the bow: it rides up a low
##                                       lip (a weir) that a square front runs into; left out: square
##               "hull_friction": 0.4,   how hard the hull rubs on what is solid (a weir's crest, a rock, a
##                                       dock); left out: 1, as a car's body. The bed has its own grip
##                                       (aground_grip, below)
##               "righting": 0.3,        metres of righting arm: a hull heeled past 60 degrees (landed hard
##                                       off a weir) is turned back upright by the water, and lifts less
##                                       the further over it lies, so it has no upside-down way to float;
##                                       left out: 0, no such help
##               "trim": 0.07,           radians the bow lifts at top speed (it planes)
##               "chop": 0.04,           metres the water's surface rocks up and down
##               "aground_drag": 2.5,    how hard the bottom holds it, for each share of its
##                                       points on the bed (on top of the hull box's own friction)
##               "aground_grip": 0.6,    how hard the bed holds it still, for each newton of its weight
##                                       the bed carries and the water does not
##               "sink_time": 25,        seconds from holed (out of health) to under
##               "spawn_depth": 1.2,     the spawn menu puts it on water at least this deep: where
##                                       the player stands, or the nearest such (core/main.gd)
##               "wake": {"color": "#f2f6f8", "amount": 60} }   the stand-in spray at the stern
##                                       (core/vehicle.gd _show_wake); false: none
## A part of the model called "outboard" that has come off takes the push with it.
## The water's height at a point is the map's: city.water_at() (the sea's "water_level", or the
## level of a "waters" entry, a river's or a reservoir's), and there is water there only where the
## ground (city.height()) is below it. Nothing here knows a level of its own.
## Steering turns the outboard: the push leans sideways at the stern and the boat turns, more
## the faster the water goes past, as an outboard does. Hands off, it drifts to a stop.

const DEFAULTS := {"draft": 0.32, "depth": 0.9, "points": [3, 5], "damp": 0.45, "thrust": 9000.0, "reverse": 0.45,
	"top_speed": 15.0, "side_drag": 14.0, "turn_damp": 2.2, "prop": [0.0, 0.15, -2.3], "trim": 0.07, "chop": 0.04,
	"still_drag": 0.25, "righting": 0.0, "aground_drag": 2.5, "aground_grip": 0.6, "sink_time": 25.0}


## The boat's section with what it leaves out filled in, and its hull points made from the body
## box (`size`, its underside `bottom` metres above the vehicle's zero).
static func conf(boat: Dictionary, size: Vector3, bottom: float) -> Dictionary:
	var b := DEFAULTS.duplicate(true)
	b.merge(boat, true)
	var n: Array = b["points"]
	var across := maxi(2, int(n[0]))
	var along := maxi(2, int(n[1]))
	var pts: Array = []
	for i in across:
		for j in along:
			# the bow narrows: the front row's points come in towards the middle
			var u := lerpf(-0.5, 0.5, i / float(across - 1))
			var w := lerpf(-0.5, 0.5, j / float(along - 1))
			var narrow := 1.0 - 0.45 * clampf((w - 0.15) / 0.35, 0.0, 1.0)
			pts.append(Vector3(u * size.x * 0.9 * narrow, bottom, w * size.z * 0.92))
	b["hull"] = pts
	b["length"] = size.z
	var p: Array = b["prop"]
	b["prop_at"] = Vector3(float(p[0]), float(p[1]), float(p[2]))
	return b


## Is there water at (x, z), and how high does it stand? [surface, bed]; the surface is -INF
## where the ground is above the water (dry land).
## Given `y` (a hull's point), a point in a sealed volume (a tunnel, a station: city.water_over(), item
## 354) has none either, nor a bed of the map's (the box's own floor carries it).
static func water(city, x: float, z: float, y: float = INF) -> Vector2:
	if city == null:
		return Vector2(-INF, 0.0)
	var top := float(city.water_at(x, z))
	var bed := float(city.height(x, z))         # (perf/overnight: once, and the dear water_over() only where the bed is under the water)
	if y < top and bed < top and city.has_method("water_over") and float(city.water_over(Vector3(x, y, z))) == -INF:
		return Vector2(-INF, -INF)
	return Vector2(top if bed < top else -INF, bed)


## The nearest place to `at` with water at least `deep` metres deep, looking out in rings up to
## `reach` metres. Its y is the water's surface. Vector3.INF if there is none.
static func find_water(city, at: Vector3, deep: float, reach: float = 400.0) -> Vector3:
	var here := water(city, at.x, at.z)
	if here.x - here.y >= deep:
		return Vector3(at.x, here.x, at.z)
	var ring := 2.0
	while ring <= reach:
		var steps := maxi(8, int(ring * TAU / 4.0))
		var best := Vector3.INF
		for k in steps:
			var a := k * TAU / steps
			var p := at + Vector3(sin(a), 0.0, cos(a)) * ring
			var w := water(city, p.x, p.z)
			if w.x - w.y >= deep:
				best = Vector3(p.x, w.x, p.z)
				break
		if best != Vector3.INF:
			# a little further out, so the whole hull is in water that deep, not just its middle
			var out := Vector3(best.x - at.x, 0.0, best.z - at.z).normalized()
			for extra: float in [4.0, 3.0, 2.0, 1.0, 0.0]:
				var q: Vector3 = best + out * extra
				var wq := water(city, q.x, q.z)
				if wq.x - wq.y >= deep:
					return Vector3(q.x, wq.x, q.z)
			return best
		ring += maxf(2.0, ring * 0.06)      # (finer near, coarser far: a few thousand looks at most)
	return Vector3.INF


## One physics step of the water on a boat. throttle -1..1 (minus is astern), steer -1..1 (+1 is
## left), afloat 0..1 (how much of the hull still keeps water out: 1 sound, 0 holed and full).
## Returns what it found, for the HUD, the sound and the tests:
##   {"wet": share of the hull points in water, "aground": share on the bed, "prop": the
##    propeller is under water, "under": metres the gunwale is under (minus: above), "speed": m/s ahead}
static func step(v: RigidBody3D, b: Dictionary, city, throttle: float, steer: float, max_steer: float, afloat: float, delta: float) -> Dictionary:
	var g := float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8)) * v.gravity_scale
	var m := v.mass
	var hull: Array = b["hull"]
	var n := hull.size()
	var draft := maxf(float(b["draft"]), 0.05)
	var depth := maxf(float(b["depth"]), draft + 0.05)
	var omega := sqrt(g / draft)
	var share := m / n
	var k := share * g / draft * afloat           # newtons a point is lifted by, a metre under
	var c := 2.0 * float(b["damp"]) * omega * share
	var t := Time.get_ticks_msec() / 1000.0
	var chop := float(b["chop"])
	var xf := v.global_transform
	var righting := float(b["righting"])
	# a hull lying over (up < 0.3) lifts less, and none upside down, so it cannot float on its keel plane
	var up_share := smoothstep(-0.6, 0.3, xf.basis.y.y) if righting > 0.0 else 1.0
	k *= up_share
	var wet := 0
	var aground := 0
	var under := -INF
	var lifted := 0.0                 # newtons the water carries, bobbing aside
	for p_local: Vector3 in hull:
		var p: Vector3 = xf * p_local
		var w := water(city, p.x, p.z, p.y)
		if w.y > p.y - 0.06:
			aground += 1
		if w.x == -INF:
			continue
		var top := w.x + chop * sin(t * 1.7 + p.x * 0.31) * cos(t * 1.3 + p.z * 0.27)
		var d := top - p.y
		under = maxf(under, d - depth)
		if d <= 0.0:
			continue
		wet += 1
		var at := p - v.global_position
		var vel := v.linear_velocity + v.angular_velocity.cross(at)
		lifted += k * minf(d, depth)
		var lift := k * minf(d, depth) - c * vel.y * minf(d / draft, 1.0)
		v.apply_force(Vector3(0.0, lift, 0.0), at)
	var wet_share := wet / float(n)
	var basis := xf.basis
	var fwd := basis.z
	var side := basis.x
	var vf := v.linear_velocity.dot(fwd)
	var vs := v.linear_velocity.dot(side)
	var top_speed := maxf(float(b["top_speed"]), 1.0)
	var thrust := float(b["thrust"])
	if wet_share > 0.0:
		# The water's drag: end on it is what top_speed says (full thrust = drag at top speed); sideways
		# the hull is a keel. A little that grows with speed alone, so it comes to rest.
		var lin := m * float(b["still_drag"])
		var kf := maxf(thrust - lin * top_speed, thrust * 0.5) / (top_speed * top_speed)
		var ks := kf * float(b["side_drag"])
		var drag := -fwd * (kf * vf * absf(vf) + lin * vf) - side * (ks * vs * absf(vs) + m * 0.8 * vs)
		v.apply_central_force(drag * wet_share)
		# Spinning, rolling and pitching are damped by the water too.
		var spin := v.angular_velocity
		var yaw := spin.dot(basis.y)
		v.apply_torque(-basis.y * yaw * m * float(b["turn_damp"]) * wet_share)
		var rest := spin - basis.y * yaw
		v.apply_torque(-rest * m * 0.6 * wet_share)
		# Heeled past 60 degrees, the water rights it (about its own length axis when it lies upside down).
		if righting > 0.0 and basis.y.y < 0.5:
			var axis := basis.y.cross(Vector3.UP)
			axis = axis.normalized() if axis.length() > 0.1 else basis.z
			v.apply_torque(axis * m * g * righting * (1.0 - basis.y.y) * 0.5 * wet_share)
		# It planes: the bow lifts with speed (against the hull's own stiffness in pitch).
		var stiff := 0.0
		for p_local: Vector3 in hull:
			stiff += p_local.z * p_local.z
		stiff *= k
		var go := clampf(vf / top_speed, 0.0, 1.2)
		v.apply_torque(-basis.x * stiff * float(b["trim"]) * go * go * wet_share)
	# The propeller, where it is: only under water does it push.
	var prop: Vector3 = xf * (b["prop_at"] as Vector3)
	var pw := water(city, prop.x, prop.z, prop.y)
	# Ahead, the propeller pushes only under the surface and clear of the bed (on a shoal it digs in
	# and stops: a boat does not drive itself up a beach). Astern the leg is tilted up and works in
	# any water 0.15 m deep, so a boat run aground can back off.
	var prop_wet := pw.x != -INF and pw.x > prop.y and pw.y < prop.y
	var prop_astern := pw.x != -INF and pw.x - pw.y >= 0.15
	if (prop_wet if throttle > 0.0 else prop_astern) and throttle != 0.0:
		var push := thrust * (throttle if throttle > 0.0 else throttle * float(b["reverse"]))
		var a := steer * max_steer
		var dir := fwd * cos(a) - side * sin(a)
		v.apply_force(dir * push, prop - v.global_position)
	# On the bottom: it drags, the more of it the more (a shoal, a bank), and the bed grips it with
	# the weight it carries that the water does not: lightly aground it backs off, high on a beach
	# it stays (get out and swim).
	var ag_share := aground / float(n)
	if ag_share > 0.0:
		var flat := Vector3(v.linear_velocity.x, 0.0, v.linear_velocity.z)
		v.apply_central_force(-flat * m * float(b["aground_drag"]) * ag_share)
		var on_bed := clampf(m * g - lifted, 0.0, m * g)
		var grip := float(b["aground_grip"]) * on_bed
		if flat.length() > 0.01:
			v.apply_central_force(-flat.normalized() * minf(grip, m * flat.length() / maxf(delta, 0.001)))
	return {"wet": wet_share, "aground": ag_share, "prop": prop_wet, "under": under, "speed": vf}
