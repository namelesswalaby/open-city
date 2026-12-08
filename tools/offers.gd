extends Node
## Check: one offer at a time (objects job 5; docs/objects.md, section 6; core/offers.gd). The host alone:
##     -- --host --offers --port=N
##     -- --host --offers --offers-break=all --port=N   (nothing chooses: every offer in reach fires; must fail)
## A course on open ground near the spawn, everything within reach of the player together: a person
## 1.8 m ahead, a loose bench 1.1 m to the right (its seats facing the player), a car 3 m behind.
##   O0  the ground is clear: no offer there before the course is stood
##   O1  facing the person: one prompt on the screen, "[T] Talk" (the talk key; the talk mod's own and
##       the seats' prompts gone); the use key opens the talk box and does nothing else (not in the car,
##       not seated); exactly one thing done
##   O2  turned to the bench: the prompt changes to "[E] Sit"; the talk key does nothing; the use key
##       sits, and only that
##   O3  turned to the car: "[E] Get in"; the use key gets in, and only that
##   O4  facing nothing in reach of a seat or a person, the car not faced: the nearest (the car) is the
##       offer, and the prompt names it
## The modules moved keep their own checks: sit (tools/sit.gd), talk (tools/talk.gd), boards and cars.
## Ends with OFFERS: PASS or FAIL.

const People := preload("res://core/people.gd")
const EXPECTED := 5

var main: Node
var me: CharacterBody3D
var talk: Node
var offers: Node
var failed := 0
var said := 0


func run(m: Node) -> void:
	main = m
	name = "OffersCheck"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	offers = main.offers
	await _wait(1.5)
	talk = Hooks.get_node_or_null("base_talk")
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:time_of_day", 13.0)
	if talk == null or offers == null:
		_say(false, "the talk script (%s) and core/offers.gd (%s) are running" % [talk != null, offers != null])
		_end()
		return
	print("OFFERS fault: %s" % offers.fault if offers.fault != "" else "OFFERS on the host")

	# O0: a clear place: the first of a ring round the spawn where nothing is offered whichever way.
	var start := me.global_position
	var o := Vector3.INF
	for i in 16:
		var a := TAU * i / 16.0
		var p := start + Vector3(cos(a), 0, sin(a)) * (12.0 + 6.0 * (i % 3))
		p.y = main.city.stand_on(p) + 0.05
		if await _empty_at(p):
			o = p
			break
	_say(o.is_finite(), "O0 a clear place near the spawn, nothing offered there whichever way the player faces (%s)" % o)
	if not o.is_finite():
		_end()
		return

	# The course. The player faces -Z (rotation 0): ahead is -Z, its right +X, behind +Z.
	var person: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), _on(o + Vector3(0, 0, -1.8), 0.95)),
		"path": [o + Vector3(0, 0, -1.8)], "pick": _resident(), "armed": false, "fighter": false, "nerve": 0.8, "temper": 0.1, "transient": true})
	var bench_at := o + Vector3(1.1, 0, 0)
	bench_at.y = main.city.stand_on(bench_at) + 0.6
	var bench: Node3D = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(Vector3.UP, -PI / 2.0), bench_at)})     # (its -Z, the way a sitter looks, toward the player)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI / 2.0), _on(o + Vector3(0, 0, 3.0), 0.6)), "transient": true})
	await _wait(1.5)
	if person != null:
		person.freeze = true
		person.global_position = _on(o + Vector3(0, 0, -1.8), 0.95)
	if person == null or bench == null or car == null:
		_say(false, "the course stood: a person %s, a bench %s, a car %s" % [person != null, bench != null, car != null])
		_end()
		return
	print("OFFERS course at %s: the person %.2f m, the bench %.2f m, the car's door %.2f m" % [o, _flat(person.global_position, o), _flat(bench.global_position, o), car.reach_from(o)])

	# O1: facing the person.
	await _stand(o, 0.0)
	var r1 := await _try("use", "] Talk", "talk")
	_say(r1["ok"] and not talk.open.is_empty() and me.vehicle == null and me.seat == "",
		"O1 facing the person: %s; the talk box open %s, in the car %s, seated '%s'" % [r1["why"], not talk.open.is_empty(), me.vehicle != null, me.seat])
	talk._close()
	await _wait(0.3)

	# O2: turned right, to the bench.
	await _stand(o, -PI / 2.0)
	var before: int = offers.done.size()
	await _press("talk")
	var talk_quiet: bool = offers.done.size() == before and talk.open.is_empty()
	var r2 := await _try("use", "] Sit", "seat")
	_say(r2["ok"] and talk_quiet and me.seat != "" and me.vehicle == null and talk.open.is_empty(),
		"O2 turned to the bench: %s; the talk key did nothing (%s); seated '%s', in the car %s, talking %s" % [r2["why"], talk_quiet, me.seat, me.vehicle != null, not talk.open.is_empty()])
	me.unseat(false)
	await _wait(0.4)

	# O3: turned round, to the car.
	await _stand(o, PI)
	var r3 := await _try("use", "] Get in", "car")
	_say(r3["ok"] and me.vehicle == car and me.seat == "" and talk.open.is_empty(),
		"O3 turned to the car: %s; in it %s, seated '%s', talking %s" % [r3["why"], me.vehicle == car, me.seat, not talk.open.is_empty()])
	if me.vehicle != null:
		me._use()
		await _wait(0.6)

	# O4: turned left: the bench and the person beside or behind, the car beside: none faced; the nearest wins.
	await _stand(o, PI / 2.0)
	var w: Dictionary = offers.look(me)
	var faced := 0
	for x in offers.offers:
		faced += 1 if bool(x["faced"]) else 0
	_say(str(w.get("verb", "")) == "car" and faced == 0 and _prompt().ends_with("] Get in"),
		"O4 facing none of them: the offer %s (the car, the nearest of %d, none faced: %d faced), the prompt '%s'" % [w.get("verb", "none"), offers.offers.size(), faced, _prompt()])
	_end()


## Stand the player at `o` facing `yaw` (0: toward -Z), on foot, and let the offers look.
func _stand(o: Vector3, yaw: float) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = o
	me.rotation.y = yaw
	await _wait(0.5)
	me.global_position = Vector3(o.x, me.global_position.y, o.z)
	me.rotation.y = yaw
	await _wait(0.3)


## Is nothing offered at `p`, whichever way the player faces?
func _empty_at(p: Vector3) -> bool:
	me.velocity = Vector3.ZERO
	me.global_position = p
	await _wait(0.4)
	if absf(me.global_position.y - p.y) > 0.6 or not me.is_on_floor():
		return false
	for k in 4:
		me.rotation.y = k * PI / 2.0
		if not offers.collect(me).is_empty():
			return false
	return true


## The prompt names `want`, and only one prompt is up; then `key` is pressed: exactly one thing is
## done, and it is `verb`. {ok, why}.
func _try(key: String, want: String, verb: String) -> Dictionary:
	await _wait(0.3)
	var prompt := _prompt()
	var others := _other_prompts()
	var list: Array = []
	for x in offers.offers:
		list.append("%s %.1f m%s" % [x["verb"], float(x["d"]), " faced" if x["faced"] else ""])
	var before: int = offers.done.size()
	await _press(key)
	var did: Array = offers.done.slice(before)
	var ok := prompt.ends_with(want) and others.is_empty() and did.size() == 1 and str(did[0][0]) == verb
	return {"ok": ok, "why": "the prompt '%s' (want '…%s'), other prompts up %s, offered [%s]; the %s key did %s (want one: %s)" % [prompt, want, others, ", ".join(list), key, did, verb]}


func _prompt() -> String:
	return offers.prompt_text()


## Any prompt on the screen other than the offers' own (the talk mod's, the seats').
func _other_prompts() -> Array:
	var out: Array = []
	for n in [talk.get("_prompt")]:
		if n is CanvasItem and (n as CanvasItem).is_visible_in_tree():
			out.append(str(n.name))
	for n in main.find_children("SeatPrompt", "", true, false):
		if n is CanvasItem and (n as CanvasItem).is_visible_in_tree():
			out.append(str(n.name))
	return out


func _press(action: String) -> void:
	# The use key: what its press calls (core/player.gd reads keys only with a camera, which a headless
	# copy has not; tools/sit.gd does the same). The talk key: the key itself, as a player presses it.
	if action == "use":
		me._use()
		await _wait(0.5)
		return
	var key: InputEvent = null
	for e in InputMap.action_get_events(action):
		if e is InputEventKey:
			key = e
			break
	if key == null:
		print("OFFERS no key bound to %s" % action)
		return
	var ev: InputEvent = key.duplicate()
	ev.pressed = true
	Input.parse_input_event(ev)
	await get_tree().physics_frame
	var up: InputEvent = key.duplicate()
	up.pressed = false
	Input.parse_input_event(up)
	var waited := 0.0
	while waited < 1.2:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
		if action == "talk" or not talk.open.is_empty() or me.seat != "" or me.vehicle != null:
			if waited > 0.4:
				break


## Standing on the ground at `p`, `up` metres over it.
func _on(p: Vector3, up: float) -> Vector3:
	return Vector3(p.x, main.city.stand_on(p) + up, p.z)


## A resident of the town (core/people.gd), as tools/talk.gd stands them: talk answers only a person with a number.
func _resident() -> int:
	var cells: Array = People.home_cells()
	return People.number(cells[0], 0) if not cells.is_empty() else 7711


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _say(ok: bool, what: String) -> void:
	said += 1
	print("OFFERS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _end() -> void:
	if said != EXPECTED and failed == 0:
		print("OFFERS FAIL: %d verdicts, %d expected: a part did not run" % [said, EXPECTED])
		failed += 1
	print("OFFERS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
