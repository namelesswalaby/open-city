extends Node
## Development tool: sit in a car and listen to every station in turn.
##     -- --host --radio            four seconds of each station, then off, then quit
##     -- --host --radio=20         twenty seconds of each
## With a window you hear it. Either way it prints, for each station: what was on, how
## far the player was from where the broadcast was, and the loudest the "Radio" bus got
## (so "is anything coming out?" has an answer without ears).
## Claude Radio can be tuned. Claudia's old station and a made-up off-air station cannot.
## Then it checks one track ending and the next starting, and another car's radio heard
## from the street. Ends with RADIO: PASS or FAIL.

var main: Node
var each := 4.0
const DUMMY_BASE := 0.15
const SONG_SETTLE := 0.6      # s: a verdict asked this soon after a song began waits this long first
const DUMMY_DRIFT := 0.12
var failed := 0


func run(m: Node) -> void:
	main = m
	Hooks.on("player_told", func(i): print("RADIO told: %s" % i.get("text", "")))      # (a car refused its place says so here)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	_say(main.check_radio_stations(), "the dial, track lengths and timetable pass the game's checks")
	if multiplayer.is_server() and "--listen-guest" in OS.get_cmdline_user_args():
		await _listen_to_guest()
		return
	var me: Node3D = main.local_player()
	var radio: Node = main.radio
	var at: Vector3 = main.ground(Vector3(me.global_position.x + 4.0, 0.6, me.global_position.z))      # (main.ground adds the ground's height)
	var had: Array = get_tree().get_nodes_in_group("vehicles")
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(), at))
	await _wait(1.0)
	var car: Node3D = _asked_for(had, me)
	if car == null:
		print("RADIO FAIL: no car")
		print("RADIO: FAIL")
		get_tree().quit(0 if failed == 0 else 1)
		return
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)
	_say(me.vehicle == car and radio.stations.has(car.radio), "in the car, and its radio came on (%s)" % car.radio)
	print("RADIO %d stations on the dial: %s" % [radio.dial.size(), ", ".join(radio.dial.map(func(id): return "%s (%.1f)" % [radio.stations[id]["name"], radio.stations[id]["dial"]]))])
	var claude := "base:claude_radio"
	var present: Array = radio.dial.filter(func(id): return "claud" in str(id).to_lower() or "claud" in str(radio.stations[id]["name"]).to_lower())
	radio.ask(car, "")
	await _wait(0.8)
	var chosen: String = radio.step(-1)
	if chosen != claude:
		await _wait(0.8)
		chosen = radio.step(-1)
	await _wait(0.8)
	_say(present == [claude] and chosen == claude and car.radio == claude and radio.dial.size() >= 2,
		"Claude Radio is on the dial (%s), Claudia's station is off it, and the car tuned to %s" % [present, car.radio])
	if "--dial-picture" in OS.get_cmdline_user_args() and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://.test/pictures/nam202-car.png")
	var probe := preload("res://core/radio.gd").new()
	var folder: String = radio.stations.get(claude, {}).get("dir", "")
	probe._add_station("test:off_air", folder, {"off_air": true, "tracks": ["idle_process.ogg"]})
	_say(not probe.stations.has("test:off_air"), "the made-up off-air station is excluded")
	probe.free()
	radio.request_tune.rpc_id(1, main.get_path_to(car), "base:claudia")
	await _wait(0.8)
	_say(car.radio == claude, "a request for Claudia's old station leaves the car on Claude Radio")
	var bus := AudioServer.get_bus_index("Radio")
	# Item 295: the dummy audio clock drifts. A headless network test uses the
	# game's resync limit and must measure actual signal on Radio and Master.
	var guest := not multiplayer.is_server()
	var limit: float = radio.SEEK_IF_OFF_BY if guest and DisplayServer.get_name() == "headless" else 0.35
	# The host, headless: the dummy sound driver's clock runs about a tenth slow, in steps, so a player
	# that started in step reads 300 to 430 ms behind after four seconds, and a flat 350 ms judged the
	# driver, not the radio (Iterations 646, 658). There the limit starts at DUMMY_BASE and grows by
	# DUMMY_DRIFT a second listened: 224 ms at the first sample, 630 ms at the last. Measured over 199
	# samples: never more than 45 ms past 120 ms a second. With a window the limit is 350 ms as before.
	var dummy := not guest and DisplayServer.get_name() == "headless"
	if not multiplayer.is_server():
		if "--mute-test-radio" in OS.get_cmdline_user_args() and bus >= 0:
			AudioServer.set_bus_mute(bus, true)   # this test process only, no change to saved settings
		for channel in ["Master", "Radio", "RadioMusic"]:
			var index := AudioServer.get_bus_index(channel)
			_say(index >= 0 and not AudioServer.is_bus_mute(index), "%s bus available and unmuted" % channel)
	var stops: Array = radio.dial
	var full := not Mods.dir_of("namelesswalaby").is_empty()
	_say(stops.size() == (12 if full else 2), "all stations on the dial")
	radio.ask(car, "")
	await _wait(0.8)
	for id: String in stops + [""]:
		var key := InputEventKey.new()
		key.physical_keycode = KEY_PERIOD
		key.pressed = true
		radio._unhandled_input(key)
		_say(radio.station_of(car) == id, "period tuned to %s" % id)
		var loudest := -200.0
		var mix := -200.0
		var worst_off := 0.0
		var worst_over := -INF      # the furthest past its limit; in step means never past it
		var on: Dictionary = {}
		var t := 0.0
		var started := Time.get_ticks_msec()
		var worst_sample := ""
		while t < each:
			await get_tree().process_frame
			t += get_process_delta_time()
			if t < 0.6:           # (give the files time to be read, the first time)
				continue
			loudest = maxf(loudest, maxf(AudioServer.get_bus_peak_volume_left_db(bus, 0), AudioServer.get_bus_peak_volume_right_db(bus, 0)))
			if guest:
				mix = maxf(mix, maxf(AudioServer.get_bus_peak_volume_left_db(0, 0), AudioServer.get_bus_peak_volume_right_db(0, 0)))
			var h: Dictionary = radio.heard()
			on = radio.what_is_on(id) if id != "" else {}
			if h["playing"] and h["station"] == id:
				var offset := absf(float(h["at"]) - float(h["should_be_at"]))
				# On a one-track loop, 30.5 and 0.1 can be 0.2 seconds apart.
				if not on.is_empty() and radio.stations[id]["tracks"].size() == 1:
					offset = minf(offset, absf(float(on["length"]) - offset))
				worst_off = maxf(worst_off, offset)
				var over := offset - (DUMMY_BASE + DUMMY_DRIFT * t if dummy else 0.35)
				if over > worst_over:
					worst_sample = "elapsed %.3f s, game %.3f s, player %.3f s, broadcast %.3f s, since mix %.3f s" % [
						(Time.get_ticks_msec() - started) / 1000.0, t, h["at"], h["should_be_at"], AudioServer.get_time_since_last_mix()]
					worst_over = over
		if id == "":
			print("RADIO off: the bus peaked at %.1f dB" % loudest)
			_say(not radio._inside.playing and loudest < -60.0, "switched off, it is silent")
		else:
			print("RADIO worst sample: ", worst_sample)
			print("RADIO %s: \"%s\" (track %d of %d), %.1f s into its %.1f s; the player was never more than %.0f ms from the broadcast; the bus peaked at %.1f dB" % [
				radio.stations[id]["name"], on.get("title", "?"), int(on.get("index", -1)) + 1, radio.stations[id]["tracks"].size(), on.get("at", -1.0), on.get("length", -1.0), worst_off * 1000.0, loudest])
			# A song that began in the last moment: the player takes the new track a step or two later and fades
			# it in, so "playing" asked at once is false by chance (a guest's run, Iteration 662: Breakline 0.1 s
			# into "Last Call"). Wait for the change to be over, then ask.
			if not on.is_empty() and float(on.get("at", 9.0)) < SONG_SETTLE:
				await _wait(SONG_SETTLE)
			_say(car.radio == id and radio.heard()["playing"] and (worst_off < limit if guest else worst_over < 0.0), "%s is playing, in step with its broadcast%s" % [radio.stations[id]["name"],
				"" if worst_over < 0.0 or guest else " (%.0f ms past its limit)" % (worst_over * 1000.0)])
			if guest:
				_say(loudest > -60.0 and mix > -60.0, "guest Radio %.1f dB and Master %.1f dB" % [loudest, mix])
			if DisplayServer.get_name() != "headless":
				_say(loudest > -40.0, "and sound is coming out of the bus")
	var back := InputEventKey.new()
	back.physical_keycode = KEY_COMMA
	back.pressed = true
	radio._unhandled_input(back)
	await _wait(0.8)
	_say(car.radio == stops.back(), "comma tuned back to %s" % car.radio)
	# A station first tuned to comes on at once, its lengths kept (Iteration 666): the one with the most tracks,
	# read whole so that its lengths are kept, then forgotten as if never tuned to, then tuned to. Reading all
	# its files first took 1.6 to 2.1 s (--break-radio=nokeep: FAIL).
	var big: String = radio.dial[0]
	for id: String in radio.dial:
		if radio.stations[id]["tracks"].size() > radio.stations[big]["tracks"].size():
			big = id
	radio.ready_to_play(big, true)
	radio.forget_station(big)
	var read_before: int = radio.stats["tracks_read"]
	radio.ask(car, big)
	var tuned := Time.get_ticks_msec()
	while not (radio.heard()["playing"] and radio._inside.stream != null) and Time.get_ticks_msec() - tuned < 6000:
		await get_tree().process_frame
	var came_on := Time.get_ticks_msec() - tuned
	var read_for_it: int = radio.stats["tracks_read"] - read_before
	_say(radio.heard()["playing"] and radio._inside.stream != null and came_on < 1000 and read_for_it <= 2, "%s (%d tracks), first tuned to, is playing within 1 s having read no more than 2 of its files: %d ms, %d read" % [radio.stations[big]["name"], radio.stations[big]["tracks"].size(), came_on, read_for_it])
	radio.ask(car, "")
	await _wait(0.5)
	if not multiplayer.is_server():
		var report: String = main.lag_recorder.copy_text()
		var join_line := report.get_slice("\n", 1)
		print("RADIO join check: ", join_line.left(210))
		_say(join_line.begins_with("Guest join (first ") and "longest gap" in join_line
			and "Master sampled peak" in join_line and "muted now false" in join_line
			and main.lag_recorder._join_last - main.lag_recorder._join_start >= 5000000
			and main.lag_recorder._join_frames > 1, "guest report covers connection and mixer")
		# Only the host can move the station clock and set up the parked car below.
		_say(not radio.dial.is_empty() and me.vehicle == car and car.driver_id == multiplayer.get_unique_id(),
			"the guest drove the car and received the station list")
		if "--visit-beds" in OS.get_cmdline_user_args():
			await _visit_beds(me)
		print("RADIO guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit(0 if failed == 0 else 1)
		return
	# One track ending and the next beginning: the clock is put a second and a half before
	# the end of whatever is playing on the station with the most tracks. (It used to be the
	# first station on the dial; since Open Frequency, which has one track and so never
	# "moves on" to a different one, that could not pass.)
	var first: String = radio.dial[0]
	for d in radio.dial:
		if radio.stations[d]["tracks"].size() > radio.stations[first]["tracks"].size():
			first = d
	radio.ask(car, first)
	await _wait(0.8)
	var was: Dictionary = radio.what_is_on(first)
	radio._base += float(was["length"]) - float(was["at"]) - 1.5
	var silent := 0.0
	var t2 := 0.0
	var moved_on := false           # heard playing a different track from the one that was ending
	while t2 < 3.5:
		await get_tree().process_frame
		t2 += get_process_delta_time()
		if not radio._inside.playing:
			silent += get_process_delta_time()
		var now_heard: Dictionary = radio.heard()
		if now_heard["playing"] and now_heard["index"] != was["index"]:
			moved_on = true
	var then: Dictionary = radio.heard()
	var next_one: Dictionary = radio.what_is_on(first)
	print("RADIO track change on %s: \"%s\" ended and \"%s\" began; the player was silent for %.0f ms between them and is now %.0f ms from the broadcast" % [
		radio.stations[first]["name"], was["title"], next_one.get("title", "?"), silent * 1000.0, absf(float(then["at"]) - float(then["should_be_at"])) * 1000.0])
	_say(moved_on and then["playing"] and then["index"] == next_one["index"] and absf(float(then["at"]) - float(then["should_be_at"])) < 0.35 and silent < 0.3,
		"when a track ends the next one starts, in step")
	# Someone else's radio, heard from the street: get out, and a second car with someone in it drives... stands close by.
	me._use()
	await _wait(0.8)
	var by: Vector3 = main.ground(Vector3(me.global_position.x - 5.0, 0.6, me.global_position.z))
	had = get_tree().get_nodes_in_group("vehicles")
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(), by))
	await _wait(1.0)
	var theirs: Node3D = _asked_for(had, me)
	if theirs:
		theirs.driver_id = 99            # (somebody is in it, as far as the radio can tell)
		radio.tune(theirs, radio.dial[radio.dial.size() - 1])
		await _wait(1.0)
		var outside: Node = radio._outside[0] if radio._outside[0].playing else radio._outside[1]
		var their_on: Dictionary = radio.what_is_on(theirs.radio)
		var near_ok: bool = not radio._inside.playing and outside.playing and outside.stream == their_on["stream"] and outside.global_position.distance_to(theirs.global_position) < 1.5 			and absf(outside.get_playback_position() - float(their_on["at"])) < 0.35
		var out_bus := AudioServer.get_bus_index("RadioOutside")
		var out_level: float = maxf(AudioServer.get_bus_peak_volume_left_db(out_bus, 0), AudioServer.get_bus_peak_volume_right_db(out_bus, 0))
		theirs.driver_id = 0             # they get out: an empty car is silent
		await _wait(0.8)
		var empty_quiet: bool = not radio._outside[0].playing and not radio._outside[1].playing
		theirs.driver_id = 99
		theirs.position += Vector3(0, 0, 60.0)       # and too far away to hear
		await _wait(0.8)
		var far_quiet: bool = not radio._outside[0].playing and not radio._outside[1].playing
		theirs.driver_id = 0
		print("RADIO from the street: a car %.1f m away with someone in it, on %s: placed at the car, in step, the RadioOutside bus peaked at %.1f dB; silent once empty: %s; silent 60 m away: %s" % [
			me.global_position.distance_to(by), radio.stations[radio.dial[radio.dial.size() - 1]]["name"], out_level, empty_quiet, far_quiet])
		_say(near_ok and empty_quiet and far_quiet, "another car's radio is heard from the street while someone is in it and it is near")
	else:
		_say(false, "a second car arrived")
	if "--visit-beds" in OS.get_cmdline_user_args():
		await _visit_beds(me)
	print("RADIO files read in %d ms; players started %d times, moved to keep in step %d times" % [radio.stats["load_ms"], radio.stats["starts"], radio.stats["seeks"]])
	print("RADIO: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## Listen to the guest's car from the street, using the host's own outside players.
func _listen_to_guest() -> void:
	var radio: Node = main.radio
	var heard: Array = []
	var until := Time.get_ticks_msec() + 200000
	while Time.get_ticks_msec() < until and heard.size() < radio.dial.size():
		await get_tree().process_frame
		for i in radio._outside.size():
			var car: Node = radio._outside_cars[i]
			var player: Node = radio._outside[i]
			if not is_instance_valid(car) or car.driver_id not in multiplayer.get_peers() or not player.playing:
				continue
			var id: String = car.radio
			if id in heard or id.is_empty():
				continue
			var on: Dictionary = radio.what_is_on(id)
			if on.is_empty() or player.stream != on["stream"]:
				continue
			var drift := absf(player.get_playback_position() - float(on["at"]))
			if drift < radio.SEEK_IF_OFF_BY:
				heard.append(id)
				print("RADIO host heard %s from the guest's car, %.0f ms from broadcast" % [id, drift * 1000])
				until = Time.get_ticks_msec() + 30000
	_say(heard.size() == radio.dial.size(), "the host heard the guest's car on %d of %d stations" % [heard.size(), radio.dial.size()])
	if failed == 0:
		# Keep the host up through the guest's walk to the metro and pub.
		until = Time.get_ticks_msec() + 120000
		while not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() < until:
			await get_tree().process_frame
		_say(multiplayer.get_peers().is_empty(), "the guest finished and left")
	print("RADIO host: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


## Take the listener to the real places without replacing the game's ear or its beds.
func _visit_beds(me: Node3D) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(1.0)
	var ps: Node = main.place_sound
	var installed := not Mods.dir_of("namelesswalaby").is_empty()
	for id in ["base:metro", "base:pub"]:
		var base: Array = ps.places.filter(func(p): return p["id"] == id)
		if base.is_empty() or base[0]["anchors"].is_empty():
			_say(false, "%s has a spot on the map" % id)
			continue
		var at: Vector3 = base[0]["anchors"][0]
		if id == "base:pub":
			# The walk-in building in the Stanehollow pub block.
			at += Vector3(22.5, 0, 34.0)
			at.y = main.city.surface(at.x, at.z)
		var until := Time.get_ticks_msec() + 5000
		while Time.get_ticks_msec() < until:
			me.global_position = at + Vector3.UP * 0.1
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		var music: Array = ps.places.filter(func(p): return p["station"] != "" and p["player"].playing)
		var playing: Array = music.map(func(p): return p["station"])
		var under: bool = not main.city.under_at(ps.ear()).is_empty()
		_say(me.vehicle == null and under == (id == "base:metro") and base[0]["player"].playing
			and playing == (["namelesswalaby:bossa_azul"] if installed else []),
			"%s on foot, ambient bed %s, station beds %s" % [id, base[0]["player"].playing, playing])


## The sedan just asked for: the nearest that was not there before (`had`). It may stand to any side of the
## asker (core/vehicle.gd find_near). Never the town's parked sedan 7 m from the start: taking that is
## theft, and the police took the driver out of it part way through.
func _asked_for(had: Array, me: Node3D) -> Node3D:
	var best: Node3D = null
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if not had.has(v) and v.get("def_id") == "base:sedan" and v.position.distance_to(me.global_position) < 12.0 \
				and (best == null or v.position.distance_to(me.global_position) < best.position.distance_to(me.global_position)):
			best = v
	return best


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _say(ok: bool, what: String) -> void:
	print("RADIO %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
