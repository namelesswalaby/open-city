extends Node
## Check: the first Omni Mart filling station (the PC's item 376), mods/base/blocks/omni_mart_quarry_road.tscn,
## written by tools/make_omni_mart.py from art/omni_mart.py's four models; the brand in
## mods/base/brands/omni_mart.json.
##     -- --host --omnimart --map=base:region --port=24601
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the city on
## a patch of ground of its own, and checks:
##   M1 the scene is read: its four pieces (forecourt, canopy, sign, shop) on one level ("pad" omni),
##      only the shop walked into; no pavement ring, no streets of its own; every thing installed;
##   M2 the map holds it on square [22, 16]; the Quarry Road (its exit off the ring, the way to
##      Stanehollow) runs past the square without crossing it, and the station faces it: its front
##      (+Z of the station) points at the road's nearest point within 12 degrees; nothing of it leaves
##      the square;
##   M3 solids: the shop's front either side of its door solid, the doorway open, a roof over the shop
##      floor; the canopy over the pumps at 5.2 m; the tall sign's board solid at 15 m;
##   M4 a person walks from the pumps across the forecourt, through the shop's door to the counter;
##   M5 the brand: a name, a mark, its colours, a founder and a year, a story; its company lists this
##      block; and it is not one of Megacorp's companies.
## Ends with OMNIMART: PASS or FAIL. To see it fail: --omni-shut sets a pane across the shop's doorway
## (M3, M4); --omni-turn reads the station as if it were turned round, its back to the road (M2).

const BlockScene := preload("res://core/block_scene.gd")
const MAP := "res://mods/base/maps/region.json"
const SCENE := "res://mods/base/blocks/omni_mart_quarry_road.tscn"
const BRAND := "res://mods/base/brands/omni_mart.json"
const MEGACORP := "res://mods/base/brands/megacorp.json"
const BLOCK_ID := "base:omni_mart_quarry_road"
const SQUARE := Vector2i(22, 16)
const ROAD := "quarry_road"
const O := Vector3(0, 600, 0)
# In the station's own metres (art/omni_mart.py): the shop's front wall at z -14, its door at x 0, the
# counter west of the door at (-4.6, -16.8), the canopy's underside at 5.2, the sign's board at (-12, 15.4, 5).
const SHOP_FRONT := -14.0
const COUNTER := Vector3(-3.0, 0, -18.0)
const CANOPY_Y := 5.2
const SIGN := Vector3(-12.0, 15.4, 5.0)

var main: Node
var failed := 0
var holder: Node3D
var space: PhysicsDirectSpaceState3D
var st := Transform3D()          # the station's frame in the block


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	var shut := "--omni-shut" in args
	var turned := "--omni-turn" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "OmniMartTest"
	main.add_child(holder)
	holder.global_position = O

	# --- M1: the scene.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty(), "M1 the block scene is read: %s" % block.get("name", "?"))
	var builds: Array = block.get("buildings", [])
	var ids: Array = builds.map(func(b): return str(b.get("id", "")))
	ids.sort()
	_say(ids == ["Canopy", "Forecourt", "Shop", "Sign"], "M1 its pieces are the forecourt, the canopy, the sign and the shop: %s" % str(ids))
	var walked: Array = builds.filter(func(b): return bool(b.get("walk_in", false))).map(func(b): return str(b["id"]))
	var pads: Array = builds.filter(func(b): return str(b.get("pad", "")) == "omni")
	_say(walked == ["Shop"] and pads.size() == builds.size(), "M1 only the shop is walked into (%s), all on one level (%d of %d on 'omni')" % [str(walked), pads.size(), builds.size()])
	_say(block.get("pavement_ring", true) == false and block.get("roads", true) == false, "M1 no pavement ring, no streets of its own")
	var missing: Array = []
	for e in block.get("entities", []):
		var file := str(e["id"]).get_slice(":", 1)
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % file) and not ResourceLoader.exists("res://mods/base/vehicles/%s.json" % file):
			missing.append(e["id"])
	_say(missing.is_empty() and block.get("entities", []).size() > 0, "M1 every thing installed (%d things)%s" % [block.get("entities", []).size(), (", missing " + str(missing)) if not missing.is_empty() else ""])

	var pieces: Array = BlockScene.pieces(block)
	var nodes: Array = []
	for pair in pieces:
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		var tf := Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if str(entry.get("id", "")) == "Shop":
			st = tf
			if shut:
				var lid := StaticBody3D.new()                     # the made fault: a pane across the doorway
				var cs := CollisionShape3D.new()
				var bx := BoxShape3D.new()
				bx.size = Vector3(3.0, 3.0, 0.3)
				cs.shape = bx
				lid.add_child(cs)
				lid.position = Vector3(0.0, 1.5, SHOP_FRONT - 0.15)
				node.add_child(lid)
		holder.add_child(node)
		node.transform = tf
		nodes.append(node)

	# --- M2: the map and the road.
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var on_map := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and Vector2i(int(sq[0]), int(sq[1])) == SQUARE and str(c.get("block", "")) == BLOCK_ID:
			on_map = int(c.get("turn", 0)) == 0
	_say(on_map, "M2 the map holds %s on square %s, unturned" % [BLOCK_ID, str(SQUARE)])
	var run: Array = []
	var access: Array = []
	for way in map.get("ways", []):
		if str(way.get("name", "")) == ROAD:
			run = way["run"]
		if way.get("name") == "omni_mart_access" and way.get("lanes") == 2:
			access = way["run"]
	var middle := Vector2(SQUARE.x * 100.0, SQUARE.y * 100.0)
	var connected := access.size() == 2 and run.has(access[0])
	if connected:
		var start := Vector2(access[0][0], access[0][1])
		var end := Vector2(access[1][0], access[1][1])
		var local_end := st.affine_inverse() * Vector3(end.x - middle.x, 0, end.y - middle.y)
		connected = local_end.x > 10 and local_end.x < 15 and local_end.z > 1 and local_end.z < 6
		var previous: float = main.city.height(start.x, start.y)
		var steps := ceili(start.distance_to(end))
		for n in range(1, steps + 1):
			var point := start.lerp(end, float(n) / steps)
			var h: float = main.city.height(point.x, point.y)
			connected = connected and absf(h - previous) < 0.15
			previous = h
	_say(connected, "M2 a two-lane drive joins Quarry Road to the clear side of the forecourt without a step")
	var near := Vector2.INF
	var crosses := false
	for i in run.size() - 1:
		var a := Vector2(float(run[i][0]), float(run[i][1]))
		var b := Vector2(float(run[i + 1][0]), float(run[i + 1][1]))
		for s in 41:
			var p := a.lerp(b, s / 40.0)
			if absf(p.x - middle.x) < 50.0 and absf(p.y - middle.y) < 50.0:
				crosses = true
		var t := clampf((middle - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
		var q := a + (b - a) * t
		if q.distance_to(middle) < near.distance_to(middle):
			near = q
	var dist := near.distance_to(middle)
	_say(run.size() > 1 and not crosses and dist < 110.0, "M2 the Quarry Road runs past the square without crossing it, %.1f m from its middle" % dist)
	var front := st.basis.z
	if turned:
		front = -front
	var want := (near - middle).normalized()
	var angle := rad_to_deg(Vector2(front.x, front.z).normalized().angle_to(want))
	_say(absf(angle) < 12.0, "M2 the station faces the road: its front %.1f degrees off the way to the road's nearest point" % angle)
	var outside := 0
	for pair in pieces:
		var node: Node3D = pair[1]
		for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			var box: AABB = mi.get_aabb()          # the mesh's own box, each corner carried into the block
			for k in 8:
				var c: Vector3 = mi.global_transform * box.get_endpoint(k) - O
				if absf(c.x) > 50.0 or absf(c.z) > 50.0:
					outside += 1
	_say(outside == 0, "M2 nothing of the station leaves its square (%d corners outside)" % outside)

	# --- M3: solids.
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state
	var hits := 0
	var looked := 0
	for x in [-7.0, -4.3, -2.0, 2.0, 4.3, 7.0]:
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.8, SHOP_FRONT + 2.0), Vector3(x, 1.8, SHOP_FRONT - 1.0)) else 0
	_say(hits == looked, "M3 the shop's front either side of the door is solid (wall and glass): %d of %d places" % [hits, looked])
	_say(not _hit(Vector3(0.0, 1.2, SHOP_FRONT + 2.0), Vector3(0.0, 1.2, SHOP_FRONT - 2.0)), "M3 the shop's doorway is open")
	var roof := _up(Vector3(2.5, 1.0, -21.0), 20.0)
	_say(roof > 3.8 and roof < 5.0, "M3 a roof over the shop floor at %.2f m" % roof)
	var canopy := _up(Vector3(0.0, 1.0, 0.0), 20.0)
	_say(absf(canopy - CANOPY_Y) < 0.2, "M3 the canopy over the pumps at %.2f m (%.1f wanted)" % [canopy, CANOPY_Y])
	_say(_hit(SIGN + Vector3(3.0, 0, 0), SIGN - Vector3(3.0, 0, 0)), "M3 the tall sign's board is solid at %.1f m" % SIGN.y)

	# --- M4: a person walks from the pumps to the counter.
	var person := _person(Vector3(0.0, 0, 2.5))
	var reached := true
	for p in [Vector3(0.0, 0, -8.0), Vector3(0.0, 0, SHOP_FRONT + 1.5), Vector3(0.0, 0, SHOP_FRONT - 1.5), COUNTER]:
		reached = (await _walk(person, p, 8.0)) and reached
	var at := st.affine_inverse() * (person.global_position - O)
	_say(reached and at.z < SHOP_FRONT - 1.0 and at.z > -23.7 and absf(at.x) < 7.7,
		"M4 a person walks from the pumps through the shop's door to the counter: at (%.2f, %.2f) in the station%s" % [at.x, at.z, "" if reached else " (blocked)"])
	person.queue_free()

	# --- M5: the brand.
	var brand: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BRAND))
	var colors: Dictionary = brand.get("colors", {})
	var shaped: bool = str(brand.get("name", "")) == "Omni Mart" and str(brand.get("mark", "")) != "" and colors.size() >= 3 \
		and str(brand.get("founder", "")) != "" and brand.get("founded", 0) is float and str(brand.get("story", "")).length() > 200
	_say(shaped, "M5 the brand %s: a mark, %d colours, founded %s by %s, a story" % [brand.get("name", "?"), colors.size(), str(brand.get("founded", "?")), brand.get("founder", "?")])
	var listed := false
	for co in brand.get("companies", []):
		listed = listed or BLOCK_ID in co.get("blocks", [])
	var mega: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MEGACORP))
	var mega_has := false
	for co in mega.get("companies", []):
		mega_has = mega_has or str(co.get("id", "")) == "omni_mart" or BLOCK_ID in co.get("blocks", [])
	_say(listed and not mega_has, "M5 Omni Mart's company lists the station, and it is not one of Megacorp's")
	print("OMNIMART: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A point in the station's own metres, in the holder's.
func _s(p: Vector3) -> Vector3:
	return st * p


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(O + _s(a), O + _s(b))).is_empty()


func _up(at: Vector3, top: float) -> float:
	var p := _s(at)
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + p, O + Vector3(p.x, top, p.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + _s(at) + Vector3(0, 0.95, 0)
	return body


func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := O + _s(to)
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
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	body.add_child(cs)
	holder.add_child(body)
	body.position = centre


func _say(ok: bool, what: String) -> void:
	print("OMNIMART %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
