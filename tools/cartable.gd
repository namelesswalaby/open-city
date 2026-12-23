extends Node
## Development tool (pool P45): every car, one table.
##     -- --port=24601 --host --cartable                 every car (headless; with --fixed-fps 60 it runs faster than real time)
##     -- --port=24601 --host --cartable=sedan,van       only those
##     -- --port=24601 --host --cartable=example_car:kestrel   a mod's car, by its whole id (with
##                                                       sedan beside it, to compare)
##     --cartable-break=same   gives the van every number of the sedan before it is driven: C2 must FAIL
##     --cartable-break=driver every driver's model is a file that is not there, so nobody is seen at
##                             the wheel of a car whose file names a driver: C1 must FAIL
## A car is every file in mods/base/vehicles/ that has wheels and is not a bike, a tank, a boat or an
## aircraft. Each is spawned on the airport runway (level, 976 m by 46 m), the player gets in, and a
## script works the same controls a keyboard has (player.auto_drive), on a fresh car for each run:
##     accel    flat out down the runway for 780 m: the time to 20 m/s, the most it reached, and the
##              top speed it is heading for (v + a / k, with k from a straight line fitted to the
##              acceleration against the speed over the run's second half: the engine pushes the
##              same at every speed and the air's drag grows with it)
##     brake    up to 20 m/s, then the brakes full on, wheels straight: metres and seconds to a stop
##     skidpad  full lock to the left, the speed raised 0.6 m/s every second: the most sideways pull
##              it holds (speed x turn rate, over half a second), in g, and the most it leans
##     lap      a circuit drawn on the runway: an 856 m straight with a slalom of six 24 m swings
##              in it, a hairpin 24 m across, the straight back with a chicane, and a second hairpin
##              to the line (892 points 2 m apart, about 1.8 km; a flying start from 30 m back). The driver steers at a point ahead and takes each bend at the speed this
##              car's own skidpad and brakes allow (0.8 of each), braking for it in time
## From the data, not driven: mass, where the weight sits, the side knock that rolls it over
## ("crash_roll"), the knock that starts to hurt it, health, and how many 15 m/s hits into a wall
## wreck it ((15 - crash_from) x crash_damage x armour's crash share, into health).
## Prints the table (CARTABLE lines), then the pairs that feel the same: every driven figure
## (top speed, 0 to 20, braking, grip, lap) within SAME (6%) of each other's. Verdicts:
##     C1 every car is spawned, finishes every run, and is never wrecked or on its side
##     C2 no two cars feel the same (above), so every car can be told from the others by the table
##     C3 every car reaches 20 m/s inside 15 s and stops from 20 m/s inside 40 m
## Ends CARTABLE: PASS (n verdicts) or CARTABLE: FAIL (n): which.

const RUNWAY_Z := -400.0
const RUNWAY_WEST := 1262.0
const RUNWAY_EAST := 2238.0
const SAME := 0.06
const SKIP_KEYS := ["flight", "boat", "bike", "tank"]

var main: Node
var me: Node3D
var car: Node3D
var _dt := 1.0 / 60.0
var _verdicts := 0
var _failed: Array = []
var _rows: Array = []
var _break := ""


func run(m: Node, which: String) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--cartable-break="):
			_break = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Rules.set_value("base:time_of_day", 13.0)
	me = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 30.0))
	await _wait(3.0)
	var cars := _cars()
	if which != "":
		cars = cars.filter(func(c): return Array(which.split(",", false)).has(c))
		for c in which.split(",", false):      # a mod's car, named by its whole id, if it is a car
			if c.contains(":") and Mods.defs.get(c, {}).has("engine_force"):
				cars.append(c)
			elif c.contains(":"):
				print("CARTABLE %s: no such car (Mods.defs has no %s with an engine_force)" % [c, c])
	if _break == "driver":      # every car's driver is a model that is not there: C1 must FAIL for a car that names one
		print("CARTABLE break: every driver's model is a file that is not there")
		for c in cars:
			if Mods.defs.get(_id(c), {}).get("driver") is Dictionary:
				Mods.defs[_id(c)]["driver"]["model"] = "base:models/no_such_driver.glb"
	if _break == "same" and Mods.defs.has("base:van") and Mods.defs.has("base:sedan"):
		var sedan: Dictionary = Mods.defs["base:sedan"]
		for key in ["mass", "center_of_mass", "engine_force", "brake", "max_steer", "grip", "wheel_radius", "wheel_base", "track", "suspension_stiffness"]:
			if sedan.has(key):
				Mods.defs["base:van"][key] = sedan[key]
			else:
				Mods.defs["base:van"].erase(key)
		print("CARTABLE break: the van is given the sedan's numbers")
	var whole := true
	for name in cars:
		var row := {"car": name}
		var ok := await _accel(name, row) and await _brake(name, row) and await _skidpad(name, row) and await _lap(name, row)
		_from_data(name, row)
		row["ok"] = ok
		whole = whole and ok
		_rows.append(row)
		print("CARTABLE row: %s" % _line(row))
	_table()
	_verdict("C1 every car (%d) spawned, finished every run, never wrecked or on its side" % cars.size(), whole and cars.size() > 0)
	var same := _same_pairs()
	_verdict("C2 no two cars feel the same (within %d%% on top speed, 0 to 20, braking, grip and lap): %s" % [roundi(SAME * 100), "none" if same.is_empty() else ", ".join(same)], same.is_empty())
	var slow: Array = []
	for row in _rows:
		if float(row.get("t20", 99.0)) > 15.0 or float(row.get("stop_m", 99.0)) > 40.0:
			slow.append(row["car"])
	_verdict("C3 every car reaches 20 m/s inside 15 s and stops from 20 m/s inside 40 m: %s" % ("all" if slow.is_empty() else "not " + ", ".join(slow)), slow.is_empty())
	if _failed.is_empty():
		print("CARTABLE: PASS (%d verdicts)" % _verdicts)
	else:
		print("CARTABLE: FAIL (%d): %s" % [_failed.size(), ", ".join(_failed)])
	main.quit_quietly()


## Every wheeled car among the base game's vehicles.
func _cars() -> Array:
	var out: Array = []
	var files := DirAccess.get_files_at("res://mods/base/vehicles")
	for f in files:
		if not f.ends_with(".json"):
			continue
		var name := f.get_basename()
		var def: Dictionary = Mods.defs.get("base:" + name, {})
		if def.is_empty() or not def.has("engine_force"):
			continue
		var skip := false
		for key in SKIP_KEYS:
			skip = skip or def.has(key)
		if not skip:
			out.append(name)
	out.sort()
	return out


## A fresh car at the runway's east end, nose to the west (or where asked), the player at the wheel.
func _board(name: String, where: Vector3 = Vector3(RUNWAY_EAST - 40.0, 0.0, RUNWAY_Z), yaw: float = -PI * 0.5) -> bool:
	await _put_away()
	if main.combat.is_dead(me.peer_id):      # (the run says so, rather than driving a car nobody is in)
		print("CARTABLE %s: the player is dead before the run" % name)
		return false
	me.position = main.ground(Vector3(where.x + 15.0, 1.0, where.z + 20.0))
	await _wait(0.5)
	var at: Vector3 = main.ground(Vector3(where.x, 0.8, where.z))
	main.rpc_id(1, "request_spawn", _id(name), Transform3D(Basis(Vector3.UP, yaw), at))
	await _wait(3.0)
	car = main.find_entity(_id(name), at, 6.0)
	if car == null:
		print("CARTABLE %s: could not be spawned" % name)
		return false
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != car:
		print("CARTABLE %s: the player could not get in" % name)
		return false
	# A car whose file names a driver shows one at the wheel (a mod's car may name another mod's
	# model, "base:models/driver.glb": core/mod_guard.gd model_file).
	if Mods.defs.get(_id(name), {}).get("driver") is Dictionary and not is_instance_valid(car.get("_driver")):
		print("CARTABLE %s: its file names a driver, and nobody is seen at the wheel" % name)
		return false
	return true


func _put_away() -> void:
	# Brought to a stop before the player gets out: a run ends at speed (the lap's flying finish), and
	# a player stepping out of a rolling car is run over by it (item 825: the bus ran its driver over
	# at 12.9 m/s after its lap, the player came back at the spawn, and the county cruiser, the next
	# car, was freed under the script)
	var stopping := 0.0
	while is_instance_valid(car) and car.driver_id != 0 and car.linear_velocity.length() > 0.5 and stopping < 10.0:
		me.auto_drive = Vector3(0.0, 0.0, 1.0)
		await get_tree().physics_frame
		stopping += _dt
	me.auto_drive = null
	if is_instance_valid(car):
		if car.driver_id != 0:
			car.rpc_id(1, "request_exit")
			await _wait(0.5)
		main.rpc_id(1, "request_remove", str(car.name))
		await _wait(0.5)
		if is_instance_valid(car):
			car.queue_free()
	car = null
	await _wait(0.3)


func _healthy() -> bool:
	return is_instance_valid(car) and not car.wrecked and car.global_basis.y.y > 0.5


func _speed() -> float:
	if not is_instance_valid(car):      # (freed during the frame just waited: the run's loop ends on _healthy())
		return 0.0
	return car.linear_velocity.dot(-car.global_basis.z) if false else Vector2(car.linear_velocity.x, car.linear_velocity.z).length()


func _heading() -> float:
	if not is_instance_valid(car):
		return 0.0
	return atan2(car.global_basis.z.x, car.global_basis.z.z)


## Steering that holds the runway's centre line going west (or east).
func _hold_line(west: bool, z: float) -> float:
	var want := -PI * 0.5 if west else PI * 0.5
	var off := (car.global_position.z - z) * (1.0 if west else -1.0)
	return clampf(wrapf(want - _heading(), -PI, PI) * 2.0 - off * 0.05, -1.0, 1.0)


func _accel(name: String, row: Dictionary) -> bool:
	if not await _board(name):
		return false
	var from: Vector3 = car.global_position
	var took := 0.0
	var t20 := -1.0
	var top := 0.0
	var samples: Array = []           # [speed, acceleration] every 0.25 s
	var last_v := 0.0
	var last_t := 0.0
	while from.x - car.global_position.x < 780.0 and took < 90.0 and _healthy():
		me.auto_drive = Vector3(1.0, _hold_line(true, RUNWAY_Z), 0.0)
		await get_tree().physics_frame
		took += _dt
		var v := _speed()
		top = maxf(top, v)
		if t20 < 0.0 and v >= 20.0:
			t20 = took
		if took - last_t >= 0.25:
			samples.append([(v + last_v) * 0.5, (v - last_v) / (took - last_t)])
			last_v = v
			last_t = took
	if not _healthy():
		print("CARTABLE %s accel: wrecked or over" % name)
		return false
	row["t20"] = t20 if t20 > 0.0 else 99.0
	row["reached"] = top
	row["top"] = _terminal(samples, top)
	row["accel_s"] = took
	return true


## The speed it is heading for: a = a0 - k v fitted over the second half of the run.
func _terminal(samples: Array, top: float) -> float:
	var half := samples.slice(samples.size() / 2)
	if half.size() < 4:
		return top
	var n := float(half.size())
	var sx := 0.0
	var sy := 0.0
	var sxx := 0.0
	var sxy := 0.0
	for s in half:
		sx += s[0]
		sy += s[1]
		sxx += s[0] * s[0]
		sxy += s[0] * s[1]
	var den := n * sxx - sx * sx
	if absf(den) < 0.0001:
		return top
	var slope := (n * sxy - sx * sy) / den
	var cut := (sy - slope * sx) / n
	if slope >= -0.0001:
		return top
	return maxf(top, -cut / slope)


func _brake(name: String, row: Dictionary) -> bool:
	if not await _board(name):
		return false
	var took := 0.0
	while _speed() < 20.0 and took < 30.0 and _healthy():
		me.auto_drive = Vector3(1.0, _hold_line(true, RUNWAY_Z), 0.0)
		await get_tree().physics_frame
		took += _dt
	if not _healthy() or _speed() < 20.0:
		print("CARTABLE %s brake: never reached 20 m/s" % name)
		row["stop_m"] = 99.0
		row["stop_s"] = 99.0
		return _healthy()
	var from: Vector3 = car.global_position
	took = 0.0
	var drift := 0.0
	while _speed() > 0.2 and took < 20.0 and _healthy():
		me.auto_drive = Vector3(0.0, 0.0, 1.0)
		await get_tree().physics_frame
		took += _dt
		drift = maxf(drift, absf(car.global_position.z - from.z))
	row["stop_m"] = Vector2(car.global_position.x - from.x, car.global_position.z - from.z).length()
	row["stop_s"] = took
	row["stop_drift"] = drift
	return _healthy()


func _skidpad(name: String, row: Dictionary) -> bool:
	if not await _board(name, Vector3(RUNWAY_EAST - 120.0, 0.0, RUNWAY_Z + 8.0)):
		return false
	var took := 0.0
	var want := 3.0
	var best := 0.0
	var best_v := 0.0
	var lean := 0.0
	var last_h := _heading()
	var turns: Array = []             # yaw rate each frame, the last half second
	var centre: Vector3 = car.global_position
	var far := 0.0
	while took < 30.0 and _healthy():
		want = 3.0 + took * 0.6
		var v := _speed()
		var throttle := clampf((want - v) * 0.6, 0.0, 1.0)
		me.auto_drive = Vector3(throttle, 1.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		var h := _heading()
		turns.append(wrapf(h - last_h, -PI, PI) / _dt)
		last_h = h
		if turns.size() > 30:
			turns.pop_front()
		var rate := 0.0
		for t in turns:
			rate += t
		rate /= float(turns.size())
		if took > 2.0:
			var pull := absf(rate) * _speed()
			if pull > best:
				best = pull
				best_v = _speed()
		lean = maxf(lean, rad_to_deg(acos(clampf(car.global_basis.y.y, -1.0, 1.0))))
		far = maxf(far, car.global_position.distance_to(centre))
		if far > 60.0:               # it has slid off its circle: what it held is in best
			break
	row["grip_g"] = best / 9.8
	row["grip_at"] = best_v
	row["lean"] = lean
	return _healthy()


## The circuit, as points every 2 m: west along z = -412, the slalom, a hairpin to the north side,
## east along z = -388 with a chicane, and a hairpin back to the line.
func _circuit() -> PackedVector3Array:
	var pts := PackedVector3Array()
	var e := RUNWAY_EAST - 60.0
	var w := RUNWAY_WEST + 60.0
	var south := RUNWAY_Z - 12.0
	var north := RUNWAY_Z + 12.0
	var x := e
	while x > w:
		var z := south
		var into := e - x
		if into > 200.0 and into < 344.0:          # the slalom: six 24 m swings, 6 m either side
			z = south + 6.0 * sin((into - 200.0) / 24.0 * PI)
		pts.append(Vector3(x, 0, z))
		x -= 2.0
	for i in range(1, 19):                         # the hairpin round to the north side, 12 m across
		pts.append(Vector3(w - 12.0 * sin(PI * float(i) / 19.0), 0, RUNWAY_Z - 12.0 * cos(PI * float(i) / 19.0)))
	x = w
	while x < e:
		var z := north
		var into := x - w
		if into > 300.0 and into < 380.0:          # the chicane: across to the middle and back
			z = north - 10.0 * sin((into - 300.0) / 80.0 * PI)
		pts.append(Vector3(x, 0, z))
		x += 2.0
	for i in range(1, 19):
		pts.append(Vector3(e + 12.0 * sin(PI * float(i) / 19.0), 0, RUNWAY_Z + 12.0 * cos(PI * float(i) / 19.0)))
	return pts


func _lap(name: String, row: Dictionary) -> bool:
	var pts := _circuit()
	var n := pts.size()
	var length := 0.0
	for i in n:
		length += pts[i].distance_to(pts[(i + 1) % n])
	# The speed each point can be taken at: this car's own grip and brakes, 0.8 of each.
	var lat := maxf(2.0, float(row.get("grip_g", 0.5)) * 9.8 * 0.8)
	var decel := maxf(2.0, 400.0 / maxf(2.0 * float(row.get("stop_m", 40.0)), 1.0) * 0.8)
	var limit := PackedFloat32Array()
	limit.resize(n)
	for i in n:
		var a := pts[(i - 3 + n) % n]
		var b := pts[i]
		var c := pts[(i + 3) % n]
		var turn := absf(wrapf(atan2(c.x - b.x, c.z - b.z) - atan2(b.x - a.x, b.z - a.z), -PI, PI))
		var radius := 1000.0 if turn < 0.0005 else a.distance_to(c) / turn
		limit[i] = minf(80.0, sqrt(lat * radius))
	for pass_i in 2:                               # braking for what is ahead, all the way round
		for i in range(n - 1, -1, -1):
			var nxt := limit[(i + 1) % n]
			var d := pts[i].distance_to(pts[(i + 1) % n])
			limit[i] = minf(limit[i], sqrt(nxt * nxt + 2.0 * decel * d))
	if not await _board(name, pts[0] + Vector3(30.0, 0, 0)):
		return false
	var took := 0.0
	var at := 0
	var wide := 0.0
	var started := -1.0
	while took < 240.0 and _healthy():
		var p: Vector3 = car.global_position
		var next_at := at
		var best := 1.0e9
		for k in range(0, 40):                     # the nearest point, looking ahead from the last
			var j := (at + k) % n
			var d := Vector2(pts[j].x - p.x, pts[j].z - p.z).length()
			if d < best:
				best = d
				next_at = j
		if next_at < at and at > n - 40:          # round past the line
			if started >= 0.0:
				break
		if started < 0.0 and next_at >= 1 and at == 0 and next_at < 40:
			started = took
		at = next_at
		if started >= 0.0:
			wide = maxf(wide, best)
		var v := _speed()
		var ahead := clampf(v * 0.5, 5.0, 18.0)
		var j2 := (at + int(ahead / 2.0)) % n
		var aim: Vector3 = pts[j2]
		var want := atan2(aim.x - p.x, aim.z - p.z)
		var steer := clampf(wrapf(want - _heading(), -PI, PI) * 2.5, -1.0, 1.0)
		var target := limit[at]
		var throttle := clampf((target - v) * 0.5, 0.0, 1.0)
		var brakes := clampf((v - target) * 0.4, 0.0, 1.0)
		if started < 0.0:                          # the run up to the line, from 30 m back: flat out
			throttle = 1.0
			brakes = 0.0
		me.auto_drive = Vector3(throttle, steer, brakes)
		await get_tree().physics_frame
		took += _dt
	if not _healthy() or started < 0.0 or took >= 240.0:
		print("CARTABLE %s lap: did not get round (%.0f s, point %d of %d, %s)" % [name, took, at, n,
			"gone" if not is_instance_valid(car) else ("wrecked" if car.wrecked else "upright %.2f" % car.global_basis.y.y)])
		row["lap"] = 999.0
		return false
	row["lap"] = took - started
	row["lap_wide"] = wide
	row["lap_m"] = length
	return true


## A car's id: a name with a colon is a mod's car as it is ("example_car:kestrel"), else the base game's.
func _id(name: String) -> String:
	return name if name.contains(":") else "base:" + name


func _from_data(name: String, row: Dictionary) -> void:
	var def: Dictionary = Mods.defs.get(_id(name), {})
	row["mass"] = float(def.get("mass", 1100.0))
	var com: Array = def.get("center_of_mass", [0, 0, 0])
	row["com_y"] = float(com[1]) if com.size() > 1 else 0.0
	var roll: Dictionary = def.get("crash_roll", {}) if def.get("crash_roll") is Dictionary else {}
	row["roll_from"] = float(roll.get("from", 0.0)) if not roll.is_empty() else -1.0
	row["health"] = float(def.get("health", 300.0))
	row["hurt_from"] = float(def.get("crash_from", 3.5))
	var per := float(def.get("crash_damage", 12.0))
	var arm: Dictionary = def.get("armour", {}) if def.get("armour") is Dictionary else {}
	var hit := maxf(0.0, 15.0 - row["hurt_from"]) * per * float(arm.get("crash", 1.0))
	row["hits15"] = ceili(row["health"] / hit) if hit > 0.0 else 999
	row["power"] = float(def.get("engine_force", 3000.0)) / row["mass"]


func _line(r: Dictionary) -> String:
	return "%-11s top %5.1f m/s (reached %4.1f)  0-20 %5.1f s  stop from 20: %5.1f m %4.1f s  grip %4.2f g at %4.1f m/s, leans %4.1f deg  lap %6.1f s  mass %5.0f kg  roll knock %4.1f m/s  health %4.0f, hurt over %3.1f m/s, %d hits at 15 m/s" % [
		r["car"], r.get("top", 0.0), r.get("reached", 0.0), r.get("t20", 99.0), r.get("stop_m", 99.0), r.get("stop_s", 99.0),
		r.get("grip_g", 0.0), r.get("grip_at", 0.0), r.get("lean", 0.0), r.get("lap", 999.0), r.get("mass", 0.0),
		r.get("roll_from", -1.0), r.get("health", 0.0), r.get("hurt_from", 0.0), r.get("hits15", 0)]


func _table() -> void:
	print("CARTABLE | car | top m/s | 0-20 s | stop m | grip g | lean deg | lap s | mass kg | roll knock m/s | health | hits at 15 |")
	for r in _rows:
		print("CARTABLE | %s | %.1f | %.1f | %.1f | %.2f | %.1f | %.1f | %.0f | %.1f | %.0f | %d |" % [
			r["car"], r.get("top", 0.0), r.get("t20", 99.0), r.get("stop_m", 99.0), r.get("grip_g", 0.0), r.get("lean", 0.0),
			r.get("lap", 999.0), r.get("mass", 0.0), r.get("roll_from", -1.0), r.get("health", 0.0), r.get("hits15", 0)])


const SPI_PAIR := ["borg_220", "spi_car"]
const TRIM_PAIR := ["ridgeback", "ridgeback_trail"]
const SPI_LOOKS := ["id", "_about", "name", "color", "engine_outside", "lights", "map_mark", "no_ambient", "siren", "siren_second", "siren_reach", "siren_gain_db", "road_fx", "sound_pitch", "sounds"]


## True when the SPI car's definition equals the Borg's in everything but looks, sirens and lamps.
func _spi_is_borg() -> bool:
	var borg: Dictionary = Mods.defs.get("base:borg_220", {})
	var spi: Dictionary = Mods.defs.get("base:spi_car", {})
	if borg.is_empty() or spi.is_empty():
		return false
	for k in borg:
		if SPI_LOOKS.has(k):
			continue
		if not spi.has(k) or spi[k] != borg[k]:
			print("CARTABLE spi differs in ", k)
			return false
	for k in spi:
		if not SPI_LOOKS.has(k) and not borg.has(k):
			print("CARTABLE spi extra ", k)
			return false
	return true


func _same_pairs() -> Array:
	var out: Array = []
	var keys := ["top", "t20", "stop_m", "grip_g", "lap"]
	for i in _rows.size():
		for j in range(i + 1, _rows.size()):
			var a: Dictionary = _rows[i]
			var b: Dictionary = _rows[j]
			var alike := true
			for k in keys:
				var x := float(a.get(k, 0.0))
				var y := float(b.get(k, 0.0))
				alike = alike and absf(x - y) <= SAME * maxf(absf(x), absf(y))
			if SPI_PAIR.has(a["car"]) and SPI_PAIR.has(b["car"]):
				# the SPI car is declared an unmarked Borg 220: its driving data must be the Borg's
				# (not the noisy lap figures), and then the pair is allowed to feel the same
				if not _spi_is_borg():
					out.append("%s and %s (SPI's driving data differs from the Borg's)" % [a["car"], b["car"]])
				continue
			if TRIM_PAIR.has(a["car"]) and TRIM_PAIR.has(b["car"]):
				continue  # the Trail is declared a trim of the Ridgeback: same drive, other paint, mass and wheels
			if alike:
				out.append("%s and %s" % [a["car"], b["car"]])
	return out


func _verdict(what: String, ok: bool) -> void:
	_verdicts += 1
	if not ok:
		_failed.append(what.get_slice(" ", 0))
	print("CARTABLE %s: %s" % ["ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
