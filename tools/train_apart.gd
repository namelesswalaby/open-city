extends Node
## Check: trains never run into or through each other (item 206; walaby, playing, 2026-12-07: "trains
## pass thru each other on the same track"). On the region, the host alone:
##     -- --host --trainapart --map=base:region --port=24611
## The trains' clock is run fast (STEP seconds of it each physics frame, by the host's `resume_off`), so
## that CIRCUITS circuits of every ride pass in a minute or two; the host's own rules hold and let go the
## trains as they would in play. After WARM seconds, train HELD of each ride is held at the station it
## next stands at, doors open, for HOLD seconds (as a player in its doorway would), then let go.
## Each frame, every two trains of every ride (and of different rides, in the world):
##   apart     on the same track (their cars' middles nearer side to side than a car's width and
##             0.3 m, from core/trains.gd's offset_at, every 2 m along both trains) and closing on each
##             other or standing (two passing on a crossover's first metres are 3.2 m apart and going
##             apart), the nearest their cars come along the run is never under BAR of the line's keep_apart
##             (the clock moves STEP a frame: a train is stopped up to a frame late, and a chord is
##             shorter than its arc)
##   through   in the world, no car of one train is ever nearer one of another than WIDE (the car's
##             width and 0.1 m: two trains on the two tracks are 3.6 m apart): nothing passes through
##   held      the held train stood its HOLD at the station, and some train waited behind it
## Made fault: --trainapart-break=round (core/trains.gd keeps trains apart by the round gap alone, as
## before item 206: apart and through FAIL at the ends' crossovers). Ends with TRAIN_APART: PASS or FAIL.

const STEP := 0.1
const CIRCUITS := 2.0
const WARM := 30.0
const HELD := 1
const HOLD := 60.0                   # (or a headway and a half, if longer: so that the train behind comes up to it)
const BAR := 0.85
const WIDE := 3.0

var main: Node
var trains: Node
var failed: Array = []
var worst_gap: Dictionary = {}       # ride -> [metres, clock, "i/j", legs]
var worst_world := [INF, 0.0, ""]
var holds: Dictionary = {}           # ride -> {at, station, until, done, waited}
var _go := false
var said := 0


func _ready() -> void:
	name = "TrainApartCheck"
	process_physics_priority = -200      # (before the trains: the clock moves, then they are held and posed)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	var t0 := Time.get_ticks_msec()
	while trains.circuits.is_empty() and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
	if trains.circuits.is_empty():
		print("TRAIN_APART: FAIL (no lines: run with --map=base:region)")
		get_tree().quit(1)
		return
	var longest := 0.0
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		longest = maxf(longest, float(c["period"]))
		worst_gap[ride] = [INF, 0.0, "", ""]
		print("TRAIN_APART: ride %s: %d trains (asked %d), headway %.1f s, circuit %.0f s, on time the closest %.1f m" % [
			ride, int(c["n"]), int(c.get("asked_n", c["n"])), float(c["headway"]), float(c["period"]), trains.closest_on_time(ride, c)])
	var start: float = trains.now()
	var most := 0.0
	for ride: String in trains.circuits:
		if int(trains.circuits[ride]["n"]) >= 2:        # (a lone train is never held, _hold_step: Megacorp's one-train line asked 1053 s more of the run for nothing; item 387)
			most = maxf(most, _hold_for(trains.circuits[ride]))
	var end := start + WARM + most + CIRCUITS * longest
	_go = true
	var last_said := start
	var last_holds := 0                  # (the holds to keep apart in the last circuit: do they die away after the held train?)
	var last_from := end - longest
	while trains.now() < end:
		await get_tree().physics_frame
		_measure()
		_hold_step(start)
		if last_from > 0.0 and trains.now() >= last_from:
			last_from = -1.0
			last_holds = int(trains.meet_stats["apart_holds"])
		if trains.now() - last_said > 300.0:
			last_said = trains.now()
			print("TRAIN_APART: at %.0f of %.0f s, closest so far %s" % [last_said - start, end - start, _worst_text()])
	_go = false
	print("TRAIN_APART: holds to keep apart in the last circuit %d" % (int(trains.meet_stats["apart_holds"]) - last_holds))
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		var keep := float(trains.lines.list[ride]["form"].get("keep_apart", 80.0))
		var w: Array = worst_gap[ride]
		_verdict("apart", float(w[0]) >= BAR * keep or int(c["n"]) < 2,
			"%s: the nearest two trains on one track came %.1f m (trains %s, legs %s, at %.0f s; at least %.0f)" % [ride, float(w[0]), w[2], w[3], float(w[1]) - start, BAR * keep])
		var hd: Dictionary = holds.get(ride, {})
		_verdict("held", hd.get("done", false) and int(hd.get("waited", 0)) > 0 or int(c["n"]) < 2,
			"%s: train %d held at %s for %.0f s; holds behind it %d" % [ride, HELD, str(hd.get("station", "?")), _hold_for(c), int(hd.get("waited", 0))])
	_verdict("through", float(worst_world[0]) >= WIDE,
		"the nearest any two trains' cars came in the world %.2f m (trains %s, at %.0f s; at least %.1f)" % [float(worst_world[0]), worst_world[2], float(worst_world[1]) - start, WIDE])
	print("TRAIN_APART: holds to keep apart %d, longest hold %.1f s" % [int(trains.meet_stats["apart_holds"]), float(trains.meet_stats["longest_hold"])])
	print("TRAIN_APART: %s" % ("PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _physics_process(_delta: float) -> void:
	if _go:
		trains.resume_off += STEP


func _hold_for(c: Dictionary) -> float:
	return maxf(HOLD, 1.5 * float(c["headway"]))


func _worst_text() -> String:
	var bits: Array = []
	for ride: String in worst_gap:
		bits.append("%s %.1f m" % [ride, float(worst_gap[ride][0])])
	bits.append("world %.2f m" % float(worst_world[0]))
	return ", ".join(bits)


## Train HELD of each ride: held as it stands at a station, after WARM; let go HOLD later.
func _hold_step(start: float) -> void:
	var t: float = trains.now()
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		if int(c["n"]) < 2:
			continue
		var key := "%s/%d" % [ride, HELD]
		var hd: Dictionary = holds.get(ride, {})
		if hd.is_empty():
			if t - start < WARM:
				continue
			var at: Dictionary = trains.train_at(ride, HELD)
			if str(at["station"]) != "" and float(at.get("u", 99.0)) > 1.5 and float(at.get("u", 99.0)) < 3.0 and not trains.meets.has(key):
				trains.hold(ride, HELD)
				trains.meets[key] = {"why": "hold", "since": t, "dir": 0.0}
				holds[ride] = {"at": t, "station": at["station"], "until": t + _hold_for(c), "done": false, "waited": 0,
					"before": int(trains.meet_stats["apart_holds"])}
				print("TRAIN_APART: %s train %d held at %s, doors %.2f open" % [ride, HELD, at["station"], float(at["door"])])
		elif not hd["done"]:
			hd["waited"] = int(trains.meet_stats["apart_holds"]) - int(hd["before"])
			if t >= float(hd["until"]):
				trains._go(ride, HELD)
				hd["done"] = true
				print("TRAIN_APART: %s train %d let go after %.0f s; %d holds behind it meanwhile" % [ride, HELD, t - float(hd["at"]), int(hd["waited"])])


## Every pair of trains, now: along the run on one track, and in the world.
func _measure() -> void:
	var t: float = trains.now()
	var bodies: Array = []           # [ride, n, at, world points]
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		var h := float(c["h"])
		var keep := float(trains.lines.list[ride]["form"].get("keep_apart", 80.0))
		var wide := float(c["car"]["width"]) + 0.3
		var ats: Array = []
		for n in int(c["n"]):
			ats.append(trains.train_at(ride, n, t))
		for i in ats.size():
			for j in range(i + 1, ats.size()):
				var a: Dictionary = ats[i]
				var b: Dictionary = ats[j]
				if absf(float(a["x"]) - float(b["x"])) > 2.0 * h + 2.0 * keep:
					continue
				# Only trains closing on each other, or standing: two passing on the crossover's
				# first metres are 3.2 m apart side to side and going apart, not about to meet.
				var va: float = 0.0 if float(trains._late_of(ride, i)[1]) >= 0.0 else float(a["v"])
				var vb: float = 0.0 if float(trains._late_of(ride, j)[1]) >= 0.0 else float(b["v"])
				var best := INF
				var xa := float(a["x"]) - h
				while xa <= float(a["x"]) + h + 0.01:
					var oa: float = trains.offset_at(c, a["leg"], xa)
					var xb := float(b["x"]) - h
					while xb <= float(b["x"]) + h + 0.01:
						if absf(oa - trains.offset_at(c, b["leg"], xb)) < wide and (absf(xa - xb) < 2.0 or signf(xa - xb) * (va - vb) <= 0.05):
							best = minf(best, absf(xa - xb))
						xb += 2.0
					xa += 2.0
				if best < float(worst_gap[ride][0]):
					worst_gap[ride] = [best, t, "%d/%d" % [i, j], "%s/%s" % [a["leg"], b["leg"]]]
					if best < BAR * keep and said < 6:
						said += 1
						print("TRAIN_APART: near: %s %d %s x %.1f v %.1f held %s, %d %s x %.1f v %.1f held %s; %.1f m; a0 %.1f a1 %.1f h %.1f" % [ride,
							i, a["leg"], float(a["x"]), float(a["v"]), str(trains.meets.get("%s/%d" % [ride, i], {}).get("why", "-")),
							j, b["leg"], float(b["x"]), float(b["v"]), str(trains.meets.get("%s/%d" % [ride, j], {}).get("why", "-")), best,
							float(c["a0"]), float(c["a1"]), h])
		for n in ats.size():
			var at: Dictionary = ats[n]
			bodies.append([ride, n, at, float(c["h"])])
	# The world: trains whose middles are near enough, every 2 m of their cars against each other's.
	for i in bodies.size():
		for j in range(i + 1, bodies.size()):
			var A: Array = bodies[i]
			var B: Array = bodies[j]
			var pa: Vector3 = trains.lines.place_at(A[0], float(A[2]["x"]))
			var pb: Vector3 = trains.lines.place_at(B[0], float(B[2]["x"]))
			if pa.distance_to(pb) > float(A[3]) + float(B[3]) + 10.0:
				continue
			var qa := _points(A)
			var qb := _points(B)
			for p: Vector3 in qa:
				for q: Vector3 in qb:
					var d := p.distance_to(q)
					if d < float(worst_world[0]):
						worst_world = [d, t, "%s/%d %s/%d" % [A[0], A[1], B[0], B[1]]]


func _points(body: Array) -> Array:
	var out: Array = []
	var at: Dictionary = body[2]
	var h := float(body[3])
	var x := float(at["x"]) - h
	while x <= float(at["x"]) + h + 0.01:
		out.append(trains.track_point(body[0], at["leg"], x))
		x += 2.0
	return out


func _verdict(what: String, ok: bool, text: String) -> void:
	print("TRAIN_APART: %s %s: %s" % [what, "PASS" if ok else "FAIL", text])
	if not ok:
		failed.append(what)
