extends Node
## Check: the errand slot and the first street errands (docs/people.md Job 6; core/street_errand.gd,
## mods/base/people/street_errands.json). Not tools/errands.gd, which is item 292's (where walkers go).
##     -- --host --peopleerrands [--port=N]
## On a floor of its own high over the map stand two shops and a pub, each a door record of the hours'
## keeper (core/hours_keeper.gd), so the errands find them as they find the map's. By the hour: at 20:00
## nobody takes "Looks in a shop" (shut) and the pub is still there; at 13:00 the shop is. One looks in
## the shop: walks in through the doorway, stands inside, comes out through it and is back on their way.
## One carries shopping home: out of the shop with the pose "carry", walking. One is frightened inside:
## the errand is dropped that instant and they make for the doorway first, then out. One whose doorway is
## blocked gives up after `give_up` seconds and is back on their way. One stands outside the pub, one
## stands about, both with the pose "lean". Sixteen walkers left to themselves take errands of their own
## by the data's shares, and no errand puts anybody in the street (the crowd's count holds).
##     -- --host --peopleerrands=guest   with   -- --join=127.0.0.1 --peopleerrands=guest   beside it
## The same, with a guest near: it must see somebody carrying shopping and somebody leaning.
## Over a long stretch of the map's road under the floor (item 473), judged by the road under it: nobody in
## its lanes or on a crossing of their way takes an errand, a stand aside is never in the lanes, and a shop
## over the road is not picked though nearer than one on this side.
## Made faults: --errands-break=stay (a reaction never drops an errand), --errands-break=shut (a shut
## shop is gone into), --errands-break=road (the road is not looked at): each must end ERRANDS: FAIL. Ends with ERRANDS: PASS or FAIL (ERRANDS_GUEST: on =guest).

const Errand := preload("res://core/street_errand.gd")
const DoorBox := preload("res://core/door_box.gd")
const FLOOR := 360.0
const KIND := "base:pedestrian"

var main: Node
var me: Node3D
var failed := 0
var tag := "ERRANDS"
var spawned: Array = []
var events: Array = []


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "ERRANDS_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	for rule in ["base:traffic", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 20.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var guest: Node3D = null
	if mode == "guest":
		var waited := 0.0
		while guest == null and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
			for p in main.players.get_children():
				if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
					guest = p
		_say(guest != null, "a guest joined (%.0f s)" % waited)
		if guest == null:
			_end()
			return
		await _wait(3.0)
	_stage()
	me.global_position = _on(Vector3(0, 0, -6), 1.0)
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-4, 0, -4), 1.0))
	var shop := _place("t1", "shop", Vector2(0, 16), 0.0)
	var stuck_shop := _place("t2", "shop", Vector2(30, 16), 30.0)
	var pub := _place("t3", "pub", Vector2(-30, 16), -30.0)
	_wall(_on(Vector3(30, 0, 10.6), 1.5), Vector3(4, 3, 1))      # (the second shop's doorway blocked)
	Hooks.on("person_errand", func(i): events.append(i))
	await _wait(1.0)
	var keeper: Node = main.hours_keeper

	# 0. the data
	var names: Array = []
	for r in Errand.data().get("errands", []):
		names.append(str(r.get("name", "")))
	_say(names.has("looks_in_shop") and names.has("carries_shopping") and names.has("stands_about") and names.has("outside_pub"), "the four errands are in the data (%s)" % ", ".join(names))

	# 1. by the hour
	Rules.set_value("base:time_of_day", 20.0)      # (again, once in the game: a start that came late set the clock after the first)
	var a: Node3D = await _someone(Vector3(0, 0, 4), 81001)
	var t := 0.0
	while t < 10.0 and not (keeper.is_shut(shop) and not keeper.is_shut(pub)):      # (the keeper looks four times a second, once in the game)
		await _wait(0.25)
		t += 0.25
	_say(keeper.is_shut(shop) and not keeper.is_shut(pub), "at 20:00 the shop is shut and the pub open (hour %.1f, hours kept %s, %.2f s)" % [keeper.hour_now(), keeper.keeping(), t])
	var shut_try := Errand.try(a, "looks_in_shop")
	if shut_try:
		await _wait(3.0)
	_say(not shut_try and not keeper.place_at(a.global_position).size(), "nobody goes into a shut shop (taken: %s)" % shut_try)
	_drop(a)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(0.6)
	_say(not keeper.is_shut(shop), "at 13:00 the shop is open")

	# 2. in through the doorway, out again, back on their way
	var took := Errand.try(a, "looks_in_shop")
	_say(took and str(a.errand.get("name", "")) == "looks_in_shop", "one takes \"Looks in a shop\" (%s)" % a.errand.get("name", "-"))
	var door := _floor_of(shop)
	var by_door := INF
	t = 0.0
	while t < 25.0 and not (a.errand.has("steps") and a.errand["steps"][int(a.errand["i"])].has("wait")):
		await _wait(0.1)
		t += 0.1
		by_door = minf(by_door, _flat(a.global_position, door))
	var inside: bool = keeper.place_at(a.global_position).size() > 0
	_say(inside and by_door < 0.8, "they walk in through the doorway (%.1f m from it at the nearest) and stand inside (%s, %.1f s)" % [by_door, inside, t])
	if a._err.has("left"):
		a._err["left"] = 2.0
	by_door = INF
	t = 0.0
	while t < 25.0 and not a.errand.is_empty():
		await _wait(0.1)
		t += 0.1
		if not a.errand.is_empty() and int(a.errand["i"]) >= 3:
			by_door = minf(by_door, _flat(a.global_position, door))
	var ends := events.filter(func(e): return e.get("entity") == a and str(e.get("step")) == "done")
	_say(a.errand.is_empty() and ends.size() == 1 and by_door < 0.8, "and come out through it, the errand done (%d done; %.1f m from the doorway)" % [ends.size(), by_door])
	await _wait(3.0)
	_say(keeper.place_at(a.global_position).is_empty() and a.walked > 3.0, "back on their way, outside (%.1f m walked)" % a.walked)

	# 3. carrying shopping home
	var b: Node3D = await _someone(Vector3(2, 0, 4), 81002)
	_say(Errand.try(b, "carries_shopping"), "one takes \"Carries shopping home\"")
	t = 0.0
	var carried := false
	var carry_v := 0.0
	while t < 40.0 and not carried:
		await _wait(0.1)
		t += 0.1
		if b.errand.has("steps") and b.errand["steps"][int(b.errand["i"])].has("wait") and float(b._err.get("left", 0.0)) > 2.0:
			b._err["left"] = 2.0
		if b.pose == "carry" and keeper.place_at(b.global_position).is_empty():
			await _wait(1.0)
			carry_v = Vector2(b.linear_velocity.x, b.linear_velocity.z).length()
			carried = b.pose == "carry"
	_say(carried and carry_v > 0.5, "out of the shop with the shopping (pose %s), walking on at %.1f m/s (%.1f s)" % [b.pose, carry_v, t])
	if guest != null:
		await _wait(4.0)
	_drop(b)
	_say(b.pose == "", "the pose goes with the errand")

	# 4. frightened inside: the doorway first
	var c: Node3D = await _someone(Vector3(-2, 0, 4), 81003)
	Errand.try(c, "looks_in_shop")
	t = 0.0
	while t < 25.0 and not (c.errand.has("steps") and c.errand["steps"][int(c.errand["i"])].has("wait")):
		await _wait(0.1)
		t += 0.1
	_say(keeper.place_at(c.global_position).size() > 0, "a third stands inside the shop")
	var dropped_n := events.filter(func(e): return e.get("entity") == c and str(e.get("step")) == "dropped").size()
	c.back_off(_on(Vector3(c.global_position.x, 0, 19.5), 1.0), 15.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var haven = c._haven
	_say(c.errand.is_empty() and events.filter(func(e): return e.get("entity") == c and str(e.get("step")) == "dropped").size() == dropped_n + 1, "frightened, the errand is dropped at once (%s)" % [c.errand.get("name", "none")])
	_say(haven != null and _flat(haven, door) < 0.2, "and they make for the doorway first (%s)" % [haven])
	by_door = INF
	t = 0.0
	while t < 5.0:
		await _wait(0.1)
		t += 0.1
		by_door = minf(by_door, _flat(c.global_position, door))
	_say(by_door < 1.6 and keeper.place_at(c.global_position).is_empty(), "out through it (%.1f m from the doorway at the nearest), and away" % by_door)

	# 5. give_up
	var d: Node3D = await _someone(Vector3(30, 0, 4), 81004)
	_say(Errand.try(d, "looks_in_shop") and d._err.get("place", {}).get("key", "") == stuck_shop["key"], "one sets off for the shop whose doorway is blocked")
	d._err["give_up"] = 4.0
	var started := _now()
	t = 0.0
	while t < 10.0 and not d.errand.is_empty():
		await _wait(0.1)
		t += 0.1
	var gave := events.filter(func(e): return e.get("entity") == d and str(e.get("step")) == "dropped")
	_say(d.errand.is_empty() and gave.size() == 1 and _now() - started > 3.9, "they give up after their give_up seconds (%.1f s)" % (_now() - started))

	# 6. outside the pub, and standing about
	var e: Node3D = await _someone(Vector3(-30, 0, 4), 81005)
	var f: Node3D = await _someone(Vector3(-12, 0, 3), 81006)
	_say(Errand.try(e, "outside_pub") and Errand.try(f, "stands_about"), "one takes \"Stands outside the pub\", one \"Stands about\"")
	t = 0.0
	while t < 20.0 and not (e.pose == "lean" and f.pose == "lean"):
		await _wait(0.1)
		t += 0.1
	var pub_door := _floor_of(pub)
	var ed := _flat(e.global_position, pub_door)
	_say(e.pose == "lean" and keeper.place_at(e.global_position).is_empty() and ed < 4.5, "outside the pub, leaning, %.1f m from its door" % ed)
	await _wait(0.5)
	_say(f.pose == "lean" and Vector2(f.linear_velocity.x, f.linear_velocity.z).length() < 0.3, "standing about, leaning, still")
	if guest != null:
		await _wait(4.0)

	# 7. left to themselves
	var crowd_before := get_tree().get_nodes_in_group("npcs").size()
	var walkers: Array = []
	for i in 16:
		var w: Node3D = await _someone(Vector3(-10 + i * 1.3, 0, 6), 81100 + i, Vector3(-10 + i * 1.3 + 12, 0, 6))
		w._err_next = 0.01
		walkers.append(w)
	await _wait(2.0)
	var on := walkers.filter(func(w): return not w.errand.is_empty())
	_say(on.size() > 0, "%d of 16 walkers took an errand of their own" % on.size())
	_say(get_tree().get_nodes_in_group("npcs").size() == crowd_before + 16, "no errand puts anybody in the street (%d people, %d before and 16 more)" % [get_tree().get_nodes_in_group("npcs").size(), crowd_before])
	for w in walkers:
		_drop(w)
		w._err_next = 99999.0

	# 8. the road (item 473): over a stretch of the map's road, judged by the road under the floor
	await _road()
	for p in spawned:
		if is_instance_valid(p):
			p.queue_free()
	if guest != null:
		await _wait(6.0)
	_end()


## Item 473: a long straight stretch of the map's road under the floor (within the floor's 300 m): no errand
## begins in its lanes or on a crossing, a stand aside is never in them, and a door over it is not picked
## (a nearer one across the road loses to a farther one on this side). Made fault: --errands-break=road.
func _road() -> void:
	var city = main.get("city")
	if city == null or not city.has_method("in_lanes"):
		_say(false, "the road: no city to stage over")
		return
	var mid := Vector2.INF
	var u := Vector2.ZERO
	for seg in city.road_segments():
		var a: Vector2 = city.corner_flat(seg[0])
		var b: Vector2 = city.corner_flat(seg[1])
		var c := (a + b) * 0.5
		if a.distance_to(b) < 50.0 or absf(c.x) > 120.0 or absf(c.y) > 120.0:
			continue
		if not _lanes(city, c):
			continue
		mid = c
		u = (b - a).normalized()
		break
	_say(mid != Vector2.INF, "a stretch of road under the floor (%s)" % mid)
	if mid == Vector2.INF:
		return
	var n := Vector2(-u.y, u.x)
	var edge: Array[float] = [0.0, 0.0]
	for k in 2:
		var s := 1.0 if k == 0 else -1.0
		while edge[k] < 20.0 and _lanes(city, mid + n * s * edge[k]):
			edge[k] += 0.25
	var here := mid + n * (edge[0] + 2.0)
	var over := mid - n * (edge[1] + 2.0)
	var along := here + u * 22.0
	_say(edge[0] < 20.0 and edge[1] < 20.0 and not _lanes(city, here) and not _lanes(city, over) and not _lanes(city, along) and not city.lanes_between(_on3(here), _on3(along), 0.5),
		"its lanes end %.1f and %.1f m from its middle; both pavements are clear of them" % [edge[0], edge[1]])
	# the door over the road is nearer than the one along this side
	var far := _door_at("t5", "test_road", along)
	var near := _door_at("t4", "test_road", over)
	var g: Node3D = await _someone(Vector3(here.x, 0, here.y), 81200, Vector3(here.x + u.x * 4.0, 0, here.y + u.y * 4.0))
	var got: Dictionary = Errand.place_near(g, "test_road", 40.0)
	_say(str(got.get("key", "")) == far["key"], "a door over the road (%.1f m) is not picked; the one on this side (%.1f m) is (picked %s)" % [here.distance_to(over), here.distance_to(along), got.get("key", "none")])
	keeper_forget(["t4:0", "t5:0"])
	# in the lanes
	var h: Node3D = await _someone(Vector3(mid.x, 0, mid.y), 81201, Vector3(mid.x + u.x * 4.0, 0, mid.y + u.y * 4.0))
	h.global_position = _on(Vector3(mid.x, 0, mid.y), 0.95)
	var in_free: bool = Errand.free_for(h)
	var in_took := Errand.try(h, "stands_about")
	_say(not in_free and not in_took, "nobody in the lanes takes an errand (free %s, took %s)" % [in_free, in_took])
	_drop(h)
	h.path = PackedVector3Array([h.global_position, h.global_position + Vector3(n.x, 0, n.y) * 0.1])
	h.path_i = 0
	var stand = Errand._aside(h)
	_say(stand == null or not Errand.lanes_at(h, stand), "a stand aside is never in the lanes (%s)" % [stand])
	# on a crossing of their way
	var k2: Node3D = await _someone(Vector3(here.x, 0, here.y), 81202, Vector3(over.x, 0, over.y))
	var was_free: bool = Errand.free_for(k2)
	k2.one_way = true
	k2.crossings = PackedInt32Array([0])
	k2.path_i = 1
	k2._back_to = null
	var crossing_free: bool = Errand.free_for(k2)
	_say(was_free and k2.on_crossing() and not crossing_free, "one on a crossing of their way takes no errand (free before %s, on the crossing %s)" % [was_free, crossing_free])
	k2.one_way = false


func keeper_forget(keys: Array) -> void:
	for key in keys:
		main.hours_keeper.doors.erase(key)


func _lanes(city, at: Vector2) -> bool:
	return city.in_lanes(Vector3(at.x, city.height(at.x, at.y), at.y))


func _on3(at: Vector2) -> Vector3:
	return Vector3(at.x, FLOOR, at.y)


## A door record of `trade` at `at` on the floor (no walls: it is only to be picked or not).
func _door_at(key: String, trade: String, at: Vector2) -> Dictionary:
	var door_at := Vector3(at.x, FLOOR + 1.1, at.y)
	var holder := Node3D.new()
	main.hours_keeper.add_child(holder)
	holder.global_position = door_at + Vector3(0, 0, 3.0)      # (its shutter out of the way: nobody walks to it)
	var box := DoorBox.make(holder, Vector3(1.6, 2.2, 0.3), StandardMaterial3D.new(), "Shutter")
	var d := {"key": key + ":0", "cell": Vector2i(0, 0), "building": key, "trade": trade, "rect": Rect2(at.x - 3.0, at.y - 3.0, 6.0, 6.0),
		"floor": FLOOR, "top": FLOOR + 3.0, "box": box, "sign": null, "at": at, "door_at": door_at, "lit": null}
	main.hours_keeper.doors[key + ":0"] = d
	return d


func _drop(p: Node3D) -> void:
	if not p.errand.is_empty():
		Errand._end(p, "dropped")


## A door record on the floor, as core/hours_keeper.gd _make writes one: a box of four walls with a
## doorway on the south side.
func _place(key: String, trade: String, mid: Vector2, x: float) -> Dictionary:
	var keeper: Node = main.hours_keeper
	var half := 4.0
	var south := mid.y - half
	_wall(_on(Vector3(mid.x - 2.4, 0, south), 1.5), Vector3(3.2, 3, 0.3))
	_wall(_on(Vector3(mid.x + 2.4, 0, south), 1.5), Vector3(3.2, 3, 0.3))
	_wall(_on(Vector3(mid.x, 0, mid.y + half), 1.5), Vector3(8, 3, 0.3))
	_wall(_on(Vector3(mid.x - half, 0, mid.y), 1.5), Vector3(0.3, 3, 8))
	_wall(_on(Vector3(mid.x + half, 0, mid.y), 1.5), Vector3(0.3, 3, 8))
	var holder := Node3D.new()
	keeper.add_child(holder)
	var door_at := Vector3(x, FLOOR + 1.1, south)
	holder.global_position = door_at
	var box := DoorBox.make(holder, Vector3(1.6, 2.2, 0.3), StandardMaterial3D.new(), "Shutter")
	var d := {"key": key + ":0", "cell": Vector2i(0, 0), "building": key, "trade": trade, "rect": Rect2(mid.x - half, mid.y - half, 2 * half, 2 * half),
		"floor": FLOOR, "top": FLOOR + 3.0, "box": box, "sign": null, "at": Vector2(door_at.x, door_at.z), "door_at": door_at, "lit": null}
	keeper.doors[key + ":0"] = d
	return d


func _floor_of(d: Dictionary) -> Vector3:
	return Vector3(d["door_at"].x, FLOOR, d["door_at"].z)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


## The guest's half: its own floor where the host's is; every person it is sent, watched for the shared
## poses "carry" and "lean".
func _guest() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	me = main.local_player()
	if me == null:
		get_tree().quit()
		return
	_stage()
	var carry := false
	var lean := false
	var t := 0.0
	while t < 150.0 and not (carry and lean):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for p in get_tree().get_nodes_in_group("npcs"):
			if p.global_position.y > FLOOR - 5.0:
				carry = carry or str(p.pose) == "carry"
				lean = lean or str(p.pose) == "lean"
	print("ERRANDS guest %s: somebody seen carrying shopping: %s, leaning: %s" % ["ok" if carry and lean else "FAIL", carry, lean])
	print("ERRANDS guest: %s" % ("PASS" if carry and lean else "FAIL"))
	await _wait(20.0)
	get_tree().quit()


func _stage() -> void:
	_wall(Vector3(0, FLOOR - 0.5, 0), Vector3(300, 1, 300))


func _wall(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


## A walker with a way of two points (they walk it back and forth), set to think of no errand of their own.
func _someone(at: Vector3, pick: int, to = null) -> Node3D:
	var where := _on(at, 0.95)
	var other: Vector3 = _on(to, 0.95) if to != null else where + Vector3(-6, 0, 0)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where, other], "transient": true, "pick": pick, "nerve": 0.5, "fighter": false}
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	who._err_next = 99999.0
	if who.health > 1.0:
		who.health = 1000.0
	spawned.append(who)
	return who


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("ERRANDS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
