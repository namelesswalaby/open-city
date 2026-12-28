extends RefCounted
## Short throws. The target and time are fixed on release, so receivers
## can miss. Continue the same arc down to the grass on a missed catch.

static func position_at(shot: Dictionary, age: float) -> Vector3:
	var t: float = age / shot.duration
	return shot.start.lerp(shot.target, t) + Vector3.UP * (4.0 * shot.arc * t * (1.0 - t))


## Earliest reach along this step, or INF. Test the relative motion of both
## the hand and the disc, so even a long frame can't skip the catch.
static func reach_time(a: Vector3, b: Vector3, hand_before: Vector3, hand: Vector3, radius: float) -> float:
	var r := a - hand_before
	var v := b - hand - r
	var c := r.length_squared() - radius * radius
	if c <= 0.0:
		return 0.0
	var speed2 := v.length_squared()
	var approach := -r.dot(v)
	var d := approach * approach - speed2 * c
	if speed2 < 0.000001 or approach <= 0.0 or d < 0.0:
		return INF
	var t := (approach - sqrt(d)) / speed2
	return t if t <= 1.0 else INF


## A harmless swept volume. Never apply an impulse, damage or a crime.
static func blocked_at(space: PhysicsDirectSpaceState3D, probe: PhysicsShapeQueryParameters3D, a: Vector3, b: Vector3) -> float:
	probe.transform = Transform3D(Basis.IDENTITY, a)
	probe.motion = Vector3.ZERO
	if not space.intersect_shape(probe, 1).is_empty():
		return 0.0
	probe.motion = b - a
	var times := space.cast_motion(probe)
	return times[0] if times[0] < 1.0 else INF
