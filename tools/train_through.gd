extends Node
## Check: from car to car of a real moving train, on its real track (item 224; a playtester, clip 13:09:
## "I can't get into a different train car. There should be a gangway"). Both copies run it, on the
## region (where the metro runs), the host and one guest:
##     host:   -- --host --trainthrough --map=base:region --lag=150 [--port=N]
##     guest:  -- --join=127.0.0.1 --trainthrough --map=base:region --lag=150 [--port=N]
## The host picks, from the timetable (core/trains.gd train_at), the train and the time on the map's
## lines where a train runs W seconds without stopping and turns the most (its sharpest bend), once for
## the host and once for the guest. Each in turn is put in the back of that real train's last car
## (car 0, its shut end) as it comes, already riding it (core/aboard.gd's state of a rider who boarded
## at a station), and walks to the front of the first car, through every gangway, then back, steering
## only by its own facing (the walk is mods/base/movement/on_foot.json's). Verdicts:
##   T1 host walks   it reaches the far end of the train and comes back, through the cars in order,
##                   never more than OUT_BAR out of every car's inside nor under a floor, aboard each
##                   car in turn (2 x (cars - 1) handovers)
##   T2 guest walks  the same, measured on the guest's own machine and reported to the host
##   T3 guest drawn  where the host draws the guest (its own copy of the train, the guest's claims) is
##                   never more than OUT_BAR out of every car's inside nor under a floor, the host
##                   draws it aboard each car in turn, and refuses none of its claims or places
##   T4 bend         each walk was on a bend: the train turned at least MIN_TURN degrees during it
## Made fault: --trainthrough-break=shut (on the host, handed to the guest): the cars as before item 174,
## every end shut (core/trains.gd break_cars): T1, T2 and T3 FAIL. Ends with TRAINTHROUGH: PASS or FAIL.

const Aboard := preload("res://core/aboard.gd")

const W := 34.0           # seconds a walk may take (two lengths of a three-car train at a walk, and settling)
const LEAD := 25.0        # seconds from planning to boarding (the train is made as the player comes near)
const OUT_BAR := 0.3
const MIN_TURN := 15.0    # degrees
const HORIZON := 90.0    # seconds from planning within which a walk begins
const SAMPLE := 0.5       # seconds between the timetable's samples when planning

var main: Node
var trains: Node
var me: Node3D
var gp: Node3D
var phase := ""
var plan: Array = []      # [ride, train, when to board (trains' clock), degrees turned]
var broken := false
var failed := 0
var checks := 0
var report := {}
var sampling := false
var drawn := {}           # host: what it drew of the guest


func _ready() -> void:
	name = "TrainThroughCheck"
	process_priority = 1000               # what is drawn is measured after everything has moved


func run(m: Node) -> void:
	main = m
	trains = main.trains
	broken = "--trainthrough-break=shut" in OS.get_cmdline_user_args()
	if broken:
		trains.break_cars = true
	Net.shared_changed.connect(func(key, value):
		if key == "thr":
			phase = str(value)
		elif key == "thr_plan":
			plan = value
		elif key == "thr_break" and bool(value):
			broken = true
			trains.break_cars = true)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for w in 1200:
		if not trains.circuits.is_empty():
			break
		await get_tree().physics_frame
	if multiplayer.is_server():
		if broken:
			Net.share("thr_break", true)
		await _host()
	else:
		if bool(Net.shared.get("thr_break", false)):
			broken = true
			trains.break_cars = true
		await _guest()


# --- the plan ---

## The train and time, from `from` on (within HORIZON), where some train runs W seconds without stopping and turns the most.
func _plan(from: float) -> Array:
	var best: Array = []
	var steps := int(W / SAMPLE)
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		var mid_car := int(c["cars"]) / 2
		var span := minf(float(c["period"]), HORIZON)
		for n in int(c["n"]):
			# the heading and whether it moves, every SAMPLE s over one period (and a window more)
			var yaws: Array = []
			var moving: Array = []
			var t := from
			while t < from + span + W:
				var at: Dictionary = trains.train_at(ride, n, t)
				moving.append(absf(float(at["v"])) > 3.0 and str(at.get("station", "")) == "")
				yaws.append(Aboard.yaw_of(trains.car_transform(ride, at, mid_car).basis))
				t += SAMPLE
			for i in yaws.size() - steps:
				var turn := 0.0
				var ok := true
				for j in range(i, i + steps):
					if not moving[j] or not moving[j + 1]:
						ok = false
						break
					turn += absf(wrapf(float(yaws[j + 1]) - float(yaws[j]), -PI, PI))
				if ok and (best.is_empty() or rad_to_deg(turn) > float(best[3])):
					best = [ride, n, from + i * SAMPLE, rad_to_deg(turn)]
	return best


func _cars() -> Array:
	var out: Array = []
	var ride: String = plan[0]
	for k in int(trains.circuits[ride]["cars"]):
		out.append("Train_%s_%d_%d" % [ride, int(plan[1]), k])
	return out


## Hold the player over where the train will be until it is time and its cars are made; then put it in
## the back of car 0, riding it. Returns the cars, [] if they never came.
func _board() -> Array:
	var ride: String = plan[0]
	var n := int(plan[1])
	var names := _cars()
	var hover: Vector3 = trains.car_transform(ride, trains.train_at(ride, n, float(plan[2])), 0).origin + Vector3.UP * 8.0
	while trains.now() < float(plan[2]):
		_put(hover, 0.0)
		await get_tree().physics_frame
	var bodies: Array = []
	for w in 300:
		bodies.clear()
		for nm in names:
			var b := Aboard.find(get_tree(), nm)
			if b != null:
				bodies.append(b)
		if bodies.size() == names.size():
			break
		_put(trains.car_transform(ride, trains.train_at(ride, n), 0).origin + Vector3.UP * 8.0, 0.0)
		await get_tree().physics_frame
	if bodies.size() != names.size():
		print("TRAINTHROUGH: the cars of %s train %d never came (%d of %d)" % [ride, n, bodies.size(), names.size()])
		return []
	var b0: Node3D = bodies[0]
	var box: AABB = b0.get_meta("inside")
	_put(b0.global_transform * Vector3(0.0, box.position.y + 0.05, box.end.z - 0.8), Aboard.yaw_of(b0.global_basis))
	me._aboard_state["body"] = b0          # (riding it, as one who boarded at a station: carried from this step)
	me._aboard_state["prev"] = b0.global_transform
	me._aboard_state["v"] = Vector3.ZERO
	return bodies


func _put(at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")
	me._aboard_state.erase("v_seen")


## Which car's inside holds a point (or the nearest), how far out of it, and whether it is under its floor.
static func where_in(bodies: Array, p: Vector3) -> Array:
	var best := 0
	var out := INF
	for k in bodies.size():
		var d := Aboard.reach(bodies[k], p + Vector3.UP * 0.1)
		if d < out:
			out = d
			best = k
	var body: Node3D = bodies[best]
	var local: Vector3 = body.global_transform.affine_inverse() * p
	var box: AABB = body.get_meta("inside")
	return [best, out, local.y < box.position.y - 0.5, local]


## Walks to the far end of car `goal` (dir -1 towards the last car, +1 back to car 0) and returns
## what it met.
func _walk(bodies: Array, goal: int, dir: float) -> Dictionary:
	var seen: Array = []
	var worst := 0.0
	var under := 0
	var hand := 0
	var last := str(me.aboard)
	var began: float = trains.now()
	var done := false
	me.auto_move = true
	while trains.now() - began < W * 0.5 and not done:
		await get_tree().physics_frame
		var w := where_in(bodies, me.global_position)
		var k: int = w[0]
		worst = maxf(worst, float(w[1]))
		if w[2]:
			under += 1
		if seen.is_empty() or seen[-1] != k:
			seen.append(k)
		var local: Vector3 = w[3]
		var want := Vector3(-local.x * 0.6, 0, dir).normalized()
		me.rotation.y = Aboard.yaw_of((bodies[k] as Node3D).global_basis) + atan2(-want.x, -want.z)
		var now_on := str(me.aboard)
		if now_on != last and last != "" and now_on != "":
			hand += 1
		last = now_on
		var box: AABB = (bodies[k] as Node3D).get_meta("inside")
		if k == goal and (local.z < box.position.z + 1.5 if dir < 0.0 else local.z > box.end.z - 1.5):
			done = true
	me.auto_move = false
	return {"done": done, "seen": seen, "worst": worst, "under": under, "hand": hand, "secs": trains.now() - began}


## Both ways; the verdict's numbers.
func _walk_both(bodies: Array) -> Dictionary:
	var n := bodies.size()
	for i in 20:
		await get_tree().physics_frame
	var a := await _walk(bodies, n - 1, -1.0)
	var b := await _walk(bodies, 0, 1.0)
	var ok: bool = a["done"] and b["done"] and a["seen"] == range(0, n) and b["seen"] == range(n - 1, -1, -1) \
		and maxf(a["worst"], b["worst"]) <= OUT_BAR and int(a["under"]) + int(b["under"]) == 0 and int(a["hand"]) + int(b["hand"]) == 2 * (n - 1)
	var say := "there %s in %.1f s, cars %s; back %s in %.1f s, cars %s; at most %.2f m out of the train (%.1f); %d steps under a floor; %d handovers (want %d)" % [
		"reached the far end" if a["done"] else "did NOT reach the far end", a["secs"], str(a["seen"]),
		"reached car 0's end" if b["done"] else "did NOT come back", b["secs"], str(b["seen"]),
		maxf(a["worst"], b["worst"]), OUT_BAR, int(a["under"]) + int(b["under"]), int(a["hand"]) + int(b["hand"]), 2 * (n - 1)]
	return {"ok": ok, "say": say}


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var waited := 0.0
	while gp == null and waited < 60.0:
		for p in main.players.get_children():
			if p.get("peer_id") != null and int(p.peer_id) != multiplayer.get_unique_id():
				gp = p
		await _wait(0.25)
		waited += 0.25
	if gp == null:
		_check(false, "T0 a guest joined (waited %.0f s)" % waited)
		return _end()
	await _wait(2.0)
	if trains.circuits.is_empty():
		_check(false, "T0 this map has a line with trains")
		return _end()
	# T1: the host walks.
	plan = _plan(trains.now() + LEAD)
	if plan.is_empty():
		_check(false, "T0 some train runs %.0f s without stopping" % W)
		return _end()
	var turns: Array = [float(plan[3])]
	print("TRAINTHROUGH host: %s train %d from %.1f, turning %.0f degrees in %.0f s" % [plan[0], int(plan[1]), float(plan[2]), float(plan[3]), W])
	Net.share("thr_plan", plan)
	Net.share("thr", "host")
	var bodies := await _board()
	if bodies.is_empty():
		_check(false, "T1 host walks: its train's cars never came")
	else:
		var r := await _walk_both(bodies)
		_check(r["ok"], "T1 host walks the train's length and back: " + str(r["say"]))
	# T2, T3: the guest walks, the host over the train, drawing it.
	plan = _plan(maxf(trains.now() + LEAD, float(plan[2]) + W + 5.0))
	turns.append(float(plan[3]))
	print("TRAINTHROUGH guest: %s train %d from %.1f, turning %.0f degrees in %.0f s" % [plan[0], int(plan[1]), float(plan[2]), float(plan[3]), W])
	var refused_was := int(gp.aboard_refused)
	report = {}
	Net.share("thr_plan", plan)
	Net.share("thr", "guest")
	var ride: String = plan[0]
	var n := int(plan[1])
	var names := _cars()
	var mid := int(names.size() / 2)
	while trains.now() < float(plan[2]) + W + 3.0 and report.is_empty():
		_put(trains.car_transform(ride, trains.train_at(ride, n), mid).origin + Vector3.UP * 8.0, 0.0)
		var bs: Array = []
		for nm in names:
			var b := Aboard.find(get_tree(), nm)
			if b != null:
				bs.append(b)
		drawn["bodies"] = bs if bs.size() == names.size() else []
		sampling = trains.now() >= float(plan[2]) + 0.5
		await get_tree().physics_frame
	sampling = false
	await _until(func(): return not report.is_empty(), 10.0)
	_check(bool(report.get("ok", false)), "T2 guest walks the train's length and back, on its own machine: " + str(report.get("say", "no report from the guest")))
	var seen: Array = drawn.get("seen", [])
	var refused := int(gp.aboard_refused) - refused_was
	var want := range(0, names.size()) + range(names.size() - 2, -1, -1)
	_check(int(drawn.get("frames", 0)) > 300 and float(drawn.get("worst", INF)) <= OUT_BAR and int(drawn.get("under", 0)) == 0 and seen == want and refused == 0,
		"T3 the host draws the walking guest in the train: %d frames, at most %.2f m out of the train (%.1f), %d frames under a floor, drawn aboard the cars %s (want %s), its claims or places refused %d times"
		% [int(drawn.get("frames", 0)), float(drawn.get("worst", INF)), OUT_BAR, int(drawn.get("under", 0)), str(seen), str(want), refused])
	_check(turns.min() >= MIN_TURN, "T4 each walk on a bend: the train turned %s degrees during the host's and the guest's (at least %.0f)" % [str(turns.map(func(x): return snappedf(x, 0.1))), MIN_TURN])
	Net.share("thr", "done")
	await _wait(1.0)
	_end()


func _process(_delta: float) -> void:
	if not sampling or gp == null or not is_instance_valid(gp):
		return
	var bodies: Array = drawn.get("bodies", [])
	if bodies.is_empty():
		return
	var w := where_in(bodies, gp.global_position)
	drawn["frames"] = int(drawn.get("frames", 0)) + 1
	drawn["worst"] = maxf(float(drawn.get("worst", 0.0)), float(w[1]))
	if w[2]:
		drawn["under"] = int(drawn.get("under", 0)) + 1
	var on := str(gp.aboard)
	var k := -1
	for i in bodies.size():
		if (bodies[i] as Node).name == on:
			k = i
	var seen: Array = drawn.get("seen", [])
	if k >= 0 and (seen.is_empty() or seen[-1] != k):
		seen.append(k)
	drawn["seen"] = seen


@rpc("any_peer", "reliable")
func _report(data: Dictionary) -> void:
	report = data


# --- the guest ---

func _guest() -> void:
	me.auto_move = false
	await _phase_is("guest", 240.0)
	if phase != "guest":
		print("TRAINTHROUGH guest: the host never sent it in")
		get_tree().quit()
		return
	var bodies := await _board()
	var r := {"ok": false, "say": "its train's cars never came"}
	if not bodies.is_empty():
		r = await _walk_both(bodies)
	print("TRAINTHROUGH guest own: ", r["say"])
	_report.rpc_id(1, r)
	await _phase_is("done", 30.0)
	await _wait(1.5)
	get_tree().quit()


func _phase_is(p: String, most: float) -> void:
	await _until(func(): return phase == p, most)


# --- both ---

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
	print("CHECK ", "ok" if ok else "FAIL", ": trainthrough, ", what)


func _end() -> void:
	if checks != 4:
		failed += 1
		print("CHECK FAIL: trainthrough, the host gave %d verdicts, 4 expected (a step did not run)" % checks)
	print("TRAINTHROUGH: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
