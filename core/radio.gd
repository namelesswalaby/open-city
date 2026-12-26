extends Node
const Options := preload("res://core/options.gd")
## Car radios.
##
## A station is a folder: <mod>/radio/<station>/ with audio files in it (.ogg, .wav, .mp3)
## and, if you want titles and an order, a station.json. See mods/base/radio/README.md.
## Any mod can add stations; the base game's are stand-ins made by tools/make_radio.py.
##
## How it works
## - A station is a broadcast: it plays round the clock whether anyone listens or not.
##   What is on is worked out from one clock (the host's, see now()) and the lengths of
##   the station's tracks, so every machine tuned to a station hears the same moment of
##   the same track, and getting into a car drops you into the middle of something.
## - Each car has a `radio`: a station id, "" for off, or "?" for never yet switched on.
##   The host decides it (request_tune) and shares it. The first time a player gets into
##   a car the host switches it to that car's own station; after that it stays as left.
## - Nothing is sent about the sound itself. Each machine plays its own copy of the files
##   (the mod check on joining makes sure both have the same ones).
## - What you hear: the radio of the car you are in, plain stereo on the "Radio" bus; and
##   the radios of the nearest occupied cars from outside, muffled, placed in the world,
##   on the "RadioOutside" bus. Put your own effects on either bus. Each track plays on a
##   bus under them by its kind (kind_of): RadioMusic or RadioHosts, RadioOutsideMusic or
##   RadioOutsideHosts, the options' "Radio music" and "Radio hosts" levels.
##
## For mods
##   main.radio.stations            id -> station (name, dial, about, tracks, ...)
##   main.radio.dial                station ids in dial order
##   main.radio.what_is_on(id)      what a station is playing right now
##   main.radio.tune(car, id)       host only: set a car's radio ("" = off)
##   Hooks: radio_tuned {vehicle, station, by}
##   Rule: base:radio (off = no car radios)

const KINDS := ["ogg", "wav", "mp3"]
const NEAR := 35.0                  # how far away (m) another car's radio can be heard
const OUTSIDE := 2                  # how many other cars' radios are played at once
const SEEK_IF_OFF_BY := 2.0         # a player this far (s) from where the broadcast is gets moved to it. 0.3 until item 295: a sound card whose clock ran a little apart from the game's (the dummy driver's runs some 5% slow) was moved back every few seconds, the music skipping; a radio needs no closer step between machines than this (tools/port_lessons.gd, --portlessons=sound, R1)
const FADE := 0.1                   # s: a player fades out before it is moved, stopped or changes track, and in after (item 290)

var main: Node
var stations: Dictionary = {}       # "mod:folder" -> {id, name, dial, about, order, gain_db, dir, tracks: [{file, path, title, by, gain_db}]}
var dial: Array = []                # station ids, by "dial" number then name
var stats := {"tunes": 0, "refused": 0, "starts": 0, "seeks": 0, "clock_words": 0, "clock_late_worst": 0.0, "load_ms": 0, "tracks_read": 0}
var volume_db := -5.0               # the "Radio" bus; music sits under gunshots (--radio-volume=DB)

var _streams: Dictionary = {}       # station id -> [AudioStream or null per track]
var _lengths: Dictionary = {}       # station id -> [seconds per track] (0 = could not be read)
var _loading: Dictionary = {}       # station id -> the worker task reading its files, while it does
# The lengths kept (Iteration 666). A station's clock needs every track's length, and reading 70 files for
# them left Claude Radio silent for 1.6 to 2.1 s when first tuned to, longer on a busy machine. So the
# lengths, once read, are kept in a file on this machine (by each file's path, size and time), and a station
# whose lengths are all kept is ready at once: its tracks are then read one at a time, the one that is on and,
# near its end, the one after it. The old games streamed their radio one file at a time for the same reason.
const LENGTHS_FILE := "user://radio_lengths.dat"
const READ_NEXT := 20.0             # s before a track ends: the one after it is read
var _kept: Dictionary = {}          # a track's path -> [size, time, seconds]
var _kept_read := false
var _track_tasks: Dictionary = {}   # "station#index" -> the worker task reading that one track
var _track_failed: Dictionary = {}  # "station#index" -> true: read, and no stream came of it
var break_nokeep := "--break-radio=nokeep" in OS.get_cmdline_user_args()   # tests: the kept lengths are not used (tools/radio.gd must fail)
var _base := 0.0                    # host: what the clock read when the game started
var _ref := []                      # guest: [the host's clock, the trains' clock at that same moment, this machine's time (ms) when it was told]
var break_word := "--break-radio=word" in OS.get_cmdline_user_args()   # tests: a guest's clock set by when the host's word came, as before (the bot's radio check must FAIL with --stall-every=300:400)
var _clock_wait := 0.0
var _wish: Array = []               # the local player's own retune, shown before the host confirms: [car, station, until (ms)]
var _inside: AudioStreamPlayer
var _outside: Array = []            # [AudioStreamPlayer3D]
var _outside_cars: Array = []       # the car each of those is playing for (or null)
var _pick_wait := 0.0
var _heard := ""                    # "station id#track" last announced on screen


func setup(m: Node) -> void:
	main = m
	_find_stations()
	# The clock starts somewhere in the first hour, so a new game does not always open on track one.
	_base = randf() * 3600.0
	volume_db = Options.value("radio")
	Options.bus("Radio", "radio", 0.0)
	var muffle := AudioEffectLowPassFilter.new()
	muffle.cutoff_hz = 800.0
	Options.bus("RadioOutside", "radio", -4.0, muffle)
	for kind in ["Music", "Hosts"]:          # under them, the options' "Radio music" and "Radio hosts"
		Options.bus("Radio" + kind, kind.to_lower(), 0.0, null, "Radio")
		Options.bus("RadioOutside" + kind, kind.to_lower(), 0.0, null, "RadioOutside")
	_inside = AudioStreamPlayer.new()
	_inside.bus = "RadioMusic"
	add_child(_inside)
	for i in OUTSIDE:
		var p := AudioStreamPlayer3D.new()
		p.bus = "RadioOutsideMusic"
		p.unit_size = 7.0
		p.max_distance = NEAR + 10.0
		add_child(p)
		_outside.append(p)
		_outside_cars.append(null)
	Hooks.on("vehicle_entered", _on_entered)


func _find_stations() -> void:
	stations.clear()
	for m in Mods.mods:
		var root := str(m["dir"]).path_join("radio")
		if not DirAccess.dir_exists_absolute(root):
			continue
		var folders: Array = Array(DirAccess.get_directories_at(root))
		folders.sort()
		for folder: String in folders:
			var dir := root.path_join(folder)
			var def: Dictionary = Mods.read_json(dir.path_join("station.json"))
			if bool(def.get("off_air", false)) and not "--break-radio=offair" in OS.get_cmdline_user_args():     # kept, and on nobody's dial (made fault, tools/radio.gd: it is)
				continue
			var tracks: Array = []
			if def.get("tracks") is Array:
				for t in def["tracks"]:
					var entry: Dictionary = t if t is Dictionary else {"file": str(t)}
					if FileAccess.file_exists(dir.path_join(str(entry.get("file", "")))):
						tracks.append(entry.duplicate())
					else:
						push_warning("Radio: %s lists %s, which is not there" % [dir, entry.get("file", "?")])
			else:       # no list: every audio file in the folder, by name
				var files: Array = Array(DirAccess.get_files_at(dir))
				files.sort()
				for f: String in files:
					if f.get_extension().to_lower() in KINDS:
						tracks.append({"file": f})
			var station_name := str(def.get("name", folder.replace("_", " ").capitalize()))
			for t: Dictionary in tracks:
				t["path"] = dir.path_join(str(t["file"]))
				if not t.has("title"):
					t["title"] = str(t["file"]).get_basename().replace("_", " ").capitalize()
				t["kind"] = kind_of(t, def, station_name)
			if tracks.is_empty():
				continue
			var id := "%s:%s" % [m["id"], folder]
			stations[id] = {"id": id, "name": str(def.get("name", folder.replace("_", " ").capitalize())), "dial": float(def.get("dial", 0.0)),
				"about": str(def.get("about", "")), "order": str(def.get("order", "list")), "gain_db": float(def.get("gain_db", 0.0)),
				"dir": dir, "tracks": tracks}
	dial = stations.keys()
	dial.sort_custom(func(a, b):
		var da: float = stations[a]["dial"]
		var db: float = stations[b]["dial"]
		return da < db if da != db else str(stations[a]["name"]) < str(stations[b]["name"]))


## Whether a track is "music" or "hosts" (talk), for the options' two radio levels: the
## track's own "kind" in station.json, else the station's "kind", else "hosts" when the
## track is by the station itself (Claude Radio's host between songs), else "music".
static func kind_of(track: Dictionary, station: Dictionary, station_name: String) -> String:
	var kind := str(track.get("kind", station.get("kind", "")))
	if kind == "":
		kind = "hosts" if str(track.get("by", "")) == station_name else "music"
	return "hosts" if kind == "hosts" else "music"


## The bus a player plays a track of this kind on (inside the car, or another car's from outside).
func bus_for(player: Node, kind: String) -> String:
	return ("Radio" if player == _inside else "RadioOutside") + ("Hosts" if kind == "hosts" else "Music")


## Let go of every stream before the engine shuts down.
func _exit_tree() -> void:
	for id in _loading:
		WorkerThreadPool.wait_for_task_completion(int(_loading[id]))
	_loading.clear()
	for key in _track_tasks:
		WorkerThreadPool.wait_for_task_completion(int(_track_tasks[key]))
	_track_tasks.clear()
	for p in [_inside] + _outside:
		if p != null and is_instance_valid(p):
			p.stop()
			p.stream = null
	_streams.clear()


# --- the clock ---

## Seconds on the radio's clock: the host's. A guest is told every two seconds what it read, and
## what the trains' clock read at that same moment, and runs on from there by the trains' clock,
## which is asked for there and back and keeps the quickest answer (core/trains.gd). So a word
## that comes late is still right. (It was taken as it came, for the time now: a machine that
## stood still for a quarter of a second as it came put its clock a quarter of a second back
## until the next word, and with it what is on and the people and cars in the distance.)
func now() -> float:
	if multiplayer.is_server() or _ref.is_empty():
		return _base + Time.get_ticks_msec() / 1000.0
	if not break_word and main.trains != null and main.trains.clock_known():
		return float(_ref[0]) + main.trains.now() - float(_ref[1])
	return float(_ref[0]) + (Time.get_ticks_msec() - int(_ref[2])) / 1000.0


## A guest has been told the time by the host (until then it does not play anything).
func clock_known() -> bool:
	return multiplayer.is_server() or not _ref.is_empty()


@rpc("authority", "call_remote", "unreliable")
func _clock(t: float, trains_t: float) -> void:
	# (How long ago the word was said, as far as this machine can tell: for reading a failure.)
	if main.trains != null and main.trains.clock_known():
		stats["clock_late_worst"] = maxf(float(stats["clock_late_worst"]), main.trains.now() - trains_t)
	stats["clock_words"] += 1
	_ref = [t, trains_t, Time.get_ticks_msec()]


# --- what is on ---

## Reads a station's files so their lengths are known. The first call starts it on a
## worker thread and returns false; with `wait` it is done at once (tests, and machines
## with no window, where a pause does not matter).
func ready_to_play(id: String, wait: bool = false) -> bool:
	if _lengths.has(id):
		return true
	if not stations.has(id):
		return false
	var paths: Array = stations[id]["tracks"].map(func(t): return t["path"])
	if wait:
		var got: Array = _read(paths)
		_loaded(id, got[0], got[1], got[2])
		return true
	var kept := _kept_lengths(paths)
	if not kept.is_empty() and not _loading.has(id):
		var none: Array = []
		none.resize(paths.size())
		_streams[id] = none             # (each read when it is on: _want)
		_lengths[id] = kept
		return true
	if not _loading.has(id):
		# (The task's number is kept and the task collected when it is done: a task never
		# collected crashed the game on the way out.)
		_loading[id] = WorkerThreadPool.add_task(func():
			var got: Array = _read(paths)
			_loaded.call_deferred(id, got[0], got[1], got[2]))
	return false


static func _read(paths: Array) -> Array:
	var began := Time.get_ticks_msec()
	var streams: Array = []
	var lengths: Array = []
	for path: String in paths:
		var s: AudioStream = null
		match path.get_extension().to_lower():
			"ogg":
				s = AudioStreamOggVorbis.load_from_file(path)
			"wav":
				s = AudioStreamWAV.load_from_file(path)
			"mp3":
				s = AudioStreamMP3.load_from_file(path)
		streams.append(s)
		lengths.append(s.get_length() if s else 0.0)
	return [streams, lengths, Time.get_ticks_msec() - began]


func _loaded(id: String, streams: Array, lengths: Array, took: int) -> void:
	if _loading.has(id):
		WorkerThreadPool.wait_for_task_completion(int(_loading[id]))
		_loading.erase(id)
	if _lengths.has(id):
		return
	_streams[id] = streams
	_lengths[id] = lengths
	stats["load_ms"] += took
	stats["tracks_read"] += lengths.size()
	_keep_lengths(stations[id]["tracks"].map(func(t): return t["path"]), lengths)
	for i in lengths.size():
		if float(lengths[i]) <= 0.0:
			push_warning("Radio: could not read %s" % stations[id]["tracks"][i]["path"])


## The kept lengths of these files, or [] unless every one is kept for the file as it is now.
func _kept_lengths(paths: Array) -> Array:
	if break_nokeep:
		return []
	if not _kept_read:
		_kept_read = true
		var f := FileAccess.open(LENGTHS_FILE, FileAccess.READ)
		if f != null:
			var got = f.get_var()
			if got is Dictionary:
				_kept = got
	var out: Array = []
	for path: String in paths:
		var row = _kept.get(path)
		if not (row is Array) or row.size() != 3 or int(row[0]) != FileAccess.get_size(path) or int(row[1]) != FileAccess.get_modified_time(path):
			return []
		out.append(float(row[2]))
	return out


func _keep_lengths(paths: Array, lengths: Array) -> void:
	_kept_lengths([])                   # (the file read first, so that it is added to, not replaced)
	for i in paths.size():
		_kept[paths[i]] = [FileAccess.get_size(paths[i]), FileAccess.get_modified_time(paths[i]), float(lengths[i])]
	var f := FileAccess.open(LENGTHS_FILE, FileAccess.WRITE)
	if f != null:
		f.store_var(_kept)


## Track `index` of a station read from its kept lengths: read now, on a worker, unless it is read already.
func _want(id: String, index: int) -> void:
	var key := "%s#%d" % [id, index]
	if _streams[id][index] != null or _track_tasks.has(key) or _track_failed.has(key):
		return
	var path: String = stations[id]["tracks"][index]["path"]
	_track_tasks[key] = WorkerThreadPool.add_task(func():
		var got: Array = _read([path])
		_track_read.call_deferred(id, index, got[0][0]))


func _track_read(id: String, index: int, stream: AudioStream) -> void:
	var key := "%s#%d" % [id, index]
	if _track_tasks.has(key):
		WorkerThreadPool.wait_for_task_completion(int(_track_tasks[key]))
		_track_tasks.erase(key)
	stats["tracks_read"] += 1
	if stream == null:
		_track_failed[key] = true
		push_warning("Radio: could not read %s" % stations[id]["tracks"][index]["path"])
	elif _streams.has(id) and index < _streams[id].size():
		_streams[id][index] = stream


## For the checks: a station as if it had never been tuned to (its lengths stay kept in the file).
func forget_station(id: String) -> void:
	if _loading.has(id):
		return
	_streams.erase(id)
	_lengths.erase(id)


## The order a station plays its tracks in on its `cycle`-th time round: as listed, or
## ("order": "shuffle") a different order each time round that is the same on every
## machine, never starting with the track the last round ended on.
func order_for(id: String, cycle: int) -> Array:
	var n: int = stations[id]["tracks"].size()
	var order: Array = range(n)
	if str(stations[id]["order"]) != "shuffle" or n < 3:
		return order
	order = _shuffled(id, cycle, n)
	# (Swapping the first two leaves the last where it was, so the round before can be judged from its plain shuffle.)
	if order[0] == _shuffled(id, cycle - 1, n)[n - 1]:
		order[0] = order[1]
		order[1] = _shuffled(id, cycle - 1, n)[n - 1]
	return order


func _shuffled(id: String, cycle: int, n: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id) + cycle * 7919
	var order: Array = range(n)
	for i in range(n - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var keep = order[i]
		order[i] = order[j]
		order[j] = keep
	return order


## What a station is playing at `t` on the radio clock (now, if left out):
## {station, index, title, by, at (seconds into the track), length, stream, gain_db},
## or {} if it is not a station, its files are still being read, or none could be read.
func what_is_on(id: String, t: float = INF) -> Dictionary:
	if not ready_to_play(id):
		return {}
	var live := is_inf(t)               # asked what is on now: its track is read if it is not yet
	if live:
		t = now()
	var lengths: Array = _lengths[id]
	var total := 0.0
	for l in lengths:
		total += float(l)
	if total <= 0.0:
		return {}
	var cycle := int(floor(t / total))
	var at := t - cycle * total
	var order: Array = order_for(id, cycle)
	for i in order.size():
		var index: int = order[i]
		var length := float(lengths[index])
		if at < length:
			var track: Dictionary = stations[id]["tracks"][index]
			if live:
				_want(id, index)
				if length - at < READ_NEXT:
					_want(id, int(order[i + 1]) if i + 1 < order.size() else int(order_for(id, cycle + 1)[0]))
			return {"station": id, "index": index, "title": str(track["title"]), "by": str(track.get("by", "")), "at": at, "length": length,
				"stream": _streams[id][index], "gain_db": float(stations[id]["gain_db"]) + float(track.get("gain_db", 0.0)),
				"kind": str(track.get("kind", "music"))}
		at -= length
	return {}


# --- which station a car is on ---

func enabled() -> bool:
	return bool(Rules.get_value("base:radio", true)) and not dial.is_empty()


## The station a car's radio is on as this machine should play it: "" if it is off, has
## never been on, or radios are switched off by the rule. The local player's own retune
## counts at once, before the host has confirmed it.
func station_of(car: Node) -> String:
	if car == null or not is_instance_valid(car) or not enabled():
		return ""
	if not _wish.is_empty() and is_same(_wish[0], car):
		if Time.get_ticks_msec() < int(_wish[2]) and str(car.get("radio")) != str(_wish[1]):
			return str(_wish[1])
		_wish = []
	var id := str(car.get("radio"))
	return id if stations.has(id) else ""


## The station a car comes with: the same car always gets the same one.
func own_station(car: Node) -> String:
	return "" if dial.is_empty() else str(dial[absi(hash(str(car.name))) % dial.size()])


func _on_entered(info: Dictionary) -> void:
	var car: Node = info.get("vehicle")
	if multiplayer.is_server() and car != null and enabled() and str(car.get("radio")) == "?" and car.get("has_radio") != false:
		tune(car, own_station(car), int(info.get("driver", 0)))


## Host only: put a car's radio on a station ("" = off).
func tune(car: Node, id: String, by: int = 0) -> bool:
	if not multiplayer.is_server() or car == null or car.get("radio") == null or car.get("has_radio") == false or not (id == "" or stations.has(id)):
		return false
	car.radio = id
	stats["tunes"] += 1
	Hooks.emit("radio_tuned", {"vehicle": car, "station": id, "by": by})
	return true


## A player asks to retune the car they are driving.
@rpc("any_peer", "call_local", "reliable")
func request_tune(car_path: NodePath, id: String) -> void:
	if not multiplayer.is_server():
		return
	var car: Node = main.get_node_or_null(car_path)
	if not Net.hole("radio") and (car == null or not car.is_in_group("vehicles")):      # (a path to any node at all: "/root" has no driver, and the check below broke on it)
		car = null
	if car == null or int(car.get("driver_id")) != Net.sender() or not enabled() or id.length() > 128 or not tune(car, id, Net.sender()):
		stats["refused"] += 1


## The local player turns the dial of the car they are in: +1 the next station up, -1 the
## next down; past either end is "off". Returns the station chosen ("" = off).
func step(by: int) -> String:
	var me: Node = main.local_player()
	var car: Node = me.vehicle if me and is_instance_valid(me.vehicle) else null
	if car == null or not enabled() or car.get("has_radio") == false:
		return ""
	var stops: Array = dial + [""]
	var at := stops.find(station_of(car))
	var id := str(stops[posmod((at if at >= 0 else stops.size() - 1) + by, stops.size())])
	ask(car, id)
	_announce(id, true)
	return id


## Asks the host to put a car's radio on a station ("" = off). On this machine the car
## counts as retuned at once, for a second and a half or until the host has answered.
func ask(car: Node, id: String) -> void:
	_wish = [car, id, Time.get_ticks_msec() + 1500]
	request_tune.rpc_id(1, main.get_path_to(car), id)


func _unhandled_input(event: InputEvent) -> void:
	if main == null or not main.get("in_game") or Net.ui_open or not _online():
		return
	var me: Node = main.local_player()
	if me == null or me.vehicle == null:
		return
	# In a helicopter the pad's bumpers turn the nose (card Q5), so a button that yaws is not the dial there.
	if (me.vehicle.get("fly") as Dictionary).has("rotor") and (event.is_action("heli_yaw_left") or event.is_action("heli_yaw_right")):
		return
	if event.is_action_pressed("radio_next") or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP):
		step(1)
	elif event.is_action_pressed("radio_prev") or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN):
		step(-1)
	# radio_louder and radio_quieter (the up and down arrows as shipped; not in an aeroplane, whose stick they are;
	# a helicopter's nose is on W and S since item 240, so they work there).
	elif InputMap.has_action("radio_louder") and (event.is_action_pressed("radio_louder", true) or event.is_action_pressed("radio_quieter", true)) and me.vehicle.get("has_radio") != false and ((me.vehicle.get("fly") as Dictionary).is_empty() or (me.vehicle.get("fly") as Dictionary).has("rotor")):
		set_volume(Options.value("radio") + (VOLUME_STEP if event.is_action_pressed("radio_louder", true) else -VOLUME_STEP))
		main.toast("Radio: off (volume)" if volume_db <= VOLUME_LEAST else "Radio: %+d dB" % roundi(volume_db))


## The radio's level on this machine, in dB (the "Radio" bus; a radio heard from outside
## stays 4 dB under it). At the bottom of its range the bus is muted.
const VOLUME_STEP := 2.0
const VOLUME_LEAST := Options.LEAST
const VOLUME_MOST := Options.MOST
func set_volume(db: float) -> void:
	Options.set_value("radio", db)       # the options menu's "Radio" level is this same number, and it is remembered
	volume_db = Options.value("radio")


# --- playing ---

## In a game whose host is still there (a guest's connection closes a moment before it quits).
func _online() -> bool:
	var peer := multiplayer.multiplayer_peer
	return peer != null and peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


func _process(delta: float) -> void:
	if main == null or not main.get("in_game") or not _online():
		return
	if multiplayer.is_server():
		_clock_wait -= delta
		if _clock_wait <= 0.0:
			_clock_wait = 2.0
			_clock.rpc(now(), main.trains.now() if main.trains != null else 0.0)
	var me: Node3D = main.local_player()
	var mine: Node = me.vehicle if me and is_instance_valid(me.vehicle) else null
	var id := station_of(mine)
	_mix_inside(mine, delta)
	var on: Dictionary = _play(_inside, id, delta)
	_announce(id, false, on)
	# Other cars' radios, from outside: the nearest occupied ones.
	_pick_wait -= delta
	if _pick_wait <= 0.0:
		_pick_wait = 0.3
		var near: Array = []
		if me and enabled():
			for car: Node3D in get_tree().get_nodes_in_group("vehicles"):
				if car != mine and int(car.get("driver_id")) != 0 and station_of(car) != "":
					var d := car.global_position.distance_to(me.global_position)
					if d < NEAR:
						near.append([d, car])
			near.sort_custom(func(a, b): return a[0] < b[0])
		# A car that already has a player keeps it; freed players go to the nearest cars without one.
		var wanted: Array = near.slice(0, OUTSIDE).map(func(e): return e[1])
		for i in OUTSIDE:
			if _outside_cars[i] != null and not (is_instance_valid(_outside_cars[i]) and _outside_cars[i] in wanted):
				_outside_cars[i] = null
		for car in wanted:
			if not car in _outside_cars:
				_outside_cars[_outside_cars.find(null)] = car
	for i in OUTSIDE:
		var car = _outside_cars[i]
		if car != null and is_instance_valid(car) and (car.is_inside_tree() or Net.hole("radio")):      # (a guest's car taken away by the host is out of the tree before it is freed: tools/rejoin.gd E)
			_outside[i].global_position = car.global_position + Vector3.UP * 0.8
			_play(_outside[i], station_of(car), delta)
		else:
			_outside_cars[i] = null
			_play(_outside[i], "", delta)


## The radio inside the vehicle you are in, against its engine (item 267): the vehicle's own
## trim ("radio_gain_db" in its file) and ducking under the engine bus by its load
## ("radio_duck_db" at full load, scaled by core/car_sound.gd's load, only while its engine is
## heard). The duck follows with an attack of DUCK_ATTACK and a release of DUCK_RELEASE (dB a
## second). A vehicle without them (every car as shipped) is played as before.
const DUCK_ATTACK := 40.0
const DUCK_RELEASE := 12.0
var break_late := "--break-radio=late" in OS.get_cmdline_user_args()   # tests: a player starts 0.3 s behind its broadcast (tools/radio.gd must fail)
var mix_old := false                # tests: leave the vehicle's trim and ducking out (tools/heli_mix.gd --helimix-break)
var inside_trim_db := 0.0           # what is applied now, dB (tools/heli_mix.gd reads it)
func _mix_inside(car: Node, delta: float) -> void:
	var want := 0.0
	if car != null and not mix_old:
		want = float(car.get("radio_gain_db")) if car.get("radio_gain_db") != null else 0.0
		var duck: float = float(car.get("radio_duck_db")) if car.get("radio_duck_db") != null else 0.0
		if duck < 0.0 and main.get("car_sound") != null:
			var v: Dictionary = main.car_sound.voice_of(car)
			if bool(v.get("engine", false)):
				want += duck * clampf(float(v.get("load", 0.0)), 0.0, 1.0)
	inside_trim_db = move_toward(inside_trim_db, want, delta * (DUCK_ATTACK if want < inside_trim_db else DUCK_RELEASE))


## Keeps one player on a station's broadcast. Returns what is on ({} if silent).
## Nothing is cut hard (item 290; walaby, 2026-12-08: "when flying the helicopter, there is a popping
## sound"). A jump in a waveform is a click, and the seeks came every few seconds whenever the sound
## card's clock and the game's ran apart. So a seek back onto the broadcast, a change of track while
## one still plays, and a stop each fade the player out over FADE first, and every start fades in.
## The mixer runs on its own clock, in blocks (the dummy driver's are 93 ms long), so a fade timed by
## frames alone can happen all between two blocks and be heard as the jump it was meant to hide; the
## player's position says when a block has been mixed. So a player is moved or stopped only once a
## block has been mixed with it silent, and fades in only once a block has been mixed since it
## started (each wait is given up after HOLD_MS). hard_cuts puts the old way back (tools/heli_pops.gd
## --helipops-break).
const HOLD_MS := 400
var hard_cuts := false
var _fades: Dictionary = {}         # player -> {g: its fade now (0..1), move: a seek or change waits, db: the track's gain, hold/zero: [position, ms] waits}
func _play(player: Node, id: String, delta: float = 1.0 / 60.0) -> Dictionary:
	var on: Dictionary = what_is_on(id) if id != "" and clock_known() else {}
	if hard_cuts:
		return _play_hard(player, on)
	if not _fades.has(player):
		_fades[player] = {"g": 0.0, "move": false, "db": 0.0, "hold": [], "zero": []}
	var f: Dictionary = _fades[player]
	var now_ms := Time.get_ticks_msec()
	var want := 1.0
	if on.is_empty() or on["stream"] == null:
		want = 0.0
		on = {}
	elif not player.playing:
		if float(on["length"]) - float(on["at"]) < 0.05:       # the last instant of a track: wait for the next
			return on
		player.stream = on["stream"]
		player.bus = bus_for(player, str(on["kind"]))
		f["db"] = float(on["gain_db"])
		f["g"] = 0.0
		f["move"] = false
		f["zero"] = []
		_level(player, f)
		player.play(maxf(0.0, float(on["at"]) - (0.3 if break_late else 0.0)))
		f["hold"] = [player.get_playback_position(), now_ms]
		stats["starts"] += 1
	elif player.stream != on["stream"] or (absf(player.get_playback_position() - float(on["at"])) > SEEK_IF_OFF_BY and float(on["length"]) - float(on["at"]) > 0.5):
		f["move"] = true
	if f["move"]:
		want = 0.0
	if not (f["hold"] as Array).is_empty():
		if _mixed_since(player, f["hold"], now_ms):
			f["hold"] = []
		else:
			want = 0.0
	f["g"] = move_toward(float(f["g"]), want, delta / FADE)
	if player.playing and float(f["g"]) <= 0.0 and (on.is_empty() or f["move"]):
		if (f["zero"] as Array).is_empty():
			f["zero"] = [player.get_playback_position(), now_ms]
		elif _mixed_since(player, f["zero"], now_ms):
			# A block has been mixed with it silent: now it may jump.
			f["zero"] = []
			if on.is_empty():
				player.stop()
			else:
				f["move"] = false
				if player.stream != on["stream"]:
					player.stream = on["stream"]
					player.bus = bus_for(player, str(on["kind"]))
					f["db"] = float(on["gain_db"])
					_level(player, f)
					player.play(maxf(0.0, float(on["at"]) - (0.3 if break_late else 0.0)))
					stats["starts"] += 1
				else:
					player.seek(float(on["at"]))
					stats["seeks"] += 1
				f["hold"] = [player.get_playback_position(), now_ms]
	else:
		f["zero"] = []
	if player.playing:
		_level(player, f)
	return on


## Has the mixer played this player since `mark` ([its position then, the time in ms]) was taken?
func _mixed_since(player: Node, mark: Array, now_ms: int) -> bool:
	return player.get_playback_position() != float(mark[0]) or now_ms - int(mark[1]) > HOLD_MS


func _level(player: Node, f: Dictionary) -> void:
	player.volume_db = float(f["db"]) + (inside_trim_db if player == _inside else 0.0) + linear_to_db(maxf(float(f["g"]), 0.0001))


## The old way (before item 290): every start, stop, seek and change of track at once.
func _play_hard(player: Node, on: Dictionary) -> Dictionary:
	if on.is_empty() or on["stream"] == null:
		if player.playing:
			player.stop()
		return {}
	if player.stream != on["stream"] or not player.playing:
		if float(on["length"]) - float(on["at"]) < 0.05:       # the last instant of a track: wait for the next
			return on
		player.stream = on["stream"]
		player.volume_db = float(on["gain_db"])
		player.bus = bus_for(player, str(on["kind"]))
		player.play(float(on["at"]))
		stats["starts"] += 1
	elif absf(player.get_playback_position() - float(on["at"])) > SEEK_IF_OFF_BY and float(on["length"]) - float(on["at"]) > 0.5:
		player.seek(float(on["at"]))
		stats["seeks"] += 1
	if player == _inside:
		player.volume_db = float(on["gain_db"]) + inside_trim_db
	return on


## Says on screen what the local player's radio is on: when they turn the dial, and when
## a new track starts.
func _announce(id: String, turned: bool, on: Dictionary = {}) -> void:
	if not main.has_method("toast"):
		return
	if turned:
		on = what_is_on(id) if id != "" else {}
		_heard = "%s#%s" % [id, on.get("index", -1)]
		main.toast("Radio off" if id == "" else _line(id, on))
		return
	var key := "%s#%s" % [id, on.get("index", -1)]
	if key != _heard:
		_heard = key
		if id != "" and not on.is_empty():
			main.toast(_line(id, on))


func _line(id: String, on: Dictionary) -> String:
	var st: Dictionary = stations[id]
	var text := str(st["name"])
	if not on.is_empty():
		text += "   -   " + str(on["title"])
		if str(on["by"]) != "":
			text += ", " + str(on["by"])
	return text


## For the tests: a line that must read the same on every machine. What each station
## will be playing at a fixed moment (worked out from the files), and which cars are on what.
func sync_line() -> String:
	var parts: Array = []
	for id: String in dial:
		ready_to_play(id, true)
		var total := 0.0
		for l in _lengths[id]:
			total += float(l)
		var on: Dictionary = what_is_on(id, 100000.0)
		parts.append("%s %d tracks %.2f s, at 100000 s on the clock track %d at %.2f s" % [id, _lengths[id].size(), total, on.get("index", -1), on.get("at", -1.0)])
	var tuned: Dictionary = {}
	for car in get_tree().get_nodes_in_group("vehicles"):
		var r := str(car.get("radio"))
		if r != "?":
			tuned[r if r != "" else "off"] = int(tuned.get(r if r != "" else "off", 0)) + 1
	var keys: Array = tuned.keys()
	keys.sort()
	return "%d stations: %s; cars: %s" % [dial.size(), "; ".join(parts), ", ".join(keys.map(func(k): return "%s x%d" % [k, tuned[k]]))]


## For the tests: what this machine is playing for the local player's car.
## {station, index, at (where the player is in the track), should_be_at, playing}
func heard() -> Dictionary:
	var me: Node = main.local_player()
	var mine: Node = me.vehicle if me and is_instance_valid(me.vehicle) else null
	var id := station_of(mine)
	var on: Dictionary = what_is_on(id) if id != "" else {}
	return {"station": id, "index": on.get("index", -1), "at": _inside.get_playback_position() if _inside.playing else -1.0,
		"should_be_at": on.get("at", -1.0), "playing": _inside.playing and not on.is_empty() and _inside.stream == on["stream"]}
