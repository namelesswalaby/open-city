extends Node
## Planes overhead (item 300): small planes low over the fields and towns now and then, airliners
## high over the city from the airport. Which, how often and how high are data
## (mods/base/traffic/air.json, "base:air"); each is flown by core/pilot.gd, which sees what is
## ahead. The host flies them and shares where they are twice a second; a guest draws them there
## and carries them on between (they fly straight and level, near enough).
##
## None is begun while the player flies, is indoors or in a cutscene, or stands in a no-fly
## square; and the timer to the next is held, not run down, all that while (lesson 7 of the study,
## core/pilot.gd): so leaving a door never throws a plane at the street. The timer is saved with
## the world (core/main.gd _keep_world, "flybys").

const Pilot := preload("res://core/pilot.gd")
const Figure := preload("res://core/figure.gd")
const Weather := preload("res://core/weather.gd")

const SHARE := "flybys"
const SHARE_EVERY := 0.5
const AFTER_DOOR := 8.0          # seconds at least before a flyby, once the player is out in the open again

var main: Node
var conf: Dictionary = {}
var due := 40.0                  # seconds to the next flyby, run down only while one may begin
var flying: Array = []           # [{id, kind, kind_def, pilot, color, node, sound, fail_at, failed, age}]
var rng := RandomNumberGenerator.new()
var visuals := true              # false in tools/flybys.gd: the pilots alone
var wind_override := -1.0        # tools: the wind's strength (0..1) instead of the weather's
var break_mode := ""             # passed to each pilot (tools/flybys.gd); "timer": not held indoors, "spawn": no spawn checks, a fixed low start
var hold_test := ""              # tools/flybys.gd: held as if for this reason
var cost_usec := 0               # its own time in _physics_process, added up (tools/flybys.gd: frames no worse)
var cost_frames := 0
var stats := {"spawned": 0, "refused": 0, "held_s": 0.0, "failed": 0}
var _next_id := 1
var _share_t := 0.0
var _was_held := false
var keep_secs := 0.5             # how long the weather's wind and the hold are kept before they are asked for again (tools/flybys.gd: 0 = every step)
var weather_asks := 0            # how many times they were asked for (tools/flybys.gd: at most three a second)
var _ask_t := 0.0
var _wind_kept := Vector3.ZERO
var _why_kept := ""
var _hold_seen := ""
var _seen: Dictionary = {}       # a guest's: id -> {node, at, h, v, wind, t}


func setup(m: Node) -> void:
	main = m
	conf = Mods.data_by_id("traffic").get("base:air", {})
	due = float(conf.get("first_secs", 40.0))
	if main.has_method("plays_only") and not main.plays_only():
		due = 1.0e9              # (a test or a tool: no plane comes over unless it asks for one, so no other check hears an engine it did not expect)
	rng.randomize()
	if not Net.shared_changed.is_connected(_on_shared):
		Net.shared_changed.connect(_on_shared)


func is_on() -> bool:
	return bool(conf.get("on", true)) and not conf.get("kinds", {}).is_empty()


## The wind aloft, from the weather's wind and the data's direction (veering through the day).
func wind_now() -> Vector3:
	var strength := wind_override
	if strength < 0.0:
		strength = clampf(float(Weather.now().get("wind", 0.0)), 0.0, 1.0)
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var from := deg_to_rad(float(conf.get("wind_from_deg", 250.0)) + float(conf.get("wind_veer_deg", 0.0)) * sin(hour / 24.0 * TAU))
	# (from the north is from -z: the wind blows towards +z)
	return Vector3(-sin(from), 0.0, cos(from)) * -1.0 * float(conf.get("wind_mps", 12.0)) * strength


## Why no flyby may begin now ("" when one may): the player flies, is indoors or in a cutscene.
func held_why() -> String:
	if hold_test != "":
		return hold_test
	var p: Node3D = main.local_player() if main.has_method("local_player") else null
	if p == null:
		return "no player"
	var v = p.get("vehicle")
	if v != null and is_instance_valid(v) and not (v.get("fly") as Dictionary).is_empty():
		return "flying"
	var cine = p.get("_cine")
	if cine != null and is_instance_valid(cine) and bool(cine.get("on")):
		return "cutscene"
	if Weather.open_at(p.global_position + Vector3.UP * 1.0) < 0.5:
		return "indoors"
	if main.city != null and Pilot.zone_top(main.city, p.global_position.x, p.global_position.z) > -INF:
		return "no-fly"
	return ""


func _physics_process(delta: float) -> void:
	if main == null or main.city == null or not is_on():
		return
	if not multiplayer.is_server():
		_guest_step(delta)
		return
	var began := Time.get_ticks_usec()
	_ask_t -= delta
	if _ask_t <= 0.0 or hold_test != _hold_seen:
		_hold_seen = hold_test
		_ask_t = keep_secs
		weather_asks += 1
		_wind_kept = wind_now()
		_why_kept = held_why()
	var wind := _wind_kept
	for f in flying.duplicate():
		_fly_one(f, delta, wind)
	var why := _why_kept
	if break_mode == "timer":
		why = ""                 # (made fault: the timer runs down indoors, as the old game's did)
	if why != "":
		stats["held_s"] = float(stats["held_s"]) + delta
		_was_held = true
	else:
		if _was_held:
			due = maxf(due, AFTER_DOOR)
			_was_held = false
		due -= delta
		if due <= 0.0:
			_begin_next()
	_share_t -= delta
	if _share_t <= 0.0:
		_share_t = SHARE_EVERY
		_share()
	cost_usec += Time.get_ticks_usec() - began
	cost_frames += 1


func _begin_next() -> void:
	var kinds: Dictionary = conf.get("kinds", {})
	var name := _pick_kind(kinds)
	var k: Dictionary = kinds.get(name, {})
	var every: Array = k.get("every", [90, 180])
	due = rng.randf_range(float(every[0]), float(every[1]))
	if flying.size() >= int(conf.get("most_at_once", 2)):
		return
	var p: Node3D = main.local_player()
	var f := spawn_near(p.global_position, name)
	if f.is_empty():
		due = minf(due, 10.0)    # (no clear path this time: try again soon)


func _pick_kind(kinds: Dictionary) -> String:
	var total := 0.0
	for n in kinds:
		total += float(kinds[n].get("weight", 1.0))
	var r := rng.randf() * total
	for n in kinds:
		r -= float(kinds[n].get("weight", 1.0))
		if r <= 0.0:
			return n
	return kinds.keys()[0]


## Begins a flyby of a kind on a path the player at `near` can see: passing within pass_within of
## them, beginning spawn_seen metres off. {} when no clear start was found (lesson 6).
func spawn_near(near: Vector3, name: String, force_fail: int = -1) -> Dictionary:
	var city: Node = main.city
	var k: Dictionary = conf.get("kinds", {}).get(name, {})
	if k.is_empty():
		return {}
	Pilot.top_map(city, conf)
	var seen: Array = conf.get("spawn_seen", [500, 1300])
	var airport = _airport() if bool(k.get("from_airport", false)) else null
	for attempt in 10:
		var bearing := rng.randf() * TAU
		var off := rng.randf_range(-1.0, 1.0) * float(conf.get("pass_within", 400.0))
		if airport != null:
			bearing = Pilot.bearing_of(near - airport) + rng.randf_range(-0.25, 0.25)
		var line := near + Pilot.right(bearing) * off
		var start := line - Pilot.fwd(bearing) * rng.randf_range(float(seen[0]), float(seen[1]))
		var pilot = Pilot.new()
		pilot.break_mode = break_mode
		pilot.city = city
		pilot.span = float(k.get("wingspan", 10.0))
		var reach := float(k.get("speed", 50.0)) * float(k.get("look_secs", 8.0))
		var under: float = pilot.strip_top(start, Pilot.fwd(bearing), reach)
		start.y = maxf(under + float(k.get("clearance", 60.0)), city.height(start.x, start.z) + float(k.get("cruise", 150.0)))
		if break_mode == "spawn":
			start.y = city.height(start.x, start.z) + 20.0      # (made fault: a fixed low start, unchecked)
		var why := "" if break_mode == "spawn" else spawn_fault(start, pilot.span, float(k.get("clearance", 60.0)))
		if why != "":
			stats["refused"] = int(stats["refused"]) + 1
			continue
		if break_mode != "climbline" and climb_fault(start, Pilot.fwd(bearing), float(k.get("climb", 0.12)), float(k.get("clearance", 60.0)), float(seen[1]) + float(conf.get("pass_within", 400.0)) + 1200.0) != "":
			stats["refused"] = int(stats["refused"]) + 1
			continue
		pilot.setup(city, k, start, bearing, conf)
		pilot.line_at = line
		pilot.wind = wind_now()
		var f := {"id": _next_id, "kind": name, "pilot": pilot, "color": rng.randi_range(0, 99), "age": 0.0,
			"fail_at": -1.0, "failed": false, "tried_fail": false, "node": null, "sound": null}
		_next_id += 1
		var chance := float(conf.get("crash_chance", 0.02)) if bool(k.get("engine_can_fail", false)) else 0.0
		if force_fail == 1 or (force_fail == -1 and rng.randf() < chance):
			f["fail_at"] = rng.randf_range(8.0, 20.0)
		flying.append(f)
		stats["spawned"] = int(stats["spawned"]) + 1
		if visuals:
			_dress(f)
		return f
	return {}


## Lesson 6: "" when a plane may begin here, else why not: in a tunnel, under water, inside
## something (its wings swept at its clearance), over the ceiling, or in a no-fly square.
func spawn_fault(at: Vector3, span: float, clearance: float) -> String:
	var city: Node = main.city
	if at.y > float(conf.get("ceiling", 900.0)):
		return "ceiling"
	if not (city.under_at(at) as Dictionary).is_empty():
		return "tunnel"
	if city.water_over(at) > at.y:
		return "water"
	var probe = Pilot.new()
	probe.city = city
	probe.span = span
	if break_mode != "spawn":
		for a in 4:
			if probe.strip_top(at - Pilot.fwd(a * PI / 2.0) * span, Pilot.fwd(a * PI / 2.0), span * 2.0) > at.y - clearance * 0.5:
				return "inside"
	if Pilot.zone_top(city, at.x, at.z) > at.y - clearance * 0.5:
		return "no-fly"
	return ""


## Item 804: "" when a plane starting at `at` can climb over the land along its line (the rise it
## needs stays under 0.6 of its climb rate over every distance), else "too steep". Land only.
func climb_fault(at: Vector3, dir: Vector3, climb: float, clearance: float, length: float) -> String:
	var city: Node = main.city
	var d := 50.0
	while d <= length:
		var q := at + dir * d
		if (city.height(q.x, q.z) + clearance - at.y) / d > climb * 0.6:
			return "too steep"
		d += 50.0
	return ""


## The middle of the airport's runway squares, or null on a map without one.
func _airport():
	var sum := Vector3.ZERO
	var n := 0
	var cs: float = main.city.cell_size
	for k: Vector2i in main.city.cells:
		if str(main.city.cells[k].get("block_id", "")).contains("runway"):
			sum += Vector3(k.x * cs, 0.0, k.y * cs)
			n += 1
	return sum / n if n > 0 else null


func _fly_one(f: Dictionary, delta: float, wind: Vector3) -> void:
	advance(f, delta, wind)
	var p = f["pilot"]
	if f["node"] != null:
		_place(f)
	var gone := float(conf.get("gone", 2600.0))
	var far := true
	if main.players != null:
		for pl in main.players.get_children():
			if pl is Node3D and Vector2(pl.global_position.x - p.pos.x, pl.global_position.z - p.pos.z).length() < gone:
				far = false
	if far or (p.stopped and float(f["age"]) > 90.0):
		remove(f)


## One step of a flyby's flight, seen or not: its pilot, the wind, and an engine chosen to fail.
func advance(f: Dictionary, delta: float, wind: Vector3) -> void:
	var p = f["pilot"]
	p.wind = wind
	p.step(delta)
	f["age"] = float(f["age"]) + delta
	if float(f["fail_at"]) > 0.0 and not f["tried_fail"] and float(f["age"]) >= float(f["fail_at"]):
		if p.fail_engine(conf.get("land_on", ["base:field", "base:farm", "base:moor", "base:sports_ground", "base:airfield"])):
			f["tried_fail"] = true
			f["failed"] = true
			stats["failed"] = int(stats["failed"]) + 1
		elif float(f["age"]) < 150.0:
			f["fail_at"] = float(f["age"]) + 4.0     # (no field it could glide to cleanly yet: it fails a little later, over one)
		else:
			f["tried_fail"] = true


func remove(f: Dictionary) -> void:
	if f["node"] != null and is_instance_valid(f["node"]):
		f["node"].queue_free()
	flying.erase(f)


func clear() -> void:
	for f in flying.duplicate():
		remove(f)


# --- how it looks and sounds ---

func _dress(f: Dictionary) -> void:
	var k: Dictionary = conf.get("kinds", {}).get(f["kind"], {})
	var node := Node3D.new()
	node.name = "Flyby%d" % f["id"]
	var colors: Array = k.get("colors", ["#e6e2d6"])
	var fig = Figure.new()
	if fig.build(str(k.get("figure", "base:plane")), {"paint": Color.from_string(str(colors[int(f["color"]) % colors.size()]), Color.WHITE)}):
		node.add_child(fig)
	else:
		fig.free()
	var snd := AudioStreamPlayer3D.new()
	var path := Mods.dir_of("base").path_join(str(k.get("sound", "sounds/aero_engine.wav")))
	if ResourceLoader.exists(path):
		var s = load(path)
		if s is AudioStreamWAV:
			s = s.duplicate()
			if s.loop_mode == AudioStreamWAV.LOOP_DISABLED:
				s.loop_mode = AudioStreamWAV.LOOP_FORWARD
				s.loop_begin = 0
				s.loop_end = int(round(s.get_length() * s.mix_rate))
		snd.stream = s
		snd.volume_db = float(k.get("sound_db", 6.0))
		snd.max_distance = float(k.get("sound_reach", 300.0))
		snd.unit_size = float(k.get("sound_reach", 300.0)) * 0.08
		snd.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
		snd.bus = "Engines"  # (a plane overhead is an engine: the menu's "Engines"; never Master, tools/options.gd)
		snd.autoplay = true
		node.add_child(snd)
	f["node"] = node
	f["sound"] = snd
	add_child(node)


func _place(f: Dictionary) -> void:
	var p = f["pilot"]
	var node: Node3D = f["node"]
	node.global_transform = Transform3D(Basis(Vector3.UP, p.heading) * Basis(Vector3.BACK, p.bank) * Basis(Vector3.RIGHT, clampf(p.vy / maxf(p.speed, 1.0), -0.3, 0.3)), p.pos)
	var snd: AudioStreamPlayer3D = f["sound"]
	if snd != null and f["failed"] and not p.landed:
		# The failing engine coughs as it glides in, so it is heard coming.
		var t := float(f["age"])
		var cough := 0.5 + 0.5 * sin(t * 7.0) * sin(t * 2.3)
		snd.pitch_scale = 0.6 + 0.3 * cough
		snd.volume_db = float(conf.get("kinds", {}).get(f["kind"], {}).get("sound_db", 6.0)) - 14.0 * (1.0 - cough)
	elif snd != null and p.landed and snd.playing:
		snd.stop()
		_down_sound(p.pos)


func _down_sound(at: Vector3) -> void:
	var path := Mods.dir_of("base").path_join(str(conf.get("down_sound", "sounds/crash_2.wav")))
	if not ResourceLoader.exists(path):
		return
	var s := AudioStreamPlayer3D.new()
	s.stream = load(path)
	s.max_distance = 400.0
	s.unit_size = 20.0
	s.bus = "Crashes"  # (the plane coming down: the menu's "Crashes")
	add_child(s)
	s.global_position = at
	s.play()
	s.finished.connect(s.queue_free)


# --- what a guest sees ---

func _share() -> void:
	var out := {}
	for f in flying:
		var p = f["pilot"]
		out[f["id"]] = [f["kind"], int(f["color"]), p.pos, p.heading, p.bank, p.vy, p.speed if not p.stopped else 0.0, p.wind]
	if out.is_empty() and (Net.shared.get(SHARE, {}) as Dictionary).is_empty():
		return
	Net.share(SHARE, out)


func _on_shared(key: String, value) -> void:
	if key != SHARE or multiplayer.is_server() or not (value is Dictionary):
		return
	for id in _seen.keys():
		if not value.has(id):
			if is_instance_valid(_seen[id]["node"]):
				_seen[id]["node"].queue_free()
			_seen.erase(id)
	for id in value:
		var r: Array = value[id]
		if not _seen.has(id):
			var f := {"id": id, "kind": r[0], "color": r[1], "failed": false}
			_dress(f)
			_seen[id] = {"node": f["node"]}
		var s: Dictionary = _seen[id]
		s["at"] = r[2]
		s["h"] = r[3]
		s["bank"] = r[4]
		s["vy"] = r[5]
		s["speed"] = r[6]
		s["wind"] = r[7]


func _guest_step(delta: float) -> void:
	for id in _seen:
		var s: Dictionary = _seen[id]
		if not s.has("at") or not is_instance_valid(s["node"]):
			continue
		s["at"] = (s["at"] as Vector3) + Pilot.fwd(float(s["h"])) * float(s["speed"]) * delta + (s["wind"] as Vector3) * delta + Vector3.UP * float(s["vy"]) * delta
		(s["node"] as Node3D).global_transform = Transform3D(Basis(Vector3.UP, float(s["h"])) * Basis(Vector3.BACK, float(s["bank"])), s["at"])


# --- kept with the world ---

func kept() -> Dictionary:
	return {"due": snappedf(due, 0.01)}


func keep_from(d) -> void:
	if d is Dictionary and d.has("due"):
		due = maxf(float(d["due"]), AFTER_DOOR)
