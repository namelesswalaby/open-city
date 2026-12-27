extends Node
## Check: an update that changes only comments keeps the player's kept city; one that changes
## code throws it away (item 372; docs/lessons/what_we_missed.md row 4).
##   godot --headless --path . -- --solo --bakestamp [--bakestamp-break]
## A square's stamp holds the code of the 14 scripts that shape a square (core/baked.gd,
## SHAPERS). Until item 372 it held their bytes, so a changed comment made every kept square on
## every player's machine stale, and each update rebuilt the whole city live. Until item 392 it
## held all of core/city.gd, so any change to the queue, traffic or people did the same. Here
## squares near the start are built live and kept, in a cache of this check's own; then each is
## built again as a later build would, with a script read as if it had been edited (Baked.edits):
##   before     the old stamp (the file's md5) with a comment added: moved (what the item proves)
##   again      no edit (the squares settled): every square read
##   comment, comment after code, spaces, line endings: comments added to core/city_shape.gd (a
##              line of its own, one indented, one after code; blank lines), spaces at a line's
##              end, Windows line endings: every square read, none rebuilt
##   city code, city string: a line of code added to core/city.gd, a character added inside one
##              of its strings (it shapes no square since item 392): every square read
##   code       a line of code added to core/city_shape.gd: every square stale, rebuilt live
##   string     one character added inside a string that holds a `#` (core/city_shape.gd's, or
##              core/square.gd's if it has none found once): every square stale
##   triple     "  # x" put after a line inside a three-quoted string (core/building_detail.gd's
##              shader: there it is the string's, not a comment): every square stale
## and code_part's cases one by one. --bakestamp-break leaves the code out of the stamp: the
## code, string and triple verdicts must FAIL.
## A block scene that holds another scene (as the Branches blocks hold their lifts): a square is
## given a block of two scenes written by this check in a folder of its own, and its stamp worked out:
##   nested stable          nothing changed: the same stamp
##   nested control         the outer scene changed: another stamp, and the first one when put back
##   nested changed         the inner scene alone changed: another stamp
##   nested changed stable  nothing changed since: that stamp again
## Ends BAKESTAMP: PASS or BAKESTAMP: FAIL (...).

const Baked := preload("res://core/baked.gd")
const BlockScene := preload("res://core/block_scene.gd")
## The inner mesh varies in depth. The outer scene references it and carries a revision number.
const INNER := "[gd_scene load_steps=2 format=3]\n\n[sub_resource type=\"BoxMesh\" id=\"car\"]\nsize = Vector3(2, 2.5, %s)\n\n[node name=\"lifts\" type=\"Node3D\"]\n\n[node name=\"Car\" type=\"MeshInstance3D\" parent=\".\"]\nmesh = SubResource(\"car\")\n"
const OUTER := "[gd_scene load_steps=2 format=3]\n\n[ext_resource type=\"PackedScene\" path=\"%s\" id=\"lifts\"]\n\n[node name=\"outer\" type=\"Node3D\"]\nmetadata/rev = %d\n\n[node name=\"Lifts\" parent=\".\" instance=ExtResource(\"lifts\")]\nmetadata/pad = false\n"
const CITY := "res://core/city.gd"          # (shapes no square: item 392)
const SHAPE := "res://core/city_shape.gd"   # (what in the city shapes one)
const SQUARES := 4

var main: Node
var city: Node
var said := 0
var failed: Array = []


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("BAKESTAMP %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--bakestamp-break"):
		Baked.fault_code = true
	_cases()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for r in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(r, 0)
	for i in 20:
		await get_tree().physics_frame
	city.set_physics_process(false)      # the loader held: nothing builds or takes down a square but this check
	var old_tag := Baked.tag
	var old_bake: bool = city.bake
	Baked.tag = "stamp_%d" % OS.get_process_id()
	Baked.edits = {}
	Baked.forget()
	city.bake = true
	var ks := _squares()
	if ks.size() < SQUARES:
		_verdict("squares to keep", false, "%d free squares with a way near the start, %d wanted" % [ks.size(), SQUARES])
	else:
		_run(ks)
		_nested(ks[0])
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for f in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(f))
	DirAccess.remove_absolute(dir)
	Baked.edits = {}
	Baked.fault_code = false
	Baked.tag = old_tag
	Baked.forget()
	city.bake = old_bake
	city.set_physics_process(true)
	print("BAKESTAMP: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


func _run(ks: Array) -> void:
	var text := FileAccess.get_file_as_string(SHAPE)
	var line := _a_code_line(text)
	var said_in := SHAPE                  # (a string holding a `#` found once: core/city_shape.gd's, or else core/square.gd's)
	var said_text := _a_string_with_hash(text)
	if said_text == "":
		said_in = "res://core/square.gd"
		said_text = _a_string_with_hash(FileAccess.get_file_as_string(said_in))
	var city_text := FileAccess.get_file_as_string(CITY)
	var city_said := _a_string_with_hash(city_text)
	var shader_line := _a_line_in_triple(FileAccess.get_file_as_string("res://core/building_detail.gd"))
	# The old stamp: the file's md5, before and after a comment.
	var before := FileAccess.get_md5(SHAPE)
	var after := (text + "\n# a comment, item 372\n").md5_text()
	_verdict("before", before != after, "the old stamp of core/city_shape.gd %s by one added comment: every kept square was stale after every update" % ("moved" if before != after else "did not move"))
	# Built and kept under this build's stamp.
	for k: Vector2i in ks:
		_build(k)
	var kept := 0
	for k: Vector2i in ks:
		kept += int(FileAccess.file_exists(Baked.path_of(city, k)))
	_verdict("kept", kept == ks.size(), "%d of %d squares near the start built live and kept" % [kept, ks.size()])
	_later("again", {}, ks, true)
	_later("comment", {SHAPE: [["", "\n# a comment of its own, item 372\n\t## and an indented one\n\n\n"]]}, ks, true)
	_later("comment after code", {SHAPE: [[line, line + "   # a comment after code"]]}, ks, true)
	_later("spaces", {SHAPE: [[line, line + "  \t"]]}, ks, true)
	_later("line endings", {SHAPE: [["\n", "\r\n"]]}, ks, true)
	_later("city code", {CITY: [["", "\nvar _item_392 := 1\n"]]}, ks, true)
	if city_said == "":
		_verdict("city string", false, "no string holding a # in core/city.gd to change")
	else:
		_later("city string", {CITY: [[city_said, city_said.insert(city_said.length() - 1, "x")]]}, ks, true)
	_later("code", {SHAPE: [["", "\nvar _item_372 := 1\n"]]}, ks, false)
	if said_text == "":
		_verdict("string", false, "no string holding a # in core/city_shape.gd or core/square.gd to change")
	else:
		_later("string", {said_in: [[said_text, said_text.insert(said_text.length() - 1, "x")]]}, ks, false)
	if shader_line == "":
		_verdict("triple", false, "no line inside a three-quoted string in core/building_detail.gd")
	else:
		_later("triple", {"res://core/building_detail.gd": [[shader_line, shader_line + "  # x"]]}, ks, false)


## Build every square again as a build with these edits would: all read (keep) or all rebuilt.
func _later(name: String, e: Dictionary, ks: Array, keep: bool) -> void:
	Baked.edits = e
	Baked.forget()
	var read := 0
	var stale := 0
	for k: Vector2i in ks:
		city._unload(k, false)
		var s0: Dictionary = city.bake_stats.duplicate(true)
		_build(k)
		read += int(city.bake_stats["read"]) - int(s0["read"])
		stale += int(city.bake_stats["stale"]) - int(s0["stale"])
	var ok := read == ks.size() and stale == 0 if keep else read == 0 and stale == ks.size()
	_verdict(name, ok, "%d of %d squares read, %d stale and rebuilt live (%s wanted)" % [read, ks.size(), stale, "all read" if keep else "all rebuilt"])
	# Back to this build: the squares kept again under its stamp.
	Baked.edits = {}
	Baked.forget()
	for k: Vector2i in ks:
		city._unload(k, false)
		_build(k)


## Square k given a block whose scene holds another scene, and its stamp worked out as each
## file changes. The scenes are this check's own, taken away after; the square gets its block back.
func _nested(k: Vector2i) -> void:
	var dir := "res://.test/bakestamp_%d_%d" % [OS.get_process_id(), Time.get_ticks_usec()]
	var inner := dir.path_join("lifts.tscn")
	var outer := dir.path_join("outer.tscn")
	if DirAccess.dir_exists_absolute(dir) or DirAccess.make_dir_recursive_absolute(dir) != OK:
		_verdict("nested fixture", false, "could not create an isolated scene folder")
		return
	var block := {}
	if _write(inner, INNER % "2") and _write(outer, OUTER % [inner, 1]):
		block = BlockScene.read(outer)
	if block.get("pieces", []).size() != 1 or not block.get("buildings", []).is_empty():
		_verdict("nested fixture", false, "the two scenes in %s were not written and read as one piece and no building" % dir)
	else:
		# A neighboring block contributes to the square's stamp. Use it so that
		# the square we actually build and reload keeps its original geometry.
		var cell: Dictionary = city.cells[k + Vector2i.RIGHT]
		var old_block: Dictionary = cell["block"]
		cell["block"] = block

		var first := _stamp(k)
		var again := _stamp(k)
		_verdict("nested stable", first == again, "nothing changed: the stamp %s" % ("held" if first == again else "moved"))

		var wrote := _write(outer, OUTER % [inner, 2])
		var moved := _stamp(k)
		wrote = _write(outer, OUTER % [inner, 1]) and wrote
		var back := _stamp(k)
		_verdict("nested control", wrote and moved != again and back == again,
			"the outer scene changed: the stamp %s; put back: %s" % ["moved" if moved != again else "did not move", "the first again" if back == again else "another"])

		_build(k)
		_later("nested disk unchanged", {}, [k], true)
		var outer_was := FileAccess.get_md5(outer)
		var inner_was := FileAccess.get_md5(inner)
		wrote = _write(inner, INNER % "3")
		var alone := wrote and FileAccess.get_md5(inner) != inner_was and FileAccess.get_md5(outer) == outer_was
		var changed := _stamp(k)
		_verdict("nested changed", alone and changed != back,
			"the inner scene %s: the stamp %s" % ["alone changed" if alone else "was not changed alone", "moved" if changed != back else "did not move: a kept square would be read as current"])

		var held := _stamp(k)
		_verdict("nested changed stable", held == changed, "nothing changed since: the stamp %s" % ("held" if held == changed else "moved"))
		_later("nested disk changed", {}, [k], false)
		_later("nested disk rebuilt", {}, [k], true)

		cell["block"] = old_block
	Baked.forget()
	for p: String in [inner, outer, dir]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(p))


## Square k's stamp as a new run would work it out: nothing remembered from before.
func _stamp(k: Vector2i) -> String:
	Baked.forget()
	return Baked.stamp_of(city, k)


func _write(path: String, text: String) -> bool:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text)
	f.close()
	return true


## code_part's cases: what it leaves out, and what it must keep.
func _cases() -> void:
	var same := [
		["a = 1", "a = 1  # note"], ["a = 1", "a = 1\t"], ["a = 1\nb = 2", "a = 1\n\n# x\nb = 2"],
		["a = 1\nb = 2", "a = 1\r\nb = 2"], ["s = \"x\"", "s = \"x\" # it's"], ["s = 'a#b'", "s = 'a#b' # c"],
		["s = \"q\\\"#\"", "s = \"q\\\"#\" # c"],
	]
	var differ := [
		["s = \"a#b\"", "s = \"a#c\""], ["s = 'a#b'", "s = 'a#'"], ["s = \"\"\"\n# one\n\"\"\"", "s = \"\"\"\n# two\n\"\"\""],
		["s = \"\"\"\nx  \n\"\"\"", "s = \"\"\"\nx\n\"\"\""], ["s = \"q\\\"#a\"", "s = \"q\\\"#b\""], ["a = 1", "a = 2"],
		["\ta = 1", "a = 1"], ["s = &\"#a\"", "s = &\"#b\""], ["s = r\"#a\"", "s = r\"#b\""],
	]
	var wrong: Array = []
	for c: Array in same:
		if Baked.code_part(c[0]) != Baked.code_part(c[1]):
			wrong.append("%s and %s should be one code" % [c[0].c_escape(), c[1].c_escape()])
	for c: Array in differ:
		if Baked.code_part(c[0]) == Baked.code_part(c[1]):
			wrong.append("%s and %s should differ" % [c[0].c_escape(), c[1].c_escape()])
	_verdict("cases", wrong.is_empty(), "%d pairs the same code, %d different%s" % [same.size(), differ.size(), (": " + "; ".join(wrong)) if not wrong.is_empty() else ""])


## A line of code with no comment, no string and nothing after it (one to put a comment after),
## not inside a three-quoted string (a shader's: there a `#` is the string's).
func _a_code_line(text: String) -> String:
	var inside := false
	for l: String in text.split("\n"):
		if l.count("\"\"\"") % 2 == 1:
			inside = not inside
			continue
		if not inside and l.begins_with("\t") and l.length() > 12 and l.find("#") < 0 and l.find("\"") < 0 and l.find("'") < 0 and l == l.strip_edges(false, true) and text.count(l) == 1:
			return l
	return ""


## A one-quoted string literal in the code (not in a comment) that holds a `#`.
func _a_string_with_hash(text: String) -> String:
	var re := RegEx.create_from_string("\"[^\"\\\\\\n]*#[^\"\\\\\\n]*\"")
	var code := Baked.code_part(text)
	for mt in re.search_all(text):
		var s := mt.get_string()
		if text.count(s) == 1 and code.count(s) == 1 and not s.contains("\"\"\""):
			return s
	return ""


## A line with code on it inside a three-quoted string (a `#` put after it is the string's, not a comment).
func _a_line_in_triple(text: String) -> String:
	var inside := false
	for l: String in text.split("\n"):
		if l.count("\"\"\"") % 2 == 1:
			inside = not inside
			continue
		if inside and l.strip_edges().length() > 8 and l.find("\"") < 0 and text.count(l) == 1:
			return l
	return ""


## Free squares near the start with a way in each (taken down if the loader built them).
func _squares() -> Array:
	var pool: Array = city.cells.keys()
	var start: Vector3 = main.local_player().global_position
	pool.sort_custom(func(a, b): return Vector2(a).distance_squared_to(Vector2(start.x, start.z) / 100.0) < Vector2(b).distance_squared_to(Vector2(start.x, start.z) / 100.0))
	var out: Array = []
	for k: Vector2i in pool:
		var cell = city.cell_at(k)
		if cell == null or cell.has("building") or cell.has("waking"):
			continue
		if city.ways != null and not city.ways.in_cell.is_empty() and city.ways.strips(k).is_empty():
			continue
		if cell["root"] != null:
			city._unload(k, false)
		out.append(k)
		if out.size() == SQUARES:
			break
	return out


## (Every square is taken down here with keep false: one kept in memory, item 381, is put back
## from there whole, and nothing is read from its file or kept: every verdict but "cases" and
## "before" failed so from item 381 to item 392.)
func _build(k: Vector2i) -> void:
	if city.cell_at(k)["root"] != null:
		city._unload(k, false)
	if city._kept.has(k):                 # (kept in memory before this check took it)
		city._unkeep(k).free()
	var guard := 0
	while not city._build_step(k) and guard < 500:
		guard += 1
	Baked.disk_finish()                   # (its file is finished off on another thread: here and whole before it is looked at)
