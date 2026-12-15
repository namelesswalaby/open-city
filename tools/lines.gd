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
## L3's verdicts (the box under the land, by squares, and what asks under_at):
##   walk it   the host's own player is put in the box at the portal and walks (move_fwd and
##             sprint held, its stamina topped up) 496 m along it to 2 m short of its end: never
##             lifted, never wet, its feet never more than 0.3 m off the box's floor; a crate
##             asked for from the spawn menu's call (request_spawn) at the far end lands on the
##             box's floor (within 0.6 m over it, inside the box). The trains are off for the
##             walk (their cars taken away, none made while it walks: item 111); a walk that
##             meets them waits for L7. Where it stopped, what it touched and the trains near
##             are printed on a "walk it: stopped" line.
##   kept      one square over the box (KEPT) taken down and built again twice: its file taken
##             away first (cold, the box built after a live build), then from the file it has just
##             written (warm): the box there both times, as many shapes, the second from the file
##   unchanged above  every square over the box (BOX_CELLS): the ground's solid triangles, its
##             drawn mesh's points and the kept file's ground piece (heights and look), each an
##             md5, equal to the second copy's (run without the line)
##   cost      each box square's "lines" piece against 1.5 ms of main thread, its draws (2) and
##             shapes; the slowest frame of block work while walking against A7's 12 ms
##   Made faults: --lines-break=lift (the lift blind to the box, as before: walk it FAILS),
##   --lines-break=box (no box built: walk it, kept and cost FAIL).
## L4's verdicts (the ground opened: the mouth, the portal, the stand-in station; M5):
##   holes     the squares a hole reaches are exactly the portal's and the mouth's, each with the
##             ground squares left out it should have; every square over the box built again from
##             its kept file: the kept city refuses the ground piece of exactly the holed squares
##   mouth     rays down inside the mouth reach the stair at its height; rays 1.5 m outside the hole
##             (1.6) meet the ground; rays between the stair's well and 1.5 m past the hole all
##             meet the surround or the ground at the street's level: no gap
##   the way down  a bot (the host's own player) walks from the street down the stair, along the
##             platform, down its end, onto the track, along the box and out through the portal into
##             the cut, and back the same way up to the street: every leg reached, never lifted,
##             never wet
##   Made fault: --lines-break=hole (the ground left whole: holes, mouth and the way down FAIL).
## Ends with LINES: PASS or LINES: FAIL.

const Lines := preload("res://core/lines.gd")
const WaysTool := preload("res://tools/ways.gd")
const Baked := preload("res://core/baked.gd")
const BOX_CELLS := [Vector2i(-4, -1), Vector2i(-3, -1), Vector2i(-2, -1), Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1)]   # the squares the box (x -420 to 80, z -60) runs under
const KEPT := Vector2i(-1, -1)        # (not (-2, -1): the station's mouth is there, and a holed square's ground is never kept, M5)
const PORTAL := Vector2i(-4, -1)       # the portal (x -420) is in it: its land is shaped by the open stretch before it
const MOUTH := Vector2i(-2, -1)        # the stand-in station's stair comes up in it (L4)
const BAR_MS := 1.5             # a square's box, main thread (Part 3)
const FRAME_MS := 12.0          # A7: no frame of block work over this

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
const VERDICTS := 17
const WITHOUT := "--lines-without"     # the second copy: the map without its line, prints the road print and quits
const FAULTS := {"height": "height", "water": "water", "bend": "bend", "cover": "cover", "road": "crossing"}     # made fault -> the rule that must refuse it

var main: Node
var failed: Array = []
var said := 0


## The ways tool's map and the line.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = "Lines (the lines tool's own map)"
	# A kept city of its own for each copy and port (unless --bake-dir= is given): the second copy's
	# files, and another run's beside this one, never overwrite this one's (two runs at once in one
	# checkout made "unchanged above" read the other's files: 4 of 5 squares "no file").
	var port := "24600"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = a.substr(7)
	if Baked.tag == "":
		Baked.tag = "lines_%s%s" % ["without_" if OS.get_cmdline_user_args().has(WITHOUT) else "", port]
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
		print("LINES_GROUND_PRINT " + JSON.stringify(ground_print(main.city)))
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
	var roads := road_print(main.city)       # (taken before the walk and the kept square load more squares: the junction record's hash moved with them)
	var walk_frame := await _walk()
	await _kept()
	await _holes()
	await _mouth()
	await _way_down()
	_not_a_road(roads)
	_cost(walk_frame)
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
				if not hit.is_empty() and str(hit["collider"].name).begins_with("Train_tool_line_"):
					# (a train on the line is a moving body, not a wall: look past it to the wall behind)
					q.exclude = [hit["rid"]]
					hit = space.intersect_ray(q)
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
func _not_a_road(mine: Dictionary) -> void:
	var ground_mine := ground_print(main.city)
	var port := 24600
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = int(a.substr(7))
	var said_back: Array = []
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--", "--host", "--lines", WITHOUT, "--port=%d" % (port + 1)])
	var code := OS.execute(OS.get_executable_path(), args, said_back, true)
	var theirs := {}
	var ground_theirs = {}
	for l: String in "\n".join(said_back).split("\n"):
		if l.begins_with("LINES_ROAD_PRINT "):
			theirs = JSON.parse_string(l.substr(17))
		elif l.begins_with("LINES_GROUND_PRINT "):
			ground_theirs = JSON.parse_string(l.substr(19))
	# unchanged above (L3): every square over the box, its ground and its kept ground piece
	var g_same := 0
	var g_differ: Array = []
	var no_file := 0
	var portal := ""
	for key: String in ground_mine:
		var a: Array = ground_mine[key]
		var b = ground_theirs.get(key) if ground_theirs is Dictionary else null
		var parts: Array = []
		for i in 4:
			if not (b is Array and b.size() > i and (str(b[i]) == str(a[i]) or (i == 0 and int(b[0]) == int(a[0])))):
				parts.append(["triangles", "solid", "drawn", "kept file"][i])
		if key == str(PORTAL) or key == str(MOUTH):     # M5's exceptions: the portal (L2's open stretch shapes the land into it) and the mouth, each opened by L4
			portal += "%sthe %s's square %s (M5's exception) %s" % ["; " if portal != "" else "", "portal" if key == str(PORTAL) else "mouth", key, ("differs: " + ", ".join(parts)) if parts else "the same"]
			continue
		if a[3] == "no file":
			no_file += 1
		if parts.is_empty():
			g_same += 1
		else:
			g_differ.append("%s: %s (with the line %s, without %s)" % [key, ", ".join(parts), a[3], b[3] if b is Array and b.size() > 3 else "?"])
	_verdict("unchanged above", g_same == BOX_CELLS.size() - 2 and no_file == 0, "%d of %d squares over the box the same with the line and without (the ground's solid triangles, %s of them in each; its drawn points; the kept file's heights and look); %s%s%s" % [
		g_same, BOX_CELLS.size() - 2, ground_mine.values()[1][0] if ground_mine.size() > 1 else "?", portal, ("; %d with no fresh kept file" % no_file) if no_file else "", ("; DIFFER: " + "; ".join(g_differ)) if g_differ else ""])
	var same: Array = []
	var differ: Array = []
	for part: String in ["graph", "junctions", "strips"]:
		if theirs is Dictionary and theirs.get(part) == mine[part]:
			same.append("%s %s" % [part, mine[part]])
		else:
			differ.append("%s: with the line %s, without %s" % [part, mine[part], theirs.get(part, "?") if theirs is Dictionary else "?"])
	_verdict("not a road", differ.is_empty() and mine["lines"] > 0, "the second copy (no line) exit %d; %d of the line's stretches laid; the same: %s%s" % [
		code, mine["lines"], ", ".join(same) if same else "nothing", ("; DIFFER: " + "; ".join(differ)) if differ else ""])


# --- L3 ---

## walk it: the host's own player through the box, then a crate asked for at its far end.
## Returns the slowest frame of block work while it walked (ms), for cost.
func _walk() -> Array:
	var city: Node = main.city
	var me: Node = main.local_player()
	var x0 := X0 + UNDER * STEP + 2.0
	var x1 := X0 + (PLACES - 1) * STEP - 2.0
	var top := UNDER_Y + float(lines_of(city).list[NAME]["form"]["box"]["clear"]) + float(lines_of(city).list[NAME]["form"]["box"]["roof"])
	var blend := 0.0                   # (from the portal the land comes down to the floor, over the open stretch's blend: L4 opens it; the walk starts where the land is over the roof)
	while x0 < x1 and city.height(x0, Z) < top + 0.1:
		x0 += 1.0
		blend += 1.0
	var start := Vector3(x0, UNDER_Y + 0.2, Z)
	var lifted0: int = me.lifted
	# The trains off for this walk (item 111): since L5 they run on this map, and at the station
	# a car on each track leaves 0.70 m between them, the walker's own width, so it is pinned
	# there (measured: Iteration 260). Meeting a train in the box is L7's (plough, kill); this
	# verdict is the box itself. Their clock runs on; their cars are made again after the walk.
	var tr: Node = main.get_node_or_null("Trains")
	var taken := 0
	if tr != null:
		tr.set_physics_process(false)
		for key: String in tr.shown:
			for body: Node in tr.shown[key]:
				body.queue_free()
				taken += 1
		tr.shown.clear()
	var cars_seen := 0
	_fw = {"work": _block_work(city), "slowest": 0.0, "log": [], "box": 0.0, "box_frames": 0, "box_log": []}
	get_tree().process_frame.connect(_frame_work)       # (block work is done in process frames: measured at each, not at physics frames, which can hold several)
	var held := 0
	var waited := 0
	while waited < 900 and held < 20:          # held at the portal until its square is built (and 20 frames more)
		me.global_position = start
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1
		if city.is_loaded(city.cell_of(start)):
			held += 1
	var arrival: float = _fw["slowest"]   # (the arrival's frames: the squares built at once round someone put down from nowhere, A4/A7's, not the box's)
	_fw["slowest"] = 0.0
	_fw["log"] = []
	var dir := Vector2(1.0, 0.0)
	me.rotation.y = atan2(-dir.x, -dir.y)
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	var lo := INF
	var hi := -INF
	var wet := 0
	var frames := 0
	var t0 := Time.get_ticks_msec()
	var far: float = me.global_position.x
	var stuck := 0
	while me.global_position.x < x1 and frames < 60 * 150:
		me.rotation.y = atan2(-dir.x, -dir.y)
		me.stamina = 1.0
		await get_tree().physics_frame
		frames += 1
		var p: Vector3 = me.global_position
		if tr != null and not tr.shown.is_empty():
			cars_seen += 1
		var u: Dictionary = lines_of(city).under_at(p + Vector3.UP * 0.1)
		var fl: float = u["floor"] if not u.is_empty() else UNDER_Y
		lo = minf(lo, p.y - fl)
		hi = maxf(hi, p.y - fl)
		if str(me.stance) in ["swim", "dive"] or p.y < city.water_at(p.x, p.z):
			wet += 1
		if me.lifted != lifted0 or p.y - fl > 1.0 or p.y - fl < -0.5:
			break                                 # (lifted onto the street, or fallen out: no use walking on)
		if p.x > far + 0.05:
			far = p.x
			stuck = 0
		else:
			stuck += 1
			if stuck > 120:
				break
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	print("  walk it: stopped at x %.1f z %.2f; %s; %s" % [me.global_position.x, me.global_position.z, _what_hit(me), _trains_near(me.global_position)])
	var walked: float = me.global_position.x - x0
	var end: Vector3 = me.global_position
	# The crate, asked for as the spawn menu asks (request_spawn, to the host), 3 m behind and 2 m to the side.
	var ents: Node = main.entities
	var had := ents.get_child_count()
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), Vector3(end.x - 3.0, UNDER_Y + 1.0, Z + 2.0)))
	for i in 150:
		await get_tree().physics_frame
	var crate: Node3D = null              # (the nearest thing to where it was asked for: ambient things come and go in Entities, so not by its place in the list)
	var want := Vector2(end.x - 3.0, Z + 2.0)
	var best := 4.0
	for n in ents.get_children():
		if n is RigidBody3D:
			var d := Vector2((n as Node3D).global_position.x, (n as Node3D).global_position.z).distance_to(want)
			if d < best:
				best = d
				crate = n
	print("  walk it: Entities %d before the crate, %d after" % [had, ents.get_child_count()])
	var crate_y: float = crate.global_position.y - UNDER_Y if crate != null else INF
	var crate_in: bool = crate != null and not lines_of(city).under_at(crate.global_position).is_empty()
	if tr != null:
		tr.set_physics_process(true)
	var ok: bool = walked >= x1 - x0 - 0.5 and me.lifted == lifted0 and wet == 0 and lo > -0.3 and hi < 0.3 and crate_in and crate_y > 0.0 and crate_y < 0.6 and cars_seen == 0
	_verdict("walk it", ok and blend < 40.0, ("the trains off (%d cars taken away, cars made in %d frames of the walk); " % [taken, cars_seen]) + "from x %.0f (%.0f m in from the portal, where the land first stands over the roof): %.1f m walked of %.1f in %.1f s (%d frames), to x %.1f; lifted %d times; wet %d frames; the feet %.2f to %.2f m over the box's floor; the slowest frame of block work on arriving %.1f ms; the crate %s" % [
		x0, blend + 2.0, walked, x1 - x0, (Time.get_ticks_msec() - t0) / 1000.0, frames, end.x, me.lifted - lifted0, wet, lo, hi, arrival,
		"NOT FOUND" if crate == null else "at %.2f m over the floor, %s the box" % [crate_y, "inside" if crate_in else "NOT inside"]])
	get_tree().process_frame.disconnect(_frame_work)
	return [_fw["box"], _fw["slowest"], _fw["log"], _fw["box_frames"], _fw["box_log"]]


## What the walker last slid against (its collider's name and its parent's), for the log.
func _what_hit(me: Node) -> String:
	var said: Array = []
	if me is CharacterBody3D:
		var cb := me as CharacterBody3D
		for i in cb.get_slide_collision_count():
			var k := cb.get_slide_collision(i)
			var o: Object = k.get_collider()
			if o is Node:
				var s := "%s (in %s) at %s, normal %s" % [(o as Node).name, (o as Node).get_parent().name if (o as Node).get_parent() else "-", k.get_position().snapped(Vector3.ONE * 0.01), k.get_normal().snapped(Vector3.ONE * 0.01)]
				if not said.has(s):
					said.append(s)
	return "touching: " + (", ".join(said) if said else "nothing")


## The trains with cars made, each with its leg, place, speed and the nearest car's distance (m).
func _trains_near(p: Vector3) -> String:
	var tr: Node = main.get_node_or_null("Trains")
	if tr == null:
		return "no Trains node"
	var said: Array = []
	for key: String in tr.shown:
		var line: String = key.get_slice("/", 0)
		var at: Dictionary = tr.train_at(line, int(key.get_slice("/", 1)))
		var best := INF
		for b: Node3D in tr.shown[key]:
			best = minf(best, Vector2(b.global_position.x - p.x, b.global_position.z - p.z).length())
		said.append("train %s %s at x %.1f (%s, %.1f m/s, doors %.1f), nearest car's middle %.1f m off" % [key, at["leg"], float(at["x"]), at["station"] if at["station"] != "" else "running", float(at["v"]), float(at["door"]), best])
	return "trains made: " + (", ".join(said) if said else "none")


var _fw: Dictionary = {}

## Each process frame while walking: its block work (the loader's pieces' ms since the last
## frame), the slowest, and the slowest of those that built a box, with what each held.
func _frame_work() -> void:
	var city: Node = main.city
	var w := _block_work(city)
	var dw: float = w - float(_fw["work"])
	_fw["work"] = w
	var log: Array = city.frame_log.duplicate() if dw > 0.0 else []
	if dw > float(_fw["slowest"]):
		_fw["slowest"] = dw
		_fw["log"] = log
	if log.any(func(s): return str(s).begins_with("lines ")):
		_fw["box_frames"] = int(_fw["box_frames"]) + 1
		if dw > float(_fw["box"]):
			_fw["box"] = dw
			_fw["box_log"] = log


## The map's lines as the city has them (core/ways.gd reads them).
static func lines_of(city: Node):
	return city.ways.lines if city.ways != null and city.ways.lines != null else Lines.new()


## All the block work done so far, ms (the sum over the loader's pieces).
static func _block_work(city: Node) -> float:
	var t := 0.0
	for p: Array in (city.stats.get("pieces", {}) as Dictionary).values():
		t += float(p[1])
	return t


## kept: KEPT built cold (its file taken away) and warm (from the file it wrote), the box both times.
func _kept() -> void:
	var city: Node = main.city
	var path: String = Baked.path_of(city, KEPT)
	var said_kept: Array = []
	var ok: bool = city.bake
	for warm in [false, true]:
		if not warm:
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
		var cell: Dictionary = city.cell_at(KEPT)
		if cell.has("building"):
			city._load(KEPT)                    # (finished as it was begun, then taken down)
		if city.is_loaded(KEPT):
			city._unload(KEPT)
		city._load(KEPT)
		var root: Node3D = city.cell_at(KEPT)["root"]
		var m: Dictionary = root.get_meta("lines_box", {}) if root != null else {}
		var body: Node = root.get_node_or_null("Lines/LineBox") if root != null else null
		var shapes := body.get_child_count() if body != null else 0
		var here: bool = body != null and shapes > 0 and shapes == int(m.get("shapes", -1))
		var from_file: bool = m.get("from_file", false)
		ok = ok and here and from_file == warm
		said_kept.append("%s: %s, %d shapes, the rest %s" % ["warm" if warm else "cold", "the box there" if here else "NO BOX", shapes,
			"from the file" if from_file else "built live"])
		await get_tree().physics_frame
	_verdict("kept", ok, "square %s, %s%s" % [KEPT, "; ".join(said_kept), "" if city.bake else "; the kept city is off (--bake=off)"])


## cost: the box's piece in each square over it, its draws and shapes, and the slowest frame.
func _cost(walk_frame: Array) -> void:
	var city: Node = main.city
	var worst := 0.0
	var worst_at := Vector2i.ZERO
	var n := 0
	var draws := 0
	var shapes := 0
	var said_cost: Array = []
	for k: Vector2i in BOX_CELLS:
		var root = city.cell_at(k)["root"] if city.cell_at(k) != null else null
		if root == null or not root.has_meta("lines_box"):
			said_cost.append("%s none" % k)
			continue
		var m: Dictionary = root.get_meta("lines_box")
		n += 1
		draws = maxi(draws, int(m["surfaces"]))
		shapes = maxi(shapes, int(m["shapes"]))
		if float(m["ms"]) > worst:
			worst = float(m["ms"])
			worst_at = k
		said_cost.append("%s %.2f ms %d shapes" % [k, float(m["ms"]), int(m["shapes"])])
	var p: Array = (city.stats.get("pieces", {}) as Dictionary).get("lines", [0, 0.0, 0.0, ""])
	_verdict("cost", n == BOX_CELLS.size() and worst <= BAR_MS and draws <= 2 and int(walk_frame[3]) > 0 and float(walk_frame[0]) <= FRAME_MS,
		"%d of %d squares over the box have it; the slowest box %.2f ms at %s (bar %.1f); %d draws and up to %d shapes (one body) a square; the \"lines\" piece %d times in all, %.2f ms, slowest %.2f; the slowest of the %d frames that built a box, arriving and walking, %.2f ms of block work (A7: %.0f) [%s]; the slowest frame of any block work while walking %.2f ms [%s] [%s]" % [
		n, BOX_CELLS.size(), worst, worst_at, BAR_MS, draws, shapes, int(p[0]), float(p[1]), float(p[2]), int(walk_frame[3]), float(walk_frame[0]), FRAME_MS,
		", ".join(walk_frame[4]), float(walk_frame[1]), ", ".join(walk_frame[2]), ", ".join(said_cost)])


## Every square over the box: [its ground's solid triangles, md5 of them, md5 of the drawn
## ground's points, md5 of the kept file's heights and look (or "no file" if it has none fresh)].
static func ground_print(city: Node) -> Dictionary:
	var out := {}
	for k: Vector2i in BOX_CELLS:
		if city.cell_at(k) == null:
			out[str(k)] = ["no square"]
			continue
		if not city.is_loaded(k):
			city._load(k)
		var root: Node3D = city.cell_at(k)["root"]
		var g := root.get_node_or_null("Ground")
		var faces := PackedVector3Array()
		var points := PackedVector3Array()
		if g != null:
			for c in g.get_children():
				if c is CollisionShape3D and c.shape is ConcavePolygonShape3D:
					faces.append_array(c.shape.get_faces())
				elif c is MeshInstance3D and c.mesh != null and c.mesh.get_surface_count() > 0:
					points.append_array(c.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX])
		var kept := "no file"
		if city.bake:
			var f = Baked.load_file(Baked.path_of(city, k))
			if f != null and str(f.stamp) == Baked.expected(city, k):
				kept = _md5([f.heights, _plain(f.ground)])
		out[str(k)] = [faces.size() / 3, _md5(faces), _md5(points), kept]
	return out


## A value with its objects named by class (a texture's id differs from run to run), keys in order.
static func _plain(v):
	if v is Dictionary:
		var keys: Array = v.keys()
		keys.sort()
		var o: Array = []
		for k in keys:
			o.append([k, _plain(v[k])])
		return o
	if v is Array:
		return v.map(func(e): return _plain(e))
	if v is Object:
		return (v as Object).get_class()
	return v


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


# --- L4 ---

## The stand-in station on the tool line, as core/lines.gd read it ({} if none).
static func _station(lines) -> Dictionary:
	for s: Dictionary in lines.stations:
		if s["name"] == "tool_station":
			return s
	return {}


## holes: which squares have a hole, and the kept city's refusal of exactly those.
func _holes() -> void:
	var city: Node = main.city
	var lines = lines_of(city)
	var holed: Dictionary = {}               # square -> how many ground squares left out
	for h: Dictionary in lines.holes:
		var r: Rect2 = h["aabb"]
		for kx in range(roundi(r.position.x / city.cell_size) - 1, roundi(r.end.x / city.cell_size) + 2):
			for kz in range(roundi(r.position.y / city.cell_size) - 1, roundi(r.end.y / city.cell_size) + 2):
				var q: Dictionary = city.ground_holes(Vector2i(kx, kz))
				if not q.is_empty():
					holed[Vector2i(kx, kz)] = q.size()
	var want := {PORTAL: true, MOUTH: true}
	var holes_ok: bool = holed.size() == want.size() and holed.has(PORTAL) and holed.has(MOUTH)
	# Each square over the box built again from its kept file (twice: a file made stale by this run is
	# written on the first, read on the second), and the refusals of the second counted.
	var said_k: Array = []
	var refused: Array = []
	var from_file := 0
	for pass_n in 2:
		city.ground_refused.clear()
		for k: Vector2i in BOX_CELLS:
			var cell: Dictionary = city.cell_at(k)
			if cell.has("building"):
				city._load(k)
			if city.is_loaded(k):
				city._unload(k)
			city._load(k)
			await get_tree().physics_frame
	for k: Vector2i in BOX_CELLS:
		var root: Node3D = city.cell_at(k)["root"]
		var m: Dictionary = root.get_meta("lines_box", {}) if root != null else {}
		if m.get("from_file", false):
			from_file += 1
		if city.ground_refused.has(k):
			refused.append(k)
		said_k.append("%s %s%s" % [k, "from the file" if m.get("from_file", false) else "LIVE", ", its ground refused" if city.ground_refused.has(k) else ""])
	var refused_ok: bool = refused.size() == want.size() and refused.has(PORTAL) and refused.has(MOUTH)
	var said_h: Array = []
	for k: Vector2i in holed:
		said_h.append("%s: %d ground squares left out" % [k, holed[k]])
	var kinds: Array = lines.holes.map(func(h): return "%s (%s, %.1f x %.1f m)" % [h["kind"], h["of"], h["half"].x * 2.0, h["half"].y * 2.0])
	_verdict("holes", city.bake and holes_ok and refused_ok and from_file == BOX_CELLS.size(), "%d holes: %s; squares a hole reaches: %s (want %s and %s); the kept city refused the ground piece of %s; %d of %d squares over the box from their files [%s]%s" % [
		lines.holes.size(), ", ".join(kinds), ", ".join(said_h) if said_h else "NONE", PORTAL, MOUTH, str(refused) if refused else "NONE", from_file, BOX_CELLS.size(), ", ".join(said_k),
		"" if city.bake else "; the kept city is off (--bake=off)"])


## mouth: rays down into the stair's well, just outside the hole, and over the surround.
func _mouth() -> void:
	var city: Node = main.city
	var lines = lines_of(city)
	var s := _station(lines)
	if s.is_empty() or s["stand"].is_empty():
		_verdict("mouth", false, "no stand-in station on the tool line (%s)" % (s.get("source", "none") if not s.is_empty() else "none"))
		return
	if not city.is_loaded(MOUTH):
		city._load(MOUTH)
	for i in 3:
		await get_tree().physics_frame
	var xf: Transform3D = s["xf"]
	var sr: Dictionary = s["stand"]["stair"]
	var d: Dictionary = s["stand"]
	var top: float = sr["top"]
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var cast := func(lx: float, lz: float) -> Dictionary:
		var w: Vector3 = xf * Vector3(lx, top + 3.0, lz)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(w, w + Vector3.DOWN * (top + 6.0)))
		return hit
	# inside: the stair, at its height
	var inside := 0
	var inside_of := 0
	var bad: Array = []
	var lx: float = float(sr["x0"]) + 0.3
	while lx <= float(sr["x1"]) - 0.3:
		var lz: float = float(sr["z0"]) + 0.5
		while lz <= float(sr["z1"]) - 0.5:
			inside_of += 1
			var hit: Dictionary = cast.call(lx, lz)
			var want: float = xf.origin.y + float(sr["y0"]) + (lz - float(sr["z0"])) * float(sr["slope"])
			if not hit.is_empty() and hit["collider"].name == "StationStair" and absf(hit["position"].y - want) < 0.1:
				inside += 1
			elif bad.size() < 3:
				bad.append("inside (%.1f, %.1f): %s (the stair's top %.2f)" % [lx, lz, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y], want])
			lz += 1.0
		lx += 0.6
	# 1.5 m outside the hole (at 1.6): the ground; and the ring from the well out to 1.5 m past the hole: the surround or the ground
	var m: Dictionary = s["markers"]["mouth"][0]
	var mc: Vector3 = (m["at"] as Transform3D).origin
	var half: Vector2 = m["size"] * 0.5
	var outside := 0
	var outside_of := 0
	var ring := 0
	var ring_of := 0
	var street: float = xf.origin.y + top
	var gx := -half.x - 1.6
	while gx <= half.x + 1.6 + 0.001:
		var gz := -half.y - 1.6
		while gz <= half.y + 1.6 + 0.001:
			var ax: float = mc.x + gx
			var az: float = mc.z + gz
			var edge := maxf(absf(gx) - half.x, absf(gz) - half.y)       # how far outside the hole (< 0 inside)
			var in_well: bool = ax >= float(sr["x0"]) - 0.25 and ax <= float(sr["x1"]) + 0.25 and az >= float(sr["z0"]) and az <= float(sr["z1"])
			var hit: Dictionary = cast.call(ax, az)
			var name := "" if hit.is_empty() else str(hit["collider"].name)
			if edge >= 1.55:
				outside_of += 1
				if name == "Ground" and absf(hit["position"].y - city.height(hit["position"].x, hit["position"].z)) < 0.3:
					outside += 1
				elif bad.size() < 6:
					bad.append("1.6 m out (%.1f, %.1f): %s" % [ax, az, "nothing" if hit.is_empty() else "%s at %.2f" % [name, hit["position"].y]])
			elif not in_well:
				ring_of += 1
				if name in ["StationSurround", "Ground", "Station"] and hit["position"].y > street - 0.7:
					ring += 1
				elif bad.size() < 9:
					bad.append("the ring (%.1f, %.1f), %.1f m past the hole: %s (the street %.2f)" % [ax, az, edge, "NOTHING" if hit.is_empty() else "%s at %.2f" % [name, hit["position"].y], street])
			gz += 0.5
		gx += 0.5
	_verdict("mouth", inside_of > 0 and inside == inside_of and outside_of > 0 and outside == outside_of and ring_of > 0 and ring == ring_of,
		"the mouth %.1f x %.1f m, the street %.2f m over the rails (drop); rays down inside it: %d of %d reach the stair at its height; 1.6 m outside the hole: %d of %d meet the ground; from the well out to 1.5 m past the hole: %d of %d meet the surround or the ground at the street's level%s" % [
		half.x * 2.0, half.y * 2.0, top, inside, inside_of, outside, outside_of, ring, ring_of, ("; " + "; ".join(bad)) if bad else ""])


## the way down: street, stair, platform, track, portal, and back.
func _way_down() -> void:
	var city: Node = main.city
	var lines = lines_of(city)
	var s := _station(lines)
	var me: Node = main.local_player()
	if s.is_empty() or s["stand"].is_empty() or lines.portals.is_empty():
		_verdict("the way down", false, "no stand-in station or no portal on the tool line")
		return
	var xf: Transform3D = s["xf"]
	var sr: Dictionary = s["stand"]["stair"]
	var d: Dictionary = s["stand"]
	var sx: float = (float(sr["x0"]) + float(sr["x1"])) * 0.5
	var l: float = float(d["hall"].z) * 0.5
	var foot: float = l - float(d["gap"]) * 0.5         # (past the platform's ramp, on the floor at the hall's end)
	var track := 1.8
	var pxf: Transform3D = lines.portals[0]["xf"]
	var out_of: Vector3 = pxf * Vector3(-track, 0.0, -8.0)    # 8 m out of the portal, in the cut, on a track (the portal's +z points into the box)
	var lw := func(x: float, z: float) -> Vector3: return xf * Vector3(x, 0.0, z)
	var legs: Array = [
		["down the stair", lw.call(sx, float(sr["z0"]) - 2.0), 25.0],
		["along the platform", lw.call(sx, -l + float(d["ramp"]) + float(d["gap"]) + 1.0), 25.0],
		["down its end", lw.call(sx, -foot), 10.0],
		["onto the track", lw.call(track, -foot), 10.0],
		["to the portal and out", out_of, 80.0],
		["back to the station", lw.call(track, -foot), 80.0],
		["off the track", lw.call(sx, -foot), 10.0],
		["up onto the platform", lw.call(sx, -l + float(d["ramp"]) + float(d["gap"]) + 2.0), 10.0],
		["along it to the stair", lw.call(sx, float(sr["z0"]) - 1.0), 25.0],
		["up the stair to the street", lw.call(sx, float(sr["z1"]) + 4.0), 25.0],
	]
	var start: Vector3 = xf * Vector3(sx, float(sr["top"]) + 0.3, float(sr["z1"]) + 4.5)
	_trains_away(true)          # (L5's trains run on this map; meeting one is L7's. Put away for this walk only, and back after.)
	for k: Vector2i in [MOUTH, city.cell_of(start), PORTAL]:
		if not city.is_loaded(k):
			city._load(k)
	var held := 0
	while held < 20:
		me.global_position = start
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		held += 1
	var lifted0: int = me.lifted
	var wet := 0
	var said_l: Array = []
	var ok := true
	var lowest := INF
	for leg: Array in legs:
		var target: Vector3 = leg[1]
		var t0 := Time.get_ticks_msec()
		var frames := 0
		var reached := false
		Input.action_press("move_fwd")
		if leg[2] > 30.0:
			Input.action_press("sprint")
		while frames < int(float(leg[2]) * 60.0):
			var p: Vector3 = me.global_position
			var to := Vector2(target.x - p.x, target.z - p.z)
			if to.length() < 0.6:
				reached = true
				break
			me.rotation.y = atan2(-to.x, -to.y)
			me.stamina = 1.0
			await get_tree().physics_frame
			frames += 1
			lowest = minf(lowest, me.global_position.y)
			if str(me.stance) in ["swim", "dive"] or me.global_position.y < city.water_at(me.global_position.x, me.global_position.z):
				wet += 1
			if me.lifted != lifted0 or me.global_position.y < xf.origin.y - 3.0:
				break
		Input.action_release("move_fwd")
		Input.action_release("sprint")
		for i in 3:
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		var p2: Vector3 = me.global_position
		var u: Dictionary = city.under_at(p2 + Vector3.UP * 0.1)
		said_l.append("%s %s in %.1f s (at %.1f m%s)" % [leg[0], "reached" if reached else "NOT REACHED (%.1f m short)" % Vector2(target.x - p2.x, target.z - p2.z).length(),
			(Time.get_ticks_msec() - t0) / 1000.0, p2.y, ", under: %s" % u.get("station", "the box") if not u.is_empty() else ", not under"])
		if not reached or me.lifted != lifted0:
			ok = false
			break
	_trains_away(false)
	var end: Vector3 = me.global_position
	var on_street: bool = absf(end.y - city.height(end.x, end.z)) < 0.5 and city.under_at(end + Vector3.UP * 0.1).is_empty()
	_verdict("the way down", ok and on_street and wet == 0 and me.lifted == lifted0,
		"from the street at (%.0f, %.0f) %.2f m up; %s; lifted %d times, wet %d frames; the lowest %.2f m (the rails %.2f); ends %s, %.2f m over the land" % [
		start.x, start.z, start.y, "; ".join(said_l), me.lifted - lifted0, wet, lowest, xf.origin.y, "on the street" if on_street else "NOT on the street", end.y - city.height(end.x, end.z)])


## The trains (core/trains.gd, L5) stopped and their cars put away (true), or let run again (false).
func _trains_away(away: bool) -> void:
	var t: Node = main.get("trains")
	if t == null:
		return
	t.process_mode = Node.PROCESS_MODE_DISABLED if away else Node.PROCESS_MODE_INHERIT
	if away:
		for key in t.shown.keys():
			for body: Node in t.shown[key]:
				body.queue_free()
		t.shown.clear()
