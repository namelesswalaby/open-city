extends Node
## --oxgate-keepers --map=base:region --draw-bodies on both copies.
## Check the real imported collision in a separate world. Only the players
## at Two Chairs use the live street. No test marker or free haircut.

const Hours := preload("res://core/hours.gd")
const Figure := preload("res://core/figure.gd")
const Wardrobe := preload("res://core/wardrobe.gd")
const DATA := "base:oxgate_main"
const CHECK := "oxgate_check"
const START := 100
const OWN := {"pieces": {"hair": "hat", "beard": "beard"}, "colours": {}}
const CUT := "hair_short"
const FITTING := "base:hairdresser"

var main: Node
var shops: Node
var hours: Node
var wardrobe: Node
var talk: Node
var me: Node3D
var barber: Dictionary
var failed := false
var guest_id := 0
var report: Dictionary = {}
var stage := ""
var fault := ""


func run(m: Node, staff: Node) -> void:
	main = m
	shops = staff
	hours = main.hours_keeper
	wardrobe = main.wardrobe
	talk = Hooks.get_node_or_null("base_talk")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--keepers-break="):
			fault = arg.get_slice("=", 1)
	if not await _wait("player", func(): return main.in_game and main.local_player() != null, 120):
		_end()
		return
	me = main.local_player()
	var host := multiplayer.is_server()
	if not host:
		wardrobe.choose(OWN)
	if not _check(main.map_id == "base:region" and talk != null and Figure.drawn_here, "region, talk and drawn bodies"):
		_end()
		return
	await _street()
	if host:
		await _host()
		Net.share(CHECK, {"step": "done", "ok": not failed})
		if guest_id != 0:
			await _wait("guest verdict", func(): return not multiplayer.get_peers().has(guest_id))
	else:
		await _guest()
	_end()


func _check(ok: bool, label: String) -> bool:
	if not ok:
		failed = true
		print("OXGATE_KEEPERS failed ", label)
	return ok


func _wait(label: String, ready: Callable, seconds := 30) -> bool:
	var deadline := Time.get_ticks_msec() + seconds * 1000
	while not ready.call():
		if Time.get_ticks_msec() >= deadline:
			return _check(false, "timed out waiting for " + label)
		await get_tree().physics_frame
	return true


func _end() -> void:
	print("OXGATE_KEEPERS: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)


func _street() -> void:
	var data: Dictionary = Mods.data("people").get(DATA, {})
	var rows: Array = data.get("shops", []).duplicate(true)
	if fault == "missing" and not rows.is_empty():
		rows[0]["building"] = "MissingShop"
	_check(rows.size() == 187 and hours.staffed.size() == 187, "187 shops")
	var rig: Dictionary = Mods.data("figures")["base:person"]["human_rig"]
	var seen := {}
	var models := {}
	var blocks := {}
	var room := SubViewport.new()
	room.world_3d = World3D.new()
	add_child(room)
	for row: Dictionary in rows:
		var front: Dictionary = data["fronts"].get(row["front"], {})
		var shop: Dictionary = shops.locate(row, front)
		if not _check(not shop.is_empty(), row["address"] + " missing walk-in shop"):
			continue
		var key: String = shop["key"]
		if not _check(not seen.has(key) and hours.staffed.has(key), key + " duplicate or unstaffed"):
			continue
		seen[key] = true
		var live: Dictionary = hours.staffed[key]
		var block: Dictionary = main.city.cells[shop["cell"]]["block"]
		var path: String = block["scene"]
		if not blocks.has(path):
			var packed: PackedScene = load(path)
			blocks[path] = packed.instantiate()
		var piece: Node3D = blocks[path].get_node_or_null("Buildings/" + row["building"])
		var model: String = row["front"]
		if not _check(piece != null and piece.scene_file_path.get_file().get_basename() == model and piece.get_meta("walk_in", false), key + " wrong front"):
			continue
		var xf: Transform3D = live["xf"]
		var expected: Vector3 = Vector3(shop["cell"].x, 0, shop["cell"].y) * main.city.cell_size + piece.position
		_check(xf.basis.is_equal_approx(piece.basis) and Vector2(xf.origin.x, xf.origin.z).is_equal_approx(Vector2(expected.x, expected.z)), key + " placement")
		var look := 1 + Figure.number_for(live["pick"], "street body") % int(rig["count"])
		_check(look == int(row["look"]) and rig["reads"].has("%02d" % look), key + " look")
		var span: Array = row["hours"]
		for h in range(24):
			var expected_open: bool = h >= span[0] and h < span[1] if span[0] < span[1] else h >= span[0] or h < span[1]
			_check(hours.open_at(live["trade"], h) == expected_open and Hours.inside(span, h) == expected_open, key + " hours")
		for line: String in row["lines"].values():
			_check(line.length() > 0 and line.length() <= 60, key + " line length")
		if not models.has(model):
			var scene: PackedScene = load(piece.scene_file_path)
			var copy: Node3D = scene.instantiate()
			var offset := Vector3(100 * models.size(), 0, 0)
			room.add_child(copy)
			copy.position = offset
			models[model] = offset
		if row["address"] == "326 Main":
			barber = live
	for block: Node in blocks.values():
		block.free()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space := room.world_3d.direct_space_state
	for key: String in seen:
		var shop: Dictionary = hours.staffed[key]
		var model: String = shop["row"]["front"]
		if not models.has(model):
			continue
		var offset: Vector3 = models[model]
		var inv: Transform3D = shop["xf"].affine_inverse()
		var post: Vector3 = inv * shop["post"] + offset
		var door: Dictionary = shop["door"]
		var gap: Vector3 = inv * door["at"] + offset
		var turn := inv.basis * Basis(Vector3.UP, door["yaw"])
		var counter: Array = data["fronts"][model]["counter"]
		var top := offset + Vector3((counter[0] + counter[1]) / 2.0, 1.7, (counter[2] + counter[3]) / 2.0)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top - Vector3.UP))
		_check(not hit.is_empty() and hit.position.y >= 0.9 and hit.position.y <= 1.3, key + " missing counter")
		var between := Vector3(top.x, post.y, top.z)
		var across := space.intersect_ray(PhysicsRayQueryParameters3D.create(post, between))
		_check(not across.is_empty() and post.distance_to(between) < 2.5, key + " behind counter")
		_check(_clear(space, Transform3D(Basis.IDENTITY, post), Vector3(0.6, 1.66, 0.6)), key + " keeper in solid")
		_check(_clear(space, Transform3D(turn, gap), Vector3(0.58, 1.8, 2.2)), key + " door blocked")
		if key == barber.get("key"):
			var chair: Node3D = shops.chairs.get(key)
			_check(chair != null and chair.shop == FITTING, "chair marker")
			if chair != null:
				var seat: Vector3 = inv * chair.global_position + offset + Vector3.UP * 0.9
				_check(_clear(space, Transform3D(Basis.IDENTITY, seat), Vector3(0.6, 1.6, 0.6)), "chair in solid")
	room.queue_free()
	print("OXGATE_KEEPERS checked ", seen.size(), " shops and ", models.size(), " models")
	_check(not barber.is_empty() and barber["row"]["name"] == "Carl Veldren", "barber")


func _clear(space: PhysicsDirectSpaceState3D, xf: Transform3D, size: Vector3) -> bool:
	var box := BoxShape3D.new()
	box.size = size
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = box
	query.transform = xf
	return space.intersect_shape(query, 1).is_empty()


func _door() -> Dictionary:
	return hours.doors.get(barber["key"] + ":0", {})


func _keeper() -> Node3D:
	for body: Node3D in get_tree().get_nodes_in_group("npcs"):
		if int(body.get("person")) == int(barber["pick"]) and not body.is_queued_for_deletion():
			return body
	return null


func _at_chair() -> Vector3:
	var mark: Node3D = shops.chairs[barber["key"]]
	return mark.global_position + Vector3.UP * 0.95


func _closed() -> bool:
	var d := _door()
	return not d.is_empty() and hours.is_shut(d) and d["box"]["shut"] and _keeper() == null and wardrobe.shop_mark_near(_at_chair(), FITTING, 2.0) == null


func _open() -> bool:
	var d := _door()
	var n := _keeper()
	return not d.is_empty() and not hours.is_shut(d) and not d["box"]["shut"] and n != null and wardrobe.shop_mark_near(_at_chair(), FITTING, 2.0) != null


func _carl() -> bool:
	var n := _keeper()
	if n == null or n.global_position.distance_to(barber["post"]) > 0.7:
		return false
	var card: Dictionary = Hooks.get_node("base_people").card_for(n, me.peer_id)
	var figure: Node = n.get("figure")
	if figure == null:
		return false
	var look := int(figure.painted.get("style", 0))
	if look == 0 and figure.human != null:
		look = int(figure.human.style)
	return card["name"] == "Carl Veldren" and card["job"] == "Two Chairs" and look == int(barber["row"]["look"])


func _hair(p: Node3D) -> String:
	if not is_instance_valid(p) or p.get("figure") == null:
		return ""
	return str(p.figure.look.get("hair", ""))


func _purse(peer: int) -> int:
	return int(Net.shared.get("purses", {}).get(str(peer), [-1])[0])


@rpc("any_peer", "call_remote", "reliable")
func answer(step: String, result: Dictionary) -> void:
	if multiplayer.is_server() and Net.sender() == guest_id and step == stage:
		report = result


func _ask(step: String) -> bool:
	stage = step
	report.clear()
	Net.share(CHECK, {"step": step, "fault": fault})
	if not await _wait("guest " + step, func(): return not report.is_empty()):
		return false
	return _check(report.get("ok", false), "guest " + step)


func _host() -> void:
	for rule in ["traffic", "pedestrians", "day_length", "police"]:
		Rules.set_value("base:" + rule, 0)
	Rules.set_value("base:money", 1)
	Rules.set_value("base:town_hours", 1)
	Rules.set_value("base:time_of_day", 7)
	if not await _wait("guest join", func(): return main.players.get_child_count() == 2, 120):
		return
	var guest: Node3D = main.players.get_children().filter(func(p): return p != me)[0]
	guest_id = int(guest.peer_id)
	if not await _wait("guest look", func(): return wardrobe.paid.get(guest_id) == OWN):
		return
	if not _check(not barber.is_empty() and shops.chairs.has(barber["key"]), "live chair"):
		return
	var at := _at_chair()
	me.teleport.rpc_id(1, at + Vector3(0, 0, 1.6))
	guest.teleport.rpc_id(guest_id, at)
	if not await _wait("both at the closed shop", func(): return _closed() and guest.global_position.distance_to(at) < 1.5 and main.city.is_loaded(barber["cell"])):
		return
	if not await _ask("closed"):
		return
	Rules.set_value("base:time_of_day", 8)
	if not await _wait("opening", func(): return _open() and _carl()):
		return
	var e: Node = main.economy
	var purse := "purse:peer %d" % guest_id
	e.purse("peer %d" % guest_id)
	e.move("town", purse, START, "keeper test")
	e.move(purse, "town", e.balance(purse) - START, "keeper test")
	main.purse_loss._share_purses()
	var own: int = e.purse("peer 1")
	var total: int = e.sum_kept()
	var price := Wardrobe.price_of(FITTING, "pieces", "hair", CUT)
	if not _check(price > 0 and e.balance(purse) == START, "starting money and price"):
		return
	if not await _ask("talk"):
		return
	var line: String = barber["row"]["lines"]["greeting"]
	_check(talk.sent.get(guest_id, {}).get("text") == line and report.get("line") == line, "same greeting")
	if not await _ask("try"):
		return
	_check(_hair(guest) == CUT and e.balance(purse) == START and wardrobe.paid.get(guest_id) == OWN, "try before payment")
	if not await _ask("pay"):
		return
	var kept: Dictionary = OWN.duplicate(true)
	kept["pieces"]["hair"] = CUT
	var paid: bool = e.balance(purse) == START - price and e.balance("purse:peer 1") == own and e.sum_kept() == total
	_check(paid and report.get("purse") == START - price and report.get("hair") == CUT, "one charge to the guest")
	_check(wardrobe.paid.get(guest_id) == kept and Wardrobe.look_of(guest_id) == kept and _hair(guest) == CUT, "host sees the paid cut")
	Rules.set_value("base:time_of_day", 18)
	if not await _wait("closing", _closed):
		return
	await _ask("shut")
	_check(e.balance(purse) == START - price and _hair(guest) == CUT, "cut kept after closing")


func _guest() -> void:
	var step := ""
	while true:
		if not await _wait("host step", func(): return Net.shared.get(CHECK, {}).get("step", "") != step, 120):
			return
		var order: Dictionary = Net.shared[CHECK]
		step = order["step"]
		if step == "done":
			_check(order["ok"], "host verdict")
			return
		var result := {"ok": false}
		match step:
			"closed", "shut":
				result["ok"] = await _wait("shutter", _closed)
			"talk":
				if await _wait("Carl and chair", func(): return _open() and _carl() and _purse(me.peer_id) == START):
					var n := _keeper()
					var to := n.global_position - me.global_position
					me.rotation.y = atan2(-to.x, -to.z)
					talk.press()
					result["ok"] = await _wait("greeting", func(): return talk.open.get("name") == "Carl Veldren")
					result["line"] = talk.open.get("text")
					talk.press()
			"try":
				var mark: Node3D = wardrobe.shop_mark_near(me.global_position, FITTING, Wardrobe.REACH)
				if mark != null:
					wardrobe.open_screen(mark.shop, mark)
					wardrobe._step("pieces", "hair", 1)
					result["ok"] = await _wait("trial cut", func(): return _hair(me) == CUT and _purse(me.peer_id) == START)
			"pay":
				var choice: Dictionary = wardrobe._draft.duplicate(true)
				var price := Wardrobe.price_of(FITTING, "pieces", "hair", CUT)
				if order.get("fault") == "guest":
					# A false local receipt. No Pay request reaches the host.
					wardrobe._screen.hide()
					wardrobe.shop = ""
					wardrobe._bought(choice, "")
					Net.shared["purses"][str(me.peer_id)][0] -= price
				else:
					wardrobe.close_screen(true)
					wardrobe.pay_for.rpc_id(1, FITTING, choice)
				result["ok"] = await _wait("receipt", func(): return wardrobe.mine == choice and _purse(me.peer_id) == START - price and _hair(me) == CUT)
				result["purse"] = _purse(me.peer_id)
				result["hair"] = _hair(me)
		_check(result["ok"], step)
		answer.rpc_id(1, step, result)
