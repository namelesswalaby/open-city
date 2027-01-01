extends Node
## Check (item 267; walaby, 2026-12-08, flying: "the radio is louder than the helicopter while
## flying", then "right now I cant hear the helicopter at all with the radio on").
##     -- --host --helimix --port=24651          (no window needed: the dummy audio driver mixes)
##     ... --helimix-break                        the helicopter's own radio trim and ducking left
##                                                out (core/radio.gd mix_old): must FAIL
## What is measured is what reaches the listener: an AudioEffectCapture on the Master bus, so the
## 3D engine's distance from the camera, every bus level and the radio's volume are all in it.
## Each source is heard alone by muting every bus that is not on its way to Master (the engine:
## Engines, Cars; the radio: RadioMusic or RadioHosts, Radio), and its RMS is taken in dBFS
## (0 dBFS = a full-scale square wave; a full-scale sine reads -3.0). Parts, each one HELIMIX line:
##   H1 heard    in the helicopter at a hover, engine on, radio on at its default volume: the
##               engine voice is playing, and it reaches Master (louder than -60 dBFS)
##   H2 hover    the radio sits at least MARGIN_DB under the engine at a hover
##   H3 full     the same at full collective (Space held)
##   H4 car      in a car at cruise (W held), the engine and the radio, for comparison: reported,
##               not judged (the car's mix is not this item's; a car has no trim or ducking)
## Ends HELIMIX: PASS or HELIMIX: FAIL (n).

const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0
var station_id := "base:claude_radio"
const MARGIN_DB := 6.0          # the rotor and turbine over the radio, at least, in the helicopter
const LISTEN := 4.0             # seconds each source is heard alone

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _cap: AudioEffectCapture
var _cap_at := -1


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
	if "--helimix-break" in OS.get_cmdline_user_args():
		main.radio.mix_old = true
	_cap = AudioEffectCapture.new()
	_cap.buffer_length = 0.5
	AudioServer.add_bus_effect(0, _cap)
	_cap_at = AudioServer.get_bus_effect_count(0) - 1
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(3.0)
	print("HELIMIX radio volume (Options 'radio'): %+.1f dB" % float(main.radio.volume_db))
	await _helicopter()
	await _car()
	AudioServer.remove_bus_effect(0, _cap_at)
	print("HELIMIX: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("HELIMIX %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _key(code: Key, down: bool, echo := false) -> void:
	var k := InputEventKey.new()
	k.physical_keycode = code
	k.keycode = code
	k.pressed = down
	k.echo = echo
	Input.parse_input_event(k)


## Is bus `b` on the way from `from` to Master (from itself, or a bus it sends to)?
func _on_way(b: int, from: String) -> bool:
	var i := AudioServer.get_bus_index(from)
	while i > 0:
		if i == b:
			return true
		i = AudioServer.get_bus_index(AudioServer.get_bus_send(i))
	return false


## The RMS at Master (dBFS) of what comes through the buses named, everything else muted, over
## `seconds` (real time: the mixer runs on the clock). `hold` is a key held all the while (0: none).
func _rms(sources: Array, seconds: float, hold: Key = KEY_NONE) -> float:
	var was: Array = []
	for b in range(1, AudioServer.bus_count):
		was.append(AudioServer.is_bus_mute(b))
		var keep := false
		for s in sources:
			keep = keep or _on_way(b, s)
			# (a bus that sends into a kept one is muted unless it is one of the sources)
		AudioServer.set_bus_mute(b, not keep)
	var first := true
	# Let what was in the mix before drain, then listen.
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 300:
		if hold != KEY_NONE:
			_key(hold, true, not first)
			first = false
		await get_tree().process_frame
	_cap.clear_buffer()
	var sum := 0.0
	var n := 0
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(seconds * 1000.0):
		if hold != KEY_NONE:
			_key(hold, true, true)
		await get_tree().process_frame
		var got := _cap.get_frames_available()
		if got > 0:
			for f in _cap.get_buffer(got):
				sum += f.x * f.x + f.y * f.y
			n += got * 2
	if hold != KEY_NONE:
		_key(hold, false)
	for b in range(1, AudioServer.bus_count):
		AudioServer.set_bus_mute(b, was[b - 1])
	return 10.0 * log(maxf(sum / maxf(n, 1), 1e-12)) / log(10.0)


func _spawn(kind: String) -> Node3D:
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", kind, Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	var v: Node3D = main.find_entity(kind, where, 6.0)
	if v == null:
		return null
	me.pending_vehicle = v
	v.rpc_id(1, "request_enter")
	await _wait(1.0)
	return v if me.vehicle == v else null


func _put_away() -> void:
	if is_instance_valid(craft):
		if craft.driver_id != 0:
			craft.rpc_id(1, "request_exit")
			await _wait(0.5)
		main.rpc_id(1, "request_remove", str(craft.name))
		await _wait(0.5)
	craft = null
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(1.0)


## Puts the radio's clock (the host's) at `into` seconds into track `index` of station_id, in this
## cycle's order, so the radio plays it from there.
func _cue(index: int, into: float) -> void:
	var r: Node = main.radio
	var lengths: Array = r._lengths[station_id]
	var total := 0.0
	for l in lengths:
		total += float(l)
	var cycle := int(floor(r.now() / total))
	var at := cycle * total
	for i: int in r.order_for(station_id, cycle):
		if i == index:
			break
		at += float(lengths[i])
	r._base += at + into - r.now()


## The station's loudest song as heard here: each song played for a moment from 40% in, the
## radio's path alone; then that one cued again. Returns [title, index].
func _loudest_song() -> Array:
	var r: Node = main.radio
	var best := [-200.0, -1, ""]
	r.ready_to_play(station_id, true)
	var tracks: Array = r.stations[station_id]["tracks"]
	for i in tracks.size():
		if str(tracks[i].get("kind", "music")) != "music":
			continue
		_cue(i, float(r._lengths[station_id][i]) * 0.4)
		var db := await _rms(_radio_buses(), 0.6)
		if db > float(best[0]):
			best = [db, i, str(tracks[i]["title"])]
	return [best[2], best[1]]


## The radio's RMS at Master over LISTEN s of its loudest song, from 40% in.
func _radio_rms(song: Array, hold: Key = KEY_NONE) -> float:
	_cue(int(song[1]), float(main.radio._lengths[station_id][int(song[1])]) * 0.4)
	return await _rms(_radio_buses(), LISTEN, hold)


func _radio_buses() -> Array:
	return ["RadioMusic", "RadioHosts"]


func _helicopter() -> void:
	craft = await _spawn("base:helicopter")
	if craft == null:
		_check("H1 a helicopter is spawned and the player is at its controls", false)
		return
	await _wait(1.0)
	if not craft.engine_on:
		craft.rpc_id(1, "request_engine", true)
	await _wait(0.5)
	var start_y: float = craft.global_position.y
	# Up to some 30 m, then let go: it hovers.
	var t := 0.0
	while t < 9.0:
		_key(KEY_SPACE, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_key(KEY_SPACE, false)
	await _wait(2.0)
	main.radio.tune(craft, station_id)
	await _wait(1.0)
	var station: String = main.radio.station_of(craft)
	var v: Dictionary = main.car_sound.voice_of(craft)
	var song := await _loudest_song()
	var eng := await _rms(["Engines"], LISTEN)
	var rad := await _radio_rms(song)
	var both := await _rms(["Engines"] + _radio_buses(), LISTEN)
	_check("H1 at a hover (%.0f m over where it stood, engine on %s, rotor %.2f): the engine voice playing %s (its player at %.1f dB, load %.2f), heard at Master %.1f dBFS; radio on '%s' (its loudest song '%s', its trim here %+.1f dB) %.1f dBFS; both %.1f dBFS" % [
		craft.global_position.y - start_y, craft.engine_on, float(craft.rotor_spin), v.get("engine", false), float(v.get("engine_db", -99)), float(v.get("load", 0)), eng, station, str(song[0]), float(main.radio.inside_trim_db), rad, both],
		bool(v.get("engine", false)) and eng > -60.0)
	_check("H2 at a hover the radio is %.1f dB under the rotor and turbine (at least %.1f)" % [eng - rad, MARGIN_DB], station != "" and eng - rad >= MARGIN_DB)
	var full := await _rms(["Engines"], LISTEN, KEY_SPACE)
	var rad_full := await _radio_rms(song, KEY_SPACE)
	_check("H3 at full collective: engine %.1f dBFS, radio %.1f dBFS, the radio %.1f dB under (at least %.1f)" % [full, rad_full, full - rad_full, MARGIN_DB], full - rad_full >= MARGIN_DB)
	await _put_away()


func _car() -> void:
	craft = await _spawn("base:sedan")
	if craft == null:
		_check("H4 a car is spawned and the player is in it", false)
		return
	main.radio.tune(craft, station_id)
	var t := 0.0
	while t < 4.0:
		_key(KEY_W, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var eng := await _rms(["Engines"], LISTEN, KEY_W)
	var song := await _loudest_song()
	var rad := await _radio_rms(song, KEY_W)
	var station: String = main.radio.station_of(craft)
	_check("H4 a car at cruise (%.0f km/h, radio '%s', '%s'): engine %.1f dBFS, radio %.1f dBFS, the radio %.1f dB under it (reported, not judged; the radio's trim here %+.1f dB)" % [
		craft.linear_velocity.length() * 3.6, station, str(song[0]), eng, rad, eng - rad, float(main.radio.inside_trim_db)], station != "")
	await _put_away()
