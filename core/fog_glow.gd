extends MultiMeshInstance3D
## A glow round every street lamp in the murk (Ada's design, Iteration 287, Part 12, the PC's ask
## (4); Windows 110). Rain and fog catch a lamp's light in the air round it, so a lit lamp in the
## weather is a soft round blur, not only a bright lens.
##
## One draw: a multimesh of camera-facing squares, one at each street lamp's lens of the near
## squares round the eye (their "Lamps" and "WayLamps" lights, which every built square already
## has, lit or not). Nothing is added to a square or to a kept piece (W8): the glow is this node's
## alone, laid again once a second while it is wanted. Its strength is night_look's `murk` (0 in
## clear: then nothing is drawn, W6) times whether the lamps are on; it fades out towards the
## weather's sight, where the fog hides everything anyway.
##
## The colour, size and strength are data: "lamp_glow", "lamp_glow_size", "lamp_glow_strength" in
## mods/base/looks/sky.json. Checked by `--skylook` (tools/sky_look.gd), S5.

const Daylight := preload("res://core/daylight.gd")

const MOST := 600            # glows at most
const EVERY := 1.0           # seconds between layings
const REACH := 420.0         # metres: no glow is laid further than this (or the sight + 60)

const SHADER := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform vec3 glow_color : source_color = vec3(1.0, 0.8, 0.55);
uniform float strength = 0.0;
uniform float reach = 400.0;       // metres: the glow is gone at this distance
varying float fade;

void vertex() {
	vec3 centre = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2] * size, vec4(centre, 1.0));
	float d = length(centre - CAMERA_POSITION_WORLD);
	fade = 1.0 - smoothstep(reach * 0.55, reach, d);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float core = pow(max(1.0 - r, 0.0), 2.4);
	ALBEDO = glow_color * core * strength * fade;
}
"""

var main: Node
var data: Dictionary = {}
var mat: ShaderMaterial
var strength := 0.0          # this frame's (for the check)
var laid := 0                # glows laid the last time
var _since := INF


func setup(main_node: Node, sky_data: Dictionary) -> void:
	main = main_node
	data = sky_data
	name = "FogGlow"
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shader := Shader.new()
	shader.code = SHADER
	mat = ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("glow_color", Color.from_string(str(data.get("lamp_glow", "#ffcf8a")), Color(1, 0.8, 0.55)))
	var quad := QuadMesh.new()
	quad.size = Vector2(1, 1)
	quad.material = mat
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = quad
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	custom_aabb = AABB(Vector3(-1e5, -1e4, -1e5), Vector3(2e5, 2e4, 2e5))
	visible = false


func _process(delta: float) -> void:
	var nl: Node = main.night_look if main else null
	var murk: float = nl.murk if nl else 0.0
	# By day a lamp's halo in bright fog is faint (P64, Windows 125: at noon in fog it glared):
	# "lamp_glow_day" of the strength in full daylight, all of it from dusk on.
	var lit: float = nl.light if nl else 0.0
	var by_day := lerpf(1.0, float(data.get("lamp_glow_day", 0.35)), smoothstep(0.3, 0.8, lit))
	strength = murk * float(data.get("lamp_glow_strength", 0.55)) * by_day * (1.0 if Daylight.lamps else 0.0)
	if strength <= 0.0:
		if visible:
			visible = false
			multimesh.visible_instance_count = 0
			laid = 0
		_since = INF
		return
	var keeper: Node = main.get("weather_keeper")
	var sight: float = float(keeper.seen.get("sight", 0.0)) if keeper else 0.0
	var reach := minf(REACH, sight + 60.0) if sight > 0.0 else REACH
	mat.set_shader_parameter("strength", strength)
	mat.set_shader_parameter("reach", reach)
	visible = true
	_since += delta
	if _since >= EVERY:
		_since = 0.0
		lay(reach)


## Lay a glow at every street lamp's lens within `reach` metres of the eye. Returns how many.
func lay(reach: float) -> int:
	var city: Node = main.city if main else null
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var eye: Vector3
	if cam:
		eye = cam.global_position
	elif main and main.local_player():
		eye = main.local_player().global_position
	else:
		return 0
	var size := float(data.get("lamp_glow_size", 3.2))
	var n := 0
	if city:
		for k: Vector2i in city._up:
			var cell = city._have(k)
			if not (cell is Dictionary) or cell.has("building"):
				continue
			var root = cell.get("root")
			if not (root is Node3D) or not is_instance_valid(root) or not (root as Node3D).visible:
				continue
			for body_name in ["Lamps", "WayLamps"]:
				var body: Node = root.get_node_or_null(body_name)
				if body == null:
					continue
				for child in body.get_children():
					if n >= MOST:
						break
					if child is OmniLight3D:
						var at: Vector3 = (child as OmniLight3D).global_position + Vector3(0, 0.3, 0)
						if at.distance_to(eye) <= reach:
							multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * size * 2.0), at))
							n += 1
	multimesh.visible_instance_count = n
	laid = n
	return n
