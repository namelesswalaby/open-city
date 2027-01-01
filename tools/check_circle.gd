extends SceneTree
## C7. Build the Circle's strips with the game's own cuts and measure both edges
## of the park-side pavement, including the seam between the last and first chords.

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var city: Node = load("res://core/city.gd").new()
	city.map = root.get_node("Mods").maps["base:region"]
	city._shape()
	var ways: RefCounted = city.ways
	ways.junction_records()
	if "--break=gaps" in OS.get_cmdline_user_args():
		# Restore the old full-width mouth and its round end caps.
		ways._mouth_sides.clear()
	ways.keep_drawn = true
	var circle: Dictionary = ways.list.filter(func(w): return w.name == "circle")[0]
	var square := Node3D.new()
	var solids := []
	var cells := {}
	for key: Vector2i in circle["keys"]:
		var at: Vector2 = ways.flat(key)
		cells[Vector2i((at / city.cell_size).round())] = true
	for k: Vector2i in cells:
		square.position = Vector3(k.x, 0, k.y) * city.cell_size
		var job: Dictionary = ways.build_begin(k, square)
		if job.is_empty():
			continue
		for piece: Dictionary in job.pieces:
			if piece.way == circle.index:
				ways._build_piece(job, piece)
		while not job.kerb_todo.is_empty():
			ways._kerb_solid_part(job)
		for shape: ConvexPolygonShape3D in job.kerb_shapes:
			solids.append([flat(shape.points[1] + square.position), flat(shape.points[6] + square.position)])

	var look: Dictionary = ways.look_of(circle.kind)
	var paved: float = ways.paved_of(circle)
	var outer: float = paved + look.kerb.width + look.kerb.pavement
	var edge_paint: Dictionary = look.paint.filter(func(p): return p.at == "outer")[0]
	var line_offset: float = ways.paint_lines(circle, edge_paint)[0]
	var centre := Vector2(-250, -450)
	var missing := []
	var line_gaps := []
	var ends := {}
	var lines := {}
	for part: Dictionary in ways.drawn:
		if part.name != circle.name:
			continue
		var a := Vector2(part.points[0].x, part.points[0].z)
		if part.what == "line" and absf(a.distance_to(centre) - (62.0 - line_offset)) < 0.1:
			if not lines.has(part.own):
				lines[part.own] = []
			lines[part.own].append(part)
		if part.what != "kerb":
			continue
		if a.distance_to(centre) > 62.0:
			continue
		if not ends.has(part.own):
			ends[part.own] = []
		ends[part.own].append(part)
	for id: int in circle.segs:
		var pieces: Array = ends.get(id, [])
		var start: Vector2 = ways.flat(ways.seg_keys[id][0])
		var finish: Vector2 = ways.flat(ways.seg_keys[id][1])
		var direction := (finish - start).normalized()
		pieces.sort_custom(func(a, b): return direction.dot(flat(a.points[0])) < direction.dot(flat(b.points[0])))
		var first := edge(ways, id, 0.0, centre, paved, outer)
		var last := edge(ways, id, 1.0, centre, paved, outer)
		var stripe: Array = lines.get(id, [])
		stripe.sort_custom(func(a, b): return direction.dot(flat(a.points[0])) < direction.dot(flat(b.points[0])))
		var point: Vector2 = edge(ways, id, 0.0, centre, line_offset, outer)[0]
		for part: Dictionary in stripe:
			if point.distance_to(flat(part.points[0])) > 0.002:
				break
			point = flat(part.points[2])
		if point.distance_to(edge(ways, id, 1.0, centre, line_offset, outer)[0]) > 0.002:
			line_gaps.append(id)
		for part: Dictionary in pieces:
			var next := [flat(part.points[2]), flat(part.points[3])]
			var lip: Vector2 = first[0].lerp(first[1], look.kerb.width / (outer - paved))
			var next_lip: Vector2 = next[0].lerp(next[1], look.kerb.width / (outer - paved))
			if flat_distance([flat(part.points[0]), flat(part.points[1])], first) > 0.002 or minf(part.h[0], part.h[1]) < look.kerb.height - 0.001 or not solids.any(func(s): return flat_distance(s, [lip, next_lip]) < 0.002):
				missing.append(id)
				break
			first = next
		if flat_distance(first, last) > 0.002 and not missing.has(id):
			missing.append(id)
	print("CIRCLE: %s park walk and kerb, %d/%d chords whole, gaps %s" % [
		"ok" if missing.is_empty() else "FAIL", circle.segs.size() - missing.size(), circle.segs.size(), missing])
	print("CIRCLE: %s inner edge line, %d/%d chords whole" % [
		"ok" if line_gaps.is_empty() else "FAIL", circle.segs.size() - line_gaps.size(), circle.segs.size()])
	square.free()
	city.free()
	quit(0 if missing.is_empty() and line_gaps.is_empty() else 1)


func flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func edge(ways: RefCounted, id: int, t: float, centre: Vector2, paved: float, outer: float) -> Array:
	var at: Vector2 = ways.flat(ways.seg_keys[id][int(t)])
	var across := flat(ways._across(id, t))
	if (centre - at).dot(across) < 0:
		across = -across
	return [at + across * paved, at + across * outer]


func flat_distance(a: Array, b: Array) -> float:
	return maxf(a[0].distance_to(b[0]), a[1].distance_to(b[1]))
