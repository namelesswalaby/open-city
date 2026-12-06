extends Node
## Test: a plain lane change does not tip a car, a touch does not turn a van over, and a hard
## hit still does (item 54; walaby's recording read in Windows 67; and walaby, 16:50: "the way
## the vehicles rolled was kinda funny, and as long as you land on your wheels it adds humor":
## so no ceiling on how far a car leans, only on tipping in a plain lane change).
##     -- --host --roll        (needs no window)
## On the airport's runway, where there is nothing to hit:
##   measure   each car's mass, centre of mass, how hard it is to roll (inertia about its long
##             axis), springs, and where the tyres' side force acts ("roll_influence")
##   lane      driven by the player's own controls at LANE_SPEED, the wheel swung one way and
##             back over LANE_TIME (a lane change of three to seven metres): it stays on its
##             wheels; and the keyboard's lane change (full lock TAP seconds each way): the same
##   lock      full lock at 13 m/s: measured, not judged
##   swipe     the van driven straight at 20 m/s; a pickup beside it comes across at SWIPE_IN
##             m/s and leans on it 0.4 s, with and without a barrier: the van stays on its wheels
##   tbone     a parked van hit square in the side by a pickup at TBONE m/s: it stays on its
##             wheels (it may slide and rock)
##   hard      the same at HARD m/s: it goes over
## Ends ROLL: PASS or FAIL. About six minutes. "--rollcom=Y" tries every car with its centre of
## mass Y up; "--rollcom=1.0" must FAIL (the 9 m/s t-bone turns the van over).
## Not yet: whether a car that flips lands on its wheels more often than on its roof.

const ROAD_Z := -400.0      # the airport's runway (see tools/handbrake.gd)
const RUNWAY_WEST := 1262.0
const CARS := ["base:sedan", "base:van", "base:pickup", "base:police_car", "base:police_van", "base:ambulance", "base:fire_engine", "base:army_truck"]
const LANE_SPEED := 22.0    # m/s, about 80 km/h
const LANE_TIME := 2.0      # seconds for the whole swing, left and back
const LANE_STEER := 0.12    # of the wheel at the top of the swing (a pad's stick pushed an eighth of the way)
const TAP := 0.35           # the keyboard's lane change: full lock this long one way, then the other
const SWIPE_IN := 3.0       # m/s across, the pickup into the van's side
const HARD := 22.0          # m/s, a pickup at 80 km/h into a parked van's side: it goes over (walaby, 16:50: "a hard hit still sending it over")
const TBONE := 9.0          # m/s, a pickup square into a parked van's side (about 32 km/h)

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	# "--rollcom=Y": try every car with its centre of mass this high (a measuring aid, not a setting)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rollcom="):
			for id: String in CARS + ["base:pickup"]:
				if Mods.defs.has(id):
					Mods.defs[id]["center_of_mass"] = [0.0, float(arg.get_slice("=", 1)), 0.0]
	for id: String in CARS:
		if not Mods.defs.has(id):
			_verdict(false, "%s is in the mods" % id)
			continue
		var lane: Dictionary = await _lane(id, _slot(), false)
		if lane.is_empty():
			_verdict(false, "%s: could be spawned and driven" % id)
			continue
		print("ROLL %s measure: %s" % [id, lane["measure"]])
		print("ROLL %s lane: %s" % [id, lane["out"]])
		var o: Dictionary = lane["out"]
		_verdict(o["v0"] > 12.0, "%s got up to speed (%.1f m/s: %.0f, or as fast as it goes in 15 s)" % [id, o["v0"], LANE_SPEED])
		_verdict(o["moved"] > 1.2,"%s: the swing moved it across, a lane change (%.1f m)" % [id, o["moved"]])
		_verdict(o["up"] > 0.9, "%s: stays on its wheels in the lane change (up %.2f)" % [id, o["up"]])
		var tap: Dictionary = await _lane(id, _slot(), true)
		if not tap.is_empty():
			var p: Dictionary = tap["out"]
			print("ROLL %s tap: %s" % [id, p])
			_verdict(p["up"] > 0.8, "%s: the keyboard's lane change (full lock %.2f s each way at %.0f m/s, %.1f m across) does not tip it (leant at most %.1f degrees, up %.2f)" % [id, TAP, p["v0"], p["moved"], p["lean"], p["up"]])
		var lock: Dictionary = await _lock(id, _slot())
		print("ROLL %s lock: %s" % [id, lock])
		# full lock at 13 m/s is measured, not judged: walaby, 16:50, likes a flip that lands on its wheels
	if Mods.defs.has("base:van") and Mods.defs.has("base:pickup"):
		for wall in [false, true]:
			var swipe: Dictionary = await _swipe(_slot(), wall)
			var where := " with a barrier on its other side" if wall else ""
			print("ROLL swipe%s: %s" % [where, swipe])
			_verdict(swipe.get("touched", false), "the pickup touched the van's side%s (closest %.2f m between their middles across)" % [where, swipe.get("gap", -1.0)])
			_verdict(swipe.get("up", -1.0) > 0.8 and swipe.get("end_up", -1.0) > 0.95, "a pickup touching a moving van's side at %.0f m/s across%s leaves it on its wheels (up %.2f at worst, %.2f after; leant at most %.1f degrees)" % [SWIPE_IN, where, swipe.get("up", -1.0), swipe.get("end_up", -1.0), swipe.get("lean", -1.0)])
		var tbone: Dictionary = await _tbone(_slot(), TBONE)
		print("ROLL tbone: %s" % tbone)
		_verdict(tbone.get("touched", false), "the pickup hit the parked van (it moved %.2f m)" % tbone.get("pushed", 0.0))
		_verdict(tbone.get("up", -1.0) > 0.8, "a pickup into a parked van's side at %.0f m/s leaves it on its wheels (up %.2f, leant at most %.1f degrees)" % [TBONE, tbone.get("up", -1.0), tbone.get("lean", -1.0)])
		var hard: Dictionary = await _tbone(_slot(), HARD)
		print("ROLL hard: %s" % hard)
		_verdict(hard.get("up", 1.0) < 0.5, "a hard hit still sends it over: a pickup into a parked van's side at %.0f m/s (up %.2f at worst, %.2f after; leant at most %.1f degrees)" % [HARD, hard.get("up", 1.0), hard.get("end_up", -1.0), hard.get("lean", -1.0)])
	print("ROLL: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


var _slots := 0


## Where the next run starts: three places along the runway in turn (each run needs about 250 m).
func _slot() -> float:
	_slots += 1
	return RUNWAY_WEST + 60.0 + 300.0 * float((_slots - 1) % 3)


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


## How it is built, as the physics engine has it.
func _measure(car: RigidBody3D) -> Dictionary:
	var state := PhysicsServer3D.body_get_direct_state(car.get_rid())
	var inv: Vector3 = state.inverse_inertia if state else Vector3.ZERO
	var w: VehicleWheel3D = car._rear[0] if not car._rear.is_empty() else null
	var ground_y := 0.0
	if w and w.is_in_contact():
		ground_y = car.to_local(w.get_contact_point()).y
	return {"mass": car.mass, "com": car.center_of_mass, "com_over_ground": snappedf(car.center_of_mass.y - ground_y, 0.01),
		"roll_inertia": snappedf(1.0 / inv.z, 1.0) if inv.z > 0.0 else -1.0,
		"springs": w.suspension_stiffness if w else -1.0, "max_force": w.suspension_max_force if w else -1.0,
		"roll_influence": w.wheel_roll_influence if w else -1.0}


static func lean_of(car: Node3D) -> float:
	return absf(rad_to_deg(asin(clampf(car.global_basis.x.y, -1.0, 1.0))))


func _up_to(car: Node3D, speed: float) -> float:
	var me: Node3D = main.local_player()
	var t := 0.0
	while car.linear_velocity.length() < speed and t < 15.0:
		me.auto_drive = Vector3(1, _straight(car), 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	# a moment at speed, straight, so the body settles before the swing
	var s := 0.0
	while s < 0.6:
		me.auto_drive = Vector3(0.4, _straight(car), 0)
		await get_tree().physics_frame
		s += get_physics_process_delta_time()
	return car.linear_velocity.length()


func _lane(id: String, from_x: float, tap: bool) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	var measure := _measure(car)
	var out := {"v0": await _up_to(car, LANE_SPEED), "lean": 0.0, "up": 1.0, "moved": 0.0}
	var z0: float = car.global_position.z
	var t := 0.0
	var span := TAP * 2.0 if tap else LANE_TIME
	while t < span + 1.5:
		var steer := LANE_STEER * sin(TAU * t / LANE_TIME) if t < LANE_TIME else _straight_at(car, car.global_position.z)
		if tap:
			steer = (1.0 if t < TAP else -1.0) if t < span else 0.0
		me.auto_drive = Vector3(0.4, steer, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["lean"] = maxf(out["lean"], lean_of(car))
		out["up"] = minf(out["up"], car.global_basis.y.y)
		out["moved"] = maxf(out["moved"], absf(car.global_position.z - z0))
	out["lean"] = snappedf(out["lean"], 0.1)
	await _leave(car)
	return {"measure": measure, "out": out}


func _lock(id: String, from_x: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	var out := {"v0": await _up_to(car, 13.0), "lean": 0.0, "up": 1.0}
	var t := 0.0
	while t < 2.0:
		me.auto_drive = Vector3(0.3, -1.0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["lean"] = maxf(out["lean"], lean_of(car))
		out["up"] = minf(out["up"], car.global_basis.y.y)
	out["lean"] = snappedf(out["lean"], 0.1)
	await _leave(car)
	return out


## The van driven straight; a driverless pickup beside it, going the same way, comes across
## at SWIPE_IN m/s until it touches, then is left alone (traffic changing lane into it). With
## "wall", a median barrier (0.8 m of concrete, a plain box) runs along the van's other side.
func _swipe(from_x: float, wall: bool) -> Dictionary:
	var me: Node3D = main.local_player()
	var van: Node3D = await _spawn("base:van", Vector3(from_x, 0.6, ROAD_Z))
	if van == null:
		return {}
	var barrier: StaticBody3D = null
	if wall:
		barrier = StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(400.0, 0.8, 0.4)
		shape.shape = box
		barrier.add_child(shape)
		get_tree().current_scene.add_child(barrier)
		barrier.global_position = main.ground(Vector3(from_x + 180.0, 0.0, ROAD_Z - 1.85)) + Vector3(0, 0.4, 0)
	var v0 := await _up_to(van, 20.0)
	var beside: Vector3 = main.ground(van.global_position + Vector3(0, 0, 3.4)) + Vector3(0, 0.1, 0)
	var pickup: RigidBody3D = await _spawn_free("base:pickup", Transform3D(van.global_basis, beside))
	var out := {"v0": v0, "touched": false, "gap": 99.0, "lean": 0.0, "up": 1.0, "end_up": 1.0}
	if pickup == null:
		await _leave(van)
		if barrier:
			barrier.queue_free()
		return out
	var t := 0.0
	var leaning := 99.0
	while t < 4.0:
		me.auto_drive = Vector3(0.5, _straight(van), 0)
		var gap := absf(pickup.global_position.z - van.global_position.z)
		if gap < 1.95 and not out["touched"]:       # the two bodies are 1.9 m wide: they have met
			out["touched"] = true
			leaning = t + 0.4
		if t < leaning:     # it comes across at the van's speed along, and leans on it for 0.4 s after they meet (a driver steering into it)
			pickup.linear_velocity = Vector3(van.linear_velocity.x, pickup.linear_velocity.y, -SWIPE_IN)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["gap"] = minf(out["gap"], gap)
		out["lean"] = maxf(out["lean"], lean_of(van))
		out["up"] = minf(out["up"], van.global_basis.y.y)
	out["end_up"] = van.global_basis.y.y
	out["lean"] = snappedf(out["lean"], 0.1)
	out["gap"] = snappedf(out["gap"], 0.01)
	main.rpc_id(1, "request_remove", str(pickup.name))
	await _leave(van)
	if barrier:
		barrier.queue_free()
	return out


## A parked van, and a pickup driven square into its side.
func _tbone(from_x: float, speed: float) -> Dictionary:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(from_x - 4.0, 1.0, ROAD_Z - 20.0))
	await _wait(2.5)
	var where: Vector3 = main.ground(Vector3(from_x, 0.6, ROAD_Z))
	var van: RigidBody3D = await _spawn_free("base:van", Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	var from: Vector3 = main.ground(Vector3(from_x, 0.6, ROAD_Z + 7.0)) + Vector3(0, 0.1, 0)
	var pickup: RigidBody3D = await _spawn_free("base:pickup", Transform3D(Basis(Vector3.UP, PI), from))
	var out := {"touched": false, "pushed": 0.0, "lean": 0.0, "up": 1.0}
	if van == null or pickup == null:
		return out
	await _wait(0.8)
	var at0: Vector3 = van.global_position
	var t := 0.0
	var hit := false
	while t < 3.5:
		if not hit:
			pickup.linear_velocity = Vector3(0, pickup.linear_velocity.y, -speed)
			hit = pickup.global_position.z - van.global_position.z < 0.95 + 2.6 + 0.2
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		out["lean"] = maxf(out["lean"], lean_of(van))
		out["up"] = minf(out["up"], van.global_basis.y.y)
	out["end_up"] = van.global_basis.y.y
	out["pushed"] = snappedf((van.global_position - at0).length(), 0.01)
	out["touched"] = out["pushed"] > 0.2
	out["lean"] = snappedf(out["lean"], 0.1)
	main.rpc_id(1, "request_remove", str(pickup.name))
	main.rpc_id(1, "request_remove", str(van.name))
	await _wait(0.4)
	return out


func _spawn_free(id: String, xform: Transform3D) -> RigidBody3D:
	main.rpc_id(1, "request_spawn", id, xform)
	var t := 0.0
	var car: Node3D = null
	while car == null and t < 1.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		car = main.find_entity(id, xform.origin, 2.0)
	return car as RigidBody3D


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)               # the airport is built round the player
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("ROLL ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		print("ROLL ", id, ": could not get in")
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me.auto_hand = 0.0
	me._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


func _straight(car: Node3D) -> float:
	return _straight_at(car, ROAD_Z)


func _straight_at(car: Node3D, z: float) -> float:
	return clampf((car.global_position.z - z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
