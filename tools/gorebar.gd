extends Node
## Check: gore, severed limbs and ragdolls against the bar (pool P27, 2026-12-07). On the host:
##     -- --host --gorebar                    (about 11 minutes: the soak is ten)
##     -- --host --gorebar --gorebar-mins=2   (a shorter soak)
##     -- --host --gorebar --gorebar-break    (cars hurt nobody, rules/run_down.json off: goes red)
## On a floor of its own high above the town:
##   weapons  every weapon that strikes (fists to shotgun) used on a fresh person from 2 m at the
##            thigh until they die (at most 12 blows): how many it took and what came off. A
##            shotgun must take a part; one whose file says it never severs, none (WOUNDS has more).
##   car      a sedan run into someone standing, at 3, 9 and 20 m/s: 3 hurts nobody, 9 hurts
##            and takes nothing off, 20 takes a leg (rules/run_down.json; before 2026-12-07 a car
##            knocked people down unhurt at any speed).
##   crowd    a grenade among twelve people: limbs part; eight seconds later every body, limb and
##            loose piece is still (none moving over 0.5 m/s), none shakes (over 0.08 m in the
##            next two seconds), none flew over FLY_MOST metres or fell through the floor.
##   soak     for --gorebar-mins (10) minutes, every CYCLE seconds: a grenade among eight people,
##            a shotgun at one more and a car at 20 m/s into another, left to the game's own
##            tidying (bodies after 20 s, pieces after 25, blood pools at the cap). Sampled each
##            minute; from the second minute on it fails if nodes, objects, orphans, static memory,
##            bodies or loose pieces grow more than a soak's noise allows (GROW_* below).
## Each check prints a GOREBAR line; the last line is GOREBAR: PASS or GOREBAR: FAIL (n).

const FLY_MOST := 40.0          # metres from the burst
const STILL := 0.5              # m/s
const SHAKE := 0.08             # metres in two seconds, once settled
const CYCLE := 15.0             # seconds between rounds in the soak
const GROW_NODES := 150         # nodes, minute 2 to the end (one round's worth is ~300 at its peak; samples land in step with the rounds)
const GROW_OBJECTS := 400
const GROW_ORPHANS := 5
const GROW_MB := 8.0

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO
var mins := 10.0
var _cars: Array = []
var _left: Array = []            # the soak's people of the last round


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gorebar-mins="):
			mins = float(a.get_slice("=", 1))
		elif a == "--gorebar-break":
			Rules.set_value("base:run_down", 0)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:      # (dodging: the car is to hit them; tools/dodge.gd checks that they would get out of its way)
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(160, 1, 160)
	shape.shape = box
	floor_body.add_child(shape)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	await _wait(0.3)
	await _weapons()
	await _car()
	await _crowd()
	await _soak()
	print("GOREBAR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


# ------------------------------------------------------------------ each weapon on a person
func _weapons() -> void:
	var x := -30.0
	for id in combat.weapons:
		var def: Dictionary = combat.weapons[id]
		var kind := str(def.get("kind", ""))
		if kind == "launcher" or kind == "" or kind == "throw" or kind == "tool":
			continue
		var someone: Node = await _person(Vector3(x, 0, -40), true)
		x += 4.0
		var from: Vector3 = _mid(someone, "thigh_l") + Vector3(0, 0, 1.5 if kind == "melee" else 2.0)
		var never: bool = def.get("severs") == false or (def.get("wounds") is Dictionary and def["wounds"].get("severs") == false)
		var blows := 0
		while blows < 12 and is_instance_valid(someone) and not someone.dead:
			combat.shoot(id, from, _mid(someone, "thigh_l") if someone.figure.parts.has("thigh_l") else someone.global_position, 0)
			blows += 1
			await get_tree().physics_frame
			await get_tree().physics_frame
		var lost: String = someone.lost if is_instance_valid(someone) else "?"
		var dead: bool = is_instance_valid(someone) and someone.dead
		print("GOREBAR weapon %s (%s): %d blows, %s, lost [%s]" % [id, kind, blows, "dead" if dead else "alive", lost])
		if id == "base:shotgun":
			_say(lost != "", "a shotgun from 2 m takes a part (%s)" % lost)
		elif never:
			_say(lost == "", "%s, which never severs, takes nothing off (%s)" % [id, lost])
		await _wait(0.2)


# ------------------------------------------------------------------ a car into a person
func _car() -> void:
	var cases := [[3.0, "unhurt"], [9.0, "hurt"], [20.0, "limb"]]
	var x := -30.0
	for c in cases:
		var speed: float = c[0]
		var someone: Node = await _person(Vector3(x, 0, 0), false)
		var full: float = someone.health
		var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), someone.global_position + Vector3(0, -0.3, 14.0)), "transient": true})
		_cars.append(car)
		await _wait(0.4)
		var t := 0.0
		while t < 2.5 and car.global_position.z - someone.global_position.z > -3.0:
			car.linear_velocity = Vector3(0, car.linear_velocity.y, -speed)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		await _wait(1.5)
		var hurt: float = full - float(someone.health) if is_instance_valid(someone) else full
		var lost: String = someone.lost if is_instance_valid(someone) else "?"
		print("GOREBAR car %.0f m/s: hit at %.1f m/s, harm %.0f, %s, lost [%s]" % [speed, someone.last_run_down, hurt, "dead" if someone.dead else "alive", lost])
		match c[1]:
			"unhurt":
				_say(hurt < 0.5 and lost == "", "a car at %.0f m/s hurts nobody" % speed)
			"hurt":
				_say(hurt >= 10.0 and lost == "", "a car at %.0f m/s hurts (%.0f) and takes nothing off" % [speed, hurt])
			"limb":
				_say(lost.contains("shin") or lost.contains("thigh"), "a car at %.0f m/s takes a leg ([%s], %s)" % [speed, lost, "dead" if someone.dead else "alive"])
		x += 10.0
	for car in _cars:
		if is_instance_valid(car):
			car.queue_free()
	_cars.clear()


# ------------------------------------------------------------------ a grenade among a crowd
func _crowd() -> void:
	var middle := spot + Vector3(30, 0, 30)
	var crowd: Array = []
	for i in 12:
		var a := TAU * i / 12.0
		var r := 1.2 if i % 2 == 0 else 3.0
		crowd.append(await _person(middle - spot + Vector3(cos(a) * r, 0, sin(a) * r), false, 0.0))
	await _wait(0.3)
	var before := {}                     # pieces already lying about (the car test's tail-lights): not the burst's
	for d in get_tree().get_nodes_in_group("debris"):
		before[d] = true
	var severed := [0]
	var count := func(_i): severed[0] += 1
	Hooks.on("limb_severed", count)
	combat.explode(middle + Vector3.UP * 0.1, {}, 0, "base:grenade_launcher")
	await _wait(8.0)
	var things := _loose(crowd, middle, before)
	var fastest := 0.0
	var farthest := 0.0
	var lowest := INF
	var first := {}
	var fastest_is := ""
	var farthest_is := ""
	for b in things:
		if b.linear_velocity.length() > fastest:
			fastest = b.linear_velocity.length()
			fastest_is = _what(b)
		var flat: Vector3 = (b.global_position - middle) * Vector3(1, 0, 1)
		if flat.length() > farthest:
			farthest = flat.length()
			farthest_is = _what(b)
		lowest = minf(lowest, b.global_position.y - spot.y)
		first[b] = b.global_position
	await _wait(2.0)
	var shake := 0.0
	var shaker := ""
	for b in first:
		if is_instance_valid(b):
			var d: float = (b.global_position - first[b]).length()
			if d > shake:
				shake = d
				shaker = _what(b)
	var dead := crowd.filter(func(p): return is_instance_valid(p) and p.dead).size()
	print("GOREBAR crowd: %d dead of 12, %d parts off, %d bodies and pieces; fastest %.2f m/s (%s) at 8 s, shook %.3f m (%s) in the next 2 s, farthest %.1f m (%s), lowest %.2f m" % [dead, severed[0], things.size(), fastest, fastest_is, shake, shaker, farthest, farthest_is, lowest])
	_say(severed[0] >= 4, "a grenade among a crowd takes limbs off (%d)" % severed[0])
	_say(fastest <= STILL, "every body and piece is still 8 s after (fastest %.2f m/s)" % fastest)
	_say(shake <= SHAKE, "nothing shakes once settled (%.3f m in 2 s)" % shake)
	_say(farthest <= FLY_MOST, "nothing flies off (farthest %.1f m)" % farthest)
	_say(lowest >= -0.3, "nothing falls through the floor (lowest %.2f m)" % lowest)


## Every body, limb and loose piece about `middle`: the people's own bodies, their limp limbs,
## and the debris (cut-off parts, chunks and paste) made since `before` was taken.
func _loose(crowd: Array, middle: Vector3, before: Dictionary) -> Array:
	var out: Array = []
	for p in crowd:
		if not is_instance_valid(p):
			continue
		out.append(p)
		for b in p.find_children("*", "RigidBody3D", true, false):
			out.append(b)
	for d in get_tree().get_nodes_in_group("debris"):
		if d is RigidBody3D and not before.has(d):
			out.append(d)
	return out


## What a loose body is, for the lines: a person, a limp limb, or a piece, with its mass and speed.
func _what(b: Node) -> String:
	var kind := "person" if b.is_in_group("npcs") else ("piece" if b.is_in_group("debris") else "limb " + str(b.name))
	var named := ""
	for c in b.get_children():
		if c is MeshInstance3D:
			named = str(c.name)
	return "%s %s %.1f kg, %.1f m/s, sleeping %s" % [kind, named, b.mass, b.linear_velocity.length(), b.sleeping]


# ------------------------------------------------------------------ ten minutes of it
func _soak() -> void:
	var start := Time.get_ticks_msec()
	var every := minf(60.0, mins * 60.0 / 4.0)
	var next_sample := every
	var samples: Array = []
	var round_n := 0
	var spots := [Vector3(-40, 0, 40), Vector3(40, 0, -40), Vector3(-40, 0, -10), Vector3(10, 0, 40)]
	while (Time.get_ticks_msec() - start) / 1000.0 < mins * 60.0 + 1.0:
		var at: Vector3 = spots[round_n % spots.size()]
		round_n += 1
		for car in _cars:
			if is_instance_valid(car):
				car.queue_free()
		_cars.clear()
		for p in _left:                  # the last round's living (the city lets them go as it does any pedestrian; here, at once)
			if is_instance_valid(p) and not p.dead:
				p.queue_free()
		_left.clear()
		var crowd: Array = []
		for i in 8:
			var a := TAU * i / 8.0
			crowd.append(await _person(at + Vector3(cos(a) * 1.5, 0, sin(a) * 1.5), false, 0.0))
		var lone: Node = await _person(at + Vector3(8, 0, 0), true, 0.0)
		var walker: Node = await _person(at + Vector3(-8, 0, 0), false, 0.0)
		_left = crowd + [lone, walker]
		await _wait(0.2)
		combat.explode(at + spot + Vector3.UP * 0.1, {}, 0, "base:grenade_launcher")
		combat.shoot("base:shotgun", _mid(lone, "torso") + Vector3(0, 0, 2), _mid(lone, "upper_arm_l"), 0)
		var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), walker.global_position + Vector3(0, -0.3, 14.0)), "transient": true})
		_cars.append(car)
		await _wait(0.4)
		var t := 0.0
		while t < 1.5 and is_instance_valid(car) and is_instance_valid(walker) and car.global_position.z - walker.global_position.z > -3.0:
			car.linear_velocity = Vector3(0, car.linear_velocity.y, -20.0)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		while (Time.get_ticks_msec() - start) / 1000.0 < round_n * CYCLE:
			await _wait(0.5)
			var now := (Time.get_ticks_msec() - start) / 1000.0
			if now >= next_sample:
				next_sample += every
				var s := _sample(now / 60.0)
				samples.append(s)
	if samples.size() < 3:
		_say(false, "the soak took fewer than three samples (%d)" % samples.size())
		return
	var a: Dictionary = samples[1]
	var b: Dictionary = samples[samples.size() - 1]
	var grow := func(k): return float(b[k]) - float(a[k])
	print("GOREBAR soak: %d rounds over %.1f min; from minute %.1f to %.1f nodes %+d, objects %+d, orphans %+d, memory %+.1f MB, bodies %+d, pieces %+d, pools %+d" % [round_n, mins, a["min"], b["min"], grow.call("nodes"), grow.call("objects"), grow.call("orphans"), grow.call("mb"), grow.call("bodies"), grow.call("debris"), grow.call("pools")])
	_say(grow.call("nodes") <= GROW_NODES, "nodes do not grow (%+d)" % grow.call("nodes"))
	_say(grow.call("objects") <= GROW_OBJECTS, "objects do not grow (%+d)" % grow.call("objects"))
	_say(grow.call("orphans") <= GROW_ORPHANS, "no orphan nodes pile up (%+d)" % grow.call("orphans"))
	_say(grow.call("mb") <= GROW_MB, "static memory does not grow (%+.1f MB)" % grow.call("mb"))
	_say(grow.call("debris") <= 60, "loose pieces are tidied away (%+d)" % grow.call("debris"))
	_say(grow.call("bodies") <= 30, "bodies are tidied away (%+d)" % grow.call("bodies"))


func _sample(minute: float) -> Dictionary:
	var s := {
		"min": minute,
		"nodes": int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		"objects": int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		"orphans": int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		"mb": Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		"bodies": get_tree().get_nodes_in_group("npcs").size(),
		"debris": get_tree().get_nodes_in_group("debris").size(),
		"pools": main.blood.pools.size() if main.get("blood") != null and main.blood.get("pools") != null else -1,
	}
	print("GOREBAR sample %.1f min: nodes %d objects %d orphans %d mem %.1f MB people %d pieces %d pools %d" % [minute, s["nodes"], s["objects"], s["orphans"], s["mb"], s["bodies"], s["debris"], s["pools"]])
	return s


# ------------------------------------------------------------------ helpers
## Someone standing at spot + offset. Frozen (a target that does not move) or on their feet.
func _person(offset: Vector3, frozen: bool, settle: float = 0.3) -> Node:
	var at := spot + offset + Vector3.UP * 0.9
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	if settle > 0.0:
		await _wait(settle)
	else:
		await get_tree().physics_frame
	if frozen:
		someone.freeze = true
		someone.global_transform = Transform3D(Basis(), at)
		await get_tree().physics_frame
	return someone


func _mid(someone: Node, part_name: String) -> Vector3:
	if not is_instance_valid(someone) or not someone.figure.parts.has(part_name):
		return someone.global_position if is_instance_valid(someone) else spot
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("GOREBAR %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
