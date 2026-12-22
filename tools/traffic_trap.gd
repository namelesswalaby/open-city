extends Node
## Traffic's blind reverse and full-lock orbit, reproduced (item 784; Gemini row 368, review 112 [b] row 352,
## Windows 631's Borg 220 that circled by Gully's for over 90 s). A check, no fix: it is meant to FAIL on the
## code it was written against, for the reasons named, until mods/base/scripts/ambient.gd is mended.
##
## Two cases, staged at once on base:region by the junction near Gully's (Windows 631's, about -6450, 7850),
## each car spawned and driven by ambient.gd as any traffic car, other traffic taken off near them:
##   REVERSE  a car in its lane mid-stretch with a wall across the whole road WALL_AHEAD m ahead of its nose.
##            It must back up (ambient: 5 s still, then throttle -1.0 at steer 0.8 for 1.2 to 2.4 s, then a
##            6 s dodge). FAIL if a wheel goes more than OFF_LIMIT m past the asphalt's edge while it backs
##            up or dodges. UNKNOWN if it never backed up (the case did not happen).
##   ORBIT    a Borg 220 at the junction's mouth, across its lane, with the point ambient aims it at inside
##            its full-lock turning circle (radius: wheelbase / tan(max_steer)). FAIL if its heading turns
##            through ORBIT_TURNS whole turns the same way within CASE_FOR s (one run, not the net). PASS only
##            if it is seen DEPART_M from where it was staged; lost first, or never gone, is UNKNOWN. UNKNOWN
##            too if its aim was not inside the circle when staged (the case did not happen).
## REVERSE PASSes only when a back-up and its dodge are seen to their end. Before staging, _replay() feeds
## made-up traces (Codex row 395's three false passes and a control) to the orbit's verdict: a wrong answer
## is FAIL. "--trap-break=old" puts back the net count and the PASS without a departure, which the replay catches.
## Both cases run CASE_FOR s of game time. Last line: "TRAFFICTRAP: PASS", "FAIL" (exit 2) or "UNKNOWN" (exit 3).
## Made faults (--trap-break=...): "nowall" stages no wall, "wide" stages the Borg along its lane with its
## aim well outside the circle: each removes its case, which must then end UNKNOWN, never a vacuous PASS.

# The limits, written before the first run (item 784):
const CASE_FOR := 90.0          # seconds of game time each case is watched
const OFF_LIMIT := 0.5          # metres a wheel may be past the asphalt's edge (a tyre on the kerb's lip is not off the road)
const ORBIT_TURNS := 2.0        # whole turns of heading the same way in CASE_FOR: no car on a street does two
const DEPART_M := 30.0          # item 784 run 2: the orbit case PASSes only when the car is seen this far from where it was staged
                                # (a full-lock circle of a Borg 220 stays inside 16.6 m of it)
const REVERSAL := PI * 0.25     # a run of turning the same way ends when the heading comes back this far from its farthest
const WALL_AHEAD := 0.5        # metres from the reversing car's nose to the wall (3 m was tried first: after its 4 s of patience
                                # the car drove into it, bounced back over 1 m/s and was never still for 5 s, so never backed up)
const SPOT := Vector2(-6450.0, 7850.0)
const KEEP_CLEAR := 90.0        # metres round the cases in which other traffic is taken off
# Where the Borg is put on its stretch j>n: metres along from j's middle, metres right of the road's middle,
# its facing as so much along the stretch and so much to its right, and its speed (m/s).
const POSES := [
	[2.0, 3.5, 0.0, -1.0, 0.0],       # 0: at the mouth, across its lane facing the oncoming side
	[2.0, 3.5, -1.0, 0.0, 0.0],       # 1: at the mouth, facing back into the junction
	[3.5, 8.25, 0.0, -1.0, 4.5],      # 2: just handed the stretch on a right turn (the old road's lane, 8.25 m short of the middle)
	[-3.5, -8.25, 0.0, 1.0, 4.5],     # 3: just handed the stretch on a left turn
	[12.0, -3.5, 1.0, 0.0, 4.5],      # 4: in the oncoming lane, 12 m on
	[2.0, 3.5, 0.0, 1.0, 0.0],        # 5: at the mouth, across its lane facing the kerb
]

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var brk: Array = []
var stand := Vector3.INF
var clock := 0.0


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trap-break="):
			brk.append(arg.get_slice("=", 1))
	call_deferred("_run")


func _hold_me() -> void:
	if stand != Vector3.INF and me.global_position.distance_to(stand) > 1.0:
		me.global_position = stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _end(verdict: String) -> void:
	print("TRAFFICTRAP: %s" % verdict)
	get_tree().quit(2 if verdict == "FAIL" else (3 if verdict == "UNKNOWN" else 0))


func _run() -> void:
	main = get_parent()
	var replay_ok := _replay()       # (a wrong answer is a fault in the last line; the cases still run, so each break shows)
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	# The junction nearest the spot, and two of its arms that are streets long enough to stage on.
	var got: Dictionary = city.on_road(Vector3(SPOT.x, 0.0, SPOT.y))
	if got.is_empty():
		print("TRAFFICTRAP: no road near %s" % SPOT)
		_end("UNKNOWN")
		return
	var ends: Array = got["ends"]
	var j: Vector2i = ends[0] if city.corner_flat(ends[0]).distance_to(SPOT) < city.corner_flat(ends[1]).distance_to(SPOT) else ends[1]
	var arms: Array = city.arms(j).filter(func(n): return city.corner_flat(n).distance_to(city.corner_flat(j)) > 70.0)
	arms.sort_custom(func(x, y): return city.corner_flat(x).distance_to(city.corner_flat(j)) > city.corner_flat(y).distance_to(city.corner_flat(j)))
	if arms.size() < 2:
		print("TRAFFICTRAP: junction %s has %d arms over 70 m" % [j, arms.size()])
		_end("UNKNOWN")
		return
	var n_orbit: Vector2i = arms[0]
	var n_rev: Vector2i = arms[1]
	var jp: Vector3 = city.corner_pos(j)
	var dir_rev: Vector3 = ((city.corner_pos(n_rev) - jp) * Vector3(1, 0, 1)).normalized()
	stand = jp + dir_rev * 30.0 + Vector3(0, 18.0, 0)
	stand.y = city.height(stand.x, stand.z) + 18.0
	_hold_me()
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < 60000:
		_hold_me()
		await get_tree().create_timer(0.25).timeout
	for o: Dictionary in ambient.cars.duplicate():
		_take_off(o)
	Rules.set_value("base:traffic", 4)          # (a few wanted, so the two staged are not taken off as surplus; the rest cleared near them)
	print("TRAFFICTRAP junction %s at %s; reverse on %s>%s, orbit on %s>%s; break %s" % [j, jp.round(), j, n_rev, j, n_orbit, brk])

	# REVERSE: in its lane 40 m along, facing away from the junction, a wall across the road ahead.
	var lane_r: float = ambient._lane_off(city, j, n_rev, 0)
	var p_rev: Vector3 = jp + dir_rev * 40.0 + ambient._right(dir_rev) * lane_r
	var rev := _stage("base:sedan",p_rev, dir_rev, j, n_rev)
	var wall: StaticBody3D = null
	if not brk.has("nowall") and not rev.is_empty():
		wall = StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(30.0, 3.0, 1.0)
		shape.shape = box
		wall.add_child(shape)
		main.add_child(wall)
		var at: Vector3 = p_rev + dir_rev * (float(rev["half"]) + WALL_AHEAD + 0.5)
		wall.global_transform = Transform3D(Basis.looking_at(dir_rev, Vector3.UP), Vector3(at.x, city.height(at.x, at.z) + 1.5, at.z))

	# ORBIT: a Borg 220 at the mouth of its stretch, across its lane, its aim inside its turning circle.
	var dir_o: Vector3 = ((city.corner_pos(n_orbit) - jp) * Vector3(1, 0, 1)).normalized()
	var right_o: Vector3 = ambient._right(dir_o)
	var lane_o: float = ambient._lane_off(city, j, n_orbit, 0)
	var pose: Array = POSES[0]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trap-pose="):
			pose = POSES[int(arg.get_slice("=", 1))]
	var p_orb: Vector3 = jp + dir_o * float(pose[0]) + right_o * float(pose[1])
	var face: Vector3 = (dir_o * float(pose[2]) + right_o * float(pose[3])).normalized()
	var start_speed: float = float(pose[4])
	if brk.has("wide"):
		p_orb = jp + dir_o * 30.0 + right_o * lane_o
		face = dir_o
	var orb := _stage("base:borg_220", p_orb, face, j, n_orbit)
	if rev.is_empty() or orb.is_empty():
		print("TRAFFICTRAP: a staged car could not be spawned (reverse %s, orbit %s)" % [not rev.is_empty(), not orb.is_empty()])
		_end("UNKNOWN")
		return
	var ov: Node3D = orb["node"]
	ov.linear_velocity = face * start_speed
	print("TRAFFICTRAP orbit pose %s" % [pose])
	var zs: Array = ov.find_children("*", "VehicleWheel3D", true, false).map(func(w): return w.position.z)
	var wb: float = zs.max() - zs.min() if zs.size() >= 2 else 2.6
	var radius: float = wb / tan(float(ov.max_steer))
	var aim: Vector3 = _aim(orb)
	var aim_local: Vector3 = ov.global_transform.affine_inverse() * Vector3(aim.x, ov.global_position.y, aim.z)
	var centre_local := Vector3(signf(aim_local.x) * radius, 0.0, 0.0)       # (left is +x: the centre of a full-lock turn towards the aim)
	var aim_in: float = Vector2(aim_local.x - centre_local.x, aim_local.z).length()
	print("TRAFFICTRAP orbit staged: a %s, wheelbase %.2f m, max steer %.2f, full-lock radius %.2f m; its aim %.2f m from that turn's centre (%s the circle)" % [ov.def_id, wb, ov.max_steer, radius, aim_in, "inside" if aim_in < radius else "outside"])
	print("TRAFFICTRAP reverse staged: a %s in its lane %.1f m off the middle, %s" % [rev["node"].def_id, lane_r, "a wall %.1f m ahead of its nose" % WALL_AHEAD if wall != null else "no wall [break nowall]"])

	# Watch both.
	var rv: Node3D = rev["node"]
	var backs := 0
	var was_back := false
	var rev_worst := 0.0
	var rev_worst_why := ""
	var rev_off_at := -1.0
	var ow: Dictionary = _orbit_new(ov.global_position, ov.global_rotation.y)
	var rev_done := false            # a back-up and its dodge both seen to their end while watched
	var rev_fail_where := ""
	var lock_steps := 0
	var steps := 0
	var fast_steps := 0
	var in_circle_steps := 0
	var orb_worst := 0.0
	var rev_lost := ""
	var orb_lost := ""
	var orb_gone_from: Vector3 = ov.global_position
	var orb_t := 0.0
	var back_worst := 0.0           # metres past the edge while backing up, and in the dodge after it
	var dodge_worst := 0.0
	while clock < CASE_FOR and (rev_lost == "" or orb_lost == ""):
		await get_tree().physics_frame
		clock += get_physics_process_delta_time()
		_hold_me()
		for o: Dictionary in ambient.cars.duplicate():
			if not is_same(o, rev) and not is_same(o, orb) and is_instance_valid(o["node"]) and (Vector2(o["node"].global_position.x, o["node"].global_position.z) - Vector2(jp.x, jp.z)).length() < KEEP_CLEAR:
				_take_off(o)
		if rev_lost == "" and (not is_instance_valid(rv) or not ambient.cars.has(rev)):
			rev_lost = "left ambient's cars at %.1f s (%s)" % [clock, ambient.gone_log.slice(-1)]
		if orb_lost == "" and (not is_instance_valid(ov) or not ambient.cars.has(orb)):
			orb_lost = "left ambient's cars at %.1f s, %.0f m from the junction (%s)" % [clock, (orb_gone_from - jp).length(), ambient.gone_log.slice(-1)]
		if int(clock * 60.0) % 120 == 0 and rev_lost == "" and orb_lost == "":
			print("TRAFFICTRAP t %.0f s: reverse speed %.1f still %.1f wait %.1f back %.1f dodge %.1f, at %.1f m along; orbit speed %.1f steer %.2f, %.2f turns, on %s>%s" % [clock, rv.linear_velocity.length(), rev["still"], rev["wait"], rev["back"], rev["dodge"],
				((rv.global_position - jp) * Vector3(1, 0, 1)).dot(dir_rev), ov.linear_velocity.length(), ov.in_steer, float(ow["turned"]) / TAU, orb["a"], orb["b"]])
		# REVERSE
		if rev_lost == "":
			var backing: bool = float(rev["back"]) > 0.0
			if backs > 0 and not backing and float(rev["dodge"]) <= 0.0:
				rev_done = true
			if backing and not was_back:
				backs += 1
				print("TRAFFICTRAP reverse: backs up at %.1f s (throttle %.1f, steer %.2f, for %.1f s, then a 6 s dodge)" % [clock, rv.in_throttle, rv.in_steer, rev["back"]])
			was_back = backing
			if backing or float(rev["dodge"]) > 0.0:
				var off := _wheels_off(rv)
				if backing:
					back_worst = maxf(back_worst, off[0])
				else:
					dodge_worst = maxf(dodge_worst, off[0])
				if off[0] > rev_worst:
					rev_worst = off[0]
					rev_worst_why = "%s at %.1f s, %s (throttle %.1f, steer %.2f), %.2f m past the edge" % [off[1], clock, "backing up blind" if backing else "in the dodge after backing up", rv.in_throttle, rv.in_steer, off[0]]
				if off[0] > OFF_LIMIT and rev_off_at < 0.0:
					rev_off_at = clock
					rev_fail_where = _where(rev, rv)
					print("TRAFFICTRAP reverse: off the asphalt at %.1f s, %s" % [clock, rev_worst_why])
		# ORBIT
		if orb_lost == "":
			orb_gone_from = ov.global_position
			var was_orbit: bool = float(ow["orbit_at"]) >= 0.0
			_orbit_step(ow, clock, ov.global_rotation.y, ov.global_position)
			if not was_orbit and float(ow["orbit_at"]) >= 0.0:
				ow["where"] = _where(orb, ov)
				print("TRAFFICTRAP orbit: %.1f turns the same way by %.1f s, %s" % [float(ow["best_run"]) / TAU, clock, ow["where"]])
			steps += 1
			orb_t += get_physics_process_delta_time()
			if absf(float(ov.in_steer)) >= 0.99:
				lock_steps += 1
			if ov.linear_velocity.length() > 0.5:
				fast_steps += 1
			var a2: Vector3 = _aim(orb)
			var al: Vector3 = ov.global_transform.affine_inverse() * Vector3(a2.x, ov.global_position.y, a2.z)
			if Vector2(al.x - signf(al.x) * radius, al.z).length() < radius:
				in_circle_steps += 1
			orb_worst = maxf(orb_worst, _wheels_off(ov)[0])
	if orb_lost != "":
		ow["lost"] = orb_lost
	var bad: Array = []
	var unknown: Array = []
	if not replay_ok:
		bad.append("replay: the orbit's verdict gave a wrong answer to a made-up trace (the replay lines)")
	# REVERSE's verdict
	print("TRAFFICTRAP reverse: backed up %d times in %.0f s%s; worst past the asphalt %.2f m while backing up, %.2f m in the dodge after; the worst: %s" % [backs, clock, ", then " + rev_lost if rev_lost != "" else "", back_worst, dodge_worst, rev_worst_why if rev_worst_why != "" else "none"])
	var rev_v := "PASS"
	if rev_off_at >= 0.0:
		rev_v = "FAIL"
		bad.append("reverse: a wheel %.2f m past the asphalt (limit %.1f) from %.1f s (%.2f m backing up, %.2f m in the dodge), %s: ambient backs up %.1f to %.1f s at throttle -1.0 and steer 0.8 with no look behind, then dodges 6 s at 3.4 m aside, past its lines and obstacle braking" % [rev_worst, OFF_LIMIT, rev_off_at, back_worst, dodge_worst, rev_fail_where, 1.2, 2.4])
	elif backs == 0:
		rev_v = "UNKNOWN"
		unknown.append("reverse: the car never backed up (no case)")
	elif not rev_done:
		rev_v = "UNKNOWN"
		unknown.append("reverse: a back-up and its dodge were not seen to their end%s (no PASS without the whole manoeuvre)" % (", the car " + rev_lost if rev_lost != "" else " in %.0f s" % clock))
	print("TRAFFICTRAP reverse: %s" % rev_v)
	# ORBIT's verdict
	var lock_share: float = float(lock_steps) / maxf(1.0, float(steps))
	print("TRAFFICTRAP orbit: %.1f turns net, longest run the same way %.2f turns, farthest %.1f m from where staged, in %.0f s watched%s; full lock %.0f%% of steps; moving above 0.5 m/s %.0f%% of steps (which keeps ambient's still and idle at 0); aim inside the circle %.0f%% of steps; worst wheel past the asphalt %.2f m" % [float(ow["turned"]) / TAU, float(ow["best_run"]) / TAU, float(ow["far"]), orb_t, ", then " + orb_lost if orb_lost != "" else "", lock_share * 100.0, 100.0 * fast_steps / maxf(1.0, float(steps)), 100.0 * in_circle_steps / maxf(1.0, float(steps)), orb_worst])
	var ov_res: Array = _orbit_verdict(ow, aim_in < radius)
	var orb_v: String = ov_res[0]
	if orb_v == "FAIL":
		bad.append("orbit: the %s %s: its aim inside its %.2f m full-lock circle, ambient steers full lock and, moving, it is never 'still', so never backs out" % [ov.def_id, ov_res[1], radius])
	elif orb_v == "UNKNOWN":
		unknown.append("orbit: " + ov_res[1])
	print("TRAFFICTRAP orbit: %s (%s)" % [orb_v, ov_res[1]])
	if wall != null:
		wall.queue_free()
	print("TRAFFICTRAP: %d faults %s; %d unknown %s" % [bad.size(), bad, unknown.size(), unknown])
	_end("FAIL" if not bad.is_empty() else ("UNKNOWN" if not unknown.is_empty() else "PASS"))


## Where a staged car is, for a failure's line: its stretch, where it is and the point ambient aims it at.
func _where(c: Dictionary, v: Node3D) -> String:
	var aim: Vector3 = _aim(c)
	return "on %s>%s at %s, aiming at %s (%.1f m off)" % [c["a"], c["b"], v.global_position.round(), aim.round(), Vector2(aim.x - v.global_position.x, aim.z - v.global_position.z).length()]


## The orbit case's watch, kept apart from the engine so the replay can drive it with made-up traces.
## A "run" is heading turned the same way: it ends only when the heading has come back REVERSAL from the
## run's farthest point, and the next run starts from that point. The net is printed, never judged.
func _orbit_new(start: Vector3, yaw: float) -> Dictionary:
	return {"start": start, "yaw": yaw, "turned": 0.0, "run_from": 0.0, "run_ext": 0.0, "run_dir": 0, "best_run": 0.0,
		"orbit_at": -1.0, "far": 0.0, "departed_at": -1.0, "lost": "", "where": "", "clock": 0.0}


func _orbit_step(st: Dictionary, t: float, yaw: float, pos: Vector3) -> void:
	st["clock"] = t
	var turned: float = float(st["turned"]) + wrapf(yaw - float(st["yaw"]), -PI, PI)
	st["turned"] = turned
	st["yaw"] = yaw
	var d: int = int(st["run_dir"])
	if brk.has("old"):                    # the made fault: the net, as the check counted before run 2
		st["run_from"] = 0.0
		st["run_ext"] = turned
	elif d == 0:
		if absf(turned - float(st["run_from"])) > 0.01:
			st["run_dir"] = signi(int(signf(turned - float(st["run_from"]))))
			st["run_ext"] = turned
	elif (turned - float(st["run_ext"])) * d > 0.0:
		st["run_ext"] = turned
	elif (float(st["run_ext"]) - turned) * d > REVERSAL:
		st["run_from"] = st["run_ext"]
		st["run_dir"] = -d
		st["run_ext"] = turned
	st["best_run"] = maxf(float(st["best_run"]), absf(float(st["run_ext"]) - float(st["run_from"])))
	if float(st["orbit_at"]) < 0.0 and float(st["best_run"]) >= ORBIT_TURNS * TAU:
		st["orbit_at"] = t
	st["far"] = maxf(float(st["far"]), Vector2(pos.x - st["start"].x, pos.z - st["start"].z).length())
	if float(st["departed_at"]) < 0.0 and float(st["far"]) >= DEPART_M:
		st["departed_at"] = t


## [verdict, why]. FAIL on a run of ORBIT_TURNS; PASS only on a departure seen (DEPART_M from where it was
## staged); anything else, a car lost first or one that never left, is UNKNOWN, never PASS.
func _orbit_verdict(st: Dictionary, case_on: bool) -> Array:
	if not case_on:
		return ["UNKNOWN", "its aim was not inside its turning circle when staged (no case)"]
	if float(st["orbit_at"]) >= 0.0:
		return ["FAIL", "turned %.2f whole turns the same way (limit %.0f, net %.2f) by %.1f s, %s" % [float(st["best_run"]) / TAU, ORBIT_TURNS, float(st["turned"]) / TAU, float(st["orbit_at"]), st["where"]]]
	if brk.has("old"):
		return ["PASS", "the old verdict: no two turns net, and no departure asked for"]
	if float(st["departed_at"]) >= 0.0:
		return ["PASS", "it drove away: %.0f m from where staged by %.1f s, its longest run %.2f turns" % [DEPART_M, float(st["departed_at"]), float(st["best_run"]) / TAU]]
	if str(st["lost"]) != "":
		return ["UNKNOWN", "the car %s, %.1f m at most from where staged, before a departure (%.0f m) was seen" % [st["lost"], float(st["far"]), DEPART_M]]
	return ["UNKNOWN", "no departure in %.0f s: %.1f m at most from where staged (needs %.0f m), longest run %.2f turns" % [float(st["clock"]), float(st["far"]), DEPART_M, float(st["best_run"]) / TAU]]


## Codex's three cases (row 395) and two controls, fed to the orbit's watch at 60 steps a second with no
## engine: each must end as written, or the check is FAIL before anything is staged.
func _replay() -> bool:
	var cases := [
		["lost after 90 degrees 8 m on", ["UNKNOWN"], func(t): return [clampf(t / 3.0, 0.0, 1.0) * PI * 0.5, Vector3(0, 0, -8.0 * clampf(t / 3.0, 0.0, 1.0))], 3.5, true],
		["standing still 90 s", ["UNKNOWN"], func(_t): return [0.0, Vector3.ZERO], CASE_FOR, false],
		["-1/4 then +2.05 turns", ["FAIL"], func(t): return [(-0.25 * clampf(t / 5.0, 0.0, 1.0) + 2.05 * clampf((t - 5.0) / 60.0, 0.0, 1.0)) * TAU, Vector3(8.0 * sin(t), 0, 8.0 * cos(t) - 8.0)], CASE_FOR, false],
		["+2.05 turns alone", ["FAIL"], func(t): return [2.05 * clampf(t / 60.0, 0.0, 1.0) * TAU, Vector3(8.0 * sin(t), 0, 8.0 * cos(t) - 8.0)], CASE_FOR, false],
		["a quarter turn, then 40 m away (control)", ["PASS"], func(t): return [clampf(t / 3.0, 0.0, 1.0) * PI * 0.5, Vector3(maxf(0.0, t - 3.0) * 5.0, 0, 0)], 20.0, false],
	]
	var ok := true
	for c: Array in cases:
		var f: Callable = c[2]
		var st := _orbit_new(Vector3.ZERO, 0.0)
		var t := 0.0
		while t < float(c[3]):
			t += 1.0 / 60.0
			var s: Array = f.call(t)
			_orbit_step(st, t, wrapf(float(s[0]), -PI, PI), s[1])
		if c[4]:
			st["lost"] = "left ambient's cars at %.1f s (replayed)" % t
		var v: Array = _orbit_verdict(st, true)
		var good: bool = (c[1] as Array).has(v[0])
		ok = ok and good
		print("TRAFFICTRAP replay %s: %s (%s)%s" % [c[0], v[0], v[1], "" if good else " -- WRONG, wanted %s" % [c[1]]])
	return ok


## The point ambient steers a car on a street for (its _drive, before rings and hairpins): 10 m on along
## its stretch from where it is, at least 7 m and at most the stretch, in its lane.
func _aim(c: Dictionary) -> Vector3:
	var from: Vector3 = city.corner_pos(c["a"])
	var span: Vector3 = (city.corner_pos(c["b"]) - from) * Vector3(1, 0, 1)
	var dir: Vector3 = span.normalized()
	var done: float = ((c["node"].global_position - from) * Vector3(1, 0, 1)).dot(dir)
	var aim_at: float = clampf(done + 10.0, 7.0, span.length())
	var aside: float = c["side"] * 3.4 if float(c["dodge"]) > 0.0 else 0.0
	return from + dir * aim_at + ambient._right(dir) * (ambient._lane_off(city, c["a"], c["b"], c["lane"]) + aside)


## The farthest any wheel is past the asphalt's edge (metres, 0 on it), and which.
func _wheels_off(v: Node3D) -> Array:
	var worst := 0.0
	var who := ""
	for w: Node3D in v.find_children("*", "VehicleWheel3D", true, false):
		var p: Vector3 = w.global_position
		var r: Dictionary = city.on_road(p)
		if r.is_empty():                 # (no road found at all is not "on the road": it counts as off, never skipped; item 784 run 2)
			if INF > worst:
				worst = INF
				who = "wheel %s (no road found under it)" % w.name
			continue
		var way = city.way_of(r["ends"][0], r["ends"][1])
		var half: float = float(way["width"]) * 0.5 if way != null else float(city.ROAD_HALF)
		var past: float = float(r["off"]) - half
		if past > worst:
			worst = past
			who = "wheel %s" % w.name
	return [worst, who]


func _take_off(o: Dictionary) -> void:
	ambient.cars.erase(o)
	if is_instance_valid(o["node"]):
		o["node"].queue_free()


## A car put on its stretch a to b at `at`, facing `face`, at rest, driven by ambient as one of its own.
func _stage(id: String, at: Vector3, face: Vector3, a: Vector2i, b: Vector2i) -> Dictionary:
	at.y = city.height(at.x, at.z) + 0.3
	var node: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-face, Vector3.UP), at), "transient": true, "color": "#7a8a99"})
	if node == null:
		return {}
	node.autopilot = true
	var car := {"node": node, "a": a, "b": b, "next": ambient._pick_next(city, a, b), "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	car["next"] = ambient._next_for(city, car)
	car.merge(ambient._new_driver(node))
	ambient.cars.append(car)
	return car
