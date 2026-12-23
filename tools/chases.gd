extends Node
## Check: the police chase other people too (item 303, part 2; mods/base/scripts/chases.gd).
##   godot --headless --path . -- --host --chases=car       a traffic car: the data's timer starts a chase of it,
##                                                          the police car comes in behind, siren going, follows it
##                                                          down the runway, and at the end stops it and arrests
##                                                          (an officer out beside it); a second gets away
##   godot --headless --path . -- --host --chases=runner    a person on foot: they run, the car comes after them,
##                                                          and at the end they are taken down and held
## Made fault: --chases-break=still (the police car never moves: "follows" must FAIL).
## Prints one CHASES line per verdict and ends with CHASES <PART>: PASS or FAIL.

const ROAD_Z := -400.0      # the airport's runway (tools/alive.gd)
const RUNWAY_WEST := 1262.0

var main: Node
var me: Node3D
var part := ""
var failed := 0
var chases: Node


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--chases="):
			part = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	chases = Hooks.get_node_or_null("base_chases")
	if chases == null:
		_say(false, "the chases script is loaded (base_chases)")
	else:
		chases.conf["first_after"] = 9999.0       # nothing starts by itself until a part says so
		chases._next = 9999.0
		me.position = main.ground(Vector3(RUNWAY_WEST, 1.0, ROAD_Z - 14.0))
		await _wait(2.5)                          # the airport is built round the player
		match part:
			"car":
				await _car()
			"runner":
				await _runner()
			_:
				_say(false, "a part this tool knows (car, runner), not '%s'" % part)
	print("CHASES %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("CHASES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _drive_on(v: Node, seconds: float, speed: float) -> void:
	var t := 0.0
	while t < seconds and is_instance_valid(v):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var ahead := Vector3(v.global_position.x + 40.0, v.global_position.y, ROAD_Z)      # keep along the runway, eastward
		var local: Vector3 = v.global_transform.affine_inverse() * ahead
		v.in_steer = clampf(atan2(local.x, local.z) * 1.6, -1.0, 1.0)
		v.in_throttle = 1.0 if v.linear_velocity.length() < speed else 0.0
		v.in_brake = 0.0


func _car() -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var at: Vector3 = main.ground(Vector3(RUNWAY_WEST + 80.0, 0.6, ROAD_Z))
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), at), "transient": true})
	await _wait(0.6)
	if v == null or amb == null:
		_say(false, "a traffic car was put on (%s) and the traffic script is there (%s)" % [v != null, amb != null])
		return
	v.autopilot = true
	var c: Dictionary = {"node": v, "a": Vector2i(0, 0), "b": Vector2i(1, 0), "next": Vector2i(2, 0), "from": v.global_position, "born": Time.get_ticks_msec(),
			"wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	c.merge(amb._new_driver(v), true)
	amb.cars.append(c)
	var pace := float(c["speed"])
	# (1) the data's timer: every, near and runner_share decide; with every 0.5 s it starts at once.
	chases.conf["every"] = [0.5, 0.5]
	chases.conf["near"] = [0.0, 300.0]
	chases.conf["runner_share"] = 0.0
	chases._next = 0.3
	var t := 0.0
	while t < 3.0 and chases.chases.is_empty():
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	chases._next = 9999.0
	if chases.chases.is_empty():
		_say(false, "the data's timer starts a chase of a traffic car near the player (stats %s)" % [chases.stats])
		return
	var ch: Dictionary = chases.chases[0]
	var car: Node3D = ch["car"]
	var gap0: float = car.global_position.distance_to(v.global_position)
	_say(ch["quarry"] == v and car.siren and gap0 < float(chases.conf["behind"]) + 6.0,
		"the data's timer starts a chase of the traffic car: a police car %.1f m behind it, siren %s" % [gap0, car.siren])
	amb._settle()              # (item 374: the drivers think on a thread; the entry is theirs until then)
	_say(bool(c.get("flee", false)) and float(c["speed"]) > pace * 1.3,
		"the quarry flees: it runs the lights and drives at %.2f of its pace" % [float(c["speed"]) / maxf(pace, 0.01)])
	amb.cars.erase(c)          # (from here the test drives it, straight down the runway)
	var car_from: Vector3 = car.global_position
	await _drive_on(v, 9.0, 13.0)
	var moved: float = car.global_position.distance_to(car_from)
	var gap: float = car.global_position.distance_to(v.global_position)
	_say(moved > 40.0 and gap < 40.0, "the police car follows it (moved %.1f m, %.1f m behind it now)" % [moved, gap])
	# (2) the end: an arrest. The quarry pulls over, an officer gets out beside it.
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"])
	t = 0.0
	while t < 12.0 and ch["state"] != "done":
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var o = ch.get("officer")
	_say(ch["how"] == "arrest" and is_instance_valid(o) and (o as Node3D).global_position.distance_to(v.global_position) < 8.0 and v.linear_velocity.length() < 1.5,
		"at its end it is pulled over and arrested: %s, an officer beside it %s (%.1f m off), it stands (%.1f m/s), in %.1f s" % [ch["how"], is_instance_valid(o), (o as Node3D).global_position.distance_to(v.global_position) if is_instance_valid(o) else -1.0, v.linear_velocity.length(), t])
	# (3) another gets away: the police car gives up, its siren off.
	var v2: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(RUNWAY_WEST + 200.0, 0.6, ROAD_Z))), "transient": true})
	await _wait(0.6)
	v2.autopilot = true
	var began: bool = chases.start_on(v2, "car")
	var ch2: Dictionary = chases.chases[-1] if began else {}
	chases.conf["arrest_share"] = 0.0
	if began:
		ch2["lasts"] = 0.5
		await _wait(4.5)
	_say(began and ch2["how"] == "escape" and not (ch2["car"] as Node).siren and int(chases.stats["escapes"]) >= 1,
		"another gets away: the police car stops, its siren off (%s)" % [ch2.get("how", "not begun")])


func _runner() -> void:
	var at: Vector3 = main.ground(Vector3(RUNWAY_WEST + 70.0, 1.0, ROAD_Z))
	var n: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), at), "path": [at], "transient": true, "armed": false})
	await _wait(1.0)
	if n == null:
		_say(false, "a person was put on")
		return
	var began: bool = chases.start_on(n, "runner")
	if not began:
		_say(false, "a chase of a person on foot begins (stats %s)" % [chases.stats])
		return
	var ch: Dictionary = chases.chases[-1]
	var car: Node3D = ch["car"]
	_say(car.siren and n.scared > 0.0, "a police car comes after somebody on foot, siren %s; they run (%.1f s)" % [car.siren, n.scared])
	var n_from: Vector3 = n.global_position
	var car_from: Vector3 = car.global_position
	await _wait(6.0)
	var ran: float = n.global_position.distance_to(n_from)
	var moved: float = car.global_position.distance_to(car_from)
	_say(ran > 8.0 and moved > 8.0, "they run and the police car follows (they ran %.1f m, it moved %.1f m, %.1f m apart)" % [ran, moved, car.global_position.distance_to(n.global_position)])
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"])
	var t := 0.0
	while t < 20.0 and ch["state"] != "done":
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_say(ch["how"] == "arrest" and is_instance_valid(ch.get("officer")) and is_instance_valid(n) and n.knocked > 0.0,
		"at its end they are caught and held down, an officer beside them (%s in %.1f s)" % [ch["how"], t])
