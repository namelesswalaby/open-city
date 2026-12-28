extends RefCounted
## One copy of the game at a time may write `update/`, its journals and the game's own files.
##
## Two starts of the same folder (a double double-click, a host and a guest from one copy)
## each ran the updater with nothing between them: both fetched to the same `update/` files,
## and one could put in place a file the other was still saving. This is the turn they take.
##
## The lock is the folder `update.lock` beside project.godot, made with one `mkdir`, which
## the operating system gives to one caller only. Inside it the holder signs one file,
## `owner_<process id>_<a number of its own>`. It sits outside `update/`, which the updater
## empties, and `_ours()` in core/updater.gd refuses its path, so no fetched file lands on it.
##
## A holder that was stopped half way (the player closed it, the power went) leaves its
## folder behind. The next caller asks the operating system whether that process still runs,
## and only when the answer is a plain no takes the lock over, by renaming the dead holder's
## file to its own: one rename, so of two callers that both find it dead only one succeeds.
## No answer, or a doubtful one, counts as "still running": a lock is never taken on a guess.
##
## It leans on no other script of the game, as core/updater.gd must be able to mend the rest.
##   tools/updater_lock.py -> UPDATER_LOCK: PASS

const NAME := "update.lock"
const EMPTY_GRACE_MS := 2000   # a lock folder nobody has signed for this long was left by a process stopped between making and signing it
const STEP_MS := 100

static var _held := {}          # game folder -> this process's owner file
static var _can_ask := 0        # Windows: 0 not tried, 1 tasklist answers as expected, -1 it does not


## Takes the lock for the game folder `dir`, waiting up to `wait_ms` for a holder to let go.
## "" when this process holds it (or held it already), else why not, for the log and the player.
static func take(dir: String, wait_ms: int = 0) -> String:
	if _held.has(dir):
		return ""
	var lock := dir.path_join(NAME)
	var me := OS.get_process_id()
	var mine := lock.path_join("owner_%d_%d" % [me, randi()])
	var began := Time.get_ticks_msec()
	var empty_since := -1
	var why := ""
	while true:
		var made := DirAccess.make_dir_absolute(lock)
		if made == OK:
			if _sign(lock, mine):
				_held[dir] = mine
				return ""
			why = "its owner file could not be written"
		elif not DirAccess.dir_exists_absolute(lock):
			return "the folder %s could not be made (Godot's error %d, %s)" % [NAME, made, error_string(made)]
		else:
			var owners := _owners(lock)
			if owners.is_empty():
				why = "another copy is taking it"
				if empty_since < 0:
					empty_since = Time.get_ticks_msec()
				elif Time.get_ticks_msec() - empty_since >= EMPTY_GRACE_MS:
					for stray in DirAccess.get_files_at(lock):      # (nothing of the game's: no owner signed it)
						DirAccess.remove_absolute(lock.path_join(stray))
					DirAccess.remove_absolute(lock)                 # (refused if somebody has signed it meanwhile)
					empty_since = -1
					continue
			else:
				empty_since = -1
				var pid := _pid_of(owners[0])
				why = "process %d holds it" % pid
				# Our own number on a file we did not sign: a dead process had it before us.
				if owners.size() == 1 and (pid == me or _alive(pid) == 0):
					if DirAccess.rename_absolute(lock.path_join(owners[0]), mine) == OK:
						_held[dir] = mine
						return ""
					continue
		if Time.get_ticks_msec() - began >= wait_ms:
			return why
		OS.delay_msec(STEP_MS + randi() % STEP_MS)
	return why


## Lets the lock go. Nothing happens if this process does not hold it.
static func give(dir: String) -> void:
	var mine := str(_held.get(dir, ""))
	if mine == "":
		return
	_held.erase(dir)
	DirAccess.remove_absolute(mine)
	DirAccess.remove_absolute(dir.path_join(NAME))


static func holds(dir: String) -> bool:
	return _held.has(dir)


## Signs the lock folder this process has just made, and makes sure it is the only signature.
static func _sign(lock: String, mine: String) -> bool:
	var f := FileAccess.open(mine, FileAccess.WRITE)
	if f == null:
		return false
	f.store_line(Time.get_datetime_string_from_system(false, true))
	f.close()
	var owners := _owners(lock)
	if owners.size() == 1 and owners[0] == mine.get_file():
		return true
	DirAccess.remove_absolute(mine)
	return false


static func _owners(lock: String) -> Array:
	var found: Array = []
	for name in DirAccess.get_files_at(lock):
		if name.begins_with("owner_") and name.get_slice("_", 1).is_valid_int():
			found.append(name)
	found.sort()
	return found


static func _pid_of(owner_file: String) -> int:
	return owner_file.get_slice("_", 1).to_int()


## Does the operating system still run this process? 1 yes, 0 no, -1 it would not say.
static func _alive(pid: int) -> int:
	if pid <= 0:
		return -1
	if pid == OS.get_process_id():
		return 1
	if OS.get_name() == "Windows":
		if _can_ask == 0:      # (once: does tasklist answer here, in the form read below?)
			_can_ask = 1 if _tasklist(OS.get_process_id()) == 1 else -1
		return _tasklist(pid) if _can_ask == 1 else -1
	var out: Array = []
	var code := OS.execute("/bin/sh", PackedStringArray(["-c", "LC_ALL=C kill -0 %d" % pid]), out, true)
	if code == 0:
		return 1
	var said := str(out[0]) if not out.is_empty() else ""
	if said.contains("No such process"):
		return 0
	return 1 if said.contains("not permitted") else -1


static func _tasklist(pid: int) -> int:
	var out: Array = []
	var exe := OS.get_environment("SystemRoot").path_join("System32/tasklist.exe")
	var code := OS.execute(exe, PackedStringArray(["/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"]), out)
	if code != 0 or out.is_empty():
		return -1
	return 1 if str(out[0]).contains("\"%d\"" % pid) else 0
