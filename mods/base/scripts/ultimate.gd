extends Node
## Pickup disc practice at one occupied sports ground. The city owns the
## residents, their movement and the population limit. Only the host decides
## a catch. Guests draw one local disc from the latest reliable release.
const Errand := preload("res://core/street_errand.gd")
const Flight := preload("res://core/disc_flight.gd")
const KEY := "base:disc_practice"

var cfg: Dictionary
var pair: Array[Node3D] = []
var goals: Array[Vector3] = []
var center := Vector3.ZERO
var cell: Vector2i
var phase := ""
var left := 0.0
var holder := 0
var passes := 0
var serial := 0
var shot: Dictionary = {}
var age := 0.0
var hand_before: Vector3
var probe := PhysicsShapeQueryParameters3D.new()
var dropped_at: Vector3
var lane_timer := 0.0
var disc: MeshInstance3D
var view: Dictionary = {}
var view_age := 0.0


func _ready() -> void:
	cfg = Mods.data("sports").get("base:ultimate", {})
	if cfg.is_empty():
		set_physics_process(false)
		return
	var sphere := SphereShape3D.new()
	sphere.radius = cfg.radius
	probe.shape = sphere
	Net.shared_changed.connect(_receive)
	_receive(KEY, Net.shared.get(KEY, {}))


## Called at the ordinary population count, twice a second on the host.
func invite(main: Node, walkers: Array, ctx: Dictionary, batch: int) -> void:
	if cfg.is_empty() or main.map_id != "base:region" or phase == "rest":
		return
	var city = main.city
	if phase != "":
		if not city.is_loaded(cell) or not ctx.anchors.any(func(a): return a.distance_to(center) <= cfg.range):
			_end(true)
		return
	var best := float(cfg.range)
	var loop: Array = []
	for route in ctx.loops:
		if route.is_empty():
			continue
		var k: Vector2i = city.cell_of(route[0])
		if city.cells.get(k, {}).get("block_id") != cfg.ground or not city.is_loaded(k):
			continue
		var at: Vector3 = city.origin(k)
		for a: Vector3 in ctx.anchors:
			var distance := a.distance_to(at)
			if distance < best:
				best = distance
				center = at
				cell = k
				loop = route
	if loop.is_empty():
		return
	var candidates: Array[Node3D] = []
	for w in walkers:
		var p: Node3D = w.node
		if not is_instance_valid(p) or p.is_queued_for_deletion() or city.cell_of(p.global_position) != cell:
			continue
		if not p.one_way and not p.arrived and not p.sitting and p.pose == "" and Errand.free_for(p) and _able(p):
			candidates.append(p)
	var spots: Array[Vector3] = []
	for offset in cfg.spots:
		spots.append(center + Vector3(offset[0], 0, offset[1]))
	if candidates.size() < 2:
		if batch == 0:
			return
		# Ask the normal batch for at most the missing walkers. Do not put
		# somebody into a vehicle, another pedestrian or the player's view.
		var open: Array = []
		for spot in spots:
			if open.size() >= mini(batch, 2 - candidates.size()):
				break
			if not candidates.any(func(p): return p.global_position.distance_to(spot) < 3.0) and _clear(main, spot):
				open.append(spot)
		ctx["practice"] = {"spots": open, "loop": loop}
		return
	for spot in spots:
		candidates.sort_custom(func(a, b): return a.global_position.distance_squared_to(spot) < b.global_position.distance_squared_to(spot))
		var p: Node3D = candidates.pop_front()
		if Errand.road_between(p, spot) or not Errand.join_activity(p, KEY, spot, cfg.assemble + cfg.passes * (cfg.hold + 4.0)):
			_end(true)
			return
		pair.append(p)
		goals.append(spot)
	phase = "meet"
	left = cfg.assemble
	holder = 0
	passes = 0


func _clear(main: Node, spot: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var shape := SphereShape3D.new()
	shape.radius = 0.8
	q.shape = shape
	q.transform = Transform3D(Basis.IDENTITY, spot + Vector3.UP)
	return main.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _able(p: Node3D) -> bool:
	return not p.limp and not p.freeze and not p._umbrella_held and p.drawn == "" \
		and (p.figure == null or (p.figure.parts.has("forearm_l") and not is_instance_valid(p.figure.held)))


func _end(interrupted: bool) -> void:
	for p in pair:
		if is_instance_valid(p) and not p.is_queued_for_deletion():
			Errand.leave_activity(p, KEY, interrupted)
	pair.clear()
	goals.clear()
	phase = "rest"
	left = cfg.rest
	shot = {}
	Net.share(KEY, {})


func _hand(p: Node3D) -> Vector3:
	if p.figure != null:
		# The right hand can have a walking cane built into its street outfit.
		var arm: Node3D = p.figure.parts.get("forearm_l")
		if is_instance_valid(arm):
			return arm.global_transform * p.figure.hand()
	return p.global_position + Vector3.UP * 0.4 + p.global_basis.z * 0.5


func _direct(i: int, pose: String) -> void:
	Errand.direct_activity(pair[i], KEY, goals[i], pair[1 - i].global_position, pose)


func _hold() -> void:
	phase = "hold"
	left = cfg.hold
	_direct(holder, "disc_set")
	_direct(1 - holder, "")
	Net.share(KEY, {"holder": str(pair[holder].name), "serial": serial, "center": center})


func _release() -> void:
	var giver := pair[holder]
	var runner := pair[1 - holder]
	var start := _hand(giver)
	var duration := start.distance_to(runner.global_position) / float(cfg.speed)
	var velocity: Vector3 = runner.linear_velocity.slide(Vector3.UP)
	var remaining := (goals[1 - holder] - runner.global_position).slide(Vector3.UP)
	var lead := (velocity * duration).limit_length(remaining.length())
	hand_before = _hand(runner)
	serial += 1
	age = 0.0
	phase = "flight"
	shot = {"serial": serial, "start": start, "target": hand_before + lead, "duration": maxf(0.3, duration), "arc": cfg.arc, "center": center}
	probe.exclude = [giver.get_rid(), runner.get_rid()]
	Net.share(KEY, shot)


func _fly(dt: float) -> void:
	var a := Flight.position_at(shot, age)
	age += dt
	var b := Flight.position_at(shot, age)
	var hand := _hand(pair[1 - holder])
	var catch_at := Flight.reach_time(a, b, hand_before, hand, cfg.reach)
	hand_before = hand
	var block_at := Flight.blocked_at(pair[holder].get_world_3d().direct_space_state, probe, a, b)
	if block_at < INF and block_at <= catch_at:
		# Leave it on the thrower's side. A brief obstruction needn't send
		# both people home, but neither should walk through a parked car.
		dropped_at = a.lerp(b, block_at) - a.direction_to(b) * 0.35
		dropped_at.y = center.y + 0.05
		phase = "blocked"
		left = cfg.wait_for_lane
		lane_timer = 0.5
		_direct(0, "")
		_direct(1, "")
		Net.share(KEY, {"down": dropped_at, "serial": serial, "center": center})
	elif catch_at < INF:
		holder = 1 - holder
		passes += 1
		_hold()
	elif age >= shot.duration * 1.7 or b.y < center.y:
		_end(true)
	elif age > 0.36 and pair[holder].pose == "disc_throw":
		_direct(holder, "")


func _physics_process(dt: float) -> void:
	var main := get_tree().current_scene
	if not is_instance_valid(main) or not main.get("in_game") or main.get("map_id") != "base:region" or not Net.link_up():
		return
	if multiplayer.is_server():
		_step(dt)
	_show_disc(main, dt)


func _step(dt: float) -> void:
	if phase == "":
		return
	left -= dt
	if phase == "rest":
		if left <= 0.0:
			phase = ""
		return
	for p in pair:
		if not is_instance_valid(p) or p.is_queued_for_deletion() or p._err.get("activity") != KEY or not _able(p) or Errand.busy(p) != "":
			_end(true)
			return
	match phase:
		"blocked":
			lane_timer -= dt
			if left <= 0.0:
				_end(true)
			elif lane_timer <= 0.0:
				lane_timer = 0.5
				var space := pair[holder].get_world_3d().direct_space_state
				if Flight.blocked_at(space, probe, pair[0].global_position, pair[1].global_position) == INF:
					phase = "retrieve"
					left = cfg.retrieve
					Errand.direct_activity(pair[holder], KEY, dropped_at, dropped_at, "")
		"retrieve":
			if left <= 0.0:
				_end(true)
			elif (pair[holder].global_position - dropped_at).slide(Vector3.UP).length() < 0.55:
				phase = "meet"
				left = cfg.retrieve
				_direct(holder, "disc_set")
				Net.share(KEY, {"holder": str(pair[holder].name), "serial": serial, "center": center})
		"meet":
			if left <= 0.0:
				_end(true)
				return
			for i in 2:
				_direct(i, "disc_set" if i == holder and view.has("holder") else "")
				if (pair[i].global_position - goals[i]).slide(Vector3.UP).length() > 0.55:
					return
			_hold()
		"hold":
			if passes == int(cfg.passes):
				if left <= 0.0:
					_end(false)
				return
			if left <= 0.0:
				# First throw from rest, then lead alternate cuts across the grass.
				var receiver := 1 - holder
				if passes > 0:
					goals[receiver].z = center.z + cfg.spots[receiver][1] + cfg.cut * (1 if passes % 4 in [1, 2] else -1)
				_direct(receiver, "disc_catch")
				phase = "windup"
				left = 0.65
		"windup":
			if left < 0.2:
				_direct(holder, "disc_throw")
			if left <= 0.0:
				_release()
		"flight":
			_fly(dt)


func _receive(key: String, value) -> void:
	if key != KEY:
		return
	view = value
	view_age = 0.0
	if is_instance_valid(disc):
		disc.visible = false
	if view.is_empty():
		var main := get_tree().current_scene
		if main != null and main.get("map_view") != null:
			main.map_view.extra_places.erase(KEY)


func _show_disc(main: Node, dt: float) -> void:
	if view.is_empty():
		return
	view_age += dt
	var me = main.local_player()
	if me == null or me.global_position.distance_to(view.center) > cfg.range + 10.0:
		if is_instance_valid(disc):
			disc.hide()
		main.map_view.extra_places.erase(KEY)
		return
	if not is_instance_valid(disc):
		disc = _make_disc()
		add_child(disc)
	if not main.map_view.extra_places.has(KEY):
		main.map_view.extra_places[KEY] = {"name": "Disc practice", "at": [view.center.x, view.center.z], "kind": "sport"}
	if view.has("down"):
		disc.global_position = view.down
		disc.rotation = Vector3.ZERO
	elif view.has("holder"):
		var p := Net.child_named(main.entities, view.holder) as Node3D
		if p == null:
			disc.hide()
			return
		disc.global_position = _hand(p)
		disc.rotation = Vector3.ZERO
	else:
		disc.global_position = Flight.position_at(view, minf(view_age, view.duration * 1.7))
		disc.rotation = Vector3(0.14, view_age * cfg.spin, 0.0)
	disc.show()


func _make_disc() -> MeshInstance3D:
	var body := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = cfg.radius
	mesh.top_radius = cfg.radius * 0.88
	mesh.height = cfg.radius * 0.26
	mesh.radial_segments = 24
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(cfg.color)
	mesh.material = mat
	body.mesh = mesh
	var rim := MeshInstance3D.new()
	var ring := TorusMesh.new()
	ring.outer_radius = cfg.radius
	ring.inner_radius = cfg.radius * 0.84
	ring.rings = 24
	ring.ring_segments = 6
	var trim := StandardMaterial3D.new()
	trim.albedo_color = Color(cfg.rim)
	ring.material = trim
	rim.mesh = ring
	body.add_child(rim)
	rim.position.y = mesh.height * 0.32
	return body
