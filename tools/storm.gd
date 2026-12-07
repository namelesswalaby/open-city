extends Node
## Check (weather WS9, Iteration 325; Ada's design, Iteration 287, Part 12): a storm kept and joined.
## Run by tools/storm.py, in copies one after the other:
##     save:  -- --host --storm=save --seed=105 --world-folder=_storm_P --player-secret=storm-host
##     load:  -- --host --storm=load --seed=99  --world-folder=_storm_P --player-secret=storm-host
##     hold:  -- --host --storm=hold --weather=storm
##     guest: -- --join=127.0.0.1 --storm --player-secret=storm-guest     (beside load and beside hold)
## The save copy begins a new world, turns the weather on (as a real game's default has it: a test's
## pin holds it off), moves the clock to the first storm of its seed whose spell is well begun and
## whose ground is wet, and quits: the world file is written as a real game writes it. The load copy
## is a fresh host on the same file (another --seed, which a kept world must not take), with the
## weather on from its first frame: from the first frame it is in the game, the record must be the
## storm (S1), the same wet and the same fingerprint (S2), and the light seen the storm's at once, not
## eased from a clear sky (S3). The guest, joining it mid-storm, must be in the storm from its own
## first frame in the game, with the light seen the storm's (G1, G2), and agree with the host's
## record (G3). The hold copy does the same for a storm held by the rule ("Weather: hold", --weather=)
## with a guest joining. Each host ends STORM: PASS or FAIL.
## Made fault (tools/storm.py --break=hour): the save copy with --world-drop=hour (the hour not
## written): the load copy is then at 13:00 (the storm is chosen on a day not stormy at 13:00), not
## in the storm: S1 must FAIL.

const Weather := preload("res://core/weather.gd")
const SETTLE := 3.0            # seconds after the first frame in the game that are watched

var main: Node
var ws: Node
var phase := ""
var failed := 0
var checks := 0
var guest_said: Array = []
var _in_at := -1               # msec of the first frame in the game
var _frames := 0               # frames watched since then
var _off_state := 0            # of them, frames whose record was not the storm
var _off_light := 0            # of them, frames whose seen light was not the record's (eased, not taken)
var _first := {}               # the keeper's record and seen on the first frame in the game
var _watching := false


func run(m: Node, which: String) -> void:
	main = m
	phase = which
	name = "StormCheck"                   # (the same path on every machine, for the guest's answer)
	if phase == "load":
		Rules.set_value(Weather.RULE, true)     # (from the first frame: a real game's default; the test pin holds it off)
		Rules.set_value(Weather.HOLD, 0)
	_watching = phase != "save"
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	ws = main.world_save
	if phase == "save":
		await _save()
	elif not multiplayer.is_server():
		await _guest()
	else:
		await _host()


## Every frame from the first in the game, for SETTLE seconds: is the record the storm, and is the
## light seen the record's (the keeper takes a world begun or joined at once; it eases only a change).
func _process(_delta: float) -> void:
	if not _watching or main == null or not main.in_game or main.local_player() == null:
		return
	var keeper: Node = main.weather_keeper
	if keeper == null:
		return
	var now := Time.get_ticks_msec()
	if _in_at < 0:
		_in_at = now
	if now - _in_at > SETTLE * 1000.0:
		return
	var rec: Dictionary = keeper.record
	var seen: Dictionary = keeper.seen
	if _first.is_empty():
		_first = {"state": str(rec.get("state", "-")), "light": float(seen.get("light", -1.0)), "want": float(rec.get("light", -1.0)),
			"sight": float(seen.get("sight", -1.0)), "rain": float(rec.get("rain", -1.0)), "day": int(Net.shared.get("day", -1)),
			"hour": float(Rules.get_value("base:time_of_day", -1.0)), "on": Weather.on(), "hold": Weather.held()}
	_frames += 1
	if str(rec.get("state", "")) != "storm":
		_off_state += 1
	elif absf(float(seen.get("light", -1.0)) - storm_light()) > 0.01:
		_off_light += 1


static func storm_light() -> float:
	return float(Weather.value(Weather.files(), "storm", "light"))


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": storm, ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _watched() -> String:
	return "%d frames in %.0f s, %d not the storm, %d with the light eased; first frame %s" % [_frames, SETTLE, _off_state, _off_light, _first]


# --- the save copy: a new world, moved to a storm ---

func _save() -> void:
	DirAccess.remove_absolute(ws.folder + "world.json")      # (a new world every run)
	ws.restart(main.map_id)
	main.begin_clock()
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, 0)
	var sd: Dictionary = Net.shared.get("seed", {})
	var seed := int(sd.get("seed", 0))
	var born: Array = sd.get("born", [0, 13.0])
	var t0 := int(Net.shared.get("day", 0)) * 24.0 + float(Rules.get_value("base:time_of_day", 13.0))
	var f := Weather.files()
	var ahead := -1.0
	for i in 24 * 30 * 4:                    # (quarter hours, thirty days at most)
		var t := t0 + i * 0.25
		var r := Weather.record(f, seed, born, int(floor(t / 24.0)), fposmod(t, 24.0))
		var at13 := Weather.record(f, seed, born, int(floor(t / 24.0)), 13.0)     # (not a storm at 13:00 that day, where a world that lost its hour would begin: the made fault shows)
		if r["state"] == "storm" and float(r["blend"]) >= 1.0 and float(r["wet"]) > 0.3 and at13["state"] != "storm":
			ahead = i * 0.25
			break
	if ahead < 0.0:
		print("STORM saved: FAIL (no storm in thirty days of seed %d)" % seed)
		get_tree().quit()
		return
	main.clock_on(ahead)
	await _wait(1.5)                         # (the keeper works the record four times a second)
	var rec: Dictionary = Weather.now()
	var keeper: Node = main.weather_keeper
	var e := {"day": int(Net.shared.get("day", -1)), "hour": float(Rules.get_value("base:time_of_day", 13.0)), "seed": seed,
		"state": str(rec["state"]), "wet": float(rec["wet"]), "rain": float(rec["rain"]), "sync": Weather.sync_text()}
	var fa := FileAccess.open(ws.folder + "expect.json", FileAccess.WRITE)
	fa.store_string(JSON.stringify(e, "  "))
	fa.close()
	var ok: bool = e["state"] == "storm" and keeper != null and str(keeper.record.get("state", "")) == "storm"
	print("STORM saved: %s (seed %d, moved on %.2f h to day %d, %.2f h: %s, wet %.3f; the keeper's record %s)" % [
		"PASS" if ok else "FAIL", seed, ahead, e["day"], e["hour"], e["state"], e["wet"], keeper.record.get("state") if keeper else "none"])
	get_tree().quit()                        # (world_save writes the file as it leaves the tree)


# --- the host: a world loaded in a storm, or a storm held; then a guest joins ---

func _host() -> void:
	var e := {}
	if phase == "load":
		var raw = JSON.parse_string(FileAccess.get_file_as_string(ws.folder + "expect.json"))
		e = raw if raw is Dictionary else {}
		_check(not e.is_empty(), "S0 the save copy's expect.json read")
	await _wait(SETTLE + 0.5)
	var rec: Dictionary = Weather.now()
	if phase == "load" and not e.is_empty():
		_check(str(rec["state"]) == "storm" and _off_state == 0 and int(Net.shared.get("day", -1)) == int(e["day"])
			and absf(float(Rules.get_value("base:time_of_day", -1.0)) - float(e["hour"])) < 0.01,
			"S1 the world loaded in its storm: %s now (day %d, %.2f h; kept day %d, %.2f h), from its first frame in the game: %s" % [
			rec["state"], int(Net.shared.get("day", -1)), float(Rules.get_value("base:time_of_day", -1.0)), int(e["day"]), float(e["hour"]), _watched()])
		_check(absf(float(rec["wet"]) - float(e["wet"])) < 0.002 and Weather.sync_text() == str(e["sync"]),
			"S2 the same wet and fingerprint: '%s', kept '%s'" % [Weather.sync_text(), e["sync"]])
		_check(_off_light == 0 and _frames > 0, "S3 the light seen the storm's (%.2f) from the first frame: %d of %d frames eased" % [storm_light(), _off_light, _frames])
	else:
		_check(str(rec["state"]) == "storm" and _off_state == 0 and _off_light == 0 and _frames > 0,
			"H1 the storm held by the rule from the first frame: %s (hold '%s'); %s" % [rec["state"], Weather.held(), _watched()])
	Net.share("storm", {"state": str(rec["state"]), "wet": float(rec["wet"]), "sync": Weather.sync_text()})
	var started := Time.get_ticks_msec()
	while guest_said.is_empty() and Time.get_ticks_msec() - started < 180000:
		await _wait(0.25)
	_check(not guest_said.is_empty() and int(guest_said[1]) == 0, "the guest's verdicts: %s" % [guest_said if not guest_said.is_empty() else "none came"])
	var want := 5 if phase == "load" else 2
	if checks != want:
		failed += 1
		print("CHECK FAIL: storm, %d verdicts, %d expected (a step did not run)" % [checks, want])
	if phase == "load":
		ws.keep = false                      # (nothing written back; the folder taken away)
		for fn in ["world.json", "world.json.new", "expect.json"]:
			DirAccess.remove_absolute(ws.folder + fn)
		DirAccess.remove_absolute(ws.folder)
	print("STORM %s: %s" % [phase, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	Net.share("storm_done", true)
	await _wait(1.0)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _said(n: int, bad: int) -> void:
	if multiplayer.is_server():
		guest_said = [n, bad]


# --- the guest: joined mid-storm ---

func _guest() -> void:
	await _wait(SETTLE + 0.5)
	var started := Time.get_ticks_msec()
	while not Net.shared.has("storm") and Time.get_ticks_msec() - started < 120000:
		await _wait(0.25)
	var h: Dictionary = Net.shared.get("storm", {})
	_check(_off_state == 0 and _frames > 0, "G1 guest: in the storm from its first frame in the game: %s" % _watched())
	_check(_off_light == 0 and _frames > 0, "G2 guest: the light seen the storm's (%.2f) at once: %d of %d frames eased" % [storm_light(), _off_light, _frames])
	var rec: Dictionary = Weather.now()
	_check(not h.is_empty() and str(rec["state"]) == str(h["state"]) and Weather.sync_text() == str(h["sync"]),
		"G3 guest: the same record as the host: '%s', the host's '%s'" % [Weather.sync_text(), h.get("sync", "none")])
	print("STORM guest: %s (%d checks, %d failed)" % ["PASS" if failed == 0 else "FAIL", checks, failed])
	_said.rpc_id(1, checks, failed)
	started = Time.get_ticks_msec()
	while not Net.shared.has("storm_done") and Time.get_ticks_msec() - started < 20000:
		await _wait(0.25)
	multiplayer.multiplayer_peer.close()
	get_tree().quit()
