extends Node
## Development tool and check: what pops in while driving (item 162; walaby, 2026-12-07,
## playing: "Lots of pop in too while traveling in vehicles still").
##     -- --host --drivepopin --map=base:region [--port=N]          (headless; the standard drive: 40 m/s on every route, about three minutes)
##     --drivepopin-speeds=10,20,40   the speeds to drive (each route at each)
##     --drivepopin-only=middle       one route (middle, motorway, country, mill; commas for several)
##     --drivepopin-secs=30           seconds judged on each run (after SETTLE at speed)
##     --drivepopin-fault=snap        things and walkers made whole at once (STREAM.things_fade 0), as before Iteration 338: must FAIL
## A player is carried along a road at a steady speed, 1.2 m over it, facing the way it goes
## (as tools/popin.gd carries one; the loader and the traffic see a mover at that speed), on four
## routes that end in a place: a straight street through the middle of the city, the east-west
## motorway into it, the country road and the link into Stanehollow's cross, and the bridge road
## into the mill village. Every run starts far enough back that every speed arrives at the same end.
## Every thing that is first drawn while the player drives is noted, with how far it was from the
## eye, whether the eye could see it (within VIEW_HALF of the way ahead, nothing solid between) and
## where the haze was full (core/haze.gd's end, this frame):
##   square    a near square shown whole (core/city.gd, its last piece in), and what stood there
##             before it: the middle tile, the far view's box, or nothing;
##   middle    a square of a middle tile laid over the far view (core/middle.gd);
##   car / parked car / person / rider / thing: an entity made (traffic, a block's parked car, a walker,
##             a train's rider, a block's bin, bench, glass); "faded" when it is drawn see-through the
##             frame it comes (core/fade_in.gd, core/vehicle.gd);
##   train car a train's car made near the player (core/trains.gd).
## A pop-in is a thing drawn whole in one frame, in sight, nearer than the haze's end: a faded thing
## is not one, and a square that replaces a middle tile is counted apart (a swap of detail, not a
## thing from nothing). A train's cars and riders are printed but not judged yet (they are made whole
## within the car file's reach, 450 m; the trains' files were another slot's when this was written). Printed for each run: the pop-ins nearer than POP_NEAR and nearer than the
## haze's end, by kind, their distances, and the run's worst frame. The verdict, on every 40 m/s run:
##   no pop-in nearer than the haze's end (squares that replace a middle tile apart, as said).
## Ends with DRIVEPOPIN: PASS or FAIL.

const ROUTES := {
	# name: [[x, z], ...] along the road, the last point the place it ends in
	"middle": [[-1950.0, -550.0], [1550.0, -550.0]],
	"motorway": "east_west",
	"country": [[2000.0, 4750.0], [6350.0, 4750.0], [6950.0, 5450.0], [7200.0, 5500.0]],
	"mill": [[-9600.0, -5450.0], [-8050.0, -6450.0], [-6350.0, -6850.0], [-6150.0, -6850.0]],
}
const MOTORWAY_END_X := 300.0       # the motorway run ends here, in the city
const SETTLE := 3.0                 # seconds at speed before the run is judged
const SECS := 30.0                  # seconds judged on each run
const POP_NEAR := 150.0
const VIEW_HALF := 50.0
const UP := 1.2
const EYE := 1.6

var main: Node
var city: Node
var me: Node3D
var failed := 0
var line: PackedVector3Array = PackedVector3Array()
var _along := 0.0
var _seg := 0
var _speed := 0.0
var _moving := false
var _judging := false
var _clock := 0.0
var _notes: Array = []
var _worst := 0.0
var _long := 0
var _frames := 0
var _haze_lo := INF
var _haze_hi := 0.0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	me.set_physics_process(false)
	var args := OS.get_cmdline_user_args()
	var speeds: Array = [40.0]
	var only: Array = ROUTES.keys()
	var secs := SECS
	for a in args:
		if a.begins_with("--drivepopin-speeds="):
			speeds = Array(a.get_slice("=", 1).split(",")).map(func(s): return float(s))
		elif a.begins_with("--drivepopin-only="):
			only = Array(a.get_slice("=", 1).split(","))
		elif a.begins_with("--drivepopin-secs="):
			secs = float(a.get_slice("=", 1))
	if args.has("--drivepopin-fault=snap"):
		city.stream["things_fade"] = 0.0
	Hooks.on("entity_spawned", _spawned)
	if main.get("trains") != null:
		main.trains.child_entered_tree.connect(_train_car)
	city.log_appear = true
	print("DRIVEPOPIN view distance %.0f m, things fade in over %.2f s, haze full at %.0f m on the ground" % [city.shell_within, float(city.stream.get("things_fade", 0.0)), main.haze.env.fog_depth_end])
	var summary: Array = []
	for r in only:
		if not ROUTES.has(r):
			print("DRIVEPOPIN: FAIL (no route %s; routes: %s)" % [r, ROUTES.keys()])
			get_tree().quit()
			return
		for v in speeds:
			summary.append(await _run(str(r), float(v), secs))
	print("DRIVEPOPIN summary (route speed: pop-ins nearer than %.0f m / nearer than the haze's end / squares that replaced a middle tile nearer than the haze's end / worst frame ms):" % POP_NEAR)
	for s in summary:
		print("DRIVEPOPIN   %s" % s)
	print("DRIVEPOPIN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()


func _route(name: String) -> PackedVector3Array:
	var out := PackedVector3Array()
	var r = ROUTES[name]
	if r is String:
		for w in city.map.get("ways", []):
			if str(w.get("name", "")) == r:
				for p in w["run"]:
					if float(p[0]) <= MOTORWAY_END_X:
						out.append(Vector3(float(p[0]), 0.0, float(p[1])))
	else:
		for p in r:
			out.append(Vector3(float(p[0]), 0.0, float(p[1])))
	return out


func _run(name: String, speed: float, secs: float) -> String:
	line = _route(name)
	var total := 0.0
	for i in line.size() - 1:
		total += line[i].distance_to(line[i + 1])
	_seg = 0
	_along = 0.0
	_speed = 0.0
	_place(maxf(0.0, total - speed * (secs + SETTLE)))
	city.refresh()
	await get_tree().create_timer(6.0).timeout       # (the squares round the start built, the movers' speeds back to 0)
	_notes = []
	_worst = 0.0
	_long = 0
	_frames = 0
	_haze_lo = INF
	_haze_hi = 0.0
	_speed = speed
	_clock = 0.0
	_moving = true
	_judging = false
	while _clock < secs + SETTLE:
		await get_tree().process_frame
		if not _judging and _clock >= SETTLE:
			_judging = true
			city.appear_log.clear()
	_moving = false
	_judging = false
	var trains := _notes.filter(func(n): return n["seen"] and not n["faded"] and n["what"] in ["train car", "rider"] and n["d"] < n["haze"])
	var pops := _notes.filter(func(n): return n["seen"] and not n["faded"] and n["what"] != "square from middle" and n["what"] not in ["train car", "rider"])
	var swaps := _notes.filter(func(n): return n["seen"] and n["what"] == "square from middle")
	var near := pops.filter(func(n): return n["d"] < POP_NEAR)
	var in_haze := pops.filter(func(n): return n["d"] < n["haze"])
	var swaps_in := swaps.filter(func(n): return n["d"] < n["haze"])
	var tag := "%s %.0f m/s" % [name, speed]
	print("DRIVEPOPIN %s: %d drawn first in %.0f s (%.0f m), %d frames, worst %.1f ms, %d over 33 ms, the haze full at %.0f to %.0f m" % [tag, _notes.size(), secs, speed * secs, _frames, _worst, _long, _haze_lo, _haze_hi])
	for kind in _kinds(_notes):
		var all := _notes.filter(func(n): return n["what"] == kind)
		var seen := all.filter(func(n): return n["seen"])
		var faded := seen.filter(func(n): return n["faded"])
		var ds: Array = seen.map(func(n): return n["d"])
		ds.sort()
		print("DRIVEPOPIN %s   %s: %d, %d in sight (%d faded in), in sight at %s m" % [tag, kind, all.size(), seen.size(), faded.size(), _spread(ds)])
	var by_kind := {}
	for n in in_haze:
		by_kind[n["what"]] = int(by_kind.get(n["what"], 0)) + 1
	print("DRIVEPOPIN %s   pop-ins: %d nearer than %.0f m, %d nearer than the haze's end (%s); squares that replaced a middle tile in sight nearer than the haze's end: %d%s" % [tag, near.size(), POP_NEAR, in_haze.size(),
		", ".join(by_kind.keys().map(func(k): return "%s %d" % [k, by_kind[k]])), swaps_in.size(), (" at " + _spread(swaps_in.map(func(n): return n["d"]))) if not swaps_in.is_empty() else ""])
	if not trains.is_empty():
		print("DRIVEPOPIN %s   not judged: %d train cars and riders drawn whole in sight nearer than the haze's end, at %s m (core/trains.gd makes a train whole within its car file's reach; Iteration 338's backlog)" % [tag, trains.size(), _spread(trains.map(func(n): return n["d"]))])
	if speed >= 40.0:
		_verdict(in_haze.is_empty(), "%s: %d pop-ins in sight nearer than the haze's end%s" % [tag, in_haze.size(), (": " + " ".join(in_haze.slice(0, 12).map(func(n): return "%s %.0f/%.0f" % [n["what"], n["d"], n["haze"]]))) if not in_haze.is_empty() else ""])
	return "%s: %d / %d / %d / %.1f" % [tag, near.size(), in_haze.size(), swaps_in.size(), _worst]


func _kinds(list: Array) -> Array:
	var out: Array = []
	for n in list:
		if not out.has(n["what"]):
			out.append(n["what"])
	return out


func _spread(ds: Array) -> String:
	if ds.is_empty():
		return "-"
	ds = ds.duplicate()
	ds.sort()
	return "%.0f to %.0f (median %.0f)" % [ds[0], ds[-1], ds[ds.size() / 2]]


func _process(delta: float) -> void:
	if _judging:
		_frames += 1
		_worst = maxf(_worst, delta * 1000.0)
		if delta > 0.033:
			_long += 1
		_haze_lo = minf(_haze_lo, _haze())
		_haze_hi = maxf(_haze_hi, _haze())
		_read_city()


func _physics_process(delta: float) -> void:
	if _moving and line.size() >= 2:
		_clock += delta
		_place(_speed * delta)


func _place(step: float) -> void:
	_along += step
	while _seg < line.size() - 2 and _along > line[_seg].distance_to(line[_seg + 1]):
		_along -= line[_seg].distance_to(line[_seg + 1])
		_seg += 1
	var a: Vector3 = line[_seg]
	var b: Vector3 = line[_seg + 1]
	var t := clampf(_along / maxf(0.01, a.distance_to(b)), 0.0, 1.0)
	var dir := (b - a) * Vector3(1, 0, 1)
	me.global_position = main.ground(a.lerp(b, t)) + Vector3.UP * UP
	me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO


func _eye() -> Vector3:
	return me.global_position + Vector3.UP * EYE


func _haze() -> float:
	return float(main.haze.env.fog_depth_end)


## The squares shown and the middle tiles laid since the last frame (core/city.gd's appear_log).
func _read_city() -> void:
	var eye := _eye()
	for e: Array in city.appear_log:
		var k: Vector2i = e[1]
		var half: float = city.cell_size * 0.5
		var c := Vector3(k.x * city.cell_size, 0.0, k.y * city.cell_size)
		var near := Vector3(clampf(eye.x, c.x - half, c.x + half), 0.0, clampf(eye.z, c.z - half, c.z + half))
		var d := Vector2(near.x - eye.x, near.z - eye.z).length()
		var seen := false
		for p: Vector3 in [near, c, c + Vector3(half, 0, half), c + Vector3(-half, 0, half), c + Vector3(half, 0, -half), c + Vector3(-half, 0, -half)]:
			if _in_cone(p) and _clear(main.ground(p) + Vector3.UP * 8.0, null):
				seen = true
				break
		var what := "middle"
		if str(e[0]) == "square":
			what = "square from middle" if e[2] else ("square from far box" if e[3] else "square from nothing")
		_notes.append({"what": what, "d": d, "seen": seen, "faded": false, "haze": _haze(), "t": _clock})
	city.appear_log.clear()


func _spawned(info: Dictionary) -> void:
	if not _judging:
		return
	var node = info.get("entity")
	if not (node is Node3D) or not is_instance_valid(node):
		return
	_note_entity.call_deferred(node, info.get("def", {}))


## A train's car made near the player (core/trains.gd makes each one within its car file's reach;
## a car is not an entity, so it is watched here).
func _train_car(node: Node) -> void:
	if _judging and node is Node3D and str(node.name).begins_with("Train_"):
		_note_train.call_deferred(node)


func _note_train(node: Node3D) -> void:
	if not is_instance_valid(node) or not _judging:
		return
	var d := Vector2(node.global_position.x - me.global_position.x, node.global_position.z - me.global_position.z).length()
	var p := node.global_position + Vector3.UP * 2.0
	var seen := _in_cone(p) and _clear(p, node)
	_notes.append({"what": "train car", "d": d, "seen": seen, "faded": _see_through(node) > 0.5, "haze": _haze(), "t": _clock})


func _note_entity(node: Node3D, def: Dictionary) -> void:
	if not is_instance_valid(node) or not _judging:
		return
	var data: Dictionary = node.get_meta("data", {})
	var kind := str(def.get("kind", "prop"))
	var what := "thing"
	if kind == "npc":
		what = "rider" if data.has("aboard") else "person"
	elif kind == "vehicle":
		what = "car" if data.get("transient", false) else "parked car"
	var d := Vector2(node.global_position.x - me.global_position.x, node.global_position.z - me.global_position.z).length()
	var p := node.global_position + Vector3.UP * 0.8
	var faded := _see_through(node) > 0.5
	var seen := d > 0.5 and _in_cone(p) and _clear(p, node)
	_notes.append({"what": what, "d": d, "seen": seen, "faded": faded, "haze": _haze(), "t": _clock})


## How see-through a thing is drawn just after it is made (the frame it came): a car's own `fade`,
## else the least transparency of its drawn pieces (0 when it has none: a thing with nothing drawn
## yet is counted as whole, so a fade that missed its pieces shows as a pop-in, not as faded).
func _see_through(node: Node3D) -> float:
	if node.get("fade") != null:
		return float(node.get("fade"))
	var least := INF
	for g: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
		least = minf(least, g.transparency)
	return 0.0 if least == INF else least


func _in_cone(p: Vector3) -> bool:
	var to := p - _eye()
	var facing: Vector3 = -me.global_basis.z
	return absf(rad_to_deg(Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z)))) <= VIEW_HALF


## Nothing solid of the world's between the eye and `p` (the thing itself left out).
func _clear(p: Vector3, thing) -> bool:
	var eye := _eye()
	var q := PhysicsRayQueryParameters3D.create(eye, p)
	var ex: Array[RID] = [me.get_rid()]
	if thing is CollisionObject3D:
		ex.append((thing as CollisionObject3D).get_rid())
	q.exclude = ex
	var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)


func _verdict(ok: bool, what: String) -> void:
	print("DRIVEPOPIN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
