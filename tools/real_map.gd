extends Node
## Check: the whole of the map the player plays loads (NAM-123). One share of tools/real_map.py, which
## starts this, reads its log for errors and says PASS or FAIL for the whole.
##     godot --headless --path . tools/real_map.tscn -- --solo --map=base:region --bake=off --real-part=1/3
## The squares near the start are all that a player standing still makes the game build. This builds every
## square the map lists, and every square a road crosses, by the loader's own steps (core/city.gd,
## _build_step), takes it down and goes on to the next. Each line that begins REALMAP BAD is a fault:
##   M1 a square the map lists is missing from the city, or holds another block than the one written there;
##   M2 a block names a thing (a prop, a car, a person) that no mod has;
##   M3 a square did not get built, or not every piece of its block's scene stands in it;
##   M4 a model a square asked for is not there or cannot be read;
##   M5 a script does not load (every .gd in core/, mods/ and tools/, most of which are only read when wanted);
##   M6 a kind of thing the squares hold cannot be put in the world.
## M1, M2, M5 and M6 are the first share's. Share 1 also prints what the map holds, for tools/real_map.py's
## record. --real-only=oxgate_big_a,oxgate_porch_b: only the squares of those blocks.

const MapBuilder := preload("res://core/map_builder.gd")
const MOST_STEPS := 20000        # a square that takes more steps than this is not going to be finished

var main: Node
var city: Node
var bad := 0


func _ready() -> void:
	call_deferred("run")


func _bad(what: String) -> void:
	bad += 1
	print("REALMAP BAD %s" % what)


func run() -> void:
	main = get_parent()
	var i := 1
	var n := 1
	var only: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--real-part="):
			i = int(a.get_slice("=", 1).get_slice("/", 0))
			n = maxi(1, int(a.get_slice("/", 1)))
		elif a.begins_with("--real-only="):
			only = a.get_slice("=", 1).split(",", false)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	for f in 10:
		await get_tree().physics_frame
	city.set_physics_process(false)      # the loader held: nothing builds or takes down a square but this
	if i == 1:
		_listed()
		_things()
		_scripts()
		await _spawn()
	var squares := _squares(only)
	var built := 0
	var pieces := 0
	var began := Time.get_ticks_msec()
	var mine: Array = _share(squares, i, n)
	for k: Vector2i in mine:
		var got := _square(k)
		if got >= 0:
			built += 1
			pieces += got
		if built % 50 == 0:
			await get_tree().process_frame       # (what was let go is freed, and what the next frame was asked to do is done)
	await get_tree().process_frame
	print("REALMAP PART %d/%d: %d of %d squares built (%d in all), %d pieces stand, %d bad, %.1f s" % [
		i, n, built, mine.size(), squares.size(), pieces, bad, (Time.get_ticks_msec() - began) / 1000.0])
	city.set_physics_process(true)
	get_tree().quit()


## The squares to build, in one order on every share: those the map lists, and those a road crosses.
func _squares(only: PackedStringArray) -> Array:
	var seen := {}
	for k: Vector2i in city.cells:
		seen[k] = true
	if city.ways != null:
		for k: Vector2i in city.ways.in_cell:
			if city.cell_at(k) != null and not city.ways.strips(k).is_empty():
				seen[k] = true
	var out: Array = seen.keys()
	if not only.is_empty():
		out = out.filter(func(k): return str(city.cell_at(k).get("block_id", "")).get_slice(":", 1) in only)
	out.sort()
	return out


## Share i of n: a run of neighbours out of the squares the map lists and one out of the rest, because neighbours
## are built of the same models and a copy of the game keeps each model it has read (one in every three
## squares, spread over the map, came to 4.4 GB a share).
func _share(squares: Array, i: int, n: int) -> Array:
	var out: Array = []
	for listed in [true, false]:
		var of := squares.filter(func(k): return city.cells.has(k) == listed)
		@warning_ignore("integer_division")
		out.append_array(of.slice(of.size() * (i - 1) / n, of.size() * i / n))
	return out


## Builds square k and takes it down again. How many pieces of its scene stood, or -1.
func _square(k: Vector2i) -> int:
	var cell: Dictionary = city.cell_at(k)
	var name := "%s at (%d, %d)" % [cell.get("block_id", "open country"), k.x, k.y]
	if cell["root"] != null:
		city._unload(k, false)
	elif cell.has("building"):
		city._drop_build(k)
	while not city._to_free.is_empty():
		city._free_one()
	var b := {}
	var steps := 0
	var done := false
	while not done and steps < MOST_STEPS:
		done = city._build_step(k, true)
		steps += 1
		if cell.has("building"):
			b = cell["building"]         # (held here: the loader lets go of it with the last step)
	if not done or cell["root"] == null:
		_bad("M3 %s was not built: it stopped at %s" % [name, city.BUILD_PIECES[mini(int(b.get("stage", 0)), city.BUILD_PIECES.size() - 1)]])
		if cell.has("building"):
			city._drop_build(k)
		return -1
	var want: int = (cell["block"].get("pieces", []) as Array).size()
	var stood := 0
	for made: Array in (b.get("pc_job", {}) as Dictionary).get("out", []):
		if is_instance_valid(made[1]) and (made[1] as Node).is_inside_tree():
			stood += 1
	if stood < want:
		_bad("M3 %s: %d of its scene's %d pieces stand" % [name, stood, want])
	for path: String in b.get("models", []):
		var copy: Node = Mods.model(path)
		if copy == null:
			_bad("M4 %s: no model %s" % [name, path.get_file()])
		else:
			copy.free()
	city._unload(k, false)
	while not city._to_free.is_empty():
		city._free_one()
	return stood


## M1, and what the map holds: each block with its squares, its pieces and its things.
func _listed() -> void:
	var map: Dictionary = city.map
	var due := {}
	var grid: Dictionary = map.get("grid", {})
	var legend: Dictionary = map.get("legend", {})
	var rows: Array = grid.get("rows", [])
	for z in rows.size():
		for x in str(rows[z]).length():
			if legend.has(str(rows[z])[x]):
				due[Vector2i(x + int(grid["origin"][0]), z + int(grid["origin"][1]))] = str(legend[str(rows[z])[x]])
	for c: Dictionary in map.get("cells", []):
		due[Vector2i(int(c["at"][0]), int(c["at"][1]))] = str(c["block"])
	var holds := {}
	for k: Vector2i in due:
		var cell = city.cells.get(k)
		if cell == null:
			_bad("M1 %s at (%d, %d) is on the map and not in the city" % [due[k], k.x, k.y])
			continue
		if str(cell["block_id"]) != due[k]:
			_bad("M1 (%d, %d) is written as %s and is %s in the city" % [k.x, k.y, due[k], cell["block_id"]])
			continue
		if not holds.has(due[k]):
			var block: Dictionary = cell["block"]
			holds[due[k]] = [0, (block.get("pieces", []) as Array).size(), (block.get("buildings", []) as Array).filter(func(b): return not b.get("piece", false)).size(), MapBuilder.entities(block).size()]
		holds[due[k]][0] += 1
	var ways := 0
	var metres := 0.0
	for w: Dictionary in map.get("ways", []):
		ways += 1
		var run_of: Array = w.get("run", [])
		for p in run_of.size() - 1:
			metres += Vector2(run_of[p][0], run_of[p][1]).distance_to(Vector2(run_of[p + 1][0], run_of[p + 1][1]))
	print("REALMAP HOLDS %s" % JSON.stringify({"blocks": holds, "ways": ways, "ways_km": snappedf(metres / 1000.0, 0.1),
		"roads": (map.get("roads", []) as Array).size(), "lines": (map.get("lines", []) as Array).size(),
		"homes": (map.get("homes", []) as Array).size(), "rivers": (map.get("rivers", []) as Array).size(),
		"waters": (map.get("waters", []) as Array).size(), "earthworks": (map.get("earthworks", []) as Array).size()}))


var ids := {}                    # a thing's id -> the first block that has one

## M2: everything a block puts out is something a mod has.
func _things() -> void:
	var seen := {}
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		if seen.has(cell["block_id"]):
			continue
		seen[cell["block_id"]] = true
		for e: Dictionary in MapBuilder.entities(cell["block"]):
			var id := str(e.get("id", ""))
			if not ids.has(id):
				ids[id] = cell["block_id"]
				if not Mods.defs.has(id):
					_bad("M2 %s puts out a %s, which no mod has" % [cell["block_id"], id])


## M5: every script loads.
func _scripts() -> void:
	var count := 0
	for top in ["res://core", "res://mods", "res://tools"]:
		for path: String in _files(top, "gd"):
			count += 1
			var s := load(path) as GDScript
			if s == null or not s.can_instantiate():
				_bad("M5 the script %s does not load" % path.trim_prefix("res://"))
	print("REALMAP SCRIPTS %d" % count)


func _files(dir: String, ext: String) -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() == ext:
			out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_files(dir.path_join(d), ext))
	return out


## M6: one of each kind of thing is put in the world, high over the start, and taken away.
func _spawn() -> void:
	var made := 0
	var at: Vector3 = main.local_player().global_position + Vector3(0, 300, 0)
	for id: String in ids:
		if not Mods.defs.has(id):
			continue
		var node: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis.IDENTITY, at)})
		if node == null:
			_bad("M6 a %s (%s has one) cannot be put in the world" % [id, ids[id]])
			continue
		made += 1
		node.queue_free()
		await get_tree().process_frame
	print("REALMAP THINGS %d kinds" % made)
