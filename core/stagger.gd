extends Node
## Item 687b-1: the stagger. With the host's rule base:active_ragdoll on (off by default), a person on
## foot near the camera who is shoved, hit by a slow car, floored by a shot or thrown by a far blast
## (core/npc.gd, _stagger) gets a powered body (core/active_body.gd, the 687a controller) for 0.6 to
## 1.4 s: they stagger on their own legs, the springs fade over 0.25 s, and the passive ragdoll
## (core/limp.gd) takes over from the pose they are in. Host only: a guest sees the shared body (which
## follows the staggering hips) with its own passive limbs (guest sync is 687b-2).
##
## At most "most" (8) at once, the nearest to the camera: a nearer one sends the farthest loose at once.
## Made only when first asked with the rule on: with it off there is no node and nothing changes.
## Numbers: mods/base/rules/active_ragdoll.json. Its check: tools/stagger.gd.
##     Stagger.ask(npc, "shove" | "hit" | "shot" | "blast", info)     # info: the hurt's (at, dir)

const ActiveBody := preload("res://core/active_body.gd")
const RULE := "base:active_ragdoll"

var active: Dictionary = {}        # the person's instance id -> {npc, body, t, length, decay, k, saved, s0}
var _asked: Array = []             # [npc, why, info]: built on the next physics step, once the blow's push is in their speed
var stats := {"asked": 0, "built": 0, "passive": 0, "evicted": 0, "handed": 0, "most_at_once": 0}
var break_cap := "--stagger-break=cap" in OS.get_cmdline_user_args()     # made fault (tools/stagger.gd): no cap
var break_pose := "--stagger-break=pose" in OS.get_cmdline_user_args()   # made fault: the passive ragdoll starts standing straight, not from the pose
var break_twice := "--stagger-break=twice" in OS.get_cmdline_user_args() # made fault: an evicted body stays on the list and is handed over again
static var break_leg := "--stagger-break=leg" in OS.get_cmdline_user_args()     # made fault (tools/fall_cases.gd): they step on with a leg off
var record := false                # tests (tools/stagger.gd): each hand-over kept in `handed`
var handed: Array = []             # {id, npc, pose (part -> transform), frame, evicted}


## Ask for a stagger (host). With the rule off: nothing, and no node is made.
static func ask(npc: Node, why: String, info: Dictionary = {}) -> void:
	if not (bool(Rules.get_value(RULE, false)) or "--stagger-break=rule" in OS.get_cmdline_user_args()):
		return
	var main: Node = npc.get_tree().current_scene if npc.is_inside_tree() else null
	if main == null:
		return
	var s: Node = main.get_node_or_null("Stagger")
	if s == null:
		s = load("res://core/stagger.gd").new()
		s.name = "Stagger"
		main.add_child(s)
	s.request(npc, why, info)


static func conf() -> Dictionary:
	return Mods.rules.get(RULE, {})


func request(npc: Node, why: String, info: Dictionary) -> void:
	stats["asked"] += 1
	var id := npc.get_instance_id()
	if active.has(id):
		_poke(active[id], info)
		return
	for a in _asked:
		if a[0] == npc:
			return
	npc.staggering = true              # holds the limp back until this is decided (npc.gd's _process)
	_asked.append([npc, why, info])


## Where the camera is (or the local player, or nowhere).
func _eye() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		return cam.global_position
	var me: Node3D = get_parent().local_player() if get_parent().has_method("local_player") else null
	return me.global_position if me != null else Vector3.ZERO


func _physics_process(delta: float) -> void:
	if _asked.is_empty() and active.is_empty():
		return
	var eye := _eye()
	var asked := _asked
	_asked = []
	for a in asked:
		_take(a[0], str(a[1]), a[2], eye)
	for id in active.keys():
		if active.has(id):
			_step(active[id], delta)
	stats["most_at_once"] = maxi(int(stats["most_at_once"]), active.size())


func _take(npc: Node, why: String, info: Dictionary, eye: Vector3) -> void:
	if not is_instance_valid(npc) or not npc.is_inside_tree():
		return
	var c := conf()
	var d: float = npc.global_position.distance_to(eye)
	var v: Vector3 = npc.linear_velocity
	var flat := Vector2(v.x, v.z).length()
	# (already down, or tipped well over: no stagger, they are past standing)
	if npc.dead or npc.freeze or npc.figure == null or not npc.figure.lost.is_empty() or npc._limp.active or npc.global_basis.y.angle_to(Vector3.UP) > 0.5 \
			or d > float(c.get("near_m", 35.0)) or flat > float(c.get("stagger_below", 4.5)):
		_passive(npc)
		return
	if active.size() >= int(c.get("most", 8)) and not break_cap:
		var far_id := -1
		var far_d := -1.0
		for id in active:
			var e: Dictionary = active[id]
			var ed: float = e["npc"].global_position.distance_to(eye) if is_instance_valid(e["npc"]) else INF
			if ed > far_d:
				far_d = ed
				far_id = id
		if d >= far_d:
			_passive(npc)
			return
		stats["evicted"] += 1
		_hand_over(active[far_id], true)
	_build(npc, why, info, flat)


## Falls loose at once, as with the rule off.
func _passive(npc: Node) -> void:
	stats["passive"] += 1
	if is_instance_valid(npc):
		npc.staggering = false


func _build(npc: Node, why: String, info: Dictionary, flat: float) -> void:
	var c := conf()
	var saved := {"layer": npc.collision_layer, "mask": npc.collision_mask, "mode": npc.freeze_mode}
	var v0: Vector3 = npc.linear_velocity
	npc.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	var body := ActiveBody.new()
	body.name = "ActiveBody"
	body.process_priority = -100         # the parts are placed before the figure's rig draws them
	add_child(body)
	var ctl: Dictionary = (c.get("controller", {}) as Dictionary).duplicate(true)
	body.build(npc, ctl, true, bool(ctl.get("feet", {}).get("on", false)))
	if bool(ctl.get("control", {}).get("on", false)):
		body.take_control()
	var hips: RigidBody3D = body.bodies["hips"]
	var k: Transform3D = npc.global_transform.affine_inverse() * hips.global_transform
	npc.collision_layer = saved["layer"]   # shots and blasts still find them; nothing is pushed by it
	var mass := 0.0
	for b: RigidBody3D in body.bodies.values():
		b.add_collision_exception_with(npc)
		b.linear_velocity = v0
		mass += b.mass
	var push := 0.0
	if why == "shot" and info.get("dir") is Vector3:
		var torso: RigidBody3D = body.bodies.get("torso", hips)
		var dir: Vector3 = info["dir"]
		dir = Vector3(dir.x, 0.0, dir.z).normalized()
		var at: Vector3 = info["at"] if info.get("at") is Vector3 else torso.global_position
		push = float(c.get("shot_push", 90.0))
		torso.apply_impulse(dir * push, at - torso.global_position)
	var span: Array = c.get("stagger_s", [0.6, 1.4])
	var speed := flat + push / maxf(mass, 1.0)
	var length := lerpf(float(span[0]), float(span[1]), clampf(speed / float(c.get("stagger_below", 4.5)), 0.0, 1.0))
	active[npc.get_instance_id()] = {"npc": npc, "body": body, "t": 0.0, "length": length, "decay": -1.0, "k": k, "saved": saved, "s0": {}, "why": why}
	npc.staggering = true
	var left := _left.bind(npc.get_instance_id())
	active[npc.get_instance_id()]["left"] = left
	npc.tree_exiting.connect(left, CONNECT_ONE_SHOT)
	stats["built"] += 1


## Taken out of the world while staggering (a passer-by tidied away, the area unloaded): the powered
## body goes at once, before it draws a figure that is no longer there.
func _left(id: int) -> void:
	if not active.has(id):
		return
	var body: Node = active[id]["body"]
	active.erase(id)
	if is_instance_valid(body):
		body.set_process(false)
		body.set_physics_process(false)
		body.queue_free()


func _step(e: Dictionary, delta: float) -> void:
	var npc = e["npc"]
	var body: Node = e["body"]
	if not is_instance_valid(npc) or not npc.is_inside_tree():
		for id in active.keys():          # (gone from the world mid-stagger: the powered body goes with them)
			if active[id] == e:
				_left(id)
		return
	var hips: RigidBody3D = body.bodies["hips"]
	npc.global_transform = hips.global_transform * (e["k"] as Transform3D).affine_inverse()      # the shared body follows the hips
	e["t"] = float(e["t"]) + delta
	if _car_coming(npc) or (npc.legless and not break_leg):
		_hand_over(e)                    # a loose body for the car to meet, as before, not a moved one; and nobody steps on a leg shot off mid-stagger
		return
	if float(e["decay"]) < 0.0:
		if float(e["t"]) >= float(e["length"]) or not body.trying or npc.dead:
			body.trying = false          # no more torques: the springs fade
			e["decay"] = 0.0
			e["s0"] = body.share.duplicate()
		return
	e["decay"] = float(e["decay"]) + delta
	var span := maxf(float(conf().get("decay_s", 0.25)), 0.01)
	var f := clampf(1.0 - float(e["decay"]) / span, 0.0, 1.0)
	for part_name in body.joints:
		body.set_strength(part_name, float(e["s0"].get(part_name, 1.0)) * f)
	if float(e["decay"]) >= span:
		_hand_over(e)


func _car_coming(npc: Node) -> bool:
	var r := float(conf().get("car_clear_m", 2.5))
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not (v is Node3D):
			continue
		var to: Vector3 = npc.global_position - v.global_position
		var vv = v.get("linear_velocity")
		if to.length() < r and vv is Vector3 and (vv as Vector3).dot(to.normalized()) > 2.0:
			return true
	return false


## A shot or a blast at someone already staggering pushes the part it hits.
func _poke(e: Dictionary, info: Dictionary) -> void:
	var body: Node = e["body"]
	if not (info.get("at") is Vector3) or not is_instance_valid(body):
		return
	var at: Vector3 = info["at"]
	var best: RigidBody3D = null
	for b: RigidBody3D in body.bodies.values():
		if best == null or b.global_position.distance_to(at) < best.global_position.distance_to(at):
			best = b
	var dir: Vector3 = info["dir"] if info.get("dir") is Vector3 else (at - best.global_position)
	best.apply_impulse(dir.normalized() * float(conf().get("poke_push", 60.0)), at - best.global_position)


## The powered body goes; the person's own body takes the hips' place and speed, and the passive
## ragdoll starts from the pose.
func _hand_over(e: Dictionary, evicted := false) -> void:
	var npc = e["npc"]
	var body: Node = e["body"]
	var keep := break_twice and evicted
	for id in active.keys():
		if active[id] == e and not keep:
			active.erase(id)
	stats["handed"] += 1
	if is_instance_valid(npc) and npc.is_inside_tree():
		var pose := {}
		for part_name in body.bodies:
			var b: RigidBody3D = body.bodies[part_name]
			pose[part_name] = [b.global_transform.orthonormalized(), b.linear_velocity, b.angular_velocity]
		if record:
			var at := {}
			for part_name in pose:
				at[part_name] = pose[part_name][0]
			handed.append({"id": npc.get_instance_id(), "npc": npc, "pose": at, "frame": Engine.get_process_frames(), "evicted": evicted})
		var hips: RigidBody3D = body.bodies["hips"]
		npc.global_transform = hips.global_transform * (e["k"] as Transform3D).affine_inverse()
		var saved: Dictionary = e["saved"]
		npc.collision_layer = saved["layer"]
		npc.collision_mask = saved["mask"]
		npc.freeze = false
		npc.freeze_mode = saved["mode"]
		npc.set_physics_process(true)
		npc.linear_velocity = hips.linear_velocity
		npc.angular_velocity = hips.angular_velocity
		if npc.legless:
			npc._topple()
		npc.tip_over()                       # still on their feet: they fall from here
		npc.staggering = false
		if npc.tree_exiting.is_connected(e["left"]):
			npc.tree_exiting.disconnect(e["left"])
		var fig: Node3D = npc.figure
		if npc.limp and npc._limp != null:
			npc._limp_shown = true
			npc._limp.start({} if break_pose else pose)
		elif fig != null:
			for part_name in fig.parts:
				fig.parts[part_name].transform = fig.rest_of(part_name)
			fig.limp = false
	if not keep:
		body.queue_free()
