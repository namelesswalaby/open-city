extends Node
## Development tool: people on foot and the heavy things in their way (core/npc.gd,
## _round_heavy).
##     -- --host --shove            every case, three times each
##     -- --host --shove=trace      ...and each runner's track, five times a second
##     -- --host --shove=trace --shove-only=cornerwise --shove-times=12
##                                  only the cases with that word in them, that many times
##                                  each (for hunting one that fails now and then; it ends
##                                  with SHOVE: PART, never PASS)
## A person's speed is set afresh every step, so against anything that can roll they are
## an engine: an officer running at the player used to push a parked car along until it
## ran the player down (iterations 101 to 105). Here a car stands 5 m from the player,
## end on, broadside and cornerwise, and someone 4 m beyond it is sent at the player:
## an officer after them, somebody running from danger, somebody walking their round.
## Each has to get past, and the car has to stay where it is. The cornerwise car is tried
## once more with the officer started where that case went wrong now and then (item 59):
## square in front of its end, just inside its corner, the player diagonally beyond it.
## A go in which a car moved at all says where the runner was and what they made of it
## ("touched at"). Two cars side by side with a
## gap between are walked and run through. Last, a crate in the way is still kicked along:
## light things are not gone round.
## Ends with SHOVE: PASS or FAIL.

var main: Node
var failed := 0
var said := 0
var trace := false
var home := Vector3.ZERO
var best := Vector3.RIGHT
var room := 0.0

const EXPECTED := 13            # lines of verdict: fewer means a case did not run
var times := 3                   # each case this many times: where a person is in their three-step look differs
var only := ""


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg == "--shove=trace":
			trace = true
		elif arg.begins_with("--shove-only="):
			only = arg.get_slice("=", 1)
		elif arg.begins_with("--shove-times="):
			times = maxi(1, int(arg.get_slice("=", 1)))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	await _wait(0.5)
	home = me.global_position
	# The clearest way from here, so nothing but the car is in anyone's way.
	var space := me.get_world_3d().direct_space_state
	for i in 16:
		var way := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 16.0)
		var clear := 16.0
		for up in [0.5, 1.0, 1.5]:       # (at three heights: a parked car's bonnet is lower than a look from the chest)
			for aside in [-3.0, -1.5, 0.0, 1.5, 3.0]:     # (wide: the runners go round the car, and nothing else is to be in their way)
				var from: Vector3 = home + Vector3.UP * up + way.cross(Vector3.UP) * aside
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * 16.0, 0xFFFFFFFF, [me.get_rid()]))
				if not hit.is_empty():
					clear = minf(clear, from.distance_to(hit.position))
		if clear > room:
			room = clear
			best = way
	_say(room >= 12.0, "there is room to try it: %.0f m clear from where the player stands" % room)

	# (how the car stands: the turn from end on, in degrees; and the words for it)
	for stand in [[0.0, "end on"], [90.0, "broadside"], [45.0, "cornerwise"]]:
		await _case("base:officer", "chase", float(stand[0]), str(stand[1]))
	await _case("base:officer", "chase", 45.0, "cornerwise, the officer starting square in front of its end and beside its corner,")
	await _case("base:pedestrian", "flee", 0.0, "end on")
	await _case("base:pedestrian", "flee", 90.0, "broadside")
	await _case("base:pedestrian", "walk", 0.0, "end on")
	await _case("base:pedestrian", "walk", 90.0, "broadside")
	await _case("base:soldier", "chase", 0.0, "end on")
	await _case("base:pedestrian", "walk", 0.0, "to either side, a gap of 1.3 m between two")
	await _case("base:officer", "chase", 0.0, "to either side, a gap of 1.3 m between two")
	if only == "" or "crate".contains(only):
		await _light()

	if only != "":
		print("SHOVE: %s" % ("PART (only \"%s\": %d verdicts)" % [only, said] if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return
	if said != EXPECTED:
		print("SHOVE FAIL: %d verdicts, %d expected: a case did not run" % [said, EXPECTED])
		failed += 1
	print("SHOVE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## One person (`who`) sent past one parked car, `times` times. `how`: "chase" (after the
## player, not to hurt), "flee" (running from something behind them), "walk" (their round).
func _case(who: String, how: String, turn: float, stand: String) -> void:
	if only != "" and not ("%s %s %s" % [who, how, stand]).contains(only):
		return
	var me: Node3D = main.local_player()
	var worst_push := 0.0
	var worst_speed := 0.0
	var worst_end := 0.0             # where the worst of them got to: how far along the way (0 = the player, 9 = the start)
	var took := 0.0
	var notes: Array = []
	for go in times:
		me.global_position = home
		me.velocity = Vector3.ZERO
		var facing := Basis(Vector3.UP, atan2(best.x, best.z) + deg_to_rad(turn))       # (a vehicle faces +Z)
		# One car in the way; or ("a gap") two side by side with 1.3 m between them, to walk through.
		var across := best.cross(Vector3.UP)
		var parks: Array = []
		for off in ([-1.55, 1.55] if stand.contains("gap") else [0.0]):
			parks.append(main.spawn_entity({"id": "base:sedan", "xform": Transform3D(facing, main.ground(Vector3(home.x + best.x * 5.0 + across.x * off, 0.6, home.z + best.z * 5.0 + across.z * off))), "transient": true}))
		await _wait(1.5)
		var parked_at: Array = parks.map(func(c): return c.global_position)
		# (a little to one side, a different little each time: nobody comes at a car dead centre)
		var aside := best.cross(Vector3.UP) * (go % 3 - 1) * 0.25
		var start: Vector3 = main.ground(Vector3(home.x + best.x * 9.0 + aside.x, 0.95, home.z + best.z * 9.0 + aside.z))
		if stand.contains("beside its corner"):
			# Where the cornerwise case went wrong now and then (item 59): already square in front
			# of the car's end, a step off it and just inside its corner, the player diagonally
			# beyond the car. A look from the shoulder starts past the corner and meets the side.
			var spot: Vector3 = parks[0].global_transform * Vector3(-0.7 - 0.05 * (go % 3), 0.0, parks[0].body_size.z * 0.5 + 0.4)
			start = main.ground(Vector3(spot.x, 0.95, spot.z))
		var runner: Node3D = main.spawn_entity({"id": who, "xform": Transform3D(Basis(), start), "transient": true, "fighter": how == "chase", "armed": false, "sits": 0.0})
		if stand.contains("beside its corner"):
			for i in 2 + go % 3:         # (sent at once, before they wander off the spot; a different step of the three)
				await get_tree().physics_frame
		else:
			await _wait(0.3 + (go % 3) * 0.017)      # (and a different step of the three)
		match how:
			"chase":
				runner.hold_fire = true
				runner.go_after(1, 9.0)
			"flee":
				runner.scared = 9.0
				runner._danger = start + best * 30.0
			"walk":
				runner.path = [home - best * 3.0, start + best * 3.0]
				runner.path_i = 0
		var fastest := 0.0
		var nearest := INF               # along the way: 9 at the start, 0 level with the player
		var waited := 0.0
		var limit := 16.0 if how == "walk" else 7.0
		var next_note := 0.0
		var done_at := -1.0
		var touched := ""                # the step the car first moved (faster than TOUCH): where the runner was and what they made of it
		while waited < limit and done_at < 0.0:
			await get_tree().physics_frame
			waited += get_physics_process_delta_time()
			for c in parks:
				fastest = maxf(fastest, c.linear_velocity.length())
				if touched == "" and c.linear_velocity.length() > TOUCH:
					touched = _touch_note(runner, c, waited)
			var along: float = (runner.global_position - home).dot(best)
			nearest = minf(nearest, along)
			me.global_position = Vector3(home.x, me.global_position.y, home.z)      # (held still: an officer's hold drags)
			if nearest < 1.8:
				done_at = waited
			if trace and waited >= next_note:
				next_note += 0.2
				print("SHOVE trace %s %s %s #%d %.1f s: %.2f m along, %.2f m aside, going %.1f m/s, facing a heavy thing %s %.2f m off on side %.0f, stuck %.1f, down %.1f; the car at %.2f m/s" % [who, how, stand, go, waited,
					along, (runner.global_position - home).dot(best.cross(Vector3.UP)), Vector3(runner.linear_velocity.x, 0, runner.linear_velocity.z).length(),
					runner._heavy_face.snappedf(0.1) if runner._heavy_face != Vector3.ZERO else "no", runner._heavy_near, runner._heavy_side, runner._stuck, runner.knocked, parks[0].linear_velocity.length()])
		var pushed := 0.0
		for i in parks.size():
			pushed = maxf(pushed, parks[i].global_position.distance_to(parked_at[i]))
		if trace and go == 0:
			print("SHOVE trace heights: the car's middle is %.2f m above the ground under it, the runner's %.2f m" % [parks[0].global_position.y - main.ground(Vector3(parks[0].global_position.x, 0, parks[0].global_position.z)).y, runner.global_position.y - main.ground(Vector3(runner.global_position.x, 0, runner.global_position.z)).y])
		notes.append("%.1f m in %.1f s, the car %.2f m at %.1f m/s%s" % [nearest, waited, pushed, fastest, (" (" + touched + ")") if touched != "" else ""])
		if nearest > worst_end or go == 0:
			worst_end = nearest
		worst_push = maxf(worst_push, pushed)
		worst_speed = maxf(worst_speed, fastest)
		took = maxf(took, waited)
		runner.queue_free()
		for c in parks:
			c.queue_free()
		await _wait(0.4)
	_say(worst_end < 1.8 and worst_push < 0.3 and worst_speed < 1.0,
		"%s, %s, a parked car %s in the way: gets past it and does not shove it (how near the player's line, how long, what the car did: %s)" % [who, how, stand, notes])


## The other half of the rule: what a person can kick out of the way, they still do.
func _light() -> void:
	var me: Node3D = main.local_player()
	me.global_position = home
	var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(home.x + best.x * 6.0, 0.5, home.z + best.z * 6.0))), "transient": true})
	await _wait(1.0)
	var crate_at: Vector3 = crate.global_position
	var runner: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), main.ground(Vector3(home.x + best.x * 9.0, 0.95, home.z + best.z * 9.0))), "transient": true, "fighter": true, "armed": false})
	await _wait(0.3)
	runner.hold_fire = true
	runner.go_after(1, 6.0)
	var nearest := INF
	var waited := 0.0
	var faced := false
	var took_for := "nothing"
	var wrongly := false
	while waited < 5.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
		nearest = minf(nearest, (runner.global_position - home).dot(best))
		if runner._heavy_face != Vector3.ZERO and not faced:
			faced = true
			var what: Object = instance_from_id(runner._heavy_id)
			took_for = "%s, %.1f m from the player" % [what.name, what.global_position.distance_to(home)] if what is Node3D else "something gone"
			wrongly = what == crate
		me.global_position = Vector3(home.x, me.global_position.y, home.z)
	var moved: float = crate.global_position.distance_to(crate_at)
	_say(nearest < 1.8 and moved > 0.3 and not wrongly,
		"a crate (20 kg) in an officer's way is run straight through, not gone round: it was knocked %.1f m, the officer got to %.1f m, and what the officer took for something heavy: %s" % [moved, nearest, took_for])
	runner.queue_free()
	crate.queue_free()


## The step a parked car first moved: where the runner was in the car's own frame (x across
## it, z along it, from its middle; its half sizes beside), which way they were going and
## which way they wanted to go, and what their look made of the car (core/npc.gd _round_heavy).
const TOUCH := 0.15              # m/s: a car moving faster than this has been touched (one standing settles at 0.02 or less)
func _touch_note(runner: Node3D, car: Node3D, at: float) -> String:
	var local: Vector3 = car.global_transform.affine_inverse() * runner.global_position
	var half: Vector3 = car.get("body_size") * 0.5 if car.get("body_size") is Vector3 else Vector3.ZERO
	var v: Vector3 = car.global_transform.basis.inverse() * Vector3(runner.linear_velocity.x, 0, runner.linear_velocity.z)
	var to_me: Vector3 = car.global_transform.basis.inverse() * (home - runner.global_position).normalized()
	return "touched at %.2f s: the runner at x %.2f z %.2f of a car %.2f by %.2f, going x %.1f z %.1f, the player towards x %.2f z %.2f, facing %s %.2f m off on side %.0f, lost %d" % [at,
		local.x, local.z, half.x, half.z, v.x, v.z, to_me.x, to_me.z,
		(car.global_transform.basis.inverse() * runner._heavy_face).snappedf(0.01) if runner._heavy_face != Vector3.ZERO else "nothing", runner._heavy_near, runner._heavy_side, runner._heavy_lost]


func _say(ok: bool, what: String) -> void:
	said += 1
	print("SHOVE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
