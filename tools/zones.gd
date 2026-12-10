extends Node
## Check (item 369; docs/lessons/what_we_missed.md row 12): an underground station draws only itself and
## what its openings look onto. South Ditch's scene (mods/base/blocks/station_under.tscn) names its rooms
## and portals in its Rooms node (core/blocks/rooms.gd), which makes an occluder round the station cut
## open at each portal to the street or a tunnel. Run: -- --host --zones --map=base:region --port=24601
## (headless for the verdicts; in a window it also prints the renderer's draw calls and the frame time at
## each view with occlusion culling off and on, the before and after).
## Verdicts:
##   setting   rendering/occlusion_culling/use_occlusion_culling is on in project.godot, and the viewport has it
##   stood     the station is stood with its Rooms node and an occluder of some faces
##   open      from 1 m inside every portal of the shell to 3 m out through it, no face of the occluder is met
##             (the street shows down each stair's well and the lift, the tunnel through each end)
##   shut      straight up from points on the platforms, in the ticket halls and in the passage, and out
##             sideways through the walls, a face is met (the city over the slab and past the walls is hidden)
##   mouths    every Mouth marker's hole lies inside a portal on the shell's top (a hole with no portal would
##             show the street as a black slab)
##   rooms     room_at names the platforms, a ticket hall and the street at points in each
##   Made fault: --zones-break=shut (the right stair's portal is not cut: open FAILS).
## Prints ZONES <view>: in view <n> instances, <d> draws (the frustum's count, before any occlusion), and in
## a window: the renderer's <a> draw calls with occlusion off, <b> with it on, frame <x> ms / <y> ms.
## Ends ZONES: PASS, or ZONES: FAIL with why.

const NAME := "south_ditch"
const Rooms := preload("res://core/blocks/rooms.gd")

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--zones-break=shut"):
		Rooms.shut_fault = "mouth_right"
		print("ZONES made fault: the right stair's portal is not cut")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var city: Node = main.city
	var lines = city.ways.lines if city.ways != null and city.ways.lines != null else null
	if lines == null:
		_end("no lines on this map: run with --map=base:region")
		return
	lines._make(city.cell_size)
	var s: Dictionary = {}
	for st: Dictionary in lines.stations:
		if st["name"] == NAME:
			s = st
	if s.is_empty():
		_end("no station %s on the map's lines" % NAME)
		return
	var xf: Transform3D = s["xf"]

	# setting
	var on := bool(ProjectSettings.get_setting("rendering/occlusion_culling/use_occlusion_culling", false))
	var vp_on := get_viewport().use_occlusion_culling
	_verdict("setting", on and vp_on, "the project's %s, the viewport's %s" % [on, vp_on])

	# the camera, and the squares round the station built
	var cam := Camera3D.new()
	var player_cam: Camera3D = main.local_player().cam
	cam.far = player_cam.far if player_cam else 2500.0
	main.add_child(cam)
	cam.make_current()
	city.extra_anchors.clear()
	city.extra_anchors.append(xf.origin)
	cam.global_transform = Transform3D(xf.basis, xf * Vector3(6.0, 2.7, -10.0))
	await _settle(city)
	var node := _find(get_tree().root, "Station_" + NAME)
	var rooms: Node = null
	if node != null:
		rooms = node.get_node_or_null("Rooms")
	var occ: ArrayOccluder3D = null
	if rooms != null:
		rooms.build()                  # (again, so that a made fault set before the square was built is in)
		occ = rooms.occluder as ArrayOccluder3D
	var faces := occ.get_indices().size() / 3 if occ != null else 0
	_verdict("stood", node != null and rooms != null and faces >= 12,
		"the station %s, its Rooms %s, %d faces in the occluder" % ["there" if node else "NOT THERE", "there" if rooms else "NOT THERE", faces])
	if rooms == null or faces == 0:
		_end("")
		return
	var verts: PackedVector3Array = occ.get_vertices()
	var idx: PackedInt32Array = occ.get_indices()
	var lo: Vector3 = rooms.shell_at - rooms.shell_size * 0.5
	var hi: Vector3 = rooms.shell_at + rooms.shell_size * 0.5

	# open
	var shut_portals: Array = []
	var n_open := 0
	for p: Dictionary in rooms.portals:
		var face := str(p.get("face", ""))
		if not Rooms.FACES.has(face):
			continue
		var f: Array = Rooms.FACES[face]
		var r: Array = p["rect"]
		var mid := Vector3.ZERO
		mid[int(f[0])] = hi[int(f[0])] if int(f[1]) > 0 else lo[int(f[0])]
		mid[int(f[2])] = (float(r[0]) + float(r[2])) * 0.5
		mid[int(f[3])] = (float(r[1]) + float(r[3])) * 0.5
		var out := Vector3.ZERO
		out[int(f[0])] = float(f[1])
		n_open += 1
		if _hits(verts, idx, mid - out * 1.0, mid + out * 3.0):
			shut_portals.append(str(p["name"]))
	_verdict("open", n_open >= 3 and shut_portals.is_empty(), "%d portals to the street and the tunnels, shut: %s" % [n_open, ", ".join(shut_portals) if shut_portals else "none"])

	# shut
	var leaks: Array = []
	var inside := {"platform": Vector3(6.0, 2.7, -10.0), "platform left": Vector3(-6.0, 2.7, 10.0), "platform's end": Vector3(5.0, 2.7, 37.0),
			"ticket hall": Vector3(14.5, 2.7, 0.0)}
	if not (node.get_meta("passage", {}) as Dictionary).is_empty():          # (item 403 took South Ditch's out)
		inside["passage"] = Vector3(0.0, -1.8, 0.0)
	for nm: String in inside:
		var a: Vector3 = inside[nm]
		for d: Vector3 in [Vector3.UP * 30.0, Vector3(40.0, 4.0, 0.0), Vector3(-40.0, 4.0, 0.0), Vector3(30.0, 20.0, -30.0)]:
			# (not towards +z: from the passage that line leaves by the right stair's hole, over the hall's floor,
			# which the shell does not stand for; the rooms inside it are not walled from one another)
			if not _hits(verts, idx, a, a + d):
				leaks.append("%s towards %s" % [nm, d])
	_verdict("shut", leaks.is_empty(), "%d sight lines from %d places out through the slab and walls, open: %s" % [inside.size() * 4, inside.size(), ", ".join(leaks) if leaks else "none"])

	# mouths
	var bare: Array = []
	for mk: Node in node.find_children("*", "Node3D", true, false):
		if not mk.has_method("marker"):
			continue
		var md: Dictionary = mk.marker(Transform3D())
		if str(md.get("kind", "")) != "mouth":
			continue
		var at: Transform3D = node.global_transform.affine_inverse() * (mk as Node3D).global_transform
		var sz: Vector2 = md["size"]
		var covered := true
		for c: Vector3 in [Vector3(-sz.x, 0, -sz.y), Vector3(sz.x, 0, -sz.y), Vector3(sz.x, 0, sz.y), Vector3(-sz.x, 0, sz.y)]:
			var q: Vector3 = at * (c * 0.5)
			var inp := false
			for p: Dictionary in rooms.portals:
				if str(p.get("face", "")) == "top":
					var r: Array = p["rect"]
					if q.x >= float(r[0]) - 0.05 and q.x <= float(r[2]) + 0.05 and q.z >= float(r[1]) - 0.05 and q.z <= float(r[3]) + 0.05:
						inp = true
			covered = covered and inp
		if not covered:
			bare.append(String(mk.name))
	_verdict("mouths", bare.is_empty(), "holes with no portal over them: %s" % (", ".join(bare) if bare else "none"))

	# rooms
	var got: Array = [rooms.room_at(Vector3(6.0, 2.7, -10.0)), rooms.room_at(Vector3(14.5, 2.7, 0.0)), rooms.room_at(Vector3(0.0, 12.0, 0.0))]
	_verdict("rooms", got == ["platforms", "ticket_right", "street"], "the platform, a ticket hall and over the street read %s" % [got])

	# the views: the frustum's count, and in a window the renderer's with occlusion off and on
	var windowed := DisplayServer.get_name() != "headless"
	var views := [["platform", Vector3(6.0, 2.7, -10.0), Vector3(6.0, 2.7, 30.0)],
			["ticket hall", Vector3(12.0, 2.7, 9.0), Vector3(16.0, 2.2, -6.0)],      # (clear of the lift's shaft in its far corner)
			["up the stair", Vector3(8.7, 4.7, 16.0), Vector3(8.7, 9.5, 30.0)],     # (on the stair, its step 3 m up at z 16)
			["the street over it", Vector3(8.7, 9.2, 40.0), Vector3(0.0, 8.0, 0.0)]]
	for v: Array in views:
		cam.global_position = xf * (v[1] as Vector3)
		cam.look_at(xf * (v[2] as Vector3))
		await _settle(city)
		var c := _frustum(cam)
		var line := "ZONES %s: in view %d instances, %d draws (the frustum's count, before any occlusion); squares waiting %d" % [v[0], c[0], c[1], city._to_build.size()]
		if windowed:
			var res := [[0.0, 0.0], [0.0, 0.0]]
			for use: bool in [false, true, false, true]:          # (twice each, in turn: one spell alone is noise)
				get_viewport().use_occlusion_culling = use
				for i in 20:
					await get_tree().process_frame
				var calls := 0.0
				var t0 := Time.get_ticks_usec()
				for i in 90:
					await get_tree().process_frame
					calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
				var k := 1 if use else 0
				res[k][0] += calls / 180.0
				res[k][1] += float(Time.get_ticks_usec() - t0) / 180000.0
			get_viewport().use_occlusion_culling = on
			line += "; the renderer's draw calls %.0f with occlusion off, %.0f on; frame %.1f ms / %.1f ms (%.0f / %.0f fps)" % [
				res[0][0], res[1][0], res[0][1], res[1][1], 1000.0 / res[0][1], 1000.0 / res[1][1]]
			if OS.get_cmdline_user_args().has("--zones-shots"):
				var img := get_viewport().get_texture().get_image()
				img.save_png(ProjectSettings.globalize_path("res://.test/zones_%s.png" % str(v[0]).replace(" ", "_")))
		print(line)
	city.extra_anchors.clear()
	_end("")


func _settle(city: Node) -> void:
	var began := Time.get_ticks_msec()
	var empty_since := -1
	while Time.get_ticks_msec() - began < 120000:
		await get_tree().process_frame
		var now := Time.get_ticks_msec()
		if now - began < 1000 or not city._to_build.is_empty():
			empty_since = -1
		elif empty_since < 0:
			empty_since = now
		elif now - empty_since > 1000:
			break
	for i in 10:
		await get_tree().process_frame


func _hits(verts: PackedVector3Array, idx: PackedInt32Array, a: Vector3, b: Vector3) -> bool:
	for i in range(0, idx.size(), 3):
		if Geometry3D.segment_intersects_triangle(a, b, verts[idx[i]], verts[idx[i + 1]], verts[idx[i + 2]]) != null:
			return true
	return false


## [instances, draws] whose box the camera's frustum holds (tools/draws.gd's count, shorter).
func _frustum(cam: Camera3D) -> Array:
	var planes: Array = cam.get_frustum()
	var n := 0
	var d := 0
	var stack: Array = [main.world, main.city]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		if nd is Node3D and not (nd as Node3D).visible:
			continue
		for ch in nd.get_children():
			stack.append(ch)
		if not (nd is GeometryInstance3D):
			continue
		var g := nd as GeometryInstance3D
		var surfaces := 0
		if g is MeshInstance3D and (g as MeshInstance3D).mesh:
			surfaces = (g as MeshInstance3D).mesh.get_surface_count()
		elif g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh and (g as MultiMeshInstance3D).multimesh.mesh:
			surfaces = (g as MultiMeshInstance3D).multimesh.mesh.get_surface_count()
		if surfaces == 0:
			continue
		var box: AABB = g.global_transform * g.get_aabb()
		var inside := true
		for pl: Plane in planes:
			var far := box.position + Vector3(box.size.x if pl.normal.x < 0 else 0.0, box.size.y if pl.normal.y < 0 else 0.0, box.size.z if pl.normal.z < 0 else 0.0)
			if pl.distance_to(far) > 0.0:
				inside = false
				break
		if not inside:
			continue
		if g.visibility_range_end > 0.0 and cam.global_position.distance_to(box.get_center()) > g.visibility_range_end:
			continue
		n += 1
		d += surfaces
	return [n, d]


func _find(root: Node, nm: String) -> Node3D:
	var found := root.find_children(nm, "Node3D", true, false)
	return found[0] as Node3D if not found.is_empty() else null


func _verdict(name: String, ok: bool, text: String) -> void:
	print("ZONES %s: %s (%s)" % [name, "PASS" if ok else "FAIL", text])
	if not ok:
		failed.append(name)


func _end(why: String) -> void:
	if why != "":
		failed.append(why)
	print("ZONES: %s" % ("PASS" if failed.is_empty() else "FAIL: " + ", ".join(failed)))
	get_tree().quit()
