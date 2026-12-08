extends Node
## `--weathers=sound` (WS6; Ada's design, Iteration 287, Part 9 and Part 12): the weather's sound,
## on the host alone (each machine makes its own sound from the record and sends nothing: W1).
## Run by tools/weathers.gd:
##     -- --host --weathers=sound --seed=1 [--port=P]
## Verdicts (each prints `WEATHERS <what> PASS|FAILED`, then `WEATHERS: PASS|FAIL`):
##   N0 the nine files: each named in mods/base/weather/sound.json loads through Mods.sound, the
##      six beds loop, the three thunders do not
##   N1 clear: no bed playing, and not even the weather's bus made (W6: clear changes nothing)
##   N2 rain in the open: the open bed (light and heavy) playing at sound.json's level for the
##      record's rain, ending on the Ambience bus; the roof's bed silent; the low-pass open
##   N3 under a roof (a slab laid 5 m over the head): the open bed 6 dB or more down, the roof's bed
##      playing and up, the low-pass down to roof_lowpass_hz; back in the open, as at N2
##   N4 under the land (the floor of a line's box, the map's first under stretch): every bed silent
##      within 0.6 s of going in (sound.json's under_land_s is 0.5), the listener heard as under
##   N5 thunder for a strike 1,715 m off: begins 5.0 s after its flash, within 0.1; the mid file
##      (600 to 2,500 m), its level and low-pass by sound.json, played from the strike's side
##   N6 back to clear: every bed stopped
## `--weathers-break=delay` (core/weather_sound.gd) plays thunder at its flash: N5 must FAIL.

const Weather := preload("res://core/weather.gd")
const WeatherSound := preload("res://core/weather_sound.gd")
const SETTLE := 7.0
const STRIKE_M := 1715.0

var main: Node
var tool: Node                   # tools/weathers.gd: its _check and _end
var ws: Node


func run(m: Node, t: Node) -> void:
	main = m
	tool = t
	if not multiplayer.is_server():
		print("WEATHERS sound is the host's alone (nothing of it is sent); this guest leaves")
		get_tree().quit(0)
		return
	var city: Node = main.city
	var started := Time.get_ticks_msec()
	while (city._to_build.size() > 0 or city._up.size() < 9) and Time.get_ticks_msec() - started < 40000:
		await get_tree().physics_frame
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var home := me.global_position
	var keeper: Node = main.weather_keeper

	# N0: the files
	var conf := WeatherSound.read_conf()
	var probe: Node = WeatherSound.new()
	probe.conf = conf
	var bad: Array = []
	var said: Array = []
	for part: String in ["light", "heavy", "roof", "tin", "wind", "tyres", "near", "mid", "far"]:
		var loops: bool = not part in ["near", "mid", "far"]
		var s: AudioStream = probe.stream_of(part, loops)
		if s == null:
			bad.append(part + " does not load")
			continue
		var looped: bool = s is AudioStreamWAV and (s as AudioStreamWAV).loop_mode != AudioStreamWAV.LOOP_DISABLED
		if looped != loops:
			bad.append("%s %s" % [part, "does not loop" if loops else "loops"])
		said.append("%s %.1f s" % [part, s.get_length()])
	probe.free()
	tool._check(bad.is_empty(), "N0 the nine files: %s%s" % [", ".join(said), "" if bad.is_empty() else "; WRONG: " + ", ".join(bad)])

	# N1: clear
	await _hold_weather("clear")
	ws = keeper.sound
	var playing := _playing()
	tool._check(ws != null and playing.is_empty() and AudioServer.get_bus_index(WeatherSound.OPEN_BUS) == -1,
		"N1 clear: the sound node %s, beds playing [%s], the weather's bus %s" % ["made" if ws else "MISSING",
		", ".join(playing), "not made" if AudioServer.get_bus_index(WeatherSound.OPEN_BUS) == -1 else "MADE"])
	if ws == null:
		tool._end()
		return

	# N2: rain in the open
	await _hold_weather("rain")
	await _stand(me, home, 1.0)
	var rain := float(keeper.record.get("rain", 0.0))
	var open_db := _open_db()
	var want_heavy := float(conf["rain_db"]) + float(conf.get("rain_law_db", 10.0)) * log(rain) / log(10.0) + linear_to_db(sin(rain * PI / 2.0))
	var heavy: AudioStreamPlayer = ws.players["heavy"]
	var ok2: bool = heavy.playing and absf(heavy.volume_db - want_heavy) < 0.5 and WeatherSound.reaches(heavy.bus, "Ambience") \
		and not ws.players["roof"].playing and ws.open == 1.0 and ws.cutoff > 19000.0
	tool._check(ok2, "N2 rain (%.2f) in the open: the open bed %.1f dB (heavy %.1f, the file says %.1f; light %.1f) on bus %s, which ends on Ambience: %s; roof's bed %s; open %.2f, low-pass %.0f Hz" % [
		rain, open_db, heavy.volume_db, want_heavy, ws.players["light"].volume_db, heavy.bus, "yes" if WeatherSound.reaches(heavy.bus, "Ambience") else "NO",
		"silent" if not ws.players["roof"].playing else "PLAYING", ws.open, ws.cutoff])

	# N3: under a roof
	var slab := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(12, 0.5, 12)
	shape.shape = box
	slab.add_child(shape)
	main.add_child(slab)
	slab.global_position = home + Vector3(0, 7.0, 0)
	await _stand(me, home, 1.0)
	var under_db := _open_db()
	var roof: AudioStreamPlayer = ws.players["roof"]
	var ok3: bool = open_db - under_db >= 6.0 and roof.playing and roof.volume_db > -40.0 and ws.open == 0.0 \
		and ws.cutoff <= float(conf["roof_lowpass_hz"]) + 1.0 and _bus_cutoff() <= float(conf["roof_lowpass_hz"]) + 1.0
	var roof_db: float = roof.volume_db
	var roof_on: bool = roof.playing
	var open3: float = ws.open
	var cut: float = ws.cutoff
	var bus_cut := _bus_cutoff()
	slab.queue_free()
	await _stand(me, home, 1.0)
	var back_db := _open_db()
	ok3 = ok3 and absf(back_db - open_db) < 0.5 and not roof.playing
	tool._check(ok3, "N3 under a slab 7 m up: the open bed %.1f dB, %.1f down (6 at least); the roof's bed %s at %.1f dB; open %.2f; low-pass %.0f Hz (the bus %.0f). Out again: %.1f dB, roof's bed %s" % [
		under_db, open_db - under_db, "playing" if roof_on else "SILENT", roof_db, open3, cut, bus_cut, back_db, "silent" if not roof.playing else "PLAYING"])

	# N4: under the land
	var spot := _under_spot(city)
	var u: Dictionary = city.under_at(spot + Vector3.UP * 1.0) if is_finite(spot.x) else {}
	if u.is_empty():
		tool._check(false, "N4 no line's box on this map to stand in (core/lines.gd's under stretches)")
	else:
		await _stand(me, spot, 0.6)
		var at_06 := _playing()
		var land: float = ws.land
		await _stand(me, spot, 0.6)
		var at_12 := _playing()
		var ok4: bool = ws.under and at_06.is_empty() and at_12.is_empty() and land == 0.0
		tool._check(ok4, "N4 under the land (the box's floor at %.1f m): heard as under %s; beds playing after 0.6 s [%s] (the land's share %.2f), after 1.2 s [%s]; (Ambience sends to %s)" % [
			float(u.get("floor", 1.5)), "yes" if ws.under else "NO", ", ".join(at_06), land, ", ".join(at_12),
			str(AudioServer.get_bus_send(AudioServer.get_bus_index("Ambience")))])
		await _stand(me, home, 1.0)

	# N5: thunder 1,715 m off
	var ear: Vector3 = ws.ear()
	var bearing := Vector3(0.6, 0.0, -0.8)
	var e: Dictionary = ws.thunder_at(ear + bearing * STRIKE_M)
	var waited := Time.get_ticks_msec()
	while int(e["began"]) < 0 and Time.get_ticks_msec() - waited < 9000:
		await get_tree().process_frame
	var delay := float(int(e["began"]) - int(e["flash"])) / 1e6 if int(e["began"]) >= 0 else -1.0
	var speed := float(Weather.files()["states"].get("sound_speed", 343.0))
	var want_delay := STRIKE_M / speed
	var expect: Dictionary = ws.thunder_for(STRIKE_M)
	var v: AudioStreamPlayer3D = ws._voices[int(e["voice"])][0] if int(e["voice"]) >= 0 else null
	var side: Vector3 = (v.global_position - ws.ear()).normalized() if v else Vector3.ZERO
	var ok5: bool = absf(delay - want_delay) <= 0.1 and absf(want_delay - 5.0) < 0.01 and str(e["file"]) == "mid" and v != null and v.playing \
		and absf(v.volume_db - float(expect["db"])) < 0.01 and side.dot(bearing) > 0.99
	tool._check(ok5, "N5 thunder %.0f m off: began %.3f s after its flash (%.0f / %.0f m/s = %.3f, within 0.1); file %s (mid wanted); level %.1f dB, low-pass %.0f Hz; its voice %s, toward the strike %.2f" % [
		e["d"], delay, STRIKE_M, speed, want_delay, e["file"], float(e["db"]), float(e["hz"]), "playing" if v and v.playing else "NOT PLAYING", side.dot(bearing)])

	# N6: back to clear
	await _hold_weather("clear")
	await _stand(me, home, 1.0)
	playing = _playing()
	tool._check(playing.is_empty(), "N6 back to clear: beds playing [%s]" % ", ".join(playing))
	tool._end()


## A place on the floor of a line's box: the middle of the first under stretch whose middle is
## inside it (core/lines.gd's own list); INF if the map has none.
func _under_spot(city: Node) -> Vector3:
	var lines = city.ways.lines if city.get("ways") != null and city.ways.get("lines") != null else null
	if lines == null:
		return Vector3(INF, INF, INF)
	for s: Array in lines._under:
		var mid: Vector3 = (s[1] + s[2]) * 0.5
		var u: Dictionary = lines.under_at(mid + Vector3.UP * 1.0)
		if not u.is_empty():
			return Vector3(mid.x, float(u["floor"]) + 0.1, mid.z)
	return Vector3(INF, INF, INF)


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _hold_weather(state: String) -> void:
	Rules.set_value(Weather.RULE, state != "clear")
	Rules.set_value(Weather.HOLD, Weather.hold_number(state) if state != "clear" else 0)
	await _wait(SETTLE)


## Stand the player at a place for some seconds (held there, as tools/metro_sound.gd does).
func _stand(me: Node3D, at: Vector3, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		me.global_position = at
		if me is CharacterBody3D:
			(me as CharacterBody3D).velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)
	await get_tree().process_frame


## The beds playing just now, by name.
func _playing() -> Array:
	var out: Array = []
	if ws == null:
		return out
	for b: String in ws.players:
		if (ws.players[b] as AudioStreamPlayer).playing:
			out.append(b)
	return out


## The open bed's level: light and heavy summed in power, in dB (-80: silent).
func _open_db() -> float:
	var p := 0.0
	for b: String in ["light", "heavy"]:
		var pl: AudioStreamPlayer = ws.players[b]
		if pl.playing:
			p += db_to_linear(pl.volume_db) ** 2
	return 10.0 * log(p) / log(10.0) if p > 0.0 else -80.0


func _bus_cutoff() -> float:
	var bi := AudioServer.get_bus_index(WeatherSound.OPEN_BUS)
	if bi == -1 or AudioServer.get_bus_effect_count(bi) == 0:
		return 20000.0
	return (AudioServer.get_bus_effect(bi, 0) as AudioEffectLowPassFilter).cutoff_hz
