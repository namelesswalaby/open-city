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
# A guest's first position can take several frames to reach the host.
var landings := {}
var marks := {}
# A guest gets a new peer id on each visit. Only the host keeps these weak
# references. The world file holds the kind, paint and ownership flag.
var cars := {}
var next_look := {}
var clock := 0.0
var fallback_peer := 0


func _ready() -> void:
	Hooks.on("world_opened", _opened)
	Hooks.on("player_comes_back", _answer)
	Hooks.on("player_left", _left)
	Hooks.on("player_killed", _killed)
	Hooks.on("vehicle_wrecked", _wrecked)
	Hooks.on("vehicle_flooded", _wrecked)


func _opened(info: Dictionary) -> void:
	save = info.save
	main = save.main
	settings = Mods.rules.get(RULE, {})
	records.clear()
	last.clear()
	arriving.clear()
	landings.clear()
	marks.clear()
	cars.clear()
	next_look.clear()
	clock = 0.0
	if not save.joined.is_connected(_joined):
		save.joined.connect(_joined)
		save.saving.connect(_saving)


func _enabled() -> bool:
	return save != null and save.keep and multiplayer.is_server() and bool(Rules.get_value(RULE, true))


func _joined(peer: int, key: String) -> void:
	if key == "":
		return
	records[peer] = save.record(peer)
	marks[peer] = key
	# Fit the new player into the widest gap in the half-second cycle.
	var period := float(settings.look_every)
	var phases := next_look.values().map(func(t): return fposmod(t, period))
	phases.sort()
	var delay := 0.0
	var widest := 0.0
	for i in phases.size():
		var gap: float = phases[(i + 1) % phases.size()] - phases[i]
		if i == phases.size() - 1:
			gap += period
		if gap > widest:
			widest = gap
			delay = fposmod(phases[i] + gap * 0.5 - clock, period)
	next_look[peer] = clock + delay
	# On maps that let a guest in before their mark, home has already asked
	# where they belong. It only moves them for a home answer.
	var p: Node = main.players.get_node_or_null(str(peer))
	if p != null and arriving.has(peer) and main.last_come_back.get("id") == peer \
			and main.last_come_back.get("at") == arriving[peer].at:
		p.teleport.rpc_id(peer, arriving[peer].at)


func _answer(info: Dictionary) -> void:
	if info.why != "join" or info.id == fallback_peer or not _enabled() or info.at != null:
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
	last.erase(peer)
	arriving[peer] = {"at": at, "place": place, "wait": 0.0, "late": false}


func _physics_process(delta: float) -> void:
	if not _enabled() or not main.in_game:
		return
	clock += delta
	for peer in landings.keys():
		if clock >= landings[peer].until:
			landings.erase(peer)
	for p in main.players.get_children():
		if not records.has(p.peer_id) or p.is_queued_for_deletion():
			continue
		if arriving.has(p.peer_id):
			_arrive(p, delta)
		elif clock >= float(next_look[p.peer_id]):
			next_look[p.peer_id] = clock + float(settings.look_every)
			_remember(p)


func _saving(_world: Dictionary) -> void:
	if not _enabled():
		return
	for peer in last:
		_store(peer)


func _left(info: Dictionary) -> void:
	var peer: int = info.id
	if _enabled() and last.has(peer):
		_store(peer)
		save.changed()
	last.erase(peer)
	marks.erase(peer)
	next_look.erase(peer)
	records.erase(peer)
	arriving.erase(peer)
	landings.erase(peer)


func _store(peer: int) -> void:
	var place: Dictionary = last[peer]
	var key: String = marks[peer]
	if cars.has(key):
		var v = cars[key].get_ref()
		if place.car.is_empty():
			cars.erase(key)
		elif is_instance_valid(v) and (v.wrecked or v.flooded or main.home_berth.stood.values().has(v)):
			place.car = {}
			cars.erase(key)
	records[peer]["come_back"] = place


# Combat releases the seats before this signal and forgets the death on
# player_left. Clear both copies now, even between two looks.
func _killed(info: Dictionary) -> void:
	var peer: int = info.id
	if not _enabled() or not records.has(peer):
		return
	arriving.erase(peer)
	last.erase(peer)
	cars.erase(marks[peer])
	if records[peer].erase("come_back"):
		save.changed()


func _wrecked(info: Dictionary) -> void:
	if not _enabled():
		return
	for key in cars.keys():
		if cars[key].get_ref() != info.vehicle:
			continue
		cars.erase(key)
		var peer = marks.find_key(key)
		if last.has(peer):
			last[peer].car = {}
		var place = save.data.players.get(key, {}).get("come_back")
		if place is Dictionary:
			place.car = {}
			save.changed()


func _remember(p: Node) -> void:
	if p.dead or main.combat.is_dead(p.peer_id) or p.held != null or p.aboard != "" or p.board != null:
		return
	if p.stance in ["swim", "dive", "climb", "vault", "fall"]:
		return
	var at: Vector3 = p.global_position
	var car := {}
	var driven: Node = null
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
			if v.driver_id == p.peer_id and v.home_place == "":
				driven = v
				var data: Dictionary = v.get_meta("data", {})
				var def: Dictionary = Mods.defs[v.def_id]
				var paint = data.get("color", def.get("color", ""))
				if v.livery != "":
					paint = def.get("livery", {}).get("paint", paint)
				# Keep the driver's right to the car across changes of peer id.
				# A car stood from a berth also carries its owner's spawned_by.
				var own: bool = v.get_meta("spawned_by", 0) == p.peer_id
				car = {"id": v.def_id, "color": str(paint), "own": own}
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
	var key: String = marks[p.peer_id]
	if driven != null:
		cars[key] = weakref(driven)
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
	if p.in_car:
		arriving.erase(peer)
		return
	var ground = null
	var ready: bool = main.city.ground_ready(at)
	if not ready and main.city.solid_at(p.global_position) and (not p.is_local or p.is_on_floor()):
		# At the edge, a corner of the search can be outside the map forever.
		ground = _floor(p, p.global_position)
		if ground != null and _reserved(p, ground):
			at = ground
			ready = true
	if not ready and ground == null:
		start.wait += delta
		# Keep the city's search centered here if the two-second hold ran out.
		if start.wait >= 2.0:
			start.late = true
			if p.global_position.distance_to(at) > 2.0:
				p.teleport.rpc_id(peer, at)
				start.wait = 0.0
		return
	arriving.erase(peer)
	if ready:
		ground = _landing(p, at)
	if ground == null:
		print("COME BACK: no clear ground, using the usual start")
		fallback_peer = peer
		var fallback: Vector3 = main.come_back_at(peer, "join")
		fallback_peer = 0
		p.teleport.rpc_id(peer, fallback)
		return
	landings[peer] = {"at": ground, "until": clock + float(settings.look_every)}
	if ready and (start.late or ground.distance_to(at) > p.safe_margin or p.global_position.y < ground.y - p.floor_snap_length):
		if not p.is_local:
			p.global_position = ground
		p.teleport.rpc_id(peer, ground)
	var place: Dictionary = start.place
	var weapon = place.get("weapon")
	if weapon is String and main.combat.order.has(weapon) and bool(Rules.get_value("base:weapons", true)):
		_equip.rpc_id(peer, weapon)
	var car = place.get("car")
	if car is Dictionary and car.get("id") is String:
		_park(p, ground, car)


func _landing(p: Node, at: Vector3):
	var ground = _floor(p, at)
	if ground != null and _clear(p, ground):
		return ground
	for distance in [1.0, 2.0]:
		for direction in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
			ground = _floor(p, at + direction * distance)
			if ground != null and _clear(p, ground):
				return ground
	return null


func _reserved(p: Node, at: Vector3) -> bool:
	for peer in landings:
		if peer != p.peer_id and at.distance_to(landings[peer].at) < 1.0:
			return true
	return false


func _clear(p: Node, at: Vector3) -> bool:
	if _reserved(p, at):
		return false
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
	var key: String = marks[p.peer_id]
	var old: Node = null
	if cars.has(key):
		old = cars[key].get_ref()
		if not is_instance_valid(old) or old.is_queued_for_deletion() or old.def_id != car.id:
			cars.erase(key)
			old = null
	if old != null:
		if old.wrecked or old.flooded or old.autopilot or old.driver_id != 0 or old.riders.count(0) != old.riders.size():
			return
		if main.home_berth.stood.values().has(old):
			return
		_mark_car(old, p.peer_id, car)
		if old.global_position.distance_to(at) < float(settings.nearby):
			return
	# Older saves can name a car both here and in the owner's berth.
	var paint := Color.from_string(str(car.get("color", "")), Color.RED)
	for entry in main.home_berth.berths_of(records[p.peer_id]).values():
		if entry.id == car.id and Color.from_string(entry.color, Color.RED) == paint:
			return
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var spot = Vehicle.find_near(space, def, Transform3D(Basis(), at + Vector3.FORWARD), at)
	if spot == null or spot.origin.distance_to(at) > float(settings.nearby):
		return
	if not _dry(space, spot, def):
		return
	if old != null:
		old.global_transform = spot
		old.linear_velocity = Vector3.ZERO
		old.angular_velocity = Vector3.ZERO
		old.sleeping = false
		return
	var data := {"id": car.id, "xform": spot, "transient": true}
	if car.get("color") is String and Color.html_is_valid(car.color):
		data.color = car.color
	var v: Node = main.spawn_entity(data)
	if v != null:
		_mark_car(v, p.peer_id, car)
		cars[key] = weakref(v)


func _mark_car(v: Node, peer: int, car: Dictionary) -> void:
	# Old records have no ownership flag. Only a live car already marked
	# for this player can establish ownership in that case.
	if car.get("own", v.get_meta("spawned_by", 0) == peer) == true:
		v.set_meta("spawned_by", peer)
	else:
		v.remove_meta("spawned_by")
		v.set_meta("taken_by", peer)


# find_near puts the body above the ground. Check the ground itself, including
# the corners, so a few inches of water under the wheels count too.
func _dry(space: PhysicsDirectSpaceState3D, spot: Transform3D, def: Dictionary) -> bool:
	var half := Vehicle._v3(def.get("body"), Vector3(1.8, 0.7, 4.2)) * 0.5
	for corner in [Vector3.ZERO, Vector3.LEFT + Vector3.FORWARD, Vector3.RIGHT + Vector3.FORWARD,
			Vector3.LEFT + Vector3.BACK, Vector3.RIGHT + Vector3.BACK]:
		var top: Vector3 = spot * (corner * half + Vector3.UP * 0.3)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * 4.3))
		if hit.is_empty() or main.city.water_depth_at(hit.position) > 0.0:
			return false
	return true
