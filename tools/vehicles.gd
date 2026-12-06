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

const RUNWAY_Z := -400.0          # the runway's centre line (it runs east-west)
const RUNWAY_WEST := 1262.0
const RUNWAY_EAST := 2238.0
const ALL := ["jet", "airliner", "motorcycle", "dirtbike"]

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _dt := 1.0 / 60.0
var _name := ""


func run(m: Node, which: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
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
		await _put_away()
	print("VEHICLES: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	main.quit_quietly()


## Spawn base:<_name> at the east end of the runway, nose to the west, and get in.
func _board(yaw: float = -PI * 0.5) -> bool:
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(0.5)
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", "base:" + _name, Transform3D(Basis(Vector3.UP, yaw), where))
	await _wait(5.0)
	craft = main.find_entity("base:" + _name, where, 6.0)
	if craft == null:
		_check("it can be spawned", false)
		return false
	_rest = _height()
	_check("stands on its wheels: nose %.1f degrees up, %.1f degrees of bank, zero %.2f m above the runway, moving %.2f m/s" % [
			rad_to_deg(_nose()), rad_to_deg(_bank()), _height(), craft.linear_velocity.length()],
		absf(_nose()) < deg_to_rad(4.0) and absf(_bank()) < deg_to_rad(1.5) and _height() < 0.6 and craft.linear_velocity.length() < 0.2)
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	_check("the player is at the controls, and is seen there", craft.driver_id != 0 and me.vehicle == craft and craft.driver_seen()["who"] == craft.driver_id)
	await _shot("on_the_runway")
	return true


func _put_away() -> void:
	me.auto_drive = null
	if is_instance_valid(craft):
		if craft.driver_id != 0:
			craft.rpc_id(1, "request_exit")
			await _wait(0.5)
		main.rpc_id(1, "request_remove", str(craft.name))
		await _wait(0.5)
		if is_instance_valid(craft):
			craft.queue_free()
	craft = null
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(1.0)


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


func _check(what: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("VEHICLES ", "ok" if ok else "FAIL", ": ", _name, ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
