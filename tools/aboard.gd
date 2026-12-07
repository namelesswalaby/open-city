extends Node
## Check: aboard, a player kept in a moving thing's own space (core/aboard.gd; the metro's L6,
## DEVLOG Iteration 228, Part 7). Both copies run it, the host and one guest:
##     host:   -- --host --aboard --lag=150 [--port=N]
##     guest:  -- --join=127.0.0.1 --aboard --lag=150 [--port=N] [--aboard-break=world]
## A test car (a floor, two walls with a door in the right one, a roof: 2.7 m by 19.5 m inside)
## runs round a 150 m bend at 22 m/s, worked out on each machine from the clock, as a train will
## be. The host leads with a shared value ("aboard"); it ends with ABOARD: PASS or FAIL.
##   A1 both players stand in the car: each is aboard on its own machine, and the host takes the
##      guest's claim.
##   A2 the host's own lap (one full turn of the bend): it drifts under 5 cm in the car's space,
##      never leaves its inside, and its facing in the car's space stays within 1 degree.
##   A3 the guest's own lap, the same, reported to the host.
##   A4 the host sees the guest within 0.3 m in the car's space (with --lag=150), standing and
##      crouch-walking up and down the car (2 m/s: at full pace, 5 m/s, the lag itself is 0.375 m).
##   A5 a claim from 150 m away (the guest lies, Aboard.forge) is refused, and the guest is not
##      drawn in the car.
##   A6 the host walks out of the door at speed: it keeps the car's speed in the air (its speed
##      along the car's way at least 90% of the car's until it lands).
## Made fault: --aboard-break=world on the guest (or on the host, which hands it to the guest, as
## tools/sweep.py gives a break) sends the guest's place in the world's space: A1 and A4
## must FAIL. --aboard-carry=godot on either copy leaves that copy's carrying to Godot's
## following of a moving floor (measured, DEVLOG).

const Aboard := preload("res://core/aboard.gd")

const AT := Vector3(300.0, 400.0, -300.0)    # the bend's middle: high over the map, out of the city's way
const R := 150.0                             # the bend's radius
const V := 22.0                              # the car's speed
const RAMP := 3.0                            # seconds to get up to it
const LAP := RAMP * 0.5 + TAU * R / V         # (seconds from the start until one full turn is done)
const FLOOR := 1.0                           # the car's floor above the ground plate
const INSIDE := AABB(Vector3(-1.35, 0.0, -9.75), Vector3(2.7, 2.3, 19.5))
const HOST_AT := Vector3(0.0, 0.05, -6.0)    # in the car's space
const GUEST_AT := Vector3(0.0, 0.05, 5.0)
const WALK_FROM := 16.0                      # seconds into the lap the guest crouch-walks...
const WALK_TO := 26.0                        # ...until

var main: Node
var me: Node3D
var car: AnimatableBody3D
var failed := 0
var checks := 0
var phase := ""
var t0 := -1.0                               # the clock's time the car set off (shared), -1 standing
var gp: Node3D                               # (the host: the guest's player)
var report := {}                             # (the host: what the guest sent)
var seen: Array = []                         # (the host: [clock, local] of the guest as drawn here)
var mine: Array = []                         # (each: [clock, local, facing] of its own player)


func _ready() -> void:
	name = "AboardCheck"                      # (the same path on both machines: the guest reports to it)
	process_physics_priority = -100           # the car moves before the players do
	process_priority = 1000                   # what is drawn is measured after everything has moved


func run(m: Node) -> void:
	main = m
	var broken := false
	for arg in OS.get_cmdline_user_args():
		if arg == "--aboard-break=world":
			broken = true
		elif arg.begins_with("--aboard-carry="):
			Aboard.conf()["carry"] = arg.get_slice("=", 1)
	Aboard.lag_world = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	_course()
	Net.shared_changed.connect(func(key, value):
		if key == "aboard":
			phase = str(value)
		elif key == "aboard_t0":
			t0 = float(value)
		elif key == "aboard_break" and not multiplayer.is_server():
			Aboard.break_world = bool(value))
	# The made fault is the guest's to make. Given to the host (as the sweep gives it), the host
	# hands it to the guest as a shared value; given to the guest, the guest makes it.
	if broken and multiplayer.is_server():
		Net.share("aboard_break", true)
	elif broken or bool(Net.shared.get("aboard_break", false)):
		Aboard.break_world = true
	print("ABOARD carry: %s on this machine%s" % [Aboard.conf()["carry"], ", sending places in the world's space (made fault)" if Aboard.break_world else ""])
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the car, on both ---

func _course() -> void:
	var plate := StaticBody3D.new()
	_shape(plate, Vector3(0, -0.5, 0), Vector3(420, 1, 420))
	main.add_child(plate)
	plate.global_position = AT
	car = AnimatableBody3D.new()
	car.name = "AboardCar"
	car.sync_to_physics = true
	_shape(car, Vector3(0, -0.15, 0), Vector3(3.1, 0.3, 20.1))                # floor
	_shape(car, Vector3(0, INSIDE.end.y + 0.1, 0), Vector3(3.1, 0.2, 20.1))     # roof
	_shape(car, Vector3(-1.45, 1.15, 0), Vector3(0.2, 2.3, 20.1))               # the left wall
	_shape(car, Vector3(1.45, 1.15, -5.4), Vector3(0.2, 2.3, 9.3))               # the right wall, a door 1.5 m wide in the middle
	_shape(car, Vector3(1.45, 1.15, 5.4), Vector3(0.2, 2.3, 9.3))
	_shape(car, Vector3(1.45, 2.2, 0), Vector3(0.2, 0.2, 1.5))                   # (over the door: 2.1 m clear)
	_shape(car, Vector3(0, 1.15, -9.95), Vector3(3.1, 2.3, 0.2))                 # the ends
	_shape(car, Vector3(0, 1.15, 9.95), Vector3(3.1, 2.3, 0.2))
	car.set_meta("inside", INSIDE)
	car.add_to_group("walkable")
	main.add_child(car)
	car.global_transform = pose(0.0)


func _shape(body: Node3D, at: Vector3, size: Vector3) -> void:
	var s := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	s.shape = box
	s.position = at
	body.add_child(s)


## Where the car is, s metres along the bend from where it stands.
static func pose(s: float) -> Transform3D:
	var a := s / R
	var z := Vector3(sin(a), 0, -cos(a))          # its back (it runs along -Z)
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
		car.global_transform = pose(along(_now() - t0) if t0 > 0.0 else 0.0)


func _process(_delta: float) -> void:
	if car == null or me == null or t0 <= 0.0 or not is_instance_valid(me) or not me.is_inside_tree():
		return
	var inv := car.global_transform.affine_inverse()
	mine.append([_now(), inv * me.global_position, wrapf(me.rotation.y - Aboard.yaw_of(car.global_basis), -PI, PI), me.aboard])
	if gp != null and is_instance_valid(gp):
		seen.append([_now(), inv * gp.global_position, gp.aboard])


## Of [clock, local, facing, aboard] samples from `from` to `to` seconds into the lap: the most
## the place moved from the first one, the most the facing turned, and the samples outside.
func _drift(samples: Array, from: float, to: float) -> Dictionary:
	var first = null
	var most := 0.0
	var turn := 0.0
	var out := 0
	var off := 0
	var n := 0
	for s in samples:
		var t: float = float(s[0]) - t0
		if t < from or t > to:
			continue
		n += 1
		if first == null:
			first = s
		most = maxf(most, Vector3(s[1]).distance_to(first[1]))
		turn = maxf(turn, absf(wrapf(float(s[2]) - float(first[2]), -PI, PI)))
		if Aboard.reach_local(car, Vector3(s[1]) + Vector3.UP * 0.1) > 0.0:
			out += 1
		if str(s[3]) != "AboardCar":
			off += 1
	return {"most": most, "turn": rad_to_deg(turn), "out": out, "off": off, "n": n}


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var gid := 0
	var waited := 0.0
	while gid == 0 and waited < 60.0:
		for p in main.players.get_children():
			if p.get("peer_id") != null and int(p.peer_id) != multiplayer.get_unique_id():
				gid = p.peer_id
		await _wait(0.25)
		waited += 0.25
	if gid == 0:
		_check(false, "A0 a guest joined (waited %.0f s)" % waited)
		return _end()
	gp = main.players.get_node(str(gid))
	await _wait(2.0)
	_place(me, HOST_AT, 0.0)
	Net.share("aboard", "place")
	await _wait(2.5)
	var took: bool = gp.aboard == "AboardCar" and gp._aboard_state.get("claim_ok", false)
	_check(me.aboard == "AboardCar" and took and gp.aboard_refused == 0,
		"A1 both stand in the car: the host aboard %s, the guest's claim %s, taken %s, refused %d times" % [me.aboard, gp.aboard, took, gp.aboard_refused])

	# The lap.
	mine.clear()
	seen.clear()
	Net.share("aboard_t0", _now() + 0.3)
	Net.share("aboard", "go")
	await _wait(LAP + 0.6)
	Net.share("aboard", "lap_end")
	var d := _drift(mine, 0.3, LAP)
	_check(d["most"] < 0.05 and d["out"] == 0 and d["off"] == 0 and d["turn"] < 1.0 and d["n"] > 600,
		"A2 the host's own lap (%.0f m round a %.0f m bend at %.0f m/s): it moved %.3f m in the car's space (0.05), its facing turned %.2f degrees (1), outside the inside %d and not aboard %d of %d frames" % [TAU * R, R, V, d["most"], d["turn"], d["out"], d["off"], d["n"]])
	await _until(func(): return not report.is_empty(), 15.0)
	if report.is_empty():
		_check(false, "A3 the guest's own lap: no report came")
		_check(false, "A4 what the host sees of the guest: no report came to compare with")
	else:
		var g: Dictionary = report["drift"]
		_check(g["most"] < 0.05 and g["out"] == 0 and g["off"] == 0 and g["turn"] < 1.0 and g["n"] > 300,
			"A3 the guest's own lap, standing (the walk left out): it moved %.3f m in the car's space (0.05), its facing turned %.2f degrees (1), outside the inside %d and not aboard %d of %d frames" % [g["most"], g["turn"], g["out"], g["off"], g["n"]])
		var a4 := _compare(report["track"])
		_check(a4["stand"] <= 0.3 and a4["walk"] <= 0.3 and a4["n"] > 600 and gp.aboard_refused == 0,
			"A4 the host sees the guest in the car's space (lag %d ms): at most %.3f m from where the guest is, standing (0.3); crouch-walking, drawn %d ms late and then at most %.3f m from where it was (0.3; %.3f m before the delay is taken out); over %d drawn frames; claims refused %d" % [int(Net.lag * 1000.0), a4["stand"], a4["late"], a4["walk"], a4["walk_raw"], a4["n"], gp.aboard_refused])

	# A forged claim.
	var refused_was: int = gp.aboard_refused
	Net.share("aboard", "forge")
	var worst_in := INF
	var t := 0.0
	await _wait(1.5)
	while t < 2.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		worst_in = minf(worst_in, Aboard.reach(car, gp.global_position))
	_check(gp.aboard_refused > refused_was and worst_in > 3.0,
		"A5 the guest claims to be in the car from %.0f m away: refused %d times, drawn at least %.1f m from the car's inside" % [Aboard.reach(car, gp.global_position), gp.aboard_refused - refused_was, worst_in])

	# Stepping off at speed.
	Net.share("aboard", "stepoff")
	_place(me, Vector3(0.6, 0.05, 0.0), -PI * 0.5)
	await _wait(0.5)
	var on_before: bool = me.aboard == "AboardCar"
	me.auto_move = true
	var left := false
	var least := INF
	var steps := 0
	var was: Vector3 = me.global_position
	t = 0.0
	while t < 4.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var v: Vector3 = (me.global_position - was) * 60.0
		was = me.global_position
		if me.aboard == "" and not left:
			left = true
			continue
		if left:
			if me.is_on_floor():
				if steps > 0:
					break
				continue
			var fwd := -car.global_basis.z
			least = minf(least, v.dot(fwd))
			steps += 1
	me.auto_move = false
	_check(on_before and left and steps >= 5 and least >= 0.9 * V,
		"A6 the host walks out of the door at %.0f m/s: aboard before %s, off %s, its speed along the car's way at least %.1f m/s (%.1f) over %d steps in the air" % [V, on_before, left, least, 0.9 * V, steps])
	Net.share("aboard", "done")
	await _wait(0.5)
	_end()


## The guest's own track [clock, local, ...] against what the host drew of it at the same clock
## (both copies run on one machine, so they read one clock). Standing, the two are compared as
## they are. Walking, what is drawn is where the guest was a moment ago (the network's delay, the
## same on still ground): the delay that fits best is found (0 to 400 ms) and what is left after
## it is judged, so a place wrong in the car's space shows and a late one does not.
func _compare(track: Array) -> Dictionary:
	var stand := _worst(track, 0.0, false)
	var walk_raw := _worst(track, 0.0, true)
	var best := INF
	var late := 0
	for ms in range(0, 401, 10):
		var w := _worst(track, ms / 1000.0, true)
		if float(w["e"]) < best:
			best = w["e"]
			late = ms
	return {"stand": stand["e"], "walk": best, "walk_raw": walk_raw["e"], "late": late, "n": int(stand["n"]) + int(walk_raw["n"])}


func _worst(track: Array, shift: float, walking: bool) -> Dictionary:
	var worst := 0.0
	var n := 0
	var j := 0
	for s in seen:
		var c: float = float(s[0])
		var lt := c - t0
		if lt < 1.0 or lt > LAP or str(s[2]) == "":
			continue
		if (lt >= WALK_FROM and lt <= WALK_TO + 0.5) != walking:
			continue
		var at := c - shift
		while j + 1 < track.size() and float(track[j + 1][0]) < at:
			j += 1
		if j + 1 >= track.size():
			break
		var a: Array = track[j]
		var b: Array = track[j + 1]
		var f := clampf((at - float(a[0])) / maxf(float(b[0]) - float(a[0]), 0.0001), 0.0, 1.0)
		worst = maxf(worst, Vector3(s[1]).distance_to(Vector3(a[1]).lerp(Vector3(b[1]), f)))
		n += 1
	return {"e": worst, "n": n}


@rpc("any_peer", "reliable")
func _report(data: Dictionary) -> void:
	report = data


# --- the guest ---

func _guest() -> void:
	await _phase("place")
	_place(me, GUEST_AT, 0.0)
	await _phase("go")
	while t0 <= 0.0:
		await get_tree().physics_frame
	# Crouch-walk up and down the car from WALK_FROM to WALK_TO into the lap.
	while _now() - t0 < WALK_FROM:
		await get_tree().physics_frame
	me.stance = "crouch"
	me.auto_move = true
	var turn_at := _now() + 1.5
	while _now() - t0 < WALK_TO and phase == "go":
		await get_tree().physics_frame
		if _now() >= turn_at:
			me.rotation.y += PI
			turn_at = _now() + 3.0
	me.auto_move = false
	await _phase("lap_end")
	var a := _drift(mine, 0.3, WALK_FROM)
	var b := _drift(mine, WALK_TO + 2.0, LAP)
	var both := {"most": maxf(a["most"], b["most"]), "turn": maxf(a["turn"], b["turn"]), "out": a["out"] + b["out"], "off": a["off"] + b["off"], "n": a["n"] + b["n"]}
	var track: Array = []
	for s in mine:
		track.append([s[0], s[1]])
	print("ABOARD guest: own lap moved %.3f m standing, facing turned %.2f degrees, outside %d, off %d of %d" % [both["most"], both["turn"], both["out"], both["off"], both["n"]])
	_report.rpc_id(1, {"drift": both, "track": track})
	await _phase("forge")
	me.stance = ""
	_place(me, Vector3.ZERO, 0.0, true)
	await _wait(1.0)
	Aboard.forge = "AboardCar"
	await _wait(3.0)
	Aboard.forge = ""
	await _phase("done")
	await _wait(2.0)
	get_tree().quit()


# --- both ---

func _phase(p: String) -> void:
	var t := 0.0
	while phase != p and t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0


## Put a player at a place in the car's space (or, with ground, on the plate at the bend's middle).
func _place(who: Node3D, at: Vector3, yaw: float, ground := false) -> void:
	if ground:
		who.global_position = AT + Vector3(0, 0.05, 0)
		who.rotation.y = yaw
	else:
		who.global_position = car.global_transform * at
		who.rotation.y = Aboard.yaw_of(car.global_basis) + yaw
	who.velocity = Vector3.ZERO
	who._ride_v = Vector3.ZERO
	who._aboard_state.erase("body")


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
	print("CHECK ", "ok" if ok else "FAIL", ": aboard, ", what)


func _end() -> void:
	if checks != 6:
		failed += 1
		print("CHECK FAIL: aboard, the host gave %d verdicts, 6 expected (a step did not run)" % checks)
	print("ABOARD: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
