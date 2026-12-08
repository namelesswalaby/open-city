extends Node
## Test: a bike's wheelie key, and its lean easing in and out (item 227; a playtester: "pressing
## control or shift on the bike should make you do a wheelie", "the tilting on the bike should be
## a little bit more gradual").
##     host:  -- --host --wheelie --port=N            (needs no window)
##     guest: -- --join=127.0.0.1 --wheelie=guest --port=N   (within 40 s of the host)
## On the airport's runway, by the player's own controls (auto_drive, the path the wheelie key and
## the stick take: core/player.gd), on the motorcycle and the dirt bike:
##   none     full throttle, no key: the front stays down
##   pop      the key and full throttle for 0.5 s lift the front well up; the key let go, full
##            throttle alone holds it up (1.5 s on), without going over
##   ease     then the throttle eased to a tenth: down on both wheels within 1.2 s, upright
##   brake    a new wheelie, then S (the throttle back): down within 1.2 s
##   over     the key and full throttle held for 5 s: it goes over backwards (`looped`)
##   lean     the motorcycle at 12 m/s, the wheel put hard over at once: the lean grows gradually
##            (under half its final lean 0.15 s in) and gets there (85 percent within 0.9 s)
## Then the guest does a wheelie on its own motorcycle: its own copy (predicted) lifts, and the
## host's copy of the guest's bike lifts too, from the guest's key sent as its control.
## Ends WHEELIE: PASS or FAIL. --wheelie-break=key takes the wheelie out of the bikes (as before
## item 227), --wheelie-break=lean the easing (lean_time 0): each must turn it red.

const ROAD_Z := -400.0      # the airport's runway (see tools/handbrake.gd)
const RUNWAY_WEST := 1262.0
const BIKES := ["base:motorcycle", "base:dirtbike"]
const GUEST_X := 900.0      # the guest's bike starts this far east of the runway's west end, out of the host's way

var main: Node
var fails := 0
var verdicts := 0
var _break: Array = []         # the faults asked for (key, lean: any number together)
var _guest_said: Array = []       # [ok, what] from the guest
var _host_saw := 0.0              # the most the host's copy of the guest's bike lifted
var _host_pitch := 0.0            # the most of the guest's wheelie control that reached the host


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "WheelieTest"          # (the same path on both copies, for the guest's report)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--wheelie-break="):
			_break.append(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if mode == "guest":
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var slot := 0
	for id: String in BIKES:
		if not Mods.defs.has(id):
			_verdict(false, "%s is in the mods" % id)
			continue
		var r: Dictionary = await _wheelies(id, RUNWAY_WEST + 40.0 + slot * 400.0)
		slot += 1
		if r.is_empty():
			_verdict(false, "%s: could be spawned and ridden" % id)
			continue
		print("WHEELIE %s: %s" % [id, r])
		_verdict(r["none"] == 0.0 and not r["none_air"] and r["none_nose"] < 0.12, "%s: full throttle with no key, no wheelie: the front wheel stays on the road (the nose up at most %.2f rad as it squats)" % [id, r["none_nose"]])
		_verdict(r["pop"] > 0.3 and r["pop_air"], "%s: the key and full throttle lift the front (%.2f rad up, the front wheel off the road: %s)" % [id, r["pop"], r["pop_air"]])
		_verdict(r["held"] > 0.2 and r["held_looped"] == 0, "%s: the key let go, full throttle alone holds it up (%.2f rad up 1.5 s on) and it does not go over" % [id, r["held"]])
		_verdict(r["eased_t"] >= 0.0 and r["eased_t"] < 1.2 and r["eased_up"] > 0.8, "%s: the throttle eased off, both wheels down in %.2f s, upright (%.2f)" % [id, r["eased_t"], r["eased_up"]])
		_verdict(r["braked_pop"] > 0.3 and r["braked_t"] >= 0.0 and r["braked_t"] < 1.2, "%s: up again (%.2f rad), then S puts it down in %.2f s" % [id, r["braked_pop"], r["braked_t"]])
		_verdict(r["over"] != 0 and r["over_most"] > 1.0, "%s: the key held on with full throttle takes it over backwards (looped %s, %.2f rad up at most)" % [id, r["over"] != 0, r["over_most"]])
	var lean: Dictionary = await _lean("base:motorcycle", RUNWAY_WEST + 860.0)
	if lean.is_empty():
		_verdict(false, "base:motorcycle: could be spawned and leant")
	else:
		print("WHEELIE lean: %s" % lean)
		_verdict(lean["v0"] > 10.0, "the motorcycle got up to speed for the lean (%.1f m/s)" % lean["v0"])
		_verdict(lean["final"] > 0.15, "it leans into a hard turn at 12 m/s (%.2f rad)" % lean["final"])
		_verdict(lean["at015"] < lean["final"] * 0.5, "the lean eases in: %.2f rad 0.15 s after the wheel went over, under half the %.2f it comes to" % [lean["at015"], lean["final"]])
		_verdict(lean["at090"] > lean["final"] * 0.85, "and gets there: %.2f rad 0.9 s in" % lean["at090"])
		_verdict(lean["out015"] > lean["final"] * 0.5, "it eases out too: the wheel let go, still %.2f rad leant 0.15 s later" % lean["out015"])
		_verdict(lean["up"] > 0.7, "it stays up through the turn (%.2f)" % lean["up"])
	# The guest's half: wait for it (it joins within 40 s and rides for some 15 s).
	var waited := 0.0
	while _guest_said.is_empty() and waited < 90.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
	_verdict(not _guest_said.is_empty(), "a guest joined and rode (%.0f s waited)" % waited)
	for said: Array in _guest_said:
		_verdict(bool(said[0]), "guest: " + str(said[1]))
	_verdict(_host_pitch > 0.5 and _host_saw > 0.3, "the guest's wheelie key reached the host (%.2f) and the host's copy of its bike lifted (%.2f rad)" % [_host_pitch, _host_saw])
	print("WHEELIE: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## The host, all the while: the most the guest's bike (any motorcycle a guest drives) lifts here.
func _physics_process(_delta: float) -> void:
	if main == null or not multiplayer.is_server():
		return
	for v: Node in get_tree().get_nodes_in_group("vehicles"):
		if v.get("def_id") == "base:motorcycle" and int(v.get("driver_id")) > 1:
			_host_saw = maxf(_host_saw, float(v.get("wheelie")))
			_host_pitch = maxf(_host_pitch, float(v.get("in_pitch")))


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


@rpc("any_peer", "reliable")
func guest_said(ok: bool, what: String) -> void:
	_guest_said.append([ok, what])


func _guest_half() -> void:
	await _wait(3.0)
	var said: Array = []
	var car: Node3D = await _spawn("base:motorcycle", Vector3(RUNWAY_WEST + GUEST_X, 0.6, ROAD_Z))
	if car == null:
		said.append([false, "could spawn and get on a motorcycle"])
	else:
		var me: Node3D = main.local_player()
		await _ride(car, Vector3(1, 0, 0), 8.0, 10.0)
		var most := 0.0
		var t := 0.0
		while t < 2.0:
			me.auto_drive = Vector4(1, _straight(car), 0, 1.0 if t < 0.5 else 0.0)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			most = maxf(most, car.wheelie)
		said.append([car.predicting, "its own bike is predicted (simulated on the guest)"])
		said.append([most > 0.3, "its own copy lifted the front on the key (%.2f rad)" % most])
		t = 0.0
		while t < 1.5:
			me.auto_drive = Vector4(0.1, _straight(car), 0, 0)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		said.append([car.wheelie < 0.05, "and eased off, came down (%.2f rad up)" % car.wheelie])
		await _leave(car)
	for s: Array in said:
		print("WHEELIE guest ", "ok" if s[0] else "FAIL", ": ", s[1])
		rpc_id(1, "guest_said", s[0], s[1])
	var bad := 0
	for s: Array in said:
		if not s[0]:
			bad += 1
	print("WHEELIE guest: ", "PASS" if bad == 0 and not said.is_empty() else "FAIL (%d)" % bad)
	await _wait(1.5)
	get_tree().quit()


## Spawn a bike, run it through none, pop (held), ease, brake and over.
func _wheelies(id: String, from_x: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	if "key" in _break:
		car.bike = car.bike.duplicate(true)      # (its own copy: the file's stays as it is)
		car.bike.erase("wheelie")     # (a fault on purpose, for tools/check.py --break: the bike as before item 227)
	var out := {"none": 0.0, "pop": 0.0, "pop_air": false, "held": 0.0, "held_looped": 0, "eased_t": -1.0, "eased_up": 0.0,
		"braked_pop": 0.0, "braked_t": -1.0, "over": 0, "over_most": 0.0}
	await _ride(car, Vector3(1, 0, 0), 6.0, 10.0)
	# none: full throttle, no key, a second
	var t := 0.0
	while t < 1.0:
		me.auto_drive = Vector4(1, _straight(car), 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["none"] = maxf(out["none"], car.wheelie)
		out["none_nose"] = maxf(out.get("none_nose", 0.0), _nose(car) - _flat(car))
		out["none_air"] = out.get("none_air", false) or not car._steered[0].is_in_contact()
	# pop: the key for 0.5 s, then full throttle alone for 1.5 s
	t = 0.0
	while t < 2.0:
		me.auto_drive = Vector4(1, _straight(car), 0, 1.0 if t < 0.5 else 0.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["pop"] = maxf(out["pop"], car.wheelie)
		if car.wheelie > 0.2 and not car._steered[0].is_in_contact():
			out["pop_air"] = true
	out["held"] = car.wheelie
	out["held_looped"] = car.looped
	# ease: a tenth of the throttle
	t = 0.0
	while t < 2.0:
		me.auto_drive = Vector4(0.1, _straight(car), 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if out["eased_t"] < 0.0 and car.wheelie <= 0.0 and car._steered[0].is_in_contact():
			out["eased_t"] = t
	out["eased_up"] = car.global_basis.y.y
	# brake: up again, then S
	await _ride(car, Vector3(1, 0, 0), 6.0, 5.0)
	t = 0.0
	while t < 0.8:
		me.auto_drive = Vector4(1, _straight(car), 0, 1)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["braked_pop"] = maxf(out["braked_pop"], car.wheelie)
	t = 0.0
	while t < 2.0:
		me.auto_drive = Vector4(-1, _straight(car), 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if out["braked_t"] < 0.0 and car.wheelie <= 0.0 and car._steered[0].is_in_contact():
			out["braked_t"] = t
	# over: the key held on
	await _ride(car, Vector3(1, 0, 0), 6.0, 5.0)
	t = 0.0
	while t < 5.0 and car.looped == 0:
		me.auto_drive = Vector4(1, _straight(car), 0, 1)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["over_most"] = maxf(out["over_most"], car.wheelie)
	out["over"] = car.looped
	await _leave(car)
	return out


## The motorcycle at 12 m/s, the wheel put hard over and held 1 s, then let go: how far it leant when.
func _lean(id: String, from_x: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	if "lean" in _break:
		car.bike = car.bike.duplicate(true)
		car.bike["lean_time"] = 0.0   # (a fault on purpose: the lean as before item 227)
	await _ride(car, Vector3(1, 0, 0), 12.0, 10.0)
	var out := {"v0": car.linear_velocity.length(), "at015": 0.0, "at090": 0.0, "final": 0.0, "out015": 0.0, "up": 1.0}
	var t := 0.0
	while t < 1.2:
		me.auto_drive = Vector4(0.4, 1.0, 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var lean := absf(_roll(car))
		if t <= 0.15:
			out["at015"] = lean
		if t <= 0.9:
			out["at090"] = lean
		out["up"] = minf(out["up"], car.global_basis.y.y)
	out["final"] = absf(_roll(car))
	t = 0.0
	while t < 0.15:
		me.auto_drive = Vector4(0.4, 0.0, 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	out["out015"] = absf(_roll(car))
	await _leave(car)
	return out


## Ride straight along the runway until `speed` (or `most` seconds).
func _ride(car: Node3D, _dir: Vector3, speed: float, most: float) -> void:
	var me: Node3D = main.local_player()
	var t := 0.0
	while car.linear_velocity.length() < speed and t < most:
		me.auto_drive = Vector4(1, _straight(car), 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	# a moment at speed for any wheelie or lean to settle
	t = 0.0
	while t < 0.6:
		me.auto_drive = Vector4(0.5, _straight(car), 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)               # the airport is built round the player
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("WHEELIE ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		print("WHEELIE ", id, ": could not get on")
		return null
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


func _nose(car: Node3D) -> float:
	return asin(clampf(car.global_basis.z.y, -1.0, 1.0))


func _flat(_car: Node3D) -> float:
	return 0.0                     # (the runway is level)


func _roll(car: Node3D) -> float:
	var b: Basis = car.global_basis.orthonormalized()
	return atan2(b.x.y, b.y.y)


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
