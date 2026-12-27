extends "res://tools/oxgate_field_gate.gd"
## A one-off try (not committed): the stone courses on the downstream terraces in East4. A walker is dropped on each course
## of one riser, walks and jumps at the riser from the shelf below, and walks along its foot.
const SQUARE := Vector2i(68, -48)
const U := -18.0                 # a place along the lowest-numbered bay, clear of its trees
const V := 60.05                 # where the shelves begin, out from the bank frame
var thing: Node3D


func run() -> void:
	main = get_parent()
	tag = "TERR"
	get_tree().create_timer(300.0).timeout.connect(func():
		print("TERR: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var root: Node = await _go(SQUARE, Vector2(0, 0))
	var found := root.find_children("DownstreamTerraces", "Node3D", true, false) if root != null else []
	if not _say(found.size() == 1, "the terraces are built here"):
		return _done()
	thing = found[0]
	# (never from high up: a fall of 30 m kills, and the walker comes back at the hospital)
	_stand(V + 12.0)
	await _wait(4.0)
	var waited := 0.0
	while waited < 90.0:
		if _high(U, V + 2.2) > _land(V + 2.2) + 1.0:
			break
		await _wait(0.5)
		waited += 0.5
	_say(waited < 90.0, "the upper shelf is solid here after %.1f s; upper %.2f, below %.2f, land under them %.2f and %.2f, the terraces stand at %s" % [waited, _high(U, V + 2.2), _high(U, V + 6.8), _land(V + 2.2), _land(V + 6.8), thing.global_position.snapped(Vector3.ONE * 0.1)])
	# does a shelf hold somebody at all
	for spot: Array in [["the upper shelf's middle", V + 2.2, _high(U, V + 2.2) + 0.5], ["the shelf below's middle", V + 6.8, _high(U, V + 6.8) + 0.5]]:
		_hold(thing.to_global(Vector3(U, float(spot[2]), float(spot[1]))))
		await _wait(3.0)
		var at := thing.to_local(me.global_position)
		var w := thing.to_global(Vector3(U, 0, float(spot[1])))
		print("TERR note: dropped from %.1f onto %s: feet end at %.2f, %.2f out, u %.2f (on floor %s); solid top %.2f, the land there %.2f" % [spot[2], spot[0], at.y, at.z, at.x, me.is_on_floor(), _high(U, float(spot[1])), main.city.height(w.x, w.z)])
	# the riser under the upper shelf of this bay: its solid face is at V + 4.5 out, the courses in front of it
	var face := V + 4.5
	var top := _high(U, face - 2.0)
	var low := _high(U, face + 1.5)
	print("TERR note: upper shelf at %.2f, shelf below at %.2f, ground under %s, in the terraces' metres" % [top, low, thing.global_position.snapped(Vector3.ONE * 0.1)])
	for j in 3:
		var out := face + 0.12 * (3 - j) - 0.05 - (0.0 if j == 2 else 0.02)
		var want := low + 0.57 * (j + 1)
		_hold(thing.to_global(Vector3(U, want + 0.5, out)))
		await _wait(2.0)
		var at := thing.to_local(me.global_position)
		print("TERR note: dropped onto course %d (drawn top %.2f) at %.2f out: feet end at %.2f, %.2f out" % [j + 1, want, out, at.y, at.z])
		_say(at.y > want - 0.1, "somebody who drops onto course %d is held there or above (the ledges are 12 cm wide, a walker 70)" % [j + 1])
	_hold(thing.to_global(Vector3(U, low + 0.3, face + 1.8)))
	await _wait(1.0)
	var high := await _push(Vector3(U, 0, face - 1.5), 7.0, true)
	var end := thing.to_local(me.global_position)
	print("TERR note: jumping at the riser from the shelf below for 7 s: highest %.2f, ends at %.2f up, %.2f out (upper shelf %.2f)" % [high, end.y, end.z, top])
	# along the riser's foot, pressed into it
	for side: float in [-1.0, 1.0]:
		_hold(thing.to_global(Vector3(U - side * 4.0, low + 0.3, face + 0.8)))
		await _wait(1.0)
		await _push(Vector3(U + side * 4.0, 0, face - 0.6), 6.0, false)
		end = thing.to_local(me.global_position)
		print("TERR note: walked 8 m along the foot of the riser, pressed into it, going %s: ends at u %.2f (aim %.2f), %.2f up, %.2f out" % ["up u" if side > 0 else "down u", end.x, U + side * 4.0, end.y, end.z])
		_say(absf(end.x - (U + side * 4.0)) < 0.4 and end.y > low - 0.1, "walking along the riser's foot, pressed into it, goes all the way")
		_say(end.z > face + 0.55, "and keeps the walker outside the drawn stone (%.2f out from the riser's face)" % [end.z - face])
	# from the ground beyond the lowest riser
	var out0 := V + 9.0 + 1.6
	var ground := _high(U, out0)
	_hold(thing.to_global(Vector3(U, ground + 0.3, out0)))
	await _wait(1.0)
	var climbed := await _push(Vector3(U, 0, V + 1.0), 12.0, true)
	end = thing.to_local(me.global_position)
	print("TERR note: from the ground (%.2f) %.1f m out, walking in and jumping for 12 s: highest %.2f, ends at %.2f up, %.2f out" % [ground, out0, climbed, end.y, end.z])
	_hold(thing.to_global(Vector3(U, ground + 0.3, out0)))
	await _wait(1.0)
	var walked := await _push(Vector3(U, 0, V + 1.0), 10.0, false)
	end = thing.to_local(me.global_position)
	print("TERR note: from the ground without jumping: highest %.2f, ends at %.2f up, %.2f out" % [walked, end.y, end.z])
	_done()


## The land under a place, in the terraces' metres.
func _land(v: float) -> float:
	var w := thing.to_global(Vector3(U, 0, v))
	return thing.to_local(Vector3(w.x, main.city.height(w.x, w.z), w.z)).y


func _stand(v: float) -> void:
	_hold(thing.to_global(Vector3(U, _land(v) + 0.3, v)))


## The solid's top at a place in the terraces' metres (a ray from well above).
func _high(u: float, v: float) -> float:
	var a := thing.to_global(Vector3(u, 45.0, v))
	var ray := PhysicsRayQueryParameters3D.create(a, a - Vector3.UP * 90.0, 1)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(ray)
	return thing.to_local(hit["position"]).y if hit.has("position") else -999.0


## The walk key held towards a place, jump pressed again and again if asked. The highest the feet stood on a floor.
func _push(to: Vector3, secs: float, jump: bool) -> float:
	var goal := _flat(thing.to_global(to))
	Input.action_press("move_fwd")
	var t := 0.0
	var tick := 0
	var best := -999.0
	while t < secs:
		var d := goal - _flat(me.global_position)
		if d.length() < 0.3:
			break
		me.rotation.y = atan2(-d.x, -d.y)
		if jump:
			tick += 1
			if tick % 30 == 0:
				Input.action_press("jump")
			elif tick % 30 == 3:
				Input.action_release("jump")
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if me.is_on_floor():
			best = maxf(best, thing.to_local(me.global_position).y)
	Input.action_release("move_fwd")
	Input.action_release("jump")
	await _wait(1.0)
	return best
