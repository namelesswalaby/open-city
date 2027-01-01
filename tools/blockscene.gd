extends Node
## Development tool: blocks that are Godot scenes (core/block_scene.gd), checked on the
## first of them, the police station.
##     -- --host --blockscene        (needs no window; with one it also saves pictures to .test/blockscene/)
## It checks that the block is read from its scene and not from a data file; that every
## piece of the scene is in the game, turned as the map turns the block and stood on level
## ground; that the models are solid where they have walls and open where they have doors
## (the front door, the rooms' doorways, the bars of the cells and their gateways, a garage bay); that the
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
	{"name": "03_lobby", "from": [-2.5, 1.8, 12.6], "at": [-14, 1.2, 6.2]},
	{"name": "04_front_desk", "from": [-10, 1.7, 11.5], "at": [-6, 1.3, 6]},
	{"name": "05_garage_and_yard", "from": [44, 7, 34], "at": [18, 2, 0]},
	{"name": "06_in_the_garage", "from": [22, 1.8, 14], "at": [22, 1.6, 0]},
	{"name": "07_back_yard", "from": [30, 9, -46], "at": [-6, 3, -14]},
	{"name": "08_from_above", "from": [10, 70, 70], "at": [0, 0, -4]},
	{"name": "09_front_at_night", "from": [-30, 5, 44], "at": [-8, 3, 8], "hour": 22.5},
	{"name": "10_hall_at_night", "from": [-2.5, 1.8, 12.6], "at": [-14, 1.2, 6.2], "hour": 22.5},
	{"name": "11_squad_room", "from": [-22.3, 2.4, 3.3], "at": [-12, 0.8, -2]},
	{"name": "12_corridor", "from": [-22, 1.7, -5.75], "at": [10, 1.5, -5.75]},
	{"name": "13_day_room", "from": [1.5, 2.5, -7.2], "at": [12, 0.8, -12]},
	{"name": "14_in_a_cell", "from": [7.9, 1.7, -15.2], "at": [7.4, 1.3, -9]},
	{"name": "15_booking", "from": [1.6, 2.5, -4.3], "at": [11, 0.8, 2.5]},
	{"name": "16_exercise_yard", "from": [26, 2.6, -13], "at": [16, 1.0, -8]},
	{"name": "17_visitation", "from": [-2.6, 1.7, 3.4], "at": [0, 1.2, -2]},
	{"name": "18_day_room_at_night", "from": [1.5, 2.5, -7.2], "at": [12, 0.8, -12], "hour": 22.5},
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
	_say(station != null and garage != null and walls == 19 and lamps.size() == 26 and stray == 0 and root.get_node_or_null("Buildings") == null,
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
		["the wall between the lobby and the block", [-13, 1.0, 6.0], [-13, 1.0, 2.0], true, station],
		["the front desk's sill", [-6.25, 0.5, 8.0], [-6.25, 0.5, 6.5], true, station],
		["the opening over the front desk", [-6.25, 1.6, 8.0], [-6.25, 1.6, 6.5], false, station],
		["the staff door behind the desk", [-6, 1.0, 5.5], [-6, 1.0, 2.5], false, station],
		["the visitors' door", [-2.1, 1.0, 5.5], [-2.1, 1.0, 2.8], false, station],
		["the corridor from end to end", [-22, 1.0, -5.75], [14, 1.0, -5.75], false, station],
		["the wall beside the jail's gate", [-4, 1.0, -5.05], [-2, 1.0, -5.05], true, station],
		["the bars of a cell", [7.2, 1.0, -12.0], [7.2, 1.0, -13.5], true, station],
		["that cell's gateway", [8.35, 1.0, -12.0], [8.35, 1.0, -13.5], false, station],
		["the wall between two cells", [5.5, 1.0, -14.5], [7.5, 1.0, -14.5], true, station],
		["the bars of a holding cell", [7.3, 1.0, 0.0], [7.3, 1.0, 2.0], true, station],
		["a holding cell's gateway", [8.6, 1.0, 0.0], [8.6, 1.0, 2.0], false, station],
		["the door from the garage into booking (the station's wall)", [16.5, 1.0, 1.0], [13.5, 1.0, 1.0], false, station],
		["the door from the garage into booking (the garage's wall)", [16.5, 1.0, 1.0], [13.5, 1.0, 1.0], false, garage],
		["the door to the exercise yard", [16, 1.0, -9.5], [13.5, 1.0, -9.5], false, station],
		["the east wall beside that door", [16, 1.0, -11.5], [13.5, 1.0, -11.5], true, station],
		["the back door", [-4, 1.0, -17.5], [-4, 1.0, -14.5], false, station],
		["the solid floors above", [-30, 5.0, -6], [-10, 5.0, -6], true, station],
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
	# Cross the wall in its own frame. The region turns the station three quarter-turns.
	var wall_stops := wall_piece != null and _stops(wall_piece, wall_piece.to_global(Vector3(0, 1, 3)), wall_piece.to_global(Vector3(0, 1, -3)))
	_say(wrong.is_empty() and wall_stops, "%d lines through the station and the garage: walls, bars and sills stop them, the doorways, the corridor, the cells' gateways and a garage bay do not%s; a length of yard wall stops one (%s)" % [
		lines.size(), "" if wrong.is_empty() else " (WRONG: %s)" % ", ".join(wrong), wall_stops])

	# 5. The player inside: stood on the floor where it was put, with that building's
	# ceiling over its head (the levelled ground alone would hold a player up, so standing
	# proves nothing about being indoors: breaking the scene on purpose showed that).
	var stood: Array = []
	var notes: Array = []
	for spot in [[-7.0, 10.5, station], [-18.2, -0.4, station], [7.0, -8.0, station], [7.9, -14.0, station], [22.0, 6.0, garage]]:
		await _put(_w(spot[0], 1.2, spot[1]))
		await _wait(1.0)
		var back: Vector3 = me.global_position - _w(spot[0], 0, spot[1])
		var feet: float = me.global_position.y - floor_y      # (the player's own zero is at its feet or its middle: either way under 1.3 m)
		var roofed := _stops(spot[2], _w(spot[0], 2.0, spot[1]), _w(spot[0], 9.0, spot[1]))
		stood.append(Vector2(back.x, back.z).length() < 0.5 and me.is_on_floor() and feet > -0.05 and feet < 1.3 and roofed)
		notes.append("%.2f m off, %.2f m above the floor, on the floor %s, under a ceiling %s" % [Vector2(back.x, back.z).length(), feet, me.is_on_floor(), roofed])
	_say(not stood.has(false), "the player put in the lobby, the squad room, the day room, a cell and the garage stands on the floor where it was put, indoors (%s)" % "; ".join(notes))

	# 6. The scene's things came out and are where the scene has them.
	var half: float = city.cell_size * 0.5
	var counts: Dictionary = {}
	var fallen: Array = []
	for e in main.entities.get_children():
		if e is Node3D and absf(e.global_position.x - o.x) <= half and absf(e.global_position.z - o.z) <= half:
			var id := str(e.get("def_id"))
			counts[id] = int(counts.get(id, 0)) + 1
			if e.global_position.y < city.height(e.global_position.x, e.global_position.z) - 0.5:
				fallen.append("%s at (%.1f, %.1f, %.1f), the ground %.1f" % [id, e.global_position.x, e.global_position.y, e.global_position.z, city.height(e.global_position.x, e.global_position.z)])
	var wanted: Dictionary = {}
	for e in block.get("entities", []):
		wanted[str(e["id"])] = int(wanted.get(str(e["id"]), 0)) + 1
	var short: Array = []
	for id in wanted:
		if int(counts.get(id, 0)) < int(wanted[id]):
			short.append("%s %d of %d" % [id, counts.get(id, 0), wanted[id]])
	var bunk_off := 99.0
	var glass_off := 99.0
	var bunk_at: Vector3 = _w(1.55, 0.295, -14.45)
	var glass_at: Vector3 = _w(-5.5, 1.7, 12.875)
	for e in main.entities.get_children():
		if str(e.get("def_id")) == "base:bunk":
			bunk_off = minf(bunk_off, e.global_position.distance_to(bunk_at))
		elif str(e.get("def_id")) == "base:glass_pane":
			glass_off = minf(glass_off, e.global_position.distance_to(glass_at))
	_say(short.is_empty() and fallen.is_empty() and int(wanted.get("base:police_car", 0)) == 4 and bunk_off < 0.3 and glass_off < 0.05,
		"the scene lists %d things of %d kinds and all are out%s, none under the ground%s; %d patrol cars (4 wanted); a cell's bunk is %.2f m from where the scene has it, the window's glass %.2f m" % [
			block.get("entities", []).size(), wanted.size(), "" if short.is_empty() else " (SHORT: %s)" % ", ".join(short), "" if fallen.is_empty() else " (FELL: %s)" % ", ".join(fallen), int(wanted.get("base:police_car", 0)), bunk_off, glass_off])

	# 7. The rooms' lamps are the city's to switch.
	city._light_rooms(root, true)
	var on := lamps.filter(func(l): return l.visible).size()
	city._light_rooms(root, false)
	var off := lamps.filter(func(l): return l.visible).size()
	city._light_cell(cell_at)
	_say(on == 26 and off == 0, "the rooms' lamps go on and off with the city's switch: %d on, then %d on" % [on, off])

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

	# 9. The yard's guard (mods/base/gates/gates.json, police_yard) stands on the ground at the yard gate, a
	# little above it at most (item 387: he was put at the gate some 10 m under the ground).
	# Every station on the map, each built in its turn and its guard stood by the gates script's own put_guard.
	var gates: Node = Hooks.get_node_or_null("base_gates")
	var guard_notes: Array = []
	var guards_ok := gates != null
	if gates != null:
		gates.set_physics_process(false)      # (its own round would take these guards away, or put its own)
		for k: Vector2i in city.cells:
			if city.cells[k]["block_id"] != ID:
				continue
			var ko: Vector3 = city.origin(k)
			await _put(Vector3(ko.x, city.height(ko.x, ko.z) + 30.0, ko.z))
			await _until(func(): return is_instance_valid(city.cells[k].get("root")) and bool(city.cells[k].get("live", false)), 10.0)
			await _wait(0.5)
			var sq = city.cells[k].get("root")
			var anchor: Node3D = gates.anchor_in(sq, str(gates.gates["police_yard"]["at"])) if is_instance_valid(sq) else null
			if anchor == null or anchor == sq:
				guards_ok = false
				guard_notes.append("%s: no yard gate in the built square" % k)
				continue
			var old = gates.guards.get("police_yard")
			if is_instance_valid(old):
				old.queue_free()
			var guard = gates.put_guard("police_yard", anchor.global_position)
			if not is_instance_valid(guard):
				guards_ok = false
				guard_notes.append("%s: no guard put (stats %s)" % [k, gates.stats])
				continue
			await _wait(1.0)
			var gp: Vector3 = (guard as Node3D).global_position
			var q := PhysicsRayQueryParameters3D.create(Vector3(gp.x, city.height(gp.x, gp.z) + 30.0, gp.z), Vector3(gp.x, gp.y - 30.0, gp.z), 1)
			if guard is CollisionObject3D:
				q.exclude = [guard.get_rid()]      # (not the top of his own head)
			var hit: Dictionary = get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
			var ground_y: float = hit["position"].y if not hit.is_empty() else city.height(gp.x, gp.z)
			var above: float = gp.y - ground_y
			var from_gate: float = Vector2(gp.x - anchor.global_position.x, gp.z - anchor.global_position.z).length()
			if not (above > -0.3 and above < 1.3 and from_gate < 9.0):
				guards_ok = false
			guard_notes.append("%s: %.2f m above the ground under him (%.1f there, the land %.1f, the gate's node at %.1f), %.1f m from the gate" % [
				k, above, ground_y, city.height(gp.x, gp.z), anchor.global_position.y, from_gate])
			guard.queue_free()
		gates.set_physics_process(true)
	_say(guards_ok and not guard_notes.is_empty(), "at each police station the yard's guard stands on the ground by the yard gate (%s)" % "; ".join(guard_notes))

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
