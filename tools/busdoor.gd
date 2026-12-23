extends Node
## Check: the bus's doors and its routes on the map (queue item 230; a playtester: "I didn't seem to
## be able to walk in through the door, so I tried pressing E and then it just stole the bus"; "you
## cannot see the bus lines on the map"). Both halves:
##     host:  -- --host --busdoor --busdoor-guest --port=N   (--busdoor-guest: wait for a guest's word)
##     guest: -- --join=127.0.0.1 --busdoor --port=N
##     ... --offers-break=doors   every door gives the wheel, as before item 230 (must FAIL)
##     ... --busdoor-break=map    the bus routes left off the map (must FAIL)
## A bus stands still on open ground near the spawn, nobody at its wheel (as the traffic's bus is to
## the offers: no player drives it). The player is stood at each of its doors, facing it:
##   B1  the front passenger door (the kerb side): the offer is "Ride", and the use key gives a
##       passenger seat: in the bus, riding a seat, nobody at the wheel
##   B2  the middle passenger door: the same
##   B3  the driver's door: the offer is "Get in", and the use key takes the wheel
##   B4  the map lists every bus route of the mods (core/map_view.gd map_bus_routes()), each with its
##       loop (3 junctions or more) and at least 2 stops, every stop with a name; and the big map,
##       opened, lays out a label for at least one stop
##   B5  (with a guest) the guest's map lists the same routes with the same stops as the host's: a
##       guest works the routes out from the map itself, the service being the host's
## Ends with BUSDOOR: PASS or FAIL (the host's verdict, the guest's word in it).

var main: Node
var me: CharacterBody3D
var failed := 0
var said := 0
var _guest_expected := OS.get_cmdline_user_args().has("--busdoor-guest")
var _guest_word: Array = []      # [route ids and stop names, as the guest's map has them]


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if not multiplayer.is_server():
		await _wait(3.0)
		var seen := _routes_text(main.map_view.map_bus_routes())
		print("BUSDOOR guest's map: %s" % seen)
		rpc_id(1, "guest_says", seen)
		await _wait(1.5)
		print("BUSDOORGUEST: done")
		get_tree().quit(0)
		return
	me = main.local_player()
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:buses", 0)
	Rules.set_value("base:respawn_on_click", false)
	if "--busdoor-break=map" in OS.get_cmdline_user_args():
		main.map_view.leave_out_bus = true
	print("BUSDOOR fault: %s" % main.offers.fault if main.offers.fault != "" else "BUSDOOR on the host")
	await _wait(2.0)

	# The bus, on open ground: the first of a ring round the spawn where the ground is level under it.
	var start := me.global_position
	var bus: Node3D = null
	for i in 12:
		var a := TAU * i / 12.0
		var p := start + Vector3(cos(a), 0, sin(a)) * 24.0
		var level := true
		var h0: float = main.city.stand_on(p)
		for d in [Vector3(0, 0, 6), Vector3(0, 0, -6), Vector3(3, 0, 0), Vector3(-3, 0, 0)]:
			level = level and absf(main.city.stand_on(p + d) - h0) < 0.4
		if not level:
			continue
		bus = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), Vector3(p.x, h0 + 0.9, p.z)), "transient": true})
		break
	if bus == null:
		_say(false, "a bus stood on level ground near the spawn")
		_end()
		return
	await _wait(2.5)
	bus.freeze = true
	print("BUSDOOR bus at %s, %d entrances, drive doors %s" % [bus.global_position, bus.entrances.size(), bus.drive_doors])

	await _door(bus, 0, "ride", "B1 the front passenger door")
	await _door(bus, 1, "ride", "B2 the middle passenger door")
	await _door(bus, 2, "car", "B3 the driver's door")

	# B4: the map.
	var mv: Node = main.map_view
	var want: Array = Hooks.get_node("base_buses").lines_of(main.city).keys()      # (item 798: a line a map places runs only where one does)
	var listed: Array = mv.map_bus_routes()
	var why: Array = []
	var ok := not want.is_empty() and listed.size() == want.size()
	for id in want:
		var r: Dictionary = {}
		for x: Dictionary in listed:
			if x["id"] == str(id):
				r = x
		if r.is_empty():
			ok = false
			why.append("%s missing" % id)
			continue
		var named: bool = (r["stops"] as Array).all(func(s): return str(s["title"]) != "")
		ok = ok and (r["points"] as PackedVector2Array).size() >= 4 and (r["stops"] as Array).size() >= 2 and named
		why.append("%s '%s': a loop of %d points, %d stops %s" % [id, r["title"], (r["points"] as PackedVector2Array).size() - 1, (r["stops"] as Array).size(), (r["stops"] as Array).map(func(s): return s["title"])])
	var labelled := 0
	if ok:
		mv.open()
		await _wait(0.4)
		var titles: Array = []
		for x: Dictionary in listed:
			for s: Dictionary in x["stops"]:
				titles.append(s["title"])
		for b: Dictionary in mv.label_boxes():
			labelled += 1 if titles.has(b["text"]) else 0
		mv.close()
	var mine := _routes_text(listed)
	_say(ok and labelled > 0, "B4 the map lists every bus route (%d of %d): %s; stop names laid out on the opened map %d" % [listed.size(), want.size(), "; ".join(why), labelled])
	if _guest_expected:
		var t := 0.0
		while _guest_word.is_empty() and t < 60.0:
			await _wait(0.5)
			t += 0.5
		var theirs: String = _guest_word[0] if not _guest_word.is_empty() else "(no word from a guest in 60 s)"
		_say(theirs == mine and mine != "[]", "B5 the guest's map has the host's routes: the guest %s; the host %s" % [theirs, mine])
	await _no_route_map(mv)
	_end()


## B6 (item 462, walaby's lag report of 0.614: the whole map open cost 190 ms a frame): with the map open
## and no bus route to be found, what a draw of the sheet asks of the bus service (map_bus_routes(), as many
## times as the old draw asked: three) costs under 2 ms a frame once the first answer is known. Before the
## mend an empty answer was never kept, so every call scanned the squares round the route's middle again.
func _no_route_map(mv: Node) -> void:
	var service: Node = Hooks.get_node_or_null("base_buses")
	if service == null:
		_say(false, "B6 the bus service is there to ask")
		return
	var all: Dictionary = Mods.data("buses")
	var kept_defs := all.duplicate(true)
	var kept_routes: Array = service.routes
	all.clear()
	all["test:nowhere"] = {"name": "Nowhere", "from": [0, 0], "within": 800.0, "stop_kind": "test:no_such_stop"}
	service.routes = []
	service.set("_map_cache", null)
	var left_out: bool = mv.leave_out_bus
	mv.leave_out_bus = false              # (B4's made fault would hide the service from B6: B6 asks it whatever)
	mv.open()
	await _wait(0.3)
	var costs: Array = []
	var found := -1
	for f in 21:
		var t0 := Time.get_ticks_usec()
		for n in 3:
			found = (mv.map_bus_routes() as Array).size()
		if f > 0:
			costs.append((Time.get_ticks_usec() - t0) / 1000.0)
		await get_tree().process_frame
	mv.close()
	mv.leave_out_bus = left_out
	all.clear()
	all.merge(kept_defs)
	service.routes = kept_routes
	service.set("_map_cache", null)
	costs.sort()
	var worst: float = costs[-1]
	var mid: float = costs[costs.size() / 2]
	_say(found == 0 and worst < 2.0, "B6 the whole map open with no bus route found: %d routes, the bus routes a draw asks for cost %.2f ms a frame at the middle, %.2f ms at worst over %d frames (under 2)" % [found, mid, worst, costs.size()])


## The routes as one line to compare: [id: stop, stop, ...].
func _routes_text(list: Array) -> String:
	var parts: Array = []
	for r: Dictionary in list:
		parts.append("%s: %s" % [r["id"], ", ".join((r["stops"] as Array).map(func(s): return "%s (%.0f, %.0f)" % [s["title"], s["x"], s["z"]]))])
	return "[" + "; ".join(parts) + "]"


@rpc("any_peer", "reliable")
func guest_says(seen: String) -> void:
	if multiplayer.is_server():
		_guest_word = [seen]


## Stand the player outside door `n` of `bus`, facing it; the offer must be `verb`; press the use key.
func _door(bus: Node3D, n: int, verb: String, what: String) -> void:
	var door: Vector3 = bus.to_global(bus.entrances[n])
	var out: Vector3 = (door - bus.global_position) * Vector3(1, 0, 1)
	out = out.normalized() if out.length() > 0.01 else Vector3.RIGHT
	var side: Vector3 = bus.global_basis.x * signf(bus.entrances[n].x)
	side.y = 0.0
	var at := door + side.normalized() * 0.4
	at.y = main.city.stand_on(at) + 0.05
	me.velocity = Vector3.ZERO
	me.global_position = at
	me.look_at(Vector3(door.x, at.y, door.z) - side.normalized(), Vector3.UP)
	await _wait(0.6)
	var w: Dictionary = main.offers.look(me)
	var prompt: String = str(w.get("label", ""))
	var before: int = main.offers.done.size()
	me._use()
	await _wait(0.8)
	var did: Array = main.offers.done.slice(before)
	var in_it: bool = me.vehicle == bus
	var ok := str(w.get("verb", "")) == verb and did.size() == 1 and in_it
	if verb == "ride":
		ok = ok and me.riding >= 0 and bus.driver_id == 0 and prompt == "Ride"
	else:
		ok = ok and me.riding == -1 and bus.driver_id == me.peer_id and prompt == "Get in"
	_say(ok, "%s: offered %s '%s' (want %s), did %s; in the bus %s, riding seat %d, the wheel's %d (me %d)" % [what, w.get("verb", "none"), prompt, verb, did, in_it, me.riding, bus.driver_id, me.peer_id])
	if me.vehicle != null:
		me._use()
		await _wait(0.8)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("BUSDOOR %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _end() -> void:
	var expected := 6 if _guest_expected else 5
	if said != expected and failed == 0:
		print("BUSDOOR FAIL: %d verdicts, %d expected: a part did not run" % [said, expected])
		failed += 1
	print("BUSDOOR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
