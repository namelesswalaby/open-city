extends Node
## Check: sound under the land (core/metro_sound.gd; DEVLOG, Iteration 228, the metro, Part 3
## and Part 7's L9). On the lines tool's map (tools/lines.gd: the box runs x -420 to 80 at
## z -60, a station 240 m into it). The host alone:
##     -- --host --metro-sound --port=24611
## Verdicts:
##   files     each of the car file's four sounds is there, loads, is not silent (its raw .wav:
##             peak over -20 dBFS, RMS over -45 dBFS), and the roar and squeal loop
##   bus       a bus "Tunnel" exists before the world buses (so they can send to it): a reverb
##             with 20 ms of pre-delay and a tail of 1.5 to 2.1 s (reckoned from its numbers),
##             its top damped, and a low-pass after it
##   in and out  the player above the line: Cars and Effects send to the Master, the Tunnel's
##             effects are off; put inside the box: they send to the Tunnel, its effects on;
##             back above: as at first. Each change counted once
##   near and far  standing over the station for 60 s, every train with cars has its roar
##             playing while it moves and stopped while it stands; heard from 80 m or nearer it
##             falls off at least 9 dB more from 250 m or further than from 80 m or nearer
##             (Godot's fall-off sum, the level by speed set aside), and as heard, with that
##             level, the near looks are louder than the far
##   stops     in those 60 s a train came to a stand (the brake hiss played) and shut its doors
##             (the chime played)
##   squeal    the tool line is straight, so no squeal played; the squeal's sum gives a level
##             on a 150 m bend at 15 m/s and none on the straight or at 2 m/s
## Made faults: --metro-sound-break=bus (no Tunnel bus: bus and in and out FAIL),
## --metro-sound-break=far (no fall-off: near and far FAILS). Ends METRO_SOUND: PASS or FAIL.

const MetroSound := preload("res://core/metro_sound.gd")
const NAME := "tool_line"
const BOX_X := -300.0           # inside the box (x -420 to 80)
const BOX_Z := -60.0
const VERDICTS := 8
const WATCH := 60.0

var main: Node
var ms: Node
var failed: Array = []
var said := 0


func run(m: Node) -> void:
	main = m
	ms = main.metro_sound
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return not main.trains.circuits.is_empty(), 60.0)
	if main.trains.circuits.is_empty():
		print("CHECK FAIL: metro_sound: no line came up (core/trains.gd found no lines on the map)")
		failed.append("line")
		_finish()
		return
	# (The circuits are filled in a physics step, which can come before the first frame's
	# _process, where core/metro_sound.gd makes its bus: a first run judged "no bus" for that.)
	await get_tree().process_frame
	await get_tree().process_frame
	var conf: Dictionary = MetroSound.sounds_of(main.trains.circuits[NAME]["car"])
	_files(conf)
	_bus()
	await _in_and_out()
	await _near_far()
	_squeal(conf)
	_reload()
	_finish()


# --- files ---

## Peak and RMS (dBFS) of a 16-bit PCM .wav read as bytes; [-INF, -INF] if not one.
static func wav_levels(path: String) -> Vector2:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return Vector2(-INF, -INF)
	var b := f.get_buffer(f.get_length())
	if b.size() < 44 or b.slice(0, 4).get_string_from_ascii() != "RIFF":
		return Vector2(-INF, -INF)
	var i := 12
	var bits := 16
	while i + 8 <= b.size():
		var id := b.slice(i, i + 4).get_string_from_ascii()
		var size := b.decode_u32(i + 4)
		if id == "fmt ":
			bits = b.decode_u16(i + 22)
		elif id == "data":
			if bits != 16:
				return Vector2(-INF, -INF)
			var peak := 0.0
			var sum := 0.0
			var n := 0
			var j := i + 8
			var end := mini(i + 8 + size, b.size() - 1)
			while j + 1 < end:
				var s := absf(b.decode_s16(j) / 32768.0)
				peak = maxf(peak, s)
				sum += s * s
				n += 1
				j += 2
			if n == 0:
				return Vector2(-INF, -INF)
			return Vector2(linear_to_db(peak), linear_to_db(sqrt(sum / n)))
		i += 8 + size + (size & 1)
	return Vector2(-INF, -INF)


func _files(conf: Dictionary) -> void:
	var bad: Array = []
	var told: Array = []
	for what: String in ["roar", "squeal", "brake", "chime"]:
		var path := "res://mods/base/".path_join(str(conf[what]))
		if not FileAccess.file_exists(path):
			bad.append("%s missing (%s)" % [what, path])
			continue
		var s = load(path)
		if not s is AudioStream:
			bad.append("%s does not load" % what)
			continue
		var lv := wav_levels(path)
		told.append("%s %.1f s peak %.1f RMS %.1f dBFS" % [what, (s as AudioStream).get_length(), lv.x, lv.y])
		if lv.x < -20.0 or lv.y < -45.0:
			bad.append("%s silent or nearly (peak %.1f, RMS %.1f dBFS)" % [what, lv.x, lv.y])
		if what in ["roar", "squeal"] and s is AudioStreamWAV and (s as AudioStreamWAV).loop_mode == AudioStreamWAV.LOOP_DISABLED:
			bad.append("%s does not loop (its .import's edit/loop_mode)" % what)
	_verdict("files", bad.is_empty(), "; ".join(told) + ("" if bad.is_empty() else ". WRONG: " + ", ".join(bad)))


# --- the bus ---

func _bus() -> void:
	var t := AudioServer.get_bus_index("Tunnel")
	if t == -1:
		_verdict("bus", false, "no bus called Tunnel")
		return
	var verb: AudioEffectReverb = null
	var low: AudioEffectLowPassFilter = null
	for e in AudioServer.get_bus_effect_count(t):
		var fx := AudioServer.get_bus_effect(t, e)
		if fx is AudioEffectReverb:
			verb = fx
		elif fx is AudioEffectLowPassFilter and verb != null:
			low = fx
	var before: bool = t < AudioServer.get_bus_index("Cars") and t < AudioServer.get_bus_index("Effects")
	if verb == null:
		_verdict("bus", false, "the Tunnel bus has no reverb")
		return
	var tail: float = MetroSound.tail_s({"room_size": verb.room_size})
	var ok: bool = before and absf(verb.predelay_msec - 20.0) <= 1.0 and tail >= 1.5 and tail <= 2.1 and verb.damping >= 0.4 and low != null and verb.wet > 0.0
	_verdict("bus", ok, "Tunnel is bus %d (Cars %d, Effects %d); reverb pre-delay %.0f ms, room %.2f (a tail of about %.2f s), damping %.2f, wet %.2f; low-pass after it %s" % [t, AudioServer.get_bus_index("Cars"), AudioServer.get_bus_index("Effects"), verb.predelay_msec, verb.room_size, tail, verb.damping, verb.wet, ("at %.0f Hz" % low.cutoff_hz) if low else "MISSING"])


## [Cars' send, Effects' send, Tunnel's effects on (all), under].
func _routing() -> Array:
	var t := AudioServer.get_bus_index("Tunnel")
	var on := t != -1 and AudioServer.get_bus_effect_count(t) > 0
	if t != -1:
		for e in AudioServer.get_bus_effect_count(t):
			on = on and AudioServer.is_bus_effect_enabled(t, e)
	return [str(AudioServer.get_bus_send(AudioServer.get_bus_index("Cars"))), str(AudioServer.get_bus_send(AudioServer.get_bus_index("Effects"))), on, ms.under]


func _in_and_out() -> void:
	var me: Node3D = main.local_player()
	var up := _above_station()
	await _hold(me, up, 0.5)
	var a := _routing()
	var downs: int = ms.stats["went_under"]
	var ups: int = ms.stats["came_up"]
	var u: Dictionary = main.city.under_at(Vector3(BOX_X, 3.0, BOX_Z))
	var floor_y: float = float(u.get("floor", 1.5))
	var spot := Vector3(BOX_X, floor_y + 0.1, BOX_Z + 1.8)
	await _hold(me, spot, 0.5)
	var b := _routing()
	await _hold(me, up, 0.5)
	var c := _routing()
	var went: int = ms.stats["went_under"] - downs
	var came: int = ms.stats["came_up"] - ups
	var ok: bool = a == ["Master", "Master", false, false] and b == ["Tunnel", "Tunnel", true, true] and c == a and went == 1 and came == 1
	_verdict("in and out", ok, "above %s; in the box (under_at %s) %s; above again %s; went under %d, came up %d (each 1). [Cars' send, Effects' send, the Tunnel's effects on, under]" % [a, "yes" if not u.is_empty() else "NO", b, c, went, came])


func _above_station() -> Vector3:
	var s: Dictionary = main.trains.lines.list[NAME]["stations"][0]
	var p: Vector3 = main.trains.lines.place_at(NAME, float(s["dist"]))
	return Vector3(p.x, float(main.city.height(p.x, p.z + 12.0)) + 0.1, p.z + 12.0)


## Keep the player at a place (still) for a while: the box may not be built under it yet.
func _hold(me: Node3D, at: Vector3, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await get_tree().process_frame
	await get_tree().process_frame


# --- the trains ---

func _near_far() -> void:
	var me: Node3D = main.local_player()
	var up := _above_station()
	var brakes: int = ms.stats["brake"]
	var chimes: int = ms.stats["chime"]
	var near: Array = []
	var far: Array = []
	var wrong: Array = []
	var looks := 0
	var squealed := 0
	var heard_all: Array = []
	var t := 0.0
	var next := 0.0
	while t < WATCH:
		me.global_position = up
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if t < next:
			continue
		next = t + 0.1
		var ear: Vector3 = ms.listener()
		for key: String in ms._state:
			var st: Dictionary = ms._state[key]
			# A train taken off the map (core/trains.gd frees its body, and its players with it) stays in
			# _state until metro_sound's next _process; this loop runs on the physics frame between, so
			# skip it (item 392: a sweep run assigned a freed player here and lost two verdicts).
			if not is_instance_valid(st["body"]) or not is_instance_valid(st["players"]["roar"]) or not is_instance_valid(st["players"]["squeal"]):
				continue
			var roar: AudioStreamPlayer3D = st["players"]["roar"]
			var sq: AudioStreamPlayer3D = st["players"]["squeal"]
			if sq.playing:
				squealed += 1
			var at: Dictionary = main.trains.train_at(key.get_slice("/", 0), int(key.get_slice("/", 1)), main.trains.posed_t)
			var moving := absf(float(at["v"])) >= 0.3
			looks += 1
			if moving != roar.playing:
				if wrong.size() < 4:
					wrong.append("%s at %.1f m/s, roar %s" % [key, float(at["v"]), "playing" if roar.playing else "stopped"])
				continue
			if not moving:
				continue
			var d := roar.global_position.distance_to(ear)
			# The fall-off with distance alone: the roar's own level, which follows the train's speed,
			# set aside (trains near the station are braking or setting off, so quieter at the source;
			# a first run, judged on the whole level, had near only 9.6 dB over far for that).
			var h: float = MetroSound.heard_db(roar, ear) - roar.volume_db
			heard_all.append([d, MetroSound.heard_db(roar, ear)])
			if d <= 80.0:
				near.append(h)
			elif d >= 250.0:
				far.append(h)
	var mean_near := _mean(near)
	var mean_far := _mean(far)
	var whole_near := _mean(heard_all.filter(func(r): return r[0] <= 80.0).map(func(r): return r[1]))
	var whole_far := _mean(heard_all.filter(func(r): return r[0] >= 250.0).map(func(r): return r[1]))
	var ok: bool = wrong.is_empty() and not near.is_empty() and not far.is_empty() and mean_near - mean_far >= 9.0 and whole_near > whole_far
	_verdict("near and far", ok, "%d looks at trains with cars over %.0f s; the roar's fall-off with distance %.1f dB from 80 m or nearer (%d looks), %.1f dB from 250 m or further (%d looks): %.1f dB apart (9 at least); as heard, with its level by speed, %.1f against %.1f dB (near louder); playing exactly while moving: %s" % [looks, WATCH, mean_near, near.size(), mean_far, far.size(), mean_near - mean_far, whole_near, whole_far, "yes" if wrong.is_empty() else "NO, " + "; ".join(wrong)])
	var b: int = ms.stats["brake"] - brakes
	var c: int = ms.stats["chime"] - chimes
	_verdict("stops", b >= 1 and c >= 1, "%d brake hisses and %d door chimes in %.0f s (each 1 at least)" % [b, c, WATCH])
	set_meta("squealed", squealed)


func _mean(a: Array) -> float:
	if a.is_empty():
		return NAN
	var s := 0.0
	for v: float in a:
		s += v
	return s / a.size()


func _squeal(conf: Dictionary) -> void:
	var squealed := int(get_meta("squealed", 0))
	var bend: float = MetroSound.squeal_at(conf, 150.0, 15.0)
	var straight: float = MetroSound.squeal_at(conf, INF, 15.0)
	var slow: float = MetroSound.squeal_at(conf, 150.0, 2.0)
	var r: float = ms.bend_radius(NAME, 900.0)
	var ok: bool = squealed == 0 and is_finite(bend) and bend > -40.0 and is_inf(straight) and is_inf(slow) and is_inf(r)
	_verdict("squeal", ok, "on the straight tool line it played %d times (0; its radius at 900 m: %s); the sum gives %.1f dB on a 150 m bend at 15 m/s, %s on the straight, %s at 2 m/s" % [squealed, str(r), bend, str(straight), str(slow)])


# --- both ---

func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


## Leaving to the title reloads the scene: a second MetroSound and WaterView must take the
## first's Tunnel bus and Master low-pass, not add their own (item 683).
func _reload() -> void:
	# Counted absolutely, not against a baseline: a baseline already doubled would pass (Codex 955).
	var named := func() -> Array:        # [buses named Tunnel*, buses named exactly Tunnel]
		var n := 0
		var exact := 0
		for i in AudioServer.bus_count:
			var nm := AudioServer.get_bus_name(i)
			if nm.begins_with("Tunnel"):
				n += 1
			if nm == "Tunnel":
				exact += 1
		return [n, exact]
	var kinds := func() -> String:       # the Tunnel's effects, by kind
		var t := AudioServer.get_bus_index("Tunnel")
		var out: Array = []
		for e in AudioServer.get_bus_effect_count(t) if t != -1 else 0:
			var fx := AudioServer.get_bus_effect(t, e)
			out.append("reverb" if fx is AudioEffectReverb else ("lowpass" if fx is AudioEffectLowPassFilter else fx.get_class()))
		return ",".join(out)
	var muffles := func() -> int:        # tagged low-passes on the Master
		var n := 0
		for e in AudioServer.get_bus_effect_count(0):
			if AudioServer.get_bus_effect(0, e).has_meta("water_muffle"):
				n += 1
		return n
	var good := func() -> bool:
		return named.call() == [1, 1] and kinds.call() == "reverb,lowpass"
	var before_ok: bool = good.call() and muffles.call() == 1
	var seen: Array = []
	for k in 2:
		# a trip to the title: the scene is rebuilt, so a new MetroSound and WaterView start from nothing
		var ms2: Node = preload("res://core/metro_sound.gd").new()
		ms2.main = main
		main.add_child(ms2)
		ms2._make_bus()
		main.remove_child(ms2)
		ms2.free()
		var wv: Node = preload("res://core/water_view.gd").new()
		wv.setup(main)
		wv.free()
		seen.append("%s/%s/%d" % [named.call(), kinds.call(), muffles.call()])
	_verdict("reload tunnel", before_ok and good.call(),
		"before: %s; after each of two trips [buses named Tunnel*, exactly Tunnel]/effects/tagged muffles: %s (want [1, 1]/reverb,lowpass/1)" % [before_ok, seen])
	_verdict("reload muffle", muffles.call() == 1 and seen.all(func(x): return x.ends_with("/1")),
		"%d tagged muffles on the Master (want 1)" % muffles.call())


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: metro_sound %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS and not failed.has("line"):
		failed.append("count")
		print("CHECK FAIL: metro_sound: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("METRO_SOUND: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()
