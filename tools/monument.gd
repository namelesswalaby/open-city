extends Node
## Development tool: the circle's monument is solid (item 71; walaby, 2026-12-06, playing
## multiplayer: "the monument in the center has no collision").
##     -- --host --monument --map=base:region --port=24611
##     -- --host --monument --monument-bare ...   (takes the monument's solids away: must FAIL)
## 1. Every block scene in mods/base/blocks/: its pieces that have meshes and no solid, listed
##    (the monument's must be none; the others are told, not judged).
## 2. The monument's scene: each part (plinth, step, column, top) has a solid of its own, of
##    its mesh's kind and size, and they all stand inside the island (its inner ring of trees,
##    read from the scene's own scatter).
## 3. In the game, on the region map: a person walking at the plinth stops at its face; a car
##    driven at it at 10 m/s stops short of it; a person can climb onto the plinth, then onto
##    the step (both are within the climb's reach, mods/base/movement/on_foot.json), and
##    walking at the column on the step stops at the column.
## Prints one MONUMENT line per check and ends with MONUMENT: PASS or FAIL.

const BlockScene := preload("res://core/block_scene.gd")
const ID := "base:circle_monument"
const SCENE := "res://mods/base/blocks/circle_monument.tscn"
const BLOCKS := "res://mods/base/blocks"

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
	_say(found, "the map has the monument's block (%s)%s" % [ID, " at %s" % k if found else "; run with --map=base:region"])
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
	var parts := {}
	for n in get_tree().get_nodes_in_group("scene_pieces"):
		if root != null and root.is_ancestor_of(n):
			for part in ["Plinth", "Step", "Column", "Top"]:
				if str(n.name).begins_with(part):
					parts[part] = n
	_say(parts.size() == 4, "the monument's four parts stand in the game: %s" % [parts.keys()])
	if parts.size() < 4:
		_end()
		return
	if OS.get_cmdline_user_args().has("--monument-bare"):
		for p: Node in parts.values():
			for s in p.find_children("*", "CollisionObject3D", true, false):
				s.get_parent().remove_child(s)
				s.free()
		print("MONUMENT: --monument-bare: the monument's solids taken away; the checks below must FAIL")
		await _wait(0.3)
	var solids := 0
	for p: Node in parts.values():
		solids += p.find_children("*", "CollisionShape3D", true, false).size()
	_say(solids == 4, "in the game, the monument's parts carry %d solids (4 wanted)" % solids)
	var plinth: Node3D = parts["Plinth"]
	var mid := plinth.global_position
	var floor_y := mid.y - 0.4                  # the plinth is 0.8 m high, stood on its ground
	var r: float = (me.col.shape as CapsuleShape3D).radius
	var d := Vector3(1, 0, 0)                   # from the east, across the island's lawn
	if TRACE:
		var space := (me as Node3D).get_world_3d().direct_space_state
		for a in 8:
			var w := Vector3(cos(a * PI / 4.0), 0, sin(a * PI / 4.0))
			var row: Array = []
			for dist in [3.5, 5.0, 6.0, 8.0, 12.0, 20.0, 40.0]:
				var p: Vector3 = mid + w * dist
				var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, mid.y + 60.0, p.z), Vector3(p.x, mid.y - 60.0, p.z))
				q.exclude = [me.get_rid()]
				var hit := space.intersect_ray(q)
				row.append("%.1f m: land %.2f, solid %s" % [dist, city.height(p.x, p.z) - floor_y, ("%.2f" % (float(hit["position"].y) - floor_y)) if hit else "-"])
			print("MONUMENT trace ground, %d deg: %s" % [a * 45, "; ".join(row)])
	print("MONUMENT: the monument's middle (%.1f, %.1f, %.1f), the island's inner trees %.1f m out, the player's radius %.2f m" % [mid.x, mid.y, mid.z, island, r])

	# A person walking at the plinth stops at its face (4.5 m from the middle).
	await _stand(mid + d * 11.0, -d)
	Input.action_press("move_fwd")
	var nearest := INF
	for i in 180:
		await get_tree().physics_frame
		nearest = minf(nearest, _flat(me.global_position - mid))
	Input.action_release("move_fwd")
	_say(nearest >= 4.5 + r - 0.15, "a person walking at the plinth stops at its face: nearest %.2f m from the middle (the face 4.5, plus the body %.2f)" % [nearest, r])

	# A car driven at it at 10 m/s stops short of it.
	me.global_position = mid + d * 30.0 + Vector3(0, 0, 12)
	await _wait(0.2)
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), _on_ground(mid + d * 14.0)), "transient": true})
	var half: float = car.body_size.z * 0.5
	car.global_transform = Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), _on_ground(mid + d * (4.5 + 6.0 + half)) + Vector3(0, 0.6, 0))
	await _wait(0.8)
	car.linear_velocity = -d * 10.0
	car.set("_last_vel", -d * 10.0)
	var nose := INF
	var top_y := -INF
	for i in 150:
		await get_tree().physics_frame
		nose = minf(nose, _flat(car.global_position - mid) - half)
		if TRACE and i % 6 == 0:
			print("MONUMENT trace car %d: nose %.2f m from the middle, %.2f m up, speed %.2f" % [i, _flat(car.global_position - mid) - half, car.global_position.y - floor_y, car.linear_velocity.length()])
		top_y = maxf(top_y, car.global_position.y - floor_y)
	_say(nose >= 4.5 - 0.3 and top_y < 1.6, "a car driven at the plinth at 10 m/s stops short of it: its nose came to %.2f m from the middle (the face 4.5), its middle at most %.2f m above the ground" % [nose, top_y])
	car.queue_free()
	await _wait(0.3)

	# Climb onto the plinth, then onto the step, then walk at the column.
	await _stand(mid + d * (4.5 + r + 0.25), -d)
	var on_plinth := await _climb()
	var y1: float = me.global_position.y - floor_y
	_say(on_plinth and absf(y1 - 0.8) < 0.2 and _flat(me.global_position - mid) < 4.5, "a person climbs onto the plinth: feet %.2f m up (its top 0.8), %.2f m from the middle" % [y1, _flat(me.global_position - mid)])
	# Walk up to the step's face, then climb.
	await _walk_to(mid + d * (3.0 + r + 0.2), -d)
	var on_step := await _climb()
	var y2: float = me.global_position.y - floor_y
	_say(on_step and absf(y2 - 2.0) < 0.2 and _flat(me.global_position - mid) < 3.0, "a person climbs from the plinth onto the step: feet %.2f m up (its top 2.0), %.2f m from the middle" % [y2, _flat(me.global_position - mid)])
	me.rotation.y = atan2(d.x, d.z)
	Input.action_press("move_fwd")
	nearest = INF
	for i in 120:
		await get_tree().physics_frame
		nearest = minf(nearest, _flat(me.global_position - mid))
	Input.action_release("move_fwd")
	var y3: float = me.global_position.y - floor_y
	_say(nearest >= 1.1 + r - 0.15 and absf(y3 - 2.0) < 0.3, "walking at the column on the step stops at it: nearest %.2f m from the middle (its radius 1.1, plus the body), feet %.2f m up" % [nearest, y3])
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
			if node == null or node is Light3D:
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
			_say(bare.is_empty() and with_mesh == 4, "the monument's scene has no piece with meshes and no solid (%d of %d bare)" % [bare.size(), with_mesh])
	print("MONUMENT scenes: %d block scenes, %d pieces with meshes and no solid in all" % [files.size(), bare_total])


## The monument's parts in its scene: a solid each, of its mesh's kind and size. The island's
## inner ring of trees (from the scene's scatter), in metres from the monument's middle.
func _scene_parts() -> float:
	var top: Node = (load(SCENE) as PackedScene).instantiate()
	var mid := Vector3(50, 0, 50)
	var reach := 0.0
	for part in ["Plinth", "Step", "Column", "Top"]:
		var m := top.get_node_or_null("Monument/" + part) as MeshInstance3D
		if m == null:
			_say(false, "the scene has the monument's %s" % part)
			continue
		var shapes: Array = m.find_children("*", "CollisionShape3D", true, false)
		var ok := shapes.size() == 1
		var told := "%d solids" % shapes.size()
		if ok:
			var cs: CollisionShape3D = shapes[0]
			var sh: Shape3D = cs.shape
			var at: Transform3D = BlockScene._within(cs, m)
			var mesh := m.mesh
			if mesh is BoxMesh:
				var size: Vector3 = (mesh as BoxMesh).size
				var s: Vector3 = (sh as BoxShape3D).size if sh is BoxShape3D else Vector3.ZERO
				var top_y: float = at.origin.y + s.y * 0.5
				ok = sh is BoxShape3D and absf(s.x - size.x) < 0.05 and absf(s.z - size.z) < 0.05 and absf(top_y - size.y * 0.5) < 0.05 and at.origin.y - s.y * 0.5 <= -size.y * 0.5 + 0.01
				told = "a box %s, its top %.2f (the mesh's %.2f)" % [s, top_y, size.y * 0.5]
				reach = maxf(reach, Vector2(s.x, s.z).length() * 0.5)
			elif mesh is CylinderMesh:
				var c := mesh as CylinderMesh
				ok = sh is CylinderShape3D and absf((sh as CylinderShape3D).radius - c.bottom_radius) < 0.05 and absf((sh as CylinderShape3D).height - c.height) < 0.05
				told = "a cylinder r %.2f h %.2f (the mesh's r %.2f to %.2f, h %.2f)" % [sh.radius if sh is CylinderShape3D else 0.0, sh.height if sh is CylinderShape3D else 0.0, c.top_radius, c.bottom_radius, c.height]
			elif mesh is SphereMesh:
				ok = sh is SphereShape3D and absf((sh as SphereShape3D).radius - (mesh as SphereMesh).radius) < 0.05
				told = "a sphere r %.2f" % (sh.radius if sh is SphereShape3D else 0.0)
		_say(ok, "the scene's %s has a solid of its own, shaped to it: %s" % [part, told])
	var inner := INF
	for e: Dictionary in top.more.get("scatter", []):
		var a: Array = e["area"]
		inner = minf(inner, Vector2((a[0] + a[2]) * 0.5 - mid.x, (a[1] + a[3]) * 0.5 - mid.z).length())
	top.free()
	_say(reach > 0.0 and reach < inner - 2.0, "the solids reach %.2f m from the monument's middle, inside the island's inner trees at %.1f m" % [reach, inner])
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
