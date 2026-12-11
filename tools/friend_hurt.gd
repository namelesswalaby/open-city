extends Node
## Check: one a person knows is hurt, and they answer (docs/people.md Job 4; reactions.json
## "friend_hurt"; core/npc.gd _tell_friend_hurt, friend_hurt, _help_step).
##     -- --host --friendhurt [--port=N]
## On a floor of its own high over the map, a party of six stands round one of them. The player
## knocks that one down: the bold one goes for the player, the timid one runs and calls, the plain one
## goes over and kneels by them, and they are up sooner than alone. A stranger as near, a friend 20 m
## off and a friend behind a wall do nothing. Then a person does it: the bold friend goes for that
## person, the timid one runs and calls nobody. Then one is killed: a friend kneels by the body and
## gets up again in the table's seconds. The table itself: the armed draw, `knows` holds.
##     -- --host --friendhurt=guest   with   -- --join=127.0.0.1 --friendhurt=guest   beside it
## The same, with a guest standing near: it must see the helper kneel (FRIENDHURT guest: PASS).
## Made fault --friend-break=blind (nobody is told): FRIENDHURT: FAIL. Ends with FRIENDHURT: PASS or
## FAIL (FRIENDHURT_GUEST: on =guest).

const Reactions := preload("res://core/reactions.gd")
const FLOOR := 330.0
const KIND := "base:pedestrian"

var main: Node
var me: Node3D
var failed := 0
var tag := "FRIENDHURT"


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "FRIENDHURT_GUEST"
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
	me.global_position = _on(Vector3(0, 0, 5), 1.0)
	await _wait(0.5)
	var said: Array = []
	Hooks.on("person_reacted", func(i): if str(i.get("event", "")) == "friend_hurt": said.append(i))

	# 0. the table by itself
	var armed_row := Reactions.answer("friend_hurt", {"nerve": 0.8, "temper": 0.2, "fighter": true, "armed": true, "knows": "party"})
	var plain_row := Reactions.answer("friend_hurt", {"nerve": 0.6, "temper": 0.3, "fighter": false, "armed": false, "knows": "household"})
	_say(str(armed_row.get("do", "")) == "draw" and str(plain_row.get("do", "")) == "help", "the table: one armed and bold draws (%s), one plain helps (%s)" % [armed_row.get("do", "-"), plain_row.get("do", "-")])
	_say(Reactions.conditions_met({"knows": "any"}, {"knows": "workmate"}) and not Reactions.conditions_met({"knows": "household"}, {"knows": "party"}) and not Reactions.conditions_met({"knows": "any"}, {"knows": ""}), "the condition `knows`: any of them for \"any\", only its own otherwise, never a stranger")

	# 1. the player knocks one of a party down
	var v: Node3D = await _someone(Vector3(0, 0, 0), {"pick": 71001, "party": "fh1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var bold: Node3D = await _someone(Vector3(-3, 0, -1), {"pick": 71002, "party": "fh1", "fighter": true, "nerve": 0.9, "temper": 0.9})
	var timid: Node3D = await _someone(Vector3(3, 0, -1), {"pick": 71003, "party": "fh1", "fighter": false, "nerve": 0.1, "temper": 0.2})
	var helper: Node3D = await _someone(Vector3(0, 0, -3), {"pick": 71004, "party": "fh1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var stranger: Node3D = await _someone(Vector3(-2, 0, -3), {"pick": 71005, "fighter": false, "nerve": 0.6, "temper": 0.3})
	var far: Node3D = await _someone(Vector3(20, 0, 0), {"pick": 71006, "party": "fh1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var walled: Node3D = await _someone(Vector3(0, 0, 6), {"pick": 71007, "party": "fh1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	_wall(_on(Vector3(0, 0, 3), 1.5), Vector3(6, 3, 0.4))
	me.global_position = _on(Vector3(2, 0, 1.5), 1.0)
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-4, 0, -6), 1.0))
		await _wait(3.0)
	await _wait(0.5)
	v.hurt(30.0, peer, {"floors": true})
	var struck_at := Time.get_ticks_msec() / 1000.0
	await _wait(0.3)
	_say(bold.friend_answer == "fight" and bold.foe == peer and bold.angry > 0.0, "the bold friend goes for the player (%s, after %d, anger %.1f)" % [_a(bold), bold.foe, bold.angry])
	_say(timid.friend_answer == "flee" and timid.scared > 0.0 and (timid._call_in >= 0.0 or timid.called), "the timid friend runs and calls (%s, %.1f s of fright, call in %.1f)" % [_a(timid), timid.scared, timid._call_in])
	_say(helper.friend_answer == "help" and helper._helping == v, "the plain friend goes to help (%s)" % _a(helper))
	_say(stranger.friend_answer == "" and far.friend_answer == "" and walled.friend_answer == "", "a stranger as near, a friend 20 m off and a friend behind a wall do nothing (%s / %s / %s)" % [_a(stranger), _a(far), _a(walled)])
	var knelt := false
	var up_in := -1.0
	var t := 0.0
	while t < 6.0 and up_in < 0.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		knelt = knelt or helper.pose == "kneel"
		if not v.downed and v.knocked <= 0.0:
			up_in = Time.get_ticks_msec() / 1000.0 - struck_at
	_say(knelt, "the helper knelt by them (pose kneel)")
	_say(up_in > 0.0 and up_in < 3.6, "with a friend by them they were up in %.1f s (alone: 4 s or more)" % up_in)
	if guest != null:
		await _wait(2.0)
	bold.calm()
	_clear([v, bold, timid, helper, stranger, far, walled])
	me.global_position = _on(Vector3(80, 0, 80), 1.0)

	# 2. a person does it
	var v2: Node3D = await _someone(Vector3(-40, 0, 0), {"pick": 71011, "party": "fh2", "fighter": false, "nerve": 0.9, "temper": 0.3})
	var bold2: Node3D = await _someone(Vector3(-43, 0, -1), {"pick": 71012, "party": "fh2", "fighter": true, "nerve": 0.9, "temper": 0.9})
	var timid2: Node3D = await _someone(Vector3(-37, 0, -1), {"pick": 71013, "party": "fh2", "fighter": false, "nerve": 0.1, "temper": 0.2})
	var doer: Node3D = await _someone(Vector3(-40, 0, 3), {"pick": 71014, "fighter": true, "nerve": 0.9, "temper": 0.9})
	doer.go_after_body(v2, 20.0)
	t = 0.0
	while t < 8.0 and bold2.friend_answer == "":
		await _wait(0.2)
		t += 0.2
	_say(bold2.friend_answer == "fight" and bold2.foe_body == doer and bold2.foe == 0, "a person struck their friend: the bold one goes for that person (%s, after %s)" % [_a(bold2), str(bold2.foe_body.name) if bold2.foe_body != null else "nobody"])
	_say(timid2.friend_answer == "flee" and timid2._call_in < 0.0 and not timid2.called, "the timid one runs, and calls nobody about a person (%s, call in %.1f)" % [_a(timid2), timid2._call_in])
	var by_who := said.filter(func(i): return i.get("entity") == bold2 and int(i.get("by", -1)) == 0 and int(i.get("by_who", 0)) == doer.person)
	_say(not by_who.is_empty(), "person_reacted names the person who did it (by 0, by_who %d)" % doer.person)
	doer.calm()
	bold2.calm()
	_clear([v2, bold2, timid2, doer])

	# 3. one is killed: a friend kneels by the body, and gets up again
	var v3: Node3D = await _someone(Vector3(40, 0, 0), {"pick": 71021, "party": "fh3", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var h3: Node3D = await _someone(Vector3(43, 0, -2), {"pick": 71022, "party": "fh3", "fighter": false, "nerve": 0.6, "temper": 0.3})
	me.global_position = _on(Vector3(40, 0, 8), 1.0)
	await _wait(0.3)
	v3.health = 1.0
	v3.hurt(5.0, peer, {})
	await _wait(0.3)
	_say(v3.dead and h3.friend_answer == "help", "a friend killed: the one by them goes to help (dead %s, %s)" % [v3.dead, _a(h3)])
	knelt = false
	var near := INF
	t = 0.0
	while t < 5.0 and not knelt:
		await _wait(0.1)
		t += 0.1
		knelt = h3.pose == "kneel"
		near = h3.global_position.distance_to(v3.global_position)
	_say(knelt and near < 2.0, "they kneel by the body (%.1f m off, in %.1f s)" % [near, t])
	t = 0.0
	while t < 16.0 and (h3._helping != null or h3.pose == "kneel"):
		await _wait(0.25)
		t += 0.25
	_say(h3._helping == null and h3.pose != "kneel", "and get up again within the table's 8 to 12 s (%.1f s more)" % t)
	_clear([v3, h3])

	# 4. a helper can still be knocked down (item 472): a blow on one walking over floors them and ends
	# the help (not slid on along the ground), and a car driven into one kneeling by a body runs them down.
	await _helper_hit(peer)
	await _helper_run_down(peer)

	var told := said.size()
	_say(told >= 6, "person_reacted for friend_hurt %d times (6 or more wanted)" % told)
	if guest != null:
		await _wait(6.0)                       # (the guest's verdict is in its own log; the sweep reads it)
	_end()


## One walking over to a body is floored by a blow (by nobody, so neither fright nor anger ends it):
## they lie where it threw them and give up helping.
func _helper_hit(peer: int) -> void:
	me.global_position = _on(Vector3(0, 0, -50), 1.0)
	var v: Node3D = await _someone(Vector3(0, 0, -70), {"pick": 71031, "party": "fh4", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var h: Node3D = await _someone(Vector3(9, 0, -70), {"pick": 71032, "party": "fh4", "fighter": false, "nerve": 0.6, "temper": 0.3})
	await _wait(0.3)
	v.health = 1.0
	v.hurt(5.0, peer, {})
	await _wait(0.8)                          # (on their way: about half of the 9 m)
	var going: bool = h._helping == v and h.pose != "kneel"
	h.hurt(1.0, 0, {"floors": true})
	var floored: bool = h.knocked > 0.0
	await _wait(0.6)                          # (the throw itself spent: then they lie, not go on towards the body)
	var from: Vector3 = h.global_position
	await _wait(1.2)
	var crept: float = Vector2(h.global_position.x - from.x, h.global_position.z - from.z).length()
	_say(going and floored and h.knocked > 0.0 and h._helping == null and h.pose != "kneel" and crept < 0.6,
		"a blow on one walking over floors them and ends the help (going %s, knocked %.1f, helping %s, %s, moved %.1f m while down)" % [going, h.knocked, h._helping != null, h.pose, crept])
	_clear([v, h])


## A car at 12 m/s into one kneeling by a body: run down, knocked off their knees, the help over.
func _helper_run_down(peer: int) -> void:
	me.global_position = _on(Vector3(-60, 0, -50), 1.0)
	var v: Node3D = await _someone(Vector3(-60, 0, -70), {"pick": 71041, "party": "fh5", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var h: Node3D = await _someone(Vector3(-58, 0, -70), {"pick": 71042, "party": "fh5", "fighter": false, "nerve": 0.6, "temper": 0.3})
	await _wait(0.3)
	v.health = 1.0
	v.hurt(5.0, peer, {})
	var t := 0.0
	while t < 5.0 and h.pose != "kneel":
		await _wait(0.1)
		t += 0.1
	var knelt: bool = h.pose == "kneel"
	await _wait(0.5)
	var at: Vector3 = h.global_position
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(at.x, FLOOR + 0.6, at.z + 5.0)), "transient": true})
	await _wait(0.3)
	car.freeze = false
	h.last_run_down = 0.0
	var hit_knocked := 0.0
	t = 0.0
	while t < 3.0:
		if car.global_position.z > at.z - 8.0:
			car.linear_velocity = Vector3(0, car.linear_velocity.y, -12.0)
		hit_knocked = maxf(hit_knocked, h.knocked)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_say(knelt and h.last_run_down > 0.0 and hit_knocked > 0.0 and h._helping == null and h.pose != "kneel",
		"a car into one kneeling by a body runs them down (knelt %s, struck at %.1f m/s, knocked %.1f, helping %s, %s; car %.1f m on)" % [knelt, h.last_run_down, hit_knocked, h._helping != null, h.pose, at.z - car.global_position.z])
	_clear([v, h, car])


func _a(p: Node3D) -> String:
	return p.friend_answer if p.friend_answer != "" else "nothing"


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


## The guest's half: its own floor where the host's is; every person it is sent, watched for the
## shared pose `kneel`.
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
	var knelt := false
	var t := 0.0
	while t < 60.0 and not knelt:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for p in get_tree().get_nodes_in_group("npcs"):
			if p.global_position.y > FLOOR - 5.0 and str(p.pose) == "kneel":
				knelt = true
	print("FRIENDHURT guest %s: a friend seen kneeling by the one hurt: %s" % ["ok" if knelt else "FAIL", knelt])
	print("FRIENDHURT guest: %s" % ("PASS" if knelt else "FAIL"))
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
	print("FRIENDHURT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
