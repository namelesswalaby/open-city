extends Node
## Check (item 229): what a car costs a frame, the runabout against the sedan.
##     -- --host --runabout-frames --port=N         (no window; under a minute)
## A playtester, 2026-12-07: "why is it so laggy ... just being around it, not even just driving it",
## and a car stood on its nose on the motorway. The host puts its player beside the road nearest it
## and, for each kind (none, base:sedan, example:runabout), spawns eight in two lanes along the road,
## lets them settle and measures 6 s still, then 6 s with the game at their wheels (full throttle,
## then a hard stop), then spawns them as the vehicle menu does aimed at the walls beside the road
## (core/main.gd request_spawn, 1 m above the point hit) and measures 6 s more. Each phase: the
## median physics step (engine and scripts, by tools/frame_marks.gd; the engine's own monitor is
## only brought up to date once a second), the frame, the contacts the cars report, the least upright
## any of them is (its up axis). One RUNFRAME line per kind and phase, RUNSTEP for a physics step's
## scripts over 30 ms (which of main's children took it), RUNSPOT for each wall spawn.
## PASS when the runabout's median step is within 1.2 ms (or 15 %) of the sedans' in every phase, and
## none of them leans past up.y 0.7 (a car spawned at a wall stood on its nose: core/vehicle.gd
## clear_spot). Ends with RUNFRAMES: PASS or FAIL.
## Faults: --spawn-unclear (the host spawns where asked, as before item 229: the wall phase tips cars
## onto their noses) and --runabout-frames-fault=cost (each runabout spends 0.5 ms of every physics
## step in a busy wait) must each FAIL. --runabout-frames-kind=ID measures that kind in the runabout's
## place; --runabout-frames-first measures it before the sedans; --runabout-frames-none spawns
## nothing (the time's own cost); --runabout-frames-detail prints each car (RUNCAR).

const Vehicle := preload("res://core/vehicle.gd")
const FrameMarks := preload("res://tools/frame_marks.gd")
const SETTLE := 1.5
const BOUND_MS := 1.2                # how much dearer than the sedans' a step may be (or 15 %): one phase to the next differs by up to 1.1 ms on a busy machine with nothing changed
const MEASURE := 6.0
const COUNT := 8                    # cars of each kind at once: one car's cost is lost in a busy machine's noise

var main: Node
var _frame_worst := 0.0            # the longest frame (ms) since the sample began, read in _process
var _draws := 0
var fwd := Vector3.FORWARD            # along the road the cars stand on, and drive
var start := Vector3.ZERO
var _prims := 0


var marks: Node
## A mark after each of main's children: the physics time between two marks is the subtree's between
## them (nodes of one priority step in tree order; tools/heli_frames.gd does the same).
class StepMark extends Node:
	var at := 0
	var of := ""
	func _physics_process(_d: float) -> void:
		at = Time.get_ticks_usec()
var _steps: Array = []
## The fault (--runabout-frames-fault=cost): each car measured against the sedans spends 0.5 ms of every
## physics step in a busy wait, 4 ms for the eight. The cost verdict must FAIL with it.
class Dear extends Node:
	func _physics_process(_d: float) -> void:
		var until := Time.get_ticks_usec() + 500
		while Time.get_ticks_usec() < until:
			pass


func _put_marks() -> void:
	var first := StepMark.new()
	first.of = "(start)"
	main.add_child(first)
	main.move_child(first, 0)
	_steps = [first]
	for c in main.get_children():
		if c is StepMark:
			continue
		var mk := StepMark.new()
		mk.of = str(c.name)
		main.add_child(mk)
		main.move_child(mk, c.get_index() + 1)
		_steps.append(mk)


func _physics_process(_d: float) -> void:
	if _steps.size() < 2:
		return
	var total: int = _steps[-1].at - _steps[0].at
	if total > 30000:
		var parts: Array = []
		for i in range(1, _steps.size()):
			var us: int = _steps[i].at - _steps[i - 1].at
			if us > 2000:
				parts.append("%s %.1f" % [_steps[i].of, us / 1000.0])
		print("RUNSTEP: %s physics scripts %.1f ms: %s" % [_phase, total / 1000.0, ", ".join(parts)])
var _phase := ""
var _costs: Array = []               # each frame's physics (engine and scripts, ms) while sampling
var _sampling := false
var _last_told := -1


func _ready() -> void:
	marks = FrameMarks.new()
	add_child(marks)


func _process(delta: float) -> void:
	if marks and not marks.frames.is_empty() and Engine.get_process_frames() != _last_told:
		_last_told = Engine.get_process_frames()
		var f: Dictionary = marks.frames[-1]
		if _sampling and int(f.get("steps", 0)) > 0:      # (a frame with no physics step says nothing of it)
			_costs.append((float(f.get("physics_engine", 0.0)) + float(f.get("physics_scripts", 0.0))) / int(f["steps"]))
		if float(f.get("total", 0.0)) > 40.0:
			print("RUNSPIKE: %s %s" % [_phase, marks.told(f)])
	_frame_worst = maxf(_frame_worst, delta * 1000.0)
	_draws = maxi(_draws, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	_prims = maxi(_prims, int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	var kind := "example:runabout"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--runabout-frames-kind="):
			kind = a.get_slice("=", 1)
	var p: Node3D = main.local_player()
	_put_marks()
	process_physics_priority = 1000      # (after every mark)
	if DisplayServer.get_name() != "headless":      # a frame's time is the game's work, never a wait for the screen
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Engine.max_fps = 0
	# On the road nearest the player, in two lanes along it: never on a roof or in a yard.
	var road: Dictionary = main.city.on_road(p.global_position)
	var a: Vector3 = main.city.corner_pos(road["ends"][0])
	var b: Vector3 = main.city.corner_pos(road["ends"][1])
	fwd = Vector3(b.x - a.x, 0.0, b.z - a.z).normalized()
	start = road["point"]
	p.global_position = main.ground(start - fwd * 10.0 + fwd.cross(Vector3.UP) * 6.0) + Vector3.UP * 0.2
	await _wait(4.0)                    # (the city round the player built)
	var results := {}
	var order := ["", "base:sedan", kind]
	if OS.get_cmdline_user_args().has("--runabout-frames-none"):        # nothing spawned at all: the time's own cost
		order = ["", "", ""]
	if OS.get_cmdline_user_args().has("--runabout-frames-first"):      # the runabout before the sedan (is a cost the car's, or the time's?)
		order = ["", kind, "base:sedan"]
	for k in order:
		results[k] = await _measure(k, p)
	if order[2] == "":
		get_tree().quit(0)
		return
	var base: Dictionary = results[""]
	var sedan: Dictionary = results["base:sedan"]
	var run_: Dictionary = results[kind]
	var bad: Array = []
	for phase in ["still", "driven", "wall"]:
		# (against the sedan's own phase, not the empty one: the first, just after arriving, has the city building)
		var s := float(sedan[phase]["phys"])
		var r := float(run_[phase]["phys"])
		if r > s + maxf(BOUND_MS, s * 0.15):
			bad.append("%s %s: a physics step %.2f ms with %d of them, %.2f with %d sedans" % [kind, phase, r, COUNT, s, COUNT])
		if float(run_[phase]["up"]) < 0.7:
			bad.append("%s %s tipped (up.y %.2f)" % [kind, phase, float(run_[phase]["up"])])
	if bad.is_empty():
		print("RUNFRAMES: PASS (the runabout costs about what the sedan does, and stays upright)")
	else:
		print("RUNFRAMES: FAIL (%s)" % "; ".join(bad))
	get_tree().quit(0 if bad.is_empty() else 1)


func _measure(kind: String, p: Node3D) -> Dictionary:
	var cars: Array = []
	var out := {}
	if kind != "":
		var side := fwd.cross(Vector3.UP)
		for i in COUNT:
			var at: Vector3 = main.ground(start + fwd * (7.0 * (i / 2)) + side * (3.5 * (i % 2) - 1.75)) + Vector3.UP * 0.6
			var xf := Transform3D(Basis.looking_at(-fwd, Vector3.UP), at)      # (a car's front is +Z)
			var car = main._server_spawn({"id": kind, "xform": xf}, multiplayer.get_unique_id())
			if car is RigidBody3D:
				car.contact_monitor = true
				car.max_contacts_reported = 32
				cars.append(car)
				if kind != "base:sedan" and OS.get_cmdline_user_args().has("--runabout-frames-fault=cost"):
					car.add_child(Dear.new())
	await _wait(SETTLE)
	out["still"] = await _sample(cars, kind, "still")
	out["driven"] = await _sample(cars, kind, "driven", true)
	for car in cars:
		car.queue_free()
	await _wait(0.5)
	out["wall"] = await _wall(kind, p)
	return out


## As the vehicle menu spawns one aimed at a wall (core/player.gd spawn_transform: 1 m above
## the point the aim hits): the car starts half inside it.
func _wall(kind: String, p: Node3D) -> Dictionary:
	var cars: Array = []
	if kind != "":
		var space := p.get_world_3d().direct_space_state
		for dir in [fwd.cross(Vector3.UP), -fwd.cross(Vector3.UP)]:
			for along in [0.0, 12.0, 24.0, 36.0]:
				var from: Vector3 = start + fwd * along + Vector3.UP * 1.2
				var q := PhysicsRayQueryParameters3D.create(from, from + dir * 40.0)
				var hit := space.intersect_ray(q)
				if hit.is_empty() or not hit["collider"] is StaticBody3D:
					continue
				# The player stands where the aim came from, facing the wall, and asks as the menu does.
				p.global_position = main.ground(Vector3(from.x, 0.0, from.z)) + Vector3.UP * 0.1
				var xf := Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.z)), hit["position"] + Vector3.UP * 1.0)
				var to: Transform3D = Vehicle.clear_spot(space, Mods.defs[kind], xf, p.global_position)
				print("RUNSPOT: %s wall %s at %s: %s" % [kind, hit["collider"].name, xf.origin, "kept (none clear)" if to == xf else "moved %.1f m, to %s" % [(to.origin - xf.origin).length(), to.origin]])
				main.request_spawn(kind, xf)
				var mine: Array = main.spawned_by.get(multiplayer.get_unique_id(), [])
				var car = mine[-1] if not mine.is_empty() else null
				if car is RigidBody3D and not cars.has(car):
					car.contact_monitor = true
					car.max_contacts_reported = 32
					cars.append(car)
		print("RUNWALL: %s %d spawned against walls" % [kind, cars.size()])
	await _wait(SETTLE)
	var r := await _sample(cars, kind, "wall")
	for car in cars:
		car.queue_free()
	await _wait(0.5)
	return r


func _sample(cars: Array, kind: String, phase: String, drive := false) -> Dictionary:
	var phys := 0.0
	var proc := 0.0
	var frames := 0
	var worst := 0.0
	var contacts := 0
	var up := 1.0
	var top := 0.0
	var t := 0.0
	_frame_worst = 0.0
	_draws = 0
	_prims = 0
	_phase = "%s %s" % [kind, phase]
	_costs.clear()
	_sampling = true
	var f0 := Engine.get_process_frames()
	var u0 := Time.get_ticks_usec()
	while t < MEASURE:
		for car in cars:
			if drive and is_instance_valid(car):      # the game at the wheel: full throttle, then a hard stop
				car.autopilot = true
				car.in_throttle = 1.0 if t < MEASURE * 0.6 else 0.0
				car.in_brake = 0.0 if t < MEASURE * 0.6 else 1.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var ph := Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		phys += ph
		proc += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		worst = maxf(worst, ph)
		frames += 1
		for car in cars:
			if is_instance_valid(car):
				contacts = maxi(contacts, car.get_contact_count())
				up = minf(up, car.global_basis.y.y)
				top = maxf(top, car.linear_velocity.length())
	for car in cars:
		if is_instance_valid(car) and OS.get_cmdline_user_args().has("--runabout-frames-detail"):
			var hit: Array = []
			for b in car.get_colliding_bodies():
				hit.append(str(b.name))
			print("RUNCAR: %s %s y %.2f up %.2f fwd.y %.2f speed %.1f contacts %d sleeping %s touching %s" % [car.name, phase, car.global_position.y, car.global_basis.y.y, car.global_basis.z.y, car.linear_velocity.length(), car.get_contact_count(), car.sleeping, hit])
	var frame_ms := (Time.get_ticks_usec() - u0) / 1000.0 / maxi(Engine.get_process_frames() - f0, 1)
	for car in cars:
		if is_instance_valid(car):
			car.in_throttle = 0.0
			car.in_brake = 0.0
			car.autopilot = false
	_sampling = false
	_costs.sort()
	var median: float = _costs[_costs.size() / 2] if not _costs.is_empty() else 0.0
	var r := {"phys": median, "mean_phys": phys / maxi(frames, 1), "proc": proc / maxi(frames, 1), "worst": worst, "contacts": contacts, "up": up, "frame": frame_ms, "frame_worst": _frame_worst}
	print("RUNFRAME: %s %s frame %.2f ms (worst %.2f), physics a step %.2f ms (median, by the frame marks; the engine's monitor %.2f, worst %.2f), process %.2f ms, draws %d, primitives %d, contacts up to %d, up.y least %.2f, top speed %.1f m/s" % [kind if kind != "" else "(none)", phase, frame_ms, _frame_worst, median, r["mean_phys"], worst, r["proc"], _draws, _prims, contacts, up, top])
	return r


func _wait(secs: float) -> void:
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < end:
		await get_tree().physics_frame
