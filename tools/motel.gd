extends Node
## Development tool: the motel block (mods/base/blocks/motel.tscn, written by
## tools/make_motel.py from art/motel.py's models; Windows 57 Part 9 step 8, item 42).
##     -- --host --motel --port=24611
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   M1 the scene is read: called Motel, three rows of rooms and the office as buildings, the
##      office a walk-in one; its lot lamps, bays, parked cars and the office's things are
##      there as data (lamp.gd, paint.gd, spawn.gd);
##   M2 the sign's tubes glow (core/blocks/glow.gd lit every tube's surface);
##   M3 solids on everything a player or car meets: every room's door, window and wall on both
##      floors and its back and ends, the office's walls (and its door open), the sign's pole,
##      the walkway and the stairs from above, the roofs; a car drives into the car park from
##      the street and stops at the walkway's kerb and at the office's wall, not before;
##   M4 a person (a capsule 0.35 m round, 1.8 m tall, walked by move_and_slide) walks in from
##      the street through the office's door to the desk; walks up a stair onto the upper
##      walkway; and cannot walk into a room through its shut door.
## Ends with MOTEL: PASS or FAIL. To see it fail: --motel-fat walks a person too wide for the
## door (M4), --motel-noglow takes the sign's roles away (M2).
## --motel-shots (with a window) saves pictures from the street, by day and at night, to
## .test/motel/.

const BlockScene := preload("res://core/block_scene.gd")
const SCENE := "res://mods/base/blocks/motel.tscn"
const O := Vector3(0, 600, 0)
# From tools/make_motel.py and art/motel.py.
const ROWS := {"RowWest": [Vector3(-25, 0, -28), 0.0], "RowEast": [Vector3(3, 0, -28), 0.0], "Wing": [Vector3(-30, 0, -11.8), PI / 2]}
const ROOMS := 7
const ROOM_W := 4.0
const DEEP := 9.0
const WALK := 2.2
const OFFICE := Vector3(26, 0, 18)
const OFFICE_HALF := Vector2(6, 5)
const DOOR_X := -2.5             # the office's door, in its own x, in its south face
const SIGN := Vector3(34, 0, 35)
const STAIR_EAST := Vector3(17, 0, -26.6)

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--motel-fat" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "MotelTest"
	main.add_child(holder)
	holder.global_position = O

	# --- M1: the scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty() and str(block.get("name", "")) == "Motel", "M1 the block scene %s is read, its name %s" % [SCENE, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	_say(builds.has("RowWest") and builds.has("RowEast") and builds.has("Wing") and builds.has("Office"),
		"M1 the buildings (each gets level ground and a far box): %s" % ", ".join(builds.keys()))
	_say(builds.has("Office") and bool(builds["Office"].get("walk_in", false)), "M1 the office is a walk-in building")
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
	_say(block.get("lamps", []).size() >= 3 and block.get("paint", []).size() >= 20 and int(things.get("base:sedan", 0)) >= 4
		and things.has("base:counter") and things.has("base:dumpster"),
		"M1 as data: %d lot lamps, %d painted lines, things %s" % [block.get("lamps", []).size(), block.get("paint", []).size(), things])
	for e in block.get("entities", []):
		if not ResourceLoader.exists("res://mods/base/%s/%s.json" % ["vehicles" if str(e["id"]) == "base:sedan" else "props", str(e["id"]).get_slice(":", 1)]):
			_say(false, "M1 the thing %s is installed" % e["id"])

	var sign: Node3D = null
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		if entry["id"] == "Sign" and "--motel-noglow" in args:
			node.set("roles", {})
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if entry["id"] == "Sign":
			sign = node
	_ground(Vector3(0, -0.5, 5), Vector3(110, 1, 130))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- M2: the sign glows.
	var lit := int(sign.get("lit")) if sign != null else 0
	var power := 0.0
	if sign != null:
		for mi: MeshInstance3D in sign.find_children("*", "MeshInstance3D", true, false):
			for i in mi.get_surface_override_material_count():
				var mat := mi.get_surface_override_material(i) as ShaderMaterial
				var g = mat.get_shader_parameter("glow_power") if mat != null else null
				if g != null:
					power = maxf(power, float(g))
	_say(lit >= 3 and power > 1.0, "M2 the sign's tubes glow: %d surfaces lit, glow %.1f" % [lit, power])

	# --- M3: solids.
	for row in ROWS:
		await _row_solid(row, ROWS[row][0], ROWS[row][1])
	var ob := OFFICE
	var walls := 0
	var looked := 0
	for k in 5:
		var f := -0.8 + 0.4 * k
		for probe in [[Vector3(f * OFFICE_HALF.x, 1.3, -OFFICE_HALF.y - 2), Vector3(f * OFFICE_HALF.x, 1.3, -OFFICE_HALF.y + 1)],
				[Vector3(-OFFICE_HALF.x - 2, 1.3, f * OFFICE_HALF.y), Vector3(-OFFICE_HALF.x + 1, 1.3, f * OFFICE_HALF.y)],
				[Vector3(OFFICE_HALF.x + 2, 1.3, f * OFFICE_HALF.y), Vector3(OFFICE_HALF.x - 1, 1.3, f * OFFICE_HALF.y)]]:
			looked += 1
			walls += 1 if _hit(ob + probe[0], ob + probe[1]) else 0
	for x in [0.0, 1.9, 4.5]:            # the glass front, away from the door
		looked += 1
		walls += 1 if _hit(ob + Vector3(x, 1.3, OFFICE_HALF.y + 2), ob + Vector3(x, 1.3, OFFICE_HALF.y - 1)) else 0
	_say(walls == looked, "M3 the office's walls and glass front are solid: %d of %d places" % [walls, looked])
	_say(not _hit(ob + Vector3(DOOR_X, 1.3, OFFICE_HALF.y + 3.5), ob + Vector3(DOOR_X, 1.3, OFFICE_HALF.y - 1.0)), "M3 the office's door is open")
	_say(_hit(SIGN + Vector3(-2, 1.5, 0), SIGN + Vector3(2, 1.5, 0)) and _hit(SIGN + Vector3(0, 1.5, -2), SIGN + Vector3(0, 1.5, 2)), "M3 the sign's pole is solid")
	var down := _down(ROWS["RowEast"][0] + Vector3(0, 0, WALK / 2), 5.0)
	_say(absf(down - 3.0) < 0.05, "M3 the upper walkway is solid at %.2f m (3.0 wanted)" % down)
	var stair := _down(STAIR_EAST + Vector3(2.7, 0, 0), 5.0)
	_say(stair > 1.2 and stair < 1.8, "M3 the stair's middle is solid at %.2f m (about 1.5)" % stair)
	var roofs := 0
	for row in ROWS:
		var r: Vector3 = ROWS[row][0]
		var into := Vector3(0, 0, -DEEP / 2).rotated(Vector3.UP, ROWS[row][1])
		roofs += 1 if _down(r + into, 20.0) >= 6.0 else 0
	var office_roof := _down(OFFICE, 20.0)
	_say(roofs == 3 and office_roof > 3.5, "M3 the roofs are solid: %d of 3 rows over 6 m, the office's at %.2f m" % [roofs, office_roof])
	# A car (a box 2.0 x 1.5 x 4.6 m) drives in from the street.
	var stop := _drive(Vector3(-8.4, 0, 38), Vector3(0, 0, -1), 70.0, Vector3(2.0, 1.5, 4.6))
	_say(stop < -21.0 and stop > -24.5, "M3 a car driven north into the car park stops at the walkway's kerb: its middle at z %.2f (the kerb's face at -25.8)" % stop)
	var stop2 := _drive(Vector3(0, 0, 18), Vector3(1, 0, 0), 40.0, Vector3(4.6, 1.5, 2.0))
	_say(stop2 > 16.5 and stop2 < 18.0, "M3 a car driven east across the car park stops at the office's wall: its middle at x %.2f (the wall at 20)" % stop2)

	# --- M4: a person.
	var person := _person(OFFICE + Vector3(DOOR_X, 0, 13))
	var route := [OFFICE + Vector3(DOOR_X, 0, OFFICE_HALF.y + 1.2), OFFICE + Vector3(DOOR_X, 0, OFFICE_HALF.y - 1.5), OFFICE + Vector3(-1.0, 0, 0.6)]
	var reached := true
	var through := false
	for p in route:
		reached = (await _walk(person, p, 8.0)) and reached
		var local := person.global_position - O - OFFICE
		if local.z < OFFICE_HALF.y - 0.4 and absf(local.x - DOOR_X) < 1.0:
			through = true
	var at := person.global_position - O - OFFICE
	_say(reached and through and absf(at.y - 0.9) < 0.15, "M4 a person walks in from the street through the office's door to the desk: at (%.2f, %.2f) in the office, feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var climber := _person(STAIR_EAST + Vector3(7.5, 0, 0))
	var up := [STAIR_EAST + Vector3(6.0, 0, 0), STAIR_EAST + Vector3(-0.6, 0, 0), STAIR_EAST + Vector3(-6.0, 0, -0.3)]
	reached = true
	for p in up:
		reached = (await _walk(climber, p, 10.0)) and reached
	var feet := climber.global_position.y - O.y - 0.9
	_say(reached and absf(feet - 3.0) < 0.15, "M4 a person walks up the east stair onto the upper walkway: feet at %.2f m" % feet)
	climber.queue_free()
	var door_x := -25.0 - 14.0 + 4.0 * 4 + 2.0 - 0.85      # RowWest's fifth room's door
	# (on the upper walkway, so that it is the door that stops them, not the kerb below)
	var knocker := _person(Vector3(door_x, 3.0, -26.6))
	await _walk(knocker, Vector3(door_x, 3.0, -33), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z > -28.2 and kat.z < -27.4 and absf(kat.y - 3.9) < 0.2, "M4 nobody walks into a room through its shut door: stopped at z %.2f against it, on the walkway (feet at %.2f m; the door's face at -28.0)" % [kat.z, kat.y - 0.9])
	knocker.queue_free()

	if "--motel-shots" in args:
		await _shots()
	print("MOTEL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Every room's door, window and wall on both floors, and the back and ends, of one row.
func _row_solid(name: String, at: Vector3, turn: float) -> void:
	var hits := 0
	var looked := 0
	var b := Basis(Vector3.UP, turn)
	for floor in 2:
		var y := 1.3 + 3.0 * floor
		for i in ROOMS:
			var mid := -ROOMS * ROOM_W / 2 + ROOM_W * (i + 0.5)
			for dx in [-0.85, 0.0, 0.85, 1.85]:            # the door, the wall between, the window, the wall to the next
				var a := at + b * Vector3(mid + dx, y, 1.5)
				var c := at + b * Vector3(mid + dx, y, -1.0)
				looked += 1
				hits += 1 if _hit(a, c) else 0
	for k in 7:                                             # the back
		var x := -12.0 + 4.0 * k
		looked += 1
		hits += 1 if _hit(at + b * Vector3(x, 1.5, -DEEP - 2), at + b * Vector3(x, 1.5, -DEEP + 1)) else 0
	for side in [-1.0, 1.0]:                               # the ends
		for zz in [-2.0, -6.0]:
			looked += 1
			hits += 1 if _hit(at + b * Vector3(side * 16.0, 1.5, zz), at + b * Vector3(side * 13.0, 1.5, zz)) else 0
	_say(hits == looked, "M3 %s: every door, window and wall on both floors, its back and its ends are solid: %d of %d places" % [name, hits, looked])


## Where a box of the given size, 0.1 m over the ground, moving from `from` along `dir`, first
## touches something: its middle's coordinate along the way (x or z). 99 if never.
func _drive(from: Vector3, dir: Vector3, most: float, size: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	var steps := int(most / 0.1)
	for i in steps:
		var p := from + dir * (0.1 * i) + Vector3(0, 0.1 + size.y / 2, 0)
		q.transform = Transform3D(Basis.IDENTITY, O + p)
		if not space.intersect_shape(q, 1).is_empty():
			return p.z if absf(dir.z) > 0.5 else p.x
	return 99.0


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(O + a, O + b)).is_empty()


## The height of the first solid thing straight down from `top` over (x, z); -1 if none.
func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(at.x, top, at.z), O + Vector3(at.x, -1.0, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 1.0 if fat else 0.35
	capsule.height = 1.8 if not fat else 2.0
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, 0.95, 0)
	return body


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := O + to
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(goal.x - body.global_position.x, 0, goal.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var v := flat.normalized() * 3.0
		body.velocity = Vector3(v.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, v.z)
		body.move_and_slide()
	return false


func _ground(centre: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.26, 0.26, 0.27)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.position = centre


## Pictures from the street (the street to the south, past z 43), by day and at night: the
## lot's lamps stood where the block puts them and lit as the city lights its lamps (Windows 80).
func _shots() -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var road := MeshInstance3D.new()
	var rm := BoxMesh.new()
	rm.size = Vector3(160, 0.1, 16)
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(0.16, 0.16, 0.17)
	rm.material = rmat
	road.mesh = rm
	holder.add_child(road)
	road.position = Vector3(0, 0.02, 50)
	var block: Dictionary = BlockScene.read(SCENE)
	var lights: Array = []
	for l in block.get("lamps", []):
		var post := (load("res://mods/base/models/lamp_lot.glb") as PackedScene).instantiate() as Node3D
		holder.add_child(post)
		post.position = Vector3(l[0], 0, l[1])
		post.rotation.y = deg_to_rad(float(l[2]))
		var light := OmniLight3D.new()
		light.light_color = Color(1.0, 0.85, 0.6)
		light.light_energy = 7.0
		light.omni_range = 15.0
		light.omni_attenuation = 1.6
		holder.add_child(light)
		light.position = Vector3(l[0], 6.0, l[1])
		lights.append(light)
	var dir := ProjectSettings.globalize_path("res://.test/motel")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := [
		["01_from_the_street", Vector3(44, 1.7, 52), Vector3(0, 4.0, -12), 13.0],
		["02_sign_and_office", Vector3(12, 1.7, 50), Vector3(30, 5.0, 26), 13.0],
		["03_car_park", Vector3(-4, 1.7, 30), Vector3(-10, 3.5, -28), 13.0],
		["04_office_door", Vector3(22, 1.7, 30), Vector3(23.5, 1.5, 18), 13.0],
		["05_from_the_street_at_night", Vector3(44, 1.7, 52), Vector3(0, 4.0, -12), 22.5],
		["06_sign_at_night", Vector3(12, 1.7, 50), Vector3(30, 5.0, 26), 22.5],
	]
	for v in views:
		Rules.set_value("base:time_of_day", float(v[3]))
		for l in lights:
			l.visible = float(v[3]) > 20.0
		for lamp in holder.find_children("RoomLight*", "OmniLight3D", true, false):
			lamp.visible = true
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/motel/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("MOTEL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
