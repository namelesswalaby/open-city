extends Node
## Development tool: the police and guns (item 250; walaby, 2026-12-07 22:19, answering his
## questions: "Yes, one star"; "Only if armed at 2"; "Yes, up close").
##     -- --host --policeguns [--policeguns-guest] [--port=N]   the host (with --policeguns-guest: waits for one first)
##     -- --policeguns                              the guest
## A  A pistol shot into the air: with no police near, no heat; with an officer 25 m off, one star
##    (crimes/gunfire.json, "police_within" 40); with one 60 m off, none; a swing of the fists with
##    one 6 m off, none (a gun, not a fist); a shot at three stars leaves the heat where it was
##    ("least": one star, not one more).
## B  Two officers out of a car 14 m off, the player at two stars: bare-handed, they hold their fire
##    (and fire no shot in 3 s); a pistol drawn, they may fire and do; at three stars, bare-handed
##    again, they may fire ("shoot_level" 3, "shoot_armed_level" 2). The arrest is held off for the
##    run (a copy of the response with "arrest_time" 999), so the player stays to be checked.
## C  The host's player in a sedan's passenger seat, a shotgun at the door: from 2 m it goes through
##    and hurts; from 25 m it is stopped (core/combat.gd _through_door, pellets counted together).
## G  (with a guest; first) the guest fires a pistol into the air with nobody near: the host gives it no
##    heat; then with an officer the host stands 20 m from it: the host gives it a star, and the
##    guest's own screen shows it (its shared wanted level).
## Breaks: --policeguns-break=deaf (A and G FAIL), =armed (B FAIL), =pellets (C FAIL).
## Ends with POLICEGUNS: PASS or FAIL (n); the guest with POLICEGUNS guest: PASS or FAIL (n).

var main: Node
var combat: Node
var cops: Node
var me: Node3D
var failed := 0
var guest := false
var crimes: Array = []
var guest_shots := 0
var level_at_crime := {}         # peer: the level the host gave them the moment a crime was put on them (G: the guest leaves once it sees its star, and _forget takes its heat with it)


func run(m: Node) -> void:
	main = m
	combat = m.combat
	guest = not OS.get_cmdline_user_args().has("--host")
	if not guest:
		for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node_or_null("base_police")
	if guest:
		await _guest()
		return
	_say(cops != null and cops.has_method("may_shoot"), "the police script is running, with the armed rule")
	if cops == null or not cops.has_method("may_shoot"):
		_end()
		return
	Hooks.on("crime_committed", func(info):
		crimes.append(str(info.get("crime", {}).get("name", "?")))
		level_at_crime[int(info.get("by", 0))] = cops.level_of(int(info.get("by", 0))))
	Hooks.on("weapon_fired", func(info): if int(info.get("by", 0)) > 1: guest_shots += 1)
	await _wait(1.0)
	if OS.get_cmdline_user_args().has("--policeguns-guest"):
		await _part_g()                  # first, while no other officer stands anywhere
	await _part_a()
	await _part_b()
	await _part_c()
	_end()


func _clear() -> void:
	cops.heat.erase(1)
	cops._last_crime.erase(1)
	for key in cops._crime_at.keys():
		if str(key).begins_with("1:"):
			cops._crime_at.erase(key)
	crimes.clear()


## Where an officer stands at `at`: their feet on the ground. A person's origin is their middle
## (core/npc.gd), so one put at main.ground() stood half in the floor and the physics threw them out
## of it, faster than a walk, which knocks a person down for 4 s (core/npc.gd), and a knocked officer
## hears nothing: now and then A's shot at three stars, 2.9 s after the officer was moved, made no
## crime (item 389; the same fault as the police yard's guard, item 387).
func _stand(at: Vector3) -> Vector3:
	return main.ground(at) + Vector3.UP * (float(Mods.defs.get("base:officer", {}).get("height", 1.7)) * 0.5 + 0.1)


## Where the officer is, for a check's line, so that a FAIL says whether they had been thrown off.
func _where(o: Node3D, from: Vector3) -> String:
	if not is_instance_valid(o):
		return "the officer gone"
	return "the officer %.1f m off, %.1f m above, dead %s, knocked %.1f" % [o.global_position.distance_to(from), o.global_position.y - from.y, o.dead, o.knocked]


func _officer(at: Vector3, chase := false) -> Node3D:
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), _stand(at)), "transient": true, "path": [main.ground(at)]})
	if o != null:
		o.set_meta("police_unit", true)
		o.hold_fire = true
		if chase:
			o.go_after(1, 30.0)
	return o


func _shot_up(peer: int = 1, weapon := "base:pistol") -> void:
	var from := me.global_position + Vector3.UP * 1.4
	combat.shoot(weapon, from, from + Vector3(0.3, 10, 0.2), peer, [me.get_rid()])
	await _wait(0.3)


func _part_a() -> void:
	var home: Vector3 = me.global_position
	_clear()
	await _shot_up()
	_say(float(cops.heat.get(1, 0.0)) == 0.0 and not crimes.has("Gunfire"), "A a shot into the air with no police near: no heat (%s, crimes %s)" % [cops.heat.get(1, 0.0), crimes])
	var o := _officer(home + Vector3(25, 0, 0))
	await _wait(0.8)
	_clear()
	await _shot_up()
	_say(cops.level_of(1) == 1 and crimes.has("Gunfire"), "A the same shot with an officer 25 m off: one star (level %d, heat %s, crimes %s; %s)" % [cops.level_of(1), cops.heat.get(1, 0.0), crimes, cops.stats.get("last_unseen", "")])
	o.global_position = _stand(home + Vector3(60, 0, 0))
	await _wait(0.5)
	_clear()
	await _wait(1.2)                    # (past the crime's cooldown)
	await _shot_up()
	_say(not crimes.has("Gunfire"), "A with the officer 60 m off: no star (heat %s, crimes %s)" % [cops.heat.get(1, 0.0), crimes])
	o.global_position = _stand(home + Vector3(6, 0, 0))
	await _wait(0.5)
	_clear()
	await _wait(1.2)
	await _shot_up(1, "base:fists")
	_say(not crimes.has("Gunfire"), "A a swing of the fists with the officer 6 m off: no star (crimes %s)" % [crimes])
	_clear()
	cops.heat[1] = 6.5                  # three stars
	cops._last_crime[1] = cops._now()
	await _wait(1.2)
	var was := float(cops.heat.get(1, 0.0))
	await _shot_up()
	_say(cops.level_of(1) == 3 and crimes.has("Gunfire") and float(cops.heat.get(1, 0.0)) <= was + 0.01, "A a shot at three stars: still three, heat %.2f to %.2f (one star at least, not one more; crimes %s; %s)" % [was, float(cops.heat.get(1, 0.0)), crimes, _where(o, me.global_position)])
	o.queue_free()
	_clear()
	await _wait(0.5)


func _part_b() -> void:
	var home: Vector3 = me.global_position
	var saved_time = cops.response["arrest_time"]
	cops.response["arrest_time"] = 999.0
	me.weapon = ""
	me.set_hands(false)
	_clear()
	cops.heat[1] = 2.5                  # two stars
	cops._last_crime[1] = cops._now()
	var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), main.ground(home + Vector3(0, 0, 14)) + Vector3.UP * 0.6), "transient": true})
	await _wait(1.0)
	if car == null:
		_say(false, "B a police car was made")
		return
	var u := {"node": car, "target": 1, "row": cops.row_of(2), "crew_in": 2, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": true}
	cops.units.append(u)
	cops._dismount(main, u)
	var health0: float = combat.health_of(1)
	await _wait(3.0)
	var held := _crew_holding(u)
	var shots := _crew_shots(u)
	_say(cops.level_of(1) == 2 and not cops.may_shoot(1) and held == u["crew"].size() and u["crew"].size() > 0 and shots == 0,
		"B two stars, bare hands: %d of %d officers hold their fire, %d shots (may shoot %s)" % [held, u["crew"].size(), shots, cops.may_shoot(1)])
	me.weapon = "base:pistol"
	me.set_hands(true)
	var waited := 0.0
	while _crew_shots(u) == 0 and waited < 8.0:
		await _wait(0.25)
		waited += 0.25
	_say(cops.may_shoot(1) and _crew_holding(u) == 0 and _crew_shots(u) > 0, "B two stars, a pistol drawn: may shoot %s, %d hold fire, %d shots in %.1f s (health %.0f to %.0f)" % [cops.may_shoot(1), _crew_holding(u), _crew_shots(u), waited, health0, combat.health_of(1)])
	me.weapon = ""
	me.set_hands(false)
	await _wait(2.0)
	var calm := _crew_holding(u)
	cops.heat[1] = 6.5                  # three stars
	await _wait(1.2)
	_say(calm == u["crew"].size() and cops.may_shoot(1) and _crew_holding(u) == 0, "B the weapon put away at two stars: %d hold fire again; at three stars, bare hands: may shoot %s, %d hold fire" % [calm, cops.may_shoot(1), _crew_holding(u)])
	for o in u["crew"]:
		if is_instance_valid(o):
			o.queue_free()
	cops.units.erase(u)
	car.queue_free()
	cops.response["arrest_time"] = saved_time
	_clear()
	combat.heal(1)
	await _wait(0.8)


func _crew_holding(u: Dictionary) -> int:
	var n := 0
	for o in u["crew"]:
		if is_instance_valid(o) and o.hold_fire:
			n += 1
	return n


func _crew_shots(u: Dictionary) -> int:
	var n := 0
	for o in u["crew"]:
		if is_instance_valid(o):
			n += int(o.shots)
	return n


func _part_c() -> void:
	var spot: Vector3 = me.global_position
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(spot + Vector3(-30, 0, -30)) + Vector3.UP * 0.6), "transient": true})
	await _wait(1.5)
	car.freeze = true
	me.velocity = Vector3.ZERO
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._ride()
	await _wait(0.5)
	combat.heal(1)
	await _wait(0.2)
	if not (me.in_car and car.riders.size() > 0 and car.riders[0] == 1):
		_say(false, "C the stage: the host's player sits in a sedan's passenger seat (in a car %s, riders %s)" % [me.in_car, car.riders])
		return
	var seat: Vector3 = car.seats[0]
	var out_side: Vector3 = car.global_basis.x * signf(seat.x)
	var chest: Vector3 = car.to_global(seat + Vector3(0, 0.4, 0))
	var took := {}
	for far in [2.0, 25.0]:
		combat.heal(1)
		await _frames(2)
		var before: float = combat.health_of(1)
		var st: Dictionary = combat.door_stats.duplicate()
		combat.shoot("base:shotgun", chest + out_side * far, chest, 0, [], 0.0, 1.0, 12345)
		await _frames(3)
		took[far] = before - combat.health_of(1)
		print("POLICEGUNS C a shotgun at the passenger's door from %.0f m: %.0f health; stopped %d, through %d (pooled %d)" % [far, took[far],
			int(combat.door_stats["stopped"]) - int(st["stopped"]), int(combat.door_stats["through"]) - int(st["through"]), int(combat.door_stats.get("pooled", 0)) - int(st.get("pooled", 0))])
		if far == 25.0:
			_say(int(combat.door_stats["stopped"]) - int(st["stopped"]) >= 1, "C the 25 m blast reached the door (%d pellets stopped there)" % (int(combat.door_stats["stopped"]) - int(st["stopped"])))
	_say(float(took[2.0]) >= 15.0, "C up close (2 m) a shotgun goes through the door and hurts the passenger: %.0f" % took[2.0])
	_say(float(took[25.0]) == 0.0, "C from 25 m the door stops the few pellets on the line: %.0f" % took[25.0])
	combat.heal(1)
	me._use()
	await _wait(0.8)
	car.queue_free()
	await _wait(0.3)


func _part_g() -> void:
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	var them: Node3D = null
	for p in main.players.get_children():
		if p != me:
			them = p
	if them == null:
		_say(false, "G a guest joined")
		return
	var id := int(str(them.name))
	waited = 0.0
	while guest_shots < 1 and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	_say(guest_shots >= 1 and float(cops.heat.get(id, 0.0)) == 0.0, "G the guest's shot with no police near: no heat (%d shots, heat %s)" % [guest_shots, cops.heat.get(id, 0.0)])
	var spot: Vector3 = them.global_position      # (the guest may be gone by the line below: it leaves once it sees its star)
	var o := _officer(spot + Vector3(20, 0, 0))
	waited = 0.0
	while guest_shots < 2 and waited < 30.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	var got := maxi(cops.level_of(id), int(level_at_crime.get(id, 0)))
	_say(got == 1, "G the guest's shot with an officer 20 m off: one star on the host (level %d, %s; %s)" % [got, cops.stats.get("last_unseen", ""), _where(o, spot)])
	waited = 0.0                        # (the guest checks its own screen, then leaves)
	while main.players.get_child_count() > 1 and waited < 30.0:
		await _wait(0.5)
		waited += 0.5
	if is_instance_valid(o):
		o.queue_free()
	for u in cops.units.duplicate():      # (the unit sent for the guest's star would hear part A's shots)
		for c in u["crew"]:
			if is_instance_valid(c):
				c.queue_free()
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		cops.units.erase(u)
	cops.heat.erase(id)
	await _wait(1.0)


## The guest: a shot into the air at once, another once somebody is standing near it, and its own
## wanted line then reads one star.
func _guest() -> void:
	await _wait(4.0)
	var up := me.global_position + Vector3(0.3, 12, 0.2)
	combat.pull_trigger("base:pistol", up)
	var waited := 0.0
	var near := false
	while not near and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
		for b in get_tree().get_nodes_in_group("npcs"):
			if is_instance_valid(b) and b.global_position.distance_to(me.global_position) < 30.0:
				near = true
	await _wait(1.5)
	_say(near and cops != null and cops._own_level == 0, "G guest: an officer stands near; no star yet (level %d)" % (cops._own_level if cops != null else -1))
	combat.pull_trigger("base:pistol", me.global_position + Vector3(0.3, 12, 0.2))
	waited = 0.0
	while cops != null and cops._own_level < 1 and waited < 8.0:
		await _wait(0.25)
		waited += 0.25
	_say(cops != null and cops._own_level == 1, "G guest: after its shot by the officer its own wanted line shows one star (level %d, %.1f s)" % [cops._own_level if cops != null else -1, waited])
	print("POLICEGUNS guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _say(ok: bool, what: String) -> void:
	print("POLICEGUNS %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("POLICEGUNS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()
