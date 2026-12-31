extends Node
## Development tool: listen to the cars.
##     -- --host --carsound
## With a window you hear it. Either way it prints what the sound system was doing in
## each part and the loudest the "Cars" bus got (so "is anything coming out, and how
## loud?" has an answer without ears). In order:
##   1. a sedan standing with its engine running
##   2. foot down along a straight road for fourteen seconds: the gear changes
##   3. braking hard to a stop
##   4. up to speed and into a hard turn: the tyres
##   5. the horn, with the H key
##   6. the three crash sounds, lightest first, then driving into a parked van
##   7. a pickup and a van: the same engine recording, lower
##  7b. the police van, the tank and the houseboat: each its own engine, not the car's (--carsound-break=plain, the
##      made fault, gives them the car's: must FAIL). --carsound-only=own runs this part alone
##   8. from the roadside: a car driven past, sounding its horn
##   9. traffic held up by two vans parked across the road: a driver's horn
## Ends with CARSOUND: PASS or FAIL.

const ROAD_Z := 53.5

var main: Node
var failed := 0
var sounds: Node
var bus := -1
var windowed := true           # without a window nothing in the world reaches a bus, so loudness is not judged
var _made: Array = []          # what this tool has put on the road, to clear away


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	sounds = main.car_sound
	bus = AudioServer.get_bus_index("Cars")
	windowed = DisplayServer.get_name() != "headless"
	var me: Node3D = main.local_player()
	print("CARSOUND sets: ", sounds.sync_line(), "; the Cars bus is at ", AudioServer.get_bus_volume_db(bus), " dB", "" if windowed else "; no window, so how loud it is cannot be measured")

	if "--carsound-only=own" in OS.get_cmdline_user_args():
		await _own(me)
		_end()
		return

	# --- the sedan ---
	var car: Node3D = await _fresh(me, "base:sedan")
	if car == null:
		_say(false, "a sedan to drive")
		_end()
		return
	var s: Dictionary = sounds.set_of(car)
	var idle: float = s["idle_rpm"]

	var a: Dictionary = await _listen(car, 2.0, func(): me.auto_drive = Vector3(0, 0, 1))
	print("CARSOUND 1. standing: %d to %d rpm, pitch %.2f, engine at %.1f dB, bus peak %.1f dB" % [a["rpm_low"], a["rpm_high"], a["pitch_low"], a["db_high"], a["peak"]])
	_say(a["engine"] and absf(a["rpm_low"] - idle) < 60.0 and a["rpm_high"] < idle + 150.0 and (a["peak"] > -60.0 or not windowed), "standing, the engine idles" + (" and sound reaches the Cars bus" if windowed else ""))

	var b: Dictionary = await _listen(car, 14.0, func(): me.auto_drive = Vector3(1, _straight(car), 0))
	print("CARSOUND 2. foot down for 14 s: top speed %.1f m/s (%.0f km/h), %d gear changes at %s, revs %d to %d, pitch %.2f to %.2f, bus peak %.1f dB; ended %.1f m off the line of the road" % [
		b["speed_high"], b["speed_high"] * 3.6, b["shifts"].size(), b["shifts"].map(func(e): return "%.1f s (%.0f m/s, %d rpm, %d half a second on)" % [e[0], e[1], e[2], e[3]]),
		b["rpm_low"], b["rpm_high"], b["pitch_low"], b["pitch_high"], b["peak"], absf(car.global_position.z - ROAD_Z)])
	_say(b["shifts"].size() >= 1 and b["shifts"].all(func(e): return e[3] < e[2] * 0.85) and b["rpm_high"] > 4500.0 and b["pitch_high"] > a["pitch_low"] * 3.0,
		"with the foot down the engine climbs, changes up and drops its revs at each change")

	var c: Dictionary = await _listen(car, 5.0, func(): me.auto_drive = Vector3(0, _straight(car), 1))
	print("CARSOUND 3. braking: stopped from %.1f m/s in %.1f s (%.1f m/s slower each second); tyres heard %s (slide %.2f); ended in gear %d at %d rpm" % [
		c["speed_high"], c["stopped_at"], c["speed_high"] / maxf(0.1, c["stopped_at"]), c["skid"], c["slide_high"], int(c["gear_end"]) + 1, c["rpm_end"]])
	_say(int(c["gear_end"]) == 0 and c["rpm_end"] < idle + 150.0 and c["speed_end"] < 0.5, "braking brings it back to first gear at idle")

	car = await _fresh(me, "base:sedan")
	var d0: Dictionary = await _listen(car, 3.2, func(): me.auto_drive = Vector3(1, _straight(car), 0))
	var d: Dictionary = await _listen(car, 2.0, func(): me.auto_drive = Vector3(0.6, 1, 0))
	print("CARSOUND 4. into a hard turn at %.1f m/s: cornering at up to %.1f m/s2 (tyres start at %.1f), sideways at up to %.1f m/s (or at %.1f); tyres heard %s, slide up to %.2f, bus peak %.1f dB; on the straight before it, cornering %.1f m/s2 and tyres heard %s" % [
		d0["speed_high"], d["pull_high"], s["skid_turn"], d["side_high"], s["skid_from"], d["skid"], d["slide_high"], d["peak"], d0["pull_high"], d0["skid"]])
	_say(d["skid"] and d["slide_high"] > 0.2 and not d0["skid"], "thrown into a turn at speed, the tyres are heard; on the straight they are not")
	var e: Dictionary = await _listen(car, 3.5, func(): me.auto_drive = Vector3(0, 0, 1))
	_say(not e["skid_end"], "and stop when the car does")

	car = await _fresh(me, "base:sedan")
	Input.action_press("horn")
	var h: Dictionary = await _listen(car, 1.2, func(): me.auto_drive = Vector3(0, 0, 1))
	Input.action_release("horn")
	var h2: Dictionary = await _listen(car, 0.5, func(): me.auto_drive = Vector3(0, 0, 1))
	print("CARSOUND 5. horn: bus peak %.1f dB while held, %.1f dB after" % [h["peak"], h2["peak"]])
	_say(h["horn"] and h["horn_end"] and car.horn == false and not h2["horn_end"], "H sounds the horn for as long as it is held")

	var heard: Array = []
	Hooks.on("vehicle_crash_heard", func(info): heard.append([info.sound, info.strength]))
	for strength in [4.0, 9.0, 16.0]:
		sounds._on_crashed({"vehicle": car, "speed": strength})
		var k: Dictionary = await _listen(car, 1.4, func(): me.auto_drive = Vector3(0, 0, 1))
		print("CARSOUND 6. a knock of %.0f m/s: bus peak %.1f dB" % [strength, k["peak"]])
	_say(heard.map(func(x): return x[0]) == [0, 1, 2], "three knocks, light to heavy, play the three crash sounds in order (%s)" % [heard])
	heard.clear()
	var wall: Node3D = await _car("base:van", Vector3(car.global_position.x + 45.0, 0.6, ROAD_Z), 0.0)
	var r: Dictionary = await _listen(car, 6.0, func(): me.auto_drive = Vector3(1, _straight(car), 0) if heard.is_empty() else Vector3(0, 0, 1))
	print("CARSOUND 6. into a parked van at %.1f m/s: heard %s, bus peak %.1f dB" % [r["speed_high"], heard, r["peak"]])
	_say(wall != null and not heard.is_empty(), "driving into a parked van is heard as a crash")

	# --- the others ---
	var pitches := {"base:sedan": a["pitch_low"]}
	for id in ["base:pickup", "base:van"]:
		var other: Node3D = await _fresh(me, id)
		if other == null:
			_say(false, "a %s to drive" % id)
			continue
		var o1: Dictionary = await _listen(other, 1.5, func(): me.auto_drive = Vector3(0, 0, 1))
		var o2: Dictionary = await _listen(other, 6.0, func(): me.auto_drive = Vector3(1, _straight(other), 0))
		Input.action_press("horn")
		var o3: Dictionary = await _listen(other, 0.8, func(): me.auto_drive = Vector3(0, 0, 1))
		Input.action_release("horn")
		await _listen(other, 2.5, func(): me.auto_drive = Vector3(0, 0, 1))
		pitches[id] = o1["pitch_low"]
		print("CARSOUND 7. %s: idles at pitch %.2f; six seconds with the foot down reach %.1f m/s, %d gear changes, pitch up to %.2f, bus peak %.1f dB; horn %s" % [
			id, o1["pitch_low"], o2["speed_high"], o2["shifts"].size(), o2["pitch_high"], o2["peak"], o3["horn"]])
		car = other
	_say(pitches.size() == 3 and pitches["base:van"] < pitches["base:pickup"] and pitches["base:pickup"] < pitches["base:sedan"], "the pickup's engine is lower than the sedan's and the van's lower still (%s)" % [pitches])

	await _own(me)
	car = await _fresh(me, "base:van")

	# --- the car is taken away from under its driver ---
	me.auto_drive = Vector3(0, 0, 1)
	var seat: Vector3 = car.global_position
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(1.5)
	print("CARSOUND 7. the van removed with the driver in it: on foot %s, solid %s, %.1f m from where the van was, %.1f m above the ground, %d cars heard" % [
		not me.in_car and me.vehicle == null, me.collision_layer != 0, (me.global_position - seat).length(), me.global_position.y - main.city.height(me.global_position.x, me.global_position.z), sounds.heard()])
	_say(not me.in_car and me.vehicle == null and me.collision_layer != 0 and (me.global_position - seat).length() < 3.0 and sounds.heard() == 0,
		"a car removed with its driver inside leaves the driver standing where it was, and its engine stops")
	me.auto_drive = null

	# --- from the pavement ---
	await _fresh(me, "")
	var here: Vector3 = me.global_position
	var passer: Node3D = await _car("base:sedan", Vector3(here.x + 78.0, 0.6, ROAD_Z), -PI * 0.5)
	if passer:
		passer.autopilot = true
		var state := {"honked": false}
		var p: Dictionary = await _listen(passer, 10.0, func():
			passer.in_throttle = 0.45
			passer.in_brake = 0.0
			passer.sleeping = false
			passer.in_steer = -_straight(passer)
			if not state["honked"] and passer.global_position.x < here.x + 14.0:
				state["honked"] = true
				passer.honk_for(0.7))
		passer.in_throttle = 0.0
		passer.in_brake = 1.0
		print("CARSOUND 8. driven past at up to %.1f m/s (from %.0f m up the road to %.0f m down it): engine heard %s, horn heard %s, bus peak %.1f dB" % [p["speed_high"], 78.0, here.x - passer.global_position.x, p["engine"], p["horn"], p["peak"]])
		_say(p["engine"] and p["horn"] and p["speed_high"] > 5.0 and (p["peak"] > -60.0 or not windowed) and absf(me.global_position.y - here.y) < 1.0, "a car driven past is heard from the roadside, and its horn (the listener stayed put: %.1f m)" % (me.global_position - here).length())
	else:
		_say(false, "a car to drive past")
	# --- traffic held up ---
	await _fresh(me, "")
	for lane in [-3.5, 3.5]:
		await _car("base:van", Vector3(-28, 0.6, 50.0 + lane), 0.0)       # a van across each lane
	var ambient: Node = Hooks.get_node("base_ambient")
	var honks_before: int = ambient.stats["honks"]
	var horns_before: int = sounds.stats["horns"]
	Rules.set_value("base:traffic", 14)
	var waited := 0.0
	while waited < 75.0 and (int(ambient.stats["honks"]) == honks_before or int(sounds.stats["horns"]) == horns_before):
		await _wait(0.5)
		waited += 0.5
	print("CARSOUND 9. two vans parked across the road, traffic on: after %.1f s drivers had sounded their horns %d times, and %d horns had been heard here" % [waited, int(ambient.stats["honks"]) - honks_before, int(sounds.stats["horns"]) - horns_before])
	_say(int(ambient.stats["honks"]) > honks_before and int(sounds.stats["horns"]) > horns_before, "a traffic driver held up by something in the road sounds the horn, and it is heard")
	Rules.set_value("base:traffic", 0)
	print("CARSOUND engines started %d times, tyres %d, horns %d, crashes %d" % [sounds.stats["starts"], sounds.stats["skids"], sounds.stats["horns"], sounds.stats["crashes"]])
	_end()


## 7b: vehicles whose engine is a recording of its own.
func _own(me: Node3D) -> void:
	var wants := {"base:police_van": "armored_diesel", "base:tank": "armored_diesel", "base:houseboat": "inboard_v8"}
	var car_engine: AudioStream = sounds.sets["base:car"]["engine"]
	for id: String in wants:
		var v: Node3D = null
		if id == "base:houseboat":        # (nobody may ask for one on the land: put there, its engine run by the game)
			await _fresh(me, "")
			v = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), main.ground(Vector3(-20.0, 0.6, ROAD_Z)) + Vector3.UP), "transient": true})
			if v != null:
				_made.append(v)
				v.autopilot = true
				await _wait(1.0)
		else:
			v = await _fresh(me, id)
		if v == null:
			_say(false, "a %s to listen to" % id)
			continue
		if "--carsound-break=plain" in OS.get_cmdline_user_args():
			v.sound_set = "base:car"
		var o: Dictionary = await _listen(v, 3.0, func(): me.auto_drive = Vector3(0.5, 0, 0))
		var s: Dictionary = sounds.set_of(v)
		var file := str(Mods.data("car_sounds").get(s.get("id", ""), {}).get("engine", ""))
		var playing: AudioStream = null
		for voice in sounds._voices:
			if is_instance_valid(voice["car"]) and voice["car"] == v:
				playing = voice["engine"].stream
		print("CARSOUND 7b. %s: %s (%s), pitch %.2f to %.2f, bus peak %.1f dB" % [id, s.get("name", "none"), file, o["pitch_low"], o["pitch_high"], o["peak"]])
		_say(o["engine"] and file.get_file().get_basename() == wants[id] and playing == s["engine"] and playing != car_engine and s["skid"] != null == (id != "base:houseboat"),
			"the %s's engine is its own recording, and it is playing" % id.get_slice(":", 1))
	me.auto_drive = Vector3(0, 0, 1)


func _end() -> void:
	print("CARSOUND: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


## Steering that holds a car going +X along the road.
func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _car(id: String, at: Vector3, turned: float = PI * 0.5) -> Node3D:
	var where: Vector3 = main.ground(Vector3(at.x, 0.6, at.z))
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, turned), where))
	await _wait(1.0)
	var made: Node3D = main.find_entity(id, where, 3.0)
	if made:
		_made.append(made)
	return made


## Clears the road of what this tool put there, stands the player by the
## start of the straight, and (unless id is "") puts them in a new car there, facing +X.
func _fresh(me: Node3D, id: String) -> Node3D:
	if me.vehicle != null and is_instance_valid(me.vehicle):
		await _get_out(me, me.vehicle)
	for old in _made:
		if is_instance_valid(old):
			main.rpc_id(1, "request_remove", str(old.name))
	_made.clear()
	me.position = main.ground(Vector3(-40, 1.0, ROAD_Z - 7.0))        # (on the road, in the other lane: known ground)
	me.velocity = Vector3.ZERO
	await _wait(1.5)
	if id == "":
		return null
	var car: Node3D = await _car(id, Vector3(-36, 0.6, ROAD_Z))
	if car:
		await _get_in(me, car)
	return car


func _get_in(me: Node3D, car: Node3D) -> void:
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)


func _get_out(me: Node3D, _car_left: Node3D) -> void:
	me.auto_drive = null
	me._use()
	await _wait(0.8)


## Runs `each` every physics step for a while and reports what was heard of the car.
func _listen(car: Node3D, seconds: float, each: Callable) -> Dictionary:
	var out := {"engine": false, "rpm_low": INF, "rpm_high": 0.0, "pitch_low": INF, "pitch_high": 0.0, "db_high": -200.0, "speed_high": 0.0, "side_high": 0.0, "accel_low": 0.0,
		"slide_high": 0.0, "pull_high": 0.0, "stopped_at": -1.0, "skid": false, "horn": false, "shifts": [], "peak": -200.0, "gear_end": 0, "rpm_end": 0.0, "speed_end": 0.0, "skid_end": false, "horn_end": false}
	var t := 0.0
	var gear := -1
	var rpm := 0.0
	var last_speed := -1.0
	while t < seconds:
		each.call()
		await get_tree().physics_frame
		await get_tree().process_frame
		t += get_physics_process_delta_time()
		if not is_instance_valid(car):
			break
		var v: Dictionary = sounds.voice_of(car)
		if v.is_empty():
			continue
		for e in out["shifts"]:
			if e.size() == 3 and t >= e[0] + 0.5:
				e.append(v["rpm"])
		if gear >= 0 and int(v["gear"]) > gear:
			out["shifts"].append([t, v["speed"], rpm])
		gear = v["gear"]
		rpm = v["rpm"]
		out["engine"] = out["engine"] or v["engine"]
		out["rpm_low"] = minf(out["rpm_low"], v["rpm"])
		out["rpm_high"] = maxf(out["rpm_high"], v["rpm"])
		out["pitch_low"] = minf(out["pitch_low"], v["pitch"])
		out["pitch_high"] = maxf(out["pitch_high"], v["pitch"])
		out["db_high"] = maxf(out["db_high"], v["engine_db"])
		out["speed_high"] = maxf(out["speed_high"], v["speed"])
		out["side_high"] = maxf(out["side_high"], v["side"])
		out["slide_high"] = maxf(out["slide_high"], v["slide"])
		out["pull_high"] = maxf(out["pull_high"], v["pull"])
		if out["stopped_at"] < 0.0 and float(v["speed"]) < 0.5:
			out["stopped_at"] = t
		if last_speed >= 0.0:
			out["accel_low"] = minf(out["accel_low"], (float(v["speed"]) - last_speed) / get_physics_process_delta_time())
		last_speed = v["speed"]
		out["skid"] = out["skid"] or v["skid"]
		out["horn"] = out["horn"] or v["horn"]
		out["gear_end"] = v["gear"]
		out["rpm_end"] = v["rpm"]
		out["speed_end"] = v["speed"]
		out["skid_end"] = v["skid"]
		out["horn_end"] = v["horn"]
		if bus >= 0:
			out["peak"] = maxf(out["peak"], maxf(AudioServer.get_bus_peak_volume_left_db(bus, 0), AudioServer.get_bus_peak_volume_right_db(bus, 0)))
	for e in out["shifts"]:
		if e.size() == 3:
			e.append(rpm)
	return out


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("CARSOUND ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
