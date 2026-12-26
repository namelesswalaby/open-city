extends Node
## Haze by height (Ada's design, iteration 135, Part 1, 4): from the air the far world is
## seen clearly, not as a grey sheet.
##
## On the ground the haze is as it always was: it begins at a quarter of the view distance
## R and is at its thickest (THICK) at R - 5, where real squares stop being built, so a
## square is never seen being built; at speed it is thickest SPEED_SECS of the eye's speed
## nearer still (at most SPEED_MOST metres: 20 m at 40 m/s), as the loader's front lags. As the eye rises above the ground under it, from LOW to
## HIGH metres (eased), the haze's end moves out to FAR x R and its thickest thins to
## THIN_AIR: the far view (core/far_view.gd, with the ways since iteration 138) is what is
## seen out there, and from that height it carries the city.
##
## Each machine works this out for its own camera, every drawn frame: it is a look, not a
## world setting, so the host decides nothing here. A map may give its own numbers under
## "haze" (keys "low", "high", "far", "whole", "thin_air", "speed_secs", "speed_most"), as it does its "stream" numbers.
## Flying (more than FLYING metres over the ground under it), the eye's height is read from
## the lowest land round about: 70 m over a hilltop is hundreds of metres over the plain that is
## being looked at. Off the ground the camera's clip moves out past all the land there is (the
## map, its ring of hills and the apron beyond: core/city.gd), so land runs to the horizon; and
## from WHOLE_FROM to WHOLE_AT metres up the haze's end goes out with it, to WHOLE, with
## AIR_CURVE to keep some air in front of the far land.
##
## Checked by `-- --host --haze --map=base:region` (tools/haze.gd).

const LOW := 40.0          # metres above the ground: below this the haze is the ground's
const HIGH := 200.0        # and from this up it is the air's (walaby's default: 200 m)
const FAR := 3.0           # the haze's end a little way up, in view distances
const WHOLE := 45000.0     # metres: the haze's end high up, and the camera's clip off the ground
const WHOLE_FROM := 120.0  # metres of height from which the end goes on out to WHOLE...
const WHOLE_AT := 300.0    # ...which it reaches here
const THICK := 0.8         # how much the haze hides at its thickest, on the ground (main.gd's FAR_HAZE)
const THIN_AIR := 0.55     # the same, a little way up
const THICK_HIGH := 0.95   # and high up: at the very end the land has all but turned into the horizon
const AIR_CURVE := 0.45    # the haze's curve high up: about 0.1 hidden at 2.4 km, 0.3 at 8 km, 0.65 at 20 km
const CLIP_ROOM := 5.0     # metres the haze's end stays short of the camera's far clip
const SPEED_SECS := 0.5    # at speed the ground's haze is full this many seconds of the eye's speed nearer (item 162: in a window at 40 m/s the
						   # loader showed a few squares 6 to 8 m inside the haze's end; the PS2-era cure, the haze thicker at speed)...
const SPEED_MOST := 40.0   # ...never more than this many metres nearer
const SPEED_JUMP := 300.0  # an eye that moved faster than this (m/s) in one frame was put there (a teleport, a tool's shot): its speed starts again
const SPEED_SMOOTH := 0.5  # seconds the eye's speed is smoothed over
const FLYING := 65.0       # metres over the ground under it from which the land round about counts (eased in from 20 m less)
const ROUND: Array[float] = [600.0, 1200.0]   # how far out, in eight directions, the lowest land is looked for

var env: Environment
var city: Node             # core/city.gd, for the ground's height; null before a game
var view := 800.0          # R: the "view distance" rule, set by main.gd
var low := LOW
var high := HIGH
var far := FAR
var whole := WHOLE
var as_before := false     # tools: the haze as it was before 2026-12-26, to compare
var high_up := 0.0         # 0 below WHOLE_FROM, 1 from WHOLE_AT up, eased between
var thin_air := THIN_AIR
var speed_secs := SPEED_SECS
var speed_most := SPEED_MOST
var speed := 0.0           # the eye's speed over the map, smoothed (m/s), from _process
var _eye_was := Vector3.INF
var lift := 0.0            # the eye's height above the ground, this frame (for the check)
var air := 0.0             # 0 on the ground, 1 from HIGH up, eased between

## The weather's own air (Iteration 287, Part 5; WS3), set each frame by core/weather_keeper.gd.
## With a sight S over 0 the haze ends at the lesser of R - 5 and S, begins at the lesser of R / 4
## and S / 5, its thickest goes from THICK to 1.0 as S comes THICKEN metres inside R, and the sky
## takes the fog: at S the air hides everything. As the eye rises from `top` to `top` + LET_GO the
## weather's S lets go and the haze is the air's own again. S 0 (clear) is the old haze exactly.
const THICKEN := 100.0
const LET_GO := 100.0
var weather_sight := 0.0
var weather_top := 0.0
var held := 0.0            # how much of the weather's air holds at this eye (0 to 1), this frame
var _weathered := false
var hide_beyond := INF     # beyond this many metres the air hides everything (the keeper hides what is wholly past it); INF: nothing
## Thick weather begins at the eye (P81). Godot's depth fog is pow(smoothstep(begin, end, d), curve):
## with the haze's own begin (S / 5) and curve (1.5), fog of 140 m hid nothing for 28 m and only 4%
## at 40 m, then closed like a wall; real fog thins with distance from the first metre. As the
## weather's murk (core/night_look.gd sets it: 0 at "fog_thin_at", 1 at "fog_thick_at") comes on,
## squared, the begin goes to 0 and the curve to NEAR_CURVE (fog: 27% hidden at 20 m, 57% at 50 m;
## a storm, murk 0.73, only part of the way: 2% at 50 m, 16% at 100 m, where it was 1%).
const CURVE := 1.5         # the haze's own curve (main.gd sets it so)
const NEAR_CURVE := 0.45
var murk := 0.0
var near_share := 0.0      # how far the begin and curve have gone towards the eye, this frame (for the check)
var break_under := false   # tools/haze.gd's break: the height from the ground under the eye alone
var break_clip := false    # tools/haze.gd's break: the camera's clip left where it was
var break_near := false    # tools/fog_storm.gd's break: the old begin and curve under the weather
var sky_share := 1.0       # how much of the weather's fog the sky takes overhead (core/night_look.gd sets it: under rain and storm
						   # the sky shades itself into the fog's colour at the horizon, so a tower's outline still goes, and the cloud shows above)


## Take the map's own numbers, if it gives any.
func use_map(map: Dictionary) -> void:
	var h: Dictionary = map.get("haze", {})
	low = float(h.get("low", LOW))
	high = maxf(float(h.get("high", HIGH)), low + 1.0)
	far = maxf(float(h.get("far", FAR)), 1.0)
	whole = maxf(float(h.get("whole", WHOLE)), 1.0)
	thin_air = clampf(float(h.get("thin_air", THIN_AIR)), 0.0, 1.0)
	speed_secs = maxf(float(h.get("speed_secs", SPEED_SECS)), 0.0)
	speed_most = maxf(float(h.get("speed_most", SPEED_MOST)), 0.0)


func set_view(metres: float) -> void:
	view = metres
	if env:
		env.fog_depth_begin = view * 0.25
	apply_at(null)


func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	_track_speed(cam, delta)
	apply_at(cam)


## The eye's speed over the map, smoothed over SPEED_SMOOTH; 0 again after a jump.
func _track_speed(cam: Camera3D, delta: float) -> void:
	if cam == null or delta <= 0.0:
		return
	var eye := cam.global_position
	var step := Vector2(eye.x - _eye_was.x, eye.z - _eye_was.z).length() / delta if _eye_was.is_finite() else INF
	_eye_was = eye
	if step > SPEED_JUMP:
		speed = 0.0
		return
	speed = lerpf(speed, step, minf(1.0, delta / SPEED_SMOOTH))


## Set the haze for an eye (a camera; null: on the ground). Returns the haze's end.
func apply_at(cam: Camera3D) -> float:
	if env == null:
		return 0.0
	lift = 0.0
	var clip := INF
	if cam != null:
		var eye := cam.global_position
		lift = _lift(eye)
		if not cam.has_meta("haze_far"):
			cam.set_meta("haze_far", cam.far)      # the camera's own clip, to come back to
		clip = float(cam.get_meta("haze_far"))
	air = smoothstep(low, high, lift)
	var ground_end := view - 5.0 - minf(speed * speed_secs, speed_most)
	high_up = 0.0 if as_before else smoothstep(WHOLE_FROM, WHOLE_AT, lift)
	var clip_end := clip
	if cam != null:
		if air > 0.0 and not break_clip and not as_before:
			clip_end = maxf(clip, whole + CLIP_ROOM)
		cam.far = clip_end
	var air_end := minf(view * far, clip - CLIP_ROOM)
	var end := lerpf(ground_end, maxf(air_end, ground_end), air)
	end = lerpf(end, maxf(end, minf(whole, clip_end - CLIP_ROOM)), high_up)
	var density := lerpf(lerpf(THICK, thin_air, air), THICK_HIGH, high_up)
	hide_beyond = INF
	held = 0.0
	near_share = 0.0
	if weather_sight <= 0.0:
		if _weathered:                   # (put back as set_view and main.gd leave them; untouched otherwise, W6)
			env.fog_depth_begin = view * 0.25
			env.fog_sky_affect = 0.0
			_weathered = false
		env.fog_depth_curve = lerpf(CURVE, AIR_CURVE, high_up)
	else:
		_weathered = true
		held = 1.0 - smoothstep(weather_top, weather_top + LET_GO, lift)
		var s := weather_sight
		var k := clampf((view - s) / THICKEN, 0.0, 1.0)
		end = lerpf(end, minf(ground_end, s), held)
		density = lerpf(density, lerpf(THICK, 1.0, k), held)
		env.fog_depth_begin = lerpf(view * 0.25, minf(view * 0.25, s / 5.0), held)
		near_share = 0.0 if break_near else held * clampf(murk, 0.0, 1.0) * clampf(murk, 0.0, 1.0)
		env.fog_depth_begin = lerpf(env.fog_depth_begin, 0.0, near_share)
		env.fog_depth_curve = lerpf(lerpf(CURVE, AIR_CURVE, high_up * (1.0 - held)), NEAR_CURVE, near_share)
		env.fog_sky_affect = held * k * sky_share
		if held >= 1.0 and k >= 1.0:
			hide_beyond = end
	env.fog_depth_end = end
	env.fog_density = density
	return end


## The eye's height for the haze: over the ground under it, and for a flying eye over the lowest
## land round about (never under the sea's level).
func _lift(eye: Vector3) -> float:
	if city == null:
		return eye.y
	var under: float = eye.y - city.height(eye.x, eye.z)
	var flying := 0.0 if break_under or as_before else smoothstep(FLYING - 20.0, FLYING, under)
	if flying <= 0.0:
		return under
	var lowest: float = eye.y - under
	for r in ROUND:
		for i in 8:
			var a := TAU * i / 8.0
			lowest = minf(lowest, maxf(city.height(eye.x + cos(a) * r, eye.z + sin(a) * r), 0.0))
	return lerpf(under, maxf(eye.y - lowest, under), flying)
