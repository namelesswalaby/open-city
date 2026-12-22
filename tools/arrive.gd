extends Node
## Development tool: what happens when a player is put somewhere far away (a respawn, a
## guest joining while the host is somewhere else).
##     -- --host --arrive        (needs no window; in one, the frame times are a real machine's)
## Picks far blocks of different kinds and, at each, watches every frame until the blocks
## round the new place are built and alive: the longest frame, how long it took, whether
## the player fell. Three ways of arriving:
##   - the host's own player is moved there the way the game does it (player.teleport);
##   - somebody else arrives there (a place in city.extra_anchors, which is what a guest's
##     respawn looks like to the host: the host's own player stays where they are);
##   - the old way, for comparing: everything near built in one go (city.refresh()).
## Prints one ARRIVE line per check and ends with ARRIVE: PASS or FAIL.
##     -- --host --arrive --arrive-respawn   (item 436) only a short respawn: the player put
## 140 m away, under city.TELEPORT, as a death on the street does; ends ARRIVE RESPAWN: PASS
## or FAIL. Before item 436 the jump was read as one step's speed (8400 m/s, 280 m/s once
## smoothed), the built disc was centred 175 m past the new place and 80-odd squares were
## queued at once (walaby's play of 0.593: a 934 ms freeze). --arrive-break=teleport puts
## that back (city.fault_teleport_lead) and must FAIL. --arrive-break=stall stalls each own arrival 90 ms (the `arrive` check's break).

const KINDS := ["towers", "offices", "shops", "houses", "terrace", "estate", "works", "hangars", "woods", "farm"]
const LONG_FRAME_MS := 45.0     # no frame may be longer than this while the blocks arrive (60 until iteration 119; the frames are 20 to 33 ms here since)
const READY_WITHIN := 8.0       # seconds: everything near built and alive by then

var main: Node
var me: Node3D
var city: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if OS.get_cmdline_user_args().has("--arrive-respawn"):
		await _respawn()
		return
	var settled := await _settle()
	_say(settled >= 0.0, "the city round the start had nothing left to build or wake after %.1f s (each place starts from that, so the places tried, and the city when each is tried, are the same each run)" % settled)
	var home: Vector3 = me.global_position
	var places := _places(home)
	_say(places.size() >= 6, "found %d far places to arrive at: %s" % [places.size(), ", ".join(places.map(func(p): return "%s %s" % [p[0], p[1]]))])
	if places.size() < 3:
		print("ARRIVE: FAIL (too few places)")
		get_tree().quit()
		return

	# The three ways take turns, so each gets blocks of different kinds.
	var worst := {"own": 0.0, "other": 0.0, "old": 0.0}
	var slowest_ready := 0.0
	var n := 0
	var settled_all := true
	for place in places:
		var way: String = ["own", "old", "other"][n % 3]
		n += 1
		var to: Vector3 = place[2]
		var r: Dictionary
		match way:
			"own":
				me.teleport(to)
				r = await _watch(to, true)
				if float(r["longest"]) >= LONG_FRAME_MS:
					# One slow frame can be the machine (other tests run beside this one: 2026-12-22). A fault in the game repeats: go home, settle, try the same place again, and judge that.
					print("ARRIVE a slow frame (%.0f ms) at %s; trying the same place once more to tell the machine from the game" % [r["longest"], place[0]])
					me.teleport(home)
					await _watch(home, false)
					await _settle()
					me.teleport(to)
					r = await _watch(to, true)
				_say(float(r["longest"]) < LONG_FRAME_MS, "put down at %s %s, the blocks built a piece at a time: longest frame %.0f ms, %d frames over %d ms; ground to stand on after %.2f s, all %d blocks near built after %.2f s and alive after %.2f s" % [place[0], place[1], r["longest"], r["long"], int(LONG_FRAME_MS), r["solid"], r["cells"], r["built"], r["alive"]])
				_say(float(r["sank"]) > -0.3 and me.global_position.distance_to(to) < 3.0, "and the player waited for the ground and did not fall through where it was going to be: lowest %.2f m against the ground (put down a metre above it), %.2f m from where they were put at the end" % [float(r["sank"]), me.global_position.distance_to(to)])
				_say(float(r["alive"]) < READY_WITHIN, "and it was all there within %d seconds" % int(READY_WITHIN))
				slowest_ready = maxf(slowest_ready, float(r["alive"]))
			"other":
				city.extra_anchors = [to]
				var stood: Vector3 = me.global_position
				r = await _watch(to, false)
				if float(r["longest"]) >= LONG_FRAME_MS:
					print("ARRIVE a slow frame (%.0f ms) at %s; trying the same place once more to tell the machine from the game" % [r["longest"], place[0]])
					city.extra_anchors = []
					await _watch(home, false)
					await _settle()
					city.extra_anchors = [to]
					r = await _watch(to, false)
				_say(float(r["longest"]) < LONG_FRAME_MS, "somebody else arrives at %s %s while this player stays put: longest frame %.0f ms, %d frames over %d ms; all %d blocks near built after %.2f s and alive after %.2f s" % [place[0], place[1], r["longest"], r["long"], int(LONG_FRAME_MS), r["cells"], r["built"], r["alive"]])
				_say(float(r["alive"]) < READY_WITHIN and me.global_position.distance_to(stood) < 1.0, "and it was all there within %d seconds, this player not moved" % int(READY_WITHIN))
				slowest_ready = maxf(slowest_ready, float(r["alive"]))
				city.extra_anchors = []
			"old":
				me.global_position = to
				me.velocity = Vector3.ZERO
				var began := Time.get_ticks_usec()
				city.refresh()
				var took := (Time.get_ticks_usec() - began) / 1000.0
				r = await _watch(to, false)
				took = maxf(took, float(r["longest"]))
				print("ARRIVE for comparing, the old way at %s %s (everything near in one go): the game stopped for %.0f ms" % [place[0], place[1], took])
				r["longest"] = took
		worst[way] = maxf(float(worst[way]), float(r["longest"]))
		# Home again, and wait for the far place to be put away, so the next one starts from nothing.
		me.teleport(home)
		await _watch(home, false)
		settled_all = settled_all and await _settle() >= 0.0
	_say(float(worst["old"]) > 2.0 * maxf(float(worst["own"]), float(worst["other"])), "the longest stop: %.0f ms the old way; %.0f ms for the player's own arrival and %.0f ms for somebody else's, a piece at a time" % [worst["old"], worst["own"], worst["other"]])
	var routes_a_frame := int(city.stats.get("routes_a_frame", 0))
	_say(routes_a_frame == 1, "the routes of at most one block were placed in a frame (most in one frame: %d; more than one is what made a frame of 63 ms in woods after iteration 118)" % routes_a_frame)
	var gone := 0
	for c in main.world.get_children():
		gone += 1 if str(c.name).begins_with("Gone_") else 0
	_say(settled_all and gone == 0 and int(city.stats.get("freed", 0)) + int(city.stats.get("kept_away", 0)) > 0, "the blocks taken down were freed or put away in memory (item 381) a few at a time, and all of them: %d freed, %d kept, the most waiting at once %d, %d left at the end, the city settled after every place: %s (freed all at the end of one frame, the blocks a teleport leaves behind made a frame of 63 ms)" % [int(city.stats.get("freed", 0)), int(city.stats.get("kept_away", 0)), int(city.stats.get("free_pile", 0)), gone, settled_all])
	var pieces: Dictionary = city.stats.get("pieces", {})
	var slow: Array = pieces.keys()
	slow.sort_custom(func(a, b): return float(pieces[a][2]) > float(pieces[b][2]))
	print("ARRIVE the slowest pieces of block work: %s" % ", ".join(slow.slice(0, 6).map(func(n): return "%s %.0f ms (%s)" % [n, float(pieces[n][2]), pieces[n][3]])))
	print("ARRIVE the slowest arrival was all there after %.2f s; the city hurried %d times" % [slowest_ready, int(city.stats.get("hurries", 0))])
	print("ARRIVE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Item 436: a respawn 140 m away. Judged on the player's smoothed speed as the city sees it
## (city._movers, which centres the built disc ahead of it) and the squares waiting after.
const RESPAWN_FAR := 140.0
const RESPAWN_MOST_SPEED := 20.0     # m/s on the map: a player put down stands still (the phantom was 280)
const RESPAWN_MOST_WAITING := 50     # squares queued at once after it


func _respawn() -> void:
	if OS.get_cmdline_user_args().has("--arrive-break=teleport"):
		city.fault_teleport_lead = true
	var settled := await _settle()
	var home: Vector3 = me.global_position
	var to := Vector3.ZERO
	var found := false
	for i in 16:                      # the first way round home that lands on dry ground 140 m off
		var d := Vector3(cos(i * TAU / 16.0), 0.0, sin(i * TAU / 16.0)) * RESPAWN_FAR
		var at: Vector3 = city.ground(home + d) + Vector3.UP
		if at.y > float(city.water_level) + 1.0:
			to = at
			found = true
			break
	if not found or settled < 0.0:
		print("ARRIVE RESPAWN FAIL: no dry place 140 m from home, or the city never settled (%.1f s)" % settled)
		print("ARRIVE RESPAWN: FAIL")
		get_tree().quit()
		return
	var key := "p%d" % me.get_instance_id()
	var waiting_before := _waiting()
	me.teleport(to)
	var most_v := 0.0
	var most_waiting := 0
	var longest := 0.0
	var last := Time.get_ticks_usec()
	for step in 180:                  # three seconds of physics steps
		await get_tree().physics_frame
		var now := Time.get_ticks_usec()
		longest = maxf(longest, (now - last) / 1000.0)
		last = now
		var vel: Vector3 = (city._movers.get(key, {}) as Dictionary).get("vel", Vector3.ZERO)
		most_v = maxf(most_v, vel.length())
		most_waiting = maxi(most_waiting, _waiting())
	var ok_v := most_v < RESPAWN_MOST_SPEED
	print("ARRIVE RESPAWN %s: put %.0f m away (from %s to %s); the fastest the city thought the player was going after it: %.1f m/s (no more than %.0f; a jump read as speed is hundreds)" % ["ok" if ok_v else "FAIL", home.distance_to(to), str(home.snapped(Vector3.ONE)), str(to.snapped(Vector3.ONE)), most_v, RESPAWN_MOST_SPEED])
	var ok_w := most_waiting <= RESPAWN_MOST_WAITING
	print("ARRIVE RESPAWN %s: squares waiting %d before, at most %d in the three seconds after (no more than %d; 105 with the jump read as speed, 22 without, the Mac, 2026-12-10); the longest step %.0f ms" % ["ok" if ok_w else "FAIL", waiting_before, most_waiting, RESPAWN_MOST_WAITING, longest])
	# A guest's respawn, as the host sees it: the place jumps with nobody calling note_teleport
	# (an extra anchor stands in for the guest), so only _track_movers' jump guard can catch it.
	city.extra_anchors = [to]
	for step in 30:
		await get_tree().physics_frame
	city.extra_anchors = [home]
	var most_x := 0.0
	for step in 60:
		await get_tree().physics_frame
		var vel: Vector3 = (city._movers.get("x0", {}) as Dictionary).get("vel", Vector3.ZERO)
		most_x = maxf(most_x, vel.length())
	city.extra_anchors = []
	var ok_x := most_x < RESPAWN_MOST_SPEED
	print("ARRIVE RESPAWN %s: somebody else (a guest, to the host) jumps %.0f m back with no word of it: the fastest the city thought they were going %.1f m/s (no more than %.0f)" % ["ok" if ok_x else "FAIL", home.distance_to(to), most_x, RESPAWN_MOST_SPEED])
	print("ARRIVE RESPAWN: %s" % ("PASS" if ok_v and ok_w and ok_x else "FAIL"))
	get_tree().quit()


func _waiting() -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


## Far blocks of different kinds: [kind, cell, a place on its pavement a metre above the ground].
## Each at least 600 m from home and 450 m from every other, so no two share a neighbourhood.
## The first is different: only 300 to 400 m from home, where some of the blocks round it
## are already built for looking at and the block itself is not (the city must build the
## missing ground before it wakes the blocks that are there).
func _places(home: Vector3) -> Array:
	var out: Array = []
	for k: Vector2i in city.cells:
		var o: Vector3 = city.origin(k)
		var at: Vector3 = city.ground(Vector3(o.x + 45.0, 0.0, o.z + 20.0)) + Vector3.UP
		var away := at.distance_to(home)
		if at.y > float(city.water_level) + 1.0 and away > 300.0 and away < 400.0 and not city.is_loaded(k) and city.is_loaded(city.cell_of(at + (home - at).normalized() * 80.0)):
			out.append(["not far: " + str(city.cells[k]["block_id"]).get_slice(":", 1), k, at])
			break
	for round in 2:
		for kind in KINDS:
			if out.size() >= 10:
				break
			var best = null
			var best_d := 0.0
			for k: Vector2i in city.cells:
				if str(city.cells[k]["block_id"]).get_slice(":", 1) != kind:
					continue
				var o: Vector3 = city.origin(k)
				var at: Vector3 = city.ground(Vector3(o.x + 45.0, 0.0, o.z + 20.0)) + Vector3.UP
				if at.y < float(city.water_level) + 1.0 or at.distance_to(home) < 600.0:
					continue
				var apart := INF
				for other in out:
					if not str(other[0]).begins_with("not far"):      # (that one is near home, which every other is far from already)
						apart = minf(apart, (other[2] as Vector3).distance_to(at))
				if apart < 450.0:
					continue
				var d := minf(apart, 2000.0) + at.distance_to(home) * 0.01
				if d > best_d:
					best_d = d
					best = [kind, k, at]
			if best != null:
				out.append(best)
	return out


## Watches every frame until all the blocks near a place are built and (on the host) alive,
## and half a second more. Times are from when this was called.
func _watch(at: Vector3, own: bool) -> Dictionary:
	var near: Array = []
	for k: Vector2i in city.cells:
		if city._distance_to_cell(k, [at]) <= city.LIVE_WITHIN:
			near.append(k)
	var r := {"longest": 0.0, "long": 0, "solid": -1.0, "built": -1.0, "alive": -1.0, "sank": 0.0, "cells": near.size()}
	var began := Time.get_ticks_usec()
	var last := began
	var after := 0.0
	var steps_at := Engine.get_physics_frames()
	var marks: Array = []
	var mark := func() -> void: marks.append(Time.get_ticks_usec())
	get_tree().physics_frame.connect(mark)
	while true:
		marks.clear()
		await get_tree().process_frame
		if own and OS.get_cmdline_user_args().has("--arrive-break=stall") and Time.get_ticks_usec() - began > 100000 and Time.get_ticks_usec() - began < 300000:
			OS.delay_msec(90)   # the broken spot: a stall that repeats, so the retry cannot excuse it
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		var steps := Engine.get_physics_frames() - steps_at
		steps_at = Engine.get_physics_frames()
		var t := (now - began) / 1000000.0
		r["longest"] = maxf(float(r["longest"]), ms)
		if ms > LONG_FRAME_MS:
			r["long"] += 1
		if ms > LONG_FRAME_MS * 0.75:
			print("ARRIVE a frame of %.0f ms at %.2f s, %d physics steps in it: the last step's process %.1f ms, physics %.1f ms, routes %.1f ms (Godot's monitors); block work in it: %s" % [ms, t, steps,
				Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
				Performance.get_monitor(Performance.TIME_NAVIGATION_PROCESS) * 1000.0, ", ".join(city.frame_log) if city.frame_logged == Engine.get_process_frames() else "none"])
			print("ARRIVE   its physics steps began at (ms into the frame): %s" % ", ".join(marks.map(func(m): return "%.1f" % ((m - (now - ms * 1000.0)) / 1000.0))))
		if own:
			r["sank"] = minf(float(r["sank"]), me.global_position.y - (at.y - 1.0))      # (they were put a metre above the ground)
		if float(r["solid"]) < 0.0 and city.solid_at(at):
			r["solid"] = t
		var built := true
		var alive := true
		for k: Vector2i in near:
			built = built and city.is_loaded(k)
			alive = alive and city.is_live(k)
		if float(r["built"]) < 0.0 and built:
			r["built"] = t
		if float(r["alive"]) < 0.0 and built and alive:
			r["alive"] = t
		if float(r["alive"]) >= 0.0:
			after += ms / 1000.0
			if after > 0.5:
				break
		if t > READY_WITHIN + 4.0:
			if float(r["built"]) < 0.0:
				r["built"] = t
			r["alive"] = t
			break
	get_tree().physics_frame.disconnect(mark)
	return r


## Waits until the city has had nothing to do for a second (city.idle()), so what happens
## next does not depend on how fast this machine got there. The seconds it took, or -1 if
## it never settled within 30.
func _settle() -> float:
	var began := Time.get_ticks_msec()
	var quiet_since := -1
	while Time.get_ticks_msec() - began < 30000:
		await get_tree().process_frame
		if not city.idle():
			quiet_since = -1
		elif quiet_since < 0:
			quiet_since = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - quiet_since > 1000:
			return (Time.get_ticks_msec() - began) / 1000.0
	return -1.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("ARRIVE %s: %s" % ["ok" if ok else "FAIL", what])
