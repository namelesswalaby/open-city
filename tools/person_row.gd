extends "res://tools/person_look.gd"
## The new people in one row beside one of today's: the same spot, camera, light and weather for all of them, and what
## sixty of each cost in one street. Solo region, in a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/person_row.tscn -- --solo --map=base:region --no-capture --look=stand,walk,sit,fall
## --look= stand, walk, fall (all in one row, out in the road where there is room), sit (each beside today's on the same bench),
## crowd (sixty of today's, of each new kind, and of the new kinds mixed, in turn, twice each).
## --look-row= the new kinds, commas between. Everything else is tools/person_look.gd's. Ends PERSON_LOOK: DONE.
var row := ["base:town_woman", "base:town_man", "base:town_older_woman"]
var tag := ""                                        # in front of a picture's name
var moved := false


## Out into the road, once: the pavement is too narrow for four abreast.
func ready_row() -> void:
	if moved:
		return
	moved = true
	row = Array(arg("look-row", ",".join(PackedStringArray(row))).split(",", false))
	spot += face.cross(Vector3.UP).normalized() * 4.0
	spot.y = main.city.stand_on(spot)
	print("PERSON_LOOK row at ", spot, ": today's, ", ", ".join(PackedStringArray(row)))


func shot(name: String, wait := 4) -> void:
	await super.shot(tag + name, wait)


## Today's on the camera's left, then the new ones.
func pair(gap := 0.9, walk_to := Vector3.ZERO) -> Array:
	if tag != "":
		return super.pair(gap, walk_to)
	var side := face.cross(Vector3.UP).normalized()
	var kinds: Array = ["base:pedestrian"] + row
	var people := []
	for i in kinds.size():
		var at: Vector3 = spot + side * gap * ((kinds.size() - 1) * 0.5 - i)
		people.append(person(kinds[i], at, pick_for(old_style) if i == 0 else 1, walk_to))
	return people


func stand() -> void:
	ready_row()
	var people := pair()
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(40)
	for w in people:
		w.set_physics_process(false)
		w.freeze = true
	await frames(30)
	var mid := spot + Vector3.UP * 0.95
	var turns := [["front", 0.0], ["quarter", -PI * 0.25], ["side", PI * 0.5], ["back", PI]]
	for t in turns:
		for w in people:
			w.rotation.y = atan2(face.x, face.z) + t[1]
		await frames(20)
		look(mid + face * 3.0 + Vector3.UP * 0.45, mid, 50.0)
		await shot("stand_%s_03m" % t[0])
		look(mid + face * 10.0 + Vector3.UP * 0.65, mid, 50.0)
		await shot("stand_%s_10m" % t[0])
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(20)
	for i in people.size():
		var head := head_of(people[i])
		look(head + face * 0.95 + face.cross(Vector3.UP).normalized() * 0.25 + Vector3.UP * 0.02, head + Vector3.UP * 0.04, 34.0)
		await shot("face_%d" % i)
	for w in people:
		w.queue_free()
	await frames(3)


func walk() -> void:
	ready_row()
	await super.walk()


func sit() -> void:
	for kind in row:
		new_kind = kind
		tag = kind.get_slice(":", 1) + "_"
		await super.sit()
	tag = ""


## All four thrown over backwards at once with today's fall: in the air, on the ground from far and near, then getting up.
func fall() -> void:
	ready_row()
	var people := pair(1.4)
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(50)
	var mid := spot + Vector3.UP * 0.5
	look(mid + face * 3.4 + Vector3.UP * 1.0, mid - face * 0.6, 50.0)
	for w in people:
		w.thrown(w.global_position + face, -face * 3.2 + Vector3.UP * 1.5, 7.0, 0.0)
	for i in 4:
		await frames(9)
		await shot("fall_air_%d" % i, 1)
	await get_tree().create_timer(2.2).timeout
	mid = middle(people)
	for d in [3.0, 10.0]:
		look(mid + face * (d + 0.6) + Vector3.UP * (1.3 if d < 4.0 else 1.6), mid, 50.0)
		await shot("fall_down_%02dm" % int(d), 1)
	look(mid + Vector3.UP * 4.2 + face * 0.6, mid, 50.0)
	await shot("fall_down_above", 1)
	for i in people.size():
		var at: Vector3 = head_of(people[i]).lerp(people[i].global_position, 0.6)
		look(at + face * 0.9 + Vector3.UP * 1.5, at, 50.0)
		await shot("fall_near_%d" % i, 1)
		print("PERSON_LOOK fall ", i, " still down for ", snappedf(people[i].knocked, 0.01), " s")
	look(mid + face * 3.6 + Vector3.UP * 1.0, mid, 50.0)
	for n in 4:
		await get_tree().create_timer(0.6).timeout
		await shot("fall_rise_%d" % n, 1)
	for w in people:
		w.queue_free()
	await frames(3)


## The processor's load beside every number: three averages, over one, five and fifteen minutes.
func measure() -> Dictionary:
	var m: Dictionary = await super.measure()
	var said := []
	OS.execute("/usr/sbin/sysctl", ["-n", "vm.loadavg"], said)
	m["load"] = str(said[0]).strip_edges() if not said.is_empty() else "not read"
	return m


## Sixty of today's, sixty of each new kind and sixty of the new kinds mixed, in turn, twice each, in the same sixty places:
## standing before the camera, and walking 34 m off. Which model is drawn is the rig's own choice.
func crowd() -> void:
	ready_row()
	Engine.max_fps = 0
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var kinds := [["today", ["base:pedestrian"]]]
	for kind in row:
		kinds.append([kind.get_slice(":", 1), [kind]])
	kinds.append(["mixed", row])
	var side := face.cross(Vector3.UP).normalized()
	var mid := spot
	var today := pick_for(old_style)
	for view in [["standing", 9.5, 4.2, false], ["walking", 34.0, 9.0, true]]:
		look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
		await get_tree().create_timer(12.0).timeout      # until the city has finished arriving round this camera
		for turn in 2:
			for kind in kinds:
				var empty: Dictionary = await measure()
				var people := []
				for i in 60:
					var at: Vector3 = mid + side * ((i % 10) - 4.5) * 0.95 - face * (int(i / 10.0) - 2.5) * 1.1
					var which: String = kind[1][i % kind[1].size()]
					var w := person(which, at, today if which == "base:pedestrian" else 1, -face * 80.0 if view[3] else Vector3.ZERO)
					w.rotation.y = atan2(-face.x, -face.z) if view[3] else atan2(face.x, face.z)
					people.append(w)
				await frames(50)
				if not view[3]:
					for w in people:
						w.set_physics_process(false)
						w.freeze = true
				await frames(40)
				if view[3]:
					var m0 := middle(people)
					look(m0 + face * view[1] + Vector3.UP * view[2], m0 + Vector3.UP * 0.6, 50.0)
				var m: Dictionary = await measure()
				var far := 0
				var drawn := {}                          # triangles of the model each of them really wears now: how many wear it
				for w in people:
					far += 1 if w.figure.human.distant else 0
					var mesh: Mesh = w.figure.human.surface.mesh
					var n := 0
					for f in mesh.get_surface_count():
						var inside: PackedInt32Array = mesh.surface_get_arrays(f)[Mesh.ARRAY_INDEX]
						n += int(inside.size() / 3.0)
					drawn[n] = int(drawn.get(n, 0)) + 1
				print("PERSON_LOOK crowd %s %s run %d: %d of 60 on the far model; triangles of the models measured (how many people wear each): %s; with 60: %s; empty: %s; over the empty street: %+.2f ms frame, %+.2f ms renderer on the processor, %+.2f ms on the card, %+d draw calls, %+d triangles" % [
					view[0], kind[0], turn + 1, far, drawn, m, empty, m.frame_ms - empty.frame_ms, m.render_cpu_ms - empty.render_cpu_ms, m.render_gpu_ms - empty.render_gpu_ms, m.calls - empty.calls, m.triangles - empty.triangles])
				if turn == 0:
					await shot("crowd_%s_%s" % [view[0], kind[0]])
				for w in people:
					w.queue_free()
				await frames(30)
				look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
	RenderingServer.viewport_set_measure_render_time(vp, false)
