extends SceneTree
## Check: Megacorp's great hall's fittings (the PC's item 351, Windows 194), the models on their own, no game
## and no port:
##     godot --headless --path . -s tools/megacorp_kit.gd [-- --break=faces]
##   K1 each model (mods/base/models/megacorp_kiosk_clock.glb, megacorp_departures_board.glb,
##      megacorp_hall_lamp.glb, megacorp_hall_bench.glb, from art/megacorp_concourse_kit.py) loads, has its lit
##      roles (the materials core/blocks/glow.gd lights by name) and something solid
##   K2 the kiosk's clock has a face looking each of the four ways (+x, -x, +z, -z), each 0.4 m across or more,
##      at 4.5 m up or higher, over a counter you can walk round (its solid 3.6 m across or more)
##   K3 the departures board is 10 m wide or more and 4 m high or more, its face to +z
##   K4 every model stands on y 0 (its lowest point within 2 cm of the floor)
## `--break=faces` asks K2 for a fifth face, looking up (none is built: K2 must FAIL).
## Ends MEGAKIT: PASS or MEGAKIT: FAIL (n).

const MODELS := {
	"megacorp_kiosk_clock": ["clock_face"],
	"megacorp_departures_board": ["flap_text", "flap_head"],
	"megacorp_hall_lamp": ["lamp"],
	"megacorp_hall_bench": [],
}

var _failed := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for model_name: String in MODELS:
		var packed = load("res://mods/base/models/%s.glb" % model_name)
		if not packed is PackedScene:
			_say("K1 %s" % model_name, false, "the model does not load")
			continue
		var node: Node3D = packed.instantiate()
		var roles := {}       # role -> PackedVector3Array of its vertices, in the model's space
		var all := PackedVector3Array()
		for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			var xf := _to_root(mi, node)
			for s in mi.mesh.get_surface_count():
				var mat := mi.mesh.surface_get_material(s)
				var role := str(mat.resource_name) if mat else ""
				var verts: PackedVector3Array = mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
				var out := PackedVector3Array()
				for v in verts:
					out.append(xf * v)
				all.append_array(out)
				if not roles.has(role):
					roles[role] = PackedVector3Array()
				roles[role].append_array(out)
		var solid := node.find_children("*", "CollisionShape3D", true, false).size()
		var missing: Array = []
		for role: String in MODELS[model_name]:
			if not roles.has(role):
				missing.append(role)
		_say("K1 %s" % model_name, missing.is_empty() and solid > 0,
			"%d solid shapes, lit roles %s%s" % [solid, MODELS[model_name], "" if missing.is_empty() else ", missing %s" % [missing]])
		var box := _box(all)
		_say("K4 %s" % model_name, absf(box.position.y) <= 0.02, "lowest point %.3f m, box %s" % [box.position.y, box.size])
		if model_name == "megacorp_kiosk_clock":
			_clock(roles.get("clock_face", PackedVector3Array()), node, args.has("--break=faces"))
		elif model_name == "megacorp_departures_board":
			var face := _box(roles.get("flap_text", PackedVector3Array()))
			_say("K3 board", box.size.x >= 10.0 and box.size.y >= 4.0 and face.position.z > 0.15,
				"%.1f m wide, %.1f m high, its lit flaps at z %.2f (the back at %.2f)" % [box.size.x, box.size.y, face.position.z, box.position.z])
		node.free()
	print("MEGAKIT: PASS" if _failed == 0 else "MEGAKIT: FAIL (%d)" % _failed)
	quit(0 if _failed == 0 else 1)


func _clock(face: PackedVector3Array, node: Node3D, want_up: bool) -> void:
	var ways := {"+x": Vector3(1, 0, 0), "-x": Vector3(-1, 0, 0), "+z": Vector3(0, 0, 1), "-z": Vector3(0, 0, -1)}
	if want_up:
		ways["up"] = Vector3(0, 1, 0)
	var said: Array = []
	var ok := true
	for way: String in ways:
		var dir: Vector3 = ways[way]
		# the face on that side: the face's vertices furthest out that way, their spread across it
		var far := -INF
		for v in face:
			far = maxf(far, v.dot(dir))
		var pts := PackedVector3Array()
		for v in face:
			if v.dot(dir) > far - 0.05 and far > 0.3:
				pts.append(v)
		var b := _box(pts)
		var across := maxf(b.size.x, b.size.z) if dir.y == 0.0 else 0.0
		var good := pts.size() > 0 and across >= 0.4 and b.get_center().y >= 4.5 and b.size.y >= 0.4
		ok = ok and good
		said.append("%s %.2f m at %.1f m%s" % [way, across, b.get_center().y if pts.size() else 0.0, "" if good else " (wanting)"])
	var solid_pts := PackedVector3Array()
	for cs: CollisionShape3D in node.find_children("*", "CollisionShape3D", true, false):
		var xf := _to_root(cs, node)
		var pts := PackedVector3Array()
		if cs.shape is ConcavePolygonShape3D:
			for v in (cs.shape as ConcavePolygonShape3D).get_faces():
				pts.append(xf * v)
		elif cs.shape is ConvexPolygonShape3D:
			for v in (cs.shape as ConvexPolygonShape3D).points:
				pts.append(xf * v)
		elif cs.shape is BoxShape3D:
			var h: Vector3 = (cs.shape as BoxShape3D).size / 2
			pts.append(xf * -h)
			pts.append(xf * h)
		solid_pts.append_array(pts)
	var counter := _box(solid_pts).size.x
	_say("K2 clock", ok and counter >= 3.6, "faces %s; the counter's solid %.1f m across" % [", ".join(said), counter])


func _to_root(n: Node, top: Node) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var p := n
	while p != null and p != top:
		if p is Node3D:
			xf = (p as Node3D).transform * xf
		p = p.get_parent()
	return xf


func _box(pts: PackedVector3Array) -> AABB:
	if pts.is_empty():
		return AABB()
	var b := AABB(pts[0], Vector3.ZERO)
	for v in pts:
		b = b.expand(v)
	return b


func _say(what: String, ok: bool, detail: String) -> void:
	print("MEGAKIT %s: %s (%s)" % [what, "PASS" if ok else "FAIL", detail])
	if not ok:
		_failed += 1
