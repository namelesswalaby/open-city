extends Node
## Check: item 790, a freight train on open ground that stops across a road (core/freight.gd).
## Both copies:
##     host:  -- --host --freight [--port=N]
##     guest: -- --join=127.0.0.1 --freight --player-secret=freight-guest [--port=N]
## A test place of its own: a flat slab of ground 300 m up over the city's middle (nothing of the
## map's touches it), a track of 680 m with a bend on it, a road across it 60 m behind the stop.
## The host places the line (mods/base/freight/freight.json) when the guest is in, timed so the
## train is 45 s from its stand, and shares it; the guest places the same.
##   T1 three round trips worked out every 0.05 s: every car's middle within 1 m of the track,
##      the nose standing within 1 m of its stop each way for the kind's dwell, no jump.
##   R1 the host's real bodies, as the train comes in and stands: each where the clock says
##      (0.05 m), the nose within 1 m of the stop.
##   X1 the crossing shuts (the signal crossing_changed) at least 15 s before the nose is on it,
##      is shut while the train stands across it, and opens after the tail has gone (X2).
##   C1 the host walks up beside the fourth car and climbs on: aboard it.
##   C2 it rides: 20 s after the train goes it is still aboard, 30 m and more from where it climbed.
##   H1 the guest, stood on the track ahead of the standing engine, is struck when it goes, and
##      pushed off the track on its own machine.
##   G1 the guest sees the same: its engine (its own bodies) within 0.3 m of the host's for the
##      same clock time, its crossing shut and open within 0.5 s of the host's, and the host
##      drawn aboard the car on the guest's machine.
## Breaks: `--freight-break=stop` (on both: the train stands 6 m past its stop): T1 and R1 FAIL;
## `--freight-break=guest` (the guest's train on its own clock): G1 FAILs;
## `--freight-break=invert` (the guest's crossing says shut for open and open for shut, on the right times): G1 FAILs.
## G1's crossing: each change on both machines the same crossing and state, shut then open, nothing more.
## Exits 1 on a FAIL.

const Aboard := preload("res://core/aboard.gd")
const LINE := "test_freight"
const Y := 300.0
const CHECKS := 8
const LEAD := 45.0

var main: Node
var fr: Node
var me: Node3D
var failed := 0
var checks := 0
var report := {}
var host_x := []            # [[clock, shut]] the host's crossing changes
var guest_x := []
var _slab: StaticBody3D


func run(m: Node) -> void:
	main = m
	fr = main.freight
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	fr.crossing_changed.connect(func(c, s): (host_x if multiplayer.is_server() else guest_x).append([main.trains.now(), s, c]))      # (the shared clock: the guest's fault is in fr.now())
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _def(offset: float) -> Dictionary:
	return {"name": LINE, "kind": "base:freight", "offset": offset,
		"track": [[0.0, Y, -350.0], [0.0, Y, 0.0], [60.0, Y, 330.0]],
		"stop": 380.0, "stop_back": 250.0,
		"crossings": [{"name": "test_road", "at": 320.0, "half": 5.0}]}


func _ground() -> void:
	_slab = StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(200.0, 2.0, 760.0)
	shape.shape = b
	_slab.add_child(shape)
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = b.size
	mi.mesh = mesh
	_slab.add_child(mi)
	_slab.position = Vector3(30.0, Y - 1.0, -10.0)
	main.add_child(_slab)


func _place_me(at: Vector3, face: Vector3 = Vector3.ZERO) -> void:
	me.global_position = at
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO
	if face != Vector3.ZERO:
		me.rotation.y = atan2(-face.x, -face.z)


func _stand_at() -> float:            # the trains' clock time the out leg's stand begins
	var line: Dictionary = fr.lines[LINE]
	return float(line["offset"]) + float(fr.stands(LINE)[0][1])


func _until_clock(t: float) -> void:
	while fr.now() < t:
		await get_tree().physics_frame


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	_ground()
	_place_me(Vector3(25.0, Y + 1.0, 0.0))
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_check(false, "a guest joins (none after %.0f s)" % waited)
		_end()
		return
	await get_tree().create_timer(6.0).timeout       # (its clock settles)
	var why: String = fr.place(_def(0.0))
	if why != "":
		_check(false, "T1 the line is placed (%s)" % why)
		_end()
		return
	var line: Dictionary = fr.lines[LINE]
	line["offset"] = fr.now() + LEAD - float(fr.stands(LINE)[0][1])
	Net.share("fr_place", _def(float(line["offset"])))
	_three_trips()
	var ts := _stand_at()
	var stop := float(_def(0.0)["stop"])
	var cross := 320.0
	# R1: the bodies as it comes in and stands
	var worst := 0.0
	var nose_err := INF
	var nose_cross_t := INF
	var missed := 0
	while fr.now() < ts + 3.0:
		await get_tree().physics_frame
		var at: Dictionary = fr.train_at(LINE, fr.posed_t)
		if float(at["head"]) >= cross - 5.0 and nose_cross_t == INF:
			nose_cross_t = fr.posed_t
		var bodies: Array = fr.shown.get(LINE, [])
		if bodies.is_empty():
			missed += 1
			if missed > 3:
				worst = INF
			continue
		for k in bodies.size():
			worst = maxf(worst, (bodies[k] as Node3D).global_position.distance_to(fr.part_transform(LINE, at, k).origin))
		if at["kind"] == "dwell":
			nose_err = absf(_nose_along(bodies[0]) - stop)
	_check(worst < 0.05 and nose_err < 1.0, "R1 the host's bodies where the clock says (worst %.3f m) and the nose %.2f m from its stop" % [worst, nose_err])
	var shut_at := INF
	for e: Array in host_x:
		if e[1] and shut_at == INF:
			shut_at = e[0]
	# C1: walk up beside the fourth car and climb on
	var car: Node3D = fr.shown[LINE][3]
	var side: Vector3 = car.global_basis.x
	_place_me(car.global_transform * Vector3(2.1, 0.05, 6.4), -side)      # (beside the deck at its back end, clear of the load)
	await get_tree().create_timer(0.6).timeout
	var climbed: bool = me.try_climb()
	await get_tree().create_timer(2.0).timeout
	_check(climbed and str(me.get("aboard")) == str(car.name), "C1 the host climbed onto %s (a climb found %s, aboard '%s')" % [car.name, climbed, me.get("aboard")])
	var from := me.global_position
	# the guest stands on the track ahead; the train goes at ts + dwell
	var go := ts + float(line["kind"]["dwell"])
	var struck0: int = fr.stats["struck"]
	await _until_clock(go + 20.0)
	var moved := me.global_position.distance_to(from)
	_check(str(me.get("aboard")) == str(car.name) and moved > 30.0 and Aboard.reach(car, me.global_position) < 0.3, "C2 the host rode it: aboard '%s', %.1f m from where it climbed on, %.2f m outside the car" % [me.get("aboard"), moved, Aboard.reach(car, me.global_position)])
	var struck: int = fr.stats["struck"] - struck0
	# X1, X2: the crossing
	var open_at := INF
	await _until_clock(go + 40.0)
	for e: Array in host_x:
		if not e[1]:
			open_at = e[0]
	_check(shut_at < nose_cross_t - 15.0 and fr.occupied(LINE, cross, 5.0, ts + 10.0), "X1 the crossing shut %.1f s before the nose was on it (%.1f s after the stand: occupied)" % [nose_cross_t - shut_at, 10.0])
	var tail_gone := INF
	var t := go
	while t < go + 60.0:
		if not fr.occupied(LINE, cross, 5.0, t):
			tail_gone = t
			break
		t += 0.05
	_check(open_at > tail_gone and open_at < tail_gone + float(line["kind"]["after"]) + 0.6, "X2 the crossing opened %.1f s after the tail had gone" % [open_at - tail_gone])
	await _until(func(): return report.has("end"), 20.0)
	_check(struck >= 1 and bool(report.get("pushed", false)), "H1 the guest struck by the train going (%d struck), pushed %.1f m on its machine" % [struck, float(report.get("pushed_m", 0.0))])
	# the crossing's changes on both machines, one by one: the same crossing, the same state, shut then open
	# (Codex, Crucible row 598: the times alone passed an inverted, an always-open and an always-shut guest)
	var gx: Array = report.get("x", [])
	var g_cross := _crossing_gap(host_x, gx)
	var g_eng := 0.0
	for s: Array in report.get("eng", []):
		g_eng = maxf(g_eng, (s[1] as Vector3).distance_to(fr.part_transform(LINE, fr.train_at(LINE, float(s[0])), 0).origin))
	if report.get("eng", []).is_empty():
		g_eng = INF
	_check(g_eng < 0.3 and g_cross < 0.5 and float(report.get("host_in", INF)) < 0.5, "G1 the guest's engine within %.3f m of the host's, its crossing shut then open within %.2f s (the guest's %s, the host's %s), the host drawn %.2f m from the car on the guest's" % [g_eng, g_cross, _seq(gx), _seq(host_x), float(report.get("host_in", INF))])
	_end()


## The largest gap in seconds between the host's crossing changes and the guest's; INF unless both are exactly
## the test road shutting and then opening, the same crossing and the same state at each change.
func _crossing_gap(host: Array, guest: Array) -> float:
	var want := [["test_road", true], ["test_road", false]]
	if host.size() != want.size() or guest.size() != want.size():
		return INF
	var gap := 0.0
	for i in want.size():
		var h: Array = host[i]
		var g: Array = guest[i]
		if h.size() < 3 or g.size() < 3 or str(h[2]) != want[i][0] or str(g[2]) != want[i][0] or bool(h[1]) != want[i][1] or bool(g[1]) != want[i][1]:
			return INF
		gap = maxf(gap, absf(float(g[0]) - float(h[0])))
	return gap


func _seq(x: Array) -> String:
	var out := []
	for e: Array in x:
		out.append("%s %s" % [e[2] if e.size() > 2 else "?", "shut" if e[1] else "open"])
	return "[" + ", ".join(out) + "]"


func _nose_along(engine: Node3D) -> float:
	var l := float(fr.lines[LINE]["kind"]["engine"]["length"])
	var nose: Vector3 = engine.global_transform * Vector3(0, 0, -l / 2.0)
	return fr.off_track(LINE, nose).y


## T1: three round trips by the clock, every 0.05 s.
func _three_trips() -> void:
	var line: Dictionary = fr.lines[LINE]
	var off := float(line["offset"])
	var period := float(line["period"])
	var d := _def(0.0)
	var worst := 0.0
	var jump := 0.0
	var stand_err := 0.0
	var stands := 0
	var stood := {}
	var last := NAN
	var t := 0.0
	var vmax := float(line["kind"]["speed"])
	while t < period * 3.0:
		var at: Dictionary = fr.train_at(LINE, off + t)
		if at["kind"] != "away":
			for k in line["parts"].size():
				var o: Vector3 = fr.part_transform(LINE, at, k).origin
				var s: Array = fr.part_span(LINE, at, k)
				if float(s[0]) > 0.0 and float(s[0]) < float(line["len"]):        # (on the drawn track)
					worst = maxf(worst, fr.off_track(LINE, o).x)
			if not is_nan(last):
				jump = maxf(jump, absf(float(at["head"]) - last) - vmax * 0.05)
			last = float(at["head"])
			if at["kind"] == "dwell":
				var want := float(d["stop"]) if at["leg"] == "out" else float(d["stop_back"])
				var eng: Transform3D = fr.part_transform(LINE, at, 0)
				var nose: Vector3 = eng * Vector3(0, 0, -float(line["kind"]["engine"]["length"]) / 2.0)
				stand_err = maxf(stand_err, absf(fr.off_track(LINE, nose).y - want))
				var key := "%d/%s" % [int(t / period), at["leg"]]
				if not stood.has(key):
					stood[key] = 0.0
					stands += 1
				stood[key] += 0.05
		else:
			last = NAN
		t += 0.05
	var dw := float(line["kind"]["dwell"])
	var dwell_ok := true
	for key: String in stood:
		dwell_ok = dwell_ok and absf(float(stood[key]) - dw) < 0.2
	_check(worst < 1.0 and stand_err < 1.0 and stands == 6 and dwell_ok and jump < 0.05, "T1 three round trips (%.0f s each): cars within %.2f m of the track, %d stands, the nose %.2f m from its stop, each %.0f s, no jump (%.3f m)" % [period, worst, stands, stand_err, dw, jump])


@rpc("any_peer", "reliable")
func _report(data: Dictionary) -> void:
	report = data


# --- the guest ---

func _guest() -> void:
	_ground()
	_place_me(Vector3(-25.0, Y + 1.0, 0.0))
	while not Net.shared.has("fr_place"):
		await get_tree().physics_frame
	fr.place(Net.shared["fr_place"])
	var ts := _stand_at()
	var eng: Array = []
	var hp: Node3D = null
	for p in main.players.get_children():
		if p != me:
			hp = p
	while fr.now() < ts + 8.0:
		await get_tree().physics_frame
		var bodies: Array = fr.shown.get(LINE, [])
		if not bodies.is_empty() and Engine.get_physics_frames() % 15 == 0:
			eng.append([fr.posed_shared, (bodies[0] as Node3D).global_position])
	# stand on the track 3 m ahead of the standing engine (its nose at the stop)
	var line: Dictionary = fr.lines[LINE]
	var go := ts + float(line["kind"]["dwell"])
	await _until_clock(go - 5.0)
	var host_in := INF
	var car: Node3D = fr.shown[LINE][3]
	if hp != null:
		host_in = Aboard.reach(car, hp.global_position)
	var ahead: Vector3 = fr.track_point(LINE, float(_def(0.0)["stop"]) + 3.0)
	_place_me(ahead + Vector3.UP * 1.0)
	await _until_clock(go + 12.0)
	var pushed_m := Vector2(me.global_position.x - ahead.x, me.global_position.z - ahead.z).length()
	if hp != null:
		host_in = maxf(host_in, Aboard.reach(car, hp.global_position))
	var bodies: Array = fr.shown.get(LINE, [])
	for i in 60:
		await get_tree().physics_frame
		if not bodies.is_empty() and i % 10 == 0:
			eng.append([fr.posed_shared, (bodies[0] as Node3D).global_position])
	await _until_clock(go + 42.0)
	var x: Array = []
	for e: Array in guest_x:
		x.append([e[0], e[1], e[2]])
	_report.rpc_id(1, {"end": true, "eng": eng, "x": x, "pushed": pushed_m > 2.0, "pushed_m": pushed_m, "host_in": host_in})
	await get_tree().create_timer(30.0).timeout


# --- both ---

func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: freight, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("FREIGHT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await get_tree().create_timer(0.5).timeout
	get_tree().quit(0 if failed == 0 else 1)
