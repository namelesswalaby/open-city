extends Node
## Check (item 464): what each script costs a physics step at fixed places on the game's map, headless.
##     -- --host --stepcost --map=base:region [--stepcost-at=downtown,yards,portal,country] [--stepcost-hold=S]
##        [--stepcost-ceiling=MS]
## At each place the player stands on foot; once nothing waits to be built the steps are timed for the hold
## (tools/step_systems.gd: every script's own band of the step), and it prints
##   STEPCOST: <place> steps=N median_ms=M mean_ms=A p90_ms=P worst_ms=W worst_in=<script> µs, ...
##   STEPCOST: <place>   <script> nodes=N mean_us=U
## The verdict: STEPCOST: PASS when downtown's median step of scripts is under the ceiling (ms; the Mac's
## figure in tools/sweep.json), FAIL otherwise. walaby's aim (item 464): comfortably under 6.5 ms.
## Also, item 464's 112 ms step: the idle bake (core/bake_ahead.gd) runs out of stamps during the tour, and its
## slowest piece in play must stay under BAKE_MOST: STEPCOST: <place> BAKE ... says it at each place.
## And the trains' gap ahead (core/trains.gd _skip_apart, item 464's mend) is the old metre walk's (_same_walk).
## Made faults: --stepcost-break (8 ms of waiting in every step: the ceiling must FAIL), --stepcost-break=index
## (the index written whole in play, as before), --stepcost-break=skip (the walk started two metres late).
## --stepcost-break=band (three new kinds of node half way through the timing) must still PASS: that one step is left out.

const PLACES := {
	"downtown": Vector2(0.0, 0.0),
	"yards": Vector2(-800.0, -300.0),
	"portal": Vector2(-220.6, 41.8),       # walaby's 70 to 474 ms single steps, beside items 460 and 461's portal
	"country": Vector2(-120.0, -1050.0),   # item 348's country (tools/cost_tour.gd's hover)
	"oxgate": Vector2(-7262.0, 7962.0),    # Main and Sixth, Oxgate (tools/body_shapes.gd CORNER; only when asked: --stepcost-at=oxgate)
	"spawn": Vector2(-201.0, -558.0),      # perf/overnight: region.json's start, where a player first stands (only when asked: --stepcost-at=spawn)
}
const WAIT_CAP_MS := 90000

var main: Node
var city: Node
var me: Node3D
var sys: Node
var _hold := 20.0
var _ceiling := 6.5
var _at: Array = ["downtown", "yards", "portal", "country"]
var _break := false
var _trains_most := 1.5          # ms: --stepcost-trains=MS, the trains' band at downtown (core/trains.gd: 1.93 before item 464, 1.20 after, on the Mac)
var _trains_down := -1.0
var _odd := 0                    # the most steps left out at one stop (tools/step_systems.gd, odd)
var _woken := false              # the lag recorder has been asked for its look
const ODD_MOST := 12             # of about 1,200 at a stop
var _bake_most := 0.0            # the idle bake's slowest piece in play (core/bake_ahead.gd idle_most), ms
var _bake_done := false          # its stamps ran out in this run (the moment the index was written whole, before item 464)
const BAKE_MOST := 40.0          # ms: the idle bake's slowest piece may not pass this (112 ms was the index written whole)


class Waste extends Node:
	func _physics_process(_d: float) -> void:
		var t0 := Time.get_ticks_usec()
		while Time.get_ticks_usec() - t0 < 8000:
			pass


## --stepcost-break=two: the lag recorder is not kept quiet, and its copy of the timer spoils ours.
## --stepcost-break=band: three kinds of node nobody had before turn up together in the middle of the timing
## (one alone only moves a frame's time from one script to another; with two or more, a mark's clock is still 0)
class Late extends Node3D:
	func _physics_process(_d: float) -> void:
		pass


class LateFlat extends Node2D:
	func _physics_process(_d: float) -> void:
		pass


class LateTimer extends Timer:
	func _physics_process(_d: float) -> void:
		pass


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--stepcost-hold="):
			_hold = float(a.get_slice("=", 1))
		elif a.begins_with("--stepcost-ceiling="):
			_ceiling = float(a.get_slice("=", 1))
		elif a.begins_with("--stepcost-at="):
			_at = Array(a.get_slice("=", 1).split(","))
		elif a.begins_with("--stepcost-trains="):
			_trains_most = float(a.get_slice("=", 1))
		elif a == "--stepcost-break":
			_break = true
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Engine.max_fps = 60
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	if _break:
		var w := Waste.new()
		w.name = "StepCostWaste"
		add_child(w)
	print("STEPCOST: map %s, version %s, hold %.0f s, ceiling %.1f ms at downtown" % [main.map_id, ProjectSettings.get_setting("application/config/version"), _hold, _ceiling])
	# The game's lag recorder starts a copy of the same timer after a slow second (item 483). Two copies give each other's
	# marks new places in the step: every clock of both is out of order from then on, long after the second has gone.
	var rec: Node = main.lag_recorder
	if not "--stepcost-break=two" in OS.get_cmdline_user_args():
		rec.break_top = true
		if rec._top_sys != null:
			rec._look_end(Time.get_ticks_usec())
	sys = preload("res://tools/step_systems.gd").new()
	sys.name = "StepSystems"
	add_child(sys)
	var down := -1.0
	for place in _at:
		var med := await _place(str(place))
		if place == "downtown":
			down = med
	await _stamps_out()
	var same := _same_walk()
	var why: Array = []              # (every reason it fails, so one run with every made fault shows each)
	if not same:
		why.append("the trains' gap ahead is not what the metre walk gives")
	if _odd > ODD_MOST:
		why.append("%d steps at one stop had clocks out of order, over %d" % [_odd, ODD_MOST])
	if _trains_down < 0.0:
		why.append("the trains' step at downtown was not measured")
	elif _trains_down > _trains_most:
		why.append("the trains' step at downtown %.2f ms, over %.2f" % [_trains_down, _trains_most])
	if not _bake_done:
		why.append("the idle bake's stamps did not run out in the tour: its slowest piece is not tested")
	elif _bake_most > BAKE_MOST:
		why.append("the idle bake's slowest piece %.1f ms, over %.0f" % [_bake_most, BAKE_MOST])
	if down < 0.0:
		why.append("downtown not measured")
	elif down >= _ceiling:
		why.append("downtown's median step of scripts %.2f ms, not under %.1f" % [down, _ceiling])
	if why.is_empty():
		print("STEPCOST: PASS (downtown's median step of scripts %.2f ms, under %.1f; the trains' %.2f ms; the idle bake's slowest piece %.1f ms)" % [down, _ceiling, _trains_down, _bake_most])
	else:
		print("STEPCOST: FAIL (%s)" % "; ".join(why))
	main.quit_quietly()


## The map has grown past what the stops give the idle bake from an empty folder (5,634 of 6,003 stamps, on
## the Mac): stand on until they have run out, so that its slowest piece, the index's writing, is measured.
## It counts as played: the same idle bake, the same ceiling. Not out by OUT_MOST, the verdict still fails.
const OUT_MOST := 90000          # ms
func _stamps_out() -> void:
	var b = city.bake_ahead
	if b == null:
		return
	var t0 := Time.get_ticks_msec()
	var at0: int = b.at
	while b.stage == "stamps" and Time.get_ticks_msec() - t0 < OUT_MOST:
		await get_tree().process_frame
	for i in 120:                  # (the index is written once they are out)
		await get_tree().process_frame
	_bake_most = maxf(_bake_most, float(b.stats["idle_most"]))
	if b.stage == "idle":
		_bake_done = true
	print("STEPCOST: STAMPS stood on %.1f s for the last %d: stage=%s idle_most=%.1f at %s" % [(Time.get_ticks_msec() - t0) / 1000.0, b.every.size() - at0, b.stage, b.stats["idle_most"], b.stats.get("idle_most_at", "")])


func _place(place: String) -> float:
	var xz: Vector2 = PLACES[place]
	var at: Vector3 = main.ground(Vector3(xz.x, 0.0, xz.y)) + Vector3.UP * 0.2
	var keep := func():
		if me.global_position.distance_to(at) > 3.0:
			me.global_position = at
			if "velocity" in me:
				me.velocity = Vector3.ZERO
	me.global_position = at
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		keep.call()
		calm = calm + 1 if _waiting() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	# the street fills (ambient.gd keeps its people and cars every half second) before the timing
	var fill := Time.get_ticks_msec()
	while Time.get_ticks_msec() - fill < 8000:
		await get_tree().process_frame
		keep.call()
	sys.reset()
	var h0 := Time.get_ticks_msec()
	var late := "--stepcost-break=band" in OS.get_cmdline_user_args()
	while Time.get_ticks_msec() - h0 < _hold * 1000.0:
		await get_tree().process_frame
		keep.call()
		if not _woken and Time.get_ticks_msec() - h0 > _hold * 250.0:      # (every run asks the recorder for its look once, as a slow second would: it must stay quiet)
			_woken = true
			main.lag_recorder._top_next = 0
			main.lag_recorder._look_start(Time.get_ticks_usec())
		if late and Time.get_ticks_msec() - h0 > _hold * 500.0:
			late = false
			for kind in [Late, LateFlat, LateTimer]:
				add_child(kind.new())
	var s: Array = sys.step_ms.duplicate()
	s.sort()
	var n := s.size()
	var mean := 0.0
	for v in s:
		mean += v
	mean /= maxi(1, n)
	var worst_parts: Dictionary = sys.worst["parts"]
	var wk: Array = worst_parts.keys()
	wk.sort_custom(func(a, b): return worst_parts[a] > worst_parts[b])
	var wsaid: Array = []
	for k in wk.slice(0, 3):
		wsaid.append("%s %d" % [k, worst_parts[k]])
	print("STEPCOST: %s steps=%d median_ms=%.2f mean_ms=%.2f p90_ms=%.2f worst_ms=%.1f worst_in=%s waited_s=%.1f at=%s" % [
		place, n, sys.median_ms(), mean, s[int(n * 0.9)] if n > 0 else 0.0, sys.worst["ms"], ", ".join(wsaid),
		(h0 - t0) / 1000.0 - 8.0, str(at.snapped(Vector3.ONE * 0.1))])
	_odd = maxi(_odd, sys.odd)
	if sys.odd > 0:
		print("STEPCOST: %s steps left out, their clocks out of order: %d, the longest %.1f ms in all" % [place, sys.odd, sys.odd_ms])
	for r in sys.table():
		if place == "downtown" and r[0] == "trains.gd":
			_trains_down = r[2] / 1000.0
		if r[2] >= 20.0:
			print("STEPCOST: %s   %s nodes=%d mean_us=%.0f" % [place, r[0], r[1], r[2]])
	if city.bake_ahead != null:
		var bs: Dictionary = city.bake_ahead.stats
		_bake_most = maxf(_bake_most, float(bs["idle_most"]))
		if city.bake_ahead.stage == "idle":
			_bake_done = true
		print("STEPCOST: BAKE stage=%s every=%d at=%d idle_most=%.1f at %s idle_ms=%.0f pieces=%d" % [city.bake_ahead.stage, city.bake_ahead.every.size(), city.bake_ahead.at, bs["idle_most"], bs["idle_most_at"], bs["idle_ms"], bs["idle_pieces"]])
		bs["idle_most"] = 0.0
	return sys.median_ms()


## Item 464's mend: core/trains.gd's _clear_between starts its metre walk where it would first find the
## other train's track (_skip_apart). Its answer must be the old walk's, to a millimetre, for any two trains:
## SAMPLES pairs a circuit, placed near each other (within the look and a train's length), every leg pairing.
const SAMPLES := 4000
func _same_walk() -> bool:
	var tr: Node = main.trains
	var rng := RandomNumberGenerator.new()
	rng.seed = 464
	var n := 0
	var bad := 0
	var said := ""
	var t0 := Time.get_ticks_usec()
	var t_new := 0
	var t_old := 0
	var was: bool = tr.break_walk
	for line in tr.circuits:
		var c: Dictionary = tr.circuits[line]
		var h := float(c["h"])
		for i in SAMPLES:
			var look := rng.randf_range(0.0, 120.0)
			var a := {"leg": "out" if rng.randf() < 0.5 else "back", "x": rng.randf_range(float(c["a0"]), float(c["a1"]))}
			var b := {"leg": "out" if rng.randf() < 0.5 else "back", "x": float(a["x"]) + rng.randf_range(-look - 2.0 * h, look + 2.0 * h)}
			tr.break_walk = false
			var u := Time.get_ticks_usec()
			var got: float = tr._clear_between(c, a, b, look)
			t_new += Time.get_ticks_usec() - u
			tr.break_walk = true
			u = Time.get_ticks_usec()
			var old: float = tr._clear_between(c, a, b, look)
			t_old += Time.get_ticks_usec() - u
			n += 1
			if not (got == old or absf(got - old) < 0.001):
				bad += 1
				if said == "":
					said = "%s %s at %.2f, %s at %.2f, look %.1f: %.3f, the walk %.3f" % [line, a["leg"], a["x"], b["leg"], b["x"], look, got, old]
	tr.break_walk = was
	print("STEPCOST: same gap ahead as the metre walk %d of %d (%s); %.1f µs a pair against %.1f (%.0f ms)" % [n - bad, n, said if bad > 0 else "all", float(t_new) / maxi(1, n), float(t_old) / maxi(1, n), (Time.get_ticks_usec() - t0) / 1000.0])
	return n > 0 and bad == 0


func _waiting() -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()
