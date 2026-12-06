extends Node3D
## Water falling over a weir or a dam's crest: the glassy sheet, the foam at its foot and the
## spray, laid along the crest's line. First used for the mill village's dam (art/mill_dam.py,
## whose record gives the crest's line; DEVLOG, Windows 70). Put the node at the dam's zero and
## give it the crest, in the dam's own space; water falls towards +z.
##     crest     the crest's line, (x, z) points, west to east
##     height    the crest's height over the water below (the drop)
##     throw     how far downstream the sheet lands from the crest (an ogee face carries it)
## Everything that describes one fall is an export, so a block scene sets its own.

const SHADER := preload("res://core/falls.gdshader")

@export var crest: PackedVector2Array = PackedVector2Array()
@export var height := 2.7
@export var throw := 2.6
@export var foam_length := 9.0
@export var water := Color(0.30, 0.34, 0.26, 0.82)
@export var white := Color(0.93, 0.95, 0.94, 0.95)
@export var spray := true
@export var rows := 10                  # rows down the sheet

var sheet: MeshInstance3D
var foam: MeshInstance3D
var mist: GPUParticles3D


func _ready() -> void:
	if crest.size() < 2:
		push_warning("Falls %s: no crest line, nothing to draw." % name)
		return
	sheet = _strip(false)
	foam = _strip(true)
	if spray:
		mist = _spray()


## Where the sheet is at fraction t of its fall (0 at the crest, 1 at its foot), for a crest
## point: falling as a thrown body does, out over the face and down.
func at(p: Vector2, t: float) -> Vector3:
	var d := sqrt(t)                    # out fast at first, then nearly straight down
	return Vector3(p.x, height * (1.0 - t * t), p.y + 0.15 + throw * d)


func _strip(is_foam: bool) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := PackedFloat32Array([0.0])
	for i in range(1, crest.size()):
		along.append(along[i - 1] + crest[i].distance_to(crest[i - 1]))
	var total := along[along.size() - 1]
	var n := rows if not is_foam else 4
	for i in crest.size():
		for r in n + 1:
			var t := float(r) / n
			var v: Vector3
			if is_foam:
				var foot := at(crest[i], 1.0)
				v = Vector3(foot.x, 0.04, foot.z - 0.6 + (foam_length + 0.6) * t)
			else:
				v = at(crest[i], t)
			st.set_uv(Vector2(along[i] / maxf(total, 0.01) * total / 64.0, t))
			st.set_normal(Vector3.UP if is_foam else Vector3(0, 0.3, 1).normalized())
			st.add_vertex(v)
	for i in crest.size() - 1:
		for r in n:
			var a := i * (n + 1) + r
			var b := a + n + 1
			st.add_index(a)
			st.add_index(b)
			st.add_index(a + 1)
			st.add_index(a + 1)
			st.add_index(b)
			st.add_index(b + 1)
	var m := MeshInstance3D.new()
	m.name = "Foam" if is_foam else "Sheet"
	m.mesh = st.commit()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("water", water)
	mat.set_shader_parameter("white", white)
	mat.set_shader_parameter("foam", 1.0 if is_foam else 0.0)
	mat.set_shader_parameter("streaks", 90.0 * total / 64.0)
	m.material_override = mat
	add_child(m)
	return m


func _spray() -> GPUParticles3D:
	var a := at(crest[0], 1.0)
	var b := at(crest[crest.size() - 1], 1.0)
	var p := GPUParticles3D.new()
	p.name = "Spray"
	p.amount = int(clampf(a.distance_to(b) * 6.0, 32, 600))
	p.lifetime = 1.6
	p.position = (a + b) * 0.5 + Vector3(0, 0.2, 0.6)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(absf(b.x - a.x) * 0.5, 0.2, maxf(absf(b.z - a.z) * 0.5, 0.6))
	pm.direction = Vector3(0, 1, 0.6)
	pm.spread = 35.0
	pm.initial_velocity_min = 0.8
	pm.initial_velocity_max = 2.2
	pm.gravity = Vector3(0, -1.2, 0)
	pm.scale_min = 0.8
	pm.scale_max = 2.0
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.35))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	pm.color_ramp = ramp
	p.process_material = pm
	var quad := QuadMesh.new()
	quad.size = Vector2(1.2, 1.2)
	var qm := StandardMaterial3D.new()
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qm.vertex_color_use_as_albedo = true
	qm.albedo_color = white
	quad.material = qm
	p.draw_pass_1 = quad
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


## For checks: the sheet's highest and lowest point, in this node's space.
func sheet_span() -> Vector2:
	if sheet == null:
		return Vector2(-1, -1)
	var aabb := sheet.mesh.get_aabb()
	return Vector2(aabb.position.y + aabb.size.y, aabb.position.y)
