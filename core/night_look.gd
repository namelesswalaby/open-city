extends Node
## How the day looks as it turns: the sky's colours (blue by day, orange and pink across a
## dusk or a dawn, deep blue at night), the sun's warm colour low down, the haze's colour, a
## moon and stars in the sky, a little cloud, and how many of the town's lit windows are lit
## at each hour (most dark in the small hours). The colours are data, mods/base/looks/sky.json.
##
## It does not decide when it is night: the clock does (core/main.gd, the time-of-day rule),
## and hands it the light level (0 at night, 1 at noon) and the hour through apply().
##
## Cost: one sky shader, a few noise lookups a pixel of sky; the stars and the moon are left
## out of the sky's lighting pass (AT_CUBEMAP_PASS), and that pass is spread over frames
## (Sky.PROCESS_MODE_INCREMENTAL), redone when the clock moves (once a second).

const Look := preload("res://core/look.gd")

const SHADER := """
shader_type sky;
render_mode use_debanding;

uniform vec3 top_color : source_color = vec3(0.36, 0.52, 0.74);
uniform vec3 horizon_color : source_color = vec3(0.78, 0.76, 0.70);
uniform vec3 ground_color : source_color = vec3(0.35, 0.35, 0.34);
uniform vec3 glow_color : source_color = vec3(1.0, 0.42, 0.24);
uniform float glow = 0.0;
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sun_color : source_color = vec3(1.0);
uniform float sun_up = 1.0;
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_color : source_color = vec3(0.9, 0.93, 1.0);
uniform float moon_cos = 0.99926;
uniform float night = 0.0;
uniform float stars = 0.0;
uniform float star_density = 0.012;
uniform float clouds = 0.25;
uniform vec3 cloud_color : source_color = vec3(0.95);
uniform float energy_comp = 1.0;     // undoes the clock's dimming of the background, which other code reads as the light level

float h2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float h3(vec3 p) {
	return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y);
}

void sky() {
	vec3 d = EYEDIR;
	float up = d.y;
	vec3 col;
	if (up >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(up, 0.0, 1.0), 0.55));
	} else {
		col = mix(horizon_color, ground_color, clamp(-up * 5.0, 0.0, 1.0));
	}
	// Dusk and dawn: a warm band low round the whole sky, strongest towards the sun.
	float toward = max(dot(normalize(vec3(d.x, 0.0, d.z) + vec3(0.0001)), normalize(vec3(sun_dir.x, 0.0, sun_dir.z) + vec3(0.0001))), 0.0);
	float band = exp(-abs(up) * 5.0);
	col += glow_color * glow * band * (0.25 + 0.75 * pow(toward, 3.0));
	if (!AT_CUBEMAP_PASS) {
		// The sun's disc, while it is up.
		float sd = dot(d, sun_dir);
		col += sun_color * smoothstep(0.99965, 0.99975, sd) * 3.0 * sun_up;
		col += sun_color * pow(max(sd, 0.0), 600.0) * 0.6 * sun_up;
		// The moon, and a faint halo round it.
		float md = dot(d, moon_dir);
		col = mix(col, moon_color * 1.3, smoothstep(moon_cos, moon_cos + 0.00006, md) * night);
		col += moon_color * pow(max(md, 0.0), 400.0) * 0.18 * night;
		// Stars: one in a few hundred cells of a grid on the sky, fading out low down.
		if (up > 0.0 && stars > 0.0) {
			vec3 g = d * 260.0;
			vec3 cell = floor(g);
			float r = h3(cell);
			if (r > 1.0 - star_density) {
				float s = smoothstep(0.32, 0.0, length(fract(g) - 0.5));
				float bright = 0.4 + 0.6 * h3(cell + 7.0);
				col += vec3(0.85, 0.9, 1.0) * s * bright * stars * 1.6 * smoothstep(0.02, 0.2, up);
			}
		}
	}
	// A thin, still layer of cloud.
	if (up > 0.0 && clouds > 0.0) {
		vec2 uv = d.xz / (up + 0.12) * 1.4;
		float n = noise(uv) * 0.55 + noise(uv * 2.7 + 3.1) * 0.3 + noise(uv * 6.3 + 7.7) * 0.15;
		float c = smoothstep(1.0 - clouds, 1.0 - clouds + 0.3, n) * smoothstep(0.0, 0.2, up);
		col = mix(col, cloud_color, c * 0.8);
	}
	COLOR = col * energy_comp;
}
"""

var main: Node
var mat: ShaderMaterial
var data: Dictionary = {}
var light := 1.0         # the light level last applied
var dusk := 0.0          # how much of a dusk or dawn's colour was in it (0..1)
var lit_share := 1.0     # the share of the lit windows that are lit at this hour


func setup(main_node: Node) -> void:
	main = main_node
	name = "NightLook"
	for id in Mods.data("looks"):          # (in mod order: a later mod's keys win)
		if str(id).get_slice(":", 1) == "sky":
			data.merge(Mods.data("looks")[id], true)
	Look.global_number("oc_dark_share")
	var shader := Shader.new()
	shader.code = SHADER
	mat = ShaderMaterial.new()
	mat.shader = shader
	var sky: Sky = main.env.sky
	sky.sky_material = mat
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	mat.set_shader_parameter("ground_color", _c("ground", "#5a5a58"))
	mat.set_shader_parameter("moon_color", _c("moon_color", "#e8ecff"))
	mat.set_shader_parameter("moon_cos", cos(deg_to_rad(float(data.get("moon_size_degrees", 2.2)) * 0.5)))
	mat.set_shader_parameter("star_density", float(data.get("star_density", 0.012)))
	mat.set_shader_parameter("glow_color", _c("dusk_glow", "#ff6a3c"))


func _c(key: String, fallback: String) -> Color:
	return Color.from_string(str(data.get(key, fallback)), Color(fallback))


## The clock has moved: `level` is the light (0 night, 1 noon), `hour` the time of day.
func apply(level: float, hour: float) -> void:
	if mat == null:
		return
	light = clampf(level, 0.0, 1.0)
	var peak := float(data.get("dusk_peak", 0.12))
	var reach := float(data.get("dusk_reach", 0.32))
	# Dusk's colour rises from full night to its peak and fades as the day grows.
	dusk = smoothstep(0.0, peak, light) * (1.0 - smoothstep(peak, peak + reach, light))
	var lift := smoothstep(0.0, 0.5, light)
	var top := _c("night_top", "#03050f").lerp(_c("day_top", "#5c85bd"), lift).lerp(_c("dusk_top", "#3a3f78"), dusk)
	var horizon := _c("night_horizon", "#0b1022").lerp(_c("day_horizon", "#c7c2b3"), lift).lerp(_c("dusk_horizon", "#ff8c5a"), dusk)
	mat.set_shader_parameter("top_color", top)
	mat.set_shader_parameter("horizon_color", horizon)
	mat.set_shader_parameter("ground_color", _c("ground", "#5a5a58") * (0.15 + 0.85 * lift))
	mat.set_shader_parameter("glow", dusk * float(data.get("dusk_glow_strength", 0.9)))
	var cloud := _c("night_cloud", "#141a2c").lerp(_c("day_cloud", "#f2f2f0"), lift).lerp(_c("dusk_cloud", "#ff9a78"), dusk)
	mat.set_shader_parameter("cloud_color", cloud)
	mat.set_shader_parameter("clouds", float(data.get("clouds", 0.28)))
	var night := 1.0 - smoothstep(0.0, 0.25, light)
	mat.set_shader_parameter("night", night)
	mat.set_shader_parameter("stars", float(data.get("stars", 1.0)) * night)
	var sun: DirectionalLight3D = main.sun
	var moon: DirectionalLight3D = main.moon
	# The sun's light colour is the clock's (core/daylight.gd, the Mac's curve, warm low down);
	# its disc in the sky takes that colour, warmed further by the dusk's own.
	var sun_colour := (sun.light_color if sun else Color.WHITE).lerp(_c("dusk_sun", "#ffa060"), dusk * 0.5)
	if sun:
		mat.set_shader_parameter("sun_dir", sun.global_transform.basis.z.normalized() if sun.is_inside_tree() else sun.transform.basis.z.normalized())
		mat.set_shader_parameter("sun_color", sun_colour)
		mat.set_shader_parameter("sun_up", 1.0 if sun.visible else 0.0)
	if moon:
		mat.set_shader_parameter("moon_dir", moon.transform.basis.z.normalized())
	# The sky draws its own brightness (its colours above), so the clock's dimming of the
	# background (left as it is: tools/dusk.gd reads the light back from it) is undone here,
	# or it would crush the night and the dusk to black.
	mat.set_shader_parameter("energy_comp", 1.0 / maxf(main.env.background_energy_multiplier, 0.01))
	main.env.fog_light_color = main.env.fog_light_color.lerp(_c("dusk_haze", "#a8705c"), dusk * 0.7)
	# The corner map, toned a little towards the night's blue, so it does not glare on a dark
	# screen ("minimap_night": its tint at full night; white leaves it as by day).
	var map_view = main.get("map_view")
	if map_view and map_view.get("mini") is Control:
		map_view.mini.modulate = Color.WHITE.lerp(_c("minimap_night", "#a3adc8"), night)
	lit_share = _lit_at(hour)
	RenderingServer.global_shader_parameter_set("oc_dark_share", 1.0 - lit_share)


## The share of lit windows that are lit at `hour`, from "windows_lit" (pairs of hour and
## share, read round the clock).
func _lit_at(hour: float) -> float:
	var points: Array = data.get("windows_lit", [])
	if points.is_empty():
		return 1.0
	hour = fposmod(hour, 24.0)
	for i in points.size():
		var a: Array = points[i]
		var b: Array = points[(i + 1) % points.size()]
		var ha := float(a[0])
		var hb := float(b[0]) + (24.0 if i + 1 >= points.size() else 0.0)
		var h := hour + (24.0 if hour < ha else 0.0)
		if h >= ha and h <= hb:
			return lerpf(float(a[1]), float(b[1]), (h - ha) / maxf(hb - ha, 0.001))
	return float(points[0][1])
