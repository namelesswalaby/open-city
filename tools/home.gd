extends Node
## Check: player homes, step H3, the home's form, taken and kept (DEVLOG Iteration 216, S4, S7
## rules 1 and 2, Part 4 H3; core/home.gd). Both copies run it, the host and one guest:
##     host:  -- --host --home
##     guest: -- --join=127.0.0.1 --home --player-secret=home-guest
## The map has no berths yet, so the check stands its own places (the host works out where and
## shares the entries; both machines stand them with homes.place): A, B and C on the land near the
## spawn, raised by `height` so the hull clears the ground, and F afloat at a height of its own.
## Before the guest joins, the host writes a record for the guest's secret holding A, as a record
## left by an earlier session is: so the guest joining is the guest coming back.
##   K1 the guest joined and started inside A, its home from before (as the host sees its body,
##      and on its own machine).
##   K2 the guest is told: A is its own, B and C are free.
##   K3 the host holds the use key at B's door: B is the host's, in its record.
##   K4 the guest holds the use key at B's door (its game sends nothing: "Taken"), then sends the
##      request anyway, as a changed game would: refused, B still the host's.
##   K5 the guest sees B taken by player 1, and its prompt says so.
##   K6 one each: the host takes C; B is free again, the host's record holds C alone.
##   K7 the guest dies and comes back inside A (host's view and its own); the host dies and comes
##      back inside C.
##   K8 the guest holds the use key at its own door: A given up, free; it dies and comes back at
##      the map's spawn.
##   K9 the rules: homes_each 0, a hold at B takes nothing and nobody wakes at home; home_respawn 0,
##      the host comes back at the map's spawn though it holds C.
##   K10 F stands afloat at its height exactly; a place naming a home nobody has is refused.
## `--home-break=unchecked` on the host: a claim on a held home is not checked: K4 must FAIL.

const WorldSave := preload("res://core/world_save.gd")
const GUEST_WORD := "home-guest"
const CHECKS := 13
const FLOAT_HEIGHT := 7.25

var main: Node
var homes: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	homes = main.homes
	if not multiplayer.is_server():
		await _guest()
		return
	homes.unchecked = OS.get_cmdline_user_args().has("--home-break=unchecked")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:wake_places", 0)    # item 703: nobody answers but this check
	var me: Node3D = main.local_player()

	# The places, stood here and shared for the guest to stand too.
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var entries: Array = []
	for row in [["_test_a", Vector3(14, 0, 0)], ["_test_b", Vector3(-14, 0, 0)], ["_test_c", Vector3(0, 0, -22)]]:
		var at: Vector3 = spawn + row[1]
		var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
		entries.append({"id": row[0], "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
	entries.append({"id": "_test_f", "home": "base:houseboat", "at": [spawn.x, spawn.z + 24.0], "yaw": 90, "height": FLOAT_HEIGHT})
	var stood := true
	for e in entries:
		stood = stood and homes.place(e) == ""
	Net.share("homecheck_places", entries)

	# The guest's record from an earlier session: it holds A.
	var guest_key := WorldSave.key_for(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(main.world_save.data["world"])))
	main.world_save.data["players"][guest_key] = {"seen": "2026-12-01", "home": "_test_a"}
	main.world_save.changed()

	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node3D = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null or not stood:
		_check(false, "the places stood (%s) and a guest joined (%s)" % [stood, guest != null])
		_end()
		return
	var gid: int = guest.peer_id

	# K1: the guest came back to A.
	await _until(func(): return homes.is_inside("_test_a", guest.global_position), 8.0)
	_check(homes.is_inside("_test_a", guest.global_position) and main.world_save.keys.get(gid, "") == guest_key, "K1 the guest joined and is inside A, its home from before, as the host sees it (%s)" % _where(guest.global_position, "_test_a"))
	var told = await _step("joined")
	_check(told is Dictionary and told.get("inside", false), "K1 on the guest's machine: it started inside A (%s)" % _said(told, "where"))

	# K2: the guest is told who holds what.
	told = await _step("see")
	_check(told is Dictionary and int(told.get("_test_a", -9)) == gid and int(told.get("_test_b", -9)) == homes.FREE and int(told.get("_test_c", -9)) == homes.FREE, "K2 the guest is told A is its own (%s, it is %d), B and C free (%s, %s)" % [_said(told, "_test_a"), gid, _said(told, "_test_b"), _said(told, "_test_c")])

	# K3: the host takes B at its door, by holding the use key.
	await _hold_at(me, "_test_b")
	var host_rec: Dictionary = main.world_save.record(1)
	_check(homes.state_of("_test_b") == 1 and host_rec.get("home", "") == "_test_b", "K3 the host held the use key at B's door: B is the host's (state %d, record's home %s)" % [homes.state_of("_test_b"), host_rec.get("home", "")])

	# K4: the guest tries B, by the key and then by a raw request.
	told = await _step("take_b")
	var g_rec: Dictionary = main.world_save.record(gid)
	_check(homes.state_of("_test_b") == 1 and not homes.owned(g_rec).has("_test_b") and homes.owned(g_rec) == ["_test_a"] and str(homes.last_answer.get(gid, "")) != "", "K4 a second player refused: B is still the host's (state %d), the guest holds %s, the host said \"%s\"" % [homes.state_of("_test_b"), homes.owned(g_rec), homes.last_answer.get(gid, "(nothing)")])

	# K5: the guest sees B taken.
	_check(told is Dictionary and int(told.get("state", -9)) == 1 and str(told.get("prompt", "")).begins_with("Taken (player 1)"), "K5 the guest sees B taken by player 1 (%s) and its prompt says \"%s\"" % [_said(told, "state"), _said(told, "prompt")])

	# K6: one each.
	await _hold_at(me, "_test_c")
	host_rec = main.world_save.record(1)
	_check(homes.state_of("_test_c") == 1 and homes.state_of("_test_b") == homes.FREE and homes.owned(host_rec) == ["_test_c"], "K6 one each: the host took C, B is free again (%d), the host holds %s" % [homes.state_of("_test_b"), homes.owned(host_rec)])

	# K7: dying, and coming back inside.
	var dead_ok := await _die(gid)
	_check(dead_ok and homes.is_inside("_test_a", guest.global_position), "K7 the guest died and came back inside A, as the host sees it (%s)" % _where(guest.global_position, "_test_a"))
	told = await _step("came_back")
	_check(told is Dictionary and told.get("inside", false), "K7 on the guest's machine: it came back inside A (%s)" % _said(told, "where"))
	dead_ok = await _die(1)
	_check(dead_ok and homes.is_inside("_test_c", me.global_position) and main.last_come_back.get("by", "") == "home", "K7 the host died and came back inside C (%s, answered by %s)" % [_where(me.global_position, "_test_c"), main.last_come_back.get("by", "?")])

	# Exercise map fallback on a map without eligible wake buildings.
	var wake := Hooks.get_node("base_wake_places")
	var normal: Dictionary = wake.places
	wake.places = {"died": {"blocks": []}, "busted": {"blocks": []}}
	# K8: the guest gives A up at its door; it comes back at the spawn.
	told = await _step("give_up")
	g_rec = main.world_save.record(gid)
	dead_ok = await _die(gid)
	var by: String = main.last_come_back.get("by", "?")
	_check(homes.state_of("_test_a") == homes.FREE and homes.owned(g_rec).is_empty() and dead_ok and by == "map", "K8 the guest held the use key at its own door: A is free (%d), it holds %s, and it came back from dying by the %s" % [homes.state_of("_test_a"), homes.owned(g_rec), by])

	# K9: the rules.
	Rules.set_value("base:homes_each", 0)
	await _hold_at(me, "_test_b")
	var off_b: int = homes.state_of("_test_b")
	var off_wake = homes.wake_of(1)
	Rules.set_value("base:homes_each", 1)
	Rules.set_value("base:home_respawn", 0)
	main.come_back_at(1, "died")
	var by_off: String = main.last_come_back.get("by", "?")
	Rules.set_value("base:home_respawn", 1)
	main.come_back_at(1, "died")
	var by_on: String = main.last_come_back.get("by", "?")
	_check(off_b == homes.FREE and off_wake == null and by_off == "map" and by_on == "home", "K9 homes_each 0: B not taken (%d), no wake point (%s); home_respawn 0: back by the %s, and 1 again: by the %s" % [off_b, off_wake, by_off, by_on])

	wake.places = normal
	# K10: afloat at its height; a place naming nothing refused.
	var f_y: float = (homes.places["_test_f"]["node"] as Node3D).global_position.y
	var bad: String = homes.place({"id": "_test_x", "home": "base:no_such_home", "at": [0, 0]})
	_check(absf(f_y - FLOAT_HEIGHT) < 0.001 and bad != "" and not homes.places.has("_test_x"), "K10 F stands at %.3f m (asked %.2f); a place naming a home nobody has: \"%s\"" % [f_y, FLOAT_HEIGHT, bad])

	Net.share("homecheck", {"step": "done", "n": 999})
	await _wait(0.5)
	_end()


## The host's own body walked to a door (put there) and the use key held past the hold.
func _hold_at(me: Node3D, pid: String) -> void:
	me.teleport(_door_spot(pid))
	await _wait(0.4)
	Input.action_press("use")
	await _wait(1.3)
	Input.action_release("use")
	await _wait(0.3)


## Where a body stands to be at a place's door: on the floor of the deck, in front of it.
func _door_spot(pid: String) -> Vector3:
	var door: Node3D = homes.places[pid]["door"]
	return door.global_position + door.global_transform.basis * Vector3(0, -0.95, 1.0)


func _die(peer: int) -> bool:
	var p: Node = main.players.get_node_or_null(str(peer))
	main.combat.damage(p, 1000.0)
	var dead: bool = main.combat.is_dead(peer)
	await _until(func(): return not main.combat.is_dead(peer), float(Rules.get_value("base:respawn_time", 3.0)) + 4.0)
	await _wait(1.0)
	return dead and not main.combat.is_dead(peer)


func _where(at: Vector3, pid: String) -> String:
	var wake: Node3D = homes.places[pid]["wake"]
	return "%.2f m from its wake point" % at.distance_to(wake.global_position)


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
	Net.share("homecheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("homecheck_places"):
		await get_tree().physics_frame
	for e in Net.shared["homecheck_places"]:
		homes.place(e)
	var me: Node3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("homecheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"joined", "came_back":
				await _until(func(): return homes.is_inside("_test_a", me.global_position), 6.0)
				report = {"inside": homes.is_inside("_test_a", me.global_position), "where": _where(me.global_position, "_test_a")}
			"see":
				for pid in ["_test_a", "_test_b", "_test_c"]:
					report[pid] = homes.state_of(pid)
			"take_b":
				await _guest_hold(me, "_test_b")
				report["prompt"] = homes._prompt.text          # (read while still at the door)
				homes.request_take.rpc_id(1, "_test_b")        # as a changed game would: asked anyway
				await _wait(0.6)
				report["state"] = homes.state_of("_test_b")
			"give_up":
				await _guest_hold(me, "_test_a")
				report["state"] = homes.state_of("_test_a")
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


func _guest_hold(me: Node3D, pid: String) -> void:
	me.global_position = _door_spot(pid)          # (the guest moves its own body)
	me.velocity = Vector3.ZERO
	await _wait(0.4)
	Input.action_press("use")
	await _wait(1.3)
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
	print("CHECK ", "ok" if ok else "FAIL", ": home, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: home, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("HOME: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
