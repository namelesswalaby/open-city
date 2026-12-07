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


func run(m: Node) -> void:
	main = m
	name = "ManyGuests"                # (the same path on every copy, for the rpcs)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--manyguests-guests="):
			guests = int(a.get_slice("=", 1))
	drop = "--manyguests-drop" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if not multiplayer.is_server():
		await _wait(LENGTH + 120.0)    # the host ends it; this is only a time limit
		print("MANYGUESTS guest: the host never ended it")
		_quit(1)
		return
	for rule in ["base:police"]:
		Rules.set_value(rule, 0)        # (shots bring the police, and a dead player respawns elsewhere: neither is under test)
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
	if not "--manyguests-town" in OS.get_cmdline_user_args():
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
	print("MANYGUESTS the minute begins")
	_started = true
	_t0 = _now()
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
	if drop:
		var sync: MultiplayerSynchronizer = me.get_node_or_null("Sync")
		if sync != null:
			sync.public_visibility = false     # (what this guest does stays on this machine: the fault G4 and G5 must catch)
		print("MANYGUESTS guest: input dropped (--manyguests-drop)")
	_report_loop()
	_sample_me()
	await _play(-ang + PI * 0.5)


## The minute every player plays by itself.
func _play(facing: float) -> void:
	me.rotation.y = facing
	me.weapon = "base:pistol"
	me.auto_move = true
	var next_turn := 3.0
	var next_shot := 0.5
	var phase := "walk"
	var car: Node3D = null
	while true:
		await get_tree().physics_frame
		var t := _now() - _t0
		if t >= LENGTH:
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
				main.combat.pull_trigger("base:pistol", me.global_position + ahead * 3.0 + Vector3.UP * 40.0)    # (into the sky: nobody is hit)
				_my_shots += 1
				next_shot = t + 1.2
	me.auto_move = false
	me.auto_drive = null
	print("MANYGUESTS the minute ends")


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
		_drove[peer] = {"car": car, "last": Vector3.ZERO, "most": 0.0}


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
	while _now() - _t0 < LENGTH + 1.0:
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
			report.rpc_id(1, _now() - _t0, me.global_position, me.in_car, view, s, r, _my_shots, seen_at, _mine)
		_mine = []


## Host: a guest's report, compared with the host's own copies at the moment it lands.
@rpc("any_peer", "call_remote", "reliable")
func report(t: float, pos: Vector3, in_car: bool, view: Dictionary, sent: int, recv: int, shots: int, seen_at: float, trail: Array) -> void:
	var g := multiplayer.get_remote_sender_id()
	var h: Array = _hist.get(g, [])
	h.append_array(trail)
	_hist[g] = h.slice(maxi(0, h.size() - 60))
	_reports[g] = int(_reports.get(g, 0)) + 1
	var mine: Node3D = main.players.get_node_or_null(str(g))
	if mine != null:
		_behind[g] = maxf(float(_behind.get(g, 0.0)), mine.global_position.distance_to(pos))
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
				_view_err.append((view[id] as Vector3).distance_to((p as Node3D).global_position))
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
				_view_err.append(INF)      # (it stopped saying where it is)
			continue
		_view_err.append((e[3] as Vector3).distance_to(was))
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


## Guest: where it is, ten times a second, for its next report.
func _sample_me() -> void:
	while _now() - _t0 < LENGTH + 1.0:
		_mine.append([_wall(), me.global_position])
		await _wait(0.1)


func _watch_under() -> void:
	while _now() - _t0 < LENGTH + 2.0:
		await _wait(0.5)
		for p in main.players.get_children():
			var id := int(p.get("peer_id"))
			var at: Vector3 = (p as Node3D).global_position
			var floor_y: float = _floor(at).y
			if at.y < floor_y - UNDER:
				_under.append("%d at %.0f s, %.1f m under (%s)" % [id, _now() - _t0, floor_y - at.y, at.snapped(Vector3.ONE)])
			if bool(p.get("in_car")):
				_in_car_seen[id] = true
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
		var d: Dictionary = _drove.get(id, {})
		if not _in_car_seen.has(id) or float(d.get("most", 0.0)) < DRIVEN_LEAST:
			not_driven.append("%d: %s, %.0f m" % [id, "in a car" if _in_car_seen.has(id) else "never in a car", float(d.get("most", 0.0))])
	var drove_txt := {}
	for id in _drove:
		drove_txt[id] = snappedf(float(_drove[id]["most"]), 1.0)
	_say(not_driven.is_empty(), "G3 every player gets into a car at its door and drives it at least %.0f m (metres: %s; short: %s)" % [DRIVEN_LEAST, drove_txt, not_driven])
	var behind_txt := {}
	var far: Array = []
	for id in peers:
		behind_txt[id] = snappedf(float(_behind.get(id, -1.0)), 0.01)
		if not _behind.has(id) or float(_behind[id]) > BEHIND_WORST:
			far.append(id)
	_say(far.is_empty(), "G4 the host's copy of each guest is never more than %.0f m from where the guest says it is (worst, metres: %s)" % [BEHIND_WORST, behind_txt])
	_settle_pending(true)
	_view_err.sort()
	var median: float = _view_err[_view_err.size() / 2] if not _view_err.is_empty() else INF
	var worst: float = _view_err.back() if not _view_err.is_empty() else INF
	var missing := 0
	for g in _misses:
		missing += int(_misses[g])
	var few: Array = []
	for g in peers:
		if int(_reports.get(g, 0)) < int(LENGTH * 0.8):
			few.append("%d: %d" % [g, int(_reports.get(g, 0))])
	_say(missing == 0 and few.is_empty() and median <= VIEW_MEDIAN and worst <= VIEW_WORST,
		"G5 every guest sees every other player where that player is, the host by its body and a guest by its own word (%d sightings: median %.2f m, 90th %.2f m, worst %.2f m; limits %.0f and %.0f; missing %s; reports %s)" % [
			_view_err.size(), median, _view_err[int(_view_err.size() * 0.9)] if not _view_err.is_empty() else INF, worst, VIEW_MEDIAN, VIEW_WORST, _misses, _reports])
	_say(_under.is_empty(), "G6 nobody falls through the ground (more than %.0f m under it, every half second): %s" % [UNDER, _under.slice(0, 6)])
	var net_txt: Array = []
	for g in peers:
		var n: Array = _net.get(g, [0, 0, 0, 0, 1])
		var secs: int = maxi(1, int(n[4]))
		net_txt.append("%d sent %.1f kB/s (peak %.1f), received %.1f kB/s (peak %.1f)" % [g, n[0] / 1000.0 / secs, n[2] / 1000.0, n[1] / 1000.0 / secs, n[3] / 1000.0])
	print("MANYGUESTS net, each guest's link: ", "; ".join(net_txt))
	_say(_sent.size() >= int(LENGTH * 0.8), "G7 the host's own link counted (%d seconds)" % _sent.size())
	if not _sent.is_empty():
		print("MANYGUESTS net, the host: sent %.1f kB/s on average (peak %.1f), received %.1f kB/s (peak %.1f)" % [
			_sum(_sent) / 1000.0 / _sent.size(), _sent.max() / 1000.0, _sum(_recv) / 1000.0 / _recv.size(), _recv.max() / 1000.0])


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
