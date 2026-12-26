extends Node
## Check (card B01): what comes off in a crash or a fight lies where it fell while a player is near.
##     -- --host --wreckage [--wreckage-wait]     the host (--wreckage-wait: wait up to 60 s for a guest, then stay for it)
##     -- --join=127.0.0.1 --wreckage=guest       the guest, beside it: its own parts, by the same rule and numbers
## Every clock is cut to a twenty-fifth (a part's 25 s is 1 s here), so nothing waits. Nobody is wanted.
## P  Parts: a real arm cut off a person 10 m away (core/figure.gd sever), and a made piece 10 m off, are
##    still lying 3 s after their clocks are up; made pieces far and unseen (200 m behind, 300 m to the side)
##    go; one 200 m ahead, in the player's view, stays.
## C  The cap (mods/base/wreckage/wreckage.json parts_most): twenty more than it, all near, all past their
##    clocks and all unseen: the count holds at the cap and those taken are the farthest.
## W  Wrecks of traffic (mods/base/scripts/ambient.gd _quiet_wrecks), wreck_secs cut to 1 s and wrecks_most to 4: a
##    wreck 10 m behind the player, past its time, stays; one 200 m behind, unseen, goes; one 200 m ahead and
##    up in view stays; seven more near and past their time: four stay, the farthest three go. (The host's.)
## B  The dead (core/npc.gd, the host's), corpse_time cut to 1 s and corpses_most as the file says: a body 10 m
##    behind the player lies there 3 s after; one 200 m behind, unseen, is gone; one 200 m ahead in view stays;
##    twenty-five near ones: the file's cap stay, the farthest go. Somebody standing round one keeps it (_keep_until).
## Made faults: --wreckage-break=clock (today's clocks: P must FAIL), --wreckage-break=cap (the cap ignored: C must FAIL).
## Ends with WRECKAGE: PASS or WRECKAGE: FAIL (n).

const Wreckage := preload("res://core/wreckage.gd")

var main: Node
var me: Node3D
var failed := 0
var guest := false
var ambient: Node


func run(m: Node) -> void:
	main = m
	guest = not multiplayer.is_server()
	Wreckage.min_scale = 0.04
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if not guest and OS.get_cmdline_user_args().has("--wreckage-wait"):
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	await _wait(2.0)
	me.view_dir = Vector3(0, 0, -1)
	me.view_at = me.global_position + Vector3(0, 2.5, 4.0)
	me.view_lens = Vector2(70.0, 16.0 / 9.0)
	await _parts()
	await _cap()
	if not guest:
		await _wrecks()
		await _bodies()
	if not guest and OS.get_cmdline_user_args().has("--wreckage-wait"):
		await _wait(5.0)
	print("WRECKAGE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest:
		get_tree().quit(0)
	else:
		main.quit_quietly()


func _piece(at: Vector3) -> RigidBody3D:
	var piece := RigidBody3D.new()
	piece.freeze = true
	piece.add_to_group("debris")
	main.add_child(piece)
	piece.global_position = at
	Wreckage.keep(piece, 25.0)
	return piece


func _parts() -> void:
	var here := me.global_position
	var spot := here + Vector3(10, 0, 0)
	var someone: Node = await _person(spot)
	var arm: RigidBody3D = null
	if someone != null:
		arm = someone.figure.sever("upper_arm_r")
	var near := _piece(here + Vector3(0, 0, 10))
	var behind := _piece(here + Vector3(0, 0, 200))
	var side := _piece(here + Vector3(300, 0, 0))
	var ahead := _piece(here + Vector3(0, 0, -200))
	if not guest:      # (the guest's pieces are the same code; a person is the host's to make)
		_say(arm != null and arm.has_meta("wreck_at") != Wreckage.break_clock, "the real arm came off and the rule has it (%s)" % [arm])
	await _wait(3.0)
	if not guest:
		_say(arm != null and is_instance_valid(arm) and not arm.is_queued_for_deletion(), "the real arm 10 m from the player lies there 3 s after its 1 s clock")
	_say(is_instance_valid(near) and not near.is_queued_for_deletion(), "a piece 10 m off lies there 3 s after its clock")
	_say(not is_instance_valid(behind) or behind.is_queued_for_deletion(), "a piece 200 m behind, unseen, is gone")
	_say(not is_instance_valid(side) or side.is_queued_for_deletion(), "a piece 300 m to the side, unseen, is gone")
	_say(is_instance_valid(ahead) and not ahead.is_queued_for_deletion(), "a piece 200 m ahead, in view, stays")
	for n in [arm, near, ahead, someone]:
		if is_instance_valid(n):
			n.queue_free()
	await _wait(0.2)


func _cap() -> void:
	var cap := int(Wreckage.conf()["parts_most"])
	var here := me.global_position
	var all: Array = []
	for i in cap + 20:
		var piece := _piece(here + Vector3(20.0 + 0.5 * i, 0, 0))
		all.append(piece)
	await _wait(3.0)
	var live := 0
	var farthest_gone := true
	for i in all.size():
		var gone: bool = not is_instance_valid(all[i]) or all[i].is_queued_for_deletion()
		if not gone:
			live += 1
		if (i >= cap) != gone:
			farthest_gone = false
	_say(live == cap, "past the cap (%d) the count holds: %d lie there out of %d" % [cap, live, all.size()])
	_say(farthest_gone, "those taken were the 20 farthest")
	for n in all:
		if is_instance_valid(n):
			n.queue_free()


func _wreck(at: Vector3, aged: float = 5.0) -> Node3D:
	var v: Node3D = main._server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), at)}, 1)
	v.freeze = true
	v.global_position = at
	ambient.wrecks.append({"node": v, "at": Time.get_ticks_msec() - int(aged * 1000.0)})
	return v


func _gone(n: Variant) -> bool:
	return not is_instance_valid(n) or n.is_queued_for_deletion()


func _wrecks() -> void:
	ambient = Hooks.get_node_or_null("base_ambient")
	_say(ambient != null, "the traffic script is running")
	if ambient == null:
		return
	ambient.reach["wreck_secs"] = 1.0
	ambient.reach["wrecks_most"] = 4.0
	var here := me.global_position
	var near := _wreck(here + Vector3(0, 0, 10))
	var behind := _wreck(here + Vector3(0, 0, 200))
	var ahead := _wreck(here + Vector3(0, 150, -200))
	await _wait(2.5)
	_say(not _gone(near), "a wreck 10 m off, 5 s old (its time 1 s), is still there")
	_say(_gone(behind), "a wreck 200 m behind, unseen, is gone")
	_say(not _gone(ahead), "a wreck 200 m ahead, in view, stays")
	for n in [near, ahead]:
		if is_instance_valid(n):
			n.queue_free()
	ambient.wrecks.clear()
	await _wait(0.5)
	var seven: Array = []
	for i in 7:
		seven.append(_wreck(here + Vector3(20.0 + 5.0 * i, 0, 0), 5.0 + i))
	await _wait(2.5)
	var live := 0
	var right := true
	for i in seven.size():
		if not _gone(seven[i]):
			live += 1
		if (i >= 4) != _gone(seven[i]):
			right = false
	_say(live == 4, "past wrecks_most (4) the count holds: %d of 7 stay" % live)
	_say(right, "those taken were the 3 farthest")
	for n in seven:
		if is_instance_valid(n):
			n.queue_free()
	ambient.wrecks.clear()


func _body(at: Vector3) -> Node:
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	someone.freeze = true
	someone.corpse_time = 25.0
	someone.global_position = at
	someone._die(0)
	return someone


func _bodies() -> void:
	var here := me.global_position + Vector3(0, 0.9, 0)
	var near := _body(here + Vector3(0, 0, 10))
	var behind := _body(here + Vector3(0, 0, 200))
	var ahead := _body(here + Vector3(0, 0, -200))
	var held := _body(here + Vector3(0, 0, 12))
	held._keep_until = Time.get_ticks_msec() / 1000.0 + 600.0
	var far_held := _body(here + Vector3(300, 0, 0))
	far_held._keep_until = Time.get_ticks_msec() / 1000.0 + 600.0
	await _wait(3.0)
	_say(not _gone(near), "a body 10 m off lies there 3 s after its 1 s clock")
	_say(_gone(behind), "a body 200 m behind, unseen, is gone")
	_say(not _gone(ahead), "a body 200 m ahead, in view, stays")
	_say(not _gone(far_held), "people stood round one far off: it is kept as before (_keep_until)")
	for n in [near, ahead, held, far_held]:
		if is_instance_valid(n):
			n.queue_free()
	await _wait(0.5)
	var cap := int(Wreckage.conf()["corpses_most"])
	var many: Array = []
	for i in cap + 5:
		many.append(_body(here + Vector3(20.0 + 3.0 * i, 0, 0)))
	await _wait(3.0)
	var live := 0
	var right := true
	for i in many.size():
		if not _gone(many[i]):
			live += 1
		if (i >= cap) != _gone(many[i]):
			right = false
	_say(live == cap, "past corpses_most (%d) the count holds: %d of %d stay" % [cap, live, many.size()])
	_say(right, "those taken were the 5 farthest")
	for n in many:
		if is_instance_valid(n):
			n.queue_free()


func _person(at: Vector3) -> Node:
	if guest:
		return null
	var up: Vector3 = main.ground(at) + Vector3.UP * 0.9
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), up), "path": [up], "transient": true})
	await _wait(0.3)
	someone.freeze = true
	someone.global_transform = Transform3D(Basis(), up)
	await get_tree().physics_frame
	return someone


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("WRECKAGE %s %s%s" % ["ok  " if ok else "FAIL", "(guest) " if guest else "", what])
	if not ok:
		failed += 1
