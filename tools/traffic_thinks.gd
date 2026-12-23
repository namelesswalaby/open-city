extends Node
## Check (item 374): the traffic's drivers think on another core (mods/base/scripts/ambient.gd, _think_ahead), and nothing
## breaks when cars and people are taken away while they do.
##     godot --headless --path . res://tools/traffic_thinks.tscn -- --solo --map=base:region --no-capture
## TT1  every step's thinking is done off the main thread, and no driver asks about a road it was not given
## TT2  the cars drive: they keep moving and lights and lines are answered
## TT3  ROUNDS rounds, each thinking made long: cars freed at once, freed at the step's end, wrecked, let go, taken out of the
##      list, a player put in one, people freed, all while it runs. The traffic carries on.
## TT4  whoever asks for the cars while it runs waits for it, and gets what it decided
## TT5  the program quits while it runs; with --thinks=leave (then TT1, TT2 and this alone) the game goes back to the title
## TT6  a guest sees the host's traffic: host -- --host --map=base:region --thinks=guest --port=N, guest the same with
##      --join=127.0.0.1 for --host. Twice a second for 15 s the guest says where it has each car; each must be within
##      GUEST_OFF m of where the host had that car at some moment of the second before. --thinks-break=guest (on the guest:
##      it says its first answer every time) must FAIL.
## Verdicts: TRAFFICTHINKS: PASS or FAIL. Must FAIL: --traffic-think=main (the thinking back on the main thread) TT1;
## --thinks-break=node (the thread reads the car, not its copy: SCRIPT ERROR, which the sweep fails it for, and TT3).
const ROUNDS := 30
const GUEST_OFF := 1.0
const GUEST_NEAR := 100.0            # metres from the guest's player within which every car must be there
var main: Node
var amb: Node
var failed := false
var leave := OS.get_cmdline_user_args().has("--thinks=leave")


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func check(ok: bool, what: String) -> void:
	print("TRAFFICTHINKS %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed = true


func steps(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	if not multiplayer.is_server():
		await _as_guest()
		return
	amb = Hooks.get_node("base_ambient")
	Rules.set_value("base:traffic", 24)
	Rules.set_value("base:pedestrians", 40)
	Rules.set_value("base:police", 0)
	var t := 0
	while amb.cars.size() < 10 and t < 900:
		await steps(1)
		t += 1
	await steps(300)
	amb.stats["think_steps"] = 0
	amb.stats["think_off_main"] = 0
	amb.stats["think_ms"] = 0.0
	amb.stats["think_wait_ms"] = 0.0
	amb.stats["drive_ms"] = 0.0
	amb.stats["drive_steps"] = 0
	var from := {}
	for c in amb.cars:
		from[c["node"]] = c["node"].global_position
	await steps(480)
	var s: Dictionary = amb.stats.duplicate()
	var n := maxi(1, int(s["think_steps"]))
	check(int(s["think_steps"]) >= 470 and int(s["think_off_main"]) == int(s["think_steps"]), "TT1 %d steps thought about, %d of them off the main thread" % [s["think_steps"], s["think_off_main"]])
	check(int(s["roads_missed"]) == 0, "TT1 %d questions about a road the drivers were not given" % s["roads_missed"])
	print("TRAFFICTHINKS a step: %d cars, thinking %.2f ms elsewhere, the main thread %.2f ms of which %.2f waiting" % [amb.cars.size(), s["think_ms"] / n, s["drive_ms"] / n, s["think_wait_ms"] / n])
	var moved := from.keys().filter(func(v): return is_instance_valid(v) and v.global_position.distance_to(from[v]) > 15.0).size()
	check(moved >= from.size() / 3, "TT2 %d of %d cars went more than 15 m in 8 s" % [moved, from.size()])
	if OS.get_cmdline_user_args().has("--thinks=guest"):
		await _guest_sees()
	elif not leave:
		await _rounds()
		await _asked()
	await _leaving()


func _rounds() -> void:
	amb.think_fault = OS.get_cmdline_user_args().has("--thinks-break=node")
	var at := {"freed": 0, "queued": 0, "wrecked": 0, "let go": 0, "taken out": 0, "stolen": 0, "people": 0, "while thinking": 0}
	for r in ROUNDS:
		amb.think_stall = [6, 12, 25][r % 3]
		await steps(3)
		await get_tree().process_frame           # (after the steps: the thinking is under way)
		if amb._task >= 0 and not WorkerThreadPool.is_task_completed(amb._task):
			at["while thinking"] += 1
		var who: Array = (amb._job.get("who", []) as Array).duplicate()     # (not `cars`: that would wait)
		var nodes: Array = who.map(func(c): return c["node"]).filter(func(v): return is_instance_valid(v) and not v.is_queued_for_deletion() and v.driver_id == 0)
		nodes.shuffle()
		for k in mini(3, nodes.size()):
			match (r + k) % 6:
				0:
					nodes[k].free()
					at["freed"] += 1
				1:
					nodes[k].queue_free()
					at["queued"] += 1
				2:
					nodes[k].wrecked = true
					at["wrecked"] += 1
				3:
					amb.let_go(nodes[k])
					at["let go"] += 1
				4:
					for c in amb.cars.duplicate():
						if is_same(c["node"], nodes[k]):
							amb.cars.erase(c)
					at["taken out"] += 1
				5:
					nodes[k].driver_id = 1
					at["stolen"] += 1
		var people := get_tree().get_nodes_in_group("npcs")
		if not people.is_empty() and r % 2 == 0:
			people.pick_random().free()
			at["people"] += 1
		await steps(20)
	amb.think_stall = 0
	var before: int = amb.stats["think_steps"]
	await steps(120)
	var went: int = int(amb.stats["think_steps"]) - before
	for v in get_tree().get_nodes_in_group("vehicles"):       # (the wrecks and the cars let go stand in the street: cleared, so there is room)
		if v.wrecked or v.driver_id != 0 or amb._car_of(v).is_empty():
			v.queue_free()
	var waited := 0
	while amb.cars.size() < 5 and waited < 1200:
		await steps(1)
		waited += 1
	check(at["while thinking"] >= ROUNDS / 2, "TT3 the drivers were thinking in %d of %d rounds as it was done" % [at["while thinking"], ROUNDS])
	check(went >= 118 and amb.cars.size() >= 5 and int(amb.stats["roads_missed"]) == 0, "TT3 the traffic carries on, %d cars again in %.0f s, after %s" % [amb.cars.size(), waited / 60.0, at])


func _asked() -> void:
	var right := 0
	var waited := 0.0
	amb.think_stall = 12
	for r in 20:
		await steps(2)
		await get_tree().process_frame
		var task: int = amb._task
		var was: int = amb.stats["think_steps"] if task < 0 else -1
		var began := Time.get_ticks_usec()
		var cars: Array = amb.cars
		waited += (Time.get_ticks_usec() - began) / 1000.0
		if task >= 0 and amb._task < 0 and amb._job.is_empty() and was == -1 and cars.size() >= 0:
			right += 1
	amb.think_stall = 0
	check(right == 20, "TT4 asked for the cars as the drivers thought 20 times: waited for it %d times, %.1f ms each" % [right, waited / 20.0])


func _leaving() -> void:
	amb.think_stall = 40
	await steps(3)
	await get_tree().process_frame
	check(amb._task >= 0 and not WorkerThreadPool.is_task_completed(amb._task), "TT5 the drivers are thinking as the %s" % ("game goes back to the title" if leave else "program quits"))
	if leave:
		var tree := get_tree()
		reparent(tree.root)              # (the scene goes)
		main.leave_to_title()
		for i in 60:
			await tree.process_frame
		check(not is_instance_valid(amb) and tree.current_scene != null and tree.current_scene != main, "TT5 back at the title, the traffic's script new")
	print("TRAFFICTHINKS: FAIL" if failed else "TRAFFICTHINKS: PASS")
	get_tree().quit()


var _where := {}                     # the host's cars: name -> their places over the last second, newest last
var _told := {"times": 0, "cars": 0, "missing": 0, "worst": 0.0, "far": 0, "moving": 0, "behind": 0.0}


func _guest_sees() -> void:
	var waited := 0
	while multiplayer.get_peers().is_empty() and waited < 60 * 60:
		await steps(1)
		waited += 1
	check(not multiplayer.get_peers().is_empty(), "TT6 a guest joined")
	if multiplayer.get_peers().is_empty():
		return
	var tries := 0
	while int(_told["times"]) < 30 and tries < 60 * 60:
		await steps(1)
		tries += 1
		var now := {}
		for c in amb.cars:
			var v: Node3D = c["node"]
			if is_instance_valid(v) and not v.is_queued_for_deletion():
				var trail: PackedVector3Array = _where.get(v.name, PackedVector3Array())
				trail.append(v.global_position)
				now[v.name] = trail.slice(maxi(0, trail.size() - 61))
		_where = now
	check(int(_told["times"]) >= 30 and int(_told["cars"]) >= 60 and int(_told["moving"]) >= 30 and int(_told["missing"]) == 0 and int(_told["far"]) == 0,
		"TT6 the guest said where its cars are %d times: %d cars near it, %d of them moving, %d missing on its machine, %d more than %.1f m from where the host had them (the worst %.2f m); it sees them %.2f s after" % [
			_told["times"], _told["cars"], _told["moving"], _told["missing"], _told["far"], GUEST_OFF, _told["worst"], float(_told["behind"]) / maxi(1, int(_told["moving"]))])


func _as_guest() -> void:
	var first := {}
	await steps(480)                     # (the squares and cars near arrive)
	while multiplayer.multiplayer_peer != null and not multiplayer.get_peers().is_empty() and is_instance_valid(main.local_player()):
		var mine := {}
		for v in get_tree().get_nodes_in_group("vehicles"):
			mine[v.name] = v.global_position
		if first.is_empty():
			first = mine
		_guest_has.rpc_id(1, main.local_player().global_position, first if OS.get_cmdline_user_args().has("--thinks-break=guest") else mine)
		await steps(30)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _guest_has(from: Vector3, theirs: Dictionary) -> void:
	if amb == null or _where.is_empty():
		return
	_told["times"] += 1
	for n in _where:
		var trail: PackedVector3Array = _where[n]
		if trail.size() < 61 or trail[60].distance_to(from) > GUEST_NEAR:
			continue                     # (put down this second, or not near the guest)
		_told["cars"] += 1
		if not theirs.has(n):
			_told["missing"] += 1
			continue
		var best := INF
		var at := 60
		for i in range(60, -1, -1):
			var off: float = trail[i].distance_to(theirs[n])
			if off < best:
				best = off
				at = i
		_told["worst"] = maxf(_told["worst"], best)
		if best > GUEST_OFF:
			_told["far"] += 1
		if trail[0].distance_to(trail[60]) > 2.0:
			_told["moving"] += 1
			_told["behind"] += (60 - at) / 60.0
