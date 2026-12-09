extends Node
## Check: police on the metro (item 225; a playtester, clip 18:55: "there's cops following me on the
## train ... I killed those guys and they're just kind of glitching through the floor"; "they don't seem
## to know how to use the stairs"; wanted: police waiting on the platform when the train comes in).
## The host alone, on the region (where the metro runs):
##     -- --host --metropolice --map=base:region [--port=N]
## Verdicts:
##   M1 stairs down  the player stands on a station's platform away from its stair; an officer set on
##                   them from the street beside the stair's top reaches them (within 2.5 m, level) by
##                   the stair, within LIMIT seconds
##   M2 stairs up    the other way: the player in the street by the stair's top, the officer from the
##                   platform
##   M3 body         the player rides a real train; an officer shot dead standing loose in a moving car
##                   lies on its floor, inside the car, at every look for the rest of the ride to the next
##                   station, its braking and its stop (judged when the doors open there)
##   M4 chase        an officer set on the player from the train's far car comes through the gangways to
##                   them (within 1.8 m) and never leaves the train's inside nor goes under a floor
##   M5 met          the player, riding, becomes wanted: officers are stood on the next station's
##                   platform, there on their feet (on a floor, unfrozen) when the train stands with its
##                   doors open, one within 20 m of the rider, and one set on the player within 4 s
##   M6 aboard       once the train pulls away again, the officers who got in are carried in its cars,
##                   inside them at every look (at least one got in)
##   M7 stand down   (item 317; walaby, playing: "I am no longer wanted, but there is one single officer
##                   following me on the train car by foot") one of those officers, aboard and closing
##                   on the player in the same car; the player is no longer wanted; 3 s later the player
##                   is put at the car's other end, and over the next 1.5 s the officer must not close
##                   on them (0.5 m at most), nor be after them, nor be cleared away before their eyes
##   M8 strays       an officer left behind by their vehicle (the police script's strays), their time
##                   up, is not cleared while 6 m from the player; put 500 m off, out of every view, they
##                   are cleared within 2 s
## Made faults: --metropolice-break=board (core/trains.gd break_board: nobody loose is taken into a car's
## space, as before item 225): M3, M4 and M6 FAIL. --metropolice-break=stairs (break_stairs: no way by a
## stair): M1 and M2 FAIL. --metropolice-break=meet (break_meet: the waiting officers put over with the
## next station's the moment the train comes in, as before item 225): M5 FAILS. --lines-break=police: no
## officer on the platform, M5 FAILS. --metropolice-break=platform (break_platform: the officers stood
## by the stand-in's numbers, not on the scene's platform, as before item 225): M6 FAILS on South Ditch.
## --metropolice-break=doorway (break_doorway: no way in by a doorway, and guns out, as before item 225):
## M6 FAILS. --metropolice-break=standdown (core/trains.gd break_standdown: the officers sent for a rider
## are never called off, as before item 317): M7 FAILS. --metropolice-break=strays (police.gd break_strays:
## a stray is cleared when its time is up, wherever the players are): M8 FAILS.
## Ends with METROPOLICE: PASS or METROPOLICE: FAIL.

const Aboard := preload("res://core/aboard.gd")

const LIMIT := 45.0       # seconds an officer has to reach the player by a stair
const W := 22.0           # seconds the train must run without stopping for M3 and M4
const LEAD := 25.0
const HORIZON := 240.0
const SAMPLE := 0.5
const OUT_BAR := 0.4
const VERDICTS := 8

var main: Node
var trains: Node
var cops: Node
var me: Node3D
var peer := 1
var failed := 0
var checks := 0
var plan: Array = []
var watch: Dictionary = {}      # M3: the body watched for the rest of the ride, and what was seen of it


func _ready() -> void:
	name = "MetroPoliceCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	var args := OS.get_cmdline_user_args()
	trains.break_board = "--metropolice-break=board" in args
	trains.break_stairs = "--metropolice-break=stairs" in args
	trains.break_police = "--lines-break=police" in args
	trains.break_meet = "--metropolice-break=meet" in args
	trains.break_platform = "--metropolice-break=platform" in args
	trains.break_doorway = "--metropolice-break=doorway" in args
	trains.break_standdown = "--metropolice-break=standdown" in args
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	peer = multiplayer.get_unique_id()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	await _until(func(): return not trains.circuits.is_empty() and trains.lines != null, 60.0)
	cops = Hooks.get_node_or_null("base_police")
	if trains.circuits.is_empty() or cops == null:
		_check(false, "M0 this map has trains and the police script (trains %d, police %s)" % [trains.circuits.size(), str(cops != null)])
		return _end()
	cops.response["arrest_time"] = 9999.0          # (nobody is taken away mid-check)
	await _stairs()
	await _ride()
	await _strays()
	_end()


# --- M1, M2: the stair ---

func _hall() -> Dictionary:
	for h: Dictionary in trains.lines.halls:
		if not (h["stair"] as Dictionary).is_empty():
			return h
	return {}


func _stairs() -> void:
	var h := _hall()
	if h.is_empty():
		_check(false, "M1 stairs down: no station on this map has a stair")
		_check(false, "M2 stairs up: no station on this map has a stair")
		return
	var xf: Transform3D = h["xf"]
	var sr: Dictionary = h["stair"]
	var size: Vector3 = h["size"]
	var mx := (float(sr["x0"]) + float(sr["x1"])) * 0.5
	var flat := size.z * 0.5 - float(h.get("ramp", 4.0)) - float(h.get("gap", 2.0))
	var below := xf * Vector3(mx, float(sr["y0"]) + 0.05, clampf(float(sr["z0"]) - 16.0, -flat + 2.0, flat))
	_put(below, 0.0)
	await _wait(3.0)                     # (the land about the station built before the street is looked for)
	# (in the street over the hall's roof, across from its stair: no straight line between it and the platform)
	var street: Vector3 = _street(xf * Vector3(mx - 16.0, float(sr["top"]), float(sr["z1"]) + 1.5))
	print("METROPOLICE: %s's stair, the platform spot %s, the street spot %s; the hall at %s, its stair %s, size %s" % [h["station"], str(below), str(street), str(xf.origin), str(sr), str(size)])
	var r := await _reach(below, street + Vector3.UP * 0.95)
	_check(r["ok"], "M1 stairs down: an officer from the street reaches the player on %s's platform: %s" % [h["station"], r["say"]])
	r = await _reach(street, below + Vector3.UP * 0.95)
	_check(r["ok"], "M2 stairs up: an officer from the platform reaches the player in the street: %s" % r["say"])


## The ground under a point (the street), from 40 m above it down.
func _street(p: Vector3) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 40.0, p + Vector3.DOWN * 40.0)
	var hit := get_viewport().world_3d.direct_space_state.intersect_ray(q)
	return hit["position"] if not hit.is_empty() else p


## The player stood at `stand` (feet), an officer made at `from` (middle) and set on them, holding fire.
func _reach(stand: Vector3, from: Vector3) -> Dictionary:
	_put(stand, 0.0)
	await _wait(3.0)
	_put(stand, 0.0)
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), from), "path": [from, from], "transient": true})
	if o == null:
		return {"ok": false, "say": "no officer was made"}
	o.hold_fire = true
	var t := 0.0
	var best := INF
	var at_best := Vector3.ZERO
	var ok := false
	var ways0 := int(o.stair_ways)
	while t < LIMIT and is_instance_valid(o):
		if fmod(t, 1.0) < 1.0 / 60.0 or float(o.angry) <= 0.0:
			o.go_after(peer, 30.0)
		var off: Vector3 = o.global_position - me.global_position
		var d := Vector2(off.x, off.z).length()
		var level: bool = absf(off.y - 0.85) < 1.2
		if level and d < best:
			best = d
		if not level and Vector2(off.x, off.z).length() < best:
			at_best = o.global_position
		if d < 2.5 and level:
			ok = true
			break
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)
	var say := "%s in %.1f s (nearest on the player's level %.1f m; %d steps on a way by the stair; it ended at %s, the player at %s)" % [
		"there" if ok else "NOT there", t, best, int(o.stair_ways) - ways0 if is_instance_valid(o) else -1,
		str(o.global_position.snapped(Vector3.ONE * 0.1)) if is_instance_valid(o) else "gone", str(me.global_position.snapped(Vector3.ONE * 0.1))]
	if is_instance_valid(o):
		o.calm()
		o.queue_free()
	return {"ok": ok, "say": say}


# --- M3 to M6: the ride ---

## The train and the time, from `from` on, when some train runs W seconds without stopping.
func _plan(from: float) -> Array:
	var best: Array = []
	var steps := int(W / SAMPLE)
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		for n in int(c["n"]):
			var run := 0
			var t := from
			while t < from + minf(float(c["period"]), HORIZON):
				var at: Dictionary = trains.train_at(ride, n, t)
				run = run + 1 if absf(float(at["v"])) > 5.0 and str(at.get("station", "")) == "" else 0
				if run >= steps:
					var start := t - W
					if best.is_empty() or start < float(best[2]):
						best = [ride, n, start]
					break
				t += SAMPLE
	return best


func _cars() -> Array:
	var out: Array = []
	for k in int(trains.circuits[plan[0]]["cars"]):
		var b := Aboard.find(get_tree(), "Train_%s_%d_%d" % [plan[0], int(plan[1]), k])
		if b != null:
			out.append(b)
	return out


func _board() -> Array:
	var ride: String = plan[0]
	var n := int(plan[1])
	while trains.now() < float(plan[2]):
		_put(trains.car_transform(ride, trains.train_at(ride, n), 0).origin + Vector3.UP * 8.0, 0.0)
		await get_tree().physics_frame
	var bodies: Array = []
	for w in 300:
		bodies = _cars()
		if bodies.size() == int(trains.circuits[ride]["cars"]):
			break
		_put(trains.car_transform(ride, trains.train_at(ride, n), 0).origin + Vector3.UP * 8.0, 0.0)
		await get_tree().physics_frame
	if bodies.size() != int(trains.circuits[ride]["cars"]):
		return []
	var b0: Node3D = bodies[0]
	var box: AABB = b0.get_meta("inside")
	_put(b0.global_transform * Vector3(0.0, box.position.y + 0.05, box.end.z - 1.0), Aboard.yaw_of(b0.global_basis))
	me._aboard_state["body"] = b0
	me._aboard_state["prev"] = b0.global_transform
	me._aboard_state["v"] = Vector3.ZERO
	return bodies


func _ride() -> void:
	plan = _plan(trains.now() + LEAD)
	if plan.is_empty():
		for v in ["M3 body", "M4 chase", "M5 met", "M6 aboard"]:
			_check(false, v + ": no train runs %.0f s without stopping" % W)
		return
	print("METROPOLICE: riding %s train %d from %.1f" % [plan[0], int(plan[1]), float(plan[2])])
	var bodies := await _board()
	if bodies.is_empty():
		for v in ["M3 body", "M4 chase", "M5 met", "M6 aboard"]:
			_check(false, v + ": the train's cars never came")
		return
	await _wait(0.5)
	var ride: String = plan[0]
	var n := int(plan[1])
	var last: Node3D = bodies[-1]
	var mid: Node3D = bodies[bodies.size() / 2]
	var mbox: AABB = mid.get_meta("inside")
	# M3: one shot dead standing loose in the middle car as it runs (killed the moment they are there)
	var body: Node3D = main.spawn_entity({"id": "base:officer", "xform": mid.global_transform * Transform3D(Basis(), Vector3(0.0, mbox.position.y + 0.95, mbox.get_center().z)), "path": [], "transient": true})
	body.corpse_time = 300.0          # (kept for the whole ride: a body is cleared 20 s after death)
	body._die(0)
	# M4: one set on the player from the far end of the last car
	var lbox: AABB = last.get_meta("inside")
	var chaser: Node3D = main.spawn_entity({"id": "base:officer", "xform": last.global_transform * Transform3D(Basis(), Vector3(0.0, lbox.position.y + 0.95, lbox.position.z + 1.2)), "path": [], "transient": true})
	chaser.hold_fire = true
	watch = {"body": body, "bodies": bodies, "ride": ride, "n": n, "looks": 0, "worst": 0.0, "under": 0, "stopped": 0}
	var c_worst := 0.0
	var c_under := 0
	var c_best := INF
	var c_secs := -1.0
	var c_cars: Array = []
	var t := 0.0
	while t < 15.0:
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)
		if is_instance_valid(chaser) and c_secs < 0.0:
			if float(chaser.angry) <= 0.0 or fmod(t, 1.0) < 1.0 / 60.0:
				chaser.go_after(peer, 30.0)
			var wc := _where(bodies, chaser.global_position, 0.95)
			c_worst = maxf(c_worst, float(wc[1]))
			c_under += 1 if wc[2] else 0
			if c_cars.is_empty() or c_cars[-1] != wc[0]:
				c_cars.append(wc[0])
			var off: Vector3 = chaser.global_position - me.global_position
			c_best = minf(c_best, Vector2(off.x, off.z).length())
			if c_best < 1.8:
				c_secs = t
		if t > 5.0 and c_secs >= 0.0:
			break
	_check(c_secs >= 0.0 and c_worst <= OUT_BAR and c_under == 0,
		"M4 chase: an officer from the far car %s (nearest %.1f m) through the cars %s, at most %.2f m out of the train, %d under a floor" % [
			("reached the player in %.1f s" % c_secs) if c_secs >= 0.0 else "did NOT reach the player", c_best, str(c_cars), c_worst, c_under])
	if is_instance_valid(chaser):
		chaser.calm()
		chaser.queue_free()
	# M5: wanted, riding
	cops.heat[peer] = float(cops.response["level_at"][0]) + 0.5
	cops._last_crime[peer] = cops._now()
	await _until(func(): return trains.sent.has(peer) and not (trains.sent[peer]["officers"] as Array).is_empty(), 3.0)
	if not trains.sent.has(peer) or (trains.sent[peer]["officers"] as Array).is_empty():
		_check(false, "M5 met: no officer was put on the next station's platform (sent %s)" % str(trains.sent.get(peer, {})))
		_check(false, "M6 aboard: no officers to get in")
		return
	var rec: Dictionary = trains.sent[peer]
	var officers: Array = rec["officers"]
	await _until(func():
		cops.heat[peer] = maxf(float(cops.heat.get(peer, 0.0)), float(cops.response["level_at"][0]) + 0.5)
		var a: Dictionary = trains.train_at(ride, n)
		return a["station"] == rec["station"] and float(a["door"]) > 0.5, float(rec["arrive"]) - trains.now() + 20.0)
	var a0: Dictionary = trains.train_at(ride, n)
	var lying: bool = is_instance_valid(body) and bool(body.limp)
	_check(is_instance_valid(body) and int(watch["looks"]) > 600 and int(watch["stopped"]) > 0 and float(watch["worst"]) <= OUT_BAR and int(watch["under"]) == 0 and lying,
		"M3 body: a body killed loose in a moving car, %d looks over the ride to the next station and its stop (%d at the stop): at most %.2f m out of the train (%.1f), %d under a floor, lying %s, aboard '%s'" % [
			int(watch["looks"]), int(watch["stopped"]), float(watch["worst"]), OUT_BAR, int(watch["under"]), str(lying), str(body.aboard) if is_instance_valid(body) else "gone"])
	watch = {}
	var standing := 0
	var near := 0
	for o in officers:
		if not is_instance_valid(o) or o.dead:
			continue
		var hall: Dictionary = trains.lines._hall_at(o.global_position)
		var dn := PhysicsRayQueryParameters3D.create(o.global_position, o.global_position + Vector3.DOWN * 30.0, 0xFFFFFFFF, [(o as CollisionObject3D).get_rid()])
		var hit := get_viewport().world_3d.direct_space_state.intersect_ray(dn)
		print("METROPOLICE: officer at %s, frozen %s, hall %s, ground under %s (%s), the rider at %s" % [str(o.global_position.snapped(Vector3.ONE * 0.01)), str(o.freeze), str(hall), str(hit.get("position", "none")), str(hit.get("collider", "")), str(me.global_position.snapped(Vector3.ONE * 0.01))])
		if not hit.is_empty() and absf(o.global_position.y - float(hit["position"].y) - 0.95) < 0.4 and not o.freeze:
			standing += 1
		if o.global_position.distance_to(me.global_position) < 20.0:
			near += 1
	var set_secs := -1.0
	var t2 := 0.0
	while t2 < 4.0 and set_secs < 0.0:
		await get_tree().physics_frame
		t2 += 1.0 / float(Engine.physics_ticks_per_second)
		for o in officers:
			if is_instance_valid(o) and float(o.angry) > 0.0 and int(o.foe) == peer:
				set_secs = t2
	_check(a0["station"] == rec["station"] and standing == officers.size() and near > 0 and set_secs >= 0.0,
		"M5 met: %d officers put on %s's platform (%s); with the doors open %d stand on its floor, %d within 20 m of the rider, one set on the rider %s" % [
			officers.size(), rec["station"], rec["leg"], standing, near, ("after %.1f s" % set_secs) if set_secs >= 0.0 else "NOT within 4 s"])
	# M6: those who got in are carried when it pulls away
	var t3 := 0.0
	while t3 < 40.0 and absf(float(trains.train_at(ride, n)["v"])) <= 5.0:
		cops.heat[peer] = maxf(float(cops.heat.get(peer, 0.0)), float(cops.response["level_at"][0]) + 0.5)
		if fmod(t3, 1.0) < 1.0 / 60.0:
			var line_s := "METROPOLICE: t %.0f door %.2f v %.1f:" % [t3, float(trains.train_at(ride, n)["door"]), float(trains.train_at(ride, n)["v"])]
			for o in officers:
				if is_instance_valid(o):
					line_s += " [%s angry %.0f aboard '%s' %.1f m off the rider, %.2f out of the train]" % [str(o.global_position.snapped(Vector3.ONE * 0.1)), float(o.angry), str(o.aboard), o.global_position.distance_to(me.global_position), float(_where(bodies, o.global_position, 0.95)[1])]
			print(line_s)
		await get_tree().physics_frame
		t3 += 1.0 / float(Engine.physics_ticks_per_second)
	var prefix := "Train_%s_%d_" % [ride, n]
	var inside := []
	for o in officers:
		if is_instance_valid(o) and not o.dead and _where(bodies, o.global_position, 0.95)[1] <= 0.5:
			inside.append(o)
	var worst := 0.0
	var not_aboard := 0
	for i in 180:
		await get_tree().physics_frame
		for o in inside:
			if not is_instance_valid(o):
				continue
			worst = maxf(worst, float(_where(bodies, o.global_position, 0.95 if not o.limp else 0.25)[1]))
			if not str(o.aboard).begins_with(prefix):
				not_aboard += 1
	_check(not inside.is_empty() and worst <= OUT_BAR and not_aboard == 0,
		"M6 aboard: %d of %d officers in the train as it pulls away; over 3 s at speed at most %.2f m out of it (%.1f), %d looks not carried in a car's space" % [inside.size(), officers.size(), worst, OUT_BAR, not_aboard])
	await _stand_down(inside, prefix)


# --- M7, M8: called off ---

## The player stood at the end of car `car` away from officer `o` (both in the car's space).
func _put_away_from(car: Node3D, o: Node3D) -> void:
	var box: AABB = car.get_meta("inside")
	var z := box.position.z + 1.0 if float(o.aboard_at.z) > box.get_center().z else box.end.z - 1.0
	_put(car.global_transform * Vector3(0.0, box.position.y + 0.05, z), Aboard.yaw_of(car.global_basis))
	me._aboard_state["body"] = car
	me._aboard_state["prev"] = car.global_transform
	me._aboard_state["v"] = Vector3.ZERO


func _flat_d(o: Node3D) -> float:
	var off: Vector3 = o.global_position - me.global_position
	return Vector2(off.x, off.z).length()


func _stand_down(inside: Array, prefix: String) -> void:
	var o: Node3D = null
	for x in inside:
		if is_instance_valid(x) and not x.dead and not x.limp and str(x.aboard).begins_with(prefix):
			if o == null or (float(x.angry) > 0.0 and int(x.foe) == peer):
				o = x
	if o == null:
		_check(false, "M7 stand down: no officer aboard to call off")
		return
	if float(o.angry) <= 0.0 or int(o.foe) != peer:       # (as core/trains.gd sets them on a rider)
		o.go_after(peer, 60.0)
	var car: Node3D = Aboard.find(get_tree(), str(o.aboard))
	_put_away_from(car, o)
	await get_tree().physics_frame
	var d0 := _flat_d(o)
	await _until(func():
		cops.heat[peer] = maxf(float(cops.heat.get(peer, 0.0)), float(cops.response["level_at"][0]) + 0.5)
		return false, 0.8)
	var d1 := _flat_d(o)
	var closing_before := d0 - d1
	cops._forget(peer)                                   # (no longer wanted, as when the heat runs out)
	await _wait(3.0)
	if not is_instance_valid(o) or o.is_queued_for_deletion():
		_check(false, "M7 stand down: the officer was cleared away 3 s after, in the player's car (%.1f m off when the level fell)" % d1)
		return
	car = Aboard.find(get_tree(), str(o.aboard))
	if car == null:
		_check(false, "M7 stand down: the officer's car '%s' is gone" % str(o.aboard))
		return
	_put_away_from(car, o)
	await get_tree().physics_frame
	var d2 := _flat_d(o)
	var after := false
	var t := 0.0
	while t < 1.5 and is_instance_valid(o):
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)
		after = after or (float(o.angry) > 0.0 and int(o.foe) == peer)
	var kept := is_instance_valid(o) and not o.is_queued_for_deletion()
	var d3 := _flat_d(o) if kept else INF
	if kept:
		print("METROPOLICE: stand down: %d stood down by the trains; the officer angry %.1f, foe %d, relentless %s, aboard '%s'" % [
			int(trains.police_stats.get("stood_down", 0)), float(o.angry), int(o.foe), str(o.relentless), str(o.aboard)])
	_check(closing_before > 1.0 and kept and d2 - d3 <= 0.5 and not after,
		"M7 stand down: an officer aboard closed %.1f m on the player in 0.8 s while wanted (%.1f to %.1f m; more than 1.0 needed); 3 s after the level fell, put %.1f m off at the car's other end, over 1.5 s he came %.1f m closer (0.5 at most), %s after the player, %s" % [
			closing_before, d0, d1, d2, (d2 - d3) if kept else 0.0, "still" if after else "not", "kept in view" if kept else "CLEARED before their eyes"])


func _strays() -> void:
	var f: Vector3 = -me.global_basis.z
	f.y = 0.0
	var at: Vector3 = me.global_position + (f.normalized() if f.length() > 0.01 else Vector3.FORWARD) * 6.0 + Vector3.UP * 3.0
	var s: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), at), "path": [], "transient": true})
	if s == null:
		_check(false, "M8 strays: no officer was made")
		return
	s.set("freeze", true)                     # (held where put: in the air beside the player, out of the train's way)
	s.set_meta("police_unit", true)
	cops.strays.append([s, cops._now() - 1.0])
	await _wait(1.5)
	var kept_near := is_instance_valid(s) and not s.is_queued_for_deletion()
	var gone_far := false
	var t := 0.0
	if kept_near:
		s.global_position = me.global_position + Vector3(500.0, 60.0, 500.0)
		while t < 2.0 and not gone_far:
			await get_tree().physics_frame
			t += 1.0 / float(Engine.physics_ticks_per_second)
			gone_far = not is_instance_valid(s) or s.is_queued_for_deletion()
	_check(kept_near and gone_far, "M8 strays: a stray whose time is up, 6 m from the player, %s after 1.5 s; put 500 m off, %s" % [
		"still there" if kept_near else "CLEARED before their eyes", ("cleared in %.1f s" % t) if gone_far else "NOT cleared within 2 s"])


func _physics_process(_delta: float) -> void:
	if watch.is_empty():
		return
	var body = watch["body"]
	if not is_instance_valid(body):
		watch["worst"] = INF
		return
	var w := _where(watch["bodies"], (body as Node3D).global_position, 0.25)
	watch["looks"] = int(watch["looks"]) + 1
	watch["worst"] = maxf(float(watch["worst"]), float(w[1]))
	watch["under"] = int(watch["under"]) + (1 if w[2] else 0)
	if absf(float(trains.train_at(watch["ride"], int(watch["n"]))["v"])) < 0.05:
		watch["stopped"] = int(watch["stopped"]) + 1


## [car index, metres out of the train's inside (of the point `up` under the middle given: the feet), under a floor]
func _where(bodies: Array, p: Vector3, up: float) -> Array:
	var best := 0
	var out := INF
	for k in bodies.size():
		if not is_instance_valid(bodies[k]):
			continue
		var d := Aboard.reach(bodies[k], p + Vector3.DOWN * (up - 0.1))
		if d < out:
			out = d
			best = k
	if not is_instance_valid(bodies[best]):
		return [best, INF, false]
	var local: Vector3 = (bodies[best] as Node3D).global_transform.affine_inverse() * p
	var box: AABB = (bodies[best] as Node3D).get_meta("inside")
	return [best, out, local.y < box.position.y - 0.3]


func _put(at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")
	me._aboard_state.erase("v_seen")


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": metropolice, ", what)


func _end() -> void:
	if checks != VERDICTS:
		failed += 1
		print("CHECK FAIL: metropolice, %d verdicts, %d expected (a step did not run)" % [checks, VERDICTS])
	print("METROPOLICE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
