extends Node
## Car sounds: engines, tyres, horns and crashes.
##
## The sounds are ordinary audio files in a mod, grouped into "sound sets": one .json file
## each in a mod's car_sounds/ folder. A vehicle file names the set it uses:
##     "sounds": "base:car", "sound_pitch": 0.86, "horn_pitch": 0.9
## (sound_pitch and horn_pitch are optional; a vehicle with no "sounds" line uses the set
## whose file says "default": true, the base game's car.json, a later mod's winning; with none,
## the first set found). To change how cars sound, replace the files, or add a set of your
## own and point a vehicle at it.
##
## A sound set (all paths are inside the same mod; every line is optional):
##     {
##       "name": "Car",
##       "engine": "sounds/engine.wav",   a loop of the engine held at one speed
##       "engine_rpm": 3000,              the revs it was recorded at; the game plays it
##                                        faster or slower to make every other speed
##       "idle_rpm": 850, "redline_rpm": 5600,
##       "gears": [10, 18, 28, 42],       the road speed (m/s) each gear runs out at
##       "revs": "throttle",              (optional) no gearbox: the throttle sets the revs
##                                        (an aircraft). The default, "gears", is a car.
##       "hover_load": 0.8,               (optional) a helicopter's: how hard the engine works
##                                        with its engine on and the lever centred (a rotor
##                                        carries the weight); 0, the throttle alone
##       "engine_gain_db": -3, "engine_reach": 9.0,
##       "skid": "sounds/skid.wav",       a loop of tyres sliding
##       "skid_from": 2.5,                sideways speed (m/s) at which it starts
##       "skid_turn": 10.0,               or cornering this hard (m/s2; 9.8 is 1 g)
##       "skid_brake": 10.0,              or slowing this hard (m/s2) from more than 6 m/s
##       "skid_gain_db": -5,
##       "horn": "sounds/horn.wav",       a loop, played for as long as the horn is held
##       "horn_gain_db": 0,
##       "crash": ["sounds/crash_1.wav", "sounds/crash_2.wav", "sounds/crash_3.wav"],
##                                        lightest first; any number of them
##       "crash_heavy": 14,               a knock this hard (m/s) or harder plays the last
##       "crash_gain_db": 0
##     }
## "reach" is the distance (m) at which a sound is at its recorded level; further off it
## is quieter. Loops: a .wav with loop points inside it keeps them; any other file is
## looped end to end, so make the end meet the start. Mono files are placed in the world.
##
## Nothing here is sent over the network except "that car just crashed, this hard" and
## the horn (core/vehicle.gd shares it). Everything else is worked out on each machine
## from how the car is seen to move there, so it needs no extra traffic and a guest
## hears its own car at once.
##
## Everything plays on the audio bus "Cars" (made here if the project has none), so
## effects and level can be set for all cars at once: --car-volume=DB.
##
## For script mods:  main.car_sound.voice_of(car) says what a car is doing by ear
## ({} if it is not one of the nearest), and the hook "vehicle_crash_heard"
## {vehicle, strength, sound} is emitted on every machine when a crash is played.

const VOICES := 8                   # how many cars are heard at once (the nearest running ones)
const NEAR := 75.0                  # how far away (m) a car can be heard
const PICK_EVERY := 0.25            # how often (s) the nearest cars are chosen again
const WINDOW := 12                  # physics steps a copy's speed is averaged over (cars another machine moves)
const CRASH_GAP_MS := 140           # one car is not heard to crash more often than this
const CRASHES_AT_ONCE := 6

var main: Node
var sets: Dictionary = {}           # "mod:file" -> the set, with its files read (see _find_sets)
var first_set := ""
var _default_break := "--car-sound-break=default" in OS.get_cmdline_user_args()      # (the old rule, the first file read: twocopy's made fault)
var volume_db := -3.0               # the "Cars" bus (--car-volume=DB)
var stats := {"starts": 0, "horns": 0, "skids": 0, "crashes": 0, "last_crash": {}, "load_ms": 0}

var _voices: Array = []             # one per car heard: see _new_voice
var _pick_wait := 0.0
var _crash_at: Dictionary = {}      # car instance id -> when (ms) it was last heard to crash
var _crashing := 0
var _horn_car: Node = null          # the car this machine's player is holding the horn of
var _hushed := false                # the game is leaving: nothing more is played


func setup(m: Node) -> void:
	main = m
	var t0 := Time.get_ticks_msec()
	_find_sets()
	stats["load_ms"] = Time.get_ticks_msec() - t0
	_bus("Cars", volume_db)
	for i in VOICES:
		_voices.append(_new_voice())
	Hooks.on("vehicle_crashed", _on_crashed)


## Stop everything and play nothing more (the game is about to leave).
func hush() -> void:
	_hushed = true
	for child in get_children():
		if child is AudioStreamPlayer3D:
			child.stop()
			child.stream = null


func _exit_tree() -> void:
	hush()
	sets.clear()


func _bus(bus_name: String, db: float) -> void:
	preload("res://core/options.gd").bus(bus_name, "", db)      # (the parent of the menu's Engines, Sirens, Horns, Tyres and crashes)


func _new_voice() -> Dictionary:
	var v := {"car": null, "set": "", "seen": false, "trail": [], "vel": Vector3.ZERO, "speed": 0.0, "accel": 0.0,
		"load": 0.0, "gear": 0, "rpm": 0.0, "shifts": 0, "slide": 0.0, "side": 0.0, "pull": 0.0}
	for part in ["engine", "skid", "horn"]:
		var p := AudioStreamPlayer3D.new()
		p.bus = {"engine": "Engines", "skid": "Crashes", "horn": "Horns"}[part]
		p.max_distance = NEAR + 15.0
		add_child(p)
		v[part] = p
	return v


func _find_sets() -> void:
	sets.clear()
	first_set = ""
	var found: Dictionary = Mods.data("car_sounds")
	for id: String in found:
		var d: Dictionary = found[id]
		var dir: String = Mods.dir_of(id.get_slice(":", 0))
		var gears: Array = []
		for g in d.get("gears", [10, 18, 28, 42]):
			gears.append(maxf(1.0, float(g)))
		if gears.is_empty():
			gears = [40.0]
		var crashes: Array = []
		for path in d.get("crash", []):
			var one: AudioStream = _file(dir, path)
			if one:
				crashes.append(one)
		sets[id] = {
			"id": id, "name": str(d.get("name", id)),
			"engine": _looped(_file(dir, d.get("engine", ""))), "engine_rpm": maxf(1.0, float(d.get("engine_rpm", 3000.0))),
			"idle_rpm": float(d.get("idle_rpm", 850.0)), "redline_rpm": float(d.get("redline_rpm", 5600.0)), "gears": gears,
			"revs": str(d.get("revs", "gears")), "hover_load": clampf(float(d.get("hover_load", 0.0)), 0.0, 1.0),
			"engine_gain_db": float(d.get("engine_gain_db", -3.0)), "engine_reach": float(d.get("engine_reach", 9.0)),
			"skid": _looped(_file(dir, d.get("skid", ""))), "skid_from": float(d.get("skid_from", 2.5)), "skid_turn": float(d.get("skid_turn", 10.0)), "skid_brake": float(d.get("skid_brake", 10.0)),
			"skid_gain_db": float(d.get("skid_gain_db", -5.0)), "skid_reach": float(d.get("skid_reach", 7.0)),
			"horn": _looped(_file(dir, d.get("horn", ""))), "horn_gain_db": float(d.get("horn_gain_db", 0.0)), "horn_reach": float(d.get("horn_reach", 10.0)),
			"crash": crashes, "crash_heavy": float(d.get("crash_heavy", 14.0)), "crash_gain_db": float(d.get("crash_gain_db", 0.0)),
			"crash_reach": float(d.get("crash_reach", 12.0)),
		}
		# The default by its file's word, not by its name's place in the alphabet: read in file-name order, the
		# boat's set (Iteration 220) and then the armoured truck's came before car.json, and every car with no
		# set of its own, the aircraft check's and the gearbox check's among them, sounded like them (Iteration 281's backlog).
		if first_set == "" or (bool(d.get("default", false)) and not _default_break):
			first_set = id


## A set's file, from its own mod; a file that mod does not have is the base game's of the same
## name (as a vehicle's own sounds are: core/vehicle.gd), so a mod's set may name only the files
## it changes and borrow the rest (mods/example/car_sounds/runabout.json).
func _file(dir: String, path) -> AudioStream:
	if str(path) == "":
		return null
	var own := dir.path_join(str(path))
	if not FileAccess.file_exists(own) and Mods.dir_of("base") != "":
		own = Mods.dir_of("base").path_join(str(path))
	return Mods.sound(own)


## A copy of a sound that plays round and round. A .wav that carries its own loop points
## keeps them.
## A plain (8- or 16-bit) .wav looped end to end is given LOOP_PAD frames of its own end before its
## start and of its start after its end, and loops between the two (item 290). Played at any pitch
## but 1, the mixer interpolates between neighbouring frames, and at a loop's ends it found frames
## that were not the loop's: a three-frame dip at every pass, a pop every 1.65 s in the helicopter
## (its 1 s turbine loop at 0.6 pitch). plain_loops puts the old way back (tools/heli_pops.gd
## --helipops-break=seam).
const LOOP_PAD := 16
static var plain_loops := false
static func _looped(stream: AudioStream) -> AudioStream:
	if stream == null:
		return null
	var s: AudioStream = stream.duplicate()
	if s is AudioStreamWAV:
		if s.loop_mode == AudioStreamWAV.LOOP_DISABLED:
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_begin = 0
			s.loop_end = int(round(s.get_length() * s.mix_rate))
			if not plain_loops and (s.format == AudioStreamWAV.FORMAT_8_BITS or s.format == AudioStreamWAV.FORMAT_16_BITS):
				var size: int = (1 if s.format == AudioStreamWAV.FORMAT_8_BITS else 2) * (2 if s.stereo else 1)
				var data: PackedByteArray = s.data
				var frames: int = data.size() / size
				var pad: int = mini(LOOP_PAD, frames)
				if frames > 0:
					s.data = data.slice((frames - pad) * size, frames * size) + data.slice(0, frames * size) + data.slice(0, pad * size)
					s.loop_begin = pad
					s.loop_end = pad + frames
	elif "loop" in s:
		s.loop = true
	return s


## The set a car uses ({} if there is none).
func set_of(car: Node) -> Dictionary:
	var id := str(car.get("sound_set")) if car else ""
	return sets.get(id if sets.has(id) else first_set, {})


## One step of the make-believe gearbox. `state` keeps "gear", "rpm" and "shifts" between
## steps. Each gear runs from where the last one left off up to the red line at its top
## speed; standing still in first, the throttle revs the engine against the clutch.
static func rev(state: Dictionary, speed: float, load: float, delta: float, s: Dictionary) -> void:
	var tops: Array = s["gears"]
	if str(s.get("revs", "gears")) == "throttle":
		# No gearbox (an aircraft): the throttle sets the revs, and the air through the
		# propeller lifts them a little as it gathers speed (the last "gears" figure is the
		# speed that adds the most). It answers more slowly than a car's engine does.
		var low: float = s["idle_rpm"]
		var high: float = s["redline_rpm"]
		var aim := low + (high - low) * (0.86 * clampf(load, 0.0, 1.0) + 0.14 * clampf(speed / float(tops[-1]), 0.0, 1.0))
		var before := float(state.get("rpm", 0.0))
		state["gear"] = 0
		state["rpm"] = lerpf(before if before > 0.0 else low, aim, 1.0 - exp(-delta * 3.0))
		return
	var gear: int = clampi(int(state.get("gear", 0)), 0, tops.size() - 1)
	if gear < tops.size() - 1 and speed > float(tops[gear]) * 0.96:
		gear += 1
		state["shifts"] = int(state.get("shifts", 0)) + 1
	elif gear > 0 and speed < float(tops[gear - 1]) * 0.72:
		gear -= 1
	state["gear"] = gear
	var idle: float = s["idle_rpm"]
	var red: float = s["redline_rpm"]
	var wheels: float = red * speed / float(tops[gear])
	var slipping: float = idle + clampf(load, 0.0, 1.0) * (red * 0.42 - idle) if gear == 0 else idle
	var target := clampf(maxf(wheels, slipping), idle, red)
	var was := float(state.get("rpm", 0.0))
	state["rpm"] = lerpf(was if was > 0.0 else idle, target, 1.0 - exp(-delta * 9.0))


func _running(car: Node) -> bool:
	if car.get("engine_on") == false and car.get("autopilot") != true and car.get("fly") is Dictionary and (car.get("fly") as Dictionary).has("rotor"):
		return false          # a helicopter with its engine switched off (item 240)
	return car.is_inside_tree() and (int(car.get("driver_id")) != 0 or car.get("autopilot") == true) and not car.get("wrecked") and not car.get("flooded")


## What a car is doing by ear: {gear, rpm, load, speed, slide, engine (playing), pitch,
## skid (playing), horn (playing)}. {} if it is not one of the cars being heard.
func voice_of(car: Node) -> Dictionary:
	for v in _voices:
		if car != null and is_instance_valid(v["car"]) and v["car"] == car:
			return {"gear": v["gear"], "rpm": v["rpm"], "load": v["load"], "speed": v["speed"], "slide": v["slide"], "side": v["side"], "pull": v["pull"], "shifts": v["shifts"],
				"engine": v["engine"].playing, "pitch": v["engine"].pitch_scale, "engine_db": v["engine"].volume_db,
				"skid": v["skid"].playing, "horn": v["horn"].playing, "set": v["set"]}
	return {}


func heard() -> int:
	var n := 0
	for v in _voices:
		if is_instance_valid(v["car"]):
			n += 1
	return n


func _ears() -> Variant:
	var cam := get_viewport().get_camera_3d()
	if cam:
		return cam.global_position
	var me: Node3D = main.local_player()
	return me.global_position if me else null


func _physics_process(delta: float) -> void:
	if main == null or not main.get("in_game"):
		return
	for v in _voices:
		var car = v["car"]            # (not typed: a car that has been removed must not be an error here)
		if car == null or not is_instance_valid(car) or not car.is_inside_tree():      # (or put away with its block)
			continue
		var s: Dictionary = set_of(car)
		if s.is_empty():
			continue
		var vel: Vector3 = car.linear_velocity
		var spin: float = car.angular_velocity.dot(car.global_basis.y)        # how fast it is turning (radians a second)
		if car.freeze:
			# Another machine moves this copy, in steps: its speed is how far it went over the last few.
			var trail: Array = v["trail"]
			trail.append([car.global_position, atan2(car.global_basis.z.x, car.global_basis.z.z)])
			if trail.size() > WINDOW + 1:
				trail.pop_front()
			var over: float = delta * maxf(1.0, trail.size() - 1.0)
			vel = (trail[-1][0] - trail[0][0]) / over
			spin = wrapf(trail[-1][1] - trail[0][1], -PI, PI) / over
			if vel.length() > 90.0:       # it was put somewhere else, not driven there
				trail.clear()
				vel = v["vel"]
				spin = 0.0
		v["vel"] = vel
		var along := absf(vel.dot(car.global_basis.z))
		var side := absf(vel.dot(car.global_basis.x))
		if v["seen"]:
			v["accel"] = lerpf(v["accel"], (along - v["speed"]) / delta, 0.08)
		v["seen"] = true
		v["speed"] = along
		v["side"] = side
		v["pull"] = lerpf(v["pull"], absf(spin) * along, 0.25)      # how hard it is cornering (m/s2)
		# How hard the engine is working: the throttle where this machine knows it (the host,
		# and a guest's own car), otherwise how fast the car is gaining speed.
		var work := maxf(absf(float(car.get("in_throttle"))), clampf(v["accel"] / 2.5, 0.0, 1.0))
		work = maxf(work, clampf(along / 40.0, 0.0, 0.3))
		if str(s.get("revs", "gears")) == "throttle":
			# An aircraft: its throttle is shared with every machine (air_seen, in quarters),
			# and throttle held back is the wheel brakes, not the engine.
			var seen = car.get("air_seen")
			work = maxf(maxf(float(car.get("in_throttle")), 0.0), float(seen.x) / 4.0 if seen is Vector3 else 0.0)
			# A rotor carries the weight even with the lever centred: "hover_load" (item 240).
			if car.get("engine_on") == true or car.get("autopilot") == true:
				work = maxf(work, float(s.get("hover_load", 0.0)))
		v["load"] = move_toward(v["load"], work, delta * 5.0)
		rev(v, along, v["load"], delta, s)
		# Tyres: going sideways, cornering hard, or stopping very hard.
		var slip := 0.0
		if side > float(s["skid_from"]) and vel.length() > 3.0 and absf(vel.y) < 4.0:
			slip = clampf(0.25 + (side - float(s["skid_from"])) / 4.0, 0.0, 1.0)
		if v["pull"] > float(s["skid_turn"]) and along > 4.0 and absf(vel.y) < 4.0:
			slip = maxf(slip, clampf(0.25 + (v["pull"] - float(s["skid_turn"])) / 6.0, 0.0, 1.0))
		if v["accel"] < -float(s["skid_brake"]) and along > 6.0:
			slip = maxf(slip, 0.5)
		v["slide"] = move_toward(v["slide"], slip, delta * (8.0 if slip > v["slide"] else 4.0))


# --- sirens: heard from much further than an engine, so they have voices of their own ---
const SIREN_FAR := 160.0
const SIRENS := 4
var sirens: Dictionary = {}          # car -> its AudioStreamPlayer3D (the nearest few whose siren is going)
var _siren_streams: Dictionary = {}
var _siren_scan := 0.0

## The siren's file now, by its tone: the second if it is on and the vehicle has one.
## --alive-break=tone: the horn never swaps the siren's tone (tools/alive.gd siren must FAIL).
static var tone_broken := OS.get_cmdline_user_args().has("--alive-break=tone")


static func siren_now(first: String, second: String, tone: int) -> String:
	return second if tone == 1 and second != "" else first


func _sirens_step(delta: float, on: bool) -> void:
	_siren_scan -= delta
	if _siren_scan <= 0.0:
		_siren_scan = 0.25
		var ears = _ears() if on else null
		var near: Array = []
		if ears != null:
			for car: Node3D in get_tree().get_nodes_in_group("vehicles"):
				if car.get("siren") == true and str(car.get("siren_file")) != "":
					var d: float = car.global_position.distance_to(ears)
					if d < SIREN_FAR:
						near.append([d, car])
			near.sort_custom(func(a, b): return a[0] < b[0])
		var wanted: Array = near.slice(0, SIRENS).map(func(e): return e[1])
		for car in sirens.keys():
			if not is_instance_valid(car) or not car.is_inside_tree() or not car in wanted:
				sirens[car].queue_free()
				sirens.erase(car)
		for car in wanted:
			var file: String = siren_now(str(car.siren_file), str(car.get("siren_second")) if car.get("siren_second") != null else "", int(car.get("siren_tone")) if car.get("siren_tone") != null else 0)
			var path: String = Mods.dir_of(str(car.def_id).get_slice(":", 0)).path_join(file)
			if not _siren_streams.has(path):
				_siren_streams[path] = _looped(Mods.sound(path))
			if sirens.has(car):
				if _siren_streams[path] != null and sirens[car].stream != _siren_streams[path]:      # the tone was swapped (item 298)
					sirens[car].stream = _siren_streams[path]
					sirens[car].play()
					stats["siren_swaps"] = int(stats.get("siren_swaps", 0)) + 1
				continue
			if _siren_streams[path] == null:
				continue
			var def: Dictionary = Mods.defs.get(str(car.def_id), {})
			var p := AudioStreamPlayer3D.new()
			p.bus = "Sirens"
			p.stream = _siren_streams[path]
			p.unit_size = float(def.get("siren_reach", 30.0))
			p.volume_db = float(def.get("siren_gain_db", -4.0))
			p.max_distance = SIREN_FAR + 20.0
			p.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
			add_child(p)
			p.global_position = car.global_position
			p.play(randf() * p.stream.get_length())
			sirens[car] = p
			stats["sirens"] = int(stats.get("sirens", 0)) + 1
	for car in sirens:
		if is_instance_valid(car) and car.is_inside_tree():      # (a car put away with its block is still a thing for a moment, but nowhere)
			sirens[car].global_position = car.global_position + Vector3.UP * 1.5


func _process(delta: float) -> void:
	if _hushed:
		_sirens_step(delta, false)
		return
	if main == null or not main.get("in_game"):
		_sirens_step(delta, false)
		for v in _voices:
			_silence(v)
		return
	_sirens_step(delta, true)
	# T: the driver's siren, in a vehicle that has one.
	var siren_me: Node = main.local_player()
	var siren_car: Node = siren_me.vehicle if siren_me and is_instance_valid(siren_me.vehicle) else null
	if siren_car != null and not Net.ui_open and InputMap.has_action("siren") and Input.is_action_just_pressed("siren"):
		if str(siren_car.get("siren_file")) != "":
			siren_car.rpc_id(1, "set_siren", not siren_car.siren)
		elif siren_car.get("searchlight") is Dictionary and not siren_car.searchlight.is_empty():      # a helicopter's searchlight (item 298)
			siren_car.rpc_id(1, "set_searchlight", not siren_car.searchlight_on)
	var me: Node = main.local_player()
	var mine: Node = me.vehicle if me and is_instance_valid(me.vehicle) else null
	# The horn: held for as long as the key is, or the left mouse button (core/player.gd click_horn).
	# (not for a moment after a menu closes: a pad's B closes menus and is the horn)
	var held: Node = mine if mine != null and not Net.ui_open and Time.get_ticks_msec() >= Net.look_from and ((InputMap.has_action("horn") and Input.is_action_pressed("horn")) or me.get("click_horn") == true) else null
	if held != _horn_car:
		if _horn_car != null and is_instance_valid(_horn_car):
			_horn_car.honk(false)
		if held != null and held.get("siren") == true and str(held.get("siren_second")) != "" and not tone_broken:
			# With the siren going, the horn swaps it to its second tone (and back), and the tone stays (item 298).
			held.rpc_id(1, "set_siren_tone", 1 - int(held.siren_tone))
			stats["tone_presses"] = int(stats.get("tone_presses", 0)) + 1
		elif held != null:
			held.honk(true)
		_horn_car = held
	# Which cars are heard: the nearest ones with somebody driving.
	_pick_wait -= delta
	if _pick_wait <= 0.0:
		_pick_wait = PICK_EVERY
		var ears = _ears()
		var near: Array = []
		if ears != null and not sets.is_empty():
			for car: Node3D in get_tree().get_nodes_in_group("vehicles"):
				if _running(car):
					var d: float = 0.0 if car == mine else car.global_position.distance_to(ears)
					if d < NEAR:
						near.append([d, car])
			near.sort_custom(func(a, b): return a[0] < b[0])
		# A car that is already heard keeps its voice; freed voices go to the nearest cars without one.
		var wanted: Array = near.slice(0, VOICES).map(func(e): return e[1])
		for v in _voices:
			if not is_instance_valid(v["car"]) or not v["car"] in wanted:
				_silence(v)
		for car in wanted:
			var has := false
			for v in _voices:
				if is_instance_valid(v["car"]) and v["car"] == car:
					has = true
			if not has:
				for v in _voices:
					if not is_instance_valid(v["car"]):
						_silence(v)
						v["car"] = car
						break
	for v in _voices:
		var car = v["car"]
		if car == null:
			continue
		if not is_instance_valid(car) or not _running(car):
			_silence(v)
			continue
		var s: Dictionary = set_of(car)
		if s.is_empty():
			_silence(v)
			continue
		v["set"] = s["id"]
		var long: float = car.body_size.z if "body_size" in car else 4.0
		var nose: Vector3 = car.global_transform * Vector3(0, 0.7, long * 0.3)
		var middle: Vector3 = car.global_transform * Vector3(0, 0.4, 0)
		var pitch: float = float(car.get("sound_pitch")) if car.get("sound_pitch") != null else 1.0
		# Use the listener's seat, including passengers, even in chase view.
		var outside_db := 0.0
		if car != mine and car.get("def_id") != null:
			var vehicle: Dictionary = Mods.data("vehicles").get(car.def_id, {})
			var exterior = vehicle.get("engine_outside")
			if exterior is Dictionary:
				pitch *= float(exterior.get("pitch", 1.0))
				outside_db = float(exterior.get("gain_db", 0.0))
		# Engine: the loop played faster or slower to follow the revs, louder under load.
		var e: AudioStreamPlayer3D = v["engine"]
		e.global_position = nose
		if s["engine"]:
			var idle: float = s["idle_rpm"]
			var rpm: float = maxf(v["rpm"], idle)
			e.unit_size = s["engine_reach"]
			e.pitch_scale = clampf(rpm / float(s["engine_rpm"]) * pitch, 0.05, 4.0)
			e.volume_db = outside_db + float(s["engine_gain_db"]) + lerpf(-6.0, 0.0, v["load"]) + lerpf(-3.0, 0.0, clampf((rpm - idle) / maxf(1.0, float(s["redline_rpm"]) - idle), 0.0, 1.0))
			if e.stream != s["engine"] or not e.playing:
				e.stream = s["engine"]
				e.play(randf() * s["engine"].get_length())      # two cars side by side do not start in step
				stats["starts"] += 1
		elif e.playing:
			e.stop()
		# Tyres.
		var k: AudioStreamPlayer3D = v["skid"]
		k.global_position = middle
		if s["skid"] and v["slide"] > 0.08:
			k.unit_size = s["skid_reach"]
			k.volume_db = float(s["skid_gain_db"]) + linear_to_db(clampf(v["slide"], 0.05, 1.0))
			k.pitch_scale = clampf(0.9 + v["vel"].length() / 120.0, 0.9, 1.25)
			if k.stream != s["skid"] or not k.playing:
				k.stream = s["skid"]
				k.play(randf() * s["skid"].get_length())
				stats["skids"] += 1
		elif k.playing and v["slide"] < 0.03:
			k.stop()
		# Horn.
		var h: AudioStreamPlayer3D = v["horn"]
		h.global_position = nose
		var on: bool = s["horn"] != null and car.has_method("horn_heard") and car.horn_heard()
		if on:
			h.unit_size = s["horn_reach"]
			h.volume_db = s["horn_gain_db"]
			h.pitch_scale = clampf(float(car.get("horn_pitch")) if car.get("horn_pitch") != null else 1.0, 0.25, 4.0)
			if h.stream != s["horn"] or not h.playing:
				h.stream = s["horn"]
				h.play()
				stats["horns"] += 1
		elif h.playing:
			h.stop()


func _silence(v: Dictionary) -> void:
	for part in ["engine", "skid", "horn"]:
		if v[part].playing:
			v[part].stop()
	v["car"] = null
	v["seen"] = false
	v["trail"] = []
	v["vel"] = Vector3.ZERO
	v["speed"] = 0.0
	v["accel"] = 0.0
	v["load"] = 0.0
	v["gear"] = 0
	v["rpm"] = 0.0
	v["shifts"] = 0
	v["slide"] = 0.0
	v["pull"] = 0.0


# --- crashes ---

## Host: a car has been knocked hard enough to be damaged (the "vehicle_crashed" hook).
func _on_crashed(info: Dictionary) -> void:
	var car: Node = info.get("vehicle")
	if car == null or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var now := Time.get_ticks_msec()
	if now - int(_crash_at.get(car.get_instance_id(), -100000)) < CRASH_GAP_MS:
		return
	_crash_at[car.get_instance_id()] = now
	if _crash_at.size() > 200:
		_crash_at.clear()
	_crash_heard.rpc(main.get_path_to(car), float(info.get("speed", 0.0)))


## Which of a set's crash sounds a knock of this strength (m/s) plays: 0 is the lightest.
static func crash_index(strength: float, light: float, heavy: float, count: int) -> int:
	if count <= 1:
		return 0
	return clampi(int((strength - light) / maxf(0.1, heavy - light) * count), 0, count - 1)


@rpc("authority", "call_local", "reliable")
func _crash_heard(car_path: NodePath, strength: float) -> void:
	var car: Node3D = main.get_node_or_null(car_path)
	if car == null or not car.is_inside_tree():
		return
	var s: Dictionary = set_of(car)
	var list: Array = s.get("crash", [])
	if list.is_empty() or _hushed:
		return
	var light: float = float(car.get("crash_from")) if car.get("crash_from") != null else 3.5
	var i := crash_index(strength, light, float(s["crash_heavy"]), list.size())
	stats["crashes"] += 1
	stats["last_crash"] = {"car": str(car.name), "strength": strength, "sound": i, "of": list.size()}
	Hooks.emit("vehicle_crash_heard", {"vehicle": car, "strength": strength, "sound": i})
	var ears = _ears()
	if _crashing >= CRASHES_AT_ONCE or ears == null or car.global_position.distance_to(ears) > NEAR * 2.0:
		return
	var p := AudioStreamPlayer3D.new()
	p.bus = "Crashes"
	p.stream = list[i]
	p.unit_size = s["crash_reach"]
	p.max_distance = NEAR * 2.0
	p.volume_db = float(s["crash_gain_db"]) + lerpf(-8.0, 0.0, clampf((strength - light) / maxf(0.1, float(s["crash_heavy"]) - light), 0.0, 1.0))
	p.pitch_scale = randf_range(0.93, 1.07)
	add_child(p)
	p.global_position = car.global_position + Vector3.UP * 0.6
	_crashing += 1
	p.finished.connect(func():
		_crashing -= 1
		p.queue_free())
	p.play()


## One line for the two-copy test: what is on offer, the same on every machine.
func sync_line() -> String:
	var parts: Array = []
	for id: String in sets:
		var s: Dictionary = sets[id]
		parts.append("%s engine %s skid %s horn %s crashes %d gears %d" % [id, "yes" if s["engine"] else "no", "yes" if s["skid"] else "no", "yes" if s["horn"] else "no", s["crash"].size(), s["gears"].size()])
	return "%d sets: %s" % [sets.size(), "; ".join(parts)]
