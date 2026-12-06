extends Node
## Haze by height (Ada's design, iteration 135, Part 1, 4): from the air the far world is
## seen clearly, not as a grey sheet.
##
## On the ground the haze is as it always was: it begins at a quarter of the view distance
## R and is at its thickest (THICK) at R - 5, where real squares stop being built, so a
## square is never seen being built. As the eye rises above the ground under it, from LOW to
## HIGH metres (eased), the haze's end moves out to FAR x R and its thickest thins to
## THIN_AIR: the far view (core/far_view.gd, with the ways since iteration 138) is what is
## seen out there, and from that height it carries the city.
##
## Each machine works this out for its own camera, every drawn frame: it is a look, not a
## world setting, so the host decides nothing here. A map may give its own numbers under
## "haze" (keys "low", "high", "far", "thin_air"), as it does its "stream" numbers.
## The end is held a little short of the camera's far clip, so that the clip is never seen
## as an edge in clear air (at R over about 830 m the end is the clip's, not FAR x R).
##
## Checked by `-- --host --haze --map=base:region` (tools/haze.gd).

const LOW := 40.0          # metres above the ground: below this the haze is the ground's
const HIGH := 200.0        # and from this up it is the air's (walaby's default: 200 m)
const FAR := 3.0           # the haze's end in the air, in view distances (walaby's default: three times)
const THICK := 0.8         # how much the haze hides at its thickest, on the ground (main.gd's FAR_HAZE)
const THIN_AIR := 0.55     # the same, in the air
const CLIP_ROOM := 5.0     # metres the haze's end stays short of the camera's far clip

var env: Environment
var city: Node             # core/city.gd, for the ground's height; null before a game
var view := 800.0          # R: the "view distance" rule, set by main.gd
var low := LOW
var high := HIGH
var far := FAR
var thin_air := THIN_AIR
var lift := 0.0            # the eye's height above the ground, this frame (for the check)
var air := 0.0             # 0 on the ground, 1 from HIGH up, eased between


## Take the map's own numbers, if it gives any.
func use_map(map: Dictionary) -> void:
	var h: Dictionary = map.get("haze", {})
	low = float(h.get("low", LOW))
	high = maxf(float(h.get("high", HIGH)), low + 1.0)
	far = maxf(float(h.get("far", FAR)), 1.0)
	thin_air = clampf(float(h.get("thin_air", THIN_AIR)), 0.0, 1.0)


func set_view(metres: float) -> void:
	view = metres
	if env:
		env.fog_depth_begin = view * 0.25
	apply_at(null)


func _process(_delta: float) -> void:
	apply_at(get_viewport().get_camera_3d() if is_inside_tree() else null)


## Set the haze for an eye (a camera; null: on the ground). Returns the haze's end.
func apply_at(cam: Camera3D) -> float:
	if env == null:
		return 0.0
	lift = 0.0
	var clip := INF
	if cam != null:
		var eye := cam.global_position
		lift = eye.y - (city.height(eye.x, eye.z) if city != null else 0.0)
		clip = cam.far
	air = smoothstep(low, high, lift)
	var ground_end := view - 5.0
	var air_end := minf(view * far, clip - CLIP_ROOM)
	var end := lerpf(ground_end, maxf(air_end, ground_end), air)
	env.fog_depth_end = end
	env.fog_density = lerpf(THICK, thin_air, air)
	return end
