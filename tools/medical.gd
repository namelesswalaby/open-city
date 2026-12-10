extends Node
## Check (item 434): a person's medical history, kept and shown on their card.
##     -- --host --medical --port=24611          (with a guest beside it)
##     -- --join=127.0.0.1 --medical --port=24611
##     -- --host --medical --medical-solo        (the host's verdicts only)
## A person of no nerve is put beside the host's player and the guest's, then shot in the left thigh
## (a pistol), cut on the right forearm (a knife) and struck on the chest with a bat until they go
## down. Then:
##   blank      before any of it, their card has no medical lines
##   host       the host's card for them (people.card_for) has "Shot in the left thigh.", "Cut on the
##              right forearm." and "Has been down once.", in body.json's "history" words
##   few        at most "most" lines, the worst first (down before the wounds)
##   cast       their cast record keeps the history, and their spawn data carries it, so it comes
##              back with them when they are put out again
##   guest      the guest asks the host (ask_about, as its card does) and gets the same lines
## --medical-break: nothing is written in the history (as before item 434): host, cast and guest fail.
## Ends with MEDICAL: PASS or FAIL.

const BodyHealth := preload("res://core/body_health.gd")

var main: Node
var combat: Node
var people: Node
var failed := 0
var solo := false
var _guest_report = null


func run(m: Node) -> void:
	main = m
	combat = m.combat
	solo = OS.get_cmdline_user_args().has("--medical-solo")
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if BodyHealth.unrecorded:
		print("MEDICAL with a fault made on purpose: nothing is written in the history")
	if not solo:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		print("MEDICAL a guest %s after %.1f s" % ["joined" if not multiplayer.get_peers().is_empty() else "did not join", waited])
	await _wait(2.0)
	people = Hooks.get_node_or_null("base_people")
	if people == null:
		_say(false, "the people script is running")
		_end_all()
		return
	var me: Node3D = main.local_player()
	var at: Vector3 = main.ground(me.global_position + Vector3(4, 0, 0)) + Vector3.UP * 0.95
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "nerve": 0.0, "temper": 0.0})
	await _wait(0.6)
	if someone == null or not is_instance_valid(someone):
		_say(false, "a person was put out")
		_end_all()
		return
	someone.nerve = 0.0
	someone.temper = 0.0
	if not multiplayer.get_peers().is_empty():
		var peer: int = multiplayer.get_peers()[0]
		var guest: Node = main.players.get_node_or_null(str(peer))
		if guest != null and guest.has_method("teleport"):
			guest.global_position = me.global_position + Vector3(0, 0, 3)
			guest.teleport.rpc_id(peer, guest.global_position)
	var blank: Array = people.card_for(someone, 1).get("medical", [])
	_say(blank.is_empty(), "blank: no medical lines before anything happened (%s)" % [blank])

	combat.damage(someone, 10.0, 0, {"at": _mid(someone, "thigh_l"), "weapon": "base:pistol"})
	await _frames(3)
	combat.damage(someone, 10.0, 0, {"at": _mid(someone, "forearm_r"), "weapon": "base:knife", "bleeds": {"rate": 2.0, "time": 8.0}})
	await _frames(3)
	var blows := 0
	while blows < 12 and is_instance_valid(someone) and not someone.dead and not someone.downed:
		combat.damage(someone, 12.0, 0, {"at": _mid(someone, "torso"), "weapon": "base:bat", "floors": true})
		blows += 1
		await _frames(3)
	var ok_body: bool = is_instance_valid(someone) and not someone.dead and someone.downed
	_say(ok_body, "the person went down, alive, after %d blows (history %s)" % [blows, someone.body.get("history") if is_instance_valid(someone) else "?"])
	await _wait(1.2)                # (the cast copies a history on its half-second turn)
	if not is_instance_valid(someone):
		_end_all()
		return

	var want: Array = _wanted()
	var lines: Array = people.card_for(someone, 1).get("medical", [])
	print("MEDICAL host's card: %s" % [lines])
	_say(_has_all(lines, want), "host: the card has %s" % [want])
	var most := int(BodyHealth.conf().get("history", {}).get("most", 4))
	_say(lines.size() <= most and (lines.is_empty() or lines[0] == want[2]), "few: at most %d lines, being down first (%d lines)" % [most, lines.size()])
	var who := int(someone.person)
	var kept: Variant = people.cast.get(who, {}).get("history")
	var data: Dictionary = people.spawn_data(who)
	_say(kept is Dictionary and int(kept.get("downed", 0)) >= 1 and _has_all(BodyHealth.history_lines(data.get("history")), want),
		"cast: the record keeps it and the spawn data brings it back (%s)" % [kept])

	if solo:
		print("MEDICAL guest: skipped (--medical-solo)")
	elif multiplayer.get_peers().is_empty():
		_say(false, "guest: a guest joined")
	else:
		_guest_report = null
		_ask.rpc_id(multiplayer.get_peers()[0], someone.get_path(), someone.global_position)
		var t := 0.0
		while _guest_report == null and t < 10.0:
			await _wait(0.25)
			t += 0.25
		var g: Array = _guest_report if _guest_report is Array else []
		print("MEDICAL guest's card: %s" % [g])
		_say(_guest_report != null and _has_all(g, want), "guest: the host's answer to the guest has the same lines")
	_end_all()


## The lines the card must have, in body.json's own words.
func _wanted() -> Array:
	var w: Dictionary = BodyHealth.conf().get("history", {})
	var names: Dictionary = w.get("parts", {})
	return [
		str(w.get("kinds", {}).get("bullet", "")).replace("{part}", str(names.get("thigh_l", "thigh l"))).replace("{times}", ""),
		str(w.get("kinds", {}).get("cut", "")).replace("{part}", str(names.get("forearm_r", "forearm r"))).replace("{times}", ""),
		str(w.get("down_once", "")),
	]


func _has_all(lines: Array, want: Array) -> bool:
	for x in want:
		if not lines.has(x):
			return false
	return true


func _end_all() -> void:
	print("MEDICAL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if not solo and not multiplayer.get_peers().is_empty():
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


# ------------------------------------------------------------------ the guest's half
@rpc("authority", "reliable")
func _ask(path: NodePath, at: Vector3) -> void:
	var p: Node = Hooks.get_node_or_null("base_people")
	var body: Node = get_node_or_null(path)
	if body == null:
		for e in get_tree().get_nodes_in_group("npcs"):
			if (e as Node3D).global_position.distance_to(at) < 2.0:
				body = e
	if p == null or body == null:
		print("MEDICAL guest: no such person here (%s)" % path)
		_report.rpc_id(1, [])
		return
	p.answers.erase(str(body.get_path()))
	p.ask_about.rpc_id(1, body.get_path())
	var t := 0.0
	while not p.answers.has(str(body.get_path())) and t < 5.0:
		await _wait(0.1)
		t += 0.1
	_report.rpc_id(1, p.answers.get(str(body.get_path()), {}).get("medical", []))


@rpc("any_peer", "reliable")
func _report(lines: Array) -> void:
	_guest_report = lines


@rpc("authority", "reliable")
func _end() -> void:
	print("MEDICAL guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	while not main.in_game:
		await get_tree().physics_frame
	print("MEDICAL guest: in")
	var t := 0.0
	while t < 200.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("MEDICAL guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


# ------------------------------------------------------------------ helpers
func _mid(someone: Node, part_name: String) -> Vector3:
	if not is_instance_valid(someone) or someone.figure == null or not someone.figure.parts.has(part_name):
		return someone.global_position + Vector3.UP * 0.9
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	if mi == null or mi.mesh == null:
		return (mi as Node3D).global_position
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("MEDICAL %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
