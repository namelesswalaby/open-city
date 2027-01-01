extends Node
## Check: a near tile of the forest round the map (mods/base/ways/edge_forest.gd) is planted in little enough time
## that nobody sees it, and each of its trunks is solid where it stands.
##     godot --headless --path . tools/forest_plant.tscn -- --solo --map=base:region
## Four tiles south-west of Oxgate are planted again with the game's own code, three times each; the quickest of the three
## is held to MOST (a busy machine is slow now and then, never three times over). --plant-break puts the trunks into a body
## that is already in the world, as it was, and must FAIL. Ends with FOREST_PLANT: PASS or FAIL.

const MOST := 25.0              # milliseconds for one tile, about 560 trees (the PC: 10 as it is, 65 as it was)
const TILES := [Vector2i(5, 100), Vector2i(6, 101), Vector2i(4, 100), Vector2i(4, 101)]

var main: Node
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("FOREST_PLANT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var forest: Node = main.find_child("EdgeForest", true, false)
	if forest == null:
		_say(false, "no EdgeForest in the game")
		return _end()
	forest.city.plant_old_order = "--plant-break" in OS.get_cmdline_user_args()
	main.local_player().global_position = main.ground(Vector3(-7950, 0, 9500)) + Vector3.UP * 0.5
	await get_tree().create_timer(6.0).timeout
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	for k: Vector2i in TILES:
		var quickest := INF
		var trees := 0
		var solid := 0
		for again in 3:
			forest._drop(k)
			await get_tree().physics_frame
			await get_tree().physics_frame
			var began := Time.get_ticks_usec()
			var tile: Node3D = forest._tile(k, 2)
			quickest = minf(quickest, (Time.get_ticks_usec() - began) / 1000.0)
			forest.live[k] = tile
			forest.detail[k] = 2
			if tile == null:
				continue
			await get_tree().physics_frame
			await get_tree().physics_frame
			trees = 0
			solid = 0
			for body: Node in tile.find_children("Trees*", "StaticBody3D", true, false):
				for c: Node in body.get_children():
					if not c is CollisionShape3D:
						continue
					trees += 1
					var p: Vector3 = c.global_position
					var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0.6, 0, 0), p))
					solid += int(hit.get("collider") == body)
		_say(trees > 300, "tile %s has %d trees" % [k, trees])
		_say(solid >= trees - trees / 50, "%d of its %d trunks stop a ray" % [solid, trees])      # (two trunks may stand within 0.6 m)
		_say(quickest <= MOST, "planted in %.1f ms (%.0f at most)" % [quickest, MOST])
	_end()


func _end() -> void:
	print("FOREST_PLANT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly(0 if failed == 0 else 1)
