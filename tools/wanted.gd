extends Node
## Development tool: the police against the bar, one star to six (seven is tools/lockdown.gd's), in a place (pool P66).
##     host:  -- --host --wanted --port=N                                   (the city; about 3 minutes)
##            -- --host --wanted --map=base:region --wanted-at=stanehollow --port=N   (the town)
##     guest: -- --join=127.0.0.1 --wanted --port=N     (started within 30 s of the host)
##     break: --wanted-break=lost on the host: the out-of-sight words are never sent, and the
##            guest's "out of sight" verdict must FAIL
## The host stands still where it is put and is wanted one level at a time, 1 to 5, about 20 s
## at each, the heat held there (an arrest is put off, so the ladder goes on; tools/pursuit.gd
## judges the arrest). At each level: when the first new unit was sent and from how far, when
## the first unit reached the player (within 35 m), how many at most and of what kind, crews
## out, shots. Then:
##   W1 every level: a unit sent within 6 s and one at the player within 30 s;
##   W2 the scale: the units at six more than at two, at least four, the army there; county at four, SPI at five;
##   W3 searching: at three, the player put 150 to 320 m off, out of their sight: a unit is within
##      60 m of them again within 40 s (they go where the player is: no last-seen search);
##   W4 the fall: no units and none sent, from just inside three, the level goes 3, 2, 1, none
##      in order, out of sight all the way down ("lost"), in about lose_seconds' worth.
## With a guest, first: the guest put 10 m from the host and wanted at three for 5 s with
## nobody near, then let go. On the guest's own screen (its half of this tool):
##   G1 the wanted line read "WANTED 3 / 7" while the heat was fresh;
##   G2 it then said the police had lost them (the response's lost_words);
##   G3 it went down 3, 2, 1 and away;
##   G4 later, during the host's ladder, police vehicles with sirens going seen near it.
## Ends with WANTED: PASS or FAIL (host), WANTED guest: PASS or FAIL (guest).

const PLACES := {
	"stanehollow": Vector3(7156.0, 0.0, 5456.0),     # by the cross (tools/town_traffic.gd's "cross")
}

var main: Node
var cops: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# ---------------------------------------------------------------- the host

func _host() -> void:
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var where := "the city"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--wanted-at="):
			where = a.get_slice("=", 1)
	var home: Vector3 = me.global_position
	if PLACES.has(where):
		home = PLACES[where]
		me.global_position = home + Vector3.UP * 30.0
		await _wait(6.0)                        # (the town's squares built round them)
		home = main.ground(home)
		me.global_position = home + Vector3.UP
		await _wait(2.0)
	home = me.global_position - Vector3.UP
	var roads: Array = main.city.road_points_near(home, float(cops.response["arrive_within"]))
	print("WANTED in %s, at (%.0f, %.1f, %.0f): %d road points within %d m" % [where, home.x, home.y, home.z, roads.size(), int(cops.response["arrive_within"])])

	# --- a guest, if one comes ---
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if p != me:
				guest = p
		await _wait(0.5)
		waited += 0.5
	if guest != null:
		await _wait(3.0)
		await _guest_turn(guest, home)
	else:
		print("WANTED no guest came (the guest's verdicts are not run)")

	# --- one level at a time ---
	var arrest_was = cops.response["arrest_time"]
	cops.response["arrest_time"] = 100000.0
	var steps: Array = cops.response["level_at"]
	var table: Array = []
	_clear()
	cops._last_unit.clear()
	for level in range(1, mini(steps.size(), 6) + 1):      # (rungs 1 to 6; seven, the Planetary Directorate, is not a ladder of units: item 479)
		var began := _now()
		var sent_n := int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0))
		var dism_was := int(cops.stats["dismounts"])
		var shots_was := int(cops.stats["shots"])      # (police.gd counts an officer's shot on foot there too)
		var first_sent := INF
		var first_from := 0.0
		var first_met := INF
		var met_before: bool = cops.units.any(func(u): return u["target"] == 1 and u.get("met", false))
		var most := 0
		var kinds := {}
		var known := {}
		var fresh := {}           # units sent at this level
		for u in cops.units:
			known[u["node"]] = true
		while _now() - began < 20.0:
			cops.heat[1] = float(steps[level - 1]) + 0.5
			cops._last_crime[1] = cops._now()
			main.combat.heal(1)
			if me.global_position.distance_to(home) > 3.0:
				me.global_position = home + Vector3.UP
			await _wait(0.1)
			var mine: Array = cops.units.filter(func(u): return u["target"] == 1)
			for u in mine:
				if not known.has(u["node"]):
					known[u["node"]] = true
					fresh[u["node"]] = true
					if first_sent == INF and is_instance_valid(u["node"]):
						first_sent = _now() - began
						first_from = (u["node"] as Node3D).global_position.distance_to(home)
				if first_met == INF and u.get("met", false) and fresh.has(u["node"]):
					first_met = _now() - began
				if is_instance_valid(u["node"]):
					kinds[str(u["node"].def_id)] = true
			most = maxi(most, mine.size())
		if first_met == INF:          # (where the units sent at this level got to)
			for u in cops.units:
				if fresh.has(u["node"]) and is_instance_valid(u["node"]):
					var v: Node3D = u["node"]
					print("WANTED level %d: a unit never at the player: %s at (%.0f, %.1f, %.0f), %.0f m off, %.1f m/s, crew in %d, route of %d points, stuck %.1f" % [level, v.def_id, v.global_position.x, v.global_position.y, v.global_position.z,
						v.global_position.distance_to(home), (v as RigidBody3D).linear_velocity.length() if v is RigidBody3D else 0.0, int(u["crew_in"]), (u["path"] as PackedVector3Array).size(), float(u["stuck"])])
		if fresh.is_empty() and met_before:
			first_met = 0.0       # (nobody new needed: those already there have them)
		var sent: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0)) - sent_n
		table.append({"level": level, "sent": first_sent, "from": first_from, "met": first_met, "most": most, "new": sent,
			"kinds": kinds.keys(), "out": int(cops.stats["dismounts"]) - dism_was, "shots": int(cops.stats["shots"]) - shots_was,
			"want": int(cops.row_of(level).get("units", level))})
	cops.response["arrest_time"] = arrest_was
	cops.arrest.erase(1)          # (the hold piled up while arrests were put off: not to count after)
	var all_ok := true
	var said: Array = []
	for r in table:
		print("WANTED level %d: first new unit sent after %.1f s from %.0f m, a unit at the player after %.1f s, %d sent, %d at most (the ladder: %d; %s), %d crews out, %d police shots" % [
			r["level"], r["sent"], r["from"], r["met"], r["new"], r["most"], r["want"], ", ".join(r["kinds"]), r["out"], r["shots"]])
		var ok: bool = r["sent"] <= 6.0 and r["met"] <= 30.0
		all_ok = all_ok and ok
		if not ok:
			said.append("level %d (sent %.1f s, met %.1f s)" % [r["level"], r["sent"], r["met"]])
	_say(all_ok, "W1 at every level a unit is sent within 6 s and one is at the player within 30 s%s" % (": short at " + ", ".join(said) if not said.is_empty() else ""))
	_say(table[5]["most"] > table[1]["most"] and table[5]["most"] >= 4 and table[5]["kinds"].has("base:army_truck") and table[3]["kinds"].has("base:county_cruiser") and table[4]["kinds"].has("base:spi_car"),
		"W2 the scale: %d units at two, %d at six, the army there %s; county cruisers at four %s, SPI's black Borg 220s at five %s (item 479)" % [table[1]["most"], table[5]["most"], table[5]["kinds"].has("base:army_truck"), table[3]["kinds"].has("base:county_cruiser"), table[4]["kinds"].has("base:spi_car")])

	# --- searching: put 220 m off, out of their sight ---
	await _search(home, steps)

	# --- the fall ---
	await _fall(steps)

	_clear()
	cops.heat.clear()
	print("WANTED: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _guest_turn(guest: Node3D, home: Vector3) -> void:
	var gid: int = int(guest.peer_id)
	guest.teleport.rpc_id(gid, home + Vector3(10.0, 1.0, 0.0))
	await _wait(2.0)
	_clear()
	var every_was = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0
	var steps: Array = cops.response["level_at"]
	var began := _now()
	while _now() - began < 5.0:
		cops.heat[gid] = float(steps[2]) + 0.5
		cops._last_crime[gid] = cops._now()
		cops._last_unit[gid] = cops._now() + 100000.0
		_clear()
		await get_tree().physics_frame
	print("WANTED guest %d wanted at three for 5 s; now let go" % gid)
	began = _now()
	while cops.heat.has(gid) and _now() - began < 60.0:
		cops._last_unit[gid] = cops._now() + 100000.0
		await get_tree().physics_frame
	print("WANTED guest %d no longer wanted after %.1f s (%s)" % [gid, _now() - began, "gone" if not cops.heat.has(gid) else "still %.1f" % float(cops.heat[gid])])
	cops.response["reinforce_every"] = every_was
	cops._last_unit.erase(gid)
	guest.teleport.rpc_id(gid, home + Vector3(10.0, 1.0, 0.0))     # (beside the host for the ladder)


func _search(home: Vector3, steps: Array) -> void:
	# The road point 200 to 320 m off that the fewest units have a clear line to (none, if one will do);
	# the units are put back to two, as if the rest had been shaken off on the way.
	while cops.units.size() > 2:
		var u: Dictionary = cops.units.pop_back()
		for n in [u["node"]] + u["crew"]:
			if is_instance_valid(n):
				n.queue_free()
	await _wait(0.2)
	var away = null
	var fewest := 1000
	var space := me.get_world_3d().direct_space_state
	var refused := {"near": 0, "far": 0, "height": 0}
	for p in main.city.road_points_near(home, 330.0):
		var d: float = (p as Vector3).distance_to(home)
		if d < 150.0 or d > 320.0 or absf(main.ground(p).y - home.y) > 40.0:
			refused["near" if d < 150.0 else ("far" if d > 320.0 else "height")] += 1
			continue
		var seeing := 0
		for u in cops.units:
			for n in [u["node"]] + u["crew"]:
				if is_instance_valid(n):
					var q := PhysicsRayQueryParameters3D.create((n as Node3D).global_position + Vector3.UP * 1.4, main.ground(p) + Vector3.UP, 0xFFFFFFFF)
					if space.intersect_ray(q).is_empty() and (n as Node3D).global_position.distance_to(p) <= float(cops.response.get("sight", 70.0)):
						seeing += 1
		if seeing < fewest:
			fewest = seeing
			away = p
		if seeing == 0:
			break
	if away == null:
		# (Stanehollow: of 32 road points within 330 m of the cross, 23 are within 150 m and 8 lie more
		# than 40 m above or below it. No place to hide on a road there: said, not judged.)
		print("WANTED skipped: W3 no road point 150 to 320 m off within 40 m of the player's height (refused: %s)" % [refused])
		return
	print("WANTED W3 the place: %.0f m off, %d of the units' eyes within sight reach with a clear line to it" % [(away as Vector3).distance_to(home), fewest])
	var spot: Vector3 = main.ground(away) + Vector3.UP
	me.global_position = spot
	var began := _now()
	var near := INF
	var found := INF
	while _now() - began < 40.0:
		cops.heat[1] = float(steps[2]) + 0.5
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		if me.global_position.distance_to(spot) > 3.0:
			me.global_position = spot
		await _wait(0.25)
		for u in cops.units:
			if u["target"] != 1:
				continue
			for n in [u["node"]] + u["crew"]:
				if is_instance_valid(n):
					near = minf(near, (n as Node3D).global_position.distance_to(spot))
		if near <= 60.0:
			found = _now() - began
			break
	_say(found <= 40.0 and fewest == 0, "W3 at three, put %.0f m off out of their sight: a unit within 60 m of them again after %.1f s (nearest %.0f m)" % [spot.distance_to(home), found, near])
	me.global_position = home + Vector3.UP


func _fall(steps: Array) -> void:
	_clear()
	var every_was = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0
	cops.heat[1] = float(steps[3]) - 0.01
	cops._last_crime[1] = cops._now() - 100.0
	cops.arrest.erase(1)
	cops.seen.erase(1)            # (judged each half second: not left over from the units just cleared)
	var order: Array = []
	var lost_all := true
	var began := _now()
	var at := {}
	while cops.heat.has(1) and _now() - began < 60.0:
		cops._last_unit[1] = cops._now() + 100000.0
		await get_tree().physics_frame
		var lv: int = int(Net.shared.get("heat", {}).get(1, 0))
		if _now() - began < 0.6:
			continue                  # (the share goes out each half second: what it held before)
		if order.is_empty() or order[-1] != lv:
			order.append(lv)
			at[lv] = _now() - began
		if cops.heat.has(1) and not bool(cops.lost.get(1, false)) and _now() - began > 0.6:     # (after the first judgement)
			if lost_all:
				print("WANTED W4 seen at %.2f s: heat %.2f, units %d, seen %s, last crime %.1f s ago" % [_now() - began, float(cops.heat[1]), cops.units.size(), cops.seen.get(1, false), cops._now() - float(cops._last_crime.get(1, 0.0))])
			lost_all = false
	await _wait(1.0)
	var lv_end: int = int(Net.shared.get("heat", {}).get(1, 0))
	if order.is_empty() or order[-1] != lv_end:
		order.append(lv_end)
	var took := _now() - began - 1.0
	print("WANTED W4 the shared level reached each step at %s s" % [at])
	# (and below one, the last of the heat, unseen on the screen, at "cool": 1 / cool seconds more)
	var tail := float(steps[0]) / (float(cops.response["cool"]) * maxf(1.0, float(steps[0])))
	var expect: float = cops.lose_time(3) + cops.lose_time(2) + cops.lose_time(1) + tail
	cops.response["reinforce_every"] = every_was
	cops._last_unit.erase(1)
	_say(order == [3, 2, 1, 0] and lost_all and absf(took - expect) <= maxf(2.0, expect * 0.2),
		"W4 the fall out of sight: levels %s, out of sight all the way %s, in %.1f s (lose_seconds 3+2+1 and %.1f s below one: %.0f s)" % [order, lost_all, took, tail, expect])


# ---------------------------------------------------------------- the guest

func _guest() -> void:
	var seen: Array = []       # the wanted line's texts, in order, as they changed
	var sirens := 0
	var sirens_near := 0
	var began := _now()
	var cops_here: Node = Hooks.get_node_or_null("base_police")
	var lost_words: String = str(cops_here.response.get("lost_words", "")) if cops_here != null else ""
	while _now() - began < 200.0:
		await _wait(0.1)
		var line = main._status_lines.get("wanted")
		var text: String = line.text if line != null and line.visible else ""
		if seen.is_empty() or seen[-1] != text:
			seen.append(text)
			print("WANTED guest the wanted line: '%s' (%.1f s)" % [text, _now() - began])
		var n := 0
		var n_near := 0
		for v in get_tree().get_nodes_in_group("vehicles"):
			if is_instance_valid(v) and v.get("siren") == true:
				n += 1
				if (v as Node3D).global_position.distance_to(me.global_position) < 200.0:
					n_near += 1
		sirens = maxi(sirens, n)
		sirens_near = maxi(sirens_near, n_near)
		if sirens_near >= 3 and seen.size() >= 4 and seen[-1] == "":
			break
		if not multiplayer.has_multiplayer_peer() or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
	var fresh := seen.find("WANTED 3 / 7")
	var lost_at := -1
	for i in seen.size():
		if i > fresh and fresh >= 0 and lost_words != "" and str(seen[i]).begins_with("WANTED 3 / 7") and str(seen[i]).contains(lost_words):
			lost_at = i
			break
	var levels: Array = []
	for t in seen:
		var s := str(t)
		var lv := int(s.get_slice("/", 0).get_slice(" ", 1)) if s.begins_with("WANTED") else 0
		if levels.is_empty() or levels[-1] != lv:
			levels.append(lv)
	var down := levels.slice(levels.find(3)) if levels.has(3) else []
	_say(fresh >= 0, "G1 guest: the wanted line read 'WANTED 3 / 7' while the heat was fresh (%s)" % [seen])
	_say(lost_at >= 0, "G2 guest: then it said the police had lost them ('%s')" % lost_words)
	_say(down.size() >= 4 and down.slice(0, 4) == [3, 2, 1, 0], "G3 guest: it went down 3, 2, 1 and away (%s)" % [levels])
	_say(sirens_near >= 3, "G4 guest: police vehicles with sirens going seen within 200 m during the host's ladder: %d at once (%d anywhere)" % [sirens_near, sirens])
	print("WANTED guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


# ---------------------------------------------------------------- helpers

func _clear() -> void:
	for u in cops.units:
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
	cops.units.clear()
	for s in cops.strays:
		if is_instance_valid(s[0]):
			s[0].queue_free()
	cops.strays.clear()


func _say(ok: bool, what: String) -> void:
	print("WANTED %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
