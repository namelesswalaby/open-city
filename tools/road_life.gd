extends Node
## Development tool and check: how many drivers a traveller sees (item 246; walaby, 2026-12-07:
## "im really loving traveling across the map, and id love to see more drivers").
##     -- --host --roadlife --map=base:region [--port=N]       (headless; about seven minutes)
##     --roadlife-only=motorway,heli    some routes (motorway, country, town, heli)
##     --roadlife-hours=13,2            some hours (13, 18, 2)
##     --roadlife-secs=20               seconds judged on each run (after SETTLE at speed)
##     --roadlife-old                   the roads as before item 246: the Traffic rule at its old 10,
##                                      the old night curve, no cars put on ahead of a fast player,
##                                      a motorway's room counted as one lane, the far crowd's cars
##                                      the same at every hour and on every road: must FAIL
## A player is carried along a road at a steady speed (as tools/drive_popin.gd carries one, on its
## routes): the east-west motorway into the city at 40 m/s, the country road into Stanehollow at
## 25 m/s, the straight street through the middle of town at 14 m/s, and the same street 120 m up
## at 60 m/s (a helicopter). The clock is held at each hour in turn. Four times a second it looks
## round, ahead (within the traffic's own VIEW_HALF of the way the player faces):
##   real       traffic cars a player can see (mods/base/scripts/ambient.gd's own look, walls in
##              the way hide them), nearer than SEE_REAL;
##   stand-in   the far crowd's cars (core/far_crowd.gd's census, drawn more than half), nearer
##              than its own reach.
## Printed for each run: different cars seen per kilometre travelled (real, stand-in, both), the
## share of looks with no car in sight at all ("empty"), the share with no real car within
## AHEAD_REAL metres ahead ("no real ahead"), the nearest real car ahead (median), how many real
## cars the script wanted and had, and the frames (mean, worst). Verdicts, after item 246:
##   motorway  at 13:00, at least MOTORWAY_REAL real cars seen per km, and a real car within
##             AHEAD_REAL m ahead in at least AHEAD_SHARE of the looks;
##   night     at 02:00 on every route, cars seen (real and stand-in) at least NIGHT_KM a km and
##             never more than NIGHT_EMPTY of the looks with nothing in sight (quiet, not empty);
##             and the real cars seen a km at 02:00 summed over the routes at least NIGHT_REAL;
##   more      at 13:00 summed over the routes, at least MORE real cars a km;
##   frames    the mean frame under FRAME_MEAN ms on every run, headless (what the traffic and the
##             far crowd cost the processor; the drawing is judged in a window, not here).
## Ends with ROADLIFE: PASS or FAIL.

const DrivePopin := preload("res://tools/drive_popin.gd")
const RUNS := {
	# name: [route in drive_popin.gd, metres a second, metres above the road]
	"motorway": ["motorway", 40.0, 1.2],
	"country": ["country", 25.0, 1.2],
	"town": ["middle", 14.0, 1.2],
	"heli": ["middle", 60.0, 120.0],
}
const HOURS := [13.0, 18.0, 2.0]
const SETTLE := 3.0
const SECS := 20.0
const LOOK := 0.25
const SEE_REAL := 500.0
const AHEAD_REAL := 300.0
const VIEW_HALF := 50.0
# The verdicts (see above), set between the two measures of Iteration 438 (item 246). Before: the
# motorway at 13:00 6.3 real cars a km, one ahead in 58% of the looks; in town at 02:00 nothing in
# sight in 77%; 02:00's real cars a km summed 6.7, 13:00's 31.4. After: 17.5, 99%, 30%, 24.8, 75.8.
const MOTORWAY_REAL := 12.0
const AHEAD_SHARE := 0.85
const NIGHT_KM := 15.0
const NIGHT_EMPTY := 0.45
const NIGHT_REAL := 15.0
const MORE := 55.0
const FRAME_MEAN := 16.7
const OLD_CURVE := [[0, 0.3], [3, 0.15], [5, 0.3], [7, 0.9], [8, 1.4], [9.5, 0.9], [12, 1.0], [14, 1.0],
		[16, 1.1], [17, 1.4], [18.5, 0.9], [21, 0.6], [23, 0.4]]

var main: Node
var city: Node
var me: Node3D
var ambient: Node
var failed := 0
var line: PackedVector3Array = PackedVector3Array()
var _along := 0.0
var _seg := 0
var _speed := 0.0
var _up := 1.2
var _moving := false
var _clock := 0.0
var _hour := 13.0
var _frames: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	me.set_physics_process(false)
	ambient = Hooks.get_node("base_ambient")
	var args := OS.get_cmdline_user_args()
	var only: Array = RUNS.keys()
	var hours: Array = HOURS.duplicate()
	var secs := SECS
	for a in args:
		if a.begins_with("--roadlife-only="):
			only = Array(a.get_slice("=", 1).split(","))
		elif a.begins_with("--roadlife-hours="):
			hours = Array(a.get_slice("=", 1).split(",")).map(func(s): return float(s))
		elif a.begins_with("--roadlife-secs="):
			secs = float(a.get_slice("=", 1))
	var old := args.has("--roadlife-old")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:day_length", 0.0)
	if old:
		Rules.set_value("base:traffic", 10)
		Mods.data("hours")["base:traffic"]["cars"] = OLD_CURVE
		ambient.set("road_old", true)
		main.far_crowd.set("road_old", true)
		print("ROADLIFE the break: the roads as before item 246")
	var rule := int(Rules.get_value("base:traffic", 0))
	print("ROADLIFE the Traffic rule %d (default %s), the cars' share at 13:00 %.2f, 18:00 %.2f, 02:00 %.2f" % [rule, str(Mods.rules["base:traffic"].get("default")),
		_share(13.0), _share(18.0), _share(2.0)])
	var results := {}
	for r in only:
		if not RUNS.has(r):
			print("ROADLIFE: FAIL (no run %s; runs: %s)" % [r, RUNS.keys()])
			main.quit_quietly()
			return
		for h in hours:
			results["%s %02d" % [r, int(h)]] = await _run(str(r), float(h), secs)
	print("ROADLIFE summary (run hour: real / stand-in / both a km, empty, no real ahead, frame mean/worst ms):")
	for k in results:
		var s: Dictionary = results[k]
		print("ROADLIFE   %s: %.1f / %.1f / %.1f, %.0f%%, %.0f%%, %.1f/%.1f" % [k, s["real_km"], s["stand_km"], s["both_km"], s["empty"] * 100.0, s["no_ahead"] * 100.0, s["frame_mean"], s["frame_worst"]])
	if results.has("motorway 13"):
		var s: Dictionary = results["motorway 13"]
		_verdict(s["real_km"] >= MOTORWAY_REAL and 1.0 - s["no_ahead"] >= AHEAD_SHARE,
			"motorway 13:00: %.1f real cars seen a km (at least %.1f), a real car within %.0f m ahead in %.0f%% of the looks (at least %.0f%%)" % [s["real_km"], MOTORWAY_REAL, AHEAD_REAL, (1.0 - s["no_ahead"]) * 100.0, AHEAD_SHARE * 100.0])
	var sum13 := 0.0
	var n13 := 0
	var sum02 := 0.0
	var n02 := 0
	for k in results:
		var s: Dictionary = results[k]
		if k.ends_with(" 02"):
			_verdict(s["both_km"] >= NIGHT_KM and s["empty"] <= NIGHT_EMPTY,
				"%s:00: %.1f cars seen a km (at least %.1f), nothing in sight in %.0f%% of the looks (at most %.0f%%)" % [k, s["both_km"], NIGHT_KM, s["empty"] * 100.0, NIGHT_EMPTY * 100.0])
		if k.ends_with(" 13"):
			sum13 += s["real_km"]
			n13 += 1
		if k.ends_with(" 02"):
			sum02 += s["real_km"]
			n02 += 1
		_verdict(s["frame_mean"] < FRAME_MEAN, "%s:00 frames: mean %.1f ms (under %.1f), worst %.1f" % [k, s["frame_mean"], FRAME_MEAN, s["frame_worst"]])
	if n02 == RUNS.size():
		_verdict(sum02 >= NIGHT_REAL, "02:00, the real cars seen a km summed over the %d runs: %.1f (at least %.1f)" % [n02, sum02, NIGHT_REAL])
	if n13 == RUNS.size():
		_verdict(sum13 >= MORE, "13:00, the real cars seen a km summed over the %d runs: %.1f (at least %.1f)" % [n13, sum13, MORE])
	print("ROADLIFE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await get_tree().create_timer(0.3).timeout
	main.quit_quietly()


func _share(h: float) -> float:
	const Hours := preload("res://core/hours.gd")
	return Hours.share("traffic", "cars", h)


func _run(name: String, hour: float, secs: float) -> Dictionary:
	var def: Array = RUNS[name]
	var dp = DrivePopin.new()
	dp.city = city
	line = dp._route(def[0])
	dp.free()
	_speed = 0.0
	_up = def[2]
	_hour = hour
	Rules.set_value("base:time_of_day", hour)
	var total := 0.0
	for i in line.size() - 1:
		total += line[i].distance_to(line[i + 1])
	_seg = 0
	_along = 0.0
	_place(maxf(0.0, total - def[1] * (secs + SETTLE)))
	# The old run's cars taken off, so each run starts from the street as it would be here.
	for c in ambient.cars.duplicate():
		if not c.has("bus") and is_instance_valid(c["node"]):
			c["node"].queue_free()
	city.refresh()
	await get_tree().create_timer(6.0).timeout
	_speed = def[1]
	_clock = 0.0
	_moving = true
	while _clock < SETTLE:
		await get_tree().process_frame
	_frames = []
	var real := {}
	var stand := {}
	var looks := 0
	var empty := 0
	var no_ahead := 0
	var nearest: Array = []
	var had := 0
	var wanted := 0
	var next := 0.0
	var from := me.global_position
	while _clock < SETTLE + secs:
		await get_tree().process_frame
		if _clock < SETTLE + next:
			continue
		next += LOOK
		looks += 1
		var eye := me.global_position + Vector3.UP * 1.6
		var facing := -me.global_basis.z
		facing.y = 0.0
		var any := false
		var ahead := INF
		for c in ambient.cars:
			if c.has("bus") or not is_instance_valid(c["node"]):
				continue
			var d: float = ambient._in_view(main, c["node"].global_position)
			if d < SEE_REAL:
				real[c["node"].get_instance_id()] = true
				any = true
				ahead = minf(ahead, d)
		var fc: Dictionary = main.far_crowd.census(eye, main.radio.now(), [me.global_position])
		for l: String in fc["lines"]:
			if not l.begins_with("c"):
				continue
			var parts := l.split(" ")
			var to := Vector3(float(parts[3]) - eye.x, 0.0, float(parts[4]) - eye.z)
			if to.length() < 1.0 or rad_to_deg(facing.angle_to(to)) > VIEW_HALF or main.far_crowd.car_drawn(to.length()) < 0.5:
				continue
			stand[parts[1] + " " + parts[2]] = true
			any = true
		if not any:
			empty += 1
		if ahead > AHEAD_REAL:
			no_ahead += 1
		else:
			nearest.append(ahead)
		had += ambient.cars.size()
		wanted += int(ambient.stats.get("cars_wanted", 0))
	_moving = false
	var km := maxf(0.001, from.distance_to(me.global_position) / 1000.0)
	nearest.sort()
	var mean := 0.0
	for f in _frames:
		mean += f
	mean /= maxf(1.0, _frames.size())
	var out := {"real_km": real.size() / km, "stand_km": stand.size() / km, "both_km": (real.size() + stand.size()) / km,
		"empty": float(empty) / maxf(1, looks), "no_ahead": float(no_ahead) / maxf(1, looks),
		"frame_mean": mean, "frame_worst": _frames.max() if not _frames.is_empty() else 0.0}
	print("ROADLIFE %s %02d:00 at %.0f m/s, %.2f km: %d real cars seen (%.1f a km), %d stand-ins (%.1f a km), nothing in sight in %.0f%% of %d looks, no real car within %.0f m ahead in %.0f%%, the nearest ahead median %s m; real cars %.1f had / %.1f wanted on average; frames mean %.1f ms, worst %.1f" % [
		name, int(hour), _speed, km, real.size(), out["real_km"], stand.size(), out["stand_km"], out["empty"] * 100.0, looks, AHEAD_REAL, out["no_ahead"] * 100.0,
		"%.0f" % nearest[nearest.size() / 2] if not nearest.is_empty() else "-", float(had) / maxf(1, looks), float(wanted) / maxf(1, looks), mean, out["frame_worst"]])
	return out


func _process(delta: float) -> void:
	if _moving and _clock >= SETTLE:
		_frames.append(delta * 1000.0)


func _physics_process(delta: float) -> void:
	if _moving and line.size() >= 2:
		_clock += delta
		Rules.set_value("base:time_of_day", _hour)
		_place(_speed * delta)


func _place(step: float) -> void:
	_along += step
	while _seg < line.size() - 2 and _along > line[_seg].distance_to(line[_seg + 1]):
		_along -= line[_seg].distance_to(line[_seg + 1])
		_seg += 1
	var a: Vector3 = line[_seg]
	var b: Vector3 = line[_seg + 1]
	var t := clampf(_along / maxf(0.01, a.distance_to(b)), 0.0, 1.0)
	var dir := (b - a) * Vector3(1, 0, 1)
	me.global_position = main.ground(a.lerp(b, t)) + Vector3.UP * _up
	me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO


func _verdict(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("ROADLIFE %s: %s" % ["ok" if ok else "FAIL", what])
