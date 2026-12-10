extends Node
## Check: the train meets things (core/trains.gd, "the train meets things"; DEVLOG, Iteration
## 228, the metro, Part 4, Part 6 and Part 7's L7). On the lines tool's map (tools/lines.gd: a
## 1.48 km line, open, a deck, open, then 500 m under the town with a station 240 m in). Both copies:
##     -- --host --meets --port=24611
##     -- --join=127.0.0.1 --meets --port=24611
## Verdicts (the host's):
##   person    a pedestrian on the rails 35 m ahead of a train at 22 m/s (in the box, 20 m in
##             from the portal): struck at 20 m/s or more, killed, and thrown at least 5 m from
##             where they stood, inside 4 s
##   sedan     a sedan across the rails 35 m ahead of a train at speed (on the open, 700 m along): struck, harmed, thrown clear of
##             the track (its middle 2.5 m or more off the track's middle, or 15 m from where it
##             stood); the train neither held nor a hundredth of a second later than before
##   side      a sedan sent at 14 m/s into the side of a passing train: it takes harm; the
##             train's cars stay where the clock puts them (within 1 mm, every step), unheld
##   doors     the host's player standing in a doorway as the doors would shut: the train is held,
##             after `door_hold` (4 s, within 0.4) the player is moved off the doorway, and the train goes
##   plough    a tank parked on the rails under the town: the train that meets it stops short, is
##             held, shoves after `patience`, clears the tank `clear_after` later; no train is ever
##             held longer than patience plus clear_after (28 s, plus a step)
##   stranded  over the 200 s from the tank's parking, at the station and at each end, each way, no
##             gap between trains is longer than three headways
##   guest     the guest's trains, watched through the hold and the going, within 0.5 m of the
##             host's at the same instant; the tank was there on the guest and is gone there too
## Made fault: --lines-break=patience (the host): a train held by the tank never ploughs; plough
## and stranded FAIL. Ends with MEETS: PASS or MEETS: FAIL.

const NAME := "tool_line"
const STATION := "tool_station"
const VERDICTS := 7
const WATCH := 200.0               # seconds watched from the tank's parking
const TANK_AT := 1100.0            # metres along: under the town, between the portal (980) and the station (1220)
const BAR := 0.5

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var host_rows: Array = []          # [unix, n, the first car's place] (the host, while the tank is watched)
var guest_rows: Array = []
var guest_info: Dictionary = {}
var watching := false              # (both: sample the cars)
var _sample_in := 0


func _ready() -> void:
	name = "MeetsCheck"           # (the same path on both machines)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	if trains.circuits.is_empty():
		print("MEETS: FAIL (no line came up)")
		get_tree().quit()
		return
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _physics_process(_delta: float) -> void:
	if not watching or trains == null or trains.circuits.is_empty():
		return
	_sample_in -= 1
	if _sample_in > 0:
		return
	_sample_in = 3
	var c: Dictionary = trains.circuits[NAME]
	var rows: Array = host_rows if multiplayer.is_server() else guest_rows
	for n in int(c["n"]):
		rows.append([trains.posed_unix, n, trains.car_transform(NAME, trains.train_at(NAME, n, trains.posed_t), 0).origin])


# --- the host ---

func _host() -> void:
	var c: Dictionary = trains.circuits[NAME]
	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
	print("MEETS: a circuit of %.1f s, %d trains %.1f s apart; the guest %s" % [c["period"], c["n"], c["headway"], "is in" if not multiplayer.get_peers().is_empty() else "never came"])
	await _person(c)
	await _sedan(c)
	await _side(c)
	await _doors(c)
	await _plough(c)
	_finish()


## The next train at full speed whose front is `lead` metres short of a place on the open
## line (metres along): [n, at, the front's metres along, dir], or [] when none comes in the
## time. The host stands 25 m off the place first and waits for its land: solid ground is
## built only near a player (the first runs, made from 500 m off, dropped a person through
## to y -5.2, under the train, with no ground there yet).
func _runner(c: Dictionary, place: float, lead: float, most: float) -> Array:
	var p: Vector3 = trains.track_point(NAME, "out", place)
	_stand(main.local_player(), main.ground(Vector3(p.x, 0.5, p.z)) + _right_of("out", place) * 25.0)
	await _wait(4.0)
	var t := 0.0
	while t < most:
		for n in int(c["n"]):
			var at: Dictionary = trains.train_at(NAME, n)
			if absf(float(at["v"])) < 21.9 or trains.meets.has("%s/%d" % [NAME, n]):
				continue
			var dir := signf(float(at["v"]))
			var front := float(at["x"]) + dir * float(c["h"])
			if absf((place - front) * dir - lead) < 0.6:
				return [n, at, front, dir]
		await get_tree().physics_frame
		t += 1.0 / 60.0
	return []


## Item 409: whether, for a train on either leg either way met as _side meets it at `place`, the land
## where the sedan is put and half way in from there is within 1 m of the rails' height, on the open.
func _level_beside(c: Dictionary, place: float) -> bool:
	for leg: String in ["out", "back"]:
		for dir: float in [1.0, -1.0]:
			var x := place - dir * (60.0 + float(c["h"])) + dir * 22.0 * (SETTLE + 0.9)
			if trains.lines.lie_at(NAME, x) == "under":
				return false
			var rail: Vector3 = trains.track_point(NAME, leg, x)
			var out := _right_of(leg, x) * (1.0 if leg == "out" else -1.0)
			for k: float in [3.5, 7.0]:
				var q := rail + out * k
				if absf(main.ground(Vector3(q.x, 0.0, q.z)).y - rail.y) > 1.0:
					return false
	return true


func _right_of(leg: String, x: float) -> Vector3:
	var a: Vector3 = trains.track_point(NAME, leg, x)
	var b: Vector3 = trains.track_point(NAME, leg, x + 1.0)
	return (b - a).normalized().cross(Vector3.UP).normalized()


func _person(c: Dictionary) -> void:
	# (in the box under the town, 20 m in from the portal: the open line's land would not hold a
	# person in three runs (they fell 13 m, to y -5.2, under the train: in the DEVLOG); the
	# box's floor does, and a train coming in on the out leg is still at full speed there)
	var r := await _runner(c, 1000.0, 35.0, 150.0)
	if r.is_empty():
		_verdict("person", false, "no train ran at speed on the open in 120 s")
		return
	var at: Dictionary = r[1]
	var spot_x: float = float(r[2]) + float(r[3]) * 35.0
	var spot: Vector3 = trains.track_point(NAME, at["leg"], spot_x) + Vector3.UP * 1.0     # (made 0.05 m up, half of them was under the floor and they fell through it, in four runs)
	var before: Dictionary = trains.meet_stats.duplicate()
	# (its path is the spot itself: one made from the menu with no path wanders 8 m about, and walked off the rails in the first run)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot, spot]})
	if p == null:
		_verdict("person", false, "no pedestrian could be made")
		return
	var t := 0.0
	var form: Dictionary = trains.lines.list[NAME]["form"]
	var hit_v := -1.0
	while t < 4.0 and is_instance_valid(p) and not bool(p.get("dead")):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if hit_v < 0.0 and int(trains.meet_stats["killed"]) > int(before["killed"]):
			hit_v = absf(float(trains.train_at(NAME, r[0])["v"]))
		if OS.get_cmdline_user_args().has("--meets-probe"):
			var a: Dictionary = trains.train_at(NAME, r[0])
			var fx := float(a["x"]) + float(r[3]) * float(c["h"])
			var found: Array = trains._ahead(NAME, a, c, float(r[3]), form)
			var front: Vector3 = trains.track_point(NAME, a["leg"], fx)
			if p.global_position.distance_to(front) < 15.0:
				print("PROBE t %.2f front %s ped %s found %s" % [t, front, p.global_position, str(found.map(func(f): return [str(f[0].name), snappedf(f[1], 0.01)]))])
	await _wait(0.6)
	var dead: bool = is_instance_valid(p) and bool(p.get("dead"))
	var moved: float = p.global_position.distance_to(spot) if is_instance_valid(p) else -1.0
	var killed: int = int(trains.meet_stats["killed"]) - int(before["killed"])
	_verdict("person", dead and moved >= 5.0 and killed >= 1 and hit_v >= 20.0, "train %d at %.1f m/s, a pedestrian 35 m ahead on its rails (%s), struck at %.1f m/s (20): struck %d, killed %d, dead %s, thrown %.1f m from where they stood (5), %.2f s after being made" % [
		r[0], absf(float(at["v"])), at["leg"], hit_v, int(trains.meet_stats["struck"]) - int(before["struck"]), killed, dead, moved, t])
	if is_instance_valid(p):
		p.queue_free()


func _sedan(c: Dictionary) -> void:
	var r := await _runner(c, 700.0, 35.0, 150.0)
	if r.is_empty():
		_verdict("sedan", false, "no train ran at speed on the open in 120 s")
		return
	var n: int = r[0]
	var at: Dictionary = r[1]
	var spot_x: float = float(r[2]) + float(r[3]) * 35.0
	var spot: Vector3 = trains.track_point(NAME, at["leg"], spot_x) + Vector3.UP * 0.3
	var right := _right_of(at["leg"], spot_x)
	var late_before: Array = trains._late_of(NAME, n).duplicate()
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(right, Vector3.UP), spot)})
	if car == null:
		_verdict("sedan", false, "no sedan could be made")
		return
	await get_tree().physics_frame
	var health0 := float(car.get("health"))
	var held := false
	var t := 0.0
	while t < 5.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		held = held or trains.meets.has("%s/%d" % [NAME, n])
	var late_after: Array = trains._late_of(NAME, n)
	var off := INF
	var went := 0.0
	var harm := 0.0
	if is_instance_valid(car):
		went = car.global_position.distance_to(spot)
		var near: Dictionary = trains.lines.nearest(NAME, car.global_position.x, car.global_position.z)
		off = absf(float(near["off"]) - trains.offset_at(c, at["leg"], float(near["along"])))
		harm = health0 - float(car.get("health"))
	var clear := off >= 2.5 or went >= 15.0
	var not_late: bool = absf(float(late_after[0]) - float(late_before[0])) < 0.01 and float(late_after[1]) < 0.0
	_verdict("sedan", clear and harm > 0.0 and not held and not_late, "train %d at %.1f m/s, a sedan across its rails 35 m ahead: harm %.0f; %.1f m off the track's middle (2.5), %.1f m from where it stood (15); held %s; late %.2f s before, %.2f s after (held since %.1f)" % [
		n, absf(float(at["v"])), harm, off, went, held, late_before[0], late_after[0], late_after[1]])
	if is_instance_valid(car):
		car.queue_free()


const SETTLE := 1.1                # s the side's sedan stands before it is sent at the train (item 409)
func _side(c: Dictionary) -> void:
	# Item 409: the place, the first of these where the land 3.5 and 7 m out from the rails, on the side the sedan
	# is put (either leg, the train either way), lies level with them: at 800 the line came to run in a cutting,
	# 3.4 m under the land, and the sedan stood on its lip and never reached the train (red at every sweep
	# since 2026-12-08 but three).
	var place := -1.0
	for p: float in [800.0, 700.0, 900.0, 600.0, 1000.0, 500.0, 1200.0, 400.0]:
		if _level_beside(c, p):
			place = p
			break
	if place < 0.0:
		_verdict("side", false, "no place on the open where the land beside the rails is level with them")
		return
	print("MEETS side: at %.0f m along" % place)
	var r := await _runner(c, place, 60.0, 150.0)
	if r.is_empty():
		_verdict("side", false, "no train ran at speed on the open in 120 s")
		return
	var n: int = r[0]
	var at: Dictionary = r[1]
	var dir: float = r[3]
	var v := absf(float(at["v"]))
	# Where the middle car will be in 2.0 s (SETTLE + 0.9); the sedan 7 m out from the track on the side away from the other track.
	var meet_x := float(at["x"]) + dir * v * (SETTLE + 0.9)
	var out := _right_of(at["leg"], meet_x) * (1.0 if at["leg"] == "out" else -1.0)
	var spot: Vector3 = trains.track_point(NAME, at["leg"], meet_x) + out * 7.0
	spot = main.ground(Vector3(spot.x, 0.3, spot.z))          # (y: this far over the ground)
	var by: Vector3 = trains.track_point(NAME, at["leg"], meet_x) + out * 30.0
	_stand(main.local_player(), main.ground(Vector3(by.x, 0.5, by.z)))
	var late_before: Array = trains._late_of(NAME, n).duplicate()
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-out, Vector3.UP), spot)})
	if car == null:
		_verdict("side", false, "no sedan could be made")
		return
	# (item 409: a car just put down is not hurt for its first 60 steps, core/vehicle.gd SETTLE_STEPS, and the
	# train came 0.3 to 0.9 s after it was made: the side's few passes were luck. It stands SETTLE s first.)
	for _i in int(SETTLE * 60.0):
		await get_tree().physics_frame
	var health0 := float(car.get("health"))
	var key := "%s/%d" % [NAME, n]
	var worst := 0.0
	var looks := 0
	var held := false
	var t := 0.0
	var touched := false
	while t < 3.0:
		if t < 0.5 and is_instance_valid(car):
			car.linear_velocity = -out * 14.0 + Vector3(0, car.linear_velocity.y, 0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		held = held or trains.meets.has(key)
		if trains.shown.has(key):
			var at_now: Dictionary = trains.train_at(NAME, n, trains.posed_t)
			for k in trains.shown[key].size():
				var body: Node3D = trains.shown[key][k]
				worst = maxf(worst, body.global_position.distance_to(trains.car_transform(NAME, at_now, k).origin))
				looks += 1
		if is_instance_valid(car) and float(car.get("health")) < health0:
			touched = true
	var harm := health0 - float(car.get("health")) if is_instance_valid(car) else 0.0
	var late_after: Array = trains._late_of(NAME, n)
	var not_late: bool = absf(float(late_after[0]) - float(late_before[0])) < 0.01 and float(late_after[1]) < 0.0
	var rail: Vector3 = trains.track_point(NAME, at["leg"], meet_x)
	print("MEETS side: the sedan put at %s, the rail beside it at %s; it ended at %s" % [str(spot.snapped(Vector3.ONE * 0.1)), str(rail.snapped(Vector3.ONE * 0.1)), str(car.global_position.snapped(Vector3.ONE * 0.1)) if is_instance_valid(car) else "gone"])
	_verdict("side", harm > 0.0 and looks > 60 and worst < 0.001 and not held and not_late, "train %d at %.1f m/s, a sedan sent at 14 m/s into its side: harm %.0f (touched %s); the train's cars, %d looks, at worst %.5f m from where the clock puts them (0.001); held %s, late %.2f s before and %.2f s after" % [
		n, v, harm, touched, looks, worst, held, late_before[0], late_after[0]])
	if is_instance_valid(car):
		car.queue_free()


func _doors(c: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var car: Dictionary = c["car"]
	var half := float(car["width"]) / 2.0
	_stand(me, _station_spot())
	# A train that has just stopped at the station with its doors open.
	var n := -1
	var at: Dictionary = {}
	var t := 0.0
	while t < 120.0 and n < 0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for k in int(c["n"]):
			var a: Dictionary = trains.train_at(NAME, k)
			if a["station"] == STATION and float(a["door"]) >= 1.0 and a.has("u") and float(a["u"]) < 3.0 and not trains.meets.has("%s/%d" % [NAME, k]):
				n = k
				at = a
	if n < 0:
		_verdict("doors", false, "no train stopped at the station in 120 s")
		return
	var side := 1.0 if at["leg"] == "out" else -1.0
	var key := "%s/%d" % [NAME, n]
	var tf: Transform3D = trains.car_transform(NAME, at, 1)
	var doorway: Vector3 = tf * Vector3(side * half, float(car["floor"]) + 0.05, 0.0)
	var holds0 := int(trains.meet_stats["door_holds"])
	var held_at := -1.0
	var went_at := -1.0
	t = 0.0
	while t < 20.0 and went_at < 0.0:
		if held_at < 0.0:
			_stand(me, doorway)            # (kept there until the train holds: they do not walk off)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if held_at < 0.0 and trains.meets.has(key) and str(trains.meets[key]["why"]) == "door":
			held_at = trains.now()
		elif held_at >= 0.0 and not trains.meets.has(key):
			went_at = trains.now()
	await _wait(0.3)
	var local: Vector3 = tf.affine_inverse() * me.global_position
	var off_doorway := absf(local.x - side * half)
	var held_for := went_at - held_at if held_at >= 0.0 and went_at >= 0.0 else -1.0
	await _wait(3.0)
	var moving := absf(float(trains.train_at(NAME, n)["v"])) > 0.5
	var want := float(trains.lines.list[NAME]["form"].get("door_hold", 4.0))
	_verdict("doors", int(trains.meet_stats["door_holds"]) > holds0 and absf(held_for - want) <= 0.4 and off_doorway >= 0.5 and moving, "train %d at the station (%s), the host's player in its middle car's middle doorway: held %s, for %.2f s (%.1f, within 0.4); then %.2f m from the doorway's line (0.5), %s; 3 s later the train %s" % [
		n, at["leg"], held_at >= 0.0, held_for, want, off_doorway, "inside" if absf(local.x) < half else "on the platform", "is moving" if moving else "has not gone"])


func _plough(c: Dictionary) -> void:
	var me: Node3D = main.local_player()
	_stand(me, _station_spot())
	# Park it where no train is within 150 m on the out leg.
	var t := 0.0
	while t < 60.0:
		var clear := true
		for n in int(c["n"]):
			var a: Dictionary = trains.train_at(NAME, n)
			clear = clear and not (a["leg"] == "out" and absf(float(a["x"]) - TANK_AT) < 150.0)
		if clear:
			break
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var p0: Vector3 = trains.track_point(NAME, "out", TANK_AT)
	var p1: Vector3 = trains.track_point(NAME, "out", TANK_AT + 1.0)
	var tank: RigidBody3D = main.spawn_entity({"id": "base:tank", "xform": Transform3D(Basis.looking_at((p1 - p0).normalized(), Vector3.UP), p0 + Vector3.UP * 0.3)})
	if tank == null:
		_verdict("plough", false, "no tank could be made")
		_verdict("stranded", false, "no tank")
		_verdict("guest", false, "no tank")
		return
	var s0: Dictionary = trains.meet_stats.duplicate()
	trains.meet_stats["longest_hold"] = 0.0
	_tell_watch.rpc(true)
	watching = true
	var start: float = trains.now()
	var last: Dictionary = {}           # "station/leg" -> the clock at the last arrival (or the start)
	var worst: Dictionary = {}
	var was: Dictionary = {}            # n -> the stop it was at last step ("" running)
	var gone_at := -1.0
	var held_by_tank := 0.0
	while trains.now() - start < WATCH:
		await get_tree().physics_frame
		var now: float = trains.now()
		for n in int(c["n"]):
			var a: Dictionary = trains.train_at(NAME, n)
			var stop := ""
			if a.has("u"):
				stop = "%s/%s" % [str(a["station"]) if str(a["station"]) != "" else ("end at %.0f" % float(a["x"])), a["leg"]]
			if stop != "" and stop != str(was.get(n, "")):
				var since: float = float(last.get(stop, start))
				worst[stop] = maxf(float(worst.get(stop, 0.0)), now - since)
				last[stop] = now
			was[n] = stop
			var k := "%s/%d" % [NAME, n]
			if trains.meets.has(k) and str(trains.meets[k]["why"]) == "plough":
				held_by_tank = maxf(held_by_tank, now - float(trains.meets[k]["since"]))
		if gone_at < 0.0 and not is_instance_valid(tank):
			gone_at = now - start
	var end: float = trains.now()
	for stop: String in last:
		worst[stop] = maxf(float(worst[stop]), end - float(last[stop]))
	watching = false
	_tell_watch.rpc(false)
	var form: Dictionary = trains.lines.list[NAME]["form"]
	var most := float(form.get("patience", 8.0)) + float(form.get("clear_after", 20.0))
	var longest := float(trains.meet_stats["longest_hold"])
	var d := func(k: String) -> int: return int(trains.meet_stats[k]) - int(s0[k])
	_verdict("plough", d.call("ploughs") >= 1 and d.call("shoved") >= 1 and d.call("cleared") >= 1 and gone_at >= 0.0 and longest <= most + 0.1, "a tank on the rails at %.0f m along (under the town): ploughs %d, shoved %d, cleared %d; the tank gone %.1f s after it was parked; held by it at most %.1f s; the longest hold of any train %.1f s (%.0f, plus 0.1)" % [
		TANK_AT, d.call("ploughs"), d.call("shoved"), d.call("cleared"), gone_at, held_by_tank, longest, most])
	var bar := 3.0 * float(c["headway"])
	var parts: Array = []
	var ok := worst.size() >= 4
	for stop: String in worst:
		parts.append("%s %.0f s" % [stop, worst[stop]])
		ok = ok and float(worst[stop]) <= bar
	_verdict("stranded", ok, "over %.0f s from the tank's parking, the longest gap between trains at each stop (%.0f s, three headways): %s" % [WATCH, bar, ", ".join(parts)])
	_tell_send.rpc()
	await _until(func(): return not guest_info.is_empty(), 60.0)
	_judge_guest()


func _station_spot() -> Vector3:
	var s: Dictionary = trains.lines.list[NAME]["stations"][0]
	var p: Vector3 = trains.lines.place_at(NAME, float(s["dist"]))
	return Vector3(p.x, float(main.city.height(p.x, p.z + 12.0)) + 0.1, p.z + 12.0)


func _judge_guest() -> void:
	if guest_info.is_empty():
		_verdict("guest", false, "the guest sent nothing in time")
		return
	# The host's rows by train, in time order; each guest look against the host's place at that instant (between two of its looks).
	var by: Dictionary = {}
	for r: Array in host_rows:
		if not by.has(r[1]):
			by[r[1]] = []
		by[r[1]].append(r)
	var worst := 0.0
	var count := 0
	for g: Array in guest_rows:
		var h: Array = by.get(g[1], [])
		var lo := 0
		var hi := h.size() - 1
		if hi < 1 or float(g[0]) < float(h[0][0]) or float(g[0]) > float(h[hi][0]):
			continue
		while hi - lo > 1:
			var mid := (lo + hi) / 2
			if float(h[mid][0]) <= float(g[0]):
				lo = mid
			else:
				hi = mid
		var span := float(h[hi][0]) - float(h[lo][0])
		if span > 0.2:
			continue
		var w := 0.0 if span <= 0.0 else (float(g[0]) - float(h[lo][0])) / span
		var want: Vector3 = (h[lo][2] as Vector3).lerp(h[hi][2], w)
		worst = maxf(worst, want.distance_to(g[2]))
		count += 1
	var saw := bool(guest_info.get("saw_tank", false))
	var gone := bool(guest_info.get("tank_gone", false))
	_verdict("guest", count > 1000 and worst <= BAR and saw and gone, "%d of the guest's looks at the trains through the hold and the going, at worst %.3f m from the host's (%.1f); the tank seen on the guest %s, gone there at the end %s; the guest's clock %d answers" % [
		count, worst, BAR, saw, gone, int(guest_info.get("words", 0))])


# --- the guest ---

var _saw_tank := false
var _send_now := false


@rpc("authority", "call_remote", "reliable")
func _tell_watch(on: bool) -> void:
	watching = on


@rpc("authority", "call_remote", "reliable")
func _tell_send() -> void:
	_send_now = true


func _tanks() -> int:
	var k := 0
	for v: Node in get_tree().get_nodes_in_group("vehicles"):
		var data = v.get_meta("data", {})
		if data is Dictionary and str(data.get("id", "")) == "base:tank":
			k += 1
	return k


func _guest() -> void:
	_stand(main.local_player(), _station_spot() + Vector3(0, 0, 4))
	var t := 0.0
	while not _send_now and t < 900.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if watching and _tanks() > 0:
			_saw_tank = true
	var info := {"saw_tank": _saw_tank, "tank_gone": _tanks() == 0, "words": trains.clock_words}
	print("MEETS guest: %d looks; %s" % [guest_rows.size(), str(info)])
	var i := 0
	while i < guest_rows.size():
		_chunk.rpc_id(1, guest_rows.slice(i, i + 400), {})
		i += 400
		await get_tree().process_frame
	_chunk.rpc_id(1, [], info)
	await _wait(3.0)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _chunk(rows: Array, info: Dictionary) -> void:
	guest_rows.append_array(rows)
	if not info.is_empty():
		guest_info = info


# --- both ---

func _stand(me: Node3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: meets %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: meets: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("MEETS: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await _wait(0.5)
	get_tree().quit()
