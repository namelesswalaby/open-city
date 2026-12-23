extends Node
## Pictures and a check of the big map (M) and the corner map (core/map_view.gd), P62.
##     -- --host --mapshots --map=base:region --port=N      (with a window: it saves what the screen shows)
##     -- ... --mapshots-dir=<folder>      where the pictures go (default .test/mapshots/)
##     -- ... --mapshots-spots=name:x:z:zoom,...   only these views of the big map, as pictures (name.png)
##     -- ... --mapshots-break=overlap     the big map's labels placed as they come, none moved or
##                                         dropped: must FAIL "overlap"
## Pictures: the whole map at three zoom levels (all of it; closer on the middle of the city; close
## on a metro station), and the corner map at rest and at its widest.
## Verdicts:
##   overlap   at each zoom level no two labels the big map draws (districts' names, stations'
##             titles, places' names) cover each other on the screen
##   kept      every district's name is drawn at the whole-map view (a name is never the one dropped)
##   roads     the picture has its roads by kind: the motorway's, the main roads' and the streets'
##             colours each found where the map puts a road of that kind
##   homes     every home of the map file is drawn: the free ones (a pale outline, from zoom x2) and the
##             held ones (core/home.gd)
## Ends with MAPSHOTS: PASS or FAIL.

var main: Node
var failed := 0
var dir := "res://.test/mapshots/"


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--mapshots-dir="):
			dir = a.get_slice("=", 1).trim_suffix("/") + "/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for i in 120:
		await get_tree().physics_frame
	var mv: Node = main.map_view
	var headless := DisplayServer.get_name() == "headless"
	if headless:
		mv.sheet.size = Vector2(1200, 640)      # (no window: the sheet's size of a 1280x720 screen)
	mv.open()
	var views := [["1_whole", 1.0, mv.from + mv.extent * 0.5], ["2_city", 3.0, _city_middle(mv)], ["3_station", 7.0, _station(mv)]]
	var spots := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--mapshots-spots="):     # name:x:z:zoom,name:x:z:zoom ... : just those views, pictures only
			views = []
			spots = true
			for one in a.get_slice("=", 1).split(","):
				var f := one.split(":")
				views.append([f[0], float(f[3]), Vector2(float(f[1]), float(f[2]))])
	for v in views:
		mv._zoom = v[1]
		mv._middle = v[2]
		mv._keep_in()
		mv.sheet.queue_redraw()
		for i in 4:
			await get_tree().process_frame
		if not headless:                       # (no window, no frame drawn: the wait would never end)
			await RenderingServer.frame_post_draw
			_save(get_viewport().get_texture().get_image(), "big_%s.png" % v[0])
		if spots:
			continue
		var boxes: Array = mv.label_boxes() if mv.has_method("label_boxes") else []
		var clashes: Array = []
		for i in boxes.size():
			for j in range(i + 1, boxes.size()):
				if (boxes[i]["rect"] as Rect2).intersects(boxes[j]["rect"]):
					clashes.append("%s / %s" % [boxes[i]["text"], boxes[j]["text"]])
		_say(clashes.is_empty() and not boxes.is_empty(), "overlap: %s at x%.0f, %d labels, %d overlapping%s" % [v[0], v[1], boxes.size(), clashes.size(), (" (" + ", ".join(clashes.slice(0, 6)) + ")") if not clashes.is_empty() else ""])
		if v[0] == "1_whole":
			var names: Array = []
			for l in main.lore.labels():
				names.append(l["name"])
			var shown: Array = []
			for b in boxes:
				shown.append(b["text"])
			var missing := names.filter(func(n): return not shown.has(n))
			_say(missing.is_empty(), "kept: every district named at the whole map (%d of %d%s)" % [names.size() - missing.size(), names.size(), (", missing " + ", ".join(missing)) if not missing.is_empty() else ""])
	mv.close()
	# roads by kind: the picture's colour where each kind of way lies
	var kinds := {}
	if mv.has_method("road_colour"):
		var ways = main.city.get("ways")
		for seg in main.city.road_segments():
			var way = main.city.way_of(seg[0], seg[1])
			if way == null:
				continue
			var kind := str(mv.road_kind(way))
			if kinds.has(kind):
				continue
			var a: Vector2 = main.city.corner_flat(seg[0])
			var b: Vector2 = main.city.corner_flat(seg[1])
			var mid := a.lerp(b, 0.5)
			var want: Color = mv.road_colour(kind)
			var got: Color = mv.colour_at(mid.x, mid.y)
			kinds[kind] = [want, got]
	var seen := 0
	for kind in kinds:
		var near: bool = Vector3(kinds[kind][0].r, kinds[kind][0].g, kinds[kind][0].b).distance_to(Vector3(kinds[kind][1].r, kinds[kind][1].g, kinds[kind][1].b)) < 0.12
		seen += 1 if near else 0
		print("MAPSHOTS road %s: wanted %s, picture %s" % [kind, kinds[kind][0].to_html(false), kinds[kind][1].to_html(false)])
	_say(kinds.size() >= 3 and seen == kinds.size(), "roads: %d kinds of road in their own colours (%d found as drawn)" % [kinds.size(), seen])
	# homes: every place in the map file's "homes" is on the map, held or free (none is held at the start)
	var listed: int = (main.map.get("homes", []) as Array).size()
	_say(listed > 0 and mv.map_free_homes().size() + mv.map_homes().size() == listed, "homes: %d free and %d held drawn, of the map's %d" % [mv.map_free_homes().size(), mv.map_homes().size(), listed])
	# the corner map, at rest and at its widest
	if not headless:
		mv.frozen_view = true
		for shows in [mv.mini_base, float(mv.mini_conf["widest"])]:
			mv.mini_shows = shows
			mv.mini.queue_redraw()
			for i in 4:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var k := Vector2(img.get_size()) / get_viewport().get_visible_rect().size      # (the screen is laid out at its base size and stretched)
			var g: Rect2 = mv.mini.get_global_rect()
			var r := Rect2i(Rect2(g.position * k, g.size * k))
			_save(img.get_region(r.grow(4).intersection(Rect2i(Vector2i.ZERO, img.get_size()))), "mini_%dm.png" % int(shows))
	print("MAPSHOTS: %s%s" % ["PASS" if failed == 0 else "FAIL", "" if failed == 0 else " (%d)" % failed])
	get_tree().quit(1 if failed > 0 else 0)


func _city_middle(mv: Node) -> Vector2:
	for l in main.lore.labels():
		if str(l["name"]).contains("Circle"):
			return Vector2(l["x"], l["z"])
	return mv.from + mv.extent * 0.5


func _station(mv: Node) -> Vector2:
	for line in mv.map_lines():
		for st in line["stations"]:
			if st["name"] == "south_ditch":
				return Vector2(st["x"], st["z"])
	return _city_middle(mv)


func _save(img: Image, file: String) -> void:
	var path := dir + file
	print("MAPSHOTS picture: %s (%s)" % [path, "saved" if img.save_png(path) == OK else "not saved"])


func _say(ok: bool, what: String) -> void:
	print("MAPSHOTS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
