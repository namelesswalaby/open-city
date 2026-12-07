extends Node
## Check (pool P47): an old save in a new build. The worlds in tools/save_compat/ were saved by older
## builds' own code (tools/save_compat.py make: Iteration 250 and 280); each is read here as a host
## reads its world file, and the version rules in core/world_save.gd's head are held to:
##     godot --headless --path . -- --host --savecompat --port=24631 [--savecompat-break=rename]
## For each saved world:
##   S1 every part of it (top level, and in each player's record) is known to this build, or renamed
##      or dropped by a line in RENAMED or DROPPED: a part renamed without a migration FAILS here.
##   S2 read as the host's world file: not put aside, the same world id, and the host (the same secret
##      as made it) comes back as the same player, its record found.
##   S3 written again by this build: every part kept as it was (the map aside: a world is played on
##      the map the host chose), the part a mod left kept too, and the parts this build adds begun
##      ("clock" at day 0).
##   S4 what this build wrote has no part it does not know (the record's parts as this build's own
##      calls write them: a houseboat stood, taken, its door opened).
## And once:
##   M1 a rename with its migration (chest -> box, as a later build might): the old value moved
##      across, nothing unknown left.
##   M2 a part dropped (berths): taken out on reading, and said, in the log and to the host.
## `--savecompat-break=rename`: this build plays that "chest" was renamed "box" in the code with no
## line in RENAMED: S1 must FAIL for both saved worlds. `--savecompat-break=lose`: every record's "door" lost
## after reading, nothing said: S3 must FAIL for both.

const DIR := "res://tools/save_compat/"
const EXTRA := ["top:_made_by", "top:_compat_mod"]   # (parts the saves carry for the check: who made it, a mod's)
const SECRET := "compat-host"                       # (tools/save_make.gd made the saves with it)

var main: Node
var ws: Node
var failed := 0
var checks := 0
var folder := ""
var lose := false                     # --savecompat-break=lose: a part lost on reading, nothing said: S3 must FAIL


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	ws = main.world_save
	var port := "0"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = a.get_slice("=", 1)
		if a == "--savecompat-break=lose":
			lose = true
		if a == "--savecompat-break=rename":
			(ws.fields["record"] as Array).erase("chest")
			(ws.fields["record"] as Array).append("box")
	if not OS.get_cmdline_user_args().has("--player-secret=" + SECRET):
		ws._secret = SECRET.sha256_buffer()     # (the host is the player who made the saves)
	folder = "user://worlds/_compat_%s/" % port
	ws.folder = folder
	ws.keep = true
	var names: Array = []
	for f in DirAccess.get_files_at(DIR):
		if f.begins_with("world_i") and f.ends_with(".json"):
			names.append(f)
	names.sort()
	_check(names.size() >= 2, "the saved worlds found: %s" % ", ".join(names))
	for f in names:
		await _one(f)
	await _migrations(names[0] if not names.is_empty() else "")
	ws.keep = false                       # (not written again on quitting, into the folder just taken away)
	_rm(folder)
	print("SAVECOMPAT: %s (%d checks, %d failed)" % ["PASS" if failed == 0 and checks > 0 else "FAIL", checks, failed])
	get_tree().quit()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": save compat, ", what)


static func _same(x, y) -> bool:
	return JSON.stringify(JSON.parse_string(JSON.stringify(x)), "", true) == JSON.stringify(JSON.parse_string(JSON.stringify(y)), "", true)


func _load_as_world(text: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	var f := FileAccess.open(folder + "world.json", FileAccess.WRITE)
	f.store_string(text)
	f.close()
	ws.said = ""
	ws.migrated = []
	ws.restart(main.map_id)
	main.begin_clock()
	main.keep_back()


func _written() -> Dictionary:
	ws.save()
	var d = JSON.parse_string(FileAccess.get_file_as_string(folder + "world.json"))
	return d if d is Dictionary else {}


func _one(name: String) -> void:
	var text := FileAccess.get_file_as_string(DIR + name)
	var old: Dictionary = JSON.parse_string(text)
	var tag := name.get_basename()
	var unknown: Array = ws.unknown_parts(old, EXTRA)
	_check(unknown.is_empty(), "S1 %s: every part known, renamed or dropped by a line (%s)" % [tag, "yes" if unknown.is_empty() else "not: " + ", ".join(unknown) + ": renamed without a migration?"])

	_load_as_world(text)
	var key: String = ws.keys.get(1, "")
	_check(not ws.said.contains("put aside") and str(ws.data.get("world")) == str(old["world"]) and key != "" and (old["players"] as Dictionary).has(key),
		"S2 %s: read, the same world (%s), the host is the same player (%s)" % [tag, str(ws.data.get("world")).left(8), "yes" if (old["players"] as Dictionary).has(key) else "no: '%s' %s" % [key.left(8), ws.said]])

	if lose:                              # (the made fault: a reader that loses a part and says nothing)
		for pk in ws.data["players"]:
			(ws.data["players"][pk] as Dictionary).erase("door")
	var now := _written()
	var lost: Array = []
	for k in old:
		if k == "map" or k == "players":
			continue
		if not _kept(now, k, old[k], "top", ""):
			lost.append(k)
	for pk in old["players"]:
		var was: Dictionary = old["players"][pk]
		var is_now = now.get("players", {}).get(pk)
		if not is_now is Dictionary:
			lost.append("record " + pk.left(8))
			continue
		for f in was:
			if f == "seen" and pk == key:
				continue                  # (the host's "seen" is today's: it has just come back)
			if not _kept(is_now, f, was[f], "record", "a player's "):
				lost.append("%s.%s" % [pk.left(8), f])
	var clock = now.get("clock")
	_check(lost.is_empty() and now.has("_compat_mod") and clock is Dictionary and int(clock.get("day", -1)) == 0,
		"S3 %s: written again, nothing lost (%s), a mod's part kept, the clock begun (%s)" % [tag, "yes" if lost.is_empty() else "lost: " + ", ".join(lost), JSON.stringify(clock)])

	# This build's own calls write a record: a houseboat stood near the spawn, taken, its door opened.
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var at := Vector3(float(s[0]) + 14.0, float(s[1]), float(s[2]))
	var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
	var pid := "_compat_now_" + tag
	main.homes.place({"id": pid, "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
	var door: Node3D = main.homes.places[pid]["door"] if main.homes.places.has(pid) else null
	if door != null:
		main.local_player().global_position = door.global_position + Vector3(0, 0.3, 0)
	for i in 5:
		await get_tree().physics_frame
	var took: String = main.homes.try_take(1, pid)
	var opened: String = main.homes.try_door(1, pid, false)
	now = _written()
	unknown = ws.unknown_parts(now, EXTRA)
	_check(took == "" and opened == "" and unknown.is_empty() and str(now["players"][key].get("home", "")) == pid,
		"S4 %s: this build's own save has only parts it knows (%s; took '%s', opened '%s')" % [tag, "yes" if unknown.is_empty() else "unknown: " + ", ".join(unknown), took, opened])
	main.homes.try_give_up(1, pid)


## A part of an old file kept in what this build wrote: under its name, or its new name (RENAMED);
## or, when DROPPED takes it out, gone and said (the migration's line for it).
func _kept(now: Dictionary, k: String, was, where: String, who: String) -> bool:
	if (ws.drops[where] as Dictionary).has(k):
		return not now.has(k) and ws.migrated.has("dropped %s\"%s\" (%s)" % [who, k, ws.drops[where][k]])
	return _same(now.get(str((ws.renames[where] as Dictionary).get(k, k))), was)


func _migrations(name: String) -> void:
	if name == "":
		return
	var text := FileAccess.get_file_as_string(DIR + name)
	var old: Dictionary = JSON.parse_string(text)
	var keep_f: Dictionary = ws.fields.duplicate(true)
	var keep_r: Dictionary = ws.renames.duplicate(true)
	var keep_d: Dictionary = ws.drops.duplicate(true)

	# M1: chest renamed box, with its migration.
	ws.fields = {"top": keep_f["top"], "record": (FIELDS_RECORD(keep_f)).filter(func(x): return x != "chest") + ["box"]}
	ws.renames = {"top": {}, "record": {"chest": "box"}}
	var d: Dictionary = old.duplicate(true)
	var lines: Array = ws.migrate(d)
	var moved := true
	for pk in old["players"]:
		var was: Dictionary = old["players"][pk]
		if was.has("chest"):
			moved = moved and _same(d["players"][pk].get("box"), was["chest"]) and not d["players"][pk].has("chest")
	var unknown: Array = ws.unknown_parts(d, EXTRA)
	var unmigrated: Array = ws.unknown_parts(old, EXTRA)    # (S1 with the rename's line in RENAMED: an old save is still known)
	_check(moved and unknown.is_empty() and unmigrated.is_empty() and lines.size() >= 1,
		"M1 a rename with its migration: chest moved to box (%s; %s)" % ["yes" if moved else "no", "; ".join(lines)])

	# M2: berths dropped: taken out on reading, and said.
	ws.fields = keep_f.duplicate(true)
	ws.renames = keep_r.duplicate(true)
	ws.drops = {"top": {}, "record": {"berths": "the check drops it"}}
	_load_as_world(text)
	var now := _written()
	var gone := true
	for pk in now.get("players", {}):
		gone = gone and not (now["players"][pk] as Dictionary).has("berths")
	var told: bool = ws.said.contains("dropped a player's \"berths\" (the check drops it)")
	_check(gone and told, "M2 a part dropped: taken out (%s) and said to the host ('%s')" % ["yes" if gone else "no", ws.said])

	ws.fields = keep_f
	ws.renames = keep_r
	ws.drops = keep_d


static func FIELDS_RECORD(f: Dictionary) -> Array:
	return (f["record"] as Array).duplicate()


func _rm(path: String) -> void:
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path + f)
	DirAccess.remove_absolute(path)
