extends Node
## Check: Wend County's outcroppings at three crossroads (tools/make_nw_outcroppings.py), in the real game on the squares
## the city builds. The ways are the generator's own (tools/nw_outcroppings_routes.json):
##   N0 every one of the twelve squares is on the map and is built, with its buildings;
##   N1 a car's width goes up every driveway mouth, over ground that never steps more than STEP in 0.2 m;
##   N2 a person's capsule goes from outside to the floor beside every interior prop, over a floor all the way;
##   N3 under every fuel canopy there is HEADROOM.
##     godot --headless --path . tools/nw_outcroppings.tscn -- --solo --map=base:region
## Ends with NW_OUTCROPPINGS_GAME: PASS or FAIL. To see it fail: --break=gone (a building read as missing), --break=post
## (a post in the first driveway), --break=door (a slab across the first walk), --break=low (a beam under the first canopy).

const STEP := 0.3
const FIXED := 1
const HEADROOM := 4.5
const ROUTES := "res://tools/nw_outcroppings_routes.json"

var main: Node
var failed := 0
var broke := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("NW_OUTCROPPINGS_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _ground(x: float, z: float) -> float:
	return (main.ground(Vector3(x, 0, z)) as Vector3).y


func _met(shape: Shape3D, at: Vector3) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, at)
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 1):
		return "%s at (%.1f, %.1f, %.1f)" % [(hit["collider"] as Node).get_path(), at.x, at.y, at.z]
	return ""


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.0, p + Vector3.DOWN * 1.5, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


func _block(at: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_position = at


## The points of a way every 0.2 m, on the map.
func _fine(way: Array, origin: Vector2) -> Array:
	var out: Array = []
	for i in way.size() - 1:
		var a := origin + Vector2(way[i][0], way[i][1])
		var b := origin + Vector2(way[i + 1][0], way[i + 1][1])
		var n := maxi(1, int(ceil(a.distance_to(b) / 0.2)))
		for k in n:
			out.append(a.lerp(b, float(k) / n))
	out.append(origin + Vector2(way[-1][0], way[-1][1]))
	return out


func _drive(line: Array) -> String:
	var body := CylinderShape3D.new()
	body.radius = 1.0
	body.height = 1.1
	var last := INF
	for p: Vector2 in line:
		var y := _ground(p.x, p.y)
		if last < INF and absf(y - last) > STEP:
			return "a step of %.2f m at (%.1f, %.1f)" % [absf(y - last), p.x, p.y]
		last = y
		var met := _met(body, Vector3(p.x, y + 0.35 + 0.55, p.y))
		if met != "":
			return met
	return ""


func _walk(line: Array) -> String:
	var body := CapsuleShape3D.new()
	body.radius = 0.27
	body.height = 1.6
	var y := _ground(line[0].x, line[0].y)
	for p: Vector2 in line:
		var f := _floor(Vector3(p.x, y, p.y))
		if f == -INF:
			return "no floor at (%.1f, %.1f)" % [p.x, p.y]
		if absf(f - y) > STEP:
			return "a step of %.2f m at (%.1f, %.1f)" % [f - y, p.x, p.y]
		y = f
		var met := _met(body, Vector3(p.x, y + 0.3 + 0.8, p.y))
		if met != "":
			return met
	return ""


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var on_map: Dictionary = {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		if str(c.get("block", "")).begins_with("base:nw_outcrop_"):
			on_map[Vector2i(int(c["at"][0]), int(c["at"][1]))] = str(c["block"]).trim_prefix("base:")
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	_say(places.size() == 12 and on_map.size() == 12, "N0 %d squares in the routes and %d on the map" % [places.size(), on_map.size()])
	var first_drive := true
	var first_walk := true
	var first_canopy := true
	var first_gone := true
	for nm: String in places:
		var place: Dictionary = places[nm]
		var k := Vector2i(int(place["at"][0]), int(place["at"][1]))
		var origin := Vector2(k.x * 100.0, k.y * 100.0)
		me.global_position = main.ground(Vector3(origin.x - 45.0, 0, origin.y - 45.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.5).timeout
		var root: Node = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "N0 %s was not built" % nm)
			continue
		var missing: Array = []
		for b: String in place["buildings"]:
			var there := root.find_child(b, true, false) != null
			if broke == "gone" and first_gone:
				there = false
				first_gone = false
			if not there:
				missing.append(b)
		_say(missing.is_empty(), "N0 %s: built, with %d buildings%s" % [nm, place["buildings"].size(), "" if missing.is_empty() else ": missing " + ", ".join(missing)])
		if broke == "post" and first_drive and not place["drives"].is_empty():
			var at: Vector2 = _fine(place["drives"][0], origin)[5]
			_block(Vector3(at.x, _ground(at.x, at.y) + 1.0, at.y), Vector3(0.3, 2.0, 0.3))
		if broke == "door" and first_walk and not place["walks"].is_empty():
			var line := _fine(place["walks"][0]["way"], origin)
			var at: Vector2 = line[line.size() / 2]
			_block(Vector3(at.x, _ground(at.x, at.y) + 1.5, at.y), Vector3(1.0, 3.0, 1.0))
		if broke == "low" and first_canopy and not place["canopies"].is_empty():
			var c: Array = place["canopies"][0]
			var at := origin + Vector2(c[0], c[1])
			_block(Vector3(at.x, _ground(at.x, at.y) + 3.6, at.y), Vector3(2.0, 0.2, 2.0))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var bad: Array = []
		for way: Array in place["drives"]:
			first_drive = false
			var e := _drive(_fine(way, origin))
			if e != "":
				bad.append(e)
		if not place["drives"].is_empty():
			_say(bad.is_empty(), "N1 %s: %d driveways%s" % [nm, place["drives"].size(), "" if bad.is_empty() else ": " + "; ".join(bad)])
		var shut: Array = []
		for w: Dictionary in place["walks"]:
			first_walk = false
			var e := _walk(_fine(w["way"], origin))
			if e != "":
				shut.append("%s: %s" % [w["label"], e])
		if not place["buildings"].is_empty() and int(place["props"]) > 0:
			_say(shut.is_empty() and place["walks"].size() >= 3, "N2 %s: %d walks in%s" % [nm, place["walks"].size(), "" if shut.is_empty() else ": " + "; ".join(shut)])
		for c: Array in place["canopies"]:
			first_canopy = false
			var at := origin + Vector2(c[0], c[1])
			var from := Vector3(at.x, _ground(at.x, at.y) + 0.3, at.y)
			var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.UP * 12.0, FIXED)
			var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
			var room: float = (hit["position"].y - _ground(at.x, at.y)) if hit.has("position") else INF
			_say(room >= HEADROOM and room < INF, "N3 %s: %.2f m under the canopy" % [nm, room])
	print("NW_OUTCROPPINGS_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
