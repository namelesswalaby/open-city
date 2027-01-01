extends Node
## Recorded moves in the city itself, for the eye and the clock (core/moves.gd, Linear NAM-14). Needs a window,
## but for who is in which move alone: --headless, with --draw-bodies --pictures=0 --crowd=0 (the sweep runs that).
##     godot --path . --resolution 1920x1080 res://tools/street_moves.tscn -- --solo --map=base:region
##         [--out=DIR] [--pictures=4] [--crowd=60] [--moves-off] [--styles=2,3,6] [--break=pose | turns | glance] [--film=SECONDS, with --fixed-fps 24]
## Seven people stand on a sidewalk (one talking, one listening, one on the phone, four waiting, of whom one looks at a watch and the one in thick sleeves keeps
## the arms down) and four walk by, one of them on the phone. Each must be in the move that is theirs, by name, at a set moment of the
## city's clock. --break=pose (the one on the phone is told nothing) and --break=turns (nobody ever listens) and --break=glance (nobody looks at a watch) must
## print FAIL. Then `pictures` pictures, half a
## --styles: only these of the 45 street designs, in the pictures and in the crowd (the painted people: docs/people_painted.md).
## second apart, in DIR (.test/street_moves). Then `crowd` people within 15 m of the camera, half of them walking, are timed for
## 300 frames with the moves and 300 without, four times over in one run after a warm-up that is thrown away: each round is printed,
## then the middle one of each. Ends STREET_MOVES: PASS, or FAIL saying why.
const Figure := preload("res://core/figure.gd")
const Moves := preload("res://core/moves.gd")
const Weather := preload("res://core/weather.gd")
const PLACE := Vector3(-213.0, 0.0, -539.5)
var styles := [2, 16, 9, 5, 11, 22, 3, 13, 17, 30, 36]
var main: Node
var cam := Camera3D.new()
var walkers := []                 # [person, metres a second]
var made := 0
var seconds := -1.0                # the moves' clock while the people are looked at: this check's own, a tick at a time
var crowd_of := range(1, 46)


func arg(key: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return a.split("=", true, 1)[1]
	return fallback


func _ready() -> void:
	if DisplayServer.get_name() == "headless" and not "--sidewalk" in OS.get_cmdline_user_args() and (int(arg("pictures", "4")) > 0 or int(arg("crowd", "60")) > 0):
		print("STREET_MOVES: FAIL it needs a window")
		get_tree().quit(1)
		return
	Net.no_capture = true
	if arg("styles", "") != "":
		styles = Array(arg("styles", "").split(",")).map(func(s): return int(s))
		crowd_of = styles
	call_deferred("run")


var second := 0                   # and of the one who listens
var first := 0                    # the number of the first one picked: the one who talks

func has_watch(n: int) -> bool:
	var m := turn_of(n)
	return fposmod(m._own * 7.3, 1.0) < float(m._config.glance.share)


func turn_of(n: int) -> Moves:
	var m := Moves.new()
	m.setup(Mods.data("figures")["base:person"].moves, "res://mods/base", n)
	return m


## Somebody of this street design who has arms folded among their moves, if `folds`, and who listens while the first one talks, if `listens`.
## `watch`: whether they are one who looks at a watch now and then, and at a moment when the first one talks.
func pick_of(style: int, folds: bool, listens := false, watch := false) -> int:
	made += 1
	for n in range(made * 1000, made * 1000 + 20000):
		if 1 + Figure.number_for(n, "street body") % 45 == style and (not folds or float(posmod(n * 7919, 10007)) / 10007.0 < 0.34) and (not listens or moment(turn_of(first), turn_of(n)) > 0.0) and has_watch(n) == watch and (not watch or moment(turn_of(first), turn_of(second), turn_of(n)) > 0.0):
			if first == 0:
				first = n
			if listens:
				second = n
			return n
	return made * 1000


## One person, held where they are put: these do nothing of their own.
func stand(at: Vector3, facing: float, pick: int, pose: String) -> Node3D:
	var place := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), place), "path": [place, place + Vector3.BACK],
		"pick": pick, "nerve": 0.97, "temper": 0.1, "fighter": false, "armed": false, "transient": true})
	p.set_physics_process(false)
	p.freeze = true
	p.rotation.y = facing
	p.pose = pose
	if p.figure != null and p.figure.motion != null:
		p.figure.motion.check_every = 0.0          # (no look at a phone of their own meanwhile: that is by the clock)
	return p


## Somebody whose forearm, sleeve and all, is too thick to fold: measured, since which designs those are changes as they are replaced.
func in_thick_sleeves(at: Vector3, facing: float, pose: String) -> Node3D:
	var most := float(Mods.data("figures")["base:person"].moves.poses.lean.sleeve)
	for k in 45:
		var style := 1 + (21 + k) % 45
		if style in styles:
			if style != 22:                       # (they stand there already)
				continue
		var p := stand(at, facing, pick_of(style, true), pose)
		if p.figure.human.moves._sleeve > most and not true in p.figure.human.moves._full:       # (a bag or a stick in the hand stops the arms folding too)
			print("STREET_MOVES: the one in thick sleeves is design %d, %.1f cm" % [style, p.figure.human.moves._sleeve * 100])
			return p
		p.free()
	return null


func _physics_process(delta: float) -> void:
	if seconds >= 0.0:
		seconds += delta
		Moves.told = seconds


## A moment when the first has been speaking for a second and the second listening for one, and both have as long to go; or -1.
func moment(speaker, listener, watcher = null) -> float:
	var talk: Dictionary = Mods.data("figures")["base:person"].moves.poses.talk
	var bouts: Array = talk.bouts
	for i in (1000 if watcher == null else 4000):
		var at := 1000.0 + i * 0.05
		if speaker.gesture(talk, at) == "" and listener.gesture(talk, at) == "" and range(-10, 11).all(func(k): return speaker.speaks(bouts, at + k * 0.1) and not listener.speaks(bouts, at + k * 0.1)) and (watcher == null or (watcher.glance_move(at) == "check_watch" and watcher.glance_at(at) > 2.0 and watcher.glance_at(at) < 3.0)):
			return at
	return -1.0


func _process(delta: float) -> void:
	for w in walkers:
		w[0].global_position += w[0].global_basis.z * w[1] * delta
		if w[0].global_position.distance_to(w[2]) > w[3]:
			w[0].rotation.y += PI
			w[0].global_position += w[0].global_basis.z * w[1] * delta * 2.0


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 15.0)
	var origin: Vector3 = main.ground(PLACE)
	var me: Node3D = main.local_player()
	me.global_position = origin + Vector3(12, 1, 0)
	me.visible = false
	main.add_child(cam)
	cam.fov = 38.0
	cam.look_at_from_position(origin + Vector3(0, 1.7, -7.6), origin + Vector3.UP * 0.95)
	main.city.refresh()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for i in 120:
		await get_tree().physics_frame
	cam.current = true
	if "--sidewalk" in OS.get_cmdline_user_args():
		Rules.set_value("base:pedestrians", 220)
		await sidewalk(origin)
		return
	# The camera looks along +Z, so -X is on its right. Pose, place along the street, place back from it, the way they face.
	var cast := [["talk", -3.1, 0.0, 105.0], ["talk", -2.2, 0.1, 235.0], ["phone", -0.7, 0.6, 195.0], ["lean", 0.7, 0.9, 170.0], ["", 1.9, 0.3, 210.0], ["lean", 3.0, 0.8, 145.0], ["", 0.0, -1.2, 165.0]]
	var people := []
	for i in cast.size():
		var c: Array = cast[i]
		var spot := origin + Vector3(c[1], 0, c[2])
		if i == 5 and arg("styles", "") == "":
			var padded := in_thick_sleeves(spot, deg_to_rad(c[3]), c[0])
			if padded == null:
				print("STREET_MOVES: FAIL nobody of the 45 designs has sleeves too thick to fold")
				get_tree().quit(1)
				return
			people.append(padded)
			continue
		people.append(stand(spot, deg_to_rad(c[3]), pick_of(styles[i % styles.size()], true, i == 1, i == 6), c[0]))
	for i in 4:
		var left := i % 2 == 0
		var p := stand(origin + Vector3(-5.5 if left else 6.5, 0, -1.0 - 0.3 * i) + Vector3(0.0 if i < 2 else (-2.5 if left else 2.5), 0, 0), PI / 2 if left else -PI / 2, pick_of(styles[(7 + i) % styles.size()], false), "phone" if i == 1 else "")
		people.append(p)
		walkers.append([p, 1.35, p.global_position, 40.0])
	# What each of them should be doing, as the cast is written above: "" is no recorded move.
	var due := [["the one talking", "talking"], ["the one listening", ""], ["the one on the phone", "phone_call"], ["the one leaning", "fold_arms"],
		["the one waiting", "fold_arms"], ["the one in thick sleeves", ""], ["the one with a watch", "check_watch"], ["the first walker", ""], ["the walker on the phone", "phone_call"],
		["the third walker", ""], ["the fourth walker", ""]]
	for i in [2, 8]:                 # (a stick or a bag in the right hand: no phone there)
		if people[i].figure.human.moves._full[1]:
			due[i][1] = ""
	if arg("break", "") == "pose":
		people[2].pose = ""
		people[2].figure.human.moves._own = 0.99        # (nor one of those who fold their arms)
	var at := moment(people[0].figure.human.moves, people[1].figure.human.moves, people[6].figure.human.moves)
	if at < 0.0:
		print("STREET_MOVES: FAIL there is no moment when one of the two talks and the other listens")
		get_tree().quit(1)
		return
	if arg("break", "") == "turns":
		Moves.broke = "turns"
	elif arg("break", "") == "glance":
		Moves.broke = "glance"
	seconds = at - 6.0
	var out := arg("out", "res://.test/street_moves")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var film := int(float(arg("film", "0")) * 24.0)
	if film > 0:                     # (from before the look at the watch to after it; nothing is checked)
		while seconds < at - 4.0:
			await get_tree().physics_frame
		for i in film:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(out.path_join("film_%04d.png" % i))
		print("STREET_MOVES: filmed %d pictures" % film)
		get_tree().quit()
		return
	while seconds < at:
		await get_tree().physics_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var wrong := 0
	for i in people.size():
		var moves = people[i].figure.human.moves
		var now: String = moves.name if moves.weight > 0.9 else "" if moves.weight < 0.1 else "half way into " + moves.name
		print("STREET_MOVES: %s: %s" % [due[i][0], now if now != "" else "no recorded move"])
		if i in [3, 4, 5] and arg("styles", "") != "" and now in ["", "fold_arms"]:
			continue                                     # (other designs stand there: whose sleeves are thick is not known here)
		if now != due[i][1] and not Moves.off:
			wrong += 1
			print("STREET_MOVES: wrong, %s should be in %s" % [due[i][0], due[i][1] if due[i][1] != "" else "no recorded move"])
	if wrong > 0:
		print("STREET_MOVES: FAIL %d of %d people are not in the move that is theirs" % [wrong, people.size()])
		get_tree().quit(1)
		return
	for i in int(arg("pictures", "4")):
		for k in 30:
			await get_tree().physics_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("street_%d%s.png" % [i, "_off" if Moves.off else ""]))
	seconds = -1.0
	Moves.told = NAN
	if int(arg("crowd", "60")) > 0:
		await crowd(origin)
	print("STREET_MOVES: PASS")
	get_tree().quit()


## One continuous shot per view. The camera sees the same street on a screen or in the check.
func sidewalk(origin: Vector3) -> void:
	get_window().size = Vector2i(1280, 720)
	get_window().content_scale_size = Vector2i(1280, 720)
	cam.fov = 44.0
	print("SIDEWALK view ", get_viewport().get_visible_rect(), " origin ", origin)
	var row: Dictionary = Mods.data("figures")["base:person"].gait
	var cast := []
	var pick := 0
	for i in 6:
		var wanted: Dictionary = row.carriage.get(["", "sad", "angry", "", "", ""][i], {})
		while true:
			pick += 1
			if (Figure.street_style(pick, 45) in [14, 24]) == (i == 5) and Figure.carriage_for(row, pick) == wanted:
				break
		var p := stand(origin, PI / 2, pick, "")
		cast.append(p)
	var samples := 0
	var missed := 0
	var moved := 0
	var town := []
	var starts := []
	for shot in 3:
		var people: Array = cast
		if shot == 2:
			for p in cast:
				p.queue_free()
			var ambient: Node = Hooks.get_node("base_ambient")
			for w in ambient.walkers:
				var p: Node3D = w.node
				if p.def_id != "base:pedestrian" or p.figure == null or p.figure.body_to_come() or p.dead or p.aboard != "" or p.sitting or p.limp or p.party != "":
					continue
				if p.manner != "" or p.seat != "" or p.breaking != "" or p.angry > 0 or p.scared > 0 or p.watching > 0:
					continue
				var at := origin + Vector3(-6.0 + town.size() * 1.4, 0, 0.75 * (-1 if town.size() % 2 == 0 else 1))
				at.y = main.city.stand_on(at) + 0.86
				# Keep these residents on their own sidewalk for the shot, as for the cast.
				p.set_physics_process(false)
				p.freeze = true
				p.global_position = at
				p.linear_velocity = Vector3.ZERO
				p.rotation.y = PI / 2
				p.pose = ""
				town.append(p)
				starts.append(at)
				if town.size() == 8:
					break
			people = town
		else:
			for i in cast.size():
				var offset := Vector3(-6.0 + 1.4 * i, 0, 0.0)
				if shot == 1:
					offset = Vector3(-1.4 * i, 0, (i - 2.5) * 0.62)
					if i in [3, 4]:
						offset.x = 0.0
				var p: Node3D = cast[i]
				p.global_position = origin + offset + Vector3.UP * 0.86
				p.rotation.y = PI / 2
		for frame in 192:
			if shot < 2:
				for i in cast.size():
					if i != 3 and i != 4:
						cast[i].global_position.x += cast[i].walk_speed / 24.0
			else:
				for p in town:
					if is_instance_valid(p):
						p.global_position.x += p.walk_speed / 24.0
			var focus := origin + Vector3.UP
			if shot == 1:
				focus.x = cast[0].global_position.x
				cam.look_at_from_position(focus + Vector3(9.5, 0.55, 0), focus, Vector3.UP)
			else:
				# Keep the two bystanders in view as the others pass them.
				var left := INF
				var right := -INF
				for p in people:
					if is_instance_valid(p):
						left = minf(left, p.global_position.x)
						right = maxf(right, p.global_position.x)
				if left <= right:
					focus.x = (left + right) * 0.5
				cam.look_at_from_position(focus + Vector3(0, 0.7, -12.0), focus, Vector3.UP)
			if frame % 10 == 0:
				for p in people:
					samples += 1
					if not is_instance_valid(p) or not cam.is_position_in_frustum(p.global_position + Vector3.UP) or not cam.is_position_in_frustum(p.global_position - Vector3.UP):
						missed += 1
						if missed <= 3:
							print("SIDEWALK outside shot %d frame %d at %s, camera %s" % [shot, frame, p.global_position if is_instance_valid(p) else "gone", cam.global_position])
			await get_tree().process_frame
	for i in town.size():
		if is_instance_valid(town[i]):
			print("SIDEWALK town %d moved %.2f m" % [i, town[i].global_position.distance_to(starts[i])])
		if is_instance_valid(town[i]) and town[i].global_position.distance_to(starts[i]) > 4.0:
			moved += 1
	var ok := moved == 8 and missed == 0 and samples == 400
	print("SIDEWALK: %s 576 frames, %d people checked, %d outside, %d town walkers" % ["PASS" if ok else "FAIL", samples, missed, moved])
	get_tree().quit(0 if ok else 1)


func crowd(origin: Vector3) -> void:
	var count := int(arg("crowd", "60"))
	var everybody := []
	for i in count:
		var at := origin + Vector3(-5.0 + (i % 12) * 0.9, 0, -2.0 + (i / 12) * 1.0)
		var p := stand(at, PI / 2 if i % 4 == 0 else -PI / 2, pick_of(crowd_of[i % crowd_of.size()], i % 2 == 1), ["", "phone", "", "talk"][i % 4])
		everybody.append(p)
		if i % 2 == 0:
			walkers.append([p, 0.6, p.global_position, 2.0])       # (to and fro, so that every round has the same crowd)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for i in int(arg("frames", "300")):
		await get_tree().process_frame                 # (thrown away: the first pictures of a crowd are slow either way)
	var was := Moves.off
	var middles := {false: [], true: []}
	for round_of in 4:
		for off in ([false, true] if round_of % 2 == 0 else [true, false]):
			Moves.off = off
			for i in 60:
				await get_tree().process_frame
			var times := []
			for i in int(arg("frames", "300")):
				var t := Time.get_ticks_usec()
				await get_tree().process_frame
				times.append((Time.get_ticks_usec() - t) / 1000.0)
			times.sort()
			middles[off].append(times[times.size() / 2])
			var drawn := 0                # (not timed: how many of them are worked out afresh in a picture)
			for i in 60:
				await get_tree().process_frame
				for p in everybody:
					drawn += 1 if p.figure._unseen == 0.0 else 0
			print("STREET_MOVES: crowd of %d, round %d, moves %s: median %.2f ms, 99 in 100 under %.2f ms, %.0f of them drawn afresh in a picture" % [count, round_of + 1, "off" if off else "on", times[times.size() / 2], times[times.size() * 99 / 100], drawn / 60.0])
	Moves.off = was
	for off in middles:
		middles[off].sort()
	var on_ms: float = (middles[false][1] + middles[false][2]) / 2.0
	var off_ms: float = (middles[true][1] + middles[true][2]) / 2.0
	print("STREET_MOVES: crowd of %d, all rounds: %.2f ms with the moves, %.2f without: they cost %.2f ms a frame" % [count, on_ms, off_ms, on_ms - off_ms])
