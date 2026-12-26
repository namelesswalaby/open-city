extends Node
## Development tool and check (Iteration P34): where the draw calls over the city come from.
##     -- --port=24641 --host --draws --map=base:region          (headless or in a window)
## The same camera as tools/frames.gd (300 m up, 24 degrees down, the city's anchor under it) at
## three places: the ring, the middle of the city (frames.gd's two) and the old town's west side.
## When nothing waits to be built it walks the tree and counts, for every mesh, multimesh and light
## whose box the camera sees, the surfaces it draws (a surface is a draw call; a multimesh is one a
## surface whatever its copies; a shadow caster within the sun's shadow distance draws again in the
## shadow pass). It sums them by the square's block kind and by the part of a square (the square's
## child, its number taken off), and prints the largest shares:
##     DRAWS <place>: <n> draws in view (<m> in the shadow pass) from <k> instances; lights <l>
##     DRAWS <place> part <name>: <n> draws, <k> instances
##     DRAWS <place> block <id>: <n> draws, <k> squares
## In a window it also reads Godot's own count (RENDER_TOTAL_DRAW_CALLS_IN_FRAME) for the same view,
## so that the census can be held against what the renderer did.
## Ends DRAWS: PASS when every place counted something, no batch of a street kind with a "seen_to"
## (mods/base/street/) is drawn further off than that (core/square.gd, _seen_to), and, with
## --draws-max=N, no place's census (with the shadow pass) is over N; else DRAWS: FAIL with why.
## With --farcar-make it counts the same view a second time with every car's far mesh put away, and one
## car from either side of the distance (item 799): the far meshes must save draws (--draws-fault=pair, --farcar-off: FAIL).
## --draws-fault=seen keeps no seen_to: DRAWS must FAIL (the proof it can). --draws-fault=kept keeps
## none on a piece put back from the kept city's file: it FAILs on a run that reads the files (a
## second run on the same scripts; "DRAWS kept city" says how many were read).

const FarCar := preload("res://core/far_car.gd")
const UP := 300.0
const PLACES := [
	["ring", Vector3(3560.0, 0.0, -700.0), Vector3(0.0, 0.0, 1.0)],
	["middle", Vector3(-1800.0, 0.0, -550.0), Vector3(1.0, 0.0, 0.0)],
	["west", Vector3(-2600.0, 0.0, 200.0), Vector3(0.0, 0.0, -1.0)],
]
const TOP := 12
const SEEN_MARGIN := 25.0                # core/square.gd's

var main: Node
var cam: Camera3D
var failed: Array = []
var max_draws := 0
var places: Array = PLACES


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--draws-max="):
			max_draws = int(a.get_slice("=", 1))
		if a.begins_with("--draws-at="):      # item 799: one place of your own instead: x,z,dir x,dir z,height above the ground,drop over 100 m (one end of Oxgate's Main at eye height: -6560,7944,-1,0,1.7,0)
			var v := a.get_slice("=", 1).split_floats(",")
			places = [["at", Vector3(v[0], 0.0, v[1]), Vector3(v[2], 0.0, v[3]), v[4], v[5]]]
		if a == "--draws-fault=seen":
			preload("res://core/square.gd").seen_fault = true
		if a == "--draws-fault=kept":
			preload("res://core/square.gd").seen_kept_fault = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:view_distance", 800.0)
	var city: Node = main.city
	var me: Node3D = main.local_player()
	var player_cam: Camera3D = me.cam
	cam = Camera3D.new()
	cam.far = player_cam.far if player_cam else 2500.0
	main.add_child(cam)
	cam.make_current()
	var windowed := DisplayServer.get_name() != "headless"
	for place: Array in places:
		var at: Vector3 = place[1]
		var dir: Vector3 = place[2]
		var y: float = city.height(at.x, at.z) + (float(place[3]) if place.size() > 3 else UP)
		var drop: float = float(place[4]) if place.size() > 4 else 45.0
		city.extra_anchors.clear()
		city.extra_anchors.append(Vector3(at.x, y, at.z))
		cam.global_position = Vector3(at.x, y, at.z)
		cam.look_at(cam.global_position + dir * 100.0 + Vector3(0.0, -drop, 0.0))
		# (The city queues the anchor's squares at its next refresh: until then _to_build is empty,
		# and tools/frames.gd's same wait ends at once. So: a second for the queue, then until it
		# has been empty for a second.)
		var began := Time.get_ticks_msec()
		var empty_since := -1
		while (Time.get_ticks_msec() - began) < 240000:
			await get_tree().process_frame
			var now := Time.get_ticks_msec()
			if now - began < 1000 or not city._to_build.is_empty():
				empty_since = -1
			elif empty_since < 0:
				empty_since = now
			elif now - empty_since > 1000:
				break
		for i in 30:
			await get_tree().process_frame
		if OS.get_cmdline_user_args().has("--farcar-make") or windowed:      # (item 799: the parked cars have stood their second and taken their far mesh)
			await get_tree().create_timer(FarCar.STILL_FOR + 1.0).timeout
		var name: String = place[0]
		var c := _census()
		var line := "DRAWS %s: %d draws in view (%d in the shadow pass) from %d instances; lights %d (%d casting shadows); small street things drawn past their seen_to %d; squares built %d, waiting %d" % [
			name, c["draws"], c["shadow"], c["instances"], c["lights"], c["light_shadows"], c["past_seen"], c["squares"], city._to_build.size()]
		if windowed:
			var calls := 0.0
			for i in 30:
				await get_tree().process_frame
				calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			line += "; the renderer's count %.0f" % (calls / 30.0)
		print(line)
		var cars := {}      # (item 799) the vehicles within 300 m of the camera, by kind: how many, how many past 60 m, how many of those one mesh
		for v in get_tree().get_nodes_in_group("vehicles"):
			var d: float = cam.global_position.distance_to(v.global_position)
			if d > 300.0:
				continue
			var k := str(v.get("def_id"))
			if not cars.has(k):
				cars[k] = [0, 0, 0]
			cars[k][0] += 1
			if d > FarCar.FROM:
				cars[k][1] += 1
				var f = v.get("far_car")
				if f != null and f.on:
					cars[k][2] += 1
		for k in cars:
			print("DRAWS %s cars %s: %d within 300 m, %d past %.0f m, %d of those one mesh" % [name, k, cars[k][0], cars[k][1], FarCar.FROM, cars[k][2]])
		if OS.get_cmdline_user_args().has("--farcar-make") and (not cars.has("base:sedan") or cars["base:sedan"][1] == 0 or cars["base:sedan"][2] < cars["base:sedan"][1]):
			failed.append("%s: not every standing sedan past %.0f m is one mesh (%s)" % [name, FarCar.FROM, str(cars.get("base:sedan", "none"))])
		if OS.get_cmdline_user_args().has("--farcar-make"):
			await _far_cars(name, c)
		for row in _top(c["parts"]):
			print("DRAWS %s part %s: %d draws, %d instances" % [name, row[0], row[1], row[2]])
		for row in _top(c["blocks"]):
			print("DRAWS %s block %s: %d draws, %d squares" % [name, row[0], row[1], row[2]])
		if int(c["past_seen"]) > 0:
			failed.append("%s: %d batches of small street things drawn past their seen_to" % [name, c["past_seen"]])
		if int(c["draws"]) <= 0:
			failed.append(name + ": nothing counted")
		if max_draws > 0 and int(c["draws"]) + int(c["shadow"]) > max_draws:
			failed.append("%s: %d draws (with the shadow pass) over %d" % [name, int(c["draws"]) + int(c["shadow"]), max_draws])
	city.extra_anchors.clear()
	print("DRAWS kept city: streets read from their files %d, street things %d (the rest built live)" % [
		int(city.bake_stats.get("read", 0)), int(city.bake_stats.get("things_read", 0))])
	print("DRAWS: %s" % ("PASS" if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


## What the far cars save here (item 799; Codex, 2026-12-23: no pair of totals had been taken). The same
## census of the same standing place in the same run, first with the far meshes (`with`), then with every
## car's parts drawn at every distance; and one sedan alone, from 3 m short of FROM and from 3 m past it.
## --farcar-off, and --draws-fault=pair (the far meshes kept in the second census), must FAIL.
func _far_cars(name: String, with: Dictionary) -> void:
	var fars: Array = get_tree().get_nodes_in_group("vehicles").filter(func(v): return v.get("far_car") != null and v.far_car.on)
	if fars.is_empty():
		failed.append(name + ": no car has a far mesh to measure")
		return
	var back := cam.global_transform
	var car: Node3D = fars[0]
	var near_far: Array = []
	for m: float in [FarCar.FROM - FarCar.MARGIN - 1.0, FarCar.FROM + FarCar.MARGIN + 1.0]:
		var mid: Vector3 = car.global_position + Vector3.UP
		cam.global_position = mid + Vector3(0.6, 0.1, 0.8).normalized() * m
		cam.look_at(mid)
		await get_tree().process_frame
		near_far.append(_census([car]))
	cam.global_transform = back
	print("DRAWS %s one %s: %d draws (%d in the shadow pass) from %.0f m, %d (%d) from %.0f m" % [name, car.get("def_id"),
		near_far[0]["draws"], near_far[0]["shadow"], FarCar.FROM - FarCar.MARGIN - 1.0, near_far[1]["draws"], near_far[1]["shadow"], FarCar.FROM + FarCar.MARGIN + 1.0])
	if int(near_far[1]["draws"]) != 1 or int(near_far[0]["draws"]) <= 1:
		failed.append("%s: a car is %d draws short of %.0f m and %d past it, not many and one" % [name, near_far[0]["draws"], FarCar.FROM, near_far[1]["draws"]])
	await get_tree().process_frame
	if not OS.get_cmdline_user_args().has("--draws-fault=pair"):
		for v in fars:
			v.far_car.spoilt = true       # (never again: the check ends here)
			v.far_car._off()
	await get_tree().process_frame
	var without := _census()
	var less: int = int(without["draws"]) - int(with["draws"])
	print("DRAWS %s pair, %d far cars about: with their far meshes %d draws (%d in the shadow pass), without %d (%d): %d fewer (%d in the shadow pass)" % [
		name, fars.size(), with["draws"], with["shadow"], without["draws"], without["shadow"], less, int(without["shadow"]) - int(with["shadow"])])
	if less <= 0:
		failed.append("%s: the far meshes save nothing (%d draws with them, %d without)" % [name, with["draws"], without["draws"]])


func _top(d: Dictionary) -> Array:
	var rows: Array = []
	for k in d:
		rows.append([k, int(d[k][0]), int(d[k][1])])
	rows.sort_custom(func(a, b): return a[0] < b[0] if a[1] == b[1] else a[1] > b[1])
	return rows.slice(0, TOP)


## Everything the camera sees, counted.
func _census(from: Array = [main.world, main.city, main.entities]) -> Dictionary:      # (item 799: Entities, the vehicles, counted too)
	var planes: Array = cam.get_frustum()
	var shadow_far: float = main.sun.directional_shadow_max_distance if main.sun.shadow_enabled else 0.0
	var c := {"draws": 0, "shadow": 0, "instances": 0, "lights": 0, "light_shadows": 0, "squares": 0,
			"parts": {}, "blocks": {}, "past_seen": 0}
	var seen_squares := {}
	var seen := {}                       # a street kind's short name -> its seen_to
	var kinds: Dictionary = Mods.data("street")
	for id: String in kinds:
		if float(kinds[id].get("seen_to", 0.0)) > 0.0:
			seen[id.get_slice(":", 1)] = float(kinds[id]["seen_to"])
	var stack: Array = from.duplicate()
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is Node3D and not (n as Node3D).visible:
			continue
		for ch in n.get_children():
			stack.append(ch)
		if n is Light3D and not (n is DirectionalLight3D):
			var l := n as Light3D
			var r: float = l.omni_range if l is OmniLight3D else (l.spot_range if l is SpotLight3D else 0.0)
			if _in_view(planes, AABB(l.global_position - Vector3.ONE * r, Vector3.ONE * r * 2.0)):
				c["lights"] += 1
				if l.shadow_enabled:
					c["light_shadows"] += 1
			continue
		if not (n is GeometryInstance3D):
			continue
		var g := n as GeometryInstance3D
		if g.layers == 0:      # (kept but never drawn: a part of a car drawn whole, a person's blocks under their skin)
			continue
		var surfaces := 0
		if g is MeshInstance3D:
			var mesh: Mesh = (g as MeshInstance3D).mesh
			surfaces = mesh.get_surface_count() if mesh else 0
		elif g is MultiMeshInstance3D:
			var mm: MultiMesh = (g as MultiMeshInstance3D).multimesh
			if mm and mm.mesh and mm.visible_instance_count != 0 and mm.instance_count > 0:
				surfaces = mm.mesh.get_surface_count()
		else:
			continue
		if surfaces == 0:
			continue
		var box: AABB = g.global_transform * g.get_aabb()
		if not _in_view(planes, box):
			continue
		var dist := cam.global_position.distance_to(box.get_center())
		if g.visibility_range_end > 0.0 and dist > g.visibility_range_end:
			continue
		if g.visibility_range_begin > 0.0 and dist < g.visibility_range_begin:      # (item 799: a far car's one mesh, nearer than it begins)
			continue
		var parent_name := String(g.get_parent().name) if g.get_parent() else ""
		if g is MultiMeshInstance3D and (parent_name.begins_with("Street") or parent_name.begins_with("WayThings")) \
				and seen.has(String(g.name)) and dist > float(seen[String(g.name)]) + SEEN_MARGIN:
			c["past_seen"] += 1
		var shadow := 0
		if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and cam.global_position.distance_to(box.get_center()) < shadow_far + box.size.length() * 0.5:
			shadow = surfaces
		c["draws"] += surfaces
		c["shadow"] += shadow
		c["instances"] += 1
		var sq := _square_of(g)
		var part := _part_name(g, sq)
		var block := "(not a square)"
		if sq != null:
			var k := Vector2i(int(sq.name.get_slice("_", 1)), int(sq.name.get_slice("_", 2)))
			var cell: Dictionary = main.city.cell_at(k)
			block = str(cell.get("block_id", "?"))
			if not seen_squares.has(sq):
				seen_squares[sq] = true
				c["squares"] += 1
				var bl: Array = c["blocks"].get(block, [0, 0])
				c["blocks"][block] = [bl[0], bl[1] + 1]
		var p: Array = c["parts"].get(part, [0, 0])
		c["parts"][part] = [p[0] + surfaces, p[1] + 1]
		var b: Array = c["blocks"].get(block, [0, 0])
		c["blocks"][block] = [b[0] + surfaces, b[1]]
	return c


func _in_view(planes: Array, box: AABB) -> bool:
	for pl: Plane in planes:
		# the box's corner furthest along the plane's normal (Godot's frustum planes face outwards)
		var far_pt := box.position + Vector3(box.size.x if pl.normal.x < 0.0 else 0.0,
				box.size.y if pl.normal.y < 0.0 else 0.0, box.size.z if pl.normal.z < 0.0 else 0.0)
		if pl.is_point_over(far_pt):
			return false
	return true


func _square_of(n: Node) -> Node:
	var p := n
	while p != null and p != main.world:
		if p.get_parent() == main.world and String(p.name).begins_with("Cell_"):
			return p
		p = p.get_parent()
	return null


## The part of a square a mesh belongs to: the square's child it hangs under, its numbers taken
## off; and the mesh's own name when that is not the child itself. Outside a square, its parent's.
func _part_name(g: Node, sq: Node) -> String:
	var top := g
	var stop: Node = sq if sq != null else main.city
	while top.get_parent() != null and top.get_parent() != stop and top.get_parent() != main.world:
		top = top.get_parent()
	var s := _plain(String(top.name))
	var own := _plain(String(g.name))
	if top != g and own != s:
		s += "/" + own
	return ("" if sq != null else "~") + s


func _plain(s: String) -> String:
	var out := ""
	for ch in s:
		if not (ch >= "0" and ch <= "9"):
			out += ch
	return out.replace("@", "").rstrip("_")
