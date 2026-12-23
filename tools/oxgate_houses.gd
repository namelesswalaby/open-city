extends Node
## Check: Oxgate's painted houses off Main Street, in the real game on the squares the city builds.
## Every painted house and diner you can walk into (metadata walk_in) is walked into from its front path: a person's
## own capsule goes from 1.2 m before its porch or steps through the door and into the room with nothing in the way,
## and under it, every 5 cm, there is a floor and no step up or down over STEP.
##     godot --headless --path . tools/oxgate_houses.tscn -- --solo --map=base:region
## --part=1/3 looks at every third square, from the first; --only=oxgate_flats_lime_1 at one. Main's own houses are tools/oxgate_main.gd's.
## Ends with OXGATE_HOUSES: PASS or FAIL. To see it fail (the first house only): --break=shut (a wall across its door),
## --break=hole and --break=drop (its floor read as gone, or as 0.5 m lower, behind the door).

const STEP := 0.3
const FIXED := 1            # walls and ground
const KINDS := {"kit_shotgun_house": 5.0, "kit_gable_cottage": 5.0, "kit_bungalow": 6.0, "kit_cape_cod": 4.5, "kit_foursquare": 6.0, "kit_mobile_home": 4.0,
	"kit_roadside_diner": 4.0, "oxgate_diner": 4.0, "kit_strip_mall_unit": 4.0, "kit_strip_mall_unit_b": 4.0, "kit_strip_mall_unit_c": 4.0, "kit_strip_mall_unit_d": 4.0,
	"kit_branch_bank": 3.5, "kit_drive_in_cafe": 3.5, "kit_drugstore": 3.5, "kit_family_restaurant": 3.5, "kit_farmhouse": 3.5, "kit_florist_uniforms": 3.5, "kit_furniture_store": 3.5, "kit_grocery": 3.5, "kit_laundromat_front": 3.5, "kit_medical_offices": 3.5, "kit_medical_supply": 3.5, "kit_motor_court": 3.5, "kit_muffler_shop": 3.5, "kit_ranch_house": 3.5, "kit_road_hotel": 3.5, "kit_roadside_pharmacy": 3.5, "kit_school_small": 3.5, "kit_shoe_outlet": 3.5, "kit_tire_centre": 3.5, "kit_tire_shop": 3.5, "kit_country_church": 3.5}      # how far in from the front of all of it (its porch, its steps) a person has to get, metres

## Kinds with metadata walk_in that this walk does not go into, and why. A painted kind that is in neither list fails the check.
const NOT_WALKED := {"kit_shed": "its door is lower than a standing person's line", "kit_corner_tavern": "its door is across the corner", "kit_used_car_office": "a car for sale can stand before it",
	"kit_gas_station": "its front is the canopy", "oxgate_house_derelict": "boarded up at the front", "kit_house_frame": "a frame, open all round", "kit_water_tower": "legs and a tank",
	"oxgate_clinic": "its doors are to one side", "oxgate_hospital": "a wide open front", "oxgate_hospital_wing": "joined to the hospital", "oxgate_nursing_home": "a wide open front", "oxgate_self_storage": "rows of units"}
const ROUND := {"kit_mobile_home": [Vector3(1.6, 0, 2.85), Vector3(-1.6, 0, 2.85), Vector3(-1.6, 0, 0.6)]}

var main: Node
var strange: Array = []
var failed := 0
var broke := ""
var part := [0, 1]
var only := ""
var faulty: Node = null


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--only="):
			only = a.get_slice("=", 1)
		if a.begins_with("--part="):
			part = [int(a.get_slice("=", 1).get_slice("/", 0)) - 1, int(a.get_slice("/", 1))]
			if a.get_slice_count("/") != 2 or part[1] < 1 or part[0] < 0 or part[0] >= part[1]:
				print("OXGATE_HOUSES: UNTESTED (%s is no part of anything)" % a)
				get_tree().quit(1)
				return
	if broke not in ["", "shut", "hole", "drop"]:
		print("OXGATE_HOUSES: UNTESTED (there is no --break=%s)" % broke)
		get_tree().quit(1)
		return
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_HOUSES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## How far a shape goes from a to b before it meets something solid, 0 to 1.
func _goes(shape: Shape3D, basis: Basis, a: Vector3, b: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(basis, a)
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	if not space.intersect_shape(q, 1).is_empty():
		return 0.0
	q.motion = b - a
	return space.cast_motion(q)[0]


## What stands in a person's way over the ground at p, in words.
func _met(p: Vector3) -> String:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.2
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.05)
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 1):
		return str((hit["collider"] as Node).get_path()).right(70)
	return ""


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 1.5, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## The way in through a building's front (+Z in its own metres): [its middle, its width]. The widest that has no step over
## STEP under it (a low window is no way in), or the widest of all if none has.
func _way_in(node: Node3D, half: float, front: float, deep := 3.0) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var best := [0.0, 0.0]
	var good := false
	var from := INF
	var x := -half + 0.4
	while x <= half - 0.4 + 0.1:
		var t := node.global_transform
		var a := t * Vector3(x, 0.0, front + 1.2)
		var b := t * Vector3(x, 0.0, front - deep)
		var out := _floor(a)
		var inside := _floor(b)
		var y := maxf(out, inside) + 1.15          # (its feet 0.3 m up: a person steps over that much)
		var through: bool = x <= half - 0.4 and out > -INF and inside > -INF and _goes(body, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z)) >= 1.0
		if through and from == INF:
			from = x
		elif not through and from != INF:
			var mid := (from + x - 0.1) * 0.5
			var level: bool = _underfoot(node, mid, front + 1.2, front - deep, front)[0] <= STEP
			if (level and not good) or (level == good and x - from + 0.5 > best[1]):
				best = [mid, x - from + 0.5]
				good = good or level
			from = INF
		x += 0.1
	return best


## The floor under a person going in at x, every 5 cm from z `from` in to z `to`: [the highest step up or down, the
## metres of it with no floor].
func _underfoot(node: Node3D, x: float, from: float, to: float, front: float) -> Array:
	var most := 0.0
	var gone := 0.0
	var last := -INF
	for i in roundi((from - to) / 0.05) + 1:
		var z := from - i * 0.05
		var y := _floor(node.global_transform * Vector3(x, 0.0, z))
		if node == faulty and broke in ["hole", "drop"] and z < front - 2.2 and z > front - 3.8:
			y = -INF if broke == "hole" else y - 0.5
		if y == -INF:
			gone += 0.05
			continue
		if last > -INF:
			most = maxf(most, absf(y - last))
		last = y
	return [most, gone]


## A way in that turns (the mobile homes' steps go up along the wall to a deck): [how much of it is walked, 0 to 1, the
## highest step up or down, the metres of it with no floor], every 5 cm of the line, in the building's own metres.
func _round(node: Node3D, line: Array) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var most := 0.0
	var gone := 0.0
	var last := -INF
	var was := Vector3.INF
	var clear := 0
	var all := 0
	for i in line.size() - 1:
		var n := ceili(line[i].distance_to(line[i + 1]) / 0.05)
		for j in n + 1:
			var p: Vector3 = node.global_transform * (line[i] as Vector3).lerp(line[i + 1], float(j) / n)
			var y := _floor(p + Vector3.UP * 0.9)
			if node == faulty and broke in ["hole", "drop"] and i == line.size() - 2 and j > n - 12:
				y = -INF if broke == "hole" else y - 0.5
			if y == -INF:
				gone += 0.05
				continue
			var at := Vector3(p.x, y + 1.15, p.z)
			if last > -INF:
				most = maxf(most, absf(y - last))
				all += 1
				var from := Vector3(was.x, maxf(was.y, at.y), was.z)
				if _goes(body, Basis.IDENTITY, from, Vector3(at.x, from.y, at.z)) >= 1.0:
					clear += 1
			last = y
			was = at
	return [float(clear) / maxi(all, 1), most, gone]


func _block(at: Transform3D, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_transform = at


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var squares: Array = []
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if nm.begins_with("oxgate_") and not nm.begins_with("oxgate_main_") and FileAccess.get_file_as_string("res://mods/base/blocks/%s.tscn" % nm).contains("_painted"):
			squares.append([nm, Vector2i(int(c["at"][0]), int(c["at"][1]))])
	var kinds := {}
	var walked := 0
	var looked := 0
	for i in squares.size():
		if i % int(part[1]) != int(part[0]) or (only != "" and squares[i][0] != only):
			continue
		var nm: String = squares[i][0]
		var k: Vector2i = squares[i][1]
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.25).timeout
			t += 0.25
		await get_tree().create_timer(0.5).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		looked += 1
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		for of: Node in scene.find_children("*", "Node3D", true, false):      # (what stands there, from the block's file: a kept square's nodes do not say which model they were)
			var file := of.scene_file_path.get_file().get_basename()
			if not file.contains("_painted") or not of.get_meta("walk_in", false):
				continue
			var n: Node3D = (root as Node).find_child(str(of.name), true, false)
			if n == null:
				_say(false, "%s: %s (%s) is in the block's file and not in the game" % [nm, of.name, file])
				continue
			var kind := file.get_slice("_painted", 0)
			if not KINDS.has(kind):
				kinds["(not walked) " + kind] = kinds.get("(not walked) " + kind, 0) + 1
				if not NOT_WALKED.has(kind) and not strange.has(kind):
					strange.append(kind)
				continue
			var box := AABB()
			for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				if m.mesh != null and not str(n.get_path_to(m)).begins_with("Far"):
					var b: AABB = (n.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
					box = b if box.size == Vector3.ZERO else box.merge(b)
			var front := box.end.z
			var w: Array
			var u: Array
			var deep: float = KINDS[kind]
			if kind.begins_with("kit_strip_mall"):               # from the walk under its canopy: a car parked nose-in stands before it
				front -= 1.2
				deep -= 1.2
			if faulty == null and broke != "":
				faulty = n
				if broke == "shut":
					_block(n.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, front - 3.0)), Vector3(14, 6, 0.2))
			await get_tree().physics_frame
			await get_tree().physics_frame
			if ROUND.has(kind):
				var v := _round(n, ROUND[kind])
				w = [0.0, 1.0 if v[0] >= 1.0 else 0.0]
				u = [v[1], v[2]]
			else:
				w = _way_in(n, box.size.x * 0.5, front, deep)
				u = _underfoot(n, w[0], front + 1.2, front - deep, front)
			var ok: bool = w[1] >= 0.8 and u[0] <= STEP and u[1] <= 0.0
			var one: Array = kinds.get_or_add(kind, [0, 0, 0.0, INF])
			one[0] += 1
			if ok:
				one[1] += 1
				one[2] = maxf(one[2], u[0])
				one[3] = minf(one[3], w[1])
				walked += 1
			else:
				_say(false, "%s %s (%s) at (%.1f, %.1f): a way in %.1f m wide at x %.1f, a step of %.2f m, %.2f m with no floor; in front of it: %s" % [nm, n.name, file, n.global_position.x, n.global_position.z, w[1], w[0], u[0], u[1],
					range(0, 14).map(func(q): return "%.2f %s" % [_floor(n.global_transform * Vector3(0, 0, front + 1.2 - q * 0.5)) - n.global_position.y, _met(n.global_transform * Vector3(0, 0, front + 1.2 - q * 0.5))])])
		scene.free()
	for kind in kinds:
		var one = kinds[kind]
		print("OXGATE_HOUSES   %s: %s" % [kind, one if one is int else "%d of %d walked into, the highest step %.2f m, the narrowest way in %.1f m" % [one[1], one[0], one[2], one[3]]])
	_say(strange.is_empty(), "every painted kind with a way in is one this walk knows%s" % ("" if strange.is_empty() else ", but for " + ", ".join(strange)))
	_say(failed > 0 or walked > 0, "%d painted buildings walked into, in %d squares" % [walked, looked])
	if walked == 0 and failed <= 1 or (broke != "" and faulty == null):
		print("OXGATE_HOUSES: UNTESTED (%s)" % ("no building for --break=%s to spoil" % broke if broke != "" else "nothing was walked into"))
		failed += 1
	else:
		print("OXGATE_HOUSES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
