extends Node
## Check: every place you can walk is solid (item 163; walaby, 2026-12-07 morning: "there's a lot
## of ground around the mill that isn't solid").
##     godot --headless --path . -- --host --landsolid --map=base:region [--port=N]
##     ... --landsolid-only=N         the first N squares only (a quick look)
##     ... --landsolid-at=X,Z         the one square holding the point X,Z (metres)
##     ... --landsolid-block=ID       the squares of that block only (e.g. base:mill_falls)
##     ... --landsolid-fault          every solid of the first square asked is taken away once it
##                                    is built (the ground's too): it must FAIL
##     ... --landsolid-all            list every bad place, not only the first LIST
## Every named place on the map is asked: each square the map lists a block for (the city's
## blocks, Stanehollow, the quarry, the mill village and its falls, the home plots), each square
## a metro station or portal stands in, and each square a home stands in. With the loader held,
## each is built whole by the loader's own steps (core/city.gd, _build_step), then:
##   what is drawn: every mesh of the square (not its multimeshes: grass, scatter) is copied into
##     one solid on a layer nothing else uses (DRAWN), one shape a mesh, so a ray finds the
##     drawn surface and says which mesh it is;
##   a grid of rays down every STEP metres over the square (and, for a square whose drawn things
##     reach more than OVER past its edge, over all of them, up to REACH, with its neighbours'
##     solids built: the mill's banks reach far into the country): the topmost drawn surface at
##     each point is asked about if a person stands on it (no steeper than the player's
##     floor_max_angle, 50 degrees; not water, not a tree's leaves) and can walk to it: from the
##     tops on the map's ground (within SEED of it) or at the grid's edge, on to each neighbour
##     no more than CLIMB higher or lower (a top never reached is a roof, a canopy, a sill).
##     A ray on the solids a person stands on (the player's mask) must meet one within NEAR of
##     it: "hole" if it meets nothing, "low" if the solid is further under it, "steep" if the
##     solid it meets is steeper than a person stands on.
##     --landsolid-meshes counts the topmost drawn mesh at each point, and why it was or was not asked.
## Bad points next to each other (eight ways) make one bad place; a place smaller than SMALL
## points is counted but not failed (a gap a foot cannot find: a drawn kerb's lip, a seam).
## Prints LAND_SOLID lines, each bad place with its block, kind, size in square metres, middle
## (x, z), the drawn mesh most of it is, biggest first, and ends LAND_SOLID: PASS or FAIL (n), and exits 1 on FAIL.
## It asks the topmost drawn surface from above: what is under a deck it never sees (tools/oxgate_gorge.gd G22 does, at Main).

const STEP := 2.0           # metres between rays
const NEAR := 0.5           # a solid this far under (or over) the drawn surface at most
const SEED := 1.0           # a drawn top this near the map's ground is ground (where the walk begins)
const CLIMB := 1.5          # a person gets from one point to the next (STEP away) if it is no more than this higher or lower
const ABOVE := 80.0         # rays start this far over the square's pad
const BELOW := 80.0         # and end this far under it
const SMALL := 2            # a bad place of fewer points than this is counted, not failed
const LIST := 25            # bad places printed, biggest first (all with --landsolid-all)
const OFF := Vector2(0.137, 0.071)  # the grid set off round metres: a box's edge on a round metre is not grazed by every ray along it
const NUDGE := Vector3(0.13, 0.0, 0.07)     # a ray that runs down a vertical face is asked again this far off
const DRAWN := 1 << 30      # the drawn copy's layer
const OVER := 4.0           # a square whose drawn things reach further than this past its edge is asked over all of them
const REACH := 100.0        # but no further than this past its edge
const BATCH := 6            # squares built, rayed and taken down together

var main: Node
var city: Node
var me: Node3D
var only := 0
var at := Vector2.INF
var block_only := ""
var fault := false
var faulted := Vector2i(1 << 30, 0)   # --landsolid-fault: the square whose solids are taken away, each time it is built
var list_all := false
var show_meshes := false
var mesh_tops := {}         # --landsolid-meshes: the topmost drawn mesh at each point, counted, and why it was not asked
var max_slope := cos(deg_to_rad(50.0))
var places: Array = []      # every bad place: {block, k, kind, n, mid, mesh}
var stats := {"squares": 0, "rays": 0, "walkable": 0, "bad": 0, "small": 0, "skipped_roof": 0, "skipped_steep": 0, "skipped_water": 0, "skipped_tree": 0, "skipped_moving": 0, "nothing_drawn": 0}


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--landsolid-only="):
			only = int(a.get_slice("=", 1))
		elif a.begins_with("--landsolid-at="):
			var v := a.get_slice("=", 1)
			at = Vector2(float(v.get_slice(",", 0)), float(v.get_slice(",", 1)))
		elif a.begins_with("--landsolid-block="):
			block_only = a.get_slice("=", 1)
		elif a == "--landsolid-fault":
			fault = true
		elif a == "--landsolid-all":
			list_all = true
		elif a == "--landsolid-meshes":
			show_meshes = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	if me is CharacterBody3D:
		max_slope = cos((me as CharacterBody3D).floor_max_angle)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	var jobs := _squares()
	if only > 0:
		jobs = jobs.slice(0, only)
	print("LAND_SOLID squares: %d asked (map %s)" % [jobs.size(), main.map_id])
	if jobs.is_empty():
		print("LAND_SOLID: FAIL (no square to ask)")
		get_tree().quit(1)
		return
	city.set_physics_process(false)          # the loader held: nothing builds or takes down a square but this tool
	me.global_position = Vector3(0, 2000, 0)
	me.set_physics_process(false)
	for k in city.cells.keys() + city._open.keys():
		_take_down(k)
	_free_pile()
	await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	var i := 0
	var wide: Array = []                     # squares whose drawn things reach over their edge: asked alone, with their neighbours built
	while i < jobs.size():
		var round: Array = jobs.slice(i, i + BATCH)
		var first := i == 0
		i += BATCH
		var copies: Array = []
		for job: Array in round:
			var k: Vector2i = job[0]
			_take_down(k)
			city._load(k)
			if fault and first and job == round[0]:
				faulted = k
			if k == faulted:
				_make_fault(k)
			copies.append(_drawn_copy(k))
		await get_tree().physics_frame
		await get_tree().physics_frame
		for j in round.size():
			if _over_edge(round[j][0], copies[j]):
				wide.append(round[j])
				continue
			_ask(round[j][0], round[j][1], copies[j], _others(copies, j), _square_rect(round[j][0]))
		for j in round.size():
			if copies[j][0] != null:
				(copies[j][0] as Node).free()
			_take_down(round[j][0])
		_free_pile()
	for job: Array in wide:
		var k: Vector2i = job[0]
		city._load(k)
		if k == faulted:
			_make_fault(k)               # (built again here: the fault made again)
		var copy := _drawn_copy(k)
		var rect := _square_rect(k).merge(copy[3]).intersection(_square_rect(k).grow(REACH))
		var around: Array = []
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				var nb: Vector2i = k + Vector2i(dx, dz)
				if nb != k and rect.intersects(_square_rect(nb)) and city.cell_at(nb) != null:
					city._load(nb)           # (their solids only: their drawn ground is not copied, so this square's own drawn things are the tops asked)
					around.append(nb)
		await get_tree().physics_frame
		await get_tree().physics_frame
		stats["wide"] = int(stats.get("wide", 0)) + 1
		_ask(k, job[1], copy, [], rect)
		(copy[0] as Node).free()
		_take_down(k)
		for nb in around:
			_take_down(nb)
		_free_pile()
	city.set_physics_process(true)
	print("LAND_SOLID done in %.1f s: %s" % [(Time.get_ticks_msec() - t0) / 1000.0, str(stats)])
	_end()


func _square_rect(k: Vector2i) -> Rect2:
	var cs: float = city.cell_size
	return Rect2(k.x * cs - cs * 0.5, k.y * cs - cs * 0.5, cs, cs)


## Do square k's drawn things (not its water or trees) reach more than OVER past its edge?
func _over_edge(k: Vector2i, copy: Array) -> bool:
	if copy[0] == null or (copy[3] as Rect2).size == Vector2.ZERO:
		return false
	return not _square_rect(k).grow(OVER).encloses(copy[3])


func _others(copies: Array, j: int) -> Array:
	var out: Array = []
	for c in copies.size():
		if c != j and copies[c][0] != null:
			out.append((copies[c][0] as StaticBody3D).get_rid())
	return out


## The squares to ask, [k, what it is], the named blocks first (by key), then stations and homes.
func _squares() -> Array:
	var want := {}
	for k: Vector2i in city.cells:
		want[k] = str(city.cells[k]["block_id"])
	var lines = city.ways.lines if city.ways != null else null
	if lines != null:
		if not lines._made:
			lines._make(city.cell_size)
		for st: Dictionary in lines.stations:
			if not want.has(st["k"]):
				want[st["k"]] = "station %s" % st["name"]
		for p: Dictionary in lines.portals:
			if not want.has(p["k"]):
				want[p["k"]] = "portal of %s" % p["line"]
	for h in main.map.get("homes", []):
		var hp: Array = h.get("at", [0, 0])
		var hk := Vector2i(roundi(float(hp[0]) / city.cell_size), roundi(float(hp[1]) / city.cell_size))
		if not want.has(hk):
			want[hk] = "home %s" % h.get("id", "?")
	var keys: Array = want.keys()
	keys.sort()
	var out: Array = []
	for k: Vector2i in keys:
		if at != Vector2.INF and k != Vector2i(roundi(at.x / city.cell_size), roundi(at.y / city.cell_size)):
			continue
		if block_only != "" and str(want[k]) != block_only:
			continue
		if city.cell_at(k) == null:
			continue
		out.append([k, want[k]])
	return out


func _take_down(k: Vector2i) -> void:
	var cell = city.cell_at(k)
	if cell == null:
		return
	if cell.has("building"):
		city._drop_build(k)
	elif cell["root"] != null:
		city._unload(k)


func _free_pile() -> void:
	while not city._to_free.is_empty():
		city._free_one()


func _root(k: Vector2i) -> Node3D:
	var cell = city.cell_at(k)
	if cell == null:
		return null
	return cell["building"]["root"] if cell.has("building") else cell["root"]


## The made fault: every solid of the square switched off.
func _make_fault(k: Vector2i) -> void:
	var root := _root(k)
	var n := 0
	for c in root.find_children("*", "CollisionShape3D", true, false):
		(c as CollisionShape3D).disabled = true
		n += 1
	for c in root.find_children("*", "CollisionObject3D", true, false):
		(c as CollisionObject3D).collision_layer = 0
	print("LAND_SOLID fault: %d solid shapes of %s taken away" % [n, k])


## Every mesh of square k copied into one solid on DRAWN: [body or null, [mesh names by shape], water names].
func _drawn_copy(k: Vector2i) -> Array:
	var root := _root(k)
	if root == null:
		return [null, [], {}, Rect2()]
	var body := StaticBody3D.new()
	body.name = "LandSolidDrawn"
	body.collision_layer = DRAWN
	body.collision_mask = 0
	var names: Array = []
	var water := {}
	var rect := Rect2()
	var have := false
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null or not _shown(mi, root):
			continue
		# A far level (drawn only past its visibility_range_begin, as the open station's StationFar past
		# 160 m) stands in for the near model at a distance and is never stood on: its few boxes (a
		# footbridge's railings as one block 1.1 m tall) are not the surface (Windows 341).
		if mi.visibility_range_begin > 0.0:
			continue
		var faces: PackedVector3Array = _faces_but_rails(mi)
		if faces.is_empty():
			continue
		var xf := mi.global_transform
		for f in faces.size():
			faces[f] = xf * faces[f]
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = sh
		body.add_child(cs)
		var nm := _name_of(mi, root)
		if _is_water(mi):
			water[names.size()] = "water"
		elif _is_tree(mi):
			water[names.size()] = "tree"
		elif _is_moving(mi):
			water[names.size()] = "moving"
		else:
			for f in faces.size():
				var q := Vector2(faces[f].x, faces[f].z)
				if not have:
					rect = Rect2(q, Vector2.ZERO)
					have = true
				else:
					rect = rect.expand(q)
		names.append(nm)
	main.world.add_child(body)
	return [body, names, water, rect]


## A mesh's faces, less those of a handrail (a surface whose material is named "rail_hand", as
## art/ names it): a hand holds it, no foot stands on it, and a 5 cm rail 0.9 m over a stair's ramp
## lined up with the rays read as a floor 0.93 m over its solid (the Megacorp tower's stair, Windows 342).
func _faces_but_rails(mi: MeshInstance3D) -> PackedVector3Array:
	var mesh := mi.mesh
	var rails := false
	for s in mesh.get_surface_count():
		var mat := mi.get_active_material(s)
		if mat != null and mat.resource_name.to_lower().contains("rail_hand"):
			rails = true
	if not rails:
		return mesh.get_faces()
	var out := PackedVector3Array()
	for s in mesh.get_surface_count():
		var mat := mi.get_active_material(s)
		if mat != null and mat.resource_name.to_lower().contains("rail_hand"):
			continue
		var arr: Array = mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx = arr[Mesh.ARRAY_INDEX]
		if idx is PackedInt32Array and not (idx as PackedInt32Array).is_empty():
			for i in (idx as PackedInt32Array):
				out.append(v[i])
		else:
			out.append_array(v)
	return out


## Is it drawn (every parent up to the square's root shown)?
func _shown(n: Node3D, root: Node3D) -> bool:
	var p: Node = n
	while p != null and p != root:
		if p is Node3D and not (p as Node3D).visible:
			return false
		p = p.get_parent()
	return true


func _name_of(n: Node, root: Node) -> String:
	var parts: Array = []
	var p := n
	while p != null and p != root and parts.size() < 3:
		parts.push_front(str(p.name))
		p = p.get_parent()
	return "/".join(parts)


## A machine's turning part (Windows 406, item 543): not ground. art/quarry_machines.py builds the jib, the hook,
## the jaw, the flywheels and the rollers with "No solid shape: it moves", on purpose, and the quarry's drive turns
## them by these names (core/blocks/quarry_drive.gd); a roller's end standing 1.3 m over the ground is not a floor.
const MOVING := ["quarry_roller", "quarry_jaw", "quarry_flywheel", "quarry_jib", "quarry_hook"]


func _is_moving(mi: MeshInstance3D) -> bool:
	var n: Node = mi
	for _i in 3:
		if n == null:
			break
		var s := str(n.name).to_lower()
		for m: String in MOVING:
			if s.begins_with(m):
				return true
		n = n.get_parent()
	return false


## A tree's or a bush's leaves: not ground (its trunk is solid or not by its own file).
func _is_tree(mi: MeshInstance3D) -> bool:
	var s := (str(mi.name) + " " + str(mi.get_parent().name)).to_lower()
	return s.begins_with("tree") or s.contains(" tree") or s.contains("bush") or s.contains("reed") or s.contains("leaves") or s.contains("canopy")


func _is_water(mi: MeshInstance3D) -> bool:
	var s := (str(mi.name) + " " + str(mi.get_parent().name)).to_lower()
	if s.contains("water") or s.contains("river") or s.contains("pond") or s.contains("creek") or s.contains("falls") or s.contains("pool"):
		return true
	var mat := mi.material_override if mi.material_override != null else (mi.get_active_material(0) if mi.mesh.get_surface_count() > 0 else null)
	if mat != null:
		var mp := str(mat.resource_name + " " + mat.resource_path).to_lower()
		if mp.contains("water"):
			return true
	return false


## The rays over square k.
func _ask(k: Vector2i, what: String, copy: Array, others: Array, area: Rect2) -> void:
	stats["squares"] += 1
	if copy[0] == null:
		return
	var space := (copy[0] as StaticBody3D).get_world_3d().direct_space_state
	var names: Array = copy[1]
	var water: Dictionary = copy[2]
	var cs: float = city.cell_size
	var o: Vector3 = city.origin(k)
	var nx := int(ceil(area.size.x / STEP))
	var nz := int(ceil(area.size.y / STEP))
	var top := o.y + ABOVE
	var bottom := o.y - BELOW
	var drawn_q := PhysicsRayQueryParameters3D.new()
	drawn_q.collision_mask = DRAWN
	drawn_q.hit_back_faces = true
	drawn_q.exclude = others
	var solid_q := PhysicsRayQueryParameters3D.new()
	solid_q.collision_mask = me.collision_mask if me.collision_mask != 0 else 1
	solid_q.hit_back_faces = false
	solid_q.exclude = [me.get_rid()]
	# First pass: the drawn top at every point.
	var tops := {}
	for gi in nx:
		for gj in nz:
			var x := area.position.x + STEP * (gi + 0.5) + OFF.x
			var z := area.position.y + STEP * (gj + 0.5) + OFF.y
			drawn_q.from = Vector3(x, top, z)
			drawn_q.to = Vector3(x, bottom, z)
			var hit := space.intersect_ray(drawn_q)
			stats["rays"] += 1
			if hit.is_empty():
				stats["nothing_drawn"] += 1
				continue
			tops[Vector2i(gi, gj)] = hit
	# Which tops a person stands on (not steep, not water), and which of those can be walked to:
	# from the drawn tops that lie on the map's ground (within SEED of it), on to each neighbour
	# no more than CLIMB higher or lower. A top not reached is a roof, a canopy, a wall's coping.
	var stand := {}
	var why := {}
	for g: Vector2i in tops:
		var hit: Dictionary = tops[g]
		var shape := int(hit["shape"])
		if absf((hit["normal"] as Vector3).y) < max_slope:
			why[g] = "steep"
		elif water.has(shape):
			why[g] = water[shape]
		else:
			stand[g] = true
	var reached := {}
	var todo: Array = []
	for g: Vector2i in stand:
		var p0: Vector3 = tops[g]["position"]
		var edge := g.x == 0 or g.y == 0 or g.x == nx - 1 or g.y == nz - 1     # (where a person walks in from the next square: a block's own land, the mill's banks, meets it there)
		if edge or absf(p0.y - city.height(p0.x, p0.z)) <= SEED:
			reached[g] = true
			todo.append(g)
	while not todo.is_empty():
		var c: Vector2i = todo.pop_back()
		var cy: float = (tops[c]["position"] as Vector3).y
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nb: Vector2i = c + d
			if stand.has(nb) and not reached.has(nb) and absf((tops[nb]["position"] as Vector3).y - cy) <= CLIMB:
				reached[nb] = true
				todo.append(nb)
	var bad := {}                            # Vector2i -> [kind, mesh name]
	for g: Vector2i in tops:
		var hit: Dictionary = tops[g]
		var p: Vector3 = hit["position"]
		var shape := int(hit["shape"])
		var w: String = why.get(g, "asked" if reached.has(g) else "roof")
		if show_meshes:
			var key := "%s %s" % [names[shape] if shape < names.size() else "?", w]
			mesh_tops[key] = int(mesh_tops.get(key, 0)) + 1
		if w != "asked":
			stats["skipped_" + w] += 1
			continue
		stats["walkable"] += 1
		solid_q.from = Vector3(p.x, p.y + 1.6, p.z)
		solid_q.to = Vector3(p.x, bottom, p.z)
		var s := space.intersect_ray(solid_q)
		stats["rays"] += 1
		if not s.is_empty() and absf((s["normal"] as Vector3).y) < 0.05:
			# (a ray straight down the face of a kerb, a post or a wall: asked again a hand's width off it)
			solid_q.from += NUDGE
			solid_q.to += NUDGE
			s = space.intersect_ray(solid_q)
			stats["rays"] += 1
			stats["nudged"] = int(stats.get("nudged", 0)) + 1
		var kind := ""
		if s.is_empty():
			kind = "hole"
		elif (s["position"] as Vector3).y < p.y - NEAR:
			kind = "low"
		elif (s["position"] as Vector3).y <= p.y + NEAR and (s["normal"] as Vector3).y < max_slope:
			kind = "steep"           # (a solid higher than that is a thing standing there: a wall, a step, not the ground's business)
		if kind != "":
			var solid_what := "nothing"
			if not s.is_empty():
				var col: Object = s["collider"]
				solid_what = "%s (normal y %.2f, %.2f m under)" % [str((col as Node).name) if col is Node else "?", (s["normal"] as Vector3).y, p.y - (s["position"] as Vector3).y]
			bad[g] = [kind, names[shape] if shape < names.size() else "?", solid_what]
	stats["bad"] += bad.size()
	# Bad points next to each other make one place.
	var seen := {}
	for g: Vector2i in bad:
		if seen.has(g):
			continue
		var group: Array = []
		var near: Array = [g]
		seen[g] = true
		while not near.is_empty():
			var c: Vector2i = near.pop_back()
			group.append(c)
			for dx in [-1, 0, 1]:
				for dz in [-1, 0, 1]:
					var nb := c + Vector2i(dx, dz)
					if bad.has(nb) and not seen.has(nb):
						seen[nb] = true
						near.append(nb)
		var kinds := {}
		var meshes := {}
		var solids := {}
		var mid := Vector2.ZERO
		var y := 0.0
		for c: Vector2i in group:
			var b: Array = bad[c]
			kinds[b[0]] = int(kinds.get(b[0], 0)) + 1
			meshes[b[1]] = int(meshes.get(b[1], 0)) + 1
			solids[b[2]] = int(solids.get(b[2], 0)) + 1
			var hp: Vector3 = tops[c]["position"]
			mid += Vector2(hp.x, hp.z)
			y += hp.y
		mid /= group.size()
		places.append({"what": what, "k": k, "n": group.size(), "mid": mid, "y": y / group.size(), "kinds": kinds, "mesh": _most(meshes), "solid": _most(solids)})


func _most(d: Dictionary) -> String:
	var best := ""
	var bn := -1
	for key in d:
		if int(d[key]) > bn:
			bn = int(d[key])
			best = str(key)
	return best


func _end() -> void:
	places.sort_custom(func(a, b): return int(a["n"]) > int(b["n"]))
	if show_meshes:
		var keys: Array = mesh_tops.keys()
		keys.sort_custom(func(a, b): return int(mesh_tops[a]) > int(mesh_tops[b]))
		for key in keys.slice(0, 60):
			print("LAND_SOLID mesh: %d %s" % [mesh_tops[key], key])
	var failing: Array = places.filter(func(p): return int(p["n"]) >= SMALL)
	stats["small"] = places.size() - failing.size()
	var by_what := {}
	for p: Dictionary in failing:
		by_what[p["what"]] = int(by_what.get(p["what"], 0)) + int(p["n"])
	if not by_what.is_empty():
		print("LAND_SOLID by block (m2 not solid): %s" % str(by_what))
	var shown := 0
	for p: Dictionary in failing:
		if shown >= LIST and not list_all:
			break
		shown += 1
		print("LAND_SOLID bad: %s at square %s: %d m2 %s, middle (%.1f, %.1f) at y %.1f, drawn by %s, the solid met: %s" % [p["what"], p["k"], int(p["n"] * STEP * STEP), str(p["kinds"]), p["mid"].x, p["mid"].y, p["y"], p["mesh"], p["solid"]])
	if failing.is_empty():
		print("LAND_SOLID: PASS (%d squares, %d walkable points, %d small gaps not failed)" % [stats["squares"], stats["walkable"], stats["small"]])
	else:
		var total := 0
		for p: Dictionary in failing:
			total += int(p["n"])
		print("LAND_SOLID: FAIL (%d places, %d m2 not solid, over %d squares; biggest: %s at (%.0f, %.0f))" % [failing.size(), int(total * STEP * STEP), stats["squares"], failing[0]["what"], failing[0]["mid"].x, failing[0]["mid"].y])
	get_tree().quit(0 if failing.is_empty() else 1)
