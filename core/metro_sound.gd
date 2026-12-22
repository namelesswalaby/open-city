extends Node
## Sound under the land (DEVLOG, Iteration 228, the metro, Part 3 "Light and sound under the
## land"; step L9). Node "MetroSound", a child of main. Two things:
##
## The Tunnel bus. While the listener (the camera, or with no screen the player's head) is
## inside a line's box or a station's hall (M1's one question, `city.under_at`), the game's two
## world buses, "Cars" and "Effects" (every engine, siren, horn, crash, shot, blast, voice and
## footstep goes through one of them), send to a bus "Tunnel" instead of the Master: a reverb
## (about 1.8 s of tail, 20 ms pre-delay, its top damped) and a low-pass after it. So a shot, an
## engine and footsteps all ring down there with no work on each sound. Back above, they send to
## the Master again and the Tunnel's effects are switched off. The radio, the hurt sounds and
## the menus are not on those buses and stay dry. The numbers are the rule file
## mods/base/rules/tunnel_echo.json ("reverb"); the rule itself switches it on and off (the
## host's, like every rule).
##
## The trains' sounds. Each train that has cars near this machine (core/trains.gd, `shown`)
## gets four players on its middle car, named by the car file's "sounds" (mods/base/trains/
## <car>.json): the rail roar (a loop, its level and pitch with the train's speed, stopped at a
## standstill), the flange squeal (a loop, faded in on a bend tighter than "squeal_radius"), the
## brake hiss (once, as it comes to a stand) and the door chime (once, as the doors begin to
## shut). Everything is worked out from the trains' clock, so every machine hears the same
## train do the same thing; nothing is sent. Every file is a plain sound in mods/base/sounds/
## to be replaced by a recording (made by tools/make_train_sounds.py; README.txt there).
##
## Made faults (the check, tools/metro_sound.gd): --metro-sound-break=bus (no Tunnel bus and no
## switching), --metro-sound-break=far (the trains' sounds do not fall off with distance).

const DEFAULT_REVERB := {"room_size": 0.66, "damping": 0.6, "predelay_ms": 20.0, "predelay_feedback": 0.1,
	"spread": 1.0, "hipass": 0.05, "dry": 1.0, "wet": 0.35, "lowpass_hz": 5000.0}
const DEFAULT_SOUNDS := {"roar": "sounds/train_roar.wav", "squeal": "sounds/train_squeal.wav",
	"brake": "sounds/train_brake.wav", "chime": "sounds/train_chime.wav", "bus": "Engines",
	"roar_gain_db": 0.0, "roar_speed": 18.0, "squeal_gain_db": -6.0, "squeal_radius": 300.0,
	"squeal_speed": 4.0, "brake_gain_db": -2.0, "chime_gain_db": -4.0, "unit_size": 12.0, "max_distance": 500.0}
const WORLD_BUSES := ["Cars", "Effects"]
const RULE := "base:tunnel_echo"

var main: Node
var under := false                  # the listener is under the land now (the Tunnel bus in use)
var break_bus := false
var break_far := false
var tunnel := -1                    # the Tunnel bus's index (-1: not made)
var stats := {"went_under": 0, "came_up": 0, "brake": 0, "chime": 0, "trains_sounded": 0}
var _streams: Dictionary = {}       # path -> AudioStream
var _state: Dictionary = {}         # "line/n" -> {seg, door, players: {roar, squeal, brake, chime}}


func _ready() -> void:
	name = "MetroSound"
	for arg in OS.get_cmdline_user_args():
		if arg == "--metro-sound-break=bus":
			break_bus = true
		elif arg == "--metro-sound-break=far":
			break_far = true


func setup(m: Node) -> void:
	main = m
	# Every train's sounds read now, with the game, not in the frame the first train is made
	# (a frame of 171 ms over the city, item 160).
	var confs: Array = [DEFAULT_SOUNDS]
	var cars: Dictionary = Mods.data("trains")
	for id in cars:
		if cars[id] is Dictionary:
			confs.append(sounds_of(cars[id]))
	for conf: Dictionary in confs:
		for what: String in ["roar", "squeal", "brake", "chime"]:
			_stream(str(conf[what]))


## The reverb's numbers: the rule file's "reverb" over the defaults.
static func reverb_conf() -> Dictionary:
	var conf := DEFAULT_REVERB.duplicate()
	var rule: Dictionary = Mods.rules.get(RULE, {})
	var r = rule.get("reverb", {})
	if r is Dictionary:
		conf.merge(r, true)
	return conf


## About how long the reverb takes to fall 60 dB, from its numbers: Freeverb's combs (about
## 32 ms long at the middle of the bank) feed back by room_size * 0.28 + 0.7; damping shortens
## the top, not this.
static func tail_s(conf: Dictionary) -> float:
	var g := float(conf["room_size"]) * 0.28 + 0.7
	return -3.0 * 0.032 / (log(g) / log(10.0))


## Make the Tunnel bus (once), next after the Master, so the world buses may send to it.
func _make_bus() -> void:
	if break_bus or tunnel != -1:
		return
	for b: String in WORLD_BUSES:
		if AudioServer.get_bus_index(b) == -1:
			return                          # (core/options.gd has not made them yet)
	if AudioServer.get_bus_index("Tunnel") != -1:
		# Left by an earlier MetroSound (leaving to the title reloads the scene): take it as it is.
		tunnel = AudioServer.get_bus_index("Tunnel")
		_route(false)
		return
	var conf := reverb_conf()
	AudioServer.add_bus()
	var i := AudioServer.bus_count - 1
	AudioServer.set_bus_name(i, "Tunnel")
	AudioServer.move_bus(i, 1)
	tunnel = AudioServer.get_bus_index("Tunnel")
	AudioServer.set_bus_send(tunnel, "Master")
	var verb := AudioEffectReverb.new()
	verb.room_size = float(conf["room_size"])
	verb.damping = float(conf["damping"])
	verb.predelay_msec = float(conf["predelay_ms"])
	verb.predelay_feedback = float(conf["predelay_feedback"])
	verb.spread = float(conf["spread"])
	verb.hipass = float(conf["hipass"])
	verb.dry = float(conf["dry"])
	verb.wet = float(conf["wet"])
	AudioServer.add_bus_effect(tunnel, verb)
	var low := AudioEffectLowPassFilter.new()
	low.cutoff_hz = float(conf["lowpass_hz"])
	AudioServer.add_bus_effect(tunnel, low)
	_route(false)


## Send the world buses through the Tunnel (or not), and switch its effects to match.
func _route(down: bool) -> void:
	tunnel = AudioServer.get_bus_index("Tunnel")
	if tunnel == -1:
		return
	for b: String in WORLD_BUSES:
		var i := AudioServer.get_bus_index(b)
		if i != -1:
			AudioServer.set_bus_send(i, "Tunnel" if down else "Master")
	for e in AudioServer.get_bus_effect_count(tunnel):
		AudioServer.set_bus_effect_enabled(tunnel, e, down)


## Where the listener is: the camera, or with no camera (no screen) the player's head.
func listener() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		return cam.global_position
	var me: Node3D = main.local_player() if main != null else null
	if me != null:
		return me.global_position + Vector3(0, 1.6, 0)
	return Vector3(INF, INF, INF)


func _process(_delta: float) -> void:
	if main == null:
		return
	_make_bus()
	var city = main.get("city")
	var now_under := false
	if main.get("in_game") == true and city != null and bool(Rules.get_value(RULE, true)):
		var ear := listener()
		now_under = is_finite(ear.x) and not city.under_at(ear).is_empty()
	if now_under != under and not break_bus:
		under = now_under
		_route(under)
		stats["went_under" if under else "came_up"] += 1
		Hooks.emit("view_under_land", {"under": under})
	_trains()


# --- the trains ---

func _stream(path: String) -> AudioStream:
	if not _streams.has(path):
		var s: AudioStream = null
		var full := path if path.begins_with("res://") else "res://mods/base/".path_join(path)
		if ResourceLoader.exists(full):
			s = load(full)
		_streams[path] = s
	return _streams[path]


## A car file's sounds over the defaults.
static func sounds_of(car: Dictionary) -> Dictionary:
	var conf := DEFAULT_SOUNDS.duplicate()
	var s = car.get("sounds", {})
	if s is Dictionary:
		conf.merge(s, true)
	return conf


func _player(body: Node3D, what: String, conf: Dictionary) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.name = "Train_" + what
	p.stream = _stream(str(conf[what]))
	p.bus = str(conf["bus"]) if AudioServer.get_bus_index(str(conf["bus"])) != -1 else "Cars"
	p.unit_size = float(conf["unit_size"])
	p.max_distance = float(conf["max_distance"])
	p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED if break_far else AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	p.volume_db = float(conf[what + "_gain_db"])
	body.add_child(p)
	return p


## How sharp the line's bend is at a distance along it: its radius in metres (INF: straight).
func bend_radius(line: String, x: float) -> float:
	var lines = main.trains.lines
	var length := float(main.trains.circuits[line]["length"])
	var a: Vector3 = lines.place_at(line, clampf(x - 10.0, 0.0, length))
	var b: Vector3 = lines.place_at(line, clampf(x, 0.0, length))
	var c: Vector3 = lines.place_at(line, clampf(x + 10.0, 0.0, length))
	var d1 := Vector2(b.x - a.x, b.z - a.z)
	var d2 := Vector2(c.x - b.x, c.z - b.z)
	if d1.length() < 0.5 or d2.length() < 0.5:
		return INF
	var ang := absf(d1.angle_to(d2))
	return INF if ang < 0.0001 else (d1.length() + d2.length()) / 2.0 / ang


## The roar's level (dB, before distance) and pitch at a speed; level -INF: stopped.
static func roar_at(conf: Dictionary, speed: float) -> Vector2:
	var s := absf(speed)
	if s < 0.3:
		return Vector2(-INF, 1.0)
	var r := s / float(conf["roar_speed"])
	return Vector2(float(conf["roar_gain_db"]) + 20.0 * log(clampf(r, 0.02, 1.5)) / log(10.0), clampf(0.5 + 0.5 * r, 0.5, 1.4))


## The squeal's level (dB, before distance) on a bend of this radius at a speed; -INF: none.
static func squeal_at(conf: Dictionary, radius: float, speed: float) -> float:
	var top := float(conf["squeal_radius"])
	if radius >= top or absf(speed) < float(conf["squeal_speed"]):
		return -INF
	var amount := (top - radius) / top * minf(absf(speed) / float(conf["roar_speed"]), 1.0)
	return float(conf["squeal_gain_db"]) + 20.0 * log(maxf(amount, 0.01)) / log(10.0)


## What a listener at `ear` hears of a player, in dB: its level less Godot's fall-off for its
## model (the same sum the engine makes; a machine with no screen cannot measure it). -80: nothing.
static func heard_db(p: AudioStreamPlayer3D, ear: Vector3) -> float:
	if p == null or not p.playing:
		return -80.0
	var dist := p.global_position.distance_to(ear)
	if p.max_distance > 0.0 and dist > p.max_distance:
		return -80.0
	var att := 0.0
	match p.attenuation_model:
		AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE:
			att = linear_to_db(1.0 / (dist / p.unit_size + 0.00001))
		AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE:
			att = linear_to_db(1.0 / (pow(dist / p.unit_size, 2.0) + 0.00001))
		AudioStreamPlayer3D.ATTENUATION_LOGARITHMIC:
			att = -20.0 * log(dist / p.unit_size + 0.00001) / log(10.0)
	return minf(att + p.volume_db, p.max_db)


func _trains() -> void:
	var trains = main.trains if main != null else null
	if trains == null or trains.lines == null:
		return
	for key: String in _state.keys():
		if not trains.shown.has(key) or not is_instance_valid(_state[key]["body"]):
			_state.erase(key)
	for key: String in trains.shown:
		var bodies: Array = trains.shown[key]
		if bodies.is_empty():
			continue
		var line := key.get_slice("/", 0)
		var n := int(key.get_slice("/", 1))
		var c: Dictionary = trains.circuits[line]
		var at: Dictionary = trains.train_at(line, n, trains.posed_t)
		var conf := sounds_of(c["car"])
		if not _state.has(key):
			var body: Node3D = bodies[bodies.size() / 2]
			var ps := {}
			for what: String in ["roar", "squeal", "brake", "chime"]:
				ps[what] = _player(body, what, conf)
			_state[key] = {"body": body, "seg": at["seg"], "door": at["door"], "players": ps}
			stats["trains_sounded"] += 1
		var st: Dictionary = _state[key]
		var ps: Dictionary = st["players"]
		var roar := roar_at(conf, float(at["v"]))
		_loop(ps["roar"], roar.x)
		(ps["roar"] as AudioStreamPlayer3D).pitch_scale = roar.y
		var sq := squeal_at(conf, bend_radius(line, float(at["x"])), float(at["v"]))
		_loop(ps["squeal"], sq)
		# Coming to a stand: the run's segment gives way to a stop.
		if int(at["seg"]) != int(st["seg"]) and str(c["segs"][int(at["seg"])]["kind"]) == "dwell":
			(ps["brake"] as AudioStreamPlayer3D).play()
			stats["brake"] += 1
		# The doors begin to shut.
		if float(st["door"]) >= 0.999 and float(at["door"]) < 0.999:
			(ps["chime"] as AudioStreamPlayer3D).play()
			stats["chime"] += 1
		st["seg"] = at["seg"]
		st["door"] = at["door"]


func _loop(p: AudioStreamPlayer3D, db: float) -> void:
	if is_inf(db) and db < 0.0:
		if p.playing:
			p.stop()
		return
	p.volume_db = db
	if not p.playing and p.stream != null:
		p.play()
