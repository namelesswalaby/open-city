extends Node
## Check (item 292): do people on foot go somewhere, or round one block for good? walaby, 2026-12-08:
## "if you watch them long enough they just walk in circles on the same block". The host's player
## stands at a street corner of the middle of town for five minutes while everybody on foot is
## looked at once a second: which blocks each is seen in, and how often each passes the same spot
## (a 4 m square, a pass counted again only after 20 s away). Of those watched 90 s or more, most
## must cross into another block and few may pass one spot three times. The guest (--errands=guest)
## watches the people it is sent, the same way, for what a guest sees.
##     -- --host --errands                 the watch; ERRANDS: PASS or FAIL
##     -- --host --errands --errands-break  the errands off (everybody round their own block): must FAIL
## Also prints the cost: the physics step's mean and worst, the network's build, routes given.

const WATCH := 300.0
const LEAST_WATCHED := 90.0
const CROSSED_MOST := 0.6           # at least this share cross into another block
const LOOPED_FEW := 0.1             # at most this share pass one spot three times
const SPOT := 4.0
const AWAY := 20.0

var main: Node
var city: Node
var seen := {}                       # node id -> {"first": t, "last": t, "cells": {}, "spots": {spot: [passes, last t]}, "most": passes}
var t := 0.0


func run(m: Node, mode: String = "") -> void:
	main = m
	city = main.city
	if mode == "guest":
		await _guest()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	await get_tree().create_timer(1.5).timeout
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(38, 1.0, 38)) + Vector3.UP
	me.rotation.y = PI * 0.25
	city.refresh()
	var ambient: Node = Hooks.get_node("base_ambient")
	var steps: Array = []
	var began := Time.get_ticks_msec()
	while t < WATCH:
		await get_tree().create_timer(1.0).timeout
		t += 1.0
		var step := Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		steps.append(step)
		if step > 35.0 and OS.get_cmdline_user_args().has("--errands-spikes"):
			print("ERRANDS spike %.1f ms at %.0f s: keeper %s" % [step, t, str(ambient.stats.get("keep_parts", {}))])
		_look(ambient.walkers.map(func(w): return w["node"]))
		if int(t) % 60 == 0:
			print("ERRANDS %.0f s: %d on foot, %d watched so far" % [t, ambient.walkers.size(), seen.size()])
	var ok := _verdict("host")
	var st: Dictionary = ambient.stats
	var waits := 0
	for w in ambient.walkers:
		waits += int(w["node"].get("kerb_waits")) if is_instance_valid(w["node"]) else 0
	print("ERRANDS at the kerb: the %d on foot now waited for traffic %d times" % [ambient.walkers.size(), waits])
	steps.sort()
	var mean := 0.0
	for s in steps:
		mean += s
	mean /= maxf(1.0, steps.size())
	print("ERRANDS cost: physics step %.2f ms mean, %.2f ms at the 99th, network built %d times, slowest %.1f ms; errands given %d, done %d, went in %d, none found %d; taken off unseen %d; routes %.1f ms the slowest, %.0f ms all told (%.0f s by the clock)" % [
		mean, steps[int(steps.size() * 0.99)] if not steps.is_empty() else 0.0, int(st.get("walk_net_builds", 0)), float(st.get("walk_net_ms", 0.0)),
		int(st.get("errands_given", 0)), int(st.get("errands_done", 0)), int(st.get("errands_went_in", 0)), int(st.get("errands_none", 0)), int(st.get("walkers_unseen_off", 0)), int(st.get("route_us_most", 0)) / 1000.0, int(st.get("route_us_all", 0)) / 1000.0,
		(Time.get_ticks_msec() - began) / 1000.0])
	print("ERRANDS: %s" % ("PASS" if ok else "FAIL"))
	get_tree().quit()


func _look(nodes: Array) -> void:
	for n in nodes:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or n.get("dead"):
			continue
		var id: int = n.get_instance_id()
		if not seen.has(id):
			seen[id] = {"first": t, "last": t, "cells": {}, "spots": {}, "most": 0}
		var s: Dictionary = seen[id]
		s["last"] = t
		var p: Vector3 = n.global_position
		s["cells"][city.cell_of(p)] = true
		var spot := Vector2i(floori(p.x / SPOT), floori(p.z / SPOT))
		var was = s["spots"].get(spot)
		if was == null:
			s["spots"][spot] = [1, t]
		else:
			if t - float(was[1]) > AWAY:
				was[0] += 1
				s["most"] = maxi(int(s["most"]), int(was[0]))
			was[1] = t


func _verdict(who: String) -> bool:
	var watched := 0
	var crossed := 0
	var looped := 0
	for s: Dictionary in seen.values():
		if float(s["last"]) - float(s["first"]) < LEAST_WATCHED:
			continue
		watched += 1
		if s["cells"].size() >= 2:
			crossed += 1
		if int(s["most"]) >= 3:
			looped += 1
	var c_share := float(crossed) / maxf(1.0, watched)
	var l_share := float(looped) / maxf(1.0, watched)
	var ok := watched >= 10 and c_share >= CROSSED_MOST and l_share <= LOOPED_FEW
	print("ERRANDS %s %s: of %d watched %.0f s or more (of %d seen), %d (%.0f%%) crossed into another block (at least %.0f%%), %d (%.0f%%) passed one spot three times (at most %.0f%%)" % [
		who, "ok" if ok else "FAIL", watched, LEAST_WATCHED, seen.size(), crossed, c_share * 100.0, CROSSED_MOST * 100.0, looped, l_share * 100.0, LOOPED_FEW * 100.0])
	return ok


func _guest() -> void:
	var waited := 0.0
	while (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED or main.local_player() == null) and waited < 60.0:
		await get_tree().create_timer(1.0).timeout
		waited += 1.0
	while t < WATCH - 20.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await get_tree().create_timer(1.0).timeout
		t += 1.0
		_look(get_tree().get_nodes_in_group("npcs"))
	var ok := _verdict("guest")
	print("ERRANDS GUEST: %s" % ("PASS" if ok else "FAIL"))
	get_tree().quit()
