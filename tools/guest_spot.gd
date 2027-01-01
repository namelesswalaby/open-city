extends Node
## Check, both halves (Iteration 922's owed guest half): a GUEST asks for a car.
##     -- --host --guestspot --port=N                  the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --guestspot --port=N        the guest, beside it
## Both copies build the same slab high over the city and a 15-degree hill beside it. The host
## stands the guest on them and the guest sends the real request (main.request_spawn, as the spawn
## menu does). Then both machines are looked at:
##   open     a sedan asked for in the open: made once on the host, shown on the guest within 3 s at the
##            same place (1.5 m), upright on both, and the guest is told nothing
##   pen      a Borg 220 asked for in a pen 5 m across: the guest is told once, on its own screen
##            ("No room for ..."), and nothing is made or moved on either copy (the host judged by where
##            the guest's body is on the host, not where the host's own player stands)
##   feet     a Borg 220 asked for at the guest's own feet, behind them: made once, clear of the guest on
##            both copies, and the guest is told it is behind them
##   menu     a helicopter asked for as the menu does with nothing aimed at, 4 m ahead: made once, the
##            blades clear of the guest on both copies, nobody told
##   low      a sedan asked for 4 m ahead, a long wall 0.62 m high 2.3 m ahead: made once, on the guest's side of the wall on both
##            copies, and the guest is told where
##   seat     the same with the guest at the wheel of a sedan, the wall 3.1 m ahead of the seat
##   hill     a sedan along the hill and another across it, asked for by the guest: made, upright on
##            both copies 2 s after, nobody told
## Ends with GUESTSPOT: PASS or FAIL (n).
## Made faults, on the host: --spawn-break=anyway (refused, told, then made all the same) must FAIL
## "pen"; --spawn-break=near (no other place close by is looked for) must FAIL "feet" and "menu"; --spawn-break=level (only level ground at the height aimed at will do) must FAIL "hill";
## --spawn-break=ray (the way there looked at with one ray 1.2 m up) must FAIL "low" and "seat"; --spawn-break=seat (from the seat, not from the ground) must FAIL "seat";
## --guestspot-break=lift on the guest alone (every car shown 3 m too high) must FAIL "open" and, on the hill, the same-place line.

var main: Node
var failed := 0
var told: Array = []
var _report = null
var _there := false


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		_guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty():
		_finish(0)
		return
	var guest := int(multiplayer.get_peers()[0])
	_build(Vector3(5000, 800, 5000))
	waited = 0.0
	while not _there and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	_say(_there, "the guest has its slab and its hill (%.1f s)" % waited)
	if not _there:
		_finish(guest)
		return
	var o := Vector3(5000, 800, 5000)
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	_say(gp != null, "the guest's player is on the host")
	if gp == null:
		_finish(guest)
		return

	# open: a sedan to one side
	await _stand(guest, gp, o + Vector3(0, 0.3, 5))
	var h0 := _near(o)
	var g0 := await _look(guest, o)
	var made0 := _made(guest)
	await _ask(guest, "base:sedan", o + Vector3(22, 1, 22), 0.0)
	await _wait(3.0)
	var h1 := _near(o)
	var g1 := await _look(guest, o)
	_say(_made(guest) == made0 + 1 and h1["cars"].size() == h0["cars"].size() + 1, "open: the host made one sedan (%d made, %d near)" % [_made(guest) - made0, h1["cars"].size() - h0["cars"].size()])
	_say(g1["cars"].size() == g0["cars"].size() + 1, "open: the guest shows it (%d near, was %d)" % [g1["cars"].size(), g0["cars"].size()])
	_say(_agree(h1["cars"], g1["cars"], 1.0), "open: the same car, same place in all three directions on both copies, 1 m for the suspension (%s, %s)" % [str(h1["cars"]), str(g1["cars"])])
	_say(_upright(h1["cars"]) and _upright(g1["cars"]), "open: upright on both (%s, %s)" % [str(_ups(h1["cars"])), str(_ups(g1["cars"]))])
	_say(g1["told"].is_empty(), "open: the guest is told nothing (%s)" % str(g1["told"]))

	# pen: a Borg where there is no room for it
	await _stand(guest, gp, o + PEN + Vector3(0, 0.3, 0))
	var at: Vector3 = gp.global_position
	var made1 := _made(guest)
	var gn := await _look(guest, o)
	var hn := _near(o)
	await _ask(guest, "base:borg_220", at + Vector3(0, 1, -1.0), 0.0)
	await _wait(2.5)
	var g2 := await _look(guest, o)
	var h2 := _near(o)
	_say(g2["told"].size() == 1 and str(g2["told"][0]).begins_with("No room for"), "pen: the guest is told once, on its own screen (%s)" % str(g2["told"]))
	_say(_made(guest) == made1 and h2["cars"].size() == hn["cars"].size(), "pen: nothing made on the host (%d made, %d near)" % [_made(guest) - made1, h2["cars"].size() - hn["cars"].size()])
	_say(g2["cars"].size() == gn["cars"].size() and _agree(h2["cars"], hn["cars"], 0.4) and _agree(g2["cars"], gn["cars"], 0.4), "pen: nothing made or moved on the guest, and the sedan stays (%d near)" % g2["cars"].size())

	# feet, menu: no room just there, but room close by
	for one: Array in [["feet", "base:borg_220", Vector3(0, 1, 1.0), 3.7, "No room ahead: the Borg 220 is behind you."], ["menu", "base:helicopter", Vector3(0, 1.5, -4.0), 4.5, ""]]:
		await _clear_near(o)
		await _stand(guest, gp, o + Vector3(0, 0.3, 5))
		at = gp.global_position
		var made3 := _made(guest)
		await _ask(guest, one[1], at + one[2], 0.0)
		await _wait(1.0)
		var g3 := await _look(guest, o)
		var h3 := _near(o)
		_say(_made(guest) == made3 + 1 and h3["cars"].size() == 1 and g3["cars"].size() == 1, "%s: the %s is made once and both copies show it (%d made, %d and %d near)" % [one[0], one[1], _made(guest) - made3, h3["cars"].size(), g3["cars"].size()])
		var clear := true
		for c in h3["cars"] + g3["cars"]:
			clear = clear and Vector2(c[1] - at.x, c[3] - at.z).length() >= one[3]
		_say(clear and _upright(h3["cars"]) and _upright(g3["cars"]) and gp.global_position.distance_to(at) < 0.3, "%s: %.1f m clear of the guest on both, upright, the guest not moved (%s, %s)" % [one[0], one[3], str(h3["cars"]), str(g3["cars"])])
		_say(g3["told"] == ([] if one[4] == "" else [one[4]]), "%s: the guest is told %s" % [one[0], str(g3["told"])])

	# low, seat: a wall lower than the chest, and nothing beyond it
	var yard := o + LOW
	for seated in [false, true]:
		var what := "seat" if seated else "low"
		var wall := yard.z - 2.3                       # (its near face)
		await _clear_near(yard)
		var stand := yard + Vector3(0, 0.3, 0)
		var own: Node3D = null
		if seated:
			own = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), yard + Vector3(0, 0.4, 0.8)), "transient": true})
			stand = yard + Vector3(2.0, 0.3, 1.0)
		await _stand(guest, gp, stand)
		if seated:
			_drive.rpc_id(guest, String(own.name))
			await _wait(1.5)
			var up: float = gp.global_position.y - yard.y     # (from a seat this high the wall is passed over, if the way is not measured from the ground)
			_say(own.driver_id == guest and up > 0.45, "seat: the guest is at the wheel (%s), %.2f m over the ground and %.2f m from the wall" % [own.driver_id == guest, up, gp.global_position.z - wall])
		at = gp.global_position
		var made4 := _made(guest)
		await _ask(guest, "base:sedan", Vector3(at.x, yard.y + 1.5, at.z - (5.0 if seated else 4.0)), 0.0)
		await _wait(1.5)
		var g4 := await _look(guest, yard)
		var h4 := _near(yard)
		var past := 0
		for c in h4["cars"] + g4["cars"]:
			if float(c[3]) - 2.1 < wall:      # (half a sedan)
				past += 1
		_say(_made(guest) == made4 + 1 and h4["cars"].size() == (2 if seated else 1) and g4["cars"].size() == h4["cars"].size(), "%s: made once, and both copies show it (%d made, %d and %d near)" % [what, _made(guest) - made4, h4["cars"].size(), g4["cars"].size()])
		_say(past == 0, "%s: nothing past the wall on either copy (%d past; the wall at %.1f; %s, %s)" % [what, past, wall, str(h4["cars"]), str(g4["cars"])])
		_say(g4["told"].size() == 1 and str(g4["told"][0]).begins_with("No room ahead: the Sedan is "), "%s: the guest is told %s" % [what, str(g4["told"])])
		if seated:
			_drive.rpc_id(guest, "")
			await _wait(1.0)
	await _clear_near(yard)

	# hill: a sedan along and a sedan across
	var top := o + Vector3(400, 0, 0)
	for yaw: float in [0.0, PI * 0.5]:
		await _stand(guest, gp, top + Vector3(0, -12.0 * tan(deg_to_rad(15.0)) + 0.2, 12))
		var hh0 := _near(top)
		var gh0 := await _look(guest, top)
		var made2 := _made(guest)
		await _ask(guest, "base:sedan", top + Vector3.UP, yaw)
		await _wait(2.5)
		var hh1 := _near(top)
		var gh1 := await _look(guest, top)
		var what := "along" if yaw == 0.0 else "across"
		_say(_made(guest) == made2 + 1 and hh1["cars"].size() == hh0["cars"].size() + 1, "hill, %s: the host made one sedan (%d made)" % [what, _made(guest) - made2])
		_say(gh1["cars"].size() == gh0["cars"].size() + 1 and _upright(hh1["cars"]) and _upright(gh1["cars"]), "hill, %s: upright on both copies after 2.5 s (%s, %s)" % [what, str(_ups(hh1["cars"])), str(_ups(gh1["cars"]))])
		_say(_agree(hh1["cars"], gh1["cars"], 1.0), "hill, %s: the same car in the same place on both copies (%s, %s)" % [what, str(hh1["cars"]), str(gh1["cars"])])
		_say(gh1["told"].is_empty(), "hill, %s: the guest is told nothing (%s)" % [what, str(gh1["told"])])
		await _clear_near(top)
	_finish(guest)


func _finish(guest: int) -> void:
	print("GUESTSPOT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest != 0:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


const PEN := Vector3(-25, 0, 25)
const LOW := Vector3(-200, 0, 0)

## The slab, its pen, the yard with the low wall and the hill, in both copies the same.
func _build(o: Vector3) -> void:
	_box(o + Vector3(0, -0.5, 0), Vector3(80, 1, 80), Basis())
	for side in 4:
		var turn := Basis(Vector3.UP, side * PI * 0.5)
		_box(o + PEN + turn * Vector3(0, 2, -2.7), Vector3(5.8, 4, 0.4), turn)
	_box(o + LOW + Vector3(0, -0.5, 0), Vector3(60, 1, 60), Basis())
	_box(o + LOW + Vector3(0, 0.31, -2.4), Vector3(50, 0.62, 0.2), Basis())
	var tilt := Basis(Vector3.RIGHT, deg_to_rad(15.0))
	var top := o + Vector3(400, 0, 0)
	_box(top - tilt.y * 0.5, Vector3(80, 1, 80), tilt)


func _box(at: Vector3, size: Vector3, basis: Basis) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	b.add_child(c)
	add_child(b)
	b.global_transform = Transform3D(basis, at)


func _stand(guest: int, gp: Node3D, at: Vector3) -> void:
	gp.teleport.rpc_id(guest, at)
	await _wait(2.0)


func _made(guest: int) -> int:
	var n := 0
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v) and not v.is_queued_for_deletion():
			n += 1
	return n


## Cars within 60 m of o on this machine: sorted [x, z] and the up-vector's y, as plain data.
func _near(o: Vector3) -> Dictionary:
	var cars: Array = []
	var nodes: Array = []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and (v as Node3D).global_position.distance_to(o) < 60.0:
			var p := (v as Node3D).global_position
			var lift := 3.0 if (not multiplayer.is_server() and OS.get_cmdline_user_args().has("--guestspot-break=lift")) else 0.0     # made fault: the guest shows every car 3 m too high
			cars.append([str(v.name), snappedf(p.x, 0.01), snappedf(p.y + lift, 0.01), snappedf(p.z, 0.01), snappedf((v as Node3D).global_basis.y.y, 0.01)])
			nodes.append(v)
	cars.sort()
	return {"cars": cars, "nodes": nodes, "told": told.duplicate()}


func _clear_near(o: Vector3) -> void:
	for v in _near(o)["nodes"]:
		v.queue_free()
	await _wait(0.5)


## The same cars (by name, which the spawner gives both copies), each within `tol` m in all three
## directions: a car lifted or sunk in place is not the same place.
func _agree(a: Array, b: Array, tol: float) -> bool:
	if a.size() != b.size():
		return false
	for c in a:
		var other = null
		for d in b:
			if d[0] == c[0]:
				other = d
		if other == null or Vector3(c[1] - other[1], c[2] - other[2], c[3] - other[3]).length() > tol:
			return false
	return true


func _ups(cars: Array) -> Array:
	return cars.map(func(c): return c[4])


func _upright(cars: Array) -> bool:
	for c in cars:
		if float(c[4]) < 0.9:
			return false
	return not cars.is_empty()


func _say(ok: bool, what: String) -> void:
	print("GUESTSPOT %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Ask the guest what it shows near o: its cars and every line it was told.
func _look(guest: int, o: Vector3) -> Dictionary:
	_report = null
	_show.rpc_id(guest, o)
	var t := 0.0
	while _report == null and t < 10.0:
		await _wait(0.1)
		t += 0.1
	if _report == null:
		_say(false, "the guest answered")
		return {"cars": [], "told": []}
	return {"cars": _report["cars"], "told": _report["told"]}


func _ask(guest: int, id: String, at: Vector3, yaw: float) -> void:
	_do_ask.rpc_id(guest, id, at, yaw)
	await _wait(0.3)


@rpc("authority", "reliable")
func _show(o: Vector3) -> void:
	var here := _near(o)
	_answer.rpc_id(1, {"cars": here["cars"], "told": told.duplicate()})


@rpc("any_peer", "reliable")
func _answer(out: Dictionary) -> void:
	_report = out


@rpc("authority", "reliable")
func _do_ask(id: String, at: Vector3, yaw: float) -> void:
	told.clear()
	main.request_spawn.rpc(id, Transform3D(Basis(Vector3.UP, yaw), at))


## The guest takes the wheel of that car; no name: they get out.
@rpc("authority", "reliable")
func _drive(which: String) -> void:
	var me: Node3D = main.local_player()
	if which == "":
		if me.vehicle != null:
			me._use()
		return
	var v: Node3D = main.entities.get_node_or_null(which)
	if v != null:
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")


@rpc("any_peer", "reliable")
func _built() -> void:
	_there = true


@rpc("authority", "reliable")
func _end() -> void:
	print("GUESTSPOT guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	_build(Vector3(5000, 800, 5000))
	await _wait(1.0)
	print("GUESTSPOT guest: in")
	_built.rpc_id(1)
	var t := 0.0
	while t < 240.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("GUESTSPOT guest: the host went (%.0f s)" % t)
	get_tree().quit(0)
