extends Node
## The sound of each place (pool P50). Node "PlaceSound", a child of main. Each place a mod lists in
## its ambience/ folder (mods/base/ambience/<place>.json) has one bed: a loop played flat on the
## Ambience bus (the options' "Ambience"), at full level within `full_within` metres of the
## place, falling away (an equal-power curve, cos) to silence at `reach`, and stopped beyond it, so
## a place is quiet when the listener is not there. Each machine makes its own from where its
## listener is; nothing is sent.
##
## A place's file:
##   "title"        what it is, for people reading the file
##   "at"           where it is: {"blocks": [block ids]} (the middle of every square of the map
##                  holding one of them), or {"stations": "metro"} (every station of a line of that
##                  kind under the land: the middle of its rail at the station; an open one, on
##                  the surface, has no hall and is left out)
##   "offsets"      optional block id -> list of [east, south] offsets in metres from the square centre
##   "falloff_m"    optional distance past full level for an extra 6 dB reduction, doubling with distance
##   "sound"        the loop, from the mod's root ("sounds/place_mill.wav"); a recording of the same
##                  name replaces the stand-in (tools/make_place_sounds.py makes those)
##   "gain_db"      its level at full
##   "full_within"  metres from the nearest of its places within which it is at full
##   "reach"        metres beyond which it is silent and stopped
##   "where"        "above": heard only above the land (silent in a tunnel or a station's hall);
##                  "under": heard only under it (`city.under_at`). Distance is measured flat for
##                  "above", in three dimensions for "under" (a platform lies below the street).
##   "station"      in place of "sound": a radio station's id ("mod:folder", core/radio.gd). The place
##                  plays that station's broadcast, the same song at the same moment as a car tuned
##                  to it (and as every other player hears), at the track's own trim under gain_db
##   "event"        heard only while this event is on ("mod:file" of an events/ folder; core/events.gd)
##   "ease_s"       seconds a change of level takes (0.5 if not given): going under the land or
##                  coming up crosses over in that time, not in a step
## Checked by `--placesound` (tools/place_sound.gd); `--placesound-break=range` hears every bed
## at full however far off its place is, which the check must catch; `--placesound-break=station`
## plays a station's place half a track away from its broadcast, which A6 must catch;
## `--placesound-break=stuck` keeps a station's place on the song it began with, which A7 must catch.
## A station's place is silent while the listener's own car is playing that station (the car's radio is
## the one copy heard); `--placesound-break=double` leaves it playing, which A8 must catch.

const Events := preload("res://core/events.gd")
const SILENT := -80.0
const FOLDER := "ambience"
const STATION_OFF_S := 2.0       # a station's place this far from the broadcast is moved to it (core/radio.gd, SEEK_IF_OFF_BY)

var main: Node
var places: Array = []           # each {id, title, conf, kind ("blocks"/"stations"), ids, where, anchors: Array[Vector3], player, amp (now, linear), target_db}
var ear_override = null          # tests only: a Vector3 to hear from in place of the camera or the player
var break_range := false         # --placesound-break=range: every bed at full, its reach ignored
var break_station := false       # --placesound-break=station: a station's place plays half a track off its broadcast
var break_double := false        # --placesound-break=double: a station's place plays on while the listener's own car plays that station
var own_station_test = null      # tests only: a String to take as the station of the listener's own car
var break_stuck := false         # --placesound-break=stuck: a station's place never takes the station's next song
var _made := false
var _stations_seen := -1


func _ready() -> void:
	name = "PlaceSound"
	break_range = "--placesound-break=range" in OS.get_cmdline_user_args()
	break_station = "--placesound-break=station" in OS.get_cmdline_user_args()
	break_stuck = "--placesound-break=stuck" in OS.get_cmdline_user_args()
	break_double = "--placesound-break=double" in OS.get_cmdline_user_args()


func setup(m: Node) -> void:
	main = m


## The places read from the mods (once, when the city is there and the Ambience bus is made).
func _make() -> bool:
	if AudioServer.get_bus_index("Ambience") == -1 or main == null or main.get("city") == null:
		return false
	var all: Dictionary = Mods.data(FOLDER)
	var keys := all.keys()
	keys.sort()
	for id: String in keys:
		var c: Dictionary = all[id]
		var at: Dictionary = c.get("at", {}) if c.get("at") is Dictionary else {}
		var p := {"id": id, "title": str(c.get("title", id)), "where": str(c.get("where", "above")), "event": str(c.get("event", "")),
			"gain_db": float(c.get("gain_db", -6.0)), "full": float(c.get("full_within", 30.0)),
			"reach": float(c.get("reach", 90.0)), "ease": maxf(0.01, float(c.get("ease_s", 0.5))),
			"anchors": [], "amp": 0.0, "target_db": SILENT, "d": INF,
			"station": str(c.get("station", "")), "trim": 0.0, "on": {}}
		p["offsets"] = c.get("offsets", {})
		p["falloff_m"] = float(c.get("falloff_m", 0.0))
		if at.has("stations"):
			p["kind"] = "stations"
			p["ids"] = [str(at["stations"])]
		else:
			p["kind"] = "blocks"
			p["ids"] = (at.get("blocks", []) as Array).map(func(b): return str(b))
		var player := AudioStreamPlayer.new()
		player.name = "Bed_" + id.replace(":", "_")
		if p["station"] == "":
			player.stream = _stream(id, str(c.get("sound", "")))
		player.bus = &"Ambience"            # (never Master, which no slider but the first reaches)
		player.volume_db = SILENT
		add_child(player)
		p["player"] = player
		places.append(p)
	_blocks()
	_made = true
	return true


## The place's loop: from its own mod, or the base game's of that name when the mod has none.
func _stream(id: String, rel: String) -> AudioStream:
	if rel == "":
		return null
	var path := Mods.dir_of(id.get_slice(":", 0)).path_join(rel)
	if not FileAccess.file_exists(path):
		path = Mods.dir_of("base").path_join(rel)
	var s: AudioStream = Mods.sound(path)
	if s is AudioStreamWAV:
		var w := s as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = int(round(w.get_length() * w.mix_rate))
	elif s is AudioStreamOggVorbis or s is AudioStreamMP3:
		s.set("loop", true)
	return s


## Block-centred unless the place specifies sound sources within the block.
func _blocks() -> void:
	var city = main.city
	var cs: float = city.cell_size
	for p: Dictionary in places:
		if p["kind"] != "blocks":
			continue
		var anchors: Array = []
		for k: Vector2i in city.cells:
			var id := str(city.cells[k].get("block_id", ""))
			if id in p["ids"]:
				for offset in p["offsets"].get(id, [[0, 0]]):
					anchors.append(Vector3(k.x * cs + offset[0], 0.0, k.y * cs + offset[1]))
		p["anchors"] = anchors


## The stations, once the lines have made them (core/lines.gd makes them when the land is there).
func _stations() -> void:
	var city = main.city
	var lines = city.ways.lines if city.get("ways") != null and city.ways.get("lines") != null else null
	if lines == null or lines.stations.size() == _stations_seen:
		return
	_stations_seen = lines.stations.size()
	for p: Dictionary in places:
		if p["kind"] != "stations":
			continue
		var want: String = p["ids"][0]
		var anchors: Array = []
		for st: Dictionary in lines.stations:
			var kind := str((lines.list.get(st["line"], {}) as Dictionary).get("kind", ""))
			var o: Vector3 = (st["xf"] as Transform3D).origin
			if (kind == want or kind.get_slice(":", 1) == want) and not (city.under_at(o + Vector3(0, 1.6, 0)) as Dictionary).is_empty():
				anchors.append(o)     # (an open station, on the surface, has no hall to hear it in: only those under the land)
		p["anchors"] = anchors


## Where the listener is: a test's place, else the camera or the player's head (core/metro_sound.gd).
func ear() -> Vector3:
	if ear_override is Vector3:
		return ear_override
	var ms = main.get("metro_sound") if main else null
	if ms != null and ms.has_method("listener"):
		return ms.listener()
	return Vector3(INF, INF, INF)


## The distance from `at` to the nearest of a place's spots (flat above the land, whole under it).
static func distance(p: Dictionary, at: Vector3) -> float:
	var best := INF
	for a: Vector3 in p["anchors"]:
		var d: float = at.distance_to(a) if p["where"] == "under" else Vector2(at.x - a.x, at.z - a.z).length()
		best = minf(best, d)
	return best


## The level a place's bed is wanted at, heard from `at` with `under` (the listener under the land):
## SILENT outside its reach or on the wrong side of the land.
func level_at(p: Dictionary, at: Vector3, under: bool) -> float:
	if not is_finite(at.x) or (p["where"] == "under") != under:
		return SILENT
	var d := distance(p, at)
	if break_range and is_finite(d):
		return p["gain_db"]
	if d >= p["reach"]:
		return SILENT
	if d <= p["full"]:
		return p["gain_db"]
	var t: float = (d - p["full"]) / maxf(0.01, p["reach"] - p["full"])
	var gain := cos(t * PI * 0.5)
	var falloff := float(p.get("falloff_m", 0.0))
	if falloff > 0.0:
		gain /= 1.0 + (d - p["full"]) / falloff
	return maxf(SILENT, p["gain_db"] + linear_to_db(gain))


func _process(delta: float) -> void:
	if main == null or not main.get("in_game"):
		return
	if not _made and not _make():
		return
	_stations()
	var at := ear()
	var city = main.city
	var under: bool = is_finite(at.x) and city.has_method("under_at") and not (city.under_at(at) as Dictionary).is_empty()
	var own := _own_station()
	for p: Dictionary in places:
		p["d"] = distance(p, at) if is_finite(at.x) else INF
		p["target_db"] = level_at(p, at, under) if p["event"] == "" or Events.on(p["event"]) else SILENT
		if p["station"] != "" and p["station"] == own and not break_double:
			p["target_db"] = SILENT      # (the listener's own car is playing this station: one copy of the song, not two a moment apart)
		var want := 0.0 if p["target_db"] <= SILENT else db_to_linear(p["target_db"])
		var step: float = delta / p["ease"] * maxf(db_to_linear(p["gain_db"]), 0.001)
		p["amp"] = move_toward(p["amp"], want, step)
		var player: AudioStreamPlayer = p["player"]
		if p["amp"] <= 0.0:
			if player.playing:
				player.stop()
			player.volume_db = SILENT
		elif p["station"] != "":
			_broadcast(p, player)
		else:
			player.volume_db = maxf(SILENT, linear_to_db(p["amp"]))
			if not player.playing and player.stream != null:
				player.play()


## The station the listener's own car is playing on this machine ("" on foot, or with the radio off).
func _own_station() -> String:
	if own_station_test is String:
		return own_station_test
	var radio = main.get("radio")
	var me = main.local_player() if main.has_method("local_player") else null
	if radio == null or me == null or me.get("vehicle") == null or not is_instance_valid(me.vehicle):
		return ""
	return radio.station_of(me.vehicle)


## A station's place: its player holds the station's song of this moment, at the broadcast's place in
## it (silent while the radio is still reading the station's files).
func _broadcast(p: Dictionary, player: AudioStreamPlayer) -> void:
	var radio = main.get("radio")
	var on: Dictionary = radio.what_is_on(p["station"]) if radio != null else {}
	p["on"] = on
	if on.is_empty() or on.get("stream") == null:
		if player.playing:
			player.stop()
		return
	var at := float(on["at"])
	if break_stuck and player.stream != null and player.stream != on["stream"]:
		return
	if break_station:
		at = fmod(at + float(on["length"]) * 0.5, float(on["length"]))
	p["trim"] = float(on["gain_db"])
	player.volume_db = maxf(SILENT, linear_to_db(p["amp"]) + p["trim"])
	if player.stream != on["stream"] or not player.playing:
		player.stream = on["stream"]
		player.play(at)
	elif absf(player.get_playback_position() - at) > STATION_OFF_S:
		player.seek(at)


## For the checks: each place's state now.
func report() -> Array:
	var out: Array = []
	for p: Dictionary in places:
		var player: AudioStreamPlayer = p["player"]
		out.append({"id": p["id"], "anchors": (p["anchors"] as Array).size(), "d": p["d"], "target_db": p["target_db"],
			"playing": player.playing, "volume_db": player.volume_db, "stream": player.stream != null,
			"bus": str(player.bus), "full": p["full"], "reach": p["reach"], "gain_db": p["gain_db"], "where": p["where"],
			"station": p["station"], "trim": p["trim"], "title": str((p["on"] as Dictionary).get("title", ""))})
	return out
