extends "res://tools/oxgate_freight_row.gd"
## Check the substation and Viaduct Street, including the switch house's flush door
## and the open half of the gate. The freight row supplies the capsule and driving tests.
const WAYS := "res://tools/oxgate_substation_routes.json"
var finished := false


func _say(ok: bool, what: String) -> void:
	print("OXGATE_SUBSTATION_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	# The city prints its bake statistics on exit. Leave the tree after it.
	main.move_child(self, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WAYS))
	var city: Node = main.city
	for nm: String in plan["squares"]:
		var at: Array = plan["squares"][nm]
		var k := Vector2i(at[0], at[1])
		var id := str(city.cells.get(k, {}).get("block_id", ""))
		_say(id == "base:" + nm, "F0 %s at %s, found %s" % [nm, k, id])
	var west := Vector2i(-74, 88)
	var east := Vector2i(-72, 88)
	var road: Array = city.ways.list.filter(func(w): return w["name"] == "oxgate_viaduct_street")
	_say(road.size() == 1 and road[0]["keys"] == [west, Vector2i(-73, 88), east]
		and road[0]["median"] == 0 and road[0]["lanes"] == 2 and city.roads.get(east, []).has(Vector2i(-71, 88))
		and city.roads.get(east, []).has(Vector2i(-72, 89)), "Viaduct Street joins Sixth and continues east")
	if failed == 0:
		await _exercise(plan)
	finished = true
	await main.quit_quietly(0 if failed == 0 else 1)


func _exit_tree() -> void:
	print("OXGATE_SUBSTATION_GAME: %s" % ("PASS" if finished and failed == 0 else "FAIL"))


func _exercise(plan: Dictionary) -> void:
	var city: Node = main.city
	for x in range(-7449, -7250):
		for z in [8741, 8759]:
			if city.ways.paved_at(x, z).get("part") != "pavement":
				_say(false, "missing sidewalk at %d, %d" % [x, z])
	if broke == "post":
		_block(Transform3D(Basis.IDENTITY, _land(-7378.4, 8740) + Vector3.UP), Vector3(0.3, 2, 0.3))
	if broke == "lane":
		_block(Transform3D(Basis.IDENTITY, _land(-7350, 8750) + Vector3.UP), Vector3(2, 2, 12))
	await _walk_all(plan)
	var low := INF
	var high := -INF
	for x in [-7429, -7400, -7371]:
		for z in [8691, 8715, 8738]:
			var y := _land(x, z).y
			low = minf(low, y)
			high = maxf(high, y)
	_say(high - low < 0.05, "level ground under the yard and switch house, %.3f m rise" % [high - low])
	main.apply_light(23.0)
	await get_tree().process_frame
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		var root: Node = city.cells[k].get("root")
		if root == null:
			_say(false, "missing square at 23:00: " + nm)
			continue
		var lamps := root.find_children("*", "OmniLight3D", true, false).filter(func(l): return l.is_in_group("street_lights"))
		var lit := lamps.filter(func(l): return l.visible and l.light_energy > 0)
		_say(city.lamps_lit and lit.size() == plan["lamps"][nm], "23:00 %s, %d lamps lit" % [nm, lit.size()])
	for model in ["oxgate_substation_painted", "oxgate_substation_painted_far"]:
		var windows: Dictionary = NightGlass.painted(model).get("lit", {})
		var count := 0
		for id in windows.get("windows", []).size():
			if NightGlass.window_lit(id, Vector3(-7400, 0, 8714.5), windows["share"], 1.0):
				count += 1
		_say(count > 0, "23:00 %s, %d windows selected" % [model, count])
	for nm: String in plan["trucks"]:
		await _truck(nm, plan["trucks"][nm], plan["paving"])
