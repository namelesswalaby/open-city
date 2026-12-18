extends Node
## Check: people sit (objects job 4, item 188; docs/objects.md section 5, "People sit too";
## core/npc.gd, core/seats.gd, mods/base/people/sitting.json). Two copies:
##     host:  -- --host --sitpeople --port=N
##     guest: -- --join=127.0.0.1 --sitpeople --player-secret=sitpeople-guest --port=N
## The street bench nearest the spawn with two seats (A and B), the people put by the check beside it
## with fixed numbers ("pick") and nerve, so every draw repeats. The check sets the people's "sits" to
## 1 (standing for a mod where everyone sits readily); the rest of "sitting" is the shipped file's.
##   P1  at 03:00 (outside "hours") X, bold, walks by A and B for 6 s and does not sit.
##   P2  at 13:00 X sits within 10 s: on a free seat, the table naming X, X's body on the seat (within
##       5 cm of where a sitter is put), posed "sit"; the guest sees the same: the table, X sitting,
##       posed "sit", within 10 cm of the host's X.
##   P3  Y, shy (nerve 0.1), walks by for 8 s with a seat free beside X and does not sit (a stranger).
##   P4  Z, bold, sits on the other seat, never on X's; the guest sees both on their seats.
##   P5  X, made shy while seated beside Z, gets up for "stranger".
##   P6  for each cause, X sits again and is then: shot at ("shot"), sent aside by a car ("car"), shown
##       a fight ("fight"), near a car alight ("fire"), hurt ("hurt"); the host's player sits on X's
##       seat ("taken": the seat the player's, X up); the hours end ("time"); and X's stay runs out
##       ("time"). Each: X up within 2 s, for that cause, X's seat free of X in the table.
##   P7  W, waiting for a bus (sit_first), at 03:00 takes a bus shelter's bench; their bus stands them
##       up ("bus").
##   P8  the same person and seats draw the same choice twice (choose_for is a fixed draw), and with
##       sits 0.5 the seats a person passes split the way their own numbers say.
##   P9  all along, every frame: everyone sitting is on a seat the table gives them, nobody is on two,
##       and the people seated never outnumber the seats in the table.
## Break, on the host: --sitpeople-break=sits takes "sits" out of the people's files (nobody sits:
## P2, P4, P6, P7 and P8 must FAIL; it takes out "waiting" too).

const Seats := preload("res://core/seats.gd")
const Kinds := preload("res://core/kinds.gd")
const CHECKS := 23
const NEAR := 0.05

var main: Node
var seats: Node
var failed := 0
var checks := 0
var bad_frames := 0
var bad_why := ""
var most_sitting := 0
var watching := false


func run(m: Node) -> void:
	main = m
	seats = main.seats
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	for f in Mods.data("people").values():
		if f is Dictionary and f.get("sitting") is Dictionary:
			if args.has("--sitpeople-break=sits"):
				f["sitting"].erase("sits")
				f["sitting"].erase("waiting")
			else:
				f["sitting"]["sits"] = 1.0
				f["sitting"]["waiting"] = 1.0
	seats.forget_conf()               # (core/seats.gd keeps people_conf() made: changed in place, it is made again)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 3.0)
	var me: CharacterBody3D = main.local_player()
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var found := _thing_near(spawn, "base:bench", 2, 3)
	var shelter := _thing_near(spawn, "base:bus_shelter", 1, 8)
	var a := str(found[0])
	print("SITPEOPLE bench %s, shelter %s" % [a, shelter[0]])
	if a == "":
		_check(false, "a street bench with two seats near the spawn")
		_end()
		return
	var b := a.substr(0, a.rfind(":") + 1) + "1"
	me.global_position = _before(a, 9.0)
	await _wait(3.0)
	for p in get_tree().get_nodes_in_group("npcs"):
		p.queue_free()                     # (the town's own walkers: the check's people are the only ones)
	await _wait(0.5)
	watching = true
	var ax: Transform3D = seats.place(a)
	var front: Vector3 = ax.origin - ax.basis.z * 1.6
	var side: Vector3 = ax.basis.x

	# P1: outside the hours.
	var x := _person(front, side, 1_200_000_001, 0.9)
	await _wait(6.0)
	_check(x != null and x.sat_count == 0 and Seats.seat_of_person(str(x.name)) == "", "P1 at 03:00 (outside the hours %s) X walks by for 6 s and does not sit (sat %d)" % [Seats.people_conf().get("hours"), x.sat_count if x != null else -1])

	# P2: in the hours.
	Rules.set_value("base:time_of_day", 13.0)
	await _until(func(): return x.sitting, 10.0)
	var xs := str(x.seat)
	_check(x.sitting and (xs == a or xs == b) and str(seats.taken.get(xs, "")) == str(x.name), "P2 at 13:00 X sits on a free seat (%s), the table naming it" % xs)
	await _wait(0.8)
	var off := _off(x)
	_check(x.sitting and off < NEAR and x.figure != null and x.figure.pose == "sit", "P2 X's body on the seat (%.3f m off) and posed \"%s\"" % [off, x.figure.pose if x.figure != null else "-"])
	var g = await _step("see", {"who": [str(x.name)], "at": [x.global_position]})
	_check(g is Dictionary and int(g.get("seen", 0)) == 1 and float(g.get("off", 9.0)) < 0.1, "P2 the guest sees X on the seat in the table, sitting, posed sit, %.3f m from the host's X (%s)" % [float(g.get("off", 9.0)) if g is Dictionary else 9.0, g])

	# P3: the shy one does not sit beside a stranger.
	var y := _person(front, side, 1_200_000_002, 0.1)
	await _wait(8.0)
	_check(y != null and y.sat_count == 0, "P3 Y (nerve 0.1, under shy_below %.2f) walks by for 8 s with a seat free beside X and does not sit (sat %d)" % [float(Seats.people_conf().get("shy_below")), y.sat_count if y != null else -1])
	if y != null:
		y.queue_free()

	# P4: a bold one sits beside X, never on X's seat.
	var z := _person(front, side, 1_200_000_003, 0.9)
	await _until(func(): return z.sitting, 10.0)
	_check(z.sitting and str(z.seat) != "" and str(z.seat) != str(x.seat) and x.sitting, "P4 Z sits (%s), not on X's seat (%s), X still seated" % [z.seat, x.seat])
	await _wait(0.8)
	g = await _step("see", {"who": [str(x.name), str(z.name)], "at": [x.global_position, z.global_position]})
	_check(g is Dictionary and int(g.get("seen", 0)) == 2 and float(g.get("off", 9.0)) < 0.1, "P4 the guest sees both on their seats (%s)" % [g])

	# P5: X made shy, with Z beside: up for the stranger.
	x.nerve = 0.1
	await _until(func(): return not x.sitting, 2.0)
	_check(not x.sitting and str(x.stood_for) == "stranger" and Seats.seat_of_person(str(x.name)) == "", "P5 X, made shy beside Z, gets up: \"%s\"" % x.stood_for)
	x.nerve = 0.9
	z.stand_up("test")
	z.queue_free()

	# P6: what gets them up, one cause at a time.
	var causes := ["shot", "car", "fight", "fire", "hurt", "taken", "hours", "stay"]
	for cause in causes:
		await _resit(x, front)
		if not x.sitting:
			_check(false, "P6 %s: X sits again first (it did not, in 10 s: seat \"%s\", rest %.1f, look %.1f, would choose \"%s\", %.1f m from the bench's front, freeze %s, scared %.1f, knocked %.1f, watching %.1f, stood for %s, table %s)" % [cause, x.seat, x._sit_rest, x._sit_look, seats.choose_for(x), x.global_position.distance_to(front + Vector3.UP * 0.95), x.freeze, x.scared, x.knocked, x.watching, x.stood_for, seats.taken])
			continue
		var on := str(x.seat)
		match cause:
			"shot":
				x.hear_shot(x.global_position + Vector3(6, 0, 0), 60.0, 0)
			"car":
				x.dodge(side, 1.4)
			"fight":
				x.see_fight(x.global_position + side * 4.0, 0, false)
			"fire":
				x.back_off(x.global_position + side * 3.0, 11.0)
			"hurt":
				x.hurt(5.0, 0, {})
			"taken":
				me.global_position = _before(on, 0.8)
				me.velocity = Vector3.ZERO
				await _wait(0.6)
				me.sit(on)
			"hours":
				Rules.set_value("base:time_of_day", 23.0)
			"stay":
				x._sit_left = 0.2
		await _until(func(): return not x.sitting, 2.0)
		var want: String = "time" if cause == "hours" or cause == "stay" else cause
		var ok: bool = not x.sitting and str(x.stood_for) == want and Seats.seat_of_person(str(x.name)) == ""
		if cause == "taken":
			await _wait(1.0)
			ok = ok and Seats.sitter(on) == multiplayer.get_unique_id() and x.knocked <= 0.0 and str(x.stood_for) == "taken"
		_check(ok, "P6 %s: X up for \"%s\" (wanted \"%s\"), its seat free of X%s" % [cause, x.stood_for, want, (", the seat now the host's (%d)" % Seats.sitter(on)) if cause == "taken" else ""])
		if cause == "taken":
			me.unseat()
			await _wait(0.4)
			me.global_position = _before(on, 9.0)        # (out of X's way back to the bench)
			await _wait(0.3)
		Rules.set_value("base:time_of_day", 13.0)

	# P7: someone waiting for a bus takes the shelter's bench, at any hour; their bus stands them up.
	if str(shelter[0]) == "":
		_check(false, "P7 a bus shelter within eight squares of the spawn")
		_check(false, "P7 (not run)")
	else:
		Rules.set_value("base:time_of_day", 3.0)
		var sx: Transform3D = seats.place(str(shelter[0]))
		var at: Vector3 = sx.origin - sx.basis.z * 2.0
		me.global_position = _before(str(shelter[0]), 9.0)
		await _wait(2.0)
		var w := _person(at, sx.basis.x * 0.3, 1_200_000_004, 0.9, {"sits": 0.0})
		if w != null:
			w.sit_first = true
		await _until(func(): return w != null and w.sitting, 10.0)
		var on := str(w.seat) if w != null else ""
		_check(w != null and w.sitting and on.begins_with(str(shelter[0]).substr(0, str(shelter[0]).rfind(":") + 1)), "P7 W, waiting for a bus at 03:00 with sits 0, sits on the shelter's bench (%s)" % on)
		if w != null:
			w.stand_up("bus")
		_check(w != null and not w.sitting and str(w.stood_for) == "bus" and Seats.seat_of_person(str(w.name)) == "", "P7 their bus stands W up (\"%s\"), the seat freed" % (w.stood_for if w != null else "-"))
		if w != null:
			# item 530: the real door takes over the waiting rider; the preference must not outlive it
			w.sit_first = true
			var transit: Node = Hooks.get_node("base_buses")
			var ambient: Node = Hooks.get_node("base_ambient")
			var bus_at: Vector3 = at - sx.basis.z * 4.0
			var bus: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), main.city.ground(Vector3(bus_at.x, 0, bus_at.z)) + Vector3.UP * 1.6), "transient": true})
			var cc := {"node": bus, "door": bus.entrances[0], "dwell": 5.0, "riders": [], "boarding": [], "route": {"def": {"off_after": [1, 1]}}}
			transit._open(main, ambient, cc, {"waiting": [w], "filled": true})
			_check(not w.sit_first and cc.boarding.has(w), "P7 the bus's door takes W over: no longer waiting (sit_first %s)" % str(w.sit_first))
			transit._board(ambient, cc, w)
			transit._open(main, ambient, cc, {"waiting": [], "filled": true})
			_check(w.aboard == "" and not w.sit_first, "P7 W, put off again at 03:00, is an ordinary rider (sit_first %s)" % str(w.sit_first))
		Rules.set_value("base:time_of_day", 13.0)

	# P8: the draw is fixed.
	await _resit(x, front, false)
	x.stand_up("test")
	x._sit_rest = 0.0
	x._sit_last = ""
	x.global_position = front + Vector3.UP * 0.95
	var first: String = seats.choose_for(x)
	var again: String = seats.choose_for(x)
	_check(first != "" and first == again, "P8 the same person and seats choose the same twice (%s, %s)" % [first, again])
	var keep := float(x.sits)
	x.sits = 0.5
	var picks := 0
	var says := 0
	for row in seats.near(x.global_position - Vector3.UP * 0.95, float(Seats.people_conf().get("near", 6.0))):
		var sn := str(row[0])
		var mine := Figure_number(int(x.person), "sit " + sn) % 1000 < 500
		says += 1 if mine else 0
	var pick: String = seats.choose_for(x)
	picks = 1 if pick != "" else 0
	_check((says > 0) == (picks == 1), "P8 with sits 0.5, the seats X's own numbers pass (%d) and its choice (%s) agree" % [says, pick])
	x.sits = keep

	watching = false
	_check(bad_frames == 0, "P9 every frame: everyone sitting is on their own seat in the table, nobody on two, no more people seated than seats (%d bad frames%s; at most %d seated at once)" % [bad_frames, (": " + bad_why) if bad_why != "" else "", most_sitting])
	_end()


static func Figure_number(n: int, what: String) -> int:
	return preload("res://core/figure.gd").number_for(n, what)


func _physics_process(_delta: float) -> void:
	if not watching or main == null:
		return
	var t: Dictionary = seats.taken
	var on_seats := 0
	var names: Dictionary = {}
	for s in t:
		if t[s] is String:
			on_seats += 1
			if names.has(t[s]):
				bad_frames += 1
				bad_why = "%s on two seats" % t[s]
			names[t[s]] = true
	var n := 0
	for p in get_tree().get_nodes_in_group("npcs"):
		if p.get("sitting"):
			n += 1
			if str(t.get(str(p.seat), "")) != str(p.name):
				bad_frames += 1
				bad_why = "%s sitting on %s, which the table gives to %s" % [p.name, p.seat, t.get(str(p.seat), "nobody")]
	if n > on_seats:
		bad_frames += 1
		bad_why = "%d seated, %d people's seats in the table" % [n, on_seats]
	most_sitting = maxi(most_sitting, n)


## Calm X, put them back by the bench, and let them choose again: until seated (or not, `wait`).
func _resit(x: Node, front: Vector3, wait := true) -> void:
	if x.sitting or str(x.seat) != "":
		x.stand_up("test")
	x.scared = 0.0
	x.watching = 0.0
	x.angry = 0.0
	x.knocked = 0.0
	x.health = 100.0
	x._sit_rest = 0.0
	x._sit_look = 0.0
	x._sit_last = ""
	x._back_to = null                      # (on their way back to the pavement from the last time: not looking for seats)
	x.linear_velocity = Vector3.ZERO
	x.global_position = front + Vector3.UP * 0.95
	if wait:
		await _until(func(): return x.sitting, 10.0)
		await _wait(0.5)


func _person(at: Vector3, side: Vector3, pick: int, nerve: float, more := {}) -> Node:
	var p0: Vector3 = main.city.ground(at + side * 2.5) + Vector3.UP * 0.95
	var p1: Vector3 = main.city.ground(at - side * 2.5) + Vector3.UP * 0.95
	var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), main.city.ground(at) + Vector3.UP * 0.95), "path": [p0, p1],
		"pick": pick, "nerve": nerve, "temper": 0.1, "fighter": false, "armed": false, "transient": true}
	data.merge(more, true)
	var n: Node = main.spawn_entity(data)
	if n == null:
		print("SITPEOPLE could not spawn a person")
	return n


## [seat 0's name, distance] of the nearest street thing of `id` with at least `count` seats, within
## `squares` of `from`.
func _thing_near(from: Vector3, id: String, count: int, squares: int) -> Array:
	var best := ""
	var best_d := INF
	var k0: Vector2i = main.city.cell_of(from)
	for dx in range(-squares, squares + 1):
		for dz in range(-squares, squares + 1):
			var k := k0 + Vector2i(dx, dz)
			if not main.city.in_map(k):
				continue
			var things: Array = main.city.street_things(k)
			for n in things.size():
				if str(things[n]["id"]) != id or (Kinds.of("street/" + id).get("seats", []) as Array).size() < count:
					continue
				var at: Vector3 = main.city.origin(k) + (things[n]["xform"] as Transform3D).origin
				if at.distance_to(from) < best_d:
					best_d = at.distance_to(from)
					best = "s:%d,%d,%d:0" % [k.x, k.y, n]
	return [best, best_d]


## Where a person is put on a seat (core/npc.gd _sit_step): the seat's place, the feet "drop" under its top.
func _off(p: Node3D) -> float:
	var xf = seats.place(str(p.seat))
	if xf == null:
		return 9.0
	var to: Vector3 = (xf as Transform3D).origin - Vector3.UP * float(Seats.conf()["drop"]) + Vector3.UP * float(p._half)
	return p.global_position.distance_to(to)


func _before(seat: String, far: float) -> Vector3:
	var xf: Transform3D = seats.place(seat)
	var p := xf.origin - xf.basis.z * far
	p.y = main.city.stand_on(p) + 0.05
	return p


# --- talking to the guest ---

var _from_guest: Dictionary = {}
var _n := 0


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _step(step: String, extra: Dictionary) -> Variant:
	_n += 1
	_from_guest.erase(step)
	var st := {"step": step, "n": _n}
	st.merge(extra)
	Net.share("sitpeoplecheck", st)
	await _until(func(): return _from_guest.has(step), 15.0)
	return _from_guest.get(step)


func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("sitpeoplecheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		if str(st["step"]) == "done":
			break
		var report := {"seen": 0, "off": 0.0, "why": ""}
		var who: Array = st.get("who", [])
		var at: Array = st.get("at", [])
		for i in who.size():
			var p: Node3D = main.entities.get_node_or_null(NodePath(str(who[i])))
			var on := Seats.seat_of_person(str(who[i]))
			if p == null or on == "" or not p.get("sitting") or p.figure == null or p.figure.pose != "sit":
				report["why"] += "%s: node %s, seat \"%s\", sitting %s, pose %s; " % [who[i], p != null, on, p.get("sitting") if p != null else "-", p.figure.pose if p != null and p.figure != null else "-"]
				continue
			report["seen"] += 1
			report["off"] = maxf(float(report["off"]), p.global_position.distance_to(at[i]))
		guest_says.rpc_id(1, str(st["step"]), report)
	get_tree().quit()


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": sitpeople, ", what)


func _end() -> void:
	_n += 1
	Net.share("sitpeoplecheck", {"step": "done", "n": _n})
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: sitpeople, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("SITPEOPLE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	get_tree().quit()
