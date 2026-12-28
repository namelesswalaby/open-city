extends "res://tools/person_look.gd"
## The new people in one row beside one of today's: the same spot, camera, light and weather for all of them, and what
## sixty of each cost in one street. Solo region, in a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/person_row.tscn -- --solo --map=base:region --no-capture --look=stand,walk,sit,fall
## --look= stand, walk, fall (all in one row, out in the road where there is room), sit (each beside today's on the same bench),
## crowd (sixty of today's as the street mixes them, of each new kind, and of the new kinds mixed, in turn, twice each:
## first put down one after another, then standing, then walking; in a window, and as the first thing a run does).
## --look-row= the new kinds, commas between. Everything else is tools/person_look.gd's. Ends PERSON_LOOK: DONE.
const PaintedRig := preload("res://core/painted_rig.gd")
const Shapes := preload("res://core/human_geometry.gd")
var row := ["base:town_woman", "base:town_man", "base:town_older_woman"]
var tag := ""                                        # in front of a picture's name
var moved := false


## OC143 only. Main reads Mods.maps after this child becomes ready.
func _ready() -> void:
	var flags := OS.get_cmdline_user_args()
	if "--solo" in flags and "--map=base:region" in flags and (("--look=stand" in flags and "--oc129-feet-only" in flags) or "--look=walk" in flags):
		var probe: Dictionary = Mods.maps["base:region"].duplicate()
		probe["far_view"] = false
		Mods.maps["base:region"] = probe
		print("OC143 begin_ms=", Time.get_ticks_msec())
	super._ready()


## Out into the road, once: the pavement is too narrow for four abreast.
func ready_row() -> void:
	if moved:
		return
	moved = true
	row = Array(arg("look-row", ",".join(PackedStringArray(row))).split(",", false))
	if not OS.get_cmdline_user_args().has("--oc129-sidewalk"):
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
	await contact(people, "stand_feet")
	if OS.get_cmdline_user_args().has("--oc129-feet-only"):
		for w in people:
			w.queue_free()
		await frames(3)
		return
	var turns := [["front", 0.0], ["quarter", -PI * 0.25], ["side", PI * 0.5]]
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


# Record the actual loaded root, live metadata and edge response once per trial.
func _oc153_street() -> void:
	for key in [Vector2i(-75, 79), Vector2i(-75, 80)]:
		if not main.city.is_loaded(key):
			print("OC153_MISSING cell ", key)
			continue
		var root: Node3D = main.city.cell_at(key)["root"]
		var count := 0
		var local_count := 0
		for path in [^"Ways", ^"WaysPatterned"]:
			var node := root.get_node_or_null(path) as MeshInstance3D
			if node == null or not node.is_visible_in_tree() or not node.has_meta("shoe_strips"):
				continue
			var local := node.to_local(Vector3(-7480.0, 30.24, 7955.7))
			for piece in node.get_meta("shoe_strips"):
				count += 1
				if piece[0].has_point(Vector2(local.x, local.z)):
					local_count += 1
		print("OC153_CELL ", key.y, " ", root.get_instance_id(), " ", count, " ", local_count, " ", main.city.cell_at(key)["block_id"])
	for z in [7955.7, 7956.90, 7956.95, 7957.0, 7957.05, 7959.7]:
		var point := Vector3(-7480.0, 0, z)
		point.y = main.city.stand_on(point)
		print("OC153_EDGE ", z, " ", main.city.ways.shoe_rise(point) * 1000.0, " ", point.y)


# Normal NPC setup and physics. Both walk downhill from the south sidewalk across the kerb.
func walk() -> void:
	_oc153_street()
	face = Vector3.FORWARD
	spot = Vector3(-7480.0, 0.0, 7958.75)
	spot.y = main.city.stand_on(spot)
	row = ["base:town_woman"]
	var actors := pair(1.10, face * 10.0)
	var started := Time.get_ticks_msec()
	var last := 7960.0
	var taken := 0
	var curb := false
	var lane := false
	var focus := Vector3(-7480.0, 30.43, 7956.2)
	var faces := _street_faces(focus)
	print("OC153_WALK ", faces.size() / 3, " ", main.city.map.get("far_view", true))
	print("OC153_VERTS ", faces)
	for frame in 240:
		if taken >= 28 or Time.get_ticks_msec() - started > 4500:
			break
		var mid := middle(actors)
		mid.y = main.city.stand_on(mid) + 0.19
		look(mid + face * 2.55 + Vector3.UP * 0.15, mid, 45.0)
		await frames(1)
		var pos := middle(actors)
		if pos.z > 7958.45 or last - pos.z < 0.145:
			continue
		var label := "step_%02d" % taken
		if not curb and pos.z <= 7957.2:
			_oc153_save("curb", label)
			curb = true
		elif not lane and pos.z <= 7955.6:
			_oc153_save("lane", label)
			lane = true
		print("FOOT_CAM ", label, " eye=", cam.global_position, " target=", mid, " fov=", cam.fov, " viewport=", get_viewport().get_visible_rect().size, " triangles=", faces.size() / 3)
		_oc153_sample(actors, label, faces)
		last = pos.z
		taken += 1
		if pos.z < 7954.55:
			break
	print("OC153_END ", taken, " ", Time.get_ticks_msec() - started)
	for actor in actors:
		actor.queue_free()
	await frames(3)


func _oc153_save(which: String, label: String) -> void:
	var saved := get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(out.path_join(which + ".png")))
	print("OC153_SHOT ", which, " ", label, " ", saved)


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


func sixties() -> Array:
	var kinds := [["today", ["base:pedestrian"]]]
	for kind in row:
		kinds.append([kind.get_slice(":", 1), [kind]])
	kinds.append(["mixed", row])
	return kinds


## The steps the window really drew, for so many seconds: each one's length in milliseconds.
func steps(secs: float) -> Array:
	var out := []
	var began := Time.get_ticks_usec()
	var last := began
	while last - began < secs * 1000000.0:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		out.append((now - last) / 1000.0)
		last = now
	return out


func said(of: Array) -> String:
	if of.is_empty():
		return "none"
	var a := of.duplicate()
	a.sort()
	return "%d, middle %.1f ms, longest %.1f ms, %d of 12 ms or more" % [a.size(), a[int(a.size() / 2.0)], a[-1], a.filter(func(x): return x >= 12.0).size()]


## Sixty of a kind put down one after another before the camera, 12 drawn steps between them. For each person: the longest
## of those steps, and the time inside the call that puts them down. A body met for the first time in this run (one whose
## shape was not in core/human_geometry.gd's or core/painted_rig.gd's store yet) is told apart from the later ones.
func put_down(kinds: Array) -> void:
	var side := face.cross(Vector3.UP).normalized()
	look(spot + face * 9.5 + Vector3.UP * 4.2, spot + Vector3.UP * 0.6, 50.0)
	await get_tree().create_timer(2.0).timeout
	for i in 20:                                         # until the city has finished arriving, or a minute has gone
		var quiet: Array = await steps(3.0)
		if quiet.max() < 20.0:
			break
	print("PERSON_LOOK the empty street before the first of them: ", said(await steps(3.0)), "; the screen shows ", DisplayServer.screen_get_refresh_rate(), " pictures a second")
	for turn in 2:
		for kind in kinds:
			var before: Dictionary = await measure()
			var idle: Array = await steps(5.0)
			var people := []
			var firsts := {"step": [], "call": []}
			var later := {"step": [], "call": []}
			for i in 60:
				var at: Vector3 = spot + side * ((i % 10) - 4.5) * 0.95 - face * (int(i / 10.0) - 2.5) * 1.1
				var which: String = kind[1][i % kind[1].size()]
				var had: int = Shapes.Bodies.cache.size() + PaintedRig.skins.size()
				await RenderingServer.frame_post_draw
				var last := Time.get_ticks_usec()
				var w := person(which, at, i if which == "base:pedestrian" else 1)
				var call_ms := (Time.get_ticks_usec() - last) / 1000.0
				w.rotation.y = atan2(face.x, face.z)
				people.append(w)
				var longest := 0.0
				for n in 12:
					await RenderingServer.frame_post_draw
					var now := Time.get_ticks_usec()
					longest = maxf(longest, (now - last) / 1000.0)
					last = now
				var into: Dictionary = firsts if Shapes.Bodies.cache.size() + PaintedRig.skins.size() > had else later
				into.step.append(longest)
				into.call.append(call_ms)
				w.set_physics_process(false)             # (only the one being put down is awake)
				w.freeze = true
			var after: Dictionary = await measure()
			print("PERSON_LOOK putdown %s turn %d: idle steps before: %s; body met for the first time: longest step each: %s; the call: %s; body met before: longest step each: %s; the call: %s; load before %s, after %s" % [
				kind[0], turn + 1, said(idle), said(firsts.step), said(firsts.call), said(later.step), said(later.call), before.load, after.load])
			print("PERSON_LOOK putdown %s turn %d first bodies' steps: %s" % [kind[0], turn + 1, firsts.step.map(func(x): return snappedf(x, 0.1))])
			for w in people:
				w.queue_free()
			await frames(60)


## Sixty of today's, sixty of each new kind and sixty of the new kinds mixed, in turn, twice each, in the same sixty places:
## standing before the camera, and walking 34 m off. Which model is drawn is the rig's own choice.
func crowd() -> void:
	ready_row()
	Engine.max_fps = 0
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var kinds := sixties()
	var side := face.cross(Vector3.UP).normalized()
	var mid := spot
	kinds = [kinds[0], kinds[-1]]
	for view in [["standing", 9.5, 4.2, false], ["walking", 34.0, 9.0, true]]:
		look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
		await get_tree().create_timer(2.0).timeout      # until the city has finished arriving round this camera
		for turn in 1:
			for kind in kinds:
				var empty: Dictionary = await measure()
				var people := []
				for i in 60:
					var at: Vector3 = mid + side * ((i % 10) - 4.5) * 0.95 - face * (int(i / 10.0) - 2.5) * 1.1
					var which: String = kind[1][i % kind[1].size()]
					var w := person(which, at, i if which == "base:pedestrian" else 1, -face * 80.0 if view[3] else Vector3.ZERO)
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
						var arrays := mesh.surface_get_arrays(f)       # (some of today's bodies are kept without an index)
						var corners = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else arrays[Mesh.ARRAY_VERTEX]
						n += int(corners.size() / 3.0)
					drawn[n] = int(drawn.get(n, 0)) + 1
				print("PERSON_LOOK crowd %s %s run %d: %d of 60 on the far model; triangles of the models measured (how many people wear each): %s; with 60: %s; empty: %s; over the empty street: %+.2f ms frame, %+.2f ms renderer on the processor, %+.2f ms on the card, %+d draw calls, %+d triangles" % [
					view[0], kind[0], turn + 1, far, drawn, m, empty, m.frame_ms - empty.frame_ms, m.render_cpu_ms - empty.render_cpu_ms, m.render_gpu_ms - empty.render_gpu_ms, m.calls - empty.calls, m.triangles - empty.triangles])
				if turn == 0:
					await shot("crowd_%s_%s" % [view[0], kind[0]])
				print("PERSON_LOOK crowd %s %s run %d steps over 1 s with 60 there: %s" % [view[0], kind[0], turn + 1, said(await steps(1.0))])
				for w in people:
					w.queue_free()
				await frames(30)
				look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
	RenderingServer.viewport_set_measure_render_time(vp, false)


# Take a low shot across the same street. Measure the lowest skinned shoe vertices against the city's stand_on surface.
func contact(people: Array, label: String) -> void:
	var mid := middle(people)
	mid.y = main.city.stand_on(mid) + 0.19
	look(mid + face * 2.55 + Vector3.UP * 0.15, mid, 45.0)
	await shot(label, 2)
	# In the very same frame, use the road geometry already loaded for the picture.
	var faces := _street_faces(mid)
	if "--oc129-feet-only" in OS.get_cmdline_user_args():
		print("OC143 contact_ms=", Time.get_ticks_msec(), " far_view=", main.city.map.get("far_view", true), " far_cells=", main.city.far.size(), " far_ways=", main.city.far_ways.size())
		for key in [Vector2i(-75, 79), Vector2i(-75, 80)]:
			if main.city.is_loaded(key):
				var block: Dictionary = main.city.cell_at(key)
				var levels := PackedFloat32Array()
				for pad in block.get("pads", []):
					levels.append(pad[4])
				print("OC143 cell=", key, " id=", block["block_id"], " pad_y=", levels)
		print("OC143 ways_vertices=", faces)
	print("FOOT_CAM ", label, " eye=", cam.global_position, " target=", mid, " fov=", cam.fov, " viewport=", get_viewport().get_visible_rect().size, " triangles=", faces.size() / 3)
	_oc153_street()
	_oc153_sample(people, label, faces)


func _oc153_sample(people: Array, label: String, faces: PackedVector3Array) -> void:
	for j in people.size():
		var w: Node3D = people[j]
		var rig: Skeleton3D = w.figure.human
		var traces: Array = rig.get("oc153_trace")
		if traces.size() != 2:
			print("OC153_MISSING trace ", label, " ", j)
		for entry: Dictionary in traces:
			var report := entry.duplicate()
			report.merge({"label": label, "id": j, "npc": w.is_in_group("npcs"), "body": rig.get("floor_body") == w,
				"shot": Engine.get_process_frames(), "visible": rig.is_visible_in_tree(), "x": w.global_position.x, "z": w.global_position.z})
			print("OC153_TRACE ", JSON.stringify(report))
		var surface: MeshInstance3D = w.figure.human.surface
		var skin: Skin = surface.skin
		var transforms: Array[Transform3D] = []
		for bone in skin.get_bind_count():
			transforms.append(rig.get_bone_global_pose(skin.get_bind_bone(bone)) * skin.get_bind_pose(bone))
		var minimum := [1000.0, 1000.0]
		var shoe_points := [[], []]
		var left := rig.find_bone("shoe_l")
		var right := rig.find_bone("shoe_r")
		for si in surface.mesh.get_surface_count():
			var arr := surface.mesh.surface_get_arrays(si)
			var pts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var bones: PackedInt32Array = arr[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
			for v in pts.size():
				var which := -1
				for t in 4:
					var index := v * 4 + t
					var joint := skin.get_bind_bone(bones[index]) if weights[index] > 0.01 else -1
					if joint in [left, right]:
						which = 0 if joint == left else 1
						break
				if which < 0:
					continue
				var pt := Vector3.ZERO
				for t in 4:
					var index := v * 4 + t
					if weights[index] > 0.0:
						pt += (transforms[bones[index]] * pts[v]) * weights[index]
				var world_pt := rig.global_transform * pt
				shoe_points[which].append(world_pt)
				minimum[which] = minf(minimum[which], world_pt.y - main.city.stand_on(world_pt))
		print("SHOES ", label, " person=", j, " L_mm=", snappedf(minimum[0]*1000.0,0.1), " R_mm=", snappedf(minimum[1]*1000.0,0.1), " at=", w.global_position, " model=", rig.get_script().resource_path)
		for foot in 2:
			_contact_report(label, j, foot, rig, shoe_points[foot], faces)


# Keep only triangles by the row. Mesh.get_faces expands indexed meshes too.
func _street_faces(mid: Vector3) -> PackedVector3Array:
	var out_faces := PackedVector3Array()
	var center: Vector2i = main.city.cell_of(mid)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var k := center + Vector2i(dx, dz)
			if not main.city.is_loaded(k):
				continue
			var root: Node3D = main.city.cell_at(k)["root"]
			for node in root.find_children("Ways*", "MeshInstance3D", true, false):
				var mi := node as MeshInstance3D
				if str(mi.name) not in ["Ways", "WaysPatterned"] or not mi.is_visible_in_tree() or (mi.layers & cam.cull_mask) == 0:
					continue
				var bounds := (mi.global_transform * mi.get_aabb()).grow(6.0)
				if not bounds.has_point(mid):
					continue
				var pts: PackedVector3Array = mi.mesh.get_faces()
				var xf := mi.global_transform
				for i in range(0, pts.size(), 3):
					var a := xf * pts[i]
					var b := xf * pts[i+1]
					var c := xf * pts[i+2]
					if minf(a.x, minf(b.x, c.x)) > mid.x+6 or maxf(a.x, maxf(b.x, c.x)) < mid.x-6:
						continue
					if minf(a.z, minf(b.z, c.z)) > mid.z+6 or maxf(a.z, maxf(b.z, c.z)) < mid.z-6:
						continue
					# Godot clockwise fronts, so the geometric cross points down on a road.
					if (b-a).cross(c-a).y < -0.000001:
						out_faces.append_array(PackedVector3Array([a,b,c]))
	return out_faces


func _drawn_at(p: Vector3, land: float, faces: PackedVector3Array) -> float:
	var top := -INF
	for i in range(0, faces.size(), 3):
		var a := faces[i]
		var b := faces[i+1] - a
		var c := faces[i+2] - a
		var d := p - a
		var det := b.x * c.z - c.x * b.z
		var u := (d.x * c.z - c.x * d.z) / det
		var v := (b.x * d.z - d.x * b.z) / det
		if u >= -0.00001 and v >= -0.00001 and u+v <= 1.00001:
			var y := a.y + u*b.y + v*c.y
			if absf(y - land) < 0.4:
				top = maxf(top, y)
	return top


func _contact_report(label: String, who: int, foot: int, rig: Skeleton3D, pts: Array, faces: PackedVector3Array) -> void:
	var covered := 0
	var below := 0
	var best := INF
	var sole := Vector3.ZERO
	var oc175_areas := {}
	var top := -INF
	for p: Vector3 in pts:
		var land: float = main.city.stand_on(p)
		var y := _drawn_at(p, land, faces)
		if not is_finite(y):
			continue
		covered += 1
		# This trial's printed road, curb and sidewalk boundaries. Keep the original highest face at the lip.
		if label.begins_with("step_"):
			var zone := "road" if p.z < 7957.0 else ("curb" if p.z < 7957.30 else "sidewalk")
			var part: Dictionary = oc175_areas.get(zone, {"count": 0, "gap_mm": INF})
			part["count"] += 1
			if (p.y - y) * 1000.0 < part["gap_mm"]:
				part.merge({"x": p.x, "y": p.y, "z": p.z, "top": y, "gap_mm": (p.y - y) * 1000.0}, true)
			oc175_areas[zone] = part
		if p.y < y:
			below += 1
		if p.y-y < best:
			best = p.y-y
			sole = p
			top = y
	if not oc175_areas.is_empty():
		print("OC175_AREAS ", JSON.stringify({"label": label, "id": who, "foot": foot, "areas": oc175_areas}))
	if covered == 0:
		print("FOOT_MISSING ", label, " person=", who, " side=", foot, " points=", pts.size())
		return
	var q := PhysicsRayQueryParameters3D.create(sole + Vector3.UP*0.45, sole - Vector3.UP*0.55)
	q.collision_mask = 1
	var body := rig.get("floor_body") as CollisionObject3D
	if is_instance_valid(body):
		q.exclude = [body.get_rid()]
		if body.collision_mask:
			q.collision_mask = body.collision_mask
	var hit := rig.get_world_3d().direct_space_state.intersect_ray(q)
	var support := NAN
	var collider := "missing"
	if not hit.is_empty():
		collider = str(hit.collider.name)
		if hit.collider is StaticBody3D:
			support = hit.position.y
	var surface_y: float = main.city.stand_on(sole)
	var drawn := Vector3(sole.x, top, sole.z)
	print("FOOT_DRAW ", label, " person=", who, " side=", foot, " covered=", covered, "/", pts.size(), " below=", below, " point=", sole, " stand_y=", surface_y, " physics_y=", support, " collider=", collider, " ways_y=", top, " ways_above_stand_mm=", snappedf(1000*(top-surface_y),0.1), " sole_vs_ways_mm=", snappedf(1000*best,0.1), " sole_px=", cam.unproject_position(sole), " ways_px=", cam.unproject_position(drawn))
