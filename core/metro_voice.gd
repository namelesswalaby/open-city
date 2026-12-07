extends Node
## The platform's voice (pool P56, "a rider's metro: the voice, the sounds, the doors"). Node
## "MetroVoice", a child of main, made beside MetroSound. No spoken voice: the announcements are
## words, short ones on the station's boards (core/trains.gd, _board_text, puts them in the board's
## top row while they hold) and longer ones ("screen") on the screen of a rider standing in that station's hall (main.toast),
## and with each goes a stand-in chime from the platform.
##
## For every station of every ride, each way (leg), three moments of a train's stop, all worked
## out from the trains' clock and the host's shared lateness (core/trains.gd), so a guest hears
## and reads the same at the same moment and nothing is sent:
##   arrive   `arrive_s` before a train stops there: the arrival chime; the words hold until it
##            stands
##   doors    its doors begin to open (0.5 s into the stop): the doors chime
##   closing  `warn_s` before its doors begin to shut: the closing warning; the words hold until
##            it leaves. (The car's own chime as the doors move is core/metro_sound.gd's.)
## A station under the land plays the "_under" sounds, one in the open the "_open" ones (the
## line kind's file, "voice"); on the "Effects" bus, so under the land the Tunnel bus rings them.
## Each (station, leg) has one AudioStreamPlayer3D over its platform's middle, 3 m up.
##
## Made faults (the check, tools/metro_voice.gd): --metro-voice-break=idle (every platform chimes
## every 7 s, train or none), --metro-voice-break=missing (the first station gets no players).

const DEFAULT := {"arrive_s": 12.0, "warn_s": 2.5,
	"arrive_under": "sounds/metro_arrive_under.wav", "arrive_open": "sounds/metro_arrive_open.wav",
	"doors_under": "sounds/metro_doors_under.wav", "doors_open": "sounds/metro_doors_open.wav",
	"closing_under": "sounds/metro_closing_under.wav", "closing_open": "sounds/metro_closing_open.wav",
	"bus": "Effects", "gain_db": -6.0, "unit_size": 10.0, "max_distance": 90.0,
	"words": {"arrive": "Train due: stand back", "doors": "Doors open", "closing": "Doors closing"},
	"screen": {"arrive": "Stand back: the train to {to} is coming in", "doors": "The train to {to}: doors open",
		"closing": "Doors closing: stand clear"}}
const EVENTS := ["arrive", "doors", "closing"]

var main: Node
var break_idle := false
var break_missing := false
## "ride|station|leg" -> {ride, station, leg, title, to, under, ts, dur, conf, player, prev: {n: rel}, last: event, at: [clock]}
var platforms: Dictionary = {}
var made := false
var stats := {"arrive": 0, "doors": 0, "closing": 0, "toasts": 0}
var _streams: Dictionary = {}
var _idle_in := 7.0


func _ready() -> void:
	name = "MetroVoice"
	for arg in OS.get_cmdline_user_args():
		if arg == "--metro-voice-break=idle":
			break_idle = true
		elif arg == "--metro-voice-break=missing":
			break_missing = true


func setup(m: Node) -> void:
	main = m


## A ride's voice: the line kind's "voice" over the defaults.
static func conf_of(line: Dictionary) -> Dictionary:
	var conf := DEFAULT.duplicate(true)
	var form = line.get("form", {})
	var v = form.get("voice", {}) if form is Dictionary else {}
	if v is Dictionary:
		var keep := {}
		for k: String in ["words", "screen"]:
			keep[k] = conf[k].duplicate()
			if v.get(k) is Dictionary:
				keep[k].merge(v[k], true)
		conf.merge(v, true)
		conf.merge(keep, true)
	return conf


func _stream(path: String) -> AudioStream:
	if not _streams.has(path):
		var full := path if path.begins_with("res://") else "res://mods/base/".path_join(path)
		_streams[path] = load(full) if ResourceLoader.exists(full) else null
	return _streams[path]


func _make() -> void:
	var trains = main.get("trains")
	if made or trains == null or trains.lines == null or trains.circuits.is_empty():
		return
	made = true
	var lines = trains.lines
	var first := true
	for ride: String in trains.circuits:
		var line: Dictionary = lines._line(ride)
		var conf := conf_of(line)
		var c: Dictionary = trains.circuits[ride]
		var stations: Array = line["stations"]
		var lo := {}
		var hi := {}
		for s: Dictionary in stations:
			if lo.is_empty() or float(s["dist"]) < float(lo["dist"]):
				lo = s
			if hi.is_empty() or float(s["dist"]) > float(hi["dist"]):
				hi = s
		for s: Dictionary in stations:
			if break_missing and first:
				first = false
				continue
			var place: Vector3 = lines.place_at(ride, float(s["dist"]))
			var under: bool = not lines.under_at(place + Vector3.UP * 1.5).is_empty()
			for leg: String in ["out", "back"]:
				var ts := -1.0
				var dur := 0.0
				for seg: Dictionary in c["segs"]:
					if seg["kind"] == "dwell" and seg["station"] == s["name"] and seg["leg"] == leg:
						ts = float(seg["t"])
						dur = float(seg["dur"])
				if ts < 0.0:
					continue
				var end: Dictionary = hi if leg == "out" else lo
				if end["name"] == s["name"]:
					end = lo if leg == "out" else hi
				var p := AudioStreamPlayer3D.new()
				p.name = "Voice_%s_%s_%s" % [ride, s["name"], leg]
				p.bus = str(conf["bus"]) if AudioServer.get_bus_index(str(conf["bus"])) != -1 else "Effects"     # (never Master, which no slider but the first turns down: tools/options.gd)
				p.unit_size = float(conf["unit_size"])
				p.max_distance = float(conf["max_distance"])
				p.volume_db = float(conf["gain_db"])
				add_child(p)
				p.global_position = trains.track_point(ride, leg, float(s["dist"])) + Vector3.UP * 3.0
				platforms["%s|%s|%s" % [ride, s["name"], leg]] = {"ride": ride, "station": str(s["name"]),
					"leg": leg, "title": str(s.get("title", s["name"])), "to": str(end.get("title", end["name"])),
					"under": under, "ts": ts, "dur": dur, "move": float(c["car"]["door_move"]), "conf": conf, "player": p, "prev": {}, "last": "", "at": -INF}


## Where a train stands against a platform's stop, in seconds: below 0 it is that far off,
## 0 to dur it stands there. The nearest such train of the ride's, and its rel.
func nearest_rel(pf: Dictionary) -> float:
	var trains = main.trains
	var c: Dictionary = trains.circuits[pf["ride"]]
	var period := float(c["period"])
	var t: float = trains.now()
	var best := -INF
	for n in int(c["n"]):
		var rel := _rel(trains, c, pf, n, t, period)
		if rel < float(pf["dur"]) and rel > best:
			best = rel
	return best


func _rel(trains: Node, c: Dictionary, pf: Dictionary, n: int, t: float, period: float) -> float:
	var lh: Array = trains._late_of(pf["ride"], n)
	var te := t if float(lh[1]) < 0.0 else minf(t, float(lh[1]))
	var tm := fposmod(te - n * float(c["headway"]) - float(lh[0]), period)
	return fposmod(tm - float(pf["ts"]) + period / 2.0, period) - period / 2.0


## When in the stop each moment falls (seconds of rel).
static func moments(pf: Dictionary) -> Dictionary:
	var conf: Dictionary = pf["conf"]
	var dur := float(pf["dur"])
	var shut := dur - 0.5 - float(pf["move"])    # (core/trains.gd, train_at: the doors begin to shut door_move before the stop's last 0.5 s)
	return {"arrive": -float(conf["arrive_s"]), "doors": 0.5, "closing": clampf(shut - float(conf["warn_s"]), 0.6, maxf(shut, 0.6))}


## The words a platform's announcement shows now ("" for none), worked out from the clock alone.
func words_now(pf: Dictionary) -> String:
	var rel := nearest_rel(pf)
	var m := moments(pf)
	var ev := ""
	if rel >= float(m["closing"]):
		ev = "closing"
	elif rel >= float(m["doors"]):
		ev = "doors"
	elif rel >= float(m["arrive"]):
		ev = "arrive"
	if ev == "":
		return ""
	return str(pf["conf"]["words"][ev]).replace("{to}", str(pf["to"])).replace("{at}", str(pf["title"]))


## For a board (core/trains.gd): the words of either leg's announcement at a station, the out
## leg's first, with the leg's arrow before them; "" for none.
func board_words(ride: String, station: String) -> String:
	for leg: String in ["out", "back"]:
		var pf: Dictionary = platforms.get("%s|%s|%s" % [ride, station, leg], {})
		if pf.is_empty():
			continue
		var w := words_now(pf)
		if w != "":
			return "%s %s" % [">" if leg == "out" else "<", w]
	return ""


func _process(delta: float) -> void:
	if main == null or main.get("in_game") != true:
		return
	_make()
	var trains = main.trains
	if platforms.is_empty() or not trains.clock_known():
		return
	if break_idle:
		_idle_in -= delta
		if _idle_in <= 0.0:
			_idle_in = 7.0
			for key: String in platforms:
				_sound(platforms[key], "arrive")
		return
	var t: float = trains.now()
	for key: String in platforms:
		var pf: Dictionary = platforms[key]
		var c: Dictionary = trains.circuits[pf["ride"]]
		var period := float(c["period"])
		var m := moments(pf)
		var prev: Dictionary = pf["prev"]
		for n in int(c["n"]):
			var rel := _rel(trains, c, pf, n, t, period)
			if prev.has(n) and rel > float(prev[n]) and rel - float(prev[n]) < 1.0:
				for ev: String in EVENTS:
					if float(prev[n]) < float(m[ev]) and rel >= float(m[ev]):
						_sound(pf, ev)
			prev[n] = rel


func _sound(pf: Dictionary, ev: String) -> void:
	var conf: Dictionary = pf["conf"]
	var p: AudioStreamPlayer3D = pf["player"]
	p.stream = _stream(str(conf["%s_%s" % [ev, "under" if pf["under"] else "open"]]))
	if p.stream != null:
		p.play()
	pf["last"] = ev
	pf["at"] = main.trains.now()
	stats[ev] += 1
	Hooks.emit("metro_announce", {"line": pf["ride"], "station": pf["station"], "leg": pf["leg"], "what": ev})
	# The rider standing in this station's hall reads it on the screen too.
	if main.trains.here_station == pf["station"] and main.has_method("toast"):
		var w: String = str(conf["screen"][ev]).replace("{to}", str(pf["to"])).replace("{at}", str(pf["title"]))
		main.toast(w)
		stats["toasts"] += 1
