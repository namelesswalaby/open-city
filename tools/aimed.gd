extends Node
## Development tool: a gun aimed at somebody is answered (docs/people.md Job 1; core/reactions.gd,
## core/npc.gd _aimed_poll and aimed_at; mods/base/people/reactions.json "aimed_at", poses.json).
##     -- --host --aimed [--port=N]
## On a floor of its own high over the map, the host's player stands with a pistol in hand, combat
## on, and five people of set nerve, temper and arms stand round it 8 m off. First the gun is held
## pointed at nobody, then at a sixth person behind a wall: nobody may answer. Then it is turned on
## each of the five in turn and each must give their row's answer: the timid put their hands up (and
## keep them up while the aim stays), the middling flee, the bold and hot have a word, the bold and
## calm back off, the armed and hot draw. The aim taken off the timid one, the hands stay up for the
## row's seconds, then come down and they run.
## Breaks: --aimed-break=blind (nobody is told) and --aimed-break=first (the first row always wins)
## must FAIL. Ends with AIMED: PASS or FAIL.
##     -- --host --aimed=guest   with   -- --join=127.0.0.1 --aimed=guest   beside it
## The host aims at a timid person with the guest standing by; the guest must see that person's
## shared pose turn hands_up, and its figure's arms go up within a second of it, then come down.
## Ends (host) AIMED_GUEST: PASS or FAIL and (guest) AIMED guest: PASS or FAIL.

const FLOOR := 300.0
const KIND := "base:pedestrian"
const AWAY := 8.0

var main: Node
var me: Node3D
var failed := 0


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		if multiplayer.is_server():
			await _host_of_guest()
		else:
			await _guest()
		return
	_quiet_world()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_stage()
	await _wait(0.5)
	_arm()
	_stand(0.0)
	await _wait(0.3)
	var people := {
		"hands_up": await _someone(-60.0, {"fighter": false, "nerve": 0.2, "temper": 0.3}),
		"flee": await _someone(-20.0, {"fighter": false, "nerve": 0.6, "temper": 0.3}),
		"word": await _someone(20.0, {"fighter": false, "nerve": 0.9, "temper": 0.8}),
		"back_off": await _someone(60.0, {"fighter": false, "nerve": 0.9, "temper": 0.2}),
		"draw": await _someone(180.0, {"fighter": true, "nerve": 0.9, "temper": 0.8}),
	}
	people["draw"].carries = "base:pistol"
	var walled: Node3D = await _someone(100.0, {"fighter": false, "nerve": 0.2, "temper": 0.3})
	var wall := _box(Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(100.0)) * 4.0, Vector3(3, 4, 0.4), 100.0)
	await _wait(0.6)
	var reacted: Array = []
	Hooks.on("person_reacted", func(i): reacted.append([str(i.get("event", "")), str(i.get("do", ""))]))

	# 1. a gun in hand, pointed at nobody
	_stand(140.0)
	await _wait(2.0)
	_say(_answered(people.values() + [walled]) == 0 and reacted.is_empty(), "a gun in hand pointed at nobody for 2 s: %d answered (none allowed)" % _answered(people.values() + [walled]))
	# 2. pointed at somebody behind a wall
	_stand(100.0)
	await _wait(2.0)
	_say(walled.aimed_answer == "" and walled.hands_up <= 0.0, "aimed at somebody behind a wall for 2 s: %s (nothing allowed)" % _a(walled))
	wall.queue_free()

	# 3. each of the five in turn
	var timid: Node3D = people["hands_up"]
	_stand(-60.0)
	await _until(func(): return timid.aimed_answer != "", 2.0)
	var first_secs: float = timid.hands_up
	await _wait(2.0)
	_say(timid.aimed_answer == "hands_up" and timid.pose == "hands_up" and timid.hands_up >= first_secs - 0.01 and timid.hands_up > 0.0, "nerve 0.2: hands up (%s, pose '%s', %.1f s left after 2 s more of the aim, %.1f s at first)" % [_a(timid), timid.pose, timid.hands_up, first_secs])
	if timid.figure != null:
		for i in 20:
			timid.figure.animate(0.05)          # (a headless machine draws no limbs: the check moves them)
		_say(timid.figure.pose == "hands_up" and timid.figure.pose_reached("upper_arm_l") > 0.7, "...and its figure takes the pose (figure pose '%s', arm %.2f of the way)" % [timid.figure.pose, timid.figure.pose_reached("upper_arm_l")])
	for want in ["flee", "word", "back_off"]:
		var who: Node3D = people[want]
		var yaw := {"flee": -20.0, "word": 20.0, "back_off": 60.0}[want] as float
		_stand(yaw)
		await _until(func(): return who.aimed_answer != "", 2.5)
		await _wait(0.2)
		var how := ""
		match want:
			"flee":
				how = "scared %.1f s, a call in %.1f s" % [who.scared, who._call_in]
				_say(who.aimed_answer == "flee" and who.scared > 0.0 and who._call_in > 0.0, "nerve 0.6: flees and calls (%s, %s)" % [_a(who), how])
			"word":
				_say(who.aimed_answer == "word" and who.watching > 0.0 and who.scared <= 0.0, "nerve 0.9, temper 0.8, unarmed: a word (%s, watching %.1f s)" % [_a(who), who.watching])
			"back_off":
				_say(who.aimed_answer == "back_off" and who.scared > 0.0, "nerve 0.9, temper 0.2: backs off (%s, %.1f s)" % [_a(who), who.scared])
	# the aim has been off the timid one since; their hands stay up a while, then down, and they run
	_say(timid.pose == "hands_up" and timid.hands_up > 0.0, "the aim off the timid one: the hands stay up for now (%.1f s left)" % timid.hands_up)
	await _until(func(): return timid.hands_up <= 0.0, 12.0)
	await _wait(0.3)
	_say(timid.hands_up <= 0.0 and timid.pose == "" and timid.scared > 0.0, "...then they come down and they run (pose '%s', scared %.1f s)" % [timid.pose, timid.scared])
	var armed: Node3D = people["draw"]
	_stand(180.0)
	await _until(func(): return armed.aimed_answer != "", 2.0)
	_say(armed.aimed_answer == "draw" and armed.angry > 0.0 and armed.foe == int(me.peer_id), "armed, temper 0.8: draws on the player (%s, angry %.1f s, foe %d)" % [_a(armed), armed.angry, armed.foe])
	var told := 0
	for r in reacted:
		told += 1 if r[0] == "aimed_at" else 0
	_say(told == 5, "the event person_reacted told for each answer: %d (5)" % told)
	armed.calm()
	print("AIMED: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _quiet_world() -> void:
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)


## A pistol in hand, combat on (the hands' mode), the player still.
func _arm() -> void:
	me.weapon = "base:pistol"
	if main.combat.hands_on():
		main.combat.hands_chosen[int(me.peer_id)] = true
	me.auto_move = false


## The player on the floor's middle, facing `deg` degrees round from -z, the aim level.
func _stand(deg: float) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(0, FLOOR + 1.0, 0)
	me.rotation.y = deg_to_rad(deg)
	me.pitch = 0.0


func _someone(deg: float, more: Dictionary) -> Node3D:
	var at: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(deg)) * AWAY
	var where := Vector3(at.x, FLOOR + 0.95, at.z)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	who.health = 1000.0
	return who


func _box(at: Vector3, size: Vector3, deg: float) -> StaticBody3D:
	var b := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	b.add_child(shape)
	main.add_child(b)
	b.global_position = Vector3(at.x, FLOOR + size.y * 0.5, at.z)
	b.rotation.y = deg_to_rad(deg)
	return b


func _stage() -> StaticBody3D:
	var b := _box(Vector3.ZERO, Vector3(300, 1, 300), 0.0)
	b.global_position = Vector3(0, FLOOR - 0.5, 0)
	return b


func _answered(list: Array) -> int:
	var n := 0
	for p in list:
		n += 1 if p.aimed_answer != "" else 0
	return n


func _a(p: Node3D) -> String:
	return p.aimed_answer if p.aimed_answer != "" else "nothing"


func _until(cond: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not cond.call():
		await _wait(0.1)
		t += 0.1


func _say(ok: bool, what: String) -> void:
	print("AIMED %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# --- =guest -------------------------------------------------------------------------------------

func _host_of_guest() -> void:
	_quiet_world()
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
		print("AIMED_GUEST: FAIL")
		main.quit_quietly()
		return
	await _wait(3.0)
	_stage()
	_arm()
	_stand(90.0)                                     # (pointed away while the guest arrives)
	var timid: Node3D = await _someone(0.0, {"fighter": false, "nerve": 0.2, "temper": 0.3})
	guest.teleport.rpc_id(int(guest.peer_id), Vector3(6, FLOOR + 1.0, -3))
	await _wait(4.0)
	_stand(0.0)
	await _until(func(): return timid.pose == "hands_up", 3.0)
	_say(timid.pose == "hands_up", "aimed at the timid one with the guest by: hands up on the host (%s)" % _a(timid))
	await _wait(3.0)
	_stand(90.0)
	await _until(func(): return timid.hands_up <= 0.0, 12.0)
	await _wait(3.0)
	_say(timid.pose == "", "the aim off: the hands came down on the host (pose '%s')" % timid.pose)
	print("AIMED_GUEST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly()


## The guest's half: a floor where the host's is; it watches every person for the shared pose
## hands_up, and that person's figure taking it within a second, then letting it go.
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
	var who: Node3D = null
	var shared_at := -1.0
	var shown_at := -1.0
	var down_seen := false
	var t := 0.0
	while t < 90.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if who == null:
			for p in get_tree().get_nodes_in_group("npcs"):
				if str(p.get("pose")) == "hands_up":
					who = p
					shared_at = t
			continue
		if not is_instance_valid(who):
			break
		if who.figure != null:
			who.figure.animate(get_physics_process_delta_time())      # (a headless machine draws no limbs)
		if shown_at < 0.0 and who.figure != null and who.figure.pose == "hands_up" and who.figure.pose_reached("upper_arm_l") > 0.7:
			shown_at = t
		if shown_at >= 0.0 and who.pose == "" and who.figure != null and who.figure.pose != "hands_up":
			down_seen = true
			break
	var ok := who != null and shown_at >= 0.0 and shown_at - shared_at <= 1.0 and down_seen
	print("AIMED guest %s: the shared pose hands_up seen %s; the figure's arms up %.2f s after it; down again %s" % ["ok" if ok else "FAIL", "yes" if who != null else "never", shown_at - shared_at if shown_at >= 0.0 else -1.0, down_seen])
	print("AIMED guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(3.0)
	get_tree().quit()
