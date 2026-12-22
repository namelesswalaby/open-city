extends Node
## Check: Oxgate's crossroads people notice the player and remember (item 780; core/notice.gd,
## mods/base/people/notice.json, the thoughts in moods.json, the barks in mods/base/talk/barks.json).
##     -- --host --oxgatereactions --map=base:region --port=N      (needs no window; about a minute)
##     ... --oxgate-reactions-break=drop   the kept notice thoughts are dropped as the body goes: R4 must FAIL
## On the crossroads strip, three residents, each put on the street as the pavement script puts them
## (people.gd spawn_data, went_out):
##   R0 place   the strip is one of the places, the game's spawn is not (only Oxgate's crossroads)
##   R1 horn    the player's car, horn held, 9 m off: the first turns to look, says a honked_at line,
##              and keeps "honked_at" about that player in their cast record
##   R2 close   the player's car passes 2.5 m from the second at 8 m/s: they step aside, say a driven_at
##              line, and keep "driven_at" about the player
##   R3 walk    the player on foot walks up to the third: they turn to look, say a walked_up line, keep it
##   R4 again   the player walks off 250 m up the highway (carried along the ground, within the stream distance), the first
##              is taken off the street unseen (the body freed, as the pavement script does), and put out
##              again where they were as the player walks back: the new body knows the player, turns to
##              look and says a noticed_again line about the horn
## Ends with OXGATE_REACTIONS: PASS or FAIL.

const Notice := preload("res://core/notice.gd")

var main: Node
var people: Node
var me: Node3D
var peer := 0
var failed := 0
var said := 0
var barks: Dictionary = {}       # instance id -> [[event, line]]


func run(m: Node) -> void:
	main = m
	get_tree().create_timer(200.0).timeout.connect(func():
		print("OXGATE_REACTIONS: FAIL (timed out)")
		get_tree().quit(1))
	if Notice.break_drop:
		print("OXGATE_REACTIONS with a fault made on purpose: drop")
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 12.0)
	Rules.set_value("base:fall_harm", false)       # (the player is carried over the ground's ups and downs: not a fall)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	peer = int(str(me.name))
	people = Hooks.get_node_or_null("base_people")
	Hooks.on("npc_barked", func(i):
		var e = i.get("entity")
		if is_instance_valid(e):
			var id: int = e.get_instance_id()
			if not barks.has(id):
				barks[id] = []
			barks[id].append([str(i.get("event", "")), str(i.get("line", ""))]))
	var spawn_at: Vector3 = me.global_position
	var gullys := Vector3(-6405, 0, 7800)          # (Gully's pad, strip 3e, by its forecourt: tools/plan_oxgate_crossroads.py)
	var cell: Vector2i = main.city.cell_of(gullys)
	var mid: Vector3 = gullys
	if people == null or not str(main.city.cells.get(cell, {}).get("block_id", "")).begins_with("base:oxgate_strip_"):
		_say("R0 place", false, "the people script (%s) and Gully's crossroads square %s (%s)" % [people, cell, main.city.cells.get(cell, {}).get("block_id", "")])
		_end()
		return
	_say("R0 place", Notice.in_place(main.city, mid) and not Notice.in_place(main.city, spawn_at),
		"Gully's square %s (%s) is a place: %s; the spawn %s is: %s" % [cell, main.city.cells[cell]["block_id"], Notice.in_place(main.city, mid), spawn_at.round(), Notice.in_place(main.city, spawn_at)])
	await _go(mid + Vector3(-35, 0, 0), 4.0)
	var at_a: Vector3 = mid
	var at_b: Vector3 = mid + Vector3(-17, 0, 20)
	var at_c: Vector3 = mid + Vector3(-17, 0, -20)
	var a: Node3D = await _person(at_a, cell)
	var b: Node3D = await _person(at_b, cell)
	var c: Node3D = await _person(at_c, cell)
	if a == null or b == null or c == null:
		_say("R1 horn", false, "three people put on the strip (%s, %s, %s)" % [a, b, c])
		_end()
		return
	var who_a := int(a.person)

	# R1 the horn.
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(at_a + Vector3(9, 0, 0)) + Vector3.UP * 0.8), "transient": true})
	await _wait(1.2)
	await _go(car.global_position + Vector3(-2.0, 0, 0), 0.3)
	me.pending_vehicle = car
	car.request_enter()
	await _wait(1.0)
	var before := int(Notice.stats["honked_at"])
	car.honk(true)
	await _wait(1.0)
	car.honk(false)
	_judge("R1 horn", a, "honked_at", float(a.watching) > 0.0, int(Notice.stats["honked_at"]) > before,
		"in the car: %s; looking: %.1f s" % [me.get("vehicle") == car, float(a.watching)])
	await _wait(3.5)

	# R2 a car close by: from 14 m short of the second, along the forecourt (z), 2.5 m off them, at 8 m/s.
	var line := Vector3(0, 0, 1)
	var from: Vector3 = main.ground(at_b + Vector3(-2.5, 0, -14)) + Vector3.UP * 0.8
	car.global_transform = Transform3D(Basis.looking_at(-line), from)
	var aside_before := int(b.asides)
	var t := 0.0
	var stepped := false
	while t < 3.0:
		car.global_position = from + line * 8.0 * t
		car.linear_velocity = line * 8.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		stepped = stepped or int(b.asides) > aside_before
	car.linear_velocity = Vector3.ZERO
	_judge("R2 close", b, "driven_at", stepped, true, "stepped aside: %s (asides %d to %d)" % [stepped, aside_before, int(b.asides)])
	await _wait(3.5)

	# R3 walking up, on foot.
	car.request_exit()
	await _wait(1.5)
	await _go(at_c + Vector3(-6, 0, 0), 0.5)
	await _go(at_c + Vector3(-2.0, 0, 0), 1.0)
	_judge("R3 walk", c, "walked_up", float(c.watching) > 0.0, me.get("vehicle") == null,
		"on foot: %s; looking: %.1f s" % [me.get("vehicle") == null, float(c.watching)])
	car.queue_free()
	await _wait(3.5)

	# R4 a leave and a return: the body goes while the player is away, and is put out again.
	await _carry(mid + Vector3(-35, 0, 0))
	await _carry(mid + Vector3(-35, 0, -250))      # (up the highway: west of the strip is the Wend)
	var went_by_itself := not is_instance_valid(a)
	if not went_by_itself:
		a.queue_free()                 # (taken off unseen and far, as the pavement script does: ambient.gd)
	print("OXGATE_REACTIONS the first, 250 m off: %s" % ("already taken off by the game" if went_by_itself else "still there, taken off as the pavement script does"))
	await _wait(2.0)
	var gone: bool = not people.out.has(who_a)
	await _carry(mid + Vector3(-35, 0, 0))
	var back: Node3D = await _person(at_a, cell, who_a)
	await _go(at_a + Vector3(-8, 0, 0), 1.5)
	var heard := _said(back, "noticed_again")
	_say("R4 again", gone and back != null and int(back.person) == who_a and float(back.watching) > 0.0 and heard != "" and heard in _lines("noticed_again", "honked_at"),
		"off the street: %s; put out again as the same person: %s; looking: %.1f s; said: \"%s\"; kept: %s" % [
			gone, back != null and int(back.person) == who_a, float(back.watching) if back != null else -1.0, heard, people.cast.get(who_a, {}).get("thoughts", [])])
	_end()


## The player put at `at` on the ground, the ground given time to be built under them, and put on it again.
func _go(at: Vector3, settle: float) -> void:
	for i in 2:
		me = main.local_player()
		if me.get("vehicle") == null:
			me.global_position = main.ground(at) + Vector3.UP * 1.0
			me.velocity = Vector3.ZERO
		if i == 0:
			await _wait(settle)


## The player walked off along the ground at 20 m/s, a step each physics frame (no jump: the streamer sees a mover).
func _carry(to: Vector3) -> void:
	me = main.local_player()
	var from: Vector3 = me.global_position
	var flat := Vector3(to.x - from.x, 0, to.z - from.z)
	var t := 0.0
	var secs := flat.length() / 20.0
	while t < secs:
		t += get_physics_process_delta_time()
		me = main.local_player()
		me.global_position = main.ground(from + flat * minf(1.0, t / secs)) + Vector3.UP * 1.0
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	await _wait(0.5)


## A resident of `cell` (or `who`) put on the street at `at`, as the pavement script does.
func _person(at: Vector3, cell: Vector2i, who: int = 0) -> Node3D:
	if who <= 0:
		who = people.who_for(cell)
	var where: Vector3 = main.ground(at) + Vector3.UP * 0.95
	var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), where), "path": [where], "transient": true}
	if who > 0:
		data.merge(people.spawn_data(who, where))
	var body: Node3D = main.spawn_entity(data)
	await _wait(0.6)
	if body == null or not is_instance_valid(body) or int(body.person) <= 0:
		return null
	people.went_out(int(body.person), body)
	return body


func _judge(name: String, body: Node3D, event: String, shown: bool, more: bool, what: String) -> void:
	var line := _said(body, event)
	var kept: Array = people.cast.get(int(body.person), {}).get("thoughts", [])
	var about := kept.filter(func(th): return str(th.get("id", "")) == event and int(th.get("by", 0)) == peer)
	_say(name, shown and more and line != "" and line in _lines(event) and about.size() == 1,
		"%s; said: \"%s\"; kept about player %d: %s" % [what, line, peer, about])


func _said(body: Node3D, event: String) -> String:
	if body == null or not is_instance_valid(body):
		return ""
	for e in barks.get(body.get_instance_id(), []):
		if e[0] == event:
			return e[1]
	return ""


func _lines(event: String, about: String = "") -> Array:
	var barks_node: Node = main.get_node_or_null("Barks")
	var out: Array = []
	if barks_node != null:
		for l in barks_node.lines.get(event, []):
			if about == "" or str(l.get("do", "")) == about:
				out.append(str(l["text"]))
	return out


func _say(name: String, ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("OXGATE_REACTIONS %s: %s. %s" % [name, "ok" if ok else "FAIL", what])


func _end() -> void:
	if said != 5:
		print("OXGATE_REACTIONS FAIL: %d verdicts, 5 expected" % said)
		failed += 1
	print("OXGATE_REACTIONS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
