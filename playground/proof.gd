extends RefCounted

# Measure the visible puppet, not its replication target.
static func layout(yard) -> bool:
	if yard.pieces.size() != 161 or not yard.scraps.is_empty() or not yard.links.is_empty() or not yard.markers.is_empty() or not yard.riders.is_empty():
		return false
	for p in yard.pieces:
		if p.broken or p.holder or not p.transform.is_finite() or p.position.distance_to(p.home.origin) >= 0.02 or p.quaternion.angle_to(p.home.basis.get_rotation_quaternion()) > 0.01:
			print("layout mismatch ", p.name, " ", p.transform)
			return false
		if yard.multiplayer.is_server() and (not p.sleeping or p.freeze):
			return false
	return true

static func snapshot(yard) -> Array:
	return yard.pieces.map(func(p): return p.transform)

static func moved(yard, start: Array) -> int:
	var count := 0
	for p in yard.pieces:
		count += int(p.position.distance_to(start[p.index].origin) > 0.05)
	return count

static func still(yard, start: Array) -> bool:
	for p in yard.pieces:
		if p.position.distance_to(start[p.index].origin) > 0.001 or p.quaternion.angle_to(start[p.index].basis.get_rotation_quaternion()) > 0.001:
			return false
	return true

static func on_curve(track, seat) -> bool:
	var n := int(track.config.curve_segments)
	var deck: float = track.config.rail - track.size().y / 2
	for i in n:
		var station: Transform3D = track.transform * track.station((i+0.5)/n-0.5)
		var local: Vector3 = station.affine_inverse() * seat.position
		if absf(local.z) <= track.size().z / (2*n) and absf(local.x) < track.size().x/2 - track.config.rail and absf(local.y - deck - seat.size().y/2) < 0.12:
			return true
	return false
