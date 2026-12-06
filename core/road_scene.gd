@tool
extends RefCounted
## Roads drawn in Godot's editor: a scene of roads (Ada's design, Iteration 159, Part 3).
##
## A map may have a scene beside its file: mods/<mod>/maps/<map>_roads.tscn. In it each
## road is one Path3D with the script core/roads/road.gd, which carries the way's settings
## in the inspector (kind, lanes, median, speed, rank, one way, closed). When the mods are
## read (core/mod_loader.gd), every such scene's roads are turned into ways, in the form a
## map file's "ways" has (core/ways.gd), and added to that map's list. Nothing is written
## back: the scene is the source, and the map file is left as it is.
##
## Which map: the same mod's map of that name if it has one, or else every installed map of
## that name (so a mod can add roads to the base game's city with maps/city_roads.tscn).
##
## How a curve becomes a run of places, by the ways' own limits (core/ways.gd: NEAREST,
## FURTHEST, SHARPEST):
##   - every point the map maker put on the curve is a place, and so is any spot on it
##     within a metre of a point of another road in the scene (that is how two roads meet:
##     put a point of one on the other);
##   - between those, a place wherever the curve has bent SHARPEST degrees or gone FURTHEST
##     metres since the last (a long straight shared out in even stretches), never nearer
##     than NEAREST to the place before or after;
##   - a place at height 0 lies on the land ([x, z]); any other height is the road's own,
##     in metres above the sea ([x, z, y]): a bridge, or a ramp up to one.
## Draw the scene with its origin at the map's origin: x east, z south, in metres.

const Ways := preload("res://core/ways.gd")

const STEP := 0.5            # metres: how finely a curve is walked
const FLAT := 0.01           # a point this near height 0 lies on the land

# The tool tools/road_scene.gd turns these off one at a time to show its checks fail.
static var join_others := true     # a point of another road on this curve makes a place there
static var keep_points := true     # the map maker's own points are places
static var most := Ways.FURTHEST
static var bend := Ways.SHARPEST
static var heights := true        # a place off height 0 keeps its height


## Every map with the roads scenes of all mods added to its "ways". `mods` is the mod
## loader's list ({id, dir}, in load order); `maps` is "mod:name" -> map, changed in place.
static func merge(maps: Dictionary, mods: Array) -> Array:
	var told: Array = []
	for m in mods:
		var dir := str(m["dir"]).path_join("maps")
		if not DirAccess.dir_exists_absolute(dir):
			continue
		var files: Array = Array(DirAccess.get_files_at(dir))
		files.sort()
		for f: String in files:
			if not f.ends_with("_roads.tscn"):
				continue
			var map_name := f.trim_suffix("_roads.tscn")
			var targets: Array = []
			if maps.has("%s:%s" % [m["id"], map_name]):
				targets.append("%s:%s" % [m["id"], map_name])
			else:
				for id: String in maps:
					if id.get_slice(":", 1) == map_name:
						targets.append(id)
			if targets.is_empty():
				push_warning("RoadScene: %s is for a map called %s, and no mod has one." % [dir.path_join(f), map_name])
				continue
			var found := read(dir.path_join(f))
			for id: String in targets:
				if not maps[id].get("ways") is Array:
					maps[id]["ways"] = []
				maps[id]["ways"].append_array(found.duplicate(true))
				told.append("%s: %d roads from %s" % [id, found.size(), dir.path_join(f)])
	return told


## The roads of one scene as ways, in the order of the scene. Empty if it cannot be read.
static func read(path: String) -> Array:
	var packed := load(path) as PackedScene
	if packed == null:
		push_warning("RoadScene: could not read %s" % path)
		return []
	var top := packed.instantiate()
	var out := ways_of(top)
	top.free()
	return out


## The ways of every road under `top` (a scene's root, in the tree or not).
static func ways_of(top: Node) -> Array:
	var roads := roads_under(top)
	var curves: Array = []
	for r: Node in roads:
		curves.append(world_points(r, top))
	var out: Array = []
	for n in roads.size():
		var r: Node = roads[n]
		var others: Array = []
		for m in roads.size():
			if m != n:
				others.append_array(curves[m]["points"])
		var way: Dictionary = r.way_settings()
		way["run"] = run_of(curves[n]["baked"], curves[n]["points"], others, bool(way.get("closed", false)))
		if way["run"].size() >= 2:
			out.append(way)
		else:
			push_warning("RoadScene: %s has fewer than two points; skipped." % r.name)
	return out


## Every node under `top` that is a road (has way_settings()), in the order of the scene.
static func roads_under(top: Node) -> Array:
	var out: Array = []
	if top.has_method("way_settings") and top is Path3D:
		out.append(top)
	for c in top.get_children():
		out.append_array(roads_under(c))
	return out


## A road's curve in the scene's own space: its points as the map maker placed them, and
## the curve walked every STEP metres ("baked": PackedVector3Array).
static func world_points(road: Path3D, top: Node) -> Dictionary:
	var xf := Transform3D.IDENTITY
	var n: Node = road
	while n != null and n != top:
		if n is Node3D:
			xf = (n as Node3D).transform * xf
		n = n.get_parent()
	var points := PackedVector3Array()
	var baked := PackedVector3Array()
	var c: Curve3D = road.curve
	if c == null or c.point_count < 2:
		return {"points": points, "baked": baked}
	for i in c.point_count:
		points.append(xf * c.get_point_position(i))
	var length := c.get_baked_length()
	var steps := maxi(1, ceili(length / STEP))
	for s in steps + 1:
		baked.append(xf * c.sample_baked(length * s / steps, true))
	# (sample_baked's ends are the curve's ends; the points are kept exact below)
	baked[0] = points[0]
	baked[baked.size() - 1] = points[points.size() - 1]
	return {"points": points, "baked": baked}


## The places of one curve, as a way's "run": [[x, z], ...] or [[x, z, y], ...].
## `baked` is the curve walked finely, `own` the map maker's points, `others` every other
## road's points (a place is made where one lies on this curve).
static func run_of(baked: PackedVector3Array, own: PackedVector3Array, others: PackedVector3Array, closed: bool) -> Array:
	if baked.size() < 2:
		return []
	# How far along the curve each fine point is.
	var along := PackedFloat32Array([0.0])
	for i in range(1, baked.size()):
		along.append(along[i - 1] + _flat(baked[i - 1]).distance_to(_flat(baked[i])))
	# The places that must be: both ends, the map maker's points, others' points on it.
	var must: Dictionary = {0: true, baked.size() - 1: true}
	var wanted: Array = []
	if keep_points:
		wanted.append_array(Array(own))
	if join_others:
		wanted.append_array(Array(others))
	for p: Vector3 in wanted:
		var best := -1
		var best_d := Ways.JOIN
		for i in baked.size():
			var d := _flat(baked[i]).distance_to(_flat(p))
			if d <= best_d:
				best_d = d
				best = i
		if best >= 0:
			must[best] = true
			baked[best] = Vector3(p.x, baked[best].y if not own.has(p) else p.y, p.z)
	var fixed: Array = must.keys()
	fixed.sort()
	# Between two that must be, the limits.
	var picked: Array = [fixed[0]]
	for f in range(1, fixed.size()):
		var a: int = fixed[f - 1]
		var b: int = fixed[f]
		var last := a
		var i := a + 1
		while i < b:
			var gone := along[i] - along[last]
			var left := along[b] - along[i]
			var turned := _turn(baked, last, i + 1)
			# what is left to the next place that must be, shared out evenly in stretches
			# no longer than `most` (so 300 m of straight is two of 150, not 150, 149, 1)
			var rest := along[b] - along[last]
			var even := rest / maxf(1.0, ceilf(rest / most - 0.001))
			var place := gone >= Ways.NEAREST and left >= Ways.NEAREST and (gone >= even - STEP * 0.5 or turned > bend)
			if place:
				picked.append(i)
				last = i
			i += 1
		picked.append(b)
	if closed and picked.size() > 2 and _flat(baked[picked[0]]).distance_to(_flat(baked[picked[-1]])) <= Ways.JOIN:
		picked.pop_back()            # a closed road's last point on its first: the way joins them itself
	var run: Array = []
	for i: int in picked:
		var p := baked[i]
		if absf(p.y) <= FLAT or not heights:
			run.append([snappedf(p.x, 0.01), snappedf(p.z, 0.01)])
		else:
			run.append([snappedf(p.x, 0.01), snappedf(p.z, 0.01), snappedf(p.y, 0.01)])
	return run


# How many degrees the curve's heading has turned, flat, from fine point `from` to fine point `to`.
static func _turn(baked: PackedVector3Array, from: int, to: int) -> float:
	if to >= baked.size() or to - from < 2:
		return 0.0
	var first := _flat(baked[from + 1]) - _flat(baked[from])
	if first.length() < 0.0001:
		return 0.0
	var now := _flat(baked[to]) - _flat(baked[to - 1])
	if now.length() < 0.0001:
		return 0.0
	# On a steady bend the stretch from one place to the next turns from the one before by as
	# much as the curve's heading has turned between them, which is what the ways' limit counts.
	return rad_to_deg(absf(first.angle_to(now)))


static func _flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)
