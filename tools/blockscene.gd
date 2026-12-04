extends Node
## Development tool: blocks that are Godot scenes (core/block_scene.gd), checked on the
## first of them, the police station.
##     -- --host --blockscene        (needs no window; with one it also saves pictures to .test/blockscene/)
## It checks that the block is read from its scene and not from a data file; that every
## piece of the scene is in the game, turned as the map turns the block and stood on level
## ground; that the models are solid where they have walls and open where they have doors
## (the front door, the bars of the cells and their gateways, a garage bay); that the
## host's player can stand inside; that the scene's things (cars, furniture, the window
## glass) came out, and stay where they were put; and that the rooms' lamps are the city's
## to switch.
## Prints one BLOCKSCENE line per check and ends with BLOCKSCENE: PASS or FAIL.

const BlockScene := preload("res://core/block_scene.gd")

const ID := "base:police_station"
# Pictures: where from and what at, in the block's own metres (x east, y up from its ground, z south, before the map turns it).
const VIEWS := [
	{"name": "01_front", "from": [-30, 7, 52], "at": [-6, 4, 6]},
	{"name": "02_door", "from": [-12, 1.7, 24], "at": [-11, 2.2, 10]},
	{"name": "03_hall_and_cells", "from": [-2.5, 1.8, 12.6], "at": [-14, 1.2, 6.2]},
	{"name": "04_in_a_cell", "from": [-12.2, 1.7, 4.8], "at": [-9, 1.2, 12]},
	{"name": "05_garage_and_yard", "from": [44, 7, 34], "at": [18, 2, 0]},
	{"name": "06_in_the_garage", "from": [22, 1.8, 14], "at": [22, 1.6, 0]},
	{"name": "07_back_yard", "from": [30, 9, -46], "at": [-6, 3, -14]},
	{"name": "08_from_above", "from": [10, 70, 70], "at": [0, 0, -4]},
	{"name": "09_front_at_night", "from": [-30, 5, 44], "at": [-8, 3, 8], "hour": 22.5},
	{"name": "10_hall_at_night", "from": [-2.5, 1.8, 12.6], "at": [-14, 1.2, 6.2], "hour": 22.5},
]

var main: Node
var me: Node3D
var city: Node
var failed := 0
var cell_at := Vector2i.ZERO
var turn := 0
var floor_y := 0.0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)

	# 1. The block is read from the scene.
	var found := false
	for k: Vector2i in city.cells:
		if city.cells[k]["block_id"] == ID:
			cell_at = k
			found = true
			break
	if not found:
		_say(false, "no cell of the map holds %s" % ID)
		_end()
		return
	var cell: Dictionary = city.cells[cell_at]
	var block: Dictionary = cell["block"]
	turn = int(cell["turn"])
	var pieces: Array = block.get("pieces", [])
	var piece_buildings := 0
	var drawn_buildings := 0
	for b in block.get("buildings", []):
		if b.get("piece", false):
			piece_buildings += 1
		else:
			drawn_buildings += 1
	_say(block.has("scene") and str(block["scene"]).ends_with("police_station.tscn") and pieces.size() >= 20 and piece_buildings == 2 and drawn_buildings == 0,
		"the police station at %s (turned %d) is read from %s: %d pieces, %d of them buildings with ground levelled for them, %d buildings drawn from numbers, %d things, %d patches of paint, %d lot lamps" % [
			cell_at, turn, block.get("scene", "a data file"), pieces.size(), piece_buildings, drawn_buildings, block.get("entities", []).size(), block.get("paint", []).size(), block.get("lamps", []).size()])

	# A block read twice gives the same description (a guest must build what the host builds).
	var again: Dictionary = BlockScene.read(str(block.get("scene", "")))
	var first: Dictionary = BlockScene.read(str(block.get("scene", "")))
	_say(not again.is_empty() and str(again) == str(first), "the scene read twice gives the same description (%d characters)" % str(again).length())

	# 2. Go there and wait for the block to be built and alive.
	var o: Vector3 = city.origin(cell_at)
	await _put(_w(-12, 3.0, 30))
	await _until(func(): return city.is_live(cell_at) and not cell.has("waking"), 30.0)
	await _wait(1.5)
	var root: Node3D = cell["root"]
	print("BLOCKSCENE note: the slowest block built so far: %s; the slowest brought to life: %s" % [city.stats.get("slowest", "?"), city.stats.get("slowest_wake", "?")])
	if root == null or not city.is_live(cell_at):
		_say(false, "the block was never built and brought to life")
		_end()
		return
	var station := root.get_node_or_null("Station") as Node3D
	var garage := root.get_node_or_null("Garage") as Node3D
	var walls := 0
	var lamps: Array = []
	var stray := 0
	for child in root.get_children():
		if str(child.name).begins_with("West") or str(child.name).begins_with("North") or str(child.name).begins_with("East"):
			walls += 1
		elif child is OmniLight3D and str(child.name).begins_with("RoomLight"):
			lamps.append(child)
		if str(child.name).contains("@"):
			stray += 1
	_say(station != null and garage != null and walls == 19 and lamps.size() == 6 and stray == 0 and root.get_node_or_null("Buildings") == null,
		"in the game: the station %s, the garage %s, %d lengths of yard wall, %d room lamps, %d nodes that lost their names, no mesh of drawn buildings (%s)" % [
			"is there" if station else "MISSING", "is there" if garage else "MISSING", walls, lamps.size(), stray, root.get_node_or_null("Buildings") == null])
	if station == null or garage == null:
		_end()
		return

	# 3. Turned as the map turns the block, and standing on level ground that both share.
	var want: Vector3 = _w(-4, 0, -1.5)
	floor_y = station.global_position.y
	var facing: Vector3 = station.global_basis.z          # the model's front
	var want_facing: Vector3 = Basis(Vector3.UP, -PI * 0.5 * turn).z
	var worst := 0.0
	for corner in [[-23, 4], [15, 4], [-23, -16], [15, -16], [-17, 13], [-1, 13], [15, 10], [29, 10], [29, -2], [-12, 13]]:
		var at: Vector3 = _w(corner[0], 0, corner[1])
		worst = maxf(worst, absf(city.height(at.x, at.z) - floor_y))
	_say(Vector2(station.global_position.x - want.x, station.global_position.z - want.z).length() < 0.01 and facing.distance_to(want_facing) < 0.01
			and absf(floor_y - city.height(want.x, want.z)) < 0.01 and absf(garage.global_position.y - floor_y) < 0.01 and worst < 0.06,
		"the station stands at (%.1f, %.1f), wanted (%.1f, %.1f), its front facing %s, wanted %s; its floor is at %.2f m, the ground there %.2f m, the garage's floor %.2f m; round both buildings' walls the ground is within %.2f m of the floor" % [
			station.global_position.x, station.global_position.z, want.x, want.z, _dir(facing), _dir(want_facing), floor_y, city.height(want.x, want.z), garage.global_position.y, worst])

	# 4. Solid where there are walls, open where there are doors.
	await get_tree().physics_frame
	var lines := [
		["the front door", [-12, 1.0, 17], [-12, 1.0, 10], false, station],
		["the wall beside the front door", [-15.5, 1.0, 17], [-15.5, 1.0, 10], true, station],
		["the window (over its sill)", [-5.5, 0.5, 17], [-5.5, 0.5, 10], true, station],
		["the bars of the cells", [-14.0, 1.0, 8.0], [-14.0, 1.0, 6.0], true, station],
		["the first cell's gateway", [-15.55, 1.0, 8.0], [-15.55, 1.0, 6.0], false, station],
		["the second cell's gateway", [-12.15, 1.0, 8.0], [-12.15, 1.0, 6.0], false, station],
		["the wall between the cells", [-14.5, 1.0, 5.5], [-12.5, 1.0, 5.5], true, station],
		["the brick block behind the office", [-9, 1.0, 6.0], [-9, 1.0, 2.0], true, station],
		["a garage bay", [18.8, 1.0, 14], [18.8, 1.0, 6], false, garage],
		["the pier between the bays", [22, 1.0, 14], [22, 1.0, 6], true, garage],
		["the garage's back wall", [22, 1.0, 2], [22, 1.0, -4], true, garage],
	]
	var wrong: Array = []
	for line in lines:
		var stopped := _stops(line[4], _w(line[1][0], line[1][1], line[1][2]), _w(line[2][0], line[2][1], line[2][2]))
		if stopped != bool(line[3]):
			wrong.append("%s %s" % [line[0], "stops nothing" if line[3] else "is shut"])
	var wall_piece := root.get_node_or_null("North") as Node3D
	var wall_stops := wall_piece != null and _stops(wall_piece, wall_piece.global_position + Vector3(0, 1, 3), wall_piece.global_position + Vector3(0, 1, -3))
	_say(wrong.is_empty() and wall_stops, "%d lines through the station and the garage: walls, bars and the window sill stop them, the doorways, the cells' gateways and a garage bay do not%s; a length of yard wall stops one (%s)" % [
		lines.size(), "" if wrong.is_empty() else " (WRONG: %s)" % ", ".join(wrong), wall_stops])

	# 5. The player inside: in the hall, then in a cell, standing on the floor.
	var stood: Array = []
	var notes: Array = []
	for spot in [[-7.0, 10.5], [-11.7, 5.8], [22.0, 6.0]]:
		await _put(_w(spot[0], 1.2, spot[1]))
		await _wait(1.0)
		var back: Vector3 = me.global_position - _w(spot[0], 0, spot[1])
		var feet: float = me.global_position.y - floor_y      # (the player's own zero is at its feet or its middle: either way under 1.3 m)
		stood.append(Vector2(back.x, back.z).length() < 0.5 and me.is_on_floor() and feet > -0.05 and feet < 1.3)
		notes.append("%.2f m off, %.2f m above the floor, on the floor %s" % [Vector2(back.x, back.z).length(), feet, me.is_on_floor()])
	_say(not stood.has(false), "the player put in the hall, in a cell and in the garage stands on the floor where it was put (%s)" % "; ".join(notes))

	# 6. The scene's things came out and are where the scene has them.
	var half: float = city.cell_size * 0.5
	var counts: Dictionary = {}
	var fallen: Array = []
	for e in main.entities.get_children():
		if e is Node3D and absf(e.global_position.x - o.x) <= half and absf(e.global_position.z - o.z) <= half:
			var id := str(e.get("def_id"))
			counts[id] = int(counts.get(id, 0)) + 1
			if e.global_position.y < city.height(e.global_position.x, e.global_position.z) - 0.5:
				fallen.append(id)
	var wanted: Dictionary = {}
	for e in block.get("entities", []):
		wanted[str(e["id"])] = int(wanted.get(str(e["id"]), 0)) + 1
	var short: Array = []
	for id in wanted:
		if int(counts.get(id, 0)) < int(wanted[id]):
			short.append("%s %d of %d" % [id, counts.get(id, 0), wanted[id]])
	var bunk_off := 99.0
	var glass_off := 99.0
	var bunk_at: Vector3 = _w(-14.8, 0.295, 4.7)
	var glass_at: Vector3 = _w(-5.5, 1.7, 12.875)
	for e in main.entities.get_children():
		if str(e.get("def_id")) == "base:bunk":
			bunk_off = minf(bunk_off, e.global_position.distance_to(bunk_at))
		elif str(e.get("def_id")) == "base:glass_pane":
			glass_off = minf(glass_off, e.global_position.distance_to(glass_at))
	_say(short.is_empty() and fallen.is_empty() and int(wanted.get("base:police_car", 0)) == 4 and bunk_off < 0.3 and glass_off < 0.05,
		"the scene lists %d things of %d kinds and all are out%s, none under the ground%s; 4 patrol cars; a cell's bunk is %.2f m from where the scene has it, the window's glass %.2f m" % [
			block.get("entities", []).size(), wanted.size(), "" if short.is_empty() else " (SHORT: %s)" % ", ".join(short), "" if fallen.is_empty() else " (FELL: %s)" % ", ".join(fallen), bunk_off, glass_off])

	# 7. The rooms' lamps are the city's to switch.
	city._light_rooms(root, true)
	var on := lamps.filter(func(l): return l.visible).size()
	city._light_rooms(root, false)
	var off := lamps.filter(func(l): return l.visible).size()
	city._light_cell(cell_at)
	_say(on == 6 and off == 0, "the rooms' lamps go on and off with the city's switch: %d on, then %d on" % [on, off])

	# 8. What standing the scene's pieces in a block costs: it is done in one step of building a block.
	var costs: Array = []
	var split: Array = []
	for n in 3:
		var holder := Node3D.new()
		main.world.add_child(holder)
		holder.position = Vector3(0, -500, 0)
		var began := Time.get_ticks_usec()
		var made: Array = BlockScene.pieces(block)
		var copied := Time.get_ticks_usec()
		for pair in made:
			holder.add_child(pair[1], true)
		var ended := Time.get_ticks_usec()
		costs.append((ended - began) / 1000.0)
		split.append("%.1f copying + %.1f putting in the world" % [(copied - began) / 1000.0, (ended - copied) / 1000.0])
		holder.queue_free()
		await get_tree().physics_frame
	_say(costs.min() < 25.0, "standing the scene's %d pieces in a block takes %.1f ms at best of three (%s)" % [pieces.size(), costs.min(), "; ".join(split)])

	if DisplayServer.get_name() != "headless":
		await _pictures()
	_end()


func _end() -> void:
	print("BLOCKSCENE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


## A place in the block's own metres (before the map turns it; y from the station's floor
## once that is known, else from the ground there) as a place in the world.
func _w(x: float, y: float, z: float) -> Vector3:
	var at := Vector2(x, z)
	for n in turn:
		at = Vector2(-at.y, at.x)
	var o: Vector3 = city.origin(cell_at)
	var base: float = floor_y if floor_y != 0.0 else city.height(o.x + at.x, o.z + at.y)
	return Vector3(o.x + at.x, base + y, o.z + at.y)


## Does this piece of the block (or something inside it) stand across the line from a to b?
func _stops(piece: Node, a: Vector3, b: Vector3) -> bool:
	var space := get_viewport().get_world_3d().direct_space_state
	var skip: Array = []
	for n in 12:
		var q := PhysicsRayQueryParameters3D.create(a, b)
		q.exclude = skip
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty():
			return false
		if piece.is_ancestor_of(hit["collider"]) or hit["collider"] == piece:
			return true
		skip.append(hit["rid"])       # a loose thing, the ground: look past it
	return false


func _dir(v: Vector3) -> String:
	return ["south", "east", "north", "west"][posmod(roundi(atan2(v.x, v.z) / (PI * 0.5)), 4)]


func _pictures() -> void:
	get_window().size = Vector2i(1280, 720)
	var dir := ProjectSettings.globalize_path("res://.test/blockscene")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.far = 3000.0
	cam.near = 0.1
	main.add_child(cam)
	me.visible = false
	me.set_physics_process(false)
	me.global_position = _w(0, 40, 0)
	for view in VIEWS:
		Rules.set_value("base:time_of_day", float(view.get("hour", 13.0)))
		cam.look_at_from_position(_w(view["from"][0], view["from"][1], view["from"][2]), _w(view["at"][0], view["at"][1], view["at"][2]), Vector3.UP)
		cam.current = true
		city.refresh()
		await _wait(1.5)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join(str(view["name"]) + ".png"))
		print("SHOT ", view["name"])
	me.set_physics_process(true)
	me.visible = true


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
	print("BLOCKSCENE ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
