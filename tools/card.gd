extends Node
## Development tool: "who is that?" in the town, the way a player gets it (core/person_card.gd).
##     -- --host --card --port=24611                    (alone: the guest's verdict fails)
##     -- --join=127.0.0.1 --card --port=24611          (beside it: the guest's half)
##     -- --host --card --card-alone                    (the host's checks only)
##     -- --solo --card --card-alone                    (single player: no network at all)
## Headless builds ask the player for the same camera used in a window.
## On the real map, with the town's own walkers (the ambient script's), not a stage: one
## walker is stopped where they stand, the player is put DIST metres from them along their
## pavement and turns the crosshair onto them, as a player would. Then:
##   initially     no card
##   the key       the "who" action's own key (read from the bindings, pressed as an input
##                 event, not `hold`): the card comes up with that person's name and job,
##                 and goes on the next tap
##   the pad       the same with the action's pad button
##   empty         nobody saw them do anything: the card says so, in words (people's
##                 "unseen", mods/base/people/deeds.json), rather than standing blank
##   to the side   the crosshair SIDE degrees off them: not their card
##   the hint      looking at somebody without the key raises the hint flag; the hint's
##                 file names the key the bindings give
##   guest         a guest put by another walker gets that person's card, from the host
##   howto         the how-to-play card has a row for the action
##   mood          (item 657) they hear a shot: the card says how they are and that thought, in
##                 words of deeds.json's "mind" ("On edge · heard gunfire"), no number in it
##   traits        every walker with traits has them on the card in words, none a raw key
##                 (the guest's verdict also asks that its card's mood, traits and company are
##                 the host's own for that person)
## --card-break=mind   the card says nothing of how they feel or who they are: "mood", "traits"
##                     and the guest's verdict must fail
## --card-break=key   the card hears no key or button, only `hold` (a fault to be caught):
##                     the key's, the pad's and the guest's verdicts must fail
## --card-break=wide   the card looks 40 degrees aside: "to the side" must fail
## Ends with CARD: PASS or FAIL.

const People := preload("res://core/people.gd")
const Mood := preload("res://core/mood.gd")
const Hints := preload("res://core/hints.gd")
const HowTo := preload("res://core/howto.gd")
const Controls := preload("res://core/controls.gd")
const DIST := 8.0                # metres from the person, along their pavement
const SIDE := 25.0               # degrees off them for "to the side"
const EXPECTED := 9
const PIN_EXPECTED := 17      # --card-pin: the card's 9, the pin's 7 on the host and 1 for the guest

var main: Node
var view: Node
var people: Node
var me: Node3D
var failed := 0
var said := 0
var guest_report: Dictionary = {}
var guest_peer := 0


func run(m: Node) -> void:
	main = m
	name = "CardTool"               # (the same path on both copies, for the guest's report)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	view = main.person_card
	if me.cam == null:
		me.make_view()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--card-break="):
			view.fault = arg.get_slice("=", 1)
			print("CARD with a fault made on purpose: %s" % view.fault)
	await _wait(1.0)
	people = Hooks.get_node_or_null("base_people")
	if get_viewport().get_camera_3d() == null:
		_say(false, "no camera: the player could not make a view")
		_end()
		return
	if people == null:
		_say(false, "the people script is not running")
		_end()
		return
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	if int(Rules.get_value("base:pedestrians")) < 10:
		Rules.set_value("base:pedestrians", 14)
	print("CARD on %s, %s" % ["single player" if multiplayer.multiplayer_peer is OfflineMultiplayerPeer else "the network", "keys" if not Controls.pad else "pad"])

	var pick: Dictionary = await _stand_by_walker(me, [])
	var body: Node3D = pick.get("body")
	if body == null:
		_say(false, "no walker on a pavement could be stood beside with a clear view (%s)" % pick.get("why", ""))
		_end()
		return
	var expect: Dictionary = people.card_for(body, 1)
	print("CARD looking at %s (%s, %s) from %.1f m, the crosshair %.2f degrees off them; asked %d times so far" % [body.name, expect["name"], expect["job"], _cam_dist(body), _off(body), int(people.stats.get("asked", 0))])

	# How they are (item 657): a shot heard near them is the thought weighing most.
	body.mood_on = true
	Mood.feel(body, "heard_shot")
	expect = people.card_for(body, 1)
	var shot_says := str(people.words.get("mind", {}).get("thoughts", {}).get("heard_shot", {}).get("says", "?"))

	# Not held: nothing.
	await _wait(0.6)
	var unheld: bool = view._panel.visible

	# The hint: looking at somebody without the key raises its flag.
	var flag_on: bool = bool(Hints.flags.get("looking_at_person", false))
	var hint_def: Dictionary = Mods.data("hints").get("base:who", Mods.data("hints").get("who", {}))
	var key_name := _key_name()
	var hint_ok: bool = not hint_def.is_empty() and str(hint_def.get("when", "")) == "looking_at_person" and str(hint_def.get("text", "")).contains("[%s]" % key_name) and str(hint_def.get("pad", "")).contains("{%s}" % _pad_name())

	# The key.
	var by_key: Dictionary = await _press(_event(true), body)
	# The pad's button.
	var by_pad: Dictionary = await _press(_event(false), body)
	_say(not unheld and by_key["up"] and by_key["name"] == expect["name"] and by_key["job"] == expect["job"] and by_key["stats"] and not by_key["after"],
		"the key [%s]: no card before it (%s); on, %s's card in %.2f s (%s, %s), gone on second tap (%s)" % [key_name, unheld, expect["name"], by_key["took"], by_key["name"], by_key["job"], by_key["after"]])
	_say(by_pad["up"] and by_pad["name"] == expect["name"] and by_pad["stats"] and not by_pad["after"],
		"the pad's button {%s}: on, the card in %.2f s (%s), gone on second tap (%s)" % [_pad_name(), by_pad["took"], by_pad["name"], by_pad["after"]])
	var mood_shown: bool = by_key["text"].contains(str(expect["mood"]))
	_say(str(expect["mood"]).contains(" · " + shot_says) and not str(expect["mood"]).begins_with(" ") and mood_shown and not _has_digit(str(expect["mood"])),
		"they heard a shot: the card says how they are and why, in words (\"%s\", shown: %s)" % [expect["mood"], mood_shown])
	var with_traits := 0
	var raw: Array = []
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	for w in amb.walkers if amb != null else []:
		var n: Node = w["node"]
		if is_instance_valid(n) and not n.dead and int(n.get("person")) > 0 and not n.traits().is_empty():
			with_traits += 1
			var said_traits := str(people.card_for(n, 1).get("traits", ""))
			if said_traits == "" or said_traits.contains("_") or said_traits.ends_with(" · ") or said_traits.split(" · ").size() != n.traits().size():
				raw.append("%s %s: '%s'" % [n.name, n.traits(), said_traits])
	_say(with_traits > 0 and raw.is_empty(), "%d walkers with traits each have them on the card in words (wrong: %s; this one: '%s')" % [with_traits, raw, expect["traits"]])
	var unseen_words := str(people.words.get("unseen", ""))
	_say(expect["lines"].is_empty() and unseen_words != "" and by_key["text"].contains(unseen_words),
		"nobody saw them do anything, and the card says so (\"%s\"; the card read: %s)" % [unseen_words, by_key["text"]])
	_say(flag_on and hint_ok,
		"looking at somebody raises the hint's flag (%s), and the hint names the key the bindings give, [%s] and {%s} (%s / %s)" % [flag_on, key_name, _pad_name(), hint_def.get("text", "no hint file"), hint_def.get("pad", "")])

	# To the side: SIDE degrees off them, inspection active: not their card.
	me.rotation.y += deg_to_rad(SIDE)
	await _wait(0.2)
	var side_off := _off(body)
	var aside: Dictionary = await _press(_event(true), body)
	_say(not is_same(aside["target"], body) and aside["name"] != expect["name"],
		"the crosshair %.0f degrees off them, inspection active: not their card (looked at: %s, card: '%s')" % [side_off, aside["target"].name if aside["target"] != null else "nobody", aside["name"]])
	await _aim_at(body)

	# The how-to-play card has a row for it, its key read from the bindings.
	var row_found := false
	for row in HowTo.rows():
		if row.get("actions", []).has("who"):
			row_found = true
	_say(row_found, "the how-to-play card has a row for the action 'who' (%s)" % row_found)

	if "--card-pin" in OS.get_cmdline_user_args():
		await _pin_part(body, expect)

	# The guest.
	await _guest_part(body)
	print("CARD hints shown this run (for a person to read; other hints may come first): %s" % [main.hints.shown_log])
	_end()


# --- the guest ----------------------------------------------------------------------------

func _guest_part(body: Node3D) -> void:
	if "--card-alone" in OS.get_cmdline_user_args():
		print("CARD the guest's half skipped (--card-alone)")
		said += 1
		return
	var waited := 0.0
	while guest_peer == 0 and waited < 40.0:
		for p in main.players.get_children():
			if int(p.get("peer_id")) != 1 and int(p.get("peer_id")) > 0:
				guest_peer = int(p.peer_id)
		await _wait(0.5)
		waited += 0.5
	if guest_peer == 0:
		_say(false, "guest: no guest joined in %.0f s" % waited)
		return
	await _wait(2.0)
	# The host steps back, out of the guest's way, and sends the guest to the same person.
	me.global_position += (me.global_position - body.global_position).normalized() * 6.0
	go.rpc_id(guest_peer, body.get_path())
	waited = 0.0
	while guest_report.is_empty() and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	var expect: Dictionary = people.card_for(body, guest_peer)
	if "--card-pin" in OS.get_cmdline_user_args():
		_say(bool(guest_report.get("pin_up")) and bool(guest_report.get("pin_stays")) and bool(guest_report.get("pin_tap_off")) and bool(guest_report.get("pin_esc")),
			"guest: a hold locked %s's card (%s, stays %s), a tap on nobody let go (%s), Esc let go (%s)" % [expect["name"], guest_report.get("pin_up"), guest_report.get("pin_stays"), guest_report.get("pin_tap_off"), guest_report.get("pin_esc")])
	var host_mind := [str(expect.get("mood", "")), str(expect.get("traits", "")), str(expect.get("company", ""))]
	_say(not guest_report.is_empty() and bool(guest_report.get("up")) and guest_report.get("name") == expect["name"] and guest_report.get("job") == expect["job"] and guest_report.get("stats", false) and not bool(guest_report.get("after"))
			and guest_report.get("mind", []) == host_mind and host_mind[0] != "",
		"guest: put %.1f m from %s and tapping the key, its own card came up in %.2f s (%s, %s) and closed on a second tap (%s); its lines of character %s, the host's %s" % [float(guest_report.get("dist", -1)), expect["name"], float(guest_report.get("took", -1)), guest_report.get("name", "no report after %.0f s" % waited), guest_report.get("job", ""), guest_report.get("after", "?"), guest_report.get("mind", []), host_mind])


@rpc("authority", "call_remote", "reliable")
func go(path: NodePath) -> void:
	_go_there(path)


func _go_there(path: NodePath) -> void:
	var body: Node3D = get_node_or_null(path)
	var out := {"up": false, "name": "nobody at %s" % path}
	if body != null:
		var pick: Dictionary = await _stand_by_walker(me, [body])
		if pick.get("body") != null:
			var r: Dictionary = await _press(_event(true), body)
			out = {"up": r["up"], "name": r["name"], "job": r["job"], "stats": r["stats"], "after": r["after"], "took": r["took"], "dist": _cam_dist(body), "mind": r["mind"]}
			if "--card-pin" in OS.get_cmdline_user_args():
				out.merge(await _guest_pin(body))
		else:
			out["name"] = "no clear place by them (%s)" % pick.get("why", "")
	print("CARD guest: %s" % out)
	report.rpc_id(1, out)


@rpc("any_peer", "call_remote", "reliable")
func report(out: Dictionary) -> void:
	guest_report = out


func _guest_half() -> void:
	print("CARD guest: in the game; waiting for the host to send it to somebody")
	var waited := 0.0
	while waited < 180.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(0.5)
		waited += 0.5
	get_tree().quit(0)


# --- standing by somebody -----------------------------------------------------------------

## Stop a walker where they stand and put `who` DIST metres from them along their pavement,
## the crosshair on them, with nothing in the way. Tries the walkers nearest first, and each
## way along the pavement. `only`: these bodies and no others (the guest's).
func _stand_by_walker(who: Node3D, only: Array) -> Dictionary:
	var why := "no walkers"
	var waited := 0.0
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	while waited < 30.0:
		var bodies: Array = only.duplicate()
		if bodies.is_empty() and amb != null:
			for w in amb.walkers:
				if is_instance_valid(w["node"]) and not w["node"].dead and not w["node"].limp:
					bodies.append(w["node"])
			bodies.sort_custom(func(a, b): return a.global_position.distance_squared_to(who.global_position) < b.global_position.distance_squared_to(who.global_position))
		for body in bodies.slice(0, 8):
			if multiplayer.is_server():
				body.freeze = true
				body.linear_velocity = Vector3.ZERO
			var fwd: Vector3 = -body.global_transform.basis.z
			fwd.y = 0.0
			if fwd.length() < 0.1:
				fwd = Vector3.FORWARD
			fwd = fwd.normalized()
			for dir in [fwd, -fwd, fwd.cross(Vector3.UP), -fwd.cross(Vector3.UP)]:
				var at: Vector3 = body.global_position + dir * DIST
				var spot: Vector3 = main.ground(Vector3(at.x, 0.0, at.z))      # (its y is "this far above the ground")
				if absf(spot.y - body.global_position.y) > 2.5:
					why = "the ground %.1f m from %s is %.1f m off their height" % [DIST, body.name, spot.y - body.global_position.y]
					continue
				who.velocity = Vector3.ZERO
				who.global_position = spot + Vector3.UP * 0.05
				await _wait(0.4)
				await _aim_at(body)
				if _clear(body) and _off(body) < 2.0:
					return {"body": body}
				why = "%s: in the way, or the crosshair %.1f degrees off" % [body.name, _off(body)]
			if multiplayer.is_server() and only.is_empty():
				body.freeze = false
		await _wait(1.0)
		waited += 1.0 + 1.6
	return {"why": why}


## Turn the view until the middle of the screen is on `body`, as a hand on the mouse would.
func _aim_at(body: Node3D) -> void:
	for i in 12:
		var cam: Camera3D = get_viewport().get_camera_3d()
		if cam == null:
			return
		var local: Vector3 = cam.global_transform.affine_inverse() * body.global_position
		var yaw_err := atan2(-local.x, -local.z)
		var pitch_err := atan2(local.y, Vector2(local.x, local.z).length())
		me.rotation.y += yaw_err
		me.pitch = clampf(me.pitch + pitch_err, -1.3, 1.3)
		me.pivot.rotation.x = me.pitch
		await get_tree().physics_frame
		await get_tree().physics_frame


func _off(body: Node3D) -> float:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return 180.0
	return rad_to_deg((-cam.global_transform.basis.z).angle_to(body.global_position - cam.global_position))


func _cam_dist(body: Node3D) -> float:
	var cam: Camera3D = get_viewport().get_camera_3d()
	return cam.global_position.distance_to(body.global_position) if cam != null else -1.0


func _clear(body: Node3D) -> bool:
	var cam: Camera3D = get_viewport().get_camera_3d()
	var not_these: Array = [body.get_rid(), me.get_rid()]
	return me.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(cam.global_position, body.global_position, 0xFFFFFFFF, not_these)).is_empty()


# --- the control ----------------------------------------------------------------------------

func _event(key: bool) -> InputEvent:
	for e in InputMap.action_get_events("who"):
		if key and e is InputEventKey:
			var k := InputEventKey.new()
			k.physical_keycode = e.physical_keycode
			k.keycode = e.keycode if e.keycode != 0 else e.physical_keycode
			return k
		if not key and e is InputEventJoypadButton:
			var b := InputEventJoypadButton.new()
			b.button_index = e.button_index
			b.device = 0
			return b
	return null


## Tap the real input binding, read the active card, then tap again to close.
func _press(e: InputEvent, body: Node3D) -> Dictionary:
	var out := {"up": false, "name": "", "job": "", "text": "", "after": false, "took": -1.0, "target": null, "stats": false, "mind": []}
	if e == null:
		out["name"] = "(the action has no such binding)"
		return out
	await _press_for(e, false)
	var waited := 0.0
	while waited < 2.5 and not view._panel.visible:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	await _wait(0.3)
	out["up"] = view._panel.visible
	out["took"] = waited if out["up"] else -1.0
	out["name"] = str(view.card.get("name", "")) if out["up"] else ""
	out["job"] = str(view.card.get("job", "")) if out["up"] else ""
	out["target"] = view.target
	var words: Array = []
	for label in view._panel.find_children("*", "Label", true, false):
		if label.is_visible_in_tree():
			words.append(label.text)
	out["text"] = " | ".join(words)
	out["mind"] = [str(view.card.get("mood", "")), str(view.card.get("traits", "")), str(view.card.get("company", ""))]
	out["stats"] = view.pinned == null and view.following and view.card.get("full_health", 0) > 0 and view.card.has("health") and view.card.has("speed") and view._numbers.text.contains("Health ") and view._numbers.text.contains("mph") and view._distance.text.ends_with(" ft")
	await _press_for(e, false)
	await _wait(0.3)
	out["after"] = view._panel.visible or view.following
	return out


func _press_for(e: InputEvent, long_press: bool) -> void:
	var down: InputEvent = e.duplicate()
	down.pressed = true
	Input.parse_input_event(down)
	if long_press:
		var until := Time.get_ticks_msec() + 520
		while Time.get_ticks_msec() < until:
			await get_tree().physics_frame
	else:
		await get_tree().physics_frame
	var up: InputEvent = e.duplicate()
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().physics_frame


func _tap() -> void:
	await _press_for(_event(true), false)
	await _wait(0.6)


func _lock() -> void:
	await _press_for(_event(true), true)
	await _wait(0.6)


func _esc() -> void:
	var k := InputEventKey.new()
	k.keycode = KEY_ESCAPE
	k.physical_keycode = KEY_ESCAPE
	k.pressed = true
	Input.parse_input_event(k)
	await _wait(0.3)
	k = k.duplicate()
	k.pressed = false
	Input.parse_input_event(k)
	await _wait(0.2)


func _pin_ok(who: Node3D) -> bool:
	return view.pinned != null and is_same(view.pinned, who) and view._panel.visible and str(view.card.get("name", "")) != ""


## Item 531. Follow across two people without a second tap. Hold to lock through a turn.
func _pin_part(body: Node3D, expect: Dictionary) -> void:
	await _aim_at(body)
	await _tap()
	await _wait(0.8)
	_say(view.following and view.pinned == null and is_same(view.target, body) and view._panel.visible and str(view.card.get("name")) == expect["name"], "a tap follows %s's card, and it stays with the key let go (pinned %s, card up %s)" % [expect["name"], view.pinned != null, view._panel.visible])
	var other: Node3D = null
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	for w in amb.walkers:
		var n: Node3D = w["node"]
		if is_instance_valid(n) and not is_same(n, body) and not n.dead and not n.limp:
			other = n
			break
	var switched := false
	if other != null:
		other.freeze = true
		other.linear_velocity = Vector3.ZERO
		var cam: Camera3D = get_viewport().get_camera_3d()
		var ahead: Vector3 = -cam.global_transform.basis.z
		ahead.y = 0.0
		other.global_position = main.ground(Vector3(me.global_position.x, 0.0, me.global_position.z) + ahead.normalized().rotated(Vector3.UP, deg_to_rad(50.0)) * 8.0) + Vector3.UP * 0.05      # (well aside of the first: straight ahead, the look can still land on the one behind)
		await _aim_at(other)
		await _wait(0.8)
		switched = view.pinned == null and is_same(view.target, other) and view.card.get("who") == other.person
		await _lock()
		await _aim_at(body)
		switched = switched and _pin_ok(other) and view.card.get("who") == other.person
	_say(switched, "crosshair switched without a tap, then holding locked that person (%s)" % [view.pinned.name if view.pinned != null else "nobody"])
	if other != null:
		other.global_position += Vector3(0, 0, 300)
		await _wait(0.2)
	await _aim_at(body)             # (sending the other one away let the pin go, as "far": pin again first)
	await _lock()
	var again0 := _pin_ok(body)
	me.rotation.y += deg_to_rad(SIDE * 2.0)
	await _wait(0.3)
	await _tap()
	_say(again0 and view.pinned == null and view.unpinned_why == "tap" and not view._panel.visible, "a tap on nobody let go (pinned before %s, still pinned %s, why '%s', card up %s)" % [again0, view.pinned != null, view.unpinned_why, view._panel.visible])
	await _aim_at(body)
	await _lock()
	var again := _pin_ok(body)
	await _esc()
	_say(again and view.pinned == null and view.unpinned_why == "esc" and not view._panel.visible, "pinned again, Esc let go (pinned before: %s, after: %s, why '%s')" % [again, view.pinned != null, view.unpinned_why])
	await _aim_at(body)
	await _lock()
	var home: Vector3 = body.global_position
	body.global_position = home + Vector3(0, 0, 60)
	await _wait(0.4)
	var far_ok: bool = view.pinned == null and view.unpinned_why == "far"
	body.global_position = home
	_say(far_ok, "the person 60 m off: the pin let go (why '%s')" % view.unpinned_why)
	await _aim_at(body)
	await _lock()
	var again2 := _pin_ok(body)
	var stood: Vector3 = me.global_position      # (the player's `dead` is worked out from its health: die for real)
	main.combat.damage(me, 100000.0)
	await _wait(0.5)
	var dead_ok: bool = again2 and me.dead and view.pinned == null and view.unpinned_why == "dead"
	_say(dead_ok, "dying let go of the pin (pinned before %s, dead %s, why '%s')" % [again2, me.dead, view.unpinned_why])
	me.ask_back()
	for i in 100:
		if not me.dead:
			break
		await _wait(0.1)
	me.global_position = stood
	me.velocity = Vector3.ZERO
	await _wait(1.0)
	await _aim_at(body)
	await _lock()
	var again3 := _pin_ok(body)
	var spot: Vector3 = main.ground(me.global_position + Vector3(2.5, 0.6, 0))
	var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), spot), "transient": true})
	await _wait(1.0)
	var in_car := false
	if car != null:
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await _wait(1.0)
		in_car = me.vehicle == car
	_say(again3 and in_car and view.pinned == null and view.unpinned_why == "vehicle", "getting into a vehicle let go of the pin (pinned before %s, in the car %s, why '%s')" % [again3, in_car, view.unpinned_why])


## The guest's half: a hold locks, a tap on nobody lets go, Esc lets go.
func _guest_pin(body: Node3D) -> Dictionary:
	var out := {}
	await _aim_at(body)
	await _lock()
	await _wait(0.8)
	out["pin_up"] = _pin_ok(body)
	me.rotation.y += deg_to_rad(SIDE * 2.0)
	await _wait(0.3)
	out["pin_stays"] = _pin_ok(body)
	await _tap()
	out["pin_tap_off"] = view.pinned == null and not view._panel.visible
	await _aim_at(body)
	await _lock()
	await _esc()
	out["pin_esc"] = view.pinned == null and not view._panel.visible and view.unpinned_why == "esc"
	return out


func _key_name() -> String:
	var e: InputEvent = _event(true)
	return OS.get_keycode_string(e.keycode) if e != null else "?"


func _pad_name() -> String:
	var e: InputEvent = _event(false)
	if e != null:
		for token in Controls.BUTTONS:
			if int(Controls.BUTTONS[token]) == e.button_index:
				return str(token)
	return "?"


# --- verdicts -------------------------------------------------------------------------------

static func _has_digit(text: String) -> bool:
	for c in text:
		if c >= "0" and c <= "9":
			return true
	return false


func _say(ok: bool, what: String) -> void:
	said += 1
	print("CARD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _end() -> void:
	var want := PIN_EXPECTED if "--card-pin" in OS.get_cmdline_user_args() else EXPECTED
	if "--card-alone" in OS.get_cmdline_user_args() and want == PIN_EXPECTED:
		want -= 1
	if multiplayer.is_server() and said != want and failed == 0:
		print("CARD FAIL: %d verdicts, %d expected: a part did not run" % [said, want])
		failed += 1
	print("CARD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
