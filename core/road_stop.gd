extends Node
## Exit 204. The driver holds the handbrake and presses use, or uses the ordinary offer at a counter.
## The host owns the quotes, checks the car again at completion and transfers money once.
const Controls := preload("res://core/controls.gd")
const TILL := "till:walabys"
const FULL := 0
const SMALL := 1
const TYRES := 2
const FOOD := 3

var main: Node
var cfg: Dictionary
var pumps: Array[Vector3] = []
var jobs: Dictionary = {}
var _last: Dictionary = {}
var _serial := 0
var _choice := FULL
var _label: Label
var _board: PanelContainer
var _meter: ProgressBar
var _elapsed := 0.0
var _duration := 0.0
var _caption := ""
var _refresh := 0.0
var _shown_car: Node
var _shown_bay := -1
var receipt := ""
var _weight: Dictionary = {}    # added pounds for each current player, host supplied


func setup(m: Node) -> void:
	main = m
	cfg = Mods.data("road_stops").get("base:walabys", {})
	if cfg.is_empty() or main.map_id != cfg.map:
		set_physics_process(false)
		return
	for z in cfg.canopy_z:
		for x in cfg.canopy_x:
			for dx in cfg.island_x:
				for dz in cfg.nozzle_z:
					pumps.append(Vector3(float(x) + float(dx), float(cfg.pad_y), float(z) + float(dz)))
	add_to_group("offer_providers")
	multiplayer.peer_disconnected.connect(_left)
	main.world_save.joined.connect(_joined)
	main.players.child_entered_tree.connect(_appeared)
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_board = PanelContainer.new()
	_board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_board)
	_board.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_board.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_board.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_board.position.y -= 152
	var style := StyleBoxFlat.new()
	style.bg_color = Color("38161bed")
	style.border_color = Color("efba56")
	style.border_width_top = 3
	style.set_corner_radius_all(6)
	style.set_content_margin_all(12)
	_board.add_theme_stylebox_override("panel", style)
	var stack := VBoxContainer.new()
	_board.add_child(stack)
	_label = Label.new()
	_label.add_theme_color_override("font_color", Color("fff1cf"))
	_label.add_theme_font_size_override("font_size", 18)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stack.add_child(_label)
	_meter = ProgressBar.new()
	_meter.custom_minimum_size.y = 8
	_meter.show_percentage = false
	stack.add_child(_meter)
	_board.hide()


func _left(peer: int) -> void:
	jobs.erase(peer)
	_last.erase(peer)
	_weight.erase(peer)


func _appeared(p: Node) -> void:
	if str(p.name).is_valid_int():
		_fit.call_deferred(int(str(p.name)))


func _fit(peer: int) -> void:
	var player: Node = main.players.get_node_or_null(str(peer))
	if player == null or player.body_mesh == null:
		return
	var extra := float(_weight.get(peer, 0.0))
	player.weight_gain_lb = extra
	var fullness := clampf(extra / 40.0, 0.0, 1.0)
	# Only the visible player changes. Walking, seats and doors use the original capsule.
	player.body_mesh.scale = Vector3(1.0 + 0.24 * fullness, 1.0, 1.0 + 0.35 * fullness)


func _joined(peer: int, _key: String) -> void:
	var saved = main.world_save.record(peer).get("weight_gain_lb", 0.0)
	if (saved is float or saved is int) and is_finite(float(saved)) and saved > 0:
		_size(peer, float(saved))
		if not multiplayer.get_peers().is_empty():
			_size.rpc(peer, float(saved))
	if peer != multiplayer.get_unique_id() and multiplayer.get_peers().has(peer):
		for other: int in _weight:
			if other != peer:
				_size.rpc_id(peer, other, _weight[other])


@rpc("authority", "call_remote", "reliable")
func _size(peer: int, pounds: float) -> void:
	_weight[peer] = pounds
	_fit(peer)


func _fed(peer: int, pounds: float) -> void:
	var total := float(_weight.get(peer, 0.0)) + pounds
	_size(peer, total)
	if not multiplayer.get_peers().is_empty():
		_size.rpc(peer, total)
	if not main.world_save.is_visitor(peer):
		var record: Dictionary = main.world_save.record(peer)
		record["weight_gain_lb"] = total
		main.world_save.changed()


func _price(amount: int) -> String:
	return "$%d" % amount if float(Rules.get_value("base:money", 0)) != 0 else "free"


func _key(action: String) -> String:
	return Controls.bound_text(action, "buttons" if Controls.pad else "keys").get_slice(" / ", 0)


func _near_counter(p: Node3D, i: int) -> bool:
	if i < 0 or i >= cfg.counters.size() or p.in_car or p.dead or p.seat != "" or p.board != null:
		return false
	var c: Dictionary = cfg.counters[i]
	var at := p.global_position
	return absf(at.y - cfg.pad_y) <= 1.8 and absf(at.x - c.x) <= c.half_width and at.z >= c.z - 1.5 and at.z < c.front


func offers_for(p: Node3D) -> Array:
	if absf(p.global_position.z - 5493.0) > 6.0:
		return []
	for i in cfg.counters.size():
		if _near_counter(p, i):
			var c: Dictionary = cfg.counters[i]
			var loc := Vector3(p.global_position.x, cfg.pad_y, c.front)
			var full: bool = main.combat.health_of(p.peer_id) >= main.combat.max_health()
			var effect := "+%s lb" % str(float(c.pounds)) if full else "+%d HP" % c.heal
			return [{"verb": "meal", "thing": str(c.name), "at": loc,
				"label": "%s   %s   %s" % [c.name, effect, _price(c.price)],
				"do": _order.bind(FOOD, i, "")}]
	return []


## Reject the roof, the ends of the islands, moving vehicles and cars across the next aisle.
func bay(v: Node3D) -> int:
	if not is_instance_valid(v) or v.fuel_capacity <= 0 or v.wrecked or v.flooded:
		return -1
	var pos := v.global_position
	if absf(pos.y - cfg.pad_y) > 1.8 or v.linear_velocity.length() > float(cfg.standstill):
		return -1
	if absf(pos.z - float(cfg.canopy_z[0])) > 7.0 and absf(pos.z - float(cfg.canopy_z[1])) > 7.0:
		return -1
	if absf(v.global_basis.z.z) < 0.80 or v.global_basis.y.y < 0.80:
		return -1
	var best := -1
	var distance := INF
	for i in pumps.size():
		var dx := absf(pos.x - pumps[i].x)
		var dz := absf(pos.z - pumps[i].z)
		if dx < 1.45 or dx > 3.65 or dz > 2.41:
			continue
		var d := dx * dx + dz * dz
		if d < distance:
			distance = d
			best = i
	return best


func quote(v: Node3D, action: int) -> Dictionary:
	if action == TYRES:
		return {"amount": 0, "price": int(cfg.tyre_price), "text": "Repair tyres" if v.tyres < 1.0 else "Tyres already good", "ok": v.tyres < 1.0}
	var n: int = v.fuel_capacity - v.fuel_gallons
	if action == SMALL:
		n = mini(n, int(cfg.small_fill))
	return {"amount": n, "price": n * int(cfg.gallon_price), "text": ("Fill tank" if action == FULL else "Short fill") + "  +%d gal" % n if n > 0 else "Tank full", "ok": n > 0}


func press(p: Node) -> bool:
	if _board == null or not _board.visible or not Input.is_action_pressed("handbrake") or p.riding >= 0:
		return false
	var v: Node3D = p.vehicle
	if v != _shown_car or not is_instance_valid(v) or v.driver_id != p.peer_id:
		return false
	if _duration > 0:
		_order(-1, 0, "")
	elif bay(v) == _shown_bay and _shown_bay >= 0:
		_order(_choice, _shown_bay, str(v.name))
	return true


func _order(action: int, index: int, car: String) -> void:
	_serial += 1
	if multiplayer.is_server():
		request(action, index, car, _serial)
	else:
		request.rpc_id(1, action, index, car, _serial)


func _physics_process(dt: float) -> void:
	if not main.in_game or not Net.link_up():
		jobs.clear()
		_board.hide()
		_duration = 0
		return
	if multiplayer.is_server() and not jobs.is_empty():
		_tick_orders(dt)
	if _duration > 0.0:
		_elapsed += dt
		_meter.value = minf(99.0, 100.0 * _elapsed / _duration)
	var select := 0
	if _board.visible and _duration == 0 and not Net.ui_open:
		select = int(Input.is_action_just_pressed("steer_right")) - int(Input.is_action_just_pressed("steer_left"))
	_refresh -= dt
	if _refresh > 0.0 and select == 0:
		return
	_refresh = 0.1
	var p: Node = main.local_player()
	if not is_instance_valid(p) or Net.ui_open or p.dead or p.riding >= 0 or not is_instance_valid(p.vehicle):
		_board.hide()
		return
	var v: Node3D = p.vehicle
	var i := bay(v)
	if i < 0 or v.driver_id != p.peer_id:
		_board.hide()
		return
	if v != _shown_car or i != _shown_bay:
		_choice = TYRES if v.tyres < 1.0 else FULL
	_shown_car = v
	_shown_bay = i
	_choice = posmod(_choice + select, 3)
	var key := "[%s + %s]" % [_key("handbrake"), _key("use")]
	var title := "WALABY'S    /    PUMP %02d     •     %d / %d gal" % [i + 1, v.fuel_gallons, v.fuel_capacity]
	_meter.visible = _duration > 0
	if _meter.visible:
		_label.text = title + "\n" + _caption + "     " + key + " Cancel"
	else:
		var q := quote(v, _choice)
		var price := "   " + _price(q.price) if q.ok else ""
		var choose := "Steer to choose" if Controls.pad else "%s / %s to choose" % [_key("steer_left"), _key("steer_right")]
		_label.text = title + "\n‹  %s%s  ›\n%s     %s Confirm" % [q.text, price, choose, key]
	_board.reset_size()
	_board.show()


func _buyer(peer: int) -> Node:
	var p: Node = main.players.get_node_or_null(str(peer))
	if not is_instance_valid(p) or p.dead or main.combat.is_dead(peer):
		return null
	return p


func _account(peer: int) -> String:
	if main.economy == null:
		return ""
	if not main.economy.on():
		return "free"
	if not main.world_save.keys.has(peer):
		return ""
	var key: String = main.world_save.keys[peer]
	# A visitor's purse cannot be reused by another connection with the same peer id.
	return key if key != "" else "visitor:%d:%d" % [peer, _buyer(peer).get_instance_id()]


func _pay(peer: int, cost: int, why: String, key: String) -> bool:
	if key.is_empty() or key != _account(peer) or not main.economy.charge(key, cost, TILL, why):
		_reply(peer, "Payment declined. Nothing charged.")
		return false
	return true


@rpc("any_peer", "call_remote", "reliable")
func request(action: int, index: int, car: String, serial: int) -> void:
	if not multiplayer.is_server() or not main.in_game or _board == null:
		return
	var peer := Net.sender()
	if serial <= int(_last.get(peer, 0)):
		return
	var p := _buyer(peer)
	if p == null:
		return
	_last[peer] = serial
	if action == -1:
		if jobs.has(peer):
			jobs.erase(peer)
			_reply(peer, "Cancelled. Nothing charged.")
		return
	if jobs.has(peer):
		return
	if action == FOOD:
		if not _near_counter(p, index):
			return
		var c: Dictionary = cfg.counters[index]
		var hp: float = main.combat.health_of(peer)
		var gain := minf(c.heal, main.combat.max_health() - hp)
		if not main.combat.health.has(peer) or not main.world_save.keys.has(peer):
			_reply(peer, "Still joining. Try again in a moment.")
			return
		if not _pay(peer, c.price, c.name, _account(peer)):
			return
		if gain > 0.0:
			main.combat.heal(peer, gain)
			_reply(peer, "%s   +%d HP   •   %s" % [c.name, gain, _price(c.price)])
		else:
			_fed(peer, c.pounds)
			_reply(peer, "%s   +%s lb   •   %s lb gained   •   %s" % [c.name, str(float(c.pounds)), str(_weight[peer]), _price(c.price)])
		return
	if action < FULL or action > TYRES or index < 0 or index >= pumps.size():
		return
	# Find the driver's actual car on the host. Never follow a guest-supplied node path.
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id != peer or str(v.name) != car or bay(v) != index:
			continue
		for job in jobs.values():
			if job.bay == index or job.car == v:
				_reply(peer, "Pump in use. Try the next one.")
				return
		var q := quote(v, action)
		if not q.ok:
			_reply(peer, q.text + ". Nothing charged.")
			return
		var key := _account(peer)
		if key.is_empty() or (main.economy.on() and main.economy.purse(key) < q.price):
			_reply(peer, "Payment declined. Nothing charged.")
			return
		var seconds := 2.0 if action == TYRES else maxf(1.0, float(q.amount) / float(cfg.gallons_per_second))
		jobs[peer] = {"car": v, "bay": index, "action": action, "key": key, "quote": q,
			"from": v.global_position, "start": v.fuel_gallons, "remaining": seconds}
		_reply(peer, "%s   %s" % [q.text, _price(q.price)], seconds)
		return


func _tick_orders(dt: float) -> void:
	for peer: int in jobs.keys():
		var job: Dictionary = jobs[peer]
		var v = job.car
		if not is_instance_valid(v) or _buyer(peer) == null or v.driver_id != peer or bay(v) != job.bay \
				or v.global_position.distance_to(job.from) > 0.65 or v.fuel_gallons != job.start:
			jobs.erase(peer)
			_reply(peer, "Service stopped. Nothing charged.")
			continue
		job.remaining -= dt
		if job.remaining > 0.0:
			continue
		jobs.erase(peer)
		var q: Dictionary = job.quote
		if not quote(v, job.action).ok:
			_reply(peer, "Service no longer needed. Nothing charged.")
			continue
		if not _pay(peer, q.price, q.text, job.key):
			continue
		if job.action == TYRES:
			v.tyres = 1.0
			_reply(peer, "Tyres repaired   •   " + _price(q.price))
		else:
			v.fuel_gallons += int(q.amount)
			_reply(peer, "+%d gal   •   %d / %d gal   •   %s" % [q.amount, v.fuel_gallons, v.fuel_capacity, _price(q.price)])


func _reply(peer: int, text: String, seconds := 0.0) -> void:
	if peer == multiplayer.get_unique_id():
		_show(text, seconds)
	elif multiplayer.get_peers().has(peer):
		_show.rpc_id(peer, text, seconds)


@rpc("authority", "call_remote", "reliable")
func _show(text: String, seconds: float) -> void:
	_refresh = 0.0
	_duration = seconds
	_elapsed = 0.0
	_caption = text
	if seconds <= 0:
		receipt = text
		main.toast("Walaby's   •   " + text)
