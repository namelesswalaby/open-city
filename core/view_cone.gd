extends RefCounted
## What a player's camera can see (item 291; walaby, 2026-12-08: "cars are still disappearing while
## in view"). Traffic is put on the road and taken off it only where no player can see it, and that
## test used the body's facing and a fixed 65 degrees either side, flat. From a helicopter the camera
## rides behind and above, looks down, and a wide screen sees far more to the sides than 65 degrees.
##
## So each player shares its camera (core/player.gd: view_at, view_dir, view_lens) and this works out
## whether a point is inside that camera's frustum, with the real vertical field of view and the
## screen's aspect ratio: the horizontal half angle is atan(tan(vertical / 2) * aspect), which at
## 21:9 and 70 degrees is 58 degrees, not 35. A port of an older game got this wrong for a wide screen
## and had ambulances appear and vanish with the camera's angle (from a video walaby sent).
##
## `margin` is metres added round the point (a car is some 2.5 m about its middle), so a car with
## any part on screen counts as seen. Nothing here reads the engine's camera: a host works it out for
## a guest from what the guest shares, and a test for any screen shape.

const CAR_MARGIN := 3.0           # metres round a vehicle's middle that count (its corners)
const NEAR := 0.05
const SPARE_FOV := 10.0           # degrees added to the field of view by the host's traffic: a guest's camera reaches it a little late, and turns meanwhile
const SPARE_ADD := 30.0           # ...and where something is to be added (a car put on the road, a far car handed over): the camera may turn onto it before it has moved


## Whether `point` (with `margin` metres round it) is on the screen of a camera at `at` looking along
## `forward`, with `up` roughly up, vertical field of view `fov_v` degrees and width / height `aspect`.
static func sees(at: Vector3, forward: Vector3, fov_v: float, aspect: float, point: Vector3, margin: float = 0.0, up := Vector3.UP) -> bool:
	if forward.length_squared() < 1e-6 or fov_v <= 0.0 or aspect <= 0.0:
		return false
	var f := forward.normalized()
	var r := f.cross(up)
	if r.length_squared() < 1e-6:          # (straight down or up: any side will do)
		r = f.cross(Vector3.FORWARD)
	r = r.normalized()
	var u := r.cross(f).normalized()
	var to := point - at
	var z := to.dot(f)
	if z + margin < NEAR:
		return false                         # behind the camera
	var tv := tan(deg_to_rad(clampf(fov_v, 1.0, 179.0)) * 0.5)
	var th := tv * aspect
	# Inside each side plane, with the point's margin measured square to that plane.
	var x := absf(to.dot(r))
	var y := absf(to.dot(u))
	var zz := maxf(z, 0.0)
	return x - margin * sqrt(1.0 + th * th) <= zz * th and y - margin * sqrt(1.0 + tv * tv) <= zz * tv


## The horizontal field of view, in degrees, of a camera with this vertical one and aspect.
static func fov_h(fov_v: float, aspect: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(fov_v) * 0.5) * aspect))
