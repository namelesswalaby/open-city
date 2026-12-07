extends Node
## Check, every half: everything at once (pool P7; Claudia, 2026-12-06 23:05). Started by
## tools/everything.py: one host and two guests, headless, each with --stalls and a kept-city cache
## of its own, on the game's own map (the region), with the town's people and traffic as the rules
## have them (twice the people since Iteration 242). The host leads the three players together
## through five stops, about five minutes of play in all:
##     home     the host stands a home (the houseboat, on the land by the spawn, as the homes checks
##              do) on every machine; guest 1 takes it at its door, opens it and goes in; the host
##              and guest 2 walk and shoot outside it.
##     metro    all three stand in the Ditch Line's box at South Ditch (under the land), between the
##              tracks, while the trains go by on the clock (one every 40 s each way).
##     mill     all three at the mill's sluice lever: guest 2 shuts the water, the host opens it.
##     town     Stanehollow's cross: each gets a car put beside it and drives off down Quarry Road.
##     city     back at the spawn: all three walk and shoot among the people.
## Each copy prints, at the end of each stop, its own frames (the worst, how many over 60 ms, apart
## from the first ARRIVE seconds, when the ground is being built round a player just moved), its
## link's bytes each way, the bodies (all, and the moving ones) and collision shapes, the nodes, the people
## and the vehicles it has; the STALL lines (tools/stalls.gd) say what ran in a slow frame, and each
## stop is note()d to it. Verdicts on the host (E1 to E9), then EVERYTHING host: PASS or FAIL.
##   E1  both guests join.
##   E2  home: guest 1 holds the home (the host's word), its door open, and the host sees it inside.
##   E3  home: guest 1's own machine agrees: told it is theirs, and inside.
##   E4  metro: every player stood in the line's box (its floor under their feet, on their own
##       machine) and at least one train's cars were made on each machine while they were there.
##   E5  metro: nobody was lifted out of the box onto the land, nobody fell through its floor
##       (players' `lifted` counts and the box's floor, every half second on the host).
##   E6  mill: guest 2's press shut the water (the host's word), the host's opened it again, and
##       each guest's own machine follows (the wheel stands still while shut).
##   E7  town: every player drove its car at least 20 m (the host's copy of the car).
##   E8  every player's shots reached the host (at least 6 each, over the stops that shoot).
##   E9  nobody ever under the floor they stand over (city.stand_on: the land, or a line's box),
##       more than 2 m, every half second, after the arrival seconds of each stop.
## --everything-break=lift (the host, and every guest): the box is not asked about when a player is
## found under the land (core/player.gd's LIFT_OLD), so players in the tunnel are lifted: E5 must FAIL.

const ARRIVE := 6.0                # seconds after a stop's move: ground being built, not counted
const UNDER := 2.0
const SHOTS_LEAST := 6
const DRIVEN_LEAST := 20.0
const HOME_ID := "_all_home"
const MILL := "mill"
const MILL_CELL := Vector2i(-64, -67)
const TOWN := Vector3(7050.0, 0.0, 5450.0)     # Quarry Road, west of Stanehollow's cross (tools/town_traffic.gd)
const METRO_LINE := "ditch_line"
const METRO_AT := 63                           # the run's point at South Ditch station (under)
const STOPS := [["home", 45.0], ["metro", 85.0], ["mill", 40.0], ["town", 55.0], ["city", 45.0]]

var main: Node
var me: Node3D
var failed := 0
var role := 0                      # 0 the host, 1 guest 1, 2 guest 2
var stop_name := ""
var stop_t0 := 0.0
var _frames: Array = []            # ms, frames of this stop after ARRIVE
var _arrive_worst := 0.0
var _last_us := 0
var _shots: Dictionary = {}
var _told: Dictionary = {}         # host: role -> what that guest said at the end of a stop
var _done_stop: Dictionary = {}    # host: peers that finished the stop
var _guests: Array = []            # host: guest peer ids, guest 1 first
var _under: Array = []
var _lifted0: Dictionary = {}
var _train_seen := false
var _in_box := false
var _cars: Dictionary = {}         # host: peer -> {car, last, most}
var _home_entry: Dictionary = {}


func run(m: Node) -> void:
	main = m
	name = "Everything"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_last_us = Time.get_ticks_usec()
	if not multiplayer.is_server():
		await _wait(600.0)
		print("EVERYTHING guest: the host never ended it")
		_quit(1)
		return
	for rule in ["base:police"]:
		Rules.set_value(rule, 0)        # (shots bring the police: not under test)
	Rules.set_value("base:fall_harm", false)
	Rules.set_value("base:respawn_on_click", false)
	Hooks.on("weapon_fired", func(info: Dictionary): _shots[int(info.get("by", 0))] = int(_shots.get(int(info.get("by", 0)), 0)) + 1)
	var waited := 0.0
	while multiplayer.get_peers().size() < 2 and waited < 150.0:
		await _wait(0.5)
		waited += 0.5
	_guests = multiplayer.get_peers()
	_guests.sort()
	_say(_guests.size() >= 2, "E1 both guests join (%d after %.0f s)" % [_guests.size(), waited])
	if _guests.size() < 2:
		_end()
		return
	for i in _guests.size():
		set_role.rpc_id(_guests[i], i + 1)
	# The home, stood on every machine (the same entry).
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var at := spawn + Vector3(16, 0, 0)
	var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
	_home_entry = {"id": HOME_ID, "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65}
	var why: String = main.homes.place(_home_entry)
	if why != "":
		print("EVERYTHING the home did not stand: ", why)
	main.homes._publish()
	stand.rpc(_home_entry)
	await _wait(3.0)
	_watch_under()
	for st in STOPS:
		await _host_stop(str(st[0]), float(st[1]))
	_verdicts()
	for p in _guests:
		finish.rpc_id(p)
	# Both guests let go at once. The host's next poll sends the word (one frame); then it stops for
	# half a second, so that both links have ended before it polls again: two leaves in one poll, every
	# run (the case core/main.gd's deferred leave handler is for; with it put back the game's own
	# messages to the gone link print ERROR, and the runner fails).
	await get_tree().process_frame
	await get_tree().process_frame
	OS.delay_msec(500)
	await _wait(3.0)
	_end()


@rpc("authority", "call_remote", "reliable")
func set_role(r: int) -> void:
	role = r


@rpc("authority", "call_remote", "reliable")
func stand(entry: Dictionary) -> void:
	_home_entry = entry
	var why: String = main.homes.place(entry)
	if why != "":
		print("EVERYTHING guest: the home did not stand: ", why)


## Host: one stop, everyone together.
func _host_stop(what: String, length: float) -> void:
	_done_stop.clear()
	for p in _guests:
		begin.rpc_id(p, what, length)
	await _stop(what, length)
	_host_reports[what] = _report.duplicate()
	var w := 0.0
	while _done_stop.size() < _guests.size() and w < 20.0:
		await _wait(0.5)
		w += 0.5


@rpc("authority", "call_remote", "reliable")
func begin(what: String, length: float) -> void:
	await _stop(what, length)
	stop_done.rpc_id(1, what, _report)


var _report: Dictionary = {}


@rpc("any_peer", "call_remote", "reliable")
func stop_done(what: String, said: Dictionary) -> void:
	var peer := multiplayer.get_remote_sender_id()
	_done_stop[peer] = true
	var r: Dictionary = _told.get(peer, {})
	r[what] = said
	_told[peer] = r


var _keep_y := false               # the spot's own height, not the land's


## Every copy: where its player goes for this stop, and what it does there.
func _spot(what: String) -> Vector3:
	_keep_y = false
	var side := Vector3(float(role - 1) * 4.0, 0, 0)
	match what:
		"home":
			var at: Array = _home_entry.get("at", [0, 0])
			var door: Node3D = (main.homes.places.get(HOME_ID, {}) as Dictionary).get("door")
			if role == 1 and door != null:
				_keep_y = true
				return door.global_position + Vector3.UP * 0.2
			return Vector3(float(at[0]) - 12.0, 0, float(at[1]) + float(role) * 5.0)
		"metro":
			var line: Dictionary = (main.map.get("lines", []) as Array)[0]
			var run_v = line.get("run", [])
			var pts: Array = JSON.parse_string(run_v) if run_v is String else run_v
			var a: Array = pts[METRO_AT + role]          # along the line a step apart, between the tracks
			return Vector3(float(a[0]), INF, float(a[2]) if a.size() > 3 else float(a[1]))
		"mill":
			var lv: Array = main.sluice.levers(MILL)
			if not lv.is_empty():
				var lever: Node3D = lv[0]
				var off: float = [-1.0, -3.5, 1.0][role]     # (the host and guest 2 press: inside the lever's 2 m; guest 1 watches from beyond it)
				_keep_y = true
				return lever.global_position + lever.global_basis.x.normalized() * off + Vector3(0, 0.1, 0)
			return main.city.origin(MILL_CELL) + Vector3(50, 0, 50)
		"town":
			return TOWN + Vector3(float(role) * 30.0, 0, -4.0)    # (the car is put 4 m south of each, on the road's middle; 30 m apart, all facing west, so none drives into another's)
	var s: Array = main.map.get("spawn", [0, 1, 6])
	return Vector3(float(s[0]), float(s[1]), float(s[2])) + side * 2.0


## Move this copy's player to a spot and hold it there until the ground under it is built.
func _go(p: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.auto_move = false
	var city = main.city
	city.extra_anchors = [p]
	var t := 0.0
	while t < 40.0:
		var y: float = _floor_at(p) if p.y == INF else (p.y - 0.3 if _keep_y else main.ground(Vector3(p.x, 0, p.z)).y)    # (the mill's lever and the home's door: their own height, not the land under them, which is inside the hull's solid)
		me.velocity = Vector3.ZERO
		me.global_position = Vector3(p.x, y + 0.3, p.z)
		if city.is_loaded(city.cell_of(me.global_position)) and t > 1.0:
			break
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	city.extra_anchors = []
	print("EVERYTHING %d at %s after %.1f s (%s)" % [role, me.global_position.snapped(Vector3.ONE * 0.1), t, stop_name])


## The metro's floor under (x, z): the line's box, found from the land's top downwards.
func _floor_at(p: Vector3) -> float:
	var top: float = main.city.surface(p.x, p.z)
	var y := top
	while y > top - 60.0:
		var u: Dictionary = main.city.under_at(Vector3(p.x, y, p.z))
		if not u.is_empty():
			return float(u["floor"])
		y -= 0.5
	return top


func _stop(what: String, length: float) -> void:
	stop_name = what
	var st = main.get_node_or_null("Stalls")
	if st != null:
		st.note("stop " + what)
	print("EVERYTHING stop %s begins" % what)
	_report = {}
	_train_seen = false
	_in_box = false
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if link != null and link.host != null:
		link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	if what == "mill":
		main.city.extra_anchors = [main.city.origin(MILL_CELL)]
		main.city.refresh(false, false)
		var w := 0.0
		while main.sluice.levers(MILL).is_empty() and w < 40.0:
			await _wait(0.5)
			w += 0.5
	await _go(_spot(what))
	stop_t0 = _now()
	_frames = []
	_arrive_worst = 0.0
	for p in main.players.get_children():
		_lifted0[int(p.get("peer_id"))] = int(p.get("lifted"))
	await _wait(ARRIVE)
	match what:
		"home":
			await _do_home(length)
		"metro":
			await _do_metro(length)
		"mill":
			await _do_mill(length)
		"town":
			await _do_town(length)
		_:
			await _walk_shoot(length - ARRIVE)
	var secs: float = maxf(1.0, _now() - stop_t0)
	var sent := 0
	var recv := 0
	if link != null and link.host != null:
		sent = link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		recv = link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	_frames.sort()
	var over := _frames.filter(func(f): return f > 60.0).size()
	var worst: float = _frames.back() if not _frames.is_empty() else 0.0
	var p99: float = _frames[int(_frames.size() * 0.99)] if not _frames.is_empty() else 0.0
	print("EVERYTHING %s frames %d: after arriving worst %.0f ms, 99th %.1f ms, %d over 60 ms; arriving worst %.0f ms" % [what, role, worst, p99, over, _arrive_worst])
	print("EVERYTHING %s link %d: sent %.1f kB/s, received %.1f kB/s" % [what, role, sent / 1000.0 / secs, recv / 1000.0 / secs])
	var c := _count(get_tree().current_scene, {"bodies": 0, "moving": 0, "shapes": 0})    # (Jolt's PhysicsServer3D.get_process_info says 0 for all: the tree is counted instead)
	print("EVERYTHING %s world %d: bodies %d, moving bodies %d, shapes %d, nodes %d, people %d, vehicles %d" % [what, role,
		c["bodies"], c["moving"], c["shapes"], int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		get_tree().get_nodes_in_group("npcs").size(), get_tree().get_nodes_in_group("vehicles").size()])
	_report["worst"] = worst
	_report["over"] = over
	print("EVERYTHING stop %s ends" % what)


## Bodies (every PhysicsBody3D), the moving ones (rigid, character, animatable) and collision shapes under a node.
func _count(n: Node, c: Dictionary) -> Dictionary:
	if n is PhysicsBody3D:
		c["bodies"] += 1
		if n is RigidBody3D or n is CharacterBody3D or n is AnimatableBody3D:
			c["moving"] += 1
	elif n is CollisionShape3D:
		c["shapes"] += 1
	for k in n.get_children():
		_count(k, c)
	return c


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	var ms := (now - _last_us) / 1000.0
	_last_us = now
	if stop_name == "" or stop_t0 == 0.0:
		return
	if _now() - stop_t0 < ARRIVE:
		_arrive_worst = maxf(_arrive_worst, ms)
	else:
		_frames.append(ms)


func _walk_shoot(seconds: float) -> void:
	me.weapon = "base:pistol"
	me.auto_move = true
	var t0 := _now()
	var next_shot := 0.0
	var next_turn := 2.0
	while _now() - t0 < seconds:
		await get_tree().physics_frame
		var t := _now() - t0
		if t >= next_turn:
			me.rotation.y += randf_range(-1.5, 1.5)
			next_turn = t + 2.5
		if t >= next_shot and me.vehicle == null and not me.dead:
			main.combat.pull_trigger("base:pistol", me.global_position - me.global_basis.z * 3.0 + Vector3.UP * 40.0)    # (into the sky)
			next_shot = t + 1.5
	me.auto_move = false


func _do_home(length: float) -> void:
	if role != 1:
		await _walk_shoot(length - ARRIVE)
		return
	var homes: Node = main.homes
	homes.request_take.rpc_id(1, HOME_ID)
	await _until(func(): return homes.state_of(HOME_ID) == multiplayer.get_unique_id(), 5.0)
	await _wait(1.2)
	homes.request_door.rpc_id(1, HOME_ID, false)
	await _until(func(): return not homes.is_locked(HOME_ID), 5.0)
	var wake: Node3D = (homes.places.get(HOME_ID, {}) as Dictionary).get("wake")
	if wake != null:
		me.velocity = Vector3.ZERO
		me.global_position = wake.global_position + Vector3.UP * 0.1
	await _wait(3.0)
	_report["mine"] = homes.state_of(HOME_ID) == multiplayer.get_unique_id()
	_report["open"] = not homes.is_locked(HOME_ID)
	_report["inside"] = homes.is_inside(HOME_ID, me.global_position)
	print("EVERYTHING home, guest 1: mine %s, open %s, inside %s (told \"%s\")" % [_report["mine"], _report["open"], _report["inside"], homes.last_answer.get(multiplayer.get_unique_id(), "")])
	var left := length - ARRIVE - (_now() - stop_t0 - ARRIVE)
	await _wait(maxf(0.0, left))
	if multiplayer.is_server():
		return
	# (stays inside: the host judges at the stop's end)


func _do_metro(length: float) -> void:
	var t0 := _now()
	var stood_in := false
	while _now() - t0 < length - ARRIVE:
		await _wait(0.5)
		if not main.city.under_at(me.global_position + Vector3.UP * 0.2).is_empty():
			stood_in = true
		if not main.trains.shown.is_empty():
			_train_seen = true
		if int((_now() - t0) * 2.0) % 10 == 0:
			var near := INF
			for k in main.trains.shown:
				for c in main.trains.shown[k]:
					if is_instance_valid(c):
						near = minf(near, (c as Node3D).global_position.distance_to(me.global_position))
			print("EVERYTHING metro %d at %.0f s: %s, the nearest car %.1f m, on the floor %s" % [role, _now() - t0, me.global_position.snapped(Vector3.ONE * 0.1), near, me.is_on_floor()])
	_report["in_box"] = stood_in
	_report["train"] = _train_seen
	_report["lifted"] = int(me.get("lifted")) - int(_lifted0.get(int(me.get("peer_id")), 0))
	print("EVERYTHING metro %d: in the box %s, a train's cars made %s, lifted out %d, at %s" % [role, stood_in, _train_seen, _report["lifted"], me.global_position.snapped(Vector3.ONE * 0.1)])


func _do_mill(length: float) -> void:
	var sl: Node = main.sluice
	var t0 := _now()
	if role == 2:
		sl.press(MILL)
	await _wait(4.0)
	_report["shut_seen"] = not sl.running(MILL)
	if multiplayer.is_server():
		_report["shut"] = not sl.running(MILL)
		await _wait(1.5)
		sl.press(MILL)
		await _wait(3.0)
		_report["opened"] = sl.running(MILL)
	print("EVERYTHING mill %d: shut seen %s, running now %s" % [role, _report["shut_seen"], sl.running(MILL)])
	await _walk_shoot(maxf(0.0, length - ARRIVE - (_now() - t0)))


func _do_town(length: float) -> void:
	if multiplayer.is_server():
		_put_car(multiplayer.get_unique_id())
	else:
		want_car.rpc_id(1)
	await _wait(1.5)
	var car: Node3D = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if (v as Node3D).global_position.distance_to(me.global_position) < 10.0 and int(v.get("driver_id")) == 0 and not bool(v.get("autopilot")):
			car = v
	if car != null:
		me.velocity = Vector3.ZERO
		var door: Vector3 = car.to_global(Vector3(1.6, 0, 0.3))
		me.global_position = main.ground(Vector3(door.x, 0.0, door.z)) + Vector3.UP * 0.2
		await _wait(0.6)
		me._use()
		await _wait(1.5)
	print("EVERYTHING town %d: in a car %s" % [role, me.vehicle != null])
	var t0 := _now()
	while _now() - t0 < length - ARRIVE - 12.0:
		await get_tree().physics_frame
		if me.vehicle != null:
			me.auto_drive = Vector3(0.5, 0.0, 0.0)     # (throttle, steer, brake: straight on, west down Quarry Road)
	me.auto_drive = null


@rpc("any_peer", "call_remote", "reliable")
func want_car() -> void:
	_put_car(multiplayer.get_remote_sender_id())


func _put_car(peer: int) -> void:
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null:
		return
	var at: Vector3 = main.ground(Vector3(body.global_position.x, 0.0, body.global_position.z + 4.0)) + Vector3.UP * 0.8    # (main.ground adds the land's height to the point's own: from 0)
	var b := Basis(Vector3.UP, -PI * 0.5)        # facing west (-x)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(b, at), "transient": true})
	print("EVERYTHING a car for %d: %s at %s" % [peer, car.name if car != null else "not made", at.snapped(Vector3.ONE * 0.1)])
	if car != null:
		_cars[peer] = {"car": car, "last": Vector3.ZERO, "most": 0.0}


func _watch_under() -> void:
	while true:
		await _wait(0.5)
		for id in _cars:
			var d: Dictionary = _cars[id]
			var car = d["car"]
			if not is_instance_valid(car):
				continue                   # (taken away: a transient car nobody is near)
			if int(car.get("driver_id")) == id:
				if d["last"] != Vector3.ZERO:
					d["most"] = float(d["most"]) + car.global_position.distance_to(d["last"])
				d["last"] = car.global_position
			else:
				d["last"] = Vector3.ZERO
		if stop_t0 == 0.0 or _now() - stop_t0 < ARRIVE:
			continue
		for p in main.players.get_children():
			var at: Vector3 = (p as Node3D).global_position
			if not main.city.is_loaded(main.city.cell_of(at)):
				continue
			var fl: float = main.city.stand_on(at + Vector3.UP * 0.5)
			if at.y < fl - UNDER:
				_under.append("%d in %s, %.1f m under (%s)" % [int(p.get("peer_id")), stop_name, fl - at.y, at.snapped(Vector3.ONE)])


func _verdicts() -> void:
	var g1: int = _guests[0]
	var g2: int = _guests[1]
	var h1: Dictionary = (_told.get(g1, {}) as Dictionary).get("home", {})
	var host_sees: bool = main.homes.state_of(HOME_ID) == g1
	var body1: Node3D = main.players.get_node_or_null(str(g1))
	var inside_host: bool = body1 != null and _seen_inside
	_say(host_sees and _home_open and inside_host, "E2 home: the host's word, guest 1 holds it %s (state %d), its door open %s, the host saw it inside %s" % [host_sees, main.homes.state_of(HOME_ID), _home_open, inside_host])
	_say(bool(h1.get("mine", false)) and bool(h1.get("inside", false)), "E3 home: guest 1's own machine: %s (the host's answer to it: \"%s\")" % [h1, main.homes.last_answer.get(g1, "")])
	var m_all: Array = [_told_of(0, "metro")] + [(_told.get(g1, {}) as Dictionary).get("metro", {}), (_told.get(g2, {}) as Dictionary).get("metro", {})]
	var box_ok := true
	var lift := 0
	for r in m_all:
		box_ok = box_ok and bool((r as Dictionary).get("in_box", false)) and bool((r as Dictionary).get("train", false))
		lift += int((r as Dictionary).get("lifted", 0))
	_say(box_ok, "E4 metro: every player in the line's box, a train's cars made on every machine (host, guest 1, guest 2): %s" % [m_all])
	var metro_under := _under.filter(func(u): return " in metro," in str(u))
	_say(lift == 0 and metro_under.is_empty(), "E5 metro: lifted out of the box %d times, under its floor %d times %s" % [lift, metro_under.size(), metro_under.slice(0, 4)])
	var mh: Dictionary = _told_of(0, "mill")
	var mg1: Dictionary = (_told.get(g1, {}) as Dictionary).get("mill", {})
	var mg2: Dictionary = (_told.get(g2, {}) as Dictionary).get("mill", {})
	_say(bool(mh.get("shut", false)) and bool(mh.get("opened", false)) and bool(mg1.get("shut_seen", false)) and bool(mg2.get("shut_seen", false)),
		"E6 mill: guest 2 shut it (host %s), the host opened it (%s), guest 1 saw it shut %s, guest 2 %s" % [mh.get("shut"), mh.get("opened"), mg1.get("shut_seen"), mg2.get("shut_seen")])
	var drove := {}
	var short := 0
	for id in [1, g1, g2]:
		var m: float = float((_cars.get(id, {}) as Dictionary).get("most", 0.0))
		drove[id] = snappedf(m, 1.0)
		if m < DRIVEN_LEAST:
			short += 1
	for id in _cars:
		var car = _cars[id]["car"]
		print("EVERYTHING town, car of %d: %s" % [id, (car as Node3D).global_position.snapped(Vector3.ONE) if is_instance_valid(car) else "gone"])
	_say(short == 0, "E7 town: every player drove its car at least %.0f m: %s" % [DRIVEN_LEAST, drove])
	var few := 0
	for id in [1, g1, g2]:
		if int(_shots.get(id, 0)) < SHOTS_LEAST:
			few += 1
	_say(few == 0, "E8 every player's shots reached the host (at least %d): %s" % [SHOTS_LEAST, _shots])
	_say(_under.is_empty(), "E9 nobody under the floor they stand over (%d times): %s" % [_under.size(), _under.slice(0, 6)])


var _seen_inside := false
var _home_open := false


var _said_to_g1 := ""


func _physics_process(_d: float) -> void:
	if main == null or not multiplayer.is_server() or stop_name != "home" or _guests.is_empty():
		return
	var said: String = str(main.homes.last_answer.get(_guests[0], ""))
	if said != _said_to_g1:
		_said_to_g1 = said
		print("EVERYTHING home, the host answered guest 1: \"%s\"" % said)
	var body: Node3D = main.players.get_node_or_null(str(_guests[0]))
	if body != null and main.homes.is_inside(HOME_ID, body.global_position):
		_seen_inside = true
		_home_open = not main.homes.locked_on_host(HOME_ID)


func _told_of(_r: int, what: String) -> Dictionary:
	return _report if stop_name == what else _host_reports.get(what, {})


var _host_reports: Dictionary = {}


@rpc("authority", "call_remote", "reliable")
func finish() -> void:
	var s := main.get_node_or_null("Stalls")
	if s != null:
		s.report()
	print("EVERYTHING guest: done")
	multiplayer.multiplayer_peer.close()     # (at once, both guests together: two links that end in one poll of the host's)
	await _wait(0.5)
	_quit(0)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _say(ok: bool, what: String) -> void:
	print("EVERYTHING %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _until(cond: Callable, seconds: float) -> bool:
	var t := 0.0
	while t < seconds:
		if cond.call():
			return true
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return cond.call()


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	var s := main.get_node_or_null("Stalls")
	if s != null:
		s.report()
	print("EVERYTHING host: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	_quit(1 if failed else 0)


func _quit(code: int) -> void:
	await _wait(0.3)
	get_tree().quit(code)
