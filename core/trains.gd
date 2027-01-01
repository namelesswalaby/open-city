extends Node
## Trains on a map's lines, worked out from a shared clock (DEVLOG, Iteration 228, the metro:
## M7 and Part 4; step L5). Node "Trains", a child of main, the same path on every machine.
##
## The circuit. A train goes out along one track (the right of the run's way), crosses over
## in the kind's `tail` before the far end, stops there, comes back on the other track and
## crosses back before the near end. That closed path, with a stop of `dwell` at every station
## each way and at each end, is worked out once from the line's record into a table of time
## against distance (`circuits`). Train n of N is at the table's place for the clock's time,
## less n headways, less its own lateness. N is the circuit's time over the line's headway,
## rounded, so the trains are evenly spaced round it. A car's two ends are alike: a train
## never turns round, its cars face the run's way on both legs.
##
## Trains as numbers: a train nobody is near has no node at all. Its cars (AnimatableBody3D,
## moved by the clock, never by physics) are made when this machine's player comes within the
## car file's `reach`, a piece a step (_bring), and freed when they go beyond it (a train in its tunnel, for a player above the
## land: within `tunnel_reach`, item 160). Doors open and shut by the phase of a
## station's stop, on the right of the way the train goes (the platform side of a side
## platform; L4's stations decide where platforms are). A board at each station counts down to
## the next train each way.
##
## The clock. The host's own (seconds since it started, plus `resume_off`: a world read back from
## its file goes on from the trains' clock it was written with, pool P32). A guest asks the time every half
## second at first, then every two, and keeps the answer with the shortest round trip of the
## last twelve: the host's time plus half that round trip. With a symmetric link that is right
## to a few milliseconds whatever the lag; at 22 m/s 0.5 m is 23 ms. (--lag= is honoured: the
## question and the answer each wait half of it.)
##
## What the host shares (Net.share "trains", late joiners get it with the rest): each line's
## list of [lateness, held since (-1: running)]. Nothing streams. hold() / release() /
## set_late() are the host's (Part 4's obstacles, L7).
##
## The car's numbers are data: mods/<mod>/trains/<car>.json, named by the line's kind file.

const Aboard := preload("res://core/aboard.gd")
const Bodies := preload("res://core/bodies.gd")
const Look := preload("res://core/look.gd")
const RideLights := preload("res://core/ride_lights.gd")
const FadeIn := preload("res://core/fade_in.gd")
const END_PIER := 0.45              # item 174: the solid wall at each end of a car's side, before its first window (art/metro_car.py)
const DOORWAY_DEPTH := 0.9          # metres across the car's wall that count as standing in a doorway
const PERSON_CLEAR := 0.5           # a person's half width (0.35 m) and 0.15 m to spare
const DEFAULT_CAR :={"length": 19.5, "width": 2.9, "height": 3.4, "floor": 1.0, "gap": 1.0, "wall": 0.12,
	"doors": 3, "door_width": 1.3, "door_height": 2.0, "door_move": 1.0, "accel": 1.0, "brake": 1.1,
	"reach": 450.0, "tunnel_reach": 150.0, "color": "#8c8f94", "door_color": "#b8a24a", "window_color": "#30353b"}

var main: Node
var _car_parts: Dictionary = {}    # a car file's hash -> {mesh, boxes: [[BoxShape3D, centre]]}, shared by every car of it (_make_car)
var lines = null                    # core/lines.gd (the city's ways read it)
## line name -> {name, length, segs: [{t, dur, kind ("run"|"dwell"), leg ("out"|"back"),
##   x0, x1, v, ta, tc, tb, a, b, station ("" at an end)}], period, n (trains), headway,
##   h (half a train), cars, car (the car file), apart (track to track), tail, z0, z1}
var circuits: Dictionary = {}
var shown: Dictionary = {}          # "line/n" -> [car bodies]
## A train met far off is made a piece a step: its cars, then its people one by one. Until its last car is there it is
## in _coming and not in `shown`, so nothing that goes by `shown` meets half a train.
var _coming: Dictionary = {}        # "line/n" -> [the car bodies made so far]
var _to_seat: Array = []            # people still to be put aboard, the first first: [key, body, spawn data, seat name ("" stands)]
var _piece_step := -1               # the physics step that made the last piece
var break_whole := "--trainarrive-break=whole" in OS.get_cmdline_user_args()     # made fault: a train is made whole in the step it comes near, as before 2027-01-01 (tools/train_arrive.gd must FAIL)
var made_log = null                 # tools/train_arrive.gd sets an Array: [physics step, key, "car" or "rider", usec, metres from the nearest player, bodies worked out on the spot for it]
const NEAR_PLAYER := 120.0          # metres: a train this near any player (they came by helicopter, a jump, a game begun here) is made whole at once
var boards: Array = []              # [Label3D, line, station name]
var break_clock := 0.0              # made fault (--trains-break=clock): this machine's clock this far out
var break_rows := false             # made fault (--trains-break=rows): the board's out and back rows swapped (tools/trains.gd's "board" must FAIL)
var break_wrongtime := false        # made fault (--trains-break=wrongtime): the board shows 37 s too much (0:59 where 0:22 is due)
var break_stale := false            # made fault (--trains-break=stale): the boards are redrawn only every 0.8 s, so they show what was true up to 0.8 s ago
var break_drift := false            # made fault (--trains-break=drift): the trains' clock runs half as fast again as the wall's
var break_patience := false         # made fault (--lines-break=patience): a train held by something heavy never ploughs
var break_aboard := false           # made fault (--trainharm-break=aboard): anyone who names a train car as theirs is passed through, car or no car, as before item 209 (tools/train_harm.gd must FAIL)
var break_train_fade := OS.get_cmdline_user_args().has("--square-fade-old")     # item 315: (with tools/heli_popin.gd's break) the cars made whole at once, as before
var break_cars := false             # made fault (--trainwalk-break=old): the cars as they were before item 174, shut ends and solid sides (tools/train_walk.gd must FAIL)
var break_stands := false           # made fault (--lines-break=stands): riders stood by the formula before item 204 (two in one spot; tools/metro_people.gd must FAIL)
static var break_spots := OS.get_cmdline_user_args().has("--metroriders-break=spots")      # made fault (--metroriders-break=spots): riders stood on item 204's spots, in front of the benches under the grab rails, as before item 210 (tools/metro_riders.gd must FAIL)
var break_stash := false           # made fault (--trackclear-break=stash, set by tools/track_clear.gd): riders and station police are not transient, so a block put to sleep keeps them and brings them back on the rails, and nobody clears a rider whose car is gone, as before item 208 (tools/track_clear.gd must FAIL)
var break_seated := false          # made fault (--trainseats-break=riders, tools/train_seats.gd): riders made with a car all stand, as before item 205 (its "riders" must FAIL)
var keep_stranded := false         # tools only: tools/train_harm.gd makes a stranded rider on purpose, to see item 209's strike (the last guard) take them
var stranded_cleared := 0          # host, for tests: people taken away because the train car they stood in was gone (item 208)
var break_police := false           # made fault (--lines-break=police): no officer is ever put on a platform (tools/metro_people.gd must FAIL)
var break_cross := false            # made fault (--traintrack-break=cross): each end's crossover `tail` metres past the turned train, over a near station's platform, as before item 223 (tools/train_track.gd's "platform" must FAIL)
var break_track := false            # made fault (--traintrack-break=track): a car's bogies off the run's way a metre each side, not on the drawn track, as before item 223
var break_board := false           # made fault (--metropolice-break=board, tools/metro_police.gd): a loose person in a moving car (an officer who ran aboard, a body killed there) is never taken into the car's space, as before item 225 (its "body" must FAIL)
var break_stairs := false          # made fault (--metropolice-break=stairs): stair_way never routes anybody by a station's stair, as before item 225 (its "stairs" must FAIL)
var break_meet := false            # made fault (--metropolice-break=meet): the station's officers are put over with the next station's the moment the train comes in, as before item 225 (its "met" must FAIL)
var break_platform := false        # made fault (--metropolice-break=platform): the station's officers stood by the stand-in's numbers (under_at), not on the scene's platform, as before item 225 (its "aboard" must FAIL on South Ditch)
var break_doorway := false         # made fault (--metropolice-break=doorway): door_way never leads anybody to a doorway, as before item 225 (its "aboard" must FAIL)
var boarded := 0                # host, for tests: loose people taken into a car's space (item 225)
var _board_shape := BoxShape3D.new()
var break_beat := false           # item 500 made fault (--trainbeat-break): every train looks every step, near or far (tools/train_beat.gd must FAIL)
var near_look := 150.0            # item 500: metres from a player within which a train looks for obstacles every step
var far_beat := 0.15              # item 500: seconds between a far train's looks
var _looked: Dictionary = {}
var break_walk := false            # item 464: _clear_between walks every metre, as before (tools/step_cost.gd's same-answer look compares the two)
var break_skip := false            # made fault (--stepcost-break=skip): _skip_apart starts the walk two metres late (the same-answer look must FAIL)
var break_round := false           # made fault (--trainapart-break=round): trains kept apart by the round gap alone, as before item 206 (tools/train_apart.gd must FAIL)
## L8, the host's: the people standing in each train's cars, "line/n" -> [npc], made with the cars and put away with them
var riders: Dictionary = {}
## L8, the host's: officers sent for a wanted rider, peer -> {line, n, station, leg, officers: [npc], at, arrive, placed (the clock)}
var sent: Dictionary = {}
var police_stats := {"sent": 0, "officers": 0, "set_on": 0, "stood_down": 0}
## Item 317, the host's: officers sent for a rider who is no longer wanted, called off and left to stand
## (in a car, carried with it and cleared with it; on a platform, back to their spot), still put on
## their feet when the platform under them is built
var stood_down: Array = []
var break_standdown := false       # made fault (--metropolice-break=standdown, tools/metro_police.gd): the officers sent for a rider are never called off when the rider is no longer wanted, and are set on them again later, as before item 317 (its "stand down" must FAIL)
var _police_in := 0.0
## L8, every machine: the station hall this machine's player stands in ("" for none), and the names its card has shown
var here_station := ""
var station_cards: Array = []
## The host: what holds each train it has held (L7): "line/n" -> {why ("plough"|"apart"|"door"), since (the clock)}.
var meets: Dictionary = {}
## The host's counts (the check reads them).
var meet_stats := {"struck": 0, "killed": 0, "knocked": 0, "thrown": 0, "ploughs": 0, "shoved": 0, "cleared": 0,
	"door_holds": 0, "door_moved": 0, "apart_holds": 0, "longest_hold": 0.0,
	"looks_near": 0, "looks_far": 0, "looks_far_skipped": 0}
var _struck: Dictionary = {}        # body instance id -> the clock when a train last struck it (one blow a pass)

# --- the clock ---
var clock_off := 0.0                # a guest: the host's clock less this machine's
## The host: its clock's start, so that a kept world's trains go on from where they were (pool P32):
## main.keep_back() sets it from the world file's "trains" {"t"}, the trains' clock when it was written.
var resume_off := 0.0
var clock_rtt := INF                # the round trip of the answer kept
var clock_words := 0
var _samples: Array = []            # [round trip, offset]
var _ask_in := 0.0
var _board_in := 0.0
var _mats: Dictionary = {}
var _due: Array = []                # [local time, what] (--lag)
## When the cars were last put where they are: this machine's system time and the clock's
## (the check compares a guest's cars with the host's at the same instant).
var posed_unix := 0.0
var posed_t := 0.0


func _ready() -> void:
	name = "Trains"
	process_physics_priority = -100         # the cars move before the players do (aboard carries them by it)
	for arg in OS.get_cmdline_user_args():
		if arg == "--trains-break=clock":
			break_clock = 1.0
		elif arg == "--trains-break=rows":
			break_rows = true
		elif arg == "--trains-break=wrongtime":
			break_wrongtime = true
		elif arg == "--trains-break=stale":
			break_stale = true
		elif arg == "--trains-break=drift":
			break_drift = true
		elif arg == "--lines-break=patience":
			break_patience = true
		elif arg == "--lines-break=stands":
			break_stands = true
		elif arg == "--lines-break=police":
			break_police = true
		elif arg == "--trainapart-break=round":
			break_round = true
		elif arg == "--trainbeat-break":
			break_beat = true
		elif arg == "--stepcost-break=walk":
			break_walk = true
		elif arg == "--stepcost-break=skip":
			break_skip = true
		elif arg == "--traintrack-break=cross":
			break_cross = true
		elif arg == "--traintrack-break=track":
			break_track = true


func setup(m: Node) -> void:
	main = m


var _t0 := Time.get_ticks_usec() / 1000000.0


func local_s() -> float:
	return Time.get_ticks_usec() / 1000000.0


## Seconds on the trains' clock: the host's.
func now() -> float:
	var drift := (local_s() - _t0) * 0.5 if break_drift else 0.0
	if multiplayer.is_server():
		return local_s() + resume_off + break_clock + drift
	return local_s() + clock_off + break_clock + drift


func clock_known() -> bool:
	return multiplayer.is_server() or clock_words > 0


func _ask() -> void:
	_ping.rpc_id(1, local_s())


@rpc("any_peer", "call_remote", "unreliable")
func _ping(sent: float) -> void:
	if not multiplayer.is_server():
		return
	var who := multiplayer.get_remote_sender_id()
	_later(func(): _pong.rpc_id(who, sent, local_s() + resume_off))


@rpc("authority", "call_remote", "unreliable")
func _pong(sent: float, host_t: float) -> void:
	_later(func(): _answer(sent, host_t))


## --lag= (testing): a word is dealt with half the lag after it came. Kept by the clock, not
## by a timer: a timer made in the middle of a frame is counted down by that whole frame, so
## it went off up to a frame early and the two halves were not alike (a round trip of 136 ms
## at 150 of lag, and the guest's clock 70 ms out).
func _later(what: Callable) -> void:
	if Net.lag <= 0.0:
		what.call()
	else:
		_due.append([local_s() + Net.lag / 2.0, what])


func _answer(sent: float, host_t: float) -> void:
	var back := local_s()
	var rtt := back - sent
	_samples.append([rtt, host_t + rtt / 2.0 - back])
	if _samples.size() > 12:
		_samples.pop_front()
	var best: Array = _samples[0]
	for s: Array in _samples:
		if s[0] < best[0]:
			best = s
	clock_rtt = best[0]
	clock_off = best[1]
	clock_words += 1


# --- the table ---

func _car_of(form: Dictionary) -> Dictionary:
	var car := DEFAULT_CAR.duplicate()
	var cars: Dictionary = Mods.data_by_id("trains")
	var id := str(form.get("car", ""))
	var file: Dictionary = cars.get(id, {})
	if file.is_empty():
		for k: String in cars:
			if k.get_slice(":", 1) == id.get_slice(":", id.get_slice_count(":") - 1):
				file = cars[k]
	for k: String in file:
		car[k] = file[k]
	car["_mod"] = id.get_slice(":", 0) if id.contains(":") else "base"      # (where its model is: the mod the file came from)
	return car


## The line's circuit, worked out once. Public for the check.
func circuit_of(line: Dictionary) -> Dictionary:
	var form: Dictionary = line["form"]
	var car := _car_of(form)
	var cars := int(form.get("cars", 3))
	var h := (cars * float(car["length"]) + (cars - 1) * float(car["gap"])) / 2.0
	var length: float = line["length"]
	var a0 := h + 1.0
	var a1 := length - h - 1.0
	var stops: Array = []
	for s: Dictionary in line["stations"]:
		var d := clampf(float(s["dist"]), a0, a1)
		if d - a0 > 1.0 and a1 - d > 1.0:
			stops.append([d, s["name"]])
	stops.sort_custom(func(p, q): return p[0] < q[0])
	var dwell := float(form.get("dwell", 10.0))
	var v: float = line["speed"]
	var c := {"name": line["name"], "length": length, "segs": [], "h": h, "cars": cars, "car": car,
		"apart": float(form.get("track_apart", 3.6)), "tail": float(form.get("tail", 60.0)), "a0": a0, "a1": a1}
	c["z0"] = a0 + h
	c["z1"] = a1 - h
	# Item 223 (a playtester, 2026-12-07: "the metro just pulled into the station diagonally"): the
	# crossover at each end ran `tail` metres from where the turned train's cars end, and the Yards
	# platform is nearer the line's end than that, so a train stood at it across both tracks. Each
	# crossover now ends `cross_clear` short of where a train stopped at the end's last station has its
	# cars, and is never shorter than `cross_least` (it reaches back under the turned train if it must:
	# that train stands at no platform). (`break_cross`, the made fault: as before.)
	var tail: float = c["tail"]
	var clear := float(form.get("cross_clear", 2.0))
	var least := float(form.get("cross_least", 30.0))
	c["c0"] = [c["z0"], c["z0"] + tail]
	c["c1"] = [c["z1"] - tail, c["z1"]]
	if not stops.is_empty() and not break_cross:
		var hi0 := minf(float(c["z0"]) + tail, float(stops[0][0]) - h - clear)
		var lo0 := maxf(maxf(hi0 - tail, minf(float(c["z0"]), hi0 - least)), 0.0)
		c["c0"] = [lo0, maxf(hi0, lo0 + 1.0)]
		var lo1 := maxf(float(c["z1"]) - tail, float(stops[-1][0]) + h + clear)
		var hi1 := minf(minf(lo1 + tail, maxf(float(c["z1"]), lo1 + least)), length)
		c["c1"] = [minf(lo1, hi1 - 1.0), hi1]
	# The drawn rails (core/ways.gd, flat_strip): each place's across, mitred, so that a car's bogies
	# stand on the rails the game draws, on a curve too (a car is a chord of its track).
	var Ways = load("res://core/ways.gd")
	var across := PackedVector3Array()
	for e: Array in Ways.flat_strip(line["run"], 1.0, false):
		across.append((e[1] - e[0]) * 0.5)
	c["run"] = line["run"]
	c["dist"] = line["dist"]
	c["across"] = across
	var t := 0.0
	var out: Array = [[a0, ""]] + stops + [[a1, ""]]
	var back: Array = out.duplicate()
	back.reverse()
	for leg_pts: Array in [["out", out], ["back", back]]:
		var leg: String = leg_pts[0]
		var pts: Array = leg_pts[1]
		for i in pts.size():
			if i > 0:
				if _one_speed(line, float(pts[i - 1][0]), float(pts[i][0])):
					var vr: float = v if line.get("speeds", []).size() <= 1 else lines.speed_at(line["name"], (float(pts[i - 1][0]) + float(pts[i][0])) / 2.0)
					t = _run(c, t, leg, float(pts[i - 1][0]), float(pts[i][0]), vr, float(car["accel"]), float(car["brake"]))
				else:
					t = _run_stretches(c, t, leg, float(pts[i - 1][0]), float(pts[i][0]), line, float(car["accel"]), float(car["brake"]))
			if i < pts.size() - 1:
				# A stop: at a station, or the end the leg starts from.
				c["segs"].append({"t": t, "dur": dwell, "kind": "dwell", "leg": leg, "x0": pts[i][0], "x1": pts[i][0], "v": 0.0, "station": pts[i][1]})
				t += dwell
	c["period"] = t
	c["n"] = maxi(1, roundi(t / maxf(float(line["headway"]), 1.0)))
	c["headway"] = t / float(c["n"])
	# Never more trains than the timetable can keep `keep_apart` apart (P33, Iteration 320): on the
	# region's ride 24 trains 41 s apart came within 21 m at the Yards end on time, every train was held
	# there every circuit, and the lateness grew without end. Fewer trains, each a longer headway, until
	# the closest pair on time is far enough apart. The same on every machine: the map alone decides.
	c["asked_n"] = c["n"]
	var keep := float(form.get("keep_apart", 80.0))
	circuits[str(line["name"])] = c          # (train_at reads the table from here)
	# (item 482: the scan stops at the first gap below `keep`: a rejected count needs no minimum.)
	while int(c["n"]) > 1 and closest_on_time(str(line["name"]), c, keep) < keep:
		c["n"] = int(c["n"]) - 1
		c["headway"] = t / float(c["n"])
	return c


## The closest the front of a train comes to the back of the one ahead over a whole circuit, every
## train on time (looked at every 0.5 s; the trains are alike, so a train against the one and the two
## ahead of it is all of them): round the circuit, and on the track it will be on (item 206: at each
## end the train coming in crosses onto the track the one going out is still on).
## `stop_below`: give up at the first gap strictly below it (the value returned is then that gap, not the
## minimum); the default scans the whole circuit and returns the true minimum.
func closest_on_time(name: String, c: Dictionary, stop_below: float = -INF) -> float:
	if int(c["n"]) < 2:
		return INF
	var span := float(c["a1"]) - float(c["a0"])
	var keep := 80.0
	if lines != null and lines.list.has(name):
		keep = float(lines.list[name]["form"].get("keep_apart", 80.0))
	var worst := INF
	var t := 0.0
	while t < float(c["period"]):
		var lead := train_at(name, 0, t, 0.0)
		var follow := train_at(name, 1, t, 0.0)
		worst = minf(worst, fposmod(_round_at(c, lead) - _round_at(c, follow), 2.0 * span) - 2.0 * float(c["h"]))
		if not break_round:
			worst = minf(worst, _clear_between(c, follow, lead, keep))
			if int(c["n"]) > 2:
				worst = minf(worst, _clear_between(c, train_at(name, 2, t, 0.0), lead, keep))
		if worst < stop_below:
			return worst
		t += 0.5
	return worst


func _run(c: Dictionary, t: float, leg: String, x0: float, x1: float, v: float, a: float, b: float) -> float:
	var d := absf(x1 - x0)
	var ta := v / a
	var tb := v / b
	var da := v * v / (2.0 * a)
	var db := v * v / (2.0 * b)
	var tc := 0.0
	if da + db <= d:
		tc = (d - da - db) / v
	else:
		v = sqrt(2.0 * d * a * b / (a + b))
		ta = v / a
		tb = v / b
	c["segs"].append({"t": t, "dur": ta + tc + tb, "kind": "run", "leg": leg, "x0": x0, "x1": x1, "v": v, "ta": ta, "tc": tc, "tb": tb, "a": a, "b": b, "station": ""})
	return t + ta + tc + tb


## L10: true when a run from x0 to x1 is all at one speed (one stretch, or stretches of one speed).
func _one_speed(line: Dictionary, x0: float, x1: float) -> bool:
	var lo := minf(x0, x1)
	var hi := maxf(x0, x1)
	var seen := {}
	for s: Array in line.get("speeds", []):
		if float(s[1]) > lo and float(s[0]) < hi:
			seen[float(s[2])] = true
	return seen.size() <= 1


## L10: a run over stretches of different speeds. The fastest the train may go at each metre is
## the speed of the stretch its middle is on, what it can reach from the stop behind at `a`, and
## what it can still stop from at `b` (a step at a time, forward then back); the time to each
## metre follows: a table of times (`tt`) and speeds (`vv`) a `step` (about a metre) apart.
## Between two of them the speed changes evenly, so train_at's place is exact. The same on every
## machine: it is worked out from the map alone.
func _run_stretches(c: Dictionary, t: float, leg: String, x0: float, x1: float, line: Dictionary, a: float, b: float) -> float:
	var d := absf(x1 - x0)
	var dir := signf(x1 - x0)
	var n := maxi(2, ceili(d))
	var step := d / n
	var vv := PackedFloat64Array()
	vv.resize(n + 1)
	for i in n + 1:
		var x := x0 + dir * i * step
		vv[i] = minf(lines.speed_at(line["name"], x - dir * 0.01), lines.speed_at(line["name"], x + dir * 0.01))
	vv[0] = 0.0
	vv[n] = 0.0
	for i in range(1, n + 1):
		vv[i] = minf(vv[i], sqrt(vv[i - 1] * vv[i - 1] + 2.0 * a * step))
	for i in range(n - 1, -1, -1):
		vv[i] = minf(vv[i], sqrt(vv[i + 1] * vv[i + 1] + 2.0 * b * step))
	var tt := PackedFloat64Array()
	tt.resize(n + 1)
	tt[0] = 0.0
	var top := 0.0
	for i in n:
		tt[i + 1] = tt[i] + 2.0 * step / maxf(vv[i] + vv[i + 1], 0.000001)
		top = maxf(top, vv[i])
	c["segs"].append({"t": t, "dur": tt[n], "kind": "run", "leg": leg, "x0": x0, "x1": x1, "v": top,
		"tt": tt, "vv": vv, "step": step, "station": ""})
	return t + tt[n]


## [lateness, held since] of train n of a line, as the host shared it.
func _late_of(line: String, n: int) -> Array:
	var all: Dictionary = Net.shared.get("trains", {})
	var l: Array = all.get(line, [])
	return l[n] if n < l.size() else [0.0, -1.0]


## Where train n of a line is at a time on the clock (now, when t is NAN): {x (metres along
## the run of its middle), leg, v (m/s, signed along the run), seg (index), door (0 shut to 1
## open), station (stopped at, or "")}. The one function every machine and the check use.
## (`late`: the check's, a lateness of its own instead of the host's word.)
func train_at(line: String, n: int, t: float = NAN, late: float = NAN) -> Dictionary:
	if _step_on and is_nan(t) and is_nan(late):
		# (perf/overnight: kept by line, then by number; a key made as text, "line/n", was most of the cost of the
		# 280 asks a step that find one already worked out)
		var by_n: Dictionary = _step_at.get(line, {})
		if by_n.is_empty():
			by_n = {}
			_step_at[line] = by_n
		var kept: Dictionary = by_n.get(n, {})
		if kept.is_empty():
			kept = _train_at(line, n, NAN, NAN)
			by_n[n] = kept
		return kept
	return _train_at(line, n, t, late)


## Item 464: within the host's step over the trains, "where is train n now" is asked some ten times a train
## (its gap ahead to each other train on the circuit: _gap_ahead, clear_ahead), 160 times a step at some 5 µs
## each, a millisecond of the trains' two. In the step it is worked out once a train and kept (_step_at), and
## forgotten when a hold or a let-go changes the word (_send) and at the step's end. (--stepcost-break=walk
## also turns this off: the trains as before.) Nothing that is given an answer may change it.
var _step_on := false
var _step_at: Dictionary = {}


func _train_at(line: String, n: int, t: float, late: float) -> Dictionary:
	var c: Dictionary = circuits[line]
	if is_nan(t):
		t = now()
	var lh := _late_of(line, n) if is_nan(late) else [late, -1.0]
	if float(lh[1]) >= 0.0:
		t = minf(t, float(lh[1]))
	var tm := fposmod(t - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
	var segs: Array = c["segs"]
	var lo := 0
	var hi := segs.size() - 1
	while lo < hi:
		var mid := (lo + hi + 1) / 2
		if float(segs[mid]["t"]) <= tm:
			lo = mid
		else:
			hi = mid - 1
	var s: Dictionary = segs[lo]
	var u := tm - float(s["t"])
	if s["kind"] == "dwell":
		var move := float(c["car"]["door_move"])
		var door := 0.0 if s["station"] == "" else clampf((minf(u, float(s["dur"]) - u) - 0.5) / move, 0.0, 1.0)
		return {"x": s["x0"], "leg": s["leg"], "v": 0.0, "seg": lo, "door": door, "station": s["station"], "u": u, "dur": s["dur"]}
	var dist := 0.0
	var speed := 0.0
	if s.has("tt"):                     # (L10: a run over stretches of different speeds)
		var tt: PackedFloat64Array = s["tt"]
		var vv: PackedFloat64Array = s["vv"]
		var i := clampi(tt.bsearch(u, true) - 1, 0, tt.size() - 2)
		var dt := tt[i + 1] - tt[i]
		var tau := clampf(u - tt[i], 0.0, dt)
		var acc := 0.0 if dt <= 0.0 else (vv[i + 1] - vv[i]) / dt
		dist = minf(i * float(s["step"]) + vv[i] * tau + 0.5 * acc * tau * tau, absf(float(s["x1"]) - float(s["x0"])))
		speed = vv[i] + acc * tau
		var sdir := signf(s["x1"] - s["x0"])
		return {"x": s["x0"] + sdir * dist, "leg": s["leg"], "v": sdir * speed, "seg": lo, "door": 0.0, "station": ""}
	var ta: float = s["ta"]
	var tc: float = s["tc"]
	if u < ta:
		dist = 0.5 * s["a"] * u * u
		speed = s["a"] * u
	elif u < ta + tc:
		dist = 0.5 * s["a"] * ta * ta + s["v"] * (u - ta)
		speed = s["v"]
	else:
		var left := maxf(float(s["dur"]) - u, 0.0)
		dist = absf(s["x1"] - s["x0"]) - 0.5 * s["b"] * left * left
		speed = s["b"] * left
	var dir := signf(s["x1"] - s["x0"])
	return {"x": s["x0"] + dir * dist, "leg": s["leg"], "v": dir * speed, "seg": lo, "door": 0.0, "station": ""}


## Metres right of the run's middle line for a leg at a distance along it: out on the right
## track, back on the left, the crossovers in the tail before each end.
func offset_at(c: Dictionary, leg: String, x: float) -> float:
	var half := float(c["apart"]) / 2.0
	var x0: Array = c["c0"]
	var x1: Array = c["c1"]
	if leg == "out":
		return lerpf(half, -half, smoothstep(float(x1[0]), float(x1[1]), x))
	return lerpf(half, -half, smoothstep(float(x0[0]), float(x0[1]), x))


## The rail's floor under a leg's track at a distance along the run, in the world: on the drawn
## track's straight piece between two places, each place's across mitred as core/ways.gd draws it.
func track_point(line: String, leg: String, x: float) -> Vector3:
	var c: Dictionary = circuits[line]
	var o := offset_at(c, leg, x)
	if break_track:                     # (the made fault: as before item 223, the run's way a metre each side)
		var p: Vector3 = lines.place_at(line, x)
		var q: Vector3 = lines.place_at(line, minf(x + 1.0, float(c["length"])))
		var r: Vector3 = lines.place_at(line, maxf(x - 1.0, 0.0))
		var f := Vector2(q.x - r.x, q.z - r.z).normalized()
		return p + Vector3(-f.y, 0.0, f.x) * o
	var dist: PackedFloat32Array = c["dist"]
	var run: PackedVector3Array = c["run"]
	var ac: PackedVector3Array = c["across"]
	x = clampf(x, 0.0, float(c["length"]))
	var n := clampi(dist.bsearch(x, true) - 1, 0, run.size() - 2)
	var span := dist[n + 1] - dist[n]
	var u := 0.0 if span <= 0.0 else (x - dist[n]) / span
	return run[n].lerp(run[n + 1], u) + ac[n].lerp(ac[n + 1], u) * o


## Car k's place (its floor's middle at the rail's floor) and facing (-z along the run).
func car_transform(line: String, at: Dictionary, k: int) -> Transform3D:
	var c: Dictionary = circuits[line]
	var car: Dictionary = c["car"]
	var step := float(car["length"]) + float(car["gap"])
	var mid := float(at["x"]) + (k - (int(c["cars"]) - 1) / 2.0) * step
	var bogie := float(car["length"]) * 0.35
	var pf := track_point(line, at["leg"], mid + bogie)
	var pb := track_point(line, at["leg"], mid - bogie)
	var fwd := pf - pb
	if fwd.length() < 0.01:
		fwd = Vector3.FORWARD
	return Transform3D(Basis.looking_at(fwd.normalized(), Vector3.UP), (pf + pb) / 2.0)


## Seconds until the next train stops at a station on a leg (0 while one stands there).
func next_at(line: String, station: String, leg: String) -> float:
	var c: Dictionary = circuits[line]
	var ts := -1.0
	var dur := 0.0
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] == station and s["leg"] == leg:
			ts = s["t"]
			dur = s["dur"]
	if ts < 0.0:
		return INF
	var best := INF
	var t := now()
	for n in int(c["n"]):
		var lh := _late_of(line, n)
		var te := t if float(lh[1]) < 0.0 else minf(t, float(lh[1]))
		var tm := fposmod(te - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
		if tm >= ts and tm < ts + dur:
			return 0.0
		best = minf(best, fposmod(ts - tm, float(c["period"])))
	return best


# --- the host's word on lateness ---

func _lates(line: String) -> Array:
	var all: Dictionary = Net.shared.get("trains", {}).duplicate(true)
	var l: Array = all.get(line, [])
	while l.size() < int(circuits[line]["n"]):
		l.append([0.0, -1.0])
	return l


func _send(line: String, l: Array) -> void:
	_step_at.clear()
	var all: Dictionary = Net.shared.get("trains", {}).duplicate(true)
	all[line] = l
	Net.share("trains", all)


func set_late(line: String, n: int, seconds: float) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	l[n] = [seconds, l[n][1]]
	_send(line, l)


func hold(line: String, n: int) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	if float(l[n][1]) < 0.0:
		l[n] = [l[n][0], now()]
		_send(line, l)


## A held train goes on as late as it was held; a late train stays late (Part 4).
func release(line: String, n: int) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	if float(l[n][1]) >= 0.0:
		l[n] = [float(l[n][0]) + now() - float(l[n][1]), -1.0]
		_send(line, l)


# --- each step ---

func _physics_process(delta: float) -> void:
	while not _due.is_empty() and local_s() >= float(_due[0][0]):
		(_due.pop_front()[1] as Callable).call()
	if main == null or not main.in_game:
		return
	if not multiplayer.is_server():      # (asked on a map with no line too: the lightning reads this clock, WS7)
		_ask_in -= delta
		if _ask_in <= 0.0:
			_ask_in = 0.5 if clock_words < 12 else 2.0
			_ask()
	if lines == null:
		var ways = main.city.ways if main.city != null else null
		if ways == null or ways.lines == null or ways.lines.list.is_empty():
			return
		lines = ways.lines
		for name: String in lines.rides:          # (a ride: one line, or lines that carry on from each other, L10)
			var t0 := Time.get_ticks_usec()
			circuits[name] = circuit_of(lines.rides[name])
			print("TRAINS circuit ", name, " n=", circuits[name]["n"], " built in ", (Time.get_ticks_usec() - t0) / 1000, " ms")
			_make_boards(name)
	if not multiplayer.is_server() and not clock_known():
		return
	posed_unix = Time.get_unix_time_from_system()
	posed_t = now()
	var me: Node3D = main.local_player()
	var eye := me.global_position if me != null else Vector3(INF, INF, INF)
	# Item 160: a train in its tunnel cannot be seen from above the land (from the street, a roof or
	# a helicopter), so for an eye up there it is made only within the car file's `tunnel_reach`,
	# not its whole `reach` (450 m: from the air the trains came and went under the city all the
	# while, each a frame of 40 to 170 ms making its cars, its riders and their sounds).
	var eye_up: bool = is_finite(eye.x) and lines.under_at(eye + Vector3.UP * 0.9).is_empty()
	_step_on = not break_walk
	_step_at.clear()
	for line: String in circuits:
		var c: Dictionary = circuits[line]
		var reach := float(c["car"]["reach"]) + float(c["h"])
		var tunnel_reach := float(c["car"].get("tunnel_reach", reach)) + float(c["h"])
		for n in int(c["n"]):
			var key := "%s/%d" % [line, n]
			var at := train_at(line, n, posed_t)
			var place: Vector3 = lines.place_at(line, at["x"])
			var d := place.distance_to(eye)
			var near: bool = d < reach
			if near and eye_up and d >= tunnel_reach and not lines.under_at(place + Vector3.UP * 1.5).is_empty():
				near = false                      # (in its tunnel, and this eye is above the land)
			if near and not shown.has(key):
				if _bring(line, n, key, at, place):
					shown[key] = _coming[key]
					_coming.erase(key)
			elif not near and _coming.has(key):
				for body: Node in _coming[key]:
					body.queue_free()
				_coming.erase(key)
			elif not near and shown.has(key):
				for body: Node in shown[key]:
					body.queue_free()
				shown.erase(key)
				for r in riders.get(key, []):
					if is_instance_valid(r):
						r.queue_free()
				riders.erase(key)
				_to_seat = _to_seat.filter(func(s: Array) -> bool: return s[0] != key)
			if multiplayer.is_server() and _meet(line, n, at):
				at = train_at(line, n, posed_t)       # (held or let go this step: put where the word says)
			if shown.has(key):
				_pose(line, at, shown[key])
				if multiplayer.is_server() and not break_board:
					_board_loose(shown[key], absf(float(at["v"])) > 0.05)
	_seat_next()
	_step_on = false
	_step_at.clear()
	if multiplayer.is_server():
		_police_in -= delta
		if _police_in <= 0.0:
			_police_in = 0.25
			_police_step()
			_clear_stranded()
	_board_in -= delta
	if _board_in <= 0.0:
		_board_in = 0.8 if break_stale else 0.25
		_boards_to_faces()
		for b: Array in boards:
			_board_text(b)
		_station_card(me)


func _pose(line: String, at: Dictionary, bodies: Array) -> void:
	var c: Dictionary = circuits[line]
	var car: Dictionary = c["car"]
	var right_side := 1.0 if at["leg"] == "out" else -1.0
	var slide := float(car["door_width"]) / 2.0 * float(at["door"])
	for k in bodies.size():
		var body: AnimatableBody3D = bodies[k]
		body.global_transform = car_transform(line, at, k)
		body.set_meta("door", at["door"])
		# The leaves: on the platform side they slide apart by the door's phase; the other side stays shut.
		for leaf: Node3D in body.get_meta("leaves"):
			var s: float = leaf.get_meta("side")
			var sign_z: float = leaf.get_meta("sign")
			var z0: float = leaf.get_meta("z0")
			leaf.position.z = z0 + (sign_z * slide if s == right_side else 0.0)


# --- the train meets things (Part 4 and Part 6; step L7), the host's, each step ---
#
# Ahead of each running train's front the host sweeps the car's own shape over the next few
# metres of track (`sweep` in the line's kind file, 10 m). What it finds:
#   a person or a player   no braking: at `kills_at` (8 m/s) or more killed, thrown aside and
#                          broken as a blast breaks a body; slower, knocked down and hurt
#   a car, a wreck, a prop struck a step before the bodies touch: thrown ahead and aside at the
#                          train's speed (capped at `throw_cap`), and it takes the crash's harm
#   anything of `plough_over` (8 t) or more (a tank)
#                          the train stops short (held, the host's word), waits `patience` (8 s),
#                          then shoves it at `crawl`; whatever still fouls the track
#                          `clear_after` (20 s) later is wrecked and put away, anyone inside put
#                          out hurt, and the train goes. No train is held longer than 28 s.
# A train never runs closer than `keep_apart` to the one ahead (held until the gap opens).
# A doorway that is not empty when the doors would shut holds the train; after `door_hold`
# (4 s) whoever is in it is moved to the nearer side, in or out, and the train goes.
# A rider standing on a roof is knocked off as the car comes to a portal, unless they are low
# enough (crouched) to pass under the box's roof.
# Nothing here moves a train: it is held and let go by the shared word, as L5 made it.

## True when this step held or let go the train.
func _meet(line: String, n: int, at: Dictionary) -> bool:
	var c: Dictionary = circuits[line]
	var form: Dictionary = lines.list[line]["form"]
	var key := "%s/%d" % [line, n]
	var t := now()
	var m: Dictionary = meets.get(key, {})
	if not m.is_empty():
		meet_stats["longest_hold"] = maxf(float(meet_stats["longest_hold"]), t - float(m["since"]))
		match str(m["why"]):
			"hold":                          # (held from outside, a check's or a mod's, until it lets go)
				return false
			"plough":
				return _plough(line, n, c, form, m, t)
			"door":
				return _door_wait(line, n, at, c, form, m, t)
			_:
				var go_at := maxf(float(form.get("let_go_apart", form.get("keep_apart", 80.0))), float(form.get("keep_apart", 80.0)))
				if _room_ahead(line, n, c, go_at) >= go_at:
					return _go(line, n)
				return false
	if int(c["n"]) > 1 and _room_ahead(line, n, c, float(form.get("keep_apart", 80.0))) < float(form.get("keep_apart", 80.0)):
		meet_stats["apart_holds"] += 1
		return _stop(line, n, "apart", t, 0.0)
	if at.has("u") and str(at["station"]) != "":
		var close_at := float(at["dur"]) - 0.5 - float(c["car"]["door_move"])
		if float(at["u"]) >= close_at - 0.2 and float(at["u"]) < close_at and not _in_doorways(line, at, c).is_empty():
			meet_stats["door_holds"] += 1
			return _stop(line, n, "door", t, 0.0)
	var v := absf(float(at["v"]))
	_roof(line, n, at, c, form)
	if v < 0.3:
		return false
	var dir := signf(float(at["v"]))
	var heavy := false
	if not _look_now(line, n, at, t):
		return false
	for f: Array in _ahead(line, at, c, dir, form):
		var body: Node3D = f[0]
		if _is_heavy(body, form):
			heavy = heavy or float(f[1]) <= float(form.get("stop_short", 6.0))
		elif float(f[1]) <= v * float(form.get("strike_lead", 0.1)) + 0.8:
			_strike(body, f[2], f[3], f[4], v, form, line, t)
	if heavy:
		meet_stats["ploughs"] += 1
		return _stop(line, n, "plough", t, dir)
	return false


## Item 500: does this train look for what is in its way this step? One near a player every step; the others
## on a beat (`far_beat`, 0.15 s: 4.5 m of a 30 m/s train, inside the 10 m it sweeps and the 6 m it stops short).
func _look_now(line: String, n: int, at: Dictionary, t: float) -> bool:
	var key := "%s/%d" % [line, n]
	var near := break_beat
	if not near and main.get("players") != null:
		var place: Vector3 = lines.place_at(line, at["x"])
		for p: Node in main.players.get_children():
			if p is Node3D and (p as Node3D).global_position.distance_to(place) < near_look:
				near = true
				break
	if not near:
		var last := float(_looked.get(key, -INF))
		if t - last < far_beat and t >= last:
			meet_stats["looks_far_skipped"] += 1
			return false
		meet_stats["looks_far"] += 1
	else:
		meet_stats["looks_near"] += 1
	_looked[key] = t
	return true


func _stop(line: String, n: int, why: String, t: float, dir: float) -> bool:
	hold(line, n)
	meets["%s/%d" % [line, n]] = {"why": why, "since": t, "dir": dir}
	return true


func _go(line: String, n: int) -> bool:
	release(line, n)
	meets.erase("%s/%d" % [line, n])
	return true


## Metres from this train's back to the front of the one ahead of it round the circuit.
func _gap_ahead(line: String, n: int, c: Dictionary) -> float:
	var ahead := (n - 1 + int(c["n"])) % int(c["n"])
	var span := float(c["a1"]) - float(c["a0"])
	return fposmod(_round_at(c, train_at(line, ahead)) - _round_at(c, train_at(line, n)), 2.0 * span) - 2.0 * float(c["h"])


## Item 206: the room ahead of train n, the less of the gap round the circuit to the next train and the
## clear track ahead of its front (clear_ahead: any train ahead of it on the track it is on or will be on).
func _room_ahead(line: String, n: int, c: Dictionary, keep: float) -> float:
	var room := _gap_ahead(line, n, c)
	if break_round:
		return room
	return minf(room, clear_ahead(line, n, keep))


## Item 206 (walaby, playing: "trains pass thru each other on the same track"): metres from train n's
## front to the nearest car of a train ahead of it on the circuit whose cars are on the track n is on or
## is coming to, within `look` metres of its front (INF when none). The round gap alone (_gap_ahead)
## counts the way round each end, so a train coming in crossed over onto the track the one going out was
## still leaving on, and they met head on in the crossover with the round gap near 100 m. A train behind
## on the circuit is never waited for (it waits for this one), so two trains never wait for each other.
func clear_ahead(line: String, n: int, look: float, t: float = NAN) -> float:
	var c: Dictionary = circuits[line]
	var span := float(c["a1"]) - float(c["a0"])
	var me := train_at(line, n, t)
	var mine := _round_at(c, me)
	var best := INF
	for k in int(c["n"]):
		if k == n:
			continue
		var at := train_at(line, k, t)
		if fposmod(_round_at(c, at) - mine, 2.0 * span) >= span:
			continue                     # (behind this one on the circuit)
		best = minf(best, _clear_between(c, me, at, look))
	return best


## Metres from train a's front, along its track, to the first metre where train b's cars stand on the
## same track (their middles nearer side to side than a car's width and 0.3 m): a's own length and
## `look` ahead of its front are looked at, a metre at a time; 0 where b is beside a's own cars; INF if
## b is nowhere on it. Both on one ride, so a place is a distance along its run and an offset.
func _clear_between(c: Dictionary, a: Dictionary, b: Dictionary, look: float) -> float:
	var h := float(c["h"])
	var dir := 1.0 if a["leg"] == "out" else -1.0
	var front := float(a["x"]) + dir * h
	var back := float(a["x"]) - dir * h
	var far := front + dir * look
	var lo := maxf(minf(back, far), float(b["x"]) - h)
	var hi := minf(maxf(back, far), float(b["x"]) + h)
	if lo > hi:
		return INF
	var wide := float(c["car"]["width"]) + 0.3
	# From the end of the overlap nearest a's back, towards its front and beyond: the first metre found is the nearest.
	var x := lo if dir > 0.0 else hi
	var stop := hi if dir > 0.0 else lo
	if not break_walk:
		x = _skip_apart(c, a["leg"], b["leg"], wide, x, stop, dir)
	return _walk_between(c, a["leg"], b["leg"], wide, x, stop, dir, front)


## Item 464: the metre walk of _clear_between, from x. It was the trains' dearest work (1.2 of their 2 ms a
## step, downtown on region.json: 16 trains, each against every other, up to a train's length and 80 m
## ahead a metre at a time); _skip_apart now starts it at the first metre it would have found.
func _walk_between(c: Dictionary, la: String, lb: String, wide: float, x: float, stop: float, dir: float, front: float) -> float:
	while true:
		if absf(offset_at(c, la, x) - offset_at(c, lb, x)) < wide:
			return maxf((x - front) * dir, 0.0)
		if (stop - x) * dir <= 0.0:
			return INF
		x += dir * minf(1.0, absf(stop - x))
	return INF


## Item 464: where the walk from x towards stop (a metre at a time, the last step cut short at stop) may
## start without passing a metre where the two legs' tracks are nearer than `wide`. On one leg the tracks are
## one, and on two they are apart all the way between the crossovers and meet only in them (offset_at: each
## leg's offset falls once, in its own crossover), so they are near only short of p0 (in the c0 crossover) or
## past p1 (in the c1 one), worked out once a circuit (_apart_span). The walk is started on its own grid a
## metre short of the first near metre (or of stop), so it still makes the answer itself, in two or three
## looks. Where a circuit is not so simple (crossovers that overlap), x is given back and the walk does it all.
func _skip_apart(c: Dictionary, la: String, lb: String, wide: float, x: float, stop: float, dir: float) -> float:
	if la == lb:
		return x
	var span: Array = _apart_span(c, wide)
	if span.is_empty():
		return x
	var p0: float = span[0]
	var p1: float = span[1]
	if x < p0 or x > p1:
		return x                        # (near already: the walk's first look finds it)
	var to := p1 if dir > 0.0 else p0
	var j := minf(floorf(absf(to - x)), floorf(absf(stop - x)))     # (a metre short of the first near metre, or the last whole metre before stop)
	if break_skip:
		return x + dir * (j + 2.0)
	return x + dir * maxf(j - 1.0, 0.0)


## [p0, p1]: between them the out and back tracks are `wide` or more apart, everywhere else nearer (found
## by halving, to a millimetre); [] when the circuit's crossovers overlap or the tracks are never so far apart.
func _apart_span(c: Dictionary, wide: float) -> Array:
	var key := "apart_span_%.3f" % wide
	if c.has(key):
		return c[key]
	var out: Array = []
	var x0: Array = c["c0"]
	var x1: Array = c["c1"]
	var gap := func(x: float) -> float: return absf(offset_at(c, "out", x) - offset_at(c, "back", x))
	if float(x0[1]) <= float(x1[0]) and gap.call(float(x0[1])) >= wide and gap.call(float(x1[0])) >= wide \
			and gap.call(float(x0[0])) < wide and gap.call(float(x1[1])) < wide:
		var lo := float(x0[0])
		var hi := float(x0[1])
		while hi - lo > 0.001:                   # p0: the last of "near" in the c0 crossover
			var m := (lo + hi) / 2.0
			if gap.call(m) < wide:
				lo = m
			else:
				hi = m
		var p0 := lo
		lo = float(x1[0])
		hi = float(x1[1])
		while hi - lo > 0.001:                   # p1: the first of "near" in the c1 one
			var m := (lo + hi) / 2.0
			if gap.call(m) < wide:
				hi = m
			else:
				lo = m
		out = [p0, hi]
	c[key] = out
	return out


func _round_at(c: Dictionary, at: Dictionary) -> float:
	if at["leg"] == "out":
		return float(at["x"]) - float(c["a0"])
	return float(c["a1"]) - float(c["a0"]) + float(c["a1"]) - float(at["x"])


## What fouls the track just ahead of a train's front: [[body, metres ahead of the front,
## the front's point, the run's way, the right of it]], nearest first. Not the trains, not
## the ground and the box: those are static or moved by the clock.
func _ahead(line: String, at: Dictionary, c: Dictionary, dir: float, form: Dictionary) -> Array:
	var car: Dictionary = c["car"]
	var front_x := float(at["x"]) + dir * float(c["h"])
	var look := float(form.get("sweep", 10.0))
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var box := BoxShape3D.new()
	var piece := 5.0
	box.size = Vector3(float(car["width"]) + 0.4, float(car["height"]) - 0.15, piece)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collide_with_areas = false
	var p0 := track_point(line, at["leg"], front_x)
	var p1 := track_point(line, at["leg"], front_x + dir * 1.0)
	var fwd := p1 - p0
	fwd = Vector3.FORWARD if fwd.length() < 0.01 else fwd.normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var seen: Dictionary = {}
	var out: Array = []
	var d := 0.0
	while d < look:
		var mid := front_x + dir * (d + piece / 2.0)
		var a := track_point(line, at["leg"], mid - dir * piece / 2.0)
		var b := track_point(line, at["leg"], mid + dir * piece / 2.0)
		var way := b - a
		if way.length() < 0.01:
			break
		q.transform = Transform3D(Basis.looking_at(way.normalized(), Vector3.UP), (a + b) / 2.0 + Vector3.UP * (0.15 + box.size.y / 2.0))
		# The bed, the rails, the land and the box's walls touch every sweep and filled the
		# answer (32 at most), so a person was never found: what is still is left out, and
		# the question asked again until the answer has room in it.
		var hits: Array = []
		q.exclude = []
		for _try in 8:
			hits = space.intersect_shape(q, 32)
			var still: Array = []
			for hit: Dictionary in hits:
				var o = hit.get("collider")
				if o is StaticBody3D or o is AnimatableBody3D:
					still.append(hit["rid"])
			if hits.size() < 32 or still.is_empty():
				break
			q.exclude = q.exclude + still
		for hit: Dictionary in hits:
			var body = hit.get("collider")
			if body == null or not is_instance_valid(body) or seen.has(body) or body is StaticBody3D or body is AnimatableBody3D:
				continue
			if not (body is RigidBody3D or body is CharacterBody3D):
				continue
			if body.get("aboard") is String and str(body.get("aboard")).begins_with("Train_") and (break_aboard or Aboard.find(get_tree(), str(body.get("aboard"))) != null):
				continue           # (a rider on a train: theirs is the roof's rule. Item 209: only while that car is
				                   # there; a rider left on the rails without it was passed through, unharmed)
			if body.get("in_car") == true:
				continue           # (the car they are in is met instead)
			seen[body] = true
			out.append([body, maxf((body.global_position - p0).dot(fwd), 0.0), p0, fwd, right])
		d += piece
	out.sort_custom(func(x, y): return x[1] < y[1])
	return out


func _is_heavy(body: Node, form: Dictionary) -> bool:
	return body is RigidBody3D and float(body.mass) >= float(form.get("plough_over", 8000.0))


func _is_person(body: Node) -> bool:
	return body.get("peer_id") != null and body is CharacterBody3D or body.is_in_group("npcs")


func _strike(body: Node3D, front: Vector3, fwd: Vector3, right: Vector3, v: float, form: Dictionary, line: String, t: float) -> void:
	var id := body.get_instance_id()
	if t - float(_struck.get(id, -INF)) < 2.0:
		return
	_struck[id] = t
	meet_stats["struck"] += 1
	var aside := signf(right.dot(body.global_position - front))
	if aside == 0.0:
		aside = 1.0
	var away := (fwd * 0.75 + right * aside * 0.55 + Vector3.UP * 0.35).normalized()
	var combat = main.get("combat")
	if _is_person(body):
		if body.has_method("off_train"):
			body.off_train()           # (item 209: a rider stranded on the rails, its car gone, is loose again)
		var killing := v >= float(form.get("kills_at", 8.0))
		var throw := away * minf(v * (1.0 if killing else 0.6), float(form.get("throw_cap", 30.0)))
		var info := {"at": body.global_position + Vector3.UP * 1.0, "dir": fwd, "from": front, "floors": true, "train": line}
		if killing:
			info["blast"] = true
		if body.get("peer_id") != null and body is CharacterBody3D:
			body.shove.rpc_id(int(body.get("peer_id")), throw)
		elif body.has_method("thrown"):
			body.thrown(front, throw, 3.0)
		if combat != null:
			combat.damage(body, float(form.get("kills_harm", 1000.0)) if killing else v * float(form.get("knock_harm", 5.0)), 0, info)
		if body is RigidBody3D and is_instance_valid(body):
			(body as RigidBody3D).linear_velocity = throw          # (dead: thrown all the same)
		meet_stats["killed" if killing else "knocked"] += 1
		return
	if body is RigidBody3D:
		var rb := body as RigidBody3D
		rb.sleeping = false
		rb.linear_velocity = away * minf(v * 1.15 + 2.0, float(form.get("throw_cap", 30.0)))
		rb.angular_velocity = Vector3.UP * aside * 1.5
		if combat != null and rb.has_method("hurt"):
			combat.damage(rb, v * float(form.get("crash_harm", 6.0)), 0, {"at": front, "crash": true, "train": line})
		meet_stats["thrown"] += 1


## Held by something heavy: wait, shove, clear, go.
func _plough(line: String, n: int, c: Dictionary, form: Dictionary, m: Dictionary, t: float) -> bool:
	# What it stopped for is remembered: once the shove has begun, the train stays held until
	# that is put away, so a shoved tank is never let go of, met again and held afresh (the
	# first run: 24 holds of under 28 s each, and the tank never cleared).
	var at := train_at(line, n)
	var dir := float(m["dir"])
	var bodies: Array = m.get("bodies", [])
	var fouls: Array = []           # [body, the right of the run] still in the way
	var right := Vector3.RIGHT
	for f: Array in _ahead(line, at, c, dir, form):
		right = f[4]
		if float(f[1]) <= float(form.get("stop_short", 6.0)) + 2.0 and (_is_heavy(f[0], form) or float(f[1]) <= 1.0):
			fouls.append(f[0])
			if not bodies.has(f[0]):
				bodies.append(f[0])
	m["bodies"] = bodies
	var waited := t - float(m["since"])
	var patience := float(form.get("patience", 8.0))
	if fouls.is_empty() and (waited < patience or break_patience):
		return _go(line, n)          # (driven off before the shove: the train goes)
	if break_patience:
		return false
	var live := bodies.filter(func(b): return is_instance_valid(b))
	if live.is_empty():
		return _go(line, n)
	if waited >= patience + float(form.get("clear_after", 20.0)):
		for b: Node3D in live:
			_clear(b, right, form)
		return _go(line, n)
	if waited >= patience:
		var crawl := float(form.get("crawl", 3.0))
		var p0 := track_point(line, at["leg"], float(at["x"]))
		var p1 := track_point(line, at["leg"], float(at["x"]) + dir)
		var fwd := (p1 - p0).normalized()
		for b: Node3D in live:
			if b is RigidBody3D:
				var rb := b as RigidBody3D
				rb.sleeping = false
				var push: Vector3 = fwd * crawl
				rb.linear_velocity = Vector3(push.x, rb.linear_velocity.y, push.z)
		if not m.has("shoved"):
			m["shoved"] = true
			meet_stats["shoved"] += 1
	return false


## Wrecked and put away, as traffic's stranded cars are; anyone inside put out beside it, hurt.
func _clear(body: Node3D, right: Vector3, form: Dictionary) -> void:
	if not is_instance_valid(body):
		return
	var combat = main.get("combat")
	var seats: Array = []
	if int(body.get("driver_id") if body.get("driver_id") != null else 0) > 0:
		seats.append(int(body.get("driver_id")))
	var riders = body.get("riders")
	if riders is PackedInt32Array:
		for r in riders:
			if r > 0:
				seats.append(r)
	var i := 0
	for peer: int in seats:
		var p: Node = main.players.get_node_or_null(str(peer))
		if p == null:
			continue
		var spot: Vector3 = body.global_position + right * (2.5 + i * 0.8) + Vector3.UP * 0.5
		p.teleport.rpc_id(peer, spot)
		if combat != null:
			combat.damage(p, float(form.get("cleared_harm", 30.0)), 0, {"floors": true})
		i += 1
	if body.has_method("put_out_driver") and int(body.get("driver_id") if body.get("driver_id") != null else 0) == 0:
		body.put_out_driver(0)
	if combat != null and body.has_method("hurt"):
		combat.damage(body, 100000.0, 0, {"crash": true})
	meet_stats["cleared"] += 1
	body.queue_free()


## People (players or not) standing in a platform-side doorway of a train stopped at a station.
func _in_doorways(line: String, at: Dictionary, c: Dictionary) -> Array:
	var car: Dictionary = c["car"]
	var width := float(car["width"])
	var length := float(car["length"])
	var doors := int(car["doors"])
	var side := 1.0 if at["leg"] == "out" else -1.0
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(DOORWAY_DEPTH, float(car["door_height"]) - 0.1, float(car["door_width"]))
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	var out: Array = []
	var seen: Dictionary = {}
	for k in int(c["cars"]):
		var tf := car_transform(line, at, k)
		for i in doors:
			var z := length * (i + 0.5) / doors - length / 2.0
			q.transform = tf * Transform3D(Basis(), Vector3(side * (width / 2.0), float(car["floor"]) + box.size.y / 2.0 + 0.05, z))
			for hit: Dictionary in space.intersect_shape(q, 96):          # (the car's own walls and leaves are in every answer)
				var body = hit.get("collider")
				if body != null and is_instance_valid(body) and not seen.has(body) and _is_person(body):
					seen[body] = true
					out.append([body, tf, side])
	return out


func _door_wait(line: String, n: int, at: Dictionary, c: Dictionary, form: Dictionary, m: Dictionary, t: float) -> bool:
	var who := _in_doorways(line, at, c)
	if who.is_empty():
		return _go(line, n)
	if t - float(m["since"]) < float(form.get("door_hold", 4.0)):
		return false
	var car: Dictionary = c["car"]
	var half := float(car["width"]) / 2.0
	# Clear of the doorway's box (DOORWAY_DEPTH across the wall, _in_doorways) by a person's width and a
	# little: put "in" at 0.7 m from the wall a player (0.35 m round) still stood 0.1 m in it, and held
	# the train again at every station after (P33, Iteration 320).
	var clear := DOORWAY_DEPTH / 2.0 + PERSON_CLEAR
	for w: Array in who:
		var body: Node3D = w[0]
		var tf: Transform3D = w[1]
		var side: float = w[2]
		var local: Vector3 = tf.affine_inverse() * body.global_position
		if absf(local.x) < half:
			local = Vector3(side * (half - clear), float(car["floor"]) + 0.05, local.z)     # in
		else:
			local = Vector3(side * (half + clear), local.y + 0.05, local.z)               # out, onto the platform
		var to: Vector3 = tf * local
		if body.get("peer_id") != null and body is CharacterBody3D:
			body.teleport.rpc_id(int(body.get("peer_id")), to)
		else:
			body.global_position = to
		meet_stats["door_moved"] += 1
	return _go(line, n)


## A rider standing on a car's roof as it comes to a portal: knocked off and hurt, unless
## they are low enough to pass under the box's roof (`clear` less the car's height).
func _roof(line: String, n: int, at: Dictionary, c: Dictionary, form: Dictionary) -> void:
	if main.get("players") == null or absf(float(at["v"])) < 0.3:
		return
	var car: Dictionary = c["car"]
	var prefix := "Train_%s_%d_" % [line, n]
	var dir := signf(float(at["v"]))
	var room := float(form.get("box", {}).get("clear", 4.5)) - float(car["height"])
	for p: Node in main.players.get_children():
		var on := str(p.get("aboard")) if p.get("aboard") != null else ""
		if not on.begins_with(prefix):
			continue
		var feet: Vector3 = p.get("aboard_at")
		if feet.y < float(car["height"]) - 0.3:
			continue
		var k := int(on.get_slice("_", on.get_slice_count("_") - 1))
		var step := float(car["length"]) + float(car["gap"])
		var mid := float(at["x"]) + (k - (int(c["cars"]) - 1) / 2.0) * step
		var here := mid - feet.z              # (a car's -z points along the run on both legs: car_transform)
		var ahead_x := here + dir * maxf(absf(float(at["v"])) * 0.15, 1.0)
		if lines.lie_at(line, here) == "under" or lines.lie_at(line, ahead_x) != "under":
			continue
		var tall := 1.8
		var col = p.get("col")
		if col is CollisionShape3D and (col as CollisionShape3D).shape is CapsuleShape3D:
			tall = ((col as CollisionShape3D).shape as CapsuleShape3D).height
		if tall < room:
			meet_stats["roof_passed"] = int(meet_stats.get("roof_passed", 0)) + 1
			continue
		var id := p.get_instance_id()
		var t := now()
		if t - float(_struck.get(id, -INF)) < 2.0:
			continue
		_struck[id] = t
		var right := (track_point(line, at["leg"], here + 1.0) - track_point(line, at["leg"], here)).normalized().cross(Vector3.UP)
		var along_run := (track_point(line, at["leg"], here + dir) - track_point(line, at["leg"], here)).normalized()
		p.shove.rpc_id(int(p.get("peer_id")), right * 6.0 + Vector3.UP * 2.0 + along_run * absf(float(at["v"])) * 0.5)
		var combat = main.get("combat")
		if combat != null:
			combat.damage(p, float(form.get("roof_harm", 60.0)), 0, {"floors": true, "train": line})
		meet_stats["roof_knocked"] = int(meet_stats.get("roof_knocked", 0)) + 1


# --- the stand-in cars: plain grey boxes ---

func _mat(color: String) -> StandardMaterial3D:
	if not _mats.has(color):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(color)
		_mats[color] = m
	return _mats[color]


## A train within reach and not there yet: one more of its cars is made, or all that are wanting when a player is close.
## True once its last car stands (its people follow: _seat_next). Made whole in one step, three cars and nine people
## stopped the game for 86 to 188 ms on the PC each time a train came within reach (the lag report of 2026-12-31).
func _bring(line: String, n: int, key: String, at: Dictionary, place: Vector3) -> bool:
	var far := _from_players(place)
	var at_once: bool = break_whole or far < NEAR_PLAYER
	if not _coming.has(key):
		_coming[key] = []
	var cars: Array = _coming[key]
	var count := int(circuits[line]["cars"])
	while cars.size() < count and (at_once or _piece_step != Engine.get_physics_frames()):
		_piece_step = Engine.get_physics_frames()
		var t0 := Time.get_ticks_usec()
		cars.append(_make_train_car(line, n, cars.size()))
		_note_piece(key, "car", t0, far)
	_pose(line, at, cars)
	if cars.size() < count:
		return false
	if multiplayer.is_server():
		riders[key] = []
		_to_seat.append_array(_rider_plans(line, n, key, cars))
		if at_once:
			_seat_all(key)
	return true


## Metres from a place to the nearest player this machine makes trains for: on a guest its own player alone (the others' trains
## are theirs to make), on the host every player, since the people it puts aboard are seen by all.
func _from_players(place: Vector3) -> float:
	if not multiplayer.is_server():
		var me: Node3D = main.local_player()
		return me.global_position.distance_to(place) if me != null else INF
	var best := INF
	for p: Node in main.players.get_children():
		if p is Node3D and p.is_inside_tree():
			best = minf(best, (p as Node3D).global_position.distance_to(place))
	return best


func _note_piece(key: String, what: String, t0: int, far: float, shapes := 0) -> void:
	if made_log != null:
		made_log.append([Engine.get_physics_frames(), key, what, Time.get_ticks_usec() - t0, far, shapes])


## Car k of a train, in the tree and not yet posed.
func _make_train_car(line: String, n: int, k: int) -> Node3D:
	var c: Dictionary = circuits[line]
	var count := int(c["cars"])
	# Item 174: car k's -z end faces car k + 1 (car_transform: a car looks along the way, and
	# car k + 1 is ahead of it), its +z end car k - 1. Those ends are open gangways, coupled;
	# the train's two outer ends are shut.
	var body := _make_car(c["car"], k < count - 1 and not break_cars, k > 0 and not break_cars)
	body.name = "Train_%s_%d_%d" % [line, n, k]       # the same on every machine (aboard finds it by name)
	add_child(body)
	# Item 315: a car comes in see-through over the city's STREAM.things_fade seconds, as a block's
	# things do: made whole within its reach (450 m), it was the second pop-in seen from the air.
	var fade := float(main.city.stream.get("things_fade", 0.0)) if main != null and main.city != null and not break_train_fade else 0.0
	if fade > 0.0:
		var fader: Node = FadeIn.new()
		fader.name = "FadeIn"
		fader.secs = fade
		body.add_child(fader)
	return body


## Item 174: where a car's side windows are open, in its own z: [[from, to], ...], between the
## solid wall kept beside each doorway (where an open leaf hides: the door's half width and
## 0.1 m) and at each end (END_PIER), as art/metro_car.py lays its panes. Their sill and head
## over the floor are the car file's "window_sill" and "window_head".
static func window_spans(car: Dictionary) -> Array:
	var length: float = car["length"]
	var doors := int(car["doors"])
	var dw: float = car["door_width"]
	var edges: Array = [-length / 2.0]
	for i in doors:
		var z := length * (i + 0.5) / doors - length / 2.0
		edges.append(z - dw / 2.0)
		edges.append(z + dw / 2.0)
	edges.append(length / 2.0)
	var pocket := dw / 2.0 + 0.1
	var out: Array = []
	for j in range(0, edges.size(), 2):
		var za: float = edges[j]
		var zb: float = edges[j + 1]
		var wa: float = za + (pocket if za > -length / 2.0 + 0.01 else END_PIER)
		var wb: float = zb - (pocket if zb < length / 2.0 - 0.01 else END_PIER)
		if wb - wa > 0.3:
			out.append([wa, wb])
	return out


## The car's solids (the stand-in's boxes too), [[size, centre], ...] in its own space.
## open_neg / open_pos: its -z / +z end is a gangway to the next car: an opening
## "gangway_width" wide and "door_height" high in the end wall, and half the gap's floor, sides
## and roof, reaching 5 cm past the gap's middle so the next car's half overlaps it. Otherwise
## the end wall is whole. The side walls are open at the windows (item 174: a look, a ray and a
## shot go through; a body does not fit through one, its sill "window_sill" over the floor and
## the opening "window_head" less that high), the glass being only drawn.
static func car_pieces(car: Dictionary, open_neg: bool, open_pos: bool) -> Array:
	var length: float = car["length"]
	var width: float = car["width"]
	var height: float = car["height"]
	var fl: float = car["floor"]
	var wall: float = car["wall"]
	var doors := int(car["doors"])
	var dw: float = car["door_width"]
	var dh: float = car["door_height"]
	var gap: float = car["gap"]
	var sill: float = fl + float(car.get("window_sill", 0.85))
	var head: float = fl + float(car.get("window_head", 1.75))
	var gw: float = float(car.get("gangway_width", 1.1))
	var tall := height - fl
	var mid_y := (height + fl) / 2.0
	var pieces: Array = []
	pieces.append([Vector3(width, 0.2, length), Vector3(0, fl - 0.1, 0)])                       # the floor
	pieces.append([Vector3(width * 0.8, fl - 0.5, length - 2.0), Vector3(0, (fl - 0.2) / 2.0 + 0.2, 0)])   # the frame under it
	pieces.append([Vector3(width, wall, length), Vector3(0, height - wall / 2.0, 0)])           # the roof
	for e in [-1.0, 1.0]:
		var z: float = e * (length - wall) / 2.0
		if not (open_neg if e < 0.0 else open_pos):
			pieces.append([Vector3(width, tall, wall), Vector3(0, mid_y, z)])
			continue
		var side_w := (width - gw) / 2.0
		for sx in [-1.0, 1.0]:
			pieces.append([Vector3(side_w, tall, wall), Vector3(sx * (gw + side_w) / 2.0, mid_y, z)])
		pieces.append([Vector3(gw, height - fl - dh, wall), Vector3(0, fl + dh + (height - fl - dh) / 2.0, z)])   # over the gangway
		var reach := gap / 2.0 + 0.05
		var zc: float = e * (length + reach) / 2.0
		pieces.append([Vector3(gw + 0.4, 0.2, reach), Vector3(0, fl - 0.1, zc)])                  # the gangway's floor
		for sx in [-1.0, 1.0]:
			pieces.append([Vector3(0.1, dh, reach), Vector3(sx * (gw / 2.0 + 0.05), fl + dh / 2.0, zc)])   # its bellows
		pieces.append([Vector3(gw + 0.2, 0.1, reach), Vector3(0, fl + dh + 0.05, zc)])            # and roof
	var windows := window_spans(car) if not bool(car.get("_solid", false)) else []      # (_solid: the cars before item 174, the made fault)
	for side in [-1.0, 1.0]:
		var x: float = side * (width - wall) / 2.0
		var runs: Array = []          # the wall between the doorways, [from, to]
		var from := -length / 2.0
		for i in doors:
			var z := length * (i + 0.5) / doors - length / 2.0
			runs.append([from, z - dw / 2.0])
			pieces.append([Vector3(wall, height - fl - dh, dw), Vector3(x, fl + dh + (height - fl - dh) / 2.0, z)])     # over the doorway
			from = z + dw / 2.0
		runs.append([from, length / 2.0])
		for r: Array in runs:
			var za: float = r[0]
			var zb: float = r[1]
			_wall_box(pieces, x, za, zb, fl, sill, wall)                 # under the windows
			_wall_box(pieces, x, za, zb, head, height, wall)             # over them
			var at := za
			for w: Array in windows:
				if w[0] >= za - 0.001 and w[1] <= zb + 0.001:
					_wall_box(pieces, x, at, w[0], sill, head, wall)
					at = w[1]
			_wall_box(pieces, x, at, zb, sill, head, wall)
	return pieces


static func _wall_box(pieces: Array, x: float, za: float, zb: float, y0: float, y1: float, wall: float) -> void:
	if zb - za > 0.001 and y1 - y0 > 0.001:
		pieces.append([Vector3(wall, y1 - y0, zb - za), Vector3(x, (y0 + y1) / 2.0, (za + zb) / 2.0)])


## Where a body may stand in a car (core/aboard.gd's "inside"): wall to wall, floor to roof, and
## at an open end on through half the gangway, so a body crossing to the next car is inside one
## of the two all the way (item 174).
static func car_inside(car: Dictionary, open_neg: bool, open_pos: bool) -> AABB:
	var length: float = car["length"]
	var width: float = car["width"]
	var wall: float = car["wall"]
	var fl: float = car["floor"]
	var half_gap: float = float(car["gap"]) / 2.0
	var z0 := -length / 2.0 + (-half_gap if open_neg else wall)
	var z1 := length / 2.0 + (half_gap if open_pos else -wall)
	return AABB(Vector3(-width / 2.0 + wall, fl, z0), Vector3(width - 2.0 * wall, float(car["height"]) - fl - wall, z1 - z0))


func _make_car(car: Dictionary, open_neg := false, open_pos := false) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false        # (moved in this step, before the players: their floor's move is known when they move)
	var width: float = car["width"]
	var length: float = car["length"]
	var fl: float = car["floor"]
	var wall: float = car["wall"]
	var doors := int(car["doors"])
	var dw: float = car["door_width"]
	var dh: float = car["door_height"]
	# The car's mesh and box shapes are the same for every car of a kind with the same ends: made
	# once and shared (item 160: made afresh for each car, a train of three was a frame of about 45 ms).
	var key := "%d/%s/%s/%s" % [car.hash(), open_neg, open_pos, break_cars]
	var made: Dictionary = _car_parts.get(key, {})
	if made.is_empty():
		var boxes: Array = []
		var plan := car.duplicate()
		plan["_solid"] = break_cars
		for p: Array in car_pieces(plan, open_neg, open_pos):
			var b := BoxShape3D.new()
			b.size = p[0]
			boxes.append([b, p[1]])
		made = {"mesh": null, "boxes": boxes}
		_car_parts[key] = made
	for bp: Array in made["boxes"]:
		var shape := CollisionShape3D.new()
		shape.shape = bp[0]
		shape.position = bp[1]
		body.add_child(shape)
	# Its look: the model the car file names (art/metro_car.py), its glass see-through; else the
	# stand-in boxes (a modder's car with no model: open windows, no glass).
	var model := _car_model(car, open_neg, open_pos) if not break_cars else null
	if model != null:
		body.add_child(model)
		RideLights.dress(body, model, car, lines)      # its lamps lit, and on the under-land layer in the tunnel (the PC's P84)
	else:
		# Reading back a BoxMesh per solid stalls the first train. Only a
		# missing model needs this stand-in, shared by cars with the same ends.
		if made["mesh"] == null:
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var box := BoxMesh.new()
			for bp: Array in made["boxes"]:
				box.size = bp[0].size
				st.append_from(box, 0, Transform3D(Basis(), bp[1]))
			made["mesh"] = st.commit()
		var mesh := MeshInstance3D.new()
		mesh.mesh = made["mesh"]
		mesh.material_override = _mat(str(car["color"]))
		body.add_child(mesh)
	# The door leaves, two to a doorway each side; each a solid that moves with its part of the
	# model (or a stand-in box) hung on it.
	var parts: Dictionary = {}          # "door/side/sign" -> the model's leaf part
	if model != null:
		for rec in car.get("model_leaves", []):
			if rec is Dictionary:
				var part := model.find_child(str(rec.get("part", "")), true, false) as Node3D
				if part != null:
					parts["%d/%d/%d" % [int(rec["door"]), int(rec["side"]), int(rec["sign"])]] = part
	var leaves: Array = []
	var leaf_mesh := BoxMesh.new()
	leaf_mesh.size = Vector3(wall * 0.8, dh, dw / 2.0)
	var leaf_shape := BoxShape3D.new()
	leaf_shape.size = leaf_mesh.size
	for side in [-1.0, 1.0]:
		for i in doors:
			var z := length * (i + 0.5) / doors - length / 2.0
			for sgn in [-1.0, 1.0]:
				var leaf := CollisionShape3D.new()
				leaf.shape = leaf_shape
				var z0: float = z + sgn * dw / 4.0
				leaf.position = Vector3(side * (width - wall) / 2.0, fl + dh / 2.0, z0)
				leaf.set_meta("side", side)
				leaf.set_meta("sign", sgn)
				leaf.set_meta("z0", z0)
				var part: Node3D = parts.get("%d/%d/%d" % [i, int(side), int(sgn)])
				if part != null:
					part.get_parent().remove_child(part)
					leaf.add_child(part)
					part.transform = Transform3D.IDENTITY        # (its origin is the shut leaf's middle, as this solid's)
				elif model == null:
					var lm := MeshInstance3D.new()
					lm.mesh = leaf_mesh
					lm.material_override = _mat(str(car["door_color"]))
					leaf.add_child(lm)
				body.add_child(leaf)
				leaves.append(leaf)
	body.set_meta("leaves", leaves)
	body.set_meta("inside", car_inside(car, open_neg, open_pos))
	body.set_meta("seats", car_seats(car))             # (item 205: its benches' seats, core/seats.gd's t:<car>:<i>)
	body.set_meta("open_ends", [open_neg, open_pos])
	body.add_to_group("walkable")
	# Item 174: the physics engine (Jolt) puts a body where it is set only in the physics step
	# after, so every collision in the frame meets the car a step behind its new place (0.5 m at
	# 30 m/s, measured: tools/train_walk.gd). core/aboard.gd carries its riders after their own
	# move, not before, for a thing marked so (a body walking into a fast train's trailing end
	# went 0.15 m out through it, and stopped 0.5 m short of its leading end).
	if not break_cars:
		body.set_meta("posed_ahead", true)
	return body


## A car's model, from the mod its file came from, with the game's materials and its glass
## see-through ("glass_color", alpha under 1); at each end the shut gangway door or the open
## gangway shown (parts gangway_door_<a|b> and gangway_<a|b>, a the -z end). null when the car
## names no model or its file is not there.
func _car_model(car: Dictionary, open_neg: bool, open_pos: bool) -> Node3D:
	var rel := str(car.get("model", ""))
	if rel == "":
		return null
	var path := Mods.dir_of(str(car.get("_mod", "base"))).path_join(rel)
	if not FileAccess.file_exists(path):
		return null
	var model: Node3D = Mods.model(path)
	if model == null:
		return null
	var glass := Color.from_string(str(car.get("glass_color", "#86a9bb40")), Color(0.53, 0.66, 0.73, 0.25))
	Look.convert(model, {"glass": glass}, true)
	for end: Array in [["a", open_neg], ["b", open_pos]]:
		var door := model.find_child("gangway_door_" + str(end[0]), true, false) as Node3D
		var way := model.find_child("gangway_" + str(end[0]), true, false) as Node3D
		if door != null:
			door.visible = not bool(end[1])
		if way != null:
			way.visible = bool(end[1])
	return model


# --- L8: people aboard, and the police for a wanted rider (the host's) ---
#
# The people: `aboard` in the line's kind file, {each_car, kind}. Each car of a train that is
# made (near the host's player) gets `each_car` people of `kind` standing in it, between its
# doorways (never in one: they would hold the doors), each the same person every time that car
# is made (their number comes from the line, the train, the car and their place in it). They
# are kept in the car's space by core/npc.gd ("aboard"), and put away when the car is.
#
# The police: `police` in the kind file, {level, officers, kind, chase, set_on}. While a player
# stands in a train's car with a wanted level of `level` or more, the host stands `officers`
# officers of `kind` on the platform of the next station that train stops at, one beside each
# car's doors; they are set on the rider (core/npc.gd's go_after, for `chase` seconds) once the
# rider is within `set_on` metres. In this version they are put on the platform as if they
# had come down its stair: nobody is seen walking down it.

## The people of a train just made, as _to_seat holds them: who they are and where they go, nobody made yet.
func _rider_plans(line: String, n: int, key: String, bodies: Array) -> Array:
	var form: Dictionary = lines.list[line]["form"]
	var ab: Dictionary = form.get("aboard", {}) if form.get("aboard") is Dictionary else {}
	var each := int(ab.get("each_car", 0))
	var kind := str(ab.get("kind", "base:pedestrian"))
	var staff: Node = main.get("staff_line")
	if staff != null:      # (item 355: a staff line's riders are its company's people in uniform, at shift times: core/staff_line.gd)
		var rk: Array = staff.rider_kind(form, staff.hour())
		kind = str(rk[0])
		each = int(rk[1])
	var out: Array = []
	if each <= 0 or not Mods.defs.has(kind):
		return out
	var car: Dictionary = circuits[line]["car"]
	var half := float(Mods.defs[kind].get("height", 1.7)) * 0.5     # (item 210: their feet on the floor, as core/npc.gd poses them)
	for k in bodies.size():
		var body: Node3D = bodies[k]
		var floor_y := Aboard.inside_of(body).position.y
		# Item 205: they sit first, a seat each (never two in one), and stand only when the seats are full.
		var seats: Array = body.get_meta("seats", []) if not break_seated else []
		var sat := rider_seats(seats.size(), each, k, n)
		for i in sat.size():
			var who_s := 700_000_000 + absi(hash("%s/%d/%d/%d" % [line, n, k, i])) % 100_000_000
			out.append([key, body, {"id": kind, "xform": Transform3D(Basis(), Vector3(0, floor_y + 0.95, 0)),      # (in the car's space until they are made)
				"path": [], "pick": who_s, "aboard": String(body.name), "aboard_at": Vector3(0, floor_y, 0), "aboard_yaw": 0.0, "transient": not break_stash},
				"t:%s:%d" % [body.name, int(sat[i])]])
		var here := rider_spots(car, each - sat.size(), k, break_stands)    # (item 204: a spot each; a full car takes no more)
		for i0 in here.size():
			var i: int = i0 + sat.size()
			var x: float = here[i0].x
			var at := Vector3(x, floor_y, here[i0].y)
			var yaw := PI * 0.5 if x < 0.0 else -PI * 0.5        # (facing across the car, as people stand)
			var who := 700_000_000 + absi(hash("%s/%d/%d/%d" % [line, n, k, i])) % 100_000_000
			out.append([key, body, {"id": kind, "xform": Transform3D(Basis(Vector3.UP, yaw), at + Vector3.UP * half),
				"path": [], "pick": who, "aboard": String(body.name), "aboard_at": at, "aboard_yaw": yaw, "transient": not break_stash}, ""])
	return out


## A train's people made at once (tools/metro_riders.gd looks at every line's).
func _make_riders(line: String, n: int, bodies: Array) -> Array:
	var key := "%s/%d" % [line, n]
	riders[key] = []
	for s: Array in _rider_plans(line, n, key, bodies):
		_seat(s)
	return riders[key]


## Host, each step: the next of the people still to be put aboard, unless this step has made something already. A player
## close to their car by now: everybody of that train at once.
func _seat_next() -> void:
	if _to_seat.is_empty() or _piece_step == Engine.get_physics_frames():
		return
	var next: Array = _to_seat[0]
	if is_instance_valid(next[1]) and _from_players((next[1] as Node3D).global_position) < NEAR_PLAYER:
		_seat_all(next[0])
	else:
		_to_seat.remove_at(0)
		_seat(next)


func _seat_all(key: String) -> void:
	var now_due := _to_seat.filter(func(s: Array) -> bool: return s[0] == key)
	_to_seat = _to_seat.filter(func(s: Array) -> bool: return s[0] != key)
	for s: Array in now_due:
		_seat(s)


func _seat(s: Array) -> void:
	if not is_instance_valid(s[1]) or not riders.has(s[0]):
		return
	_piece_step = Engine.get_physics_frames()
	var t0 := Time.get_ticks_usec()
	var shapes := int(Bodies.told["made"])
	var body: Node3D = s[1]
	var data: Dictionary = s[2]
	var far := _from_players(body.global_position)
	data["xform"] = body.global_transform * (data["xform"] as Transform3D)
	data["body_later"] = far >= NEAR_PLAYER and not break_whole      # (too far off to be seen without one: their shape is worked out on another thread, core/bodies.gd)
	# Put down in their seat, not in the aisle and then moved: a guest who has the car already would see them cross it.
	var stands_at: Vector3 = data["aboard_at"]
	var seat_at = main.seats.place(str(s[3])) if str(s[3]) != "" and main.seats != null else null
	if seat_at != null:
		var local: Transform3D = body.global_transform.affine_inverse() * (seat_at as Transform3D)
		data["aboard_at"] = Vector3(local.origin.x, stands_at.y, local.origin.z)
		data["aboard_yaw"] = atan2(-local.basis.z.x, -local.basis.z.z)
		data["aboard_seat_y"] = local.origin.y - float(main.seats.conf()["drop"]) - stands_at.y
	var npc: Node3D = main.spawn_entity(data)
	if npc != null:
		if str(s[3]) != "" and not npc.sit_aboard(str(s[3])) and seat_at != null:
			npc.sitting = false            # (somebody took the seat: they stand)
			npc.aboard_at = stands_at
		(riders[s[0]] as Array).append(npc)
	_note_piece(s[0], "rider", t0, far, int(Bodies.told["made"]) - shapes)


## Item 208 (walaby, playing: "pedestrians are spawning in groups in the middle of the train
## track"): a car's riders, and the officers stood on a platform, are made "transient", so a block
## put to sleep (core/city.gd, _stash) drops them instead of keeping them to bring back when it
## wakes. Before, it brought them back standing where their car had been, on the rails, their car
## long gone. This catches anyone else that ends up there: a person who names a train's car
## (`aboard`) that is not there, and is not a rider of a train made now, is taken away (host).
## Item 209's strike (a train hits a rider whose car is gone) stays as the last guard.
func _clear_stranded() -> void:
	if break_stash or keep_stranded:
		return
	var held := {}
	for key in riders:
		for r in riders[key]:
			held[r] = true
	for npc in get_tree().get_nodes_in_group("npcs"):
		if held.has(npc) or not is_instance_valid(npc) or npc.is_queued_for_deletion():
			continue
		var on := str(npc.get("aboard")) if npc.get("aboard") != null else ""
		if on.begins_with("Train_") and Aboard.find(get_tree(), on) == null:
			stranded_cleared += 1
			npc.queue_free()


## Item 205: the seats on a car's benches, as core/seats.gd reads a thing's seats: [{pos: [x, y, z]
## (the seat top's middle in the car's space), yaw (the way it looks, radians about up from -z)}],
## from the car file's `seats` (benches along z, one each side of the aisle). [] with none.
static func car_seats(car: Dictionary) -> Array:
	var out: Array = []
	var sc = car.get("seats")
	if not sc is Dictionary:
		return out
	var x := float(sc.get("x", 1.1))
	var y := float(car["floor"]) + float(sc.get("height", 0.48))
	var w := maxf(float(sc.get("width", 0.575)), 0.3)
	for b in sc.get("benches", []):
		var za := float(b[0])
		var zb := float(b[1])
		var n := int(floor((zb - za) / w + 0.001))
		var pad := ((zb - za) - n * w) / 2.0
		for j in n:
			var z := za + pad + w * (j + 0.5)
			for side in [1.0, -1.0]:
				out.append({"pos": [side * x, y, z], "yaw": PI * 0.5 if side > 0.0 else -PI * 0.5})
	return out


## Item 205: which of a car's `count` seats its `each` riders take (car k of train n): a spread over
## the car, never one seat twice. The rest of the riders stand (rider_spots).
static func rider_seats(count: int, each: int, k: int, n: int) -> Array:
	var out: Array = []
	if count <= 0:
		return out
	var stride := 7
	while count % stride == 0:
		stride += 2
	var start := (k * 5 + n * 3) % count
	for i in mini(each, count):
		out.append((start + i * stride) % count)
	return out


## Item 204: where people stand in a car of this kind, [Vector2(x, z)] in the car's space, each
## at least a body's width (0.7 m) from every other: the car file's `stands` ([[x, z], ...]), or
## when it has none, four in each door bay (item 210: before, two a gap between the doorways, in
## front of the benches and under their grab rails).
static func stand_spots(car: Dictionary) -> Array:
	var out: Array = []
	if break_spots:
		return [Vector2(0.8, -8.0), Vector2(-0.8, 3.25), Vector2(0.8, -3.25), Vector2(-0.8, 8.0), Vector2(-0.8, -8.0), Vector2(0.8, 3.25), Vector2(-0.8, -3.25), Vector2(0.8, 8.0)]
	if car.get("stands") is Array:
		for s in car["stands"]:
			out.append(Vector2(float(s[0]), float(s[1])))
		return out
	# Item 210: in the door bays, a corner each, away from the doorway and off the benches either
	# side (a seated rider's knees), each bay in turn so a car's first few are spread out.
	var length := float(car["length"])
	var doors := maxi(int(car["doors"]), 1)
	for corner in [Vector2(0.45, -0.5), Vector2(-0.45, 0.5), Vector2(0.45, 0.5), Vector2(-0.45, -0.5)]:
		for i in doors:
			out.append(Vector2(corner.x, length * (i + 0.5) / doors - length / 2.0 + corner.y))
	return out


## The spots of the `each` people standing in car `k`: a different start in the list for each car
## (so the cars do not all look alike), never one spot twice, and never more people than spots.
## `old` (made fault, --lines-break=stands) is the formula before item 204, which put two in one.
static func rider_spots(car: Dictionary, each: int, k: int, old := false) -> Array:
	var spots := stand_spots(car)
	var out: Array = []
	if spots.is_empty():
		return out
	if old:
		var length := float(car["length"])
		var doors := maxi(int(car["doors"]), 1)
		var zs: Array = []
		for i in doors + 1:
			zs.append(clampf(length * i / doors - length / 2.0, -length / 2.0 + 1.2, length / 2.0 - 1.2))
		for i in each:
			out.append(Vector2(0.55 if (i + k) % 2 == 0 else -0.55, zs[(i * 2 + k) % zs.size()] + (0.6 if i >= zs.size() else 0.0)))
		return out
	for i in mini(each, spots.size()):
		out.append(spots[(i + k * 3) % spots.size()])
	return out


## Train `n` of a line's next stop at a station, past any it stands at: {station, leg, x
## (metres along), in (seconds to its arrival)}, or {} when it has none.
func next_stop(line: String, n: int) -> Dictionary:
	var c: Dictionary = circuits[line]
	var segs: Array = c["segs"]
	var lh := _late_of(line, n)
	var t := now()
	if float(lh[1]) >= 0.0:
		t = minf(t, float(lh[1]))
	var tm := fposmod(t - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
	var i := int(train_at(line, n)["seg"])
	var left := float(segs[i]["t"]) + float(segs[i]["dur"]) - tm
	for step in segs.size():
		var s: Dictionary = segs[(i + 1 + step) % segs.size()]
		if s["kind"] == "dwell" and s["station"] != "":
			return {"station": s["station"], "leg": s["leg"], "x": float(s["x0"]), "in": maxf(left, 0.0)}
		left += float(s["dur"])
	return {}


## Where officer `k` of a stop stands: on the platform beside car k's doors when the train
## stands there, at the platform's floor (the station's hall, `city.under_at`), facing the track.
func platform_spot(line: String, stop: Dictionary, k: int) -> Transform3D:
	var c: Dictionary = circuits[line]
	var car: Dictionary = c["car"]
	var side := 1.0 if stop["leg"] == "out" else -1.0
	var tf := car_transform(line, {"x": stop["x"], "leg": stop["leg"]}, k)
	var p: Vector3 = tf * Vector3(side * (float(car["width"]) / 2.0 + 1.6), 0.0, 0.0)
	var on_mark = null if break_platform or not stop.has("station") else _on_platform(str(stop["station"]), p)
	if on_mark != null:
		p = on_mark
	else:
		var u: Dictionary = main.city.under_at(p + Vector3.UP * (float(car["floor"]) + 0.2)) if main.city != null else {}
		p.y = float(u["floor"]) if not u.is_empty() else p.y + float(car["floor"])
	var face: Vector3 = tf.origin - p
	face.y = 0.0
	return Transform3D(Basis.looking_at(face.normalized() if face.length() > 0.01 else Vector3.FORWARD, Vector3.UP), p)


## Item 225: the point on station `station`'s platform (its markers, core/blocks/platform.gd: the
## edge, the top, +x onto it) by `p`, 0.9 m in from its edge, or null with no platform within a few
## metres. A scene's platform is not where the stand-in's numbers say (under_at): on South Ditch the
## officers were stood on the track bed beside the train, a metre under its floor, and could not get in.
func _on_platform(station: String, p: Vector3) -> Variant:
	if lines == null:
		return null
	var best = null
	var best_d := 4.0
	for made: Dictionary in lines.stations:
		if str(made["name"]) != station:
			continue
		for m: Dictionary in made["markers"]["platform"]:
			var mw: Transform3D = (made["xf"] as Transform3D) * (m["at"] as Transform3D)
			var size: Vector2 = m["size"]
			var q := mw.affine_inverse() * p
			var half := size.x * 0.5
			var off := Vector2(maxf(0.0, absf(q.z) - half), maxf(0.0, -q.x - 3.0) + maxf(0.0, q.x - size.y))
			if off.length() < best_d:
				best_d = off.length()
				best = mw * Vector3(minf(0.9, size.y * 0.5), 0.0, clampf(q.z, -half + 0.5, half - 0.5))
	return best


func _police_step() -> void:
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops == null or main.get("players") == null:
		return
	var t := now()
	for o in stood_down.duplicate():
		if not is_instance_valid(o) or o.dead:
			stood_down.erase(o)
		elif o.freeze and str(o.get("aboard")) == "":
			_unfreeze_if_floor(o)
	for p: Node in main.players.get_children():
		var peer := str(p.name).to_int()
		var car_name := str(p.get("aboard"))
		var on: Dictionary = sent.get(peer, {})
		# Item 317 (walaby, playing: "I am no longer wanted, but there is one single officer following me
		# on the train car by foot"): the officers sent for a rider are the trains', not a police unit's,
		# so the police script never called them off; set on the rider for `chase` seconds, relentless,
		# they kept after them, and were set on them again whenever they came near. Called off at once.
		if not on.is_empty() and not break_standdown and int(cops.level_of(peer)) < 1:
			for o in on["officers"] + on.get("earlier", []):
				if is_instance_valid(o) and not o.dead:
					o.calm()
					stood_down.append(o)
					police_stats["stood_down"] += 1
			sent.erase(peer)
			on = {}
		if not on.is_empty():
			var pc0 := _police_conf(str(on["line"]))
			for o in on["officers"]:
				if not is_instance_valid(o):
					continue
				if o.freeze:                     # (stood frozen until the platform under them is built)
					_unfreeze_if_floor(o)
				elif not o.dead and float(o.angry) <= 0.0 and _rider_free(p, on) and (o as Node3D).global_position.distance_to((p as Node3D).global_position) < float(pc0.get("set_on", 12.0)):
					# (item 225: guns as the police's own officers use them: below its shoot_level they only
					# arrest; with their guns out they stood on the platform shooting through the car's window)
					o.hold_fire = int(cops.level_of(peer)) < int(cops.response.get("shoot_level", 2)) if not break_doorway else false
					o.go_after(peer, float(pc0.get("chase", 60.0)))
					police_stats["set_on"] += 1
		if not car_name.begins_with("Train_"):
			continue
		var bits := car_name.trim_prefix("Train_").rsplit("_", true, 2)
		if bits.size() < 3 or not circuits.has(bits[0]):
			continue
		var line: String = bits[0]
		var n := int(bits[1])
		var pc := _police_conf(line)
		if pc.is_empty() or int(cops.level_of(peer)) < int(pc.get("level", 1)):
			continue
		# Item 225: while the train stands at the station its officers wait at, they are kept: next_stop
		# looks past a stop the train stands at, so the record was put over with the next station's the
		# moment the train came in, and the officers waiting there were never set on the rider.
		if not break_meet and not on.is_empty() and str(on["line"]) == line and int(on["n"]) == n:
			var here := train_at(line, n)
			if str(here["station"]) == str(on["station"]) and str(here["leg"]) == str(on["leg"]):
				continue
		var stop := next_stop(line, n)
		if stop.is_empty() or (str(on.get("station", "")) == stop["station"] and str(on.get("leg", "")) == stop["leg"] and int(on.get("n", -1)) == n):
			continue
		var rec := {"line": line, "n": n, "station": stop["station"], "leg": stop["leg"], "x": stop["x"], "officers": [], "at": t, "arrive": t + float(stop["in"]), "placed": -1.0}
		# (item 317: those sent before, the officer who got in at the last station among them, stay on the
		# record to be called off: put over with the next station's, he was nobody's and chased on)
		rec["earlier"] = (on.get("earlier", []) + on.get("officers", [])).filter(func(o): return is_instance_valid(o) and not o.dead)
		sent[peer] = rec
		police_stats["sent"] += 1
		if break_police:
			continue
		var kind := str(pc.get("kind", "base:officer"))
		for k in mini(int(pc.get("officers", 3)), int(circuits[line]["cars"])):
			var xf := platform_spot(line, stop, k)
			var o: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(xf.basis, xf.origin + Vector3.UP * 0.95), "path": [xf.origin, xf.origin], "transient": not break_stash})
			if o == null:
				continue
			o.set("freeze", true)
			rec["officers"].append(o)
			police_stats["officers"] += 1
		rec["placed"] = t
		print("TRAINS: rider %d wanted aboard %s: %d officers on %s's platform (%s), the train there in %.1f s" % [peer, car_name, rec["officers"].size(), stop["station"], stop["leg"], float(stop["in"])])


## Officers are set on a rider only once the rider can be reached: off the train, or in it
## while it stands at the officers' station with its doors open (not as it runs in past them).
func _rider_free(p: Node, on: Dictionary) -> bool:
	if not str(p.get("aboard")).begins_with("Train_"):
		return true
	var a := train_at(str(on["line"]), int(on["n"]))
	return a["station"] == on["station"] and a["leg"] == on["leg"] and float(a["door"]) > 0.5


func _police_conf(line: String) -> Dictionary:
	var form: Dictionary = lines.list[line]["form"]
	return form.get("police", {}) if form.get("police") is Dictionary else {}


func _unfreeze_if_floor(o: Node3D) -> void:
	var q := PhysicsRayQueryParameters3D.create(o.global_position, o.global_position + Vector3.DOWN * 1.2)     # (to just under their feet: not the track bed a metre below the platform)
	q.exclude = [(o as CollisionObject3D).get_rid()]
	if not get_viewport().world_3d.direct_space_state.intersect_ray(q).is_empty():
		o.set("freeze", false)


## Item 225 (a playtester: the officers who followed them aboard "glitching through the floor" once
## shot): anyone loose standing or lying in one of a train's cars (`bodies`) is taken into that car's
## space (core/npc.gd's board), as its riders are, while the train moves; a dead or limp one at once,
## moving or not. Until then an officer who ran aboard was a free body in a car the script moves, and
## a shot one fell through its floor as it pulled away. A frozen one (seated in the street, held) is
## left alone. Host, each physics step, one shape query a car.
func _board_loose(bodies: Array, moving: bool) -> void:
	var space := get_viewport().world_3d.direct_space_state
	for body in bodies:
		if not is_instance_valid(body) or not body is CollisionObject3D:
			continue
		var box := Aboard.inside_of(body)
		if box.size == Vector3.ZERO:
			continue
		_board_shape.size = box.size + Vector3(0.0, 0.6, 0.0)       # (and a little under the floor: one sinking through it is caught)
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = _board_shape
		q.transform = body.global_transform * Transform3D(Basis(), box.get_center() + Vector3.DOWN * 0.3)
		q.exclude = [(body as CollisionObject3D).get_rid()]
		for h in space.intersect_shape(q, 24):
			var o = h["collider"]
			if not o is Node or not (o as Node).is_in_group("npcs") or o.is_queued_for_deletion() or str(o.get("aboard")) != "":
				continue
			if o.freeze or int(o.get("holder")) != 0 or not o.has_method("board"):
				continue
			if (moving or o.dead or o.limp) and o.board(body):
				boarded += 1


## Item 225 (a playtester: the officers "don't seem to know how to use the stairs"): the next point
## for someone at `from` to make for on the way to `to` when one of them is in a station's hall (on
## its platform or floor, or on its stair) and the other is not on the same one of those: by the
## stair, its bottom from the platform, its top from the street. null when no stair stands between
## them (go straight). Host; core/npc.gd asks it while after someone.
func stair_way(from: Vector3, to: Vector3) -> Variant:
	if lines == null or break_stairs:
		return null
	for h: Dictionary in lines.halls:
		var sr0: Dictionary = h["stair"]
		if sr0.is_empty():
			continue
		# Item 235: a hall may have two stairs (a twin, turned half round, from the other platform). Take the
		# one `from` is on, else the one nearest the two ends of the way (by its foot from below, its top from above).
		var best = null
		var best_cost := INF
		for sr: Dictionary in h.get("stairs", [sr0]):
			var flip := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) if sr.get("turn", false) else Transform3D()
			var inv: Transform3D = flip * (h["inv"] as Transform3D)
			var a := inv * from
			var b := inv * to
			var tk: Dictionary = h.get("ticket", {})
			var la := _level_in(h, sr, a)
			var lb := _level_in(h, sr, b)
			if not tk.is_empty():          # item 409: with a ticket hall (item 352) the stair's foot opens into it, not onto the platform
				la = "ticket" if la == "below" and _in_ticket(tk, a) else la
				lb = "ticket" if lb == "below" and _in_ticket(tk, b) else lb
			if la == lb or (la == "out" and lb == "out"):
				continue
			var xf: Transform3D = (h["xf"] as Transform3D) * flip
			var mx := (float(sr["x0"]) + float(sr["x1"])) * 0.5
			var y0 := float(sr["y0"])
			var top := float(sr["top"])
			var z0 := float(sr["z0"])
			var z1 := float(sr["z1"])
			var slope := float(sr["slope"])
			var foot := Vector3(mx, y0, z0)
			var head := Vector3(mx, top, z1)
			var low := la == "below" or la == "ticket"
			var cost := 0.0 if la == "stair" else (a.distance_to(foot) + b.distance_to(head) if low else a.distance_to(head) + b.distance_to(foot))
			if cost >= best_cost:
				continue
			best_cost = cost
			if not tk.is_empty() and la != "out" and not (la == "stair" and lb == "out"):
				best = xf * _ticket_way(tk, sr, a, la, lb)
			elif la == "below":                     # up: onto the stair's foot first
				if absf(a.x - mx) > 0.6 or a.z < z0 - 2.5 or a.z > z0:
					best = xf * Vector3(mx, y0, z0 - 1.5)
				else:
					best = xf * Vector3(mx, y0 + slope * 1.0, z0 + 1.0)
			elif la == "stair":
				best = xf * (Vector3(mx, y0, z0 - 1.5) if lb == "below" else Vector3(mx, top, z1 + 3.0))
			else:
				# on the street, for someone down there: to the stair's top, square on to it, then down it
				var lined: bool = a.x >= float(sr["x0"]) - 0.3 and a.x <= float(sr["x1"]) + 0.3 and a.z >= z1 - 0.5 and a.z <= z1 + 6.0
				best = xf * (Vector3(mx, top - slope * 1.5, z1 - 1.5) if lined else Vector3(mx, top, z1 + 3.0))
		if best != null:
			return best
	return null


## Item 409: inside the ticket hall's box (item 352's `ticket` metadata, the right stair's space), at its floor.
func _in_ticket(tk: Dictionary, q: Vector3) -> bool:
	return q.x >= float(tk["x0"]) - 0.15 and q.x <= float(tk["x1"]) and q.z >= float(tk["z0"]) and q.z <= float(tk["z1"]) and q.y < 4.5


## Item 409 (`metropolice` red since Windows 200 put the ticket halls between the stair and the platform): the
## next point, in the stair's space, by the way tools/station.gd walks: the stair's foot, its door into the
## ticket hall, across it, the middle fare gate lined up square, the platform. `la` is where `a` is ("stair",
## "ticket" or "below", the platform side), `lb` where the one sought is.
func _ticket_way(tk: Dictionary, sr: Dictionary, a: Vector3, la: String, lb: String) -> Vector3:
	var y0 := float(sr["y0"])
	var mx := (float(sr["x0"]) + float(sr["x1"])) * 0.5
	var dz := (float(tk["door"][0]) + float(tk["door"][1])) * 0.5
	var gz := (float(tk["gates"][0]) + float(tk["gates"][1])) * 0.5
	var tx := float(tk["x0"]) + 2.0           # just inside the door
	var hx := float(tk["x0"]) + 4.0           # out in the hall, square on to the gates
	var stair_at := Vector3(mx, y0 + (dz - float(sr["z0"])) * float(sr["slope"]), dz)
	match la:
		"stair":                                 # down: to the foot by the door, then through it
			return stair_at if a.z > dz + 0.5 else Vector3(tx, y0, dz)
		"ticket":
			if lb == "below":                    # to the gates, lined up with the middle one, then through
				return Vector3(float(tk["x0"]) - 5.5, y0, gz) if absf(a.z - gz) < 0.45 and a.x <= hx + 0.5 else Vector3(hx, y0, gz)
			return stair_at if a.x < tx + 0.3 and absf(a.z - dz) < 0.5 else Vector3(tx, y0, dz)
		_:                                       # the platform side: lined up with the middle gate, then through into the hall
			return Vector3(hx, y0, gz) if absf(a.z - gz) < 0.45 and a.x >= float(tk["x0"]) - 3.0 else Vector3(float(tk["x0"]) - 2.5, y0, gz)


## Item 225: the next point for someone at `from`, outside the train, on the way to `to` in car
## `car_name` while that train stands at a station with its doors open: in front of the car's platform
## doorway nearest the two of them, then just inside it. null when the train is not standing open there,
## or `from` is already in the car (go straight). Before, an officer ran straight at a rider through the
## car's side wall, and stayed on the platform. Host; core/npc.gd asks it while after someone.
func door_way(from: Vector3, car_name: String, to: Vector3) -> Variant:
	if break_doorway:
		return null
	var st := car_state(car_name)
	var body := Aboard.find(get_tree(), car_name)
	if st.is_empty() or body == null or str(st["station"]) == "" or float(st["door"]) < 0.5:
		return null
	var car: Dictionary = circuits[st["line"]]["car"]
	var half := float(car["width"]) / 2.0
	var length := float(car["length"])
	var doors := maxi(int(car["doors"]), 1)
	var inv := body.global_transform.affine_inverse()
	var a := inv * from
	var b := inv * to
	if absf(a.x) < half - 0.3 and absf(a.z) < length / 2.0:
		return null
	var leg := str(train_at(str(st["line"]), int(st["n"]))["leg"])
	var side := 1.0 if leg == "out" else -1.0
	var best_z := 0.0
	var best := INF
	for i in doors:
		var z := length * (i + 0.5) / doors - length / 2.0
		var cost := absf(a.z - z) + absf(b.z - z)
		if cost < best:
			best = cost
			best_z = z
	var fl := float(car["floor"]) + 0.05
	if absf(a.z - best_z) > 0.45:          # along the platform to in front of the doorway, then in
		return body.global_transform * Vector3(side * (half + 0.7), fl, best_z)
	return body.global_transform * Vector3(side * (half - 0.9), fl, best_z)


## Where a point (in the space of stair `sr` of a hall: core/lines.gd stair_space) is: "stair" on that stair, "below" on its platforms or floor, else "out".
func _level_in(h: Dictionary, sr: Dictionary, q: Vector3) -> String:
	var size: Vector3 = h["size"]
	var in_x: bool = q.x >= float(sr["x0"]) - 0.2 and q.x <= float(sr["x1"]) + 0.2
	if in_x and q.z >= float(sr["z0"]) and q.z <= float(sr["z1"]):
		var fl := float(sr["y0"]) + (q.z - float(sr["z0"])) * float(sr["slope"])
		if q.y >= fl - 0.6 and q.y <= fl + 2.5:
			return "stair"
	if absf(q.z) <= size.z * 0.5 and absf(q.x) <= size.x * 0.5 and q.y >= -0.6 and q.y <= size.y:
		return "below"
	return "out"


## Item 225: {line, n, k, v (m/s along the line), door (0 shut .. 1 open), station} of a train car by
## its name ("Train_<line>_<n>_<k>"), or {} for anything else.
func car_state(car_name: String) -> Dictionary:
	if not car_name.begins_with("Train_"):
		return {}
	var bits := car_name.trim_prefix("Train_").rsplit("_", true, 2)
	if bits.size() < 3 or not circuits.has(bits[0]):
		return {}
	var a := train_at(bits[0], int(bits[1]))
	return {"line": bits[0], "n": int(bits[1]), "k": int(bits[2]), "v": float(a["v"]), "door": float(a.get("door", 0.0)), "station": str(a.get("station", ""))}


## Every machine: entering a station's hall (its stair, its platform) puts its name up on the
## district's card (core/lore.gd's show_card), with the line's title under it.
func _station_card(me: Node3D) -> void:
	var h: Dictionary = lines._hall_at(me.global_position) if me != null and is_instance_valid(me) else {}
	var st := str(h.get("station", ""))
	if st == here_station:
		return
	here_station = st
	if st == "" or main.get("lore") == null:
		return
	var line: Dictionary = lines.list.get(str(h["line"]), {})
	var title := st
	for s: Dictionary in line.get("stations", []):
		if s["name"] == st:
			title = str(s.get("title", st))
	if main.lore.show_card("station:" + st, title, str(line.get("title", ""))):
		station_cards.append(title)


## The stations for the map: [{x, z, name}], every line's, at their places.
func station_marks() -> Array:
	var out: Array = []
	if lines == null:
		return out
	for name: String in lines.list:
		for s: Dictionary in lines.list[name]["stations"]:
			var p: Vector3 = lines.place_at(name, float(s["dist"]))
			out.append({"x": p.x, "z": p.z, "name": str(s.get("title", s["name"]))})
	return out


# --- the boards ---

func _make_boards(line: String) -> void:
	for s: Dictionary in lines._line(line)["stations"]:
		var label := Label3D.new()
		label.name = "Board_%s_%s" % [line, s["name"]]
		label.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		label.font_size = 48
		label.pixel_size = 0.01
		label.modulate = Color("#ffb347")
		add_child(label)
		label.global_position = lines.place_at(line, float(s["dist"])) + Vector3.UP * 3.6
		var b := [label, line, s["name"], str(s["title"])]
		boards.append(b)
		_board_text(b)


## P39 (Windows 113): the words go on the stations' own boards. Until the stations are read
## (core/lines.gd works them out the first time a square asks) a board's label hangs over its
## station's middle, 3.6 m up, as L5 made it; once they are, each station's first label moves onto
## its first board marker's face and one more is made for each other marker. A station with no
## board marker (an open one with no scene) keeps the hanging label. Labels are moved, never freed:
## the trains check holds one across a second.
var boards_on_faces := false
const BOARD_OFF := 0.05          # metres in front of the marker, towards the line's middle (the stand-in's panel is 0.08 thick)


func _boards_to_faces() -> void:
	if boards_on_faces or lines == null or lines.stations.is_empty():
		return
	boards_on_faces = true
	if main != null and "--boards-break=float" in OS.get_cmdline_user_args():
		return          # (the made fault: the labels stay hanging over the tracks)
	var more: Array = []
	for b: Array in boards:
		var made: Dictionary = {}
		for st: Dictionary in lines.stations:
			if st["name"] == b[2]:
				made = st
		if made.is_empty():
			continue
		var marks: Array = made["markers"]["board"]
		for i in marks.size():
			var label: Label3D = b[0]
			if i > 0:
				label = Label3D.new()
				label.name = "Board_%s_%s_%d" % [b[1], b[2], i]
				add_child(label)
				more.append([label, b[1], b[2], b[3]])
			label.global_transform = board_face(made["xf"], marks[i])
			label.billboard = BaseMaterial3D.BILLBOARD_DISABLED
			label.double_sided = false
			label.font_size = 46          # (three rows, 0.57 m, on the boards' 0.6; "Stanehollow Quarry" 1.33 m on their 2.0)
			label.outline_size = 0
			label.pixel_size = 0.003
	boards.append_array(more)
	for b: Array in more:
		_board_text(b)


## Where a board's words stand: on the marker's face (`xf` the station's frame, `mark` a board
## marker in its space), turned to look across at the line's middle, whichever way the marker's
## own z points (the PC's scenes and the stand-in turn theirs opposite ways).
static func board_face(xf: Transform3D, mark: Dictionary) -> Transform3D:
	var w: Transform3D = xf * (mark["at"] as Transform3D)
	var to_mid: Vector3 = xf.origin - w.origin
	to_mid = xf.basis.x * xf.basis.x.dot(to_mid)
	var out: Vector3 = w.basis.z.normalized()
	if out.dot(to_mid) < 0.0:
		out = -out
	out.y = 0.0
	out = out.normalized()
	var x := Vector3.UP.cross(out).normalized()
	return Transform3D(Basis(x, Vector3.UP, out), w.origin + out * BOARD_OFF)


static func countdown(seconds: float) -> String:
	if seconds <= 0.0:
		return "now"
	if is_inf(seconds):
		return "--"
	var whole := ceili(seconds)
	return "%d:%02d" % [whole / 60, whole % 60]


func _board_text(b: Array) -> void:
	if not clock_known():
		return
	# P56: while a platform's announcement holds (core/metro_voice.gd), its words take the top row.
	var top: String = b[3]
	var voice = main.get("metro_voice") if main != null else null
	if voice != null:
		var w: String = voice.board_words(b[1], b[2])
		if w != "":
			top = w
	var o: float = next_at(b[1], b[2], "out")
	var k: float = next_at(b[1], b[2], "back")
	if break_wrongtime:
		o += 37.0
	if break_rows:
		var t := o
		o = k
		k = t
	(b[0] as Label3D).text = "%s\n>  %s\n<  %s" % [top, countdown(o), countdown(k)]
	(b[0] as Label3D).set_meta("drawn_s", local_s())          # when this text was made, on the clock the checks read
