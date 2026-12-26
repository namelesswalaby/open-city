extends Node
## A boat that keeps a timetable on a river: every file in a mod's river_lines/ folder is one line
## (mods/base/river_lines/README.md). Its boats are always somewhere on their round by the game's clock;
## one is only really there while a player is near it, as the buses are. The host's: a boat is an ordinary
## vehicle, so every guest sees it, and anybody may take a seat in it (B). Whoever takes its wheel has a
## boat of their own: the line lets it go.
##
## A boat of the line is moved along its run by its own way over the water, not steered by its rudder: it
## floats and is stopped by what it meets (it waits there, and goes on when the way is clear).

const Events := preload("res://core/events.gd")
const EVERY := 0.5
const NEAR := 240.0
const GONE := 420.0
const LEAD := 2.0                 # m it may lie behind its place on the run before the place waits for it

var lines: Dictionary = {}       # id -> {"def", "points" (closed run), "at" (metres along to each), "length", "stops"}
var out: Dictionary = {}         # "id:n" -> {"node", "s" (metres along), "line", "stood" (stop index it stands at, or -1), "until"}
var lost: Dictionary = {}        # "id:n" -> hours since the world began at which that boat's round comes again
var _made := false
var _left := 0.0


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	if not _made:
		_made = true
		for id in Mods.data("river_lines"):
			_learn(main, id, Mods.data("river_lines")[id])
	for key in out:
		_move(main, out[key], delta)
	_left -= delta
	if _left <= 0.0 and not lines.is_empty():
		_left = EVERY
		look(main)


func _learn(main: Node, id: String, def: Dictionary) -> void:
	if str(def.get("map", "")) != str(main.map_id):
		return
	var points: Array = (def["run"] as Array).map(func(p): return Vector2(float(p[0]), float(p[1])))
	var at: Array = [0.0]
	for i in points.size():
		at.append(float(at[-1]) + (points[i] as Vector2).distance_to(points[(i + 1) % points.size()]))
	lines[id] = {"id": id, "def": def, "points": points, "at": at, "length": float(at[-1])}
	var stops: Array = def.get("stops", [])
	stops.sort_custom(func(a, b): return int(a["point"]) < int(b["point"]))
	lines[id]["stops"] = stops


## Hours of the game's clock in a second of play (the rule base:day_length: minutes to a day).
static func hours_a_second() -> float:
	var minutes := float(Rules.get_value("base:day_length", 60.0))
	return 24.0 / ((minutes if minutes > 0.0 else 60.0) * 60.0)      # (a clock that stands: as if it went at its usual pace)


## How long a line's round is, in hours: long enough for its run and its stands, and a whole share of a day.
func round_hours(l: Dictionary) -> float:
	var need: float = l["length"] / float(l["def"]["speed"]) * hours_a_second()
	for s in l["stops"]:
		need += float(s.get("stands", 0.1))
	for h in [1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0]:
		if h >= need and fmod(h, float(l["def"].get("every", 1.0))) < 0.001:
			return h
	return 24.0


## Where a boat `t` hours after it left its first stop is: [metres along, the stop it stands at or -1].
func place_at(l: Dictionary, t: float) -> Array:
	var stops: Array = l["stops"]
	var stands := 0.0
	for s in stops:
		stands += float(s.get("stands", 0.1))
	var pace: float = l["length"] / maxf(0.1, round_hours(l) - stands)       # metres an hour of the clock (slower than its best: it slows for bends and stops)
	for i in stops.size():
		var from: float = l["at"][int(stops[i]["point"])]
		var to: float = l["at"][int(stops[i + 1]["point"])] if i + 1 < stops.size() else l["length"] + float(l["at"][int(stops[0]["point"])])
		if t < (to - from) / pace:
			return [fposmod(from + t * pace, l["length"]), -1]
		t -= (to - from) / pace
		var next := (i + 1) % stops.size()
		if next == 0 or t < float(stops[next].get("stands", 0.1)):
			return [fposmod(to, l["length"]), next]
		t -= float(stops[next].get("stands", 0.1))
	return [0.0, 0]


func _spot(l: Dictionary, s: float) -> Array:
	var at: Array = l["at"]
	var points: Array = l["points"]
	s = fposmod(s, l["length"])
	for i in points.size():
		if s <= at[i + 1]:
			var a: Vector2 = points[i]
			var b: Vector2 = points[(i + 1) % points.size()]
			return [a.lerp(b, (s - at[i]) / maxf(0.01, at[i + 1] - at[i])), (b - a).normalized()]
	return [points[0], Vector2.RIGHT]


func look(main: Node) -> void:
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var now := int(Net.shared.get("day", 0)) * 24.0 + hour
	for id in lines:
		var l: Dictionary = lines[id]
		var def: Dictionary = l["def"]
		var runs: bool = not def.has("event") or Events.on(str(def["event"]))
		var h := round_hours(l)
		var every := float(def.get("every", 1.0))
		for n in int(h / every):
			var key := "%s:%d" % [id, n]
			var t := fposmod(now - n * every, h)
			if out.has(key):
				_keep(main, key, runs)
			elif runs and not (lost.has(key) and now < float(lost[key])):
				var where := place_at(l, t)
				var spot := _spot(l, where[0])
				var p := Vector3(spot[0].x, 0.0, spot[0].y)
				if _nearest(main, p) > NEAR or not main.city.is_live(main.city.cell_of(p)) or _seen(main, p) or _taken(p):
					continue
				p.y = main.city.water_at(p.x, p.z) + 0.3
				var node: Node = main.spawn_entity({"id": str(def["vehicle"]), "xform": Transform3D(_facing(spot[1]), p), "transient": true, "color": str(def.get("color", "#ffffff"))})
				if node != null:
					node.set("autopilot", true)
					node.set_meta("river_line", id)
					out[key] = {"node": node, "s": where[0], "line": l, "stood": where[1], "key": key}


func _facing(way: Vector2) -> Basis:
	return Basis.looking_at(Vector3(way.x, 0, way.y), Vector3.UP, true)


func _keep(main: Node, key: String, runs: bool) -> void:
	var c: Dictionary = out[key]
	var v: Variant = c["node"]
	if v == null or not is_instance_valid(v) or bool(v.get("wrecked")) or int(v.get("driver_id")) != 0:
		if v != null and is_instance_valid(v):
			v.set("autopilot", false)            # somebody's own now, or a wreck
		out.erase(key)
		lost[key] = int(Net.shared.get("day", 0)) * 24.0 + float(Rules.get_value("base:time_of_day", 13.0)) + round_hours(c["line"])
		return
	var ridden: bool = Array(v.get("riders")).any(func(r): return int(r) != 0)
	var near := _nearest(main, v.global_position)
	if not ridden and (near > GONE or (not runs and not _seen(main, v.global_position))):
		v.queue_free()
		out.erase(key)


## The step of a boat that is really there.
func _move(main: Node, c: Dictionary, delta: float) -> void:
	var v = c["node"]
	if v == null or not is_instance_valid(v) or bool(v.wrecked) or v.driver_id != 0:
		return
	var l: Dictionary = c["line"]
	var stops: Array = l["stops"]
	var top := float(l["def"]["speed"])
	var spot := _spot(l, c["s"])
	var here := Vector2(v.global_position.x, v.global_position.z)
	var off: Vector2 = spot[0] - here
	var pace := top
	var ahead := INF
	var next := 0
	if int(c["stood"]) >= 0:
		pace = 0.0
		c["secs"] = float(c.get("secs", 0.0)) + delta
		if _leaves(c, l):
			c["secs"] = 0.0
			c["stood"] = -1
	else:
		# slower into a stop and out of it, and round a bend
		var behind := INF
		for i in stops.size():
			var at: float = l["at"][int(stops[i]["point"])]
			var d: float = fposmod(at - c["s"], l["length"])
			if d < ahead and d > 0.001:
				ahead = d
				next = i
			behind = minf(behind, fposmod(c["s"] - at, l["length"]))
		pace = clampf(minf(sqrt(2.0 * 0.35 * ahead), 1.0 + behind * 0.12), 0.4, top)
		var bend: float = absf((spot[1] as Vector2).angle_to(_spot(l, float(c["s"]) + 9.0)[1]))
		pace = minf(pace, lerpf(top, 2.2, clampf(bend / 0.8, 0.0, 1.0)))
	for o in out.values():             # never up against the boat before it
		if o["line"] == l and not is_same(o, c) and fposmod(float(o["s"]) - float(c["s"]), l["length"]) < 18.0 and int(c["stood"]) < 0:
			pace = 0.0
	if int(c["stood"]) < 0 and off.length() < LEAD and pace > 0.0:
		if ahead <= pace * delta:
			c["s"] = l["at"][int(stops[next]["point"])]
			c["stood"] = next
			c["since"] = _now()
		else:
			c["s"] = fposmod(c["s"] + pace * delta, l["length"])
	var want: Vector2 = (spot[1] as Vector2) * (pace if off.length() < LEAD * 2.0 else 0.0) + (off * 0.9).limit_length(2.5)
	var ease := 1.0 - exp(-3.0 * delta)
	var flat := Vector2(v.linear_velocity.x, v.linear_velocity.z).lerp(want, ease)
	v.sleeping = false
	v.linear_velocity = Vector3(flat.x, v.linear_velocity.y, flat.y)
	var yaw: float = atan2(spot[1].x, spot[1].y)
	var is_yaw: float = atan2(v.global_basis.z.x, v.global_basis.z.z)
	v.angular_velocity.y = lerpf(v.angular_velocity.y, clampf(wrapf(yaw - is_yaw, -PI, PI) * 0.9, -0.5, 0.5), ease)


func _now() -> float:
	return int(Net.shared.get("day", 0)) * 24.0 + float(Rules.get_value("base:time_of_day", 13.0))


## Is it time to go? From its first stop on the hour, from the others when it has stood long enough.
func _leaves(c: Dictionary, l: Dictionary) -> bool:
	var stop: Dictionary = l["stops"][int(c["stood"])]
	if float(Rules.get_value("base:day_length", 60.0)) <= 0.0:
		return float(c["secs"]) >= 30.0      # (the clock stands: half a minute at each)
	if int(c["stood"]) > 0:
		if not c.has("since"):
			c["since"] = _now()
		return absf(_now() - float(c["since"])) >= float(stop.get("stands", 0.1))
	var every := float(l["def"].get("every", 1.0))
	var since := fposmod(_now(), every)
	return since < every * 0.1 and (not c.has("since") or absf(_now() - float(c["since"])) > 0.05)


func _nearest(main: Node, at: Vector3) -> float:
	var best := INF
	for p in main.players.get_children():
		best = minf(best, Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length())
	return best


func _seen(main: Node, at: Vector3) -> bool:
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	return ambient != null and ambient._in_view(main, at) < 220.0


## Is another boat lying where this one would be put?
func _taken(at: Vector3) -> bool:
	return get_tree().get_nodes_in_group("vehicles").any(func(v): return Vector2(v.global_position.x - at.x, v.global_position.z - at.z).length() < 9.0)
