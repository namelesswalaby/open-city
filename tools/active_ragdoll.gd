extends Node
## Item 687: an active ragdoll, Euphoria style, as a prototype (walaby, 2026-12-19: "can we get
## euphoria style physics?", "Yes, prototype it", "Do it here"). A test scene only: nothing in play
## changes. Numbers: tools/active_ragdoll.json.
##     godot --path . res://tools/active_ragdoll.tscn -- --solo [--ar-break=springs] [--ar-shots] [--ar-quick]
## A film of one shove, the camera following (Windows 581): godot --path . --write-movie x.avi --fixed-fps 30
##     res://tools/active_ragdoll.tscn -- --solo --ar-shots --ar-follow --ar-only=shove=330 (in a fresh user folder)
## Its bench: python tools/active_ragdoll_bench.py --runs=5 (each run in a fresh user folder; all must agree;
## on base:region at its spawn, the json's "bench_at"). The controller: add -- --ar-control. A try without
## editing the json: --ar-set=control.yaw_kp=0 (a section, a key, a JSON value).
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
##   A4 the cost: the controller's script time a person a step, and Jolt's step with the json's
##      "crowds" (1, 8 and 20 people), standing and then stepping after a shove, against none
##      (measured, judged only that it was measured).
##   A5 the balance (part 3): the shove ladder runs twice, stepping and standing still (the same
##      controller, no steps); stepping must survive a bigger shove than standing still does. Where
##      the feet landed is printed, not judged.
##   A6 the shove each way (2026-12-21): stepping, a fresh person shoved once from each way of the
##      json's "way_checks" must not fall; from behind it is the forward step.
## --ar-break=springs builds everyone with the springs off: A2 and A3 must FAIL. --ar-break=steps
## turns the stepping off: A5 must FAIL. --ar-break=toes lets the swinging foot hang toe down, as before
## 2026-12-21: A6 must FAIL. People are shoved only where nothing stands and the ground is level within
## the json's "bench_clear_m" (the nearest such spot to "bench_at"); with no such spot the run ends FAIL
## at once (--ar-keep-spot keeps "bench_at", the made fault: it must end FAIL, exit 1, "no clear spot").
## A shove survived by touching anything but the street does not count in A6.

const OUT := "res://.test/active_ragdoll/"
const FAR := 1000000

var main: Node
var conf: Dictionary = {}
var failed := false
var breaking := ""
var shots := false
var cam: Camera3D
var clip_n := 0
var stepping_now := true          # the shove ladder runs twice: with stepping and without
var quick := false                # --ar-quick: standing, the one ladder, nothing else (tools/active_ragdoll_bench.py)
var follow := false               # --ar-follow (with --ar-shots): the camera follows every shoved person, for a film (--write-movie)
var follow_from := Vector3(4.5, 1.4, 5.5)    # the following camera, off to one side and a little above (at the region's spawn a lamp post stood square in front); --ar-follow-from=[x,y,z] moves it (2026-12-21: straight from the side, to see a step forward or back)
var spot := Vector3(0, 0, 9)      # where each person stands: the json's "bench_at" for the map (base:city's (0, 9) before 2026-12-20)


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
		if arg.begins_with("--ar-set="):
			# A try without touching the file: --ar-set=control.yaw_kp=0 or --ar-set=shove_way=[0,0,1] (a key, or a section and a key, and a JSON value)
			var path := arg.get_slice("=", 1).split(".")
			var val = JSON.parse_string(arg.get_slice("=", 2))
			if val == null:
				push_error("--ar-set: %s is not a JSON value" % arg.get_slice("=", 2))
			elif path.size() == 1 or (path.size() == 2 and conf.has(path[0])):
				if path.size() == 1:
					conf[path[0]] = val
				else:
					conf[path[0]][path[1]] = val
				print("ACTIVE_RAGDOLL set %s" % arg.get_slice("=", 1))
			else:
				push_error("--ar-set: no section %s" % path[0])
	shots = "--ar-shots" in OS.get_cmdline_user_args() and DisplayServer.get_name() != "headless"
	quick = "--ar-quick" in OS.get_cmdline_user_args()
	follow = shots and "--ar-follow" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ar-follow-from="):
			var v = JSON.parse_string(arg.get_slice("=", 1))
			if v is Array and v.size() == 3:
				follow_from = Vector3(float(v[0]), float(v[1]), float(v[2]))
			else:
				push_error("--ar-follow-from: %s is not [x, y, z]" % arg.get_slice("=", 1))
	call_deferred("run")


var said := {}                    # the verdicts given: a run that did not give one it owes FAILs (2026-12-21: a script error in A4 ended it unsaid, and the run said PASS)


func say(name: String, ok: bool, what: String) -> void:
	print("ACTIVE_RAGDOLL %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	said[name] = ok
	if not ok:
		failed = true


## The run's last line: FAIL if any verdict failed or one it owes was never given.
func verdict(owed: Array) -> void:
	var missing := []
	for n in owed:
		if not said.has(n):
			missing.append(n)
	if not missing.is_empty():
		print("ACTIVE_RAGDOLL %s never given" % ", ".join(PackedStringArray(missing)))
		failed = true
	print("ACTIVE_RAGDOLL: %s" % ("FAIL" if failed else "PASS"))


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
	var at: Array = (conf.get("bench_at", {}) as Dictionary).get(main.map_id, [0.0, 9.0])
	spot = Vector3(float(at[0]), 0.0, float(at[1]))
	print("ACTIVE_RAGDOLL bench on %s at (%.0f, %.0f)" % [main.map_id, spot.x, spot.z])
	var me: Node3D = main.local_player()
	me.global_position = main.ground(spot + Vector3(-12, 0.1, 13))
	if shots:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + "clip"))
		get_window().size = Vector2i(1280, 720)
		cam = Camera3D.new()
		cam.fov = 45.0
		main.add_child(cam)
		cam.look_at_from_position(main.ground(spot + Vector3(0.0, 1.6, 6.0)), main.ground(spot + Vector3(0.0, 0.9, 0.0)), Vector3.UP)
		cam.current = true
	if follow:
		for layer in main.find_children("*", "CanvasLayer", true, false):
			(layer as CanvasLayer).visible = false      # a film shows the person, not the hints and the map
	await wait_s(1.0)
	await _clear_street()
	if not _clear_spot():
		# No clear spot is a failed bench, never a run that goes on (2026-12-21, Codex row 124: "Reject
		# no-clear-spot errors even if the bench continues"): nothing shoved there counts.
		print("ACTIVE_RAGDOLL: FAIL")
		get_tree().quit(1)
		return
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ar-only=shove="):
			conf["shoves"] = [float(arg.get_slice("=", 2))]
			await _ladder("stepping")
			get_tree().quit(0)
			return
	if "--ar-only=stand" in OS.get_cmdline_user_args():
		await _stand_check()
		print("ACTIVE_RAGDOLL: %s" % ("FAIL" if failed else "PASS"))
		get_tree().quit(1 if failed else 0)
		return
	await _spring_check()
	await _stand_check()
	await _shove_ladder()
	if not quick:
		await _way_checks()
	var left := _street_left()
	say("A0", left[0] == 0 and left[1] == 0, "the bench's street stayed empty: %d people within 40 m and %d cars within 20 m at the end" % left)
	if not quick:
		await _cost()
	verdict(["A0", "A1", "A2", "A3"] if quick else ["A0", "A1", "A2", "A3", "A4", "A5", "A6"])
	get_tree().quit(1 if failed else 0)


## The bench, emptied (2026-12-19): the rules stop new walkers and traffic, but whoever is already
## out stays, and a walker or a car brushing a balancing person is a shove of its own, different in
## every run. Everyone and every car near the spot is taken away first, and the street is checked
## empty again at the end (A0).
func _clear_street() -> void:
	if "--ar-keep-street" in OS.get_cmdline_user_args():
		print("ACTIVE_RAGDOLL bench: the street is left as it is (--ar-keep-street, the bench's made fault)")
		return
	var people := 0
	var cars := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
		people += 1
	var me: Node = main.local_player()
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v != me.get("vehicle"):
			v.queue_free()
			cars += 1
	await wait_s(0.5)
	print("ACTIVE_RAGDOLL bench: %d people and %d cars taken off the street" % [people, cars])


## The spot, clear (2026-12-21): base:region's spawn has a lamp post 1.5 m in front of the person and the
## kerb just past it, and a person shoved into the back at 160 N s was held up by the post, head first,
## and counted as having caught themselves. Now no person is shoved where anything stands, or the ground
## steps, within "bench_clear_m" of the spot: if "bench_at" is not clear, the nearest clear spot round it
## is used (rings 2 m apart), and said. With none within 30 m, or with --ar-keep-spot (which keeps "bench_at"
## whatever is there, a made fault), the run says "no clear spot" and ends FAIL, exit 1, before anyone is
## shoved (2026-12-21, Windows 619: before, --ar-keep-spot went on and shoved people at the lamp post).
func _clear_spot() -> bool:
	var r := float(conf.get("bench_clear_m", 0.0))
	if r <= 0.0:
		return true
	var why := _in_the_way(spot, r)
	if why == "":
		print("ACTIVE_RAGDOLL bench at (%.1f, %.1f): nothing stands and the ground is level within %.1f m" % [spot.x, spot.z, r])
		return true
	print("ACTIVE_RAGDOLL bench at (%.1f, %.1f) is not clear: %s" % [spot.x, spot.z, why])
	if "--ar-keep-spot" in OS.get_cmdline_user_args():
		push_error("ACTIVE_RAGDOLL bench: no clear spot: (%.1f, %.1f) is not clear (%s) and --ar-keep-spot keeps it (the made fault); nobody is shoved" % [spot.x, spot.z, why])
		print("ACTIVE_RAGDOLL bench: no clear spot: (%.1f, %.1f) is not clear (%s) and --ar-keep-spot keeps it (the made fault); nobody is shoved" % [spot.x, spot.z, why])
		return false
	for ring in range(1, 16):
		for k in 16:
			var a := TAU * k / 16.0
			var at := spot + Vector3(cos(a), 0.0, sin(a)) * 2.0 * ring
			if _in_the_way(at, r) == "":
				print("ACTIVE_RAGDOLL bench moved to (%.1f, %.1f), %.0f m from (%.1f, %.1f): nothing stands and the ground is level within %.1f m" % [at.x, at.z, 2.0 * ring, spot.x, spot.z, r])
				spot = at
				return true
	push_error("ACTIVE_RAGDOLL bench: no clear spot within 30 m of (%.1f, %.1f); nobody is shoved" % [spot.x, spot.z])
	print("ACTIVE_RAGDOLL bench: no clear spot within 30 m of (%.1f, %.1f); nobody is shoved" % [spot.x, spot.z])
	return false


## What stands within r of a spot, or where the ground is not level with it ("" when clear): rays down
## on 16 spokes every 0.5 m must find the ground within 5 cm of the spot's, and rays along the spokes at
## a cylinder of radius r from 0.1 m to 2.0 m above the spot's ground must overlap nothing (thin things
## too: a lamp post between two spokes).
func _in_the_way(at: Vector3, r: float) -> String:
	var space := get_viewport().get_world_3d().direct_space_state
	var h0: float = main.city.stand_on(at)
	var me: Node = main.local_player()
	var skip: Array[RID] = []
	if me is CollisionObject3D:
		skip.append((me as CollisionObject3D).get_rid())
	for k in 16:
		var d := Vector3(cos(TAU * k / 16.0), 0.0, sin(TAU * k / 16.0))
		var dist := 0.5
		while dist <= r + 0.01:
			var p := Vector3(at.x, h0, at.z) + d * dist
			var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3.0, p + Vector3.DOWN * 5.0, 1, skip)
			var hit: Dictionary = space.intersect_ray(q)
			if hit.is_empty() or absf(float((hit["position"] as Vector3).y) - h0) > 0.05:
				return "the ground %s %.1f m away" % ["is missing" if hit.is_empty() else "steps %+.2f m" % (float((hit["position"] as Vector3).y) - h0), dist]
			dist += 0.5
	var cyl := CylinderShape3D.new()
	cyl.radius = r
	cyl.height = 1.9
	var qs := PhysicsShapeQueryParameters3D.new()
	qs.shape = cyl
	qs.transform = Transform3D(Basis(), Vector3(at.x, h0 + 0.1 + 0.95, at.z))
	qs.collision_mask = 1
	qs.exclude = skip
	for hit in space.intersect_shape(qs, 8):
		var who: Object = hit.get("collider")
		return "%s within %.1f m" % [str((who as Node).name) if who is Node else "something", r]
	return ""


func _street_left() -> Array:
	var near := 0
	var cars := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		if (n as Node3D).global_position.distance_to(spot) < 40.0:
			near += 1
	for v in get_tree().get_nodes_in_group("vehicles"):
		if (v as Node3D).global_position.distance_to(spot) < 20.0:
			cars += 1
	return [near, cars]


# --- A1: does Jolt drive a joint to its spring's angle? ---------------------------------------------

func _spring_check() -> void:
	var got := []
	for on in [true, false]:
		var holder := Node3D.new()
		main.add_child(holder)
		holder.global_position = main.ground(spot + Vector3(20, 3.0, 0))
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
		_note_leaning()

	## Anything a part touches besides the street under it: a contact whose normal is not upright, or
	## any part but a shin or a foot touching anything. Leaning on a lamp post is not catching oneself.
	func _note_leaning() -> void:
		var ground := float(person.get_meta("ground_y", 0.0))
		for n in bodies:
			var b: RigidBody3D = bodies[n]
			var st := PhysicsServer3D.body_get_direct_state(b.get_rid())
			if st == null:
				continue
			for i in st.get_contact_count():
				var other: Object = st.get_contact_collider_object(i)
				if other is RigidBody3D and bodies.values().has(other):
					continue
				var nrm := st.get_contact_local_normal(i)
				var at := st.get_contact_local_position(i)
				var low_part: bool = str(n).begins_with("foot") or str(n).begins_with("shin")
				# A foot's or shin's edge on the street gives a sideways normal too: only what it touches
				# higher than a kerb counts (the spot is level within bench_clear_m, _clear_spot).
				if (absf(nrm.y) < 0.6 and at.y - ground > 0.15) or not low_part:
					var who: String = str((other as Node).name) if other is Node else "something"
					if not leaned.has(who):
						leaned[who] = "%s at %.2f m, %.1f m from the spot" % [n, at.y - ground, Vector2(at.x, at.z).distance_to(Vector2(_spot0.x, _spot0.z))]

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


## Solid ground under a spot: a ray down from 3 m above what the map says the ground is must hit
## within 5 cm of it. While squares are built or rebuilt their ground may not be there yet, and a
## person built over nothing falls through the street (2026-12-19: hips "-142%" of standing height).
func _ground_ready(at: Vector3) -> bool:
	var want: float = main.city.stand_on(at)
	var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, want + 3.0, at.z), Vector3(at.x, want - 5.0, at.z), 1)
	var hit: Dictionary = get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and absf(float((hit["position"] as Vector3).y) - want) < 0.05


func _person(at: Vector3) -> Node3D:
	var waited := 0
	while not _ground_ready(at) and waited < 600 and not "--ar-no-ground-wait" in OS.get_cmdline_user_args():
		await get_tree().physics_frame
		waited += 1
	if waited > 0:
		print("ACTIVE_RAGDOLL ground at (%.0f, %.0f) was not solid; waited %d steps%s" % [at.x, at.z, waited, "" if waited < 600 else ", and it never came"])
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin),
		"path": [origin], "pick": 3, "nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true})
	p.set_meta("ground_y", main.city.stand_on(at))
	return p


func _powered(at: Vector3) -> Powered:
	var p: Node3D = await _person(at)
	await wait_s(0.6)                         # the figure and its rig are built
	var pw := Powered.new()
	pw.stepping_on = breaking != "steps" and stepping_now
	pw.trace = "--ar-trace" in OS.get_cmdline_user_args()
	pw.no_toe_lift = breaking == "toes"
	pw.process_priority = 100
	main.add_child(pw)
	var controlling: bool = bool(conf.get("control", {}).get("on", false)) or "--ar-control" in OS.get_cmdline_user_args()
	pw.build(p, conf, breaking != "springs", controlling and bool(conf.get("feet", {}).get("on", false)))
	if controlling and breaking != "springs":
		pw.take_control()
	if breaking == "jitter":
		# The bench's sure fault: a small shove of a size no two runs share, so the runs must disagree.
		var r := RandomNumberGenerator.new()
		r.randomize()
		(pw.bodies["torso"] as RigidBody3D).apply_impulse(Vector3(r.randf_range(-6.0, 6.0), 0.0, r.randf_range(-6.0, 6.0)))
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
	var pw: Powered = await _powered(spot)
	pw.trace = "--ar-trace" in OS.get_cmdline_user_args()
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

func _ladder(label: String) -> Array:
	var outcomes := []
	var rank := {"held": 0, "staggered": 1, "fell": 2}
	for impulse in conf["shoves"]:
		var pw: Powered = await _powered(spot)
		await wait_s(float(conf["settle_s"]))
		pw.stand_h = pw.bodies["hips"].global_position.y
		var chest: RigidBody3D = pw.bodies["torso"]
		var way: Array = conf.get("shove_way", [1.0, 0.0, 0.0])     # which way the shove goes (the world's axes; +x sideways to the person)
		chest.apply_impulse(Vector3(float(way[0]), float(way[1]), float(way[2])).normalized() * float(impulse), chest.global_basis.y * 0.3)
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
			if follow:
				var fp: Vector3 = pw.bodies["hips"].global_position
				cam.look_at_from_position(fp + follow_from, fp, Vector3.UP)
			elif shots and float(impulse) == float(conf.get("clip_shove", -1)) and t < 2.5 and Engine.get_physics_frames() % 2 == 0:
				var hp: Vector3 = pw.bodies["hips"].global_position
				cam.look_at_from_position(Vector3(hp.x, hp.y + 0.7, hp.z + 6.0), hp, Vector3.UP)
				await _snap("clip/f%04d" % clip_n)
				clip_n += 1
		var end_tilt := pw.tilt_deg()
		var what := "held"
		var end_share := pw.hips_share()
		if end_share < float(conf["fell_height"]) or end_tilt > float(conf["upright"]["gives_at"]) or not pw.trying:
			what = "fell"                 # down at the end (lying, or past giving up)
		elif worst > float(conf["held_tilt"]):
			what = "staggered"
		await _snap("ar_3_after_%03d" % int(impulse))
		var leant := []
		for who in pw.leaned:
			leant.append("%s (%s)" % [who, pw.leaned[who]])
		outcomes.append([float(impulse), what, worst, least, pw.steps, pw.landed_off.duplicate(), pw.least_clear, leant])
		var off := 0.0
		for o in pw.landed_off:
			off = maxf(off, o)
		# The way goes on every line (2026-12-21, Codex row 124: keep the directions in the logs): "stepping [-1,0,0] shove ...".
		print("ACTIVE_RAGDOLL %s shove %.0f N s: %s (hips tilted at most %.0f degrees, lowest %.0f%% of standing height, %.0f degrees at the end; %d steps, feet landed within %.2f m of where they were sent, the weight ran %.2f m past a leg's reach%s)" % [
			label if label.begins_with("way") else "%s %s" % [label, _way_str(way)], impulse, what, worst, least * 100.0, end_tilt, pw.steps, off, pw.outrun,
			("; the swinging foot's lowest corner %.2f m off the ground at its lowest in the swing" % pw.least_clear if pw.least_clear < INF else "") +
			("; touched besides the street: " + ", ".join(PackedStringArray(leant)) if not leant.is_empty() else "")])
		_drop(pw)
		await wait_s(0.3)
	return outcomes


## The ladder with stepping, then without (the same controller standing still): stepping must let a
## person survive a bigger shove than standing does (A5).
func _shove_ladder() -> void:
	var rank := {"held": 0, "staggered": 1, "fell": 2}
	stepping_now = true
	var outcomes: Array = await _ladder("stepping")
	var still: Array = []
	if not quick:
		stepping_now = false
		still = await _ladder("standing")
		stepping_now = true
	var worse_only := true
	var broke := []                   # where the order broke: "160 held after 110 staggered"
	for i in range(1, outcomes.size()):
		if rank[outcomes[i][1]] < rank[outcomes[i - 1][1]]:
			worse_only = false
			broke.append("%.0f %s after %.0f %s" % [outcomes[i][0], outcomes[i][1], outcomes[i - 1][0], outcomes[i - 1][1]])
	var ladder_said := []             # each shove's outcome, tilt and steps, in order (Codex row 124: keep the order in the summary)
	for o in outcomes:
		ladder_said.append("%.0f %s %.0f deg %d steps" % [o[0], o[1], o[2], o[4]])
	var held_up_to := 0.0
	var fell_from := -1.0
	for o in outcomes:
		if o[1] == "held":
			held_up_to = o[0]
		if o[1] == "fell" and fell_from < 0.0:
			fell_from = o[0]
	say("A3", outcomes[0][1] == "held" and outcomes[-1][1] == "fell" and worse_only,
		"stepping %s: held up to %.0f N s, fell from %.0f N s; the outcome only got worse as the shove grew: %s%s (%s)" % [
			_way_str(conf.get("shove_way", [1.0, 0.0, 0.0])), held_up_to, fell_from, worse_only,
			"" if broke.is_empty() else ", " + "; ".join(PackedStringArray(broke)), ", ".join(PackedStringArray(ladder_said))])
	var survive_on := _survives(outcomes)
	var survive_off := _survives(still) if not quick else 0.0
	var worst_off := 0.0
	for o in outcomes:
		for x in o[5]:
			worst_off = maxf(worst_off, x)
	if quick:
		return
	say("A5", survive_on > survive_off,
		"the biggest shove survived: %.0f N s stepping, %.0f N s standing still; feet landed within %.2f m of their targets" % [survive_on, survive_off, worst_off])


## A6, the shove each way (2026-12-21): the ladder above goes one way only (the json's "shove_way"). A
## stepping person is shoved once from each way in "way_checks" at its "shove" N s and must not fall,
## nor touch anything but the street on the way (2026-12-21: into the back, at the region's spawn, the
## person was caught by a lamp post).
## From behind (+z, the person faces +z) it is the forward step: before 2026-12-21 the swinging foot hung
## toe down under a trunk pitched forward, stubbed its toe on the street and dragged, and the person fell
## from 110 N s (Windows 591: "lands up to 0.55 m short"). --ar-break=toes puts that back: A6 must fail.
func _way_checks() -> void:
	var wc: Dictionary = conf.get("way_checks", {})
	if wc.is_empty():
		return
	var kept_shoves: Array = conf["shoves"]
	var kept_way = conf.get("shove_way", [1.0, 0.0, 0.0])
	var bad := []
	var said := []
	stepping_now = true
	for way in wc["ways"]:
		conf["shoves"] = [float(wc["shove"])]
		conf["shove_way"] = way
		var o: Array = (await _ladder("way [%s]" % ",".join(PackedStringArray((way as Array).map(func(x): return "%d" % int(x))))))[0]
		var leant: Array = o[7]
		said.append("[%s] %s in %d steps, %.0f degrees at most%s" % [",".join(PackedStringArray((way as Array).map(func(x): return "%d" % int(x)))), o[1], o[4], o[2],
			"" if leant.is_empty() else ", but it touched " + ", ".join(PackedStringArray(leant))])
		if o[1] == "fell" or not leant.is_empty():
			bad.append(way)                 # a person held up by a lamp post did not catch themselves
	conf["shoves"] = kept_shoves
	conf["shove_way"] = kept_way
	say("A6", bad.is_empty(), "stepping, shoved %.0f N s each way (the person faces +z; [0,0,1] is into the back): %s" % [float(wc["shove"]), "; ".join(PackedStringArray(said))])


## A way as the logs write it: [0,0,1].
func _way_str(way) -> String:
	return "[%s]" % ",".join(PackedStringArray((way as Array).map(func(x): return "%d" % int(x))))


## The biggest shove before the first fall (0 if the first falls).
func _survives(outcomes: Array) -> float:
	var best := 0.0
	for o in outcomes:
		if o[1] == "fell":
			break
		best = o[0]
	return best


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
	# 1, 8 and 20 people (2026-12-21, Gemini and Codex: the cost for 1, 8 and 20), standing in a grid 2 m
	# apart (they do not touch one another), measured twice: standing, and while stepping after a
	# shove of "cost_shove" N s sideways each.
	var counts: Array = [0]
	counts.append_array(conf.get("crowds", [1, int(conf["crowd"])]))
	var rows := []
	for c in counts:
		var count := int(c)
		var people: Array = []
		for i in count:
			people.append(await _powered(spot + Vector3(-4.0 + 2.0 * (i % 5), 0, -4.0 + 2.0 * int(i / 5))))
		await wait_s(1.0)
		var row := [count]
		for phase in ["standing", "stepping"]:
			if phase == "stepping":
				for pw in people:
					var chest: RigidBody3D = pw.bodies["torso"]
					chest.apply_impulse(Vector3.RIGHT * float(conf.get("cost_shove", 75.0)), chest.global_basis.y * 0.3)
			var script0 := 0
			var steps_taken0 := 0
			for pw in people:
				script0 += pw.script_usec
				steps_taken0 += pw.steps
			_after_usec = 0
			_after_n = 0
			var frames0 := Engine.get_physics_frames()
			var t := 0.0
			while t < 3.0:
				await get_tree().process_frame
				if _t_last_script > 0:
					_after_usec += Time.get_ticks_usec() - _t_last_script
					_after_n += 1
				t += get_process_delta_time()
			var frames := maxi(Engine.get_physics_frames() - frames0, 1)
			var script1 := 0
			var steps_taken := 0
			for pw in people:
				script1 += pw.script_usec
				steps_taken += pw.steps
			var standing := 0
			for pw in people:
				if pw.trying:
					standing += 1
			row.append([float(script1 - script0) / frames / 1000.0, float(_after_usec) / maxi(_after_n, 1) / 1000.0, standing, steps_taken - steps_taken0])
		rows.append(row)
		for pw in people:
			_drop(pw)
		await wait_s(0.5)
	last.queue_free()
	var base: float = rows[0][1][1]
	var line := []
	for r in rows:
		var st: Array = r[1]
		var sp: Array = r[2]
		line.append("%d people: standing, script %.3f ms a step, Jolt and the rest %.3f ms (%+.3f against none); stepping, script %.3f ms, Jolt and the rest %.3f ms (%+.3f), %d steps taken, %d still standing" % [
			r[0], st[0], st[1], st[1] - base, sp[0], sp[1], sp[1] - base, sp[3], sp[2]])
	say("A4", rows.size() == counts.size(), "; ".join(line))
