extends Node
## Two copies on base:region. The guest uses the counter and the real grab RPCs.
## The host checks the till, reserve, purses, ledger and a JSON save in memory.

const Economy := preload("res://core/economy.gd")
const WorldSave := preload("res://core/world_save.gd")
const Player := preload("res://core/player.gd")
const Prop := preload("res://core/prop.gd")
const BAKERY := "-4,-8:2:0"
const LONG_SHOP := "-4,-10:9:0"
const LONG_PLACE := "-4,-10:9"
const LONG_HELD := "bread:" + LONG_PLACE
const LONG_PAY := 28
const SHOP := "-4,-8:9:0"
const PLACE := "-4,-8:9"
const TILL := "till:" + PLACE
const HELD := "bread:" + PLACE
const STAGE := "bread_check"
const JOIN_SECONDS := 200
const STEP_SECONDS := 30
# Clear the parked cars before turning north. The last stop is just outside
# the shop. Both copies wait for the host's crate to catch up at each turn.
const STOPS := [
	Vector2(-397, -810), Vector2(-397, -850), Vector2(-450, -850),
	Vector2(-450, -900), Vector2(-450, -950), Vector2(-397, -950),
	Vector2(-397, -1010), Vector2(-384, -1010),
]

var main: Node
var bread: Node
var talk: Node
var e: Economy
var me: Player
var failed := 0
var told: Array = []
var total := 0
var picture := "--bakers-picture" in OS.get_cmdline_user_args()
var guest_side := false
var guest_ready := 0


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--join="):
			guest_side = true
	bread = Hooks.get_node_or_null("base_bakers")
	talk = Hooks.get_node_or_null("base_talk")
	Hooks.on("player_told", func(info: Dictionary): told.append(info["text"]))
	if not await _until("local player", func(): return main.in_game and main.local_player() != null, guest_side):
		_end()
		return
	me = main.local_player()
	if not _check(bread != null and talk != null and main.map_id == "base:region", "scripts and region"):
		_end()
		return
	if picture:
		if _check(not guest_side and me.cam != null, "picture mode needs a host with a window"):
			await _pictures()
	elif guest_side:
		await _guest()
	else:
		await _host()
	_end()


func _until(what: String, test: Callable, joining: bool = false) -> bool:
	var seconds := JOIN_SECONDS if joining else STEP_SECONDS
	var limit := Time.get_ticks_msec() + seconds * 1000
	print("BAKERS_RUN waiting for %s (%d seconds)" % [what, seconds])
	while not test.call():
		if Time.get_ticks_msec() >= limit:
			return _check(false, "timed out after %d seconds waiting for %s" % [seconds, what])
		if not joining and not Net.link_up():
			return _check(false, "lost the link waiting for " + what)
		await get_tree().physics_frame
	return true


func _check(ok: bool, what: String) -> bool:
	print("BAKERS_RUN %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
	return ok


func _end() -> void:
	var side := " guest" if guest_side else ""
	print("BAKERS_RUN%s: %s" % [side, "PASS" if failed == 0 else "FAIL"])
	get_tree().quit(0 if failed == 0 else 1)


func _door(key: String) -> Dictionary:
	return main.hours_keeper.doors.get(key, {})


func _keeper() -> Node3D:
	return main.hours_keeper.keepers.get("-4,-8:2")


func _face(n: Node3D) -> void:
	var to := n.global_position - me.global_position
	me.rotation.y = atan2(-to.x, -to.z)


func _ask(n: Node3D = null) -> bool:
	if n == null:
		n = _keeper()
	if not is_instance_valid(n):
		return _check(false, "keeper missing")
	_face(n)
	var offer: Dictionary = main.offers.press(me, "use")
	return _check(offer.get("thing") == n and offer.get("verb") == "talk", "Use at the counter")


func _balance(store: String) -> int:
	return e.balance(store)


func _total(label: String) -> void:
	_check(e.sum_kept() == total, label + " all stores and town")


func _counter(hour: int) -> bool:
	e = main.economy
	for id in ["base:traffic", "base:pedestrians", "base:day_length"]:
		Rules.set_value(id, 0)
	Rules.set_value("base:town_hours", 1)
	Rules.set_value("base:money", 1)
	Rules.set_value("base:time_of_day", hour)
	total = e.sum_kept()
	var start := Vector3(-382, 0, -810)
	start.y = main.city.surface(start.x, start.z) + 1.0
	me.teleport.rpc_id(1, start)
	if not await _until("bakery, baker and nearby shop", func():
		return is_instance_valid(_keeper()) and main.city.is_live(Vector2i(-4, -8)) and not _door(SHOP).is_empty()):
		return false
	var n: Node3D = _keeper()
	var entry := _entry(BAKERY)
	me.teleport.rpc_id(1, entry + Vector3(2.2, 0, -0.6))
	if not await _until("host at the counter", func(): return is_instance_valid(n) and me.global_position.distance_to(n.global_position) < 2.5):
		return false
	return _check(n.get("carries") == "" and n.global_position.distance_to(bread.post(_door(BAKERY))) < 1.0, "unarmed baker at the counter")


func _entry(key: String) -> Vector3:
	var door := _door(key)
	var at: Vector3 = door["door_at"]
	at.y = float(door["floor"]) + 1.0
	return at


@rpc("any_peer", "call_remote", "reliable")
func _ready_at_counter() -> void:
	if multiplayer.is_server():
		guest_ready = Net.sender()


func _host() -> void:
	_check_damaged_save()
	if not await _counter(5):
		return
	var n: Node3D = _keeper()
	if not _ask():
		return
	_check(bread.run.is_empty() and talk.sent[1]["why"] == "closed" and _door(SHOP)["closed"]
		and talk.sent[1]["text"] == bread._word("closed"), "5 AM, baker at work, both shops shut, try at eight")
	talk._close()
	Rules.set_value("base:time_of_day", 9)
	if not await _until("shop open at nine", func(): return not _door(SHOP).get("closed", true)):
		return
	if not await _until("guest to join", func(): return main.players.get_child_count() == 2, true):
		return
	var guest: Player = main.players.get_children().filter(func(p): return p != me)[0]
	var peer := int(guest.get("peer_id"))
	var key := "peer %d" % peer
	var purse := "purse:" + key
	var before: int = e.purse(key)
	var own: int = e.purse("peer 1")
	var cash: int = e.holds("shop", LONG_PLACE, 9.0)
	var short_cash: int = e.holds("shop", PLACE, 9.0)
	guest.teleport.rpc_id(peer, _entry(BAKERY) + Vector3(2.2, 0, 0.6))
	if not await _until("guest to reach the counter", func():
		return is_instance_valid(guest) and guest.global_position.distance_to(n.global_position) < 2.5, true):
		return
	Net.share(STAGE, {"baker": str(n.name), "before": before})
	if not await _until("guest to finish loading the counter", func(): return guest_ready == peer, true):
		return
	if not await _until("guest to ask for bread", func(): return bread.run.get("peer") == peer):
		return
	var box: Prop = bread.crate
	if not _check(bread.run["door"] == LONG_SHOP and bread.run["pay"] == LONG_PAY and _balance(LONG_HELD) == 0
		and str(bread.run["text"]).contains("north"), "long run first, $28 before pickup"):
		return
	_check(bread._price(1000.0) == 28 and bread._price(1.0) == 5, "distance and floor")
	if not _ask():
		return
	_check(talk.sent[1]["why"] == "ahead" and bread.crate == box, "second player turned down")
	Net.share(STAGE, {"pickup": true})
	if not await _until("guest to pick up the crate", func(): return bread.run.get("picked", false) and is_instance_valid(box) and box.holder == peer):
		return
	_check(_balance(LONG_HELD) == LONG_PAY and e.holds("shop", LONG_PLACE, 9.0) == cash - LONG_PAY
		and e.holds("shop", PLACE, 9.0) == short_cash and _balance(purse) == before, "only the far shop set aside $28")
	_total("pickup")
	_check_save(cash, purse, before, peer)
	Net.share(STAGE, {"leg": 0})
	for i in STOPS.size():
		var stop: Vector2 = STOPS[i]
		if not await _until("crate at street stop %d %s" % [i + 1, stop], func():
			return is_instance_valid(box) and Vector2(box.global_position.x, box.global_position.z).distance_to(stop) < 1.0):
			return
		Net.share(STAGE, {"leg": i + 1})
	if not await _until("far shop to load and open", func(): return _far_open()):
		return
	_check_door()
	Net.share(STAGE, {"leg": STOPS.size(), "deliver": true})
	if not await _until("guest to set the crate down at the far shop", func(): return bread.run.is_empty()):
		return
	await get_tree().create_timer(0.6).timeout
	var paid: Array = e.ledger.filter(func(row): return row[3] == "bread: delivered")
	_check(paid.size() == 1 and paid[0] == [LONG_HELD, purse, LONG_PAY, "bread: delivered"], "one payment from the reserve")
	_check(_balance(purse) == before + LONG_PAY and _balance("purse:peer 1") == own and _balance(LONG_HELD) == 0, "guest alone paid")
	_check(bread.bell.global_position.is_equal_approx(_door(LONG_SHOP)["door_at"]), "host bell at the shop door")
	_total("delivery")
	Net.share(STAGE, {"done": true})
	if not await _until("guest to leave", func(): return not multiplayer.get_peers().has(peer)):
		return
	talk._close()
	await _other_runs()


func _check_damaged_save() -> void:
	# Use a separate reader so a bad sample can't change the live world.
	var reader: Node = bread.get_script().new()
	reader.fault = bread.fault
	var save := WorldSave.new()
	save.main = main
	save.data = {"clock": [], "money": false, "bread_shifts": ["bad"]}
	reader._opened({"save": save})
	_check(reader.last_day == 0 and not reader.loaded_refund and reader.dead_shifts.is_empty()
		and save.saving.is_connected(reader._save), "bad clock and money use defaults and still save")
	save.data = {"clock": {"day": "bad"}, "money": {"stores": {"bread:bad": []}},
		"bread_shifts": {"good": 2.0, "bad": {}, "negative": -1, "fraction": 1.5}}
	reader._opened({"save": save})
	var clean := {}
	save.saving.emit(clean)
	_check(reader.last_day == 0 and not reader.loaded_refund and clean.get("bread_shifts") == {"good": 2},
		"bad fields skipped and good shift kept")
	save.free()
	reader.free()


func _check_save(cash: int, purse: String, before: int, peer: int) -> void:
	var saved: Dictionary = main.world_save.data.duplicate(true)
	main.world_save.saving.emit(saved)
	var read: Dictionary = JSON.parse_string(JSON.stringify(saved))
	_check(WorldSave.check(read) == "" and read.has("bread_shifts") and "bread_shifts" in WorldSave.FIELDS["top"], "valid world file with bread shifts")
	var order: Dictionary = read.get("bread_run", {})
	var remaining: int = int(order.get("expires", 0)) - bread._now_ms()
	_check(order.get("owner") == main.world_save.keys.get(peer) and order.get("door") == LONG_SHOP
		and remaining > 0 and remaining <= int(bread.data["run_seconds"]) * 1000
		and main.world_save.unknown_parts(read).is_empty(), "driver and deadline saved with the crate")
	var restored := Economy.new()
	_check(int(read["money"]["stores"].get(LONG_HELD, 0)) == LONG_PAY and restored.keep_from(read["money"]), "saved with the crate out")
	_check(restored.balance(LONG_HELD) == 0 and restored.holds("shop", LONG_PLACE, 9.0) == cash
		and restored.balance(purse) == before and restored.sum_kept() == total, "load refunds the drawer once")


func _check_reload() -> void:
	# Leave two minutes before saving. Read the JSON into a separate reader
	# and economy so the live run can still test the normal timeout.
	var live: int = bread.run["until"]
	bread.run["until"] = Time.get_ticks_msec() + 120000
	var saved: Dictionary = main.world_save.data.duplicate(true)
	main.world_save.saving.emit(saved)
	bread.run["until"] = live
	var save := WorldSave.new()
	save.main = main
	save.data = JSON.parse_string(JSON.stringify(saved))
	var reader: Node = bread.get_script().new()
	reader.data = bread.data
	reader.routes = bread.routes
	reader._opened({"save": save})
	var restored := Economy.new()
	if not _check(restored.keep_from(save.data["money"]) and not reader.pending.is_empty()
		and not reader.loaded_refund, "picked run read back with its reserve"):
		reader.free()
		save.free()
		return
	main.economy = restored
	reader._resume()
	var left: int = int(reader.run.get("until", 0)) - Time.get_ticks_msec()
	_check(left > 119000 and left <= 120000 and reader.run.get("peer") == 1
		and restored.balance(HELD) == 3 and restored.holds("shop", PLACE, 9.0) == 0,
		"reload keeps two minutes and one reserve")
	if not reader.run.is_empty():
		reader.run["until"] = Time.get_ticks_msec() - 1
		reader._check()
	if is_instance_valid(reader.crate):
		reader.crate.queue_free()
	_check(reader.run.is_empty() and restored.balance(HELD) == 0 and restored.holds("shop", PLACE, 9.0) == 3
		and restored.sum_kept() == total, "loaded run expires and refunds once")
	main.economy = e
	bread._publish()
	reader.free()
	save.free()


func _far_open() -> bool:
	return main.city.is_loaded(Vector2i(-4, -10)) and not _door(LONG_SHOP).get("closed", true)


func _check_door() -> void:
	var d := _door(LONG_SHOP)
	var at: Vector3 = d["door_at"]
	var ray := PhysicsRayQueryParameters3D.create(at - Vector3.RIGHT, at + Vector3.RIGHT)
	var clear := me.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	_check(d["trade"] == "shop" and d["building"] == "shop_s4" and not d["box"]["shut"] and clear
		and Vector2(at.x, at.z).distance_to(Vector2(-382, -1010)) < 0.5, "open passage at the far shop")


func _take(pay: int, door: String = SHOP) -> bool:
	talk._close()
	if not _ask() or not _check(bread.run.get("door") == door and bread.run.get("pay") == pay, "quote %d at %s" % [pay, door]):
		return false
	var box: Prop = bread.crate
	var held := "bread:" + str(bread.run["place"])
	box.pick_up()
	return _check(bread.run.get("picked", false) and box.holder == 1 and _balance(held) == pay, "host picked up and set aside")


func _other_runs() -> void:
	var far_cash: int = e.holds("shop", LONG_PLACE, 9.0)
	if not _check(e.reserve_till("shop", LONG_PLACE, 9.0, "cash:test", far_cash - 27), "far shop one dollar short"):
		return
	var own := _balance("purse:peer 1")
	if not _take(5):
		return
	# The host starts to one side of the guest. Return to the middle of
	# the counter so the baker is in reach even after we settle on the floor.
	var back := _entry(BAKERY) + Vector3.RIGHT * 2.2
	var nearby := _entry(SHOP) - Vector3.UP * 0.4
	me.global_position = nearby + Vector3.LEFT * 1.5
	bread.crate.global_position = nearby
	bread.crate.linear_velocity = Vector3.ZERO
	bread.crate.let_go(false)
	bread._check()
	me.global_position = back
	_check(_balance(HELD) == 0 and _balance("purse:peer 1") == own + 5
		and e.holds("shop", LONG_PLACE, 9.0) == 27, "short run paid $5, far till untouched")
	var cash: int = e.holds("shop", PLACE, 9.0)
	# Draw down the real till through the mover, including its hourly money.
	if not _check(e.reserve_till("shop", PLACE, 9.0, "cash:near", cash - 3), "three dollars left"):
		return
	if not _take(3):
		return
	var box: Prop = bread.crate
	var deadline: int = bread.run["until"]
	var duration: int = int(bread.data["run_seconds"]) * 1000
	_check(deadline > Time.get_ticks_msec() + duration - 1000 and deadline <= Time.get_ticks_msec() + duration,
		"full time from pickup")
	var late_before := told.count(bread._word("late"))
	bread.run["until"] = Time.get_ticks_msec() - 1
	bread._check()
	_check(bread.run.is_empty() and box.is_queued_for_deletion() and _balance(HELD) == 0
		and e.holds("shop", PLACE, 9.0) == 3 and _balance("purse:peer 1") == own + 5
		and told.count(bread._word("late")) == late_before + 1, "late crate cleared, shop refunded and driver told once")
	if not _take(3):
		return
	_check_reload()
	box = bread.crate
	box.hurt(1000.0, 1, {})
	_check(bread.run.is_empty() and _balance(HELD) == 0 and e.holds("shop", PLACE, 9.0) == 3, "broken crate refunded")
	if not _take(3):
		return
	bread._stop({"id": 1})
	_check(bread.run.is_empty() and _balance(HELD) == 0 and e.holds("shop", PLACE, 9.0) == 3, "interrupted run refunded")
	if not _take(3):
		return
	Rules.set_value("base:time_of_day", 18)
	_check(bread.run.is_empty() and _balance(HELD) == 0 and e.holds("shop", PLACE, 9.0) == 3, "shut on the way")
	Rules.set_value("base:time_of_day", 9)
	if not await _until("baker back at nine", func(): return is_instance_valid(_keeper()) and not _door(SHOP).get("closed", true)):
		return
	if not _take(3):
		return
	Rules.set_value("base:money", 0)
	_check(bread.run.is_empty() and _balance(HELD) == 0 and e.holds("shop", PLACE, 9.0) == 3, "switched off")
	if not _take(0, LONG_SHOP):
		return
	_check(str(bread.run["text"]).contains("thanks"), "free offer")
	bread.crate.queue_free()
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check(bread.run.is_empty(), "lost crate cleared")
	if not _take(0, LONG_SHOP):
		return
	box = bread.crate
	var approach := Vector3(-387, 0, -1010)
	approach.y = main.city.surface(approach.x, approach.z) + 1.0
	me.global_position = approach
	box.global_position = approach + Vector3.UP
	box.carry(box.global_position)
	if not await _until("far shop for the free run", func(): return _far_open()):
		return
	var target := _entry(LONG_SHOP) - Vector3.UP * 0.4
	me.global_position = target + Vector3.LEFT * 1.5
	box.global_position = target
	box.linear_velocity = Vector3.ZERO
	bread._check()
	_check(not bread.run.is_empty(), "still held at door")
	box.let_go(false)
	bread._check()
	_check(bread.run.is_empty() and told.count(bread._word("thanks")) == 1, "free delivery thanks")
	me.teleport.rpc_id(1, back)
	if not await _until("return to the bakery", func():
		return (is_instance_valid(_keeper()) and not _door(SHOP).get("closed", true)
			and main.city.is_live(Vector2i(-4, -8)) and me.global_position.distance_to(_keeper().global_position) < 2.5)):
		print("BAKERS_RUN return player ", me.global_position, " live ", main.city.is_live(Vector2i(-4, -8)),
			" shop closed ", _door(SHOP).get("closed", "missing"), " baker ",
			_keeper().global_position if is_instance_valid(_keeper()) else "missing")
		return
	Rules.set_value("base:money", 1)
	e.move(TILL, "cash:near", 3, "test empty")
	talk._close()
	_ask()
	_check(bread.run.is_empty() and talk.sent[1]["why"] == "empty", "empty drawer skipped")
	talk._close()
	Rules.set_value("base:time_of_day", 7)
	_ask()
	_check(bread.run.is_empty() and talk.sent[1]["why"] == "closed", "closed shop skipped")
	_total("all refusals and refunds")


func _guest() -> void:
	if not await _until("host setup, bakery and nearby shop", func():
		return (Net.shared.has(STAGE) and main.city.is_loaded(Vector2i(-4, -8))
			and not _door(BAKERY).is_empty() and not _door(SHOP).get("closed", true)), true):
		return
	var setup: Dictionary = Net.shared[STAGE]
	if not await _until("guest copy of the baker", func(): return Net.child_named(main.entities, setup["baker"]) != null, true):
		return
	var n: Node3D = Net.child_named(main.entities, setup["baker"])
	if not _check(n != null and n.is_in_group("npcs"), "same baker"):
		return
	if not await _until("guest at the counter", func():
		return is_instance_valid(n) and me.global_position.distance_to(n.global_position) < 2.5, true):
		return
	_ready_at_counter.rpc_id(1)
	if not _ask(n):
		return
	if not await _until("guest quote and shared order", func(): return not talk.open.is_empty() and not Net.shared.get("bread_run", {}).is_empty()):
		return
	var order: Dictionary = Net.shared["bread_run"]
	if not _check(order["peer"] == multiplayer.get_unique_id() and order["text"] == talk.open["text"]
		and order["door"] == LONG_SHOP and order["pay"] == LONG_PAY and str(order["text"]).contains("north"), "same $28 quote and directions"):
		return
	talk._close()
	if not _ask(n):
		return
	if not await _until("repeat quote, crate and host refusal", func():
		return (not talk.open.is_empty() and Net.child_named(main.entities, order["crate"]) != null
			and Net.shared[STAGE].get("pickup", false))):
		return
	_check(talk.open["text"] == order["text"] and Net.shared["bread_run"]["crate"] == order["crate"], "repeat kept the same crate")
	talk._close()
	var box := Net.child_named(main.entities, order["crate"]) as Prop
	if not _check(box != null and box.def_id == "base:crate", "real loose crate"):
		return
	box.pick_up()
	if not await _until("guest holding the reserved crate", func():
		return Net.shared[STAGE].has("leg") and is_instance_valid(box) and box.holder == multiplayer.get_unique_id()):
		return
	if not await _carry(box):
		return
	var id := str(multiplayer.get_unique_id())
	var before := int(setup["before"])
	var expected := before + LONG_PAY
	var receipt: String = bread._word("paid", {"pay": "$28"})
	var crate_ref: WeakRef = weakref(box)
	if not await _until("delivery, receipt and guest purse", func():
		var mine: Array = Net.shared.get("purses", {}).get(id, [])
		return (Net.shared[STAGE].get("done", false) and Net.shared.get("bread_run", {}).is_empty()
			and crate_ref.get_ref() == null and (told.has(bread._word("lost"))
			or (mine.size() == 2 and mine[0] != before and told.has(receipt))))):
		return
	var mine: Array = Net.shared.get("purses", {}).get(id, [])
	_check(mine.size() == 2 and mine[0] == expected and told.count(receipt) == 1 and bread.bell.stream != null
		and bread.bell.global_position.is_equal_approx(_door(LONG_SHOP)["door_at"]),
		"one $28 receipt, purse and bell at the door, crate gone")


func _carry(box: Prop) -> bool:
	# The check steers the guest body and sends real grab moves. Keep the
	# crate above the sidewalk and go through the middle of the bakery door.
	var exit_point := _entry(BAKERY) + Vector3.LEFT * 1.5
	exit_point.y += 0.35
	me.global_position = exit_point + Vector3.LEFT * 1.4
	box.carry(exit_point)
	if not await _until("crate through the bakery door", func():
		return is_instance_valid(box) and box.global_position.distance_to(exit_point) < 0.35):
		return false
	var start := exit_point
	for i in STOPS.size():
		var stop: Vector2 = STOPS[i]
		var origin := Vector2(start.x, start.z)
		var steps := ceili(origin.distance_to(stop) / 0.22)
		var step := 0
		var limit := Time.get_ticks_msec() + STEP_SECONDS * 1000
		while int(Net.shared[STAGE].get("leg", -1)) <= i:
			if not is_instance_valid(box) or not Net.link_up():
				return _check(false, "lost crate or link on street leg %d" % (i + 1))
			if Time.get_ticks_msec() >= limit:
				return _check(false, "timed out after %d seconds waiting for street leg %d at %s" % [STEP_SECONDS, i + 1, stop])
			step = mini(step + 1, steps)
			var point := origin.lerp(stop, float(step) / steps)
			var ground: float = main.city.surface(point.x, point.y)
			var at := Vector3(point.x, ground + 1.2, point.y)
			if i == 0:
				at.y = maxf(at.y, start.y - float(step) * 0.04)
			me.global_position = at + Vector3(-1.4, -0.9, 0)
			box.carry(at)
			await get_tree().physics_frame
		start = Vector3(stop.x, 0, stop.y)
	if not await _until("open far shop on both copies", func(): return _far_open() and Net.shared[STAGE].get("deliver", false)):
		return false
	_check_door()
	var dest := _entry(LONG_SHOP) - Vector3.UP * 0.4
	# Keep sending the grab target while the host catches up. The player
	# follows the crate from behind instead of jumping into its path.
	if not await _until("crate at the far door in hand", func():
		if not is_instance_valid(box):
			return false
		var at := box.global_position
		me.global_position = Vector3(at.x - 1.5, dest.y, dest.z)
		box.carry(dest)
		return at.distance_to(dest) < 0.3):
		if is_instance_valid(box):
			print("BAKERS_RUN crate ", box.global_position, " target ", dest, " holder ", box.holder,
				" host copy ", box.get_node("NetBody").seen_pos)
		return false
	box.let_go(false)
	return true


func _pictures() -> void:
	if not await _counter(9):
		return
	me.idle_cam.touched()
	me.idle_cam.set_process(false)
	me.first_person = true
	me.pitch = -0.12
	me._update_camera()
	if not _ask():
		return
	talk._close()
	var box: Prop = bread.crate
	if not _check(is_instance_valid(box), "crate on counter"):
		return
	await get_tree().create_timer(0.45).timeout
	if not await _until("crate to settle on the counter", func():
		return is_instance_valid(box) and box.linear_velocity.length() < 0.1 and box.global_position.y > float(_door(BAKERY)["floor"]) + 1.5):
		return
	if not await _picture("baker_counter"):
		return
	me.held = box
	box.pick_up()
	if not _check(box.holder == 1 and bread.run.get("picked", false), "holding bread"):
		return
	# The player normally hides the fists while carrying. Pose the existing
	# first-person hands at the lower corners for this picture.
	me._make_hands({"rest": [0.46, -0.35, -0.84], "arm": [0.09, 0.09, 0.55]})
	me._hands_rest = true
	me.hold_dist = 1.35
	me.pitch = -0.48
	me.rotation.y = PI * 0.5
	me._update_camera()
	me.global_position = _entry(BAKERY) + Vector3.LEFT * 2.0
	if not await _until("held crate outside the door", func():
		return (is_instance_valid(box) and box.holder == 1 and box.global_position.x < float(_door(BAKERY)["at"].x) - 2.5
			and box.global_position.distance_to(box.grab_target) < 0.12 and me.is_on_floor()
			and me._hands_view.visible)):
		return
	await _picture("baker_crate")


func _picture(name_part: String) -> bool:
	var folder := "res://.test/tmp"
	var path := folder.path_join(name_part + ".png")
	if not _check(DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder)) == OK, "picture folder"):
		return false
	for layer in main.find_children("*", "CanvasLayer", true, false):
		layer.hide()
	main.hud.hide()
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	return _check(image != null and not image.is_empty() and image.save_png(path) == OK, path)
