extends Node
## Check (item 270): the steady cost of standing in the middle of the city, lights and physics.
##     -- --host --greencost --map=base:region --time=22 --port=N      (no window; about two minutes)
## walaby, 2026-12-08: 8 to 19 fps on foot at the Circle's Green and on the bus, 9 fps over the
## centre in the helicopter; his lag file had 2025 lights where 1612 were usual and physics at
## 24 ms a step with no body awake. The host puts its player at each place (PLACES: the Green, the
## bus route, and the Green again seen from 60 m up, a helicopter's view: the lit set is the same,
## the camera sees more of it), waits until nothing waits to be built, and for SECS seconds counts:
##   GREENLIGHTS  the lights in the tree: all, switched on, on and within 60 m, on and in the camera's
##                view, casting shadows; each kind (street lamps, room lamps, the rest by their parent)
##   GREENPHYS    a physics step's time (the engine's monitor, and tools/frame_marks.gd's engine and
##                scripts parts), the bodies Jolt holds awake, its pairs and islands; the static
##                bodies and shapes in the tree; the scripts that run every physics step, by script
##   GREENSTEP    the main children whose scripts took the most of a step; GREENENT the entities' (each
##                person by name), and GREENWHO what a person over 1 ms a step is doing
##   GREENROAD    G0, before the places: city.on_road by its grid (item 270) gives the answer of a look at
##                every stretch at the places and 2000 more over the map, and what a call of each costs
## PASS when, at every place, the lights switched on are at most LIGHTS_ON and the median physics
## step at most PHYS_MS, and G0 found no place that differs. Ends GREENCOST: PASS or FAIL.
## Item 270 found: 145 to 187 lights on of 2200 to 2450 in the tree (the lag file's "lights" counts the
## street lamps switched off too), none casting shadows; and the step at 8 to 61 ms (23 or so most runs), nearly all of it
## two or three swaying walkers (core/npc.gd _sway) asking city.on_road, which looked at all 6660
## stretches of base:region, 3.7 ms a call, twice a step each.
## Faults, each must FAIL: --green-cost-break (city.green_cost_fault: on_road looks at every stretch
## again, as before item 270) and --green-cost-break=lights (every street lamp loaded switched on).

const FrameMarks := preload("res://tools/frame_marks.gd")
const SECS := 6.0
const LIGHTS_ON := 400            # lights switched on at a place (item 270 found 145 to 187; every lamp loaded on is 2000 and more)
const PHYS_MS := 12.0             # the median physics step, engine and scripts (ms): 8.3 to 8.9 on the Mac after item 270, 8 to 61 before (23 or so most runs)
const NEAR := 60.0
## [name, where (x, z), height of the camera above the ground]
const PLACES := [
	["green", Vector2(-200.0, -600.0), 0.0],
	["bus", Vector2(-250.0, -150.0), 0.0],
	["green_air", Vector2(-200.0, -600.0), 60.0],
]

var main: Node
var marks: Node
var failed: Array = []
var _sampling := false
var _steps: Array = []            # frame_marks' physics per step while sampling (ms)


## A mark after each of main's children: a physics step's script time between two marks is the
## subtree's between them (as tools/runabout_frames.gd).
class StepMark extends Node:
	var at := 0
	var of := ""
	func _physics_process(_d: float) -> void:
		at = Time.get_ticks_usec()
var _marks: Array = []
var _parts: Dictionary = {}       # main child -> microseconds summed while sampling
var _part_steps := 0
var _emarks: Array = []           # marks between the Entities' children, re-put at each place
var _eparts: Dictionary = {}      # an entity's script (or name) -> microseconds summed while sampling


func _put_entity_marks() -> void:
	for mk in _emarks:
		if is_instance_valid(mk):
			mk.queue_free()
	_emarks.clear()
	var ents: Node = main.get_node_or_null("Entities")
	if ents == null:
		return
	var first := StepMark.new()
	first.of = "(start)"
	ents.add_child(first)
	ents.move_child(first, 0)
	_emarks.append(first)
	for c in ents.get_children():
		if c is StepMark:
			continue
		var mk := StepMark.new()
		var sc: Script = c.get_script()
		mk.of = (sc.resource_path.get_file() if sc else c.get_class()) + (":" + str(c.name) if sc and sc.resource_path.ends_with("npc.gd") else "")
		ents.add_child(mk)
		ents.move_child(mk, c.get_index() + 1)
		_emarks.append(mk)


func _ready() -> void:
	marks = FrameMarks.new()
	add_child(marks)
	process_physics_priority = 1000      # (after every mark)


func _put_marks() -> void:
	var first := StepMark.new()
	first.of = "(start)"
	main.add_child(first)
	main.move_child(first, 0)
	_marks = [first]
	for c in main.get_children():
		if c is StepMark:
			continue
		var mk := StepMark.new()
		mk.of = str(c.name)
		main.add_child(mk)
		main.move_child(mk, c.get_index() + 1)
		_marks.append(mk)


func _physics_process(_d: float) -> void:
	if not _sampling or _marks.size() < 2:
		return
	_part_steps += 1
	for i in range(1, _marks.size()):
		var of: String = _marks[i].of
		_parts[of] = _parts.get(of, 0) + (_marks[i].at - _marks[i - 1].at)
	for i in range(1, _emarks.size()):
		if is_instance_valid(_emarks[i]) and is_instance_valid(_emarks[i - 1]) and _emarks[i - 1].at > 0 and _emarks[i].at >= _emarks[i - 1].at:
			_eparts[_emarks[i].of] = _eparts.get(_emarks[i].of, 0) + (_emarks[i].at - _emarks[i - 1].at)


func _process(_d: float) -> void:
	if _sampling and marks and not marks.frames.is_empty():
		var f: Dictionary = marks.frames[-1]
		if int(f.get("steps", 0)) > 0:
			_steps.append((float(f.get("physics_engine", 0.0)) + float(f.get("physics_scripts", 0.0))) / int(f["steps"]))


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var p: Node3D = main.local_player()
	_put_marks()
	var breaking: bool = city.green_cost_fault
	print("GREENCOST: map %s, lamps lit %s, break %s" % [main.map_id, city.lamps_lit, breaking])
	_same_roads(city)
	for place in PLACES:
		var at: Vector2 = place[1]
		p.global_position = main.ground(Vector3(at.x, 0.0, at.y)) + Vector3.UP * 0.3
		if "velocity" in p:
			p.velocity = Vector3.ZERO
		await _wait(2.0)
		var t0 := Time.get_ticks_msec()
		while _waiting(city) > 0 and Time.get_ticks_msec() - t0 < 60000:
			p.global_position.x = at.x
			p.global_position.z = at.y
			await get_tree().process_frame
		await _wait(2.0)
		var cam: Camera3D = get_viewport().get_camera_3d()
		var own: Camera3D = null
		if float(place[2]) > 0.0:
			own = Camera3D.new()
			own.far = cam.far if cam else 2500.0
			main.add_child(own)
			own.global_position = p.global_position + Vector3(0, float(place[2]), 40.0)
			own.look_at(p.global_position + Vector3(0, 0, -80.0))
			own.make_current()
			cam = own
		_steps.clear()
		_parts.clear()
		_eparts.clear()
		_put_entity_marks()
		await get_tree().physics_frame
		await get_tree().physics_frame
		_part_steps = 0
		_sampling = true
		var mon: Array = []
		var t1 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t1 < SECS * 1000.0:
			await get_tree().process_frame
			mon.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		_sampling = false
		if "--green-cost-break=lights" in OS.get_cmdline_user_args():      # (the lights' fault: every street lamp loaded switched on)
			for l in get_tree().get_nodes_in_group("street_lights"):
				l.visible = true
		var lit := _lights(str(place[0]), p.global_position, cam)
		var step := _median(_steps)
		_physics(str(place[0]), step, _median(mon))
		if own:
			own.queue_free()
			if p.get("cam"):
				p.cam.make_current()
		if lit > LIGHTS_ON:
			failed.append("%s: %d lights on (at most %d)" % [place[0], lit, LIGHTS_ON])
		if step > PHYS_MS:
			failed.append("%s: physics step %.1f ms (at most %.1f)" % [place[0], step, PHYS_MS])
	if failed.is_empty():
		print("GREENCOST: PASS (at most %d lights on and a %.1f ms physics step at every place)" % [LIGHTS_ON, PHYS_MS])
	else:
		print("GREENCOST: FAIL (%s)" % "; ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)


## G0: the grid's on_road gives the look at every stretch's answer, at the places and 2000 more
## spread over the map (the same stretch, how far along, how far off), and what each costs.
func _same_roads(city: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 270
	var spots: Array = []
	for place in PLACES:
		spots.append(Vector3(place[1].x, 0.0, place[1].y))
	city.on_road(Vector3.ZERO)          # (makes the grid: its corners are the roads' own, and a little past them is tried too)
	var lo: Vector2 = Vector2(city._road_grid_lo) * city.ROAD_BUCKET - Vector2(300, 300)
	var hi: Vector2 = Vector2(city._road_grid_hi + Vector2i.ONE) * city.ROAD_BUCKET + Vector2(300, 300)
	for i in 2000:
		spots.append(Vector3(rng.randf_range(lo.x, hi.x), 0.0, rng.randf_range(lo.y, hi.y)))
	var wrong := 0
	var grid_us := 0
	var every_us := 0
	for at: Vector3 in spots:
		var u0 := Time.get_ticks_usec()
		var a: Dictionary = city.on_road(at)
		var u1 := Time.get_ticks_usec()
		var b: Dictionary = city._on_road_every(at)
		every_us += Time.get_ticks_usec() - u1
		grid_us += u1 - u0
		if a.is_empty() != b.is_empty() or (not a.is_empty() and (a["ends"] != b["ends"] or absf(float(a["t"]) - float(b["t"])) > 1e-6 or absf(float(a["off"]) - float(b["off"])) > 1e-4)):
			wrong += 1
			if wrong <= 3:
				print("GREENROAD: differs at %s: grid %s, every stretch %s" % [str(at), str(a), str(b)])
	print("GREENROAD: on_road at %d places over %d stretches: %d differ; %.3f ms a call by the grid, %.3f ms by every stretch%s" % [spots.size(), city.road_segments().size(), wrong,
		grid_us / 1000.0 / spots.size(), every_us / 1000.0 / spots.size(), " (the fault: both look at every stretch)" if city.green_cost_fault else ""])
	if wrong > 0:
		failed.append("G0: on_road by the grid differs from every stretch's at %d places" % wrong)


func _waiting(city: Node) -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _median(a: Array) -> float:
	if a.is_empty():
		return 0.0
	var s := a.duplicate()
	s.sort()
	return float(s[s.size() / 2])


## Counts every light in the tree; returns how many are switched on.
func _lights(place: String, me: Vector3, cam: Camera3D) -> int:
	var all := 0
	var on := 0
	var near := 0
	var seen := 0
	var shadows := 0
	var kinds: Dictionary = {}       # kind -> [all, on]
	for l: Light3D in get_tree().root.find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D:
			continue
		all += 1
		var kind := "street" if l.is_in_group("street_lights") else ("room" if l.is_in_group("room_lights") else "other:" + str(l.get_parent().name).left(18))
		if not kinds.has(kind):
			kinds[kind] = [0, 0]
		kinds[kind][0] += 1
		if not l.is_visible_in_tree():
			continue
		on += 1
		kinds[kind][1] += 1
		if l.shadow_enabled:
			shadows += 1
		if l.global_position.distance_to(me) <= NEAR:
			near += 1
		if cam and cam.is_position_in_frustum(l.global_position):
			seen += 1
	var parts: Array = []
	for k in kinds:
		parts.append("%s %d/%d" % [k, kinds[k][1], kinds[k][0]])
	print("GREENLIGHTS: %s all %d, on %d, on within %.0f m %d, on in view %d, shadows %d; on/all by kind: %s" % [place, all, on, NEAR, near, seen, shadows, ", ".join(parts)])
	return on


func _physics(place: String, step: float, monitor: float) -> void:
	var statics := 0
	var shapes := 0
	var areas := 0
	var stepping: Dictionary = {}     # script -> nodes with a physics process on
	for n in get_tree().root.find_children("*", "", true, false):
		if n is StaticBody3D:
			statics += 1
		elif n is CollisionShape3D:
			shapes += 1
		elif n is Area3D:
			areas += 1
		if n.is_physics_processing():
			var s: Script = n.get_script()
			var key := s.resource_path.get_file() if s else n.get_class()
			stepping[key] = stepping.get(key, 0) + 1
	var keys := stepping.keys()
	keys.sort_custom(func(a, b): return stepping[a] > stepping[b])
	var top: Array = []
	for k in keys.slice(0, 10):
		top.append("%s %d" % [k, stepping[k]])
	print("GREENPHYS: %s step %.2f ms (monitor %.2f), awake %d, pairs %d, islands %d; static bodies %d, shapes %d, areas %d; stepping: %s" % [place, step, monitor,
		PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_ACTIVE_OBJECTS), PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_COLLISION_PAIRS),
		PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_ISLAND_COUNT), statics, shapes, areas, ", ".join(top)])
	var names := _parts.keys()
	names.sort_custom(func(a, b): return _parts[a] > _parts[b])
	var dear: Array = []
	for n in names.slice(0, 6):
		dear.append("%s %.2f" % [n, _parts[n] / 1000.0 / maxi(1, _part_steps)])
	print("GREENSTEP: %s ms a step by main's children: %s" % [place, ", ".join(dear)])
	var en := _eparts.keys()
	en.sort_custom(func(a, b): return _eparts[a] > _eparts[b])
	var edear: Array = []
	for n in en.slice(0, 8):
		edear.append("%s %.2f" % [n, _eparts[n] / 1000.0 / maxi(1, _part_steps)])
	print("GREENENT: %s ms a step by the entities' kinds: %s" % [place, ", ".join(edear)])
	for n in en:
		if _eparts[n] / 1000.0 / maxi(1, _part_steps) > 1.0 and str(n).begins_with("npc.gd:"):
			var who: Node = main.entities.get_node_or_null(str(n).get_slice(":", 1))
			if who:
				var st: Array = []
				for prop in ["seat", "sitting", "aboard", "scared", "angry", "knocked", "watching", "freeze", "dead", "limp", "path_i", "_aside_left", "_stuck", "_back_to", "_routed", "sleeping"]:
					st.append("%s=%s" % [prop, str(who.get(prop))])
				print("GREENWHO: %s %s at %s path %d: %s" % [place, who.name, str(who.global_position.snapped(Vector3.ONE * 0.1)), (who.get("path") as Array).size(), " ".join(st)])
	if not marks.frames.is_empty():
		print("GREENFRAME: %s %s" % [place, marks.told(marks.frames[-1])])
