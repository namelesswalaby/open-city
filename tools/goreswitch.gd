extends Node
## Check: does the gore switch work? (item 184, 2026-12-07). The rule base:gore (mods/base/rules/gore.json)
## off must keep every way of harm clean, on the host and on a guest. Both halves:
##     -- --host --goreswitch --port=N               the host, rule off (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --goreswitch --port=N     the guest, beside it
##     -- --host --goreswitch --goreswitch-solo      the host alone (the guest's half is skipped)
##     -- --host --goreswitch --goreswitch-on        the rule left on: the same harm must make gore
##                                                   (shows that the counters below can see it)
##     -- --host --goreswitch --goreswitch-break     the rule left on, but judged as if off: goes red
## The guest starts with its own copy of the rule at its default (on) and is not told anything: the
## host's value must reach it (core/rules.gd: the host's rule holds for all).
## The harm, each on fresh people on a floor high over the town, every way gore reaches a body
## (all of them go through combat.hit_body, which is where the rule is read):
##   weapons    every weapon that strikes, at the thigh from 2 m (1.5 m for one held), until dead
##   close      a shotgun from 1 m at the chest (it lays the trunk open, rule on)
##   car        a sedan into someone at 20 m/s (takes a leg, rule on)
##   blast      a grenade among four (limbs part and a body is blown apart, rule on)
##   train      a train's killing blow, as core/trains.gd strikes (its own details: at, blast, floors)
##   player     a shotgun at the guest's player, and at the host's own
##   fall       not staged: a fall's harm (combat.player_fell) carries no point on the body, so it
##              never reaches hit_body and makes no gore with the rule on or off
## Then, on each machine: parts cut, parts opened, bodies blown apart, holes on figures, wounds
## drawn (core/wound_look.gd), wounds told (combat._wounded), loose parts and chunks, blood on the
## ground (core/blood.gd); and the bodies: dead, and lying loose (a ragdoll) on both.
## Also: the rules panel has a box for the rule (a player can see it and the host can change it).
## The last line is GORESWITCH: PASS or GORESWITCH: FAIL (n).

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO
var solo := false
var gore_on := false             # the rule as set for this run
var judge_on := false            # what the counts are judged against
var _victims: Array = []
var _guest_report = null
var _drawn_before := 0
var _told_before := 0
var _debris_before: Dictionary = {}


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if not multiplayer.is_server():
		_guest_half()
		return
	for a in OS.get_cmdline_user_args():
		if a == "--goreswitch-solo":
			solo = true
		elif a == "--goreswitch-on":
			gore_on = true
			judge_on = true
		elif a == "--goreswitch-break":
			gore_on = true
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:gore", gore_on)
	print("GORESWITCH the rule base:gore is %s; judged as %s" % ["on" if gore_on else "off", "on" if judge_on else "off"])
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var box = main._rule_controls.get("base:gore")
	_say(box is CheckBox and box.button_pressed == gore_on and str(Mods.rules["base:gore"].get("name", "")) == "Gore", "the rules panel has a box for it, showing the rule (%s)" % [box.button_pressed if box is CheckBox else "no box"])
	if not solo:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		print("GORESWITCH a guest %s after %.1f s" % ["joined" if not multiplayer.get_peers().is_empty() else "did not join", waited])
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)
	_box(spot + Vector3.DOWN * 0.5, Vector3(160, 1, 160))
	await _wait(0.3)
	_drawn_before = _drawn()
	_told_before = int(combat.wounds_seen)
	for p in get_tree().get_nodes_in_group("debris"):
		_debris_before[p.get_instance_id()] = true
	await _weapons()
	await _close()
	await _car()
	await _blast()
	await _train()
	await _players()
	await _wait(3.0)
	_judge_host()
	await _ask_guest()
	print("GORESWITCH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if not solo and not multiplayer.get_peers().is_empty():
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


# ------------------------------------------------------------------ the harm
func _weapons() -> void:
	var x := -40.0
	for id in combat.weapons:
		var def: Dictionary = combat.weapons[id]
		var kind := str(def.get("kind", ""))
		if kind == "launcher" or kind == "" or kind == "throw" or kind == "tool":
			continue
		var someone: Node = await _person(spot + Vector3(x, 0, -40))
		x += 4.0
		var from: Vector3 = _mid(someone, "thigh_l") + Vector3(0, 0, 1.5 if kind == "melee" else 2.0)
		var blows := 0
		while blows < 24 and is_instance_valid(someone) and not someone.dead:
			combat.shoot(id, from, _mid(someone, "thigh_l") if someone.figure.parts.has("thigh_l") else someone.global_position + Vector3.UP * 0.8, 0)
			blows += 1
			await _frames(2)
		if is_instance_valid(someone) and not someone.dead:       # (fists floor more than they kill: finished off with a blow that has no point on the body, so no gore either way)
			print("GORESWITCH weapon %s: still alive after %d blows, finished off" % [id, blows])
			combat.damage(someone, 1000.0, 0, {})
		_victims.append([someone, id])
		print("GORESWITCH weapon %s (%s): %d blows, %s, lost [%s]" % [id, kind, blows, "dead" if is_instance_valid(someone) and someone.dead else "alive", someone.lost if is_instance_valid(someone) else "?"])
		await _wait(0.1)


func _close() -> void:
	var someone: Node = await _person(spot + Vector3(-40, 0, -20))
	var blows := 0
	while blows < 6 and is_instance_valid(someone) and not someone.dead:
		var chest := _mid(someone, "torso")
		combat.shoot("base:shotgun", chest + someone.global_basis.z * 1.0, chest, 0)
		blows += 1
		await _frames(2)
	_victims.append([someone, "close shotgun"])


func _car() -> void:
	var someone: Node = await _person(spot + Vector3(0, 0, -20))
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), someone.global_position + Vector3(0, -0.3, 14.0)), "transient": true})
	await _wait(0.5)
	var t := 0.0
	while t < 2.5 and is_instance_valid(car) and car.global_position.z - someone.global_position.z > -3.0:
		car.linear_velocity = Vector3(0, car.linear_velocity.y, -20.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	await _wait(0.5)
	print("GORESWITCH car 20 m/s: %s, lost [%s]" % ["dead" if someone.dead else "alive", someone.lost])
	if not someone.dead:
		combat.damage(someone, 1000.0, 0, {"crash": true, "floors": true, "vehicle": car})
	_victims.append([someone, "car"])
	await _wait(0.5)
	if is_instance_valid(car):
		car.queue_free()


func _blast() -> void:
	var middle := spot + Vector3(20, 0, -20)
	for i in 4:
		_victims.append([await _person(middle + Vector3(1.2, 0, 0).rotated(Vector3.UP, i * PI / 2.0)), "blast"])
	await _wait(0.3)
	combat.explode(middle + Vector3.UP * 0.1, {}, 0, "base:grenade_launcher")
	await _wait(0.5)
	var at := middle + Vector3(6, 0, 0)            # and one with the burst at their feet, as the self-test's own (main.gd)
	var blown: Node = await _person(at)
	combat.damage(blown, 200.0, 0, {"weapon": "base:grenade_launcher", "at": at, "dir": Vector3.UP, "from": at, "floors": true, "blast": true, "pulp": at, "fling": 10.0})
	_victims.append([blown, "blast at the feet"])


func _train() -> void:
	var someone: Node = await _person(spot + Vector3(40, 0, -20))
	var front: Vector3 = someone.global_position + Vector3(0, 0, 2.0)
	var info := {"at": someone.global_position + Vector3.UP * 1.0, "dir": Vector3(0, 0, -1), "from": front, "floors": true, "train": "goreswitch", "blast": true}
	if someone.has_method("thrown"):
		someone.thrown(front, Vector3(0, 4, -20), 3.0)
	combat.damage(someone, 1000.0, 0, info)
	_victims.append([someone, "train"])


func _players() -> void:
	var me: Node = main.local_player()
	me.global_position = spot + Vector3(-20, 1.0, 20)
	if not multiplayer.get_peers().is_empty():
		var peer: int = multiplayer.get_peers()[0]
		var guest: Node = main.players.get_node_or_null(str(peer))
		if guest != null:
			guest.global_position = spot + Vector3(-10, 1.0, 20)       # (the host's word: the guest's own machine moves it there too)
			if guest.has_method("teleport"):
				guest.teleport.rpc_id(peer, guest.global_position)
			await _wait(1.0)
			combat.heal(peer)
			for i in 2:
				var thigh := _mid(guest, "thigh_l")
				combat.shoot("base:shotgun", thigh + Vector3(2.0, 0, 0), thigh, 0)
				await _frames(3)
			print("GORESWITCH the guest's player: health %.0f, parts off %s" % [combat.health_of(peer), combat.lost.get(peer, [])])
			combat.heal(peer)
	await _wait(0.5)
	combat.heal(1)
	for i in 2:
		var thigh := _mid(me, "thigh_l")
		combat.shoot("base:shotgun", thigh + Vector3(2.0, 0, 0), thigh, 0)
		await _frames(3)
	print("GORESWITCH the host's player: health %.0f, parts off %s" % [combat.health_of(1), combat.lost.get(1, [])])
	combat.heal(1)


# ------------------------------------------------------------------ counting
## What this machine shows: [cut, opened, pulped, holes, drawn, told, pieces, pools, dead, limp, bodies, players' parts off, players' holes]
func _count(list: Array) -> Dictionary:
	var c := {"cut": 0, "opened": 0, "pulped": 0, "holes": 0, "dead": 0, "limp": 0, "bodies": 0, "player_cut": 0, "player_holes": 0}
	for n in list:
		if n == null or not is_instance_valid(n) or n.figure == null:
			continue
		c["bodies"] += 1
		c["cut"] += n.figure.cuts.size()
		c["opened"] += n.figure.opened.size()
		c["pulped"] += int(n.figure.pulped)
		c["holes"] += n.figure.wounds.size()
		c["dead"] += int(n.dead)
		c["limp"] += int(n.limp and n._limp_shown)
	for p in main.players.get_children():
		if p.get("figure") != null and is_instance_valid(p.figure):
			c["player_cut"] += p.figure.cuts.size()
			c["player_holes"] += p.figure.wounds.size()
	c["drawn"] = _drawn() - _drawn_before
	c["told"] = int(combat.wounds_seen) - _told_before
	var pieces := 0
	for p in get_tree().get_nodes_in_group("debris"):
		if not _debris_before.has(p.get_instance_id()) and (p.has_meta("blood") or p.has_meta("chunk_of") or str(p.name) == "Chunk"):
			pieces += 1
	c["pieces"] = pieces
	c["pools"] = main.blood.shown.size()
	return c


func _drawn() -> int:
	return int(load("res://core/wound_look.gd").drawn)


## Judge one machine's counts. Rule off: none of the gore, every body dead and loose. Rule on: gore.
func _judge(where: String, c: Dictionary, people: int) -> void:
	print("GORESWITCH %s counts: %s" % [where, c])
	var gore: int = int(c["cut"]) + int(c["opened"]) + int(c["pulped"]) + int(c["holes"]) + int(c["drawn"]) + int(c["told"]) + int(c["pieces"]) + int(c["pools"]) + int(c["player_cut"]) + int(c["player_holes"])
	if judge_on:
		_say(int(c["cut"]) > 0 and int(c["holes"]) + int(c["drawn"]) > 0 and int(c["pools"]) > 0, "%s, rule on: the same harm makes gore (parts cut %d, holes %d, wounds drawn %d, blood %d)" % [where, c["cut"], c["holes"], c["drawn"], c["pools"]])
	else:
		_say(int(c["cut"]) == 0 and int(c["player_cut"]) == 0, "%s, rule off: no part cut off a person (%d) or a player (%d)" % [where, c["cut"], c["player_cut"]])
		_say(int(c["opened"]) == 0 and int(c["pulped"]) == 0, "%s, rule off: no body laid open (%d) or blown apart (%d)" % [where, c["opened"], c["pulped"]])
		_say(int(c["holes"]) == 0 and int(c["player_holes"]) == 0 and int(c["drawn"]) == 0 and int(c["told"]) == 0, "%s, rule off: no wound on a body (holes %d, on players %d, drawn %d, told %d)" % [where, c["holes"], c["player_holes"], c["drawn"], c["told"]])
		_say(int(c["pieces"]) == 0, "%s, rule off: no loose parts or chunks (%d)" % [where, c["pieces"]])
		_say(int(c["pools"]) == 0, "%s, rule off: no blood on the ground (%d)" % [where, c["pools"]])
		print("GORESWITCH %s, rule off: %d signs of gore in all" % [where, gore])
	if where == "host":          # (dead is the host's alone: a guest sees the body go loose)
		_say(int(c["bodies"]) == people and int(c["dead"]) == people, "%s: every person struck is dead (%d of %d, %d bodies seen)" % [where, c["dead"], people, c["bodies"]])
	else:
		_say(int(c["bodies"]) == people, "%s: sees every body (%d of %d)" % [where, c["bodies"], people])
	_say(int(c["limp"]) == people, "%s: every body falls loose, as a ragdoll (%d of %d)" % [where, c["limp"], people])


func _judge_host() -> void:
	var list: Array = []
	for v in _victims:
		list.append(v[0])
	_judge("host", _count(list), _victims.size())


# ------------------------------------------------------------------ the guest's half
func _ask_guest() -> void:
	if solo:
		print("GORESWITCH guest: skipped (--goreswitch-solo)")
		return
	if multiplayer.get_peers().is_empty():
		_say(false, "guest: a guest joined")
		return
	var names: Array = []
	for v in _victims:
		if is_instance_valid(v[0]):
			names.append([str(v[0].name), v[0].global_position])
	_guest_report = null
	_look.rpc_id(multiplayer.get_peers()[0], names)
	var t := 0.0
	while _guest_report == null and t < 10.0:
		await _wait(0.25)
		t += 0.25
	if _guest_report == null:
		_say(false, "guest: answered")
		return
	var r: Dictionary = _guest_report
	_say(bool(r["rule"]) == gore_on, "guest: holds the host's rule, not its own default (%s; the host's %s)" % [r["rule"], gore_on])
	_judge("guest", r["counts"], names.size())


@rpc("any_peer", "reliable")
func _look(names: Array) -> void:
	var list: Array = []
	for item in names:
		var n: Node = null
		for e in get_tree().get_nodes_in_group("npcs"):
			if str(e.name) == str(item[0]):
				n = e
		if n == null:
			for e in get_tree().get_nodes_in_group("npcs"):
				if (e as Node3D).global_position.distance_to(item[1]) < 1.5:
					n = e
		list.append(n)
	_report.rpc_id(1, {"rule": Rules.get_value("base:gore", true), "counts": _count(list)})


@rpc("any_peer", "reliable")
func _report(out: Dictionary) -> void:
	_guest_report = out


@rpc("authority", "reliable")
func _end() -> void:
	print("GORESWITCH guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	while not main.in_game:
		await get_tree().physics_frame
	await _wait(1.0)
	_drawn_before = _drawn()
	_told_before = int(combat.wounds_seen)
	for p in get_tree().get_nodes_in_group("debris"):
		_debris_before[p.get_instance_id()] = true
	print("GORESWITCH guest: in, the rule base:gore here is %s" % Rules.get_value("base:gore", true))
	var t := 0.0
	while t < 300.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("GORESWITCH guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


# ------------------------------------------------------------------ helpers
func _person(at: Vector3) -> Node:
	var p := at + Vector3.UP * 0.95
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), p), "path": [p], "transient": true})
	await _wait(0.4)
	return someone


func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


func _mid(someone: Node, part_name: String) -> Vector3:
	if not is_instance_valid(someone) or someone.figure == null or not someone.figure.parts.has(part_name):
		return (someone.global_position + Vector3.UP * 0.9) if is_instance_valid(someone) else spot
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	if mi == null or mi.mesh == null:
		return (mi as Node3D).global_position
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("GORESWITCH %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
