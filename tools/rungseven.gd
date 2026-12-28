extends Node
## Check: rung seven, the Stewardship, has no arrest and never cools (item 484;
## mods/base/scripts/police.gd, "no_arrest_from" and "never_cools_from" in mods/base/police/response.json).
##     host:  -- --host --rungseven --port=N
##     guest: -- --join=127.0.0.1 --rungseven --port=N      (started within 30 s of the host)
## With a guest, first: the guest is put at rung seven with an officer standing at its side, then left
## alone out of everybody's sight past the grace.
##   G1 (guest) its own line said WANTED 7 the whole time, never "out of sight";   (=cool must FAIL)
##   G2 (guest) no "has hold of you" was ever shown on its screen.                  (=arrest must FAIL)
##   G3 (guest) the ordinary escape and arrest hint is off at seven (item 593).
## Then the host, alone (its controls first, to show the set-up can catch what it looks for):
##   R1 at rung six an officer at the player's side makes the arrest (the control);
##   R2 a hold part-built at six is cleared on reaching seven;                       (=arrest)
##   R3 at rung seven the same officer for twice arrest_time: no hold, no bust, nothing shared;  (=arrest)
##   R4 at rung six, out of sight past the grace, the heat falls and "out of sight" is shared (the control);
##   R5 at rung seven, out of sight as long, the heat holds and nobody is "out of sight";       (=cool)
##   R6 it ends on the player's death: the heat is gone.
## Made faults: --rungseven-break=arrest, =cool. Ends with RUNGSEVEN: PASS or FAIL (host), RUNGSEVEN guest: PASS or FAIL.

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var busted := 0


func run(m: Node) -> void:
	main = m
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _host() -> void:
	Hooks.on("player_busted", func(_info): busted += 1)
	await _wait(1.0)
	var r: Dictionary = cops.response
	var steps: Array = r["level_at"]
	_say(int(r.get("no_arrest_from", 0)) == steps.size() and int(r.get("never_cools_from", 0)) == steps.size(),
		"the police's settings say from which rung: no_arrest_from %s, never_cools_from %s (rungs %d)" % [r.get("no_arrest_from"), r.get("never_cools_from"), steps.size()])
	var seven_name := str((r.get("ladder", []) as Array)[steps.size() - 1].get("name", "")) if r.has("ladder") and (r["ladder"] as Array).size() >= steps.size() else ""
	_say(seven_name == "the Planetary Police", "R0 rung seven is named \"%s\" (item 627: the Planetary Police)" % seven_name)
	r["reinforce_every"] = 100000.0
	r["shoot_level"] = 99            # (the officer beside them holds fire: a death would end it early)
	r["shoot_armed_level"] = 99
	cops.air_off = true              # (no helicopter, item 623: from rung four it keeps them seen, and R4 is about nobody seeing them; tools/pursuit.gd tests it)
	var six := float(steps[5]) + 1.0
	var seven := float(steps[6]) + 1.0

	# --- a guest, if one comes ---
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	if guest != null:
		var gid := int(guest.peer_id)
		await _wait(4.0)
		_wanted(gid, seven)
		var o := _officer(guest)
		var most := 0.0
		var began := _now()
		while _now() - began < float(r["arrest_time"]) * 2.0:
			_beside(o, guest)
			most = maxf(most, float(cops.arrest.get(gid, 0.0)))
			await get_tree().physics_frame
		_drop_units()
		await _wait(cops.GRACE + 3.0)
		print("RUNGSEVEN guest %d: hold at most %.2f s, heat %.1f, rung %d, lost %s, busts %d" % [gid, most, float(cops.heat.get(gid, 0.0)), cops.level_of(gid), cops.lost.get(gid), busted])
		cops._forget(gid)
		await _wait(3.0)
	else:
		print("RUNGSEVEN no guest came (the guest's verdicts are not run)")
	busted = 0

	# --- R1: the control, rung six ---
	_wanted(1, six)
	var o1 := _officer(me)
	var t := await _stand(o1, float(r["arrest_time"]) * 3.0)
	_say(t["busts"] == 1, "R1 at rung six an officer at the side makes the arrest (busts %d, hold at most %.2f s)" % [t["busts"], t["most"]])
	_drop_units()
	await _wait(1.0)
	cops.trial = {}

	# --- R2: a part-built hold at six, then seven ---
	_wanted(1, six)
	cops.arrest[1] = float(r["arrest_time"]) * 0.7
	cops.heat[1] = seven
	await get_tree().physics_frame
	await get_tree().physics_frame
	_say(float(cops.arrest.get(1, 0.0)) == 0.0, "R2 a hold 70%% built at six is cleared on reaching seven (%.2f s left, want 0)" % float(cops.arrest.get(1, 0.0)))

	# --- R3: rung seven, the officer at the side ---
	busted = 0
	_wanted(1, seven)
	var o2 := _officer(me)
	var shared := 0
	var began2 := _now()
	var most2 := 0.0
	while _now() - began2 < float(r["arrest_time"]) * 2.0:
		_beside(o2, me)
		cops.heat[1] = seven
		cops._last_unit[1] = cops._now() + 100000.0
		most2 = maxf(most2, float(cops.arrest.get(1, 0.0)))
		shared = maxi(shared, int(cops._arrest_sent.get(1, 0)))
		await get_tree().physics_frame
	var near := is_instance_valid(o2) and o2.global_position.distance_to(me.global_position) < float(r["arrest_reach"])
	_say(near and busted == 0 and most2 == 0.0 and shared == 0 and cops.level_of(1) == 7,
		"R3 at rung seven an officer at the side for %.1f s (near %s): busts %d, hold at most %.2f s, shared %d quarters, rung %d" % [float(r["arrest_time"]) * 2.0, near, busted, most2, shared, cops.level_of(1)])
	_drop_units()
	cops._forget(1)
	await _wait(1.0)

	# --- R4: the control, out of sight at six ---
	_wanted(1, six)
	var out := await _alone(cops.GRACE + 3.0)
	_say(preload("res://core/hints.gd").flags.get("wanted", false), "R4 normal wanted hint allowed below seven")
	_say(out["heat"] < six - 0.1 and out["lost"], "R4 at rung six, alone past the grace: heat %.2f from %.2f, out of sight shared %s" % [out["heat"], six, out["lost"]])
	cops._forget(1)
	await _wait(1.0)

	# --- R5: out of sight at seven ---
	_wanted(1, seven)
	out = await _alone(cops.GRACE + 3.0)
	_say(not preload("res://core/hints.gd").flags.get("wanted", false), "R5 ordinary escape and arrest hint off at seven")
	_say(out["heat"] >= seven - 0.001 and not out["lost"] and cops.level_of(1) == 7,
		"R5 at rung seven, alone past the grace: heat %.2f from %.2f, out of sight shared %s, rung %d" % [out["heat"], seven, out["lost"], cops.level_of(1)])

	# --- R6: death ends it ---
	Hooks.emit("player_killed", {"id": 1, "by": 0, "weapon": ""})
	await _wait(0.2)
	_say(not cops.heat.has(1), "R6 it ends on the player's death (heat left: %s)" % [cops.heat.get(1)])

	print("RUNGSEVEN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _wanted(peer: int, h: float) -> void:
	_drop_units()
	cops.heat[peer] = h
	cops._last_crime[peer] = cops._now()
	cops._last_unit[peer] = cops._now() + 100000.0
	cops.arrest.erase(peer)


## The officer kept at the player's side for `seconds`, at the heat it was given.
func _stand(o: Node3D, seconds: float) -> Dictionary:
	var start := busted
	var most := 0.0
	var began := _now()
	var h := float(cops.heat.get(1, 0.0))
	while _now() - began < seconds and busted == start:
		_beside(o, me)
		cops.heat[1] = h
		cops._last_unit[1] = cops._now() + 100000.0
		most = maxf(most, float(cops.arrest.get(1, 0.0)))
		await get_tree().physics_frame
	return {"busts": busted - start, "most": most}


## Nobody near for `seconds`, past the grace: the heat left and whether "out of sight" was shared.
func _alone(seconds: float) -> Dictionary:
	_drop_units()
	cops._last_crime[1] = cops._now()
	var lost_shared := false
	var began := _now()
	while _now() - began < seconds:
		cops._last_unit[1] = cops._now() + 100000.0
		_drop_units()
		lost_shared = lost_shared or cops._lost_sent.has(1)
		await get_tree().physics_frame
	return {"heat": float(cops.heat.get(1, 0.0)), "lost": lost_shared}


func _officer(p: Node3D) -> Node3D:
	var at: Vector3 = p.global_position + p.global_basis.x * 1.2
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), main.ground(at)), "transient": true, "fighter": true, "armed": true, "pick": 7})
	if o != null:
		o.set_meta("police_unit", true)
		o.hold_fire = true
		cops.units.append({"node": null, "target": int(p.peer_id), "row": cops.row_of(1), "crew_in": 0, "crew": [o], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
			"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": true})
	return o


func _beside(o: Node3D, p: Node3D) -> void:
	if is_instance_valid(o) and not o.dead:
		var at: Vector3 = p.global_position + p.global_basis.x * 1.2
		o.global_position = Vector3(at.x, p.global_position.y, at.z)
		o.linear_velocity = Vector3.ZERO


func _drop_units() -> void:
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


# ---------------------------------------------------------------- the guest

func _guest() -> void:
	var began := _now()
	while _now() - began < 60.0 and cops._own_level < 7:
		await _wait(0.1)
	var top_seen: bool = cops._own_level == 7
	var dropped := false
	var lost_seen := false
	var held_seen := ""
	var hint_seen := false
	var watch := _now()
	while _now() - watch < 3.0 + cops.GRACE + 2.0:
		if cops._own_level != 7:
			dropped = true
		lost_seen = lost_seen or cops._own_lost
		hint_seen = hint_seen or preload("res://core/hints.gd").flags.get("wanted", false)
		if cops._held != null and cops._held.text != "":
			held_seen = cops._held.text
		await get_tree().physics_frame
		if not multiplayer.has_multiplayer_peer() or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
	_say(top_seen and not dropped and not lost_seen, "G1 guest: its line said WANTED 7 throughout (reached %s, dropped %s), never out of sight (%s)" % [top_seen, dropped, lost_seen])
	_say(top_seen and held_seen == "", "G2 guest: no hold shown on its screen ('%s')" % held_seen)
	_say(top_seen and not hint_seen, "G3 guest: ordinary escape and arrest hint off throughout seven")
	await _wait(4.0)        # (still here while the host writes its line about this guest)
	print("RUNGSEVEN guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


# ---------------------------------------------------------------- helpers

func _say(ok: bool, what: String) -> void:
	print("RUNGSEVEN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
