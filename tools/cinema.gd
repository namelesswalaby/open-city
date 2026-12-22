extends Node
## Check: a film at the picture house, from data alone (item 796; mods/base/scripts/cinema.gd,
## mods/base/cinemas/test_cinema.json, mods/base/films/last_bus.json, the test place tools/cinema_place.tscn).
## The host stands the test place on open ground by the player, shares where, and waits for a guest, which
## stands it there too. The clock is held (day length 0) and moved by hand. Through the real offers and seats:
##   F1 at 17:00 closed: the booth says the next show is at 18:00, nobody there, the booth offers nothing;
##   F2 at 17:36 the doors open: the audience is made and walks in from the door; at the booth the offer is a
##      ticket; Use takes the price from the purse and gives a ticket; asked again, nothing more is taken;
##   F3 every audience member reaches a seat and sits; the player sits in a free one (the offer is "Sit");
##   F4 at 18:00 the film plays: every shot's picture on the screen in order, its caption under it, the
##      score playing; standing in front of the screen is a scene ("Down in front!"), sat again it goes on;
##   F5 the film ends: the audience gets up and walks out of the door, then the place is closed again, the
##      tickets gone, the next show 20:30;
##   F6 the 20:30 show: bought and sat, then stood in the room until the audience is fed up and some leave
##      mid-film, then walked off: the house says seat N walked out.
## The guest (the same scene, --join) draws from the host's record alone and at every change compares its
## booth's words, its screen's picture and its audience with the record; CINEMA guest: PASS once it has seen
## every shot of the film and the audience go.
##     godot --headless --path . tools/cinema.tscn -- --host --cinema-check  (and: tools/cinema.tscn -- --join=127.0.0.1)
## Ends with CINEMA: PASS or FAIL. Made faults: --cinema-break=crowd (nobody comes: F2 and F3 fail),
## --cinema-break=free (no money taken: F2 fails), --cinema-break=guest (the guest's screen sticks: the guest fails).

const PLACE := preload("res://tools/cinema_place.tscn")
const SHARED_AT := "cinema_check_at"

var main: Node
var me: Node3D
var keeper: Node
var place: Node3D
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("CINEMA %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run() -> void:
	main = get_parent()
	get_tree().create_timer(240.0).timeout.connect(func():
		print("CINEMA%s: FAIL (timed out)" % (" guest" if not multiplayer.is_server() else ""))
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	keeper = get_node_or_null("/root/Hooks/base_cinema")
	if keeper == null:
		print("CINEMA: FAIL no keeper (mods/base/scripts/cinema.gd) was loaded")
		get_tree().quit(1)
		return
	if multiplayer.is_server():
		await host()
	else:
		await guest()


func _stand_place(at: Vector3) -> void:
	place = PLACE.instantiate()
	main.add_child(place)
	place.global_position = at


func _stand(p: Node3D, local: Vector3, look: Vector3) -> void:
	var at := p.global_transform * Vector3(local.x, 0.0, local.z)
	at.y = main.city.stand_on(at) + 0.2
	me.teleport(at)
	var to := p.global_transform * look - at
	to.y = 0.0
	if to.length() > 0.01:
		me.global_basis = Basis.looking_at(to.normalized(), Vector3.UP)
	await _wait(0.8)


## The nearest open, level patch by the spawn for the cinema (12 by 16 m): nothing solid 0.3 m to 2.3 m up.
func _clear_spot() -> Vector3:
	var space := me.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(13.0, 2.0, 17.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.exclude = [me.get_rid()]
	var tries: Array = []
	for dx in range(-60, 61, 6):
		for dz in range(-60, 61, 6):
			tries.append(Vector3(dx, 0, dz))
	tries.sort_custom(func(a, b): return a.length() < b.length())
	for d: Vector3 in tries:
		var at := me.global_position + d
		at.y = main.city.stand_on(at)
		var lo := INF
		var hi := -INF
		for c in [Vector3(-6, 0, -8), Vector3(6, 0, -8), Vector3(-6, 0, 8), Vector3(6, 0, 8)]:
			var y: float = main.city.stand_on(at + c)
			lo = minf(lo, y)
			hi = maxf(hi, y)
		if hi - lo > 0.3:
			continue
		q.transform = Transform3D(Basis(), at + Vector3(0.0, 1.3 + hi - at.y, 0.0))
		if space.intersect_shape(q, 1).is_empty():
			return at
	print("CINEMA FAIL: no open patch for the test place near the spawn")
	return me.global_position


func _rec(k: String) -> Dictionary:
	return (Net.shared.get("cinema", {}) as Dictionary).get(k, {})


func _voice(k: String) -> String:
	var pl: Dictionary = keeper.places.get(k, {})
	return str(pl["voice"].text) if not pl.is_empty() and is_instance_valid(pl["voice"]) else "(no booth)"


func _hour(h: float) -> void:
	Rules.set_value("base:time_of_day", h)
	await _wait(0.8)


func _dos(k: String) -> Array:
	return (_rec(k).get("crowd", []) as Array).map(func(c): return str(c["do"]))


func _until(cond: Callable, most: float) -> float:
	var t := 0.0
	while not cond.call() and t < most:
		await _wait(0.25)
		t += 0.25
	return t


## A free seat's number (from 0), its key, and the spot behind it to sit from.
func _free_seat(k: String) -> int:
	var seats: Array = keeper.seats_of(keeper.cinemas["test_cinema"])
	for i in seats.size():
		var key := "fixed:cinema:%s:%d" % [k, i]
		if keeper.seat_places.has(key) and not (Net.shared.get("seats", {}) as Dictionary).has(key):
			return i
	return -1


func _sit(cin: Node3D, k: String) -> int:
	var n := _free_seat(k)
	var s: Vector3 = keeper.seats_of(keeper.cinemas["test_cinema"])[maxi(n, 0)]
	await _stand(cin, Vector3(s.x, 0, s.z + 0.9), Vector3(s.x, 0, s.z))
	var won: Dictionary = main.offers.look(me)
	var want := "fixed:cinema:%s:%d" % [k, n]
	main.offers.press(me, "use")
	await _wait(0.8)
	_say(str(me.get("seat")) == want, "sat in seat %d: the offer was '%s' on '%s', now '%s'" % [n + 1, won.get("label", ""), won.get("thing", ""), me.get("seat")])
	return n


func _buy(cin: Node3D, k: String, key: String, tag: String) -> void:
	await _stand(cin, Vector3(0.0, 0, 5.6), Vector3(0.0, 0, 6.5))
	var won: Dictionary = main.offers.look(me)
	_say(str(won.get("verb", "")) == "ticket", "%s at the booth the offer is '%s' (%s)" % [tag, won.get("verb", ""), won.get("label", "")])
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(main.economy.purse(key) == purse - 8 and (_rec(k).get("tickets", {}) as Dictionary).has(str(int(me.get("peer_id")))),
		"%s a ticket bought: the purse %d -> %d (8), the booth says '%s'" % [tag, purse, main.economy.purse(key), _voice(k)])


func host() -> void:
	main.economy.force = 1
	Rules.set_value("base:day_length", 0.0)          # the clock held: the check moves it
	await _hour(17.0)
	var at := _clear_spot()
	Net.share(SHARED_AT, [at.x, at.y, at.z])
	_stand_place(at)
	for e in main.entities.get_children():
		if e is RigidBody3D and Vector2(e.global_position.x - at.x, e.global_position.z - at.z).length() < 14.0:
			e.queue_free()
	print("CINEMA the test place stands at %s" % at.snappedf(0.01))
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 90.0:
		await _wait(0.5)
		t += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined after %.1f s" % t)
	await _wait(4.0)
	var cin := place.get_node("Cinema") as Node3D
	var k: String = keeper.key_of("test_cinema", cin.global_position)
	var conf: Dictionary = keeper.cinemas["test_cinema"]
	var lines: Dictionary = conf["lines"]
	var key := "peer %d" % int(me.get("peer_id"))

	# --- F1: closed.
	await _stand(cin, Vector3(0.0, 0, 5.6), Vector3(0.0, 0, 6.5))
	var won: Dictionary = main.offers.look(me)
	_say(str(_rec(k).get("stage", "")) == "closed" and _voice(k) == str(lines["closed"]) % "18:00" and str(won.get("verb", "")) != "ticket" and (_rec(k).get("crowd", []) as Array).is_empty(),
		"F1 at 17:00 closed: '%s', the booth offers '%s'" % [_voice(k), won.get("verb", "")])

	# --- F2: the doors open; a ticket.
	await _hour(17.6)
	_say(str(_rec(k).get("stage", "")) == "doors" and _dos(k).size() == 6 and _dos(k).has("come"),
		"F2 at 17:36 the doors are open: '%s', the audience %s" % [_voice(k), _dos(k)])
	await _wait(1.0)
	var walker: Node3D = keeper.places[k]["holder"].get_node_or_null("Crowd0")
	var door: Vector3 = cin.global_transform * keeper._v(conf["door"])
	_say(walker != null and walker.global_position.distance_to(door) < 6.0 and walker.global_position.distance_to(door) > 0.5,
		"F2 the first comes in from the door: %.1f m in" % (walker.global_position.distance_to(door) if walker != null else -1.0))
	await _buy(cin, k, key, "F2")
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(main.economy.purse(key) == purse and _voice(k) == str(lines["have"]), "F2 asked again: '%s', nothing taken" % _voice(k))

	# --- F3: they sit; so does the player.
	t = await _until(func(): return _dos(k).size() == 6 and _dos(k).all(func(d): return d == "sit"), 30.0)
	_say(_dos(k).size() == 6 and _dos(k).all(func(d): return d == "sit"), "F3 the audience sat after %.1f s: %s" % [t, _dos(k)])
	await _wait(0.5)
	var seats_ok := true
	for c: Dictionary in _rec(k).get("crowd", []):
		var w: Node3D = keeper.places[k]["holder"].get_node_or_null("Crowd%d" % (_rec(k)["crowd"] as Array).find(c))
		var s: Vector3 = cin.global_transform * keeper.seats_of(conf)[int(c["seat"])]
		if w == null or Vector2(w.global_position.x - s.x, w.global_position.z - s.z).length() > 0.2 \
				or keeper.seat_places.has("fixed:cinema:%s:%d" % [k, int(c["seat"])]):
			seats_ok = false
	_say(seats_ok, "F3 each sits in their seat, and their seats are not offered")
	var mine := await _sit(cin, k)

	# --- F4: the film.
	await _hour(18.0)
	_say(str(_rec(k).get("stage", "")) == "playing" and _voice(k) == str(lines["starting"]), "F4 at 18:00: '%s'" % _voice(k))
	var film: Dictionary = keeper.film_of(conf)
	var shown := {}
	var caps_ok := true
	var sound_ok: bool = (keeper.places[k]["sound"] as AudioStreamPlayer3D).stream != null
	var scene_said := false
	var rose := false
	t = 0.0
	while str(_rec(k).get("stage", "")) == "playing" and t < 40.0:
		var n := int(_rec(k).get("shot", -1))
		rose = rose or _dos(k).has("go") or _dos(k).has("gone")
		await _wait(0.4)
		t += 0.4
		if n >= 0 and int(keeper.places[k]["shot_drawn"]) == n:
			shown[n] = keeper.showing(k)
			caps_ok = caps_ok and str(keeper.places[k]["caption"].text) == str(film["shots"][n]["caption"])
		if n == 1 and not scene_said:            # stand in front of the screen a while
			me.unseat()
			await _stand(cin, Vector3(0.0, 0, -5.0), Vector3(0.0, 0, 0.0))
			var s0 := t
			t += await _until(func(): return _voice(k) == str(lines["scene"]), 8.0)
			scene_said = _voice(k) == str(lines["scene"])
			_say(scene_said, "F4 stood in front of the screen: after %.1f s the audience says '%s'" % [t - s0, _voice(k)])
			var n2 := _free_seat(k)
			var s: Vector3 = keeper.seats_of(conf)[mine if n2 < 0 else n2]
			await _stand(cin, Vector3(s.x, 0, s.z + 0.9), Vector3(s.x, 0, s.z))
			main.offers.press(me, "use")
			await _wait(0.8)
			t += 2.4
	var wanted := {}
	for i in (film["shots"] as Array).size():
		wanted[i] = str(film["shots"][i]["picture"])
	_say(shown == wanted, "F4 the screen showed %s (want %s)" % [shown, wanted])
	_say(caps_ok and sound_ok, "F4 the captions under each shot, the score loaded: %s %s" % [caps_ok, sound_ok])
	_say(not rose and _dos(k).size() == 6, "F4 nobody got up during the film over one short scene")

	# --- F5: the end; they leave; closed.
	_say(str(_rec(k).get("stage", "")) == "out" and _voice(k) == str(lines["ended"]) and _dos(k).has("go"), "F5 the film ended: '%s', %s" % [_voice(k), _dos(k)])
	me.unseat()
	t = await _until(func(): return str(_rec(k).get("stage", "")) == "closed", 30.0)
	await _wait(0.5)
	var left: int = keeper.places[k]["holder"].get_children().filter(func(n): return str(n.name).begins_with("Crowd")).size()
	_say(str(_rec(k).get("stage", "")) == "closed" and left == 0 and (_rec(k).get("tickets", {}) as Dictionary).is_empty() and _voice(k) == str(lines["closed"]) % "20:30",
		"F5 after %.1f s all gone (%d drawn), closed: '%s'" % [t, left, _voice(k)])

	# --- F6: the 20:30 show, a scene that drives them out, and a walk-out.
	await _hour(20.1)
	await _buy(cin, k, key, "F6")
	await _until(func(): return _dos(k).size() > 0 and _dos(k).all(func(d): return d == "sit"), 30.0)
	await _sit(cin, k)
	await _hour(20.5)
	me.unseat()
	await _stand(cin, Vector3(0.0, 0, -5.0), Vector3(0.0, 0, 0.0))
	t = await _until(func(): return _voice(k) == str(lines["fed_up"]) and _dos(k).has("go"), 16.0)
	_say(_voice(k) == str(lines["fed_up"]) and _dos(k).has("go") and str(_rec(k).get("stage", "")) == "playing", "F6 stood %.1f s: '%s', %s, the film still running" % [t, _voice(k), _dos(k)])
	await _stand(cin, Vector3(0.0, 0, 30.0), Vector3(0.0, 0, 40.0))
	await _until(func(): return _voice(k).ends_with("walked out. Their loss."), 4.0)
	_say(_voice(k).begins_with("Seat ") and _voice(k).ends_with("walked out. Their loss.") and bool(_rec(k)["tickets"][str(int(me.get("peer_id")))]["out"]),
		"F6 walked off: '%s'" % _voice(k))
	await _wait(3.0)
	print("CINEMA: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The guest: stands the place where the host says, and checks that what it draws is what the record says.
func guest() -> void:
	var t := 0.0
	while not Net.shared.has(SHARED_AT) and t < 60.0:
		await _wait(0.25)
		t += 0.25
	if not Net.shared.has(SHARED_AT):
		print("CINEMA guest: FAIL the host never said where the place is")
		get_tree().quit(1)
		return
	var a: Array = Net.shared[SHARED_AT]
	_stand_place(Vector3(float(a[0]), float(a[1]), float(a[2])))
	var aside := place.global_position + Vector3(9, 0, 12)
	aside.y = main.city.stand_on(aside) + 0.2
	me.teleport(aside)
	var shots := {}
	var went := false
	var bad := 0
	var last := ""
	while t < 220.0:
		await _wait(0.3)
		t += 0.3
		if multiplayer.get_peers().is_empty():      # the host has gone: judge what was seen
			break
		var all: Dictionary = Net.shared.get("cinema", {})
		var now := JSON.stringify(all)
		if now == last:
			continue
		last = now
		for i in 8:                     # judge a record the keeper has drawn
			await _wait(0.3)
			all = Net.shared.get("cinema", {})
			var drawn := true
			for k in all:
				if keeper.places.has(k) and str(keeper.places[k]["drawn"]) != JSON.stringify(all[k]):
					drawn = false
			if drawn:
				break
		for k in all:
			var rec: Dictionary = all[k]
			if not keeper.places.has(k):
				print("CINEMA guest FAIL: no place %s drawn here" % k)
				bad += 1
				continue
			var pl: Dictionary = keeper.places[k]
			var shot := int(rec.get("shot", -1))
			var same := _voice(k) == str(rec.get("line", "")) and int(pl["shot_drawn"]) == shot
			var film: Dictionary = keeper.film_of(pl["conf"])
			if shot >= 0:
				same = same and keeper.showing(k) == str(film["shots"][shot]["picture"])
				if same:
					shots[shot] = true
			var crowd: Array = rec.get("crowd", [])
			for i in crowd.size():
				var w = pl["holder"].get_node_or_null("Crowd%d" % i)
				if (w != null) != (str(crowd[i]["do"]) != "gone"):
					same = false
				if str(crowd[i]["do"]) == "go":
					went = true
			print("CINEMA guest sees %s: %s shot %d, '%s', %s" % [k, rec.get("stage", ""), shot, _voice(k), "the same as the record" if same else "NOT the same as the record"])
			if not same:
				bad += 1
		# Done once the first show is over and the house has moved on (closed, or the next show's doors: the
		# host may open them before this machine judges the closed record).
		if shots.size() >= 6 and went and str((all.values()[0] as Dictionary).get("stage", "")) in ["closed", "doors"]:
			break
	var ok := bad == 0 and shots.size() >= 6 and went
	print("CINEMA guest: %s" % ("PASS" if ok else "FAIL (%d differ, shots seen %s, audience went %s)" % [bad, shots.keys(), went]))
	get_tree().quit(0 if ok else 1)
