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
const BuildingDetail := preload("res://core/building_detail.gd")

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
uniform float sun_disc = 1.0;        // item 335: the hard disc's share under cloud (the script's `glint`); the soft brightness round it stays
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_color : source_color = vec3(0.9, 0.93, 1.0);
uniform float moon_cos = 0.99926;
uniform float night = 0.0;
uniform float stars = 0.0;
uniform float star_density = 0.012;
uniform float clouds = 0.25;
uniform vec3 cloud_color : source_color = vec3(0.95);
uniform float overcast = 0.0;        // 0 clear's own cover, 1 a full grey lid (the weather's cloud past sky.json's, Iteration 287 Part 4)
uniform vec2 drift = vec2(0.0);      // how far the cloud has blown, in the cloud's own units (the wind's, from the weather keeper)
uniform vec3 under_color : source_color = vec3(0.35, 0.37, 0.40);   // the dark underside of a thick cloud
uniform float flash = 0.0;           // lightning: the sky and its clouds lit from inside (core/bolt_look.gd)
uniform vec3 flash_color : source_color = vec3(0.85, 0.88, 1.0);
uniform vec3 flash_dir = vec3(1.0, 0.0, 0.0);   // flat, towards the brightest strike (item 296: the flash is in the sky, round the bolt)
uniform float rainbow = 0.0;         // item 296: a bow opposite the sun, after the rain has stopped (sky.json "rainbow_*")
uniform float flash_aim = 0.0;       // how much the flash keeps to the strike's side of the sky (sky.json "flash_aim")
uniform vec3 fog_color : source_color = vec3(0.7);
uniform float sky_haze = 0.0;        // the weather's air, drawn by the sky itself: whole at the horizon, thinning upward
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

// A hash with no sin in it (Dave Hoskins' "hash without sine"): sin's hash repeats itself along some
// lines of the grid once the numbers grow, which drew straight cuts through the gradient noise below.
float hs(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Gradient noise, -0.5 .. 0.5 or so (item 650): a unit slope at each corner and a quintic fade. Its
// outlines curve where value noise's run straight.
float gnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a0 = hs(i) * 6.2831853;
	float a1 = hs(i + vec2(1.0, 0.0)) * 6.2831853;
	float a2 = hs(i + vec2(0.0, 1.0)) * 6.2831853;
	float a3 = hs(i + vec2(1.0, 1.0)) * 6.2831853;
	float g0 = dot(vec2(cos(a0), sin(a0)), f);
	float g1 = dot(vec2(cos(a1), sin(a1)), f - vec2(1.0, 0.0));
	float g2 = dot(vec2(cos(a2), sin(a2)), f - vec2(0.0, 1.0));
	float g3 = dot(vec2(cos(a3), sin(a3)), f - vec2(1.0, 1.0));
	return mix(mix(g0, g1, u.x), mix(g2, g3, u.x), u.y);
}

// Five octaves, each turned against the last, so no cell's edge lines up (the lumps under a lid).
float fbm(vec2 p) {
	float total = 0.0;
	float amp = 0.5;
	mat2 turn = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));
	for (int i = 0; i < 5; i++) {
		total += amp * noise(p);
		p = turn * p * 2.03 + vec2(1.7, 9.2);
		amp *= 0.5;
	}
	return total;
}

void sky() {
	vec3 d = EYEDIR;
	float up = d.y;
	vec3 col;
	if (up >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(up, 0.0, 1.0), 0.55));
	} else {
		col = mix(horizon_color, ground_color, clamp((-up - 0.06) * 4.0, 0.0, 1.0));     // (the haze's colour down to where the far land ends)
	}
	// Dusk and dawn: a warm band low round the whole sky, strongest towards the sun.
	float toward = max(dot(normalize(vec3(d.x, 0.0, d.z) + vec3(0.0001)), normalize(vec3(sun_dir.x, 0.0, sun_dir.z) + vec3(0.0001))), 0.0);
	float band = exp(-abs(up) * 5.0);
	col += glow_color * glow * band * (0.25 + 0.75 * pow(toward, 3.0));
	if (!AT_CUBEMAP_PASS) {
		// The sun's disc, while it is up.
		float sd = dot(d, sun_dir);
		float veil = 1.0 - overcast;
		col += sun_color * smoothstep(0.99965, 0.99975, sd) * 3.0 * sun_up * veil * sun_disc;
		col += sun_color * pow(max(sd, 0.0), 600.0) * 0.6 * sun_up * (0.2 + 0.8 * veil);
		// The moon, and a faint halo round it.
		float md = dot(d, moon_dir);
		col = mix(col, moon_color * 1.3, smoothstep(moon_cos, moon_cos + 0.00006, md) * night * (1.0 - overcast));
		col += moon_color * pow(max(md, 0.0), 400.0) * 0.18 * night * (1.0 - overcast * 0.7);
		// A rainbow: a band about 42 degrees round the point opposite the sun, red outside, violet in.
		if (rainbow > 0.0 && up > 0.0) {
			float deg = degrees(acos(clamp(dot(d, -sun_dir), -1.0, 1.0)));
			float t = (deg - 40.4) / 2.2;                      // 0 violet, 1 red
			float band = smoothstep(0.0, 0.2, t) * (1.0 - smoothstep(0.8, 1.0, t));
			vec3 hue = clamp(abs(fract(vec3(0.0, 0.67, 0.33) + (1.0 - t) * 0.8) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
			col += hue * band * rainbow * smoothstep(0.0, 0.08, up);
		}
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
	// A layer of cloud: thin and still on a clear day; under the weather it thickens to a lid,
	// its underside darkening in lumps, and drifts with the wind.
	float c = 0.0;
	if (up > -0.05 && clouds > 0.0) {
		// (Item 269: the layer was squeezed hard towards the horizon, d.xz / (up + 0.12), so low
		// down its lumps drew as torn slivers and flat hard-edged discs, seen most from the air at
		// dusk. Squeezed less, softer and fainter low down, the layer thins into the haze instead.)
		vec2 uv = d.xz / (max(up, 0.0) + 0.3) * 1.6 + drift;
		// (Item 650: the layer was three octaves of value noise. Value noise's outlines run straight
		// inside every cell, and a clear day's thin cover keeps only its peaks, so it drew jagged,
		// straight-edged scraps, a Z of cloud; turning the octaves only pointed the straight runs
		// different ways. Now the same three octaves of gradient noise, each turned against the last,
		// whose outlines curve. Its share of sky under cloud matches the old layer's at a cover of
		// 0.45 to 0.8 and is a little more at clear's 0.28 (0.68 % of the sky, was 0.52 %), measured
		// on 300,000 samples.)
		float n = 0.5 + gnoise(uv) * 0.55 + gnoise(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * uv * 2.7 + 3.1 + drift * 0.6) * 0.3
			+ gnoise(mat2(vec2(0.28, 0.96), vec2(-0.96, 0.28)) * uv * 6.3 + 7.7 - drift * 0.4) * 0.15;
		float low = 1.0 - smoothstep(0.0, 0.3, up);
		float soft = 0.3 + 0.25 * overcast + 0.3 * low;
		c = smoothstep(1.0 - clouds, 1.0 - clouds + soft, n);
		c = mix(c * smoothstep(0.02, 0.3, up), max(c, overcast * 0.92), overcast * smoothstep(-0.05, 0.05, up));
		float lump = 0.0;
		if (overcast > 0.0) {
			vec2 q = uv * 1.8 + drift * 1.3;
			q += vec2(fbm(q * 0.6 + 4.3), fbm(q * 0.6 + 11.9)) * 1.6;     // warped, so no cell's straight edge shows
			lump = smoothstep(0.25, 0.8, fbm(q));
		}
		vec3 cc = mix(cloud_color, under_color, overcast * lump * 0.7);
		col = mix(col, cc, c * mix(0.8, 1.0, overcast));
	}
	// The weather's air at the horizon: whole there (so what the fog hides meets a sky of its colour), thinning upward.
	col = mix(col, fog_color, sky_haze * mix(1.0, exp(-max(up, 0.0) * 5.0), 0.85));
	// Lightning: the whole sky lit for a moment, the cloud most of all.
	// (Item 296: lit round the strike's bearing most, as sheet lightning in the cloud over it, and low
	// over the horizon there; the far side of the sky only a little.)
	float side = max(dot(normalize(vec3(d.x, 0.0, d.z) + vec3(0.0001)), flash_dir), 0.0);
	float aimed = mix(1.0, 0.12 + 0.88 * pow(side, 3.0) * (1.0 + 1.5 * exp(-max(up, 0.0) * 4.0)), flash_aim);
	col += flash_color * flash * (0.15 + 0.75 * c) * aimed * (up > 0.0 ? 1.0 : 0.3);
	COLOR = col * energy_comp;
}
"""

var main: Node
var mat: ShaderMaterial
var data: Dictionary = {}
var light := 1.0         # the light level last applied
var dusk := 0.0          # how much of a dusk or dawn's colour was in it (0..1)
var lit_share := 1.0     # the share of the lit windows that are lit at this hour
## Under the weather (Ada's design, Iteration 287, Parts 4 and 5; the PC's look, Windows 110): read
## from the weather keeper's eased `seen` and its `record` each time the light is applied.
var overcast := 0.0      # 0 clear's own cloud, 1 a full lid: the sky goes grey, the dusk loses its colour
var murk := 0.0          # how much the weather's own air holds (0 none, 1 thick fog): the haze takes the fog's colour by the hour
var wind := 0.0          # the record's wind: how fast the cloud drifts
var drift := Vector2.ZERO
var flash := 0.0         # set by core/bolt_look.gd while a bolt lights the sky
var flash_dir := Vector3.RIGHT   # ...and the flat direction from the eye to that bolt
var _flash_dir_was := Vector3.ZERO
## The rainbow (item 296): when the weather's rain falls away after a shower ("rainbow_after", the rain it
## must have reached), a bow shows opposite the sun for "rainbow_secs", while the sun is up and lower than
## the bow's 42 degrees, and fades with the cloud left over. 0 to 1, eased.
var rainbow := 0.0
var _rain_most := 0.0          # the most rain seen since it last stopped
var _bow_left := 0.0           # seconds of rainbow still to come
var _rainbow_was := -1.0
var _flash_was := 0.0
const HeatShimmer := preload("res://core/heat_shimmer.gd")
const Batch := preload("res://core/batch.gd")
var shimmer: MeshInstance3D       # core/heat_shimmer.gd (item 296): the far air wavering on a hot clear afternoon
var _hour := 12.0
## The sun's glint under cloud (item 335, walaby, 2026-12-08: "the clouds cover the sky but there's a sun
## reflecting in the puddle"). The sun's light keeps the weather's `sun` share of its strength (core/main.gd's
## apply_light), but a puddle is near a mirror (looks/wet.json's roughness), and a mirror's highlight of even
## a tenth of the sun clips to a hard white disc. So its specular goes with the cover: whole up to sky.json's
## "sun_glint_cloud" [from, to] of `overcast`, none past it. The sky's soft light and the lamps are left in the
## puddle; after the rain, as the lid lifts, the glint comes back with the low sun (the rainbow's light).
var glint := 1.0                   # the share of the sun's specular left, 0 to 1
var _sun_specular := -1.0          # the sun's own specular, read once
static var glint_break := false    # tools/sun_glint.gd's break: the specular whole under any cloud, as before item 335


func setup(main_node: Node) -> void:
	main = main_node
	name = "NightLook"
	for id in Mods.data("looks"):          # (in mod order: a later mod's keys win)
		if str(id).get_slice(":", 1) == "sky":
			data.merge(Mods.data("looks")[id], true)
	Look.global_number("oc_dark_share")
	BuildingDetail.set_night(data)       # the lamps behind lit windows, the shops' glow (P96)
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
	var thin: Dictionary = data.get("thin_parts", {})
	Batch.set_thin(float(thin.get("radius", 0.2)), float(thin.get("pixels", 0.0)))      # (item 296: poles that do not crawl)
	shimmer = HeatShimmer.new()
	shimmer.setup(data.get("shimmer", {}))
	main.add_child.call_deferred(shimmer)


func _c(key: String, fallback: String) -> Color:
	return Color.from_string(str(data.get(key, fallback)), Color(fallback))


## The clock has moved: `level` is the light (0 night, 1 noon), `hour` the time of day.
func apply(level: float, hour: float) -> void:
	if mat == null:
		return
	light = clampf(level, 0.0, 1.0)
	_hour = fposmod(hour, 24.0)
	var keeper: Node = main.get("weather_keeper") if main else null
	var seen: Dictionary = keeper.seen if keeper else {}
	var rec: Dictionary = keeper.record if keeper else {}
	var clear_cloud := float(data.get("clouds", 0.28))
	var cover := float(seen.get("cloud", clear_cloud))
	var dim := float(seen.get("light", 1.0))          # the share of the day's light the weather leaves
	overcast = clampf((cover - clear_cloud) / maxf(1.0 - clear_cloud, 0.001), 0.0, 1.0) if cover > clear_cloud else 0.0
	var sight := float(seen.get("sight", 0.0))
	murk = _murk(sight)
	wind = float(rec.get("wind", 0.0))
	var peak := float(data.get("dusk_peak", 0.12))
	var reach := float(data.get("dusk_reach", 0.32))
	# Dusk's colour rises from full night to its peak and fades as the day grows.
	var clear_dusk := smoothstep(0.0, peak, light) * (1.0 - smoothstep(peak, peak + reach, light))
	dusk = clear_dusk * (1.0 - float(data.get("dusk_under_cloud", 0.85)) * overcast)     # a dusk with little colour under a lid
	var lift := smoothstep(0.0, 0.5, light)
	var top := _c("night_top", "#03050f").lerp(_c("day_top", "#5c85bd"), lift).lerp(_c("dusk_top", "#3a3f78"), dusk)
	var horizon := _c("night_horizon", "#0b1022").lerp(_c("day_horizon", "#c7c2b3"), lift).lerp(_c("dusk_horizon", "#ff8c5a"), dusk)
	if overcast > 0.0:          # grey for blue: the lid's own colour, as dark as the weather leaves the day
		var glum := lift * (0.35 + 0.65 * dim)
		var grey_top := _c("night_top", "#03050f").lerp(_c("overcast_top", "#8a9097"), glum)
		var grey_horizon := _c("night_horizon", "#0b1022").lerp(_c("overcast_horizon", "#a9adb0"), glum)
		top = top.lerp(grey_top, overcast * 0.95)
		horizon = horizon.lerp(grey_horizon, overcast * 0.9)
	mat.set_shader_parameter("top_color", top)
	mat.set_shader_parameter("horizon_color", horizon)
	mat.set_shader_parameter("ground_color", _c("ground", "#5a5a58") * (0.15 + 0.85 * lift))
	mat.set_shader_parameter("glow", dusk * float(data.get("dusk_glow_strength", 0.9)))
	var cloud := _c("night_cloud", "#141a2c").lerp(_c("day_cloud", "#f2f2f0"), lift).lerp(_c("dusk_cloud", "#ff9a78"), dusk)
	if overcast > 0.0:
		cloud = cloud.lerp(_c("night_cloud", "#141a2c").lerp(_c("overcast_cloud", "#b4b8bc"), lift * (0.35 + 0.65 * dim)), overcast)
	mat.set_shader_parameter("cloud_color", cloud)
	mat.set_shader_parameter("under_color", _c("night_cloud", "#141a2c").lerp(_c("storm_under", "#4a4f57"), lift * (0.3 + 0.7 * dim)))
	mat.set_shader_parameter("overcast", overcast)
	mat.set_shader_parameter("clouds", cover)
	mat.set_shader_parameter("flash_color", _c("flash", "#d8e0ff"))
	mat.set_shader_parameter("flash_aim", 0.0 if bolt_break else float(data.get("flash_aim", 0.85)))
	var night := 1.0 - smoothstep(0.0, 0.25, light)
	mat.set_shader_parameter("night", night)
	mat.set_shader_parameter("stars", float(data.get("stars", 1.0)) * night * (1.0 - overcast))
	var sun: DirectionalLight3D = main.sun
	var moon: DirectionalLight3D = main.moon
	# The sun's light colour is the clock's (core/daylight.gd, the Mac's curve, warm low down);
	# its disc in the sky takes that colour, warmed further by the dusk's own.
	var sun_colour := (sun.light_color if sun else Color.WHITE).lerp(_c("dusk_sun", "#ffa060"), dusk * 0.5)
	var band = data.get("sun_glint_cloud", [0.35, 0.8])
	var g_from := float(band[0]) if band is Array and band.size() == 2 else 0.35
	var g_to := float(band[1]) if band is Array and band.size() == 2 else 0.8
	glint = 1.0 if glint_break else 1.0 - smoothstep(g_from, maxf(g_to, g_from + 0.001), overcast)
	if sun:
		if _sun_specular < 0.0:
			_sun_specular = sun.light_specular
		sun.light_specular = _sun_specular * glint
		mat.set_shader_parameter("sun_disc", glint)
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
	# The dusk sky lights the ground too (P64, Windows 125): without it the ground under an orange
	# sky at 06:00 and 19:00 was near black. A fill towards "dusk_ambient" by the dusk's colour (so
	# nothing at noon or at night, and little under a lid), "dusk_ambient_strength" at its peak.
	main.env.ambient_light_color = main.env.ambient_light_color.lerp(_c("dusk_ambient", "#7a6470"), dusk * float(data.get("dusk_ambient_strength", 0.5)))
	if murk > 0.0:              # the fog's colour by the hour: pale by day, a muted rose at dawn and dusk, lamp-lit brown-grey at night
		var fog := _c("fog_night", "#2b2a2c").lerp(_c("fog_day", "#b9bdc1"), lift).lerp(_c("fog_dusk", "#b39a90"), clear_dusk * 0.8)
		fog = fog * (0.45 + 0.55 * dim)
		fog.a = 1.0
		main.env.fog_light_color = main.env.fog_light_color.lerp(fog, murk)
	# Under rain and storm the haze leaves the sky overhead partly to the sky (the cloud shows), and
	# the sky shades itself into the fog at the horizon; thick fog takes the sky whole, as before.
	var sky_share := lerpf(float(data.get("sky_fog_overhead", 0.45)), 1.0, smoothstep(0.8, 1.0, murk))
	var haze_node: Node = main.get("haze")
	if haze_node:
		haze_node.sky_share = sky_share
		haze_node.murk = murk
	_base_fog = main.env.fog_light_color
	_lift = lift
	mat.set_shader_parameter("sky_haze", murk * (1.0 - sky_share))
	_air_apply()
	# The corner map, toned a little towards the night's blue, so it does not glare on a dark
	# screen ("minimap_night": its tint at full night; white leaves it as by day).
	var map_view = main.get("map_view")
	if map_view and map_view.get("mini") is Control:
		map_view.mini.modulate = Color.WHITE.lerp(_c("minimap_night", "#a3adc8"), night)
	lit_share = _lit_at(hour)
	RenderingServer.global_shader_parameter_set("oc_dark_share", 1.0 - lit_share)


## The weather's grade (item 296: an overcast day was only more cloud, its colours as bright as a
## clear one's). Under a lid the colours go dull and the light flat: saturation and contrast go to
## sky.json's "overcast_saturation" and "overcast_contrast" as the cover comes on, and further, to
## "fog_saturation" and "fog_contrast", as the fog's murk does (the air between you and everything is
## pale, so far and near alike lose their colour). Clear, with neither, leaves the picture untouched
## and the adjustment off (W6). grade_seen holds what was set, for tools/look_lessons.gd (L2).
var grade_seen := Vector2(1.0, 1.0)      # (saturation, contrast) as last set
static var bolt_break := false           # tools/look_lessons.gd's break: lightning as before item 296 (the whole sky alike, the ground jumping)
static var grade_break := false          # tools/look_lessons.gd's break: no grade

func _grade(env: Environment) -> void:
	var sat := 1.0
	var con := 1.0
	if not grade_break:
		sat = lerpf(1.0, float(data.get("overcast_saturation", 0.72)), overcast)
		con = lerpf(1.0, float(data.get("overcast_contrast", 0.9)), overcast)
		sat *= lerpf(1.0, float(data.get("fog_saturation", 0.6)), murk)
		con *= lerpf(1.0, float(data.get("fog_contrast", 0.85)), murk)
	grade_seen = Vector2(sat, con)
	sat *= air_now.x
	var on := absf(sat - 1.0) > 0.001 or absf(con - 1.0) > 0.001
	env.adjustment_enabled = on
	if on:
		env.adjustment_saturation = sat
		env.adjustment_contrast = con
		env.adjustment_brightness = 1.0


## The air by place (item 296: so the city, the towns and the fields do not all look alike). Where the
## eye is, its district's "air" (or, with none, sky.json's "air_by_era" for the district's "era"; on a square the map
## builds on but in no district, "air_built", the city's; out in open country, "air_open") gives {"haze": colour, "share": how far the haze goes to it by day,
## "saturation": the picture's, a multiplier}. Looked up every AIR_EVERY seconds, eased over
## sky.json's "air_ease" seconds, so crossing into a town is a slow change, not a cut. By night the haze's
## share falls with the light (the night's own haze stays), and fog takes it back (the fog is its own
## colour). A look on each machine for its own eye: nothing is sent.
const AIR_EVERY := 0.5
var air_aim := Vector3(1.0, 0.0, 0.0)   # (saturation, share, unused) wanted here
var air_haze := Color(0.78, 0.76, 0.70)  # the haze colour wanted here
var air_now := Vector3(1.0, 0.0, 0.0)   # what is drawn, eased towards air_aim
var air_haze_now := Color(0.78, 0.76, 0.70)
var air_where := "?"                     # the district last looked up ("" for none), for the check
var _air_since := 0.0
var _base_fog := Color(0.78, 0.76, 0.70) # the haze's colour as apply() left it, before the place's
var _lift := 1.0

static var air_break := false           # tools/look_lessons.gd's break: every place the same air

func _air_for(id: String) -> Dictionary:
	if air_break:
		return {}
	var d = main.city.districts if main and main.get("city") and main.city.get("districts") else null
	if id == "#built":
		return data.get("air_built", {})
	if id == "" or d == null:
		return data.get("air_open", {})
	var def: Dictionary = d.defs.get(id, {})
	if def.has("air"):
		return def["air"]
	return (data.get("air_by_era", {}) as Dictionary).get(str(def.get("era", "")), {})


func _air_look(delta: float) -> void:
	_air_since += delta
	if _air_since >= AIR_EVERY:
		_air_since = 0.0
		var keeper: Node = main.get("weather_keeper") if main else null
		var e = keeper.eye() if keeper else null          # (the camera's place, or with no window the player's)
		var d = main.city.districts if main and main.get("city") and main.city.get("districts") else null
		if e is Vector2 and d:
			var at := Vector3(e.x, 0.0, e.y)
			var id: String = d.at(at)
			if id == "" and main.city.get("cells") is Dictionary and main.city.cells.has(main.city.cell_of(at)):
				id = "#built"            # a square the map builds on, in no district: the city
			if id != air_where:
				air_where = id
				var a: Dictionary = _air_for(id)
				air_aim = Vector3(float(a.get("saturation", 1.0)), float(a.get("share", 0.0)), 0.0)
				air_haze = Color.from_string(str(a.get("haze", "#c7c2b3")), Color(0.78, 0.76, 0.70))
	if air_now.is_equal_approx(air_aim) and air_haze_now.is_equal_approx(air_haze):
		return
	var k := 1.0 - exp(-delta * 3.0 / maxf(float(data.get("air_ease", 4.0)), 0.01))
	air_now = air_now.lerp(air_aim, k)
	air_haze_now = air_haze_now.lerp(air_haze, k)
	if (air_now - air_aim).length() < 0.002:
		air_now = air_aim
		air_haze_now = air_haze
	_air_apply()


func _air_apply() -> void:
	if main == null or main.env == null:
		return
	var share := air_now.y * smoothstep(0.0, 0.5, _lift) * (1.0 - murk)
	var fog := _base_fog.lerp(air_haze_now * (0.45 + 0.55 * _lift), share)
	fog.a = 1.0
	main.env.fog_light_color = fog
	if mat:
		mat.set_shader_parameter("fog_color", fog)
	_grade(main.env)


## How much the weather's own air holds at a sight of `sight` metres: 0 at "fog_thin_at" (or
## no sight of its own), 1 at "fog_thick_at" (fog's 140 m) or nearer.
func _murk(sight: float) -> float:
	if sight <= 0.0:
		return 0.0
	var thin := float(data.get("fog_thin_at", 800.0))
	var thick := float(data.get("fog_thick_at", 140.0))
	return clampf((thin - sight) / maxf(thin - thick, 1.0), 0.0, 1.0)


## The cloud drifts with the record's wind, a little every frame (only while there is wind:
## clear's 0 leaves the sky as still as it always was).
func _process(delta: float) -> void:
	if mat == null:
		return
	_air_look(delta)
	if wind > 0.0:
		drift += Vector2(0.8, 0.45) * wind * float(data.get("cloud_drift", 0.05)) * delta
		drift = Vector2(fposmod(drift.x, 256.0), fposmod(drift.y, 256.0))     # (kept small for the shader's sums; one step back every half hour or so of wind)
		mat.set_shader_parameter("drift", drift)
	if flash != _flash_was:
		_flash_was = flash
		mat.set_shader_parameter("flash", flash)
	_rainbow(delta)
	_shimmer(delta)
	if flash > 0.0 and flash_dir != _flash_dir_was:
		_flash_dir_was = flash_dir
		mat.set_shader_parameter("flash_dir", flash_dir)


## The rainbow's share now (see `rainbow`).
func _rainbow(delta: float) -> void:
	var keeper: Node = main.get("weather_keeper") if main else null
	var rain_now := float((keeper.record if keeper else {}).get("rain", 0.0))
	var want := 0.0
	if rain_now > 0.02:
		_rain_most = maxf(_rain_most, rain_now)
		_bow_left = 0.0
	elif _rain_most >= float(data.get("rainbow_after", 0.15)):
		_rain_most = 0.0
		_bow_left = float(data.get("rainbow_secs", 150.0))
	if _bow_left > 0.0:
		_bow_left -= delta
		var sun: DirectionalLight3D = main.sun if main else null
		var up := 0.0
		if sun and sun.visible:
			up = rad_to_deg(asin(clampf((sun.global_transform.basis.z if sun.is_inside_tree() else sun.transform.basis.z).normalized().y, -1.0, 1.0)))
		var low := smoothstep(0.0, 4.0, up) * (1.0 - smoothstep(34.0, 42.0, up))
		var ends := smoothstep(0.0, 20.0, _bow_left)
		want = float(data.get("rainbow_strength", 0.22)) * low * ends * (1.0 - 0.8 * overcast) * (1.0 - murk)
	rainbow = move_toward(rainbow, want, delta / 6.0)
	if absf(rainbow - _rainbow_was) > 0.002 or (rainbow == 0.0 and _rainbow_was != 0.0):
		_rainbow_was = rainbow
		mat.set_shader_parameter("rainbow", rainbow)


## The heat shimmer's strength now (core/heat_shimmer.gd).
func _shimmer(delta: float) -> void:
	if shimmer == null:
		return
	var keeper: Node = main.get("weather_keeper") if main else null
	var rain_now := float((keeper.record if keeper else {}).get("rain", 0.0))
	shimmer.tick(HeatShimmer.wanted(data.get("shimmer", {}), _hour, sun_height(), overcast, murk, rain_now), delta)


## The sun's height above the horizon, in degrees (below 0 when it is down or hidden).
func sun_height() -> float:
	var sun: DirectionalLight3D = main.sun if main else null
	if sun == null or not sun.visible:
		return -90.0
	return rad_to_deg(asin(clampf((sun.global_transform.basis.z if sun.is_inside_tree() else sun.transform.basis.z).normalized().y, -1.0, 1.0)))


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
