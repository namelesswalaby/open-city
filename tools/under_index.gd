extends Node
## Check (perf/overnight): core/lines.gd's under_at() through its grid gives the answer the whole list gave,
## at points round every under stretch and every station hall (on them, beside them, above and below).
##     -- --host --underindex --map=base:region
## Prints UNDERINDEX: PASS (N points, M inside) or FAIL with the first point that differs.
## --underindex-break: the grid drops every hall's squares, so the halls are missed: must FAIL.

var main: Node


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.city == null or main.city.ways == null or main.city.ways.lines == null:
		await get_tree().process_frame
	var lines = main.city.ways.lines
	lines._make(main.city.cell_size)
	lines.under_at(Vector3.ZERO)          # (the grid made)
	if OS.get_cmdline_user_args().has("--underindex-break"):
		lines._idx_halls.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242
	var points: Array = []
	for u: Array in lines._under:
		var a: Vector3 = u[1]
		var b: Vector3 = u[2]
		for n in 12:
			var p := a.lerp(b, rng.randf_range(-0.1, 1.1))
			p += Vector3(rng.randf_range(-1.5, 1.5) * float(u[3]), rng.randf_range(-2.0, float(u[4]) + 2.0), rng.randf_range(-1.5, 1.5) * float(u[3]))
			points.append(p)
	for h: Dictionary in lines.halls:
		var xf: Transform3D = h["xf"]
		var size: Vector3 = h["size"]
		for n in 200:
			points.append(xf * Vector3(rng.randf_range(-0.7, 0.7) * size.x, rng.randf_range(-2.0, size.y + 6.0), rng.randf_range(-0.7, 0.7) * size.z))
	var all_halls := PackedInt32Array(range(lines.halls.size()))
	var inside := 0
	for p: Vector3 in points:
		var want := _whole(lines, p, all_halls)
		var got: Dictionary = lines.under_at(p)
		if not want.is_empty():
			inside += 1
		if str(want) != str(got):
			print("UNDERINDEX: FAIL at %s: the whole list says %s, the grid %s" % [p, want, got])
			main.quit_quietly()
			return
	print("UNDERINDEX: PASS (%d points, %d inside, %d stretches, %d halls)" % [points.size(), inside, lines._under.size(), lines.halls.size()])
	main.quit_quietly()


## under_at() as it was: every hall, then every stretch, in order.
func _whole(lines, p: Vector3, all_halls: PackedInt32Array) -> Dictionary:
	if not lines.halls.is_empty():
		var hh: Dictionary = lines._hall_in(p, all_halls)
		if not hh.is_empty():
			return hh
	var q := Vector2(p.x, p.z)
	for u: Array in lines._under:
		if not (u[6] as Rect2).has_point(q):
			continue
		var a := Vector2(u[1].x, u[1].z)
		var b := Vector2(u[2].x, u[2].z)
		var ab := b - a
		var t := (q - a).dot(ab) / maxf(ab.length_squared(), 0.0001)
		if t < 0.0 or t > 1.0 or q.distance_to(a + ab * t) > u[3]:
			continue
		var floor_y := lerpf(u[1].y, u[2].y, t)
		if p.y >= floor_y - 0.05 and p.y <= floor_y + u[4]:
			return {"line": u[0], "floor": floor_y, "roof": floor_y + u[4]}
	return {}
