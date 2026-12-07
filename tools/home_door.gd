extends Node
## Check: player homes, step H4, the door, the inside and the truce (DEVLOG Iteration 216, S7 rules 3
## and 4, Part 4 H4; core/home.gd, core/combat.gd). Both copies run it, the host and one guest:
##     host:  -- --host --homedoor
##     guest: -- --join=127.0.0.1 --homedoor --player-secret=homedoor-guest
## The check stands two places of its own on the land near the spawn (the map has no berths yet):
## D, the host's, and E, the guest's (a record written for the guest's secret before it joins, as an
## earlier session would have left it). Walking is real: the body's own move_and_slide, on the machine
## that moves it, at 4 m/s straight at the doorway.
##   V1  both doors start locked, on the host and as the guest is told.
##   V2  the guest, a stranger, walks at D's locked door on its own machine: it stops outside.
##   V3  the host, a stranger, walks at E's locked door: it stops outside.
##   V4  the guest's game ignores the door (it puts its body inside D): out within half a second, on
##       its own machine, and the host counted a putting-out.
##   V5  the host taps the use key at D's door: open, on the host and as the guest is told.
##   V6  open lets in: the guest walks in at D's door and is still inside a second later.
##   V7  the truce, from inside out: the host, outside, hurts the guest inside D: no harm (host and guest).
##   V8  the truce, from outside in: the guest, outside, hurts the host inside D: no harm.
##   V9  a town person's blow (blamed on nobody) on the host inside D still lands; and with both
##       outside, the host's blow on the guest lands (harm works; the truce is what stopped it).
##   V10 the owner locks D with the guest inside: the guest is put out (its own machine).
##   V11 the guest opens E (a tap at its door), the host walks in; the guest leaves the game: E locks
##       and the host is put out.
##   V12 the guest's prompt at E's door says it is the guest's own ("Your ...").
## Before V1 the host waits for E to be the guest's; if it never is (a guest started without
## --player-secret=homedoor-guest has a key of its own), that is one plain FAIL and the check ends
## (pool P30: it used to carry on and fail at V11 as if the door were broken).
## Breaks, on the host: `--homedoor-break=putout` (nobody is put out: V4, V10 and V11 must FAIL);
## `--homedoor-break=truce` (the truce not kept: V7 and V8 must FAIL).

const WorldSave := preload("res://core/world_save.gd")
const GUEST_WORD := "homedoor-guest"
const CHECKS := 12
const WALK := 4.0

var main: Node
var homes: Node
var failed := 0
var checks := 0


## Host: the check's own teleports read as falls to the fall watcher (it takes speed from heights),
## and a fall's harm would kill a body mid-check: its history is cleared every step.
func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.is_server():
		main.combat._fall_of.clear()


func run(m: Node) -> void:
	main = m
	homes = main.homes
	if not multiplayer.is_server():
		if not OS.get_cmdline_user_args().has("--player-secret=" + GUEST_WORD):
			print("HOMEDOOR guest: started without --player-secret=%s: the host's record cannot give it home E, and the host will FAIL" % GUEST_WORD)
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	homes.no_put_out = args.has("--homedoor-break=putout")
	homes.no_truce = args.has("--homedoor-break=truce")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)           # (the host's blows on the guest are crimes: no police in the way)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var me: Node3D = main.local_player()

	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var entries: Array = []
	for row in [["_test_d", Vector3(16, 0, 0)], ["_test_e", Vector3(-16, 0, 0)]]:
		var at: Vector3 = spawn + row[1]
		var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
		entries.append({"id": row[0], "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
	var stood := true
	for e in entries:
		stood = stood and homes.place(e) == ""
	Net.share("homedoorcheck_places", entries)

	# The host's record holds D; the guest's (from an earlier session) holds E.
	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var host_key := str(main.world_save.keys.get(1, ""))
	if host_key != "":
		main.world_save.data["players"][host_key]["home"] = "_test_d"
	var guest_key := WorldSave.key_for(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(main.world_save.data["world"])))
	main.world_save.data["players"][guest_key] = {"seen": "2026-12-01", "home": "_test_e"}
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
	await _until(func(): return homes.state_of("_test_e") == gid, 8.0)
	if homes.state_of("_test_e") != gid:
		# (P30: a guest started without the secret has a key of its own, so E stays "away" and V11
		# failed looking like a broken door. Said here, plainly, instead.)
		var key_ok: bool = str(main.world_save.keys.get(gid, "")) == guest_key
		_check(false, "the guest owns E (state %s, the guest is %d): its key is %s; start the guest with --player-secret=%s" % [homes.state_of("_test_e"), gid, "homedoor-guest's" if key_ok else "not homedoor-guest's", GUEST_WORD])
		_end()
		return
	await _wait(1.0)

	# V1: both doors locked.
	var told = await _step("see")
	_check(homes.locked_on_host("_test_d") and homes.locked_on_host("_test_e") and told is Dictionary and told.get("d", false) and told.get("e", false), "V1 both doors start locked: on the host D %s, E %s; the guest is told D %s, E %s" % [homes.locked_on_host("_test_d"), homes.locked_on_host("_test_e"), _said(told, "d"), _said(told, "e")])

	# V2: the guest walks at D's locked door.
	told = await _step("walk_d")
	_check(told is Dictionary and not told.get("inside", true) and float(told.get("moved", 0.0)) > 0.1, "V2 the guest walked at D's locked door on its own machine and stopped outside (inside %s, moved %s m, %s m short of the doorway)" % [_said(told, "inside"), _said(told, "moved"), _said(told, "short")])

	# V3: the host walks at E's locked door.
	var walked := await _walk(me, "_test_e")
	_check(not walked["inside"] and walked["moved"] > 0.1, "V3 the host walked at E's locked door and stopped outside (inside %s, moved %.2f m, %.2f m short of the doorway)" % [walked["inside"], walked["moved"], walked["short"]])

	# V4: the guest's game ignores the door.
	var before: int = homes.put_out_count
	told = await _step("jump_d")
	_check(told is Dictionary and told.get("out", false) and float(told.get("secs", 9.0)) <= 0.5 and homes.put_out_count > before, "V4 the guest put its body inside D, ignoring the door: out after %s s on its own machine (at most 0.5), the host put out %d" % [_said(told, "secs"), homes.put_out_count - before])

	# V5: the host opens D with a tap, then stands back on the deck, out of the guest's way.
	await _tap_at(me, "_test_d")
	me.teleport(_out_of("_test_d"))
	await _wait(0.5)
	told = await _step("see")
	_check(not homes.locked_on_host("_test_d") and told is Dictionary and not told.get("d", true), "V5 the host tapped the use key at D's door: open on the host (%s), and as the guest is told (%s); the host said \"%s\"" % [not homes.locked_on_host("_test_d"), not told.get("d", true) if told is Dictionary else "no answer", homes.last_answer.get(1, "(nothing)")])

	# V6: open lets in.
	told = await _step("walk_d_in")
	await _wait(0.2)
	_check(told is Dictionary and told.get("inside", false) and told.get("still", false) and homes.is_inside("_test_d", guest.global_position), "V6 D open: the guest walked in (%s, moved %s m), was still inside a second later (%s), and the host sees it inside (%s)" % [_said(told, "inside"), _said(told, "moved"), _said(told, "still"), homes.is_inside("_test_d", guest.global_position)])

	# V7: the truce, from inside out. The host stands outside D; the guest is inside.
	me.teleport(_out_of("_test_d"))
	await _wait(0.4)
	main.combat.heal(gid)
	main.combat.heal(1)
	await _wait(0.3)
	var g_before: float = main.combat.health_of(gid)
	main.combat.damage(guest, 20.0, 1, {"from": me.global_position})
	var g_after: float = main.combat.health_of(gid)
	await _wait(0.4)
	told = await _step("health")
	_check(homes.is_inside("_test_d", guest.global_position) and is_equal_approx(g_after, g_before) and told is Dictionary and is_equal_approx(float(told.get("health", -1.0)), g_before), "V7 the truce, inside out: the host outside hurt the guest inside D: %.0f before, %.0f after on the host, %s on the guest's machine" % [g_before, g_after, _said(told, "health")])

	# V8: the truce, from outside in: the guest steps out, the host goes in.
	told = await _step("step_out_d")
	me.teleport(_wake_of("_test_d"))
	await _wait(0.5)
	var h_before: float = main.combat.health_of(1)
	main.combat.damage(me, 20.0, gid, {"from": guest.global_position})
	var h_after: float = main.combat.health_of(1)
	_check(homes.is_inside("_test_d", me.global_position) and not homes.is_inside("_test_d", guest.global_position) and is_equal_approx(h_after, h_before), "V8 the truce, outside in: the guest outside hurt the host inside D: %.0f before, %.0f after" % [h_before, h_after])

	# V9: a town person's blow still lands; and harm between two players outside lands.
	main.combat.damage(me, 20.0, 0, {"from": me.global_position + Vector3(1, 0, 0)})
	var h_town: float = main.combat.health_of(1)
	me.teleport(_out_of("_test_d") + Vector3(1.5, 0, 0))
	await _wait(0.4)
	var g_out: float = main.combat.health_of(gid)
	main.combat.damage(guest, 20.0, 1, {"from": me.global_position})
	var g_hit: float = main.combat.health_of(gid)
	_check(h_town < h_after - 1.0 and g_hit < g_out - 1.0, "V9 a town person's blow on the host inside D landed (%.0f to %.0f); the host's on the guest, both outside, landed (%.0f to %.0f)" % [h_after, h_town, g_out, g_hit])
	main.combat.heal(1)
	main.combat.heal(gid)

	# V10: the owner locks D with the guest inside.
	told = await _step("walk_d_in")
	var in_before: bool = told is Dictionary and told.get("inside", false)
	before = homes.put_out_count
	await _tap_at(me, "_test_d")
	print("HOMEDOOR note: V10 tap, the host %.2f m from D's door, health %.0f, body %s" % [me.global_position.distance_to((homes.places["_test_d"]["door"] as Node3D).global_position), main.combat.health_of(1), main.players.get_node_or_null("1") == me])
	told = await _step("put_out")
	_check(in_before and homes.locked_on_host("_test_d") and told is Dictionary and told.get("out", false) and homes.put_out_count > before, "V10 the owner locked D (%s) with the guest inside (%s): the guest is put out on its own machine (%s, after %s s), the host put out %d; the host was told \"%s\"" % [homes.locked_on_host("_test_d"), in_before, _said(told, "out"), _said(told, "secs"), homes.put_out_count - before, homes.last_answer.get(1, "(nothing)")])

	# V11: the guest opens E; the host walks in; the guest leaves the game.
	told = await _step("open_e")
	await _wait(0.3)
	var e_open: bool = not homes.locked_on_host("_test_e")
	walked = await _walk(me, "_test_e")
	var host_in: bool = walked["inside"]
	Net.share("homedoorcheck", {"step": "done", "n": 999})
	await _until(func(): return main.players.get_child_count() < 2, 10.0)
	var gone_at := Time.get_ticks_msec()
	await _until(func(): return not homes.is_inside("_test_e", me.global_position), 3.0)
	var secs := (Time.get_ticks_msec() - gone_at) / 1000.0
	_check(e_open and host_in and main.players.get_child_count() == 1 and homes.locked_on_host("_test_e") and not homes.is_inside("_test_e", me.global_position), "V11 the guest opened E (%s), the host walked in (%s); the guest left: E locked (%s), the host put out after %.2f s (out: %s)" % [e_open, host_in, homes.locked_on_host("_test_e"), secs, not homes.is_inside("_test_e", me.global_position)])

	# V12: what the guest last reported, if it reported a failure of its own.
	_check(_from_guest.has("open_e") and str(_from_guest["open_e"].get("prompt", "")).begins_with("Your "), "V12 the guest's prompt at its own door said \"%s\"" % (_from_guest.get("open_e", {}) as Dictionary).get("prompt", "(nothing)"))
	await _wait(0.3)
	_end()


## The body walked straight at a place's doorway from in front of it, with its own move_and_slide.
func _walk(body: CharacterBody3D, pid: String) -> Dictionary:
	var door: Node3D = homes.places[pid]["door"]
	var start := _door_spot(pid)
	if body.is_local and multiplayer.is_server():
		body.teleport(start)
	else:
		body.global_position = start
	body.velocity = Vector3.ZERO
	await _wait(0.4)
	var way: Vector3 = -door.global_basis.z
	way.y = 0.0
	way = way.normalized()
	body.set_physics_process(false)
	var from := body.global_position
	for i in int(Engine.physics_ticks_per_second * 1.5):
		body.velocity = way * WALK
		body.move_and_slide()
		await get_tree().physics_frame
	body.velocity = Vector3.ZERO
	body.set_physics_process(true)
	var at := body.global_position
	var to_door: Vector3 = door.global_position - at
	to_door.y = 0.0
	return {"inside": homes.is_inside(pid, at), "moved": snappedf(from.distance_to(at), 0.01), "short": snappedf(to_door.dot(way), 0.01)}


## The host's own body at a door, the use key tapped (pressed for less than the hold).
func _tap_at(me: Node3D, pid: String) -> void:
	me.teleport(_door_spot(pid))
	await _wait(0.4)
	Input.action_press("use")
	await _wait(0.15)
	Input.action_release("use")
	await _wait(0.4)


func _door_spot(pid: String) -> Vector3:
	var door: Node3D = homes.places[pid]["door"]
	return door.global_position + door.global_transform.basis * Vector3(0, -0.95, 1.0)


func _out_of(pid: String) -> Vector3:
	return homes.out_of(pid)


func _wake_of(pid: String) -> Vector3:
	return (homes.places[pid]["wake"] as Node3D).global_position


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
	Net.share("homedoorcheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("homedoorcheck_places"):
		await get_tree().physics_frame
	for e in Net.shared["homedoorcheck_places"]:
		homes.place(e)
	var me: CharacterBody3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("homedoorcheck", {})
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
				report = {"d": homes.is_locked("_test_d"), "e": homes.is_locked("_test_e")}
			"walk_d":
				report = await _walk(me, "_test_d")
			"walk_d_in":
				report = await _walk(me, "_test_d")
				await _wait(1.0)
				report["still"] = homes.is_inside("_test_d", me.global_position)
			"jump_d":
				me.global_position = _wake_of("_test_d")       # as a changed game would: through the locked door
				me.velocity = Vector3.ZERO
				report = await _time_out_of("_test_d", 0.0)
			"put_out":
				report = await _time_out_of("_test_d", 0.0)
			"health":
				report = {"health": main.combat.health_of(me.peer_id)}
			"step_out_d":
				me.global_position = _out_of("_test_d") + Vector3(-1.5, 0, 0)
				me.velocity = Vector3.ZERO
				await _wait(0.4)
			"open_e":
				me.global_position = _door_spot("_test_e")
				me.velocity = Vector3.ZERO
				await _wait(0.4)
				report["prompt"] = homes._prompt.text
				Input.action_press("use")
				await _wait(0.15)
				Input.action_release("use")
				await _wait(0.4)
				me.global_position = _out_of("_test_e") + Vector3(-2.0, 0, 0)     # (out of the host's way)
				await _wait(0.3)
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


## How long until this machine's body is out of a place (up to 3 s), counted from now.
func _time_out_of(pid: String, _from: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var t0 := Time.get_ticks_msec()
	await _until(func(): return not homes.is_inside(pid, me.global_position), 3.0)
	return {"out": not homes.is_inside(pid, me.global_position), "secs": snappedf((Time.get_ticks_msec() - t0) / 1000.0, 0.01)}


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
	print("CHECK ", "ok" if ok else "FAIL", ": homedoor, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: homedoor, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("HOMEDOOR: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
