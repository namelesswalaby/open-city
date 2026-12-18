extends Node
## Check: barks over the head (docs/people.md Job 7; mods/base/talk/barks.json; core/barks.gd).
##     -- --host --barks [--port=N]
## On a floor of its own high over the map: the table draws a line that fits the answer, and names the
## other; a car coming at somebody 5 m off is answered with a bark over their head; the same person
## dodging again 3.5 s later says nothing (8 s a person), while another does; a third, inside 3 s of
## that, says nothing (3 s within an earshot); of two offered in one frame the nearer speaks; one 30 m
## off speaks to nobody; a person seeing their friend hurt says the friend's name; two residents who
## know each other meet and one greets the other by name, once; a person watching a person's fight
## barks; somebody whose bad day begins (moods.json, a break) says a line for that break, and every kind of break
## has one (item 609); somebody with a grudge who knows the player again says so (item 617). gun_seen's lines are in the data, and nothing tells it yet (no job).
##     -- --host --barks=guest   with   -- --join=127.0.0.1 --barks=guest   beside it
## The same with a guest near; then the guest is put 2 m from the one 30 m off, who barks again: the
## host does not show it (its player is out of earshot) and the guest does. The guest's half: it heard
## barks, each from somebody in its earshot (BARKS guest: PASS).
## Made faults --barks-break=deaf (nothing is said), --barks-break=rate (the rates not held) and
## --barks-break=nobreak (a bad day not heard), --barks-break=noknew (a grudge known again not heard):
## BARKS: FAIL. Ends with BARKS: PASS or FAIL (BARKS_GUEST: on =guest).

const People := preload("res://core/people.gd")
const FLOOR := 360.0
const KIND := "base:pedestrian"

var main: Node
var me: Node3D
var failed := 0
var tag := "BARKS"
var said: Array = []          # npc_barked: [entity, event, line]


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "BARKS_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 9.0)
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
	me.global_position = _on(Vector3(0, 0, 0), 1.0)
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-4, 0, -4), 1.0))
	await _wait(0.5)
	var barks: Node = main.barks
	Hooks.on("npc_barked", func(i): said.append([i.get("entity"), str(i.get("event", "")), str(i.get("line", ""))]))

	# 0. the table
	var t1: Node3D = await _someone(Vector3(3, 0, 3), {"pick": 81001, "nerve": 0.3, "temper": 0.2})
	var hands: String = barks.pick(t1, "aimed_at", "hands_up")
	var flee: String = barks.pick(t1, "aimed_at", "flee")
	_say(hands in ["Okay, okay! Easy!", "Don't shoot! Please!"] and flee in ["He's got a gun!", "Somebody call someone!"] and barks.pick(t1, "aimed_at", "nonsense") == "", "the table draws a line for the answer given, and none for an answer it has no line for (%s / %s)" % [hands, flee])
	var t2: Node3D = await _someone(Vector3(-3, 0, 3), {"pick": 81002, "nerve": 0.5, "temper": 0.2})
	var name2 := str(People.describe(81002).get("first", "?"))
	var hello: String = barks.pick(t1, "greeting", "", t2, "neighbour")
	_say(hello.contains(name2) and not hello.contains("{"), "a greeting names the other (%s; %s)" % [hello, name2])
	_say(barks.lines.has("gun_seen") and not barks.lines["gun_seen"].is_empty(), "gun_seen's lines are in the data (nothing tells it yet: no job)")
	_clear([t1, t2])

	# 1. a car comes at somebody: a bark over their head
	var a: Node3D = await _someone(Vector3(5, 0, 0), {"pick": 81010, "nerve": 0.5, "temper": 0.6})
	var b: Node3D = await _someone(Vector3(-5, 0, 0), {"pick": 81011, "nerve": 0.5, "temper": 0.6})
	var c: Node3D = await _someone(Vector3(0, 0, 6), {"pick": 81012, "nerve": 0.5, "temper": 0.6})
	await _wait(3.5)
	said.clear()
	a.dodge(Vector3(1, 0, 0), 2.0)
	await _wait(0.5)
	var label := a.get_node_or_null("Bark") as Label3D
	_say(_by(a, "car_close") == 1 and label != null and label.text != "" and label.position.y > 1.0, "a car comes at one 5 m off: a bark over their head (%s; label %s)" % [str(_lines(a)), label.text if label != null else "none"])
	await _wait(3.5)
	_say(label == null or not is_instance_valid(label) or a.get_node_or_null("Bark") == null, "the words are gone after their seconds")

	# 2. the same person again inside 8 s: nothing; another: yes
	a.dodge(Vector3(-1, 0, 0), 2.0)
	b.dodge(Vector3(1, 0, 0), 2.0)
	await _wait(0.5)
	_say(_by(a, "car_close") == 1 and _by(b, "car_close") == 1, "3.5 s later the same one dodging says nothing, another does (%d / %d)" % [_by(a, "car_close"), _by(b, "car_close")])

	# 3. inside 3 s within the player's earshot: nothing
	await _wait(1.0)
	c.dodge(Vector3(1, 0, 0), 2.0)
	await _wait(0.5)
	_say(_by(c, "car_close") == 0, "a third, 1.5 s after the last bark in earshot, says nothing (%d)" % _by(c, "car_close"))

	# 4. two in one frame: the nearer speaks
	var far1: Node3D = await _someone(Vector3(12, 0, 0), {"pick": 81013, "nerve": 0.5, "temper": 0.6})
	var near1: Node3D = await _someone(Vector3(0, 0, -3), {"pick": 81014, "nerve": 0.5, "temper": 0.6})
	await _wait(3.2)
	barks.offer(far1, "car_close")
	barks.offer(near1, "car_close")
	await _wait(0.3)
	_say(_by(near1, "car_close") == 1 and _by(far1, "car_close") == 0, "of two at once, the nearer speaks (3 m: %d, 12 m: %d)" % [_by(near1, "car_close"), _by(far1, "car_close")])

	# 5. 30 m off: nobody hears, so nothing is said
	var off: Node3D = await _someone(Vector3(30, 0, 0), {"pick": 81015, "nerve": 0.5, "temper": 0.6})
	await _wait(3.2)
	barks.offer(off, "car_close")
	await _wait(0.3)
	_say(_by(off, "car_close") == 0, "one 30 m off speaks to nobody (%d)" % _by(off, "car_close"))
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(30, 0, 2), 1.0))
		await _wait(1.5)
		barks.offer(off, "car_close")
		await _wait(0.5)
		_say(_by(off, "car_close") == 1 and off.get_node_or_null("Bark") == null, "the guest beside them: said, sent to the guest and not shown on the host (%d, host label %s)" % [_by(off, "car_close"), off.get_node_or_null("Bark") != null])
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-4, 0, -4), 1.0))
	_clear([a, b, c, far1, near1, off])

	# 6. a friend hurt: they say the friend's name
	var hurt: Node3D = await _someone(Vector3(-8, 0, 4), {"pick": 81020, "party": "bk1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	var mate: Node3D = await _someone(Vector3(-6, 0, 4), {"pick": 81021, "party": "bk1", "fighter": false, "nerve": 0.6, "temper": 0.3})
	await _wait(3.5)
	hurt.hurt(5.0, int(me.peer_id), {})
	await _wait(1.0)
	var hurt_name := str(People.describe(81020).get("first", "?"))
	var fl := _lines(mate)
	_say(_by(mate, "friend_hurt") == 1 and (fl.any(func(x): return x.contains(hurt_name)) or str(mate.friend_answer) in ["flee", "draw"]), "one sees their friend hurt and says so (%s: %s; %s)" % [mate.friend_answer, str(fl), hurt_name])
	_clear([hurt, mate])

	# 7. two residents who know each other meet: one greets the other, once
	var pair := _household()
	_say(not pair.is_empty(), "two residents of one household found (%s)" % str(pair))
	if not pair.is_empty():
		await _wait(3.5)
		var r1: Node3D = await _someone(Vector3(2, 0, 8), {"pick": pair[0], "nerve": 0.5, "temper": 0.4})
		var r2: Node3D = await _someone(Vector3(4, 0, 8), {"pick": pair[1], "nerve": 0.5, "temper": 0.4})
		await _wait(2.5)
		var g := _by(r1, "greeting") + _by(r2, "greeting")
		var gl := _lines(r1) + _lines(r2)
		var n1 := str(People.describe(pair[0]).get("first", "?"))
		var n2 := str(People.describe(pair[1]).get("first", "?"))
		_say(g == 1 and gl.size() == 1 and (str(gl[0]).contains(n1) or str(gl[0]).contains(n2)),"they greet by name, one of them (%s; %s, %s)" % [str(gl), n1, n2])
		await _wait(9.0)
		_say(_by(r1, "greeting") + _by(r2, "greeting") == 1, "and not again (%d)" % (_by(r1, "greeting") + _by(r2, "greeting")))
		_clear([r1, r2])

	# 8. a person's fight seen: the one watching barks
	var w: Node3D = await _someone(Vector3(0, 0, 10), {"pick": 81030, "nerve": 0.9, "temper": 0.2})
	await _wait(3.5)
	w.see_fight(_on(Vector3(0, 0, 14), 1.0), 0, false)
	await _wait(0.5)
	_say(_by(w, "person_fights") == 1, "one sees a person's fight and barks (%s)" % str(_lines(w)))
	_clear([w])

	# 9. (item 609) a bad day begins: they say so, a line for that break
	var kinds := {}
	for tier in People.moods.get("breaks", {}).values():
		for row in tier:
			kinds[str(row.get("do", ""))] = true
	var t9: Node3D = await _someone(Vector3(-2, 0, -6), {"pick": 81040, "nerve": 0.5, "temper": 0.4})
	var missing: Array = kinds.keys().filter(func(k): return barks.pick(t9, "break", k) == "")
	_say(kinds.size() >= 8 and missing.is_empty(), "every kind of break in moods.json has a line (%d kinds; none for %s)" % [kinds.size(), str(missing)])
	await _wait(3.5)
	t9.start_break({"do": "sulk", "secs": [10, 10]})
	await _wait(0.5)
	var sulk_lines: Array = barks.lines.get("break", []).filter(func(l): return str(l.get("do", "")) == "sulk").map(func(l): return str(l["text"]))
	_say(_by(t9, "break") == 1 and _lines(t9).any(func(x): return x in sulk_lines), "a bad day begins (sulk): they say a sulk's line (%s)" % str(_lines(t9)))
	t9.end_break()
	_clear([t9])

	# 10. (item 617) somebody who holds a grudge knows the player again: "I know you"
	var people: Node = Hooks.get_node_or_null("base_people")
	var residents: Array = People.everyone()
	_say(people != null and not residents.is_empty(), "the people script runs and the town has residents (%d)" % residents.size())
	if people != null and not residents.is_empty():
		await _wait(3.5)
		var who: int = residents[0]
		var g: Node3D = await _someone(Vector3(4, 0, -4), {"pick": who, "fighter": false, "nerve": 0.3, "temper": 0.3})
		people._record(who, g)["grudge"][int(me.peer_id)] = 1.0
		people.out[who] = g
		people._knew.erase("%d:%d" % [who, int(me.peer_id)])
		people._know_again(main)
		await _wait(0.5)
		var run_lines: Array = barks.lines.get("knew_you", []).filter(func(l): return str(l.get("do", "")) == "run").map(func(l): return str(l["text"]))
		_say(_by(g, "knew_you") == 1 and _lines(g).any(func(x): return x in run_lines), "one who holds a grudge knows the player again, runs and says so (%s; scared %.1f)" % [str(_lines(g)), g.scared])
		var fight_line: String = barks.pick(g, "knew_you", "fight")
		_say(fight_line != "", "and one who comes on has a line too (%s)" % fight_line)
		people.cast.erase(who)
		people.out.erase(who)
		_clear([g])
	if guest != null:
		await _wait(6.0)                       # (the guest's verdict is in its own log; the sweep reads it)
	_end()


func _by(who: Node3D, event: String) -> int:
	return said.filter(func(s): return s[0] == who and s[1] == event).size()


func _lines(who: Node3D) -> Array:
	return said.filter(func(s): return s[0] == who).map(func(s): return s[2])


## Two residents of one household, from the census.
func _household() -> Array:
	var all := People.everyone()
	for i in mini(all.size() - 1, 3000):
		if People.knows(int(all[i]), int(all[i + 1])) == "household":
			return [int(all[i]), int(all[i + 1])]
	return []


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


## The guest's half: barks heard, each from somebody within its earshot.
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
	var heard: Array = []
	Hooks.on("npc_barked", func(i):
		var e = i.get("entity")
		if is_instance_valid(e) and me != null:
			heard.append([str(i.get("line", "")), (e as Node3D).global_position.distance_to(me.global_position), e.get_node_or_null("Bark") != null]))
	var t := 0.0
	while t < 150.0 and heard.size() < 3:
		await _wait(0.5)
		t += 0.5
	await _wait(20.0)
	var worst := 0.0
	var shown := true
	for h in heard:
		worst = maxf(worst, float(h[1]))
		shown = shown and bool(h[2])
	var ok: bool = heard.size() >= 2 and worst <= 24.0 and shown
	print("BARKS guest %s: %d heard, over the head %s, the furthest %.1f m off (%s)" % ["ok" if ok else "FAIL", heard.size(), shown, worst, str(heard.map(func(h): return h[0]))])
	print("BARKS guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(5.0)
	get_tree().quit()


func _stage() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = Vector3(0, FLOOR - 0.5, 0)


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := _on(at, 0.95)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}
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
	print("BARKS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
