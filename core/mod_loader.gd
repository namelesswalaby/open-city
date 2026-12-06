extends Node
## Autoload "Mods".
## Finds every mod folder, reads its data files, and keeps one registry of
## everything that can be spawned. The base game is just the mod called "base".

const KINDS := {"props": "prop", "vehicles": "vehicle", "npcs": "npc"}
const RoadScene := preload("res://core/road_scene.gd")

var mods: Array = []          # [{id, name, version, dir}]
var defs: Dictionary = {}     # "mod:name" -> Dictionary of stats
var maps: Dictionary = {}     # "mod:name" -> Dictionary
var rules: Dictionary = {}    # "mod:name" -> Dictionary describing one world setting
var skipped: Array = []        # mod ids turned off with --skip-mod=ID
var last_check: Dictionary = {}   # result of comparing our mods with the host's

## Raised on a guest after joining: {ok, missing, different, extra} (lists of mod ids).
signal checked(report: Dictionary)


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--skip-mod="):
			skipped.append(arg.get_slice("=", 1))
	reload()
	multiplayer.peer_connected.connect(_on_peer_connected)


## Folders that are searched for mods, in load order.
func mod_roots() -> Array:
	# A build keeps its mods loose beside the program. Its pack may hold a mods/ folder too
	# (the models that block scenes are assembled from), which is not a place to look for mods.
	var roots: Array = []
	if OS.has_feature("editor"):
		roots.append("res://mods")
	else:
		roots.append(OS.get_executable_path().get_base_dir().path_join("mods"))
	roots.append("user://mods")
	return roots


func reload() -> void:
	mods.clear()
	defs.clear()
	maps.clear()
	rules.clear()
	var found: Array = []
	for root in mod_roots():
		if not DirAccess.dir_exists_absolute(root):
			continue
		found.append(root)
		var names: Array = Array(DirAccess.get_directories_at(root))
		names.sort()
		# "base" always loads first so other mods can override it on purpose.
		if names.has("base"):
			names.erase("base")
			names.push_front("base")
		for folder in names:
			_load_mod(root.path_join(folder))
	# Roads drawn in Godot's editor: each mod's maps/<map>_roads.tscn joins that map's "ways".
	for line in RoadScene.merge(maps, mods):
		print("Mods: roads scene: %s" % line)
	print("Mods: %d loaded, %d spawnable things, %d maps, from %s" % [mods.size(), defs.size(), maps.size(), ", ".join(found)])


func _load_mod(dir: String) -> void:
	var info: Dictionary = read_json(dir.path_join("mod.json"))
	if info.is_empty():
		return
	var mod_id: String = str(info.get("id", dir.get_file()))
	if skipped.has(mod_id):
		return
	mods.append({"id": mod_id, "name": info.get("name", mod_id), "version": str(info.get("version", "")), "dir": dir, "hash": _fingerprint(dir)})
	for folder in KINDS:
		for path in _json_files(dir.path_join(folder)):
			var def: Dictionary = read_json(path)
			if def.is_empty():
				continue
			def["kind"] = KINDS[folder]
			def["mod"] = mod_id
			def["mod_dir"] = dir
			# A file may set "id" to override something from another mod.
			var id: String = str(def.get("id", mod_id + ":" + path.get_file().get_basename()))
			def["id"] = id
			defs[id] = def
	for path in _json_files(dir.path_join("rules")):
		var rule: Dictionary = read_json(path)
		if not rule.is_empty():
			rules[mod_id + ":" + path.get_file().get_basename()] = rule
	for path in _json_files(dir.path_join("maps")):
		var map: Dictionary = read_json(path)
		if not map.is_empty():
			maps[mod_id + ":" + path.get_file().get_basename()] = map


func _json_files(dir: String) -> Array:
	var out: Array = []
	if not DirAccess.dir_exists_absolute(dir):
		return out
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() == "json":
			out.append(dir.path_join(f))
	out.sort()
	return out


func read_json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		return parsed
	push_warning("Mods: could not read %s" % path)
	return {}


## Everything that should appear in the spawn menu, sorted by kind then name.
func menu_entries() -> Array:
	var out: Array = []
	for id in defs:
		if not defs[id].get("hidden", false):
			out.append(defs[id])
	out.sort_custom(func(a, b):
		if a["kind"] != b["kind"]:
			return a["kind"] > b["kind"]
		return str(a.get("name", a["id"])) < str(b.get("name", b["id"])))
	return out


# --- making sure a guest has the same mods as the host ---

## A short code that changes if any file in the mod changes.
func _fingerprint(dir: String) -> String:
	var parts: Array = []
	for path in _all_files(dir):
		parts.append(path.trim_prefix(dir) + "=" + FileAccess.get_md5(path))
	return "|".join(parts).md5_text()


func _all_files(dir: String) -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at(dir):
		# Skip files the Godot editor generates next to the real ones.
		if f.get_extension() in ["uid", "import"]:
			continue
		out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_all_files(dir.path_join(d)))
	out.sort()
	return out


func _on_peer_connected(peer: int) -> void:
	if multiplayer.is_server():
		var list: Array = []
		for m in mods:
			list.append({"id": m["id"], "version": m["version"], "hash": m["hash"]})
		_compare.rpc_id(peer, list)


@rpc("authority", "call_remote", "reliable")
func _compare(host_mods: Array) -> void:
	var mine: Dictionary = {}
	for m in mods:
		mine[m["id"]] = m["hash"]
	var report := {"ok": true, "missing": [], "different": [], "extra": []}
	for h in host_mods:
		if not mine.has(h["id"]):
			report["missing"].append(h["id"])
		elif mine[h["id"]] != h["hash"]:
			report["different"].append(h["id"])
		mine.erase(h["id"])
	report["extra"] = mine.keys()
	report["ok"] = report["missing"].is_empty() and report["different"].is_empty() and report["extra"].is_empty()
	last_check = report
	if report["ok"]:
		print("MODCHECK ok")
	else:
		print("MODCHECK missing=%s different=%s extra=%s" % [report["missing"], report["different"], report["extra"]])
	checked.emit(report)


# --- any other data folder ---

var _data_cache: Dictionary = {}


## For script mods: every JSON file in <mod>/<folder>/ across all mods, as
## "mod:filename" -> contents. Example: Mods.data("crimes").
func data(folder: String) -> Dictionary:
	if not _data_cache.has(folder):
		var out: Dictionary = {}
		for m in mods:
			for path in _json_files(str(m["dir"]).path_join(folder)):
				var d: Dictionary = read_json(path)
				if not d.is_empty():
					out["%s:%s" % [m["id"], path.get_file().get_basename()]] = d
		_data_cache[folder] = out
	return _data_cache[folder]


## The folder a mod was loaded from, or "" if there is no such mod.
func dir_of(mod_id: String) -> String:
	for m in mods:
		if m["id"] == mod_id:
			return str(m["dir"])
	return ""


# --- models straight from mod folders ---

var _models: Dictionary = {}


## A fresh copy of a .glb / .gltf model loaded straight from disk, no editor import
## needed. Give the full path, e.g. Mods.dir_of("base").path_join("models/person.glb").
## Returns null if the file is missing or cannot be read. The file is read once;
## later calls copy the first result. Pass the copy to Look.convert() so it takes
## part in the game's look.
func model(path: String) -> Node3D:
	if not _models.has(path):
		var made: Node3D = null
		if FileAccess.file_exists(path):
			var doc := GLTFDocument.new()
			var state := GLTFState.new()
			if doc.append_from_file(path, state) == OK:
				made = doc.generate_scene(state) as Node3D
		_models[path] = made
	var template: Node3D = _models[path]
	return template.duplicate() as Node3D if template else null


func _exit_tree() -> void:
	for path in _models:
		if _models[path]:
			_models[path].free()
	_models.clear()


# --- audio straight from mod folders ---

var _sounds: Dictionary = {}


## For script mods: an audio file (.wav, .ogg or .mp3) loaded straight from disk, no editor
## import needed. Give the full path, e.g. Mods.dir_of("base").path_join("sounds/pistol.wav").
## Returns null if the file is missing or cannot be read. To change a sound, replace the file.
func sound(path: String) -> AudioStream:
	if _sounds.has(path):
		return _sounds[path]
	var stream: AudioStream = null
	if FileAccess.file_exists(path):
		match path.get_extension().to_lower():
			"wav":
				stream = AudioStreamWAV.load_from_file(path)
			"ogg":
				stream = AudioStreamOggVorbis.load_from_file(path)
			"mp3":
				stream = AudioStreamMP3.load_from_file(path)
	_sounds[path] = stream
	return stream
