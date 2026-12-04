extends Node
## Development tool: what is the picture made of?
##     -- --host --census            (add --at=x,z to stand somewhere else)
## The host's player stands in the middle of town. Once the blocks around are built it
## counts every separate thing the renderer is given, by where it comes from: each
## block's ground, street things, lamps, buildings; the far view; every kind of loose
## thing (a car is seventeen parts, so is a person). For each: how many separate
## pieces, how many different meshes and materials among them, how many triangles.
## With a window it also reports what the renderer says it drew (things, batches,
## triangles, for the view and for shadows) and the graphics memory held.
## Ends with CENSUS done.

var main: Node
var city: Node


func run(m: Node) -> void:
	main = m
	city = main.city
	var at := Vector2(38, 38)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--at="):
			var xz := arg.trim_prefix("--at=").split(",")
			at = Vector2(float(xz[0]), float(xz[1]))
	Rules.set_value("base:time_of_day", 13.0)
	await get_tree().create_timer(1.5).timeout
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x, 1.0, at.y))
	me.rotation.y = PI * 0.25
	city.refresh()
	await get_tree().create_timer(10.0).timeout
	var groups: Dictionary = {}          # name -> {"pieces", "batched", "copies", "meshes", "materials", "triangles"}
	var blocks := 0
	for k: Vector2i in city.cells:
		var root: Node3D = city.cells[k]["root"]
		if root == null:
			continue
		blocks += 1
		for child in root.get_children():
			var what := "block: " + str(child.name)
			if child is StaticBody3D and not ["Ground", "Street"].has(str(child.name)):
				what = "block: buildings"
			_count(child, what, groups)
	for k in city.far:
		if city.far[k].is_visible_in_tree():
			_count(city.far[k], "far view, cell by cell", groups)
	for g in city.far_groups:
		if city.far_groups[g][1].visible:
			_count(city.far_groups[g][1], "far view, groups", groups)
	for e in main.entities.get_children():
		var data = e.get_meta("data", {})
		_count(e, "thing: " + str(data.get("id", e.name)), groups)
	for p in main.players.get_children():
		_count(p, "player", groups)
	var names := groups.keys()
	names.sort_custom(func(x, y): return groups[x]["pieces"] + groups[x]["batched"] > groups[y]["pieces"] + groups[y]["batched"])
	var total := {"pieces": 0, "batched": 0, "triangles": 0, "meshes": 0, "materials": 0}
	print("CENSUS %d blocks built, %d alive, at (%.0f, %.0f)" % [blocks, city.live_count(), at.x, at.y])
	print("CENSUS %-28s %7s %8s %8s %8s %10s %10s" % ["where", "of them", "pieces", "batches", "meshes", "materials", "triangles"])
	for n in names:
		var g: Dictionary = groups[n]
		print("CENSUS %-28s %7d %8d %8d %8d %10d %10d" % [n, g["nodes"], g["pieces"], g["batched"], g["meshes"].size(), g["materials"].size(), g["triangles"]])
		for key in ["pieces", "batched", "triangles"]:
			total[key] += g[key]
		total["meshes"] += g["meshes"].size()
		total["materials"] += g["materials"].size()
	print("CENSUS %-28s %7s %8d %8d %8d %10d %10d" % ["all", "", total["pieces"], total["batched"], total["meshes"], total["materials"], total["triangles"]])
	print("CENSUS (pieces: separate meshes, each drawn by itself; batches: groups of copies drawn together)")
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var vp := get_viewport()
		print("CENSUS drawn, in view: %d things, %d batches, %d triangles; for shadows: %d things, %d batches, %d triangles" % [
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_OBJECTS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)])
		print("CENSUS graphics memory: %.0f MB in all (meshes and other buffers %.0f MB, pictures %.0f MB)" % [
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0,
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0,
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0])
		# How fast it runs standing here, unlocked from the screen.
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		await get_tree().create_timer(1.0).timeout
		var began := Time.get_ticks_usec()
		var frames := 0
		while Time.get_ticks_usec() - began < 5000000:
			await get_tree().process_frame
			frames += 1
		print("CENSUS %.0f frames a second standing here" % (frames / ((Time.get_ticks_usec() - began) / 1000000.0)))
	print("CENSUS done")
	get_tree().quit()


func _count(node: Node, what: String, groups: Dictionary) -> void:
	if not groups.has(what):
		groups[what] = {"nodes": 0, "pieces": 0, "batched": 0, "copies": 0, "meshes": {}, "materials": {}, "triangles": 0}
	var g: Dictionary = groups[what]
	g["nodes"] += 1
	var all: Array = node.find_children("*", "GeometryInstance3D", true, false)
	if node is GeometryInstance3D:
		all.append(node)
	for n in all:
		if not (n as Node3D).is_visible_in_tree():
			continue
		var mesh: Mesh = null
		var copies := 1
		if n is MeshInstance3D:
			mesh = n.mesh
			g["pieces"] += 1
		elif n is MultiMeshInstance3D and n.multimesh != null:
			mesh = n.multimesh.mesh
			copies = n.multimesh.instance_count
			g["batched"] += 1
			g["copies"] += copies
		if mesh == null:
			continue
		g["meshes"][mesh.get_rid()] = true
		for s in mesh.get_surface_count():
			var mat: Material = n.material_override if n.material_override else (n.get_surface_override_material(s) if n is MeshInstance3D else null)
			if mat == null:
				mat = mesh.surface_get_material(s)
			if mat != null:
				g["materials"][mat.get_rid()] = true
		var tris := 0
		if mesh is ArrayMesh:
			for s in mesh.get_surface_count():
				var len_i: int = mesh.surface_get_array_index_len(s)
				tris += (len_i if len_i > 0 else mesh.surface_get_array_len(s)) / 3
		elif mesh is BoxMesh:
			tris = 12
		g["triangles"] += tris * copies
