extends Node
## Development tool: what harm does to a car's look (core/figure.gd set_dent, crack,
## break_glass; core/vehicle.gd marks, smoke).
##     -- --host --cardamage
## A windscreen cracks, then bursts instead of dropping out as a panel; a door's pane
## breaks and the door stays on; panels dent, then crumple, then come off; the body shell
## dents too; smoke comes on in two stages before the wreck; and a second car given the
## first one's `marks` (which is all a guest is sent) ends up looking the same.
## With a window it saves pictures in .test/cardamage/. Ends with CARDAMAGE: PASS or FAIL.

var main: Node
var failed := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/cardamage")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	var home := me.global_position
	for body in get_tree().current_scene.find_children("*", "VehicleBody3D", true, false):      # parked cars in the way
		if body.global_position.distance_to(home) < 30.0:
			body.queue_free()
	await _wait(0.3)
	for id in ["base:sedan", "base:van", "base:pickup"]:
		await _one(id, main.ground(Vector3(home.x + 7, 0.6, home.z)), me, id == "base:sedan")
	print("CARDAMAGE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _one(id: String, at: Vector3, me: Node3D, full: bool) -> void:
	var car: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	await _wait(1.5)
	var fig: Node3D = car.figure
	var specs: Dictionary = fig.def["parts"]
	var cam: Camera3D = get_viewport().get_camera_3d()
	if dir != "" and full:
		var shot := Camera3D.new()
		add_child(shot)
		shot.look_at_from_position(car.global_position + Vector3(3.2, 1.9, 4.6), car.global_position + Vector3(0, 0.6, 0.3))
		shot.make_current()
		await _picture("1_whole")
	var glassy: Array = []
	var paned: Array = []
	for part_name in fig.parts:
		if fig.is_glass(part_name):
			glassy.append(part_name)
		elif not fig.glass_of(part_name).is_empty():
			paned.append(part_name)
	_say(glassy.has("windscreen") and paned.size() >= 2, "%s: its all-glass parts are %s, and %s have a pane in them" % [id, glassy, paned])

	# --- the windscreen: cracked, then burst ---
	var stands := float(specs["windscreen"]["health"])
	var bodies := _loose()
	car.hurt(stands * 0.4, 1, {"part": "windscreen"})
	await _wait(0.2)
	_say(car.marks == "windscreen:c" and fig.cracked.has("windscreen") and fig.parts.has("windscreen") and car.lost == "",
		"%s: a windscreen that has taken %.0f of %.0f is cracked and still in (marks '%s')" % [id, stands * 0.4, stands, car.marks])
	if dir != "" and full:
		await _picture("2_cracked")
	car.hurt(stands * 0.6, 1, {"part": "windscreen"})
	if dir != "" and full:
		await _wait(0.12)
		await _picture("3_bursting")
	await _wait(0.3)
	_say(car.lost == "windscreen" and fig.shattered == 1 and _loose() == bodies and not fig.parts.has("windscreen"),
		"%s: at %.0f it bursts: gone, in pieces (%d burst), and no panel dropped off (%d loose bodies before, %d after)" % [id, stands, fig.shattered, bodies, _loose()])

	# --- a door: its pane goes first, the door stays ---
	var door: String = paned[0]
	for part_name in paned:
		if str(part_name).begins_with("door"):
			door = part_name
			break
	var panes: int = fig.glass_of(door).size()
	car.hurt(22.0, 1, {"part": door})
	await _wait(0.2)
	_say(panes > 0 and car.marks.contains(door + ":g") and fig.paneless.has(door) and fig.glass_of(door).is_empty() and fig.parts.has(door) and fig.shattered == 2,
		"%s: 22 into %s breaks its pane (%d glass surfaces before, %d after) and leaves the door on (marks '%s')" % [id, door, panes, fig.glass_of(door).size(), car.marks])

	# --- a panel: dented, crumpled, off ---
	var panel := "bonnet" if fig.parts.has("bonnet") else door
	var worn := float(car._wear.get(panel, 0.0))
	stands = float(specs[panel]["health"])
	car.hurt(stands * 0.4 - worn, 1, {"part": panel})
	await _wait(0.2)
	var first := _moved(fig, panel)
	var one: bool = car.marks.contains(panel + ":1")
	car.hurt(stands * 0.3, 1, {"part": panel})
	await _wait(0.2)
	var second := _moved(fig, panel)
	var depth := float(fig.def.get("dent_depth", 0.05))
	_say(one and car.marks.contains(panel + ":2") and first[1] > 0.01 and second[1] > first[1] * 1.6 and second[1] <= depth * 2.0 * 1.26 and first[0] > 0.5,
		"%s: the %s is dented at 40%% (its corners moved up to %.3f m, %.0f%% of them) and crumpled at 70%% (up to %.3f m; never more than %.3f)" % [id, panel, first[1], first[0] * 100.0, second[1], depth * 2.5])
	if dir != "" and full:
		for other in ["door_fl", "door_rl", "boot", "bumper_f"]:
			if fig.parts.has(other):
				car.hurt(float(specs[other]["health"]) * 0.7 - float(car._wear.get(other, 0.0)), 1, {"part": other})
		await _wait(0.3)
		await _picture("4_dented")
	var before := _loose_ids()
	car.hurt(stands * 0.3 + 1.0, 1, {"part": panel})
	await _wait(0.3)
	var fresh := 0
	for body_id in _loose_ids():
		if not before.has(body_id):
			fresh += 1
	_say(car.lost.contains(panel) and fresh == 1 and not car.marks.contains(panel + ":"),
		"%s: at its full %.0f the %s comes off as a loose piece, as before (lost '%s', %d new loose pieces), and its marks go with it ('%s')" % [id, stands, panel, car.lost, fresh, car.marks])

	# --- the shell ---
	var roof: Vector3 = car.global_transform * Vector3(0, car.body_size.y, -0.3)
	var shell: String = fig.part_at(roof)
	var levels: Array = fig.def.get("dents_at", [])
	var health_was: float = car.health
	car.hurt(float(levels[0]) + 1.0, 1, {"at": roof, "sever": false})
	await _wait(0.2)
	_say(not specs.get(shell, {}).has("health") and car.marks.contains(shell + ":1") and int(fig.dented.get(shell, 0)) == 1 and _moved(fig, shell)[1] > 0.01,
		"%s: %.0f into the roof (the part called '%s', which cannot come off) dents the shell" % [id, float(levels[0]) + 1.0, shell])

	# --- a second car sent only the marks and the list of lost parts, as a guest is ---
	var twin: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at + Vector3(0, 0, 7)), "transient": true})
	await _wait(0.8)
	twin.lost = car.lost
	twin.marks = car.marks
	await _wait(0.3)
	var same := true
	for part_name in fig.dented:
		if fig.parts.has(part_name):
			same = same and _moved(twin.figure, part_name) == _moved(fig, part_name) and _corner(twin.figure, part_name) == _corner(fig, part_name)
	var dents := {}
	for part_name in fig.dented:
		if fig.parts.has(part_name):
			dents[part_name] = fig.dented[part_name]
	var gone_a: Array = twin.figure.paneless.keys()
	var gone_b: Array = fig.paneless.keys()
	gone_a.sort()
	gone_b.sort()
	_say(same and gone_a == gone_b and twin.figure.parts.size() == fig.parts.size() and twin.figure.dented == dents,
		"%s: a second car given only this one's marks ('%s') and lost parts looks the same: the same dents to the last corner (%s), the same glass gone (%s and %s), %d and %d parts, dents %s and %s" % [id, car.marks, same, twin.figure.paneless.keys(), fig.paneless.keys(), twin.figure.parts.size(), fig.parts.size(), twin.figure.dented, dents])
	twin.queue_free()

	# --- smoke before the wreck ---
	var full_health: float = car.full_health
	car.health = full_health * 0.6          # (the pictures' extra dents may have taken it lower already)
	car.hurt(0.0, 1, {})
	var none: bool = car.smoke == 0
	car.hurt(maxf(0.0, car.health - full_health * 0.45) / 1.0, 1, {})
	var wisp: int = car.smoke
	car.hurt(car.health - full_health * 0.2, 1, {})
	var thick: int = car.smoke
	await _wait(0.3)
	if dir != "" and full:
		await _wait(1.5)
		await _picture("5_smoking")
	_say(none and wisp == 1 and thick == 2 and not car.wrecked and (dir == "" or is_instance_valid(car._smoke_node)),
		"%s: under half its health it smokes a little (%d), under a quarter a lot (%d), and it is not yet a wreck (health %.0f of %.0f; was %.0f before the roof)" % [id, wisp, thick, car.health, full_health, health_was])
	car.hurt(car.health + 1.0, 1, {})
	await _wait(0.3)
	_say(car.wrecked and (dir == "" or not is_instance_valid(car._smoke_node) or car._smoke_node.is_queued_for_deletion()), "%s: then it is wrecked, and the wreck's own smoke takes over" % id)
	if dir != "" and full:
		await _wait(1.0)
		await _picture("6_wreck")
		if cam != null:
			cam.make_current()
	car.queue_free()
	await _wait(0.3)


## The loose rigid pieces that lie about (a part that comes off is one).
func _loose_ids() -> Array:
	var out: Array = []
	for body in get_tree().get_nodes_in_group("debris"):
		if not body.is_queued_for_deletion():
			out.append(body.get_instance_id())
	return out


func _loose() -> int:
	return _loose_ids().size()


## [share of a part's corners that have moved from where the model has them, the furthest any moved].
func _moved(fig: Node3D, part_name: String) -> Array:
	var moved := 0
	var total := 0
	var furthest := 0.0
	for mi: MeshInstance3D in fig._own_meshes(fig.parts[part_name]):
		if not mi.has_meta("whole"):
			continue
		var src: Mesh = mi.get_meta("whole")
		for i in src.get_surface_count():
			var a: PackedVector3Array = src.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			var b: PackedVector3Array = mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			for k in a.size():
				var d := a[k].distance_to(b[k])
				total += 1
				if d > 0.0005:
					moved += 1
				furthest = maxf(furthest, d)
	return [float(moved) / maxf(1.0, total), furthest]


func _corner(fig: Node3D, part_name: String) -> Vector3:
	for mi: MeshInstance3D in fig._own_meshes(fig.parts[part_name]):
		var verts: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		return verts[verts.size() / 2]
	return Vector3.INF


func _say(ok: bool, what: String) -> void:
	print("CARDAMAGE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
