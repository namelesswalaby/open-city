extends Node
## Development tool, headless: a row of bays painted as stripes (core/blocks/paint.gd, `stripes`) is lines on the
## ground, and the two other readers of a block's paint take it so. On the garden centre's lot, Oxgate
## (mods/base/blocks/oxgate_east_garden.tscn, its row `Row1Bays`, written by tools/make_oxgate_east.py):
##   1. the block's paint holds one striped rectangle, with its period and line width, and the ground draws it
##      (core/square.gd: it is within the 40 the ground's shader takes);
##   2. the paper map (core/map_view.gd) does not fill it: inside the row, between its lines and on one, the map's
##      colour is the asphalt's under it, the same as on the asphalt beside the row;
##   3. a step inside the row (core/footsteps.gd), between its lines and on one, is on the asphalt's surface, not paint.
##     godot --headless --path . tools/bay_stripes.tscn -- --solo --map=base:region
## Ends with BAY_STRIPES: PASS or FAIL. Before the two readers were mended (292a6db2f, amended) 2 and 3 FAIL: the map
## fills the whole row in line colour and a step anywhere in it is on paint.

const Footsteps := preload("res://core/footsteps.gd")
const CELL := Vector2i(-41, 80)
const ROW := Vector2(30.0, -24.0)          # the row's middle, in the square's own metres
const BESIDE := Vector2(10.0, -33.0)       # on the lot's asphalt, outside any row

var main: Node
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("BAY_STRIPES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	var t := 0.0
	while (not main.in_game or main.local_player() == null) and t < 120.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var city: Node = main.city
	var cell = city.cells.get(CELL)
	if cell == null:
		_say(false, "no square at %s on this map (run it with --map=base:region)" % CELL)
		_end()
		return
	var paint: Array = cell["block"].get("paint", [])
	var striped := paint.filter(func(s): return s is Dictionary and s.has("stripes"))
	_say(striped.size() == 1 and paint.size() <= 40, "the garden's paint: %d rectangles, %d of them stripes %s" % [paint.size(), striped.size(), str(striped[0]["stripes"]) if striped.size() > 0 else ""])
	var o := Vector2(CELL.x * city.cell_size, CELL.y * city.cell_size)
	var between := o + ROW + Vector2(1.35, -2.7)        # in the middle of a bay
	var on_line := o + ROW + Vector2(2.7, -2.7)         # on a divider
	var beside := o + BESIDE
	var mv = main.map_view
	var want: Color = mv.colour_at(beside.x, beside.y)
	for q in [["between its lines", between], ["on a line", on_line]]:
		var got: Color = mv.colour_at(q[1].x, q[1].y)
		_say(got.is_equal_approx(want) or (Vector3(got.r, got.g, got.b) - Vector3(want.r, want.g, want.b)).length() < 0.02,
			"the paper map %s: %s, the asphalt beside the row %s" % [q[0], got.to_html(false), want.to_html(false)])
	var ground := Footsteps.ground_at(main, beside.x, beside.y)
	for q in [["between its lines", between], ["on a line", on_line]]:
		var step := Footsteps.ground_at(main, q[1].x, q[1].y)
		_say(step == ground, "a step %s is on '%s', the asphalt beside the row is '%s'" % [q[0], step, ground])
	_end()


func _end() -> void:
	print("BAY_STRIPES: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)     # (it quit 0 on a FAIL too: Gemini's read of e2f95b80d)
