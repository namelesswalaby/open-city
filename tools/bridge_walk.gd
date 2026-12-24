extends Node
## Check: people walk over a bridge (item 807; the audit of 2026-12-22, docs/towns/oxgate_traps.md 7: "Nobody in
## the game walks over a bridge"). One bridge first: the south bridge on region.json (mods/base/people/footways.json
## "bridges"), the west bridge, z -450 from x -750 west to -1350, over the river west of the city. (The south bridge
## was tried first: both slip roads to the east-west road meet it at its south end, and nobody walks across a slip
## road, city.NO_FOOT_KINDS, so its north and south pavements cannot be joined by a footway.)
##     -- --host --bridgewalk --map=base:region            (host; the guest: --bridgewalk=guest)
##     ... --bridgewalk-break=joint                        the footway's ends drawn back 60 m off the
##                                                         pavements (city.bridge_joint false): must FAIL
## The host stands on the deck's verge, mid-river; the squares at both ends are kept alive (city.extra_anchors,
## as a player there would). It asks:
##   footway  each side of the bridge has a footway handed out with the pavements (city.pavement_loops), and every
##            place of it over the deck lies on the deck's top and kerb (ways.deck_under) within 0.3 m;
##   joint    in the walkers' network (core/walk_net.gd) over the pavements handed out, at each end of each
##            side, a block's pavement within JOINT_MOST (not the bridge's own) has a route onto the footway's end no
##            longer than JOINT_MOST metres;
##   walked   a person is sent from pavement to pavement as an errand (on a route the network finds and
##            with its crossings, as ambient.gd sends one): from its first end to its far one down the west side, and another back, far end to first, down the east side; the squares round them are kept alive. They must get to the far
##            pavement within WALK_SECS, no more than ROAD_MOST of their time in a road's lanes off a crossing
##            (city.in_lanes), and never more than FALL_MOST under the deck over the river;
##   guest    (the guest's log) a guest standing at the same place sees a person on a footway over the river at
##            the deck's height for 5 s or more, and one falling from it or in the water under it for no more
##            than half a second.
##     ... --bridgewalk-at=main       (the guest's too)    Main Street's bridge over Oxgate's gorge instead. Its pavement ends on the west bank, so
##                                                         a person walks out along each side and home again, from Water Street; the joint is asked for
##                                                         there alone. Besides: they stay on the footway between the banks, nobody is knocked down
##                                                         (the traffic is on), and "own": one of the town's own people is seen to go along the deck
##     ... --bridgewalk-break=unlisted                     the bridge taken off the list (mods/base/people/footways.json): must FAIL
##     ... --bridgewalk-at=main --bridgewalk-break=wall    a field's dry wall across the west end's footway, as until 2026-12-24: "clear" must FAIL
##     ... --bridgewalk-at=main --bridgewalk-count         judges nothing: how many people are at Main's west end, on the bridge and off it
## Ends BRIDGEWALK: PASS or FAIL; the guest BRIDGEWALK guest: PASS or FAIL.

const WalkNet := preload("res://core/walk_net.gd")
var BRIDGE := "west_bridge"
var NORTH := Vector3(-750.0, 0.0, -450.0)     # its first end (the east one; "north" from the first bridge tried)
var SOUTH := Vector3(-1350.0, 0.0, -450.0)    # its far end
var STAND := Vector3(-1050.0, 0.0, -445.0)    # a verge, mid-river
var LIE := 6.2                                # the footway off the way's middle (avenue_suburb's pavement)
const JOINT_MOST := 40.0
var WALK_SECS := 540.0         # (620 m from pavement to pavement: 392 s at a walker's pace)
const ROAD_MOST := 0.03
const FALL_MOST := 1.0
const GUEST_SECS := 420.0
const SPAN_MIN := 40.0
# --bridgewalk-at=main: Main Street's bridge over Oxgate's gorge. Its pavement ends on the west bank, where nobody has anywhere to go on to: they turn back.
const KERB := 7.3                # its footway, from the kerb's back to the railing's face, off the road's middle
const RAILING := 10.64
const OFF_MOST := 1.0            # seconds a person may be off that footway between the two banks
const OWN_SPAN := 20.0           # metres one of the town's own people must be seen to go along the deck

var main: Node
var me: Node3D
var city: Node
var _stand := Vector3.INF
var _guest := false
var _walkers: Array = []         # each {node, goal, from, road, secs, low, done}
var _t := 0.0
var _main := false               # --bridgewalk-at=main
var _own := {}                   # --bridgewalk-at=main: the town's own people on the deck: name -> [lowest along, highest]


func run(m: Node) -> void:
	main = m
	_guest = OS.get_cmdline_user_args().has("--bridgewalk=guest")
	_main = OS.get_cmdline_user_args().has("--bridgewalk-at=main")
	if _main:
		BRIDGE = "row_5_1, Main Street's bridge"
		NORTH = Vector3(-8050.0, 0.0, 7950.0)
		SOUTH = Vector3(-8450.0, 0.0, 7950.0)
		STAND = Vector3(-8250.0, 0.0, 7955.3)      # (the paved shoulder: clear of the lane and of the footway)
		LIE = 9.15
		WALK_SECS = 700.0                          # (there and back: 800 m)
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
	if OS.get_cmdline_user_args().has("--bridgewalk-break=unlisted"):      # (the made fault: the bridge taken off the list)
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("bridges") is Array:
				file["bridges"] = []
		city._bridge_walks = null
		city._bridge_ends = null
		city._lane_cache.clear()
	if OS.get_cmdline_user_args().has("--bridgewalk-count"):
		await _count()
		return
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
	if _main:
		var stood := ""                 # clear: nothing stands across either footway where it ends on the west bank
		for sd: float in [-1.0, 1.0]:
			for off: float in [KERB + 0.5, LIE, RAILING - 0.3]:
				for up: float in [0.4, 1.0]:
					var mid: Vector3 = SOUTH + _dir().cross(Vector3.UP) * sd * off
					var y: float = city.height(mid.x, mid.z)
					var a: Vector3 = mid - _dir() * 4.0
					var b: Vector3 = mid + _dir() * 4.0
					var q := PhysicsRayQueryParameters3D.create(Vector3(a.x, y + up, a.z), Vector3(b.x, y + up, b.z), 1)
					var hit: Dictionary = city.get_world_3d().direct_space_state.intersect_ray(q)
					if not hit.is_empty() and stood == "":
						stood = "%s at %s" % [str((hit["collider"] as Node).get_path()).right(40), _round(hit["position"])]
		print("BRIDGEWALK clear: %s: across the footways' west end, 4 m either side of it: %s" % ["ok" if stood == "" else "FAIL", "nothing" if stood == "" else stood])
		if stood != "":
			fails.append("clear")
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
		for ends_at in 2:
			var e: Vector3 = all[0] if ends_at == 0 else all[all.size() - 1]
			var a := _nearest(net, bridge_loops, e, false)
			var b := _nearest(net, bridge_loops, e, true)
			if _main and ends_at > 0:      # (no pavement goes on from the far end)
				pave[side].append(b)
				joint_ok = joint_ok and b >= 0
				print("BRIDGEWALK far end %s side: the footway ends at %s; they turn back" % [side, _at(net, b)])
				continue
			var way: PackedInt32Array = PackedInt32Array() if a < 0 or b < 0 else net.route(a, b)
			for i in net.points.size():      # (the nearest corner's pavement may be joined round about: Main Street's north footway is joined to the south corner's)
				if b >= 0 and _metres(net, way) > JOINT_MOST and not bridge_loops.has(net.loop_of[i]) and net.points[i].distance_to(net.points[b]) <= JOINT_MOST:
					var twin: PackedInt32Array = net.route(i, b)
					if _metres(net, twin) < _metres(net, way):
						way = twin
						a = i
			var metres := _metres(net, way)
			var ok := metres <= JOINT_MOST
			print("BRIDGEWALK joint %s side, %s end: %s: from the pavement at %s onto the footway at %s: %s" % [side, "first" if _along(e) < _long() * 0.5 else "far", "ok" if ok else "FAIL",
				_at(net, a), _at(net, b), "%.1f m (%.0f at most)" % [metres, JOINT_MOST] if way.size() >= 2 else "no route"])
			if not ok and a >= 0 and b >= 0:
				_gap(net.points[a], net.points[b])
			joint_ok = joint_ok and ok
			pave[side].append(a)
	if not joint_ok:
		fails.append("joint")
	# walked (this piece of item 807: from the first end to the far one down one side; the other way comes next)
	var walk_ok := false
	if joint_ok:
		var way: PackedInt32Array = net.route(pave["west"][0], pave["west"][1])
		var back: PackedInt32Array = net.route(pave["east"][1], pave["east"][0])   # the walk back, far end to first, the other side
		if _main:                       # (each side there and back)
			way = _there_and_back(way)
			back.reverse()
			back = _there_and_back(back)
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
		walk_ok = _walkers.size() == 2 and _walkers[0]["from"] != _walkers[1]["from"]
		for w: Dictionary in _walkers:
			var road: float = float(w["road"]) / maxf(float(w["secs"]), 0.001)
			var ok: bool = w["done"] and road <= ROAD_MOST and float(w["low"]) <= FALL_MOST
			print("BRIDGEWALK walked %s: %s: %s in %.0f s, %.1f%% of it in a road's lanes off its crossings (%.0f%% at most), at most %.2f m under the deck over the river (%.1f at most)" % [w["from"], "ok" if ok else "FAIL",
				"got to the far pavement" if w["done"] else "did not get to the far pavement (at %s)" % [_round(w["node"].global_position) if is_instance_valid(w["node"]) else "gone"],
				float(w["secs"]), road * 100.0, ROAD_MOST * 100.0, float(w["low"]), FALL_MOST])
			if _main:
				var kept: bool = float(w["off"]) <= OFF_MOST and not w["hit"]
				print("BRIDGEWALK kept %s: %s: %.0f m out along the bridge of %.0f and home again; off the footway for %.1f s (%.1f at most)%s; %s" % [w["from"], "ok" if kept else "FAIL", float(w["far"]), _long(),
					float(w["off"]), OFF_MOST, ", last at %s" % _round(w["off_at"]) if float(w["off"]) > 0.0 else "", "KNOCKED DOWN" if w["hit"] else "never knocked down"])
				ok = ok and kept
			walk_ok = walk_ok and ok
	if not walk_ok:
		fails.append("walked")
	if _main:
		var best := 0.0
		for k: String in _own:
			best = maxf(best, _own[k][1] - _own[k][0])
		var own_ok := best >= OWN_SPAN
		print("BRIDGEWALK own: %s: %d of the town's own people on the deck's footways while these walked, the furthest any went along it %.0f m (%.0f at least)" % ["ok" if own_ok else "FAIL", _own.size(), best, OWN_SPAN])
		if not own_ok:
			fails.append("own")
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
	_walkers.append({"node": node, "goal": route[route.size() - 1], "from": ("north side" if _across(route[route.size() / 2]) > 0.0 else "south side") if _main else "first end to far" if _along(start) < _long() * 0.5 else "far end to first", "road": 0.0, "secs": 0.0, "low": 0.0, "done": false,
		"far": 0.0, "off": 0.0, "off_at": Vector3.ZERO, "hit": false})


## A route's places there, and the same places home.
func _there_and_back(way: PackedInt32Array) -> PackedInt32Array:
	var home := way.duplicate()
	home.reverse()
	return way + home.slice(1)


## --bridgewalk-count: how many of the town's people are at Main's west end, on its bridge and off it, a player standing at the corner of Water Street: the
## mean over 180 s, looked at once a second, after 60 s to settle. Judges nothing.
func _count() -> void:
	STAND = Vector3(-8036.0, 0.0, 7960.0)
	_put_me()
	for i in 3600:
		city.refresh()
		await get_tree().physics_frame
	var on := 0.0
	var off := 0.0
	for i in 180:
		for j in 60:
			await get_tree().physics_frame
		for n: Node3D in get_tree().get_nodes_in_group("npcs"):
			if n.global_position.distance_to(me.global_position) > 110.0:
				continue
			if _along(n.global_position) > 10.0 and absf(_across(n.global_position)) < 12.0:
				on += 1.0 / 180.0
			else:
				off += 1.0 / 180.0
	print("BRIDGEWALK count: at Main's west end, within 110 m of the player: %.1f people on the bridge, %.1f off it (the mean over 180 s)%s" % [on, off, ", the bridge off the list" if OS.get_cmdline_user_args().has("--bridgewalk-break=unlisted") else ""])
	get_tree().quit(0)


## No route: why the side's pieces are not joined (what walk_net's _can_cross asks of the gap between them).
func _why_apart(loops: Array) -> void:
	var ps: Array = loops.map(func(l): return l.slice(0, (l.size() + 2) / 2))
	ps.sort_custom(func(p1, p2): return (p1[0] as Vector3).z < (p2[0] as Vector3).z)
	for i in ps.size() - 1:
		var a: Vector3 = ps[i][ps[i].size() - 1]
		var b: Vector3 = ps[i + 1][0]
		_gap(a, b)


func _gap(a: Vector3, b: Vector3) -> void:
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.2, b + Vector3.UP * 1.2, 1)
	var hit: Dictionary = city.get_world_3d().direct_space_state.intersect_ray(q)
	print("BRIDGEWALK gap %s to %s: %.1f m, no_foot_between %s, in lanes too long %s, wall %s" % [_round(a), _round(b), a.distance_to(b),
		city.no_foot_between(a, b), city.lanes_between(a, b, float(WalkNet.conf()["lane_most"])), "none" if hit.is_empty() else "%s at %s" % [str((hit["collider"] as Node).get_path()).right(50), _round(hit["position"])]])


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
	if _main and not _guest and not _walkers.is_empty() and Engine.get_physics_frames() % 30 == 0:
		for n: Node3D in get_tree().get_nodes_in_group("npcs"):
			if _walkers.any(func(w): return w["node"] == n):
				continue
			var at: Vector3 = n.global_position + Vector3.DOWN * 0.95
			var top: float = city.ways.deck_under(at.x, at.z)
			if is_nan(top) or absf(at.y - top) > 0.6 or absf(_across(at)) < KERB - 0.1 or absf(_across(at)) > RAILING:
				continue
			var al := _along(at)
			var tr: Array = _own.get(str(n.name), [al, al])
			_own[str(n.name)] = [minf(tr[0], al), maxf(tr[1], al)]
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
		if _main:
			var al := _along(feet)
			_note(w, n, feet)
			w["far"] = maxf(float(w["far"]), al)
			if al > 15.0 and al < _long() - 8.0 and (absf(_across(feet)) < KERB - 0.1 or absf(_across(feet)) > RAILING):
				w["off"] = float(w["off"]) + delta
				w["off_at"] = feet
			w["hit"] = w["hit"] or n.get("dead") == true or float(n.get("knocked") if n.get("knocked") != null else 0.0) > 0.0
			if float(w["far"]) < _long() - 12.0:
				continue                  # (home is where they set out from: not there until they have been to the far end)
		if n.get("arrived") or Vector2(feet.x - w["goal"].x, feet.z - w["goal"].z).length() < 2.5:
			w["done"] = true


## What befalls one of the two on the way, the moment it does: hurt, knocked down, frightened or angry, with the nearest vehicle and person.
func _note(w: Dictionary, n: Node, feet: Vector3) -> void:
	var now := {"health": float(n.get("health")), "down": float(n.get("knocked")) > 0.0, "scared": float(n.get("scared")) > 0.0, "angry": float(n.get("angry")) > 0.0}
	var was: Dictionary = w.get("was", now)
	w["was"] = now
	var what: Array = []
	if now["health"] < was["health"] - 0.5:
		what.append("hurt %.0f" % (was["health"] - now["health"]))
	for k: String in ["down", "scared", "angry"]:
		if now[k] and not was[k]:
			what.append(k)
	if what.is_empty():
		return
	var near := {}
	for g: String in ["vehicles", "npcs", "players"]:
		for o: Node3D in get_tree().get_nodes_in_group(g):
			var d := o.global_position.distance_to(n.global_position)
			if o != n and d < float(near.get(g, [INF])[0]):
				var v = o.get("linear_velocity")
				near[g] = [d, "%s %.1f m off at %s, %.1f m/s" % [str(o.get("def_id") if o.get("def_id") != null else o.name), d, _round(o.global_position), v.length() if v is Vector3 else 0.0]]
	print("BRIDGEWALK event at %.1f s, %s, at %s, moving %.1f m/s: %s; danger %s, why '%s'; nearest: %s" % [_t, w["from"], _round(feet), (n.linear_velocity as Vector3).length(), ", ".join(what),
		str(n.get("_danger")), str(n.get("_why")), "; ".join(near.values().map(func(x): return x[1]))])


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
			var top: float = city.ways.deck_under(feet.x, feet.z)
			var land: float = city.height(feet.x, feet.z)
			if is_nan(top) or top - land <= 2.0 or absf(absf(_across(feet)) - LIE) > 1.5:
				continue                      # (only the footways' people over the river: not a walker on the bank under it)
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
		if best >= SPAN_MIN and seen >= 5.0 and _t > until - GUEST_SECS + 20.0 and under <= 0.5:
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
	var ok := seen >= 5.0 and under <= 0.5 and walker != ""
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
