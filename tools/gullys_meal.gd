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
## Ends with GULLYS_MEAL: PASS or FAIL. To see it fail: --gullys-meal-forget clears the record as the
## square goes (M5 and M6 fail); --gullys-meal-overbook promises booth 1 in a full room (M7 fails).

const GULLYS := Vector2i(-64, 78)

var main: Node
var me: Node3D
var keeper: Node
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("GULLYS_MEAL %s: %s" % ["ok" if ok else "FAIL", what])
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
	get_tree().create_timer(280.0).timeout.connect(func():
		print("GULLYS_MEAL: FAIL (timed out)")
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
	print("GULLYS_MEAL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
