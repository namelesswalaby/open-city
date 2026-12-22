extends Node
## Can a motorboat drive up and down a long slope of water? A trial for Oxgate's rapids (New Crucible rows 394, 396, 399;
## tools/plan_oxgate_river_trip.py), on water of its own over the open sea. It changes nothing in the map, the blocks or core/.
##     godot --headless --path . res://tools/boat_slope.tscn -- --host --port=24641                  the host drives
##     godot --headless --path . res://tools/boat_slope.tscn -- --join=127.0.0.1 --port=24641        and a guest rides along
##     ... --slope-driver=guest (on the host)   the guest drives and the host rides
##     ... --slope-alone (on the host)          no guest
##     ... --slope-break=lip (on both)          a made fault: a dry lip half a metre over the upper water; must FAIL
##     ... --slope-break=step (on both)         a made fault: a sheer 6 m step of water for the slope; must FAIL
## One boat, never put back or replaced. Flat water, 150 m rising 6 m (1 in 25), flat water again, and then:
##   up      stop on the lower seam, start again, throttle off halfway, settle, start again, stop on the upper seam, go on
##   flat    the same on level water: full throttle, throttle off, settle, start again
##   down    without stopping, at full throttle
##   up      without stopping
##   down    with the same stops
## Both machines watch their own copy of the boat all the way. The host judges both. Ends with BOATSLOPE: PASS or FAIL.

const Buoyancy := preload("res://core/buoyancy.gd")
const HeldWater := preload("res://core/held_water.gd")
const RUN := 150.0
const RISE := 6.0
const LOW := -250.0                # metres along the line: where the lower water begins (the slope begins at 0)
const HIGH := 540.0                # and where the upper water ends
const WIDE := 80.0
const OVER_SEA := 2.0              # the lower water over the sea

# The limits, written before the first run.
const DRY_FOR := 0.5               # s: the longest the whole hull may be out of the water
const UPRIGHT := 0.8               # the least its up may point up (37 degrees of lean)
const OFF_WATER := 1.0             # m: the furthest it may ride from where it floats at rest
const SLOPE_SPEED := 0.7           # of the speed on the flat, at the least, up or down the slope
const STOPPED := 0.5               # m/s: settled
const RESTED := 0.05               # m/s: at rest, for comparing the two copies
const PAST := 50.0                 # m: how far past each seam both copies must have been seen
const AWAY := 5.0                  # m/s: under way again
const AWAY_IN := 10.0              # s: ... in this long

var main: Node
var me: Node3D
var city: Node
var v: Node3D
var failed := 0
var origin := Vector3.ZERO
var along := Vector3.FORWARD
var across := Vector3.RIGHT
var rest_off := INF                # the boat's height over the water at rest
var seen: Dictionary = {}          # what this machine saw of its copy
var guest_seen: Dictionary = {}
var guest_done: Array = []
var watching := false
var _dry := 0.0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if not _site():
		_say(false, "open sea for %.0f m of water" % (HIGH - LOW))
		_end()
		return
	_lay()
	if not multiplayer.is_server():
		await _wait(420.0)              # the host ends it; this is only a time limit
		print("BOATSLOPE guest FAIL: never told to end")
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var guest := 0
	if not "--slope-alone" in OS.get_cmdline_user_args():
		var waited := 0.0
		while waited < 90.0 and (multiplayer.get_peers().is_empty() or main.players.get_node_or_null(str(multiplayer.get_peers()[0])) == null):
			await _wait(0.5)
			waited += 0.5
		if multiplayer.get_peers().is_empty():
			_say(false, "a guest joins (none after 90 s)")
			_end()
			return
		guest = multiplayer.get_peers()[0]
		await _wait(6.0)
	var guest_drives := "--slope-driver=guest" in OS.get_cmdline_user_args()
	var start := _at(-60.0, 0.0)
	_stand(start + across * 9.0 + Vector3(0, -0.3, 0))      # (beside where the boat will be, not under it)
	await _wait(2.0)
	v = main.spawn_entity({"id": "base:motorboat", "xform": Transform3D(Basis.looking_at(-along, Vector3.UP), start + Vector3(0, 0.3, 0)), "transient": true})
	await _wait(5.0)
	var health: float = v.health
	for who in (["guest", "host"] if guest_drives else ["host", "guest"]):
		if who == "host":
			_stand(v.to_global(Vector3(-2.6 if not guest_drives else 2.6, 0.3, 0.0)))
			await _wait(1.2)
			if guest_drives:
				me._ride()
			else:
				me._use()
		elif guest > 0:
			guest_do.rpc_id(guest, "board" if guest_drives else "ride", v.to_global(Vector3(-2.6 if guest_drives else 2.6, 0.3, 0.0)))
		await _wait(4.0)
	var driver := guest if guest_drives else 1
	_say(v.driver_id == driver and me.vehicle == v, "aboard one boat: driver %d (wanted %d), the host in it %s, the guest %s" % [v.driver_id, driver, me.vehicle == v, v.seat_of(guest) if guest > 0 else "none"])
	if failed > 0:
		print("BOATSLOPE the host is '%s', %s from the boat's middle; the boat at %s, the water there %.2f" % [me.stance, v.to_local(me.global_position), v.global_position, city.water_at(v.global_position.x, v.global_position.z)])
		_end()
		return
	_watch(true)
	if guest > 0:
		guest_do.rpc_id(guest, "watch", Vector3.ZERO)
	var log_: Array = []
	if guest_drives:
		guest_do.rpc_id(guest, "drive", Vector3.ZERO)
		var t := 0.0
		while guest_done.is_empty() and t < 330.0:
			await _wait(0.5)
			t += 0.5
		log_ = guest_done
		if log_.is_empty():
			_say(false, "the guest finished the trip")
	else:
		log_ = await _trip()
	for line: Array in log_:
		_say(line[0], line[1])
	_watch(false)
	var still := 0.0
	while v.linear_velocity.length() > RESTED and still < 45.0:      # (the two copies are compared at rest)
		await _wait(0.5)
		still += 0.5
	_judge("the host's boat", seen)
	_say(is_instance_valid(v) and v.driver_id == driver and not v.flooded and v.health >= health, "the same boat at the end, sound (health %.0f of %.0f) and its driver at the wheel" % [v.health, health])
	if guest > 0:
		guest_do.rpc_id(guest, "report", Vector3.ZERO)
		await _wait(2.0)
		if guest_seen.is_empty():
			_say(false, "the guest reports")
		else:
			_judge("the guest's copy", guest_seen)
			var stood := guest_seen.duplicate()      # a control: a guest's copy that only ever lay where it ended must be refused
			var end_s := ((guest_seen["at"] as Vector3) - origin).dot(along)
			stood.merge({"low": end_s, "high": end_s, "steps": 9000, "dry": 0.0, "up": 1.0, "off": 0.0, "aground": false}, true)
			_say(_wrong(stood) != "", "the control, a copy that never moved from %.0f m, is refused: %s" % [end_s, _wrong(stood)])
			_say(v.linear_velocity.length() <= RESTED and v.global_position.distance_to(guest_seen["at"]) < 1.0, "at rest (%.2f m/s, after %.0f s), the two copies are %.2f m apart" % [v.linear_velocity.length(), still, v.global_position.distance_to(guest_seen["at"])])
		guest_do.rpc_id(guest, "end", Vector3.ZERO)
		await _wait(0.5)
	_end()


## A straight line of open sea, nearest the middle of the map, the same on every machine.
func _site() -> bool:
	for ring in range(4, 120):
		for way in 4:
			var out: Vector3 = [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD][way]
			for turned in 2:
				var line := out if turned == 0 else Vector3(out.z, 0, out.x)
				var from := out * ring * 100.0
				var ok := true
				for s in range(int(LOW), int(HIGH) + 50, 50):
					for w in [-WIDE * 0.5, 0.0, WIDE * 0.5]:
						var p: Vector3 = from + line * s + Vector3(line.z, 0, -line.x) * w
						ok = ok and city.height(p.x, p.z) < city.water_level - 4.0 and city.water_at(p.x, p.z) == city.water_level
					if not ok:
						break
				if ok:
					origin = Vector3(from.x, city.water_level + OVER_SEA, from.z)
					along = line
					across = Vector3.UP.cross(along)
					return true
	return false


## The three sheets of water, and the made fault's lip.
func _lay() -> void:
	var tilt := (along * RUN + Vector3.UP * RISE).normalized()
	_sheet(origin + along * LOW * 0.5, along, -LOW, false)
	var step := "--slope-break=step" in OS.get_cmdline_user_args()
	if step:
		_sheet(origin + along * RUN * 0.5, along, RUN, false)
	else:
		_sheet(origin + along * RUN * 0.5 + Vector3.UP * RISE * 0.5, tilt, sqrt(RUN * RUN + RISE * RISE), true)
	_sheet(origin + along * (RUN + HIGH) * 0.5 + Vector3.UP * RISE, along, HIGH - RUN, false)
	if "--slope-break=lip" in OS.get_cmdline_user_args():
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(WIDE, 3.0, 3.0)
		shape.shape = box
		body.add_child(shape)
		main.add_child(body)
		body.global_transform = Transform3D(Basis(across, Vector3.UP, along), origin + along * RUN + Vector3.UP * (RISE + 0.5 - 1.5))
	var worst := 0.0
	for s in range(int(LOW) + 1, int(HIGH), 1):
		var p := _at(s, 7.0)
		worst = maxf(worst, absf(city.water_at(p.x, p.z) - p.y))
	print("BOATSLOPE %s water at %s going %s: %.0f m rising %.1f m, 1 in %.0f; off the line by %.3f m at most" % ["host" if multiplayer.is_server() else "guest", origin.round(), along, RUN, RISE, RUN / RISE, worst])
	if worst > 0.02 and not step:
		_say(false, "the water lies where it was laid")


func _sheet(mid: Vector3, dir: Vector3, length: float, sloped: bool) -> void:
	var n := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(WIDE, length)
	n.mesh = plane
	n.set_meta("water_level", mid.y)
	if sloped:
		n.set_meta("sloped_water", true)
	main.add_child(n)
	n.global_transform = Transform3D(Basis(across, dir.cross(across), dir), mid)
	HeldWater.hold(n)


## A point on the water, s metres along the line and w to its left.
func _at(s: float, w: float) -> Vector3:
	return origin + along * s + across * w + Vector3.UP * clampf(s / RUN, 0.0, 1.0) * RISE


func _s() -> float:
	return (v.global_position - origin).dot(along)


# --- the trip, on the machine that drives ---

func _trip() -> Array:
	var out: Array = []
	for leg: Array in [["stops", 1], ["flat", 1], ["turn", -1], ["through", -1], ["turn", 1], ["through", 1], ["turn", -1], ["stops", -1]]:
		var d := float(leg[1])
		var went := "up" if d > 0 else "down"
		var good := true
		if leg[0] == "turn":
			good = await _turn(d)
			if not good:
				out.append([false, "it turns round (at %.0f m)" % _s()])
		elif leg[0] == "flat":
			var a: Array = await _off_and_on(1.0)
			good = a[0]
			out.append([good, "level water: %s" % a[1]])
			seen["flat"] = a[2]
			await _go(480.0, 1.0, 40.0)
		elif leg[0] == "through":
			var t := _clock()
			good = await _go(RUN if d < 0 else 0.0, d, 40.0)
			var t0 := _clock()
			good = good and await _go(0.0 if d < 0 else RUN, d, 40.0)
			var pace := RUN / maxf(_clock() - t0, 0.01) if good else 0.0
			good = good and await _go(-60.0 if d < 0 else 250.0, d, 40.0)
			out.append([good and pace >= SLOPE_SPEED * float(seen.get("flat", 15.0)), "%s without stopping: %.1f m/s on the slope (%.1f on the flat), %.0f s in all, it got to %.0f m" % [went, pace, seen.get("flat", 0.0), _clock() - t, _s()]])
		else:
			for seam in ([0.0, RUN] if d > 0 else [RUN, 0.0]):
				var a: Array = await _stop_at(seam, d)
				good = a[0]
				out.append([good, "%s, stopped on the seam at %.0f m: %s" % [went, seam, a[1]]])
				if not good:
					break
				if (seam == 0.0) == (d > 0):
					good = await _go(60.0 if d > 0 else 90.0, d, 40.0)
					a = await _off_and_on(d)
					good = good and a[0]
					out.append([good, "%s, throttle off on the slope: %s" % [went, a[1]]])
					if not good:
						break
			if good:
				good = await _go(250.0 if d > 0 else -60.0, d, 40.0)
				out.append([good, "%s, it got to %.0f m" % [went, _s()]])
		if not good:
			out.append([false, "%s stopped the trip at %.0f m along, %.1f m over the lower water" % [leg[0], _s(), v.global_position.y - origin.y]])
			break
	me.auto_drive = Vector3.ZERO
	return out


func _clock() -> float:
	return Engine.get_physics_frames() / float(Engine.physics_ticks_per_second)


func _speed(d: float) -> float:
	return v.linear_velocity.dot(along) * d


func _steer(d: float) -> float:
	var aim: Vector3 = v.to_local(_at(_s() + 30.0 * d, 0.0))
	return clampf(atan2(aim.x, aim.z) * 1.5, -1.0, 1.0)


## Full throttle until it is past s. False if it has not in `most` seconds.
func _go(s: float, d: float, most: float) -> bool:
	var t := 0.0
	while (s - _s()) * d > 0.0:
		me.auto_drive = Vector3(1.0, _steer(d), 0.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t > most:
			return false
	return true


## Bring it to rest with its middle on s, leave it three seconds, and get it under way again.
func _stop_at(s: float, d: float) -> Array:
	var t := 0.0
	while t < 40.0:
		var left := (s - _s()) * d
		if absf(left) < 1.5 and absf(_speed(d)) < STOPPED:
			break
		var throttle := clampf(clampf(left * 0.3, -2.0, 12.0) - _speed(d), -1.0, 1.0)
		me.auto_drive = Vector3(throttle, _steer(d) if throttle > 0.0 else 0.0, 0.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var held := t < 40.0
	me.auto_drive = Vector3.ZERO
	var was := _s()
	await _wait(3.0)
	var moved := _s() - was
	var a: Array = await _away(d)
	return [held and a[0], "%s, then moved %.1f m in 3 s with nobody touching it; %s" % ["at rest" if held else "never at rest", moved, a[1]]]


## Throttle off, let it settle, and get it under way again. [good, words, the speed before].
func _off_and_on(d: float) -> Array:
	var before := _speed(d)
	me.auto_drive = Vector3.ZERO
	var was := _s()
	var t := 0.0
	while v.linear_velocity.length() > STOPPED and t < 25.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var ran := absf(_s() - was)
	await _wait(2.0)
	var a: Array = await _away(d)
	return [t < 25.0 and a[0], "from %.1f m/s it ran on %.0f m and settled in %.1f s; %s" % [before, ran, t, a[1]], before]


func _away(d: float) -> Array:
	var t := 0.0
	while _speed(d) < AWAY and t < AWAY_IN:
		me.auto_drive = Vector3(1.0, _steer(d), 0.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return [t < AWAY_IN, "under way again in %.1f s" % t]


func _turn(d: float) -> bool:
	var t := 0.0
	while v.global_basis.z.dot(along) * d < 0.95:
		me.auto_drive = Vector3(0.6, 1.0, 0.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t > 40.0:
			return false
	return true


# --- what each machine sees of its own copy ---

func _watch(on: bool) -> void:
	watching = on and is_instance_valid(v)
	if watching:
		rest_off = v.global_position.y - float(city.water_at(v.global_position.x, v.global_position.z))
		seen = {"dry": 0.0, "up": 1.0, "off": 0.0, "off_at": 0.0, "side": 0.0, "aground": false, "low": INF, "high": -INF, "steps": 0}


func _physics_process(delta: float) -> void:
	if not watching or not is_instance_valid(v):
		return
	var wet := 0
	for p_local: Vector3 in v.boat["hull"]:
		var p: Vector3 = v.global_transform * p_local
		var w := Buoyancy.water(city, p.x, p.z, p.y)
		if w.x > p.y:
			wet += 1
		if w.y > p.y - 0.06:
			seen["aground"] = true
	_dry = 0.0 if wet > 0 else _dry + delta
	var at := v.global_position
	var off := absf(at.y - float(city.water_at(at.x, at.z)) - rest_off)
	if off > float(seen["off"]):
		seen["off"] = off
		seen["off_at"] = _s()
	seen["dry"] = maxf(seen["dry"], _dry)
	seen["up"] = minf(seen["up"], v.global_basis.y.dot(Vector3.UP))
	seen["side"] = maxf(seen["side"], absf((at - origin).dot(across)))
	seen["low"] = minf(seen["low"], _s())
	seen["high"] = maxf(seen["high"], _s())
	seen["steps"] = int(seen["steps"]) + 1


## What is wrong with what a machine saw of its copy; "" if nothing is.
func _wrong(s: Dictionary) -> String:
	var out: Array = []
	if int(s["steps"]) <= 600:
		out.append("watched too short")
	if float(s["low"]) > -PAST or float(s["high"]) < RUN + PAST:
		out.append("not seen %.0f m past both seams" % PAST)
	if float(s["dry"]) > DRY_FOR:
		out.append("out of the water")
	if float(s["up"]) < UPRIGHT:
		out.append("tipped")
	if float(s["off"]) > OFF_WATER:
		out.append("off the surface")
	if s["aground"]:
		out.append("aground")
	if float(s["side"]) >= WIDE * 0.5:
		out.append("off the side")
	return ", ".join(out)


func _judge(whose: String, s: Dictionary) -> void:
	var wrong := _wrong(s)
	_say(wrong == "", "%s%s, %d steps from %.0f to %.0f m: out of the water %.2f s at most, leaning %.0f degrees at most, %.2f m off its floating height at most (at %.0f m), %s, %.0f m off the line at most" % [
			whose, "" if wrong == "" else " (%s)" % wrong, s["steps"], s["low"], s["high"], s["dry"], rad_to_deg(acos(clampf(s["up"], -1.0, 1.0))), s["off"], s["off_at"], "aground" if s["aground"] else "never aground", s["side"]])


# --- between the machines ---

@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3) -> void:
	if what == "board" or what == "ride":
		_stand(at)
		await _wait(1.2)
		if what == "ride":
			me._ride()
		else:
			me._use()
	elif what == "watch":
		v = me.vehicle
		if v == null:
			print("BOATSLOPE guest FAIL: not in the boat")
			return
		_watch(true)
	elif what == "drive":
		var done := await _trip()
		guest_finished.rpc_id(1, done)
	elif what == "report":
		watching = false
		if v != null:
			seen["at"] = v.global_position
			print("BOATSLOPE guest: %s; predicting %s, replies %s" % [seen, v.predicting, v.predict_stats])
			guest_state.rpc_id(1, seen)
	elif what == "end":
		print("BOATSLOPE guest: done")
		await _wait(0.3)
		get_tree().quit(0)


@rpc("any_peer", "call_remote", "reliable")
func guest_finished(done: Array) -> void:
	guest_done = done


@rpc("any_peer", "call_remote", "reliable")
func guest_state(s: Dictionary) -> void:
	guest_seen = s


func _stand(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at


func _say(ok: bool, what: String) -> void:
	print("BOATSLOPE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	print("BOATSLOPE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
