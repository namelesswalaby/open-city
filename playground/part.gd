extends "res://core/prop.gd"

var shell: Node3D
var far_mesh: MeshInstance3D
var home: Transform3D
var kind: String
var spec: Dictionary
var index: int
var broken := false
var config: Dictionary
var queued := false
var groups := {}
var speed_limit: float
var spin_limit: float
var return_squared: float
var floor_limit: float
var strength: float

func make(data_set: Dictionary, key: String, n: int, pose: Transform3D):
	config = data_set
	speed_limit = config.max_speed
	spin_limit = config.max_spin
	return_squared = config.return_radius * config.return_radius
	floor_limit = config.fall_limit
	kind = key
	spec = config.parts[key].duplicate()
	spec.id = "play:" + key
	index = n
	home = pose
	setup(spec, {"asleep": true, "xform": home})
	shell = preload("res://playground/skins.gd").dress(self)
	name = "Part%d" % n
	var mat := PhysicsMaterial.new()
	mat.friction = spec.get("friction", config.friction)
	mat.bounce = spec.get("bounce", config.bounce)
	physics_material_override = mat
	continuous_cd = spec.has("crush") or kind == "seat"
	if spec.has("crush"):
		strength = spec.crush
		max_contacts_reported = 6
	if spec.has("rim") or spec.has("turn"):
		for c in get_children():
			if c is CollisionShape3D or c is MeshInstance3D:
				c.free()
		if spec.has("rim"):
			rim()
		else:
			track()
		if not shell:
			batch_meshes()
	elif kind == "drum":
		for c in get_children():
			if c is Node3D:
				c.rotation.x = PI / 2
		if not shell:
			add_caps()
	if shell:
		for child in get_children():
			if child is GeometryInstance3D:
				child.free()
		add_child(shell)
		var near_mesh := shell.get_child(0) as MeshInstance3D
		near_mesh.visibility_range_end = config.detail_range
		near_mesh.visibility_range_end_margin = config.detail_margin
		far_mesh = MeshInstance3D.new()
		far_mesh.mesh = preload("res://playground/paint.gd").new().build(self)
		far_mesh.custom_aabb = near_mesh.transform * near_mesh.mesh.get_aabb()
		far_mesh.visibility_range_begin = config.detail_range
		far_mesh.visibility_range_begin_margin = config.detail_margin
		shell.add_child(far_mesh)

func add_caps():
	for side in [-1, 1]:
		var cap := CylinderMesh.new()
		cap.top_radius = spec.radius + config.clearance
		cap.bottom_radius = spec.radius + config.clearance
		cap.height = config.rail
		var m := MeshInstance3D.new()
		m.mesh = cap
		m.material_override = Look.mat(Color(config.rail_color))
		m.rotation.x = PI / 2
		m.position.z = side * (spec.height - config.rail + config.clearance) / 2
		add_child(m)

func resize_box(dim: Vector3):
	for c in get_children():
		if c is CollisionShape3D:
			c.shape.size = dim
		elif c is MeshInstance3D and c.mesh is BoxMesh:
			c.mesh.size = dim
	if shell:
		shell.scale = dim / size()

func size() -> Vector3:
	return Vector3(spec.size[0], spec.size[1], spec.size[2])

func cuboid(dim: Vector3, pose: Transform3D, color: Color):
	var shape := BoxShape3D.new()
	shape.size = dim
	var col := CollisionShape3D.new()
	col.shape = shape
	col.transform = pose
	add_child(col)
	if shell:
		return
	if not groups.has(color):
		groups[color] = []
	groups[color].append(pose.scaled_local(dim))

# A single draw per colour per compound body. Collision stays hollow.
func batch_meshes():
	for color in groups:
		var mesh := BoxMesh.new()
		mesh.material = Look.mat(color)
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = mesh
		batch.instance_count = groups[color].size()
		for i in batch.instance_count:
			batch.set_instance_transform(i, groups[color][i])
		var m := MultiMeshInstance3D.new()
		m.multimesh = batch
		add_child(m)
	groups.clear()

var puppet: NetBody

func _ready():
	if not multiplayer.is_server():
		# Guests only need these shapes for their selection ray.
		collision_layer = 2
		collision_mask = 0
		puppet = get_node("NetBody")
		puppet.set_physics_process(false)

# Fold the guest NetBody callback into this one. For unheld stock,
# interpolate the same replicated pose in a single transform write so
# Jolt only has to update one set of bounds. Keep the standard carry,
# latency and handback paths for everything else.
func _physics_process(delta: float):
	if holder or carried_here or _let_go_at or not _outbox.is_empty():
		super._physics_process(delta)
	if not puppet:
		return
	if carried_here or holder or Net.lag > 0.0 or rider:
		puppet._physics_process(delta)
		return
	puppet.seen_pos = puppet.net_pos
	puppet.seen_rot = puppet.net_rot
	var goal := Transform3D(Basis(puppet.seen_rot.normalized()),puppet.seen_pos)
	if transform != goal:
		transform = transform.interpolate_with(goal,1.0-exp(-float(config.glide)*delta))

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
	var pose := state.transform
	var linear := state.linear_velocity
	var spin := state.angular_velocity
	if (not pose.is_finite() or pose.origin.length_squared() > return_squared
			or pose.origin.y < floor_limit or not linear.is_finite() or not spin.is_finite()):
		queued = true
		get_parent().recover.call_deferred(index)
		return
	if linear.length_squared() > speed_limit * speed_limit:
		state.linear_velocity = linear.limit_length(speed_limit)
	if spin.length_squared() > spin_limit * spin_limit:
		state.angular_velocity = spin.limit_length(spin_limit)
	if not broken and strength > 0:
		var load := 0.0
		for k in state.get_contact_count():
			load += state.get_contact_impulse(k).length()
		if load > strength:
			queued = true
			get_parent().pending.push_back(index)
