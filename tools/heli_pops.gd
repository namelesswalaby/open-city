extends Node
## Check (item 290; walaby, 2026-12-08, playing on the PC: "when flying the helicopter, there is a
## popping sound").
##     -- --host --helipops --port=24651          (no window needed: the dummy audio driver mixes)
##     ... --helipops-wav=DIR                     where to write what was recorded, one 16-bit stereo
##                                                file a source (by default .test/check/helipops_*.wav)
##     ... --helipops-break                       the radio's hard cuts put back (core/radio.gd hard_cuts:
##                                                every seek, start, stop and change at once): must FAIL
##     ... --helipops-break=engine                the engine's loop restarted from a new place every
##                                                half second: must FAIL
##     ... --helipops-break=seam                  loops played end to end with no frames past their
##                                                ends (core/car_sound.gd plain_loops): must FAIL
## Three things are recorded through a whole flight, each with an AudioEffectCapture: what reaches
## the listener (the Master bus), the radio alone (the Radio bus) and the engines alone (the Cars
## bus). Each is judged on its own, because in the mix the turbine's noise hides a click in the
## music that is plain on the radio's own bus (and in a quieter moment of the flight).
## The flight: on the pad with the radio on, the engine started with N, a climb on Space, a hover,
## forward on W, turns on A and D, back on S, the radio off and on again, down on Ctrl, the engine off.
## Twice the radio's clock is moved on a second (as when the sound card's clock and the game's run
## apart, or a guest is told the time), so the radio has to seek back onto its broadcast; under the
## dummy driver it drifts too, and seeks every few seconds on its own (item 290's finding).
## A click is broadband: it shows in the second difference of the waveform, x[n] - 2x[n-1] + x[n-2],
## which music and a low engine loop keep small. A pop is a second difference of at least D2_MIN
## (full scale 1.0) and at least RATIO times the RMS second difference of the LOOK samples on either
## side of it (the larger), on the source's mono sum: a jump stands alone, the attack of a drum is
## followed by more of the same. Parts, each one HELIPOPS line:
##   P1 heard      every recording is long enough and nothing was lost (frames a capture dropped)
##   P2 engine     the engine voice was playing in the air
##   P3 pops       no pop in any of the three (each found is listed with its time and phase)
## Ends HELIPOPS: PASS or HELIPOPS: FAIL (n).

const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0
var station_id := "base:claude_radio"
const SOURCES := {"heard": "Master", "radio": "Radio", "engine": "Cars"}
const D2_MIN := 0.01
const RATIO := 12.0
const LOOK := 256

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _caps: Dictionary = {}        # source -> [AudioEffectCapture, bus index]
var _recs: Dictionary = {}        # source -> [PackedVector2Array chunks] (joined in _judge)
var _counts: Dictionary = {}      # source -> frames recorded
var _phases: Array = []           # [frame it began at (of "heard"), name]
var _lost := 0
var _engine_heard := false
var _break := false
var _events := ""


func run(m: Node) -> void:
	main = m
	if main.radio.stations.has("namelesswalaby:after_five"):
		station_id = "namelesswalaby:after_five"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:
		me.make_view()
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var args := OS.get_cmdline_user_args()
	_break = "--helipops-break=engine" in args
	if "--helipops-break" in args:
		main.radio.hard_cuts = true
	if "--helipops-break=seam" in args:
		main.car_sound.plain_loops = true
		main.car_sound._find_sets()
	for src: String in SOURCES:
		var b := AudioServer.get_bus_index(SOURCES[src])
		if b < 0:
			_check("P0 there is a bus %s" % SOURCES[src], false)
			continue
		var cap := AudioEffectCapture.new()
		cap.buffer_length = 2.0
		AudioServer.add_bus_effect(b, cap)
		_caps[src] = [cap, b]
		_recs[src] = []
		_counts[src] = 0
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(2.0)
	await _flight()
	for src in _caps:
		var b: int = _caps[src][1]
		for i in AudioServer.get_bus_effect_count(b):
			if AudioServer.get_bus_effect(b, i) == _caps[src][0]:
				AudioServer.remove_bus_effect(b, i)
				break
	_judge()
	print("HELIPOPS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("HELIPOPS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _key(code: Key, down: bool, echo := false) -> void:
	var k := InputEventKey.new()
	k.physical_keycode = code
	k.keycode = code
	k.pressed = down
	k.echo = echo
	Input.parse_input_event(k)


## Waits `seconds` of physics, recording all the while; `hold` is a key held down throughout.
func _wait(seconds: float, hold: Key = KEY_NONE) -> void:
	var t := 0.0
	while t < seconds:
		if hold != KEY_NONE:
			_key(hold, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		_take()
	if hold != KEY_NONE:
		_key(hold, false)
		await get_tree().physics_frame
		_take()


func _heard_at() -> int:
	return int(_counts.get("heard", 0))


func _take() -> void:
	for src in _caps:
		var cap: AudioEffectCapture = _caps[src][0]
		var got := cap.get_frames_available()
		if got > 0:
			(_recs[src] as Array).append(cap.get_buffer(got))
			_counts[src] = int(_counts[src]) + got
		_lost = maxi(_lost, cap.get_discarded_frames())
	if is_instance_valid(craft) and craft.global_position.y > 3.0 and bool(main.car_sound.voice_of(craft).get("engine", false)):
		_engine_heard = true
	# What started, so a pop can be put down to it: engine voices, crashes, radio starts and seeks.
	var now := "engine starts %d, crashes %d, radio starts %d, seeks %d" % [int(main.car_sound.stats["starts"]), int(main.car_sound.stats["crashes"]), int(main.radio.stats["starts"]), int(main.radio.stats["seeks"])]
	if now != _events:
		_events = now
		print("HELIPOPS at %.3f s (%s): %s" % [_heard_at() / AudioServer.get_mix_rate(), _phase_at(_heard_at()), now])
	if _break and is_instance_valid(craft) and Engine.get_physics_frames() % 30 == 0:
		# BREAK (=engine): the engine's loop started again from a new place every half second (a voice
		# restarted instead of left playing, as a loop that is stopped and played).
		for v in main.car_sound._voices:
			if v["car"] == craft and v["engine"].playing:
				v["engine"].play(randf() * v["engine"].stream.get_length())


func _phase(what: String) -> void:
	_take()
	_phases.append([_heard_at(), what])


func _flight() -> void:
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", "base:helicopter", Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	craft = main.find_entity("base:helicopter", where, 6.0)
	if craft == null:
		_check("P0 a helicopter is spawned", false)
		return
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	main.radio.tune(craft, station_id)
	for src in _caps:
		(_caps[src][0] as AudioEffectCapture).clear_buffer()
		_recs[src] = []
		_counts[src] = 0
	_phase("on the pad, radio on")
	await _wait(2.0)
	_phase("engine started (N)")
	_key(KEY_N, true)
	await _wait(0.1)
	_key(KEY_N, false)
	await _wait(5.0)
	_phase("climb (Space)")
	await _wait(7.0, KEY_SPACE)
	_phase("hover")
	await _wait(2.0)
	_phase("forward (W)")
	await _wait(4.0, KEY_W)
	_phase("turn left (A)")
	await _wait(3.0, KEY_A)
	_phase("the radio's clock jumps a second")
	main.radio._base += 1.0
	await _wait(1.0)
	_phase("turn right (D)")
	await _wait(3.0, KEY_D)
	_phase("back (S)")
	await _wait(2.0, KEY_S)
	_phase("radio off")
	main.radio.tune(craft, "")
	await _wait(2.0)
	_phase("radio on")
	main.radio.tune(craft, station_id)
	await _wait(3.0)
	_phase("the radio's clock jumps a second again")
	main.radio._base += 1.0
	await _wait(1.0)
	_phase("climb again (Space)")
	await _wait(2.0, KEY_SPACE)
	_phase("down (Ctrl)")
	await _wait(3.0, KEY_CTRL)
	_phase("engine off (N)")
	_key(KEY_N, true)
	await _wait(0.1)
	_key(KEY_N, false)
	await _wait(3.0)
	_phase("end")
	if is_instance_valid(craft):
		if craft.driver_id != 0:
			craft.rpc_id(1, "request_exit")
		await _wait(0.5)


func _phase_at(frame: int) -> String:
	var name := ""
	for p in _phases:
		if int(p[0]) <= frame:
			name = str(p[1])
	return name


func _judge() -> void:
	var rate := AudioServer.get_mix_rate()
	var shortest := INF
	for src in _recs:
		var joined := PackedVector2Array()
		for chunk: PackedVector2Array in _recs[src]:
			joined.append_array(chunk)
		_recs[src] = joined
		shortest = minf(shortest, (_recs[src] as PackedVector2Array).size() / rate)
	_check("P1 heard: %d recordings, the shortest %.1f s at %d Hz, %d frames lost by the captures" % [_recs.size(), shortest, int(rate), _lost], _recs.size() == SOURCES.size() and shortest > 30.0 and _lost == 0)
	var eng: AudioStream = main.car_sound.sets.get("base:helicopter", {}).get("engine")
	var how := "none"
	if eng is AudioStreamWAV:
		how = "%s, %d Hz, loop %d to %d of %d frames" % [["8-bit", "16-bit", "IMA ADPCM", "QOA"][eng.format], eng.mix_rate, eng.loop_begin, eng.loop_end, int(round(eng.get_length() * eng.mix_rate))]
	_check("P2 the engine voice was playing in the air (its loop: %s)" % how, _engine_heard)
	var dir := ProjectSettings.globalize_path("res://.test/check")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--helipops-wav="):
			dir = a.substr(15)
	DirAccess.make_dir_recursive_absolute(dir)
	var pops: Array = []
	var notes: Array = []
	for src: String in _recs:
		var rec: PackedVector2Array = _recs[src]
		_write_wav(dir.path_join("helipops_%s.wav" % src), rec, int(rate))
		var found := _pops(rec, rate)
		var worst: float = found["worst"]
		notes.append("%s %d (worst ratio %.1f)" % [src, found["pops"].size(), worst])
		for p in found["pops"]:
			pops.append([src] + p)
	pops.sort_custom(func(a, b): return a[1] < b[1])
	for p in pops.slice(0, 24):
		print("HELIPOPS pop in %s at %.3f s (%s): a second difference of %.3f, %.0f times those before it" % [p[0], p[1] / rate, _phase_at(int(p[1])), p[2], p[3]])
	_check("P3 no pop in the flight: %s (a second difference of %.3f or more and %.0f times the RMS of the %d either side)" % [", ".join(notes), D2_MIN, RATIO, LOOK], pops.is_empty())


## The pops in one recording: {"pops": [[frame, d2, ratio]], "worst": the highest ratio of any second
## difference over D2_MIN}. The ratio is a second difference against the RMS of the LOOK second
## differences before it and of the LOOK after it, whichever is larger, leaving out the two either
## side (a jump makes a pair). A jump is alone; the attack of a drum or of a sound fading in is
## followed by more of the same, so it is not counted.
func _pops(rec: PackedVector2Array, rate: float) -> Dictionary:
	var n := rec.size()
	var d2 := PackedFloat32Array()
	d2.resize(n)
	var sums := PackedFloat64Array()       # sums[i]: the sum of d2^2 over frames before i
	sums.resize(n + 1)
	var x1 := 0.0
	var x2 := 0.0
	for i in n:
		var x: float = (rec[i].x + rec[i].y) * 0.5
		var d := absf(x - 2.0 * x1 + x2) if i >= 2 else 0.0
		x2 = x1
		x1 = x
		d2[i] = d
		sums[i + 1] = sums[i] + d * d
	var pops: Array = []
	var worst := 0.0
	var last_pop := -100000
	for i in range(LOOK + 4, n - LOOK - 4):
		var d := d2[i]
		if d < D2_MIN:
			continue
		var before := (sums[i - 2] - sums[i - 2 - LOOK]) / LOOK
		var after := (sums[i + 3 + LOOK] - sums[i + 3]) / LOOK
		var ratio := d / maxf(sqrt(maxf(maxf(before, after), 0.0)), 1e-5)
		worst = maxf(worst, minf(ratio, 9999.0))
		if ratio >= RATIO and i - last_pop > int(rate * 0.05):
			last_pop = i
			pops.append([i, d, ratio])
	return {"pops": pops, "worst": worst}


func _write_wav(path: String, rec: PackedVector2Array, rate: int) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		print("HELIPOPS could not write ", path)
		return
	var n := rec.size()
	f.store_buffer("RIFF".to_ascii_buffer())
	f.store_32(36 + n * 4)
	f.store_buffer("WAVEfmt ".to_ascii_buffer())
	f.store_32(16)
	f.store_16(1)
	f.store_16(2)
	f.store_32(rate)
	f.store_32(rate * 4)
	f.store_16(4)
	f.store_16(16)
	f.store_buffer("data".to_ascii_buffer())
	f.store_32(n * 4)
	var data := PackedByteArray()
	data.resize(n * 4)
	for i in n:
		data.encode_s16(i * 4, int(clampf(rec[i].x, -1.0, 1.0) * 32767.0))
		data.encode_s16(i * 4 + 2, int(clampf(rec[i].y, -1.0, 1.0) * 32767.0))
	f.store_buffer(data)
	f.close()
