extends Node
## Check: traffic goes round a wreck (queue item 55; a recording of 2026-12-06, where a van lay
## on its roof half over the middle line and four or five cars behind drove into it and stopped
## nose to tail in a heap).
##     -- --host --wreck                 (no window; about a minute)
##     ... --wreck-blind                 traffic with the old look along its nose only
##                                       (mods/base/scripts/ambient.gd): this check must FAIL
##     ... --wreck-for=50                seconds to watch
## On a long street of the squares near the spawn, a van is laid on its roof in the right-hand
## lane, a little over the middle line (where the old look along the nose missed it). Four traffic
## cars are put on the road behind it in that lane, and one car coming the other way, which
## passes the wreck as the first of them come up to it: so the first must wait for it, and then
## go round. Every physics step each car's footprint is measured against the wreck's.
## PASS when every car of the four ends past the wreck, or stood more than a car's length short
## of it, and nothing touched the wreck and no two of the test cars touched each other.
## Ends with WRECK: PASS or WRECK: FAIL.

const CAR_LENGTH := 4.4          # metres: "a car's length", the least a waiting car stands short of the wreck
const WRECK_AT := 0.72           # how far along its street the wreck lies (a share of the street)
const OVER_LINE := 1.2           # metres the wreck's middle is left of the lane's middle (towards the middle line)
const FIRST_GAP := 30.0          # metres from the street's start to the first car...
const SPACING := 11.0            # ...and between the cars behind it
const LIES := ["roof", "across"] # on its roof along the road, half over the middle line; on its side across the lane (to go round it is to go into the other lane, after the oncoming car)

var main: Node
var city: Node
var ambient: Node
var me: Node3D
var clock := 0.0
var _hold := Vector3.INF
var touches: Array = []          # what touched what, and when
var _ours: Dictionary = {}       # node -> name, the test's vehicles


func run(m: Node) -> void:
	main = m
	city = main.city
	var watch := 50.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--wreck-for="):
			watch = float(arg.get_slice("=", 1))
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	await get_tree().create_timer(1.5).timeout
	me = main.local_player()
	ambient = Hooks.get_node("base_ambient")
	print("WRECK the traffic sees wrecks by where they lie: %s" % ambient.see_wrecks)
	# A long, straight two-way street of the squares near the spawn that carries straight on at its far end.
	var near: Vector3 = me.global_position
	var pick: Array = []
	var best := INF
	for a: Vector2i in city.roads:
		for b: Vector2i in city.roads[a]:
			if city.way_of(a, b) != null or not city.roads.get(b, []).has(a):
				continue
			var flat: Vector3 = (city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)
			if flat.length() < 90.0 or absf(city.corner_pos(b).y - city.corner_pos(a).y) > 1.5:
				continue
			var n := b + (b - a)
			var back := a - (b - a)
			if not city.roads[b].has(n) or not city.roads.get(a, []).has(back):
				continue
			var mid: Vector3 = (city.corner_pos(a) + city.corner_pos(b)) * 0.5
			var d: float = Vector2(mid.x - near.x, mid.z - near.z).length()
			if d < best:
				best = d
				pick = [a, b, n, back]
	if pick.is_empty():
		_end(false, "no long straight two-way street of the squares found")
		return
	var a: Vector2i = pick[0]
	var b: Vector2i = pick[1]
	var from: Vector3 = city.corner_pos(a)
	var span: Vector3 = (city.corner_pos(b) - from) * Vector3(1, 0, 1)
	var dir: Vector3 = span.normalized()
	var right: Vector3 = ambient._right(dir)
	var lane: float = ambient._lane_off(city, a, b, 0)
	print("WRECK the street %s to %s, %.0f m, its lane %.1f m right of the middle line" % [a, b, span.length(), lane])
	_hold = from + span * 0.5 - right * 30.0
	_hold.y = city.height(_hold.x, _hold.z) + 25.0
	me.global_position = _hold
	city.refresh()
	await get_tree().create_timer(3.0).timeout
	var bad := []
	var said := []
	for lie in LIES:
		var got: Array = await _scenario(lie, pick, from, dir, right, lane, watch)
		bad.append_array(got[0])
		said.append_array(got[1])
	for t in touches:
		bad.append(t)
	print("WRECK stats: went round %d, waited for the way to clear %d" % [int(ambient.stats.get("wreck_round", 0)), int(ambient.stats.get("wreck_waited", 0))])
	_end(bad.is_empty(), "; ".join(said) if bad.is_empty() else "; ".join(bad))


## One wreck, four cars behind it and one coming the other way: [what failed, what was seen].
func _scenario(lie: String, pick: Array, from: Vector3, dir: Vector3, right: Vector3, lane: float, watch: float) -> Array:
	var a: Vector2i = pick[0]
	var b: Vector2i = pick[1]
	var span_len: float = city.corner_flat(a).distance_to(city.corner_flat(b))
	var bad := []
	var said := []
	Rules.set_value("base:traffic", 0)
	var t0 := clock
	while not ambient.cars.is_empty() and clock - t0 < 10.0:
		await get_tree().physics_frame
	var at_flat: Vector3 = from + dir * span_len * WRECK_AT + right * (lane - OVER_LINE)
	var at := Vector3(at_flat.x, city.road_height(a, b, at_flat.x, at_flat.z) + 1.4, at_flat.z)
	var lies: Basis
	if lie == "roof":                 # on its roof, along the road, half over the middle line
		lies = Basis.looking_at(-dir, Vector3.UP).rotated(dir, PI)
	else:                             # on its side, across the lane (its middle as far over as the other's: the way round is then through the other lane)
		lies = Basis.looking_at(-right, Vector3.UP).rotated(right, PI * 0.5)
	var van_id: String = "base:van" if Mods.defs.has("base:van") else ambient._ids("vehicle")[0]
	var wreck: Node = main.spawn_entity({"id": van_id, "xform": Transform3D(lies, at), "color": "#e0e0d0", "transient": true})
	if wreck == null:
		return [["%s: no van could be put down" % lie], []]
	wreck.wrecked = true
	_ours[wreck] = "the wreck"
	await get_tree().create_timer(2.5).timeout
	var wf: Array = ambient._footprint(wreck, from, dir)
	var car_hw := 0.9
	print("WRECK [%s] a %s (up %.2f) lies %.1f to %.1f m along, %.2f to %.2f m right of the middle line; the lane's cars drive %.2f to %.2f" % [
		lie, van_id, wreck.global_basis.y.y, wf[0], wf[1], wf[2], wf[3], lane - car_hw, lane + car_hw])
	if wf[3] < lane - car_hw or wf[2] > lane + car_hw:
		wreck.queue_free()
		return [["%s: the wreck does not lie in the lane, so the check would prove nothing" % lie], []]
	wreck.body_entered.connect(_touched.bind(wreck))
	var test_cars: Array = []
	for i in 4:
		var c = _put_car(a, b, pick[2], FIRST_GAP - SPACING * i, "[%s] car %d" % [lie, i + 1], Color.from_hsv(0.1 * i, 0.7, 0.8))
		if c == null:
			return [["%s: car %d could not be put down" % [lie, i + 1]], []]
		test_cars.append(c)
	var oncoming = _put_car(b, a, pick[3], 10.0, "[%s] the oncoming car" % lie, Color(0.2, 0.3, 0.9))
	if oncoming == null:
		return [["%s: the oncoming car could not be put down" % lie], []]
	var waited0 := int(ambient.stats.get("wreck_waited", 0))
	# This scenario supplies its own five drivers. The half-second population pass
	# can retire the last one in a storm or replace it with a distant car.
	# Pause only that pass. All drivers still steer and avoid obstacles every step.
	var population_timer: float = ambient._timer
	ambient._timer = INF
	Rules.set_value("base:traffic", 5)
	for c in test_cars:
		c["_wt"] = {"passed": false, "min_gap": INF, "lost": false}
	t0 = clock
	var next_say := 5.0
	while clock - t0 < watch:
		await get_tree().physics_frame
		ambient._settle()            # (item 374: the drivers think on a thread; what is read and set below is theirs until then)
		for c in test_cars + [oncoming]:      # straight on at the street's ends (ambient.gd chooses again only at the junction before)
			if c["a"] == a and c["b"] == b:
				c["next"] = pick[2]
			elif c["a"] == b and c["b"] == a:
				c["next"] = pick[3]
		var all_by := true
		for c in test_cars:
			var g: Dictionary = c["_wt"]
			if g["passed"]:
				continue
			if not is_instance_valid(c["node"]) or not ambient.cars.has(c):
				g["lost"] = true
				continue
			var v: Node3D = c["node"]
			var f: Array = ambient._footprint(v, from, dir)
			if c["a"] == b or f[0] > wf[1]:
				g["passed"] = true
				continue
			all_by = false
			if c.get("round") != null and not g.has("began"):
				g["began"] = true
				print("WRECK %s began round %.1f m short at %.1f m/s, %.2f m to the side" % [_ours[v], wf[0] - f[1], v.linear_velocity.length(), c["round_aside"]])
			if v.get("_bumped") != null and int(v._bumped) == 3 and not g.has("hit_said"):
				g["hit_said"] = true
				print("WRECK %s bumped at %.1f s: %.1f to %.1f m along, %.2f to %.2f m right, going round: %s" % [_ours[v], clock, f[0], f[1], f[2], f[3], c.get("round") != null])
			var gap: float = maxf(maxf(f[0] - wf[1], wf[0] - f[1]), maxf(f[2] - wf[3], wf[2] - f[3]))
			g["min_gap"] = minf(g["min_gap"], gap)
			g["short"] = wf[0] - f[1]
		if clock - t0 >= next_say:
			next_say += 5.0
			var line := []
			for c in test_cars:
				var g: Dictionary = c["_wt"]
				line.append("%s %s" % [_ours.get(c["node"], "?").get_slice(" ", 1) + " " + _ours.get(c["node"], "? ?").get_slice(" ", 2), "by" if g["passed"] else ("gone" if g["lost"] else "%.1f m short" % g.get("short", INF))])
			print("WRECK [%s] %.0f s: %s" % [lie, clock - t0, ", ".join(line)])
		if all_by and clock - t0 > 5.0:
			break
	var passed := 0
	for c in test_cars:
		var g: Dictionary = c["_wt"]
		var who: String = _ours.get(c["node"], "a car") if is_instance_valid(c["node"]) else "[%s] a car" % lie
		if g["lost"]:
			bad.append("%s was taken out of the traffic" % who)
		elif g["passed"]:
			passed += 1
			print("WRECK %s went round, %.2f m from it at the nearest" % [who, g["min_gap"]])
		elif float(g.get("short", 0.0)) > CAR_LENGTH:
			print("WRECK %s waited %.1f m short" % [who, g["short"]])
		else:
			bad.append("%s ended %.1f m short of the wreck, less than a car's length" % [who, g.get("short", 0.0)])
	if passed == 0:
		bad.append("[%s] no car got by the wreck in %.0f s (the other lane was clear after the one car)" % [lie, watch])
	said.append("[%s] %d of 4 went round (%d waited for the way to clear first)" % [lie, passed, int(ambient.stats.get("wreck_waited", 0)) - waited0])
	# Put it all away for the next.
	ambient._timer = population_timer
	Rules.set_value("base:traffic", 0)
	for c in test_cars + [oncoming]:
		if is_instance_valid(c["node"]):
			_ours.erase(c["node"])
			c["node"].queue_free()
		ambient.cars.erase(c)
	_ours.erase(wreck)
	wreck.queue_free()
	await get_tree().create_timer(1.0).timeout
	return [bad, said]


func _put_car(a: Vector2i, b: Vector2i, n: Vector2i, along: float, label: String, col: Color):
	var from: Vector3 = city.corner_pos(a)
	var dir: Vector3 = ((city.corner_pos(b) - from) * Vector3(1, 0, 1)).normalized()
	var p: Vector3 = Vector3(1, 0, 1) * from + dir * along + ambient._right(dir) * ambient._lane_off(city, a, b, 0)
	p.y = city.road_height(a, b, p.x, p.z) + 0.3
	var node: Node = main.spawn_entity({"id": "base:sedan" if Mods.defs.has("base:sedan") else ambient._ids("vehicle")[0], "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), p), "color": "#" + col.to_html(false), "transient": true})
	if node == null:
		return null
	node.autopilot = true
	node.linear_velocity = dir * ambient.CAR_STARTS_AT
	var car := {"node": node, "a": a, "b": b, "next": n, "from": p, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	car.merge(ambient._new_driver(node))
	ambient.cars.insert(0, car)
	_ours[node] = label
	node.body_entered.connect(_touched.bind(node))
	return car


func _touched(other: Node, mine: Node) -> void:
	if not _ours.has(other) or not is_instance_valid(mine):
		return
	if mine.get_instance_id() > other.get_instance_id() and _ours[mine] != "the wreck" and _ours[other] != "the wreck":
		return                       # (each pair once)
	if _ours[other] == "the wreck" and _ours[mine] != "the wreck":
		return                       # (said by the wreck's own report)
	var what := "%s touched %s at %.1f s (%.1f m/s)" % [_ours[other], _ours[mine], clock, other.linear_velocity.length()]
	if touches.size() < 8 and not touches.has(what):
		touches.append(what)
		print("WRECK touch: " + what)


func _physics_process(delta: float) -> void:
	clock += delta
	if _hold != Vector3.INF and me != null:
		me.global_position = _hold
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


func _end(ok: bool, why: String) -> void:
	print("WRECK: %s (%s)" % ["PASS" if ok else "FAIL", why])
	get_tree().quit(0 if ok else 1)
