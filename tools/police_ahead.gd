extends Node
## Development tool: the police never turn up in front of a fast player (walaby,
## 2026-12-06, playing v0.154: "The police paddywagon will spawn directly in front of the
## player while driving at high speed when wanted.").
##     -- --host --policeahead            (needs no window; under two minutes)
##     -- --host --policeahead-old        the old choice (response.json's ahead.seconds 0): must FAIL
## A wanted player is carried down the longest straight road on the map at 0 (standing, to
## time the police against), 10, 25 and 45 m/s. Each unit that turns up is noted (where, and
## where the player was and how they moved) and taken away again, so the next comes at the
## next turn of the police's clock and each speed gives a score of arrivals, not three.
## Judged with this tool's own reckoning of the band in response.json's "ahead": none
## inside it at any speed; the police still come, the first as soon as they do for someone
## standing still. Ends with POLICE_AHEAD: PASS or FAIL.

const SPEEDS := [0.0, 10.0, 25.0, 45.0]
const RUN := 10.0          # seconds of driving at each speed
const SETTLE := 1.0        # seconds after the start (or a jump back to it) when arrivals are not judged: the host has not seen the speed yet
const FIRST_WITHIN := 1.5  # seconds: the first unit at speed may come this much later than for someone standing still

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var line: Array = []       # [start, end] of the long straight road, on the ground
var _speed := 0.0
var _dir := Vector3.ZERO
var _at := Vector3.ZERO
var _driving := false
var _since_jump := 0.0
var _seen := 0
var _notes: Array = []     # each arrival: {at, player, speed, dir, settled, when}


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(2.0)
	var band: Dictionary = (cops.response.get("ahead", {}) as Dictionary).duplicate()
	_say(float(band.get("seconds", 0.0)) > 0.0 and float(band.get("from_speed", 0.0)) > 8.5, "response.json has the band ahead, and someone sprinting on foot (8.5 m/s) is slower than where it starts: %s" % [band])
	if OS.get_cmdline_user_args().has("--policeahead-old"):
		cops.response["ahead"] = {"seconds": 0.0}
		print("POLICE_AHEAD the old choice: the band is not used")
	# On foot nothing changes: a place straight ahead of someone at a sprint is not "ahead".
	var foot: float = cops.ahead_of(Vector3(0, 0, -60), Vector3.ZERO, Vector3(0, 0, -8.5))
	_say(foot == 0.0, "on foot, at a sprint, nothing changes: a place 60 m straight ahead counts %.1f (0 is behind or beside)" % foot)

	line = _long_road()
	var length: float = line[0].distance_to(line[1]) if line.size() == 2 else 0.0
	_say(length >= 300.0, "the longest straight road found runs %.0f m (%s to %s)" % [length, line[0] if line.size() == 2 else "-", line[1] if line.size() == 2 else "-"])
	if length < 100.0:
		print("POLICE_AHEAD: FAIL (no long road)")
		get_tree().quit()
		return

	var first_standing := INF
	for speed in SPEEDS:
		var r := await _drive(speed, band)
		if speed == 0.0:
			first_standing = float(r["first"])
			_say(r["count"] >= 3, "standing still on the road: %d units came, the first after %.1f s (the time the others are held to)" % [r["count"], r["first"]])
			continue
		_say(int(r["inside"]) == 0, "at %.0f m/s: %d of %d arrivals inside the band ahead (%.0f m long, where the player would be within %.0f s)%s" % [speed, r["inside"], r["judged"], speed * float(band.get("seconds", 0.0)), float(band.get("seconds", 0.0)), r["worst"]])
		_say(int(r["count"]) >= 5 and float(r["first"]) <= first_standing + FIRST_WITHIN, "at %.0f m/s the police still came: %d units in %.0f s, the first after %.1f s (standing still: %.1f s); %d of those judged came from in front of the player but outside the band, %d from behind or beside" % [speed, r["count"], RUN, r["first"], first_standing, r["front"], int(r["judged"]) - int(r["front"]) - int(r["inside"])])
	print("POLICE_AHEAD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Carries the player down the road at `speed`, wanted at level three, for RUN seconds.
func _drive(speed: float, band: Dictionary) -> Dictionary:
	_clear_units()
	cops.heat.erase(1)
	cops._last_unit.clear()
	_speed = speed
	_dir = (line[1] - line[0]).normalized()
	_dir.y = 0.0
	_dir = _dir.normalized()
	_at = line[0]
	_place()
	await _wait(1.0)                 # (the blocks round the start)
	_notes = []
	_seen = cops.stats["arrivals"].size()
	_since_jump = 0.0
	_driving = true
	var began := _now()
	var first := INF
	while _now() - began < RUN:
		cops.heat[1] = 6.5
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		await get_tree().physics_frame
		if first == INF and not _notes.is_empty():
			first = float(_notes[0]["when"]) - began
	_driving = false
	_clear_units()
	cops.heat.erase(1)
	var r := {"count": _notes.size(), "first": first, "judged": 0, "inside": 0, "front": 0, "worst": ""}
	var worst := INF
	for n in _notes:
		if not n["settled"]:
			continue
		r["judged"] += 1
		var off: Vector3 = n["at"] - n["player"]
		var along: float = Vector2(off.x, off.z).dot(Vector2(_dir.x, _dir.z))
		var side: float = absf(Vector2(off.x, off.z).cross(Vector2(_dir.x, _dir.z)))
		if along > 0.0 and along <= speed * float(band.get("seconds", 0.0)) and side <= float(band.get("half_width", 0.0)) + along * float(band.get("spread", 0.0)):
			r["inside"] += 1
			if along < worst:
				worst = along
				r["worst"] = "; the nearest %.0f m ahead and %.0f m to the side, %.1f s away at that speed" % [along, side, along / maxf(speed, 0.1)]
		elif along > 0.0:
			r["front"] += 1
	print("POLICE_AHEAD at %.0f m/s, every arrival (metres along the way the player went, metres to the side): %s" % [speed, ", ".join(_notes.map(func(n):
		var o: Vector3 = n["at"] - n["player"]
		return "%s(%.0f, %.0f)" % ["" if n["settled"] else "unjudged ", Vector2(o.x, o.z).dot(Vector2(_dir.x, _dir.z)), Vector2(o.x, o.z).cross(Vector2(_dir.x, _dir.z))]))])
	return r


func _physics_process(delta: float) -> void:
	if main == null or me == null:
		return
	if _driving:
		_at += _dir * _speed * delta
		_since_jump += delta
		if _at.distance_to(line[0]) > line[0].distance_to(line[1]):
			_at = line[0]            # (the end of the road: back to its start; the host sees a jump, not a speed)
			_since_jump = 0.0
		_place()
	# Each unit that turns up is noted and taken away, so the next comes at the next turn of the clock.
	var came: Array = cops.stats["arrivals"]
	while _seen < came.size():
		_notes.append({"at": came[_seen], "player": me.global_position, "settled": _since_jump >= SETTLE, "when": _now()})
		_seen += 1
		_clear_units()
		cops._last_unit.clear()


func _place() -> void:
	me.global_position = main.ground(Vector3(_at.x, 0.0, _at.z)) + Vector3.UP
	me.velocity = Vector3.ZERO


func _clear_units() -> void:
	for u in cops.units:
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
	cops.units.clear()


## The longest run of road stretches end to end in one straight line: [start, end].
func _long_road() -> Array:
	var city: Node = main.city
	var next: Dictionary = {}
	for seg in city.road_segments():
		for k in [[seg[0], seg[1]], [seg[1], seg[0]]]:
			if not next.has(k[0]):
				next[k[0]] = []
			next[k[0]].append(k[1])
	var best: Array = []
	var best_len := 0.0
	for a in next:
		for b in next[a]:
			var d: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
			# Only from the start of a line: no stretch behind `a` going the same way.
			var behind := false
			for c in next[a]:
				if (city.corner_flat(a) - city.corner_flat(c)).normalized().dot(d) > 0.999:
					behind = true
			if behind:
				continue
			var end = b
			var steps := 0
			while steps < 200:
				steps += 1
				var on = null
				for c in next.get(end, []):
					if (city.corner_flat(c) - city.corner_flat(end)).normalized().dot(d) > 0.999:
						on = c
				if on == null:
					break
				end = on
			var length: float = city.corner_flat(a).distance_to(city.corner_flat(end))
			if length > best_len:
				best_len = length
				best = [city.corner_pos(a), city.corner_pos(end)]
	return best


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _say(ok: bool, what: String) -> void:
	print("POLICE_AHEAD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
