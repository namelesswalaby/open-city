extends Node
## The quarry branch's two stops: Stanehollow, the village's station north of it (the PC's item 207:
## mods/base/blocks/stanehollow_station.tscn), and the Old Hole Halt, the quarry's workmen's halt on the
## Old Hole's station bench (the PC's item 66; DEVLOG Iteration 228, Part 5, Windows 84, Parts 2 and 3:
## mods/base/blocks/stanehollow_quarry_station.tscn), both stood by core/lines.gd on the line "quarry_line".
## Run: -- --host --quarrystation --map=base:region --port=24611.
## Verdicts:
##   stood     core/lines.gd took the scene (not a stand-in): the node Station_stanehollow_quarry is
##             there with its solid shapes, turned to the line; two platform markers and a board
##   bench     the land at the station's place is the bench's 58.0 (to 0.3 m), and so is the rail's floor
##   platforms rays down meet both platforms' tops, 1 m over the rail's floor (to 0.1 m), at 25 m
##             either side of the middle and at it
##   drift     the Drift's headwall: rays across its two piers meet it; a ray along the line through
##             the arch, 6 m over the rail's floor, meets nothing of it (the train's way is open);
##             one at 7.8 m meets the wall over the crown
##   way       on foot from the town: Pit Lane's end, the gateway, the haul road's first ramp, the top
##             bench, the platform's ramp, its middle; no step over 0.45 m, no slope over 40 degrees,
##             nothing across the way at the knee or the chest (see _way)
##   sign      the gateway's board (quarry_gate's GateSign) names the station and faces Pit Lane
## Made faults: --quarrystation-break=gone (the station's node is taken away before the rays:
## platforms, drift and way FAIL); --quarrystation-break=fence (a wall across the gateway: way FAILS);
## --quarrystation-break=sign (the board's words wiped: sign FAILS); --quarrystation-break=town (the
## village station's node taken away: town_platforms and town_lit FAIL; the walk's loading of the village's
## squares builds the station again, so town_way does not). On the map as it was before item 207 (no village
## station) "town" and "town_way" FAIL.
## The village's station (item 207: a rider gets off in the village, not among the haul roads):
##   town      the line's first stop is Stanehollow, before the halt, its scene stood (not a stand-in) with
##             two platforms and a board; the trains' timetable stops at both (core/trains.gd circuits)
##   town_level the land at its place is the rail's floor (to 0.3 m)
##   town_platforms rays down meet both platforms' tops, 1 m over the rail's floor, as "platforms" above
##   town_way  on foot from the cross up the north street and the station road, onto the ramp and up to the
##             village-side platform's middle, as "way" (no step, no slope, nothing across), no more than
##             TOWN_WALK metres: the cross a few minutes' walk from the train
##   town_lit  the station's lamps (core/blocks/night_light.gd lights) light the way: one within LIT_GAP m of
##             every 10 m of the walk north of the village's edge (the village's own lamps light the rest)
## Item 217 (walaby and a playtester at night, 2026-12-07: "there aren't any street lights here"; "your train
## station needs to be lit better"):
##   halt_lit    the halt has at least 6 lights, and every 14 m along both platforms is within HALT_GAP m of one
##   village_lit every 10 m of the village's two streets within VILLAGE_GAP m of a lamp (_village_lit);
##               --quarrystation-break=dark counts only the cross's four, the village as it was: it FAILS
## With a window (not --headless) it also saves pictures to .test/quarry_station/; one that cannot be taken
## or saved is a FAIL line, picture_<name> (--quarrystation-break=picture makes every one fail).
## Item 220: it always ends with its result line. A watchdog says FAIL ("ended", and where the run had got
## to) if it has not ended in 225 s headless, 540 s with a window: a SCRIPT ERROR stops a coroutine dead,
## and the run used to hang. --quarrystation-break=stuck stands still at the start: "ended" FAILS in 20 s.
## Ends with QUARRY_STATION: PASS or QUARRY_STATION: FAIL.

const NAME := "stanehollow_quarry"
const BENCH := 58.0
const TOWN := "stanehollow"
const CROSS := Vector2(7150.0, 5450.0)     # Stanehollow's cross, where its two streets meet
const EDGE_Z := 5250.0                     # the village's north edge (its squares' and their lamp ring's)
const TOWN_WALK := 520.0                   # the cross to the train, metres on foot at most (about 6 minutes at a walk)
const LIT_GAP := 22.0
const HALT_GAP := 13.0                     # item 217: every point of the halt's platforms this near a light
const VILLAGE_GAP := 34.0                  # item 217: every 10 m of the village's streets this near a lamp (a village's, fewer than the city's)
const VILLAGE_LAMPS := 16

var main: Node
var failed: Array = []
var step := "starting"          # where the run has got to, said if it runs out of time
var ended := false


func run(m: Node) -> void:
	main = m
	# a watchdog (item 220): a SCRIPT ERROR stops a coroutine dead, and the run would never reach _end();
	# so if it has not ended in time it says FAIL, and where it had got to, and quits
	var limit := 225.0 if DisplayServer.get_name() == "headless" else 540.0
	if OS.get_cmdline_user_args().has("--quarrystation-break=stuck"):
		limit = 20.0
	get_tree().create_timer(limit, true, false, true).timeout.connect(func() -> void:
		if not ended:
			_verdict("ended", false, "the run had not ended after %.0f s; it had got to: %s (a SCRIPT ERROR above stops a run dead)" % [limit, step])
			_end())
	if OS.get_cmdline_user_args().has("--quarrystation-break=stuck"):
		step = "the made fault: stuck"
		await get_tree().create_timer(1e6).timeout
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var lines = city.ways.lines if city.ways != null and city.ways.lines != null else null
	if lines == null:
		print("QUARRY_STATION: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit(1)
		return
	lines._make(city.cell_size)
	var s: Dictionary = {}
	for st: Dictionary in lines.stations:
		if st["name"] == NAME:
			s = st
	if s.is_empty():
		print("QUARRY_STATION: FAIL (no station %s on the map's lines)" % NAME)
		get_tree().quit(1)
		return
	var xf: Transform3D = s["xf"]
	var me: Node3D = main.local_player()
	if me != null:
		me.global_position = xf * Vector3(5.7, 1.5, 10.0)       # (on the platform: the squares round it load)
	for c: Vector2i in [s["k"], city.cell_of(xf * Vector3(0, 0, -100)), city.cell_of(xf * Vector3(0, 0, -50)), city.cell_of(xf * Vector3(0, 0, 40))]:
		if not city.is_loaded(c):
			city._load(c)
	var node: Node3D = null
	var waited := 0
	while waited < 1500 and node == null:
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			var found := get_tree().root.find_children("Station_" + NAME, "Node3D", true, false)
			node = found[0] as Node3D if not found.is_empty() else null
	for i in 60:
		await get_tree().physics_frame

	# stood
	var shapes := 0
	if node != null:
		shapes = node.find_children("*", "CollisionShape3D", true, false).size()
	var turned := node != null and node.global_transform.basis.z.normalized().dot(xf.basis.z) > 0.999 and node.global_position.distance_to(xf.origin) < 0.05
	var mk: Dictionary = s["markers"]
	_verdict("stood", str(s.get("source", "")).begins_with("scene") and node != null and shapes >= 4 and turned and mk["platform"].size() == 2 and mk["board"].size() == 1,
		"%s; the node %s, %d solid shapes, %s; %d platforms, %d board; at (%.1f, %.2f, %.1f), drop %.2f" % [
		s.get("source", "?"), "there" if node != null else "NOT THERE", shapes, "turned to the line" if turned else "NOT turned",
		mk["platform"].size(), mk["board"].size(), xf.origin.x, xf.origin.y, xf.origin.z, float(s["drop"])])
	if failed.has("stood"):
		_end()
		return
	var drift := node.get_node_or_null("Drift") as Node3D
	# halt_lit (item 217): the halt lit as a works is
	var halt_lights: Array = []
	for l in node.find_children("*", "OmniLight3D", true, false):
		halt_lights.append((l as Node3D).global_position)
	var halt_dark: Array = []
	for side in [5.7, -5.7]:
		for lz in [-28.0, -14.0, 0.0, 14.0, 28.0]:
			var pw: Vector3 = xf * Vector3(side, 1.0, lz)
			var near := 1e9
			for lp: Vector3 in halt_lights:
				near = minf(near, lp.distance_to(pw))
			if near > HALT_GAP:
				halt_dark.append("(%.1f, %.0f) %.0f m" % [side, lz, near])
	_verdict("halt_lit", halt_lights.size() >= 6 and halt_dark.is_empty(), "%d lights; 10 points along both platforms %s" % [
		halt_lights.size(), ("each within %.0f m of one" % HALT_GAP) if halt_dark.is_empty() else "DARK at " + "; ".join(halt_dark)])
	if OS.get_cmdline_user_args().has("--quarrystation-break=gone"):
		node.get_parent().remove_child(node)
		node.queue_free()
		for i in 10:
			await get_tree().physics_frame
	if OS.get_cmdline_user_args().has("--quarrystation-break=fence"):
		var wall := StaticBody3D.new()       # a wall across the gateway: the walk must stop at it
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(0.3, 2.5, 30.0)
		cs.shape = bx
		wall.add_child(cs)
		wall.name = "MadeFaultWall"
		main.add_child(wall)
		wall.global_position = Vector3(7400.0, float(main.city.height(7400.0, 5450.0)) + 1.0, 5450.0)

	# bench
	var land := float(city.height(xf.origin.x, xf.origin.z))
	_verdict("bench", absf(land - BENCH) < 0.3 and absf(xf.origin.y - BENCH) < 0.01,
		"the land at the station %.2f m, the rail's floor %.2f m (the bench %.1f)" % [land, xf.origin.y, BENCH])

	# platforms
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var met := 0
	var bad: Array = []
	for side in [5.7, -5.7]:
		for lz in [-25.0, 0.0, 25.0]:
			var w: Vector3 = xf * Vector3(side, 4.0, lz)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(w, w + Vector3.DOWN * 8.0))
			if not hit.is_empty() and absf(hit["position"].y - (xf.origin.y + 1.0)) < 0.1:
				met += 1
			elif bad.size() < 3:
				bad.append("(%.1f, %.0f): %s" % [side, lz, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y]])
	_verdict("platforms", met == 6, "%d of 6 rays met a platform's top at %.2f m%s" % [met, xf.origin.y + 1.0, ("; " + "; ".join(bad)) if bad else ""])

	# drift
	var piers := 0
	var open_ok := false
	var crown_ok := false
	var where := "no Drift node"
	if is_instance_valid(drift) and drift.is_inside_tree():
		var d: Transform3D = drift.global_transform
		where = "its face at (%.1f, %.1f), %.1f m back along the line" % [d.origin.x, d.origin.z, -(xf.affine_inverse() * d.origin).z]
		for px in [-6.8, 6.8]:
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(px, 3.0, 1.0), d * Vector3(px, 3.0, -4.0)))
			if not hit.is_empty() and drift.is_ancestor_of(hit["collider"]) and absf((d.affine_inverse() * hit["position"]).z) < 0.3:
				piers += 1
			else:
				where += "; pier %.1f: %s" % [px, "nothing" if hit.is_empty() else "%s at z %.2f" % [hit["collider"].name, (d.affine_inverse() * hit["position"]).z]]
		var through := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(0, 6.0, 4.0), d * Vector3(0, 6.0, -4.0)))
		open_ok = through.is_empty() or absf((d.affine_inverse() * through["position"]).z) > 1.8
		var over := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(0, 7.8, 4.0), d * Vector3(0, 7.8, -4.0)))
		crown_ok = not over.is_empty() and absf((d.affine_inverse() * over["position"]).z) < 0.3
	_verdict("drift", piers == 2 and open_ok and crown_ok and is_instance_valid(node) and node.is_inside_tree(),
		"%s; %d of 2 piers solid, the arch %s at 6 m, the wall %s at 7.8 m" % [where, piers, "open" if open_ok else "SHUT", "met" if crown_ok else "NOT met"])

	# way: from the street to the platform on foot
	step = "the walk from Pit Lane"
	await _way(xf, space)

	# the village's station (item 207)
	step = "the village's station"
	await _town(lines, city, space)

	# the village's own streets lit (item 217)
	step = "the village's lamps"
	_village_lit(city)

	# (the town's pictures move the player away, so the halt's square may have streamed out and its node
	# be freed by now: ask whether it is still there before asking anything of it, item 220)
	if DisplayServer.get_name() != "headless":
		step = "the halt's pictures"
		await _pictures(xf)
	_end()


## The walk from the town to the train (Windows 84, Part 3: "from the cross it is 200 m down Pit Lane to
## the gate and 190 m more by the haul road's first ramp to the platform"): Pit Lane's end, through the
## gateway, down the haul road's first ramp to the top bench, along the bench to the pit-side platform's
## west ramp, up it and along to the platform's middle. Every metre a ray finds the ground; a rise of
## more than 0.45 m from one metre to the next, or a slope steeper than 40 degrees, is a step nobody
## walks, and a ray at the knee (0.5 m) and the chest (1.3 m) from one metre to the next that meets
## something is a wall or a fence across the way.
func _way(xf: Transform3D, space: PhysicsDirectSpaceState3D) -> void:
	var city: Node = main.city
	# the pit-side platform: of the two, the one further from the face (larger z here)
	var side := 5.7 if (xf * Vector3(5.7, 0, 0)).z > (xf * Vector3(-5.7, 0, 0)).z else -5.7
	var west := 34.5 if (xf * Vector3(0, 0, 34.5)).x < (xf * Vector3(0, 0, -34.5)).x else -34.5
	# (the gateway's gap is 11 m wide about z 5444, the haul road's line, 6 m south of Pit Lane's middle)
	var pts: Array = [Vector2(7340.0, 5450.0), Vector2(7346.0, 5444.0), Vector2(7448.0, 5444.0), Vector2(7462.0, 5438.0),
		# the ramp's foot; north up the top bench's west side, west of the wrecked rig; east at z 5321,
		# north of the magazine's yard (not across the corner into the middle bench's face)
		Vector2(7470.0, 5360.0), Vector2(7478.0, 5344.0), Vector2(7499.0, 5339.0), Vector2(7506.0, 5326.0), Vector2(7520.0, 5321.0),
		Vector2(7524.0, 5318.0), Vector2(7540.0, 5317.0), Vector2(7558.0, 5306.0)]
	for p: Vector3 in [xf * Vector3(side, 0, west + signf(west) * 6.0), xf * Vector3(side, 0, west), xf * Vector3(side, 0, 0)]:
		pts.append(Vector2(p.x, p.z))
	var r: Dictionary = await _walk(pts, xf)
	var bad: String = r["bad"]
	# sign: the gateway's board says where the station is, and faces Pit Lane (west)
	var signs := get_tree().root.find_children("GateSign", "Label3D", true, false)
	var sign: Label3D = signs[0] as Label3D if not signs.is_empty() else null
	if OS.get_cmdline_user_args().has("--quarrystation-break=sign") and sign != null:
		sign.text = ""
	var facing := sign != null and sign.global_transform.basis.z.normalized().dot(Vector3.LEFT) > 0.99
	_verdict("sign", sign != null and sign.text.contains("Station") and facing,
		"%s" % ("no GateSign at the gateway" if sign == null else "the board at (%.1f, %.1f, %.1f) says %s, %s" % [
		sign.global_position.x, sign.global_position.y, sign.global_position.z, JSON.stringify(sign.text),
		"facing Pit Lane" if facing else "NOT facing Pit Lane"]))
	_verdict("way", bad == "", "%s; %.0f m walked from Pit Lane's end, %d samples, ground from %.1f to %.1f m%s" % [
		"Pit Lane to the platform on foot" if bad == "" else "STOPPED", r["walked"], r["samples"], r["lowest"], r["highest"], ("; " + bad) if bad != "" else ""])


## A walk on foot along pts, ending on the top of a platform of the station at xf (see _way):
## {bad ("" if walked), walked, samples, lowest, highest, ground (the points found)}.
func _walk(pts: Array, xf: Transform3D) -> Dictionary:
	var city: Node = main.city
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var cells := {}
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		for t in range(0, int(a.distance_to(b)) + 1, 20):
			cells[city.cell_of(Vector3(lerpf(a.x, b.x, t / maxf(a.distance_to(b), 1.0)), 0, lerpf(a.y, b.y, t / maxf(a.distance_to(b), 1.0))))] = true
	var me: Node3D = main.local_player()
	for c: Vector2i in cells:
		if not city.is_loaded(c):
			city._load(c)
	for k in 8:              # stand by each stretch for a moment so its squares' scenes come in
		if me != null:
			var p: Vector2 = pts[int(k * (pts.size() - 1) / 7.0)]
			me.global_position = Vector3(p.x, float(city.height(p.x, p.y)) + 30.0, p.y)
		for i in 40:
			await get_tree().physics_frame
	if me != null:
		me.global_position = xf * Vector3(5.7, 1.5, 10.0)
	var samples: Array = []
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var n := maxi(1, int(ceil(a.distance_to(b))))
		for j in n:
			samples.append(a.lerp(b, float(j) / n))
	samples.append(pts[pts.size() - 1])
	# loose things (a crate, a barrel, a cone: rigid bodies a walker pushes aside) do not close the way
	var loose: Array[RID] = []
	for b in get_tree().root.find_children("*", "RigidBody3D", true, false):
		loose.append((b as RigidBody3D).get_rid())
	if me is CollisionObject3D:
		loose.append((me as CollisionObject3D).get_rid())      # (the test's own body, standing on the platform)
	var ground: Array = []
	var walked := 0.0
	var bad := ""
	var lowest := 1e9
	var highest := -1e9
	for i in samples.size():
		var s: Vector2 = samples[i]
		# from the sky for the first metre, then from a head's height over the last ground (a board
		# over the gateway, 3 m up, is walked under, not on)
		var top := float(city.height(s.x, s.y)) + 25.0 if ground.is_empty() else float(ground[ground.size() - 1].y) + 1.6
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(s.x, top, s.y), Vector3(s.x, top - 60.0, s.y), 0xFFFFFFFF, loose))
		if hit.is_empty():
			bad = "no ground at (%.1f, %.1f)" % [s.x, s.y]
			break
		var y: float = hit["position"].y
		lowest = minf(lowest, y)
		highest = maxf(highest, y)
		if not ground.is_empty():
			var prev: Vector3 = ground[ground.size() - 1]
			var here := Vector3(s.x, y, s.y)
			var run := Vector2(prev.x, prev.z).distance_to(s)
			if y - prev.y > 0.45 or (run > 0.01 and absf(y - prev.y) / run > tan(deg_to_rad(40.0))):
				bad = "a step of %.2f m in %.1f m at (%.1f, %.1f) (%s)" % [y - prev.y, run, s.x, s.y, _who(hit["collider"])]
				break
			for lift in [0.5, 1.3]:
				var q := PhysicsRayQueryParameters3D.create(prev + Vector3.UP * lift, here + Vector3.UP * lift, 0xFFFFFFFF, loose)
				var block := space.intersect_ray(q)
				if not block.is_empty():
					bad = "%s across the way at %.1f m up, (%.1f, %.1f)" % [_who(block["collider"]), lift, block["position"].x, block["position"].z]
					break
			if bad != "":
				break
			walked += prev.distance_to(here)
		ground.append(Vector3(s.x, y, s.y))
	var end_y := float(ground[ground.size() - 1].y) if not ground.is_empty() else -1.0
	var at_top := bad == "" and absf(end_y - (xf.origin.y + 1.0)) < 0.1
	if bad == "" and not at_top:
		bad = "the walk ends at %.2f m, not on the platform's top at %.2f" % [end_y, xf.origin.y + 1.0]
	return {"bad": bad, "walked": walked, "samples": ground.size(), "lowest": lowest, "highest": highest, "ground": ground}


## Stanehollow's own station (item 207): first on the line, stood, level, its platforms, the walk from
## the cross, and its lamps along that walk.
func _town(lines, city: Node, space: PhysicsDirectSpaceState3D) -> void:
	var s: Dictionary = {}
	var order: Array = []
	for st: Dictionary in lines.stations:
		if st["line"] == "quarry_line":
			order.append(st["name"])
		if st["name"] == TOWN:
			s = st
	var stops: Array = []
	# (a ride may be lines that carry on from each other, L10: the Ditch Line and the quarry branch are one)
	for ride: String in (main.trains.circuits if main.trains != null else {}):
		for seg: Dictionary in main.trains.circuits[ride].get("segs", []):
			if seg["kind"] == "dwell" and str(seg["station"]) in [TOWN, NAME] and not stops.has(str(seg["station"])):
				stops.append(str(seg["station"]))
	if s.is_empty():
		_verdict("town", false, "no station %s on the quarry branch (its stations: %s; the trains stop at %s)" % [TOWN, ", ".join(order), ", ".join(stops)])
		_verdict("town_way", false, "no village station to walk to")
		return
	var xf: Transform3D = s["xf"]
	var me: Node3D = main.local_player()
	if me != null:
		me.global_position = xf * Vector3(5.7, 1.5, 10.0)
	for c: Vector2i in [s["k"], city.cell_of(xf * Vector3(0, 0, -40)), city.cell_of(xf * Vector3(0, 0, 40)), city.cell_of(xf * Vector3(-30, 0, 0))]:
		if not city.is_loaded(c):
			city._load(c)
	var node: Node3D = null
	var waited := 0
	while waited < 1500 and node == null:
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			var found := get_tree().root.find_children("Station_" + TOWN, "Node3D", true, false)
			node = found[0] as Node3D if not found.is_empty() else null
	for i in 60:
		await get_tree().physics_frame
	var shapes := node.find_children("*", "CollisionShape3D", true, false).size() if node != null else 0
	var mk: Dictionary = s["markers"]
	var first: bool = not order.is_empty() and order[0] == TOWN and order.has(NAME)
	_verdict("town", str(s.get("source", "")).begins_with("scene") and node != null and shapes >= 4 and mk["platform"].size() == 2
		and mk["board"].size() == 1 and first and stops.has(TOWN) and stops.has(NAME),
		"%s; the node %s, %d solid shapes, %d platforms, %d board; at (%.1f, %.2f, %.1f); the line's stations in order %s; the trains stop at %s" % [
		s.get("source", "?"), "there" if node != null else "NOT THERE", shapes, mk["platform"].size(), mk["board"].size(),
		xf.origin.x, xf.origin.y, xf.origin.z, ", ".join(order), ", ".join(stops)])
	if node == null:
		return
	if OS.get_cmdline_user_args().has("--quarrystation-break=town"):
		node.get_parent().remove_child(node)
		node.queue_free()
		for i in 10:
			await get_tree().physics_frame
	var land := float(city.height(xf.origin.x, xf.origin.z))
	_verdict("town_level", absf(land - xf.origin.y) < 0.3, "the land at the station %.2f m, the rail's floor %.2f m" % [land, xf.origin.y])
	var met := 0
	var bad: Array = []
	for side in [5.7, -5.7]:
		for lz in [-25.0, 0.0, 25.0]:
			var w: Vector3 = xf * Vector3(side, 4.0, lz)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(w, w + Vector3.DOWN * 8.0))
			if not hit.is_empty() and absf(hit["position"].y - (xf.origin.y + 1.0)) < 0.1:
				met += 1
			elif bad.size() < 3:
				bad.append("(%.1f, %.0f): %s" % [side, lz, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y]])
	_verdict("town_platforms", met == 6, "%d of 6 rays met a platform's top at %.2f m%s" % [met, xf.origin.y + 1.0, ("; " + "; ".join(bad)) if bad else ""])
	# the walk: the cross, north up the street to the station road's end, to the ramp's foot, up it, the platform's middle
	var road_end := Vector2.ZERO
	for w: Dictionary in main.map.get("ways", []):
		if str(w.get("name", "")) == "stanehollow_station_road":
			for q in w["run"]:
				if road_end == Vector2.ZERO or float(q[1]) < road_end.y:
					road_end = Vector2(float(q[0]), float(q[1]))
	var pts: Array = [CROSS]
	if road_end != Vector2.ZERO:
		pts.append(road_end)
	for p: Vector3 in [xf * Vector3(-17.4, 0, 0), xf * Vector3(-7.4, 0, 0), xf * Vector3(-5.7, 0, 0)]:
		pts.append(Vector2(p.x, p.z))
	# the lamps' lights, read before the walk (it loads the village's squares and may free the station's)
	var lights: Array = []
	if is_instance_valid(node) and node.is_inside_tree():
		for l in node.find_children("*", "OmniLight3D", true, false):
			lights.append((l as Node3D).global_position)
	var r: Dictionary = await _walk(pts, xf)
	var why: String = r["bad"]
	if why == "" and float(r["walked"]) > TOWN_WALK:
		why = "%.0f m on foot, more than %.0f" % [r["walked"], TOWN_WALK]
	if road_end == Vector2.ZERO:
		why = "no stanehollow_station_road on the map" + ("; " + why if why != "" else "")
	_verdict("town_way", why == "", "%s; %.0f m walked from the cross (about %.1f minutes at 1.4 m/s), %d samples, ground from %.1f to %.1f m%s" % [
		"the cross to the platform on foot" if why == "" else "STOPPED", r["walked"], float(r["walked"]) / 1.4 / 60.0, r["samples"], r["lowest"], r["highest"],
		("; " + why) if why != "" else ""])
	# lit: a station lamp within LIT_GAP of every 10 m of the walk north of the village's edge
	var dark: Array = []
	var asked := 0
	var ground: Array = r["ground"]
	for i in range(0, ground.size(), 10):
		var g: Vector3 = ground[i]
		if g.z > EDGE_Z:
			continue
		asked += 1
		var near := 1e9
		for l: Vector3 in lights:
			near = minf(near, Vector2(l.x, l.z).distance_to(Vector2(g.x, g.z)))
		if near > LIT_GAP and dark.size() < 4:
			dark.append("(%.0f, %.0f) %.0f m from a lamp" % [g.x, g.z, near])
	_verdict("town_lit", lights.size() >= 6 and asked > 10 and dark.is_empty(), "%d lamps; %d points of the walk north of the village's edge, %s" % [
		lights.size(), asked, ("each within %.0f m of one" % LIT_GAP) if dark.is_empty() else "DARK at " + "; ".join(dark)])
	if DisplayServer.get_name() != "headless":
		step = "the village's pictures"
		await _town_pictures(xf, road_end)


## Pictures of the village's station: along its platform, up the road to it, from it towards the village.
func _town_pictures(xf: Transform3D, road_end: Vector2) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/quarry_station"))
	var cam := Camera3D.new()
	cam.fov = 65.0
	cam.far = 3000.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var city: Node = main.city
	var e := Vector3(road_end.x + 3.0, 0, road_end.y + 30.0)
	var g := Vector3(CROSS.x - 3.0, 0, EDGE_Z + 20.0)
	var views := {
		"town_platform": [xf * Vector3(-6.0, 2.7, -28.0), xf * Vector3(-3.0, 1.5, 40.0)],
		"town_road": [Vector3(e.x, float(city.height(e.x, e.z)) + 1.7, e.z), xf * Vector3(-6.0, 2.0, 0.0)],
		"town_from_station": [xf * Vector3(-6.0, 2.7, 4.0), Vector3(CROSS.x, float(city.height(CROSS.x, EDGE_Z)) + 1.5, EDGE_Z)],
		"town_edge": [Vector3(g.x, float(city.height(g.x, g.z)) + 1.7, g.z), xf * Vector3(-6.0, 2.0, 0.0)],
	}
	var me: Node3D = main.local_player()
	for key: String in views:
		cam.global_transform = Transform3D(Basis(), views[key][0]).looking_at(views[key][1], Vector3.UP)
		if is_instance_valid(me) and me.is_inside_tree():
			var behind: Vector3 = cam.global_transform * Vector3(0, 0, 4.0)
			me.global_position = Vector3(behind.x, float(city.height(behind.x, behind.z)) + 1.0, behind.z)
		for c: Vector2i in [city.cell_of(views[key][0]), city.cell_of(views[key][1])]:
			if not city.is_loaded(c):
				city._load(c)
		for i in 240:
			await get_tree().process_frame
		_shot(key)
	for c in hud:
		if is_instance_valid(c):
			c.visible = true
	cam.queue_free()


## Pictures from a camera of our own: along the platform, the Drift from the platform, and the pit's rim.
func _pictures(xf: Transform3D) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/quarry_station"))
	var cam := Camera3D.new()
	cam.fov = 65.0
	cam.far = 3000.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var views := {
		"platform": [xf * Vector3(6.0, 2.7, 28.0), xf * Vector3(3.0, 1.5, -60.0)],
		"drift": [xf * Vector3(-5.5, 2.6, -20.0), xf * Vector3(2.0, 3.5, -98.0)],
		"rim_east": [Vector3(7842.0, 74.0, 5420.0), xf * Vector3(0, 2.0, -20.0)],
		"rim_north": [Vector3(7640.0, 72.0, 5240.0), xf * Vector3(-4.0, 0.0, -10.0)],
		# P63: from the street (Pit Lane's end, at a walker's eye, the gateway and its board ahead),
		# the board close, and from the haul road's foot on the top bench towards the platforms
		"street": [Vector3(7322.0, float(main.city.height(7322.0, 5449.0)) + 1.7, 5449.0), Vector3(7400.0, float(main.city.height(7400.0, 5444.0)) + 1.5, 5444.0)],
		"board": [Vector3(7342.0, float(main.city.height(7342.0, 5440.0)) + 1.8, 5440.0), Vector3(7351.4, float(main.city.height(7351.4, 5435.5)) + 2.0, 5435.5)],
		"haul_road": [Vector3(7446.0, float(main.city.height(7446.0, 5444.0)) + 1.8, 5444.0), Vector3(7470.0, 58.5, 5360.0)],
		"approach": [Vector3(7505.0, 59.7, 5321.0), xf * Vector3(0, 1.5, -10.0)],
	}
	var me: Node3D = main.local_player()
	for key: String in views:
		cam.global_transform = Transform3D(Basis(), views[key][0]).looking_at(views[key][1], Vector3.UP)
		var wait := 60
		if is_instance_valid(me) and me.is_inside_tree() and key in ["street", "board", "haul_road", "approach"]:
			# (the player stands 4 m behind the camera, so the squares in view come in whole, not as far stand-ins)
			var behind: Vector3 = cam.global_transform * Vector3(0, 0, 4.0)
			me.global_position = Vector3(behind.x, float(main.city.height(behind.x, behind.z)) + 1.0, behind.z)
			for c: Vector2i in [main.city.cell_of(views[key][0]), main.city.cell_of(views[key][1])]:
				if not main.city.is_loaded(c):
					main.city._load(c)
			wait = 240
		for i in wait:
			await get_tree().process_frame
		_shot(key)
	for c in hud:
		if is_instance_valid(c):
			c.visible = true
	cam.queue_free()


## village_lit (item 217): every 10 m of the village's two streets, from end to end, within VILLAGE_GAP m
## of one of its lamps, as the map stands them (city.lamp_spots: the lot lamps each block scene carries,
## after J6 has taken off any on the paving); and the village has at least VILLAGE_LAMPS of them. Worked
## out from the map alone. With --quarrystation-break=dark only the four by the cross are counted (the
## village as it was before item 217): it must FAIL.
func _village_lit(city: Node) -> void:
	var spots: Array = []
	for kx in range(70, 74):
		for ky in range(53, 57):
			var k := Vector2i(kx, ky)
			if not city.cells.has(k):
				continue
			var o: Vector3 = city.origin(k)
			var both: Array = city.lamp_spots(k)
			for xf: Transform3D in both[0] + both[1]:
				spots.append(Vector2(o.x + xf.origin.x, o.z + xf.origin.z))
	if OS.get_cmdline_user_args().has("--quarrystation-break=dark"):
		spots = spots.filter(func(p: Vector2) -> bool: return p.distance_to(CROSS) < 20.0)
	var asked := 0
	var dark: Array = []
	var worst := 0.0
	for w: Dictionary in main.map.get("ways", []):
		if not str(w.get("name", "")) in ["quarry_town_street_ew", "quarry_town_street_ns"]:
			continue
		var run: Array = w["run"]
		for i in run.size() - 1:
			var a := Vector2(float(run[i][0]), float(run[i][1]))
			var b := Vector2(float(run[i + 1][0]), float(run[i + 1][1]))
			var n := maxi(1, int(a.distance_to(b) / 10.0))
			for j in n + 1:
				var p := a.lerp(b, float(j) / n)
				asked += 1
				var near := 1e9
				for s: Vector2 in spots:
					near = minf(near, s.distance_to(p))
				worst = maxf(worst, near)
				if near > VILLAGE_GAP and dark.size() < 4:
					dark.append("(%.0f, %.0f) %.0f m" % [p.x, p.y, near])
	_verdict("village_lit", spots.size() >= VILLAGE_LAMPS and asked >= 70 and dark.is_empty(),
		"%d lamps on the village's squares; %d points along its two streets, the farthest %.0f m from a lamp%s" % [
		spots.size(), asked, worst, ("" if dark.is_empty() else "; DARK at " + "; ".join(dark))])


## A collider named by its last three nodes (a block's "solid" alone says nothing).
func _who(o: Object) -> String:
	var p := str((o as Node).get_path()).split("/")
	return "/".join(p.slice(maxi(0, p.size() - 3)))


## One picture of what the camera sees, saved to .test/quarry_station/<key>.png; a picture that cannot be
## taken or saved is a FAIL line (picture_<key>), never a stop (item 220).
func _shot(key: String) -> void:
	var path := "res://.test/quarry_station/%s.png" % key
	var img := get_viewport().get_texture().get_image()
	if OS.get_cmdline_user_args().has("--quarrystation-break=picture"):
		img = null
	var err := ERR_INVALID_DATA if img == null or img.is_empty() else img.save_png(path)
	if err != OK:
		_verdict("picture_" + key, false, "the picture %s was not saved (%s)" % [path.trim_prefix("res://"), error_string(err)])
		return
	print("QUARRY_STATION picture: .test/quarry_station/%s.png" % key)


func _verdict(name: String, ok: bool, text: String) -> void:
	if not ok:
		failed.append(name)
	print("QUARRY_STATION %s: %s %s" % [name, "ok." if ok else "FAILED.", text])


func _end() -> void:
	if ended:
		return
	ended = true
	print("QUARRY_STATION: PASS" if failed.is_empty() else "QUARRY_STATION: FAIL: " + "; ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)
