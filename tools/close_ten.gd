extends Node
## P90 (Windows N): ten walkers at two metres. Ten people dressed by the game's own spawn data
## (mods/base/scripts/people.gd spawn_data: the clothes of Iteration 353) on a shopping street in
## the city and at Stanehollow's cross, by day and by night, each looked at from two metres.
##     godot --path . -- --port=24611 --host --map=base:region --closeten
## With a window it saves, for each person in each take, the whole body and the face (a narrow
## lens from the same two metres) to .test/close_ten/. Headless or windowed, it checks the
## person model (mods/base/models/person.glb, built by art/person.py) for what the pictures
## showed was wrong, and prints CLOSETEN: PASS or FAIL.

const Weather := preload("res://core/weather.gd")
const SHOTS := ".test/close_ten"

var main: Node
var fails := 0


func run(m: Node) -> void:
	main = m
	await get_tree().create_timer(1.0).timeout
	_model_checks()
	if DisplayServer.get_name() != "headless":
		await _pictures()
	print("CLOSETEN: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)


func _check(ok: bool, what: String) -> void:
	print("CLOSETEN %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		fails += 1


# --- the model, as the game loads it ---

## Heights from art/person.py (metres from the ground; the model is 1.75 m).
const SHOULDER := 1.44
const WRIST := 0.87

## The model's vertices of `role` in part `part_name`, in the model's own space (Y up, the
## person's front +Z). The model is not in the tree, so the parts' transforms are summed here.
func _verts(root: Node3D, part_name: String, role: String) -> PackedVector3Array:
	var out := PackedVector3Array()
	var part: Node = root.find_child(part_name, true, false)
	if part == null:
		return out
	for mi: MeshInstance3D in ([part] if part is MeshInstance3D else []) + part.find_children("*", "MeshInstance3D", false, false):
		var xf := Transform3D.IDENTITY
		var n: Node = mi
		while n != null and n != root:
			xf = (n as Node3D).transform * xf
			n = n.get_parent()
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if m == null or str(m.resource_name) != role:
				continue
			for v: Vector3 in mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				out.append(xf * v)
	return out


func _model_checks() -> void:
	var path: String = Mods.dir_of("base").path_join("models/person.glb")
	var root: Node3D = Mods.model(path)
	_check(root != null, "M0 the person model loads (%s)" % path)
	if root == null:
		return
	var brk := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--closeten-break="):
			brk = arg.get_slice("=", 1)
	# M1 the eyes: a white with an iris, the iris no taller than 2 cm (one black block 2.8 cm
	# tall read as sunglasses at two metres).
	var whites := _verts(root, "head", "eye_white" if brk != "eyes" else "none")
	var iris := _verts(root, "head", "eyes")
	var iris_tall := 0.0
	if not iris.is_empty():
		var lo := 99.0
		var hi := -99.0
		for v in iris:
			lo = minf(lo, v.y)
			hi = maxf(hi, v.y)
		iris_tall = hi - lo
	_check(whites.size() > 0 and iris.size() > 0 and iris_tall <= 0.02, "M1 the eyes: %d vertices of eye white, the iris %.1f cm tall (a white, and 2 cm or less)" % [whites.size(), iris_tall * 100.0])
	# M2 the hands: below the wrist, a palm, fingers and a thumb (at least three heights the skin
	# ends at), and the thumb in front of the palm. The old hand was one block, the arm going on.
	for side in ["l", "r"]:
		var heights := {}
		var front := -99.0
		for v in _verts(root, "forearm_" + side, "skin"):
			if v.y < WRIST - 0.005:
				heights[snappedf(v.y, 0.002)] = true
				front = maxf(front, v.z)
		if brk == "hands":
			heights = {0.76: true}
		_check(heights.size() >= 3 and front >= 0.055, "M2 the %s hand: the skin below the wrist at %d heights (3 or more), reaching %.1f cm in front (5.5 or more: a thumb)" % ["left" if side == "l" else "right", heights.size(), front * 100.0])
	# M3 the seams: a collar over the neck's foot, and each shoulder capped up to the collar.
	var collar := 0
	for v in _verts(root, "torso", "shirt"):
		if v.y > SHOULDER + 0.05:
			collar += 1
	if brk == "seams":
		collar = 0
	var caps := 0
	for side in ["l", "r"]:
		var top := 0.0
		for v in _verts(root, "upper_arm_" + side, "shirt"):
			top = maxf(top, v.y)
		caps += 1 if top >= SHOULDER + 0.045 else 0
	_check(collar > 0 and caps == 2, "M3 the seams: %d collar vertices above the shoulders, %d of 2 shoulders capped" % [collar, caps])
	root.free()


# --- the pictures ---

func _pictures() -> void:
	get_window().size = Vector2i(1280, 720)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	for rule in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value(Weather.RULE, 0.0)
	Rules.set_value(Weather.HOLD, 0)
	var folk: Node = Hooks.get_node_or_null("base_people")
	var me: Node3D = main.local_player()
	var cam := Camera3D.new()
	add_child(cam)
	# [name, where, first person's number]: five people in each place, the same five day and night.
	var places := [["city", Vector3(-350, 0, -750), 4100], ["stanehollow", Vector3(7150, 0, 5450), 4600]]
	for p in places:
		for hour in [13.0, 22.5]:
			Rules.set_value("base:time_of_day", hour)
			var at: Vector3 = p[1]
			me.global_position = main.ground(at + Vector3(0, 1, 6)) + Vector3.UP
			main.city.refresh()
			var waited := 0.0
			while waited < 40.0 and not main.city.ground_ready(at):
				await get_tree().create_timer(0.5).timeout
				waited += 0.5
			await get_tree().create_timer(2.0).timeout
			me.global_position = main.ground(at + Vector3(0, 1, 6)) + Vector3.UP
			me.visible = false
			var row: Array = []
			for i in 5:
				var who: int = int(p[2]) + i * 53
				var spot: Vector3 = main.ground(at + Vector3((i - 2) * 3.0, 1, 0)) + Vector3.UP * 0.95
				var data: Dictionary = folk.spawn_data(who, spot) if folk != null else {"pick": who}
				data["id"] = "base:pedestrian"
				data["xform"] = Transform3D(Basis(), spot)
				data["path"] = [spot + Vector3(0, 0, 0.25)]
				data["transient"] = true
				data["armed"] = false
				var body: Node = main.spawn_entity(data)
				if body != null:
					row.append(body)
					print("CLOSETEN %s %02d person %d: %s %s" % [p[0], int(hour), who, JSON.stringify(data.get("colors", {})), JSON.stringify(data.get("pieces", {}))])
			await get_tree().create_timer(2.5).timeout
			for i in row.size():
				var b: Node3D = row[i]
				if not is_instance_valid(b):
					continue
				var feet: Vector3 = b.figure.global_position if b.get("figure") != null else b.global_position - Vector3(0, 0.95, 0)
				var tall: float = b.figure.size.y if b.get("figure") != null else 1.0
				var face := Vector3(0, 0, 2.0)
				cam.fov = 50.0
				cam.look_at_from_position(feet + Vector3(0.3, 1.2 * tall, 2.0), feet + Vector3(0, 0.95 * tall, 0), Vector3.UP)
				cam.make_current()
				await _shot("%s_%02d_p%d_body" % [p[0], int(hour), i])
				cam.fov = 14.0
				cam.look_at_from_position(feet + Vector3(0.35, 1.62 * tall, 0) + face, feet + Vector3(0, 1.6 * tall, 0), Vector3.UP)
				await _shot("%s_%02d_p%d_face" % [p[0], int(hour), i])
				cam.fov = 16.0
				var hand: Vector3 = b.figure.parts["forearm_r"].global_position if b.get("figure") != null and b.figure.parts.has("forearm_r") else feet + Vector3(-0.27, 1.14 * tall, 0)
				cam.look_at_from_position(hand + Vector3(-0.6, -0.15, 1.9), hand + Vector3(0, -0.24 * tall, 0), Vector3.UP)
				await _shot("%s_%02d_p%d_hand" % [p[0], int(hour), i])
			for b in row:
				if is_instance_valid(b):
					b.queue_free()
			me.visible = true
	cam.queue_free()


func _shot(name: String) -> void:
	for i in 4:
		main.hud.visible = false
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path := "%s/%s.png" % [SHOTS, name]
	get_viewport().get_texture().get_image().save_png("res://" + path)
	print("CLOSETEN picture %s" % path)
