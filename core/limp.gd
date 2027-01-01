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
var _brace: Dictionary = {}
var _targets := {}
var _strength := 0.0
var _still := 0.0
var _since_brace := 0.0
var _brace_steps := 1
var _last_at := Vector3.ZERO
var _last_up := Vector3.UP
static var _bracing := 0
var _contact: Dictionary = {}
var _travel := Vector3.ZERO
var _shown := {}
var _settled := false
var _getting_up := 0.0
var _rest_at := Vector3.ZERO
var _rest_up := Vector3.UP


# The skin rebuilds the chains from their joint angles after the physics
# bodies have moved. Check the rebuilt ends before they reach the screen.
class Contact extends Node:
	func _process(delta: float) -> void:
		get_parent().check_contact(delta)


func setup(f: Node3D, body: PhysicsBody3D) -> void:
	figure = f
	core = body
	name = "Limp"
	if figure != null and figure.drawn_here:
		var contact := Contact.new()
		contact.process_priority = 2
		add_child(contact)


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
	_begin_brace()
	_contact = figure.def.get("brace", {})
	_shown.clear()
	if core is RigidBody3D and not multiplayer.is_server() and figure.human != null:
		# The guest may receive the turn and the word "limp" together.
		# Start from the last skin, before the joints are made standing.
		var rig: Node3D = figure.human
		for key in rig.design.bounds:
			_shown[key] = rig.global_transform * rig.frames[rig.find_bone(key)]
	_getting_up = 0.0
	_settled = false
	_travel = Vector3.ZERO
	if core is RigidBody3D:
		_travel = core.linear_velocity
	elif not ignore.is_empty() and ignore[0] is CharacterBody3D:
		_travel = ignore[0].velocity
	_travel.y = 0.0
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
		if _brace.has(part_name):
			var angles: Array = _brace[part_name]
			var turn := Basis.from_euler(Vector3(angles[0], angles[1], angles[2]) * (PI / 180.0))
			var rest := above.global_basis.orthonormalized().transposed() * at.basis
			_targets[part_name] = [above, rest * turn]
	for part_name in pose:
		if bodies.has(part_name):
			var b: RigidBody3D = bodies[part_name]
			b.global_transform = pose[part_name][0]
			b.linear_velocity = pose[part_name][1]
			b.angular_velocity = pose[part_name][2]


## Only the nearby falls need a brace. A quiet body lets go, freeing a place
## for the next person. The trunk and the joint limits still run as usual.
func _begin_brace() -> void:
	var config: Dictionary = figure.def.get("brace", {})
	if config.is_empty() or _bracing >= int(config["most"]) or _unconscious():
		return
	# A body already laid flat across a gap has no fall to brace for.
	# Turning its legs into the edges can lever the trunk through the gap.
	if core is RigidBody3D and absf(core.global_basis.y.y) < float(config["laid_down"]):
		return
	if OS.get_cmdline_user_args().has("--tumble-break=brace"):
		return
	var camera := get_viewport().get_camera_3d()
	if camera and camera.global_position.distance_to(core.global_position) > float(config["near"]):
		return
	var speed := 0.0
	if core is RigidBody3D:
		speed = core.linear_velocity.length()
	elif not ignore.is_empty() and ignore[0] is CharacterBody3D:
		speed = ignore[0].velocity.length()
	_brace = config
	_strength = float(config["strength"]) * (1.0 - clampf(maxf(_fold, speed / float(config["full_at"])), 0.0, 1.0))
	_still = 0.0
	_since_brace = 0.0
	_brace_steps = maxi(1, int(config.get("street_steps", 1))) if core is RigidBody3D else 1
	_last_at = core.global_position
	_last_up = core.global_basis.y
	_bracing += 1


func _unconscious() -> bool:
	var actor := get_parent()
	return actor.get("dead") == true or actor.get("downed") == true or (actor.has_method("downed_now") and actor.downed_now())


func _release_brace() -> void:
	if not _brace.is_empty():
		_bracing -= 1
		_brace = {}
		_targets.clear()


func _exit_tree() -> void:
	_release_brace()


func _brace_step(delta: float) -> void:
	if _unconscious():
		_release_brace()
		return
	# Spread a crowd's turns over several steps. Between them Jolt
	# carries on with the spin the last turn gave the limb.
	_since_brace += delta
	if (Engine.get_physics_frames() + figure.pick) % _brace_steps != 0:
		return
	delta = _since_brace
	_since_brace = 0.0
	var up := core.global_basis.y
	var travel := core.global_position.distance_to(_last_at) + up.distance_to(_last_up)
	_last_at = core.global_position
	_last_up = up
	_still = _still + delta if travel < float(_brace["still"]) * delta else 0.0
	var fade := 1.0 - smoothstep(float(_brace["hold"]), float(_brace["hold"]) + float(_brace["fade"]), _still)
	if fade <= 0.0:
		_settled = true
		_rest_at = core.global_position
		_rest_up = up
		if not OS.get_cmdline_user_args().has("--tumble-break=settle"):
			for body: RigidBody3D in bodies.values():
				body.sleeping = true
		_release_brace()
		return
	for key in _targets:
		if not bodies.has(key) or (_give < float(_landing.get("give", 0.0)) and (key.begins_with("thigh") or key.begins_with("shin"))):
			continue
		var limb: RigidBody3D = bodies[key]
		if not is_instance_valid(_targets[key][0]):
			continue
		var above: PhysicsBody3D = _targets[key][0]
		var want: Basis = above.global_basis * _targets[key][1]
		if key.begins_with("upper_arm") and _travel.length_squared() > 0.0:
			var aim := _travel.normalized()
			var shoulder := limb.global_position
			var query := PhysicsRayQueryParameters3D.create(shoulder, shoulder + aim * float(_brace["wall"]), 1, [core.get_rid()])
			var hit := core.get_world_3d().direct_space_state.intersect_ray(query)
			if not hit.is_empty():
				aim = -hit.normal
			var reach := (want * Vector3.DOWN).lerp(aim, float(_brace["reach"])).normalized()
			var rest := above.global_basis * Vector3.DOWN
			var limit := deg_to_rad(float(figure.def["limp"][key]["swing"]))
			var axis := rest.cross(reach).normalized()
			if not axis.is_zero_approx():
				want = Basis(axis, minf(limit, rest.angle_to(reach))) * above.global_basis
		var error := (want * limb.global_basis.transposed()).get_rotation_quaternion()
		if error.w < 0.0:
			error = -error
		var spin := Vector3(error.x, error.y, error.z) * (2.0 * _strength)
		if above is RigidBody3D:
			spin += above.angular_velocity
		limb.angular_velocity = limb.angular_velocity.lerp(spin, fade * minf(1.0, _strength * delta))


## The feet are still taking the weight. Keep the knees under the hips
## through the compression, then let the joints carry the rest of the fall.
func _physics_process(delta: float) -> void:
	if active and _settled:
		var change := core.global_position.distance_to(_rest_at) + core.global_basis.y.distance_to(_rest_up)
		if change > float(_contact["wake"]):
			_settled = false
			for body: RigidBody3D in bodies.values():
				body.sleeping = false
	if active and not _brace.is_empty():
		_brace_step(delta)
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


func check_contact(_delta: float) -> void:
	if _contact.is_empty() or (not active and _getting_up <= 0.0) or figure == null or not figure.is_visible_in_tree() or not figure._coming.is_empty():
		return
	_getting_up = maxf(0.0, _getting_up - _delta)
	var rig: Node3D = figure.human
	if rig == null or rig.pose_only or not figure.lost.is_empty():
		return
	var space := core.get_world_3d().direct_space_state
	var skip := [core.get_rid()]
	for other in ignore:
		skip.append(other.get_rid())
	var world := rig.global_transform
	if _settled and not _shown.is_empty() and not OS.get_cmdline_user_args().has("--tumble-break=settle"):
		for key in _shown:
			rig.frames[rig.find_bone(key)] = world.affine_inverse() * _shown[key]
		rig.apply_pose(rig.frames)
		return
	var changed := false
	for key in ["thigh_l", "thigh_r", "upper_l", "upper_r", "shin_l", "shin_r", "fore_l", "fore_r", "head"]:
		var index: int = rig.find_bone(key)
		var bone: Transform3D = world * rig.frames[index]
		var box: AABB = rig.design.bounds[key]
		var end: String = key
		if key.begins_with("thigh") or key.begins_with("upper"):
			end = ("shin" if key.begins_with("thigh") else "fore") + key.right(2)
		elif key != "head":
			end = ("shoe" if key.begins_with("shin") else "hand") + key.right(2)
		var tip: Transform3D = world * rig.frames[rig.find_bone(end)]
		var end_box: AABB = rig.design.bounds[end]
		var point := tip * end_box.get_center()
		var ray := PhysicsRayQueryParameters3D.create(point + Vector3.UP, point - Vector3.UP, 1, skip)
		var hit := space.intersect_ray(ray)
		var wall := PhysicsRayQueryParameters3D.create(bone.origin, point + (point - bone.origin).normalized() * end_box.size.length(), 1, skip)
		var side := space.intersect_ray(wall)
		if not side.is_empty() and absf(side.normal.y) < 0.5:
			hit = side
		if hit.is_empty():
			continue
		var normal: Vector3 = hit.normal
		var base: Vector3 = hit.position
		var low := INF
		for corner in 8:
			low = minf(low, normal.dot(bone * box.get_endpoint(corner) - base))
			low = minf(low, normal.dot(tip * end_box.get_endpoint(corner) - base))
		var depth := float(_contact["clearance"]) - low
		if depth <= 0.0:
			continue
		var along := point - bone.origin
		var axis := along.cross(normal).normalized()
		var turn := Basis.IDENTITY
		if not axis.is_zero_approx():
			var angle := asin(clampf(normal.dot(along.normalized()), -1.0, 1.0))
			var goal := asin(clampf((normal.dot(along) + depth) / along.length(), -1.0, 1.0))
			turn = Basis(axis, goal - angle)
		var shift := Transform3D(turn, bone.origin - turn * bone.origin)
		var corrected := shift * bone
		var corrected_tip := shift * tip
		var left := 0.0
		for corner in 8:
			left = maxf(left, -normal.dot(corrected * box.get_endpoint(corner) - base))
			left = maxf(left, -normal.dot(corrected_tip * end_box.get_endpoint(corner) - base))
		shift.origin += normal * left
		rig.frames[index] = world.affine_inverse() * shift * bone
		rig.frames[rig.find_bone(end)] = world.affine_inverse() * shift * tip
		if end.begins_with("shin") or end.begins_with("fore"):
			var last: int = rig.find_bone(("shoe" if end.begins_with("shin") else "hand") + key.right(2))
			rig.frames[last] = world.affine_inverse() * shift * world * rig.frames[last]
		changed = true
	# A joint can change contact faces in a single step. Carry its last
	# drawn orientation into the new one instead of snapping to the face.
	for key in rig.design.bounds:
		var index: int = rig.find_bone(key)
		var pose: Transform3D = world * rig.frames[index]
		if _shown.has(key):
			var old: Transform3D = _shown[key]
			var centre: Vector3 = rig.design.bounds[key].get_center()
			var move := (pose * centre).distance_to(old * centre)
			var speed := float(_contact["speed"])
			if core is RigidBody3D and not multiplayer.is_server():
				speed = float(_contact["guest_speed"])
			var travel := speed * _delta
			if core is RigidBody3D and not multiplayer.is_server():
				# A delayed packet can include a whole turn. Limit both the
				# joint and its far end, even after a long frame.
				travel = minf(travel, float(_contact["guest_step"]))
				move = maxf(move, pose.origin.distance_to(old.origin))
				var box: AABB = rig.design.bounds[key]
				for i in 8:
					var corner := box.get_endpoint(i)
					move = maxf(move, (pose * corner).distance_to(old * corner))
			if move > travel:
				pose = old.interpolate_with(pose, travel / move)
				rig.frames[index] = world.affine_inverse() * pose
				changed = true
		_shown[key] = pose
	if not active and core is RigidBody3D and not rig.rise_from.is_empty():
		_plant_foot(rig, space, skip)
		for key in ["thigh_l", "thigh_r", "shin_l", "shin_r", "shoe_l", "shoe_r"]:
			_shown[key] = world * rig.frames[rig.find_bone(key)]
	if changed:
		rig.apply_pose(rig.frames)


## As the trunk rights itself the ankle can be carried up before the
## knee has tucked under it. Keep the nearer shoe on its own tread.
func _plant_foot(rig: Node3D, space: PhysicsDirectSpaceState3D, skip: Array) -> void:
	var low := INF
	var foot := ""
	for key in ["shoe_l", "shoe_r"]:
		var at: Vector3 = rig.global_transform * rig.pos(key)
		var ray := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN, 1, skip)
		var hit := space.intersect_ray(ray)
		if hit.is_empty():
			continue
		var box: AABB = rig.design.bounds[key]
		var gap := at.y - float(hit.position.y) + box.position.y
		if gap < low:
			low = gap
			foot = key
	if foot.is_empty() or low <= 0.0:
		return
	var index: int = rig.find_bone(foot)
	rig.frames[index].origin -= rig.global_basis.inverse() * Vector3.UP * low
	rig.legs(rig.pos("hips"), rig.frames[rig.find_bone("hips")].basis)
	rig.apply_pose(rig.frames)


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
	if blend > 0.0 and not _shown.is_empty():
		_getting_up = float(_contact["recovery"])
	_settled = false
	_from.clear()
	for part_name in _order:
		if figure.parts.has(part_name):
			_from[part_name] = figure.parts[part_name].transform
	_clear()
	_blend_time = maxf(blend, 0.01)
	_blend = _blend_time


func _clear() -> void:
	_release_brace()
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
