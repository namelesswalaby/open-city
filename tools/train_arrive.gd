extends Node
## Check: a train that comes within reach does not stop the game while it is made.
##     -- --host --trainarrive --draw-bodies --map=base:region
## A train far off is put there a piece a physics step: its cars, then its people (core/trains.gd, _bring and _seat_next).
## Before 2027-01-01 three cars and nine people were made in one step: 86 to 188 ms on the PC (the lag report of 2026-12-31).
## The host's player is set down OFF metres beside the rides' open track, place after place, until WANTED trains have come.
## Verdicts (they count pieces and shapes, so the machine's load does not matter):
##   pieces    no step makes more than one piece of trains that are NEAR_PLAYER or more from every player
##   shapes    none of those trains' people has their drawn body worked out on the spot (core/bodies.gd)
##   whole     every train that came has all its cars, and WHOLE_MS later all its people, each with a body
##   beside    a player set down beside a train that is not there yet has it whole, people and all, in that step
## With a guest: -- --host --trainarrive=guest ... and, beside it, -- --join=127.0.0.1 --trainarrive=guest ...
## The host stands BESIDE metres from the track, where trains are made whole for it; the guest, FAR_OFF metres from the track
## at the same place, makes its own trains, and must make them a piece a step all the same (TRAINARRIVE guest: PASS or FAIL).
## Told, not judged: the milliseconds of the trains' step, as a player would feel them.
## Made fault: --trainarrive-break=whole makes every train in one step, as before: pieces and shapes FAIL.
## Made fault: --trainarrive-break=gone takes one person off each train just before it is looked at: whole and beside FAIL.
## Ends with TRAINARRIVE: PASS or FAIL.

const Figure := preload("res://core/figure.gd")
const WANTED := 12
const OFF := 200.0
const BESIDE := 20.0
const FAR_OFF := 220.0
const WHOLE_MS := 4000
const MOST_MS := 300000

var break_gone := "--trainarrive-break=gone" in OS.get_cmdline_user_args()
var main: Node
var trains: Node
var failed: Array = []
var watching := false
var began := 0                 # usec as this physics step began
var read := 0                  # rows of trains.made_log read so far
var came := {}                 # "line/n" -> ms it was first shown
var judged := 0
var not_whole: Array = []
var most_far := 0              # the most pieces of far trains in one step
var most_any := 0              # the most pieces of any trains in one step
var spot := 0                  # bodies worked out on the spot for the people of far trains
var steps: Array = []          # ms of the trains' step, when it made something
var cost := {"car": [], "rider": []}


func run(m: Node) -> void:
	main = m
	trains = main.trains
	process_physics_priority = trains.process_physics_priority + 1       # (straight after the trains)
	while not main.in_game or main.local_player() == null or trains.circuits.is_empty():
		await get_tree().physics_frame
	var with_guest := "--trainarrive=guest" in OS.get_cmdline_user_args()
	if not Figure.drawn_here and not with_guest:
		_say("bodies", false, "no body is made on this machine: --draw-bodies is missing")
	trains.made_log = []
	get_tree().physics_frame.connect(func() -> void:
		began = Time.get_ticks_usec())
	if with_guest:
		if multiplayer.is_server():
			await _lead()
		else:
			await _follow()
		return
	watching = true
	var t0 := Time.get_ticks_msec()
	var spots := _open_spots()
	var i := 0
	while judged < WANTED and not spots.is_empty() and Time.get_ticks_msec() - t0 < MOST_MS:
		_stand(spots[i % spots.size()])
		i += 1
		await _wait(WHOLE_MS + 2000)
	_say("came", judged >= WANTED, "%d trains came, %d are wanted, from %d places" % [judged, WANTED, i])
	_say("pieces", most_far == 1, "the most pieces of far trains made in one step: %d" % most_far)
	_say("shapes", spot == 0, "%d bodies worked out on the spot for their people" % spot)
	_say("whole", not_whole.is_empty(), "%d trains looked at; wrong: %s" % [judged, not_whole])
	_tell("the trains' step when it made something", steps)
	steps.clear()                  # (the one beside a player is made whole at once, on purpose: told by itself)
	await _beside()
	watching = false
	_tell("the same beside a player, where a train is made whole at once", steps)
	for what: String in cost:
		_tell("one " + what, cost[what])
	print("TRAINARRIVE: %s" % ("PASS" if failed.is_empty() else "FAIL " + ", ".join(failed)))
	main.quit_quietly()


func _say(what: String, good: bool, words: String) -> void:
	print("TRAINARRIVE: %s %s: %s" % [what, "ok" if good else "WRONG", words])
	if not good:
		failed.append(what)


func _tell(what: String, all: Array) -> void:
	if all.is_empty():
		return
	all.sort()
	print("TRAINARRIVE: ms, %s: %d, middle %.1f, longest %.1f" % [what, all.size(), all[all.size() / 2], all[-1]])


func _wait(ms: int) -> void:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < ms:
		await get_tree().physics_frame


## Places beside each ride's open track, far enough apart that each has trains of its own.
func _open_spots(off: float = OFF) -> Array:
	var out: Array = []
	for ride: String in trains.circuits:
		var length := float(trains.circuits[ride]["length"])
		var x := 100.0
		while x < length - 100.0:
			if trains.lines.lie_at(ride, x) != "under":
				var p: Vector3 = trains.lines.place_at(ride, x)
				var q: Vector3 = trains.lines.place_at(ride, x + 1.0)
				var f := Vector2(q.x - p.x, q.z - p.z).normalized()
				out.append(p + Vector3(-f.y, 0.0, f.x) * off)
			x += 1100.0
	return out


func _stand(at: Vector3) -> void:
	var me: Node3D = main.local_player()
	me.global_position = Vector3(at.x, maxf(float(main.city.height(at.x, at.z)), 0.0) + 0.5, at.z)
	me.velocity = Vector3.ZERO


func _physics_process(_delta: float) -> void:
	if not watching:
		return
	var rows: Array = trains.made_log.slice(read)
	read = trains.made_log.size()
	var far := rows.filter(func(r: Array) -> bool: return float(r[4]) >= trains.NEAR_PLAYER)
	if not rows.is_empty() and began > 0:
		steps.append((Time.get_ticks_usec() - began) / 1000.0)
	for r: Array in rows:
		cost[r[2]].append(float(r[3]) / 1000.0)
	most_far = maxi(most_far, far.size())
	most_any = maxi(most_any, rows.size())
	for r: Array in far:
		spot += int(r[5])
	for key: String in trains.shown:
		if not came.has(key):
			came[key] = Time.get_ticks_msec()
	for key: String in came.keys():
		if not trains.shown.has(key):
			came.erase(key)
		elif int(came[key]) > 0 and Time.get_ticks_msec() - int(came[key]) > WHOLE_MS:
			came[key] = 0                    # (looked at once while it stays)
			judged += 1
			var why := _wrong(key)
			if why != "":
				not_whole.append("%s: %s" % [key, why])


## The host of the guest's half: beside the track, place after place, while the guest is in.
func _lead() -> void:
	var t0 := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - t0 < 200000:
		await _wait(200)
	var with_guest := not multiplayer.get_peers().is_empty()
	var spots := _open_spots(BESIDE)
	var i := 0
	while not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - t0 < MOST_MS:
		_stand(spots[i % spots.size()])
		i += 1
		await _wait(6000)
	print("TRAINARRIVE: %s" % ("PASS" if with_guest and i > 2 and multiplayer.get_peers().is_empty() else "FAIL (the guest was not in, or never done)"))
	main.quit_quietly()


## The guest's half: FAR_OFF from the track where the host stands beside it, until WANTED trains are made here.
func _follow() -> void:
	var host: Node3D = null
	var near := _open_spots(BESIDE)
	var mine := _open_spots(FAR_OFF)
	var t0 := Time.get_ticks_msec()
	watching = true
	var by_host := 0
	var seen := {}
	while Time.get_ticks_msec() - t0 < MOST_MS and by_host < WANTED:
		await get_tree().physics_frame
		host = main.players.get_node_or_null("1")
		if host == null:
			continue
		for i in near.size():
			if Vector2(host.global_position.x - near[i].x, host.global_position.z - near[i].z).length() < 5.0:
				_stand(mine[i])
		for key: String in trains.shown:
			if not seen.has(key) and (trains.shown[key][0] as Node3D).global_position.distance_to(host.global_position) < trains.NEAR_PLAYER:
				by_host += 1
				seen[key] = true
		for key: String in seen.keys():
			if not trains.shown.has(key):
				seen.erase(key)
	watching = false
	print("TRAINARRIVE guest: %d trains came within %.0f m of the host; the most pieces made here in one step: %d" % [by_host, trains.NEAR_PLAYER, most_any])
	_tell("the trains' step when it made something, on the guest", steps)
	print("TRAINARRIVE guest: %s" % ("PASS" if by_host >= 2 and most_any == 1 else "FAIL"))
	main.quit_quietly()


## What a train that should be whole wants ("" for nothing).
func _wrong(key: String) -> String:
	var line := key.get_slice("/", 0)
	var bodies: Array = trains.shown[key]
	if bodies.size() != int(trains.circuits[line]["cars"]):
		return "%d cars" % bodies.size()
	var wanted: int = trains._rider_plans(line, int(key.get_slice("/", 1)), key, bodies).size()
	var there: Array = trains.riders.get(key, [])
	if break_gone and not there.is_empty() and is_instance_valid(there[0]):
		there[0].queue_free()
	if wanted == 0 or there.size() != wanted:
		return "%d people of %d" % [there.size(), wanted]
	for r in there:
		if not is_instance_valid(r) or r.is_queued_for_deletion():
			return "somebody of %d is gone" % wanted
		if r.figure == null or r.figure.body_to_come():
			return "somebody has no body"
	return ""


## A player set down beside a train nobody is near.
func _beside() -> void:
	for ride: String in trains.circuits:
		for n in int(trains.circuits[ride]["n"]):
			var at: Dictionary = trains.train_at(ride, n, trains.now())
			if trains.shown.has("%s/%d" % [ride, n]) or trains.lines.lie_at(ride, float(at["x"])) == "under":
				continue
			var p: Vector3 = trains.lines.place_at(ride, float(at["x"]))
			_stand(p + Vector3(12, 0, 12))
			await get_tree().physics_frame
			await get_tree().physics_frame
			var key := "%s/%d" % [ride, n]
			var why := _wrong(key) if trains.shown.has(key) else "not there"
			_say("beside", why == "", "%s two steps after a player came beside it: %s" % [key, "whole" if why == "" else why])
			return
	_say("beside", false, "no train in the open was far from the player")
