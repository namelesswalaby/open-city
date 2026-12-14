extends Node
## Development tool: walking into people (item 214; core/npc.gd _bumped_by, _nudge, _answer_bump;
## mods/base/people/bumps.json).
##     -- --host --bumps [--port=N]
## On a floor of its own high over the map, the host's player walks (auto_move, the walk) down a
## line of ten people standing in its way: nobody may be knocked down, and most must have been
## nudged aside. Then it runs (the run key held) down another line of ten: some must go down.
## Then four people whose nerve and temper are set are each run into, and each must answer by
## them when they get up: the timid backs off, the hot-tempered one who hits back fights (and a
## friend of theirs, the same party, joins in, and an officer standing near comes over without
## drawing), the middling one shoves the player once and lets it go, the calm one has a word.
## Breaks: --bumps-break=fall (a walk knocks down, as before) and --bumps-break=deaf (nobody
## answers) must FAIL. Ends with BUMPS: PASS or FAIL.
##     -- --host --bumps=guest   with   -- --join=127.0.0.1 --bumps=guest   beside it
## What walaby and a playtester met (2026-12-07): a guest's body, put down by the network on top
## of the people it walks into, flung them over. The guest walks down a line of ten on the host,
## then runs down another; the host watches every step: the walk must put nobody down, the run
## some. --bumps-break=fall must FAIL. Ends with BUMPS_GUEST: PASS or FAIL.

const FLOOR := 300.0
const KIND := "base:pedestrian"
const NpcScript := preload("res://core/npc.gd")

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
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.5)

	# 1. a walk down a line of ten
	var walk := await _line(Vector3(-20, 0, 0), {})
	var r := await _go(Vector3(-20, 0, 6), false, 48.0)
	var down := 0
	var nudged := 0
	for p in walk:
		down += 1 if p.bumped_down > 0 else 0
		nudged += 1 if p.nudges > 0 else 0
	_say(down == 0, "a walk (%.1f m/s over the ground) into ten people knocks nobody down (%d down)" % [r, down])
	_say(nudged >= 7, "...and they were nudged aside: %d of 10 (7 at least)" % nudged)
	_clear(walk)

	# 2. a run down another line of ten
	var run_line := await _line(Vector3(20, 0, 0), {})
	var rr := await _go(Vector3(20, 0, 6), true, 48.0)
	down = 0
	for p in run_line:
		down += 1 if p.bumped_down > 0 else 0
	_say(down >= 3, "a run (%.1f m/s) into ten people knocks some down: %d (3 at least)" % [rr, down])
	_clear(run_line)

	# 3. each knocked person answers by their temper
	var timid: Node3D = await _someone(Vector3(-12, 0, -20), {"fighter": false, "nerve": 0.1, "temper": 0.5})
	var hot: Node3D = await _someone(Vector3(0, 0, -20), {"fighter": true, "nerve": 0.9, "temper": 0.9, "party": "pals"})
	var pal: Node3D = await _someone(Vector3(4, 0, -18), {"fighter": false, "nerve": 0.6, "temper": 0.6, "party": "pals"})
	var stranger: Node3D = await _someone(Vector3(-4, 0, -18), {"fighter": false, "nerve": 0.6, "temper": 0.6})
	var cop: Node3D = await _someone(Vector3(0, 0, -32), {"id": "base:officer"})
	var middling: Node3D = await _someone(Vector3(12, 0, -20), {"fighter": false, "nerve": 0.6, "temper": 0.6})
	var calm: Node3D = await _someone(Vector3(24, 0, -20), {"fighter": false, "nerve": 0.7, "temper": 0.1})
	var words: Array = []
	Hooks.on("npc_word", func(i): words.append(str(i.get("line", ""))))
	for p in [timid, middling, calm, hot]:
		await _run_into(p)
	var waited := 0.0
	while waited < 6.0 and (timid.bump_answer == "" or hot.bump_answer == "" or middling.bump_answer == "" or calm.bump_answer == ""):
		await _wait(0.25)
		waited += 0.25
	_say(timid.bumped_down > 0 and timid.bump_answer == "back_off" and timid.scared > 0.0, "nerve 0.1, run into: down %d, up again it backs off (%s, %.1f s)" % [timid.bumped_down, _a(timid), timid.scared])
	_say(hot.bumped_down > 0 and hot.bump_answer == "fight" and hot.foe == 1 and hot.angry > 0.0, "temper 0.9, one who hits back: down %d, up again it fights the player (%s, %.0f s)" % [hot.bumped_down, _a(hot), hot.angry])
	_say(pal.bump_answer == "joined" and pal.foe == 1 and stranger.bump_answer == "", "its friend 4 m off joins in (%s); a stranger as near does not (%s)" % [_a(pal), _a(stranger)])
	_say(cop.bump_answer == "came_over" and cop.foe == 1 and cop.hold_fire and cop.drawn == "", "an officer 12 m off who saw it comes over without drawing (%s, foe %d, hold_fire %s)" % [_a(cop), cop.foe, cop.hold_fire])
	_say(middling.bumped_down > 0 and middling.bump_answer == "shove", "temper 0.6: down %d, up again it goes to shove the player (%s)" % [middling.bumped_down, _a(middling)])
	_say(calm.bumped_down > 0 and calm.bump_answer == "word" and calm.watching > 0.0 and not words.is_empty(), "temper 0.1: down %d, up again it has a word (%s: %s)" % [calm.bumped_down, _a(calm), str(words)])
	# the shove lands on the player and is the end of it
	me.auto_move = false
	me.global_position = middling.global_position + Vector3(0, 0.1, 3.0)
	waited = 0.0
	while waited < 6.0 and middling.shoves == 0:
		await _wait(0.2)
		waited += 0.2
	await _wait(0.3)
	_say(middling.shoves == 1 and middling.angry <= 0.0 and middling.strikes == 0, "the shove: %d given, and then let go (anger %.1f s, %d blows thrown)" % [middling.shoves, middling.angry, middling.strikes])
	_say(NpcScript.idle_car_scans == 0, "no walker scanned the vehicles with no player near (%d idle scans)" % NpcScript.idle_car_scans)
	_clear([timid, hot, pal, stranger, cop, middling, calm])
	stage.queue_free()
	print("BUMPS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


## Ten people standing in a line down -z from `at`, four metres apart, alternately a little to
## each side of it (as people are on a pavement: nobody stands on the line to the centimetre).
func _line(at: Vector3, more: Dictionary) -> Array:
	var out: Array = []
	for i in 10:
		out.append(await _someone(at + Vector3(0.12 * (1 if i % 2 == 0 else -1), 0, -4.0 * i), more))
	return out


## The player from `from`, facing -z, walking or running for `metres`. Returns the speed it went.
func _go(from: Vector3, running: bool, metres: float) -> float:
	me.velocity = Vector3.ZERO
	me.global_position = _on(from, 1.0)
	me.rotation.y = 0.0
	await _wait(0.4)
	var start: Vector3 = me.global_position
	if running:
		Input.action_press("sprint")
	me.auto_move = true
	var t := 0.0
	var top := 0.0
	while t < 12.0 and start.distance_to(me.global_position) < metres:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		top = maxf(top, me.foot_v.length())
	me.auto_move = false
	Input.action_release("sprint")
	print("BUMPS went %.1f m in %.1f s (top %.1f m/s), from %s to %s" % [start.distance_to(me.global_position), t, top, _v(start), _v(me.global_position)])
	return top


func _v(v: Vector3) -> String:
	return "(%.1f, %.1f, %.1f)" % [v.x, v.y, v.z]


## Run into this one from five metres off.
func _run_into(p: Node3D) -> void:
	var from: Vector3 = p.global_position + Vector3(0, 0, 5.0)
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(from.x, FLOOR + 1.0, from.z)
	me.rotation.y = 0.0
	await _wait(0.3)
	Input.action_press("sprint")
	me.auto_move = true
	var t := 0.0
	while t < 2.0 and p.bumped_down == 0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	me.auto_move = false
	Input.action_release("sprint")
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(from.x, FLOOR + 1.0, from.z + 2.0)
	await _wait(0.2)


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := _on(at, 0.95)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}      # (a path of one point: they stand there)
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	who.health = 1000.0
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.2)


func _a(p: Node3D) -> String:
	return p.bump_answer if p.bump_answer != "" else "nothing"


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("BUMPS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# --- =guest -------------------------------------------------------------------------------------

func _stage() -> StaticBody3D:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)
	return stage


func _host_of_guest() -> void:
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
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
		print("BUMPS_GUEST: FAIL")
		main.quit_quietly()
		return
	await _wait(3.0)
	_stage()
	me.global_position = _on(Vector3(60, 0, 60), 1.0)      # (the host's own body well out of the way)
	await _wait(0.5)
	for leg in [["walk", -20.0], ["run", 20.0]]:
		var line := await _line(Vector3(leg[1], 0, 0), {})
		await _wait(1.0)
		var seen_down: Dictionary = {}
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(leg[1], 0, 6), 1.0))
		var t := 0.0
		var top := 0.0
		var arrived := false
		while t < 25.0:
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			var at: Vector3 = guest.global_position
			if not arrived:
				arrived = at.y > FLOOR - 5.0 and Vector2(at.x - leg[1], at.z - 6.0).length() < 3.0
				continue
			top = maxf(top, guest.foot_v.length())
			for p in line:
				if is_instance_valid(p) and float(p.knocked) > 0.0:
					seen_down[p] = true
			if at.z < -40.0:
				break
		await _wait(0.5)
		var walked: float = 6.0 - guest.global_position.z
		if leg[0] == "walk":
			_say(arrived and walked > 40.0 and seen_down.size() == 0, "the guest walks (%.1f m/s seen on the host) %.0f m down a line of ten: %d knocked down (none allowed)" % [top, walked, seen_down.size()])
		else:
			_say(arrived and seen_down.size() >= 3, "the guest runs (%.1f m/s seen on the host) %.0f m down a line of ten: %d knocked down (3 at least)" % [top, walked, seen_down.size()])
		_clear(line)
		await _wait(0.5)
	print("BUMPS_GUEST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly()


## The guest's half: a floor of its own where the host's is, and each time the host puts it on
## that floor, a walk (the first time) or a run (the second) 48 m on, facing -z.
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
	for leg in ["walk", "run"]:
		var last: Vector3 = me.global_position
		waited = 0.0
		while waited < 90.0:
			await get_tree().physics_frame
			waited += get_physics_process_delta_time()
			var now: Vector3 = me.global_position
			if now.y > FLOOR - 5.0 and now.distance_to(last) > 5.0:
				break
			last = now
		me.velocity = Vector3.ZERO
		me.rotation.y = 0.0
		await _wait(0.5)
		var start: Vector3 = me.global_position
		if leg == "run":
			Input.action_press("sprint")
		me.auto_move = true
		var t := 0.0
		while t < 14.0 and start.distance_to(me.global_position) < 48.0:
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		me.auto_move = false
		Input.action_release("sprint")
		print("BUMPS guest %s: %.1f m in %.1f s" % [leg, start.distance_to(me.global_position), t])
	await _wait(20.0)
	get_tree().quit()
