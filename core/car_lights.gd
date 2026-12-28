extends Node3D
## A car's lights at night and its paint in the rain (Windows 124, pool P61). One is put on every
## vehicle with headlights (core/vehicle.gd, beside its beam); it reads the vehicle and changes
## only how things look, so every machine works it out alike from what it already has.
##
##   - **Brake lights**: the tail lights glow brighter while the car slows hard. Braking is not
##     shared, so it is read from how the car is seen to move (its position from frame to frame),
##     the same on the host and on a guest's glided copy. By day a braking car's tail lights glow
##     too; at night they glow dimly while driven ("tail_power") and brightly braking.
##   - **Headlight cones**: two soft cones of light from the headlamps, drawn added to what is
##     behind them (no fog volume needed), faint on a clear night and thicker in rain and fog,
##     where real beams are seen. A headlamp shot out takes its cone with it.
##   - **Wet paint**: in the wet (oc_wet, core/wet_look.gd) the paint, roof and glass go glossy
##     by role, so the sky and the street lamps shine on them; dry again, they are as they were.
##
## The numbers are data: mods/base/looks/car_lights.json (a mod's file of the same name
## replaces its keys). tools/car_night.gd checks it and takes the pictures.

const Look := preload("res://core/look.gd")
const WetLook := preload("res://core/wet_look.gd")
const Weather := preload("res://core/weather.gd")

const CONE_SHADER := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 colour : source_color = vec3(1.0, 0.95, 0.8);
uniform float strength = 0.1;
uniform float lamp_v = 0.5;        // the side's UV.y at the lamp end and at the far end, read from the mesh
uniform float far_v = 0.0;         // (Godot's CylinderMesh: 0 at the wide top, 0.5 at the bottom)
void fragment() {
	// 1 at the lamp, 0 at the far end. Until P81 this was 1 - UV.y, taking the bottom for 1.0: the cone
	// was then four times as bright at its far end as at the lamp, a hard bright disc in fog and rain.
	float near = clamp((UV.y - far_v) / (lamp_v - far_v + 1e-5), 0.0, 1.0);
	float face = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float a = strength * near * near * pow(face, 1.6);
	ALBEDO = colour * a;
}
"""

static var _data: Dictionary = {}
static var _cone_shader: Shader
static var _cone_mesh: CylinderMesh     # one shape for every car's beams (its size is the data's, never a car's own)
static var _cone_ends: Array = []       # end_vs of it
static var read_back := 0               # how often a mesh was read back from the graphics card (tools/beams.gd: once, not once a lamp)
static var break_own := false           # tools/beams.gd's break, and tools/long_steps.gd's "before": every beam its own mesh, read back each time (until 2026-12-24)
static var break_town := false          # tools/beams.gd's break: a lamp shot out takes its beam's shape away, which every car shares
static var _fog_frame := -1
static var _fog := 0.0

var car: RigidBody3D
var tail_mats: Array = []          # the tail lights' materials (the model's "taillight" role, or the box lamps)
var cones: Array = []              # [MeshInstance3D, part name or ""]
var braking := false               # the checks read these
var tail_glow := 0.0
var cone_strength := 0.0
var _speed := 0.0                  # metres a second along the car's nose, over the last WINDOW
var _window_dist := 0.0
var _window_time := 0.0
var _have_sample := false
const WINDOW := 0.15
var _last_at := Vector3.ZERO
var _have_last := false
const SETTLE := 0.3                # seconds given to that pull (it closes 25 times a second: core/net_body.gd)
var _settle := 0.0
var _was_own := false              # this machine was simulating the car on the last step (a guest at its wheel)
var break_handover := false        # tools/lag.gd's break (--lag-break=lights): the pull is measured as travel, as before
var _brake_hold := 0.0             # seconds the brake lights stay on after the slowing stops
var _wet_roles: Dictionary = {}    # ShaderMaterial -> [its own roughness, the soaked roughness]
var _wet_shown := -1.0
var break_brakes := false          # tools/car_night.gd's break: brake lights never come on
static var break_cone := false     # tools/fog_storm.gd's break: the cone's old falloff (brightest at its far end)


## The look's numbers, from every mod's looks/car_lights.json (a later mod's keys win).
static func data() -> Dictionary:
	if _data.is_empty():
		var looks: Dictionary = Mods.data("looks")
		for id in looks:
			if str(id).get_slice(":", 1) == "car_lights":
				_data.merge(looks[id], true)
	return _data


func setup(vehicle: RigidBody3D, lamp_mats: Array, lamp_y: float, lamp_x: float, front_z: float) -> void:
	car = vehicle
	name = "CarLights"
	var d := data()
	for m in lamp_mats:                                   # the tail lights are the red ones
		var g: Color = Look.glow_color(m)
		if g.r > g.g * 3.0:
			tail_mats.append(m)
	var fig = car.get("figure")
	var places: Array = []
	if fig != null:
		for side in ["headlight_l", "headlight_r"]:
			var p: Node3D = fig.parts.get(side)
			if p != null:
				places.append([_middle_of(p, car), side])
		var wet: Dictionary = d.get("wet_roles", {})
		for role in wet:
			var m = fig.roles.get(role)
			if m is ShaderMaterial:
				var own = m.get_shader_parameter("rough")
				_wet_roles[m] = [float(own) if own != null else 1.0, float(wet[role])]
	if places.is_empty() and lamp_x < 0.3:                # a narrow thing (a motorbike): one lamp, in the middle
		places.append([Vector3(0, lamp_y, front_z), ""])
	if places.is_empty():
		for side in [-1.0, 1.0]:
			places.append([Vector3(side * lamp_x, lamp_y, front_z), ""])
	var length := float(d.get("cone_length", 9.0))
	for pl in places:
		var mesh := _cone(d, length)
		var mi := MeshInstance3D.new()
		mi.name = "Cone"
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := ShaderMaterial.new()
		mat.shader = _shader()
		mat.set_shader_parameter("colour", Color.from_string(str(d.get("cone_colour", "#fff2d1")), Color(1, 0.95, 0.82)))
		var ends: Array = _cone_ends.duplicate()                  # [lamp end, far end]
		if break_cone:
			ends.reverse()
		mat.set_shader_parameter("lamp_v", ends[0])
		mat.set_shader_parameter("far_v", ends[1])
		mi.material_override = mat
		var dip := deg_to_rad(float(d.get("cone_dip", 6.0)))
		var axis := Vector3(0, -sin(dip), cos(dip))             # forward (+Z), dipped onto the road
		mi.basis = Basis(Vector3.RIGHT, PI * 0.5 + dip)         # the cylinder's +Y (its wide top) along the axis: (0, -sin dip, cos dip)
		mi.position = (pl[0] as Vector3) + axis * (length * 0.5 + 0.05)
		mi.visible = false
		add_child(mi)
		cones.append([mi, pl[1]])


## The beams' shape, made once and shared by every car: what is one car's own (shown or not, how strong) is on its node and its material.
## Its two numbers (end_vs) are read once too: reading a mesh back from the graphics card took 0.9 ms a lamp in a window, inside the step
## a car was made in, and next to nothing headless, so no headless check could see it.
static func _cone(d: Dictionary, length: float) -> CylinderMesh:
	if _cone_mesh != null and not break_own:
		return _cone_mesh
	var mesh := CylinderMesh.new()
	mesh.top_radius = float(d.get("cone_radius", 1.6))      # the far end
	mesh.bottom_radius = float(d.get("cone_lamp_radius", 0.12))
	mesh.height = length
	mesh.radial_segments = 14
	mesh.rings = 1
	mesh.cap_top = false
	mesh.cap_bottom = false
	_cone_mesh = mesh
	_cone_ends = end_vs(mesh)
	return mesh


## The side's UV.y at the cone's narrow (lamp) end, the mesh's bottom, and at its wide far end, the top.
static func end_vs(mesh: Mesh) -> Array:
	read_back += 1
	var a: Array = mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var lowest := INF
	var highest := -INF
	var ends := [0.5, 0.0]
	for i in v.size():
		if v[i].y < lowest - 1e-4:
			lowest = v[i].y
			ends[0] = uv[i].y
		if v[i].y > highest + 1e-4:
			highest = v[i].y
			ends[1] = uv[i].y
	return ends


static func _shader() -> Shader:
	if _cone_shader == null:
		_cone_shader = Shader.new()
		_cone_shader.code = CONE_SHADER
	return _cone_shader


## The middle of a part's meshes, in the car's own frame (the car need not be in the tree yet).
static func _middle_of(node: Node3D, car_node: Node3D) -> Vector3:
	var box := AABB()
	var first := true
	for mi in node.find_children("*", "MeshInstance3D", true, false) + ([node] if node is MeshInstance3D else []):
		var b: AABB = _to_car(mi, car_node) * (mi as MeshInstance3D).get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box.get_center() if not first else _to_car(node, car_node).origin


static func _to_car(node: Node, car_node: Node) -> Transform3D:
	var t := Transform3D()
	var n := node
	while n != null and n != car_node:
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t


## How thick the weather's fog is, 0 to 1, from its sight (worked out once a frame for every car).
static func fog_now(d: Dictionary) -> float:
	var f := Engine.get_process_frames()
	if f != _fog_frame:
		_fog_frame = f
		var sight := float(Weather.now().get("sight", 0.0))
		_fog = 0.0 if sight <= 0.0 else clampf(float(d.get("cone_fog_sight", 300.0)) / sight, 0.0, 1.0)
	return _fog


## How fast it moves along its nose, from where it is seen (the same on every machine), read in
## the physics step, where the car moves: read on drawn frames, a window held 6 or 7 steps by
## turns and the speed jittered by a sixth (a steady 15 m/s read as braking).
func _physics_process(delta: float) -> void:
	if car == null or delta <= 0.0:
		return
	var d := data()
	var at := car.global_position
	# A guest that leaves the wheel of a moving car: over the next few steps the car is pulled from where
	# this machine had driven it to where the host has it (core/net_body.gd). That pull is not travel. It
	# read as hard braking, and the brake lights of the car just left came on with nobody braking.
	# Nothing is measured while it lasts, and the measuring starts afresh after it.
	var own: bool = car.predicting
	if _was_own and not own and not break_handover:
		_settle = SETTLE
	_was_own = own
	if _settle > 0.0:
		_settle -= delta
		_have_last = false
		_have_sample = false
		_window_dist = 0.0
		_window_time = 0.0
		return
	if _have_last:
		# Measured over WINDOW, not step by step: a step's few millimetres, far from the world's
		# middle, are mostly rounding, and slowing divides by a step's time.
		_window_dist += (at - _last_at).dot(car.global_basis.z)
		_window_time += delta
		if _window_time >= WINDOW:
			var sample := _window_dist / _window_time
			if _have_sample:
				var slowing := (absf(_speed) - absf(sample)) / _window_time     # metres a second, each second
				if absf(sample) > float(d.get("brake_from_speed", 1.5)) and slowing > float(d.get("brake_slowing", 3.0)):
					_brake_hold = float(d.get("brake_hold", 0.4))
			_speed = sample
			_have_sample = true
			_window_dist = 0.0
			_window_time = 0.0
	_last_at = at
	_have_last = true


func _process(delta: float) -> void:
	if car == null or delta <= 0.0:
		return
	var d := data()
	_brake_hold = maxf(_brake_hold - delta, 0.0)
	var lit: bool = car.lights_on
	var dead: bool = car.wrecked or car.flooded
	braking = _brake_hold > 0.0 and not dead and not break_brakes
	tail_glow = float(d.get("brake_power", 6.0)) if braking else (float(d.get("tail_power", 1.6)) if lit else 0.0)
	for m: ShaderMaterial in tail_mats:
		if absf(float(m.get_shader_parameter("glow_power")) - tail_glow) > 0.01:
			Look.glow(m, tail_glow > 0.0, null, tail_glow if tail_glow > 0.0 else -1.0)
	# The cones: on with the lights, thicker in the rain and the fog.
	cone_strength = 0.0
	if lit:
		var fog := fog_now(d)
		cone_strength = float(d.get("cone_clear", 0.05)) + float(d.get("cone_rain", 0.12)) * WetLook.rain + float(d.get("cone_fog", 0.1)) * fog
	var fig = car.get("figure")
	for c in cones:
		var mi: MeshInstance3D = c[0]
		var whole: bool = c[1] == "" or (fig != null and fig.parts.has(c[1]))
		mi.visible = cone_strength > 0.0 and whole
		if break_town and not whole:
			(mi.mesh as CylinderMesh).height = 0.01
		if mi.visible:
			(mi.material_override as ShaderMaterial).set_shader_parameter("strength", cone_strength)
	# Wet paint.
	if absf(WetLook.wet - _wet_shown) > 0.02 or (WetLook.wet == 0.0 and _wet_shown != 0.0):
		_wet_shown = WetLook.wet
		for m: ShaderMaterial in _wet_roles:
			var r: Array = _wet_roles[m]
			m.set_shader_parameter("rough", lerpf(r[0], minf(r[0], r[1]), _wet_shown))


## The paint's roughness now (the checks read it): the first wet role's, or -1 for none.
func paint_rough() -> float:
	for m: ShaderMaterial in _wet_roles:
		return float(m.get_shader_parameter("rough"))
	return -1.0
