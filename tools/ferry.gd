extends Node
## Check: the Wend ferry's route and landings (the PC's item 242).
##     -- --host --map=base:region --ferry          (needs no window; about a minute)
## The route is mods/base/ferries/wend_ferry.json and the landings mods/base/blocks/ferry_*.tscn,
## both written by tools/make_ferry.py. On the map the game really builds, it checks:
##   R1 the route's form: two stops or more, each stop's place on the run its berth, each stop's
##      block listed by the map on its square and built there by the city;
##   R2 the water: every 4 m along the run, on its middle and half_width each side, the ground
##      lies least_depth or more under the water (city.height, the land the game stands things on);
##   R3 the bridges: every way that crosses the run on a deck leaves least_clear or more under its
##      deck there (its top less core/ways.gd's DECK_THICK), least_clear is 3.5 m or more, and the
##      route's "bridges" lists every one;
##   R4 the moorings: the run keeps each "keep_clear" place (the houseboat) at its reach;
##   R5 each landing stands: a ray down meets the stage's deck and the walk's at deck_y (0.15 m),
##      the bank nowhere rises through the walk's deck, and the walk's land end meets the bank
##      (within 0.6 m under the deck to 0.3 m over it); its sign's words are there;
##   R6 on foot from Yards' platform: from the west platform down its north ramp, onto the bank
##      and along the walk to the stage, every metre has a floor no more than 0.5 m above or
##      below the last, and nothing solid stands across the way at waist height.
## Ends with FERRY: PASS or FERRY: FAIL. To see it fail: --ferry-break=run moves the run 90 m
## east (onto the land: R2), --ferry-break=deck looks for the decks 3 m higher (R5, R6).

const ROUTE := "res://mods/base/ferries/wend_ferry.json"
const DECK_THICK := 0.6              # core/ways.gd
const LEAST_AIR := 3.5               # the least room under a bridge a ferry can be built to
const PLATFORM_FOOT := Vector2(-780.3, -257.0)    # Yards' west platform's north ramp's foot (art/metro_station_open.py: x 3.32 to 7.2 west of the line, the ramp to z 36 north of the station's place)
const PLATFORM_TOP := Vector2(-780.3, -244.0)     # ... and a place on its flat top

var main: Node
var failed := 0
var brk := ""


func say(ok: bool, what: String) -> void:
	print("FERRY %s: %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ferry-break="):
			brk = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city = main.city
	var route: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTE))
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	var run_pts: Array = []
	for p in route["run"]:
		run_pts.append(Vector2(float(p[0]) + (90.0 if brk == "run" else 0.0), float(p[1])))
	var stops: Array = route["stops"]
	var water := float(route.get("water_level", 0.0))
	var lift := 3.0 if brk == "deck" else 0.0

	# R1
	var form_ok := stops.size() >= 2
	var cells := {}
	for c in map.get("cells", []):
		cells["%d,%d" % [int(c["at"][0]), int(c["at"][1])]] = str(c["block"])
	for s in stops:
		var at := int(s["at"])
		var b := Vector2(float(s["berth"][0]), float(s["berth"][1]))
		if at < 0 or at >= run_pts.size() or Vector2(float(route["run"][at][0]), float(route["run"][at][1])).distance_to(b) > 0.01:
			form_ok = false
			print("FERRY: stop %s's place %d on the run is not its berth" % [s["name"], at])
		if cells.get("%d,%d" % [int(s["cell"][0]), int(s["cell"][1])], "") != str(s["block"]):
			form_ok = false
			print("FERRY: the map does not list %s on square %s" % [s["block"], s["cell"]])
	say(form_ok, "R1 %d stops, %d places on the run, each berth on it and each landing on its square in the map" % [stops.size(), run_pts.size()])

	# R2
	var half := float(route.get("half_width", 6.0))
	var least := float(route.get("least_depth", 2.0))
	var worst := INF
	var worst_at := Vector2.ZERO
	var samples := 0
	var shallow := 0
	var length := 0.0
	for i in run_pts.size() - 1:
		var a: Vector2 = run_pts[i]
		var b: Vector2 = run_pts[i + 1]
		var seg := b.distance_to(a)
		length += seg
		var dir := (b - a) / maxf(seg, 0.001)
		var side := Vector2(-dir.y, dir.x)
		var n := maxi(1, int(ceil(seg / 4.0)))
		for k in n + 1:
			var p := a + dir * seg * float(k) / n
			for off in [-half, 0.0, half]:
				var q: Vector2 = p + side * off
				var depth: float = water - city.height(q.x, q.y)
				samples += 1
				if depth < least:
					shallow += 1
				if depth < worst:
					worst = depth
					worst_at = q
	say(worst >= least, "R2 the water on the run (%.0f m, %d places, %.0f m each side): %d shallower than %.1f m; the shallowest %.2f m at (%.0f, %.0f)" % [length, samples, half, shallow, least, worst, worst_at.x, worst_at.y])

	# R3
	var clear := float(route.get("least_clear", 0.0)) if route.get("least_clear") != null else 0.0
	var crossings := 0
	var lowest := INF
	var listed: int = (route.get("bridges", []) as Array).size()
	var on_land := 0
	for w in map["ways"]:
		var wr: Array = w["run"]
		for i in wr.size() - 1:
			for j in run_pts.size() - 1:
				var hit = Geometry2D.segment_intersects_segment(run_pts[j], run_pts[j + 1], Vector2(wr[i][0], wr[i][1]), Vector2(wr[i + 1][0], wr[i + 1][1]))
				if hit == null:
					continue
				crossings += 1
				if (wr[i] as Array).size() < 3 or (wr[i + 1] as Array).size() < 3:
					on_land += 1
					print("FERRY: way %s crosses the run at (%.0f, %.0f) on the land" % [w["name"], hit.x, hit.y])
					continue
				var a := Vector2(wr[i][0], wr[i][1])
				var u: float = a.distance_to(hit) / maxf(0.001, a.distance_to(Vector2(wr[i + 1][0], wr[i + 1][1])))
				var under: float = lerpf(float(wr[i][2]), float(wr[i + 1][2]), u) - DECK_THICK
				lowest = minf(lowest, under)
	say(on_land == 0 and lowest >= clear and clear >= LEAST_AIR and crossings == listed,
		"R3 %d bridges over the run (%d listed), the lowest underside %.2f m, the route's least_clear %.2f (%.1f or more)" % [crossings, listed, lowest, clear, LEAST_AIR])

	# R4
	var keep_ok := true
	for kc in route.get("keep_clear", []):
		var at := Vector2(float(kc["at"][0]), float(kc["at"][1]))
		var near := INF
		for i in run_pts.size() - 1:
			near = minf(near, Geometry2D.get_closest_point_to_segment(at, run_pts[i], run_pts[i + 1]).distance_to(at))
		keep_ok = keep_ok and near >= float(kc["reach"])
		print("FERRY: %s at (%.0f, %.0f): the run passes %.1f m off (reach %.0f)" % [kc["what"], at.x, at.y, near, float(kc["reach"])])
	say(keep_ok, "R4 the run keeps clear of every mooring")

	# R5, R6: each landing built where it stands.
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	for s in stops:
		city.extra_anchors.append(Vector3(float(s["berth"][0]), 0.0, float(s["berth"][1])))
	for s in stops:
		var edge := Vector2(float(s["edge"][0]), float(s["edge"][1]))
		var land := Vector2(float(s["land"][0]), float(s["land"][1]))
		var deck := float(s["deck_y"]) + lift
		var inward := (land - edge).normalized()
		var mid := edge + inward * 4.0
		var t0 := Time.get_ticks_msec()
		var got = null
		while Time.get_ticks_msec() - t0 < 90000:
			got = _down(space, mid, float(s["deck_y"]) + 8.0)
			if got != null and absf(float(got) - float(s["deck_y"])) < 1.0:
				break
			await get_tree().create_timer(0.5).timeout
		var built_s := (Time.get_ticks_msec() - t0) / 1000.0
		var cell = city.cell_at(Vector2i(int(s["cell"][0]), int(s["cell"][1])))
		var bname := str(cell.get("block", {}).get("name", "")) if cell is Dictionary else ""
		var worst_deck := 0.0
		var missing := 0
		var under_bad := 0
		var walk_len := edge.distance_to(land)
		var x := 1.0
		while x <= walk_len - 0.5:
			var p := edge + inward * x
			var h = _down(space, p, deck + 6.0)
			if h == null:
				missing += 1
			else:
				worst_deck = maxf(worst_deck, absf(float(h) - deck))
			if city.height(p.x, p.y) > deck + 0.05:
				under_bad += 1
			x += 2.0
		var bank: float = city.surface(land.x, land.y) + 0.0
		var bank_ok := bank >= deck - 0.6 and bank <= deck + 0.3
		var words := 0
		for l in main.find_children("*", "Label3D", true, false):
			if (l as Label3D).text.begins_with("WEND FERRY") and Vector2((l as Label3D).global_position.x, (l as Label3D).global_position.z).distance_to(land) < 140.0:
				words += 1
		say(bname.ends_with("Ferry Landing") and missing == 0 and worst_deck <= 0.15 and under_bad == 0 and bank_ok and words >= 2,
			"R5 %s: block '%s' built in %.1f s; the deck and walk %.0f m from the berth edge to the bank, floor met every 2 m (%d missed), off deck_y %.2f by %.3f m at most; the bank through the deck at %d places; the bank %.2f at the land end; %d boards with words" % [
				s["name"], bname, built_s, walk_len, missing, deck, worst_deck, under_bad, bank, words])
		if str(s["name"]) == "yards":
			# The land's solids are built round a player only: stand the host's player on the platform first.
			var me: Node3D = main.local_player()
			me.global_position = Vector3(PLATFORM_TOP.x, 3.5, PLATFORM_TOP.y)
			var t1 := Time.get_ticks_msec()
			while Time.get_ticks_msec() - t1 < 30000:
				me.global_position = Vector3(PLATFORM_TOP.x, 3.5, PLATFORM_TOP.y)
				var g = _down(space, PLATFORM_FOOT + Vector2(-0.5, -3.0), 8.0)
				if g != null and float(g) > 1.0:
					break
				await get_tree().create_timer(0.5).timeout
			await get_tree().create_timer(1.0).timeout
			await _on_foot(space, [PLATFORM_TOP, PLATFORM_FOOT, land + Vector2(1.0, 4.0), land + Vector2(1.0, 0.0), land, edge + inward * 4.0], deck)
	print("FERRY: %s" % ("PASS" if failed == 0 else "FAIL"))
	main.get_tree().quit(0 if failed == 0 else 1)


func _down(space: PhysicsDirectSpaceState3D, p: Vector2, from_y: float):
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, from_y, p.y), Vector3(p.x, from_y - 20.0, p.y))
	var r := space.intersect_ray(q)
	return null if r.is_empty() else float(r["position"].y)


func _on_foot(space: PhysicsDirectSpaceState3D, way: Array, deck: float) -> void:
	await get_tree().physics_frame
	var last = _down(space, way[0], 4.5)      # under the canopy (its roof 4.6 m over the rails, 2.0 here)
	var steps := 0
	var worst_step := 0.0
	var blocked := 0
	var gaps := 0
	var start_y = last
	for i in way.size() - 1:
		var a: Vector2 = way[i]
		var b: Vector2 = way[i + 1]
		var n := maxi(1, int(ceil(a.distance_to(b))))
		for k in range(1, n + 1):
			var p := a.lerp(b, float(k) / n)
			var h = _down(space, p, (float(last) if last != null else deck) + 1.5)
			if h == null or last == null:
				gaps += 1
				last = h
				continue
			if absf(float(h) - float(last)) > 0.5:
				print("FERRY: a step of %.2f m at (%.1f, %.1f)" % [float(h) - float(last), p.x, p.y])
			worst_step = maxf(worst_step, absf(float(h) - float(last)))
			var prev := a.lerp(b, float(k - 1) / n)
			var q := PhysicsRayQueryParameters3D.create(Vector3(prev.x, float(last) + 0.9, prev.y), Vector3(p.x, float(h) + 0.9, p.y))
			var hit_q := space.intersect_ray(q)
			if not hit_q.is_empty():
				blocked += 1
				print("FERRY: blocked at the waist at (%.1f, %.1f) by %s" % [p.x, p.y, hit_q["collider"].get_parent().name if hit_q["collider"].get_parent() else hit_q["collider"].name])
			last = h
			steps += 1
	var end_ok := last != null and absf(float(last) - deck) <= 0.15
	say(gaps == 0 and blocked == 0 and worst_step <= 0.5 and end_ok and start_y != null and absf(float(start_y) - 3.0) < 0.3,
		"R6 on foot from Yards' platform (floor %s) to the stage: %d metres walked, the biggest step %.2f m, %d without a floor, %d blocked at the waist, ending at %s (deck %.2f)" % [
			"%.2f" % float(start_y) if start_y != null else "none", steps, worst_step, gaps, blocked, "%.2f" % float(last) if last != null else "none", deck])
