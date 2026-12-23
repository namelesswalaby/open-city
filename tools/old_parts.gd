extends Node
## Check: when a player who was blown up comes back, is the old body gone? (walaby, 2026-12-21:
## "when you explode yourself you get extra body parts from the old body".) Both halves:
##     -- --host --oldparts --port=N               the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --oldparts --port=N     the guest, beside it
##     -- --host --oldparts --oldparts-solo        the host alone (the guest's half is skipped)
##     -- --host --oldparts --oldparts-late    the host blows itself up FIRST and lies dead; the guest, started
##                                             after the line "OLDPARTS late: waiting" prints, joins while the
##                                             pieces lie there; then the host comes back: none are left on either
##                                             copy and each shows one whole body (Iteration 923's owed half)
##     -- ... --oldparts-break                     made fault, on both copies: the old pieces stay; goes red
## At the map's spawn, where the dead come back, with the real blast (a grenade launcher's, at the feet):
##   bystander  a person blown apart first: their pieces must still lie there at the end (only the
##              player's own go)
##   host       the host's player blows themselves up, clicks to come back
##   guest      the guest's player blown up the same way, and clicks on their own machine
##   healed     the host's player loses a forearm and is healed to full: the lost one goes
## For each player, on each machine: the pieces of the old body are there while they lie dead (or
## the count below proves nothing), none are left a second after they are back, and the new body is
## whole. Pieces are found by watching the group "debris" for new ones, not by asking the figure.
## The last line is OLDPARTS: PASS or OLDPARTS: FAIL (n).

var main: Node
var combat: Node
var failed := 0
var solo := false
var _known: Dictionary = {}      # pieces already lying there (instance ids)
var _old: Array = []             # the pieces of the body watched now
var _report = null
var _blind_done := false


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if not multiplayer.is_server():
		_guest_half()
		return
	solo = OS.get_cmdline_user_args().has("--oldparts-solo")
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var guest_id := 0
	var late := OS.get_cmdline_user_args().has("--oldparts-late")
	if not solo and not late:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
		if not multiplayer.get_peers().is_empty():
			guest_id = multiplayer.get_peers()[0]
	await _wait(3.0)
	var spawn: Vector3 = main.come_back_at(1, "died")
	if late:
		await _late(spawn)
		return

	# Somebody else, blown apart beside it.
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), spawn + Vector3(7, 0.95, 0)), "path": [spawn + Vector3(7, 0.95, 0)], "transient": true})
	await _wait(0.5)
	await _watch(guest_id)
	combat.explode(someone.global_position + Vector3.DOWN * 0.8, {}, 0, "base:grenade_launcher")
	await _wait(0.5)
	var theirs := _new_pieces()
	_say(theirs.size() > 10, "bystander: blown apart, %d pieces" % theirs.size())

	await _blow_up(1, guest_id, spawn, "host")
	_say(_left(theirs) == theirs.size(), "bystander: their pieces still lie there, %d of %d" % [_left(theirs), theirs.size()])
	if guest_id != 0:
		await _blow_up(guest_id, guest_id, spawn, "guest")

	# A part lost and given back by a full heal, with no death between.
	await _watch(guest_id)
	var me: Node = main.local_player()
	var arm: Node3D = me.figure.parts.get("forearm_r")
	var at: Vector3 = arm.global_position + Vector3.DOWN * 0.1
	combat.damage(me, 60.0, 0, {"at": at, "from": at + Vector3(1, 0, 0), "dir": Vector3(-1, 0, 0), "weapon": "base:shotgun"})
	await _wait(0.5)
	var before := await _pieces_on(guest_id)
	_say(combat.lost_of(1).size() > 0 and combat.health_of(1) > 0.0, "healed: alive with %s off" % [combat.lost_of(1)])
	combat.heal(1)
	await _wait(1.0)
	_judge("healed", 1, before, await _pieces_on(guest_id), guest_id)

	print("OLDPARTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest_id != 0:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


## The host is dead and in pieces before the guest joins.
func _late(spawn: Vector3) -> void:
	var p: Node = main.players.get_node("1")
	Rules.set_value("base:respawn_on_click", true)        # (a tool's dead come back by themselves; this one waits to be asked, while the guest comes in)
	p.teleport(spawn)
	await _wait(2.0)
	await _watch(0)
	combat.explode(p.global_position + Vector3.UP * 0.1, {}, 1, "base:grenade_launcher")
	await _wait(1.0)
	_say(combat.is_dead(1) and p.figure.pulped, "late: the host blew themselves up and is dead")
	_gather()
	var lay := _left(_old)
	_say(lay > 10, "late: the old body's pieces lie there on the host (%d)" % lay)
	_say(multiplayer.get_peers().is_empty(), "late: no guest was in yet (start the guest after the line below prints)")
	print("OLDPARTS late: waiting")
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 150.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "late: a guest joined while the host lay dead (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty():
		get_tree().quit(1)
		return
	var guest_id: int = multiplayer.get_peers()[0]
	await _wait(5.0)
	var mid := await _pieces_on(guest_id)
	_say(combat.is_dead(1) and mid.has("guest"), "late: still dead, the guest answered")
	var seen := int(mid.get("guest", {}).get("pieces", -1))
	print("OLDPARTS late: the guest shows %d old pieces while the host lies dead; the host %d" % [seen, int(mid["host"]["pieces"])])
	_say(seen > 0, "late: the late guest sees pieces of the old body while the host lies dead (%d), so that none after is not just none ever" % seen)
	await _wait(float(Rules.get_value("base:respawn_time", 3.0)))
	p.ask_back()
	var asked := Time.get_ticks_msec()
	while combat.is_dead(1) and Time.get_ticks_msec() - asked < 8000:
		await get_tree().physics_frame
	await _wait(2.0)
	_say(not combat.is_dead(1), "late: the host came back")
	var after := await _pieces_on(guest_id)
	for where in ["host", "guest"]:
		if not after.has(where):
			_say(false, "late, on the %s: answered" % where)
			continue
		_say(int(after[where]["pieces"]) == 0, "late, on the %s: no piece of the old body is left (%d)" % [where, after[where]["pieces"]])
		var b: Dictionary = after[where]["bodies"].get(1, {})
		_say(int(b.get("parts", 0)) > 8 and int(b.get("missing", 1)) == 0 and int(b.get("figures", 0)) == 1 and int(b.get("limp", 1)) == 0, "late, on the %s: the host's player has one whole body (%s)" % [where, b])
	print("OLDPARTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	_end.rpc()
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


## Blow a player up at the spawn, have them come back, and count what is left on each machine.
func _blow_up(peer: int, guest_id: int, spawn: Vector3, what: String) -> void:
	var p: Node = main.players.get_node(str(peer))
	p.teleport.rpc_id(peer, spawn)
	var other := 1 if peer == guest_id else guest_id
	if other != 0:
		main.players.get_node(str(other)).teleport.rpc_id(other, spawn + Vector3(0, 0, 30))
	await _wait(2.0)
	combat.heal(peer)
	await _watch(guest_id)
	combat.explode(p.global_position + Vector3.UP * 0.1, {}, peer, "base:grenade_launcher")
	await _wait(1.0)
	_say(combat.is_dead(peer) and p.figure.pulped, "%s: blew themselves up and are dead" % what)
	var before := await _pieces_on(guest_id)
	await _wait(float(Rules.get_value("base:respawn_time", 3.0)))
	var asked := Time.get_ticks_msec()
	if peer == 1:
		p.ask_back()
	else:
		_click.rpc_id(peer)
	while combat.is_dead(peer) and Time.get_ticks_msec() - asked < 8000:
		await get_tree().physics_frame
	await _wait(1.0)
	_say(not combat.is_dead(peer), "%s: came back, %.1f m from where they blew up" % [what, p.global_position.distance_to(spawn)])
	_judge(what, peer, before, await _pieces_on(guest_id), guest_id)


func _judge(what: String, peer: int, before: Dictionary, after: Dictionary, guest_id: int) -> void:
	for where in ["host", "guest"]:
		if where == "guest" and guest_id == 0:
			continue
		if not before.has(where) or not after.has(where):
			_say(false, "%s, on the %s: answered" % [what, where])
			continue
		_say(int(before[where]["pieces"]) > 0, "%s, on the %s: the old body's pieces lay there first (%d)" % [what, where, before[where]["pieces"]])
		_say(int(after[where]["pieces"]) == 0, "%s, on the %s: pieces of the old body left once they are whole again: %d" % [what, where, after[where]["pieces"]])
		var b: Dictionary = after[where]["bodies"].get(peer, {})
		_say(int(b.get("parts", 0)) > 8 and int(b.get("missing", 1)) == 0 and int(b.get("figures", 0)) == 1 and int(b.get("limp", 1)) == 0,
				"%s, on the %s: one whole body (%s)" % [what, where, b])


## What this machine shows: the watched body's pieces still there, and each player's own body.
func _look_here() -> Dictionary:
	var bodies := {}
	for p in main.players.get_children():
		if p.get("figure") == null:
			continue
		var figures := 0
		for c in p.body_mesh.get_children():
			figures += int(c.get("parts") is Dictionary and not c.is_queued_for_deletion())
		var missing := 0
		for part_name in p.figure.def.get("parts", {}):
			missing += int(not p.figure.parts.has(part_name))
		bodies[int(p.peer_id)] = {"parts": p.figure.parts.size(), "missing": missing, "figures": figures, "limp": p._limp.bodies.size()}
	var n := _left(_old)
	if not multiplayer.is_server() and OS.get_cmdline_user_args().has("--oldparts-blind") and not _blind_done:
		n = 0            # made fault (guest only, once): it shows no pieces at the middle look
		_blind_done = true
	return {"pieces": n, "bodies": bodies}


## From now on a new loose piece belongs to the body watched.
func _watch(guest_id: int) -> void:
	_mark()
	if guest_id != 0:
		_mark_there.rpc_id(guest_id)
		await _wait(0.5)


func _mark() -> void:
	_old = []
	_known.clear()
	for p in get_tree().get_nodes_in_group("debris"):
		_known[p.get_instance_id()] = true


func _new_pieces() -> Array:
	var out: Array = []
	for p in get_tree().get_nodes_in_group("debris"):
		if not _known.has(p.get_instance_id()) and (p.has_meta("blood") or p.has_meta("chunk_of") or p.has_meta("paste")):
			out.append(p.get_instance_id())
	return out


func _left(ids: Array) -> int:
	var n := 0
	for id in ids:
		var p = instance_from_id(id)
		n += int(p != null and not p.is_queued_for_deletion())
	return n


## Counted on both machines: {"host": ..., "guest": ...}. A piece seen new here stays watched.
func _pieces_on(guest_id: int) -> Dictionary:
	_gather()
	var out := {"host": _look_here()}
	if guest_id != 0:
		_report = null
		_look.rpc_id(guest_id)
		var t := 0.0
		while _report == null and t < 10.0:
			await _wait(0.1)
			t += 0.1
		if _report != null:
			out["guest"] = _report
	return out


func _gather() -> void:
	for id in _new_pieces():
		if not _old.has(id):
			_old.append(id)


@rpc("authority", "reliable")
func _mark_there() -> void:
	_mark()


@rpc("authority", "reliable")
func _look() -> void:
	_gather()
	_answer.rpc_id(1, _look_here())


@rpc("any_peer", "reliable")
func _answer(out: Dictionary) -> void:
	_report = out


@rpc("authority", "reliable")
func _click() -> void:
	main.local_player().ask_back()


@rpc("authority", "reliable")
func _end() -> void:
	print("OLDPARTS guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	while not main.in_game:
		await get_tree().physics_frame
	print("OLDPARTS guest: in")
	var t := 0.0
	while t < 240.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("OLDPARTS guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("OLDPARTS %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
