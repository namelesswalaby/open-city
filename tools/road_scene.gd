extends Node
## Check: roads drawn in Godot's editor, a scene of roads (core/road_scene.gd, core/roads/road.gd).
##     -- --host --roadscene --port=24611        (needs no window; well under a minute)
## The map is the ways tool's own (tools/ways.gd) with its ways taken out, and the roads of
## tools/roadscene/maps/stub_roads.tscn added the way the mod loader adds a mod's: found
## by core/road_scene.gd's merge() in a mod folder ("stub", whose map "stub" it is). In it:
## a straight avenue of 600 m with two points; a country road bending through 90 degrees
## from its east end (two points, in a folder moved 100 m east, so the folder's move counts);
## and a one-way ramp from a spot in the middle of the avenue (no point of the avenue there)
## north, climbing to 25 m above the sea at its far end.
## It checks the ways read with their inspector settings, the places the game took off each
## curve (where they are, how far apart, how sharply bent), the two junctions, the heights,
## and the editor's drawing of each road. It ends with ROADSCENE: PASS or ROADSCENE: FAIL.
##
## To see it fail (each turns off one part of core/road_scene.gd):
##     --roadscene-break=nojoin   another road's point on a curve makes no place there
##     --roadscene-break=far      places up to 400 m apart
##     --roadscene-break=sharp    places bent up to 60 degrees
##     --roadscene-break=flat     every place on the land

const RoadScene := preload("res://core/road_scene.gd")
const Ways := preload("res://core/ways.gd")
const SCENE := "res://tools/roadscene/maps/stub_roads.tscn"
const MOD := {"id": "stub", "dir": "res://tools/roadscene"}
const T := Vector2(-2330.0, -2000.0)        # where the ramp leaves the avenue (not where 150 m stretches would put a place)
const END := Vector2(-2000.0, -2000.0)      # where the avenue ends and the bend starts
const TOP := 25.0                           # the ramp's height at its far end

static var merged: Array = []               # what merge() said when the map was made

var main: Node
var failed: Array = []
var said := 0


## The map this check runs on.
static func made_map(base: Dictionary) -> Dictionary:
	for arg in OS.get_cmdline_user_args():
		match arg:
			"--roadscene-break=nojoin":
				RoadScene.join_others = false
			"--roadscene-break=far":
				RoadScene.most = 400.0
			"--roadscene-break=sharp":
				RoadScene.bend = 60.0
			"--roadscene-break=flat":
				RoadScene.heights = false
	var m: Dictionary = load("res://tools/ways.gd").made_map(base)
	m["name"] = "Road scene (the road scene check's own map)"
	m["ways"] = []
	var maps := {"stub:stub": m}
	merged = RoadScene.merge(maps, [MOD])
	return maps["stub:stub"]


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	var ways: RefCounted = main.city.ways
	var by_name: Dictionary = {}
	for w: Dictionary in ways.list:
		by_name[w["name"]] = w

	# 1. Found as a mod's would be, and read with the inspector's settings.
	_verdict("found", merged.size() == 1 and "3 roads" in str(merged), "merge() said %s" % [merged])
	var st: Dictionary = by_name.get("straight", {})
	var bd: Dictionary = by_name.get("bend", {})
	var sp: Dictionary = by_name.get("spur ramp", {})
	_verdict("settings", ways.list.size() == 3 and not st.is_empty() and not bd.is_empty() and not sp.is_empty()
			and st["kind"] == "avenue" and st["lanes"] == 4 and is_equal_approx(st["median"], 2.0) and is_equal_approx(st["speed"], 14.0) and st["rank"] == 2
			and bd["kind"] == "country" and bd["lanes"] == 2 and is_equal_approx(bd["speed"], 20.0)
			and sp["kind"] == "ramp" and sp["lanes"] == 1 and sp["one_way"] and not st["one_way"],
			"%d ways: %s" % [ways.list.size(), ", ".join(by_name.keys())])
	_verdict("no faults", ways.faults.is_empty(), "%s" % [ways.faults])
	if st.is_empty() or bd.is_empty() or sp.is_empty():
		_end()
		return

	# 2. The places: on the curve, the avenue's where the sum says, spacing and bends within the limits.
	var top: Node = (load(SCENE) as PackedScene).instantiate()
	var off_curve := 0.0
	for r: Node in RoadScene.roads_under(top):
		var name: String = r.way_settings()["name"]
		var line: PackedVector3Array = RoadScene.world_points(r, top)["baked"]
		for key: Vector2i in by_name[name]["keys"]:
			off_curve = maxf(off_curve, _off(line, ways.flat(key)))
	_verdict("on the curve", off_curve <= 0.5, "every place within %.2f m of its curve (at most 0.5)" % off_curve)
	var st_x: Array = []
	for key: Vector2i in st["keys"]:
		st_x.append(roundi(ways.flat(key).x))
	_verdict("straight", st_x == [-2600, -2465, -2330, -2220, -2110, -2000], "the avenue's places at x %s (want -2600, -2465, -2330 (the ramp), -2220, -2110, -2000: each side of the ramp shared out evenly)" % [st_x])
	var near := INF
	var far := 0.0
	for w: Dictionary in ways.list:
		for n in w["keys"].size() - 1:
			var d: float = ways.flat(w["keys"][n]).distance_to(ways.flat(w["keys"][n + 1]))
			near = minf(near, d)
			far = maxf(far, d)
	var rep: Dictionary = ways.report()
	_verdict("spacing", near >= Ways.NEAREST - 0.5 and far <= Ways.FURTHEST + 0.5 and rep["short"] == 0 and rep["long"] == 0,
			"stretches %.1f to %.1f m (the limits %.0f to %.0f); the ways' own count: %d short, %d long" % [near, far, Ways.NEAREST, Ways.FURTHEST, rep["short"], rep["long"]])
	var sharpest := 0.0
	for n in range(1, bd["keys"].size() - 1):
		var a: Vector2 = ways.flat(bd["keys"][n]) - ways.flat(bd["keys"][n - 1])
		var b: Vector2 = ways.flat(bd["keys"][n + 1]) - ways.flat(bd["keys"][n])
		sharpest = maxf(sharpest, rad_to_deg(absf(a.angle_to(b))))
	_verdict("bends", rep["sharp"] == 0 and sharpest <= Ways.SHARPEST + 0.5 and bd["keys"].size() >= 6,
			"the bend's %d places, bent at most %.1f degrees at one (the limit %.0f); the ways' own count: %d sharp" % [bd["keys"].size(), sharpest, Ways.SHARPEST, rep["sharp"]])

	# 3. The junctions: the ramp leaves the avenue where no point of the avenue is; the bend carries on from its end.
	var t_key: Vector2i = sp["keys"][0]
	var e_key: Vector2i = bd["keys"][0]
	_verdict("junction", st["keys"].has(t_key) and ways.flat(t_key).distance_to(T) <= Ways.JOIN and main.city.arms(t_key).size() == 3,
			"the ramp's first place %s is the avenue's too: %s, with %d arms (want 3)" % [ways.flat(t_key), st["keys"].has(t_key), main.city.arms(t_key).size()])
	_verdict("carries on", st["keys"][-1] == e_key and ways.flat(e_key).distance_to(END) <= Ways.JOIN and main.city.arms(e_key).size() == 2,
			"the bend starts at the avenue's end: %s, with %d arms (want 2)" % [st["keys"][-1] == e_key, main.city.arms(e_key).size()])

	# 4. Heights: 0 lies on the land, any other is the road's own.
	var last: Vector2i = sp["keys"][-1]
	var landed := 0
	for key: Vector2i in st["keys"] + bd["keys"]:
		if ways.given.has(key):
			landed += 1
	_verdict("heights", absf(float(ways.given.get(last, -999.0)) - TOP) < 0.05 and not ways.given.has(t_key) and landed == 0,
			"the ramp's far end given %.2f m (want %.0f); its first place given: %s; places of the avenue and bend given a height: %d (want 0)" % [float(ways.given.get(last, NAN)), TOP, ways.given.has(t_key), landed])

	# 5. The editor's drawing (made here by hand: the game never draws it).
	add_child(top)
	var shown: Dictionary = {}
	for r: Node in RoadScene.roads_under(top):
		var mi: MeshInstance3D = r.preview(top)
		shown[r.way_settings()["name"]] = [int(mi.get_meta("places")), int(mi.get_meta("shared")), mi.mesh.get_surface_count()] if mi else []
		if mi:
			mi.free()
	_verdict("drawn", shown.get("straight", []) == [st["keys"].size(), 2, 3] and shown.get("spur ramp", []) == [sp["keys"].size(), 1, 3] and shown.get("bend", []) == [bd["keys"].size(), 1, 3],
			"each road's drawing [places, shared places, surfaces]: %s (want the avenue's 2 shared, the ramp's and the bend's 1)" % [shown])
	top.queue_free()
	_end()


func _end() -> void:
	print("ROADSCENE: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


# How far a spot is from a line of fine points, flat.
static func _off(line: PackedVector3Array, p: Vector2) -> float:
	var best := INF
	for i in line.size() - 1:
		var a := Vector2(line[i].x, line[i].z)
		var b := Vector2(line[i + 1].x, line[i + 1].z)
		best = minf(best, Geometry2D.get_closest_point_to_segment(p, a, b).distance_to(p))
	return best


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("ROADSCENE %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)
