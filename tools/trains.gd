extends Node
## Check: trains by the clock (core/trains.gd; DEVLOG, Iteration 228, the metro, Part 4 and
## Part 7's L5). On the lines tool's map (tools/lines.gd: a 1.48 km line, a station 240 m
## into its 500 m under the town). Both copies:
##     -- --host --trains --lag=150 --port=24611
##     -- --join=127.0.0.1 --trains --lag=150 --port=24611
## The host sets train 1 7.3 s late as soon as it is in the game, before the guest is in: the
## guest has it only from what a joining guest is sent. Train 2 is made 3.1 s late while the
## guest watches. Verdicts (the host's):
##   table     the circuit: a stop at the station each way and at each end, the place never
##             jumps (0.05 s apart, no step longer than the line's speed allows), never faster
##             than the line's speed, at least two trains evenly spaced; the cars' places the
##             same on both legs where a train turns round (the crossover lands on the track)
##   near      with the host on the station's platform (under the land), exactly the trains
##             whose middle is within the car file's reach have cars, three each, named alike
##   above     with the host on the land over the station (item 164): exactly the trains within
##             reach that are out in the open, or in their tunnel within the car file's
##             tunnel_reach, have cars (Iteration 328: a train in its tunnel is not made for an
##             eye above the land that cannot see it); the platform, its stair's foot and a
##             point in the tunnel all count as under the land, the spot over the station not
##   far       taken 3 km off, no car is left; back, they are made again
##   doors     a train stopped at the station: the platform side's leaves slid apart by half a
##             doorway, the other side's shut; running, every leaf shut
##   board     the station's board shows the countdown to the next train each way, and it
##             falls a second a second
##   speed     the guest's trains (its cars where it has them, else its table), against where
##             the host says they are at the same instant, at 20 m/s or more: within 0.5 m
##   stopping  the same, under 20 m/s (braking, standing, setting off): within 0.5 m
##   joined    the guest had train 1's lateness from joining and train 2's from the change,
##             and its trains 1 and 2 are within 0.5 m
## Made faults: --trains-break=clock (either copy): that copy's clock a second out; speed and
## stopping FAIL. --trains-break=rows (board rows swapped), --trains-break=wrongtime (the board shows 0:59
## for a 0:22 due) and --trains-break=stale (the boards redrawn only every 0.8 s) and --trains-break=drift (the clock runs 1.5 times fast) each FAIL board. Ends with TRAINS: PASS or TRAINS: FAIL.

const NAME := "tool_line"
const STATION := "tool_station"
const BAR := 0.5
const VERDICTS := 9
const SAMPLE_FOR := 30.0          # seconds the guest watches

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var report: Dictionary = {}       # the host: what the guest sent
var chunks: Array = []
var _late_before_guest := false
var late_at := INF                # the host's clock when train 2 was made late
const SETTLE := 0.5               # train 2's looks this long after it was made late are not judged (the word is on its way)


func _ready() -> void:
	name = "TrainsCheck"           # (the same path on both machines: the guest reports to it)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	if multiplayer.is_server():
		_late_before_guest = multiplayer.get_peers().is_empty()
		await _until(func(): return not trains.circuits.is_empty(), 60.0)
		if trains.circuits.is_empty():
			_verdict("table", false, "no line came up: core/trains.gd found no lines on the map")
			_finish()
			return
		trains.set_late(NAME, 1, 7.3)
		await _host()
	else:
		await _guest()


# --- the host ---

func _host() -> void:
	var c: Dictionary = trains.circuits[NAME]
	_table(c)
	var me: Node3D = main.local_player()
	var st := _station_spot()
	_stand(me, st)
	await _wait(1.0)
	await _whole(c)
	_near(c, me, "near")
	_stand(me, _over_spot())
	await _wait(1.0)
	await _whole(c)
	_above(c, me)
	_stand(me, st + Vector3(0, 0, 3000))
	await _wait(1.0)
	var left := get_tree().get_nodes_in_group("walkable").filter(func(b): return str(b.name).begins_with("Train_")).size()
	_stand(me, st)
	await _wait(1.0)
	var back := _count_cars()
	_verdict("far", left == 0 and back > 0, "3 km off, %d cars left (0); back at the station, %d made again" % [left, back])
	await _board()
	# Train 2 late while the guest watches (it is watching by now, or will be).
	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
	await _wait(4.0)
	trains.set_late(NAME, 2, 3.1)
	late_at = trains.now()
	await _doors(c)
	await _until(func(): return not report.is_empty(), 150.0)
	_judge_guest()
	_finish()


## On the station's platform, half its width in from the edge (item 164: until then this stood
## on the land 12 m beside the line, which Iteration 328 made a place that cannot see the tunnel).
func _station_spot() -> Vector3:
	var p: Dictionary = _platform()
	if p.is_empty():
		return _over_spot()
	return (p["xf"] as Transform3D) * Vector3(float(p["size"].y) * 0.5, 0.1, 0.0)


## The platform's marker in the world, {xf, size}, or {} if the station has none.
func _platform() -> Dictionary:
	for s: Dictionary in trains.lines.stations:
		if s["name"] == STATION and not s["markers"]["platform"].is_empty():
			var m: Dictionary = s["markers"]["platform"][0]
			return {"xf": (s["xf"] as Transform3D) * (m["at"] as Transform3D), "size": m["size"]}
	return {}


## On the land over the station, 12 m beside the line (where the near check stood before item 164).
func _over_spot() -> Vector3:
	var s: Dictionary = trains.lines.list[NAME]["stations"][0]
	var p: Vector3 = trains.lines.place_at(NAME, float(s["dist"]))
	return Vector3(p.x, float(main.city.height(p.x, p.z + 12.0)) + 0.1, p.z + 12.0)


func _stand(me: Node3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


## A train that has just come within reach is made a car a step (core/trains.gd, _bring): it may have those steps, and no more.
func _whole(c: Dictionary) -> void:
	for i in int(c["cars"]) * maxi(trains._coming.size(), 1) + 1:      # (one car a step for all the trains that come together)
		if trains._coming.is_empty():
			return
		await get_tree().physics_frame


func _count_cars() -> int:
	var n := 0
	for key: String in trains.shown:
		n += trains.shown[key].size()
	return n


func _table(c: Dictionary) -> void:
	var line: Dictionary = trains.lines.list[NAME]
	var v: float = line["speed"]
	var step := 0.05
	var worst_jump := 0.0
	var fastest := 0.0
	var t := 0.0
	var last: Dictionary = trains.train_at(NAME, 0, 0.0)
	var period: float = c["period"]
	while t < period + 1.0:
		t += step
		var at: Dictionary = trains.train_at(NAME, 0, t)
		worst_jump = maxf(worst_jump, absf(float(at["x"]) - float(last["x"])))
		fastest = maxf(fastest, absf(float(at["v"])))
		last = at
	var stops := {"out": 0, "back": 0, "ends": 0}
	var sd := clampf(float(line["stations"][0]["dist"]), float(c["a0"]), float(c["a1"]))
	for s: Dictionary in c["segs"]:
		if s["kind"] != "dwell":
			continue
		if s["station"] == STATION and absf(float(s["x0"]) - sd) < 0.01:
			stops[s["leg"]] += 1
		elif s["station"] == "":
			stops["ends"] += 1
	# Where it turns round, the cars stand in the same place on the leg it ends and the leg it starts.
	var turn := 0.0
	for pair in [[c["a1"], "out", "back"], [c["a0"], "back", "out"]]:
		for k in int(c["cars"]):
			var a: Transform3D = trains.car_transform(NAME, {"x": pair[0], "leg": pair[1]}, k)
			var b: Transform3D = trains.car_transform(NAME, {"x": pair[0], "leg": pair[2]}, k)
			turn = maxf(turn, a.origin.distance_to(b.origin))
	var ok: bool = stops["out"] == 1 and stops["back"] == 1 and stops["ends"] == 2 and worst_jump <= v * step + 0.01 and fastest <= v + 0.001 and int(c["n"]) >= 2 and turn < 0.01
	_verdict("table", ok, "a circuit of %.1f s, %d trains %.1f s apart (the line's headway %.0f); stops at the station out %d, back %d (1 each), at the ends %d (2); the most a train moved in 0.05 s %.3f m (%.3f), fastest %.2f m/s (%.0f); where it turns, the cars stand %.4f m apart on the two legs (0.01)" % [
		period, c["n"], c["headway"], line["headway"], stops["out"], stops["back"], stops["ends"], worst_jump, v * step + 0.01, fastest, v, turn])


func _near(c: Dictionary, me: Node3D, what: String) -> void:
	var reach := float(c["car"]["reach"]) + float(c["h"])
	var want: Array = []
	for n in int(c["n"]):
		var at: Dictionary = trains.train_at(NAME, n)
		if trains.lines.place_at(NAME, at["x"]).distance_to(me.global_position) < reach:
			want.append("%s/%d" % [NAME, n])
	var have: Array = trains.shown.keys()
	want.sort()
	have.sort()
	var three := true
	for key: String in have:
		three = three and trains.shown[key].size() == int(c["cars"])
		for k in trains.shown[key].size():
			three = three and str(trains.shown[key][k].name) == "Train_%s_%d_%d" % [NAME, int(key.get_slice("/", 1)), k]
	_verdict(what, want == have and three and not want.is_empty(), "within %.0f m of the station: trains %s should have cars, %s have; %d cars each, named alike: %s" % [reach, str(want), str(have), c["cars"], three])


## Item 164: on the land over the station, a train in its tunnel has cars only within tunnel_reach;
## one in the open, within reach. And what counts as under the land: the platform, the stair's
## foot, a point in the tunnel; not the spot over the station.
func _above(c: Dictionary, me: Node3D) -> void:
	var lines = trains.lines
	var reach := float(c["car"]["reach"]) + float(c["h"])
	var tunnel_reach := float(c["car"].get("tunnel_reach", c["car"]["reach"])) + float(c["h"])
	var eye := me.global_position
	var want: Array = []
	var hidden := 0
	for n in int(c["n"]):
		var place: Vector3 = lines.place_at(NAME, trains.train_at(NAME, n)["x"])
		var d := place.distance_to(eye)
		var in_tunnel: bool = not lines.under_at(place + Vector3.UP * 1.5).is_empty()
		if d < reach and in_tunnel and d >= tunnel_reach:
			hidden += 1
		elif d < reach:
			want.append("%s/%d" % [NAME, n])
	var have: Array = trains.shown.keys()
	want.sort()
	have.sort()
	# where the rule's eye counts as under the land
	var s: Dictionary = lines.list[NAME]["stations"][0]
	var deep_at := float(s["dist"]) + 150.0
	var deep: Vector3 = lines.place_at(NAME, deep_at)
	var foot := false
	for st: Dictionary in lines.stations:
		if st["name"] == STATION and st["stand"].has("stair"):
			var sr: Dictionary = st["stand"]["stair"]
			var at: Vector3 = (st["xf"] as Transform3D) * Vector3((float(sr["x0"]) + float(sr["x1"])) * 0.5, float(sr["y0"]) + 0.1, float(sr["z0"]) + 0.5)
			foot = not lines.under_at(at + Vector3.UP * 0.9).is_empty()
	var under_plat: bool = not lines.under_at(_station_spot() + Vector3.UP * 0.9).is_empty()
	var under_deep: bool = lines.lie_at(NAME, deep_at) == "under" and not lines.under_at(deep + Vector3.UP * 0.9).is_empty()
	var under_over: bool = not lines.under_at(eye + Vector3.UP * 0.9).is_empty()
	_verdict("above", want == have and under_plat and under_deep and foot and not under_over and tunnel_reach < reach,
		"on the land over the station: trains %s should have cars (in the open within %.0f m, or in the tunnel within %.0f m), %s have; %d within reach left unmade in the tunnel; under the land: the platform %s, the stair's foot %s, the tunnel 150 m on %s (all true), the spot over the station %s (false)" % [
		str(want), reach, tunnel_reach, str(have), hidden, under_plat, foot, under_deep, under_over])


func _board() -> void:
	var b: Array = []
	for x: Array in trains.boards:
		if x[2] == STATION:
			b = x
	if b.is_empty():
		_verdict("board", false, "no board at the station")
		return
	await _until(func(): return trains.next_at(NAME, STATION, "out") > 8.0 and trains.next_at(NAME, STATION, "back") > 8.0, 90.0)
	var first: float = trains.next_at(NAME, STATION, "out")
	var w0: float = trains.local_s()
	var shown_text: String = (b[0] as Label3D).text
	await _wait(3.0)
	var then: float = trains.next_at(NAME, STATION, "out")
	var real: float = trains.local_s() - w0       # the wall clock the board runs on: a slow frame stretches the wait, not the board
	var later: String = (b[0] as Label3D).text
	var falls := first - then
	# (1) the full lines, each with its direction: row two is ">  " and the countdown out, row three "<  " and the countdown back.
	# The board is redrawn every quarter second, so what it shows was true a little while ago: find that lag, 0 to 1.5 s.
	var rows: PackedStringArray = later.split("\n")
	var lag := -1.0
	if rows.size() == 3:
		for k in 31:
			var l: float = k * 0.05
			if rows[1] == ">  " + trains.countdown(then + l) and rows[2] == "<  " + trains.countdown(trains.next_at(NAME, STATION, "back") + l):
				lag = l
				break
	var lines_ok: bool = lag >= 0.0
	# (2) freshness, apart: the lag is within a refresh (0.25 s) and a frame or two, so one rounding across a refresh does not fail it.
	# Measured from the board's own refresh time (the label's drawn_s), not inferred from its text: a rounded string cannot tell 0.7 s stale from fresh.
	# Watched for a second, the worst age counts: a board that waits 0.8 s between redraws is caught at its oldest, not by luck of one look.
	var age := 0.0
	var until: float = trains.local_s() + 1.0
	while trains.local_s() < until:
		age = maxf(age, trains.local_s() - float((b[0] as Label3D).get_meta("drawn_s", -100.0)))
		await get_tree().process_frame
	var fresh_ok: bool = age >= 0.0 and age <= 0.45
	# (3) the board's clock keeps the wall clock's speed over the wait (a drift fails here; a constant shift would not).
	var speed_ok: bool = falls > 2.5 and absf(falls - real) < 0.1
	var ok: bool = lines_ok and fresh_ok and speed_ok and shown_text != later
	_verdict("board", ok, "the next train out in %.2f s, %.2f s of the clock later %.2f s (it fell %.2f s); lines %s, fresh %s (oldest redraw seen %.2f s old; text lag %.2f s), speed %s; the board reads %s" % [first, real, then, falls, lines_ok, fresh_ok, age, lag, speed_ok, later.replace("\n", " | ")])


func _doors(c: Dictionary) -> void:
	# Running first: every leaf shut.
	var shut_ok := true
	var run_seen := 0
	var open_ok := false
	var open_what := "no train stopped at the station in 90 s"
	var t := 0.0
	while t < 90.0 and not open_ok:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for key: String in trains.shown:
			var n := int(key.get_slice("/", 1))
			var at: Dictionary = trains.train_at(NAME, n)
			var body: Node3D = trains.shown[key][1]
			var moved := {1.0: 0.0, -1.0: 0.0}
			for leaf: Node3D in body.get_meta("leaves"):
				var s: float = leaf.get_meta("side")
				moved[s] = maxf(moved[s], absf(leaf.position.z - float(leaf.get_meta("z0"))))
			if absf(float(at["v"])) > 5.0:
				run_seen += 1
				shut_ok = shut_ok and moved[1.0] < 0.001 and moved[-1.0] < 0.001
			elif at["station"] == STATION and float(at["door"]) >= 1.0:
				var side := 1.0 if at["leg"] == "out" else -1.0
				var half := float(c["car"]["door_width"]) / 2.0
				open_ok = absf(moved[side] - half) < 0.001 and moved[-side] < 0.001
				open_what = "train %d stopped at the station (%s): its platform side's leaves moved %.3f m (%.3f), the other side's %.3f m (0)" % [n, at["leg"], moved[side], half, moved[-side]]
	_verdict("doors", open_ok and shut_ok and run_seen > 0, "%s; running, %d looks, every leaf shut: %s" % [open_what, run_seen, shut_ok])


@rpc("any_peer", "call_remote", "reliable")
func _chunk(rows: Array, last: bool, info: Dictionary) -> void:
	chunks.append_array(rows)
	if last:
		report = info


func _judge_guest() -> void:
	if report.is_empty():
		for v in ["speed", "stopping", "joined"]:
			_verdict(v, false, "the guest sent nothing in time")
		return
	# Both copies run on one machine and read one system clock: the host's train at the
	# instant the guest looked is worked out from that clock.
	var host_minus_unix: float = trains.now() - Time.get_unix_time_from_system()
	var worst := {"speed": 0.0, "stopping": 0.0, "late": 0.0}
	var count := {"speed": 0, "stopping": 0, "late": 0, "node": 0, "settling": 0}
	var bad: Array = []            # looks over the limit: [metres, train, seconds after train 2 was made late]
	for r: Array in chunks:
		var n := int(r[1])
		var ht := float(r[0]) + host_minus_unix
		# The lateness the host had given that train at that instant: train 1's from the start,
		# train 2's from late_at (its looks just after are skipped, the word on its way).
		var late := 7.3 if n == 1 else (3.1 if n == 2 and ht >= late_at else 0.0)
		if n == 2 and ht >= late_at and ht < late_at + SETTLE:
			count["settling"] += 1
			continue
		var at: Dictionary = trains.train_at(NAME, n, ht, late)
		var want: Vector3 = trains.car_transform(NAME, at, 0).origin
		var err := want.distance_to(r[2])
		var kind := "speed" if absf(float(at["v"])) >= 20.0 else "stopping"
		worst[kind] = maxf(worst[kind], err)
		if err > BAR:
			bad.append([err, n, ht - late_at, r[3]])
		count[kind] += 1
		if r[3]:
			count["node"] += 1
		if n == 1 or n == 2:
			worst["late"] = maxf(worst["late"], err)
			count["late"] += 1
	# When the guest heard that train 2 is late, beside the looks that were out: before it heard, it runs train 2 to its old time.
	var heard := float(report.get("heard", 0.0)) + host_minus_unix - late_at if float(report.get("heard", 0.0)) > 0.0 else INF
	print("TRAINS late: the guest heard of train 2's %.2f s after it was made late; %d looks over %.1f m, %d of them train 2 before it heard" % [heard, bad.size(), BAR,
		bad.filter(func(b: Array) -> bool: return b[1] == 2 and b[2] >= 0.0 and b[2] <= heard).size()])
	for b: Array in bad.slice(0, 5):
		print("TRAINS late: train %d %.2f m out, %.2f s after, cars made here: %s" % [b[1], b[0], b[2], b[3]])
	var clock := "the guest's clock %d answers, round trip %.0f ms" % [report.get("words", 0), float(report.get("rtt", 0.0)) * 1000.0]
	_verdict("speed", count["speed"] > 100 and worst["speed"] <= BAR, "%d looks at 20 m/s or more, the worst %.3f m from the host's (%.1f); %s; %d of all looks were the guest's cars" % [count["speed"], worst["speed"], BAR, clock, count["node"]])
	_verdict("stopping", count["stopping"] > 100 and worst["stopping"] <= BAR, "%d looks under 20 m/s, the worst %.3f m (%.1f)" % [count["stopping"], worst["stopping"], BAR])
	var lates: Array = report.get("lates", [])
	var got1: bool = lates.size() > 2 and absf(float(lates[1][0]) - 7.3) < 0.001
	var got2: bool = lates.size() > 2 and absf(float(lates[2][0]) - 3.1) < 0.001
	_verdict("joined", got1 and got2 and _late_before_guest and count["late"] > 100 and worst["late"] <= BAR, "train 1 made 7.3 s late before the guest was in (%s), the guest has %s; train 2 made 3.1 s late while it watched, it has %s; its trains 1 and 2 at worst %.3f m (%.1f) over %d looks (%d in the %.1f s after the change not judged)" % [
		_late_before_guest, str(lates[1]) if lates.size() > 1 else "nothing", str(lates[2]) if lates.size() > 2 else "nothing", worst["late"], BAR, count["late"], count["settling"], SETTLE])


# --- the guest ---

func _guest() -> void:
	await _until(func(): return not trains.circuits.is_empty() and trains.clock_words >= 12, 90.0)
	if trains.circuits.is_empty() or trains.clock_words < 12:
		print("TRAINS guest: no lines or no clock (%d answers)" % trains.clock_words)
		_send([], {"words": trains.clock_words})
		return
	var heard := [0.0]             # the clock on the wall as train 2's lateness came
	Net.shared_changed.connect(func(key: String, value) -> void:
		if key == "trains" and heard[0] == 0.0 and value is Dictionary and value.has(NAME) and (value[NAME] as Array).size() > 2 and float(value[NAME][2][0]) > 3.0:
			heard[0] = Time.get_unix_time_from_system())
	var me: Node3D = main.local_player()
	_stand(me, _station_spot())
	var rows: Array = []
	var c: Dictionary = trains.circuits[NAME]
	var t := 0.0
	while t < SAMPLE_FOR:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var unix: float = trains.posed_unix      # (the instant its cars were put where they are, this step)
		for n in int(c["n"]):
			var key := "%s/%d" % [NAME, n]
			if trains.shown.has(key):
				rows.append([unix, n, (trains.shown[key][0] as Node3D).global_position, true])
			else:
				# (no cars: its place by the table, worked out and dated in the same instant. Dated by the last step, as until
				# 2027-01-01, a lateness that came in between put the look before the change, 68 m out.)
				rows.append([Time.get_unix_time_from_system(), n, trains.car_transform(NAME, trains.train_at(NAME, n), 0).origin, false])
	var all: Dictionary = Net.shared.get("trains", {})
	print("TRAINS guest: %d looks, clock %d answers, round trip %.0f ms" % [rows.size(), trains.clock_words, trains.clock_rtt * 1000.0])
	_send(rows, {"words": trains.clock_words, "rtt": trains.clock_rtt, "lates": all.get(NAME, []), "heard": heard[0]})


func _send(rows: Array, info: Dictionary) -> void:
	var i := 0
	while i < rows.size():
		_chunk.rpc_id(1, rows.slice(i, i + 400), false, {})
		i += 400
		await get_tree().process_frame
	_chunk.rpc_id(1, [], true, info if not info.is_empty() else {"words": 0})
	await _wait(3.0)
	get_tree().quit()


# --- both ---

func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: trains %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: trains: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("TRAINS: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await _wait(0.5)
	get_tree().quit()
