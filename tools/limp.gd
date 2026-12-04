extends Node
## Development tool: checks limp bodies (core/limp.gd) and takes pictures of them.
##     -- --host --limp
## Four pedestrians in a row. One is knocked down and left to get up; one is thrown
## across the street; one is killed; one is killed and then loses an arm while lying
## there. Along the way it measures: do the limbs let go, do the joints hold, do knees
## and elbows fold only the way they should, does anything sink into the ground, and
## is the one who gets up put back together exactly? Pictures go to .test/limp
## (windowed runs only). Ends with LIMP: PASS or FAIL.

var main: Node
var city: Node
var cam: Camera3D
var failed := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	city = main.city
	var windowed := DisplayServer.get_name() != "headless"
	if windowed:
		get_window().size = Vector2i(1280, 720)
		dir = ProjectSettings.globalize_path("res://.test/limp")
		DirAccess.make_dir_recursive_absolute(dir)
		cam = Camera3D.new()
		cam.fov = 45.0
		main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(-12, 0.1, 22))
	if cam:
		cam.look_at_from_position(main.ground(Vector3(0.5, 2.2, 17.5)), main.ground(Vector3(0.5, 0.5, 9)), Vector3.UP)
		cam.current = true
	city.refresh()
	var people: Array = []
	for i in 4:
		var at: Vector3 = main.ground(Vector3(-2.4 + i * 1.9, 0.95, 9.0))
		people.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at + Vector3(0, 0, 0.2)], "transient": true}))
	await _wait(1.5)
	var knocked: Node3D = people[0]
	var thrown: Node3D = people[1]
	var killed: Node3D = people[2]
	var cut: Node3D = people[3]
	_say(knocked._limp != null and knocked._limp.can() and not knocked.limp and knocked._limp.bodies.is_empty(), "a pedestrian on its feet is not limp and has no loose parts")
	await _picture("limp_0_standing")

	# Everyone goes down at once.
	knocked.hurt(10.0, 0, {})
	thrown.hurt(10.0, 0, {})
	thrown.linear_velocity = Vector3(1.5, 5.0, -7.0)
	thrown.angular_velocity = Vector3(5.0, 1.0, 3.0)
	killed.hurt(500.0, 0, {})
	cut.hurt(500.0, 0, {})
	await _wait(0.12)
	_say(knocked.limp and knocked._limp.bodies.size() == 9 and knocked._limp._joints.size() == 9, "knocked down: the head, arms and legs let go (%d loose parts, %d joints)" % [knocked._limp.bodies.size(), knocked._limp._joints.size()])
	await _picture("limp_1_going_down")

	# Watch them for three seconds: joints must hold, hinges must stay inside their limits.
	var spec: Dictionary = knocked.figure.def["limp"]
	var worst_gap := 0.0             # how far a part's joint has come away from where its parent holds it
	var worst_over := 0.0            # how far past its limit a hinge has gone (degrees)
	var folded: Dictionary = {}      # hinge -> [least, most] seen
	var lowest := INF                # lowest any loose part's middle got, relative to the ground under it
	var took := 0
	var over_at := ""                # which body, which hinge, when: for the failure line
	var low_at := ""
	var names := ["knocked", "thrown", "killed", "cut"]
	for step in 36:
		await _wait(1.0 / 12.0)
		for p in people:
			var limp: Node = p._limp
			for part_name in limp.bodies:
				var body: RigidBody3D = limp.bodies[part_name]
				var part: Node3D = p.figure.parts.get(part_name)
				if part == null:
					continue
				var held_at: Vector3 = (part.get_parent() as Node3D).global_transform * p.figure.rest_of(part_name).origin
				worst_gap = maxf(worst_gap, held_at.distance_to(body.global_position))
				var mid: Vector3 = body.global_transform * (body.get_child(0) as Node3D).position
				if mid.y - city.surface(mid.x, mid.z) < lowest:
					lowest = mid.y - city.surface(mid.x, mid.z)
					low_at = "%s's %s at %.2f s, moving %.1f m/s" % [names[people.find(p)], part_name, (step + 1) / 12.0, body.linear_velocity.length()]
			var angles: Dictionary = limp.hinge_angles()
			for part_name in angles:
				var limits: Array = spec[part_name]["hinge"]
				var over: float = maxf(float(limits[0]) - angles[part_name], angles[part_name] - float(limits[1]))
				if over > worst_over:
					worst_over = over
					over_at = "%s's %s at %.0f degrees (limits %s) at %.2f s" % [names[people.find(p)], part_name, angles[part_name], limits, (step + 1) / 12.0]
				if not folded.has(part_name):
					folded[part_name] = [angles[part_name], angles[part_name]]
				folded[part_name] = [minf(folded[part_name][0], angles[part_name]), maxf(folded[part_name][1], angles[part_name])]
		if step == 3 or step == 9 or step == 18:
			took += 1
			await _picture("limp_%d_falling" % (1 + took))
	var moved := 0.0
	for part_name in folded:
		moved = maxf(moved, folded[part_name][1] - folded[part_name][0])
	print("LIMP hinges folded between: ", folded)
	_say(worst_gap < 0.12, "the joints hold: no part came more than %.2f m away from its joint" % worst_gap)
	_say(worst_over < 20.0, "knees and elbows fold only the way they should (furthest past a limit: %.0f degrees; %s)" % [maxf(worst_over, 0.0), over_at])
	_say(moved > 25.0, "and they do fold: one moved through %.0f degrees" % moved)
	_say(lowest > -0.12, "nothing sinks into the ground (lowest loose part: %.2f m; %s)" % [lowest, low_at])
	var flung: float = ((thrown.global_position - main.ground(Vector3(-0.5, 0.95, 9.0))) * Vector3(1, 0, 1)).length()
	_say(flung > 2.0, "the one that was thrown went %.1f m, limbs and all" % flung)
	await _picture("limp_5_lying")

	# A limb cut from a body that is already lying limp.
	var arm: Node3D = cut.figure.parts.get("upper_arm_l")
	if arm:
		for n in 4:
			main.combat.damage(cut, 25.0, 0, {"at": arm.global_position + arm.global_basis.y * -0.12})
	await _wait(0.4)
	# (The shots can also take the other forearm when it lies across this arm: every part
	# that is lost must be let go of, and the arm and its forearm at least.)
	var still_held := 0
	for part_name in cut.lost.split(",", false):
		if cut._limp.bodies.has(part_name):
			still_held += 1
	_say(cut.lost.contains("upper_arm_l") and still_held == 0 and not cut._limp.bodies.has("forearm_l") and cut._limp.bodies.size() <= 7, "an arm cut from a limp body is let go of (%d loose parts left, lost: %s)" % [cut._limp.bodies.size(), cut.lost])
	await _picture("limp_6_arm_cut")

	# The one who was only knocked down gets up, whole.
	var waited := 0.0
	while knocked.limp and waited < 8.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(0.15)
	await _picture("limp_7_getting_up")
	await _wait(0.6)
	var off := 0.0
	for part_name in knocked.figure.parts:
		var part: Node3D = knocked.figure.parts[part_name]
		# The walk swings some parts about X; everything else must be exactly back.
		off = maxf(off, part.position.distance_to(knocked.figure.rest_of(part_name).origin))
	_say(not knocked.limp and not knocked.dead and knocked._limp.bodies.is_empty() and not knocked.figure.limp and off < 0.001, "the one knocked down got up after %.1f s with every part back on its joint (furthest off: %.4f m)" % [waited, off])
	_say(killed.dead and killed.limp and killed._limp.bodies.size() == 9, "the dead stay limp")
	await _picture("limp_8_after")

	# A player dies: tips over with loose limbs, and is whole again on coming back.
	me.position = main.ground(Vector3(1.0, 0.1, 12.5))
	me.rotation.y = 2.4
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	main.combat.damage(me, 1000.0)
	await _wait(0.2)
	await _picture("limp_9_player_falling")
	# The body is tipped over by hand, fast, and the limbs are pulled after it a physics
	# step or two behind: so they trail while it falls, and must be back on once it lies.
	var falling_gap := 0.0
	var lying_gap := 0.0
	var player_low := INF
	for step in 28:
		await _wait(0.05)
		for part_name in me._limp.bodies:
			var body: RigidBody3D = me._limp.bodies[part_name]
			var part: Node3D = me.figure.parts[part_name]
			var gap: float = ((part.get_parent() as Node3D).global_transform * me.figure.rest_of(part_name).origin).distance_to(body.global_position)
			if step < 12:
				falling_gap = maxf(falling_gap, gap)
			else:
				lying_gap = maxf(lying_gap, gap)
			var mid: Vector3 = body.global_transform * (body.get_child(0) as Node3D).position
			player_low = minf(player_low, mid.y - city.surface(mid.x, mid.z))
	_say(me.dead and me._limp.active and me._limp.bodies.size() == 9 and is_equal_approx(me._fall, 1.0), "a dead player lies limp (%d loose parts)" % me._limp.bodies.size())
	_say(falling_gap < 0.4 and lying_gap < 0.12 and player_low > -0.12, "its limbs trail by at most %.2f m as it falls, are within %.2f m of their joints once it lies, and stay on the ground (lowest %.2f m)" % [falling_gap, lying_gap, player_low])
	await _picture("limp_10_player_down")
	await _wait(float(Rules.get_value("base:respawn_time", 3.0)) + 0.8)
	var player_off := 0.0
	for part_name in me.figure.parts:
		player_off = maxf(player_off, (me.figure.parts[part_name] as Node3D).position.distance_to(me.figure.rest_of(part_name).origin))
	_say(not me.dead and not me._limp.active and me._limp.bodies.is_empty() and not me.figure.limp and player_off < 0.001 and absf(me.body_mesh.rotation.x) < 0.001, "back alive: standing, whole, nothing loose")
	print("LIMP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("LIMP %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _picture(file: String) -> void:
	if cam == null:
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
