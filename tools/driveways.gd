extends Node
## Check: a lot with driveways (core/blocks/driveway.gd) can be driven into off the street, on the map the player plays.
##     godot --headless --path . tools/driveways.tscn -- --solo --map=base:region --bake=off
##   D1 the Mega Mart has ways in, each on a side with a street, turned with its square;
##   D2 the ground is told to draw each of them through the pavement and the kerb;
##   D3 no lamp post or street thing stands in one, and a car's box fits through both of its halves and its middle, street to lot;
##   D4 a sedan put in the street and driven straight at each one ends in the lot, and never loses its way or its speed,
##      and one in the lot drives out by the side with the white line, over the kerb and into the street;
##   D5 the rule by itself, on all four sides and turned: where a driveway takes the middle of each side, the post that
##      stood there is gone and nothing of a full street mix stands in it, and without the driveways both do.
## What the ground looks like is for pictures. --driveway-break=none: the square without its driveways;
## =wall: something solid across each. Both must FAIL. Ends DRIVEWAYS: PASS or FAIL.

const MapBuilder := preload("res://core/map_builder.gd")
const CAR := Vector3(2.0, 1.0, 4.6)

var main: Node
var city: Node
var fails := 0
var _me: Node3D


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("  %s  %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		fails += 1


func _out(d: Dictionary) -> Vector2:
	var at := Vector2(d["pos"][0], d["pos"][2])
	return Vector2(signf(at.x), 0.0) if absf(at.x) > absf(at.y) else Vector2(0.0, signf(at.y))


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	for f in 10:
		await get_tree().physics_frame
	city.set_physics_process(false)          # the loader held: this builds the square itself
	_me = main.local_player()
	var broke := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--driveway-break="):
			broke = a.get_slice("=", 1)
	var k := Vector2i.MAX
	for c: Vector2i in city.cells:
		if str(city.cells[c]["block_id"]) == "base:mega_mart":
			k = c
	_say(k != Vector2i.MAX, "the map has the Mega Mart, at %s" % k)
	if k != Vector2i.MAX:
		await _mart(k, broke)
	_rule()
	print("DRIVEWAYS: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)


func _mart(k: Vector2i, broke: String) -> void:
	var cell: Dictionary = city.cell_at(k)
	if broke == "none":
		cell["block"] = (cell["block"] as Dictionary).duplicate(true)
		cell["block"].erase("driveways")
	var ways_in: Array = cell["block"].get("driveways", [])
	var wrong: Array = []
	for d: Dictionary in ways_in:
		var o := _out(d)
		var side := (0 if o.x < 0.0 else 1) if o.x != 0.0 else (2 if o.y < 0.0 else 3)
		if not city._side_has_road(k, side) or absf(Vector2(d["pos"][0], d["pos"][2]).dot(o) - 43.0) > 0.01:
			wrong.append(d)
	_say(ways_in.size() >= 1 and wrong.is_empty(), "D1 %d ways in, each on the kerb of a side with a street (wrong: %s); the square is turned %s" % [ways_in.size(), wrong, cell.get("turn", 0)])
	var look: Dictionary = city._ground_look(k, cell["block"])
	var told := 0
	for i in int(look.get("driveway_count", 0)):
		var v: Vector4 = look["driveways"][i]
		if ways_in.any(func(d): return Vector2(d["pos"][0], d["pos"][2]).distance_to(Vector2(v.x, v.y)) < 0.01 and absf(float(d["width"]) * 0.5 - v.z) < 0.01):
			told += 1
	_say(told == ways_in.size() and told >= 1, "D2 the ground draws %d of them" % told)

	if cell["root"] != null:
		city._unload(k, false)
	var steps := 0
	while not city._build_step(k, true) and steps < 20000:
		steps += 1
	for f in 5:
		await get_tree().physics_frame
	var o: Vector3 = city.origin(k)
	if broke == "wall":
		for d: Dictionary in ways_in:
			var body := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			cs.shape = BoxShape3D.new()
			cs.shape.size = Vector3(1.5, 3.0, 1.5)
			body.add_child(cs)
			city.add_child(body)
			body.global_position = Vector3(o.x + d["pos"][0], city.height(o.x + d["pos"][0], o.z + d["pos"][2]) + 1.0, o.z + d["pos"][2])
		await get_tree().physics_frame
	var inside := 0
	for t: Dictionary in city.street_things(k):
		inside += 1 if city.in_driveway(k, t["xform"].origin.x, t["xform"].origin.z, 0.0) else 0
	for xf: Transform3D in city.lamp_spots(k)[0] + city.lamp_spots(k)[1]:
		inside += 1 if city.in_driveway(k, xf.origin.x, xf.origin.z, 0.0) else 0
	var hits: Array = []
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	for d: Dictionary in ways_in:
		var out := _out(d)
		var aside := Vector2(-out.y, out.x)
		for lane: float in [-2.0, 0.0, 2.0]:
			var m := 48.0
			while m >= 35.0:
				var p := out * m + aside * (Vector2(d["pos"][0], d["pos"][2]).dot(aside) + lane)
				var q := PhysicsShapeQueryParameters3D.new()
				q.shape = BoxShape3D.new()
				q.shape.size = CAR
				q.transform = Transform3D(Basis.looking_at(Vector3(-out.x, 0, -out.y)), Vector3(o.x + p.x, city.height(o.x + p.x, o.z + p.y) + 0.75, o.z + p.y))
				for h in space.intersect_shape(q, 1):
					if not hits.has(str(h["collider"].name)):
						hits.append(str(h["collider"].name))
				m -= 0.5
	_say(ways_in.size() >= 1 and inside == 0 and hits.is_empty(), "D3 %d posts and things stand in them; a car's box meets %s on the way in" % [inside, hits if not hits.is_empty() else "nothing"])

	var drove: Array = []
	var all_in := ways_in.size() >= 1
	for d: Dictionary in ways_in:
		for leaving in [false, true]:
			var got: Array = await _drive(o, d, leaving)
			all_in = all_in and got[0]
			drove.append(got[1])
	_say(all_in, "D4 a sedan driven in by each, and out: %s" % "; ".join(drove))


## A sedan from the street straight in by driveway d, down its middle, or from the lot out by its right-hand side:
## [did it get there, what it did]. Metres are measured from the kerb, along the way it drives.
func _drive(o: Vector3, d: Dictionary, leaving: bool) -> Array:
	var out := _out(d)
	var at := Vector2(d["pos"][0], d["pos"][2])
	var go := out if leaving else -out
	if leaving:
		at += Vector2(-out.y, out.x) * float(d["width"]) * 0.25      # (the right hand of somebody facing the street)
	var goal := 3.0 if leaving else 10.0       # (the next square is not built: a car stays on this one's half of the street)
	var from := at - go * (9.0 if leaving else 4.0)
	var xf := Transform3D(Basis.looking_at(Vector3(-go.x, 0, -go.y)),      # (a vehicle's front is +Z)
		Vector3(o.x + from.x, city.height(o.x + from.x, o.z + from.y) + 0.6, o.z + from.y))
	var hold := Vector3(o.x + at.x - out.x * 6.0 - out.y * 12.0, 0.0, o.z + at.y - out.y * 6.0 + out.x * 12.0)
	_me.global_position = hold + Vector3.UP * (city.height(hold.x, hold.z) + 1.2)      # (the player stands by, clear of the way)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf})
	car.autopilot = true
	car.can_sleep = false                    # (one that stands still a moment is put to sleep, and its pedal does nothing)
	for f in 30:
		await get_tree().physics_frame
	car.sleeping = false
	var secs := 0.0
	var along := -99.0
	var aside := 0.0
	var moving := false
	var slowest := 99.0
	while secs < 8.0 and along < goal:
		car.in_throttle = 0.5
		car.in_steer = 0.0
		car.in_brake = 0.0
		await get_tree().physics_frame
		secs += get_physics_process_delta_time()
		var p := Vector2(car.global_position.x - o.x, car.global_position.z - o.z) - at
		along = p.dot(go)
		aside = maxf(aside, absf(p.dot(Vector2(-out.y, out.x))))
		var v: float = car.linear_velocity.length()
		moving = moving or v > 2.0
		if moving:
			slowest = minf(slowest, v)
	var ok := along >= goal and aside < 0.5 and slowest > 1.5
	car.queue_free()
	await get_tree().physics_frame
	return [ok, "%s %.1f m past the kerb in %.1f s, %.1f m off its line" % ["out" if leaving else "in", along, secs, aside]]


func _rule() -> void:
	# A plain square and one turned a quarter, with a street on every side and no way's ground over its ring.
	for turn in [0, 1]:
		var k := Vector2i.MAX
		for c: Vector2i in city.cells:
			if posmod(int(city.cells[c].get("turn", 0)), 4) == turn and city.cells[c]["block"].get("pavement_ring", true) and range(4).all(func(s): return city._side_has_road(c, s)) and city.lamp_spots(c)[0].size() == 8:
				k = c
				break
		if k == Vector2i.MAX:
			_say(false, "D5 no square turned %d to try it on" % turn)
			continue
		var cell: Dictionary = city.cell_at(k)
		var kept: Dictionary = cell["block"]
		var plain := {"name": "driveway_test", "street_mix": {"fill": 1.0, "kinds": {"base:bin": 1}}}
		var given: Dictionary = plain.duplicate(true)
		given["driveways"] = [{"pos": [0, 0, 43], "width": 8.0}, {"pos": [11, 0, -43], "width": 8.0}, {"pos": [43, 0, 0], "width": 8.0}, {"pos": [-43, 0, 22], "width": 8.0}]
		given = MapBuilder.turned(given, turn)
		cell["block"] = plain
		var posts: int = city.lamp_spots(k)[0].size()
		var things: Array = city.street_things(k)
		cell["block"] = given
		var posts_after: int = city.lamp_spots(k)[0].size()
		var in_the_way: int = things.filter(func(t): return city.in_driveway(k, t["xform"].origin.x, t["xform"].origin.z, 0.0)).size()
		var left: int = city.street_things(k).filter(func(t): return city.in_driveway(k, t["xform"].origin.x, t["xform"].origin.z, 0.0)).size()
		cell["block"] = kept
		_say(posts == 8 and posts_after == 6 and in_the_way >= 1 and left == 0, "D5 turned %d, at %s: %d posts without driveways, %d with two of them at a post; %d things would stand in one, %d do" % [turn, k, posts, posts_after, in_the_way, left])
