extends Node
## Check: a guest standing still is drawn standing still (item 211; walaby, hosting with a playtester
## as the guest, 2026-12-07 evening: "they're standing still, but from my screen it looks like they're
## moving around and walking a lot and jittering near the same location", the guest on a metro car at
## night, looking out of a window). Both copies run it, the host and one guest:
##     host:   -- --host --stillguest --lag=150 [--port=N]
##     guest:  -- --join=127.0.0.1 --stillguest --lag=150 [--port=N]
## Two real metro cars (core/trains.gd's _make_car), coupled by an open gangway, run round a 300 m
## bend high over the map, posed on each machine from the clock, as aboard.gd's test car is. The
## guest stands still, its hands off everything, in each place in turn; the host draws it as it draws
## any other player (core/aboard.gd in a car, the synchroniser's place on foot) and measures each frame
## what it drew, in the space of what carries it, with the figure's own walk (core/figure.gd stride(),
## called here as a headless copy draws no limbs):
##   G1 on foot   on still ground
##   G2 standing  in the back car, the car standing, at a window, facing out
##   G3 moving    the same, the cars at 20 m/s
##   G5 crossed   at 20 m/s, walked from the back car through the gangway into the next, then still
##                (the fault walaby saw: the host refused the next car's claim, judging it from where
##                the guest was before boarding, and drew them at the world places they sent)
##   G4 real      with --stillguest-real (and --map=base:region on both): a real train of the first
##                ride, boarded at a stop, through its going and 25 s on (not in the sweep: 2 minutes)
## Each: drawn never more than 5 cm from where it was first drawn in that place (level), the walk
## cycle under a tenth of a stride's worth (its `_stroke` wound on under 0.3 rad), the figure's speed
## never over 0.05 m/s; in a car, drawn aboard it every frame. The guest's own body is measured too
## and printed (STILL guest own ...), to tell a guest that moves from a host that draws it moving.
## Made faults (on the host; it hands a nudge on to the guest):
##   --stillguest-break=claim  core/aboard.gd's claims judged as before item 211: G5 FAILs
##   --stillguest-break=nudge  the guest's body nudged 6 cm one way and back every half second, as a
##                             body that cannot settle would be: G1, G2, G3 and G5 FAIL
## Ends with STILLGUEST: PASS or FAIL.

const Aboard := preload("res://core/aboard.gd")

const AT := Vector3(-300.0, 440.0, -300.0)   # the bend's middle: high over the map, away from the other tools' courses
const R := 300.0
const V := 20.0
const RAMP := 3.0
const FLOOR := 0.0                          # (the car's own floor height is its file's: core/trains.gd car_inside)
const SETTLE := 1.5                         # seconds after being put somewhere before measuring
const MEASURE := 5.0                        # seconds measured in each place
const SPREAD_BAR := 0.05
const STROKE_BAR := 0.3
const SPEED_BAR := 0.05

var main: Node
var me: Node3D
var car: AnimatableBody3D                   # StillCar_0
var car2: AnimatableBody3D                  # StillCar_1, coupled ahead of it
var step := 20.0                            # metres from one car's middle to the next's
var gp: Node3D
var phase := ""
var t0 := -1.0
var broken := false
var failed := 0
var checks := 0
var sampling := ""                          # the place being measured ("" none)
var drawn: Array = []                       # host: [local place, figure speed, stroke wound on, aboard] each frame
var own: Array = []                         # guest: its own place in the same space each frame
var report := {}
var refused_was := 0                        # host: the guest's aboard_refused when it was last put somewhere
var real := false                          # --stillguest-real: G4 too, a real train on its line (the region's)
var plan: Array = []                        # G4: [ride, train, when it stops (trains' clock), when it goes]


func _ready() -> void:
	name = "StillGuestCheck"
	process_physics_priority = -100           # the car moves before the players do
	process_priority = 1000                   # what is drawn is measured after everything has moved


func run(m: Node) -> void:
	main = m
	broken = "--stillguest-break=nudge" in OS.get_cmdline_user_args()
	if "--stillguest-break=claim" in OS.get_cmdline_user_args():
		Aboard.break_claim = true        # (the host's judging of claims, as before item 211)
	real = "--stillguest-real" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	_course()
	Net.shared_changed.connect(func(key, value):
		if key == "still":
			phase = str(value)
		elif key == "still_t0":
			t0 = float(value)
		elif key == "still_claim_break" and bool(value):
			Aboard.break_handover = true
		elif key == "still_plan":
			plan = value
		elif key == "still_break":
			broken = broken or bool(value))
	if multiplayer.is_server():
		if broken:
			Net.share("still_break", true)
		if Aboard.break_claim:
			Net.share("still_claim_break", true)      # (the guest's handing on from car to car, as before item 211)
		await _host()
	else:
		broken = broken or bool(Net.shared.get("still_break", false))
		Aboard.break_handover = Aboard.break_handover or bool(Net.shared.get("still_claim_break", false))
		await _guest()


func _course() -> void:
	var plate := StaticBody3D.new()
	var ps := CollisionShape3D.new()
	var pb := BoxShape3D.new()
	pb.size = Vector3(2.0 * R + 100.0, 1.0, 2.0 * R + 100.0)
	ps.shape = pb
	plate.add_child(ps)
	main.add_child(plate)
	plate.global_position = AT + Vector3(0, -0.5, 0)
	var trains: Node = main.trains
	var form: Dictionary = trains._car_of({"car": "base:metro_car"})
	step = float(form["length"]) + float(form["gap"])
	car = trains._make_car(form, true, false)         # (car 0, the back one: its front end an open gangway)
	car.name = "StillCar_0"
	main.add_child(car)
	car2 = trains._make_car(form, false, true)        # (car 1, ahead of it: its back end open)
	car2.name = "StillCar_1"
	main.add_child(car2)
	_physics_process(0.0)


static func pose(s: float) -> Transform3D:
	var a := s / R
	var z := Vector3(sin(a), 0, -cos(a))
	var x := Vector3.UP.cross(z)
	return Transform3D(Basis(x, Vector3.UP, z), AT + Vector3(R * cos(a), FLOOR, R * sin(a)))


static func along(t: float) -> float:
	if t <= 0.0:
		return 0.0
	if t < RAMP:
		return V * t * t / (2.0 * RAMP)
	return V * (t - RAMP * 0.5)


func _now() -> float:
	return Time.get_unix_time_from_system()


func _physics_process(_delta: float) -> void:
	if car != null:
		var s := along(_now() - t0) if t0 > 0.0 else 0.0
		car.global_transform = pose(s)
		car2.global_transform = pose(s + step)        # (ahead: the cars run along their -z)


func _process(delta: float) -> void:
	if car == null:
		return
	if gp != null and is_instance_valid(gp):
		var fig = gp.get("figure")
		var stroke_was := 0.0
		if fig != null and DisplayServer.get_name() == "headless":
			stroke_was = fig._stroke
			fig.stride(delta)            # (with a window the figure does it in its own _process)
		if sampling != "":
			var on: Node3D = Aboard.find(get_tree(), str(gp.aboard))
			var at: Vector3 = gp.global_position if on == null else on.global_transform.affine_inverse() * gp.global_position
			var wound: float = 0.0 if fig == null else wrapf(float(fig._stroke) - stroke_was, -PI, PI)
			drawn.append([at, 0.0 if fig == null else float(fig.speed), absf(wound), str(gp.aboard)])
	elif sampling != "" and me != null:
		var on2: Node3D = Aboard.find(get_tree(), str(me.aboard))
		own.append(me.global_position if on2 == null else on2.global_transform.affine_inverse() * me.global_position)


## The most a list of places moves (level) from its first, and the rest of the frames' measures.
static func spread(places: Array) -> float:
	var most := 0.0
	for p in places:
		var d: Vector3 = Vector3(p) - Vector3(places[0])
		d.y = 0.0
		most = maxf(most, d.length())
	return most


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
		_check(false, "G0 a guest joined (waited %.0f s)" % waited)
		return _end()
	await _wait(2.0)
	# The host stands out of the way, on the plate.
	me.global_position = AT + Vector3(-40, 0.05, 0)
	me.velocity = Vector3.ZERO
	await _place_and_measure("foot", "G1 on foot", false)
	await _place_and_measure("stand", "G2 standing in the car, the car standing, at a window", true)
	Net.share("still_t0", _now() + 0.2)
	await _wait(RAMP + 1.0)
	await _place_and_measure("moving", "G3 standing in the car at %.0f m/s, at a window" % V, true, false)
	await _place_and_measure("cross", "G5 standing in the next car at %.0f m/s, after walking into it through the gangway" % V, true, true, 6.0, "StillCar_1")
	if real:
		await _real_host()
	Net.share("still", "done")
	await _wait(1.0)
	_end()


func _place_and_measure(where: String, what: String, in_car: bool, place := true, settle := SETTLE, car_name := "StillCar_0") -> void:
	report = {}
	refused_was = int(gp.aboard_refused)
	Net.share("still", where if place else where + "_keep")
	await _wait(settle + 0.3)               # (and half the testing lag to arrive)
	drawn.clear()
	sampling = where
	Net.share("still", where + "_measure")
	await _wait(MEASURE)
	sampling = ""
	Net.share("still", where + "_end")
	await _until(func(): return str(report.get("where", "")) == where, 10.0)
	report["car"] = car_name
	_judge(what, in_car)


## The verdict on what was drawn while `sampling`, against the guest's own report.
func _judge(what: String, in_car: bool) -> void:
	var places: Array = []
	var top := 0.0
	var wound := 0.0
	var off := 0
	for s in drawn:
		places.append(s[0])
		top = maxf(top, float(s[1]))
		wound += float(s[2])
		if in_car and str(s[3]) != str(report.get("car", "StillCar")):
			off += 1
	var sp := spread(places) if not places.is_empty() else INF
	var guest_says := "the guest's own body moved %.3f m in %d frames" % [float(report.get("spread", -1.0)), int(report.get("n", 0))] if not report.is_empty() else "no report from the guest"
	var refused := int(gp.aboard_refused) - refused_was
	_check(drawn.size() > 100 and sp <= SPREAD_BAR and top <= SPEED_BAR and wound <= STROKE_BAR and off == 0 and refused == 0,
		"%s: drawn at most %.3f m from where it was first drawn (%.2f), the figure's speed at most %.3f m/s (%.2f), its walk cycle wound on %.2f rad (%.1f), not aboard %d of %d frames, the host refused its claim or place %d times since it was put there (0); %s"
		% [what, sp, SPREAD_BAR, top, SPEED_BAR, wound, STROKE_BAR, off, drawn.size(), refused, guest_says])


@rpc("any_peer", "reliable")
func _report(data: Dictionary) -> void:
	report = data


# --- the guest ---

func _guest() -> void:
	me.auto_move = false
	for where in ["foot", "stand", "moving", "cross"]:
		await _phase_starts(where)
		if phase == where:
			if where == "foot":
				_put(AT + Vector3(0, 0.05, 0), 0.0)
			elif where == "cross":
				# From the front of car 0, walk ahead through the gangway, 2.5 m into car 1, and stop.
				var b0: AABB = car.get_meta("inside")
				var b1: AABB = car2.get_meta("inside")
				_put(car.global_transform * Vector3(0.0, b0.position.y + 0.05, b0.position.z + 2.5), Aboard.yaw_of(car.global_basis))
				await _wait(0.3)
				me.auto_move = true
				var walked := 0.0
				while walked < 5.0 and not (me.aboard == "StillCar_1" and (car2.global_transform.affine_inverse() * me.global_position).z < b1.end.z - 2.5):
					await get_tree().physics_frame
					walked += 1.0 / 60.0
				me.auto_move = false
				print("STILL guest crossed: aboard '%s' after %.1f s" % [me.aboard, walked])
			else:
				var box: AABB = car.get_meta("inside")
				_put(car.global_transform * Vector3(box.end.x - 0.45, box.position.y + 0.05, box.position.z + 2.0), Aboard.yaw_of(car.global_basis) - PI * 0.5)
		await _phase_is(where + "_measure")
		own.clear()
		sampling = where
		var steps := 0
		while phase == where + "_measure":
			await get_tree().physics_frame
			steps += 1
			if broken and steps % 30 == 0:      # (the made fault: a body that cannot settle, 6 cm one way and back)
				me.global_position += me.global_basis.x * (0.06 if (steps / 30) % 2 == 1 else -0.06)
		sampling = ""
		print("STILL guest own %s: moved %.3f m in %d frames, aboard '%s', at %s, on the floor %s, held %d" % [where, spread(own) if not own.is_empty() else -1.0, own.size(), me.aboard, str(me.global_position.snapped(Vector3.ONE * 0.01)), me.is_on_floor(), int(me._held_for_ground)])
		_report.rpc_id(1, {"where": where, "spread": spread(own) if not own.is_empty() else -1.0, "n": own.size()})
	if real:
		await _real_guest()
	await _phase_is("done")
	await _wait(1.5)
	get_tree().quit()


func _put(at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")


func _phase_starts(where: String) -> void:
	var t := 0.0
	while phase != where and phase != where + "_keep" and t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _phase_is(p: String) -> void:
	var t := 0.0
	while phase != p and t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0


# --- G4: a real train ---

## The first stop of some train of the first ride, from 20 s on, long enough to board in.
func _real_plan() -> Array:
	var trains: Node = main.trains
	for w in 600:
		if not trains.circuits.is_empty():
			break
		await get_tree().physics_frame
	if trains.circuits.is_empty():
		return []
	var ride: String = trains.circuits.keys()[0]
	var c: Dictionary = trains.circuits[ride]
	var from: float = trains.now() + 20.0
	for n in int(c["n"]):
		var t := from
		while t < from + float(c["period"]):
			var at: Dictionary = trains.train_at(ride, n, t)
			if str(at.get("station", "")) != "" and float(at["dur"]) - float(at["u"]) >= 6.0 and float(at["u"]) < 0.5:
				return [ride, n, t, t + float(at["dur"]) - float(at["u"])]
			t += 0.1
	return []


## Each machine: hold its player over the stopped train's second car until it is there, then
## put it in (the guest at a window, the host 4 m down the aisle). Returns the car's name.
func _board(guest: bool) -> String:
	var trains: Node = main.trains
	var ride: String = plan[0]
	var k := mini(1, int(trains.circuits[ride]["cars"]) - 1)
	var name_of := "Train_%s_%d_%d" % [ride, int(plan[1]), k]
	var hover: Vector3 = trains.car_transform(ride, trains.train_at(ride, int(plan[1]), float(plan[2]) + 1.0), k).origin + Vector3.UP * 8.0
	while trains.now() < float(plan[2]) + 1.0:
		_put(hover, 0.0)
		await get_tree().physics_frame
	var body: Node3D = null
	for w in 300:
		body = Aboard.find(get_tree(), name_of)
		if body != null:
			break
		_put(hover, 0.0)
		await get_tree().physics_frame
	if body == null:
		print("STILL %s: no car %s came" % ["guest" if guest else "host", name_of])
		return ""
	var box: AABB = body.get_meta("inside")
	if guest:
		_put(body.global_transform * Vector3(box.end.x - 0.45, box.position.y + 0.05, box.position.z + 2.0), Aboard.yaw_of(body.global_basis) - PI * 0.5)
	else:
		_put(body.global_transform * Vector3(0.0, box.position.y + 0.05, box.position.z + 6.0), Aboard.yaw_of(body.global_basis))
	return name_of


func _real_host() -> void:
	plan = await _real_plan()
	if plan.is_empty():
		_check(false, "G4 a real train: no ride or no stop found on this map")
		return
	Net.share("still_plan", plan)
	refused_was = int(gp.aboard_refused)
	Net.share("still", "real")
	var car_name := await _board(false)
	var trains: Node = main.trains
	while trains.now() < float(plan[2]) + 3.5:
		await get_tree().physics_frame
	report = {}
	drawn.clear()
	sampling = "real"
	while trains.now() < float(plan[3]) + 25.0:
		await get_tree().physics_frame
	sampling = ""
	Net.share("still", "real_end")
	await _until(func(): return str(report.get("where", "")) == "real", 10.0)
	report["car"] = car_name
	print("STILL host: in %s, aboard '%s'" % [car_name, me.aboard])
	_judge("G4 a real train (%s, train %d), standing at a window through its stop, its going and 25 s on" % [plan[0], int(plan[1])], true)


func _real_guest() -> void:
	await _phase_is("real")
	var car_name := await _board(true)
	while main.trains.now() < float(plan[2]) + 3.5:
		await get_tree().physics_frame
	own.clear()
	sampling = "real"
	await _phase_is("real_end")
	sampling = ""
	print("STILL guest own real: moved %.3f m in %d frames, aboard '%s' (put in %s)" % [spread(own) if not own.is_empty() else -1.0, own.size(), me.aboard, car_name])
	_report.rpc_id(1, {"where": "real", "spread": spread(own) if not own.is_empty() else -1.0, "n": own.size()})


# --- both ---

func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": stillguest, ", what)


func _end() -> void:
	var want := 5 if real else 4
	if checks != want:
		failed += 1
		print("CHECK FAIL: stillguest, the host gave %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("STILLGUEST: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
