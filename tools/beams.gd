extends Node
## Check, host and guest: every car's headlight beams share one mesh (core/car_lights.gd), and what happens to one car's lamp stays that
## car's. At 23:00 by the spawn stand two sedans, a police car and a motorcycle with their lights on. One headlamp of the first is shot out:
##   B1 before it, every beam of all four is bright (shown, of some strength, as long and as wide as the look's file says)
##   B2 after it, that lamp's beam is dark, its other one bright, and every beam of the other three is still bright
##   B3 the mesh was read back from the graphics card once on this machine, however many cars were made (a count, so it holds headless
##      too; the 0.9 ms a lamp it cost showed only in a window)
##   B4 all beams of the four are the very same mesh, not one like it each
##     -- --host --beams [--beams-break=town|own|copy] --port=N     and     -- --join=127.0.0.1 --beams [the same] --port=N
## --beams-break=town: the lamp shot out spoils the shape all cars share; =own: every beam has a mesh of its own, read back, as before
## 2026-12-24; =copy: a copy each, never read back. Each must FAIL. In a window --beams-shots leaves .test/beams/{whole,shot}[_own].png.
## Ends BEAMS: PASS or FAIL.

const CarLights := preload("res://core/car_lights.gd")
const Weather := preload("res://core/weather.gd")
const STAND := [["base:sedan", 0.0], ["base:sedan", 4.5], ["base:police_car", 9.0], ["base:motorcycle", 13.5]]
const OUT := 4.5                       # metres out from the kerb, clear of what is parked there
const LAMP := "headlight_l"

var main: Node
var who := ""
var fails := PackedStringArray()
var broken: Array = []                # the made faults asked for (the sweep asks for all at once)


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--beams-break="):
			broken += [arg.get_slice("=", 1)]
	CarLights.break_own = "own" in broken
	CarLights.break_town = "town" in broken
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	who = "host" if multiplayer.is_server() else "guest"
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var home: Vector3 = main.ground(Vector3(float(s[0]), 1.0, float(s[2])))
	if who == "host":
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:day_length", 0.0)
		Rules.set_value("base:time_of_day", 23.0)
		Rules.set_value(Weather.RULE, true)
		Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
		var t0 := Time.get_ticks_msec()
		while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - t0 < 60000 and not "--beams-shots" in OS.get_cmdline_user_args():
			await _wait(0.5)
		for spec in STAND:
			var v: Node = main.spawn_entity({"id": spec[0], "xform": Transform3D(Basis(), home + Vector3(6.0 + spec[1], 0.1, OUT)), "transient": true, "color": "#a02c2c"})
			v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
			v.freeze = true
			v.autopilot = true
	var cars: Array = []
	var from := Time.get_ticks_msec()
	while cars.size() < STAND.size() and Time.get_ticks_msec() - from < 120000:
		await _wait(0.25)
		cars = _cars(home)
	if cars.size() < STAND.size():
		fails.append("only %d of the %d cars came" % [cars.size(), STAND.size()])
		_end()
		return
	if "copy" in broken:
		for v: Node in cars:
			for c: Array in v.lights_look.cones:
				c[0].mesh = c[0].mesh.duplicate()
	await _wait(1.5)
	var all: Array = cars.map(func(v: Node) -> Array: return _bright(v))
	print("BEAMS %s: before: %s" % [who, _words(cars, all)])
	for i in cars.size():
		if all[i].is_empty() or false in all[i].map(func(b: Array) -> bool: return b[1]):
			fails.append("%s %d had a dark beam, or none, before anything was shot" % [cars[i].def_id, i])
	await _shoot(home, "whole")
	if who == "host":
		await _wait(6.0)                  # (the guest looks at them whole first)
		cars[0].hurt(200.0, 0, {"part": LAMP, "kind": "shot"})
	from = Time.get_ticks_msec()
	while not LAMP in str(cars[0].lost) and Time.get_ticks_msec() - from < 60000:
		await _wait(0.25)
	await _wait(1.0)
	all = cars.map(func(v: Node) -> Array: return _bright(v))
	print("BEAMS %s: after one lamp was shot out (%s): %s" % [who, cars[0].lost, _words(cars, all)])
	for b in all[0]:
		if b[1] == (b[0] == LAMP):
			fails.append("the shot car's %s is %s" % [b[0], "bright" if b[1] else "dark"])
	for i in range(1, cars.size()):
		if false in all[i].map(func(b: Array) -> bool: return b[1]):
			fails.append("%s %d went dark with another car's lamp" % [cars[i].def_id, i])
	await _shoot(home, "shot")
	print("BEAMS %s: meshes read back from the graphics card for beams: %d, for %d beams on these four" % [who, CarLights.read_back, all.reduce(func(a: int, l: Array) -> int: return a + l.size(), 0)])
	var shapes := {}
	for v: Node in cars:
		for c: Array in v.lights_look.cones:
			shapes[c[0].mesh.get_instance_id()] = true
	print("BEAMS %s: these four have %d shape%s between them" % [who, shapes.size(), "" if shapes.size() == 1 else "s"])
	if shapes.size() != 1:
		fails.append("the four cars have %d beam shapes, one is enough" % shapes.size())
	if CarLights.read_back != 1:
		fails.append("a mesh was read back %d times, once is enough" % CarLights.read_back)
	_end()


func _end() -> void:
	print("BEAMS: %s" % ("PASS" if fails.is_empty() else "FAIL (" + "; ".join(fails) + ")"))
	var until := Time.get_ticks_msec() + 60000
	while who == "host" and not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() < until:
		await _wait(0.5)
	main.quit_quietly()


## The four in STAND's order, by where they stand, once their lights are on.
func _cars(home: Vector3) -> Array:
	var out: Array = []
	for spec in STAND:
		for v in get_tree().get_nodes_in_group("vehicles"):
			var off: Vector3 = v.global_position - home - Vector3(6.0 + spec[1], 0, OUT)
			if v.def_id == spec[0] and Vector2(off.x, off.z).length() < 1.0 and v.lights_on and v.lights_look != null:
				out.append(v)
				break
	return out


## [[lamp's part or "", is its beam bright], ...] of a car.
func _bright(v: Node) -> Array:
	var d := CarLights.data()
	return v.lights_look.cones.map(func(c: Array) -> Array:
		var mesh: CylinderMesh = c[0].mesh
		var strength = c[0].material_override.get_shader_parameter("strength")
		return [c[1], c[0].is_visible_in_tree() and strength != null and float(strength) > 0.01
				and is_equal_approx(mesh.height, float(d.get("cone_length", 9.0))) and is_equal_approx(mesh.top_radius, float(d.get("cone_radius", 1.6)))])


func _words(cars: Array, all: Array) -> String:
	var w := PackedStringArray()
	for i in cars.size():
		w.append("%s %s" % [cars[i].def_id, ", ".join(all[i].map(func(b: Array) -> String: return "%s %s" % [b[0] if b[0] != "" else "lamp", "bright" if b[1] else "dark"]))])
	return "; ".join(w)


func _shoot(home: Vector3, name: String) -> void:
	if DisplayServer.get_name() == "headless" or not "--beams-shots" in OS.get_cmdline_user_args():
		return
	var cam := Camera3D.new()
	cam.fov = 60.0
	main.add_child(cam)
	main.local_player().visible = false
	cam.look_at_from_position(home + Vector3(1.0, 2.4, 14.5), home + Vector3(10.5, 0.5, 5.0), Vector3.UP)
	cam.current = true
	await _wait(1.0)
	await RenderingServer.frame_post_draw
	var dir := ProjectSettings.globalize_path("res://").path_join(".test/beams")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir.path_join(name + ("_own" if "own" in broken else "") + ".png"))
	cam.queue_free()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
