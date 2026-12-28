extends "res://tools/person_row.gd"
## OC193. Deterministic placement, real rigs, street, close-pose branches and skinning.
## This distinct scene is not a free-walking result.
const Reference := preload("res://tools/curb193_before.gd")
const PaintedReference := preload("res://tools/curb193_before_painted.gd")
const SUBDIV := 20
const SPEED := 1.65
const FIRST := 35
const LAST := 65
const LIP := 7957.0
const FOCUS := Vector3(-7480.0, 30.43, 7956.2)
var _file193: FileAccess
var _before193 := []
var _start193 := 0


func _stop193(reason: String) -> void:
	print("OC193_INCOMPLETE ", reason)
	if _file193 != null:
		_file193.flush()
		_file193.close()
		_file193 = null


func _save193(note: Dictionary) -> void:
	_file193.store_line(JSON.stringify(note, "", false, true))


func _v193(p: Vector3) -> Array:
	return [p.x, p.y, p.z]


func _xf193(xf: Transform3D) -> Array:
	return [_v193(xf.basis.x), _v193(xf.basis.y), _v193(xf.basis.z), _v193(xf.origin)]


func _bin193(data: PackedByteArray) -> String:
	return Marshalls.raw_to_base64(data)


func _street193() -> bool:
	var faces := _street_faces(FOCUS)
	var owners := []
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var k: Vector2i = main.city.cell_of(FOCUS) + Vector2i(dx, dz)
			if not main.city.is_loaded(k):
				continue
			var root: Node3D = main.city.cell_at(k)["root"]
			for path in [^"Ways", ^"WaysPatterned"]:
				var node := root.get_node_or_null(path) as MeshInstance3D
				if node == null or not node.is_visible_in_tree():
					continue
				for key in ["shoe_kerbs", "shoe_strips"]:
					if not node.has_meta(key):
						continue
					for piece: Array in node.get_meta(key):
						var q := node.to_local(FOCUS)
						if not (piece[0] as Rect2).grow(2.0).has_point(Vector2(q.x, q.z)):
							continue
						var vertices: PackedVector3Array = piece[1]
						owners.append({"name": key, "kind": str(path), "cell": [k.x, k.y], "block": main.city.cell_at(k)["block_id"],
							"root": root.get_instance_id(), "xf": _xf193(node.global_transform), "vertices": _bin193(vertices.to_byte_array()),
							"height": piece[2] if piece.size() > 2 else 0.0})
	_save193({"kind": "street", "faces": _bin193(faces.to_byte_array()), "owners": owners, "cell": main.city.cell_at(Vector2i(-75,80))["block_id"]})
	return not owners.is_empty() and not faces.is_empty()


func _mesh193(w, rig, who: int, version: String) -> bool:
	var surf: MeshInstance3D = rig.surface
	var skin: Skin = surf.skin
	if surf.mesh == null or surf.mesh.get_surface_count() != 1 or skin == null or rig.floor_body != w:
		return false
	var arrays := surf.mesh.surface_get_arrays(0)
	var xyz: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var index := PackedInt32Array()
	if arrays[Mesh.ARRAY_INDEX] != null:
		index = arrays[Mesh.ARRAY_INDEX]
	# The ordinary mesh has consecutive triangle vertices. Painted skin requires indices.
	if index.is_empty() and (who != 0 or xyz.is_empty() or xyz.size() % 3 != 0):
		return false
	var index64 := "" if index.is_empty() else _bin193(index.to_byte_array())
	var bind := []
	for i in skin.get_bind_count():
		bind.append([skin.get_bind_bone(i), _xf193(skin.get_bind_pose(i))])
	var names := []
	for i in rig.get_bone_count():
		names.append(str(rig.get_bone_name(i)))
	_save193({"kind": "mesh", "who": who, "version": version, "pick": w.figure.pick, "style": rig.style,
		"script": rig.get_script().resource_path, "model": w.figure.def["human_rig"].get("skin",""), "leg": rig.leg,
		"stride": rig.step_length, "scale": _v193(rig.scale), "design": [rig.design.hips, rig.design.span, rig.design.leg],
		"names": names, "bind": bind, "points": _bin193(xyz.to_byte_array()), "joints": _bin193(joints.to_byte_array()),
		"weights": _bin193(weights.to_byte_array()), "index": index64})
	return joints.size() == 4 * xyz.size() and weights.size() == joints.size()


func _pose193(w, rig, n: int, who: int, version: String) -> bool:
	var trace: Array = rig.oc153_trace
	if trace.size() != 2 or rig.distant or rig.pose_only or not rig.surface.is_visible_in_tree():
		return false
	var transforms := []
	for i in rig.get_bone_count():
		transforms.append(_xf193(rig.get_bone_global_pose(i)))
	_save193({"kind": "pose", "n": n, "who": who, "version": version, "stamp": Time.get_ticks_usec(), "frame": Engine.get_process_frames(),
		"npc": w.is_in_group("npcs"), "rigid": w is RigidBody3D and rig.floor_body == w, "body": _xf193(w.global_transform),
		"figure": _xf193(w.figure.global_transform), "rig": _xf193(rig.global_transform), "clock": rig.clock, "phase_distance": rig.distance,
		"speed": w.figure.speed, "trace": trace, "bones": transforms, "mask": w.collision_mask})
	return true


func _place193(w, who: int, z: float) -> bool:
	var p := Vector3(-7479.45 if who == 0 else -7480.55, 0, z)
	p.y = main.city.stand_on(p)
	var query := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.7, p - Vector3.UP * 0.5)
	query.exclude = [w.get_rid()]
	if w.collision_mask:
		query.collision_mask = w.collision_mask
	var hit: Dictionary = w.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or not hit.collider is StaticBody3D or hit.collider.name not in [&"Ground", &"WayThings"]:
		return false
	p.y = hit.position.y - w.figure.position.y
	w.global_transform = Transform3D(Basis(Vector3.UP, PI), p)
	return true


func _photo193(actors: Array, n: int, version: String) -> bool:
	for i in 2:
		actors[i].figure.human.visible = version == "candidate"
		_before193[i].visible = version == "reference"
	var path := "phase_%02d_%s.png" % [n, version]
	if FileAccess.file_exists(out.path_join(path)):
		return false
	# The first call can arrive mid-frame. Its first draw can still show the spawn pose.
	var selected_at := Engine.get_process_frames()
	await RenderingServer.frame_post_draw
	if Engine.get_process_frames() == selected_at:
		await RenderingServer.frame_post_draw
	var drawn_at := Engine.get_process_frames()
	if drawn_at <= selected_at:
		return false
	print("OC205_DRAW ", n, " ", version, " ", selected_at, " ", drawn_at)
	var img := get_viewport().get_texture().get_image()
	if img.get_size() != Vector2i(1920,1080):
		return false
	var status := img.save_png(ProjectSettings.globalize_path(out.path_join(path)))
	var visible := []
	for i in 2:
		var chosen = actors[i].figure.human if version == "candidate" else _before193[i]
		var other = _before193[i] if version == "candidate" else actors[i].figure.human
		visible.append({"selected": chosen.surface.is_visible_in_tree(), "other": other.surface.is_visible_in_tree(),
			"rig": _xf193(chosen.global_transform), "left": _xf193(chosen.get_bone_global_pose(chosen.find_bone("shoe_l"))),
			"right": _xf193(chosen.get_bone_global_pose(chosen.find_bone("shoe_r")))})
	_save193({"kind": "frame", "n": n, "version": version, "path": path, "camera": _xf193(cam.global_transform), "fov": cam.fov,
		"stamp": Time.get_ticks_usec(), "frame": Engine.get_process_frames(), "status": status, "visible": visible})
	for i in 2:
		actors[i].figure.human.show()
		_before193[i].show()
	return status == OK


func walk() -> void:
	if "--oc193-controlled" not in OS.get_cmdline_user_args() or not main.city.is_loaded(Vector2i(-75,80)):
		_stop193("missing flag or owner")
		return
	var path := out.path_join("phase193.jsonl")
	if FileAccess.file_exists(path):
		_stop193("output already exists")
		return
	_file193 = FileAccess.open(path, FileAccess.WRITE)
	if _file193 == null:
		_stop193("cannot create receipt")
		return
	_start193 = Time.get_ticks_msec()
	_oc153_street()
	if not _street193():
		_stop193("missing surfaces")
		return
	face = Vector3.FORWARD
	spot = Vector3(-7480.0, 0.0, 7958.75)
	spot.y = main.city.stand_on(spot)
	row = ["base:town_woman"]
	var actors := pair(1.10, face * 10.0)
	for w in actors:
		w.freeze = true
		w.set_physics_process(false)
		w.set_process(false)
	var target := Vector3(-7480.0, 30.45, LIP)
	look(target + Vector3(0, 0.15, -2.55), target, 45.0)
	for wait in 30:
		if actors[0].figure.human != null and actors[1].figure.human != null:
			break
		await frames(1)
	for i in 2:
		var w = actors[i]
		var f = w.figure
		var rig = f.human
		if rig == null or not w.is_in_group("npcs") or rig.floor_body != w:
			_stop193("unregistered rig")
			return
		f.set_process(false)
		var old = Reference.new() if i == 0 else PaintedReference.new()
		if not old.install(f, f.def.human_rig, not rig.wardrobe, {}):
			_stop193("reference install")
			return
		f.add_child(old)
		_before193.append(old)
		if not _mesh193(w, rig, i, "candidate") or not _mesh193(w, old, i, "reference"):
			_stop193("skin topology or identity")
			return
		var stride: float = rig.scale.y * rig.step_length
		if not _place193(w, i, LIP + 0.47 + 2.0 * stride):
			_stop193("initial support")
			return
		rig.draw(f, 0.1)
		rig.distance = 0.0
		rig.clock = float(f.pick % 101) * 0.237
	# Seed one cycle through ordinary Figure.stride. Phase thereafter comes only from measured XZ travel.
	for n in range(1, LAST + 1):
		var shoot := false
		for i in 2:
			var w = actors[i]
			var f = w.figure
			var rig = f.human
			var stride: float = rig.scale.y * rig.step_length
			if not _place193(w, i, LIP + 0.47 + (2.0 - float(n) / SUBDIV) * stride):
				_stop193("body support")
				return
			rig.draw(f, stride / (SUBDIV * SPEED))
			if n < FIRST:
				continue
			if not _pose193(w, rig, n, i, "candidate"):
				_stop193("candidate pose")
				return
			# Second draw of this same stationary figure consumes zero additional stride.
			var old = _before193[i]
			old.clock = rig.clock
			old.distance = rig.distance
			old.draw(f, 0.0)
			if not _pose193(w, old, n, i, "reference"):
				_stop193("reference pose")
				return
			for tr: Dictionary in rig.oc153_trace:
				var d := float(tr.get("sz", 0.0)) - LIP
				if tr.get("swing", false) and ((tr.get("kind","") == "Ground" and tr["u"] > 0.5 and d > -0.20) or
						(tr.get("kind","") == "WayThings" and tr["u"] < 0.5 and d < 0.22)):
					shoot = true
		if shoot:
			for version: String in ["reference", "candidate"]:
				if not await _photo193(actors, n, version):
					_stop193("pair capture")
					return
		if Time.get_ticks_msec() - _start193 > 6500:
			_stop193("diagnostic time budget")
			return
	for w in actors:
		w.queue_free()
	_file193.flush()
	_file193.close()
	print("OC193_END ", FIRST, " ", LAST, " ", Time.get_ticks_msec() - _start193)
