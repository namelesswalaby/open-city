extends Node
## Check: the Mega Mart's one way in, a stoplight and a road of the store's own (the map's "store_roads", core/city_shape.gd), on the map
## the player plays, and the rule for a lot's ways in (core/blocks/driveway.gd).
##     godot --headless --path . tools/driveways.tscn -- --solo --map=base:region --bake=off
##   D1 the side street is no street any more: no traffic is listed along it either way, three streets meet at each of its ends, the
##      near end has lights with a post for whoever drives out, and the lot has no way in off any street;
##   D2 the ground of both squares is told to draw the road, and the lot's to draw its way in and its yard; the cross street's
##      pavement runs over the road's far end, and nobody's walk runs down the store's side of it;
##   D3 no lamp post or street thing stands in a way in, and a 16 m truck and trailer swept from the lights to the far gate meets
##      nothing solid but the gate, its wheels on the road all the way;
##   D4 a sedan driven in from the street across, from the left and from the right, and out to the left and to the right;
##   D6 the longest vehicle of the road, the bus (11 m), in from the street across and out to the left: for both, no wheel on a
##      sidewalk or the grass and nothing solid touched;
##   D7 the town's traffic, watched for 40 s with the lights on: nobody drives down the store's road, and some come through the lights;
##   D5 the rule by itself, on all four sides and turned: where a driveway takes the middle of each side, the post that
##      stood there is gone and nothing of a full street mix stands in it, and without the driveways both do.
## What the ground looks like is for pictures. --driveway-break=open: the street left a street (D1, D2, D3, D7); =none: the lot without
## its ways in (D2, D3, D4, D6); =wall: something solid in the way in (D4, D6). All must FAIL. Ends DRIVEWAYS: PASS or FAIL.

const MapBuilder := preload("res://core/map_builder.gd")
const SEDAN := {"id": "base:sedan", "box": Vector3(1.9, 1.0, 4.5), "axle": 1.3, "pace": 5.0}
const BUS := {"id": "base:bus", "box": Vector3(2.5, 1.6, 11.0), "axle": 2.9, "pace": 3.3}
# The ways driven, in the block's own metres (x right, z to the front street, the store's road at x 50), for the front axle.
const INTO_LOT := [[53.5, 24.0], [52.4, 17.5], [49.0, 13.0], [44.0, 11.4], [36.0, 11.2], [18.0, 11.2]]
const WAYS := {
	"in from the street across": [[53.5, 64.0], [53.5, 50.0], [53.5, 36.0]] + INTO_LOT,
	"in from the left": [[22.0, 53.5], [40.0, 53.5], [47.0, 52.3], [51.6, 48.5], [53.4, 43.0], [53.5, 36.0]] + INTO_LOT,
	"in from the right": [[78.0, 46.5], [64.0, 47.4], [58.4, 48.0], [54.6, 46.0], [53.0, 41.5], [53.3, 34.0]] + INTO_LOT,
	"out to the left": [[14.0, 15.0], [36.0, 15.0], [43.5, 15.6], [48.5, 19.5], [49.75, 26.0], [49.75, 40.0], [50.8, 46.5], [54.5, 51.4], [61.0, 53.4], [78.0, 53.5]],
	"out to the right": [[14.0, 15.0], [36.0, 14.4], [43.5, 14.0], [47.0, 17.0], [47.0, 23.0], [46.5, 30.0], [46.5, 39.0], [46.7, 43.5], [44.6, 47.2], [39.5, 48.2], [32.0, 47.2], [20.0, 46.5]],
}
const BUS_WAYS := {
	"in": [[53.5, 64.0], [53.6, 40.0], [53.8, 23.0], [52.4, 17.0], [47.5, 13.2], [40.0, 12.6], [18.0, 12.6]],
	"out": [[6.0, 13.0], [34.0, 13.0], [42.5, 13.4], [48.0, 16.6], [50.2, 23.0], [49.8, 36.0], [50.4, 45.0], [54.0, 51.2], [61.0, 53.2], [80.0, 53.5]],
}
const TRUCK_WAY := [[53.5, 76.0], [53.5, 8.0], [52.2, 2.0], [49.8, -4.0], [48.5, -9.0], [48.5, -25.0], [49.6, -30.0], [51.6, -35.0], [52.4, -39.0], [53.0, -46.0]]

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
		if broke == "open":
			for sr: Dictionary in city.store_roads:
				city.roads[sr["from"]].append(sr["to"])
				city.roads[sr["to"]].append(sr["from"])
			city.store_roads = []
			city._segments.clear()
			city._lines.clear()
		if broke != "wall" and broke != "none":          # (40 s of the town: those two do not touch it)
			await _town(k)
		for r in ["base:police", "base:pedestrians", "base:traffic"]:
			Rules.set_value(r, 0)
		for c: Dictionary in Hooks.get_node("base_ambient").cars.duplicate():          # the town's cars go too: one stood at the red light with the city held, in the way of every drive
			if is_instance_valid(c["node"]):
				c["node"].queue_free()
		Hooks.get_node("base_ambient").cars.clear()
		for f in 10:
			await get_tree().physics_frame
		city.set_physics_process(false)          # the loader held: this builds the squares itself
		await _mart(k, broke)
	_rule()
	print("DRIVEWAYS: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)


## A place in the block's own metres, as it lies in the world from the square's middle.
func _world(k: Vector2i, q: Array) -> Vector2:
	var w := Vector2(q[0], q[1])
	for n in posmod(int(city.cell_at(k).get("turn", 0)), 4):
		w = Vector2(-w.y, w.x)
	return w


## The two ends of the street on the store's east side: the near one (by its car park) and the far one.
func _ends(k: Vector2i) -> Array:
	var out: Array = []
	for z: float in [50.0, -50.0]:
		var c: Vector2 = _world(k, [50.0, z]) / city.cell_size
		out.append(Vector2i(roundi(k.x + c.x + 0.5), roundi(k.y + c.y + 0.5)))
	return out


## D7. The town as it runs, the player standing in the lot.
func _town(k: Vector2i) -> void:
	var o: Vector3 = city.origin(k)
	var at := _world(k, [10.0, 30.0])
	_me.global_position = Vector3(o.x + at.x, city.height(o.x + at.x, o.z + at.y) + 1.2, o.z + at.y)
	var ends := _ends(k)
	var near: Vector2 = city.corner_flat(ends[0])
	var along: Vector2 = (city.corner_flat(ends[1]) - near).normalized()
	var aside := Vector2(-along.y, along.x)
	var through := {}
	var down := {}
	var secs := 0.0
	while secs < 40.0:
		for f in 10:
			await get_tree().physics_frame
			secs += get_physics_process_delta_time()
		for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
			if not v.is_inside_tree() or v.linear_velocity.length() < 2.0:
				continue
			var p := Vector2(v.global_position.x, v.global_position.z) - near
			if p.length() < 7.0:
				through[v.get_instance_id()] = true
			if p.dot(along) > 14.0 and p.dot(along) < 86.0 and absf(p.dot(aside)) < 7.0:
				down[v.get_instance_id()] = true
	_say(through.size() >= 1 and down.is_empty(), "D7 in %.0f s %d cars came through the corner by the lights and %d drove down the store's road" % [secs, through.size(), down.size()])


func _mart(k: Vector2i, broke: String) -> void:
	var cell: Dictionary = city.cell_at(k)
	if broke == "none":
		cell["block"] = (cell["block"] as Dictionary).duplicate(true)
		cell["block"].erase("driveways")
	var ways_in: Array = cell["block"].get("driveways", [])
	var ends := _ends(k)
	var open: bool = city.roads[ends[0]].has(ends[1]) or city.roads[ends[1]].has(ends[0])
	var meet: Array = ends.map(func(j): return city.arms(j).size())
	var lit: Array = ["?", "?"]
	var posts: Array = city.signal_posts.filter(func(p): return p[0] == ends[0])
	var facing: Array = posts.filter(func(p): return p[1] == ends[1])
	var across: Vector2i = ends[0] * 2 - ends[1]
	var same: bool = city.signals.has(ends[0]) and city.signal_phase(ends[1], ends[0]) == city.signal_phase(across, ends[0])
	var stray: Array = ways_in.filter(func(d):
		var out := _out(d)
		return city._side_has_road(k, (0 if out.x < 0.0 else 1) if out.x != 0.0 else (2 if out.y < 0.0 else 3)))
	_say(not open and meet == [3, 3] and posts.size() == 4 and facing.size() == 1 and same and stray.is_empty(),
		"D1 the side street from %s to %s is %s, %s streets meet at its ends; %d posts at the near one, %d of them for the store's road, which goes with the street across: %s; ways in off a street: %d" % [ends[0], ends[1], "STILL A STREET" if open else "no street", meet, posts.size(), facing.size(), same, stray.size()])
	var over := k + Vector2i(roundi(_world(k, [1, 0]).x), roundi(_world(k, [1, 0]).y))
	var look: Dictionary = city._ground_look(k, cell["block"])
	var told: int = (1 if look.has("store_out") else 0) + (1 if city._ground_look(over, city.cell_at(over)["block"]).has("store_out") else 0)
	var under := func(q: Array) -> String:
		var w := _world(k, q)
		return city.store_road_under(k, w.x, w.y)
	var ground: Array = [[46.0, 30.0], [53.0, 30.0], [41.0, 30.0], [41.0, 13.0], [41.0, -20.0], [53.0, -41.0], [45.0, -41.0]].map(under)
	var beside := 0
	for loop: Array in city._foot_loops(k, cell, 41.0):
		for i in loop.size():
			var mid: Vector3 = loop[i].lerp(loop[(i + 1) % loop.size()], 0.5) - city.origin(k)
			beside += 1 if Vector2(mid.x, mid.z).distance_to(_world(k, [41.0, 0.0])) < 3.0 else 0
	_say(told == 2 and int(look.get("driveway_count", 0)) == 2 and ground == ["road", "road", "grass", "road", "road", "pavement", "pavement"] and beside == 0,
		"D2 %d of 2 squares draw the road, the lot draws %d ways in; under foot %s; %d walks down the store's side of it" % [told, int(look.get("driveway_count", 0)), ground, beside])

	var wanted: Array = []
	for q: Array in [[0, 0], [100, 0], [0, 100], [100, 100]]:          # the lot, the squares over the road and over the front street, and the one across the lights
		var w: Vector2 = _world(k, q) / city.cell_size
		wanted.append(k + Vector2i(roundi(w.x), roundi(w.y)))
	for c: Vector2i in wanted:
		if c == k and city.cell_at(c)["root"] != null:
			city._unload(c, false)
		var steps := 0
		while city.cell_at(c)["root"] == null or not city.cell_at(c)["live"]:
			if city._build_step(c, true) or steps > 20000:
				break
			steps += 1
	for f in 5:
		await get_tree().physics_frame
	var o: Vector3 = city.origin(k)
	if broke == "wall":
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		cs.shape.size = Vector3(4.0, 3.0, 4.0)
		body.add_child(cs)
		city.add_child(body)
		var w := _world(k, [43.0, 13.0])
		body.global_position = Vector3(o.x + w.x, city.height(o.x + w.x, o.z + w.y) + 1.0, o.z + w.y)
		await get_tree().physics_frame
	var inside := 0
	for t: Dictionary in city.street_things(k).filter(func(t): return t["id"] != "base:hedge"):
		inside += 1 if city.in_driveway(k, t["xform"].origin.x, t["xform"].origin.z, 0.0) else 0
	for xf: Transform3D in city.lamp_spots(k)[0] + city.lamp_spots(k)[1]:
		inside += 1 if city.in_driveway(k, xf.origin.x, xf.origin.z, 0.0) else 0
	var truck := _truck(k)
	_say(ways_in.size() >= 1 and inside == 0 and truck[0], "D3 %d posts and things stand in the ways in; the truck %s" % [inside, truck[1]])

	var goes: Array = []
	var all_ok := true
	for way: String in WAYS:
		var got: Array = await _leg(k, WAYS[way], SEDAN)
		all_ok = all_ok and got[0]
		goes.append("%s %s" % [way, got[1]])
	_say(all_ok, "D4 a sedan: %s" % "; ".join(goes))
	goes.clear()
	all_ok = true
	for way: String in BUS_WAYS:
		var got: Array = await _leg(k, BUS_WAYS[way], BUS)
		all_ok = all_ok and got[0]
		goes.append("%s %s" % [way, got[1]])
	_say(all_ok, "D6 the bus: %s" % "; ".join(goes))


## Is a place (from square k's middle, as it lies in the world) on a sidewalk or the grass, and not on a way in?
func _off_road(k: Vector2i, p: Vector2) -> bool:
	var under: String = city.store_road_under(k, p.x, p.y)
	if under != "":
		return under != "road"
	var half: float = city.cell_size * 0.5
	var c := k + Vector2i(roundi(p.x / city.cell_size), roundi(p.y / city.cell_size))
	var q: Vector2 = p - Vector2(c - k) * city.cell_size
	var m := maxf(absf(q.x), absf(q.y))
	return m > city.LOT and m < half - city.ROAD_HALF and not city.in_driveway(c, q.x, q.y, 0.0)


## A 16 m truck and trailer taken along TRUCK_WAY by sums (the cab's rear axle follows its front one, the trailer's axles follow the
## hitch), its two boxes tried against everything solid: [does it go, what it met].
func _truck(k: Vector2i) -> Array:
	var o: Vector3 = city.origin(k)
	var way: Array = []
	for i in TRUCK_WAY.size() - 1:
		var a := Vector2(TRUCK_WAY[i][0], TRUCK_WAY[i][1])
		var b := Vector2(TRUCK_WAY[i + 1][0], TRUCK_WAY[i + 1][1])
		for n in ceili(a.distance_to(b) / 0.25):
			way.append(a.move_toward(b, n * 0.25))
	var rear: Vector2 = way[0] + Vector2(0, 3.8)
	var axles: Vector2 = way[0] + Vector2(0, 3.8 - 0.3 + 8.9)
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var met: Array = []
	var grass := 0
	for front: Vector2 in way:
		rear = front + (rear - front).normalized() * 3.8
		var ahead := (front - rear).normalized()
		var hitch := rear + ahead * 0.3
		axles = hitch + (axles - hitch).normalized() * 8.9
		var back := (hitch - axles).normalized()
		for box: Array in [[rear + ahead * 2.1, ahead, 5.8], [axles + back * 3.75, back, 12.3]]:        # (the cab from 0.8 behind its axle to 1.2 ahead of its wheels; the trailer 2.4 behind to 1 past the hitch)
			var mid := _world(k, [box[0].x, box[0].y])
			var face := _world(k, [box[1].x, box[1].y])
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = BoxShape3D.new()
			q.shape.size = Vector3(2.5, 3.0, box[2])
			q.transform = Transform3D(Basis.looking_at(Vector3(-face.x, 0, -face.y)), Vector3(o.x + mid.x, city.height(o.x + mid.x, o.z + mid.y) + 1.9, o.z + mid.y))
			for h in space.intersect_shape(q, 4):
				var hit: Node = h["collider"]
				var what := str(hit.name) if not (hit.get_parent() is Node3D) else "%s/%s" % [hit.get_parent().name, hit.name]
				if not met.has(what):
					met.append(what)
		for w: Vector2 in [front, rear, axles]:
			var dir := ahead if w != axles else back
			for side: float in [-1.1, 1.1]:
				var at := w + Vector2(-dir.y, dir.x) * side
				if at.y > -38.0 and _off_road(k, _world(k, [at.x, at.y])):
					grass += 1
	var others: Array = met.filter(func(n: String): return not n.contains("TruckGate"))
	return [others.is_empty() and met.size() >= 1 and grass == 0, "meets %s on the way to the far gate, its wheels off the road at %d places" % [met if not met.is_empty() else "nothing", grass]]


## One way driven by a real vehicle: [all the way, clean; what it did].
func _leg(k: Vector2i, plan: Array, kind: Dictionary) -> Array:
	var o: Vector3 = city.origin(k)
	var path: Array = plan.map(func(q): return _world(k, q))
	var go: Vector2 = (path[1] - path[0]).normalized()
	_me.global_position = Vector3(o.x, city.height(o.x, o.z) + 1.2, o.z)       # (inside the store)
	var start: Vector2 = path[0]
	var car: Node3D = main.spawn_entity({"id": kind["id"], "xform": Transform3D(Basis.looking_at(Vector3(-go.x, 0, -go.y)), Vector3(o.x + start.x, city.height(o.x + start.x, o.z + start.y) + 0.6, o.z + start.y))})
	car.autopilot = true
	car.can_sleep = false                    # (one that stands still a moment is put to sleep, and its pedal does nothing)
	for f in 40:
		await get_tree().physics_frame
	car.sleeping = false
	var wheels: Array = car.find_children("*", "VehicleWheel3D", true, false)
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var mask := PhysicsShapeQueryParameters3D.new()
	mask.shape = BoxShape3D.new()
	mask.shape.size = kind["box"]
	mask.exclude = [car.get_rid()]
	var secs := 0.0
	var next := 1
	var off := 0
	var where := Vector2.ZERO
	var hits: Array = []
	var pace: float = kind["pace"]
	while secs < 45.0 and next < path.size():
		var ahead := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var front := Vector2(car.global_position.x - o.x, car.global_position.z - o.z) + ahead * float(kind["axle"])
		while next < path.size() and front.distance_to(path[next]) < 2.5:
			next += 1
		if next >= path.size():
			break
		var turn := ahead.angle_to((path[next] - front).normalized())                 # (+ is to the right, seen from above with z to the south)
		var v: float = car.linear_velocity.length()
		car.in_steer = clampf(-turn / 0.72, -1.0, 1.0)
		car.in_throttle = 0.45 if v < pace - 0.3 else 0.0
		car.in_brake = 0.15 if v > pace + 0.3 else 0.0
		await get_tree().physics_frame
		secs += get_physics_process_delta_time()
		for w: Node3D in wheels:
			var at := Vector2(w.global_position.x - o.x, w.global_position.z - o.z)
			if _off_road(k, at):
				off += 1
				where = at
		mask.transform = Transform3D(car.global_basis.orthonormalized(), car.global_position + Vector3.UP * (0.2 + mask.shape.size.y * 0.5))
		for h in space.intersect_shape(mask, 4):
			if not str(h["collider"].name).begins_with("Ground") and not hits.has(str(h["collider"].name)):      # (the bus's long box dips to it as it leans)
				hits.append(str(h["collider"].name))
	var there := next >= path.size()
	car.queue_free()
	await get_tree().physics_frame
	return [there and off == 0 and hits.is_empty(), "%s in %.0f s%s, touching %s" % ["all the way" if there else "STUCK at step %d" % next, secs, ", OFF THE ROAD near %s" % where.round() if off > 0 else "", hits if not hits.is_empty() else "nothing"]]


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
