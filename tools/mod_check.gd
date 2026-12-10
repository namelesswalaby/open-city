extends Node
## Check: a modder's first hour (P14). The game's half of tools/mod.py, which writes a scratch mod
## beside mods/example/ (a base sound replaced by name, one line of lore added) and starts the host:
##     -- --host --mod --map=example:yard --port=24611
## Everything it checks is made by data files alone; nothing in core/ names the example mod.
##   M1  the example mod is loaded (mods/example/mod.json).
##   M2  its car (vehicles/runabout.json) is spawnable, in the spawn menu, and spawns as a vehicle.
##   M3  its car's sound set (car_sounds/runabout.json): the horn is the mod's own file, and the
##       engine, which the mod does not ship, is the base game's file of the same name.
##   M4  its block (blocks/kiosk_yard.json) stands on its map (maps/yard.json), built, with its
##       kiosk and its beach ball; the base game's park beside it.
##   M5  its rule (rules/greeting.json) is installed with its default, and the mod's script
##       (scripts/greeter.gd) read it when the player joined.
##   M6  the scratch mod's sounds/horn.wav is played for the base game's horn: Mods.sound of the
##       base path gives the scratch file's sound, and the base car set's horn is it.
##   M7  the scratch mod's lore file ("adds": true) changes one district's story and keeps every
##       other name and story of the base map's lore.
## tools/mod.py --break=<name> makes each of these fail in turn (see there).

const SCRATCH := "zz_modcheck"

var main: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var args := OS.get_cmdline_user_args()
	var line := ""
	for a in args:
		if a.begins_with("--mod-line="):
			line = a.get_slice("=", 1)

	# M1
	var ex := Mods.dir_of("example")
	_check("M1", ex != "", "the example mod is loaded from %s" % ex.get_file())

	# M2
	var def: Dictionary = Mods.defs.get("example:runabout", {})
	var in_menu := Mods.menu_entries().any(func(d): return d.get("id", "") == "example:runabout")
	var car: Node = null
	if not def.is_empty():
		var at: Vector3 = main.local_player().global_position + Vector3(6, 0.8, 0)
		car = main.spawn_entity({"id": "example:runabout", "xform": Transform3D(Basis(), at), "transient": true})
	_check("M2", not def.is_empty() and def.get("kind") == "vehicle" and in_menu and car != null and car.get("sound_set") == "example:runabout" and car.get("def_id") == "example:runabout",
		"the runabout: def %s, kind %s, in the menu %s, spawned %s" % [not def.is_empty(), def.get("kind"), in_menu, car != null])

	# M3
	var set_: Dictionary = main.car_sound.sets.get("example:runabout", {})
	var own_horn: AudioStream = Mods.sound(ex.path_join("sounds/runabout_horn.wav"))
	var base_engine: AudioStream = Mods.sound(Mods.dir_of("base").path_join("sounds/engine.wav"))
	_check("M3", not set_.is_empty() and own_horn != null and _same(set_.get("horn"), own_horn) and base_engine != null and _same(set_.get("engine"), base_engine),
		"the runabout's set: found %s, horn the mod's own %s, engine the base's %s" % [not set_.is_empty(), _same(set_.get("horn"), own_horn), _same(set_.get("engine"), base_engine)])

	# M4: the yard is square (1, 0) of the example's map; the player stands in it.
	var cell: Dictionary = main.city.cells.get(Vector2i(1, 0), {})
	var park: Dictionary = main.city.cells.get(Vector2i(0, 0), {})
	var waited := 0.0
	while waited < 30.0 and not (cell.get("root") != null and is_instance_valid(cell.get("root"))):
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	var root: Node = cell.get("root") if cell.get("root") != null and is_instance_valid(cell.get("root")) else null
	var kiosk := 0
	var ball := false
	if root != null:
		kiosk = _count_named(root, "kiosk")
	await get_tree().create_timer(2.0).timeout
	ball = _any_entity(main, "example:beach_ball")
	_check("M4", main.map_id == "example:yard" and str(cell.get("block_id", "")) == "example:kiosk_yard" and root != null and kiosk > 0 and ball
		and str(park.get("block_id", "")) == "base:park",
		"map %s, square (1,0) %s, built %s after %.1f s, kiosk nodes %d, beach ball %s, park %s" % [main.map_id, cell.get("block_id", "none"), root != null, waited, kiosk, ball, park.get("block_id", "none")])

	# M5
	var greeter: Node = null
	for n in _all(get_tree().root):
		if n.get_script() != null and str(n.get_script().resource_path).ends_with("example/scripts/greeter.gd"):
			greeter = n
	_check("M5", Mods.rules.has("example:greeting") and Rules.get_value("example:greeting") == true and greeter != null and int(greeter.get("greeted")) >= 1,
		"rule installed %s, value %s, greeter running %s, greeted %s" % [Mods.rules.has("example:greeting"), Rules.get_value("example:greeting"), greeter != null, greeter.get("greeted") if greeter else "-"])

	# M6
	var scratch := Mods.dir_of(SCRATCH)
	var base_horn_path := Mods.dir_of("base").path_join("sounds/horn.wav")
	var theirs: AudioStream = Mods.sound(scratch.path_join("sounds/horn.wav")) if scratch != "" else null
	var got: AudioStream = Mods.sound(base_horn_path)
	var car_set: Dictionary = main.car_sound.sets.get("base:car", {})
	_check("M6", scratch != "" and theirs != null and got == theirs and _same(car_set.get("horn"), theirs) and Mods.replaced(base_horn_path) != base_horn_path,
		"scratch mod %s, base horn is the scratch file %s, the base car set's horn too %s" % [scratch != "", got == theirs and theirs != null, _same(car_set.get("horn"), theirs)])

	# M7: the base map's lore, as the game reads it, with the scratch mod's line.
	var plain := Mods.data("lore").duplicate()
	for k: String in plain.keys():
		if k.begins_with(SCRATCH + ":"):
			plain.erase(k)
	main.lore.read(plain, "base:region")
	var before: Dictionary = main.lore.names.duplicate(true)
	main.lore.read(Mods.data("lore"), "base:region")
	var after: Dictionary = main.lore.names.duplicate(true)
	var changed: Array = []
	for id in after:
		if not before.has(id) or str(before[id]) != str(after[id]):
			changed.append(id)
	var one: Dictionary = after.get("base:college", {})
	_check("M7", before.size() > 3 and before.size() == after.size() and changed == ["base:college"] and line != "" and str(one.get("story", "")) == line
		and str(one.get("name", "")) == str(before.get("base:college", {}).get("name", "?")),
		"names before %d, after %d, changed %s, the college's story is the mod's line %s, its name kept %s" % [before.size(), after.size(), changed, str(one.get("story", "")) == line, str(one.get("name", "")) == str(before.get("base:college", {}).get("name", "?"))])
	main.lore.read(Mods.data("lore"), str(main.map_id))

	print("MODCHECK: %d of %d checks passed" % [checks - failed, checks])
	print("MOD: %s" % ("PASS" if failed == 0 and checks == 7 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


func _check(id: String, ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("MODCHECK %s %s: %s" % [id, "ok" if ok else "FAIL", what])


## Two sounds are the same file: the same object, or (a looped copy) the same samples. Since item 290
## core/car_sound.gd's _looped pads a loop's ends with its own samples (no click at the seam), so `a`
## from a car's set is also the same file as `b` when it is `b` looped that way (item 405).
func _same(a, b) -> bool:
	if a == null or b == null:
		return false
	if a == b:
		return true
	if a is AudioStreamWAV and b is AudioStreamWAV:
		if a.data == b.data:
			return true
		var looped = main.car_sound._looped(b) if main != null and main.get("car_sound") != null else null
		return looped is AudioStreamWAV and a.data == looped.data
	if a is AudioStreamOggVorbis and b is AudioStreamOggVorbis:
		return a.packet_sequence == b.packet_sequence
	return false


func _count_named(n: Node, part: String) -> int:
	var c := 1 if part in str(n.name).to_lower() else 0
	for k in n.get_children():
		c += _count_named(k, part)
	return c


func _all(n: Node) -> Array:
	var out := [n]
	for k in n.get_children():
		out.append_array(_all(k))
	return out


func _any_entity(m: Node, id: String) -> bool:
	for n in _all(m):
		if str(n.get("def_id")) == id:
			return true
	return false
