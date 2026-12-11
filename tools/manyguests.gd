extends Node
## Check, both halves: many guests at once (item 93; walaby, 2026-12-06, people wanting to test
## multiplayer). Started by tools/manyguests.py: one host and four guests, headless, each copy
## with --manyguests (and --stalls, so each prints its STALL and LINK lines).
##     -- --host --manyguests --stalls --port=24651
##     -- --join=127.0.0.1 --manyguests --stalls --port=24651          (four of these)
##     --manyguests-drop on one guest: once the minute starts, what it does no longer reaches the
##       host (its body's synchroniser is closed). G3, G4 and G5 must FAIL.
##     --manyguests-guests=N on the host: wait for N guests (default 4)
##     --manyguests-town on the host: play where the host starts, in the town, not on the runway
##       (cars run into buildings there, so G3 is not to be trusted)
## When all the guests are in, the host goes to the runway, gives each guest a place on a ring
## round it, and says go.
## Then every player, the host too, does the same minute by itself: walks (turning now and then)
## and fires a pistol for 18 s, has a car put beside it and gets in at its door, drives for 27 s,
## gets out and walks and fires again. Every second each guest tells the host where it is, where
## it sees every other player, where it was ten times a second, how much its link carried; the
## host compares where each guest sees each other player with where that player was at that
## moment by its own word (the copies' wall clocks: right on one machine, not across machines),
## and its own copy of each guest with the guest's word; every half second it looks for a player
## under the ground, and it counts every shot (weapon_fired) and how far each car was driven.
## Verdicts on the host (G1 to G7), then MANYGUESTS host: PASS or FAIL. The STALL and LINK
## limits are the runner's (tools/manyguests.py), which reads every copy's log.
##
## The chaos soak (pool P74, 2026-12-07: "three guests for thirty minutes of chaos"): every copy
## with --manyguests-chaos and --manyguests-length=SECONDS (tools/manyguests.py --chaos). The
## players stay in the square where the host starts and play the minute over and over; the police
## are on and every player is held at five stars (heat at the ladder's top, every second), so
## officers come and fire; every 20 s the host sets a traffic car alight near the square and every
## 30 s throws a grenade into it (never within 8 m of a player). A player who dies respawns where
## the game says and is brought back at the next minute. G4 and G5 are judged on the 99th
## percentile there (a respawn is a jump, and a jump is seen late once); the worst is reported.
## Each report also carries what the guest has of the world (vehicles, people, cars alight),
## compared with the host's own at the moment it lands. Extra verdicts:
##   G8  the police were there at five stars (every player at level 5 in 90% of the looks,
##       at least 3 units at once at some moment)
##   G9  fire: at least one car alight or grenade a minute
##   G10 every guest still joined at the end, none dropped

const LENGTH := 60.0               # seconds of play
const AT := Vector3(2000, 0, -400)  # on the airport's runway (tools/vehicles.gd): room to drive (--manyguests-town: where the host starts)
const RING := 24.0                 # metres from the host's start to each guest's
const SEE_FROM := 4.0              # seconds into the minute before a missing player counts (bodies arriving)
const VIEW_MEDIAN := 2.0           # metres: where a guest sees another, against the host's copy, half the time within this
const VIEW_WORST := 15.0           # ...and never further than this
const BEHIND_WORST := 8.0          # metres: the host's copy of a guest never this far from where the guest says it is
const UNDER := 2.0                 # metres under the ground: fallen through
const SHOTS_LEAST := 8             # shots each player must have fired that the host saw
const DRIVEN_LEAST := 60.0         # metres each player's car must have covered while they drove it (the path, half a second at a time)
const CYCLE := 60.0                # seconds: one round of walk, car, walk (the chaos soak repeats it)
const CHAOS_HEAT := 30.0           # the police ladder at the military (mods/base/police/response.json level_at): six stars, the military (item 479)
const CHAOS_PCTL := 0.99           # the chaos soak judges G4 and G5 on this percentile

var main: Node
var me: Node3D
var failed := 0
var guests := 4
var drop := false
var _started := false
var _t0 := 0.0
var _shots: Dictionary = {}        # peer -> shots the host saw (weapon_fired)
var _reports: Dictionary = {}      # peer -> number of reports
var _misses: Dictionary = {}       # peer -> reports missing a player the host has
var _view_err: Array = []          # metres, every (guest, other) pair in every report: where it sees the other against where the other is
var _hist: Dictionary = {}         # host: peer -> [[wall time, where it says it was], ...] from its reports
var _mine: Array = []              # guest: [[wall time, where I am], ...] since the last report
var _behind: Dictionary = {}       # peer -> worst metres between the guest's word and the host's copy
var _under: Array = []             # "who at time, how far"
var _drove: Dictionary = {}        # peer -> {car, from, most}
var _in_car_seen: Dictionary = {}  # peer -> true once the host's copy was seen in a car
var _net: Dictionary = {}          # peer -> [sent B/s avg, received B/s avg, sent peak, received peak]
var _done: Dictionary = {}         # guests that sent their last word
var _my_shots := 0
var _sent: Array = []              # this copy's bytes sent, each second of the minute
var _recv: Array = []
var length := LENGTH               # seconds of play (--manyguests-length=)
var chaos := false                 # --manyguests-chaos
var _spot := Vector3.ZERO          # where this player starts, and is brought back to each minute in the chaos soak
var _any_car: Dictionary = {}     # chaos: peer -> {last, most}: metres driven in any car
var _view_by: Dictionary = {}      # viewer peer -> [metres, ...]: G5 split by the guest that looked
var _behind_all: Dictionary = {}   # peer -> [metres, ...] every report
var _world_diff: Dictionary = {}   # peer -> {kind: [sum of |guest - host|, sum of host, n, worst]}
var _chaos := {"looks": 0, "five": 0, "units_most": 0, "units_sum": 0, "lit": 0, "grenades": 0, "deaths": 0, "alight_most": 0}


func run(m: Node) -> void:
	main = m
	name = "ManyGuests"                # (the same path on every copy, for the rpcs)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--manyguests-guests="):
			guests = int(a.get_slice("=", 1))
		elif a.begins_with("--manyguests-length="):
			length = float(a.get_slice("=", 1))
	chaos = "--manyguests-chaos" in OS.get_cmdline_user_args()
	drop = "--manyguests-drop" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if not multiplayer.is_server():
		await _wait(length + 180.0)    # the host ends it; this is only a time limit
		print("MANYGUESTS guest: the host never ended it")
		_quit(1)
		return
	if chaos:
		Rules.set_value("base:police", 1.0)
		Rules.set_value("base:vehicle_fire", true)
		Rules.set_value("base:respawn_on_click", false)    # (nobody clicks in a headless copy: back by itself after the respawn time)
	else:
		Rules.set_value("base:police", 0)        # (shots bring the police, and a dead player respawns elsewhere: neither is under test)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("weapon_fired", func(info: Dictionary): _shots[int(info.get("by", 0))] = int(_shots.get(int(info.get("by", 0)), 0)) + 1)
	var waited := 0.0
	while multiplayer.get_peers().size() < guests and waited < 150.0:
		await _wait(0.5)
		waited += 0.5
	var peers: Array = multiplayer.get_peers()
	print("MANYGUESTS %d guests in after %.0f s: %s" % [peers.size(), waited, peers])
	_say(peers.size() >= guests, "G1 all %d guests join (%d after %.0f s)" % [guests, peers.size(), waited])
	if peers.is_empty():
		_end()
		return
	var centre: Vector3 = me.global_position
	if not "--manyguests-town" in OS.get_cmdline_user_args() and not chaos:
		centre = _floor(AT) + Vector3.UP * 0.3
		me.velocity = Vector3.ZERO
		me.global_position = centre
	await _wait(4.0)                   # their bodies arrive everywhere, the airport is built round the host
	var i := 0
	for p: int in peers:
		var ang := TAU * float(i) / float(peers.size())
		var spot: Vector3 = _floor(centre + Vector3(cos(ang), 0, sin(ang)) * RING) + Vector3.UP * 0.3
		go.rpc_id(p, spot, ang)
		i += 1
	await _wait(2.0)                   # (each guest's ground is built round its new place)
	print("MANYGUESTS the minute begins%s" % ((" (the chaos soak, %.0f s)" % length) if chaos else ""))
	_started = true
	_t0 = _now()
	_spot = centre
	if chaos:
		_chaos_loop(centre, [multiplayer.get_unique_id()] + peers)
	_watch_under()
	_report_loop()                     # (on the host it only counts the host's own link)
	await _play(PI * 0.5)
	await _wait(3.0)                   # the guests' last reports
	_verdicts(peers)
	for p: int in peers:
		finish.rpc_id(p)
	var w := 0.0
	while _done.size() < peers.size() and w < 10.0:
		await _wait(0.5)
		w += 0.5
	_end()


## Guest: the host's word to start, at a place on the ring, facing out from it.
@rpc("authority", "call_remote", "reliable")
func go(spot: Vector3, ang: float) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = spot
	me.rotation.y = -ang + PI * 0.5
	await _wait(2.0)                   # (the ground is built round the new place; the host waits the same)
	print("MANYGUESTS the minute begins")
	_started = true
	_t0 = _now()
	_spot = spot
	if drop:
		var sync: MultiplayerSynchronizer = me.get_node_or_null("Sync")
		if sync != null:
			sync.public_visibility = false     # (what this guest does stays on this machine: the fault G4 and G5 must catch)
		print("MANYGUESTS guest: input dropped (--manyguests-drop)")
	_report_loop()
	_sample_me()
	await _play(-ang + PI * 0.5)


## The minute every player plays by itself (over and over, in the chaos soak).
func _play(facing: float) -> void:
	var c := 0
	while _now() - _t0 < length - 1.0:
		if c > 0:
			await _regroup()
		await _cycle(facing if c == 0 else me.rotation.y, minf(CYCLE, length - (_now() - _t0)))
		c += 1
	me.auto_move = false
	me.auto_drive = null
	print("MANYGUESTS the minute ends")


## Chaos soak, between minutes: wait out a death, get out of a car, come back to the square.
func _regroup() -> void:
	me.auto_move = false
	me.auto_drive = null
	var w := 0.0
	while me.dead and w < 20.0:
		await _wait(0.5)
		w += 0.5
	if me.vehicle != null:
		me._use()
		await _wait(1.0)
	if me.global_position.distance_to(_spot) > 60.0:
		me.velocity = Vector3.ZERO
		me.global_position = _floor(_spot) + Vector3.UP * 0.3
		await _wait(1.0)


func _cycle(facing: float, span: float) -> void:
	var c0 := _now()
	me.rotation.y = facing
	me.weapon = "base:pistol"
	me.auto_move = true
	var next_turn := 3.0
	var next_shot := 0.5
	var phase := "walk"
	var car: Node3D = null
	while true:
		await get_tree().physics_frame
		var t := _now() - c0
		if t >= span:
			break
		if phase == "walk" and t >= 18.0:
			phase = "car"
			me.auto_move = false
			if multiplayer.is_server():
				_put_car(multiplayer.get_unique_id())
			else:
				want_car.rpc_id(1)
		elif phase == "car" and t >= 19.5:
			car = _nearest_car()
			if car != null:
				me.velocity = Vector3.ZERO
				me.global_position = _floor(car.to_global(Vector3(1.6, 0, 0.3))) + Vector3.UP * 0.2
				await _wait(0.6)
				me._use()
				await _wait(2.0)
				print("MANYGUESTS %d at its car's door, E: %s (car %s, %.1f m off, driver %d)" % [multiplayer.get_unique_id(), "in" if me.vehicle != null else "not in", car.name, me.global_position.distance_to(car.global_position), int(car.get("driver_id"))])
			else:
				print("MANYGUESTS %d: no car beside it" % multiplayer.get_unique_id())
			phase = "drive"
		elif phase == "drive":
			if t >= 48.0:
				me.auto_drive = null
				if me.vehicle != null:
					me._use()
				phase = "out"
			elif me.vehicle != null:
				me.auto_drive = Vector3(0.6, 0.45, 0.0)     # (round in a wide circle)
		elif phase == "out" and t >= 50.0:
			phase = "walk2"
			me.weapon = "base:pistol"
			me.auto_move = true
		if (phase == "walk" or phase == "walk2"):
			if t >= next_turn:
				me.rotation.y += randf_range(-1.2, 1.2)
				next_turn = t + 3.0
			if t >= next_shot and me.vehicle == null and not me.dead:
				var ahead: Vector3 = -me.global_basis.z
				var aim: Vector3 = (me.global_position + ahead * 12.0 + Vector3.UP * 0.8) if chaos else (me.global_position + ahead * 3.0 + Vector3.UP * 40.0)
				main.combat.pull_trigger("base:pistol", aim)    # (into the sky, nobody hit; the chaos soak fires along the street)
				_my_shots += 1
				next_shot = t + 1.2


## Host: a car beside a player, for them to get into.
@rpc("any_peer", "call_remote", "reliable")
func want_car() -> void:
	_put_car(multiplayer.get_remote_sender_id())


func _put_car(peer: int) -> void:
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null:
		return
	var side: Vector3 = body.global_basis.x
	var at: Vector3 = _floor(body.global_position + side * 4.0) + Vector3.UP * 0.8
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(body.global_basis.orthonormalized(), at), "transient": true})
	if car != null:
		_drove[peer] = {"car": car, "last": Vector3.ZERO, "most": float(_drove.get(peer, {}).get("most", 0.0))}    # (the chaos soak's cars, one a minute, add up)


func _nearest_car() -> Node3D:
	var best: Node3D = null
	var best_d := 12.0
	for v in get_tree().get_nodes_in_group("vehicles"):
		var d: float = (v as Node3D).global_position.distance_to(me.global_position)
		if d < best_d and int(v.get("driver_id")) == 0 and not bool(v.get("autopilot")):
			best = v
			best_d = d
	return best


## Once a second: this copy's link counted; a guest also tells the host what it knows.
func _report_loop() -> void:
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if link != null and link.host != null:
		link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	while _now() - _t0 < length + 1.0:
		await _wait(1.0)
		var view := {}
		var seen_at := _wall()
		for p in main.players.get_children():
			if int(p.get("peer_id")) != multiplayer.get_unique_id():
				view[int(p.get("peer_id"))] = (p as Node3D).global_position
		var s := 0
		var r := 0
		if link != null and link.host != null:
			s = link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
			r = link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
		_sent.append(s)
		_recv.append(r)
		if not multiplayer.is_server():
			report.rpc_id(1, _now() - _t0, me.global_position, me.in_car, view, s, r, _my_shots, seen_at, _mine, _world())
		_mine = []


## Host: a guest's report, compared with the host's own copies at the moment it lands.
@rpc("any_peer", "call_remote", "reliable")
func report(t: float, pos: Vector3, in_car: bool, view: Dictionary, sent: int, recv: int, shots: int, seen_at: float, trail: Array, world: Dictionary) -> void:
	var g := multiplayer.get_remote_sender_id()
	var h: Array = _hist.get(g, [])
	h.append_array(trail)
	_hist[g] = h.slice(maxi(0, h.size() - 60))
	_reports[g] = int(_reports.get(g, 0)) + 1
	var mine: Node3D = main.players.get_node_or_null(str(g))
	if mine != null:
		_behind[g] = maxf(float(_behind.get(g, 0.0)), mine.global_position.distance_to(pos))
		var ba: Array = _behind_all.get(g, [])
		ba.append(mine.global_position.distance_to(pos))
		_behind_all[g] = ba
	if not world.is_empty():
		var here := _world()
		var wd: Dictionary = _world_diff.get(g, {})
		for k in here:
			var e: Array = wd.get(k, [0, 0, 0, 0])
			var d := absi(int(world.get(k, 0)) - int(here[k]))
			wd[k] = [int(e[0]) + d, int(e[1]) + int(here[k]), int(e[2]) + 1, maxi(int(e[3]), d)]
		_world_diff[g] = wd
	if t >= SEE_FROM:
		for p in main.players.get_children():
			var id := int(p.get("peer_id"))
			if id == g:
				continue
			if not view.has(id):
				_misses[g] = int(_misses.get(g, 0)) + 1
				continue
			# Where the other really was when this guest looked: the host's own body is the host's
			# word; a guest's is its own word, from its reports (a moment late, so the guest that
			# looked may be compared one report later: _pending).
			if id == multiplayer.get_unique_id():
				_seen(g, (view[id] as Vector3).distance_to((p as Node3D).global_position))
			else:
				_pending.append([g, id, seen_at, view[id]])
	_settle_pending()
	var n: Array = _net.get(g, [0, 0, 0, 0, 0])
	_net[g] = [n[0] + sent, n[1] + recv, maxi(n[2], sent), maxi(n[3], recv), n[4] + 1]


## Host: every half second, anyone under the ground, anyone in a car, how far the cars went.
var _pending: Array = []           # [viewer, other, wall time, where the viewer saw it], for when the other's word for that moment is in


func _settle_pending(final := false) -> void:
	var left: Array = []
	for e in _pending:
		var h: Array = _hist.get(e[1], [])
		var was = _at_time(h, float(e[2]))
		if was == null:
			if not h.is_empty() and float(h[0][0]) > float(e[2]):
				continue                   # (from before its word begins)
			if h.is_empty() or float(h.back()[0]) > float(e[2]) - 3.0:
				if not final:
					left.append(e)         # (its word for that moment is still on the way; at the end, the last ones never come)
			else:
				_seen(int(e[0]), INF)      # (it stopped saying where it is)
			continue
		_seen(int(e[0]), (e[3] as Vector3).distance_to(was))
	_pending = left


## Where a history of [time, place] puts something at `t`, between two samples; null if `t` is not inside it.
func _at_time(h: Array, t: float):
	for i in range(h.size() - 1):
		var a: Array = h[i]
		var b: Array = h[i + 1]
		if float(a[0]) <= t and t <= float(b[0]):
			var k := (t - float(a[0])) / maxf(0.001, float(b[0]) - float(a[0]))
			return (a[1] as Vector3).lerp(b[1], k)
	return null


func _wall() -> float:
	return Time.get_unix_time_from_system()


## One sighting, in the whole list and in the viewer's own.
func _seen(viewer: int, metres: float) -> void:
	_view_err.append(metres)
	var a: Array = _view_by.get(viewer, [])
	a.append(metres)
	_view_by[viewer] = a


## What this copy has of the world: vehicles, people on foot, cars alight.
func _world() -> Dictionary:
	var alight := 0
	var cars := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		cars += 1
		if int(v.get("fire")) == 1:
			alight += 1
	return {"vehicles": cars, "people": get_tree().get_nodes_in_group("npcs").size(), "alight": alight}


## Host, chaos soak: five stars on everyone every second, a car alight every 20 s, a grenade every 30 s.
func _chaos_loop(centre: Vector3, everyone: Array) -> void:
	var cops: Node = Hooks.get_node_or_null("base_police")
	var next_lit := 10.0
	var next_nade := 15.0
	var next_say := 300.0
	var was_dead: Dictionary = {}
	while _now() - _t0 < length:
		await _wait(1.0)
		var t := _now() - _t0
		if cops != null:
			var five := true
			for id in everyone:
				cops.heat[id] = CHAOS_HEAT
				if cops.level_of(id) < 6:      # (the military: six since item 479)
					five = false
			_chaos["looks"] = int(_chaos["looks"]) + 1
			_chaos["five"] = int(_chaos["five"]) + (1 if five else 0)
			_chaos["units_most"] = maxi(int(_chaos["units_most"]), cops.units.size())
			_chaos["units_sum"] = int(_chaos["units_sum"]) + cops.units.size()
		for p in main.players.get_children():
			var dead := bool(p.get("dead"))
			if dead and not was_dead.get(p.name, false):
				_chaos["deaths"] = int(_chaos["deaths"]) + 1
			was_dead[p.name] = dead
		_chaos["alight_most"] = maxi(int(_chaos["alight_most"]), int(_world()["alight"]))
		if t >= next_lit:
			next_lit += 20.0
			for v in get_tree().get_nodes_in_group("vehicles"):
				if not is_instance_valid(v) or not v.autopilot or v.driver_id != 0 or v.wrecked:
					continue
				var gap: float = v.global_position.distance_to(centre)
				if gap > 15.0 and gap < 90.0:
					v.hurt(v.health + 1.0, 1, {})
					_chaos["lit"] = int(_chaos["lit"]) + 1
					break
		if t >= next_nade:
			next_nade += 30.0
			for tries in 8:
				var ang := randf() * TAU
				var at: Vector3 = _floor(centre + Vector3(cos(ang), 0, sin(ang)) * randf_range(15.0, 40.0)) + Vector3.UP * 0.1
				var clear := true
				for p in main.players.get_children():
					if (p as Node3D).global_position.distance_to(at) < 8.0:
						clear = false
				if clear:
					main.combat.explode(at, {}, 1, "base:grenade_launcher")
					_chaos["grenades"] = int(_chaos["grenades"]) + 1
					break
		if t >= next_say:
			next_say += 300.0
			print("MANYGUESTS chaos %.0f s: %d police units now, %d cars lit and %d grenades so far, %d deaths, %d guests joined" % [t, cops.units.size() if cops != null else -1, int(_chaos["lit"]), int(_chaos["grenades"]), int(_chaos["deaths"]), multiplayer.get_peers().size()])


## The k-th fraction of a list of numbers (0.5 the median, 0.99 the 99th percentile).
func _pct(a: Array, k: float) -> float:
	if a.is_empty():
		return INF
	var b := a.duplicate()
	b.sort()
	return float(b[mini(b.size() - 1, int(b.size() * k))])


## Guest: where it is, ten times a second, for its next report.
func _sample_me() -> void:
	while _now() - _t0 < length + 1.0:
		_mine.append([_wall(), me.global_position])
		await _wait(0.1)


func _watch_under() -> void:
	while _now() - _t0 < length + 2.0:
		await _wait(0.5)
		for p in main.players.get_children():
			var id := int(p.get("peer_id"))
			var at: Vector3 = (p as Node3D).global_position
			var floor_y: float = _floor(at).y
			if at.y < floor_y - UNDER:
				_under.append("%d at %.0f s, %.1f m under (%s)" % [id, _now() - _t0, floor_y - at.y, at.snapped(Vector3.ONE)])
			if bool(p.get("in_car")):
				_in_car_seen[id] = true
			if chaos:
				# (the chaos soak counts any car a player drives: in the square a player may take
				# another's car or a police car may sit on the one put beside it)
				var d: Dictionary = _any_car.get(id, {"last": Vector3.ZERO, "most": 0.0})
				if bool(p.get("in_car")) and not bool(p.get("dead")):
					if d["last"] != Vector3.ZERO and at.distance_to(d["last"]) < 20.0:
						d["most"] = float(d["most"]) + at.distance_to(d["last"])
					d["last"] = at
				else:
					d["last"] = Vector3.ZERO
				_any_car[id] = d
		for id in _drove:
			var d: Dictionary = _drove[id]
			var car: Node3D = d["car"]
			if car == null or not is_instance_valid(car):
				continue
			if int(car.get("driver_id")) == id:
				if d["last"] != Vector3.ZERO:
					d["most"] = float(d["most"]) + car.global_position.distance_to(d["last"])
				d["last"] = car.global_position
			else:
				d["last"] = Vector3.ZERO


func _verdicts(peers: Array) -> void:
	var host_id := multiplayer.get_unique_id()
	var everyone: Array = [host_id] + peers
	var short_shots: Array = []
	for id in everyone:
		if int(_shots.get(id, 0)) < SHOTS_LEAST:
			short_shots.append("%d: %d" % [id, int(_shots.get(id, 0))])
	_say(short_shots.is_empty(), "G2 every player fires and the host sees the shots (at least %d each): %s" % [SHOTS_LEAST, _shots])
	var not_driven: Array = []
	for id in everyone:
		var d: Dictionary = _any_car.get(id, {}) if chaos else _drove.get(id, {})
		if not _in_car_seen.has(id) or float(d.get("most", 0.0)) < DRIVEN_LEAST:
			not_driven.append("%d: %s, %.0f m" % [id, "in a car" if _in_car_seen.has(id) else "never in a car", float(d.get("most", 0.0))])
	var drove_txt := {}
	var track: Dictionary = _any_car if chaos else _drove
	for id in track:
		drove_txt[id] = snappedf(float(track[id]["most"]), 1.0)
	_say(not_driven.is_empty(), "G3 every player gets into a car at its door and drives it at least %.0f m (metres: %s; short: %s)" % [DRIVEN_LEAST, drove_txt, not_driven])
	var behind_txt := {}
	var far: Array = []
	for id in peers:
		behind_txt[id] = snappedf(float(_behind.get(id, -1.0)), 0.01)
		var judged: float = _pct(_behind_all.get(id, []), CHAOS_PCTL) if chaos else float(_behind.get(id, INF))
		if chaos:
			behind_txt[id] = "99th %.2f, worst %.2f" % [judged, float(_behind.get(id, -1.0))]
		if not _behind.has(id) or judged > BEHIND_WORST:
			far.append(id)
	_say(far.is_empty(), "G4 the host's copy of each guest is %s more than %.0f m from where the guest says it is (metres: %s)" % ["in 99% of reports no" if chaos else "never", BEHIND_WORST, behind_txt])
	_settle_pending(true)
	_view_err.sort()
	var median: float = _view_err[_view_err.size() / 2] if not _view_err.is_empty() else INF
	var worst: float = _view_err.back() if not _view_err.is_empty() else INF
	var judged_worst: float = _pct(_view_err, CHAOS_PCTL) if chaos else worst
	var missing := 0
	for g in _misses:
		missing += int(_misses[g])
	var few: Array = []
	for g in peers:
		if int(_reports.get(g, 0)) < int(length * 0.8):
			few.append("%d: %d" % [g, int(_reports.get(g, 0))])
	var missing_ok: bool = missing <= _view_err.size() / 100 if chaos else missing == 0    # (chaos: a body between death and respawn, 1% allowed)
	_say(missing_ok and few.is_empty() and median <= VIEW_MEDIAN and judged_worst <= VIEW_WORST,
		"G5 every guest sees every other player where that player is, the host by its body and a guest by its own word (%d sightings: median %.2f m, 90th %.2f m, 99th %.2f m, worst %.2f m; limits %.0f and %.0f on the %s; missing %s; reports %s)" % [
			_view_err.size(), median, _pct(_view_err, 0.9), _pct(_view_err, 0.99), worst, VIEW_MEDIAN, VIEW_WORST, "99th" if chaos else "worst", _misses, _reports])
	for g in peers:
		var v: Array = _view_by.get(g, [])
		var w_txt: Array = []
		var wd: Dictionary = _world_diff.get(g, {})
		for k in wd:
			var e: Array = wd[k]
			var n: int = maxi(1, int(e[2]))
			w_txt.append("%s off by %.1f on average of the host's %.1f (worst %d)" % [k, float(e[0]) / n, float(e[1]) / n, int(e[3])])
		print("MANYGUESTS guest %d against the host: sees the other players at median %.2f m, 90th %.2f m, 99th %.2f m, worst %.2f m (%d sightings, %d missing); %s" % [
			g, _pct(v, 0.5), _pct(v, 0.9), _pct(v, 0.99), _pct(v, 1.0), v.size(), int(_misses.get(g, 0)), "; ".join(w_txt)])
	_say(_under.is_empty(), "G6 nobody falls through the ground (more than %.0f m under it, every half second): %s" % [UNDER, _under.slice(0, 6)])
	var net_txt: Array = []
	for g in peers:
		var n: Array = _net.get(g, [0, 0, 0, 0, 1])
		var secs: int = maxi(1, int(n[4]))
		net_txt.append("%d sent %.1f kB/s (peak %.1f), received %.1f kB/s (peak %.1f)" % [g, n[0] / 1000.0 / secs, n[2] / 1000.0, n[1] / 1000.0 / secs, n[3] / 1000.0])
	print("MANYGUESTS net, each guest's link: ", "; ".join(net_txt))
	_say(_sent.size() >= int(length * 0.8), "G7 the host's own link counted (%d seconds)" % _sent.size())
	if not _sent.is_empty():
		print("MANYGUESTS net, the host: sent %.1f kB/s on average (peak %.1f), received %.1f kB/s (peak %.1f)" % [
			_sum(_sent) / 1000.0 / _sent.size(), _sent.max() / 1000.0, _sum(_recv) / 1000.0 / _recv.size(), _recv.max() / 1000.0])
	if not chaos:
		return
	var looks: int = maxi(1, int(_chaos["looks"]))
	_say(float(_chaos["five"]) >= 0.9 * looks and int(_chaos["units_most"]) >= 3,
		"G8 the police at five stars: every player at level 5 in %d of %d looks, police units %.1f on average, %d at most" % [int(_chaos["five"]), int(_chaos["looks"]), float(_chaos["units_sum"]) / looks, int(_chaos["units_most"])])
	var minutes: int = maxi(1, int(length / CYCLE))
	_say(int(_chaos["lit"]) + int(_chaos["grenades"]) >= minutes,
		"G9 fire: %d traffic cars set alight and %d grenades in %d minutes, %d cars alight at once at most; %d player deaths" % [int(_chaos["lit"]), int(_chaos["grenades"]), minutes, int(_chaos["alight_most"]), int(_chaos["deaths"])])
	var still: Array = multiplayer.get_peers()
	var gone: Array = peers.filter(func(p): return not p in still)
	_say(gone.is_empty(), "G10 every guest still joined at the end (%d of %d; dropped: %s)" % [still.size(), peers.size(), gone])


## Guest: the minute is over; print this copy's stall and link summary and go.
@rpc("authority", "call_remote", "reliable")
func finish() -> void:
	var s := main.get_node_or_null("Stalls")
	if s != null:
		s.report()
	if not _sent.is_empty():
		print("MANYGUESTS net, this guest: sent %.1f kB/s on average (peak %.1f), received %.1f kB/s (peak %.1f)" % [
			_sum(_sent) / 1000.0 / _sent.size(), _sent.max() / 1000.0, _sum(_recv) / 1000.0 / _recv.size(), _recv.max() / 1000.0])
	print("MANYGUESTS guest: done, %d shots, %d reports" % [_my_shots, _sent.size()])
	finished.rpc_id(1)
	await _wait(0.5)
	_quit(0)


@rpc("any_peer", "call_remote", "reliable")
func finished() -> void:
	_done[multiplayer.get_remote_sender_id()] = true


## The ground under a point (main.ground lifts a point's own height above the ground).
func _floor(p: Vector3) -> Vector3:
	return main.ground(Vector3(p.x, 0.0, p.z))


func _sum(a: Array) -> float:
	var s := 0.0
	for v in a:
		s += float(v)
	return s


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _say(ok: bool, what: String) -> void:
	print("MANYGUESTS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	var s := main.get_node_or_null("Stalls")
	if s != null:
		s.report()
	print("MANYGUESTS host: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	_quit(1 if failed else 0)


func _quit(code: int) -> void:
	await _wait(0.3)
	get_tree().quit(code)
