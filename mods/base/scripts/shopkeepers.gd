extends Node
## People files with "map", "fronts" and "shops" give a scene shop a shift.
## The door, counter, post and chair are in the model's own X,Z coordinates.
## The piece's basis turns them with the building, including the back rows.

const Figure := preload("res://core/figure.gd")
const HoursKeeper := preload("res://core/hours_keeper.gd")
const Mark := preload("res://core/homes/wardrobe.gd")
const SHARED := "staffed_chairs"
const LINES := ["greeting", "selling", "town", "extra"]

var main: Node
var hours: Node
var chairs: Dictionary = {}
var visits: Dictionary = {}
var on_duty: Dictionary = {}


func _physics_process(_delta: float) -> void:
	if main == null:
		main = get_tree().current_scene
		if main == null or main.get("hours_keeper") == null or main.get("city") == null:
			main = null
			return
		hours = main.hours_keeper
		_register()
		if "--oxgate-keepers" in OS.get_cmdline_user_args():
			Net.no_capture = true
			var check: Node = load("res://tools/oxgate_keepers.gd").new()
			check.name = "OxgateKeepers"
			main.add_child(check)
			check.run(main, self)
	if not main.in_game or not Net.link_up() or hours.staffed.is_empty():
		return
	if multiplayer.is_server():
		_shift()
	for key: String in chairs:
		var mark: Node3D = chairs[key]
		mark.visible = hours.doors.has(key + ":0")


func _register() -> void:
	var rig: Dictionary = Mods.data("figures").get("base:person", {}).get("human_rig", {})
	if rig.is_empty():
		return
	var picks := {}
	for file: Dictionary in Mods.data("people").values():
		if file.get("map") != main.map_id or not file.get("shops") is Array:
			continue
		for row: Dictionary in file["shops"]:
			var front: Dictionary = file["fronts"].get(row["front"], {})
			var shop := locate(row, front)
			if shop.is_empty():
				continue
			var key: String = shop["key"]
			var look := int(row["look"])
			if look < 1 or look > int(rig["count"]) or hours.staffed.has(key):
				continue
			var pick := 100000000 + absi(hash([row["cell"], row["building"]])) % 800000000
			while picks.has(pick) or 1 + Figure.number_for(pick, "street body") % int(rig["count"]) != look:
				pick += 1
			picks[pick] = true
			shop["pick"] = pick
			shop["trade"] = "shop:" + key
			hours.trades[shop["trade"]] = {"open": row["hours"]}
			hours.staffed[key] = shop
			hours.staffed_cells[shop["cell"]] = true
			var service: Dictionary = row["service"]
			if service["status"] == "working" and service.has("fitting") and Mods.data("fittings").has(service["fitting"]):
				_place_chair(shop, service)


func locate(row: Dictionary, front: Dictionary) -> Dictionary:
	if front.is_empty():
		return {}
	var cell := Vector2i(int(row["cell"][0]), int(row["cell"][1]))
	var square: Dictionary = main.city.cells.get(cell, {})
	if square.get("block_id") != row["block"]:
		return {}
	var block: Dictionary = square["block"]
	var index := -1
	var buildings: Array = block.get("buildings", [])
	for i in buildings.size():
		if buildings[i].get("id") == row["building"] and buildings[i].get("walk_in", false):
			index = i
			break
	if index < 0:
		return {}
	for piece: Dictionary in block.get("pieces", []):
		if piece["id"] != row["building"]:
			continue
		var p: Array = piece["pos"]
		var x: float = cell.x * main.city.cell_size + float(p[0])
		var z: float = cell.y * main.city.cell_size + float(p[2])
		var origin := Vector3(x, main.city.surface(x, z) + float(p[1]), z)
		var xf := Transform3D(piece["basis"], origin)
		var gap: Array = front["door"]
		var angle := deg_to_rad(float(gap[3]))
		var normal := xf.basis * Vector3(sin(angle), 0, cos(angle))
		var door := {"at": xf * Vector3(gap[0], 1.2, gap[1]), "size": Vector3(gap[2], 2.4, 0.18),
			"yaw": atan2(normal.x, normal.z)}
		var post: Array = front["post"]
		var at := xf * Vector3(post[0], 0.95, post[1])
		var box: Array = front["counter"]
		var face := xf * Vector3((box[0] + box[1]) * 0.5, 0.95, (box[2] + box[3]) * 0.5)
		if row["service"].has("chair"):
			var chair: Array = row["service"]["chair"]
			face = xf * Vector3(chair[0], 0.95, chair[1])
		return {"key": "%d,%d:%d" % [cell.x, cell.y, index], "row": row, "cell": cell,
			"xf": xf, "door": door, "post": at, "face": face}
	return {}


func _place_chair(shop: Dictionary, service: Dictionary) -> void:
	var mark := Mark.new()
	mark.shop = service["fitting"]
	mark.set_meta("staffed", _available.bind(shop["key"]))
	main.add_child(mark)
	mark.global_position = shop["face"] - Vector3.UP * 0.87
	mark.look_at(shop["post"] - Vector3.UP * 0.87, Vector3.UP, true)
	var seat: Node3D = Mods.model(Mods.dir_of("base").path_join(service["seat"]))
	if seat != null:
		mark.add_child(seat)
	mark.visible = false
	chairs[shop["key"]] = mark


func _available(key: String) -> bool:
	if multiplayer.is_server():
		return _serving(key)
	return Net.shared.get(SHARED, {}).has(key)


func _serving(key: String) -> bool:
	var n: Node3D = hours.keepers.get(key)
	if not is_instance_valid(n) or n.is_queued_for_deletion() or n.dead or n.downed or n.limp or n.sitting:
		return false
	var shop: Dictionary = hours.staffed[key]
	if not hours.doors.has(key + ":0"):
		return false
	if HoursKeeper.keeping() and not hours.open_at(shop["trade"], HoursKeeper.hour_now()):
		return false
	if n.knocked > 0 or n.scared > 0 or n.angry > 0 or n.hands_up > 0 or n.holder != 0:
		return false
	if n.global_position.distance_to(shop["post"]) > 1.0:
		return false
	for p: Node3D in main.players.get_children():
		if _armed(p) and p.global_position.distance_to(n.global_position) < 4.5:
			return false
		if n._aims_at_me(p, 14.0, true):
			return false
	return true


func _armed(player: Node3D) -> bool:
	return player.armed() and player.weapon != "" and player.weapon != "base:fists"


func _shift() -> void:
	var active := {}
	for key: String in chairs:
		if _serving(key):
			active[key] = true
	if active != Net.shared.get(SHARED, {}):
		Net.share(SHARED, active)
	for key: String in on_duty:
		if hours.keepers.has(key):
			continue
		var shop: Dictionary = hours.staffed[key]
		if HoursKeeper.keeping() and not hours.open_at(shop["trade"], HoursKeeper.hour_now()):
			for p: Node3D in main.players.get_children():
				if p.global_position.distance_to(shop["post"]) < 4.5:
					main.tell.rpc_id(p.peer_id, shop["row"]["lines"]["closing"])
		visits.erase(key)
	on_duty.clear()
	for key: String in hours.keepers:
		if hours.staffed.has(key):
			on_duty[key] = true


func reply(body: Node, player: Node3D, peer: int, answer: Dictionary, why: String) -> void:
	var key := str(body.get_meta("keeper", ""))
	var row: Dictionary = body.get_meta("data")["shopkeeper"]
	var line := "rude"
	var armed := _armed(player)
	if why == "" and _serving(key) and not armed:
		var count: Dictionary = visits.get(key, {})
		var step := int(count.get(peer, 0))
		line = LINES[step % LINES.size()]
		count[peer] = step + 1
		visits[key] = count
	else:
		answer["declined"] = true
		answer["why"] = why if why != "" else ("armed" if armed else "away")
	answer["name"] = row["name"]
	answer["job"] = row["shop"]
	answer["role"] = "keeper"
	answer["line"] = "keeper:" + line
	answer["text"] = row["lines"][line]
