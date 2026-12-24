extends Node
## Check (card H02): the boxes that hide what stands behind a tall building (core/occluders.gd) hide
## nothing that can be seen. Run, for the host:
##     -- --host --occluders --map=base:region
## and for a guest, who builds squares of their own:
##     -- --host --host-until-alone --map=base:region     and     -- --join=127.0.0.1 --occluders --map=base:region
## Everything is judged against the walls as drawn (the triangles of the square's "Buildings" mesh), not
## against the numbers the boxes were made from. Verdicts:
##   setting  the project and the view cull by occluders
##   made     every square listed in mods/base/occluders/ is stood, with a box for each of its tall plain buildings
##   inside   from every corner and face of every box, straight out, the building's own drawn wall is met
##            from behind (the box is inside it), and not nearer than half the inset
##   plain    from fixed points on the streets round it, at the Circle and in the air, no line to a corner
##            or the middle of anything drawn within REACH, nor one that only just passes a building's edge,
##            meets a box without the drawn walls stopping it too
##   switch   set_on(false) puts every box away, set_on(true) brings them back
##   walls    the walls hidden: no box is left; shown: they are back
##   goes     the square taken down: no box is left in the world, nor once it is kept in memory
##   back     put back from memory, and built again after it was freed: the same boxes, once, in the same places
##   fade     a square that fades in: no box until it is whole, then all of them
## Made faults: --occluders-break=big (a box 2 m larger than its building: inside and plain FAIL),
## stale (the boxes stay when the square goes: walls and goes FAIL), fade (they do not wait: fade FAILS).
## Ends OCCLUDERS: PASS, or OCCLUDERS: FAIL with which.
##
## In a window, --occluders-measure also prints, at each view (E: the four views below), the renderer's draw calls and
## frame time with: no culling; culling, without these boxes (the game before them); culling with them.
## --occluders-shots saves each view's pictures to .test/occluders/. A line PICTURE counts the dots of the picture that change
## with the boxes, with any culling, and by themselves: eight pictures in turns, the game's clock stopped.

const SquareFade := preload("res://core/square_fade.gd")
const REACH := 400.0
const EYE := 1.7
const GAP := 0.25                # metres off a building's edge a grazing line passes
const FRAMES := 90
const ROUNDS := 4

var main: Node
var city: Node
var occ: Node                    # core/occluders.gd's node
var failed: Array = []
var _tri: Dictionary = {}        # square -> [its walls' TriangleMesh, their corners, indices and normals, where they stand]


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	if multiplayer.is_server():
		for id: String in ["base:police", "base:pedestrians", "base:traffic"]:
			Rules.set_value(id, 0)
	print("OCCLUDERS as %s" % ("the host" if multiplayer.is_server() else "a guest"))
	occ = city.get_node_or_null("Occluders")
	var on := bool(ProjectSettings.get_setting("rendering/occlusion_culling/use_occlusion_culling", false))
	_verdict("setting", on and get_viewport().use_occlusion_culling, "the project's %s, the view's %s" % [on, get_viewport().use_occlusion_culling])
	if occ == null or occ.squares.is_empty():
		_end("no occluders on this map: run with --map=base:region")
		return
	for k: Vector2i in occ.squares:
		city.extra_anchors.append(city.origin(k))
	await _settle()

	_made()
	var boxes := _boxes()
	_inside(boxes)
	_plain(boxes)
	if DisplayServer.get_name() != "headless" and "--occluders-measure" in OS.get_cmdline_user_args():
		await _measure()
	await _follow(boxes)
	city.extra_anchors.clear()
	_end("")


## Every box that is hiding things just now: [[its building, its box in the world], ...].
func _boxes() -> Array:
	var out: Array = []
	for o: OccluderInstance3D in get_tree().root.find_children("*", "OccluderInstance3D", true, false):
		if o.occluder is BoxOccluder3D and o.is_visible_in_tree():
			var size: Vector3 = (o.occluder as BoxOccluder3D).size
			out.append([str(o.name), o.global_transform * AABB(-size * 0.5, size)])
	out.sort_custom(func(a, b): return a[0] < b[0])
	return out


func _made() -> void:
	var want: Array = []
	var bare: Array = []
	for k: Vector2i in occ.squares:
		var root: Node3D = city.cell_at(k)["root"]
		if root == null or root.get_node_or_null("Buildings") == null:
			bare.append(str(k))
			continue
		for b: Dictionary in city._on_land(k).get("buildings", []):
			var s: Array = b["size"]
			if not b.get("piece", false) and not b.get("enterable", false) and float(s[1]) >= occ.high and minf(s[0], s[2]) >= occ.wide:
				want.append(str(b["id"]))
		_tri[k] = _walls_of(root)
	want.sort()
	var got: Array = _boxes().map(func(e): return e[0])
	for e: Array in _boxes():
		print("OCCLUDERS box %s: %.1f x %.1f m, %.1f high, its middle at (%.1f, %.1f), its top %.1f m up" % [e[0], e[1].size.x, e[1].size.z, e[1].size.y, e[1].get_center().x, e[1].get_center().z, e[1].end.y])
	_verdict("made", bare.is_empty() and not want.is_empty() and got == want, "%d boxes on %d squares, %d wanted%s" % [got.size(), occ.squares.size(), want.size(), "" if bare.is_empty() else "; not stood: " + ", ".join(bare)])


func _walls_of(root: Node3D) -> Array:
	var mi := root.get_node("Buildings") as MeshInstance3D
	var arrays := mi.mesh.surface_get_arrays(0)
	return [mi.mesh.generate_triangle_mesh(), arrays[Mesh.ARRAY_VERTEX], arrays[Mesh.ARRAY_INDEX], arrays[Mesh.ARRAY_NORMAL], mi.global_position]


## How far from `a` (in the world), going `way`, a drawn face that looks the way we go is met, so that we were behind it: INF
## if none within `most`. Every triangle is asked: a roof's plant stands with its underside on the roof itself, and the
## first of two faces in one plane is not always the roof's.
func _wall_from_inside(a: Vector3, way: Vector3, most: float) -> float:
	var best := INF
	for k: Vector2i in _tri:
		var t: Array = _tri[k]
		var from: Vector3 = a - t[4]
		var verts: PackedVector3Array = t[1]
		var idx: PackedInt32Array = t[2]
		var normals: PackedVector3Array = t[3]
		for i in range(0, idx.size(), 3):
			if normals[idx[i]].dot(way) > 0.5:
				var hit = Geometry3D.segment_intersects_triangle(from, from + way * most, verts[idx[i]], verts[idx[i + 1]], verts[idx[i + 2]])
				if hit != null:
					best = minf(best, (hit - from).dot(way))
	return best


func _inside(boxes: Array) -> void:
	var out: Array = []
	var least := INF
	var n := 0
	for e: Array in boxes:
		var b: AABB = e[1]
		for axis in 3:
			for side: float in [-1.0, 1.0]:
				var way := Vector3.ZERO
				way[axis] = side
				for i: float in [0.0, 0.5, 1.0]:
					for j: float in [0.0, 0.5, 1.0]:
						var share := Vector3.ZERO
						share[axis] = 0.0 if side < 0.0 else 1.0
						share[(axis + 1) % 3] = i
						share[(axis + 2) % 3] = j
						var p: Vector3 = b.position + b.size * share
						p = p.move_toward(b.get_center(), 0.02) + Vector3(0.011, 0.007, 0.037)       # (off the box's own edge, and off a square roof's diagonal, the seam of its two triangles)
						var d := _wall_from_inside(p, way, 4.0)
						n += 1
						if way.y >= 0.0:
							least = minf(least, d)
						if d == INF or (way.y >= 0.0 and d < occ.inset * 0.5):
							out.append("%s %s" % [e[0], way])
	_verdict("inside", n > 0 and out.is_empty(), "%d places on %d boxes, %d not inside their walls%s; the nearest wall %.2f m off" % [n, boxes.size(), out.size(), "" if out.is_empty() else " (the first: %s)" % out[0], least])


## The eyes: the middles and corners of the streets round each square, a block out along each of them, the Circle, and the air.
func _eyes() -> Array:
	var out: Array = []
	for k: Vector2i in occ.squares:
		var o: Vector3 = city.origin(k)
		for at: Vector2 in [Vector2(0, 50), Vector2(50, 0), Vector2(0, -50), Vector2(-50, 0), Vector2(50, 50), Vector2(50, -50), Vector2(-50, 50), Vector2(-50, -50),
				Vector2(0, 0), Vector2(50, 150), Vector2(-50, 150), Vector2(150, 50), Vector2(150, -50), Vector2(-150, 50), Vector2(-150, -50), Vector2(50, -150), Vector2(-50, -150)]:
			out.append(_on_street(o.x + at.x, o.z + at.y, EYE))
	for up: float in [EYE, 35.0, 90.0]:
		out.append(_on_street(-250.0, -430.0, up))
	return out


func _on_street(x: float, z: float, up: float) -> Vector3:
	return Vector3(x, city.surface(x, z) + up, z)


func _plain(boxes: Array) -> void:
	var began := Time.get_ticks_msec()
	var eyes := _eyes()
	var marks := PackedVector3Array()
	var things := 0
	var middle: Vector3 = city.origin(occ.squares.keys()[0])
	for g: GeometryInstance3D in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if not g.is_visible_in_tree():
			continue
		var b: AABB = g.global_transform * g.get_aabb()
		if b.size == Vector3.ZERO or b.get_center().distance_to(middle) > REACH:
			continue
		things += 1
		marks.append(b.get_center())
		for i in 8:
			marks.append(b.get_endpoint(i))
	var lines := 0
	var met := 0
	var wrong: Array = []
	for eye: Vector3 in eyes:
		var to := marks.duplicate()
		for k: Vector2i in occ.squares:          # just past each building's upright edges and its roof's, and 60 m on
			var o: Vector3 = city.origin(k)
			for b: Dictionary in city._on_land(k).get("buildings", []):
				var s: Array = b["size"]
				if float(s[1]) < occ.high:
					continue
				for cx: float in [-1.0, 1.0]:
					for cz: float in [-1.0, 1.0]:
						for up: float in [0.05, 0.3, 0.6, 0.95, 1.0]:
							var p: Vector3 = o + Vector3(b["pos"][0], b["pos"][1], b["pos"][2]) + Vector3(cx * (s[0] * 0.5 + GAP), s[1] * up + (GAP if up == 1.0 else 0.0), cz * (s[2] * 0.5 + GAP))
							to.append(p + (p - eye).normalized() * 60.0)
						to.append(o + Vector3(b["pos"][0] + cx * s[0] * 0.25, b["pos"][1] + s[1] + GAP * 2.0, b["pos"][2] + cz * s[2] * 0.25))
		for p: Vector3 in to:
			lines += 1
			for e: Array in boxes:
				if (e[1] as AABB).intersects_segment(eye, p) == null:
					continue
				met += 1
				if not _stopped(eye, p):
					wrong.append("from (%.0f, %.0f, %.0f) to (%.1f, %.1f, %.1f) through %s" % [eye.x, eye.y, eye.z, p.x, p.y, p.z, e[0]])
				break
	_verdict("plain", met > 500 and wrong.is_empty(), "%d lines from %d places to %d things: %d meet a box, and %d of those the walls do not stop%s (%d ms)" % [
		lines, eyes.size(), things, met, wrong.size(), "" if wrong.is_empty() else " (the first: %s)" % wrong[0], Time.get_ticks_msec() - began])


## Do the drawn walls of a square with boxes stand between two places?
func _stopped(a: Vector3, b: Vector3) -> bool:
	for k: Vector2i in _tri:
		var t: Array = _tri[k]
		if not (t[0] as TriangleMesh).intersect_segment(a - t[4], b - t[4]).is_empty():
			return true
	return false


## The boxes come and go with the walls.
func _follow(boxes: Array) -> void:
	occ.set_on(false)
	var off := _boxes().size()
	occ.set_on(true)
	_verdict("switch", off == 0 and _same(boxes), "%d left when off, %d when on again" % [off, _boxes().size()])

	var k: Vector2i = occ.squares.keys()[0]
	var walls: Node3D = city.cell_at(k)["root"].get_node("Buildings")
	walls.visible = false
	var left := _boxes().size()
	walls.visible = true
	_verdict("walls", left == 0 and _same(boxes), "%d left with the walls hidden, %d with them shown" % [left, _boxes().size()])

	# taken down as the loader does it, and kept from coming back while it is looked at
	city.extra_anchors.clear()
	city._unload(k)
	left = _boxes().size()
	var most := left
	city.set_physics_process(false)
	while not city._to_free.is_empty():
		city._free_one()
		most = maxi(most, _boxes().size())
	var kept: bool = city._kept.has(k)
	_verdict("goes", most == 0 and kept, "%d left as it is taken down, %d at most after; in memory: %s" % [left, most, kept])

	city.set_physics_process(true)
	await _settle()
	var from_memory: bool = _same(boxes)
	var n1 := _boxes().size()
	city._unload(k, false)              # freed this time, so built again
	while city.cell_at(k)["root"] == null:
		await get_tree().process_frame
	await _settle()
	_verdict("back", from_memory and _same(boxes), "%d from memory, %d built again" % [n1, _boxes().size()])

	# a square seen to come in fades (from STREAM.square_fade_beyond off; here any distance will do), and so
	# does one the fog lets go of (core/weather_keeper.gd: hidden, a fade put under it, shown)
	var was: float = city.stream["square_fade_beyond"]
	city.stream["square_fade_beyond"] = 1.0
	city._unload(k)
	var seen: Array = await _through_a_fade(k)
	city.stream["square_fade_beyond"] = was
	var after := _boxes().size()
	var ok: bool = int(seen[0]) > 0 and int(seen[1]) == 0 and _same(boxes)
	var root: Node3D = city.cell_at(k)["root"]
	root.visible = false
	var fade: Node = SquareFade.new()
	fade.name = "SquareFade"
	root.add_child(fade)
	root.visible = true
	var fog: Array = [1, _boxes().size()]
	var more: Array = await _through_a_fade(k)
	fog = [int(more[0]) + 1, maxi(int(more[1]), int(fog[1]))]
	_verdict("fade", ok and int(more[0]) > 0 and int(fog[1]) == 0 and _same(boxes), "coming in: %d boxes at most in %d frames, %d after; out of the fog: %d in %d frames, %d after" % [
		seen[1], seen[0], after, fog[1], fog[0], _boxes().size()])


## Until square k has faded in: [frames it faded, the most boxes there were in one of them].
func _through_a_fade(k: Vector2i) -> Array:
	var frames := 0
	var most := 0
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 120000:
		await get_tree().process_frame
		var root: Node3D = city.cell_at(k)["root"]
		if root != null and root.get_node_or_null("SquareFade") != null:
			frames += 1
			most = maxi(most, _boxes().size())
		elif root != null and frames > 0:
			break
	return [frames, most]


func _same(boxes: Array) -> bool:
	var now := _boxes()
	if now.size() != boxes.size():
		return false
	for i in now.size():
		if now[i][0] != boxes[i][0] or not (now[i][1] as AABB).is_equal_approx(boxes[i][1]):
			return false
	return true


## (In a window.) What the boxes are worth, and what they cost where they hide little.
func _measure() -> void:
	var cam := Camera3D.new()
	var mine: Camera3D = main.local_player().cam
	cam.far = mine.far if mine else 2500.0
	cam.fov = mine.fov if mine else 75.0
	main.add_child(cam)
	cam.make_current()
	var vp := get_viewport()
	var rid := vp.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var vsync := DisplayServer.window_get_vsync_mode()
	var cap := Engine.max_fps
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	print("OCCLUDERS measured on %s, %s, %s" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_driver_name(), vp.get_visible_rect().size])
	city.extra_anchors.append(Vector3(-250.0, 0.0, -430.0))
	var views := [["circle eye, to the towers", _on_street(-250, -430, EYE), Vector3(-300, 0, -600)],
		["circle 35 m, to the towers", _on_street(-250, -450, 35.0), Vector3(-300, 0, -600)],
		["circle eye, away from them", _on_street(-250, -430, EYE), Vector3(-200, 0, -260)],
		["street under them, north", _on_street(-300, -549, EYE), Vector3(-300, 0, -700)]]
	for v: Array in views:
		cam.global_position = v[1]
		var to: Vector3 = v[2]
		to.y = city.surface(to.x, to.z) + (EYE if v[1].y - city.surface(v[1].x, v[1].z) < 10.0 else 10.0)
		cam.look_at(to)
		await _settle()
		# [draw calls, frame ms, the renderer's own ms on the processor, on the card], for: no culling, culling without the boxes, culling with them
		var sums := [[0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]]
		for r in ROUNDS:
			for way: int in ([0, 1, 2] if r % 2 == 0 else [2, 1, 0]):
				vp.use_occlusion_culling = way > 0
				occ.set_on(way == 2)
				for i in 20:
					await get_tree().process_frame
				var t0 := Time.get_ticks_usec()
				for i in FRAMES:
					await get_tree().process_frame
					sums[way][0] += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
					sums[way][2] += RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu()
					sums[way][3] += RenderingServer.viewport_get_measured_render_time_gpu(rid)
				sums[way][1] += (Time.get_ticks_usec() - t0) / 1000.0
		var n := float(FRAMES * ROUNDS)
		var said: Array = []
		for way in 3:
			var s: Array = sums[way]
			said.append("%s %.0f draws, frame %.2f ms, renderer %.2f ms, card %.2f ms" % [["no culling:", "culling, no boxes:", "culling and the boxes:"][way], s[0] / n, s[1] / n, s[2] / n, s[3] / n])
		print("OCCLUDERS MEASURE %s: %s" % [v[0], "; ".join(said)])
		await _picture(str(v[0]), vp)
	vp.use_occlusion_culling = true
	occ.set_on(true)
	Engine.max_fps = cap
	DisplayServer.window_set_vsync_mode(vsync)
	city.extra_anchors.pop_back()
	if mine:
		mine.make_current()
	cam.queue_free()


## The same view with no culling (0), with culling but not these boxes (1) and with them (2), in turns, so that what moved by itself
## meanwhile (a far square swapped, a plane) is not laid to the boxes: only a dot that is the same in every picture without
## them and another in every picture with them is theirs. Nothing may go missing.
func _picture(view: String, vp: Viewport) -> void:
	var speed := Engine.time_scale
	Engine.time_scale = 0.0
	var order := [0, 2, 1, 2, 0, 1, 2, 0]
	var shots: Array = []            # each picture's bytes, RGB
	var wide := 0
	for way: int in order:
		vp.use_occlusion_culling = way > 0
		occ.set_on(way == 2)
		for i in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		wide = img.get_width()
		if "--occluders-shots" in OS.get_cmdline_user_args() and shots.size() < 3:
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/occluders"))
			img.save_png(ProjectSettings.globalize_path("res://.test/occluders/%s_%s.png" % [view.replace(" ", "_").replace(",", ""), ["no_culling", "no_boxes", "boxes"][way]]))
		img.convert(Image.FORMAT_RGB8)
		shots.append(img.get_data())
	Engine.time_scale = speed
	var theirs := _only(shots, order, [2], wide)
	var culled := _only(shots, order, [1, 2], wide)
	var moved := 0
	for i in range(0, (shots[0] as PackedByteArray).size(), 3):
		if _off(shots[0], shots[shots.size() - 1], i):
			moved += 1
	print("OCCLUDERS PICTURE %s: %d dots change with the boxes%s, %d with any culling%s, %d by themselves between the first picture and the last, of %d" % [
		view, theirs[0], theirs[1], culled[0], culled[1], moved, (shots[0] as PackedByteArray).size() / 3])


## [how many dots are one thing in every picture of the ways listed in `with` and another in all the rest, where they are].
func _only(shots: Array, order: Array, with: Array, wide: int) -> Array:
	var ins: Array = []
	var outs: Array = []
	for i in order.size():
		(ins if with.has(order[i]) else outs).append(shots[i])
	var n := 0
	var where := Rect2i()
	for i in range(0, (ins[0] as PackedByteArray).size(), 3):
		if not _off(ins[0], outs[0], i):
			continue
		var steady := true
		for j in range(1, maxi(ins.size(), outs.size())):
			if (j < ins.size() and _off(ins[0], ins[j], i)) or (j < outs.size() and _off(outs[0], outs[j], i)):
				steady = false
				break
		if steady:
			var at := Rect2i((i / 3) % wide, (i / 3) / wide, 1, 1)
			where = at if n == 0 else where.merge(at)
			n += 1
	return [n, "" if n == 0 else " (within %s)" % where]


func _off(p: PackedByteArray, q: PackedByteArray, i: int) -> bool:
	return absi(p[i] - q[i]) > 8 or absi(p[i + 1] - q[i + 1]) > 8 or absi(p[i + 2] - q[i + 2]) > 8


## Until nothing waits to be built for a second, and nothing is fading in.
func _settle() -> void:
	var began := Time.get_ticks_msec()
	var since := -1
	while Time.get_ticks_msec() - began < 180000:
		await get_tree().process_frame
		var now := Time.get_ticks_msec()
		var busy: bool = now - began < 1000 or not city._to_build.is_empty()
		for k: Vector2i in occ.squares:
			var root: Node3D = city.cell_at(k)["root"]
			busy = busy or root == null or root.get_node_or_null("SquareFade") != null
		if busy:
			since = -1
		elif since < 0:
			since = now
		elif now - since > 1000:
			break


func _verdict(what: String, ok: bool, text: String) -> void:
	print("OCCLUDERS %s: %s (%s)" % [what, "PASS" if ok else "FAIL", text])
	if not ok:
		failed.append(what)


func _end(why: String) -> void:
	if why != "":
		failed.append(why)
	print("OCCLUDERS: %s" % ("PASS" if failed.is_empty() else "FAIL: " + ", ".join(failed)))
	main.quit_quietly(0 if failed.is_empty() else 1)
