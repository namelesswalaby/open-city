extends Node
## Check: the motorway's guard rails drawn as one run along the road's curve (item 236; a
## playtester, clip 18:55: "a procedural asset that follow a path", "right now it looks like it's
## just a bunch of individually placed assets").
##     -- --host --rail-look --port=24601                       (no window needed; well under a minute)
##     -- --host --rail-look --tighten-make=sweepgap            (each swept piece drawn short: "joined" must FAIL)
##     -- --host --rail-look --tighten-make=unswept             (the barriers laid as 4 m models again: "drawn" must FAIL)
## On the game's own map it finds the sharpest bend of a motorway on the land, builds the 5 by 5
## squares round it afresh, and judges what core/ways.gd's _sweep_rail drew there. With a window
## it also saves pictures in .test/rail_look/ (two of the bend, one of a run's turned-down end).
## Verdicts:
##   drawn    the squares have WayRails meshes carrying crash_barrier and median_barrier, and no
##            4 m copies of either model are laid under WayThings
##   solids   the rails' solids (core/ways.gd _lay_solids) still stand: as long, within a tenth, as the swept
##            crash barrier's length over 4 m, within a fifth (the same places _along gives)
##   joined   every end of a swept piece in the middle 3 by 3 squares either meets another piece's
##            end within 3 cm (a square's edge, a stretch's mitred end) or is turned down into the
##            ground by the rail's full height: no gaps and no kinked overlaps along the run
##   ends     round the ends of four ramps, where a rail stops, its swept pieces' last metres are
##            turned down: some end sinks the rail's full height (0.68 m) into the land

const SHOTS := ".test/rail_look"
const PROFILE_TOP := 0.68              # the crash barrier's section, its top (mods/base/street/crash_barrier.json)

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var ways = city.ways
	if ways == null:
		_verdict("drawn", false, "the map has no ways")
		_end()
		return
	# The sharpest bend of a motorway, both its stretches on the land.
	var best := -1.0
	var spot := Vector2.ZERO
	var tangent := Vector2.RIGHT
	for w: Dictionary in ways.list:
		if str(w["kind"]) != "motorway":
			continue
		var keys: Array = w["keys"]
		const W := 4                     # (a bend judged over four places each way: the ring's places are close)
		for i in range(W, keys.size() - W):
			var ok := true
			for j in range(i - W, i + W):
				var e: int = ways.edges.get(city._road_key(keys[j], keys[j + 1]), -1)
				if e < 0 or ways.seg[e][7] > 0.5:
					ok = false
			if not ok:
				continue
			var a: Vector2 = ways.flat(keys[i - W])
			var b: Vector2 = ways.flat(keys[i])
			var c: Vector2 = ways.flat(keys[i + W])
			if a.distance_to(b) < 40.0 or b.distance_to(c) < 40.0:
				continue
			var turn := absf((b - a).angle_to(c - b))
			if turn > best and turn < 1.2:
				best = turn
				spot = b
				tangent = (c - a).normalized()
	if best < 0.0:
		_verdict("drawn", false, "no motorway bend on the land")
		_end()
		return
	print("RAIL_LOOK the bend at (%.0f, %.0f), turning %.1f degrees" % [spot.x, spot.y, rad_to_deg(best)])
	var mid: Vector2i = city.cell_of(Vector3(spot.x, 0.0, spot.y))
	city.bake = false                    # (built afresh, never read from a kept file: a kept square keeps no record of its runs)
	ways.keep_sweeps = true
	ways.sweeps_made.clear()
	var cells: Array = []
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			var k := mid + Vector2i(dx, dz)
			if city.cell_at(k) == null:
				continue
			if city.is_loaded(k):
				city._unload(k)
			city._load(k)
			cells.append(k)
	await get_tree().physics_frame
	# drawn
	var rail_meshes := 0
	var kinds: Dictionary = {}
	var copies := 0
	var solids := 0.0
	for k: Vector2i in cells:
		var root: Node3D = city.cell_at(k)["root"]
		if root == null:
			continue
		for c in root.get_children():
			if c is MeshInstance3D and String(c.name).begins_with("WayRails"):
				rail_meshes += 1
				for n in c.get_meta("kinds", []):
					kinds[n] = true
			elif c is StaticBody3D and String(c.name).begins_with("WayThings"):
				for g in c.get_children():
					if g is MultiMeshInstance3D and (String(g.name) == "crash_barrier" or String(g.name) == "median_barrier"):
						copies += (g as MultiMeshInstance3D).multimesh.instance_count
					elif g is CollisionShape3D and g.shape is ConvexPolygonShape3D:
						var size := _solid(g.shape)
						if is_equal_approx(size.y, 0.75) and is_equal_approx(size.z, 0.3):
							solids += size.x
	_verdict("drawn", rail_meshes > 0 and kinds.has("crash_barrier") and kinds.has("median_barrier") and copies == 0,
		"%d WayRails meshes in %d squares, carrying %s; 4 m copies of a barrier's model laid: %d" % [rail_meshes, cells.size(), ", ".join(kinds.keys()) if not kinds.is_empty() else "nothing", copies])
	# solids
	var swept_len := 0.0
	for s: Dictionary in ways.sweeps_made:
		if str(s["id"]) == "base:crash_barrier":
			swept_len += (s["a"] as Vector3).distance_to(s["b"])
	_verdict("solids", solids > 0.0 and absf(solids - swept_len) <= swept_len * 0.1,
		"%.0f m of crash barrier solids for %.0f m of swept rail (a tenth either way allowed: a turned-down end is solid for half its length)" % [solids, swept_len])
	# joined
	var inner := func(p: Vector3) -> bool:
		var k: Vector2i = city.cell_of(p)
		return absi(k.x - mid.x) <= 1 and absi(k.y - mid.y) <= 1
	var ends: Array = []                 # [place, drop, piece number]
	for i in ways.sweeps_made.size():
		var s: Dictionary = ways.sweeps_made[i]
		ends.append([s["a"], float(s["drop_a"]), i])
		ends.append([s["b"], float(s["drop_b"]), i])
	var met := 0
	var down := 0
	var loose: Array = []
	var down_at := Vector3.INF
	for e: Array in ends:
		if not inner.call(e[0]):
			continue
		if float(e[1]) >= PROFILE_TOP * 0.95 or (float(e[1]) > 0.3 and str(ways.sweeps_made[e[2]]["id"]) == "base:median_barrier"):
			down += 1
			if down_at == Vector3.INF:
				down_at = e[0]
			continue
		var found := false
		for f: Array in ends:
			if f[2] != e[2] and (f[0] as Vector3).distance_to(e[0]) < 0.03:
				found = true
				break
		if found:
			met += 1
		else:
			loose.append("(%.1f, %.1f, %.1f)" % [e[0].x, e[0].y, e[0].z])
	_verdict("joined", met > 0 and loose.is_empty(),
		"%d ends of %d swept pieces met the next, %d turned down, %d left loose%s" % [met, ways.sweeps_made.size(), down, loose.size(),
			(": " + ", ".join(loose.slice(0, 6))) if not loose.is_empty() else ""])
	# ends: where a ramp's rail stops (its gore, a junction) the run is turned down into the ground.
	var ramps := 0
	var down_ends := 0
	var full := 0
	for w: Dictionary in ways.list:
		if str(w["kind"]) != "ramp" or ramps >= 4:
			continue
		ramps += 1
		var keys: Array = w["keys"]
		for key in [keys[0], keys[keys.size() - 1]]:
			var at: Vector2 = ways.flat(key)
			var c0: Vector2i = city.cell_of(Vector3(at.x, 0.0, at.y))
			ways.sweeps_made.clear()
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					var k := c0 + Vector2i(dx, dz)
					if city.cell_at(k) == null:
						continue
					if city.is_loaded(k):
						city._unload(k)
					city._load(k)
			for s: Dictionary in ways.sweeps_made:
				if str(s["id"]) != "base:crash_barrier":
					continue
				for pair in [[s["a"], s["drop_a"]], [s["b"], s["drop_b"]]]:
					if float(pair[1]) > 0.01:
						down_ends += 1
						full += 1 if float(pair[1]) >= PROFILE_TOP else 0
						if down_at == Vector3.INF and float(pair[1]) >= PROFILE_TOP:
							down_at = pair[0]
	_verdict("ends", down_ends > 0 and full > 0,
		"round the ends of %d ramps: %d swept piece ends turned down, %d of them below the land by the rail's full height" % [ramps, down_ends, full])
	if DisplayServer.get_name() != "headless":
		await _pictures(spot, tangent, down_at)
	_end()


func _pictures(spot: Vector2, tangent: Vector2, down_at: Vector3) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	var city: Node = main.city
	var me: Node = main.local_player()
	var right := Vector2(-tangent.y, tangent.x)
	var ground := func(p: Vector2, up: float) -> Vector3: return Vector3(p.x, city.height(p.x, p.y) + up, p.y)
	var tag := "_before" if OS.get_cmdline_user_args().has("--tighten-make=unswept") else ""
	var spots: Array = [         # [name, eye, looking at]
		["1_bend_along", ground.call(spot - tangent * 30.0 + right * 13.0, 1.8), ground.call(spot + tangent * 25.0 + right * 12.0, 0.6)],
		["2_bend_above", ground.call(spot + right * 30.0 - tangent * 10.0, 14.0), ground.call(spot + tangent * 15.0, 0.0)],
		["3_median", ground.call(spot - tangent * 20.0 + right * 3.0, 1.6), ground.call(spot + tangent * 20.0, 0.5)],
	]
	if down_at != Vector3.INF:
		spots.append(["4_end_turned_down", down_at + Vector3(5.0, 2.0, 5.0), down_at + Vector3(0, 0.3, 0)])
	var cam := Camera3D.new()
	cam.fov = 65.0
	add_child(cam)
	for sp: Array in spots:
		me.global_position = sp[1] + Vector3.UP * 40.0
		for i in 30:
			me.global_position = sp[1] + Vector3.UP * 40.0
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		me.visible = false
		cam.global_position = sp[1]
		cam.look_at(sp[2], Vector3.UP)
		cam.make_current()
		for i in 20:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := "%s/%s%s.png" % [SHOTS, sp[0], tag]
		get_viewport().get_texture().get_image().save_png("res://" + path)
		print("RAIL_LOOK picture %s" % path)
	cam.queue_free()


func _verdict(name: String, ok: bool, what: String) -> void:
	print("RAIL_LOOK %s: %s (%s)" % [name, "PASS" if ok else "FAIL", what])
	if not ok:
		failed.append(name)


func _end() -> void:
	print("RAIL_LOOK: %s" % ("PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## A rail's solid (core/ways.gd _lapped): how long it is without the tips that run on into its neighbours, how high, how thick.
func _solid(shape: ConvexPolygonShape3D) -> Vector3:
	var most := Vector3.ZERO
	for p: Vector3 in shape.points:
		most = most.max(p.abs())
	var long := 0.0
	for way: float in [-1.0, 1.0]:
		var tip := 0.0
		for p: Vector3 in shape.points:
			tip = maxf(tip, p.x * way)
		var top := -INF
		for p: Vector3 in shape.points:
			if p.x * way > tip - 0.001:
				top = maxf(top, p.y)
		long += tip - (0.5 if top < most.y - 0.001 else 0.0)
	return Vector3(long, most.y * 2.0, most.z * 2.0)
