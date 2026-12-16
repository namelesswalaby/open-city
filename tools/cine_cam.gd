extends Node
## Check: the cinematic camera while riding (core/cine_cam.gd; item 323). On the region (its line
## runs in the open, on decks and under the land):
##     -- --host --cinecam --map=base:region
## Verdicts:
##   round      every ride, train 0, looked at every second over a whole round of it (both ways):
##              every kind of shot that is offered, and every shot the camera picks there, stands
##              where it may: never under the land outside a line's box, never in a box's walls or
##              roof, and the front shot inside the lead car's hollow. Every kind is offered
##              somewhere (the portal shot where the ride has a portal); in a tunnel no trackside,
##              high or alongside shot is offered
##   loading    (item 315) a spot nobody has loaded is refused as "still loading"; the player's own
##              square is not
##   ride       the local player put aboard train 0's middle car: the view key cycles third, first,
##              cinematic; over 25 s it cuts between shots, each held hold_min to hold_max s, its
##              camera the current one and never under the land; walking keeps it; another key
##              leaves it and the player's own camera is current again
## Made fault: --cinecam-break=wall (the camera's safe_at passes everything): "round" FAILS. Ends
## CINECAM: PASS or FAIL.

const CineCam := preload("res://core/cine_cam.gd")
const VERDICTS := 3

var main: Node
var failed: Array = []
var said := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return main.trains != null and not main.trains.circuits.is_empty() and main.trains.clock_known(), 90.0)
	var me: Node = main.local_player()
	var cine: Node = CineCam.new()
	me.add_child(cine)
	cine.setup(me, main)
	cine.rng.seed = 323
	_round(cine)
	_loading(cine, me)
	cine.queue_free()
	await _ride(me)
	_finish()


func _bad_spot(p: Vector3) -> String:
	var u: Dictionary = main.city.under_at(p)
	if u.is_empty():
		var h: float = main.city.height(p.x, p.z)
		var opened: bool = not main.trains.lines.hole_at(p.x, p.z).is_empty()
		return "" if p.y >= h or opened else "%.1f m under the land" % (h - p.y)
	if p.y <= float(u["floor"]) or p.y >= float(u.get("roof", INF)):
		return "in the box's floor or roof"
	return ""


func _round(cine: Node) -> void:
	var trains = main.trains
	var bad: Array = []
	var told: Array = []
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		var period := float(c["period"])
		var t0: float = trains.now()
		var offered := {}
		var picked := {}
		var looks := 0
		var parts: Array = trains.lines._line(ride).get("parts", [ride])
		var has_portal := false
		for p: Dictionary in trains.lines.portals:
			if str(p["line"]) in parts:
				has_portal = true
		var last := ""
		var k := 0
		var open_looks := 0
		while k <= int(period):
			var info: Dictionary = CineCam.train_info(trains, ride, 0, t0 + k)
			k += 1
			looks += 1
			var tunnel: bool = not main.city.under_at((info["mid"] as Vector3) + Vector3.UP * 1.5).is_empty()
			if not tunnel:
				open_looks += 1
			for kind: String in CineCam.KINDS:
				var s: Dictionary = cine.shot_at(kind, info, false)
				if not (s.has("pos") or s.has("local")):
					continue
				offered[kind] = int(offered.get(kind, 0)) + 1
				var p := CineCam.where(s, info)
				# (The front stands inside the lead car, wherever the car is: in a station's hall under the land, which is
				# only known once built near a player, the land test would wrongly say "under the land". Its test is the car's hollow.)
				var why := _bad_spot(p) if kind != "front" else ""
				if kind == "front":
					var inside: AABB = trains.car_inside(c["car"], true, true)
					if not inside.grow(-0.05).has_point((info["xf"] as Transform3D).affine_inverse() * p):
						why = "out of the lead car's hollow"
				if tunnel and kind in ["trackside", "high", "alongside"]:
					why = "offered in a tunnel"
				if why != "" and bad.size() < 40:
					var near := INF
					for pp: Dictionary in trains.lines.portals:
						near = minf(near, ((pp["xf"] as Transform3D).origin - p).length())
					bad.append("%s %s at %.0f s (x %.0f, %s): %s %s (a portal %.0f m off; the car's floor at %s)" % [ride, kind, k - 1.0, float(info["x"]), info["leg"], why, p, near, (info["xf"] as Transform3D).origin])
			var s2: Dictionary = cine.pick(info, false, last)
			last = str(s2["kind"])
			picked[last] = int(picked.get(last, 0)) + 1
			var why2 := _bad_spot(CineCam.where(s2, info)) if last != "front" else ""
			if why2 != "" and bad.size() < 40:
				bad.append("%s picked %s at %.0f s: %s" % [ride, last, k - 1.0, why2])
		for kind: String in CineCam.KINDS:
			if kind == "portal" and not has_portal:
				continue
			# (A ride wholly under the land, Megacorp's Wendwater line, Windows 189, rightly offers no outside
			# shot: those are wanted only of a ride that comes into the open somewhere. Item 346.)
			if kind in ["trackside", "high", "alongside"] and open_looks == 0:
				continue
			if not offered.has(kind):
				bad.append("%s: %s never offered in a whole round" % [ride, kind])
		told.append("%s: %d looks (%d in the open) over %.0f s; offered %s; picked %s" % [ride, looks, open_looks, period, offered, picked])
	_verdict("round", bad.is_empty(), "; ".join(told) + ("" if bad.is_empty() else ". WRONG (%d): %s" % [bad.size(), "; ".join(bad.slice(0, 5))]))


func _loading(cine: Node, me: Node3D) -> void:
	var info := {"mid": me.global_position, "train": false, "body": me}
	var far := me.global_position + Vector3(6000.0, 0.0, 6000.0)
	far.y = main.city.height(far.x, far.z) + 30.0
	var near := me.global_position + Vector3.UP * 30.0
	var w_far: String = cine.safe_at(far, info, true)
	var w_near: String = cine.safe_at(near, info, true)
	_verdict("loading", w_far == "still loading" and w_near != "still loading", "6 km off: \"%s\"; over the player: \"%s\"" % [w_far, w_near])


func _key(code: Key) -> InputEventKey:
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.physical_keycode = code
	ev.pressed = true
	return ev


func _action_key(action: String) -> InputEvent:
	for ev: InputEvent in InputMap.action_get_events(action):
		if ev is InputEventKey:
			var e: InputEventKey = ev.duplicate()
			e.pressed = true
			return e
	return null


## A middle car of any train that is built (cars are made near players): its name "Train_<ride>_<n>_<k>".
func _a_car(trains: Node) -> Node3D:
	for ch: Node in trains.get_children():
		var nm := String(ch.name)
		if nm.begins_with("Train_") and ch is Node3D and not trains.car_state(nm).is_empty():
			var st: Dictionary = trains.car_state(nm)
			if int(st["k"]) == int(trains.circuits[st["line"]]["cars"]) / 2:
				return ch
	return null


func _ride(me: Node) -> void:
	var trains = main.trains
	var problems: Array = []
	var car: Node3D = null
	# Cars are built near a player (core/trains.gd): go to the first train found in the open, and stay
	# there. (Every open train in turn, all in one frame, left the player at the last one: once a second
	# line came (Windows 189), a car already built far behind was then boarded away from where the
	# player was standing, and they were not kept aboard: item 346.)
	var went := false
	for ride: String in trains.circuits:
		for n in int(trains.circuits[ride]["n"]):
			var place: Vector3 = trains.lines.place_at(ride, float(trains.train_at(ride, n)["x"]))
			if not went and trains.lines.under_at(place + Vector3.UP * 1.5).is_empty() and _a_car(trains) == null:
				me.global_position = place + Vector3.UP * 1.0
				went = true
	await _until(func(): return _a_car(trains) != null, 30.0)
	car = _a_car(trains)
	if car == null:
		_verdict("ride", false, "no train's car is built anywhere")
		return
	# Board once the city round the car is built and the frames are short again (item 560): put aboard in
	# the long frames of loading, a player was held for their ground or not yet taken by the car while
	# it ran 10 m on, and was left in the car behind (Windows 386's sweep, twice).
	await _until(func(): return car != null and is_instance_valid(car) and main.city.solid_at(car.global_position), 20.0)
	var quiet := 0
	var waited := 0.0
	while quiet < 30 and waited < 20.0:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		waited += dt
		quiet = quiet + 1 if dt < 0.05 else 0
	car = _a_car(trains)
	if car == null:
		_verdict("ride", false, "no train's car is built anywhere")
		return
	var car_name := String(car.name)
	me.make_view()          # (headless makes no view, and without one the player takes no keys: tools/handplay.gd does the same)
	me.global_position = car.global_transform * Vector3(0.0, 0.3, 0.0)
	me.set("aboard", car_name)
	me.set("aboard_at", Vector3(0.0, 0.3, 0.0))
	await get_tree().create_timer(0.5).timeout
	if str(me.get("aboard")) != car_name:
		problems.append("not kept aboard (%s)" % me.get("aboard"))
	var view := _action_key("view")
	me.set("first_person", false)
	me._unhandled_input(view)
	var first := bool(me.get("first_person"))
	me._unhandled_input(view)
	var on: bool = me.cine_on()
	if not first or not on:
		problems.append("the view key did not go third, first, cinematic (first %s, cinematic %s)" % [first, on])
	var cine: Node = me.get("_cine")
	var cuts0 := int(cine.stats["cuts"]) if cine != null else 0
	var held: Array = []
	var since := 0.0
	var last_kind := ""
	var t := 0.0
	var under := 0
	while t < 25.0 and cine != null and cine.on:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		since += dt
		if str(cine.shot.get("kind", "")) != last_kind or int(cine.stats["cuts"]) > cuts0 + held.size() + 1:
			if last_kind != "":
				held.append([last_kind, since])
			last_kind = str(cine.shot.get("kind", ""))
			since = 0.0
		if not cine.cam.current:
			problems.append("its camera not the current one at %.1f s" % t)
			break
		if _bad_spot(cine.cam.global_position) != "" and str(cine.shot.get("kind", "")) != "front":
			under += 1
	if under > 0:
		problems.append("%d frames under the land" % under)
	var c2 := CineCam.conf()
	var cut_count := int(cine.stats["cuts"]) - cuts0 if cine != null else 0
	if cut_count < 2:
		problems.append("only %d cuts in 25 s" % cut_count)
	# (A moving shot may be cut early where it would go into a wall: only a hold over hold_max is wrong.)
	for h: Array in held:
		if float(h[1]) > float(c2["hold_max"]) + 0.5:
			problems.append("%s held %.1f s" % [h[0], h[1]])
	var walk := _action_key("move_fwd")
	if walk != null:
		me._unhandled_input(walk)
		if not me.cine_on():
			problems.append("walking left it")
	me._unhandled_input(_key(KEY_K))       # (the hands key: H, the horn, keeps it since item 362, base:cinema_camera keep_keys)
	if me.cine_on() or not (me.cam as Camera3D).current:
		problems.append("another key did not leave it")
	me.set("aboard", "")
	_verdict("ride", problems.is_empty(), "%s: %d cuts in %.0f s, shots held %s, kinds %s%s" % [car_name, cut_count, t,
		held.map(func(h): return "%s %.1f" % [h[0], h[1]]), cine.stats["kinds"] if cine != null else {},
		"" if problems.is_empty() else ". WRONG: " + "; ".join(problems)])


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: cinecam %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: cinecam: %d verdicts given, %d expected" % [said, VERDICTS])
	print("CINECAM: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()
