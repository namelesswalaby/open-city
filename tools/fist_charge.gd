extends Node
## Check: the power fist wound up (core/combat.gd, "charge"), by the host and by a guest.
##     -- --host --fistcharge                          the host alone
##     -- --host --fistcharge=guest --port=N           the host, and then a guest beside it
##     -- --join=127.0.0.1 --fistcharge --port=N       that guest
## A slab high over the city. Whoever strikes presses the real mouse button, holds it and lets it go:
##   C1  a tap throws a dumpster as it always did, no faster than the weapon's "throw"
##   C2  held until it is full, it leaves at least 1.5 times as fast and goes at least twice as far
##   C3  held half the time it is between the two
##   C4  while it is held both machines show it building, the body's arm drawn back, and a sound rising in pitch
##   C5  the weapon put away while it is held: no blow, and nothing left winding up on either machine
##   C6  a click shorter than a step is still a blow
##   C7  a car got into while it is held, the button still down: nothing left winding up on either machine, and no
##       blow made by itself on getting out
##   C8  after every blow nothing is left winding up on either machine, also when the other one lost the blow's message
##   C9  a full one the host refuses is over: the next click is a plain blow. Crouching does not drop the drawn-back arm
##   C10 the window loses the keyboard while it is held: the charge ends with no blow
##   C11 (the host strikes) a guest that hears of a tap late still shows the next charge, begun in the meantime
##   C12 (a guest that does not show its own shots at once) a click the host refuses as too soon leaves nothing winding up
## Ends with FISTCHARGE: PASS or FAIL (n). --heavy-break=charge on the host (a blow held is no more than a
## tap) must FAIL C2 and C3.

const FIST := "base:power_fist"
const O := Vector3(5000, 800, 5000)

var main: Node
var combat: Node
var failed := 0
var guest := 0
var _there := false
var _said = null


func run(m: Node, which: String) -> void:
	main = m
	combat = m.combat
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var slab := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	slab.add_child(shape)
	add_child(slab)
	slab.global_position = O + Vector3(0, -0.5, 0)
	main.local_player().make_view()
	if not multiplayer.is_server():
		await _wait(1.0)
		_ready_here.rpc_id(1)
		return                       # (the host says what to do from here on)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	if which == "guest":
		await _until(func(): return _there, 90.0)
		_say(_there, "C0 a guest joined and stands by")
		if _there:
			guest = multiplayer.get_peers()[0]
	await _striker(1)
	if guest != 0:
		await _striker(guest)
		_end.rpc_id(guest)
		await _wait(0.5)
	print("FISTCHARGE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _striker(who: int) -> void:
	var c: Dictionary = combat.charge_def(FIST)
	var top := float(combat.weapons[FIST]["throw"])
	var full := float(c.get("tap", 0.15)) + float(c.get("time", 1.2))
	var name_is := "the host" if who == 1 else "the guest"
	var me: Node3D = main.players.get_node(str(who))
	# (the other player out of the way, and to look on)
	if guest != 0:
		_place.rpc_id(guest if who == 1 else 1, O + Vector3(8, 0.1, 4))
	_place.rpc_id(who, O + Vector3(0, 0.1, 0))
	await _wait(1.5)
	var blows: Dictionary = {}
	var left: Array = []
	for hold: float in [0.05, full * 0.55, full + 0.3, 0.0]:
		var bin: RigidBody3D = main.spawn_entity({"id": "base:dumpster", "xform": Transform3D(Basis(), O + Vector3(0, 0.75, -2.3)), "transient": true})
		await _wait(1.2)
		var from := bin.global_position
		_press.rpc_id(who, hold, false)
		var seen := {}
		if hold > full:
			await _wait(full * 0.5)
			seen["half"] = await _both(who)
			await _wait(full * 0.5 + 0.1)
			seen["full"] = await _both(who)
		var fastest := 0.0
		var t := 0.0
		while t < hold + 1.0:
			await get_tree().physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
			if fastest < 1.0:                # (as it leaves: what it does when it lands is its own affair)
				await get_tree().physics_frame
				fastest = bin.linear_velocity.length()
		left.append_array((await _both(who)).filter(func(s): return s["winding"]))
		await _wait(1.5)
		blows[hold] = [fastest, from.distance_to(bin.global_position)]
		if not seen.is_empty():
			var ok := true
			for i in seen["full"].size():
				var a: Dictionary = seen["half"][i]
				var b: Dictionary = seen["full"][i]
				ok = ok and a["charge"] > 0.1 and a["charge"] < 0.95 and b["charge"] > 0.95 and a["pose"] == str(c["pose"]) and b["pose"] == str(c["pose"]) and a["pitch"] > 0.0 and b["pitch"] > a["pitch"] * 1.2
			_say(ok and seen["full"].size() == (1 if guest == 0 else 2), "C4 %s holds it: half way and full, as each machine shows it: %s and %s" % [name_is, seen["half"], seen["full"]])
		bin.queue_free()
		await _wait(0.3)
	var tap: Array = blows[0.05]
	var half: Array = blows[full * 0.55]
	var all: Array = blows[full + 0.3]
	var quick: Array = blows[0.0]
	var tell := func(b: Array) -> String: return "%.1f m/s and %.1f m" % b
	_say(tap[0] > top * 0.5 and tap[0] <= top * 1.1, "C1 %s taps: the dumpster leaves at %s (its plain throw is %.0f m/s)" % [name_is, tell.call(tap), top])
	_say(all[0] >= tap[0] * 1.5 and all[1] >= tap[1] * 2.0, "C2 %s holds until it is full: %s, against a tap's %s" % [name_is, tell.call(all), tell.call(tap)])
	_say(half[0] > tap[0] * 1.1 and half[0] < all[0] * 0.95, "C3 %s holds half the time: %s" % [name_is, tell.call(half)])
	_say(quick[0] > top * 0.5 and quick[0] <= top * 1.1, "C6 %s clicks, down and up in one step: %s" % [name_is, tell.call(quick)])
	# the other machine loses the message of the blow
	if guest != 0:
		_lose.rpc(who)
	_press.rpc_id(who, 0.6, false)
	await _wait(1.6)
	var lost := await _both(who)
	if guest != 0:
		_lose.rpc(0)
	_say(left.is_empty() and lost.all(func(s): return not s["winding"]), "C8 %s has struck: still winding up after a blow %s, after one whose message was lost %s" % [name_is, left, lost])
	await _refused(who, name_is, full, top, str(c["pose"]))
	await _into_a_car(who, name_is)
	await _looks_away(who, name_is)
	if guest != 0:
		await _late_or_early(who)
	# put away while held
	var bin: RigidBody3D = main.spawn_entity({"id": "base:dumpster", "xform": Transform3D(Basis(), O + Vector3(0, 0.75, -2.3)), "transient": true})
	await _wait(1.2)
	_press.rpc_id(who, 1.2, true)
	await _wait(0.45)
	var during := await _both(who)
	var fastest := 0.0
	for i in 90:
		await get_tree().physics_frame
		fastest = maxf(fastest, bin.linear_velocity.length())
	var after := await _both(who)
	_say(during.all(func(s): return s["charge"] > 0.0) and after.all(func(s): return not s["winding"] and s["pose"] != str(c["pose"])) and fastest < 0.5,
		"C5 %s puts it away while it is held: %s, then %s; the dumpster %.2f m/s" % [name_is, during, after, fastest])
	bin.queue_free()
	_place.rpc_id(who, O + Vector3(8, 0.1, 4))
	await _wait(0.5)


## A full one that the host refuses, and a click after it.
func _refused(who: int, name_is: String, full: float, top: float, pose: String) -> void:
	await _wait(1.0)
	var bin: RigidBody3D = main.spawn_entity({"id": "base:dumpster", "xform": Transform3D(Basis(), O + Vector3(0, 0.75, -2.3)), "transient": true})
	await _wait(1.0)
	_press.rpc_id(who, full + 0.5, false)
	await _wait(0.4)
	_crouch.rpc_id(who)
	await _wait(0.4)
	var low := await _both(who)
	_crouch.rpc_id(who)
	await _wait(0.3)
	combat._next_shot[who] = combat._now() + full + 0.2 - 1.1 + 0.8       # (too soon: let go 0.3 s or more before this)
	await _wait(full + 0.5 - 1.1 + 0.15)
	var refused := bin.linear_velocity.length() < 0.5
	var over: bool = not combat.winding.has(who) and (await _both(who)).all(func(s): return not s["winding"])
	await _wait(1.6)
	_press.rpc_id(who, 0.0, false)
	var fastest := 0.0
	for i in 40:
		await get_tree().physics_frame
		if fastest < 1.0:
			await get_tree().physics_frame
			fastest = bin.linear_velocity.length()
	_say(refused and over and low.all(func(s): return s["pose"] == pose and s["winding"]) and fastest > top * 0.5 and fastest <= top * 1.1,
		"C9 a full one of %s refused by the host (%s): over %s; the next click %.1f m/s; crouched while it was held: %s" % [name_is, refused, over, fastest, low])
	bin.queue_free()
	await _wait(1.2)


## Into a car with the button still down, and out again.
func _into_a_car(who: int, name_is: String) -> void:
	var me: Node3D = main.players.get_node(str(who))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), O + Vector3(2.6, 0.5, 0)), "transient": true})
	await _wait(1.0)
	_press.rpc_id(who, 2.6, false)
	await _wait(0.5)
	var before: Array = await _both(who)
	_use.rpc_id(who)
	await _until(func(): return me.in_car, 4.0)
	var seated: bool = me.in_car
	await _wait(0.5)
	var during := await _both(who)
	await _wait(1.8)
	var shots: float = combat._next_shot.get(who, 0.0)
	_use.rpc_id(who)
	await _until(func(): return not me.in_car, 4.0)
	await _wait(1.2)
	var after := await _both(who)
	_say(before.all(func(s): return s["winding"]) and seated and not me.in_car and during.all(func(s): return not s["winding"]) and after.all(func(s): return not s["winding"]) and combat._next_shot.get(who, 0.0) == shots,
		"C7 %s gets into a car while it is held (in it %s, out again %s): %s, in the seat %s, after %s; a blow nobody asked for %s" % [name_is, seated, not me.in_car, before, during, after, combat._next_shot.get(who, 0.0) != shots])
	car.queue_free()
	_place.rpc_id(who, O + Vector3(0, 0.1, 0))
	await _wait(1.0)


## The window loses the keyboard with the button still down (the release may never come).
func _looks_away(who: int, name_is: String) -> void:
	_press.rpc_id(who, 2.0, false)
	await _wait(0.6)
	var before := await _both(who)
	var shots: float = combat._next_shot.get(who, 0.0)
	_away.rpc_id(who)
	await _wait(0.5)
	var after := await _both(who)
	await _wait(1.6)
	_say(before.all(func(s): return s["winding"]) and after.all(func(s): return not s["winding"]) and combat._next_shot.get(who, 0.0) == shots,
		"C10 %s looks away while it is held: before %s, after %s; a blow nobody asked for %s" % [name_is, before, after, combat._next_shot.get(who, 0.0) != shots])


## The host strikes: the guest hears of its blow late. The guest strikes: the host refuses a click, and the guest shows only what it is told.
func _late_or_early(who: int) -> void:
	_line.rpc_id(guest, 3.0 if who == 1 else 0.0, who == 1)
	await _wait(2.0)                     # (past the rest after a blow C10 should not have let it make)
	if who == 1:
		_press.rpc_id(who, 0.05, false)
		await _until(func(): return combat._now() >= float(combat._next_shot.get(who, 0.0)) and not combat.winding.has(who), 3.0)
		await _wait(0.2)
		_press.rpc_id(who, 2.0, false)
		await _wait(0.3)
		var early := await _both(who)
		await _wait(1.2)
		var late := await _both(who)
		_say((early + late).all(func(s): return s["winding"]) and late.all(func(s): return s["pose"] == early[0]["pose"]) and late[-1]["told"] > early[-1]["told"], "C11 a second charge is held when the guest hears of the tap before it: until then %s, after %s" % [early, late])
		await _wait(2.5)
	else:
		combat._next_shot[who] = combat._now() + 0.5
		_press.rpc_id(who, 0.05, false)
		await _wait(1.2)
		var after := await _both(who)
		_say(after.all(func(s): return not s["winding"]), "C12 the guest clicks too soon and shows only what the host tells it: %s" % [after])
	_line.rpc_id(guest, 0.0, true)
	await _wait(1.0)


@rpc("authority", "call_local", "reliable")
func _away() -> void:
	main.local_player().notification(NOTIFICATION_APPLICATION_FOCUS_OUT)


## The guest's line: how late it hears (seconds, there and back), and whether it shows its own shots at once.
@rpc("authority", "call_remote", "reliable")
func _line(late: float, at_once: bool) -> void:
	Net.lag = late
	Net.predict = at_once


## What each machine shows of this player's blow being wound up: the host's, then the guest's.
func _both(who: int) -> Array:
	var out := [_look(who)]
	if guest != 0:
		_said = null
		_asked.rpc_id(guest, who)
		await _until(func(): return _said != null, 5.0)
		if _said != null:
			out.append(_said)
		else:
			_say(false, "the guest did not say what it shows of player %d" % who)
	return out


func _look(who: int) -> Dictionary:
	var p: Node = main.players.get_node_or_null(str(who))
	var w: Array = combat.winding.get(who, [])
	return {"winding": not w.is_empty(), "charge": snappedf(combat.charge_of(who), 0.01), "pose": str(p.figure.pose) if p and p.figure else "", "told": combat.stats["seen"],
		"pitch": snappedf(w[2].pitch_scale, 0.01) if not w.is_empty() and is_instance_valid(w[2]) else 0.0}


@rpc("authority", "call_remote", "reliable")
func _asked(who: int) -> void:
	_answer.rpc_id(1, _look(who))


@rpc("any_peer", "call_remote", "reliable")
func _answer(said: Dictionary) -> void:
	_said = said


@rpc("any_peer", "call_remote", "reliable")
func _ready_here() -> void:
	_there = true


@rpc("authority", "call_remote", "reliable")
func _end() -> void:
	get_tree().quit()


@rpc("authority", "call_local", "reliable")
func _place(at: Vector3) -> void:
	var me: Node3D = main.local_player()
	me.teleport(at)
	me.rotation.y = 0.0
	me.pitch = -0.35
	me.pivot.rotation.x = -0.35      # (at the middle of a dumpster's side)
	me.weapon = FIST
	me.set_hands(true)


## This machine's own player presses the button, holds it this long, and lets it go (or first puts the weapon away).
@rpc("authority", "call_local", "reliable")
func _press(hold: float, put_away: bool) -> void:
	var me: Node3D = main.local_player()
	me.weapon = FIST
	me.set_hands(true)
	_button(true)
	if hold > 0.0:
		await _wait(hold * 0.5)
		if put_away:
			me.weapon = ""
		await _wait(hold * 0.5)
	_button(false)


@rpc("authority", "call_local", "reliable")
func _use() -> void:
	main.local_player()._use()


@rpc("authority", "call_local", "reliable")
func _crouch() -> void:
	Input.action_press("crouch")
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release("crouch")


## Whoever is not striking hears of no blows (0: everybody hears again).
@rpc("authority", "call_local", "reliable")
func _lose(striker: int) -> void:
	combat.lose_fired = striker != 0 and striker != multiplayer.get_unique_id() and not multiplayer.is_server()


func _button(down: bool) -> void:
	Net.ui_open = false
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	main.local_player()._unhandled_input(e)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _say(ok: bool, what: String) -> void:
	print("FISTCHARGE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
