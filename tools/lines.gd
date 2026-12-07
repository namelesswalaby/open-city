extends Node
## Check: the metro's lines (core/lines.gd; DEVLOG, Iteration 228, the metro, Part 7). It
## grows a verdict at a time, one step of Part 7 after another.
##     -- --host --lines --port=24641        (needs no window; well under a minute)
## It runs on the ways tool's own map (tools/ways.gd) with one line added, 1.48 km along
## z = -60: open from the west on a bank, on a deck over the ring motorway (x -1,300 to
## -1,100, 11 m up), open again down 1.4 in 100 to a portal at x -420, then 500 m under the
## town, level 1.5 m up, with a station 240 m in. L1's verdicts:
##   kind      mods/base/lines/metro.json read through the mods, every number of the form there
##   read      the tool's line read with no fault: 75 places, its spans and their lengths, its station
##   refused   the reader refuses by name a place with no height, a lie that leaves a gap, a
##             kind with no file, a station off the run; the line is left out
##   table     the distance table: the length, a place worked out along it, the station's
##             place, how it lies, the nearest point to a place beside it
##   under     under_at: inside the box every 5 m all along it; nothing above its clear
##             height, beyond its inside width, in the open stretch, on the street over it,
##             or past its end
##   map       tools/check_lines.py on the same map (written to .test/lines/) passes, and on
##             region.json (what the PC's map script runs) passes
##   faults    each made fault of tools/check_lines.py is refused by name: a place with no
##             height, a floor below the water, a bend of 80 m, cover of 0.3 m, a road
##             crossing on the level
## Ends with LINES: PASS or LINES: FAIL.

const Lines := preload("res://core/lines.gd")
const WaysTool := preload("res://tools/ways.gd")

const NAME := "tool_line"
const Z := -60.0                # off the squares' corners
const X0 := -1400.0
const STEP := 20.0
const PLACES := 75              # to x = 80
const DECK := [5, 15]           # x -1,300 to -1,100, over the ring (r 1,200)
const UNDER := 49               # x -420: the portal; under to the end
const STATION := 61             # x -180
const DECK_Y := 11.0
const UNDER_Y := 1.5
const VERDICTS := 7
const FAULTS := {"height": "height", "water": "water", "bend": "bend", "cover": "cover", "road": "crossing"}     # made fault -> the rule that must refuse it

var main: Node
var failed: Array = []
var said := 0


## The ways tool's map and the line.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = "Lines (the lines tool's own map)"
	var run: Array = []
	for n in PLACES:
		var y := UNDER_Y
		if n <= DECK[0]:
			y = 8.0 + (DECK_Y - 8.0) * n / float(DECK[0])
		elif n <= DECK[1]:
			y = DECK_Y
		elif n <= UNDER:
			y = lerpf(DECK_Y, UNDER_Y, float(n - DECK[1]) / float(UNDER - DECK[1]))
		run.append([X0 + n * STEP, Z, snappedf(y, 0.01)])
	m["lines"] = [{"name": NAME, "title": "The Tool Line", "kind": "metro", "run": run,
		"lie": [["open", 0, DECK[0]], ["deck", DECK[0], DECK[1]], ["open", DECK[1], UNDER], ["under", UNDER, PLACES - 1]],
		"stations": [{"name": "tool_station", "title": "Tool Station", "at": STATION, "block": "base:station_under"}]}]
	return m


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var recs: Array = main.map.get("lines", [])
	if recs.is_empty() or str(recs[0].get("name", "")) != NAME:
		print("LINES: FAIL (no line named %s: the made map was not used; run with --lines)" % NAME)
		get_tree().quit()
		return
	var kinds: Dictionary = Mods.data_by_id("lines")

	# kind
	var form: Dictionary = kinds.get("base:metro", {})
	var lack: Array = []
	for k in ["box", "cover", "above_water", "steepest", "tightest_bend", "station_straight", "road_clear", "deck_depth",
			"cars", "headway", "speed", "dwell", "tail", "track_apart", "keep_apart", "door_hold", "plough_over", "patience", "clear_after", "car"]:
		if not form.has(k):
			lack.append(k)
	for k in ["inside_width", "clear", "wall", "roof"]:
		if not form.get("box", {}).has(k):
			lack.append("box." + k)
	_verdict("kind", not form.is_empty() and lack.is_empty(),
		"base:metro %s: box %s wide inside, %s clear, walls and roof %s/%s; cover %s; %s over the water; steepest %s; tightest %s m; headway %s s%s" % [
		"read" if not form.is_empty() else "NOT FOUND", form.get("box", {}).get("inside_width"), form.get("box", {}).get("clear"),
		form.get("box", {}).get("wall"), form.get("box", {}).get("roof"), form.get("cover"), form.get("above_water"),
		form.get("steepest"), form.get("tightest_bend"), form.get("headway"), ("; LACKS " + ", ".join(lack)) if lack else ""])

	# read
	var lines := Lines.new()
	lines.setup(recs, kinds)
	var line: Dictionary = lines.list.get(NAME, {})
	var spans: Array = []
	if not line.is_empty():
		for s: Array in line["lie"]:
			spans.append("%s %.0f m" % [s[0], line["dist"][s[2]] - line["dist"][s[1]]])
	var read_ok: bool = lines.faults.is_empty() and not line.is_empty() and line["run"].size() == PLACES and line["kind"] == "base:metro" \
		and line["lie"].size() == 4 and line["stations"].size() == 1 and int(line["stations"][0]["at"]) == STATION
	_verdict("read", read_ok, "%s; %d places, %s; station %s at %.0f m; headway %.0f s, speed %.0f m/s" % [
		"no fault" if lines.faults.is_empty() else "FAULTS: " + "; ".join(lines.faults),
		line["run"].size() if not line.is_empty() else 0, ", ".join(spans),
		line["stations"][0]["name"] if read_ok else "?", line["stations"][0]["dist"] if read_ok else -1.0,
		line.get("headway", 0.0), line.get("speed", 0.0)])
	if line.is_empty():
		_finish()
		return

	# refused
	var tries := {
		"no height": [func(r: Dictionary): r["run"][30] = [r["run"][30][0], r["run"][30][1]], "place 30 has no height"],
		"a gap in the lie": [func(r: Dictionary): r["lie"][2] = ["open", DECK[1] + 1, UNDER], "does not go on from place %d" % DECK[1]],
		"no kind": [func(r: Dictionary): r["kind"] = "monorail", "no file for its kind \"monorail\""],
		"station off the run": [func(r: Dictionary): r["stations"][0]["at"] = PLACES + 3, "a station at %d, not a place of the run" % (PLACES + 3)],
	}
	var refused: Array = []
	var ok_refused := true
	for what: String in tries:
		var rec: Dictionary = recs[0].duplicate(true)
		tries[what][0].call(rec)
		var spoilt := Lines.new()
		spoilt.setup([rec], kinds)
		var named := spoilt.faults.size() == 1 and str(spoilt.faults[0]).contains(tries[what][1]) and str(spoilt.faults[0]).begins_with(NAME)
		ok_refused = ok_refused and named and spoilt.list.is_empty()
		refused.append("%s: %s" % [what, spoilt.faults[0] if spoilt.faults.size() > 0 else "NOT REFUSED"])
	_verdict("refused", ok_refused, "; ".join(refused))

	# table
	var length: float = line["length"]
	var at_station := lines.place_at(NAME, line["stations"][0]["dist"])
	var at_250 := lines.place_at(NAME, 250.0)
	var at_600 := lines.place_at(NAME, 600.0)
	var want_600 := Vector3(X0 + 600.0, lerpf(DECK_Y, UNDER_Y, (600.0 - 300.0) / 680.0), Z)
	var near := lines.nearest(NAME, -700.0, Z + 10.0)
	var lies := [lines.lie_at(NAME, 50.0), lines.lie_at(NAME, 200.0), lines.lie_at(NAME, 600.0), lines.lie_at(NAME, 1250.0)]
	var table_ok := absf(length - (PLACES - 1) * STEP) < 0.01 and at_station.distance_to(line["run"][STATION]) < 0.001 \
		and at_250.distance_to(Vector3(X0 + 250.0, DECK_Y, Z)) < 0.001 and at_600.distance_to(want_600) < 0.01 \
		and lies == ["open", "deck", "open", "under"] and absf(near["along"] - 700.0) < 0.01 and absf(absf(near["off"]) - 10.0) < 0.01 \
		and absf(near["floor"] - want_600.y + (100.0 * (DECK_Y - UNDER_Y) / 680.0)) < 0.01
	_verdict("table", table_ok, "length %.2f m; the station at %s (place %s); 250 m along %s; 600 m along %s (want %s); lies at 50/200/600/1250 m %s; nearest to (-700, %.0f): %.2f along, %.2f off, floor %.2f" % [
		length, at_station, line["run"][STATION], at_250, at_600, want_600, lies, Z + 10.0, near["along"], near["off"], near["floor"]])

	# under
	var box: Dictionary = form["box"]
	var half := float(box["inside_width"]) / 2.0
	var clear := float(box["clear"])
	var x_portal := X0 + UNDER * STEP
	var x_end := X0 + (PLACES - 1) * STEP
	var inside := 0
	var inside_of := 0
	var wrong: Array = []
	var x := x_portal + 0.5
	while x < x_end:
		for p: Vector3 in [Vector3(x, UNDER_Y + 1.0, Z), Vector3(x, UNDER_Y + 0.01, Z + half - 0.1), Vector3(x, UNDER_Y + clear - 0.1, Z - half + 0.1)]:
			inside_of += 1
			var u := lines.under_at(p)
			if not u.is_empty() and u["line"] == NAME and absf(u["floor"] - UNDER_Y) < 0.001 and absf(u["roof"] - UNDER_Y - clear) < 0.001:
				inside += 1
			elif wrong.size() < 3:
				wrong.append("missed %s" % p)
		x += 5.0
	var outside := {
		"over its clear height": Vector3(-200.0, UNDER_Y + clear + 0.1, Z),
		"beyond its inside width": Vector3(-200.0, UNDER_Y + 1.0, Z + half + 0.1),
		"in the open stretch": Vector3(-700.0, lines.place_at(NAME, 700.0).y + 1.0, Z),
		"on the street over it": Vector3(-200.0, WaysTool.land_at(-200.0, Z) + 1.0, Z),
		"past its end": Vector3(x_end + 0.5, UNDER_Y + 1.0, Z),
		"below its floor": Vector3(-200.0, UNDER_Y - 0.3, Z),
	}
	var out_ok := 0
	for what: String in outside:
		if lines.under_at(outside[what]).is_empty():
			out_ok += 1
		else:
			wrong.append("found under %s" % what)
	_verdict("under", inside == inside_of and out_ok == outside.size(), "%d of %d points inside the box found inside, floor %.1f and roof %.1f; %d of %d outside it found outside (%s)%s" % [
		inside, inside_of, UNDER_Y, UNDER_Y + clear, out_ok, outside.size(), ", ".join(outside.keys()), ("; " + "; ".join(wrong)) if wrong else ""])

	# map: the same map through tools/check_lines.py, and region.json
	var dir := ProjectSettings.globalize_path("res://.test/lines")
	DirAccess.make_dir_recursive_absolute(dir)
	var path := dir.path_join("made_map.json")
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(main.map))
	f.close()
	var made := _python([path])
	var region := _python([ProjectSettings.globalize_path("res://mods/base/maps/region.json")])
	for l: String in made["text"].split("\n"):
		print("  " + l)
	print("  " + region["text"].split("\n")[-1])
	var made_last: String = made["text"].split("\n")[-1]
	_verdict("map", made["code"] == 0 and made_last.begins_with("CHECK_LINES: PASS (1 lines") and region["code"] == 0 and region["text"].ends_with(")") and region["text"].contains("CHECK_LINES: PASS"),
		"the tool's map: exit %d, %s; region.json: exit %d, %s" % [made["code"], made_last, region["code"], region["text"].split("\n")[-1]])

	# faults
	var said_faults: Array = []
	var all_named := true
	for b: String in FAULTS:
		var r := _python([path, "--break=" + b])
		var named := false
		var others: Array = []
		for l: String in r["text"].split("\n"):
			if l.begins_with("FAIL  "):
				var rule := l.substr(6).strip_edges().get_slice(" ", 0)
				if rule == FAULTS[b]:
					named = true
				else:
					others.append(rule)
		all_named = all_named and named and r["code"] == 1
		said_faults.append("%s: %s (exit %d%s)" % [b, ("refused by name, " + FAULTS[b]) if named else "NOT REFUSED", r["code"], (", also " + ", ".join(others)) if others else ""])
		if named:
			for l: String in r["text"].split("\n"):
				if l.begins_with("FAIL  " + FAULTS[b]):
					print("    " + l.left(220))
	_verdict("faults", all_named, "; ".join(said_faults))
	_finish()


## tools/check_lines.py with these arguments: {code, text}. python3, or python (the PC's).
func _python(args: Array) -> Dictionary:
	var said_back: Array = []
	var code := -1
	for python in ["python3", "python"]:
		said_back = []
		code = OS.execute(python, PackedStringArray([ProjectSettings.globalize_path("res://tools/check_lines.py")] + args), said_back, true)
		if code != -1 and code != 127 and not "\n".join(said_back).contains("not found"):
			break
	return {"code": code, "text": "\n".join(said_back).strip_edges()}


func _finish() -> void:
	if said != VERDICTS and failed.is_empty():
		failed.append("%d verdicts given, %d expected" % [said, VERDICTS])
	print("LINES: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("LINES %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)
