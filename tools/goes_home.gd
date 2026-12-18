extends Node
## Check (item 610): a walker followed home goes in. Somebody whose errand (mods/base/scripts/ambient.gd
## _errands, _send_on) ends at one of their own places (home, work, their evening's: core/people.gd
## place, place_kind) stays errands.json's "own_stay" seconds and goes in, though a player is watching;
## somebody who arrives anywhere else, watched, does not go in (as before). Also: place_kind gives the
## same block as place for a hundred residents, and the person carries the meta "heading". Item 608: the person
## card says "On the way home" for the one going home, a street errand's label for one on an errand, and every
## evening spent out has its "going" (evenings.json). Made fault --card-break=doing (the card says only
## Walking or Standing, as before): FAIL.
##     -- --host --goeshome [--port=N]
## Made fault --home-break=view (nobody goes in at their own place while seen, as before): GOESHOME: FAIL.
## Ends with GOESHOME: PASS or FAIL.

const People := preload("res://core/people.gd")

var main: Node
var me: Node3D
var failed := 0


func run(m: Node, _mode: String = "") -> void:
	main = m
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(3.0)
	var ambient: Node = Hooks.get_node("base_ambient")

	# 0. place_kind agrees with place
	var agree := 0
	var asked := 0
	for who in People.everyone().slice(0, 100):
		for hour in [8.0, 13.0, 21.0]:
			asked += 1
			var k := People.place_kind(who, hour)
			if k != "" and People.describe(who)[k] == People.place(who, hour):
				agree += 1
	_say(asked > 0 and agree == asked, "place_kind names the block place gives (%d of %d)" % [agree, asked])

	# 1. two walkers, watched from 8 m: one arrives home, one arrives somewhere else
	var pair := _two(ambient)
	_say(pair.size() == 2, "two walkers to watch (%d on foot)" % ambient.walkers.size())
	if pair.size() < 2:
		_end()
		return
	var home: Dictionary = pair[0]
	var other: Dictionary = pair[1]
	var a: Node3D = home["node"]
	var b: Node3D = other["node"]
	b.global_position = a.global_position + Vector3(1.5, 0, 0)
	_route(ambient, home, "home")
	_route(ambient, other, "")
	_say(str(a.get_meta("heading", "")) == "home" and not b.has_meta("heading"), "the one going home carries heading \"home\", the other none")
	var seen_all := true
	var a_gone := -1.0
	var t := 0.0
	var b_seen := true
	var people: Node = Hooks.get_node_or_null("base_people")
	var a_said := {}
	var b_said := {}
	while t < 14.0:
		if people != null and a_gone < 0.0 and is_instance_valid(a) and not a.arrived:
			a_said[str(people.card_for(a, 1).get("activity", ""))] = true
		if people != null and is_instance_valid(b) and t < 3.0:
			b_said[str(people.card_for(b, 1).get("activity", ""))] = true
		var gone := a_gone >= 0.0 or not is_instance_valid(a)
		if not gone:
			_face(a.global_position)
		elif is_instance_valid(b):
			_face(b.global_position)
			b_seen = b_seen and ambient._in_view(main, b.global_position) < INF
		await _wait(0.25)
		t += 0.25
		if a_gone < 0.0 and (not is_instance_valid(a) or a.is_queued_for_deletion()):
			a_gone = t
		elif a_gone < 0.0 and ambient._in_view(main, a.global_position) == INF:
			seen_all = false
	_say(a_gone > 0.0 and seen_all, "arrived home, watched from 8 m, they went in (%.1f s after setting off; seen all the while %s)" % [a_gone, seen_all])
	_say(is_instance_valid(b) and not b.is_queued_for_deletion() and ambient.walkers.any(func(w): return w["node"] == b), "the one who arrived somewhere else, watched (seen all the while %s), is still out (as before)" % b_seen)
	# 2. (item 608) the person card says what they have decided
	_say(a_said.has("On the way home") and not b_said.has("On the way home"), "the card of the one going home said \"On the way home\" (%s); the other's did not (%s)" % [", ".join(a_said.keys()), ", ".join(b_said.keys())])
	if people != null and is_instance_valid(b):
		var kept: Dictionary = b.errand
		b.errand = {"name": "looks_in_shop", "steps": [], "i": 0, "since": 0.0}       # (read at once and put back: no frame passes)
		var label := str(people.card_for(b, 1).get("activity", ""))
		b.errand = kept
		_say(label == "Looks in a shop", "somebody on a street errand: the card gives its label from street_errands.json (\"%s\")" % label)
	var goings := 0
	var places := 0
	for e in People.evenings:
		if e.get("at") is Array and not (e["at"] as Array).is_empty():
			places += 1
			goings += 1 if str(e.get("going", "")) != "" else 0
	_say(places > 0 and goings == places, "every evening spent out has a \"going\" for the card (%d of %d)" % [goings, places])
	print("GOESHOME went in at their own place: %d (errands went in %d all told)" % [int(ambient.stats.get("went_in_own", 0)), int(ambient.stats.get("errands_went_in", 0))])
	_end()


## Two walkers on their own, not in a party, alive.
func _two(ambient: Node) -> Array:
	var out: Array = []
	for w: Dictionary in ambient.walkers:
		var n: Node = w["node"]
		if is_instance_valid(n) and not n.dead and n.party == "" and n.party_leader == null and n.scared <= 0.0 and n.angry <= 0.0:
			out.append(w)
			if out.size() == 2:
				break
	return out


## A short one-way errand 3 m along the sidewalk, ending at their own place (`kind`) or not ("").
func _route(ambient: Node, w: Dictionary, kind: String) -> void:
	var n: Node3D = w["node"]
	var from := n.global_position
	var to := from + Vector3(0, 0, 3)
	n.path = [from, to]
	n.path_i = 1
	n.crossings = PackedInt32Array()
	n.one_way = true
	n.arrived = false
	n._back_to = null
	n.errand = {}
	w.erase("stay")
	w["set_off"] = 0.0
	ambient._set_heading(w, kind)
	if kind == "":
		w["stay"] = 30.0                    # (a long stay, then they are routed on: never in, while seen)


## The player 8 m off, facing them.
func _face(there: Vector3) -> void:
	var at := there + Vector3(-8, 0, 0)
	me.global_position = main.ground(at) + Vector3.UP
	me.velocity = Vector3.ZERO
	var dir := there - me.global_position
	me.rotation.y = atan2(-dir.x, -dir.z)


func _end() -> void:
	print("GOESHOME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("GOESHOME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
