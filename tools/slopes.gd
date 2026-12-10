extends Node
## Development tool: checks that hilly land works for everything that stands or moves on it.
##     -- --host --slopes
## First the shape of the map itself (no blocks need building for that): how steep the
## streets are, that a street is level from kerb to kerb, that every room has a level
## floor of ground under it, that neighbouring blocks meet exactly. Then the real thing:
## a car left on the steepest street, a drive up it, and for each kind of block the
## steepest one on the map, with its parked cars and loose things woken up to see whether
## anything slides off, sinks in or falls through. Ends with SLOPES: PASS or FAIL.

const MapBuilder := preload("res://core/map_builder.gd")
const NPC := preload("res://core/npc.gd")
const STEEPEST_ALLOWED := 0.20        # rise over run on a street's centre line

var main: Node
var city: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	city = main.city
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:buses", 0)
	await get_tree().create_timer(1.0).timeout
	me = main.local_player()
	_shape()
	await _parked_on_the_steepest_street()
	await _down_on_the_steepest_street()
	_banks()
	await _blocks_on_slopes()
	print("SLOPES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("SLOPES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## The stretch of road with the biggest rise: [junction a (low), junction b (high), rise].
func _steepest() -> Array:
	var best: Array = [Vector2i.ZERO, Vector2i.ZERO, 0.0]
	for seg in city.road_segments():
		var rise: float = city.corner_height(seg[1]) - city.corner_height(seg[0])
		if absf(rise) > best[2]:
			best = [seg[0], seg[1], absf(rise)] if rise > 0.0 else [seg[1], seg[0], absf(rise)]
	return best


func _shape() -> void:
	var steep := _steepest()
	_say(steep[2] >= 9.0, "the steepest street rises %.1f m in one block (%s to %s)" % [steep[2], steep[0], steep[1]])
	# Every street, walked along its centre line a metre at a time.
	var worst := 0.0
	var crooked := 0.0
	var highest := -INF
	for seg in city.road_segments():
		var a: Vector3 = city.corner_pos(seg[0])
		var b: Vector3 = city.corner_pos(seg[1])
		var across := (b - a).normalized().cross(Vector3.UP)
		var last: float = city.height(a.x, a.z)
		for n in range(1, int(city.cell_size) + 1):
			var p := a.lerp(b, n / city.cell_size)
			var h: float = city.height(p.x, p.z)
			worst = maxf(worst, absf(h - last))
			last = h
			highest = maxf(highest, h)
			for side in [-6.0, 6.0]:
				crooked = maxf(crooked, absf(city.height(p.x + across.x * side, p.z + across.z * side) - h))
	_say(worst <= STEEPEST_ALLOWED, "no street is steeper than 1 in %d (steepest metre: 1 in %.1f)" % [roundi(1.0 / STEEPEST_ALLOWED), 1.0 / maxf(worst, 0.001)])
	_say(crooked < 0.01, "every street is level from kerb to kerb (worst %.3f m)" % crooked)
	_say(highest > 40.0, "the highest road is %.0f m above the sea" % highest)

	# Buildings and the ground under them.
	var rooms := 0
	var worst_floor := 0.0
	var solid := 0
	var worst_solid := 0.0
	var worst_seam := 0.0
	var rolling := 0.0
	var in_water := 0
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		var o: Vector3 = city.origin(k)
		var drawn_at := {}                   # how far above or below the ground each building's own file puts it (a water tower's foot is sunk 3 m on purpose)
		for b in cell["block"].get("buildings", []):
			drawn_at[str(b.get("id", ""))] = float(b.get("pos", [0, 0, 0])[1])
		for b in city._on_land(k).get("buildings", []):
			var pos: Array = b["pos"]
			var size: Array = b["size"]
			var floor_y: float = o.y + pos[1]
			if b.get("enterable", false) and not cell["level"]:
				rooms += 1
				# The ground mesh has a corner every 2 m, so the floor must be level a full square past the walls.
				for u in [-1.0, -0.5, 0.0, 0.5, 1.0]:
					for v in [-1.0, -0.5, 0.0, 0.5, 1.0]:
						var x: float = o.x + pos[0] + u * (size[0] * 0.5 + city.STEP)
						var z: float = o.z + pos[2] + v * (size[2] * 0.5 + city.STEP)
						worst_floor = maxf(worst_floor, absf(city.height(x, z) - floor_y))
			elif b.get("on_pad", false):
				solid += 1
				worst_solid = maxf(worst_solid, absf(city.height(o.x + pos[0], o.z + pos[2]) + (0.0 if cell["level"] else float(drawn_at.get(str(b.get("id", "")), 0.0))) - floor_y))
			if float(pos[1]) < 0.5 and floor_y < city.water_level + 0.2:
				in_water += 1
		# The four edges of the cell, worked out from this side and from the neighbour's.
		var half: float = city.cell_size * 0.5
		for n in 21:
			var t: float = -half + n * city.cell_size / 20.0
			worst_seam = maxf(worst_seam, absf(city._cell_height(k, half, t) - city._cell_height(k + Vector2i(1, 0), -half, t)))
			worst_seam = maxf(worst_seam, absf(city._cell_height(k, t, half) - city._cell_height(k + Vector2i(0, 1), t, -half)))
		if cell["rough"] > 0.0:
			# How far the middle of the block strays from a plain slope between its corners.
			for n in 40:
				var x := o.x + (n % 8 - 3.5) * 8.0
				var z := o.z + (n / 8 - 2.0) * 8.0
				var amount: float = cell["rough"]
				cell["rough"] = 0.0
				var plain: float = city._cell_height(k, x - o.x, z - o.z)
				cell["rough"] = amount
				rolling = maxf(rolling, absf(city._cell_height(k, x - o.x, z - o.z) - plain))
	_say(rooms >= 20 and worst_floor < 0.02, "%d buildings you can walk into each have level ground under and round them (worst %.3f m)" % [rooms, worst_floor])
	_say(solid >= 200 and worst_solid < 0.02, "%d solid buildings stand on the ground where they are (worst %.3f m)" % [solid, worst_solid])
	_say(in_water == 0, "no building has its feet in the sea (%d do)" % in_water)
	_say(worst_seam < 0.002, "neighbouring blocks meet exactly along every edge (worst gap %.4f m)" % worst_seam)
	_say(rolling > 1.5, "country blocks roll: up to %.1f m off a plain slope" % rolling)


## A car left with nobody in it must stay where it is, even on the steepest street; and a
## driver must be able to pull away up it.
func _parked_on_the_steepest_street() -> void:
	var steep := _steepest()
	var low: Vector3 = city.corner_pos(steep[0])
	var high: Vector3 = city.corner_pos(steep[1])
	var up_hill := ((high - low) * Vector3(1, 0, 1)).normalized()
	var at: Vector3 = low.lerp(high, 0.45) + up_hill.cross(Vector3.UP) * city.LANE
	me.position = city.ground(Vector3(at.x, 1.0, at.z) + up_hill.cross(Vector3.UP) * 6.0)
	city.refresh()
	await get_tree().create_timer(1.5).timeout
	var slope: Vector3 = city.normal(at.x, at.z)
	var basis := Basis(Quaternion(Vector3.UP, slope)) * Basis.looking_at(-up_hill, Vector3.UP)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(basis, city.ground(Vector3(at.x, 0.5, at.z))), "transient": true})
	await get_tree().create_timer(4.0).timeout
	var moved: float = ((car.global_position - at) * Vector3(1, 0, 1)).length()
	_say(moved < 0.6, "a car left on the steepest street stays put (slope 1 in %.1f; it moved %.2f m in 4 s)" % [1.0 / maxf(tan(acos(slope.y)), 0.001), moved])
	me.pending_vehicle = car
	car.request_enter()
	await get_tree().create_timer(0.5).timeout
	var from: Vector3 = car.global_position
	me.auto_drive = Vector3(1.0, 0.0, 0.0)
	await get_tree().create_timer(5.0).timeout
	var climbed: float = (car.global_position - from).dot(up_hill)
	var speed: float = car.linear_velocity.length()
	_say(climbed > 25.0, "a driver pulls away up it: %.0f m in 5 s, doing %.0f km/h" % [climbed, speed * 3.6])
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await get_tree().create_timer(3.0).timeout
	_say(car.linear_velocity.length() < 0.5, "and the brakes hold it there (%.2f m/s)" % car.linear_velocity.length())
	me.auto_drive = null
	car.request_exit()
	await get_tree().create_timer(0.5).timeout
	car.queue_free()


## Someone thrown down on the steepest street (as a driver put out of a car is), sent
## downhill at a jog, must come to rest and get up; and a body must lie where it fell.
func _down_on_the_steepest_street() -> void:
	var steep := _steepest()
	var low: Vector3 = city.corner_pos(steep[0])
	var high: Vector3 = city.corner_pos(steep[1])
	var up_hill := ((high - low) * Vector3(1, 0, 1)).normalized()
	var side := up_hill.cross(Vector3.UP)
	var at: Vector3 = low.lerp(high, 0.55) + side * city.LANE
	me.position = city.ground(Vector3(at.x, 1.0, at.z) + side * 6.0)
	city.refresh()
	await get_tree().create_timer(1.5).timeout
	var slope: Vector3 = city.normal(at.x, at.z)
	var people: Array = []
	for i in 2:
		var where: Vector3 = city.ground(Vector3(at.x, 1.0, at.z) + side * (i * 2.0))
		people.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), where), "path": [where + Vector3(0, 0, 0.2)], "transient": true}))
	await get_tree().create_timer(0.5).timeout
	var from: Array = people.map(func(p): return p.global_position)
	people[0].flees = false                 # (so "where it got up" is where it came to rest)
	people[0].thrown(at + up_hill * 5.0, -up_hill * 3.5)
	people[1].hurt(1000.0, 0, {})
	people[1].linear_velocity = -up_hill * 3.5
	var up_at := -1.0
	var slid_up := 0.0
	var went_down := false
	var t := 0.0
	while t < 10.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if is_instance_valid(people[0]) and people[0].limp:
			went_down = true
		if went_down and up_at < 0.0 and is_instance_valid(people[0]) and not people[0].limp:
			up_at = t
			slid_up = ((people[0].global_position - from[0]) * Vector3(1, 0, 1)).length()
	var slid_now: float = ((people[0].global_position - from[0]) * Vector3(1, 0, 1)).length() if is_instance_valid(people[0]) else -1.0
	var body_slid: float = ((people[1].global_position - from[1]) * Vector3(1, 0, 1)).length() if is_instance_valid(people[1]) else -1.0
	var body_speed: float = people[1].linear_velocity.length() if is_instance_valid(people[1]) else -1.0
	_say(up_at > 0.0 and up_at < 6.0 and slid_up < 8.0, "someone thrown down on the steepest street, going downhill at 3.5 m/s (slope 1 in %.1f), comes to rest and gets up: up after %.1f s, %.1f m from where they went down (after 10 s: %.1f m)" % [
		1.0 / maxf(tan(acos(slope.y)), 0.001), up_at, slid_up, slid_now])
	_say(body_slid >= 0.0 and body_slid < 8.0 and body_speed < 0.2, "a body sent down the same slope at 3.5 m/s lies where it comes to rest: %.1f m on, moving at %.2f m/s after 10 s" % [body_slid, body_speed])
	for p in people:
		if is_instance_valid(p):
			p.queue_free()


## Over the whole map: nothing a block places is left standing on a bank (the edge of a
## building's level patch), where it would tip over and tumble.
func _banks() -> void:
	var placed := 0
	var moved := 0
	var left: Array = []
	var furthest := 0.0
	var cars_out := 0
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		if cell["level"]:
			continue
		var o: Vector3 = city.origin(k)
		for data in city.MapBuilder.entities(city._on_land(k)):
			placed += 1
			var at: Vector3 = data["xform"].origin + o
			var steep: float = city.PARK_STEEP if Mods.defs.get(str(data.get("id", "")), {}).get("kind") == "vehicle" else city.STAND_STEEP     # (a parked car: no steeper than the steepest street; item 306)
			if city.fall_at(at.x, at.z) <= steep:
				continue
			var spot: Vector2 = city.off_the_bank(k, at.x, at.z, steep)
			moved += 1
			furthest = maxf(furthest, spot.distance_to(Vector2(at.x, at.z)))
			if city.fall_at(spot.x, spot.y) > steep and steep == city.PARK_STEEP:
				cars_out += 1         # (core/city.gd _list_things leaves such a car out)
			elif city.fall_at(spot.x, spot.y) > steep:
				left.append("%s in %s %s (falls %.2f in 1 m)" % [data.get("id", "?"), cell["block_id"], k, city.fall_at(spot.x, spot.y)])
	_say(left.is_empty(), "nothing a block places is stood on a bank: of %d things on sloping blocks, %d were drawn on one and are stood on gentler ground nearby (the furthest moved %.1f m); %d parked cars with no gentle ground near are left out; %d could not be%s" % [
		placed, moved, furthest, cars_out, left.size(), "" if left.is_empty() else ": " + "; ".join(left.slice(0, 14))])


## For each kind of block, the one standing on the steepest ground: wake everything in it
## and see that nothing slides away, sinks in or drops through.
func _blocks_on_slopes() -> void:
	var steepest: Dictionary = {}          # block id -> [cell, rise across it]
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		if cell["level"] or cell["block"].get("entities", []).is_empty():
			continue
		var hs: Array = []
		for c in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			hs.append(city.corner_height(c))
		var rise: float = hs.max() - hs.min()
		if not steepest.has(cell["block_id"]) or rise > steepest[cell["block_id"]][1]:
			steepest[cell["block_id"]] = [k, rise]
	for id in steepest:
		var k: Vector2i = steepest[id][0]
		var o: Vector3 = city.origin(k)
		me.position = city.ground(Vector3(o.x, 30.0, o.z))
		me.velocity = Vector3.ZERO
		city.refresh()
		await get_tree().create_timer(1.0).timeout
		# Item 306: the player can die here and come back far off, and then the block is never run at all (at
		# 8cbe993 base:bungalows "passed" so, its ball and cars unmoved); put them back and say if it fails.
		for again in 3:
			if me.global_position.distance_to(Vector3(o.x, me.global_position.y, o.z)) < 30.0:
				break
			me.position = city.ground(Vector3(o.x, 30.0, o.z))
			me.velocity = Vector3.ZERO
			city.refresh()
			await get_tree().create_timer(1.0).timeout
		var away: float = me.global_position.distance_to(Vector3(o.x, me.global_position.y, o.z))
		if away > 30.0:
			_say(false, "%s (cell %s): the player could not be kept there (%.0f m off), so it was never run" % [id, k, away])
			continue
		var things: Array = []
		# A car or bus the traffic drives is not a loose thing: since item 291 one a player can see is never
		# taken away, so the bus service's bus drives on through these blocks (item 306).
		var driven: Array = []
		var ambient: Node = Hooks.get_node_or_null("base_ambient")
		if ambient != null:
			for c in ambient.cars:
				if is_instance_valid(c["node"]):
					driven.append(c["node"])
		for e in main.entities.get_children():
			# Nor is someone alive and on their feet: a guard put at the police station's yard (item 303) walks
			# to his post and turns to face it, which is going about his business, not sliding (item 388; red
			# since item 387 stood him on his feet). A body still counts, and people on a slope have their own
			# check above. `--slopes-break` counts them again: then this must FAIL.
			if e is RigidBody3D and e.get_script() == NPC and not e.dead and e.knocked <= 0.0 and not OS.get_cmdline_user_args().has("--slopes-break"):
				continue
			if e is RigidBody3D and city.cell_of(e.position) == k and not e.freeze and not driven.has(e):
				things.append([e, e.position])
				e.sleeping = false
		await get_tree().create_timer(4.0).timeout
		var slid := 0
		var sunk := 0
		var worst := 0.0
		var what := ""
		for t in things:
			if not is_instance_valid(t[0]):
				continue
			var e: RigidBody3D = t[0]
			var round_thing: bool = str(e.get_meta("data", {}).get("id", "")).contains("ball")
			var moved: float = e.position.distance_to(t[1])
			if e.position.y < city.surface(e.position.x, e.position.z) - 0.3:
				sunk += 1
				what = e.name
			elif not round_thing and (moved > 4.0 or e.linear_velocity.length() > 0.3):
				slid += 1               # a barrel may tip and settle a little way down; it must not keep going
				what = e.name
			if not round_thing:
				worst = maxf(worst, moved)
			if moved > 1.0 or what == e.name:     # (one counted as slid is always told: item 388 had sedan24 at 0.90 m and no word where)
				var s0: Vector3 = t[1]
				var fall := Vector2(city.surface(s0.x + 1.0, s0.z) - city.surface(s0.x - 1.0, s0.z), city.surface(s0.x, s0.z + 1.0) - city.surface(s0.x, s0.z - 1.0)).length() * 0.5
				print("SLOPES moved: %s in %s went %.2f m from %s to %s (ground there falls %.2f m in 1 m; its ground now %.2f, itself %.2f; speed %.2f; tilt %.0f deg)" % [e.name, id, moved, s0 - o, e.position - o, fall, city.surface(e.position.x, e.position.z), e.position.y, e.linear_velocity.length(), rad_to_deg(e.global_basis.y.angle_to(Vector3.UP))])
		_say(slid == 0 and sunk == 0, "%s on a %.0f m slope (cell %s): %d loose things woken, %d slid away, %d sank; the most any moved was %.2f m%s" % [id, steepest[id][1], k, things.size(), slid, sunk, worst, "" if what == "" else " (e.g. %s)" % what])
