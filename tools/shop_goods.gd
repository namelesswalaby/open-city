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
				goods = ["default", "counter and furnishings"]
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
