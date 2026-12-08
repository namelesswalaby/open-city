extends Node
## Check: the metro's quarry branch as one ride (DEVLOG, Iteration 228, L10; the PC's map, Windows 100).
## On the region, both copies:
##     -- --host --quarryride --map=base:region --lag=150 --port=24611
##     -- --join=127.0.0.1 --quarryride --lag=150 --port=24611
## Verdicts (the host's):
##   joined    core/lines.gd joined "quarry_line" to the end of "ditch_line": one ride named
##             ditch_line, its stations Yards, South Ditch, College Hill, Stanehollow Quarry in that
##             order, and no circuit of the branch's own
##   speeds    train 0 sampled every 0.05 s over its whole circuit: never faster than the speed of the
##             stretch it is on (22 on the Ditch Line, 40 on the branch), never a jump, and it reaches
##             40 on the branch's long straight
##   ride      the time in the table from leaving Yards to standing at Stanehollow Quarry (out) equals
##             the time the speeds give, worked out here another way (the speed allowed at each 5 cm,
##             from the stretch's speed, the car's accel from the stop behind and brake to the stop
##             ahead, summed), to 0.5 s; both legs
##   doors     at College Hill and at Stanehollow Quarry, each way: mid-stop, the doors are open, and
##             a ray down 1.6 m outside every car's door side meets a platform's top 1 m over the rail
##             (to 0.2 m); a ray on the other side, between the tracks' cars, does not
##   clear     what a train meets on the branch: a train's sweep box every 5 m along both tracks of
##             all 428 places (the decks and the open stretches) meets nothing solid but the line's
##             own bed, walls and decks and the stations' scenes (the land, a tree, a house, a fence)
##   joint     the cut's walls at the face: rays down over the cut within 30 m of the face meet the
##             bed at the rail's floor (no hole), and rays across the cut from its middle meet a wall
##             or the land before passing under land that stands higher than the ray (no gap)
##   guest     the guest, at the quarry's platform, its train cars (or its table where it has none)
##             against where the host says they are at the same instant: within 1 m, at speed and not
## Made fault: --quarryride-break=join (core/lines.gd does not join the two: joined, speeds, ride
## and doors FAIL). Ends with QUARRY_RIDE: PASS or QUARRY_RIDE: FAIL.

const RIDE := "ditch_line"
const BRANCH := "quarry_line"
const ORDER := ["yards", "south_ditch", "college_hill", "stanehollow", "stanehollow_quarry"]      # (stanehollow: the PC's Windows 143)
const BAR := 1.0
const FACE := Vector2(7516.6, 5284.5)

var main: Node
var trains: Node
var lines
var failed: Array = []
var said := 0
var report: Array = []
var report_done := false


func _ready() -> void:
	name = "QuarryRideCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	var t0 := Time.get_ticks_msec()
	while trains.circuits.is_empty() and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
	lines = trains.lines
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the host ---

func _host() -> void:
	if lines == null:
		print("QUARRY_RIDE: FAIL (no lines: run with --map=base:region)")
		get_tree().quit(1)
		return
	var city: Node = main.city
	lines._make(city.cell_size)
	_joined()
	if not trains.circuits.has(RIDE) or not lines.rides.has(RIDE) or lines.rides[RIDE]["parts"].size() < 2:
		for v: String in ["speeds", "ride", "doors"]:
			_verdict(v, false, "no joined ride to judge")
	else:
		_speeds()
		_ride()
		await _doors()
	await _clear()
	await _joint()
	# the guest
	var me: Node3D = main.local_player()
	_stand(me, _platform_spot())
	var t0 := Time.get_ticks_msec()
	while not report_done and Time.get_ticks_msec() - t0 < 150000:
		await get_tree().physics_frame
	_judge_guest()
	_end()


func _joined() -> void:
	var ride: Dictionary = lines.rides.get(RIDE, {})
	var names: Array = ride.get("stations", []).map(func(s): return s["name"])
	_verdict("joined", ride.get("parts", []) == [RIDE, BRANCH] and names == ORDER and not trains.circuits.has(BRANCH)
		and str(lines.ride_of.get(BRANCH, "")) == RIDE,
		"the ride %s of %s, %.0f m, stations %s; the branch's own circuit %s" % [RIDE, str(ride.get("parts", [])), float(ride.get("length", 0.0)),
		", ".join(names), "THERE" if trains.circuits.has(BRANCH) else "none"])


func _speeds() -> void:
	var c: Dictionary = trains.circuits[RIDE]
	var step := 0.05
	var t := 0.0
	var last: Dictionary = trains.train_at(RIDE, 0, 0.0, 0.0)
	var over := 0
	var worst_over := 0.0
	var jump := 0.0
	var top_branch := 0.0
	var top_trunk := 0.0
	var trunk_len := float(lines.list[RIDE]["length"])
	while t < float(c["period"]) + 1.0:
		t += step
		var at: Dictionary = trains.train_at(RIDE, 0, t, 0.0)
		var v := absf(float(at["v"]))
		var lim: float = lines.speed_at(RIDE, float(at["x"]))
		if v > lim + 0.01:
			over += 1
			worst_over = maxf(worst_over, v - lim)
		jump = maxf(jump, absf(float(at["x"]) - float(last["x"])))
		if float(at["x"]) > trunk_len + 50.0:
			top_branch = maxf(top_branch, v)
		elif float(at["x"]) < trunk_len - 50.0:
			top_trunk = maxf(top_trunk, v)
		last = at
	_verdict("speeds", over == 0 and jump <= 40.0 * step + 0.05 and top_branch > 39.9 and top_trunk <= 22.01 and top_trunk > 21.0,
		"over its stretch's speed %d times (worst %.2f m/s); the longest step %.3f m in %.2f s; fastest on the Ditch Line %.2f m/s, on the branch %.2f; a circuit of %.1f s, %d trains %.1f s apart" % [
		over, worst_over, jump, step, top_trunk, top_branch, float(c["period"]), int(c["n"]), float(c["headway"])])


## The time the speeds give for a run from rest at x0 to rest at x1: the speed allowed at each
## 5 cm is the least of the stretch's speed, sqrt(2 a s) from the start, sqrt(2 b (D - s)) to the end,
## and, at a joint, what can be reached from the slower stretch (sqrt(L^2 + 2 a past)) or braked to
## it (sqrt(L^2 + 2 b before)); the time is the sum of 5 cm over each speed.
func _expected(x0: float, x1: float, a: float, b: float) -> float:
	var d := absf(x1 - x0)
	var dir := signf(x1 - x0)
	var joints: Array = []                  # [metres from the start, the speed before it, the speed after it (the way the train goes)]
	var sp: Array = lines.rides[RIDE]["speeds"]
	for i in range(1, sp.size()):
		var at := (float(sp[i][0]) - x0) * dir
		if at > 0.0 and at < d:
			var lo := float(sp[i - 1][2])
			var hi := float(sp[i][2])
			joints.append([at, lo, hi] if dir > 0.0 else [at, hi, lo])
	var h := 0.05
	var n := ceili(d / h)
	h = d / n
	var total := 0.0
	var allowed := func(s: float) -> float:
		var x := x0 + dir * s
		var v := minf(lines.speed_at(RIDE, x), minf(sqrt(2.0 * a * maxf(s, 0.0)), sqrt(2.0 * b * maxf(d - s, 0.0))))
		for j: Array in joints:
			var past := s - float(j[0])
			if float(j[1]) < float(j[2]) and past > 0.0:          # slow to fast: what it can reach past the joint
				v = minf(v, sqrt(float(j[1]) * float(j[1]) + 2.0 * a * past))
			elif float(j[1]) > float(j[2]) and past < 0.0:        # fast to slow: what it must have braked to by the joint
				v = minf(v, sqrt(float(j[2]) * float(j[2]) + 2.0 * b * -past))
		return v
	# (each 5 cm at the speed changing evenly between its ends: exact for a steady pull or brake,
	# where the middle's speed alone was 0.09 s short at each stop)
	var v0: float = allowed.call(0.0)
	for i in n:
		var v1: float = allowed.call((i + 1) * h)
		total += 2.0 * h / maxf(v0 + v1, 0.000001)
		v0 = v1
	return total


func _ride() -> void:
	var c: Dictionary = trains.circuits[RIDE]
	var car: Dictionary = c["car"]
	var parts: Array = []
	var bad := false
	for leg: String in ["out", "back"]:
		var stops: Array = []                 # [x, station, t start, dur] of the leg's dwells, in order
		for s: Dictionary in c["segs"]:
			if s["kind"] == "dwell" and s["leg"] == leg and s["station"] != "":
				stops.append([float(s["x0"]), str(s["station"]), float(s["t"]), float(s["dur"])])
		var names: Array = stops.map(func(p): return p[1])
		var want_names: Array = ORDER.duplicate() if leg == "out" else ORDER.duplicate()
		if leg == "back":
			want_names.reverse()
		if names != want_names:
			bad = true
			parts.append("%s: stops %s" % [leg, str(names)])
			continue
		var table: float = stops[-1][2] - (stops[0][2] + stops[0][3])
		var want := 0.0
		for i in range(1, stops.size()):
			want += _expected(stops[i - 1][0], stops[i][0], float(car["accel"]), float(car["brake"]))
			if i < stops.size() - 1:
				want += stops[i][3]
		bad = bad or absf(table - want) > 0.5
		parts.append("%s: %s to %s in %.2f s in the table, %.2f by the speeds (%.0f m)" % [leg, stops[0][1], stops[-1][1], table, want, absf(stops[-1][0] - stops[0][0])])
	_verdict("ride", not bad, "; ".join(parts))


func _stand(me: Node3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


func _station(nm: String) -> Dictionary:
	for st: Dictionary in lines.stations:
		if st["name"] == nm:
			return st
	return {}


func _platform_spot() -> Vector3:
	var s := _station("stanehollow_quarry")
	return (s["xf"] as Transform3D) * Vector3(5.7, 1.5, 10.0) if not s.is_empty() else Vector3.ZERO


func _load_round(xf: Transform3D) -> void:
	var city: Node = main.city
	for lz: float in [-120.0, -60.0, 0.0, 60.0, 120.0]:
		for lx: float in [-20.0, 0.0, 20.0]:
			var c: Vector2i = city.cell_of(xf * Vector3(lx, 0, lz))
			if not city.is_loaded(c):
				city._load(c)


func _doors() -> void:
	var c: Dictionary = trains.circuits[RIDE]
	var car: Dictionary = c["car"]
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var me: Node3D = main.local_player()
	var parts: Array = []
	var bad := false
	for nm: String in ["college_hill", "stanehollow_quarry"]:
		var st := _station(nm)
		if st.is_empty():
			bad = true
			parts.append("%s: no station" % nm)
			continue
		_stand(me, (st["xf"] as Transform3D) * Vector3(-9.0, 1.5, -44.0))
		_load_round(st["xf"])
		for i in 240:
			await get_tree().physics_frame
		for leg: String in ["out", "back"]:
			var seg: Dictionary = {}
			for s: Dictionary in c["segs"]:
				if s["kind"] == "dwell" and s["station"] == nm and s["leg"] == leg:
					seg = s
			if seg.is_empty():
				bad = true
				parts.append("%s %s: no stop" % [nm, leg])
				continue
			var at: Dictionary = trains.train_at(RIDE, 0, float(seg["t"]) + float(seg["dur"]) / 2.0, 0.0)
			var side := 1.0 if leg == "out" else -1.0
			var met := 0
			var other := 0
			var notes: Array = []
			for k in int(c["cars"]):
				var xf: Transform3D = trains.car_transform(RIDE, at, k)
				var right := xf.basis.x.normalized()
				var floor_y := xf.origin.y
				for along: float in [-6.0, 0.0, 6.0]:
					var base := xf.origin + xf.basis.z.normalized() * along
					var p := base + right * side * (float(car["width"]) / 2.0 + 1.6)
					var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 2.0, p + Vector3.DOWN * 1.0))
					if not hit.is_empty() and absf(hit["position"].y - floor_y - 1.0) <= 0.2:
						met += 1
					elif notes.size() < 2:
						notes.append("car %d at %+.0f: %s" % [k, along, "nothing" if hit.is_empty() else "%s at %+.2f" % [hit["collider"].name, hit["position"].y - floor_y]])
					var q := base - right * side * (float(car["width"]) / 2.0 + 0.1)
					var hit2 := space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.8, q + Vector3.DOWN * 0.5))
					if not hit2.is_empty() and hit2["position"].y - floor_y > 0.5:
						other += 1
			var want := int(c["cars"]) * 3
			var ok := float(at["door"]) >= 0.99 and str(at["station"]) == nm and met == want and other == 0
			bad = bad or not ok
			parts.append("%s %s: doors %.2f, %d of %d rays meet a platform's top on the door side, %d on the far side%s" % [nm, leg, float(at["door"]), met, want, other,
				(" (" + "; ".join(notes) + ")") if notes else ""])
	_verdict("doors", not bad, "; ".join(parts))


func _clear() -> void:
	var city: Node = main.city
	var line: Dictionary = lines.list.get(BRANCH, {})
	if line.is_empty():
		_verdict("clear", false, "no %s on the map" % BRANCH)
		return
	var c: Dictionary = trains.circuits.get(RIDE, {})
	var car: Dictionary = c.get("car", trains.DEFAULT_CAR)
	var me: Node3D = main.local_player()
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(float(car["width"]) + 0.4, float(car["height"]) - 0.15, 5.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collide_with_areas = false
	var length := float(line["length"])
	var found: Dictionary = {}
	var movers: Dictionary = {}
	var lies := {"open": 0, "deck": 0}
	var samples := 0
	var x := 2.5
	var chunk := 600.0
	var from := 0.0
	var loaded: Array = []
	while from < length:
		var to := minf(from + chunk, length)
		var mid: Vector3 = lines.place_at(BRANCH, (from + to) / 2.0)
		_stand(me, mid + Vector3.UP * 30.0)
		var xx := from
		while xx <= to:
			var p: Vector3 = lines.place_at(BRANCH, xx)
			for off: Vector3 in [Vector3(-12, 0, -12), Vector3(12, 0, 12), Vector3.ZERO]:
				var k: Vector2i = city.cell_of(p + off)
				if not city.is_loaded(k):
					city._load(k)
					loaded.append(k)
			xx += 20.0
		for i in 8:
			await get_tree().physics_frame
		while x < to:
			var a: Vector3 = lines.place_at(BRANCH, x - 2.5)
			var b: Vector3 = lines.place_at(BRANCH, x + 2.5)
			var way := b - a
			var right := way.normalized().cross(Vector3.UP).normalized()
			lies[lines.lie_at(BRANCH, x)] = int(lies.get(lines.lie_at(BRANCH, x), 0)) + 1
			for side: float in [-1.0, 1.0]:
				var o := right * side * float(c.get("apart", 3.6)) / 2.0
				q.transform = Transform3D(Basis.looking_at(way.normalized(), Vector3.UP), (a + b) / 2.0 + o + Vector3.UP * (0.15 + box.size.y / 2.0))
				samples += 1
				for hit: Dictionary in space.intersect_shape(q, 32):
					var body = hit.get("collider")
					if body == null or not is_instance_valid(body) or body == me:
						continue
					var nm := str(body.name)
					if nm == "WayDecks" or nm == "WayWalls" or nm.begins_with("Train_"):
						continue
					var in_station := false
					var up: Node = body
					while up != null:
						if str(up.name).begins_with("Station_"):
							in_station = true
							break
						up = up.get_parent()
					if in_station:
						continue
					if not body is StaticBody3D:
						movers[body] = "%s at %.0f m" % [nm, x]     # (people and cars: met by L7's rules, struck or ploughed)
						continue
					var key := "%s@%d" % [nm, int(x / 50.0)]
					if not found.has(key):
						found[key] = "%s (%s) at %.0f m, (%.0f, %.0f)" % [nm, body.get_class(), x, a.x, a.z]
			x += 5.0
		for k: Vector2i in loaded:
			if city.is_loaded(k) and city.has_method("_unload"):
				city._unload(k)
		loaded.clear()
		from = to
	var list: Array = found.values()
	_verdict("clear", list.is_empty() and samples > 3000,
		"%d sweeps along both tracks (%d places open, %d on a deck, at 5 m), meeting %d solid things%s; and %d that move (people, cars: L7 strikes or ploughs them)%s" % [samples,
		int(lies.get("open", 0)), int(lies.get("deck", 0)), list.size(), (": " + "; ".join(list.slice(0, 8))) if list else "",
		movers.size(), (": " + ", ".join(movers.values().slice(0, 6))) if movers else ""])


func _joint() -> void:
	var city: Node = main.city
	var line: Dictionary = lines.list.get(BRANCH, {})
	if line.is_empty():
		_verdict("joint", false, "no branch")
		return
	var near: Dictionary = lines.nearest(BRANCH, FACE.x, FACE.y)
	var fx := float(near["along"])
	var me: Node3D = main.local_player()
	var f0: Vector3 = lines.place_at(BRANCH, fx)
	_stand(me, f0 + Vector3.UP * 8.0)
	for dd: float in [-60.0, -30.0, 0.0, 30.0]:
		for oo: float in [-15.0, 0.0, 15.0]:
			var p: Vector3 = lines.place_at(BRANCH, fx + dd)
			var k: Vector2i = city.cell_of(p + Vector3(oo, 0, oo))
			if not city.is_loaded(k):
				city._load(k)
	for i in 120:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var half := float(line["form"]["box"]["inside_width"]) / 2.0
	var holes: Array = []
	var down := 0
	var gaps: Array = []
	var across := 0
	var d := -30.0
	while d <= 0.0:
		var a: Vector3 = lines.place_at(BRANCH, fx + d)
		var b: Vector3 = lines.place_at(BRANCH, fx + d + 1.0)
		var right := (b - a).normalized().cross(Vector3.UP).normalized()
		var o := -half + 0.3
		while o <= half - 0.3:
			var p := a + right * o
			down += 1
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3.0, p + Vector3.DOWN * 3.0))
			if hit.is_empty() or hit["position"].y < a.y - 0.3:
				holes.append("%+.0f m, %+.1f across: %s" % [d, o, "nothing" if hit.is_empty() else "%.2f under the rail" % (a.y - hit["position"].y)])
			o += 1.0
		for side: float in [-1.0, 1.0]:
			for hgt: float in [1.0, 2.5, 4.0]:
				across += 1
				var from := a + Vector3.UP * hgt
				var to := from + right * side * 14.0
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))
				var reach := 14.0 if hit.is_empty() else from.distance_to(hit["position"])
				# where the ray went on, was there land over it that it should have met?
				var s := half + 0.6
				while s < reach:
					var w := from + right * side * s
					if float(city.height(w.x, w.z)) > w.y + 0.3:
						gaps.append("%+.0f m, %s side at %.1f m up: through land %.1f m high at %.1f m out" % [d, "right" if side > 0 else "left", hgt, float(city.height(w.x, w.z)) - a.y, s])
						break
					s += 0.5
		d += 2.0
	_verdict("joint", holes.is_empty() and gaps.is_empty(), "within 30 m of the face (%.0f m along): %d of %d rays down meet the bed (no hole)%s; %d of %d rays across meet a wall or the land before passing under land%s" % [
		fx, down - holes.size(), down, (": " + "; ".join(holes.slice(0, 4))) if holes else "", across - gaps.size(), across, (": " + "; ".join(gaps.slice(0, 4))) if gaps else ""])


# --- the guest ---

func _guest() -> void:
	var me: Node3D = main.local_player()
	var t0 := Time.get_ticks_msec()
	while (lines == null or not trains.clock_known() or trains.clock_words < 12) and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
		lines = trains.lines
	if lines == null:
		_send_report.rpc_id(1, [], true)
		return
	var st := _station("stanehollow_quarry")
	if st.is_empty():
		lines._make(main.city.cell_size)
		st = _station("stanehollow_quarry")
	var spot: Vector3 = (st["xf"] as Transform3D) * Vector3(5.7, 1.5, 10.0)
	var start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 45000:
		me.global_position = spot
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		if Engine.get_physics_frames() % 6 != 0:
			continue
		var samples: Array = []
		var unix: float = trains.posed_unix
		for key: String in trains.shown:
			if not key.begins_with(RIDE + "/"):
				continue
			var bodies: Array = trains.shown[key]
			for k in bodies.size():
				var b: Node3D = bodies[k]
				if is_instance_valid(b):
					samples.append(["car", unix, int(key.get_slice("/", 1)), k, b.global_position])
		var c: Dictionary = trains.circuits[RIDE]
		for n in int(c["n"]):
			var at: Dictionary = trains.train_at(RIDE, n, trains.posed_t)
			if float(at["x"]) > float(lines.list[RIDE]["length"]):
				samples.append(["table", unix, n, float(at["x"]), float(at["v"]), str(at["leg"])])
		_send_report.rpc_id(1, samples, false)        # (sent as taken: the host judges each against its word of that moment)
	_send_report.rpc_id(1, [], true)
	await get_tree().create_timer(3.0).timeout
	get_tree().quit()


## The host: when each train's lateness last changed. A guest's look within SETTLE of a change is
## not judged (the word is on its way, at --lag=150), nor one of a train being held.
var _late_seen: Dictionary = {}
var _late_changed: Dictionary = {}
const SETTLE := 1.0
var g := {"cars": 0, "tables": 0, "n_fast": 0, "n_slow": 0, "worst_fast": 0.0, "worst_slow": 0.0, "settling": 0}


func _physics_process(_delta: float) -> void:
	if not multiplayer.is_server() or trains == null or not trains.circuits.has(RIDE):
		return
	for n in int(trains.circuits[RIDE]["n"]):
		var l: Array = trains._late_of(RIDE, n)
		if _late_seen.get(n, []) != l:
			_late_seen[n] = l.duplicate()
			_late_changed[n] = Time.get_unix_time_from_system()


@rpc("any_peer", "call_remote", "reliable")
func _send_report(part: Array, done: bool) -> void:
	report_done = report_done or done
	if part.is_empty():
		return
	report.append(part.size())
	# the host's clock at a system time: its own now() less how long ago that was
	var off: float = trains.now() - Time.get_unix_time_from_system()
	for s: Array in part:
		var n := int(s[2])
		if absf(float(s[1]) - float(_late_changed.get(n, -INF))) < SETTLE or float(trains._late_of(RIDE, n)[1]) >= 0.0:
			g["settling"] += 1
			continue
		var at: Dictionary = trains.train_at(RIDE, n, float(s[1]) + off)
		var err := 0.0
		if s[0] == "car":
			err = trains.car_transform(RIDE, at, int(s[3])).origin.distance_to(s[4])
			g["cars"] += 1
		else:
			err = trains.track_point(RIDE, str(at["leg"]), float(at["x"])).distance_to(trains.track_point(RIDE, str(s[5]), float(s[3])))
			g["tables"] += 1
		if absf(float(at["v"])) >= 20.0:
			g["worst_fast"] = maxf(g["worst_fast"], err)
			g["n_fast"] += 1
		else:
			g["worst_slow"] = maxf(g["worst_slow"], err)
			g["n_slow"] += 1


func _judge_guest() -> void:
	if report.is_empty():
		_verdict("guest", false, "no report from a guest (%s)" % ("it said it was done" if report_done else "none came"))
		return
	_verdict("guest", g["n_fast"] > 0 and g["cars"] > 0 and g["worst_fast"] <= BAR and g["worst_slow"] <= BAR,
		"%d cars' places and %d table places on the branch, in %d words; at 20 m/s or more %d, the worst %.3f m; slower %d, the worst %.3f m (bar %.1f m); %d left out, their train's lateness just changed or it held" % [
		g["cars"], g["tables"], report.size(), g["n_fast"], g["worst_fast"], g["n_slow"], g["worst_slow"], BAR, g["settling"]])


func _verdict(v: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(v)
	print("  %s: %s (%s)" % [v, "PASS" if ok else "FAIL", text])


func _end() -> void:
	print("QUARRY_RIDE: %s (%d verdicts%s)" % ["PASS" if failed.is_empty() else "FAIL", said, (", failed: " + ", ".join(failed)) if failed else ""])
	await get_tree().create_timer(0.5).timeout
	get_tree().quit(0 if failed.is_empty() else 1)
