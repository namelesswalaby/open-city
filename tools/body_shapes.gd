extends Node
## Check, both halves: nobody's drawn body is worked out while the game stands still for it.
##     -- --host --bodyshapes --draw-bodies --map=base:region          (a guest beside it: --join=127.0.0.1 --bodyshapes --draw-bodies --map=base:region)
## The body a person is drawn with (core/human_geometry.gd: outfit, build and, for women, bust, seat and waist) takes about
## 20 ms of script to work out the first time that shape is met. Done as the person is put down, that is a long physics step,
## and a street that keeps changing does it some ten times a minute. This counts them, so it does not depend on how busy
## the machine is: at Main and Sixth in Oxgate the street's walkers are taken away again and again, and of everybody the street
## puts down in their place, each whose shape was made on the spot is one too many. A guest counts the people that reach it.
## --draw-bodies is needed headless: without it no body is made at all, and the check says so and fails.
## It also holds that everyone put down has their body soon after, that one who is asked for theirs before it is ready (shot at once, or
## gone at once) comes to no harm, and that the shapes kept stay under their limit with none let go that is being worn.
## Nobody's body may come late where a player sees them: a body that arrives is looked for from every player's camera (the street puts
## people down out of sight, or SEEN_NEAR or more away and see-through at first).
## --bodyshapes-drive drives instead, two rounds through the town at 14 m/s: how often a shape is let go and made again (told, with the same judgements).
## --bodyshapes-break=atonce works every shape out on the spot, as before; =keepall never lets a kept one go; =insight puts somebody
## down ten metres in front of the player as the street does; =late lets somebody hit as they are put down fall before their body is there;
## =again tries an outfit that cannot be made for ever. Each must FAIL.
## Two outfits that cannot be made (a file that is not JSON, a part missing) are put on people here, on host and guest: they must be drawn
## as the plain model, and the shape tried once.
## Prints BODYSHAPES lines and ends BODYSHAPES: PASS or FAIL.

const CORNER := Vector2(-7262, 7962)   # Main and Sixth, Oxgate
const WANTED := 40                     # people put down by the street, at the least
const MOST_MS := 240000
const SEEN_NEAR := 55.0                # nobody's body comes later than they do nearer than this in plain view (they are put down 60 m off or more there)
const ROUND := [Vector2(-7262, 7962), Vector2(-6600, 7920), Vector2(-6200, 7700), Vector2(-7000, 7750)]
const DRIVE := 14.0                    # metres a second
const BODY_MS := 3000                  # a body is there this soon after its person
const BAD := {"base:bad_outfit": "its file is not JSON", "base:bad_parts": "a part the skeleton asks for is not in it"}      # made by this check, on each machine (_bad_kinds)

var Geometry = load("res://core/human_geometry.gd")      # (not a constant: the check is to run on a copy from before 2026-12-24 too)
## Where the shapes are kept: every kind of body that goes through core/bodies.gd is counted, so a new kind (a painted person) needs nothing here.
var Kept = load("res://core/bodies.gd") if ResourceLoader.exists("res://core/bodies.gd") else Geometry
var Figure = load("res://core/figure.gd")
var main: Node
var fails: Array = []
var who := "host"
var broken := ""
var known := {}                        # the shapes there were at the last look
var came := 0                          # people the street put down (or that reached this guest)
var on_the_spot := 0                   # ...whose shape was worked out as they came
var in_step := 0                       # ...inside a physics step
var others := {}                       # the same for people who are not the street's: kind -> [people, shapes]
var waiting := {}                      # people with no body yet -> [since, frames]
var waits: Array = []                  # frames each waited
var wait_ms: Array = []
var bare := 0                          # people who went without a body for too long
var through: Array = []                # [metres, how see-through] of those, as their body came
var seen: Array = []                   # metres from the nearest player who saw a body come after its person
var watching := false
var last_came := -100000               # when the last of them came
var step_began := 0
var frame_was := 0
var steps: Array = []                  # ms of script in each physics step within a second of somebody being put down
var frames: Array = []                 # ms of each frame, the same


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bodyshapes-break="):
			broken = a.get_slice("=", 1)
	if broken == "atonce":
		Figure.set("at_once", true)
	if broken == "late":
		Figure.set("unhurried", true)
	if broken == "again":
		Kept.set("try_again", true)
	if broken == "keepall":
		Kept.set("keep_all", true)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	who = "host" if multiplayer.is_server() else "guest"
	_bad_kinds()
	process_priority = 1000                # (after everybody else in the frame, so that what was handed in there is known)
	process_physics_priority = 1000
	if not Figure.drawn_here:
		fails.append("no body is made on this machine: --draw-bodies is missing")
	_known()
	get_tree().node_added.connect(_added)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	if who == "host":                      # (only the host moves anybody: until 2026-12-24 the guest asked itself, and stood 11 km off through the whole check)
		_bring()
	var began := Time.get_ticks_msec()
	if who == "host":
		Rules.set_value("base:time_of_day", 13.0)
		await _streets()
	else:
		var t0 := Time.get_ticks_msec()
		while _from_corner(me) > 60.0 and Time.get_ticks_msec() - t0 < 60000:
			await _wait(0.5)
		if _from_corner(me) > 60.0:
			fails.append("the guest was not brought to the corner")
		await _wait(5.0)
	get_tree().physics_frame.connect(func() -> void: step_began = Time.get_ticks_usec())
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	watching = true
	began = Time.get_ticks_msec()
	if who == "host" and broken == "insight":
		var ahead: Vector3 = -me.global_basis.z * 10.0
		for i in 60:
			main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), me.global_position + ahead + Vector3(i % 5, 0.3, 0)), "path": [me.global_position], "transient": true, "body_later": true, "pick": randi() % 100000})
			await _wait(0.1)
	if who == "host" and OS.get_cmdline_user_args().has("--bodyshapes-drive"):
		await _drive(me)
	while came < WANTED and Time.get_ticks_msec() - began < MOST_MS:
		await _wait(1.0)
		if who == "host":
			_take_away()
	watching = false
	await _wait(BODY_MS / 1000.0 + 0.5)
	if came < WANTED:
		fails.append("only %d people came in %d s, %d are wanted" % [came, MOST_MS / 1000, WANTED])
	print("BODYSHAPES %s: %d people put down by the street; %d of them had a new shape worked out on the spot, %d of those inside a physics step" % [who, came, on_the_spot, in_step])
	for k in others:
		print("BODYSHAPES %s: others, %s: %d people, %d new shapes on the spot" % [who, k, others[k][0], others[k][1]])
	if on_the_spot > 0:
		fails.append("%d of %d people had their shape worked out as they were put down" % [on_the_spot, came])
	if not waits.is_empty():
		waits.sort()
		wait_ms.sort()
		var sum := 0.0
		for w in waits:
			sum += w
		print("BODYSHAPES %s: %d waited for their body: %.1f frames mean, %d the longest; %.0f ms the middle one, %.0f the longest" % [who, waits.size(), sum / waits.size(), waits[-1],
				wait_ms[wait_ms.size() / 2], wait_ms[-1]])
	# (These hang on the machine and its load: told, not judged. In a window they are what a player feels.)
	_times("physics steps, script only", steps, 12.0)
	_times("frames", frames, 25.0)
	if not seen.is_empty():
		seen.sort()
		print("BODYSHAPES %s: %d of those bodies came where a player could see the place, the nearest %.0f m off" % [who, seen.size(), seen[0]])
		through.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
		print("BODYSHAPES %s: as they came these were see-through by (1 is not to be seen at all): the nearest %.2f; the least of them %.2f, at %.0f m" % [who, through[0][1],
				through.map(func(t: Array) -> float: return t[1]).min(), through.reduce(func(a: Array, b: Array) -> Array: return a if a[1] <= b[1] else b)[0]])
		if seen[0] < SEEN_NEAR:
			fails.append("a body came late in plain view, %.0f m from a player" % seen[0])
	elif who == "host" and not waits.is_empty():
		print("BODYSHAPES host: none of those bodies came where a player could see the place")
	if Kept.get("told") != null:
		print("BODYSHAPES %s: shapes, all kinds of people: %s; %d kept now" % [who, Kept.told, Kept.cache.size()])
	if bare > 0:
		fails.append("%d people had no body %d ms after they came" % [bare, BODY_MS])
	await _bad_ones()
	if who == "host" and Kept.get("making") != null:
		await _asked_early()
		await _limit()
	print("BODYSHAPES: %s" % ("PASS" if fails.is_empty() else "FAIL (" + "; ".join(fails) + ")"))
	var until := Time.get_ticks_msec() + 300000
	while who == "host" and not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() < until:      # (a guest counts on)
		_take_away()
		await _wait(1.0)
	if Kept.get("making") != null:          # the game closes while bodies are being worked out: it is to end without an error
		var folder: String = Mods.dir_of("base").path_join("models/people")
		for i in 600:
			Geometry.ask(folder, 3, {}, false, [], Vector2(0.4, 0.1 + 0.001 * i))
	main.quit_quietly()


func _exit_tree() -> void:
	if Kept.get("making") != null:
		print("BODYSHAPES %s: %d bodies were still to come as the game closed" % [who, Kept.making.size()])


## Two rounds through the town, set along the way step by step, looking ahead.
## Everybody who plays, brought to the corner; a guest who joins later too (looked at twice a second, as long as the check goes on).
func _bring() -> void:
	var stood := {}
	while is_inside_tree():
		for p: Node3D in main.players.get_children():
			if not stood.has(p):
				stood[p] = true
				var at := CORNER + Vector2(2.0 * (stood.size() - 1), 0)
				p.teleport.rpc_id(int(str(p.name)), Vector3(at.x, maxf(main.city.height(at.x, at.y), 0.0) + 1.0, at.y))
		await get_tree().create_timer(0.5).timeout


func _from_corner(me: Node3D) -> float:
	return Vector2(me.global_position.x, me.global_position.z).distance_to(CORNER)


func _drive(me: Node3D) -> void:
	for lap in 2:
		var made: Dictionary = Kept.told.duplicate() if Kept.get("told") != null else {}
		var people := came
		for i in ROUND.size():
			var a: Vector2 = ROUND[i]
			var b: Vector2 = ROUND[(i + 1) % ROUND.size()]
			var gone := 0.0
			while gone < a.distance_to(b):
				await get_tree().physics_frame
				gone += DRIVE / Engine.physics_ticks_per_second
				var p := a.lerp(b, minf(1.0, gone / a.distance_to(b)))
				me.global_position = Vector3(p.x, main.city.height(p.x, p.y) + 1.0, p.y)
				me.velocity = Vector3.ZERO
				me.rotation.y = atan2(-(b - a).x, -(b - a).y)
		if not made.is_empty():
			print("BODYSHAPES host: round %d through the town: %d people of the street came; %d shapes made, %d of them again after they were let go (%d on the spot)" % [lap + 1, came - people,
					Kept.told["made"] - made["made"], Kept.told["again"] - made["again"], Kept.told["again_here"] - made["again_here"]])


func _times(what: String, all: Array, long: float) -> void:
	if all.is_empty():
		return
	all.sort()
	var sum := 0.0
	for t in all:
		sum += t
	print("BODYSHAPES %s: %s within a second of somebody being put down: %d of %d took %.0f ms or more; mean %.1f, middle %.1f, longest %.1f ms" % [who, what,
			all.filter(func(t: float) -> bool: return t >= long).size(), all.size(), long, sum / all.size(), all[all.size() / 2], all[-1]])


func _wait(secs: float) -> void:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		await get_tree().process_frame


func _streets() -> void:
	var t0 := Time.get_ticks_msec()
	var calm := 0
	while calm < 5 and Time.get_ticks_msec() - t0 < 400000:
		await _wait(1.0)
		calm = calm + 1 if main.city._to_build.is_empty() else 0
	print("BODYSHAPES host: the corner's squares stood after %.0f s" % ((Time.get_ticks_msec() - t0) / 1000.0))


## Three of the street's walkers go, the longest out first, so that it puts others down.
func _take_away() -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		return
	var n := 0
	for w: Dictionary in amb.walkers:
		if n < 3 and is_instance_valid(w["node"]) and not w["node"].is_queued_for_deletion() and w["node"].get_meta("seen_ms", 0) < Time.get_ticks_msec() - 4000:
			w["node"].queue_free()
			n += 1


func _known() -> void:
	known.clear()
	for k in Kept.cache:
		known[k] = true


func _physics_process(_delta: float) -> void:
	_known()
	if watching and step_began > 0 and Time.get_ticks_msec() - last_came < 1000:
		steps.append((Time.get_ticks_usec() - step_began) / 1000.0)


func _process(_delta: float) -> void:
	_known()
	var now := Time.get_ticks_usec()
	if watching and frame_was > 0 and Time.get_ticks_msec() - last_came < 1000:
		frames.append((now - frame_was) / 1000.0)
	frame_was = now
	for n in waiting.keys():
		if not is_instance_valid(n) or n.is_queued_for_deletion():
			waiting.erase(n)
			continue
		waiting[n][1] += 1
		var since: int = Time.get_ticks_msec() - waiting[n][0]
		if not _is_waiting(n):
			waits.append(waiting[n][1])
			if who == "host":
				var from: float = Hooks.get_node("base_ambient")._in_view(main, n.global_position)
				if from < INF:
					seen.append(from)
					var rig: Node = n.figure.get_node_or_null("HumanRig")
					through.append([from, rig.surface.transparency if rig != null else 0.0])
			wait_ms.append(since)
			waiting.erase(n)
		elif since > BODY_MS:
			bare += 1
			waiting.erase(n)


## Has this person no body yet? (asked in a way that does not hurry it: core/figure.gd, `human`)
func _is_waiting(n: Node) -> bool:
	var f: Variant = n.get("figure")
	return f != null and f.has_method("body_to_come") and f.body_to_come()


func _added(node: Node) -> void:
	if not node.has_meta("data") or not node.is_in_group("npcs") and node.get("figure") == null:
		return
	var data: Dictionary = node.get_meta("data")
	node.set_meta("seen_ms", Time.get_ticks_msec())
	var fresh := 0
	for k in Kept.cache:
		if not known.has(k):
			fresh += 1
	_known()
	if not watching or node.get("path") == null:
		return
	if not (data.has("fade_in") or data.has("body_later")):
		var kind := str(data.get("id", ""))
		if not others.has(kind):
			others[kind] = [0, 0]
		others[kind][0] += 1
		others[kind][1] += mini(fresh, 1)
		return
	came += 1
	last_came = Time.get_ticks_msec()
	if fresh > 0:
		on_the_spot += 1
		if Engine.is_in_physics_frame():
			in_step += 1
	if _is_waiting(node):
		waiting[node] = [Time.get_ticks_msec(), 0]


## A person asked for before their body is ready: one shot dead as they are put down falls with a body of their own size, and
## one who is taken away at once leaves nothing behind.
func _asked_early() -> void:
	var me: Node3D = main.local_player()
	var at := me.global_position + Vector3(6, 0.5, 0)
	var hit: Node3D = _somebody(at)
	var gone: Node3D = _somebody(at + Vector3(3, 0, 0))
	if hit == null or gone == null:
		if broken == "":
			fails.append("nobody with a shape still to come could be put down in 200 tries")
		return
	gone.queue_free()
	main.combat.damage(hit, 1000.0)
	var cut: Node3D = _somebody(at + Vector3(0, 0, 3))
	if cut != null:
		cut.figure.sever("head")
		print("BODYSHAPES host: one who lost their head as they were put down: %s" % ("body there, head off it" if cut.figure.human != null and cut.figure.human.gone.size() > 0 else "NOT cut"))
		if cut.figure.human == null or cut.figure.human.gone.is_empty():
			fails.append("somebody who lost their head as they were put down keeps it")
	await _wait(3.0)
	_lies(hit)
	if is_instance_valid(hit):
		hit.queue_free()
	var none := false                      # (others of the street come meanwhile, and wait for theirs: one empty moment is enough)
	for i in 300:
		none = none or Kept.making.is_empty()
		if none:
			break
		await get_tree().process_frame
	if not none:
		fails.append("%d shapes are still being worked out for nobody" % Kept.making.size())


## The one who was hit as they were put down, three seconds on: they lie there, drawn with a body, and what fell was that body's own size
## (core/limp.gd takes its boxes from it as the fall begins). The body is asked for only once it is there: asking would make it.
func _lies(hit: Node3D) -> void:
	if not is_instance_valid(hit):
		fails.append("somebody hit as they were put down is gone")
		return
	var f: Node = hit.figure
	if f.body_to_come() or f.human == null:
		fails.append("somebody hit as they were put down lies there with no body")
		return
	var limp: Node = hit.get("_limp")
	var arm: RigidBody3D = limp.bodies.get("upper_arm_l") if limp != null else null
	var own: Vector3 = ((f.human.limp_boxes["upper_arm_l"] as AABB).size * limp._grown.get("upper_arm_l", Vector3.ONE) * 0.85).max(Vector3(0.05, 0.05, 0.05)) if arm != null else Vector3.ZERO
	var fell: Vector3 = arm.get_child(0).shape.size if arm != null else Vector3.ZERO
	var head: Vector3 = f.human.joint_of("head").origin
	var up: float = head.y - main.city.height(head.x, head.z)
	print("BODYSHAPES host: one hit as they were put down, 3 s on: head %.2f m over the ground, drawn %s, upper arm fell as %.3v, their own is %.3v" % [up, f.human.surface.is_visible_in_tree(), fell, own])
	if up > 0.7 or not f.human.surface.is_visible_in_tree() or f.human.surface.mesh == null:
		fails.append("somebody hit as they were put down does not lie there")
	if arm == null or not fell.is_equal_approx(own):
		fails.append("somebody hit as they were put down fell with a body that is not theirs")


## Two kinds of person whose outfit cannot be made into a body, on this machine alone: files of their own, the figure otherwise the street's.
func _bad_kinds() -> void:
	var good: String = FileAccess.get_file_as_string(Mods.dir_of("base").path_join("models/people/02.json"))
	for kind: String in BAD:
		var folder := "../../.test/bodyshapes_%s/%s" % [who, kind.get_slice(":", 1)]
		var there := ProjectSettings.globalize_path(Mods.dir_of("base").path_join(folder)).simplify_path()
		DirAccess.make_dir_recursive_absolute(there)
		var f := FileAccess.open(there.path_join("01.json"), FileAccess.WRITE)
		f.store_string(good.left(400) if kind == "base:bad_outfit" else good.replace("\"chest\"", "\"chess\""))
		f.close()
		var figure: Dictionary = Mods.data("figures")["base:person"].duplicate(true)
		figure["human_rig"]["folder"] = folder
		figure["human_rig"]["count"] = 1
		Mods.data("figures")[kind] = figure
		var def: Dictionary = Mods.defs["base:pedestrian"].duplicate(true)
		def["id"] = kind
		def["figure"] = kind
		def["no_ambient"] = true
		Mods.defs[kind] = def


## Each of them put down as the street does, then a second and a third, the third wanted at once: drawn as the plain model within
## BODY_MS, and the shape tried once, not every frame.
func _bad_ones() -> void:
	var tried := {}                        # kind -> times a job for it was begun
	var last := {}
	var out := {}                          # kind -> its people
	var me: Node3D = main.local_player()
	if who == "host":
		await _wait(4.0)                    # (the guest is here by then)
		for i in 3:
			for kind: String in BAD:
				main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), me.global_position + Vector3(-4.0 - i, 0.5, BAD.keys().find(kind) * 2.0)), "path": [], "transient": true, "body_later": i < 2, "pick": 70001})
			await _look_at_jobs(tried, last, 1.0)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 60000:
		await _look_at_jobs(tried, last, 0.05)
		out.clear()
		for n: Node in get_tree().get_nodes_in_group("npcs"):
			if BAD.has(str(n.get("def_id"))):
				out[n.def_id] = out.get(n.def_id, []) + [n]
		if out.size() == 2 and out.values().all(func(l: Array) -> bool: return l.size() == 3):
			break
	await _look_at_jobs(tried, last, BODY_MS / 1000.0)
	for kind: String in BAD:
		var here: Array = out.get(kind, []).filter(func(n: Variant) -> bool: return is_instance_valid(n))
		var plain := here.filter(func(n: Node) -> bool: return not n.figure.body_to_come() and n.figure.human == null and n.figure._model.is_visible_in_tree()).size()
		print("BODYSHAPES %s: %s (%s): %d put down, %d of them drawn as the plain model; the shape tried %d times on another thread" % [who, kind, BAD[kind], here.size(), plain, tried.get(kind, 0)])
		for n: Node in here:
			if n.figure.body_to_come() or n.figure.human != null or not n.figure._model.is_visible_in_tree():
				print("BODYSHAPES %s: not so: %s, still to come %s, a body %s, model shown %s, person shown %s, %.0f m off" % [who, n.name, n.figure.body_to_come(), n.figure.human != null, n.figure._model.visible, n.visible, n.global_position.distance_to(me.global_position)])
		if here.size() != 3 or plain != 3:
			fails.append("%d of 3 people whose outfit cannot be made (%s) are not drawn at all" % [3 - plain, BAD[kind]])
		if tried.get(kind, 0) > 1:
			fails.append("an outfit that cannot be made (%s) was tried %d times" % [BAD[kind], tried[kind]])
	if who == "host":
		await _wait(6.0)
		for kind in out:
			for n in out[kind]:
				if is_instance_valid(n):
					n.queue_free()


## Watches for `secs` which jobs are out: every new one for a bad outfit is counted.
func _look_at_jobs(tried: Dictionary, last: Dictionary, secs: float) -> void:
	var t0 := Time.get_ticks_msec()
	while true:
		for key: String in (Kept.making if Kept.get("making") != null else {}):
			for kind: String in BAD:
				if key.contains("/" + kind.get_slice(":", 1) + "/") and not is_same(last.get(kind), Kept.making[key]):
					last[kind] = Kept.making[key]
					tried[kind] = tried.get(kind, 0) + 1
		if Time.get_ticks_msec() - t0 >= secs * 1000.0:
			return
		await get_tree().process_frame


## Somebody of the street whose shape is not there yet.
func _somebody(at: Vector3) -> Node3D:
	for i in 200:
		var n: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "body_later": true, "pick": 70000 + randi() % 100000})
		if n != null and _is_waiting(n):
			return n
		if n != null:
			n.queue_free()
	return null


## More shapes than the limit are met: the longest unused go, and their meshes with them; nobody's own goes while they wear it.
func _limit() -> void:
	var folder: String = Mods.dir_of("base").path_join("models/people")
	var allowed := int(Mods.data("figures")["base:person"]["human_rig"]["keep_shapes"])
	var first: WeakRef = null
	for i in allowed + 10:
		var item: Dictionary = Geometry.load_design(folder, 2, {}, false, [], Vector2(0.5, 0.1 + 0.001 * i))
		if first == null:
			first = weakref(item.near)
		item = {}
		if i % 5 == 0:
			await get_tree().process_frame
	var worn := 0
	var lost := 0
	for n: Node in get_tree().get_nodes_in_group("npcs"):
		var f: Variant = n.get("figure")
		if f == null or f.body_to_come() or f.human == null:
			continue
		worn += 1
		var there := false
		for key in Kept.cache:
			there = there or is_same(Kept.cache[key], f.human.design)
		if not there:
			lost += 1
	print("BODYSHAPES host: %d shapes kept (%d allowed), %d let go so far; %d people out, %d of them wearing one that was let go; the longest unused is %s" % [Kept.cache.size(), allowed,
			Kept.told["let_go"], worn, lost, "gone" if first.get_ref() == null else "still in memory"])
	if Kept.cache.size() > allowed:
		fails.append("%d shapes are kept, %d are allowed" % [Kept.cache.size(), allowed])
	if lost > 0:
		fails.append("%d people wear a shape that was let go" % lost)
	if first.get_ref() != null:
		fails.append("a shape nobody has used for %d others is still in memory" % allowed)
