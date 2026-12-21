extends Node
## Development tool: robots, a kind of person; driverless vehicles; android police (item 321;
## core/robot.gd, mods/base/people/robots.json, mods/base/npcs/robot.json and android_officer.json).
##     -- --host --robots [--port=N]
## On a floor of its own high over the map, beside the host's player:
##   1. a robot and a person each take the same four pistol rounds in the left forearm: the robot
##      loses the forearm, throws a spark for each, does not bleed (no bleeding, no blood spilt under
##      it), feels no pain, is not downed or knocked down, keeps no mood, and its severed forearm
##      twitches; the person bleeds or hurts.
##   2. its core: 20 to the torso takes 40 (core_scale 2); 50 to the torso of another stops it.
##   3. a malfunction: hacked "glitch" it stands in the pose "glitch"; hacked "attack" it goes
##      berserk and hits the person beside it; at a quarter of its health with "chance" 1 a hit
##      starts one by itself; a kind's own malfunction row is folded in.
##   4. a driverless bus (the town line's own data, as buses.gd sends it) drives with nobody at the
##      wheel, beside a bus with its driver drawn.
##   5. the police: each rung of the ladder put out by the police script's own _dismount; androids
##      only on the top rung, and they are robots.
## Breaks: --robots-break=bleed (a robot is a person) must FAIL.
## Ends with ROBOTS: PASS or FAIL.
##     -- --host --robots=guest   with   -- --join=127.0.0.1 --robots=guest   beside it
## A guest sees the same: a robot the host shoots shows its sparks and its lost forearm and leaves
## no blood; a driverless bus shows nobody at the wheel and a driven one its driver. --robots-break=
## unshared (sparks not sent) must FAIL. The guest ends ROBOTS guest: PASS or FAIL.

const FLOOR := 330.0
const Robot := preload("res://core/robot.gd")
const People := preload("res://core/people.gd")

var main: Node
var me: Node3D
var failed := 0
var spawned: Array = []


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		if multiplayer.is_server():
			await _host_of_guest()
		else:
			await _guest()
		return
	for rule in ["base:traffic", "base:pedestrians", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_stage()
	me.global_position = Vector3(0, FLOOR + 1.0, 30)
	me.velocity = Vector3.ZERO
	await _wait(0.5)

	# 1. the same rounds, a robot and a person
	var bot: Node3D = await _someone("base:robot", Vector3(-4, 0, 0))
	var man: Node3D = await _someone("base:pedestrian", Vector3(4, 0, 0))
	_say(bot.robot.size() > 0 and man.robot.is_empty(), "1 the robot kind is a robot (%d settings) and the person is not" % bot.robot.size())
	await _wait(3.0)                 # (long enough for a look at their mood)
	var h0: float = bot.health
	var landed := 0
	for i in 4:
		landed += 1 if _shoot(bot, "forearm_l" if Array(str(bot.lost).split(",", false)).is_empty() else "upper_arm_l", 25.0) else 0
		_shoot(man, "forearm_l" if Array(str(man.lost).split(",", false)).is_empty() else "upper_arm_l", 25.0)
		await _wait(0.3)
	await _wait(1.5)
	var pools := _blood_near(bot.global_position, 2.5)
	_say(Array(str(bot.lost).split(",", false)).has("forearm_l"), "1 the robot's forearm came off (lost '%s')" % bot.lost)
	_say(landed == 4 and int(bot.sparks) >= landed, "1 the robot threw a spark for each round (%d sparks, %d rounds)" % [bot.sparks, landed])
	_say(float(bot.bleed) == 0.0 and float(bot.cut) == 0.0 and float(bot.body.get("bleed", 0.0)) == 0.0 and pools == 0,
		"1 the robot does not bleed (bleed %.1f, cut %.1f, wounds %.1f, blood under it %d)" % [bot.bleed, bot.cut, float(bot.body.get("bleed", 0.0)), pools])
	_say(float(bot.body.get("pain", 0.0)) == 0.0 and not bot.downed and float(bot.knocked) <= 0.0 and not bot.dead and bot.health < h0,
		"1 no pain, not downed, on its feet, alive (pain %.0f, downed %s, knocked %.1f, health %.0f of %.0f)" % [float(bot.body.get("pain", 0.0)), bot.downed, bot.knocked, bot.health, h0])
	_say(not bot.mood_on and int(bot.felt) == 0 and float(bot.mood) == 0.0, "1 no mood (kept %s, thoughts felt %d, mood %.0f)" % [bot.mood_on, bot.felt, bot.mood])
	var twitches := 0
	for piece in get_tree().get_nodes_in_group("debris"):
		if piece is Node3D and (piece as Node3D).global_position.distance_to(bot.global_position) < 15.0:
			twitches = maxi(twitches, int(piece.get_meta("twitches", 0)))
	_say(twitches >= 3, "1 its severed forearm twitches (%d kicks)" % twitches)
	_say(float(man.bleed) > 0.0 or float(man.body.get("pain", 0.0)) > 0.0 or man.downed or man.dead,
		"1 the person took the same and bleeds or hurts (bleed %.1f, pain %.0f, downed %s)" % [man.bleed, float(man.body.get("pain", 0.0)), man.downed])
	await _clear([bot, man])

	# 2. the core
	var a: Node3D = await _someone("base:robot", Vector3(-4, 0, 0))
	var b: Node3D = await _someone("base:robot", Vector3(4, 0, 0))
	var ha: float = a.health
	_shoot(a, "torso", 20.0)
	_shoot(b, "torso", 50.0)
	await _wait(0.5)
	_say(absf((ha - a.health) - 40.0) < 0.6 and not a.dead, "2 20 to the core took %.1f (twice), still going" % (ha - a.health))
	_say(b.dead, "2 50 to the core stopped it (dead %s, health %.0f)" % [b.dead, b.health])
	await _clear([a, b])

	# 3. malfunctions
	var r: Node3D = await _someone("base:robot", Vector3(-1.5, 0, 0))
	var near: Node3D = await _someone("base:pedestrian", Vector3(1.5, 0, 0))
	var g := Robot.hack(r, "glitch")
	await _wait(0.3)
	_say(g and r.malfunction == "glitch" and r.breaking == "sulk" and r.pose == "glitch", "3 hacked: glitch (%s, break %s, pose %s)" % [r.malfunction, r.breaking, r.pose])
	var nh: float = near.health
	Robot.hack(r, "attack")
	var t := 0.0
	while t < 10.0 and near.health >= nh:
		await _wait(0.25)
		t += 0.25
	_say(r.breaking == "berserk" and near.health < nh, "3 hacked: attack, berserk, hit the person beside it after %.1f s (health %.0f to %.0f)" % [t, nh, near.health])
	r.end_break()
	r.robot["chance"] = 1.0
	r.health = r.full_health * 0.25
	var before: int = r.malfunctions
	_shoot(r, "upper_arm_r", 5.0)
	await _wait(0.2)
	_say(r.malfunctions > before and r.malfunction != "", "3 a hit at a quarter of its health started one by itself (%s)" % r.malfunction)
	var own := Robot.of({"robot": {"malfunctions": {"spin": {"do": "run_off", "secs": 3}}}})
	_say(own.get("malfunctions", {}).has("spin") and own["malfunctions"].has("glitch"), "3 a kind's own malfunction is added to the base's (%s)" % str(own.get("malfunctions", {}).keys()))
	await _clear([r, near])

	# 4. a driverless bus beside a driven one
	var all_lines: Dictionary = Mods.data("buses")
	var line: Dictionary = all_lines.get("base:town_line", all_lines.values()[0] if not all_lines.is_empty() else {})
	var free_bus: Node3D = _bus(Vector3(-10, 0, -20), bool(line.get("driverless", false)))
	var driven: Node3D = _bus(Vector3(10, 0, -20), false)
	await _wait(1.0)
	var z0: float = free_bus.global_position.z
	for i in 60:
		for v in [free_bus, driven]:
			v.in_throttle = 0.6
			v.in_steer = 0.0
			v.in_brake = 0.0
		await get_tree().physics_frame
	await _wait(1.0)
	_say(bool(line.get("driverless", false)), "4 the town line's data says driverless")
	_say(free_bus.driverless and free_bus.autopilot and not is_instance_valid(free_bus._driver) and absf(free_bus.global_position.z - z0) > 1.0,
		"4 the driverless bus drives with nobody at the wheel (moved %.1f m, driver shown %s)" % [absf(free_bus.global_position.z - z0), is_instance_valid(free_bus._driver)])
	_say(is_instance_valid(driven._driver), "4 the driven bus has its driver drawn")
	var out_n := int(Hooks.counts.get("driver_put_out", 0))
	var put: Node = free_bus.put_out_driver(0)
	_say(put == null and int(Hooks.counts.get("driver_put_out", 0)) == out_n, "4 hijacking the driverless bus puts nobody out of it (put out %s)" % [put])
	for v in [free_bus, driven]:
		v.queue_free()
	await _wait(0.3)

	# 5. android police: the military's mixed crew (rung 6, its row's "androids" share) and the top rung's squads
	# (rung 7, the Stewardship: no vehicle, so no crew to put out: a squad's android is spawned as its row names it).
	# Never a standard android below the military (item 479: the ladder went from five rungs to seven).
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops == null:
		_say(false, "5 the police script is there")
	else:
		var ladder: Array = cops.response["ladder"]
		var seen: Array = []
		for lv in range(1, ladder.size() + 1):
			var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), Vector3(0, FLOOR + 1.0, -40)), "transient": true})
			await _wait(0.3)
			var row: Dictionary = cops.row_of(lv)
			if row.has("squad"):
				# A squad has no truck to dismount from: its android is put on the ground as the row names it.
				var sq: Node = main.spawn_entity({"id": str(row["npc"]), "xform": Transform3D(Basis(), Vector3(0, FLOOR + 1.0, -30)), "transient": true})
				await _wait(0.3)
				_say(sq != null and lv == ladder.size() and not sq.robot.is_empty(), "5 the top rung (%d) puts out %s, a robot" % [lv, str(row["npc"])])
				seen.append("%d:squad" % lv)
				if sq != null:
					sq.queue_free()
				car.queue_free()
				await _wait(0.2)
				continue
			var u := {"node": car, "target": 1, "row": row, "crew_in": 4, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": true}
			cops._dismount(main, u)
			var androids := 0
			var robots := 0
			for o in u["crew"]:
				if str(o.def_id) == "base:android_officer":
					androids += 1
					robots += 1 if not o.robot.is_empty() else 0
			seen.append("%d:%d/%d" % [lv, androids, u["crew"].size()])
			if row.has("androids"):
				# The military: its row's share of the crew are androids, and every one of them a robot.
				_say(lv >= 6 and androids >= 1 and robots == androids, "5 rung %d (%s) puts out %d androids of %d, all robots" % [lv, str(row.get("name", "")), androids, u["crew"].size()])
			elif androids > 0:
				_say(false, "5 rung %d puts out androids (%d)" % [lv, androids])
			for o in u["crew"]:
				o.queue_free()
			car.queue_free()
			await _wait(0.2)
		print("ROBOTS the ladder, rung:androids/crew: %s" % " ".join(seen))
	print("ROBOTS: %s" % ("PASS" if failed == 0 else "FAIL"))
	main.quit_quietly()


func _bus(at: Vector3, free: bool) -> Node3D:
	var v: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), Vector3(at.x, FLOOR + 1.5, at.z)), "transient": true, "driverless": free})
	v.autopilot = true
	spawned.append(v)
	return v


func _shoot(who: Node3D, part: String, amount: float) -> bool:
	if not is_instance_valid(who) or who.figure == null or not who.figure.parts.has(part):
		return false
	var mi = who.figure.parts[part]
	var at: Vector3 = mi.global_transform * mi.mesh.get_aabb().get_center() if mi is MeshInstance3D and mi.mesh != null else mi.global_position
	main.combat.damage(who, amount, 0, {"weapon": "base:pistol", "at": at, "dir": Vector3.FORWARD})
	return true


func _blood_near(at: Vector3, within: float) -> int:
	var blood: Node = main.get("blood")
	return blood.count_near(at, within) if blood != null else 0


func _someone(kind: String, at: Vector3) -> Node3D:
	var where := Vector3(at.x, FLOOR + 0.95, at.z)
	var who: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), where), "path": [where], "transient": true, "armed": false})
	await _wait(0.2)
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.3)


func _stage() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)


func _say(ok: bool, what: String) -> void:
	print("ROBOTS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# --- =guest -------------------------------------------------------------------------------------

func _host_of_guest() -> void:
	for rule in ["base:traffic", "base:pedestrians", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var waited := 0.0
	var guest: Node3D = null
	while guest == null and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
		for p in main.players.get_children():
			if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		print("ROBOTS: FAIL")
		main.quit_quietly()
		return
	await _wait(3.0)
	_stage()
	me.global_position = Vector3(20, FLOOR + 1.0, 20)
	me.velocity = Vector3.ZERO
	guest.teleport.rpc_id(int(guest.peer_id), Vector3(0, FLOOR + 1.0, 15))
	await _wait(3.0)
	var bot: Node3D = await _someone("base:robot", Vector3(0, 0, 0))
	_bus(Vector3(-12, 0, -15), true)
	_bus(Vector3(12, 0, -15), false)
	await _wait(4.0)                 # (the guest finds them)
	for i in 4:
		_shoot(bot, "forearm_l" if str(bot.lost) == "" else "upper_arm_l", 25.0)
		await _wait(0.4)
	print("ROBOTS host: sparks %d, lost '%s', blood under it %d" % [bot.sparks, bot.lost, _blood_near(bot.global_position, 2.5)])
	await _wait(30.0)                # (the guest judges, and quits first)
	print("ROBOTS: %s" % ("PASS" if failed == 0 else "FAIL"))
	main.quit_quietly()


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
	var sparks := 0
	var lost := ""
	var blood := 0
	var robot_seen := false
	var free_ok := false
	var driven_ok := false
	var t := 0.0
	var done_at := -1.0
	while t < 40.0:
		await _wait(0.25)
		t += 0.25
		for n in get_tree().get_nodes_in_group("npcs"):
			if is_instance_valid(n) and n.global_position.y > FLOOR - 5.0 and not n.robot.is_empty():
				robot_seen = true
				sparks = maxi(sparks, int(n.sparks))
				if str(n.lost) != "":
					lost = str(n.lost)
				blood = maxi(blood, _blood_near(n.global_position, 2.5))
		for v in get_tree().get_nodes_in_group("vehicles"):
			if not is_instance_valid(v) or v.global_position.y < FLOOR - 5.0 or v.get("driverless") == null:
				continue
			if v.driverless and v.autopilot and not is_instance_valid(v._driver):
				free_ok = true
			elif not v.driverless and v.autopilot and is_instance_valid(v._driver):
				driven_ok = true
		if sparks >= 4 and lost != "" and free_ok and driven_ok:
			if done_at < 0.0:
				done_at = t
			elif t - done_at > 2.0:      # (a moment more for any blood to be shared)
				break
	_guest_say(robot_seen, "a robot is seen, a robot on this machine too")
	_guest_say(sparks >= 4, "its sparks are seen (%d)" % sparks)
	_guest_say(lost.contains("forearm_l"), "its forearm is seen gone ('%s')" % lost)
	_guest_say(blood == 0, "no blood is seen under it (%d)" % blood)
	_guest_say(free_ok, "the driverless bus shows nobody at the wheel")
	_guest_say(driven_ok, "the driven bus shows its driver")
	print("ROBOTS guest: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit()


func _guest_say(ok: bool, what: String) -> void:
	print("ROBOTS guest %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
