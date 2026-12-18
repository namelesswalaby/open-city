extends Node
## Development tool: where a player wakes after an arrest and after a death (item 607,
## mods/base/scripts/wake_places.gd, mods/base/wake/places.json).
##     -- --host --wakeplaces            (break: add --wake-break=off; must FAIL)
## The map's police station and hospital are found from its squares. Asked where player 1
## comes back after a bust, the answer is outside the police station (within 70 m of its
## square's middle, and by the street, not in the building's middle); after a death, with no
## home, outside the hospital; both on the ground. Ends with WAKEPLACES: PASS or FAIL.

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	var me: Node3D = main.local_player()
	var wake: Node = Hooks.get_node_or_null("base_wake_places")
	var station = _square("base:police_station")
	var hospital = _square("base:hospital")
	_say(station is Vector2i and hospital is Vector2i, "the map has a police station (%s) and a hospital (%s)" % [station, hospital])
	if not (station is Vector2i and hospital is Vector2i):
		_end()
		return
	_say(main._home_wake(1) == null, "player 1 has no home (so a death wakes them at the hospital)")
	var spawn: Array = main.map.get("spawn", [0, 1, 6])
	print("WAKEPLACES the map's spawn %s, the player at %s" % [spawn, me.global_position])
	var busted: Vector3 = main.come_back_at(1, "busted")
	_near(busted, station, "after an arrest the player wakes outside the police station")
	var died: Vector3 = main.come_back_at(1, "died")
	_near(died, hospital, "after a death, with no home, they wake outside the hospital")
	var joined: Vector3 = main.come_back_at(1, "join")
	var spot := Vector3(float(spawn[0]), 0.0, float(spawn[2]))
	_say(Vector2(joined.x - spot.x, joined.z - spot.z).length() < 4.0, "joining is unchanged: the map's spawn (%.1f m from it)" % Vector2(joined.x - spot.x, joined.z - spot.z).length())
	if wake != null:
		print("WAKEPLACES the last answer: %s" % [wake.last])
	_end()


func _near(at: Vector3, k: Vector2i, what: String) -> void:
	var middle := Vector2(k.x * main.city.cell_size, k.y * main.city.cell_size)
	var d := Vector2(at.x, at.z).distance_to(middle)
	var ground_y: float = main.ground(Vector3(at.x, 0.0, at.z)).y
	_say(d < 70.0 and d > 15.0 and absf(at.y - ground_y) < 2.5, "%s: %.1f m from its square's middle, %.1f m above the ground there (%s)" % [what, d, at.y - ground_y, at])


## The square of block `id` nearest the player (a map may have more than one station).
func _square(id: String) -> Variant:
	var me: Node3D = main.local_player()
	var best = null
	var best_d := INF
	for k: Vector2i in main.city.cells:
		if str(main.city.cells[k].get("block_id", "")) == id:
			var d := Vector2(k.x * main.city.cell_size - me.global_position.x, k.y * main.city.cell_size - me.global_position.z).length()
			if d < best_d:
				best_d = d
				best = k
	return best


func _end() -> void:
	print("WAKEPLACES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("WAKEPLACES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
