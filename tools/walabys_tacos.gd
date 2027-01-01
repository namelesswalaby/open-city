extends Node
## The real store on the region map. Use at each board and at the held bench.
## With --taco-pair the guest checks its own drawing at each serving and last bite.
const CELL := Vector2i(8, 55)
const BOARDS := [18.8, 24.0, 29.2]
const NAMES := ["Classic", "Hot", "Extra Hot"]
const PRICES := [6, 7, 8]
const CHECK := "taco_check"

var main: Node
var me: Node3D
var keeper: Node
var store: Node3D
var key := ""
var guest := false
var pair := false
var failed := false
var bites := []
var reply := ""


func _ready() -> void:
	call_deferred("run")


func _done() -> void:
	print("WALABYS_TACOS%s: %s" % [" guest" if guest else "", "FAIL" if failed else "PASS"])
	get_tree().quit(1 if failed else 0)


func _check(ok: bool, line: String) -> bool:
	print("WALABYS_TACOS%s %s: %s" % [" guest" if guest else "", "ok" if ok else "FAIL", line])
	failed = failed or not ok
	return ok


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(test: Callable, seconds: float) -> bool:
	while seconds > 0 and not test.call():
		await _wait(0.1)
		seconds -= 0.1
	return test.call()


func _loaded() -> bool:
	var root = main.city.cells.get(CELL, {}).get("root")
	if root == null or not main.city.is_loaded(CELL):
		return false
	store = root.find_child("Store", true, false)
	return store != null


func _stand(x: float, z: float, toward: Vector3) -> void:
	me.teleport(store.global_transform * Vector3(x, 0.2, z))
	me.global_basis = store.global_basis * Basis.looking_at(toward, Vector3.UP)
	await _wait(0.6)


func run() -> void:
	main = get_parent()
	pair = "--taco-pair" in OS.get_cmdline_user_args()
	get_tree().create_timer(200).timeout.connect(func():
		_check(false, "timed out")
		_done())
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	guest = not multiplayer.is_server()
	me = main.local_player()
	keeper = get_node_or_null("/root/Hooks/base_meals")
	var at := Vector3(CELL.x * 100, 0, CELL.y * 100)
	at.y = main.city.stand_on(at) + 2.0
	if guest:
		put_guest.rpc_id(1, at + Vector3(0, 0, 5))
	else:
		me.teleport(at)
	if not _check(await _until(_loaded, 90), "store loaded at %s" % CELL):
		_done()
		return
	await _wait(1.0)
	key = keeper.key_of("walabys", store.global_position)
	if guest:
		await _watch()
	else:
		await _play()
	_done()


@rpc("any_peer", "call_remote", "reliable")
func put_guest(at: Vector3) -> void:
	var id := multiplayer.get_remote_sender_id()
	var body = main.players.get_node_or_null(str(id))
	if multiplayer.is_server() and body != null:
		body.teleport.rpc_id(id, at)


func _record() -> Dictionary:
	return Net.shared.get("meals", {}).get(key, {})


func _order() -> Dictionary:
	return _record().get("orders", {}).get("1", {})


func _drawn() -> Dictionary:
	var place: Dictionary = keeper.places[key]
	var holder: Node3D = place.holder
	var out := {"words": place.voice.text}
	for part: MeshInstance3D in holder.find_children("*", "MeshInstance3D", true, false):
		out[str(holder.get_path_to(part))] = [holder.to_local(part.global_position).snappedf(0.001),
			part.scale, part.mesh.get_aabb().size, part.mesh.material.albedo_color]
	return out


func _count_bites(changed: String, _value) -> void:
	if changed == "meals" and not _order().is_empty():
		var left := int(_order().bites)
		if bites.is_empty() or bites[-1] != left:
			bites.append(left)


func _counter(i: int) -> bool:
	await _stand(BOARDS[i], 7.3, Vector3.FORWARD)
	var offer: Dictionary = main.offers.look(me)
	var label := "Order %s ($%d)" % [NAMES[i], PRICES[i]]
	return _check(offer.get("verb") == "order" and offer.get("label") == label,
		"%s at the counter, offer '%s'" % [NAMES[i], offer.get("label", "none")])


func _play() -> void:
	if not await _counter(0):
		return
	if not _check(keeper.places.has(key), "counter belongs to the store"):
		return
	if pair and not _check(await _until(func(): return reply == "ready", 90), "guest at the store"):
		return
	var conf: Dictionary = keeper.places[key].conf
	if "--taco-double-seat" in OS.get_cmdline_user_args():
		var duplicate := preload("res://mods/base/sets/walabys_booths.gd").new()
		store.add_child(duplicate)
		await _wait(0.4)
	if not _check(_benches(conf), "16 bench places, one per spot"):
		return
	if not await _sit(0):
		return
	me.unseat()
	await _wait(0.6)
	Net.shared_changed.connect(_count_bites)
	for i in NAMES.size():
		if not await _meal(i, conf):
			return
	if pair:
		Net.share(CHECK, {"step": "done"})
		await _wait(3.0)


func _benches(conf: Dictionary) -> bool:
	if conf.seats.size() != 16:
		return false
	for z in [14, 7, 0, -7]:
		for side in [-1, 1]:
			for half in [-1, 1]:
				var at := Vector3(42.5 + 0.51 * half, 0.5, z + 1.02 * side)
				if main.seats.near(store.to_global(at), 0.05).size() != 1:
					return false
	return true


func _sit(index: int) -> bool:
	var spot: Array = keeper.places[key].conf.seats[index].at
	await _stand(41.0, spot[2], Vector3.RIGHT)
	var seat := "fixed:meal:%s:%d" % [key, index]
	var offer: Dictionary = main.offers.look(me)
	if not _check(offer.get("label") == "Sit" and offer.get("thing") == seat,
			"bench offer '%s' on %s" % [offer.get("label", ""), offer.get("thing", "")]):
		return false
	main.offers.press(me, "use")
	return _check(await _until(func(): return me.seat == seat and main.seats.seat_of(1) == seat, 5),
		"sat at %s" % seat)


func _meal(i: int, conf: Dictionary) -> bool:
	if not await _counter(i):
		return false
	var dish: Dictionary = conf.menu[i]
	var purse: int = main.economy.purse("peer 1")
	main.economy.force = 1 if i == 1 else -1
	bites.clear()
	main.offers.press(me, "use")
	main.economy.force = -1
	var paid: int = purse - main.economy.purse("peer 1")
	if not _check(paid == (PRICES[i] if i == 1 else 0), "%s paid $%d" % [NAMES[i], paid]):
		return false
	var order := _order()
	if not _check(order.get("item") == i and order.get("stage") == "ordered", "order %s" % order):
		return false
	var index := int(order.seat)
	var path := "Seat%d/" % (index + 1)
	await _wait(0.4)
	if not _check(_drawn().has(path + "Ticket") and _drawn().words == conf.lines.ordered % [NAMES[i], index + 1],
			"ticket and '%s'" % _drawn().words):
		return false
	if not _check(await _until(func(): return _order().get("stage") == "served", 12), "served"):
		return false
	await _wait(0.4)
	var tray: Node3D = keeper.places[key].holder.get_node_or_null(path.trim_suffix("/"))
	var table: Array = conf.seats[index].table
	var drawn := _drawn()
	if not _check(tray != null and tray.position.is_equal_approx(Vector3(table[0], table[1], table[2]))
			and drawn.has(path + "Tray") and drawn.has(path + "Taco1") and drawn.has(path + "Taco2")
			and drawn.has(path + "Sauce") and drawn.words == conf.lines.served % [NAMES[i], index + 1],
			"tray on table %d and '%s'" % [index + 1, drawn.words]):
		return false
	if not await _compare("%d served" % i):
		return false
	if i == 0 and "--taco-views" in OS.get_cmdline_user_args():
		await _pictures()
	if not await _sit(index):
		return false
	if not _check(await _until(func(): return _order().get("stage") == "eaten", 20), "eaten"):
		return false
	await _wait(0.4)
	drawn = _drawn()
	if not _check(bites == range(int(dish.bites), -1, -1) and drawn.has(path + "Tray")
			and not drawn.has(path + "Taco1") and not drawn.has(path + "Taco2")
			and not drawn.has(path + "Sauce") and drawn.words == conf.lines.eaten % NAMES[i],
			"bites %s, empty tray and '%s'" % [bites, drawn.words]):
		return false
	if not await _compare("%d eaten" % i):
		return false
	me.unseat()
	# Leave through the east door, beyond the diner's distance from the store center.
	await _stand(18, 35, Vector3.BACK)
	await _stand(18, 49, Vector3.BACK)
	await _wait(0.5)
	var free: int = keeper._free_seat(key, keeper._place(key), 2)
	var occupied: String = main.seats.seat_of(1)
	return _check(_order().is_empty() and not _drawn().has(path + "Tray")
		and free == index and occupied == "" and _drawn().words == conf.lines.gone % (index + 1),
		"left, order %s, tray present %s, first free seat %d, sitting at '%s', '%s'" %
		[_order(), _drawn().has(path + "Tray"), free + 1, occupied, _drawn().words])


func _pictures() -> void:
	for layer: CanvasLayer in main.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	me.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var views: Array = JSON.parse_string(FileAccess.get_file_as_string("res://.test/taco_views.json"))
	for view in views:
		var eye: Array = view.eye
		var aim: Array = view.aim
		cam.fov = view.fov
		cam.look_at_from_position(store.to_global(Vector3(eye[0], eye[1], eye[2])),
			store.to_global(Vector3(aim[0], aim[1], aim[2])), Vector3.UP)
		for frame in 20:
			await get_tree().process_frame
		var path := "res://.test/%s.png" % view.name
		_check(get_viewport().get_texture().get_image().save_png(path) == OK, path)
	cam.queue_free()
	me.visible = true


@rpc("any_peer", "call_remote", "reliable")
func confirm(step: String) -> void:
	if multiplayer.is_server():
		reply = step


func _compare(step: String) -> bool:
	if not pair:
		return true
	Net.share(CHECK, {"step": step, "drawn": _drawn()})
	return _check(await _until(func(): return reply == step, 12), "guest matched %s" % step)


func _watch() -> void:
	if not _check(keeper.places.has(key), "guest has the store's counter"):
		return
	confirm.rpc_id(1, "ready")
	for i in NAMES.size():
		for stage in ["served", "eaten"]:
			var step := "%d %s" % [i, stage]
			if not _check(await _until(func(): return Net.shared.get(CHECK, {}).get("step") == step, 40), step):
				return
			var expected: Dictionary = Net.shared[CHECK].drawn
			if not _check(await _until(func(): return _drawn() == expected, 5),
					"same tray and words for %s, '%s'" % [step, _drawn().words]):
				return
			confirm.rpc_id(1, step)
	_check(await _until(func(): return Net.shared.get(CHECK, {}).get("step") == "done", 10), "host finished")
