extends SceneTree
## Development tool, headless (item 787): the highway strip's road look, Option B, proved on its
## own, on a stretch and a crossroads this tool makes itself (no map way wears the look yet).
##     godot --headless --path . -s tools/highway_strip_look.gd [-- --highway-strip-break]
## Reads "highway_strip" from mods/base/ways/ways_look.json and core/ways.gd's own sums
## (paved_of, outside, paint_lines, junction_paint_of) and holds them to the limits below.
## --highway-strip-break puts back the old stop line (from the median's edge, 2.15 m), which
## must FAIL. Four more made faults (item 787, run 2), each of which must FAIL alone:
##   --hs-fault=white   the turning lane's lines painted white, not the yellow #c9b037
##   --hs-fault=dash    the broken yellow and the lane dashes reversed, [9, 3] not [3, 9]
##   --hs-fault=across  the stop bar carried on across the opposing lanes (-9.15 to +9.15)
##   --hs-fault=gap     the stop bar broken from 1.0 to 2.15 m, two pieces, not one
## Ends with HIGHWAY_STRIP_LOOK: PASS or FAIL.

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
const YELLOW := "#c9b037"           # the turning lane's lines, both
const WHITE := "#e8e6df"            # the lane dashes
const DASH := [3.0, 9.0]            # every broken line: 3 m painted, 9 m bare
const STOP_FROM := 0.35             # the stop line reaches across the turning lane to here
const STOP_TO := 9.15               # ...and out to the kerb, on the approach side only, in one piece
const MEDIAN_ROAD := 4.0            # a road whose look draws its median: its stop line stops there
const EPS := 0.01

var fails: Array = []
var fault := ""         # a made fault, --hs-fault=<name>


func _initialize() -> void:
	await process_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hs-fault="):
			fault = a.substr(11)
	if fault != "":
		print("MADE FAULT %s" % fault)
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
	var paints: Array = []
	for paint in look.get("paint", []):
		if paint is Dictionary:
			paints.append(paint.duplicate(true))
	for paint: Dictionary in paints:
		if fault == "white" and str(paint.get("at", "")) == "inner":
			paint["color"] = WHITE
		if fault == "dash" and paint.get("dash") is Array:
			paint["dash"] = [9.0, 3.0]
	var yellow: Array = []
	var white_lanes := 0
	for paint: Dictionary in paints:
		if str(paint.get("at", "")) == "inner":
			yellow.append(paint)
		elif str(paint.get("at", "")) == "lanes":
			if str(paint.get("color", "")).to_lower() != WHITE:
				fails.append("lane dashes coloured %s, not %s" % [str(paint.get("color", "")), WHITE])
			if not _dash_ok(paint.get("dash")):
				fails.append("lane dashes %s, not %s" % [str(paint.get("dash")), str(DASH)])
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
			elif dashed and not _dash_ok(paint.get("dash")):
				fails.append("yellow %d dash %s, not %s" % [i, str(paint.get("dash")), str(DASH)])
			if str(paint.get("color", "")).to_lower() != YELLOW:
				fails.append("yellow %d coloured %s, not %s" % [i, str(paint.get("color", "")), YELLOW])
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
	var strip_bars := _stop_from(ways, 0, "highway_strip", TURN_LANE, paved, fault)
	var median_bars := _stop_from(ways, 1, "motorway", MEDIAN_ROAD, ways.paved_of(ways.list[1]), "")
	print("STOP highway_strip pieces=%s (want one, %.2f to %.2f; the turning lane's edge %.2f)" % [str(strip_bars), STOP_FROM, STOP_TO, TURN_LANE * 0.5])
	print("STOP motorway pieces=%s (its median's edge %.2f)" % [str(median_bars), MEDIAN_ROAD * 0.5])
	_near("the strip's half width", width * 0.5, STOP_TO)
	if strip_bars.size() != 1:
		fails.append("the strip's stop line is %d pieces, not one continuous bar" % strip_bars.size())
	if not strip_bars.is_empty():
		var lo: float = strip_bars[0].x
		var hi: float = strip_bars[-1].y
		if lo < 0.0:
			fails.append("the strip's stop line reaches %.2f m, across the opposing lanes (approach side only, from %.2f)" % [lo, STOP_FROM])
		_near("the strip's stop line's start", lo, STOP_FROM)
		_near("the strip's stop line's far end", hi, STOP_TO)
	if median_bars.size() != 1:
		fails.append("the median road's stop line is %d pieces, not one" % median_bars.size())
	else:
		_near("the median road's stop line start", median_bars[0].x, MEDIAN_ROAD * 0.5)
	city.free()

	if fails.is_empty():
		print("HIGHWAY_STRIP_LOOK: PASS")
		quit(0)
	else:
		for f in fails:
			print("  fault: %s" % f)
		print("HIGHWAY_STRIP_LOOK: FAIL (%d)" % fails.size())
		quit(1)


## The incoming stop line across one arm of a made crossroads, in metres right of the arm's
## middle line: its pieces, each Vector2(nearest, farthest), overlapping ones merged, in order.
## A made fault (across, gap) is put into the paint the junction gives before it is measured.
func _stop_from(ways, way: int, kind: String, median: float, paved: float, made: String) -> Array:
	var u := Vector2(1, 0)
	var arm := {"cut": true, "kind": kind, "dir": u, "mouth": 12.0, "paved": paved, "outer": paved,
		"median": median, "way": way, "incoming": true, "to": Vector2i(1, 0)}
	var rec := {"arms": [arm], "at": Vector2.ZERO, "key": Vector2i.ZERO}
	var right := Vector2(u.y, -u.x)
	var spans: Array = []
	for e: Dictionary in ways.junction_paint_of(rec):
		if e["what"] != "line":
			continue
		var lo := INF
		var hi := -INF
		for q: Vector2 in e["poly"]:
			lo = minf(lo, q.dot(right))
			hi = maxf(hi, q.dot(right))
		spans.append(Vector2(lo, hi))
	if spans.is_empty():
		fails.append("%s: no stop line" % kind)
		return []
	if made == "across":        # the bar carried on over the opposing lanes
		var s0: Vector2 = spans[0]
		spans.append(Vector2(-s0.y, s0.x))
	elif made == "gap":         # the bar broken between 1.0 and 2.15 m
		var s1: Vector2 = spans.pop_front()
		spans.append(Vector2(s1.x, 1.0))
		spans.append(Vector2(2.15, s1.y))
	spans.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var merged: Array = [spans[0]]
	for k in range(1, spans.size()):
		var last: Vector2 = merged[-1]
		var sp: Vector2 = spans[k]
		if sp.x <= last.y + EPS:
			merged[-1] = Vector2(last.x, maxf(last.y, sp.y))
		else:
			merged.append(sp)
	return merged


func _dash_ok(d) -> bool:
	return d is Array and d.size() == 2 and absf(float(d[0]) - DASH[0]) < EPS and absf(float(d[1]) - DASH[1]) < EPS


func _near(what: String, got: float, want: float) -> void:
	if absf(got - want) > EPS:
		fails.append("%s %.3f, not %.3f" % [what, got, want])
