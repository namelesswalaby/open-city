extends Node
## Check: the Lake Line (Damhead, Option C) is a service a player can use. On base:region:
##     -- --host --lakeline --map=base:region
## With a guest in (-- --join=127.0.0.1 --lakeline --map=base:region) and --lakeline-pair on the
## host, the guest rides too and reports. Verdicts:
##   line     the line stops at the Circle, West 1, Upper Street and the Civic Campus, both ways
##   platform West 1's platform is under the player's feet beside the train, at its floor
##   board    at West 1 a player walks forward through an open door and is aboard
##   ride     the train stops at Upper Street and then the Civic Campus with the player aboard
##   alight   at the Civic Campus the player walks off and stands on the station's floor
##   back     from there, the same way aboard again, West 1 and off onto its platform
##   survive  nobody (either player, on either machine) died or came back from dying during the ride: a
##            latch, set the moment a death is seen and never cleared, so it cannot be un-failed by a respawn
## Made fault: --lakeline-break=side (the player walks from the wrong side of the train: board
## must FAIL). Ends with LAKELINE: PASS or FAIL.
## Doorways: alone, each player waits at the middle car's middle doorway. In a pair (the host with
## --lakeline-pair, or any guest) each waits at a doorway of their own: the host the first of the car's
## doors, a guest the last. --lakeline-shared-door (on the host's and the guest's command lines both) puts
## the pair in single file at the middle doorway. The host boards first. The nearer rider gets off
## first through that same door. Both walk to the return platform by the ramps at Civic.
## --lakeline-break=overlap with --lakeline-shared-door on both peers restores the original fault:
## both bodies at exactly the same point, with no queue. A death or failed ride must still fail.
## Telemetry, off unless asked: --lakeline-trace (on whichever machine should say) prints LAKETRACE lines:
## where this player stands, their health and what they are aboard at each step and verdict, and (the
## host's, core/combat.gd) every harm a player is asked to take, how much really went, its details and its
## script stack. They are never LAKELINE lines, so the verdicts and the sweep's patterns do not see them.

const LINE := "lake_line"
const WANT := ["circle", "west1", "upper_street", "civic_campus"]
const START_MS := 180000          # (the game up and a local player; a guest has to join first)
const ROUTE_MS := 60000           # (the circuit, the city and the clock)
const PEER_MS := 180000           # (the host, waiting for its guest)
const TRAIN_S := 360.0            # (a train standing at a station, doors wide)

var main: Node
var trains: Node
var me: Node3D
var failed: Array = []
var report: Dictionary = {}
var side_break := OS.get_cmdline_user_args().has("--lakeline-break=side")
var shared_door := OS.get_cmdline_user_args().has("--lakeline-shared-door")
var overlap := OS.get_cmdline_user_args().has("--lakeline-break=overlap")
var single_file := shared_door and not overlap
const QUEUE_GAP := 1.05     # metres between player centres, clear of two 0.35 m capsules
var trace := OS.get_cmdline_user_args().has("--lakeline-trace")                 # LAKETRACE lines (see the top)
var deaths: Array = []            # the survival latch: every death (and coming back) of any player seen since the ride began; never cleared
var _watching := false            # the latch is armed (just before the line check, so the whole ride is covered)
var _survived := false            # the "survive" verdict has been given (once)
var _down: Dictionary = {}        # peer id -> true while that player is dead (so one death is one entry)


func _ready() -> void:
	name = "LakeLineCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	var began := Time.get_ticks_msec()
	while (not main.in_game or main.local_player() == null) and Time.get_ticks_msec() - began < START_MS:
		await get_tree().physics_frame
	if not main.in_game or main.local_player() == null:
		await _abort("start", "no game and local player after %d s (in_game %s)" % [START_MS / 1000, main.in_game])
		return
	Net.ui_open = false
	me = main.local_player()
	var shots := OS.get_cmdline_user_args().has("--lakeline-shots")
	var why := await _route_ready(shots)
	if why != "":
		await _abort("line", why)
		return
	if shots:
		await _shots()
		return
	if multiplayer.is_server() and OS.get_cmdline_user_args().has("--lakeline-pair"):
		began = Time.get_ticks_msec()
		while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - began < PEER_MS:
			await get_tree().create_timer(0.5).timeout
		if multiplayer.get_peers().is_empty():
			await _abort("guest", "no guest joined in %d s (--lakeline-pair)" % [PEER_MS / 1000])
			return
	_watch()
	_line()
	if await _ride("west1", "out", ["upper_street", "civic_campus"], "board", "ride", "alight"):
		await _ride("civic_campus", "back", ["upper_street", "west1"], "board_back", "back", "alight_back")
	if not multiplayer.is_server():
		_survive()          # (before the guest tells the host: its report must carry a death)
		_said.rpc_id(1, failed)
		await get_tree().create_timer(1.0).timeout
	elif OS.get_cmdline_user_args().has("--lakeline-pair"):
		began = Time.get_ticks_msec()
		while report.is_empty() and Time.get_ticks_msec() - began < 420000:
			await get_tree().create_timer(0.5).timeout
		_verdict("guest", not report.is_empty() and report["failed"].is_empty(), str(report.get("failed", "no report")))
	_finish()


@rpc("any_peer", "reliable")
func _said(what: Array) -> void:
	report = {"failed": what}


func _verdict(key: String, ok: bool, say: String) -> void:
	print("LAKELINE %s: %s: %s" % [key, "ok" if ok else "FAIL", say])
	_note("verdict %s %s" % [key, "ok" if ok else "failed"])
	if not ok:
		failed.append(key)


## Opt-in (--lakeline-trace): where this machine's player is at a step of the check, and how they fare.
## The host's combat.gd says what hurt anyone (LAKETRACE damage); this says when, and where they stood.
func _note(what: String) -> void:
	if not trace or me == null or not is_instance_valid(me):
		return
	var combat = main.get("combat")
	var hp := float(combat.health_of(me.peer_id)) if combat != null else -1.0
	print("LAKETRACE %s %s: health %.1f at %s aboard '%s' on floor %s" % ["host" if multiplayer.is_server() else "guest", what, hp, str(me.global_position.snapped(Vector3.ONE * 0.01)), str(me.aboard), me.is_on_floor()])


## The doorway (its number in the middle car) this player waits at, or -1 for where platform_spot stands
## them, the car's middle: alone, with --lakeline-shared-door, or in a car with no two doorways to share out.
func _my_door(car: Dictionary) -> int:
	var doors := int(car["doors"])
	var paired := not multiplayer.is_server() or OS.get_cmdline_user_args().has("--lakeline-pair")
	if shared_door or not paired or doors < 2:
		return -1
	return 0 if multiplayer.is_server() else doors - 1


## Where doorway `i` of a car is along it (metres from its middle): as core/trains.gd stands them.
func _door_z(car: Dictionary, i: int) -> float:
	return float(car["length"]) * (i + 0.5) / int(car["doors"]) - float(car["length"]) / 2.0


## The survival latch. Armed before the ride on both machines. The host is told of a death by the game's own
## events (core/combat.gd emits player_killed {id, by, weapon} and player_respawned {id} for any player, on the
## host only); a guest never gets those, only the host's shared "health" ({peer: int, 0 when dead}), which it
## sees through Net.shared_changed. Every machine also reads combat.health each physics frame as a net under
## both, so a death is caught whichever way it comes. _mark makes one death one entry; `deaths` is never emptied.
func _watch() -> void:
	if _watching:
		return
	_watching = true
	if multiplayer.is_server():
		Hooks.on("player_killed", _on_killed)
		Hooks.on("player_respawned", _on_respawned)
	else:
		Net.shared_changed.connect(_on_shared)
	_read_health()


func _on_killed(info: Dictionary) -> void:
	_mark(int(info.get("id", -1)), true, "killed by %d, weapon '%s'" % [int(info.get("by", 0)), str(info.get("weapon", ""))])


func _on_respawned(info: Dictionary) -> void:
	_mark(int(info.get("id", -1)), false, "came back")


func _on_shared(key, value) -> void:
	if key == "health" and value is Dictionary:
		_see_health(value)


func _physics_process(_delta: float) -> void:
	if _watching:
		_read_health()


func _read_health() -> void:
	var combat = main.get("combat") if main != null else null
	if combat != null and combat.get("health") is Dictionary:
		_see_health(combat.health)


## `health`: peer id -> health (the host's own record, or what it shared: an int, 0 for the dead).
func _see_health(health: Dictionary) -> void:
	for peer in health:
		_mark(int(peer), float(health[peer]) <= 0.0, "health %s" % str(health[peer]))


func _mark(peer: int, down: bool, how: String) -> void:
	if not _watching or bool(_down.get(peer, false)) == down:
		return
	_down[peer] = down
	var line := "player %d %s (%s) on the %s" % [peer, "DIED" if down else "came back", how, "host" if multiplayer.is_server() else "guest"]
	deaths.append(line)
	print("LAKELINE death: %s" % line)
	_note("death latch: " + line)


## Give the "survive" verdict, once: FAIL if any death was seen. Called before a guest reports, after a host has
## heard its guest, in _abort and in _finish, so no ending can skip it.
func _survive() -> void:
	if _survived or not _watching:
		return
	_read_health()          # (a last look, so a death in this very frame still counts)
	_survived = true
	_verdict("survive", deaths.is_empty(), "no player died or came back" if deaths.is_empty() else "; ".join(deaths))


func _finish() -> void:
	_survive()
	if not deaths.is_empty() and not failed.has("survive"):
		failed.append("survive")          # (belt and braces: a death seen can never end in PASS)
	var who := "" if multiplayer.is_server() else " guest"
	print("LAKELINE%s: %s (%d failed)" % [who, "PASS" if failed.is_empty() else "FAIL", failed.size()])
	get_tree().quit(0 if failed.is_empty() else 1)


## The stations the circuit stops at, [out, back], in order.
func _stops() -> Array:
	var c: Dictionary = trains.circuits[LINE]
	var out: Array = []
	var back: Array = []
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] != "":
			(out if s["leg"] == "out" else back).append(s["station"])
	return [out, back]


func _line() -> void:
	var c: Dictionary = trains.circuits[LINE]
	var both := _stops()
	var out: Array = both[0]
	var back: Array = both[1]
	var rev := WANT.duplicate()
	rev.reverse()
	_verdict("line", out == WANT and back == rev, "out %s, back %s, %d trains %.0f s apart" % [out, back, int(c["n"]), float(c["headway"])])


## Wait (at most ROUTE_MS) until the circuit, the city and (for a guest) the host's clock are there; with
## `strict` (the pictures) also until the circuit stops at WANT both ways. "" when ready, else why not.
func _route_ready(strict: bool = false) -> String:
	var began := Time.get_ticks_msec()
	var why := "no circuit yet"
	while Time.get_ticks_msec() - began < ROUTE_MS:
		why = ""
		if not trains.circuits.has(LINE):
			why = "core/trains.gd made no circuit for " + LINE
		elif main.city == null:
			why = "no city"
		elif not trains.clock_known():
			why = "the guest has not had the host's clock"
		else:
			var c: Dictionary = trains.circuits[LINE]
			if int(c.get("n", 0)) < 1 or not c.has("car") or not c.has("segs"):
				why = "the circuit has no trains, car or segments"
			elif strict:
				var both := _stops()
				var rev := WANT.duplicate()
				rev.reverse()
				if both[0] != WANT or both[1] != rev:
					why = "the circuit stops at out %s, back %s, not %s" % [both[0], both[1], WANT]
		if why == "":
			return ""
		await get_tree().physics_frame
	return "%s (not ready in %d s)" % [why, ROUTE_MS / 1000]


## Report a failure to start and end with a nonzero exit; a guest tells the host first, if one is there.
func _abort(key: String, say: String) -> void:
	_verdict(key, false, say)
	_survive()
	if not multiplayer.is_server() and not multiplayer.get_peers().is_empty():
		_said.rpc_id(1, failed)
		await get_tree().create_timer(1.0).timeout
	_finish()


func _x_of(station: String) -> float:
	var c: Dictionary = trains.circuits[LINE]
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] == station:
			return float(s["x0"])
	return 0.0


func _put(at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")
	me._aboard_state.erase("v_seen")


## The train next to stand at `station` going `leg`, doors wide: its number, or -1.
func _wait_for(station: String, leg: String, most: float) -> int:
	var c: Dictionary = trains.circuits[LINE]
	var until := Time.get_ticks_msec() + int(most * 1000.0)
	while Time.get_ticks_msec() < until:
		for n in int(c["n"]):
			var a: Dictionary = trains.train_at(LINE, n)
			if str(a.get("station", "")) == station and a["leg"] == leg and float(a.get("door", 0.0)) > 0.95 and float(a["u"]) < 4.0:
				return n
		await get_tree().physics_frame
	return -1


## Walk straight along `dir` until `done` says so, for `most` seconds.
func _walk(dir: Vector3, done: Callable, most: float) -> bool:
	var until := Time.get_ticks_msec() + int(most * 1000.0)
	me.auto_move = true
	while Time.get_ticks_msec() < until and not done.call():
		me.rotation.y = atan2(-dir.x, -dir.z)
		await get_tree().physics_frame
	me.auto_move = false
	return done.call()


## The first rider must clear the doorway before the second walks through it. Use the actual
## train and leg, not a delay: the guest's clock can lag the host's. A missed handoff fails.
func _wait_clear(key: String, n: int, station: String) -> bool:
	var until := Time.get_ticks_msec() + 10000
	while Time.get_ticks_msec() < until:
		if Net.shared.get(key, -1) == n:
			return true
		var a: Dictionary = trains.train_at(LINE, n)
		if a.get("station", "") != station or float(a.get("door", 0.0)) < 0.95 or not deaths.is_empty():
			break
		await get_tree().physics_frame
	return false


@rpc("any_peer", "reliable")
func _guest_clear(key: String, n: int) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() in multiplayer.get_peers():
		Net.share(key, n)


## A car can carry both riders several metres along its aisle. The one nearer the
## middle door has to leave first. Only the host picks, using the accepted claim.
func _exit_order(body: Node3D, leg: String, n: int, station: String) -> int:
	var key := "lakeline_first_%s_%d" % [leg, n]
	if multiplayer.is_server():
		var peers := multiplayer.get_peers()
		if peers.size() != 1:
			return 0
		var guest: Node3D = main.players.get_node_or_null(str(peers[0]))
		if guest == null or guest.aboard != me.aboard or not guest._aboard_state.get("claim_ok", false) or guest.aboard_refused != 0:
			_note("no accepted guest in %s" % me.aboard)
			return 0
		var host_at := body.to_local(me.global_position)
		var guest_at := body.to_local(guest.global_position)
		var first := 1 if absf(host_at.z) <= absf(guest_at.z) else int(peers[0])
		_note("%s train %d accepted, refused %d, host local %s guest local %s, middle door first %s" % [
			station, n, guest.aboard_refused, host_at, guest_at, "host" if first == 1 else "guest"])
		Net.share(key, first)
	var until := Time.get_ticks_msec() + 5000
	while not Net.shared.has(key) and Time.get_ticks_msec() < until:
		if trains.train_at(LINE, n).get("station", "") != station or not deaths.is_empty():
			return 0
		await get_tree().physics_frame
	return int(Net.shared.get(key, 0))


## Walk, including turns on the platform. No position writes between the two rides.
func _walk_to(target: Vector3) -> bool:
	var until := Time.get_ticks_msec() + 16000
	while Time.get_ticks_msec() < until and deaths.is_empty() and str(me.aboard) == "":
		var delta := target - me.global_position
		delta.y = 0.0
		if delta.length() < 0.07:
			me.auto_move = false
			return true
		me.rotation.y = atan2(-delta.x, -delta.z)
		me.auto_move = true
		await get_tree().physics_frame
	me.auto_move = false
	_note("walk stalled toward %s" % target)
	return false


## Both platforms of the Civic stand-in slope down at the west end. The hall
## floor continues past the ramps. Look along both tracks before stepping across.
func _cross_civic(target: Vector3) -> bool:
	var station: Dictionary = {}
	for s: Dictionary in trains.lines.stations:
		if s["line"] == LINE and s["name"] == "civic_campus":
			station = s
	var stand: Dictionary = station.get("stand", {})
	if stand.is_empty() or float(stand["gap"]) < 1.0:
		return false
	var frame: Transform3D = station["xf"]
	var end_z: float = -(stand["hall"].z - stand["gap"]) * 0.5
	var across: float = stand["edge"] + stand["width"] * 0.5
	# Local +x is the north (return) platform. Let the host start down the
	# platform first so the two players do not try to occupy the same ramp.
	if multiplayer.is_server():
		if not await _walk_to(frame * Vector3(-across, 0, -6.0)):
			return false
		Net.share("lakeline_ramp", true)
	else:
		var until := Time.get_ticks_msec() + 12000
		while not Net.shared.has("lakeline_ramp") and Time.get_ticks_msec() < until:
			await get_tree().physics_frame
		if not Net.shared.has("lakeline_ramp"):
			return false
	if not await _walk_to(frame * Vector3(-across, 0, end_z)):
		return false
	var c: Dictionary = trains.circuits[LINE]
	var crossing := _x_of("civic_campus") + end_z
	var now: float = trains.now()
	for i in int(c["n"]):
		var before := float(trains.train_at(LINE, i, now)["x"]) - crossing
		var after := float(trains.train_at(LINE, i, now + 5.0)["x"]) - crossing
		if before * after <= 0.0 or minf(absf(before), absf(after)) <= float(c["h"]) + 3.0:
			_note("track occupied at the Civic ramps by train %d" % i)
			return false
	_note("at foot of Civic ramp, tracks clear")
	if not await _walk_to(frame * Vector3(across, 0, end_z)):
		return false
	var dest := frame.affine_inverse() * target
	if not await _walk_to(frame * Vector3(dest.x, 0, -5.0)):
		return false
	return await _walk_to(target)


func _ride(from: String, leg: String, stops: Array, v_board: String, v_ride: String, v_off: String) -> bool:
	var c: Dictionary = trains.circuits[LINE]
	var car: Dictionary = c["car"]
	var on_leg: Array = _stops()[0 if leg == "out" else 1]
	if not on_leg.has(from) or not on_leg.has(stops[-1]):
		_verdict(v_board, false, "the circuit has no stop at %s and %s going %s (it stops at %s): nobody walks to a platform that is not there" % [from, stops[-1], leg, on_leg])
		return false
	var stop := {"station": from, "leg": leg, "x": _x_of(from)}
	var side := 1.0 if leg == "out" else -1.0
	var mid: Transform3D = trains.car_transform(LINE, {"x": stop["x"], "leg": leg}, 1)
	var across: Vector3 = (mid.basis.x * side).normalized()          # from the track to the platform
	var spot: Transform3D = trains.platform_spot(LINE, stop, 1)
	# (the middle car's middle doorway; with the made fault, the far side of the train)
	var at := Vector3(spot.origin.x, spot.origin.y + 0.05, spot.origin.z)
	var door := _my_door(car)
	if single_file and not multiplayer.is_server():
		at += across * QUEUE_GAP    # behind the host, on the same centreline through the door
	if door >= 0:          # (a pair: a doorway of their own, along the car from the middle one)
		at += mid.basis.z.normalized() * _door_z(car, door)
	if side_break:
		at -= across * (2.0 * (at - mid.origin).dot(across))
	if single_file and leg == "back":
		if not await _cross_civic(at):
			_verdict(v_board, false, "could not walk to the return platform at Civic")
			return false
		_note("walked to Civic return platform")
	else:
		_put(at, atan2(across.x, across.z))
		_note("put at %s going %s, doorway %d of %d (%s)" % [from, leg, door, int(car["doors"]), "the middle" if door < 0 else "its own"])
	for i in 90:
		await get_tree().physics_frame
	if from == "west1" or single_file:
		var floor_at: float = mid.origin.y + float(car["floor"])
		_verdict("platform" if leg == "out" else "platform_back", me.is_on_floor() and absf(me.global_position.y - floor_at) < 0.3,
			"feet %.2f, the car's floor %.2f, on floor %s" % [me.global_position.y, floor_at, me.is_on_floor()])
	var n := await _wait_for(from, leg, TRAIN_S)
	if n < 0:
		_verdict(v_board, false, "no train stood at %s going %s in %d s" % [from, leg, int(TRAIN_S)])
		return false
	var entry_key := "lakeline_entry_" + leg
	if single_file and not multiplayer.is_server() and not await _wait_clear(entry_key, n, from):
		_verdict(v_board, false, "host did not clear the shared doorway of train %d at %s" % [n, from])
		return false
	var toward := -across if not side_break else across
	var on := await _walk(toward, func(): return str(me.aboard) != "", 5.0)
	if on:          # (in from the doorway to the aisle, as a rider would)
		var inside: Node3D = preload("res://core/aboard.gd").find(get_tree(), str(me.aboard))
		if single_file:
			var entry := inside.to_local(me.global_position)
			_note("boarding local %s, middle door width %.2f" % [entry, car["door_width"]])
			on = str(me.aboard) == "Train_%s_%d_1" % [LINE, n] and absf(entry.z) < float(car["door_width"]) * 0.5
		var aisle := await _walk(toward, func(): return absf((inside.global_transform.affine_inverse() * me.global_position).x) < 0.3, 3.0)
		if single_file:
			on = on and aisle
		if single_file and on and multiplayer.is_server():
			# Move down the aisle to give the guest room to enter through the same door.
			var along_car := inside.global_basis.z.normalized()
			on = await _walk(along_car, func(): return (inside.global_transform.affine_inverse() * me.global_position).z >= QUEUE_GAP, 3.0)
	for i in 30:
		await get_tree().physics_frame
	on = on and str(me.aboard).begins_with("Train_%s_%d_" % [LINE, n])
	if single_file and on and multiplayer.is_server():
		Net.share(entry_key, n)
	_verdict(v_board, on, "train %d at %s: aboard '%s' at %s" % [n, from, me.aboard, me.global_position])
	if not on:
		return false
	var met: Array = []
	var until := Time.get_ticks_msec() + 240000
	while Time.get_ticks_msec() < until and str(me.aboard) != "":
		var a: Dictionary = trains.train_at(LINE, n)
		var here := str(a.get("station", ""))
		if here != "" and here != from and (met.is_empty() or met[-1] != here):
			met.append(here)
		if single_file and str(me.aboard) != "Train_%s_%d_1" % [LINE, n]:
			break
		if here == stops[-1] and float(a.get("door", 0.0)) > 0.95:
			break
		await get_tree().physics_frame
	var rode := met == stops and str(me.aboard) != ""
	if single_file:
		rode = rode and str(me.aboard) == "Train_%s_%d_1" % [LINE, n] and float(trains.train_at(LINE, n).get("door", 0.0)) > 0.95
	_verdict(v_ride, rode, "stood at %s, aboard '%s'" % [met, me.aboard])
	if not rode:
		return false
	var there: Transform3D = trains.car_transform(LINE, trains.train_at(LINE, n), 1)
	var leave: Vector3 = (there.basis.x * (1.0 if trains.train_at(LINE, n)["leg"] == "out" else -1.0)).normalized()
	# (first along the car to the nearest doorway, as a rider would: the ride leaves them where it leaves them)
	var body: Node3D = preload("res://core/aboard.gd").find(get_tree(), str(me.aboard))
	var local: Vector3 = body.global_transform.affine_inverse() * me.global_position
	var exit_key := "lakeline_exit_" + leg
	var first_out := false
	var door_z := 0.0
	if single_file:
		var first := await _exit_order(body, leg, n, stops[-1])
		if first == 0:
			_verdict(v_off, false, "no shared exit order at %s" % stops[-1])
			return false
		first_out = first == multiplayer.get_unique_id()
		if not first_out and not await _wait_clear(exit_key, n, stops[-1]):
			_verdict(v_off, false, "first rider did not clear train %d at %s" % [n, stops[-1]])
			return false
		local = body.to_local(me.global_position)
		_note("approach middle door from %s, first %s" % [local, first_out])
	else:
		var near := INF
		for i in int(car["doors"]):
			var z := _door_z(car, i)
			if absf(z - local.z) < near:
				near = absf(z - local.z)
				door_z = z
	var along: Vector3 = body.global_basis.z.normalized() * signf(door_z - local.z)
	var tolerance := 0.08 if single_file else 0.25
	var lined_up := await _walk(along, func(): return absf((body.global_transform.affine_inverse() * me.global_position).z - door_z) < tolerance, 5.0)
	if single_file and not lined_up:
		_verdict(v_off, false, "could not reach the shared doorway at %s" % stops[-1])
		return false
	var clear := float(car["width"]) / 2.0 + 0.8
	if first_out:
		clear += QUEUE_GAP
	var off := false
	if single_file:
		# Stay on the doorway centreline as the train settles. A fixed world heading
		# can leave the capsule against a leaf instead of through the opening.
		var until_exit := Time.get_ticks_msec() + 5000
		_note("aligned local %s" % body.to_local(me.global_position))
		me.auto_move = true
		while Time.get_ticks_msec() < until_exit:
			if float(body.get_meta("door")) < 0.95 or not deaths.is_empty():
				break
			var offset: Vector3 = me.global_position - there.origin
			if str(me.aboard) == "" and offset.dot(leave) > clear:
				off = true
				break
			var aim := leave + there.basis.z * (door_z - offset.dot(there.basis.z))
			me.rotation.y = atan2(-aim.x, -aim.z)
			await get_tree().physics_frame
		me.auto_move = false
		_note("exit at %s, local %s, door %s" % [stops[-1], there.affine_inverse() * me.global_position, body.get_meta("door")])
	else:
		off = await _walk(leave, func(): return str(me.aboard) == "" and (me.global_position - there.origin).dot(leave) > clear, 5.0)
	if first_out and off:
		if multiplayer.is_server():
			Net.share(exit_key, n)
		else:
			_guest_clear.rpc_id(1, exit_key, n)
	for i in 120:
		await get_tree().physics_frame
	var floor_y: float = there.origin.y + float(car["floor"])
	off = off and str(me.aboard) == "" and me.is_on_floor() and absf(me.global_position.y - floor_y) < 0.4
	_verdict(v_off, off, "at %s: feet %.2f, the car's floor %.2f, on floor %s, aboard '%s', %.2f m out from the car's middle" % [stops[-1], me.global_position.y, floor_y, me.is_on_floor(), me.aboard, (me.global_position - there.origin).dot(leave)])
	return off


## Pictures (not a check): the arch from the reviewed viewpoints, and a train standing at West 1,
## by day and at night, into .test/lakeline/.
func _shots() -> void:
	const Weather := preload("res://core/weather.gd")
	var c: Dictionary = trains.circuits[LINE]
	var mid: Transform3D = trains.car_transform(LINE, {"x": _x_of("west1"), "leg": "out"}, 1)
	var views := [
		["outflow", Vector3(6432, 2.4, -5195), Vector3(6422, 44, -5339), 61.0, false],
		["banks", Vector3(6436, 10, -5050), Vector3(6434, 64, -5338), 48.0, false],
		["arch", Vector3(6365, 11, -5256), Vector3(6424, 30, -5337), 50.0, false],
		["crest", Vector3(6403, 35.7, -5453), Vector3(6420, 53, -5338), 65.0, false],
		["deck", Vector3(6368, 41.5, -5322), Vector3(6440, 38.5, -5340), 60.0, false],
		["train", mid * Vector3(8.0, 2.6, -26.0), mid * Vector3(1.0, 1.8, 0.0), 62.0, true],
	]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/lakeline"))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	# (the player stands on West 1's south platform, so the station and the trains near it are made)
	for i in 60:
		me.teleport(trains.platform_spot(LINE, {"station": "west1", "leg": "out", "x": _x_of("west1")}, 1).origin + Vector3.UP * 0.2)
		await get_tree().create_timer(0.5).timeout
		if main.city.idle() and i > 10:
			break
	# (the camera waits for a train standing at West 1: no picture of an empty platform)
	if await _wait_for("west1", "out", TRAIN_S) < 0:
		await _abort("train", "no train stood at west1 going out in %d s: no pictures taken" % [int(TRAIN_S)])
		return
	me.visible = false
	var ui = main.get("hud")
	if ui is CanvasItem or ui is CanvasLayer:
		ui.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	for hour in [14.0, 22.3]:
		Rules.set_value("base:time_of_day", hour)
		await get_tree().create_timer(3.0).timeout
		for view in views:
			if view[4]:
				if await _wait_for("west1", "out", TRAIN_S) < 0:
					await _abort("train", "no train stood at west1 going out in %d s: no train picture taken (%s)" % [int(TRAIN_S), "day" if hour < 18 else "night"])
					return
			cam.fov = view[3]
			cam.look_at_from_position(view[1], view[2])
			for i in (90 if view[4] else 240):
				await RenderingServer.frame_post_draw
			var file := "res://.test/lakeline/%s_%s.jpg" % [view[0], "day" if hour < 18 else "night"]
			get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(file), 0.9)
			print("SHOT %s draws=%d prims=%d" % [file.get_file(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
					RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	main.quit_quietly()
