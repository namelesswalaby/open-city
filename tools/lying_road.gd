extends Node
## Check (NAM-91): traffic stops for somebody lying in the road, waits, and goes on; and a car that does
## drive over them hurts them. No window.
##     -- --host --lyingroad --port=N                        the host alone
##     -- --host --lyingroad --lyingroad-guest --port=N      the host, waiting for a guest to watch
##     -- --join=127.0.0.1 --lyingroad --port=N              that guest
##     ... --lyingroad-break=unseen     a made fault: traffic does not see who is lying down, as before: L1 must FAIL
##     ... --lyingroad-break=unhurt     a made fault: the rule "Cars hurt people" off for L3: L3 must FAIL
##   L1  CARS traffic cars at speed, each with somebody lying AHEAD m in front of it: none of them goes over anybody
##   L2  the cars are not left standing: each has driven GOES_ON m more, or has turned off, within WAITS s
##   L3  a car driven over somebody lying down at 10 m/s hurts them, one at 2 m/s does not, and the car they were
##       put out of does not while it rolls on
##   L4  (the guest) sees people lying in the road, and no moving car over one of them during L1
## Ends LYINGROAD: PASS or FAIL; the guest LYINGROAD guest: PASS or FAIL.

const CARS := 8
const AHEAD := 24.0
const GOES_ON := 15.0
const WAITS := 60.0
const OVER_FROM := 1.5            # m/s: a car over somebody and going faster than this is driving over them

var main: Node
var failed := 0
var args: PackedStringArray
var who := ""


func run(m: Node) -> void:
	main = m
	args = OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if not multiplayer.is_server():
		who = " guest"
		await _watch()
	else:
		var waited := 0.0
		while "--lyingroad-guest" in args and main.players.get_child_count() < 2 and waited < 90.0:
			await _wait(0.5)
			waited += 0.5
		await _host()
	print("LYINGROAD%s: %s" % [who, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	if multiplayer.is_server() and "--lyingroad-guest" in args:
		var left := 0.0
		while main.players.get_child_count() > 1 and left < 30.0:      # (the guest finishes first)
			await _wait(0.5)
			left += 0.5
	get_tree().quit(0 if failed == 0 else 1)


## What the car is doing about them, for the report of a failure.
func _state(ambient: Node, v: Node3D, p: Node3D, t: float) -> String:
	var at: Vector3 = v.global_transform.affine_inverse() * p.global_position
	var say := ""
	for c in ambient.cars:
		if is_same(c["node"], v):
			say = "backing %.1f s, dodging %.1f s, slowed for them %s, foot %s" % [float(c["back"]), float(c["dodge"]), int(c.get("slowed_for", 0)) == p.get_instance_id(), ambient._walker_ahead(v, v.linear_velocity.length()).slice(1)]
	var near := ""
	for o in get_tree().get_nodes_in_group("vehicles"):
		if o != v and o.global_position.distance_to(v.global_position) < 8.0:
			near = ", a %s %.1f m from its middle at %.1f m/s" % [o.def_id, o.global_position.distance_to(v.global_position), o.linear_velocity.length()]
	return "%.1f s: %.1f m/s, they are %.1f ahead and %.1f to the side, %.1f up, down %s, throttle %.1f, brake %.1f; %s%s" % [t, v.linear_velocity.length(), at.z, at.x, at.y, p.knocked > 0.0, v.in_throttle, v.in_brake, say, near]


## No other car near enough to a place to have no time to stop for somebody who appears there.
func _clear(spot: Vector3, but: Node3D) -> bool:
	return get_tree().get_nodes_in_group("vehicles").all(func(o): return o == but or ((o.global_position - spot) * Vector3(1, 0, 1)).length() > 20.0)


## How far inside a car's plan somebody is, in its own frame: true if they are under or against its body.
func _over(v: Node3D, p: Node3D) -> bool:
	var at: Vector3 = v.global_transform.affine_inverse() * p.global_position
	return absf(at.x) < v.body_size.x * 0.5 and absf(at.z) < v.body_size.z * 0.5 and absf(at.y) < 2.0


func _host() -> void:
	for r in ["base:pedestrians", "base:police"]:
		Rules.set_value(r, 0)
	Rules.set_value("base:traffic", 14)
	var ambient: Node = Hooks.get_node("base_ambient")
	ambient.fault_lying = "--lyingroad-break=unseen" in args
	var used := {}
	var n := 0
	var over: Array = []
	var stood := 0
	var stuck: Array = []
	var waited := 0.0
	var me: Node3D = main.local_player()
	while n < CARS and waited < 120.0 and used.size() < CARS * 4:
		var pick: Node3D = null
		for c in ambient.cars:
			var v = c["node"]
			if not is_instance_valid(v) or used.has(v.get_instance_id()) or v.wrecked or v.linear_velocity.length() < 7.0:
				continue
			var f: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
			var spot: Vector3 = v.global_position + f * AHEAD
			# (along a street, with its next corner well past the place they will lie)
			if maxf(absf(f.x), absf(f.z)) > 0.999 and (main.city.corner_pos(c["b"]) - spot).dot(f) > 12.0 and _clear(spot, v):
				pick = v
				break
		if pick == null:
			await _wait(0.1)
			waited += 0.1
			continue
		used[pick.get_instance_id()] = true
		n += 1
		var fwd: Vector3 = (pick.global_basis.z * Vector3(1, 0, 1)).normalized()
		var at: Vector3 = pick.global_position + fwd * AHEAD
		# (somebody to see it, on the pavement: a car nobody is near is taken off the street, and shows nothing)
		me.global_position = at + fwd.cross(Vector3.UP) * 11.0
		me.global_position.y = main.city.height(me.global_position.x, me.global_position.z) + 0.3
		var p: Node3D = _lie(at, 12.0)
		var kind: String = pick.def_id
		var v0: float = pick.linear_velocity.length()
		var slowest := v0
		var worst := 0.0
		var by := ""
		var trail: Array = []             # the car's last three seconds, said if it drives over them
		var went := 0.0
		var last: Vector3 = pick.global_position
		var from_stand := 0.0
		var t := 0.0
		while t < WAITS and is_instance_valid(pick):
			await get_tree().physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
			if not is_instance_valid(pick):
				break
			var s: float = pick.linear_velocity.length()
			slowest = minf(slowest, s)
			if is_instance_valid(p) and Engine.get_physics_frames() % 6 == 0 and worst == 0.0:
				trail.append(_state(ambient, pick, p, t))
				if trail.size() > 30:
					trail.pop_front()
			went = pick.global_position.distance_to(last)
			if is_instance_valid(p):
				for v in get_tree().get_nodes_in_group("vehicles"):
					var vs: float = v.linear_velocity.length()
					if vs > maxf(worst, OVER_FROM) and _over(v, p):
						worst = vs
						by = "it" if v == pick else "another, a " + str(v.def_id)
			if slowest < 1.0 and from_stand == 0.0:
				from_stand = t
				last = pick.global_position
			if t > 14.0 and (went > GOES_ON or slowest > 1.0):
				break
		if not is_instance_valid(pick) and slowest >= 1.0 and worst == 0.0:
			n -= 1                        # (taken off the street before it had met them: another instead)
			if is_instance_valid(p):
				p.queue_free()
			continue
		if slowest < 1.0:
			stood += 1
		if worst > 0.0:
			for line: String in trail:
				print("LYINGROAD      ", line)
			over.append("%d: %s at %.1f m/s" % [n, by, worst])
		if is_instance_valid(pick) and slowest < 1.0 and went < GOES_ON:
			stuck.append("%d: a %s, %.1f m on" % [n, kind, went])
		print("LYINGROAD   %d: a %s at %.1f m/s, slowest %.1f, %.1f s until it stood, %.1f m on after %.1f s; driven over: %s; their health %s" % [n, kind, v0, slowest, from_stand, went, t,
			"no" if worst == 0.0 else "by %s at %.1f m/s" % [by, worst], str(p.health) if is_instance_valid(p) else "gone"])
		if is_instance_valid(p):
			p.queue_free()
	_say(n == CARS and stood >= CARS / 2 and over.is_empty(), "L1 %d cars at speed with somebody lying %.0f m ahead: %d came to a stand, driven over: %s" % [n, AHEAD, stood, ", ".join(over) if not over.is_empty() else "nobody"])
	_say(n == CARS and stuck.is_empty(), "L2 the cars go on afterwards; left standing: %s" % [", ".join(stuck) if not stuck.is_empty() else "none"])
	await _hits()


## L3: a car with nobody driving it, sent over somebody lying down.
func _hits() -> void:
	Rules.set_value("base:traffic", 0)
	for v in get_tree().get_nodes_in_group("vehicles"):
		v.queue_free()
	await _wait(1.0)
	Rules.set_value("base:run_down", not "--lyingroad-break=unhurt" in args)
	var fast: Array = await _hit(10.0, false)
	var slow: Array = await _hit(2.0, false)
	var own: Array = await _hit(10.0, true)
	Rules.set_value("base:run_down", true)
	_say(fast[0] and fast[1] < 90.0 and slow[0] and slow[1] >= 99.0 and own[0] and own[1] >= 99.0,
		"L3 driven over lying down: at 10 m/s health %.0f of 100, at 2 m/s %.0f, by the car they were put out of %.0f (met: %s, %s, %s)" % [fast[1], slow[1], own[1], fast[0], slow[0], own[0]])


func _hit(speed: float, own: bool) -> Array:
	var at := Vector3(20.0, 0.5, 48.0)
	var p: Node3D = _lie(at, 30.0)
	await _wait(2.0)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(p.global_position + Vector3(-9.0, 0.0, 0.0))), "transient": true})
	if own:
		p.spared_by = car
	await _wait(0.8)
	var met := false
	for i in int(14.0 / speed * 60.0):
		car.linear_velocity = Vector3(speed, car.linear_velocity.y, 0.0)
		await get_tree().physics_frame
		met = met or (is_instance_valid(p) and (_over(car, p) or (speed < 4.0 and car.global_position.distance_to(p.global_position) < 3.0)))      # (a slow one pushes them along)
	await _wait(0.3)
	var health: float = p.health if is_instance_valid(p) and not p.dead else 0.0
	if is_instance_valid(p):
		p.queue_free()
	car.queue_free()
	await _wait(0.5)
	return [met, health]


## (On the road itself: main.ground is the top of whatever is over it, an awning or a deck, and they fell from there in
## front of a car that had not seen them.)
func _lie(at: Vector3, secs: float) -> Node3D:
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), Vector3(at.x, main.city.height(at.x, at.z) + 0.95, at.z)), "transient": true})
	p.flees = false
	p.thrown(at, Vector3.UP * 0.5, secs, 0.0)
	return p


## The guest: who it sees lying down, and whether it sees a moving car over one of them, until the traffic is taken off.
func _watch() -> void:
	var seen := {}
	var over: Array = []
	var t := 0.0
	var cars_seen := 0
	var none := 0.0
	while t < 420.0 and none < 20.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		var host: Node3D = main.players.get_node_or_null("1")      # (keeping up with the host's player, who stands by each of them)
		if host != null and host.global_position.distance_to(main.local_player().global_position) > 12.0:
			main.local_player().global_position = main.ground(host.global_position + Vector3(1.5, 0.0, 1.5)) + Vector3.UP * 0.2
		none += 1.0 / Engine.physics_ticks_per_second
		var cars := get_tree().get_nodes_in_group("vehicles").filter(func(v): return v.autopilot)
		cars_seen = maxi(cars_seen, cars.size())
		for p in get_tree().get_nodes_in_group("npcs"):
			if not p.limp:
				continue
			none = 0.0
			seen[p.get_instance_id()] = true      # (a name is used again once its owner has gone)
			for v in cars:
				if v.linear_velocity.length() > OVER_FROM and _over(v, p) and not over.has(str(p.get_instance_id())):
					over.append(str(p.get_instance_id()))
		if not cars_seen or seen.is_empty():
			none = 0.0
		if seen.size() >= CARS and cars.is_empty():
			break
	_say(seen.size() >= CARS and cars_seen > 0 and over.is_empty(), "L4 a guest sees %d people lying in the road, %d traffic cars at the most, and a moving car over: %s" % [seen.size(), cars_seen, ", ".join(over) if not over.is_empty() else "nobody"])


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("LYINGROAD%s %s: %s" % [who, "ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
