extends Node
## Autoload "Mods".
## Finds every mod folder, reads its data files, and keeps one registry of
## everything that can be spawned. The base game is just the mod called "base".

const KINDS := {"props": "prop", "vehicles": "vehicle", "npcs": "npc"}
const RoadScene := preload("res://core/road_scene.gd")
const Guard := preload("res://core/mod_guard.gd")

var mods: Array = []          # [{id, name, version, dir}]
var defs: Dictionary = {}     # "mod:name" -> Dictionary of stats
var maps: Dictionary = {}     # "mod:name" -> Dictionary
var rules: Dictionary = {}    # "mod:name" -> Dictionary describing one world setting
var skipped: Array = []        # mod ids turned off with --skip-mod=ID
var last_check: Dictionary = {}   # result of comparing our mods with the host's
## What was refused as the mods loaded (P48, core/mod_guard.gd): [{mod, what, why}], each also
## printed as one line, "Mods: refused <what> (mod <id>): <why>". The rest of the game goes on.
var refused: Array = []
var unguarded := false         # --mods-unguarded: nothing is refused (tools/broken_mods.py's break)

## Raised for each refusal, as it is made (core/main.gd puts the count on the host's screen).
signal refusal(entry: Dictionary)

## Raised on a guest after joining: {ok, missing, different, extra} (lists of mod ids).
signal checked(report: Dictionary)


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--skip-mod="):
			skipped.append(arg.get_slice("=", 1))
	unguarded = "--mods-unguarded" in OS.get_cmdline_user_args()
	_model_switches()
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
	# --mod-root=<folder>: one more place to look, after the others, for this run only (a mod kept
	# outside the game's folder; tools/mod.py's scratch mod, which no other copy then sees).
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--mod-root="):
			roots.append(arg.get_slice("=", 1))
	return roots


func reload() -> void:
	mods.clear()
	_replaced.clear()
	defs.clear()
	maps.clear()
	rules.clear()
	refused.clear()
	_data_cache.clear()
	var found: Array = []
	var cands: Array = []          # [{id, needs, dir, info}] in the order of their names, base first
	var taken := {}                # mod id -> the folder that has it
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
			var dir: String = root.path_join(folder)
			if not FileAccess.file_exists(dir.path_join("mod.json")):
				continue
			var info = _read(dir.path_join("mod.json"))
			if info == null:
				refuse(str(folder), "the mod in %s" % folder, "its mod.json is not a JSON object")
				continue
			if info.is_empty():
				continue
			var mod_id: String = str(info.get("id", dir.get_file()))
			if skipped.has(mod_id):
				continue
			if taken.has(mod_id) and not unguarded:
				refuse(mod_id, "the mod in %s" % folder, "the id %s is the mod's in %s already" % [mod_id, taken[mod_id]])
				continue
			taken[mod_id] = folder
			var needs = info.get("needs", [])
			if needs is String:
				needs = [needs]
			if not needs is Array:
				refuse(mod_id, "the mod", "its needs is %s, not a list of mod ids" % JSON.stringify(needs))
				continue
			cands.append({"id": mod_id, "needs": needs.map(func(n): return str(n)), "dir": dir, "info": info})
	var order: Array = cands
	if not unguarded:
		var plan := Guard.load_order(cands)
		order = plan["order"]
		for pair in plan["refused"]:
			refuse(str(pair[0]["id"]), "the mod", str(pair[1]))
		for pair in plan["moved"]:
			print("Mods: %s loads after %s, which it needs" % pair)
	for c in order:
		_load_mod(c["dir"], c["info"])
	# Roads drawn in Godot's editor: each mod's maps/<map>_roads.tscn joins that map's "ways".
	for line in RoadScene.merge(maps, mods):
		print("Mods: roads scene: %s" % line)
	print("Mods: %d loaded, %d spawnable things, %d maps, %d refused, from %s" % [mods.size(), defs.size(), maps.size(), refused.size(), ", ".join(found)])


## Says one thing refused, in one line, and keeps it for the screen and the checks. A file read
## again (Mods.data reads a folder the loader read already) is one fault: refused, and counted, once.
func refuse(mod_id: String, what: String, why: String) -> void:
	var entry := {"mod": mod_id, "what": what, "why": why}
	if refused.has(entry):
		return
	refused.append(entry)
	print("Mods: refused %s (mod %s): %s" % [what, mod_id, why])
	refusal.emit(entry)


func _load_mod(dir: String, info: Dictionary) -> void:
	var mod_id: String = str(info.get("id", dir.get_file()))
	mods.append({"id": mod_id, "name": info.get("name", mod_id), "version": str(info.get("version", "")), "dir": dir, "hash": _fingerprint(dir)})
	var given := {}        # id -> the file of this mod that gave it
	for folder in KINDS:
		for path in _json_files(dir.path_join(folder)):
			var rel: String = str(folder).path_join(path.get_file())
			var got = _read(path)
			if got == null:
				refuse(mod_id, rel, "is not a JSON object")
				continue
			var def: Dictionary = got
			if def.is_empty():
				continue
			def["kind"] = KINDS[folder]
			def["mod"] = mod_id
			def["mod_dir"] = dir
			# A file may set "id" to override something from another mod.
			var id: String = str(def.get("id", mod_id + ":" + path.get_file().get_basename()))
			def["id"] = id
			if not unguarded:
				var why := ""
				if given.has(id):
					why = "repeats the id %s, which %s gives" % [id, given[id]]
				elif defs.has(id) and str(defs[id]["mod"]) != mod_id:
					why = Guard.shape_wrong(_bare(def), _bare(defs[id]))
					if why != "":
						why = "replaces %s with the wrong shape: %s" % [id, why]
				if why == "" and mod_id != "base":
					why = Guard.model_missing(def, dir, mods)
				if why == "":
					why = Guard.wheels_wrong(def)
				if why != "":
					refuse(mod_id, rel, why + (" (%s is kept)" % id if defs.has(id) else ""))
					continue
			given[id] = rel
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


## A file's object, or null if it is not a JSON object.
func _read(path: String):
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else null


## A thing's file without the keys the loader adds.
static func _bare(def: Dictionary) -> Dictionary:
	var out := def.duplicate()
	for k in ["kind", "mod", "mod_dir", "id"]:
		out.erase(k)
	return out


## The spawn menu's groups in the order it lists them. A thing is in its kind's group unless
## its file names another with "menu" (the skateboard says "ride", so it is listed with the
## things you ride, after the vehicles); a mod may name a group of its own, listed after these.
const MENU_ORDER := ["vehicle", "ride", "prop", "npc"]


## The group of the spawn menu a thing is listed in.
static func menu_group(def: Dictionary) -> String:
	return str(def.get("menu", def.get("kind", "")))


## Everything that should appear in the spawn menu, sorted by group (MENU_ORDER) then name.
func menu_entries() -> Array:
	var out: Array = []
	for id in defs:
		if not defs[id].get("hidden", false):
			out.append(defs[id])
	out.sort_custom(func(a, b):
		var ga := menu_group(a)
		var gb := menu_group(b)
		if ga != gb:
			var ra := MENU_ORDER.find(ga)
			var rb := MENU_ORDER.find(gb)
			ra = MENU_ORDER.size() if ra < 0 else ra
			rb = MENU_ORDER.size() if rb < 0 else rb
			return ra < rb if ra != rb else ga < gb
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
		var base_dir := dir_of("base")
		for m in mods:
			for path in _json_files(str(m["dir"]).path_join(folder)):
				var rel: String = folder.path_join(path.get_file())
				var got = _read(path)
				if got == null:
					if not unguarded:
						refuse(str(m["id"]), rel, "is not a JSON object")
					continue
				var d: Dictionary = got
				if d.is_empty():
					continue
				# A file that replaces the base game's of the same name keeps its shape (P48).
				if not unguarded and str(m["id"]) != "base" and base_dir != "":
					var theirs := base_dir.path_join(rel)
					if FileAccess.file_exists(theirs):
						var why := Guard.shape_wrong(d, _read(theirs))
						if why != "":
							refuse(str(m["id"]), rel, "replaces the base game's with the wrong shape: %s (the base game's is kept)" % why)
							continue
				out["%s:%s" % [m["id"], path.get_file().get_basename()]] = d
		if folder == "weather" and not unguarded:
			_weather_guard(out)
		_data_cache[folder] = out
	return _data_cache[folder]


## A weather a mod adds must have a way on: refuses a mod's states.json that adds one no `then`
## of the chain (as the mods leave it, a later mod's `then` replacing an earlier's whole) names.
func _weather_guard(files: Dictionary) -> void:
	var then := {}
	var base_states := {}
	for key: String in files:          # (in mod order)
		if key.get_slice(":", 1) == "chain" and files[key].get("then") is Dictionary:
			then = files[key]["then"]
		if key == "base:states" and files[key].get("states") is Dictionary:
			base_states = files[key]["states"]
	for key: String in files.keys():
		if key.get_slice(":", 1) != "states" or key.begins_with("base:"):
			continue
		var name := Guard.weather_unchained(files[key], base_states, then)
		if name != "":
			refuse(key.get_slice(":", 0), "weather/states.json", "adds the weather %s, and no chain's then says what follows it (the base game's weathers are kept)" % name)
			files.erase(key)


## As data(), but a file may set "id" to replace another mod's file whole (a later mod wins,
## as with spawnable things): mods/<mod>/districts/ is read this way. "id" is kept in the copy.
func data_by_id(folder: String) -> Dictionary:
	var out: Dictionary = {}
	var files := data(folder)
	for key: String in files:          # (in mod order: data() reads base first)
		var d: Dictionary = files[key].duplicate()
		var id := str(d.get("id", key))
		d["id"] = id
		out[id] = d
	return out


## The folder a mod was loaded from, or "" if there is no such mod.
## The file of a model a thing in mod_dir names: its own mod's, or another's ("base:models/driver.glb";
## core/mod_guard.gd model_file).
func model_path(mod_dir: String, given: String) -> String:
	return Guard.model_file(given, mod_dir, mods)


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
## If model_request() sent the file to another thread and it is not back yet, this waits for
## it (counted in model_stats "waited").
func model(path: String) -> Node3D:
	if _model_jobs.has(path):
		model_stats["waited"] += 1
		_model_take(path)
	if not _models.has(path):
		var began := Time.get_ticks_usec()
		_models[path] = _model_read(path)
		model_stats["main"] += 1
		model_stats["main_ms"] += (Time.get_ticks_usec() - began) / 1000.0
		model_main_paths.append(path)
	var template: Node3D = _models[path]
	return template.duplicate() as Node3D if template else null


# --- the first read of a model, on another thread (item 38; the city asks for a square's
# models when it begins the square, and builds the parts that draw them once they are back) ---

var _model_jobs: Dictionary = {}     # path -> {"task": WorkerThreadPool id (-1 until started), "job": {"path", "fault", and once done "out", "ms"}}
## How the models were read: "thread" on another thread; "main" by model() on the main thread
## (never asked for, or --models=main); "fallback" sent to a thread that gave nothing back for a
## file that is there, and read again on the main thread; "waited" model() wanting one still out.
var model_stats := {"asked": 0, "thread": 0, "thread_ms": 0.0, "main": 0, "main_ms": 0.0, "fallback": 0, "fallback_ms": 0.0, "waited": 0, "missing": 0}
var model_main_paths: Array = []     # each file model() read on the main thread, in order (tools/models.gd names them)
var models_on_main := false          # --models=main, or headless without --models=thread: model_request() does nothing, every model is read on the main thread (as before item 38)
var models_fault := false            # --models-fault: the other thread gives nothing back (a made fault: every one falls back to the main thread)


func _model_switches() -> void:
	var args := OS.get_cmdline_user_args()
	# Headless, Godot draws with a stand-in renderer whose list of materials is not safe to write
	# from two threads: a model read on the other thread while the main thread made a material
	# printed RID errors there (the two-copy test's guest, item 38). The renderers that draw a
	# window keep thread-safe lists (Godot's threaded resource loading relies on it), so there
	# the reads go to the other thread; headless only with --models=thread (tools/models.gd).
	var headless := DisplayServer.get_name() == "headless"
	models_on_main = "--models=main" in args or (headless and not "--models=thread" in args)
	models_fault = "--models-fault" in args


## Starts reading a model file on another thread, unless it is read already, on its way, or
## not there (model() then gives null, as it always did).
func model_request(path: String) -> void:
	if path == "" or _models.has(path) or _model_jobs.has(path) or models_on_main:
		return
	if not FileAccess.file_exists(path):
		_models[path] = null
		model_stats["missing"] += 1
		return
	model_stats["asked"] += 1
	_model_jobs[path] = {"task": -1, "job": {"path": path, "fault": models_fault}}
	_model_order.append(path)
	_model_pump()


# One job on the other thread at a time, in the order asked: reading a model makes materials
# and textures, and two threads making them at once broke the headless renderer's list of
# materials (RID errors, in tools/models.gd's first version, with 71 files read at once). A
# file takes 0.5 to 2 ms there, so one at a time keeps up with any square.
var _model_order: Array = []         # paths whose jobs have not started, in the order asked
var _model_running := ""             # the path whose job is on the other thread now ("" if none)


## Once a frame (core/city.gd, _work), so the jobs go on with nobody waiting for one.
func models_pump() -> void:
	if not _model_jobs.is_empty():
		_model_pump()


## Starts the next job if none is running.
func _model_pump() -> void:
	if _model_running != "":
		var t = _model_jobs.get(_model_running)
		if t != null and not WorkerThreadPool.is_task_completed(int(t["task"])):
			return
		_model_running = ""
	while not _model_order.is_empty():
		var p: String = _model_order.pop_front()
		if _model_jobs.has(p):
			_model_jobs[p]["task"] = WorkerThreadPool.add_task(_model_job.bind(_model_jobs[p]["job"]), false, "model %s" % p.get_file())
			_model_running = p
			return


## True when model() can give this model without reading the disk or waiting: read already,
## never asked for, or back from the other thread (which this takes in).
func model_ready(path: String) -> bool:
	_model_pump()
	var t = _model_jobs.get(path)
	if t == null:
		return true
	if int(t["task"]) < 0 or not WorkerThreadPool.is_task_completed(int(t["task"])):
		return false
	_model_take(path)
	return true


## How many models are still out on the other thread.
func models_in_flight() -> int:
	return _model_jobs.size()


## The work done on the other thread. Static, so it cannot touch the mod loader: it reads the
## file named in its own dictionary and writes only into that dictionary.
static func _model_job(job: Dictionary) -> void:
	var began := Time.get_ticks_usec()
	if not bool(job["fault"]):
		var made := _model_read(str(job["path"]))
		if made:
			job["out"] = made
	job["ms"] = (Time.get_ticks_usec() - began) / 1000.0


## Takes a model back from the other thread (waiting for it if it is not done). A job that
## gave nothing back for a file that is there is read again here, on the main thread.
## One not started yet is read here, on the main thread, and counted as such.
func _model_take(path: String) -> void:
	var t: Dictionary = _model_jobs[path]
	_model_jobs.erase(path)
	if int(t["task"]) < 0:
		_model_order.erase(path)
		var at := Time.get_ticks_usec()
		_models[path] = _model_read(path)
		model_stats["main"] += 1
		model_stats["main_ms"] += (Time.get_ticks_usec() - at) / 1000.0
		model_main_paths.append(path)
		return
	WorkerThreadPool.wait_for_task_completion(int(t["task"]))
	if _model_running == path:
		_model_running = ""
	_model_pump()
	var job: Dictionary = t["job"]
	if job.has("out"):
		_models[path] = job["out"]
		model_stats["thread"] += 1
		model_stats["thread_ms"] += float(job.get("ms", 0.0))
		return
	var began := Time.get_ticks_usec()
	_models[path] = _model_read(path)
	model_stats["fallback"] += 1
	model_stats["fallback_ms"] += (Time.get_ticks_usec() - began) / 1000.0
	if _models[path] == null:
		push_warning("Mods: model '%s' could not be read." % path)


static func _model_read(path: String) -> Node3D:
	if not FileAccess.file_exists(path):
		return null
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) == OK:
		return doc.generate_scene(state) as Node3D
	return null


func _exit_tree() -> void:
	_model_order.clear()
	for path in _model_jobs:             # (none left running as the program quits: see core/city.gd, _exit_tree)
		if int(_model_jobs[path]["task"]) >= 0:
			WorkerThreadPool.wait_for_task_completion(int(_model_jobs[path]["task"]))
		var out = _model_jobs[path]["job"].get("out")
		if out:
			out.free()
	_model_jobs.clear()
	for path in _models:
		if _models[path]:
			_models[path].free()
	_models.clear()


# --- audio straight from mod folders ---

var _sounds: Dictionary = {}
var _replaced: Dictionary = {}     # path -> the file replaced() found for it


## The file that is really used for `path`. A file inside mods/base/ is replaced by a file at
## the same place inside another mod (mods/base/sounds/horn.wav by mods/<mod>/sounds/horn.wav),
## the last mod loaded winning, so a modder changes a base sound without editing the base game.
## Any other path is given back as it is. (A guest whose mods differ from the host's is told so
## when it joins, as for any other file: the fingerprint covers every file.)
func replaced(path: String) -> String:
	if _replaced.has(path):
		return _replaced[path]
	var out := path
	var base := dir_of("base")
	if base != "" and path.begins_with(base + "/"):
		var rel := path.trim_prefix(base + "/")
		for i in range(mods.size() - 1, -1, -1):
			var m: Dictionary = mods[i]
			if str(m["id"]) == "base":
				break
			var theirs := str(m["dir"]).path_join(rel)
			if FileAccess.file_exists(theirs):
				out = theirs
				break
	_replaced[path] = out
	return out


## For script mods: an audio file (.wav, .ogg or .mp3) loaded straight from disk, no editor
## import needed. Give the full path, e.g. Mods.dir_of("base").path_join("sounds/pistol.wav").
## Returns null if the file is missing or cannot be read. To change a sound, replace the file:
## or, without touching mods/base/, put a file of the same name in your own mod (base's
## sounds/horn.wav is replaced by <your mod>/sounds/horn.wav; see replaced()).
## A .json is a list of takes, {"takes": ["sounds/punch.wav", "sounds/punch_2.wav"]}, from the same
## mod: each play picks one, never the same entry twice running. A take listed twice is heard more often.
func sound(path: String) -> AudioStream:
	path = replaced(path)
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
			"json":
				stream = _takes(path)
	_sounds[path] = stream
	return stream


func _takes(path: String) -> AudioStream:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	var out := AudioStreamRandomizer.new()
	out.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
	out.random_pitch = 1.0
	out.random_volume_offset_db = 0.0
	for f in (d.get("takes", []) if d is Dictionary else []):
		var take := sound(path.get_base_dir().get_base_dir().path_join(str(f))) if str(f).get_extension() != "json" else null
		if take != null:
			out.add_stream(-1, take)
	return out if out.streams_count > 0 else null
