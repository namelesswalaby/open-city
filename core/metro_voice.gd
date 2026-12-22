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
## Spoken (item 323, walaby, 2026-12-08: "maybe use the Claudia voice for station alerts?"):
## after the chime (`spoken.after_s`) a voice says it, from one file per line and station that
## tools/make_announcements.py speaks in Claudia's Piper voice (tools/radio_talk/claudia.json)
## into `spoken.folder`/<line>/<key>.wav; any of them may be replaced by a recording. Keys:
##   on the platform   arriving_<station>_<leg> ("The train to {to} is now arriving.", with the
##                     arrival chime) and stand_clear (with the closing warning)
##   inside the car    next_<station> (`next_after_s` after the train leaves a stop), and at the
##                     stop, as its doors open, this_<station> then, at the leg's last station,
##                     terminates. Heard by the rider aboard (core/aboard.gd) on every machine,
##                     worked out from the clock (cues_between), with the words on the screen.
## A missing file is said nowhere: the chime and the words stand alone, as before.
##
## Made faults (the check, tools/metro_voice.gd): --metro-voice-break=idle (every platform chimes
## every 7 s, train or none), --metro-voice-break=missing (the first station gets no players),
## --metro-voice-break=spoken (inside the car, "this is" names the station after the one stopped at).

const DEFAULT := {"arrive_s": 12.0, "warn_s": 2.5,
	"arrive_under": "sounds/metro_arrive_under.wav", "arrive_open": "sounds/metro_arrive_open.wav",
	"doors_under": "sounds/metro_doors_under.wav", "doors_open": "sounds/metro_doors_open.wav",
	"closing_under": "sounds/metro_closing_under.wav", "closing_open": "sounds/metro_closing_open.wav",
	"bus": "Effects", "gain_db": -6.0, "unit_size": 10.0, "max_distance": 90.0,
	"words": {"arrive": "Train due: stand back", "doors": "Doors open", "closing": "Doors closing"},
	"screen": {"arrive": "Stand back: the train to {to} is coming in", "doors": "The train to {to}: doors open",
		"closing": "Doors closing: stand clear"},
	"spoken": {"folder": "sounds/announce", "after_s": 1.6, "gain_db": -4.0, "next_after_s": 4.0,
		"arriving": "The train to {to} is now arriving.", "stand_clear": "Please stand clear of the doors.",
		"next": "The next station is {name}.", "this": "This is {name}.", "terminates": "This train terminates here."}}
const EVENTS := ["arrive", "doors", "closing"]

var main: Node
var break_idle := false
var break_missing := false
var break_spoken := false
## Spoken: every key said (or found missing): {key, line, file, found, where}
var spoken_log: Array = []
var _queue: Array = []          # [[at (local seconds), player, path]], each played when due and its player free
var _inside: AudioStreamPlayer  # the rider's own: the car's speakers
var _ride := {}                 # the train the local rider is aboard: {line, n, at (its last timed_at)}
## "ride|station|leg" -> {ride, station, leg, title, to, under, ts, dur, conf, player, prev: {n: rel}, last: event, at: [clock]}
var platforms: Dictionary = {}
var made := false
var stats := {"arrive": 0, "doors": 0, "closing": 0, "toasts": 0}
var _streams: Dictionary = {}
var _idle_in := 7.0
var hushed := false             # the game is quitting: nothing more is played (hush, item 781)


func _ready() -> void:
	name = "MetroVoice"
	for arg in OS.get_cmdline_user_args():
		if arg == "--metro-voice-break=idle":
			break_idle = true
		elif arg == "--metro-voice-break=missing":
			break_missing = true
		elif arg == "--metro-voice-break=spoken":
			break_spoken = true


func setup(m: Node) -> void:
	main = m


## A ride's voice: the line kind's "voice" over the defaults.
static func conf_of(line: Dictionary) -> Dictionary:
	var conf := DEFAULT.duplicate(true)
	var form = line.get("form", {})
	var v = form.get("voice", {}) if form is Dictionary else {}
	if v is Dictionary:
		var keep := {}
		for k: String in ["words", "screen", "spoken"]:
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
				var sp := AudioStreamPlayer3D.new()
				sp.name = "Spoken_%s_%s_%s" % [ride, s["name"], leg]
				sp.bus = p.bus
				sp.unit_size = p.unit_size
				sp.max_distance = p.max_distance
				sp.volume_db = float(conf["spoken"].get("gain_db", -4.0))
				add_child(sp)
				sp.global_position = p.global_position
				platforms["%s|%s|%s" % [ride, s["name"], leg]] = {"ride": ride, "station": str(s["name"]),
					"leg": leg, "title": str(s.get("title", s["name"])), "to": str(end.get("title", end["name"])),
					"under": under, "ts": ts, "dur": dur, "move": float(c["car"]["door_move"]), "conf": conf, "player": p, "spoken": sp, "prev": {}, "last": "", "at": -INF}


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
	return _rel_late(trains._late_of(pf["ride"], n), c, pf, n, t, period)


## _rel with train n's [lateness, held since] already read.
static func _rel_late(lh: Array, c: Dictionary, pf: Dictionary, n: int, t: float, period: float) -> float:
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
	if main == null or main.get("in_game") != true or hushed:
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
	_inside_step()
	_play_due()
	var lates := {}                  # (perf/overnight: each ride's trains' [lateness, held since] read once a frame, not once a platform)
	for key: String in platforms:
		var pf: Dictionary = platforms[key]
		var c: Dictionary = trains.circuits[pf["ride"]]
		var period := float(c["period"])
		if not pf.has("moments"):
			pf["moments"] = moments(pf)          # (its stop's moments: from the platform's own conf, which does not change)
		var m: Dictionary = pf["moments"]
		var prev: Dictionary = pf["prev"]
		if not lates.has(pf["ride"]):
			var l: Array = []
			for n in int(c["n"]):
				l.append(trains._late_of(pf["ride"], n))
			lates[pf["ride"]] = l
		var late: Array = lates[pf["ride"]]
		for n in int(c["n"]):
			var rel := _rel_late(late[n], c, pf, n, t, period)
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
	var spk := platform_key(pf, ev)
	if spk != "":
		_say(pf["spoken"], pf["ride"], spk, float(conf["spoken"]["after_s"]), "platform %s %s" % [pf["station"], pf["leg"]])
	Hooks.emit("metro_announce", {"line": pf["ride"], "station": pf["station"], "leg": pf["leg"], "what": ev})
	# The rider standing in this station's hall reads it on the screen too.
	if main.trains.here_station == pf["station"] and main.has_method("toast"):
		var w: String = str(conf["screen"][ev]).replace("{to}", str(pf["to"])).replace("{at}", str(pf["title"]))
		main.toast(w)
		stats["toasts"] += 1


# --- Spoken (item 323) ---

## The key a platform's moment says ("" for none).
static func platform_key(pf: Dictionary, ev: String) -> String:
	if ev == "arrive":
		return "arriving_%s_%s" % [pf["station"], pf["leg"]]
	if ev == "closing":
		return "stand_clear"
	return ""


## [the out leg's last station, the back leg's last station] (the farthest and the nearest).
static func ends_of(line: Dictionary) -> Array:
	var lo := {}
	var hi := {}
	for s: Dictionary in line["stations"]:
		if lo.is_empty() or float(s["dist"]) < float(lo["dist"]):
			lo = s
		if hi.is_empty() or float(s["dist"]) > float(hi["dist"]):
			hi = s
	return [str(hi.get("name", "")), str(lo.get("name", ""))]


static func _title(line: Dictionary, name: String) -> String:
	for s: Dictionary in line["stations"]:
		if str(s["name"]) == name:
			return str(s.get("title", name))
	return name


## The words a key says, from the line's `spoken` texts (tools/make_announcements.py works them out the same way).
static func key_words(conf: Dictionary, line: Dictionary, key: String) -> String:
	var sp: Dictionary = conf["spoken"]
	if key == "stand_clear" or key == "terminates":
		return str(sp[key])
	if key.begins_with("arriving_"):
		var bits := key.trim_prefix("arriving_").rsplit("_", true, 1)
		var ends := ends_of(line)
		var end: String = ends[0 if bits[1] == "out" else 1]
		if end == bits[0]:
			end = ends[1 if bits[1] == "out" else 0]
		return str(sp["arriving"]).replace("{to}", _title(line, end))
	for k: String in ["next", "this"]:
		if key.begins_with(k + "_"):
			return str(sp[k]).replace("{name}", _title(line, key.trim_prefix(k + "_")))
	return ""


## Every key a line has: what the script speaks and the check looks for.
static func keys_of(line: Dictionary, c: Dictionary) -> Array:
	var out: Array = ["stand_clear", "terminates"]
	for s: Dictionary in line["stations"]:
		out.append("next_%s" % s["name"])
		out.append("this_%s" % s["name"])
		for leg: String in ["out", "back"]:
			for seg: Dictionary in c["segs"]:
				if seg["kind"] == "dwell" and seg["station"] == s["name"] and seg["leg"] == leg:
					out.append("arriving_%s_%s" % [s["name"], leg])
					break
	return out


## The file a key plays: res://mods/base/<folder>/<line>/<key>.wav.
static func key_path(conf: Dictionary, line_name: String, key: String) -> String:
	var folder := str(conf["spoken"]["folder"])
	return (folder if folder.begins_with("res://") else "res://mods/base/".path_join(folder)).path_join(line_name).path_join(key + ".wav")


## The station a train next stops at after seg i, "" for none.
static func next_station(c: Dictionary, i: int) -> String:
	var segs: Array = c["segs"]
	for step in segs.size():
		var s: Dictionary = segs[(i + 1 + step) % segs.size()]
		if s["kind"] == "dwell" and s["station"] != "":
			return str(s["station"])
	return ""


## train_at with how far into its seg it is ("u"; a run's is added here), for cues_between.
static func timed_at(trains: Node, line_name: String, n: int, t: float) -> Dictionary:
	var at: Dictionary = trains.train_at(line_name, n, t)
	if not at.has("u"):
		var c: Dictionary = trains.circuits[line_name]
		var lh: Array = trains._late_of(line_name, n)
		var te := t if float(lh[1]) < 0.0 else minf(t, float(lh[1]))
		var tm := fposmod(te - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
		at["u"] = tm - float(c["segs"][int(at["seg"])]["t"])
	return at


## Seconds since the train left a station's stop, while on the seg straight after it; -1 otherwise.
static func _since_stop(c: Dictionary, look: Dictionary) -> float:
	var segs: Array = c["segs"]
	var i := int(look["seg"])
	var prev: Dictionary = segs[(i - 1 + segs.size()) % segs.size()]
	if prev["kind"] != "dwell" or str(prev["station"]) == "" or segs[i]["kind"] == "dwell":
		return -1.0
	return float(look.get("u", -1.0))


## Inside the car: what is said between two looks at one train (timed_at's), in order. The clock
## alone decides, so every rider of it on every machine hears the same. `bad`: the made fault.
static func cues_between(line: Dictionary, c: Dictionary, a: Dictionary, b: Dictionary, next_after: float, bad := false) -> Array:
	var out: Array = []
	if a.is_empty() or b.is_empty():
		return out
	var segs: Array = c["segs"]
	var sa := int(a["seg"])
	var sb := int(b["seg"])
	var seg_b: Dictionary = segs[sb]
	if seg_b["kind"] == "dwell" and str(seg_b["station"]) != "":
		var ua := float(a.get("u", 0.0)) if sa == sb else -1.0
		if ua < 0.5 and float(b.get("u", 0.0)) >= 0.5:
			var st := str(seg_b["station"])
			out.append("this_" + (next_station(c, sb) if bad else st))
			if st == str(ends_of(line)[0 if str(seg_b["leg"]) == "out" else 1]):
				out.append("terminates")
	var tb := _since_stop(c, b)
	var ta := _since_stop(c, a) if sa == sb else -1.0
	if tb >= next_after and ta < next_after:
		var nx := next_station(c, sb)
		if nx != "":
			out.append("next_" + nx)
	return out


func _inside_step() -> void:
	var me: Node = main.local_player() if main.has_method("local_player") else null
	var car := str(me.get("aboard")) if me != null and is_instance_valid(me) else ""
	var st: Dictionary = main.trains.car_state(car) if car != "" else {}
	if st.is_empty():
		_ride = {}
		return
	var line_name := str(st["line"])
	var n := int(st["n"])
	var at := timed_at(main.trains, line_name, n, main.trains.now())
	if _ride.get("line", "") == line_name and int(_ride.get("n", -1)) == n:
		var line: Dictionary = main.trains.lines._line(line_name)
		var conf := conf_of(line)
		var delay := 0.3
		for key: String in cues_between(line, main.trains.circuits[line_name], _ride["at"], at, float(conf["spoken"]["next_after_s"]), break_spoken):
			if _inside == null:
				_inside = AudioStreamPlayer.new()
				_inside.name = "SpokenInside"
				_inside.bus = "Effects"
				add_child(_inside)
			_inside.volume_db = float(conf["spoken"].get("gain_db", -4.0))
			_say(_inside, line_name, key, delay, "inside")
			delay += 0.2
			if main.has_method("toast"):
				main.toast(key_words(conf, line, key))
	_ride = {"line": line_name, "n": n, "at": at}


func _say(p: Node, line_name: String, key: String, delay: float, where: String) -> void:
	var path := key_path(conf_of(main.trains.lines._line(line_name)), line_name, key)
	var found := ResourceLoader.exists(path)
	spoken_log.append({"key": key, "line": line_name, "file": path, "found": found, "where": where})
	Hooks.emit("metro_spoken", {"line": line_name, "key": key, "found": found, "where": where})
	if found:
		_queue.append([Time.get_ticks_msec() / 1000.0 + delay, p, path])


## The game is quitting (main.quit_quietly, item 781): nothing more is said or chimed. The spoken
## queue runs on wall time, so a voice due after the quit began would otherwise start in the last
## frames and be cut off by the program ending, its playback reported as a leak. Returns
## {"queued": n, "playing": n}, what it stopped.
func hush() -> Dictionary:
	var out := {"queued": _queue.size(), "playing": 0}
	_queue.clear()
	hushed = true
	for key: String in platforms:
		var p = platforms[key].get("player")
		if p is AudioStreamPlayer3D and is_instance_valid(p) and p.playing:
			out["playing"] += 1
			p.stop()
	if _inside != null and is_instance_valid(_inside) and _inside.playing:
		out["playing"] += 1
		_inside.stop()
	return out


func _play_due() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	var i := 0
	while i < _queue.size():
		var q: Array = _queue[i]
		var p: Node = q[1]
		if not is_instance_valid(p):
			_queue.remove_at(i)
		elif float(q[0]) <= now and not p.playing:
			p.stream = _stream(str(q[2]))
			if p.stream != null:
				p.play()
			_queue.remove_at(i)
		else:
			i += 1
