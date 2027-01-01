extends Node
## Check: the sound of each place (pool P50; core/place_sound.gd, mods/base/ambience/). On the game's
## own map, with no window:
##     godot --headless --path . -- --host --placesound --port=24611        (under a minute)
## Verdicts:
##   A1 places   every place file is read, names a loop that loads, plays on the Ambience bus, and is
##               somewhere on the map (one square or station at least; the six of the base game:
##               chapel, farm, metro, mill, pub, quarry)
##   A2 there    heard from its nearest spot (on the ground above the land; on the rail at a
##               station under it), each bed plays at its gain_db (to 0.5 dB)
##   A3 fades    from a spot between full_within and reach it plays, quieter than at full by 1 dB
##               or more and louder than silence, at level_at's level (to 0.5 dB)
##   A4 outside  from a spot past its reach (reach + 30 m), it is stopped; and from every A2 spot
##               every other place's bed whose reach does not cover it is stopped too
##   A5 side     a metro platform's bed is stopped on the street straight above the station (it is
##               heard only under the land), and an "above" place's bed is stopped in the station
##   A6 station  a place that plays a radio station ("station" in its file) holds, at its spot, the
##               song the station is broadcasting, within 1 s of the broadcast's place in it
##   A7 next     when the station's song ends (the radio's clock is moved to 1.5 s before its end, as
##               tools/radio.gd does), a station's place is playing the next song 3 s later, within
##               1 s of the broadcast
##   A8 one copy while the listener's own car plays the place's station the place is stopped, and it
##               plays again when the car is on another station
##   A9 in a car the same with the player sitting in a real car whose radio is tuned: on the place's
##               station the place is stopped; on another station, or switched off, it plays
## Made faults: --placesound-break=range (every bed at full however far off): A3 and A4 must FAIL;
## --placesound-break=station (a station's place half a track off its broadcast): A6 must FAIL;
## --placesound-break=stuck (a station's place never takes the next song): A7 must FAIL;
## --placesound-break=double (the place plays on beside the car's radio): A8 must FAIL.
## Ends PLACESOUND: PASS or PLACESOUND: FAIL.

const WANT := ["base:chapel", "base:farm", "base:metro", "base:mill", "base:pub", "base:quarry"]
const SETTLE_S := 1.2            # longer than any place's ease_s (0.5)

var other_station := "example:open_frequency"     # one no place plays
var main: Node
var ps: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	ps = main.place_sound
	var waited := 0.0
	while (not ps._made or _any_empty()) and waited < 20.0:
		await get_tree().create_timer(0.25).timeout
		waited += 0.25
		var city = main.city
		if city.get("ways") != null and city.ways.get("lines") != null and city.ways.lines.stations.is_empty() and city.ways.lines.land.is_valid():
			city.ways.lines._make(city.cell_size)       # (the stations are made when the first square asks: this one asks for them)
	# A1: check the installed places before adding a test-only station bed.
	var ids: Array = ps.places.map(func(p): return p["id"])
	if Mods.dir_of("namelesswalaby").is_empty():
		_say(not ids.has("namelesswalaby:platform_music") and not ids.has("namelesswalaby:pub_music"),
			"A1 the optional music beds are absent")
		var bed: Dictionary = ps.places.filter(func(p): return p["id"] == "base:pub")[0].duplicate()
		bed["id"] = "test:station"
		bed["station"] = "test:bed"
		var tracks: Array = []
		var streams: Array = []
		for seconds in [12, 14]:
			var tone := AudioStreamWAV.new()
			tone.mix_rate = 8000
			tone.format = AudioStreamWAV.FORMAT_8_BITS
			var samples := PackedByteArray()
			samples.resize(seconds * tone.mix_rate)
			tone.data = samples
			tracks.append({"title": "Test %d" % seconds})
			streams.append(tone)
		main.radio.stations["test:bed"] = {"order": "list", "tracks": tracks, "gain_db": 0.0}
		main.radio._streams["test:bed"] = streams
		main.radio._lengths["test:bed"] = [12.0, 14.0]
		var player := AudioStreamPlayer.new()
		player.bus = "Ambience"
		ps.add_child(player)
		bed["player"] = player
		ps.places.append(bed)
	else:
		other_station = "namelesswalaby:small_hours"
		_say(ids.has("namelesswalaby:platform_music") and ids.has("namelesswalaby:pub_music"),
			"A1 the music mod supplies the platform and pub beds")
	for w: String in WANT:
		_say(w in ids, "A1 places: %s is read" % w)
	for p: Dictionary in ps.places:
		var pl: AudioStreamPlayer = p["player"]
		var has: bool = pl.stream != null
		if p["station"] != "":      # (a station's place has no loop of its own: the station must be on the dial, its files readable)
			has = main.radio.stations.has(p["station"]) and main.radio.ready_to_play(p["station"], true) and not main.radio.what_is_on(p["station"]).is_empty()
		_say(has and str(pl.bus) == "Ambience" and (p["anchors"] as Array).size() > 0,
			"A1 places: %s: %s %s, bus %s, %d spots on the map" % [p["id"], "station " + p["station"] if p["station"] != "" else "loop", "loaded" if has else "MISSING", pl.bus, (p["anchors"] as Array).size()])
	var spots: Dictionary = {}
	for p: Dictionary in ps.places:
		if (p["anchors"] as Array).is_empty():
			continue
		var a: Vector3 = p["anchors"][0]
		spots[p["id"]] = _ear(p, a)
	# Follow the normal to MillFalls' crest, starting at its middle 3D emitter.
	for p: Dictionary in ps.places:
		if p["id"] != "base:mill" or main.map_id != "base:region":
			continue
		var last := INF
		for metres in [3, 15, 40, 80, 125]:
			var at: Vector3 = Vector3(-6383.61, 0, -6659.47) + Vector3(0.7852, 0, 0.6193) * metres
			await _hear(_ear(p, at))
			var reading := _state(p)
			var level := float(reading.volume_db) if reading.playing else -80.0
			_say(absf(reading.d - metres) < 0.1 and level < last - 3.0 and reading.playing == (metres < 120),
					"Mill crest at %d m, %.1f dB" % [metres, level])
			last = level
	# A2, and A4's second half
	for p: Dictionary in ps.places:
		if not spots.has(p["id"]):
			continue
		await _hear(spots[p["id"]])
		var r := _state(p)
		_say(r["playing"] and absf(r["volume_db"] - p["gain_db"]) <= 0.5,
			"A2 there: %s at its spot (%.1f m): %s at %.1f dB (gain %.1f)" % [p["id"], r["d"], "playing" if r["playing"] else "stopped", r["volume_db"], p["gain_db"]])
		for o: Dictionary in ps.places:
			if o == p:
				continue
			var ro := _state(o)
			var covered: bool = ps.level_at(o, spots[p["id"]], _under(spots[p["id"]])) > ps.SILENT and not ps.break_range
			if not covered:
				_say(not ro["playing"], "A4 outside: from %s's spot, %s (%.0f m off, reach %.0f) is %s" % [p["id"], o["id"], ro["d"], o["reach"], "PLAYING" if ro["playing"] else "stopped"])
	# A3 and A4
	for p: Dictionary in ps.places:
		if not spots.has(p["id"]):
			continue
		var span: float = p["reach"] - p["full"]
		var radii: Array = [0.5, 0.6, 0.7, 0.8, 0.4].map(func(f): return p["full"] + f * span)
		var at = _away(p, radii, p["full"] + 0.35 * span, p["reach"] - 2.0)     # (the cos curve is under 1 dB down until a third of the way)
		if at == null:
			_say(false, "A3 fades: %s: no spot found between %.0f and %.0f m" % [p["id"], p["full"], p["reach"]])
		else:
			await _hear(at)
			var r := _state(p)
			var want: float = ps.level_at(p, at, _under(at))
			if ps.break_range:
				want = _honest(p, at)
			_say(r["playing"] and r["volume_db"] < p["gain_db"] - 1.0 and r["volume_db"] > ps.SILENT + 1.0 and absf(r["volume_db"] - want) <= 0.5,
				"A3 fades: %s at %.1f m (full %.0f, reach %.0f): %s at %.1f dB, wanted %.1f" % [p["id"], r["d"], p["full"], p["reach"], "playing" if r["playing"] else "stopped", r["volume_db"], want])
		var out = _away(p, [p["reach"] + 30.0, p["reach"] + 60.0], p["reach"] + 1.0, INF)
		if out == null:
			_say(false, "A4 outside: %s: no spot found past %.0f m" % [p["id"], p["reach"]])
		else:
			await _hear(out)
			var r := _state(p)
			_say(not r["playing"], "A4 outside: %s at %.1f m (reach %.0f): %s at %.1f dB" % [p["id"], r["d"], p["reach"], "PLAYING" if r["playing"] else "stopped", r["volume_db"]])
	# A5
	for p: Dictionary in ps.places:
		if p["where"] != "under" or not spots.has(p["id"]):
			continue
		var below: Vector3 = spots[p["id"]]
		var above := Vector3(below.x, main.city.surface(below.x, below.z) + 1.6, below.z)
		if _under(above):
			_say(false, "A5 side: %s: the street above its station is under the land too" % p["id"])
			continue
		await _hear(above)
		var r := _state(p)
		_say(not r["playing"], "A5 side: %s on the street above its station (%.1f m): %s" % [p["id"], r["d"], "PLAYING" if r["playing"] else "stopped"])
		await _hear(below)
		for o: Dictionary in ps.places:
			if o["where"] == "above":
				var ro := _state(o)
				_say(not ro["playing"], "A5 side: %s in the station: %s" % [o["id"], "PLAYING" if ro["playing"] else "stopped"])
	# A6
	for p: Dictionary in ps.places:
		if p["station"] == "" or not spots.has(p["id"]):
			continue
		await _hear(spots[p["id"]])
		var pl: AudioStreamPlayer = p["player"]
		var on: Dictionary = main.radio.what_is_on(p["station"])
		var off: float = absf(pl.get_playback_position() - float(on.get("at", INF)))
		_say(pl.playing and not on.is_empty() and pl.stream == on["stream"] and off < 1.0,
			"A6 station: %s at its spot: %s \"%s\" of %s, %.0f ms from the broadcast (%.1f s into its %.1f s)" % [p["id"], "playing" if pl.playing else "STOPPED",
				on.get("title", "?"), p["station"], off * 1000.0, float(on.get("at", -1.0)), float(on.get("length", -1.0))])
	# A7
	for p: Dictionary in ps.places:
		if p["station"] == "" or not spots.has(p["id"]):
			continue
		await _hear(spots[p["id"]])
		var pl: AudioStreamPlayer = p["player"]
		var was: Dictionary = main.radio.what_is_on(p["station"])
		if was.is_empty():
			_say(false, "A7 next: %s: its station is playing nothing" % p["id"])
			continue
		main.radio._base += float(was["length"]) - float(was["at"]) - 1.5
		await get_tree().create_timer(3.0).timeout
		var on: Dictionary = main.radio.what_is_on(p["station"])
		var off: float = absf(pl.get_playback_position() - float(on.get("at", INF)))
		_say(pl.playing and not on.is_empty() and int(on["index"]) != int(was["index"]) and pl.stream == on["stream"] and off < 1.0,
			"A7 next: %s: \"%s\" ended and it is %s \"%s\", %.0f ms from the broadcast (%.1f s in)" % [p["id"], was.get("title", "?"),
				"playing" if pl.playing and pl.stream == on.get("stream") else "NOT playing", on.get("title", "?"), off * 1000.0, float(on.get("at", -1.0))])
	# A8
	for p: Dictionary in ps.places:
		if p["station"] == "" or not spots.has(p["id"]):
			continue
		ps.own_station_test = p["station"]
		await _hear(spots[p["id"]])
		var same: bool = (p["player"] as AudioStreamPlayer).playing
		ps.own_station_test = other_station
		await _hear(spots[p["id"]])
		var other: bool = (p["player"] as AudioStreamPlayer).playing
		_say(not same and other, "A8 one copy: %s: with the car on its station it is %s, with the car on another it is %s" % [p["id"],
			"PLAYING" if same else "stopped", "playing" if other else "STOPPED"])
	ps.own_station_test = null
	# A9: the same from a real car: the player sits in a sedan and its radio is tuned, so the game's
	# own reading of "my car's station" is what silences the place.
	var me: Node3D = main.local_player()
	var park: Vector3 = main.ground(Vector3(me.global_position.x + 4.0, 0.6, me.global_position.z))
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(), park))
	await get_tree().create_timer(1.0).timeout
	var car: Node3D = main.find_entity("base:sedan", park, 3.0)
	if car != null:
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await get_tree().create_timer(1.0).timeout
	if car == null or me.vehicle != car:
		_say(false, "A9 in a car: no car to sit in")
	else:
		for p: Dictionary in ps.places:
			if p["station"] == "" or not spots.has(p["id"]):
				continue
			main.radio.ask(car, p["station"])
			await _hear(spots[p["id"]])
			var same: bool = (p["player"] as AudioStreamPlayer).playing
			main.radio.ask(car, other_station)
			await _hear(spots[p["id"]])
			var other: bool = (p["player"] as AudioStreamPlayer).playing
			main.radio.ask(car, "")
			await _hear(spots[p["id"]])
			var off: bool = (p["player"] as AudioStreamPlayer).playing
			_say(not same and other and off, "A9 in a car: %s: car on its station %s, on another %s, radio off %s" % [p["id"],
				"PLAYING" if same else "stopped", "playing" if other else "STOPPED", "playing" if off else "STOPPED"])
	ps.ear_override = null
	if main.radio.stations.has("test:bed"):
		main.radio.forget_station("test:bed")
		main.radio.stations.erase("test:bed")
	print("PLACESOUND: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly(0 if failed == 0 else 1)


func _any_empty() -> bool:
	for p: Dictionary in ps.places:
		if (p["anchors"] as Array).is_empty():
			return true
	return false


## Where a listener stands at spot a: on the ground for an "above" place; at head height on the rail
## for an "under" one.
func _ear(p: Dictionary, a: Vector3) -> Vector3:
	if p["where"] == "under":
		return a + Vector3(0, 1.6, 0)
	return Vector3(a.x, main.city.surface(a.x, a.z) + 1.6, a.z)


func _under(at: Vector3) -> bool:
	return not (main.city.under_at(at) as Dictionary).is_empty()


## A spot near one of the place's spots, `r` metres off (r from the list, first that serves), whose
## distance to the nearest of its spots is within [lo, hi] and, inside the reach, on the place's
## side of the land; null if none. Above the land it looks in 16 directions; under it, along the
## line both ways from the station (off to the side is rock, not tunnel).
func _away(p: Dictionary, radii: Array, lo: float, hi: float):
	for a: Vector3 in p["anchors"]:
		var dirs: Array = []
		if p["where"] == "under":
			for st: Dictionary in main.city.ways.lines.stations:
				var xf: Transform3D = st["xf"]
				if xf.origin.is_equal_approx(a):
					dirs = [xf.basis.z, -xf.basis.z]
		else:
			for i in 16:
				dirs.append(Vector3(cos(TAU * i / 16.0), 0.0, sin(TAU * i / 16.0)))
		for r: float in radii:
			for dir: Vector3 in dirs:
				var flat: Vector3 = a + dir * r
				var at := _ear(p, flat) if p["where"] == "above" else flat + Vector3(0, 1.6, 0)
				if p["where"] == "above" and _under(at):
					continue
				var d: float = ps.distance(p, at)
				if d >= lo and d <= hi:
					if p["where"] == "under" and not _under(at) and hi < INF:
						continue
					return at
	return null


## level_at as it is without the made fault (so A3 reports what it should have been).
func _honest(p: Dictionary, at: Vector3) -> float:
	ps.break_range = false
	var v: float = ps.level_at(p, at, _under(at))
	ps.break_range = true
	return v


func _hear(at: Vector3) -> void:
	ps.ear_override = at
	await get_tree().create_timer(SETTLE_S).timeout


func _state(p: Dictionary) -> Dictionary:
	var pl: AudioStreamPlayer = p["player"]
	return {"playing": pl.playing, "volume_db": pl.volume_db - float(p["trim"]), "d": p["d"]}      # (a station's track has a trim of its own over the place's level)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("PLACESOUND %s: %s" % ["ok" if ok else "FAIL", what])
