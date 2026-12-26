extends Node
## Check: Wend County's Layer 4 (docs/towns/nw_lore_cast_festival.md): signs, boats, the seven named people,
## the works bus and the River & Boat Festival, in the real game. The clock is set, never waited for.
##   F0 every sign of the paper's table stands in its square or the next, word for word, and the posters hang;
##   F1 the three boats lie afloat at Launch 2, with their seats; each takes its driver, runs, answers its helm
##      and passes under row_-3_1;
##   F2 each of the seven is where their week has them, on a Tuesday and on a Friday, has their name, and answers;
##   F3 the works bus is at the shelter before 5:40 and leaves at 5:40 by the game's clock, not sooner;
##   F4 the festival by the calendar: put away on a Tuesday (not drawn, not solid) and there on a Friday, 16 to 24
##      people and two visiting boats, dark by day and lit at dusk; nothing appears round somebody standing there,
##      nor goes from under them; a guest who joins in the middle has the same, and follows the change;
##   F5 the festival ferry's round is deep and clear all the way; it leaves the pier on the hour with the player
##      in a seat, and puts in at Launch 3 and leaves again; it lies still when the festival is over.
##     godot --headless --path . tools/nw_festival.tscn -- --solo --map=base:region
##     ... -- --host --map=base:region --nwguest       and  ... -- --join=127.0.0.1 --map=base:region
## --only=signs,boats,cast,bus,festival,ferry runs those parts. Ends NW_FESTIVAL: PASS or FAIL (the guest: NW_FESTIVAL
## guest: ...). To see it fail: --break=sign (a word changed), heavy (a boat of ten times its weight), home (nobody
## changes place), early (the bus does not wait), always (the festival never closes), solid (put away, still in the
## way), late (the ferry keeps no hour), crush (it appears round whoever is there), deaf (the guest is not told).

const Events := preload("res://core/events.gd")
const People := preload("res://core/people.gd")
const EventPiece := preload("res://core/blocks/event.gd")
const Daylight := preload("res://core/daylight.gd")
const FESTIVAL := "base:tolvermill_festival"
const PAPER := "res://docs/towns/nw_lore_cast_festival.md"
const TUESDAY := 3               # days after Saturday, June 1, 2030
const FRIDAY := 6
const BOATS := {"base:river_ferry": [8, 8.0], "base:aluminum_skiff": [2, 10.7], "base:wooden_runabout": [3, 17.0]}     # passengers, m/s (the paper's section 5)
const POSTERS := {"mill_falls": 1, "nw_63_68": 1, "nw_63_69": 2, "nw_65_67": 2, "nw_66_66": 4, "nw_outcrop_32_80": 2, "nw_outcrop_81_48": 2, "nw_rural_45_49": 2, "nw_rural_74_66": 1}
## who, day, hour, the square the paper has them in (built where Layers 1 and 3 put it)
const WEEK := [
	["gideon_stonegrind", TUESDAY, 10.0, [-64, -67]], ["gideon_stonegrind", TUESDAY, 19.0, [-63, -69]], ["gideon_stonegrind", FRIDAY, 10.0, [-64, -67]],
	["marge_counter", TUESDAY, 8.0, [-63, -68]], ["marge_counter", FRIDAY, 19.0, [-63, -68]],
	["ray_percolate", TUESDAY, 5.0, [-62, -68]], ["ray_percolate", FRIDAY, 12.0, [-62, -68]],
	["tessa_shiftman", TUESDAY, 21.3, [-63, -69]], ["tessa_shiftman", FRIDAY, 19.0, [-64, -66]],
	["hank_dockery", TUESDAY, 10.0, [-65, -66]], ["hank_dockery", FRIDAY, 20.0, [-65, -66]],
	["nora_pillwright", TUESDAY, 12.0, [-74, -66]], ["nora_pillwright", FRIDAY, 12.0, [-66, -66]],
	["caleb_orchard", TUESDAY, 14.0, [-74, -66]], ["caleb_orchard", FRIDAY, 12.0, [-66, -66]]]
const AWAY := [["ray_percolate", TUESDAY, 12.0], ["tessa_shiftman", TUESDAY, 9.0], ["marge_counter", TUESDAY, 19.0]]

var main: Node
var city: Node
var me: Node3D
var failed := 0
var broke := ""
var only: Array = []
var guest := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--only="):
			only = Array(a.get_slice("=", 1).split(","))
		if a.begins_with("--join"):
			guest = true
	EventPiece.solid_break = EventPiece.solid_break or broke == "solid"
	EventPiece.crush_break = EventPiece.crush_break or broke == "crush"
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("NW_FESTIVAL %s%s: %s" % ["guest " if guest else "", "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _does(part: String) -> bool:
	return only.is_empty() or only.has(part)


func _clock(day: int, hour: float) -> void:
	Net.share("day", day)
	Rules.set_value("base:time_of_day", hour)
	await get_tree().physics_frame
	Hooks.get_node("base_events").look(main)
	await get_tree().physics_frame
	await get_tree().physics_frame


## The player stood at a place, with what is round it built and awake.
func _go(x: float, z: float, up: float = 0.0) -> bool:
	city.extra_anchors = [Vector3(x, 0, z)]
	city.refresh(false, false)
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(x, maxf(city.height(x, z), city.water_at(x, z)) + 30.0, z)
	var k: Vector2i = city.cell_of(Vector3(x, 0, z))
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 120000 and not (city.is_loaded(k) and (guest or city.is_live(k))):
		me.velocity = Vector3.ZERO
		me.global_position.y = maxf(city.height(x, z), city.water_at(x, z)) + 30.0
		await get_tree().process_frame
	await _wait(1.0)
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(x, maxf(city.stand_on(Vector3(x, city.height(x, z) + 1.0, z)), city.water_at(x, z)) + 1.0 + up, z)
	await _wait(0.5)
	return city.is_loaded(k)


# --- F0: the signs ---

func _signs() -> void:
	var paper := FileAccess.get_file_as_string(PAPER)
	paper = paper.substr(paper.find("### Exact Sign Copy Table"))
	paper = paper.substr(0, paper.find("\n---"))
	var there := {}            # square -> its words, a line break a space
	var pictures := {}
	var label := RegEx.create_from_string('text = "([^"]*)"')
	for id: String in _blocks():
		var text := FileAccess.get_file_as_string("res://mods/base/blocks/%s.tscn" % id)
		var words: Array = []
		for hit in label.search_all(text):
			words.append(hit.get_string(1).replace("\\n", " ").replace("\n", " "))
		there[id] = words
		pictures[id] = text.count('ad = "base:')
	var asked := 0
	var missing: Array = []
	for line in paper.split("\n"):
		if not line.begins_with("| `["):
			continue
		var cells := line.split("|")
		var at := RegEx.create_from_string("\\[(-?\\d+), (-?\\d+)\\]").search_all(cells[1])
		var texts: Array = Array(cells[3].split("`")).filter(func(t): return t.strip_edges() not in ["", "/"])
		for square in at:
			var k := Vector2i(int(square.get_string(1)), int(square.get_string(2)))
			var want := " ".join(texts)
			if broke == "sign" and asked == 0:
				want = want.replace("FLOUR", "FLOWER")
			asked += 1
			var found := false
			for id: String in there:
				var o := _square_of(id)
				if absi(o.x - k.x) <= 1 and absi(o.y - k.y) <= 1 and (there[id] as Array).has(want):
					found = true
			if not found:
				missing.append("%s at %s" % [want, k])
	_say(asked >= 26 and missing.is_empty(), "F0 %d signs of the paper's stand word for word%s" % [asked - missing.size(), "" if missing.is_empty() else "; not %s" % "; ".join(missing)])
	var short: Array = []
	for id: String in POSTERS:
		if int(pictures.get(id, 0)) != int(POSTERS[id]):
			short.append("%s has %d of %d" % [id, int(pictures.get(id, 0)), POSTERS[id]])
	_say(short.is_empty(), "F0 the posters hang in %d squares%s" % [POSTERS.size(), "" if short.is_empty() else "; " + ", ".join(short)])


func _blocks() -> Array:
	return Array(DirAccess.get_files_at("res://mods/base/blocks")).filter(func(f): return f.ends_with(".tscn") and (f.begins_with("nw_") or f == "mill_falls.tscn")).map(func(f): return f.trim_suffix(".tscn"))


func _square_of(id: String) -> Vector2i:
	if id == "mill_falls":
		return Vector2i(-64, -67)
	var part := id.split("_")
	return Vector2i(-int(part[-2]), -int(part[-1]))


# --- F1: the boats ---

func _boats(near: Vector2, within: float) -> Array:
	return get_tree().get_nodes_in_group("vehicles").filter(func(v): return not v.boat.is_empty() and Vector2(v.global_position.x, v.global_position.z).distance_to(near) < within)


func _try_boats() -> void:
	await _go(-6500.0, -6560.0, 1.5)
	await _wait(3.0)
	var here := {}
	for v in _boats(Vector2(-6484, -6560), 32.0):
		here[str(v.def_id)] = v
	for id: String in BOATS:
		var v: Node3D = here.get(id)
		var off: float = absf(v.global_position.y - city.water_at(v.global_position.x, v.global_position.z)) if v != null else INF
		_say(v != null and off < 0.9 and v.global_basis.y.y > 0.97 and v.seats.size() == BOATS[id][0], "F1 %s at Launch 2: %s" % [id, "not there" if v == null else "afloat (%.2f m from the water's line), a pilot and %d" % [off, v.seats.size()]])
	var cross := Vector2.INF
	var flow := Vector2.ZERO
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	var road: Array = []
	var river: Array = []
	for w: Dictionary in map["ways"]:
		if w["name"] == "row_-3_1":
			road = w["run"]
	for r: Dictionary in map["rivers"]:
		if r["name"] == "main":
			river = r["run"]
	for i in road.size() - 1:
		for j in river.size() - 1:
			var hit: Variant = Geometry2D.segment_intersects_segment(Vector2(road[i][0], road[i][1]), Vector2(road[i + 1][0], road[i + 1][1]), Vector2(river[j][0], river[j][1]), Vector2(river[j + 1][0], river[j + 1][1]))
			if hit != null and cross == Vector2.INF:
				cross = hit
				flow = (Vector2(river[j + 1][0], river[j + 1][1]) - Vector2(river[j][0], river[j][1])).normalized()
	await _go(cross.x, cross.y, 20.0)
	for id: String in BOATS:
		await _sail(id, cross, flow)


## One boat on the river above the bridge: got into, driven under it, its speed looked at, and turned.
func _sail(id: String, cross: Vector2, flow: Vector2) -> void:
	# between the bridge's piers: the first line, out from the middle, that nothing stands in
	var side := Vector2(-flow.y, flow.x)
	var from := cross - flow * 60.0
	for off: float in [0.0, 5.0, -5.0, 10.0, -10.0, 15.0, -15.0]:
		var open := true
		for beside: float in [-2.6, 0.0, 2.6]:
			var a := cross - flow * 60.0 + side * (off + beside)
			var b := a + flow * 100.0
			var y: float = city.water_at(cross.x, cross.y) + 0.5
			open = open and main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(a.x, y, a.y), Vector3(b.x, y, b.y), 1)).is_empty()
		if open:
			from = cross - flow * 60.0 + side * off
			break
	var made: Array = []
	var hook := func(info: Dictionary) -> void: made.append(info["entity"])
	Hooks.on("entity_spawned", hook)
	var node: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-Vector3(flow.x, 0, flow.y), Vector3.UP), Vector3(from.x, city.water_at(from.x, from.y) + 0.4, from.y)), "transient": true})
	await _wait(1.5)
	var v: Node3D = node if node != null else (made.back() if not made.is_empty() else null)
	if v == null:
		_say(false, "F1 %s cannot be put on the river" % id)
		return
	if broke == "heavy" and id == "base:river_ferry":
		v.mass *= 10.0
	me.velocity = Vector3.ZERO
	me.global_position = v.to_global(Vector3(-float(v.body_size.x) * 0.5 - 0.9, 0.8, 0.0))
	await _wait(0.4)
	me._use()
	await _wait(0.8)
	var aboard: bool = me.vehicle == v and me.riding < 0
	me.auto_drive = Vector3(1, 0, 0)
	var far := -INF
	var fastest := 0.0
	for i in 60 * 24:
		await get_tree().physics_frame
		far = maxf(far, (Vector2(v.global_position.x, v.global_position.z) - cross).dot(flow))
		fastest = maxf(fastest, Vector2(v.linear_velocity.x, v.linear_velocity.z).length())
		if far > 40.0:
			break
	var was: float = v.rotation.y
	me.auto_drive = Vector3(0.7, 1, 0)
	await _wait(3.0)
	var turned := absf(wrapf(v.rotation.y - was, -PI, PI))
	me.auto_drive = Vector3.ZERO
	var most: float = BOATS[id][1]
	var dry: bool = v.global_position.y > city.water_at(v.global_position.x, v.global_position.z) - 0.9 and v.global_basis.y.y > 0.8
	_say(aboard and far > 40.0 and fastest > most * 0.5 and fastest < most * 1.2 and turned > 0.15 and dry,
		"F1 %s: %s, %.0f m past row_-3_1's bridge, %.1f of its %.1f m/s, turns %.0f degrees in 3 s%s" % [id, "its wheel taken" if aboard else "NOT got into", far, fastest, most, rad_to_deg(turned), "" if dry else ", and is SUNK"])
	me.auto_drive = null
	if me.vehicle != null:
		me._use()
	await _wait(1.0)
	v.queue_free()
	await _wait(0.3)


# --- F2: the seven ---

func _find(id: String) -> Node3D:
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.has_meta("role") and str(n.get_meta("role")) == "cast:" + id and not n.dead:
			return n
	return null


func _try_cast() -> void:
	var cast: Node = Hooks.get_node("base_cast")
	if broke == "home":
		cast.fault = "home"
	var talk: Node = Hooks.get_node("base_talk")
	var who_of := {}
	for who in People.named:
		who_of[str(People.named[who]["id"])] = who
	_say(who_of.size() >= 7, "F2 %d people are named by the cast files" % who_of.size())
	var last := Vector2i.ZERO
	for row in WEEK:
		var k := Vector2i(row[3][0], row[3][1])
		await _clock(row[1], row[2])
		var due: Array = cast.now_at(People.named[who_of[row[0]]]["routine"], row[1], row[2])
		var at: Vector2 = Vector2(due[1]["at"][0][0], due[1]["at"][0][1]) if due[0] >= 0 else Vector2(k) * 100.0
		if k != last:
			await _go(at.x + 50.0, at.y + 30.0)
			last = k
		me.global_position = Vector3(at.x + 50.0, me.global_position.y, at.y + 30.0)
		me.velocity = Vector3.ZERO
		var body: Node3D = null
		var gap := INF
		for i in 40:             # (their minute may be the last place's: they are walking over, or are swapped unseen)
			await _wait(0.25)
			body = _find(row[0])
			gap = _from_square(body.global_position, k) if body != null else INF
			if gap <= 12.0:
				break
		var says: Dictionary = talk.line_for(body, 1) if body != null else {}
		var floor_: float = body.global_position.y - 0.9 - city.surface(body.global_position.x, body.global_position.z) if body != null else 0.0
		_say(body != null and gap <= 12.0 and str(says.get("text", "...")) not in ["", "..."] and str(says.get("name", "")) == str(People.named[who_of[row[0]]]["name"]) and floor_ > -0.6,
			"F2 %s, %s %.1f h: %s" % [row[0], "Tuesday" if row[1] == TUESDAY else "Friday", row[2], "nobody" if body == null else "%.0f m outside %s, says \"%s\"" % [gap, k, says.get("text", "")]])
	for row in AWAY:
		await _clock(row[1], row[2])
		me.global_position.y += 40.0
		await _wait(1.2)
		var due: Array = cast.now_at(People.named[who_of[row[0]]]["routine"], row[1], row[2])
		_say(due[0] < 0, "F2 %s is at home on Tuesday at %.0f" % [row[0], row[2]])


## Metres outside a square of the map (0 inside it).
func _from_square(p: Vector3, k: Vector2i) -> float:
	return maxf(0.0, maxf(absf(p.x - k.x * 100.0), absf(p.z - k.y * 100.0)) - 50.0)


# --- F3: the bus ---

func _try_bus() -> void:
	var buses: Node = Hooks.get_node("base_buses")
	Rules.set_value("base:buses", 1)
	await _clock(TUESDAY, 5.2)
	await _go(-6285.0, -6840.0)
	var line: Dictionary = {}
	for r in buses.routes:
		if str(r["id"]) == "wendwater_works":
			line = r
	_say(not line.is_empty(), "F3 the works bus has a way from Tolvermill to Wendwater's gate and back%s" % ("" if line.is_empty() else ": %.1f km" % (float(line["length"]) / 1000.0)))
	if line.is_empty():
		return
	var gone := []
	var hook := func(info: Dictionary) -> void:
		if is_same(info["vehicle"].get_meta("line", line["id"]), line["id"]):
			gone.append([str(info["stop"]), float(Rules.get_value("base:time_of_day", 0.0)), int(info["boarded"])])
	Hooks.on("bus_stopped", hook)
	Rules.set_value("base:day_length", 60.0)      # (a check's clock stands: here it goes, as in play)
	await _clock(TUESDAY, 5.15)
	var came := -1.0
	for i in 60 * 110:
		await get_tree().physics_frame
		var out: Array = buses.buses.filter(func(c): return str(c["route"]["id"]) == "wendwater_works")
		if came < 0.0 and out.any(func(c): return c["open"]):
			came = float(Rules.get_value("base:time_of_day", 0.0))
		if not gone.is_empty():
			break
	var left: float = gone[0][1] if not gone.is_empty() else -1.0
	_say(came > 0.0 and came < 5.6667 and left >= 5.6666 and left < 5.6667 + 0.1, "F3 the works bus is at the shelter at %s and leaves at %s (5:40 on its timetable), %d aboard from the green" % [_time(came), _time(left), gone[0][2] if not gone.is_empty() else 0])
	if gone.is_empty():
		return
	var c: Dictionary = {}
	for b in buses.buses:
		if str(b["route"]["id"]) == "wendwater_works":
			c = b
	var from: Vector3 = c["node"].global_position if not c.is_empty() else Vector3.ZERO
	var north := 0.0
	var trail: Array = []
	for i in 60 * 110:                   # (it leaves southward, turns where the street ends, 120 m on, and comes back past the green)
		await get_tree().physics_frame
		if i % 300 == 0 and not c.is_empty() and is_instance_valid(c["node"]):
			trail.append("%.0f,%.0f at %.1f" % [c["node"].global_position.x, c["node"].global_position.z, c["node"].linear_velocity.length()])
		if c.is_empty() or not is_instance_valid(c["node"]):
			break
		north = maxf(north, from.z - c["node"].global_position.z)
		if north > 60.0:
			break
	_say(north > 60.0, "F3 it turns and takes the road north (%.0f m up it)%s" % [north, "" if north > 60.0 else "; every 5 s: %s" % " | ".join(trail)])
	Rules.set_value("base:buses", 0)
	Rules.set_value("base:day_length", 0.0)


func _time(h: float) -> String:
	return "never" if h < 0.0 else "%d:%02d:%02d" % [int(h), int(h * 60.0) % 60, int(h * 3600.0) % 60]


# --- F4: the festival ---

func _pieces() -> Array:
	return get_tree().get_nodes_in_group("event_pieces").filter(func(p): return p.event == FESTIVAL and p.is_inside_tree())


## What is wrong with the pieces, if they should be so: drawn and solid, or neither.
func _wrong(on: bool) -> Array:
	var bad: Array = []
	for p in _pieces():
		var should: bool = on == p.shown_when
		if p.is_visible_in_tree() != should:
			bad.append("%s %s" % [p.name, "not drawn" if should else "drawn"])
		for cs: CollisionShape3D in p.find_children("*", "CollisionShape3D", true, false):
			if cs.shape is ConcavePolygonShape3D:        # (such a shape cannot be asked what it meets: a ride's own solids)
				if cs.disabled == should:
					bad.append("%s %s" % [p.name, "not solid" if should else "solid"])
					break
				continue
			var body := cs.get_parent() as CollisionObject3D
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = cs.shape
			q.transform = cs.global_transform
			q.collision_mask = 0xFFFFFFFF
			var met := false
			if body != null:
				for hit in p.get_world_3d().direct_space_state.intersect_shape(q, 64):
					met = met or hit["collider"] == body
			if met != should:
				bad.append("%s %s" % [p.name, "not solid" if should else "solid"])
				break
	return bad


func _crowd() -> Array:
	return get_tree().get_nodes_in_group("npcs").filter(func(n): return n.has_meta("cast") and not n.dead)


func _try_festival() -> void:
	await _clock(TUESDAY, 12.0)
	await _go(-6560.0, -6530.0)
	await _wait(1.0)
	if broke == "always":
		Net.share(Events.KEY, {"on": {FESTIVAL: true}, "held": {}})
		Hooks.get_node("base_events").set_physics_process(false)
		await _wait(0.3)
	var n := _pieces().size()
	var bad := _wrong(false)
	_say(n >= 14 and bad.is_empty(), "F4 Tuesday: %d pieces of the festival put away%s" % [n, "" if bad.is_empty() else "; but %s" % ", ".join(bad)])
	_say(_boats(Vector2(-6497, -6519), 25.0).is_empty(), "F4 Tuesday: no visiting boats at the piers")
	# somebody stands where the big wheel comes, and the player where the cider table does
	var wheel: Array = _pieces().filter(func(p): return p.name == "BigWheel")
	var spot := Vector3(-6599.0, city.surface(-6599.0, -6479.0) + 1.0, -6479.0)
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot], "transient": true, "armed": false})
	var table := Vector3(-6597.0, city.stand_on(Vector3(-6597.0, city.surface(-6597.0, -6599.5) + 1.0, -6599.5)) + 1.0, -6599.5)
	me.velocity = Vector3.ZERO
	me.global_position = table
	await _wait(1.5)
	var lowest: float = me.global_position.y
	await _clock(FRIDAY, 12.0)
	await _wait(1.5)
	var held: bool = not wheel.is_empty() and not wheel[0].up and not _pieces().any(func(p): return p.name == "CiderStall" and p.up)
	_say(held and who.health >= who.full_health and me.global_position.distance_to(table) < 1.6 and me.global_position.y > lowest - 0.5,
		"F4 Friday comes with somebody in the big wheel's place and the player in the cider stall's: %s, nobody hurt or thrown" % ("both wait" if held else "NOT waited for (%s; %s; the wheel %s)" % [Net.shared.get(Events.KEY), who.global_position, wheel[0]._box if not wheel.is_empty() else "gone"]))
	who.queue_free()
	await _go(-6560.0, -6530.0)
	await _wait(2.5)
	bad = _wrong(true)
	_say(n >= 14 and bad.is_empty(), "F4 Friday: %d pieces stand%s" % [_pieces().size(), "" if bad.is_empty() else "; but %s" % ", ".join(bad)])
	var lights: Array = get_tree().get_nodes_in_group("event_pieces").filter(func(p): return p.event == FESTIVAL).map(func(p): return p.get_node_or_null("Strings")).filter(func(l): return l != null)
	_say(lights.size() >= 2 and lights.all(func(l): return not l.lit), "F4 the strings of lights (%d) are out at noon" % lights.size())
	await _wait(3.0)
	var seen := {}
	for body in _crowd():
		seen[str(body.get_meta("cast"))] = true
	me.global_position = Vector3(-6440.0, city.surface(-6440.0, -6700.0) + 1.0, -6700.0)      # (between the fairground and the green: both are in reach by turns)
	await _go(-6330.0, -6870.0)
	await _wait(4.0)
	var sunk: Array = []
	for body in _crowd():
		seen[str(body.get_meta("cast"))] = true
		if body.global_position.y < city.surface(body.global_position.x, body.global_position.z) - 0.5:
			sunk.append(str(body.get_meta("cast")))
	_say(seen.size() >= 16 and seen.size() <= 24 and sunk.is_empty(), "F4 Friday at noon: %d festival people out" % seen.size())
	await _go(-6560.0, -6530.0)
	await _wait(3.0)
	var moored := _boats(Vector2(-6497, -6519), 25.0)
	_say(moored.size() == 2 and moored.all(func(v): return absf(v.global_position.y - city.water_at(v.global_position.x, v.global_position.z)) < 0.9), "F4 Friday: %d visiting boats afloat at the piers%s" % [moored.size(), "" if moored.size() == 2 else "; the event's: %s" % str(Hooks.get_node("base_events").out.values().map(func(v): return v.global_position if v != null and is_instance_valid(v) else null))])
	await _clock(FRIDAY, 21.0)
	await _wait(1.5)
	_say(lights.all(func(l): return is_instance_valid(l) and l.lit == Daylight.lamps) and Daylight.lamps, "F4 the strings are lit at nine in the evening")
	# the end, with the player leaning on a booth and one at the cradle: it goes, and nobody is hurt
	await _clock(FRIDAY + 1, 22.9)
	_say(Events.on(FESTIVAL), "F4 still on, Saturday at 10:54 PM")
	await _clock(FRIDAY + 1, 23.01)
	await _wait(2.0)
	bad = _wrong(false)
	_say(not Events.on(FESTIVAL) and bad.is_empty(), "F4 put away again, Saturday at 11 PM%s" % ("" if bad.is_empty() else "; but %s" % ", ".join(bad)))


# --- F5: the ferry ---

func _try_ferry() -> void:
	var lines: Node = Hooks.get_node("base_river_lines")
	await _clock(TUESDAY, 12.0)
	await _go(-6512.0, -6512.0, 0.5)
	if lines.lines.is_empty():
		_say(false, "F5 no river line on this map")
		return
	var l: Dictionary = lines.lines.values()[0]
	await _wait(1.2)
	_say(lines.out.is_empty(), "F5 Tuesday: no ferry runs")
	var least := INF
	var where := Vector2.ZERO
	var met: Array = []
	var box := BoxShape3D.new()
	box.size = Vector3(4.2, 2.6, 11.5)
	var s := 0.0
	var built := Vector2.INF
	while s < float(l["length"]):
		var spot: Array = lines._spot(l, s)
		if built == Vector2.INF or built.distance_to(spot[0]) > 110.0:
			built = spot[0] + spot[1] * 60.0
			await _go(built.x, built.y, 20.0)
		var deep := _depth(spot[0])
		if deep < least:
			least = deep
			where = spot[0]
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = box
		q.collision_mask = 1
		q.transform = Transform3D(lines._facing(spot[1]), Vector3(spot[0].x, city.water_at(spot[0].x, spot[0].y) + 1.75, spot[0].y))
		if not main.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			met.append("(%.0f, %.0f)" % [spot[0].x, spot[0].y])
		s += 6.0
	_say(least >= 1.0 and met.is_empty(), "F5 its round is %.1f km, %.1f m deep or more (at %.0f, %.0f), and clear%s" % [float(l["length"]) / 1000.0, least, where.x, where.y, "" if met.is_empty() else "; NOT at %s" % ", ".join(met.slice(0, 6))])
	# from the pier, on the hour, with the player in a seat
	Rules.set_value("base:day_length", 60.0)
	await _clock(FRIDAY, 12.35)
	await _go(-6512.0, -6512.0, 0.5)
	var boat: Node3D = null
	for i in 360:
		await _wait(0.25)
		for c in lines.out.values():
			if int(c["stood"]) == 0 and is_instance_valid(c["node"]):
				boat = c["node"]
		if boat != null:
			break
	if boat == null:
		_say(false, "F5 Friday, by %s: no ferry at the pier; out: %s" % [_time(float(Rules.get_value("base:time_of_day", 0.0))), str(lines.out.values().map(func(c): return [c["s"], c["stood"], c["node"].global_position if is_instance_valid(c["node"]) else null]))])
	else:
		await _clock(FRIDAY, 12.93)
		await _wait(1.5)
		var at := boat.global_position
		me._get_in(boat, true)
		await _wait(1.0)
		var seated: bool = me.vehicle == boat and me.riding >= 0
		if broke == "late":
			lines.lines.values()[0]["def"]["every"] = 0.37
		var left := -1.0
		for i in 60 * 60:
			await get_tree().physics_frame
			if boat.global_position.distance_to(at) > 4.0:
				left = float(Rules.get_value("base:time_of_day", 0.0))
				break
		await _wait(12.0)
		var gone := boat.global_position.distance_to(at)
		_say(seated and left >= 13.0 and left < 13.1 and gone > 25.0 and boat.global_basis.y.y > 0.9 and me.vehicle == boat, "F5 the 1 PM ferry leaves the pier at %s with the player %s, %.0f m on after 12 s" % [_time(left), "in a seat" if seated else "NOT aboard", gone])
		me._use()
		await _wait(0.5)
	# a boat comes in at Launch 3
	var stop: Dictionary = l["stops"][1]
	var t := 0.0
	while t < 6.0 and lines.place_at(l, t)[1] != 1:
		t += 0.02
	var land := Vector2(l["points"][int(stop["point"])])
	await _clock(FRIDAY, 13.0 + fposmod(t - 0.13, 1.0))
	await _go(land.x + 70.0, land.y - 10.0, 25.0)
	var came := -1.0
	var off := INF
	for i in 60 * 80:
		await get_tree().physics_frame
		me.velocity = Vector3.ZERO
		me.global_position = Vector3(land.x + 70.0, 25.0, land.y - 10.0)
		for c in lines.out.values():
			if int(c["stood"]) == 1 and is_instance_valid(c["node"]):
				off = minf(off, Vector2(c["node"].global_position.x, c["node"].global_position.z).distance_to(land))
				came = float(Rules.get_value("base:time_of_day", 0.0))
		if came > 0.0 and off < 1.0:
			break
	Rules.set_value("base:day_length", 0.0)
	_say(came > 0.0 and off < 1.5, "F5 a ferry puts in at Launch 3 (%s, %.1f m from its place)" % [_time(came), off])


func _depth(p: Vector2) -> float:
	return float(city.water_at(p.x, p.y)) - float(city.height(p.x, p.y))


## What a guest sees: host and guest go through the same three stages, Friday first (it joined in the middle).
func _guest() -> void:
	for stage in ["friday", "tuesday", "friday again"]:
		var waited := 0.0
		while str(Net.shared.get("nwfest", "")) != stage and waited < 500.0:
			await _wait(0.5)
			waited += 0.5
		if stage == "friday":
			await _go(-6560.0, -6530.0)
		await _wait(3.0)
		var on: bool = stage != "tuesday"
		var bad := _wrong(on)
		_say(_pieces().size() >= 14 and bad.is_empty() and Events.on(FESTIVAL) == on, "F4 %s: %d pieces %s%s" % [stage, _pieces().size(), "stand" if on else "put away", "" if bad.is_empty() else "; but %s" % ", ".join(bad)])
		if stage == "friday":
			await _wait(4.0)
			var near: Array = get_tree().get_nodes_in_group("npcs").filter(func(n): return n.global_position.distance_to(Vector3(-6560, 0, -6540)) < 130.0)
			var boats := _boats(Vector2(-6497, -6519), 25.0)
			_say(near.size() >= 10 and boats.size() == 2, "F4 friday: it sees %d people and %d visiting boats" % [near.size(), boats.size()])
			var named: Array = near.filter(func(n): return People.named.has(int(n.person)))
			_say(not named.is_empty(), "F2 it knows by name %s" % ", ".join(named.map(func(n): return People.describe(int(n.person))["name"])))


func _hold_for_guest() -> void:
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 600.0:
		await _wait(1.0)
		waited += 1.0
	for stage in ["friday", "tuesday", "friday again"]:
		await _clock(TUESDAY if stage == "tuesday" else FRIDAY, 12.0)
		if stage == "friday":
			await _go(-6560.0, -6530.0)
			await _wait(4.0)
		if broke == "deaf" and stage == "tuesday":
			for id in multiplayer.get_peers():
				Net._share.rpc_id(id, Events.KEY, {"on": {FESTIVAL: true}, "held": {}})
		Net.share("nwfest", stage)
		var spent := 0.0
		while spent < (60.0 if stage == "friday" else 12.0) and not multiplayer.get_peers().is_empty():
			await _wait(1.0)
			spent += 1.0
	waited = 0.0
	while not multiplayer.get_peers().is_empty() and waited < 200.0:
		await _wait(1.0)
		waited += 1.0


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if guest:
		await _guest()
	else:
		for rule in ["base:traffic", "base:police", "base:buses"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:fall_harm", false)
		if _does("signs"):
			_signs()
		if _does("boats"):
			await _try_boats()
		if _does("cast"):
			await _try_cast()
		if _does("bus"):
			await _try_bus()
		if _does("festival"):
			await _try_festival()
		if _does("ferry"):
			await _try_ferry()
		if "--nwguest" in OS.get_cmdline_user_args():
			await _hold_for_guest()
	print("NW_FESTIVAL%s: %s" % [" guest" if guest else "", "PASS" if failed == 0 else "FAIL (%d)" % failed])
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
