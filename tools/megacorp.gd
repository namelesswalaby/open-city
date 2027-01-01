extends Node
## Check: the Megacorp blocks (item 271), Mega Mart (mods/base/blocks/mega_mart.tscn) and the
## Megacorp tower (megacorp_tower.tscn), written by tools/make_megacorp.py from art/megacorp.py's
## models in the brand's colours (mods/base/brands/megacorp.json).
##     -- --host --megacorp --port=24601
## Reads each block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   K1 the scenes are read: Mega Mart with its store (walk-in), pylon, billboard and two vans,
##      lot lamps, every line of its 72 parking bays drawn, parked cars and trolleys; the tower (walk-in) with its stone
##      sign, billboard, van, lamps and benches; every thing installed; the brand's file names
##      Megacorp and Mega Mart; the game's map (region.json) puts each block on one square;
##   K2 the marks glow: the store's sign, the pylon, the tower's crown and the stone sign;
##   K3 solids: the store's front either side of the glass, its glass, sides and back; its
##      doorway open; its roof at 10 m and its bollards; the tower's lobby front and glass, its
##      doorway open, its lobby ceiling at 6 m and its roof over 100 m; a car driven off the
##      street at the store's door stops at its bollards;
##   K4 a person (a capsule 0.35 m round, 1.8 m tall) walks in from the street between the
##      bollards, through the store's door and down the middle of the shop floor to its back
##      wall, and out again; walks in from the street, across the plaza and through the tower's
##      door to the reception desk; and cannot walk through the store's glass.
## Ends with MEGACORP: PASS or FAIL. To see it fail: --megacorp-fat walks a person too wide for
## the doors (K4), --megacorp-noglow takes the marks' glow away (K2).
## --megacorp-shots (with a window) saves pictures from the street, by day and at night, to
## .test/megacorp/.

const BlockScene := preload("res://core/block_scene.gd")
const Square := preload("res://core/square.gd")
const MART := "res://mods/base/blocks/mega_mart.tscn"
const TOWER := "res://mods/base/blocks/megacorp_tower.tscn"
const BRAND := "res://mods/base/brands/megacorp.json"
const MAP := "res://mods/base/maps/region.json"
const O_MART := Vector3(0, 600, 0)
const O_TOWER := Vector3(300, 600, 0)
# From tools/make_megacorp.py and art/megacorp.py, in the block's metres.
const STORE_FRONT_Z := -4.15
const STORE_BOLLARDS_Z := 1.0
const STORE_BACK_Z := -39.7
const TOWER_FRONT_Z := 3.85
const DESK_Z := 5.5 - 10.0
const BAY := 2.8
const BAY_ROWS := [6.0, 20.0, 25.4]
const BAY_RUNS := [-38.0, 3.0]       # the first line of each run of twelve bays, either side of the walk to the door

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D
var origin := O_MART


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--megacorp-fat" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "MegacorpTest"
	main.add_child(holder)

	# --- K1: the scenes, the brand and the map.
	var mart: Dictionary = BlockScene.read(MART)
	var tower: Dictionary = BlockScene.read(TOWER)
	_say(str(mart.get("name", "")) == "Mega Mart" and str(tower.get("name", "")) == "Megacorp tower", "K1 the block scenes are read: %s, %s" % [mart.get("name", "?"), tower.get("name", "?")])
	var mb := _builds(mart)
	var tb := _builds(tower)
	_say(mb.has("Store") and bool(mb["Store"].get("walk_in", false)) and tb.has("Tower") and bool(tb["Tower"].get("walk_in", false)),
		"K1 the store and the tower are walk-in buildings (Mega Mart's buildings %s; the tower's %s)" % [", ".join(mb.keys()), ", ".join(tb.keys())])
	var mp := _pieces(mart)
	var tp := _pieces(tower)
	_say(mp.has("Sign") and mp.has("Billboard") and mp.has("Van1") and mp.has("Van2") and tp.has("StoneSign") and tp.has("Billboard") and tp.has("Van"),
		"K1 the marks about: Mega Mart's pylon, billboard and two vans; the tower's stone sign, billboard and van (pieces %s / %s)" % [mp.keys(), tp.keys()])
	var mt := _things(mart)
	var tt := _things(tower)
	var cars := int(mt.get("base:sedan", 0)) + int(mt.get("base:pickup", 0)) + int(mt.get("base:van", 0))
	_say(mart.get("lamps", []).size() >= 6 and cars >= 6 and int(mt.get("base:shopping_trolley", 0)) >= 4
		and tower.get("lamps", []).size() >= 4 and int(tt.get("base:bench", 0)) >= 3 and int(tt.get("base:sedan", 0)) >= 2,
		"K1 as data: Mega Mart %d lamps, %d cars, things %s; the tower %d lamps, things %s" % [mart.get("lamps", []).size(), cars, mt, tower.get("lamps", []).size(), tt])
	var drawn := _lines_drawn(mart)
	var left_out: Array = []
	for z: float in BAY_ROWS:
		for west: float in BAY_RUNS:
			for i in 13:
				var at := Vector2(west + i * BAY, z)
				if not drawn.any(func(l): return at.distance_to(l) < 0.02):
					left_out.append(at)
	_say(left_out.is_empty() and drawn.size() == 78, "K1 the ground draws %d lines of the car park's 78, %d of them missing%s" % [drawn.size(), left_out.size(), "" if left_out.is_empty() else ", the first at %s" % left_out[0]])
	for block in [mart, tower]:
		for e in block.get("entities", []):
			var id := str(e["id"])
			var kind := "vehicles" if id in ["base:sedan", "base:pickup", "base:van"] else "props"
			if not ResourceLoader.exists("res://mods/base/%s/%s.json" % [kind, id.get_slice(":", 1)]):
				_say(false, "K1 the thing %s is installed" % id)
	var brand = JSON.parse_string(FileAccess.get_file_as_string(BRAND))
	var companies: Array = brand.get("companies", []) if brand is Dictionary else []
	_say(brand is Dictionary and str(brand.get("name", "")) == "Megacorp" and companies.size() >= 1 and str(companies[0].get("name", "")) == "Mega Mart",
		"K1 the brand's file %s: %s, its first company %s" % [BRAND, brand.get("name", "?") if brand is Dictionary else "?", companies[0].get("name", "?") if companies.size() > 0 else "none"])
	var on_map := _on_map()
	_say(on_map.get("base:mega_mart", 0) == 1 and on_map.get("base:megacorp_tower", 0) == 1, "K1 the game's map puts each on one square: %s" % [on_map])

	# Stand both blocks' pieces up, each on its own ground.
	var glowing: Array = []
	for pair in [[mart, O_MART], [tower, O_TOWER]]:
		for entry_node in BlockScene.pieces(pair[0]):
			var entry: Dictionary = entry_node[0]
			var node: Node3D = entry_node[1]
			var lit_one: bool = entry["id"] in ["Store", "Sign", "Tower", "StoneSign"]
			if lit_one and "--megacorp-noglow" in args:
				node.set("roles", {})
			holder.add_child(node)
			node.transform = Transform3D(entry["basis"], pair[1] + Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
			if lit_one:
				glowing.append(node)
		_ground(pair[1] + Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- K2: the marks glow.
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
	_say(lit.size() == 4 and lit.min() >= 2 and power > 1.0, "K2 the store's sign, the pylon, the tower's crown and the stone sign glow: surfaces lit %s, glow %.1f" % [lit, power])

	# --- K3: solids, Mega Mart.
	origin = O_MART
	var hits := 0
	var looked := 0
	for x in [-30.0, -20.0, -12.0, 12.0, 20.0, 30.0]:          # the front, away from the glass
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, STORE_FRONT_Z + 3), Vector3(x, 1.3, STORE_FRONT_Z - 2)) else 0
	for x in [-8.0, -4.0, 4.0, 8.0]:                           # the glass either side of the door
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, STORE_FRONT_Z + 3), Vector3(x, 1.3, STORE_FRONT_Z - 1.5)) else 0
	for z in [-34.0, -22.0, -10.0]:                            # the sides
		looked += 2
		hits += 1 if _hit(Vector3(-36, 1.3, z), Vector3(-30, 1.3, z)) else 0
		hits += 1 if _hit(Vector3(34, 1.3, z), Vector3(30, 1.3, z)) else 0
	for x in [-24.0, 0.0, 24.0]:                               # the back
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, -44), Vector3(x, 1.3, -38)) else 0
	_say(hits == looked, "K3 Mega Mart's front, glass, sides and back are solid: %d of %d places" % [hits, looked])
	var door_open := not _hit(Vector3(0, 1.3, 3.0), Vector3(0, 1.3, -12.0))
	var roof := _down(Vector3(-20, 0, -22), 30.0)
	var bollards := 0
	for x in [-2.1, -0.7, 0.7, 2.1]:
		bollards += 1 if _hit(Vector3(x, 0.6, STORE_BOLLARDS_Z - 1), Vector3(x, 0.6, STORE_BOLLARDS_Z + 1)) else 0
	_say(door_open and absf(roof - 10.0) < 0.3 and bollards == 4, "K3 the store's doorway is open (%s), its roof at %.2f m (10), its bollards solid (%d of 4)" % [door_open, roof, bollards])
	var stop := _drive(Vector3(0, 0, 42), Vector3(0, 0, -1), 60.0, Vector3(2.0, 1.5, 4.6))
	_say(stop > 2.6 and stop < 4.0, "K3 a car driven off the street at the store's door stops at its bollards: its middle at z %.2f (bollards at %.1f)" % [stop, STORE_BOLLARDS_Z])
	# --- K3: solids, the tower.
	origin = O_TOWER
	hits = 0
	looked = 0
	for x in [-13.0, -11.0, -6.0, -3.0, 3.0, 6.0, 11.0, 13.0]:
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.3, TOWER_FRONT_Z + 3), Vector3(x, 1.3, TOWER_FRONT_Z - 2)) else 0
	for z in [-20.0, -10.0]:
		looked += 2
		hits += 1 if _hit(Vector3(-20, 1.3, z), Vector3(-12, 1.3, z)) else 0
		hits += 1 if _hit(Vector3(20, 1.3, z), Vector3(12, 1.3, z)) else 0
	_say(hits == looked, "K3 the tower's lobby front, glass and sides are solid: %d of %d places" % [hits, looked])
	var tdoor := not _hit(Vector3(0, 1.3, 9.0), Vector3(0, 1.3, -1.0))
	var ceiling := _down(Vector3(-9, 0, -14), 5.5)
	var top := _down(Vector3(-13, 0, -23), 150.0)
	_say(tdoor and ceiling < 0 and top > 97.0 and top < 110.0, "K3 the tower's doorway is open (%s), nothing under 5.5 m in the lobby (%.2f), its roof at %.2f m (98)" % [tdoor, ceiling, top])

	# --- K4: a person.
	origin = O_MART
	var person := _person(Vector3(0, 0, 40))
	var reached := true
	var inside := false
	for p in [Vector3(0, 0, 4.0), Vector3(0, 0, -8.0), Vector3(0, 0, -36.0)]:
		reached = (await _walk(person, p, 20.0)) and reached
		if (person.global_position - O_MART).z < STORE_FRONT_Z - 1.0:
			inside = true
	var at := person.global_position - O_MART
	_say(reached and inside and at.z < -35.0, "K4 a person walks in from the street between the bollards, through Mega Mart's door and down the shop floor to its back: at (%.2f, %.2f)%s" % [at.x, at.z, "" if reached else " (blocked)"])
	reached = await _walk(person, Vector3(0, 0, 6.0), 20.0)
	at = person.global_position - O_MART
	_say(reached and at.z > 5.0, "K4 and out again to the car park: at z %.2f%s" % [at.z, "" if reached else " (blocked)"])
	person.queue_free()
	var knocker := _person(Vector3(-6, 0, 0))
	await _walk(knocker, Vector3(-6, 0, -10), 4.0)
	var kat := knocker.global_position - O_MART
	_say(kat.z > STORE_FRONT_Z, "K4 nobody walks through the store's glass: stopped at z %.2f (the glass at %.2f)" % [kat.z, STORE_FRONT_Z])
	knocker.queue_free()
	origin = O_TOWER
	var clerk := _person(Vector3(4, 0, 40))
	reached = (await _walk(clerk, Vector3(0, 0, 10.0), 20.0)) and (await _walk(clerk, Vector3(0, 0, 1.0), 8.0)) and (await _walk(clerk, Vector3(-4.0, 0, DESK_Z + 1.2), 8.0))
	var cat := clerk.global_position - O_TOWER
	_say(reached and cat.z < TOWER_FRONT_Z - 1.0, "K4 a person walks across the plaza and through the tower's door to the reception desk: at (%.2f, %.2f)%s" % [cat.x, cat.z, "" if reached else " (blocked)"])
	clerk.queue_free()

	if "--megacorp-shots" in args:
		await _shots(mart, tower)
	print("MEGACORP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _builds(block: Dictionary) -> Dictionary:
	var out := {}
	for b in block.get("buildings", []):
		out[str(b.get("id", ""))] = b
	return out


func _pieces(block: Dictionary) -> Dictionary:
	var out := {}
	for p in block.get("pieces", []):
		out[str(p.get("id", ""))] = p
	return out


func _things(block: Dictionary) -> Dictionary:
	var out := {}
	for e in block.get("entities", []):
		out[str(e.get("id", ""))] = int(out.get(str(e.get("id", "")), 0)) + 1
	return out


## The middle of every whole line of bay paint the ground draws: of the first MAX_PAINT rectangles, each that is one, and each
## stripe of one that is striped (as the ground's shader lays them, core/square.gd), less a stripe its rectangle's edge cuts in half.
## (A driveway's lines are paint too, and no bay's: tools/driveways.gd.)
func _lines_drawn(block: Dictionary) -> Array:
	var out: Array = []
	for slab: Dictionary in block.get("paint", []).slice(0, Square.MAX_PAINT):
		var x := float(slab["pos"][0])
		var z := float(slab["pos"][2])
		var wide := float(slab["size"][0])
		if not slab.has("stripes"):
			if _bay_line(slab):
				out.append(Vector2(x, z))
			continue
		var step := float(slab["stripes"][0])
		var half := float(slab["stripes"][1]) * 0.5
		for i in int(wide / step) + 1:
			if i * step >= half and i * step <= wide - half:
				out.append(Vector2(x - wide * 0.5 + i * step, z))
	return out


## Is a plain rectangle of paint one bay's line: a hand wide and 5.4 m long?
func _bay_line(slab: Dictionary) -> bool:
	return absf(float(slab["size"][0]) - 0.12) < 0.01 and absf(float(slab["size"][2]) - 5.4) < 0.01


## How many squares of the game's map hold each Megacorp block (its grid's letters).
func _on_map() -> Dictionary:
	var m = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var out := {"base:mega_mart": 0, "base:megacorp_tower": 0}
	if not m is Dictionary:
		return out
	var legend: Dictionary = m.get("legend", {})
	for row in m.get("grid", {}).get("rows", []):
		for ch in str(row):
			var b := str(legend.get(ch, ""))
			if out.has(b):
				out[b] += 1
	for c in m.get("cells", []):
		var b := str(c.get("block", ""))
		if out.has(b):
			out[b] += 1
	return out


## Where a box of the given size, 0.1 m over the ground, moving from `from` along `dir`, first
## touches something: its middle's coordinate along the way (x or z). 99 if never.
func _drive(from: Vector3, dir: Vector3, most: float, size: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	for i in int(most / 0.1):
		var p := from + dir * (0.1 * i) + Vector3(0, 0.1 + size.y / 2, 0)
		q.transform = Transform3D(Basis.IDENTITY, origin + p)
		if not space.intersect_shape(q, 1).is_empty():
			return p.z if absf(dir.z) > 0.5 else p.x
	return 99.0


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(origin + a, origin + b)).is_empty()


## The height of the first solid thing straight down from `top` over (x, z); -1 if none above 0.2 m.
func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(origin + Vector3(at.x, top, at.z), origin + Vector3(at.x, 0.2, at.z)))
	return hit["position"].y - origin.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 2.4 if fat else 0.35
	capsule.height = 1.8 if not fat else 4.8
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = origin + at + Vector3(0, 0.95 if not fat else 2.45, 0)
	return body


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := origin + to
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


## Pictures from the street, by day and at night: the blocks' lot lamps, cars and things stood
## where the blocks put them (models only), the bays drawn as thin white strips.
func _shots(mart: Dictionary, tower: Dictionary) -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var lights: Array = []
	for pair in [[mart, O_MART], [tower, O_TOWER]]:
		var o: Vector3 = pair[1]
		var road := MeshInstance3D.new()
		var rm := BoxMesh.new()
		rm.size = Vector3(160, 0.1, 16)
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(0.16, 0.16, 0.17)
		rm.material = rmat
		road.mesh = rm
		holder.add_child(road)
		road.position = o + Vector3(0, 0.02, 52)
		var white := StandardMaterial3D.new()
		white.albedo_color = Color(0.9, 0.9, 0.86)
		var strips: Array = _lines_drawn(pair[0]).map(func(l): return [l.x, l.y, 0.12, 5.4])      # (a striped rectangle is its lines, not a white sheet)
		for p: Dictionary in pair[0].get("paint", []):
			if not p.has("stripes") and not _bay_line(p):
				strips.append([p["pos"][0], p["pos"][2], p["size"][0], p["size"][2]])
		for st: Array in strips:
			var line := MeshInstance3D.new()
			var lm := BoxMesh.new()
			lm.size = Vector3(float(st[2]), 0.02, float(st[3]))
			lm.material = white
			line.mesh = lm
			holder.add_child(line)
			line.position = o + Vector3(float(st[0]), 0.02, float(st[1]))
		for e in pair[0].get("entities", []):
			var id := str(e["id"])
			var model_path := "res://mods/base/models/%s.glb" % id.get_slice(":", 1)
			if not ResourceLoader.exists(model_path):
				continue
			var thing := (load(model_path) as PackedScene).instantiate() as Node3D
			holder.add_child(thing)
			var pos: Array = e.get("pos", [0, 0, 0])
			thing.position = o + Vector3(float(pos[0]), 0.0 if id in ["base:sedan", "base:pickup", "base:van"] else float(pos[1]) - 0.5, float(pos[2]))
			thing.rotation.y = deg_to_rad(float(e.get("yaw", 0.0)))
		for l in pair[0].get("lamps", []):
			var post := (load("res://mods/base/models/lamp_lot.glb") as PackedScene).instantiate() as Node3D
			holder.add_child(post)
			post.position = o + Vector3(l[0], 0, l[1])
			var light := OmniLight3D.new()
			light.light_color = Color(1.0, 0.85, 0.6)
			light.light_energy = 7.0
			light.omni_range = 15.0
			holder.add_child(light)
			light.position = o + Vector3(l[0], 6.0, l[1])
			lights.append(light)
	var dir := ProjectSettings.globalize_path("res://.test/megacorp")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 3000.0
	holder.add_child(cam)
	var views := [
		["01_mega_mart_from_the_street", O_MART + Vector3(26, 1.7, 52), O_MART + Vector3(-4, 6.0, -10), 13.0],
		["02_mega_mart_door", O_MART + Vector3(6, 1.7, 14), O_MART + Vector3(0, 6.0, -6), 13.0],
		["03_mega_mart_shop_floor", O_MART + Vector3(2, 1.7, -6), O_MART + Vector3(-6, 1.5, -30), 13.0],
		["04_mega_mart_at_night", O_MART + Vector3(26, 1.7, 52), O_MART + Vector3(-4, 6.0, -10), 22.5],
		["05_pylon_and_vans", O_MART + Vector3(20, 1.7, 48), O_MART + Vector3(37, 6.0, 10), 13.0],
		["06_tower_from_the_street", O_TOWER + Vector3(-40, 1.7, 60), O_TOWER + Vector3(0, 50.0, -10), 13.0],
		["07_tower_at_night", O_TOWER + Vector3(-40, 1.7, 60), O_TOWER + Vector3(0, 50.0, -10), 22.5],
		["08_tower_lobby", O_TOWER + Vector3(6, 1.7, 2), O_TOWER + Vector3(0, 2.0, -8), 13.0],
		["09_tower_plaza_billboard", O_TOWER + Vector3(10, 1.7, 52), O_TOWER + Vector3(20, 5.0, 30), 13.0],
	]
	for v in views:
		Rules.set_value("base:time_of_day", float(v[3]))
		for l in lights:
			l.visible = float(v[3]) > 20.0
		cam.look_at_from_position(v[1], v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/megacorp/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("MEGACORP %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
