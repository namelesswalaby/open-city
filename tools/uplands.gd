extends Node
## Development tool: the uplands, the high country north of the town.
##     -- --host --uplands        (needs no window; with one it also saves pictures to .test/uplands/)
## From the map alone it checks: that the summit is the highest ground and how high; that
## no road is steeper than the town's steepest; that the land round every water standing
## above the sea holds it in; and that the road over the top goes through.
## Then, with the host's own player: swimming in the reservoir at the reservoir's level,
## standing dry on the crest of the dam and dry at its foot (below the level of the water
## behind it), the footbridge out to the draw-off tower, the mast, and a car driven up the
## moor road.
## Prints one UPLANDS line per check and ends with UPLANDS: PASS or FAIL.

const Movement := preload("res://core/movement.gd")

const STEEPEST_ROAD := 12.0
const COAST := -22               # the junction row of the town's north coast road: the uplands are everything north of it
# Pictures: where from and what at, each [x, metres above the ground there, z].
const VIEWS := [
	{"name": "01_from_the_suburbs", "from": [-50, 30, -1450], "at": [300, 60, -2900]},
	{"name": "02_from_the_coast_road", "from": [-46, 4, -2230], "at": [-50, 20, -2650]},
	{"name": "03_moor_road", "from": [-46, 5, -2480], "at": [200, 30, -2650]},
	{"name": "04_the_pass", "from": [470, 4, -2700], "at": [300, 30, -2880]},
	{"name": "05_viewpoint", "from": [470, 12, -2870], "at": [520, 0, -2790]},
	{"name": "06_summit", "from": [300, 14, -2790], "at": [200, 50, -2900]},
	{"name": "07_summit_compound", "from": [236, 6, -2862], "at": [195, 12, -2900]},
	{"name": "08_from_the_summit", "from": [240, 30, -2860], "at": [900, 0, -1600]},
	{"name": "09_dam_from_the_valley", "from": [1215, 6, -2590], "at": [1200, 22, -2850]},
	{"name": "10_dam_crest", "from": [1030, 4, -2846], "at": [1300, 1, -2850]},
	{"name": "11_draw_off_tower", "from": [1140, 3.5, -2853], "at": [1200, 8, -2894]},
	{"name": "12_reservoir", "from": [1020, 10, -3010], "at": [1330, 6, -2990]},
	{"name": "13_dam_foot", "from": [1260, 5, -2742], "at": [1195, 12, -2800]},
	{"name": "14_valley_and_cove", "from": [1200, 6, -2846], "at": [1210, 0, -2400]},
	{"name": "15_crags", "from": [-70, 9, -2630], "at": [0, 6, -2700]},
	{"name": "16_forestry", "from": [1640, 12, -2730], "at": [1700, 4, -2800]},
	{"name": "17_moor", "from": [640, 7, -2950], "at": [720, 2, -3010]},
	{"name": "18_north_cliffs", "from": [600, 60, -3560], "at": [500, 40, -3250]},
	{"name": "19_from_the_air", "from": [900, 520, -1900], "at": [800, 0, -2950]},
	{"name": "20_from_the_east", "from": [2050, 60, -2500], "at": [1300, 40, -2900]},
]

var main: Node
var me: Node3D
var city: Node
var failed := 0
var _under_seen: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("view_under_water", func(info): _under_seen.append(bool(info["under"])))
	var cs: float = city.cell_size

	# --- from the map alone ---
	# 1. The summit.
	var top := -INF
	var top_at := Vector2i.ZERO
	var town_top := -INF
	var summit_cells: Array = []
	for k: Vector2i in city.cells:
		if city.cells[k]["block_id"] == "base:summit":
			summit_cells.append(k)
	for n: Vector2i in city.corner_h:
		var h := float(city.corner_h[n])
		if h > top:
			top = h
			top_at = n
		if n.y >= COAST:
			town_top = maxf(town_top, h)
	var on_summit := false
	for k: Vector2i in summit_cells:
		for c in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			if c == top_at:
				on_summit = true
	_say(summit_cells.size() == 1 and on_summit and top >= town_top * 1.8,
		"the summit block stands on the highest ground on the map: %.0f m at junction %s; the highest south of the uplands is %.0f m" % [top, top_at, town_top])

	# 2. Roads.
	var steepest := 0.0
	var steepest_at: Array = []
	var edges := 0
	for a: Vector2i in city.roads:
		for b: Vector2i in city.roads[a]:
			var fall := absf(city.corner_height(a) - city.corner_height(b))
			edges += 1
			if fall > steepest:
				steepest = fall
				steepest_at = [a, b]
	var wildest := 0.0
	for n: Vector2i in city.corner_h:
		for d in [Vector2i(1, 0), Vector2i(0, 1)]:
			var a := float(city.corner_h[n])
			var b: float = city.corner_height(n + d)
			if a > city.seabed and b > city.seabed and not (city.roads.has(n) and city.roads[n].has(n + d)):
				wildest = maxf(wildest, absf(a - b))
	_say(steepest <= STEEPEST_ROAD + 0.01, "no road climbs more than %.0f m in a block: the steepest of %d is %.1f m, %s; open ground falls as much as %.0f m in a block" % [
		STEEPEST_ROAD, edges / 2, steepest, steepest_at, wildest])

	# 3. Water above the sea is held in by the land round it.
	var waters: Array = city.waters
	var lowest_rim := INF
	var rim_at := Vector3.ZERO
	var wet_cells := 0
	for w in waters:
		var level := float(w["level"])
		var own: Dictionary = {}
		for c in w["cells"]:
			own[Vector2i(int(c[0]), int(c[1]))] = true
		wet_cells += own.size()
		for k: Vector2i in own:
			for side in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if own.has(k + side):
					continue
				for step in 51:
					var along := -cs * 0.5 + step * cs / 50.0
					var p := Vector3(k.x * cs, 0, k.y * cs) + Vector3(side.x, 0, side.y) * cs * 0.5 + Vector3(absf(side.y), 0, absf(side.x)) * along
					var over: float = city.height(p.x, p.z) - level
					if over < lowest_rim:
						lowest_rim = over
						rim_at = p
	var res_level: float = float(waters[0]["level"]) if not waters.is_empty() else 0.0
	_say(waters.size() >= 1 and lowest_rim >= 1.0 and res_level > city.water_level + 20.0,
		"%d water stands above the sea (%s, %d blocks, at %.0f m); the land round it is nowhere less than %.1f m above its level (lowest at %.0f, %.0f)" % [
			waters.size(), waters[0].get("name", "?") if not waters.is_empty() else "none", wet_cells, res_level, lowest_rim, rim_at.x, rim_at.z])
	if waters.is_empty():
		print("UPLANDS: FAIL (no water)")
		get_tree().quit()
		return

	# 4. The road over the top: from the top of the high street to the coast further east,
	# never coming south of the old coast road, and crossing the dam.
	var coast := COAST
	var from_j := Vector2i(0, coast)
	var to_j := Vector2i(16, coast)
	var came: Dictionary = {from_j: from_j}
	var queue: Array = [from_j]
	while not queue.is_empty():
		var at: Vector2i = queue.pop_front()
		for nb: Vector2i in city.roads.get(at, []):
			if nb.y <= coast and not came.has(nb) and not (at.y == coast and nb.y == coast):
				came[nb] = at
				queue.append(nb)
	var way: Array = []
	if came.has(to_j):
		var at := to_j
		while at != from_j:
			way.push_front(at)
			at = came[at]
		way.push_front(from_j)
	var way_top := 0.0
	var on_dam := 0
	var crest: Array = _crest(waters[0])
	for j: Vector2i in way:
		way_top = maxf(way_top, city.corner_height(j))
		if crest.has(j):
			on_dam += 1
	_say(way.size() > 10 and on_dam >= 2 and way_top > res_level + 20.0,
		"a road goes over the top from the high street's north end to the coast road further east: %d blocks, %.0f m at its highest, %d of its junctions on the crest of the dam (%s)" % [
			way.size() - 1, way_top, on_dam, crest])

	# --- in the world ---
	var s: Dictionary = Movement.conf()["swim"]
	var mid := Vector3.ZERO                 # the middle of the water: the deepest of its cells' middles
	var depth := 0.0
	for c in waters[0]["cells"]:
		var p := Vector3(float(c[0]) * cs, 0, float(c[1]) * cs)
		if res_level - city.height(p.x, p.z) > depth:
			depth = res_level - city.height(p.x, p.z)
			mid = p
	# 5. Swimming in the reservoir.
	await _put(Vector3(mid.x, res_level + 1.5, mid.z))
	await _wait(3.5)
	var sheet: Node = city.get_node_or_null("Water2")
	_say(me.stance == "swim" and absf(me.water_depth() - float(s["float"])) < 0.1 and absf(me.global_position.y - (res_level - float(s["float"]))) < 0.1 and sheet != null
			and absf(city.water_at(mid.x, mid.z) - res_level) < 0.01,
		"dropped into the reservoir (%.0f m deep there): floats with the feet %.2f m under its surface, at %.1f m above the sea, stance '%s'; the water is drawn (%s)" % [
			depth, me.water_depth(), me.global_position.y, me.stance, sheet.name if sheet else "nothing"])
	Input.action_press("crouch")
	await _wait(1.6)
	var dived: float = me.water_depth()
	var under: bool = main.water_view.under
	Input.action_release("crouch")
	await _until(func(): return me.stance == "swim", 15.0)
	_say(dived > float(s["float"]) + 1.0 and under and not main.water_view.under and _under_seen.has(true),
		"dived %.1f m under it: the view went under water (%s) and came back (%s)" % [dived, under, not main.water_view.under])

	# 6. On the crest of the dam; 7. at its foot, lower than the water behind it.
	var crest_mid := Vector3.ZERO
	for j: Vector2i in crest:
		crest_mid += city.corner_pos(j) / crest.size()
	var crest_h: float = city.corner_height(crest[0])
	await _put(Vector3(crest_mid.x + 3.0, crest_h + 1.0, crest_mid.z))
	await _wait(1.5)
	_say(me.is_on_floor() and absf(me.global_position.y - crest_h) < 0.3 and me.stance != "swim" and me.water_depth() < 0.0 and crest_h > res_level + 1.0,
		"on the crest of the dam: standing at %.1f m, %.1f m above the water, dry" % [me.global_position.y, me.global_position.y - res_level])
	# (The dry side is the side away from the water.)
	var dry_way := Vector3(0, 0, 1)
	for d in [Vector3(0, 0, 1), Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(-1, 0, 0)]:
		var probe: Vector3 = crest_mid + d * cs * 0.5
		if absf(city.water_at(probe.x, probe.z) - city.water_level) < 0.01:
			dry_way = d
	var foot: Vector3 = crest_mid + dry_way * cs * 0.9 + dry_way.cross(Vector3.UP) * 8.0
	await _put(city.ground(Vector3(foot.x, 1.0, foot.z)))
	await _wait(1.5)
	_say(me.is_on_floor() and me.global_position.y < res_level - 10.0 and me.stance != "swim" and me.water_depth() < 0.0 and not main.water_view.under,
		"at the foot of the dam: standing at %.1f m, %.1f m lower than the water behind it, and dry (the sea is %.1f m below)" % [
			me.global_position.y, res_level - me.global_position.y, -me.water_depth()])

	# 8. The footbridge out to the draw-off tower.
	var tower_cell := Vector2i.ZERO
	var found_tower := false
	for k: Vector2i in city.cells:
		if city.cells[k]["block_id"] == "base:reservoir_tower":
			tower_cell = k
			found_tower = true
	var deck: Vector3 = Vector3(tower_cell.x * cs, crest_h + 1.5, tower_cell.y * cs + 26.0)
	await _put(deck)
	await _wait(2.0)
	var on_deck: float = me.global_position.y - crest_h
	var deck_floor: bool = me.is_on_floor()
	Input.action_press("move_fwd")
	me.rotation.y = 0.0                       # (facing north, along the bridge towards the tower)
	await _wait(3.0)
	Input.action_release("move_fwd")
	var walked: float = deck.z - me.global_position.z
	_say(found_tower and deck_floor and on_deck > 0.2 and on_deck < 0.8 and walked > 6.0 and absf(me.global_position.y - crest_h - on_deck) < 0.15 and me.water_depth() < 0.0,
		"on the footbridge to the draw-off tower: the deck is %.2f m above the crest, over the water; walked %.1f m along it and still on it (%.2f m up)" % [
			on_deck, walked, me.global_position.y - crest_h])

	# 9. The mast.
	var sk: Vector2i = summit_cells[0] if not summit_cells.is_empty() else Vector2i.ZERO
	var s_mid := Vector3(sk.x * cs, 0, sk.y * cs)
	await _put(city.ground(Vector3(s_mid.x + 30.0, 1.0, s_mid.z + 30.0)))
	await _until(func(): return city.is_live(sk), 12.0)
	await _wait(1.0)
	var space := get_viewport().get_world_3d().direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(s_mid + Vector3(0, 600, 0), s_mid + Vector3(0, -50, 0)))
	var mast_top: float = hit["position"].y if hit else -INF
	_say(hit and mast_top - top > 80.0 and absf(me.global_position.y - top) < 0.5,
		"the mast on the summit: its top is %.0f m above the ground there, %.0f m above the sea; the player stands on the summit at %.1f m" % [mast_top - top, mast_top, me.global_position.y])

	# 10. A car driven up the moor road, on its steepest stretch.
	var low: Vector3 = city.corner_pos(Vector2i(0, coast - 1))
	var high: Vector3 = city.corner_pos(Vector2i(0, coast - 4))
	var up_hill := ((high - low) * Vector3(1, 0, 1)).normalized()
	var start: Vector3 = low + up_hill * 20.0 + up_hill.cross(Vector3.UP) * city.LANE
	await _put(city.ground(Vector3(start.x, 1.0, start.z) + up_hill.cross(Vector3.UP) * 6.0))
	await _wait(1.5)
	var slope: Vector3 = city.normal(start.x, start.z)
	var basis := Basis(Quaternion(Vector3.UP, slope)) * Basis.looking_at(-up_hill, Vector3.UP)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(basis, city.ground(Vector3(start.x, 0.5, start.z))), "transient": true})
	await _wait(1.0)
	me.pending_vehicle = car
	car.request_enter()
	await _wait(0.5)
	var began: Vector3 = car.global_position
	var seconds := 16.0
	var t := 0.0
	var off_line := 0.0
	while t < seconds:
		# Hold the lane: steer back towards the line the car began on.
		var side: float = (car.global_position - start).dot(up_hill.cross(Vector3.UP))
		var heading: float = car.global_transform.basis.z.dot(up_hill.cross(Vector3.UP))      # (a car's front is its +Z)
		me.auto_drive = Vector3(1.0, clampf(side * 0.08 + heading * 1.2, -0.5, 0.5), 0.0)
		off_line = maxf(off_line, absf(side))
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var went: float = (car.global_position - began).dot(up_hill)
	var rose: float = car.global_position.y - began.y
	var speed: float = car.linear_velocity.length()
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _wait(3.0)
	var held: float = car.linear_velocity.length()
	me.auto_drive = null
	car.request_exit()
	await _wait(0.5)
	_say(went > 150.0 and rose > 16.0 and speed > 9.0 and off_line < 3.0 and held < 0.5,
		"a car driven up the moor road: %.0f m along it and %.0f m higher in %.0f s, doing %.0f km/h at the end, never more than %.1f m off its line; the brakes hold it on the hill (%.2f m/s)" % [
			went, rose, seconds, speed * 3.6, off_line, held])
	car.queue_free()

	# --- pictures ---
	if DisplayServer.get_name() != "headless":
		await _pictures()
	print("UPLANDS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


## The junctions of a water's dam: the ones on its edge whose land is level with each other
## and lower than anywhere else on its rim (the crest is the lowest part of the rim).
func _crest(w: Dictionary) -> Array:
	var own: Dictionary = {}
	for c in w["cells"]:
		own[Vector2i(int(c[0]), int(c[1]))] = true
	var rim: Dictionary = {}
	for k: Vector2i in own:
		for c in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			var wet := 0
			for cell in [c, c + Vector2i(-1, 0), c + Vector2i(0, -1), c + Vector2i(-1, -1)]:
				if own.has(cell):
					wet += 1
			if wet < 4:
				rim[c] = city.corner_height(c)
	var lowest := INF
	for c in rim:
		lowest = minf(lowest, rim[c])
	var out: Array = []
	for c in rim:
		if rim[c] <= lowest + 0.01 and city.roads.has(c):
			out.append(c)
	out.sort()
	return out


func _pictures() -> void:
	get_window().size = Vector2i(1280, 720)
	var dir := ProjectSettings.globalize_path("res://.test/uplands")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.far = 6000.0
	main.add_child(cam)
	me.visible = false
	Rules.set_value("base:time_of_day", 13.0)
	for view in VIEWS:
		var from: Vector3 = _above(view["from"])
		me.global_position = Vector3(from.x, maxf(city.height(from.x, from.z), city.water_at(from.x, from.z)) + 1.0, from.z)
		me.velocity = Vector3.ZERO
		cam.look_at_from_position(from, _above(view["at"]), Vector3.UP)
		cam.current = true
		city.refresh()
		await _wait(2.5)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join(str(view["name"]) + ".png"))
		print("SHOT ", view["name"])
	me.visible = true


## A place given as [x, metres above the ground (or the water) there, z].
func _above(a: Array) -> Vector3:
	return Vector3(a[0], maxf(city.height(a[0], a[2]), city.water_at(a[0], a[2])) + float(a[1]), a[2])


func _put(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("UPLANDS ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
