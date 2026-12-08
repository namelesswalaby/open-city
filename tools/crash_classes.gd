extends Node
## Development tool: car damage against the bar, every class of car (pool P67; item 167 moved it
## onto the airfield). Each class (a saloon, a pickup, a van, the army truck, a motorcycle) is run
## at 10, 20 and 40 m/s into a wall, into a parked saloon side on, and into a post (the game's
## lamp post: a 0.22 m box, 5.2 m tall, core/square.gd _stand_lamps), on the airport's runway
## and the level airfield beside it: real ground, where a windowed copy shows cars crashing on
## the ground (walaby, 2026-12-07: "cars are driving in the air"; "why doesnt it do crash tests
## at the airport or something"). One lane per class and target, along the runway, 20 m apart;
## in each lane the three speeds in a row, 10 first, each with room to run up (40 m/s: 120 m).
## The map's own movable things within 100 m of a lane are taken away first, and nothing may
## stand in a lane. Each crash is measured two seconds after the touch: the harm, the dents
## (marks), the doors and the bonnet, the parts lost, the smoke, the fire and the wreck. The cars
## are left where they stopped until every fire is out, and then a guest's picture of every one
## is set beside the host's.
##     host:  -- --host --crashclasses --port=N
##     guest: -- --join=127.0.0.1 --crashclasses=guest --port=N     (within 40 s of the host)
##     ... --crashclasses-only=sedan,van    only those classes (their file names)
##     ... --crashclasses-break=post        the post is not solid: P3 must FAIL
##     ... --crashclasses-break=far         every target stands 30 m past where the car is let go: K1 must FAIL
##     ... --crash-watch                    a camera that follows each car and its target (for a window),
##                                          and a picture of each run-up and touch in user://crash_shots/
## Every step of every run is written to user://crash_frames.csv (crash_frames_<port>.csv with --port=): the crash, the time, the car's
## height over its resting height, its speed, and the distance from its front to the target.
## Verdicts:
##   F1 every lane is on level, solid ground (the floor under each start and target is where
##      the map says, and the lanes rise less than 0.5 m);
##   A1 nothing stands in a lane, and nothing of the map's that moves is within 100 m of one;
##   H1 each car is within 0.5 m of its resting height over the floor from 1 s after it was
##      set down until it touches (no car drives in the air);
##   K1 each car struck its target: its front came within 0.3 m of the target's face, the touch
##      took at least a quarter of its speed within half a second, and the speed it struck at is
##      within 15% of the one named;
##   C1 into a wall the harm grows with speed (10 < 20 < 40), and so into a post;
##   C2 at 10 m/s into a wall it is marked (a dent or a part gone, the body or the bumper),
##      not wrecked; at 40 m/s it is a wreck (or, for a class with 1000 health or more, it
##      has lost at least a quarter of it);
##   C3 a car with doors and a bonnet: at 20 m/s into a wall the bonnet is dented or gone and
##      the doors are not lost (a wall hit nose first does not take doors off);
##   C4 a car with a bonnet that is wrecked burns (fire 1) and then is burnt out (2);
##   P3 a post stops a car: at 20 m/s into one it takes at least half the harm of a wall
##      at 20 (a post that is not solid, or that the car slides past, does not);
##   R1 the saloon rammed side on: its doors on the struck side dented at 20 m/s, and at 40
##      m/s a door or wheel of that side off or crumpled;
##   G1 (with a guest) the guest shows every car as the host does: parts on, dents, cracks,
##      smoke, fire, wreck. Without a guest G1 fails.
## Ends with CRASHCLASSES: PASS or FAIL, after a table of what was measured.

const SPEEDS := [10.0, 20.0, 40.0]
const TARGETS := ["wall", "car", "post"]
const CLASSES := ["sedan", "pickup", "van", "army_truck", "motorcycle"]
const LANE_GAP := 20.0          # between lanes, across the runway
const ROWS := 8                 # lanes side by side (the runway's tarmac takes three, the level airfield the rest)
const SLOT := 160.0             # along a lane, from one target to the next
const ACCEL := 10.0             # m/s2 while a car runs up: 40 m/s takes 80 m, then a second at speed
const CLEAR := 100.0            # the map's movable things this close to a lane are taken away
const FAR_BREAK := 30.0         # --crashclasses-break=far: how far past the let-go point the target stands
var csv_path := "user://crash_frames.csv"   # (crash_frames_<port>.csv with --port=, so that two runs side by side keep their own)

var main: Node
var failed := 0
var rows: Array = []
var cars: Array = []              # [label, car] left on the ground for the guest's look
var set_down: Array = []         # cars harmed by being set down from 0.6 m, before they were driven
var guest := 0
var guest_seen: Dictionary = {}   # the guest's last report: car name -> its picture
var _break := ""
var _watch := false
var _cam: Camera3D
var _csv: FileAccess
var _ours: Dictionary = {}        # instance ids of the bodies this test made
var layout := {}                  # the runway: x0, x1 (the usable length), zc (its centre line)
var floor_wrong: Array = []
var air: Array = []               # crashes in which the car left the ground before its touch
var missed: Array = []            # crashes in which the car did not strike its target
var highest := 0.0                # the most any car was off its resting height before its touch
var worst_speed := 0.0            # the worst struck speed against the named one (a fraction off)
var cleared := 0
var cleared_names: Array = []
var in_lane: Array = []


func run(m: Node, mode: String) -> void:
	main = m
	name = "CrashClasses"        # (the same path on both copies, for the guest's report)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crashclasses-break="):
			_break = a.get_slice("=", 1)
		if a == "--crash-watch":
			_watch = true
		if a.begins_with("--port="):
			csv_path = "user://crash_frames_%s.csv" % a.get_slice("=", 1)
	while main.city == null:
		await get_tree().physics_frame
	layout = runway_layout(main.city)
	if mode == "guest":
		await _guest_half()
		return
	if layout.is_empty():
		_say(false, "F1 the map has no runway (a base:runway_west block with base:runway blocks east of it)")
		print("CRASHCLASSES: FAIL (1)")
		get_tree().quit()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	me.collision_layer = 0          # (a car that strays from its lane goes through the onlooker, not round it)
	# The blocks under the lanes are kept alive while the test runs: a block far from every player
	# puts its things away (core/city.gd _stash), and the wrecks must stay for the guest's look.
	var ax: float = layout["x0"]
	while ax <= layout["x1"] + 1.0:
		main.city.extra_anchors.append(Vector3(ax, main.city.height(ax, layout["zc"] + LANE_GAP * 2.5), layout["zc"] + LANE_GAP * 2.5))
		ax += 100.0
	_stand(me, Vector3(layout["x0"], 0, layout["zc"] - LANE_GAP * 1.5))
	print("CRASHCLASSES the runway: x %.0f to %.0f along z %.0f; lanes %.0f m apart from z %.0f to %.0f" % [layout["x0"], layout["x1"], layout["zc"], LANE_GAP, _lane_z(0), _lane_z(ROWS - 1)])
	_csv = FileAccess.open(csv_path, FileAccess.WRITE)
	if _csv:
		_csv.store_line("crash,t,x,height,speed,to_target")
	if _watch:
		_cam = Camera3D.new()
		_cam.far = 2000.0
		main.add_child(_cam)
		_cam.current = true
	var classes: Array = CLASSES.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crashclasses-only="):
			classes = Array(a.get_slice("=", 1).split(",", false))
	# The guest: wait for one to join (up to 40 s); G1 fails without one.
	var waited := 0.0
	while guest == 0 and waited < 40.0:
		for p in main.players.get_children():
			if int(p.get("peer_id")) > 1:
				guest = int(p.get("peer_id"))
		await _wait(0.5)
		waited += 0.5
	print("CRASHCLASSES a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	await _wait(2.0 if guest else 0.0)

	var res := {}
	for ci in classes.size():
		for ti in TARGETS.size():
			var lane: int = CLASSES.find(classes[ci]) * TARGETS.size() + ti
			for si in SPEEDS.size():
				res["%s %s %d" % [classes[ci], TARGETS[ti], int(SPEEDS[si])]] = await _crash(classes[ci], TARGETS[ti], SPEEDS[si], lane, si)
	if _csv:
		_csv.close()
	print("CRASHCLASSES %-20s %6s %6s %6s %-24s %-28s %5s %5s %5s  %s" % ["crash", "struck", "harm", "health", "dents", "doors / bonnet", "smoke", "wreck", "fire", "parts lost"])
	for line in rows:
		print("CRASHCLASSES " + line)

	_say(floor_wrong.is_empty(), "F1 every lane is on level, solid ground: %s" % ("the floor under each start and target where the map has it, within 0.3 m, the lanes rising %.2f m" % layout["rise"] if floor_wrong.is_empty() else str(floor_wrong.slice(0, 4))))
	_say(in_lane.is_empty(), "A1 nothing stood in a lane (%s); %d movable things of the map's within %.0f m taken away first %s" % ["none" if in_lane.is_empty() else str(in_lane.slice(0, 4)), cleared, CLEAR, cleared_names])
	_say(air.is_empty(), "H1 every car stayed within 0.5 m of its resting height over the floor from 1 s in until its touch (the most: %.2f m)%s" % [highest, "" if air.is_empty() else ": " + str(air.slice(0, 4))])
	_say(missed.is_empty(), "K1 every car struck its target at its named speed (the worst struck speed %.0f%% off)%s" % [worst_speed * 100.0, "" if missed.is_empty() else ": no hit in %d: %s" % [missed.size(), missed.slice(0, 4)]])
	for cls in classes:
		var w: Array = [res["%s wall 10" % cls], res["%s wall 20" % cls], res["%s wall 40" % cls]]
		var p: Array = [res["%s post 10" % cls], res["%s post 20" % cls], res["%s post 40" % cls]]
		_say(w[0]["harm"] < w[1]["harm"] and w[1]["harm"] < w[2]["harm"] and p[0]["harm"] <= p[1]["harm"] and p[1]["harm"] < p[2]["harm"],
			"C1 %s: the harm grows with speed, into a wall %.0f, %.0f, %.0f; into a post %.0f, %.0f, %.0f" % [cls, w[0]["harm"], w[1]["harm"], w[2]["harm"], p[0]["harm"], p[1]["harm"], p[2]["harm"]])
		var tough: bool = w[2]["full"] >= 1000.0
		_say(not w[0]["wrecked"] and (w[0]["dents"] > 0 or w[0]["lost"].size() > 0) and (w[2]["wrecked"] or (tough and w[2]["harm"] >= 0.25 * w[2]["full"])),
			"C2 %s: at 10 m/s into a wall marked (%d dents, lost %s), not wrecked; at 40 m/s wrecked %s (harm %.0f of %.0f health)" % [cls, w[0]["dents"], w[0]["lost"], w[2]["wrecked"], w[2]["harm"], w[2]["full"]])
		if w[1]["has_bonnet"]:
			_say(w[1]["bonnet"] != "" and w[1]["doors_lost"] == 0, "C3 %s: at 20 m/s into a wall the bonnet is %s, %d doors lost" % [cls, w[1]["bonnet"] if w[1]["bonnet"] != "" else "untouched", w[1]["doors_lost"]])
			var wrecks: Array = []
			var burnt := true
			for r in [w[2], p[2], res["%s car 40" % cls]]:
				if r["wrecked"]:
					wrecks.append(r["fire_seen"])
					burnt = burnt and r["fire_seen"] == [1, 2]
			_say(burnt, "C4 %s: every wreck burns and burns out: fire seen %s" % [cls, wrecks])
		_say(p[1]["harm"] >= 0.5 * w[1]["harm"], "P3 %s: a post at 20 m/s stops it as a wall nearly does: harm %.0f against %.0f" % [cls, p[1]["harm"], w[1]["harm"]])
	_say(set_down.is_empty(), "S1 a car set down from 0.6 m takes no harm: %s" % ("none did" if set_down.is_empty() else str(set_down.slice(0, 4))))
	if classes.has("sedan"):
		var r20: Dictionary = res["sedan car 20"]
		var r40: Dictionary = res["sedan car 40"]
		_say(r20["struck_doors_dented"] >= 1 and r40["struck_side_off_or_crumpled"] >= 1,
			"R1 the saloon rammed side on: struck-side doors dented at 20 m/s (%d), a door or wheel off or crumpled at 40 (%d)" % [r20["struck_doors_dented"], r40["struck_side_off_or_crumpled"]])

	# Every fire out, then the guest's picture beside the host's.
	await _wait(9.0)
	var host_pics := {}
	for entry in cars:
		if is_instance_valid(entry[1]):
			host_pics[str(entry[1].name)] = _picture(entry[1], true)
	var same := 0
	var differ: Array = []
	var tries := 0
	while tries < 10:
		await _wait(1.0)
		tries += 1
		same = 0
		differ = []
		for nm in host_pics:
			if guest_seen.get(nm, "") == host_pics[nm]:
				same += 1
			else:
				differ.append(nm)
		if differ.is_empty():
			break
	for nm in differ.slice(0, 4):
		print("CRASHCLASSES guest differs on %s:\n    host  %s\n    guest %s" % [_label(nm), host_pics[nm], guest_seen.get(nm, "(not seen)")])
	_say(guest != 0 and differ.is_empty() and same > 0, "G1 the guest shows every car as the host does: %d of %d the same" % [same, host_pics.size()])
	print("CRASHCLASSES frames of every run: %s" % csv_path)
	print("CRASHCLASSES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Where the crash lanes go: along the map's runway, found from its blocks (a base:runway_west
## block, then base:runway... blocks east of it to a base:runway_east). Both copies work it out
## the same way. Empty when the map has no runway.
static func runway_layout(city: Node) -> Dictionary:
	var west = null
	for k: Vector2i in city.cells:
		if str(city.cells[k]["block_id"]) == "base:runway_west":
			west = k
	if west == null:
		return {}
	var size: float = city.cell_size
	var k: Vector2i = west
	while city.cells.has(k + Vector2i(1, 0)) and str(city.cells[k + Vector2i(1, 0)]["block_id"]).begins_with("base:runway"):
		k += Vector2i(1, 0)
	var out := {"x0": west.x * size - size * 0.5 + 20.0, "x1": k.x * size + size * 0.5 - 20.0, "zc": west.y * size}
	var low := INF
	var high := -INF
	for row in ROWS:
		var x: float = out["x0"]
		while x <= out["x1"]:
			var y: float = city.height(x, out["zc"] - LANE_GAP + row * LANE_GAP)
			low = minf(low, y)
			high = maxf(high, y)
			x += 10.0
	out["rise"] = high - low
	return out


func _lane_z(row: int) -> float:
	return layout["zc"] - LANE_GAP + row * LANE_GAP


## Lane `lane` (class * 3 + target), the `slot`th crash in it: the target's face (x) and the lane (z).
func _lane_at(lane: int, slot: int) -> Vector2:
	var column := int(lane / ROWS)
	var row := lane % ROWS
	var col_len: float = (layout["x1"] - layout["x0"]) * 0.5
	return Vector2(layout["x0"] + column * col_len + 125.0 + slot * SLOT, _lane_z(row))


func _label(nm: String) -> String:
	for entry in cars:
		if is_instance_valid(entry[1]) and str(entry[1].name) == nm:
			return "%s (%s)" % [entry[0], nm]
	return nm


## One crash: the car is set down `run` metres back from its target's face in its lane, runs up
## at ACCEL to `speed` and is held there until it touches, then left alone; measured two seconds
## on, and watched for fire for nine more.
func _crash(cls: String, what: String, speed: float, lane: int, slot: int) -> Dictionary:
	var spot := _lane_at(lane, slot)
	var hit_x := spot.x                      # where the car is let go: the target's face, unless it is broken away
	var face_x := hit_x + (FAR_BREAK if _break == "far" else 0.0)
	var z := spot.y
	var run_len := speed * speed / (2.0 * ACCEL) + speed * 1.0
	var me: Node3D = main.local_player()
	_stand(me, Vector3(hit_x - run_len * 0.5, 0, z - LANE_GAP * 0.5))
	await _wait(0.6)
	var g_target := await _floor(face_x, z)
	var g_start := await _floor(hit_x - run_len, z)
	var label := "%s %s %d" % [cls, what, int(speed)]
	for pair in [[face_x, g_target], [hit_x - run_len, g_start]]:
		var want: float = main.city.height(pair[0], z)
		if is_nan(pair[1]) or absf(pair[1] - want) > 0.3:
			floor_wrong.append("%s: at x %.0f the floor is %s, the map says %.2f" % [label, pair[0], "missing" if is_nan(pair[1]) else "%.2f" % pair[1], want])
	var gy: float = main.city.height(face_x, z)
	_clear(Vector2(hit_x - run_len - 10.0, z), Vector2(face_x + 10.0, z), label)
	var target: Node3D = null
	if what == "wall":
		target = _slab(Vector3(face_x + 0.5, gy + 1.5, z), Vector3(1, 3, 8))
	elif what == "post":
		target = _slab(Vector3(face_x + 0.11, gy + 2.6, z), Vector3(0.22, 5.2, 0.22))
		if _break == "post":
			target.collision_layer = 0
	else:
		target = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(face_x + 0.9, gy + 0.6, z)), "transient": true})
		_ours[target.get_instance_id()] = true
	var car: Node3D = main.spawn_entity({"id": "base:" + cls, "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(hit_x - run_len, gy + 0.6, z)), "transient": true})
	_ours[car.get_instance_id()] = true
	var half: float = car.body_size.z * 0.5
	var side := ""
	if what == "car":
		face_x = target.global_position.x - target.body_size.x * 0.5
		if _break != "far":
			hit_x = face_x
		var facing: Vector3 = target.global_basis.inverse() * Vector3(-1, 0, 0)       # towards the hitter, in the struck car's space, before the blow
		side = "_l" if facing.x > 0.0 else "_r"
	var tps := float(Engine.physics_ticks_per_second)
	var t_in := 0.0
	while t_in < 1.2:
		await get_tree().physics_frame
		t_in += 1.0 / tps
		_follow(car, target)
	var rest: float = car.global_position.y - main.city.height(car.global_position.x, z)      # its resting height over the floor
	var full: float = car.health
	if car.full_health - car.health > 0.0 or car.marks != "":
		set_down.append("%s: %.1f harm, marks '%s'" % [label, car.full_health - car.health, car.marks])
	var struck_full: float = float(target.health) if what == "car" else 0.0
	# The run-up, held to the lane, until it touches within the next step.
	var v := 0.0
	var off := 0.0
	var held := 0.0
	var speeds: Array = []               # [time, speed along the lane, gap to the face] each step, from the let-go on
	while held < 20.0:
		await get_tree().physics_frame
		held += 1.0 / tps
		t_in += 1.0 / tps
		var front: float = car.global_position.x + half
		off = maxf(off, absf(car.global_position.y - main.city.height(car.global_position.x, z) - rest))
		_frame(label, t_in, car, rest, z, face_x)
		_follow(car, target)
		if front + v / tps > hit_x - 0.05:      # (it touches within the next step: let go, so the blow is the game's own)
			break
		v = minf(speed, v + ACCEL / tps)
		if _cam and absf(held - 1.0) < 0.5 / tps:
			_shot(label + " run")
		car.linear_velocity = Vector3(v, car.linear_velocity.y, 0)
		if not car.bike.is_empty():
			car.angular_velocity = Vector3.ZERO
	highest = maxf(highest, off)
	if off > 0.5:
		air.append("%s: %.2f m off the floor" % [label, off])
	var fire_seen: Array = []
	var t := 0.0
	var r := {}
	var why := OS.get_cmdline_user_args().has("--crashclasses-why")
	var step := 0
	var closest := INF
	var struck_at := -1.0
	var top: float = car.linear_velocity.x   # the fastest along the lane since the let-go (the speed it struck at)
	while t < 11.0:
		await get_tree().physics_frame
		t += 1.0 / tps
		t_in += 1.0 / tps
		step += 1
		var gap: float = face_x - (car.global_position.x + half)
		var along: float = car.linear_velocity.x
		if t <= 0.5:
			closest = minf(closest, gap)
			top = maxf(top, along) if struck_at < 0.0 else top
			if struck_at < 0.0 and top - along >= 0.25 * speed and gap < 0.3:
				struck_at = top
		_frame(label, t_in, car, rest, z, face_x)
		_follow(car, target)
		if _cam and step == 1:
			_shot(label + " touch")
		if why and step <= 14:
			print("CRASHCLASSES why %s step %d: front %.2f to the face, speed %.1f, bumped %d, touch_from %s, health %.0f" % [label, step, -gap, car.linear_velocity.length(), car._bumped, car._touch_from, car.health])
		if car.fire > 0 and not fire_seen.has(car.fire):
			fire_seen.append(car.fire)
		if r.is_empty() and t >= 2.0:
			r = _measure(car, full)
		if t >= 2.0 and (not car.wrecked or car.fire == 2 or not car.burns):
			break
	var off_speed: float = absf(struck_at - speed) / speed if struck_at > 0.0 else 1.0
	if struck_at < 0.0 or off_speed > 0.15:
		missed.append("%s: closest %.2f m, %s" % [label, closest, "struck at %.1f m/s" % struck_at if struck_at > 0.0 else "no blow"])
	else:
		worst_speed = maxf(worst_speed, off_speed)
	r["fire_seen"] = fire_seen
	if what == "car":
		var struck_dented := 0
		var struck_off := 0
		var marks: String = target.marks
		var side_parts: Array = ["door_f", "door_r", "wheel_f", "wheel_r"]
		for base in side_parts:
			var part: String = base + side.substr(1)
			if (base.begins_with("door")) and (marks.contains(part + ":1") or marks.contains(part + ":2")):
				struck_dented += 1
			if target.lost.contains(part) or marks.contains(part + ":2"):
				struck_off += 1
		r["struck_doors_dented"] = struck_dented
		r["struck_side_off_or_crumpled"] = struck_off
		r["struck"] = "struck %.0f harm, marks %s, lost %s" % [struck_full - target.health, marks if marks != "" else "-", target.lost if target.lost != "" else "-"]
	rows.append("%-20s %6s %6.0f %6.0f %-24s %-28s %5d %5s %5s  %s%s" % [label, "%.1f" % struck_at if struck_at > 0.0 else "none", r["harm"], car.health, r["marks_short"], "%d lost, %s" % [r["doors_lost"], r["bonnet"] if r["bonnet"] != "" else "bonnet -"] if r["has_bonnet"] else "-",
		r["smoke"], r["wrecked"], str(fire_seen), car.lost if car.lost != "" else "-", ("  / " + r["struck"]) if r.has("struck") else ""])
	cars.append([label, car])
	if target is RigidBody3D:
		cars.append([label + " (struck)", target])
	return r


## One step of a run into the frames file.
func _frame(label: String, t: float, car: Node3D, rest: float, z: float, face_x: float) -> void:
	if _csv:
		_csv.store_line("%s,%.3f,%.2f,%.3f,%.2f,%.2f" % [label.replace(" ", "_"), t, car.global_position.x, car.global_position.y - main.city.height(car.global_position.x, z) - rest, car.linear_velocity.length(), face_x - (car.global_position.x + car.body_size.z * 0.5)])


## The camera for --crash-watch: beside the lane, looking at the car and its target, far enough
## back to hold both.
func _follow(car: Node3D, target: Node3D) -> void:
	if _cam == null or not is_instance_valid(car) or not is_instance_valid(target):
		return
	var a: Vector3 = car.global_position
	var b: Vector3 = target.global_position
	var mid := (a + b) * 0.5
	var back := clampf(absf(b.x - a.x) * 0.55, 9.0, 70.0)
	_cam.global_position = mid + Vector3(-back * 0.35, 2.0 + back * 0.3, -back)
	_cam.look_at(mid + Vector3(0, 0.6, 0), Vector3.UP)


## --crash-watch: what the camera sees, into user://crash_shots/ (the game's picture alone).
func _shot(what: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute("user://crash_shots")
	var img := get_viewport().get_texture().get_image()
	if img:
		img.save_png("user://crash_shots/%s.png" % what.replace(" ", "_"))


## Puts the onlooker on the ground at `at` (its own y is ignored).
func _stand(me: Node3D, at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(at.x, main.city.height(at.x, at.z) + 0.2, at.z)


## The floor's height under (x, z), by a ray from above: NAN while the ground there is not built
## (it is waited for, up to five seconds).
func _floor(x: float, z: float) -> float:
	var want: float = main.city.height(x, z)
	var waited := 0.0
	while waited < 5.0:
		var q := PhysicsRayQueryParameters3D.create(Vector3(x, want + 30.0, z), Vector3(x, want - 30.0, z))
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty() and not _ours.has(hit["collider"].get_instance_id()):
			return hit["position"].y
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	return NAN


## Clears a lane from `a` to `b`: the map's vehicles and people within CLEAR of it are taken
## away, and anything solid standing in it (1 m to 4 m over the floor, 3 m either side) is noted.
func _clear(a: Vector2, b: Vector2, label: String) -> void:
	for group in ["vehicles", "npcs"]:
		for body in get_tree().get_nodes_in_group(group):
			if _ours.has(body.get_instance_id()) or not (body is Node3D) or body.is_queued_for_deletion():
				continue
			var p: Vector3 = body.global_position
			var dx := maxf(0.0, maxf(a.x - p.x, p.x - b.x))
			var dz := absf(p.z - a.y)
			if Vector2(dx, dz).length() < CLEAR:
				if cleared_names.size() < 6:
					cleared_names.append(str(body.get_meta("data", {}).get("id", body.name)))
				body.queue_free()
				cleared += 1
	var box := BoxShape3D.new()
	box.size = Vector3(b.x - a.x, 3.0, 6.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	var mid := (a + b) * 0.5
	q.transform = Transform3D(Basis(), Vector3(mid.x, main.city.height(mid.x, mid.y) + 2.5, mid.y))
	for hit in main.get_world_3d().direct_space_state.intersect_shape(q, 8):
		var c: Object = hit["collider"]
		if c == null or _ours.has(c.get_instance_id()) or c == main.local_player() or (c is Node and (c.is_in_group("vehicles") or c.is_in_group("npcs"))):
			continue
		in_lane.append("%s: %s" % [label, c.name if c is Node else str(c)])


func _measure(car: Node3D, full: float) -> Dictionary:
	var marks: String = car.marks
	var lost: Array = car.lost.split(",", false)
	var dents := 0
	var short: Array = []
	for e in marks.split(",", false):
		var stage := e.get_slice(":", 1)
		if stage == "1" or stage == "2":
			dents += 1
		short.append(e.replace("windscreen", "ws").replace("headlight", "hl").replace("bumper", "bp"))
	var doors_lost := 0
	for p in lost:
		if p.begins_with("door"):
			doors_lost += 1
	var specs: Dictionary = car.figure.def.get("parts", {}) if car.figure else {}
	var bonnet := ""
	if lost.has("bonnet"):
		bonnet = "bonnet off"
	elif marks.contains("bonnet:2"):
		bonnet = "bonnet crumpled"
	elif marks.contains("bonnet:1"):
		bonnet = "bonnet dented"
	return {"harm": full - car.health, "full": full, "lost": lost, "dents": dents, "marks_short": ",".join(short) if short.size() else "-",
		"doors_lost": doors_lost, "bonnet": bonnet, "has_bonnet": specs.has("bonnet"), "smoke": car.smoke, "wrecked": car.wrecked, "fire": car.fire}


## What a copy shows of a car: the parts still on, the dents and cracks shown, the smoke, the
## fire, the wreck. On the host, the shared values too (`host`).
func _picture(car: Node3D, host: bool) -> String:
	var fig = car.figure
	var on: Array = fig.parts.keys() if fig else []
	on.sort()
	var dents: Array = []
	if fig:
		for k in fig.dented:
			dents.append("%s:%d" % [k, int(fig.dented[k])])
		for k in fig.cracked:
			dents.append(str(k) + ":c")
	dents.sort()
	return "on=%s dents=%s smoke=%d fire=%d wreck=%s marks=%s" % [",".join(on), ",".join(dents), car._smoke_shown, car._fire_shown, car._wreck_shown, car.marks if host else car._marks_shown]


# --- the guest's half: report what it shows, until the host goes ---

func _guest_half() -> void:
	var waited := 0.0
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	print("CRASHCLASSES guest: in the game after %.1f s" % waited)
	while multiplayer.has_multiplayer_peer() and multiplayer.get_peers().has(1):
		await _wait(1.0)
		if not (multiplayer.has_multiplayer_peer() and multiplayer.get_peers().has(1)):
			break       # the host left during the wait (item 205: an rpc to it then prints an ERROR)
		var seen := {}
		for body in get_tree().get_nodes_in_group("vehicles"):
			var p: Vector3 = body.global_position
			if not layout.is_empty() and p.x > layout["x0"] - 60.0 and p.x < layout["x1"] + 60.0 and absf(p.z - layout["zc"] - LANE_GAP * (ROWS - 2) * 0.5) < LANE_GAP * ROWS * 0.5 + 40.0 and body.get("figure") != null:
				seen[str(body.name)] = _picture(body, false)
		report.rpc_id(1, seen)
	print("CRASHCLASSES guest: done")
	get_tree().quit()


@rpc("any_peer", "reliable")
func report(seen: Dictionary) -> void:
	if multiplayer.is_server():
		guest_seen = seen


func _slab(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var looks := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	looks.mesh = mesh
	looks.material_override = preload("res://core/look.gd").mat("#6b6b60")
	body.add_child(looks)
	main.add_child(body)
	body.global_position = center
	_ours[body.get_instance_id()] = true
	return body


func _say(ok: bool, what: String) -> void:
	print("CRASHCLASSES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
