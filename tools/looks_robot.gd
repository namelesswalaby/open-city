extends Node
## The looks robot (item 813; walaby found Oxgate's sunken crosswalks and hollow curbs in one picture, and 546
## checks had not). It plays one place as a person does, through the player's own keys: walks the block, goes in
## at a door and out again, gets in a car and drives round the corner. At each of the route's shots it stands a
## camera at the same spot, at the same hour and in the same weather, and keeps the picture. Each run is laid beside
## the last good one, shot by shot; a shot that differs by more than its own usual noise is FLAGGED for eyes, and
## the pair is saved side by side (the good one, this one, and what changed in red). It flags; it never fails a
## build by itself: the exit code says only whether the robot got round its route.
##     godot --path . tools/looks_robot.tscn -- --solo --map=base:region [--looks-route=gullys]     (a window: pictures)
##     godot --headless --path . tools/looks_robot.tscn -- --solo --map=base:region                 (no pictures: the route only)
## The route is a data file, tools/looks_routes/<name>.json (gullys, the default):
##   rules   rules set before the start: the hour (base:time_of_day, the clock stood still with base:day_length 0),
##           the weather (base:weather_hold), and nobody else about, so every run is the same
##   start   [x, z] where the player stands first;   square  [x, z], the square that must be built before the start
##   car     {id, at [x, z], yaw in degrees}: the car the route drives, stood there (transient) at the start
##   steps   in order, each one of:
##           {"walk": [[x, z], ...], "last": metres}   by the walk key, facing each place in turn
##           {"get_in": true} / {"get_out": true}       by the use key, the route's car
##           {"drive": [[x, z, m/s], ...], "back": bool} by the pedals and the wheel (player.gd auto_drive)
##           {"shot": name, "from": [x, h, z], "at": [x, h, z]}   a picture; heights above the ground there
## Where the pictures go, under .test/looks/<route>/: last/ this run's; good/ the last run that flagged nothing;
## flagged/ the side-by-side pairs; noise.json each shot's usual noise. A shot changed when the share of its pixels
## that differ by more than DELTA is over NOISE_TIMES its usual noise and over FLOOR. A run that flags nothing
## becomes the good one, and its shares widen each shot's usual noise (never past NOISE_MOST). The first run has
## nothing to be laid beside: it is kept as the good one. --looks-good keeps this run as the good one though it
## flagged (a change made on purpose), and starts the noise again.
## Lines: LOOKS step ..., LOOKS shot <name> same|FLAGGED|new share=<0..1> noise=<0..1>, then
##   LOOKS: ROUTE DONE, <n> shots, <k> flagged[: names]     or     LOOKS: ROUTE STOPPED at step <i>: why   (exit 1)
## Made faults: --looks-break=door (a wall across Gully's doors: the route must stop); --looks-break=sink (every
## piece of the city within 4 m of the route's "sink" point [x, z] put 5 cm down) and --looks-break=curb (the
## pieces within 1.5 m of its "curb" point hidden): with pictures, a shot must be FLAGGED (else LOOKS: FAULT MISSED,
## exit 1); headless, LOOKS: FAULT UNSEEN, exit 1; a route with no such point, or nothing there, stops.
## A shot may carry "crop": [x, y, w, h], pixels of 1280x720: it is compared there only (a crossing's crop).
## --looks-break=empty (the route's steps left out: an empty route must stop, not be DONE) and --looks-break=wide
## (each drive judged against an end 3 m to the side of its own: the drive must stop). --looks-break=nowhere (a walk with
## no places at the end of the route) and --looks-break=still (one that is over where they stand): each must stop.
## "sink" and "curb" each need "sink_shot" or "curb_shot" in the route: the name of the shot whose crop shows the point.
## That shot must be the one FLAGGED: another flagged for something else is no proof.
## --looks-selftest: the comparison alone, on made pictures, no game (LOOKS_SELFTEST: PASS or FAIL);
## --looks-selftest-break makes it blind to small changes, and it must FAIL.

const DELTA := 24              # a pixel changed: any of red, green or blue by more than this (0 to 255)
const FLOOR := 0.0015          # a shot is never flagged for a smaller share of its pixels changed
const NOISE_TIMES := 2.0       # ... nor for less than this times its own usual noise
const NOISE_MOST := 0.02       # the usual noise never widens past this: a shot that noisy is a finding itself
const SIZE := Vector2i(1280, 720)
const STUCK_S := 5.0
const SIDE_MOST := 1.5         # a drive is not done if it ends further than this to the side of its last place (Codex, row 780: 10 m passed)
const END_MOST := 3.0          # ... nor further than this from it at all
const STEP_LEAST := 0.5        # metres: a walk that covers less went nowhere
const AHEAD := 4.5

var main: Node
var me: Node3D
var car: Node3D
var route: Dictionary = {}
var route_name := "gullys"
var fault := ""
var keep_good := false
var pictures := false
var cam: Camera3D
var root_dir := ""
var shots_taken: Array = []
var shot_steps: Dictionary = {}       # shot name -> its step (for its crop)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--looks-route="):
			route_name = a.get_slice("=", 1)
		elif a.begins_with("--looks-break="):
			fault = a.get_slice("=", 1)
		elif a == "--looks-good":
			keep_good = true
	if OS.get_cmdline_user_args().has("--looks-selftest"):
		call_deferred("selftest")
	else:
		call_deferred("run")


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _flat(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


func _v2(p) -> Vector2:
	return Vector2(float(p[0]), float(p[1]))


func run() -> void:
	main = get_parent()
	get_tree().create_timer(400.0).timeout.connect(func(): _stopped(-1, "timed out"))
	var text := FileAccess.get_file_as_string("res://tools/looks_routes/%s.json" % route_name)
	var read = JSON.parse_string(text)
	if not read is Dictionary:
		return _stopped(-1, "no route tools/looks_routes/%s.json" % route_name)
	route = read
	var steps: Array = route.get("steps", []) if route.get("steps") is Array and fault != "empty" else []
	if fault == "nowhere":
		steps = steps + [{"walk": []}]
	elif fault == "still":
		steps = steps + [{"walk": [[0.0, 0.0]], "last": 1.0e9}]
	var nothing := without_places(steps)
	if nothing > 0:                             # (item 813, Codex 2026-12-23: a walk with no places was done at once)
		return _stopped(nothing, "a walk or a drive with no places to go to")
	var moves := 0
	var n_shots := 0
	for s in steps:
		if not s is Dictionary or not (s.has("walk") or s.has("get_in") or s.has("get_out") or s.has("drive") or s.has("shot")):
			return _stopped(-1, "a step the robot cannot do: %s" % str(s))
		moves += 1 if (s.has("walk") or s.has("drive")) else 0
		n_shots += 1 if s.has("shot") else 0
	if moves == 0 or n_shots == 0:              # (Codex, row 780: an empty route said ROUTE DONE)
		return _stopped(-1, "an empty route: %d steps, %d that move, %d shots" % [steps.size(), moves, n_shots])
	root_dir = ProjectSettings.globalize_path("res://.test/looks/" + route_name)
	for d in ["last", "good", "flagged"]:
		DirAccess.make_dir_recursive_absolute(root_dir.path_join(d))
	for f in DirAccess.get_files_at(root_dir.path_join("last")):
		DirAccess.remove_absolute(root_dir.path_join("last").path_join(f))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	pictures = DisplayServer.get_name() != "headless"
	if pictures:
		get_window().size = SIZE
	me = main.local_player()
	var rules: Dictionary = route.get("rules", {})
	for r: String in rules:
		Rules.set_value(r, rules[r])
	var start := _v2(route["start"])
	var at := Vector3(start.x, 0.0, start.y)
	at.y = main.city.stand_on(at) + 1.2
	me.teleport(at)
	var q: Vector2i = Vector2i(int(route["square"][0]), int(route["square"][1]))
	var t := 0.0
	while t < 90.0 and not main.city.is_loaded(q):
		await _wait(0.5)
		t += 0.5
	await _wait(2.0)
	print("LOOKS route %s: %d steps, the square built after %.1f s, %s" % [route_name, route["steps"].size(), t, "pictures %dx%d" % [SIZE.x, SIZE.y] if pictures else "no pictures (headless: the route only)"])
	if route.get("car") is Dictionary:
		var c: Dictionary = route["car"]
		var p := _v2(c["at"])
		var put := Vector3(p.x, main.city.stand_on(Vector3(p.x, 0, p.y)) + 0.6, p.y)
		car = main.spawn_entity({"id": str(c["id"]), "xform": Transform3D(Basis(Vector3.UP, deg_to_rad(float(c.get("yaw", 0.0)))), put), "transient": true}) as Node3D
		await _wait(1.5)
	var bad := _faults()
	if bad != "":
		return _stopped(-1, bad)
	if pictures:
		cam = Camera3D.new()
		cam.far = 1500.0
		main.add_child(cam)
	var done := 0
	for i in steps.size():
		var s: Dictionary = steps[i]
		var why := ""
		if s.has("walk"):
			why = await _walk(s["walk"], float(s.get("last", 0.5)))
		elif s.has("get_in"):
			why = await _get_in()
		elif s.has("get_out"):
			why = await _get_out()
		elif s.has("drive"):
			why = await _drive(s["drive"], bool(s.get("back", false)))
		elif s.has("shot"):
			await _shot(s)
		print("LOOKS step %d %s: %s" % [i + 1, str(s.keys()[0]), "done" if why == "" else why])
		if why != "":
			return _stopped(i + 1, why)
		done += 1
	_judge(done, steps.size())


func _stopped(step: int, why: String) -> void:
	if is_instance_valid(me):
		me.auto_drive = null
	print("LOOKS: ROUTE STOPPED at step %d: %s" % [step, why])
	get_tree().quit(1)


## The made faults, for showing that the robot sees what it was made to see. "" or why the fault cannot be made
## (a route with no point for it, or nothing there to break: each must hit something, Codex row 780).
func _faults() -> String:
	if fault != "" and not fault in ["door", "sink", "curb", "empty", "wide", "nowhere", "still"]:
		return "no made fault called %s" % fault
	if fault == "door":
		var wall := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.4, 4.0, 4.0)
		cs.shape = box
		wall.add_child(cs)
		main.add_child(wall)
		var w := Vector3(-6428.0, 0.0, 7788.0)
		w.y = main.city.stand_on(w) + 1.5
		wall.global_position = w
	elif fault == "sink" or fault == "curb":
		if not (route.get(fault) is Array and (route[fault] as Array).size() == 2):
			return "the route has no \"%s\" point for the made fault" % fault
		if not shot_with_crop(route, str(route.get(fault + "_shot", ""))):
			return "the route names no shot with a crop as its \"%s_shot\"" % fault
		var p := _v2(route[fault])
		var r := 4.0 if fault == "sink" else 1.5
		var n := 0
		for m in main.city.find_children("*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			var c := mi.global_transform * mi.get_aabb().get_center()
			if _flat(c).distance_to(p) < r and mi.get_aabb().size.length() < 12.0:
				n += 1
				if fault == "sink":
					mi.global_position += Vector3.DOWN * 0.05
				else:
					mi.visible = false
		print("LOOKS made fault %s at (%.1f, %.1f): %d pieces" % [fault, p.x, p.y, n])
		if n == 0:
			return "the made fault %s found nothing within %.1f m of (%.1f, %.1f)" % [fault, r, p.x, p.y]
	return ""


## Walks to each place by the walk key, facing it. "" or where they were stopped.
func _walk(places: Array, last: float) -> String:
	var why := ""
	var from := _flat(me.global_position)
	var went := 0.0
	var was := from
	Input.action_press("move_fwd")
	for i in places.size():
		var goal := _v2(places[i])
		var left := _flat(me.global_position).distance_to(goal) / 1.5 + 4.0
		while _flat(me.global_position).distance_to(goal) > (last if i == places.size() - 1 else 0.8):
			var d := goal - _flat(me.global_position)
			me.rotation.y = atan2(-d.x, -d.y)
			await get_tree().physics_frame
			went += _flat(me.global_position).distance_to(was)
			was = _flat(me.global_position)
			left -= get_physics_process_delta_time()
			if left < 0.0:
				why = "on foot, stopped at (%.1f, %.1f) on the way to (%.1f, %.1f)" % [me.global_position.x, me.global_position.z, goal.x, goal.y]
				break
		if why != "":
			break
	Input.action_release("move_fwd")
	if why == "" and went < STEP_LEAST:        # (over before it began: nothing was walked)
		why = "on foot, no way made: %.2f m from (%.1f, %.1f)" % [went, from.x, from.y]
	return why


## The use key. Without a window the player has no camera and hears no keys, so there it is what the key calls.
func _use() -> void:
	if me.cam == null:
		me._use()
		await get_tree().physics_frame
		return
	for down in [true, false]:
		var ev := InputEventAction.new()
		ev.action = "use"
		ev.pressed = down
		ev.strength = 1.0 if down else 0.0
		Input.parse_input_event(ev)
		Input.flush_buffered_events()
		for i in 6:
			await get_tree().physics_frame


func _get_in() -> String:
	if not is_instance_valid(car):
		return "the route's car is not there"
	var d := _flat(car.global_position) - _flat(me.global_position)
	me.rotation.y = atan2(-d.x, -d.y)
	await _wait(0.3)
	await _use()
	var t := 0.0
	while me.vehicle != car and t < 4.0:
		await _wait(0.1)
		t += 0.1
	return "" if me.vehicle == car else "the use key did not put them in the car, %.1f m off" % d.length()


func _get_out() -> String:
	me.auto_drive = null
	await _use()
	var t := 0.0
	while me.vehicle != null and t < 4.0:
		await _wait(0.1)
		t += 0.1
	await _wait(0.6)
	return "" if me.vehicle == null else "the use key did not get them out"


## Drives the car along [x, z, speed] places, as tools/oxgate_trip.gd does (the wheel turned to a place AHEAD
## metres on, the pedals to the speed, slowing in time for a slower place). "" or what went wrong.
func _drive(line: Array, back: bool) -> String:
	if me.vehicle != car:
		return "not at the wheel"
	var way := PackedVector2Array([_flat(car.global_position)])
	var want := [0.0]
	for p in line:
		way.append(Vector2(float(p[0]), float(p[1])))
		want.append(float(p[2]))
	var seg := 0
	var still := 0.0
	var t := 0.0
	var why := ""
	while true:
		var at := _flat(car.global_position)
		while seg < way.size() - 2 and (at - way[seg]).dot((way[seg + 1] - way[seg]).normalized()) >= way[seg].distance_to(way[seg + 1]):
			seg += 1
		var dir := (way[seg + 1] - way[seg]).normalized()
		var along := clampf((at - way[seg]).dot(dir), 0.0, way[seg].distance_to(way[seg + 1]))
		if seg == way.size() - 2 and (at.distance_to(way[-1]) < 0.7 or (at - way[seg + 1]).dot(dir) >= -0.2):
			var end := way[-1] + (Vector2(-dir.y, dir.x) * 3.0 if fault == "wide" else Vector2.ZERO)
			var side := absf(dir.cross(at - end))
			print("LOOKS drive ended %.2f m from its last place, %.2f m to the side" % [at.distance_to(end), side])
			if side > SIDE_MOST or at.distance_to(end) > END_MOST:
				why = "the drive ended %.1f m off its last place (%.1f, %.1f), %.1f m to the side" % [at.distance_to(end), end.x, end.y, side]
			break
		var left := AHEAD if not back else 3.0
		var s := seg
		var aim := way[seg] + dir * along
		while true:
			var room := aim.distance_to(way[s + 1])
			if room >= left or s == way.size() - 2:
				aim += (way[s + 1] - way[s]).normalized() * left
				break
			left -= room
			s += 1
			aim = way[s]
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var turn := atan(2.6 * 2.0 * local.x / maxf(local.x * local.x + local.z * local.z, 0.5))
		var rolling: float = car.linear_velocity.dot(car.global_basis.z) * (-1.0 if back else 1.0)
		var speed: float = want[seg + 1]
		var run_on := at.distance_to(way[seg + 1])
		for i in range(seg + 2, way.size()):
			speed = minf(speed, sqrt(want[i] * want[i] + 2.0 * 2.5 * run_on))
			run_on += way[i - 1].distance_to(way[i])
		speed = minf(speed, sqrt(2.0 * 2.0 * maxf(run_on, 0.0)) + 0.6)
		var gas := clampf((speed - rolling) * 0.55, 0.0, 1.0)
		me.auto_drive = Vector3(-gas if back else gas, clampf(turn / float(car.max_steer), -1.0, 1.0), clampf((rolling - speed - 0.25) * 0.6, 0.0, 1.0))
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		still = still + dt if car.linear_velocity.length() < 0.4 else 0.0
		if still > STUCK_S or t > 90.0:
			why = "the car stuck at (%.1f, %.1f)" % [at.x, at.y]
			break
		if me.vehicle != car:
			why = "no longer at the wheel, at (%.1f, %.1f)" % [at.x, at.y]
			break
	var held := 0.0
	while held < 4.0 and me.vehicle == car and car.linear_velocity.length() > 0.15:
		me.auto_drive = Vector3(0, 0, 1)
		await get_tree().physics_frame
		held += get_physics_process_delta_time()
	me.auto_drive = Vector3(0, 0, 1) if why == "" else null
	return why


## A picture from the shot's own spot, the player hidden (where they stand differs by a hand's width run to run).
func _shot(s: Dictionary) -> void:
	var name := str(s["shot"])
	shots_taken.append(name)
	shot_steps[name] = s
	if not pictures:
		print("LOOKS shot %s: no picture (headless)" % name)
		return
	var f: Array = s["from"]
	var a: Array = s["at"]
	var from := Vector3(float(f[0]), 0.0, float(f[2]))
	from.y = main.city.stand_on(from) + float(f[1])
	var to := Vector3(float(a[0]), 0.0, float(a[2]))
	to.y = main.city.stand_on(to) + float(a[1])
	var seen := me.visible
	me.visible = false
	cam.look_at_from_position(from, to, Vector3.UP)
	cam.current = true
	await _wait(1.5)
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png(root_dir.path_join("last").path_join(name + ".png"))
	cam.current = false
	if is_instance_valid(me.cam):
		me.cam.current = true
	me.visible = seen


## This run beside the last good one, shot by shot.
func _judge(done: int, total: int) -> void:
	me.auto_drive = null
	var flagged: Array = []
	if pictures:
		var noise_path := root_dir.path_join("noise.json")
		var noise: Dictionary = {}
		var nr = JSON.parse_string(FileAccess.get_file_as_string(noise_path)) if FileAccess.file_exists(noise_path) else null
		if nr is Dictionary and not keep_good:
			noise = nr
		var shares := {}
		for name: String in shots_taken:
			var good := root_dir.path_join("good").path_join(name + ".png")
			var mine := root_dir.path_join("last").path_join(name + ".png")
			if not FileAccess.file_exists(good):
				print("LOOKS shot %s new: nothing to lay it beside" % name)
				continue
			var r := compare(Image.load_from_file(good), Image.load_from_file(mine), DELTA, crop_of(shot_steps.get(name, {})))
			var usual := float(noise.get(name, 0.0))
			var bar := maxf(FLOOR, usual * NOISE_TIMES)
			var flag: bool = r["share"] > bar
			shares[name] = r["share"]
			print("LOOKS shot %s %s share=%.4f noise=%.4f bar=%.4f" % [name, "FLAGGED" if flag else "same", r["share"], usual, bar])
			if flag:
				flagged.append(name)
				var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "-")
				(r["pair"] as Image).save_png(root_dir.path_join("flagged").path_join("%s_%s.png" % [stamp, name]))
		if fault != "":
			pass                                 # (a run with a made fault is never kept as the good one)
		elif flagged.is_empty() or keep_good:
			for name: String in shots_taken:
				DirAccess.copy_absolute(root_dir.path_join("last").path_join(name + ".png"), root_dir.path_join("good").path_join(name + ".png"))
				noise[name] = minf(NOISE_MOST, maxf(float(noise.get(name, 0.0)), float(shares.get(name, 0.0))))
			var fw := FileAccess.open(noise_path, FileAccess.WRITE)
			fw.store_string(JSON.stringify(noise, "\t"))
			fw.close()
			print("LOOKS this run is now the good one%s" % (" (--looks-good)" if keep_good and not flagged.is_empty() else ""))
	print("LOOKS: ROUTE DONE, %d of %d steps, %d shots, %d flagged%s" % [done, total, shots_taken.size(), flagged.size(), (": " + ", ".join(flagged)) if not flagged.is_empty() else ""])
	var missed := ""
	if fault in ["sink", "curb"]:            # a made fault the pictures must see: the run fails unless a shot is FLAGGED
		if not pictures:
			missed = "LOOKS: FAULT UNSEEN, %s: headless, no pictures to see it in" % fault
		elif not flagged.has(str(route.get(fault + "_shot", ""))):
			missed = "LOOKS: FAULT MISSED, %s: its own shot %s is not flagged (flagged: %s)" % [fault, route.get(fault + "_shot", ""), ", ".join(flagged)]
	if missed != "":
		print(missed)
	await _wait(0.3)
	get_tree().quit(0 if missed == "" else 1)


## The first walk or drive with no places to go to, counted from 1; 0 when there is none.
static func without_places(steps: Array) -> int:
	for i in steps.size():
		for k in ["walk", "drive"]:
			if steps[i] is Dictionary and steps[i].has(k) and not (steps[i][k] is Array and not (steps[i][k] as Array).is_empty()):
				return i + 1
	return 0


## Has the route a shot of this name that carries a crop?
static func shot_with_crop(r: Dictionary, name: String) -> bool:
	return name != "" and (r.get("steps", []) as Array).any(func(s): return s is Dictionary and str(s.get("shot", "")) == name and crop_of(s).has_area())


## A shot's fixed crop [x, y, w, h] in pixels of SIZE, or none (the whole picture). A crop is laid over the one
## place a shot is for (a crossing), so a fault there is a share of the crop, not lost in the frame: at 1280x720
## the bar of FLOOR is 1,383 pixels of the whole picture (Codex, row 780).
static func crop_of(s: Dictionary) -> Rect2i:
	if s.get("crop") is Array and (s["crop"] as Array).size() == 4:
		var c: Array = s["crop"]
		return Rect2i(int(c[0]), int(c[1]), int(c[2]), int(c[3])).intersection(Rect2i(Vector2i.ZERO, SIZE))
	return Rect2i()


## {share, pair}: the share of pixels changed by more than DELTA, and the good one, this one and the changes in red,
## side by side (half size).
static func compare(a: Image, b: Image, delta: int = DELTA, crop := Rect2i()) -> Dictionary:
	if a == null or b == null or a.is_empty() or b.is_empty():
		return {"share": 1.0, "pair": Image.create(8, 8, false, Image.FORMAT_RGBA8)}
	if crop.has_area():
		if a.get_size() != b.get_size():
			b.resize(a.get_width(), a.get_height(), Image.INTERPOLATE_BILINEAR)
		a = a.get_region(crop.intersection(Rect2i(Vector2i.ZERO, a.get_size())))
		b = b.get_region(crop.intersection(Rect2i(Vector2i.ZERO, b.get_size())))
	a.convert(Image.FORMAT_RGBA8)
	b.convert(Image.FORMAT_RGBA8)
	if a.get_size() != b.get_size():
		b.resize(a.get_width(), a.get_height(), Image.INTERPOLATE_BILINEAR)
	var da := a.get_data()
	var db := b.get_data()
	var dd := db.duplicate()
	var hits := 0
	var i := 0
	while i < da.size():
		if maxi(absi(da[i] - db[i]), maxi(absi(da[i + 1] - db[i + 1]), absi(da[i + 2] - db[i + 2]))) > delta:
			hits += 1
			dd[i] = 255; dd[i + 1] = 0; dd[i + 2] = 0
		else:
			dd[i] = db[i] >> 2; dd[i + 1] = db[i + 1] >> 2; dd[i + 2] = db[i + 2] >> 2
		i += 4
	var w := a.get_width()
	var h := a.get_height()
	var diff := Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, dd)
	var pair := Image.create(w * 3, h, false, Image.FORMAT_RGBA8)
	pair.blit_rect(a, Rect2i(0, 0, w, h), Vector2i(0, 0))
	pair.blit_rect(b, Rect2i(0, 0, w, h), Vector2i(w, 0))
	pair.blit_rect(diff, Rect2i(0, 0, w, h), Vector2i(w * 2, 0))
	pair.resize(w * 3 / 2, h / 2, Image.INTERPOLATE_BILINEAR)
	return {"share": float(hits) / float(maxi(1, da.size() / 4)), "pair": pair}


## The comparison alone, on made pictures: a run's own noise (every pixel off by a little, and a few by a lot, as
## a frame's antialiasing differs) is not flagged; a strip the size of a sunk crosswalk's edge seen from 8 m, or a
## curb's face gone, is.
func selftest() -> void:
	var blind := OS.get_cmdline_user_args().has("--looks-selftest-break")
	var rng := RandomNumberGenerator.new()
	rng.seed = 813
	var w := SIZE.x                         # the real picture's size (Codex, row 780: at 320x180 small faults passed
	var h := SIZE.y                         # that a 1280x720 picture loses in its 1,383-pixel bar)
	var base := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			base.set_pixel(x, y, Color(0.3 + 0.4 * x / w, 0.5, 0.2 + 0.5 * y / h))
	var crop := Rect2i(480, 440, 320, 180)  # the crossing's fixed crop: the faults lie in it
	var noisy := base.duplicate() as Image
	for k in int(w * h * 0.0005):          # a few pixels far off: edges a frame draws differently
		noisy.set_pixel(rng.randi_range(0, w - 1), rng.randi_range(0, h - 1), Color(1, 1, 1))
	for y in h:
		for x in w:
			var c := noisy.get_pixel(x, y)
			noisy.set_pixel(x, y, Color(clampf(c.r + rng.randf_range(-0.04, 0.04), 0, 1), c.g, c.b))
	var sunk := noisy.duplicate() as Image
	sunk.fill_rect(Rect2i(600, 520, 60, 3), Color(0.35, 0.35, 0.36))       # a crosswalk's 60 px edge, 3 px dark
	var hollow := noisy.duplicate() as Image
	hollow.fill_rect(Rect2i(520, 540, 50, 2), Color(0.05, 0.05, 0.05))      # a curb's face, 50 px by 2, gone dark
	var bar := FLOOR if not blind else 0.05
	var fails := 0
	for c in [["the same build's noise, cropped", noisy, false, crop], ["a crosswalk sunk, cropped", sunk, true, crop], ["a curb face missing, cropped", hollow, true, crop],
			["a crosswalk sunk, the whole picture (lost in it: why a crop)", sunk, false, Rect2i()], ["a curb face missing, the whole picture", hollow, false, Rect2i()]]:
		var r := compare(base.duplicate(), (c[1] as Image).duplicate(), DELTA, c[3])
		var flag: bool = r["share"] > bar
		var ok: bool = flag == c[2]
		if not ok:
			fails += 1
		print("LOOKS_SELFTEST %s: %s share=%.4f bar=%.4f, %s" % ["ok" if ok else "FAIL", c[0], r["share"], bar, "flagged" if flag else "not flagged"])
	# (item 813, Codex 2026-12-23: a step that goes nowhere, and a made fault with no crop of its own to be seen in)
	var cropped := {"steps": [{"shot": "a", "crop": [480, 440, 320, 180]}, {"shot": "b"}]}
	for c in [["a walk with no places is found", without_places([{"shot": "a"}, {"walk": []}]) == 2], ["a drive with no places is found", without_places([{"drive": []}]) == 1],
			["a walk with a place is let by", without_places([{"walk": [[1, 2]]}]) == 0], ["a shot with a crop will do for a made fault", shot_with_crop(cropped, "a")],
			["a shot without one will not", not shot_with_crop(cropped, "b")], ["nor a name the route has not", not shot_with_crop(cropped, "c")]]:
		if not c[1]:
			fails += 1
		print("LOOKS_SELFTEST %s: %s" % ["ok" if c[1] else "FAIL", c[0]])
	print("LOOKS_SELFTEST: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)
