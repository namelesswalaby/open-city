extends Node
## Development tool: kerbs a car feels (core/ways.gd, _kerb_solid).
##     -- --host --kerbs --map=base:region          (no window; about a minute)
##     ... --kerbs-none                              the kerbs' shapes taken away: it must FAIL
##     ... --kerbs-no-gap                            no junction cut (core/ways.gd cut_junctions off): kerbs solid across junctions' mouths: it must FAIL
##     ... --kerbs-no-gap --kerbs-in-lanes           and on another way's paving too (core/ways.gd kerb_clear off): FAIL, with
##                                                   shapes counted on a way's paving (region.json has none outside the gaps)
##     ... --kerbs-nogrind                           the kerbs' lips not marked as edges a board grinds: it must FAIL
##     ... --kerbs-trace                            the cars' path, every few steps
##     ... --kerbs-body-fault                       every square's kerbs counted as costing a body of their own: it must FAIL
## Finds a straight kerbed stretch of a way (an avenue) on land with clear pavement, and
## drives an empty car at its kerb twice:
##   1. fast, FAST m/s at FAST_ANGLE degrees to the kerb: it rides up and over onto the
##      pavement: when its middle is over the middle of the pavement it stands at
##      least RISE of the kerb's height higher than on the road, and has kept KEEP of its speed;
##   1b. (item 80) MID m/s at MID_ANGLE degrees: it gets over onto the pavement, RISE of the
##      kerb's height higher (a kerb a car cannot cross at 10 m/s is a fault);
##   2. slow, SLOW m/s at SLOW_ANGLE degrees: it is turned away by the kerb: it ends running
##      along it or away from it, and its middle never gets onto the pavement.
##   3. (item 228) runs 1b and 2 cost the car no harm: the map's own kerb at town speeds
##      does nothing (run 1, at 20 m/s, is listed, not judged).
## Then the bodies: every square of the map with a kerbed way is built twice off the tree,
## its kerbs solid and not, and the bodies and kerb shapes it has are counted. A kerb must
## cost a square no body (it goes into the square's WayThings body, or its lamps' or decks'),
## except one whose ways have no body at all (a town's streets on the land): one, no more.
## Ends with KERBS: PASS or KERBS: FAIL (n).

const FAST := 20.0
const FAST_ANGLE := 30.0
const MID := 10.0                # item 80: a kerb a car's wheels cannot cross at 10 m/s is a fault
const MID_ANGLE := 45.0
const SLOW := 5.0
const SLOW_ANGLE := 8.0
const RISE := 0.6
const KEEP := 0.6

var main: Node
var city: Node
var me: Node3D
var failed := 0
var none := false
var trace := false
var body_fault := false


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	none = OS.get_cmdline_user_args().has("--kerbs-none")
	trace = OS.get_cmdline_user_args().has("--kerbs-trace")
	body_fault = OS.get_cmdline_user_args().has("--kerbs-body-fault")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	if city.ways == null or city.ways.list.is_empty():
		_say(false, "the map %s has no ways (run it with --map=base:region)" % main.map_id)
		_end()
		return
	if none:
		city.ways.kerb_solid = false
	if OS.get_cmdline_user_args().has("--kerbs-no-gap"):
		city.ways.kerb_gap = false
		city.ways.cut_junctions = false      # (and no junction cut: the kerbs run on across the mouths)
	if OS.get_cmdline_user_args().has("--kerbs-in-lanes"):
		city.ways.kerb_clear = false
	if OS.get_cmdline_user_args().has("--kerbs-nogrind"):
		city.ways.kerb_grind_marks = false   # (the kerbs' lips not marked as edges to grind: that check must FAIL)
	_bodies()
	# A straight kerbed stretch on land: the longest piece alone in its square.
	var best := {}
	var best_len := 0.0
	for k: Vector2i in city.ways.in_cell:
		var pieces: Array = city.ways.strips(k)
		if pieces.size() != 1:
			continue
		var p: Dictionary = pieces[0]
		if p["deck"] or not city.ways.look_of(str(p["kind"])).get("kerb") is Dictionary:
			continue
		var line: PackedVector3Array = p["line"]
		var run_len := Vector2(line[0].x, line[0].z).distance_to(Vector2(line[1].x, line[1].z))
		if run_len > best_len and absf(line[1].y - line[0].y) < run_len * 0.03:
			best_len = run_len
			best = p
			best["square"] = k
	_say(best_len >= 40.0, "a straight kerbed stretch on level land: %s of %s in %s, %.0f m" % [best.get("kind", "none"), best.get("name", ""), best.get("square", ""), best_len])
	if best_len < 40.0:
		_end()
		return
	var k: Vector2i = best["square"]
	var look: Dictionary = city.ways.look_of(str(best["kind"]))
	var kerb: Dictionary = look["kerb"]
	var kerb_h := float(kerb.get("height", 0.15))
	var paved := float(best["width"]) * 0.5 + float(look.get("shoulder", city.ways.VERGE))
	var outer := paved + float(kerb.get("width", 0.3)) + float(kerb.get("pavement", 0.0))
	var line: PackedVector3Array = best["line"]
	var along := (line[1] - line[0]) * Vector3(1, 0, 1)
	along = along.normalized()
	var right: Vector3 = (best["across"][0] as Vector3) * Vector3(1, 0, 1)
	right = right.normalized()
	me.global_position = main.ground(city.origin(k) + Vector3(0, 1.5, 0)) + right * -30.0 + Vector3.UP * 25.0
	me.set_physics_process(false)
	city.refresh(true)
	var waited := 0.0
	while not _loaded_round(k) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.0)
	var shapes := 0
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var c = city._have(k + Vector2i(dx, dz))
			if c == null or c["root"] == null or (not none and Vector2i(dx, dz) != Vector2i.ZERO):
				continue
			for body in c["root"].get_children():
				for cs in body.get_children():
					if cs is CollisionShape3D and cs.name.begins_with("Kerb"):
						if none:
							cs.queue_free()
						shapes += 1
	if none:
		print("KERBS --kerbs-none: %d kerb shapes taken away from %s and the squares round it" % [shapes, k])
	else:
		_say(shapes > 0, "the square %s has %d kerb shapes (built in %.1f s)" % [k, shapes, waited])
		# Its kerbs' lips are edges a board grinds (core/skate.gd): on the body that holds
		# the kerbs, joined into runs, every point on a kerb's top.
		var c0 = city._have(k)
		var runs := 0
		var longest := 0.0
		for body in c0["root"].get_children():
			if body.has_meta("kerbs") and body.has_meta("grind") and body.is_in_group("grinds"):
				for edge in body.get_meta("grind"):
					runs += 1
					var l := 0.0
					for i in edge.size() - 1:
						l += (edge[i] as Vector3).distance_to(edge[i + 1])
					longest = maxf(longest, l)
		_say(runs > 0 and longest >= 10.0, "the square %s's kerbs are edges to grind: %d runs, the longest %.1f m (10 or more)" % [k, runs, longest])
	await _wait(0.3)
	# Which side's kerb, and where along: a spot whose pavement is clear for the fast car.
	var mid := (line[0] + line[1]) * 0.5
	var spot := Vector3.INF
	var side := 0.0
	for t in [0.0, 6.0, -6.0, 12.0, -12.0, 3.0, -3.0, 9.0, -9.0]:
		for s: float in [1.0, -1.0]:
			var at: Vector3 = mid + along * float(t)
			if _clear(at, s * right, along, paved, outer, kerb_h):
				spot = at
				side = s
				break
		if spot != Vector3.INF:
			break
	_say(spot != Vector3.INF, "a stretch of kerb with clear pavement behind it to drive at: %s, the %s side" % [spot, "right" if side > 0.0 else "left"])
	if spot == Vector3.INF:
		_end()
		return
	var toward := right * side
	var road_y: float = main.ground(Vector3(spot.x, 0.0, spot.z)).y

	# --- fast: up and over ---
	var fast := await _drive(spot, along, toward, FAST, FAST_ANGLE, paved, float(kerb.get("width", 0.3)), outer, kerb_h)
	_say(fast["reached"] and fast["rise"] >= kerb_h * RISE and fast["kept"] >= KEEP,
		"a car at %.0f m/s, %.0f degrees to the kerb, rides up and over onto the pavement: its middle over the middle of the pavement %s, standing %.2f m higher than on the road (a %.2f m kerb; %.2f wanted), %.0f%% of its speed kept (%.0f%% wanted)" % [
			FAST, FAST_ANGLE, fast["reached"], fast["rise"], kerb_h, kerb_h * RISE, fast["kept"] * 100.0, KEEP * 100.0])

	# --- item 80: at MID m/s, MID_ANGLE degrees, the wheels still get over (a kerb a car cannot cross is a fault) ---
	var over := await _drive(spot, along, toward, MID, MID_ANGLE, paved, float(kerb.get("width", 0.3)), outer, kerb_h)
	_say(over["reached"] and over["rise"] >= kerb_h * RISE,
		"a car at %.0f m/s, %.0f degrees to the kerb, gets over it onto the pavement (item 80): its middle over the middle of the pavement %s, standing %.2f m higher than on the road (%.2f wanted), %.0f%% of its speed kept" % [
			MID, MID_ANGLE, over["reached"], over["rise"], kerb_h * RISE, over["kept"] * 100.0])

	# --- slow: turned away ---
	var slow := await _drive(spot, along, toward, SLOW, SLOW_ANGLE, paved, float(kerb.get("width", 0.3)), outer, kerb_h)
	_say(slow["end_angle"] <= 1.0 and slow["deepest"] < paved + float(kerb.get("width", 0.3)) and slow["went"] > 8.0,
		"a car at %.0f m/s, %.0f degrees to the kerb, is turned away by it: it ends %.1f degrees towards the kerb (1 or less wanted: along it or away), its middle %.2f m from the road's middle at most (the pavement begins at %.2f), %.1f m driven" % [
			SLOW, SLOW_ANGLE, slow["end_angle"], slow["deepest"], paved + float(kerb.get("width", 0.3)), slow["went"]])
	# --- item 228: the map's own kerb at town speeds costs nothing (a playtester: "gently going over a curb should not be enough to make my car explode") ---
	_say(over["harm"] <= 0.0 and slow["harm"] <= 0.0,
		"the map's kerb costs nothing at town speeds (item 228): %.0f harm at %.0f m/s, %.0f at %.0f m/s (%.0f at %.0f m/s, not judged)" % [over["harm"], MID, slow["harm"], SLOW, fast["harm"], FAST])
	print("KERBS road height at the spot %.2f" % road_y)
	_end()


func _loaded_round(k: Vector2i) -> bool:
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			if city.in_map(k + Vector2i(dx, dz)) and not city.is_loaded(k + Vector2i(dx, dz)):
				return false
	return true


## Is the pavement clear (nothing solid above the kerb's height) where the fast car will
## cross it, from the kerb back to its back edge and a car's length either way?
func _clear(at: Vector3, toward: Vector3, along: Vector3, paved: float, outer: float, kerb_h: float) -> bool:
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(outer - paved + 2.0, 1.4, 14.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.exclude = [me.get_rid()]
	var y: float = main.ground(Vector3(at.x, 0.0, at.z)).y
	var centre := Vector3(at.x, y + kerb_h + 0.15 + 0.7, at.z) + toward * ((paved + outer) * 0.5) + along * 3.0
	q.transform = Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), centre)
	return space.intersect_shape(q, 1).is_empty()


## An empty car put on the road and sent at the kerb on the `toward` side at `speed` and
## `angle` degrees; `at` is on the way's middle line, and the car's middle would reach the
## kerb's face square across from it. What came of it.
func _drive(at: Vector3, along: Vector3, toward: Vector3, speed: float, angle: float, paved: float, kerb_w: float, outer: float, kerb_h: float) -> Dictionary:
	var a := deg_to_rad(angle)
	var way := (along * cos(a) + toward * sin(a)).normalized()
	var start_off := paved - 1.7                                 # the car's middle starts this far across, off the kerb
	var start := at + toward * start_off - along * ((paved - start_off) / tan(a))
	start = main.ground(Vector3(start.x, 0.0, start.z))
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), start + Vector3.UP * 0.3), "transient": true})
	car.autopilot = true            # (coasting: nobody at the wheel holds a quarter of the brakes on)
	await _wait(0.8)
	var y0: float = car.global_position.y
	var hp0: float = car.health
	var centre_line := at                                       # `at` is on the way's middle line
	car.linear_velocity = way * speed
	car.set("_last_vel", way * speed)
	var out := {"reached": false, "rise": 0.0, "kept": 0.0, "end_angle": angle, "deepest": -INF, "went": 0.0}
	var from: Vector3 = car.global_position
	var limit := 300 if speed < 10.0 else 120
	for i in limit:
		await get_tree().physics_frame
		var p: Vector3 = car.global_position
		var across := (p - centre_line).dot(toward)
		out["deepest"] = maxf(out["deepest"], across)
		var v: Vector3 = car.linear_velocity * Vector3(1, 0, 1)
		var fwd: Vector3 = car.global_basis.z * Vector3(1, 0, 1)
		out["end_angle"] = rad_to_deg(atan2(fwd.normalized().dot(toward), fwd.normalized().dot(along)))
		out["went"] = (p - from).dot(along)
		if trace and i % 6 == 0:
			print("KERBS trace %.0f m/s, step %d: across %.2f, up %.2f, speed %.2f, heading %.1f degrees towards the kerb" % [speed, i, across, p.y - y0, v.length(), out["end_angle"]])
		if not out["reached"] and across >= (paved + kerb_w + outer) * 0.5:
			out["reached"] = true
			out["rise"] = p.y - y0
			out["kept"] = v.length() / speed
			if speed >= 10.0:
				break
		if speed < 10.0 and out["went"] > 25.0:
			break
	out["harm"] = hp0 - car.health
	car.queue_free()
	await _wait(0.3)
	return out


## Every square with a kerbed way, built off the tree with kerbs solid and not: its bodies
## and kerb shapes, before and after.
func _bodies() -> void:
	var squares := 0
	var before := 0
	var after := 0
	var most_before := 0
	var most_after := 0
	var more := 0                # squares that cost a body more with kerbs (one that had a body to put them in)
	var more_what := ""
	var bare := 0                # squares whose ways had no body, given one for their kerbs (allowed)
	var kerbs := 0
	var gaps := 0               # meeting places round which kerbs are to have no shapes
	var in_gap := 0             # kerb shapes found inside one
	var in_gap_what := ""
	var on_paving := 0          # kerb shapes standing on another way's paving (core/ways.gd kerb_clear)
	var on_paving_what := ""
	var was: bool = city.ways.kerb_solid
	var began := Time.get_ticks_msec()
	for k: Vector2i in city.ways.in_cell:
		var kerbed := false
		for p: Dictionary in city.ways.strips(k):
			if city.ways.look_of(str(p["kind"])).get("kerb") is Dictionary:
				kerbed = true
		if not kerbed:
			continue
		squares += 1
		var counts: Array = []
		for solid in [false, true]:
			city.ways.kerb_solid = solid
			var scratch := Node3D.new()
			scratch.position = city.origin(k)
			city.ways.build(k, scratch)
			var n := [0, 0]
			if solid and body_fault:      # (--kerbs-body-fault: as if kerbs took a body of their own everywhere)
				scratch.add_child(StaticBody3D.new())
			_count(scratch, n)
			counts.append(n)
			if solid:
				var round_here: Array = []
				for p: Dictionary in city.ways.strips(k):
					round_here.append_array(city.ways.kerb_gaps_of(p, scratch.position))
				gaps += round_here.size()
				for cs in _kerbs_in(scratch):
					var c := Vector3.ZERO
					for pt in (cs.shape as ConvexPolygonShape3D).points:
						c += pt
					c /= maxf(1.0, (cs.shape as ConvexPolygonShape3D).points.size())
					# J8 with the junction cut: no shape's top corners (the kerb stone's top edge
					# and the pavement's back edge, both ends) in any road's carriageway.
					var pts: PackedVector3Array = (cs.shape as ConvexPolygonShape3D).points
					for i: int in [1, 2, 6, 7]:
						if i < pts.size() and city.ways.in_any_carriageway(pts[i] + scratch.position):
							in_gap += 1
							if in_gap_what == "":
								in_gap_what = " (first: in %s at (%.1f, %.1f))" % [k, pts[i].x + scratch.position.x, pts[i].z + scratch.position.z]
							break
					# (any way's stretch counts, its own too: a kerb's middle lies past its own paving)
					if city.ways.on_paving_of_another(-1, c + scratch.position):
						on_paving += 1
						if on_paving_what == "":
							on_paving_what = " (first: in %s at (%.0f, %.0f))" % [k, c.x + scratch.position.x, c.z + scratch.position.z]
			scratch.free()
		before += counts[0][0]
		after += counts[1][0]
		most_before = maxi(most_before, counts[0][0])
		most_after = maxi(most_after, counts[1][0])
		kerbs += counts[1][1]
		# A square whose ways have no body at all (a town's streets laid on the land, Stanehollow:
		# Windows 86) gets one for its kerbs, as core/ways.gd _finish_kerbs says; one, not more.
		if counts[0][0] == 0 and counts[1][0] == 1:
			bare += 1
		elif counts[1][0] > counts[0][0]:
			more += 1
			if more_what == "":
				more_what = " (first: %s, %d bodies without, %d with)" % [k, counts[0][0], counts[1][0]]
	city.ways.kerb_solid = was
	_say(gaps > 0 and in_gap == 0 and on_paving == 0,
		"no kerb has a shape across a junction's mouth (Ada's J8, made from the junction cut's runs): %d meeting places with kerbed ways round them, %d kerb shapes with a top corner in a carriageway (any way's paving or a street's)%s; nor in another way's road (Iteration 150): %d kerb shapes with their middle on a way's paving%s" % [gaps, in_gap, in_gap_what, on_paving, on_paving_what])
	_say(squares > 0 and more == 0 and kerbs > 0,
		"the bodies a square with a kerbed way costs: %d squares, %d bodies in all without kerb shapes and %d with them (at most %d and %d in one square), %d squares cost a body more%s; %d squares whose ways had no body got one for their kerbs (allowed: core/ways.gd _finish_kerbs); %d kerb shapes in all (counted in %.1f s)" % [
			squares, before, after, most_before, most_after, more, more_what, bare, kerbs, (Time.get_ticks_msec() - began) / 1000.0])


func _kerbs_in(node: Node) -> Array:
	var out: Array = []
	for c in node.get_children():
		if c is CollisionShape3D and c.name.begins_with("Kerb"):
			out.append(c)
		out.append_array(_kerbs_in(c))
	return out


func _count(node: Node, n: Array) -> void:
	for c in node.get_children():
		if c is PhysicsBody3D:
			n[0] += 1
		if c is CollisionShape3D and c.name.begins_with("Kerb"):
			n[1] += 1
		_count(c, n)


func _end() -> void:
	print("KERBS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("KERBS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
