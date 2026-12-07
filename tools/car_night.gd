extends Node
## Check: cars at night and in rain (core/car_lights.gd, mods/base/looks/car_lights.json; Windows 124,
## pool P61). Host only; headless is enough for the checks (they read what is set, not what is
## drawn), windowed with --carnight-shots it also takes pictures of every kind of car:
##     -- --host --carnight [--carnight-break] [--carnight-shots] --port=N
## Ends CARNIGHT: PASS or FAIL. The sweep runs it (tools/sweep.json, "carnight").
## Each kind of road vehicle is set down on the spawn's street, the game at its wheel and held
## still by the check (frozen; the check moves it), then:
##   N1 every kind with headlights has its CarLights and a cone for each headlamp
##   N2 at 13:00 dry: lights off, the cones hidden, the tail lights dark
##   N3 at 23:00 clear: the cones shown at "cone_clear", the tail lights at "tail_power"
##   N4 braking: carried at 15 m/s and slowed at 8 m/s each second, the brake lights come on at
##      "brake_power" (day too); held at a steady speed they are off
##   N5 in a storm (soaked): the cones thicker than on a clear night by the rain's share, the
##      paint glossy (its roughness at the soaked number or below); dry again, the paint as it was
## --carnight-break: the brake lights never come on and the paint stays matt: N4, N5 must FAIL.
## Pictures (with --carnight-shots, windowed): .test/carnight/<kind>_<night|storm>_<front|rear>.png, and
## <kind>_storm_side.png (the beams across the picture); the storm's rear is taken braking.

const Weather := preload("res://core/weather.gd")
const CarLights := preload("res://core/car_lights.gd")
const KINDS := ["sedan", "van", "pickup", "police_car", "police_van", "ambulance", "fire_engine", "army_truck", "motorcycle", "dirtbike"]

var main: Node
var failed := 0
var breaking := false
var shots := false
var car: RigidBody3D
var _move_speed := 0.0
var _move_slow := 0.0
var _home := Vector3.ZERO
var _base: Transform3D
var cam: Camera3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	breaking = "--carnight-break" in args
	shots = "--carnight-shots" in args and DisplayServer.get_name() != "headless"
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:day_length", 0.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	_at(13.0)
	_hold("clear")
	await _wait(1.0)
	var s: Array = main.map.get("spawn", [0, 1, 6])
	_home = main.ground(Vector3(float(s[0]), 1.0, float(s[2])))
	var d := CarLights.data()

	var n1: Array = []
	var n2: Array = []
	var n3: Array = []
	var n4: Array = []
	var n5: Array = []
	var ok := [true, true, true, true, true]
	for kind in KINDS:
		_at(13.0)
		_hold("clear")
		car = main.spawn_entity({"id": "base:" + kind, "xform": Transform3D(Basis(), _home + Vector3(6.0, 0.6, 0)), "transient": true})
		if car == null:
			n1.append("%s not made" % kind)
			ok[0] = false
			continue
		car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		car.freeze = true
		car.autopilot = true
		_base = car.global_transform
		await _wait(0.5)
		var cl = car.get("lights_look")
		var fig = car.get("figure")
		var lamps := 0
		if fig != null:
			for p in ["headlight_l", "headlight_r"]:
				if fig.parts.has(p):
					lamps += 1
		if cl == null:
			n1.append("%s none" % kind)
			ok[0] = false
			car.queue_free()
			continue
		var cones: int = cl.cones.size()
		n1.append("%s %d cones (%d lamps), %d tail" % [kind, cones, lamps, cl.tail_mats.size()])
		ok[0] = ok[0] and cones >= 1 and (lamps == 0 or cones == lamps)
		if breaking:
			cl.break_brakes = true
			cl._wet_roles.clear()
		# N2: day
		var any_cone := false
		for c in cl.cones:
			any_cone = any_cone or (c[0] as Node3D).visible
		n2.append("%s lit %s cone %s tail %.1f" % [kind, car.lights_on, any_cone, cl.tail_glow])
		ok[1] = ok[1] and not car.lights_on and not any_cone and cl.tail_glow == 0.0
		# N4: braking, by day
		var steady: bool = await _drive(15.0, 0.0, 1.0)
		var braked: bool = await _drive(15.0, 8.0, 1.2)
		var brake_glow: float = cl.tail_glow
		n4.append("%s steady %s braking %s (%.1f)" % [kind, steady, braked, brake_glow])
		ok[3] = ok[3] and not steady and braked and absf(brake_glow - float(d.get("brake_power", 6.0))) < 0.01
		car.global_transform = _base
		# N3: night, clear
		_at(23.0)
		await _wait(0.6)
		var shown := 0
		for c in cl.cones:
			shown += 1 if (c[0] as Node3D).visible else 0
		var clear_strength: float = cl.cone_strength
		n3.append("%s lit %s, %d cones at %.3f, tail %.1f" % [kind, car.lights_on, shown, clear_strength, cl.tail_glow])
		ok[2] = ok[2] and car.lights_on and shown == cones and absf(clear_strength - float(d.get("cone_clear", 0.04))) < 0.005 \
			and absf(cl.tail_glow - float(d.get("tail_power", 1.6))) < 0.01
		if shots:
			await _shoot(kind + "_night_front", 1.0)
			await _shoot(kind + "_night_rear", -1.0)
		# N5: storm
		_hold("storm")
		await _wait(1.2)
		var wet := float(Weather.now().get("wet", 0.0))
		var storm_strength: float = cl.cone_strength
		var rough: float = cl.paint_rough()
		var soaked: float = float((d.get("wet_roles", {}) as Dictionary).get("paint", 0.08))
		var has_paint: bool = fig != null and fig.roles.has("paint")
		if shots:
			await _shoot(kind + "_storm_front", 1.0)
			await _shoot(kind + "_storm_side", 0.0)
			car.global_transform = _base
			await _drive(12.0, 8.0, 0.9, false)
			await _shoot(kind + "_storm_rear", -1.0)
			car.global_transform = _base
		_hold("clear")
		_at(13.0)
		await _wait(0.8)
		var dry_rough: float = cl.paint_rough()
		var own := 1.0
		if has_paint:
			var paint_mat: ShaderMaterial = fig.roles["paint"]
			for k in cl._wet_roles:
				if k == paint_mat:
					own = cl._wet_roles[k][0]
		n5.append("%s wet %.2f, cones %.3f (clear %.3f), paint %.2f soaked, %.2f dry" % [kind, wet, storm_strength, clear_strength, rough, dry_rough])
		ok[4] = ok[4] and wet > 0.9 and storm_strength > clear_strength + float(d.get("cone_rain", 0.05)) * 0.5 \
			and (not has_paint or (rough >= 0.0 and rough <= soaked + 0.001 and absf(dry_rough - own) < 0.01))
		car.queue_free()
		car = null
		await _wait(0.2)

	_check("N1 every kind has its lights' look and a cone for each headlamp: " + "; ".join(n1), ok[0])
	_check("N2 at 13:00 dry, lights off, no cones, tail lights dark: " + "; ".join(n2), ok[1])
	_check("N3 at 23:00 clear, the cones at cone_clear and the tail lights at tail_power: " + "; ".join(n3), ok[2])
	_check("N4 brake lights while slowing, not at a steady speed: " + "; ".join(n4), ok[3])
	_check("N5 in a storm the cones thicker and the paint glossy, dry again as it was: " + "; ".join(n5), ok[4])
	print("CARNIGHT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


## Carries the frozen car along its nose at `speed`, slowing by `slow` m/s each second, for `secs`:
## true if its brake lights were on at the end (or, with `ask` false, nothing is read).
func _drive(speed: float, slow: float, secs: float, ask := true) -> bool:
	_move_speed = speed
	_move_slow = slow
	var t := 0.0
	var seen := false
	while t < secs:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		_move_speed = maxf(_move_speed - _move_slow * dt, 0.0)
		car.global_position += car.global_basis.z * _move_speed * dt
		if ask and t > secs * 0.6:
			seen = car.lights_look.braking
	_move_speed = 0.0
	return seen


func _shoot(name: String, side: float) -> void:
	if cam == null:
		cam = Camera3D.new()
		cam.fov = 55.0
		main.add_child(cam)
	var me: Node3D = main.local_player()
	me.visible = false
	var c: Vector3 = car.global_position
	var fwd: Vector3 = car.global_basis.z
	var right: Vector3 = car.global_basis.x
	var from := c + fwd * 5.0 + right * 8.0 + Vector3.UP * 2.2       # front: three quarters, out of the beams
	if side < 0.0:
		from = c - fwd * 7.0 + right * 3.5 + Vector3.UP * 1.8          # rear
	elif side == 0.0:
		from = c + fwd * 4.0 + right * 11.0 + Vector3.UP * 1.6         # side: the beams across the picture
	cam.look_at_from_position(from, c + Vector3.UP * 0.6, Vector3.UP)
	cam.current = true
	await _wait(0.4)
	await RenderingServer.frame_post_draw
	var dir := ProjectSettings.globalize_path("res://").path_join(".test/carnight")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir.path_join(name + ".png"))
	print("SHOT ", name)


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _hold(state: String) -> void:
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(state))


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(label: String, good: bool) -> void:
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])
