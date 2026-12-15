extends Node
## Development tool: water by place (item 354). A point is in water only inside a body of water, under
## its surface, and never inside a sealed volume (core/dry.gd; city.water_over()).
##     -- --host --dry --map=base:region --port=24651
##     -- --host --dry --map=base:region --dry-break   the old answer, one level everywhere (Dry.off):
##                                                     D1 and D3 must FAIL
## On the region map, host only:
##   D1 a station's box 25 m under a forecourt on dry land (a dry box of the map's kind, Dry.add_box, with
##      a floor in it): a person stood in it is dry: no water over their feet, not swimming, the camera
##      not under water, their steps not on water
##   D2 the river over a tunnel: a sealed bore under the Wend's bed; a person put in the river over it
##      swims at the swimmer's depth, and the river is water down to its bed and not below it in the bore
##   D3 a person in that bore (a floor in it, 12 m under the bed) is dry, not swimming
##   D5 a block scene's dry nodes (a Node3D whose "dry" is its size, a hidden mesh with "dry") are read
##      from its file as pieces and not as buildings, and stood under the river's bed are dry, the river
##      over them water; freed, they count no more
##   D4 a car let into the canal comes to rest in it, its water read as before item 354 (the map's level
##      less its height, to 1 cm, at every step of its fall, there being no sealed volume) and flooded as
##      its own reading says
## Ends with DRY: PASS or FAIL.

const Dry := preload("res://core/dry.gd")
const Movement := preload("res://core/movement.gd")
const Footsteps := preload("res://core/footsteps.gd")
const BlockScene := preload("res://core/block_scene.gd")
const CAR := "base:sedan"
const CANAL := Vector2(-850.0, -450.0)     # a place on the canal's run (mods/base/maps/region.json, "canals")

var main: Node
var me: Node3D
var city: Node
var failed := 0
var s: Dictionary = {}
var _floors: Array = []


func run(m: Node) -> void:
	main = m
	name = "DryTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	s = Movement.conf()["swim"]
	var args := OS.get_cmdline_user_args()
	if "--dry-break" in args:
		Dry.off = true
		print("DRY --dry-break: nothing is dry, the water one level everywhere (before item 354)")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var level := float(city.water_level)

	# D1: a station's box 25 m under a forecourt on dry land.
	# (Found round a low forecourt of the region map, not round wherever the start is: a start up on high ground, as
	# Damhead's, put the station's hall above the water, so the seal was never exercised. 3 to 22 m over the water.)
	var land := _find(Vector3(294, 0, -586), func(x, z): return city.height(x, z) - city.water_at(x, z) > 3.0 and city.height(x, z) - city.water_at(x, z) < 22.0 and _flat_ground(x, z))
	var fore: float = city.height(land.x, land.z)
	var hall := Vector3(land.x, fore - 25.0, land.z)
	Dry.add_box("tool_station", hall + Vector3(-15.0, -1.0, -15.0), hall + Vector3(15.0, 8.0, 15.0))
	_floor(hall, 30.0)
	await _put(hall + Vector3.UP * 0.1)
	if "--dry-trace" in args:
		var qs := PhysicsShapeQueryParameters3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.4
		cap.height = 1.8
		qs.shape = cap
		qs.transform = Transform3D(Basis(), hall + Vector3.UP * 1.0)
		qs.exclude = [me.get_rid()]
		for hit in me.get_world_3d().direct_space_state.intersect_shape(qs, 8):
			var c = hit["collider"]
			print("DRY trace D1 overlaps %s (%s)" % [str(c.get_path()) if c is Node else str(c), c.get_class() if c is Object else "?"])
	for i in 8:
		if "--dry-trace" in args:
			print("DRY trace D1 %.2f s: y %.2f, lifted %d, sealed %s, depth %s" % [i * 0.25, me.global_position.y, int(me.get("lifted")), city.sealed_at(me.global_position), _m(me.water_depth())])
		await _wait(0.25)
	var eye: Vector3 = me.global_position + Vector3.UP * 1.6
	var steps := Footsteps.surface_at(main, me.get_world_3d().direct_space_state, me.global_position, me)
	_say(me.water_depth() == -INF and me.stance == "" and me.is_on_floor() and float(city.water_over(eye)) == -INF and steps != "water",
		"D1 a station's box 25 m under the forecourt at (%.0f, %.0f) (the forecourt %.1f m, the sea %.1f): a person in it at %.1f m: water over the feet %s, stance '%s', on the floor %s, the camera's water %s, steps on '%s'" % [
			land.x, land.z, fore, level, me.global_position.y, _m(me.water_depth()), me.stance, me.is_on_floor(), _m(float(city.water_over(eye))), steps])

	# D2: the Wend over a sealed bore.
	var river := _find(Vector3(CANAL.x, 0.0, CANAL.y), func(x, z): return _deep(x, z) >= 3.0 and _deep(x + 6.0, z) >= 2.5 and _deep(x - 6.0, z) >= 2.5 and _deep(x, z + 6.0) >= 2.5 and _deep(x, z - 6.0) >= 2.5, 3000.0)
	var top: float = city.water_at(river.x, river.z)
	var bed: float = city.height(river.x, river.z)
	var bore := Vector3(river.x, bed - 12.0, river.z)
	Dry.add_box("tool_bore", bore + Vector3(-5.0, -1.0, -40.0), bore + Vector3(5.0, 6.0, 40.0))
	var over_bed := float(city.water_over(Vector3(river.x, bed + 0.3, river.z)))
	var in_bore := float(city.water_over(bore + Vector3.UP * 1.0))
	await _put(Vector3(river.x, top - 0.5, river.z))
	await _wait(2.5)
	var depth: float = me.water_depth()
	_say(me.stance == "swim" and absf(depth - float(s["float"])) < 0.2 and absf(over_bed - top) < 0.01 and (in_bore == -INF or Dry.off),
		"D2 the river at (%.0f, %.0f), its water %.2f, its bed %.2f, a bore under it 12 m below the bed: a person put in swims ('%s', feet %.2f m under, %.2f set); the water over the bed %.2f, in the bore %s" % [
			river.x, river.z, top, bed, me.stance, depth, s["float"], over_bed, _m(in_bore)])

	# D3: a person in the bore under the river.
	_floor(bore, 9.0)
	await _put(bore + Vector3.UP * 0.1)
	await _wait(2.0)
	_say(me.water_depth() == -INF and me.stance == "" and me.is_on_floor(),
		"D3 a person in the bore under the river at %.1f m (the river's water %.2f over them): water over the feet %s, stance '%s', on the floor %s" % [
			me.global_position.y, top, _m(me.water_depth()), me.stance, me.is_on_floor()])

	# D5: a block scene's dry nodes, read from a scene file and stood under the river.
	var scene_root := Node3D.new()
	scene_root.name = "tool_block"
	var basement := Node3D.new()
	basement.name = "Basement"
	basement.set_meta("dry", Vector3(10.0, 4.0, 10.0))
	basement.position = Vector3(0.0, -3.0, 0.0)
	var vault := MeshInstance3D.new()
	vault.name = "Vault"
	var vault_box := BoxMesh.new()
	vault_box.size = Vector3(8.0, 3.0, 8.0)
	vault.mesh = vault_box
	vault.visible = false
	vault.set_meta("dry", true)
	vault.position = Vector3(20.0, -3.0, 0.0)
	scene_root.add_child(basement)
	scene_root.add_child(vault)
	basement.owner = scene_root
	vault.owner = scene_root
	var packed := PackedScene.new()
	packed.pack(scene_root)
	scene_root.free()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/dry"))
	ResourceSaver.save(packed, "res://.test/dry/tool_block.tscn")
	var read: Dictionary = BlockScene.read("res://.test/dry/tool_block.tscn")
	var piece_ids: Array = (read.get("pieces", []) as Array).map(func(pc): return str(pc["id"]))
	var building_ids: Array = (read.get("buildings", []) as Array).map(func(b): return str(b["id"]))
	var was_basement := float(city.water_over(Vector3(river.x, bed - 3.0, river.z)))       # (water before the scene comes: under the river's column)
	var was_vault := float(city.water_over(Vector3(river.x + 20.0, bed - 3.0, river.z)))
	var placed: Node3D = packed.instantiate()
	main.add_child(placed)
	placed.global_position = Vector3(river.x, bed, river.z)
	BlockScene._mark_grinds(placed)
	var in_basement := float(city.water_over(Vector3(river.x, bed - 3.0, river.z)))
	var in_vault := float(city.water_over(Vector3(river.x + 20.0, bed - 3.0, river.z)))
	var over_it := float(city.water_over(Vector3(river.x, bed + 0.5, river.z)))
	var held := Dry.count()
	placed.free()
	var after := Dry.count()
	_say(piece_ids.has("Basement") and piece_ids.has("Vault") and not building_ids.has("Basement") and not building_ids.has("Vault")
		and (Dry.off or (in_basement == -INF and in_vault == -INF)) and was_basement > -INF and was_vault > -INF and absf(over_it - top) < 0.01 and held == after + 2,
		"D5 a block scene's dry nodes (a Node3D with \"dry\" = its size, a hidden mesh with \"dry\"), read from its file: pieces %s, buildings %s; stood under the river's bed: water in the one %s, in the other %s (%s and %s before), over the bed %.2f; dry volumes %d, %d once the scene is freed" % [
			piece_ids, building_ids, _m(in_basement), _m(in_vault), _m(was_basement), _m(was_vault), over_it, held, after])

	# D4: a car into the canal.
	await _put(Vector3(CANAL.x + 12.0, city.height(CANAL.x + 12.0, CANAL.y) + 1.0, CANAL.y))
	var cbed: float = city.height(CANAL.x, CANAL.y)
	var ctop: float = city.water_at(CANAL.x, CANAL.y)
	var car: Node3D = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis.IDENTITY, Vector3(CANAL.x, maxf(ctop, cbed) + 1.5, CANAL.y)), "transient": true})
	var t := 0.0
	var worst_diff := 0.0
	var rest := -1.0
	while t < 12.0 and (rest < 0.0 or t < rest + 2.0):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if rest < 0.0 and t > 1.0 and (car as RigidBody3D).linear_velocity.length() < 0.3:
			rest = t
		var p: Vector3 = car.global_position       # (the question the car's step asks, against the old one, where it is each step)
		var old := float(city.water_at(p.x, p.z)) - p.y
		var now := float(city.water_depth_at(p))
		if old > 0.0 or now > -INF:
			worst_diff = maxf(worst_diff, absf(now - old) if now > -INF else INF)
	var wet := float(car.get("_wet"))
	var cp: Vector3 = car.global_position
	var as_before := absf(wet - (float(city.water_at(cp.x, cp.z)) - cp.y)) < 0.01 and worst_diff < 0.02
	_say(ctop > cbed and as_before and rest > 0.0 and cp.y < ctop + 1.5 and car.flooded == (wet > float(car.wade)),
		"D4 a %s let into the canal at (%.0f, %.0f), %.2f m deep: at rest after %.1f s, its middle %.2f m over the bed; its water %.2f m over its middle as before item 354 (%s, the most apart %.3f), flooded %s (wade %.2f)" % [
			CAR, CANAL.x, CANAL.y, ctop - cbed, rest, cp.y - cbed, wet, as_before, worst_diff, car.flooded, car.wade])
	car.queue_free()
	Dry.remove_box("tool_station")
	Dry.remove_box("tool_bore")
	for f in _floors:
		f.queue_free()
	print("DRY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _deep(x: float, z: float) -> float:
	return float(city.water_at(x, z)) - float(city.height(x, z))


func _flat_ground(x: float, z: float) -> bool:
	var h: float = city.height(x, z)
	return absf(city.height(x + 15.0, z) - h) < 3.0 and absf(city.height(x, z + 15.0) - h) < 3.0


## The nearest point to `from` (rings of 10 m out to `reach`) where `ok(x, z)` holds.
func _find(from: Vector3, ok: Callable, reach: float = 800.0) -> Vector3:
	if ok.call(from.x, from.z):
		return from
	var ring := 10.0
	while ring <= reach:
		var n := maxi(8, int(ring * TAU / 10.0))
		for k in n:
			var a := k * TAU / n
			var x := from.x + sin(a) * ring
			var z := from.z + cos(a) * ring
			if ok.call(x, z):
				return Vector3(x, 0.0, z)
		ring += 10.0
	push_warning("DryTool: nothing found within %.0f m" % reach)
	return from


## A floor (a box 0.5 m thick, `size` across) whose top is at `at`.
func _floor(at: Vector3, size: float) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(size, 0.5, size)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at - Vector3.UP * 0.25
	_floors.append(body)


func _put(at: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	if me.get("vehicle") != null:
		me._use()
	city.extra_anchors = [at]
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 20.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _m(v: float) -> String:
	return "none" if v == -INF else "%.2f m" % v


func _say(ok: bool, what: String) -> void:
	print("DRY %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
