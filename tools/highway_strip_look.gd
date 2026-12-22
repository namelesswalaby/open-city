extends SceneTree
## Development tool, headless (item 787): the highway strip's road look, Option B, proved on its
## own, on a stretch and a crossroads this tool makes itself (no map way wears the look yet).
##     godot --headless --path . -s tools/highway_strip_look.gd [-- --highway-strip-break]
## Reads "highway_strip" from mods/base/ways/ways_look.json and core/ways.gd's own sums
## (paved_of, outside, paint_lines, junction_paint_of) and holds them to the limits below.
## --highway-strip-break puts back the old stop line (from the median's edge, 2.15 m), which
## must FAIL. Ends with HIGHWAY_STRIP_LOOK: PASS or FAIL.

var WAYS: GDScript      # core/ways.gd, loaded once the Mods autoload is in (preloading it fails to compile)

# The limits (Option B, Gemini's row 435).
const LANES := 4
const TURN_LANE := 4.3              # the flush shared turning lane, the way's "median"
const KERB_TO_KERB := 19.5          # 4 x 3.5 + 4.3 + 2 x 0.6
const SHOULDER := 0.6               # the gutters
const KERB_H := 0.15
const KERB_W := 0.3
const PAVEMENT := 4.0               # verge and walk together
const VERGE := 1.5
const OUTER := 14.05                # middle line to the walk's outer edge
const CORNER := 9.0
const LAMP_EVERY := 40.0
const YELLOW_INSETS := [-0.12, -0.36]   # solid, then dashed [3, 9]
const STOP_FROM := 0.35             # the stop line reaches across the turning lane to here
const MEDIAN_ROAD := 4.0            # a road whose look draws its median: its stop line stops there
const EPS := 0.01

var fails: Array = []


func _initialize() -> void:
	await process_frame
	WAYS = load("res://core/ways.gd")
	var ways = WAYS.new()
	var text := FileAccess.get_file_as_string("res://mods/base/ways/ways_look.json")
	var table = JSON.parse_string(text)
	if not table is Dictionary or not table.get("highway_strip") is Dictionary:
		print("HIGHWAY_STRIP_LOOK: FAIL (no highway_strip in ways_look.json)")
		quit(1)
		return
	ways._looks = {}
	for k in table:
		if not str(k).begins_with("_") and table[k] is Dictionary:
			ways._looks[str(k)] = table[k]
	var look: Dictionary = ways.look_of("highway_strip")

	# The stretch: a way of the kind, as setup() would make it.
	var width: float = LANES * WAYS.LANE + TURN_LANE
	var w := {"index": 0, "name": "test_strip", "kind": "highway_strip", "lanes": LANES, "median": TURN_LANE,
		"one_way": false, "width": width, "parking": 0.0}
	var paved: float = ways.paved_of(w)
	_near("kerb to kerb", paved * 2.0, KERB_TO_KERB)
	_near("shoulder", float(look.get("shoulder", -1.0)), SHOULDER)
	var kerb: Dictionary = look.get("kerb") if look.get("kerb") is Dictionary else {}
	_near("kerb height", float(kerb.get("height", -1.0)), KERB_H)
	_near("kerb width", float(kerb.get("width", -1.0)), KERB_W)
	_near("pavement", float(kerb.get("pavement", -1.0)), PAVEMENT)
	var verge: Dictionary = look.get("verge") if look.get("verge") is Dictionary else {}
	_near("verge", float(verge.get("width", -1.0)), VERGE)
	_near("walk", PAVEMENT - float(verge.get("width", 0.0)), PAVEMENT - VERGE)
	_near("outer edge", width * 0.5 + ways.outside("highway_strip"), OUTER)
	_near("corner radius", float(look.get("corner_radius", -1.0)), CORNER)
	if look.has("median_color"):
		fails.append("a median_color: the turning lane is painted, not a raised median")
	for e in look.get("pieces", []) + look.get("lamps", []):
		if e is Dictionary and str(e.get("where", "")) == "median":
			fails.append("a median piece (%s)" % str(e.get("id", e.get("model", "?"))))
	var lamps_ok := false
	for e in look.get("lamps", []):
		if e is Dictionary and str(e.get("where", "")) == "pavement" and absf(float(e.get("every", 0.0)) - LAMP_EVERY) < EPS and e.get("stagger", false):
			lamps_ok = true
	if not lamps_ok:
		fails.append("no pavement lamps staggered every %.0f m" % LAMP_EVERY)
	print("STRIP kerb_to_kerb=%.2f outer=%.2f verge=%.2f walk=%.2f corner=%.1f median_color=%s" % [
		paved * 2.0, width * 0.5 + ways.outside("highway_strip"), float(verge.get("width", 0.0)),
		PAVEMENT - float(verge.get("width", 0.0)), float(look.get("corner_radius", 0.0)), look.has("median_color")])

	# The paint on the stretch: the turning lane's two yellow lines a side, inside its edges.
	var piece := {"width": width, "median": TURN_LANE, "lanes": LANES, "one_way": false, "parking": 0.0}
	var yellow: Array = []
	var white_lanes := 0
	for paint in look.get("paint", []):
		if not paint is Dictionary:
			continue
		if str(paint.get("at", "")) == "inner":
			yellow.append(paint)
		elif str(paint.get("at", "")) == "lanes" and str(paint.get("color", "")).to_lower() == "#e8e6df" and paint.get("dash") is Array:
			white_lanes += WAYS.paint_lines(piece, paint).size()
	if white_lanes != 2:
		fails.append("white lane dashes: %d lines, not 2" % white_lanes)
	if yellow.size() != YELLOW_INSETS.size():
		fails.append("%d inner (yellow) lines, not %d" % [yellow.size(), YELLOW_INSETS.size()])
	else:
		for i in YELLOW_INSETS.size():
			var paint: Dictionary = yellow[i]
			_near("yellow %d inset" % i, float(paint.get("inset", 99.0)), YELLOW_INSETS[i])
			var dashed: bool = paint.get("dash") is Array
			if dashed != (i == 1):
				fails.append("yellow %d is %s" % [i, "dashed" if dashed else "solid"])
			var at: Array = WAYS.paint_lines(piece, paint)
			var wide := float(paint.get("width", 0.15))
			for c: float in at:
				if absf(c) + wide * 0.5 > TURN_LANE * 0.5 + EPS or absf(c) - wide * 0.5 < 0.0:
					fails.append("yellow %d at %.2f lies outside the turning lane" % [i, c])
			print("YELLOW %d at=%s dashed=%s" % [i, str(at), dashed])

	# The seam: a crossroads of the strip and of a road whose look draws its median.
	var stub := GDScript.new()
	stub.source_code = "extends Node\nfunc line_at(_a, _b) -> String:\n\treturn \"stop\"\n"
	stub.reload()
	var city := Node.new()
	city.set_script(stub)
	ways.city = city
	var m_width: float = 3 * WAYS.LANE * 2 + MEDIAN_ROAD
	ways.list = [w, {"index": 1, "name": "test_motorway", "kind": "motorway", "lanes": 6, "median": MEDIAN_ROAD,
		"one_way": false, "width": m_width, "parking": 0.0}]
	var strip_from := _stop_from(ways, 0, "highway_strip", TURN_LANE, paved)
	var median_from := _stop_from(ways, 1, "motorway", MEDIAN_ROAD, ways.paved_of(ways.list[1]))
	print("STOP highway_strip from=%.2f to=%.2f (the turning lane's edge %.2f)" % [strip_from.x, strip_from.y, TURN_LANE * 0.5])
	print("STOP motorway from=%.2f to=%.2f (its median's edge %.2f)" % [median_from.x, median_from.y, MEDIAN_ROAD * 0.5])
	if strip_from.x > STOP_FROM + EPS:
		fails.append("the strip's stop line starts %.2f m from the middle, short of the turning lane (limit %.2f)" % [strip_from.x, STOP_FROM])
	_near("the strip's stop line's far end", strip_from.y, width * 0.5)
	_near("the median road's stop line start", median_from.x, MEDIAN_ROAD * 0.5)
	city.free()

	if fails.is_empty():
		print("HIGHWAY_STRIP_LOOK: PASS")
		quit(0)
	else:
		for f in fails:
			print("  fault: %s" % f)
		print("HIGHWAY_STRIP_LOOK: FAIL (%d)" % fails.size())
		quit(1)


## The incoming stop line's reach across one arm of a made crossroads, in metres right of the
## arm's middle line: Vector2(nearest, farthest).
func _stop_from(ways, way: int, kind: String, median: float, paved: float) -> Vector2:
	var u := Vector2(1, 0)
	var arm := {"cut": true, "kind": kind, "dir": u, "mouth": 12.0, "paved": paved, "outer": paved,
		"median": median, "way": way, "incoming": true, "to": Vector2i(1, 0)}
	var rec := {"arms": [arm], "at": Vector2.ZERO, "key": Vector2i.ZERO}
	var right := Vector2(u.y, -u.x)
	var lo := INF
	var hi := -INF
	for e: Dictionary in ways.junction_paint_of(rec):
		if e["what"] != "line":
			continue
		for q: Vector2 in e["poly"]:
			lo = minf(lo, q.dot(right))
			hi = maxf(hi, q.dot(right))
	if lo == INF:
		fails.append("%s: no stop line" % kind)
		return Vector2(INF, -INF)
	return Vector2(lo, hi)


func _near(what: String, got: float, want: float) -> void:
	if absf(got - want) > EPS:
		fails.append("%s %.3f, not %.3f" % [what, got, want])
