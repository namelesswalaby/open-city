extends Node
## Check: cops can panic (item 656; reactions.json "partner_maimed"; core/npc.gd _tell_partner_maimed,
## partner_maimed, tie_with; core/people.gd force_knows; mods/base/scripts/police.gd _routed).
##     -- --host --copspanic [--port=N]
## On a floor of its own high over the map. The table first: a shaky officer routs at a partner maimed,
## a steady one holds, and the same steady one routs for a partner he knows personally. Two officers
## always know each other (the badge, "force"), and some personally ("workmate", the same watch).
## Then the player, at a unit's car, blows one of three officers apart: the shaky one, in the fight,
## drops it and runs from the player, makes for cover behind the car, calls for backup (one rung more),
## and is not sent back in by the police's orders; the steady one fights on; the android does not
## answer; a passer-by is not of the force. A calm officer whose partner is knocked down answers as a
## friend (before item 656: a stranger). Last, two steady officers see a third maimed: the one on his
## watch routs, the other holds.
## Made fault --maimed-break=blind (nobody sees a partner maimed): COPSPANIC: FAIL. Ends with
## COPSPANIC: PASS or FAIL.

const Reactions := preload("res://core/reactions.gd")
const People := preload("res://core/people.gd")
const FLOOR := 340.0

var main: Node
var me: Node3D
var cops: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node_or_null("base_police")
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_stage()
	var peer := int(me.peer_id)
	me.global_position = _on(Vector3(0, 0, 8), 1.0)
	await _wait(0.5)

	# 0. the table, and the ties
	var shaky := Reactions.answer("partner_maimed", {"nerve": 0.35, "knows": "force"})
	var steady := Reactions.answer("partner_maimed", {"nerve": 0.6, "knows": "force"})
	var close := Reactions.answer("partner_maimed", {"nerve": 0.6, "knows": "workmate"})
	_say(str(shaky.get("do", "")) == "rout" and str(steady.get("do", "")) == "hold" and str(close.get("do", "")) == "rout",
		"the table: a shaky officer routs (%s), a steady one holds (%s), and routs for one he knows personally (%s)" % [shaky.get("do", "-"), steady.get("do", "-"), close.get("do", "-")])
	var mates := 0
	var odd := 0
	for b in range(2, 602):
		var k := People.force_knows(1, b, "police", 6)
		if k == "workmate":
			mates += 1
		if k != People.force_knows(b, 1, "police", 6):
			odd += 1
	_say(mates > 50 and mates < 160 and odd == 0, "personal ties among officers: %d of 600 know officer 1 (one watch in six), both ways alike (%d differ)" % [mates, odd])

	# 0b. the control: the same crime with nobody seeing it (the made fault on for this part only), so
	# what the crime alone does to wanted is known and the backup call's rung can be told from it
	var crime_rise := await _crime_only(peer)
	_say(crime_rise >= 0, "the control: the crime alone moves wanted %d rung(s), nobody routs" % crime_rise)

	# 1. in a fight at their car, the player blows one of them apart
	me.global_position = _on(Vector3(0, 0, 8), 1.0)
	await _wait(0.2)
	var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), _on(Vector3(0, 0, -10), 0.8)), "transient": true})
	await _wait(0.3)
	if car is RigidBody3D:
		car.freeze = true
	var v: Node3D = await _someone("base:officer", Vector3(0, 0, 0), {"pick": 65601, "nerve": 0.9})
	var a: Node3D = await _someone("base:officer", Vector3(-3, 0, -2), {"pick": 65602, "nerve": 0.3})
	var b: Node3D = await _someone("base:officer", Vector3(3, 0, -2), {"pick": 65603, "nerve": 0.95})
	var c: Node3D = await _someone("base:android_officer", Vector3(0, 0, -4), {"pick": 65604})
	var p: Node3D = await _someone("base:pedestrian", Vector3(-2, 0, 2), {"pick": 65605, "nerve": 0.6})
	var ties := [a.tie_with(b), a.tie_with(v), v.tie_with(b)]
	_say(not ties.has(""), "two officers always know each other: %s (before item 656: People.knows gave \"\" to every officer)" % [ties])
	_say(a.tie_with(p) == "", "a passer-by is not one of theirs (%s)" % a.tie_with(p))
	_say(c.tie_with(v) == "" and v.tie_with(c) == "", "an android is nobody's partner and has none (%s, %s)" % [c.tie_with(v), v.tie_with(c)])
	var unit := {"node": car, "target": peer, "row": {}, "crew_in": 0, "crew": [v, a, b, c], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": Time.get_ticks_msec() / 1000.0, "met": false, "roadblock": true}
	if cops != null:
		cops.raise_rungs(peer, 1, 0, "")      # (wanted already, as the control was: a unit after nobody wanted is calmed by the police's round)
		cops.units.append(unit)
	for o in [v, a, b, c]:
		o.set_meta("police_unit", true)
		o.hold_fire = true
		o.go_after(peer, 30.0)
	var called := []
	Hooks.on("officer_called_backup", func(i): called.append(i))
	var level0: int = cops.level_of(peer) if cops != null else 0
	await _wait(0.4)
	var a_from: float = _flat(a.global_position, me.global_position)
	var at: Vector3 = v.global_position + Vector3.UP * 1.0
	v.hurt(60.0, peer, {"at": at, "pulp": at})
	await _wait(0.1)
	_say(v.dead or v.legless or v.lost != "", "the partner is blown apart (dead %s, lost %s)" % [v.dead, v.lost])
	_say(a.maimed_answer == "rout" and a.angry <= 0.0 and a.scared > 0.0 and a.routed(), "the shaky one, in the fight, routs (%s, anger %.1f, fright %.1f)" % [_a(a), a.angry, a.scared])
	_say(b.maimed_answer == "hold" and b.angry > 0.0, "the steady one fights on (%s, anger %.1f)" % [_a(b), b.angry])
	_say(c.maimed_answer == "" and c.angry > 0.0, "the android does not answer (%s, anger %.1f)" % [_a(c), c.angry])
	_say(p.maimed_answer == "", "the passer-by is not told as an officer (%s)" % _a(p))
	var cover := Vector3(0, 0, -12.5)
	var haven_ok: bool = a._haven != null and Vector2((a._haven as Vector3).x - cover.x, (a._haven as Vector3).z - cover.z).length() < 0.6
	_say(cops != null and haven_ok and int(cops.stats.get("to_cover", 0)) >= 1, "the routed one makes for cover behind the car (%s)" % [str(a._haven)])
	var level1: int = cops.level_of(peer) if cops != null else 0
	var caller: Node3D = called[0].get("entity") if called.size() == 1 else null
	var target: int = int(called[0].get("by", 0)) if called.size() == 1 else 0
	_say(called.size() == 1 and caller == a and target == peer and level1 - level0 == crime_rise + 1,
		"and the routed one calls for backup about the player: %d call(s), from the shaky one %s, about player %d (want %d), wanted %d -> %d, the crime alone %d plus one rung" % [called.size(), caller == a, target, peer, level0, level1, crime_rise])
	a.go_after(peer, 5.0)
	_say(a.angry <= 0.0, "an order to go after the player does not send the routed one back in (anger %.1f)" % a.angry)
	await _wait(1.6)
	var a_to: float = _flat(a.global_position, me.global_position)
	_say(a_to > a_from + 1.5 and a.angry <= 0.0, "they run from the player: %.1f m -> %.1f m, through the police's rounds (anger %.1f)" % [a_from, a_to, a.angry])
	if cops != null:
		cops.units.erase(unit)
	for o in [a, b, c]:
		if is_instance_valid(o):
			o.calm()
	await _clear([v, a, b, c, p, car])

	# 2. a calm officer, his partner knocked down: a friend's answer, not a stranger's
	me.global_position = _on(Vector3(60, 0, 8), 1.0)
	var d: Node3D = await _someone("base:officer", Vector3(60, 0, -2), {"pick": 65611, "nerve": 0.8, "armed": true, "fighter": true})
	var e: Node3D = await _someone("base:officer", Vector3(62, 0, 0), {"pick": 65612, "nerve": 0.8})
	d.hold_fire = true
	await _wait(0.4)
	e.hurt(20.0, peer, {"floors": true})
	await _wait(0.2)
	_say(d.friend_answer != "" and d.friend_answer != "help", "a calm officer whose partner is knocked down answers as his friend (%s)" % (d.friend_answer if d.friend_answer != "" else "nothing"))
	d.calm()
	await _clear([d, e])

	# 3. a personal tie weighs more than the badge
	me.global_position = _on(Vector3(-60, 0, 8), 1.0)
	var v3: Node3D = await _someone("base:officer", Vector3(-60, 0, 0), {"pick": 65621, "nerve": 0.9})
	var w: Node3D = await _someone("base:officer", Vector3(-63, 0, -2), {"pick": 65622, "nerve": 0.6})
	var s: Node3D = await _someone("base:officer", Vector3(-57, 0, -2), {"pick": 65623, "nerve": 0.6})
	w.person = _drawn(v3.person, true)
	s.person = _drawn(v3.person, false)
	_say(w.tie_with(v3) == "workmate" and s.tie_with(v3) == "force", "one on his watch (%s), one only of the force (%s)" % [w.tie_with(v3), s.tie_with(v3)])
	for o in [w, s]:
		o.hold_fire = true
		o.go_after(peer, 30.0)
	await _wait(0.3)
	var at3: Vector3 = v3.global_position + Vector3.UP * 1.0
	v3.hurt(60.0, peer, {"at": at3, "pulp": at3})
	await _wait(0.1)
	_say(w.maimed_answer == "rout" and s.maimed_answer == "hold", "both steady: the one who knew him routs (%s), the other holds (%s)" % [_a(w), _a(s)])
	for o in [w, s]:
		o.calm()
	await _clear([v3, w, s])

	# 4. two departments: a county deputy beside a city officer who is blown apart (run 2, Codex row
	# 846: before, only the same force counted, and 18 of the 25 pairs of roles got no check at all)
	me.global_position = _on(Vector3(0, 0, 68), 1.0)
	var v4: Node3D = await _someone("base:officer", Vector3(0, 0, 60), {"pick": 65631, "nerve": 0.9})
	var d4: Node3D = await _someone("base:county_deputy", Vector3(-3, 0, 58), {"pick": 65632, "nerve": 0.35})
	_say(d4.tie_with(v4) == "force" and v4.tie_with(d4) == "force", "a deputy and a city officer share the badge (%s, %s)" % [d4.tie_with(v4), v4.tie_with(d4)])
	d4.hold_fire = true
	d4.go_after(peer, 30.0)
	await _wait(0.3)
	var at4: Vector3 = v4.global_position + Vector3.UP * 1.0
	v4.hurt(60.0, peer, {"at": at4, "pulp": at4})
	await _wait(0.1)
	_say(d4.maimed_answer == "rout" and d4.angry <= 0.0 and d4.routed(), "the shaky deputy, in the fight, routs at the city officer maimed (%s, anger %.1f)" % [_a(d4), d4.angry])
	d4.calm()
	await _clear([v4, d4])
	print("COPSPANIC: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


## The control for the backup call (run 2, Codex row 846): the same car, the same crew of a victim and a
## shaky officer in the fight, the same blow, but nobody sees a partner maimed (Reactions.break_maimed on
## for this part only). Returns how many rungs the crime alone raised wanted, -1 when the control did
## not hold (somebody routed or called); the player's heat is then wiped for the real part.
func _crime_only(peer: int) -> int:
	if cops == null:
		return -1
	me.global_position = _on(Vector3(0, 0, -52), 1.0)
	var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), _on(Vector3(0, 0, -70), 0.8)), "transient": true})
	await _wait(0.3)
	if car is RigidBody3D:
		car.freeze = true
	var v: Node3D = await _someone("base:officer", Vector3(0, 0, -60), {"pick": 65601, "nerve": 0.9})
	var a: Node3D = await _someone("base:officer", Vector3(-3, 0, -62), {"pick": 65602, "nerve": 0.3})
	var unit := {"node": car, "target": peer, "row": {}, "crew_in": 0, "crew": [v, a], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": Time.get_ticks_msec() / 1000.0, "met": false, "roadblock": true}
	cops.raise_rungs(peer, 1, 0, "")
	cops.units.append(unit)
	for o in [v, a]:
		o.set_meta("police_unit", true)
		o.hold_fire = true
		o.go_after(peer, 30.0)
	var calls := [0]
	var count := func(_i): calls[0] += 1
	Hooks.on("officer_called_backup", count)
	var was := Reactions.break_maimed
	Reactions.break_maimed = true
	var before: int = cops.level_of(peer)
	await _wait(0.4)
	var at: Vector3 = v.global_position + Vector3.UP * 1.0
	v.hurt(60.0, peer, {"at": at, "pulp": at})
	await _wait(0.1)
	var rise: int = cops.level_of(peer) - before
	Reactions.break_maimed = was
	var held: bool = a.maimed_answer == "" and calls[0] == 0
	cops.units.erase(unit)
	if is_instance_valid(a):
		a.calm()
	await _clear([v, a, car])
	cops._forget(peer)
	await _wait(0.2)
	return rise if held else -1


## An officer's number tied to `of` personally (`mate`) or not, and no resident's tie either.
func _drawn(of: int, mate: bool) -> int:
	for n in range(of + 1, of + 4000):
		if People.knows(of, n) == "" and (People.force_knows(of, n, "police", 6) == "workmate") == mate:
			return n
	return of


func _a(o: Node3D) -> String:
	return o.maimed_answer if o.maimed_answer != "" else "nothing"


func _flat(x: Vector3, y: Vector3) -> float:
	return Vector2(x.x - y.x, x.z - y.z).length()


func _stage() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = Vector3(0, FLOOR - 0.5, 0)


func _someone(kind: String, at: Vector3, more: Dictionary) -> Node3D:
	var where := _on(at, 0.95)
	var data := {"id": kind, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	if more.has("nerve"):
		who.nerve = float(more["nerve"])      # (exactly: no manner's or kept thought's push)
		who.kept = Vector2.ZERO
	return who


func _clear(list: Array) -> void:
	for o in list:
		if is_instance_valid(o):
			o.queue_free()
	await _wait(0.2)


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("COPSPANIC %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
