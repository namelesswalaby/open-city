extends Node
## Check: inside the metro and the train (pool P84; DEVLOG Windows 135; the pictures: --ridelook,
## tools/ride_look.gd). On the region, host only, headless is enough (it reads what is set):
##     -- --map=base:region --host --ridecheck --port=24611 [--ridecheck-break=lights|under|glass]
## A real car of the Ditch Line's kind (core/trains.gd's _make_car, its model) is stood on the track in
## the tunnel and in the open. Ends RIDECHECK: PASS or FAIL.
##   R1 lit inside   the model's lamp strips glow (the car file's inside_lights roles) and the car has
##                   its lights inside it, within its body, each reaching the floor (range over the
##                   height): before, its lamps were dark and the inside at night was lit by the moon
##   R2 the tunnel   stood in the box under the land, every mesh of the car is on core/lines.gd's
##                   UNDER_LAYER and the sun and the moon leave it out (their cull masks); stood in the
##                   open, the sun lights it again (it was sunlit under the town at noon)
##   R3 the glass    the car's glass as drawn is dark (luminance under 0.3) and see-through (alpha
##                   under 0.5): the old pale glass (luminance 0.62), lit by the car's lamps like
##                   paint, was a flat grey sheet over the dark tunnel and the night
##   R4 the night    (item 217) at night a car running in the open dims to its file's "night", warm and
##                   low (under 45% of the full light, under half the glow), standing comes up to the
##                   night's "station", and under the land is lit in full again
## --ridecheck-break=lights: no glow, no lights (R1 must FAIL); =under: never put on the layer (R2);
## =glass: the old glass colour (R3); =night: it never dims (R4).

const RideLights := preload("res://core/ride_lights.gd")
const Lines := preload("res://core/lines.gd")
const Look := preload("res://core/look.gd")
const TUNNEL := ["ditch_line", 82]
const OPEN := ["ditch_line", 30]

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	var brk := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ridecheck-break="):
			brk = arg.get_slice("=", 1)
	RideLights.break_lights = brk == "lights"
	RideLights.break_under = brk == "under"
	RideLights.break_night = brk == "night"
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	while main.trains.lines == null and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().physics_frame
	var trains: Node = main.trains
	if trains.lines == null or not trains.lines.ride_of.has(TUNNEL[0]):
		_check("R0 the region's Ditch Line is read", false)
		_end()
		return
	var ride: String = trains.lines.ride_of[TUNNEL[0]]
	var car: Dictionary = (trains.circuits[ride]["car"] as Dictionary).duplicate(true)
	if brk == "glass":
		car["glass_color"] = "#86a9bb40"
	var body: AnimatableBody3D = trains._make_car(car, false, false)
	body.name = "RideCheckCar"
	main.add_child(body)
	var rl: Node3D = body.get_node_or_null("RideLights")

	# R1
	var glowing := 0
	var lamps := 0
	for mi: Node in body.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var src := mesh.surface_get_material(i)
			if src != null and str(src.resource_name) == "lamp":
				lamps += 1
				var over := (mi as MeshInstance3D).get_surface_override_material(i) as ShaderMaterial
				if over != null and Look.is_glowing(over):
					glowing += 1
	var inside: AABB = body.get_meta("inside", AABB())
	var lights_ok := 0
	var lights: Array = rl.lights if rl != null else []
	for o: OmniLight3D in lights:
		var reach_floor := o.omni_range > o.position.y - float(car["floor"])
		if inside.grow(0.01).has_point(o.position) and reach_floor and o.light_energy > 0.0:
			lights_ok += 1
	_check("R1 lit inside: %d of %d lamp surfaces glow; %d lights inside the car reaching its floor (of %d)" % [glowing, lamps, lights_ok, lights.size()],
		lamps > 0 and glowing == lamps and lights_ok >= 2 and lights_ok == lights.size())

	# R2
	var sun: DirectionalLight3D = main.sun
	var moon: DirectionalLight3D = main.get("moon")
	await _stand(trains, ride, body, TUNNEL)
	var r2_under := _layers(body, sun, moon)
	await _stand(trains, ride, body, OPEN)
	var r2_open := _layers(body, sun, moon)
	_check("R2 the tunnel: under the land %d meshes, %d on the under layer, %d the sun or moon light; in the open %d sunlit (of %d)" % [
		r2_under[0], r2_under[1], r2_under[2], r2_open[3], r2_open[0]],
		r2_under[0] > 0 and r2_under[1] == r2_under[0] and r2_under[2] == 0 and r2_open[3] == r2_open[0])

	# R4 (item 217): at night, running in the open, dim and warm; standing (at a station), brighter; under the land, in full
	if rl != null and not rl.full.is_empty():
		RideLights.night_test = 1
		var pt0: Vector3 = trains.lines.list[str(OPEN[0])]["run"][int(OPEN[1])]
		var along0: float = trains.lines.nearest(ride, pt0.x, pt0.z)["along"]
		for i in 150:                  # 2.5 s, running at 12 m/s
			var a := along0 + i * 0.2
			var qf: Vector3 = trains.track_point(ride, "out", a + 6.0)
			var qb: Vector3 = trains.track_point(ride, "out", a - 6.0)
			body.global_transform = Transform3D(Basis.looking_at((qf - qb).normalized(), Vector3.UP), (qf + qb) / 2.0)
			await get_tree().physics_frame
		var run_now: Dictionary = rl.now.duplicate()
		var run_under: bool = rl.under
		for i in 150:                  # 2.5 s standing
			await get_tree().physics_frame
		var st_now: Dictionary = rl.now.duplicate()
		await _stand(trains, ride, body, TUNNEL)
		for i in 200:
			await get_tree().physics_frame
		var tun_now: Dictionary = rl.now.duplicate()
		RideLights.night_test = -1
		var fe := float(rl.full["energy"])
		var fg := float(rl.full["glow_power"])
		var warm: Color = run_now["color"]
		_check("R4 the night: running in the open, light %.2f and glow %.2f of the full %.2f and %.2f, colour r %.2f b %.2f; standing %.2f and %.2f; under the land %.2f and %.2f" % [
			run_now["energy"], run_now["glow_power"], fe, fg, warm.r, warm.b, st_now["energy"], st_now["glow_power"], tun_now["energy"], tun_now["glow_power"]],
			not run_under and float(run_now["energy"]) < fe * 0.45 and float(run_now["glow_power"]) < fg * 0.5 and float(run_now["energy"]) > 0.0
			and float(run_now["glow_power"]) > 0.0 and warm.r - warm.b > 0.2
			and float(st_now["energy"]) > float(run_now["energy"]) + 0.15 and float(st_now["glow_power"]) > float(run_now["glow_power"]) + 0.2
			and float(tun_now["energy"]) > fe * 0.9 and float(tun_now["glow_power"]) > fg * 0.9)

	# R3
	var glass_l := -1.0
	var glass_a := -1.0
	for mi: Node in body.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var src := mesh.surface_get_material(i)
			if src != null and str(src.resource_name) == "glass":
				var over := (mi as MeshInstance3D).get_surface_override_material(i) as ShaderMaterial
				if over != null:
					var c: Color = Look.color_of(over)
					glass_l = maxf(glass_l, 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b)
					glass_a = maxf(glass_a, c.a)
	_check("R3 the glass: luminance %.2f (want under 0.3), alpha %.2f (want over 0 and under 0.5)" % [glass_l, glass_a],
		glass_l >= 0.0 and glass_l < 0.3 and glass_a > 0.0 and glass_a < 0.5)
	body.queue_free()
	_end()


func _stand(trains: Node, ride: String, body: Node3D, where: Array) -> void:
	var pt: Vector3 = trains.lines.list[str(where[0])]["run"][int(where[1])]
	var along: float = trains.lines.nearest(ride, pt.x, pt.z)["along"]
	var pf: Vector3 = trains.track_point(ride, "out", along + 6.0)
	var pb: Vector3 = trains.track_point(ride, "out", along - 6.0)
	body.global_transform = Transform3D(Basis.looking_at((pf - pb).normalized(), Vector3.UP), (pf + pb) / 2.0)
	for i in 30:                       # (it asks every 0.25 s)
		await get_tree().physics_frame


## [meshes, on the under layer, lit by the sun or the moon, lit by the sun]
func _layers(body: Node3D, sun: DirectionalLight3D, moon: DirectionalLight3D) -> Array:
	var out := [0, 0, 0, 0]
	for mi: Node in body.find_children("*", "MeshInstance3D", true, false):
		var l: int = (mi as VisualInstance3D).layers
		out[0] += 1
		if l == Lines.UNDER_LAYER:
			out[1] += 1
		if (l & sun.light_cull_mask) != 0 or (moon != null and (l & moon.light_cull_mask) != 0):
			out[2] += 1
		if (l & sun.light_cull_mask) != 0:
			out[3] += 1
	return out


func _check(label: String, good: bool) -> void:
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])


func _end() -> void:
	print("RIDECHECK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.get_tree().quit(0 if failed == 0 else 1)
