extends Node
## Check: the people standing in a train's car stand on its floor, clear of its grab rails, in its
## door bays (item 210; walaby and a playtester, playing together, 2026-12-07 evening: "the person
## is floating ... their feet are off the ground ... in front of the bench ... the pole above the
## bench where people would grab normally is going through the NPC's head"). The host alone, on
## the region (every line of the game):
##     -- --host --metroriders --map=base:region --port=24611
## Verdicts, over every line (core/trains.gd's circuits) and every car of its trains:
##   spots   every place a car's kind gives its people (core/trains.gd, stand_spots, which holds
##           the spots of every car k, rider_spots) is clear in the car's own model (its
##           triangles, read from the model file as built by art/): no part of it within the body
##           of the tallest person of the line's kind (its "height" times the top of "build"
##           height, a cylinder of its radius times the top of "build" width, from 5 cm over the
##           floor to HEAD_CLEAR over the head), and no bench ("seat" or "seat_frame") within a
##           seated rider's knees (LEGS m across the car from the body's edge, at the seat's height)
##   feet    a train's worth of cars of each line made as play makes them (core/trains.gd,
##           _make_car and _make_riders), its people posed by core/npc.gd: every one's figure, its
##           meshes as drawn, has its lowest point within FEET_TOL of the car's floor
##   heads   the same people as drawn: no part of the car's model within their figure's head
##           (segments up through it, from HEAD under the figure's top to HEAD_CLEAR over it), each
##           standing on a spot of the car's kind, as many as the line puts in each car
## Made faults: --metroriders-break=feet (core/npc.gd poses a person aboard 0.95 m over the floor
## whatever their height, as before item 210): feet FAILS. --metroriders-break=spots (core/trains.gd
## stands them on item 204's spots, in front of the benches under the rails): spots and heads FAIL.
## Ends with METRORIDERS: PASS or METRORIDERS: FAIL.

const Aboard := preload("res://core/aboard.gd")
const HEAD_CLEAR := 0.05     # m of air kept over the tallest head
const HEAD := 0.3            # m from the crown down that is the head, for "heads"
const LEGS := 0.55           # m a seated rider's knees reach out from the bench's front
const FEET_TOL := 0.03       # m a figure's soles may be off the floor
const AT := Vector3(-600.0, 520.0, -600.0)     # where the cars are made: high over the region, away from its rides
const N := 900               # the train number given to the cars made here (no line runs so many)

var main: Node
var trains: Node
var failed: Array = []
var said := 0


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	if trains.circuits.is_empty():
		print("METRORIDERS: FAIL (no line came up)")
		get_tree().quit()
		return
	await get_tree().create_timer(3.0).timeout       # (every line up, not only the first)
	print("METRORIDERS: lines %s, running %s" % [trains.lines.list.keys(), trains.circuits.keys()])
	var spot_text: Array = []
	var spot_bad: Array = []
	var feet_text: Array = []
	var feet_bad: Array = []
	var head_text: Array = []
	var head_bad: Array = []
	var li := 0
	for line: String in trains.circuits:
		var c: Dictionary = trains.circuits[line]
		var car: Dictionary = c["car"]
		var form: Dictionary = trains.lines.list[line]["form"]
		var ab: Dictionary = form.get("aboard", {}) if form.get("aboard") is Dictionary else {}
		var each := int(ab.get("each_car", 0))
		var kind := str(ab.get("kind", "base:pedestrian"))
		if main.get("staff_line") != null:      # (item 355: a staff line's riders are its uniform kind, and ride at shift times: made here for one)
			main.staff_line.hour_override = 8.5
			var rk: Array = main.staff_line.rider_kind(form, 8.5)
			kind = str(rk[0])
			each = int(rk[1])
		var def: Dictionary = Mods.defs.get(kind, {})
		var build: Dictionary = def.get("build", {})
		var tall := float(def.get("height", 1.7)) * _top(build.get("height", [1.0, 1.0]))
		var r := float(def.get("radius", 0.3)) * _top(build.get("width", [1.0, 1.0]))
		var fl := float(car["floor"])
		var meshes := _car_meshes(car)
		if meshes.is_empty():
			spot_bad.append("%s: no model to look in" % line)
			continue
		var solid: TriangleMesh = meshes["solid"]
		var seat: TriangleMesh = meshes["seat"]
		var spots: Array = trains.stand_spots(car)
		# feet and heads: a train's worth of cars, made and peopled as in play
		var bodies: Array = []
		for k in int(c["cars"]):
			var body: AnimatableBody3D = trains._make_car(car, false, false)
			body.name = "Train_%s_%d_%d" % [line, N, k]
			trains.add_child(body)
			body.global_transform = Transform3D(Basis(), AT + Vector3(li * 40.0, 0.0, k * (float(car["length"]) + 4.0)))
			bodies.append(body)
		var was_seated: bool = trains.break_seated
		trains.break_seated = true          # (item 205: riders sit first; these are made all standing, to judge where people stand. tools/train_seats.gd judges the seated)
		var riders: Array = trains._make_riders(line, N, bodies)
		trains.break_seated = was_seated
		for i in 20:
			await get_tree().physics_frame
		var worst_feet := 0.0
		var looked := 0
		for npc in riders:
			if not is_instance_valid(npc):
				continue
			var body: Node3D = Aboard.find(get_tree(), str(npc.aboard))
			if body == null or npc.figure == null:
				head_bad.append("%s: %s has no car or no figure" % [line, npc.name])
				continue
			var box := _drawn_box(npc.figure)
			if box.size == Vector3.ZERO:
				feet_bad.append("%s: %s's figure has no meshes" % [line, npc.name])
				continue
			looked += 1
			var floor_y: float = (body.global_transform * Vector3(0.0, fl, 0.0)).y
			var off := box.position.y - floor_y
			worst_feet = maxf(worst_feet, absf(off))
			if absf(off) > FEET_TOL:
				feet_bad.append("%s %s: soles %+.3f m off the floor" % [line, npc.name, off])
			var local: Vector3 = body.global_transform.affine_inverse() * (npc as Node3D).global_position
			var top := box.end.y - floor_y
			var hit := _body_hit(solid, Vector3(local.x, fl + top - HEAD, local.z), 0.12, HEAD)
			if hit >= 0.0:
				hit += top - HEAD
			if hit >= 0.0:
				head_bad.append("%s %s at (%.2f, %.2f), %.2f m tall as drawn: the car's model %.2f m over the floor" % [line, npc.name, local.x, local.z, top, hit])
			var at: Vector3 = npc.aboard_at
			if not spots.has(Vector2(at.x, at.z)):
				head_bad.append("%s %s stands at (%.2f, %.2f), not a spot of the car's kind" % [line, npc.name, at.x, at.z])
		var want: int = 0
		for k in bodies.size():
			want += trains.rider_spots(car, each, k).size()
		if riders.size() != want or looked != want:
			head_bad.append("%s: %d people made, %d looked at, %d wanted" % [line, riders.size(), looked, want])
		var drawn_tallest := _tallest(riders, bodies, fl)
		feet_text.append("%s: %d people in %d cars, soles at worst %.3f m off the floor (%.2f)" % [line, looked, bodies.size(), worst_feet, FEET_TOL])
		head_text.append("%s: %d looked at, none meets the car's model, the tallest drawn %.2f m" % [line, looked, drawn_tallest])
		# spots: the body the tallest of the kind, or the tallest drawn here if taller (hair, a hat)
		tall = maxf(tall, drawn_tallest)
		for s: Vector2 in spots:
			var hit := _body_hit(solid, Vector3(s.x, fl, s.y), r, tall)
			if hit >= 0.0:
				spot_bad.append("%s (%.2f, %.2f): the car's model %.2f m over the floor, in a %.2f m person's body" % [line, s.x, s.y, hit, tall])
			var knee := _seat_near(seat, Vector3(s.x, fl, s.y), r)
			if knee >= 0.0:
				spot_bad.append("%s (%.2f, %.2f): a bench %.2f m from the body's edge, where a seated rider's knees go" % [line, s.x, s.y, knee])
		for k in int(c["cars"]):
			for s in trains.rider_spots(car, each, k):
				if not spots.has(s):
					spot_bad.append("%s car %d: a rider's spot %s that is not one of the kind's" % [line, k, s])
		spot_text.append("%s: %d spots (seat faces %d), body %.2f m tall, %.2f m round" % [line, spots.size(), meshes["seat_faces"], tall, r])
		for npc in riders:
			if is_instance_valid(npc):
				npc.queue_free()
		for b in bodies:
			b.queue_free()
		li += 1
	_verdict("spots", spot_bad.is_empty() and not spot_text.is_empty(), "; ".join(spot_text) + (" -- " + "; ".join(spot_bad.slice(0, 6)) + (" (and %d more)" % (spot_bad.size() - 6) if spot_bad.size() > 6 else "") if not spot_bad.is_empty() else ""))
	_verdict("feet", feet_bad.is_empty() and not feet_text.is_empty(), "; ".join(feet_text) + (" -- " + "; ".join(feet_bad.slice(0, 6)) if not feet_bad.is_empty() else ""))
	_verdict("heads", head_bad.is_empty() and not head_text.is_empty(), "; ".join(head_text) + (" -- " + "; ".join(head_bad.slice(0, 6)) + (" (and %d more)" % (head_bad.size() - 6) if head_bad.size() > 6 else "") if not head_bad.is_empty() else ""))
	print("METRORIDERS: ", "PASS" if failed.is_empty() and said == 3 else "FAIL (%s)" % ", ".join(failed))
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()


func _top(span: Variant) -> float:
	if span is Array and not span.is_empty():
		return float(span[span.size() - 1])
	return float(span) if span != null else 1.0


func _tallest(riders: Array, bodies: Array, fl: float) -> float:
	var best := 0.0
	for npc in riders:
		if is_instance_valid(npc) and npc.figure != null:
			var body: Node3D = Aboard.find(get_tree(), str(npc.aboard))
			if body != null:
				best = maxf(best, _drawn_box(npc.figure).end.y - (body.global_transform * Vector3(0.0, fl, 0.0)).y)
	return best


## The car's model as its file has it (the materials' own names, before the game's look): every
## triangle, and the benches' alone. {} when the car names no model or it is not there.
func _car_meshes(car: Dictionary) -> Dictionary:
	var rel := str(car.get("model", ""))
	if rel == "":
		return {}
	var path := Mods.dir_of(str(car.get("_mod", "base"))).path_join(rel)
	if not FileAccess.file_exists(path):
		return {}
	var model: Node3D = Mods.model(path)
	if model == null:
		return {}
	var all := PackedVector3Array()
	var seats := PackedVector3Array()
	var stack: Array = [[model, Transform3D.IDENTITY]]
	while not stack.is_empty():
		var top: Array = stack.pop_back()
		var node: Node = top[0]
		var xf: Transform3D = top[1]
		if node is MeshInstance3D and (node as MeshInstance3D).mesh != null:
			var mesh: Mesh = (node as MeshInstance3D).mesh
			for i in mesh.get_surface_count():
				var arrays := mesh.surface_get_arrays(i)
				var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
				var mat: Material = mesh.surface_get_material(i)
				var mname := mat.resource_name.to_lower() if mat != null else ""
				var is_seat := mname.begins_with("seat")
				var count := idx.size() if not idx.is_empty() else verts.size()
				for j in count:
					var v: Vector3 = xf * verts[idx[j] if not idx.is_empty() else j]
					all.append(v)
					if is_seat:
						seats.append(v)
		for ch in node.get_children():
			if ch is Node3D:
				stack.append([ch, xf * (ch as Node3D).transform])
	model.free()
	return {"solid": _tri(all), "seat": _tri(seats), "seat_faces": seats.size() / 3}


func _tri(faces: PackedVector3Array) -> TriangleMesh:
	if faces.is_empty():
		faces = PackedVector3Array([Vector3(1e6, 1e6, 1e6), Vector3(1e6 + 1, 1e6, 1e6), Vector3(1e6, 1e6, 1e6 + 1)])
	var am := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = faces
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return am.generate_triangle_mesh()


## The lowest height over the floor (m) at which the model meets a standing body at `feet` (the
## car's space), `r` round and `tall` high, plus HEAD_CLEAR; -1 when it meets none. Segments up
## through its middle and round its edge (and half-way out).
func _body_hit(tm: TriangleMesh, feet: Vector3, r: float, tall: float) -> float:
	var best := -1.0
	var rings := [[0.0, 1], [r * 0.5, 8], [r, 16]]
	for ring: Array in rings:
		for i in int(ring[1]):
			var a := TAU * i / float(ring[1])
			var p := feet + Vector3(cos(a), 0.0, sin(a)) * float(ring[0])
			var hit: Dictionary = tm.intersect_segment(p + Vector3.UP * 0.05, p + Vector3.UP * (tall + HEAD_CLEAR))
			if not hit.is_empty():
				var h: float = Vector3(hit["position"]).y - feet.y
				best = h if best < 0.0 else minf(best, h)
	return best


## The distance from the body's edge (m) to a bench, looking across the car (along x, both ways)
## from round the body at three heights up to the seat's; -1 when none is within LEGS.
func _seat_near(tm: TriangleMesh, feet: Vector3, r: float) -> float:
	var best := -1.0
	for i in 16:
		var a := TAU * i / 16.0
		var edge := feet + Vector3(cos(a), 0.0, sin(a)) * r
		for h: float in [0.15, 0.3, 0.45]:
			for dir: float in [1.0, -1.0]:
				var p := edge + Vector3.UP * h
				var hit: Dictionary = tm.intersect_segment(p, p + Vector3(dir * LEGS, 0.0, 0.0))
				if not hit.is_empty():
					var d: float = absf(Vector3(hit["position"]).x - p.x)
					best = d if best < 0.0 else minf(best, d)
	return best


## The figure's meshes as drawn, in the world: their AABB together (zero when it has none).
func _drawn_box(figure: Node3D) -> AABB:
	var box := AABB()
	var any := false
	var stack: Array = [figure]
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		if node is MeshInstance3D and (node as MeshInstance3D).visible and (node as MeshInstance3D).mesh != null:
			var b: AABB = (node as MeshInstance3D).global_transform * (node as MeshInstance3D).get_aabb()
			if b.size != Vector3.ZERO:
				box = b if not any else box.merge(b)
				any = true
		for ch in node.get_children():
			stack.append(ch)
	return box


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: metroriders %s: %s" % ["ok" if ok else "FAIL", what, text])
