extends Node
## Development tool: open country. A map may be far bigger than its blocks: every square of
## its "extent" that it lists no block for is open country, which costs nothing until
## somebody is near it (core/city.gd, cell_at()).
##     -- --host --country        (needs no window; about a minute and a half)
## It runs on a map of its own, made here and not in any file: 200 by 208 squares (20 km
## by 20.8 km) of hills, lakes and a river, with a town of 36 blocks in the middle. It
## checks that the city keeps an entry for almost none of those 41,600 squares, that the
## land is the same shape whenever it is asked about, that ground far from any block is
## built and solid when somebody is there and gone when they leave, that a thing left out
## there is kept, that the ground keeps up with something crossing it at 60 m/s, and what
## all of that costs. It ends with COUNTRY: PASS or COUNTRY: FAIL.

const WEST := -100
const NORTH := -104
const EAST := 99
const SOUTH := 103
const TOWN := ["HHSSHH", "HPSSOH", "SSCKSS", "SSEASS", "HOSSPH", "HHSSHH"]      # in the base map's own legend
const VERDICTS := 15
const ROUGH := 2.5     # how far open country rolls from the map's own heights (its "rough")
const BUILT_REACH := 700.0   # ground is built and solid to 800 m; the rays stay well inside that


var main: Node
var me: Node3D
var city: Node
var failed: Array = []
var said := 0


## The map this tool runs on, made from the game's own (for its colours, legend and street furniture).
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = base.duplicate(true)
	for key in ["roads", "main_roads", "waters", "cells"]:
		m.erase(key)
	m["name"] = "Open country (the country tool's own map)"
	m["extent"] = [WEST, NORTH, EAST, SOUTH]
	m["country"] = {
		"name": "Open country", "rough": ROUGH, "ground_color": "#6f7d45", "verge_color": "#66783f",
		"scatter": [{"kind": "tree", "count": 4, "area": [-44, -44, 44, 44], "gap": 9, "height": [7, 12], "seed": 3}],
	}
	m["grid"] = {"origin": [-3, -3], "rows": TOWN}
	m["spawn"] = [-50, 1, -50]
	var rows: Array = []
	for j in range(NORTH, SOUTH + 2):
		var row: Array = []
		for i in range(WEST, EAST + 2):
			row.append(snappedf(corner(i, j), 0.01))
		rows.append(row)
	m["heights"] = {"origin": [WEST, NORTH], "rows": rows}
	return m


## How high the made-up land is at a corner of the squares: rolling hills with lakes in
## the hollows, a river down the east, level under the town, and falling to the seabed
## over the last three squares before the map's edge.
static func corner(i: int, j: int) -> float:
	var h := 9.0 + 9.0 * sin(i * 0.21) * cos(j * 0.17) + 6.0 * sin(i * 0.05 + j * 0.07)
	if absf(i - 34.0 - 6.0 * sin(j * 0.1)) < 1.5:
		h = -3.0                                    # the river
	var town := maxf(absf(i - 0.5), absf(j - 0.5))  # squares from the middle of the town
	h = lerpf(8.0, h, clampf((town - 4.0) / 4.0, 0.0, 1.0))
	var edge := minf(minf(i - WEST, EAST + 1 - i), minf(j - NORTH, SOUTH + 1 - j))
	return lerpf(-6.0, h, clampf(edge / 3.0, 0.0, 1.0))


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Engine.max_fps = 60                              # (with no window the game would otherwise turn as fast as it can, and build faster than a player's machine does)
	await get_tree().create_timer(2.0).timeout
	await _settled(40.0)
	var squares := (EAST - WEST + 1) * (SOUTH - NORTH + 1)
	var bodies_town := _bodies()
	var built_town: int = city.loaded_count()

	# 1. The map is big and the city's table is not.
	var open0: int = city.open_count()
	_verdict("the table", city.has_country and city.lo == Vector2i(WEST, NORTH) and city.hi == Vector2i(EAST, SOUTH) and city.cells.size() == 36 and open0 < 900 and city._up.size() == built_town,
		"%d squares in the map; %d listed blocks; %d squares of country with an entry, %d built; view %.0f m; far sheet of %d squares made in %d ms" % [
			squares, city.cells.size(), open0, built_town - 36 if built_town >= 36 else built_town, city.shell_within, int(city.stats.get("far_country_squares", 0)), int(city.stats.get("far_country_ms", -1))])

	# 2. The land is the same shape whenever it is asked about, made or not, and has no step
	#    where one square meets the next.
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261205
	var places: Array = []
	for n in 400:
		places.append(Vector2(rng.randf_range(WEST * 100.0, EAST * 100.0), rng.randf_range(NORTH * 100.0, SOUTH * 100.0)))
	var first: Array = places.map(func(p): return city.height(p.x, p.y))
	var surf: Array = places.map(func(p): return city.surface(p.x, p.y))
	var open_asked: int = city.open_count()
	city.refresh(false, false)
	var open_after: int = city.open_count()
	var same := 0
	for n in places.size():
		if is_equal_approx(city.height(places[n].x, places[n].y), first[n]) and is_equal_approx(city.surface(places[n].x, places[n].y), surf[n]):
			same += 1
	var worst_step := 0.0
	var off_land := 0.0
	var off_at := Vector2i.ZERO
	var rolling := 0       # corners where the ground rolls off the map's number (it should, by up to ROUGH)
	for n in 300:
		var i := rng.randi_range(WEST + 4, EAST - 4)
		var j := rng.randi_range(NORTH + 4, SOUTH - 4)
		var along := rng.randf_range(-45.0, 45.0)
		var edge_x := (i + 0.5) * 100.0
		worst_step = maxf(worst_step, absf(city.height(edge_x - 0.005, j * 100.0 + along) - city.height(edge_x + 0.005, j * 100.0 + along)))
		var edge_z := (j + 0.5) * 100.0
		worst_step = maxf(worst_step, absf(city.height(i * 100.0 + along, edge_z - 0.005) - city.height(i * 100.0 + along, edge_z + 0.005)))
		# and at a corner the land is the map's own number
		var off_here := absf(city.height((i - 0.5) * 100.0, (j - 0.5) * 100.0) - corner(i, j))
		if off_here > 0.02:
			rolling += 1
		if off_here > off_land:
			off_land = off_here
			off_at = Vector2i(i, j)
	# the town's edge: a block on one side, country on the other
	for n in 60:
		var along := rng.randf_range(-45.0, 45.0)
		worst_step = maxf(worst_step, absf(city.height(-350.0 - 0.005, along) - city.height(-350.0 + 0.005, along)))
	city.refresh(false, false)
	_verdict("the land", same == places.size() and open_asked > open0 + 300 and open_after <= open0 + 40 and worst_step < 0.02 and off_land <= ROUGH + 0.02 and rolling > 100,
		"%d of %d places the same height and surface after their squares were forgotten (%d entries while asked, %d after); the biggest step across an edge %.3f m; at a corner at most %.3f m from the map's number (country rolls by up to %.1f m; %d of 300 corners roll; worst at %s)" % [
			same, places.size(), open_asked, open_after, worst_step, off_land, ROUGH, rolling, off_at])

	# 3. Past the map, and under water.
	var out := Vector2i(EAST + 40, 0)
	var lake := _a_lake()
	_verdict("the edges", not city.in_map(out) and city.cell_at(out) == null and city.solid_at(Vector3(out.x * 100.0, 0, 0)) and is_equal_approx(city.origin(out).y, city.seabed)
			and city.in_map(Vector2i(EAST, SOUTH)) and not city.in_map(Vector2i(EAST + 1, SOUTH)) and lake != Vector2i(9999, 9999),
		"past the edge: no square, the seabed; the last square of the extent is in; a lake at %s, its bed %.1f m" % [lake, city.height(lake.x * 100.0, lake.y * 100.0)])

	# 4. Nobody near: no ground. Somebody near: ground, solid, the shape the land says.
	var far_place := Vector3(6020.0, 0.0, 7040.0)
	var k_far: Vector2i = city.cell_of(far_place)
	var before_solid: bool = city.solid_at(far_place)
	var before_hit := _ray(far_place.x, far_place.z)
	city.extra_anchors.append(far_place)
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while not city.solid_at(far_place) and Time.get_ticks_msec() - began < 20000:
		await get_tree().physics_frame
	var solid_ms := Time.get_ticks_msec() - began
	await _settled(90.0)
	var built_ms := Time.get_ticks_msec() - began
	var grid := _ray_grid(far_place, 600.0, 43.0, BUILT_REACH)
	var per_square := _bodies_under(k_far)
	var built_far: int = city.loaded_count() - built_town
	var bodies_far := _bodies() - bodies_town
	var mask_on := _mask(k_far)
	_verdict("ground out there", not before_solid and before_hit.is_empty() and solid_ms < 3000 and grid[1] == 0 and grid[2] < 0.03 and grid[0] > 500 and city.is_live(k_far) and mask_on,
		"before: nothing to stand on; with somebody there, ground under them in %d ms and %d squares built in %.1f s; %d rays down over 1.2 km: %d found nothing (the first at %s), the worst %.3f m from the land's own height" % [
			solid_ms, built_far, built_ms / 1000.0, grid[0], grid[1], grid[3], grid[2]])
	_verdict("what it costs", per_square <= 6 and bodies_far < built_far * 6,
		"%d solid bodies in one square of country with its 4 trees; %d in all %d squares built out there (a block of the town: about %d)" % [
			per_square, bodies_far, built_far, bodies_town / maxi(built_town, 1)])

	# 5. The lake: its bed is built under the water like any ground.
	city.extra_anchors.append(Vector3(lake.x * 100.0, 0.0, lake.y * 100.0))
	city.refresh(false, false)
	await _settled(90.0)
	var bed := _ray(lake.x * 100.0 + 3.0, lake.y * 100.0 + 3.0)
	var bed_y: float = bed.get("position", Vector3(0, 99, 0)).y
	_verdict("under water", not bed.is_empty() and bed_y < city.water_level and absf(bed_y - city.surface(lake.x * 100.0 + 3.0, lake.y * 100.0 + 3.0)) < 0.03,
		"the lake's bed is solid at %.2f m, under water at %.1f" % [bed_y, city.water_level])
	city.extra_anchors.remove_at(1)

	# 6. A thing left out there is kept, though everything round it is forgotten.
	var crate_at := Vector3(far_place.x + 6.0, 0.0, far_place.z - 4.0)
	var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis.IDENTITY, city.ground(Vector3(crate_at.x, 0.6, crate_at.z)))})
	await get_tree().create_timer(2.0).timeout
	var rested: Vector3 = crate.global_position if is_instance_valid(crate) else Vector3.ZERO
	city.extra_anchors.clear()
	city.refresh(false, false)
	began = Time.get_ticks_msec()
	while (city.loaded_count() > built_town or _open_loose() > open0 + 40 or _bodies() > bodies_town + 2) and Time.get_ticks_msec() - began < 20000:
		await get_tree().create_timer(0.25).timeout
	var kept = city._have(k_far)
	var stash := (kept["stash"] as Array).size() if kept != null else -1
	var open_left: int = _open_loose()
	var mask_off := not _mask(k_far)
	var gone_hit := _ray(far_place.x, far_place.z)
	_verdict("gone again", city.loaded_count() == built_town and open_left <= open0 + 40 and mask_off and gone_hit.is_empty() and _bodies() <= bodies_town + 2,
		"with nobody there: %d squares built (the town's %d), %d entries of country not kept in memory (%d at the start), %d bodies (%d at the start), nothing solid out there" % [
			city.loaded_count(), built_town, open_left, open0, _bodies(), bodies_town])
	city.extra_anchors.append(far_place)
	city.refresh(false, false)
	began = Time.get_ticks_msec()
	while not city.is_live(k_far) and Time.get_ticks_msec() - began < 30000:
		await get_tree().physics_frame
	await get_tree().create_timer(1.5).timeout
	var back: Node3D = null
	for e in main.entities.get_children():
		if e is Node3D and str(e.get_meta("data", {}).get("id", "")) == "base:crate" and e.global_position.distance_to(rested) < 1.0:
			back = e
	_verdict("left out there", stash == 1 and back != null,
		"a crate left at %s was put away with its square (%d thing kept) and is back %.2f m from where it lay" % [
			rested.round(), stash, back.global_position.distance_to(rested) if back != null else -1.0])

	# 7. What looking after the map costs, four times a second.
	await _settled(60.0)
	var looked := 0
	began = Time.get_ticks_usec()
	for n in 200:
		city.refresh(false, false)
	var each := (Time.get_ticks_usec() - began) / 200.0
	looked = int(city.stats.get("looked_at", 0))
	_verdict("the round", looked < 1200 and each < 4000.0,
		"refresh() looks at %d of the map's %d squares and takes %.0f millionths of a second (two places a player's reach apart)" % [looked, squares, each])
	# 7b. ...and the squares it leaves out (since item 50 it looks at each disc row by row, not
	# at the whole box round it) are ones it has nothing to do on: none built, none within
	# SHELL_KEEP of a disc, none near enough an anchor to be built at once.
	city.keep_look = true
	city.refresh(false, false)
	city.keep_look = false
	var list: Array = city._anchor_list()
	var discs: Array = city._shells(list)
	var anchors: Array = list.map(func(a): return a[0])
	var boxed := 0
	var missed: Array = []
	var box_seen := {}
	for s: Array in discs:
		var mid: Vector2i = city.cell_of(s[0])
		var r := int(ceil((float(s[1]) + city.SHELL_KEEP) / city.cell_size)) + 2
		for j in range(mid.y - r, mid.y + r + 1):
			for i in range(mid.x - r, mid.x + r + 1):
				var k := Vector2i(i, j)
				if box_seen.has(k) or not city.in_map(k):
					continue
				box_seen[k] = true
				boxed += 1
				if city.last_look.has(k):
					continue
				var needed: bool = city._up.has(k) or city._distance_to_cell(k, anchors) <= maxf(city.LIVE_WITHIN, city.RIDING_NEEDS)
				for d: Array in discs:
					needed = needed or city._cell_gap(k, d[0]) - float(d[1]) <= city.SHELL_KEEP
				if needed:
					missed.append(k)
	_verdict("the round's squares", missed.is_empty() and city.last_look.size() > 0 and city.last_look.size() < boxed,
		"of the %d squares in the boxes round the discs it looked at %d; %d it needed were left out%s" % [
			boxed, city.last_look.size(), missed.size(), (" (the first %s)" % missed[0]) if not missed.is_empty() else ""])

	# 8. Three more players far apart: the ground of all of them, well inside what the engine holds.
	city.extra_anchors.append(Vector3(-6000.0, 0.0, -5000.0))
	city.extra_anchors.append(Vector3(-2000.0, 0.0, 8000.0))
	city.refresh(false, false)
	await _settled(120.0)
	var bodies_four := _bodies()
	var built_four: int = city.loaded_count()
	_verdict("four places", bodies_four < 5000 and built_four > built_town * 3,
		"the town and three places in the country: %d squares built, %d solid bodies (the engine holds 10,240)" % [built_four, bodies_four])
	city.extra_anchors.clear()
	city.refresh(false, false)

	# 9. The ground keeps up with something crossing it fast.
	var runner := Vector3(-3000.0, 0.0, 2500.0)
	city.extra_anchors.append(runner)
	city.refresh(false, false)
	await _settled(90.0)
	var missing := 0
	var not_solid := 0
	var frames := 0
	var most_waiting := 0
	var travelled := 0.0
	while travelled < 1500.0:
		await get_tree().physics_frame
		var step := 60.0 * get_physics_process_delta_time()
		travelled += step
		runner += Vector3(0.8, 0.0, 0.6) * step
		city.extra_anchors[0] = runner
		frames += 1
		if not city.is_loaded(city.cell_of(runner)):
			missing += 1
		if _ray(runner.x, runner.z).is_empty():
			not_solid += 1
		most_waiting = maxi(most_waiting, city._to_build.size())
	_verdict("keeping up", missing == 0 and not_solid == 0 and frames > 1000,
		"1,500 m of country at 60 m/s, %d frames: the square underneath was not built in %d of them and not solid in %d; at most %d squares waiting to be built" % [frames, missing, not_solid, most_waiting])
	city.extra_anchors.clear()

	# 10. The town's edge: its streets are the blocks', and the country beside them has none of its own.
	var street: bool = city._side_has_road(Vector2i(-3, 0), 0)
	var none: bool = not city._side_has_road(Vector2i(-4, 0), 0) and not city._wants_roads(Vector2i(-4, 0))
	var across := 0
	var across_missed := 0
	for n in 40:
		var hit := _ray(-250.0 - n * 5.0, 3.0)
		across += 1
		if hit.is_empty():
			across_missed += 1
	_verdict("the town's edge", street and none and city.roads.size() == 49 and across_missed == 0,
		"%d junctions (7 by 7); a street between the last block and the country, none beyond it; %d rays down from the block out into the country, %d found nothing" % [city.roads.size(), across, across_missed])

	# 11. A player stands on it.
	var stand := Vector3(3010.0, 0.0, -2990.0)
	me.global_position = city.ground(Vector3(stand.x, 1.5, stand.z))
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO
	city.refresh(false, false)
	await get_tree().create_timer(4.0).timeout
	var feet: float = me.global_position.y - city.surface(me.global_position.x, me.global_position.z)
	_verdict("a player on it", absf(feet) < 1.3 and me.global_position.distance_to(city.ground(stand)) < 6.0,
		"put down 3 km from the town, the player is %.2f m above the ground four seconds later, %.1f m from where they were put" % [feet, me.global_position.distance_to(city.ground(stand))])

	# 12. The map's picture covers all of it.
	var view = main.get("map_view")
	var covers := view != null and view.get("extent") != null and (view.extent as Vector2).is_equal_approx(Vector2(EAST - WEST + 1, SOUTH - NORTH + 1) * 100.0)
	_verdict("the map", covers,
		"the map's picture is %s m across, %d squares of it land" % [view.extent if view != null else "?", int(view.stats.get("land", 0)) if view != null else 0])

	if said != VERDICTS:
		failed.append("%d verdicts given, %d expected" % [said, VERDICTS])
	print("COUNTRY made %d entries of country and dropped %d in the whole run; the slowest physics step with block work in it %.1f ms" % [
		int(city.stats.get("country_made", 0)), int(city.stats.get("country_dropped", 0)), float(city.stats.get("slowest_refresh_ms", 0.0))])
	print("COUNTRY: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("COUNTRY %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## Wait until nothing is waiting to be built or brought to life (or `most` seconds have gone).
func _settled(most: float) -> void:
	var began := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - began < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout


## What a ray straight down finds at a place: {} for nothing.
## The seabed is left out: since Iteration 322 it is a slab under the whole world, 40 m thick at
## the map's seabed height, so a ray 30 m under the land of a hill finds it, and "nothing to
## stand on" here means no ground of the country's own (the sweep's red at Windows 121).
func _ray(x: float, z: float) -> Dictionary:
	var h: float = city.height(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, h + 60.0, z), Vector3(x, h - 30.0, z))
	var sea := city.get_node_or_null("Seabed") as CollisionObject3D
	if sea != null:
		q.exclude = [sea.get_rid()]
	return city.get_world_3d().direct_space_state.intersect_ray(q)


## Rays down over a square patch: [how many, how many found nothing, the farthest any ground was from surface()].
func _ray_grid(mid: Vector3, half: float, every: float, reach := 1.0e9) -> Array:
	var count := 0
	var nothing := 0
	var worst := 0.0
	var first_gap := Vector2.ZERO
	var x := mid.x - half
	while x <= mid.x + half:
		var z := mid.z - half
		while z <= mid.z + half:
			if Vector2(x - mid.x, z - mid.z).length() > reach:
				z += every
				continue
			count += 1
			var hit := _ray(x, z)
			if hit.is_empty():
				nothing += 1
				if nothing == 1:
					first_gap = Vector2(x, z)
			elif str(hit["collider"].name) == "Ground":
				worst = maxf(worst, absf(hit["position"].y - city.surface(x, z)))
			z += every
		x += every
	return [count, nothing, worst, first_gap]


func _bodies() -> int:
	return main.find_children("*", "CollisionObject3D", true, false).size()


func _bodies_under(k: Vector2i) -> int:
	var cell = city._have(k)
	if cell == null or cell["root"] == null:
		return -1
	return cell["root"].find_children("*", "CollisionObject3D", true, false).size()


## Is this square marked as built in the far sheet's picture of what to leave out?
func _mask(k: Vector2i) -> bool:
	if city._built_mask == null:
		return false
	return city._built_mask.get_pixel(k.x - WEST, k.y - NORTH).r > 0.5


## A square of open country whose four corners are all under water, well away from the town.
func _a_lake() -> Vector2i:
	for j in range(-60, 60):
		for i in range(-60, 25):
			if maxi(absi(i), absi(j)) < 12:
				continue
			if maxf(maxf(corner(i, j), corner(i + 1, j)), maxf(corner(i, j + 1), corner(i + 1, j + 1))) < -1.0:
				return Vector2i(i, j)
	return Vector2i(9999, 9999)


## The entries of open country, less those whose square is kept in memory to be put back at once
## (item 381's keep; item 416: the city holds a kept square's entry on purpose, so it is not a leak).
func _open_loose() -> int:
	var n: int = city.open_count()
	for k: Vector2i in city._kept:
		if city._open.has(k):
			n -= 1
	return n
