extends Node
## Check: where a player comes back (player homes, DEVLOG Iteration 216, S6 and H2). Both
## copies run it, the host and one guest:
##     host:  -- --host --comeback
##     guest: -- --join=127.0.0.1 --comeback
## main.come_back_at(peer, why) decides it for joining, dying and an arrest: the hook
## "player_comes_back" first, then the player's home (none yet), then the map's spawn. The host
## listens to the hook from the start, so it answers for the guest's joining too, and ends with
## COMEBACK: PASS or FAIL.
##   C1 the guest joins where the hook said: its body (moved by the guest's own machine, as the
##      host sees it) within 1 m of the hook's place, and the guest's machine says the same.
##   C2 the guest dies and comes back where the hook said, whole.
##   C3 the hook says nothing: the guest dies and comes back at the map's spawn (as before).
##   C4 an arrest asks the same question ("busted"), and gets the hook's answer.
##   C5 an answer given as [x, y, z] is taken; one that is not a place (a word, NaN) is not, and
##      the map's spawn is used.
##   C6 with no hook at all, come_back_at gives the map's spawn on the ground, for every reason.
## `--comeback-blind` on the host: come_back_at does not ask the hook (main._come_back_blind):
## C1, C2, C4 and C5 must FAIL.

const JOIN_OFF := Vector3(14.0, 0.0, -9.0)      # from the map's spawn: where the guest is to join
const DIED_OFF := Vector3(-11.0, 0.0, 13.0)     # ...and to come back after dying
const BUST_OFF := Vector3(6.0, 0.0, 17.0)       # ...and after an arrest (asked directly)

var main: Node
var failed := 0
var checks := 0
var answer_mode := "place"      # what the hook answers: "place", "array", "word", "nan", "none"
var asked: Array = []           # [id, why] for each time the hook was asked


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--return-check="):
			await _return_check(arg.get_slice("=", 1))
			return
	if not multiplayer.is_server():
		await _guest()
		return
	# Listen before anybody joins: the guest's joining asks the hook too.
	Hooks.on("player_comes_back", _answer)
	main._come_back_blind = OS.get_cmdline_user_args().has("--comeback-blind")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null:
		_check(false, "a guest joined (none in 60 s)")
		_end()
		return
	var gid: int = guest.peer_id
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:wake_places", 0)    # item 703: the wake places stay quiet; only this check answers

	# C1: the guest joined at the hook's place. Give its machine a moment to send its body.
	var join_at := _place(JOIN_OFF)
	Net.share("comeback", {"step": "join", "at": [join_at.x, join_at.y, join_at.z]})
	await _wait(2.0)
	var d1: float = _flat(guest.global_position, join_at)
	_check(asked.has([gid, "join"]) and d1 < 1.0, "C1 the guest joined where the hook said (asked: %s; %.2f m from it, as the host sees the guest's own body)" % [asked.has([gid, "join"]), d1])
	var told = await _guest_says("join")
	_check(told is Dictionary and float(told.get("off", 99.0)) < 1.0, "C1 on the guest's machine: it started %s m from the hook's place" % ("?" if not told is Dictionary else "%.2f" % float(told.get("off", 99.0))))

	# C2: dies, comes back at the hook's place, whole.
	var died_at := _place(DIED_OFF)
	main.combat.damage(guest, 1000.0)
	var dead: bool = main.combat.is_dead(gid)
	await _until(func(): return not main.combat.is_dead(gid), float(Rules.get_value("base:respawn_time", 3.0)) + 4.0)
	await _wait(1.0)
	var d2: float = _flat(guest.global_position, died_at)
	_check(dead and asked.has([gid, "died"]) and d2 < 1.0 and is_equal_approx(main.combat.health_of(gid), main.combat.max_health()), "C2 died (%s) and came back where the hook said (%.2f m from it), whole" % [dead, d2])

	# C3: the hook says nothing: the map's spawn, as before homes.
	answer_mode = "none"
	var spawn := _place(Vector3.ZERO)
	main.combat.damage(guest, 1000.0)
	await _wait(0.2)
	await _until(func(): return not main.combat.is_dead(gid), float(Rules.get_value("base:respawn_time", 3.0)) + 4.0)
	await _wait(1.0)
	var d3: float = _flat(guest.global_position, spawn)
	_check(d3 < 4.0 and main.last_come_back.get("by", "") == "map", "C3 with no answer the guest came back at the map's spawn (%.2f m from it; answered by %s)" % [d3, main.last_come_back.get("by", "?")])

	# C4: an arrest asks the same question.
	answer_mode = "place"
	var b: Vector3 = main.come_back_at(gid, "busted")
	_check(asked.has([gid, "busted"]) and b.distance_to(_place(BUST_OFF)) < 0.01, "C4 an arrest gets the hook's answer (%.2f m from it)" % b.distance_to(_place(BUST_OFF)))

	# C5: an answer as [x, y, z] is taken; a word or NaN is not.
	answer_mode = "array"
	var a: Vector3 = main.come_back_at(gid, "died")
	answer_mode = "word"
	var w: Vector3 = main.come_back_at(gid, "died")
	answer_mode = "nan"
	var n: Vector3 = main.come_back_at(gid, "died")
	_check(a.distance_to(_place(DIED_OFF)) < 0.01 and w.distance_to(spawn) < 0.01 and n.distance_to(spawn) < 0.01, "C5 [x, y, z] taken (%.2f m off); a word (%.2f m from the spawn) and NaN (%.2f m) not" % [a.distance_to(_place(DIED_OFF)), w.distance_to(spawn), n.distance_to(spawn)])

	# C6: nobody answers: the map's spawn on the ground, for every reason; joining a step or two from it.
	answer_mode = "none"
	var all_map := true
	var worst := 0.0
	var raw_y := float(main.map.get("spawn", [0, 1, 6])[1])
	for why in ["died", "busted", "join"]:
		var at: Vector3 = main.come_back_at(gid, why)
		var d := _flat(at, spawn)
		worst = maxf(worst, d)
		var on_ground: bool = absf(at.y - main.ground(Vector3(at.x, raw_y, at.z)).y) < 0.01
		all_map = all_map and main.last_come_back.get("by", "") == "map" and on_ground and d < (3.0 if why == "join" else 0.01)
	_check(all_map, "C6 no answer: the map's spawn on the ground for dying, an arrest and joining (worst %.2f m from it, joining may be 2.8)" % worst)

	Net.share("comeback", {"step": "done"})
	await _wait(0.5)
	_end()


## The hook's listener (host).
func _answer(info: Dictionary) -> void:
	asked.append([int(info.id), str(info.why)])
	var off: Vector3 = {"join": JOIN_OFF, "died": DIED_OFF, "busted": BUST_OFF}.get(str(info.why), Vector3.ZERO)
	match answer_mode:
		"place":
			info["at"] = _place(off)
		"array":
			var p := _place(off)
			info["at"] = [p.x, p.y, p.z]
		"word":
			info["at"] = "the pub"
		"nan":
			info["at"] = Vector3(NAN, 0, 0)


## The map's spawn moved by off, on the ground: the hook's places (a real place to stand, so
## nothing falls and the distance says where the player was put).
func _place(off: Vector3) -> Vector3:
	var s: Array = main.map.get("spawn", [0, 1, 6])
	return main.ground(Vector3(float(s[0]), float(s[1]), float(s[2])) + off)


## What the guest's machine said about a step: it sends it to the host with guest_says (this node
## is "ComeBack" under main on both machines, so the call finds it).
var _from_guest: Dictionary = {}


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _guest_says(step: String) -> Variant:
	await _until(func(): return _from_guest.has(step), 5.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var started: Vector3 = me.global_position        # where this machine put its own body
	var step := {}
	while true:
		step = Net.shared.get("comeback", {})
		if step is Dictionary and step.get("step", "") != "":
			break
		await get_tree().physics_frame
	if step.get("step", "") == "join":
		var at: Array = step["at"]
		var off := Vector2(started.x - float(at[0]), started.z - float(at[2])).length()
		print("COMEBACK guest: started %.2f m from the hook's place" % off)
		guest_says.rpc_id(1, "join", {"off": off})
	while str(Net.shared.get("comeback", {}).get("step", "")) != "done":
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		await _wait(0.25)
	get_tree().quit()


# NAM-140. The two starts share only the world and the check's own measurements.
const ROAD := Vector3(0, 0, 48)
const GUEST_ROAD := Vector3(0, 0, 30)
const GUN := "base:pistol"
const CAR := "base:sedan"
const PAINT := "#276fb1"


func _return_check(step: String) -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var save: Node = main.world_save
	var folder: String = save.folder
	if multiplayer.is_server() and (not save.keep or not folder.begins_with("user://worlds/_return_")):
		_finish_return(step, false, "use a scratch world")
		return
	var me: Node = main.local_player()
	var path := folder + "expect.json"
	match step:
		"save":
			me.teleport(main.ground(ROAD + Vector3.UP))
			me.weapon = GUN
			await _wait(2.0)
			var car: Node = main.spawn_entity({"id": CAR, "color": PAINT,
				"xform": Transform3D(Basis(), me.global_position + Vector3.UP)})
			me._get_in(car, false)
			await _wait(2.0)
			var at: Vector3 = car.global_position
			var ok: bool = me.vehicle == car and car.driver_id == 1 and me.weapon == GUN
			ok = ok and save.finish_for_title()
			var file := FileAccess.open(path, FileAccess.WRITE)
			if file != null:
				file.store_string(JSON.stringify([at.x, at.y, at.z]))
				file.close()
			_finish_return(step, ok and file != null, "at the wheel at %s" % at)
		"load":
			var coords = JSON.parse_string(FileAccess.get_file_as_string(path))
			if not coords is Array or coords.size() != 3:
				_finish_return(step, false, "missing the first start's measurements")
				return
			var at := Vector3(coords[0], coords[1], coords[2])
			await _wait(5.0)
			var distance := _flat(me.global_position, at)
			var cars := _return_cars(me)
			var ok: bool = distance < 1.0 and me.is_on_floor() and me.weapon == GUN
			ok = ok and cars.size() == 1 and cars[0].get_meta("data").get("color") == PAINT
			if ok:
				ok = await _fallback_checks(me)
			save.keep = false
			_finish_return(step, ok, "%.2f m from the car's place, floor %s, hand %s, nearby sedans %d" %
				[distance, me.is_on_floor(), me.weapon, cars.size()])
		"host":
			await _return_host()
		"leave", "rejoin":
			await _return_guest(step, me)
		_:
			_finish_return(step, false, "unknown step")


func _fallback_checks(me: Node) -> bool:
	var rec: Dictionary = main.world_save.record(1)
	var original: Dictionary = rec.get("come_back", {})
	var ok := true
	for bad in [[1000000, 0, 0], [1200, 50, -3000], ["bad", 0, 0]]:
		rec["come_back"] = {"at": bad}
		main.come_back_at(1, "join")
		var fallback: bool = main.last_come_back.by == "map"
		print("RETURN fallback ", bad, ": ", main.last_come_back.by)
		ok = ok and fallback
	rec["come_back"] = original
	Rules.set_value("base:come_back", false)
	main.come_back_at(1, "join")
	ok = ok and main.last_come_back.by == "map"
	print("RETURN disabled: ", main.last_come_back.by)
	var usual := {}
	for why in ["busted", "died"]:
		usual[why] = main.come_back_at(1, why)
	Rules.set_value("base:come_back", true)
	for why in ["busted", "died"]:
		var same: bool = main.come_back_at(1, why) == usual[why]
		ok = ok and same
		print("RETURN ", why, ": usual place ", same)
	# A second answer with the same car already nearby must leave just one.
	main.come_back_at(1, "join")
	await _wait(0.5)
	ok = ok and _return_cars(me).size() == 1
	print("RETURN repeat: ", _return_cars(me).size(), " sedan")
	# A new solid over the saved feet should send the player to the usual start.
	var blocked: Vector3 = main.ground(ROAD + Vector3(0, 0, 10))
	main.spawn_entity({"id": "base:dumpster", "frozen": true, "xform": Transform3D(Basis(), blocked + Vector3.UP * 0.7)})
	rec["come_back"] = {"at": [blocked.x, blocked.y, blocked.z]}
	await get_tree().physics_frame
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	print("RETURN blocked: ", main.last_come_back.by)
	ok = ok and main.last_come_back.by == "map" and _flat(me.global_position, Vector3(0, 0, 6)) < 4.0
	return ok


func _return_cars(me: Node) -> Array:
	var cars := []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.def_id == CAR and _flat(v.global_position, me.global_position) < 7.0:
			cars.append(v)
	return cars


func _return_host() -> void:
	var save: Node = main.world_save
	await _until(func(): return save.keys.size() == 2, 60.0)
	var first: Array = save.keys.keys()
	first.erase(1)
	if first.size() != 1:
		_finish_return("host", false, "no guest")
		return
	var key: String = save.keys[first[0]]
	var visitor: Node = main.players.get_node(str(first[0]))
	visitor.teleport.rpc_id(first[0], main.ground(GUEST_ROAD + Vector3.UP))
	await _until(func(): return not save.keys.has(first[0]), 30.0)
	var record: Dictionary = save.data.players.get(key, {})
	var kept: bool = record.has("come_back") and record.come_back.car.is_empty() and save.save()
	print("RETURN guest left")
	await _until(func(): return save.keys.size() == 2, 60.0)
	var peer = save.keys.find_key(key)
	if peer == null:
		_finish_return("host", false, "the guest did not return")
		return
	await _wait(5.0)
	var p: Node = main.players.get_node_or_null(str(peer))
	var ok: bool = kept and p != null and peer != first[0] and p.weapon == GUN
	ok = ok and _flat(p.global_position, GUEST_ROAD) < 1.0
	Net.share("return_checked", true)
	await _wait(0.5)
	save.keep = false
	_finish_return("host", ok, "guest record kept %s, same mark %s" % [kept, peer != 0])


func _return_guest(step: String, me: Node) -> void:
	if step == "leave":
		me.weapon = GUN
		await _wait(3.0)
	else:
		await _wait(5.0)
		await _until(func(): return Net.shared.get("return_checked", false), 10.0)
	var distance := _flat(me.global_position, GUEST_ROAD)
	var ok: bool = distance < 1.0 and me.is_on_floor() and me.weapon == GUN
	_finish_return(step, ok, "%.2f m from the sidewalk, floor %s, hand %s" % [distance, me.is_on_floor(), me.weapon])


func _finish_return(step: String, ok: bool, detail: String) -> void:
	print("RETURN ", step, ": ", "PASS" if ok else "FAIL", " (", detail, ")")
	get_tree().quit(0 if ok else 1)


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": come back, ", what)


func _end() -> void:
	if checks != 7:
		failed += 1
		print("CHECK FAIL: come back, %d verdicts, 7 expected (a step did not run)" % checks)
	print("COMEBACK: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
