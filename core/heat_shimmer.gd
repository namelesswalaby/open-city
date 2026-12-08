extends MeshInstance3D
## Heat shimmer (item 296): on a hot clear afternoon the air over the far ground wavers, as it does over
## a road in summer. A pass over the finished picture moves each far, low pixel a pixel or two back and
## forth: nothing near the eye (under sky.json's shimmer "from" metres), nothing high in the sky, and
## nothing at all while `strength` is 0, when the pass is hidden and costs nothing.
##
## sky.json "shimmer" (all optional):
##   "strength"  0 to 1, at its most (0: never)
##   "hours"     [from, to]: the afternoon it can show in (eased over "ease" hours at each end)
##   "sun"       [low, high]: degrees of the sun above the horizon over which it comes in (a hot sun)
##   "from", "full"  metres: where it starts, and where it is at its full
##   "pixels"    how far a pixel moves at full strength, on a 1080-line screen
##   "speed"     how fast it wavers
## It shows only under clear's own sky: cloud over clear's, the weather's fog, or rain take it away.
## Drawn by each machine for its own eye; nothing is sent.

const SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform sampler2D depth : hint_depth_texture, filter_nearest;
uniform float strength = 0.0;
uniform float from = 60.0;
uniform float full = 300.0;
uniform float pixels = 1.6;
uniform float speed = 3.0;

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

void fragment() {
	float d = textureLod(depth, SCREEN_UV, 0.0).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	float dist = d <= 0.000001 ? 100000.0 : -v.z / v.w;
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(v.xyz / max(abs(v.w), 1e-6), 0.0)).xyz);
	float low = 1.0 - smoothstep(0.015, 0.11, abs(dir.y));          // only near the horizon
	float w = strength * low * smoothstep(from, full, dist);
	float y = SCREEN_UV.y * 1080.0 / 9.0;                             // the same bands whatever the screen
	float x = SCREEN_UV.x * 1080.0 * VIEWPORT_SIZE.x / VIEWPORT_SIZE.y / 23.0;
	vec2 off = vec2(sin(y * 1.7 + TIME * speed * 2.3 + sin(x * 0.7 + TIME * speed * 0.6)),
			0.45 * sin(y * 2.9 - TIME * speed * 1.7 + x * 0.3));
	vec2 uv = SCREEN_UV + off * pixels * w * (VIEWPORT_SIZE.y / 1080.0) / VIEWPORT_SIZE;
	ALBEDO = textureLod(screen, uv, 0.0).rgb;
}
"""

var strength := 0.0          # what is drawn now, 0 to 1 (read by tools/look_lessons.gd, L10)
static var shimmer_break := false     # tools/look_lessons.gd's break: never any shimmer (L10 must FAIL)
var _mat: ShaderMaterial
var _set := -1.0


func setup(d: Dictionary) -> void:
	name = "HeatShimmer"
	var q := QuadMesh.new()
	q.size = Vector2(1.0, 1.0)
	mesh = q
	_mat = ShaderMaterial.new()
	var s := Shader.new()
	s.code = SHADER
	_mat.shader = s
	# First of everything see-through: the picture it reads is the solid one, taken before glass, rain
	# and smoke are drawn, so drawn after any of those it would paint them out. Drawn first, they all
	# go over it (near glass unwavering, as it should be).
	_mat.render_priority = Material.RENDER_PRIORITY_MIN
	_mat.set_shader_parameter("from", float(d.get("from", 60.0)))
	_mat.set_shader_parameter("full", float(d.get("full", 300.0)))
	_mat.set_shader_parameter("pixels", float(d.get("pixels", 1.6)))
	_mat.set_shader_parameter("speed", float(d.get("speed", 3.0)))
	material_override = _mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 16384.0      # drawn over the whole screen wherever the camera is
	visible = false


## How strong the shimmer should be: `hour` the clock, `sun_up` the sun's height in degrees, and the
## weather's `overcast`, `murk` and `rain` (each 0 to 1).
static func wanted(d: Dictionary, hour: float, sun_up: float, overcast: float, murk: float, rain: float) -> float:
	if shimmer_break:
		return 0.0
	var hours: Array = d.get("hours", [12.0, 18.0])
	var ease := maxf(float(d.get("ease", 1.0)), 0.01)
	var in_hours := smoothstep(float(hours[0]), float(hours[0]) + ease, hour) * (1.0 - smoothstep(float(hours[1]) - ease, float(hours[1]), hour))
	var sun: Array = d.get("sun", [30.0, 50.0])
	var hot := smoothstep(float(sun[0]), float(sun[1]), sun_up)
	var clear := (1.0 - smoothstep(0.0, 0.25, overcast)) * (1.0 - smoothstep(0.0, 0.1, murk)) * (1.0 - smoothstep(0.0, 0.02, rain))
	return float(d.get("strength", 0.0)) * in_hours * hot * clear


## Eases towards `want` (over about ten seconds) and shows the pass only while there is any.
func tick(want: float, delta: float) -> void:
	strength = move_toward(strength, want, delta / 10.0)
	if absf(strength - _set) > 0.003 or (strength == 0.0 and _set != 0.0):
		_set = strength
		_mat.set_shader_parameter("strength", strength)
		visible = strength > 0.0
