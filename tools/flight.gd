extends Node
## Development tool: an aircraft flown by a script, from the airport's own runway.
##     -- --host --flight        (needs no window; in one it also saves pictures to .test/flight/)
##     tools/flight.ps1          (a guest flies it against a host with no window: the same
##                                checks but the landing, and how well the two machines agree)
## The player is put at the east end of the runway in a base:plane and flies it through the
## controls a keyboard has (throttle, roll, pitch, wheel brakes): it stands on its wheels,
## takes off to the west, climbs out over the city, flies level hands off, turns back, finds
## its top speed, stalls and gets out of it, glides, and is then set on an approach from the
## west and landed and stopped on the runway. The player rides along, so the city is built
## and put away under it as it goes.
## Prints one FLIGHT line per check with the numbers, and ends with FLIGHT: PASS or FAIL.

const KIND := "base:plane"
const RUNWAY_Z := -400.0          # the runway's centre line (it runs east-west)
const RUNWAY_WEST := 1262.0       # its ends, a little inside the paint
const RUNWAY_EAST := 2238.0

var main: Node
var me: Node3D
var plane: Node3D
var failed := 0
var _dt := 1.0 / 60.0
var _shots: Array = []
const TRACE := false          # a line every two seconds of what the aircraft is doing


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var guest := not multiplayer.is_server()
	if not guest:
		for rule in ["base:pedestrians", "base:police", "base:traffic"]:
			Rules.set_value(rule, 0)
		# The perimeter's beam (Iteration 640) holds an aircraft 15 m short of the map's edge and draws it back in:
		# this check flies level across the whole small map (tools/vehicles.gd has the same line and says more).
		# The beam has a check of its own (tools/perimeter.gd). --keep-perimeter leaves it on: FAIL.
		if not OS.get_cmdline_user_args().has("--keep-perimeter"):
			Rules.set_value("base:perimeter", false)
	me = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 8.0))
	await _wait(3.0)               # the airport is built round the player
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 30.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", KIND, Transform3D(Basis(Vector3.UP, -PI * 0.5), where))      # nose to the west: the city is that way
	await _wait(2.5)
	plane = main.find_entity(KIND, where, 4.0)
	if plane == null:
		print("FLIGHT: FAIL (no aircraft could be spawned)")
		main.quit_quietly()
		return
	var stall: float = plane.fly.get("stall_speed", 25.0)

	# 1. Standing: on its three wheels, level, still.
	_check("stands on its wheels: nose %.1f degrees up, %.1f degrees of bank, %.2f m above the runway, moving %.2f m/s" % [
			rad_to_deg(_nose()), rad_to_deg(_bank()), _height(), plane.linear_velocity.length()],
		absf(_nose()) < deg_to_rad(4.0) and absf(_bank()) < deg_to_rad(1.5) and _height() < 0.5 and plane.linear_velocity.length() < 0.2)
	me.pending_vehicle = plane
	plane.rpc_id(1, "request_enter")
	await _wait(1.0)
	_check("the player is at the controls", plane.driver_id != 0 and me.vehicle == plane)
	await _shot("flight_01_on_the_runway")

	# 2. Take-off: full throttle down the runway, the nose lifted at 1.15 times the stall speed.
	var from: Vector3 = plane.global_position
	var took := 0.0
	var off_at := -1.0
	var off_speed := 0.0
	var worst_off_line := 0.0
	while took < 40.0 and _height() < 15.0:
		var v: float = plane.flight["airspeed"]
		var pull := 0.55 if v > stall * 1.15 else 0.0
		if _height() > 0.3:
			pull = _hold_speed(stall * 1.4)
		_fly(1.0, _hold_heading(-PI * 0.5, -1.0), 0.0, pull)
		await get_tree().physics_frame
		took += _dt
		_trace(took, "roll")
		if off_at < 0.0:
			worst_off_line = maxf(worst_off_line, absf(plane.global_position.z - RUNWAY_Z))
			if _height() > 0.6:
				off_at = from.x - plane.global_position.x
				off_speed = v
	_check("takes off: wheels off the runway after %.0f m at %.1f m/s (stall speed %.0f), %.1f s to 15 m up, never more than %.1f m off the centre line" % [off_at, off_speed, stall, took, worst_off_line],
		off_at > 60.0 and off_at < 450.0 and off_speed > stall * 0.95 and took < 30.0 and worst_off_line < 6.0)

	if off_at < 0.0:               # nothing after this can be flown
		print("FLIGHT state: driver %d, player's vehicle %s, lost '%s', health %.0f, wrecked %s, sleeping %s, controls %.1f/%.1f/%.1f/%.1f, speed %.2f, at %s" % [
				plane.driver_id, str(me.vehicle), plane.lost, plane.health, str(plane.wrecked), str(plane.sleeping), plane.in_throttle, plane.in_steer, plane.in_brake, plane.in_pitch, plane.linear_velocity.length(), str(plane.global_position)])
		print("FLIGHT: FAIL (%d; it never left the ground)" % failed)
		main.quit_quietly()
		return

	await _shot("flight_02_taking_off")

	# 3. Climb at about 1.45 times the stall speed to 150 m.
	var climb_from := plane.global_position.y
	took = 0.0
	while took < 60.0 and _height() < 150.0:
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_speed(stall * 1.45))
		await get_tree().physics_frame
		took += _dt
	var climb := (plane.global_position.y - climb_from) / maxf(took, 0.01)
	_check("climbs: %.1f m/s upward at %.0f m/s of airspeed, full throttle" % [climb, plane.flight["airspeed"]], climb > 2.5 and climb < 12.0 and _height() >= 150.0)

	await _shot("flight_03_climbing")

	# 4. Hands off, full throttle, 15 s: it keeps its wings level and neither dives nor rears up.
	took = 0.0
	var low := _height()
	var high := low
	var most_bank := 0.0
	var most_nose := 0.0
	while took < 15.0:
		_fly(1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		low = minf(low, _height())
		high = maxf(high, _height())
		most_bank = maxf(most_bank, absf(_bank()))
		most_nose = maxf(most_nose, absf(_nose()))
	_check("flies hands off for 15 s: height between %.0f and %.0f m, bank never over %.1f degrees, nose never over %.1f degrees from level, airspeed %.0f m/s at the end" % [
			low, high, rad_to_deg(most_bank), rad_to_deg(most_nose), plane.flight["airspeed"]],
		most_bank < deg_to_rad(6.0) and most_nose < deg_to_rad(25.0) and low > 60.0 and not plane.flight["stalled"])

	# 5. A turn to the left at 30 degrees of bank, holding height: measured for 12 s, then
	#    carried on round until it is heading back east over the city.
	var hold: float = plane.global_position.y
	var heading_from := _heading()
	var turned := 0.0
	var last := heading_from
	took = 0.0
	var worst_height := 0.0
	var worst_slip := 0.0
	while took < 12.0:
		_fly(0.8, _hold_bank(deg_to_rad(-30.0)), 0.0, _hold_height(hold))
		await get_tree().physics_frame
		took += _dt
		turned += wrapf(_heading() - last, -PI, PI)
		last = _heading()
		if absf(took - 7.0) < _dt * 0.6:
			await _shot("flight_05_turning")
		worst_height = maxf(worst_height, absf(plane.global_position.y - hold))
		if took > 3.0:
			worst_slip = maxf(worst_slip, absf(plane.flight["slip"]))
	var expect: float = 9.8 * tan(deg_to_rad(30.0)) / maxf(plane.flight["airspeed"], 1.0) * 12.0
	_check("turns by banking: 30 degrees of left bank for 12 s turned it %.0f degrees to the left (the sums say %.0f at this speed), within %.0f m of its height, never more than %.1f degrees of slip" % [
			rad_to_deg(turned), rad_to_deg(expect), worst_height, rad_to_deg(worst_slip)],
		turned > expect * 0.6 and turned < expect * 1.5 and worst_height < 30.0 and worst_slip < deg_to_rad(8.0))
	await _turn_to(PI * 0.5, deg_to_rad(-30.0), hold)

	# 6. Top speed: level at full throttle for 25 s, back over the city heading east.
	took = 0.0
	me.first_person = true            # (the pictures: from the pilot's seat for this part)
	me._update_camera()
	while took < 25.0:
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_height(hold))
		await get_tree().physics_frame
		took += _dt
		if absf(took - 12.0) < _dt * 0.6:
			await _shot("flight_04_from_the_seat")
	me.first_person = false
	me._update_camera()
	var top: float = plane.flight["airspeed"]
	_check("top speed level: %.1f m/s (its file says %.0f), within %.0f m of the height held" % [top, float(plane.fly.get("top_speed", 60.0)), absf(plane.global_position.y - hold)],
		top > float(plane.fly.get("top_speed", 60.0)) * 0.8 and top < float(plane.fly.get("top_speed", 60.0)) * 1.1 and absf(plane.global_position.y - hold) < 20.0)

	# 7. A stall, from level flight: throttle shut and the height held with the stick until the
	#    wing lets go. The stick is then held right back for 4 s more (it must sink with its
	#    wings level, not hang on its tail or tumble); then the stick is let go and the throttle
	#    opened, and it must be flying and climbing again soon, not far below.
	await _level(hold, 0.5, 4.0)
	took = 0.0
	var stalled_at := -1.0
	var stall_height := 0.0
	var lowest := 9999.0
	var held := 0.0
	var worst_bank := 0.0
	var fastest_fall := 0.0
	var slowest := 999.0
	while took < 45.0 and held < 4.0:
		var deep := stalled_at >= 0.0
		_fly(0.0, _hold_bank(0.0), 0.0, 1.0 if deep else clampf((hold - plane.global_position.y) * 0.05 - plane.linear_velocity.y * 0.12, -0.3, 1.0))
		await get_tree().physics_frame
		took += _dt
		_trace(took, "stall")
		if not deep and plane.flight["stalled"]:
			stalled_at = plane.flight["airspeed"]
			stall_height = plane.global_position.y
		if deep:
			held += _dt
			worst_bank = maxf(worst_bank, absf(_bank()))
			fastest_fall = maxf(fastest_fall, -plane.linear_velocity.y)
			slowest = minf(slowest, plane.linear_velocity.length())
			lowest = minf(lowest, plane.global_position.y)
	var nose_held := _nose()
	took = 0.0
	while took < 15.0 and (plane.flight["stalled"] or plane.flight["airspeed"] < stall * 1.2 or plane.linear_velocity.y < 0.5):
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_speed(stall * 1.4))
		await get_tree().physics_frame
		took += _dt
		_trace(took, "recover")
		lowest = minf(lowest, plane.global_position.y)
	_check("stalls and recovers: slowing in level flight the wing let go at %.1f m/s (stall speed %.0f); stick held back 4 s: sinking at most %.1f m/s, never slower than %.1f m/s, bank at most %.1f degrees, nose %.1f degrees; stick let go and throttle opened: climbing again %.1f s later, %.0f m lower in all" % [
			stalled_at, stall, fastest_fall, slowest, rad_to_deg(worst_bank), rad_to_deg(nose_held), took, stall_height - lowest],
		stalled_at > stall * 0.8 and stalled_at < stall * 1.25 and fastest_fall > 2.0 and fastest_fall < 16.0 and slowest > stall * 0.5 and worst_bank < deg_to_rad(20.0)
		and took < 8.0 and stall_height - lowest < 80.0 and _height() > 20.0)

	# 8. A glide: back up to 150 m, then no throttle, held at 1.4 times the stall speed.
	await _climb_to(150.0, stall * 1.45)
	took = 0.0
	while took < 8.0:
		_fly(0.0, _hold_bank(0.0), 0.0, _hold_speed(stall * 1.4))
		await get_tree().physics_frame
		took += _dt
	var glide_from: Vector3 = plane.global_position
	took = 0.0
	while took < 12.0 and _height() > 25.0:
		_fly(0.0, _hold_bank(0.0), 0.0, _hold_speed(stall * 1.4))
		await get_tree().physics_frame
		took += _dt
		_trace(took, "glide")
	var sank: float = glide_from.y - plane.global_position.y
	var along: float = ((plane.global_position - glide_from) * Vector3(1, 0, 1)).length()
	_check("glides with the engine idle: %.0f m forward for %.0f m down (%.1f to 1) at %.0f m/s, sinking %.1f m/s" % [along, sank, along / maxf(sank, 0.01), plane.flight["airspeed"], sank / maxf(took, 0.01)],
		took > 11.0 and sank > 0.0 and along / maxf(sank, 0.01) > 5.0 and along / maxf(sank, 0.01) < 13.0)

	if guest:
		# A guest flies its own aircraft on its own machine and the host puts it right when the
		# two disagree (see _agree_with_host in core/vehicle.gd). How often, and by how much?
		# (The landing is not flown from a guest: setting the aircraft on an approach is the host's to do.)
		var st: Dictionary = plane.predict_stats
		var replies := maxi(int(st["replies"]), 1)
		_check("a guest's own aircraft agrees with the host's: %d steps flown here, %d answers from the host, %d of them matched to a step flown here, %d small corrections, %d jumps; the worst disagreement %.2f m, on average %.3f m" % [
				int(st["steps"]), int(st["replies"]), int(st["matched"]), int(st["pulls"]), int(st["snaps"]), float(st["worst"]), float(st["sum"]) / replies],
			bool(plane.predicting) and int(st["replies"]) > 500 and int(st["snaps"]) <= 3 and float(st["sum"]) / replies < 0.5)
		me.auto_drive = null
		print("FLIGHT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
		main.quit_quietly()
		return

	# 9. A landing. The aircraft is set on an approach 700 m short of the runway, 70 m up, and
	#    flown down the slope to the numbers, rounded out, put on its wheels and stopped.
	var health_before: float = plane.health
	var threshold := Vector3(RUNWAY_WEST + 60.0, 0.0, RUNWAY_Z)
	threshold.y = main.ground(threshold).y
	plane.global_transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(threshold.x - 700.0, threshold.y + 70.0, RUNWAY_Z + 6.0))
	plane.linear_velocity = Vector3(stall * 1.4, 0.0, 0.0)
	plane.angular_velocity = Vector3.ZERO
	took = 0.0
	var touched := -1.0
	var touch_sink := 0.0
	var touch_x := 0.0
	var touch_off := 0.0
	var touch_speed := 0.0
	var sink_before := 0.0
	var approach := stall * 1.3
	while took < 120.0:
		var pos: Vector3 = plane.global_position
		var h: float = pos.y - threshold.y
		var v: float = plane.flight["airspeed"]
		var steer := _hold_line()
		if touched < 0.0:
			# Down a slope of 1 in 10 to the threshold: the stick holds the path, the throttle
			# the speed. Under 5 m, round out: throttle shut, the sink eased to under 1 m/s.
			var to_go: float = threshold.x - pos.x
			var want_sink: float = -v * 0.1 + clampf((maxf(to_go, 0.0) * 0.1 - h) * 0.4, -3.0, 3.0)
			var throttle := clampf((approach - v) * 0.2 + 0.08, 0.0, 1.0)
			if h < 5.0 or to_go < 0.0:
				throttle = 0.0
				want_sink = clampf(-0.3 - h * 0.6, -3.0, -0.3)
			_fly(throttle, steer, 0.0, clampf(0.45 + (want_sink - plane.linear_velocity.y) * 0.15, -0.4, 1.0))
			if h < 12.0 and h > 11.0 and not _shots.has("flight_06_over_the_threshold"):
				await _shot("flight_06_over_the_threshold")
			if _height() < 0.05:
				touched = took
				touch_sink = sink_before
				touch_x = pos.x
				touch_off = absf(pos.z - RUNWAY_Z)
				touch_speed = v
		else:
			_fly(-1.0, steer, 1.0, 0.0)
			if plane.linear_velocity.length() < 0.3:
				break
		sink_before = -plane.linear_velocity.y
		await get_tree().physics_frame
		took += _dt
		_trace(took, "land")
	await _shot("flight_07_stopped")
	var stop: Vector3 = plane.global_position
	_check("lands: touched down %.0f m past the threshold, %.1f m off the centre line, at %.1f m/s and sinking %.1f m/s; stopped %.0f m further on, %.1f m off the line, upright (%.1f degrees of bank); damage %.0f, parts lost: %s" % [
			touch_x - threshold.x, touch_off, touch_speed, touch_sink, stop.x - touch_x, absf(stop.z - RUNWAY_Z), rad_to_deg(_bank()), health_before - plane.health, plane.lost if plane.lost != "" else "none"],
		touched >= 0.0 and touch_sink < 3.0 and touch_off < 12.0 and touch_x > RUNWAY_WEST and stop.x < RUNWAY_EAST and absf(stop.z - RUNWAY_Z) < 15.0
		and absf(_bank()) < deg_to_rad(5.0) and plane.lost == "" and health_before - plane.health < 1.0 and not plane.wrecked and plane.linear_velocity.length() < 0.5)

	me.auto_drive = null
	print("FLIGHT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _fly(throttle: float, roll: float, brake: float, pitch: float) -> void:
	me.auto_drive = Vector4(throttle, roll, brake, pitch)


## How far the nose is above level, the bank (left wing up is positive: rolled right), the
## heading (0 = south, a quarter turn = east), and the height of its zero over the ground.
func _nose() -> float:
	return asin(clampf(plane.global_basis.z.y, -1.0, 1.0))


func _bank() -> float:
	return asin(clampf(plane.global_basis.x.y, -1.0, 1.0))


func _heading() -> float:
	return atan2(plane.global_basis.z.x, plane.global_basis.z.z)


func _height() -> float:
	var p: Vector3 = plane.global_position
	return p.y - main.ground(Vector3(p.x, 0.0, p.z)).y


## Roll (+1 rolls and steers left) to hold a bank; a heading on the ground; the runway's line in the air.
func _hold_bank(want: float) -> float:
	return clampf((_bank() - want) * 2.5 + (plane.global_basis.inverse() * plane.angular_velocity).z * 0.6, -1.0, 1.0)


func _hold_heading(want: float, eastward: float = 1.0) -> float:
	# On the ground the roll control is the nose wheel. Left is positive; a heading grows to the
	# left. South of the line (z above it) the line is to the left going east, to the right going west.
	return clampf(wrapf(want - _heading(), -PI, PI) * 2.0 + (plane.global_position.z - RUNWAY_Z) * 0.05 * eastward, -0.5, 0.5)


func _hold_line() -> float:
	# Flying east: north of the line (z below it) wants a bank to the right, and the nose kept east.
	var off: float = plane.global_position.z - RUNWAY_Z
	var drift: float = plane.linear_velocity.z
	if _height() < 0.5:
		return clampf(wrapf(PI * 0.5 - _heading(), -PI, PI) * 2.0 + off * 0.05, -0.5, 0.5)
	var want_bank := clampf(-(off * 0.02 + drift * 0.08), -0.35, 0.35)       # + = rolled right, which takes it south (+z)
	return _hold_bank(want_bank)


func _hold_height(want: float) -> float:
	return clampf((want - plane.global_position.y) * 0.03 - plane.linear_velocity.y * 0.08, -0.5, 0.6)


## The stick that holds an airspeed: about 0.45 back is level flight at a climbing speed,
## more when it is too fast, less when too slow.
func _hold_speed(want: float) -> float:
	return clampf(0.45 + (float(plane.flight["airspeed"]) - want) * 0.08, -0.3, 0.9)


## Fly level at a height for some seconds; climb to a height above the ground.
func _level(height: float, throttle: float, seconds: float) -> void:
	var took := 0.0
	while took < seconds:
		_fly(throttle, _hold_bank(0.0), 0.0, _hold_height(height))
		await get_tree().physics_frame
		took += _dt


## Turn at a bank (below zero is to the left) until it points a given way, then level the wings.
func _turn_to(heading: float, bank: float, height: float) -> void:
	var took := 0.0
	while took < 90.0 and absf(wrapf(heading - _heading(), -PI, PI)) > deg_to_rad(12.0):
		_fly(0.8, _hold_bank(bank), 0.0, _hold_height(height))
		await get_tree().physics_frame
		took += _dt
	await _level(height, 0.8, 3.0)


func _climb_to(height: float, speed: float) -> void:
	var took := 0.0
	while took < 90.0 and _height() < height:
		_fly(1.0, _hold_bank(0.0), 0.0, _hold_speed(speed))
		await get_tree().physics_frame
		took += _dt


## In a window: save a picture of what the player sees (.test/flight/<name>.png). Without one: nothing.
func _shot(file: String) -> void:
	if DisplayServer.get_name() == "headless" or _shots.has(file):
		return
	_shots.append(file)
	var dir := ProjectSettings.globalize_path("res://.test/flight")
	DirAccess.make_dir_recursive_absolute(dir)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
	print("FLIGHT picture: ", file, "   ", main.flight_view.line)


## With TRACE on: a line every two seconds of what the aircraft is doing.
func _trace(took: float, what: String) -> void:
	if TRACE and fmod(took, 2.0) < _dt:
		var w: Vector3 = plane.global_basis.inverse() * plane.angular_velocity
		print("FLIGHT trace %s %4.1f s: x %.0f, height %.2f, speed %.1f (up %.2f), airspeed %.1f, aoa %.1f, lift %.0f N, nose %.1f, bank %.1f, turning %.2f/%.2f/%.2f, controls %.2f/%.2f/%.2f/%.2f" % [
				what, took, plane.global_position.x, _height(), plane.linear_velocity.length(), plane.linear_velocity.y, plane.flight["airspeed"], rad_to_deg(plane.flight["aoa"]), plane.flight["lift"],
				rad_to_deg(_nose()), rad_to_deg(_bank()), w.x, w.y, w.z, plane.in_throttle, plane.in_steer, plane.in_brake, plane.in_pitch])


func _check(what: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("FLIGHT ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
