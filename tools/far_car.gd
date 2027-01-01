extends Node
## Check (item 799): a standing car seen from far off is one plain mesh (core/far_car.gd), and goes
## back to its whole model the moment it is driven, hurt or lit.
##     -- --port=24641 --host --farcar          (headless; ends FARCAR: PASS or FAIL)
## FC1: parked cars stand and take their far mesh: one surface, with corners, beginning at FROM, and
##      every part it stands for ending at FROM. Prints the draws a far car saves (parts' surfaces,
##      shadow pass left out, against one).
## FC2: its lights on: the far mesh goes and the parts are drawn at every distance; off: it comes back.
## FC3: somebody at the wheel (the host's own player): it goes; gone again: it comes back.
## FC4: pushed along: it goes while it moves.
## FC5: hurt: it goes, and does not come back.
## FC6 (NAM-93; before FC5): driven by the game and moving, it keeps its far mesh; its lamps, its siren or a player
##      aboard bring the whole car back. --farcar-break=parked (core/far_car.gd): FC6 must FAIL.
## FC7: every kind of car, van and truck there has a far mesh, and cars of one kind and paint share one.
##      --farcar-break=own (each car makes its own): FC7 must FAIL.
## FC8: a car that has lost a part for good while it wore its far mesh still goes back to its whole model, and to the
##      far mesh again. --farcar-break=gone (the part is not asked after first): FC8 must FAIL.
## FC9 (Windows 873): no outside part of a car is cut at a distance (its figure's "near") where it is still CUT_PX across on a
##      1080-line screen: a sedan's bumpers, cut at 110 m, came on 13 pixels wide on a car already there.
##      --farcar-break=bumpers (this tool): the bumpers' cut read as 110 m again, as the files had it. FC9 must FAIL.
## Pictures: -- --host --farcar --farcar-look (in a window): every kind that has a far mesh stood in two rows and seen
##      from 63 m or more through a long lens, .test/farcar/far.png (as drawn) and whole.png (the parts, as from near).
##      --farcar-look=bumpers (in a window, with --uncapped): twelve sedans and pickups with their lamps on, 130 m off, by day and
##      at 23:00, with the bumpers cut at 110 m as before (before_*.png) and as the files have it now (after_*.png), each in the
##      play camera's 70 degrees and through a long lens; the frame time and the draws of each are printed.
## Guest: host  -- --host --farcar=host  and  -- --join=127.0.0.1 --farcar. The guest runs FC1 to FC4 on its
## own copies; for FC5 the host hurts every standing car once the guest has been in HURT_AFTER seconds,
## and the guest's far mesh must go when the shared health arrives.
## --farcar-break=keep (core/far_car.gd): the far mesh is kept whatever happens: FC2 to FC5 must FAIL.
## --farcar-break=nohurt: the host never hurts the car (FC5 must FAIL, on the host and the guest:
## a car at full health is no proof that hurt drops the far mesh).
## FC1 holds every standing sedan to it: all of them must take the far mesh, not half.

const FarCar := preload("res://core/far_car.gd")

const HURT_AFTER := 25.0         # guest: seconds after it joins that the host hurts every standing car
const SETTLE := 10.0             # FC1: seconds every standing sedan is given to take its far mesh
const CUT_PX := 5.0              # FC9: a part smaller than this may go (at the play camera's 70 degrees)
static var NO_HURT := "--farcar-break=nohurt" in OS.get_cmdline_user_args()

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if OS.get_cmdline_user_args().has("--farcar=host"):
		await _host_for_guest()
		return
	if multiplayer.is_server():
		Rules.set_value("base:traffic", 0)
	await _wait(4.0)
	if "--farcar-look" in OS.get_cmdline_user_args():
		await _look()
	if "--farcar-look=bumpers" in OS.get_cmdline_user_args():
		await _look_bumpers()
		return
	var cars: Array = []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("far_car") != null and v.driver_id == 0 and not v.autopilot:
			cars.append(v)
	if cars.size() < 2:
		_end("FC1 only %d standing cars with a far mesh to try" % cars.size())
		return
	# (Codex, run 3: half was enough before. Every one must take it, given up to SETTLE seconds to stand.)
	var settle := Time.get_ticks_msec() + int(SETTLE * 1000.0)
	while Time.get_ticks_msec() < settle and cars.any(func(v): return not v.far_car.on):
		await get_tree().process_frame
	var on := 0
	var surfaces := 0
	var bad := ""
	for v in cars:
		var f = v.far_car
		if not f.on:
			print("FARCAR FC1: %s at %s did not take its far mesh (spoilt %s, lights %s)" % [v.name, v.global_position.round(), f.spoilt, v.lights_on])
			continue
		on += 1
		var mesh: Mesh = f.far.mesh
		if mesh.get_surface_count() != 1 or mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size() < 24 or f.far.visibility_range_begin != FarCar.FROM:
			bad = "%s far mesh %d surfaces" % [v.name, mesh.get_surface_count()]
		for e in f.parts:
			var g: GeometryInstance3D = e[0]
			if g.visibility_range_end <= 0.0 or g.visibility_range_end > FarCar.FROM:
				bad = "%s part %s ends at %.0f" % [v.name, g.name, g.visibility_range_end]
			if g is MeshInstance3D and g.mesh:
				surfaces += g.mesh.get_surface_count()
	print("FARCAR FC1: %d of %d standing cars far; their parts are %d surfaces, %.1f a car, drawn past %.0f m as one" % [on, cars.size(), surfaces, float(surfaces) / maxf(on, 1), FarCar.FROM])
	if on < cars.size() or bad != "":
		failed.append("FC1 %d of %d far %s" % [on, cars.size(), bad])
	_cuts(cars)
	var car = null
	for v in cars:
		if v.far_car.on:
			car = v
			break
	if car == null:
		_end("FC1 no car took its far mesh")
		return
	# FC2: lit
	await _hold(car, "lights_on", true, 0.3)      # (held each frame: the host puts a parked car's lamps out itself)
	_expect("FC2 lights on", car, false)
	car.lights_on = false
	await _wait(1.6)
	_expect("FC2 lights off again", car, true)
	# FC3: driven
	await _hold(car, "driver_id", multiplayer.get_unique_id(), 0.3)
	_expect("FC3 at the wheel", car, false)
	car.driver_id = 0
	await _wait(1.6)
	_expect("FC3 left again", car, true)
	# FC4: moved
	for i in 10:
		car.global_position += Vector3(0.0, 0.0, 0.05)
		await get_tree().process_frame
	_expect("FC4 moving", car, false)
	await _wait(2.0)
	# FC6: driven by the game (held each frame, as a guest's copy sees the shared values)
	await _wait(1.6)
	await _cruise(car, {})
	_expect("FC6 the game drives it along", car, true)
	await _cruise(car, {"lights_on": true})
	_expect("FC6 the same with its lamps on", car, false)
	await _cruise(car, {})
	_expect("FC6 lamps off", car, true)
	await _cruise(car, {"siren": true})
	_expect("FC6 the same with a siren", car, false)
	var seats: Array = car.riders.duplicate()
	if not seats.is_empty():
		var full := seats.duplicate()
		full[0] = multiplayer.get_unique_id()
		await _cruise(car, {"riders": full})
		_expect("FC6 the same with a player aboard", car, false)
		car.riders = seats
	car.siren = false
	car.lights_on = false
	car.autopilot = false
	await _wait(2.0)
	# FC8: one of its parts knocked off and gone while it wears its far mesh, then lit
	var loser = null
	for v in cars:
		if v != car and v.far_car.on:
			loser = v
			break
	if loser == null:
		failed.append("FC8 no second car wears its far mesh")
	else:
		var gone: Array = loser.far_car.parts.filter(func(e): return is_instance_valid(e[0]) and e[0].get_child_count() == 0)
		if gone.is_empty():
			failed.append("FC8 it has no part to lose")
		else:
			print("FARCAR FC8: %s loses its part %s" % [loser.name, gone[0][0].name])
			gone[0][0].queue_free()
			await _wait(0.2)
			await _hold(loser, "lights_on", true, 0.3)
			_expect("FC8 a part gone, lights on", loser, false)
			loser.lights_on = false
			await _wait(1.6)
			_expect("FC8 lights off again", loser, true)
	# FC7
	var kinds := {}
	var shared := {}
	for v in cars:
		if v.far_car.far:
			kinds[v.def_id if v.get("def_id") else str(v.def.get("name", v.name))] = true
			shared[v.far_car.far.mesh] = true
	print("FARCAR FC7: %d cars of %d kinds share %d meshes; %d were made" % [cars.size(), kinds.size(), shared.size(), FarCar.made])
	if shared.size() >= cars.size() or shared.size() > FarCar.made:
		failed.append("FC7 %d cars have %d meshes: none is shared" % [cars.size(), shared.size()])
	# FC5: hurt (a guest waits for the host's hurt to arrive, in the shared health)
	if multiplayer.is_server():
		if not NO_HURT:
			car.hurt(20.0, 0, {})
		await _wait(0.3)
	else:
		var t := Time.get_ticks_msec() + int(HURT_AFTER * 1000.0 + 15000.0)
		while car.health >= car.full_health and Time.get_ticks_msec() < t:
			await get_tree().process_frame
		await _wait(0.3)
		print("FARCAR guest: the host's hurt arrived: health %.0f of %.0f" % [car.health, car.full_health])
	# (Codex, run 3: a car still at full health with its whole model passed. The hurt must be real,
	# and the far mesh must be given up for good because of it, not because the car moved.)
	if car.health >= car.full_health or not car.far_car.spoilt:
		failed.append("FC5 no real hurt: health %.0f of %.0f, spoilt %s" % [car.health, car.full_health, car.far_car.spoilt])
	_expect("FC5 hurt", car, false)
	await _wait(2.0)
	_expect("FC5 still hurt later", car, false)
	_end("")


## FC9: each part's own cut (what its file says, kept by core/far_car.gd) against its size there. Parts cut nearer than
## FROM are a cab's inside.
func _cuts(cars: Array) -> void:
	var kinds: Dictionary = {}
	var biggest := 0.0
	var which := "none"
	for v in cars:
		for e in v.far_car.parts:
			var g: GeometryInstance3D = e[0]
			var cut := float(e[1])
			if "--farcar-break=bumpers" in OS.get_cmdline_user_args() and str(g.name).begins_with("bumper"):
				cut = 110.0
			if cut < FarCar.FROM:       # (0: never cut)
				continue
			var px := (g.global_transform * g.get_aabb()).size.length() / cut * 1080.0 / (2.0 * tan(deg_to_rad(35.0)))
			if px > biggest:
				biggest = px
				which = "%s %s at %.0f m" % [v.def_id, g.name, cut]
		kinds[v.def_id] = true
	print("FARCAR FC9: %d kinds (%s); the biggest part when it is cut: %.1f pixels (%s)" % [kinds.size(), ", ".join(kinds.keys()), biggest, which])
	if kinds.is_empty() or biggest >= CUT_PX:
		failed.append("FC9 %s is cut while %.1f pixels across (under %.0f)" % [which, biggest, CUT_PX])


func _look() -> void:
	Rules.set_value("base:time_of_day", 13.0)
	var base: Vector3 = main.local_player().global_position
	var stood: Array = []
	var all: Dictionary = Mods.data("vehicles")
	for id: String in all:
		if bool(all[id].get("far_plain", false)):
			var n := stood.size()
			stood.append(main.spawn_entity({"id": id, "xform": Transform3D(Basis(Vector3.UP, 0.9), base + Vector3(-22.0 + 6.4 * (n % 8), 60.6 + 7.0 * (n / 8), 0)), "color": ["#b03a2e", "#2e6da4", "#d8d2c0", "#3d7a4a"][n % 4]}))
			var car: Node3D = stood[-1]
			car.global_position = base + Vector3(-22.0 + 6.4 * (n % 8), 60.5, -7.0 * (n / 8))
			car.set("freeze", true)
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 26.0
	cam.look_at_from_position(base + Vector3(0, 74.0, 64.5), base + Vector3(0, 61.0, -3.0))
	cam.current = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/farcar"))
	await _wait(4.0)
	for how in ["far", "whole"]:
		if how == "whole":
			for v in stood:
				v.far_car.spoilt = true
			await _wait(1.0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/farcar/%s.png" % how))
	print("FARCAR look: %d kinds, %d far meshes made" % [stood.size(), FarCar.made])
	_end("")


func _look_bumpers() -> void:
	var base: Vector3 = main.local_player().global_position
	var bumpers: Array = []
	for n in 12:
		var id: String = ["base:sedan", "base:pickup"][n % 2]
		var at := base + Vector3(-16.5 + 6.0 * (n % 6), 60.5 + 5.0 * (n / 6), -130.0)
		var car: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(Vector3.UP, 0.5), at), "color": ["#b03a2e", "#2e6da4", "#d8d2c0"][n % 3]})
		car.set("freeze", true)
		car.global_position = at
		car.lights_on = true
		car.far_car.spoilt = true      # (drawn whole, as a car with its lamps on is)
		for part: String in ["bumper_f", "bumper_r"]:
			bumpers.append(car.figure.parts[part])
	var now: float = bumpers[0].visibility_range_end
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/farcar"))
	for hour: float in [13.0, 23.0]:
		Rules.set_value("base:time_of_day", hour)
		for how in ["before", "after"]:
			for b: GeometryInstance3D in bumpers:
				b.visibility_range_end = 110.0 if how == "before" else now
			for lens: float in [70.0, 14.0]:
				cam.fov = lens
				cam.look_at_from_position(base + Vector3(0, 66.0, 0), base + Vector3(0, 63.0, -130.0))
				await _wait(3.0)
				var draws := 0.0
				var began := Time.get_ticks_usec()
				var frames := 0
				while Time.get_ticks_usec() - began < 2000000:
					await get_tree().process_frame
					frames += 1
					draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
				print("FARCAR bumpers %s at %.0f:00, %.0f degrees: %.2f ms a frame, %.0f draws" % [how, hour, lens, (Time.get_ticks_usec() - began) / 1000.0 / frames, draws / frames])
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/farcar/%s_%02.0f_%.0f.png" % [how, hour, lens]))
	_end("")


func _host_for_guest() -> void:
	Rules.set_value("base:traffic", 0)
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	if main.players.get_child_count() < 2:
		print("FARCAR host: FAIL (no guest)")
		main.quit_quietly()
		return
	await _wait(HURT_AFTER)
	var hurt := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("figure") != null and v.driver_id == 0 and not v.autopilot:      # (a headless host makes no far meshes of its own)
			if not NO_HURT:
				v.hurt(20.0, 0, {})
				hurt += 1
	print("FARCAR host: hurt %d standing cars" % hurt)
	waited = 0.0
	while main.players.get_child_count() >= 2 and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	print("FARCAR host: %s" % ("done (the guest judges)" if waited < 120.0 else "FAIL (the guest never left)"))
	main.quit_quietly()


func _expect(what: String, car: Node, far_on: bool) -> void:
	var f = car.far_car
	var whole := true
	for e in f.parts:
		if is_instance_valid(e[0]) and (e[0] as GeometryInstance3D).visibility_range_end != float(e[1]):
			whole = false
	var ok: bool = f.on == far_on and (f.far.visible == far_on) and (whole != far_on)
	print("FARCAR %s: far %s, parts whole %s: %s" % [what, f.on, whole, "ok" if ok else "WRONG"])
	if not ok:
		failed.append(what)


## Sets `prop` just before every frame's _process for `secs`, so whatever the host does in between, the
## car's own look sees it as a guest's copy would, from the shared value.
func _hold(car: Node, prop: String, value, secs: float) -> void:
	var t := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < t:
		await get_tree().process_frame
		car.set(prop, value)


## The car driven along by the game for a third of a second, with these values shared too.
func _cruise(car: Node, more: Dictionary) -> void:
	var t := Time.get_ticks_msec() + 300
	while Time.get_ticks_msec() < t:
		await get_tree().process_frame
		car.driver_id = 0
		car.siren = false
		car.lights_on = false
		car.autopilot = true
		for k in more:
			car.set(k, more[k])
		car.global_position += Vector3(0.0, 0.0, 0.05)


func _wait(secs: float) -> void:
	var t := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < t:
		await get_tree().process_frame


func _end(why: String) -> void:
	if why != "":
		failed.append(why)
	print("FARCAR: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()
