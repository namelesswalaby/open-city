extends SceneTree
## One process of tools/updater_lock.py's test of core/updater_lock.gd. Not run by hand.
##
## `--role=place`: takes the lock for the folder `--dir`, then does what an update does to a
## game folder, slowly and in steps that show any second process inside at the same time:
## a journal, a backup of each file, each file written in two halves, then the commit. A
## journal found on the way in is a holder that was stopped: its backups are restored first.
## This recovery is a stand-in, only there to be spoiled by a second process; the updater's
## own is not in this test.
##   --wait=MS        how long to wait for the lock
##   --hold=MS        the pause in the middle of each file
##   --die-after=N    after N files, leave the next half written and stay there (the test stops it)
##   --side=DIR       where it leaves `busy_<pid>` while inside and `holding` when it stays
##   --unlocked       no lock at all, as the published updater has it: the control
## `--role=unit`: the lock's own small cases, in one process.
## Its lines begin LOCKWORK; the last is `LOCKWORK done <pid> ...` or `LOCKWORK refused <pid>: why`.

const Lock := preload("res://core/updater_lock.gd")
const FILES := ["a.txt", "b.txt", "c.txt"]


func _init() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args():
		var t := str(s).trim_prefix("--")
		a[t.get_slice("=", 0)] = t.substr(t.find("=") + 1) if t.contains("=") else "1"
	var code := 2
	match str(a.get("role", "")):
		"place":
			code = _place(a)
		"unit":
			code = _unit(a)
		_:
			print("LOCKWORK what role?")
	quit(code)


static func new_text() -> String:
	return "v2 " + "x".repeat(4000) + "\n"


func _read(path: String) -> String:
	return FileAccess.get_file_as_string(path) if FileAccess.file_exists(path) else ""


func _write(path: String, text: String) -> bool:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text)
	f.close()
	return true


func _others(side: String, me: int) -> Array:
	var seen: Array = []
	for name in DirAccess.get_files_at(side):
		if name.begins_with("busy_") and name != "busy_%d" % me:
			seen.append(name.trim_prefix("busy_"))
	return seen


func _place(a: Dictionary) -> int:
	var dir := str(a.get("dir", ""))
	var side := str(a.get("side", ""))
	var me := OS.get_process_id()
	var hold := int(a.get("hold", "60"))
	var die := int(a.get("die-after", "-1"))
	var unlocked := a.has("unlocked")
	if not unlocked:
		var why := Lock.take(dir, int(a.get("wait", "0")))
		if why != "":
			print("LOCKWORK refused %d: %s" % [me, why])
			return 3
	var entered := Time.get_unix_time_from_system()
	var seen := _others(side, me)
	_write(side.path_join("busy_%d" % me), "")
	var up := dir.path_join("update")
	var backup := up.path_join("backup")
	var journal := up.path_join("journal.json")
	DirAccess.make_dir_recursive_absolute(backup)
	var recovered := -1      # -1: no journal was found
	var torn := false
	if FileAccess.file_exists(journal):
		var told = JSON.parse_string(_read(journal))
		recovered = 0
		if told is Dictionary and told.get("files") is Array:
			for f in told["files"]:
				if FileAccess.file_exists(backup.path_join(str(f))):
					DirAccess.copy_absolute(backup.path_join(str(f)), dir.path_join(str(f)))
					DirAccess.remove_absolute(backup.path_join(str(f)))
					recovered += 1
		else:
			torn = true
		DirAccess.remove_absolute(journal)
	_write(journal, JSON.stringify({"owner": me, "files": FILES}) + "\n")
	for f: String in FILES:
		DirAccess.copy_absolute(dir.path_join(f), backup.path_join(f))
	var text := new_text()
	for i in FILES.size():
		var out := FileAccess.open(dir.path_join(FILES[i]), FileAccess.WRITE)
		if out == null:
			torn = true
			continue
		out.store_string(text.left(text.length() / 2))
		out.flush()
		if i == die:
			out.close()
			_write(side.path_join("holding"), str(me))
			print("LOCKWORK holding %d" % me)
			while true:
				OS.delay_msec(200)
		OS.delay_msec(hold)
		out.store_string(text.substr(text.length() / 2))
		out.close()
	for f: String in FILES:
		DirAccess.remove_absolute(backup.path_join(f))
	DirAccess.remove_absolute(journal)
	DirAccess.remove_absolute(backup)
	DirAccess.remove_absolute(up)
	_write(dir.path_join("version.txt"), "2\n")
	for other in _others(side, me):
		if not seen.has(other):
			seen.append(other)
	DirAccess.remove_absolute(side.path_join("busy_%d" % me))
	var left := Time.get_unix_time_from_system()
	if not unlocked:
		Lock.give(dir)
	print("LOCKWORK done %d in=%.4f out=%.4f recovered=%d torn=%s seen=%s" % [me, entered, left, recovered, str(torn), ",".join(seen)])
	return 0


func _unit(a: Dictionary) -> int:
	var dir := str(a.get("dir", ""))
	var lock := dir.path_join(Lock.NAME)
	var me := OS.get_process_id()
	var bad: Array = []
	# Taken, held, taken again, let go.
	if Lock.take(dir) != "" or not Lock.holds(dir) or DirAccess.get_files_at(lock).size() != 1:
		bad.append("a free lock was not taken with one signature")
	if Lock.take(dir) != "":
		bad.append("the holder asking again was refused")
	Lock.give(dir)
	if DirAccess.dir_exists_absolute(lock) or Lock.holds(dir):
		bad.append("letting go left the lock folder")
	Lock.give(dir)      # (not held: nothing happens)
	# A file with this process's number that it did not sign: a dead process had the number.
	DirAccess.make_dir_absolute(lock)
	_write(lock.path_join("owner_%d_7" % me), "")
	if Lock.take(dir) != "" or DirAccess.get_files_at(lock).size() != 1:
		bad.append("an old lock under this process's own number was not taken over")
	Lock.give(dir)
	# A signature that is not a process number is nobody's: the folder counts as unsigned.
	DirAccess.make_dir_absolute(lock)
	_write(lock.path_join("owner_abc"), "")
	if Lock.take(dir, 300) == "":
		bad.append("an unsigned lock folder was taken before its time was up")
	if Lock.take(dir, Lock.EMPTY_GRACE_MS + 1500) != "":
		bad.append("an unsigned lock folder was never cleared")
	Lock.give(dir)
	if DirAccess.dir_exists_absolute(lock):
		bad.append("the cleared lock folder was left")
	# This process is running; process 0 is nobody the question can be asked of.
	if Lock._alive(me) != 1 or Lock._alive(0) != -1:
		bad.append("the running check is wrong about this process or about none")
	for line in bad:
		print("LOCKWORK unit FAIL: ", line)
	print("LOCKWORK done %d unit bad=%d" % [me, bad.size()])
	return 0 if bad.is_empty() else 4
