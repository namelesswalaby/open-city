extends Node
## Check: Wend County's river lots, farms and country squares (tools/make_nw_river_and_rural.py) in the real game.
## The ways are the maker's own (tools/nw_rural_routes.json):
##   N0 every square is on the map;
##   N1 the sampled squares are built, with their buildings;
##   N2 a person's capsule goes from outside to the floor beside three things inside each house with a door.
##     godot --headless --path . tools/nw_rural_blocks.tscn -- --solo --map=base:region
## Ends with NW_RURAL_GAME: PASS or FAIL. To see it fail: --break=gone (a building read as missing), --break=door
## (a slab across the first walk).

const STEP := 0.45
const FIXED := 1
const ROUTES := "res://tools/nw_rural_routes.json"
const ALSO := ["nw_rural_79_79", "nw_rural_45_49", "nw_rural_74_66", "nw_rural_15_80", "nw_rural_72_48"]

var main: Node
var failed := 0
var broke := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("NW_RURAL_GAME %s: %s" % ["ok" if ok else "FAIL", what])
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
	var city: Node = main.city
	var on_map: Dictionary = {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		if str(c.get("block", "")).begins_with("base:nw_rural_"):
			on_map[str(c["block"]).trim_prefix("base:")] = true
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	var off: Array = places.keys().filter(func(n): return not on_map.has(n))
	_say(off.is_empty() and places.size() == on_map.size(), "N0 %d squares in the routes and %d on the map" % [places.size(), on_map.size()])
	var first_walk := true
	var first_gone := true
	for nm: String in places:
		var place: Dictionary = places[nm]
		if not place.has("walks") and not ALSO.has(nm):
			continue
		var k := Vector2i(int(place["at"][0]), int(place["at"][1]))
		city.extra_anchors = [city.origin(k)]
		city.refresh(false, false)
		var began := Time.get_ticks_msec()
		while Time.get_ticks_msec() - began < 120000 and not (city.is_loaded(k) and city.is_live(k)):
			await get_tree().process_frame
		await get_tree().create_timer(1.5).timeout
		var root: Node = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "N1 %s was not built" % nm)
			continue
		var missing: Array = []
		for b: String in place["buildings"]:
			var there := root.find_child(b, true, false) != null
			if broke == "gone" and first_gone:
				there = false
				first_gone = false
			if not there:
				missing.append(b)
		_say(missing.is_empty(), "N1 %s: built, with %d models%s" % [nm, place["buildings"].size(), "" if missing.is_empty() else ": missing " + ", ".join(missing)])
		if not place.has("walks"):
			continue
		var shut: Array = []
		for way: Array in place["walks"]:
			var line := _fine(way, Vector2.ZERO)
			if broke == "door" and first_walk:
				first_walk = false
				var at: Vector2 = line[line.size() / 2]
				_block(Vector3(at.x, _ground(at.x, at.y) + 1.5, at.y), Vector3(1.0, 3.0, 1.0))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var e := _walk(line)
			if e != "":
				shut.append(e)
		_say(shut.is_empty() and (place["walks"] as Array).size() >= 3, "N2 %s: %d walks in%s" % [nm, place["walks"].size(), "" if shut.is_empty() else ": " + "; ".join(shut)])
	print("NW_RURAL_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
