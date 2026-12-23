extends Node
## Check (item 839): a block's "lamps_out" leaves out the named ring posts of its street lamps, by
## position, turned with the cell ("turn"), and an unknown name is reported once by the block's name.
## `--host --lampsout`; `--lampsout-break` names nothing (the check must FAIL). Ends with LAMPSOUT: PASS or FAIL.

const NAMES := {"n": Vector2(0, -1), "e": Vector2(1, 0), "s": Vector2(0, 1), "w": Vector2(-1, 0), "ne": Vector2(1, -1), "se": Vector2(1, 1), "sw": Vector2(-1, 1), "nw": Vector2(-1, -1)}

var fails: Array = []
var compared := 0                       # finished pair comparisons; six wanted (3 pairs x 2 turns)

func run(m: Node) -> void:
	while not m.in_game or m.local_player() == null:
		await get_tree().physics_frame
	var city: Node3D = m.city
	var broken: bool = OS.get_cmdline_user_args().has("--lampsout-break")
	city.keep_off_ways = false          # so only the block's own word takes a post away
	var seen := {0: false, 1: false}
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cell_at(k)
		var turn := posmod(int(cell.get("turn", 0)), 4)
		if turn > 1 or seen[turn] or not cell["block"].get("pavement_ring", true):
			continue
		_try(city, k, cell, turn, broken)
		seen[turn] = true
		if seen[0] and seen[1]:
			break
	if not seen[0] or not seen[1]:
		fails.append("no plain and turned cell with a pavement ring found (%s)" % seen)
	if compared != 6:
		fails.append("%d finished comparisons, not 6" % compared)
	print("LAMPSOUT: ", "PASS" if fails.is_empty() else "FAIL (%d): %s" % [fails.size(), "; ".join(fails)])
	get_tree().quit(0 if fails.is_empty() else 1)

func _try(city: Node3D, k: Vector2i, cell: Dictionary, turn: int, broken: bool) -> void:
	var original: Dictionary = cell["block"]
	var block: Dictionary = original.duplicate(true)
	block["name"] = "lampsout_test_%d" % turn
	block.erase("lamps_out")
	cell["block"] = block
	var r: float = city.cell_size * 0.5 - city.ROAD_HALF - 0.4
	var all: Array = city.lamp_spots(k)[0]
	if all.size() != 8:
		fails.append("turn %d: %d posts before naming, not 8" % [turn, all.size()])
	for pair in [["n", "s"], ["e", "w"], ["se", "x_nowhere"]]:
		block["lamps_out"] = [] if broken else pair
		var got: Array = city.lamp_spots(k)[0]
		var gone: Array = []
		for t in pair:
			if NAMES.has(t):
				var d: Vector2 = NAMES[t]
				for i in turn:
					d = Vector2(-d.y, d.x)         # a quarter turn takes north to east
				gone.append(d * r)
		var want := 8 - gone.size()
		if got.size() != want:
			fails.append("turn %d %s: %d posts, wanted %d" % [turn, pair, got.size(), want])
			continue
		for xf: Transform3D in got:
			for g: Vector2 in gone:
				if Vector2(xf.origin.x, xf.origin.z).distance_to(g) < 0.1:
					fails.append("turn %d %s: a post still stands at %s" % [turn, pair, g])
		for xf: Transform3D in all:               # the rest stay, to the position
			var o := Vector2(xf.origin.x, xf.origin.z)
			if gone.any(func(g: Vector2): return o.distance_to(g) < 0.1):
				continue
			if not got.any(func(y: Transform3D): return Vector2(y.origin.x, y.origin.z).distance_to(o) < 0.1):
				fails.append("turn %d %s: the post at %s went too" % [turn, pair, o])
		compared += 1                             # counted only after every assertion for the pair ran
	var told := 0
	for key in city._lamps_out_told:
		if str(key).begins_with(str(block["name"]) + "|x_nowhere"):
			told += 1
	if not broken and told != 1:
		fails.append("turn %d: unknown name reported %d times, not once" % [turn, told])
	cell["block"] = original
