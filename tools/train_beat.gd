extends Node
## Check (item 500): a train looks for what is in its way every step only when a player is near it; the others on a beat.
##     -- --host --trainbeat --map=base:region
## Phase NEAR: the player is kept on a running train for SECS. Its looks are every step (looks_near ~ the steps).
## Phase FAR: the player is put 20 km away for SECS. No train looks every step; far looks are few against skipped.
## Made fault: --trainbeat-break (core/trains.gd takes every train for a near one): FAR fails. Ends TRAIN_BEAT: PASS or FAIL.

const SECS := 8.0
var main: Node
var trains: Node
var failed := 0
var _phase := ""
var _frames := 0
var _target := Vector3.ZERO


func _ready() -> void:
	name = "TrainBeatCheck"
	process_physics_priority = -200


func _physics_process(_d: float) -> void:
	if _phase == "" or main == null:
		return
	var me: Node3D = main.local_player()
	if _phase == "near":
		var ride: String = trains.circuits.keys()[0]
		var at: Dictionary = trains.train_at(ride, 0, trains.now())
		if absf(float(at["v"])) >= 0.3:
			_frames += 1
		me.global_position = trains.lines.place_at(ride, at["x"]) + Vector3.UP * 3.0
	else:
		me.global_position = Vector3(20000.0, 5.0, 20000.0)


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
		print("TRAIN_BEAT: FAIL (no lines: run with --map=base:region)")
		get_tree().quit(1)
		return
	await get_tree().create_timer(3.0).timeout
	var s0: Dictionary = trains.meet_stats.duplicate()
	_phase = "near"
	await get_tree().create_timer(SECS).timeout
	var s1: Dictionary = trains.meet_stats.duplicate()
	_phase = "far"
	await get_tree().create_timer(SECS).timeout
	var s2: Dictionary = trains.meet_stats.duplicate()
	_phase = ""
	var near_n := int(s1["looks_near"]) - int(s0["looks_near"])
	_check("NEAR: %d every-step looks over %d steps of the train at the player (at least that many)" % [near_n, _frames], _frames > 60 and near_n >= _frames)
	var far_n := int(s2["looks_far"]) - int(s1["looks_far"])
	var skip_n := int(s2["looks_far_skipped"]) - int(s1["looks_far_skipped"])
	var near_far := int(s2["looks_near"]) - int(s1["looks_near"])
	var share := float(far_n) / maxf(1.0, float(far_n + skip_n))
	_check("FAR: %d beat looks, %d skipped (%.0f%% looked), %d every-step looks (none)" % [far_n, skip_n, share * 100.0, near_far], far_n > 0 and skip_n > 0 and near_far == 0 and share <= 0.4)
	print("TRAIN_BEAT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(0 if failed == 0 else 1)


func _check(what: String, ok: bool) -> void:
	print("TRAIN_BEAT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
