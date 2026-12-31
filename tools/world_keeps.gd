extends Node
## Check (pool P32): a world saved and read back keeps everything a day of play adds. Run by
## tools/world_keeps.py, in two copies one after the other, then a guest:
##     save:  -- --host --worldkeeps=save --world-folder=_keeps_P --map=base:region --seed=7 --player-secret=keeps-host
##     load:  -- --host --worldkeeps=load --world-folder=_keeps_P --map=base:region --seed=99 --player-secret=keeps-host
##     guest: -- --join=127.0.0.1 --worldkeeps --map=base:region --player-secret=keeps-guest
## The save copy begins a new world in user://worlds/_keeps_P/, then plays a day into it through the
## game's own calls: the clock on 30 hours (a midnight passed: day 1, 19:00), the cottage by the spawn
## taken at its door and its door left open, its chest furnished and a car kept in its drive, a shop's
## lock broken (its bell rung), a train made late and another held at a door, and the trains' clock run on. It
## writes what it did to expect.json and quits: the world file is written as a real game writes it, on
## quitting. The load copy is a fresh host on the same folder (and another --seed, which a kept world
## must not take): it compares each part (K1 to K9), shares what it expects, and the guest compares
## what it was sent (G1 to G6). The host ends WORLDKEEPS: PASS or FAIL and takes the folder away.
## Made faults (tools/world_keeps.py --break, on the save copy): --world-drop=hour|trains|locks|meets.

const DoorMark := preload("res://core/homes/door.gd")
const HoursKeeper := preload("res://core/hours_keeper.gd")
const HomeChest := preload("res://core/home_chest.gd")
const PID_COTTAGE := "cottage_spawn"
const PID_BOAT := "wend_houseboat"       # --keeps-boat: the home that moves, and a boat kept in its mooring (item 689)
const CHEST := [{"id": "base:barrel", "n": 3}, {"id": "base:chair", "n": 1}]
const BERTHS_COTTAGE := {"drive": {"id": "base:sedan", "color": "#2a6fdb"}}
const BERTHS_BOAT := {"mooring": {"id": "base:motorboat", "color": "#2a6fdb"}}
const TRADE := "shop"                     # a trade shut at 19:00 (mods/base/hours/shops.json: 8 to 18)

var boat := "--keeps-boat" in OS.get_cmdline_user_args()
var PID: String = PID_BOAT if boat else PID_COTTAGE
var BERTHS: Dictionary = BERTHS_BOAT if boat else BERTHS_COTTAGE
var BERTH_NAME: String = "mooring" if boat else "drive"
var main: Node
var ws: Node
var phase := ""
var failed := 0
var checks := 0
var guest_said := []


func run(m: Node, which: String) -> void:
	main = m
	phase = which
	name = "WorldKeeps"                   # (the same path on both machines, for the guest's answer)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	ws = main.world_save
	if not multiplayer.is_server():
		await _guest()
	elif phase == "save":
		await _save()
	elif phase == "measure":
		await _measure()
	else:
		await _load()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": world keeps, ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## The same, as JSON means it (Godot reads every JSON number as a float).
static func _same(x, y) -> bool:
	return JSON.stringify(JSON.parse_string(JSON.stringify(x))) == JSON.stringify(JSON.parse_string(JSON.stringify(y)))


## Where a building that keeps TRADE stands on this map (INF if none): read from the city's cells as
## the keeper reads them.
func _a_shop(hk: Node) -> Vector3:
	var cs: float = main.city.cell_size
	var ks: Array = main.city.cells.keys()
	ks.sort()
	for k: Vector2i in ks:
		var cell = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if not hk.places.has(block_id):
			continue
		for b in cell["block"].get("buildings", []):
			if hk.trade_of(block_id, b) == TRADE:
				var p: Array = b.get("pos", [0, 0, 0])
				return Vector3(k.x * cs + float(p[0]), 0.0, k.y * cs + float(p[2]))
	return Vector3(INF, INF, INF)


## Break one thing a ram breaks (a fence, a fencerow, a marker post: "breaks" in mods/base/street/) and the first sign on the map (the keys
## "cx,cz,n"): { key: kind }. The way a car breaks them (core/city.gd break_thing). The ram's is a real one standing in a square built here
## (a way's, its n below zero) if there is one, else the first fence's number in the first square, which still tests the file and not the fence.
func _break_things() -> Dictionary:
	var out := {}
	var ks: Array = main.city.cells.keys()
	ks.sort()
	for k: Vector2i in ks:
		var root = main.city.cells[k].get("root")
		if root != null and root.has_meta("street_pieces"):
			var pieces: Dictionary = root.get_meta("street_pieces")
			for key: String in pieces:
				if is_instance_valid(pieces[key][2]) and out.is_empty():
					var id := str(pieces[key][2].thing_id)
					main.city.break_thing(key, 1, id, (pieces[key][2] as Node3D).global_position)
					out[key] = id
		if not out.is_empty():
			break
	if out.is_empty():
		var k0: Vector2i = ks[0]
		main.city.break_thing("%d,%d,-1" % [k0.x, k0.y], 1, "base:fence", main.city.origin(k0))
		out["%d,%d,-1" % [k0.x, k0.y]] = "base:fence"
	var looked := 0
	for k: Vector2i in ks:
		var list: Array = main.city.street_things(k)
		var found := false
		for n in list.size():
			if str(list[n]["id"]) == "base:sign":
				var key := "%d,%d,%d" % [k.x, k.y, n]
				main.city.break_thing(key, 1, "base:sign", (list[n]["xform"] as Transform3D).translated(main.city.origin(k)).origin)
				out[key] = "base:sign"
				found = true
				break
		if found:
			break
		looked += 1
		if looked % 60 == 0:
			await get_tree().process_frame
	return out


func _first_line() -> String:
	var names: Array = main.trains.circuits.keys()
	names.sort()
	return names[0] if not names.is_empty() else ""


# --- B03 step 1 and 7: what 1,000 broken things cost the file (not a check; prints numbers) ---
##     -- --host --worldkeeps=measure --world-folder=_measure_P --map=base:region
## The file's size and the time of ten writes with 0 and with 1,000 broken things (random ones of the kinds a car or a ram can break), the bytes
## of the table that is shared on each break, and how many squares those 1,000 are on (a square with one broken is not kept in its file).

func _measure() -> void:
	var city: Node = main.city
	var pool: Array = []
	var ks: Array = city.cells.keys()
	ks.sort()
	var kinds: Array = ["base:fence", "base:sign", "base:bin", "base:hydrant", "base:post_box", "base:ticket_machine", "base:bench", "base:field_gate"]
	var looked := 0
	for k: Vector2i in ks:
		var list: Array = city.street_things(k)
		for n in list.size():
			if kinds.has(str(list[n]["id"])):
				pool.append(["%d,%d,%d" % [k.x, k.y, n], str(list[n]["id"]), k])
		looked += 1
		if looked % 60 == 0:
			await get_tree().process_frame
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var picks: Array = []
	var taken := {}
	while picks.size() < mini(1000, pool.size()):
		var i := rng.randi_range(0, pool.size() - 1)
		if not taken.has(i):
			taken[i] = true
			picks.append(pool[i])
	var on_squares := {}
	for p in picks:
		on_squares[p[2]] = true
	print("MEASURE things of those kinds on the map %d on %d squares of %d; 1,000 picked at random lie on %d squares" % [pool.size(), pool.map(func(p): return p[2]).reduce(func(a, p): a[p] = true; return a, {}).size(), ks.size(), on_squares.size()])
	for count in [0, 1000]:
		city.broken_things.clear()
		city.broken_kinds.clear()
		var table := {}
		for i in mini(count, picks.size()):
			city.broken_things[picks[i][0]] = true
			city.broken_kinds[picks[i][0]] = {"id": picks[i][1], "day": 12}
			table[picks[i][0]] = true
		var times: Array = []
		var size := 0
		for r in 10:
			var a := Time.get_ticks_usec()
			var ok: bool = ws.save()
			times.append((Time.get_ticks_usec() - a) / 1000.0)
			if ok:
				size = FileAccess.open(ws.folder + "world.json", FileAccess.READ).get_length()
			await get_tree().process_frame
		var mean := 0.0
		var most := 0.0
		for t: float in times:
			mean += t / times.size()
			most = maxf(most, t)
		print("MEASURE %d broken: world.json %d bytes, ten writes mean %.2f ms, most %.2f ms; a join sends the table, %d bytes; a break sends one entry, %d bytes (as Variants)" % [count, size, mean, most, var_to_bytes(table).size(), var_to_bytes(["broken_things", "-87,79,-1", true]).size()])
	ws.keep = false
	for f in ["world.json", "world.json.new"]:
		DirAccess.remove_absolute(ws.folder + f)
	DirAccess.remove_absolute(ws.folder)
	get_tree().quit()


# --- the save copy: a day played into a new world ---

func _save() -> void:
	DirAccess.remove_absolute(ws.folder + "world.json")      # (a new world every run: what an earlier run left is not read)
	ws.restart(main.map_id)
	main.begin_clock()
	main.trains.resume_off = 5000.0 - main.trains.local_s()   # (as a world that has run 83 minutes: a fresh copy's own clock, a minute or so, can never pass for it)
	var did := true
	await _wait(2.0)
	var homes: Node = main.homes
	var me: Node3D = main.local_player()
	var door: Node3D = homes.mark_of(PID, DoorMark) if homes.places.has(PID) else null
	if door == null:
		print("WORLDKEEPS saved: FAIL (no %s on this map)" % PID)
		get_tree().quit()
		return
	me.global_position = door.global_position + Vector3(0, 0.3, 0)
	for i in 5:
		await get_tree().physics_frame
	var took: String = homes.try_take(1, PID)
	var opened: String = homes.try_door(1, PID, false)
	var rec: Dictionary = ws.record(1)
	rec["chest"] = CHEST.duplicate(true)     # (furnished as home_chest.try_put leaves a record: its own check, tools/bed_chest.gd, puts by hand)
	rec["berths"] = BERTHS.duplicate(true)   # (as home_berth.try_keep leaves it: tools/home_berth.gd keeps one by driving in)
	ws.changed()
	did = did and took == "" and opened == ""
	print("WORLDKEEPS took the cottage: '%s', opened its door: '%s'" % [took, opened])

	main.clock_on(30.0)                      # a midnight passed: day 1, 19:00
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var trades := {}
	for t in main.hours_keeper.trades:
		trades[t] = main.hours_keeper.open_at(t, hour)

	var hk: Node = main.hours_keeper
	var lock_key := ""
	var shop_at := _a_shop(hk)
	if shop_at.x < INF:
		hk._stand([shop_at])                 # (its doors stood as for a player beside it: the keeper's own code)
	for key in hk.doors:
		if str(hk.doors[key]["trade"]) == TRADE:
			lock_key = key
			break
	if lock_key != "":
		hk.break_lock(lock_key, 1)           # the lock broken: the bell rung
	did = did and lock_key != "" and int(hk.stats["break_ins"]) == 1
	print("WORLDKEEPS broke a lock: '%s' at %s (break-ins %d)" % [lock_key, shop_at, int(hk.stats["break_ins"])])

	var things := await _break_things()      # K9: a fence rammed and a sign knocked loose, as a car does it (core/city.gd break_thing)
	did = did and things.size() == 2
	print("WORLDKEEPS broke street things: %s" % [things])

	var line := _first_line()
	did = did and line != ""
	if line != "":
		main.trains.set_late(line, 0, 12.5)
	await _wait(3.0)                         # (the trains' clock runs on; the hour stands: a test's day has no length)
	var held_n := _free_train(line) if line != "" else -1
	if held_n >= 0:
		# Held at a door as the world is written: with nobody in its doorways the host lets it go at its
		# next step, by its own word on why it is held (trains.meets). So the trains' steps are stopped
		# here, and the file written on quitting holds it held; the load copy must let it go.
		main.trains._stop(line, held_n, "door", main.trains.now(), 0.0)
		main.trains.set_physics_process(false)

	var c: Dictionary = ws.data.get("clock", {})
	var expect := {"day": int(c.get("day", -1)), "seed": int(c.get("seed", -1)), "born": c.get("born", []),
		"hour": hour, "home": PID, "door": "open", "chest": CHEST, "berths": BERTHS, "trades": trades,
		"broken": Net.shared.get(HoursKeeper.BROKEN, {}), "things": things, "line": line,
		"late": Net.shared.get("trains", {}), "t": main.trains.now(), "key": ws.keys.get(1, ""),
		"held_n": held_n, "door_held": held_n >= 0 and main.trains.meets.has("%s/%d" % [line, held_n])}
	var f := FileAccess.open(ws.folder + "expect.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(expect, "  "))
	f.close()
	print("WORLDKEEPS saved: %s (day %d, %.2f h, seed %d, trains at %.1f s, line %s)" % ["PASS" if did else "FAIL", expect["day"], hour, expect["seed"], expect["t"], line])
	get_tree().quit()                        # (world_save writes the file as it leaves the tree: a real game's quit)


# --- the load copy: a fresh host on the same file ---

func _load() -> void:
	var raw = JSON.parse_string(FileAccess.get_file_as_string(ws.folder + "expect.json"))
	var e: Dictionary = raw if raw is Dictionary else {}
	_check(not e.is_empty(), "K0 the save copy's expect.json read (%s)" % (ws.folder.get_file() if e.is_empty() else "yes"))
	if e.is_empty():
		await _end()
		return
	await _wait(3.0)                         # (the host's own join stands its berth; the keeper looks every second)
	var c: Dictionary = ws.data.get("clock", {})
	var shared_seed: Dictionary = Net.shared.get("seed", {})
	_check(int(Net.shared.get("day", -1)) == int(e["day"]) and int(e["day"]) == 1,
		"K1 the day: %d, kept %d (one midnight passed)" % [int(Net.shared.get("day", -1)), int(e["day"])])
	_check(int(shared_seed.get("seed", -1)) == int(e["seed"]) and _same(shared_seed.get("born"), e["born"]) and int(e["seed"]) == 7,
		"K2 the weather's seed: %s, kept %d, born %s (this copy's --seed=99 not taken)" % [shared_seed.get("seed"), int(e["seed"]), shared_seed.get("born")])
	var hour := float(Rules.get_value("base:time_of_day", -1.0))
	_check(absf(hour - float(e["hour"])) < 0.01, "K3 the hour: %.3f, kept %.3f (a test's clock stands at 13:00 until the file says)" % [hour, float(e["hour"])])
	var trades := {}
	for t in main.hours_keeper.trades:
		trades[t] = main.hours_keeper.open_at(t, hour)
	_check(_same(trades, e["trades"]), "K4 the shops open and shut as they were: %s, kept %s" % [trades, e["trades"]])
	var homes: Node = main.homes
	var key: String = ws.keys.get(1, "")
	_check(key != "" and key == str(e["key"]) and homes.owner_key(PID) == key and homes.state_of(PID) == 1 and not homes.locked_on_host(PID),
		"K5 the cottage is the host's again, its door open: same record %s, holder %s, state %d, locked %s" % [key == str(e["key"]), homes.owner_key(PID) == key, homes.state_of(PID), homes.locked_on_host(PID)])
	var rec: Dictionary = ws.record(1)
	var stood: Node = main.home_berth.stood.get(PID + "/" + BERTH_NAME)
	var car_ok: bool = is_instance_valid(stood) and str(stood.get("def_id")) == str(BERTHS[BERTH_NAME]["id"])
	_check(_same(HomeChest.list_of(rec), e["chest"]) and _same(rec.get("berths"), e["berths"]) and car_ok,
		"K6 the chest holds %s, the drive keeps %s, and a %s stands in it" % [HomeChest.list_of(rec), rec.get("berths"), stood.get("def_id") if is_instance_valid(stood) else "nothing"])
	if boat:
		var n := 0
		var boat_node: Node3D = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			if str(v.get("def_id")) == str(BERTHS[BERTH_NAME]["id"]):
				n += 1
				boat_node = v
		var me: Node3D = main.local_player()
		var mark: Node3D = main.home_berth.mark_named(PID, BERTH_NAME)
		if boat_node != null and "--keeps-boat-away" in OS.get_cmdline_user_args():
			boat_node.global_position += Vector3(100, 0, 0)   # (the made fault: a kept boat 100 m from its berth)
		var off := INF
		if boat_node != null and mark != null:
			var d: Vector3 = mark.global_transform.affine_inverse() * boat_node.global_position   # (in the mooring's own space, so the houseboat's place and heading drop out)
			off = Vector2(d.x, d.z).length()
		_check(homes.is_inside(PID, me.global_position) and n == 1 and off < 3.0,
			"K10 the owner wakes aboard the houseboat (%s, at %s), one kept boat stands (%d) and it is %.1f m from its mooring (under 3)" % [homes.is_inside(PID, me.global_position), me.global_position, n, off])
	_check(_same(Net.shared.get(HoursKeeper.BROKEN, {}), e["broken"]) and not (e["broken"] as Dictionary).is_empty(),
		"K7 the broken lock is still broken (the shop shut at this hour): %s, kept %s" % [Net.shared.get(HoursKeeper.BROKEN, {}), e["broken"]])
	var now: float = main.trains.now()
	_check(_late_kept(Net.shared.get("trains", {}), e) and now >= float(e["t"]) and now < float(e["t"]) + 120.0 and float(e["t"]) > 5000.0,
		"K8 the trains go on where they were: their clock %.1f s, %.1f at saving; train 0 late %s s (12.5 kept), none less late than kept" % [now, float(e["t"]), _late0(Net.shared.get("trains", {}), e)])
	var line: String = e["line"]
	var hn := int(e.get("held_n", -1))
	var waited := 0.0
	while _held(line, hn) and waited < 10.0:  # (the door's wait is 4 s from when it was held, on the trains' clock)
		await _wait(0.5)
		waited += 0.5
	var stray: Array = []
	var lates: Array = Net.shared.get("trains", {}).get(line, [])
	for n in lates.size():
		if float(lates[n][1]) >= 0.0 and not main.trains.meets.has("%s/%d" % [line, n]):
			stray.append(n)
	var kt = main.kept_read.get("trains")
	var in_file: bool = kt is Dictionary and kt.get("late") is Dictionary and hn >= 0 and (kt["late"] as Dictionary).get(line, []).size() > hn \
		and float(kt["late"][line][hn][1]) >= 0.0 and kt.get("meets") is Dictionary and str((kt["meets"] as Dictionary).get("%s/%d" % [line, hn], {}).get("why", "")) == "door"
	_check(bool(e.get("door_held", false)) and in_file and not _held(line, hn) and stray.is_empty(),
		"K9 train %d, held at a door when the world was written (held then %s, in the file held at a door %s), goes on (held now %s), and no train is held without a reason (%s)" % [hn, e.get("door_held"), in_file, _held(line, hn), stray])
	var things: Dictionary = e.get("things", {})
	var all_down := not things.is_empty() and things.keys().all(func(k): return main.city.broken_things.has(k) and Net.shared.get("broken_things", {}).has(k))
	var junk: Dictionary = main.kept_broken({"999999,999999,0": {"id": "base:sign", "day": 1}, "x,2,3": {"id": "base:sign", "day": 1}, "1,2": {"id": "base:sign", "day": 1}, "1,2,4": "yes", "1,2,5": {"id": 7, "day": 1}, "1,2,6": {"day": 1}, "1,2,-1": {"id": "base:sign", "day": 1}, "1,2,8": {"id": "base:sign", "day": "x"}})
	var ghost: Dictionary = main.kept_broken({"1,2,7": {"id": "ghostmod:thing", "day": 3}})      # (a mod no longer on: kept as it was)
	var kt2 = main.kept_read.get("broken_things")
	_check(all_down and kt2 is Dictionary and things.keys().all(func(k): return (kt2 as Dictionary).has(k) and str(kt2[k].get("id", "")) == str(things[k])) and junk.is_empty() and ghost.size() == 1,
		"K11 the street things broken are still broken: %s (everyone told %s, in the file %s); of eight entries of the wrong shape or place none is taken (%s), one of a mod that is not on is (%s)" % [things, all_down, kt2 is Dictionary, junk.keys(), ghost.keys()])
	Net.share("worldkeeps", e)
	var started := Time.get_ticks_msec()
	while guest_said.is_empty() and Time.get_ticks_msec() - started < 90000:
		await _wait(0.25)
	_check(not guest_said.is_empty() and int(guest_said[1]) == 0 and int(guest_said[0]) == 7,
		"G the guest's own comparison: %s" % ("%d checks, %d failed" % guest_said if not guest_said.is_empty() else "no word in 90 s"))
	_end()


## A train that is running with room ahead (so nothing but its door would hold it): the one with the
## most room, not 0 (made late) nor the one behind it. -1 when none has twice the room the line keeps.
func _free_train(line: String) -> int:
	var c: Dictionary = main.trains.circuits[line]
	var apart := float(main.trains.lines.list[line]["form"].get("keep_apart", 80.0)) if main.trains.lines.list.has(line) else 80.0
	var best := -1
	var room := 2.0 * apart
	for n in range(2, int(c["n"])):
		var gap: float = main.trains._gap_ahead(line, n, c)
		if not _held(line, n) and not main.trains.meets.has("%s/%d" % [line, n]) and gap > room:
			best = n
			room = gap
	return best


func _held(line: String, n: int) -> bool:
	var l: Array = Net.shared.get("trains", {}).get(line, [])
	return n >= 0 and n < l.size() and float(l[n][1]) >= 0.0


static func _late0(now_late: Dictionary, e: Dictionary) -> Variant:
	var l: Array = now_late.get(str(e["line"]), [])
	return l[0][0] if not l.is_empty() else null


## Lateness only grows (a hold adds to it): every train at least as late as the file kept, train 0 exactly as late.
static func _late_kept(now_late: Dictionary, e: Dictionary) -> bool:
	var l: Array = now_late.get(str(e["line"]), [])
	var k: Array = (e["late"] as Dictionary).get(str(e["line"]), [])
	if l.is_empty() or l.size() != k.size() or absf(float(l[0][0]) - 12.5) > 0.001:
		return false
	for n in l.size():
		if float(l[n][0]) < float(k[n][0]) - 0.001:
			return false
	return true


func _end() -> void:
	ws.keep = false                          # (nothing written back on quitting; the folder taken away)
	for f in ["world.json", "world.json.new", "expect.json"]:
		DirAccess.remove_absolute(ws.folder + f)
	DirAccess.remove_absolute(ws.folder)
	var want := 13 if boat else 12
	if checks != want:
		failed += 1
		print("CHECK FAIL: world keeps, %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("WORLDKEEPS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	Net.share("worldkeeps_done", true)
	await _wait(1.0)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _said(n: int, bad: int) -> void:
	if multiplayer.is_server():
		guest_said = [n, bad]


# --- the guest: what it was sent ---

func _guest() -> void:
	var started := Time.get_ticks_msec()
	while not Net.shared.has("worldkeeps") and Time.get_ticks_msec() - started < 240000:
		await _wait(0.25)
	var e: Dictionary = Net.shared.get("worldkeeps", {})
	if e.is_empty():
		print("WORLDKEEPS guest: FAIL (the host shared nothing)")
		get_tree().quit()
		return
	while not main.trains.clock_known() and Time.get_ticks_msec() - started < 250000:
		await _wait(0.25)
	await _wait(1.0)
	_check(int(Net.shared.get("day", -1)) == int(e["day"]) and int((Net.shared.get("seed", {}) as Dictionary).get("seed", -1)) == int(e["seed"]),
		"G1 guest: the day %s and the seed %s, kept %d and %d" % [Net.shared.get("day"), (Net.shared.get("seed", {}) as Dictionary).get("seed"), int(e["day"]), int(e["seed"])])
	var hour := float(Rules.get_value("base:time_of_day", -1.0))
	_check(absf(hour - float(e["hour"])) < 0.01, "G2 guest: the hour %.3f, kept %.3f" % [hour, float(e["hour"])])
	_check(int(Net.shared.get("homes", {}).get(PID, -9)) == 1 and int(Net.shared.get("home_doors", {}).get(PID, 1)) == 0,
		"G3 guest: the cottage is the host's (%s) and its door open (%s)" % [Net.shared.get("homes", {}).get(PID), Net.shared.get("home_doors", {}).get(PID)])
	_check(_same(Net.shared.get(HoursKeeper.BROKEN, {}), e["broken"]) and main.hours_keeper.is_broken(str((e["broken"] as Dictionary).keys()[0])),
		"G4 guest: the broken lock %s" % [Net.shared.get(HoursKeeper.BROKEN, {})])
	_check(_late_kept(Net.shared.get("trains", {}), e), "G5 guest: train 0 late %s s (12.5 kept), none less late than kept" % [_late0(Net.shared.get("trains", {}), e)])
	var now: float = main.trains.now()
	_check(now >= float(e["t"]) and now < float(e["t"]) + 120.0, "G6 guest: its trains' clock %.1f s, %.1f at saving (it asks the host's)" % [now, float(e["t"])])
	var told: Dictionary = e.get("things", {})
	_check(not told.is_empty() and told.keys().all(func(k): return main.city.broken_things.has(k)) and ws.written == 0,
		"G7 guest: the street things broken before it joined are broken here %s, and it has written no world file (written %d)" % [told.keys(), ws.written])
	print("WORLDKEEPS guest: %s (%d checks, %d failed)" % ["PASS" if failed == 0 else "FAIL", checks, failed])
	_said.rpc_id(1, checks, failed)
	started = Time.get_ticks_msec()
	while not Net.shared.has("worldkeeps_done") and Time.get_ticks_msec() - started < 20000:
		await _wait(0.25)
	multiplayer.multiplayer_peer.close()
	get_tree().quit()
