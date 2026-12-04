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

const KINDS := ["towers", "offices", "shops", "houses", "terrace", "estate", "works", "hangars", "woods", "farm"]
const LONG_FRAME_MS := 60.0     # no frame may be longer than this while the blocks arrive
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
	await _wait(3.0)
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
	for place in places:
		var way: String = ["own", "old", "other"][n % 3]
		n += 1
		var to: Vector3 = place[2]
		var r: Dictionary
		match way:
			"own":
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
		await _wait(1.0)
	_say(float(worst["old"]) > 2.0 * maxf(float(worst["own"]), float(worst["other"])), "the longest stop: %.0f ms the old way; %.0f ms for the player's own arrival and %.0f ms for somebody else's, a piece at a time" % [worst["old"], worst["own"], worst["other"]])
	print("ARRIVE the slowest arrival was all there after %.2f s; the city hurried %d times" % [slowest_ready, int(city.stats.get("hurries", 0))])
	print("ARRIVE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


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
	while true:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		var t := (now - began) / 1000000.0
		r["longest"] = maxf(float(r["longest"]), ms)
		if ms > LONG_FRAME_MS:
			r["long"] += 1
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
	return r


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("ARRIVE %s: %s" % ["ok" if ok else "FAIL", what])
