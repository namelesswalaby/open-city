extends Node
## Check: every metro car stands on its track and turns smoothly (item 223; a playtester, walaby's clip,
## 2026-12-07: "the metro just pulled into the station diagonally"). On the region, the host alone:
##     -- --host --traintrack --map=base:region --port=24611
## For every ride, one train on time over its whole circuit (all trains are alike on the timetable),
## a frame (1/60 s) at a time, every car posed by core/trains.gd's car_transform, as _pose poses them:
##   track     each car's two bogies (its middle +/- the bogie distance along its facing) within NEAR
##             of a drawn track's centre line: the run's places, each offset by its across, mitred, as
##             core/ways.gd draws the rails (worked here from each record, not from trains.gd's tables);
##             outside the ends' crossovers (there the train is between the tracks, and counted)
##   platform  a train stopped at a station: every bogie of every car within NEAR of a track (no
##             crossover under a platform), and each car's facing within FLAT degrees of the run's
##   turn      a car's facing changes by no more than the frame's share of TURN_K times the line's speed
##             over its tightest bend (radians), plus a little for a polyline's corner
##   snap      a bogie moves no more in a frame than the train's speed allows, and 1 cm
## And the bodies: a shown train's cars stand where car_transform says.
## Made faults: --traintrack-break=cross (the crossovers as before item 223: "platform" FAILs at Yards),
## --traintrack-break=track (the bogies off the run's way, not the drawn track). Ends with TRAIN_TRACK: PASS or FAIL.

const NEAR := 0.10
const FLAT := 0.5
const TURN_K := 2.0
const DT := 1.0 / 60.0

var main: Node
var trains: Node
var failed: Array = []


func _ready() -> void:
	name = "TrainTrackCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	while trains.circuits.is_empty() and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
	if trains.circuits.is_empty():
		print("TRAIN_TRACK: FAIL (no lines: run with --map=base:region)")
		get_tree().quit(1)
		return
	var lines = trains.lines
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		var r: Dictionary = lines.rides[ride]
		var ref := _drawn(lines, r)
		var form: Dictionary = r["form"]
		var bend := float(form.get("tightest_bend", 150.0))
		var car: Dictionary = c["car"]
		var bogie := float(car["length"]) * 0.35
		var step := float(car["length"]) + float(car["gap"])
		var cars := int(c["cars"])
		var worst := {"track": 0.0, "platform": 0.0, "flat": 0.0, "turn": 0.0, "snap": 0.0}
		var where := {"track": "", "platform": "", "flat": "", "turn": "", "snap": ""}
		var crossing := 0
		var frames := 0
		var stops := 0
		var prev_yaw: Array = []
		var prev_pts: Array = []
		var t := 0.0
		var period := float(c["period"])
		var turn_bar := TURN_K * float(r["speed"]) / bend * DT + 0.0015
		while t < period:
			var at: Dictionary = trains.train_at(ride, 0, t, 0.0)
			var at_station: bool = str(at["station"]) != ""
			if at_station:
				stops += 1
			var yaws: Array = []
			var pts: Array = []
			for k in cars:
				var xf: Transform3D = trains.car_transform(ride, at, k)
				var fwd := -xf.basis.z
				var mid := float(at["x"]) + (k - (cars - 1) / 2.0) * step
				for s: float in [1.0, -1.0]:
					var p := xf.origin + fwd * bogie * s
					var x := mid + s * bogie
					pts.append(p)
					var off := _off_track(ref, r, p, x)
					var in_cross := _in(c["c0"], x) or _in(c["c1"], x)
					if at_station:
						if off > worst["platform"]:
							worst["platform"] = off
							where["platform"] = "%s car %d at %s, %.2f m off its track (%.0f m along)" % [ride, k, at["station"], off, x]
					elif in_cross:
						crossing += 1
					elif off > worst["track"]:
						worst["track"] = off
						where["track"] = "%.0f m along, car %d, %.3f m off (t %.1f)" % [x, k, off, t]
				var yaw := atan2(fwd.x, fwd.z)
				yaws.append(yaw)
				if at_station:
					var d := _run_dir(r, mid)
					var flat := rad_to_deg(absf(angle_difference(yaw, atan2(d.x, d.z))))
					flat = minf(flat, 180.0 - flat)
					if flat > worst["flat"]:
						worst["flat"] = flat
						where["flat"] = "%s car %d at %s, %.2f deg from the run" % [ride, k, at["station"], flat]
			if not prev_yaw.is_empty():
				var v := absf(float(at["v"]))
				for k in cars:
					var dy := absf(angle_difference(float(yaws[k]), float(prev_yaw[k])))
					if dy > worst["turn"]:
						worst["turn"] = dy
						where["turn"] = "car %d at %.0f m along, %.4f rad in a frame (t %.1f)" % [k, float(at["x"]), dy, t]
				for i in pts.size():
					var mv := (pts[i] as Vector3).distance_to(prev_pts[i]) - (v * DT + 0.01)
					if mv > worst["snap"]:
						worst["snap"] = mv
						where["snap"] = "bogie %d at %.0f m along, %.3f m past its speed in a frame (t %.1f)" % [i, float(at["x"]), mv, t]
			prev_yaw = yaws
			prev_pts = pts
			frames += 1
			t += DT
		print("TRAIN_TRACK: ride %s: %d frames (%d at stations), crossovers %.0f-%.0f and %.0f-%.0f m, %d bogie-frames on them" % [
			ride, frames, stops, float(c["c0"][0]), float(c["c0"][1]), float(c["c1"][0]), float(c["c1"][1]), crossing])
		_say("track", worst["track"] <= NEAR, "%s: the farthest a bogie is off its drawn track %.3f m (bar %.2f) %s" % [ride, worst["track"], NEAR, where["track"]])
		_say("platform", stops > 0 and worst["platform"] <= NEAR and worst["flat"] <= FLAT, "%s: stopped at stations the farthest bogie off its track %.3f m (bar %.2f) %s; a car's facing %.2f deg from the run (bar %.1f) %s" % [
			ride, worst["platform"], NEAR, where["platform"], worst["flat"], FLAT, where["flat"]])
		_say("turn", worst["turn"] <= turn_bar, "%s: the most a car turns in a frame %.4f rad (bar %.4f) %s" % [ride, worst["turn"], turn_bar, where["turn"]])
		_say("snap", worst["snap"] <= 0.0, "%s: the most a bogie moves past its speed in a frame %.3f m %s" % [ride, maxf(worst["snap"], 0.0), where["snap"]])
	# The bodies: what is shown stands where the table says.
	var posed := 0
	var off_body := 0.0
	var me: Node3D = main.local_player()
	var first: String = trains.circuits.keys()[0]
	for _i in 60:                        # (stood beside train 0, so that it is made and posed)
		me.global_position = trains.track_point(first, "out", float(trains.train_at(first, 0)["x"])) + Vector3.UP * 6.0
		await get_tree().physics_frame
	for key: String in trains.shown:
		var ride := key.get_slice("/", 0)
		var n := int(key.get_slice("/", 1))
		var at: Dictionary = trains.train_at(ride, n, trains.posed_t)
		var bodies: Array = trains.shown[key]
		for k in bodies.size():
			off_body = maxf(off_body, (bodies[k] as Node3D).global_transform.origin.distance_to(trains.car_transform(ride, at, k).origin))
			posed += 1
	print("TRAIN_TRACK: bodies: %d cars shown, the farthest %.3f m from car_transform" % [posed, off_body])
	_say("bodies", posed > 0 and off_body <= 0.05, "%d shown cars stand where car_transform puts them (the farthest %.3f m)" % [posed, off_body])
	if failed.is_empty():
		print("TRAIN_TRACK: PASS")
		get_tree().quit(0)
	else:
		print("TRAIN_TRACK: FAIL (%s)" % ", ".join(failed))
		get_tree().quit(1)


func _say(what: String, ok: bool, text: String) -> void:
	print("TRAIN_TRACK: %s %s: %s" % [what, "ok" if ok else "FAIL", text])
	if not ok and not what in failed:
		failed.append(what)


func _in(span: Array, x: float) -> bool:
	return x > float(span[0]) and x < float(span[1])


## The drawn track's pieces of a ride, each record's own (core/ways.gd's flat_strip, mitred within a
## record, square at its ends): [[a, b, ac0, ac1], ...] by the ride's place n (a ride's places are its
## records' places, the joint once).
func _drawn(lines, r: Dictionary) -> Array:
	var Ways = load("res://core/ways.gd")
	var out: Array = []
	for name: String in r["parts"]:
		var run: PackedVector3Array = lines.list[name]["run"]
		var strip: Array = Ways.flat_strip(run, 1.0, false)
		for n in run.size() - 1:
			out.append([run[n], run[n + 1], (strip[n][1] - strip[n][0]) * 0.5, (strip[n + 1][1] - strip[n + 1][0]) * 0.5])
	return out


## How far a point is from the nearer of the two drawn tracks' centre lines, near place x along.
func _off_track(ref: Array, r: Dictionary, p: Vector3, x: float) -> float:
	var dist: PackedFloat32Array = r["dist"]
	var half := float(r["form"].get("track_apart", 3.6)) / 2.0
	var n := clampi(dist.bsearch(clampf(x, 0.0, float(r["length"])), true) - 1, 0, ref.size() - 1)
	var best := INF
	for i in range(maxi(n - 1, 0), mini(n + 2, ref.size())):
		var e: Array = ref[i]
		for o: float in [-half, half]:
			var a: Vector3 = e[0] + e[2] * o
			var b: Vector3 = e[1] + e[3] * o
			best = minf(best, p.distance_to(Geometry3D.get_closest_point_to_segment(p, a, b)))
	return best


func _run_dir(r: Dictionary, x: float) -> Vector3:
	var dist: PackedFloat32Array = r["dist"]
	var run: PackedVector3Array = r["run"]
	var n := clampi(dist.bsearch(clampf(x, 0.0, float(r["length"])), true) - 1, 0, run.size() - 2)
	return Vector3(run[n + 1].x - run[n].x, 0.0, run[n + 1].z - run[n].z).normalized()
