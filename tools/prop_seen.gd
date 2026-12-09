extends Node
## Check and measure (item 371; docs/lessons/what_we_missed.md row 2): every small thing a block
## places is drawn only as far as its "seen_to", read where the block is built (core/prop.gd, _seen;
## core/map_builder.gd, _entity), and fades out over its "seen_margin".
##     -- --port=24601 --host --prop-seen --map=base:region           (headless or in a window)
## The block: the warehouses square nearest the Ditch Line's Yards station (the warehouses' station
## under the west side). The camera stands at eye height at three places on the line through the
## block's corner: 150 m before it, at the corner, 150 m past it, each looking at the block's middle.
## At each it counts what is in view (a surface a draw call, as tools/draws.gd does; in a window
## Godot's own count too, and a picture to .test/prop_seen/<place>.png), all of it and the block's
## own things alone:
##     PROPSEEN <place>: <n> draws in view from <k> instances; the block's things <t> draws ...
## Ends PROPSEEN: PASS when every thing of the block whose data gives a seen_to wears it on all its
## meshes (with the margin and the fade), there are at least MIN_SEEN of them, some are drawn at the
## corner and none 150 m off; else PROPSEEN: FAIL with why. --prop-seen-fault keeps no seen_to
## (core/prop.gd seen_fault): it must FAIL, and its counts are what the block cost before.

const LINE := "ditch_line"
const STATION := "yards"
const BLOCK := "base:warehouses"
const AWAY := 150.0
const EYE := 1.7
const MIN_SEEN := 12

var main: Node
var city: Node
var cam: Camera3D
var failed: Array = []


func run(m: Node) -> void:
	main = m
	if "--prop-seen-fault" in OS.get_cmdline_user_args():
		preload("res://core/prop.gd").seen_fault = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	city = main.city
	var me: Node3D = main.local_player()
	var near := await _station_spot()
	if near == Vector3.INF:
		_end("no %s station on %s" % [STATION, LINE])
		return
	var k := Vector2i(999999, 999999)
	var best := INF
	for c: Vector2i in city.cells:
		if str(city.cells[c].get("block_id", "")) != BLOCK:
			continue
		var d := Vector2(city.origin(c).x - near.x, city.origin(c).z - near.z).length()
		if d < best:
			best = d
			k = c
	if best == INF:
		_end("no %s square on the map" % BLOCK)
		return
	var o: Vector3 = city.origin(k)
	var half: float = city.cell_size * 0.5
	var corner := Vector3(o.x + half, 0.0, o.z + half)        # the block's south-east corner, on the street (its west is the river)
	var mid := Vector3(o.x, 0.0, o.z)
	print("PROPSEEN: block %s at square %s (%.0f m from the %s station), corner %s" % [BLOCK, str(k), best, STATION, str(Vector2(corner.x, corner.z).round())])
	cam = Camera3D.new()
	cam.far = me.cam.far if me.cam else 2500.0
	main.add_child(cam)
	cam.make_current()
	# stand there until the block and its things are made
	me.global_position = Vector3(corner.x, city.height(corner.x, corner.z) + 1.0, corner.z)
	await _settle()
	var things := _things(k)
	var with_seen := 0
	var worn := 0
	for t: Node in things:
		var data: Dictionary = t.get_meta("data", {})
		if float(data.get("seen_to", 0.0)) <= 0.0:
			continue
		with_seen += 1
		var ok := true
		for g: GeometryInstance3D in t.find_children("*", "GeometryInstance3D", true, false):
			if not is_equal_approx(g.visibility_range_end, float(data["seen_to"])) or g.visibility_range_end_margin <= 0.0 \
					or g.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF:
				ok = false
		if ok:
			worn += 1
	print("PROPSEEN: the block's things %d, %d with a seen_to in their data, %d wearing it" % [things.size(), with_seen, worn])
	if with_seen < MIN_SEEN:
		failed.append("%d things with a seen_to in the block's data, %d wanted" % [with_seen, MIN_SEEN])
	if worn < with_seen:
		failed.append("%d of %d things do not wear their seen_to" % [with_seen - worn, with_seen])
	var along := Vector3.FORWARD        # the street along the block's east side, south to north
	var windowed := DisplayServer.get_name() != "headless"
	for place: Array in [["before", corner - along * AWAY], ["corner", corner], ["after", corner + along * (AWAY + city.cell_size)]]:
		var at: Vector3 = place[1]
		var y: float = city.height(at.x, at.z) + EYE
		cam.global_position = Vector3(at.x, y, at.z)
		var look := Vector3(mid.x, city.height(mid.x, mid.z) + EYE, mid.z)
		cam.look_at(look if look.distance_to(cam.global_position) > 1.0 else look + Vector3.FORWARD)
		var back := cam.global_position + cam.global_transform.basis.z * 4.0      # the player out of the picture, behind the camera
		me.global_position = Vector3(back.x, city.height(back.x, back.z) + 1.0, back.z)
		await _settle()
		var c := _census(things)
		var line := "PROPSEEN %s: %d draws in view from %d instances; the block's things %d draws from %d (of %d), the nearest %.0f m, the farthest drawn %.0f m" % [
			place[0], c["draws"], c["instances"], c["mine"], c["mine_n"], things.size(), c["nearest"], c["farthest"]]
		if windowed:
			var calls := 0.0
			for i in 30:
				await get_tree().process_frame
				calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			line += "; the renderer's count %.0f" % (calls / 30.0)
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/prop_seen"))
			get_viewport().get_texture().get_image().save_png("res://.test/prop_seen/%s%s.png" % [place[0], "_fault" if preload("res://core/prop.gd").seen_fault else ""])
		print(line)
		if place[0] == "corner" and int(c["mine"]) <= 0:
			failed.append("none of the block's things drawn at its corner")
		if place[0] != "corner" and int(c["mine"]) > 0:
			failed.append("%s: %d of the block's things drawn %.0f m off" % [place[0], c["mine_n"], c["nearest"]])
	_end("")


func _end(why: String) -> void:
	if why != "":
		failed.append(why)
	print("PROPSEEN: %s" % ("PASS" if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


## The Yards platform's place, from the line's timetable (as tools/cost_tour.gd finds it).
func _station_spot() -> Vector3:
	var trains: Node = main.trains
	var t0 := Time.get_ticks_msec()
	while (trains == null or not trains.circuits.has(LINE)) and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().process_frame
		trains = main.trains
	if trains == null or not trains.circuits.has(LINE):
		return Vector3.INF
	for s: Dictionary in trains.circuits[LINE]["segs"]:
		if s["kind"] == "dwell" and s["station"] == STATION and s["leg"] == "out":
			return trains.platform_spot(LINE, {"station": STATION, "leg": "out", "x": float(s["x0"])}, 0).origin
	return Vector3.INF


## Until nothing waits to be built for a second (at most four minutes), and half a second more.
func _settle() -> void:
	var began := Time.get_ticks_msec()
	var empty_since := -1
	while Time.get_ticks_msec() - began < 240000:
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


## The things (not cars or people) standing in square k.
func _things(k: Vector2i) -> Array:
	var out: Array = []
	for e in main.entities.get_children():
		if e is RigidBody3D and not (e is VehicleBody3D) and e.has_meta("data") and city.cell_of(e.position) == k:
			out.append(e)
	return out


## What the camera sees, counted (a surface a draw call; a mesh past its visibility range is not drawn).
func _census(things: Array) -> Dictionary:
	var planes: Array = cam.get_frustum()
	var c := {"draws": 0, "instances": 0, "mine": 0, "mine_n": 0, "nearest": INF, "farthest": 0.0}
	var mine := {}
	for t in things:
		if is_instance_valid(t):
			mine[t] = true
			c["nearest"] = minf(c["nearest"], cam.global_position.distance_to(t.global_position))
	for n in main.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree():
			continue
		var surfaces := 0
		if g is MeshInstance3D:
			surfaces = (g as MeshInstance3D).mesh.get_surface_count() if (g as MeshInstance3D).mesh else 0
		elif g is MultiMeshInstance3D:
			var mm: MultiMesh = (g as MultiMeshInstance3D).multimesh
			if mm and mm.mesh and mm.visible_instance_count != 0 and mm.instance_count > 0:
				surfaces = mm.mesh.get_surface_count()
		if surfaces == 0:
			continue
		var box: AABB = g.global_transform * g.get_aabb()
		var inside := true
		for p: Plane in planes:
			var far_corner := Vector3(box.end.x if p.normal.x < 0.0 else box.position.x, box.end.y if p.normal.y < 0.0 else box.position.y, box.end.z if p.normal.z < 0.0 else box.position.z)
			if p.is_point_over(far_corner):
				inside = false
				break
		if not inside:
			continue
		var dist := cam.global_position.distance_to(box.get_center())
		if g.visibility_range_end > 0.0 and dist > g.visibility_range_end + (g.visibility_range_end_margin if g.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED else 0.0):
			continue
		c["draws"] += surfaces
		c["instances"] += 1
		var up: Node = g.get_parent()
		while up != null and up != main.entities and not mine.has(up):
			up = up.get_parent()
		if up != null and mine.has(up):
			c["mine"] += surfaces
			c["mine_n"] += 1
			c["farthest"] = maxf(c["farthest"], dist)
	return c
