extends Node
## Check (trains ahead, Iteration of 2026-12-23): the trains' room-ahead test costs n, not n², and a far train tests it
## on a beat, without trains coming nearer than they would near a player. On the region, the host alone:
##     -- --host --trainahead --map=base:region [--trainahead-only=open|same|seen] [--trainahead-ms=MS]
## Four cases:
##   same   for a whole lap of every ride (the trains' clock run fast, LAP_STEP seconds of it a physics step), every
##          step, every train: core/trains.gd's clear_ahead (the next train ahead only) gives what the old test
##          over every other train gives (_clear_ahead_all): the same metres wherever either is under the look,
##          and both clear (at or past it) elsewhere.
##   open   the bisect's open ground S1 (-6900, 7350; tools/slow_spot_bisect.md on pc/slow-spot-bisect): once no
##          square waits to be built, over HOLD s (trains.gd's own band of the step, tools/step_systems.gd), it
##          tests fewer room-ahead walks a step than there are trains (one a train at most; the verdict, which load
##          does not move), and trains.gd's ms is said and held to a loose ceiling (--trainahead-ms, default 1.5)
##   seen   the player 20 km away; train HELD of the first ride with three or more is held at a station, and the
##          train behind it closes on it at line speed, testing the room ahead only on the far beat. Once it is
##          held to keep apart, the player is put beside it: the room between them then, and the least room at
##          any step while nobody was near, is at least BAR of the line's keep_apart (what the near rate keeps,
##          less a beat's travel), and the cars are made where the trains are, apart.
##   apart  (tools/train_apart.gd, with --trainahead-break=off) two trains at a station, the clock run fast.
## Made faults (core/trains.gd): --trainahead-break=all (every train against every other, every step: "open"
## must FAIL); =next (the train after the next is tested: "same" must FAIL); =slowbeat (a far train tests every
## day, so never in a run: "seen" must FAIL); =off (no room-ahead test at all: tools/train_apart.gd must FAIL).
## Ends with TRAIN_AHEAD: PASS or FAIL.

const OPEN := Vector2(-6900.0, 7350.0)
const HOLD := 30.0
const WAIT_CAP_MS := 120000
const LAP_STEP := 0.5
const HELD := 1
const BAR := 0.85
const WIDE := 3.0                     # metres, as tools/train_apart.gd: the car's width and 0.1 m
const SEEN_CAP := 150.0               # seconds of the clock to wait for the train behind to be held

var main: Node
var trains: Node
var me: Node3D
var failed: Array = []
var _ceiling := 1.5
var _only := ""
var _same_on := false
var _same_n := 0
var _same_bad := 0
var _same_said := ""
var _seen_on := false
var _seen_least := INF
var _seen_pair := []                  # [ride, behind, ahead]


func _ready() -> void:
	name = "TrainAheadCheck"
	process_physics_priority = -200      # (before the trains: the clock moves, then they are tested)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--trainahead-ms="):
			_ceiling = float(a.get_slice("=", 1))
		elif a.begins_with("--trainahead-only="):
			_only = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	var t0 := Time.get_ticks_msec()
	while trains.circuits.is_empty() and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
	if trains.circuits.is_empty():
		print("TRAIN_AHEAD: FAIL (no lines: run with --map=base:region)")
		main.quit_quietly(1)
		return
	print("TRAIN_AHEAD: version %s, break %s" % [ProjectSettings.get_setting("application/config/version"), str(trains.get("break_ahead"))])
	if _only == "" or _only == "open":
		await _open()
	if _only == "" or _only == "seen":
		await _seen()
	if _only == "" or _only == "same":
		await _same()
	print("TRAIN_AHEAD: %s" % ("PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed)))
	main.quit_quietly(0 if failed.is_empty() else 1)


func _physics_process(_d: float) -> void:
	if _same_on:
		trains.resume_off += LAP_STEP
		var t: float = trains.now()
		# (as in the trains' own step: positions kept a step, and each line's order sorted once, _step_next)
		trains._step_on = true
		trains._step_at.clear()
		trains._step_next.clear()
		for ride: String in trains.circuits:
			var c: Dictionary = trains.circuits[ride]
			if int(c["n"]) < 2:
				continue
			var keep := float(trains.lines.list[ride]["form"].get("keep_apart", 80.0))
			for n in int(c["n"]):
				var got: float = trains.clear_ahead(ride, n, keep)
				var old: float = trains._clear_ahead_all(ride, n, keep)
				_same_n += 1
				var ok := (got >= keep and old >= keep) or absf(got - old) < 0.001
				if not ok:
					_same_bad += 1
					if _same_said == "":
						_same_said = "%s train %d at %.1f s of the clock: next only %.2f m, every train %.2f m" % [ride, n, t, got, old]
		trains._step_on = false
		trains._step_at.clear()
		trains._step_next.clear()
	if _seen_on:
		_seen_least = minf(_seen_least, _room(_seen_pair[0], _seen_pair[1], _seen_pair[2]))
		me.global_position = Vector3(20000.0, 5.0, 20000.0)


## Metres from train b's front to train a's back along the track (the round gap, and the clear track by the old
## every-train walk, whichever is less): what a player would see between them.
func _room(ride: String, b: int, a: int) -> float:
	var c: Dictionary = trains.circuits[ride]
	var keep := float(trains.lines.list[ride]["form"].get("keep_apart", 80.0))
	var span := float(c["a1"]) - float(c["a0"])
	var round_gap: float = fposmod(trains._round_at(c, trains.train_at(ride, a)) - trains._round_at(c, trains.train_at(ride, b)), 2.0 * span) - 2.0 * float(c["h"])
	return minf(round_gap, trains._clear_ahead_all(ride, b, keep))


func _open() -> void:
	var at: Vector3 = main.ground(Vector3(OPEN.x, 0.0, OPEN.y)) + Vector3.UP * 0.2
	me.global_position = at
	var t0 := Time.get_ticks_msec()
	var calm := 0
	main.city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		_keep(at)
		calm = calm + 1 if _waiting() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	var waited := (Time.get_ticks_msec() - t0) / 1000.0
	var fill := Time.get_ticks_msec()
	while Time.get_ticks_msec() - fill < 5000:
		await get_tree().process_frame
		_keep(at)
	var sys: Node = preload("res://tools/step_systems.gd").new()
	sys.name = "StepSystems"
	add_child(sys)
	await get_tree().physics_frame
	sys.reset()
	var p0 := int(trains.apart_stats.get("pairs", 0)) if trains.get("apart_stats") != null else -1
	var h0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - h0 < HOLD * 1000.0:
		await get_tree().process_frame
		_keep(at)
	var ms := -1.0
	for r in sys.table():
		if r[0] == "trains.gd":
			ms = r[2] / 1000.0
	var nearest := INF
	var count := 0
	for ride: String in trains.circuits:
		for n in int(trains.circuits[ride]["n"]):
			count += 1
			nearest = minf(nearest, trains.lines.place_at(ride, trains.train_at(ride, n)["x"]).distance_to(me.global_position))
	var still := _waiting()
	var pairs := (int(trains.apart_stats.get("pairs", 0)) - p0) if p0 >= 0 else -1
	var per_step := float(pairs) / maxi(1, sys.step_ms.size())
	print("TRAIN_AHEAD: open at %s: squares waiting 0 after %.1f s (%d now), %d steps, the nearest of %d trains %.0f m" % [
		str(at.snapped(Vector3.ONE * 0.1)), waited, still, sys.step_ms.size(), count, nearest])
	print("TRAIN_AHEAD: open trains.gd %.3f ms a step (mean over %.0f s), whole step of scripts median %.2f ms" % [ms, HOLD, sys.median_ms()])
	if trains.get("apart_stats") != null:
		print("TRAIN_AHEAD: open room-ahead tests %s" % str(trains.apart_stats))
	remove_child(sys)
	sys.queue_free()
	# The verdict is on the work, which load does not move: room-ahead walks a step, fewer than one a train (every
	# train against every other was some 100 a step for ditch_line's 15). The ms is said, and held only to a loose
	# ceiling (--trainahead-ms, default 1.5: the Mac's 1.53 before the mend), since Mark's load moves it.
	_verdict("open", pairs >= 0 and per_step < float(count) and ms >= 0.0 and ms < _ceiling,
		"%.2f room-ahead walks a step (fewer than %d, one a train), trains.gd %.3f ms a step (under %.2f)" % [per_step, count, ms, _ceiling])


func _seen() -> void:
	var ride := ""
	for r: String in trains.circuits:
		if int(trains.circuits[r]["n"]) >= 3:
			ride = r
			break
	if ride == "":
		_verdict("seen", false, "no ride with three trains")
		return
	var c: Dictionary = trains.circuits[ride]
	var form: Dictionary = trains.lines.list[ride]["form"]
	var keep := float(form.get("keep_apart", 80.0))
	var behind := (HELD + 1) % int(c["n"])          # (train n's next ahead is n - 1)
	var bkey := "%s/%d" % [ride, behind]
	var hkey := "%s/%d" % [ride, HELD]
	_seen_pair = [ride, behind, HELD]
	me.global_position = Vector3(20000.0, 5.0, 20000.0)
	for i in 5:
		await get_tree().physics_frame
	# hold train HELD as it stands at a station, doors open
	var t0: float = trains.now()
	while trains.now() - t0 < SEEN_CAP:
		var at: Dictionary = trains.train_at(ride, HELD)
		if str(at["station"]) != "" and float(at.get("u", 99.0)) > 1.5 and float(at.get("u", 99.0)) < 3.0 and not trains.meets.has(hkey):
			break
		await get_tree().physics_frame
	trains.hold(ride, HELD)
	trains.meets[hkey] = {"why": "hold", "since": trains.now(), "dir": 0.0}
	var station := str(trains.train_at(ride, HELD)["station"])
	var s0: Dictionary = trains.apart_stats.duplicate()
	_seen_least = INF
	_seen_on = true
	var t1: float = trains.now()
	while trains.now() - t1 < SEEN_CAP and str(trains.meets.get(bkey, {}).get("why", "")) != "apart":
		await get_tree().physics_frame
	var held_apart := str(trains.meets.get(bkey, {}).get("why", "")) == "apart"
	var waited: float = trains.now() - t1
	for i in 30:                                # (half a second more, nobody near)
		await get_tree().physics_frame
	_seen_on = false
	var s1: Dictionary = trains.apart_stats.duplicate()
	var place: Vector3 = trains.lines.place_at(ride, trains.train_at(ride, behind)["x"])
	me.global_position = place + Vector3.UP * 3.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	var room := _room(ride, behind, HELD)
	var shown: bool = trains.shown.has(bkey) and trains.shown.has(hkey)
	# (in the world, every 2 m along both trains, as tools/train_apart.gd's "through": two trains side by side on the
	# two tracks are 3.6 m apart, one on the other's track nearer than WIDE)
	var cars_apart := INF
	if shown:
		var h := float(c["h"])
		var ab: Dictionary = trains.train_at(ride, behind)
		var ah: Dictionary = trains.train_at(ride, HELD)
		var x := float(ab["x"]) - h
		while x <= float(ab["x"]) + h + 0.01:
			var pb: Vector3 = trains.track_point(ride, ab["leg"], x)
			var y := float(ah["x"]) - h
			while y <= float(ah["x"]) + h + 0.01:
				cars_apart = minf(cars_apart, pb.distance_to(trains.track_point(ride, ah["leg"], y)))
				y += 2.0
			x += 2.0
	var car_len := WIDE
	print("TRAIN_AHEAD: seen %s train %d held at %s; train %d behind held to keep apart %s after %.1f s; far tests %d, skipped %d, near %d" % [
		ride, HELD, station, behind, held_apart, waited, int(s1["far"]) - int(s0["far"]), int(s1["far_skipped"]) - int(s0["far_skipped"]), int(s1["near"]) - int(s0["near"])])
	_verdict("seen", held_apart and _seen_least >= BAR * keep and room >= BAR * keep and shown and cars_apart >= car_len,
		"the least room while far %.1f m, as the player came %.1f m (at least %.0f); cars made %s, the trains' nearest points in the world %.1f m (at least %.1f)" % [
		_seen_least, room, BAR * keep, shown, cars_apart, car_len])
	trains._go(ride, HELD)
	trains._go(ride, behind)
	me.global_position = Vector3(20000.0, 5.0, 20000.0)
	for i in 5:
		await get_tree().physics_frame


func _same() -> void:
	var longest := 0.0
	for ride: String in trains.circuits:
		longest = maxf(longest, float(trains.circuits[ride]["period"]))
	var t0: float = trains.now()
	_same_on = true
	var steps := 0
	while trains.now() - t0 < longest + 1.0:
		await get_tree().physics_frame
		steps += 1
	_same_on = false
	_verdict("same", _same_n > 0 and _same_bad == 0, "next only against every train: %d of %d agree over %.0f s of the clock (a lap of the longest ride) in %d steps (%s)" % [
		_same_n - _same_bad, _same_n, trains.now() - t0, steps, _same_said if _same_bad > 0 else "all"])


func _keep(at: Vector3) -> void:
	if me.global_position.distance_to(at) > 3.0:
		me.global_position = at
		if "velocity" in me:
			me.velocity = Vector3.ZERO


func _waiting() -> int:
	var city: Node = main.city
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


func _verdict(what: String, ok: bool, text: String) -> void:
	print("TRAIN_AHEAD: %s %s: %s" % [what, "PASS" if ok else "FAIL", text])
	if not ok:
		failed.append(what)
