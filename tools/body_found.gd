extends Node
## Check: a body in the street is found (docs/people.md Job 5; reactions.json "body_found"; core/npc.gd
## _body_poll, body_found, _found_step).
##     -- --host --bodyfound [--port=N]
## On a floor of its own high over the map the player kills one person, alone; people then stand round
## the body. A shot fired near it 5 s after the death puts the finding off: nobody answers before the
## shot is 10 s gone. Then, at most six answer, the friend first though they stand furthest: the friend
## kneels by the body, the timid one runs, one (and only one) calls from 4 m with the phone up and the
## call names the player, one films from 5 m, the rest gather at 4 m and watch; the seventh and eighth
## nearest, one behind a wall and one 20 m off do nothing. The body is kept past its corpse_time while
## they are round it, and they go back to their way when the table's seconds are up.
##     -- --host --bodyfound=guest   with   -- --join=127.0.0.1 --bodyfound=guest   beside it
## The same, with a guest standing near: it must see somebody filming the body (BODYFOUND guest: PASS).
## Made fault --body-break=blind (nobody finds a body): BODYFOUND: FAIL. Ends with BODYFOUND: PASS or
## FAIL (BODYFOUND_GUEST: on =guest).

const Reactions := preload("res://core/reactions.gd")
const Figure := preload("res://core/figure.gd")
const Mood := preload("res://core/mood.gd")
const FLOOR := 340.0
const KIND := "base:pedestrian"

var main: Node
var me: Node3D
var failed := 0
var tag := "BODYFOUND"


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "BODYFOUND_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var guest: Node3D = null
	if mode == "guest":
		var waited := 0.0
		while guest == null and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
			for p in main.players.get_children():
				if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
					guest = p
		_say(guest != null, "a guest joined (%.0f s)" % waited)
		if guest == null:
			_end()
			return
		await _wait(3.0)
	_stage()
	var peer := int(me.peer_id)
	me.global_position = _on(Vector3(0, 0, 3), 1.0)
	await _wait(0.5)
	var said: Array = []
	var reported: Array = []
	var called: Array = []
	Hooks.on("person_reacted", func(i): if str(i.get("event", "")) == "body_found": said.append(i))
	Hooks.on("body_reported", func(i): reported.append(i))
	Hooks.on("crowd_called", func(i): called.append(i))

	# 0. the table by itself
	var plain := {"nerve": 0.6, "temper": 0.3, "fighter": false, "armed": false, "knows": "", "share": 0.5}
	_say(_row({"nerve": 0.1, "knows": "household", "share": 0.5}) == "help" and _row({"nerve": 0.1, "knows": "", "share": 0.5}) == "flee", "the table: one who knew them helps, a timid stranger runs")
	_say(_row(plain) == "call" and _row(plain, {"call": 1}) == "gather" and _row(plain.merged({"share": 0.1}, true), {"call": 1}) == "film" and _row(plain.merged({"share": 0.9}, true), {"call": 1}) == "nothing", "the table: one calls, then by their share film, gather or walk on (\"most\" is kept)")

	# 1. one killed, alone; people come to stand near afterwards
	var v: Node3D = await _someone(Vector3(0, 0, 0), {"pick": 72001, "party": "bf1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	v.health = 1.0
	v.hurt(5.0, peer, {})
	var died := _now()
	var corpse: float = v.corpse_time
	me.global_position = _on(Vector3(0, 0, -25), 1.0)
	_say(v.dead and v.killed_by == peer, "killed by the player (dead %s, killed_by %d)" % [v.dead, v.killed_by])
	await _wait(1.5)
	var film_pick := _pick(72100, 0.0, 0.3)
	var gather_a := _pick(72200, 0.3, 0.8)
	var gather_b := _pick(gather_a + 1, 0.3, 0.8)
	var film_b := _pick(film_pick + 1, 0.0, 0.3)       # (the caller-to-be films too if another nearer calls first)
	var friend: Node3D = await _someone(Vector3(8, 0, 0), {"pick": 72002, "party": "bf1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var timid: Node3D = await _someone(Vector3(-2, 0, 0.5), {"pick": 72003, "fighter": false, "nerve": 0.1, "temper": 0.2})
	var caller: Node3D = await _someone(Vector3(0, 0, -2), {"pick": film_b, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var filmer: Node3D = await _someone(Vector3(2.5, 0, 2.5), {"pick": film_pick, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var gath1: Node3D = await _someone(Vector3(-3, 0, -2.5), {"pick": gather_a, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var gath2: Node3D = await _someone(Vector3(3.5, 0, -2.5), {"pick": gather_b, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var late1: Node3D = await _someone(Vector3(-6, 0, 3), {"pick": 72005, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var late2: Node3D = await _someone(Vector3(6, 0, 4), {"pick": 72006, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var walled: Node3D = await _someone(Vector3(0, 0, 7), {"pick": 72007, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var far: Node3D = await _someone(Vector3(20, 0, 0), {"pick": 72008, "fighter": false, "nerve": 0.6, "temper": 0.3})
	_wall(_on(Vector3(0, 0, 5.5), 1.5), Vector3(8, 3, 0.4))
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-5, 0, -8), 1.0))
	var all := [friend, timid, caller, filmer, gath1, gath2, late1, late2, walled, far]
	while _now() - died < 5.0:
		await _wait(0.1)
	Mood.note_shot(v.global_position + Vector3(6, 0, 0))      # a shot near it: the danger is not gone
	var shot_at := _now()
	while _now() - shot_at < 9.0:
		await _wait(0.1)
	_say(said.is_empty() and not v.body_told, "nobody answers before the shot is 10 s gone (%d answers %.1f s after the death)" % [said.size(), _now() - died])
	var t := 0.0
	while t < 4.0 and said.is_empty():
		await _wait(0.1)
		t += 0.1
	var after := _now() - shot_at
	_say(not said.is_empty() and after >= 9.9 and after < 11.5, "they answer once it is (%.1f s after the shot, %.1f after the death)" % [after, _now() - died])
	_say(said.size() == 6, "six answer, no more (%d)" % said.size())
	_say(friend.found_answer == "help" and friend._helping == v, "the friend, the furthest of them, goes to help (%s)" % _a(friend))
	_say(timid.found_answer == "flee" and timid.scared > 0.0, "the timid one runs (%s)" % _a(timid))
	# (who of the two with a filming share is nearer when the body is found calls; the other films. With
	# a guest near, moods wake and people shift before then, so the check takes them by their answer.)
	var pair := [caller, filmer]
	var callers := pair.filter(func(p): return p.found_answer == "call")
	var filmers := pair.filter(func(p): return p.found_answer == "film")
	var p_caller: Node3D = callers[0] if callers.size() == 1 and filmers.size() == 1 else caller
	var p_filmer: Node3D = filmers[0] if callers.size() == 1 and filmers.size() == 1 else filmer
	_say(callers.size() == 1 and filmers.size() == 1 and gath1.found_answer == "gather" and gath2.found_answer == "gather", "one calls, one films, two gather (%s / %s / %s / %s; %.1f / %.1f / %.1f / %.1f m from the body when found)" % [_a(caller), _a(filmer), _a(gath1), _a(gath2), _flat(caller, v), _flat(filmer, v), _flat(gath1, v), _flat(gath2, v)])
	_say(late1.found_answer == "" and late2.found_answer == "" and walled.found_answer == "" and far.found_answer == "", "the seventh and eighth, one behind a wall and one 20 m off do nothing (%s / %s / %s / %s)" % [_a(late1), _a(late2), _a(walled), _a(far)])
	var knelt := false
	var phone := false
	var filmed := false
	var gathered := 0
	var cd := INF
	var fd := INF
	var gd := 0.0
	t = 0.0
	while t < 10.0 and not (knelt and phone and filmed and gathered == 2 and not reported.is_empty()):
		await _wait(0.1)
		t += 0.1
		if friend.pose == "kneel" and friend.global_position.distance_to(v.global_position) < 2.0:
			knelt = true
		if p_caller.pose == "phone":
			phone = true
			cd = _flat(p_caller, v)
		if p_filmer.pose == "film":
			filmed = true
			fd = _flat(p_filmer, v)
		gathered = 0
		gd = 0.0
		for g in [gath1, gath2]:
			if g._found_there:
				gathered += 1
				gd = maxf(gd, absf(_flat(g, v) - 4.0))
	_say(knelt, "the friend kneels by the body")
	_say(phone and absf(cd - 4.0) < 1.0, "the caller stands %.1f m off, the phone up" % cd)
	_say(filmed and absf(fd - 5.0) < 1.0, "the filmer stands %.1f m off, filming" % fd)
	_say(gathered == 2 and gd < 1.0, "%d gather in the ring at 4 m (the worst %.1f m out)" % [gathered, gd])
	var cs := called.filter(func(i): return i.get("entity") == p_caller)
	_say(reported.size() == 1 and int(reported[0].get("by", 0)) == peer and not cs.is_empty() and int(cs[0].get("by", 0)) == peer, "one call goes in, about the player who did it (%d body_reported, %d crowd_called)" % [reported.size(), cs.size()])
	while _now() - died < corpse + 2.0:
		await _wait(0.25)
	_say(is_instance_valid(v), "the body is kept past its %.0f s while people are round it" % corpse)
	if guest != null:
		await _wait(2.0)
	t = 0.0
	var busy := [friend, caller, filmer, gath1, gath2]
	while t < 20.0 and busy.any(_busy):
		await _wait(0.25)
		t += 0.25
	_say(not busy.any(_busy), "they go back to their way when the table's seconds are up (%.1f s more)" % t)
	_clear(all + [v])
	if guest != null:
		await _wait(6.0)                       # (the guest's verdict is in its own log; the sweep reads it)
	_end()


func _busy(p: Node3D) -> bool:
	return p._found_do != "" or p._helping != null or p.pose != ""


func _row(f: Dictionary, given: Dictionary = {}) -> String:
	return str(Reactions.answer("body_found", f, {}, given).get("do", "-"))


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


## The first pick from `from` whose fixed share is in [lo, hi).
func _pick(from: int, lo: float, hi: float) -> int:
	for p in range(from, from + 500):
		var s := (Figure.number_for(p, "share") % 1000) / 999.0
		if s >= lo and s < hi:
			return p
	return from


func _flat(a: Node3D, b: Node3D) -> float:
	return Vector2(a.global_position.x - b.global_position.x, a.global_position.z - b.global_position.z).length()


func _a(p: Node3D) -> String:
	return p.found_answer if p.found_answer != "" else "nothing"


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


## The guest's half: its own floor where the host's is; every person it is sent, watched for the
## shared pose `film`.
func _guest() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	me = main.local_player()
	if me == null:
		get_tree().quit()
		return
	_stage()
	var filmed := false
	var t := 0.0
	while t < 90.0 and not filmed:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for p in get_tree().get_nodes_in_group("npcs"):
			if p.global_position.y > FLOOR - 5.0 and str(p.pose) == "film":
				filmed = true
	print("BODYFOUND guest %s: somebody seen filming the body: %s" % ["ok" if filmed else "FAIL", filmed])
	print("BODYFOUND guest: %s" % ("PASS" if filmed else "FAIL"))
	await _wait(20.0)
	get_tree().quit()


func _stage() -> void:
	_wall(Vector3(0, FLOOR - 0.5, 0), Vector3(300, 1, 300))


func _wall(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := _on(at, 0.95)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}      # (a path of one point: they stand there)
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	if who.health > 1.0:
		who.health = 1000.0
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.2)


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("BODYFOUND %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
