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
##            through ORBIT_TURNS whole turns the same way within CASE_FOR s. UNKNOWN if its aim was not
##            inside the circle when staged (the case did not happen).
## Both cases run CASE_FOR s of game time. Last line: "TRAFFICTRAP: PASS", "FAIL" (exit 2) or "UNKNOWN" (exit 3).
## Made faults (--trap-break=...): "nowall" stages no wall, "wide" stages the Borg along its lane with its
## aim well outside the circle: each removes its case, which must then end UNKNOWN, never a vacuous PASS.

# The limits, written before the first run (item 784):
const CASE_FOR := 90.0          # seconds of game time each case is watched
const OFF_LIMIT := 0.5          # metres a wheel may be past the asphalt's edge (a tyre on the kerb's lip is not off the road)
const ORBIT_TURNS := 2.0        # whole turns of heading the same way in CASE_FOR: no car on a street does two
const WALL_AHEAD := 0.5         # metres from the reversing car's nose to the wall (3 m was tried first: after its 4 s of patience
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
	var yaw_last: float = ov.global_rotation.y
	var turned := 0.0                # signed, radians
	var orbit_at := -1.0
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
				((rv.global_position - jp) * Vector3(1, 0, 1)).dot(dir_rev), ov.linear_velocity.length(), ov.in_steer, turned / TAU, orb["a"], orb["b"]])
		# REVERSE
		if rev_lost == "":
			var backing: bool = float(rev["back"]) > 0.0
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
					print("TRAFFICTRAP reverse: off the asphalt at %.1f s, %s" % [clock, rev_worst_why])
		# ORBIT
		if orb_lost == "":
			orb_gone_from = ov.global_position
			var yaw: float = ov.global_rotation.y
			turned += wrapf(yaw - yaw_last, -PI, PI)
			yaw_last = yaw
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
			if orbit_at < 0.0 and absf(turned) >= ORBIT_TURNS * TAU:
				orbit_at = clock
				print("TRAFFICTRAP orbit: %.1f turns by %.1f s" % [absf(turned) / TAU, clock])
	var bad: Array = []
	var unknown: Array = []
	# REVERSE's verdict
	print("TRAFFICTRAP reverse: backed up %d times in %.0f s%s; worst past the asphalt %.2f m while backing up, %.2f m in the dodge after; the worst: %s" % [backs, clock, ", then " + rev_lost if rev_lost != "" else "", back_worst, dodge_worst, rev_worst_why if rev_worst_why != "" else "none"])
	var rev_v := "PASS"
	if rev_off_at >= 0.0:
		rev_v = "FAIL"
		bad.append("reverse: a wheel %.2f m past the asphalt (limit %.1f) from %.1f s (%.2f m backing up, %.2f m in the dodge): ambient backs up %.1f to %.1f s at throttle -1.0 and steer 0.8 with no look behind, then dodges 6 s at 3.4 m aside, past its lines and obstacle braking" % [rev_worst, OFF_LIMIT, rev_off_at, back_worst, dodge_worst, 1.2, 2.4])
	elif backs == 0:
		rev_v = "UNKNOWN"
		unknown.append("reverse: the car never backed up (no case)")
	elif rev_lost != "":
		rev_v = "UNKNOWN"
		unknown.append("reverse: the car %s" % rev_lost)
	print("TRAFFICTRAP reverse: %s" % rev_v)
	# ORBIT's verdict
	var lock_share: float = float(lock_steps) / maxf(1.0, float(steps))
	print("TRAFFICTRAP orbit: %.1f turns in %.0f s watched%s; full lock %.0f%% of steps; moving above 0.5 m/s %.0f%% of steps (which keeps ambient's still and idle at 0); aim inside the circle %.0f%% of steps; worst wheel past the asphalt %.2f m" % [absf(turned) / TAU, orb_t, ", then " + orb_lost if orb_lost != "" else "", lock_share * 100.0, 100.0 * fast_steps / maxf(1.0, float(steps)), 100.0 * in_circle_steps / maxf(1.0, float(steps)), orb_worst])
	var orb_v := "PASS"
	if aim_in >= radius:
		orb_v = "UNKNOWN"
		unknown.append("orbit: its aim was not inside its turning circle when staged (no case)")
	elif orbit_at >= 0.0:
		orb_v = "FAIL"
		bad.append("orbit: the %s turned %.1f whole turns (limit %.0f) by %.1f s: its aim inside its %.2f m full-lock circle, ambient steers full lock and, moving, it is never 'still', so never backs out" % [ov.def_id, absf(turned) / TAU, ORBIT_TURNS, orbit_at, radius])
	elif orb_lost != "" and absf(turned) < 1.0 and (orb_gone_from - jp).length() < 60.0:
		orb_v = "UNKNOWN"
		unknown.append("orbit: the car %s, near the junction, before it had circled or driven away" % orb_lost)
	print("TRAFFICTRAP orbit: %s%s" % [orb_v, " (it drove away: the aim inside the circle did not hold it)" if orb_v == "PASS" else ""])
	if wall != null:
		wall.queue_free()
	print("TRAFFICTRAP: %d faults %s; %d unknown %s" % [bad.size(), bad, unknown.size(), unknown])
	_end("FAIL" if not bad.is_empty() else ("UNKNOWN" if not unknown.is_empty() else "PASS"))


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
		if r.is_empty():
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
