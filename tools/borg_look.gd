extends Node
## Development tool (the PC's Borg 220 remodel, 2026-12-22): the Borg 220 looked at and counted in the game, beside
## the model it replaces when that one is there as mods/base/models/borg_220_old.glb (a copy taken from git for
## the comparison, never committed). Run it in a window:
##     godot --path . --resolution 1920x1080 --disable-vsync res://tools/borg_look.tscn -- --solo --no-capture
##         --weather=clear [--borg-out=<folder>] [--borg-colour=#rrggbb] [--borg-no-shots]
## For each model it prints
##     BORGLOOK <which>: one truck <t> triangles in <s> surfaces of <m> meshes
##     BORGLOOK <which> ten near: <d> draw calls, <p> primitives, <ms> ms a frame (the empty view: <d0>, <ms0>)
##     BORGLOOK <which> ten far: the same from 95 m, where a standing car is its far model (core/far_car.gd)
## and saves <which>_<view>.png for the views three_quarter, side, back, seat, doors, night and dented: one truck on
## the spawn's street, the same place, camera, hour and weather for both. The ten stand in a line 40 m up, so
## nothing of the city hides any of them. Headless it counts triangles and surfaces only. Ends BORGLOOK: DONE.

const Weather := preload("res://core/weather.gd")
const NEW := "base:borg_220"
const OLD := "base:borg_220_old_test"
const OLD_MODEL := "models/borg_220_old.glb"

var main: Node
var cam: Camera3D
var out_dir := ""
var colour := ""
var windowed := false
var home := Vector3.ZERO


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _run() -> void:
	main = get_parent()
	windowed = DisplayServer.get_name() != "headless"
	var shots := windowed
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--borg-out="):
			out_dir = arg.get_slice("=", 1)
		elif arg.begins_with("--borg-colour="):
			colour = arg.get_slice("=", 1)
		elif arg == "--borg-no-shots":
			shots = false
	if out_dir == "":
		out_dir = ProjectSettings.globalize_path("res://").path_join(".test/borg_look")
	DirAccess.make_dir_recursive_absolute(out_dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:day_length", 0.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	_at(13.0)
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	await _wait(1.5)
	var s: Array = main.map.get("spawn", [0, 1, 6])
	home = main.ground(Vector3(float(s[0]), 1.0, float(s[2])))
	cam = Camera3D.new()
	add_child(cam)

	var kinds := [["new", NEW]]
	if FileAccess.file_exists("res://mods/base/" + OLD_MODEL):          # the model this one replaces, as the game had it
		var figs: Dictionary = Mods.data("figures")
		var fig: Dictionary = (figs.get(NEW, {}) as Dictionary).duplicate(true)
		fig["model"] = OLD_MODEL
		fig.erase("far")
		figs[OLD] = fig
		var d: Dictionary = (Mods.defs.get(NEW, {}) as Dictionary).duplicate(true)
		d["figure"] = OLD
		d["far_plain"] = false
		Mods.defs[OLD] = d
		kinds.append(["old", OLD])
	else:
		print("BORGLOOK no ", OLD_MODEL, ": the new model alone")

	for kind in kinds:
		var which: String = kind[0]
		var one: Node = _spawn(kind[1], home + Vector3(6.0, 0.6, 0.0))
		if one == null:
			print("BORGLOOK ", which, ": not made")
			continue
		await _wait(1.0)
		var c := _count(one)
		print("BORGLOOK %s: one truck %d triangles in %d surfaces of %d meshes" % [which, c[0], c[1], c[2]])
		if shots:
			await _pictures(which, one)
		one.queue_free()
		await _wait(0.5)
		if windowed:
			await _line(which, kind[1])
	print("BORGLOOK: DONE")
	get_tree().quit(0)


func _spawn(id: String, at: Vector3, on_ground := true) -> Node:
	var data := {"id": id, "xform": Transform3D(Basis(), main.ground(Vector3(at.x, 0.6, at.z)) if on_ground else at), "transient": true}
	if colour != "":
		data["color"] = colour
	var car: RigidBody3D = main.spawn_entity(data)
	if car != null:
		car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		car.freeze = true
		car.autopilot = true
	return car


## Triangles, surfaces and meshes of everything a node draws.
func _count(node: Node) -> Array:
	var tris := 0
	var surfaces := 0
	var meshes := 0
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		meshes += 1
		surfaces += mi.mesh.get_surface_count()
		var am := mi.mesh as ArrayMesh
		for i in mi.mesh.get_surface_count():
			if am != null:
				var n := am.surface_get_array_index_len(i)
				tris += (n if n > 0 else am.surface_get_array_len(i)) / 3
	return [tris, surfaces, meshes]


func _pictures(which: String, car: Node3D) -> void:
	var c: Vector3 = car.global_position
	var fwd: Vector3 = car.global_basis.z
	var right: Vector3 = car.global_basis.x
	var up := Vector3.UP
	var three := c + fwd * 6.2 + right * 3.6 + up * 1.7
	await _shot(which + "_three_quarter", three, c + up * 0.85, 40.0)
	await _shot(which + "_side", c + right * 10.0 + up * 1.25, c + up * 0.9, 40.0)
	await _shot(which + "_back", c - fwd * 6.6 - right * 3.2 + up * 1.8, c + up * 0.85, 40.0)
	var seat: Array = ((Mods.defs.get(NEW, {}) as Dictionary).get("driver", {}) as Dictionary).get("seat", [0.4, 1.22, 0.18])
	var eye := car.to_global(Vector3(float(seat[0]), float(seat[1]) + 0.40, float(seat[2]) + 0.16))
	await _shot(which + "_seat", eye, car.to_global(Vector3(float(seat[0]) * 0.5, float(seat[1]) + 0.22, 12.0)), 78.0)
	car.set("doors_open", true)
	await _wait(1.2)
	await _shot(which + "_doors", three, c + up * 0.85, 40.0)
	car.set("doors_open", false)
	_at(23.0)
	await _wait(1.5)
	await _shot(which + "_night", c + fwd * 5.0 + right * 8.0 + up * 2.2, c + up * 0.6, 40.0)
	_at(13.0)
	await _wait(1.0)
	car.hurt(35.0, 1, {"part": "bonnet"})
	car.hurt(45.0, 1, {"part": "door_fl"})
	car.hurt(60.0, 1, {"part": "bumper_f"})
	await _wait(0.8)
	await _shot(which + "_dented", three, c + up * 0.85, 40.0)


## Ten of them in a line, 40 m up, seen from near and from past where a standing car becomes its far model.
func _line(which: String, id: String) -> void:
	var mid := home + Vector3(0.0, 40.0, 0.0)
	for where in [["near", 17.0], ["far", 95.0]]:
		var from: Vector3 = mid + Vector3(0.0, 2.5, float(where[1]))
		cam.fov = 60.0 if where[0] == "near" else 20.0
		cam.look_at_from_position(from, mid + Vector3.UP * 0.8, Vector3.UP)
		cam.current = true
		await _wait(1.0)
		var empty := await _measure()
		var cars: Array = []
		for i in 10:
			var car: Node3D = _spawn(id, mid + Vector3(i * 2.9 - 13.05, 0.0, 0.0), false)
			if car != null:
				car.global_basis = Basis(Vector3.UP, 0.35)
				cars.append(car)
		await _wait(3.0)
		var got := await _measure()
		print("BORGLOOK %s ten %s: %d draw calls, %d primitives, %.2f ms a frame (the empty view: %d, %d, %.2f)" % [which, where[0], got[0], got[1], got[2], empty[0], empty[1], empty[2]])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out_dir.path_join("%s_ten_%s.png" % [which, where[0]]))
		for car in cars:
			car.queue_free()
		await _wait(0.6)


## Draw calls and primitives of the frame, and the time of a frame over four seconds' worth.
func _measure() -> Array:
	await RenderingServer.frame_post_draw
	var t0 := Time.get_ticks_usec()
	var frames := 0
	while Time.get_ticks_usec() - t0 < 4000000:
		await get_tree().process_frame
		frames += 1
	var ms := float(Time.get_ticks_usec() - t0) / 1000.0 / maxf(frames, 1)
	await RenderingServer.frame_post_draw
	return [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), ms]


func _shot(name: String, from: Vector3, at: Vector3, fov: float) -> void:
	cam.fov = fov
	cam.look_at_from_position(from, at, Vector3.UP)
	cam.current = true
	await _wait(0.5)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out_dir.path_join(name + ".png"))
	print("BORGLOOK shot ", name)


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
