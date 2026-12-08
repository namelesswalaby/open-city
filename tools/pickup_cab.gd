extends Node
## Check (the PC's item 281): the pickup's cab has an inside, drawn only up close, and its own
## big steering wheel that gives way to the driver's.
##     -- --port=24601 --host --pickupcab
##     --pickupcab-break=near     the figure file's "near" taken away: P2 must FAIL
##     --pickupcab-break=driver   the pickup's driver is the cars' small-wheeled one: P4 must FAIL
## A pickup stands still on open ground near the spawn, nobody at its wheel.
##   P1  its body has a "cab" part (the inside: art/pickup.py, build_cab) of 1500 triangles or more,
##       and a "steering_wheel" part, shown while nobody drives
##   P2  both are drawn only within 30 m and cast no shadow (the figure's "near"): a pickup
##       further off costs what it did before
##   P3  the driver's eyes (the seat view, V while driving) are inside the cab part's box, under
##       its top (the headliner) and over the dash
##   P4  with the game at the wheel: the driver model has a wheel 0.36 m across or more (the
##       truck's, art/driver.py "driver_truck"), and the body's own wheel is hidden; with nobody
##       there again, it shows
##   P5  the cluster's needles and ticks glow with the lamps (the vehicle file's "cabin_lights")
## Ends PICKUPCAB: PASS or PICKUPCAB: FAIL (n).

var main: Node
var failed := 0
var said := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var args := OS.get_cmdline_user_args()
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if "--pickupcab-break=near" in args:
		(Mods.data("figures")["base:pickup"] as Dictionary).erase("near")
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var p := me.global_position + Vector3(14, 0, 0)
	var car: Node3D = main.spawn_entity({"id": "base:pickup", "xform": Transform3D(Basis(), Vector3(p.x, main.city.stand_on(p) + 1.0, p.z)), "transient": true})
	await _wait(2.0)
	car.freeze = true
	var fig: Node3D = car.figure
	var cab := fig.parts.get("cab") as MeshInstance3D if fig else null
	var wheel := fig.parts.get("steering_wheel") as MeshInstance3D if fig else null

	# P1
	var tris := 0
	var box := AABB()
	if cab:
		tris = cab.mesh.get_faces().size() / 3
		box = cab.mesh.get_aabb()
	_say(cab != null and tris >= 1500 and wheel != null and wheel.is_visible_in_tree(), "P1 the body has a cab inside (%d triangles, box %s) and its own steering wheel (%s, shown %s)" % [tris, box, wheel != null, wheel.is_visible_in_tree() if wheel else false])

	# P2
	var near_ok := cab != null and wheel != null
	var seen := []
	for g: GeometryInstance3D in [cab, wheel]:
		if g == null:
			continue
		seen.append("%s to %.0f m, shadow %d" % [g.name, g.visibility_range_end, g.cast_shadow])
		near_ok = near_ok and is_equal_approx(g.visibility_range_end, 30.0) and g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_say(near_ok, "P2 drawn only up close: %s" % ", ".join(seen))

	# P3: the eyes, in the cab part's own space.
	var eye_ok := false
	var eye := Vector3.ZERO
	if cab:
		eye = cab.global_transform.affine_inverse() * car.to_global(car.eye_point())
		eye_ok = box.has_point(eye) and eye.y < box.end.y - 0.08 and eye.y > box.position.y + 0.5
	_say(eye_ok, "P3 the driver's eyes at %s in the cab's box %s" % [eye, box])

	# P4
	if "--pickupcab-break=driver" in args:
		car.get("_driver_def")["model"] = "models/driver.glb"
	car.autopilot = true
	await _wait(0.5)
	var ws: Dictionary = car.wheel_seen()
	var across := 0.0
	var wp: Node3D = car.get("_wheel_part")
	if wp is MeshInstance3D:
		var s: Vector3 = (wp as MeshInstance3D).mesh.get_aabb().size
		across = maxf(s.x, s.z)       # (it is modelled flat: Blender's X and Y are the glTF's X and Z)
	var hidden_driving: bool = wheel != null and not wheel.is_visible_in_tree()
	car.autopilot = false
	await _wait(0.5)
	var back: bool = wheel != null and wheel.is_visible_in_tree()
	_say(ws.get("has_wheel", false) and across >= 0.36 and hidden_driving and back, "P4 driven: the driver's wheel %.2f m across (arms %d), the body's own hidden %s; nobody at the wheel: shown again %s" % [across, int(ws.get("arms", 0)), hidden_driving, back])

	# P5
	var glowing := []
	for role in ["needle", "marking"]:
		if fig and fig.roles.has(role) and (car.get("_cabin_mats") as Array).has(fig.roles[role]):
			glowing.append(role)
	_say(glowing.size() == 2, "P5 the cluster glows with the lamps: %s" % [glowing])

	if said != 5 and failed == 0:
		failed += 1
	print("PICKUPCAB: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("PICKUPCAB %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
