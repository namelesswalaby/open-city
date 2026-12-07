extends Node
## Check: player homes, steps H6, the bed, and H8, the chest (DEVLOG Iteration 216, S7 rules 5 and 10,
## Part 4 H6 and H8; core/home_bed.gd, core/home_chest.gd). Both copies run it, the host and one guest:
##     host:  -- --host --bedchest
##     guest: -- --join=127.0.0.1 --bedchest --player-secret=bedchest-guest
## The check stands two places of its own on the land near the spawn: B, the host's, and C, the
## guest's (a record written for the guest's secret before it joins, its door open). The clock stands
## at 22:00 before each night. The use key is pressed on the machine whose player it is.
##   B1  the host lies down in B's bed, the guest is up: after three seconds the hour is still 22:00,
##       on the host and on the guest's machine, which is told the host is in bed.
##   B2  the guest lies down in C's bed too: the night passes, 07:00 (B's file) on both machines, and
##       both are up again.
##   B3  the real clock on, both in bed: the bed says so and the beds move nothing; the guest walks
##       away from its bed and the host lets it go.
##   B4  a raw request from the guest to lie in B's bed from outside B: refused.
##   C1  the guest holds a crate at C's chest and presses Use: it goes in; one crate fewer in the
##       world, on the host and on the guest's machine; the guest's record holds it.
##   C2  the guest presses Use with empty hands: one comes out in front of it; one more in the world.
##   C3  the host, a stranger inside C, holding a crate, asks to put it in, and to take: refused.
##   C4  a raw request from the guest naming a crate it does not hold (one on the floor): refused;
##       and one naming an id to take that the chest has not: refused, nothing made.
##   C5  a full chest (the stack, 20) refuses the guest's held crate.
##   C6  the object limit reached: a take is refused, nothing made.
##   C7  an id the game does not know, in the record, is not shown to the guest and is written back as
##       it was after a take.
##   B5  the guest has left: the host alone lies down and the night passes.
## Breaks, on the host: `--bedchest-break=one` (one sleeper is enough: B1 must FAIL);
## `--bedchest-break=hands` (the hands check off: C4 must FAIL).

const WorldSave := preload("res://core/world_save.gd")
const BedMark := preload("res://core/homes/bed.gd")
const ChestMark := preload("res://core/homes/chest.gd")
const GUEST_WORD := "bedchest-guest"
const CHECKS := 12

var main: Node
var homes: Node
var bed: Node
var chest: Node
var failed := 0
var checks := 0


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.is_server():
		main.combat._fall_of.clear()            # (the check's teleports are not falls)


func run(m: Node) -> void:
	main = m
	homes = main.homes
	bed = main.home_bed
	chest = main.home_chest
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	bed.one_enough = args.has("--bedchest-break=one")
	chest.no_hands = args.has("--bedchest-break=hands")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:real_clock", false)
	var me: Node3D = main.local_player()

	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var entries: Array = []
	for row in [["_test_b", Vector3(16, 0, 0)], ["_test_c", Vector3(-16, 0, 0)]]:
		var at: Vector3 = spawn + row[1]
		var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
		entries.append({"id": row[0], "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
	var stood := true
	for e in entries:
		stood = stood and homes.place(e) == ""
	Net.share("bedchestcheck_places", entries)

	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var host_key := str(main.world_save.keys.get(1, ""))
	if host_key != "":
		main.world_save.data["players"][host_key]["home"] = "_test_b"
	var guest_key := WorldSave.key_for(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(main.world_save.data["world"])))
	main.world_save.data["players"][guest_key] = {"seen": "2026-12-01", "home": "_test_c", "door": "open"}
	main.world_save.changed()
	homes._publish()

	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node3D = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null or not stood or host_key == "":
		_check(false, "the places stood (%s), the host has a record (%s) and a guest joined (%s)" % [stood, host_key != "", guest != null])
		_end()
		return
	var gid: int = guest.peer_id
	await _until(func(): return homes.state_of("_test_c") == gid, 8.0)
	await _wait(1.0)
	var grec: Dictionary = main.world_save.data["players"][guest_key]

	# B1: the host alone in bed, the guest up.
	Rules.set_value("base:time_of_day", 22.0)
	await _press_at(me, _bed_spot("_test_b"))
	await _wait(3.0)
	var told = await _step("see")
	_check(bed.in_bed.has(1) and not bed.in_bed.has(gid) and is_equal_approx(_hour(), 22.0) and bed.slept == 0 and told is Dictionary and told.get("host_in_bed", false) and is_equal_approx(float(told.get("hour", -1.0)), 22.0), "B1 the host lay down in B's bed (%s), the guest is up: 3 s later the hour is %.2f on the host and %s on the guest's machine (22.00), nights passed %d; the guest is told the host is in bed (%s); the host was told \"%s\"" % [bed.in_bed.has(1), _hour(), _said(told, "hour"), bed.slept, _said(told, "host_in_bed"), bed.last_answer.get(1, "(nothing)")])

	# B2: the guest lies down too.
	told = await _step("lie_c")
	await _until(func(): return bed.slept > 0, 5.0)
	await _wait(0.6)
	told = await _step("see")
	_check(bed.slept == 1 and is_equal_approx(_hour(), 7.0) and bed.in_bed.is_empty() and told is Dictionary and is_equal_approx(float(told.get("hour", -1.0)), 7.0) and not told.get("me_in_bed", true), "B2 the guest lay down in C's bed: the night passed (%d), the hour %.2f on the host and %s on the guest's machine (07.00, B's file); both up again (host %s, guest's machine %s)" % [bed.slept, _hour(), _said(told, "hour"), bed.in_bed.is_empty(), _said(told, "me_in_bed")])

	# B3: the real clock on.
	Rules.set_value("base:real_clock", true)
	await _wait(1.2)
	await _press_at(me, _bed_spot("_test_b"))
	told = await _step("lie_c")
	await _wait(3.0)
	var both: bool = bed.in_bed.has(1) and bed.in_bed.has(gid)
	var said_clock: int = bed.real_clock_said
	told = await _step("away")
	await _wait(0.6)
	var let_go: bool = not bed.in_bed.has(gid)
	await _press_at(me, _bed_spot("_test_b"))         # (the host gets up: Use again)
	await _wait(0.4)
	var host_up: bool = not bed.in_bed.has(1)
	Rules.set_value("base:real_clock", false)
	_check(both and bed.slept == 1 and said_clock >= 2 and let_go and host_up, "B3 the real clock on, both in bed (%s): nights passed still %d, the bed said the clock is real %d times (2 wanted); the guest walked away and was let go (%s); the host got up with Use (%s)" % [both, bed.slept, said_clock, let_go, host_up])

	# B4: a raw request to lie in B's bed from outside B.
	told = await _step("raw_bed")
	await _wait(0.5)
	_check(not bed.in_bed.has(gid) and str(bed.last_answer.get(gid, "")) != "", "B4 the guest asked to lie in B's bed from outside it: refused (\"%s\"), not in bed (%s)" % [bed.last_answer.get(gid, "(nothing)"), not bed.in_bed.has(gid)])

	# C1: a held crate goes in.
	var crate_name := await _crate_at_chest("_test_c")
	var before := _crates()
	told = await _step("put")
	await _wait(0.6)
	var list: Array = chest.list_of(grec)
	_check(chest.put_count == 1 and _crates() == before - 1 and main.entities.get_node_or_null(crate_name) == null and list.size() == 1 and list[0]["id"] == "base:crate" and int(list[0]["n"]) == 1 and told is Dictionary and int(told.get("crates_before", -9)) - int(told.get("crates", -9)) == 1, "C1 the guest held a crate at C's chest (holder seen %s) and pressed Use: in (%d); crates in the world %d to %d on the host, %s to %s on the guest's machine; the record holds %s; the guest's prompt said \"%s\"" % [_said(told, "held"), chest.put_count, before, _crates(), _said(told, "crates_before"), _said(told, "crates"), str(list), _said(told, "prompt")])

	# C2: taken out.
	before = _crates()
	told = await _step("take")
	await _wait(0.6)
	list = chest.list_of(grec)
	_check(chest.taken_count == 1 and _crates() == before + 1 and list.is_empty() and told is Dictionary and int(told.get("crates", -9)) - int(told.get("crates_before", -9)) == 1, "C2 the guest pressed Use with empty hands: one out (%d); crates %d to %d on the host, %s to %s on the guest's machine; the record holds %s" % [chest.taken_count, before, _crates(), _said(told, "crates_before"), _said(told, "crates"), str(list)])

	# C3: the host, a stranger inside C, holding a crate.
	var loose := _a_crate()
	me.teleport(_chest_spot("_test_c"))
	await _wait(0.5)
	loose.grab_begin.rpc_id(1)
	await _wait(0.3)
	var held_by_host: bool = int(loose.holder) == 1
	before = _crates()
	chest.request_put.rpc_id(1, "_test_c", str(loose.name))
	await _wait(0.4)
	var put_said := str(chest.last_answer.get(1, ""))
	chest.request_take.rpc_id(1, "_test_c", "base:crate")
	await _wait(0.4)
	var take_said := str(chest.last_answer.get(1, ""))
	loose.grab_end.rpc_id(1, false)
	me.teleport(homes.out_of("_test_c") + Vector3(2.0, 0, 0))
	await _wait(0.5)
	_check(held_by_host and put_said != "" and take_said != "" and _crates() == before and is_instance_valid(loose) and chest.list_of(grec).is_empty() and chest.put_count == 1, "C3 the host, a stranger inside C holding a crate (%s): its put refused (\"%s\"), its take refused (\"%s\"); crates %d to %d, the guest's chest %s" % [held_by_host, put_said, take_said, before, _crates(), str(chest.list_of(grec))])

	# C4: raw requests from the guest.
	await _wait(0.6)
	before = _crates()
	Net.share("bedchestcheck_loose", str(loose.name))
	told = await _step("raw_chest")
	await _wait(0.5)
	_check(told is Dictionary and _crates() == before and is_instance_valid(loose) and chest.list_of(grec).is_empty() and chest.put_count == 1 and chest.taken_count == 1, "C4 the guest named a crate on the floor it does not hold, and then an id to take that its chest has not: crates %d to %d, the floor's crate still there (%s), the chest %s; the host said \"%s\"" % [before, _crates(), is_instance_valid(loose), str(chest.list_of(grec)), chest.last_answer.get(gid, "(nothing)")])

	# C5: a full chest.
	grec["chest"] = [{"id": "base:crate", "n": 20}, {"id": "gone:thing", "n": 2, "kept": "as it was"}]
	await _wait(0.6)
	crate_name = await _crate_at_chest("_test_c")
	before = _crates()
	told = await _step("put")
	await _wait(0.6)
	list = chest.list_of(grec)
	_check(_crates() == before and main.entities.get_node_or_null(crate_name) != null and int(list[0]["n"]) == 20 and chest.last_answer.get(gid, "") == "The chest is full.", "C5 the chest full (20 crates): the guest's held crate (%s) refused (\"%s\"), crates %d to %d, still 20 in it" % [_said(told, "held"), chest.last_answer.get(gid, "(nothing)"), before, _crates()])

	# C6: the object limit.
	# The rule's least is 10 (its file): the host's own spawn menu fills the world up to it first.
	var made := _made()
	var filler := 0
	while made < 10 and filler < 12:
		main.request_spawn.rpc_id(1, "base:crate", Transform3D(Basis(), spawn + Vector3(-4.0 + 1.5 * filler, 2.0, 30.0)))
		filler += 1
		await _wait(0.1)
		made = _made()
	Rules.set_value("base:prop_limit", made)
	await _wait(0.6)
	before = _crates()
	told = await _step("take")
	await _wait(0.6)
	var limit_said := str(chest.last_answer.get(gid, ""))
	Rules.set_value("base:prop_limit", 400)
	_check(_crates() == before and int(chest.list_of(grec)[0]["n"]) == 20 and limit_said.contains("limit"), "C6 the object limit at %d, reached: the guest's take refused (\"%s\"), crates %d to %d, still 20 in the chest" % [made, limit_said, before, _crates()])

	# C7: the unknown id.
	await _wait(0.6)
	told = await _step("look_take")
	await _wait(0.6)
	var raw: Array = grec.get("chest", [])
	var kept_back := false
	for e in raw:
		if e is Dictionary and e.get("id") == "gone:thing" and int(e.get("n", 0)) == 2:
			kept_back = true
	var shown = told.get("seen", []) if told is Dictionary else []
	var unseen: bool = shown is Array and shown.size() == 1 and str(shown[0].get("id", "")) == "base:crate"
	_check(kept_back and unseen and int(chest.list_of(grec)[0]["n"]) == 19, "C7 an id the game does not know in the record: the guest is shown %s (crates only), and after its take the record is %s (gone:thing still 2, crates 19)" % [str(shown), str(raw)])

	# B5: the guest leaves; the host alone.
	Net.share("bedchestcheck", {"step": "done", "n": 999})
	await _until(func(): return main.players.get_child_count() < 2, 10.0)
	await _wait(0.5)
	Rules.set_value("base:time_of_day", 22.0)
	var slept_before: int = bed.slept
	await _press_at(me, _bed_spot("_test_b"))
	await _until(func(): return bed.slept > slept_before, 5.0)
	_check(main.players.get_child_count() == 1 and bed.slept == slept_before + 1 and is_equal_approx(_hour(), 7.0), "B5 the guest has gone; the host alone lay down: the night passed (%d to %d), the hour %.2f" % [slept_before, bed.slept, _hour()])
	await _wait(0.3)
	_end()


## What players have spawned, counted as the spawn menu and the chest count it.
func _made() -> int:
	var made := 0
	for l in main.spawned_by.values():
		for n in l:
			if is_instance_valid(n) and not n.is_queued_for_deletion():
				made += 1
	return made


func _hour() -> float:
	return float(Rules.get_value("base:time_of_day", -1.0))


func _crates() -> int:
	var n := 0
	for e in main.entities.get_children():
		if e.get("def_id") == "base:crate" and not e.is_queued_for_deletion():
			n += 1
	return n


func _a_crate() -> Node:
	for e in main.entities.get_children():
		if e.get("def_id") == "base:crate" and not e.is_queued_for_deletion() and homes.is_inside("_test_c", e.global_position):
			return e
	for e in main.entities.get_children():
		if e.get("def_id") == "base:crate" and not e.is_queued_for_deletion():
			return e
	return null


## A crate stood beside a place's chest (the host's); its name is shared for the guest.
func _crate_at_chest(pid: String) -> String:
	var mark: Node3D = homes.mark_of(pid, ChestMark)
	var node: Node = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), mark.global_position + Vector3(0.0, 0.6, 1.4))})
	await _wait(0.8)
	Net.share("bedchestcheck_crate", str(node.name))
	return str(node.name)


func _bed_spot(pid: String) -> Vector3:
	return homes.mark_of(pid, BedMark).global_position + Vector3(0, 0.05, 0)


func _chest_spot(pid: String) -> Vector3:
	return homes.mark_of(pid, ChestMark).global_position + Vector3(0.45, 0.05, 0.0)


## The host's own body put somewhere, and the use key pressed there.
func _press_at(me: Node3D, at: Vector3) -> void:
	me.teleport(at)
	await _wait(0.4)
	Input.action_press("use")
	await _wait(0.15)
	Input.action_release("use")
	await _wait(0.4)


func _said(d, key: String) -> String:
	return "no answer" if not d is Dictionary else str(d.get(key, "?"))


# --- talking to the guest ---

var _from_guest: Dictionary = {}
var _n := 0


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _step(step: String) -> Variant:
	_n += 1
	_from_guest.erase(step)
	Net.share("bedchestcheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("bedchestcheck_places"):
		await get_tree().physics_frame
	for e in Net.shared["bedchestcheck_places"]:
		homes.place(e)
	var me: CharacterBody3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("bedchestcheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"see":
				report = {"hour": float(Rules.get_value("base:time_of_day", -1.0)), "host_in_bed": bed.is_in_bed(1), "me_in_bed": bed.is_in_bed(me.peer_id)}
			"lie_c":
				await _go(me, _bed_spot("_test_c"))
				await _press()
				report = {"me_in_bed": bed.is_in_bed(me.peer_id)}
			"away":
				await _go(me, (homes.places["_test_c"]["wake"] as Node3D).global_position)
			"raw_bed":
				await _go(me, homes.out_of("_test_c") + Vector3(-2.0, 0, 0))
				bed.request_lie.rpc_id(1, "_test_b")
				await _wait(0.4)
			"put":
				report["crates_before"] = _crates()
				await _go(me, _chest_spot("_test_c"))
				var crate: Node = main.entities.get_node_or_null(str(Net.shared.get("bedchestcheck_crate", "")))
				if crate != null:
					crate.grab_begin.rpc_id(1)
					await _until(func(): return is_instance_valid(crate) and int(crate.holder) == me.peer_id, 2.0)
					report["held"] = is_instance_valid(crate) and int(crate.holder) == me.peer_id
				await _wait(0.2)
				report["prompt"] = chest._prompt.text
				await _press()
				await _wait(0.6)
				report["crates"] = _crates()
				if is_instance_valid(crate) and int(crate.holder) == me.peer_id:
					crate.grab_end.rpc_id(1, false)
				await _go(me, homes.out_of("_test_c") + Vector3(-2.0, 0, 0))     # (away, so the next visit asks to look again)
			"take":
				report["crates_before"] = _crates()
				await _go(me, _chest_spot("_test_c"))
				await _wait(0.5)                                    # (the chest's list comes when first at it)
				await _press()
				await _wait(0.6)
				report["crates"] = _crates()
				await _go(me, homes.out_of("_test_c") + Vector3(-2.0, 0, 0))
			"raw_chest":
				await _go(me, _chest_spot("_test_c"))
				chest.request_put.rpc_id(1, "_test_c", str(Net.shared.get("bedchestcheck_loose", "")))
				await _wait(0.4)
				chest.request_take.rpc_id(1, "_test_c", "base:crate")
				await _wait(0.4)
				await _go(me, homes.out_of("_test_c") + Vector3(-2.0, 0, 0))
			"look_take":
				await _go(me, _chest_spot("_test_c"))
				await _wait(0.6)
				report["seen"] = chest.seen.get("_test_c", [])
				await _press()
				await _wait(0.4)
				await _go(me, homes.out_of("_test_c") + Vector3(-2.0, 0, 0))
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


func _go(me: CharacterBody3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO
	await _wait(0.4)


func _press() -> void:
	Input.action_press("use")
	await _wait(0.15)
	Input.action_release("use")
	await _wait(0.3)


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": bedchest, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: bedchest, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("BEDCHEST: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
