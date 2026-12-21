extends Node
## Item 687b-1: one person's powered body, the active ragdoll in play (core/stagger.gd uses it; off
## unless the host's rule base:active_ragdoll is on). The controller of item 687a, ported from the test
## scene's class Powered (tools/active_ragdoll.gd at eeb5bc2b4, lines 330-926), its formulas unchanged:
## every part a physics body hung from the part above by a Generic6DOFJoint3D whose angular springs
## pull it back to standing; the hips held upright and the feet stepping under the weight through the
## joints' torques ("control"). Left out from the bench's class: a printed line in take_control and the
## record of what the parts lean on (_note_leaning); its trace stays, off. The test scene keeps its
## own copy while 687a is tuned. Numbers: the rule file's "controller"
## (mods/base/rules/active_ragdoll.json), a copy of tools/active_ragdoll.json's.

var person: Node3D
var figure: Node3D
var conf: Dictionary
var bodies: Dictionary = {}       # part name -> RigidBody3D
var joints: Dictionary = {}       # part name -> Generic6DOFJoint3D
var order: Array = []
var grown: Dictionary = {}
var springs_on := true
var trying := true
var stand_h := 0.0
var script_usec := 0
var eq: Dictionary = {}           # part name -> {"x": rad, "z": rad}: where each spring pulls (0 is standing)
var share: Dictionary = {}        # part name -> the share of its strength now
var stepping_on := true
var steps := 0                    # steps taken
var landed_off := []              # each step: how far the foot landed from where the leg was sent (m)
var outrun := 0.0                 # the most the weight ran beyond what a leg reaches (m)
var _step := {}                   # the step under way: side, target, phase, t
var _loose_t := 0.0               # seconds the waist and arms stay loose
var _calm_t := 0.0
var _last_side := ""
var controlled := false           # part 3: the real controller (joint torques only), not the stand-in
var trace := false                # --ar-trace: print the controller's numbers six times a second
var dbg := {}
var _t_alive := 0.0
var half_width := 0.1             # half the stance, the feet's distance from the middle (m)
var _sole_y := {}                 # each foot's sole height when standing (the ground under it)
var _since_step := 9.0
var leg_len := 0.9
var foot_at := {}                 # "_l"/"_r" -> the foot's sole in its shin's own space
var _heading := Vector3.ZERO      # the way the hips faced when the controller took them (yaw_kp, yaw_kd)
var leaned := {}                  # what besides the ground a part touched (2026-12-21: shoved into the back at the region's spawn, the person fell onto a lamp post): "collider name" -> "part at height"
var _spot0 := Vector3.ZERO        # where the hips stood when built
var no_toe_lift := false          # --ar-break=toes: the swinging foot hangs at rest under its shin, as before 2026-12-21
var least_clear := INF            # the lowest the swinging foot's lowest corner came, from a tenth of a step in to its landing (m)

func build(p: Node3D, c: Dictionary, springs: bool, with_feet := false) -> void:
	person = p
	conf = c
	springs_on = springs
	figure = person.get("figure")
	person.freeze = true                  # the person's own body stands aside: the parts carry them now
	person.collision_layer = 0
	person.collision_mask = 0
	person.set_physics_process(false)
	figure.limp = true
	if figure.human != null:
		figure.human.begin_fall()
		figure._model.position.y = 0.0
	for part_name in figure.parts:
		figure.parts[part_name].transform = figure.rest_of(part_name)
	var spec: Dictionary = conf["parts"]
	for n in figure.find_children("*", "Node3D", true, false):       # parents first
		if spec.has(str(n.name)) and figure.parts.has(str(n.name)):
			order.append(str(n.name))
	for part_name in order:
		var part: Node3D = figure.parts[part_name]
		var s: Dictionary = spec[part_name]
		grown[part_name] = part.global_basis.get_scale()
		var at := part.global_transform.orthonormalized()
		var body := RigidBody3D.new()
		body.name = "AR_" + part_name
		body.mass = float(s.get("mass", 2.0))
		body.collision_layer = 0
		body.collision_mask = 1
		body.continuous_cd = true
		body.contact_monitor = true
		body.max_contacts_reported = 8
		body.angular_damp = 0.5
		var mi := part as MeshInstance3D
		var box := mi.mesh.get_aabb() if mi and mi.mesh else AABB(Vector3(-0.12, -0.12, -0.09), Vector3(0.24, 0.24, 0.18))
		if figure.human != null and figure.human.limp_boxes.has(part_name):
			box = figure.human.limp_boxes[part_name]
		elif part_name == "torso":
			box = AABB(Vector3(-0.17, 0.0, -0.11), Vector3(0.34, 0.5, 0.22))
		elif part_name == "hips":
			box = AABB(Vector3(-0.17, -0.12, -0.11), Vector3(0.34, 0.2, 0.22))
		var shape := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = (box.size * grown[part_name] * 0.85).max(Vector3(0.05, 0.05, 0.05))
		shape.shape = bs
		shape.position = box.get_center() * grown[part_name]
		body.add_child(shape)
		add_child(body)
		body.global_transform = at
		if part_name.begins_with("shin"):
			var pm := PhysicsMaterial.new()
			pm.friction = float(conf.get("feet_friction", 1.0))
			body.physics_material_override = pm
		bodies[part_name] = body
	if with_feet and figure.human != null:
		_make_feet()
	for a in bodies:
		for b in bodies:
			if a < b:
				bodies[a].add_collision_exception_with(bodies[b])
	for part_name in order:
		if part_name == "hips":
			continue
		var above: RigidBody3D = null
		var up: Node = figure.parts[part_name].get_parent()
		while up != null and up != figure:
			if bodies.has(str(up.name)):
				above = bodies[str(up.name)]
				break
			up = up.get_parent()
		if above == null:
			above = bodies["hips"]
		_joint(part_name, above, spec[part_name])
	for side in ["_l", "_r"]:
		if bodies.has("foot" + side):
			_joint("foot" + side, bodies["shin" + side], conf["feet"]["ankle"])
	stand_h = bodies["hips"].global_position.y
	_spot0 = bodies["hips"].global_position
	for side in ["_l", "_r"]:
		var sole_body: RigidBody3D = bodies.get("foot" + side, bodies["shin" + side])
		var cs: CollisionShape3D = sole_body.get_child(0)
		foot_at[side] = cs.position + Vector3.DOWN * (cs.shape as BoxShape3D).size.y * 0.5
	leg_len = bodies["thigh_l"].global_position.y - foot("_l").y
	half_width = absf((bodies["thigh_l"].global_position - bodies["thigh_r"].global_position).dot(bodies["hips"].global_basis.x)) * 0.5
	for side in ["_l", "_r"]:
		_sole_y[side] = foot(side).y

## Part 3: the hips' springs about X and Z give way to the controller's torques; their twist stays.
func take_control() -> void:
	controlled = true
	if bool(conf["control"].get("keep_hip_springs", false)):
		return                    # the springs stay as the legs' own stiffness; the torques come on top
	for side in ["_l", "_r"]:
		var j: Generic6DOFJoint3D = joints["thigh" + side]
		j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, 0.0)
		j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, 0.0)
		j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, 0.0)
		j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, 0.0)

func _joint(part_name: String, above: RigidBody3D, s: Dictionary) -> void:
	var body: RigidBody3D = bodies[part_name]
	var j := Generic6DOFJoint3D.new()
	add_child(j)
	# The joint's axes are the part's own: X side to side, Y along the limb, Z forward.
	j.global_transform = body.global_transform
	var lim := {}
	if s.has("hinge"):
		var h: Array = s["hinge"]
		var a := -deg_to_rad(float(h[0]))       # the joint counts the other way round (A1)
		var b := -deg_to_rad(float(h[1]))
		lim = {"x": [minf(a, b), maxf(a, b)], "y": [0.0, 0.0], "z": [0.0, 0.0]}
	else:
		var sw := deg_to_rad(float(s.get("swing", 45.0)))
		var tw := deg_to_rad(float(s.get("twist", 20.0)))
		var sp := deg_to_rad(float(s.get("spread", s.get("swing", 45.0))))
		lim = {"x": [-sw, sw], "y": [-tw, tw], "z": [-sp, sp]}
	for ax in ["x", "y", "z"]:
		j.set("angular_limit_" + ax + "/enabled", true)
		j.set("angular_limit_" + ax + "/lower_angle", lim[ax][0])
		j.set("angular_limit_" + ax + "/upper_angle", lim[ax][1])
	joints[part_name] = j
	set_strength(part_name, 1.0 if springs_on else 0.0)
	j.node_a = j.get_path_to(above)
	j.node_b = j.get_path_to(body)

func set_strength(part_name: String, amount: float) -> void:
	share[part_name] = amount
	var j: Generic6DOFJoint3D = joints[part_name]
	var s: Dictionary = conf["parts"][part_name]
	var k := float(s.get("stiffness", 100.0)) * amount
	var d := float(s.get("damping", 5.0)) * maxf(amount, 0.05)
	var at: Dictionary = eq.get(part_name, {})
	for setter in ["x", "y", "z"]:
		j.call("set_flag_" + setter, Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, k > 0.0)
		j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, k)
		j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, d)
		j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_EQUILIBRIUM_POINT, float(at.get(setter, 0.0)))

## Where a joint's spring pulls, about its own X (forward and back) and Z (out to the side), in
## radians the way the part turns (the joint counts the other way round, A1).
func set_target(part_name: String, about_x: float, about_z: float) -> void:
	eq[part_name] = {"x": -about_x, "z": -about_z}
	var j: Generic6DOFJoint3D = joints[part_name]
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_EQUILIBRIUM_POINT, -about_x)
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_EQUILIBRIUM_POINT, -about_z)

## A foot's sole, in the world.
func foot(side: String) -> Vector3:
	return (bodies.get("foot" + side, bodies["shin" + side]) as RigidBody3D).global_transform * foot_at[side]

## A foot of its own under each shin (item 687, 2026-12-19: "Build foot and ankle"), for the controller:
## the shin keeps only its own box, and the shoe becomes a body hung from it at the ankle, where the
## rig puts the shoe (0.41 of the leg below the knee). The drawn shoe still rides on the shin.
func _make_feet() -> void:
	var b: Dictionary = figure.human.design["bounds"]
	var lg := float(figure.human.leg)
	var fc: Dictionary = conf["feet"]
	for side in ["_l", "_r"]:
		var shin: RigidBody3D = bodies["shin" + side]
		var g: Vector3 = grown["shin" + side]
		var shin_box: AABB = b["shin" + side]
		var cs: CollisionShape3D = shin.get_child(0)
		(cs.shape as BoxShape3D).size = (shin_box.size * g * 0.85).max(Vector3(0.05, 0.05, 0.05))
		cs.position = shin_box.get_center() * g
		var shoe: AABB = b["shoe" + side]
		shoe.position.y -= 0.41 * lg
		var ankle_local := Vector3.DOWN * 0.41 * lg * g.y
		var fb := RigidBody3D.new()
		fb.name = "AR_foot" + side
		fb.mass = float(fc["mass"])
		fb.collision_layer = 0
		fb.collision_mask = 1
		fb.continuous_cd = true
		fb.contact_monitor = true
		fb.max_contacts_reported = 8
		var fs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = (shoe.size * g * float(fc["shoe_share"])).max(Vector3(0.05, 0.03, 0.05))
		fs.shape = box
		fs.position = shoe.get_center() * g - ankle_local
		fb.add_child(fs)
		var pm := PhysicsMaterial.new()
		pm.friction = float(conf.get("feet_friction", 1.0))
		fb.physics_material_override = pm
		add_child(fb)
		fb.global_transform = Transform3D(shin.global_basis, shin.global_transform * ankle_local)
		bodies["foot" + side] = fb
		conf["parts"]["foot" + side] = conf["feet"]["ankle"]

## The whole body's centre of mass and its velocity.
func centre() -> Array:
	var m := 0.0
	var p := Vector3.ZERO
	var v := Vector3.ZERO
	for n in bodies:
		var b: RigidBody3D = bodies[n]
		m += b.mass
		p += b.global_position * b.mass
		v += b.linear_velocity * b.mass
	return [p / m, v / m]

func tilt_deg() -> float:
	return rad_to_deg(bodies["hips"].global_basis.y.normalized().angle_to(Vector3.UP))

func hips_share() -> float:
	var ground := float(person.get_meta("ground_y", 0.0))
	return (bodies["hips"].global_position.y - ground) / maxf(stand_h - ground, 0.01)

func _physics_process(_delta: float) -> void:
	if bodies.is_empty():
		return
	var t0 := Time.get_ticks_usec()
	var hips: RigidBody3D = bodies["hips"]
	var up := hips.global_basis.y.normalized()
	var tilt := up.angle_to(Vector3.UP)
	var u: Dictionary = conf["upright"]
	if trying and springs_on and rad_to_deg(tilt) > float(u["gives_at"]):
		trying = false                   # lost their footing: they stop holding themselves up
		for part_name in joints:
			set_strength(part_name, float(u["limp_share"]))
	if trying and springs_on and controlled:
		_control(_delta)
		_t_alive += _delta
		if trace and Engine.get_physics_frames() % (3 if not _step.is_empty() else 10) == 0:
			var hp: RigidBody3D = bodies["hips"]
			print("AR_TRACE t=%.2f tilt=%.1f up=%s hipsw=%s want=%s l=%s r=%s step=%s com_off=%s feet=%s %s target=%s cap=%s swh=%.2f clear=%.2f" % [_t_alive, rad_to_deg(tilt), _v(up), _v(hp.angular_velocity), _v(dbg.get("want", Vector3.ZERO)),
				_v(dbg.get("_l", Vector3.ZERO)), _v(dbg.get("_r", Vector3.ZERO)), _step.get("side", "-"), _v(dbg.get("com_off", Vector3.ZERO)),
				_v(foot("_l") - hp.global_position), _v(foot("_r") - hp.global_position), _v(dbg.get("target", Vector3.ZERO) - hp.global_position), _v(dbg.get("capture", Vector3.ZERO) - hp.global_position), float(dbg.get("swing_h", 0.0)), float(dbg.get("swing_clear", 0.0))])
	elif trying and springs_on:
		var axis := up.cross(Vector3.UP)
		var torque := axis.normalized() * tilt * float(u["gain"]) if axis.length() > 0.0001 else Vector3.ZERO
		torque -= Vector3(hips.angular_velocity.x, 0.0, hips.angular_velocity.z) * float(u["damp"])
		hips.apply_torque(torque.limit_length(float(u["most"])))
		var sup: Dictionary = conf.get("support", {})
		if not sup.is_empty() and stand_h > 0.0:
			var short := stand_h - hips.global_position.y
			var push := short * float(sup["gain"]) - hips.linear_velocity.y * float(sup["damp"])
			hips.apply_central_force(Vector3.UP * clampf(push, 0.0, float(sup["most"])))
		if stepping_on:
			_balance(_delta)
	script_usec += Time.get_ticks_usec() - t0
## The stepping balance (item 687, part 2). Where the body's weight is heading (the capture point
## of a falling pendulum: the centre of mass plus its speed times the square root of its height over
## gravity) is compared with the ground between the feet. When it leaves it, the foot nearest it is
## lifted, swung and put down on it, by moving that leg's spring targets; the waist and arms loosen
## while they stagger. Several steps may follow one another until the weight is over the feet again.
func _balance(delta: float) -> void:
	var st: Dictionary = conf["step"]
	var c := centre()
	var com: Vector3 = c[0]
	var vel: Vector3 = c[1]
	var flat_v := Vector3(vel.x, 0.0, vel.z)
	var height := maxf(com.y - (foot("_l").y + foot("_r").y) * 0.5, 0.3)
	var capture := Vector3(com.x, 0.0, com.z) + flat_v * sqrt(height / 9.8)
	var fl := foot("_l")
	var fr := foot("_r")
	var a2 := Vector3(fl.x, 0.0, fl.z)
	var b2 := Vector3(fr.x, 0.0, fr.z)
	var ab := b2 - a2
	var t := clampf((capture - a2).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	var outside := capture.distance_to(a2 + ab * t)
	if _loose_t > 0.0:
		_loose_t -= delta
		if _loose_t <= 0.0:
			for n in st["loosen"]:
				for side in ["", "_l", "_r"]:
					if joints.has(n + side):
						set_strength(n + side, 1.0)
	_since_step += delta
	if _step.is_empty():
		if outside > float(st["trigger_m"]):
			var side := "_l" if capture.distance_to(a2) < capture.distance_to(b2) else "_r"
			if side == _last_side and _since_step < float(st["alternate_s"]):
				side = "_r" if side == "_l" else "_l"        # a stagger goes foot over foot
			_step = {"side": side, "target": _reach(capture, side, a2, b2), "t": 0.0}
			_last_side = side
			steps += 1
			_loose_t = float(st["loose_s"])
			for n in st["loosen"]:
				for s2 in ["", "_l", "_r"]:
					if joints.has(n + s2):
						set_strength(n + s2, float(st["loosen"][n]))
		return
	_step["t"] = float(_step["t"]) + delta
	var side: String = _step["side"]
	if float(_step["t"]) < float(st["lift_s"]) + float(st["swing_s"]):
		_step["target"] = _reach(capture, side, a2, b2)    # the foot is in the air: it follows where the weight goes
	var thigh: RigidBody3D = bodies["thigh" + side]
	var hips: RigidBody3D = bodies["hips"]
	# The target, as the hips see it from the hip's socket.
	var to: Vector3 = (_step["target"] as Vector3) - Vector3(thigh.global_position.x, 0.0, thigh.global_position.z)
	var local := hips.global_basis.orthonormalized().inverse() * to
	var most := deg_to_rad(float(st["reach_deg"]))
	var forward := clampf(asin(clampf(-local.z / leg_len, -0.95, 0.95)), -most, most)
	var outward := clampf(asin(clampf(local.x / leg_len, -0.95, 0.95)), -most, most)
	# Where the leg is sent, as far as it reaches: what its landing is judged against.
	var sent := hips.global_basis.orthonormalized() * Vector3(sin(outward) * leg_len, 0.0, -sin(forward) * leg_len)
	_step["aim"] = Vector3(thigh.global_position.x + sent.x, 0.0, thigh.global_position.z + sent.z)
	_step["short"] = maxf(float(_step.get("short", 0.0)), Vector2(to.x, to.z).length() - Vector2(sent.x, sent.z).length())
	var lift_s := float(st["lift_s"])
	var swing_s := float(st["swing_s"])
	var plant_s := float(st["plant_s"])
	var knee := deg_to_rad(float(st["knee_lift_deg"]))
	var tt: float = _step["t"]
	# A knee folds the positive way (the figure file's hinge, [-5, 140]); the thigh lifts the other.
	if tt < lift_s:
		set_target("thigh" + side, forward * 0.5 - knee * 0.35, outward * 0.5)
		set_target("shin" + side, knee, 0.0)
	elif tt < lift_s + swing_s:
		set_target("thigh" + side, forward, outward)
		set_target("shin" + side, knee * 0.3, 0.0)
	elif tt < lift_s + swing_s + plant_s:
		set_target("thigh" + side, forward, outward)
		set_target("shin" + side, 0.0, 0.0)
	else:
		var sole := foot(side)
		var aim: Vector3 = _step.get("aim", _step["target"])
		landed_off.append(Vector2(sole.x, sole.z).distance_to(Vector2(aim.x, aim.z)))
		outrun = maxf(outrun, float(_step.get("short", 0.0)))
		_step = {}
		_since_step = 0.0

## Part 3, the real controller (after SIMBICON, Yin, Loken and van de Panne 2007, in its idea: the
## trunk is held upright through the standing hip, and the swinging hip places the foot where the
## weight is going). No force from outside: every torque is a joint's, put on the two parts it joins,
## equal and opposite. The hips are steered upright by what the legs' hips do to them: standing on
## both feet the two share it; on one, the standing hip gives the trunk what it needs and also takes
## back what the swinging hip pushes on it. Knees, waist, head and arms keep their springs.
func _control(delta: float) -> void:
	var cc: Dictionary = conf["control"]
	var hips: RigidBody3D = bodies["hips"]
	var up := hips.global_basis.y.normalized()
	var axis := up.cross(Vector3.UP)
	var tilt := up.angle_to(Vector3.UP)
	var wh := Vector3(hips.angular_velocity.x, 0.0, hips.angular_velocity.z)
	var want := (axis.normalized() * tilt if axis.length() > 0.0001 else Vector3.ZERO) * float(cc["trunk_kp"]) - wh * float(cc["trunk_kd"])
	if float(cc.get("yaw_kp", 0.0)) > 0.0 or float(cc.get("yaw_kd", 0.0)) > 0.0:
		# The heading held too (2026-12-20): a shove's steps set the hips spinning about the upright
		# (3.5 radians a second at 75 N s), and a step aimed in the hips' own frame then went astray.
		# Given through the hips' joints like the rest, so the feet on the ground push back.
		var fwd := Vector3(hips.global_basis.z.x, 0.0, hips.global_basis.z.z).normalized()
		if _heading == Vector3.ZERO:
			_heading = fwd
		var yaw_err := fwd.signed_angle_to(_heading, Vector3.UP)
		want.y = yaw_err * float(cc.get("yaw_kp", 0.0)) - hips.angular_velocity.y * float(cc.get("yaw_kd", 0.0))
	dbg["want"] = want
	var c := centre()
	var com: Vector3 = c[0]
	var vel: Vector3 = c[1]
	var fl := foot("_l")
	var fr := foot("_r")
	var height := maxf(com.y - (fl.y + fr.y) * 0.5, 0.3)
	var capture := Vector3(com.x, 0.0, com.z) + Vector3(vel.x, 0.0, vel.z) * sqrt(height / 9.8)
	dbg["com_off"] = Vector3(com.x - (fl.x + fr.x) * 0.5, com.y - (fl.y + fr.y) * 0.5, com.z - (fl.z + fr.z) * 0.5)
	var a2 := Vector3(fl.x, 0.0, fl.z)
	var b2 := Vector3(fr.x, 0.0, fr.z)
	var ab := b2 - a2
	var tt := clampf((capture - a2).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	var outside := capture.distance_to(a2 + ab * tt)
	_since_step += delta
	if _step.is_empty() and stepping_on and outside > float(cc.get("trigger_m", conf["step"]["trigger_m"])):
		var side := "_l" if capture.distance_to(a2) < capture.distance_to(b2) else "_r"
		if side == _last_side and _since_step < float(conf["step"]["alternate_s"]):
			side = "_r" if side == "_l" else "_l"
		_step = {"side": side, "t": 0.0, "target": _reach(capture, side, a2, b2, float(cc.get("max_m", conf["step"]["max_m"])))}
		_last_side = side
		steps += 1
		if cc.has("swing_friction"):
			_grip(side, float(cc["swing_friction"]))
		_loose_t = float(conf["step"]["loose_s"])
		for n in conf["step"]["loosen"]:
			if n in cc.get("keep_firm", []):
				continue              # the controller holds the trunk through the hips: a loose waist folds under it
			for s2 in ["", "_l", "_r"]:
				if joints.has(n + s2):
					set_strength(n + s2, float(conf["step"]["loosen"][n]))
	if _loose_t > 0.0:
		_loose_t -= delta
		if _loose_t <= 0.0:
			for n in conf["step"]["loosen"]:
				for s2 in ["", "_l", "_r"]:
					if joints.has(n + s2):
						set_strength(n + s2, 1.0)
	var across := hips.global_basis.x.normalized()
	across = Vector3(across.x, 0.0, across.z).normalized()
	var ground := (float(_sole_y["_l"]) + float(_sole_y["_r"])) * 0.5
	if _step.is_empty():
		# Both feet down: each leg is held toward standing under its hip, and between them they give
		# the trunk what it needs.
		var pd_l := _leg_pd("_l", hips.global_position - across * half_width + Vector3.DOWN * 9.0, cc, false)
		var pd_r := _leg_pd("_r", hips.global_position + across * half_width + Vector3.DOWN * 9.0, cc, false)
		var mean := (pd_l + pd_r) * 0.5
		_hip_torque("_l", -want * 0.5 + pd_l - mean, cc)
		_hip_torque("_r", -want * 0.5 + pd_r - mean, cc)
		_ankle("_l", com, vel, 0.5, cc)
		_ankle("_r", com, vel, 0.5, cc)
		return
	_step["t"] = float(_step["t"]) + delta
	var side: String = _step["side"]
	var stand_side := "_r" if side == "_l" else "_l"
	var st: Dictionary = conf["step"]
	var lift_part := float(cc["lift_part"])
	var step_s := float(cc["step_s"])
	var t := float(_step["t"])
	if t < step_s * 0.9:
		_step["target"] = _reach(capture, side, a2, b2, float(cc.get("max_m", conf["step"]["max_m"])))       # in the air the foot follows the weight
	var target: Vector3 = _step["target"]
	dbg["step_t"] = t
	dbg["target"] = target
	dbg["capture"] = capture
	var aim := Vector3(target.x, ground, target.z)
	if t < step_s * lift_part:
		aim.y += float(cc["lift_m"])
		set_target("shin" + side, deg_to_rad(float(st["knee_lift_deg"])), 0.0)
	else:
		set_target("shin" + side, 0.0, 0.0)
	if bool(cc.get("level_swing_foot", false)) and bodies.has("foot" + side) and not no_toe_lift:
		_level_foot(side)
	var tau_sw := _leg_pd(side, aim, cc, true)
	_hip_torque(side, tau_sw, cc)
	_hip_torque(stand_side, -want - tau_sw, cc)
	_ankle(stand_side, com, vel, 1.0, cc)
	var sole := foot(side)
	dbg["swing_h"] = sole.y - float(_sole_y[side])
	dbg["swing_at"] = sole - hips.global_position
	dbg["swing_clear"] = _clearance(side)
	if t > step_s * 0.1 and t < step_s:
		least_clear = minf(least_clear, float(dbg["swing_clear"]))
	if (t > step_s and sole.y - float(_sole_y[side]) < 0.04) or t > step_s * 2.0:
		landed_off.append(Vector2(sole.x, sole.z).distance_to(Vector2(target.x, target.z)))
		if joints.has("foot" + side):
			set_target("foot" + side, 0.0, 0.0)
		if cc.has("swing_friction"):
			_grip(side, float(conf.get("feet_friction", 1.0)))
		_step = {}
		_since_step = 0.0

## The swinging foot kept level with the ground (2026-12-21): its ankle's spring is aimed against the
## shin's own pitch, as a walker lifts the toes in the swing. Held at rest under the shin, the foot of
## a leg swung from a trunk pitched forward points its toe at the ground and stubs it.
func _level_foot(side: String) -> void:
	var sb: Basis = (bodies["shin" + side] as RigidBody3D).global_basis.orthonormalized()
	var upright := Vector3.UP - sb.x * Vector3.UP.dot(sb.x)
	if upright.length() < 0.01:
		return
	var pitch := upright.normalized().signed_angle_to(sb.y, sb.x)      # how far the shin has turned about its own X from upright
	var most := deg_to_rad(float(conf["feet"]["ankle"].get("swing", 35.0)))
	set_target("foot" + side, clampf(-pitch, -most, most), 0.0)

## A foot's grip on the ground.
func _grip(side: String, friction: float) -> void:
	var b: RigidBody3D = bodies.get("foot" + side, bodies["shin" + side])
	var pm := PhysicsMaterial.new()
	pm.friction = friction
	b.physics_material_override = pm

## How high the lowest corner of a foot's sole is above where the sole stood (m): under 0 it is in
## the ground, touching it.
func _clearance(side: String) -> float:
	var b: RigidBody3D = bodies.get("foot" + side, bodies["shin" + side])
	var cs: CollisionShape3D = b.get_child(0)
	var h: Vector3 = (cs.shape as BoxShape3D).size * 0.5
	var low := INF
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			low = minf(low, (b.global_transform * (cs.position + Vector3(h.x * sx, -h.y, h.z * sz))).y)
	return low - float(_sole_y[side])

## The torque that turns a thigh toward pointing at `aim` from its hip: a joint's, on the thigh
## (the hips take the other half of it in _hip_torque).
func _leg_pd(side: String, aim: Vector3, cc: Dictionary, swinging: bool) -> Vector3:
	var thigh: RigidBody3D = bodies["thigh" + side]
	var now := (-thigh.global_basis.y).normalized()
	var to := (aim - thigh.global_position).normalized()
	var turn := now.cross(to)
	var angle := asin(clampf(turn.length(), 0.0, 1.0))
	var kp := float(cc["swing_kp"] if swinging else cc["stand_kp"])
	var kd := float(cc["swing_kd"] if swinging else cc["stand_kd"])
	var rel: Vector3 = thigh.angular_velocity - (bodies["hips"] as RigidBody3D).angular_velocity
	rel -= now * rel.dot(now)                           # its twist is the spring's
	return (turn.normalized() * angle * kp if turn.length() > 0.0001 else Vector3.ZERO) - rel * kd

## The ankle strategy, with a foot welded to its shin (the figure has no foot of its own): what the
## ground can push back through a foot on the ground, its pressure moved toward the toe or the heel,
## turning the leg to carry the weight back over the foot. Never more than the weight it carries times
## half the foot's length ("foot_half_m"), the most a flat foot can give; nothing while the foot is up.
func _ankle(side: String, com: Vector3, vel: Vector3, load: float, cc: Dictionary) -> void:
	var sole := foot(side)
	if sole.y - float(_sole_y[side]) > 0.04:
		return
	var off := Vector3(com.x - sole.x, 0.0, com.z - sole.z)
	var lean := Vector3(vel.x, 0.0, vel.z)
	var tau := Vector3.UP.cross(off) * -float(cc["ankle_kp"]) - Vector3.UP.cross(lean) * float(cc["ankle_kd"])
	var weight := 0.0
	for n in bodies:
		weight += (bodies[n] as RigidBody3D).mass * 9.8
	var most := weight * load * float(cc["foot_half_m"])
	if bodies.has("foot" + side):
		# A real ankle: the torque between the shin and its foot; the ground under the foot decides
		# how much of it holds (a foot pushed too hard rolls onto its edge, as a real one does).
		var t := tau.limit_length(float(conf["feet"]["ankle_most"]))
		bodies["shin" + side].apply_torque(t)
		bodies["foot" + side].apply_torque(-t)
		return
	bodies["shin" + side].apply_torque(tau.limit_length(most))

func _v(v: Vector3) -> String:
	return "(%.2f,%.2f,%.2f)" % [v.x, v.y, v.z]

## A hip's torque, on the thigh and back on the hips, equal and opposite, at most "hip_most".
func _hip_torque(side: String, tau: Vector3, cc: Dictionary) -> void:
	var t := tau.limit_length(float(cc["hip_most"]))
	dbg[side] = t
	bodies["thigh" + side].apply_torque(t)
	bodies["hips"].apply_torque(-t)

## Where a step puts the foot: the capture point, a little beyond, no farther than "max_m" from the
## foot that stays.
func _reach(capture: Vector3, side: String, a2: Vector3, b2: Vector3, most := -1.0) -> Vector3:
	var st: Dictionary = conf["step"]
	if most < 0.0:
		most = float(st["max_m"])
	var stance := b2 if side == "_l" else a2
	var reach := capture + (capture - stance).normalized() * float(st["extra_m"])
	var long := reach - stance
	if long.length() > most:
		reach = stance + long.normalized() * most
	return reach

func _process(_delta: float) -> void:
	for part_name in order:
		if bodies.has(part_name) and figure.parts.has(part_name):
			var body: RigidBody3D = bodies[part_name]
			figure.parts[part_name].global_transform = Transform3D(body.global_basis * Basis.from_scale(grown.get(part_name, Vector3.ONE)), body.global_position)

