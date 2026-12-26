extends Node
## Check: boats on Wend County's Wend (tools/make_nw_river_and_rural.py; docs/towns/nw_spec.md), in the real game.
##   B0 the channel's middle is 4 m deep or more from end to end (away from the mill's dam);
##   B1 at the two launches built here and at Tolvermill's, the water off the landing is 4 m deep, a motorboat
##      floats at it, and the ramp walks from the quay down under the water;
##   B2 the county roads' bridges over the Wend stand 4.5 m or more over the water, and a boat is driven under row_-3_1;
##   B3 at three homesteads' docks the deck is 1 m or less over the water, the water beside it is 4 m deep, and a
##      swimmer climbs out onto it.
## The host drives; a guest (--join) looks at the same places and counts the boats it is shown.
##     godot --headless --path . tools/nw_boating.tscn -- --solo --map=base:region
##     ... -- --host --map=base:region --nwguest       and  ... -- --join=127.0.0.1 --map=base:region
## Ends with NW_BOATING: PASS or FAIL (the guest: NW_BOATING guest: ...). To see it fail: --break=lowbridge (a beam
## under row_-3_1), --break=highdock (a slab over the first dock), --break=dryramp (a shelf over the first ramp's foot).

const DOCKS := ["nw_rural_86_84", "nw_rural_52_58", "nw_rural_34_41"]
const LAUNCHES := ["nw_rural_79_79", "nw_rural_45_49"]
const BRIDGES := ["row_-3_1", "col_-3_1", "col_-2_1", "col_-6_1", "mill_town_bridge"]
const ROUTES := "res://tools/nw_rural_routes.json"
const FIXED := 1
const MILL := Vector2(-6400, -6700)

var main: Node
var city: Node
var me: Node3D
var failed := 0
var broke := ""
var guest := false
var routes: Dictionary
var map: Dictionary


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--join"):
			guest = true
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("NW_BOATING %s%s: %s" % ["guest " if guest else "", "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _v(a: Array) -> Vector2:
	return Vector2(a[0], a[1])


func _water(p: Vector2) -> float:
	return city.water_at(p.x, p.y)


func _depth(p: Vector2) -> float:
	return _water(p) - float(city.height(p.x, p.y))


func _cast(from: Vector3, to: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(from, to, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else INF


func _block(at: Vector3, size: Vector3, yaw := 0.0) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_position = at
	b.rotation.y = yaw


## The squares round a place kept built.
func _there(k: Vector2i) -> bool:
	city.extra_anchors = [city.origin(k)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 120000 and not (city.is_loaded(k) and (guest or city.is_live(k))):      # (a far square is never live on a guest)
		await get_tree().process_frame
	await _wait(2.0)
	return city.is_loaded(k)


func _square(p: Vector2) -> Vector2i:
	return Vector2i(roundi(p.x / 100.0), roundi(p.y / 100.0))


func _boats(near: Vector2, within: float) -> Array:
	var out: Array = []
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if not v.boat.is_empty() and Vector2(v.global_position.x, v.global_position.z).distance_to(near) < within:
			out.append(v)
	return out


func _river() -> Array:
	var out: Array = []
	for r: Dictionary in map["rivers"]:
		if r["name"] == "main":
			for p: Array in r["run"]:
				out.append(_v(p))
	return out


func _channel() -> void:
	var run := _river()
	var shallow: Array = []
	var looked := 0
	var least := INF
	for i in run.size() - 1:
		var n := int((run[i] as Vector2).distance_to(run[i + 1]) / 10.0) + 1
		for k in n:
			var p: Vector2 = (run[i] as Vector2).lerp(run[i + 1], float(k) / n)
			if p.x >= -2460.0 or p.distance_to(MILL) < (340.0 if p.x < MILL.x else 190.0):
				continue
			looked += 1
			var d := _depth(p)
			least = minf(least, d)
			if d < 3.99:
				shallow.append("(%.0f, %.0f) %.1f m" % [p.x, p.y, d])
	_say(shallow.is_empty() and looked > 500, "B0 the channel is %.2f m deep or more at %d places%s" % [least, looked, "" if shallow.is_empty() else "; shallow at %s" % ", ".join(shallow.slice(0, 5))])


## Down a ramp: the floor every 0.4 m from the top towards the foot. [highest step, how far with no floor, last height]
func _ramp(top: Vector2, foot: Vector2) -> Array:
	var y := float((main.ground(Vector3(top.x, 0, top.y)) as Vector3).y)
	var step := 0.0
	var none := 0.0
	var n := int(top.distance_to(foot) / 0.4)
	for i in n + 1:
		var p := top.lerp(foot, float(i) / n)
		var f := _cast(Vector3(p.x, y + 1.0, p.y), Vector3(p.x, y - 1.5, p.y))
		if f == INF:
			none += 0.4
			continue
		step = maxf(step, absf(f - y))
		y = f
	return [step, none, y]


func _launch(name: String, first: bool) -> void:
	var r: Dictionary = routes[name]
	var k := Vector2i(int(r["at"][0]), int(r["at"][1]))
	if not await _there(k):
		_say(false, "B1 %s was not built" % name)
		return
	var top := _v(r["ramp"]["top"])
	var foot := _v(r["ramp"]["bottom"])
	var out := _v(r["dock"]["out"])
	if broke == "dryramp" and first:
		var mid := top.lerp(foot, 0.75)
		var dir := (foot - top).normalized()
		_block(Vector3(mid.x, 0.15, mid.y), Vector3(6.0, 0.3, 9.0), atan2(dir.x, dir.y))
		await get_tree().physics_frame
		await get_tree().physics_frame
	var deep := _depth(out)
	var w := _ramp(top, foot)
	_say(deep >= 4.0 and w[0] <= 0.3 and w[1] <= 0.0 and w[2] - _water(foot) < -0.4,
		"B1 %s: %.2f m of water off the landing; the ramp's highest step %.2f m, %.1f m with no floor, its foot %.2f m over the water" % [name, deep, w[0], w[1], w[2] - _water(foot)])
	await _wait(3.0)
	var boats := _boats(out, 30.0)
	var waited := 0.0
	while guest and boats.size() < 2 and waited < 420.0:      # (the host shows them once it holds the landings, after its own run)
		await _wait(2.0)
		waited += 2.0
		boats = _boats(out, 30.0)
	var wrong := boats.filter(func(v): return absf((v as Node3D).global_position.y - _water(out)) > 0.9)
	_say(boats.size() >= 2 and wrong.is_empty(), "B1 %s: %d motorboats afloat at the landing" % [name, boats.size()])


func _tolvermill() -> void:
	if not await _there(Vector2i(-65, -66)):
		_say(false, "B1 Tolvermill's launch was not built")
		return
	await _wait(3.0)
	var at := Vector2(-6482, -6556)
	var boats := _boats(at, 30.0)
	var waited := 0.0
	while guest and boats.size() < 3 and waited < 420.0:
		await _wait(2.0)
		waited += 2.0
		boats = _boats(at, 30.0)
	_say(_depth(at) >= 4.0 and boats.size() >= 3, "B1 Tolvermill's launch: %.2f m of water, %d boats afloat" % [_depth(at), boats.size()])


func _bridge(name: String) -> void:
	var run: Array = []
	for w: Dictionary in map["ways"]:
		if w["name"] == name:
			run = w["run"]
	# where the road crosses the river's middle
	var cross := Vector2.INF
	var along := Vector2.RIGHT
	var river := _river()
	for i in run.size() - 1:
		var a := _v(run[i])
		var b := _v(run[i + 1])
		for j in river.size() - 1:
			var hit: Variant = Geometry2D.segment_intersects_segment(a, b, river[j], river[j + 1])
			if hit != null and cross == Vector2.INF:
				cross = hit
				along = (b - a).normalized()
	if cross == Vector2.INF or not await _there(_square(cross)):
		_say(false, "B2 %s does not cross the Wend, or its square was not built" % name)
		return
	if broke == "lowbridge" and name == "row_-3_1":
		_block(Vector3(cross.x, _water(cross) + 3.6, cross.y), Vector3(6.0, 0.3, 14.0))
		await get_tree().physics_frame
		await get_tree().physics_frame
	var room := INF
	var decks := 0
	for i in range(-12, 13):
		var p := cross + along * (i * 2.0)
		var y := _water(p)
		var hit := _cast(Vector3(p.x, y + 0.3, p.y), Vector3(p.x, y + 14.0, p.y))
		if hit < INF:
			decks += 1
			room = minf(room, hit - y)
	_say(decks > 0 and room >= 4.5, "B2 %s: %.2f m clear over the water at (%.0f, %.0f) (%d of 25 places under the deck)" % [name, room, cross.x, cross.y, decks])
	if name == "row_-3_1" and not guest:
		await _under(cross)


func _under(cross: Vector2) -> void:
	var river := _river()
	var dir := Vector2.ZERO
	var best := INF
	for j in river.size() - 1:
		var d := Geometry2D.get_closest_point_to_segment(cross, river[j], river[j + 1]).distance_to(cross)
		if d < best:
			best = d
			dir = ((river[j + 1] as Vector2) - (river[j] as Vector2)).normalized()
	# between the bridge's piers: the first line, out from the middle, that nothing stands in
	var from := cross - dir * 45.0
	var side := Vector2(-dir.y, dir.x)
	for off: float in [0.0, 5.0, -5.0, 10.0, -10.0, 15.0, -15.0, 20.0, -20.0]:
		var a := cross - dir * 45.0 + side * off
		var open := true
		for beside: float in [-1.6, 0.0, 1.6]:
			var p := a + side * beside
			var y := _water(cross) + 0.5
			var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, y, p.y), Vector3(p.x + dir.x * 80.0, y, p.y + dir.y * 80.0), FIXED)
			open = open and main.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
		if open:
			from = a
			break
	var made: Array = []
	var hook := func(info: Dictionary) -> void: made.append(info["entity"])
	Hooks.on("entity_spawned", hook)
	var face := Vector3(dir.x, 0, dir.y)
	main.spawn_entity({"id": "base:motorboat", "xform": Transform3D(Basis.looking_at(-face, Vector3.UP), Vector3(from.x, _water(from) + 0.3, from.y)), "transient": true})
	await _wait(2.0)
	var v: Node3D = made.back() if not made.is_empty() else null
	if v == null:
		_say(false, "B2 no boat could be put on the water above row_-3_1")
		return
	me.velocity = Vector3.ZERO
	me.global_position = v.to_global(Vector3(-2.4, 0.6, 0.0))
	await _wait(0.5)
	me._use()
	await _wait(0.8)
	me.auto_drive = Vector3(1, 0, 0)
	var far := -INF
	for i in 60 * 14:
		await get_tree().physics_frame
		far = maxf(far, (Vector2(v.global_position.x, v.global_position.z) - cross).dot(dir))
		if far > 30.0:
			break
	me.auto_drive = Vector3.ZERO
	_say(me.vehicle == v and far > 30.0, "B2 a motorboat driven under row_-3_1 gets %.0f m past it" % far)
	me.auto_drive = null
	me._use()
	await _wait(1.0)


func _dock(name: String, first: bool) -> void:
	var r: Dictionary = routes[name]
	var k := Vector2i(int(r["at"][0]), int(r["at"][1]))
	if not await _there(k):
		_say(false, "B3 %s was not built" % name)
		return
	var end := _v(r["dock"]["end"])
	var out := _v(r["dock"]["out"])
	var land := (end - out).normalized()
	var on := out + land * 1.4
	var y := _water(out)
	if broke == "highdock" and first:
		_block(Vector3(on.x, y + 1.3, on.y), Vector3(3.0, 0.3, 3.0), atan2(land.x, land.y))
		await get_tree().physics_frame
		await get_tree().physics_frame
	var deck := _cast(Vector3(on.x, y + 3.0, on.y), Vector3(on.x, y - 1.0, on.y)) - y
	var deep := _depth(out - land * 2.0)
	_say(deck > 0.2 and deck <= 1.0 and deep >= 4.0, "B3 %s: the dock's deck %.2f m over %.1f m of water" % [name, deck, deep])
	if guest:
		return
	# swimming at it from either side, at the water-entry steps: walking on, then the jump that climbs
	var side := Vector2(-land.y, land.x)
	var swam := false
	var climbed := false
	var up := -INF
	var how := ""
	for spot: Array in [[on - side * 3.0, side], [on - side * 3.0 + land * 0.6, side], [on + side * 2.4, -side], [out - land * 1.3, land]]:
		var p: Vector2 = spot[0]
		var face: Vector2 = spot[1]
		me.velocity = Vector3.ZERO
		me.global_position = Vector3(p.x, y - 1.0, p.y)
		me.rotation.y = atan2(-face.x, -face.y)
		await _wait(1.5)
		if str(me.stance) != "swim":
			continue
		swam = true
		me.auto_move = true
		await _wait(3.0)
		me.auto_move = false
		await _wait(0.5)
		up = me.global_position.y - y
		how = "walking up the steps"
		if str(me.stance) == "swim" or up < 0.4:
			how = "the jump from the water"
			if me.try_climb():
				await _wait(2.0)
				up = me.global_position.y - y
		if up > 0.4:
			climbed = true
			break
	_say(swam and climbed and up <= 1.15, "B3 %s: a swimmer (%s) gets out: %s, standing %.2f m over the water" % [name, "swimming" if swam else "not swimming", how if climbed else "no", up])


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		if not guest:
			Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	map = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	routes = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	_channel()
	await _tolvermill()
	for i in LAUNCHES.size():
		await _launch(LAUNCHES[i], i == 0)
	for name: String in BRIDGES:
		await _bridge(name)
	for i in DOCKS.size():
		await _dock(DOCKS[i], i == 0)
	print("NW_BOATING%s: %s" % [" guest" if guest else "", "PASS" if failed == 0 else "FAIL (%d)" % failed])
	if not guest and "--nwguest" in OS.get_cmdline_user_args():     # (the guest looks at squares this machine keeps)
		var began := Time.get_ticks_msec()
		var seen := false
		var held: Array = [city.origin(Vector2i(-65, -66))]       # (the three landings kept built while the guest counts their boats)
		for n: String in LAUNCHES:
			held.append(city.origin(Vector2i(int(routes[n]["at"][0]), int(routes[n]["at"][1]))))
		city.extra_anchors = held
		city.refresh(false, false)
		while Time.get_ticks_msec() - began < 600000 and not (seen and multiplayer.get_peers().is_empty()):
			seen = seen or not multiplayer.get_peers().is_empty()
			await _wait(1.0)
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
