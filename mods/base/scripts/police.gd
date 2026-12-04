extends Node
## Police: crimes raise a player's heat, heat brings patrol cars, patrol cars catch you.
## An ordinary script mod. Turn it off with the rule base:police = 0, or turn it up.
##
## What counts as a crime is data: each file in a mod's crimes/ folder names an
## event and how much heat it adds, e.g.
##     { "name": "Vandalism", "event": "prop_broken", "heat": 1.0 }
## The event must say who did it in its "by" field.
##
## A crime file may add "cooldown": seconds during which the same player repeating it adds nothing.
##
## How the police fight is data too: files in a mod's police/ folder, e.g. base's response.json:
##     { "shoot_level": 2, "weapon": "base:pistol", "fire_range": 28, "fire_every": 1.1,
##       "spread": 3.5, "damage": 0.6 }
## From heat level `shoot_level` up, patrol cars with a clear view open fire.
##
## Heat runs 0 to 5. Each whole point is a level; more levels bring more cars.
## Stay away from every patrol car for a while and heat drains. Get boxed in on
## foot or stopped, and you are caught: heat resets and you go back to the start.

const UNIT_ID := "base:police_car"
const BUST_RADIUS := 6.0      # a patrol car this close...
const BUST_TIME := 3.0        # ...for this long catches you
const LOSE_RADIUS := 35.0     # no patrol car within this: heat drains
const GRACE := 8.0            # seconds after a crime before heat can drain
const DRAIN := 0.15           # heat lost per second while out of sight

var heat: Dictionary = {}          # peer id -> heat (host only)
var units: Array = []              # [{node, target, stuck, reverse, idle}]
var stats := {"crimes": 0, "max_level": 0, "units_spawned": 0, "busts": 0, "shots": 0}
var response := {"shoot_level": 2, "weapon": "base:pistol", "fire_range": 28.0, "fire_every": 1.1, "spread": 3.5, "damage": 0.6}
var _crime_at: Dictionary = {}

var _last_crime: Dictionary = {}
var _bust_clock: Dictionary = {}
var _sent: Dictionary = {}
var _tick := 0.0
var _label: Label


func _ready() -> void:
	var crimes: Dictionary = Mods.data("crimes")
	for id in crimes:
		Hooks.on(str(crimes[id].get("event", "")), _on_crime.bind(crimes[id]))
	var files: Dictionary = Mods.data("police")
	for id in files:
		response.merge(files[id], true)
	Hooks.on("player_left", func(info): heat.erase(info.id))
	Hooks.on("player_killed", func(info): heat.erase(info.id))      # dying wipes the slate
	Net.shared_changed.connect(_on_shared)


func level_of(peer: int) -> int:
	return int(floor(float(heat.get(peer, 0.0))))


func _on_crime(info: Dictionary, crime: Dictionary) -> void:
	if not multiplayer.is_server() or float(Rules.get_value("base:police", 1.0)) <= 0.0:
		return
	var by := int(info.get("by", 0))
	if by == 0:
		return
	var key := "%d:%s" % [by, str(crime.get("event", ""))]
	if _now() - float(_crime_at.get(key, -1000.0)) < float(crime.get("cooldown", 0.0)):
		return
	_crime_at[key] = _now()
	heat[by] = minf(5.0, float(heat.get(by, 0.0)) + float(crime.get("heat", 1.0)))
	_last_crime[by] = _now()
	stats["crimes"] += 1
	Hooks.emit("crime_committed", {"by": by, "crime": crime, "heat": heat[by]})


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or not multiplayer.is_server() or not main.get("in_game"):
		return
	var strength := float(Rules.get_value("base:police", 1.0))
	if strength <= 0.0:
		heat.clear()

	for peer in heat.keys():
		var p: Node3D = main.players.get_node_or_null(str(peer))
		if p == null:
			heat.erase(peer)
			continue
		var in_sight := false
		var boxed_in := false
		for u in units:
			if u["target"] == peer and is_instance_valid(u["node"]):
				var d: float = u["node"].global_position.distance_to(p.global_position)
				in_sight = in_sight or d < LOSE_RADIUS
				boxed_in = boxed_in or d < BUST_RADIUS
		if not in_sight and _now() - float(_last_crime.get(peer, 0.0)) > GRACE:
			heat[peer] = float(heat[peer]) - DRAIN * delta
		_bust_clock[peer] = float(_bust_clock.get(peer, 0.0)) + delta if boxed_in and level_of(peer) >= 1 else 0.0
		if _bust_clock[peer] >= BUST_TIME:
			_bust(main, peer, p)
		elif float(heat[peer]) <= 0.0:
			heat.erase(peer)

	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.5
		_manage_units(main, strength)
		_share_levels()
	_drive(main, delta)


func _bust(main: Node, peer: int, p: Node) -> void:
	stats["busts"] += 1
	heat.erase(peer)
	_bust_clock.erase(peer)
	var at: Array = main.map.get("spawn", [0, 1, 6])
	p.teleport.rpc_id(peer, main.ground(Vector3(at[0], at[1], at[2])))
	Modes.announce("Player %d was caught by the police" % peer)
	Hooks.emit("player_busted", {"id": peer})


func _manage_units(main: Node, strength: float) -> void:
	units = units.filter(func(u): return is_instance_valid(u["node"]))
	# Send home any car whose target is no longer wanted.
	for u in units.duplicate():
		if level_of(u["target"]) < 1:
			u["idle"] += 0.5
			if u["idle"] >= 2.0:
				u["node"].queue_free()
				units.erase(u)
	# Refresh each car's route to its target.
	for u in units:
		var quarry: Node3D = main.players.get_node_or_null(str(u["target"]))
		if quarry:
			u["path"] = main.find_path(u["node"].global_position, quarry.global_position)
	if not Mods.defs.has(UNIT_ID):
		return
	for peer in heat:
		var want := int(ceil(level_of(peer) * strength))
		var have := units.filter(func(u): return u["target"] == peer).size()
		stats["max_level"] = maxi(stats["max_level"], level_of(peer))
		if have >= want:
			continue
		var p: Node3D = main.players.get_node_or_null(str(peer))
		if p == null:
			continue
		var at := _arrival_point(main, p.global_position)
		var toward := (p.global_position - at)
		toward.y = 0.0
		if toward.length() < 1.0:
			continue
		var xform := Transform3D(Basis.looking_at(-toward.normalized(), Vector3.UP), main.ground(Vector3(at.x, 0.5, at.z)))
		var node: Node = main.spawn_entity({"id": UNIT_ID, "xform": xform, "transient": true})
		if node:
			node.autopilot = true
			units.append({"node": node, "target": peer, "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array()})
			stats["units_spawned"] += 1


## Where a patrol car turns up: on the road, not on top of the player.
func _arrival_point(main: Node, target: Vector3) -> Vector3:
	var options: Array = main.city.road_points_near(target, 170.0)
	if options.is_empty():
		return target + Vector3(40, 0, 0)
	var best: Vector3 = options[0]
	var best_score := INF
	for o in options:
		var d: float = o.distance_to(target)
		var taken := false
		for u in units:
			if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(o) < 8.0:
				taken = true
		# Prefer the shortest actual drive (around buildings) from a point at least 30 m away.
		var route: PackedVector3Array = main.find_path(o, target)
		var drive := 0.0
		for i in range(1, route.size()):
			drive += route[i - 1].distance_to(route[i])
		if route.size() < 2:
			drive = d * 3.0
		var score := drive if d >= 30.0 else 1000.0 - d
		if taken:
			score += 500.0
		if score < best_score:
			best_score = score
			best = o
	return best


func _drive(main: Node, delta: float) -> void:
	for u in units.duplicate():
		var v = u["node"]
		if not is_instance_valid(v):
			units.erase(u)
			continue
		if v.wrecked:                  # shot to pieces: it stays where it died
			units.erase(u)
			continue
		if v.driver_id != 0:           # someone stole a patrol car
			v.autopilot = false
			v.set_meta("data", {"id": v.def_id, "xform": v.transform})
			units.erase(u)
			Hooks.emit("vehicle_stolen", {"vehicle": v, "by": v.driver_id})
			continue
		var p: Node3D = main.players.get_node_or_null(str(u["target"]))
		if p == null or level_of(u["target"]) < 1:
			v.in_throttle = 0.0
			v.in_steer = 0.0
			v.in_brake = 1.0
			continue
		var here: Vector3 = v.global_position
		var dist := Vector2(p.global_position.x - here.x, p.global_position.z - here.z).length()
		# Open fire on anyone wanted badly enough, when there is a clear view.
		u["fire"] = float(u.get("fire", 1.0)) - delta
		if u["fire"] <= 0.0 and level_of(u["target"]) >= int(response["shoot_level"]) and dist < float(response["fire_range"]):
			u["fire"] = float(response["fire_every"]) * randf_range(0.8, 1.3) if shoot_from(main, v, p) else 0.3
		# Follow the route around buildings: aim at the first corner of it that is a little way ahead.
		var aim: Vector3 = p.global_position
		for pt in u["path"]:
			if Vector2(pt.x - here.x, pt.z - here.z).length() > 5.0:
				aim = pt
				break
		var local: Vector3 = v.global_transform.affine_inverse() * Vector3(aim.x, here.y, aim.z)
		var angle := atan2(local.x, local.z)
		var speed: float = v.linear_velocity.length()
		if u["reverse"] > 0.0:           # backing out after getting stuck
			u["reverse"] -= delta
			v.in_throttle = -0.8
			v.in_steer = -signf(angle)
			v.in_brake = 0.0
			continue
		if dist < 4.5:                   # pulled up next to the target
			v.in_throttle = 0.0
			v.in_steer = 0.0
			v.in_brake = 1.0
			u["stuck"] = 0.0
			continue
		var want := (10.0 + 2.0 * level_of(u["target"])) if absf(angle) < 0.4 else 5.0
		if dist < 12.0:
			want = minf(want, 4.0)
		v.in_steer = clampf(angle * 1.6, -1.0, 1.0)
		v.in_throttle = clampf((want - speed) * 0.6, 0.0, 1.0)
		v.in_brake = 1.0 if speed > want + 2.0 else 0.0
		u["stuck"] = u["stuck"] + delta if speed < 0.5 else 0.0
		if u["stuck"] > 1.5:
			u["stuck"] = 0.0
			u["reverse"] = 1.2


## One shot from a patrol car at a player, if nothing is in the way. Returns true if it fired.
func shoot_from(main: Node, car: Node3D, p: Node3D) -> bool:
	if main.combat.is_dead(p.peer_id):
		return false
	var from: Vector3 = car.global_position + Vector3.UP * 1.5
	var aim: Vector3 = p.global_position + Vector3.UP * (0.6 if p.in_car else 1.0)
	var exclude: Array = [car.get_rid()]
	var q := PhysicsRayQueryParameters3D.create(from, aim)
	q.exclude = exclude
	var hit := car.get_world_3d().direct_space_state.intersect_ray(q)
	if hit and hit.collider != p and hit.collider.get("driver_id") != p.peer_id:
		return false
	main.combat.shoot(str(response["weapon"]), from, aim, 0, exclude, float(response["spread"]), float(response["damage"]))
	stats["shots"] += 1
	return true


func _share_levels() -> void:
	var levels: Dictionary = {}
	for peer in heat:
		if level_of(peer) >= 1:
			levels[peer] = level_of(peer)
	if levels != _sent:
		_sent = levels.duplicate()
		Net.share("heat", levels)
		Hooks.emit("heat_changed", {"levels": levels})


## Runs on every player's machine: show this player's own heat.
func _on_shared(key: String, value) -> void:
	if key != "heat":
		return
	var main := get_tree().current_scene
	if main == null or main.get("hud") == null:
		return
	if _label == null:
		_label = Label.new()
		_label.position = Vector2(12, 64)
		_label.add_theme_color_override("font_color", Color(1, 0.5, 0.4))
		_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		main.hud.add_child(_label)
	var mine := int(value.get(multiplayer.get_unique_id(), 0))
	_label.text = "HEAT %d / 5" % mine if mine > 0 else ""


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
