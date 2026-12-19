extends Node3D
## The rain round the camera (DEVLOG Iteration 287, Part 1 W10, Part 5; Windows 100).
##
## One node, put anywhere in the scene by the weather's keeper, which sets three numbers on it
## every frame (or when they change), all of them the weather record's:
##     rain   how hard it falls, 0 to 1 (0: nothing is drawn and nothing is emitted)
##     wind   0 to 1: the streaks slant by it, from the data's "wind_from_degrees"
##     open   0 underground (or in R1b's explicit cover test), 1 above ground where the roofs'
##            height field blocks interiors and overhangs without killing outdoor rain in view
## What is drawn is eased over a second and a half (W5: only what is seen may be eased), unless
## pre-settled on world entry by the keeper.
##
## What it draws:
##   - streaks: camera-facing, velocity-aligned anti-aliased GPU ribbons falling in a box round
##     the camera, slanted by the wind, with a matched one-shot volume burst (_cut_fill) fired on
##     camera cuts so cutting between cameras or tour views never drops an empty curtain from above;
##   - sheets: two concentric world-space rain-veil cylinders (26 m and 46 m) fading streaks into
##     the distant weather haze with zero camera-cut discontinuity;
##   - splashes: a sub-emitter throwing low, lit expanding impact crowns where streaks hit roofs or
##     pavement ("road_splash");
##   - beads on cars (item 296): the nearest open-air cars in the rain carry fine lit metal-bounce
##     crowns across their bonnet and roof ("car_splash").
##
## Every number and colour is data: mods/base/looks/rain.json. tools/weather_look.gd checks it.

const Weather := preload("res://core/weather.gd")

var rain := 0.0
var wind := 0.0
var open := 1.0

var data: Dictionary = {}
var streaks: GPUParticles3D
var splashes: GPUParticles3D
var field: GPUParticlesCollisionHeightField3D
var shown := 0.0                   # the rain drawn now, eased towards rain x open
var _cut_fill: GPUParticles3D
var _sheets: MeshInstance3D
var _streak_mat: ShaderMaterial
var _sheet_mat: ShaderMaterial
var _last_eye := Vector3.INF
var _last_cam: Camera3D = null
var _eye_velocity := Vector3.ZERO
var _filled := false
var beads: Array = []              # [GPUParticles3D, the vehicle it rides on or null], "car_splash_cars" of them
var _bead_at := 0.0                # seconds since the cars were last shared out
static var beads_break := false    # tests only (--looklessons-break=rain): no beads on cars, the road's splash everywhere

## Lit, not unshaded (P81 / F2): single velocity-aligned ribbon facing the camera around its 3D fall
## axis, clamped to a minimum screen-space pixel width with proportional alpha fade so distant streaks
## never shimmer into sub-pixel needles. Daytime emission dims naturally under dark storm cloud cover
## (oc_night rises when overcast light drops), while lamps and headlights light ALBEDO and BACKLIGHT.
const STREAK_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled, diffuse_lambert_wrap;
global uniform float oc_night;
uniform vec4 day_color : source_color = vec4(0.78, 0.82, 0.85, 1.0);
uniform vec4 night_color : source_color = vec4(0.18, 0.20, 0.25, 1.0);
uniform vec4 lit_color : source_color = vec4(0.81, 0.85, 0.89, 1.0);
uniform float alpha = 0.28;
uniform float rain_strength = 0.7;
uniform float base_half_width = 0.008;
varying float tip;
varying float edge;
varying float dist;
varying float px_fade;
void vertex() {
	tip = UV.y;
	edge = UV.x;
	vec3 world_pos = MODEL_MATRIX[3].xyz;
	vec3 axis_y = MODEL_MATRIX[1].xyz;
	float p_scale = max(length(axis_y), 0.001);
	vec3 dir_y = axis_y / p_scale;
	vec3 eye_pos = INV_VIEW_MATRIX[3].xyz;
	vec3 to_eye = eye_pos - world_pos;
	dist = length(to_eye);
	vec3 view_dir = dist > 0.001 ? to_eye / dist : vec3(0.0, 0.0, 1.0);
	vec3 side = cross(view_dir, dir_y);
	float side_len = length(side);
	side = side_len > 0.001 ? side / side_len : normalize(INV_VIEW_MATRIX[0].xyz);
	vec3 face_n = normalize(cross(dir_y, side));
	float want_hw = max(base_half_width * mix(0.85, 1.15, clamp(p_scale, 0.5, 1.6)), 0.001);
	float min_hw = dist * 0.00095;
	float actual_hw = max(want_hw, min_hw);
	px_fade = clamp(want_hw / actual_hw, 0.22, 1.0);
	float w_scale = actual_hw / max(base_half_width, 0.0001);
	float len_scale = p_scale * mix(0.62, 1.18, clamp(rain_strength, 0.0, 1.0));
	mat4 world_mat = mat4(
		vec4(side * w_scale, 0.0),
		vec4(dir_y * len_scale, 0.0),
		vec4(face_n, 0.0),
		vec4(world_pos, 1.0)
	);
	MODELVIEW_MATRIX = VIEW_MATRIX * world_mat;
}
void fragment() {
	float n = clamp(oc_night, 0.0, 1.0);
	float sky_share = 1.0 - n;
	float night_mix = smoothstep(0.48, 0.92, n);
	EMISSION = mix(day_color.rgb * mix(0.46, 0.92, sky_share), night_color.rgb, night_mix);
	float lamp_take = smoothstep(0.32, 0.88, n);
	ALBEDO = lit_color.rgb * lamp_take;
	NORMAL = vec3(0.0, 0.0, 1.0);
	BACKLIGHT = vec3(lamp_take * 0.9);
	float across = 1.0 - abs(edge * 2.0 - 1.0);
	across = smoothstep(0.0, 0.82, across);
	float along = smoothstep(0.0, 0.72, tip) * (1.0 - 0.22 * smoothstep(0.88, 1.0, tip));
	float near_fade = smoothstep(0.7, 2.4, dist);
	float far_fade = 1.0 - smoothstep(17.0, 26.0, dist);
	float strength_fade = mix(0.68, 1.08, clamp(rain_strength, 0.0, 1.0));
	ALPHA = alpha * strength_fade * px_fade * across * along * near_fade * far_fade * COLOR.a;
}
"""

## Lit expanding splash crown rather than an unshaded solid circle, so pavement and car-hood
## impacts sit naturally in storm gloom and catch headlamps and street lights at night.
const SPLASH_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled, diffuse_lambert_wrap;
global uniform float oc_night;
uniform vec4 day_color : source_color = vec4(0.78, 0.82, 0.85, 1.0);
uniform vec4 night_color : source_color = vec4(0.18, 0.20, 0.25, 1.0);
uniform vec4 lit_color : source_color = vec4(0.81, 0.85, 0.89, 1.0);
uniform float alpha = 0.28;
varying float dist;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	dist = length(MODELVIEW_MATRIX[3].xyz);
}
void fragment() {
	vec2 p = (UV - vec2(0.5)) * 2.0;
	vec2 q = vec2(p.x, p.y * 1.45 + 0.14);
	float r = length(q);
	float age = clamp(1.0 - COLOR.a, 0.0, 1.0);
	float ring_r = mix(0.26, 0.90, age);
	float ring = 1.0 - smoothstep(0.0, 0.28, abs(r - ring_r));
	float crown = 0.62 + 0.38 * cos(atan(q.y, q.x) * 5.0 + age * 3.5);
	float rim_mask = smoothstep(-0.6, 0.28, -p.y + 0.35);
	float shape = ring * crown * rim_mask;
	float n = clamp(oc_night, 0.0, 1.0);
	float sky_share = 1.0 - n;
	EMISSION = mix(day_color.rgb * mix(0.44, 0.88, sky_share), night_color.rgb * 0.55, smoothstep(0.48, 0.92, n));
	float lamp_take = smoothstep(0.32, 0.88, n);
	ALBEDO = lit_color.rgb * lamp_take;
	NORMAL = vec3(0.0, 0.0, 1.0);
	BACKLIGHT = vec3(lamp_take * 0.85);
	float dist_fade = 1.0 - smoothstep(11.0, 22.0, dist);
	ALPHA = alpha * 1.25 * shape * COLOR.a * dist_fade;
}
"""

## Distant world-space rain sheets bridging the 22 m streak box out to the weather haze. Sampled
## strictly in world coordinates so camera rotation, driving, and instant camera cuts never jump.
const SHEET_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled, diffuse_lambert_wrap;
global uniform float oc_night;
uniform vec4 day_color : source_color = vec4(0.76, 0.80, 0.84, 1.0);
uniform vec4 night_color : source_color = vec4(0.14, 0.16, 0.20, 1.0);
uniform vec4 lit_color : source_color = vec4(0.80, 0.84, 0.88, 1.0);
uniform float sheet_alpha = 0.10;
uniform float sheet_strength = 0.0;
uniform float fall_rate = 18.5;
uniform vec2 wind_blow = vec2(0.0, 0.0);
varying vec3 wpos;
varying float local_y;
varying float shell_share;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	local_y = VERTEX.y;
	shell_share = COLOR.r;
}
float h21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = h21(i);
	float b = h21(i + vec2(1.0, 0.0));
	float c = h21(i + vec2(0.0, 1.0));
	float d = h21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
void fragment() {
	float fall_t = TIME * fall_rate;
	float rise = wpos.y + fall_t;
	vec2 drift = wpos.xz - wind_blow * (wpos.y / max(fall_rate, 1.0));
	float curtain_a = vnoise(vec2(drift.x * 0.16 + drift.y * 0.11, rise * 0.045));
	float curtain_b = vnoise(vec2(drift.x * 0.42 - drift.y * 0.37, rise * 0.11 + 17.3));
	float fine = vnoise(vec2((drift.x + drift.y) * 1.35, rise * 0.28));
	float veil = smoothstep(0.32, 0.88, curtain_a * 0.52 + curtain_b * 0.33 + fine * 0.15);
	float y_fade = smoothstep(-10.0, -1.5, local_y) * (1.0 - smoothstep(8.0, 22.0, local_y));
	float n = clamp(oc_night, 0.0, 1.0);
	float sky_share = 1.0 - n;
	EMISSION = mix(day_color.rgb * mix(0.42, 0.86, sky_share), night_color.rgb * 0.45, smoothstep(0.48, 0.92, n));
	float lamp_take = smoothstep(0.35, 0.90, n);
	ALBEDO = lit_color.rgb * lamp_take;
	NORMAL = vec3(0.0, 0.0, 1.0);
	BACKLIGHT = vec3(lamp_take * 0.75);
	ALPHA = sheet_alpha * sheet_strength * shell_share * veil * y_fade;
}
"""


func _ready() -> void:
	name = "Rain"
	var looks: Dictionary = Mods.data("looks")
	for id in looks:
		if str(id).get_slice(":", 1) == "rain":
			data.merge(looks[id], true)
	_build()


func _n(key: String, fallback: float) -> float:
	return float(data.get(key, fallback))


func _c(key: String, fallback: String) -> Color:
	return Color.from_string(str(data.get(key, fallback)), Color(fallback))


func _build() -> void:
	var radius: float = _n("radius", 25.0)
	var height: float = _n("height", 16.0)
	var fall: float = _n("fall_speed", 18.5)
	var width: float = _n("width", 0.016)
	var length: float = _n("length", 0.72)
	var colours: Dictionary = {"day_color": _c("day", "#c6d0da"), "night_color": _c("night", "#2d343f"), "alpha": _n("alpha", 0.28)}
	var lit: Color = _c("lamp_lit", "#ced8e2")

	splashes = GPUParticles3D.new()
	splashes.name = "Splashes"
	splashes.amount = int(_n("streaks", 12000) / 6.0)
	splashes.lifetime = _n("splash_life", 0.17)
	splashes.emitting = false                      # (a sub-emitter: it emits where a streak lands)
	splashes.local_coords = false
	splashes.visibility_aabb = AABB(Vector3(-radius - 4, -40, -radius - 4), Vector3(2 * radius + 8, height + 60, 2 * radius + 8))
	var road: Dictionary = data.get("road_splash", {}) if data.get("road_splash") is Dictionary else {}
	var sp := ParticleProcessMaterial.new()
	sp.direction = Vector3.UP
	sp.spread = float(road.get("spread", 72.0))
	sp.initial_velocity_min = float(road.get("speed_min", 0.16))
	sp.initial_velocity_max = float(road.get("speed_max", 0.36))
	sp.gravity = Vector3(0, -9.8, 0)
	sp.scale_min = 0.7
	sp.scale_max = 1.35
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	sp.color_ramp = ramp
	splashes.process_material = sp
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * _n("splash_size", 0.085)
	var splash_mat := ShaderMaterial.new()
	splash_mat.shader = _shader(SPLASH_SHADER)
	for k in colours:
		splash_mat.set_shader_parameter(k, colours[k])
	splash_mat.set_shader_parameter("lit_color", lit)
	quad.material = splash_mat
	splashes.draw_pass_1 = quad
	add_child(splashes)

	_streak_mat = ShaderMaterial.new()
	_streak_mat.shader = _shader(STREAK_SHADER)
	for k in colours:
		_streak_mat.set_shader_parameter(k, colours[k])
	_streak_mat.set_shader_parameter("lit_color", lit)
	_streak_mat.set_shader_parameter("base_half_width", width * 0.5)
	var streak_mesh: ArrayMesh = _streak_mesh(length, width, _streak_mat)

	var total_span: float = height + 22.0
	streaks = GPUParticles3D.new()
	streaks.name = "Streaks"
	streaks.amount = int(_n("streaks", 12000))
	streaks.lifetime = total_span / fall           # long enough to reach well below the eye
	streaks.local_coords = false
	streaks.emitting = false
	streaks.amount_ratio = 0.0
	streaks.visibility_aabb = AABB(Vector3(-radius - 40, -height - 40, -radius - 40), Vector3(2 * radius + 80, 2 * height + 80, 2 * radius + 80))
	streaks.collision_base_size = 0.02
	streaks.position = Vector3(0, height, 0)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(radius, 0.4, radius)
	pm.direction = Vector3.DOWN
	pm.spread = 1.2
	pm.initial_velocity_min = fall * 0.86
	pm.initial_velocity_max = fall * 1.14
	pm.scale_min = 0.65
	pm.scale_max = 1.42
	pm.gravity = Vector3.ZERO
	pm.particle_flag_align_y = true
	pm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	pm.collision_use_scale = false
	pm.sub_emitter_mode = ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION
	pm.sub_emitter_amount_at_collision = 1
	streaks.process_material = pm
	add_child(streaks)
	streaks.sub_emitter = streaks.get_path_to(splashes)
	streaks.draw_pass_1 = streak_mesh

	# Instant volume-fill burst fired on camera cuts and world entry so the air column [-12 m, +height]
	# is already populated at exact spatial density while `streaks` streams down seamlessly from +height.
	var fill_bottom: float = 12.0
	var fill_span: float = height + fill_bottom
	_cut_fill = GPUParticles3D.new()
	_cut_fill.name = "CutFill"
	_cut_fill.one_shot = true
	_cut_fill.explosiveness = 1.0
	_cut_fill.amount = maxi(64, int(round(_n("streaks", 12000) * fill_span / total_span)))
	_cut_fill.lifetime = fill_span / fall
	_cut_fill.local_coords = false
	_cut_fill.emitting = false
	_cut_fill.visibility_aabb = streaks.visibility_aabb
	_cut_fill.collision_base_size = 0.02
	_cut_fill.position = Vector3(0, (height - fill_bottom) * 0.5, 0)
	var fpm := ParticleProcessMaterial.new()
	fpm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	fpm.emission_box_extents = Vector3(radius, fill_span * 0.5, radius)
	fpm.direction = Vector3.DOWN
	fpm.spread = 1.2
	fpm.initial_velocity_min = fall * 0.86
	fpm.initial_velocity_max = fall * 1.14
	fpm.scale_min = 0.65
	fpm.scale_max = 1.42
	fpm.gravity = Vector3.ZERO
	fpm.particle_flag_align_y = true
	fpm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	fpm.collision_use_scale = false
	_cut_fill.process_material = fpm
	_cut_fill.draw_pass_1 = streak_mesh
	add_child(_cut_fill)

	field = GPUParticlesCollisionHeightField3D.new()
	field.name = "Roofs"
	field.size = Vector3(2 * radius + 8, height + 28, 2 * radius + 8)
	field.position = Vector3(0, (height + 4.0 - 24.0) * 0.5, 0)      # from 24 m under the eye to 4 m over the streaks' birth
	var res: int = int(_n("field_resolution", 512))
	field.resolution = {256: GPUParticlesCollisionHeightField3D.RESOLUTION_256, 1024: GPUParticlesCollisionHeightField3D.RESOLUTION_1024,
		2048: GPUParticlesCollisionHeightField3D.RESOLUTION_2048}.get(res, GPUParticlesCollisionHeightField3D.RESOLUTION_512)
	field.update_mode = GPUParticlesCollisionHeightField3D.UPDATE_MODE_ALWAYS
	field.follow_camera_enabled = false            # (this node follows the camera itself)
	add_child(field)

	_sheet_mat = ShaderMaterial.new()
	_sheet_mat.shader = _shader(SHEET_SHADER)
	_sheet_mat.set_shader_parameter("day_color", colours["day_color"])
	_sheet_mat.set_shader_parameter("night_color", colours["night_color"])
	_sheet_mat.set_shader_parameter("lit_color", lit)
	_sheet_mat.set_shader_parameter("sheet_alpha", _n("sheet_alpha", 0.10))
	_sheet_mat.set_shader_parameter("fall_rate", fall)
	_sheets = MeshInstance3D.new()
	_sheets.name = "Sheets"
	_sheets.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sheets.mesh = _sheet_mesh(_sheet_mat)
	_sheets.visible = false
	add_child(_sheets)

	_build_beads(colours, lit)
	_aim()


## The beads on cars: "car_splash_cars" emitters, each put over one near open-air car's bonnet and roof.
func _build_beads(colours: Dictionary, lit: Color) -> void:
	var car: Dictionary = data.get("car_splash", {}) if data.get("car_splash") is Dictionary else {}
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * float(car.get("size", 0.038))
	var mat := ShaderMaterial.new()
	mat.shader = _shader(SPLASH_SHADER)
	for k in colours:
		mat.set_shader_parameter(k, colours[k])
	mat.set_shader_parameter("lit_color", lit)
	mat.set_shader_parameter("day_color", Color.from_string(str(car.get("day", "#dce6f0")), Color(0.86, 0.9, 0.94)))
	mat.set_shader_parameter("alpha", float(car.get("alpha", 0.34)))
	quad.material = mat
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	for i in int(car.get("cars", data.get("car_splash_cars", 6))) if not beads_break else 0:
		var e := GPUParticles3D.new()
		e.name = "Beads%d" % i
		e.amount = int(car.get("drops", 140))
		e.lifetime = float(car.get("life", 0.18))
		e.local_coords = false
		e.emitting = false
		e.top_level = true
		e.visibility_aabb = AABB(Vector3(-4, -2, -4), Vector3(8, 6, 8))
		var pm := ParticleProcessMaterial.new()
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.direction = Vector3.UP
		pm.spread = float(car.get("spread", 36.0))
		pm.initial_velocity_min = float(car.get("speed_min", 0.34))
		pm.initial_velocity_max = float(car.get("speed_max", 0.68))
		pm.gravity = Vector3(0, -9.8, 0)
		pm.scale_min = 0.6
		pm.scale_max = 1.15
		pm.color_ramp = ramp
		e.process_material = pm
		e.draw_pass_1 = quad
		add_child(e)
		beads.append([e, null])


## Shares the beads out to the nearest cars in the open, within the rain's box, twice a second.
func _place_beads(delta: float, eye: Vector3) -> void:
	if beads.is_empty():
		return
	_bead_at += delta
	if _bead_at >= 0.5:
		_bead_at = 0.0
		var near: Array = []
		if shown > 0.001:
			var r: float = _n("radius", 25.0)
			var candidates: Array = []
			for v: Node in get_tree().get_nodes_in_group("vehicles"):
				var n3 := v as Node3D
				if n3 == null or not n3.is_visible_in_tree():
					continue
				var boat_cfg = v.get("boat")
				var fly_cfg = v.get("fly")
				if (boat_cfg is Dictionary and not (boat_cfg as Dictionary).is_empty()) or (fly_cfg is Dictionary and not (fly_cfg as Dictionary).is_empty()):
					continue
				var d: float = n3.global_position.distance_to(eye)
				if d < r:
					candidates.append([d, n3])
			candidates.sort_custom(func(a, b): return a[0] < b[0])
			for item: Array in candidates:
				if near.size() >= beads.size():
					break
				var car_node: Node3D = item[1]
				var driven: bool = int(car_node.get("driver_id") if car_node.get("driver_id") != null else 0) != 0 or bool(car_node.get("autopilot"))
				var ex: Array = [car_node.get_rid()] if car_node is CollisionObject3D else []
				var car_open: float = float(car_node.get("open")) if driven and car_node.get("open") != null else Weather.open_at(car_node.global_position + Vector3.UP * 0.8, ex)
				if car_open > 0.5:
					near.append(item)
		for i in beads.size():
			var b: Array = beads[i]
			var v: Node3D = near[i][1] if i < near.size() else null
			b[1] = v
			var e: GPUParticles3D = b[0]
			e.emitting = v != null
			if v:
				var size: Vector3 = v.get("body_size") if v.get("body_size") is Vector3 else Vector3(1.8, 0.7, 4.2)
				var body_at: float = float(v.get("body_at")) if v.get("body_at") != null else 0.25
				var pm := e.process_material as ParticleProcessMaterial
				pm.emission_box_extents = Vector3(size.x * 0.38, 0.14, size.z * 0.36)
				e.set_meta("top", body_at + size.y + 0.10)
	for b: Array in beads:
		if not is_instance_valid(b[1]) or not (b[1] as Node3D).is_inside_tree():
			b[1] = null                                # (its car was taken away, or out of the tree, since it was shared out)
		var v: Node3D = b[1]
		var e: GPUParticles3D = b[0]
		if v:
			e.global_transform = Transform3D(v.global_transform.basis.orthonormalized(), v.global_transform * Vector3(0, float(e.get_meta("top", 1.05)), 0))
			e.amount_ratio = shown
		elif e.emitting:
			e.emitting = false


static func _shader(code: String) -> Shader:
	var s := Shader.new()
	s.code = code
	return s


## Single velocity-aligned ribbon quad along Y, turned to face the eye in STREAK_SHADER; UV.x spans
## 0..1 across width for soft cylindrical anti-aliasing, and UV.y is 1 at the falling head.
static func _streak_mesh(length: float, width: float, mat: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hw: float = width * 0.5
	var hl: float = length * 0.5
	var verts: Array[Vector3] = [
		Vector3(-hw, -hl, 0.0),
		Vector3(hw, -hl, 0.0),
		Vector3(hw, hl, 0.0),
		Vector3(-hw, hl, 0.0),
	]
	var uvs: Array[Vector2] = [
		Vector2(0.0, 0.0),
		Vector2(1.0, 0.0),
		Vector2(1.0, 1.0),
		Vector2(0.0, 1.0),
	]
	for i: int in [0, 1, 2, 0, 2, 3]:
		st.set_color(Color.WHITE)
		st.set_normal(Vector3(0.0, 0.0, 1.0))
		st.set_uv(uvs[i])
		st.add_vertex(verts[i])
	var mesh: ArrayMesh = st.commit()
	mesh.surface_set_material(0, mat)
	return mesh


## Two concentric open cylinders around the eye for distant world-space rain sheets (26 m and 46 m).
static func _sheet_mesh(mat: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings: Array = [[26.0, 1.0], [46.0, 0.65]]
	var segs: int = 24
	var y_lo: float = -10.5
	var y_hi: float = 22.5
	for ring: Array in rings:
		var rad: float = float(ring[0])
		var col := Color(float(ring[1]), 1.0, 1.0, 1.0)
		for s in segs:
			var a0: float = TAU * float(s) / float(segs)
			var a1: float = TAU * float(s + 1) / float(segs)
			var p0 := Vector3(cos(a0) * rad, y_lo, sin(a0) * rad)
			var p1 := Vector3(cos(a1) * rad, y_lo, sin(a1) * rad)
			var p2 := Vector3(cos(a1) * rad, y_hi, sin(a1) * rad)
			var p3 := Vector3(cos(a0) * rad, y_hi, sin(a0) * rad)
			for v: Vector3 in [p0, p1, p2, p0, p2, p3]:
				st.set_color(col)
				st.set_normal(Vector3(0.0, 0.0, 1.0))
				st.add_vertex(v)
	var mesh: ArrayMesh = st.commit()
	mesh.surface_set_material(0, mat)
	return mesh


## The streaks' slant by the wind.
func _aim() -> void:
	var fall: float = _n("fall_speed", 18.5)
	var from: float = deg_to_rad(_n("wind_from_degrees", 250.0))
	# The wind comes from a bearing (0 north = -Z, 90 east = +X) and blows the other way.
	var blow: Vector3 = -Vector3(sin(from), 0, -cos(from)) * _n("slant", 6.8) * clampf(wind, 0.0, 1.0)
	var v: Vector3 = blow + Vector3(0, -fall, 0)
	var dir: Vector3 = v.normalized()
	var vmin: float = v.length() * 0.86
	var vmax: float = v.length() * 1.14
	for emitter: GPUParticles3D in [streaks, _cut_fill]:
		if emitter != null:
			var pm := emitter.process_material as ParticleProcessMaterial
			pm.direction = dir
			pm.initial_velocity_min = vmin
			pm.initial_velocity_max = vmax
	if _sheet_mat != null:
		_sheet_mat.set_shader_parameter("fall_rate", fall)
		_sheet_mat.set_shader_parameter("wind_blow", Vector2(blow.x, blow.z))


func _burst_fill() -> void:
	var height: float = _n("height", 16.0)
	streaks.position = Vector3(0, height, 0)
	streaks.amount_ratio = shown
	streaks.restart()
	if _cut_fill != null:
		_cut_fill.amount_ratio = shown
		_cut_fill.restart()
	_filled = true


func _process(delta: float) -> void:
	shown = move_toward(shown, clampf(rain, 0.0, 1.0) * clampf(open, 0.0, 1.0), delta / 1.5)
	var active: bool = shown > 0.001
	streaks.amount_ratio = shown
	streaks.emitting = active
	field.visible = active                         # (no rain: the field is not drawn either)
	if not active:
		_filled = false
		if _cut_fill != null and _cut_fill.emitting:
			_cut_fill.emitting = false
	if _streak_mat != null:
		_streak_mat.set_shader_parameter("rain_strength", clampf(maxf(rain, shown), 0.0, 1.0))
	if _sheets != null:
		var sheet_on: bool = shown > 0.08
		_sheets.visible = sheet_on
		if sheet_on and _sheet_mat != null:
			_sheet_mat.set_shader_parameter("sheet_strength", pow(clampf(shown, 0.0, 1.0), 1.35))
	if absf(wind - float(get_meta("aimed_wind", -1.0))) > 0.01:
		set_meta("aimed_wind", wind)
		_aim()
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		_place_beads(delta, global_position)
		return
	var eye: Vector3 = cam.global_position
	var raw_step: float = eye.distance_to(_last_eye) if _last_eye != Vector3.INF else INF
	var max_drive_step: float = maxf(6.5, delta * 85.0)
	var jumped: bool = cam != _last_cam or raw_step > max_drive_step
	if jumped:
		_eye_velocity = Vector3.ZERO
	elif delta > 0.0:
		var inst_vel: Vector3 = (eye - _last_eye) / delta
		if inst_vel.length() > 85.0:
			inst_vel = inst_vel.normalized() * 85.0
		_eye_velocity = _eye_velocity.lerp(inst_vel, clampf(delta * 5.0, 0.0, 1.0))
	_last_cam = cam
	_last_eye = eye
	global_position = eye
	if active and (jumped or not _filled):
		_bead_at = 0.5                             # refresh car beads right away after a camera cut
		_burst_fill()
	_place_beads(delta, eye)
	# Emitted where the camera will be when they reach its height, clamped inside the box so cuts or sprints never outrun it.
	var radius: float = _n("radius", 25.0)
	var ahead: Vector3 = Vector3(_eye_velocity.x, 0, _eye_velocity.z) * (_n("height", 16.0) / _n("fall_speed", 18.5))
	ahead = ahead.limit_length(radius * 0.45)
	streaks.position = Vector3(ahead.x, _n("height", 16.0), ahead.z)


## For a check: the cars carrying beads now.
func bead_cars() -> Array:
	var out: Array = []
	for b: Array in beads:
		if is_instance_valid(b[1]) and (b[0] as GPUParticles3D).emitting:
			out.append(b[1])
	return out


## For a check: the streaks' direction as the process material has it.
func slant() -> Vector3:
	return (streaks.process_material as ParticleProcessMaterial).direction
