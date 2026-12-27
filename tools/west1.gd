extends Node
## Check (Option C, West 1): the station the trains will pass through, proved on the real region.
##     host:  -- --host --west1 --map=base:region          (ends WEST1: PASS or FAIL; with --west1-pair it waits for a guest)
##     guest: -- --join=127.0.0.1 --west1 --map=base:region  (ends WEST1 guest: PASS or FAIL)
## Pictures, in a window: -- --solo --west1 --map=base:region --no-capture --west1-shots
##   envelope  nothing solid stands in either track's train envelope, 2.9 m wide and 4.5 m clear, mouth to mouth
##   strip     the 1.5 m of each platform beside the doors is clear for the platform's 80 m
##   bed       rails at 33.35: a ray down on each track meets them
##   walk      a body 1.8 m tall walks from the north platform up the stairs, over, down to the south and back
##   lifts     the same body rides each elevator up and down, called by its button's own press
## A guest then does all of it on its own machine, its lift calls answered by the host.
## Made faults (each must FAIL): --west1-break=posts (the six posts back beside the doors), --west1-break=floor
## (a floor slab left across the bed).

const D6 := Vector3(6198.73744, 0, -5303.72271)
const X := Vector3(0.985528318, 0, -0.169510871)
const Z := Vector3(0.169510871, 0, 0.985528318)
const PLATFORM := 34.35
const RAIL := 33.35
const UPPER := 39.35
const MID := 15.0

var main: Node
var fails := 0
var brk: Array = []
var shots := false


var guest_done := -1   # the guest's failures, once it has said
var pair := false


func run(m: Node) -> void:
	main = m
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--west1-break="):
			brk.append(arg.get_slice("=", 1))
		if arg == "--west1-pair":
			pair = true
		if arg == "--west1-shots":
			shots = true
	_run()


## West 1's own frame: u across the river bank, v downstream (art/branches_w1.py).
func at(u: float, v: float, y: float) -> Vector3:
	return D6 + X * (u - 18.0) + Z * (v - 10.0) + Vector3.UP * y


func _verdict(name: String, ok: bool, said: String) -> void:
	if not ok:
		fails += 1
	print("WEST1 %s: %s (%s)" % [name, "ok" if ok else "FAIL", said])


func _solid(u: float, v: float, y: float, size: Vector3) -> void:
	var b := StaticBody3D.new()
	add_child(b)
	b.global_transform = Transform3D(Basis(X, Vector3.UP, Z), at(u, v, y))
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	b.add_child(cs)


func _inside(u: float, v: float, y: float, size: Vector3) -> Array:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	q.transform = Transform3D(Basis(X, Vector3.UP, Z), at(u, v, y))
	q.collision_mask = 1
	# (the station as built: a train in it, and the people riding in its cars, are not the station in a train's way)
	return get_viewport().world_3d.direct_space_state.intersect_shape(q, 64).filter(func(h): return h["collider"] is StaticBody3D and not _is_car(h["collider"]))


static func _is_car(body: Object) -> bool:
	return body is Node and str((body as Node).name).begins_with("Train_")


@rpc("any_peer", "reliable")
func _said(n: int) -> void:
	guest_done = n


func _run() -> void:
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var guest := not multiplayer.is_server()
	if guest:
		while not Net.shared.get("west1_go", false):
			await get_tree().create_timer(0.5).timeout
	for i in 80:
		# Each machine sets its own player down on the south platform while the blocks load.
		me.teleport(at(4.0 if guest else 2.0, 36.0, PLATFORM + 0.2))
		await get_tree().create_timer(0.5).timeout
		if main.city.idle() and i > 8 and (shots or main.find_child("CrossingLiftNorth", true, false) != null):
			break
	var north: Node3D = main.find_child("CrossingLiftNorth", true, false)
	var south: Node3D = main.find_child("CrossingLiftSouth", true, false)
	if not shots and (north == null or south == null):
		print("WEST1%s: FAIL (West 1 never loaded, or has no crossing lifts)" % (" guest" if guest else ""))
		get_tree().quit(1)
		return
	if shots:
		await _shots(me)
		return
	if "posts" in brk:
		for u in [-20.0, 0.0, 18.0]:
			for v in [10.0, 20.0]:
				_solid(u, v, 40.0, Vector3(0.72, 11.3, 0.72))
	if "floor" in brk:
		_solid(10.0, MID, 34.15, Vector3(4.0, 0.4, 7.0))
	await get_tree().physics_frame
	await get_tree().physics_frame
	_envelope()
	_strip()
	_bed()
	await _walks()
	await _lift("lift_north", north, 3.0)
	await _lift("lift_south", south, 27.0)
	if guest:
		print("WEST1 guest: %s (%d failed)" % ["PASS" if fails == 0 else "FAIL", fails])
		_said.rpc_id(1, fails)
		await get_tree().create_timer(1.0).timeout
	else:
		# A guest that joins does the same, after us.
		if pair:
			for i in 240:
				if main.players.get_child_count() > 1:
					break
				await get_tree().create_timer(0.5).timeout
			await get_tree().create_timer(2.0).timeout
			for id in multiplayer.get_peers():
				var theirs: Node = main.players.get_node_or_null(str(id))
				if theirs != null:
					theirs.teleport.rpc_id(id, at(4.0, 36.0, PLATFORM + 0.2))
			await get_tree().create_timer(1.0).timeout
			Net.share("west1_go", true)
			for i in 600:
				if guest_done >= 0:
					break
				await get_tree().create_timer(0.5).timeout
			_verdict("guest", guest_done == 0, "the guest reported %d failures" % guest_done)
		print("WEST1: %s (%d failed)" % ["PASS" if fails == 0 else "FAIL", fails])
	get_tree().quit(1 if fails else 0)


func _envelope() -> void:
	var hits: Array = []
	var looks := 0
	for track in [MID - 1.8, MID + 1.8]:
		var u := -83.0
		while u <= 83.0:
			looks += 1
			if not _inside(u, track, RAIL + 0.05 + 2.25, Vector3(2.0, 4.5, 2.9)).is_empty():
				hits.append("u %.0f v %.1f" % [u, track])
			u += 2.0
	_verdict("envelope", hits.is_empty(), "%d looks, %d with something solid: %s" % [looks, hits.size(), ", ".join(hits.slice(0, 6))])


func _strip() -> void:
	var hits: Array = []
	for v in [MID - 3.32 - 0.76, MID + 3.32 + 0.76]:
		var u := -36.6
		while u <= 41.25:
			# 2 m clear over the floor, from the edge out to 1.5 m.
			if not _inside(u, v, PLATFORM + 0.05 + 1.0, Vector3(2.0, 2.0, 1.5)).is_empty():
				hits.append("u %.0f v %.1f" % [u, v])
			u += 2.0
	_verdict("strip", hits.is_empty(), "%d blocked: %s" % [hits.size(), ", ".join(hits.slice(0, 6))])


func _bed() -> void:
	var bad: Array = []
	var space := get_viewport().world_3d.direct_space_state
	for track in [MID - 1.8, MID + 1.8]:
		for u in [-80.0, -50.0, -20.0, 2.0, 30.0, 60.0, 80.0]:
			var from := at(u, track - 0.72, RAIL + 2.0)
			var ray := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 4.0, 1)
			var r := space.intersect_ray(ray)
			var past: Array[RID] = []
			while not r.is_empty() and _is_car(r.collider):
				past.append(r.rid)
				ray.exclude = past
				r = space.intersect_ray(ray)
			if r.is_empty() or absf(r.position.y - RAIL) > 0.03:
				bad.append("u %.0f: %s" % [u, "nothing" if r.is_empty() else "%.2f" % r.position.y])
	_verdict("bed", bad.is_empty(), "14 rays, %d off the rail: %s" % [bad.size(), ", ".join(bad.slice(0, 4))])


func _walker(start: Vector3) -> CharacterBody3D:
	var w := CharacterBody3D.new()
	w.collision_layer = 0
	w.collision_mask = 1
	w.floor_snap_length = 0.4
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.height = 1.8
	cap.radius = 0.3
	cs.shape = cap
	cs.position.y = 0.9
	w.add_child(cs)
	add_child(w)
	w.global_position = start
	return w


## Walk the body through the points [u, v, y]; "" or where and why it stopped.
func _go(w: CharacterBody3D, points: Array) -> String:
	for p in points:
		var goal := at(p[0], p[1], p[2])
		var best := INF
		var still := 0
		while true:
			var d := goal - w.global_position
			var flat := Vector3(d.x, 0, d.z)
			if flat.length() < 0.25:
				break
			var dir := flat.normalized() * 3.0
			w.velocity.x = dir.x
			w.velocity.z = dir.z
			w.velocity.y = 0.0 if w.is_on_floor() else w.velocity.y - 9.8 / 60.0
			w.move_and_slide()
			await get_tree().physics_frame
			if flat.length() < best - 0.02:
				best = flat.length()
				still = 0
			else:
				still += 1
			if still > 180:
				return "stuck %.1f m short of u %.1f v %.1f, at height %.2f" % [flat.length(), p[0], p[1], w.global_position.y]
		for i in 20:
			w.velocity = Vector3(0, -2, 0)
			w.move_and_slide()
			await get_tree().physics_frame
		if absf(w.global_position.y - p[2]) > 0.3:
			return "at u %.1f v %.1f it stands at %.2f, not %.2f" % [p[0], p[1], w.global_position.y, p[2]]
	return ""


func _walks() -> void:
	var w := _walker(at(14.0, 3.0, PLATFORM + 0.1))
	var over := [[19.5, 3.0, PLATFORM], [28.8, 3.0, UPPER], [30.0, 4.0, UPPER], [30.0, 26.0, UPPER], [28.8, 27.0, UPPER],
			[19.5, 27.0, PLATFORM], [14.0, 27.0, PLATFORM]]
	var said := await _go(w, over)
	_verdict("walk_over", said.is_empty(), "north platform to south by the crossing" if said.is_empty() else said)
	var back := over.duplicate()
	back.reverse()
	back.append([14.0, 3.0, PLATFORM])
	said = await _go(w, back)
	_verdict("walk_back", said.is_empty(), "south platform to north by the crossing" if said.is_empty() else said)
	w.queue_free()


func _ride(lift: Node3D, level: int, w: CharacterBody3D = null) -> bool:
	lift.press(level)
	var want := 0.0 if level == 0 else float(lift.travel)
	for i in 1800:
		# A standing body keeps taking its floor's motion only while it moves.
		if w != null:
			w.velocity = Vector3(0, -2, 0)
			w.move_and_slide()
		await get_tree().physics_frame
		if absf(lift.car.position.y - want) < 0.01 and lift.open_at(lift.now(), level) > 0.95:
			return true
	return false


func _lift(name: String, lift: Node3D, v: float) -> void:
	var w := _walker(at(30.0, v, PLATFORM + 0.1))
	var said := ""
	if not await _ride(lift, 0):
		said = "the car never came to the platform"
	if said.is_empty():
		said = await _go(w, [[31.0, v, PLATFORM], [33.75, v, PLATFORM]])
	if said.is_empty() and not await _ride(lift, 1, w):
		said = "the car never reached the top"
	if said.is_empty() and absf(w.global_position.y - UPPER) > 0.2:
		said = "the rider was left at %.2f" % w.global_position.y
	if said.is_empty():
		said = await _go(w, [[31.0, v, UPPER], [30.0, v, UPPER]])
	if said.is_empty():
		said = await _go(w, [[31.0, v, UPPER], [33.75, v, UPPER]])
	if said.is_empty() and not await _ride(lift, 0, w):
		said = "the car never came down"
	if said.is_empty():
		said = await _go(w, [[31.0, v, PLATFORM], [30.0, v, PLATFORM]])
	_verdict(name, said.is_empty(), "up to the crossing and down again" if said.is_empty() else said)
	w.queue_free()


func _shots(me: Node3D) -> void:
	const Weather := preload("res://core/weather.gd")
	me.visible = false
	var ui = main.get("hud")
	if ui is CanvasItem or ui is CanvasLayer:
		ui.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	cam.fov = 68
	var views := [
		["platform", at(-14, 22.2, 36.0), at(12, 16, 37.0)],
		["cafe", at(9, 21.0, 36.0), at(6.5, 29, 36.2)],
		["crossing", at(4, 6.5, 36.0), at(30, 18, 37.6)],
		["balcony", at(29.5, 12, 41.0), at(-8, 16, 35.0)],
		["north", at(-36, 8.5, 36.0), at(-8, 14, 36.0)],
		["mouth", at(-55, 9.5, 36.3), at(-84, 15, 35.5)],
		["lift", at(24, 34, 36.2), at(34, 27, 36.8)],
		["lakewalk", at(26, 7.5, 36.0), at(36, -8, 36.6)],
	]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/west1"))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for hour in [14.0, 22.3]:
		Rules.set_value("base:time_of_day", hour)
		await get_tree().create_timer(3.0).timeout
		for view in views:
			cam.look_at_from_position(view[1], view[2])
			for i in 30:
				await RenderingServer.frame_post_draw
			var file := "res://.test/west1/%s_%s.jpg" % [view[0], "day" if hour < 18 else "night"]
			get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(file), 0.9)
			print("SHOT %s draws=%d prims=%d fps=%.0f" % [file.get_file(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
					RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), Engine.get_frames_per_second()])
	main.quit_quietly()
