extends Resource
## A square kept in a file: the kept city, step 1 (Ada's design, the DEVLOG's Iteration 175,
## section 3). The street's part (the piece `ways.build` makes): read off the nodes the piece
## built, written as a binary resource under user://baked/<map>/<x>_<z>.res, and put back in
## the tree in place of building it again. Since step 4 (Iteration 198), F5: the square's
## heights and its ground's look too. The file is opened once, at the square's first piece
## (city.gd, _square_file): its heights are the square's at once (no heights job), its look is
## given to the ground's material, and the ground's points are made from the heights on another
## thread (square.gd, _ground_job). The ground's solid is not kept (K0: adding it costs the same
## however it was made). A listed square with no way is kept too, for its heights and look.
## Since Iteration 199, the street things' piece (lamps, street furniture, wires, lights, the
## breakable ones' bodies) too, read and put back by the same code as the street's. The file is
## read off as the square is built (the street at "street", its street things at "street
## things") and written once, in a slice of its own after the street things (city.gd,
## _write_square). Since Iteration 201, the trees' piece too (their batches' models are named
## "tree:<file>"; trees drawn plain for a missing model are refused), and the file is written in
## a slice of its own after the trees. Since Iteration 213, the buildings piece too (read off at
## "buildings" once its last share is made, its scene's pieces stood and its rooms lit; put back
## a share a frame, put_begin / put_more, and the rooms lit again): its names are from Iterations 203 and 205, the
## buildings' one material "buildings", the room lamps' fittings "fitting:<rrggbb>", and a block
## scene's pieces (its models' and its own meshes and solids "res:<file>::<part>", their surfaces'
## shared Look material "look"). A buildings piece that cannot be kept (a scripted piece, as the
## mill falls' banks) leaves the rest of the square kept: buildings_kept false, built live.
##
## The rules it keeps (section 3):
## F1 named, not held: no material, model, mesh of a model, or script is inside the file.
##    The ways' material is "ways", a telegraph wire's "wire:<colour>", a batch's model
##    "street:<kind>" or "lamp:<model file>", and a breakable thing's script is a row's kind.
##    A piece with a material or model nobody can name is refused (read_street says why).
## F2 made geometry is held (the ways' mesh, the decks' and kerbs' shapes); placed things are
##    rows (a batch's places, a breakable thing's key and place).
## F6 the street is one piece, put in the tree in one slice, under the loader's own ceiling.
## F7 a file is read only if its stamp is the one this machine works out now (step 2, below).
## F8 read on the main thread for now; threads are for a later step.
## Nodes of a kind this file does not know are never dropped: the piece is refused.
##
## The stamp (section 4; the kept city, step 2). A square's stamp is a hash of two parts:
##   the world's part (world_part): this file's form, Godot's version, the code of the scripts
##     that shape a square (SHAPERS; code_hash: their comments left out, item 372), the map's settings that are not places (MAP_PLACES are
##     left out: the squares' own parts read them), the ways' looks, the street things and the
##     mods that are on, and every switch on the command line that is not known to leave a
##     square as it is (ARGS_KEPT_OUT): a check's made fault builds squares of its own stamp;
##   the square's own part (inputs_of, the design's _bake_inputs): the land of the 5 x 5
##     squares round it (corners, levels, pads, roughness, water: a way's edge reads the land of
##     the square next door, whose heights read the square next to that), the blocks and turns
##     of the nine, what the map's earthworks cut there and which district each of the 25 is in (card
##     H03: core/earthworks.gd and core/districts.gd, part_of), every stretch of way that crosses or shapes those 25 (its numbers, its ends'
##     places, its way's lanes and widths, the junction records at both its ends and the ways
##     their arms belong to), the junction records drawn in the nine, the ways' switches that a
##     check may turn off while the game runs, and the hash of every model file the ways' looks
##     there name.
## The index (index.res in the same folder): the world's part, a fingerprint of every file the
## map is built from (fed_part: each file of the mods that are on and each shaping script, by
## size and time), and each kept square's stamp. On a start where both are what the index says,
## a square's stamp is taken from the index and not worked out. K3 (tools/bake.gd) holds that a
## change moves the stamp of every square whose street it changes.

const FORM := 9                    # (8: no stamp in the file's first line. 1: the ways' mesh as arrays, which drift; never read. 2: no stamp. 3: the street alone. 4: no street things. 5: no trees. 6: no buildings. 7: no shaped banks)
const SHAPERS := ["res://core/ways.gd", "res://core/junctions.gd", "res://core/map_builder.gd", "res://core/building_detail.gd",
	"res://core/block_scene.gd", "res://core/land.gd", "res://core/earthworks.gd", "res://core/look.gd", "res://core/street_piece.gd", "res://core/square.gd",
	"res://core/city_shape.gd", "res://core/baked.gd", "res://core/batch.gd", "res://core/shopfront.gd",
	"res://core/blocks/stand_at.gd", "res://mods/base/ways/laid_ground.gd"]   # (not core/city.gd since item 392: what it shaped is in city_shape.gd)
## (Item 811: "legend" and "cells", which block stands where, are read by the squares' own parts too:
## each stamps its own and its eight neighbours' blocks (inputs_of), and a block's reach past them
## (a compound's fence, a district's dress) is written into its own cell's block, which is stamped.
## Before, every block placed made every kept square of the city stale.)
const MAP_PLACES := ["grid", "legend", "cells", "roads", "main_roads", "waters", "rivers", "canals", "ways", "heights", "spawn", "extent",
	"earthworks", "districts"]   # (2026-12-23, card H03: the land's cuts and the districts, which the squares' own parts read too, inputs_of. Before, every stretch of water dug made every kept square of every player's map stale)
## The map's settings no shaping script reads (item 811): the big map's look and places
## (core/map_view.gd), the way a new player faces (core/main.gd) and the PC's notes of its region's
## rules (tools/make_region.py: "nothing reads it"). A shaping script that comes to read one takes it off here.
const MAP_UNREAD := ["map_view", "spawn_yaw", "region_rules"]
## Switches known to leave every square as it is (anything else on the command line is part of the stamp).
const ARGS_KEPT_OUT := ["--host", "--join", "--port=", "--name=", "--ui", "--dump=", "--bake", "--ahead", "--only=", "--secs=",
	"--fps=", "--solo", "--lag=", "--bot", "--no-predict", "--title", "--autotest", "--stream-", "--car-volume=", "--radio-volume", "--map=",
	"--bake-part=", "--bake-fault=part",   # (tools/bake.py's shares: their files are a plain start's)
	"--bake-title", "--bake-fault=title",  # (core/bake_ahead.gd: when a square is baked, not what it is)
	"--middle", "--middle-fault=",        # (core/middle.gd: the tiles are made from the squares, never the squares from them)
	"--draws", "--draws-max=", "--draws-fault=",   # (tools/draws.gd: a batch's draw distance is set on the node, never kept in the file)
	"--bake-fault=maindisk", "--disk-as-is",   # (which thread reads the kept files: tools/ahead.gd, ST11 and ST13)
	"--stamp-fault=",                      # (the made faults of the stamps' files on another thread, item 537: when a file is hashed, not what is built)
	"--heliframes", "--heliframes-",       # (tools/heli_frames.gd: it flies over the city, it makes none of it)
	"--keptback-again",                    # (tools/kept_back.gd: the next session of the same check must work out the same stamps)
	"--longdrive", "--longdrive-from=", "--longdrive-route=", "--longdrive-speed=", "--render-scale=", "--uncapped"]   # (tools/longdrive.gd: where it drives and how it draws; P101: each new switch made every square stale)
const StreetPiece := preload("res://core/street_piece.gd")
const Look := preload("res://core/look.gd")
const Batch := preload("res://core/batch.gd")
const BuildingDetail := preload("res://core/building_detail.gd")
const MapBuilder := preload("res://core/map_builder.gd")
const NightGlass := preload("res://core/blocks/night_glass.gd")
const BlockScene := preload("res://core/block_scene.gd")
## The painted kinds that name their own materials (item 817): each has kept_name(material, the
## look it was made from) -> a name or "", and kept_material(name, look) -> that material or null.
## Item 819's signs add theirs here.
const PAINTED_KINDS := [NightGlass]
## The scripts a block scene's piece may carry into a kept file (2026-12-23: a square with a building of Oxgate's that
## lights its own windows was refused its buildings every time, and built live at every visit).
## DONE: what the script does is done once, before the square is read, and stands in the nodes it left: kept without it.
## AGAIN: kept as its own settings, and what it does (its _ready) is done again once its whole piece is back: it works on
## the piece's other nodes, so not before they are there.
const SCRIPTS_DONE := ["res://core/blocks/stand_at.gd", "res://mods/base/ways/laid_ground.gd"]
const SCRIPTS_AGAIN := ["res://core/blocks/night_glass.gd", "res://core/blocks/glow.gd"]
static var fault_scripts := "--keptscripts-break=refused" in OS.get_cmdline_user_args()    # any script but a street piece's refuses the square, as before (tools/kept_scripts.gd must FAIL)
static var fault_again := "--keptscripts-break=dark" in OS.get_cmdline_user_args()          # what a kept script does is not done again (it must FAIL)

@export var form := 0               # (set to FORM when written: Godot does not write a value that is its default, so an old file would read as new)
@export var square := Vector2i.ZERO
## The street piece's nodes, parents first: [{kind, name, parent, xform, groups, layer, mask, meta, ...}, ...].
@export var street: Array = []
## The square root's own metadata that the piece set ("street_pieces", as rows: key -> [batch's index, copy, piece's index]).
@export var street_rows: Dictionary = {}
## F5: the square's heights exactly as cell["heights"] holds them (its widest grid, 3 squares past
## each edge, from its pad), and the values its ground's material is given (core/square.gd,
## _ground_look). The ground's mesh is made from the heights on another thread; its solid as today.
@export var heights := PackedFloat32Array()
@export var ground: Dictionary = {}
## The street things' piece (lamps, street furniture, their wires and lights, the breakable ones'
## bodies), kept as the street's is: its nodes, and its rows ("street_pieces" of its own).
@export var things: Array = []
@export var things_rows: Dictionary = {}
## The trees' piece (each scatter's "Trees" body: its trunks' solids and a batch a kind of tree).
@export var trees: Array = []
## The buildings piece (every building's stand-in and solid, the one "Buildings" mesh, the room
## lamps and their fittings, a block scene's pieces stood), and whether it was kept at all.
@export var buildings: Array = []
@export var buildings_kept := false
## A square's file: the stamp it was built under. The index: the world's part.
@export var stamp := ""
## The index only: the fingerprint of the files the map is built from, and each kept square's stamp.
@export var fed := ""
@export var stamps: Dictionary = {}


static var tag := ""                  # --bake-dir=<name>: a cache of its own (a cold run without emptying the usual one)
static var fault_k3 := false          # --bake-fault=k3: inputs_of leaves out the neighbours (K3 must FAIL)
static var fault_map := false         # --bake-fault=map: which block stands where counts in the world part again, as before item 811 (K3 must FAIL)
static var fault_names := false       # --bake-fault=names: "buildings" gives back a copy of the material (K1 names must FAIL)
static var fault_k7 := false          # --bake-fault=k7: a kept square's street things put back without the broken list (K7 must FAIL)
static var fault_tint := "--painted-break=kept" in OS.get_cmdline_user_args()     # (tools/painted.gd: a kept copy's wall tint dropped, as before item 809)
static var fault_kept_lit := "--keptpaint-break=lit" in OS.get_cmdline_user_args()   # (tools/kept_painted.gd: a lit surface comes back unlit, as before item 817)
static var fault_kept_far := "--keptpaint-break=far" in OS.get_cmdline_user_args()   # (tools/kept_painted.gd: the draw distances and box dropped, as before item 817)
static var fault_far_lost := "--keptpaint-break=lost" in OS.get_cmdline_user_args()   # (tools/kept_painted.gd: a far version whose file cannot be read leaves the near cut off at its switch, as before item 817 run 2)
static var fault_pieces := false    # --bake-fault=pieces: "look" gives back a copy (K1 names and K1 same scene pieces must FAIL)
static var fault_dig := false        # --bake-fault=dig: a square's own part says nothing of the earthworks and districts (K3 must FAIL)
static var fault_code := false       # --bakestamp-break: a shaping script's code left out of the stamp (tools/bake_stamp.gd must FAIL)
static var edits: Dictionary = {}     # tools/bake_stamp.gd: a script path -> [[text, its replacement ("" before it: added at the end)], ...] read as if the file said so
static var _owners: Dictionary = {}   # a model or block scene file -> itself, held so that the parts named in it ("res:") stay loaded
static var _world := ""               # this run's world part (worked out once)
static var _world_of := ""            # (the map it was worked out for)
static var _md5: Dictionary = {}      # a model file -> its hash, once a run
static var _index = null              # the index read at the start (null: none, or not trusted)
static var _trusted := false          # the index's world and fed parts are this run's: its stamps hold
static var _seen: Dictionary = {}     # square -> stamp: what this run worked out or wrote
static var _stamp_ms := [0, 0.0, 0.0] # stamps worked out: [n, ms, most]
static var _hash_ms := [0, 0.0, 0.0, ""]  # model and scene files hashed for the stamps: [n, ms, most, the file that took it]
static var _cache_cell: Dictionary = {}   # square -> the hash of its land (inputs_of)
static var _cache_block: Dictionary = {}  # square -> the hash of its block and turn
static var _cache_rec: Dictionary = {}    # a junction's place -> [the hash of its record, its arms' ways]
static var _cache_way: Dictionary = {}    # a way -> [the hash of its row and look, the model files its look names]


static func _sha(data: Variant) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(var_to_bytes(data))
	return h.finish().hex_encode()


## The world's part of every stamp (see the top of this file).
static func world_part(city: Node) -> String:
	var map_name := str(city.map.get("name", ""))
	if _world != "" and _world_of == map_name:
		return _world
	var parts: Array = [FORM, Engine.get_version_info().get("string", "")]
	for p: String in SHAPERS:
		parts.append([p, code_hash(p)])
	var settings := {}
	for key in city.map:
		if fault_map or not (MAP_PLACES.has(key) or MAP_UNREAD.has(key)):
			settings[key] = city.map[key]
	parts.append(settings)
	parts.append(Mods.data("ways"))
	parts.append(Mods.data("street"))
	parts.append(Mods.data("facades"))     # (which facade a building wears is chosen from the table, and drawn into the buildings' mesh)
	parts.append(Mods.data("shopfronts"))  # (a shop's sign is drawn into the buildings' mesh from these and the brands: item 284)
	parts.append(Mods.data("brands"))
	var mods: Array = []
	for m: Dictionary in Mods.mods:
		mods.append([str(m.get("id", "")), str(m.get("version", ""))])
	parts.append(mods)
	parts.append(args_part())
	_world = _sha(parts)
	_world_of = map_name
	return _world


## A shaping script's part of the stamp (item 372): the hash of its code, not of its bytes. Its
## comments, the spaces at the ends of its lines, its blank lines and its line endings are left
## out (code_part), so an update that changes only those keeps every kept square; any other
## change, a character inside a string included, moves the stamp. Before item 372 it was the
## file's md5, and a comment made every square on every player's machine stale.
static func code_hash(path: String) -> String:
	var text := FileAccess.get_file_as_string(path)
	for e: Array in edits.get(path, []):          # (tools/bake_stamp.gd: a build that differs from this one by an edit)
		text = text.replace(e[0], e[1]) if e[0] != "" else text + e[1]
	if fault_code:
		return "-"                                # (--bakestamp-break: the stamp ignores the code; its check must FAIL)
	return _sha(code_part(text))


## GDScript's code with what cannot change what it does taken out: each `#` comment (a `#`
## inside a string, one-quoted or three-quoted, is kept), then the spaces at a line's end, and
## blank lines. A line that begins or ends inside a three-quoted string (a shader's text) is
## kept exactly as it is. Line endings are read as "\n" (a checkout with Windows ones is the
## same code).
static func code_part(text: String) -> String:
	var out := PackedStringArray()
	var open := ""                                # the three-quote string still open at a line's end
	for line: String in text.replace("\r\n", "\n").split("\n"):
		if open == "" and line.find("#") < 0 and line.find("\"") < 0 and line.find("'") < 0:
			line = line.strip_edges(false, true)
			if line != "":
				out.append(line)
			continue
		var began_in := open != ""
		var s := open                             # the string the scan is in ("" none)
		var cut := line.length()
		var i := 0
		while i < line.length():
			var c := line[i]
			if s != "":
				if c == "\\":
					i += 2                        # (an escaped character, a quote included, never ends the string)
				elif line.substr(i, s.length()) == s:
					i += s.length()
					s = ""
				else:
					i += 1
			elif c == "#":
				cut = i
				break
			elif c == "\"" or c == "'":
				s = c.repeat(3) if line.substr(i, 3) == c.repeat(3) else c
				i += s.length()
			else:
				i += 1
		open = s if s.length() == 3 else ""       # (a one-quote string does not run past its line)
		line = line.substr(0, cut)
		if began_in or open != "":
			out.append(line)
		else:
			line = line.strip_edges(false, true)
			if line != "":
				out.append(line)
	return "\n".join(out)


## The switches on the command line that are part of the stamp.
static func args_part() -> Array:
	var out: Array = []
	for a: String in OS.get_cmdline_user_args():
		var kept_out := false
		for p: String in ARGS_KEPT_OUT:
			if a == p or (p.ends_with("=") or p.ends_with("-")) and a.begins_with(p) or a.begins_with(p + "="):
				kept_out = true
				break
		if not kept_out:
			out.append(a)
	out.sort()
	return out


## The ways' switches a check may turn off while the game runs (core/ways.gd), and the city's.
static func switches(city: Node) -> Array:
	var w = city.ways
	if w == null:
		return [city.fault_heights, city.keep_off_ways]
	return [w.kerb_gap, w.kerb_solid, w.kerb_grind_marks, w.kerb_clear, w.cut_junctions, w.things_clear, w.fit_rails,
		w.carry_rails, w.draw_junctions, w.corner_pieces, w.join_short, w.ring_corners, w.cut_into_land, w.cut_walls,
		w.deck_lift, w.deck_ceiling, w.junction_paint, city.fault_heights, city.keep_off_ways]   # (junction_paint: the ground's look reads it, F5)


## The fingerprint of the files the map is built from: each file of the mods that are on and
## each shaping script, by path, size and time (cheap enough for every start: no file is read).
static func fed_part() -> String:
	var rows: Array = []
	var dirs: Array = []
	for m: Dictionary in Mods.mods:
		dirs.append(str(m.get("dir", "")))
	dirs.append("res://core")
	while not dirs.is_empty():
		var d: String = dirs.pop_back()
		var da := DirAccess.open(d)
		if da == null:
			continue
		for sub in da.get_directories():
			if not sub.begins_with("."):
				dirs.append(d.path_join(sub))
		for f in da.get_files():
			if f.ends_with(".import") or f.ends_with(".uid"):
				continue
			var p := d.path_join(f)
			rows.append([p, FileAccess.get_size(p), FileAccess.get_modified_time(p)])
	rows.sort()
	return _sha([FORM, rows])


static var _deferring := false        # item 490: collecting the files a stamp needs hashed (warm), none read
static var _want: Dictionary = {}     # the files collected
static var _slice_path := ""          # the file being hashed a chunk at a time
static var _slice_file: FileAccess = null
static var _slice_ctx: HashingContext = null
static var _slice_ms := 0.0


## Item 490: the idle bake's slowest piece was a stamp reading a whole model file for its hash
## (up to 886 ms for one). Called before expected() in play: finds the files square k's stamp
## needs hashed and hashes them 512 KB at a time inside usec. True when k's stamp is now cheap.
## The hash is the same md5, so the stamps and the kept cache are unchanged.
static func warm(city: Node, k: Vector2i, usec: int) -> bool:
	if _seen.has(k) or _world == "":
		return true
	if _index == null:
		_open_index(city)
	if _trusted and _index.stamps.has(k):
		return true
	var began := Time.get_ticks_usec()
	while true:
		if _slice_file == null:
			if _want.is_empty():
				_deferring = true
				inputs_of(city, k)
				_deferring = false
				if _want.is_empty():
					return true
			var p: String = _want.keys()[0]
			_want.erase(p)
			if _md5.has(p):
				continue
			if not FileAccess.file_exists(p):
				_md5[p] = "-"
				continue
			_slice_path = p
			_slice_file = FileAccess.open(p, FileAccess.READ)
			_slice_ms = 0.0
			if _slice_file == null:
				_md5[p] = "-"
				continue
			_slice_ctx = HashingContext.new()
			_slice_ctx.start(HashingContext.HASH_MD5)
		var a := Time.get_ticks_usec()
		_slice_ctx.update(_slice_file.get_buffer(524288))
		_slice_ms += (Time.get_ticks_usec() - a) / 1000.0
		if _slice_file.eof_reached():
			_md5[_slice_path] = _slice_ctx.finish().hex_encode()
			_slice_file = null
			_slice_ctx = null
			_hash_ms[0] += 1
			_hash_ms[1] += _slice_ms
			if _slice_ms > float(_hash_ms[2]):
				_hash_ms[2] = _slice_ms
				_hash_ms[3] = _slice_path
		if Time.get_ticks_usec() - began >= usec:
			return false
	return true


# --- the files a stamp needs hashed, on another thread (item 537) ---
# On the first start after an update no kept stamp is trusted, and the first square to need a model
# file had it hashed on the main thread: up to 551 ms in one frame (item 490 cut the same cost in
# slices, for the idle bake alone). Now the loader asks for a square's files when it begins it
# (stamp_ask), one task at a time hashes them (hash_pump, as Mods.models_pump reads models), and
# the square waits at "heights" (city.gd, _stamp_waiting). The task touches only the files and its
# own job, under the job's mutex. The main thread never waits for it but at the end (hash_finish): a square wanted at
# once, or a file the task did not give back, is hashed there and then, as before.
static var _scene_models: Dictionary = {}   # a block's scene file -> the model files it names, once a run
static var _put_off := 0              # how many times a stamp met a file not hashed yet (_deferring)
static var _hash_asked: Dictionary = {}   # files asked for and not back: path -> true
static var _hash_queue: Array = []    # those not given to a task yet
static var _hash_job: Dictionary = {} # the task out: {"task", "mutex", "paths", "known", "out", "named", "ms", "stop"}
static var _hash_off := [0, 0.0, 0]   # hashed on the other thread: [files, ms, files it lost]
static var fault_hash := ""           # --stamp-fault=main|late|lost|dash: hashed on the main thread as before; the task held back; its answers thrown away; "-" kept in a block's part


## Square k's stamp made cheap: worked out now if every file it needs is hashed; otherwise those
## files are asked for and given back (hash_ready says when they are here).
static func stamp_ask(city: Node, k: Vector2i) -> Array:
	if _seen.has(k) or fault_hash == "main":
		return []
	if _index == null:
		_open_index(city)
	if _trusted and _index.stamps.has(k):
		return []
	var began := Time.get_ticks_usec()
	var was := _want                      # (warm()'s own list, left as it is)
	_want = {}
	_deferring = true
	var inputs := inputs_of(city, k)
	_deferring = false
	var files: Array = _want.keys()
	_want = was
	if files.is_empty():
		_seen[k] = _stamp_from(city, inputs, began)
	for p: String in files:
		if not _hash_asked.has(p):
			_hash_asked[p] = true
			_hash_queue.append(p)
	return files


## Are these files hashed (or given up by the task, and so read by whoever needs them)?
static func hash_ready(files: Array) -> bool:
	for p: String in files:
		if _hash_asked.has(p):
			return false
	return true


## Is nothing asked for still out?
static func hash_idle() -> bool:
	return _hash_asked.is_empty()


## Once a frame: what the task has hashed taken in, and the next one begun.
static func hash_pump() -> void:
	if not _hash_job.is_empty():
		var over := WorkerThreadPool.is_task_completed(int(_hash_job["task"]))   # (asked first: what it writes before it ends is then all here)
		var m: Mutex = _hash_job["mutex"]
		m.lock()
		var out: Dictionary = _hash_job["out"]
		var named: Dictionary = _hash_job["named"]
		_hash_job["out"] = {}
		_hash_job["named"] = {}
		m.unlock()
		_scene_models.merge(named)
		for p: String in out:
			if not _md5.has(p):
				_md5[p] = out[p]
			_hash_asked.erase(p)
			_hash_off[0] += 1
		if not over:
			return
		WorkerThreadPool.wait_for_task_completion(int(_hash_job["task"]))
		_hash_off[1] += float(_hash_job["ms"])
		for p: String in _hash_job["paths"]:
			if _hash_asked.erase(p):
				_hash_off[2] += 1         # (not given back: read on the main thread by the square that needs it)
		_hash_job = {}
	var paths: Array = []
	for p: String in _hash_queue:
		if _md5.has(p):
			_hash_asked.erase(p)          # (hashed meanwhile by a square wanted at once)
		else:
			paths.append(p)
	_hash_queue = []
	if not paths.is_empty():
		_hash_job = {"task": 0, "mutex": Mutex.new(), "paths": paths, "known": _md5.duplicate(), "out": {}, "named": {}, "ms": 0.0, "stop": false, "fault": fault_hash}
		_hash_job["task"] = WorkerThreadPool.add_task(_hash_files.bind(_hash_job), true, "stamp files")   # (high priority: the low ones share a third of the pool, one thread on a small machine, and the heights a square built at once waits for are among them)


## On the other thread: the files hashed one after another, each given back as it is done; a block's
## scene is read for the models it names, and given back once they and their .import files are.
static func _hash_files(job: Dictionary) -> void:
	var m: Mutex = job["mutex"]
	var began := Time.get_ticks_usec()
	for p: String in job["paths"]:
		if job["fault"] == "late":
			for n in 40:                  # (the made fault: 2 s a file, let go at once when told to stop)
				OS.delay_msec(50)
				m.lock()
				var told: bool = job["stop"]
				m.unlock()
				if told:
					break
		m.lock()
		var stop: bool = job["stop"]
		m.unlock()
		if stop:
			break
		var got := {}
		var models: Array = []
		if p.get_extension() == "tscn":
			models = _models_named(p)
			for model: String in models:
				m.lock()
				stop = job["stop"]
				m.unlock()
				if stop:
					return            # (a scene names up to 16 models: not all of them first)
				for f: String in [model, model + ".import"]:
					if not job["known"].has(f):
						got[f] = FileAccess.get_md5(f) if FileAccess.file_exists(f) else "-"
						job["known"][f] = true
		got[p] = FileAccess.get_md5(p) if FileAccess.file_exists(p) else "-"
		if job["fault"] != "lost":
			m.lock()
			job["out"].merge(got)
			if p.get_extension() == "tscn":
				job["named"][p] = models
			m.unlock()
	job["ms"] = (Time.get_ticks_usec() - began) / 1000.0


## The task told to stop and waited for (one file at most), and what was asked for let go: when the
## city goes (a task still running as the program quits is an error), and before forget().
static func hash_finish() -> void:
	if not _hash_job.is_empty():
		var m: Mutex = _hash_job["mutex"]
		m.lock()
		_hash_job["stop"] = true
		m.unlock()
		WorkerThreadPool.wait_for_task_completion(int(_hash_job["task"]))
		_hash_job = {}
	_hash_queue = []
	_hash_asked.clear()


## What was hashed on the other thread: [files, ms, files it lost].
static func hash_off_stats() -> Array:
	return _hash_off


static func _model_md5(path: String) -> String:
	if _deferring and not _md5.has(path):
		_want[path] = true
		_put_off += 1
		return "-"
	if not _md5.has(path):
		var a := Time.get_ticks_usec()
		_md5[path] = FileAccess.get_md5(path) if FileAccess.file_exists(path) else "-"
		var ms := (Time.get_ticks_usec() - a) / 1000.0
		_hash_ms[0] += 1
		_hash_ms[1] += ms
		if ms > float(_hash_ms[2]):
			_hash_ms[2] = ms
			_hash_ms[3] = path
	return _md5[path]


## The square's own part of its stamp (the design's _bake_inputs(k)): everything square k's
## street is built from that is not in the world's part. See the top of this file.
static func inputs_of(city: Node, k: Vector2i) -> Array:
	var reach := 0 if fault_k3 else 2         # (the made fault: the neighbours left out)
	var near := 0 if fault_k3 else 1
	var land: Array = []
	for j in range(-reach, reach + 2):          # the corners of the 5 x 5
		for i in range(-reach, reach + 2):
			land.append(city.corner_height(k + Vector2i(i, j)))
	var cells: Array = []
	var segs := {}
	var w = city.ways
	# The ground's look (F5) reads the roads at the square's corners and the lanes that arrive at
	# them (sides, stops, ranks), and its land's colour.
	var roads: Array = [str(city.land_at(k).get("color", ""))]
	for j in range(-1, 3):
		for i in range(-1, 3):
			var c := k + Vector2i(i, j)
			var r = city.roads.get(c)
			roads.append([c, _plain(r)])
			if r is Dictionary:
				for o in r:
					roads.append(_plain(city._ranks.get(city._road_key(c, o))))
	cells.append(_sha(roads))
	for j in range(-reach, reach + 1):
		for i in range(-reach, reach + 1):
			var q := k + Vector2i(i, j)
			var cell = city.cells.get(q)
			if cell == null and city.has_country:
				cell = city.cell_at(q)
			if not _cache_cell.has(q):
				var e: Array = [q, city.water_of(q), city._lake_banks.get(q)]
				if not fault_dig:
					e.append(city.earth.part_of(q) if city.earth != null else [])
					e.append(city.districts.part_of(q) if city.districts != null else [])
				if cell != null:
					if float(cell["rough"]) > 0.0 and not cell.has("rough_at"):
						city._make_rough(q)
					if not cell["level"] and not cell.has("pads"):
						city._make_pads(q)
					e.append_array([cell["level"], float(cell["pad"]), float(cell["rough"]), cell.get("rough_at"), cell.get("pads"), cell.get("pad_grid")])
				_cache_cell[q] = _sha(e)
			cells.append(_cache_cell[q])
			if cell != null and absi(i) <= near and absi(j) <= near:
				if not _cache_block.has(q):
					var before := _put_off
					var part := _sha([str(cell["block_id"]), int(cell.get("turn", 0)), _block_part(cell["block"])])
					if _put_off == before or fault_hash == "dash":
						_cache_block[q] = part
					else:                    # (item 537: "-" stands in it for a file not hashed yet, so it is not kept: kept, it gave the square another stamp, and its good file was stale)
						cells.append(part)
				if _cache_block.has(q):
					cells.append(_cache_block[q])
			if w != null:
				for id in w.in_cell.get(q, PackedInt32Array()):
					segs[id] = true
				if w.near.has(q):
					var g = w._grid.get(q)
					if g == null:
						g = w._make_grid(q)
					for here: PackedInt32Array in g:
						for id in here:
							segs[id] = true
	var ways: Array = []
	var models: Dictionary = {}
	if w != null:
		var recs = w.junction_records()
		var ids: Array = segs.keys()
		ids.sort()
		var way_rows := {}
		for id: int in ids:
			var s: PackedFloat32Array = w._ready_seg(id)
			var ends: Array = w.seg_keys[id]
			var key = city._road_key(ends[0], ends[1])
			var row: Array = [id, s, ends, int(w.seg_way[id]), w.cut_seg.has(id), w._clip_from.get(key), w.edges.get(key)]
			way_rows[int(w.seg_way[id])] = true
			for end: Vector2i in ends:
				row.append([w.flat(end), w.given.get(end), city.roads.get(end)])
				var rec = recs.records.get(end) if recs != null else null
				if rec != null:
					row.append(_rec_part(rec, way_rows))
			ways.append(row)
		for j in range(-near, near + 1):
			for i in range(-near, near + 1):
				for rec: Dictionary in w._junctions_in.get(k + Vector2i(i, j), []):
					ways.append(_rec_part(rec, way_rows))
		var wkeys: Array = way_rows.keys()
		wkeys.sort()
		for wi: int in wkeys:
			if not _cache_way.has(wi):
				var way: Dictionary = w.list[wi]
				var look: Dictionary = w.look_of(str(way.get("kind", "")))
				var found := {}
				_models_in(city, look, str(city.map.get("mod_dir", Mods.dir_of("base"))), found)
				_cache_way[wi] = [_sha([wi, way.get("name"), way.get("kind"), way.get("lanes"), way.get("median"), way.get("speed"), way.get("rank"),
					way.get("one_way"), way.get("closed"), way.get("width"), _plain(look)]), found]
			ways.append(_cache_way[wi][0])
			models.merge(_cache_way[wi][1])
	# The tree models the square's own scatters plant (their size places each tree: Iteration 201).
	var own = city.cells.get(k)
	if own == null and city.has_country:
		own = city.cell_at(k)
	if own != null:
		for sc in own["block"].get("scatter", []):
			if sc is Dictionary and str(sc.get("kind", "tree")) == "tree":
				for kind: Dictionary in city.tree_kinds(k, sc):
					models[str(kind["path"])] = true
	var mk: Array = models.keys()
	mk.sort()
	var model_rows: Array = []
	for p: String in mk:
		model_rows.append([p, _model_md5(p)])
	return [k, land, cells, ways, model_rows]


## A junction record's hash (once a run), and the ways of its arms noted.
static func _rec_part(rec: Dictionary, way_rows: Dictionary) -> String:
	var at = rec.get("at")
	if not _cache_rec.has(at):
		var arms: Array = []
		for arm: Dictionary in rec.get("arms", []):
			if int(arm.get("way", -1)) >= 0:
				arms.append(int(arm["way"]))
		# (Its paint left out: it is worked out from the rest of the record the first time the junction is
		# drawn, and kept in it, core/ways.gd: with it in, a stamp worked out after that was another one,
		# and the squares round a junction were built again for nothing.)
		var bare := rec
		if rec.has("paint") and not fault_rec_paint:
			bare = rec.duplicate()
			bare.erase("paint")
		_cache_rec[at] = [_sha(_plain(bare)), arms]
	for wi: int in _cache_rec[at][1]:
		way_rows[wi] = true
	return _cache_rec[at][0]


## What inputs_of keeps for this run (a square's land, a block, a junction record, a way's
## row), let go: a check that changes the map in the middle of a run calls it.
static func drop_cache() -> void:
	_cache_cell.clear()
	_cache_block.clear()
	_cache_rec.clear()
	_cache_way.clear()


## A block as the builder is handed it, with a scene block's file's hash.
static func _block_part(block: Dictionary) -> Array:
	var out: Array = [_plain(block)]
	if block.has("scene"):
		var scene := str(block["scene"])
		out.append(_model_md5(scene))
		if _deferring and not _md5.has(scene):
			return out                        # (item 537: the scene itself is still to be read, on the other thread with its models)
		# The models it is assembled from, and how each was imported: a kept piece names their parts
		# ("res:<model>::<part>"), so a model changed or imported again must not be read under an old name.
		if not _scene_models.has(scene):
			_scene_models[scene] = _models_named(scene)
		for model: String in _scene_models[scene]:
			out.append([model, _model_md5(model), _model_md5(model + ".import")])
	return out


## A block can instance scenes that in turn instance other scenes and models.
## Visit each dependency once in file order. The hashing thread only reads files.
static func _models_named(scene: String) -> Array:
	var out: Array = []
	var find := RegEx.new()
	find.compile("path=\"(res://[^\"]+\\.(?:glb|gltf|tscn))\"")
	var scenes: Array = [scene]
	var seen := {scene: true}
	var i := 0
	while i < scenes.size():
		var path: String = scenes[i]
		i += 1
		if not FileAccess.file_exists(path):
			continue  # The missing dependency still contributes its missing-file stamp.
		for hit in find.search_all(FileAccess.get_file_as_string(path)):
			var named := hit.get_string(1)
			if seen.has(named):
				continue
			seen[named] = true
			out.append(named)
			if named.get_extension() == "tscn":
				scenes.append(named)
	return out


## A copy with every object in it named by its class (an object is not part of what a square is built from).
static func _plain(v: Variant) -> Variant:
	if v is Object:
		return "<%s>" % (v.get_class() if v != null else "null")
	if v is Dictionary:
		var out := {}
		for key in v:
			out[key] = _plain(v[key])
		return out
	if v is Array:
		var out: Array = []
		for e in v:
			out.append(_plain(e))
		return out
	return v


## Every model file a look names (a string ending .glb or .gltf, or a street thing's id).
static func _models_in(city: Node, v: Variant, dir: String, out: Dictionary) -> void:
	if v is Dictionary:
		for key in v:
			_models_in(city, v[key], dir, out)
	elif v is Array:
		for e in v:
			_models_in(city, e, dir, out)
	elif v is String:
		var s: String = v
		var ext := s.get_extension().to_lower()
		if ext == "glb" or ext == "gltf":
			out[city.model_path(s, dir)] = true
		elif s.contains(":") and Mods.data("street").has(s):
			var def: Dictionary = Mods.data("street")[s]
			if str(def.get("model", "")) != "":
				out[city.model_path(str(def["model"]), Mods.dir_of(s.get_slice(":", 0)))] = true


## Square k's stamp, worked out (about the cost of a heights snap).
static func stamp_of(city: Node, k: Vector2i) -> String:
	var a := Time.get_ticks_usec()
	return _stamp_from(city, inputs_of(city, k), a)


## The stamp made from a square's own part, counted since `a`.
static func _stamp_from(city: Node, inputs: Array, a: int) -> String:
	var s := _sha([world_part(city), switches(city), inputs])
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	_stamp_ms[0] += 1
	_stamp_ms[1] += ms
	_stamp_ms[2] = maxf(float(_stamp_ms[2]), ms)
	return s


## The stamp square k must have now: from a trusted index, or worked out (and remembered for this run).
static func expected(city: Node, k: Vector2i) -> String:
	if _seen.has(k):
		return _seen[k]
	if _index == null:
		_open_index(city)
	if _trusted and _index.stamps.has(k):
		_seen[k] = _index.stamps[k]
		return _seen[k]
	_seen[k] = stamp_of(city, k)
	return _seen[k]


## Forget what this run has worked out (a check that changes the map in the middle of a run).
static func forget() -> void:
	hash_finish()
	disk_finish()
	_scene_models.clear()
	drop_cache()
	_seen.clear()
	_md5.clear()
	_world = ""
	_index = null
	_trusted = false


static func index_path(city: Node) -> String:
	return dir_of(city).path_join("index.res")


static func _open_index(city: Node) -> void:
	_index = load_file(index_path(city))
	_trusted = _index != null and _index.stamp == world_part(city) and _index.fed == fed_part() and _index.street_rows.get("switches") == switches(city)
	if _index == null:
		_index = load("res://core/baked.gd").new()


## Is the index this run read trusted (its stamps taken without working them out)?
static func index_trusted() -> bool:
	return _trusted


## The index written (when the city goes): this run's stamps, and the index's own when it was
## trusted (a square this run did not see is still good); otherwise only this run's.
static func write_index(city: Node) -> int:
	if _seen.is_empty():
		return OK
	var out = load("res://core/baked.gd").new()
	out.form = FORM
	out.stamp = world_part(city)
	out.fed = fed_part()
	out.street_rows = {"switches": switches(city)}
	if _trusted and _index != null:
		out.stamps = _index.stamps.duplicate()
	for k: Vector2i in _seen:
		out.stamps[k] = _seen[k]
	return save(out, index_path(city))


static func stamp_stats() -> Array:
	return _stamp_ms


## What reading the model files for the stamps cost: [files, ms in all, the most for one, that file].
static func hash_stats() -> Array:
	return _hash_ms


static func dir_of(city: Node) -> String:
	return "user://baked/%s%s" % [str(city.map.get("name", "map")).validate_filename().to_lower(), ("_" + tag.validate_filename()) if tag != "" else ""]


static func path_of(city: Node, k: Vector2i) -> String:
	return dir_of(city).path_join("%d_%d.res" % [k.x, k.y])


## The name of a material the game already has, or "" for one nobody can name.
static func _mat_name(city: Node, m: Material) -> String:
	if m == null:
		return "-"
	if city.ways != null and m == city.ways._material:
		return "ways"
	if city.ways != null and m != null and m == city.ways._pattern_material:
		return "ways_pattern"      # (the looks' setts and slabs: core/ways_pattern.gdshader, Windows 69)
	if city.ways != null and m != null:
		for key: String in city.ways._rail_materials:
			if city.ways._rail_materials[key] == m:
				return "rails:%s" % key     # (the swept rails' finish, "metal|rough": core/ways.gd rail_material, item 236)
	for c in city._wire_mats:
		if city._wire_mats[c] == m:
			return "wire:%s" % c
	if m == BuildingDetail._material:
		return "buildings"         # (the one material of every building's mesh; changed only by the facade table, for all at once)
	return ""


static func _mat_of(city: Node, name: String) -> Material:
	if name == "-":
		return null
	if name == "ways":
		return city.ways._material if fault_ways_mat else city.ways.way_material()     # (made here if no square was built live yet: item 441)
	if name == "ways_pattern":
		if city.ways._pattern_material == null:
			city.ways._pattern_material = ShaderMaterial.new()
			city.ways._pattern_material.shader = load("res://core/ways_pattern.gdshader")
		return city.ways._pattern_material
	if name.begins_with("rails:"):
		return city.ways.rail_material(name.substr(6))
	if name.begins_with("wire:"):
		return city.wire_mat_named(name.substr(5))      # (item 296: the wire shader, by "colour/thick/fade")
	if name == "buildings":
		return BuildingDetail._the_material().duplicate() if fault_names else BuildingDetail._the_material()
	return null


## The name of a batch's model: "street:<kind>" when a street kind's model is that file,
## otherwise "lamp:<file>" (a lamp post, flattened with its lamp apart); "" if not the game's.
static func _mesh_name(city: Node, mesh: Mesh) -> String:
	for key: String in MapBuilder._fitting_meshes:
		if MapBuilder._fitting_meshes[key] == mesh:
			return "fitting:%s" % key      # (a room lamp's fitting: one mesh, and its material, a lamp colour)
	var path := ""
	for p in city._flat:
		if city._flat[p] == mesh:
			path = p
			break
	if path == "":
		return ""
	if city._flat_trees.has(path):
		return "tree:%s" % path
	for id: String in Mods.data("street"):
		var def: Dictionary = Mods.data("street")[id]
		if city.model_path(str(def.get("model", "")), Mods.dir_of(id.get_slice(":", 0))) == path:
			return "street:%s" % id
	return "lamp:%s" % path


static func _mesh_of(city: Node, name: String) -> Mesh:
	if name.begins_with("street:"):
		return city.street_mesh(name.substr(7))
	if name.begins_with("fitting:"):
		return MapBuilder.fitting_mesh(Color.html(name.substr(8)))
	if name.begins_with("tree:"):
		return city.flat_model(name.substr(5), city.TREE_FLAT)
	if name.begins_with("lamp:"):
		city.lamp_material()
		var m: ArrayMesh = city.flat_model(name.substr(5), {"separate": ["lamp"]})
		if m != null and m.get_surface_count() > 1:
			m.surface_set_material(1, city._lamp_mat)
		return m
	return null


## The name of a part of a block scene or of a model it is made from (a mesh, a solid's shape):
## "res:<the part's path in its file>" ("res://x.glb::ArrayMesh_ab12c"); "" for one made at run time.
static func _res_name(r: Resource) -> String:
	var p := r.resource_path if r != null else ""
	return ("res:" + p) if p.begins_with("res://") and p.contains("::") else ""


## The part a "res:" name names: the very one the scene's copies share (its file loaded and held
## if it is not yet), or null.
static func _res_of(name: String) -> Resource:
	var p := name.substr(4)
	if not ResourceLoader.has_cached(p):
		var file := p.get_slice("::", 0)
		if not _owners.has(file):
			_owners[file] = load(file) if ResourceLoader.exists(file) else null
	return ResourceLoader.load(p) if ResourceLoader.has_cached(p) else null


## The material Look.convert(.., share = true) gives a model's own material `src` (a block scene's
## pieces wear it: core/block_scene.gd, pieces()): named "look" on the surface it is on.
static func _look_of(src: Material, make: bool) -> Material:
	var m := Look.shared_for(src, make)
	return m.duplicate() if fault_pieces and m != null and make else m


## The number of heights a square holds (core/square.gd, _height_grid's widest: 3 past each edge).
static func heights_size(city: Node) -> int:
	var wide := int(city.cell_size / city.STEP) + 1 + 6
	return wide * wide


## The ground's look read off its material (root/Ground's mesh), or a String: why it cannot be kept.
static func read_ground(city: Node, root: Node3D):
	var g := root.get_node_or_null("Ground")
	if g == null or g.get_child_count() == 0 or not (g.get_child(0) is MeshInstance3D):
		return "no ground"
	var m = (g.get_child(0) as MeshInstance3D).material_override
	if not (m is ShaderMaterial) or m.shader != city._ground_shader:
		return "a ground material nobody can name"
	var out := {}
	for u: Dictionary in m.shader.get_shader_uniform_list():
		var v = m.get_shader_parameter(u["name"])
		if v != null:
			out[str(u["name"])] = v
	return out


## Read the street piece of square k off the nodes it built (`made`, children of `root`).
## Returns the file to write, or a String saying why the piece is refused.
static func read_street(city: Node, k: Vector2i, root: Node3D, made: Array):
	var out = load("res://core/baked.gd").new()
	out.form = FORM
	out.square = k
	var got = _read_nodes(city, k, root, made)
	if got is String:
		return got
	out.street = got[0]
	out.street_rows = got[1]
	return out


## The trees' piece of square k read off its nodes into `out`: "" when kept, or why it cannot be.
static func read_trees(city: Node, k: Vector2i, root: Node3D, made: Array, out) -> String:
	var got = _read_nodes(city, k, root, made)
	if got is String:
		return got
	out.trees = got[0]
	return ""


## The buildings piece of square k read off its nodes into `out`: "" when kept, or why it cannot be.
static func read_buildings(city: Node, k: Vector2i, root: Node3D, made: Array, out) -> String:
	var got = _read_nodes(city, k, root, made)
	if got is String:
		return got
	out.buildings = got[0]
	out.buildings_kept = true
	return ""


## Put a kept buildings piece back under `root`; returns the top nodes it added.
static func put_buildings(city: Node, k: Vector2i, data, root: Node3D) -> Array:
	return _put_nodes(city, data.buildings, {}, root)


## The same over several frames (a block of bungalows put back in one went to 6 ms, past the
## buildings' 4 ms share): put_begin, then put_more until it says true, each putting records
## back until `usec` has gone (at least one). job["top"]: the top nodes added, job["longest_ms"].
static func put_begin(recs: Array, root: Node3D) -> Dictionary:
	return {"recs": recs, "root": root, "nodes": [], "top": [], "next": 0, "steps": 0, "longest_ms": 0.0}


static func put_more(city: Node, job: Dictionary, usec: int) -> bool:
	var began := Time.get_ticks_usec()
	var recs: Array = job["recs"]
	var nodes: Array = job["nodes"]
	while int(job["next"]) < recs.size():
		var rec: Dictionary = recs[int(job["next"])]
		var n: Node = _make(city, rec)
		nodes.append(n)
		var parent: int = int(rec["parent"])
		if parent < 0:
			(job["root"] as Node3D).add_child(n)
			job["top"].append(n)
		else:
			nodes[parent].add_child(n)
		job["next"] = int(job["next"]) + 1
		if usec <= 0 or Time.get_ticks_usec() - began >= usec:
			break
	job["steps"] = int(job["steps"]) + 1
	job["longest_ms"] = maxf(float(job["longest_ms"]), (Time.get_ticks_usec() - began) / 1000.0)
	if int(job["next"]) < recs.size():
		return false
	for n: Node in nodes:
		if is_instance_valid(n) and n.has_meta("far_lost"):
			_near_alone(n)
	_again(recs, nodes)
	return true


## Put a kept trees' piece back under `root`; returns the top nodes it added.
static func put_trees(city: Node, k: Vector2i, data, root: Node3D) -> Array:
	return _put_nodes(city, data.trees, {}, root)


## The street things' piece of square k read off its nodes into `out` (a square's file being
## made): "" when kept, or why it cannot be.
static func read_things(city: Node, k: Vector2i, root: Node3D, made: Array, out) -> String:
	var got = _read_nodes(city, k, root, made)
	if got is String:
		return got
	out.things = got[0]
	out.things_rows = got[1]
	return ""


## A piece's nodes (`made`, children of `root`), parents first, and its rows: [records, rows],
## or a String saying why the piece is refused.
static func _read_nodes(city: Node, k: Vector2i, root: Node3D, made: Array):
	var prefix := "%d,%d," % [k.x, k.y]
	for key: String in city.broken_things:
		if key.begins_with(prefix):
			return "a thing on it is broken"          # (kept as built would keep it gone in the next game)
	var recs: Array = []
	var rows: Dictionary = {}
	var index: Dictionary = {}         # node -> its place in recs
	var stack: Array = []
	for n: Node in made:
		stack.append([n, -1])
	var i := 0
	while i < stack.size():
		var n: Node = stack[i][0]
		var parent: int = stack[i][1]
		i += 1
		var rec = _record(city, n)
		if rec is String:
			return rec
		rec["parent"] = parent
		index[n] = recs.size()
		recs.append(rec)
		if rec["kind"] == "Far":
			continue                             # (item 817: made again whole from its file)
		var kids: Array = []
		for ch in n.get_children():
			kids.append([ch, index[n]])
		stack.append_array(kids)
	# The breakable things' entries the piece left on the square ("street_pieces": key -> [batch, copy, body]).
	var pieces: Dictionary = root.get_meta("street_pieces", {})
	for key: String in pieces:
		var e: Array = pieces[key]
		if index.has(e[0]) and index.has(e[2]):
			rows[key] = [index[e[0]], int(e[1]), index[e[2]]]
	return [recs, rows]


## One node as a record, or a String: why it cannot be kept.
static func _record(city: Node, n: Node):
	var rec := {"kind": n.get_class(), "name": str(n.name)}
	if n is Node3D:
		rec["xform"] = (n as Node3D).transform
		rec["visible"] = (n as Node3D).visible
	var groups := PackedStringArray()
	for g in n.get_groups():
		if not str(g).begins_with("_"):
			groups.append(str(g))
	rec["groups"] = groups
	var meta := {}
	for m in n.get_meta_list():
		var v = n.get_meta(m)
		if m == &"places":
			continue                         # (a batch's: held as its buffer)
		if v is Object:
			if n.get_parent() != null and m == &"street_pieces":
				continue
			return "an object in its metadata (%s)" % m
		meta[str(m)] = v
	rec["meta"] = meta
	if n is Node3D and n.has_meta("far_path") and str(n.name) == "Far":
		return _record_far(n as Node3D, rec)
	var own: String = n.get_script().resource_path if n.get_script() != null else ""
	if own != "" and not fault_scripts and rec["kind"] == "Node3D" and (own in SCRIPTS_DONE or own in SCRIPTS_AGAIN):
		if own in SCRIPTS_AGAIN:
			rec["script"] = own
			rec["settings"] = _settings(n)
	elif own != "":
		if n.get_script() != StreetPiece:
			return "a node with a script (%s)" % own
		rec["piece"] = {"key": n.key, "thing_id": n.thing_id, "health": n.health, "body_size": n.body_size}
	if n is CollisionObject3D:
		rec["layer"] = n.collision_layer
		rec["mask"] = n.collision_mask
	match rec["kind"]:
		"Node3D", "StaticBody3D":
			pass
		"MeshInstance3D":
			var mi := n as MeshInstance3D
			_record_range(mi, rec)
			var mat := _mat_name(city, mi.material_override)
			if mat == "":
				return "a material nobody can name (a mesh's)"
			rec["material"] = mat
			rec["shadow"] = mi.cast_shadow
			var tint = mi.get_instance_shader_parameter("wall_tint")
			if tint is Color:
				rec["wall_tint"] = tint              # (item 809: a painted copy's own wall colour, kept with it)
			var glass_lit: bool = mi.mesh != null and mi.mesh.has_meta("glass_was") and not fault_scripts
			var whole: Mesh = mi.mesh.get_meta("glass_was") if glass_lit else mi.mesh       # (a model's whose window glass is lit: its mesh as the model has it, lit again by night_glass.gd: SCRIPTS_AGAIN)
			var named := _res_name(whole)
			if named != "":
				# A block scene's piece (Iteration 205): its mesh is its file's, named; the materials
				# inside it are the file's too; each surface wears Look's shared one, or nothing.
				rec["mesh"] = named
				var over: Array = []
				for s in whole.get_surface_count():
					var o := mi.get_surface_override_material(s)
					var base := _look_of(whole.surface_get_material(s), false)
					if o == null:
						over.append("-")
					elif o == base or (glass_lit and o == mi.mesh.surface_get_material(s)) or (not fault_scripts and _glows(mi, s)):
						over.append("look")           # (one that glows is lit again by its script: SCRIPTS_AGAIN)
					else:
						var painted := _painted_name(o, base)
						if painted == "":
							return "a surface's material nobody can name"
						over.append(painted)          # (item 817: a painted surface's lit windows, "lit:<model>")
				rec["overrides"] = over
				return rec
			for s in mi.get_surface_override_material_count():
				if mi.get_surface_override_material(s) != null:
					return "a surface's material nobody can name"
			var am := mi.mesh as ArrayMesh
			if am == null:
				return "a mesh that is not made arrays"
			for s in am.get_surface_count():
				if am.surface_get_material(s) != null:
					return "a material inside a made mesh"
			rec["made"] = am                # (held whole: its arrays given back to add_surface_from_arrays pack the normals again, and they drift)
		"MultiMeshInstance3D":
			var mmi := n as MultiMeshInstance3D
			if mmi.material_override != null:
				return "a material nobody can name (a batch's)"
			var mm := mmi.multimesh
			var mesh := _mesh_name(city, mm.mesh)
			if mesh == "":
				return "a model nobody can name"
			rec["mesh"] = mesh
			rec["count"] = mm.instance_count
			rec["custom"] = mm.use_custom_data
			rec["colors"] = mm.use_colors
			var stride := 12 + (4 if mm.use_colors else 0) + (4 if mm.use_custom_data else 0)
			var buf: PackedFloat32Array = mmi.get_meta("places", mm.buffer)
			if buf.size() != mm.instance_count * stride:
				return "a batch's places not readable (%d numbers for %d copies)" % [buf.size(), mm.instance_count]
			rec["buffer"] = buf
			rec["shadow"] = mmi.cast_shadow
		"CollisionShape3D":
			var sh: Shape3D = (n as CollisionShape3D).shape
			if _res_name(sh) != "":
				rec["shape"] = ["named", _res_name(sh)]      # (a model's own solid: its file's, shared by every copy)
			elif sh is ConvexPolygonShape3D:
				rec["shape"] = ["convex", (sh as ConvexPolygonShape3D).points]
			elif sh is BoxShape3D:
				rec["shape"] = ["box", (sh as BoxShape3D).size]
			else:
				return "a shape of a kind not kept (%s)" % (sh.get_class() if sh != null else "none")
		"OmniLight3D":
			var l := n as OmniLight3D
			rec["light"] = [l.light_color, l.light_energy, l.omni_range, l.omni_attenuation, l.distance_fade_enabled, l.distance_fade_begin, l.distance_fade_length]
		_:
			return "a node of a kind not kept (%s)" % rec["kind"]
	return rec


## A script's own exported settings on `n`: name -> value.
static func _settings(n: Node) -> Dictionary:
	var out := {}
	for p: Dictionary in n.get_property_list():
		if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE and int(p["usage"]) & PROPERTY_USAGE_STORAGE:
			out[str(p["name"])] = n.get(p["name"])
	return out


## Does surface s of `mi` glow by a glow.gd above it?
static func _glows(mi: MeshInstance3D, s: int) -> bool:
	var src := mi.mesh.surface_get_material(s)
	var role := str(src.resource_name) if src != null else ""
	var at := mi.get_parent()
	while at != null:
		if at.get_script() != null and at.get_script().resource_path == "res://core/blocks/glow.gd" and at.roles.has(role):
			return true
		at = at.get_parent()
	return false


## The kept scripts of a piece that is wholly back, set to work (SCRIPTS_AGAIN).
static func _again(recs: Array, nodes: Array) -> void:
	for i in recs.size():
		if not (recs[i] as Dictionary).has("script") or not is_instance_valid(nodes[i]):
			continue
		var n: Node = nodes[i]
		n.set_script(load(recs[i]["script"]))
		for key: String in recs[i]["settings"]:
			n.set(key, recs[i]["settings"][key])
		if not fault_again:
			n.call("_ready")           # (Godot calls it only for a node that has its script when it is added)


## The file on disk (Iteration 230, item 84): a line of text, then the resource as Godot wrote it.
##   "OCKEPT <form> <engine> <length> <sha256 of what follows> <its stamp>\n" + the compressed resource
## (the stamp: whether a file is still good is asked of its first line alone, head_stamp)
## Godot's loader trusts a resource file: a corrupt one (two copies once wrote the same part file
## at once, host and guest of the two-copy test sharing user://baked) made it index past an array
## and the game died (FATAL, signal 5) with no way to catch it. So nothing reaches the loader that
## this line does not vouch for, whole: a file with no line (every file an earlier build wrote), of
## another form or engine, cut short, or changed anywhere, is deleted and its square built live.
const FILE_HEAD := "OCKEPT"
static var _saves := 0                # (a part file's name: this process, this thread, this save)
static var refused: Dictionary = {}   # why -> files refused and deleted this run (the BAKE STREETS line says)
static var reads := 0                 # files read whole off the disk this run (load_file; item 442: tools/bake.gd's T3 counts the idle bake's)
static var fault_rec_paint := "--stamp-fault=paint" in OS.get_cmdline_user_args()   # a junction's paint in its stamp once it is drawn, as before (tools/ahead.gd's ST12 must FAIL)
static var fault_slow_ms := 0          # a slow disk made up: every kept file read, or finished off, takes this much longer, on whichever thread (tools/ahead.gd's ST11)
static var fault_main_disk := "--bake-fault=maindisk" in OS.get_cmdline_user_args()   # the idle bake's files read and finished off on the main thread, as before (ST11 must FAIL)
static var disk_main := [0, 0.0, 0.0, ""]   # kept files read or finished off on the main thread this run: [times, ms, the most ms, that file]
static var parts_log = null            # an Array while a tool measures (tools/ahead.gd --ahead-file): each file read, [file, disk ms, checksum ms, unpacking ms] (item 537)
static var fault_ways_mat := false     # --bakefiles-fault=waysmat: the ways' material handed over as it stands, null before any square is built live (tools/bake_files.gd must FAIL; item 441)
const EMPTY_TRIES := 50               # reads, 1 ms apart, of a file that gave nothing (see _fetched)
static var fault_one_read := false    # --bakefiles-fault=oneread: an empty read is believed at once, as before (the two writers' verdict must FAIL on Windows)
static var fault_shared_part := false # --bakefiles-fault=part: every copy saves through the one part name, as before Iteration 230 (the two writers' verdict must FAIL)


static func _engine() -> String:
	var v := Engine.get_version_info()
	return "%x.%s" % [int(v["hex"]), str(v["status"])]


static func _sum(body: PackedByteArray) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(body)
	return h.finish().hex_encode()


## The line that heads a file holding `body`.
static func file_head(body: PackedByteArray, form: int = FORM, its_stamp: String = "") -> PackedByteArray:
	return ("%s %d %s %d %s %s\n" % [FILE_HEAD, form, _engine(), body.size(), _sum(body), its_stamp if its_stamp != "" else "-"]).to_ascii_buffer()


## The stamp in the first line of the file at `path`, or "" when there is no file, or its line is not one
## of this form and engine, or its length is not what the line says. Nothing but the line is read, and
## nothing is deleted: a file damaged further in is found by load_file. Safe on any thread.
static func head_stamp(path: String) -> String:
	var began := Time.get_ticks_usec()
	var f := FileAccess.open(path, FileAccess.READ) if FileAccess.file_exists(path) else null
	if f == null:
		return ""
	var bytes := f.get_buffer(320)
	var size := f.get_length()
	f.close()
	_disk_done(path, began)
	var end := bytes.find(10)
	var h := bytes.slice(0, maxi(end, 0)).get_string_from_ascii().split(" ", true, 5)
	if h.size() != 6 or h[0] != FILE_HEAD or int(h[1]) != FORM or h[2] != _engine() or int(h[3]) != size - end - 1:
		return ""
	return h[5]


## A kept file was read or finished off: noted if it was on the main thread, where a slow disk holds the frame.
static func _disk_done(path: String, began: int) -> void:
	if fault_slow_ms > 0:
		OS.delay_msec(fault_slow_ms)
	if OS.get_thread_caller_id() != OS.get_main_thread_id():
		return
	var ms := (Time.get_ticks_usec() - began) / 1000.0
	disk_main[0] += 1
	disk_main[1] += ms
	if ms > float(disk_main[2]):
		disk_main[2] = ms
		disk_main[3] = path.get_file()


# The idle bake's files off the main thread. Standing still it asks of every square round the player
# whether its file is still good, and each file it makes is read back, headed and moved into place: on
# the main thread a slow disk held the frame for as long as it took (15 s seen, the disk busy). Both are
# tasks now, and nobody waits for them but the end of the game (disk_finish).
static var _heads: Dictionary = {}     # path -> the stamp in its first line, asked for and not yet taken
static var _heads_task := -1
static var _heads_out: Dictionary = {} # the task's own, read only once it is done
static var _saving: Dictionary = {}    # path -> {"task", "err"}: files being finished off


## Ask for the first lines of these files (one asking at a time: false while another is out).
static func heads_ask(paths: Array) -> bool:
	if _heads_task != -1:
		return false
	_heads_out = {}
	_heads_task = WorkerThreadPool.add_task(_heads_read.bind(paths, _heads_out), true, "kept files' first lines")   # (high priority, as the stamps' files: a slow disk would hold the one thread the low ones have)
	return true


static func _heads_read(paths: Array, out: Dictionary) -> void:
	for p: String in paths:
		out[p] = head_stamp(p)


## Is the first line of the file at `path` here?
static func head_here(path: String) -> bool:
	if _heads_task != -1 and WorkerThreadPool.is_task_completed(_heads_task):
		WorkerThreadPool.wait_for_task_completion(_heads_task)
		_heads_task = -1
		_heads.merge(_heads_out, true)
		_heads_out = {}
	return _heads.has(path)


## The stamp that was in it, given once ("": no good file, or not asked for).
static func head_take(path: String) -> String:
	var got := str(_heads.get(path, ""))
	_heads.erase(path)
	return got


## save() for the idle bake's square: its resource written here (Iteration 178: on another thread Godot
## crashed at the end), then read back, headed and moved into place on another thread. saved() says when.
static func save_off(data: Resource, path: String) -> int:
	if _saving.has(path):
		saved(path, true)
	var part := _part_name(path)
	var err := _save_part(data, part)
	if err != OK:
		return err
	var job := {"task": 0, "err": ERR_BUSY, "over": false}
	_saving[path] = job
	job["task"] = WorkerThreadPool.add_task(_save_job.bind(job, part, path, str(data.stamp)), true, "a kept file finished off")
	return OK


static func _save_job(job: Dictionary, part: String, path: String, its_stamp: String) -> void:
	job["err"] = _save_end(part, path, its_stamp)


## What became of the file at `path`: ERR_BUSY while it is being finished off (or waited for, with `wait`).
static func saved(path: String, wait: bool = false) -> int:
	if not _saving.has(path):
		return ERR_DOES_NOT_EXIST
	var job: Dictionary = _saving[path]
	if not wait and not job["over"] and not WorkerThreadPool.is_task_completed(int(job["task"])):
		return ERR_BUSY
	_save_wait(job)
	_saving.erase(path)
	_heads.erase(path)                   # (its first line, if it was read meanwhile, was the old file's)
	return int(job["err"])


static func _save_wait(job: Dictionary) -> void:
	if not job["over"]:
		WorkerThreadPool.wait_for_task_completion(int(job["task"]))
		job["over"] = true


## Every task of these waited for (the end of the game: one left running is an error), and what they read let go.
static func disk_finish() -> void:
	_file_finish()
	for path: String in _saving.keys():
		saved(path, true)
	if _heads_task != -1:
		WorkerThreadPool.wait_for_task_completion(_heads_task)
		_heads_task = -1
	_heads.clear()
	_heads_out = {}


## The stamp in a first line: all that follows its fifth space.
static func _head_part(line: String) -> String:
	var f := line.split(" ", true, 5)
	return f[5] if f.size() == 6 else ""


## "" when `bytes` is a whole file of this form and engine; otherwise why not.
static func file_fault(bytes: PackedByteArray) -> String:
	var end := bytes.slice(0, 160).find(10)
	if bytes.size() < 8 or bytes.slice(0, FILE_HEAD.length()).get_string_from_ascii() != FILE_HEAD or end < 0:
		return "no head (an earlier build's file, or not one of these)"
	var f := bytes.slice(0, end).get_string_from_ascii().split(" ", true, 5)
	if f.size() < 5:
		return "a head not understood"
	if int(f[1]) != FORM:
		return "form %s, not %d" % [f[1], FORM]
	if f.size() != 6:
		return "a head not understood"
	if f[2] != _engine():
		return "written by another Godot (%s)" % f[2]
	if int(f[3]) != bytes.size() - end - 1:
		return "cut short or grown (%d bytes, the head says %s)" % [bytes.size() - end - 1, f[3]]
	if _sum(bytes.slice(end + 1)) != f[4]:
		return "changed since written (its sum is not the head's)"
	return ""


## Written whole or not at all, by any number of copies at once: the resource is saved under a part
## name of this process's own (two copies once shared one, and wrote one file between them), headed
## (file_head), and moved into place in one step. A reader sees the old file or the new, never half.
static func save(data: Resource, path: String) -> int:
	_heads.erase(path)                   # (what was read of the file before this one)
	file_drop(path)
	var part := _part_name(path)
	var err := _save_part(data, part)
	return _save_end(part, path, str(data.stamp)) if err == OK else err


static func _part_name(path: String) -> String:
	_saves += 1
	return path.get_basename() + (".part.res" if fault_shared_part else ".%d_%d_%d.part.res" % [OS.get_process_id(), OS.get_thread_caller_id(), _saves])


static func _save_part(data: Resource, part: String) -> int:
	DirAccess.make_dir_recursive_absolute(part.get_base_dir())
	var err := ResourceSaver.save(data, part, ResourceSaver.FLAG_COMPRESS)
	if err != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(part))
	return err


## The second half of a save, on any thread: the part read back, headed, and moved into place.
static func _save_end(part: String, path: String, its_stamp: String) -> int:
	var began := Time.get_ticks_usec()
	var body := FileAccess.get_file_as_bytes(part)
	var err := OK if not body.is_empty() else ERR_FILE_CANT_WRITE
	if err == OK:
		var f := FileAccess.open(part, FileAccess.WRITE)
		if f == null:
			err = FileAccess.get_open_error()
		else:
			f.store_buffer(file_head(body, FORM, its_stamp))
			f.store_buffer(body)
			f.close()
	if err == OK:
		err = DirAccess.rename_absolute(ProjectSettings.globalize_path(part), ProjectSettings.globalize_path(path))
	if err != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(part))
	_disk_done(path, began)
	return err


## A file in doubt: deleted (its square is built live and kept again), and counted.
static func _refuse(path: String, why: String) -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	refused[why] = int(refused.get(why, 0)) + 1
	if refused[why] <= 3 and not _quiet():
		print("BAKE file refused and deleted: %s: %s" % [path.get_file(), why])


## The made fault (tools/files.py, OC_FILES_FAULT=index or squares): a file dropped is not said.
static func _quiet() -> bool:
	return OS.get_environment("OC_FILES_FAULT") in ["index", "squares"]


## The file for a square, or null (missing, or refused: see file_fault). A file is read whole, its
## head checked, and only then is what follows given to Godot's loader, from a file of this
## process's own (the loader reads only from a file).
static func load_file(path: String):
	if _saving.has(path):
		_save_wait(_saving[path])            # (being finished off on another thread: its reader wants the new one)
	_saves += 1
	return _opened(path, _fetched(path, _tmp_name(path)))


static func _tmp_name(path: String) -> String:
	return path.get_base_dir().path_join("read.%d_%d_%d.part.res" % [OS.get_process_id(), OS.get_thread_caller_id(), _saves])


## The first half of a read, on any thread: the file read whole and held to its first line, and what follows
## the line put in `tmp`, for Godot's loader. {"why": "" or what is wrong, "tmp", "stamp", "ms": [disk, sum]}.
static func _fetched(path: String, tmp: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"why": "a folder" if DirAccess.dir_exists_absolute(path) else "no file"}
	var began := Time.get_ticks_usec()
	var bytes := FileAccess.get_file_as_bytes(path)
	# Nothing came back from a file that is there: another writer is moving a new one into its place
	# (on Windows that is not one step). Read again for a moment before calling it bad and deleting it.
	var tries := 0
	while bytes.is_empty() and tries < EMPTY_TRIES and not fault_one_read:
		OS.delay_msec(1)
		bytes = FileAccess.get_file_as_bytes(path)
		tries += 1
	reads += 1
	var disk := (Time.get_ticks_usec() - began) / 1000.0
	var why := file_fault(bytes)
	var out := {"why": why, "ms": [disk, (Time.get_ticks_usec() - began) / 1000.0 - disk]}
	if why == "":
		var end := bytes.find(10)
		var f := FileAccess.open(tmp, FileAccess.WRITE)
		if f == null:
			out["why"] = "no room"
		else:
			f.store_buffer(bytes.slice(end + 1))
			f.close()
			out["tmp"] = tmp
			out["stamp"] = _head_part(bytes.slice(0, end).get_string_from_ascii())
	_disk_done(path, began)
	return out


## The second half, on the main thread: what was fetched made a resource, or null (said, and deleted if it is
## in doubt). `gone`: the tmp files to delete, left to whoever asks for more (null: deleted here).
static func _opened(path: String, got: Dictionary, gone = null):
	match str(got["why"]):
		"":
			pass
		"no file", "no room":
			return null
		"a folder":                              # (not deleted: a folder may hold someone's things; its square is built live, and not kept)
			refused["a folder in its place"] = int(refused.get("a folder in its place", 0)) + 1
			if refused["a folder in its place"] <= 3 and not _quiet():
				print("FILES dropped: %s: a folder where the kept file goes; built live, and not kept" % path.get_file())
			return null
		_:
			_refuse(path, got["why"])
			return null
	var began := Time.get_ticks_usec()
	var data = ResourceLoader.load(got["tmp"], "", ResourceLoader.CACHE_MODE_IGNORE)
	if gone == null:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(got["tmp"]))
	else:
		gone.append(got["tmp"])
	if parts_log != null:
		parts_log.append([path.get_file(), got["ms"][0], got["ms"][1], (Time.get_ticks_usec() - began) / 1000.0])
	if data == null or data.get_script() == null or data.get_script().resource_path != "res://core/baked.gd" or int(data.form) != FORM:
		_refuse(path, "not a kept square of this form inside")
		return null
	return data


# A square's file for a player who drives: fetched on another thread (file_ask) while the square waits for
# the files its stamp needs, one task for all that are asked for, and made a resource on the main thread.
static var _file_queue: Array = []        # [path, tmp] asked for and not given to the task yet
static var _file_got: Dictionary = {}     # path -> what _fetched gave
static var _file_out: Dictionary = {}     # path -> true: asked for and not here
static var _file_job: Dictionary = {}     # the task out: {"task", "mutex", "list", "out", "gone", "stop"}
static var _file_gone: Array = []         # tmp files read, to be deleted by the next task


static func file_ask(path: String) -> void:
	_file_got.erase(path)
	if not _file_out.has(path):
		_saves += 1
		_file_out[path] = true
		_file_queue.append([path, _tmp_name(path)])


static func files_idle() -> bool:
	return _file_out.is_empty() and _file_queue.is_empty() and _file_job.is_empty()


static func file_here(path: String) -> bool:
	return _file_got.has(path)


## Nobody wants the file at `path` any more.
static func file_drop(path: String) -> void:
	if _file_got.has(path):
		_file_gone.append(str(_file_got[path].get("tmp", "")))
		_file_got.erase(path)
	_file_out.erase(path)


## The file at `path`, asked for and here, if its stamp is `want`: [the resource or null, why not].
static func file_take(path: String, want: String) -> Array:
	var got: Dictionary = _file_got[path]
	_file_got.erase(path)
	if got["why"] == "" and str(got["stamp"]) != want:
		_file_gone.append(got["tmp"])
		return [null, "stale"]
	var data = _opened(path, got, _file_gone)
	return [data, "" if data != null else "no file" if got["why"] in ["no file", "no room"] else "file refused"]


## Once a frame: what the task has fetched taken in, and the next one begun.
static func file_pump() -> void:
	if not _file_job.is_empty():
		var over := WorkerThreadPool.is_task_completed(int(_file_job["task"]))
		var m: Mutex = _file_job["mutex"]
		m.lock()
		var out: Dictionary = _file_job["out"]
		_file_job["out"] = {}
		m.unlock()
		for path: String in out:
			if _file_out.erase(path):
				_file_got[path] = out[path]
			else:
				_file_gone.append(str(out[path].get("tmp", "")))
		if not over:
			return
		WorkerThreadPool.wait_for_task_completion(int(_file_job["task"]))
		_file_job = {}
	if _file_queue.is_empty() and _file_gone.size() < 8:
		return
	_file_job = {"task": 0, "mutex": Mutex.new(), "list": _file_queue, "out": {}, "gone": _file_gone, "stop": false}
	_file_queue = []
	_file_gone = []
	_file_job["task"] = WorkerThreadPool.add_task(_files_fetch.bind(_file_job), true, "kept files")


static func _files_fetch(job: Dictionary) -> void:
	var m: Mutex = job["mutex"]
	for e: Array in job["list"]:
		m.lock()
		var stop: bool = job["stop"]
		m.unlock()
		if stop:
			break
		var got := _fetched(e[0], e[1])
		m.lock()
		job["out"][e[0]] = got
		m.unlock()
	for tmp: String in job["gone"]:
		if tmp != "":
			DirAccess.remove_absolute(ProjectSettings.globalize_path(tmp))


static func _file_finish() -> void:
	if not _file_job.is_empty():
		var m: Mutex = _file_job["mutex"]
		m.lock()
		_file_job["stop"] = true
		m.unlock()
		WorkerThreadPool.wait_for_task_completion(int(_file_job["task"]))
		for got: Dictionary in _file_job["out"].values():
			_file_gone.append(str(got.get("tmp", "")))
		_file_job = {}
	for got: Dictionary in _file_got.values():
		_file_gone.append(str(got.get("tmp", "")))
	for tmp: String in _file_gone:
		if tmp != "":
			DirAccess.remove_absolute(ProjectSettings.globalize_path(tmp))
	_file_gone = []
	_file_queue = []
	_file_got.clear()
	_file_out.clear()


## Put a kept street back under `root`; returns the top nodes it added (the piece's `made`).
static func put_street(city: Node, k: Vector2i, data, root: Node3D) -> Array:
	return _put_nodes(city, data.street, data.street_rows, root)


## Put a kept street things' piece back under `root`; returns the top nodes it added.
static func put_things(city: Node, k: Vector2i, data, root: Node3D) -> Array:
	return _put_nodes(city, data.things, data.things_rows, root)


static func _put_nodes(city: Node, recs: Array, rows: Dictionary, root: Node3D) -> Array:
	var nodes: Array = []
	var top: Array = []
	for rec: Dictionary in recs:
		var n: Node = _make(city, rec)
		nodes.append(n)
		var parent: int = int(rec["parent"])
		if parent < 0:
			root.add_child(n)
			top.append(n)
		else:
			nodes[parent].add_child(n)
	for n: Node in nodes:
		if n.has_meta("far_lost"):
			_near_alone(n)
	_again(recs, nodes)
	if not rows.is_empty():
		var pieces: Dictionary = root.get_meta("street_pieces", {})     # (added to: the street's and the street things' share it)
		for key: String in rows:
			var e: Array = rows[key]
			pieces[key] = [nodes[int(e[0])], int(e[1]), nodes[int(e[2])]]
		root.set_meta("street_pieces", pieces)
	return top


## The name of a painted surface's own material made from Look's shared `base` (item 817), or "".
static func _painted_name(o: Material, base: Material) -> String:
	if fault_kept_lit or base == null:
		return ""
	for kind in PAINTED_KINDS:
		var name: String = kind.kept_name(o, base)
		if name != "":
			return name
	return ""


static func _painted_of(name: String, base: Material) -> Material:
	for kind in PAINTED_KINDS:
		var m: Material = kind.kept_material(name, base)
		if m != null:
			return m
	return base


## A mesh's draw distances and box, when set (item 817: a painted model and its far version, core/block_scene.gd attach_far).
static func _record_range(g: GeometryInstance3D, rec: Dictionary) -> void:
	if fault_kept_far:
		return
	if g.visibility_range_begin > 0.0 or g.visibility_range_end > 0.0:
		rec["range"] = [g.visibility_range_begin, g.visibility_range_begin_margin, g.visibility_range_end, g.visibility_range_end_margin, g.visibility_range_fade_mode]
	if g.custom_aabb.size != Vector3.ZERO:
		rec["box"] = g.custom_aabb


static func _put_range(g: GeometryInstance3D, rec: Dictionary) -> void:
	if rec.get("range") is Array:
		var r: Array = rec["range"]
		g.visibility_range_begin = r[0]
		g.visibility_range_begin_margin = r[1]
		g.visibility_range_end = r[2]
		g.visibility_range_end_margin = r[3]
		g.visibility_range_fade_mode = int(r[4])
	if rec.get("box") is AABB:
		g.custom_aabb = rec["box"]


## A far version (core/block_scene.gd attach_far) kept as one record: its file, and each of its
## meshes' draw distances, box and wall tint, in find_children's order (item 817).
static func _record_far(far: Node3D, rec: Dictionary):
	rec["kind"] = "Far"
	rec["path"] = str(far.get_meta("far_path"))
	rec["meta"] = {}
	var meshes: Array = []
	for mi: MeshInstance3D in _far_meshes(far):
		var one := {}
		_record_range(mi, one)
		var tint = mi.get_instance_shader_parameter("wall_tint")
		if tint is Color:
			one["wall_tint"] = tint
		meshes.append(one)
	rec["meshes"] = meshes
	return rec


static func _far_meshes(far: Node3D) -> Array:
	var out: Array = far.find_children("*", "MeshInstance3D", true, false)
	if far is MeshInstance3D:
		out.push_front(far)
	return out


static func _make_far(rec: Dictionary) -> Node:
	var far := BlockScene.far_copy(str(rec["path"]))
	if far == null:
		var lost := Node3D.new()                 # (its file gone or unreadable: _near_alone draws the near at every distance)
		lost.name = "FarLost"
		lost.set_meta("far_lost", true)
		return lost
	var meshes := _far_meshes(far)
	var kept: Array = rec["meshes"]
	for i in mini(meshes.size(), kept.size()):
		_put_range(meshes[i], kept[i])
		if kept[i].get("wall_tint") is Color and not fault_tint:
			(meshes[i] as GeometryInstance3D).set_instance_shader_parameter("wall_tint", kept[i]["wall_tint"])
	return far


## A far version that could not be made again (item 817, run 2: its file gone or unreadable): its
## piece's near meshes are drawn at every distance, as a piece built live without a far file is
## (core/block_scene.gd attach_far sets nothing then), and the stand-in is taken away. Before,
## the near kept its cutoff and past the switch the block drew nothing.
static func _near_alone(lost: Node) -> void:
	var piece := lost.get_parent()
	lost.remove_meta("far_lost")
	if piece == null or fault_far_lost:
		return
	var near: Array = piece.find_children("*", "MeshInstance3D", true, false)
	if piece is MeshInstance3D:
		near.append(piece)
	for mi: MeshInstance3D in near:
		mi.visibility_range_begin = 0.0
		mi.visibility_range_begin_margin = 0.0
		mi.visibility_range_end = 0.0
		mi.visibility_range_end_margin = 0.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		mi.custom_aabb = AABB()
	piece.remove_child(lost)
	lost.queue_free()


static func _make(city: Node, rec: Dictionary) -> Node:
	var n: Node
	match str(rec["kind"]):
		"Node3D":
			n = Node3D.new()
		"StaticBody3D":
			n = StaticBody3D.new()
			if rec.has("piece"):
				n.set_script(StreetPiece)
				var p: Dictionary = rec["piece"]
				n.key = p["key"]
				n.thing_id = p["thing_id"]
				n.health = p["health"]
				n.body_size = p["body_size"]
				n.city = city
		"MeshInstance3D":
			var mi := MeshInstance3D.new()
			if rec.has("mesh"):
				mi.mesh = _res_of(str(rec["mesh"])) as Mesh
				var over: Array = rec["overrides"]
				for s in (mini(over.size(), mi.mesh.get_surface_count()) if mi.mesh != null else 0):
					if over[s] == "look":
						mi.set_surface_override_material(s, _look_of(mi.mesh.surface_get_material(s), true))
					elif over[s] != "-":
						mi.set_surface_override_material(s, _painted_of(str(over[s]), _look_of(mi.mesh.surface_get_material(s), true)))
			else:
				mi.mesh = rec["made"]
			mi.material_override = _mat_of(city, str(rec["material"]))
			mi.cast_shadow = int(rec["shadow"])
			if rec.get("wall_tint") is Color and not fault_tint:
				mi.set_instance_shader_parameter("wall_tint", rec["wall_tint"])
			_put_range(mi, rec)
			n = mi
		"Far":
			n = _make_far(rec)
		"MultiMeshInstance3D":
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = bool(rec["custom"])
			mm.use_colors = bool(rec["colors"])
			mm.mesh = _mesh_of(city, str(rec["mesh"]))
			mm.instance_count = int(rec["count"])
			mm.buffer = rec["buffer"]
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			if Batch.keep_places:
				mmi.set_meta("places", rec["buffer"])
			mmi.cast_shadow = int(rec["shadow"])
			n = mmi
		"CollisionShape3D":
			var cs := CollisionShape3D.new()
			var sh: Array = rec["shape"]
			if sh[0] == "named":
				cs.shape = _res_of(str(sh[1])) as Shape3D
			elif sh[0] == "convex":
				var c := ConvexPolygonShape3D.new()
				c.points = sh[1]
				cs.shape = c
			else:
				var b := BoxShape3D.new()
				b.size = sh[1]
				cs.shape = b
			n = cs
		"OmniLight3D":
			var l := OmniLight3D.new()
			l.light_color = rec["light"][0]
			l.light_energy = rec["light"][1]
			l.omni_range = rec["light"][2]
			if rec["light"].size() >= 7:          # (the pool's falloff and the fade with distance: Windows, the look of the night)
				l.omni_attenuation = rec["light"][3]
				l.distance_fade_enabled = rec["light"][4]
				l.distance_fade_begin = rec["light"][5]
				l.distance_fade_length = rec["light"][6]
			n = l
	if not str(rec["name"]).begins_with("@"):
		n.name = str(rec["name"])
	if n is Node3D:
		n.transform = rec["xform"]
		n.visible = rec["visible"]
	if n is CollisionObject3D:
		n.collision_layer = int(rec["layer"])
		n.collision_mask = int(rec["mask"])
	for g in rec["groups"]:
		n.add_to_group(g)
	for m in rec["meta"]:
		n.set_meta(m, rec["meta"][m])
	return n


static var batches_seen := [0, 0]      # (K1: batches and copies signature() has compared)


## K1's measure of a piece: one line a node, everything the file is meant to give back.
static func signature(top: Array) -> Array:
	var out: Array = []
	var stack: Array = []
	for n in top:
		stack.append([n, ""])
	var i := 0
	while i < stack.size():
		var n: Node = stack[i][0]
		var at: String = stack[i][1]
		i += 1
		var name := str(n.name)
		if name.begins_with("@"):
			name = "@" + n.get_class()
		var here := at + "/" + name
		var groups: Array = []
		for g in n.get_groups():
			if not str(g).begins_with("_"):
				groups.append(str(g))
		groups.sort()
		var metas: Array = []
		for m in n.get_meta_list():
			if m != &"street_pieces" and m != &"places":
				metas.append([str(m), var_to_str(n.get_meta(m))])
		metas.sort()
		var line: Array = [here, n.get_class(), groups, metas]
		if n is Node3D:
			line.append(var_to_str(n.transform))
			line.append(n.visible)
		if n is CollisionObject3D:
			line.append([n.collision_layer, n.collision_mask])
		var own: String = n.get_script().resource_path if n.get_script() != null else ""
		if own in SCRIPTS_AGAIN:
			line.append([own, var_to_str(_settings(n))])
		elif own != "" and n.get_script() != StreetPiece:
			if not own in SCRIPTS_DONE:
				line.append(own)
		elif own != "":
			line.append([own, n.key, n.thing_id, n.health, n.body_size])
		if n is MeshInstance3D:
			var am: Mesh = n.mesh
			line.append([n.material_override.get_instance_id() if n.material_override else 0, n.cast_shadow])
			line.append([n.visibility_range_begin, n.visibility_range_begin_margin, n.visibility_range_end, n.visibility_range_end_margin, n.visibility_range_fade_mode, var_to_str(n.custom_aabb)])   # (item 817)
			if am == null:
				line.append("no mesh")
				am = ArrayMesh.new()
			elif am.resource_path.begins_with("res://"):
				line.append(["named", am.get_instance_id()])     # (a block scene's: the very mesh, not a copy)
			for s in n.get_surface_override_material_count():
				var o: Material = n.get_surface_override_material(s)
				line.append(o.get_instance_id() if o else 0)
			for s in am.get_surface_count():
				line.append([am.surface_get_primitive_type(s) if am is ArrayMesh else -1, hash(var_to_bytes(am.surface_get_arrays(s)))])   # (a block scene's BoxMesh has no primitive type to ask)
		elif n is MultiMeshInstance3D:
			var mm: MultiMesh = n.multimesh
			var places: Array = []
			if DisplayServer.get_name() != "headless":   # (place by place as the renderer has them; a headless renderer keeps none for a batch made copy by copy)
				for c in mm.instance_count:
					places.append([mm.get_instance_transform(c), mm.get_instance_custom_data(c) if mm.use_custom_data else Color()])
			batches_seen[0] += 1
			batches_seen[1] += mm.instance_count
			line.append([mm.mesh.get_instance_id() if mm.mesh else 0, mm.instance_count, mm.use_custom_data, mm.use_colors, var_to_str(places), var_to_str(n.get_meta("places", PackedFloat32Array())), n.cast_shadow])
		elif n is CollisionShape3D:
			var sh: Shape3D = n.shape
			if sh == null:
				line.append("no shape")
			elif sh.resource_path.begins_with("res://"):
				line.append([sh.get_class(), "named", sh.get_instance_id()])
			else:
				line.append([sh.get_class(), var_to_str(sh.points) if sh is ConvexPolygonShape3D else var_to_str(sh.size) if sh is BoxShape3D else "?"])
		elif n is OmniLight3D:
			line.append([n.light_color, n.light_energy, n.omni_range])
		out.append(str(line))
		var kids: Array = []
		for ch in n.get_children():
			kids.append([ch, here])
		stack.append_array(kids)
	return out


## "" when two signatures are the same; otherwise where they first part.
static func differ(a: Array, b: Array) -> String:
	if a.size() != b.size():
		return "%d nodes built live, %d put back" % [a.size(), b.size()]
	for i in a.size():
		if a[i] != b[i]:
			return "node %d: %s" % [i, str(a[i]).left(120)]
	return ""


## The made faults of F5 (K1 same ground must fail): "heights", one height near the square's
## middle moved 5 cm up in the file; "ground", the lot's colour of its look changed.
## "things" / "trees" / "buildings": one box solid of that piece grown 5 cm.
static func make_part_fault(path: String, part: String) -> bool:
	var got = load_file(path)
	if got == null:
		return false
	if part == "heights" and got.heights.size() > 0:
		var h: PackedFloat32Array = got.heights
		h[h.size() / 2] += 0.05
		got.heights = h
	elif part == "ground" and got.ground.has("lot"):
		got.ground["lot"] = Color(1, 0, 1)
	elif part == "things" or part == "trees" or part == "buildings":
		var hit := false
		for rec: Dictionary in (got.things if part == "things" else got.trees if part == "trees" else got.buildings):
			if rec.has("shape") and rec["shape"][0] == "box":
				rec["shape"][1] += Vector3(0.05, 0.05, 0.05)
				hit = true
				break
		if not hit:
			return false
	else:
		return false
	save(got, path)
	print("BAKE fault: the %s of %s changed" % [part, path.get_file()])
	return true


## The made fault (K1 must fail): one point of one solid shape (a deck's or a kerb's) in the
## file moved 5 cm up.
static func make_fault(path: String) -> bool:
	var got = load_file(path)
	if got == null:
		return false
	for rec: Dictionary in got.street:
		if rec.has("shape") and rec["shape"][0] == "convex":
			var v: PackedVector3Array = rec["shape"][1]
			v[0] += Vector3(0, 0.05, 0)
			rec["shape"][1] = v
			save(got, path)
			print("BAKE fault: one point moved in %s" % path.get_file())
			return true
	return false
