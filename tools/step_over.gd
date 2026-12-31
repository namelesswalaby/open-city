extends Node
## Check (item 171; walaby, 2026-12-07 13:25: "Small objects on the ground block the player when
## the player should be able to step on or over them"): a course of low things, walked and run
## over without a jump, and a wall that still stops the body.
##     -- --host --stepover --port=N                     (no window; about two minutes)
##     -- --join=127.0.0.1 --stepover --port=N           beside it, a few seconds later: the guest
##                                                       walks its own course (its own machine moves
##                                                       its own body) and the host watches it
##     ... --stepover-break     step height 0, the walk as it was before item 171: must FAIL
## The course stands on a floor high in the air (so nothing of the city is in the way): the
## host's at AT, the guest's GUEST_OFF along. One thing at a time is put 1.5 m ahead of the
## player, who holds move_fwd (and sprint, for the running ones) for up to TIME s:
##   S1  boxes 0.1 to 0.5 m high and 0.6 deep (a kerb, a step, a crate), in all four facings,
##       walking and running: each crossed, the feet on its top on the way, no jump, never
##       held up for STALL s;
##   S2  a plank 0.05 m and a beam 0.25 m high and 0.15 m thin (a sill, a fallen post): crossed;
##   S3  a 15 degree ramp with a 0.3 m box on it: up it and over;
##   S4  a stair of six 0.17 m risers on 0.3 m treads: up to the top;
##   S5  a wall 0.8 m high, all four facings, walking and running: it stops the body short
##       of it, and nothing is stepped onto;
##   S6  the step height is the data file's (movement/on_foot.json "step" "height"): a box
##       0.1 m over it stops the body;
##   S7  (host, with a guest) the host saw the guest's body go up its stair and over its boxes.
##   S8  stairs with treads about as deep as the body is round (0.34 to 0.40 m, risers 0.15 to 0.20 m),
##       walked at from three distances: up every one. --stepover-break=treads (the step up tried at
##       one distance only, as it was) must FAIL here and nowhere else.
## The host ends STEPOVER: PASS or STEPOVER: FAIL (n); the guest STEPOVER guest: PASS or FAIL (n).

const Movement := preload("res://core/movement.gd")

const FLOOR := 60.0
const AT := Vector3(300.0, 0.0, -300.0)
const GUEST_OFF := Vector3(0.0, 0.0, 40.0)
const TIME := 4.0
const STALL := 0.6
const AHEAD := 1.5                 # how far in front of the player each thing stands
const PAST := 1.0                  # how far beyond its far side counts as over it
const WATCH := 360.0               # the host watches the guest this long at most (a guest on the old walk takes about 4 minutes)

var main: Node
var me: Node3D
var failed := 0
var guest := false
var base := Vector3.ZERO           # this machine's course
var _things: Array = []
var _watched := false


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	guest = not args.has("--host")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	base = AT + (GUEST_OFF if guest else Vector3.ZERO)
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
	me.step_far_only = args.has("--stepover-break=treads")
	if args.has("--stepover-break"):
		Movement.conf()["step"]["height"] = 0.0
	var step: float = float(Movement.conf()["step"]["height"])
	print("STEPOVER %s: step height %.2f m (movement/on_foot.json), climb from %.2f m" % ["guest" if guest else "host", step, float(Movement.conf()["climb"]["least"])])
	# Both machines build both floors: each sees the other's body standing on something.
	for at in [AT, AT + GUEST_OFF]:
		_box(at, Vector3(0, -0.5, 0), Vector3(30, 1, 30), 0.0, false)
	await _wait(0.5)
	var watching: bool = multiplayer.is_server() and args.has("--stepover-guest")
	if watching:
		_watch_guest()                             # beside the course: the guest walks its own at the same time

	var facings := {"north": 0.0, "west": PI * 0.5, "south": PI, "east": -PI * 0.5}
	# S1: boxes in four facings, walking and running.
	var worst := {}
	var s1_failed := failed
	for run_it in [false, true]:
		for face in facings:
			for h in [0.1, 0.2, 0.3, 0.4, 0.5]:
				var r := await _try(facings[face], run_it, [[AHEAD, 0.6, h, 0.0]])
				var ok: bool = r["over"] and r["top"] >= h - 0.06 and r["stall"] < STALL and not r["jumped"]
				if not ok:
					_say(false, "S1 a box %.2f m high, %s, %s: %s" % [h, face, "running" if run_it else "walking", _told(r)])
				worst[h] = maxf(float(worst.get(h, 0.0)), r["t"])
	_say(failed == s1_failed, "S1 boxes walked and run over in four facings (the slowest crossing by height: %s)" % ", ".join(worst.keys().map(func(k): return "%.1f m %.2f s" % [k, worst[k]])))

	# S2: thin things.
	for thing in [[0.05, 0.3, "a plank"], [0.25, 0.15, "a beam"]]:
		for run_it in [false, true]:
			var r := await _try(0.0, run_it, [[AHEAD, thing[1], thing[0], 0.0]])
			_say(r["over"] and r["stall"] < STALL and not r["jumped"], "S2 %s %.2f m high and %.2f m across, %s: %s" % [thing[2], thing[0], thing[1], "running" if run_it else "walking", _told(r)])

	# S3: a ramp with a box on it.
	for run_it in [false, true]:
		var slope := deg_to_rad(15.0)
		# The ramp: 6 m long, rising from the floor 0.5 m ahead; the box on it 2.5 m up the ramp.
		var r := await _try(0.0, run_it, [[0.5, 6.0, 0.0, slope], [0.5 + 2.5 * cos(slope), 0.6, 0.3, -1.0]], 6.0)
		_say(r["over"] and r["stall"] < STALL and r["top"] > 2.5 * sin(slope) + 0.25, "S3 a 15 degree ramp with a 0.30 m box on it, %s: %s" % ["running" if run_it else "walking", _told(r)])

	# S4: a stair.
	for run_it in [false, true]:
		var stair: Array = []
		for i in 6:
			stair.append([AHEAD + 0.3 * i, 0.3 * (6 - i) + 1.5, 0.17 * (i + 1), 0.0])
		var r := await _try(0.0, run_it, stair, 6.0, AHEAD + 0.3 * 6 + 0.5)
		_say(r["top"] >= 6 * 0.17 - 0.05 and r["stall"] < STALL and not r["jumped"], "S4 a stair of six 0.17 m risers, %s: up to %.2f m of %.2f (%s)" % ["running" if run_it else "walking", r["top"], 6 * 0.17, _told(r)])

	# S8: stairs whose treads are about as deep as the body is round.
	var stuck: Array = []
	var stairs := 0
	for riser in [0.15, 0.18, 0.2]:
		for tread in [0.34, 0.36, 0.38, 0.4]:
			for ahead in [1.5, 1.63, 1.81]:
				var stair: Array = []
				for i in 6:
					stair.append([ahead + tread * i, tread * (6 - i) + 1.5, riser * (i + 1), 0.0])
				var r := await _try(0.0, false, stair, 6.0, ahead + tread * 6 + 0.5)
				stairs += 1
				if r["top"] < 6 * riser - 0.05 or r["stall"] >= STALL or r["jumped"]:
					stuck.append("%.2f on %.2f from %.2f m, up to %.2f" % [riser, tread, ahead, r["top"]])
	_say(stuck.is_empty(), "S8 up %d of %d stairs with treads of 0.34 to 0.40 m%s" % [stairs - stuck.size(), stairs, "" if stuck.is_empty() else "; stuck: " + "; ".join(stuck.slice(0, 4))])

	# S5: a wall still stops.
	var stopped := 0
	for run_it in [false, true]:
		for face in facings:
			var r := await _try(facings[face], run_it, [[AHEAD, 0.3, 0.8, 0.0]], 2.5)
			var held: bool = not r["over"] and r["far"] < AHEAD - 0.2 and r["top"] < 0.1 and r["rose"] < 0.01
			if held:
				stopped += 1
			else:
				_say(false, "S5 a wall 0.80 m high, %s, %s, went over or onto it: %s" % [face, "running" if run_it else "walking", _told(r)])
	_say(stopped == 8, "S5 a wall 0.80 m high stopped the body %d times of 8 (four facings, walking and running)" % stopped)

	# S6: just over the data's step height stops.
	if step > 0.0:
		var r := await _try(0.0, false, [[AHEAD, 0.6, step + 0.1, 0.0]], 2.5)
		_say(not r["over"] and r["top"] < 0.1, "S6 a box %.2f m high (0.1 over the data's step) stops the body: %s" % [step + 0.1, _told(r)])
	else:
		_say(false, "S6 the data's step height is 0: nothing is stepped onto")

	# S7: the host watched the guest's body.
	if watching:
		while not _watched:
			await get_tree().physics_frame
	print("STEPOVER%s: %s" % [" guest" if guest else "", "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit()


## One run at the things: [[distance ahead of its near side, depth, height, slope]] (slope > 0:
## a ramp whose foot is at that distance; -1: the box stands on the last ramp's surface).
## Returns {over, top, stall, t, far, rose, jumped, side}.
func _try(yaw: float, run_it: bool, things: Array, most := TIME, goal := -1.0) -> Dictionary:
	while not is_instance_valid(me):                  # (the host went away and the quit is on its way)
		await get_tree().physics_frame
	for t in _things:
		t.queue_free()
	_things.clear()
	var dir := Vector3(-sin(yaw), 0.0, -cos(yaw))
	var far := 0.0
	var ramp_slope := 0.0
	var ramp_foot := 0.0
	for th in things:
		var d: float = th[0]
		var depth: float = th[1]
		var h: float = th[2]
		var slope: float = th[3]
		if slope > 0.0:
			ramp_slope = slope
			ramp_foot = d
			var mid := d + depth * 0.5 * cos(slope)
			var b := _box(base, dir * mid + Vector3.UP * (depth * 0.5 * sin(slope) - 0.05), Vector3(3.0, 0.1, depth), yaw, true)
			b.rotate_object_local(Vector3.RIGHT, slope)
			_things.append(b)
			far = maxf(far, d + depth * cos(slope))
		else:
			var lift := 0.0
			if slope < 0.0:                        # on the ramp: its foot on the surface there
				lift = (d - ramp_foot) * tan(ramp_slope)
			_things.append(_box(base, dir * (d + depth * 0.5) + Vector3.UP * (lift + h * 0.5), Vector3(3.0, h, depth), yaw, true))
			far = maxf(far, d + depth)
	if goal < 0.0:
		goal = far + PAST
	me.velocity = Vector3.ZERO
	me.rotation.y = yaw
	me.global_position = base + Vector3(0, FLOOR + 0.05, 0)
	me.stamina = 1.0
	for i in 15:
		await get_tree().physics_frame
	var from: Vector3 = me.global_position
	var rose0: float = me.stepped_up
	var out := {"over": false, "top": 0.0, "stall": 0.0, "t": 0.0, "far": 0.0, "rose": 0.0, "jumped": false, "side": 0.0}
	Input.action_press("move_fwd")
	if run_it:
		Input.action_press("sprint")
	var t := 0.0
	var last := from
	var still := 0.0
	while t < most:
		await get_tree().physics_frame
		if not is_instance_valid(me):              # the host went away (a guest): nothing more to walk
			print("STEPOVER guest: FAIL (the host went away mid-course, %d failed before)" % failed)
			get_tree().quit()
			return out
		t += 1.0 / 60.0
		var p: Vector3 = me.global_position
		var along := (p - from).dot(dir)
		out["far"] = maxf(out["far"], along)
		out["side"] = maxf(out["side"], absf((p - from).dot(Vector3(dir.z, 0, -dir.x))))
		if along < far + 0.2:
			out["top"] = maxf(out["top"], p.y - from.y)
		if me.velocity.y > 2.5:
			out["jumped"] = true
		if (p - last).length() < 0.5 * (1.0 / 60.0):
			still += 1.0 / 60.0
			out["stall"] = maxf(out["stall"], still)
		else:
			still = 0.0
		last = p
		if along >= goal:
			out["over"] = true
			break
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	out["t"] = t
	out["rose"] = me.stepped_up - rose0
	return out


func _told(r: Dictionary) -> String:
	return "over %s, feet up to %.2f m, %.2f m on, held up %.2f s at most, %.2f s, stepped up %.2f m in all, %.2f m aside%s" % [
		r["over"], r["top"], r["far"], r["stall"], r["t"], r["rose"], r["side"], ", a jump" if r["jumped"] else ""]


## The host: watch the guest's own body walk its course (its machine moves it; the host is told).
func _watch_guest() -> void:
	var t := 0.0
	var them: Node3D = null
	var top := 0.0
	var seen := 0
	while t < WATCH:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if them == null or not is_instance_valid(them) or them.is_queued_for_deletion():
			if seen > 0:
				break                                  # it was here and has gone: its course is done (a freed node reads as null)
			them = null
			for p in main.players.get_children():
				if p != me and p is Node3D and not p.is_queued_for_deletion():
					them = p
		if them == null:
			continue
		var p: Vector3 = them.global_position
		var flat := Vector2(p.x - (AT + GUEST_OFF).x, p.z - (AT + GUEST_OFF).z)
		if flat.length() < 12.0 and p.y > FLOOR - 1.0:
			seen += 1
			top = maxf(top, p.y - FLOOR)
	_watched = true
	_say(seen > 600 and top >= 6 * 0.17 - 0.08, "S7 the host saw the guest's own body on its course %d steps, as high as %.2f m (its stair's top %.2f)" % [seen, top, 6 * 0.17])


func _box(at: Vector3, center: Vector3, size: Vector3, yaw: float, add := true) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = at + Vector3(center.x, FLOOR + center.y, center.z)
	body.rotation.y = yaw
	return body


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("STEPOVER ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
