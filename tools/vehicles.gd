extends Node
## Development tool: the vehicles that are not cars, each put through what it is for.
##     -- --host --vehicles             all of them (needs no window; in one it saves pictures to .test/vehicles/)
##     -- --host --vehicles=jet,tank    only those
## Each is spawned at the airport, the player gets in, and a script works the same controls
## a keyboard has. Prints one VEHICLES line per check with the numbers, and ends with
## VEHICLES: PASS or FAIL.
##   jet, airliner   stand on their wheels, take off inside the runway, climb, fly hands
##                   off, turn; the airliner then loses an engine and flies on on the other
##   motorcycle, dirtbike   stand up with nobody on, carry a whole rider whose hands
##                   reach the bars, get up to speed, lean into a turn, stop upright, stay
##                   down when knocked over and come up again when someone gets on
##   helicopter      sits on its skids, climbs, hovers hands off, flies forwards and
##                   holds its height, turns, stops by itself, and lands without harm
##   tank            turns its turret, fires and reloads, has armour, drives and turns on
##                   the spot; on a pad the right trigger drives it and does not fire, the
##                   gun's own button fires; and every vehicle with a gun has its gun on a
##                   pad input that none of its driving controls use

const RUNWAY_Z := -400.0          # the runway's centre line (it runs east-west)
const RUNWAY_WEST := 1262.0
const RUNWAY_EAST := 2238.0
const ALL := ["jet", "airliner", "motorcycle", "dirtbike", "helicopter", "tank"]

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _dt := 1.0 / 60.0
var _name := ""
var _died := 0                  # frames the player was dead at any point in the run (latched every physics frame)
var _told := ""                   # the last line the player was told (a refused spawn says why)


func _physics_process(_delta: float) -> void:
	if me != null and is_instance_valid(me) and me.dead:
		_died += 1


func run(m: Node, which: String) -> void:
	main = m
	Hooks.on("player_told", func(info): _told = str(info.get("text", "")))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	# The perimeter's beam (Iteration 640) draws an aircraft back inside at 14 m/s from 15 m short of the map's
	# edge: on this small map the jet and the airliner reach it in their hands-off flight or their turn, and the
	# check then measured the beam, not the aircraft (three verdicts red from Iteration 640). The beam has a
	# check of its own (tools/perimeter.gd). --keep-perimeter leaves it on: the turns must FAIL.
	if not OS.get_cmdline_user_args().has("--keep-perimeter"):
		Rules.set_value("base:perimeter", false)
	me = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 12.0))
	await _wait(3.0)               # the airport is built round the player
	var wanted: Array = Array(which.split(",", false)) if which != "" else ALL
	for kind in wanted:
		_name = str(kind)
		if not Mods.defs.has("base:" + _name) or not ALL.has(_name):
			_check("there is a vehicle called that", false)
			continue
		match _name:
			"jet", "airliner":
				await _aircraft()
			"motorcycle", "dirtbike":
				await _bike()
			"helicopter":
				await _helicopter()
			"tank":
				await _tank()
		await _put_away()
	print("VEHICLES: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	main.quit_quietly()


## Spawn base:<_name> at the east end of the runway, nose to the west, and get in.
func _board(yaw: float = -PI * 0.5) -> bool:
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(0.5)
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	_told = ""
	main.rpc_id(1, "request_spawn", "base:" + _name, Transform3D(Basis(Vector3.UP, yaw), where))
	await _wait(5.0)
	craft = main.find_entity("base:" + _name, where, 6.0)
	if craft == null:
		_check("it can be spawned (told: '%s'; near the place: %s)" % [_told, _near(where)], false)
		return false
	_rest = _height()
	if absf(_nose()) >= deg_to_rad(4.0) or absf(_bank()) >= deg_to_rad(1.5) or _height() >= 0.6:
		print("VEHICLES %s state: at %s, asked for at %s, near it: %s" % [_name, craft.global_position, where, _near(craft.global_position)])
	_check("stands on its wheels: nose %.1f degrees up, %.1f degrees of bank, zero %.2f m above the runway, moving %.2f m/s" % [
			rad_to_deg(_nose()), rad_to_deg(_bank()), _height(), craft.linear_velocity.length()],
		absf(_nose()) < deg_to_rad(4.0) and absf(_bank()) < deg_to_rad(1.5) and _height() < 0.6 and craft.linear_velocity.length() < 0.2)
	_check("its sound set is one the game has ('%s')" % craft.sound_set, craft.sound_set == "" or main.car_sound.sets.has(craft.sound_set))
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	if craft._driver_def.is_empty():        # (a tank: nobody to see, they are inside)
		_check("the player is at the controls", craft.driver_id != 0 and me.vehicle == craft)
	else:
		_check("the player is at the controls, and is seen there", craft.driver_id != 0 and me.vehicle == craft and craft.driver_seen()["who"] == craft.driver_id)
	await _shot("on_the_runway")
	return true


## What stands within 15 m of a place, for a failed line: name, distance, whether it is going.
func _near(at: Vector3) -> String:
	var out: Array = []
	for n in get_tree().get_nodes_in_group("vehicles") + main.entities.get_children() + main.players.get_children():
		if n is Node3D and n != craft and (n as Node3D).global_position.distance_to(at) < 15.0:
			out.append("%s %.1f m%s" % [n.name, (n as Node3D).global_position.distance_to(at), " (going)" if n.is_queued_for_deletion() else ""])
	return "nothing" if out.is_empty() else ", ".join(out)


func _put_away() -> void:
	me.auto_drive = null
	me.auto_aim = null
	# --force-death proves the latch: kill the player and wait, so the check must FAIL for the death.
	if OS.get_cmdline_user_args().has("--force-death"):
		main.combat.damage(me, 99999.0)
		await _wait(1.0)
	# Take the craft away without asking for the exit (the exit let the player fall from the air),
	# and stand the player on the ground in the same step.
	var gone: Node3D = craft
	craft = null
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	if is_instance_valid(gone):
		main.rpc_id(1, "request_remove", str(gone.name))
		await _wait(0.5)
		if is_instance_valid(gone):
			gone.queue_free()
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(1.0)
	_check("the player is alive after it, and was never dead at any moment of the run (%d frames dead)" % _died, not me.dead and _died == 0)


func _aircraft() -> void:
	if not await _board():
		return
	var stall: float = craft.fly.get("stall_speed", 25.0)
	var top: float = craft.fly.get("top_speed", 60.0)
	# Take-off: full throttle down the runway, the nose lifted at 1.15 times the stall speed.
	var from: Vector3 = craft.global_position
	var took := 0.0
	var off_at := -1.0
	var off_speed := 0.0
	var off_line := 0.0
	while took < 45.0 and is_instance_valid(craft) and _height() < 15.0:
		var v: float = craft.flight["airspeed"]
		var pull := 0.55 if v > stall * 1.15 else 0.0
		if off_at > 0.0:
			pull = _hold_speed(stall * 1.4)
		_fly(1.0, _hold_heading(-PI * 0.5), 0.0, pull)
		await get_tree().physics_frame
		took += _dt
		if off_at < 0.0:
			off_line = maxf(off_line, absf(craft.global_position.z - RUNWAY_Z))
			if _height() > _rest + 0.5:
				off_at = from.x - craft.global_position.x
				off_speed = v
	if not is_instance_valid(craft):
		_check("takes off inside the runway (it ran off the end and was wrecked)", false)
		return
	_check("takes off inside the runway: wheels off after %.0f m of its %.0f m at %.1f m/s (stall speed %.0f), %.1f s to 15 m up, never more than %.1f m off the centre line" % [
			off_at, RUNWAY_EAST - RUNWAY_WEST, off_speed, stall, took, off_line],
		off_at > 60.0 and off_at < 700.0 and off_speed > stall * 0.95 and took < 40.0 and off_line < 8.0)
	if not is_instance_valid(craft):
		return
	if off_at < 0.0:
		print("VEHICLES %s state: lost '%s', health %.0f, wrecked %s, speed %.1f, nose %.1f, at %s" % [_name, craft.lost, craft.health, str(craft.wrecked), craft.linear_velocity.length(), rad_to_deg(_nose()), str(craft.global_position)])
		return
	await _shot("taking_off")
	# Climb to 200 m.
	var climb_from := craft.global_position.y
	took = 0.0
	while took < 60.0 and _height() < 200.0:
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_speed(stall * 1.45))
		await get_tree().physics_frame
		took += _dt
	var climb := (craft.global_position.y - climb_from) / maxf(took, 0.01)
	_check("climbs: %.1f m/s upward at %.0f m/s of airspeed" % [climb, craft.flight["airspeed"]], climb > 3.0 and _height() >= 200.0)
	await _shot("climbing")
	# Levelled off, then hands off for 12 s.
	var level: float = craft.global_position.y
	took = 0.0
	while took < 8.0:
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_height(level))
		await get_tree().physics_frame
		took += _dt
	took = 0.0
	var low := _height()
	var most_bank := 0.0
	var most_nose := 0.0
	while took < 12.0:
		_fly(1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		low = minf(low, _height())
		most_bank = maxf(most_bank, absf(_bank()))
		most_nose = maxf(most_nose, absf(_nose()))
	_check("flies hands off for 12 s: never under %.0f m, bank never over %.1f degrees, nose never over %.1f degrees from level, %.0f m/s at the end (top speed %.0f)" % [
			low, rad_to_deg(most_bank), rad_to_deg(most_nose), craft.flight["airspeed"], top],
		most_bank < deg_to_rad(6.0) and most_nose < deg_to_rad(25.0) and low > 100.0 and not craft.flight["stalled"] and craft.flight["airspeed"] < top * 1.15)
	# A turn to the left at 30 degrees of bank for 10 s, holding height.
	var hold: float = craft.global_position.y
	var last := _heading()
	var turned := 0.0
	var worst := 0.0
	took = 0.0
	while took < 10.0:
		_fly(0.8, _hold_bank(deg_to_rad(-30.0)), 0.0, _hold_height(hold))
		await get_tree().physics_frame
		took += _dt
		turned += wrapf(_heading() - last, -PI, PI)
		last = _heading()
		worst = maxf(worst, absf(craft.global_position.y - hold))
	# (A level turn at 30 degrees of bank goes round at g x tan 30 / speed: the faster, the wider.)
	var due := 9.8 * tan(deg_to_rad(30.0)) / maxf(float(craft.flight["airspeed"]), 1.0) * 10.0
	_check("turns: %.0f degrees to the left in 10 s at 30 degrees of bank (%.0f would be a clean turn at %.0f m/s), height held within %.0f m" % [rad_to_deg(turned), rad_to_deg(due), craft.flight["airspeed"], worst],
		turned > due * 0.6 and turned < due * 1.5 and worst < 60.0)
	await _shot("turning")
	var engines: Array = craft.fly.get("engines", [])
	if engines.size() > 1:
		# One engine shot off: it flies on on the other, slower, with the nose pulled towards the gap.
		took = 0.0
		while took < 6.0:
			_fly(1.0, _hold_bank(0.0), 0.0, _hold_height(hold))
			await get_tree().physics_frame
			took += _dt
		var before: float = craft.flight["airspeed"]
		craft.hurt(float(craft.figure.def["parts"][str(engines[0])]["health"]) + 1.0, 0, {"part": str(engines[0])})      # (just what it can stand: more would wreck the aircraft too)
		took = 0.0
		low = _height()
		while took < 15.0:
			_fly(1.0, _hold_bank(0.0), 0.0, _hold_height(hold))
			await get_tree().physics_frame
			took += _dt
			low = minf(low, _height())
		_check("with %s gone it flies on on the other: %.0f m/s before, %.0f m/s after 15 s (stall speed %.0f), never under %.0f m, not wrecked" % [
				str(engines[0]), before, craft.flight["airspeed"], stall, low],
			craft.has_lost(str(engines[0])) and craft.flight["airspeed"] < before - 3.0 and craft.flight["airspeed"] > stall * 1.1 and low > 80.0 and not craft.wrecked)
		await _shot("one_engine")


func _bike() -> void:
	if not await _board():
		return
	var reach: Dictionary = craft.wheel_sweep()
	_check("a whole rider is on it, and the hands hold the bars from lock to lock: %d arms, %.3f m of reach to spare, hands never more than %.3f m off the grips" % [craft.wheel_seen()["arms"], reach["spare"], reach["off_hand"]],
		craft.wheel_seen()["arms"] == 2 and reach["spare"] > 0.0 and reach["off_hand"] < 0.01 and craft.get_node_or_null("Driver/body") != null)
	# Straight down the runway, flat out, for 7 s.
	var from: Vector3 = craft.global_position
	var took := 0.0
	var most_bank := 0.0
	while took < 7.0:
		me.auto_drive = Vector3(1.0, _hold_heading(-PI * 0.5), 0.0)
		await get_tree().physics_frame
		took += _dt
		most_bank = maxf(most_bank, absf(_bank()))
	var speed: float = craft.linear_velocity.length()
	_check("rides: %.1f m/s after 7 s and %.0f m, never more than %.1f degrees from upright going straight, nose %.1f degrees up at the end" % [speed, from.distance_to(craft.global_position), rad_to_deg(most_bank), rad_to_deg(_nose())],
		speed > 14.0 and speed < 60.0 and most_bank < deg_to_rad(5.0) and absf(_nose()) < deg_to_rad(6.0))      # (flat out it sits back on its rear spring a little)
	await _shot("riding")
	# A turn to the left for 2.5 s: it leans into it and goes round.
	var heading_from := _heading()
	took = 0.0
	var lean := 0.0
	var worst := 0.0
	while took < 2.5:
		me.auto_drive = Vector3(0.4, 1.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		lean = minf(lean, _bank())
		worst = maxf(worst, absf(_bank()))
		if absf(took - 1.5) < _dt * 0.6:
			await _shot("leaning")
	var turned := wrapf(_heading() - heading_from, -PI, PI)
	_check("turns left: leans %.0f degrees to the left, goes %.0f degrees round in 2.5 s, never over %.0f degrees, wheels on the ground (zero %.2f m up)" % [rad_to_deg(-lean), rad_to_deg(turned), rad_to_deg(worst), _height()],
		lean < deg_to_rad(-25.0) and turned > deg_to_rad(20.0) and worst < deg_to_rad(40.0) and _height() < _rest + 0.3)
	# Brakes on, steering straight: it stops, upright.
	took = 0.0
	from = craft.global_position
	while took < 8.0 and craft.linear_velocity.length() > 0.3:
		me.auto_drive = Vector3(0.0, 0.0, 1.0)
		await get_tree().physics_frame
		took += _dt
	await _wait(1.0)
	_check("stops: in %.1f s and %.0f m, and stands %.1f degrees from upright" % [took, from.distance_to(craft.global_position), rad_to_deg(absf(_bank()))],
		took < 7.0 and absf(_bank()) < deg_to_rad(4.0))
	# Nobody on it: it stands. Knocked over: it stays down. Someone gets on: it comes up.
	me.auto_drive = null
	craft.rpc_id(1, "request_exit")
	await _wait(2.0)
	_check("stands by itself with nobody on: %.1f degrees from upright" % rad_to_deg(absf(_bank())), craft.driver_id == 0 and absf(_bank()) < deg_to_rad(4.0))
	craft.apply_torque_impulse(craft.global_basis.z * craft.inertia.z * 12.0)      # (as a car clipping it would)
	var took_down := 0.0
	var peak := 0.0
	while took_down < 10.0 and (took_down < 2.0 or craft.linear_velocity.length() > 0.05 or craft.angular_velocity.length() > 0.05):
		await get_tree().physics_frame
		took_down += _dt
		peak = maxf(peak, absf(atan2(craft.global_basis.x.y, craft.global_basis.y.y)))
	var down := absf(atan2(craft.global_basis.x.y, craft.global_basis.y.y))
	_check("knocked over, it stays down: %.0f degrees over when it has come to rest after %.1f s (the furthest it went was %.0f), moving %.2f m/s" % [rad_to_deg(down), took_down, rad_to_deg(peak), craft.linear_velocity.length()], down > 1.0 and craft.linear_velocity.length() < 0.5)
	await _shot("down")
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(3.0)
	_check("someone gets on and it comes up: %.1f degrees from upright" % rad_to_deg(absf(_bank())), me.vehicle == craft and absf(_bank()) < deg_to_rad(5.0))


func _helicopter() -> void:
	if not await _board():
		return
	# The engine switched on (item 240), then nothing touched for 3 s: the rotor turns and it sits.
	craft.rpc_id(1, "request_engine", true)
	await _for(3.0, 0.0, 0.0, 0.0)
	_check("sits on its skids with the rotor turning (%.2f of flying speed) and the throttle centred: zero %.2f m up, moving %.2f m/s" % [craft.rotor_spin, _height(), craft.linear_velocity.length()],
		craft.rotor_spin > 0.99 and _height() < _rest + 0.1 and craft.linear_velocity.length() < 0.2)
	# Throttle forward for 6 s: it climbs.
	var from: float = craft.global_position.y
	await _for(6.0, 1.0, 0.0, 0.0)
	var climbed: float = craft.global_position.y - from
	_check("climbs: %.0f m in 6 s, %.1f m/s upward at the end, %.1f degrees from level" % [climbed, craft.linear_velocity.y, rad_to_deg(maxf(absf(_nose()), absf(_bank())))],
		climbed > 12.0 and climbed < 60.0 and absf(_nose()) < deg_to_rad(5.0) and absf(_bank()) < deg_to_rad(5.0))
	await _shot("climbing")
	# Hands off for 6 s: it stops climbing and hovers.
	await _for(3.0, 0.0, 0.0, 0.0)
	from = craft.global_position.y
	var at: Vector3 = craft.global_position
	await _for(3.0, 0.0, 0.0, 0.0)
	_check("hovers hands off: in 3 s it moves %.2f m up or down and %.2f m sideways" % [absf(craft.global_position.y - from), Vector2(craft.global_position.x - at.x, craft.global_position.z - at.z).length()],
		absf(craft.global_position.y - from) < 1.0 and Vector2(craft.global_position.x - at.x, craft.global_position.z - at.z).length() < 2.0)
	await _shot("hovering")
	# Nose down for 8 s: forwards, holding its height.
	from = craft.global_position.y
	await _for(8.0, 0.0, 0.0, -1.0)
	var top: float = craft.fly.get("top_speed", 50.0)
	_check("flies forwards: %.0f m/s after 8 s nose down (%.0f degrees), height changed by %.1f m; its top speed is %.0f" % [craft.flight["airspeed"], rad_to_deg(-_nose()), craft.global_position.y - from, top],
		craft.flight["airspeed"] > 20.0 and craft.flight["airspeed"] < top * 1.1 and _nose() < deg_to_rad(-10.0) and absf(craft.global_position.y - from) < 8.0)
	await _shot("forwards")
	# A turn to the left for 3 s while going forwards: it banks into it and comes round.
	var heading_from := _heading()
	var lean := 0.0
	var took := 0.0
	while took < 3.0:
		_fly(0.0, 1.0, 0.0, -1.0)
		await get_tree().physics_frame
		took += _dt
		lean = minf(lean, _bank())
	_check("turns left: %.0f degrees round in 3 s, banked %.0f degrees to the left" % [rad_to_deg(wrapf(_heading() - heading_from, -PI, PI)), rad_to_deg(-lean)],
		wrapf(_heading() - heading_from, -PI, PI) > deg_to_rad(40.0) and lean < deg_to_rad(-8.0) and lean > deg_to_rad(-45.0))
	await _shot("turning")
	# Hands off for 9 s: it levels and slows to a hover.
	await _for(9.0, 0.0, 0.0, 0.0)
	_check("left alone it stops: %.1f m/s after 9 s, %.1f degrees from level" % [craft.linear_velocity.length(), rad_to_deg(maxf(absf(_nose()), absf(_bank())))],
		craft.linear_velocity.length() < 6.0 and absf(_nose()) < deg_to_rad(4.0) and absf(_bank()) < deg_to_rad(4.0))
	# Throttle back until it is on the ground, then centred.
	var health: float = craft.health
	var worst := 0.0
	took = 0.0
	while took < 40.0 and _height() > _rest + 0.05:
		_fly(-1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		worst = maxf(worst, -craft.linear_velocity.y)
	await _for(2.0, 0.0, 0.0, 0.0)
	_check("lands: down in %.0f s, never sinking faster than %.1f m/s, no harm done (health %.0f of %.0f, lost '%s'), and sits %.1f degrees from level" % [took, worst, craft.health, health, craft.lost, rad_to_deg(maxf(absf(_nose()), absf(_bank())))],
		took < 39.0 and worst < 4.0 and is_equal_approx(craft.health, health) and craft.lost == "" and absf(_nose()) < deg_to_rad(5.0) and absf(_bank()) < deg_to_rad(5.0))
	await _shot("landed")


func _tank() -> void:
	_gun_controls()
	if not await _board():
		return
	me.auto_drive = Vector3.ZERO
	me.auto_aim = Vector2.ZERO
	var combat = main.combat
	# The turret: asked for a quarter turn to the left and the gun up, it gets there at its own speed.
	var low: float = craft.muzzle().origin.y
	me.auto_aim = Vector2(PI * 0.5, 0.2)
	await _wait(1.0)
	var part_way: float = craft.turret_at.x
	await _wait(2.0)
	var m: Transform3D = craft.muzzle()
	var points := atan2(m.basis.z.dot(craft.global_basis.x), m.basis.z.dot(craft.global_basis.z))
	_check("the turret turns at its own speed: %.0f degrees after 1 s, %.0f after 3 s (asked for 90); the gun points %.0f degrees left of the hull and its mouth is %.2f m higher" % [
			rad_to_deg(part_way), rad_to_deg(craft.turret_at.x), rad_to_deg(points), m.origin.y - low],
		part_way > 0.6 and part_way < 1.1 and absf(craft.turret_at.x - PI * 0.5) < 0.02 and absf(points - PI * 0.5) < 0.05 and m.origin.y - low > 0.6 and absf(craft.turret_at.y - 0.2) < 0.01)
	await _shot("turret_left")
	me.auto_aim = Vector2(0.0, 2.0)
	await _wait(3.0)
	_check("the gun stops at the top of its travel: %.2f radians up, asked for 2" % craft.turret_at.y, absf(craft.turret_at.y - float(craft.tank["lift"][1])) < 0.01)
	# A car 40 m in front of the gun, and one shell.
	var where: Vector3 = main.ground(craft.global_position + craft.global_basis.z * 40.0 + Vector3.UP)
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(Vector3.UP, 0.0), where))
	await _wait(3.0)
	var target = main.find_entity("base:sedan", where, 6.0)
	var l: Vector3 = craft.gun_pivot().affine_inverse() * ((target.global_position if target else where) + Vector3.UP * 0.7)
	me.auto_aim = Vector2(atan2(l.x, l.z), atan2(l.y, Vector2(l.x, l.z).length()))
	await _wait(3.0)
	var bursts: int = combat.blasts["count"]
	var health: float = craft.health
	var at: Vector3 = craft.global_position
	craft.rpc_id(1, "request_fire")
	await get_tree().physics_frame
	await get_tree().physics_frame
	var again: bool = craft.fire_gun(craft.driver_id)
	await _shot("fired")
	await _wait(1.0)
	_check("fires: %d shot, it met something %.0f m away, %d burst; the car there is %s; the tank is unhurt (%.0f of %.0f) and was pushed back %.2f m; a second shell at once: %s" % [
			craft.shots, craft.last_shot.get("from", at).distance_to(craft.last_shot.get("at", at)), combat.blasts["count"] - bursts,
			"wrecked" if target != null and is_instance_valid(target) and target.wrecked else "not wrecked", craft.health, health, craft.global_position.distance_to(at), "fired" if again else "not loaded"],
		craft.shots == 1 and bool(craft.last_shot.get("hit", false)) and combat.blasts["count"] == bursts + 1 and target != null and is_instance_valid(target) and target.wrecked
		and is_equal_approx(craft.health, health) and craft.global_position.distance_to(at) < 1.0 and not again)
	await _wait(float(craft.tank.get("reload", 2.5)))
	me.auto_aim = Vector2(0.0, 0.3)
	await _wait(1.5)
	_check("fires again once loaded, and a shell into the sky bursts nowhere", craft.fire_gun(craft.driver_id) and craft.shots == 2 and not bool(craft.last_shot["hit"]) and combat.blasts["count"] == bursts + 1)
	if target != null and is_instance_valid(target):
		main.rpc_id(1, "request_remove", str(target.name))
	await _pad_drive()
	# Armour: bullets do nothing, a burst half.
	health = craft.health
	combat.damage(craft, 100.0, 0, {"at": craft.global_position + Vector3.UP})
	var after_shot: float = craft.health
	combat.damage(craft, 100.0, 0, {"at": craft.global_position + Vector3.UP, "blast": true})
	_check("armour: 100 of bullets takes %.0f off it, 100 of blast takes %.0f" % [health - after_shot, after_shot - craft.health], is_equal_approx(after_shot, health) and is_equal_approx(after_shot - craft.health, 100.0 * float(craft.armour["blast"])))
	me.auto_aim = Vector2.ZERO
	# Forwards for 10 s, straight.
	var from := _heading()
	me.auto_drive = Vector3(1.0, 0.0, 0.0)
	await _wait(10.0)
	var speed: float = craft.linear_velocity.length()
	_check("drives: %.1f m/s after 10 s, having swung %.1f degrees off its line" % [speed, rad_to_deg(wrapf(_heading() - from, -PI, PI))], speed > 7.0 and speed < 16.0 and absf(wrapf(_heading() - from, -PI, PI)) < deg_to_rad(3.0))
	await _shot("driving")
	# A turn on the move.
	from = _heading()
	me.auto_drive = Vector3(1.0, -1.0, 0.0)
	await _wait(2.0)
	_check("turns on the move: %.0f degrees to the right in 2 s at %.1f m/s, sliding sideways at %.2f m/s" % [rad_to_deg(-wrapf(_heading() - from, -PI, PI)), craft.linear_velocity.length(), absf(craft.linear_velocity.dot(craft.global_basis.x))],
		wrapf(_heading() - from, -PI, PI) < deg_to_rad(-45.0) and craft.linear_velocity.length() > 4.0 and absf(craft.linear_velocity.dot(craft.global_basis.x)) < 1.5)
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _wait(4.0)
	_check("brakes to a stop in 4 s: %.2f m/s" % craft.linear_velocity.length(), craft.linear_velocity.length() < 0.3)
	# Turn on the spot: full left for 4 s, standing.
	at = craft.global_position
	var turned := 0.0
	var took := 0.0
	while took < 4.0:
		me.auto_drive = Vector3(0.0, 1.0, 0.0)
		var h := _heading()
		await get_tree().physics_frame
		took += _dt
		turned += wrapf(_heading() - h, -PI, PI)
	me.auto_drive = Vector3.ZERO
	await _wait(1.5)
	_check("turns on the spot: %.0f degrees to the left in 4 s, moving %.2f m; let go, it stops turning (%.2f rad/s)" % [rad_to_deg(turned), craft.global_position.distance_to(at), craft.angular_velocity.length()],
		turned > deg_to_rad(110.0) and turned < deg_to_rad(200.0) and craft.global_position.distance_to(at) < 1.5 and craft.angular_velocity.length() < 0.05)
	await _shot("turned")
	me.auto_aim = null


## Hold the controls for some seconds: throttle, roll (+1 left), brake, pitch (+1 nose up).
func _for(seconds: float, throttle: float, roll: float, pitch: float) -> void:
	var took := 0.0
	while took < seconds:
		_fly(throttle, roll, 0.0, pitch)
		await get_tree().physics_frame
		took += _dt


func _fly(throttle: float, roll: float, brake: float, pitch: float) -> void:
	me.auto_drive = Vector4(throttle, roll, brake, pitch)


var _rest := 0.5                  # how high its zero stands when it is on its wheels


func _nose() -> float:
	return asin(clampf(craft.global_basis.z.y, -1.0, 1.0))


func _bank() -> float:
	return asin(clampf(craft.global_basis.x.y, -1.0, 1.0))


func _heading() -> float:
	return atan2(craft.global_basis.z.x, craft.global_basis.z.z)


func _height() -> float:
	var p: Vector3 = craft.global_position
	return p.y - main.ground(Vector3(p.x, 0.0, p.z)).y


func _hold_bank(want: float) -> float:
	return clampf((_bank() - want) * 2.5 + (craft.global_basis.inverse() * craft.angular_velocity).z * 0.6, -1.0, 1.0)


## On the ground, going west: steer to keep the heading and the centre line.
func _hold_heading(want: float) -> float:
	return clampf(wrapf(want - _heading(), -PI, PI) * 2.0 - (craft.global_position.z - RUNWAY_Z) * 0.05, -0.5, 0.5)


func _hold_height(want: float) -> float:
	return clampf((want - craft.global_position.y) * 0.03 - craft.linear_velocity.y * 0.08, -0.5, 0.6)


func _hold_speed(want: float) -> float:
	return clampf(0.45 + (float(craft.flight["airspeed"]) - want) * 0.08, -0.3, 0.9)


func _shot(file: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var dir := ProjectSettings.globalize_path("res://.test/vehicles")
	DirAccess.make_dir_recursive_absolute(dir)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("%s_%s.png" % [_name, file]))


## Every vehicle with a gun (a "tank" part in its file), checked against the pad: the gun
## ("gun" in the controls) has a pad input of its own, and none of the controls that work
## in that vehicle (the pedals, the stick, the handbrake, the horn, getting out, the view,
## the radio dial if it has a radio, the siren if it has one, the nose if it flies) share it.
func _gun_controls() -> void:
	var gun := _pad_inputs("gun")
	var armed := 0
	for id in Mods.defs:
		var def = Mods.defs[id]
		if not (def is Dictionary and def.get("tank") is Dictionary and not (def["tank"] as Dictionary).is_empty()):
			continue
		armed += 1
		var acts := ["drive_fwd", "drive_back", "steer_left", "steer_right", "jump", "horn", "use", "view"]
		if def.get("radio", true) != false:
			acts += ["radio_next", "radio_prev"]
		if def.has("siren"):
			acts.append("siren")
		if def.has("flight"):
			acts += ["pitch_up", "pitch_down"]
		var clash: Array = []
		for a in acts:
			for e in _pad_inputs(a):
				if gun.has(e):
					clash.append("%s also %s" % [e, a])
		_check("%s: its gun is on the pad's %s, which none of its %d driving controls use%s" % [id, ", ".join(gun) if not gun.is_empty() else "nothing", acts.size(), "" if clash.is_empty() else " (clash: %s)" % ", ".join(clash)],
			not gun.is_empty() and clash.is_empty())
	_check("there is a vehicle with a gun to check (%d)" % armed, armed > 0)


## The pad inputs an action is bound to, by name: "button 10", "axis 5+".
func _pad_inputs(action: String) -> Array:
	var out: Array = []
	if not InputMap.has_action(action):
		return out
	for e in InputMap.action_get_events(action):
		if e is InputEventJoypadButton:
			out.append("button %d" % e.button_index)
		elif e is InputEventJoypadMotion:
			out.append("axis %d%s" % [e.axis, "+" if e.axis_value > 0.0 else "-"])
	return out


## The tank on a pad, through the same input events a pad sends: the right trigger held
## for 3 s drives it forwards and fires nothing; the gun's button then fires it once.
func _pad_drive() -> void:
	await _wait(float(craft.tank.get("reload", 2.5)) + 0.2)
	me.auto_aim = Vector2(0.0, 0.3)
	me.auto_drive = null
	var shots: int = craft.shots
	var at: Vector3 = craft.global_position
	var rt := InputEventJoypadMotion.new()
	rt.axis = JOY_AXIS_TRIGGER_RIGHT
	rt.axis_value = 1.0
	Input.parse_input_event(rt)
	await _wait(3.0)
	var ahead: float = craft.linear_velocity.dot(craft.global_basis.z)
	var went: float = (craft.global_position - at).dot(craft.global_basis.z)
	rt = rt.duplicate()
	rt.axis_value = 0.0
	Input.parse_input_event(rt)
	_check("on a pad the right trigger drives: held 3 s, it went %.1f m forwards at %.1f m/s and fired %d shells" % [went, ahead, craft.shots - shots],
		craft.shots == shots and ahead > 1.0 and went > 1.0)
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _wait(float(craft.tank.get("reload", 2.5)) + 0.2)
	shots = craft.shots
	var button := InputEventJoypadButton.new()      # (the gun's first pad button, from the controls file)
	button.button_index = JOY_BUTTON_RIGHT_SHOULDER
	for e in InputMap.action_get_events("gun") if InputMap.has_action("gun") else []:
		if e is InputEventJoypadButton:
			button.button_index = e.button_index
			break
	button.pressed = true
	Input.parse_input_event(button)
	for i in 4:
		await get_tree().physics_frame
	button = button.duplicate()
	button.pressed = false
	Input.parse_input_event(button)
	await _wait(0.5)
	_check("the gun's own pad button fires it: %d shell" % (craft.shots - shots), craft.shots == shots + 1)
	await _wait(float(craft.tank.get("reload", 2.5)) + 0.2)
	shots = craft.shots
	me._primary(true)              # (what the left mouse button calls)
	for i in 4:
		await get_tree().physics_frame
	me._primary(false)
	await _wait(0.5)
	_check("the left mouse button fires it: %d shell" % (craft.shots - shots), craft.shots == shots + 1)
	await _wait(float(craft.tank.get("reload", 2.5)) + 0.2)


func _check(what: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("VEHICLES ", "ok" if ok else "FAIL", ": ", _name, ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
