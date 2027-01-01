extends Node
## Check the placed shops, including the old town's generated signs, without streaming each square.
## --shopgoods --map=base:region or --shopgoods --map=base:city
## --shopgoods-break=wrong or --shopgoods-break=default spoils one shop in memory.

const Shopfront := preload("res://core/shopfront.gd")
const TABLE := "res://tools/shop_goods.json"

var rules: Dictionary
var checked := 0
var failed := 0
var fault := ""
var made_fault := false
var scenes := {}


func run(main: Node) -> void:
	rules = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--shopgoods-break="):
			fault = arg.get_slice("=", 1)
	while not main.in_game:
		await get_tree().physics_frame
	if "--shopgoods-play" in OS.get_cmdline_user_args():
		await _play(main)
		print("SHOPPLAY: %s (%d faults)" % ["PASS" if failed == 0 else "FAIL", failed])
		get_tree().quit(0 if failed == 0 else 1)
		return
	var cells: Dictionary = main.city.cells
	for at: Vector2i in cells:
		var cell: Dictionary = cells[at]
		var block: Dictionary = cell["block"]
		var place := "%s (%d,%d)" % [cell["block_id"], at.x, at.y]
		if block.has("scene"):
			_scene(place, block["scene"])
		for b: Dictionary in block.get("buildings", []):
			if b.get("front") != "shop":
				continue
			var shop := Shopfront.who(b)
			var sign := str(shop["name"])
			var kind := _kind(sign, shop["trade"])
			var goods := ["none", "closed frontage"]
			if b.get("enterable", false):
				# Enterable boxes have their own interior and no generated fascia.
				sign = str(b.get("id"))
				kind = str(b.get("trade", "unmarked"))
				goods = ["none", "counter and furnishings only"]
			elif shop["kind"] == "empty":
				sign = "To let"
				kind = "vacant"
			_check(place, b["id"], sign, kind, goods)
	if checked == 0 or (fault != "" and not made_fault):
		failed += 1
	print("SHOPGOODS: %s %s (%d shops, %d faults)" % ["PASS" if failed == 0 else "FAIL", main.map_id, checked, failed])
	get_tree().quit(0 if failed == 0 else 1)


func _scene(place: String, path: String) -> void:
	if not scenes.has(path):
		var shops := []
		var root: Node = load(path).instantiate()
		for node: Node in root.find_children("*", "Node3D", true, false):
			var model := node.scene_file_path.get_file().get_basename()
			var fixed := model.get_slice("_painted", 0)
			if rules["fixed"].has(fixed):
				for display: Array in rules["fixed"][fixed]:
					shops.append([str(node.name), display[0], _kind(display[0]), display.slice(1)])
				continue
			if not model.begins_with("kit_shopfront_") and not model.begins_with("kit_strip_mall_unit"):
				continue
			var sign := str(node.get_meta("about", ""))
			var kind := _kind(sign)
			var goods := _display(model)
			var guitar := node.get_node_or_null("Guitar")
			if guitar != null and guitar.is_in_group("guitar_places"):
				var instrument: Dictionary = Mods.data_by_id("guitars").get(guitar.get_meta("guitar", ""), {})
				var offer: Dictionary = instrument.get("offers", {}).get(guitar.get_meta("offer", ""), {})
				if offer.has("goods"):
					goods = [offer["goods"], str(offer["label"]).replace("%s", "$%d" % int(offer.get("price", 0)))]
			if not node.get_meta("walk_in", false):
				goods = ["none", "closed frontage"]
			shops.append([str(node.name), sign, kind, goods])
		root.free()
		scenes[path] = shops
	for shop: Array in scenes[path]:
		_check(place, shop[0], shop[1], shop[2], shop[3])


func _display(model: String) -> Array:
	var kit := model.trim_prefix("kit_shopfront_")
	if not rules["models"].has(kit):
		kit = kit.get_slice("_painted", 0).trim_suffix("_k")
		if not rules["models"].has(kit):
			kit = kit.trim_suffix("_20").trim_suffix("_25")
	return rules["models"].get(kit, ["default", "generic display (" + model + ")"])


func _kind(sign: String, trade := "") -> String:
	if rules["signs"].has(sign):
		return rules["signs"][sign]
	var words := (sign + " " + trade).to_lower()
	for kind: String in rules["words"]:
		for word: String in rules["words"][kind]:
			if words.contains(word):
				return kind
	return "service" if sign != "" else "unmarked"


func _check(place: String, id: String, sign: String, kind: String, goods: Array) -> void:
	checked += 1
	if not made_fault and kind == "guitar shop" and fault in ["wrong", "default"]:
		goods = ["food", "bread"] if fault == "wrong" else ["default", "default list"]
		made_fault = true
	var allowed: Array = rules["kinds"].get(kind, [])
	var ok := goods[0] != "default" and (goods[0] == "none" or goods[0] in allowed)
	if not ok:
		failed += 1
	print("SHOPGOODS %s | %s %s | %s | %s | %s | %s" % ["pass" if ok else "FAIL", place, id, sign, kind, goods[1], ", ".join(allowed)])

## Exercise the placed instruments through the ordinary offer and host purchase paths.
func _play(main: Node) -> void:
	var guitar: Node = get_node("/root/Hooks/base_guitar")
	var me: Node3D = main.local_player()
	var at := Vector2i(-73, 80)
	var city: Node = main.city
	for rule in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	me.global_position = main.ground(Vector3(-7332, 0, 7955)) + Vector3.UP * 0.5
	for i in 180:
		if city.is_loaded(at):
			break
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(1.0).timeout
	var root: Node = city.cells[at]["root"]
	if root == null:
		_expect(false, "Main Street did not load")
		return
	if not multiplayer.is_server():
		await _guest(guitar)
		return
	var with_guest := "--shopgoods-guest" in OS.get_cmdline_user_args()
	if with_guest:
		for i in 120:
			if Net.shared.get("shopguest", false):
				break
			await get_tree().create_timer(0.5).timeout
		_expect(Net.shared.get("shopguest", false), "guest reached the shops")
	var economy = main.economy
	var purse := "peer %d" % me.peer_id
	var initial: int = economy.purse(purse)
	for id in ["Shop810", "Shop822"]:
		var hook := root.find_child(id, true, false).get_node("Guitar") as Node3D
		var key: String = guitar.key_of("test_guitar", hook.global_position)
		var place: Dictionary = guitar.places.get(key, {})
		if place.is_empty():
			_expect(false, id + " missing guitar")
			continue
		var room: MeshInstance3D = hook.get_parent().get_node("inside")
		_expect(room.mesh in guitar.cleared.values(), id + " window goods cleared")
		me.teleport(hook.global_transform * Vector3(0, 0.2, 0.9))
		me.look_at(hook.global_position + Vector3.UP * 0.2)
		await get_tree().create_timer(0.5).timeout
		var won: Dictionary = main.offers.look(me)
		_expect(won.get("verb") == "guitar", id + " " + str(won.get("label")))
		var price := int(place["conf"]["offer"].get("price", 0))
		if price > 0:
			economy.move("purse:" + purse, "town", initial, "test")
			main.offers.press(me, "use")
			await get_tree().create_timer(0.3).timeout
			var refused: Dictionary = guitar.record().get(key, {})
			_expect(refused.get("holder") == 0 and refused.get("line") == place["conf"]["offer"]["short"], "short purse refused")
			economy.move("town", "purse:" + purse, initial, "test")
		main.offers.press(me, "use")
		await get_tree().create_timer(0.4).timeout
		_expect(guitar.held == key and economy.purse(purse) == initial - price, "%s held, paid %d" % [id, price])
		guitar.play_note(0)
		await get_tree().physics_frame
		_expect(guitar.record().get(key, {}).get("notes", 0) == 1, id + " played a note")
		if with_guest:
			await get_tree().create_timer(1.0).timeout
		if price > 0:
			main.clock_on(1.0)
		else:
			guitar.request_back.rpc_id(1, key)
		await get_tree().create_timer(0.5).timeout
		_expect(guitar.held == "" and not Net.ui_open, id + " returned")
	if with_guest:
		Net.share("shopdone", true)
		await get_tree().create_timer(2.0).timeout


@rpc("any_peer", "reliable")
func ready_guest() -> void:
	if multiplayer.is_server():
		Net.share("shopguest", true)


func _guest(guitar: Node) -> void:
	ready_guest.rpc_id(1)
	var seen := {}
	for i in 600:
		for key: String in guitar.places:
			var rec: Dictionary = guitar.record().get(key, {})
			if rec.get("holder") == 1 and rec.get("notes", 0) == 1 and guitar.heard_count.get(key, 0) == 1:
				seen[key] = true
		if Net.shared.get("shopdone", false):
			break
		await get_tree().create_timer(0.1).timeout
	_expect(seen.size() == 2, "guest heard both notes from the host")
	for key: String in seen:
		_expect(guitar.record()[key]["holder"] == 0, key + " returned on guest")


func _expect(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("SHOPPLAY %s %s" % ["pass" if ok else "FAIL", what])
