extends Node
## Development tool and check (item 361; walaby's lag report 0.526, 2026-12-09: "10 to 20 fps flying over
## the new country"). One square built cold, by the loader's own steps one after the other, timed piece by
## piece, and what it left counted: nodes, solids (collision shapes), drawn things (a mesh or multimesh
## node with its surfaces: the draw calls it adds when in view) and trees. Squares measured:
##   wood      a square of item 348's land by rule (country_south_west), the wood with the most trees found
##   field     the same section, a field with the most hedge pieces found
##   rough     a square of open country in a section whose land is not on yet (country_south_east, the last; when it is lit, SC2 and SC3 compare with the
##             rough square no longer, and a square with lands_here false must stand in): what
##             every square of open country was before item 348
##   hover     the square walaby hovered over at 95 m, (-120, -1050): the north side, inside the ring
##     -- --host --squarecost --map=base:region --bake=off --port=24601     (no window needed)
##     ... --squarecost-break    a second solid for each of the wood's trees: SC2 must FAIL
## The verdicts (the numbers a square of the new country must meet, said to the PC):
##   SC1 time    no country square's build, its pieces added up, over LIMIT_MS; no one piece over PIECE_MS
##               (the city squares are printed beside them, for scale, and judged by nothing here)
##   SC2 solids  a wood or field square at most SOLIDS solids (a tree or a hedge piece is one each: 56 and 46
##               on 2026-12-09, against the rough square's 1)
##   SC3 draws   a wood or field square's drawn things' surfaces at most DRAWS_MORE over the rough one
## Measured 2026-12-09 (Iteration 529): rough 5.4 ms, wood 10.2, field 9.1, no piece over 5 ms; the city
## squares under walaby's two slow places 5.6 to 20.5 ms. A square's build is not what made his 0.526 frames
## 60 to 176 ms long; "physics ... with 0 bodies awake" was Godot's monitor, blind under Jolt (--squarecost-awake).
##     ... --squarecost-awake [--squarecost-off=traffic,pedestrians]   the player at the pickup's place
##               (-220, -245): every 3 s, the monitor against the bodies moving, and the frame's parts
## Ends SQUARECOST: PASS or SQUARECOST: FAIL (n).

const LIMIT_MS := 40.0          # a whole country square, its pieces added up (built over several frames; the sweep's load is allowed for)
const PIECE_MS := 25.0          # one piece: the loader does the first piece of a frame whatever it costs
const SOLIDS := 80              # a wood's or a field's solids: one a tree or hedge piece
const DRAWS_MORE := 24          # a land's trees and hedges are batched: a handful of multimeshes, not one a tree
const HOVER := Vector2i(-2, -11)
## walaby's two slow places in 0.526, inside the ring: the helicopter's line (0, -500) to (-300, -1100),
## and the pickup's (-220, -245) to (-750, -190).
const PATH := [Vector2i(0, -5), Vector2i(-1, -7), Vector2i(-2, -9), Vector2i(-3, -11), Vector2i(-1, -11), Vector2i(-2, -2), Vector2i(-5, -2), Vector2i(-7, -2)]

var main: Node
var city: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	if "--squarecost-awake" in OS.get_cmdline_user_args():
		await _awake()
		return
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var t := 0.0
	while t < 20.0 and not city._to_build.is_empty():
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var picks := _pick()
	var got := {}
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(4500.0, 1.0, -4500.0))     # (far from every square measured: each is built cold)
	for i in range(PATH.size()):
		picks["path%d" % i] = PATH[i]
	var names: Array = ["rough", "wood", "field", "hover"]
	for i in range(PATH.size()):
		names.append("path%d" % i)
	for name: String in names:
		if not picks.has(name):
			_check("a %s square to measure is found" % name, false)
			continue
		got[name] = await _measure(picks[name])
		var r: Dictionary = got[name]
		print("SQUARECOST %s %s (%s): %.1f ms in all (%s); %d nodes, %d solids, %d drawn things (%d surfaces), %d things in %d multimeshes" % [
			name, picks[name], r["land"], r["ms"], ", ".join(r["parts"]), r["nodes"], r["solids"], r["drawn"], r["surfaces"], r["trees"], r["multimeshes"]])
	if failed > 0 or not got.has("rough"):
		_end()
		return
	var rough: Dictionary = got["rough"]
	for name: String in ["rough", "wood", "field"]:
		if not got.has(name):
			continue
		var r: Dictionary = got[name]
		_check("SC1 %s: %.1f ms in all (at most %.0f), its slowest piece %s %.1f ms (at most %.0f)" % [name, r["ms"], LIMIT_MS, r["worst"], r["worst_ms"], PIECE_MS],
			float(r["ms"]) <= LIMIT_MS and float(r["worst_ms"]) <= PIECE_MS)
	for name: String in ["wood", "field"]:
		if not got.has(name):
			continue
		var r: Dictionary = got[name]
		_check("SC2 %s: %d solids (at most %d; the rough square's %d)" % [name, r["solids"], SOLIDS, rough["solids"]],
			int(r["solids"]) <= SOLIDS)
		_check("SC3 %s: %d drawn surfaces against the rough square's %d (at most %d more)" % [name, r["surfaces"], rough["surfaces"], DRAWS_MORE],
			int(r["surfaces"]) <= int(rough["surfaces"]) + DRAWS_MORE)
	_end()


## The squares: the wood with the most trees and the field with the most hedge pieces, in the south-west
## section's land, nearest the city first; a rough one in the south-east; walaby's.
func _pick() -> Dictionary:
	var out := {"hover": HOVER}
	var best_trees := -1
	var best_hedge := -1
	var hedge_rule := {}
	var tree_rules: Array = []
	for s in city.country.get("scatter", []):
		if str(s.get("kind", "")) == "hedge" and hedge_rule.is_empty():
			hedge_rule = s
		elif str(s.get("kind", "")) == "tree" and (s.has("lands") or s.has("where")):
			tree_rules.append(s)
	for z in range(20, 60, 2):
		for x in range(-60, -27, 2):
			var k := Vector2i(x, z)
			if not city.is_open_country(k) or not city.lands_here(k):
				continue
			var land := str(city.land_at(k).get("name", ""))
			if land == "wood" or land == "forest":
				var n := 0
				for s in tree_rules:
					n += city.scatter_spots(k, s).size()
				if n > best_trees:
					best_trees = n
					out["wood"] = k
			elif land == "field":
				var n2: int = city._scattered_things(k).size()
				if n2 > best_hedge:
					best_hedge = n2
					out["field"] = k
	for z in range(40, 60, 2):
		for x in range(40, 60, 2):
			var k := Vector2i(x, z)
			if city.is_open_country(k) and not out.has("rough") and str(city.land_at(k).get("name", "")) == "rough":
				out["rough"] = k
	print("SQUARECOST picks: %s (the wood's trees by rule %d, the field's hedge pieces %d)" % [str(out), best_trees, best_hedge])
	return out


func _measure(k: Vector2i) -> Dictionary:
	var parts := {}
	var order: Array = []
	var guard := 0
	while (city.cell_at(k)["root"] != null or city.cell_at(k).has("building")) and guard < 1800:
		await get_tree().physics_frame        # (taken down by the loader before it is measured cold)
		guard += 1
	if "--squarecost-break" in OS.get_cmdline_user_args():
		city.set_meta("squarecost_break", true)
	while city.cell_at(k)["root"] == null and guard < 1200:
		if city._heights_waiting(k) or city._models_waiting(k) or city._ground_waiting(k):
			await get_tree().process_frame
			guard += 1
			continue
		var c: Dictionary = city.cell_at(k)
		var stage := int(c["building"]["stage"]) if c.has("building") else 0
		var piece: String = city.BUILD_PIECES[stage]
		var a := Time.get_ticks_usec()
		city._build_step(k)
		var ms := (Time.get_ticks_usec() - a) / 1000.0
		if not parts.has(piece):
			order.append(piece)
			parts[piece] = 0.0
		parts[piece] = maxf(float(parts[piece]), 0.0) + ms
		parts[piece + "#"] = maxf(float(parts.get(piece + "#", 0.0)), ms)
	var root: Node3D = city.cell_at(k)["root"]
	var r := {"land": str(city.land_at(k).get("name", "")) if city.is_open_country(k) else str(city.cell_at(k)["block_id"]),
		"ms": 0.0, "parts": [], "worst": "", "worst_ms": 0.0, "nodes": 0, "solids": 0, "drawn": 0, "surfaces": 0, "trees": 0, "multimeshes": 0}
	for piece: String in order:
		r["ms"] += float(parts[piece])
		r["parts"].append("%s %.1f" % [piece, float(parts[piece])])
		if float(parts[piece + "#"]) > float(r["worst_ms"]):
			r["worst_ms"] = float(parts[piece + "#"])
			r["worst"] = piece
	if root == null:
		r["parts"].append("not built")
		return r
	if city.has_meta("squarecost_break") and r["land"] == "wood":
		var had := root.find_children("*", "CollisionShape3D", true, false).size()
		for n in had:                      # (a second solid for every one: each tree and hedge piece twice over)
			var body := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			shape.shape = CylinderShape3D.new()
			body.add_child(shape)
			root.add_child(body)
	_count(root, r)
	return r


func _count(n: Node, r: Dictionary) -> void:
	r["nodes"] += 1
	if n is CollisionShape3D or n is CollisionPolygon3D:
		r["solids"] += 1
	elif n is MultiMeshInstance3D:
		var mm: MultiMesh = (n as MultiMeshInstance3D).multimesh
		if mm != null and mm.mesh != null and mm.visible_instance_count != 0 and mm.instance_count > 0:
			r["drawn"] += 1
			r["multimeshes"] += 1
			r["surfaces"] += mm.mesh.get_surface_count()
			r["trees"] += mm.instance_count
	elif n is MeshInstance3D:
		var mesh: Mesh = (n as MeshInstance3D).mesh
		if mesh != null:
			r["drawn"] += 1
			r["surfaces"] += mesh.get_surface_count()
	for c in n.get_children():
		_count(c, r)


## What the lag recorder's "bodies awake" reads (Godot's PHYSICS_3D_ACTIVE_OBJECTS) against the moving
## bodies counted in the tree, with the traffic and people as the game has them.
func _awake() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(-220.0, 1.0, -245.0))
	var marks: Node = load("res://tools/frame_marks.gd").new()
	add_child(marks)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--squarecost-off="):
			for rule in arg.get_slice("=", 1).split(","):
				Rules.set_value("base:" + rule, 0)
	for i in 6:
		var sum := {"physics_scripts": 0.0, "physics_engine": 0.0, "scripts": 0.0, "steps": 0.0}
		var n := 0
		var step0 := int(city.stats.get("step_usec", 0))
		var t := 0.0
		while t < 3.0:
			await get_tree().process_frame
			t += get_process_delta_time()
			if marks.frames.size() > 0:
				var f: Dictionary = marks.frames[-1]
				for key in sum:
					sum[key] += float(f.get(key, 0.0))
				n += 1
		print("SQUARECOST frames: %d, physics scripts %.1f ms, physics engine %.1f ms, scripts %.1f ms, %.2f steps a frame; the city's own step %.1f ms a frame" % [n,
			sum["physics_scripts"] / maxi(1, n), sum["physics_engine"] / maxi(1, n), sum["scripts"] / maxi(1, n), sum["steps"] / maxi(1, n), (int(city.stats.get("step_usec", 0)) - step0) / 1000.0 / maxi(1, n)])
		var moving := 0
		var bodies := 0
		for b in get_tree().root.find_children("*", "RigidBody3D", true, false):
			bodies += 1
			if not (b as RigidBody3D).sleeping and (b as RigidBody3D).linear_velocity.length() > 0.2:
				moving += 1
		var chars := 0
		for b in get_tree().root.find_children("*", "CharacterBody3D", true, false):
			chars += 1
		print("SQUARECOST awake: the monitor %d; rigid bodies %d, %d of them moving; character bodies %d; physics %.1f ms, process %.1f ms" % [
			int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS)), bodies, moving, chars,
			Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	main.quit_quietly()


func _end() -> void:
	print("SQUARECOST: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("SQUARECOST %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
