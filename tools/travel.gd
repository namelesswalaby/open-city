extends Node
## Development tool: the host's own player gets in a car and drives a long route across the
## island, the way a person would (through the driver's seat, not by moving the car). It
## measures what a long drive stresses: blocks loading ahead and being put away behind,
## traffic and people turning up everywhere, the car staying on the road, and frame time.
##     -- --host --travel                 the tour (about 4.6 km, every kind of district)
##     -- --host --travel=cross           corner to corner through the middle (2 km)
##     -- --host --travel=ring            all the way round the old coast road, skirting the bay (5.2 km)
##     -- --host --travel=north           Northgate, the parkway, the north coast, the lake (3.8 km)
##     -- --host --travel=east            the east side, the airport land, the east coast, the port (5.3 km)
## Add --rule=base:traffic=12 --rule=base:pedestrians=40 to load the streets.
## Works with or without a window; with one it also saves a picture at every turn
## (.test/travel/) and reports frames per second. Ends with TRAVEL: PASS or FAIL.

const FrameMarks := preload("res://tools/frame_marks.gd")
const ROUTES := {
	"tour": [[-6, 6], [-6, 1], [-1, 1], [-1, -3], [4, -3], [4, -6], [7, -6], [7, 3], [4, 3], [4, 6], [-2, 6]],
	"cross": [[-6, 6], [-6, 3], [-2, 3], [-2, 0], [2, 0], [2, -3], [4, -3], [4, -6], [7, -6]],
	"ring": [[-6, 6], [-6, -6], [7, -6], [7, 4], [5, 4], [5, 6], [-6, 6]],
	"north": [[0, -4], [0, -11], [8, -11], [8, -22], [0, -22], [0, -15]],      # up the high street to Northgate, the parkway to the north coast, back past the lake (3.8 km)
	"east": [[0, 0], [8, 0], [8, -6], [13, -6], [13, 0], [23, 0], [23, 7], [8, 7], [8, 4]],      # the avenue to the east side, round the airport land's corner, out to the east coast, back along the port (5.3 km)
	"idle": [[0, 0], [1, 0]],      # goes nowhere: sits in the car in the middle of town (see IDLE_FOR)
	"spin": [[0, 0], [1, 0]],      # goes nowhere, but the view swings round and round: new things in view, nothing loading
}
const IDLE_FOR := 165.0        # seconds; as long as the "cross" drive takes, to compare long frames with it
const CRUISE := 20.0           # metres per second on a straight (72 km/h)
const CORNER := 6.5            # through a turn
const AHEAD := 9.0             # steer for a point this far up the road
const OFF_ROAD := 9.0          # farther than this from the centre line counts as off the road

var main: Node
var city: Node
var me: Node3D
var car: Node3D
var points: Array = []         # the route, junction by junction (Vector2i)
var leg := 0                   # driving from points[leg] to points[leg + 1]
var driving := false
var locked := false            # --vsync: paced by the screen
var spin := false              # the "spin" route: stay put, turn the view
var _eye: Camera3D
var idle := false              # the "idle" route: measure frames without going anywhere
var report := {
	"metres": 0.0, "seconds": 0.0, "off_road": 0, "under_ground": 0, "stuck_resets": 0, "held_up": 0.0, "went_round": 0, "overtakes": 0,
	"max_loaded": 0, "max_things": 0, "max_walkers": 0, "max_cars": 0, "top_speed": 0.0, "parts_lost": "",
}
var frames: Array = []         # seconds per frame, while driving
var slow: Array = []           # [seconds, where and when] for every frame over 40 ms
var causes: Dictionary = {}    # what made each frame over 25 ms long -> how many
var by_block: Dictionary = {}  # block id -> [seconds, frames]
var _stuck := 0.0
var _still := 0.0              # seconds not moving while trying to
var _back := 0.0               # seconds left of backing up
var _dodge := 0.0              # seconds left of driving round something
var _dodge_side := 1.0         # which way round: -1 = on the left, 1 = on the right
var _tries := 0                # goes round wider each time it fails
var _mark := 0.0               # how far along the route it had got when last checked
var _since_mark := 0.0         # seconds since it last got 10 m further
var _yielded := 0.0            # seconds spent waiting for a junction to clear
var _passing := false          # out in the other lane, overtaking
var _pass_time := 0.0          # seconds since pulling out
var _blocked_for := 0.0
var _last_pos := Vector3.ZERO
var _sample := 0.0
var _dir := ""
var _pictures := 0
var marks: Node                # exact frame timing (tools/frame_marks.gd)
var _own_work := 0             # frames to leave out of the frame times because this tool caused them


func run(m: Node, which: String) -> void:
	main = m
	city = main.city
	var route: Array = ROUTES.get(which, ROUTES["tour"])
	idle = which == "idle" or which == "spin"
	spin = which == "spin"
	for a in route.size() - 1:      # spell the route out junction by junction
		var at := Vector2i(int(route[a][0]), int(route[a][1]))
		var to := Vector2i(int(route[a + 1][0]), int(route[a + 1][1]))
		while at != to:
			points.append(at)
			at += Vector2i(signi(to.x - at.x), signi(to.y - at.y))
	points.append(Vector2i(int(route[-1][0]), int(route[-1][1])))
	for n in points.size() - 1:
		if not city.roads.get(points[n], []).has(points[n + 1]):
			print("TRAVEL the route leaves the road between ", points[n], " and ", points[n + 1])
	var windowed := DisplayServer.get_name() != "headless"
	if windowed:
		get_window().size = Vector2i(1280, 720)
		# Unlocked from the screen, frame times show what is spare. With --vsync the game is paced
		# by the screen as a player would have it, and a long frame is a screen refresh missed.
		locked = OS.get_cmdline_user_args().has("--vsync")
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if locked else DisplayServer.VSYNC_DISABLED)
		_dir = ProjectSettings.globalize_path("res://.test/travel")
		DirAccess.make_dir_recursive_absolute(_dir)
	await get_tree().create_timer(1.0).timeout
	me = main.local_player()
	# Start in the right-hand lane of the first stretch, pointing along it.
	var along := _flat(city.corner_pos(points[1]) - city.corner_pos(points[0])).normalized()
	var start: Vector3 = city.corner_pos(points[0]) + along * 12.0 + along.cross(Vector3.UP) * city.LANE
	me.position = city.ground(Vector3(start.x, 1.0, start.z))
	city.refresh()
	await get_tree().create_timer(1.5).timeout
	var kind := "base:sedan"             # --car=base:van drives the route in something else
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--car="):
			kind = arg.trim_prefix("--car=")
	car = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(-along, Vector3.UP), city.ground(Vector3(start.x, 0.5, start.z))), "color": "#d9d2c0", "transient": true})
	await get_tree().create_timer(1.0).timeout
	me.pending_vehicle = car
	car.request_enter()
	await get_tree().create_timer(0.5).timeout
	print("TRAVEL route '%s' in a %s: %d junctions, %.1f km; in the driver's seat: %s" % [which, kind, points.size(), (points.size() - 1) * city.cell_size / 1000.0, me.vehicle == car])
	_last_pos = car.global_position
	marks = FrameMarks.new()
	add_child(marks)
	if spin:
		_eye = Camera3D.new()
		main.add_child(_eye)
		_eye.global_position = car.global_position + Vector3.UP * 3.0
		_eye.far = 1200.0
		_eye.current = true
	city.stats["slowest_refresh_ms"] = 0.0      # count only steps taken on the drive, not setting up
	driving = true
	var limit: float = (points.size() - 1) * city.cell_size / 5.0 + 60.0      # allow an average of 5 m/s
	while driving and report["seconds"] < limit:
		await get_tree().create_timer(0.5).timeout
	driving = false
	me.auto_drive = null
	_finish(report["seconds"] < limit)


func _physics_process(delta: float) -> void:
	if not driving or not is_instance_valid(car):
		return
	report["seconds"] += delta
	if idle:
		if report["seconds"] >= IDLE_FOR:
			driving = false
		return
	var a: Vector3 = city.corner_pos(points[leg])
	var b: Vector3 = city.corner_pos(points[leg + 1])
	var along := _flat(b - a).normalized()
	var right := along.cross(Vector3.UP)
	var pos: Vector3 = car.global_position
	var done := _flat(pos - a).dot(along)                 # metres along this stretch
	var length := _flat(b - a).length()
	var side := _flat(pos - a).dot(right)                 # metres right of the centre line
	if done > length - 7.0:
		if leg + 2 >= points.size():
			driving = false
			return
		leg += 1
		var turning: bool = _flat(city.corner_pos(points[leg + 1]) - b).normalized().dot(along) < 0.5
		if turning:
			print("TRAVEL turn at %s after %.0f s: %.2f km so far, went round %d, held up %.0f s, %d walkers and %d traffic cars about" % [points[leg], report["seconds"], report["metres"] / 1000.0, report["went_round"], report["held_up"], report["max_walkers"], report["max_cars"]])
			if _dir != "":
				_picture()
		return
	# Steer for a point a little way up the road, in the right-hand lane
	# (or to one side of it, while going round something).
	_dodge = maxf(0.0, _dodge - delta)
	# The other cars on this stretch: which is just ahead of us, and is the other lane empty?
	var speed: float = car.linear_velocity.length()
	var to_go := length - done
	var lead_gap := INF
	var lead_speed := 0.0
	var left_clear := true
	var beside := false
	var oncoming := INF                                   # metres to the nearest car coming at us in the other lane
	for other in get_tree().get_nodes_in_group("vehicles"):
		if other == car:
			continue
		var ahead_m: float = _flat(other.global_position - pos).dot(along)
		var their_side: float = _flat(other.global_position - a).dot(right)
		if absf(their_side) > 9.0 or ahead_m < -12.0 or ahead_m > 130.0:
			continue
		if their_side < -0.3 and ahead_m > -8.0:
			left_clear = false
			if other.linear_velocity.dot(along) < 1.0:
				oncoming = minf(oncoming, ahead_m)
		if ahead_m > 70.0:
			continue
		if their_side >= -0.3 and ahead_m > -8.0 and ahead_m < 14.0:
			beside = true
		if ahead_m > 0.0 and ahead_m < lead_gap and absf(their_side - side) < 2.3:
			lead_gap = ahead_m
			lead_speed = other.linear_velocity.dot(along)
	if not _passing and _dodge <= 0.0 and lead_gap < speed * 1.4 + 12.0 and lead_speed < CRUISE - 4.0 and left_clear and to_go > 80.0 and done > 12.0:
		_passing = true
		_pass_time = 0.0
		report["overtakes"] += 1
	elif _passing and ((not beside and _pass_time > 2.5) or to_go < 22.0 or (not beside and oncoming < 30.0 + speed * 2.5)):
		_passing = false                                  # past it, or the junction is close, or something is coming: back in
	_pass_time += delta
	var lane: float = (-city.LANE if _passing else city.LANE) + (_dodge_side * [3.6, 3.6, 5.5, 5.5, 7.0][mini(_tries, 5) - 1] if _dodge > 0.0 else 0.0)
	var aim: Vector3 = a + along * minf(done + AHEAD, length) + right * lane
	var local: Vector3 = car.global_transform.affine_inverse() * Vector3(aim.x, pos.y, aim.z)
	var angle := atan2(local.x, local.z)
	# Slow for a turn at the end of this stretch, in time to make it.
	var want := CRUISE
	var turn_next := leg + 2 < points.size() and _flat(city.corner_pos(points[leg + 2]) - b).normalized().dot(along) < 0.5
	if turn_next or leg + 2 >= points.size():
		if to_go < (speed * speed - CORNER * CORNER) / 9.0 + 14.0:
			want = CORNER
	if absf(angle) > 0.35:
		want = minf(want, CORNER)
	# Behind another car: keep a gap and match its speed.
	var queued := lead_gap < 13.0 and _dodge <= 0.0
	if lead_gap < INF and _dodge <= 0.0:
		want = minf(want, maxf(0.0, lead_speed + (lead_gap - 9.0) * 0.6))
	if _passing and beside and oncoming < 30.0 + speed * 2.5:
		want = 0.0                                        # something is coming and we are still alongside: drop back behind
	var throttle := clampf((want - speed) * 0.5, 0.0, 1.0)
	var braking := 1.0 if speed > want + 1.5 else 0.0
	if queued and lead_gap < 7.0:
		throttle = 0.0
		braking = 1.0
		report["held_up"] += delta
	# Give way: do not drive into a junction another car is already crossing.
	var crossing := false
	if to_go > 9.5 and to_go < 20.0 and _yielded < 5.0:
		for other in get_tree().get_nodes_in_group("vehicles"):
			if other != car and _flat(other.global_position - b).length() < 9.5 and other.linear_velocity.length() > 0.5:
				crossing = true
	_yielded = _yielded + delta if crossing else maxf(0.0, _yielded - delta * 0.2)
	if crossing:
		throttle = 0.0
		braking = 1.0
		report["held_up"] += delta
		_still = 0.0
	# Something in the way: wait a moment for it to move.
	if _blocked(speed) and _dodge <= 0.0:
		_blocked_for += delta
		report["held_up"] += delta
		if _blocked_for < 2.0:
			throttle = 0.0
			braking = 1.0
	elif speed > 2.0:
		_blocked_for = 0.0
	# Not getting anywhere: back up, then go round it, one side and then the other.
	_still = _still + delta * (0.25 if queued else 1.0) if speed < 0.8 and _back <= 0.0 else 0.0
	if (_still > 2.5 or _blocked_for >= 2.0) and _back <= 0.0:
		_still = 0.0
		_blocked_for = 0.0
		_back = randf_range(1.3, 2.3)
		_dodge = 6.0
		_dodge_side = -_dodge_side
		_tries += 1
		report["went_round"] += 1
	if _back > 0.0:
		_back -= delta
		me.auto_drive = Vector3(-1.0, 0.8 * _dodge_side, 0.0)      # backing with the wheels turned swings the nose the way we mean to go
	else:
		me.auto_drive = Vector3(throttle, clampf(angle * 1.8, -1.0, 1.0), braking)

	report["metres"] += _flat(pos - _last_pos).length()
	_last_pos = pos
	report["top_speed"] = maxf(report["top_speed"], speed)
	# Properly stuck means not getting 10 m further along the route in 20 seconds,
	# however much the car is moving about. Put it back on the road, and say so.
	var route_m: float = leg * city.cell_size + done
	_since_mark += delta
	if route_m > _mark + 10.0:
		_mark = route_m
		_since_mark = 0.0
		if _dodge <= 0.0:
			_tries = 0
	if _since_mark > 20.0:
		_since_mark = 0.0
		_tries = 0
		_dodge = 0.0
		_back = 0.0
		_blocked_for = 0.0
		report["stuck_resets"] += 1
		print("TRAVEL stuck at ", pos, " on the way from ", points[leg], " to ", points[leg + 1], "; put back on the road")
		print("TRAVEL   car: health %.0f wrecked %s lost [%s] driver %d, seat %s, input %s, tilt %.2f, ground %.2f" % [car.health, car.wrecked, car.lost, car.driver_id, me.vehicle == car, me.auto_drive, car.global_basis.y.y, city.height(pos.x, pos.z)])
		for other in get_tree().get_nodes_in_group("vehicles"):
			if other != car and other.global_position.distance_to(pos) < 30.0:
				var rel: Vector3 = car.global_transform.affine_inverse() * other.global_position
				print("TRAVEL   near: %s %.0f m ahead, %.0f m to the left, speed %.1f, self-driving %s, wrecked %s, lost [%s], facing %.0f deg from us" % [other.name, rel.z, rel.x, other.linear_velocity.length(), other.autopilot, other.wrecked, other.lost, rad_to_deg(car.global_basis.z.signed_angle_to(other.global_basis.z, Vector3.UP))])
		var ray := PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.7, pos + Vector3.UP * 0.7 + car.global_basis.z * 8.0)
		ray.exclude = [car.get_rid()]
		var ahead: Dictionary = car.get_world_3d().direct_space_state.intersect_ray(ray)
		print("TRAVEL   straight ahead: ", "nothing within 8 m" if ahead.is_empty() else "%s (%s) at %.1f m" % [ahead["collider"].name, ahead["collider"].get_class(), ahead["position"].distance_to(pos)])
		if _dir != "":
			_picture_from_above(pos)
		var back: Vector3 = a + along * clampf(done + 6.0, 10.0, length - 10.0) + right * city.LANE
		for tries in 6:            # somewhere with no other car on it
			var clear := true
			for other in get_tree().get_nodes_in_group("vehicles"):
				if other != car and _flat(other.global_position - back).length() < 7.0:
					clear = false
			if clear:
				break
			back += along * 7.0
		car.global_transform = Transform3D(Basis.looking_at(-along, Vector3.UP), city.ground(Vector3(back.x, 0.6, back.z)))
		car.linear_velocity = Vector3.ZERO
		car.angular_velocity = Vector3.ZERO
	_sample -= delta
	if _sample <= 0.0:
		_sample = 0.5
		if absf(side) > OFF_ROAD and done > 9.0 and to_go > 9.0:
			report["off_road"] += 1
		if pos.y < city.height(pos.x, pos.z) - 1.5:
			report["under_ground"] += 1
		report["max_loaded"] = maxi(report["max_loaded"], city.loaded_count())
		report["max_things"] = maxi(report["max_things"], main.entities.get_child_count())
		if Hooks.has_node("base_ambient"):
			var life: Node = Hooks.get_node("base_ambient")
			report["max_walkers"] = maxi(report["max_walkers"], life.walkers.size())
			report["max_cars"] = maxi(report["max_cars"], life.cars.size())


func _process(delta: float) -> void:
	if not driving or not is_instance_valid(car):
		return
	if _own_work > 0:
		_own_work -= 1
		return
	if _eye != null:
		_eye.rotate_y(delta * 0.6)
	# How long the frame just finished really took, by the clock. (The engine's own figure is
	# smoothed when the game is paced by the screen, and reads low after a long frame.)
	if marks != null and not marks.frames.is_empty():
		delta = marks.frames[-1]["total"] / 1000.0
	frames.append(delta)
	var k: Vector2i = city.cell_of(car.global_position)
	var id: String = city.cells[k]["block_id"] if city.cells.has(k) else "sea"
	if delta > 0.025:
		# Where the time went, as the engine counts it, and what the city did in that frame or the one before.
		var jobs: Array = city.stats.get("jobs", []).filter(func(j): return Time.get_ticks_msec() - int(j[0]) <= 400).map(func(j): return "%s (%d ms before)" % [j[1], Time.get_ticks_msec() - int(j[0])])
		var parts := ""
		if marks != null and not marks.frames.is_empty():
			# What made it long: the game's own code, the physics engine, or neither (it sat in drawing, waiting).
			var f: Dictionary = marks.frames[-1]
			var cause := "waiting in drawing"
			if float(f["physics_scripts"]) + float(f["scripts"]) > 12.0:
				cause = "the game's own code"
			elif float(f["physics_engine"]) > 12.0:
				cause = "the physics engine"
			causes[cause] = int(causes.get(cause, 0)) + 1
		if marks != null and marks.frames.size() >= 2:
			parts = "%s; the frame before: %s" % [marks.told(marks.frames[-1]), marks.told(marks.frames[-2])]
		slow.append([delta, "%.0f ms after %.0f s, in %s %s, %d blocks built so far; %s; city jobs in the 0.4 s before: %s" % [delta * 1000.0, report["seconds"], id, str(k), int(city.stats.get("loads", 0)), parts, ", ".join(jobs) if not jobs.is_empty() else "none"]])
	if not by_block.has(id):
		by_block[id] = [0.0, 0]
	by_block[id][0] += delta
	by_block[id][1] += 1


func _blocked(speed: float) -> bool:
	var forward: Vector3 = car.global_basis.z
	var from: Vector3 = car.global_position + Vector3.UP * 0.7 + forward * 2.4
	var q := PhysicsRayQueryParameters3D.create(from, from + forward * maxf(4.0, speed * 0.9))
	q.exclude = [car.get_rid()]
	var hit: Dictionary = car.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or hit["collider"].is_in_group("vehicles"):      # other cars are handled by following and overtaking
		return false
	return hit["collider"] is RigidBody3D or hit["collider"] is CharacterBody3D


func _picture() -> void:
	_pictures += 1
	var file := _dir.path_join("turn_%02d.png" % _pictures)
	await RenderingServer.frame_post_draw
	_own_work = 3                  # saving the picture is this tool's time, not the game's
	get_viewport().get_texture().get_image().save_png(file)


## A picture looking straight down on a spot, for working out what went wrong there.
func _picture_from_above(at: Vector3) -> void:
	_pictures += 1
	var file := _dir.path_join("stuck_%02d.png" % _pictures)
	var eye := Camera3D.new()
	main.add_child(eye)
	eye.look_at_from_position(at + Vector3.UP * 34.0, at, Vector3.FORWARD)
	eye.current = true
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(file)
	eye.queue_free()
	var own: Array = me.find_children("*", "Camera3D", true, false)
	if not own.is_empty():
		own[0].current = true


func _finish(in_time: bool) -> void:
	var arrived := leg + 2 >= points.size() and is_instance_valid(car) and _flat(car.global_position - city.corner_pos(points[-1])).length() < 20.0
	report["parts_lost"] = car.lost if is_instance_valid(car) else "?"
	var minutes: float = report["seconds"] / 60.0
	print("TRAVEL drove %.2f km in %.1f min (average %.1f m/s, top %.1f m/s)" % [report["metres"] / 1000.0, minutes, report["metres"] / maxf(1.0, report["seconds"]), report["top_speed"]])
	print("TRAVEL blocks: %d loaded at most, %d loads, %d put away; things at most %d; stashed %d, restored %d" % [report["max_loaded"], city.stats["loads"], city.stats["unloads"], report["max_things"], city.stats["stashed"], city.stats["restored"]])
	print("TRAVEL life: walkers at most %d (rule %d), traffic at most %d (rule %d)" % [report["max_walkers"], int(Rules.get_value("base:pedestrians", 0)), report["max_cars"], int(Rules.get_value("base:traffic", 0))])
	if Hooks.has_node("base_ambient"):
		print("TRAVEL traffic sent out, by kind: %s" % [Hooks.get_node("base_ambient").stats.get("car_kinds", {})])
	print("TRAVEL trouble: off the road %d half-seconds, under the ground %d, stuck and put back %d, backed up and went round %d times, overtook %d times, held up %.0f s, car lost [%s]" % [report["off_road"], report["under_ground"], report["stuck_resets"], report["went_round"], report["overtakes"], report["held_up"], report["parts_lost"]])
	if not frames.is_empty() and DisplayServer.get_name() != "headless":
		var sorted := frames.duplicate()
		sorted.sort()
		var total := 0.0
		for f in frames:
			total += f
		var worst: float = sorted[int(sorted.size() * 0.99)]
		print("TRAVEL frames: average %.0f a second, worst 1 in 100 takes %.1f ms, longest %.1f ms; %d frames over 25 ms, %d over 40 ms" % [frames.size() / total, worst * 1000.0, sorted[-1] * 1000.0, frames.filter(func(f): return f > 0.025).size(), frames.filter(func(f): return f > 0.04).size()])
		print("TRAVEL frames over 25 ms, by what made them long: %s" % [causes if not causes.is_empty() else "none"])
		slow.sort_custom(func(x, y): return x[0] > y[0])
		for n in mini(slow.size(), 8):
			print("TRAVEL   long frame: %s" % slow[n][1])
		print("TRAVEL building blocks: %.0f ms in all, %.1f ms each on average; slowest %.1f ms (%s)" % [city.stats.get("load_ms", 0.0), city.stats.get("load_ms", 0.0) / maxf(1.0, city.stats["loads"]), city.stats.get("slowest_ms", 0.0), city.stats.get("slowest", "")])
		print("TRAVEL waking blocks: %.0f ms in all, %.1f ms each on average; slowest %.1f ms (%s); slowest whole step (building and waking together) %.1f ms; most waiting at once: %d to wake, %d to build" % [city.stats.get("wake_ms", 0.0), city.stats.get("wake_ms", 0.0) / maxf(1.0, city.stats["wakes"]), city.stats.get("slowest_wake_ms", 0.0), city.stats.get("slowest_wake", ""), city.stats.get("slowest_refresh_ms", 0.0), city.stats.get("wakes_waiting", 0), city.stats.get("shells_waiting", 0)])
		# Blocks are built and woken a piece at a time: how long each kind of piece takes.
		var pieces: Dictionary = city.stats.get("pieces", {})
		for piece in pieces:
			print("TRAVEL   piece %-24s %4d times, %4.1f ms each on average, slowest %4.1f ms (%s)" % [piece, pieces[piece][0], pieces[piece][1] / maxf(1.0, pieces[piece][0]), pieces[piece][2], pieces[piece][3]])
		var ids := by_block.keys()
		ids.sort_custom(func(x, y): return by_block[x][0] / by_block[x][1] > by_block[y][0] / by_block[y][1])
		for id in ids:
			print("TRAVEL   %-14s %5.1f ms a frame (%d frames)" % [id, by_block[id][0] / by_block[id][1] * 1000.0, by_block[id][1]])
	# The city does one heavy job a step (a block built or woken): two at once is the stutter this guards against.
	var smooth: bool = float(city.stats.get("slowest_refresh_ms", 0.0)) < 16.7      # one frame at 60 a second
	print("TRAVEL city steps stay short (slowest %.1f ms): %s" % [city.stats.get("slowest_refresh_ms", 0.0), smooth])
	# How many blocks may stand at once goes with how far they are built (the rule "View
	# distance"): 40 at the 240 m it used to be fixed at, and as the square of the distance.
	var most_blocks := int(ceil(40.0 * pow(city.shell_beyond / 290.0, 2.0) * 1.1))
	print("TRAVEL blocks standing at once: %d at most, %d allowed at a view distance of %.0f m" % [report["max_loaded"], most_blocks, city.shell_within])
	var ok: bool = smooth and arrived and in_time and report["under_ground"] == 0 and report["stuck_resets"] == 0 and report["off_road"] <= 6 and report["max_loaded"] <= most_blocks
	print("TRAVEL arrived: %s, in time: %s" % [arrived, in_time])
	print("TRAVEL: ", "PASS" if ok else "FAIL")
	get_tree().quit()


func _flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)
