extends Node
## Development tool, the guest's half of tools/lag.ps1: how long after a guest touches the
## controls does its own car answer, and how well does the guest's car agree with the host's?
##     host:   --headless -- --host --rule=base:traffic=0 --rule=base:pedestrians=0 [--lagtest] [--lag-break=speed]
##             (with --lagtest the host closes itself when its guest has gone)
##     guest:  -- --join=127.0.0.1 --lagtest [--lag=MILLISECONDS] [--no-predict]
## The guest asks for a saloon on a straight road, gets in as a player does, and then five
## times over: stands still, puts its foot down (how long until the car has moved half a
## millimetre on this machine?), holds a low speed, turns the wheel (how long until the
## car has turned a twentieth of a degree?), brakes to a stop. At the end it waits and
## compares where the car is here with where the host says it is. (The thresholds are
## small because a car takes time to get going even with no network at all: 2 cm from
## rest is a tenth of a second of pure inertia. After each go the car is steered back onto
## its lane and along the road, or five goes leave it ten metres off and pointing at the
## buildings. The whole drive is about 110 m of straight road.)
## Then on foot: it fires a pistol five times at a barrel (how long from the trigger to the
## shot being shown on this machine?), picks the barrel up as a player does, and five times
## turns its view 20 degrees (how long until the barrel it carries has moved?), then leaves
## the barrel frozen in the air and compares where it is here with where the host has it.
## Prints LAG lines; ends with LAG: PASS or FAIL. With --no-predict (the old way: nothing
## of the guest's moves or shows until the host says so) little is judged, the numbers are
## for comparing.

const START := Vector3(-34.0, 0.0, 53.5)      # the east-going lane of a straight road
const TRIALS := 5

var main: Node
var failed := 0
var _carrier: Node3D          # with no window a player has no camera, so this tool does the carrying for it
var _carrying: Node3D


## The host given --lagtest too: it judges nothing, and closes itself once its guest has come and gone.
func _host_half() -> void:
	while multiplayer.get_peers().is_empty():
		await _wait(0.5)
	while not multiplayer.get_peers().is_empty():
		await _wait(0.5)
	print("LAG host: the guest has gone (the guest judges)")
	get_tree().quit(0)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host_half()
		return
	await _wait(2.0)
	var me: Node3D = main.local_player()
	me.global_position = main.ground(START + Vector3(0, 1.0, 4.5))      # on the pavement beside it
	main.city.refresh()
	await _wait(1.5)
	var at: Vector3 = main.ground(START) + Vector3.UP * 0.5
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis.looking_at(Vector3(-1, 0, 0), Vector3.UP), at))      # (a vehicle's front is +Z)
	var car: Node3D = null
	for attempt in 40:
		await _wait(0.1)
		car = main.find_entity("base:sedan", at, 3.0)
		if car:
			break
	if car == null:
		print("LAG FAIL: no car arrived")
		print("LAG: FAIL")
		get_tree().quit()
		return
	await _wait(1.0)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	for attempt in 60:
		await _wait(0.05)
		if me.vehicle == car:
			break
	print("LAG at the wheel: %s; pretending the network takes %.0f ms there and back; this guest simulates its own car: %s" % [me.vehicle == car, Net.lag * 1000.0, Net.predict])
	var nb: Node = car.get_node("NetBody")
	var go: Array = []           # ms from foot down to 2 cm moved
	var turn: Array = []         # ms from wheel turned to half a degree turned
	var way := 1.0               # which way the heading goes for the wheel at +1 (found out in the first go)
	for trial in TRIALS:
		me.auto_drive = Vector3(0, 0, 1)
		await _wait(2.6 + Net.lag)
		var rest: Vector3 = car.position
		var creep := 0.0             # how far a car standing on its brakes wanders in a third of a second
		for frame in 20:
			await get_tree().physics_frame
			creep = maxf(creep, car.position.distance_to(rest))
		rest = car.position
		var began := Time.get_ticks_usec()
		me.auto_drive = Vector3(1, 0, 0)
		var took := -1.0
		for frame in 120:
			await get_tree().physics_frame
			if car.position.distance_to(rest) > maxf(0.0005, creep * 3.0):
				took = (Time.get_ticks_usec() - began) / 1000.0
				break
		go.append(took)
		await _wait(0.3)
		me.auto_drive = Vector3(0.3, 0, 0)
		await _wait(0.6 + Net.lag)
		# The wheel one way for a fixed time, then the other way for as long, so the car
		# ends up pointing along the road again however slowly it answered.
		var side := 1.0 if trial % 2 == 0 else -1.0
		var heading := _heading(car)
		var drift := 0.0             # how much the heading wanders with the wheel straight, a frame
		for frame in 6:
			await get_tree().physics_frame
			drift = maxf(drift, absf(angle_difference(heading, _heading(car))))
			heading = _heading(car)
		began = Time.get_ticks_usec()
		me.auto_drive = Vector3(0.3, side * 0.5, 0)      # (half lock: at full lock the car swings two metres sideways, and the kerb is nearer than that)
		took = -1.0
		for frame in 36:
			await get_tree().physics_frame
			if took < 0.0 and absf(angle_difference(heading, _heading(car))) > maxf(deg_to_rad(0.05), drift * 3.0):
				took = (Time.get_ticks_usec() - began) / 1000.0
		turn.append(took)
		var went := angle_difference(heading, _heading(car))
		if absf(went) > 0.01:
			way = signf(went) * side
		me.auto_drive = Vector3(0.3, -side * 0.5, 0)
		await _wait(0.6)
		var swung: float = car.position.z - START.z
		await _straighten(me, car, way, 2.5)
		print("LAG the route, go %d: the wheel took the car %.1f degrees round and %.2f m off its lane; steered back to %.2f m off it, %.1f degrees off the road's line, at %.1f m/s, %.0f m along" % [
			trial + 1, absf(rad_to_deg(went)), absf(swung), absf(car.position.z - START.z), absf(rad_to_deg(angle_difference(PI / 2.0, _heading(car)))), car.linear_velocity.length(), car.position.x - START.x])
		me.auto_drive = Vector3(0.3, 0, 0)
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(3.0 + Net.lag)
	var apart: float = car.position.distance_to(nb.net_pos)
	var st: Dictionary = car.predict_stats
	go.sort()
	turn.sort()
	print("LAG foot down to the car moving, on this machine: %s ms (middle one %.0f)" % [go.map(func(v): return roundi(v)), go[TRIALS / 2]])
	print("LAG wheel turned to the car turning: %s ms (middle one %.0f)" % [turn.map(func(v): return roundi(v)), turn[TRIALS / 2]])
	print("LAG at rest at the end the car here is %.3f m from where the host has it" % apart)
	if Net.predict:
		var avg: float = st["sum"] / maxf(1.0, st["matched"])
		print("LAG simulated here for %d steps; the host answered %d times, %d of them matched to a step remembered here; apart by %.3f m on average, %.3f m at worst; put right a little %d times, jumped %d times; the pairing of the two machines' steps was settled %d times" % [
			st["steps"], st["replies"], st["matched"], avg, st["worst"], st["pulls"], st["snaps"], st.get("gaps", 0)])
		_say(me.vehicle == car and car.predicting, "the guest's own car is simulated on its machine")
		_say(go[0] >= 0.0 and go[TRIALS / 2] <= 110.0, "the car moves within 110 ms of the foot going down, whatever the network (%.0f ms; a car's own inertia is most of that)" % go[TRIALS / 2])
		_say(turn[0] >= 0.0 and turn[TRIALS / 2] <= 70.0, "and turns within 70 ms of the wheel (%.0f ms)" % turn[TRIALS / 2])
		_say(st["matched"] >= st["replies"] * 0.9 and st["replies"] >= 100, "the host's answers are matched to steps remembered here (%d of %d)" % [st["matched"], st["replies"]])
		_say(st["snaps"] == 0, "the car never had to jump to where the host had it (%d jumps)" % st["snaps"])
		_say(st["worst"] <= 1.0 and avg <= 0.2, "the two machines' cars stay together (%.3f m apart on average, %.3f m at worst)" % [avg, st["worst"]])
		_say(apart <= 0.15, "and end in the same place (%.3f m apart)" % apart)
	else:
		_say(me.vehicle == car and not car.predicting, "the old way: the car here moves only when the host says")
	# The hard case: things the two machines cannot agree about at once. On this machine
	# everything else is a puppet of the host's; on the host the car shoves it. A crate in
	# the lane (driven through here, knocked away there), then a parked car (a wall here,
	# shunted there).
	var ahead: Vector3 = car.global_basis.z * Vector3(1, 0, 1)
	ahead = ahead.normalized()
	var flat: Vector3 = car.position * Vector3(1, 0, 1)             # (main.ground adds the ground's height to the y it is given)
	var crate_at: Vector3 = main.ground(flat + ahead * 9.0 + Vector3.UP * 0.6)
	var parked_at: Vector3 = main.ground(flat + ahead * 22.0 + Vector3.UP * 0.5)
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), crate_at))
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(car.global_basis, parked_at))
	await _wait(1.5 + Net.lag)
	var crate: Node3D = main.find_entity("base:crate", crate_at, 2.0)
	var parked: Node3D = null
	for e in get_tree().get_nodes_in_group("vehicles"):
		if e != car and e.position.distance_to(parked_at) < 3.0:
			parked = e
	var crate_from: Vector3 = crate.position if crate else Vector3.ZERO
	var parked_from: Vector3 = parked.position if parked else Vector3.ZERO
	var before: Dictionary = st.duplicate()
	st["worst"] = 0.0
	me.auto_drive = Vector3(1, 0, 0)
	var top := 0.0
	var t := 0.0
	var set_off: Vector3 = car.position
	var off_line: float = rad_to_deg(absf(angle_difference(_heading(car), PI / 2.0)))      # (the road runs east)
	var began_ms := Time.get_ticks_msec()
	var wheel_lost := 0
	while t < 3.2:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		top = maxf(top, car.linear_velocity.length() if car.predicting else 0.0)
		if me.vehicle != car or not car.predicting:
			wheel_lost += 1
	# (Kept for the day this goes wrong again: once in about nine runs the car stopped 5 m on, short of the crate.)
	print("LAG ramming, the run-up: %.1f m in %d steps and %d ms, doing %.1f m/s at the end; pointing %.1f degrees off the road's line at the start; not at the wheel for %d steps; the car is at %s" % [
		car.position.distance_to(set_off), roundi(t * 60.0), Time.get_ticks_msec() - began_ms, car.linear_velocity.length(), off_line, wheel_lost, car.position.snappedf(0.1)])
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(3.5 + Net.lag)
	var crash_apart: float = car.position.distance_to(nb.net_pos)
	if crate and parked:
		print("LAG ramming: reached %.1f m/s; the crate ended %.1f m from where it stood and the parked car %.1f m; the two machines' cars were %.2f m apart at worst, put right a little %d times, jumped %d times; at rest afterwards %.3f m apart, and %.1f m from the parked car" % [
			top, crate.position.distance_to(crate_from), parked.position.distance_to(parked_from), st["worst"], st["pulls"] - before["pulls"], st["snaps"] - before["snaps"], crash_apart, car.position.distance_to(parked.position)])
	if Net.predict:
		_say(crate != null and parked != null and top > 6.0, "ramming: a crate and a parked car were put in the way and the car got up to speed")
		_say(crate != null and crate.position.distance_to(crate_from) > 1.0, "ramming: the crate was knocked away (the host's car hit it; this machine's drove through)")
		_say(parked != null and parked.position.distance_to(parked_from) > 0.5, "ramming: the parked car was shunted")
		_say(st["snaps"] - before["snaps"] <= 2, "ramming: the car jumped to the host's place at most twice (%d)" % (st["snaps"] - before["snaps"]))
		_say(crash_apart <= 0.2, "ramming: and both machines end with the car in the same place (%.3f m apart)" % crash_apart)
		_say(parked != null and car.position.distance_to(parked.position) > 2.5, "ramming: not inside the parked car")
	me._use()
	await _wait(1.0)
	_say(not car.predicting and car.freeze, "out of the car, it is the host's to move again")
	await _hands(me)
	await _taken_again(me, car)
	print("LAG: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The wheel handed to a guest: its own car starts on this machine from the speed the host shares
## (core/vehicle.gd request_enter and _set_predicting). The guest backs the car away, gets out with it
## still moving, and gets in again once the host has it at rest. On the first step simulated here the
## car must be at rest too, not doing the speed the last drive ended with.
## (Host switch --lag-break=speed: the host leaves the shared speed as the last drive left it: must FAIL.)
## On the way, "bailed out": the brake lights of the car the guest has just left, moving, stay off while it
## is pulled to the host's place. (Guest switch --lag-break=lights: must FAIL, with --lag=100 and without.)
func _taken_again(me: Node3D, car: Node3D) -> void:
	if not Net.predict:
		return
	var nb: Node = car.get_node("NetBody")
	await _beside(me, car)
	if not await _get_in(me, car):
		_say(false, "taken again: the guest could get back into its car")
		return
	me.auto_drive = Vector3(-1, 0, 0)       # (backwards: the crate and the parked car are ahead)
	await _wait(2.0)
	var left_at: float = car.linear_velocity.length()
	# The brake lights, as this machine shows them (core/car_lights.gd): off while the car gathers speed,
	# and still off in the half second after the handover, while the car is pulled to the host's place.
	# (Counted from the handover, not from asking to get out: with the network late that comes after. Not longer:
	# a car rolling with nobody in it slows by about 3 m/s each second, which is where the brake lights
	# come on for anybody's car, the host's too, from about half a second on.)
	var lamps = car.get("lights_look")
	if lamps != null and "--lag-break=lights" in OS.get_cmdline_user_args():
		lamps.break_handover = true
	var lit_before: bool = lamps != null and lamps.braking
	me._use()
	me.auto_drive = Vector3.ZERO
	var lit_after := false
	var after := 0                           # steps since this machine stopped simulating the car
	for _i in 180:
		await get_tree().physics_frame
		if lamps != null and lamps._brake_hold > 0.0:
			lit_after = true
		after += int(not car.predicting)
		if after >= 30:
			break
	_say(lamps != null and not lit_before and after >= 30 and not lit_after, "bailed out: the brake lights of the car just left did not come on from its being pulled to the host's place (lights there: %s; on before: %s; on in the 0.5 s after: %s)" % [lamps != null, lit_before, lit_after])
	var still := 0
	var last: Vector3 = nb.net_pos
	for _i in 900:                           # at most 15 s for the host to bring the car to rest with nobody in it
		await get_tree().physics_frame
		still = still + 1 if nb.net_pos.distance_to(last) < 0.0005 else 0
		last = nb.net_pos
		if still >= 60:
			break
	await _wait(0.5 + Net.lag)
	await _beside(me, car)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	var first := -1.0
	for _i in 240:
		await get_tree().physics_frame
		if car.predicting:
			first = car.linear_velocity.length()
			break
	print("LAG taken again: left moving at %.1f m/s; the host had it at rest %s; on its first step simulated here it was doing %.2f m/s" % [left_at, still >= 60, first])
	_say(left_at >= 2.0 and still >= 60, "taken again: the car was left moving (%.1f m/s) and the host brought it to rest" % left_at)
	_say(first >= 0.0 and first <= 1.0, "taken again: the car starts here from the host's speed, at rest, not from the speed it was left at (%.2f m/s on its first step)" % first)
	await _wait(0.5)
	me._use()
	await _wait(0.5)


## Stands the player beside the car, and waits for the host to have them there.
func _beside(me: Node3D, car: Node3D) -> void:
	var at: Vector3 = car.global_position + car.global_basis.x * 2.5
	me.global_position = main.ground(Vector3(at.x, 1.0, at.z))
	await _wait(1.0 + Net.lag)


func _get_in(me: Node3D, car: Node3D) -> bool:
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	for attempt in 60:
		await _wait(0.05)
		if me.vehicle == car and car.predicting:
			return true
	return false


## On foot: the guest's own shots, and the thing it carries.
func _hands(me: Node3D) -> void:
	var combat: Node = main.combat
	var west := Vector3(-1, 0, 0)
	me.global_position = main.ground(START + Vector3.UP * 1.0)      # in the road, looking back up it, away from the cars
	me.rotation.y = PI / 2.0
	me.pitch = 0.1
	if me.pivot:
		me.pivot.rotation.x = 0.1
	var barrel_at: Vector3 = main.ground(START + west * 6.0 + Vector3.UP * 0.6)
	await _wait(1.0 + Net.lag)       # (the host must have this player here first: it refuses a thing asked for out of reach of where it has them)
	main.rpc_id(1, "request_spawn", "base:barrel", Transform3D(Basis(), barrel_at))
	await _wait(1.5 + Net.lag)
	var barrel: Node3D = main.find_entity("base:barrel", barrel_at, 2.0)
	if barrel == null:
		_say(false, "on foot: a barrel to shoot at and carry arrived")
		return
	var barrel_from: Vector3 = barrel.position
	var net: Node = barrel.get_node("NetBody")

	# Shots. The time is taken from the trigger to this machine showing the shot.
	var seen_before: int = combat.stats["seen"]
	var shown: Array = []
	for trial in TRIALS:
		var had: int = combat.stats["seen"]
		var began := Time.get_ticks_usec()
		combat.pull_trigger("base:pistol", barrel.position)
		var took := -1.0
		for frame in 240:
			if int(combat.stats["seen"]) > had:
				took = (Time.get_ticks_usec() - began) / 1000.0
				break
			await get_tree().process_frame
		shown.append(took)
		await _wait(0.7)
	await _wait(1.0 + Net.lag)
	var cs: Dictionary = combat.stats
	var shots_shown: int = int(cs["seen"]) - seen_before
	var shoved: float = barrel.position.distance_to(barrel_from)
	shown.sort()
	print("LAG trigger to the shot being shown on this machine: %s ms (middle one %.1f); %d shots shown for %d fired; shown at once %d, the host answered %d of those, shown late %d, never answered %d; the barrel was shoved %.2f m (by the host: only its shots hit)" % [
		shown.map(func(v): return snappedf(v, 0.1)), shown[TRIALS / 2], shots_shown, TRIALS, cs["own_at_once"], cs["own_echoes"], cs["own_late"], cs["own_unanswered"], shoved])
	_say(shots_shown == TRIALS, "shots: each one is shown once on the machine that fired it (%d for %d)" % [shots_shown, TRIALS])
	_say(shoved > 0.02, "shots: the host decided what they hit (the barrel was shoved %.2f m)" % shoved)
	if Net.predict:
		_say(shown[0] >= 0.0 and shown[TRIALS - 1] <= 5.0, "shots: shown within 5 ms of the trigger, whatever the network (slowest %.1f ms)" % shown[TRIALS - 1])
		_say(int(cs["own_at_once"]) == TRIALS and int(cs["own_echoes"]) == TRIALS and int(cs["own_late"]) == 0, "shots: the host's word of each came and was let by (%d of %d)" % [cs["own_echoes"], TRIALS])

	# Carrying. Picked up the way the player's own code does it, then the view is turned.
	# (Once the barrel has stopped rolling from the shots: picked up while it rolls, the host's
	# copy sets off from further on than this machine had seen, and the two take different lines.)
	var still := 0
	for frame in 600:
		var was: Vector3 = net.net_pos
		await get_tree().physics_frame
		still = still + 1 if was.distance_to(net.net_pos) < 0.001 else 0
		if still > 30:
			break
	await _wait(0.2 + Net.lag)
	me.hold_dist = 3.0
	if me.cam:
		me.held = barrel
	else:
		_carrier = me
		_carrying = barrel
		get_tree().physics_frame.connect(_carry)
	barrel.pick_up()
	# (Let it arrive from wherever the shots left it before timing anything.)
	var arrived := 0
	for frame in 480:
		await get_tree().physics_frame
		arrived = arrived + 1 if barrel.position.distance_to(_wanted(me)) < 0.05 else 0
		if arrived > 20:
			break
	var moved: Array = []
	for trial in TRIALS:
		await _wait(1.2 + Net.lag)
		var rest: Vector3 = barrel.position
		var wander := 0.0
		for frame in 20:
			await get_tree().physics_frame
			wander = maxf(wander, barrel.position.distance_to(rest))
		rest = barrel.position
		var began := Time.get_ticks_usec()
		me.rotation.y += deg_to_rad(20.0) * (1.0 if trial % 2 == 0 else -1.0)
		var took := -1.0
		for frame in 120:
			await get_tree().physics_frame
			if barrel.position.distance_to(rest) > clampf(wander * 3.0, 0.005, 0.3):
				took = (Time.get_ticks_usec() - began) / 1000.0
				break
		moved.append(took)
	await _wait(1.2 + Net.lag)
	var wanted: Vector3 = _wanted(me)
	var held_off: float = barrel.position.distance_to(wanted)
	var carried: bool = barrel.carried_here
	if me.cam:
		me._release(true)
	else:
		get_tree().physics_frame.disconnect(_carry)
		barrel.let_go(true)
	await _wait(1.5 + Net.lag)
	var k: Dictionary = barrel.carry_stats
	var left_apart: float = barrel.position.distance_to(net.net_pos)
	moved.sort()
	print("LAG view turned to the carried barrel moving, on this machine: %s ms (middle one %.0f); moved here for %d steps; held %.3f m from where it was wanted; the host's copy was never further than %.2f m from where this one had been; the host knew better %d times, refused %d; let go frozen in the air: handed back after %d ms, now %.3f m from where the host has it and %.3f m from where it was wanted" % [
		moved.map(func(v): return roundi(v)), moved[TRIALS / 2], k["steps"], held_off, k["worst"], k["host_knew_better"], k["refused"], k["handed_back_after"], left_apart, barrel.position.distance_to(wanted)])
	_say(left_apart <= 0.05 and barrel.position.distance_to(wanted) <= 0.2 and not barrel.carried_here, "carrying: let go, the barrel is where the host froze it, which is where it was wanted (%.3f m and %.3f m)" % [left_apart, barrel.position.distance_to(wanted)])
	if Net.predict:
		_say(carried, "carrying: the barrel is moved on the machine of the guest carrying it")
		_say(moved[0] >= 0.0 and moved[TRIALS / 2] <= 50.0, "carrying: the barrel moves within 50 ms of the view turning, whatever the network (%.0f ms)" % moved[TRIALS / 2])
		_say(int(k["host_knew_better"]) == 0 and int(k["refused"]) == 0, "carrying: the host's copy went where this one had been, all the way (never further than %.2f m from it; the host knew better %d times, refused %d)" % [k["worst"], k["host_knew_better"], k["refused"]])
	else:
		_say(not carried, "the old way: the barrel here moves only when the host says")


## Where a player holds what it carries: as core/player.gd works it out from its camera,
## or the same from its facing when there is no window and so no camera.
func _wanted(me: Node3D) -> Vector3:
	if me.cam:
		return me.cam.global_position - me.cam.global_basis.z * (me.hold_dist + me.arm.get_hit_length())
	var yaw: float = me.rotation.y
	var up: float = me.pitch
	return me.global_position + Vector3.UP * 1.6 + Vector3(-sin(yaw) * cos(up), sin(up), -cos(yaw) * cos(up)) * float(me.hold_dist)


func _carry() -> void:
	_carrying.carry(_wanted(_carrier))


## Brings the car back onto its lane and along the road, slowly. `way` is which way the
## heading goes for the wheel at +1.
func _straighten(me: Node3D, car: Node3D, way: float, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var want := PI / 2.0 + clampf((car.position.z - START.z) * 0.15, -0.35, 0.35)      # (east, leaning back towards the lane)
		var err := angle_difference(want, _heading(car))
		me.auto_drive = Vector3(0.2 if car.linear_velocity.length() < 4.0 else 0.0, clampf(-way * err * 3.0, -1.0, 1.0), 0)


func _heading(car: Node3D) -> float:
	return atan2(car.global_basis.z.x, car.global_basis.z.z)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _say(ok: bool, what: String) -> void:
	print("LAG %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
