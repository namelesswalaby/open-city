extends Node
## No station stands in a road (PC item 71, walaby 2026-12-07: "the stairs for the subway extends into the
## road blocking the lane"). Every station of every line on the map is built as core/lines.gd builds it in
## its square (the scene's, or the stand-in), off the tree, and every face of every solid it has is laid
## against every road near it (city.road_segments(): the map's ways and the streets between the grid's
## squares): a face (cut to 0.5 m pieces) that stands within a road's carriageway, kerb to kerb (a way's
## width / 2 and its look's shoulder; a square's street ROAD_HALF), and reaches into the band a car drives in
## (from 0.05 m under the road's top to 4.5 m over it) is a fault. Faces under the road (an under station's
## hall and stair) and over the clearance (a footbridge) are not.
## Run: -- --host --station-lanes --port=24601   (the game's map, base:region; a map with no lines passes)
## Verdicts: one line a station, "clear" with how near it comes to a carriageway, or "IN THE ROAD" with the
## road, how far into its carriageway, the part's height over the road and where (in the station's space too).
## Made fault: --station-lanes-break=road (each station is stood on the middle of the nearest road, turned to
## it: every station must FAIL).
## Item 352: and each station of the public metro under the land has a way down on each side of its street,
## clear of its carriageway, each a stair from the platforms (_sides; made fault --station-lanes-break=oneside).
## Ends with STATION_LANES: PASS or STATION_LANES: FAIL.

const CLEAR_UP := 4.5        # a car's band over the road
const UNDER := 0.05          # flush with the road counts (a stairwell's surround is a hole in the lane)
const STEP := 0.5            # faces are cut to pieces this long before they are tested
const NEAR := 160.0          # roads further than this from a station's place are not asked

var main: Node
var failed: Array = []
var city: Node
var segs: Array = []         # each road stretch: {a, b (Vector2), ya, yb, half (kerb to kerb), name}


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 5:
		await get_tree().physics_frame
	city = main.city
	var ways = city.ways
	var lines = ways.lines if ways != null else null
	if lines == null:
		print("STATION_LANES: PASS (no lines on this map: nothing to check)")
		get_tree().quit()
		return
	lines._make(city.cell_size)
	for sg: Array in city.road_segments():
		var w = city.way_of(sg[0], sg[1])
		var half: float = city.ROAD_HALF
		var nm := "a street between squares"
		if w != null:
			var look: Dictionary = ways.look_of(str(w["kind"]))
			half = float(w["width"]) * 0.5 + (float(look.get("shoulder", ways.VERGE)) if not look.is_empty() else ways.VERGE)
			nm = "%s (%s)" % [w["name"], w["kind"]]
		var deck: bool = w != null and ways.is_deck(sg[0], sg[1])
		var lift: float = float(ways.deck_lift) if deck else 0.0
		segs.append({"a": city.corner_flat(sg[0]), "b": city.corner_flat(sg[1]), "ya": city.corner_pos(sg[0]).y + lift, "yb": city.corner_pos(sg[1]).y + lift,
			"half": half, "name": nm})
	var brk := OS.get_cmdline_user_args().has("--station-lanes-break=road")
	var n := 0
	for s: Dictionary in lines.stations:
		n += 1
		if brk:
			_onto_road(s)
		_station(s, lines)
		_sides(s, lines)
	if n == 0:
		failed.append("no stations on the map's lines")
	print("STATION_LANES: %d stations checked, %d road stretches on the map" % [n, segs.size()])
	print("STATION_LANES: PASS" if failed.is_empty() else "STATION_LANES: FAIL: " + "; ".join(failed))
	var pic := ""
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--station-lanes-pictures="):
			pic = a.get_slice("=", 1)
	if pic != "" and DisplayServer.get_name() != "headless":
		await _pictures(pic)
	get_tree().quit()


## Pictures of South Ditch's corner from fixed places in the world (the same before and after a move):
## .test/station_lanes/<tag>_<view>.png. --station-lanes-pictures=<tag>, with a window.
func _pictures(tag: String) -> void:
	var views := {
		"street": [Vector3(-46.5, 1.6, 47.0), Vector3(-46.0, 1.0, 0.0)],           # a driver's eye, northbound in the street at x -50, at the junction
		"corner": [Vector3(-62.0, 9.0, 52.0), Vector3(-36.0, 0.0, 22.0)],         # over the corner, looking north-east at both places
		"above": [Vector3(-45.0, 60.0, 40.0), Vector3(-45.0, 0.0, 22.0)],
	}
	var me: Node = main.local_player()
	var ground := func(v: Vector3) -> Vector3: return Vector3(v.x, v.y + float(city.height(v.x, v.z)), v.z)
	me.global_position = ground.call(Vector3(-46.0, 1.0, 40.0))
	me.velocity = Vector3.ZERO
	for c: Vector2i in [city.cell_of(Vector3(-50, 0, 30)), city.cell_of(Vector3(-100, 0, 0)), city.cell_of(Vector3(0, 0, 0)), city.cell_of(Vector3(-100, 0, 100)), city.cell_of(Vector3(0, 0, 100))]:
		if not city.is_loaded(c):
			city._load(c)
	var waited := 0
	while waited < 1500 and get_tree().root.find_children("Station_south_ditch", "Node3D", true, false).is_empty():
		await get_tree().physics_frame
		waited += 1
	for i in 120:
		me.global_position = ground.call(Vector3(-46.0, 1.0, 40.0))
		await get_tree().physics_frame
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	cam.current = true
	for c in main.get_children():
		if c is CanvasLayer:
			c.visible = false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/station_lanes"))
	for key: String in views:
		var eye: Vector3 = ground.call(views[key][0])
		cam.global_transform = Transform3D(Basis(), eye).looking_at(ground.call(views[key][1]), Vector3.UP)
		for i in 60:
			await get_tree().process_frame
		var path := "res://.test/station_lanes/%s_%s.png" % [tag, key]
		get_viewport().get_texture().get_image().save_png(path)
		print("STATION_LANES picture: %s" % path.trim_prefix("res://"))
	cam.queue_free()


## [distance from p to a stretch's middle line, t along it]
static func _dist(r: Dictionary, p: Vector2) -> Vector2:
	var a: Vector2 = r["a"]
	var b: Vector2 = r["b"]
	var t := clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
	return Vector2(p.distance_to(a.lerp(b, t)), t)


## The made fault: the station's frame on the nearest road's middle, turned along it, at its drop under the road.
func _onto_road(s: Dictionary) -> void:
	var xf: Transform3D = s["xf"]
	var p := Vector2(xf.origin.x, xf.origin.z)
	var best := {}
	var bd := INF
	for r: Dictionary in segs:
		var d := _dist(r, p)
		if d.x < bd:
			bd = d.x
			best = r
	if best.is_empty():
		return
	var a: Vector2 = best["a"]
	var b: Vector2 = best["b"]
	var t := _dist(best, p).y
	var on := a.lerp(b, t)
	var along := Vector3(b.x - a.x, 0.0, b.y - a.y).normalized()
	var y := lerpf(float(best["ya"]), float(best["yb"]), t) - float(s.get("drop", 0.0))
	s["xf"] = Transform3D(Basis(Vector3(along.z, 0.0, -along.x), Vector3.UP, along), Vector3(on.x, y, on.y))


func _station(s: Dictionary, lines) -> void:
	var nm := str(s["name"])
	var xf: Transform3D = s["xf"]
	var p0 := Vector2(xf.origin.x, xf.origin.z)
	var near: Array = segs.filter(func(r): return _dist(r, p0).x < NEAR)
	# build it as its square does, off the tree, at o = 0 (so its transforms are the world's); its square's portals left out
	var root := Node3D.new()
	var keep: Array = lines.portals
	var saved: Array = lines.stations
	lines.portals = []
	lines.stations = [s]
	var said: Dictionary = lines.build_stations(s["k"], root, Vector3.ZERO, city.cell_size)
	lines.stations = saved
	lines.portals = keep
	var faces := PackedVector3Array()
	var stack: Array = [[root, Transform3D()]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		for c: Node in (it[0] as Node).get_children():
			var at: Transform3D = it[1] * (c as Node3D).transform if c is Node3D else it[1]
			if c is CollisionShape3D and (c as CollisionShape3D).shape != null and not (c as CollisionShape3D).disabled:
				faces.append_array(_faces_of((c as CollisionShape3D).shape, at))
			stack.append([c, at])
	root.free()
	# every face, in pieces, against every near road
	var worst := {}                  # the deepest a piece goes into a carriageway: {into, road, y, at}
	var nearest := INF               # how near the nearest piece in a car's band comes to a carriageway
	var pieces := 0
	for f in range(0, faces.size(), 3):
		for q: Vector3 in _pieces(faces[f], faces[f + 1], faces[f + 2]):
			pieces += 1
			var q2 := Vector2(q.x, q.z)
			for r: Dictionary in near:
				var d := _dist(r, q2)
				var gap: float = d.x - float(r["half"])
				if gap > 6.0:
					continue
				var over: float = q.y - lerpf(float(r["ya"]), float(r["yb"]), d.y)
				if over < -UNDER or over > CLEAR_UP:
					continue
				nearest = minf(nearest, gap)
				if gap < 0.0 and (worst.is_empty() or -gap > float(worst["into"])):
					worst = {"into": -gap, "road": r["name"], "y": over, "at": q}
	var ok := worst.is_empty() and pieces > 0
	if not ok:
		failed.append(nm)
	var text := ""
	if pieces == 0:
		text = "no solid faces were built (%s)" % str(said)
	elif worst.is_empty():
		text = "clear: %d faces, %d road stretches within %.0f m; the nearest of it in a car's band comes %s" % [faces.size() / 3, near.size(), NEAR,
			("%.2f m from a carriageway's edge" % nearest) if nearest < INF else "nowhere near one (6 m or more)"]
	else:
		var a: Vector3 = worst["at"]
		var lp: Vector3 = xf.affine_inverse() * a
		text = "IN THE ROAD: %.2f m into %s's carriageway, %.2f m over its top, at (%.1f, %.1f) (the station's x %.1f, z %.1f); %d faces, %d road stretches near" % [
			float(worst["into"]), worst["road"], float(worst["y"]), a.x, a.z, lp.x, lp.z, faces.size() / 3, near.size()]
	print("STATION_LANES %s (%s, at %.1f, %.1f): %s %s" % [nm, str(s.get("source", "?")), xf.origin.x, xf.origin.z, "ok." if ok else "FAILED.", text])


## Item 352 (walaby, 2026-12-09 07:05: in the city "the stairs going down from the pavement ... on whichever side
## of the road you are on"): a station of the public metro (a line whose kind is "metro") lying under the land has
## a way down on each side of its street. Its street: the road stretch nearest the station's place that its hall
## runs under (within half the hall's length of the place). Each mouth (the hole a stair comes up through) is laid
## against that street's middle line: its side (left or right), and its whole hole clear of the carriageway (the
## hole's corner nearest the street's middle further out than the kerb). Both sides must have one, and the station
## as many stairs from its platforms as mouths (core/lines.gd's halls, stairs_of: each from the platform's top).
## Made fault: --station-lanes-break=oneside leaves out the mouths at the hall's -z half (South Ditch keeps one).
func _sides(s: Dictionary, lines) -> void:
	var nm := str(s["name"])
	var line: Dictionary = lines.list.get(str(s["line"]), {})
	if not str(line.get("kind", "")).ends_with("metro"):
		return
	var dist := -1.0
	for st: Dictionary in line.get("stations", []):
		if str(st["name"]) == nm:
			dist = float(st["dist"])
	if dist < 0.0 or lines.lie_at(str(s["line"]), dist) != "under":
		return
	var xf: Transform3D = s["xf"]
	var p0 := Vector2(xf.origin.x, xf.origin.z)
	var hall_len := 80.0
	for h: Dictionary in s["markers"]["hall"]:
		hall_len = (h["size"] as Vector3).z
	var street := {}
	var bd := INF
	for r: Dictionary in segs:
		var d := _dist(r, p0)
		if d.x < bd and d.x < hall_len * 0.5:
			bd = d.x
			street = r
	if street.is_empty():
		failed.append(nm + " (no street over its hall)")
		print("STATION_LANES sides %s: FAILED. no road within %.0f m of its place: which street is it under?" % [nm, hall_len * 0.5])
		return
	var oneside := OS.get_cmdline_user_args().has("--station-lanes-break=oneside")
	var a: Vector2 = street["a"]
	var b: Vector2 = street["b"]
	var sides := {-1: [], 1: []}
	var bad: Array = []
	var mouths := 0
	for m: Dictionary in s["markers"]["mouth"]:
		var at: Transform3D = m["at"]
		if oneside and at.origin.z < 0.0:
			continue
		mouths += 1
		var w: Transform3D = xf * at
		var half: Vector2 = (m["size"] as Vector2) * 0.5
		var c := Vector2(w.origin.x, w.origin.z)
		var side := 1 if (b - a).cross(c - a) > 0.0 else -1
		var least := INF          # the hole's corner nearest the street's middle line
		for sg: Vector2 in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
			var q: Vector3 = w * Vector3(half.x * sg.x, 0.0, half.y * sg.y)
			least = minf(least, _dist(street, Vector2(q.x, q.z)).x)
		var gap: float = least - float(street["half"])
		if gap < 0.0:
			bad.append("a mouth at (%.1f, %.1f) reaches %.2f m into the carriageway" % [c.x, c.y, -gap])
		else:
			sides[side].append("(%.1f, %.1f) %.1f m past the kerb" % [c.x, c.y, gap])
	var stairs := 0
	for h: Dictionary in lines.halls:
		if str(h["station"]) == nm:
			stairs += (h.get("stairs", []) as Array).size()
	if sides[-1].is_empty() or sides[1].is_empty():
		bad.append("no way down on its %s side" % ("left" if sides[-1].is_empty() and not sides[1].is_empty() else "right" if not sides[-1].is_empty() else "left or right"))
	# (item 352: a lift's shaft opens its own mouth in the land; a scene says so with its root's metadata "lift")
	var lifts := 0
	var src := str(s.get("source", ""))
	if src.begins_with("scene "):
		var ps: PackedScene = load(src.substr(6)) as PackedScene
		if ps != null:
			var state := ps.get_state()
			for i in state.get_node_property_count(0):
				if state.get_node_property_name(0, i) == "metadata/lift":
					lifts += 1
	stairs += lifts
	if stairs < mouths:
		bad.append("%d mouths but %d stairs and lifts from the platforms" % [mouths, stairs])
	if not bad.is_empty():
		failed.append(nm + " (sides)")
	print("STATION_LANES sides %s: %s under %s; left: %s; right: %s; %d stairs and lifts from the platforms (%d lifts)%s" % [nm, "ok." if bad.is_empty() else "FAILED.",
		street["name"], ", ".join(sides[-1]) if not sides[-1].is_empty() else "none", ", ".join(sides[1]) if not sides[1].is_empty() else "none", stairs, lifts,
		("; " + "; ".join(bad)) if not bad.is_empty() else ""])


static func _faces_of(shape: Shape3D, at: Transform3D) -> PackedVector3Array:
	var out := PackedVector3Array()
	var src := PackedVector3Array()
	if shape is ConcavePolygonShape3D:
		src = (shape as ConcavePolygonShape3D).get_faces()
	elif shape.get_debug_mesh() != null:
		src = shape.get_debug_mesh().get_faces()
	for v: Vector3 in src:
		out.append(at * v)
	return out


## A face's corners, middle and points across it no further apart than STEP.
static func _pieces(a: Vector3, b: Vector3, c: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	var n := maxi(1, ceili(maxf(a.distance_to(b), maxf(b.distance_to(c), c.distance_to(a))) / STEP))
	for i in n + 1:
		for j in n + 1 - i:
			out.append(a + (b - a) * (float(i) / n) + (c - a) * (float(j) / n))
	return out
