extends Node
## Limp bodies (ragdolls).
##
## A figure's trunk stays on the body it belongs to: the one solid shape the host moves and
## shares, which is what cars hit and bullets find. Its head, arms and legs let go. Each
## becomes a small physics body of its own, hung by a joint where the model's joint is, and
## falls, swings and drapes over things as physics says.
##
## That happens separately on every machine. Limbs are for looking at; only the body they
## hang from is shared. So two players see the same person lying in the same place, with
## the arms a little differently arranged, and nothing extra crosses the network except
## the one word "limp".
##
## The figure file says which parts go limp and how far each joint moves:
##     "limp": { "head":        { "swing": 35, "twist": 25, "mass": 4 },
##               "upper_arm_l": { "swing": 80, "twist": 35, "mass": 2 },
##               "forearm_l":   { "hinge": [-140, 0], "mass": 1.5 },
##               "shin_l":      { "hinge": [0, 140], "mass": 4 } }
##   swing, twist   a ball joint: how far it tips any way, and how far it turns about its
##                  own length (degrees)
##   hinge          an elbow or a knee: [least, most] it folds about the part's side-to-side
##                  axis, measured from straight (degrees; the same way round as the angles
##                  under "knees" and "poses" in the figure file)
##   mass           kilograms (default 2)
##   along          which way the part points from its joint: "down" (default) or "up" (a head)
## A part not listed stays rigid with whatever it hangs from. A part that is cut off while
## limp simply stops being simulated; the figure drops it as a loose piece as usual.
##
##     const Limp := preload("res://core/limp.gd")
##     var limp := Limp.new()
##     add_child(limp)
##     limp.setup(figure, body)      # body: the PhysicsBody3D the figure rides on
##     limp.start()                  # go limp
##     limp.stop()                   # pull itself together (blends back over a moment)

const HINGE_TURN := -1.0          # the physics hinge counts its angle the other way round from the figure file (found by tools/limp.gd)

var figure: Node3D
var core: PhysicsBody3D
var ignore: Array = []            # other bodies the loose parts pass through (a player's own standing shape)
var active := false
var bodies: Dictionary = {}       # part name -> RigidBody3D
var _joints: Dictionary = {}      # part name -> Joint3D
var _order: Array = []            # limp parts, each after the part it hangs from
var _from: Dictionary = {}        # part name -> where it was (relative to its parent) when it got up
var _grown: Dictionary = {}       # part name -> how much bigger than the model this figure's part is (a body cannot be stretched, so the part is)
var _blend := 0.0
var _blend_time := 0.35
var _fold := 0.0
var _give := 0.0
var _landing: Dictionary = {}


func setup(f: Node3D, body: PhysicsBody3D) -> void:
	figure = f
	core = body
	name = "Limp"


## True if this figure's file describes any limp parts.
func can() -> bool:
	return figure != null and core != null and not figure.def.get("limp", {}).is_empty()


## `pose` (core/stagger.gd, item 687b-1): part name -> [its world transform, speed, spin] where a
## powered body left it. The bodies and joints are made standing as always, then put there.
func start(pose: Dictionary = {}, impact := 0.0) -> void:
	if active or not can() or not core.is_inside_tree():
		return
	var spec: Dictionary = figure.def["limp"]
	active = true
	_fold = impact
	_give = 0.0
	_landing = preload("res://core/movement.gd").conf()["fall"].get("landing", {}) if impact > 0.0 else {}
	preload("res://core/foley.gd").watch(core, "body")      # heard as it meets the ground (card S01), on every machine
	_blend = 0.0
	figure.limp = true
	if figure.human != null:
		figure.human.begin_fall()
		figure._model.position.y = 0.0
	# Stand straight first: a joint measures how far it may fold from the pose it is made in.
	for part_name in figure.parts:
		figure.parts[part_name].transform = figure.rest_of(part_name)
	_order.clear()
	for n in figure.find_children("*", "Node3D", true, false):       # listed with parents first
		if spec.has(str(n.name)) and figure.parts.has(str(n.name)):
			_order.append(str(n.name))
	for part_name in _order:
		var part: Node3D = figure.parts[part_name]
		var s: Dictionary = spec[part_name]
		var grown := part.global_basis.get_scale()
		_grown[part_name] = grown
		var at := part.global_transform.orthonormalized()
		var body := RigidBody3D.new()
		body.name = part_name
		body.mass = float(s.get("mass", 2.0))
		body.collision_layer = 0          # nothing looks for it (shots find the part through the figure)...
		body.collision_mask = 1           # ...but it lies on the ground and cars push it about
		body.angular_damp = 2.5
		body.linear_damp = 0.2
		body.continuous_cd = true
		var mi := part as MeshInstance3D
		var box := mi.mesh.get_aabb() if mi and mi.mesh else AABB(Vector3(-0.05, -0.3, -0.05), Vector3(0.1, 0.3, 0.1))
		if figure.human != null:
			box = figure.human.limp_boxes.get(part_name, box)
		var shape := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = (box.size * grown * 0.85).max(Vector3(0.05, 0.05, 0.05))
		shape.shape = bs
		shape.position = box.get_center() * grown
		body.add_child(shape)
		add_child(body)
		body.global_transform = at
		body.add_collision_exception_with(core)
		for other in ignore:
			body.add_collision_exception_with(other)
		if core is RigidBody3D:           # carry on the way the body was going
			body.linear_velocity = core.linear_velocity + core.angular_velocity.cross(at.origin - core.global_position)
			body.angular_velocity = core.angular_velocity
		bodies[part_name] = body
		# What it hangs from: the nearest limp part above it, or the trunk.
		var above: PhysicsBody3D = core
		var up: Node = part.get_parent()
		while up != null and up != figure:
			if bodies.has(str(up.name)):
				above = bodies[str(up.name)]
				break
			up = up.get_parent()
		var joint: Joint3D
		if s.has("hinge"):
			var hinge := HingeJoint3D.new()
			var limits: Array = s["hinge"]
			hinge.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true)
			var a := deg_to_rad(float(limits[0])) * HINGE_TURN
			var b := deg_to_rad(float(limits[1])) * HINGE_TURN
			hinge.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, minf(a, b))
			hinge.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, maxf(a, b))
			joint = hinge
			add_child(joint)
			# A hinge turns about its own Z: point that along the part's side-to-side (X) axis.
			joint.global_transform = Transform3D(at.basis * Basis(Vector3.UP, PI * 0.5), at.origin)
		else:
			var ball := ConeTwistJoint3D.new()
			ball.swing_span = deg_to_rad(float(s.get("swing", 60.0)))
			ball.twist_span = deg_to_rad(float(s.get("twist", 20.0)))
			joint = ball
			add_child(joint)
			# A ball joint twists about its own X: point that along the limb.
			var turn := PI * 0.5 if str(s.get("along", "down")) == "up" else -PI * 0.5
			joint.global_transform = Transform3D(at.basis * Basis(Vector3.BACK, turn), at.origin)
		joint.node_a = joint.get_path_to(above)
		joint.node_b = joint.get_path_to(body)
		_joints[part_name] = joint
	for part_name in pose:
		if bodies.has(part_name):
			var b: RigidBody3D = bodies[part_name]
			b.global_transform = pose[part_name][0]
			b.linear_velocity = pose[part_name][1]
			b.angular_velocity = pose[part_name][2]


## The feet are still taking the weight. Keep the knees under the hips
## through the compression, then let the joints carry the rest of the fall.
func _physics_process(delta: float) -> void:
	if not active or _fold <= 0.0 or _give >= float(_landing["give"]):
		return
	_give += delta
	var duration := float(_landing["give"])
	var bend := deg_to_rad(float(_landing["knee"])) * _fold * smoothstep(0.0, duration, _give)
	for side in ["_l", "_r"]:
		var thigh: RigidBody3D = bodies.get("thigh" + side)
		var shin: RigidBody3D = bodies.get("shin" + side)
		if thigh and shin:
			var hip: Node3D = figure.parts["thigh" + side]
			var socket := hip.get_parent() as Node3D
			var top: Transform3D = socket.global_transform * figure.rest_of("thigh" + side)
			var axis := top.basis.x.normalized()
			var turn := Basis(axis, -bend * 0.5)
			thigh.global_transform = Transform3D(turn * top.basis.orthonormalized(), top.origin)
			var knee: Vector3 = thigh.global_transform * (figure.rest_of("shin" + side).origin * _grown["shin" + side])
			shin.global_transform = Transform3D(Basis(axis, bend) * thigh.global_basis, knee)
			thigh.angular_velocity = Vector3.ZERO
			shin.angular_velocity = Vector3.ZERO


## A guest's core was put at a fresh network position, `before` being where it was (core/net_body.gd). The
## limbs are bodies of their own and do not go with it: each is put where it was relative to the core.
func follow_snap(before: Transform3D) -> void:
	if not active or OS.get_cmdline_user_args().has("--limp-break=left"):     # (made fault: the limbs stay where they were)
		return
	var after := core.global_transform
	var turn := after.basis.orthonormalized() * before.basis.orthonormalized().transposed()
	var shift := Transform3D(turn, after.origin - turn * before.origin)
	for part in bodies.values():
		if not is_instance_valid(part) or part.is_queued_for_deletion():
			continue
		var limb: RigidBody3D = part
		var velocity := limb.linear_velocity
		var spin := limb.angular_velocity
		limb.global_transform = shift * limb.global_transform
		limb.linear_velocity = turn * velocity
		limb.angular_velocity = turn * spin


## Stop being limp. The limbs go back to where the figure holds them over `blend` seconds.
func stop(blend: float = 0.35) -> void:
	if not active:
		return
	active = false
	_from.clear()
	for part_name in _order:
		if figure.parts.has(part_name):
			_from[part_name] = figure.parts[part_name].transform
	_clear()
	_blend_time = maxf(blend, 0.01)
	_blend = _blend_time


func _clear() -> void:
	for part_name in _joints:
		_joints[part_name].queue_free()
	for part_name in bodies:
		bodies[part_name].queue_free()
	_joints.clear()
	bodies.clear()


func _process(delta: float) -> void:
	if figure == null:
		return
	if active:
		# Each part is drawn where its body is. Parents first, so a child lands where it should.
		for part_name in _order:
			if not bodies.has(part_name):
				continue
			if not figure.parts.has(part_name):      # cut off: let go of it
				bodies[part_name].queue_free()
				bodies.erase(part_name)
				if _joints.has(part_name):
					_joints[part_name].queue_free()
					_joints.erase(part_name)
				continue
			var body: RigidBody3D = bodies[part_name]
			figure.parts[part_name].global_transform = Transform3D(body.global_basis * Basis.from_scale(_grown.get(part_name, Vector3.ONE)), body.global_position)
	elif _blend > 0.0:
		_blend -= delta
		var t := clampf(1.0 - _blend / _blend_time, 0.0, 1.0)
		t = t * t * (3.0 - 2.0 * t)
		for part_name in _from:
			if figure.parts.has(part_name):
				figure.parts[part_name].transform = (_from[part_name] as Transform3D).interpolate_with(figure.rest_of(part_name), t)
		if _blend <= 0.0:
			figure.limp = false
			if figure.human != null:
				# Undo the fitted anchors before the named action parts run again.
				for key in figure.human.limp_rest:
					if figure.parts.has(key):
						figure.parts[key].transform = figure.rest_of(key)


## For tests: how far each hinge is folded right now, in degrees, the way the figure file counts.
func hinge_angles() -> Dictionary:
	var out: Dictionary = {}
	for part_name in _joints:
		if _joints[part_name] is HingeJoint3D and figure.parts.has(part_name):
			var part: Node3D = figure.parts[part_name]
			# Turning about X by an angle a takes the part's up axis to (0, cos a, sin a) as its parent sees it.
			var rel: Basis = (part.get_parent() as Node3D).global_basis.orthonormalized().inverse() * part.global_basis.orthonormalized()
			out[part_name] = snappedf(rad_to_deg(atan2(rel.y.z, rel.y.y)), 0.1)
	return out
