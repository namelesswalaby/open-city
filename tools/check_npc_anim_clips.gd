extends Node3D
## Recorded moves on real people (core/moves.gd), on a plain floor without the city (Linear NAM-14).
##     godot --headless --path . res://tools/check_npc_anim_clips.tscn
##     [-- --break=interp | limit | feet | hold | clock | rest | glance | gesture | sit | down | soles | prop | face | few | fists | lips]      each a made fault: must print FAIL. --break=each: all of them, one after another
##     godot --path . --audio-driver Dummy res://tools/check_npc_anim_clips.tscn -- --show=DIR [--turn=35] [--seconds=6] [--near=1]
##                                                    films them instead
##     ... -- --time                                  what a person costs to draw, with the moves and without
## Ends NPC_ANIM_CLIPS: PASS, or FAIL with what was wrong.
const Figure := preload("res://core/figure.gd")
const Moves := preload("res://core/moves.gd")
const DIR := "res://mods/base/animations/"
const TICK := 1.0 / 30.0
const FAULTS := ["interp", "limit", "feet", "hold", "clock", "rest", "glance", "gesture", "sit", "down", "soles", "prop", "face", "few", "fists", "lips",
	"skate", "knees", "together", "fidget", "sad", "guest"]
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


func palm(f: Figure) -> Vector3:
	return f.human.frames[f.human.Geometry.BONES.find("hand_r")] * Vector3(0, -0.08, 0)


## The right hand as the chest has it: the body's own sway under the move goes by each machine's own count, as it always did.
func from_chest(f: Figure, side := "_r") -> Vector3:
	return (f.human.frames[2] as Transform3D).affine_inverse() * hand(f, side)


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
	if "--gait-film" in OS.get_cmdline_user_args():
		await gait_film()
		return
	if "--gait-time" in OS.get_cmdline_user_args():
		gait_cost()
		return
	if arg("show") != "":
		await film()
		return
	if "--time" in OS.get_cmdline_user_args():
		cost()
		return
	Moves.broke = arg("break")
	var config: Dictionary = Mods.data("figures").get("base:person", {}).get("moves", {})
	check(not config.is_empty(), "the person's file says nothing of moves")
	if Moves.broke == "each":
		await each(config)
		return
	await everything(config)
	print("NPC_ANIM_CLIPS: %s (%d checks, %d wrong)" % ["PASS" if wrong.is_empty() else "FAIL", count, wrong.size()])
	get_tree().quit(0 if wrong.is_empty() else 1)


## Every made fault in turn, each in a run of its own over the same checks. FAIL says that every one was found; one that was not is a PASS by name.
func each(config: Dictionary) -> void:
	var missed := []
	for fault: String in FAULTS:
		wrong.clear()
		Moves.kept.clear()
		Moves.refused.clear()
		Moves.told = NAN
		Moves.broke = fault
		await everything(config)
		print("NPC_ANIM_CLIPS fault %s: %s (%d wrong)" % [fault, "PASS" if wrong.is_empty() else "FAIL", wrong.size()])
		if wrong.is_empty():
			missed.append(fault)
	print("NPC_ANIM_CLIPS: %s" % ("FAIL, as it must: each of the %d made faults is found" % FAULTS.size() if missed.is_empty() else "PASS with a made fault in it: %s" % [missed]))
	get_tree().quit(1 if missed.is_empty() else 0)


func everything(config: Dictionary) -> void:
	files()
	refusals()
	walking()
	gait_checks()
	far_off()
	poses(config)
	bouts(config)
	glances(config)
	gestures(config)
	sleeves(config)
	resting(config)
	hands_and_knees(config)
	await seats(config)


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


	var no_feet: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "walk.json"))
	no_feet.feet.erase("_r")
	check(Moves.fault(no_feet).contains("_r"), "a walk that says nothing of one foot is not refused by name")
	# A move that is missing leaves people as they were without it, and so does a walk with no feet.
	var bare := Moves.new()
	bare.setup({"walk": {"move": "fold_arms"}}, "res://mods/base", 1)
	check(bare.gait(1.3) == 0.0, "a move with no feet is walked with")
	var f := person(3, Vector3(30, 0, 0))
	f.human.moves.setup({"poses": {"phone": {"moves": ["not_there"]}}}, "res://mods/base", 3)
	f.pose = "phone"
	check(f.human.moves.wanted(f) == "", "a move that is not there is wanted all the same")
	f.get_parent().free()


## Far off, everybody of one design shares one set of steps: there are two, for walking and for running.
func far_off() -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.make_current()
	cam.global_position = Vector3(60, 2, 0)
	var widest := {}
	for pace in [1.3, 3.5]:
		var f := person(11, Vector3(60, 0, 40))
		# Start each pair with a fresh table, even in --break=each.
		if pace == 1.3:
			f.human.design.erase("phases")
		live(f, 1.0, pace)
		var reach := 0.0
		for i in 60:
			live(f, TICK, pace)
			reach = maxf(reach, f.human.pos("shoe_l").y)
		check(f.human.distant, "somebody 40 m off is drawn as if they were near")
		widest[pace] = f.human.design.phases.keys().max()
		f.get_parent().free()
	check(widest[1.3] < 48 and widest[3.5] >= 48, "far off, a runner has the walker's steps")
	# And past "near" nobody is in a move, whatever their pose.
	var caller := person(7, Vector3(60, 0, 45))
	caller.pose = "phone"
	live(caller, 1.0)
	check(caller.human.moves.weight == 1.0, "a call 45 m off is the old held pose")
	caller.get_parent().position.z = 75.0
	live(caller, 1.0)
	check(caller.human.moves.weight == 0.0, "a call 75 m off is worked out in full")
	caller.get_parent().free()
	cam.free()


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
				if Moves.broke == "skate":
					at.z += i * 0.03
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


## Compare the same steps on two copies of a person, and change just the carriage on a third.
func gait_checks() -> void:
	var pick := 1
	var row: Dictionary = Mods.data("figures")["base:person"].gait
	while pick < 1000 and Figure.carriage_for(row, pick) != row.carriage.sad:
		pick += 1
	check(pick < 1000, "no sad walker")
	var sad := person(pick)
	var guest := person(pick)
	var plain := person(pick)
	plain.human.carried = {}
	var other := person(pick + 1)
	if Moves.broke == "guest":
		guest.human.carried = {}
	if Moves.broke == "sad":
		sad.human.carried = {}
		guest.human.carried = {}
	if Moves.broke == "together":
		other.human.distance = sad.human.distance
		other.human.step_length = sad.human.step_length
		other.human.scale = sad.human.scale
	var apart := 0.0
	var bend := 0.0
	var still := 0
	var last: Vector3 = plain.human.pos("hips")
	for i in 600:
		live(plain, TICK)
		var at: Vector3 = plain.human.pos("hips")
		if Moves.broke == "fidget":
			at.x += 0.04 * sin(i * 0.5)
		if at.distance_to(last) < 0.002:
			still += 1
		last = at
		for side in ["_l", "_r"]:
			var thigh: Basis = plain.human.frames[plain.human.Geometry.BONES.find("thigh" + side)].basis
			var shin: Basis = plain.human.frames[plain.human.Geometry.BONES.find("shin" + side)].basis
			if Moves.broke == "knees":
				shin = thigh.rotated(Vector3.RIGHT, PI / 3)
			bend = maxf(bend, rad_to_deg(thigh.y.angle_to(shin.y)))
	check(bend < 35, "standing knee %.1f degrees" % bend)
	check(still > 450, "standing still %d of 600 frames" % still)
	var difference := 0.0
	var mismatch := 0.0
	for i in 90:
		for f in [sad, guest, plain, other]:
			live(f, TICK, 1.31)
		var phase: float = sad.human.distance / sad.human.step_length
		var second: float = other.human.distance / other.human.step_length
		apart = maxf(apart, absf(wrapf(phase - second, -1, 1)))
		var head: Basis = sad.human.frames[4].basis
		var plain_head: Basis = plain.human.frames[4].basis
		difference = maxf(difference, head.get_rotation_quaternion().angle_to(plain_head.get_rotation_quaternion()))
		for bone in sad.human.frames.size():
			var a: Transform3D = sad.human.frames[bone]
			var b: Transform3D = guest.human.frames[bone]
			mismatch = maxf(mismatch, maxf(a.origin.distance_to(b.origin), a.basis.y.distance_to(b.basis.y)))
	check(apart > 0.1, "two people in step")
	check(difference > 0.2, "sad walk has the ordinary head angle")
	check(mismatch < 0.001, "guest differs by %.4f" % mismatch)
	print("GAIT knee %.1f still %d/600 apart %.3f sad %.3f guest %.5f" % [bend, still, apart, difference, mismatch])
	for f in [sad, guest, plain, other]:
		f.get_parent().free()


func gait_cost() -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 110.0
	cam.make_current()
	cam.look_at_from_position(Vector3(0, 1.7, -7.6), Vector3(0, 1, 0))
	var crowd := []
	var rows := []
	for i in 60:
		var f := person(500 + i * 13, Vector3(-5.0 + (i % 12) * 0.9, 0, -2.0 + (i / 12)))
		crowd.append(f)
		rows.append([f.human.gait_row, f.human.carried])
	var times := [[], []]
	for turn in 8:
		var off := turn % 2
		for i in 60:
			crowd[i].human.gait_row = {} if off else rows[i][0]
			crowd[i].human.carried = {} if off else rows[i][1]
		var start := 0
		for frame in 150:
			if frame == 75:
				start = Time.get_ticks_usec()
			for i in 60:
				if i % 2 == 0:
					crowd[i].get_parent().position.z += 1.31 / 75.0 * (1 if turn % 4 < 2 else -1)
				crowd[i].human.draw(crowd[i], 1.0 / 75.0)
		var ms := (Time.get_ticks_usec() - start) / 75000.0
		times[off].append(ms)
		print("GAIT 60 %s %.3f ms/frame" % ["without" if off else "with", ms])
	for off in 2:
		var samples: Array = times[off]
		samples.sort()
		print("GAIT 60 %s median %.3f range %.3f to %.3f ms/frame" % ["without" if off else "with", (samples[1] + samples[2]) / 2.0, samples.front(), samples.back()])
	get_tree().quit()


## A fixed camera follows the six people for two views of the same walk.
func gait_film() -> void:
	var row: Dictionary = Mods.data("figures")["base:person"].gait
	var walkers := []
	var labels := ["ordinary", "sad", "angry", "standing-a", "standing-b", "older"]
	var rates := [1.31, 1.31 * row.carriage.sad.speed, 1.31 * row.carriage.angry.speed, 0.0, 0.0, 1.05]
	var pick := 0
	for i in labels.size():
		var wanted: Dictionary = row.carriage.get(labels[i], {})
		while true:
			pick += 1
			var style := Figure.street_style(pick, 45)
			if (style in [14, 24]) == (i == 5) and Figure.carriage_for(row, pick) == wanted:
				break
		var f := person(pick, Vector3((i - 2.5) * 1.2, 0, 0))
		walkers.append(f)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color(0.62, 0.66, 0.7)
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color.WHITE
	sky.environment.ambient_light_energy = 0.55
	add_child(sky)
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-50, 35, 0)
	light.shadow_enabled = true
	add_child(light)
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	floor_mesh.mesh.size = Vector2(40, 40)
	add_child(floor_mesh)
	var cam := Camera3D.new()
	add_child(cam)
	cam.make_current()
	cam.fov = 20
	cam.look_at_from_position(Vector3(0, 1.3, 12.76), Vector3(0, 0.95, 0))
	for frame in 576:
		for i in walkers.size():
			var f: Figure = walkers[i]
			var body: Node3D = f.get_parent()
			body.rotation.y = PI / 2 if frame < 288 else 0.0
			body.translate_object_local(Vector3(0, 0, rates[i] / 24.0))
			f.human.draw(f, 1.0 / 24.0)
			f.human.position.z = -rates[i] * (frame + 1) / 24.0
		await RenderingServer.frame_post_draw
		if frame in [72, 360]:
			var view := "side" if frame == 72 else "front"
			var shot := get_viewport().get_texture().get_image()
			shot.save_png("res://.test/nam14-%s.png" % view)
			if frame == 360:
				for i in labels.size():
					shot.get_region(Rect2i(64 + i * 192, 128, 192, 464)).save_png("res://.test/nam14-%s.png" % labels[i])
	get_tree().quit()


## Two people talking take turns with their hands: each speaks for a while and listens for a while, and a guest sees the same.
func bouts(config: Dictionary) -> void:
	var row: Dictionary = config.poses.talk
	var f := person(21, Vector3(0, 0, -9))
	f.pose = "talk"
	Moves.told = 900.0
	var in_it := 0
	var total := int((float(row.bouts[0]) + float(row.bouts[1])) / TICK)
	for i in total:
		Moves.told += TICK
		live(f, TICK)
		in_it += 1 if f.human.moves.weight > 0.5 else 0
	Moves.told = NAN
	var part := float(in_it) / total
	check(part > 0.4 and part < 0.8, "talking, their hands are busy %.0f in 100 of the time" % (part * 100.0))
	f.get_parent().free()


## Talking, somebody now and then shrugs or points the way, and a guest sees the same. With a greeting they wave, once. Waiting, each thing
## has its turn, and nobody does one that takes a hand with a bag in it.
func gestures(config: Dictionary) -> void:
	var row: Dictionary = config.poses.talk
	var f := person(21, Vector3(0, 0, -18))
	var twin := person(21, Vector3(3, 0, -18))
	var moves = f.human.moves
	moves._full = [false, false]
	twin.human.moves._full = [false, false]
	var all := config.duplicate()            # (somebody who does every one of them)
	all.few = {}
	moves._config = all
	twin.human.moves._config = all
	f.pose = "talk"
	twin.pose = "talk"
	var turn := float(row.bouts[0]) + float(row.bouts[1])
	var done := {}
	var apart := 0.0
	var part := 0
	Moves.told = 2000.0
	for k in 40:                        # the start of every turn at talking in five minutes, and two seconds of those with a gesture
		Moves.told = (floorf((2000.0 + moves._own * 977.0) / turn) + k) * turn - moves._own * 977.0 + 0.01
		var which: String = moves.gesture(row, Moves.told)
		if which == "" or done.has(which):
			continue
		moves.drop()
		twin.human.moves.drop()
		for i in int(2.0 / TICK):
			Moves.told += TICK
			live(f, TICK)
			if i * TICK > 0.4:           # (the guest sees them a little later)
				live(twin, TICK)
		done[which] = moves.name == which and moves.weight == 1.0
		part += 1 if done[which] else 0
		apart = maxf(apart, from_chest(f).distance_to(from_chest(twin)))
	check(part == row.gestures.size(), "talking, they do %d of the %d gestures" % [part, row.gestures.size()])
	check(apart < 0.02, "a guest sees a gesture elsewhere in it (a hand %.3f m off)" % apart)
	f.pose = ""
	twin.pose = ""
	Moves.told = NAN                    # (nothing but the greeting)
	for i in 60:
		live(f, TICK)
	var wave: String = config.said.greeting.move
	var high := -9.0
	var starts := 0
	var was := false
	moves.said("greeting")
	for i in int((moves.find(wave).length + 4.0) / TICK):
		live(f, TICK)
		var on: bool = moves.name == wave and moves.weight > 0.5
		starts += 1 if on and not was else 0
		was = on
		if on:
			high = maxf(high, hand(f, "_r").y)
	check(starts == 1 and not was, "with a greeting they wave %d times%s" % [starts, ", and never stop" if was else ""])
	check(high > f.human.pos("chest").y + 0.2, "waving, the wrist comes no higher than %.2f m" % high)
	moves.said("greeting")              # (a fight breaks out in the middle of a wave)
	for i in 30:
		live(f, TICK)
	var waved: bool = moves.name == wave
	f.pose = "guard"
	for i in 30:
		live(f, TICK)
	check(waved and moves._asked == "" and moves.name != wave, "with their fists up they still wave")
	f.pose = ""
	moves._full = [false, true]
	moves.said("greeting")
	check(moves._asked == "", "somebody with a bag in that hand waves it")
	var seen := {false: {}, true: {}}
	for n in range(1, 30):
		for full in [false, true]:
			var m := Moves.new()
			m.setup(config, "res://mods/base", n)
			m._full = [false, full]
			for k in 12:
				seen[full][m.glance_move(500.0 + k * 20.0)] = true
	check(seen[false].has_all(config.glance.moves.keys()), "waiting, they only ever do %s" % [seen[false].keys()])
	check(seen[true].keys().all(func(w): return w == "" or not str(config.glance.moves[w]).contains("r")), "with a bag in the right hand they do %s" % [seen[true].keys()])
	f.get_parent().free()
	twin.get_parent().free()


## Somebody who waits looks at their watch now and then: at the same time on a guest's machine, once, and then back to what they did.
func glances(config: Dictionary) -> void:
	var row: Dictionary = config.glance
	var who := {true: -1, false: -1}
	for n in range(1, 400):                 # one who folds their arms and has a watch, and one who has none
		var m := Moves.new()
		m.setup(config, "res://mods/base", n)
		var has := fposmod(m._own * 7.3, 1.0) < float(row.share)
		if who[has] < 0 and m._own < float(config.stand.share):
			who[has] = n
	var f := person(who[true], Vector3(0, 0, -15))
	var twin := person(who[true], Vector3(3, 0, -15))
	var other := person(who[false], Vector3(6, 0, -15))
	var moves = f.human.moves
	if moves._full[0] or moves._full[1]:
		check(false, "the one picked to look at a watch carries something")
	# Six seconds before the look.
	Moves.told = 500.0
	while moves.glance_move(Moves.told + 6.0) != "check_watch" or moves.glance_at(Moves.told + 6.0) < 0.0 or moves.glance_at(Moves.told + 5.8) >= 0.0:
		Moves.told += 0.1
		if Moves.told > 1500.0:
			check(false, "nobody looks at a watch in a thousand seconds: is the move there?")
			for one in [f, twin, other]:
				one.get_parent().free()
			Moves.told = NAN
			return
	live(twin, 1.3)                         # (the guest saw them first a while before)
	var seen := 0
	var starts := 0
	var others := 0
	var apart := 0.0
	var high := -9.0
	var leap := 0.0
	var was := hand(f, "_l")
	for i in int((6.0 + moves._ease() * 2.0 + float(moves.find("check_watch").length) + 2.0) / TICK):
		Moves.told += TICK
		for one in [f, twin, other]:
			live(one, TICK)
		if i == 120:
			check(moves.name == "fold_arms" and moves.weight == 1.0, "before the look at the watch they do not fold their arms")
		var on: bool = moves.name == "check_watch" and moves.weight > 0.5
		starts += 1 if on and seen == 0 else 0
		if on:
			seen += 1
			high = maxf(high, hand(f, "_l").y)
			apart = maxf(apart, maxf(from_chest(f).distance_to(from_chest(twin)), from_chest(f, "_l").distance_to(from_chest(twin, "_l"))))      # (the left wrist is the one that moves)
		others += 1 if row.moves.has(other.human.moves.name) else 0
		leap = maxf(leap, hand(f, "_l").distance_to(was))
		was = hand(f, "_l")
	var long := seen * TICK
	check(long > 3.0 and long < 5.0, "the look at the watch takes %.1f s" % long)
	check(high > f.human.pos("chest").y, "looking at the watch, the wrist comes no higher than %.2f m" % high)
	check(apart < 0.02, "a guest sees the look at the watch elsewhere in it (a hand %.3f m off)" % apart)
	check(leap < 0.14, "looking at the watch, a hand jumps %.2f m in a frame" % leap)
	check(others == 0, "somebody with no watch looks at it")
	check(moves.name == "fold_arms" and moves.weight == 1.0, "after the look at the watch they do not fold their arms again")
	for one in [f, twin, other]:
		one.get_parent().free()
	Moves.told = NAN


## Nobody folds arms as thick as the suit's sleeves: they go through each other.
func sleeves(config: Dictionary) -> void:
	for thick in [0.12, 0.187]:
		var m := Moves.new()
		m.setup(config, "res://mods/base", picks(config, config.poses.lean, true), [], thick)
		var f := person(3, Vector3(0, 0, -12))
		f.pose = "lean"
		check((m.wanted(f) != "") == (thick < 0.15), "a sleeve %.2f m thick: arms folded is wrong" % thick)
		f.get_parent().free()


## Standing in a move, a person is not drawn afresh in every frame; anything that happens to them is.
func resting(config: Dictionary) -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.make_current()
	cam.look_at_from_position(Vector3(0, 1.5, -20), Vector3(0, 1, 0))
	var f := person(picks(config, config.poses.phone, true), Vector3.ZERO)
	f.pose = "phone"
	live(f, 1.5)
	var drawn := func(frames: int) -> int:
		var times := 0
		for i in frames:
			f._process(1.0 / 120.0)
			times += 1 if f._unseen == 0.0 else 0
		return times
	var far_one: int = drawn.call(120)
	check(far_one > 8 and far_one < 30, "on the phone 20 m off, they are drawn %d times in a second of 120 frames" % far_one)
	cam.position.z = -3.0
	check(drawn.call(30) == 30, "on the phone 3 m off, they are not drawn in every frame")
	cam.position.z = -20.0
	drawn.call(5)
	f.get_parent().position.x += 0.05
	check(drawn.call(1) == 1, "they walk off, and are not drawn")
	drawn.call(120)
	f.flinch(Vector3.BACK)
	check(drawn.call(1) == 1, "they are struck, and are not drawn")
	f.get_parent().free()
	cam.free()


func poses(config: Dictionary) -> void:
	var n := 0
	for pose in config.poses:
		n += 1
		var row: Dictionary = config.poses[pose]
		if pose == "sit":                                      # (seats())
			continue
		var who := picks(config, row, true)
		var f := person(who, Vector3(0, 0, n * 3.0))
		var twin := person(who, Vector3(3, 0, n * 3.0))        # the same person on a guest's machine: it is told only the pose
		var moves = f.human.moves
		live(f, 0.5)
		live(twin, 0.5)
		twin.human.clock += 1.3                                # (which first saw them at another time)
		Moves.told = 400.0 + n
		while row.has("bouts") and not (moves.speaks(row.bouts, Moves.told) and moves.speaks(row.bouts, Moves.told + 1.1) and moves.gesture(row, Moves.told) == ""):
			Moves.told += 0.1                                  # (their turn to speak)
		var rest := hand(f, "_r")
		var rest_l := hand(f, "_l")
		f.pose = pose
		twin.pose = pose
		var start := hand(f, "_r")
		var leap := 0.0
		var away := 0.0
		for i in 30:
			Moves.told += TICK
			live(f, TICK)
			live(twin, TICK)
			if is_instance_valid(moves.phone) and moves.phone.visible:
				away = maxf(away, palm(f).distance_to(moves.phone.position))
			leap = maxf(leap, hand(f, "_r").distance_to(start))
			start = hand(f, "_r")
		check(moves.weight == 1.0 and (row.moves as Array).has(moves.name), "%s: nobody is in a recorded move" % pose)
		check(hand(f, "_r").distance_to(rest) + hand(f, "_l").distance_to(rest_l) > 0.1, "%s: the hands have not moved" % pose)
		check(leap < 0.14, "%s: a hand jumps %.2f m in a frame going in" % [pose, leap])
		check(twin.human.moves.name == moves.name and from_chest(twin).distance_to(from_chest(f)) < 0.02,
			"%s: a guest sees another move than the host, or another place in it (a hand %.3f m off)" % [pose, from_chest(twin).distance_to(from_chest(f))])
		for side in ["_l", "_r"]:
			check(absf(f.human.pos("shoe" + side).y - 0.08) < 0.005, "%s: a shoe is %.3f m off the ground" % [pose, f.human.pos("shoe" + side).y - 0.08])
			var reach: float = f.human.pos("upper" + side).distance_to(f.human.pos("fore" + side))
			check(absf(reach - 0.31) < 0.002, "%s: an arm is stretched" % pose)
		if config.phone.hand.has(moves.name):
			var gap: float = f.human.to_local(moves.phone.global_position).distance_to(f.human.frames[4] * Vector3(0, 0.1, 0)) if is_instance_valid(moves.phone) else 9.0
			check(is_instance_valid(moves.phone) and moves.phone.visible and gap < 0.16, "%s: no phone at the ear (%.2f m from the head)" % [pose, gap])
			check(away > 0.0 and away < 0.1, "%s: the phone is %.2f m from the hand on its way up" % [pose, away])
			f.motion.attend(twin, true)                        # an answer to somebody does not end the call
			live(f, 0.5)
			check(moves.weight == 1.0 and moves.phone.visible, "%s: speaking to them ends the call" % pose)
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
	Moves.told = NAN
	# Somebody with a stick does not fold their arms round it.
	for m in range(1, 3000):
		if [26, 27].has(1 + Figure.number_for(m, "street body") % 45) and picks_one(config, m) < float(config.poses.lean.share):
			var stick := person(m, Vector3(-6, 0, 0))
			stick.pose = "lean"
			live(stick, 1.5)
			check(stick.human.moves.weight == 0.0, "arms folded round a walking stick")
			stick.pose = "talk"                                # (the clock unknown, they talk on)
			live(stick, 1.5)
			check(stick.human.moves.weight == 1.0 and hand(stick, "_r").y < 1.0, "talking, a walking stick is in the air")
			stick.pose = ""
			live(stick, 1.0, 1.3)
			var high := 0.0
			for i in 45:
				live(stick, TICK, 1.3)
				high = maxf(high, absf(hand(stick, "_r").z))
			Moves.off = true
			var usual := 0.0
			for i in 45:
				live(stick, TICK, 1.3)
				usual = maxf(usual, absf(hand(stick, "_r").z))
			Moves.off = false
			check(high < usual + 0.06, "walking, a walking stick swings %.2f m, and %.2f without the moves" % [high, usual])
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


## Waiting, with a thing in the hand: the cup is there while they drink, upright but for the drink itself, and gone after; not everybody
## has one. Down on a knee the hips come down, no shoe goes into the ground, and nobody kneels on a stair. A laugh is in the face too.
func hands_and_knees(config: Dictionary) -> void:
	var has := {}
	for n in range(1, 400):
		var m := Moves.new()
		m.setup(config, "res://mods/base", n)
		for what in config.few:
			has[what] = int(has.get(what, 0)) + (1 if m.does(what) else 0)
	for what in config.few:
		check(absf(has[what] / 399.0 - float(config.few[what])) < 0.08, "%s: %d in 399 do it" % [what, has[what]])
	var at := 0.0
	for what: String in ["sip_coffee", "smoke", "read_map", "tie_shoe", "laugh"]:
		at += 3.0
		var f := person(21, Vector3(40, 0, at))
		var moves = f.human.moves
		moves._full = [false, false]
		var mine := config.duplicate(true)
		mine.few = {}
		mine.stand.share = 0.0
		mine.glance.share = 1.1
		mine.glance.moves = {what: "r"}
		moves._config = mine
		var every: float = moves._glance_every()
		Moves.told = ceilf(500.0 / every) * every - moves._own * 977.0 + every * ceilf(moves._own * 977.0 / every) - 1.5
		moves.still = 9.0
		var shown := 0
		var worst := 0.0
		var off_hand := 0.0
		var low := 9.0
		var sank := 0.0
		var leap := 0.0
		var felt := 0.0
		var apart := 0.0
		var were := [f.human.pos("hand_r"), f.human.pos("hips"), f.human.pos("shoe_l"), f.human.pos("shoe_r")]
		var long: float = moves.find(what).length
		for i in int((long + 3.5) / TICK):
			Moves.told += TICK
			live(f, TICK)
			var thing = moves._props.get(what)
			if is_instance_valid(thing) and thing.visible:
				shown += 1
				off_hand = maxf(off_hand, palm(f).distance_to(thing.position))
				var row: Dictionary = config.props[what]
				for span: Array in row.get("at_mouth", []):
					if moves.time > span[0] + 0.05 and moves.time < span[1] - 0.05:
						apart = maxf(apart, (thing.transform * Moves._v3(row.lip)).distance_to(f.human.frames[4].orthonormalized() * Moves.MOUTH))
				if f.human.pos("hand_r").y < f.human.pos("chest").y - 0.1:
					worst = maxf(worst, rad_to_deg(thing.basis.y.angle_to(Vector3.UP)))
			low = minf(low, f.human.pos("hips").y)
			var now := [f.human.pos("hand_r"), f.human.pos("hips"), f.human.pos("shoe_l"), f.human.pos("shoe_r")]
			for k in 4:
				leap = maxf(leap, now[k].distance_to(were[k]))
			were = now
			for side in ["_l", "_r"]:
				var shoe: Transform3D = f.human.frames[f.human.Geometry.AT["shoe" + side]]
				for end in [Moves.TOE, Moves.HEEL]:
					sank = minf(sank, (shoe * end).y)
			felt = maxf(felt, 1.0 if moves._face_of != null else 0.0)
		var thing_after = moves._props.get(what)
		check(moves.weight == 0.0 and (not is_instance_valid(thing_after) or not thing_after.visible), "%s: it does not end" % what)
		check(leap < 0.16, "%s: a hand, a shoe or the hips jump %.2f m in a frame" % [what, leap])
		check(sank > -0.02, "%s: a shoe is %.3f m in the ground" % [what, -sank])
		if config.props.has(what):
			check(shown * TICK > long * 0.4, "%s: what it is done with is in sight for %.1f s" % [what, shown * TICK])
			check(off_hand < (0.3 if config.props[what].get("both", false) else 0.08), "%s: it is %.2f m from the palm" % [what, off_hand])
			check(apart < 0.01, "%s: at the mouth it stops %.2f m short of the lips" % [what, apart])
		if what == "sip_coffee":
			check(worst < 40.0, "the coffee is spilled: the cup is tipped %.0f degrees, and not at the mouth" % worst)
		if what == "tie_shoe":
			check(low < 0.62, "tying a shoe, the hips come no lower than %.2f m" % low)
			moves.level = false
			check(moves.glance_move(Moves.told) == "", "they kneel on a stair")
		if what == "laugh":
			check(felt > 0.0, "laughing, the face does not change")
		f.get_parent().free()
	Moves.told = NAN


## On a seat: they let themselves down onto it with their feet where they stay, sit one of the ways that suit it, the same on a guest's
## machine, shoes on the ground whatever the seat's height, and are out of it at once when they get up. A player on a seat does none of it.
func seats(config: Dictionary) -> void:
	var row: Dictionary = config.poses.sit
	var often := {}
	var wrong_way := 0
	for n in range(1, 200):
		var m := Moves.new()
		m.setup(config, "res://mods/base", n)
		for k in 5:
			var t := 300.0 + k * 70.0
			var way: String = m.way_to_sit(t, {"back": true, "room": true})
			often[way] = int(often.get(way, 0)) + 1
			wrong_way += 1 if (row.back as Array).has(m.way_to_sit(t, {"back": false, "room": true})) else 0
			wrong_way += 1 if (row.room as Array).has(m.way_to_sit(t, {"back": true, "room": false})) else 0
			wrong_way += 1 if not (row.aboard as Array).has(m.way_to_sit(t, {"back": true, "room": false}, true)) else 0
	check(often.has_all(row.ways.keys()), "sitting, they only ever do %s" % [often.keys()])
	check(int(often.get("sit_upright", 999)) < 100, "%d of 995 sit bolt upright" % int(often.get("sit_upright", 999)))
	check(wrong_way == 0, "%d ways to sit do not suit the seat" % wrong_way)
	var base := Vector3(80, 0, 0)
	_solid(self, Vector3(40, 1, 40), base + Vector3(0, -0.5, 0))
	var at := 0.0
	for high: float in [0.45, 0.52]:
		for way: String in row.ways:
			at += 2.5
			var pair := []
			for side in 2:
				var place := base + Vector3(-3.0 + side * 6.0, 0, at - 12.0)
				_solid(self, Vector3(1.3, 0.06, 0.42), place + Vector3(0, high - 0.03, 0))
				_solid(self, Vector3(1.3, 0.3, 0.05), place + Vector3(0, high + 0.3, -0.25))
				var f := person(21, place)
				f.human.moves._full = [false, false]
				var mine := config.duplicate(true)
				mine.poses.sit.ways = {way: 1.0}
				f.human.moves._config = mine
				pair.append(f)
			await get_tree().physics_frame
			await get_tree().physics_frame
			Moves.told = 700.0
			var f: Figure = pair[0]
			var rig = f.human
			for each in pair:
				live(each, 1.5)
				each.pose = "sit"
				each.get_parent().position.y = high - rig.seat_drop
			live(f, TICK)
			var leap := 0.0
			var slid := 0.0
			var hip: Vector3 = rig.pos("hips")
			var feet := [rig.pos("shoe_l"), rig.pos("shoe_r")]
			var took := 0.0
			for i in 90:
				Moves.told += TICK
				live(f, TICK)
				if i > 20:                        # (the guest sees it a little later)
					live(pair[1], TICK)
				if rig.sitting < 1.0:
					took += TICK
					leap = maxf(leap, rig.pos("hips").distance_to(hip))
					for k in 2:
						slid = maxf(slid, rig.pos(["shoe_l", "shoe_r"][k]).distance_to(feet[k]))
				hip = rig.pos("hips")
			check(took > 1.0, "%s: they are down on the seat in %.1f s" % [way, took])
			check(leap < 0.09, "%s: sitting down, the hips jump %.2f m in a frame" % [way, leap])
			check(slid < 0.14, "%s: sitting down, a shoe slides %.2f m" % [way, slid])
			for i in 60:
				Moves.told += TICK
				live(f, TICK)
				live(pair[1], TICK)
			check(rig.moves.name == way and rig.moves.weight == 1.0, "%s: seated, they are in \"%s\"" % [way, rig.moves.name])
			check(hand(f, "_l").distance_to(hand(pair[1], "_l")) + hand(f, "_r").distance_to(hand(pair[1], "_r")) < 0.02, "%s: a guest sees the hands elsewhere" % way)
			var soles := []
			for side in ["_l", "_r"]:
				soles.append(rig.to_global(rig.pos("shoe" + side)).y - 0.08)
			check(minf(soles[0], soles[1]) > -0.02 and minf(soles[0], soles[1]) < 0.02, "%s on a seat %.2f m high: the lower shoe is %.3f m off the ground" % [way, high, minf(soles[0], soles[1])])
			check(rig.to_global(rig.pos("hips")).y > high + 0.03, "%s: the hips are in the seat" % way)
			f.pose = ""
			f.get_parent().position.y = 0.0
			live(f, 0.6)
			check(rig.moves.weight == 0.0 and not rig.moves._seated and absf(rig.pos("shoe_l").y - 0.08) < 0.01, "%s: up again, and they are still in it" % way)
			if way == "sit_back" and high == 0.45:
				f.get_parent().remove_from_group("npcs")
				f.pose = "sit"
				live(f, 1.0)
				check(rig.sitting == 1.0 and rig.moves.weight == 0.0, "a player sits down and is given a way to sit")
			for each in pair:
				each.get_parent().free()
	Moves.told = NAN


func _solid(on: Node, size: Vector3, at: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	on.add_child(body)
	body.position = at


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
	mixed()
	get_tree().quit()


## The crowd tools/street_moves.gd times on a screen: 60 people 5 to 11 m off, half of them walking, a quarter on the phone and a quarter
## talking, at 75 frames a second. What it all costs a frame, and how many of them are worked out afresh in one.
func mixed() -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 110.0
	cam.make_current()
	cam.look_at_from_position(Vector3(0, 1.7, -7.6), Vector3(0, 1, 0))
	var crowd := []
	for i in 60:
		var f := person(500 + i * 13, Vector3(-5.0 + (i % 12) * 0.9, 0, -2.0 + (i / 12)))
		f.pose = ["", "phone", "", "talk"][i % 4]
		crowd.append(f)
	var spent := {false: 0, true: 0}
	var drawn := {false: 0, true: 0}
	for turn in 8:
		Moves.off = turn % 2 == 1
		for k in 150:
			if k == 75:
				spent[Moves.off] -= Time.get_ticks_usec()
			for i in 60:
				if i % 2 == 0:
					crowd[i].get_parent().position.x += 0.6 / 75.0 * (1 if turn % 4 < 2 else -1)
				crowd[i]._process(1.0 / 75.0)
			if k == 149:
				spent[Moves.off] += Time.get_ticks_usec()
			if k >= 75:
				drawn[Moves.off] += crowd.filter(func(f): return f._unseen == 0.0).size()
	Moves.off = false
	for off in [false, true]:
		print("NPC_ANIM_CLIPS cost, a crowd of 60 %s the moves: %.2f ms a frame, %.0f of them worked out afresh in it" % ["without" if off else "with", spent[off] / 300000.0, drawn[off] / 300.0])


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
