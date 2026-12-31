extends Node
## The game keeps itself up to date, from its own title screen. No launcher, no script:
## the copy a player was given (tools/pack.ps1 makes it: Godot's own program and the
## game's files in one folder) asks GitHub which commit is the newest, fetches the files
## that changed since the one it has, has Godot look at them, and starts again.
##
## Only a copy that says where it came from does any of this: `install.json` beside
## project.godot ({"repo", "branch", "commit"}, written by tools/pack.ps1 and never in the
## repository), or the launcher's `version.txt` one folder up. A checkout does nothing.
## And only on a plain start: no switches, a window.
## It is loaded by the project itself (an autoload, "Updater"), before the game's own
## scripts and leaning on none of them: a version whose scripts do not load can still
## fetch the one that mends it.
##
## What is fetched: single files from raw.githubusercontent.com, named by GitHub's own
## comparison of the two commits. When that cannot be had (the commit here is unknown to
## GitHub, or more than a page of files changed) the whole game as GitHub's zip instead.
## Everything is fetched to `update/` in the game's folder first and put in place only
## when all of it has arrived; a player's own files (a mod of theirs) are never touched,
## since only paths the repository names are written or removed.
## `launcher.json`'s "leave_out" lists what a player's copy does not carry (art/, the logs).
## A newer commit is marked as installed only when Godot has finished looking at it and no
## model is left without its import (NAM-86); until then `preparing.json` says it is owed.
## What it did is written to `update.log` in the game's folder.

signal settled(how: String)

const REPO := "namelesswalaby/open-city"
const PAGE := 300            # GitHub's comparison names this many files at the most
const PENDING := "pending.json"   # in update/: what the last update could not write, for the next start
const PREPARE := "preparing.json" # in the game's folder: {"commit"} put in place but not yet shown ready
const TRIES := 5                  # Godot is asked again while each try leaves fewer models waiting
const PREPARE_LIMIT := 1800.0     # seconds one try may take before it is stopped (by its process id)

var state := "off"           # off, asking, newest, offline, fetching, preparing, restarting, failed
var said := ""               # the last line for the player
var have := ""
var newest := ""
var fetched := 0
var to_fetch := 0

var _dir := ""               # the game's folder
var _mark := {}              # where this copy came from
var _mark_file := ""
var _api := "https://api.github.com"
var _raw := "https://raw.githubusercontent.com"
var _site := "https://github.com"
var _panel: Control
var _doing := ""             # the second line in the box: which file
var _cancelled := false
var _curl := false           # ask through Windows' curl, since Godot could not make the secure connection
var _newest_version := ""
var _leave_out: Array = []
var _held: Array = []        # files the last update could not write, and still cannot
var _owed := ""              # the commit in place that Godot has not got ready yet
var _missing := 0            # ...and how many of its models have no import


## The game's folder, if this copy was put there for a player; else "".
static func installed_at() -> String:
	var dir := ProjectSettings.globalize_path("res://").trim_suffix("/")
	if OS.has_feature("editor") and (FileAccess.file_exists(dir.path_join("install.json")) or _sha(_read(dir.path_join("../version.txt")))):
		return dir
	return ""


func _ready() -> void:
	# First, on any start, before the game's other scripts load: what the last update could not write.
	var here := installed_at()
	if here != "" and FileAccess.file_exists(here.path_join("update").path_join(PENDING)):
		_dir = here
		_finish_pending()
	if here != "" and FileAccess.file_exists(here.path_join(PREPARE)):
		_dir = here
		_finish_preparing()
	if DisplayServer.get_name() == "headless" or not OS.get_cmdline_user_args().is_empty():
		return
	_dir = installed_at()
	if _dir == "":
		return
	for pair in [["OC_API", "_api"], ["OC_RAW", "_raw"], ["OC_SITE", "_site"]]:
		if OS.get_environment(pair[0]) != "":
			set(pair[1], OS.get_environment(pair[0]))
	_read_mark()
	if OS.get_environment("OC_REPO") != "":
		_mark["repo"] = OS.get_environment("OC_REPO")
	have = str(_mark.get("commit", ""))
	var conf = JSON.parse_string(_read(_dir.path_join("launcher.json")))
	if conf is Dictionary and conf.get("leave_out") is Array:
		_leave_out = conf["leave_out"]
	_log("started: process %d, version %s, commit %s" % [OS.get_process_id(), _version(), have.left(7)])
	if not _held.is_empty():      # (asking for a newer one would throw away what is waiting in update/)
		_end("failed", "%s from the last update could not be written: another program has it open. Close it and start the game again" % _held[0])
		return
	_run()


func _run() -> void:
	var repo := str(_mark.get("repo", REPO))
	_tell("asking", "looking for a newer version ...")
	var asked: Array = await _ask("%s/repos/%s/commits/%s" % [_api, repo, str(_mark.get("branch", "main"))], "", ["Accept: application/vnd.github.sha"], 15.0)
	newest = (asked[1] as PackedByteArray).get_string_from_utf8().strip_edges() if asked[0] == 200 else ""
	if asked[0] == 404 and str(_mark.get("branch", "main")) == "approved":      # (only the approved branch: any other missing branch is a fault, Codex 2026-12-20)
		# Item 721 (walaby, 2026-12-20: "Pinned by default"): a copy follows the "approved" branch, which
		# walaby moves to a build he has approved. GitHub answers 404 until the first is: nothing newer
		# has been approved, which is not the same as GitHub being out of reach.
		_end("newest", "no newer version has been approved: this is the newest")
		return
	if not _sha(newest):
		newest = ""
		_end("offline", "GitHub could not be reached: this may not be the newest version")
		return
	if newest == _owed:      # (it is all here already: fetching it again would not make Godot read it)
		_end("failed", "%s: close the game and start it again to finish" % _not_ready())
		return
	# What is on disk is what a newer one is measured from: a commit put in place and not yet got ready
	# (_owed) is on disk though install.json still names the one before it.
	var base := _owed if _sha(_owed) else have
	if newest == base:
		_end("newest", "this is the newest version")
		return
	# The newer one's number first, so the box says "0.397 to 0.405" from its first frame (item 219).
	var project: Array = await _ask("%s/%s/%s/project.godot" % [_raw, repo, newest], "", [], 15.0)
	var found: RegExMatch = RegEx.create_from_string("(?m)^config/version=\"([^\"]*)\"").search((project[1] as PackedByteArray).get_string_from_utf8()) if project[0] == 200 else null
	_newest_version = found.get_string(1) if found != null else ""
	_log("fetching version %s (commit %s) over %s (commit %s)" % [_newest_version if _newest_version != "" else "?", newest.left(7), _version(), have.left(7)])
	_show_panel()
	_tell("fetching", "Looking at what changed ...")
	DirAccess.make_dir_recursive_absolute(_stage(""))
	var changed: Array = []      # paths to put in place
	var gone: Array = []         # paths to take away
	var whole := true
	if _sha(base):
		_log("comparing from commit %s" % base.left(7))
		var cmp: Array = await _ask("%s/repos/%s/compare/%s...%s" % [_api, repo, base, newest], "", ["Accept: application/vnd.github+json"], 30.0)
		var told = JSON.parse_string((cmp[1] as PackedByteArray).get_string_from_utf8()) if cmp[0] == 200 else null
		if told is Dictionary and str(told.get("status", "")) == "ahead" and told.get("files") is Array and told["files"].size() < PAGE:
			whole = false
			for f in told["files"]:
				var path := str(f.get("filename", ""))
				if str(f.get("status", "")) == "removed":
					gone.append(path)
				else:
					changed.append(path)
					if f.has("previous_filename"):
						gone.append(str(f["previous_filename"]))
	var ok := true
	if whole:
		ok = await _fetch_whole(repo, changed)
	else:
		changed = changed.filter(_ours)
		gone = gone.filter(_ours)
		to_fetch = changed.size()
		if changed.is_empty() and gone.is_empty():      # (the newer commit changed nothing a player's copy carries: the log, say)
			if _owed != "":      # (what is on disk is still not got ready: owe the newer number, mark nothing)
				_write(_dir.path_join(PREPARE), JSON.stringify({"commit": newest}) + "\n")
				_hide_panel()
				_end("failed", "%s: close the game and start it again to finish" % _not_ready())
				return
			_mark_as(newest)
			_log("nothing to fetch: the newer commit %s changes no file of this copy" % newest.left(7))
			have = newest
			_hide_panel()
			_end("newest", "this is the newest version")
			return
		for path: String in changed:
			_tell("fetching", "Saving file %d of %d from github.com" % [fetched + 1, to_fetch])
			_doing = path
			DirAccess.make_dir_recursive_absolute(_stage(path).get_base_dir())
			var got: Array = await _ask("%s/%s/%s/%s" % [_raw, repo, newest, path.uri_encode().replace("%2F", "/")], _stage(path), [], 0.0)
			if got[0] != 200:
				if not _cancelled:
					_log("could not fetch %s (answer %d)" % [path, got[0]])
				ok = false
				break
			fetched += 1
			if fetched == to_fetch / 2 + 1 and OS.get_environment("OC_UPDATE_PICTURE") != "":      # (a test: what the box looks like half way)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(OS.get_environment("OC_UPDATE_PICTURE"))
	if not ok or _cancelled:
		_remove_tree(_stage(""))
		DirAccess.remove_absolute(_dir.path_join("update.zip"))
		_hide_panel()
		if _cancelled:
			_end("failed", "the newer version was not fetched (cancelled): this is still the one you had")
		else:
			_end("failed", "the newer version could not be fetched: this is still the one you had")
		return
	# All of it is here: put it in place. The whole list is saved first and no fetched file is thrown away
	# until the last is written, so a start after a power cut finishes the same placing (_finish_pending).
	_write(_stage(PENDING), JSON.stringify({"commit": newest, "files": changed, "gone": gone, "aside": []}, "  ") + "\n")
	for path: String in gone:
		if FileAccess.file_exists(_dir.path_join(path)):
			DirAccess.remove_absolute(_dir.path_join(path))
	var placed := 0
	var placing := Time.get_ticks_msec()
	var held: Array = []         # paths that could not be written now: kept in update/, put in place at the next start
	var aside: Array = []
	for path: String in changed:
		var why := _place(path, aside)
		if why == "":
			placed += 1
			if placed == int(OS.get_environment("OC_UPDATE_DIE_AFTER")):      # (a test: the power goes while placing)
				OS.kill(OS.get_process_id())
		else:
			held.append(path)
			_log("could not write %s now: %s; it is kept in update/ and put in place at the next start, before anything loads" % [path, why])
	# Placed: owed from here until Godot has got it ready. Only now may the list and the files go.
	_write(_dir.path_join(PREPARE), JSON.stringify({"commit": newest}) + "\n")
	if held.is_empty() and aside.is_empty():
		_remove_tree(_stage(""))
	else:
		_write(_stage(PENDING), JSON.stringify({"commit": newest, "files": held, "aside": aside}, "  ") + "\n")
		for path: String in changed:
			if not held.has(path):
				DirAccess.remove_absolute(_stage(path))
	if not held.is_empty():
		_log("held for the next start: %d of the %d new files (%s)" % [held.size(), changed.size(), ", ".join(held)])
	_log("put in place: %d files, %d taken away, %s, commit %s" % [placed, gone.size(), "from the whole zip" if whole else "one by one", newest.left(7)])
	_log("placing took %.1f s" % ((Time.get_ticks_msec() - placing) / 1000.0))
	# Godot looks at what changed (models, sounds, pictures), in a process of its own.
	_tell("preparing", "Getting the newer version ready ...")
	_doing = "Godot is looking at the files that changed"
	var before := -1
	for attempt in TRIES:
		var pid := OS.create_process(OS.get_executable_path(), ["--headless", "--path", _dir, "--import"])
		var waited := 0.0
		while pid > 0 and OS.is_process_running(pid) and waited < PREPARE_LIMIT:
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		var code := -1
		if pid > 0 and OS.is_process_running(pid):
			OS.kill(pid)
		elif pid > 0:
			code = OS.get_process_exit_code(pid)
		_missing = _waiting(_dir)
		_log("preparing, try %d: ended with %d after %.1f s, %d models without an import" % [attempt + 1, code, waited, _missing])
		if code == 0 and _missing == 0:
			_owed = ""
			break
		_owed = newest
		if before >= 0 and _missing >= before:
			break
		before = _missing
	if _owed != "":
		_doing = ""
		_hide_panel()
		_end("failed", "%s: close the game and start it again to finish" % _not_ready())
		return
	if held.is_empty():      # (with a file still held, the next start writes it, prepares and marks)
		_mark_as(newest)
		DirAccess.remove_absolute(_dir.path_join(PREPARE))
	_tell("restarting", "Starting the newer version ...")
	_doing = ""
	_log("restarting")
	OS.set_restart_on_exit(true, PackedStringArray(["--path", _dir]))
	settled.emit("restarting")
	get_tree().quit()


## Puts one fetched file in place. "" when it is written, else why not (said in update.log, with the path).
## Windows will not overwrite a file another program has open without letting others write
## (a second copy of the game, a virus scanner looking at it, a player in an editor); a file
## marked read-only is refused too. So: it tries again a moment later; clears read-only; and
## moves the old file aside, which Windows allows for a file in use by a running program even
## where it refuses to overwrite it (the old one is deleted at the next start, in `aside`).
func _place(path: String, aside: Array) -> String:
	var to := _dir.path_join(path)
	var from := _stage(path)
	DirAccess.make_dir_recursive_absolute(to.get_base_dir())
	if DirAccess.dir_exists_absolute(to):
		return "a folder of that name is in the way"
	var err := OK
	for attempt in 4:
		err = DirAccess.copy_absolute(from, to)
		if err == OK:
			return ""
		if not FileAccess.file_exists(from):
			return "the fetched file is missing from update/"
		if FileAccess.file_exists(to) and FileAccess.get_read_only_attribute(to):
			FileAccess.set_read_only_attribute(to, false)
			continue
		if attempt == 1 and FileAccess.file_exists(to):
			var old := "%s.old_%d" % [path, OS.get_process_id()]
			if DirAccess.rename_absolute(to, _dir.path_join(old)) == OK:
				if DirAccess.copy_absolute(from, to) == OK:
					if DirAccess.remove_absolute(_dir.path_join(old)) != OK:
						aside.append(old)
					return ""
				DirAccess.remove_absolute(to)
				DirAccess.rename_absolute(_dir.path_join(old), to)
		OS.delay_msec(250 * (attempt + 1))
	return "Godot's error %d (%s) on writing it: another program has it open (a second copy of the game? a virus scanner?) or it may not be written" % [err, error_string(err)]


## At a start, before the game loads anything: what the last update could not write.
## `_held` is left with what still cannot be written.
func _finish_pending() -> void:
	var told = JSON.parse_string(_read(_stage(PENDING)))
	if not told is Dictionary:
		_remove_tree(_stage(""))
		return
	var aside: Array = []
	for g in told.get("gone", []):
		if _ours(str(g)) and FileAccess.file_exists(_dir.path_join(str(g))):
			DirAccess.remove_absolute(_dir.path_join(str(g)))
	for a in told.get("aside", []):
		var old := _dir.path_join(str(a))
		if FileAccess.file_exists(old) and DirAccess.remove_absolute(old) != OK:
			aside.append(str(a))
	for p in told.get("files", []):
		var path := str(p)
		if not _ours(path) or not FileAccess.file_exists(_stage(path)):
			continue
		var why := _place(path, aside)
		if why == "":
			_log("put in place at this start: %s (held by the last update)" % path)
		else:
			_held.append(path)
			_log("still could not write %s: %s" % [path, why])
	# Owed before the list goes: Godot looks at what was written, and only then is it marked.
	if _sha(str(told.get("commit", ""))):
		_write(_dir.path_join(PREPARE), JSON.stringify({"commit": told.get("commit", "")}) + "\n")
	if _held.is_empty() and aside.is_empty():
		_remove_tree(_stage(""))
	else:
		_write(_stage(PENDING), JSON.stringify({"commit": told.get("commit", ""), "files": _held, "aside": aside}, "  ") + "\n")
		for p in told.get("files", []):
			if not _held.has(str(p)) and _ours(str(p)):
				DirAccess.remove_absolute(_stage(str(p)))


## At a start: what is in place and Godot has not been shown to have got ready. Marked only if it now is.
func _finish_preparing() -> void:
	var told = JSON.parse_string(_read(_dir.path_join(PREPARE)))
	var commit := str(told.get("commit", "")) if told is Dictionary else ""
	var before := -1
	var code := -1
	for attempt in TRIES:
		var began := Time.get_ticks_msec()
		# (waited for here and not awaited: nothing else may load until this is done; and stopped by its own
		# process id if it sticks, or the game would never reach its menu)
		var limit := float(OS.get_environment("OC_PREPARE_LIMIT")) if OS.get_environment("OC_PREPARE_LIMIT") != "" else float(PREPARE_LIMIT)
		var pid := OS.create_process(OS.get_executable_path(), ["--headless", "--path", _dir, "--import"])
		while pid > 0 and OS.is_process_running(pid) and Time.get_ticks_msec() - began < limit * 1000.0:
			OS.delay_msec(100)
		code = -1
		if pid > 0 and OS.is_process_running(pid):
			OS.kill(pid)
		elif pid > 0:
			code = OS.get_process_exit_code(pid)
		_missing = _waiting(_dir)
		_log("preparing at this start, try %d: ended with %d after %.1f s, %d models without an import" % [attempt + 1, code, (Time.get_ticks_msec() - began) / 1000.0, _missing])
		if code == 0 and _missing == 0:
			break
		if before >= 0 and _missing >= before:
			break
		before = _missing
	if code != 0 or _missing != 0:
		_owed = commit
		return
	if _held.is_empty() and _sha(commit):
		_read_mark()
		_mark_as(commit)
		DirAccess.remove_absolute(_dir.path_join(PREPARE))


## The models Godot has not got ready: it writes "<name>.glb.import" beside each it has read,
## and reads nothing in a folder with a .gdignore (the rule the launcher uses, NAM-45).
static func _waiting(dir: String) -> int:
	if FileAccess.file_exists(dir.path_join(".gdignore")):
		return 0
	var count := 0
	for file in DirAccess.get_files_at(dir):
		if file.to_lower().ends_with(".glb") and not FileAccess.file_exists(dir.path_join(file + ".import")):
			count += 1
	for sub in DirAccess.get_directories_at(dir):
		if not sub.begins_with("."):
			count += _waiting(dir.path_join(sub))
	return count


func _not_ready() -> String:
	if _missing > 0:
		return "%d model%s of the newer version %s not ready yet" % [_missing, "" if _missing == 1 else "s", "is" if _missing == 1 else "are"]
	return "the newer version is not ready yet"


func _read_mark() -> void:
	_mark_file = _dir.path_join("install.json")
	if FileAccess.file_exists(_mark_file):
		var read = JSON.parse_string(_read(_mark_file))
		_mark = read if read is Dictionary else {}
	else:
		_mark_file = _dir.path_join("../version.txt")
		_mark = {"commit": _read(_mark_file).strip_edges()}


func _mark_as(commit: String) -> void:
	if _mark_file.ends_with(".json"):
		_mark["commit"] = commit
		_write(_mark_file, JSON.stringify(_mark, "  ") + "\n")
	else:
		_write(_mark_file, commit + "\n")


## The whole game as GitHub's zip of the newest commit, unpacked into the staging folder.
## `changed` is filled with the paths. (Files the repository no longer has are left: it cannot say which those are.)
func _fetch_whole(repo: String, changed: Array) -> bool:
	_tell("fetching", "Saving the whole game from github.com (over 1 GB)")
	_doing = "open-city.zip"
	var zip_path := _dir.path_join("update.zip")
	var began := Time.get_ticks_msec()
	var got: Array = await _ask("%s/%s/archive/%s.zip" % [_site, repo, newest], zip_path, [], 0.0)
	if got[0] != 200:
		if not _cancelled:
			_log("could not fetch the zip (answer %d)" % got[0])
		return false
	_log("fetched the zip: %.0f MB in %.1f s" % [_size_mb(zip_path), (Time.get_ticks_msec() - began) / 1000.0])      # (item 723: each phase timed)
	began = Time.get_ticks_msec()
	# Item 723: Godot's ZIPReader looks for each file from the top of the zip's list again, so unpacking
	# 5,616 files of 10,710 took 296 s. The list is read once here instead (8 s for all of it); Godot's own
	# reader stays for a zip this one does not read (zip64: past 4 GB or 65,535 files).
	var raw := FileAccess.open(zip_path, FileAccess.READ)
	var dir := _zip_list(raw) if raw != null else {}
	var zip: ZIPReader = null
	var names: Array = dir.keys()
	if dir.is_empty():
		if raw != null:
			raw.close()
		zip = ZIPReader.new()
		if zip.open(zip_path) != OK:
			_log("the zip that was fetched cannot be opened")
			DirAccess.remove_absolute(zip_path)
			return false
		names = Array(zip.get_files())
		_log("unpacking with Godot's own zip reader, which is slower: the zip is past what this one reads")
	to_fetch = names.size()
	var shown := Time.get_ticks_msec()
	var ok := true
	for i in names.size():
		var inner: String = names[i]
		var path := inner.substr(inner.find("/") + 1)      # (GitHub's zip has one folder in it)
		if path == "" or inner.ends_with("/") or not _ours(path):
			continue
		var data: PackedByteArray = zip.read_file(inner) if zip != null else _zip_read(raw, dir[inner])
		if zip == null and data.size() != dir[inner][2]:
			_log("could not unpack %s from the zip" % path)
			ok = false
			break
		DirAccess.make_dir_recursive_absolute(_stage(path).get_base_dir())
		var out := FileAccess.open(_stage(path), FileAccess.WRITE)
		if out == null:
			ok = false
			break
		out.store_buffer(data)
		out.close()
		changed.append(path)
		fetched += 1
		if Time.get_ticks_msec() - shown > 50:      # (a frame now and then, so the box moves and Cancel is heard)
			shown = Time.get_ticks_msec()
			_tell("fetching", "Unpacking file %d of %d" % [i + 1, to_fetch])
			_doing = path
			await get_tree().process_frame
			if _cancelled:
				ok = false
				break
	if zip != null:
		zip.close()
	else:
		raw.close()
	if not ok:
		return false
	DirAccess.remove_absolute(zip_path)
	_log("unpacked %d files to update/ in %.1f s" % [changed.size(), (Time.get_ticks_msec() - began) / 1000.0])
	return changed.has("project.godot")


## A file's size in MB (item 723's timings), 0 when it cannot be read.
func _size_mb(path: String) -> float:
	var f := FileAccess.open(path, FileAccess.READ)
	return f.get_length() / 1048576.0 if f != null else 0.0


## A zip's list of files, read once (item 723): name -> [method, packed size, size, where its header is].
## Empty for what this does not read (zip64, or not a zip), and then Godot's own reader is used.
func _zip_list(f: FileAccess) -> Dictionary:
	var n := f.get_length()
	var tail_len := mini(n, 65557)      # (the end record: 22 bytes and a comment of up to 65,535)
	if tail_len < 22:
		return {}
	f.seek(n - tail_len)
	var tail := f.get_buffer(tail_len)
	var at := -1
	for i in range(tail_len - 22, -1, -1):
		if tail.decode_u32(i) == 0x06054b50:
			at = i
			break
	if at < 0:
		return {}
	var count := tail.decode_u16(at + 10)
	var listed := tail.decode_u32(at + 16)
	if count == 0xFFFF or listed == 0xFFFFFFFF:
		return {}
	f.seek(listed)
	var out := {}
	for k in count:
		var h := f.get_buffer(46)
		if h.size() < 46 or h.decode_u32(0) != 0x02014b50:
			return {}
		var name := f.get_buffer(h.decode_u16(28)).get_string_from_utf8()
		f.seek(f.get_position() + h.decode_u16(30) + h.decode_u16(32))
		if h.decode_u32(20) == 0xFFFFFFFF or h.decode_u32(24) == 0xFFFFFFFF or h.decode_u32(42) == 0xFFFFFFFF:
			return {}
		out[name] = [h.decode_u16(10), h.decode_u32(20), h.decode_u32(24), h.decode_u32(42)]
	return out


## One file out of the zip, by its entry in `_zip_list`. Stored or deflated; empty for anything else.
## Godot's StreamPeerGZIP reads zlib, which is a zip's raw deflate with a 2-byte header before it.
func _zip_read(f: FileAccess, entry: Array) -> PackedByteArray:
	f.seek(entry[3])
	var head := f.get_buffer(30)
	if head.size() < 30 or head.decode_u32(0) != 0x04034b50:
		return PackedByteArray()
	f.seek(entry[3] + 30 + head.decode_u16(26) + head.decode_u16(28))
	var packed := f.get_buffer(entry[1])
	if entry[0] == 0:
		return packed
	if entry[0] != 8:
		return PackedByteArray()
	var gz := StreamPeerGZIP.new()
	gz.start_decompression(true, 65536)
	var src := PackedByteArray([0x78, 0x01]) + packed
	var out := PackedByteArray()
	var pos := 0
	var idle := 0
	while out.size() < entry[2] and idle < 3:
		var moved := false
		if pos < src.size():
			var put: Array = gz.put_partial_data(src.slice(pos, mini(pos + 65536, src.size())))
			if put[0] != OK:
				return PackedByteArray()
			pos += put[1]
			moved = put[1] > 0
		var ready := gz.get_available_bytes()
		if ready > 0:
			out.append_array(gz.get_partial_data(ready)[1])
			moved = true
		idle = 0 if moved else idle + 1
	return out


## Is this a path of the game's that a player's copy carries, and one safe to write?
func _ours(path: String) -> bool:
	if path == "" or path.begins_with("/") or path.contains("..") or path.contains(":") or path.contains("\\") or path.begins_with("update/") or path == "install.json":
		return false
	for skip in _leave_out:
		var s := str(skip)
		if path == s or (s.ends_with("/") and path.begins_with(s)):
			return false
	return true


func _stage(path: String) -> String:
	return _dir.path_join("update").path_join(path)


## One request. `to_file` "": the answer's body is returned. [the answer's code (0: no answer), the body].
## Godot asks. If it cannot make the secure connection at all, Windows' own curl asks from
## then on: on a computer whose antivirus reads secure traffic, GitHub's answers arrive
## under the antivirus's own certificate, which Windows trusts and Godot will not.
func _ask(url: String, to_file: String, headers: Array, time_limit: float) -> Array:
	if not _curl:
		var got: Array = await _ask_godot(url, to_file, headers, time_limit)
		if got[2] != HTTPRequest.RESULT_TLS_HANDSHAKE_ERROR or not FileAccess.file_exists(_curl_path()):
			return got
		_curl = true
		_log("Godot could not make a secure connection (something on this computer, often an antivirus, answers in GitHub's place under its own certificate); asking through Windows' own curl from here on")
	var out := to_file if to_file != "" else _dir.path_join("update_answer.tmp")
	var args := PackedStringArray(["-sS", "-L", "-A", "OpenCity", "-o", out, "-w", "%{http_code}"])
	if time_limit > 0.0:
		args.append_array(["--max-time", str(int(time_limit))])
	for h in headers:
		args.append_array(["-H", str(h)])
	args.append(url)
	var said: Array = []
	var worker := Thread.new()
	worker.start(func(): return OS.execute(_curl_path(), args, said, true))
	while worker.is_alive():
		await get_tree().process_frame
	var ended: int = worker.wait_to_finish()
	var code := int(str(said[0]).strip_edges().right(3)) if ended == 0 and not said.is_empty() else 0
	var body := PackedByteArray()
	if to_file == "":
		body = FileAccess.get_file_as_bytes(out) if FileAccess.file_exists(out) else PackedByteArray()
		DirAccess.remove_absolute(out)
	elif code != 200:
		DirAccess.remove_absolute(out)
	if code == 0:
		_log("no answer from %s through curl (%s)" % [url.get_slice("?", 0), str(said[0]).strip_edges().left(120) if not said.is_empty() else "it did not start"])
	return [code, body, 0]


static func _curl_path() -> String:
	return OS.get_environment("SystemRoot").path_join("System32/curl.exe")


## The request as Godot makes it. [the code, the body, Godot's own result (0: it went through)].
func _ask_godot(url: String, to_file: String, headers: Array, time_limit: float) -> Array:
	var http := HTTPRequest.new()
	http.use_threads = true
	http.timeout = time_limit
	if to_file != "":
		http.download_file = to_file
	add_child(http)
	var sent := http.request(url, PackedStringArray(["User-Agent: OpenCity"] + headers))
	if sent != OK:
		http.queue_free()
		return [0, PackedByteArray(), -1]
	var answer: Array = []
	http.request_completed.connect(func(result, code, _headers, body): answer.assign([result, code, [], body]))
	while answer.is_empty():
		await get_tree().process_frame
		if _cancelled:
			http.cancel_request()
			http.queue_free()
			return [0, PackedByteArray(), -1]
	http.queue_free()
	if answer[0] != HTTPRequest.RESULT_SUCCESS:
		_log("no answer from %s (Godot's result %d)" % [url.get_slice("?", 0), answer[0]])
		return [0, PackedByteArray(), int(answer[0])]
	return [int(answer[1]), answer[3], 0]


func _tell(now: String, line: String) -> void:
	state = now
	said = line
	_caption()


## Under the title, beside the version: how the looking went. (The title screen is made again when a game is left.)
func _caption() -> void:
	var scene := get_tree().current_scene
	var label = scene.get("edition_label") if scene != null else null
	if label is Label and is_instance_valid(label) and state in ["asking", "newest", "offline", "failed"]:
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART      # (a long line wraps inside the title's window, never widens it past the screen: item 219)
		label.text = "v%s: %s" % [_version(), said]


func _process(_delta: float) -> void:
	if _panel != null:
		_fit_panel()
		_panel.queue_redraw()
	if state != "off" and Engine.get_process_frames() % 30 == 0:
		_caption()


static func _version() -> String:
	return str(ProjectSettings.get_setting("application/config/version", "?"))


func _end(how: String, line: String) -> void:
	_tell(how, line)
	_log("%s (have %s, newest %s): %s" % [how, have.left(7), newest.left(7) if newest != "" else "unknown", line])      # (what the player was told, too)
	settled.emit(how)
	if OS.get_environment("OC_UPDATE_QUIT") != "":       # (a test: say how it went and stop)
		_log("stopping, as the test asked")
		get_tree().quit()


# --- the window it shows while it fetches: a download box as desktops had them in the late nineties ---

# Its colours are the menus' (mods/base/ui/desktop.json, through core/menu_theme.gd: one look
# for the box and the title screen, and a mod's skin reaches both). The values here are only
# what is drawn if that file cannot be read: this box is how fixes reach a player.
const MenuTheme := preload("res://core/menu_theme.gd")
var GREY := MenuTheme.colour("face", Color8(192, 192, 192))
var LIGHT := MenuTheme.colour("light", Color8(255, 255, 255))
var SHADE := MenuTheme.colour("shade", Color8(128, 128, 128))
var DARK := MenuTheme.colour("dark", Color8(10, 10, 10))
var NAVY := MenuTheme.colour("title_from", Color8(0, 0, 128))
var FOLDER := MenuTheme.colour("updater_folder", Color8(200, 160, 40))
var FOLDER_LIGHT := MenuTheme.colour("updater_folder_light", Color8(250, 215, 90))
const BOX := Vector2(430, 214)
const BOX_MARGIN := 12.0      # from the screen's edges
const LINE_LEAST := 9         # a line shrinks to this font size before it is trimmed


func _show_panel() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 50
	add_child(layer)
	var back := ColorRect.new()                             # (over the title's buttons: nobody starts a game that is about to restart)
	back.color = MenuTheme.colour("updater_back", Color(0.0, 0.25, 0.25, 0.9))
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(back)
	_panel = Control.new()
	_panel.set_anchors_preset(Control.PRESET_CENTER)
	_panel.custom_minimum_size = BOX
	_panel.size = BOX
	_panel.position = -BOX * 0.5
	_panel.draw.connect(_draw_box)
	_panel.gui_input.connect(_box_input)
	back.add_child(_panel)
	_fit_panel()


## The box, centred and shrunk to the screen when the screen is smaller than it (a small window,
## the largest text size): every line of it is always on the screen (item 219).
func _fit_panel() -> void:
	var screen: Vector2 = (_panel.get_parent() as Control).size
	if screen.x <= 0.0 or screen.y <= 0.0:
		screen = _panel.get_viewport_rect().size
	var s := box_scale(screen)
	_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_panel.scale = Vector2(s, s)
	_panel.position = ((screen - BOX * s) * 0.5).floor()


static func box_scale(screen: Vector2) -> float:
	var room := screen - Vector2(BOX_MARGIN, BOX_MARGIN) * 2.0
	return clampf(minf(room.x / BOX.x, room.y / BOX.y), 0.25, 1.0)


func _hide_panel() -> void:
	if _panel != null:
		_panel.get_parent().get_parent().queue_free()
		_panel = null


## A raised (or pressed-in) edge round `r`, the way those windows had them.
func _bevel(r: Rect2, sunk: bool = false) -> void:
	var a := SHADE if sunk else LIGHT
	var b := LIGHT if sunk else DARK
	_panel.draw_rect(r, GREY)
	_panel.draw_line(r.position, r.position + Vector2(r.size.x, 0), a, 1.0)
	_panel.draw_line(r.position, r.position + Vector2(0, r.size.y), a, 1.0)
	_panel.draw_line(r.position + Vector2(0, r.size.y), r.end, b, 1.0)
	_panel.draw_line(r.position + Vector2(r.size.x, 0), r.end, b, 1.0)
	if not sunk:
		_panel.draw_line(r.position + Vector2(1, r.size.y - 1), r.end - Vector2(1, 1), SHADE, 1.0)
		_panel.draw_line(r.position + Vector2(r.size.x - 1, 1), r.end - Vector2(1, 1), SHADE, 1.0)


func _words(at: Vector2, text: String, colour: Variant = null, size: int = 13, room: float = -1.0, from_left: bool = false) -> void:
	colour = DARK if colour == null else colour
	var fitted := fit_line(text, BOX.x - at.x - 12.0 if room < 0.0 else room, size, from_left)
	_panel.draw_string(ThemeDB.fallback_font, at, fitted[0], HORIZONTAL_ALIGNMENT_LEFT, -1, fitted[1], colour)


## [text, font size] that fit `room` pixels: the size shrinks first (to LINE_LEAST), then the text is
## trimmed with "..." (from the left for a path, whose end is what tells files apart). Item 219.
static func fit_line(text: String, room: float, size: int = 13, from_left: bool = false) -> Array:
	var font := ThemeDB.fallback_font
	var wide := func(t: String, sz: int) -> float: return font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
	while size > LINE_LEAST and wide.call(text, size) > room:
		size -= 1
	if text == "" or wide.call(text, size) <= room or OS.get_cmdline_user_args().has("--box-break"):
		return [text, size]
	var cut := text
	while cut.length() > 1 and wide.call(("..." + cut) if from_left else (cut + "..."), size) > room:
		cut = cut.substr(1) if from_left else cut.left(cut.length() - 1)
	return [("..." + cut) if from_left else (cut + "..."), size]


## The box's title: which version this is and which it is fetching.
func box_title() -> String:
	if _newest_version != "":
		return "Open City: version %s to %s" % [_version(), _newest_version]
	return "Open City: a newer version than %s" % _version()


func _folder(at: Vector2) -> void:
	_panel.draw_rect(Rect2(at + Vector2(0, 4), Vector2(30, 20)), FOLDER)
	_panel.draw_rect(Rect2(at, Vector2(13, 5)), FOLDER)
	_panel.draw_rect(Rect2(at + Vector2(0, 8), Vector2(30, 16)), FOLDER_LIGHT)
	_panel.draw_rect(Rect2(at + Vector2(0, 4), Vector2(30, 20)), DARK, false, 1.0)


func _cancel_rect() -> Rect2:
	return Rect2(BOX.x - 96, BOX.y - 38, 80, 24)


func _draw_box() -> void:
	_bevel(Rect2(Vector2.ZERO, BOX))
	_panel.draw_rect(Rect2(3, 3, BOX.x - 6, 20), NAVY)
	_words(Vector2(8, 18), box_title(), LIGHT, 13, BOX.x - 8.0 - 28.0)      # (short of the close button)
	_bevel(Rect2(BOX.x - 22, 5, 16, 15))
	_panel.draw_line(Vector2(BOX.x - 18, 9), Vector2(BOX.x - 11, 16), DARK, 1.5)
	_panel.draw_line(Vector2(BOX.x - 11, 9), Vector2(BOX.x - 18, 16), DARK, 1.5)
	# A sheet of paper on its way from one folder to the other, over and over.
	_folder(Vector2(24, 38))
	_folder(Vector2(BOX.x - 54, 38))
	var along := fmod(Time.get_ticks_msec() / 1400.0, 1.0)
	var sheet := Vector2(lerpf(60.0, BOX.x - 80.0, along), 44.0 - sin(along * PI) * 12.0)
	if state == "fetching":
		_panel.draw_rect(Rect2(sheet, Vector2(14, 18)), LIGHT)
		_panel.draw_rect(Rect2(sheet, Vector2(14, 18)), DARK, false, 1.0)
		for i in 3:
			_panel.draw_line(sheet + Vector2(3, 5 + i * 4), sheet + Vector2(11, 5 + i * 4), SHADE, 1.0)
	_words(Vector2(16, 88), said)
	_words(Vector2(16, 108), _doing, null, 13, -1.0, true)
	# The bar: a sunk trough filled with blocks.
	var trough := Rect2(16, 120, BOX.x - 32, 20)
	_bevel(trough, true)
	var share := clampf(float(fetched) / float(to_fetch), 0.0, 1.0) if to_fetch > 0 else 0.0
	if state == "preparing" or state == "restarting":
		share = 1.0
	var blocks := int((trough.size.x - 4) / 12.0)
	for i in int(round(share * blocks)):
		_panel.draw_rect(Rect2(trough.position + Vector2(3 + i * 12, 3), Vector2(10, 14)), NAVY)
	_words(Vector2(16, 160), "Version %s  ->  %s" % [_version(), _newest_version if _newest_version != "" else "a newer one"], null, 13, _cancel_rect().position.x - 16.0 - 8.0)
	var c := _cancel_rect()
	_bevel(c, _cancelled)
	_words(c.position + Vector2(18, 17), "Cancel", SHADE if state != "fetching" else DARK)


func _box_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and state == "fetching":
		if _cancel_rect().has_point(event.position) or Rect2(BOX.x - 22, 5, 16, 15).has_point(event.position):
			_cancelled = true        # (nothing has been put in place yet: what was fetched is thrown away)


func _log(line: String) -> void:
	print("UPDATE ", line)
	var path := _dir.path_join("update.log")
	var f := FileAccess.open(path, FileAccess.READ_WRITE) if FileAccess.file_exists(path) else FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.seek_end()
		f.store_line("%s  %s" % [Time.get_datetime_string_from_system(false, true), line])
		f.close()


static func _sha(text: String) -> bool:
	var t := text.strip_edges()
	return t.length() == 40 and t.is_valid_hex_number()


static func _read(path: String) -> String:
	return FileAccess.get_file_as_string(path) if FileAccess.file_exists(path) else ""


static func _write(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(text)
		f.close()


static func _remove_tree(dir: String) -> void:
	var d := DirAccess.open(dir)
	if d == null:
		return
	for sub in d.get_directories():
		_remove_tree(dir.path_join(sub))
	for file in d.get_files():
		d.remove(file)
	DirAccess.remove_absolute(dir)
