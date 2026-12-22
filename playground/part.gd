extends "res://core/prop.gd"

var home: Transform3D
var kind: String
var spec: Dictionary
var index: int
var broken := false
var config: Dictionary
var queued := false

func make(data_set: Dictionary, key: String, n: int, pose: Transform3D):
	config = data_set
	kind = key
	spec = config.parts[key].duplicate()
	spec.id = "play:" + key
	index = n
	home = pose
	setup(spec, {"asleep": true, "xform": home})
	name = "Part%d" % n
	var mat := PhysicsMaterial.new()
	mat.friction = spec.get("friction", config.friction)
	mat.bounce = spec.get("bounce", config.bounce)
	physics_material_override = mat
	continuous_cd = true
	if spec.has("crush"):
		max_contacts_reported = 6
	if spec.has("rim") or spec.has("turn"):
		for c in get_children():
			if c is CollisionShape3D or c is MeshInstance3D:
				c.free()
		if spec.has("rim"):
			rim()
		else:
			track()
	elif kind == "drum":
		for c in get_children():
			if c is Node3D:
				c.rotation.x = PI / 2
		for side in [-1, 1]:
			var cap := CylinderMesh.new()
			cap.top_radius = spec.radius
			cap.bottom_radius = spec.radius
			cap.height = config.rail
			var m := MeshInstance3D.new()
			m.mesh = cap
			m.material_override = Look.mat(Color(config.rail_color))
			m.rotation.x = PI / 2
			m.position.z = side * (spec.height - config.rail) / 2
			add_child(m)

func size() -> Vector3:
	return Vector3(spec.size[0], spec.size[1], spec.size[2])

func cuboid(dim: Vector3, pose: Transform3D, color: Color):
	var shape := BoxShape3D.new()
	shape.size = dim
	var col := CollisionShape3D.new()
	col.shape = shape
	col.transform = pose
	add_child(col)
	var mesh := BoxMesh.new()
	mesh.size = dim
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = Look.mat(color)
	m.transform = pose
	add_child(m)

func rim():
	var count := int(config.rim_segments)
	var radius := size().x / 2
	var thick := float(spec.rim)
	for i in count:
		var rot := Basis(Vector3.BACK, TAU * i / count)
		var dim := Vector3(2 * radius * tan(PI / count), thick, size().z)
		cuboid(dim, Transform3D(rot, rot.y * (radius - thick / 2)), Color(spec.color))

# Centreline at a fraction of arc length. Local +Z runs down the track.
func station(t: float) -> Transform3D:
	var angle := deg_to_rad(spec.turn)
	if is_zero_approx(angle):
		return Transform3D(Basis.IDENTITY, Vector3.BACK * size().z * t)
	var a := angle * t
	return Transform3D(Basis(Vector3.UP, a), Vector3(1 - cos(a), 0, sin(a)) * size().z / angle)

func track():
	var count := int(config.curve_segments) if spec.turn else 1
	var rail := float(config.rail)
	for i in count:
		var pose := station((i + 0.5) / count - 0.5)
		var length := size().z / count
		cuboid(Vector3(size().x, rail, length), pose.translated_local(Vector3.DOWN * (size().y - rail) / 2), Color(spec.color))
		for side in [-1, 1]:
			var scale_z: float = 1.0 - side * deg_to_rad(spec.turn) * (size().x - rail) / (2 * size().z)
			var offset: Vector3 = Vector3.RIGHT * side * (size().x - rail) / 2
			cuboid(Vector3(rail, size().y, length * scale_z), pose.translated_local(offset), Color(config.rail_color))

func _integrate_forces(state: PhysicsDirectBodyState3D):
	if not multiplayer.is_server() or queued:
		return
	if not state.transform.is_finite() or state.transform.origin.length() > config.return_radius or state.transform.origin.y < config.fall_limit or not state.linear_velocity.is_finite() or not state.angular_velocity.is_finite():
		queued = true
		get_parent().recover.call_deferred(index)
		return
	state.linear_velocity = state.linear_velocity.limit_length(config.max_speed)
	state.angular_velocity = state.angular_velocity.limit_length(config.max_spin)
	if not broken and spec.has("crush"):
		var load := 0.0
		for k in state.get_contact_count():
			load += state.get_contact_impulse(k).length()
		if load > spec.crush:
			queued = true
			get_parent().fracture.call_deferred(index)
