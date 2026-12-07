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
## L2's verdicts (the open and deck stretches laid through core/ways.gd):
##   floor     the land (city.height) within 2 cm of the rail's floor every 5 m along the open
##             stretches, on the middle line and at the bed's two edges
##   walls     the squares the line crosses built as the game builds them: on each side where
##             the land behind the wall stands a metre or more over the floor, a ray across
##             from the bed meets a cut's wall (a line's, in WayWalls) at the levelled edge;
##             down onto the deck, the line's slab (WayDecks) at the floor
##   Made faults: --lines-break=road (not a road FAILS), --lines-break=land (the land is not
##   shaped to the line: floor FAILS), --trench-break=walls (no cut has walls: walls FAILS).
##   not a road  M3: the road graph (city.roads), the junction record and traffic's strips
##             (ways.strips, every square) hashed to the last bit, and the same from a second
##             copy run on the same map without the line (-- --lines-without, on port + 1:
##             the sweep hands out every second port): equal.
##             -- --lines-break=road lays the line as a way, and this must FAIL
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
const VERDICTS := 10
const WITHOUT := "--lines-without"     # the second copy: the map without its line, prints the road print and quits
const FAULTS := {"height": "height", "water": "water", "bend": "bend", "cover": "cover", "road": "crossing"}     # made fault -> the rule that must refuse it

var main: Node
var failed: Array = []
var said := 0


## The ways tool's map and the line.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = "Lines (the lines tool's own map)"
	if OS.get_cmdline_user_args().has(WITHOUT):
		return m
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
	if OS.get_cmdline_user_args().has(WITHOUT):
		print("LINES_ROAD_PRINT " + JSON.stringify(road_print(main.city)))
		get_tree().quit()
		return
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

	_floor(lines, line)
	await _walls(lines, line, form)
	_not_a_road()
	_finish()


# --- L2 ---

## floor: the land under the open stretches, against the rail's floor.
func _floor(lines, line: Dictionary) -> void:
	var city: Node = main.city
	var half := float(line["form"]["box"]["inside_width"]) * 0.5
	var n := 0
	var worst := 0.0
	var worst_at := Vector3.ZERO
	var off := 0
	for span: Array in line["lie"]:
		if span[0] != "open":
			continue
		var d: float = line["dist"][span[1]] + 2.5
		while d < line["dist"][span[2]]:
			var p: Vector3 = lines.place_at(NAME, d)
			var q: Vector3 = lines.place_at(NAME, minf(d + 1.0, line["length"]))
			var right := Vector3(-(q.z - p.z), 0.0, q.x - p.x).normalized()
			for o: float in [0.0, -half, half]:
				var at := p + right * o
				var err := absf(city.height(at.x, at.z) - p.y)
				n += 1
				if err > worst:
					worst = err
					worst_at = at
				if err > 0.02:
					off += 1
			d += 5.0
	var bare := 0                        # (how many of them the land alone, unshaped, misses by more than 2 cm: what the laying did)
	for span: Array in line["lie"]:
		if span[0] != "open":
			continue
		var d2: float = line["dist"][span[1]] + 2.5
		while d2 < line["dist"][span[2]]:
			var p2: Vector3 = lines.place_at(NAME, d2)
			if absf(city.base_height(p2.x, p2.z) - p2.y) > 0.02:
				bare += 1
			d2 += 5.0
	print("  floor: the land alone misses the floor at %d of the middle line's points" % bare)
	_verdict("floor", n > 0 and off == 0, "%d points along the open stretches (every 5 m, the middle and the bed's edges %.1f m out): %d more than 2 cm off the rail's floor; the worst %.3f m at (%.1f, %.1f), floor %.2f" % [
		n, half, off, worst, worst_at.x, worst_at.z, worst_at.y])


## walls: the line's squares built, rays across the cut and down onto the deck.
func _walls(lines, line: Dictionary, form: Dictionary) -> void:
	var city: Node = main.city
	var ways = city.ways
	var holder := Node3D.new()
	holder.name = "LinesWalls"
	add_child(holder)
	var built := 0
	for k: Vector2i in ways.rail_cell:
		var root := Node3D.new()
		holder.add_child(root)
		ways.build(k, root)
		built += 1
	var wall_shapes := 0
	var deck_shapes := 0
	for root in holder.get_children():
		for body in root.get_children():
			for cs in body.get_children():
				if cs is CollisionShape3D and cs.has_meta("rail"):
					if body.name == "WayWalls":
						wall_shapes += 1
					elif body.name == "WayDecks":
						deck_shapes += 1
	for i in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = holder.get_world_3d().direct_space_state
	var levelled := float(form["box"]["inside_width"]) * 0.5 + 3.0
	var looked := 0
	var met := 0
	var missed: Array = []
	for r: Dictionary in ways.rail:
		if not r["cut"]:
			continue
		for t: float in [0.25, 0.75]:
			var p: Vector3 = r["a"].lerp(r["b"], t)
			var right: Vector3 = (r["ac0"] as Vector3).lerp(r["ac1"], t).normalized()
			for s: float in [-1.0, 1.0]:
				var behind := -INF          # the land behind where the wall stands (its bank, middle and back)
				for o: float in [2.0, 3.5, 5.0]:
					behind = maxf(behind, city.height(p.x + right.x * s * (levelled + o), p.z + right.z * s * (levelled + o)))
				if behind - p.y < 1.0:
					continue
				looked += 1
				var from := p + Vector3.UP * 0.6
				var q := PhysicsRayQueryParameters3D.create(from, from + right * s * (levelled + 3.0))
				var hit := space.intersect_ray(q)
				var ok := false
				if not hit.is_empty() and hit["collider"].name == "WayWalls":
					var dist := Vector2(hit["position"].x - from.x, hit["position"].z - from.z).length()
					ok = absf(dist - levelled * right.length()) < 0.3 or absf(dist - levelled) < 0.3
				if ok:
					met += 1
				elif missed.size() < 3:
					missed.append("(%.0f, %.0f) %s: %s (floor %.2f, the land %.2f there, %.2f and %.2f at the bank and the wall's back)" % [p.x, p.z, "right" if s > 0.0 else "left", "nothing" if hit.is_empty() else "%s at %s" % [hit["collider"].name, hit["position"]],
						p.y, city.base_height(p.x, p.z), city.height(p.x + right.x * s * (levelled + 2.0), p.z + right.z * s * (levelled + 2.0)), city.height(p.x + right.x * s * (levelled + 5.0), p.z + right.z * s * (levelled + 5.0))])
	var on_deck := 0
	var deck_looked := 0
	for r: Dictionary in ways.rail:
		if not r["deck"]:
			continue
		var p: Vector3 = r["a"].lerp(r["b"], 0.5)
		deck_looked += 1
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3.0, p + Vector3.DOWN * 3.0))
		if not hit.is_empty() and hit["collider"].name == "WayDecks" and absf(hit["position"].y - p.y) < 0.02:
			on_deck += 1
		elif missed.size() < 5:
			missed.append("deck at (%.0f, %.0f): %s" % [p.x, p.z, "nothing" if hit.is_empty() else "%s at %.2f (floor %.2f)" % [hit["collider"].name, hit["position"].y, p.y]])
	holder.queue_free()
	_verdict("walls", looked >= 4 and met == looked and deck_looked > 0 and on_deck == deck_looked,
		"%d squares built: %d wall shapes and %d deck shapes of the line's; across the cut where the land behind a wall stands a metre or more over the floor, %d of %d rays met a wall %.1f m out; down onto the deck, %d of %d met the slab at the floor%s" % [
		built, wall_shapes, deck_shapes, met, looked, levelled, on_deck, deck_looked, ("; " + "; ".join(missed)) if missed else ""])


## not a road: this copy's road print against a second copy's, run without the line.
func _not_a_road() -> void:
	var mine := road_print(main.city)
	var port := 24600
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = int(a.substr(7))
	var said_back: Array = []
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--", "--host", "--lines", WITHOUT, "--port=%d" % (port + 1)])
	var code := OS.execute(OS.get_executable_path(), args, said_back, true)
	var theirs := {}
	for l: String in "\n".join(said_back).split("\n"):
		if l.begins_with("LINES_ROAD_PRINT "):
			theirs = JSON.parse_string(l.substr(17))
	var same: Array = []
	var differ: Array = []
	for part: String in ["graph", "junctions", "strips"]:
		if theirs is Dictionary and theirs.get(part) == mine[part]:
			same.append("%s %s" % [part, mine[part]])
		else:
			differ.append("%s: with the line %s, without %s" % [part, mine[part], theirs.get(part, "?") if theirs is Dictionary else "?"])
	_verdict("not a road", differ.is_empty() and mine["lines"] > 0, "the second copy (no line) exit %d; %d of the line's stretches laid; the same: %s%s" % [
		code, mine["lines"], ", ".join(same) if same else "nothing", ("; DIFFER: " + "; ".join(differ)) if differ else ""])


## The road graph, the junction record and traffic's strips, each as [how many, an md5 of every bit].
static func road_print(city: Node) -> Dictionary:
	var ways = city.ways
	var keys: Array = city.roads.keys()
	keys.sort()
	var g: Array = []
	for k: Vector2i in keys:
		var arms: Array = (city.roads[k] as Array).duplicate()
		arms.sort()
		g.append([k, arms])
	var recs = ways.junction_records()
	var rk: Array = recs.records.keys()
	rk.sort()
	var j: Array = []
	for k: Vector2i in rk:
		j.append([k, recs.records[k]])
	var cells: Array = ways.in_cell.keys()
	cells.sort()
	var s: Array = []
	for k: Vector2i in cells:
		s.append([k, ways.strips(k)])
	return {"graph": "%d %s" % [g.size(), _md5(g)], "junctions": "%d %s" % [j.size(), _md5(j)], "strips": "%d %s" % [s.size(), _md5(s)],
		"lines": ways.rail.size()}


static func _md5(v) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_MD5)
	h.update(var_to_bytes(v))
	return h.finish().hex_encode()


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
