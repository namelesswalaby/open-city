extends Node3D
## Recorded moves on real people (core/moves.gd), on a plain floor without the city (Linear NAM-14).
##     godot --headless --path . res://tools/check_npc_anim_clips.tscn
##     [-- --break=interp | limit | feet | hold]      each a made fault: must print FAIL
##     godot --path . --audio-driver Dummy res://tools/check_npc_anim_clips.tscn -- --show=DIR [--turn=35] [--seconds=6] [--near=1]
##                                                    films them instead
##     ... -- --time                                  what a person costs to draw, with the moves and without
## Ends NPC_ANIM_CLIPS: PASS, or FAIL with what was wrong.
const Figure := preload("res://core/figure.gd")
const Moves := preload("res://core/moves.gd")
const DIR := "res://mods/base/animations/"
const TICK := 1.0 / 30.0
var wrong: Array[String] = []
var count := 0


func arg(key: String, fallback := "") -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return a.split("=", true, 1)[1]
	return fallback


func check(ok: bool, what: String) -> void:
	count += 1
	if not ok:
		wrong.append(what)
		print("NPC_ANIM_CLIPS wrong: ", what)


func _ready() -> void:
	Figure.drawn_here = true
	call_deferred("run")


## Somebody, with the number `pick`, standing in a body that is one of the city's people.
func person(pick: int, at := Vector3.ZERO) -> Figure:
	var body := Node3D.new()
	body.add_to_group("npcs")
	add_child(body)
	body.position = at
	var f := Figure.new()
	if not f.build("base:person", {}, {"pick": pick, "street_looks": true}):
		print("NPC_ANIM_CLIPS: FAIL no figure")
		get_tree().quit(1)
	body.add_child(f)
	f.motion.check_every = 0.0           # (nobody takes a look at their phone meanwhile: that is by the clock)
	f.set_process(false)
	return f


## A number whose owner has this move in this pose ("" is standing about), and one who has not.
func picks(config: Dictionary, row: Dictionary, has: bool) -> int:
	for n in range(1, 400):
		var m := Moves.new()
		m.setup(config, "res://mods/base", n)
		if (m._own < float(row.get("share", 1.0))) == has:
			return n
	return -1


func picks_one(config: Dictionary, n: int) -> float:
	var m := Moves.new()
	m.setup(config, "res://mods/base", n)
	return m._own


func live(f: Figure, seconds: float, walk := 0.0) -> void:
	for i in int(round(seconds / TICK)):
		f.get_parent().position.z += walk * TICK
		f.human.draw(f, TICK)


func hand(f: Figure, side: String) -> Vector3:
	return f.human.pos("hand" + side)


func run() -> void:
	# A plain floor to stand on.
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(200, 1, 200)
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	add_child(floor_body)
	await get_tree().physics_frame
	await get_tree().physics_frame
	if arg("show") != "":
		await film()
		return
	if "--time" in OS.get_cmdline_user_args():
		cost()
		return
	Moves.broke = arg("break")
	var config: Dictionary = Mods.data("figures").get("base:person", {}).get("moves", {})
	check(not config.is_empty(), "the person's file says nothing of moves")
	files()
	refusals()
	walking()
	poses(config)
	print("NPC_ANIM_CLIPS: %s (%d checks, %d wrong)" % ["PASS" if wrong.is_empty() else "FAIL", count, wrong.size()])
	get_tree().quit(0 if wrong.is_empty() else 1)


func files() -> void:
	for file in DirAccess.get_files_at(DIR):
		if not file.ends_with(".json"):
			continue
		var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + file))
		check(str(raw.get("source", "")) != "" and str(raw.get("license", "")) != "", file + " does not say where it is from and its licence")
		var move := Moves.read(DIR + file)
		check(not move.is_empty(), file + " cannot be read: " + str(Moves.refused.get(DIR + file, "")))
		if move.is_empty():
			continue
		# Between two frames a joint is between their turns.
		var gap: float = move.length / (move.hips.size() - 1)
		var worst := 0.0
		var ends := 0.0
		for bone in Moves.BONES:
			var list: Array = move.turns[bone]
			for k in list.size() - 1:
				var mid := Moves.turned(move, bone, Moves.place(move, (k + 0.5) * gap)).get_rotation_quaternion()
				worst = maxf(worst, absf(mid.angle_to(list[k]) - mid.angle_to(list[k + 1])))
			ends = maxf(ends, (list[0] as Quaternion).angle_to(list[-1]))
		check(worst < 0.01, "%s: a joint between two frames is not between their turns (%.3f radians off)" % [file, worst])
		if move.loop:
			check(ends < 0.06, "%s: the loop does not meet itself (%.3f radians)" % [file, ends])


func refusals() -> void:
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "fold_arms.json"))
	check(Moves.fault(raw) == "", "a good move is refused: " + Moves.fault(raw))
	var tail := raw.duplicate(true)
	tail.turns["tail"] = tail.turns.head
	check(Moves.fault(tail).contains("tail"), "a joint nobody has is not refused by name")
	var bent := raw.duplicate(true)
	bent.turns.head[5] = [0.0, 1.0, 0.0, 0.0]
	check(Moves.fault(bent).contains("head"), "a head turned back to front is not refused by name")
	var short := raw.duplicate(true)
	short.turns.shin_l.pop_back()
	check(Moves.fault(short).contains("shin_l"), "a joint with a frame missing is not refused by name")


## On the move: what is on the ground stays where it is on the ground, and does not sink.
func walking() -> void:
	var f := person(11, Vector3(20, 0, 0))
	var rig = f.human
	live(f, 1.0, 1.3)
	var sank := 0.0
	var slid := 0.0
	var was := {}                     # each end of each shoe: where it was the last two frames (it slips a little as it lands and leaves)
	for i in 90:
		live(f, TICK, 1.3)
		for side in ["_l", "_r"]:
			var shoe: Transform3D = rig.frames[rig.Geometry.BONES.find("shoe" + side)]
			if Moves.broke == "feet":
				shoe.origin.y -= 0.03
			for end in [Vector3(0, -0.08, 0.19), Vector3(0, -0.08, -0.08)]:
				var at: Vector3 = rig.to_global(shoe * end)
				var key: String = side + str(end.z)
				sank = minf(sank, at.y)
				var last: Array = was.get(key, [])
				if last.size() == 3 and maxf(at.y, maxf(last[0].y, maxf(last[1].y, last[2].y))) < 0.001:
					slid = maxf(slid, absf(last[1].z - last[0].z))
				last.append(at)
				was[key] = last.slice(-3)
	check(sank > -0.004, "walking, a shoe is %.3f m into the ground" % -sank)
	check(slid < 0.02, "walking, a shoe on the ground slides %.3f m in a thirtieth of a second" % slid)
	print("NPC_ANIM_CLIPS walking: lowest sole %.4f m, most slide %.4f m a frame of 1/30 s" % [sank, slid])
	f.get_parent().free()


func poses(config: Dictionary) -> void:
	var n := 0
	for pose in config.poses:
		n += 1
		var row: Dictionary = config.poses[pose]
		var who := picks(config, row, true)
		var f := person(who, Vector3(0, 0, n * 3.0))
		var twin := person(who, Vector3(3, 0, n * 3.0))        # the same person on a guest's machine: it is told only the pose
		var moves = f.human.moves
		live(f, 0.5)
		live(twin, 0.5)
		var rest := hand(f, "_r")
		var rest_l := hand(f, "_l")
		f.pose = pose
		twin.pose = pose
		var start := hand(f, "_r")
		var leap := 0.0
		for i in 30:
			live(f, TICK)
			live(twin, TICK)
			leap = maxf(leap, hand(f, "_r").distance_to(start))
			start = hand(f, "_r")
		check(moves.weight == 1.0 and (row.moves as Array).has(moves.name), "%s: nobody is in a recorded move" % pose)
		check(hand(f, "_r").distance_to(rest) + hand(f, "_l").distance_to(rest_l) > 0.1, "%s: the hands have not moved" % pose)
		check(leap < 0.14, "%s: a hand jumps %.2f m in a frame going in" % [pose, leap])
		check(twin.human.moves.name == moves.name and hand(twin, "_r").distance_to(hand(f, "_r")) < 0.03, "%s: a guest sees another move than the host" % pose)
		for side in ["_l", "_r"]:
			check(absf(f.human.pos("shoe" + side).y - 0.08) < 0.005, "%s: a shoe is %.3f m off the ground" % [pose, f.human.pos("shoe" + side).y - 0.08])
			var reach: float = f.human.pos("upper" + side).distance_to(f.human.pos("fore" + side))
			check(absf(reach - 0.31) < 0.002, "%s: an arm is stretched" % pose)
		if config.phone.hand.has(moves.name):
			var gap: float = f.human.to_local(moves.phone.global_position).distance_to(f.human.pos("head") + Vector3.UP * 0.1) if is_instance_valid(moves.phone) else 9.0
			check(is_instance_valid(moves.phone) and moves.phone.visible and gap < 0.16, "%s: no phone at the ear (%.2f m from the head)" % [pose, gap])
			var palm: Vector3 = f.human.frames[f.human.Geometry.BONES.find("hand_r")] * Vector3(0, -0.08, 0)
			check(is_instance_valid(moves.phone) and palm.distance_to(moves.phone.position) < 0.09, "%s: the phone is not in the hand" % pose)
		# A blow ends it in the same frame.
		if Moves.broke != "hold":
			f.flinch(Vector3.BACK)
		live(f, TICK)
		check(moves.weight == 0.0, "%s: a blow does not end it" % pose)
		check(not is_instance_valid(moves.phone) or not moves.phone.visible, "%s: struck, they still hold the phone up" % pose)
		f._flinch_t = -1.0
		# And the pose over, they are back at rest without a jump.
		twin.pose = ""
		leap = 0.0
		start = hand(twin, "_r")
		for i in 30:
			live(twin, TICK)
			leap = maxf(leap, hand(twin, "_r").distance_to(start))
			start = hand(twin, "_r")
		check(twin.human.moves.weight == 0.0 and hand(twin, "_r").distance_to(rest) < 0.2, "%s: over, and they are not back at rest" % pose)
		check(leap < 0.14, "%s: a hand jumps %.2f m in a frame coming out" % [pose, leap])
		f.get_parent().free()
		twin.get_parent().free()
	# Standing about: only after a while, only some, and not the player.
	var row: Dictionary = config.stand
	var idle := person(picks(config, row, true), Vector3(-3, 0, 0))
	live(idle, float(row.after) - 0.5)
	check(idle.human.moves.weight == 0.0, "standing about begins too soon")
	live(idle, 1.5)
	check(idle.human.moves.weight == 1.0, "nobody standing about is in a move")
	live(idle, 0.5, 1.3)
	check(idle.human.moves.weight == 0.0 or idle.human.moves.weight < 0.5, "they walk off with it still on")
	idle.get_parent().free()
	idle = person(picks(config, row, false), Vector3(-3, 0, 3))
	live(idle, float(row.after) + 1.0)
	check(idle.human.moves.weight == 0.0, "everybody stands the same way")
	idle.get_parent().remove_from_group("npcs")
	idle.get_parent().free()
	# Somebody with a stick does not fold their arms round it.
	for m in range(1, 3000):
		if [26, 27].has(1 + Figure.number_for(m, "street body") % 45) and picks_one(config, m) < float(config.poses.lean.share):
			var stick := person(m, Vector3(-6, 0, 0))
			stick.pose = "lean"
			live(stick, 1.5)
			check(stick.human.moves.weight == 0.0, "arms folded round a walking stick")
			stick.pose = "talk"
			live(stick, 1.5)
			check(stick.human.moves.weight == 1.0 and hand(stick, "_r").y < 1.0, "talking, a walking stick is in the air")
			stick.get_parent().free()
			break
	# One that is not a loop ends by itself.
	var once := person(1, Vector3(-3, 0, 6))
	var move: Dictionary = Moves.read(DIR + "fold_arms.json").duplicate()
	move.loop = false
	Moves.kept["res://mods/base/animations/once.json"] = move
	once.human.moves.setup({"ease": 0.2, "poses": {"lean": {"moves": ["once"]}}}, "res://mods/base", 1)
	once.pose = "lean"
	live(once, 1.0)
	check(once.human.moves.weight == 1.0, "a move done once does not begin")
	live(once, 2.5)
	check(once.human.moves.weight == 0.0, "a move done once does not end")
	once.get_parent().free()


## What a person costs to draw a frame, with the recorded moves and without: forty people each way, turn about.
func cost() -> void:
	var config: Dictionary = Mods.data("figures").get("base:person", {}).get("moves", {})
	for state in [["walking", "", 1.3], ["standing", "", 0.0], ["on the phone", "phone", 0.0], ["talking", "talk", 0.0], ["leaning", "lean", 0.0]]:
		var crowd := []
		for i in 40:
			var f := person(500 + i * 13, Vector3(i % 8, 0, i / 8 * 2.0))
			f.pose = state[1]
			crowd.append(f)
		var spent := {false: 0, true: 0}
		for turn in 12:
			Moves.off = turn % 2 == 1
			for f in crowd:
				live(f, 4.0 if turn < 2 else 0.6, state[2])          # settled in, not counted
			var t := Time.get_ticks_usec()
			for f in crowd:
				live(f, 0.5, state[2])
			spent[Moves.off] += Time.get_ticks_usec() - t
		Moves.off = false
		var per := 6.0 * 40.0 * 15.0
		print("NPC_ANIM_CLIPS cost, %s: %.0f microseconds a person a frame, %.0f without" % [state[0], spent[false] / per, spent[true] / per])
		for f in crowd:
			f.get_parent().free()
	get_tree().quit()


## Everybody in a row, walkers on the spot, for a video.
func film() -> void:
	var config: Dictionary = Mods.data("figures").get("base:person", {}).get("moves", {})
	var cast := []
	var row := [["", "walk"], ["phone", ""], ["phone", "walk"], ["talk", ""], ["lean", ""], ["", "stand"], ["", "walk"]]
	for i in row.size():
		var need: Dictionary = config.stand if row[i][1] == "stand" else config.poses.get(row[i][0], {})
		var who := 100 * (i + 1) + int(arg("who", "0"))
		for n in 200:
			var m := Moves.new()
			m.setup(config, "res://mods/base", who + n)
			if m._own < float(need.get("share", 1.0)):
				who += n
				break
		var f := person(who, Vector3((i - (row.size() - 1) * 0.5) * 1.3, 0, 0))
		f.pose = row[i][0]
		f.get_parent().rotation.y = deg_to_rad(float(arg("turn", "35")))
		cast.append([f, row[i][1] == "walk"])
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.66, 0.7)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = 0.55
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	ground.mesh.size = Vector2(40, 40)
	ground.material_override = StandardMaterial3D.new()
	ground.material_override.albedo_color = Color(0.5, 0.5, 0.48)
	add_child(ground)
	var cam := Camera3D.new()
	cam.fov = 17
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 1.5, 12.2), Vector3(0, 0.9, 0))
	if arg("near") != "":                     # a closer look at one of them
		var at: Vector3 = cast[int(arg("near"))][0].global_position
		cam.look_at_from_position(at + Vector3(0, 1.5, 4.2), at + Vector3(0, 1.25, 0))
	DirAccess.make_dir_recursive_absolute(arg("show"))
	var pictures := int(float(arg("seconds", "6")) * 24)
	for i in pictures + 96:
		for c in cast:
			var f: Figure = c[0]
			if c[1]:
				f.get_parent().translate_object_local(Vector3(0, 0, 1.3 / 24.0))
			f.human.draw(f, 1.0 / 24.0)
			if c[1]:
				f.human.position.z = -1.3 / 24.0 * (i + 1)      # (drawn where they began)
		if i >= 96:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(arg("show").path_join("%04d.png" % (i - 96)))
	print("NPC_ANIM_CLIPS: filmed %d pictures" % pictures)
	get_tree().quit()
