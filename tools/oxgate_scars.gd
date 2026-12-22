extends Node
## Check: the repairs and wear on Oxgate's Main Street (core/ways.gd scars_in; tools/make_oxgate_scars.py says where and why).
## In the real game, a block at a time:
##   S0 every scar its file places is drawn, where it is placed;
##   S1 a block's are one draw, two at the most, and no more than 2% of the block's triangles;
##   S2 each lies on the drawn road, 2 to 20 mm over it, everywhere along it;
##   S3 none lies under the road's own paint.
##     godot --headless --path . tools/oxgate_scars.tscn -- --solo --map=base:region
## On a guest: the same with --join=127.0.0.1 for --solo, and the port of a host on that map. It ends with OXGATE_SCARS_LAID: PASS or FAIL.
## To see it fail: --noscars (S0), --scars-break=high (S2), --break=paint (the first scar of a block looked for on the yellow line: S0, S3),
## --break=dear (each triangle counted as two hundred: S1). --block=-7700: that block alone.

var main: Node
var failed := 0
var broke := ""
var only := 0
var asked := 0
var judged := 0             # (a block whose reading broke off counts for nothing, and so fails)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--block="):
			only = int(a.get_slice("=", 1))
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_SCARS_LAID %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A mesh's faces in the world, by the 4 m bucket of the ground they touch.
func _faces(nodes: Array) -> Dictionary:
	var out := {}
	for mi: MeshInstance3D in nodes:
		var f := mi.mesh.get_faces()
		for i in range(0, f.size(), 3):
			var t := [mi.global_transform * f[i], mi.global_transform * f[i + 1], mi.global_transform * f[i + 2]]
			for x in range(floori(minf(t[0].x, minf(t[1].x, t[2].x)) / 4.0), floori(maxf(t[0].x, maxf(t[1].x, t[2].x)) / 4.0) + 1):
				for z in range(floori(minf(t[0].z, minf(t[1].z, t[2].z)) / 4.0), floori(maxf(t[0].z, maxf(t[1].z, t[2].z)) / 4.0) + 1):
					if not out.has(Vector2i(x, z)):
						out[Vector2i(x, z)] = []
					out[Vector2i(x, z)].append(t)
	return out


## The heights of every face over a place on the ground.
func _over(faces: Dictionary, q: Vector2) -> Array:
	var out: Array = []
	for t: Array in faces.get(Vector2i(floori(q.x / 4.0), floori(q.y / 4.0)), []):
		var w := Geometry3D.get_triangle_barycentric_coords(Vector3(q.x, 0, q.y), Vector3(t[0].x, 0, t[0].z), Vector3(t[1].x, 0, t[1].z), Vector3(t[2].x, 0, t[2].z))
		if w.x >= 0.0 and w.y >= 0.0 and w.z >= 0.0 and absf(w.x + w.y + w.z - 1.0) < 0.001:      # (a face on edge gives 0, 0, 0)
			out.append(t[0].y * w.x + t[1].y * w.y + t[2].y * w.z)
	return out


func _triangles(root: Node) -> int:
	var n := 0
	for g in root.find_children("*", "GeometryInstance3D", true, false):
		var mesh: Mesh = null
		var times := 1
		if g is MeshInstance3D:
			mesh = g.mesh
		elif g is MultiMeshInstance3D and g.multimesh != null:
			mesh = g.multimesh.mesh
			times = g.multimesh.instance_count
		if mesh != null:
			n += mesh.get_faces().size() / 3 * times
	return n


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for n in 3600:           # (a guest is on its own map until the host's arrives)
		if main.city.cell_at(Vector2i(-70, 80)) != null:
			break
		await get_tree().physics_frame
	_say(main.city.cell_at(Vector2i(-70, 80)) != null, "the map has Oxgate's Main Street")
	var blocks := {}         # the block's middle -> its scars
	main.city.ways.scars_in(Vector2i.ZERO)
	for cell: Vector2i in main.city.ways._scars:
		blocks[cell.x * 100] = blocks.get(cell.x * 100, []) + main.city.ways._scars[cell]
	var mids := blocks.keys()
	mids.sort()
	mids.reverse()
	_say(mids.size() >= 15, "%d blocks have scars" % mids.size())
	for mid: int in mids:
		if only == 0 or mid == only:
			await _block(mid, blocks[mid])
			asked += 1
	_say(judged == asked and asked > 0, "%d of %d blocks judged to the end" % [judged, asked])
	print("OXGATE_SCARS_LAID: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly(0 if failed == 0 else 1)


func _block(mid: int, planned: Array) -> void:
	main.local_player().global_position = main.ground(Vector3(mid, 0, 7950)) + Vector3.UP * 0.3
	var roots: Array = []
	for n in 1800:
		await get_tree().physics_frame
		roots = []
		for j in [79, 80]:
			var root = main.city.cell_at(Vector2i(mid / 100, j)).get("root")
			if root != null and is_instance_valid(root):
				roots.append(root)
		if roots.size() == 2 and not roots.filter(func(r): return r.get_node_or_null("Ways") != null).is_empty():
			break
	await get_tree().create_timer(4.0).timeout
	var ways: Array = []
	var laid: Array = []
	var all := 0
	for r: Node in roots:
		for m in r.find_children("Ways", "MeshInstance3D", true, false):
			ways.append(m)
		for m in r.find_children("WayScars*", "MeshInstance3D", true, false):
			laid.append(m)
		all += _triangles(r)
	var few := 0
	for m: MeshInstance3D in laid:
		few += m.mesh.get_faces().size() / 3
	if broke == "dear":
		few *= 200
	_say(laid.size() <= 2 and few <= all * 0.02, "%d S1: %d draw(s), %d triangles of the block's %d (%.2f%%)" % [mid, laid.size(), few, all, 100.0 * few / maxi(1, all)])
	var road := _faces(ways)
	var scars := _faces(laid)
	var lost: Array = []
	var off: Array = []
	var under: Array = []
	var least := INF
	var most := -INF
	for i in planned.size():
		var sc: Dictionary = planned[i]
		var at: Vector2 = sc["at"]
		if broke == "paint" and i == 0:
			at.y = 7950.2
		var half: Vector2 = sc["half"] - Vector2.ONE * 0.04
		var gone := 0
		var points := 0
		for a in 9:
			for b in 5:
				var q: Vector2 = at + (Vector2(a / 4.0 - 1.0, b / 2.0 - 1.0) * half).rotated(sc["turn"])
				points += 1
				var ours := _over(scars, q)
				var its := _over(road, q)
				if ours.is_empty() or its.is_empty():
					gone += 1
					if broke != "paint":
						continue
				its.sort()
				var y: float = ours.min() if not ours.is_empty() else its[0] + 0.008
				var gap: float = y - its[0]
				least = minf(least, gap)
				most = maxf(most, gap)
				if (gap < 0.002 or gap > 0.02) and not off.has(sc["picture"]):
					off.append(sc["picture"])
				if its[-1] > y + 0.001 and not under.has(sc["picture"]):
					under.append(sc["picture"])
		if gone > 0:
			lost.append("%s (%d of %d places)" % [sc["picture"], gone, points])
	_say(lost.is_empty(), "%d S0: %d of %d scars drawn where they are placed%s" % [mid, planned.size() - lost.size(), planned.size(), "" if lost.is_empty() else ": not " + ", ".join(lost)])
	_say(off.is_empty() and least < INF, "%d S2: they lie %.1f to %.1f mm over the road%s" % [mid, least * 1000.0, most * 1000.0, "" if off.is_empty() else ": wrong " + ", ".join(off)])
	_say(under.is_empty(), "%d S3: %s" % [mid, "none under the road's paint" if under.is_empty() else "under the paint: " + ", ".join(under)])
	judged += 1
