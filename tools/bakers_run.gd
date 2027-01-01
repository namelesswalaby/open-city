extends Node
## Two copies on base:region. The guest uses the counter and the real grab RPCs.
## The host checks the till, reserve, purses, ledger and a JSON save in memory.

const Economy := preload("res://core/economy.gd")
const WorldSave := preload("res://core/world_save.gd")
const Player := preload("res://core/player.gd")
const Prop := preload("res://core/prop.gd")
const BAKERY := "-4,-8:2:0"
const SHOP := "-4,-8:9:0"
const PLACE := "-4,-8:9"
const TILL := "till:" + PLACE
const HELD := "bread:" + PLACE
const STAGE := "bread_check"

var main: Node
var bread: Node
var talk: Node
var e: Economy
var me: Player
var failed := 0
var told: Array = []
var total := 0


func run(m: Node) -> void:
	main = m
	bread = Hooks.get_node_or_null("base_bakers")
	talk = Hooks.get_node_or_null("base_talk")
	Hooks.on("player_told", func(info: Dictionary): told.append(info["text"]))
	if not await _until(func(): return main.in_game and main.local_player() != null):
		_end()
		return
	me = main.local_player()
	if not _check(bread != null and talk != null and main.map_id == "base:region", "scripts and region"):
		_end()
		return
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()
	_end()


func _until(test: Callable, seconds: float = 30.0) -> bool:
	var limit := Time.get_ticks_msec() + int(seconds * 1000)
	while not test.call():
		if Time.get_ticks_msec() >= limit or not Net.link_up():
			return _check(false, "timed out")
		await get_tree().physics_frame
	return true


func _check(ok: bool, what: String) -> bool:
	print("BAKERS_RUN %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
	return ok


func _end() -> void:
	var side := "" if multiplayer.is_server() else " guest"
	print("BAKERS_RUN%s: %s" % [side, "PASS" if failed == 0 else "FAIL"])
	get_tree().quit(0 if failed == 0 else 1)


func _door(key: String) -> Dictionary:
	return main.hours_keeper.doors.get(key, {})


func _keeper() -> Node3D:
	return main.hours_keeper.keepers.get("-4,-8:2")


func _face(n: Node3D) -> void:
	var to := n.global_position - me.global_position
	me.rotation.y = atan2(-to.x, -to.z)


func _ask() -> bool:
	var n: Node3D = _keeper()
	if not is_instance_valid(n):
		return _check(false, "keeper missing")
	_face(n)
	var offer: Dictionary = main.offers.press(me, "use")
	return _check(offer.get("thing") == n and offer.get("verb") == "talk", "Use at the counter")


func _balance(store: String) -> int:
	return e.balance(store)


func _total(label: String) -> void:
	_check(e.sum_kept() == total, label + " all stores and town")


func _host() -> void:
	e = main.economy
	for id in ["base:traffic", "base:pedestrians", "base:day_length"]:
		Rules.set_value(id, 0)
	Rules.set_value("base:money", 1)
	Rules.set_value("base:time_of_day", 9)
	total = e.sum_kept()
	var start := Vector3(-382, 0, -810)
	start.y = main.city.surface(start.x, start.z) + 1.0
	me.teleport.rpc_id(1, start)
	if not await _until(func(): return is_instance_valid(_keeper()) and main.city.is_live(Vector2i(-4, -8)) and not _door(SHOP).is_empty()):
		return
	var n: Node3D = _keeper()
	_check(n.get("carries") == "" and n.global_position.distance_to(bread.post(_door(BAKERY))) < 1.0, "unarmed baker at the counter")
	if not await _until(func(): return main.players.get_child_count() == 2):
		return
	var guest: Player = main.players.get_children().filter(func(p): return p != me)[0]
	var peer := int(guest.get("peer_id"))
	var key := "peer %d" % peer
	var purse := "purse:" + key
	var before: int = e.purse(key)
	var own: int = e.purse("peer 1")
	var cash: int = e.holds("shop", PLACE, 9.0)
	var entry: Vector3 = _door(BAKERY)["door_at"]
	entry.y = float(_door(BAKERY)["floor"]) + 1.0
	me.teleport.rpc_id(1, entry + Vector3(2.7, 0, -1.0))
	guest.teleport.rpc_id(peer, entry + Vector3(2.7, 0, 0.7))
	Net.share(STAGE, {"baker": str(n.name), "before": before})
	if not await _until(func(): return bread.run.get("peer") == peer):
		return
	var box: Prop = bread.crate
	if not await _until(func(): return me.global_position.distance_to(n.global_position) < 2.5):
		return
	_check(bread.run["door"] == SHOP and bread.run["pay"] == 5 and _balance(HELD) == 0, "one $5 offer before pickup")
	_check(bread._price(1000.0) == 28 and bread._price(1.0) == 5, "distance and floor")
	if not _ask():
		return
	_check(talk.sent[1]["why"] == "ahead" and bread.crate == box, "second player turned down")
	if not await _until(func(): return bread.run.get("picked", false) and is_instance_valid(box) and box.holder == peer):
		return
	_check(_balance(HELD) == 5 and e.holds("shop", PLACE, 9.0) == cash - 5 and _balance(purse) == before, "shop set aside $5")
	_total("pickup")
	var saved: Dictionary = main.world_save.data.duplicate(true)
	main.world_save.saving.emit(saved)
	var read: Dictionary = JSON.parse_string(JSON.stringify(saved))
	_check(WorldSave.check(read) == "", "valid world file")
	var restored := Economy.new()
	_check(int(read["money"]["stores"].get(HELD, 0)) == 5 and restored.keep_from(read["money"]), "saved with the crate out")
	_check(restored.balance(HELD) == 0 and restored.holds("shop", PLACE, 9.0) == cash and restored.balance(purse) == before and restored.sum_kept() == total, "load refunds the drawer once")
	Net.share(STAGE, {"carry": true})
	if not await _until(func(): return bread.run.is_empty()):
		return
	await get_tree().create_timer(0.6).timeout
	var paid: Array = e.ledger.filter(func(row): return row[3] == "bread: delivered")
	_check(paid.size() == 1 and paid[0] == [HELD, purse, 5, "bread: delivered"], "one payment from the reserve")
	_check(_balance(purse) == before + 5 and _balance("purse:peer 1") == own and _balance(HELD) == 0, "guest alone paid")
	_total("delivery")
	Net.share(STAGE, {"done": true})
	await _until(func(): return not multiplayer.get_peers().has(peer), 10.0)
	talk._close()
	await _other_runs()


func _take(pay: int) -> bool:
	talk._close()
	if not _ask() or not _check(bread.run.get("pay") == pay, "quote %d" % pay):
		return false
	var box: Prop = bread.crate
	box.pick_up()
	return _check(bread.run.get("picked", false) and box.holder == 1 and _balance(HELD) == pay, "host picked up and set aside")


func _other_runs() -> void:
	var cash: int = e.holds("shop", PLACE, 9.0)
	# Draw down the real till through the mover, including its hourly money.
	if not _check(e.reserve_till("shop", PLACE, 9.0, "cash:test", cash - 3), "three dollars left"):
		return
	if not _take(3):
		return
	var box: Prop = bread.crate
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
	if not await _until(func(): return is_instance_valid(_keeper()) and not _door(SHOP).is_empty()):
		return
	if not _take(3):
		return
	Rules.set_value("base:money", 0)
	_check(bread.run.is_empty() and _balance(HELD) == 0 and e.holds("shop", PLACE, 9.0) == 3, "switched off")
	if not _take(0):
		return
	_check(str(bread.run["text"]).contains("thanks"), "free offer")
	bread.crate.queue_free()
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check(bread.run.is_empty(), "lost crate cleared")
	if not _take(0):
		return
	var target: Vector3 = _door(SHOP)["door_at"]
	target.y = float(_door(SHOP)["floor"]) + 0.6
	var back := me.global_position
	me.global_position = target + Vector3.RIGHT * 1.5
	box = bread.crate
	box.global_position = target
	box.linear_velocity = Vector3.ZERO
	bread._check()
	_check(not bread.run.is_empty(), "still held at door")
	box.let_go(false)
	bread._check()
	_check(bread.run.is_empty() and told.count(bread._word("thanks")) == 1, "free delivery thanks")
	me.global_position = back
	Rules.set_value("base:money", 1)
	e.move(TILL, "cash:test", 3, "test empty")
	talk._close()
	_ask()
	_check(bread.run.is_empty() and talk.sent[1]["why"] == "empty", "empty drawer skipped")
	talk._close()
	Rules.set_value("base:time_of_day", 7)
	_ask()
	_check(bread.run.is_empty() and talk.sent[1]["why"] == "closed", "closed shop skipped")
	_total("all refusals and refunds")


func _guest() -> void:
	if not await _until(func(): return Net.shared.has(STAGE) and not _door(BAKERY).is_empty() and not _door(SHOP).is_empty()):
		return
	var setup: Dictionary = Net.shared[STAGE]
	if not await _until(func(): return Net.child_named(main.entities, setup["baker"]) != null):
		return
	var n: Node3D = Net.child_named(main.entities, setup["baker"])
	if not _check(n != null and n.is_in_group("npcs"), "same baker"):
		return
	if not await _until(func(): return me.global_position.distance_to(n.global_position) < 2.5):
		return
	_face(n)
	var offer: Dictionary = main.offers.press(me, "use")
	if not _check(offer.get("thing") == n, "guest used the counter"):
		return
	if not await _until(func(): return not talk.open.is_empty() and not Net.shared.get("bread_run", {}).is_empty()):
		return
	var order: Dictionary = Net.shared["bread_run"]
	_check(order["peer"] == multiplayer.get_unique_id() and order["text"] == talk.open["text"] and order["pay"] == 5, "same quote")
	talk._close()
	main.offers.press(me, "use")
	if not await _until(func(): return not talk.open.is_empty() and Net.child_named(main.entities, order["crate"]) != null):
		return
	_check(talk.open["text"] == order["text"] and Net.shared["bread_run"]["crate"] == order["crate"], "repeat kept the same crate")
	talk._close()
	var box := Net.child_named(main.entities, order["crate"]) as Prop
	if not _check(box != null and box.def_id == "base:crate", "real loose crate"):
		return
	box.pick_up()
	if not await _until(func(): return Net.shared[STAGE].get("carry", false) and box.holder == multiplayer.get_unique_id()):
		return
	var dest: Vector3 = _door(SHOP)["door_at"]
	dest.y = float(_door(SHOP)["floor"]) + 0.6
	var start: Vector3 = box.global_position
	var count := ceili(start.distance_to(dest) / 0.14)
	for i in count:
		var at := start.lerp(dest, float(i + 1) / count)
		me.global_position = at + Vector3(1.5, 0.4, 0)
		box.carry(at)
		await get_tree().physics_frame
	box.let_go(false)
	if not await _until(func(): return Net.shared[STAGE].get("done", false)):
		return
	var id := str(multiplayer.get_unique_id())
	var expected := int(setup["before"]) + 5
	var mine: Array = Net.shared.get("purses", {}).get(id, [])
	_check(mine.size() == 2 and mine[0] == expected, "my purse rose by $5")
	_check(Net.shared["bread_run"].is_empty() and not is_instance_valid(box), "delivery removed the crate")
	_check(told.count(bread._word("paid", {"pay": "$5"})) == 1 and bread.bell.stream != null, "one receipt and the bell")
