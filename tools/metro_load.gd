extends Node
## Check: the metro under load (pool P33; Claudia, 2026-12-07 06:50). Started by tools/metro_load.py:
## one host and two guests, headless, on the game's own map (the region), every ride's trains running
## by the clock, the day's clock at a day a minute (base:day_length 1), police off.
##     host     rides a train of the Ditch line, standing in its middle car between the doorways, for
##              the whole run: its riders are made round it (the host makes cars and riders only near
##              its own player) and its doors are the host's to hold.
##     guest 1  works the host's train's doors: at each station it stops at, it steps into the middle
##              doorway (the platform side) while the doors are open and stands there; the host must hold
##              the train and, after door_hold, put it in or out. Put in, it rides to the next station
##              and steps off onto the platform; put out, or stepped off, it goes on ahead to the platform of the
##              train's next stop, so it steps in at every other station.
##     guest 2  rides a train of the other ride (the quarry's), far from the host, the whole run.
## Every copy prints, each game minute (--sample=S seconds, 60):
##     MLOAD sample <min> role <r> mem <MB> nodes <n> orphans <n> objects <n> worst <ms> slow <frames over
##          50 ms> sent <kB/s> recv <kB/s> people <n> riders <n> shown <cars> off <s off its train> hour <h>
## The host adds, each minute:
##     MLOAD doors <min> episodes <n> longest <s in a doorway> carried <n> holds <n> moved <n> longest_hold <s>
##     MLOAD riders <min> looked <n> worst <m outside their car> out <n over 0.01 m>
##     MLOAD match <min> guest <r> rows <n> worst <m> worst_moving <m> settling <n>
## (match: the guest's cars, looked at every 0.25 s, against where the host's clock and word put them at
## the same instant; the host's lateness history is kept, so a hold is judged with the word of its time;
## rows within SETTLE of a change of that train's word are counted apart, the word on its way.)
## Guest 1 prints MLOAD door <min> <s past the moment the doors would shut> <in|out|stuck> for each step it made.
## --mins=N game minutes (30). The runner (tools/metro_load.py) judges.

const SETTLE := 0.5
const LOOK_EVERY := 0.25
const LIST_LEAST := 16
const Aboard := preload("res://core/aboard.gd")

var main: Node
var trains: Node
var me: Node3D
var role := 0
var mins := 30.0
var sample := 60.0
var _clock := 0.0
var _next_sample := 0.0
var _n := 0
var _worst := 0.0
var _slow := 0
var _last_us := 0
var _started := false
var _finished := false
var _guests: Array = []

# the train each player rides: [ride, n, car name]
var my_ride := ""
var my_n := -1
var my_car := ""
var _off := 0.0                 # seconds this minute off its train
var _off_since := -1.0
var _trail: Array = []          # the last steps aboard: clock, place in the car, the train's speed, where, its lie
var host_ride := ""
var host_n := -1

# host: doors, riders, the lateness history, the guests' rows
var _in_door: Dictionary = {}   # body id -> [since (clock), moved while in it]
var _door_eps := 0
var _door_longest := 0.0
var _door_carried := 0
var _carried_ids: Dictionary = {}
var _riders_in_door := 0        # people aboard (not players) seen in a running train's doorway
var _carry_in := 0.0
var _rider_looks := 0
var _rider_worst := 0.0
var _rider_out := 0
var _late_hist: Array = []      # [unix, Net.shared["trains"] deep copy]
var _late_str := ""
var _rows: Dictionary = {}      # guest role -> [rows]
var _days := 0                  # the day's clock passing midnight, counted every step
var _last_hour := -1.0

# guest 1: the door steps
var _g1_state := "wait"         # wait | door | aboard
var _g1_since := 0.0
var _go_next := false
var _g1_last_key := ""
var _g1_steps: Array = []       # [seconds, how]
# guests: rows of their cars
var _look_in := 0.0
var _my_rows: Array = []


func run(m: Node) -> void:
	main = m
	name = "MetroLoad"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--mins="):
			mins = float(a.get_slice("=", 1))
		elif a.begins_with("--sample="):
			sample = float(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	trains = main.trains
	Net.ui_open = false
	_last_us = Time.get_ticks_usec()
	Engine.max_fps = 0 if DisplayServer.get_name() == "headless" else 60
	await _until(func(): return not trains.circuits.is_empty() and trains.clock_known(), 90.0)
	if trains.circuits.is_empty():
		print("MLOAD %s: no lines came up (run with --map=base:region)" % ("host" if multiplayer.is_server() else "guest"))
		_quit(1)
		return
	if multiplayer.is_server():
		Rules.set_value("base:police", 0)
		Rules.set_value("base:fall_harm", false)
		Rules.set_value("base:day_length", 1.0)
		if OS.get_cmdline_user_args().has("--mload-break=doors"):          # (made fault: a doorway holds its train 60 s: doors must FAIL)
			for line: String in trains.lines.list:
				trains.lines.list[line]["form"]["door_hold"] = 60.0
		for line: String in trains.circuits:
			var c: Dictionary = trains.circuits[line]
			print("MLOAD ride %s: %d trains (the map asks for %d) %.0f s apart, a circuit of %.0f s, %d cars each, parts %s" % [line, c["n"], int(c.get("asked_n", c["n"])), c["headway"], c["period"], c["cars"], str(trains.lines.rides[line].get("parts", [line]))])
			_timetable(line, c)
		var waited := 0.0
		while multiplayer.get_peers().size() < 2 and waited < 150.0:
			await _wait(0.5)
			waited += 0.5
		_guests = multiplayer.get_peers()
		_guests.sort()
		host_ride = _ride_with("south_ditch")
		print("MLOAD host: %d guests after %.0f s; %.0f game minutes; the host rides %s" % [_guests.size(), waited, mins, host_ride])
		await _board(host_ride)
		host_n = my_n
		for i in _guests.size():
			set_role.rpc_id(_guests[i], i + 1, host_ride, host_n)
		_started = true
		await _wait(mins * 60.0 + 1.0)
		for p in _guests:
			finish.rpc_id(p)
		await _wait(5.0)
		print("MLOAD host: done")
		_quit(0)
	else:
		await _wait(mins * 60.0 + 400.0)
		if not _finished:
			print("MLOAD guest: the host never ended it")
			_quit(1)


@rpc("authority", "call_remote", "reliable")
func set_role(r: int, ride: String, n: int) -> void:
	role = r
	host_ride = ride
	host_n = n
	print("MLOAD guest: role %d; the host rides %s/%d" % [r, ride, n])
	if role == 2:
		var other := ""
		for line: String in trains.circuits:
			if line != ride:
				other = line
		await _board(other if other != "" else ride)
	elif role == 1:
		var stop: Dictionary = trains.next_stop(ride, n)
		_stand(trains.platform_spot(ride, stop, 0).origin + Vector3.UP * 0.1)
		_home = me.global_position
		print("MLOAD guest 1: on %s's platform (%s), the host's train due in %.0f s" % [stop.get("station", "?"), stop.get("leg", "?"), float(stop.get("in", -1.0))])
	_started = true


@rpc("authority", "call_remote", "reliable")
func finish() -> void:
	_finished = true
	_send_rows()
	print("MLOAD guest %d: done; door steps %s" % [role, str(_g1_steps)])
	await _wait(2.0)
	_quit(0)


## The timetable alone (every train on time, nothing held): the closest any train comes to the one
## ahead over a whole circuit, against the kind's keep_apart. Closer than that, the host's own rule
## holds trains that are where the clock says they should be.
func _timetable(line: String, c: Dictionary) -> void:
	var span := float(c["a1"]) - float(c["a0"])
	var keep := float(trains.lines.list[line]["form"].get("keep_apart", 80.0))
	var worst := INF
	var worst_at := ""
	var under := 0
	var looks := 0
	var t := 0.0
	while t < float(c["period"]):
		var a: Dictionary = trains.train_at(line, 0, t, 0.0)
		var b: Dictionary = trains.train_at(line, 1 % int(c["n"]), t, 0.0)        # (train 0's follower: n-1 is the one ahead of n)
		var gap := fposmod(trains._round_at(c, a) - trains._round_at(c, b), 2.0 * span) - 2.0 * float(c["h"])
		looks += 1
		if gap < keep:
			under += 1
		if gap < worst:
			worst = gap
			worst_at = "at %.0f s: the follower on the %s leg at %.0f m (%s, %.1f m/s), the leader on the %s leg at %.0f m (%s, %.1f m/s)" % [t, b["leg"], b["x"], b["station"], b["v"], a["leg"], a["x"], a["station"], a["v"]]
		t += 0.25
	print("MLOAD timetable %s: the closest gap %.1f m (keep_apart %.0f), %.1f%% of the circuit under it; %s" % [line, worst, keep, 100.0 * under / maxf(1.0, looks), worst_at])


func _ride_with(station: String) -> String:
	for line: String in trains.circuits:
		for s: Dictionary in trains.lines.rides[line]["stations"]:
			if str(s.get("name", "")) == station:
				return line
	return trains.circuits.keys()[0]


## Stand on a platform of the ride, wait for a train standing there with its doors open, step into its
## middle car between the first two doorways; my_ride, my_n and my_car say which.
func _board(line: String) -> void:
	var c: Dictionary = trains.circuits[line]
	var stop: Dictionary = {}
	for s: Dictionary in c["segs"]:          # (the host: the first station out; guest 2: the farthest out, the quarry's, far from the host)
		if s["kind"] == "dwell" and s["station"] != "" and s["leg"] == "out":
			stop = {"x": float(s["x0"]), "leg": s["leg"], "station": s["station"]}
			if role == 0:
				break
	var spot: Transform3D = trains.platform_spot(line, stop, 1)
	var t := 0.0
	var n := -1
	while t < 600.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if me.global_position.distance_to(spot.origin) > 2.0:
			spot = trains.platform_spot(line, stop, 1)
			_stand(spot.origin + Vector3.UP * 0.1)
		for k in int(c["n"]):
			if line == host_ride and k == host_n:          # (guest 2: another train than the host's)
				continue
			var a: Dictionary = trains.train_at(line, k)
			if a["station"] == stop["station"] and a["leg"] == stop["leg"] and float(a["door"]) >= 1.0 and float(a["u"]) < float(a["dur"]) - 4.0 and trains.shown.has("%s/%d" % [line, k]):
				n = k
				break
		if n >= 0:
			break
	if n < 0:
		print("MLOAD %d: no train stood at %s in 600 s" % [role, stop["station"]])
		return
	var bodies: Array = trains.shown["%s/%d" % [line, n]]
	var mid: Node3D = bodies[1] if bodies.size() > 1 else bodies[0]
	var car: Dictionary = c["car"]
	var length := float(car["length"])
	var gap_z := length / float(car["doors"]) - length / 2.0 + 0.6
	_stand(mid.global_transform * Vector3(0.0, float(car["floor"]) + 0.1, gap_z))
	await _until(func(): return str(me.aboard) == String(mid.name), 3.0)
	my_ride = line
	my_n = n
	my_car = String(mid.name)
	print("MLOAD %d: aboard %s (%s) after %.0f s: %s" % [role, my_car, "%s/%d" % [line, n], t, str(me.aboard) == my_car])


func _physics_process(delta: float) -> void:
	if not _started or _finished:
		return
	_clock += delta
	if my_car != "":
		var mc: Node3D = Aboard.find(get_tree(), my_car)
		if mc != null:
			var at: Dictionary = trains.train_at(my_ride, my_n)
			_trail.append("%.2f %s v %.1f x %.0f %s" % [_clock, str((mc.global_transform.affine_inverse() * me.global_position).snapped(Vector3.ONE * 0.01)), float(at["v"]), float(at["x"]), trains.lines.lie_at(my_ride, float(at["x"]))])
			if _trail.size() > 40:
				_trail.pop_front()
	if my_car != "" and str(me.aboard) != my_car:
		if _off_since < 0.0:
			_off_since = _clock
			var car: Node3D = Aboard.find(get_tree(), my_car)
			print("MLOAD %d: off %s at %.1f min (aboard '%s'), %s in the car's space; the last steps: %s" % [role, my_car, _clock / 60.0, str(me.aboard), str(car.global_transform.affine_inverse() * me.global_position) if car != null else "its car not made", " | ".join(_trail.slice(-25))])
		_off += delta
	elif _off_since >= 0.0:
		print("MLOAD %d: back on %s after %.1f s" % [role, my_car, _clock - _off_since])
		_off_since = -1.0
	if multiplayer.is_server():
		_host_step()
	else:
		_look_in -= delta
		if _look_in <= 0.0:
			_look_in = LOOK_EVERY
			var unix: float = trains.posed_unix
			for key: String in trains.shown:
				_my_rows.append([unix, key, (trains.shown[key][0] as Node3D).global_position])
		if role == 1:
			_door_step()
	if _clock >= _next_sample:
		_next_sample += sample
		_sample()


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	var ms := (now - _last_us) / 1000.0
	_worst = maxf(_worst, ms)
	if ms > 50.0:
		_slow += 1
	_last_us = now


# --- the host ---

func _host_step() -> void:
	var hour := float(Rules.get_value("base:time_of_day", 0.0))
	if _last_hour >= 0.0 and hour < _last_hour - 12.0:
		_days += 1
	_last_hour = hour
	var s := str(Net.shared.get("trains", {}))
	if s != _late_str:
		_late_str = s
		_late_hist.append([Time.get_unix_time_from_system(), (Net.shared.get("trains", {}) as Dictionary).duplicate(true)])
	var seen := {}
	for key: String in trains.shown:
		var bits := key.split("/")
		var line := bits[0]
		var n := int(bits[1])
		var at: Dictionary = trains.train_at(line, n)
		if at["station"] == "" or float(at["door"]) <= 0.0:
			continue
		for w: Array in trains._in_doorways(line, at, trains.circuits[line]):
			seen[(w[0] as Object).get_instance_id()] = true
	for id in seen:
		if not _in_door.has(id):
			_in_door[id] = [_clock, false]
			_door_eps += 1
	for id in _in_door.keys():
		if not seen.has(id):
			_door_longest = maxf(_door_longest, _clock - float(_in_door[id][0]))
			if _clock - float(_in_door[id][0]) > 8.0:
				var o = instance_from_id(id)
				print("MLOAD doorway %.1f %s stood in a doorway %.1f s" % [_clock / 60.0, (o as Node).name if o is Node else "(gone)", _clock - float(_in_door[id][0])])
			_in_door.erase(id)
	# someone in a doorway of a train that runs: carried in the door (looked at every 0.25 s)
	_carry_in -= get_physics_process_delta_time()
	if _carry_in <= 0.0:
		_carry_in = 0.25
		for key: String in trains.shown:
			var bits := key.split("/")
			var at: Dictionary = trains.train_at(bits[0], int(bits[1]))
			if absf(float(at["v"])) > 0.5:
				for w: Array in trains._in_doorways(bits[0], at, trains.circuits[bits[0]]):
					var id: int = (w[0] as Object).get_instance_id()
					if not _carried_ids.has(id):
						_carried_ids[id] = true
						if (w[0] as Object).get("peer_id") != null:          # (a player: the verdict; people aboard are counted apart, they keep their car's rules)
							_door_carried += 1
						else:
							_riders_in_door += 1
						print("MLOAD carried %.1f %s in a doorway of %s at %.1f m/s, at %s in the car's space (aboard '%s'), the train at %.0f m (%s)" % [_clock / 60.0, (w[0] as Node).name, key, absf(float(at["v"])),
							str(((w[1] as Transform3D).affine_inverse() * (w[0] as Node3D).global_position).snapped(Vector3.ONE * 0.01)), str((w[0] as Node).get("aboard")), float(at["x"]), trains.lines.lie_at(bits[0], float(at["x"]))])
	# the riders, every frame: inside their car
	for key: String in trains.riders:
		for r in trains.riders[key]:
			if not is_instance_valid(r) or str(r.get("aboard")) == "":
				continue
			var car: Node3D = Aboard.find(get_tree(), str(r.aboard))
			if car == null:
				continue
			var feet: Vector3 = car.global_transform.affine_inverse() * (r as Node3D).global_position - Vector3.UP * (0.25 if r.limp else float(r._half))      # (item 210: their own half-height; 0.95 before)
			var off := Aboard.reach_local(car, feet)
			_rider_looks += 1
			_rider_worst = maxf(_rider_worst, off)
			if off > 0.01:
				_rider_out += 1


func _host_minute(minute: float) -> void:
	var m: Dictionary = trains.meet_stats
	var open_longest := _door_longest
	for id in _in_door:
		open_longest = maxf(open_longest, _clock - float(_in_door[id][0]))
	print("MLOAD doors %.1f episodes %d longest %.1f carried %d holds %d moved %d longest_hold %.1f riders_in_door %d" % [minute, _door_eps, open_longest, _door_carried, int(m["door_holds"]), int(m["door_moved"]), float(m["longest_hold"]), _riders_in_door])
	var riders := 0
	for key: String in trains.riders:
		riders += trains.riders[key].filter(func(r): return is_instance_valid(r)).size()
	print("MLOAD days %.1f %d" % [minute, _days])
	var word: Dictionary = Net.shared.get("trains", {})
	for line: String in word:
		var lates: Array = (word[line] as Array).map(func(l): return float(l[0]))
		var held: int = (word[line] as Array).filter(func(l): return float(l[1]) >= 0.0).size()
		print("MLOAD late %.1f %s apart_holds %d most %.1f sum %.1f held %d of %d" % [minute, line, int(m["apart_holds"]), lates.max() if not lates.is_empty() else 0.0, lates.reduce(func(a, b): return a + b, 0.0), held, lates.size()])
	print("MLOAD riders %.1f now %d looked %d worst %.4f out %d" % [minute, riders, _rider_looks, _rider_worst, _rider_out])


@rpc("any_peer", "call_remote", "reliable")
func _rows_in(r: int, rows: Array, last: bool) -> void:
	_rows[r] = _rows.get(r, []) + rows
	if last:
		_judge_rows(r)


func _judge_rows(r: int) -> void:
	var rows: Array = _rows.get(r, [])
	_rows[r] = []
	var host_minus_unix: float = trains.now() - Time.get_unix_time_from_system()
	var worst := 0.0
	var worst_moving := 0.0
	var settling := 0
	var judged := 0
	for row: Array in rows:
		var unix := float(row[0])
		var bits := str(row[1]).split("/")
		var line := bits[0]
		var n := int(bits[1])
		if not trains.circuits.has(line):
			continue
		var lh := _late_at(line, n, unix)
		if _changed_near(line, n, unix):
			settling += 1
			continue
		var t := unix + host_minus_unix
		if float(lh[1]) >= 0.0:
			t = minf(t, float(lh[1]))
		var at: Dictionary = trains.train_at(line, n, t, float(lh[0]))
		var err: float = trains.car_transform(line, at, 0).origin.distance_to(row[2])
		judged += 1
		worst = maxf(worst, err)
		if absf(float(at["v"])) > 1.0:
			worst_moving = maxf(worst_moving, err)
	print("MLOAD match %.1f guest %d rows %d worst %.3f worst_moving %.3f settling %d" % [_clock / 60.0, r, judged, worst, worst_moving, settling])


func _late_at(line: String, n: int, unix: float) -> Array:
	var word: Dictionary = {}
	for h: Array in _late_hist:
		if float(h[0]) <= unix:
			word = h[1]
		else:
			break
	var l: Array = word.get(line, [])
	return l[n] if n < l.size() else [0.0, -1.0]


func _changed_near(line: String, n: int, unix: float) -> bool:
	for i in range(1, _late_hist.size()):
		var h: Array = _late_hist[i]
		if absf(float(h[0]) - unix) > SETTLE:
			continue
		var a: Array = (_late_hist[i - 1][1] as Dictionary).get(line, [])
		var b: Array = (h[1] as Dictionary).get(line, [])
		if str(a[n] if n < a.size() else null) != str(b[n] if n < b.size() else null):
			return true
	return false


# --- guest 1: the doors ---

func _door_step() -> void:
	if host_ride == "" or host_n < 0 or not trains.circuits.has(host_ride):
		return
	var key := "%s/%d" % [host_ride, host_n]
	var at: Dictionary = trains.train_at(host_ride, host_n)
	var c: Dictionary = trains.circuits[host_ride]
	var car: Dictionary = c["car"]
	var half := float(car["width"]) / 2.0
	match _g1_state:
		"wait":
			if at["station"] == "" or float(at["door"]) < 1.0 or float(at["u"]) > 3.0 or not trains.shown.has(key):
				if at["station"] == "":
					_g1_last_key = ""
					if _go_next:          # (on ahead to the platform of the host's train's next stop)
						_go_next = false
						var stop: Dictionary = trains.next_stop(host_ride, host_n)
						_stand(trains.platform_spot(host_ride, stop, 0).origin + Vector3.UP * 0.1)
						_home = me.global_position
				_hold_on_platform()
				return
			var stop_key := "%s/%s" % [at["station"], at["leg"]]
			if stop_key == _g1_last_key:
				return
			_g1_last_key = stop_key
			var side := 1.0 if at["leg"] == "out" else -1.0
			var tf: Transform3D = trains.car_transform(host_ride, at, 1)
			_stand(tf * Vector3(side * half, float(car["floor"]) + 0.05, 0.0))
			_g1_state = "door"
			_g1_since = _clock + float(at["dur"]) - 0.5 - float(car["door_move"]) - float(at["u"])     # (when the doors would begin to shut: the time is counted from there)
		"door":
			var tf: Transform3D = trains.car_transform(host_ride, at, 1)
			var local: Vector3 = tf.affine_inverse() * me.global_position
			var side := 1.0 if at["leg"] == "out" else -1.0
			var in_way := absf(local.x - side * half) < 0.45 and absf(local.z) < float(car["door_width"]) / 2.0 + 0.3
			if in_way and absf(float(at["v"])) > 0.5:
				_door_done("stuck")
			elif not in_way:
				_door_done("in" if str(me.aboard) != "" else "out")
			elif _clock - _g1_since > 40.0:
				_door_done("stuck")
		"aboard":
			if at["station"] != "" and float(at["door"]) >= 1.0 and float(at["u"]) > 1.0:
				_stand(trains.platform_spot(host_ride, {"x": float(at["x"]), "leg": at["leg"]}, 0).origin + Vector3.UP * 0.1)
				_g1_last_key = "%s/%s" % [at["station"], at["leg"]]
				_g1_state = "wait"
				_go_next = true


## Seconds past the moment the doors would have begun to shut (door_hold, 4 s, is the rule).
func _door_done(how: String) -> void:
	var s := _clock - _g1_since
	_g1_steps.append([snappedf(s, 0.1), how])
	print("MLOAD door %.1f %.1f %s" % [_clock / 60.0, s, how])
	_g1_state = "aboard" if how == "in" else "wait"
	_go_next = how != "in"
	if how == "stuck":
		_stand(me.global_position + Vector3.UP * 3.0)


var _home := Vector3.INF


func _hold_on_platform() -> void:
	if _home == Vector3.INF or (str(me.aboard) == "" and me.global_position.distance_to(_home) > 3.0 and _g1_state == "wait"):
		_home = me.global_position
	if me.global_position.y < _home.y - 2.0:
		_stand(_home + Vector3.UP * 0.1)


# --- every copy: the minute ---

func _sample() -> void:
	var sent := 0.0
	var recv := 0.0
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if link != null and link.host != null:
		sent = link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		recv = link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	var secs := sample if _n > 0 else maxf(1.0, _clock)
	var riders := 0
	var cars := 0
	for key: String in trains.shown:
		cars += trains.shown[key].size()
	for p in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(p) and str(p.get("aboard")) != "":
			riders += 1
	var minute := _clock / 60.0
	print("MLOAD sample %.1f role %d mem %.1f nodes %d orphans %d objects %d worst %.0f slow %d sent %.1f recv %.1f people %d riders %d shown %d off %.1f hour %.2f" % [
		minute, role, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_COUNT)), _worst, _slow, sent / 1000.0 / secs, recv / 1000.0 / secs,
		get_tree().get_nodes_in_group("npcs").size(), riders, cars, _off, float(Rules.get_value("base:time_of_day", -1.0))])
	_worst = 0.0
	_slow = 0
	_off = 0.0
	if multiplayer.is_server():
		_host_minute(minute)
	else:
		_send_rows()
	_n += 1


func _send_rows() -> void:
	var rows := _my_rows
	_my_rows = []
	var i := 0
	while i < rows.size():
		_rows_in.rpc_id(1, role, rows.slice(i, i + 300), false)
		i += 300
	_rows_in.rpc_id(1, role, [], true)


# --- both ---

func _stand(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _quit(code: int) -> void:
	await _wait(0.3)
	get_tree().quit(code)
