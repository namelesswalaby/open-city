extends Node
## The weather's sound (Ada's design, Iteration 287, Part 9, rules W5 and W10; built in WS6). Node
## "WeatherSound", a child of the weather keeper (core/weather_keeper.gd), which steps it. Each
## machine makes its own from the record and sends nothing (W1).
##
## - **The beds** play flat, not from a place, and end on the Ambience bus (the menu's "Ambience",
##   item 238), so that one slider governs them. Light and heavy rain cross at equal
##   power by the record's `rain`, and every rain bed falls `rain_law_db` for each tenfold less rain
##   (15: a storm stands well over drizzle; item 215); the wind follows `wind`. Their levels are eased (W5: only what is
##   heard); what the game decides by is untouched.
## - **Under a roof** (W10: the listener's `open`, 0 with a solid within 40 m straight above, asked
##   four times a second and eased across in `roof_ease_s`): the open bed falls `under_roof_db` and is
##   low-passed down to `roof_lowpass_hz` (its own bus, "WeatherOpen", sending to Ambience), and the
##   roof's bed rises. **In a car with a roof**: the tin bed, the open bed `in_car_db` down.
## - **Under the land** (`city.under_at`, asked every frame): every bed falls silent within
##   `under_land_s`, so none of it rings in the Tunnel's reverb (Ambience sends to Effects, which the
##   Tunnel takes under the land: only the half second of the fade could). Thunder there is 18 dB
##   down and low-passed at 200 Hz, and does ring.
## - **Thunder** (`thunder_at`): a strike at distance d begins d / sound_speed seconds after its
##   flash, the file by distance, the level falling 6 dB a doubling from 300 m (to no lower than
##   30 dB down), a low-pass falling with the distance, played from the strike's bearing (so it has
##   a side), three voices at most. WS7's strikes call it; the check calls it by hand.
##
## Every number is mods/base/weather/sound.json; every sound a file in mods/base/sounds/ that a
## recording of the same name replaces (tools/make_weather_sounds.py makes the stand-ins).
## Checked by `--weathers=sound` (tools/weathers_sound.gd); `--weathers-break=delay` plays thunder at
## the flash, which the check must catch.

const Weather := preload("res://core/weather.gd")
const Options := preload("res://core/options.gd")
const FILE := "sound"
const OPEN_BUS := "WeatherOpen"
const BEDS := ["light", "heavy", "wind", "roof", "tin"]
const SILENT := -80.0
const ASK_EVERY := 0.25          # seconds between the listener's roof questions (W10: at most four a second)

var keeper: Node
var conf: Dictionary = {}
var players: Dictionary = {}     # bed -> AudioStreamPlayer
var levels: Dictionary = {}      # bed -> the dB it is set to now (SILENT: stopped)
var open := 1.0                  # the listener's open, eased (1 under the sky, 0 under a roof)
var open_now := 1.0              # the last answer, not eased
var land := 1.0                  # 1 above the land, falling to 0 under it (eased over under_land_s)
var under := false               # the listener is under the land
var in_car := false              # the listener is in a vehicle with a roof
var cutoff := 20000.0            # the open bed's low-pass now
var no_delay := false            # tests only (--weathers-break=delay): thunder at the flash
var ear_override = null          # tests only: a Vector3 to hear from in place of the camera or the player
var thunders: Array = []         # each strike asked for: {place, d, flash, due, began (usec, -1 until it does), file, db, hz, voice}
var _voices: Array = []          # [AudioStreamPlayer3D, bus name]
var _ask_since := INF
var _made := false
var _to_read: Array = []         # the sounds still to be read from disk, one a frame from the first step on


func _ready() -> void:
	name = "WeatherSound"
	for arg in OS.get_cmdline_user_args():
		if arg == "--weathers-break=delay":
			no_delay = true


## sound.json, a mod's laid over the base's key by key.
static func read_conf() -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var mods: Node = tree.root.get_node_or_null("Mods") if tree else null
	var list: Array = []
	if mods:
		var all: Dictionary = mods.data(Weather.FOLDER)
		for k: String in all:
			if k.get_slice(":", 1) == FILE:
				list.append(all[k])
	return Weather.merged(list)


## A sound from the data, looped if `loops` (a file read from disk carries no import's loop).
func stream_of(part: String, loops: bool) -> AudioStream:
	var rel := str((conf.get("files", {}) as Dictionary).get(part, ""))
	if rel == "":
		return null
	var s: AudioStream = Mods.sound(Mods.dir_of("base").path_join(rel))     # (read from the file: swap it for a recording)
	if s is AudioStreamWAV and loops:
		var w := s as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = int(round(w.get_length() * w.mix_rate))
	elif s is AudioStreamOggVorbis or s is AudioStreamMP3:
		s.set("loop", loops)
	return s


func _make() -> bool:
	var bus := str(conf.get("bus", "Ambience"))
	if AudioServer.get_bus_index(bus) == -1:
		return false                                  # (core/options.gd has not made the buses yet)
	var low := AudioEffectLowPassFilter.new()
	low.cutoff_hz = float(conf.get("open_lowpass_hz", 20000.0))
	Options.bus(OPEN_BUS, "", 0.0, low, bus)
	for b: String in BEDS:
		var p := AudioStreamPlayer.new()
		p.name = "Bed_" + b
		p.stream = stream_of(b, true)
		p.bus = OPEN_BUS if b in ["light", "heavy", "wind"] else bus
		p.volume_db = SILENT
		add_child(p)
		players[b] = p
		levels[b] = SILENT
	var n := int((conf.get("thunder", {}) as Dictionary).get("voices", 3))
	for i in n:
		var vb := "Thunder%d" % (i + 1)
		var vl := AudioEffectLowPassFilter.new()
		Options.bus(vb, "", 0.0, vl, bus)
		var v := AudioStreamPlayer3D.new()
		v.name = "Thunder%d" % (i + 1)
		v.bus = vb
		v.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
		v.max_distance = 0.0
		v.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED
		add_child(v)
		_voices.append([v, vb])
	return true


## Where the listener is: a test's place, the camera, or with no camera the player's head.
func ear() -> Vector3:
	if ear_override is Vector3:
		return ear_override
	var main: Node = keeper.main if keeper else null
	var ms = main.get("metro_sound") if main else null
	if ms != null and ms.has_method("listener"):
		return ms.listener()
	return Vector3(INF, INF, INF)


## W10 for the listener: 0 with a solid that does not move within 40 m straight above, else 1.
## (WS4 puts the same question in core/weather.gd as Weather.open_at; this asks it for the ear.)
func open_at(place: Vector3) -> float:
	if not is_inside_tree():
		return 1.0
	var world := get_viewport().find_world_3d()
	if world == null or world.direct_space_state == null:
		return 1.0
	var q := PhysicsRayQueryParameters3D.create(place + Vector3.UP * 0.3, place + Vector3.UP * 40.0)
	var ex: Array[RID] = []
	for i in 6:
		q.exclude = ex
		var hit := world.direct_space_state.intersect_ray(q)
		if hit.is_empty():
			return 1.0
		if not (hit["collider"] is RigidBody3D or hit["collider"] is CharacterBody3D):
			return 0.0
		ex.append(hit["rid"])
	return 1.0


## The level a bed wants now, in dB (SILENT: none), before the land's fade.
func bed_db(b: String, rec: Dictionary) -> float:
	var rain := clampf(float(rec.get("rain", 0.0)), 0.0, 1.0)
	var wind := clampf(float(rec.get("wind", 0.0)), 0.0, 1.0)
	var rain_db := float(conf.get("rain_law_db", 10.0)) * log(rain) / log(10.0) if rain > 0.0 else SILENT
	var cover := 1.0 - open                     # 0 in the open, 1 fully under
	var open_fall := float(conf.get("under_roof_db", -10.0)) * cover
	if in_car:
		open_fall = float(conf.get("in_car_db", -12.0))
	match b:
		"light", "heavy":
			if rain <= 0.0:
				return SILENT
			var share := cos(rain * PI / 2.0) if b == "light" else sin(rain * PI / 2.0)
			if share < 0.001:
				return SILENT
			return float(conf.get("rain_db", -14.0)) + rain_db + linear_to_db(share) + open_fall
		"wind":
			if wind <= 0.0:
				return SILENT
			return float(conf.get("wind_db", -20.0)) + 20.0 * log(wind) / log(10.0) + open_fall
		"roof":
			if rain <= 0.0 or in_car or cover < 0.001:
				return SILENT
			return float(conf.get("roof_db", -12.0)) + rain_db + linear_to_db(cover)
		"tin":
			if rain <= 0.0 or not in_car:
				return SILENT
			return float(conf.get("tin_db", -14.0)) + rain_db
	return SILENT


## The keeper's step: called each frame with the pure record.
func step(delta: float, rec: Dictionary) -> void:
	if conf.is_empty():
		conf = read_conf()
		if not "--firstrain-break=unready" in OS.get_cmdline_user_args():
			_to_read = (conf.get("files", {}) as Dictionary).values()
	if not _to_read.is_empty():
		Mods.sound(Mods.dir_of("base").path_join(str(_to_read.pop_back())))     # (kept by Mods: 35 ms of files were read at the first drop, Windows 856)
	if not _made:
		# made when first wanted, so that clear adds not even a bus (W6)
		if float(rec.get("rain", 0.0)) <= 0.0 and float(rec.get("wind", 0.0)) <= 0.0 and thunders.is_empty():
			return
		_made = _make()
		if not _made:
			return
	var at := ear()
	var main: Node = keeper.main if keeper else null
	var city = main.get("city") if main else null
	under = is_finite(at.x) and city != null and city.has_method("under_at") and not (city.under_at(at) as Dictionary).is_empty()
	_ask_since += delta
	if _ask_since >= ASK_EVERY and is_finite(at.x):
		_ask_since = 0.0
		open_now = 0.0 if under else open_at(at)
		in_car = _in_car(main)
	var ease_s := maxf(float(conf.get("roof_ease_s", 0.3)), 0.01)
	open = move_toward(open, open_now, delta / ease_s)
	var land_s := maxf(float(conf.get("under_land_s", 0.5)), 0.01)
	land = move_toward(land, 0.0 if under else 1.0, delta / land_s)
	# the open bed's low-pass, across in the log of its frequency
	var hi := float(conf.get("open_lowpass_hz", 20000.0))
	var lo := float(conf.get("roof_lowpass_hz", 2500.0))
	var cover := 0.75 if in_car else 1.0 - open
	cutoff = exp(lerpf(log(hi), log(lo), cover))
	var bi := AudioServer.get_bus_index(OPEN_BUS)
	if bi != -1 and AudioServer.get_bus_effect_count(bi) > 0:
		var fx := AudioServer.get_bus_effect(bi, 0) as AudioEffectLowPassFilter
		if fx and absf(fx.cutoff_hz - cutoff) > 1.0:
			fx.cutoff_hz = cutoff
	for b: String in BEDS:
		var want := bed_db(b, rec)
		if want > SILENT:
			want += linear_to_db(land) if land > 0.0 else SILENT - want
		_set_bed(b, maxf(want, SILENT))
	_thunder_step()


func _set_bed(b: String, db: float) -> void:
	var p: AudioStreamPlayer = players.get(b)
	if p == null:
		return
	levels[b] = db
	if db <= SILENT + 0.01:
		if p.playing:
			p.stop()
		p.volume_db = SILENT
		return
	p.volume_db = db
	if not p.playing and p.stream != null:
		p.play()


func _in_car(main: Node) -> bool:
	var me = main.local_player() if main and main.has_method("local_player") else null
	var v = me.get("vehicle") if me else null
	if v == null or not is_instance_valid(v):
		return false
	var id := str(v.get("def_id"))
	id = id.get_slice(":", 1) if ":" in id else id
	return not (id in (conf.get("open_vehicles", []) as Array))


# --- thunder ---

## The file, level (dB) and low-pass (Hz) for a strike `d` metres off; file "" beyond hearing.
func thunder_for(d: float) -> Dictionary:
	var t: Dictionary = conf.get("thunder", {})
	var file := ""
	if d < float(t.get("near_m", 600)):
		file = "near"
	elif d < float(t.get("mid_m", 2500)):
		file = "mid"
	elif d < float(t.get("far_m", 8000)):
		file = "far"
	var ref := float(t.get("ref_m", 300))
	var fall := -6.0 * log(maxf(d, ref) / ref) / log(2.0)
	var db := float(t.get("gain_db", 0.0)) + maxf(fall, float(t.get("floor_db", -30.0)))
	var pts: Array = t.get("lowpass", [[0, 20000]])
	var hz := float(pts[pts.size() - 1][1])
	for i in pts.size() - 1:
		var a: Array = pts[i]
		var b: Array = pts[i + 1]
		if d <= float(b[0]):
			var u := clampf((d - float(a[0])) / maxf(float(b[0]) - float(a[0]), 0.001), 0.0, 1.0)
			hz = exp(lerpf(log(float(a[1])), log(float(b[1])), u))
			break
	if d < float(pts[0][0]):
		hz = float(pts[0][1])
	return {"file": file, "db": db, "hz": hz}


## A strike at `place` flashed at `flash_usec` (Time.get_ticks_usec; -1: now). Its thunder begins
## distance / sound_speed seconds later. Returns the entry kept in `thunders`.
func thunder_at(place: Vector3, flash_usec: int = -1) -> Dictionary:
	if conf.is_empty():
		conf = read_conf()
	var flash := Time.get_ticks_usec() if flash_usec < 0 else flash_usec
	var at := ear()
	var d := Vector2(place.x - at.x, place.z - at.z).length() if is_finite(at.x) else 0.0
	var speed := float(Weather.files()["states"].get("sound_speed", 343.0))
	var delay := 0.0 if no_delay else d / maxf(speed, 1.0)
	var e := thunder_for(d)
	e.merge({"place": place, "d": d, "flash": flash, "due": flash + int(delay * 1e6), "began": -1, "voice": -1})
	thunders.append(e)
	if thunders.size() > 32:
		thunders.pop_front()
	return e


func _thunder_step() -> void:
	var now := Time.get_ticks_usec()
	for e: Dictionary in thunders:
		if int(e["began"]) >= 0 or now < int(e["due"]):
			continue
		e["began"] = now
		if str(e["file"]) == "":
			continue
		var stream := stream_of(str(e["file"]), false)
		var free := -1
		for i in _voices.size():
			if not (_voices[i][0] as AudioStreamPlayer3D).playing:
				free = i
				break
		if free == -1 or stream == null:
			continue                                   # (three voices at most: a fourth is not heard)
		var t: Dictionary = conf.get("thunder", {})
		var db := float(e["db"])
		var hz := float(e["hz"])
		if under:
			db += float(t.get("under_land_db", -18.0))
			hz = minf(hz, float(t.get("under_land_hz", 200.0)))
		e["voice"] = free
		e["heard_db"] = db
		e["heard_hz"] = hz
		var v: AudioStreamPlayer3D = _voices[free][0]
		var bi := AudioServer.get_bus_index(str(_voices[free][1]))
		if bi != -1 and AudioServer.get_bus_effect_count(bi) > 0:
			(AudioServer.get_bus_effect(bi, 0) as AudioEffectLowPassFilter).cutoff_hz = hz
		var at := ear()
		var dir := Vector3(e["place"].x - at.x, 0.0, e["place"].z - at.z)
		if is_finite(at.x):
			v.global_position = at + (dir.normalized() if dir.length() > 0.01 else Vector3.FORWARD) * float(t.get("place_m", 30.0))
		v.stream = stream
		v.volume_db = db
		v.play()


## Which bus a bed's sound reaches in the end, through the sends ("" if it never reaches `to`).
static func reaches(bus: String, to: String) -> bool:
	var seen := {}
	while bus != "" and not seen.has(bus):
		if bus == to:
			return true
		seen[bus] = true
		var i := AudioServer.get_bus_index(bus)
		if i == -1:
			return false
		bus = str(AudioServer.get_bus_send(i))
	return false
