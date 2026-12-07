extends Node
## Development tool: the car dealer block (mods/base/blocks/car_dealer.tscn, written by
## tools/make_car_dealer.py from art/car_dealer.py's models; Windows 57 Part 9 step 8, item 41).
##     -- --host --cardealer --port=24611
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   D1 the scene is read: called Car dealer, the showroom and the shed as buildings, both
##      walk-in; lot lamps, painted bays, the cars on show (ten on the forecourt, two inside)
##      and the office's things are there as data; the district out_roads uses the block;
##   D2 the lit signs glow: the pylon's tubes and the showroom's fascia and fin
##      (core/blocks/glow.gd lit their surfaces);
##   D3 solids on everything a player or car meets: the showroom's glass front (away from
##      the door), its sides, back, fin and roof; the door open; the shed's walls and roof, its
##      two bays open; the sign's legs and the bunting's poles; a car driven north off the
##      street stops at the glass, and one driven into a bay stops at the shed's back wall;
##   D4 a person (a capsule 0.35 m round, 1.8 m tall, walked by move_and_slide) walks in from
##      the street through the showroom's door and into the sales office to the desk; walks
##      into the shed through a bay; and cannot walk through the glass front.
## Ends with CARDEALER: PASS or FAIL. To see it fail: --cardealer-fat walks a person too wide
## for the doors (D4), --cardealer-noglow takes the signs' roles away (D2).
## --cardealer-shots (with a window) saves pictures from the street, by day and at night, to
## .test/car_dealer/.

const BlockScene := preload("res://core/block_scene.gd")
const SCENE := "res://mods/base/blocks/car_dealer.tscn"
const DISTRICT := "res://mods/base/districts/out_roads.json"
const O := Vector3(0, 600, 0)
# From tools/make_car_dealer.py and art/car_dealer.py.
const SHOWROOM := Vector3(-8, 0, -14)
const SHOW_HALF := Vector2(15, 8)
const FRONT_Z := -6.15            # the glass front's middle line
const DOOR_X := -4.0              # the showroom's door, in the block's x
const OFFICE_DOOR := Vector3(0.5, 0, -17)   # the sales office's doorway
const DESK := Vector3(2.5, 0, -19.5)
const FIN := Vector3(5.5, 0, -7.2)
const SHED := Vector3(26, 0, -22)
const SHED_HALF := Vector2(8, 6)
const BAYS := [22.0, 30.0]
const SIGN := Vector3(-36, 0, 36)
const POLES := [-28.0, -21.0, -14.0, -7.0, 0.0, 10.0, 17.0, 24.0, 31.0, 38.0]
const POLE_Z := 39.0

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--cardealer-fat" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "CarDealerTest"
	main.add_child(holder)
	holder.global_position = O

	# --- D1: the scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty() and str(block.get("name", "")) == "Car dealer", "D1 the block scene %s is read, its name %s" % [SCENE, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	_say(builds.has("Showroom") and builds.has("Shed"), "D1 the buildings (each gets level ground and a far box): %s" % ", ".join(builds.keys()))
	_say(builds.has("Showroom") and bool(builds["Showroom"].get("walk_in", false)) and builds.has("Shed") and bool(builds["Shed"].get("walk_in", false)),
		"D1 the showroom and the shed are walk-in buildings")
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
	var cars := int(things.get("base:sedan", 0)) + int(things.get("base:pickup", 0)) + int(things.get("base:van", 0))
	_say(block.get("lamps", []).size() >= 4 and block.get("paint", []).size() >= 10 and cars >= 12
		and things.has("base:pickup") and things.has("base:van") and things.has("base:desk") and things.has("base:tire"),
		"D1 as data: %d lot lamps, %d painted lines, %d cars on show, things %s" % [block.get("lamps", []).size(), block.get("paint", []).size(), cars, things])
	for e in block.get("entities", []):
		var id := str(e["id"])
		var kind := "vehicles" if id in ["base:sedan", "base:pickup", "base:van"] else "props"
		if not ResourceLoader.exists("res://mods/base/%s/%s.json" % [kind, id.get_slice(":", 1)]):
			_say(false, "D1 the thing %s is installed" % id)
	var district = JSON.parse_string(FileAccess.get_file_as_string(DISTRICT))
	_say(district is Dictionary and (district.get("blocks", {}) as Dictionary).has("base:car_dealer"), "D1 the district out_roads (%s) uses base:car_dealer" % DISTRICT)

	var glowing: Array = []
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		if entry["id"] in ["Sign", "Showroom"] and "--cardealer-noglow" in args:
			node.set("roles", {})
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if entry["id"] in ["Sign", "Showroom"]:
			glowing.append(node)
	_ground(Vector3(0, -0.5, 2), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- D2: the signs glow.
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
	_say(lit.size() == 2 and lit.min() >= 2 and power > 1.0, "D2 the pylon's and the showroom's tubes glow: surfaces lit %s, glow %.1f" % [lit, power])

	# --- D3: solids.
	var hits := 0
	var looked := 0
	for x in [-21.0, -16.0, -10.0, -7.0, -1.0, 2.5]:          # the glass front, away from the door and the fin
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, FRONT_Z + 3), Vector3(x, 1.3, FRONT_Z - 2)) else 0
	for z in [-20.0, -16.0, -12.0, -8.5]:
		for side in [-1.0, 1.0]:                             # the west side (glass at its front half) and the east
			var wx: float = SHOWROOM.x + side * SHOW_HALF.x
			looked += 1
			hits += 1 if _hit(Vector3(wx + side * 2, 1.3, z), Vector3(wx - side * 1.5, 1.3, z)) else 0
	for x in [-20.0, -12.0, -4.0, 4.0]:                      # the back
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, SHOWROOM.z - SHOW_HALF.y - 2), Vector3(x, 1.3, SHOWROOM.z - SHOW_HALF.y + 1.5)) else 0
	_say(hits == looked, "D3 the showroom's glass front, sides and back are solid: %d of %d places" % [hits, looked])
	_say(not _hit(Vector3(DOOR_X, 1.3, FRONT_Z + 3.5), Vector3(DOOR_X, 1.3, FRONT_Z - 2.5)), "D3 the showroom's door is open")
	var fin := _down(FIN, 20.0)
	var roof := _down(SHOWROOM, 20.0)
	_say(fin > 11.0 and roof > 6.5 and roof < 7.5, "D3 the fin and the roof are solid: the fin's top at %.2f m (11.5), the roof at %.2f m (7)" % [fin, roof])
	hits = 0
	looked = 0
	for x in [19.5, 26.0, 33.0]:                              # the shed's front between and beside the bays, its back
		looked += 2
		hits += 1 if _hit(Vector3(x, 1.3, SHED.z + SHED_HALF.y + 2), Vector3(x, 1.3, SHED.z + SHED_HALF.y - 1)) else 0
		hits += 1 if _hit(Vector3(x, 1.3, SHED.z - SHED_HALF.y - 2), Vector3(x, 1.3, SHED.z - SHED_HALF.y + 1)) else 0
	for z in [-26.0, -22.0, -18.0]:
		looked += 2
		hits += 1 if _hit(Vector3(SHED.x - SHED_HALF.x - 2, 1.3, z), Vector3(SHED.x - SHED_HALF.x + 1, 1.3, z)) else 0
		hits += 1 if _hit(Vector3(SHED.x + SHED_HALF.x + 2, 1.3, z), Vector3(SHED.x + SHED_HALF.x - 1, 1.3, z)) else 0
	var bays_open := 0
	for x in BAYS:
		bays_open += 0 if _hit(Vector3(x, 1.3, SHED.z + SHED_HALF.y + 3), Vector3(x, 1.3, SHED.z + SHED_HALF.y - 2)) else 1
	var shed_roof := _down(SHED, 20.0)
	_say(hits == looked and bays_open == 2 and shed_roof > 5.5, "D3 the shed's walls are solid (%d of %d places), its bays open (%d of 2), its roof at %.2f m" % [hits, looked, bays_open, shed_roof])
	var legs := 0
	for dz in [-1.6, 1.6]:
		legs += 1 if _hit(SIGN + Vector3(-2, 1.5, dz), SIGN + Vector3(2, 1.5, dz)) else 0
	var poles := 0
	for x in POLES:
		poles += 1 if _hit(Vector3(x, 1.5, POLE_Z - 2), Vector3(x, 1.5, POLE_Z + 2)) else 0
	_say(legs == 2 and poles == POLES.size(), "D3 the sign's legs (%d of 2) and the bunting's poles (%d of %d) are solid" % [legs, poles, POLES.size()])
	var stop := _drive(Vector3(-11, 0, 42), Vector3(0, 0, -1), 60.0, Vector3(2.0, 1.5, 4.6))
	_say(stop < -3.0 and stop > -4.6, "D3 a car driven north off the street across the forecourt stops at the glass: its middle at z %.2f (the glass at %.2f)" % [stop, FRONT_Z])
	var stop2 := _drive(Vector3(BAYS[0], 0, 10), Vector3(0, 0, -1), 50.0, Vector3(2.0, 1.5, 4.6))
	_say(stop2 < -24.8 and stop2 > -26.0, "D3 a car driven into the shed's west bay stops at the back wall: its middle at z %.2f (the wall's face at -27.7)" % stop2)

	# --- D4: a person.
	var person := _person(Vector3(DOOR_X, 0, 36))
	var route := [Vector3(DOOR_X, 0, FRONT_Z + 1.5), Vector3(DOOR_X, 0, FRONT_Z - 2.0), OFFICE_DOOR + Vector3(0, 0, 2.0), OFFICE_DOOR + Vector3(0, 0, -1.2), DESK + Vector3(0, 0, 1.4)]
	var reached := true
	var through := false
	for p in route:
		reached = (await _walk(person, p, 16.0)) and reached
		var local := person.global_position - O
		if local.z < FRONT_Z - 0.4 and absf(local.x - DOOR_X) < 1.2:
			through = true
	var at := person.global_position - O
	_say(reached and through and at.z < OFFICE_DOOR.z - 0.5 and absf(at.y - 0.9) < 0.15,
		"D4 a person walks in from the street through the showroom's door and into the sales office to the desk: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var mech := _person(Vector3(BAYS[1], 0, 0))
	reached = (await _walk(mech, Vector3(BAYS[1], 0, SHED.z + SHED_HALF.y + 1.0), 10.0)) and (await _walk(mech, Vector3(BAYS[1], 0, SHED.z - 3.0), 6.0))
	var mpos := mech.global_position - O
	_say(reached and mpos.z < SHED.z, "D4 a person walks into the shed through the east bay: at z %.2f%s" % [mpos.z, "" if reached else " (blocked)"])
	mech.queue_free()
	var knocker := _person(Vector3(-12, 0, -2))
	await _walk(knocker, Vector3(-12, 0, -12), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z > -6.1 and kat.z < -5.2, "D4 nobody walks through the glass front: stopped at z %.2f (the glass at %.2f)" % [kat.z, FRONT_Z])
	knocker.queue_free()

	if "--cardealer-shots" in args:
		await _shots()
	print("CARDEALER: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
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
	mat.albedo_color = Color(0.27, 0.27, 0.28)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.position = centre


## Pictures from the street (the street to the south, past z 43), by day and at night: the
## lot's lamps stood where the block puts them and lit as the city lights its lamps (Windows 80);
## the cars on show stood where the block puts them (their models only, uncoloured).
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
	road.position = Vector3(0, 0.02, 51)
	var block: Dictionary = BlockScene.read(SCENE)
	for e in block.get("entities", []):
		var id := str(e["id"])
		if not id in ["base:sedan", "base:pickup", "base:van"]:
			continue
		var model_path := "res://mods/base/models/%s.glb" % id.get_slice(":", 1)
		if not ResourceLoader.exists(model_path):
			continue
		var car := (load(model_path) as PackedScene).instantiate() as Node3D
		holder.add_child(car)
		var pos: Array = e.get("pos", [0, 0, 0])
		car.position = Vector3(float(pos[0]), 0.0, float(pos[2]))
		car.rotation.y = deg_to_rad(float(e.get("yaw", 0.0)))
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
	var dir := ProjectSettings.globalize_path("res://.test/car_dealer")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := [
		["01_from_the_street", Vector3(30, 1.7, 52), Vector3(-8, 4.0, -10), 13.0],
		["02_sign_and_forecourt", Vector3(-16, 1.7, 52), Vector3(-30, 5.5, 30), 13.0],
		["03_showroom_door", Vector3(-1, 1.7, 14), Vector3(-5, 2.5, -8), 13.0],
		["04_shed_bays", Vector3(22, 1.7, 6), Vector3(26, 2.5, -20), 13.0],
		["05_from_the_street_at_night", Vector3(30, 1.7, 52), Vector3(-8, 4.0, -10), 22.5],
		["06_sign_at_night", Vector3(-16, 1.7, 52), Vector3(-30, 5.5, 30), 22.5],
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
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/car_dealer/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("CARDEALER %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
