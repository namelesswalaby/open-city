extends Node
## One host, one borrowed spot at the curb. Once traffic takes the car it owns its cleanup.
const Square := preload("res://core/square.gd")

var conf: Dictionary
var amb: Node
var chases: Node
var people: Node
var wait := 0.0
var car: Node3D
var walker: Node3D
var door := Vector3.ZERO
var age := 0.0
var looking := 0.0
var origin := Vector3.ZERO
var retry := 0.0
var attempts := 0
var entries := 0
var sent := 0
var worst_us := 0
var counts := {"poll": 0, "room": 0, "chance": 0, "walkers": 0, "person": 0, "traits": 0, "mood": 0,
	"road": 0, "view": 0, "space": 0, "both": 0, "near": 0, "watched": 0}
var spawn_us := 0
var sampling := false
var samples := {}
var scans := 0
var watching := false
var args := OS.get_cmdline_user_args()


func _ready() -> void:
	conf = Mods.data_by_id("people").get("base:car_theft", {}).duplicate()
	wait = float(conf.get("every", 0))
	Hooks.on("vehicle_entered", _claimed)
	Hooks.on("vehicle_boarded", _claimed)
	Hooks.on("vehicle_crashed", _claimed)


func _physics_process(delta: float) -> void:
	if not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true:
		return
	if amb == null:
		amb = Hooks.get_node_or_null("base_ambient")
		chases = Hooks.get_node_or_null("base_chases")
		people = Hooks.get_node_or_null("base_people")
		if amb == null or chases == null or people == null:
			set_physics_process(false)
			return
	var began := Time.get_ticks_usec()
	_step(main, delta)
	worst_us = maxi(worst_us, Time.get_ticks_usec() - began)


func _room() -> bool:
	return conf.get("on", false) and int(conf.most) > 0 and chases._on() and chases.chases.size() < int(chases.conf.most) \
		and Rules.get_value("base:pedestrians", 0) > 0 and Rules.get_value("base:traffic", 0) > 0 \
		and amb.cars.size() < int(amb.stats.get("cars_wanted", 0))


func _step(main: Node, delta: float) -> void:
	wait -= delta
	if not is_instance_valid(car) or car.is_queued_for_deletion():
		if is_instance_valid(walker):
			_cancel()
		car = null
		walker = null
		if wait <= 0.0 and not conf.is_empty():
			wait = float(conf.every)
			counts.poll += 1
			if not _room():
				counts.room += 1
			elif randf() >= float(conf.chance):
				counts.chance += 1
			else:
				scans += 1
				_pick(main)
				return
			# Measure the missed searches without changing the roll or the game.
			if args.has("--carthief-rate"):
				if samples.is_empty():
					samples = counts.duplicate()
					for key in samples:
						samples[key] = 0
				var actual := counts
				counts = samples
				sampling = true
				_pick(main)
				sampling = false
				counts = actual
		return
	age += delta
	if car.driver_id != 0 or car.riders.count(0) != car.riders.size():
		_release()
	elif car.autopilot:
		_dispatch(delta)
	elif car.health < car.full_health or car._bumped_by != 0:
		_release()
	elif is_instance_valid(walker):
		watching = watching and amb._in_view(main, door) <= 60.0
		_approach(main, delta)
	elif age >= float(conf.park_secs) and amb._in_view(main, car.global_position) == INF:
		car.queue_free()
		_release()


func _free(n: Node) -> bool:
	return not n.is_queued_for_deletion() and not n.dead and not n.freeze and not n.downed and n.knocked <= 0.0 \
		and not n.legless and not n.staggering and n.health >= n.full_health and n.bleed <= 0.0 \
		and n.scared <= 0.0 and n.angry <= 0.0 and n.holder == 0 and n.party == "" and n.errand.is_empty() \
		and not n.one_way and n.seat == "" and n.aboard == "" and n.hands_up <= 0.0 and not n.sitting and not n.arrived


func _pick(main: Node) -> void:
	for row in amb.walkers:
		counts.walkers += 1
		var n: Node3D = row.node
		if not is_instance_valid(n) or n.def_id != "base:pedestrian" or row.get("who", 0) != 0 or people.cast.has(n.person):
			counts.person += 1
			continue
		if not _free(n) or n.breaking != "" or n.watching > 0.0 or n.pose != "" or n.path.is_empty():
			counts.person += 1
			continue
		var traits: Array = n.traits()
		if traits.has("brave") and traits.has("opportunist"):
			counts.both += 1
		if (n.mood if n.mood_on else n.mood_base) > float(conf.mood_at_most):
			counts.mood += 1
			continue
		if not traits.has("brave") or not traits.has("opportunist"):
			counts.traits += 1
			continue
		if _park(main, n):
			return


func _park(main: Node, n: Node3D) -> bool:
	var city: Node = main.city
	var sedan: Dictionary = Mods.defs["base:sedan"]
	var half := float(sedan.body[0]) * 0.5
	var out := half + float(conf.door_gap_m)
	var at := n.global_position
	var reason := "road"
	# The road index measures from the middle of each stretch.
	for seg in city.road_segments_near([at], city.cell_size):
		if city.is_way(seg[0], seg[1]):
			continue
		var a: Vector3 = city.corner_pos(seg[0])
		var b: Vector3 = city.corner_pos(seg[1])
		var along := ((b - a) * Vector3(1, 0, 1)).normalized()
		var right := along.cross(Vector3.UP)
		var offset := (at - a).dot(right)
		if absf(offset) < Square.ROAD_HALF or absf(offset) > Square.ROAD_HALF + float(conf.ahead_m):
			continue
		if offset < 0.0:
			along = -along
			right = -right
		var past := (at - a).dot((b - a).normalized())
		var margin := Square.ROAD_HALF + float(conf.ahead_m)
		if past < margin or past > a.distance_to(b) - margin:
			continue
		var spot := at - right * (absf(offset) - Square.ROAD_HALF + half + float(conf.kerb_gap_m)) + along * float(conf.ahead_m)
		spot.y = city.height(spot.x, spot.z) + 0.08
		var target := spot + right * out + along * float(sedan.driver.seat[2])
		if at.distance_to(target) > float(conf.door_m) or not city.is_live(city.cell_of(spot)) or not city.ground_ready(spot):
			continue
		if amb._road_at(city, spot, along).is_empty():
			continue
		reason = "space"
		if not amb._space_is_clear(spot, float(conf.ahead_m)):
			continue
		if amb._in_view(main, spot) != INF:
			reason = "view"
			continue
		if not _clear(n, spot, target, along):
			continue
		if sampling:
			counts.near += 1
			return false
		var xform := Transform3D(Basis.looking_at(-along), spot)
		origin = spot
		var began := Time.get_ticks_usec()
		car = main.spawn_entity({"id": "base:sedan", "xform": xform, "transient": true})
		spawn_us = maxi(spawn_us, Time.get_ticks_usec() - began)
		if car == null:
			return false
		walker = n
		door = target
		watching = true
		age = 0.0
		looking = 0.0
		wait = float(conf.cooldown)
		attempts += 1
		n.start_break({"do": "go_to", "to": door, "near": conf.reach_m,
			"secs": float(conf.walk_secs) + float(conf.look_secs) + 1.0})
		return true
	counts[reason] += 1
	return false


func _clear(n: Node3D, spot: Vector3, target: Vector3, along: Vector3) -> bool:
	var space := n.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	var size: Array = Mods.defs["base:sedan"].body
	box.size = Vector3(size[0], size[1], size[2])
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = box
	query.transform = Transform3D(Basis.looking_at(-along), spot + Vector3.UP * box.size.y)
	if not space.intersect_shape(query, 1).is_empty():
		return false
	var ray := PhysicsRayQueryParameters3D.create(n.global_position, target + Vector3.UP, 0xFFFFFFFF, [n.get_rid()])
	if not space.intersect_ray(ray).is_empty():
		return false
	ray.from = spot + Vector3.UP
	ray.to = ray.from + along * float(conf.ahead_m)
	return space.intersect_ray(ray).is_empty()


func _approach(main: Node, delta: float) -> void:
	if walker.breaking != "go_to" or not _free(walker) or not _room() or car.freeze or car.wrecked or car.flooded \
			or car.global_position.distance_to(origin) > float(conf.reach_m):
		_cancel()
		return
	if ((walker.global_position - door) * Vector3(1, 0, 1)).length() > float(conf.reach_m):
		looking = 0.0
		if age > float(conf.walk_secs):
			_cancel()
		return
	looking += delta
	var turn := deg_to_rad(float(conf.glance_degrees))
	var face := car.global_position - walker.global_position
	var angle := atan2(face.x, face.z) + (turn if looking < float(conf.look_secs) * 0.5 else -turn)
	walker.angular_velocity.y = wrapf(angle - walker.rotation.y, -PI, PI) * 8.0
	if looking >= float(conf.look_secs):
		_enter(main.city)


func _enter(city: Node) -> void:
	var road: Array = amb._road_at(city, car.global_position, car.global_basis.z)
	if road.is_empty() or not city.ground_ready(car.global_position):
		_cancel()
		return
	var seen := _seen()
	for row in amb.walkers:
		if row.node == walker:
			amb.walkers.erase(row)
			break
	walker.queue_free()
	walker = null
	car.autopilot = true
	car.seat_left = false
	origin = car.global_position
	var traffic := {"node": car, "a": road[0], "b": road[1], "lane": road[2], "from": origin,
		"born": Time.get_ticks_msec(), "side": 1.0, "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0}
	traffic["next"] = amb._next_for(city, traffic)
	traffic.merge(amb._new_driver(car))
	traffic["temper"] = 0.0
	amb.cars.append(traffic)
	entries += 1
	var main := get_tree().current_scene
	if main.local_player().global_position.distance_to(door) <= 60.0:
		counts.near += 1
	if watching:
		counts.watched += 1
	age = 0.0
	retry = float(conf.call_secs)
	if not seen:
		_release()


func _seen() -> bool:
	if args.has("--carthief-break=unseen"):
		return false
	var space := car.get_world_3d().direct_space_state
	for n in get_tree().get_nodes_in_group("npcs"):
		if n == walker or n.dead or n.freeze or n.knocked > 0.0 or n.downed or n.is_queued_for_deletion():
			continue
		if n.global_position.distance_to(door) > float(conf.witness_m):
			continue
		var skip := [n.get_rid(), walker.get_rid(), car.get_rid()]
		var ray := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 1.5, door + Vector3.UP * 0.9, 0xFFFFFFFF, skip)
		if args.has("--carthief-break=wall") or space.intersect_ray(ray).is_empty():
			return true
	return false


func _dispatch(delta: float) -> void:
	retry -= delta
	if age > float(conf.dispatch_secs) or car.wrecked or chases._traffic_of(car) == null:
		_release()
	elif retry <= 0.0 and origin.distance_to(car.global_position) >= float(conf.head_start_m):
		retry = float(conf.retry_secs)
		if chases._on() and chases.chases.size() < int(chases.conf.most) and chases.start_on(car, "car"):
			sent += 1
			_release()


func _claimed(info: Dictionary) -> void:
	if is_instance_valid(car) and info.vehicle == car and not car.autopilot:
		_release()


func _cancel() -> void:
	if is_instance_valid(walker) and walker.breaking == "go_to":
		walker.end_break()
	walker = null


func _release() -> void:
	_cancel()
	car = null
