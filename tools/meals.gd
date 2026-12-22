extends Node
## Check: any diner and any bar, served from data alone (item 791; mods/base/scripts/meals.gd,
## mods/base/diners/test_diner.json and test_bar.json, the test place tools/meals_place.tscn).
## The host stands the test place (a diner, and a bar turned a quarter round) on the ground by the player,
## shares where, and waits for a guest, which stands the same place there. Then, through the real offers
## and seats:
##   D1 at the diner's counter, where the Blue Plate is asked for, the one offer is "order" for it; Use takes
##      it: its price leaves the purse, seat 1 is held, the counter says so, the ticket is on seat 1's table;
##      a step along the counter the offer is the Coffee instead;
##   D2 served after its cook time: the plate and the meatloaf on seat 1's table;
##   D3 at seat 1 the Use offer is "Sit" on it; sat, it is eaten bite by bite, the fork left on the plate;
##   B1 at the bar, the Pint of Lager: paid, stool 1 held; served on the shelf by stool 1; sat there, drunk
##      sip by sip, the glass left and the beer gone;
##   B2 the purse emptied to less than a Whisky: asked, the bar says so, nothing taken, the pint left as it is.
##   D4, B3 walked off with it eaten or drunk: the order is cleared, seat 1 free for anybody (Codex, row 591);
##   B4 a Whisky paid for and left undrunk: walked off, it is kept and its stool held.
## The guest (the same scene, --join) draws from the host's record alone: at every change it compares its
## own counter words and the trays and parts on each table with what the record says, and ends with
## MEALS guest: PASS once it has seen, at each place, a serving drawn on its table, then eaten, then cleared.
##     godot --headless --path . tools/meals.tscn -- --host     (and a second: tools/meals.tscn -- --join=127.0.0.1)
## Ends with MEALS: PASS or FAIL. Made faults: --meals-gullys-only (no place but Gully's is served: D1 fails),
## --meals-free (no money taken: D1 and B1 fail), --meals-keep-eaten (an eaten order outlives its eater:
## D4 and B3 fail, and the guest never sees one cleared); on the guest alone, --meals-guest-late (it judges no
## record with a serving in it, as a guest that receives only the final records: the guest fails).

const PLACE := preload("res://tools/meals_place.tscn")
const SHARED_AT := "meals_check_at"
const SHARED_DONE := "meals_check_done"

var main: Node
var me: Node3D
var keeper: Node
var place: Node3D
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("MEALS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run() -> void:
	main = get_parent()
	get_tree().create_timer(200.0).timeout.connect(func():
		print("MEALS%s: FAIL (timed out)" % (" guest" if not multiplayer.is_server() else ""))
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	keeper = get_node_or_null("/root/Hooks/base_meals")
	if keeper == null:
		print("MEALS: FAIL no keeper (mods/base/scripts/meals.gd) was loaded")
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


## Puts the player at a place's spot, in that place's metres, facing toward `look`.
func _stand(p: Node3D, local: Vector3, look: Vector3) -> void:
	var at := p.global_transform * Vector3(local.x, 0.0, local.z)
	at.y = main.city.stand_on(at) + 0.2
	me.teleport(at)
	var to := p.global_transform * look - at
	to.y = 0.0
	if to.length() > 0.01:
		me.global_basis = Basis.looking_at(to.normalized(), Vector3.UP)
	await _wait(0.8)


## The nearest open, level patch by the spawn for the test place (the diner, and the bar 14 m along x):
## nothing solid from 0.3 m to 2.3 m above its floor (a wall by one spawn pushed the player off the counter).
func _clear_spot() -> Vector3:
	var space := me.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(21.0, 2.0, 8.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.exclude = [me.get_rid()]
	var tries: Array = []
	for dx in range(-48, 49, 6):
		for dz in range(-48, 49, 6):
			tries.append(Vector3(dx, 0, dz))
	tries.sort_custom(func(a, b): return a.length() < b.length())
	for d: Vector3 in tries:
		var at := me.global_position + d
		at.y = main.city.stand_on(at)
		var lo := INF
		var hi := -INF
		for c in [Vector3(-3, 0, -2), Vector3(17, 0, -2), Vector3(-3, 0, 4), Vector3(17, 0, 4)]:
			var y: float = main.city.stand_on(at + c)
			lo = minf(lo, y)
			hi = maxf(hi, y)
		if hi - lo > 0.3:
			continue
		q.transform = Transform3D(Basis(), at + Vector3(7.0, 1.3 + hi - at.y, 1.0))
		if space.intersect_shape(q, 1).is_empty():
			return at
	print("MEALS FAIL: no open patch for the test place near the spawn")
	return me.global_position


func _rec(k: String) -> Dictionary:
	return (Net.shared.get("meals", {}) as Dictionary).get(k, {})


func _order(k: String) -> Dictionary:
	return (_rec(k).get("orders", {}) as Dictionary).get(str(int(me.get("peer_id"))), {})


func _voice(k: String) -> String:
	var pl: Dictionary = keeper.places.get(k, {})
	return str(pl["voice"].text) if not pl.is_empty() and is_instance_valid(pl["voice"]) else "(no counter)"


func _drawn(k: String, n: String) -> Node3D:
	var pl: Dictionary = keeper.places.get(k, {})
	if pl.is_empty() or not is_instance_valid(pl["holder"]):
		return null
	var x := (pl["holder"] as Node3D).get_node_or_null(n) as Node3D
	return x if x != null and not x.is_queued_for_deletion() else null


func _until(k: String, stage: String, most: float) -> float:
	var t := 0.0
	while str(_order(k).get("stage", "")) != stage and t < most:
		await _wait(0.25)
		t += 0.25
	return t


## Walks well away from both places (past their "away"), and waits for the host's clock to see it.
func _leave() -> void:
	me.unseat()
	await _stand(place, Vector3(7.0, 0, 30.0), Vector3(7.0, 0, 40.0))
	await _wait(1.5)


func host() -> void:
	main.economy.force = 1          # money on: the price is paid
	var at := _clear_spot()
	Net.share(SHARED_AT, [at.x, at.y, at.z])
	_stand_place(at)
	# The test place's floor cleared of loose things (a bench by the spawn pushed the player off the counter).
	var cleared := 0
	for e in main.entities.get_children():
		if e is RigidBody3D and Vector2(e.global_position.x - at.x - 7.0, e.global_position.z - at.z).length() < 18.0:
			e.queue_free()
			cleared += 1
	print("MEALS the test place stands at %s, %d loose things cleared off its floor" % [at.snappedf(0.01), cleared])
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 90.0:
		await _wait(0.5)
		t += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined after %.1f s" % t)
	await _wait(4.0)                # (its city built, the place stood)
	var diner := place.get_node("Diner") as Node3D
	var bar := place.get_node("Bar") as Node3D
	var dk: String = keeper.key_of("test_diner", diner.global_position)
	var bk: String = keeper.key_of("test_bar", bar.global_position)
	var dc: Dictionary = keeper.diners["test_diner"]
	var bc: Dictionary = keeper.diners["test_bar"]
	var key := "peer %d" % int(me.get("peer_id"))

	# --- D1: order the Blue Plate.
	await _stand(diner, Vector3(-0.7, 0, -0.5), Vector3(-0.7, 0, -2.0))
	var won: Dictionary = main.offers.look(me)
	_say(str(won.get("verb", "")) == "order" and str(won.get("label", "")).contains("Blue Plate"), "D1 at the diner's counter the offer is '%s' (%s), standing at %s, the diner at %s, offers %s" % [won.get("verb", ""), won.get("label", ""),
		me.global_position.snappedf(0.01), diner.global_position.snappedf(0.01), main.offers.offers.map(func(x): return "%s:%s" % [x["verb"], x.get("label", "")])])
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _wait(0.6)
	var o := _order(dk)
	_say(str(o.get("stage", "")) == "ordered" and int(o.get("seat", -1)) == 0 and int(o.get("item", -1)) == 0, "D1 the order is taken: %s" % o)
	_say(main.economy.purse(key) == purse - 9, "D1 paid: the purse %d -> %d (the Blue Plate is 9)" % [purse, main.economy.purse(key)])
	_say(_voice(dk) == str(dc["lines"]["ordered"]) % ["Blue Plate", 1], "D1 the counter answers: '%s'" % _voice(dk))
	_say(_drawn(dk, "Seat1/Ticket") != null, "D1 the ticket is on seat 1's table")
	await _stand(diner, Vector3(0.7, 0, -0.5), Vector3(0.7, 0, -2.0))
	won = main.offers.look(me)
	_say(str(won.get("label", "")).contains("Coffee"), "D1 a step along, the offer is '%s'" % won.get("label", ""))

	# --- D2: served.
	t = await _until(dk, "served", 10.0)
	var plate := _drawn(dk, "Seat1/Meatloaf")
	var table: Vector3 = diner.global_transform * Vector3(-2.0, 0.75, 1.0)
	_say(str(_order(dk).get("stage", "")) == "served" and plate != null and Vector2(plate.global_position.x - table.x, plate.global_position.z - table.z).length() < 0.2,
		"D2 served after %.1f s, the meatloaf on seat 1's table" % t)

	# --- D3: sit at seat 1 and eat.
	var seat := "fixed:meal:%s:0" % dk
	await _stand(diner, Vector3(-2.8, 0, 1.5), Vector3(-2.0, 0, 1.5))
	var at_seat: Dictionary = main.offers.look(me)
	_say(str(at_seat.get("verb", "")) == "seat" and str(at_seat.get("thing", "")) == seat, "D3 at seat 1 the offer is '%s' on '%s'" % [at_seat.get("label", ""), at_seat.get("thing", "")])
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(str(me.get("seat")) == seat, "D3 sat at '%s'" % me.get("seat"))
	var bites := {}
	t = 0.0
	while str(_order(dk).get("stage", "")) != "eaten" and t < 15.0:
		bites[int(_order(dk).get("bites", -1))] = true
		await _wait(0.25)
		t += 0.25
	await _wait(0.5)
	_say(str(_order(dk).get("stage", "")) == "eaten" and bites.size() >= 4, "D3 eaten in %.1f s, bites seen %s" % [t, bites.keys()])
	_say(_drawn(dk, "Seat1/Fork") != null and _drawn(dk, "Seat1/Meatloaf") == null and _drawn(dk, "Seat1/Plate") != null, "D3 the plate and fork are left, the food gone")
	me.unseat()
	await _wait(0.6)

	# --- D4: walk off with the plate eaten: the order is cleared, seat 1 free for anybody (Codex, row 591).
	await _leave()
	_say(_order(dk).is_empty() and _drawn(dk, "Seat1") == null and keeper._free_seat(dk, keeper._place(dk), 99999) == 0,
		"D4 walked off after eating: the order is %s, seat 1's table %s, the first free seat for another %d" % [_order(dk), "cleared" if _drawn(dk, "Seat1") == null else "NOT cleared", keeper._free_seat(dk, keeper._place(dk), 99999)])

	# --- B1: a pint at the bar.
	await _stand(bar, Vector3(-0.7, 0, -0.5), Vector3(-0.7, 0, -2.0))
	won = main.offers.look(me)
	_say(str(won.get("label", "")).contains("Pint of Lager"), "B1 at the bar the offer is '%s'" % won.get("label", ""))
	purse = main.economy.purse(key)
	main.offers.press(me, "use")
	await _wait(0.6)
	o = _order(bk)
	_say(str(o.get("stage", "")) == "ordered" and int(o.get("seat", -1)) == 0 and main.economy.purse(key) == purse - 6, "B1 paid %d -> %d, stool 1 held: %s" % [purse, main.economy.purse(key), o])
	t = await _until(bk, "served", 8.0)
	_say(_drawn(bk, "Seat1/Beer") != null, "B1 served after %.1f s, the beer by stool 1" % t)
	await _stand(bar, Vector3(-1.8, 0, 2.5), Vector3(-1.0, 0, 2.5))
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(str(me.get("seat")) == "fixed:meal:%s:0" % bk, "B1 sat on stool 1: '%s'" % me.get("seat"))
	t = await _until(bk, "eaten", 12.0)
	await _wait(0.5)
	_say(str(_order(bk).get("stage", "")) == "eaten" and _drawn(bk, "Seat1/Beer") == null and _drawn(bk, "Seat1/Glass") != null, "B1 drunk in %.1f s, the glass left" % t)
	me.unseat()
	await _wait(0.6)

	# --- B3: walk off with the glass drunk: the order is cleared, stool 1 free.
	await _leave()
	_say(_order(bk).is_empty() and _drawn(bk, "Seat1") == null and keeper._free_seat(bk, keeper._place(bk), 99999) == 0,
		"B3 walked off after drinking: the order is %s, the first free stool for another %d" % [_order(bk), keeper._free_seat(bk, keeper._place(bk), 99999)])

	# --- B2: short of a Whisky.
	main.economy.move("purse:" + key, "town", maxi(0, main.economy.purse(key) - 3), "check: emptied")
	await _stand(bar, Vector3(0.7, 0, -0.5), Vector3(0.7, 0, -2.0))
	var before := _order(bk).duplicate()
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(_voice(bk) == str(bc["lines"]["short"]) % ["Whisky", main.economy.shown(8)] and main.economy.purse(key) == 3 and _order(bk) == before,
		"B2 with 3 in the purse the bar says '%s', and nothing is ordered" % _voice(bk))

	# --- B4: a Whisky paid for and left undrunk: walked off, it is kept and its stool held.
	main.economy.move("town", "purse:" + key, 10, "check: refilled")
	main.offers.press(me, "use")
	await _wait(0.6)
	_say(str(_order(bk).get("stage", "")) == "ordered" and int(_order(bk).get("seat", -1)) == 0, "B4 a Whisky ordered: %s" % _order(bk))
	await _leave()
	_say(bool(_order(bk).get("out", false)) and str(_order(bk).get("stage", "")) in ["ordered", "served"] and _drawn(bk, "Seat1/Ticket") != null and keeper._free_seat(bk, keeper._place(bk), 99999) == 1,
		"B4 walked off before drinking it: the order is kept (%s), stool 1 held, the first free stool for another %d" % [_order(bk), keeper._free_seat(bk, keeper._place(bk), 99999)])
	await _wait(1.5)
	Net.share(SHARED_DONE, true)   # the guest gives its verdict
	await _wait(3.0)               # (the guest's last look)
	print("MEALS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The guest: stands the place where the host says, and checks that what it draws is what the record says.
func guest() -> void:
	var t := 0.0
	while not Net.shared.has(SHARED_AT) and t < 60.0:
		await _wait(0.25)
		t += 0.25
	if not Net.shared.has(SHARED_AT):
		print("MEALS guest: FAIL the host never said where the place is")
		get_tree().quit(1)
		return
	var a: Array = Net.shared[SHARED_AT]
	_stand_place(Vector3(float(a[0]), float(a[1]), float(a[2])))
	# Out of the host's way (its body at the counter or a seat would push the host's player off them).
	var aside := place.global_position + Vector3(7, 0, 9)
	aside.y = main.city.stand_on(aside) + 0.2
	me.teleport(aside)
	var seen := {}                        # places where an order was seen eaten
	var served := {}                      # places where a serving was seen drawn on its table
	var gone := {}                        # places where an eaten order was then seen cleared
	var bad := 0
	var last := ""
	var late := "--meals-guest-late" in OS.get_cmdline_user_args()
	while t < 180.0 and not Net.shared.has(SHARED_DONE):
		await _wait(0.5)
		t += 0.5
		var all: Dictionary = Net.shared.get("meals", {})
		var now := JSON.stringify(all)
		if now == last:
			continue
		last = now
		if late and now.contains('"stage":"served"') or late and now.contains('"stage":"eating"'):
			continue                      # made fault: a guest that misses every serving (Codex, row 591)
		# The keeper draws on its next look: judge a record it has drawn (the host may move on meanwhile).
		for i in 8:
			await _wait(0.3)
			all = Net.shared.get("meals", {})
			var drawn := true
			for k in all:
				if keeper.places.has(k) and str(keeper.places[k]["drawn"]) != JSON.stringify(all[k]):
					drawn = false
			if drawn:
				break
		for k in all:
			var rec: Dictionary = all[k]
			if not keeper.places.has(k):
				print("MEALS guest FAIL: no place %s drawn here" % k)
				bad += 1
				continue
			var same := _voice(k) == str(rec.get("line", ""))
			var orders: Dictionary = rec.get("orders", {})
			var trays := 0
			for n in (keeper.places[k]["holder"] as Node3D).get_children():
				if str(n.name).begins_with("Seat") and not n.is_queued_for_deletion():
					trays += 1
			same = same and trays == orders.size()
			var place_id := str(k).get_slice("@", 0)
			for who in orders:
				var o: Dictionary = orders[who]
				var n := "Seat%d/" % (int(o["seat"]) + 1)
				var stage := str(o["stage"])
				same = same and _drawn(k, n + "Ticket") != null
				var dish: Dictionary = keeper.places[k]["conf"]["menu"][int(o["item"])]
				var food := 0
				for part in dish["parts"]:
					var want: bool = stage != "ordered" and not (part.has("eaten") and stage == "eaten") and not (bool(part.get("after", false)) and stage != "eaten")
					if (_drawn(k, n + str(part["name"])) != null) != want:
						same = false
					if want and part.has("eaten"):
						food += 1
				if same and stage in ["served", "eating"] and food > 0:
					served[place_id] = true       # a serving seen on its table
				if stage == "eaten":
					seen[place_id] = true
			if same and orders.is_empty() and seen.has(place_id):
				gone[place_id] = true             # ... and, eaten, cleared away as its eater left
			print("MEALS guest sees %s: '%s', %d on the tables, %s" % [k, _voice(k), trays, "the same as the record" if same else "NOT the same as the record"])
			if not same:
				bad += 1
		if seen.has("test_diner") and seen.has("test_bar") and gone.has("test_diner") and gone.has("test_bar"):
			break
	var ok := bad == 0
	for id in ["test_diner", "test_bar"]:
		ok = ok and served.has(id) and seen.has(id) and gone.has(id)
	print("MEALS guest: %s" % ("PASS" if ok else "FAIL (%d differ; a serving seen at %s, eaten at %s, cleared at %s)" % [bad, served.keys(), seen.keys(), gone.keys()]))
	get_tree().quit(0 if ok else 1)
