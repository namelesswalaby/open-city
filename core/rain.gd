extends Node3D
## The rain round the camera (DEVLOG Iteration 287, Part 1 W10, Part 5; Windows 100).
##
## One node, put anywhere in the scene by the weather's keeper, which sets three numbers on it
## every frame (or when they change), all of them the weather record's:
##     rain   how hard it falls, 0 to 1 (0: nothing is drawn and nothing is emitted)
##     wind   0 to 1: the streaks slant by it, from the data's "wind_from_degrees"
##     open   0 under the land (the metro's box, a tunnel), 1 above it, so a camera underground
##            draws no rain at all; 1 if nobody sets it. The keeper gives it the ear's `land`, not
##            its roof answer: a roof stops the streaks itself (the height field below), so under
##            an awning or in the pub the rain beyond the roof still falls (2026-12-19).
## What is drawn is eased over a second and a half (W5: only what is seen may be eased), so a
## bed's jump of the clock does not snap the rain on.
##
## What it draws, two draws in all (Part 5's cost):
##   - streaks: GPU particles falling in a box round the camera, from above it, slanted by the
##     wind, emitted a little ahead of a moving camera so a driven car does not outrun its rain;
##   - splashes: a sub-emitter, a few drops thrown up where a streak lands: on the road a low, wide
##     crown ("road_splash");
##   - beads on cars (item 296): the nearest few cars in the rain each carry an emitter over their
##     roof and bonnet, throwing small bright drops higher and narrower than the road's ("car_splash",
##     "car_splash_cars"), so rain on a car's metal reads apart from rain on the road.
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
var _last_cam: Camera3D = null
var _eye_velocity := Vector3.ZERO
var _refill_wait := 0.0
var refills := 0                   # times the box was filled again after a camera cut (for the checks)
var beads: Array = []              # [GPUParticles3D, the vehicle it rides on or null], "car_splash_cars" of them
var _bead_at := 0.0                # seconds since the cars were last shared out
var _readying := false             # falling unseen, so that the driver builds all of it before it is needed (get_ready)
var _unseen := 0.0                 # seconds more that what fell unseen stays unseen, after get_ready() has ended
static var beads_break := false    # tests only (--looklessons-break=rain): no beads on cars, the road's splash everywhere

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


## Falls with nothing of it to be seen while `on` (every part drawn, its alpha 0: the same pipelines as
## the rain itself), so that the graphics card's driver builds them behind the title and not at the
## first drop (Windows 856; core/weather_keeper.gd says when). Real rain ends it.
func get_ready(on: bool) -> void:
	if on == _readying:
		return
	_readying = on
	if on:
		_alphas(0.0)
	else:
		_unseen = streaks.lifetime + 0.5           # (the last of them are still in the air)
	splashes.emitting = on                         # (a streak may meet nothing under the title's camera)
	if not on:
		for b: Array in beads:
			(b[0] as GPUParticles3D).emitting = false


func _alphas(share: float) -> void:
	var parts: Array = [[streaks, "alpha", 0.32], [splashes, "alpha", 0.32]]
	for b: Array in beads.slice(0, 1):             # (the beads share one material)
		parts.append([b[0], "car", 0.45])
	for p: Array in parts:
		var own := _n("alpha", 0.32)
		if p[1] == "car":
			own = float(data.get("car_splash", {}).get("alpha", 0.45)) if data.get("car_splash") is Dictionary else 0.45
		(((p[0] as GPUParticles3D).draw_pass_1 as Mesh).surface_get_material(0) as ShaderMaterial).set_shader_parameter("alpha", own * share)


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
	var road: Dictionary = data.get("road_splash", {}) if data.get("road_splash") is Dictionary else {}
	var sp := ParticleProcessMaterial.new()
	sp.direction = Vector3.UP
	sp.spread = float(road.get("spread", 55.0))
	sp.initial_velocity_min = float(road.get("speed_min", 0.8))
	sp.initial_velocity_max = float(road.get("speed_max", 1.8))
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
	streaks.preprocess = streaks.lifetime              # a (re)start begins with the box already full (a camera cut)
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
	_build_beads(colours)
	_aim()


## The beads on cars: "car_splash_cars" emitters, each put over one near car's top while it rains.
func _build_beads(colours: Dictionary) -> void:
	var car: Dictionary = data.get("car_splash", {}) if data.get("car_splash") is Dictionary else {}
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * float(car.get("size", 0.05))
	var mat := ShaderMaterial.new()
	mat.shader = _shader(SPLASH_SHADER)
	for k in colours:
		mat.set_shader_parameter(k, colours[k])
	mat.set_shader_parameter("day_color", Color.from_string(str(car.get("day", "#e4ecf4")), Color(0.9, 0.93, 0.96)))
	mat.set_shader_parameter("alpha", float(car.get("alpha", 0.45)))
	quad.material = mat
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	for i in int(car.get("cars", data.get("car_splash_cars", 6))) if not beads_break else 0:
		var e := GPUParticles3D.new()
		e.name = "Beads%d" % i
		e.amount = int(car.get("drops", 160))
		e.lifetime = float(car.get("life", 0.3))
		e.local_coords = false
		e.emitting = false
		e.top_level = true
		e.visibility_aabb = AABB(Vector3(-4, -2, -4), Vector3(8, 6, 8))
		var pm := ParticleProcessMaterial.new()
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.direction = Vector3.UP
		pm.spread = float(car.get("spread", 22.0))
		pm.initial_velocity_min = float(car.get("speed_min", 1.8))
		pm.initial_velocity_max = float(car.get("speed_max", 3.0))
		pm.gravity = Vector3(0, -9.8, 0)
		pm.scale_min = 0.5
		pm.scale_max = 1.1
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
			var r := _n("radius", 22.0)
			for v: Node in get_tree().get_nodes_in_group("vehicles"):
				var n3 := v as Node3D
				if n3 == null or not n3.is_visible_in_tree():
					continue
				var d := n3.global_position.distance_to(eye)
				if d < r:
					near.append([d, n3])
			near.sort_custom(func(a, b): return a[0] < b[0])
		for i in beads.size():
			var b: Array = beads[i]
			var v: Node3D = near[i][1] if i < near.size() else null
			b[1] = v
			var e: GPUParticles3D = b[0]
			e.emitting = v != null
			if v:
				var size: Vector3 = v.get("body_size") if v.get("body_size") is Vector3 else Vector3(1.8, 0.7, 4.2)
				var pm := e.process_material as ParticleProcessMaterial
				pm.emission_box_extents = Vector3(size.x * 0.42, 0.25, size.z * 0.42)
				e.set_meta("top", 0.25 + size.y + 0.35)
	for b: Array in beads:
		if not is_instance_valid(b[1]) or not (b[1] as Node3D).is_inside_tree():
			b[1] = null                                # (its car was taken away, or out of the tree, since it was shared out)
		var v: Node3D = b[1]
		var e: GPUParticles3D = b[0]
		if v:
			e.global_transform = Transform3D(v.global_transform.basis.orthonormalized(), v.global_transform * Vector3(0, float(e.get_meta("top", 1.3)), 0))
			e.amount_ratio = shown
		elif e.emitting:
			e.emitting = false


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
	if _unseen > 0.0:
		_unseen -= delta
		if _unseen <= 0.0 or rain > 0.0:
			_unseen = 0.0
			_alphas(1.0)
	if _readying:
		if rain > 0.0:
			get_ready(false)
			_unseen = 0.0
			_alphas(1.0)
		else:
			_fall_unseen(cam)
			return
	if cam == null:
		_place_beads(delta, global_position)
		return
	var eye := cam.global_position
	var refill := false
	_refill_wait = maxf(_refill_wait - delta, 0.0)
	if _last_eye != Vector3.INF and delta > 0.0:
		var step := eye.distance_to(_last_eye)
		if cam != _last_cam or step > _n("cut_m", 8.0):
			# A cut, not a drive: another camera, or a jump no vehicle makes in one frame. Its step is
			# not a speed (before 2026-12-19 a switch of a few metres read as some 20 m/s and the rain
			# was emitted that far off for a second).
			_eye_velocity = Vector3.ZERO
			refill = step > _n("cut_m", 8.0) and shown > 0.001 and _refill_wait <= 0.0
		else:
			_eye_velocity = _eye_velocity.lerp((eye - _last_eye) / delta, clampf(delta * 4.0, 0.0, 1.0))
			if _eye_velocity.length() > 120.0:      # a teleport, not a drive
				_eye_velocity = Vector3.ZERO
	_last_eye = eye
	_last_cam = cam
	global_position = eye
	_place_beads(delta, eye)
	# Emitted where the camera will be when they reach its height, so a car does not outrun them.
	var ahead := Vector3(_eye_velocity.x, 0, _eye_velocity.z) * (_n("height", 16.0) / _n("fall_speed", 11.0))
	streaks.position = Vector3(ahead.x, _n("height", 16.0), ahead.z)
	if refill:
		# The streaks fall in the world, not with the camera, so after a jump the old ones are left
		# behind and the new place stood dry until fresh ones fell the box's height (some 1.5 s, a
		# curtain coming down). Started again with a whole fall worked out at once, the box round the
		# new place is full on the first frame. At most once a "cut_refill_s".
		streaks.restart()
		refills += 1
		_refill_wait = _n("cut_refill_s", 1.0)


## One frame of get_ready(): a few streaks, the splashes, the height field and one car's beads at the eye.
func _fall_unseen(cam: Camera3D) -> void:
	if cam:
		global_position = cam.global_position
	streaks.amount_ratio = 0.05
	streaks.emitting = true
	field.visible = true
	if not beads.is_empty():
		var e: GPUParticles3D = beads[0][0]
		e.global_position = global_position - (cam.global_basis.z if cam else Vector3.ZERO) * 3.0
		e.emitting = true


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
