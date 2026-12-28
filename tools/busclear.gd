extends Node
## Check: rung seven's clear-out and the bus service (0.718's downtown slowdown; Windows 438).
##     -- --solo --map=base:region --busclear        (headless is enough: about two minutes)
## The clear-out (mods/base/scripts/police.gd `_contain`) takes unseen traffic off within its
## radius. A bus is traffic with people inside it (mods/base/scripts/buses.gd): it must go with its
## riders, and the service must not put a new one inside the clear-out.
##   C0 control: a bus is on its route near the player before the heat;
##   C1 control: the clear-out ran (people or traffic taken off) and the squad came (pursuit kept);
##   B1 no orphaned rider: every live person aboard a bus is in that bus's riders;
##   B2 no churn: at most 3 buses sent while the clear-out stands;
##   B3 no growth: people alive grew by at most 40 over the 60 s (squad 6, heavies 2, margin);
##   B4 after the heat ends: no squad member and no orphan left 40 s later.
##   B5 a bus that goes by some other hand than the service's takes its riders with it.   (--bus-break=riders must FAIL)
## Fails on 2d2a3f71 (B1, B2, B3). Ends with BUSCLEAR: PASS or FAIL.

var main: Node
var cops: Node
var amb: Node
var bus: Node
var me: Node3D
var failed := 0
const AT := Vector3(-36.8, 8.0, -221.2)     # Avenue Square, on the town line's streets


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	amb = Hooks.get_node_or_null("base_ambient")
	bus = Hooks.get_node_or_null("base_buses")
	if main.debug_menu != null:
		main.debug_menu.god[1] = true
	await _wait(3.0)
	me.global_position = main.ground(Vector3(AT.x, 0.5, AT.z)) + Vector3.UP
	var waited := 0.0
	while waited < 60.0 and _near_buses() == 0:
		await _wait(1.0)
		waited += 1.0
	_say(_near_buses() > 0, "C0 a bus is on its route within 150 m before the heat (waited %.0f s)" % waited)
	var alive0 := _alive()
	var sent0 := int(bus.stats.get("buses_sent", 0))
	cops.heat[1] = float(cops.response["level_at"][6]) + 1.0
	cops._last_crime[1] = cops._now()
	var worst_orphans := 0
	for i in 60:
		await _wait(1.0)
		worst_orphans = maxi(worst_orphans, _orphans())
	var st: Dictionary = cops.stats
	var cleared := int(st.get("cleared_people", 0)) + int(st.get("cleared_cars", 0)) + int(st.get("cleared_buses", 0))
	_say(cleared > 0 and int(st.get("squad_put", 0)) >= 4, "C1 the clear-out ran (%d taken off) and the squad came (%d put down)" % [cleared, int(st.get("squad_put", 0))])
	_say(worst_orphans == 0, "B1 no orphaned bus rider (most at once: %d)" % worst_orphans)
	var sent := int(bus.stats.get("buses_sent", 0)) - sent0
	_say(sent <= 3, "B2 buses sent while the clear-out stood: %d (at most 3)" % sent)
	var grew := _alive() - alive0
	_say(grew <= 40, "B3 people alive grew by %d in 60 s (at most 40)" % grew)
	cops.heat[1] = 0.0
	await _wait(40.0)
	var left := 0
	for sq in cops._squad.values():
		left += (sq.get("members", []) as Array).size()
	_say(left == 0 and _orphans() == 0, "B4 40 s after the heat: %d squad members, %d orphaned riders" % [left, _orphans()])
	await _bus_gone()
	print("BUSCLEAR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## B5: a bus on its route is freed from under the service, as anything that removes a vehicle does (not by
## the service's own _take_away). Its riders are bodies of their own: a second later none may be left. If
## no bus has anyone aboard, one person is made and seated in it the service's own way (_seat) first.
func _bus_gone() -> void:
	var waited := 0.0
	while waited < 60.0 and _a_bus().is_empty():
		await _wait(1.0)
		waited += 1.0
	var c: Dictionary = _a_bus()
	if c.is_empty():
		_say(false, "B5 a bus was on its route to be removed (waited %.0f s)" % waited)
		return
	var v: Node3D = c["node"]
	if (c["riders"] as Array).is_empty():
		var made: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), v.global_position + Vector3.UP), "path": [v.global_position], "armed": false})
		await _wait(0.5)
		if is_instance_valid(made) and is_instance_valid(v) and bus.buses.has(c):
			bus._seat(c, made, 99)
	var aboard: Array = []
	for rd in c["riders"]:
		if is_instance_valid(rd["node"]):
			aboard.append(rd["node"])
	if aboard.is_empty() or not is_instance_valid(v):
		_say(false, "B5 the bus had somebody aboard before it was removed (%d)" % aboard.size())
		return
	v.queue_free()
	await _wait(1.0)
	var left := 0
	for n in aboard:
		if is_instance_valid(n) and not n.is_queued_for_deletion():
			left += 1
	_say(left == 0 and not bus.buses.has(c), "B5 a bus removed from under the service: of the %d aboard, %d are left behind; the service still lists it: %s" % [aboard.size(), left, bus.buses.has(c)])


## A bus the service has on a route, the one with most aboard ({} if none).
func _a_bus() -> Dictionary:
	var best := {}
	for c in bus.buses:
		if is_instance_valid(c["node"]) and (best.is_empty() or (c["riders"] as Array).size() > (best["riders"] as Array).size()):
			best = c
	return best


func _near_buses() -> int:
	var n := 0
	for c in bus.buses:
		if is_instance_valid(c["node"]) and (c["node"] as Node3D).global_position.distance_to(me.global_position) < 150.0:
			n += 1
	return n


func _alive() -> int:
	var n := 0
	for o in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(o) and not o.is_queued_for_deletion() and not o.dead:
			n += 1
	return n


func _orphans() -> int:
	var riding := {}
	for c in bus.buses:
		for rd in c.get("riders", []):
			if is_instance_valid(rd["node"]):
				riding[rd["node"].get_instance_id()] = true
	var n := 0
	for o in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(o) and not o.dead and str(o.get("aboard")).begins_with("bus") and not riding.has(o.get_instance_id()):
			n += 1
	return n


func _say(ok: bool, what: String) -> void:
	print("BUSCLEAR %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
