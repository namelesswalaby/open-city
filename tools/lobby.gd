extends Node
## Check (item 793): a Main Street's trades keep their hours, and an office lobby's board and lift answer,
## proved in a small test place of this tool's own beside the spawn (no map file names it), host and one guest:
##     host:  -- --host --lobby --port=N          (ends LOBBY: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --lobby --port=N
## The place: a row of six shops, one for each trade named below, each a plain building record with one door
## (core/hours_keeper.gd place()), and a lobby with the board (core/blocks/board.gd, directory
## base:sample_offices) and a lift on call (core/blocks/lift.gd, on_call, 3.5 m between its landings).
##   hours     at 48 moments over one day (each hour's 0.1 before and after), every trade's door shut or open
##             as this tool's own table says (the item's words: bakers from 5 to 13, shops 8 to 18, taverns 11
##             to 23, bail bonds, the copy shop and doughnuts never shut), its shutter solid when shut, on the
##             host
##   guest     the same 48 moments on the guest's own machine: every door the same as the host's
##   board     at 12:00 the board's lines are the file's title and its floors, each with every name on it, none
##             closed; at 03:00 the floors with hours say closed and the others do not; the guest's lines the
##             same as the host's at both hours
##   lift      at 03:00, the floors above shut: the host's player at the lobby's call button presses the use
##             key and the offer taken is the lift's; its lobby door opens. The guest presses for the top: the
##             car goes up and the top door opens, on the host and on the guest's machine; the host calls it
##             back to the lobby and both see it there with that door open. At each stop (the lobby, the top, back)
##             the bodies are read, not only the clock's sums: the car's real height, that landing's leaf slid
##             open with its collider off, the other leaf home with its collider on (the guest's at top and back)
## PASS needs all six verdicts and no FAIL; a FAIL quits with code 1.
## Breaks (on the host): --lobby-break=hours (the trades' spans dropped: every door always open; hours and guest
## fail), --lobby-break=fixed (the board shows its own words; board fails), --lobby-break=deaf (the lift takes no
## press; lift fails), --lobby-break=frozen (the lift's bodies never moved while its clock runs; lift fails).

const LiftScript := preload("res://core/blocks/lift.gd")
const BoardScript := preload("res://core/blocks/board.gd")
const Hours := preload("res://core/hours.gd")
const DIRECTORY := "base:sample_offices"
const VERDICTS := 6                # hours, guest, board, board guest, lift, lift guest: a PASS needs every one
## The item's words, written here and not read from the file: trade -> [from, until] ([0, 24] never shuts).
const WANT := {"baker": [5, 13], "shop": [8, 18], "tavern": [11, 23], "bail_bonds": [0, 24], "copy_shop": [0, 24], "doughnuts": [0, 24]}

var main: Node
var fails := 0
var verdicts := 0
var brk: Array = []                # the --lobby-break= faults given (each applied; several may be)
var lift: Node3D
var board: Node3D
var keys: Dictionary = {}          # trade -> its door's key
var _n := 0
var _said: Dictionary = {}         # host: step -> the guest's report


func run(m: Node) -> void:
	main = m
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--lobby-break="):
			brk.append(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _verdict(name: String, ok: bool, said: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("LOBBY %s: %s (%s)" % [name, "ok" if ok else "FAIL", said])


func _pause(s: float) -> void:
	await get_tree().create_timer(s).timeout


## Both machines: the test place, at `at` on the ground.
func _build(at: Vector3) -> void:
	var keeper: Node = main.hours_keeper
	var i := 0
	for trade: String in WANT:
		var b := {"id": "lobbytest_" + trade, "enterable": true, "size": [5, 4, 5], "pos": [0, 0, 0],
			"openings": [{"wall": "south", "center": 0.0, "width": 1.4, "height": 2.2}]}
		var got: Array = keeper.place("lobby,%d:0" % i, b, trade, Vector2(at.x + 7.0 * i, at.z))
		keys[trade] = got[0] if not got.is_empty() else ""
		i += 1
	var place := Node3D.new()
	place.name = "Place"
	add_child(place)
	place.global_position = at + Vector3(-12, 0, 0)
	board = Node3D.new()
	board.set_script(BoardScript)
	board.name = "Board"
	board.set("size", Vector2(2.4, 1.4))
	board.set("directory", DIRECTORY)
	board.position = Vector3(-4, 1.8, 3)
	place.add_child(board)
	lift = Node3D.new()
	lift.set_script(LiftScript)
	lift.name = "Lift"
	lift.set("on_call", true)
	lift.set("travel", 3.5)
	lift.set("dwell", 4.0)
	place.add_child(lift)


## What this machine sees: each trade's door shut or not, the board's lines, the car's height and doors.
func _see() -> Dictionary:
	var keeper: Node = main.hours_keeper
	var shut := {}
	for trade: String in keys:
		var d: Dictionary = keeper.doors.get(keys[trade], {})
		shut[trade] = "gone" if d.is_empty() else ("shut" if bool((d["box"] as Dictionary)["shut"]) else "open")
	var t: float = lift.now()
	var out := {"shut": shut, "board": board.get("lines"), "height": snappedf(lift.height_at(t), 0.01),
		"open0": lift.open_at(t, 0), "open1": lift.open_at(t, 1), "hour": float(Rules.get_value("base:time_of_day", 0.0))}
	# Item 793 run 2 (Codex, Crucible row 571): the bodies themselves, not the clock's sums: the car's real height,
	# each door leaf's slide and whether its collider stands.
	out["car_y"] = snappedf((lift.get("car") as Node3D).position.y, 0.01)
	for d: Dictionary in lift.get("doors"):
		var lv := int(d["level"])
		out["leaf%d" % lv] = snappedf((d["leaf"] as Node3D).position.z, 0.01)
		out["solid%d" % lv] = not (d["shape"] as CollisionShape3D).disabled
	return out


## Is the car really standing at `level` with that landing's door slid open and passable, and the other door
## shut and solid? Read from what this machine's bodies are, `s` from _see().
func _stands_at(s: Dictionary, level: int) -> bool:
	var travel: float = lift.get("travel")
	var slide: float = float(lift.get("door_width")) * 1.05
	var other := 1 - level
	return absf(float(s.get("car_y", -99.0)) - travel * level) < 0.05 \
		and absf(float(s.get("leaf%d" % level, 0.0)) - slide) < 0.05 and s.get("solid%d" % level, true) == false \
		and absf(float(s.get("leaf%d" % other, 99.0))) < 0.05 and s.get("solid%d" % other, false) == true


func _body(s: Dictionary) -> String:
	return "car %s m, leaves %s/%s, solid %s/%s" % [str(s.get("car_y", "none")), str(s.get("leaf0", "none")), str(s.get("leaf1", "none")),
		str(s.get("solid0", "none")), str(s.get("solid1", "none"))]


@rpc("any_peer", "call_remote", "reliable")
func lobby_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_said[step] = report


## Host: a step shared; the guest's report on it (or {} after 15 s).
func _step(step: String, hour: float) -> Dictionary:
	_n += 1
	_said.erase(step)
	Net.share("lobbycheck_step", {"step": step, "n": _n, "hour": hour})
	var t := 0.0
	while not _said.has(step) and t < 15.0:
		await _pause(0.05)
		t += 0.05
	return _said.get(step, {})


func _set_hour(h: float) -> void:
	Rules.set_value("base:time_of_day", fposmod(h, 24.0))
	board.call("refresh")


func _host() -> void:
	var me: Node3D = main.local_player()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 12.0)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _pause(0.5)
		waited += 0.5
	print("LOBBY: a guest %s after %.1f s" % ["joined" if not multiplayer.get_peers().is_empty() else "did not join", waited])
	var at: Vector3 = main.ground(me.global_position + Vector3(4, 1, 14))
	_build(at)
	if brk.has("hours"):
		print("LOBBY: the break: hours (the trades' spans dropped)")
		main.hours_keeper.trades = {}
	if brk.has("fixed"):
		print("LOBBY: the break: fixed (the board's own words)")
		board.set("fixed", true)
	if brk.has("deaf"):
		print("LOBBY: the break: deaf (the lift takes no press)")
		lift.set("deaf", true)
	if brk.has("frozen"):
		print("LOBBY: the break: frozen (the car and its doors never moved; the clock's sums still right)")
		lift.set("frozen", true)
	Net.share("lobbycheck_place", [at.x, at.y, at.z])
	me.teleport(at + Vector3(14, 0.2, -6))
	await _step("built", 12.0)

	# hours, over one day
	var wrong: Array = []
	var differ: Array = []
	var guest_steps := 0
	for h in 24:
		for off: float in [-0.1, 0.1]:
			var hour := fposmod(h + off, 24.0)
			_set_hour(hour)
			await _pause(0.4)
			var mine := _see()
			for trade: String in WANT:
				var want := "open" if Hours.inside(WANT[trade], hour) else "shut"
				if mine["shut"][trade] != want:
					wrong.append("%s at %.1f %s" % [trade, hour, mine["shut"][trade]])
			var theirs := await _step("h%.1f" % hour, hour)
			if not theirs.is_empty():
				guest_steps += 1
			if theirs.get("shut") != mine["shut"]:
				differ.append("%.1f: %s" % [hour, str(theirs.get("shut"))])
	_verdict("hours", wrong.is_empty() and keys.size() == WANT.size(), "%d trades over 48 moments; wrong: %s" % [keys.size(), "none" if wrong.is_empty() else ", ".join(wrong.slice(0, 8))])
	_verdict("guest", guest_steps == 48 and differ.is_empty(), "%d of 48 moments reported; different from the host: %s" % [guest_steps, "none" if differ.is_empty() else ", ".join(differ.slice(0, 4))])

	# board
	var f: Dictionary = Mods.data("lobbies").get(DIRECTORY, {})
	var floors: Array = f.get("floors", [])
	_set_hour(12.0)
	await _pause(0.3)
	var noon: Array = board.get("lines")
	var g_noon := await _step("board12", 12.0)
	_set_hour(3.0)
	await _pause(0.3)
	var night: Array = board.get("lines")
	var g_night := await _step("board3", 3.0)
	var bad: Array = []
	if floors.is_empty() or noon.size() != floors.size() + 1 or night.size() != floors.size() + 1 or str(noon[0]) != str(f.get("title", "")):
		bad.append("%d lines for %d floors" % [noon.size(), floors.size()])
	else:
		for i in floors.size():
			var fl: Dictionary = floors[i]
			for who in fl.get("who", []):
				if not str(noon[i + 1]).contains(str(who)):
					bad.append("%s not on floor %s" % [who, fl.get("floor")])
			if str(noon[i + 1]).ends_with("closed"):
				bad.append("floor %s closed at 12" % fl.get("floor"))
			if str(night[i + 1]).ends_with("closed") != fl.has("open"):
				bad.append("floor %s at 03 says %s" % [fl.get("floor"), night[i + 1]])
	_verdict("board", bad.is_empty(), "%d floors from %s; %s" % [floors.size(), DIRECTORY, "as the file says" if bad.is_empty() else ", ".join(bad.slice(0, 5))])
	_verdict("board guest", g_noon.get("board") == noon and g_night.get("board") == night, "guest at 12: %s; at 03: %s" % [str(g_noon.get("board", "none")).left(80), str(g_night.get("board", "none")).left(80)])

	# lift, at 03:00
	var travel: float = lift.get("travel")
	var bottom: Vector3 = lift.to_global(Vector3(float(lift.get("door_x")) - 0.8, 0.1, (lift.get("button") as Vector3).z))
	me.teleport(bottom)
	await _pause(0.5)
	var o: Dictionary = main.offers.press(me, "use")
	await _pause(LiftScript.LEAD + 1.5)
	var s0 := _see()
	var lobby_ok: bool = str(o.get("verb", "")) == "lift" and float(s0["open0"]) >= 1.0 and int(lift.get("answered")) == 1 and _stands_at(s0, 0)
	var g_up := await _step("press_up", 3.0)
	await _pause(float(lift.call("trip_seconds")) + 0.5)       # (item 797: a car leaving shuts its door first)
	var s1 := _see()
	var g1 := await _step("see_up", 3.0)
	var up_ok: bool = absf(float(s1["height"]) - travel) < 0.05 and float(s1["open1"]) >= 1.0 and int(lift.get("answered")) == 2 and _stands_at(s1, 1)
	var g_up_ok: bool = not g_up.is_empty() and absf(float(g1.get("height", -1.0)) - travel) < 0.05 and float(g1.get("open1", 0.0)) >= 1.0 and _stands_at(g1, 1)
	await _pause(float(lift.get("dwell")))
	lift.call("press", 0)
	await _pause(LiftScript.LEAD + float(lift.call("move_seconds")) + 1.5)     # (its door shut by now: it sets off at once)
	var s2 := _see()
	var g2 := await _step("see_down", 3.0)
	var down_ok: bool = absf(float(s2["height"])) < 0.05 and float(s2["open0"]) >= 1.0 and _stands_at(s2, 0)
	var g_down_ok: bool = absf(float(g2.get("height", -1.0))) < 0.05 and float(g2.get("open0", 0.0)) >= 1.0 and _stands_at(g2, 0)
	_verdict("lift", lobby_ok and up_ok and down_ok, "03:00, floors %s; the use key took '%s', lobby door %.1f (%s); the guest's press: top at %.2f m, door %.1f (%s); called back: %.2f m, door %.1f (%s); %d answered" % [
		"shut" if str(night[3] if night.size() > 3 else "").ends_with("closed") else "open?", str(o.get("verb", "nothing")), float(s0["open0"]), _body(s0),
		float(s1["height"]), float(s1["open1"]), _body(s1), float(s2["height"]), float(s2["open0"]), _body(s2), int(lift.get("answered"))])
	_verdict("lift guest", g_up_ok and g_down_ok, "the guest's own machine: top at %s m door %s (%s); back at %s m door %s (%s)" % [
		str(g1.get("height", "none")), str(g1.get("open1", "none")), _body(g1), str(g2.get("height", "none")), str(g2.get("open0", "none")), _body(g2)])

	Net.share("lobbycheck_step", {"step": "done", "n": _n + 1, "hour": 3.0})
	await _pause(0.5)
	# Item 793 run 2: PASS only with all six verdicts given and none failed; a FAIL leaves with a code that is not 0.
	if fails == 0 and verdicts == VERDICTS:
		print("LOBBY: PASS (%d verdicts)" % verdicts)
		main.quit_quietly()
	else:
		print("LOBBY: FAIL (%d of %d verdicts failed, %d of %d given)" % [fails, verdicts, verdicts, VERDICTS])
		main.quit_quietly(1)


func _guest() -> void:
	while not Net.shared.has("lobbycheck_place"):
		await get_tree().physics_frame
	var p: Array = Net.shared["lobbycheck_place"]
	var at := Vector3(float(p[0]), float(p[1]), float(p[2]))
	_build(at)
	main.local_player().teleport(at + Vector3(16, 0.2, -8))
	var done := 0
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		var st: Dictionary = Net.shared.get("lobbycheck_step", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var t := 0.0
		while absf(float(Rules.get_value("base:time_of_day", 0.0)) - float(st["hour"])) > 0.001 and t < 5.0:
			await _pause(0.05)
			t += 0.05
		board.call("refresh")
		if step == "press_up":
			lift.call("press", 1)
		else:
			await _pause(0.4)
		var report := _see()
		lobby_says.rpc_id(1, step, report)
	print("LOBBY guest: done")
	get_tree().quit(0)
