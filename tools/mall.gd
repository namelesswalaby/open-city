extends Node
## Development tool: the shopping mall block (mods/base/blocks/mall.tscn, written by
## tools/make_mall.py from art/mall.py's models; Windows 57 Part 9 step 8, item 40).
##     -- --host --mall --port=24611
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   M1 the scene is read: called Shopping mall, the hall, the anchor store, the units and the
##      service yard as buildings, the first three walk-in; lot lamps, painted bays, parked
##      cars, trolleys, shelves, checkouts and the yard's bins are there as data, every thing
##      installed; the district north_east (Lakegate) uses the block;
##   M2 the lit signs glow: the portal's MALL, the store's MART, the units' fascia rings and the
##      pylon (core/blocks/glow.gd lit their surfaces);
##   M3 solids on everything a player or car meets: the hall's front and its portal glass, the
##      store's front and glass, the units' shopfronts, every side and back; the four doorways
##      and the passage between hall and store open; the roofs, the portal, the canopy and the
##      dock; the yard's walls, its gate open; the bollards and the sign's legs; a car driven
##      north off the street stops at the hall's front, one driven at either main door stops at
##      its bollards, and one driven in through the yard's gate stops at the yard's far wall;
##   M4 a person (a capsule 0.35 m round, 1.8 m tall, walked by move_and_slide) walks in from
##      the street between the bollards, through the portal's door, across the concourse and
##      through the passage into the store, and out of the store's own door to the car park;
##      walks into a unit and into the yard through its gate; and cannot walk through glass.
## Ends with MALL: PASS or FAIL. To see it fail: --mall-fat walks a person too wide for the
## doors and the bollards (M4), --mall-noglow takes the signs' roles away (M2).
## --mall-shots (with a window) saves pictures from the street, by day and at night, to
## .test/mall/.

const BlockScene := preload("res://core/block_scene.gd")
const SCENE := "res://mods/base/blocks/mall.tscn"
const DISTRICT := "res://mods/base/districts/north_east.json"
const O := Vector3(0, 600, 0)
# From tools/make_mall.py and art/mall.py, in the block's metres.
const FRONT_Z := -12.15           # the line of the fronts (hall, store, units)
const PORTAL_Z := -10.2           # the hall portal's glass
const HALL_DOOR := -1.0
const STORE_DOOR := -28.0
const UNIT_DOORS := [18.33, 27.0, 35.67]
const HALL_BOLLARDS_Z := -8.4
const STORE_BOLLARDS_Z := -10.4
const PASSAGE_Z := -28.0
const SIGN := Vector3(36, 0, 37)
const GATE_Z := -36.0

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--mall-fat" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "MallTest"
	main.add_child(holder)
	holder.global_position = O

	# --- M1: the scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty() and str(block.get("name", "")) == "Shopping mall", "M1 the block scene %s is read, its name %s" % [SCENE, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	_say(builds.has("Hall") and builds.has("Anchor") and builds.has("Units") and builds.has("Yard"), "M1 the buildings (each gets level ground and a far box): %s" % ", ".join(builds.keys()))
	var walk_in := 0
	for id in ["Hall", "Anchor", "Units"]:
		walk_in += 1 if builds.has(id) and bool(builds[id].get("walk_in", false)) else 0
	_say(walk_in == 3, "M1 the hall, the store and the units are walk-in buildings (%d of 3)" % walk_in)
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
	var cars := int(things.get("base:sedan", 0)) + int(things.get("base:pickup", 0)) + int(things.get("base:van", 0))
	_say(block.get("lamps", []).size() >= 6 and block.get("paint", []).size() >= 60 and cars >= 8
		and int(things.get("base:shopping_trolley", 0)) >= 4 and int(things.get("base:shelf", 0)) >= 6
		and int(things.get("base:counter", 0)) >= 4 and things.has("base:dumpster"),
		"M1 as data: %d lot lamps, %d painted lines, %d parked cars, things %s" % [block.get("lamps", []).size(), block.get("paint", []).size(), cars, things])
	for e in block.get("entities", []):
		var id := str(e["id"])
		var kind := "vehicles" if id in ["base:sedan", "base:pickup", "base:van"] else "props"
		if not ResourceLoader.exists("res://mods/base/%s/%s.json" % [kind, id.get_slice(":", 1)]):
			_say(false, "M1 the thing %s is installed" % id)
	var district = JSON.parse_string(FileAccess.get_file_as_string(DISTRICT))
	_say(district is Dictionary and (district.get("blocks", {}) as Dictionary).has("base:mall"), "M1 the district north_east, Lakegate (%s), uses base:mall" % DISTRICT)

	var glowing: Array = []
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		var lit_one: bool = entry["id"] in ["Sign", "Hall", "Anchor", "Units"]
		if lit_one and "--mall-noglow" in args:
			node.set("roles", {})
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if lit_one:
			glowing.append(node)
	_ground(Vector3(0, -0.5, 2), Vector3(120, 1, 120))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- M2: the signs glow.
	var lit := []
	var power := 0.0
	for node: Node3D in glowing:
		lit.append(int(node.get("lit")))
		for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			for i in mi.get_surface_override_material_count():
				var mat := mi.get_surface_override_material(i) as ShaderMaterial
				var g = mat.get_shader_parameter("glow_power") if mat != null else null
				if g != null:
					power = maxf(power, float(g))
	_say(lit.size() == 4 and lit.min() >= 1 and power > 1.0, "M2 the portal's, the store's, the units' and the pylon's tubes glow: surfaces lit %s, glow %.1f" % [lit, power])

	# --- M3: solids.
	var hits := 0
	var looked := 0
	for x in [-38.0, -35.0, -31.0, -25.0, -20.0, -12.0, -9.0, 8.0, 12.0, 15.5, 21.0, 25.0, 29.0, 33.0, 38.0]:   # the fronts, away from the doors
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, FRONT_Z + 4), Vector3(x, 1.3, FRONT_Z - 2)) else 0
	for x in [-5.0, -4.0, 2.0, 3.0]:                           # the portal's glass
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, PORTAL_Z + 3), Vector3(x, 1.3, PORTAL_Z - 1.5)) else 0
	_say(hits == looked, "M3 the fronts, shopfronts and portal glass are solid: %d of %d places" % [hits, looked])
	hits = 0
	looked = 0
	for z in [-32.0, -20.0]:                                   # the store's west side, the units' east side
		looked += 2
		hits += 1 if _hit(Vector3(-42, 1.3, z), Vector3(-38, 1.3, z)) else 0
		hits += 1 if _hit(Vector3(42, 1.3, z + 6), Vector3(38, 1.3, z + 6)) else 0
	for x in [-34.0, -22.0, -10.0, 5.0]:                       # the backs of the store and the hall
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, -39), Vector3(x, 1.3, -34)) else 0
	for x in [17.0, 31.0, 36.0]:                               # the units' backs, from the yard (over the dock's height)
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.5, -31.5), Vector3(x, 1.5, -28.0)) else 0
	for x in [18.0, 27.0, 36.0]:                               # the yard's walls: north
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, -44), Vector3(x, 1.3, -40)) else 0
	for z in [-40.0, -37.5]:                                   # west (behind the hall's back corner)
		looked += 1
		hits += 1 if _hit(Vector3(11, 1.3, z), Vector3(16, 1.3, z)) else 0
	for z in [-41.0, -31.5]:                                   # east, either side of the gate
		looked += 1
		hits += 1 if _hit(Vector3(44, 1.3, z), Vector3(37, 1.3, z)) else 0
	_say(hits == looked, "M3 the sides, the backs and the yard's walls are solid: %d of %d places" % [hits, looked])
	var open := []
	open.append(not _hit(Vector3(HALL_DOOR, 1.3, -9.0), Vector3(HALL_DOOR, 1.3, -15.0)))
	open.append(not _hit(Vector3(STORE_DOOR, 1.3, -11.5), Vector3(STORE_DOOR, 1.3, -15.0)))
	for x in UNIT_DOORS:
		open.append(not _hit(Vector3(x, 1.3, -8.0), Vector3(x, 1.3, -15.0)))
	open.append(not _hit(Vector3(-12, 1.3, PASSAGE_Z), Vector3(-20, 1.3, PASSAGE_Z)))
	open.append(not _hit(Vector3(44, 1.3, GATE_Z), Vector3(36, 1.3, GATE_Z)))
	_say(not false in open, "M3 open: the hall's door, the store's, the three units', the passage, the yard's gate: %s" % [open])
	var portal := _down(Vector3(HALL_DOOR, 0, -11.2), 20.0)
	var hall_roof := _down(Vector3(6, 0, -24), 20.0)
	var store_roof := _down(Vector3(-28, 0, -24), 20.0)
	var units_roof := _down(Vector3(27, 0, -21), 20.0)
	var canopy := _down(Vector3(20, 0, -10.5), 20.0)
	var dock := _down(Vector3(24, 0, -31), 20.0)
	_say(portal > 11.5 and absf(hall_roof - 8.0) < 0.3 and absf(store_roof - 9.0) < 0.3 and absf(units_roof - 6.5) < 0.6 and canopy > 3.2 and canopy < 3.8 and absf(dock - 1.2) < 0.1,
		"M3 roofs: the portal %.2f m (12), the hall %.2f (8), the store %.2f (9), the units %.2f (6.5), the canopy %.2f (3.6), the dock %.2f (1.2)" % [portal, hall_roof, store_roof, units_roof, canopy, dock])
	var bollards := 0
	for x in [-3.1, -1.7, -0.3, 1.1]:
		bollards += 1 if _hit(Vector3(x, 0.6, HALL_BOLLARDS_Z - 1), Vector3(x, 0.6, HALL_BOLLARDS_Z + 1)) else 0
	for x in [-30.1, -28.7, -27.3, -25.9]:
		bollards += 1 if _hit(Vector3(x, 0.6, STORE_BOLLARDS_Z - 1), Vector3(x, 0.6, STORE_BOLLARDS_Z + 1)) else 0
	var legs := 0
	for dz in [-2.0, 2.0]:
		legs += 1 if _hit(SIGN + Vector3(-2, 1.5, dz), SIGN + Vector3(2, 1.5, dz)) else 0
	_say(bollards == 8 and legs == 2, "M3 the bollards (%d of 8) and the sign's legs (%d of 2) are solid" % [bollards, legs])
	var car := Vector3(2.0, 1.5, 4.6)
	var stop := _drive(Vector3(-9, 0, 42), Vector3(0, 0, -1), 60.0, car)
	_say(stop < -9.4 and stop > -10.2, "M3 a car driven north off the street across the car park stops at the hall's front: its middle at z %.2f (the front at %.2f)" % [stop, FRONT_Z])
	var stop_hall := _drive(Vector3(HALL_DOOR, 0, 42), Vector3(0, 0, -1), 60.0, car)
	var stop_store := _drive(Vector3(STORE_DOOR, 0, 42), Vector3(0, 0, -1), 60.0, car)
	_say(stop_hall > -6.6 and stop_hall < -5.4 and stop_store > -8.6 and stop_store < -7.4,
		"M3 a car driven at the mall's door stops at its bollards (middle at z %.2f, bollards %.1f), one at the store's door at its own (%.2f, bollards %.1f)" % [stop_hall, HALL_BOLLARDS_Z, stop_store, STORE_BOLLARDS_Z])
	var stop_yard := _drive(Vector3(55, 0, GATE_Z), Vector3(-1, 0, 0), 50.0, Vector3(4.6, 1.5, 2.0))
	_say(stop_yard > 16.0 and stop_yard < 17.2, "M3 a lorry's box driven in through the yard's gate stops at the yard's west wall: its middle at x %.2f (the wall's face at 14.3)" % stop_yard)

	# --- M4: a person.
	var person := _person(Vector3(HALL_DOOR, 0, 40))
	var route := [Vector3(HALL_DOOR, 0, -6.5), Vector3(HALL_DOOR, 0, -14.0), Vector3(-12, 0, -26), Vector3(-14.0, 0, PASSAGE_Z), Vector3(-18.5, 0, PASSAGE_Z), Vector3(STORE_DOOR, 0, -21.0)]
	var reached := true
	var through := false
	var passed := false
	for p in route:
		reached = (await _walk(person, p, 20.0)) and reached
		var local := person.global_position - O
		if local.z < FRONT_Z - 0.5 and absf(local.x - HALL_DOOR) < 1.6:
			through = true
		if local.x < -16.6:
			passed = true
	var at := person.global_position - O
	_say(reached and through and passed and at.x < -20 and at.z < FRONT_Z and absf(at.y - 0.9) < 0.15,
		"M4 a person walks in from the street between the bollards, through the portal, across the concourse and through the passage into the store: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	reached = (await _walk(person, Vector3(STORE_DOOR, 0, -14.0), 6.0)) and (await _walk(person, Vector3(STORE_DOOR, 0, -6.0), 6.0))
	at = person.global_position - O
	_say(reached and at.z > -7.0, "M4 and out of the store's own door between its bollards to the car park: at z %.2f%s" % [at.z, "" if reached else " (blocked)"])
	person.queue_free()
	var shopper := _person(Vector3(UNIT_DOORS[1], 0, 0))
	reached = (await _walk(shopper, Vector3(UNIT_DOORS[1], 0, -11.0), 6.0)) and (await _walk(shopper, Vector3(UNIT_DOORS[1], 0, -18.0), 6.0))
	var spos := shopper.global_position - O
	_say(reached and spos.z < -16.0, "M4 a person walks into the middle unit: at z %.2f%s" % [spos.z, "" if reached else " (blocked)"])
	shopper.queue_free()
	var porter := _person(Vector3(50, 0, GATE_Z))
	reached = await _walk(porter, Vector3(33, 0, GATE_Z), 10.0)
	var ppos := porter.global_position - O
	_say(reached and ppos.x < 36.0, "M4 a person walks into the service yard through its gate: at x %.2f%s" % [ppos.x, "" if reached else " (blocked)"])
	porter.queue_free()
	var knocker := _person(Vector3(-5, 0, -6))
	await _walk(knocker, Vector3(-5, 0, -14), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z > PORTAL_Z and kat.z < PORTAL_Z + 0.8, "M4 nobody walks through the portal's glass: stopped at z %.2f (the glass at %.2f)" % [kat.z, PORTAL_Z])
	knocker.queue_free()

	if "--mall-shots" in args:
		await _shots()
	print("MALL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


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
	capsule.radius = 1.3 if fat else 0.35
	capsule.height = 1.8 if not fat else 2.8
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
	mat.albedo_color = Color(0.25, 0.25, 0.26)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.position = centre


## Pictures from the street (the street to the south, past z 43), by day and at night: the
## lot's lamps, the parked cars and the trolleys stood where the block puts them (models only),
## the painted bays drawn as thin white strips, the lamps lit at night as the city lights its
## lamps (Windows 80).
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
	road.position = Vector3(0, 0.02, 52)
	var block: Dictionary = BlockScene.read(SCENE)
	var white := StandardMaterial3D.new()
	white.albedo_color = Color(0.9, 0.9, 0.86)
	for p in block.get("paint", []):
		var line := MeshInstance3D.new()
		var lm := BoxMesh.new()
		var pos: Vector3 = Vector3(float(p.get("pos", [0, 0, 0])[0]), 0, float(p.get("pos", [0, 0, 0])[2])) if p is Dictionary else Vector3.ZERO
		var size: Array = p.get("size", [0.12, 0, 5.4]) if p is Dictionary else [0.12, 0, 5.4]
		lm.size = Vector3(float(size[0]), 0.02, float(size[2]))
		lm.material = white
		line.mesh = lm
		holder.add_child(line)
		line.position = pos + Vector3(0, 0.02, 0)
	for e in block.get("entities", []):
		var id := str(e["id"])
		var model_path := "res://mods/base/models/%s.glb" % id.get_slice(":", 1)
		if not ResourceLoader.exists(model_path):
			continue
		var thing := (load(model_path) as PackedScene).instantiate() as Node3D
		holder.add_child(thing)
		var pos: Array = e.get("pos", [0, 0, 0])
		thing.position = Vector3(float(pos[0]), 0.0 if id in ["base:sedan", "base:pickup", "base:van"] else float(pos[1]) - 0.5, float(pos[2]))
		thing.rotation.y = deg_to_rad(float(e.get("yaw", 0.0)))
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
	var dir := ProjectSettings.globalize_path("res://.test/mall")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := [
		["01_from_the_street", Vector3(30, 1.7, 54), Vector3(-6, 5.0, -14), 13.0],
		["02_the_portal", Vector3(6, 1.7, 14), Vector3(-1, 6.0, -12), 13.0],
		["03_store_and_trolleys", Vector3(-18, 1.7, 8), Vector3(-30, 4.0, -12), 13.0],
		["04_units_walkway", Vector3(10, 1.7, -4), Vector3(30, 2.5, -14), 13.0],
		["05_sign_from_the_street", Vector3(16, 1.7, 52), Vector3(36, 7.0, 37), 13.0],
		["06_from_the_street_at_night", Vector3(30, 1.7, 54), Vector3(-6, 5.0, -14), 22.5],
		["07_the_portal_at_night", Vector3(6, 1.7, 14), Vector3(-1, 6.0, -12), 22.5],
		["08_concourse", Vector3(8, 1.7, -14), Vector3(-15, 1.5, -28), 13.0],
	]
	for v in views:
		Rules.set_value("base:time_of_day", float(v[3]))
		for l in lights:
			l.visible = float(v[3]) > 20.0
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/mall/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("MALL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
