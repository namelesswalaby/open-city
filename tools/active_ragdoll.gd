extends Node
## Item 687: an active ragdoll, Euphoria style, as a prototype (walaby, 2026-12-19: "can we get
## euphoria style physics?", "Yes, prototype it", "Do it here"). A test scene only: nothing in play
## changes. Numbers: tools/active_ragdoll.json.
##     godot --path . res://tools/active_ragdoll.tscn -- --solo [--ar-break=springs] [--ar-shots]
## With a window only: a headless machine builds no human rig, which gives the body its shape. With
## --ar-shots it saves pictures in .test/active_ragdoll/.
##
## Today a person's ragdoll (core/limp.gd) is passive and partial: the trunk stays on the shared body
## and the head, arms and legs hang from unpowered joints. Here every part is a body, the trunk too,
## hung from the part above by a Generic6DOFJoint3D whose angular springs pull it back to the standing
## pose. Balance is a stand-in: a torque on the hips toward upright, limited, that gives up past a tilt
## (a person who has lost their footing stops trying). Euphoria's real balance steps to catch a fall;
## that is not here.
##
## Verdicts:
##   A1 Jolt honours an angular spring: one joint driven to 30 degrees gets there; with the spring off
##      it does not move.
##   A2 a powered person left alone stands for 3 s (the hips within the held tilt, at standing height).
##   A3 the shoves, one at a time on a fresh person: the smallest is held, the largest fells them, and
##      no shove fells them that a bigger one only staggers (the outcome only gets worse as the shove
##      grows). Prints each shove's outcome.
##   A4 the cost: the controller's script time a person a step, and Jolt's step with 1 and with the
##      crowd's number of people standing, against none (measured, judged only that it was measured).
## --ar-break=springs builds everyone with the springs off: A2 and A3 must FAIL.

const OUT := "res://.test/active_ragdoll/"
const FAR := 1000000

var main: Node
var conf: Dictionary = {}
var failed := false
var breaking := ""
var shots := false
var cam: Camera3D


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		# A headless machine builds no human rig, and the rig gives the body its shape (the shins and
		# shoes' boxes): without it the legs come out short and the person sinks (2026-12-19).
		push_error("ACTIVE_RAGDOLL needs a window: the human rig gives the body its shape")
		print("ACTIVE_RAGDOLL: FAIL (needs a window)")
		get_tree().quit(2)
		return
	conf = JSON.parse_string(FileAccess.get_file_as_string("res://tools/active_ragdoll.json"))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ar-break="):
			breaking = arg.get_slice("=", 1)
	shots = "--ar-shots" in OS.get_cmdline_user_args() and DisplayServer.get_name() != "headless"
	call_deferred("run")


func say(name: String, ok: bool, what: String) -> void:
	print("ACTIVE_RAGDOLL %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed = true


func wait_steps(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func wait_s(s: float) -> void:
	await wait_steps(int(ceil(s * Engine.physics_ticks_per_second)))


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var me: Node3D = main.local_player()
	me.global_position = main.ground(Vector3(-12, 0.1, 22))
	if shots:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
		get_window().size = Vector2i(1280, 720)
		cam = Camera3D.new()
		cam.fov = 45.0
		main.add_child(cam)
		cam.look_at_from_position(main.ground(Vector3(0.0, 1.6, 15.0)), main.ground(Vector3(0.0, 0.9, 9.0)), Vector3.UP)
		cam.current = true
	await wait_s(1.0)
	await _spring_check()
	await _stand_check()
	await _shove_ladder()
	await _cost()
	print("ACTIVE_RAGDOLL: %s" % ("FAIL" if failed else "PASS"))
	get_tree().quit(1 if failed else 0)


# --- A1: does Jolt drive a joint to its spring's angle? ---------------------------------------------

func _spring_check() -> void:
	var got := []
	for on in [true, false]:
		var holder := Node3D.new()
		main.add_child(holder)
		holder.global_position = main.ground(Vector3(20, 3.0, 9))
		var anchor := StaticBody3D.new()
		anchor.collision_layer = 0
		anchor.collision_mask = 0
		holder.add_child(anchor)
		var arm := RigidBody3D.new()
		arm.gravity_scale = 0.0
		arm.collision_layer = 0
		arm.collision_mask = 0
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(0.1, 0.6, 0.1)
		cs.shape = b
		cs.position = Vector3(0, -0.3, 0)
		arm.add_child(cs)
		holder.add_child(arm)
		var j := Generic6DOFJoint3D.new()
		holder.add_child(j)
		for ax in ["x", "y", "z"]:
			j.set("angular_limit_" + ax + "/enabled", false)
		j.set_flag_x(Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, on)
		j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, 60.0)
		j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, 4.0)
		j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_EQUILIBRIUM_POINT, deg_to_rad(30.0))
		j.node_a = j.get_path_to(anchor)
		j.node_b = j.get_path_to(arm)
		await wait_s(3.0)
		got.append(absf(rad_to_deg(arm.global_basis.get_euler().x)))
		holder.queue_free()
	say("A1", absf(got[0] - 30.0) < 2.0 and got[1] < 1.0,
		"a joint's spring set to 30 degrees: %.1f with the spring on, %.1f with it off (Jolt counts the angle the other way round)" % [got[0], got[1]])


# --- one powered person ---------------------------------------------------------------------------

class Powered extends Node:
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

	func build(p: Node3D, c: Dictionary, springs: bool) -> void:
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
		stand_h = bodies["hips"].global_position.y
		print("AR_BODY human rig %s; shin box %s" % [figure.human != null, (bodies["shin_l"].get_child(0).shape as BoxShape3D).size])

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

	func set_strength(part_name: String, share: float) -> void:
		var j: Generic6DOFJoint3D = joints[part_name]
		var s: Dictionary = conf["parts"][part_name]
		var k := float(s.get("stiffness", 100.0)) * share
		var d := float(s.get("damping", 5.0)) * maxf(share, 0.05)
		for setter in ["x", "y", "z"]:
			j.call("set_flag_" + setter, Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, k > 0.0)
			j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, k)
			j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, d)
			j.call("set_param_" + setter, Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_EQUILIBRIUM_POINT, 0.0)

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
		if trying and springs_on:
			var axis := up.cross(Vector3.UP)
			var torque := axis.normalized() * tilt * float(u["gain"]) if axis.length() > 0.0001 else Vector3.ZERO
			torque -= Vector3(hips.angular_velocity.x, 0.0, hips.angular_velocity.z) * float(u["damp"])
			hips.apply_torque(torque.limit_length(float(u["most"])))
			var sup: Dictionary = conf.get("support", {})
			if not sup.is_empty() and stand_h > 0.0:
				var short := stand_h - hips.global_position.y
				var push := short * float(sup["gain"]) - hips.linear_velocity.y * float(sup["damp"])
				hips.apply_central_force(Vector3.UP * clampf(push, 0.0, float(sup["most"])))
		script_usec += Time.get_ticks_usec() - t0

	func _process(_delta: float) -> void:
		for part_name in order:
			if bodies.has(part_name) and figure.parts.has(part_name):
				var body: RigidBody3D = bodies[part_name]
				figure.parts[part_name].global_transform = Transform3D(body.global_basis * Basis.from_scale(grown.get(part_name, Vector3.ONE)), body.global_position)


func _person(at: Vector3) -> Node3D:
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin),
		"path": [origin], "pick": 3, "nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true})
	p.set_meta("ground_y", main.city.stand_on(at))
	return p


func _powered(at: Vector3) -> Powered:
	var p := _person(at)
	await wait_s(0.6)                         # the figure and its rig are built
	var pw := Powered.new()
	pw.process_priority = 100
	main.add_child(pw)
	pw.build(p, conf, breaking != "springs")
	return pw


func _drop(pw: Powered) -> void:
	if is_instance_valid(pw.person):
		pw.person.queue_free()
	pw.queue_free()


func _snap(label: String) -> void:
	if not shots:
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(OUT + label + ".jpg"), 0.95)


# --- A2: standing, left alone ----------------------------------------------------------------------

func _stand_check() -> void:
	var pw: Powered = await _powered(Vector3(0, 0, 9))
	await wait_s(float(conf["settle_s"]))
	pw.stand_h = pw.bodies["hips"].global_position.y        # (taken once they have settled, not as built)
	await _snap("ar_0_standing_start")
	var worst_tilt := 0.0
	var least_h := 9.0
	for i in 18:
		await wait_s(1.0 / 6.0)
		worst_tilt = maxf(worst_tilt, pw.tilt_deg())
		least_h = minf(least_h, pw.hips_share())
		if "--ar-debug" in OS.get_cmdline_user_args() and i % 3 == 0:
			var ys := []
			for n in ["hips", "torso", "thigh_l", "shin_l", "shin_r"]:
				ys.append("%s %.2f" % [n, pw.bodies[n].global_position.y])
			print("AR_DEBUG t=%.1f ground %.2f stand %.2f: %s" % [(i + 1) / 6.0, float(pw.person.get_meta("ground_y", 0.0)), pw.stand_h, ", ".join(ys)])
	await _snap("ar_1_standing_3s")
	say("A2", worst_tilt < float(conf["held_tilt"]) and least_h > 0.9 and pw.trying,
		"left alone for 3 s: the hips tilted at most %.1f degrees and stayed at %.0f%% of standing height%s" % [
			worst_tilt, least_h * 100.0, "" if pw.trying else " (gave up)"])
	_drop(pw)
	await wait_s(0.3)


# --- A3: the shoves ---------------------------------------------------------------------------------

func _shove_ladder() -> void:
	var outcomes := []
	var rank := {"held": 0, "staggered": 1, "fell": 2}
	for impulse in conf["shoves"]:
		var pw: Powered = await _powered(Vector3(0, 0, 9))
		await wait_s(float(conf["settle_s"]))
		pw.stand_h = pw.bodies["hips"].global_position.y
		var chest: RigidBody3D = pw.bodies["torso"]
		chest.apply_impulse(Vector3(float(impulse), 0, 0), chest.global_basis.y * 0.3)
		var worst := 0.0
		var least := 9.0
		var t := 0.0
		var snapped := false
		while t < float(conf["watch_s"]):
			await wait_steps(1)
			t += 1.0 / Engine.physics_ticks_per_second
			worst = maxf(worst, pw.tilt_deg())
			least = minf(least, pw.hips_share())
			if not snapped and t > 0.45:
				snapped = true
				await _snap("ar_2_shove_%03d" % int(impulse))
		var end_tilt := pw.tilt_deg()
		var what := "held"
		if least < float(conf["fell_height"]):
			what = "fell"
		elif worst > float(conf["held_tilt"]):
			what = "staggered" if end_tilt < float(conf["held_tilt"]) else "fell"
		await _snap("ar_3_after_%03d" % int(impulse))
		outcomes.append([float(impulse), what, worst, least])
		print("ACTIVE_RAGDOLL shove %.0f N s: %s (hips tilted at most %.0f degrees, lowest %.0f%% of standing height, %.0f degrees at the end)" % [
			impulse, what, worst, least * 100.0, end_tilt])
		_drop(pw)
		await wait_s(0.3)
	var worse_only := true
	for i in range(1, outcomes.size()):
		if rank[outcomes[i][1]] < rank[outcomes[i - 1][1]]:
			worse_only = false
	var held_up_to := 0.0
	var fell_from := -1.0
	for o in outcomes:
		if o[1] == "held":
			held_up_to = o[0]
		if o[1] == "fell" and fell_from < 0.0:
			fell_from = o[0]
	say("A3", outcomes[0][1] == "held" and outcomes[-1][1] == "fell" and worse_only,
		"held up to %.0f N s, fell from %.0f N s; the outcome only got worse as the shove grew: %s" % [held_up_to, fell_from, worse_only])


# --- A4: what it costs ------------------------------------------------------------------------------

class Mark extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()


var _t_last_script := 0
var _after_usec := 0
var _after_n := 0

func _cost() -> void:
	var last := Mark.new()
	last.process_physics_priority = FAR
	last.on_step = func(): _t_last_script = Time.get_ticks_usec()
	main.add_child(last)
	var crowd := int(conf["crowd"])
	var rows := []
	for count in [0, 1, crowd]:
		var people: Array = []
		for i in count:
			people.append(await _powered(Vector3(-7.0 + i * 2.0, 0, 9)))
		await wait_s(1.0)
		var script0 := 0
		for pw in people:
			script0 += pw.script_usec
		_after_usec = 0
		_after_n = 0
		var steps0 := Engine.get_physics_frames()
		var t := 0.0
		while t < 3.0:
			await get_tree().process_frame
			if _t_last_script > 0:
				_after_usec += Time.get_ticks_usec() - _t_last_script
				_after_n += 1
			t += get_process_delta_time()
		var steps := maxi(Engine.get_physics_frames() - steps0, 1)
		var script1 := 0
		for pw in people:
			script1 += pw.script_usec
		var standing := 0
		for pw in people:
			if pw.trying:
				standing += 1
		rows.append([count, float(script1 - script0) / steps / 1000.0, float(_after_usec) / maxi(_after_n, 1) / 1000.0, standing])
		for pw in people:
			_drop(pw)
		await wait_s(0.5)
	last.queue_free()
	var base: float = rows[0][2]
	var line := []
	for r in rows:
		line.append("%d people: script %.3f ms a step, Jolt and the rest %.3f ms a step (%+.3f against none), %d still standing" % [r[0], r[1], r[2], r[2] - base, r[3]])
	say("A4", rows.size() == 3, "; ".join(line))
