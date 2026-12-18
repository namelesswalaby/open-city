extends Node
## Check: city.surface() for a square whose heights grid is not built yet (_surface_direct, its three
## corners worked out alone) gives what the built grid gives. 3,000 points in squares near the spawn
## whose grids are built, each asked both ways. Headless:
##     godot --headless --path . -- --host --surfacedirect --map=base:region
## Ends SURFACEDIRECT: PASS or FAIL. --surfacedirect-break moves the shortcut's grid half a cell over:
## it must FAIL.
const WANT := 3000
const LIMIT := 0.002            # metres: a float's rounding, nothing more
var main: Node


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.city == null or main.local_player() == null:
		await get_tree().physics_frame
	var city = main.city
	for i in 240:
		await get_tree().physics_frame
		if city.idle():
			break
	var broken := "--surfacedirect-break" in OS.get_cmdline_user_args()
	var squares := []
	for k in city.cells.keys():
		var cell = city.cell_at(k)
		if cell is Dictionary and cell.has("heights"):
			squares.append(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = 18
	var worst := 0.0
	var worst_at := Vector2.ZERO
	var asked := 0
	if not squares.is_empty():
		for n in WANT:
			var k: Vector2i = squares[rng.randi() % squares.size()]
			var x: float = k.x * city.cell_size + rng.randf_range(-0.5, 0.5) * city.cell_size
			var z: float = k.y * city.cell_size + rng.randf_range(-0.5, 0.5) * city.cell_size
			var grid: float = city.surface(x, z)
			var direct: float = city._surface_direct(k, x + (city.STEP * 0.5 if broken else 0.0), z)
			var off := absf(grid - direct)
			if off > worst:
				worst = off
				worst_at = Vector2(x, z)
			asked += 1
	var ok := asked == WANT and worst < LIMIT
	print("SURFACEDIRECT %d points in %d built squares; worst difference %.5f m at (%.1f, %.1f)" % [asked, squares.size(), worst, worst_at.x, worst_at.y])
	print("SURFACEDIRECT: ", "PASS" if ok else "FAIL")
	main.quit_quietly()
