extends Node
## Check: player homes, step H7, the berth (DEVLOG Iteration 216, S7 rule 6, Part 4 H7;
## core/home_berth.gd). Both copies run it, the host and one guest:
##     host:  -- --host --berth
##     guest: -- --join=127.0.0.1 --berth --player-secret=berth-guest
## The check stands two places of its own on the land near the spawn: B, the host's, and C, the
## guest's. Before the guest joins, the host writes the guest's record as an earlier session left it:
## C its home, and a blue sedan kept in C's bay. So the guest joining is the guest coming back.
##   J1  on joining again: a blue sedan stands in C's bay, on the host and on the guest's machine.
##   K1  kept: (the sedan is driven off by the host, a green pickup stood in the bay) the guest gets
##       into the pickup and out again in its own bay: the record now keeps a green pickup.
##   K2  a stranger: the host stands a van in C's bay and asks to keep it: refused, the record still
##       the pickup.
##   K3  someone else aboard: the host at the van's wheel, the guest asks to keep it: refused.
##   K4  blown up and asked back: the pickup is wrecked away from the bay; the guest at its empty bay
##       presses Use: a green pickup stands in the bay, seen on both machines.
##   K5  asked twice in a minute: the guest asks again at once: refused, still one pickup there.
##   K6  the motorboat: a sedan at C's mooring (it takes a boat) is refused; a motorboat there is kept.
##   K7  the motorboat blown up at the mooring and asked back: the wreck cleared, a motorboat stands
##       there, whole, seen on both machines.
## Break, on the host: `--berth-break=anyone` (anyone may keep: K2 must FAIL).

const WorldSave := preload("res://core/world_save.gd")
const GUEST_WORD := "berth-guest"
const CHECKS := 8
const BLUE := "2a6fdb"
const GREEN := "3c8d2f"

var main: Node
var homes: Node
var berth: Node
var failed := 0
var checks := 0


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.is_server():
		main.combat._fall_of.clear()            # (the check's teleports are not falls)


func run(m: Node) -> void:
	main = m
	homes = main.homes
	berth = main.home_berth
	if not multiplayer.is_server():
		await _guest()
		return
	berth.anyone = OS.get_cmdline_user_args().has("--berth-break=anyone")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:vehicle_fire", false)       # (a wreck that bursts would throw the players about)
	var me: Node3D = main.local_player()

	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var entries: Array = []
	for at in _level_spots(spawn):
		var g: float = main.ground(Vector3(at.x, 0.0, at.z)).y
		entries.append({"id": "_test_b" if entries.is_empty() else "_test_c", "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
		if entries.size() == 2:
			break
	var stood := entries.size() == 2           # (two level places found)
	for e in entries:
		stood = stood and homes.place(e) == ""
	Net.share("berthcheck_places", entries)

	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var host_key := str(main.world_save.keys.get(1, ""))
	if host_key != "":
		main.world_save.data["players"][host_key]["home"] = "_test_b"
	var guest_key := WorldSave.key_for(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(main.world_save.data["world"])))
	main.world_save.data["players"][guest_key] = {"seen": "2026-12-01", "home": "_test_c", "door": "open", "berths": {"bay": {"id": "base:sedan", "color": BLUE}}}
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
	var grec: Dictionary = main.world_save.data["players"][guest_key]
	var bay: Node3D = berth.mark_named("_test_c", "bay")
	var mooring: Node3D = berth.mark_named("_test_c", "mooring")

	# J1: on joining again, the kept sedan in the bay.
	await _until(func(): return berth.stood_count >= 1, 8.0)
	await _wait(1.5)
	var here := _in(bay)
	var told = await _step("see_bay")
	_check(berth.stood_count == 1 and _has(here, "base:sedan", BLUE) and told is Dictionary and _has(told.get("in", []), "base:sedan", BLUE), "J1 the guest joined again: in C's bay on the host %s, on the guest's machine %s (a sedan, %s, wanted)" % [str(here), _said(told, "in"), BLUE])

	# K1: kept, by getting out in the bay.
	var sedan: Node = berth.stood.get("_test_c/bay")
	if is_instance_valid(sedan):
		_move(sedan, bay.global_position + Vector3(0, 0.6, 40.0))
	await _wait(0.6)
	var pickup: Node = main.spawn_entity({"id": "base:pickup", "xform": _xf(bay, 0.6), "color": "#" + GREEN})
	await _wait(1.2)
	Net.share("berthcheck_vehicle", str(pickup.name))
	told = await _step("in_out")
	await _wait(0.6)
	var kept: Dictionary = berth.berths_of(grec).get("bay", {})
	_check(berth.kept_count == 1 and kept.get("id", "") == "base:pickup" and kept.get("color", "") == GREEN and told is Dictionary and told.get("was_in", false), "K1 the guest got into the pickup (%s; the guest's report %s) and out again in its own bay: kept %d, the record's bay %s; the host said \"%s\"" % [_said(told, "was_in"), str(told), berth.kept_count, str(kept), berth.last_answer.get(gid, "(nothing)")])

	# K2: a stranger asks to keep a van in C's bay.
	_move(pickup, bay.global_position + Vector3(0, 0.6, -40.0))
	var van: Node = main.spawn_entity({"id": "base:van", "xform": _xf(bay, 0.6)})
	await _wait(1.2)
	me.teleport(bay.global_position + Vector3(2.2, 0.3, 0))
	await _wait(0.5)
	berth.request_keep.rpc_id(1, "_test_c", "bay", str(van.name))
	await _wait(0.5)
	kept = berth.berths_of(grec).get("bay", {})
	_check(kept.get("id", "") == "base:pickup" and berth.last_answer.get(1, "") != "", "K2 the host, a stranger, asked to keep a van in C's bay: \"%s\"; the guest's bay still %s (a pickup wanted)" % [berth.last_answer.get(1, "(nothing)"), str(kept)])

	# K3: someone else aboard.
	berth.anyone = false                     # (the break is K2's; K3 asks the owner's question)
	me.set("pending_vehicle", van)      # as E does (item 802)
	van.request_enter.rpc_id(1)
	await _until(func(): return int(van.driver_id) == 1, 3.0)
	var at_wheel: bool = int(van.driver_id) == 1
	Net.share("berthcheck_vehicle", str(van.name))
	told = await _step("raw_keep")
	await _wait(0.4)
	var aboard_said := str(berth.last_answer.get(gid, ""))
	kept = berth.berths_of(grec).get("bay", {})
	van.request_exit.rpc_id(1)
	await _wait(0.4)
	_check(at_wheel and aboard_said != "" and kept.get("id", "") == "base:pickup", "K3 the host at the van's wheel (%s), the guest asked to keep it: \"%s\"; the bay still %s" % [at_wheel, aboard_said, str(kept)])
	van.queue_free()
	me.teleport(homes.out_of("_test_b") + Vector3(0, 0, 3.0))
	await _wait(0.6)

	# K4: blown up and asked back.
	pickup.hurt(99999.0, 1, {})
	await _wait(0.5)
	var wrecked: bool = bool(pickup.wrecked)
	var stood_before: int = berth.stood_count
	told = await _step("call_bay")
	await _wait(1.2)
	here = _in(bay)
	told = await _step("see_bay")
	_check(wrecked and berth.stood_count == stood_before + 1 and _whole(here, "base:pickup", GREEN) == 1 and told is Dictionary and _has(told.get("in", []), "base:pickup", GREEN), "K4 the pickup wrecked away from the bay (%s); the guest pressed Use at its empty bay (\"%s\"): in the bay on the host %s, on the guest's machine %s" % [wrecked, berth.last_answer.get(gid, "(nothing)"), str(here), _said(told, "in")])

	# K5: asked twice in a minute.
	await _wait(1.1)
	told = await _step("raw_call_bay")
	await _wait(0.6)
	var twice_said := str(berth.last_answer.get(gid, ""))
	here = _in(bay)
	_check(twice_said.begins_with("Once a minute") and berth.stood_count == stood_before + 1 and _whole(here, "base:pickup", GREEN) == 1, "K5 the guest asked again at once: \"%s\"; stood %d, in the bay %s (the guest, as the host sees it, %s from the bay, in a vehicle %s)" % [twice_said, berth.stood_count, str(here), str(guest.global_position - bay.global_position), guest.get("vehicle") != null])

	# K6: the mooring takes a boat.
	var wrong: Node = main.spawn_entity({"id": "base:sedan", "xform": _xf(mooring, 0.6)})
	await _wait(1.2)
	Net.share("berthcheck_vehicle", str(wrong.name))
	told = await _step("raw_keep_mooring")
	await _wait(0.4)
	var wrong_said := str(berth.last_answer.get(gid, ""))
	var after_wrong: bool = not berth.berths_of(grec).has("mooring")
	wrong.queue_free()
	await _wait(0.3)
	var boat: Node = main.spawn_entity({"id": "base:motorboat", "xform": _xf(mooring, 0.3)})
	await _wait(1.2)
	Net.share("berthcheck_vehicle", str(boat.name))
	told = await _step("raw_keep_mooring")
	await _wait(0.4)
	var moored: Dictionary = berth.berths_of(grec).get("mooring", {})
	_check(wrong_said != "" and after_wrong and moored.get("id", "") == "base:motorboat" and berth.berths_of(grec).get("bay", {}).get("id", "") == "base:pickup", "K6 a sedan at C's mooring refused (\"%s\"); a motorboat kept (\"%s\"): the record's mooring %s, its bay still a pickup" % [wrong_said, berth.last_answer.get(gid, "(nothing)"), str(moored)])

	# K7: the motorboat blown up at its mooring and asked back.
	boat.hurt(99999.0, 1, {})
	await _wait(0.5)
	var boat_wrecked: bool = bool(boat.wrecked)
	told = await _step("raw_call_mooring")
	await _wait(1.2)
	here = _in(mooring)
	told = await _step("see_mooring")
	_check(boat_wrecked and not is_instance_valid(boat) and _whole(here, "base:motorboat", "") == 1 and here.size() == 1 and told is Dictionary and _has(told.get("in", []), "base:motorboat", ""), "K7 the motorboat wrecked at its mooring (%s), asked back (\"%s\"): the wreck gone (%s); at the mooring on the host %s, on the guest's machine %s" % [boat_wrecked, berth.last_answer.get(gid, "(nothing)"), not is_instance_valid(boat), str(here), _said(told, "in")])

	Net.share("berthcheck", {"step": "done", "n": 999})
	await _wait(0.5)
	_end()


## Places near the spawn where the ground is level under the home, its door, its bay and its mooring
## (a quay edge or a drop beside the spawn would let the guest fall, and the berth would be missed).
func _level_spots(spawn: Vector3) -> Array:
	var out: Array = []
	for off in [Vector3(18, 0, 0), Vector3(-18, 0, 0), Vector3(0, 0, 20), Vector3(0, 0, -20), Vector3(18, 0, 20), Vector3(-18, 0, 20), Vector3(18, 0, -20), Vector3(-18, 0, -20), Vector3(36, 0, 0), Vector3(-36, 0, 0), Vector3(0, 0, 40), Vector3(0, 0, -40)]:
		var at: Vector3 = spawn + off
		var g: float = main.ground(Vector3(at.x, 0.0, at.z)).y
		var level := true
		for d in [Vector3(-5.5, 0, 3), Vector3(-5.5, 0, -1), Vector3(-3.4, 0, 3), Vector3(4, 0, 0), Vector3(4, 0, 2.6), Vector3(0, 0, 6.5), Vector3(0, 0, -7)]:
			var p: Vector3 = at + d
			if absf(main.ground(Vector3(p.x, 0.0, p.z)).y - g) > 0.5:
				level = false
		if level and (out.is_empty() or out[0].distance_to(at) > 25.0):
			out.append(at)
	return out


func _xf(mark: Node3D, lift: float) -> Transform3D:
	var at: Vector3 = mark.global_position
	at.y = main.ground(Vector3(at.x, 0.0, at.z)).y + lift
	return Transform3D(mark.global_basis.orthonormalized(), at)


func _move(v: Node, at: Vector3) -> void:
	var g: float = main.ground(Vector3(at.x, 0.0, at.z)).y
	v.global_transform = Transform3D(v.global_basis, Vector3(at.x, g + 0.6, at.z))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO


## What stands in a berth on this machine: [id, colour, wrecked] for each vehicle.
func _in(mark: Node3D) -> Array:
	var out: Array = []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.is_queued_for_deletion():
			continue
		var d: Vector3 = v.global_position - mark.global_position
		if Vector2(d.x, d.z).length() <= 4.0 and absf(d.y) < 4.0:
			var data = v.get_meta("data", {}) if v.has_meta("data") else {}
			var c := str(data.get("color", "")) if data is Dictionary else ""
			out.append([str(v.def_id), Color.from_string(c, Color.BLACK).to_html(false) if c != "" else "", bool(v.wrecked)])
	return out


## One whole vehicle of this kind (and colour, "" any) in the list.
func _has(list, id: String, color: String) -> bool:
	return list is Array and _whole(list, id, color) >= 1


func _whole(list: Array, id: String, color: String) -> int:
	var n := 0
	for e in list:
		if e is Array and e.size() >= 3 and e[0] == id and (color == "" or e[1] == color) and not e[2]:
			n += 1
	return n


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
	Net.share("berthcheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("berthcheck_places"):
		await get_tree().physics_frame
	for e in Net.shared["berthcheck_places"]:
		homes.place(e)
	var me: CharacterBody3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("berthcheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		var bay: Node3D = berth.mark_named("_test_c", "bay")
		var mooring: Node3D = berth.mark_named("_test_c", "mooring")
		var v: Node = main.entities.get_node_or_null(str(Net.shared.get("berthcheck_vehicle", "")))
		match step:
			"see_bay":
				report = {"in": _in(bay)}
			"see_mooring":
				report = {"in": _in(mooring)}
			"in_out":
				if v != null:
					await _go(me, v.global_position + v.global_basis.x * -1.6 + Vector3(0, 0.2, 0))
					report["reach"] = snappedf(v.reach_from(me.global_position), 0.01)
					me._use()
					await _until(func(): return me.get("vehicle") != null, 3.0)
					report["was_in"] = me.get("vehicle") == v
					report["driver"] = int(v.driver_id)
					report["pending"] = me.get("pending_vehicle") == v
					if me.get("vehicle") != null:
						await _wait(0.5)
						me._use()
						await _wait(0.6)
				await _go(me, homes.out_of("_test_c") + Vector3(0, 0, 3.0))
			"raw_keep":
				await _go(me, bay.global_position + Vector3(2.2, 0.3, 0))
				if v != null:
					berth.request_keep.rpc_id(1, "_test_c", "bay", str(v.name))
				await _wait(0.4)
			"call_bay":
				await _go(me, bay.global_position + Vector3(2.2, 0.3, 0))
				await _wait(0.3)
				report["prompt"] = berth._prompt.text
				await _press()
				await _wait(0.4)
			"raw_call_bay":
				berth.request_call.rpc_id(1, "_test_c", "bay")
				await _wait(0.4)
			"raw_keep_mooring":
				await _go(me, mooring.global_position + Vector3(0, 0.3, 2.6))
				if v != null:
					berth.request_keep.rpc_id(1, "_test_c", "mooring", str(v.name))
				await _wait(0.4)
			"raw_call_mooring":
				await _go(me, mooring.global_position + Vector3(0, 0.3, 2.6))
				berth.request_call.rpc_id(1, "_test_c", "mooring")
				await _wait(0.4)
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
	print("CHECK ", "ok" if ok else "FAIL", ": berth, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: berth, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("BERTH: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
