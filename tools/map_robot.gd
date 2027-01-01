extends Node
## Check: a robot player goes over the whole map and writes down where a player would fall through, get
## stuck, hit something in the road or see the game freeze. tools/map_robot.py starts it, goes on after a crash, and
## puts the shares' findings together; tools/roam.gd plays at random round one spot, this goes everywhere in order.
##     godot --headless --fixed-fps 60 --path . tools/map_robot.tscn -- --solo --map=base:region --no-capture \
##         --robot=scan|walk|drive --robot-part=1/3 --robot-out=<file.jsonl>
##   scan   every square built by the loader's own steps: a ray down every metre (--robot-grid) to see that
##          something holds a player up, and along every road and bridge a ray and a car-sized box in each lane
##   walk   the player walks each built square with the move keys: to six places, by turns straight at them
##          and by the walkers' route, turning and jumping when held up
##   drive  a sedan driven by the player along every road, lane by lane, backing off what it hits
##   check  --robot-list=<file.jsonl>: each hole of a scan walked over from four sides, and a car driven down each
##          blocked lane or gap in the road from 50 m before it
##     --robot-only=NAME,NAME   these units only (a unit: "sq_12_-4", "road_37")
##     --robot-box=x0,z0,x1,z1  only the units inside this box, metres
##     --robot-reverse          drive the roads the other way (one-way roads left out)
##     --robot-car=ID           another vehicle than the sedan to drive (base:bus)
##   With --join=ADDRESS in place of --solo the robot is a guest of a plain host, which makes and moves its cars
##   ("put_back": the car stood more than 3 m from where it was a step before). Rules are the host's (--rule=).
##     --robot-traffic          with the town's own traffic and people (else none)
##     --robot-break=hole|wall|freeze (commas)   made faults, which the run must find: a 5 m hole in the ground, a
##                              wall (a pen round the walker, a block across the road), a 600 ms stop
## Each finding is one line of JSON: kind, unit, x, y, z, and what is known. "done" closes a unit; units that
## are done in the file already are left out, so a run that stopped goes on where it was.
## With --fixed-fps the game runs faster than the clock: whatever is found that way is a place to look, and
## is run again at the clock's own speed before it is believed.

const SelfDrive := preload("res://core/self_drive.gd")
const Layer := 0xFFFFFFFF
const SLOW_MS := 150.0
const STUCK_FOR := 12.0
const STUCK_ROOM := 1.5

var main: Node
var city: Node
var me: Node3D
var mode := "scan"
var part := 1
var parts := 1
var out_path := ""
var only: PackedStringArray = []
var box: Array = []
var breaks: PackedStringArray = []
var reverse := false
var car_id := "base:sedan"
var grid := 1.0
var done := {}
var unit := ""
var found := 0
var out: FileAccess
var t := 0.0                       # the game's seconds
var _last_us := 0
var _mute_until := 0.0             # slow frames before this are the tool's own (it put the player somewhere)
var _slow_at := -10.0
var _slow_ms := 0.0
var _broke := {}
var _busy := false
var _units := 0


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		var v := a.get_slice("=", 1)
		if a.begins_with("--robot="):
			mode = v
		elif a.begins_with("--robot-part="):
			part = int(v.get_slice("/", 0))
			parts = maxi(1, int(v.get_slice("/", 1)))
		elif a.begins_with("--robot-out="):
			out_path = v
		elif a.begins_with("--robot-only="):
			only = v.split(",", false)
		elif a.begins_with("--robot-box="):
			box = Array(v.split(",")).map(func(s): return float(s))
		elif a.begins_with("--robot-break="):
			breaks = v.split(",", false)
		elif a.begins_with("--robot-grid="):
			grid = float(v)
		elif a.begins_with("--robot-car="):
			car_id = v
		elif a == "--robot-reverse":
			reverse = true
	_open()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	me.make_view()
	var life := "--robot-traffic" in OS.get_cmdline_user_args()
	for r in ["base:police"] + ([] if life else ["base:pedestrians", "base:traffic"]):
		if multiplayer.is_server():
			Rules.set_value(r, 0)
	if multiplayer.is_server():
		Rules.set_value("base:fall_harm", false)
	await _wait(2.0)
	print("ROBOT %s part %d/%d version %s, %d units done before" % [mode, part, parts, ProjectSettings.get_setting("application/config/version"), done.size()])
	_busy = true
	match mode:
		"scan":
			await _scan_all()
		"walk":
			await _walk_all()
		"drive":
			await _drive_all()
		"check":
			await _check_all()
	_busy = false
	_line({"kind": "end", "mode": mode, "part": part, "parts": parts})
	print("ROBOT END %s part %d/%d: %d findings" % [mode, part, parts, found])
	get_tree().quit()


func _open() -> void:
	if out_path == "":
		return
	if FileAccess.file_exists(out_path):
		for l in FileAccess.get_file_as_string(out_path).split("\n", false):
			var d = JSON.parse_string(l)
			if d is Dictionary and d.get("kind") in ["done", "gave_up"]:
				done[str(d["unit"])] = true
		out = FileAccess.open(out_path, FileAccess.READ_WRITE)
		out.seek_end()
	else:
		out = FileAccess.open(out_path, FileAccess.WRITE)


func _line(d: Dictionary) -> void:
	if out != null:
		out.store_line(JSON.stringify(d))
		out.flush()


func _find(kind: String, at: Vector3, more := {}) -> void:
	found += 1
	var d := {"kind": kind, "unit": unit, "x": snappedf(at.x, 0.1), "y": snappedf(at.y, 0.1), "z": snappedf(at.z, 0.1), "t": snappedf(t, 0.1)}
	d.merge(more)
	_line(d)
	print("ROBOT FOUND %s" % JSON.stringify(d))


func _begin(name: String) -> void:
	if _units > 0 and _holds_gb() > 4.2:      # (between two units: a new game goes on from here, tools/map_robot.py)
		print("ROBOT STOP at %s: this game holds %.1f GB" % [name, _holds_gb()])
		if out != null:
			out.close()
		OS.kill(OS.get_process_id())
	_units += 1
	unit = name
	_line({"kind": "begin", "unit": name})


func _holds_gb() -> float:
	var f := FileAccess.open("/proc/self/status", FileAccess.READ)
	while f != null and not f.eof_reached():
		var l := f.get_line()
		if l.begins_with("VmRSS"):
			return float(l.get_slice(":", 1).strip_edges().get_slice(" ", 0)) / 1e6
	return 0.0


func _done(more := {}) -> void:
	var d := {"kind": "done", "unit": unit}
	d.merge(more)
	_line(d)


func _pace(game: float, began: int) -> void:
	print("ROBOT UNIT %s: %.0f s of play in %.0f s, memory %.0f MB" % [unit, game, (Time.get_ticks_msec() - began) / 1000.0, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0])


func _wants(name: String, at: Vector2) -> bool:
	if done.has(name) or (not only.is_empty() and not name in only):
		return false
	return box.is_empty() or (at.x >= box[0] and at.y >= box[1] and at.x <= box[2] and at.y <= box[3])


func _share(units: Array) -> Array:
	@warning_ignore("integer_division")
	return units.slice(units.size() * (part - 1) / parts, units.size() * part / parts)


func _physics_process(delta: float) -> void:
	t += delta


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	var ms := (now - _last_us) / 1000.0
	_last_us = now
	if not _busy or mode == "scan" or t < _mute_until or ms < SLOW_MS:
		return
	if t - _slow_at < 2.0 and ms < _slow_ms * 1.5:
		return                            # (one stop is often a row of slow frames: the first, and any much worse, is enough)
	_slow_at = t
	_slow_ms = ms
	var f := Engine.get_process_frames()
	_find("freeze", _pos(), {"ms": roundi(ms), "doing": "driving" if me.vehicle != null else "walking",
		"speed": snappedf(me.vehicle.linear_velocity.length(), 0.1) if me.vehicle is RigidBody3D else snappedf(me.velocity.length(), 0.1),
		"block_work": ", ".join(city.frame_log) if city.frame_logged >= f - 1 else ""})


func _pos() -> Vector3:
	return me.vehicle.global_position if me.vehicle != null else me.global_position


func _wait(s: float) -> void:
	var until := t + s
	while t < until:
		await get_tree().physics_frame


func _name_of(c) -> String:
	if not c is Node:
		return "?"
	var n: Node = c
	var path := str(n.get_path())
	var def = n.get("def_id")
	return (str(def) + " " if def != null else "") + "/".join(path.split("/").slice(-3))


func _ray(from: Vector3, to: Vector3, not_these: Array = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, Layer, not_these)
	q.hit_back_faces = false
	return me.get_world_3d().direct_space_state.intersect_ray(q)


# --- made faults ---

## Takes the ground's solid out of a box `half` metres either way of `at` (what is drawn stays).
func _make_hole(at: Vector3, half := 2.5) -> void:
	for dx in [-half, half]:
		for dz in [-half, half]:
			var k: Vector2i = city.cell_of(at + Vector3(dx, 0, dz))
			var cell = city.cell_at(k)
			if cell == null or cell["root"] == null or _broke.has(k):
				continue
			_broke[k] = true
			var body: Node3D = cell["root"].get_node("Ground")
			for cs in body.get_children():
				if not (cs is CollisionShape3D and cs.shape is ConcavePolygonShape3D):
					continue
				var faces: PackedVector3Array = cs.shape.get_faces()
				var kept := PackedVector3Array()
				for i in range(0, faces.size(), 3):
					var m: Vector3 = body.global_transform * ((faces[i] + faces[i + 1] + faces[i + 2]) / 3.0)
					if absf(m.x - at.x) > half or absf(m.z - at.z) > half:
						kept.append_array(faces.slice(i, i + 3))
				var shape := ConcavePolygonShape3D.new()
				shape.set_faces(kept)
				cs.shape = shape
	print("ROBOT MADE hole at (%.1f, %.1f)" % [at.x, at.z])


func _make_wall(at: Transform3D, size: Vector3, offs: Array) -> void:
	for o: Array in offs:
		var b := StaticBody3D.new()
		b.name = "MadeWall"
		var cs := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = size if not o[1] else Vector3(size.z, size.y, size.x)
		cs.shape = s
		b.add_child(cs)
		main.add_child(b)
		b.global_transform = at.translated_local(o[0])
	print("ROBOT MADE wall at (%.1f, %.1f)" % [at.origin.x, at.origin.z])


func _make_freeze() -> void:
	if breaks.has("freeze") and not _broke.has("freeze"):
		_broke["freeze"] = true
		print("ROBOT MADE freeze at (%.1f, %.1f)" % [_pos().x, _pos().z])
		OS.delay_msec(600)


# --- scan ---

func _scan_all() -> void:
	var listed := {}
	for k: Vector2i in city.cells:
		listed[k] = true
	var segs := {}                       # square -> the stretches of road over it
	for s: Array in city.road_segments():
		var a: Vector2 = city.corner_flat(s[0])
		var b: Vector2 = city.corner_flat(s[1])
		var n := maxi(1, ceili(a.distance_to(b) / 10.0))
		for i in n + 1:
			var p := a.lerp(b, float(i) / n)
			var k: Vector2i = city.cell_of(Vector3(p.x, 0, p.y))
			if not segs.has(k):
				segs[k] = []
			if not segs[k].has(s):
				segs[k].append(s)
	var first: Array = []
	for k in segs:
		listed[k] = true
	first = listed.keys().filter(func(k): return city.cell_at(k) != null)
	first.sort()
	var rest: Array = []                 # open country: every square of the map, with the rays four times as far apart
	for i in range(city.lo.x, city.hi.x + 1):
		for j in range(city.lo.y, city.hi.y + 1):
			if not listed.has(Vector2i(i, j)):
				rest.append(Vector2i(i, j))
	city.set_physics_process(false)
	var batch: Array = []
	for set_of: Array in [_share(first), _share(rest)]:
		for k: Vector2i in set_of:
			if not _wants("sq_%d_%d" % [k.x, k.y], Vector2(k) * float(city.cell_size)):
				continue
			if _build(k):
				batch.append(k)
			if batch.size() >= 6:
				await _scan_batch(batch, segs, listed)
				batch.clear()
		await _scan_batch(batch, segs, listed)
		batch.clear()


func _build(k: Vector2i) -> bool:
	var cell: Dictionary = city.cell_at(k)
	unit = "sq_%d_%d" % [k.x, k.y]
	if cell["root"] != null:
		return true
	if cell.has("building"):
		city._drop_build(k)
	for s in 20000:
		if city._build_step(k, true):
			return cell["root"] != null
	_find("not_built", Vector3(k.x, 0, k.y) * float(city.cell_size))
	return false


func _scan_batch(batch: Array, segs: Dictionary, listed: Dictionary) -> void:
	for i in 3:
		await get_tree().physics_frame
	for k: Vector2i in batch:
		_begin("sq_%d_%d" % [k.x, k.y])
		if breaks.has("hole") and not _broke.has("hole"):
			_broke["hole"] = true
			_make_hole(Vector3(k.x * city.cell_size + 20.0, 0, k.y * city.cell_size + 20.0))
			for i in 2:
				await get_tree().physics_frame
		if breaks.has("wall") and segs.has(k) and not _broke.has("wall"):
			_broke["wall"] = true
			var s: Array = segs[k][0]
			var o := Vector2(k) * float(city.cell_size)
			var a: Vector2 = city.corner_flat(s[0])
			var b: Vector2 = city.corner_flat(s[1])
			var near := a.lerp(b, clampf((o - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0))
			_make_wall(Transform3D(Basis(), Vector3(near.x, city.road_height(s[0], s[1], near.x, near.y) + 1.0, near.y)), Vector3(12, 2, 12), [[Vector3.ZERO, false]])
			for i in 2:
				await get_tree().physics_frame
		var got := _scan_ground(k, grid if city.cells.has(k) else grid * (2.0 if listed.has(k) else 4.0))
		var lanes := _scan_roads(k, segs.get(k, []))
		_done({"rays": got, "lane_m": lanes})
	for k: Vector2i in batch:
		if city.cell_at(k)["root"] != null:
			city._unload(k, false)
	while not city._to_free.is_empty():
		city._free_one()


## A ray down at each place: nothing but the seabed under the land is a hole. Neighbouring ones are one hole.
func _scan_ground(k: Vector2i, step: float) -> int:
	var half: float = city.cell_size * 0.5
	var ox: float = k.x * city.cell_size - half
	var oz: float = k.y * city.cell_size - half
	var n := int(city.cell_size / step)
	var bad := {}
	for i in n:
		for j in n:
			var x := ox + (i + 0.37) * step            # (not the middle: that is on the ground triangles' own edge, which a ray can slip through)
			var z := oz + (j + 0.61) * step
			var top: float = city.surface(x, z)
			var hit := _ray(Vector3(x, top + 1.2, z), Vector3(x, minf(top, city.seabed) - 2.0, z))
			if hit.is_empty() or (hit.collider == city.seabed_body and top > city.seabed + 1.0):
				bad[Vector2i(i, j)] = Vector3(x, top, z)
	for g: Array in _groups(bad):
		var mid := Vector3.ZERO
		for p: Vector3 in g:
			mid += p
		mid /= g.size()
		var at: Vector3 = g[0]
		for p: Vector3 in g:
			if p.distance_to(mid) < at.distance_to(mid):
				at = p
		_find("hole", at, {"m2": snappedf(g.size() * step * step, 0.1), "block": str(city.cell_at(k).get("block_id", "open country")),
			"water": city.water_over(at + Vector3.DOWN * 0.1) > at.y, "metro": city._over_a_hole(at.x, at.z)})
	return n * n


func _groups(bad: Dictionary) -> Array:
	var all: Array = []
	var left := bad.duplicate()
	while not left.is_empty():
		var todo: Array = [left.keys()[0]]
		var g: Array = []
		while not todo.is_empty():
			var c: Vector2i = todo.pop_back()
			if not left.has(c):
				continue
			g.append(left[c])
			left.erase(c)
			for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				todo.append(c + d)
		all.append(g)
	return all


## Along each stretch over this square, in each lane, every 2 m: is there a road under a wheel where the road's
## height says, and is a car's room free over it?
func _scan_roads(k: Vector2i, of: Array) -> int:
	var metres := 0
	var space := me.get_world_3d().direct_space_state
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.8, 1.0, 2.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = Layer
	for s: Array in of:
		var a: Vector2 = city.corner_flat(s[0])
		var b: Vector2 = city.corner_flat(s[1])
		var len := a.distance_to(b)
		if len < 1.0:
			continue
		var along := (b - a) / len
		var right := Vector2(-along.y, along.x)
		var way = city.way_of(s[0], s[1])
		var offs: Array = []
		if way != null and city.ways != null:
			for lane in city.ways.lanes_each_way(way):
				var o: float = city.ways.lane_offset(way, lane)
				offs.append(o)
				if not bool(way.get("one_way", false)):
					offs.append(-o)
		else:
			offs = [city.LANE, -float(city.LANE)]
		var broken: bool = city.road_broken(s[0], s[1])
		for o: float in offs:
			var said_gap := -100.0
			var said_block := -100.0
			var d := 1.0
			while d < len:
				var p := a + along * d + right * o
				d += 2.0
				if city.cell_of(Vector3(p.x, 0, p.y)) != k:
					continue
				metres += 2
				var y: float = city.road_height(s[0], s[1], p.x, p.y)
				var at := Vector3(p.x, y, p.y)
				var hit := _ray(at + Vector3.UP * 0.9, at + Vector3.DOWN * 60.0)
				var drop: float = 60.0 if hit.is_empty() else y - hit.position.y
				if (drop > 0.7 or drop < -0.6) and d - said_gap > 12.0:
					_find("road_gap" if drop > 0 else "road_step", at, {"drop": snappedf(drop, 0.01), "on": _name_of(hit.get("collider")), "way": _way_name(way), "lane": o, "known_broken": broken})
				if drop > 0.7 or drop < -0.6:
					said_gap = d
				q.transform = Transform3D(Basis(Vector3.UP, atan2(along.x, along.y)), at + Vector3.UP * 1.25)
				for h: Dictionary in space.intersect_shape(q, 6):
					if h.collider is StaticBody3D and not (h.collider as Node).name in ["Ground"]:
						if d - said_block > 12.0:
							_find("lane_blocked", at, {"by": _name_of(h.collider), "way": _way_name(way), "lane": o})
						said_block = d
						break
	return metres


func _way_name(w) -> String:
	return str(w.get("name", "")) if w is Dictionary else "street"


# --- putting the player somewhere ---

## The player stood at a place, and the squares round it built and awake. False: no ground came.
func _stand(at: Vector3) -> bool:
	_mute_until = INF
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.note_teleport(me)
	city.refresh(true)
	var until := t + 20.0
	while t < until and not (city.ground_ready(at) and city.is_live(city.cell_of(at)) and city._to_build.is_empty()):
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	await _wait(1.0)
	_mute_until = t + 1.0
	return city.ground_ready(at)


func _hold(action: String, down: bool) -> void:
	if down:
		Input.action_press(action)
	else:
		Input.action_release(action)


func _tap(action: String) -> void:
	for down in [true, false]:
		var ev := InputEventAction.new()
		ev.action = action
		ev.pressed = down
		ev.strength = 1.0 if down else 0.0
		Input.parse_input_event(ev)
		Input.flush_buffered_events()
		await get_tree().physics_frame


func _still() -> void:
	for a in ["move_fwd", "sprint", "jump"]:
		_hold(a, false)


# --- walk ---

func _walk_all() -> void:
	# One square of each kind of block first, then the rest: a run cut short has seen some of everything.
	var squares: Array = city.cells.keys()
	squares.sort()
	var seen := {}
	var firsts: Array = []
	var rest: Array = []
	for k: Vector2i in squares:
		var id := str(city.cells[k]["block_id"])
		(rest if seen.has(id) else firsts).append(k)
		seen[id] = true
	print("ROBOT %d squares to walk, %d kinds" % [squares.size(), firsts.size()])
	for k: Vector2i in _share(firsts + rest):
		if not _wants("sq_%d_%d" % [k.x, k.y], Vector2(k) * float(city.cell_size)):
			continue
		_begin("sq_%d_%d" % [k.x, k.y])
		var began := Time.get_ticks_msec()
		var t0 := t
		await _walk_square(k)
		_pace(t - t0, began)


func _on_land(x: float, z: float) -> Vector3:
	var s: Vector2 = city.free_spot(x, z)
	var y: float = maxf(city.surface(s.x, s.y), float(city.water_at(s.x, s.y)))
	# (what stands over the land there, a floor, a deck or a car park: on top of the lowest with room over it)
	return Vector3(s.x, y + 0.4, s.y)


func _walk_square(k: Vector2i) -> void:
	var mid := Vector3(k.x, 0, k.y) * float(city.cell_size)
	var places: Array = []
	for o in [Vector2(-40, -40), Vector2(41, -22), Vector2(0, 0), Vector2(-42, 12), Vector2(20, 42), Vector2(42, 20)]:
		places.append(_on_land(mid.x + o.x, mid.z + o.y))
	if not await _stand(places[0]):
		_find("no_ground", places[0], {"block": str(city.cell_at(k).get("block_id", ""))})
		_done()
		return
	if breaks.has("hole") and not _broke.has("hole"):
		_broke["hole"] = true
		_make_hole(places[0].lerp(places[1], 0.5))
		await _wait(0.2)
	var walked := 0.0
	var reached := 0
	for i in range(1, places.size()):
		if breaks.has("wall") and i == 3 and not _broke.has("wall"):
			_broke["wall"] = true
			_make_wall(Transform3D(Basis(), me.global_position + Vector3.UP * 2.0), Vector3(3.0, 5.0, 0.4), [[Vector3(0, 0, 1.0), false], [Vector3(0, 0, -1.0), false], [Vector3(1.0, 0, 0), true], [Vector3(-1.0, 0, 0), true]])
			await _wait(0.1)
		if i == 2 and breaks.has("freeze"):
			await _wait(1.5)
			_make_freeze()
		var r := await _walk_to(places[i], i % 2 == 0, 18.0)
		walked += r[1]
		if r[0] == "there":
			reached += 1
		elif r[0] != "late":                          # fell, stuck or dead: on from the next place
			if not await _stand(places[i]):
				_find("no_ground", places[i])
	_still()
	_done({"walked": roundi(walked), "reached": reached})


## Walk to a place, straight or by the walkers' route. [how it ended, metres walked]
func _walk_to(to: Vector3, by_route: bool, most: float) -> Array:
	var path: PackedVector3Array = [to]
	if by_route:
		var p: PackedVector3Array = main.find_path(me.global_position, to)
		if p.size() >= 2 and p[0].distance_to(me.global_position) < 4.0:
			path = p
			path.remove_at(0)
			path.append(to)
	var at := 0
	var end := t + most
	var walked := 0.0
	var last := me.global_position
	var track: Array = []                         # [time, place] each quarter second
	var next := 0.0
	var aside_until := 0.0
	var aside := 0.0
	var tries := 0
	var good := me.global_position                # where the feet last were on something
	var off_since := t
	var lifted: int = me.lifted
	_hold("move_fwd", true)
	_hold("sprint", true)
	while t < end:
		await get_tree().physics_frame
		var here := me.global_position
		if me.dead:
			_find("died", here, {"last_floor": _v(good)})
			_still()
			await _wait(3.0)
			for n in 20:
				if not me.dead:
					break
				await _tap("jump")
				await _wait(1.0)
			return ["dead", walked]
		var wet: bool = city.water_depth_at(here) > 0.3
		if me.is_on_floor() or wet or str(me.stance) != "":
			if here.y > city.seabed + 2.0 or wet or city.sealed_at(here):
				good = here
				off_since = t
		if me.lifted > lifted or t - off_since > 3.0:
			_find("fell", good, {"to_y": snappedf(here.y, 0.1), "put_back": me.lifted > lifted, "on": _name_of(_ray(good + Vector3.UP * 0.5, good + Vector3.DOWN * 3.0, [me.get_rid()]).get("collider")), "metro": city._over_a_hole(good.x, good.z)})
			_still()
			return ["fell", walked]
		if t < next:
			continue
		next = t + 0.25
		walked += minf(here.distance_to(last), 5.0)
		last = here
		track.append([t, here])
		while t - float(track[0][0]) > STUCK_FOR:
			track.pop_front()
		if Vector2(here.x - to.x, here.z - to.z).length() < 2.0:
			_still()
			return ["there", walked]
		while at < path.size() - 1 and Vector2(here.x - path[at].x, here.z - path[at].z).length() < 1.0:
			at += 1
		var way: Vector3 = path[at] - here
		if t >= aside_until:
			me.rotation.y = atan2(-way.x, -way.z)
			_hold("jump", false)
			if _far(track, 1.5) < 0.4 and t - float(track[0][0]) >= 1.5:
				tries += 1
				aside = [PI * 0.5, -PI * 0.5, PI, PI * 0.25, -PI * 0.25, PI * 0.75, -PI * 0.75][tries % 7]
				me.rotation.y += aside
				aside_until = t + 1.75
				_hold("jump", tries % 2 == 0)
		if t - float(track[0][0]) >= STUCK_FOR - 0.3 and _far(track, STUCK_FOR) < STUCK_ROOM:
			_find("stuck", here, {"tries": tries, "by": _round(here), "wet": wet, "block": str(city.cell_at(city.cell_of(here)).get("block_id", ""))})
			_still()
			return ["stuck", walked]
	_still()
	return ["late", walked]


func _v(p: Vector3) -> Array:
	return [snappedf(p.x, 0.1), snappedf(p.y, 0.1), snappedf(p.z, 0.1)]


func _far(track: Array, span: float) -> float:
	var far := 0.0
	var here: Vector3 = track[-1][1]
	for s in track:
		if t - float(s[0]) <= span:
			far = maxf(far, here.distance_to(s[1]))
	return far


## What a body at this place touches on each side.
func _round(at: Vector3) -> String:
	var names := {}
	for i in 8:
		var d := Vector3.FORWARD.rotated(Vector3.UP, i * PI / 4.0)
		var hit := _ray(at + Vector3.UP * 0.6, at + Vector3.UP * 0.6 + d * 1.2, [me.get_rid()])
		if not hit.is_empty():
			names[_name_of(hit.collider)] = true
	return ", ".join(names.keys())


# --- check: what the scan found, tried by the player ---

func _check_all() -> void:
	var list: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--robot-list="):
			for l in FileAccess.get_file_as_string(a.get_slice("=", 1)).split("\n", false):
				list.append(JSON.parse_string(l))
	for d: Dictionary in _share(list):
		var name := "%s_%d_%d" % [d["kind"], roundi(d["x"]), roundi(d["z"])]
		if done.has(name):
			continue
		_begin(name)
		await _leave_car()
		var at := Vector3(d["x"], d["y"], d["z"])
		if d["kind"] == "hole":
			var bad := 0
			for dir: Vector3 in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
				var from := at - dir * 3.0
				from.y = city.surface(from.x, from.z) + 0.3
				if not await _stand(from):
					continue
				var r := await _walk_to(at + dir * 3.0, false, 6.0)
				if r[0] in ["fell", "stuck", "dead"]:
					bad += 1
			_done({"bad_of_4": bad})
		elif d["kind"] in ["road_gap", "road_step"]:
			# The scan has one square up at a time, so a deck that belongs to the next square is missing there: looked at again
			# with everything round it built, and driven only if it is still wrong.
			if not await _stand(at + Vector3.UP * 1.5):
				_done({"why": "no ground"})
				continue
			me.global_position = at + Vector3(0, 30, 0)
			var hit := _ray(at + Vector3.UP * 0.9, at + Vector3.DOWN * 60.0, [me.get_rid()])
			var drop: float = 60.0 if hit.is_empty() else at.y - hit.position.y
			if drop < 0.7 and drop > -0.6:
				_done({"drop": snappedf(drop, 0.01), "why": "there is a road when the squares round it stand"})
			else:
				_find("gap_stands", at, {"drop": snappedf(drop, 0.01), "on": _name_of(hit.get("collider")), "way": d.get("way", "")})
				await _check_lane(at, float(d.get("lane", 0.0)))
		else:
			await _check_lane(at, float(d.get("lane", 0.0)))


func _check_lane(at: Vector3, lane: float) -> void:
	var r: Dictionary = city.on_road(at)
	var pts := PackedVector3Array()
	for line: Array in _lines_of_road():
		for n in line.size() - 1:
			if not r.is_empty() and r["ends"].has(line[n]) and r["ends"].has(line[n + 1]):
				if (line[n] == r["ends"][0]) != (lane >= 0.0) and city.roads.get(line[n + 1], []).has(line[n]):
					line = line.duplicate()
					line.reverse()
				pts = _lane_path(line)
				break
		if not pts.is_empty():
			break
	var near := 0
	for n in pts.size():
		if pts[n].distance_squared_to(at) < pts[near].distance_squared_to(at):
			near = n
	pts = pts.slice(maxi(0, near - 9), near + 8)
	if pts.size() < 4:
		_done({"why": "no road"})
		return
	var along := ((pts[1] - pts[0]) * Vector3(1, 0, 1)).normalized()
	if not await _seat(pts[0], along):
		_done({"why": "no seat"})
		return
	var got := await _drive_from(pts, 0)
	me.auto_drive = null
	_done({"metres": roundi(got[1]), "of": pts.size() * 6})


# --- drive ---

## Every road as long lines from junction to junction: straight on where the road goes on. [[junctions]]
func _lines_of_road() -> Array:
	var left := {}
	for s: Array in city.road_segments():
		left[[s[0], s[1]]] = true
	var near := {}
	for s: Array in left:
		for e in [[s[0], s[1]], [s[1], s[0]]]:
			if not near.has(e[0]):
				near[e[0]] = []
			near[e[0]].append(e[1])
	var all: Array = []
	for s: Array in city.road_segments():
		if not left.has([s[0], s[1]]):
			continue
		left.erase([s[0], s[1]])
		var line: Array = [s[0], s[1]]
		var len: float = city.corner_flat(s[0]).distance_to(city.corner_flat(s[1]))
		while len < 2500.0:
			var a: Vector2i = line[-2]
			var b: Vector2i = line[-1]
			var dir: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
			var best = null
			var best_dot := 0.5
			for c: Vector2i in near.get(b, []):
				if not (left.has([b, c]) or left.has([c, b])) or not city.roads.get(b, []).has(c):
					continue
				var dot := dir.dot((city.corner_flat(c) - city.corner_flat(b)).normalized())
				if dot > best_dot:
					best_dot = dot
					best = c
			if best == null:
				break
			left.erase([b, best])
			left.erase([best, b])
			line.append(best)
			len += city.corner_flat(b).distance_to(city.corner_flat(best))
		all.append(line)
	return all


func _drive_all() -> void:
	var lines := _lines_of_road()
	var names: Array = range(lines.size())
	print("ROBOT %d lines of road" % lines.size())
	for i: int in _share(names):
		var line: Array = lines[i]
		var name := "road_%d%s" % [i, "r" if reverse else ""]
		if not _wants(name, city.corner_flat(line[0])):
			continue
		if reverse:
			line = line.duplicate()
			line.reverse()
			var two_way := true
			for j in line.size() - 1:
				two_way = two_way and city.roads.get(line[j], []).has(line[j + 1])
			if not two_way:
				continue
		_begin(name)
		var began := Time.get_ticks_msec()
		var t0 := t
		await _drive_line(line)
		_pace(t - t0, began)


var _sd = null
## The lane's middle along a line of junctions: [places], a metre or so between bends kept.
func _lane_path(line: Array) -> PackedVector3Array:
	if _sd == null:
		_sd = SelfDrive.new()
		_sd.city = city
	var pts := PackedVector3Array()
	for i in line.size() - 1:
		var a: Vector3 = city.corner_pos(line[i])
		var b: Vector3 = city.corner_pos(line[i + 1])
		var dir := ((b - a) * Vector3(1, 0, 1)).normalized()
		var side := dir.cross(Vector3.UP)
		var len := Vector2(a.x - b.x, a.z - b.z).length()
		var n := maxi(1, ceili(len / 6.0))
		for j in n:
			var f := (j + 0.5) / n
			var p := a.lerp(b, f) + side * float(_sd._lane(line[i], line[i + 1], f))
			p.y = city.road_height(line[i], line[i + 1], p.x, p.z)
			pts.append(p)
	return pts


func _leave_car() -> void:
	if me.vehicle != null:
		me.auto_drive = null
		var old: Node = me.vehicle
		old.rpc_id(1, "request_exit")
		await _wait(0.5)
		if is_instance_valid(old):
			if multiplayer.is_server():
				old.queue_free()
			else:
				main.request_remove.rpc_id(1, str(old.name))
		await _wait(0.2)


## The car to drive: made here on the host, asked of the host by a guest.
func _new_car(xform: Transform3D) -> Node3D:
	if multiplayer.is_server():
		return main.spawn_entity({"id": car_id, "xform": xform, "transient": true})
	await _wait(1.5)                    # (the host's picture of the guest, and its ground, come here too)
	for n in 5:
		var before: Array = main.entities.get_children()
		main.request_spawn.rpc_id(1, car_id, xform)
		for k in 20:
			await _wait(0.15)
			for e in main.entities.get_children():
				if not before.has(e) and e.has_method("request_enter") and e.global_position.distance_to(xform.origin) < 15.0:
					return e
	return null


func _seat(at: Vector3, dir: Vector3) -> bool:
	_mute_until = INF
	await _leave_car()
	if not await _stand(at + Vector3.UP * 1.0 + dir.cross(Vector3.UP) * 2.4):
		return false
	_mute_until = INF
	var xform := Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.z)), at + Vector3.UP * 0.7)
	var car: Node3D = await _new_car(xform)
	await _wait(0.5)
	for n in 6:
		if car == null or not is_instance_valid(car):
			break
		me.global_position = car.global_position + dir.cross(Vector3.UP) * 2.4 + Vector3.UP * 0.5
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await _wait(0.6)
		if me.vehicle != null:
			break
	_mute_until = t + 1.0
	return me.vehicle != null


func _drive_line(line: Array) -> void:
	var pts := _lane_path(line)
	if pts.size() < 3:
		_done({"metres": 0})
		return
	var i := 0
	var metres := 0.0
	var seats := 0
	while i < pts.size() - 2 and seats < 12:
		seats += 1
		var dir := ((pts[mini(i + 1, pts.size() - 1)] - pts[i]) * Vector3(1, 0, 1)).normalized()
		if not await _seat(pts[i], dir):
			_find("no_seat", pts[i], {"ground": city.ground_ready(pts[i])})
			i += 6
			continue
		if seats == 1 and i == 0:
			var w := mini(25, pts.size() - 2)
			if breaks.has("wall") and not _broke.has("wall"):
				_broke["wall"] = true
				var wd := ((pts[w + 1] - pts[w]) * Vector3(1, 0, 1)).normalized()
				_make_wall(Transform3D(Basis(Vector3.UP, atan2(wd.x, wd.z)), pts[w] + Vector3.UP), Vector3(30, 3, 0.6), [[Vector3.ZERO, false]])
			var h := mini(45, pts.size() - 2)
			if breaks.has("hole") and not _broke.has("hole"):
				_broke["hole_at"] = pts[h]
		var r := await _drive_from(pts, i)
		metres += r[1]
		i = r[0]
	if me.vehicle != null:
		me.auto_drive = null
	_done({"metres": roundi(metres), "of": roundi(pts.size() * 6.0), "cars": seats})


## Drives on from place i. [the place to go on from with a new car (the end: done), metres]
func _drive_from(pts: PackedVector3Array, i: int) -> Array:
	var car: Node3D = me.vehicle
	var metres := 0.0
	var last := car.global_position
	var v_last := 0.0
	var vy_last := 0.0
	var held := 0.0
	var backs := 0
	var back_until := 0.0
	var tipped := 0.0
	var off := 0.0
	var hit_at := -10.0
	var began := t
	while i < pts.size() - 2:
		await get_tree().physics_frame
		if me.vehicle != car or not is_instance_valid(car):
			if me.dead:
				_find("died", me.global_position, {"doing": "driving"})
				await _wait(3.0)
				for n in 20:
					if not me.dead:
						break
					await _tap("jump")
					await _wait(1.0)
			else:
				_find("lost_car", me.global_position)
			return [i + 4, metres]
		var here := car.global_position
		var vel: Vector3 = car.linear_velocity
		var speed := Vector2(vel.x, vel.z).length()
		if here.distance_to(last) > 3.0 and t - began > 2.0 and not multiplayer.is_server():
			_find("put_back", here, {"from": _v(last), "by": snappedf(here.distance_to(last), 0.1), "speed": snappedf(speed, 0.1)})
		metres += minf(here.distance_to(last), 5.0)
		last = here
		while i < pts.size() - 2 and (pts[i + 1] - pts[i]).dot((here - pts[i]) * Vector3(1, 0, 1)) > (pts[i + 1] - pts[i]).length_squared() * 0.99:
			i += 1
		if _broke.has("hole_at") and not _broke.has("hole") and here.distance_to(_broke["hole_at"]) < 60.0:
			_broke["hole"] = true
			_make_hole(_broke["hole_at"], 4.0)
		if breaks.has("freeze") and i >= 8 and t - began > 3.0:
			_make_freeze()
		# What went wrong?
		if here.y < pts[i].y - 3.0 and here.y < pts[i + 1].y - 3.0:
			_find("car_fell", pts[i], {"to_y": snappedf(here.y, 0.1), "aside": snappedf(Vector2(here.x - pts[i].x, here.z - pts[i].z).length(), 0.1)})
			return [i + 5, metres]
		tipped = tipped + 1.0 / 60.0 if car.global_basis.y.y < 0.3 else 0.0
		if tipped > 3.0:
			_find("car_tipped", here, {"before": snappedf(v_last, 0.1)})
			return [i + 5, metres]
		off = _off_line(pts, i, here)
		if off > 14.0:
			_find("car_off_road", here, {"from": _v(pts[i]), "off": snappedf(off, 0.1)})
			return [i + 5, metres]
		if v_last - speed > 3.5 and t - hit_at > 3.0 and t >= back_until:
			hit_at = t
			_find("car_hit", here, {"from": snappedf(v_last, 0.1), "to": snappedf(speed, 0.1), "by": _ahead(car)})
		if absf(vel.y - vy_last) > 4.0 and t - hit_at > 3.0:
			hit_at = t
			_find("car_jolt", here, {"up": snappedf(vel.y - vy_last, 0.1), "speed": snappedf(speed, 0.1)})
		v_last = speed
		vy_last = vel.y
		if t < back_until:
			continue
		# Where to, and how fast.
		var look := clampf(5.0 + speed * 0.55, 6.0, 18.0)
		var j := i
		while j < pts.size() - 1 and Vector2(pts[j].x - here.x, pts[j].z - here.z).length() < look:
			j += 1
		var to := (pts[j] - here) * Vector3(1, 0, 1)
		var fwd := (car.global_basis.z * Vector3(1, 0, 1)).normalized()
		var angle := fwd.signed_angle_to(to.normalized(), Vector3.UP)
		var want := 22.0
		for n in range(i, mini(i + 11, pts.size() - 2)):
			var d1 := ((pts[n + 1] - pts[n]) * Vector3(1, 0, 1)).normalized()
			var d2 := ((pts[n + 2] - pts[n + 1]) * Vector3(1, 0, 1)).normalized()
			var bend := absf(d1.signed_angle_to(d2, Vector3.UP)) / maxf(2.0, pts[n].distance_to(pts[n + 2]) * 0.5)
			var may := sqrt(4.0 / maxf(bend, 0.004))
			want = minf(want, sqrt(may * may + 6.0 * maxf(0.0, (n - i) * 6.0 - 6.0)))
		want = maxf(want, 4.0)
		var steer := clampf(angle * 1.65, -1.0, 1.0)
		me.auto_drive = Vector3(clampf((want - speed) * 0.5, 0.0, 1.0), steer, clampf((speed - want - 0.25) * 0.75, 0.0, 1.0))
		held = held + 1.0 / 60.0 if speed < 0.7 and t - began > 3.0 else 0.0
		if held > 2.5:
			held = 0.0
			backs += 1
			var by := _ahead(car)
			if backs > 3:
				_find("car_stuck", here, {"by": by, "off": snappedf(off, 0.1)})
				return [i + 5, metres]
			if backs == 1:
				_find("car_held", here, {"by": by, "off": snappedf(off, 0.1)})
			me.auto_drive = Vector3(-1.0, -steer if backs < 3 else steer, 0.0)
			back_until = t + 2.2
		elif speed > 8.0:
			backs = 0
	return [pts.size(), metres]


func _off_line(pts: PackedVector3Array, i: int, here: Vector3) -> float:
	var best := INF
	for n in range(maxi(0, i - 2), mini(i + 4, pts.size() - 1)):
		var p := Geometry2D.get_closest_point_to_segment(Vector2(here.x, here.z), Vector2(pts[n].x, pts[n].z), Vector2(pts[n + 1].x, pts[n + 1].z))
		best = minf(best, p.distance_to(Vector2(here.x, here.z)))
	return best


func _ahead(car: Node3D) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(2.2, 1.0, 6.0)
	q.shape = s
	q.transform = Transform3D(car.global_basis.orthonormalized(), car.global_position + car.global_basis.z * 1.2 + Vector3.UP * 0.6)
	q.exclude = [car.get_rid(), me.get_rid()]
	var names := {}
	for h: Dictionary in me.get_world_3d().direct_space_state.intersect_shape(q, 8):
		if str((h.collider as Node).name) != "Ground":
			names[_name_of(h.collider)] = true
	return ", ".join(names.keys())
