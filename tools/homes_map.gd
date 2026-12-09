extends Node
## Check: the player homes on the real map (the PC's item 65; core/home.gd stands the map's "homes",
## written by tools/make_region.py HOME_PLOTS and HOUSEBOAT). The host alone:
##     godot --headless --path . -- --host --homesmap --port=24611
## With a window (no --headless) it also saves a picture of each from outside, in .test/homes_map/.
## It goes to each place in turn (the player stood beside it, so the city builds the square) and asks:
##   cottages (a home that stands on the land):
##     M1 it stood: the place is in core/home.gd's list, its node in the world, its square live and
##        holding a home plot (base:home_plot, or base:house_plot for the family house, item 316)
##     M2 the ground is level under it: the land at its corners, its door's `out` and its drive is
##        within 0.3 m of its floor's foot
##     M3 nothing else is in it: no solid but its own (and the ground) inside its walls, at its door's
##        `out`, or on its drive
##   the houseboat (a home that moves):
##     W1 its hull stands, at its berth
##     W2 water of enough depth: at least 1.5 m under its keel along its length, and at its mooring
##        (the motorboat's berth, 4 m to its side)
##     W3 after 6 s it floats: within 0.3 m of the water's level, tilted under 5 degrees, within 3 m
##        of its berth
## `--homesmap-break` stands a copy of every place moved onto what is wrong (a cottage 40 m along,
## onto the plot's hedge and the street; the houseboat 45 m to its side, onto the bank) and checks
## those instead: M2, M3 and W2 must FAIL. Ends HOMESMAP: PASS or FAIL (n).

# Each land home's shape, in its own space (item 316: the family house is not the cottage): the
# corners and other points whose land must be level, the box inside it and the drive that must hold
# nothing else, and where its picture is taken from.
const SHAPES := {
	"base:cottage": {"level": [Vector3(-3.5, 0, -4), Vector3(3.5, 0, -4), Vector3(-3.5, 0, 4), Vector3(3.5, 0, 4), Vector3(7.5, 0, 0), Vector3(7.5, 0, 4.5)],
		"inside": [Vector3(0, 1.5, 0), Vector3(6.4, 2.0, 7.4)], "drive": [Vector3(7.5, 1.2, 2.0), Vector3(2.4, 1.6, 4.6)], "shot": Vector3(9, 2.2, 15)},
	"base:house": {"level": [Vector3(-8, 0, -6), Vector3(15.5, 0, -6), Vector3(-8, 0, 6), Vector3(15.5, 0, 6), Vector3(11.75, 0, 8), Vector3(11.75, 0, 14)],
		"inside": [Vector3(3.75, 1.5, 0), Vector3(23.0, 2.0, 11.4)], "drive": [Vector3(11.75, 1.2, 12.0), Vector3(5.6, 1.6, 8.0)], "shot": Vector3(14, 4.0, 26)},
}

var main: Node
var homes: Node
var failed := 0
var broken := false
var me: Node3D
var space: PhysicsDirectSpaceState3D
var shots: Array = []          # [name, from, at]


func run(m: Node) -> void:
	main = m
	broken = "--homesmap-break" in OS.get_cmdline_user_args()
	while not main.in_game:
		await get_tree().physics_frame
	homes = main.get_node_or_null("Homes")
	me = main.local_player()
	var entries: Array = main.map.get("homes", [])
	_say(homes != null and entries.size() >= 4, "the map lists %d homes" % entries.size())
	if homes == null:
		_end()
		return
	space = main.get_world_3d().direct_space_state
	for e in entries:
		var entry: Dictionary = e
		if broken:
			entry = entry.duplicate(true)
			entry["id"] = "_broken_" + str(e["id"])
			if entry.has("vehicle"):
				var side := Basis(Vector3.UP, deg_to_rad(float(entry.get("yaw", 0.0)))).x
				entry["at"] = [float(e["at"][0]) - side.x * 45.0, float(e["at"][1]) - side.z * 45.0]
			else:
				entry["at"] = [float(e["at"][0]) + 26.0, float(e["at"][1]) + 30.0]
		if entry.has("vehicle"):
			await _boat(entry)
		else:
			await _cottage(entry)
	if DisplayServer.get_name() != "headless" and not broken:
		await _pictures()
	_end()


func _go_near(at: Vector3) -> void:
	me.global_position = main.ground(at) + Vector3(0, 1.0, 0)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO
	var k: Vector2i = main.city.cell_of(at)
	var t := 0.0
	while not main.city.is_live(k) and t < 30.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	for i in 30:
		await get_tree().physics_frame


func _cottage(entry: Dictionary) -> void:
	var id := str(entry["id"])
	var centre := Vector3(float(entry["at"][0]), 0.0, float(entry["at"][1]))
	await _go_near(centre + Vector3(0, 0, 14))
	if broken:
		homes.place(entry)
	var p: Dictionary = homes.places.get(id, {})
	var node: Node3D = p.get("node") if not p.is_empty() else null
	var k: Vector2i = main.city.cell_of(centre)
	var block := str(main.city.cells.get(k, {}).get("block_id", ""))
	_say(node != null and is_instance_valid(node) and main.city.is_live(k) and (block in ["base:home_plot", "base:house_plot"] or broken),
		"M1 %s stood at %s on square %s (%s)" % [id, centre.snapped(Vector3.ONE), k, block])
	if node == null or not is_instance_valid(node):
		return
	var xf := node.global_transform
	var foot := xf.origin.y
	var door: Node3D = p["door"]
	var worst := 0.0
	var where := ""
	var shape: Dictionary = SHAPES.get(str(entry.get("home", "")), SHAPES["base:cottage"])
	for q in shape["level"] + [door.out]:
		var w: Vector3 = xf * Vector3(q.x, 0, q.z)
		var off := absf(main.city.height(w.x, w.z) - foot)
		if off > worst:
			worst = off
			where = str(q)
	_say(worst <= 0.3, "M2 %s: the land under it is within %.2f m of its foot %.2f (worst at %s; 0.3 allowed)" % [id, worst, foot, where])
	var own: Array = []
	for c in node.find_children("*", "CollisionObject3D", true, false):
		own.append((c as CollisionObject3D).get_rid())
	if me is CollisionObject3D:
		own.append((me as CollisionObject3D).get_rid())
	var inside := _solids(xf * shape["inside"][0], xf.basis, shape["inside"][1], own)
	var outside := _solids(xf * (door.out + Vector3(0, 0.9, 0)), xf.basis, Vector3(1.0, 1.4, 1.0), own)
	var drive := _solids(xf * shape["drive"][0], xf.basis, shape["drive"][1], own)
	_say(inside.is_empty() and outside.is_empty() and drive.is_empty(),
		"M3 %s: nothing else inside it %s, at its door's way out %s, or on its drive %s" % [id, inside, outside, drive])
	var front: Vector3 = xf * shape["shot"]
	shots.append([id, front, xf * Vector3(0, 1.6, 0)])


func _boat(entry: Dictionary) -> void:
	var id := str(entry["id"])
	var berth := Vector3(float(entry["at"][0]), float(entry.get("height", 0.0)), float(entry["at"][1]))
	await _go_near(berth)
	if broken:
		homes.place(entry)
		for i in 30:
			await get_tree().physics_frame
	var hull = homes.moving.get(id, {}).get("hull")
	_say(hull != null and is_instance_valid(hull), "W1 %s: its hull stands at %s" % [id, berth.snapped(Vector3.ONE)])
	var basis := Basis(Vector3.UP, deg_to_rad(float(entry.get("yaw", 0.0))))
	var level: float = main.city.water_level
	var least := INF
	for q in [Vector3(0, 0, -7), Vector3(0, 0, 0), Vector3(0, 0, 7), Vector3(-1.5, 0, 0), Vector3(1.5, 0, 0), Vector3(4, 0, 0), Vector3(4, 0, -3), Vector3(4, 0, 3)]:
		var w: Vector3 = berth + basis * q
		least = minf(least, level - main.city.height(w.x, w.z))
	_say(least >= 1.5 + 0.55, "W2 %s: the water is at least %.1f m deep under it and its mooring (2.05 wanted: 1.5 under a 0.55 m draft)" % [id, least])
	if hull == null or not is_instance_valid(hull):
		return
	for i in 6 * Engine.physics_ticks_per_second:
		await get_tree().physics_frame
	var h: Node3D = hull
	var tilt := rad_to_deg(acos(clampf(h.global_basis.y.dot(Vector3.UP), -1.0, 1.0)))
	var drift := Vector2(h.global_position.x - berth.x, h.global_position.z - berth.z).length()
	_say(absf(h.global_position.y - level) < 0.3 + 0.6 and tilt < 5.0 and drift < 3.0,
		"W3 %s: after 6 s at %.2f m (the water %.2f), tilted %.1f degrees, %.1f m from its berth" % [id, h.global_position.y, level, tilt, drift])
	shots.append([id, berth + basis * Vector3(-14, 4, 16), berth + Vector3(0, 1, 0)])


func _solids(at: Vector3, basis: Basis, size: Vector3, own: Array) -> Array:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	q.transform = Transform3D(basis, at)
	q.exclude = own
	q.collide_with_areas = false
	var out: Array = []
	for hit in space.intersect_shape(q, 16):
		var c: Object = hit.get("collider")
		var n := str(c.name) if c is Node else "?"
		if n.begins_with("Ground") or n.begins_with("Land") or n.begins_with("Terrain"):
			continue
		out.append(n)
	return out


func _pictures() -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var dir := ProjectSettings.globalize_path("res://.test/homes_map")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	main.add_child(cam)
	var hour := 13.0                  # --homesmap-hour=22 takes them at that hour, named <place>_h22.png (the PC's item 314: the cottage by night)
	var tag := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--homesmap-hour="):
			hour = float(arg.get_slice("=", 1))
			tag = "_h%d" % int(hour)
	Rules.set_value("base:time_of_day", hour)
	for s in shots:
		await _go_near(s[2])
		me.global_position = s[1] + Vector3(0, 40, 0)     # (the player out of the picture)
		cam.look_at_from_position(s[1], s[2], Vector3.UP)
		cam.current = true
		for i in 60:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(s[0]) + tag + ".png")) == OK, "picture %s saved in .test/homes_map/" % s[0])


func _say(ok: bool, what: String) -> void:
	print("HOMESMAP %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("HOMESMAP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
