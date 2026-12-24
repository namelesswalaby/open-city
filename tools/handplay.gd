extends Node
## Check, both halves: hand-play proof, as far as a script can (pool P29; Claudia, 2026-12-07 01:45).
## A guest plays the game with made-up keys and mouse (Input.parse_input_event, the same actions and
## the same _unhandled_input as a player's hands) on the game's own map, with a host beside it; the
## host watches its copy of the guest. Started by tools/handplay.py (both headless):
##     -- --host --handplay --map=base:region --port=24651
##     -- --join=127.0.0.1 --handplay --map=base:region --port=24651
## The guest's steps, in one run, each checked and timed (seconds from the step's start):
##   H1 walk      W held two seconds walks it forward; the mouse turns it
##   H2 fight     1 (bare hands), the right button guards on the person ahead (the host puts one there:
##                a guest cannot spawn a person), three clicks: two punches and a kick; the host sees
##                the person hurt and floored; then the host has them, up again, block a blow from in
##                front, and the guest sees it on its own copy: the count and the block pose (P65)
##   H3 drive     Q opens the spawn menu; numbers choose a car (read off the menu's screen); walk to its
##                door, E gets in, W drives it 15 m or more, E gets out
##   H4 home      at the map's cottage near the spawn: hold E at its door to take it, walk in through it;
##                inside on the guest and on the host, and the host says it is the guest's
##   H5 pub       the Plug and Feather in Stanehollow: walk in through its front door to the bar
##   H6 metro     on the Ditch line's platform at Yards: wait for a train with its doors open, walk in;
##                aboard (the guest's word and the host's); ride it to its next stop; walk off onto the
##                platform, 100 m or more from where it got on
## Between steps the guest is put at the next place (a teleport): the map is 20 km across, and getting
## from one place to the next is not under test (H3 is the driving). Everything inside a step is done
## with keys and the mouse, except where its line says not (each such is a FINDING line).
## After each step the guest tells the host where it is; the host prints its copy's distance (a "seen"
## line, judged: 4 m, or the aboard claim where that is the step's point).
## Ends with HANDPLAY: PASS or FAIL (the host's line; it counts the guest's verdicts and its own).
## Made faults, on the guest: --handplay-break=keys drops every key and mouse event it makes (H1, H2, H3,
## H5, H6 must FAIL); --handplay-break=noview leaves the headless player with no view, as the game makes
## it, so it takes no input events (the mouse, its buttons, a tap of E: H1, H2, H3 must FAIL).

const DoorMark := preload("res://core/homes/door.gd")
const InsideMark := preload("res://core/homes/inside.gd")

const HOME_ID := "cottage_spawn"
const PUB_CELL := Vector2i(71, 54)         # mods/base/maps/region.json "cells": base:stanehollow_pub
const PUB := Vector3(22.5, 0, 34.0)        # the pub's front wall's middle, in its block (tools/stanehollow_pub.gd)
const DOOR_X := -2.5
const BAR := Vector3(3.0, 0, -6.6)
const STATION_FIRST := "yards"          # where H6 gets on (--handplay-station=NAME for another)
const SEEN_WITHIN := 4.0
const RUNWAY := Vector3(2000, 0, -400)     # H3 drives on the airport's runway (tools/manyguests.gd's AT)

var main: Node
var me: CharacterBody3D
var failed := 0
var steps := 0
var break_keys := false
var _spar: Node3D = null
var _spar_health := 0.0
var _foe: Node3D = null            # the host: who the guest's guard was up at
var _foe_health := 0.0
var _blows := 0                    # the host: the guest's blows (weapon_fired) while it fought
var _counting := false
var _guest_failed := -1
var _guest_steps := 0
var _guest_done := false
var _host_failed := 0
var _findings: Array = []
var _times: Array = []


func run(m: Node) -> void:
	main = m
	main.trainer.classic = true       # (this checks the classic menus, kept behind Settings > Classic menus; the one menu is tools/trainer.gd, item 357)
	name = "HandPlay"                  # (the same path on both copies, for the rpcs)
	break_keys = "--handplay-break=keys" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if not multiplayer.is_server() and me.cam == null:
		# A headless copy makes no view for its player, and a player with no camera takes no input
		# events: only what is read each frame (W, Shift, a held E) would work. --handplay-break=noview
		# leaves it so (the made fault: H1's turn, H2 and H3 must FAIL).
		if not "--handplay-break=noview" in OS.get_cmdline_user_args():
			me.make_view()
			_findings.append("headless: the guest's player was given its view (Player.make_view) so that it takes input events at all")
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the host ---

func _host() -> void:
	Rules.set_value("base:police", 0)          # (a punch brings the police: not under test)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("weapon_fired", func(info: Dictionary):
		if _counting and int(info.get("by", 0)) != multiplayer.get_unique_id():
			_blows += 1)
	var waited := 0.0
	while multiplayer.get_peers().size() < 1 and waited < 150.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		print("HANDPLAY host: no guest in 150 s")
		print("HANDPLAY: FAIL")
		_quit(1)
		return
	print("HANDPLAY host: the guest is in after %.0f s" % waited)
	var t := 0.0
	while not _guest_done and t < 900.0:
		await _wait(0.5)
		t += 0.5
	if not _guest_done:
		print("HANDPLAY host: the guest never finished (900 s)")
		_host_failed += 1
	var bad := _host_failed + maxi(_guest_failed, 0)
	print("HANDPLAY host: the guest's verdicts %d, %d failed; the host's own %d failed" % [_guest_steps, _guest_failed, _host_failed])
	print("HANDPLAY: %s" % ("PASS" if bad == 0 and _guest_failed >= 0 and _guest_steps >= _steps_wanted() else "FAIL (%d)" % bad))
	_quit(0 if bad == 0 and _guest_failed >= 0 and _guest_steps >= _steps_wanted() else 1)


func _steps_wanted() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--handplay-only="):
			return 1
	return 6


func _guest_body() -> Node3D:
	var peers := multiplayer.get_peers()
	return main.players.get_node_or_null(str(peers[0])) if not peers.is_empty() else null


## Guest: a person to fight, standing where it says (a guest cannot spawn one: the menu has none).
@rpc("any_peer", "call_remote", "reliable")
func want_spar(at: Vector3) -> void:
	# A fighter: one who is not stands off and runs from a raised guard (each machine's copy by itself).
	_spar = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "fighter": true})
	await _wait(0.5)
	if is_instance_valid(_spar):
		_spar.health = 1000.0
		_spar_health = 1000.0
	spar_ready.rpc_id(multiplayer.get_remote_sender_id(), _spar.name if is_instance_valid(_spar) else "")


## Guest: its guard is up at this one (a node name, the same on every machine).
@rpc("any_peer", "call_remote", "reliable")
func guard_on(who: String) -> void:
	_foe = main.entities.get_node_or_null(who) as Node3D
	_foe_health = float(_foe.get("health")) if _foe != null else -1.0
	_blows = 0
	_counting = true
	print("HANDPLAY host: the guest's guard is up at %s (%s), health %.0f" % [who, "found" if _foe != null else "not found on the host", _foe_health])


## Guest: show it a blow taken on the guard (P65). The one it fought, up again and in the fight, is
## given one blow from in front that they block for certain ("blocks" 1 for it); the guest is told
## how many they have blocked, and looks for it on its own copy (`parries`, shared; the block pose).
@rpc("any_peer", "call_remote", "reliable")
func show_block(who: String) -> void:
	var them := main.entities.get_node_or_null(who) as Node3D
	var t := 0.0
	while them != null and is_instance_valid(them) and t < 8.0 and not (them.guard and not them.limp and float(them.knocked) <= 0.0):
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var n := -1
	var took := -1.0
	if them != null and is_instance_valid(them) and them.guard:
		them.blocks = 1.0
		them._next_strike = 1.0e9          # (no blow of their own just before: the guard would be open)
		them._last_strike = -10.0
		them._stun = 0.0
		var h0: float = them.health
		main.combat.damage(them, 20.0, 0, {"weapon": main.combat.bare, "from": them.global_position + them.global_basis.z * 1.4 + Vector3.UP})
		took = h0 - float(them.health)
		n = int(them.parries)
	_host_say(n >= 1 and took > 0.0 and took < 20.0, "H2 host: the one the guest fought, up again after %.1f s, took a blow from in front on the guard: it cost %.1f of 20; blocked %d" % [t, took, n])
	block_shown.rpc_id(multiplayer.get_remote_sender_id(), n, str(them.block_pose()) if them != null and is_instance_valid(them) else "")


@rpc("any_peer", "call_remote", "reliable")
func fight_over() -> void:
	_counting = false
	var ok := _foe != null and is_instance_valid(_foe)
	var health := float(_foe.get("health")) if ok else -1.0
	var down: bool = ok and (float(_foe.get("knocked")) > 0.0 or health <= 0.0)
	_host_say(_blows >= 3, "H2 host: the guest's blows reached the host: %d (3 clicks)" % _blows)
	_host_say(ok and health < _foe_health - 20.0, "H2 host: the one the guest fought is hurt (health %.0f of %.0f), floored %s" % [health, _foe_health, down])
	if is_instance_valid(_spar):
		_spar.queue_free()


## Guest: where it is now, by its own word, at the end of a step.
@rpc("any_peer", "call_remote", "reliable")
func seen(step: String, at: Vector3, car: String, aboard: String, home: String) -> void:
	var body := _guest_body()
	if body == null:
		_host_say(false, "%s host: no body for the guest" % step)
		return
	var where: Vector3 = body.global_position
	var off := where.distance_to(at)
	var line := "%s host: its copy of the guest %.2f m from where the guest says" % [step, off]
	if car != "":
		line += "; in a car on the host: %s" % str(body.get("in_car"))
		_host_say(body.get("in_car") == true, "%s host: sees the guest in its car (in_car, shared)" % step)
	if aboard != "":
		line += "; aboard on the host '%s' (refused %s)" % [str(body.get("aboard")), str(body.get("aboard_refused"))]
		_host_say(str(body.get("aboard")) == aboard, "%s host: takes the guest's claim to be aboard %s" % [step, aboard])
	if home != "":
		var inside: bool = main.homes.is_inside(home, where)
		var whose := int((Net.shared.get("homes", {}) as Dictionary).get(home, -1))
		line += "; inside %s on the host %s, held by %d (the guest is %d)" % [home, inside, whose, multiplayer.get_peers()[0]]
		_host_say(inside and whose == multiplayer.get_peers()[0], "%s host: the guest inside %s, and it is the guest's" % [step, home])
	_host_say(off < SEEN_WITHIN, line)


@rpc("any_peer", "call_remote", "reliable")
func done(n: int, bad: int) -> void:
	_guest_steps = n
	_guest_failed = bad
	_guest_done = true


func _host_say(ok: bool, what: String) -> void:
	if not ok:
		_host_failed += 1
	print("HANDPLAY %s: %s" % ["ok" if ok else "FAIL", what])


# --- the guest ---

var _spar_name := ""
var _spar_said := false


var _block_told := -2
var _block_pose := ""


@rpc("authority", "call_remote", "reliable")
func block_shown(n: int, pose: String) -> void:
	_block_told = n
	_block_pose = pose


@rpc("authority", "call_remote", "reliable")
func spar_ready(n: String) -> void:
	_spar_name = n
	_spar_said = true


func _guest() -> void:
	await _wait(3.0)                   # (the town comes up round the spawn)
	print("HANDPLAY guest: the view is %s, the window %s, the display %s, the mouse %s" % [get_viewport().get_visible_rect().size, DisplayServer.window_get_size(), DisplayServer.get_name(), Input.mouse_mode])
	var began := _now()
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--handplay-only="):
			only = a.get_slice("=", 1)      # one step alone (H2 or H6), for looking at it: the verdict then counts only that
	for st in [["H1 walk", _walk], ["H2 fight", _fight], ["H3 drive", _drive], ["H4 home", _home], ["H5 pub", _pub], ["H6 metro", _metro]]:
		if only == "" or str(st[0]).begins_with(only):
			await _step(st[0], st[1])
	print("HANDPLAY guest: %d steps in %.0f s, %d verdicts failed; times %s" % [steps, _now() - began, failed, str(_times)])
	for f in _findings:
		print("HANDPLAY FINDING: %s" % f)
	done.rpc_id(1, steps, failed)
	await _wait(3.0)
	_quit(0)


func _step(label: String, what: Callable) -> void:
	steps += 1
	var t0 := _now()
	var was := failed
	print("HANDPLAY %s begins at %s" % [label, _v(me.global_position)])
	await what.call(label)
	var took := _now() - t0
	_times.append("%s %.1f s" % [label.get_slice(" ", 0), took])
	print("HANDPLAY %s: %s in %.1f s" % [label, "done" if failed == was else "FAILED", took])
	# (out of any car, menu or guard before the next)
	Net.ui_open = false
	if main.spawn_menu.visible:
		main.spawn_menu.hide()
	await _wait(0.3)


func _walk(label: String) -> void:
	await _settle()
	var yaw0 := me.rotation.y
	await _mouse_turn(PI * 0.5)
	var turned := absf(wrapf(me.rotation.y - yaw0, -PI, PI))
	_say(absf(turned - PI * 0.5) < 0.1, "%s: the mouse turns the player a quarter turn (%.2f rad)" % [label, turned])
	var from := me.global_position
	var ahead := -me.global_basis.z
	await _hold([KEY_W], 2.0)
	var moved := (me.global_position - from).dot(ahead)
	_say(moved > 4.0, "%s: W held 2 s walks it %.1f m forward" % [label, moved])
	await _hold([KEY_W, KEY_SHIFT], 1.0)
	var ran := (me.global_position - from).dot(ahead) - moved
	_say(ran > moved * 0.5 * 1.2, "%s: W with Shift for 1 s runs %.1f m (walking was %.1f m in 2 s)" % [label, ran, moved])
	await _tell(label)


func _fight(label: String) -> void:
	_key_tap(KEY_1)
	await _wait(0.2)
	var at: Vector3 = main.ground(me.global_position + (-me.global_basis.z) * 1.7 + me.global_basis.x * 0.9 + Vector3.UP * 0.9)
	_spar_said = false
	want_spar.rpc_id(1, at)
	_findings.append("H2: a guest has no way to put a person to fight in front of itself (the spawn menu has no people); the host put one there")
	await _until(func(): return _spar_said, 10.0)
	await _wait(1.0)                   # (the person arrives on the guest)
	var spar: Node3D = main.entities.get_node_or_null(_spar_name) if _spar_name != "" else null
	if spar == null:
		spar = _nearest_in("npcs", at, 3.0)
	_say(spar != null, "%s: the person to fight is here on the guest (%s)" % [label, _spar_name])
	if spar == null:
		fight_over.rpc_id(1)
		return
	var walked := await _walk_to(spar.global_position, 1.6, 6.0)       # up to them, as a player would
	print("HANDPLAY guest: walked up to the one put there: %s, %.1f m off" % [walked, _flat(spar.global_position, me.global_position)])
	_mouse_button(MOUSE_BUTTON_RIGHT, true)
	await _wait(0.3)
	var held_for := 0.3
	while me.locked == null and held_for < 2.0:
		await _wait(0.1)
		held_for += 0.1
	print("HANDPLAY guest: the guard up for %.1f s before it faced someone (%s); the one put there %.1f m off" % [held_for, str(me.locked.name) if me.locked != null else "nobody", spar.global_position.distance_to(me.global_position)])
	var foe: Node3D = me.locked
	var guarded: bool = me.stance == "block" and foe != null
	var foe_to: Vector3 = (foe.global_position - me.global_position) if foe != null else Vector3.ZERO
	foe_to.y = 0.0
	var off: float = rad_to_deg((-me.global_basis.z).angle_to(foe_to)) if foe != null else 180.0
	_say(guarded and off < 10.0, "%s: the right button guards and turns to the one ahead: stance '%s', at %s (%s), %.1f degrees off facing them, %.1f m" % [label, me.stance, str(foe.name) if foe != null else "nobody", "the one the host put there" if foe == spar else "one of the town's people", off, foe_to.length()])
	guard_on.rpc_id(1, str(foe.name) if foe != null else _spar_name)       # (nobody faced: the blows go where it looks, at the one put there)
	await _wait(0.3)
	var blows: Array = []
	for i in 3:
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.1)
		blows.append(str(main.combat.last_move.get(multiplayer.get_unique_id(), "?")))
		await _wait(0.45)
	_mouse_button(MOUSE_BUTTON_RIGHT, false)
	await _wait(0.5)
	# (the moves' poses are for looks and a headless copy draws none: me.last_strike stays empty here,
	# so the blows are judged by the host, which counts them and looks at who was hit)
	print("HANDPLAY guest: three clicks, the moves as this machine worked them out: %s" % str(blows))
	# A guest's view of their guard (P65): the host has them block a blow; this copy shows it.
	var them: Node3D = foe if foe != null else spar
	if them != null and is_instance_valid(them):
		var parries_before: int = them.parries
		_block_told = -2
		show_block.rpc_id(1, str(them.name))
		var pose_seen := false
		var t := 0.0
		while t < 11.0 and is_instance_valid(them) and not (_block_told >= 0 and them.parries >= _block_told and pose_seen):
			await get_tree().process_frame
			t += get_process_delta_time()
			pose_seen = pose_seen or (them.figure != null and _block_pose != "" and them.figure.pose == _block_pose)
		var here: int = them.parries if is_instance_valid(them) else -1
		_say(_block_told >= 1 and here == _block_told and here > parries_before and pose_seen,
			"%s: a blow the host's copy blocked is shown here: blocked %d here (%d before, %d on the host), the block pose '%s' seen %s" % [label, here, parries_before, _block_told, _block_pose, pose_seen])
	fight_over.rpc_id(1)
	await _wait(0.5)
	await _tell(label)


func _drive(label: String) -> void:
	# Somewhere open: the spawn's street is narrow and full of the town's cars.
	# (Iteration 341's last run: in the spawn's street the walk to the door and the drive met the town's
	# cars and people, one run in two; on the runway nothing is in the way. tools/manyguests.gd plays there too.)
	_findings.append("H3: put on the airport's runway %s, open ground to drive on" % _v(RUNWAY))
	await _go(Vector3(RUNWAY.x, 400.0, RUNWAY.z))
	_key_tap(KEY_Q)
	await _wait(0.3)
	var opened: bool = main.spawn_menu.visible
	_say(opened, "%s: Q opens the spawn menu" % label)
	var chosen := await _menu_pick("base:sedan")
	_say(chosen, "%s: the menu's numbers reach the sedan and spawn it" % label)
	if main.spawn_menu.visible:
		_key_tap(KEY_0)
		await _wait(0.1)
		_key_tap(KEY_0)
		await _wait(0.1)
	if main.spawn_menu.visible:
		_key_tap(KEY_0)
		await _wait(0.2)
	var car: Node3D = null
	var t := 0.0
	while car == null and t < 5.0:
		await _wait(0.25)
		t += 0.25
		car = main.find_entity("base:sedan", me.global_position, 12.0)
	_say(car != null, "%s: a sedan stands within 12 m (%.1f s after the number)" % [label, t])
	if car == null:
		return
	await _wait(1.0)                   # (it falls onto its wheels)
	var door: Vector3 = car.to_global(Vector3(1.6, 0, 0.3))
	var reached := await _walk_to(door, 1.0, 8.0)
	_say(reached, "%s: walked to the car's door (%.1f m off it)" % [label, _flat(me.global_position, door)])
	_key_tap(KEY_E)
	await _until(func(): return me.vehicle != null, 3.0)
	_say(me.vehicle == car, "%s: E gets in (in %s)" % [label, str(me.vehicle.name) if me.vehicle != null else "nothing"])
	if me.vehicle == null:
		return
	var start: Vector3 = car.global_position
	var heading: Vector3 = -car.global_basis.z
	await _hold([KEY_W], 4.0)
	var driven: float = (car.global_position - start).length()
	var speed: float = (car as RigidBody3D).linear_velocity.length() if car is RigidBody3D else -1.0
	_say(driven > 15.0, "%s: W drives it %.1f m in 4 s (%.1f m along where it faced), %.1f m/s at the end, from %s to %s, touching %s" % [label, driven, (car.global_position - start).dot(heading), speed, _v(start), _v(car.global_position), str((car as RigidBody3D).get_colliding_bodies().map(func(b): return str(b.name))) if car is RigidBody3D else "?"])
	await _hold([KEY_S, KEY_SPACE], 2.0)
	await _tell(label, true)
	_key_tap(KEY_E)
	await _until(func(): return me.vehicle == null, 3.0)
	_say(me.vehicle == null and me.global_position.distance_to(car.global_position) < 5.0, "%s: E gets out beside it (%.1f m)" % [label, me.global_position.distance_to(car.global_position)])


func _home(label: String) -> void:
	var p: Dictionary = main.homes.places.get(HOME_ID, {})
	_say(not p.is_empty(), "%s: the map's home %s is stood" % [label, HOME_ID])
	if p.is_empty():
		return
	var door: Node3D = main.homes.mark_of(HOME_ID, DoorMark)
	var inside: Node3D = main.homes.mark_of(HOME_ID, InsideMark)
	var out: Vector3 = main.homes.out_of(HOME_ID)
	await _go(out + Vector3.UP * 0.3)
	_findings.append("H4: put at the cottage's door (%s); getting there is not under test" % _v(out))
	await _walk_to(door.global_position + (out - door.global_position).normalized() * 1.2, 0.5, 5.0)
	var held := float((p["def"].get("door", {}) as Dictionary).get("hold", 0.8))
	await _hold([KEY_E], held + 0.6)
	await _wait(1.0)
	var whose := int((Net.shared.get("homes", {}) as Dictionary).get(HOME_ID, -1))
	_say(whose == multiplayer.get_unique_id(), "%s: holding E %.1f s at the door takes it (held by %d, the guest is %d)" % [label, held + 0.6, whose, multiplayer.get_unique_id()])
	var target: Vector3 = inside.global_position if inside != null else door.global_position + (door.global_position - out).normalized() * 3.0
	await _walk_to(door.global_position, 0.6, 6.0)
	await _walk_to(target, 0.8, 6.0)
	await _wait(0.5)
	var in_it: bool = main.homes.is_inside(HOME_ID, me.global_position)
	_say(in_it, "%s: walked in through the door: inside on the guest (%.1f m from the inside mark)" % [label, _flat(me.global_position, target)])
	await _tell(label, false, "", HOME_ID)


func _pub(label: String) -> void:
	var o := Vector3(PUB_CELL.x * main.city.cell_size, 0, PUB_CELL.y * main.city.cell_size)
	var pub := o + PUB
	var front: Vector3 = pub + Vector3(DOOR_X, 0, 6.0)
	_findings.append("H5: put on Quarry Road in front of the pub (%s), %.0f m from the spawn" % [_v(front), front.distance_to(Vector3(-200, 0, -559))])
	await _go(Vector3(front.x, 400.0, front.z))
	var legs := [pub + Vector3(DOOR_X, 0, 1.0), pub + Vector3(DOOR_X, 0, -1.5), pub + Vector3(BAR.x, 0, BAR.z + 1.2)]
	var ok := true
	for leg: Vector3 in legs:
		ok = ok and await _walk_to(leg, 0.6, 8.0)
	var local: Vector3 = me.global_position - pub
	var under_roof := _roof_over(me.global_position)
	var in_pub := absf(local.x) < 7.3 and local.z < -0.6 and local.z > -7.8      # (the pub's zero is its front wall's middle: inside is behind it, 8 m deep)
	_say(ok and in_pub and under_roof, "%s: walked from Quarry Road through the front door to the bar: at (%.1f, %.1f) in the pub, a roof over it %s" % [label, local.x, local.z, under_roof])
	await _tell(label)


func _metro(label: String) -> void:
	var STATION := STATION_FIRST
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--handplay-station="):
			STATION = a.get_slice("=", 1)
	var trains: Node = main.trains
	await _until(func(): return not trains.circuits.is_empty() and trains.clock_known(), 30.0)
	var line := ""
	var stop: Dictionary = {}
	for l: String in trains.circuits:
		for s: Dictionary in trains.circuits[l]["segs"]:
			if s["kind"] == "dwell" and s["station"] == STATION and s["leg"] == "out":
				line = l
				stop = {"x": float(s["x0"]), "leg": s["leg"], "station": s["station"]}
	_say(line != "", "%s: a ride stops at %s" % [label, STATION])
	if line == "":
		return
	var c: Dictionary = trains.circuits[line]
	var car: Dictionary = c["car"]
	var half := float(car["width"]) / 2.0
	var side := 1.0 if stop["leg"] == "out" else -1.0
	var spot: Transform3D = trains.platform_spot(line, stop, 1)
	_findings.append("H6: put on the platform at %s (%s)" % [STATION, _v(spot.origin)])
	await _go(spot.origin + Vector3.UP * 0.3)
	var stf: Transform3D = trains.car_transform(line, {"x": stop["x"], "leg": stop["leg"]}, 1)
	var probe := ""
	for dx in [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.6, 3.5]:
		var top: Vector3 = stf * Vector3(side * (half + dx), float(car["floor"]) + 3.0, 0.0)
		var q := PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * 8.0)
		q.exclude = [me.get_rid()]
		var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
		probe += " %.1f m out: %s;" % [dx, ("%.2f (%s)" % [(stf.affine_inverse() * hit.position).y, str(hit.collider.name)]) if not hit.is_empty() else "nothing"]
	print("HANDPLAY guest: at %s the platform's spot %s, the guest stands at %.2f in the car's space; what is under the side of the car (in its space, the floor at %.2f):%s" % [STATION, _v(spot.origin), (stf.affine_inverse() * me.global_position).y, float(car["floor"]), probe])
	var board_at := me.global_position
	var n := -1
	var at: Dictionary = {}
	var mine := ""
	for attempt in 2:              # first walking straight in; then, if that fails, jumping from the edge
		await _go(spot.origin + Vector3.UP * 0.3)
		var t0 := _now()
		n = -1
		while _now() - t0 < 360.0 and n < 0:
			await get_tree().physics_frame
			if me.global_position.distance_to(spot.origin) > 3.0:
				me.global_position = spot.origin + Vector3.UP * 0.2       # (a train's rush is not to push it off)
				me.velocity = Vector3.ZERO
			for k in int(c["n"]):
				var a: Dictionary = trains.train_at(line, k)
				if a["station"] == STATION and a["leg"] == stop["leg"] and float(a["door"]) >= 1.0 and float(a["u"]) < float(a["dur"]) - 5.0 and trains.shown.has("%s/%d" % [line, k]):
					n = k
					break
		_say(n >= 0, "%s: a train stands at %s with its doors open (waited %.0f s)" % [label, STATION, _now() - t0])
		if n < 0:
			return
		at = trains.train_at(line, n)
		var tf: Transform3D = trains.car_transform(line, at, 1)
		var target: Vector3 = tf * Vector3(side * (half - 1.0), float(car["floor"]), 0.0)
		var walked := false
		if attempt == 0:
			walked = await _walk_to(target, 0.4, 2.5)
		else:
			await _walk_to(tf * Vector3(side * (half + 1.3), float(car["floor"]), 0.0), 0.3, 2.0)
			_key(KEY_SPACE, true)
			walked = await _walk_to(target, 0.4, 2.0)
			_key(KEY_SPACE, false)
		await _until(func(): return str(me.aboard) != "", 1.5)
		mine = str(me.aboard)
		var in_car: Vector3 = trains.car_transform(line, trains.train_at(line, n), 1).affine_inverse() * me.global_position
		print("HANDPLAY guest: after the walk, in the car's own space %s (the doorway at x %.2f, its floor at %.2f, %.2f wide); the train's doors %.2f, %.1f s into its stop of %.1f" % [str(in_car), side * half, float(car["floor"]), float(car["door_width"]), float(trains.train_at(line, n)["door"]), float(trains.train_at(line, n)["u"]), float(trains.train_at(line, n)["dur"])])
		if attempt == 0:
			_say(mine != "", "%s: walked from the platform through the doorway: aboard '%s' (walked %s)" % [label, mine, walked])
			if mine != "":
				break
			_findings.append("H6: walking from the platform at %s into the train's doorway drops the player into the gap between the platform's edge and the car (the guest's 'under the side of the car' line); it ended at %s" % [STATION, _v(me.global_position)])
		else:
			print("HANDPLAY guest: a second try, jumping from the platform's edge (Space with W): aboard '%s'" % mine)
			_findings.append("H6: a jump from the platform's edge (Space with W) %s" % ("gets the player aboard" if mine != "" else "does not get the player aboard either"))
	if mine == "":
		return
	await _wait(1.0)
	await _tell(label, false, mine)
	# Ride to the next stop, standing where it is.
	var rode := _now()
	var moved := false
	var arrived := false
	while _now() - rode < 240.0:
		await get_tree().physics_frame
		at = trains.train_at(line, n)
		if absf(float(at["v"])) > 3.0:
			moved = true
		if moved and at["station"] != "" and float(at["door"]) >= 1.0 and float(at["u"]) > 0.5:
			arrived = true
			break
	var still := str(me.aboard) == mine
	_say(moved and arrived and still, "%s: rode it to %s, still aboard (%.0f s)" % [label, str(at.get("station", "?")), _now() - rode])
	if not arrived:
		return
	side = 1.0 if at["leg"] == "out" else -1.0
	var tf: Transform3D = trains.car_transform(line, at, 1)
	var off_to: Vector3 = tf * Vector3(side * (half + 2.2), float(car["floor"]), 0.0)
	await _walk_to(off_to, 0.6, 5.0)
	await _wait(0.6)
	var gone := me.global_position.distance_to(board_at)
	var feet: float = (tf.affine_inverse() * me.global_position).y - float(car["floor"])      # (0 on a platform level with the car's floor; -1 down in a gap)
	_say(str(me.aboard) == "" and gone > 100.0 and me.is_on_floor() and absf(feet) < 0.4, "%s: walked off onto the platform at %s: not aboard, on the floor %s, its feet %.2f m from the car floor's height, %.0f m from where it got on" % [label, str(at["station"]), me.is_on_floor(), feet, gone])
	await _tell(label)


# --- the guest's hands ---

func _menu_pick(id: String) -> bool:
	var kind := ""
	for k in main._spawn_kinds():
		for d: Dictionary in k["entries"]:
			if d["id"] == id:
				kind = k["kind"]
	for i in 12:                       # (reads the screen and presses the number on it)
		if not main.spawn_menu.visible:
			return false
		var slots: Array = main.spawn_slots
		var press := -1
		for j in slots.size():
			var s: Dictionary = slots[j]
			if s.get("id", "") == id:
				_key_tap(KEY_1 + j)
				await _wait(0.3)
				return true
			if s.get("kind", "") == kind and kind != "":
				press = j
		if press < 0:
			for j in slots.size():
				if slots[j].get("more", false):
					press = j
		if press < 0:
			return false
		_key_tap(KEY_1 + press)
		await _wait(0.2)
	return false


## Walk at a point with W, turning to it with the mouse; true when within `near` of it (flat).
func _walk_to(to: Vector3, near: float, most: float) -> bool:
	var t := 0.0
	while t < most:
		if _flat(me.global_position, to) < near:
			_key(KEY_W, false)
			await _wait(0.1)
			return true
		var want := to - me.global_position
		var yaw := atan2(-want.x, -want.z)
		var d := wrapf(yaw - me.rotation.y, -PI, PI)
		if absf(d) > 0.05:
			_mouse_move(Vector2(-d / me.LOOK, 0))
		_key(KEY_W, true)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_key(KEY_W, false)
	await _wait(0.1)
	return _flat(me.global_position, to) < near


func _mouse_turn(by: float) -> void:
	_mouse_move(Vector2(-by / me.LOOK, 0))
	await get_tree().physics_frame
	await get_tree().physics_frame


func _key(code: Key, down: bool) -> void:
	if break_keys:
		return
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = down
	Input.parse_input_event(e)


func _key_tap(code: Key) -> void:
	_key(code, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_key(code, false)


func _hold(codes: Array, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		for c in codes:
			_key(c, true)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	for c in codes:
		_key(c, false)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _mouse_move(by: Vector2) -> void:
	if break_keys:
		return
	var e := InputEventMouseMotion.new()
	e.relative = by
	e.screen_relative = by
	e.position = _mid()
	e.global_position = _mid()
	Input.parse_input_event(e)


func _mouse_button(button: MouseButton, down: bool) -> void:
	if break_keys:
		return
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.pressed = down
	e.position = _mid()
	e.global_position = _mid()
	Input.parse_input_event(e)


## The middle of the game's view, where a captured mouse sits.
func _mid() -> Vector2:
	return get_viewport().get_visible_rect().size * 0.5


# --- the guest: places and words ---

## Put the player at a place (between steps), and wait for the ground there.
func _go(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at
	main.city.refresh()
	await _settle(at)


## Wait until the player stands still on a floor, up to 40 s (the squares round it are made).
func _settle(at: Vector3 = Vector3.INF) -> void:
	var t := 0.0
	var still := 0.0
	while t < 40.0 and still < 1.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if at != Vector3.INF and at.y > 300.0 and not me.is_on_floor():
			# (high over a far place until its squares are made: dropped to the ground when it is)
			var g: Vector3 = main.ground(Vector3(at.x, 0, at.z))
			me.velocity = Vector3.ZERO
			if g.y > -50.0 and t > 3.0:
				me.global_position = g + Vector3.UP * 0.3
				at = Vector3.INF
			else:
				me.global_position = at
			continue
		still = still + dt if me.is_on_floor() and me.velocity.length() < 0.5 else 0.0
	if t >= 40.0:
		print("HANDPLAY guest: never stood still at %s" % _v(me.global_position))


func _tell(label: String, in_car := false, aboard := "", home := "") -> void:
	await _wait(0.6)
	var at: Vector3 = me.global_position
	seen.rpc_id(1, label, at, "car" if in_car else "", aboard, home)


func _roof_over(at: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.0, at + Vector3.UP * 12.0)
	q.exclude = [me.get_rid()]
	return not me.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _nearest_in(group: String, at: Vector3, within: float) -> Node3D:
	var best: Node3D = null
	var bd := within
	for n in get_tree().get_nodes_in_group(group):
		if n is Node3D and n.global_position.distance_to(at) < bd:
			bd = n.global_position.distance_to(at)
			best = n
	return best


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("HANDPLAY %s: %s" % ["ok" if ok else "FAIL", what])


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _v(p: Vector3) -> String:
	return "(%.0f, %.1f, %.0f)" % [p.x, p.y, p.z]


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _until(done_: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done_.call():
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _quit(code: int) -> void:
	await _wait(0.5)
	get_tree().quit(code)
