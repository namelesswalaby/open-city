extends Node
## The host offers a particular crate. Only a successful grab of that crate
## draws the money. The shared copy is for display, never an order to pay.

const HoursKeeper := preload("res://core/hours_keeper.gd")
const Prop := preload("res://core/prop.gd")
const Npc := preload("res://core/npc.gd")
const Vehicle := preload("res://core/vehicle.gd")
const SHARED := "bread_run"
const METERS_PER_FOOT := 0.3048

var main: Node
var data: Dictionary
var routes: Array = []
var run: Dictionary = {}
var crate: Prop
var baker: Npc
var dead_shifts: Dictionary = {}
var wait_until: Dictionary = {}
var last_day := -1
var loaded_refund := false
var pending: Dictionary = {}
var fault := ""
var bell: AudioStreamPlayer3D


func _ready() -> void:
	data = Mods.data("economy").get("base:bread", {})
	if data.is_empty():
		return
	for file: Dictionary in Mods.data("economy").values():
		if not file.get("routes") is Array:
			continue
		for route in file["routes"]:
			if route is Dictionary and _endpoint(route.get("from")) and _endpoint(route.get("to")) and route.get("directions") is String:
				routes.append(route)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bakers-break=") and "--bakers-run" in OS.get_cmdline_user_args():
			fault = arg.get_slice("=", 1)
	bell = AudioStreamPlayer3D.new()
	bell.unit_size = 3.0
	bell.max_distance = 20.0
	bell.bus = "Ambience"
	bell.stream = Mods.sound(Mods.dir_of("base").path_join(str(data["sound"])))
	add_child(bell)
	Hooks.on("world_opened", _opened)
	Hooks.on("player_joined", _joined)
	for event in ["player_left", "player_busted", "player_killed"]:
		Hooks.on(event, _stop)
	Hooks.on("prop_grabbed", _picked)
	Hooks.on("prop_broken", _lost)
	Hooks.on("entity_removed", _lost)
	Hooks.on("explosion", _blast)
	Hooks.on("npc_hurt", _hurt)
	Hooks.on("npc_killed", _killed)
	Hooks.on("rule_changed", _rule)


func _opened(info: Dictionary) -> void:
	var save: Node = info["save"]
	main = save.main
	var saved: Dictionary = save.data
	dead_shifts.clear()
	loaded_refund = false
	last_day = 0
	var clock: Variant = saved.get("clock")
	if clock is Dictionary and _whole(clock.get("day")):
		last_day = int(clock["day"])
	var shifts: Variant = saved.get("bread_shifts")
	if shifts is Dictionary and fault != "shifts":
		for key in shifts:
			if key is String and not key.is_empty() and _whole(shifts[key]):
				dead_shifts[key] = int(shifts[key])
	var money: Variant = saved.get("money")
	if money is Dictionary and money.get("stores") is Dictionary:
		var stores: Dictionary = money["stores"]
		for key in stores:
			if key is String and key.begins_with("bread:") and _whole(stores[key]) and stores[key] > 0:
				loaded_refund = true
	# Register the mod's optional world field for the save compatibility check.
	if not save.fields["top"].has(SHARED):
		save.fields["top"].append(SHARED)
	pending = _read_run(saved)
	if not pending.is_empty():
		loaded_refund = false
	if not save.saving.is_connected(_save):
		save.saving.connect(_save)


# JSON reads whole numbers back as floats.
func _whole(value: Variant) -> bool:
	return (value is int or value is float) and value >= 0 and value < 9223372036854775808.0 and value == floorf(value)


func _now_ms() -> int:
	return int(Time.get_unix_time_from_system() * 1000.0)


func _read_run(saved: Dictionary) -> Dictionary:
	var order: Variant = saved.get(SHARED)
	if not order is Dictionary or not order.get("owner") is String or order["owner"].is_empty():
		return {}
	if not order.get("door") is String or not order.get("text") is String:
		return {}
	if order["owner"].length() != 64 or not order["owner"].is_valid_hex_number():
		return {}
	if not _whole(order.get("pay")) or not _whole(order.get("day")) or not _whole(order.get("expires")):
		return {}
	var pos: Variant = order.get("at")
	if not pos is Array or pos.size() != 3:
		return {}
	for value in pos:
		if not (value is float or value is int) or absf(value) > 20000 or not is_finite(value):
			return {}
	var pay := int(order["pay"])
	if pay > 0:
		var place := HoursKeeper.building_key(order["door"])
		var money: Variant = saved.get("money")
		if not money is Dictionary or not money.get("stores") is Dictionary:
			return {}
		if money["stores"].get("bread:" + place) != pay:
			return {}
	return order.duplicate(true)


func _save(saved: Dictionary) -> void:
	saved["bread_shifts"] = dead_shifts.duplicate()
	saved.erase(SHARED)
	if not pending.is_empty():
		saved[SHARED] = pending.duplicate(true)
	elif run.get("picked", false) and is_instance_valid(crate) and not crate.is_queued_for_deletion():
		var owner: String = main.world_save.keys.get(run["peer"], "")
		if not owner.is_empty():
			var at := crate.global_position
			saved[SHARED] = {"owner": owner, "door": run["door"], "text": run["text"],
				"pay": run["pay"], "day": run["day"], "at": [at.x, at.y, at.z],
				"expires": _now_ms() + int(run["until"]) - Time.get_ticks_msec()}


func _joined(info: Dictionary) -> void:
	if loaded_refund and int(info["id"]) == 1:
		loaded_refund = false
		_tell(1, "load")
		main.world_save.changed()


func _word(key: String, fill: Dictionary = {}) -> String:
	return str(data["words"][key]).format(fill)


func _tell(peer: int, key: String, fill: Dictionary = {}) -> void:
	if peer == 1 or multiplayer.get_peers().has(peer):
		main.tell.rpc_id(peer, _word(key, fill))


func _endpoint(end: Variant) -> bool:
	return end is Dictionary and end.get("cell") is Array and end["cell"].size() == 2 and end.get("building") is String


func _matches(d: Dictionary, end: Dictionary) -> bool:
	var cell: Array = end["cell"]
	return d["cell"] == Vector2i(int(cell[0]), int(cell[1])) and d["building"] == end["building"]


func _routes(d: Dictionary) -> Array:
	var found: Array = []
	for route: Dictionary in routes:
		if route.get("map") == main.map_id and _matches(d, route["from"]):
			found.append(route)
	return found


func serves(d: Dictionary) -> bool:
	return d["trade"] == "baker" and not _routes(d).is_empty()


func on_shift(key: String) -> bool:
	return not dead_shifts.has(key)


func _offset(d: Dictionary, pair: Array, height: float) -> Vector3:
	var door: Vector3 = d["door_at"]
	var center: Vector2 = d["rect"].get_center()
	var inward := Vector3(center.x - door.x, 0, center.y - door.z)
	# The opening can be well off center. Walk square to the wall.
	if absf(inward.x) > absf(inward.z):
		inward = Vector3(signf(inward.x), 0, 0)
	else:
		inward = Vector3(0, 0, signf(inward.z))
	door.y = float(d["floor"]) + height
	return door + inward * float(pair[0]) + inward.cross(Vector3.UP) * float(pair[1])


func post(d: Dictionary) -> Vector3:
	return _offset(d, data["post"], 0.95)


func staff(n: Npc, d: Dictionary) -> void:
	n.set_meta("baker", d["key"])
	n.sits = 0.0
	n._kind_reactions = n._kind_reactions.duplicate()
	n._kind_reactions["aimed_at"] = data["hands"]


func _open(d: Dictionary) -> bool:
	return not d.is_empty() and (not HoursKeeper.keeping() or main.hours_keeper.open_at(d["trade"], HoursKeeper.hour_now()))


func _at_work(n: Npc) -> String:
	if not is_instance_valid(n) or n.is_queued_for_deletion() or n.dead:
		return "gone"
	var key := str(n.get_meta("baker"))
	var d: Dictionary = main.hours_keeper.doors.get(key, {})
	if not _open(d) or not on_shift(HoursKeeper.building_key(key)):
		return "gone"
	var building := HoursKeeper.building_key(key)
	if main.hours_keeper.keepers.get(building) != n:
		return "gone"
	for p: Node3D in main.players.get_children():
		if n._aims_at_me(p, float(data["hands"]["within"]), true):
			wait_until[building] = Time.get_ticks_msec() + int(data["gun_seconds"]) * 1000
			return "gun"
	if Time.get_ticks_msec() < int(wait_until.get(building, 0)):
		return "wait"
	if n.downed or n.limp or n.scared > 0 or n.angry > 0 or n.knocked > 0 or n.hands_up > 0 or n.holder != 0 or n.sitting:
		return "hurt"
	if n.global_position.distance_to(post(d)) > float(data["post_tolerance_m"]):
		return "hurt"
	return ""


func _hurt(info: Dictionary) -> void:
	var n: Node = info["entity"]
	if n.has_meta("baker"):
		var key := HoursKeeper.building_key(str(n.get_meta("baker")))
		wait_until[key] = Time.get_ticks_msec() + int(data["gun_seconds"]) * 1000
		if n == baker and not run.is_empty() and not run["picked"]:
			_finish("hurt")


func _killed(info: Dictionary) -> void:
	var n: Node = info["entity"]
	if n.has_meta("baker"):
		var key := HoursKeeper.building_key(str(n.get_meta("baker")))
		dead_shifts[key] = int(Net.shared.get("day", 0))
		main.world_save.changed()


# A shop farther down the street may not have a live shutter yet.
# Quote from the same turned block and opening as the hours keeper.
func _shop(route: Dictionary) -> Dictionary:
	var end: Dictionary = route["to"]
	var cell: Array = end["cell"]
	var k := Vector2i(int(cell[0]), int(cell[1]))
	var square: Dictionary = main.city.cells.get(k, {})
	if square.is_empty():
		return {}
	var buildings: Array = square["block"].get("buildings", [])
	for i in buildings.size():
		var b: Dictionary = buildings[i]
		if b.get("id") != end["building"] or main.hours_keeper.trade_of(square["block_id"], b) != "shop":
			continue
		var p: Array = b["pos"]
		var size: float = main.city.cell_size
		var origin := Vector3(k.x * size + float(p[0]), float(p[1]), k.y * size + float(p[2]))
		var doors: Array = HoursKeeper.doors_of(b, origin)
		if doors.is_empty():
			return {}
		var door: Vector3 = doors[0]["at"]
		return {"trade": "shop", "key": "%d,%d:%d:0" % [k.x, k.y, i], "at": Vector2(door.x, door.z)}
	return {}


func _price(feet: float) -> int:
	return maxi(int(data["minimum"]), roundi(feet * float(data["dollars"]) / float(data["feet"])))


func reply(n: Npc, player: Node3D, peer: int, answer: Dictionary, why: String) -> void:
	var reason := _at_work(n)
	if reason == "" and (why != "" or player.get("dead") or player.get("in_car") or player.get("seat") != ""):
		reason = "hurt"
	var reach := float(data["reach_m"])
	if reason == "" and (player.global_position.distance_to(n.global_position) > reach or not main.guest_may(peer, n.global_position, reach, "bread", 3)):
		reason = "ahead"
	if reason == "" and (not pending.is_empty() or (not run.is_empty() and peer != run["peer"])):
		reason = "ahead"
	if reason == "" and run.is_empty():
		reason = _offer(n, peer)
	answer["name"] = _word("baker")
	answer["job"] = answer["name"]
	answer["declined"] = reason != ""
	answer["why"] = reason
	answer["line"] = "bread:" + (reason if reason != "" else "offer")
	answer["text"] = _word(reason) if reason != "" else run["text"]


func _offer(n: Npc, peer: int) -> String:
	var from: Dictionary = main.hours_keeper.doors[str(n.get_meta("baker"))]
	var e = main.economy
	var reason := "closed"
	for route: Dictionary in _routes(from):
		var d: Dictionary = _shop(route)
		if not _open(d):
			continue
		var a: Vector2 = from["at"]
		var b: Vector2 = d["at"]
		var feet := float(route.get("street_feet", a.distance_to(b) / METERS_PER_FOOT))
		if feet > float(data["range_feet"]):
			continue
		var place := HoursKeeper.building_key(d["key"])
		var pay := 0
		if e.on():
			var available: int = e.holds(d["trade"], place, HoursKeeper.hour_now())
			var price := int(route.get("dollars", _price(feet)))
			pay = mini(price, available)
			if pay <= 0 or (route.has("dollars") and pay < price):
				reason = "empty"
				continue
			if e.room("purse:peer %d" % peer) < pay:
				reason = "full"
				continue
		if Mods.defs.get(data["crate"], {}).get("kind") != "prop":
			return "gone"
		var at := _offset(from, data["pickup"], float(data["pickup_height_m"]))
		crate = main.spawn_entity({"id": data["crate"], "xform": Transform3D(Basis(), at), "transient": true}) as Prop
		if crate == null:
			return "gone"
		baker = n
		var fill: Dictionary = {"where": route["directions"], "pay": e.shown(pay),
			"seconds": int(data["run_seconds"])}
		run = {"peer": peer, "crate": str(crate.name), "door": d["key"], "place": place, "shop": d,
			"pay": pay, "picked": false, "text": _word("offer" if e.on() else "free", fill),
			"day": int(Net.shared.get("day", 0)), "until": Time.get_ticks_msec() + int(data["wait_seconds"]) * 1000}
		_publish()
		return ""
	return reason


func _publish() -> void:
	var shown := {}
	if not run.is_empty():
		for k in ["peer", "crate", "door", "pay", "picked", "text"]:
			shown[k] = run[k]
	Net.share(SHARED, shown)


func _picked(info: Dictionary) -> void:
	if run.is_empty() or info["entity"] != crate:
		return
	var peer := int(info["by"])
	if peer != run["peer"]:
		_tell(peer, "ahead")
		_finish("lost")
		return
	if run["picked"]:
		return
	var d: Dictionary = run["shop"]
	if not _open(d) or int(Net.shared.get("day", 0)) != run["day"]:
		_finish("shut")
		return
	var reason := _at_work(baker)
	if reason != "":
		_finish(reason)
		return
	var pay := int(run["pay"])
	if pay > 0 and fault != "reserve":
		if not main.economy.reserve_till(d["trade"], run["place"], HoursKeeper.hour_now(), "bread:" + run["place"], pay):
			_finish("empty")
			return
	run["picked"] = true
	run["until"] = Time.get_ticks_msec() + int(data["run_seconds"]) * 1000
	main.world_save.changed()
	_publish()


func _stop(info: Dictionary) -> void:
	if not run.is_empty() and info["id"] == run["peer"]:
		_finish("stopped")


func _lost(info: Dictionary) -> void:
	if not run.is_empty() and info["entity"] == crate:
		_finish("lost")


func _blast(info: Dictionary) -> void:
	if not run.is_empty() and is_instance_valid(crate):
		if crate.global_position.distance_to(info["at"]) <= float(info["radius"]):
			_finish("lost")


func _rule(info: Dictionary) -> void:
	if run.is_empty():
		return
	if info["id"] == "base:money":
		_finish("off" if not main.economy.on() else "stopped")
	elif info["id"] in ["base:time_of_day", "base:town_hours"]:
		if not _open(run["shop"]):
			_finish("shut")


func _finish(reason: String) -> void:
	if run.is_empty():
		return
	var order: Dictionary = run
	run = {}
	if reason != "paid" and order["picked"] and order["pay"] > 0:
		main.economy.return_bread("bread:" + order["place"])
	if is_instance_valid(crate):
		crate.queue_free()
	crate = null
	baker = null
	main.world_save.changed()
	_publish()
	if reason == "paid":
		var pay := int(order["pay"])
		_tell(order["peer"], "paid" if pay > 0 else "thanks", {"pay": main.economy.shown(pay)})
		var door: Dictionary = main.hours_keeper.doors[order["door"]]
		_chime.rpc(door["door_at"])
	else:
		_tell(order["peer"], reason)


@rpc("authority", "call_local", "reliable")
func _chime(at: Vector3) -> void:
	bell.global_position = at
	if bell.stream != null:
		bell.play()


func _pay() -> void:
	var peer := int(run["peer"])
	var price := int(run["pay"])
	if price > 0:
		var key := "peer %d" % peer
		var purse := "purse:" + key
		var held := "bread:" + str(run["place"])
		var e = main.economy
		e.purse(key)
		if e.room(purse) < price:
			_finish("full")
			return
		if e.balance(held) != price:
			_finish("lost")
			return
		if fault == "guest" and peer != 1:
			_finish("lost")
			return
		if e.move(held, purse, price, "bread: delivered") != price:
			_finish("lost")
			return
		if fault == "twice":
			e.move(e.TOWN, purse, price, "bread: delivered")
	_finish("paid")


func _in_vehicle(at: Vector3) -> bool:
	for car: Vehicle in get_tree().get_nodes_in_group("vehicles"):
		if car.is_queued_for_deletion() or car.global_position.distance_to(at) > car.body_size.length() + 2.0:
			continue
		var local: Vector3 = car.to_local(at)
		if car.fire == 1 and local.distance_to(Vector3(0, 0.25 + car.body_size.y, car.body_size.z * 0.28)) < float(data["fire_m"]):
			_finish("lost")
			return true
		if absf(local.x) <= car.body_size.x * 0.5 and absf(local.z) <= car.body_size.z * 0.5 and absf(local.y) < car.body_size.y + 1.5:
			return true
	return false


# Peer numbers change on reconnect. Only the same world record can collect
# the saved crate. Time away counts, even if the driver has yet to join.
func _resume() -> void:
	var order := pending
	var keys: Dictionary = main.world_save.keys
	var peer := int(keys.find_key(order["owner"])) if keys.values().has(order["owner"]) else 0
	var remaining := mini(int(order["expires"]) - _now_ms(), int(data["run_seconds"]) * 1000)
	var place := HoursKeeper.building_key(order["door"])
	var held := "bread:" + place
	var e = main.economy
	var pay := int(order["pay"])
	var reason := ""
	if remaining <= 0:
		reason = "late"
	elif int(order["day"]) != int(Net.shared.get("day", 0)):
		reason = "shut"
	elif pay > 0 and not e.on():
		reason = "off"
	elif peer == 0 or main.players.get_node_or_null(str(peer)) == null:
		return
	pending = {}
	main.world_save.changed()
	var shop := {}
	if reason == "":
		for route: Dictionary in routes:
			if route.get("map") == main.map_id:
				var d := _shop(route)
				if d.get("key") == order["door"]:
					shop = d
					break
		if not _open(shop):
			reason = "shut"
	# Older economy readers return the reserve on load. Draw it back only
	# if the reader returned it. A live reserve is already the shop's money.
	if reason == "" and pay > 0 and e.balance(held) == 0:
		if not e.reserve_till("shop", place, HoursKeeper.hour_now(), held, pay):
			reason = "empty"
	if reason == "" and e.balance(held) != pay:
		reason = "lost"
	if reason == "":
		var pos: Array = order["at"]
		var at := Vector3(pos[0], pos[1], pos[2])
		crate = main.spawn_entity({"id": data["crate"], "xform": Transform3D(Basis(), at), "transient": true}) as Prop
		if crate == null:
			reason = "lost"
	if reason != "":
		if e.balance(held) > 0:
			e.return_bread(held)
		if peer != 0:
			_tell(peer, reason)
		return
	run = {"peer": peer, "crate": str(crate.name), "door": order["door"], "place": place, "shop": shop,
		"pay": pay, "picked": true, "text": order["text"], "day": int(order["day"]),
		"until": Time.get_ticks_msec() + remaining}
	_publish()


func _check() -> void:
	var player: Node3D = main.players.get_node_or_null(str(run["peer"]))
	if player == null or player.is_queued_for_deletion() or player.get("dead"):
		_finish("stopped")
		return
	if not is_instance_valid(crate) or crate.is_queued_for_deletion() or not crate.global_position.is_finite():
		_finish("lost")
		return
	var at := crate.global_position
	if player.global_position.distance_to(at) > float(data["lost_m"]) or main.city.water_depth_at(at) > 1.0:
		_finish("lost")
		return
	var d: Dictionary = run["shop"]
	if not _open(d) or int(Net.shared.get("day", 0)) != run["day"]:
		_finish("shut")
		return
	if run["picked"] and fault != "late" and Time.get_ticks_msec() >= run["until"]:
		_finish("late")
		return
	var in_car := _in_vehicle(at)
	if run.is_empty():
		return
	if not run["picked"]:
		var reason := _at_work(baker)
		if reason != "":
			_finish(reason)
		elif Time.get_ticks_msec() >= run["until"]:
			_finish("gone")
		return
	if in_car or crate.holder != 0 or crate.linear_velocity.length() > float(data["settle_speed"]):
		return
	if crate.last_holder != run["peer"] or player.global_position.distance_to(at) > float(data["delivery_reach_m"]):
		return
	d = main.hours_keeper.doors.get(run["door"], {})
	if d.is_empty() or d.get("closed", true):
		return
	var floor_y := float(d["floor"])
	if at.y < floor_y or at.y > floor_y + float(data["floor_m"]):
		return
	var flat := Vector2(at.x, at.z)
	var room: Rect2 = d["rect"]
	var door: Vector2 = d["at"]
	if room.has_point(flat) or flat.distance_to(door) <= float(data["door_m"]):
		_pay()


func _shift() -> void:
	var hour := HoursKeeper.hour_now()
	var day := int(Net.shared.get("day", 0))
	if day != last_day:
		dead_shifts.clear()
	if HoursKeeper.keeping() and not main.hours_keeper.open_at("baker", hour):
		dead_shifts.clear()
	last_day = day
	for n in main.hours_keeper.keepers.values():
		if is_instance_valid(n) and n.has_meta("baker") and not n.dead:
			_at_work(n)


func _physics_process(_delta: float) -> void:
	if data.is_empty() or not Net.link_up():
		return
	if main == null:
		main = get_tree().current_scene
	if main == null or not main.in_game or main.hours_keeper == null:
		return
	if multiplayer.is_server():
		_shift()
		if not pending.is_empty():
			_resume()
		if not run.is_empty():
			_check()
	_signs()


func _signs() -> void:
	for d: Dictionary in main.hours_keeper.doors.values():
		var sign: MeshInstance3D = d["sign"]
		if not is_instance_valid(sign) or sign.has_node("BreadSign"):
			continue
		var word := ""
		for route: Dictionary in routes:
			if route.get("map") != main.map_id:
				continue
			if _matches(d, route["from"]):
				word = "bakery"
			elif _matches(d, route["to"]):
				word = "shop"
		if word == "":
			continue
		var label := Label3D.new()
		label.name = "BreadSign"
		label.text = _word(word)
		label.font_size = 32
		label.pixel_size = 0.007
		label.modulate = Color.BLACK
		label.outline_size = 0
		sign.add_child(label)
		var center: Vector2 = d["rect"].get_center()
		var door: Vector2 = d["at"]
		var outside := door - center
		if absf(outside.x) > absf(outside.y):
			label.rotation.y = signf(outside.x) * PI * 0.5
		elif outside.y < 0:
			label.rotation.y = PI
		label.position = label.basis.z * 0.05
	var shown: Dictionary = Net.shared.get(SHARED, {})
	if shown.is_empty():
		return
	var box := Net.child_named(main.entities, shown["crate"]) as Prop
	if box != null and not box.has_node("Bread") and "--bakers-picture" not in OS.get_cmdline_user_args():
		var mark := Label3D.new()
		mark.name = "Bread"
		mark.text = _word("bread") + "\n" + str(shown["text"])
		mark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		mark.font_size = 22
		mark.pixel_size = 0.003
		mark.position.y = 0.9
		box.add_child(mark)
