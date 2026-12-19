extends Node
## Development tool (item 640): taking a parked car is a crime if somebody sees it.
##     -- --host --parkedtheft
## A parked sedan with nobody near: no heat. The same with a pedestrian watching: heat 1. A parked police
## car with a pedestrian watching: at least two stars' heat (level 2). A car the player spawned: none.
## Prints PARKEDTHEFT: PASS or FAIL.
var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:police", 0 if OS.get_cmdline_user_args().has("--parkedtheft-break=police") else 1)   # (the break: police off, the check must FAIL)
	var cops: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	await _wait(1.0)
	var res := {}
	res["alone"] = await _take(cops, me, "base:sedan", false, false)
	res["seen"] = await _take(cops, me, "base:sedan", true, false)
	res["cop"] = await _take(cops, me, "base:police_car", true, false)
	res["own"] = await _take(cops, me, "base:sedan", true, true)
	_say(res["alone"] == 0.0, "nobody near: no heat (%s)" % str(res["alone"]))
	_say(res["seen"] >= 1.0, "a pedestrian watching a parked car taken: heat (%s)" % str(res["seen"]))
	_say(res["cop"] >= 2.0, "a police car taken in view: heat at least 2 (%s)" % str(res["cop"]))
	_say(res["own"] == 0.0, "a car the player spawned: no heat (%s)" % str(res["own"]))
	print("PARKEDTHEFT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _take(cops: Node, me: Node3D, id: String, witness: bool, own: bool) -> float:
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	cops.heat.erase(1)
	cops._crime_at.clear()
	var at: Vector3 = main.ground(me.global_position + Vector3(0, 0, 8))
	var car: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	if own:
		car.set_meta("spawned_by", 1)
	var w: Node3D = null
	if witness:
		w = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), main.ground(at + Vector3(5, 0, 0))), "transient": true, "fighter": false})
	await _wait(1.5)
	me.global_position = at + Vector3(0, 1.5, -2.5)
	await _wait(0.3)
	car.request_enter()
	await _wait(0.5)
	var heat := float(cops.heat.get(1, 0.0))
	if is_instance_valid(car):
		car.driver_id = 0
		car.queue_free()
	if w != null and is_instance_valid(w):
		w.queue_free()
	return heat


func _say(ok: bool, what: String) -> void:
	print("PARKEDTHEFT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
