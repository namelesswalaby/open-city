extends Node
## The metro's under station as a scene (Windows 94; the metro's P2, DEVLOG Iteration 228, Part 7):
## South Ditch on the region, from mods/base/blocks/station_under.tscn (art/metro_station.py's models,
## L4's markers, Iteration 259). Run: -- --host --station --map=base:region --port=24601.
## Verdicts:
##   stood     core/lines.gd took the scene (not the stand-in) and stood it in its square: the node
##             Station_south_ditch is there, with its solid shapes, turned to the line
##   mouth     rays down inside the stair's well meet the stair within 0.15 m of its line (1 m at its
##             foot to the drop at its top); rays 1.6 m outside the hole meet the ground; rays from the
##             well out to 1.5 m past the hole meet the station or the ground at the street's level
##   under     city.under_at says "south_ditch" on the platforms, in the hall and on the stair, and
##             nothing on the street 3 m past the surround
##   the way down  a bot (the host's own player) walks from the street down the stair, along the
##             platform, down its end, onto the track, back off it, up onto the platform, up the stair
##             and onto the street: every leg reached, never lifted, never wet
##   the left way down  the same by the left platform's own stair (item 235: the scene's second
##             stair, turned half round), so nobody need cross the tracks to get out
##   Made fault: --station-break=oneside (the left walk is told to go by the right stair's well,
##   turned: as before item 235, when the left platform had no stair, so "the left way down" FAILS).
##   Made fault: --station-break=fit (the scene is told its drop is 1 m more, so the land does not fit
##   it and the stand-in is built: stood FAILS).
##   signs     (item 352) at each stair's top a lit sign (core/blocks/station_sign.gd) reading the station's
##             own title from the map. Made fault: --station-break=sign (the left one taken out: FAILS).
##   clear     (item 352) no entity within 60 m stands in a well's hole (a works yard's parked car stood on
##             the east stair and fell in, and held the walker 2.2 m down); core/city.gd leaves a block's
##             things out within 3 m of a hole.
##   Made fault: --station-break=things (city.gd puts them out anyway: the car falls in, clear and the
##   way down FAIL).
##   built     (item 352) no block's building stands in any line's opening on the map (core/square.gd's
##             building_in_hole with no margin, over every square an opening reaches), and nothing solid but
##             the station's own stands in South Ditch's stair wells or its lift's box from the pavement up
##             (the works yard's west fence crossed the right stair and ran through the lift's box, Windows 202).
##   Made fault: --station-break=built (core/square.gd puts them up anyway: built FAILS).
## With a window (not --headless) it also saves pictures to .test/station/.
## Ends with STATION: PASS or STATION: FAIL.

const Lines := preload("res://core/lines.gd")
const NAME := "south_ditch"

var main: Node
var failed: Array = []
## Item 352: how much further from the hall's middle the stair starts than the 8 m the places below were written for
## (the scene's stair z0 less 8; 4 since South Ditch stood under its street, its stairs on both pavements).
var zs := 0.0
## Item 352: the scene's ticket hall ({x0, x1, door: [z0, z1], gates: [z0, z1]} in the right side's space), {} if none.
## With one, the walk goes from the stair's foot through its door into the ticket hall, through the fare gates onto
## the platform, and back the same way. Made fault `--station-break=gates`: a wall across the gates.
var ticket: Dictionary = {}


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var lines = city.ways.lines if city.ways != null and city.ways.lines != null else null
	if lines == null:
		print("STATION: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit(1)
		return
	if OS.get_cmdline_user_args().has("--station-break=fit"):
		lines._made = false
		lines.holes.clear()
		lines.halls.clear()
		lines.stations.clear()
		lines.portals.clear()
		lines._carve.clear()
		var keep: Callable = lines.land
		lines.land = func(x: float, z: float) -> float: return float(keep.call(x, z)) + 1.0
		lines._make(city.cell_size)
		lines.land = keep
	lines._make(city.cell_size)
	var s: Dictionary = {}
	for st: Dictionary in lines.stations:
		if st["name"] == NAME:
			s = st
	if s.is_empty():
		print("STATION: FAIL (no station %s on the map's lines)" % NAME)
		get_tree().quit(1)
		return
	var xf: Transform3D = s["xf"]
	var k: Vector2i = s["k"]
	var sr: Dictionary = s.get("stair", {})
	zs = float(sr.get("z0", 8.0)) - 8.0
	var drop := float(s["drop"])
	var start: Vector3 = xf * Vector3(8.7, drop + 0.4, 26.0 + zs)
	# the visitor stands at the test's start before the cells are asked for, so the loader keeps the
	# square around it and does not evict this one while the player is still at the region's start
	var visitor := main.local_player() as Node3D
	if visitor != null:
		visitor.global_position = start
		visitor.set("velocity", Vector3.ZERO)
	var cells: Array = [k, city.cell_of(xf * Vector3(8.7, 0, 14.4 + zs)), city.cell_of(start), city.cell_of(xf * Vector3(-8.7, 0, -14.4 - zs)), city.cell_of(xf * Vector3(-8.7, 0, -26.0 - zs)), city.cell_of(xf * Vector3(0, 0, -40)), city.cell_of(xf * Vector3(0, 0, 40))]
	var node: Node3D = null
	var waited := 0
	while waited < 1200 and node == null:          # (a square is built over several frames: up to 20 s)
		if waited % 30 == 0:
			if visitor != null:                    # keep the visitor at the start and the squares asked for
				visitor.global_position = start
				visitor.set("velocity", Vector3.ZERO)
			for c: Vector2i in cells:
				if not city.is_loaded(c):
					city._load(c)
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			node = _find_station(get_tree().root, "Station_" + NAME)
	for i in 30:
		await get_tree().physics_frame
	if node != null and not node.is_inside_tree():
		print("STATION: the node left the tree before the checks (its square was unloaded); counted as not there")
		node = null
	if node != null:
		ticket = node.get_meta("ticket", {})
	if not ticket.is_empty() and OS.get_cmdline_user_args().has("--station-break=gates"):
		for sd: float in [1.0, -1.0]:
			var wall := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(0.4, 3.0, 8.0)
			cs.shape = bx
			wall.add_child(cs)
			node.add_child(wall)
			wall.position = Vector3(10.35 * sd, 2.5, 5.5 * sd)
		print("STATION made fault: a wall across both lines of fare gates")
		for i in 3:
			await get_tree().physics_frame

	# stood
	var shapes := 0
	if node != null:
		for b in node.find_children("*", "CollisionShape3D", true, false):
			shapes += 1
	var turned := node != null and node.global_transform.basis.z.normalized().dot(xf.basis.z) > 0.999 and node.global_position.distance_to(xf.origin) < 0.05
	_verdict("stood", str(s.get("source", "")).begins_with("scene") and node != null and shapes >= 2 and turned and not sr.is_empty(),
		"%s; the node %s, %d solid shapes, %s; at (%.1f, %.1f, %.1f), drop %.2f m, the land at the mouth %.2f m over the rails" % [
		s.get("source", "?"), "there" if node != null else "NOT THERE", shapes, "turned to the line" if turned else "NOT turned to the line",
		xf.origin.x, xf.origin.y, xf.origin.z, drop, float(lines.land.call((xf * Vector3(8.7, 0, 14.4 + zs)).x, (xf * Vector3(8.7, 0, 14.4 + zs)).z)) - xf.origin.y])

	# signs (item 352): at each stair's top, within 2 m, a lit sign that reads the station's own title
	var want_title := ""
	for rec: Dictionary in (lines.list as Dictionary).values():
		for st2: Dictionary in rec.get("stations", []):
			if str(st2.get("name", "")) == NAME:
				want_title = str(st2.get("title", ""))
	if node != null and OS.get_cmdline_user_args().has("--station-break=sign"):
		for n: Node in node.find_children("SignLeft", "", true, false):
			n.free()
		print("STATION made fault: the left stair's sign taken out")
	var sign_said: Array = []
	var signs_ok := node != null and want_title != ""
	for side: float in [1.0, -1.0]:
		var top: Vector3 = xf * Vector3(8.7 * side, drop, float(sr.get("z1", 24.8)) * side)
		var found := ""
		if node != null:
			for n: Node in node.find_children("*", "Node3D", true, false):
				if n.get("title") != null and n.get("line_color") != null and (n as Node3D).global_position.distance_to(top) < 2.0:
					found = str(n.get("title"))
		signs_ok = signs_ok and found == want_title
		sign_said.append("%s stair's top: %s" % ["the right" if side > 0.0 else "the left", "\"%s\"" % found if found != "" else "NO SIGN"])
	_verdict("signs", signs_ok, "want \"%s\"; %s" % [want_title, "; ".join(sign_said)])
	if failed.has("stood"):
		_end()
		return

	# mouth
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var cast := func(lx: float, lz: float) -> Dictionary:
		var w: Vector3 = xf * Vector3(lx, drop + 3.0, lz)
		return space.intersect_ray(PhysicsRayQueryParameters3D.create(w, w + Vector3.DOWN * (drop + 6.0)))
	var inside := 0
	var inside_of := 0
	var bad: Array = []
	var lx := float(sr["x0"]) + 0.3
	while lx <= float(sr["x1"]) - 0.3:
		var lz := float(sr["z0"]) + 0.5
		while lz <= float(sr["z1"]) - 0.5:
			inside_of += 1
			var hit: Dictionary = cast.call(lx, lz)
			var want: float = xf.origin.y + float(sr["y0"]) + (lz - float(sr["z0"])) * float(sr["slope"])
			if not hit.is_empty() and node.is_ancestor_of(hit["collider"]) and absf(hit["position"].y - want) < 0.15:
				inside += 1
			elif bad.size() < 3:
				bad.append("inside (%.1f, %.1f): %s (want %.2f)" % [lx, lz, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y], want])
			lz += 1.0
		lx += 0.6
	var mk: Dictionary = s["markers"]["mouth"][0]
	var mc: Vector3 = (mk["at"] as Transform3D).origin
	var half: Vector2 = mk["size"] * 0.5
	var street := xf.origin.y + drop
	var mw: Vector3 = xf * mc
	print("STATION the mouth's middle in the world: (%.1f, %.1f), the stair's top end at (%.1f, %.1f), its foot end at (%.1f, %.1f)" % [mw.x, mw.z,
		(xf * Vector3(8.7, 0, float(sr["z1"]))).x, (xf * Vector3(8.7, 0, float(sr["z1"]))).z, (xf * Vector3(8.7, 0, float(sr["z0"]))).x, (xf * Vector3(8.7, 0, float(sr["z0"]))).z])
	var outside := 0
	var outside_of := 0
	var ring := 0
	var ring_of := 0
	var others := {}
	var gx := -half.x - 1.6
	while gx <= half.x + 1.6 + 0.001:
		var gz := -half.y - 1.6
		while gz <= half.y + 1.6 + 0.001:
			var ax := mc.x + gx
			var az := mc.z + gz
			var edge := maxf(absf(gx) - half.x, absf(gz) - half.y)
			var in_well: bool = ax >= float(sr["x0"]) - 0.35 and ax <= float(sr["x1"]) + 0.35 and az >= float(sr["z0"]) - 0.35 and az <= float(sr["z1"])
			var hit: Dictionary = cast.call(ax, az)
			var nm := "" if hit.is_empty() else str(hit["collider"].name)
			var ours: bool = not hit.is_empty() and node.is_ancestor_of(hit["collider"])
			if edge >= 1.55:
				outside_of += 1
				if not hit.is_empty() and absf(hit["position"].y - city.height(hit["position"].x, hit["position"].z)) < 0.3:
					outside += 1               # (the ground, or a block's solid at the street's level: something to stand on, no hole)
					if nm != "Ground":
						others[nm] = int(others.get(nm, 0)) + 1
				elif bad.size() < 6:
					bad.append("1.6 m out (%.1f, %.1f): %s" % [ax, az, "nothing" if hit.is_empty() else "%s at %.2f" % [nm, hit["position"].y]])
			elif not in_well:
				ring_of += 1
				if not hit.is_empty() and (ours or absf(hit["position"].y - street) < 0.3) and hit["position"].y > street - 0.7:
					ring += 1
					if not ours and nm != "Ground":
						others[nm] = int(others.get(nm, 0)) + 1
				elif bad.size() < 9:
					bad.append("the ring (%.1f, %.1f), %.1f m past the hole: %s (the street %.2f)" % [ax, az, edge, "NOTHING" if hit.is_empty() else "%s at %.2f" % [nm, hit["position"].y], street])
			gz += 0.5
		gx += 0.5
	_verdict("mouth", inside_of > 0 and inside == inside_of and outside_of > 0 and outside == outside_of and ring_of > 0 and ring == ring_of,
		"the mouth %.1f x %.1f m, the street %.2f m over the rails; inside the well %d of %d rays meet the stair on its line; 1.6 m outside the hole %d of %d meet the ground; from the well to 1.5 m past the hole %d of %d meet the station or the ground at the street's level (of these, a block's solids at the street's level: %s)%s" % [
		half.x * 2.0, half.y * 2.0, drop, inside, inside_of, outside, outside_of, ring, ring_of, others if others else "none", ("; " + "; ".join(bad)) if bad else ""])

	# under
	var asks := {"the right platform": Vector3(5.5, 1.1, -10.0), "the left platform": Vector3(-6.0, 1.1, 10.0), "the track": Vector3(1.8, 0.1, 0.0),
		"the stair halfway": Vector3(8.7, 1.0 + (14.4 - 8.0) * 0.5 + 0.1, 14.4 + zs), "the stair's top": Vector3(8.7, drop - 0.2, 20.4 + zs),
		"the left stair halfway": Vector3(-8.7, 1.0 + (14.4 - 8.0) * 0.5 + 0.1, -14.4 - zs), "the left stair's top": Vector3(-8.7, drop - 0.2, -20.4 - zs)}
	var u_ok := 0
	var u_said: Array = []
	for key: String in asks:
		var u: Dictionary = city.under_at(xf * asks[key])
		if str(u.get("station", "")) == NAME:
			u_ok += 1
		u_said.append("%s %s" % [key, u.get("station", "NOT under") if not u.is_empty() else "NOT under"])
	var past: Vector3 = xf * Vector3(8.7, drop + 0.2, 31.0 + zs)
	var u_street: Dictionary = city.under_at(past)
	u_said.append("the street 3 m past the surround %s" % ("not under" if u_street.is_empty() else "UNDER " + str(u_street)))
	var past_l: Vector3 = xf * Vector3(-8.7, drop + 0.2, -31.0 - zs)
	var u_street_l: Dictionary = city.under_at(past_l)
	u_said.append("the street 3 m past the left surround %s" % ("not under" if u_street_l.is_empty() else "UNDER " + str(u_street_l)))
	_verdict("under", u_ok == asks.size() and u_street.is_empty() and u_street_l.is_empty(), "; ".join(u_said))

	# the way down, by the right stair and (item 235) by the left one, the same walk turned half round
	var trains: Node = main.get("trains")
	if trains != null:
		trains.process_mode = Node.PROCESS_MODE_DISABLED
		for key in trains.shown.keys():
			for body: Node in trains.shown[key]:
				body.queue_free()
		trains.shown.clear()
		# Their riders too (Windows 587): taken away with no car, they stood on the track 1.4 m over the rails
		# and held the walker there ("STATION held by: .../pedestrian16", the way down 18.2 m short).
		for key in trains.riders.keys():
			for r in trains.riders[key]:
				if is_instance_valid(r):
					r.queue_free()
		trains.riders.clear()
	await _way_down(city, xf, drop, 1.0, "the way down")
	if OS.get_cmdline_user_args().has("--station-break=oneside"):
		var gone := 0
		for n: Node in node.find_children("StairLeft*", "", true, false):
			n.queue_free()
			gone += 1
		print("STATION made fault: the left stair taken out (%d nodes)" % gone)
		for i in 3:
			await get_tree().physics_frame
	await _way_down(city, xf, drop, -1.0, "the left way down")
	var lift_at: Dictionary = node.get_meta("lift", {})
	if not lift_at.is_empty():
		await _by_lift(city, xf, drop, node, lift_at)
	var passage: Dictionary = node.get_meta("passage", {})
	if not passage.is_empty() and not ticket.is_empty():
		await _across(city, xf, drop, node, passage)

	# clear (item 352): nothing the map puts out (a block's parked car, a bin) stands in or has fallen into a well
	var ents: Node = main.get_node_or_null("Entities")
	var in_well: Array = []
	var near := 0
	if ents != null:
		for e: Node in ents.get_children():
			var sc: Script = e.get_script()
			var person: bool = e is CharacterBody3D or (sc != null and sc.resource_path == "res://core/npc.gd")
			if not (e is Node3D) or person or (e as Node3D).global_position.distance_to(xf.origin) > 60.0:
				# (people walk the stairs and stand at the rails on purpose; things are what must keep out)
				continue
			near += 1
			var p: Vector3 = (e as Node3D).global_position
			if not lines.hole_at(p.x, p.z).is_empty():
				in_well.append("%s at (%.1f, %.1f) %.2f m over the rails" % [e.name, p.x, p.z, p.y - xf.origin.y])
	_verdict("clear", ents != null and in_well.is_empty(), "%d things within 60 m; in a well: %s; left off the holes by the map: %d" % [
		near, ", ".join(in_well) if not in_well.is_empty() else "none", int(city.stats.get("things_left_off_holes", 0))])

	# built (item 352): no block's building stands in a line's opening anywhere on the map (the exact opening, no
	# margin: core/square.gd keeps them HOLE_KEEP further off), and at this station nothing solid but its own stands
	# in its openings (its stair wells, its lift's glass box) from the pavement to 2.4 m over it
	var b_in_hole: Array = []
	var b_looked := {}
	var b_cs: float = city.cell_size
	for b_h: Dictionary in lines.holes:
		var b_r: Rect2 = b_h["aabb"]
		for kx in range(floori((b_r.position.x + b_cs * 0.5) / b_cs), floori((b_r.end.x + b_cs * 0.5) / b_cs) + 1):
			for kz in range(floori((b_r.position.y + b_cs * 0.5) / b_cs), floori((b_r.end.y + b_cs * 0.5) / b_cs) + 1):
				var b_k := Vector2i(kx, kz)
				var b_cell = city.cell_at(b_k)
				if b_looked.has(b_k) or b_cell == null or not (b_cell as Dictionary).has("block"):
					continue
				b_looked[b_k] = true
				var b_o: Vector3 = city.origin(b_k)
				for b_bl: Dictionary in city._on_land(b_k).get("buildings", []):
					var b_bp: Array = b_bl.get("pos", [0, 0, 0])
					var b_bs: Array = b_bl.get("size", [10, 4, 10])
					var b_hit: Dictionary = city.building_in_hole(b_o.x + float(b_bp[0]), b_o.z + float(b_bp[2]), float(b_bs[0]) * 0.5, float(b_bs[2]) * 0.5, 0.0)
					if not b_hit.is_empty():
						b_in_hole.append("%s of square %s in %s's %s at (%.1f, %.1f)" % [b_bl.get("id", "?"), b_k, b_hit["of"], b_hit["kind"], b_o.x + float(b_bp[0]), b_o.z + float(b_bp[2])])
	var b_space2: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var b_mine := 0
	var b_street_y: float = xf.origin.y + drop
	for b_h: Dictionary in lines.holes:
		if str(b_h["of"]) != NAME:
			continue
		b_mine += 1
		var b_half: Vector2 = b_h["half"]
		var b_box := BoxShape3D.new()
		b_box.size = Vector3(maxf(b_half.x * 2.0 - 0.6, 0.2), 2.0, maxf(b_half.y * 2.0 - 0.6, 0.2))
		var b_ax: Vector2 = b_h["ax"]
		var b_az: Vector2 = b_h["az"]
		var b_q := PhysicsShapeQueryParameters3D.new()
		b_q.shape = b_box
		b_q.transform = Transform3D(Basis(Vector3(b_ax.x, 0, b_ax.y), Vector3.UP, Vector3(b_az.x, 0, b_az.y)), Vector3(b_h["c"].x, b_street_y + 1.4, b_h["c"].y))
		b_q.collide_with_areas = false
		for b_got: Dictionary in b_space2.intersect_shape(b_q, 64):
			var b_body := b_got["collider"] as Node
			if b_body == null or not (b_body is StaticBody3D) or node.is_ancestor_of(b_body):
				continue      # (the station's own railings, surround, glass b_box and signs stand there on purpose; people and cars move)
			b_in_hole.append("%s stands in %s's %s by (%.1f, %.1f), from the pavement up" % [str(b_body.get_path()), NAME, b_h["kind"], b_h["c"].x, b_h["c"].y])
	_verdict("built", b_mine > 0 and b_in_hole.is_empty(), "%d squares the map's %d openings reach, %d of them %s's; standing in one: %s; left off them by the map: %d, drawn back off them: %d" % [
		b_looked.size(), lines.holes.size(), b_mine, NAME, "; ".join(b_in_hole) if not b_in_hole.is_empty() else "none", int(city.stats.get("buildings_left_off_holes", 0)), int(city.stats.get("buildings_drawn_off_holes", 0))])
	if DisplayServer.get_name() != "headless":
		await _pictures(xf, drop)
	_end()


## The walk from the street down a stair, along its platform, onto the track and back, and up to the street:
## `side` 1 the right stair, -1 the left (item 235: the same turned half round about the hall's middle).
func _way_down(city: Node, xf: Transform3D, drop: float, side: float, title: String) -> void:
	var me: Node = main.local_player()
	var lw := func(x: float, z: float) -> Vector3: return xf * Vector3(x * side, 0.0, z * side)
	var start: Vector3 = xf * Vector3(8.7 * side, drop + 0.4, (26.0 + zs) * side)
	var legs: Array = [
		["onto the surround", lw.call(8.7, 22.0 + zs), 10.0],
		["down the stair", lw.call(8.7, 6.0 + zs), 25.0],
	]
	var back: Array = [
		["along it to the stair", lw.call(8.7, 7.0 + zs), 25.0],
		["up the stair to the street", lw.call(8.7, 25.0 + zs), 25.0],
	]
	if not ticket.is_empty():
		# street, stair, ticket hall, gates, platform (item 352), and back the same way
		var dz: float = (float(ticket["door"][0]) + float(ticket["door"][1])) * 0.5
		var gz: float = (float(ticket["gates"][0]) + float(ticket["gates"][1])) * 0.5
		var tx: float = float(ticket["x0"]) + 2.0
		# (a leg ends within 0.6 m of its point, and a gate's lane is 1 m: so the walker lines up with the middle
		# lane a few metres off, as a player would, before it walks through)
		var hx: float = float(ticket["x0"]) + 4.0          # (4, not 5, since the passage's stair took the far side: its railing is 5.4 m in)
		legs = [
			["onto the surround", lw.call(8.7, 22.0 + zs), 10.0],
			["down the stair to its foot", lw.call(8.7, dz), 25.0],
			["through the door into the ticket hall", lw.call(tx, dz), 10.0],
			["across the ticket hall towards the gates", lw.call(hx, gz), 10.0],
			["lined up with a gate", lw.call(tx + 0.7, gz), 10.0],
			["through the fare gates onto the platform", lw.call(5.0, gz), 10.0],
		]
		back = [
			["along it towards the gates", lw.call(5.0, gz), 25.0],
			["lined up with a gate", lw.call(7.8, gz), 10.0],
			["back through the gates", lw.call(hx, gz), 10.0],
			["across to the stair's door", lw.call(tx, dz), 10.0],
			["into the stair", lw.call(8.7, dz), 10.0],
			["up the stair to the street", lw.call(8.7, 25.0 + zs), 25.0],
		]
	legs += [
		["along the platform", lw.call(8.7, -30.0), 25.0],
		["down its end", lw.call(8.7, -39.0), 10.0],
		["onto the track", lw.call(1.8, -39.0), 10.0],
		["along the track", lw.call(1.8, 0.0), 30.0],
		["back to the end", lw.call(1.8, -39.0), 30.0],
		["off the track", lw.call(8.7, -39.0), 10.0],
		["up onto the platform", lw.call(8.7, -30.0), 10.0],
	]
	legs += back
	await _walk_legs(city, xf, start, legs, title, -3.0)


## Walk the host's own player from `start` along `legs` ([what, the point, seconds]); the verdict `title` holds when
## every leg is reached, never lifted, never wet, never lower than `low` m over the rails, and it ends on the street.
func _walk_legs(city: Node, xf: Transform3D, start: Vector3, legs: Array, title: String, low: float) -> void:
	var me: Node = main.local_player()
	var held := 0
	while held < 30:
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
			# (item 354: the water over this very point, so a dry room below the map's water level is not wet; the
			# passage under the tracks lies below it)
			if str(me.stance) in ["swim", "dive"] or me.global_position.y < city.water_over(me.global_position):
				wet += 1
			if me.lifted != lifted0 or me.global_position.y < xf.origin.y + low:
				break
		Input.action_release("move_fwd")
		if not reached and me is CharacterBody3D:
			# what holds the walker, said with the verdict (item 352: the right stair's walk stopped and nothing said why)
			var hit: Array = []
			for k in (me as CharacterBody3D).get_slide_collision_count():
				var c: KinematicCollision3D = (me as CharacterBody3D).get_slide_collision(k)
				var o: Object = c.get_collider()
				hit.append("%s at (%.1f, %.2f, %.1f) normal (%.2f, %.2f, %.2f)" % [str(o.get_path()) if o is Node else str(o), c.get_position().x, c.get_position().y - xf.origin.y, c.get_position().z, c.get_normal().x, c.get_normal().y, c.get_normal().z])
			print("STATION held by: ", "; ".join(hit) if not hit.is_empty() else "nothing it touches")
		for i in 3:
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		var p2: Vector3 = me.global_position
		said_l.append("%s %s in %.1f s (at %.2f m over the rails)" % [leg[0], "reached" if reached else "NOT REACHED (%.1f m short)" % Vector2(target.x - p2.x, target.z - p2.z).length(),
			(Time.get_ticks_msec() - t0) / 1000.0, p2.y - xf.origin.y])
		if not reached or me.lifted != lifted0:
			ok = false
			break
	var end: Vector3 = me.global_position
	var on_street: bool = absf(end.y - city.height(end.x, end.z)) < 0.7 and city.under_at(end + Vector3.UP * 0.1).is_empty()
	_verdict(title, ok and on_street and wet == 0 and me.lifted == lifted0,
		"from (%.0f, %.0f) %.2f m up; %s; lifted %d times, wet %d frames; the lowest %.2f m over the rails; ends %s" % [
		start.x, start.z, start.y, "; ".join(said_l), me.lifted - lifted0, wet, lowest - xf.origin.y, "on the street" if on_street else "NOT on the street (%.2f m over the land)" % (end.y - city.height(end.x, end.z))])


## Item 352, the lift (core/blocks/lift.gd) from the pavement to the right ticket hall:
##   lift      with the car away, a walker pushing at the top landing's door stays on the street (the shaft is shut);
##             then waits for the car, rides it down, walks out into the ticket hall, through the gates onto the
##             platform, back, rides up and walks out onto the street: every leg reached, never lifted, never wet.
##   Made fault: --station-break=liftdoor (the landing doors stay open: the walker falls down the shaft, FAILS).
func _by_lift(city: Node, xf: Transform3D, drop: float, node: Node3D, at: Dictionary) -> void:
	var lift: Node = null
	for n: Node in node.find_children("*", "Node3D", true, false):
		if n.has_method("open_at") and n.has_method("height_at"):
			lift = n
	if lift == null:
		_verdict("lift", false, "the scene has lift metadata but no lift node (core/blocks/lift.gd)")
		return
	if OS.get_cmdline_user_args().has("--station-break=liftdoor"):
		lift.doors_stuck_open = true
		print("STATION made fault: the lift's landing doors stay open")
	var me: Node = main.local_player()
	var lw := func(x: float, z: float) -> Vector3: return xf * Vector3(x, 0.0, z)
	var lx := float(at["x"])
	var lz := float(at["z"])
	var front := float(at["door_x"]) - 1.5           # 1.5 m out from the shaft's door, on the pavement or in the ticket hall
	var lifted0: int = me.lifted
	var said: Array = []
	var wet := [0]
	# 1. the car at the bottom: the top door keeps a walker out of the shaft
	await _lift_wait(lift, 0, 3.0)
	me.global_position = xf * Vector3(front, drop + 0.4, lz)
	me.velocity = Vector3.ZERO
	for i in 20:
		await get_tree().physics_frame
	var pushed: bool = await _walk(me, city, lw.call(lx, lz), 3.0, wet)
	var y_kept: float = me.global_position.y - xf.origin.y
	var kept := not pushed and y_kept > drop - 0.5
	said.append("pushing at the top door with the car below: %s (at %.2f m over the rails)" % ["kept out" if kept else "GOT IN", y_kept])
	var ok := kept
	# 2. down by the lift, through the ticket hall and the gates to the platform, back, and up
	var gz := 5.5
	var tx := 12.5
	if not ticket.is_empty():
		gz = (float(ticket["gates"][0]) + float(ticket["gates"][1])) * 0.5
		tx = float(ticket["x0"]) + 2.0
	var plan: Array = [
		["wait", 1], ["back to the top door", lw.call(front, lz), 10.0], ["into the car at the street", lw.call(lx, lz), 6.0],
		["ride", 0, float(at["bottom"])], ["out into the ticket hall", lw.call(front, lz), 6.0],
		["across the ticket hall", lw.call(tx + 2.0, gz), 10.0], ["lined up with a gate", lw.call(tx + 0.7, gz), 10.0],
		["through the gates onto the platform", lw.call(5.0, gz), 10.0], ["lined up to go back", lw.call(7.8, gz), 10.0],
		["back through the gates", lw.call(tx + 2.0, gz), 10.0], ["to the lift's door below", lw.call(front, lz), 10.0],
		["wait", 0], ["into the car below", lw.call(lx, lz), 6.0], ["ride", 1, float(at["top"])],
		["out onto the pavement", lw.call(front, lz), 6.0],
	]
	for step: Array in plan:
		if not ok:
			break
		if step[0] == "wait":
			await _lift_wait(lift, int(step[1]), 4.0)
			continue
		if step[0] == "ride":
			await _lift_wait(lift, int(step[1]), 0.0)
			for i in 30:
				await get_tree().physics_frame
			var y: float = me.global_position.y - xf.origin.y
			var there := absf(y - float(step[2])) < 0.3
			said.append("rode to %s: %s (%.2f m over the rails)" % ["the ticket hall" if int(step[1]) == 0 else "the street", "there" if there else "NOT THERE", y])
			ok = ok and there
			continue
		var t0 := Time.get_ticks_msec()
		var reached: bool = await _walk(me, city, step[1], float(step[2]), wet)
		said.append("%s %s in %.1f s" % [step[0], "reached" if reached else "NOT REACHED", (Time.get_ticks_msec() - t0) / 1000.0])
		ok = ok and reached and me.lifted == lifted0
	var end: Vector3 = me.global_position
	var on_street: bool = absf(end.y - city.height(end.x, end.z)) < 0.7 and city.under_at(end + Vector3.UP * 0.1).is_empty()
	_verdict("lift", ok and on_street and wet[0] == 0 and me.lifted == lifted0,
		"%s; lifted %d times, wet %d frames; ends %s" % ["; ".join(said), me.lifted - lifted0, wet[0], "on the street" if on_street else "NOT on the street (%.2f m over the land)" % (end.y - city.height(end.x, end.z))])


## Item 352, the passage between the ticket halls under the tracks:
##   across    from the right pavement down the right stair, through its door into the right ticket hall, down the
##             passage's stair, along the passage under the tracks, up the other stair into the left ticket hall,
##             through the left stair's door and up it onto the left pavement: across the road under it (the legs
##             go nowhere near the track), never lower than 0.5 m under the passage's floor, never lifted, never wet.
##   Made fault: --station-break=passage (a wall across the passage under the middle of the tracks: FAILS).
func _across(city: Node, xf: Transform3D, drop: float, node: Node3D, at: Dictionary) -> void:
	if OS.get_cmdline_user_args().has("--station-break=passage"):
		var wall := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(0.4, 3.0, float(at["half"]) * 2.0 + 0.4)
		cs.shape = bx
		wall.add_child(cs)
		node.add_child(wall)
		wall.position = Vector3(0.0, float(at["floor"]) + 1.5, 0.0)
		print("STATION made fault: a wall across the passage under the tracks")
		for i in 3:
			await get_tree().physics_frame
	var ps: Dictionary = at["stair"]
	var px: float = (float(ps["x0"]) + float(ps["x1"])) * 0.5
	var top_z: float = float(ps["z1"]) + 1.2               # on the ticket hall's floor, past the stair's top
	var foot_z: float = float(ps["z0"]) - 0.6              # in the passage, past the stair's foot
	var dz: float = (float(ticket["door"][0]) + float(ticket["door"][1])) * 0.5
	var tx: float = float(ticket["x0"]) + 2.0
	var mid: float = float(ps["x0"]) - 2.2                 # in the passage, clear of the stair's inside wall
	var R := func(x: float, z: float) -> Vector3: return xf * Vector3(x, 0.0, z)
	var L := func(x: float, z: float) -> Vector3: return xf * Vector3(-x, 0.0, -z)
	var legs: Array = [
		["onto the right surround", R.call(8.7, 22.0 + zs), 10.0],
		["down the right stair to its foot", R.call(8.7, dz), 25.0],
		["through its door into the right ticket hall", R.call(tx, dz), 10.0],
		["clear of the lift", R.call(tx + 0.5, top_z), 10.0],
		["to the top of the stair down to the passage", R.call(px, top_z), 10.0],
		["down it into the passage", R.call(px, foot_z), 15.0],
		["out of the stair's foot", R.call(mid, foot_z), 10.0],
		["along the passage under the tracks", L.call(mid, foot_z), 25.0],
		["to the other stair's foot", L.call(px, foot_z), 10.0],
		["up it into the left ticket hall", L.call(px, top_z), 15.0],
		["clear of the stair's top", L.call(tx + 0.5, top_z), 10.0],
		["to the left stair's door", L.call(tx, dz), 10.0],
		["into the left stair", L.call(8.7, dz), 10.0],
		["up it onto the left pavement", L.call(8.7, 25.0 + zs), 25.0],
	]
	await _walk_legs(city, xf, xf * Vector3(8.7, drop + 0.4, 26.0 + zs), legs, "across", float(at["floor"]) - 0.5)


## Wait (up to two of its rounds) until the lift's door at a landing is fully open with at least `left` seconds of it to go.
func _lift_wait(lift: Node, level: int, left: float) -> void:
	var frames := 0
	var limit := int(float(lift.cycle()) * 2.0 * 60.0)
	while frames < limit:
		var t: float = lift.now()
		if float(lift.open_at(t, level)) >= 1.0 and float(lift.open_at(t + left, level)) >= 1.0:
			return
		var me: Node = main.local_player()
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		frames += 1


## Walk the local player towards a place (flat) for up to `secs`; true when within 0.6 m. Counts frames in water in wet[0].
func _walk(me: Node, city: Node, target: Vector3, secs: float, wet: Array) -> bool:
	var frames := 0
	var reached := false
	Input.action_press("move_fwd")
	while frames < int(secs * 60.0):
		var p: Vector3 = me.global_position
		var to := Vector2(target.x - p.x, target.z - p.z)
		if to.length() < 0.6:
			reached = true
			break
		me.rotation.y = atan2(-to.x, -to.y)
		me.stamina = 1.0
		await get_tree().physics_frame
		frames += 1
		if str(me.stance) in ["swim", "dive"] or me.global_position.y < city.water_over(me.global_position):
			wet[0] += 1
	Input.action_release("move_fwd")
	for i in 3:
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	return reached


func node_has_passage() -> bool:
	var n := _find_station(get_tree().root, "Station_" + NAME)
	return n != null and not (n.get_meta("passage", {}) as Dictionary).is_empty()


func _find_station(root: Node, nm: String) -> Node3D:
	if root == null:
		return null
	var found := root.find_children(nm, "Node3D", true, false)
	return found[0] as Node3D if not found.is_empty() else null


## Pictures from a camera of our own: the street over the mouth, down the stair, the hall both ways.
func _pictures(xf: Transform3D, drop: float) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/station"))
	var me: Node = main.local_player()
	me.global_position = xf * Vector3(-8.0, 1.2, 30.0)          # (out of the way, on the far platform)
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var views := {
		"above": [Vector3(0.5, drop + 60.0, 0.0), Vector3(0.0, drop, 0.0)],
		"street": [Vector3(15.5, drop + 2.2, 31.0 + zs), Vector3(8.7, drop - 1.5, 15.0 + zs)],
		"stair": [Vector3(8.7, drop + 1.6, 22.0 + zs), Vector3(8.7, 1.5, 6.0 + zs)],
		"hall": [Vector3(-6.5, 2.7, -36.0), Vector3(2.0, 1.5, 20.0)],
		"platform": [Vector3(6.0, 2.6, 34.0), Vector3(7.0, 1.4, -20.0)],
		"left_street": [Vector3(-15.5, drop + 2.2, -31.0 - zs), Vector3(-8.7, drop - 1.5, -15.0 - zs)],
		"left_stair": [Vector3(-8.7, 1.0 + 1.7, 2.0 - zs), Vector3(-8.7, 4.0, -16.0 - zs)],
	}
	if not ticket.is_empty():          # item 352: the ticket hall from the stair's door, its gates, and its map
		views["ticket_hall"] = [Vector3(11.2, 2.7, 13.6), Vector3(16.5, 1.6, -5.0)]
		views["ticket_gates"] = [Vector3(17.0, 2.6, 11.0), Vector3(10.3, 1.4, 4.0)]
		views["ticket_map"] = [Vector3(14.0, 2.6, 4.0), Vector3(14.0, 2.4, -6.0)]
	var lift_at: Dictionary = _find_station(get_tree().root, "Station_" + NAME).get_meta("lift", {})
	if not lift_at.is_empty():          # item 352: the lift's glass box from the pavement, and its door in the ticket hall
		views["lift_street"] = [Vector3(10.8, drop + 1.7, 19.0), Vector3(15.9, drop + 1.4, 12.0)]
		views["lift_door"] = [Vector3(11.4, drop + 1.7, 7.8), Vector3(14.4, drop + 1.3, 12.0)]
		views["lift_hall"] = [Vector3(11.0, 2.6, 5.0), Vector3(14.5, 2.0, 12.0)]
	if node_has_passage():              # item 352: the stair down to the passage from the ticket hall, and the passage under the tracks
		views["passage_hall"] = [Vector3(12.0, 2.7, 10.5), Vector3(17.2, 0.6, 2.0)]
		views["passage_stair"] = [Vector3(17.2, 2.8, 9.8), Vector3(17.35, -2.4, -0.5)]
		views["passage"] = [Vector3(15.0, -1.7, -1.3), Vector3(-14.0, -2.3, 0.8)]
	for key: String in views:
		cam.global_transform = Transform3D(Basis(), xf * views[key][0]).looking_at(xf * views[key][1], Vector3.UP)
		for i in 40:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png("res://.test/station/%s.png" % key)
		print("STATION picture: .test/station/%s.png" % key)
	# Item 235: a train at the platform, the gap between its doors and the edge. The trains run again, and
	# the camera waits (up to 120 s) for one standing with its doors open here, then looks along the edge.
	var trains: Node = main.get("trains")
	if trains != null:
		trains.process_mode = Node.PROCESS_MODE_INHERIT
		var waited := 0
		var shot := false
		while waited < 7200 and not shot:
			await get_tree().process_frame
			waited += 1
			if waited % 30 != 0:
				continue
			for key in trains.shown.keys():
				for body: Node in trains.shown[key]:
					if body is Node3D and is_instance_valid(body) and (body as Node3D).global_position.distance_to(xf.origin) < 25.0 and float(body.get_meta("door", 0.0)) > 0.9:
						var q: Vector3 = xf.affine_inverse() * (body as Node3D).global_position
						var sd := 1.0 if q.x > 0.0 else -1.0
						for view: Array in [["gap", Vector3(sd * 3.9, 2.4, q.z + 12.0), Vector3(sd * 3.3, 1.0, q.z - 6.0)], ["gap_low", Vector3(sd * 3.6, 1.6, q.z + 2.6), Vector3(sd * 3.2, 0.6, q.z - 2.0)]]:
							cam.global_transform = Transform3D(Basis(), xf * (view[1] as Vector3)).looking_at(xf * (view[2] as Vector3), Vector3.UP)
							for i in 20:
								await get_tree().process_frame
							get_viewport().get_texture().get_image().save_png("res://.test/station/%s.png" % view[0])
							print("STATION picture: .test/station/%s.png (a train's car at %.1f along, its doors open)" % [view[0], q.z])
						shot = true
						break
				if shot:
					break
		if not shot:
			print("STATION picture: no train stood with its doors open here in 120 s, so no picture of the gap")
	for c in hud:
		c.visible = true
	cam.queue_free()


func _verdict(name: String, ok: bool, text: String) -> void:
	if not ok:
		failed.append(name)
	print("STATION %s: %s %s" % [name, "ok." if ok else "FAILED.", text])


func _end() -> void:
	print("STATION: PASS" if failed.is_empty() else "STATION: FAIL: " + "; ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)
