extends Node
## Development tool and check: what pops in seen from the helicopter (item 315; walaby, 2026-12-08,
## playing on the PC: "still lots of pop in while flying the helicopter").
##     -- --host --helipopin --map=base:region [--port=N]      (headless; 3 routes x 3 heights at 50 m/s, about five minutes)
##     --helipopin-heights=40,80,150   heights over the ground, metres
##     --helipopin-speeds=30,60        metres a second (each route at each height at each speed)
##     --helipopin-only=middle         routes (middle, edge, country; commas for several)
##     --helipopin-secs=15             seconds judged on each run (after SETTLE at speed)
##     --helipopin-watch               only flies the routes, for a person to watch or film: no looks (they cost 10 ms each
##                                     and make the picture jerk), no verdict on pops; each run's frame times are told
##     --helipopin-most=N              the verdict's limit, pop-ins a minute in view (default MOST)
## The player is put in a real helicopter (base:helicopter, so the loader sees an aircraft: over
## STREAM.air_height it wakes nothing), and the craft is carried, frozen, along a fixed route at a
## fixed height and speed, nose first. A camera of the tool's own rides behind and above it and looks
## down CAM_DOWN degrees (FOV, ASPECT), made current, so the haze (core/haze.gd) and the player's
## shared view (core/view_cone.gd, which the traffic reads) are this camera's, as a window's would be.
## Every drawn piece of the world (every GeometryInstance3D: a square's ground, buildings, trees,
## lamps, street things, a middle tile, the far view, a signal, a car, a person, a prop) is followed
## from the moment it enters the tree. Every LOOK seconds each one's drawn state is worked out as the
## renderer would: visible in the tree, and its camera distance (to its box's middle, as Godot
## measures) within its visibility range. Each change from not drawn to drawn ("in") or back ("out"),
## or a drawn piece leaving the tree ("out"), is noted with its kind, its distance from the camera,
## whether it is on screen (core/view_cone.gd), how many pixels it spans on a 1080-line screen, and
## whether it was faded (see-through at that look, or a range with a fade margin). A pop is a change
## on screen, not faded, at least MIN_PX across, and nearer than the haze's end. Squares shown whole
## (core/city.gd appear_log) are counted too, with what stood there before (middle tile, far box,
## nothing), for the table.
## Printed: for each run, the pops by kind and distance; at the end, the table of pops a minute in
## view by kind over all runs; and the frame time (the tool's own looking taken out).
## The verdict: pops a minute in view, all kinds, all runs together, at most MOST. Item 424: a real car
## that carries a far car's id ("car twin") was put at that far car's place, heading and colour as the
## far car went (core/far_crowd.gd, item 291's swap): it is in the table, not in the verdict, unless
## --helipopin-twins. (Since item 424 a high player's ring hands its far cars over too.)
## Ends with HELIPOPIN: PASS or FAIL.

const ViewCone := preload("res://core/view_cone.gd")
const RunSettings := preload("res://tools/run_settings.gd")
const WALLS := ["building", "block piece", "street", "ground", "far view", "middle tile", "far land", "water"]     # kinds counted in the "walls" line (a wall, a road or the ground itself, not a car, a person or a small thing)
const ROUTES := {
	# name: [[x, z], ...] over the ground
	"middle": [[-1950.0, -550.0], [1550.0, -550.0]],                                    # straight across the middle of the city
	"edge": [[2000.0, 4750.0], [6350.0, 4750.0], [6950.0, 5450.0], [7200.0, 5500.0]],   # the country road out to Stanehollow: the city's edge, country, a town
	"country": [[-9600.0, -5450.0], [-8050.0, -6450.0], [-6350.0, -6850.0], [-6150.0, -6850.0]],   # open country into the mill village
}
const HEIGHTS := [40.0, 80.0, 150.0]
const SPEEDS := [50.0]
const SETTLE := 3.0          # seconds at speed before the run is judged
const SECS := 15.0           # seconds judged on each run
const LOOK := 0.1            # seconds between looks
const BODY := ["chassis", "FarCar"]      # the piece that is most of a car: with its parts, and as one mesh from far off
const MIN_PX := 4.0          # a change smaller than this on a 1080-line screen is not counted
const MOST := 100.0          # the verdict: at most this many pops a minute in view, all kinds together (item 315: about 385 before the squares and trains faded, about 55 after)
const FOV := 70.0
const ASPECT := 16.0 / 9.0
const CAM_BACK := 14.0
const CAM_UP := 5.0
const CAM_DOWN := 20.0
const LINES := 1080.0

var main: Node
var city: Node
var me: Node3D
var craft: Node3D
var cam: Camera3D
var failed := 0
var line: PackedVector3Array = PackedVector3Array()
var _along := 0.0
var _seg := 0
var _speed := 0.0
var _up := 80.0
var _moving := false
var _judging := false
var _clock := 0.0
var _next_look := 0.0
var _pieces: Dictionary = {}     # instance id -> [node, drawn, kind, looked once]
var _notes: Array = []           # {what: in/out, kind, d, seen, px, faded, haze}
var _squares: Array = []         # {what, d, seen}
var _frames := 0
var _frame_ms := 0.0
var _worst := 0.0
var _look_ms := 0.0
var _looks := 0
var _total: Dictionary = {}      # kind -> pops, over every run
var _total_mins := 0.0
var _shown: Dictionary = {}      # "Cell_x_y" -> when its square was shown whole this run
var watch := false
var _long := [0, 0]             # frames over 33.3 ms and of 100 ms or more, this run
var _other: Dictionary = {}      # names of pieces of no known kind -> count (to sort them)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	var args := OS.get_cmdline_user_args()
	var heights: Array = HEIGHTS
	var speeds: Array = SPEEDS
	var only: Array = ROUTES.keys()
	var secs := SECS
	var most := MOST
	for a in args:
		if a.begins_with("--helipopin-heights="):
			heights = Array(a.get_slice("=", 1).split(",")).map(func(s): return float(s))
		elif a.begins_with("--helipopin-speeds="):
			speeds = Array(a.get_slice("=", 1).split(",")).map(func(s): return float(s))
		elif a.begins_with("--helipopin-only="):
			only = Array(a.get_slice("=", 1).split(","))
		elif a.begins_with("--helipopin-secs="):
			secs = float(a.get_slice("=", 1))
		elif a.begins_with("--helipopin-most="):
			most = float(a.get_slice("=", 1))
		elif a == "--helipopin-watch":
			watch = true
	Rules.set_value("base:pedestrians", 0)
	cam = Camera3D.new()
	cam.fov = FOV
	cam.far = 2500.0
	add_child(cam)
	cam.make_current()
	if DisplayServer.get_name() == "headless":      # (the window nobody sees is square, and the traffic goes by each player's view: cars at the sides of this tool's 16:9 look were taken away as unseen)
		get_window().size = Vector2i(1920, 1080)
	if not await _board(_route(str(only[0]))[0]):
		_end()
		return
	craft.freeze = true
	get_tree().node_added.connect(_added)
	get_tree().node_removed.connect(_removed)
	for g: Node in main.find_children("*", "GeometryInstance3D", true, false):
		_added(g)
	city.log_appear = true
	print("HELIPOPIN view distance %.0f m, a square is woken within %.0f m of a grounded player, an aircraft over %.0f m wakes nothing, things fade in over %.2f s; %d drawn pieces to start" % [
		city.shell_within, city.LIVE_WITHIN, float(city.stream["air_height"]), float(city.stream.get("things_fade", 0.0)), _pieces.size()])
	var summary: Array = []
	for r in only:
		if not ROUTES.has(r):
			print("HELIPOPIN: FAIL (no route %s; routes: %s)" % [r, ROUTES.keys()])
			_end()
			return
		for h in heights:
			for v in speeds:
				summary.append(await _run(str(r), float(h), float(v), secs))
	print("HELIPOPIN summary (route height speed: pops in view nearer than the haze's end / a minute / squares shown in view / mean frame ms without the tool's looks / worst frame ms):")
	for s in summary:
		print("HELIPOPIN   %s" % s)
	var kinds: Array = _total.keys()
	kinds.sort_custom(func(a, b): return int(_total[a]) > int(_total[b]))
	var all := 0
	for k in kinds:
		if k not in ["car twin", "car behind something"] or OS.get_cmdline_user_args().has("--helipopin-twins"):
			all += int(_total[k])      # (item 424: a twin is a swap for the far car at its place, not a pop; --helipopin-twins counts them)
	print("HELIPOPIN table, pops a minute in view over %.1f minutes flown: %s" % [_total_mins, ", ".join(kinds.map(func(k): return "%s %.1f" % [k, float(_total[k]) / maxf(0.01, _total_mins)]))])
	if not _other.is_empty():
		var names: Array = _other.keys()
		names.sort_custom(func(a, b): return int(_other[a]) > int(_other[b]))
		print("HELIPOPIN pieces of no known kind that popped (name: count): %s" % ", ".join(names.slice(0, 15).map(func(n): return "%s: %d" % [n, _other[n]])))
	print("HELIPOPIN settings: %s" % RunSettings.line(get_viewport()))
	if watch:
		print("HELIPOPIN: WATCHED (flown to be looked at; pops not judged)")
		_end()
		return
	var walls := 0
	for k in kinds:
		if str(k).get_slice(",", 0) in WALLS:
			walls += int(_total[k])
	print("HELIPOPIN walls: %.1f a minute in view (%s)" % [float(walls) / maxf(0.01, _total_mins), ", ".join(WALLS)])
	var rate := float(all) / maxf(0.01, _total_mins)
	_verdict(rate <= most and _total_mins > 0.1, "%.1f pops a minute in view, all kinds (at most %.0f)" % [rate, most])
	print("HELIPOPIN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	_end()


func _end() -> void:
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()


## Spawns a helicopter at `at` on the ground and puts the player at its controls.
func _board(at: Vector3) -> bool:
	me.global_position = main.ground(at + Vector3(6.0, 0.0, 6.0)) + Vector3.UP
	city.refresh()
	await get_tree().create_timer(1.0).timeout
	var where: Vector3 = main.ground(at) + Vector3.UP * 0.8
	main.rpc_id(1, "request_spawn", "base:helicopter", Transform3D(Basis.IDENTITY, where))
	await get_tree().create_timer(2.0).timeout
	craft = main.find_entity("base:helicopter", where, 8.0)
	if craft == null:
		_verdict(false, "a helicopter can be spawned")
		return false
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await get_tree().create_timer(1.0).timeout
	if me.get("vehicle") != craft:
		_verdict(false, "the player gets into the helicopter")
		return false
	return true


func _route(name: String) -> PackedVector3Array:
	var out := PackedVector3Array()
	for p in ROUTES[name]:
		out.append(Vector3(float(p[0]), 0.0, float(p[1])))
	return out


func _run(name: String, up: float, speed: float, secs: float) -> String:
	line = _route(name)
	var total := 0.0
	for i in line.size() - 1:
		total += line[i].distance_to(line[i + 1])
	_seg = 0
	_along = 0.0
	_speed = 0.0
	_up = up
	_place(maxf(0.0, total - speed * (secs + SETTLE)))
	city.refresh()
	await get_tree().create_timer(6.0).timeout       # (the squares round the start built, the movers' speeds back to 0)
	var flying := false
	for a: Array in city._anchor_list():
		flying = flying or a[2]
	_notes = []
	_squares = []
	_shown = {}
	_frames = 0
	_frame_ms = 0.0
	_worst = 0.0
	_long = [0, 0]
	_look_ms = 0.0
	_looks = 0
	_speed = speed
	_clock = 0.0
	_moving = true
	_judging = false
	while _clock < secs + SETTLE:
		await get_tree().process_frame
		if not _judging and _clock >= SETTLE:
			_judging = true
			city.appear_log.clear()
			if not watch:
				_look(true)      # (every piece's state as judging begins, noting nothing: those made while settling are not pops)
			_next_look = _clock + LOOK
	_moving = false
	_judging = false
	var tag := "%s %.0f m %.0f m/s" % [name, up, speed]
	var mins := secs / 60.0
	_total_mins += mins
	var pops := _once(_cars(_notes.filter(func(n): return n["seen"] and not n["faded"] and n["px"] >= MIN_PX and n["d"] < n["haze"])))
	var shown := _squares.filter(func(n): return n["seen"])
	print("HELIPOPIN %s: %d changes noted, %d in view, %d pops (in view, not faded, %.0f px or more, nearer than the haze's end, %.0f to %.0f m); an aircraft to the loader: %s" % [
		tag, _notes.size(), _notes.filter(func(n): return n["seen"]).size(), pops.size(), MIN_PX, _haze_lo(), _haze_hi(), str(flying)])
	for n in pops:
		var cell := str(n["holder"]).get_slice("#", 0)
		if cell.begins_with("Cell_") and n["what"] == "in":
			n["kind"] = "%s, %s" % [n["kind"], "with its square" if _shown.has(cell) and absf(float(_shown[cell]) - float(n["t"])) < 0.5 else "square shown before"]
	var inside := pops.filter(func(n): return str(n["kind"]).ends_with("shown before"))
	if not inside.is_empty():
		var names: Dictionary = {}
		for n in inside:
			names[n["name"]] = int(names.get(n["name"], 0)) + 1
		var ks: Array = names.keys()
		ks.sort_custom(func(a, b): return int(names[a]) > int(names[b]))
		print("HELIPOPIN %s   inside a square shown before, by name: %s" % [tag, ", ".join(ks.slice(0, 10).map(func(k): return "%s %d" % [k, names[k]]))])
	for kind in _kinds(pops):
		var these := pops.filter(func(n): return n["kind"] == kind)
		_total[kind] = int(_total.get(kind, 0)) + these.size()
		var ins := these.filter(func(n): return n["what"] == "in")
		print("HELIPOPIN %s   %s: %d (%d in, %d out), %.1f a minute, at %s m, %s px" % [tag, kind, these.size(), ins.size(), these.size() - ins.size(), these.size() / mins,
			_spread(these.map(func(n): return n["d"])), _spread(these.map(func(n): return n["px"]))])
	for what in ["square from middle", "square from far box", "square from nothing", "middle"]:
		var these := shown.filter(func(n): return n["what"] == what)
		if not these.is_empty():
			print("HELIPOPIN %s   squares: %d %s in view, at %s m" % [tag, these.size(), what, _spread(these.map(func(n): return n["d"]))])
	var mean := (_frame_ms - _look_ms) / maxf(1.0, _frames)
	print("HELIPOPIN %s   frames: %d, mean %.1f ms with the tool's looks taken out (they cost %.1f ms each, %d looks), worst %.1f ms" % [tag, _frames, mean, _look_ms / maxf(1.0, _looks), _looks, _worst])
	if watch:
		print("HELIPOPIN watched %s: %d frames, mean %.1f ms, worst %.1f, %d over 33.3 ms, %d of 100 ms or more" % [tag, _frames, mean, _worst, _long[0], _long[1]])
	return "%s: %d / %.1f / %d / %.1f / %.1f" % [tag, pops.size(), pops.size() / mins, shown.size(), mean, _worst]


var _hz_lo := INF
var _hz_hi := 0.0
func _haze_lo() -> float:
	var v := _hz_lo
	_hz_lo = INF
	return v
func _haze_hi() -> float:
	var v := _hz_hi
	_hz_hi = 0.0
	return v


func _process(delta: float) -> void:
	if craft != null and is_instance_valid(craft):
		_aim()
	if not _judging:
		return
	_frames += 1
	_frame_ms += delta * 1000.0
	_worst = maxf(_worst, delta * 1000.0)
	_long[0] += int(delta * 1000.0 > 33.3)
	_long[1] += int(delta * 1000.0 >= 100.0)
	_read_squares()
	if _clock >= _next_look and not watch:
		_next_look = _clock + LOOK
		var t0 := Time.get_ticks_usec()
		_look()
		_look_ms += (Time.get_ticks_usec() - t0) / 1000.0
		_looks += 1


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
	var dir := ((b - a) * Vector3(1, 0, 1)).normalized()
	var flat := a.lerp(b, t)
	var at := Vector3(flat.x, city.height(flat.x, flat.z) + _up, flat.z)
	craft.global_transform = Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.z)), at)
	craft.linear_velocity = Vector3.ZERO
	craft.angular_velocity = Vector3.ZERO
	me.global_position = at
	_aim()


## The tool's camera: behind the craft, above it, looking down CAM_DOWN degrees along its nose.
func _aim() -> void:
	var ahead: Vector3 = -craft.global_basis.z
	ahead.y = 0.0
	ahead = ahead.normalized()
	var at: Vector3 = craft.global_position - ahead * CAM_BACK + Vector3.UP * CAM_UP
	var look := (ahead * cos(deg_to_rad(CAM_DOWN)) + Vector3.DOWN * sin(deg_to_rad(CAM_DOWN))).normalized()
	cam.global_transform = Transform3D(Basis.looking_at(look, Vector3.UP), at)


func _added(n: Node) -> void:
	if n is GeometryInstance3D and not (n == cam) and not craft_owns(n):
		_pieces[n.get_instance_id()] = [n, false, "", false]


func craft_owns(n: Node) -> bool:
	return craft != null and is_instance_valid(craft) and craft.is_ancestor_of(n)


func _removed(n: Node) -> void:
	if not (n is GeometryInstance3D):
		return
	var id := n.get_instance_id()
	var p = _pieces.get(id)
	if p == null:
		return
	_pieces.erase(id)
	if _judging and p[1] and p[3]:
		_note("out", n as GeometryInstance3D, p, false)


## One look: every followed piece's drawn state now, and each change noted.
func _look(silent := false) -> void:
	var eye := cam.global_position
	for id in _pieces.keys():
		var p: Array = _pieces[id]
		var g = p[0]
		if not is_instance_valid(g):
			_pieces.erase(id)
			continue
		var drawn := _drawn(g, eye)
		if silent:
			p[3] = true
			p[1] = drawn
			continue
		if not p[3]:
			p[3] = true
			p[1] = drawn
			if drawn:
				_note("in", g, p, g.transparency > 0.3)
			continue
		if drawn != p[1]:
			p[1] = drawn
			var faded: bool = g.transparency > 0.3 or (g.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED and (g.visibility_range_end_margin > 0.0 or g.visibility_range_begin_margin > 0.0))
			_note("in" if drawn else "out", g, p, faded)


func _drawn(g: GeometryInstance3D, eye: Vector3) -> bool:
	if not g.is_visible_in_tree():
		return false
	if g is MultiMeshInstance3D and ((g as MultiMeshInstance3D).multimesh == null or (g as MultiMeshInstance3D).multimesh.visible_instance_count == 0):
		return false
	var e := g.visibility_range_end
	var b := g.visibility_range_begin
	if e <= 0.0 and b <= 0.0:
		return true
	var d := eye.distance_to(g.global_transform * g.get_aabb().get_center())
	return (e <= 0.0 or d < e) and (b <= 0.0 or d >= b)


func _note(what: String, g: GeometryInstance3D, p: Array, faded: bool) -> void:
	if p[2] == "":
		p[2] = _kind(g)
	var box: AABB = g.global_transform * g.get_aabb()
	var c := box.get_center()
	var eye := cam.global_position
	var near := Vector3(clampf(eye.x, box.position.x, box.end.x), clampf(eye.y, box.position.y, box.end.y), clampf(eye.z, box.position.z, box.end.z))
	var d := eye.distance_to(near)
	var size := box.size.length()
	var seen := ViewCone.sees(eye, -cam.global_basis.z, FOV, ASPECT, c, size * 0.5)
	var px := size / maxf(0.5, eye.distance_to(c)) * LINES / (2.0 * tan(deg_to_rad(FOV * 0.5)))
	var haze := float(main.haze.env.fog_depth_end)
	_hz_lo = minf(_hz_lo, haze)
	_hz_hi = maxf(_hz_hi, haze)
	_notes.append({"what": what, "kind": p[2], "d": d, "seen": seen, "px": px, "faded": faded, "haze": haze, "holder": _holder(g), "t": _clock, "name": _short(g), "part": str(g.name),
		"hidden": what != "" and p[2] == "car" and seen and not faded and px >= MIN_PX and str(g.name) in BODY and _hidden(c)})
	if p[2] == "other" and seen and not faded and px >= MIN_PX and d < haze:
		var nm := _short(g)
		_other[nm] = int(_other.get(nm, 0)) + 1


## Whether something solid stands between the camera and a car there (its roof line, as the traffic's own view test asks).
func _hidden(c: Vector3) -> bool:
	var eye := cam.global_position
	var to := c + Vector3.UP * 1.0
	var q := PhysicsRayQueryParameters3D.create(eye + (to - eye).normalized() * 20.0, to)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and hit.collider is StaticBody3D and hit.position.distance_to(to) > 4.0


## Cars told apart: one car's pieces that change in one look are one thing. Its parts going for its far mesh, or back, are
## a swap of the same car (core/far_car.gd), not a pop; a whole car is "car", or "car behind something" when nobody could
## see it there (that is where the traffic puts cars on and takes them off); only a piece of one is "car part".
func _cars(list: Array) -> Array:
	var looks: Dictionary = {}
	for n in list:
		if n["kind"] == "car":
			var key := "%s|%s" % [n["holder"], n["t"]]
			var l: Dictionary = looks.get_or_add(key, {"in": false, "out": false, "hidden": false})
			if n["part"] in BODY:
				l[n["what"]] = true
				l["hidden"] = l["hidden"] or n["hidden"]
	var out: Array = []
	for n in list:
		if n["kind"] == "car":
			var l: Dictionary = looks["%s|%s" % [n["holder"], n["t"]]]
			if l["in"] and l["out"]:
				continue
			n["kind"] = ("car behind something" if l["hidden"] else "car") if l["in"] or l["out"] else "car part"
		out.append(n)
	return out


## What a drawn piece is, by where it hangs.
func _kind(g: Node) -> String:
	var n: Node = g
	var names: Array = []
	while n != null and n != main:
		if n.is_in_group("vehicles"):
			return "car twin" if str(n.get("far_id")) not in ["", "<null>"] else "car"      # (item 424: a far car's twin, swapped for it in one step: core/far_crowd.gd item 291)
		if n.is_in_group("npcs"):
			return "person"
		if n.is_in_group("traffic_lights"):
			return "signal"
		if n.is_in_group("street_lights"):
			return "lamp"
		names.append(str(n.name))
		n = n.get_parent()
	var path := "/".join(names)
	for pair in [["Middle", "middle tile"], ["FarView", "far view"], ["FarCountry", "far land"], ["Signals", "signal"], ["Light ", "signal"],
			["Trees", "tree"], ["Lamps", "lamp"], ["Wires", "lamp"], ["Piece_", "building"], ["Building", "building"], ["WayThings", "street thing"],
			["Ground", "ground"], ["Street", "street"], ["Ways", "street"], ["WayRails", "street"], ["Water", "water"], ["Debris", "debris"], ["Trains", "train"], ["Sign", "sign"], ["Shutter", "sign"]]:
		if path.contains(str(pair[0])):
			return str(pair[1])
	if g.get_parent() != null and g.find_parent("Cell_*") != null:
		var e: Node = g
		while e != null and e != main:
			if e.has_meta("data"):
				return "prop"
			e = e.get_parent()
		return "block piece"
	return "other"


## What a piece belongs to, so that a square's many pieces of one kind count once: the square
## (Cell_), the middle tile (Mid_), the far view's square or group, a signal, or the entity itself.
func _holder(g: Node) -> String:
	var n: Node = g
	while n != null and n != main:
		var nm := str(n.name)
		if n.is_in_group("vehicles") or n.is_in_group("npcs") or n.has_meta("data") or nm.begins_with("Cell_") or nm.begins_with("Mid_") or nm.begins_with("Far_") or nm.begins_with("Group_") or nm.begins_with("Light ") or nm.begins_with("Ring_"):
			return "%s#%d" % [nm, n.get_instance_id()]
		n = n.get_parent()
	return "piece#%d" % g.get_instance_id()


func _short(g: Node) -> String:
	var bits: Array = []
	var n: Node = g
	for i in 4:
		if n == null or n == main:
			break
		var nm := str(n.name)
		var keep := ""
		for ch in nm:
			keep += "#" if ch >= "0" and ch <= "9" else ch
		bits.push_front(keep)
		n = n.get_parent()
	return "/".join(bits)


## The squares shown and the middle tiles laid since the last frame (core/city.gd's appear_log).
func _read_squares() -> void:
	var eye := cam.global_position
	for e: Array in city.appear_log:
		var k: Vector2i = e[1]
		var half: float = city.cell_size * 0.5
		var c := Vector3(k.x * city.cell_size, city.height(k.x * city.cell_size, k.y * city.cell_size), k.y * city.cell_size)
		var d := Vector2(c.x - eye.x, c.z - eye.z).length()
		var seen := ViewCone.sees(eye, -cam.global_basis.z, FOV, ASPECT, c, half * 1.42)
		var what := "middle"
		if str(e[0]) == "square":
			what = "square from middle" if e[2] else ("square from far box" if e[3] else "square from nothing")
		_squares.append({"what": what, "d": d, "seen": seen})
		_shown["Cell_%d_%d" % [k.x, k.y]] = _clock
	city.appear_log.clear()


## One note for each holder, kind and way (in or out) within ONCE seconds: a square's ground comes
## in as many pieces in one look, and is one thing seen to come.
const ONCE := 1.0
func _once(list: Array) -> Array:
	var out: Array = []
	var last: Dictionary = {}
	for n in list:
		var key := "%s|%s|%s" % [n["holder"], n["kind"], n["what"]]
		if last.has(key) and float(n["t"]) - float(last[key]) < ONCE:
			continue
		last[key] = n["t"]
		out.append(n)
	return out


func _kinds(list: Array) -> Array:
	var out: Array = []
	for n in list:
		if not out.has(n["kind"]):
			out.append(n["kind"])
	return out


func _spread(ds: Array) -> String:
	if ds.is_empty():
		return "-"
	ds = ds.duplicate()
	ds.sort()
	return "%.0f to %.0f (median %.0f)" % [ds[0], ds[-1], ds[ds.size() / 2]]


func _verdict(ok: bool, what: String) -> void:
	print("HELIPOPIN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
