extends Node
## The world file and the player's mark (player homes, step H1; Ada's design, Iteration 216, S1 to S3).
##
## Two files, and the line between them is who owns what:
## - `user://player.cfg`, on every player's own machine: its **secret**, 32 random bytes made at the
##   first start. It is never sent to anyone, never printed, never in a log line or a bug report.
## - `user://worlds/<map>/world.json`, on the HOST only: everything a world keeps about its players,
##   by record. A single-player game is the host of its own world. A guest's machine writes none.
##
## The mark: the host sends its world id on joining; the guest answers with
## SHA-256(secret + world id), its **mark** for that world. The host keys the player's record by the
## SHA-256 of the mark and holds the mark itself only while they are in. So the same machine is the
## same player in the same world, a mark is good in one world only, and the file holds nothing that
## could be sent to pass as a player. Two copies on one machine share one secret: the second to join
## with a mark already in the game is a visitor with no record (not refused). `--player-secret=<word>`
## gives a copy a secret of its own (tests), and writes no player.cfg.
##
## The file (S3), checked part by part before use; a record's parts that this step does not know
## (a home, a chest, an id from a mod taken out) are written back as they were:
##     { "form": 1, "id_form": 1, "world": "<random, made once>", "map": "base:region",
##       "players": { "<SHA-256 of the mark, 64 hex>": { "seen": "2026-12-06", ... } } }
## A file that does not parse, or of a later form, is moved aside (world.bad.<time>.json), a new one
## is begun and the host is told on the screen; never mended by guessing. Written by the host only,
## on a change at most once every `EVERY` seconds and on quitting, to a second name and then renamed
## over the first, so a crash mid-write leaves the old file whole.
##
## Only a real game keeps a file (main.plays_only()): a test or tool keeps its world in memory, unless
## it sets `folder` and `keep` itself (tools/world.gd writes under user://worlds/_test_<port>/).
## Read by later steps through `record(peer)` (a player's record, {} for a visitor) and `changed()`.
## `--world-folder=<name>` keeps the world in user://worlds/<name>/ whatever the game is (a check that
## writes a world in one copy and reads it back in a fresh one: tools/world_keeps.py, pool P32).
##
## Beside "players", what the world itself keeps (pool P32): "clock" {"day", "seed", "born", "hour"}
## (core/main.gd, begin_clock and keep_back), "trains" {"t": the trains' clock, "late": each line's
## [lateness, held since]} (core/trains.gd) and "hours_broken" {door key: trade}, the shop locks broken
## and not yet mended (core/hours_keeper.gd), and "broken_things" {"cx,cz,n": {"id": the kind, "day": the world's day it broke}},
## the street things a car or a ram broke and nothing has mended (core/city.gd break_thing, card B03). The file is written on quitting, on a change (at most
## every EVERY seconds) and every TICK seconds while it runs, so the hour and the trains are kept too.

## The version rules (pool P47; checked by tools/save_compat.gd against worlds saved by Iteration 250
## and 280, tools/save_compat/):
## 1. A part added is added to FIELDS. An older file lacks it, and whatever reads it must begin it as
##    a new world would (main.begin_clock does for "clock"). No new form for that.
## 2. A part renamed is a line in RENAMED (old name -> new name, top level or in a player's record),
##    never a rename alone: migrate() moves an old file's value across when it reads it. A part in a
##    saved world that is in neither FIELDS nor RENAMED nor DROPPED fails the check.
## 3. A part taken out is a line in DROPPED (its name -> why): an old file's value is taken out on
##    reading, and said in the log ("FILES dropped: world.json: ...") and on the host's screen.
## 4. A part no build knows (a later build's, a mod's taken out) is kept and written back as it was.
## 5. FORM goes up only when a part keeps its name but changes its meaning, so that an older build
##    would misread the file: an older build puts a later form aside, never reads it.
const FIELDS := {
	"top": ["form", "id_form", "world", "map", "players", "clock", "trains", "hours_broken", "money", "flybys", "broken_things", "ended"],
	"record": ["seen", "home", "more", "door", "chest", "berths", "arrival"],
}
const RENAMED := {"top": {}, "record": {}}
const DROPPED := {"top": {}, "record": {}}

const FORM := 1
const ID_FORM := 1
const EVERY := 3.0                        # seconds: the most often the file is written
const TICK := 30.0                        # seconds: written at least this often while a kept world runs (the hour and the trains move on: P32)
const PLAYER_CFG := "user://player.cfg"
const WORLDS := "user://worlds/"

signal joined(peer: int, key: String)     # a player's mark has been taken: key is their record's ("" for a visitor)
## Each time the file is about to be written (the host): the world's moving parts that are not a
## player's (the hour, the trains, the broken shop locks: main._keep_world, pool P32) written into `d`.
signal saving(d: Dictionary)

var main: Node
var folder := ""                          # where this world's file lives (begin() sets it from the map)
var keep := false                         # write the file at all (a real game, or a test that says so)
var unchecked := false                    # tools/world.gd --world-break=unchecked: the file used as it was read (to show the check fails)
var fault_short := false                  # tools/world.gd W8: the next write comes out half with nothing said, as on a full disk
var unguarded := false                    # tools/world.gd --world-break=unguarded: that write renamed over the good file all the same, as before
var data: Dictionary = {}                 # the world, as in the file
var keys: Dictionary = {}                 # peer -> its record's key ("" for a visitor), while they are in
var written := 0                          # how many times this machine wrote the file (a guest: always 0)
var world_seen := ""                      # a guest: the world id the host sent (not secret)
var said := ""                          # the last thing told to the host about the file (a test reads it)
var fields: Dictionary = FIELDS.duplicate(true)     # (vars, so tools/save_compat.gd can play a rename: --savecompat-break=rename)
var renames: Dictionary = RENAMED.duplicate(true)
var drops: Dictionary = DROPPED.duplicate(true)
var migrated: Array = []                  # what migrate() did to the file last read, one line each (a test reads it)
var _marks: Dictionary = {}               # peer -> its mark, while they are in (never written, never printed)
var _doubted: Dictionary = {}             # host: peer -> [its mark, the peer already in with that mark]: who is asked if they are still there
var _secret := PackedByteArray()
var _dirty := false
var _last_write := -1000.0
var _begun := false
var wait_for_identity := false      # maps can choose a first-visit start at world_opened


func setup(m: Node) -> void:
	main = m
	_secret = _load_secret()


## The host's world begins: the file read (or made), and the host's own mark taken as player 1.
var own_world := false
var _base_folder := ""
var _mode := ""
var _blocked := false
var _end_written := false


func begin(map: String, mode: String = "") -> void:
	if not multiplayer.is_server():
		return
	if OS.get_environment("OC_FILES_FAULT") == "world":      # (the made fault, tools/files.py: the file used as read, as --world-break=unchecked)
		unchecked = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--world-folder="):
			folder = WORLDS + _safe_name(arg.get_slice("=", 1)) + "/"
			keep = true
	if folder == "":
		folder = WORLDS + _safe_name(map) + "/"
	# A Sandbox name can itself end in _no_bull. Its single safe name
	# can never reach a world file inside this separate directory.
	_mode = mode
	_blocked = false
	_end_written = false
	own_world = bool(Modes.available.get(mode, {}).get("own_world", false))
	_base_folder = folder
	# Only the check's fresh, random folder may run the shared-folder fault.
	var test_name := folder.trim_suffix("/").get_file()
	var shared_fault := OS.get_cmdline_user_args().has("--nobull-check=isolation") \
		and OS.get_cmdline_user_args().has("--nobull-break=shared") \
		and test_name.begins_with("_nobull_") and test_name.length() == 40 \
		and test_name.trim_prefix("_nobull_").is_valid_hex_number()
	if own_world and not shared_fault:
		folder = WORLDS + "no_bull/" + test_name + "_no_bull/"
	if not keep:
		keep = main != null and main.plays_only()
	_begun = true
	data = _read(map)
	if _blocked:
		_begun = false
		return
	if str(data.get("map", "")) != map:
		data["map"] = map
	wait_for_identity = false
	Hooks.emit("world_opened", {"map": map, "save": self})
	take(multiplayer.get_unique_id(), mark_for(_secret, str(data["world"])))


## Begin again (tools/world.gd, after setting `folder` and `keep`): every mark let go, the file
## read again. Guests already in are greeted again.
func restart(map: String) -> void:
	keys.clear()
	_marks.clear()
	_doubted.clear()
	_dirty = false
	_begun = false
	if own_world:
		folder = _base_folder
	begin(map, _mode)
	for peer in multiplayer.get_peers():
		greet(peer)


## The host has met a guest: it is sent the world id, and answers with its mark.
func greet(peer: int) -> void:
	if multiplayer.is_server() and _begun:
		_world_id.rpc_id(peer, str(data["world"]))


## A guest has gone: its mark is let go (its record stays in the file).
func left(peer: int) -> void:
	keys.erase(peer)
	_marks.erase(peer)
	_doubted.erase(peer)
	for p in _doubted.keys():             # (it was the dead link of a player already back: the record is theirs)
		if int(_doubted[p][1]) == peer:
			var mark: PackedByteArray = _doubted[p][0]
			_doubted.erase(p)
			_take_back.call_deferred(p, mark)


## A player's record ({} for a visitor, or a peer whose mark has not come yet). Later steps write
## into it and then call changed().
func record(peer: int) -> Dictionary:
	var key: String = keys.get(peer, "")
	if key == "":
		return {}
	return data["players"][key]


## Their mark has come, but another link still holds it, and it is not known yet if anyone is there.
func in_doubt(peer: int) -> bool:
	return _doubted.has(peer)


func is_visitor(peer: int) -> bool:
	return keys.has(peer) and keys[peer] == ""


func changed() -> void:
	_dirty = true


static func mark_for(secret: PackedByteArray, world: String) -> PackedByteArray:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(secret)
	ctx.update(world.to_utf8_buffer())
	return ctx.finish()


static func key_for(mark: PackedByteArray) -> String:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(mark)
	return ctx.finish().hex_encode()


## The host takes a player's mark (its own, or one a guest sent): their record found or begun. A
## mark already held by someone in the game makes this one a visitor, with no record.
func take(peer: int, mark: PackedByteArray) -> String:
	if not multiplayer.is_server() or keys.has(peer):
		return keys.get(peer, "")
	if mark.size() != 32:
		return ""
	var key := key_for(mark)
	if keys.values().has(key):
		var holder := int(keys.find_key(key))
		if _doubted.has(peer):
			return ""
		if multiplayer.get_peers().has(holder) and multiplayer.get_peers().has(peer) and not Net.hole("ghost"):
			_doubted[peer] = [mark, holder]
			_still_there.rpc_id(holder)
			return ""
		_visits(peer)
		return ""
	keys[peer] = key
	_marks[peer] = mark
	var players: Dictionary = data["players"]
	if not players.has(key) or not players[key] is Dictionary:
		players[key] = {}
		Hooks.emit("new_resident", {"id": peer, "record": players[key]})
	players[key]["seen"] = Time.get_date_string_from_system()
	_dirty = true
	joined.emit(peer, key)
	return key


## A second copy with the same secret, the first still in the game: a visitor.
func _visits(peer: int) -> void:
	keys[peer] = ""
	joined.emit(peer, "")


## A mark that another guest holds: a second copy on their machine, or the same player back after a crash or
## a lost network while the host still waits for the old link (5 to 30 s). The old one is asked: if it answers,
## the new one is a visitor; if it is gone the link times out, left() is called, and the record is theirs.
## Until then they have none, as before a mark comes. (tools/rejoin.gd; --rejoin-break=ghost: a visitor at once, as before.)
@rpc("authority", "call_remote", "reliable")
func _still_there() -> void:
	_here.rpc_id(1)


@rpc("any_peer", "call_remote", "reliable")
func _here() -> void:
	if not multiplayer.is_server():
		return
	var who := multiplayer.get_remote_sender_id()
	for p in _doubted.keys():
		if int(_doubted[p][1]) == who:
			_doubted.erase(p)
			_visits(p)


func _take_back(peer: int, mark: PackedByteArray) -> void:
	if multiplayer.get_peers().has(peer):
		take(peer, mark)


@rpc("authority", "call_remote", "reliable")
func _world_id(world: String) -> void:
	if world.length() > 64:
		return
	world_seen = world
	_send_mark.rpc_id(1, mark_for(_secret, world))


@rpc("any_peer", "call_remote", "reliable")
func _send_mark(mark: PackedByteArray) -> void:
	if not multiplayer.is_server():
		return
	take(multiplayer.get_remote_sender_id(), mark)     # (who sent it is the network's word, never the message's)


func _process(_delta: float) -> void:
	if keep and _begun and multiplayer.is_server() and not _end_written:
		var now := Time.get_ticks_msec() / 1000.0
		if (_dirty and now - _last_write >= EVERY) or now - _last_write >= TICK:
			save()


## Leaving to the title (main.leave_to_title): the last write, made before anything is reset, and
## the exit write after it switched off, so the reset world is never written over the played one.
## A write that failed keeps the world running and dirty again (save() clears the mark first).
## Guests and worlds that are not kept have nothing to write: true.
func finish_for_title() -> bool:
	if not keep or not _begun or not multiplayer.is_server():
		return true
	if not _end_written and not save():
		changed()
		return false
	keep = false
	return true


func _exit_tree() -> void:
	if keep and _begun and not _end_written:                   # (always: the hour and the trains have moved on since the last write)
		save()


## End the city before showing the card. A failed write stays dirty for retry.
func end_city(card: Dictionary) -> bool:
	if not own_world or not keep or not multiplayer.is_server() or _blocked:
		return false
	if _end_written:
		return true
	data["ended"] = card.duplicate()
	if save():
		return true
	changed()
	return false


## Write the file now: to a second name, then renamed over the first.
func save() -> bool:
	if _end_written:
		return true
	if _blocked:
		return false
	_dirty = false
	_last_write = Time.get_ticks_msec() / 1000.0
	if not keep or not multiplayer.is_server() or folder == "":
		return false
	saving.emit(data)
	DirAccess.make_dir_recursive_absolute(folder)
	var path := folder + "world.json"
	var tmp := folder + "world.json.new"
	var text := JSON.stringify(data, "  ")
	if text == "":
		return false
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text.left(text.length() / 2) if fault_short else text)
	f.close()
	# Read back before it takes the good file's place: a full disk can cut a write short with nothing said
	# until the file is closed.
	if not unguarded and FileAccess.get_file_as_bytes(tmp) != text.to_utf8_buffer():
		return false
	if DirAccess.rename_absolute(tmp, path) != OK:
		return false
	written += 1
	_end_written = own_world and data.has("ended")
	return true


# --- reading, and checking every part before it is used ---

func _read(map: String) -> Dictionary:
	var path := folder + "world.json"
	if keep and own_world and DirAccess.dir_exists_absolute(path):
		_blocked = true
		said = "A folder is in the way of the No bull save."
		return {}
	if keep and not unchecked and DirAccess.dir_exists_absolute(path):
		said = "There is a folder where the world file goes (%s): this world is kept in memory only, and lost on quitting." % path.get_file()
		print("FILES dropped: world.json: " + said)
		if main != null and main.has_method("toast"):
			main.toast(said)
		return _new_world(map)
	if keep and FileAccess.file_exists(path):
		var text := FileAccess.get_file_as_string(path)
		var json := JSON.new()                # (not JSON.parse_string: a broken file is said once, on the screen, not as an engine error)
		var parsed = json.data if json.parse(text) == OK else null
		if own_world and parsed is Dictionary and parsed.has("ended"):
			var archive := folder + "world.ended.json"
			if FileAccess.file_exists(archive) or DirAccess.dir_exists_absolute(archive):
				archive = folder + "world.ended.%s.json" % Crypto.new().generate_random_bytes(16).hex_encode()
			if FileAccess.file_exists(archive) or DirAccess.dir_exists_absolute(archive) \
					or DirAccess.rename_absolute(path, archive) != OK:
				_blocked = true
				said = "Could not put the ended city aside. Check the save folder and try again."
				return {}
			return _new_world(map)
		if unchecked and parsed is Dictionary:
			return parsed
		var why := check(parsed)
		if why == "":
			migrated = migrate(parsed)
			for line in migrated:
				if line.begins_with("dropped"):
					print("FILES dropped: world.json: " + line)
			if migrated.any(func(l): return l.begins_with("dropped")):
				said = "The world file was written by an older build: " + ", ".join(migrated.filter(func(l): return l.begins_with("dropped"))) + "."
				if main != null and main.has_method("toast"):
					main.toast(said)
			return parsed
		if own_world:
			_blocked = true
			said = "Could not read this No bull city. Check the save folder and try again."
			return {}
		var aside := folder + "world.bad.%s.json" % Time.get_datetime_string_from_system(false, false).replace(":", "").replace("-", "")
		DirAccess.rename_absolute(path, aside)
		said = "The world file could not be read (%s): it was put aside as %s and a new world begun." % [why, aside.get_file()]
		if main != null and main.has_method("toast"):
			main.toast(said)
		push_warning("world file: " + said)
		if not unchecked:                 # (the made fault, OC_FILES_FAULT=world: nothing said in the log)
			print("FILES dropped: world.json: " + said)
	return _new_world(map)


func _new_world(map: String) -> Dictionary:
	_dirty = true
	return {"form": FORM, "id_form": ID_FORM, "world": Crypto.new().generate_random_bytes(16).hex_encode(),
		"map": map, "players": {}}


## An older file brought to this build's names (the version rules above, 2 and 3), in place: each
## renamed part moved to its new name (unless the file has the new name too: then the old is left,
## as a part no build knows), each dropped part taken out. One line for each thing done.
func migrate(d: Dictionary) -> Array:
	var out: Array = []
	_migrate_one(d, "top", "", out)
	for key in d.get("players", {}):
		if d["players"][key] is Dictionary:
			_migrate_one(d["players"][key], "record", "a player's ", out)
	return out


func _migrate_one(d: Dictionary, where: String, who: String, out: Array) -> void:
	var ren: Dictionary = renames.get(where, {})
	for old in ren:
		if d.has(old) and not d.has(ren[old]):
			d[ren[old]] = d[old]
			d.erase(old)
			out.append("renamed %s\"%s\" to \"%s\"" % [who, old, ren[old]])
	var drop: Dictionary = drops.get(where, {})
	for name in drop:
		if d.has(name):
			d.erase(name)
			out.append("dropped %s\"%s\" (%s)" % [who, name, drop[name]])


## The parts of a world (top level, and in each player's record) that this build neither knows nor
## migrates: a saved world holding one means a part was renamed or taken out without a line in
## RENAMED or DROPPED (tools/save_compat.gd). `extra` names parts known to be left by no build (a
## test's own). Each as "top:<name>" or "record:<name>".
func unknown_parts(d: Dictionary, extra: Array = []) -> Array:
	var out: Array = []
	for where in ["top", "record"]:
		var recs: Array = [d] if where == "top" else d.get("players", {}).values()
		for r in recs:
			if not r is Dictionary:
				continue
			for k in r:
				var tag := "%s:%s" % [where, k]
				if not (fields[where] as Array).has(k) and not (renames[where] as Dictionary).has(k) \
						and not (drops[where] as Dictionary).has(k) and not extra.has(tag) and not out.has(tag):
					out.append(tag)
	return out


## "" when the file can be used as it is; otherwise why not. Parts this step does not use (in a
## record, or beside "players") are left alone, to be written back as they were.
static func check(d) -> String:
	if not d is Dictionary:
		return "it is not a JSON object"
	if not (d.get("form") is float or d.get("form") is int) or int(d["form"]) < 1:
		return "it has no form number"
	if int(d["form"]) > FORM:
		return "it is of a later form (%d) than this game reads (%d)" % [int(d["form"]), FORM]
	var w = d.get("world")
	if not w is String or w.length() < 8 or w.length() > 64:
		return "it has no world id"
	if not d.get("players") is Dictionary:
		return "it has no list of players"
	for key in d["players"]:
		if not key is String or key.length() != 64 or not key.is_valid_hex_number():
			return "a player's key is not a key"
		if not d["players"][key] is Dictionary:
			return "a player's record is not a record"
	return ""


# --- the secret: this machine's, kept in user://player.cfg ---

func _load_secret() -> PackedByteArray:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--player-secret="):
			return arg.get_slice("=", 1).sha256_buffer()
	if main != null and not main.plays_only():
		return Crypto.new().generate_random_bytes(32)     # (a test or tool: a secret of its own, nothing written)
	var cfg := ConfigFile.new()
	var why := ""                         # (said in the log when a file there could not be used: pool P11, tools/files.py)
	if DirAccess.dir_exists_absolute(PLAYER_CFG):
		why = "a folder where the file goes"
	elif FileAccess.file_exists(PLAYER_CFG):
		var err := cfg.load(PLAYER_CFG)
		if err != OK:
			why = "it could not be read (%s)" % error_string(err)
			cfg = ConfigFile.new()        # (whatever a failed load left half read is not kept)
		else:
			var raw = cfg.get_value("player", "secret", "")
			var hex: String = raw if raw is String else ""
			if hex.length() == 64 and hex.is_valid_hex_number():
				return hex.hex_decode()
			why = "it holds no secret this game reads" if cfg.has_section_key("player", "secret") else "it holds no secret"
	var made := Crypto.new().generate_random_bytes(32)
	cfg.set_value("player", "secret", made.hex_encode())
	var saved := cfg.save(PLAYER_CFG)
	if why != "" and OS.get_environment("OC_FILES_FAULT") != "player":     # (the made fault: nothing said, so tools/files.py must FAIL)
		print("FILES dropped: player.cfg: %s; a new secret made, so this machine is a new player in every world%s" % [why,
			"" if saved == OK else ", and it cannot be kept (%s): a new one each start" % error_string(saved)])
	elif saved != OK:
		print("FILES player.cfg cannot be written (%s): a new secret each start" % error_string(saved))
	return made


func _safe_name(map: String) -> String:
	var out := ""
	for c in map:
		out += c if (c >= "a" and c <= "z") or (c >= "A" and c <= "Z") or (c >= "0" and c <= "9") or c == "_" or c == "-" else "_"
	return out if out != "" else "world"


## For tools/world.gd only: the hex of this machine's mark for a world id, to look for in logs.
func mark_hex_for(world: String) -> String:
	return mark_for(_secret, world).hex_encode()


func secret_hex() -> String:
	return _secret.hex_encode()
