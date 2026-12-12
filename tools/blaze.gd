extends Node
## Check: fire and explosions with a crowd, ten minutes (pool P53, 2026-12-07). On the host and,
## a few seconds later, a guest beside it:
##     -- --host --blaze --port=N                 (about 11 minutes: five clear, five in rain)
##     -- --join=127.0.0.1 --blaze=guest --port=N
##     --blaze-mins=N        a shorter run (half clear, half rain)
##     --blaze-break=fire    one car in each chain burns for ever: B1 must FAIL
##     --blaze-break=body    the dead are never cleared: B2 must FAIL
## The Pedestrians rule at its top (300) and traffic at its default, the police off (they would
## turn it into a chase), the host standing at its spawn in the middle of the city. Every CYCLE
## seconds a chain: three cars spawned as the host's own (as from the spawn menu) a car's width
## apart, the first set alight so the burst sets the next going; a grenade among the thickest of the
## crowd near the host; and up to TRAFFIC_LIT passing
## traffic cars near the host set alight, their drivers getting out. The host's own cars from two
## chains back are taken away, as a player with the remove tool would; everything else is left to
## the game's rules: a wreck of traffic to its own rule, the dead to corpse_time, pieces and pools
## to theirs. Every half second each car alight is timed; every SAMPLE seconds a BLAZE sample line.
## Verdicts (the host):
##   B1  nothing burns for ever: no car alight longer than its burn time and a second, and
##       none still alight 12 s after the last chain
##   B2  the dead are cleared: none lies longer than its corpse_time and five seconds, or, when
##       people found it and stood round it (Iteration 615, body_found's keeps_body), longer
##       than the time they kept it and five seconds
##   B3  wrecks of traffic are cleared by their rule: their number does not grow from the
##       second sample on more than GROW_WRECKS
##   B4  memory: static memory, nodes, objects and orphans grow no more than a soak's noise, the
##       clear half and the rain half each on its own (the rain halves the crowd)
##   B5  the worst frame in any sample is under WORST_MS, but the sample the rain is switched on in
##       (the hold rule changed at once: the whole crowd meets the rain in one look); that one is
##       printed, and is a finding of its own (DEVLOG, Iteration 338)
##   B6  a guest: the host sends it under GUEST_KBS on average, and the guest stayed joined
## The guest prints BLAZEGUEST lines: received kB/s, the worst frame, memory, the cars alight
## and wrecks it sees; and B7 on its own side: no car it sees alight longer than BURN_MOST.
## The last host line is BLAZE: PASS or BLAZE: FAIL (n).

const Weather := preload("res://core/weather.gd")
const CYCLE := 20.0
const SAMPLE := 30.0
const TRAFFIC_LIT := 2
const GROW_WRECKS := 6
const GROW_NODES := 400          # a crowd of 300 comes and goes as the host stands: its nodes swing by this much
const GROW_OBJECTS := 1500
const GROW_ORPHANS := 5
const GROW_MB := 16.0
const WORST_MS := 250.0
const GUEST_KBS := 512.0
const BURN_MOST := 30.0          # the guest's own: seconds any car may show alight

var main: Node
var combat: Node
var ambient: Node
var failed := 0
var mins := 10.0
var brk := ""
var me: Node3D
var home := Vector3.ZERO
var lit_at := {}                 # car -> ms first seen alight
var dead_at := {}                # npc -> ms first seen dead
var longest_burn := -1000.0     # seconds alight past the car's own burn time, the most seen
var longest_burn_is := ""
var longest_dead := 0.0
var dead_wall := {}              # npc -> the clock's seconds when first seen dead (its _keep_until is on that clock)
var longest_over := -1000.0      # seconds a body lay past what it was allowed (corpse_time, or kept by people round it)
var kept_most := 0.0             # the longest a body was kept by people round it, from its death
var chains: Array = []           # each chain's cars (the host's own)
var frame_worst := 0.0
var grenades := 0
var _last_us := 0


func run(m: Node, mode: String) -> void:
	main = m
	combat = m.combat
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--blaze-mins="):
			mins = float(a.get_slice("=", 1))
		elif a.begins_with("--blaze-break="):
			brk = a.get_slice("=", 1)
	if mode == "guest":
		await _guest()
		return
	await _host()


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	if _last_us > 0:
		frame_worst = maxf(frame_worst, (now - _last_us) / 1000.0)
	_last_us = now


# ------------------------------------------------------------------ the host
func _host() -> void:
	Rules.set_value("base:police", 0)
	Rules.set_value("base:vehicle_fire", true)
	Rules.set_value("base:traffic", int(Mods.rules["base:traffic"].get("default", 10)))
	Rules.set_value("base:pedestrians", int(Mods.rules["base:pedestrians"].get("max", 300)))
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	ambient = Hooks.get_node_or_null("base_ambient")
	me = main.local_player()
	home = me.global_position
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 40.0:
		await _wait(1.0)
		waited += 1.0
	var guests := multiplayer.get_peers().size()
	print("BLAZE start: %d guest(s), %d on foot wanted, %d traffic, %.0f min, break '%s', the host at %s" % [guests, int(Rules.get_value("base:pedestrians", 0)), int(Rules.get_value("base:traffic", 0)), mins, brk, home])
	await _wait(20.0)                 # the crowd fills
	var peer: ENetMultiplayerPeer = multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if peer != null and peer.host != null:
		peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
	var start := Time.get_ticks_msec()
	var last_sample := start
	var next_cycle := 0.0
	var next_sample := SAMPLE
	var samples: Array = []
	var rained := false
	var turn_sampled := false
	var chain_n := 0
	var traffic_lit := 0
	var sent_total := 0
	frame_worst = 0.0
	while (Time.get_ticks_msec() - start) / 1000.0 < mins * 60.0:
		var t := (Time.get_ticks_msec() - start) / 1000.0
		if not rained and t >= mins * 30.0:
			rained = true
			Rules.set_value(Weather.HOLD, Weather.hold_number("rain"))
			print("BLAZE %.0f s: the rain comes" % t)
		if t >= next_cycle:
			next_cycle += CYCLE
			chain_n += 1
			await _chain(chain_n)
			traffic_lit += _light_traffic()
			_grenade()
		_watch()
		if t >= next_sample:
			next_sample += SAMPLE
			var sent := 0
			if peer != null and peer.host != null:
				sent = peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
			sent_total += sent
			var secs := (Time.get_ticks_msec() - last_sample) / 1000.0
			last_sample = Time.get_ticks_msec()
			var turned: bool = rained and not turn_sampled
			turn_sampled = rained
			samples.append(_sample(t / 60.0, sent / secs / 1024.0 / maxi(1, multiplayer.get_peers().size()), ("rain, the turn" if turned else "rain") if rained else "clear"))
			samples[-1]["turn"] = turned
			samples[-1]["rain"] = rained
			frame_worst = 0.0
		await _wait(0.5)
	var took := (Time.get_ticks_msec() - start) / 1000.0
	var still_joined := multiplayer.get_peers().size()
	# Let what is burning finish, then the last look.
	await _wait(12.0)
	_watch()
	var burning_end := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and v.fire == 1:
			burning_end += 1
	print("BLAZE end: %d chains, %d traffic cars set alight, %d grenades in the crowd, %d bursts in all, %d cars still alight 12 s after the last; the longest fire %.1f s past its burn time (%s), the longest a body lay %.1f s" % [chain_n, traffic_lit, grenades, int(combat.blasts["count"]), burning_end, longest_burn, longest_burn_is, longest_dead])
	if samples.size() < 3:
		_say(false, "fewer than three samples (%d)" % samples.size())
	else:
		var a: Dictionary = samples[1]
		var b: Dictionary = samples[samples.size() - 1]
		var most_wrecks := 0
		var worst := 0.0
		var kbs := 0.0
		var turn_worst := 0.0
		for s in samples:
			most_wrecks = maxi(most_wrecks, s["wrecks"])
			if s["turn"]:
				turn_worst = s["worst"]
			else:
				worst = maxf(worst, s["worst"])
		# Memory by halves: the rain halves the crowd, so the clear half and the rain half are each
		# judged from their second sample to their last (the first of each is the crowd settling).
		var clear: Array = samples.filter(func(x): return not x["rain"])
		var wet: Array = samples.filter(func(x): return x["rain"] and not x["turn"])
		var halves: Array = []
		for half in [["clear", clear], ["rain", wet]]:
			var list: Array = half[1]
			if list.size() >= 3:
				var h0: Dictionary = list[1]
				var h1: Dictionary = list[list.size() - 1]
				halves.append({"name": half[0], "from": h0["min"], "to": h1["min"], "mb": h1["mb"] - h0["mb"], "nodes": h1["nodes"] - h0["nodes"], "objects": h1["objects"] - h0["objects"], "orphans": h1["orphans"] - h0["orphans"]})
		var grow := func(k): return float(b[k]) - float(a[k])
		print("BLAZE growth from minute %.1f to %.1f: memory %+.1f MB, nodes %+d, objects %+d, orphans %+d, traffic wrecks %+d (most %d), the host's wrecks %+d, dead %+d, pieces %+d, pools %+d" % [a["min"], b["min"], grow.call("mb"), grow.call("nodes"), grow.call("objects"), grow.call("orphans"), grow.call("wrecks"), most_wrecks, grow.call("own"), grow.call("dead"), grow.call("debris"), grow.call("pools")])
		kbs = sent_total / took / 1024.0 / maxi(1, guests)
		_say(longest_burn <= 1.0 and burning_end == 0, "B1 nothing burns for ever: the longest fire ran %.1f s past its car's burn time (%s; a second allowed), %d still alight 12 s after the last chain" % [longest_burn, longest_burn_is, burning_end])
		_say(longest_over <= 5.0, "B2 the dead are cleared: the longest any lay %.1f s, at most %.1f s past its time (corpse_time %.0f s, or kept by people round it, at most %.1f s; 5 s allowed)" % [longest_dead, longest_over, _corpse_most() - 5.0, kept_most])
		_say(grow.call("wrecks") <= GROW_WRECKS, "B3 wrecks of traffic are cleared by their rule: %+d from minute %.1f to %.1f (most %d at once)" % [grow.call("wrecks"), a["min"], b["min"], most_wrecks])
		var mem_ok := not halves.is_empty()
		var mem_said: Array = []
		for h in halves:
			mem_ok = mem_ok and h["mb"] <= GROW_MB and h["nodes"] <= GROW_NODES and h["objects"] <= GROW_OBJECTS and h["orphans"] <= GROW_ORPHANS
			mem_said.append("%s, minute %.1f to %.1f: %+.1f MB, nodes %+d, objects %+d, orphans %+d" % [h["name"], h["from"], h["to"], h["mb"], h["nodes"], h["objects"], h["orphans"]])
		_say(mem_ok, "B4 memory does not grow, each half on its own (%s)" % ("; ".join(mem_said) if not mem_said.is_empty() else "too few samples in a half"))
		_say(worst <= WORST_MS, "B5 the worst frame in any sample %.0f ms (under %.0f), the one the rain was turned on in apart" % [worst, WORST_MS])
		print("BLAZE the rain turned on at once (the hold rule changed, no blend): the worst frame of that sample %.0f ms (reported, not judged)" % turn_worst)
		if guests > 0:
			_say(kbs <= GUEST_KBS and still_joined == guests, "B6 the guest: %.0f kB/s on average from the host (under %.0f), still joined at the end (%d of %d)" % [kbs, GUEST_KBS, still_joined, guests])
		else:
			print("BLAZE B6 skipped: no guest joined")
	print("BLAZE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _corpse_most() -> float:
	return float(Mods.defs.get("base:pedestrian", {}).get("corpse_time", 20.0)) + 5.0


## Three of the host's own cars in a row, a car's width apart, on one of four spots about the
## host; the first set alight. The host's cars from two chains back are taken away.
func _chain(n: int) -> void:
	if chains.size() >= 2:
		for car in chains.pop_front():
			if is_instance_valid(car) and car.driver_id == 0:
				main.spawned_by.get(1, []).erase(car)
				car.queue_free()
	var ang := TAU * float(n % 4) / 4.0 + 0.4
	var at: Vector3 = home + Vector3(cos(ang), 0, sin(ang)) * 16.0
	var cars: Array = []
	for i in 3:
		var p: Vector3 = main.ground(at + Vector3(i * 2.8, 2.0, 0)) + Vector3.UP * 0.6
		var car: Node3D = main._server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), p)}, 1)
		if car != null:
			cars.append(car)
			if not main.spawned_by.has(1):
				main.spawned_by[1] = []
			if not main.spawned_by[1].has(car):
				main.spawned_by[1].append(car)
	chains.append(cars)
	await _wait(1.0)
	if cars.is_empty():
		return
	if brk == "fire":
		cars[0].burn = cars[0].burn.duplicate()
		cars[0].burn["time"] = 100000.0
	cars[0].hurt(cars[0].health + 1.0, 1, {})


## Up to TRAFFIC_LIT passing traffic cars between 15 and 90 m of the host set alight.
func _light_traffic() -> int:
	var lit := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if lit >= TRAFFIC_LIT:
			break
		if not is_instance_valid(v) or not v.autopilot or v.driver_id != 0 or v.wrecked:
			continue
		var gap: float = v.global_position.distance_to(home)
		if gap > 15.0 and gap < 90.0:
			v.set_meta("blaze_traffic", true)
			v.hurt(v.health + 1.0, 1, {})
			lit += 1
	return lit


## A grenade among the crowd: at the person on foot between 12 and 60 m of the host with the most
## others within 6 m of them (people back off from a car alight, so the cars alone kill few).
func _grenade() -> void:
	var people: Array = get_tree().get_nodes_in_group("npcs").filter(func(n): return is_instance_valid(n) and not n.dead and n.global_position.distance_to(home) > 12.0 and n.global_position.distance_to(home) < 60.0)
	var best: Node3D = null
	var most := -1
	for n in people.slice(0, 80):
		var near := 0
		for o in people:
			if o.global_position.distance_to(n.global_position) < 6.0:
				near += 1
		if near > most:
			most = near
			best = n
	if best != null:
		grenades += 1
		combat.explode(best.global_position + Vector3.UP * 0.1, {}, 1, "base:grenade_launcher")


## Every car alight and every body, timed.
func _watch() -> void:
	var now := Engine.get_physics_frames() * 1000.0 / Engine.physics_ticks_per_second      # game time in ms, by physics steps: a stalled frame (B5) does not make a fire look longer
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not is_instance_valid(v):
			continue
		if v.fire == 1:
			if not lit_at.has(v):
				lit_at[v] = now
			var def_burn = Mods.defs.get(v.def_id, {}).get("burn")      # (the file's, not the car's own: --blaze-break=fire changes the car's)
			var age: float = (now - lit_at[v]) / 1000.0 - float(def_burn.get("time", 6.0) if def_burn is Dictionary else 6.0)
			if age > longest_burn:
				longest_burn = age
				longest_burn_is = "%s%s" % [v.def_id, " (traffic)" if v.has_meta("blaze_traffic") else ""]
		else:
			lit_at.erase(v)
	for n in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(n):
			continue
		if brk == "body":
			n.corpse_time = 100000.0      # (read when they die: core/npc.gd _die)
		if not n.dead:
			continue
		if not dead_at.has(n):
			dead_at[n] = now
			dead_wall[n] = Time.get_ticks_msec() / 1000.0
		var lay: float = (now - dead_at[n]) / 1000.0
		var kept: float = float(n._keep_until) - float(dead_wall[n])      # (core/npc.gd _corpse_due)
		kept_most = maxf(kept_most, kept)
		longest_dead = maxf(longest_dead, lay)
		longest_over = maxf(longest_over, lay - maxf(_corpse_most() - 5.0, kept))
	for k in lit_at.keys():
		if not is_instance_valid(k):
			lit_at.erase(k)
	for k in dead_at.keys():
		if not is_instance_valid(k):
			dead_at.erase(k)
			dead_wall.erase(k)


func _sample(minute: float, kbs: float, sky: String) -> Dictionary:
	var wrecks := 0
	var own := 0
	var alight := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not is_instance_valid(v):
			continue
		if v.fire == 1:
			alight += 1
		if v.wrecked:
			var mine := false
			for c in chains:
				if c.has(v):
					mine = true
			if mine:
				own += 1
			else:
				wrecks += 1
	var dead := 0
	var people := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		people += 1
		if n.dead:
			dead += 1
	var s := {
		"min": minute, "kbs": kbs, "worst": frame_worst, "wrecks": wrecks, "own": own, "dead": dead,
		"nodes": int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		"objects": int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		"orphans": int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		"mb": Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		"debris": get_tree().get_nodes_in_group("debris").size(),
		"pools": main.blood.pools.size() if main.get("blood") != null and main.blood.get("pools") != null else -1,
	}
	print("BLAZE sample %.1f min (%s): mem %.1f MB nodes %d objects %d orphans %d; people %d (dead %d), on foot %d; cars alight %d, traffic wrecks %d, the host's wrecks %d; pieces %d pools %d; worst frame %.0f ms; %.1f kB/s a guest" % [minute, sky, s["mb"], s["nodes"], s["objects"], s["orphans"], people, dead, ambient.walkers.size() if ambient != null else -1, alight, wrecks, own, s["debris"], s["pools"], frame_worst, kbs])
	return s


# ------------------------------------------------------------------ the guest
func _guest() -> void:
	var waited := 0.0
	while (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED or main.local_player() == null) and waited < 60.0:
		await _wait(1.0)
		waited += 1.0
	var peer: ENetMultiplayerPeer = multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if peer != null and peer.host != null:
		peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	var began := Time.get_ticks_msec()
	var last := began
	var next := 10.0
	var most_kbs := 0.0
	var got_total := 0
	var seen_lit := {}
	var longest := 0.0
	frame_worst = 0.0
	while Time.get_ticks_msec() - began < int((mins + 4.0) * 60000.0) and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(0.5)
		var now := Time.get_ticks_msec()
		var alight := 0
		var wrecks := 0
		for v in get_tree().get_nodes_in_group("vehicles"):
			if not is_instance_valid(v):
				continue
			if v.wrecked:
				wrecks += 1
			if v.fire == 1:
				alight += 1
				if not seen_lit.has(v):
					seen_lit[v] = now
				longest = maxf(longest, (now - seen_lit[v]) / 1000.0)
			else:
				seen_lit.erase(v)
		for k in seen_lit.keys():
			if not is_instance_valid(k):
				seen_lit.erase(k)
		if (now - began) / 1000.0 >= next:
			next += 10.0
			var got := 0
			if peer != null and peer.host != null:
				got = peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
			got_total += got
			var kbs := got / ((now - last) / 1000.0) / 1024.0
			most_kbs = maxf(most_kbs, kbs)
			last = now
			var people := get_tree().get_nodes_in_group("npcs").size()
			print("BLAZEGUEST %.0f s: receiving %.1f kB/s, worst frame %.0f ms, mem %.1f MB, nodes %d, people %d, cars alight %d, wrecks %d, the longest fire seen %.1f s" % [(now - began) / 1000.0, kbs, frame_worst, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), people, alight, wrecks, longest])
			frame_worst = 0.0
	var secs := (Time.get_ticks_msec() - began) / 1000.0
	print("BLAZEGUEST done: %.0f s joined, %.1f kB/s on average, %.1f at most in ten seconds; the longest fire seen %.1f s" % [secs, got_total / maxf(1.0, secs) / 1024.0, most_kbs, longest])
	_say(longest <= BURN_MOST, "B7 the guest sees no car alight for ever: the longest %.1f s (under %.0f)" % [longest, BURN_MOST])
	print("BLAZEGUEST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


# ------------------------------------------------------------------ helpers
func _say(ok: bool, what: String) -> void:
	print("BLAZE %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
