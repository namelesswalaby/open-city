extends Node3D
## The rain round the camera (DEVLOG Iteration 287, Part 1 W10, Part 5; Windows 100).
##
## One node, put anywhere in the scene by the weather's keeper, which sets three numbers on it
## every frame (or when they change), all of them the weather record's:
##     rain   how hard it falls, 0 to 1 (0: nothing is drawn and nothing is emitted)
##     wind   0 to 1: the streaks slant by it, from the data's "wind_from_degrees"
##     open   the camera's W10 answer (0 under a roof or under the land, 1 in the open), so a
##            camera in the metro's box or the pub draws no rain at all; 1 if nobody sets it
## What is drawn is eased over a second and a half (W5: only what is seen may be eased), so a
## bed's jump of the clock does not snap the rain on.
##
## What it draws, two draws in all (Part 5's cost):
##   - streaks: GPU particles falling in a box round the camera, from above it, slanted by the
##     wind, emitted a little ahead of a moving camera so a driven car does not outrun its rain;
##   - splashes: a sub-emitter, a few drops thrown up where a streak lands.
## **They stop at roofs**: a height field round the camera (GPUParticlesCollisionHeightField3D)
## sees the world from above, roofs, bridges, awnings, a car's own roof and the player's
## head, and a streak that meets it is hidden there and splashes. So rain does not fall
## through the pub's roof or the deck of a bridge (the PS2 era's rain did). The field is
## drawn by the graphics card every frame, 512 x 512 over the box (data: field_resolution).
##
## Every number and colour is data: mods/base/looks/rain.json. tools/weather_look.gd checks it.

var rain := 0.0
var wind := 0.0
var open := 1.0

var data: Dictionary = {}
var streaks: GPUParticles3D
var splashes: GPUParticles3D
var field: GPUParticlesCollisionHeightField3D
var shown := 0.0                   # the rain drawn now, eased towards rain x open
var _last_eye := Vector3.INF
var _eye_velocity := Vector3.ZERO

## Lit, not unshaded (P81): a streak's own colour is its EMISSION (the day's, or the night's dim one),
## and at night its ALBEDO ("lamp_lit") takes the lights round it, from in front and from behind
## (BACKLIGHT), so rain at night shows in a lamp's or a headlight's light and hardly against the
## black sky. Until P81 every streak at night was as bright as by day's share, lamps or none.
const STREAK_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled, diffuse_lambert_wrap;
global uniform float oc_night;
uniform vec4 day_color : source_color = vec4(0.79, 0.82, 0.85, 1.0);
uniform vec4 night_color : source_color = vec4(0.23, 0.25, 0.3, 1.0);
uniform vec4 lit_color : source_color = vec4(0.79, 0.82, 0.85, 1.0);
uniform float alpha = 0.32;
varying float tip;
varying float dist;
void vertex() {
	tip = UV.y;
	dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
}
void fragment() {
	float n = clamp(oc_night, 0.0, 1.0);
	EMISSION = mix(day_color.rgb, night_color.rgb, n);
	ALBEDO = lit_color.rgb * n;
	NORMAL = vec3(0.0, 0.0, 1.0);          // faces the eye; a light behind it comes through as BACKLIGHT
	BACKLIGHT = vec3(n);
	// A streak is faint at its tail, and fades near the eye (a drop on the lens is not drawn) and far off.
	float a = alpha * mix(0.15, 1.0, tip) * smoothstep(0.6, 2.5, dist) * (1.0 - smoothstep(14.0, 24.0, dist));
	ALPHA = a * COLOR.a;
}
"""

const SPLASH_SHADER := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
global uniform float oc_night;
uniform vec4 day_color : source_color = vec4(0.79, 0.82, 0.85, 1.0);
uniform vec4 night_color : source_color = vec4(0.49, 0.53, 0.59, 1.0);
uniform float alpha = 0.32;
void vertex() {
	// A billboard: the particle's quad turned to face the camera, keeping its scale.
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0), vec4(0.0, 0.0, 0.0, 1.0));
}
void fragment() {
	float r = length(UV - vec2(0.5)) * 2.0;
	ALBEDO = mix(day_color.rgb, night_color.rgb, clamp(oc_night, 0.0, 1.0));
	ALPHA = alpha * 1.6 * (1.0 - smoothstep(0.4, 1.0, r)) * COLOR.a;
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
	var radius := _n("radius", 22.0)
	var height := _n("height", 16.0)
	var fall := _n("fall_speed", 11.0)
	var colours := {"day_color": _c("day", "#c9d0d8"), "night_color": _c("night", "#3a414d"), "alpha": _n("alpha", 0.32)}
	var lit := _c("lamp_lit", "#c9d0d8")

	splashes = GPUParticles3D.new()
	splashes.name = "Splashes"
	splashes.amount = int(_n("streaks", 9000) / 6.0)
	splashes.lifetime = _n("splash_life", 0.22)
	splashes.emitting = false                      # (a sub-emitter: it emits where a streak lands)
	splashes.local_coords = false
	splashes.visibility_aabb = AABB(Vector3(-radius - 4, -40, -radius - 4), Vector3(2 * radius + 8, height + 60, 2 * radius + 8))
	var sp := ParticleProcessMaterial.new()
	sp.direction = Vector3.UP
	sp.spread = 55.0
	sp.initial_velocity_min = 0.8
	sp.initial_velocity_max = 1.8
	sp.gravity = Vector3(0, -9.8, 0)
	sp.scale_min = 0.6
	sp.scale_max = 1.3
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	sp.color_ramp = ramp
	splashes.process_material = sp
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * _n("splash_size", 0.09)
	var splash_mat := ShaderMaterial.new()
	splash_mat.shader = _shader(SPLASH_SHADER)
	for k in colours:
		splash_mat.set_shader_parameter(k, colours[k])
	quad.material = splash_mat
	splashes.draw_pass_1 = quad
	add_child(splashes)

	streaks = GPUParticles3D.new()
	streaks.name = "Streaks"
	streaks.amount = int(_n("streaks", 9000))
	streaks.lifetime = (height + 24.0) / fall          # long enough to reach well below the eye
	streaks.local_coords = false
	streaks.emitting = false
	streaks.amount_ratio = 0.0
	streaks.visibility_aabb = AABB(Vector3(-radius - 40, -height - 40, -radius - 40), Vector3(2 * radius + 80, 2 * height + 80, 2 * radius + 80))
	streaks.collision_base_size = 0.02
	streaks.position = Vector3(0, height, 0)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(radius, 0.5, radius)
	pm.direction = Vector3.DOWN
	pm.spread = 1.5
	pm.initial_velocity_min = fall * 0.92
	pm.initial_velocity_max = fall * 1.08
	pm.gravity = Vector3.ZERO
	pm.particle_flag_align_y = true
	pm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	pm.collision_use_scale = false
	pm.sub_emitter_mode = ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION
	pm.sub_emitter_amount_at_collision = 1
	streaks.process_material = pm
	add_child(streaks)
	streaks.sub_emitter = streaks.get_path_to(splashes)
	var streak_mat := ShaderMaterial.new()
	streak_mat.shader = _shader(STREAK_SHADER)
	for k in colours:
		streak_mat.set_shader_parameter(k, colours[k])
	streak_mat.set_shader_parameter("lit_color", lit)
	streaks.draw_pass_1 = _streak_mesh(_n("length", 0.55), _n("width", 0.012), streak_mat)

	field = GPUParticlesCollisionHeightField3D.new()
	field.name = "Roofs"
	field.size = Vector3(2 * radius + 8, height + 28, 2 * radius + 8)
	field.position = Vector3(0, (height + 4.0 - 24.0) * 0.5, 0)      # from 24 m under the eye to 4 m over the streaks' birth
	var res := int(_n("field_resolution", 512))
	field.resolution = {256: GPUParticlesCollisionHeightField3D.RESOLUTION_256, 1024: GPUParticlesCollisionHeightField3D.RESOLUTION_1024,
		2048: GPUParticlesCollisionHeightField3D.RESOLUTION_2048}.get(res, GPUParticlesCollisionHeightField3D.RESOLUTION_512)
	field.update_mode = GPUParticlesCollisionHeightField3D.UPDATE_MODE_ALWAYS
	field.follow_camera_enabled = false            # (this node follows the camera itself)
	add_child(field)
	_aim()


static func _shader(code: String) -> Shader:
	var s := Shader.new()
	s.code = code
	return s


## Two crossed quads along Y, `length` long, so a streak is seen from any side; UV.y is 1 at the head.
static func _streak_mesh(length: float, width: float, mat: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for across: Vector3 in [Vector3(width * 0.5, 0, 0), Vector3(0, 0, width * 0.5)]:
		var top := Vector3(0, length * 0.5, 0)
		var corners := [[-across - top, 0.0], [across - top, 0.0], [across + top, 1.0], [-across + top, 1.0]]
		for i: int in [0, 1, 2, 0, 2, 3]:
			st.set_color(Color.WHITE)
			st.set_uv(Vector2(0.5, corners[i][1]))
			st.add_vertex(corners[i][0])
	var mesh := st.commit()
	mesh.surface_set_material(0, mat)
	return mesh


## The streaks' slant by the wind.
func _aim() -> void:
	var pm := streaks.process_material as ParticleProcessMaterial
	var fall := _n("fall_speed", 11.0)
	var from := deg_to_rad(_n("wind_from_degrees", 250.0))
	# The wind comes from a bearing (0 north = -Z, 90 east = +X) and blows the other way.
	var blow := -Vector3(sin(from), 0, -cos(from)) * _n("slant", 5.0) * clampf(wind, 0.0, 1.0)
	var v := blow + Vector3(0, -fall, 0)
	pm.direction = v.normalized()
	pm.initial_velocity_min = v.length() * 0.92
	pm.initial_velocity_max = v.length() * 1.08


func _process(delta: float) -> void:
	shown = move_toward(shown, clampf(rain, 0.0, 1.0) * clampf(open, 0.0, 1.0), delta / 1.5)
	streaks.amount_ratio = shown
	streaks.emitting = shown > 0.001
	field.visible = shown > 0.001                  # (no rain: the field is not drawn either)
	if absf(wind - float(get_meta("aimed_wind", -1.0))) > 0.01:
		set_meta("aimed_wind", wind)
		_aim()
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var eye := cam.global_position
	if _last_eye != Vector3.INF and delta > 0.0:
		_eye_velocity = _eye_velocity.lerp((eye - _last_eye) / delta, clampf(delta * 4.0, 0.0, 1.0))
		if _eye_velocity.length() > 120.0:          # a teleport, not a drive
			_eye_velocity = Vector3.ZERO
	_last_eye = eye
	global_position = eye
	# Emitted where the camera will be when they reach its height, so a car does not outrun them.
	var ahead := Vector3(_eye_velocity.x, 0, _eye_velocity.z) * (_n("height", 16.0) / _n("fall_speed", 11.0))
	streaks.position = Vector3(ahead.x, _n("height", 16.0), ahead.z)


## For a check: the streaks' direction as the process material has it.
func slant() -> Vector3:
	return (streaks.process_material as ParticleProcessMaterial).direction
