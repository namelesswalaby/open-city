extends Node
## Check: people walk over a bridge (item 807; the audit of 2026-12-22, docs/towns/oxgate_traps.md 7: "Nobody in
## the game walks over a bridge"). One bridge first: the south bridge on region.json (mods/base/people/footways.json
## "bridges"), the west bridge, z -450 from x -750 west to -1350, over the river west of the city. (The south bridge
## was tried first: both slip roads to the east-west road meet it at its south end, and nobody walks across a slip
## road, city.NO_FOOT_KINDS, so its north and south pavements cannot be joined by a footway.)
##     -- --host --bridgewalk --map=base:region            (host; the guest: --bridgewalk=guest)
##     ... --bridgewalk-break=joint                        the footway's ends drawn back 60 m off the
##                                                         pavements (city.bridge_joint false): must FAIL
##     ... --bridgewalk-break=fall                         a person put on the footway goes over the deck's
##                                                         side every 15 s: must FAIL, and the guest's log too
## The host stands at the road's edge on the deck, mid-river; the squares at both ends are kept alive (city.extra_anchors,
## as a player there would). It asks:
##   footway  each side of the bridge has a footway handed out with the pavements (city.pavement_loops), and every
##            place of it over the deck lies on the deck's top and kerb (ways.deck_under) within 0.3 m;
##   joint    in the walkers' network (core/walk_net.gd) over the pavements handed out, at each end of each
##            side, the nearest block pavement (not the bridge's own) has a route onto the footway's end no
##            longer than JOINT_MOST metres;
##   walked   a person is sent from pavement to pavement as an errand (on a route the network finds and
##            with its crossings, as ambient.gd sends one): from its first end to its far one down the west side, and another back, far end to first, down the east side; the squares round them are kept alive. They must get to the far
##            pavement within WALK_SECS, no more than ROAD_MOST of their time in a road's lanes off a crossing
##            (city.in_lanes), and never more than FALL_MOST under the deck over the river;
##   fell     nobody at all, sent or of the town's own, who was on the deck over the river is under its height
##            within FELL_WITHIN seconds of it, over its side as well as through it (a car's victim too: said so);
##   guest    (the guest's log) a guest standing at the same place sees a person on a footway over the river at
##            the deck's height for 5 s or more, one falling from it or in the water under it for no more than
##            half a second, and nobody who fell, as the host asks it.
## Ends BRIDGEWALK: PASS or FAIL; the guest BRIDGEWALK guest: PASS or FAIL.

const WalkNet := preload("res://core/walk_net.gd")
const BRIDGE := "west_bridge"
const NORTH := Vector3(-750.0, 0.0, -450.0)     # its first end (the east one; "north" from the first bridge tried)
const SOUTH := Vector3(-1350.0, 0.0, -450.0)    # its far end
const STAND := Vector3(-1050.0, 0.0, -446.5)    # the road's edge by the barrier, mid-river: out of the walkers' way (at -445 the player, put back on their place, threw whoever walked past; the barrier stands on the kerb, at -445.9)
const PAVED := Vector2(4.3, 7.3)                # the deck's pavement, from the way's middle: kerb to edge (avenue_suburb's)
const SIDE := 12.0                              # somebody over the side lands within this of the middle
const FELL_WITHIN := 3.0                        # s from the deck to under it: a fall, not a walk round to the bank
const JOINT_MOST := 40.0
const WALK_SECS := 540.0         # (620 m from pavement to pavement: 392 s at a walker's pace)
const ROAD_MOST := 0.03
const FALL_MOST := 1.0
const GUEST_SECS := 420.0
const GUEST_LEAST := 120.0       # it watches this long at least, however soon it has seen a person walk
const SPAN_MIN := 40.0

var main: Node
var me: Node3D
var city: Node
var _stand := Vector3.INF
var _guest := false
var _walkers: Array = []         # each {node, goal, from, road, secs, low, done}
var _t := 0.0
var _on_deck := {}               # a person's id -> when they were last on the deck over the river
var _fell := {}                  # a person's id -> what is said of their fall
var _fall_break := OS.get_cmdline_user_args().has("--bridgewalk-break=fall")
var _faller: Node3D = null
var _faller_t := 0.0


func run(m: Node) -> void:
	main = m
	_guest = OS.get_cmdline_user_args().has("--bridgewalk=guest")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if main.map_id != "base:region" or city.ways == null:
		print("BRIDGEWALK: FAIL: needs --map=base:region (on %s)" % main.map_id)
		get_tree().quit(1)
		return
	if _guest:
		await _run_guest()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	_put_me()
	city.extra_anchors.clear()
	city.extra_anchors.append(NORTH - _dir() * 10.0)
	city.extra_anchors.append(SOUTH + _dir() * 10.0)
	for i in 900:
		city.refresh()
		await get_tree().physics_frame
		if i > 120 and city.is_live(city.cell_of(NORTH - _dir() * 5.0)) and city.is_live(city.cell_of(SOUTH + _dir() * 5.0)):
			break
	for i in 120:
		await get_tree().physics_frame
	var fails: Array = []
	# footway
	var ours: Array = city.bridge_walks().filter(func(bw): return _on_bridge(bw[1]))
	var loops: Array = city.pavement_loops()
	var handed := 0
	var worst := 0.0
	var on_deck := 0
	for bw: Array in ours:
		if loops.has(bw[1]):
			handed += 1
		for p: Vector3 in bw[1]:
			var top: float = city.ways.deck_under(p.x, p.z)
			if not is_nan(top) and top - city.height(p.x, p.z) > 2.0:
				on_deck += 1
				worst = maxf(worst, absf(p.y - top - 0.15))
	var sides := {"west": [], "east": []}
	for bw: Array in ours:
		sides["west" if _across(bw[1][0]) < 0.0 else "east"].append(bw[1])
	var foot_ok: bool = ours.size() >= 2 and handed == ours.size() and not sides["west"].is_empty() and not sides["east"].is_empty() and on_deck >= 4 and worst <= 0.3
	print("BRIDGEWALK footway: %s: %d footways of %s (%d west, %d east; one each side at least, cut where another road's lanes cross it), %d handed out with the pavements, %d places over the deck, furthest %.2f m off its top (0.3 at most)" % ["ok" if foot_ok else "FAIL", ours.size(), BRIDGE, sides["west"].size(), sides["east"].size(), handed, on_deck, worst])
	if not foot_ok:
		fails.append("footway")
	# joint
	var net = WalkNet.new()
	net.build(city, loops)
	var bridge_loops := {}
	for li in loops.size():
		for bw: Array in ours:
			if loops[li] == bw[1]:
				bridge_loops[li] = true
	var joint_ok := foot_ok
	var pave := {}                  # side -> [the north pavement's point, the south's] (net indices)
	for side: String in sides:
		var all: Array = []
		for loop: Array in sides[side]:
			all.append_array(loop)
		if all.is_empty():
			continue
		all.sort_custom(func(p1, p2): return _along(p1) < _along(p2))
		pave[side] = []
		for e: Vector3 in [all[0], all[all.size() - 1]]:
			var a := _nearest(net, bridge_loops, e, false)
			var b := _nearest(net, bridge_loops, e, true)
			var way: PackedInt32Array = PackedInt32Array() if a < 0 or b < 0 else net.route(a, b)
			var metres := _metres(net, way)
			var ok := metres <= JOINT_MOST
			print("BRIDGEWALK joint %s side, %s end: %s: from the pavement at %s onto the footway at %s: %s" % [side, "first" if _along(e) < _long() * 0.5 else "far", "ok" if ok else "FAIL",
				_at(net, a), _at(net, b), "%.1f m (%.0f at most)" % [metres, JOINT_MOST] if way.size() >= 2 else "no route"])
			joint_ok = joint_ok and ok
			pave[side].append(a)
	if not joint_ok:
		fails.append("joint")
	# walked (this piece of item 807: from the first end to the far one down one side; the other way comes next)
	var walk_ok := false
	if joint_ok:
		var way: PackedInt32Array = net.route(pave["west"][0], pave["west"][1])
		var back: PackedInt32Array = net.route(pave["east"][1], pave["east"][0])   # the walk back, far end to first, the other side
		var over := false
		for i in way:
			var top: float = city.ways.deck_under(net.points[i].x, net.points[i].z)
			over = over or (bridge_loops.has(net.loop_of[i]) and not is_nan(top) and top - city.height(net.points[i].x, net.points[i].z) > 2.0)
		print("BRIDGEWALK route first end to far: %d places, %.0f m, %s" % [way.size(), _metres(net, way), "over the deck" if over else "NOT over the deck"])
		var over_back := false
		for i in back:
			var top2: float = city.ways.deck_under(net.points[i].x, net.points[i].z)
			over_back = over_back or (bridge_loops.has(net.loop_of[i]) and not is_nan(top2) and top2 - city.height(net.points[i].x, net.points[i].z) > 2.0)
		print("BRIDGEWALK route far end to first: %d places, %.0f m, %s" % [back.size(), _metres(net, back), "over the deck" if over_back else "NOT over the deck"])
		if way.size() >= 2 and over:
			_send(net, way)
		else:
			_why_apart(sides["west"])
		if back.size() >= 2 and over_back:
			_send(net, back)
		else:
			_why_apart(sides["east"])
		city.extra_anchors.clear()
		while _t < WALK_SECS and _walkers.any(func(w): return not w["done"] and is_instance_valid(w["node"])):
			city.extra_anchors.clear()
			for w: Dictionary in _walkers:
				if is_instance_valid(w["node"]):
					city.extra_anchors.append((w["node"] as Node3D).global_position)
			city.refresh()
			await get_tree().physics_frame
			if int(_t / 20.0) != int((_t - get_physics_process_delta_time()) / 20.0):
				for w: Dictionary in _walkers:
					if is_instance_valid(w["node"]):
						var n: Node = w["node"]
						print("BRIDGEWALK at %.0f s, %s: %s, aiming at place %d of %d %s" % [_t, w["from"], _round(n.global_position), n.path_i, n.path.size(), _round(n.path[n.path_i])])
		walk_ok = _walkers.size() == 2 and _walkers.any(func(w): return w["from"] == "first end to far") and _walkers.any(func(w): return w["from"] == "far end to first")
		for w: Dictionary in _walkers:
			var road: float = float(w["road"]) / maxf(float(w["secs"]), 0.001)
			var ok: bool = w["done"] and road <= ROAD_MOST and float(w["low"]) <= FALL_MOST
			print("BRIDGEWALK walked %s: %s: %s in %.0f s, %.1f%% of it in a road's lanes off its crossings (%.0f%% at most), at most %.2f m under the deck over the river (%.1f at most)" % [w["from"], "ok" if ok else "FAIL",
				"got to the far pavement" if w["done"] else "did not get to the far pavement (at %s)" % [_round(w["node"].global_position) if is_instance_valid(w["node"]) else "gone"],
				float(w["secs"]), road * 100.0, ROAD_MOST * 100.0, float(w["low"]), FALL_MOST])
			walk_ok = walk_ok and ok
	if not walk_ok:
		fails.append("walked")
	print("BRIDGEWALK fell: %s: %d people were on the deck over the river, %d of them fell from it %s" % ["ok" if _fell.is_empty() else "FAIL", _on_deck.size(), _fell.size(), _fell.values()])
	if not _fell.is_empty():
		fails.append("fell")
	print("BRIDGEWALK: %s" % ("PASS" if fails.is_empty() else "FAIL: " + ", ".join(fails)))
	await get_tree().create_timer(2.0).timeout      # (the guest's last look)
	get_tree().quit(0 if fails.is_empty() else 1)


func _send(net, way: PackedInt32Array) -> void:
	var route: Array = []
	var crossings := PackedInt32Array()
	for k in way.size():
		route.append(net.points[way[k]])
		if k + 1 < way.size() and net.loop_of[way[k]] != net.loop_of[way[k + 1]]:
			crossings.append(k)          # (as ambient.gd's errands: from one loop to the next across a road, look first)
	var start: Vector3 = route[0]
	var at: Vector3 = city.walk_ground(Vector3(start.x, 0, start.z), start.y) + Vector3.UP * 0.95
	var node: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": route, "path_i": 1, "transient": true})
	if node == null:
		print("BRIDGEWALK walked: could not put a person at %s" % _round(at))
		return
	node.crossings = crossings
	node.one_way = true
	node.arrived = false
	_walkers.append({"node": node, "goal": route[route.size() - 1], "from": "first end to far" if _along(start) < _long() * 0.5 else "far end to first", "road": 0.0, "secs": 0.0, "low": 0.0, "done": false})


## No route: why the side's pieces are not joined (what walk_net's _can_cross asks of the gap between them).
func _why_apart(loops: Array) -> void:
	var ps: Array = loops.map(func(l): return l.slice(0, (l.size() + 2) / 2))
	ps.sort_custom(func(p1, p2): return (p1[0] as Vector3).z < (p2[0] as Vector3).z)
	for i in ps.size() - 1:
		var a: Vector3 = ps[i][ps[i].size() - 1]
		var b: Vector3 = ps[i + 1][0]
		var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.2, b + Vector3.UP * 1.2, 1)
		var hit: Dictionary = city.get_world_3d().direct_space_state.intersect_ray(q)
		print("BRIDGEWALK gap %s to %s: %.1f m, no_foot_between %s, lanes over 6 m %s, wall %s" % [_round(a), _round(b), a.distance_to(b),
			city.no_foot_between(a, b), city.lanes_between(a, b, 6.0), "none" if hit.is_empty() else str((hit["collider"] as Node).get_path()).right(50)])


## The bridge's line: its direction from its first end, how far along it and across it a place lies, its length.
func _dir() -> Vector3:
	return (SOUTH - NORTH).normalized()


func _along(p: Vector3) -> float:
	return Vector3(p.x - NORTH.x, 0, p.z - NORTH.z).dot(_dir())


func _across(p: Vector3) -> float:
	return Vector3(p.x - NORTH.x, 0, p.z - NORTH.z).dot(_dir().cross(Vector3.UP))


func _long() -> float:
	return NORTH.distance_to(SOUTH)


func _metres(net, way: PackedInt32Array) -> float:
	if way.size() < 2:
		return INF
	var m := 0.0
	for i in way.size() - 1:
		m += net.points[way[i]].distance_to(net.points[way[i + 1]])
	return m


func _physics_process(delta: float) -> void:
	_t += delta
	_hold_me()
	if city != null and city.ways != null and main.map_id == "base:region":
		_watch_falls()
		if _fall_break and not _guest and not _walkers.is_empty():
			_make_fall()
	for w: Dictionary in _walkers:
		var n: Node = w["node"]
		if w["done"] or not is_instance_valid(n):
			continue
		w["secs"] = float(w["secs"]) + delta
		var feet: Vector3 = n.global_position + Vector3.DOWN * 0.95
		if city.in_lanes(feet) and not n.on_crossing():
			w["road"] = float(w["road"]) + delta
		var top: float = city.ways.deck_under(feet.x, feet.z)
		if not is_nan(top) and top - city.height(feet.x, feet.z) > 2.0:
			w["low"] = maxf(float(w["low"]), top - feet.y)
		elif _over_river(feet):
			w["low"] = maxf(float(w["low"]), 99.0)      # (off the deck's side, over the water)
		if n.get("arrived") or Vector2(feet.x - w["goal"].x, feet.z - w["goal"].z).length() < 2.5:
			w["done"] = true


## The deck's top over the river level with p along the bridge, whether p is on it, past its side or under it;
## NAN off the river and further than SIDE from the middle.
func _deck_beside(p: Vector3) -> float:
	if absf(_across(p)) > SIDE or _along(p) < 0.0 or _along(p) > _long():
		return NAN
	var mid := NORTH + _dir() * _along(p)
	var top: float = city.ways.deck_under(mid.x, mid.z)
	return top if not is_nan(top) and top - city.height(p.x, p.z) > 2.0 else NAN


## Everybody there is, each physics frame, on the host and on the guest alike.
func _watch_falls() -> void:
	for n: Node3D in get_tree().get_nodes_in_group("npcs"):
		var feet: Vector3 = n.global_position + Vector3.DOWN * 0.95
		var top := _deck_beside(feet)
		var id := n.get_instance_id()
		if is_nan(top) or _fell.has(id):
			continue
		if absf(feet.y - top) <= 0.6 and absf(_across(feet)) <= PAVED.y:
			_on_deck[id] = _t
		elif feet.y < top - FALL_MOST and _t - float(_on_deck.get(id, -INF)) <= FELL_WITHIN:
			_fell[id] = "%s at %s, %.1f m from the middle%s" % [n.name, _round(feet), absf(_across(feet)), ", dead" if n.get("dead") else ", knocked" if float(n.get("knocked")) > 0.0 else ""]
			print("BRIDGEWALK fell: %s (deck %.2f)" % [_fell[id], top])


## The made fault: a person on the footway beside the host, 3 s later over the parapet, every 15 s.
func _make_fall() -> void:
	_faller_t += get_physics_process_delta_time()
	if _faller == null and _faller_t > 15.0:
		var on := NORTH + _dir() * (_along(STAND) + 12.0) + _dir().cross(Vector3.UP) * 5.8
		var top: float = city.ways.deck_under(on.x, on.z)
		_faller = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), Vector3(on.x, top + 1.1, on.z)), "path": [on, on + _dir() * 30.0], "path_i": 1, "transient": true})
		_faller_t = 0.0
	elif is_instance_valid(_faller) and _faller_t > 3.0:
		_faller.global_position += _dir().cross(Vector3.UP) * 2.4 + Vector3.UP * 0.3
		_faller = null
		_faller_t = 0.0


## The guest: stands where the host does and watches the people on the deck.
func _run_guest() -> void:
	_put_me()
	var seen := 0.0
	var under := 0.0
	var tracks := {}                 # a person's name -> [lowest along, highest along, frames on the deck, first seen s, last seen s]
	var until := _t + GUEST_SECS
	var best := 0.0
	while _t < until:
		await get_tree().physics_frame
		for n: Node3D in get_tree().get_nodes_in_group("npcs"):
			var feet: Vector3 = n.global_position + Vector3.DOWN * 0.95
			var top := _deck_beside(feet)
			var land: float = city.height(feet.x, feet.z)
			if is_nan(top) or absf(_across(feet)) < PAVED.x - 0.5:
				continue                      # (only over the river, on a pavement, under it or past its side)
			if absf(feet.y - top) <= 0.6:
				seen += 1.0 / 60.0
				var al := _along(feet)
				var k := str(n.name)
				var tr: Array = tracks.get(k, [al, al, 0, _t, _t])
				tr[0] = minf(tr[0], al)
				tr[1] = maxf(tr[1], al)
				tr[2] += 1
				tr[4] = _t
				tracks[k] = tr
				best = maxf(best, tr[1] - tr[0])
			elif feet.y < top - FALL_MOST and (feet.y > land + 1.0 or city.water_over(feet) > feet.y):
				under += 1.0 / 60.0       # (falling, or in the water)
				if int(under * 60.0) % 60 == 1:
					print("BRIDGEWALK guest under: %s at %s deck %.2f land %.2f" % [n.name, _round(feet), top, land])
		if best >= SPAN_MIN and seen >= 5.0 and _t > until - GUEST_SECS + GUEST_LEAST and under <= 0.5:
			break
	# one tracked person must have gone along the deck between two places SPAN_MIN apart, in time that a walk
	# explains (not a frozen copy: a person standing still has no span; not 10 people for 31 frames)
	var walker := ""
	for k: String in tracks:
		var tr: Array = tracks[k]
		var secs: float = maxf(float(tr[4]) - float(tr[3]), 0.01)
		if tr[1] - tr[0] >= SPAN_MIN and tr[2] >= 120 and (tr[1] - tr[0]) / secs <= 4.0:
			walker = k
	for k: String in tracks:
		print("BRIDGEWALK guest track %s: along %.0f to %.0f, %d frames, %.0f to %.0f s" % [k, tracks[k][0], tracks[k][1], tracks[k][2], tracks[k][3], tracks[k][4]])
	print("BRIDGEWALK guest fell: %s: %d people seen on the deck, %d fell from it %s" % ["ok" if _fell.is_empty() else "FAIL", _on_deck.size(), _fell.size(), _fell.values()])
	var ok := seen >= 5.0 and under <= 0.5 and walker != "" and _fell.is_empty()
	print("BRIDGEWALK guest walked: %s: a person on the deck at its height for %.1f s (5 at least), under it for %.1f s (0.5 at most), one walker moving along it %.0f m (%.0f at least; %s)" % ["ok" if ok else "FAIL", seen, under, best, SPAN_MIN, "walker " + walker if walker != "" else "none moved"])
	print("BRIDGEWALK guest: %s" % ("PASS" if ok else "FAIL"))


func _on_bridge(loop: Array) -> bool:
	for p: Vector3 in loop:
		if absf(_across(p)) > 15.0 or _along(p) < -5.0 or _along(p) > _long() + 5.0:
			return false
	return true


func _over_river(p: Vector3) -> bool:
	if absf(_across(p)) > 20.0 or _along(p) < 40.0 or _along(p) > _long() - 40.0:
		return false
	var mid := NORTH + _dir() * _along(p)
	var top: float = city.ways.deck_under(mid.x, mid.z)
	return not is_nan(top) and city.height(p.x, p.z) < top - 2.0 and is_nan(city.ways.deck_under(p.x, p.z))


## The net's point nearest p: on the bridge's footway (on), or on any other loop (not on), within 30 m.
func _nearest(net, bridge: Dictionary, p: Vector3, on: bool) -> int:
	var best := -1
	var best_d := INF
	for i in net.points.size():
		if bridge.has(net.loop_of[i]) != on:
			continue
		var d := Vector2(net.points[i].x - p.x, net.points[i].z - p.z).length()
		if d < best_d:
			best_d = d
			best = i
	return best if best_d < 30.0 else -1


func _at(net, i: int) -> String:
	return "none within 30 m" if i < 0 else str(_round(net.points[i]))


static func _round(v: Vector3) -> Vector3:
	return Vector3(snappedf(v.x, 0.1), snappedf(v.y, 0.1), snappedf(v.z, 0.1))


func _put_me() -> void:
	var top: float = city.ways.deck_under(STAND.x, STAND.z)
	_stand = Vector3(STAND.x, (top if not is_nan(top) else city.height(STAND.x, STAND.z)) + 1.0, STAND.z)
	me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _hold_me() -> void:
	if _stand != Vector3.INF and me != null and me.global_position.distance_to(_stand) > 1.5:
		me.global_position = _stand
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO
