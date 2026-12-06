extends Node
## Development tool: how wounds look (core/wound_look.gd), on the host, with real shots:
##     godot --headless --path . -- --host --woundlook --port=24631
## Windowed (no --headless) it also takes pictures of each to .test/woundlook/.
## - two pistol rounds through a thigh: a hole drawn where each went in and where each came out,
##   on the thigh's skin, facing the way the round came (in) or went (out), the exit the wider;
## - two into the chest: lodged holes, with the bruise round them;
## - past figure.WOUNDS_KEPT holes, the oldest drawn ones go with the list;
## - a shotgun close up at the chest: the torso's gash, on the side the blast came from (here
##   the back: people face +z), with the ribs, lumps and strands its file asks for;
## - made whole: every mark goes;
## - a grenade at the feet: every chunk of the trunk dressed (torn ends, lumps, bone), and the
##   paste flung, the file's number of bits, the file's number of them splashing.
## Each check prints one WOUNDLOOK line; the last is WOUNDLOOK: PASS or WOUNDLOOK: FAIL (n).

const WoundLook := preload("res://core/wound_look.gd")

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO
var cam: Camera3D
var dir := ""


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)      # (well above the town, on a floor of our own)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(80, 1, 80)
	shape.shape = box
	floor_body.add_child(shape)
	var floor_look := MeshInstance3D.new()
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = box.size
	floor_look.mesh = floor_mesh
	floor_look.material_override = preload("res://core/look.gd").mat("#6d6a63")
	floor_body.add_child(floor_look)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	if DisplayServer.get_name() != "headless":
		get_window().size = Vector2i(1280, 720)
		dir = ProjectSettings.globalize_path("res://.test/woundlook")
		DirAccess.make_dir_recursive_absolute(dir)
		cam = Camera3D.new()
		cam.fov = 40.0
		main.add_child(cam)
		cam.current = true
		main.local_player().visible = false
	await _wait(0.3)
	var conf: Dictionary = WoundLook.conf()
	var lift := float(conf.get("lift", 0.003))

	# --- the pistol through a thigh, from in front (-z) ---
	var one := await _person(Vector3(0, 0, 0))
	var fig = one.figure
	for i in 2:
		one.health = 100.0
		var thigh: Vector3 = _mid(one, "thigh_l") + Vector3(0, 0.06 * i - 0.03, 0)
		combat.shoot("base:pistol", thigh + Vector3(0, 0, -6), thigh + Vector3(0, 0, 4), 0, [], 0.0, 1.0, 101 + i)
		await get_tree().physics_frame
	for i in 2:
		one.health = 100.0
		var chest: Vector3 = _mid(one, "torso") + Vector3(0.05 * i, 0.04, 0)
		combat.shoot("base:pistol", chest + Vector3(0, 0, -6), chest + Vector3(0, 0, 4), 0, [], 0.0, 1.0, 201 + i)
		await get_tree().physics_frame
	var wl: Node = WoundLook.of(fig, false)
	_say(wl != null and fig.wounds.size() >= 4 and wl.holes.size() == fig.wounds.size(), "a hole is drawn for every wound kept: %d kept, %d drawn" % [fig.wounds.size(), wl.holes.size() if wl else -1])
	if wl == null:
		_end()
		return
	var on_skin := 0
	var facing := 0
	var kinds := {}
	var widths := {}
	var detail := []
	for i in fig.wounds.size():
		var w: Dictionary = fig.wounds[i]
		var mark = wl.holes[i]
		if mark == null or not is_instance_valid(mark):
			detail.append("%s %s: none" % [w["part"], w["kind"]])
			continue
		var part := fig.parts.get(str(w["part"])) as MeshInstance3D
		kinds[str(w["kind"])] = int(kinds.get(str(w["kind"]), 0)) + 1
		# On the skin: the mark's centre, less its lift, lies on the part's box, and near where the round landed.
		var b: AABB = part.mesh.get_aabb()
		var base: Vector3 = mark.position - mark.basis.y * lift
		var off_box: float = base.distance_to(base.clamp(b.position, b.end))
		var on_face := false
		for k in 3:
			on_face = on_face or absf(base[k] - b.position[k]) < 0.002 or absf(base[k] - b.end[k]) < 0.002
		var near: float = base.distance_to(w["at"])
		var at_off: float = (w["at"] as Vector3).distance_to((w["at"] as Vector3).clamp(b.position, b.end))      # (where the round met the body can lie outside the part's box)
		# Every round here flies along z: the hole sits across from where its line met the body,
		# within a few centimetres (an exit is moved along the line to the far side: see core/wound_look.gd).
		var lateral: Vector3 = part.global_transform * base - part.global_transform * (w["at"] as Vector3)
		lateral.z = 0.0
		if mark.get_parent() == part and off_box < 0.002 and on_face and lateral.length() < 0.04:
			on_skin += 1
		# Facing: an "in" or "lodged" hole looks back along the shot (-z), an "out" hole along it (+z).
		var n: Vector3 = (part.global_transform.basis * mark.basis.y).normalized()
		var want := Vector3(0, 0, 1) if str(w["kind"]) == "out" else Vector3(0, 0, -1)
		if n.dot(want) > 0.7:
			facing += 1
		var widest := 0.0
		for c in mark.get_children():
			if c is MeshInstance3D and c.mesh is CylinderMesh:
				widest = maxf(widest, (c.mesh as CylinderMesh).top_radius)
		widths[str(w["kind"])] = widest
		detail.append("%s %s off %.3f near %.2f (landed %.2f out, %.3f aside) n %s" % [w["part"], w["kind"], off_box, near, at_off, lateral.length(), n.snapped(Vector3.ONE * 0.01)])
	_say(on_skin == fig.wounds.size(), "every hole lies on its part's skin, across from where the round's line met the body: %d of %d (%s)" % [on_skin, fig.wounds.size(), "; ".join(detail)])
	_say(facing == fig.wounds.size(), "every hole faces the way its round came (in, lodged) or went (out): %d of %d" % [facing, fig.wounds.size()])
	_say(kinds.has("in") and kinds.has("out") and kinds.has("lodged"), "a round through the thigh drew in and out, into the chest lodged: %s" % kinds)
	_say(float(widths.get("out", 0)) > float(widths.get("in", 0)) and float(widths.get("lodged", 0)) > float(widths.get("in", 0)),
		"an exit and a lodged round's bruise are drawn wider than the hole a round went in by: %s" % widths)
	if cam:
		await _wait(2.0)                 # (the shots' smoke clears)
		cam.look_at_from_position(_mid(one, "hips") + Vector3(0.35, 0.15, -1.3), _mid(one, "hips") + Vector3(0, 0.1, 0), Vector3.UP)
		await _picture("woundlook_0_holes_front")
		cam.look_at_from_position(_mid(one, "hips") + Vector3(-0.3, 0.1, 1.3), _mid(one, "hips"), Vector3.UP)
		await _picture("woundlook_1_holes_back")
	# --- past the cap: the oldest drawn go with the list ---
	var first_marks: Array = wl.holes.duplicate()
	for i in 30:
		fig.add_wound("torso", _mid(one, "torso") + Vector3(randf_range(-0.1, 0.1), randf_range(-0.15, 0.15), -0.2), "in")
	await get_tree().process_frame
	var old_gone := first_marks.all(func(m): return m == null or not is_instance_valid(m) or m.is_queued_for_deletion())
	_say(fig.wounds.size() == fig.WOUNDS_KEPT and wl.holes.size() == fig.WOUNDS_KEPT and old_gone,
		"past %d holes the oldest drawn go with the list: %d kept, %d drawn, the first ones gone %s" % [fig.WOUNDS_KEPT, fig.wounds.size(), wl.holes.size(), old_gone])
	one.queue_free()

	# --- the shotgun close up at the chest: the torso laid open ---
	var chest_one := await _person(Vector3(6, 0, 0))
	var chest_at: Vector3 = _mid(chest_one, "torso")
	combat.shoot("base:shotgun", chest_at + Vector3(0, 0, -2.5), chest_at, 0, [], 0.0, 1.0, 401)
	await get_tree().physics_frame
	var cfig = chest_one.figure
	var cwl: Node = WoundLook.of(cfig, false)
	var gash: Node3D = cwl.opened_marks.get("torso") if cwl != null else null
	var want: Dictionary = conf.get("opened", {}).get("torso", {})
	var counts := {}
	if gash != null:
		for c in gash.get_children():
			counts[str(c.get_meta("what", c.name))] = int(counts.get(str(c.get_meta("what", c.name)), 0)) + 1
	var parts_ok: bool = gash != null and int(counts.get("Rib", 0)) == int(want.get("ribs", 0)) and int(counts.get("Lump", 0)) == int(want.get("lumps", 0)) \
		and int(counts.get("Hangs", 0)) == int(want.get("hangs", 0)) and int(counts.get("Cavity", 0)) == 1 and int(counts.get("Edge", 0)) == 4
	_say(cfig.opened.has("torso") and gash != null and gash.get_parent() == cfig.parts.get("torso") and parts_ok,
		"a torso laid open by a shotgun is drawn open on the torso: %s (the file asks ribs %d, lumps %d, hangs %d)" % [counts, int(want.get("ribs", 0)), int(want.get("lumps", 0)), int(want.get("hangs", 0))])
	if gash != null:
		var cavity: Node3D = null
		for c in gash.get_children():
			if str(c.get_meta("what", "")) == "Cavity":
				cavity = c
		var face: Vector3 = (cavity.global_position - (cfig.parts["torso"] as Node3D).global_transform * (cfig.parts["torso"] as MeshInstance3D).mesh.get_aabb().get_center()) if cavity else Vector3.ZERO
		face.y = 0.0
		_say(face.length() > 0.05 and face.normalized().dot(Vector3(0, 0, -1)) > 0.7, "the gash is on the side the blast came from: it points %s, the shooter at -z (behind them)" % face.normalized().snapped(Vector3.ONE * 0.01))
	if gash != null:
		# Proud of the skin, not sunk into the body: the gash's cavity, edges and ribs all stand
		# out from the face it is on.
		var tb: AABB = (cfig.parts["torso"] as MeshInstance3D).mesh.get_aabb()
		var rel: Vector3 = gash.position - tb.get_center()
		var ax := 0
		for k in 3:
			if absf(rel[k]) / tb.size[k] > absf(rel[ax]) / tb.size[ax]:
				ax = k
		var out_dir := Vector3.ZERO
		out_dir[ax] = signf(rel[ax])
		var sunk := 0
		var proud := 0
		for c in gash.get_children():
			if ["Cavity", "Edge", "Rib"].has(str(c.get_meta("what", ""))):
				if (c as Node3D).position.dot(out_dir) > 0.0:
					proud += 1
				else:
					sunk += 1
		_say(proud > 0 and sunk == 0, "the gash stands proud of the skin: %d pieces out, %d sunk into the body" % [proud, sunk])
	if cam:
		await _wait(2.0)
		cam.look_at_from_position(_mid(chest_one, "torso") + Vector3(0.45, 0.2, -1.1), _mid(chest_one, "torso"), Vector3.UP)
		await _picture("woundlook_2_opened")
		cam.look_at_from_position(chest_one.global_position + Vector3(1.2, 1.4, -1.8), chest_one.global_position, Vector3.UP)
		await _picture("woundlook_3_opened_down")
	# --- made whole (what core/combat.gd does on its "whole" word): every mark goes ---
	cfig.wounds.clear()
	cfig.opened.clear()
	await _wait(0.7)
	var marks_left := 0
	for n in cfig.find_children("*", "Node3D", true, false):
		if (str(n.name).begins_with("Hole") or str(n.name).begins_with("Opened")) and not n.is_queued_for_deletion():
			marks_left += 1
	_say(cwl != null and marks_left == 0 and cwl.holes.is_empty() and cwl.opened_marks.is_empty(), "made whole, every mark goes: %d left on the figure" % marks_left)
	chest_one.queue_free()

	# --- a grenade at the feet: chunks and paste ---
	var feet_one := await _person(Vector3(-8, 0, 6))
	var debris_was: Array = get_tree().get_nodes_in_group("debris")
	combat.explode(feet_one.figure.global_position + Vector3(0.4, 0.1, 0), {}, 0, "base:grenade_launcher")
	await get_tree().physics_frame
	var chunks := 0
	var dressed := 0
	var paste := 0
	var splashing := 0
	var c_conf: Dictionary = conf.get("chunk", {})
	var meat_due := 2 + int(c_conf.get("lumps", 2)) + int(c_conf.get("bone", 1))
	for p in get_tree().get_nodes_in_group("debris"):
		if debris_was.has(p):
			continue
		if p.has_meta("chunk_of"):
			chunks += 1
			var meat := p.get_children().filter(func(c): return str(c.get_meta("what", "")) == "Meat").size()
			if meat == meat_due:
				dressed += 1
		elif p.has_meta("paste"):
			paste += 1
			if p.has_meta("blood"):
				splashing += 1
	var p_conf: Dictionary = conf.get("paste", {})
	_say(feet_one.figure.pulped and chunks >= 2 and dressed == chunks, "every chunk of a trunk blown apart is dressed with torn ends, lumps and bone: %d of %d chunks (%d pieces of meat each)" % [dressed, chunks, meat_due])
	_say(paste == int(p_conf.get("bits", 0)) and paste > 0 and splashing == int(p_conf.get("splash", 0)), "paste is flung with the chunks: %d bits (the file: %d), %d of them splash (the file: %d)" % [paste, int(p_conf.get("bits", 0)), splashing, int(p_conf.get("splash", 0))])
	if cam:
		await _wait(0.25)
		cam.look_at_from_position(feet_one.global_position + Vector3(3.5, 2.5, -4.5), feet_one.global_position + Vector3(0, 0.3, 0), Vector3.UP)
		await _picture("woundlook_4_blown_apart")
		await _wait(2.5)
		await _picture("woundlook_5_chunks_and_paste")
	_end()


func _end() -> void:
	print("WOUNDLOOK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(1 if failed else 0)


## A pedestrian standing still at `offset` from the spot, facing +z (core/npc.gd turns a body by atan2(x, z)), who stays put.
func _person(offset: Vector3) -> Node:
	var at := spot + offset + Vector3.UP * 0.9
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	await _wait(0.3)
	someone.freeze = true
	someone.global_transform = Transform3D(Basis(), at)
	await get_tree().physics_frame
	return someone


func _mid(someone: Node, part_name: String) -> Vector3:
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _picture(file: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
	print("WOUNDLOOK picture %s.png" % file)


func _say(ok: bool, what: String) -> void:
	print("WOUNDLOOK %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
