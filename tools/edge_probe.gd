extends Node
## Read-only probe and pictures: how the map's edge looks from outside it (core/city.gd's far ring, core/map_view.gd's outside).
##     godot --path . res://tools/edge_probe.tscn -- --solo --map=base:region --port=N [--probe-out=<folder under .test/>] [--probe-pics]
## Prints EDGE lines: which of the extent's edges are under water, the far ring's height at points past the south and west
## edges, and the corner map's and big map's colour past each edge. With --probe-pics it also saves the 3D views and both maps
## under .test/<--probe-out=, default tmp/pics>/. It checks nothing: it is what the before and after are read from.
## Ends EDGE_PROBE: DONE.

var main: Node


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	main = get_parent()
	var out := "tmp/pics"
	var pics := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--probe-out="):
			out = a.get_slice("=", 1)
		if a == "--probe-pics":
			pics = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var city: Node = main.city
	var lo: Vector2i = city._ext_lo
	var hi: Vector2i = city._ext_hi + Vector2i.ONE
	print("EDGE extent corners %s to %s, water_level %.1f seabed %.1f" % [lo, hi, city.water_level, city.seabed])
	for side in ["north", "south", "west", "east"]:
		var wet := 0
		var n := 0
		for k in range(0, 200):
			var c := Vector2i(lo.x + k, lo.y) if side == "north" else (Vector2i(lo.x + k, hi.y) if side == "south" else (Vector2i(lo.x, lo.y + k) if side == "west" else Vector2i(hi.x, lo.y + k)))
			if c.x > hi.x or c.y > hi.y:
				break
			n += 1
			if float(city.corner_h.get(c, city.seabed)) <= city.water_level:
				wet += 1
		print("EDGE %s: %d of %d corners under water" % [side, wet, n])
	var cs: float = city.cell_size
	var runs := ""
	var was := false
	for k in range(lo.x, hi.x + 1):
		var w: bool = float(city.corner_h.get(Vector2i(k, hi.y), city.seabed)) <= city.water_level
		if w != was:
			runs += " %s from x %d" % ["wet" if w else "dry", k]
			was = w
	print("EDGE south edge runs:" + runs)
	for z in [10100.0, 10300.0, 10400.0, 10800.0, 11500.0, 12500.0]:
		print("EDGE ground at (-9936, %.0f): %.1f" % [z, main.ground(Vector3(-9936.0, 0.0, z)).y])
	var mid_x := (lo.x + hi.x) / 2
	var mid_y := (lo.y + hi.y) / 2
	var spots := {
		"south mid": Vector2i(mid_x, hi.y + 20), "south mid near": Vector2i(mid_x, hi.y + 2),
		"south at x=-9936": Vector2i(int(-9936.0 / cs + 0.5), hi.y + 20),
		"west mid": Vector2i(lo.x - 20, mid_y), "west mid near": Vector2i(lo.x - 2, mid_y),
		"north mid": Vector2i(mid_x, lo.y - 20), "east mid": Vector2i(hi.x + 20, mid_y),
		"SW corner": Vector2i(lo.x - 10, hi.y + 10), "west just north of SW": Vector2i(lo.x - 20, hi.y - 6),
	}
	for name in spots:
		var c: Vector2i = spots[name]
		var r: Vector3 = city._far_ring_at(c, lo, hi)
		print("EDGE ring %-24s corner %s at (%.0f, %.0f): y %.1f (%s)" % [name, c, r.x, r.z, r.y, "ABOVE water" if r.y > city.water_level else "under water"])
	if "--probe-nodes" in OS.get_cmdline_user_args():
		for n in main.find_children("*", "VisualInstance3D", true, false):
			var bb: AABB = (n as VisualInstance3D).global_transform * (n as VisualInstance3D).get_aabb()
			if bb.end.z > 10450.0 and bb.position.x < -8000.0 and bb.end.x > -12000.0 and bb.size.x > 400.0:
				print("EDGE node %s %s aabb %s" % [(n as Node).get_path(), (n as Node).get_class(), bb])
	var mv: Node = main.map_view
	var ext_lo: Vector2 = mv.from
	var ext_hi: Vector2 = mv.from + mv.extent
	var mx := (ext_lo.x + ext_hi.x) * 0.5
	var mz := (ext_lo.y + ext_hi.y) * 0.5
	for pair in [["south", Vector2(mx, ext_hi.y + 300)], ["west", Vector2(ext_lo.x - 300, mz)], ["north", Vector2(mx, ext_lo.y - 300)], ["east", Vector2(ext_hi.x + 300, mz)]]:
		var col: Color = mv.colour_at(pair[1].x, pair[1].y)
		print("EDGE map past the %s edge: colour %s, sea colour %s" % [pair[0], col.to_html(false), Color(str(mv.style["sea"])).to_html(false)])
	print("EDGE sync_line: %s" % mv.sync_line())
	if pics:
		await _pictures(out)
	print("EDGE_PROBE: DONE")
	get_tree().quit(0)


func _save(name: String, out: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var folder := ProjectSettings.globalize_path("res://.test/" + out)
	DirAccess.make_dir_recursive_absolute(folder)
	img.save_png(folder + "/" + name + ".png")
	print("EDGE picture %s/%s.png %dx%d" % [out, name, img.get_width(), img.get_height()])


func _pictures(out: String) -> void:
	var city: Node = main.city
	var p: Node3D = main.local_player()
	var eye := Vector3(-9936.0, 108.0, 10098.0)
	p.global_position = Vector3(eye.x, 5.0, eye.z)
	var cam := Camera3D.new()
	add_child(cam)
	var own: Array = p.find_children("*", "Camera3D", true, false)
	if own.size() > 0:
		cam.far = (own[0] as Camera3D).far
		cam.fov = (own[0] as Camera3D).fov
	cam.current = true
	cam.global_position = eye
	for i in 240:
		p.global_position = Vector3(eye.x, p.global_position.y, eye.z)
		await get_tree().process_frame
	for v in [["west", Vector3(-1, -0.12, 0)], ["south", Vector3(0, -0.12, 1)], ["north", Vector3(0, -0.12, -1)], ["east", Vector3(1, -0.12, 0)]]:
		cam.global_position = eye
		cam.look_at(eye + (v[1] as Vector3) * 1000.0, Vector3.UP)
		for i in 30:
			await get_tree().process_frame
		await _save("view_" + v[0], out)
	for t in [["top_sw", Vector3(-10500.0, 6000.0, 10500.0)]]:
		cam.global_position = t[1]
		cam.look_at(Vector3(t[1].x, 0.0, t[1].z), Vector3(0, 0, -1))
		cam.far = 40000.0
		for i in 60:
			await get_tree().process_frame
		await _save(t[0], out)
	cam.global_position = eye
	var mv: Node = main.map_view
	# The corner map (turned to face north) at the extent's west edge, the south lake and the north-east corner.
	for spot in [["mini_sw", Vector3(-9936.0, 5.0, 10098.0)], ["mini_west", Vector3(mv.from.x + 30.0, 5.0, mv.from.y + mv.extent.y * 0.5)], ["mini_north", Vector3(mv.from.x + mv.extent.x * 0.5, 5.0, mv.from.y + 30.0)], ["mini_east", Vector3(mv.from.x + mv.extent.x - 30.0, 5.0, mv.from.y + mv.extent.y * 0.5)]]:
		p.global_position = spot[1]
		cam.current = false
		for i in 40:
			await get_tree().process_frame
		await _save(spot[0], out)
	mv.open()
	mv._zoom = 1.0
	mv._middle = mv.from + mv.extent * 0.5
	mv._keep_in()
	mv.sheet.queue_redraw()
	for i in 6:
		await get_tree().process_frame
	await _save("full_map", out)
	mv.close()
