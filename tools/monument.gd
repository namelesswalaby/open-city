extends Node
## Development tool: the Circle's fountain is solid (item 71, for the monument it replaced; walaby,
## 2026-12-06, playing multiplayer: "the monument in the center has no collision"; the fountain is
## the PC's item 285).
##     -- --host --monument --map=base:region --port=24611
##     -- --host --monument --monument-bare ...   (takes the fountain's solids away: must FAIL)
## 1. Every block scene in mods/base/blocks/: its pieces that have meshes and no solid, listed
##    (the fountain's scene must have none but its water; the others are told, not judged).
## 2. The fountain's scene: its stone (art/fountain.py) carries the rim's solids and the
##    pedestal's, all inside the island's trees (read from the scene's own scatter); the water
##    has none (a person wades in the basin).
## 3. In the game, on the region map: a person walking at the fountain never passes through its
##    rim at ground level and stops at the pedestal; a car driven at it at 10 m/s stops at the rim;
##    a person can climb onto the rim (0.48 m, a seat: within the climb's reach,
##    mods/base/movement/on_foot.json).
## Prints one MONUMENT line per check and ends with MONUMENT: PASS or FAIL.

const BlockScene := preload("res://core/block_scene.gd")
const ID := "base:circle_monument"
const SCENE := "res://mods/base/blocks/circle_monument.tscn"
const BLOCKS := "res://mods/base/blocks"
const RIM := 7.0            # the rim's outer edge from the middle (art/fountain.py BASIN_R)
const RIM_IN := 6.4         # its inner edge
const RIM_H := 0.48         # its top
const PEDESTAL := 0.8       # the pedestal's solid, half its side
const SOLIDS := 1           # the rim's 16 boxes and the pedestal's, imported as one shape (the model's "-colonly" part)

var main: Node
var city: Node
var me: Node3D
var failed := 0
var TRACE := OS.get_cmdline_user_args().has("--monument-trace")


func run(m: Node) -> void:
	main = m
	city = m.city
	_scenes()
	var island := _scene_parts()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var k := Vector2i.ZERO
	var found := false
	for c: Vector2i in city.cells:
		if str(city.cells[c].get("block_id", "")) == ID:
			k = c
			found = true
			break
	_say(found, "the map has the fountain's block (%s)%s" % [ID, " at %s" % k if found else "; run with --map=base:region"])
	if not found:
		_end()
		return
	me.global_position = main.ground(city.origin(k) + Vector3(30, 1.5, 30))
	city.refresh(true)
	var waited := 0.0
	while not city.is_loaded(k) and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.0)
	var root: Node = city.cells[k]["root"]
	var stone: Node3D = null
	for n in get_tree().get_nodes_in_group("scene_pieces"):
		if root != null and root.is_ancestor_of(n) and str(n.name).begins_with("Stone"):
			stone = n
	_say(stone != null, "the fountain's stone stands in the game")
	if stone == null:
		_end()
		return
	if OS.get_cmdline_user_args().has("--monument-bare"):
		for s in stone.find_children("*", "CollisionObject3D", true, false):
			s.get_parent().remove_child(s)
			s.free()
		print("MONUMENT: --monument-bare: the fountain's solids taken away; the checks below must FAIL")
		await _wait(0.3)
	var solids: int = stone.find_children("*", "CollisionShape3D", true, false).size()
	_say(solids >= SOLIDS, "in the game, the fountain carries %d solids (%d wanted)" % [solids, SOLIDS])
	var mid := stone.global_position
	var floor_y := mid.y                        # the model's zero is on its ground
	var waters := 0
	for n in get_tree().get_nodes_in_group("scene_pieces"):
		if root.is_ancestor_of(n) and str(n.name).begins_with("Water") and n is MeshInstance3D:
			waters += 1
			var mesh: Mesh = (n as MeshInstance3D).mesh
			var mat = mesh.surface_get_material(0) if mesh != null and mesh.get_surface_count() > 0 else null
			print("MONUMENT water %s: %.2f m over the fountain's ground, %.2f m from its middle, visible %s, material %s" % [n.name, (n as Node3D).global_position.y - floor_y, _flat((n as Node3D).global_position - mid), (n as Node3D).is_visible_in_tree(), mat.get_class() if mat else "none"])
	_say(waters == 3, "the fountain's three waters stand in the game (%d)" % waters)
	var r: float = (me.col.shape as CapsuleShape3D).radius
	var d := Vector3(1, 0, 0)                   # from the east, across the island's lawn
	print("MONUMENT: the fountain's middle (%.1f, %.1f, %.1f), the island's inner trees %.1f m out, the player's radius %.2f m" % [mid.x, mid.y, mid.z, island, r])

	# A person walking at the fountain: through the rim only over its top, and stopped by the pedestal.
	await _stand(mid + d * 12.0, -d)
	Input.action_press("move_fwd")
	var nearest := INF
	var through := 0
	for i in 300:
		await get_tree().physics_frame
		var at := _flat(me.global_position - mid)
		nearest = minf(nearest, at)
		if at > RIM_IN + 0.1 and at < RIM - 0.1 and me.global_position.y - floor_y < RIM_H - 0.2:
			through += 1
		if TRACE and i % 10 == 0:
			print("MONUMENT trace walk %d: %.2f m from the middle, feet %.2f up" % [i, at, me.global_position.y - floor_y])
	Input.action_release("move_fwd")
	_say(through == 0, "a person walking at the fountain never stands inside its rim at ground level (%d frames did)" % through)
	_say(nearest >= PEDESTAL + r - 0.15, "and is stopped by the pedestal: nearest %.2f m from the middle (its face %.2f, plus the body %.2f)" % [nearest, PEDESTAL, r])

	# A car driven at it at 10 m/s stops at the rim.
	me.global_position = mid + d * 30.0 + Vector3(0, 0, 14)
	await _wait(0.2)
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), _on_ground(mid + d * 18.0)), "transient": true})
	var half: float = car.body_size.z * 0.5
	car.global_transform = Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), _on_ground(mid + d * (RIM + 6.0 + half)) + Vector3(0, 0.6, 0))
	await _wait(0.8)
	car.linear_velocity = -d * 10.0
	car.set("_last_vel", -d * 10.0)
	var nose := INF
	var top_y := -INF
	for i in 150:
		await get_tree().physics_frame
		nose = minf(nose, _flat(car.global_position - mid) - half)
		top_y = maxf(top_y, car.global_position.y - floor_y)
	_say(nose >= RIM_IN - 0.3 and top_y < 1.8, "a car driven at the fountain at 10 m/s stops at the rim: its nose came to %.2f m from the middle (the rim %.1f to %.1f), its middle at most %.2f m above the ground" % [nose, RIM_IN, RIM, top_y])
	car.queue_free()
	await _wait(0.3)

	# Climb onto the rim: a seat all round.
	await _stand(mid + d * (RIM + r + 0.3), -d)
	Input.action_press("move_fwd")
	await get_tree().physics_frame
	Input.action_press("jump")
	for i in 4:
		await get_tree().physics_frame
	Input.action_release("jump")
	for i in 60:                                # stop walking once over the rim's middle: a seat, not a step over it
		await get_tree().physics_frame
		if _flat(me.global_position - mid) < (RIM + RIM_IN) * 0.5:
			break
	Input.action_release("move_fwd")
	for i in 90:
		await get_tree().physics_frame
		if TRACE and i % 10 == 0:
			print("MONUMENT trace rim %d: feet %.2f up, %.2f m out, floor %s, velocity %s" % [i, me.global_position.y - floor_y, _flat(me.global_position - mid), me.is_on_floor(), me.velocity])
	var on_rim: bool = me.is_on_floor()
	var y1: float = me.global_position.y - floor_y
	var ground: float = _on_ground(me.global_position).y - floor_y     # the land under the person (the pad's)
	_say(on_rim and absf(y1 - ground - RIM_H) < 0.2, "a person climbs onto the rim: feet %.2f m up, the land under them %.2f (the rim's top %.2f over it), %.2f m from the middle, on the floor %s" % [y1, ground, RIM_H, _flat(me.global_position - mid), on_rim])
	_end()


## Every block scene's pieces that have meshes and no solid.
func _scenes() -> void:
	var bare_total := 0
	var dir := DirAccess.open(BLOCKS)
	var files: Array = []
	for f in dir.get_files():
		if f.ends_with(".tscn"):
			files.append(f)
	files.sort()
	for f in files:
		var path: String = BLOCKS.path_join(f)
		var block := BlockScene.read(path)
		var packed := load(path) as PackedScene
		var top: Node = packed.instantiate()
		var bare: Array = []
		var with_mesh := 0
		for piece: Dictionary in block.get("pieces", []):
			var node := top.get_node_or_null(piece["path"])
			if node == null or node is Light3D or node is GPUParticles3D or node is CPUParticles3D:
				continue
			var meshes: Array = node.find_children("*", "MeshInstance3D", true, false)
			if node is MeshInstance3D:
				meshes.append(node)
			if meshes.is_empty():
				continue
			with_mesh += 1
			if node.find_children("*", "CollisionShape3D", true, false).is_empty() and not node is CollisionObject3D:
				bare.append(str(piece["id"]))
		top.free()
		bare_total += bare.size()
		print("MONUMENT scenes: %s: %d pieces with meshes, %d with no solid%s" % [f, with_mesh, bare.size(), (": " + ", ".join(bare)) if not bare.is_empty() else ""])
		if f == SCENE.get_file():
			var dry := bare.filter(func(n: String) -> bool: return not n.begins_with("Water"))
			_say(dry.is_empty() and with_mesh >= 1, "the fountain's scene has no piece with meshes and no solid but its water (%d of %d bare: %s)" % [bare.size(), with_mesh, bare])
	print("MONUMENT scenes: %d block scenes, %d pieces with meshes and no solid in all" % [files.size(), bare_total])


## The fountain's stone in its scene: the rim's and the pedestal's solids. The island's trees
## (from the scene's scatter), the nearest in metres from the fountain's middle.
func _scene_parts() -> float:
	var top: Node = (load(SCENE) as PackedScene).instantiate()
	var mid := Vector3(50, 0, 50)
	var reach := 0.0
	var stone := top.get_node_or_null("Fountain/Stone") as Node3D
	_say(stone != null, "the scene has the fountain's stone")
	if stone != null:
		var shapes: Array = stone.find_children("*", "CollisionShape3D", true, false)
		for cs: CollisionShape3D in shapes:
			var at: Transform3D = BlockScene._within(cs, stone)
			var pts: Array = []
			if cs.shape is ConvexPolygonShape3D:
				pts = Array((cs.shape as ConvexPolygonShape3D).points)
			elif cs.shape is ConcavePolygonShape3D:
				pts = Array((cs.shape as ConcavePolygonShape3D).get_faces())
			for p: Vector3 in pts:
				reach = maxf(reach, _flat(at * p))
		_say(shapes.size() >= SOLIDS or (shapes.size() >= 1 and reach >= RIM - 0.2), "the fountain's stone carries its solids: %d shapes, reaching %.2f m out (the rim %.1f)" % [shapes.size(), reach, RIM])
	for w in ["Water0", "Water1", "Water2"]:
		var n := top.get_node_or_null("Fountain/" + w)
		_say(n != null and n.find_children("*", "CollisionShape3D", true, false).is_empty(), "the fountain's %s is in the scene, with no solid (it is waded)" % w)
	var inner := INF
	for e: Dictionary in top.more.get("scatter", []):
		var a: Array = e["area"]
		inner = minf(inner, Vector2((a[0] + a[2]) * 0.5 - mid.x, (a[1] + a[3]) * 0.5 - mid.z).length())
	top.free()
	_say(reach > 0.0 and reach < inner - 2.0, "the solids reach %.2f m from the fountain's middle, inside the island's inner trees at %.1f m" % [reach, inner])
	return inner

## Put the player at a spot on the ground, facing `way`, standing, and let them settle.
func _stand(spot: Vector3, way: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.velocity = Vector3.ZERO
	me.rotation.y = atan2(-way.x, -way.z)
	me.global_position = _on_ground(spot) + Vector3(0, 0.05, 0)
	for i in 20:
		await get_tree().physics_frame


## Walk until close to a spot (on whatever is underfoot), facing `way`.
func _walk_to(spot: Vector3, way: Vector3) -> void:
	me.rotation.y = atan2(-way.x, -way.z)
	Input.action_press("move_fwd")
	for i in 120:
		await get_tree().physics_frame
		if (me.global_position - spot).dot(way) >= -0.05:
			break
	Input.action_release("move_fwd")
	for i in 15:
		await get_tree().physics_frame


## Jump at what is ahead while walking at it; true once standing again higher up.
func _climb() -> bool:
	var y0: float = me.global_position.y
	Input.action_press("move_fwd")
	await get_tree().physics_frame
	Input.action_press("jump")
	for i in 4:
		await get_tree().physics_frame
	Input.action_release("jump")
	for i in 60:
		await get_tree().physics_frame
		if TRACE and i % 5 == 0:
			print("MONUMENT trace climb %d: %.2f m up, %s, floor %s" % [i, me.global_position.y - y0, me.global_position, me.is_on_floor()])
	Input.action_release("move_fwd")
	for i in 30:
		await get_tree().physics_frame
	return me.is_on_floor() and me.global_position.y > y0 + 0.4


## A spot (its height ignored) on the land there.
func _on_ground(p: Vector3) -> Vector3:
	return main.ground(Vector3(p.x, 0.0, p.z))


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _end() -> void:
	print("MONUMENT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("MONUMENT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
