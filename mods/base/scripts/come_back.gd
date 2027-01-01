extends Node
## The host remembers the last solid footing for each resident. A guest's mark is
## released before player_left, so keep the record itself until that signal.

const Vehicle := preload("res://core/vehicle.gd")
const Lift := preload("res://core/blocks/lift.gd")
const RULE := "base:come_back"

var main: Node
var save: Node
var settings: Dictionary
var records := {}
var last := {}
var arriving := {}
var until_look := 0.0


func _ready() -> void:
	Hooks.on("world_opened", _opened)
	Hooks.on("player_comes_back", _answer)
	Hooks.on("player_left", _left)


func _opened(info: Dictionary) -> void:
	save = info.save
	main = save.main
	settings = Mods.rules.get(RULE, {})
	records.clear()
	last.clear()
	arriving.clear()
	if not save.joined.is_connected(_joined):
		save.joined.connect(_joined)
		save.saving.connect(_saving)


func _enabled() -> bool:
	return save != null and save.keep and multiplayer.is_server() and bool(Rules.get_value(RULE, true))


func _joined(peer: int, key: String) -> void:
	if key == "":
		return
	records[peer] = save.record(peer)
	# On maps that let a guest in before their mark, home has already asked
	# where they belong. It only moves them for a home answer.
	var p: Node = main.players.get_node_or_null(str(peer))
	if p != null and arriving.has(peer) and main.last_come_back.get("at") == arriving[peer].at:
		p.teleport.rpc_id(peer, arriving[peer].at)


func _answer(info: Dictionary) -> void:
	if info.why != "join" or not _enabled() or info.at != null:
		return
	var peer: int = info.id
	var record: Dictionary = save.record(peer)
	var place = record.get("come_back")
	if not place is Dictionary:
		return
	var coords = place.get("at")
	if not coords is Array or coords.size() != 3 or not coords.all(func(n): return n is float or n is int):
		print("COME BACK: invalid place, using the usual start")
		return
	var at := Vector3(coords[0], coords[1], coords[2])
	if not Net.finite(at, main.TELEPORT_EDGE) or not main.city.in_map(main.city.cell_of(at)):
		print("COME BACK: outside the map, using the usual start")
		return
	if main.city.water_depth_at(at) > 0.0:
		print("COME BACK: underwater, using the usual start")
		return
	info.at = at
	arriving[peer] = {"at": at, "place": place, "wait": 0.0}


func _physics_process(delta: float) -> void:
	if not _enabled() or not main.in_game:
		return
	# Looking means going through every vehicle and loose thing for each player: now and then is enough.
	until_look -= delta
	var look := until_look <= 0.0
	if look:
		until_look = float(settings.look_every)
	for p in main.players.get_children():
		if not records.has(p.peer_id):
			continue
		if arriving.has(p.peer_id):
			_arrive(p, delta)
		elif look:
			_remember(p)


func _saving(_world: Dictionary) -> void:
	if not _enabled():
		return
	for peer in last:
		records[peer]["come_back"] = last[peer]


func _left(info: Dictionary) -> void:
	var peer: int = info.id
	if _enabled() and last.has(peer):
		records[peer]["come_back"] = last[peer]
		save.changed()
	last.erase(peer)
	records.erase(peer)
	arriving.erase(peer)


func _remember(p: Node) -> void:
	if p.dead or main.combat.is_dead(p.peer_id) or p.held != null or p.aboard != "" or p.board != null:
		return
	if p.stance in ["swim", "dive", "climb", "vault", "fall"]:
		return
	var at: Vector3 = p.global_position
	var car := {}
	var seated := false
	if p.in_car:
		# The host knows the seats even when the guest alone has a vehicle reference.
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.driver_id != p.peer_id and v.seat_of(p.peer_id) < 0:
				continue
			if not v.fly.is_empty() or not v.boat.is_empty() or v.wrecked or v.flooded:
				return
			at = v.global_position
			seated = true
			if v.driver_id == p.peer_id:
				var data: Dictionary = v.get_meta("data", {})
				var def: Dictionary = Mods.defs[v.def_id]
				var paint = data.get("color", def.get("color", ""))
				if v.livery != "":
					paint = def.get("livery", {}).get("paint", paint)
				car = {"id": v.def_id, "color": str(paint)}
			break
		if not seated:
			return
	else:
		if p.is_local and not p.is_on_floor():
			return
		for e in main.entities.get_children():
			if e.get("holder") == p.peer_id or e.get("rider") == p.peer_id:
				return
	if not Net.finite(at, main.TELEPORT_EDGE) or not main.city.in_map(main.city.cell_of(at)) or not main.city.solid_at(at):
		return
	var ground = _floor(p, at)
	if ground == null:
		return
	last[p.peer_id] = {"at": [ground.x, ground.y, ground.z], "weapon": p.weapon, "car": car}


func _floor(p: Node, at: Vector3):
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP * p.floor_snap_length,
		at - Vector3.UP * (float(settings.car_drop) if p.in_car else p.floor_snap_length), 1, [p.get_rid()])
	var hit := space.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y < cos(p.floor_max_angle):
		return null
	var body = hit.collider
	if not body is StaticBody3D or body.get_parent() is Lift:
		return null
	if main.city.water_depth_at(hit.position) > 0.0:
		return null
	return hit.position


func _arrive(p: Node, delta: float) -> void:
	var peer: int = p.peer_id
	var start: Dictionary = arriving[peer]
	var at: Vector3 = start.at
	start.wait += delta
	if not main.city.ground_ready(at) and start.wait < float(settings.wait_seconds):
		return
	arriving.erase(peer)
	var ground = _floor(p, at)
	if ground == null or not _clear(p, ground):
		print("COME BACK: no clear ground, using the usual start")
		records[peer].erase("come_back")
		var fallback: Vector3 = main.come_back_at(peer, "join")
		p.teleport.rpc_id(peer, fallback)
		return
	var place: Dictionary = start.place
	var weapon = place.get("weapon")
	if weapon is String and main.combat.order.has(weapon) and bool(Rules.get_value("base:weapons", true)):
		_equip.rpc_id(peer, weapon)
	var car = place.get("car")
	if car is Dictionary and car.get("id") is String:
		_park(p, ground, car)


func _clear(p: Node, at: Vector3) -> bool:
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = p.col.shape
	q.transform = Transform3D(Basis(), at + p.col.position + Vector3.UP * p.safe_margin)
	q.exclude = [p.get_rid()]
	return space.intersect_shape(q, 1).is_empty()


@rpc("authority", "call_local", "reliable")
func _equip(weapon: String) -> void:
	var p: Node = get_tree().current_scene.local_player()
	if p != null and not p.dead and p.weapon == "":
		p.weapon = weapon


func _park(p: Node, at: Vector3, car: Dictionary) -> void:
	var def: Dictionary = Mods.defs.get(car.id, {})
	if def.get("kind") != "vehicle" or def.has("flight") or def.has("boat"):
		return
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.def_id == car.id and v.global_position.distance_to(at) < float(settings.nearby):
			return
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var spot = Vehicle.find_near(space, def, Transform3D(Basis(), at + Vector3.FORWARD), at)
	if spot == null or spot.origin.distance_to(at) > float(settings.nearby):
		return
	var data := {"id": car.id, "xform": spot, "transient": true}
	if car.get("color") is String and Color.html_is_valid(car.color):
		data.color = car.color
	main.spawn_entity(data)
