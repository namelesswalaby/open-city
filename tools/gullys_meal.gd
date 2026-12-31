extends Node
## Check: a meal at Gully's (item 778; mods/base/scripts/gullys_meal.gd, mods/base/diners/gullys.json).
## The player's route, headless, through the real offers and seats:
##   M1 at the counter the one offer is "order"; pressing use takes it: a booth is held and the counter says so;
##   M2 the basket is served: the tray is drawn on the held booth's table;
##   M3 at that booth's bench the player's own Use offer is "Sit" on it, and pressing Use sits them (core/seats.gd
##      gives the seat); they eat it, bite by bite, to the paper;
##   M4 up again: the napkin is left where they sat, the tray stays;
##   M5 carried off along the ground (no jump) only until Gully's square is gone, within the stream distance:
##      the record is kept, and the counter's line says they left;
##   M6 back the same way: everything drawn (tray, paper, napkin, card) is where it was, and the counter says they are back;
##   M7 every one of the 24 places taken: asked, the counter says the room is full and holds no booth; one booth
##      freed, asked again, that booth is held.
##     godot --headless --path . tools/gullys_meal.tscn -- --solo --map=base:region
## With a guest (--gullys-meal=guests on the host, --gullys-meal=guest on the guest) each eats in turn, by their own
## offers, while the other watches, and each machine says what it saw. G is the guest's meal, H the host's:
##   G1/H1 the order is taken and served in the eater's name, the burger drawn on both;
##   G2/H2 the eater sits by their own Use, and the seat table has them there on both;
##   G3/H3 the meal goes ordered, served, eating, eaten, bite by bite, on both; the paper is left, the burger gone;
##   G4/H4 the eater stands: tray, paper, card and napkin are the same on both.
##     godot --headless --path . tools/gullys_meal.tscn -- --host --gullys-meal=guests --map=base:region --port=N
##     godot --headless --path . tools/gullys_meal.tscn -- --join=127.0.0.1 --gullys-meal=guest --map=base:region --port=N
## Ends with GULLYS_MEAL: PASS or FAIL. To see it fail: --gullys-meal-forget clears the record as the
## square goes (M5 and M6 fail); --gullys-meal-overbook promises booth 1 in a full room (M7 fails);
## --gullys-meal-ownseat, with a guest: the host reads the seat off the guest's body (G3 fails on both, and both stop there).

const GULLYS := Vector2i(-64, 78)

var main: Node
var me: Node3D
var keeper: Node
var failed := 0
var who := ""                  # " guest" on the guest: its lines and its verdict carry it
var their := {}                # watching: what the eater had drawn at the end ({} until they say so)
var heard := false             # eating: the watcher has what it was told
var stages: Array = []         # with a guest: the record's stages in the order this machine saw them
var bites: Array = []


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("GULLYS_MEAL%s %s: %s" % [who, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _cafe() -> Node3D:
	var root = main.city.cells.get(GULLYS, {}).get("root")
	return (root as Node).find_child("OutFastFoodGullys", true, false) as Node3D if root != null else null


func _go() -> Node3D:
	var p := Vector3(GULLYS.x * 100.0, 0.0, GULLYS.y * 100.0)
	p.y = main.city.stand_on(p) + 2.0
	me.teleport(p)
	var t := 0.0
	var c: Node3D = null
	while t < 90.0:
		c = _cafe()
		if c != null and main.city.is_loaded(GULLYS) and is_instance_valid(keeper.holder):
			break
		await _wait(0.5)
		t += 0.5
	await _wait(1.0)
	return c


## Puts the player on Gully's floor at a place of its own metres, facing toward `look`.
func _stand(c: Node3D, local: Vector3, look: Vector3) -> void:
	var at := c.global_transform * Vector3(local.x, 1.0, local.z)
	me.teleport(at)
	var to := c.global_transform * look - at
	to.y = 0.0
	if to.length() > 0.01:
		me.global_basis = Basis.looking_at(to.normalized(), Vector3.UP)
	await _wait(1.0)


## Everything drawn for the meal: name -> where, in the cafe's metres, and how big (cm).
func _drawn() -> Dictionary:
	var out := {}
	if not is_instance_valid(keeper.holder):
		return out
	var h: Node3D = keeper.holder
	for n: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
		if n.is_queued_for_deletion():
			continue
		var at := h.global_transform.affine_inverse() * n.global_position
		var s := n.global_basis.get_scale()
		out[str(h.get_path_to(n))] = "%d,%d,%d x%d,%d,%d" % [roundi(at.x * 100), roundi(at.y * 100), roundi(at.z * 100), roundi(s.x * 100), roundi(s.y * 100), roundi(s.z * 100)]
	return out


func _meal() -> Dictionary:
	return Net.shared.get("gullys_meal", {})


func _voice() -> String:
	var v = keeper.holder.get_node_or_null("Counter") if is_instance_valid(keeper.holder) else null
	return str(v.text) if v != null else "(no counter)"


func run() -> void:
	main = get_parent()
	who = " guest" if "--gullys-meal=guest" in OS.get_cmdline_user_args() else ""
	get_tree().create_timer(280.0).timeout.connect(func():
		print("GULLYS_MEAL%s: FAIL (timed out)" % who)
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() != null and str(n.get_script().resource_path).ends_with("gullys_meal.gd") and n != self:
			keeper = n
	if keeper == null:
		_say(false, "no meal keeper (mods/base/scripts/gullys_meal.gd) was loaded")
		_done()
		return
	if "--gullys-meal=guests" in OS.get_cmdline_user_args():
		await _with_guest()
		return
	if "--gullys-meal=guest" in OS.get_cmdline_user_args():
		await _as_guest()
		return
	var conf: Dictionary = keeper.conf
	var c := await _go()
	if c == null:
		_say(false, "Gully's square %s did not load" % GULLYS)
		_done()
		return

	# --- M1: order at the counter.
	var counter: Array = conf["counter"]
	await _stand(c, Vector3(float(counter[0]), 0, float(counter[2]) + 0.3), Vector3(float(counter[0]), 0, -2.0))
	var won: Dictionary = main.offers.look(me)
	_say(str(won.get("verb", "")) == "order", "M1 at the counter the offer is '%s' (%s), %d offers" % [won.get("verb", ""), won.get("label", ""), main.offers.offers.size()])
	main.offers.press(me, "use")
	await _wait(0.5)
	var m := _meal()
	var booth := int(m.get("booth", -1))
	_say(str(m.get("stage", "")) == "ordered" and booth >= 0 and int(m.get("by", 0)) == int(me.get("peer_id")), "M1 the order is taken: %s" % m)
	_say(_voice() != "" and _voice() == str(m.get("line", "-")), "M1 the counter answers: '%s'" % _voice())

	# --- M2: served to the held booth's table.
	var t := 0.0
	while str(_meal().get("stage", "")) != "served" and t < float(conf["cook"]) + 5.0:
		await _wait(0.5)
		t += 0.5
	var d := _drawn()
	var table: Array = conf["booths"][maxi(booth, 0)]
	var board := keeper.holder.get_node_or_null("Tray/Board") as Node3D
	var on := board != null and (c.global_transform.affine_inverse() * board.global_position).distance_to(Vector3(float(table[0]), float(conf["table_y"]), float(table[1]))) < 0.1
	_say(str(_meal().get("stage", "")) == "served" and on, "M2 served after %.1f s, the tray on booth %d's table: %s (%d things drawn)" % [t, booth + 1, on, d.size()])

	# --- M3: sit at the held booth and eat.
	var side := -signf(float(table[0]))
	var seat := "fixed:gullys:%d,1,%d" % [maxi(booth, 0), int(side)]     # (the bench's aisle half, the one stood by)
	await _stand(c, Vector3(float(table[0]) + side * 0.8, 0, float(table[1]) + 0.56), Vector3(float(table[0]), 0, float(table[1]) + 0.56))
	# The player's own Use at the bench: the offer that wins is "Sit" on that booth's place, and the
	# press sits them there (no direct me.sit).
	var at_bench: Dictionary = main.offers.look(me)
	_say(str(at_bench.get("verb", "")) == "seat" and str(at_bench.get("thing", "")) == seat,
		"M3 at booth %d's bench the Use offer is '%s' on '%s' (%d offers: %s)" % [booth + 1, at_bench.get("label", ""), at_bench.get("thing", ""),
		main.offers.offers.size(), main.offers.offers.map(func(o): return "%s:%s" % [o["verb"], o.get("thing")])])
	main.offers.press(me, "use")
	await _wait(1.0)
	var sat: bool = str(me.get("seat")) == seat
	var holder_of: int = int((Net.shared.get("seats", {}) as Dictionary).get(seat, 0)) if (Net.shared.get("seats", {}) as Dictionary).get(seat) is int else 0
	_say(sat and str(me.get("seat")) == seat and holder_of == int(me.get("peer_id")), "M3 sat at booth %d (%s): seat table says %s" % [booth + 1, seat, (Net.shared.get("seats", {}) as Dictionary).get(seat)])
	var most := float(conf["bites"]) * float(conf["bite_every"]) + 4.0
	t = 0.0
	var bites_seen := {}
	while str(_meal().get("stage", "")) != "eaten" and t < most:
		bites_seen[int(_meal().get("bites", -1))] = true
		await _wait(0.25)
		t += 0.25
	m = _meal()
	_say(str(m.get("stage", "")) == "eaten" and int(m.get("bites", -1)) == 0 and str(m.get("seat", "")) == seat and bites_seen.size() >= int(conf["bites"]),
		"M3 eaten in %.1f s, bites seen %s, sat at '%s'" % [t, bites_seen.keys(), m.get("seat", "")])
	_say(keeper.holder.get_node_or_null("Tray/Paper") != null and keeper.holder.get_node_or_null("Tray/Burger") == null, "M3 the paper is left, the burger gone")

	# --- M4: up again; what is left.
	me.unseat()
	await _wait(1.0)
	var before := _drawn()
	_say(before.has("Napkin") and before.has("Tray/Board") and before.has("Tray/Card"), "M4 left on the table and the seat: %s" % str(before.keys()))
	var eaten_line := _voice()

	# --- M5: leave along the ground, no jump, only until Gully's square goes (the stream's own distance),
	# then turn back. The body is carried at a run's-to-a-car's pace, a step each physics frame, so the
	# streamer sees a real mover leaving (core/city.gd unloads behind it), not a teleport.
	var home := me.global_position
	var away_dir := Vector3(-home.x, 0, -home.z).normalized()      # (toward the map's middle: always map)
	t = 0.0
	var went := 0.0
	while (_cafe() != null or is_instance_valid(keeper.holder)) and went < 1500.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		went += WALK * dt
		t += dt
		_carry(home + away_dir * went)
	var turn := went
	for i in 30:                 # (a moment out there: the square is not built again at once on the way back)
		await get_tree().physics_frame
	m = _meal()
	var gone := _cafe() == null and not is_instance_valid(keeper.holder)
	var stream_far: float = float(main.city.shell_within) + 50.0 + 100.0 * 0.71 + 30.0    # (the disc, its keep margin, half a square's diagonal, a step's slack)
	_say(gone, "M5 Gully's square is gone after %.0f m (%.1f s) of leaving, nothing of the meal drawn" % [turn, t])
	_say(gone and turn <= stream_far, "M5 the turn is within the stream distance: %.0f m <= %.0f m" % [turn, stream_far])
	_say(str(m.get("stage", "")) == "eaten" and bool(m.get("out", false)) and str(m.get("seat", "")) == seat and int(m.get("booth", -1)) == booth,
		"M5 the record is kept while away: %s" % m)
	_say(str(m.get("line", "")) == str(conf["lines"]["left"]) % (booth + 1), "M5 the counter's word while away: '%s'" % m.get("line", ""))

	# --- M6: back the same way, to where they stood, and the square comes back as they near it.
	t = 0.0
	while turn > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		turn = maxf(0.0, turn - WALK * dt)
		t += dt
		_carry(home + away_dir * turn)
	var waited := 0.0
	c = _cafe()
	while (c == null or not is_instance_valid(keeper.holder)) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
		c = _cafe()
	_say(c != null, "M6 back after %.1f s on the way, Gully's built again %.1f s after arriving" % [t, waited])
	if c == null:
		_done()
		return
	await _stand(c, Vector3(0, 0, 5.0), Vector3(0, 0, 0))
	await _wait(1.0)
	var after := _drawn()
	var same := after == before
	_say(same, "M6 back: %d things drawn, the same as before: %s%s" % [after.size(), same, "" if same else " (before %s, after %s)" % [before, after]])
	m = _meal()
	_say(str(m.get("stage", "")) == "eaten" and not bool(m.get("out", true)), "M6 the meal is as it was, and they are back: %s" % m)
	_say(_voice() == str(conf["lines"]["back"]) % (booth + 1) and _voice() != eaten_line, "M6 the counter: '%s'" % _voice())

	# --- M7: a full room. Every one of the 24 places has someone in it (the host's seat table, as people
	# sitting would fill it): asked at the counter, it says so and promises no booth, and the meal left on
	# the table stays. One booth freed: asked again, that booth is the one held.
	await _stand(c, Vector3(float(counter[0]), 0, float(counter[2]) + 0.3), Vector3(float(counter[0]), 0, -2.0))
	var real: Dictionary = main.seats.taken.duplicate()
	var places: Array = keeper.seat_places.keys()
	for s in places:
		main.seats.taken[s] = "gullys_check_%d" % places.find(s)
	main.seats._publish()
	var filled := 0
	for s in (Net.shared.get("seats", {}) as Dictionary):
		if str(s).begins_with("fixed:gullys:"):
			filled += 1
	var full_before := _drawn()
	main.offers.press(me, "use")
	m = _meal()
	await _wait(0.5)
	_say(filled == 24 and str(_meal().get("line", "")) == str(conf["lines"]["full"]) and _voice() == str(conf["lines"]["full"]),
		"M7 %d of 24 places taken: the counter says '%s'" % [filled, _voice()])
	_say(str(m.get("stage", "")) == "eaten" and int(m.get("booth", -2)) == booth and _drawn() == full_before,
		"M7 no booth promised, the meal left as it was: %s" % m)
	var freed := 3
	for s in places:     # (again: the host's seat look clears sitters it cannot find, every LOOK_EVERY)
		if not str(s).begins_with("fixed:gullys:%d," % freed):
			main.seats.taken[s] = "gullys_check_%d" % places.find(s)
		else:
			main.seats.taken.erase(s)
	main.seats._publish()
	main.offers.press(me, "use")
	m = _meal()
	await _wait(0.5)        # (the counter's words are drawn on its next look)
	_say(str(m.get("stage", "")) == "ordered" and int(m.get("booth", -1)) == freed and _voice() == str(conf["lines"]["ordered"]) % (freed + 1),
		"M7 booth %d freed, asked again: %s, the counter '%s'" % [freed + 1, m, m.get("line", "")])
	main.seats.taken = real
	main.seats._publish()
	_done()


const WALK := 20.0     # metres a second, leaving and coming back


## The body at `at` on the ground, still.
func _carry(at: Vector3) -> void:
	at.y = main.city.stand_on(at) + 0.1
	me.global_position = at
	me.velocity = Vector3.ZERO


func _done() -> void:
	print("GULLYS_MEAL%s: %s" % [who, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit(0 if failed == 0 else 1)


# --- with a guest ---

## Waits until `f` is true, `most` seconds at most; whether it came.
func _until(f: Callable, most: float) -> bool:
	var t := 0.0
	while not f.call() and t < most:
		await _wait(0.1)
		t += 0.1
	return f.call()


## Keeps the record's stages and bites in the order they reach this machine.
func _watch(key: String, value) -> void:
	if key != "gullys_meal" or not value is Dictionary or (value as Dictionary).is_empty():
		return
	if str(value["stage"]) == "ordered" and not stages.is_empty() and stages[-1] != "ordered":
		stages = []                # a new meal
		bites = []
	if stages.is_empty() or stages[-1] != str(value["stage"]):
		stages.append(str(value["stage"]))
	if bites.is_empty() or bites[-1] != int(value["bites"]):
		bites.append(int(value["bites"]))


## The host puts a body somewhere; a guest asks for it.
@rpc("any_peer", "call_remote", "reliable")
func put_me(at: Vector3) -> void:
	var id := multiplayer.get_remote_sender_id()
	var p: Node = main.players.get_node_or_null(str(id))
	if multiplayer.is_server() and p != null:
		p.teleport.rpc_id(id, at)


## The eater tells the watcher what is left on the table, as the eater's machine draws it.
@rpc("any_peer", "call_remote", "reliable")
func i_have(drawn: Dictionary) -> void:
	their = drawn
	got_it.rpc_id(multiplayer.get_remote_sender_id())


@rpc("any_peer", "call_remote", "reliable")
func got_it() -> void:
	heard = true


func _stand_guest(c: Node3D, local: Vector3, look: Vector3) -> void:
	var at := c.global_transform * Vector3(local.x, 1.0, local.z)
	put_me.rpc_id(1, at)
	await _until(func(): return Vector2(me.global_position.x - at.x, me.global_position.z - at.z).length() < 0.5, 8.0)
	var to := c.global_transform * look - at
	to.y = 0.0
	me.global_basis = Basis.looking_at(to.normalized(), Vector3.UP)
	await _wait(1.0)


## Whether the meal is on the table: served, in this peer's name, and the burger drawn here.
func _served_to(id: int) -> bool:
	return str(_meal().get("stage", "")) == "served" and int(_meal().get("by", 0)) == id \
		and is_instance_valid(keeper.holder) and keeper.holder.get_node_or_null("Tray/Burger") != null


## What both machines ask of the meal once the eater has sat down.
func _judge_eating(g: String) -> void:
	var n := int(keeper.conf["bites"])
	await _until(func(): return str(_meal().get("stage", "")) == "eaten", float(n) * float(keeper.conf["bite_every"]) + 10.0)
	await _wait(0.5)             # (drawn on the keeper's next look)
	_say(stages == ["ordered", "served", "eating", "eaten"] and bites == range(n, -1, -1),
		"%s3 the meal went %s, bites %s" % [g, stages, bites])
	_say(keeper.holder.get_node_or_null("Tray/Paper") != null and keeper.holder.get_node_or_null("Tray/Burger") == null, "%s3 the paper is left, the burger gone" % g)


## This machine's player orders, sits and eats by their own offers. False when it cannot go on.
func _eat(g: String, stand: Callable) -> bool:
	var c := _cafe()
	var conf: Dictionary = keeper.conf
	var id := int(me.get("peer_id"))
	var counter: Array = conf["counter"]
	await stand.call(c, Vector3(float(counter[0]), 0, float(counter[2]) + 0.3), Vector3(float(counter[0]), 0, -2.0))
	var won: Dictionary = main.offers.look(me)
	_say(str(won.get("verb", "")) == "order", "%s1 at the counter the offer is '%s'" % [g, won.get("label", "")])
	main.offers.press(me, "use")
	var served := await _until(func(): return _served_to(id), float(conf["cook"]) + 15.0)
	_say(served, "%s1 served, the burger drawn here: %s" % [g, _meal()])
	if not served:
		return false
	var booth := int(_meal()["booth"])
	var table: Array = conf["booths"][booth]
	var side := -signf(float(table[0]))
	var seat := "fixed:gullys:%d,1,%d" % [booth, int(side)]
	await stand.call(c, Vector3(float(table[0]) + side * 0.8, 0, float(table[1]) + 0.56), Vector3(float(table[0]), 0, float(table[1]) + 0.56))
	var bench: Dictionary = main.offers.look(me)
	main.offers.press(me, "use")
	var sat := await _until(func(): return str(me.get("seat")) == seat and str(main.seats.seat_of(id)) == seat, 5.0)
	_say(sat, "%s2 the offer '%s' on '%s' sat them at '%s'" % [g, bench.get("label", ""), bench.get("thing", ""), me.get("seat")])
	await _judge_eating(g)
	me.unseat()
	await _wait(1.5)
	var here := _drawn()
	_say(here.has("Napkin") and here.has("Tray/Board") and here.has("Tray/Card"), "%s4 up again, left behind: %s" % [g, here.keys()])
	i_have.rpc_id(1 if who != "" else multiplayer.get_peers()[0], here)
	_say(await _until(func(): return heard, 10.0), "%s4 the other machine has what was seen here" % g)
	return true


## The other player eats and this machine watches.
func _watch_them(g: String, id: int, most: float) -> bool:
	var served := await _until(func(): return _served_to(id), most)
	_say(served, "%s1 their order is served, their name on it, the burger drawn here: %s" % [g, _meal()])
	if not served:
		return false
	var mine := "fixed:gullys:%d," % int(_meal()["booth"])
	var sat := await _until(func(): return str(main.seats.seat_of(id)).begins_with(mine), 30.0)
	_say(sat, "%s2 the seat table has them at '%s' (their body here says '%s')" % [g, main.seats.seat_of(id), main.players.get_node(str(id)).get("seat")])
	await _judge_eating(g)
	await _until(func(): return not their.is_empty(), 30.0)
	var here := _drawn()
	_say(not their.is_empty() and their == here and here.has("Napkin"), "%s4 they are up; drawn the same on both: %s%s" % [g, here.keys(), "" if their == here else " (they had %s)" % their])
	return true


func _with_guest() -> void:
	Net.shared_changed.connect(_watch)
	if not await _until(func(): return main.players.get_child_count() >= 2, 150.0):
		_say(false, "no guest came")
		_done()
		return
	if await _go() == null:
		_say(false, "Gully's square %s did not load" % GULLYS)
		_done()
		return
	if await _watch_them("G", multiplayer.get_peers()[0], 90.0) and failed == 0:
		await _eat("H", _stand)
	await _wait(4.0)             # (the guest says its verdict first)
	_done()


func _as_guest() -> void:
	Net.shared_changed.connect(_watch)
	put_me.rpc_id(1, Vector3(GULLYS.x * 100.0, main.city.stand_on(Vector3(GULLYS.x * 100.0, 0.0, GULLYS.y * 100.0)) + 2.0, GULLYS.y * 100.0))
	if not await _until(func(): return _cafe() != null and is_instance_valid(keeper.holder), 90.0):
		_say(false, "Gully's square %s did not load" % GULLYS)
		_done()
		return
	await _wait(3.0)
	if await _eat("G", _stand_guest) and failed == 0:
		await _watch_them("H", 1, float(keeper.conf["cook"]) + 17.0)
	_done()
