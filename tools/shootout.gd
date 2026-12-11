extends Node
## Check (item 483): a police shootout downtown, staged headless, and what it leaves round one player.
## walaby's play of 0.631 (2026-12-11): at WANTED 3 downtown the game ran at 6 fps for over half a minute,
## and went on so while he lay dead on "Click to come back".
##     -- --host --shootout [--shootout-steps=MS]
## A  Alive, at three stars, 30 s (kept alive: their health is put back each second): every second it
##    counts the units and their officers, the officers left behind (strays), wrecked vehicles, loose
##    parts, people within 80 m and bodies awake, and times the step's scripts (tools/step_systems.gd).
##    It prints the counts and the dearest scripts. A step's median scripts under --shootout-steps (ms).
## B  Dead, still at three stars, 20 s, the units forgotten after the first second (room for more): no unit
##    is sent, no roadblock put down, and no officer set on the player again (the hook npc_angry).
## C  The lag recorder's look (a slow second starts one): it finishes, its words name scripts, and every
##    node has its own physics priority back after it.
## Made faults: --police-break=dead (B must FAIL), --lagrec-break=top (C must FAIL).
## Ends with SHOOTOUT: PASS or FAIL (n).

const StepSystems := preload("res://tools/step_systems.gd")

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var steps_ceiling := 16.0


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shootout-steps="):
			steps_ceiling = float(a.get_slice("=", 1))
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:respawn_on_click", 1)      # (lying dead until a click, as walaby did)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node_or_null("base_police")
	_say(cops != null, "the police script is running")
	if cops == null:
		_end()
		return
	await _wait(8.0)                       # (the street fills)
	await _part_a()
	await _part_b()
	await _part_c()
	_end()


func _heat() -> void:
	cops.heat[1] = 6.5                     # three stars
	cops._last_crime[1] = cops._now()


func counts() -> Dictionary:
	var at := me.global_position
	var c := {"units": 0, "officers": 0, "strays": cops.strays.size(), "wrecks": 0, "parts": 0, "people_near": 0, "awake": 0, "after_me": 0}
	for u in cops.units:
		c["units"] += 1
		c["officers"] += u["crew"].size()
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and bool(v.get("wrecked")):
			c["wrecks"] += 1
	c["parts"] = get_tree().get_nodes_in_group("debris").size()
	for n in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(n) or bool(n.get("dead")):
			continue
		if (n as Node3D).global_position.distance_to(at) < 80.0:
			c["people_near"] += 1
		if float(n.get("angry")) > 0.0 and int(n.get("foe")) == 1:
			c["after_me"] += 1
	for g in ["vehicles", "npcs", "grabbable", "debris"]:
		for b in get_tree().get_nodes_in_group(g):
			if b is RigidBody3D and not (b as RigidBody3D).sleeping and not (b as RigidBody3D).freeze:
				c["awake"] += 1
	return c


func _part_a() -> void:
	var sys: Node = StepSystems.new()
	add_child(sys)
	var most := {}
	for s in 30:
		_heat()
		main.combat.health[1] = main.combat.max_health()
		await _wait(1.0)
		if s == 4:
			sys.reset()                    # (the first seconds: the units still on their way)
		var c := counts()
		for k in c:
			most[k] = maxi(int(most.get(k, 0)), int(c[k]))
		if s % 5 == 4:
			print("SHOOTOUT A %2d s: %s" % [s + 1, c])
	var median: float = sys.median_ms()
	print("SHOOTOUT A most: %s; units sent %d" % [most, int(cops.stats["units_spawned"])])
	print("SHOOTOUT A step scripts: median %.2f ms, worst %.1f ms; %s" % [median, float(sys.worst["ms"]), sys.top_words(8)])
	remove_child(sys)
	sys.free()
	_say(int(most["officers"]) + int(most["units"]) > 0, "the police came (most units %d, officers %d)" % [int(most["units"]), int(most["officers"])])
	_say(median < steps_ceiling, "a step's scripts in the shootout: median %.2f ms < %.1f" % [median, steps_ceiling])


func _part_b() -> void:
	main.combat.damage(me, 100000.0, 0, {})
	for i in 60:
		if main.combat.is_dead(1):
			break
		await get_tree().physics_frame
	_say(main.combat.is_dead(1), "the player is dead")
	await _wait(1.0)
	cops.units.clear()                     # (room for more: as if every unit had been taken out; their officers stay)
	var set_on := [0]
	Hooks.on("npc_angry", func(info): if int(info.get("at", 0)) == 1: set_on[0] += 1)
	var sent: int = int(cops.stats["units_spawned"])
	var blocks: int = cops.units.filter(func(u): return u.get("roadblock", false)).size()
	for s in 20:
		_heat()
		await _wait(1.0)
		if s % 5 == 4:
			print("SHOOTOUT B %2d s dead: %s" % [s + 1, counts()])
	var c := counts()
	var blocks_now: int = cops.units.filter(func(u): return u.get("roadblock", false)).size()
	_say(int(cops.stats["units_spawned"]) == sent, "no unit sent while they lie dead (%d sent)" % (int(cops.stats["units_spawned"]) - sent))
	_say(blocks_now <= blocks, "no roadblock put down while they lie dead (%d, then %d)" % [blocks, blocks_now])
	_say(int(c["after_me"]) == 0 and set_on[0] == 0, "nobody set on a dead player (%d still after them; set on them %d times)" % [int(c["after_me"]), set_on[0]])


func _part_c() -> void:
	var rec = main.lag_recorder
	var before: int = rec.looks
	rec._look_start(Time.get_ticks_usec())
	await _wait(float(rec.conf["top_secs"]) + 1.0)
	_say(rec.looks > before and str(rec.step_top).contains(".gd"), "the lag recorder's look names the scripts: %s" % str(rec.step_top).left(160))
	var banded := 0
	var stack: Array = [get_tree().root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		if n.process_physics_priority >= StepSystems.BASE - 10 and n.process_physics_priority < StepSystems.BASE + 20000:
			banded += 1
	_say(banded == 0, "every node has its own physics priority back after the look (%d left in a band)" % banded)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("SHOOTOUT %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("SHOOTOUT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()
