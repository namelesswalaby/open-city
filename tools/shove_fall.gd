extends Node
## Check: a person knocked off their feet really falls, lies still where they landed, and gets up with their feet on
## the ground (item 687b-2; Windows 625 saw one stand frozen at a lean for 2 s, then jump upright and off the ground).
## In the real game, on pads of its own 60 m over the ground, one person to a pad, all at once:
##   lean, back, side   standing on the flat, tipped 20 degrees forward, back and to one side, let go of at rest
##   upturned           on their head on the flat, 5 degrees off straight
##   down_hill          standing on a 20 degree slope, tipped 20 degrees down it
##   log                lying across an 8 degree slope, where they would roll like a log (core/npc.gd, roll_brake; at 12 it creeps, before this item too)
##   shove1, shove2     the player's own _bump_down with the rule base:active_ragdoll on: stagger, then go loose
##   plain              the same with the rule off
## F1 each is lying (their long axis at least 60 degrees from upright) within FALL_S of going loose;
## F2 the one across the slope stays there: less than ROLL_M in the 3 s after the first second;
## F3 as they get up, their body is never more than LIFT_M over where it stands nor SINK_M under, and they end on it;
## F4 (with a window: the drawn person) no part of the trunk moves more than JUMP_M in one frame of the get-up, and one
##    foot at least is within FOOT_M of the ground in every frame of it (or no higher than it lay).
##     godot [--headless] --fixed-fps 60 --path . tools/shove_fall.tscn -- --solo --map=base:region
## Ends with SHOVE_FALL: PASS or FAIL. Faults: --npc-break=brake (the brake stops a fall as it did), --npc-break=lift
## (up in one step, 0.4 m too high, as it was), --npc-break=roll (no brake at all: the log rolls), --npc-break=balance (nothing
## tips over somebody let go straight up),
## --npc-break=yaw (their heading read as it was: turned about in one frame as they rise),
## --npc-break=hurry (off and turning before they are up).

const FALL_S := 2.0
const ROLL_M := 1.4             # (it creeps 0.93 m, as it did before this item; with no brake 1.92)
const LIFT_M := 0.06
const SINK_M := 0.1
const JUMP_M := 0.12
const FOOT_M := 0.12
const PAD := 9.0
const RULE := "base:active_ragdoll"

var main: Node
var me: Node3D
var failed := 0
var cases := []
var base := Vector3.ZERO


func _ready() -> void:
	# Read the finished skin after the figure and the contact pass.
	process_priority = 3
	process_priority = 1000          # after the figure is drawn
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("SHOVE_FALL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _pad(i: int, slope: float) -> Transform3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(PAD - 1.0, 1.0, PAD - 1.0)
	shape.position.y = -0.5
	body.add_child(shape)
	var seen := MeshInstance3D.new()
	seen.mesh = BoxMesh.new()
	seen.mesh.size = shape.shape.size
	seen.position.y = -0.5
	body.add_child(seen)
	main.add_child(body)
	body.global_transform = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(slope)), base + Vector3((i % 3) * PAD, 0, (i / 3) * PAD))
	return body.global_transform


func _person(at: Vector3, pick: int) -> Node:
	return main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "pick": pick,
		"nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true})


func run() -> void:
	main = get_parent()
	get_tree().create_timer(100.0).timeout.connect(func():
		print("SHOVE_FALL: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value(RULE, false)
	Net.ui_open = false
	me = main.local_player()
	base = me.global_position + Vector3(0, 60, 0)
	_add("plain", 0.0, Basis(), 0)
	me.teleport(base + Vector3(-2.5, 1.0, -2.5))
	_add("lean", 0.0, Basis(Vector3.RIGHT, deg_to_rad(20)), 1)
	_add("back", 0.0, Basis(Vector3.RIGHT, deg_to_rad(-20)), 2)
	_add("side", 0.0, Basis(Vector3.BACK, deg_to_rad(20)), 3)
	_add("upturned", 0.0, Basis(Vector3.RIGHT, deg_to_rad(175)), 4)
	_add("down_hill", 20.0, Basis(Vector3.RIGHT, deg_to_rad(20)), 5)
	_add("log", 8.0, Basis(Vector3.BACK, deg_to_rad(90)), 6)
	_add("shove1", 0.0, Basis(), 7)
	_add("shove2", 0.0, Basis(), 8)
	await _wait(2.0)
	for c in cases:
		if c["name"] == "plain":
			c["npc"]._bump_down(me)
	await get_tree().physics_frame
	await get_tree().process_frame
	Rules.set_value(RULE, true)
	for c in cases:
		var n: RigidBody3D = c["npc"]
		if str(c["name"]).begins_with("shove"):
			n.linear_velocity = Vector3(0, 0, 2.0 if c["name"] == "shove1" else 3.0)
			n._bump_down(me)
		elif c["name"] != "plain":
			n._upright(false)
			n.knocked = 4.5
			var up: Vector3 = (c["pad"] as Transform3D).basis.y
			n.linear_velocity = Vector3.ZERO
			n.angular_velocity = Vector3.ZERO
			var half: float = n._half
			var axis: Vector3 = (c["tip"] as Basis).y
			# Its lowest end just clear of the pad.
			var clear: float = (half - 0.3) * absf(axis.dot(up)) + 0.3
			n.global_transform = Transform3D(c["tip"], (c["pad"] as Transform3D).origin + up * (clear / up.y + 0.02) * 1.0)
	set_process(true)
	c_on = true
	await _wait(9.5)
	c_on = false
	_judge()
	print("SHOVE_FALL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


var c_on := false


func _add(name: String, slope: float, tip: Basis, i: int) -> void:
	var pad := _pad(i, slope)
	var n := _person(pad.origin + Vector3(0, 0.9, 0), 300 + i)
	cases.append({"name": name, "npc": n, "pad": pad, "tip": tip, "loose": -1.0, "down": -1.0, "t": 0.0, "at": {}, "up_at": -1.0,
		"most": -INF, "least": INF, "jump": 0.0, "feet": -INF, "off": 0, "bones": [], "most_tip": 0.0, "end": 0.0, "drawn": false, "jump_at": 0.0, "off_at": 0.0, "lay": 0.0})


## Height over the pad's own plane, straight up.
func _over(c: Dictionary, p: Vector3) -> float:
	var pad: Transform3D = c["pad"]
	return (p - pad.origin).dot(pad.basis.y) / pad.basis.y.y


func _physics_process(delta: float) -> void:
	if not c_on:
		return
	for c in cases:
		var n: RigidBody3D = c["npc"]
		if not is_instance_valid(n):
			continue
		c["t"] += delta
		var tip := rad_to_deg(n.global_basis.y.angle_to(Vector3.UP))
		if tip > 90.0:
			tip = 180.0 - tip
		if c["loose"] < 0.0 and n._limp.active:
			c["loose"] = c["t"]
		if c["loose"] >= 0.0 and c["up_at"] < 0.0:
			var s: float = c["t"] - c["loose"]
			c["most_tip"] = maxf(c["most_tip"], tip)
			if tip >= 60.0 and c["down"] < 0.0:
				c["down"] = s
			for mark in [1.0, 2.0, 3.0, 4.0]:
				if s >= mark and not c["at"].has(mark):
					c["at"][mark] = n.global_position
			if n.axis_lock_angular_x:
				c["up_at"] = c["t"]
		if c["up_at"] >= 0.0:
			var o: float = _over(c, n.global_position) - n._half
			c["most"] = maxf(c["most"], o)
			c["least"] = minf(c["least"], o)
			c["end"] = o


func _process(_delta: float) -> void:
	if not c_on:
		return
	for c in cases:
		var n = c["npc"]
		if not is_instance_valid(n) or n.figure == null or n.figure.human == null:
			continue
		var h: Node3D = n.figure.human
		if h.frames.is_empty():
			continue
		c["drawn"] = true
		var now := []
		for k in ["hips", "chest", "head"]:
			now.append(h.global_transform * h.pos(k))
		var foot := INF
		for k in ["shoe_l", "shoe_r"]:
			foot = minf(foot, _over(c, h.global_transform * h.pos(k)))
		if c["up_at"] < 0.0:
			if n._limp.active and n.global_basis.y.y < 0.6:
				c["lay"] = foot
		elif c["t"] - c["up_at"] < 1.2:
			for i in now.size():
				var j: float = (now[i] as Vector3).distance_to(c["bones"][i]) if not c["bones"].is_empty() else 0.0
				if j > c["jump"]:
					c["jump"] = j
					c["jump_at"] = c["t"] - c["up_at"]
			c["feet"] = maxf(c["feet"], foot)
			if foot > maxf(FOOT_M + 0.08, c["lay"] + 0.02):
				c["off"] += 1
				c["off_at"] = c["t"] - c["up_at"]
		c["bones"] = now


func _judge() -> void:
	for c in cases:
		var w := str(c["name"])
		if not is_instance_valid(c["npc"]):
			_say(false, "%s: gone" % w)
			continue
		_say(c["down"] >= 0.0 and c["down"] <= FALL_S, "F1 %s: %s of going loose; at most %.0f degrees over" % [w, ("lying within %.2f s" % c["down"]) if c["down"] >= 0.0 else "never lay down in the time", c["most_tip"]])
		if w == "log":
			var moved: float = (c["at"][4.0] as Vector3).distance_to(c["at"][1.0]) if c["at"].has(4.0) else INF
			_say(moved < ROLL_M, "F2 log: %.2f m in 3 s (under %.1f); at 2, 3 and 4 s %s" % [moved, ROLL_M, [2.0, 3.0, 4.0].map(func(m): return snappedf((c["at"].get(m, Vector3.INF) as Vector3).distance_to(c["at"][1.0]), 0.01))])
		if c["up_at"] < 0.0:
			_say(false, "F3 %s: never got up" % w)
			continue
		_say(c["most"] < LIFT_M and c["least"] > -SINK_M and absf(c["end"]) < LIFT_M, "F3 %s: up %.1f s after going loose; their body %+.2f to %+.2f m from its standing height, ends %+.2f" % [w, c["up_at"] - c["loose"], c["least"], c["most"], c["end"]])
		if c["drawn"]:
			_say(c["jump"] < JUMP_M, "F4 %s: the trunk's largest move in one frame of the get-up %.3f m, %.2f s in (under %.2f)" % [w, c["jump"], c["jump_at"], JUMP_M])
			_say(c["off"] == 0, "F4 %s: both feet off the ground in %d frames; the lower foot at most %.2f m up%s" % [w, c["off"], c["feet"] - 0.08, (", last %.2f s in" % c["off_at"]) if c["off"] else ""])
	if not cases.any(func(c): return c["drawn"]):
		print("SHOVE_FALL note: nobody is drawn without a window, so F4 was not judged")
