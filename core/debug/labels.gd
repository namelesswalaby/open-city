extends Node3D
## Debug overlay 1 (core/debug_menu.gd): a label over each walker and each driver near the eye:
## what they are doing, where they are going (and how far), their mood, how long they have waited.
##   a walker:  "walking · to 34 m NE · nerve 0.42 temper 0.71 · waited 3.2 s"
##   a driver:  "driving (careful) · to junction 12,4 80 m · waited 0.0 s"
## A walker's mood is its nerve and temper (npcs/); a driver's is its kind (drivers/). "Waited" is
## how long the body has stood still (under 0.3 m/s), counted here; a car's is the traffic's own.
## The host knows all of it; a guest sees the labels with what it is sent (no mood, no target).

const TITLE := "Labels: what each walker and driver is doing"
const ORDER := 10
const NEAR := 70.0               # metres from the eye: labels further off are not drawn
const EVERY := 0.25              # seconds between rewrites of the words
const STILL := 0.3               # m/s: slower than this counts as waiting

var main: Node
var labels: Dictionary = {}      # node -> Label3D
var _still: Dictionary = {}      # node -> [seconds still, last position]
var _t := 0.0
var shown := {"walkers": 0, "drivers": 0}


func start(m: Node) -> void:
	main = m
	refresh()


func _process(delta: float) -> void:
	for n: Node3D in _still.keys():
		if not is_instance_valid(n):
			_still.erase(n)
			continue
		var s: Array = _still[n]
		var moved: float = (n.global_position - (s[1] as Vector3)).length() / maxf(delta, 0.0001)
		s[0] = 0.0 if moved > STILL else float(s[0]) + delta
		s[1] = n.global_position
	for n in labels.keys():
		if is_instance_valid(n):
			(labels[n] as Label3D).global_position = (n as Node3D).global_position + Vector3.UP * 2.3
	_t -= delta
	if _t <= 0.0:
		_t = EVERY
		refresh()


func _eye() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	if cam:
		return cam.global_position
	var p = main.local_player() if main.has_method("local_player") else null
	return (p as Node3D).global_position if p else Vector3.ZERO


## Rewrite every label: the people and the cars near the eye, and none for those gone or far.
func refresh() -> void:
	var eye := _eye()
	var want: Dictionary = {}
	var cars := {}
	if Hooks.has_node("base_ambient"):
		for c: Dictionary in Hooks.get_node("base_ambient").cars:
			if is_instance_valid(c.get("node")):
				cars[c["node"]] = c
	shown = {"walkers": 0, "drivers": 0}
	for n: Node in get_tree().get_nodes_in_group("npcs"):
		if n is Node3D and (n as Node3D).global_position.distance_to(eye) < NEAR:
			want[n] = walker_text(n)
			shown["walkers"] += 1
	for v: Node in get_tree().get_nodes_in_group("vehicles"):
		if v is Node3D and (v as Node3D).global_position.distance_to(eye) < NEAR and (cars.has(v) or int(v.get("driver_id")) != 0):
			want[v] = driver_text(v, cars.get(v, {}))
			shown["drivers"] += 1
	for n in labels.keys():
		if not want.has(n):
			(labels[n] as Node).queue_free()
			labels.erase(n)
			_still.erase(n)
	for n in want:
		if not labels.has(n):
			var l := Label3D.new()
			l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			l.no_depth_test = true
			l.fixed_size = true
			l.pixel_size = 0.0009
			l.font_size = 22
			l.outline_size = 6
			l.modulate = Color(1.0, 0.95, 0.6)
			add_child(l)
			labels[n] = l
			_still[n] = [0.0, (n as Node3D).global_position]
			l.global_position = (n as Node3D).global_position + Vector3.UP * 2.3
		(labels[n] as Label3D).text = want[n]


func waited(n: Node) -> float:
	return float((_still.get(n, [0.0]) as Array)[0])


static func doing(n: Node) -> String:
	if n.get("dead"):
		return "dead"
	if float(n.get("knocked")) > 0.0:
		return "down"
	if str(n.get("aboard")) != "":
		return "aboard"
	if float(n.get("scared")) > 0.0:
		return "fleeing"
	if float(n.get("angry")) > 0.0:
		return "after a player"
	if float(n.get("watching")) > 0.0:
		return "watching a fight"
	if n.get("sitting"):
		return "sitting"
	if str(n.get("seat")) != "":
		return "going to sit"
	if n.get("cover") != null:
		return "sheltering"
	if float(n.get("_stop_left")) > 0.0:
		return "standing"
	return "walking"


func walker_text(n: Node) -> String:
	var where := "no path"
	var path: Array = n.get("path") if n.get("path") is Array else []
	if not path.is_empty():
		var to: Vector3 = path[clampi(int(n.get("path_i")), 0, path.size() - 1)]
		where = "to %s" % _away((n as Node3D).global_position, to)
		var loop_len := 0.0
		for i in path.size():
			loop_len += (path[i] as Vector3).distance_to(path[(i + 1) % path.size()])
		where += " (loop %d m)" % roundi(loop_len)
	var mood := "nerve %.2f temper %.2f" % [float(n.get("nerve")), float(n.get("temper"))] if multiplayer.is_server() else "mood: the host's"
	return "%s · %s\n%s · waited %.1f s" % [doing(n), where, mood, waited(n)]


func driver_text(v: Node, c: Dictionary) -> String:
	if c.is_empty():
		return "a player driving · waited %.1f s" % waited(v)
	var to := "to junction %d,%d %s" % [c["b"].x, c["b"].y, _away((v as Node3D).global_position, main.city.corner_pos(c["b"]))] if c.get("b") is Vector2i and main.get("city") else "no road"
	var line := str(c.get("line", ""))
	var what := "driving" if line == "" else ("at the stop line" if line == "held" else "let across")
	return "%s (%s) · %s\nwaited %.1f s" % [what, str(c.get("driver", "?")), to, float(c.get("wait", 0.0))]


static func _away(from: Vector3, to: Vector3) -> String:
	var d := to - from
	var dirs := ["E", "SE", "S", "SW", "W", "NW", "N", "NE"]
	var i := posmod(roundi(atan2(d.z, d.x) / (PI / 4.0)), 8)
	return "%d m %s" % [roundi(Vector2(d.x, d.z).length()), dirs[i]]


func report() -> Dictionary:
	var texts: Array = []
	for l in labels.values():
		texts.append((l as Label3D).text)
	return {"labels": labels.size(), "walkers": shown["walkers"], "drivers": shown["drivers"], "texts": texts}
