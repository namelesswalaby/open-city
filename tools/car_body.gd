extends Node
## Check: an unhurt car is drawn whole (core/car_body.gd), and part by part once it is hurt.
##     -- --host --carbody [--carbody-break=keep]
##   B1 a red and a blue saloon: the body is 2 meshes (solid, glass), and with the wheels they draw in far fewer
##      surfaces than their parts hold (counted); every part is off every render layer
##   B2 nothing lost or moved: the whole body has as many triangles as its parts, in the same box
##   B3 each car's whole body wears that car's own materials (red stays red, blue blue)
##   B4 the two share one shape (made once)
##   B6 its far-off mesh is dark low down and red on the roof, not the materials' white
##   B7 its solid shadow: a saloon's sheets have open edges, so its whole body, its parts and its far-off mesh all
##      cast from both sides ("thin" in its figure file); --carbody-break=thin must FAIL here
##   B5 the red one hurt: the whole body goes, every part is drawn again, and the blue one is untouched
## --carbody-break=keep keeps the whole body on a hurt car: B5 must FAIL.
## Ends CARBODY: PASS or FAIL.
## Two copies (sweep car_body_guest): the host, --carbody=host, parks a saloon and hurts it once the guest
## has had time to see it whole; the guest, --carbody=guest, sees it whole, then part by part.
## --carbody-break=keep on the guest must FAIL.

const CarBody := preload("res://core/car_body.gd")
const FarCar := preload("res://core/far_car.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if OS.get_cmdline_user_args().has("--carbody=guest"):
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.5)
	var home: Vector3 = main.local_player().global_position
	for body in get_tree().current_scene.find_children("*", "VehicleBody3D", true, false):
		if body.global_position.distance_to(home) < 40.0:
			body.queue_free()
	await _wait(0.3)
	if OS.get_cmdline_user_args().has("--carbody=host"):
		await _host(home)
		return
	var red: Node = _spawn(home + Vector3(7, 0, 0), "#c0392b")
	var blue: Node = _spawn(home + Vector3(7, 0, 7), "#2050c0")
	await _wait(1.5)
	for car in [red, blue]:
		var label := "red" if car == red else "blue"
		var whole = car.get("car_body")
		if whole == null or whole.made.size() != 2:
			_check("B1 %s: no whole body of 2 meshes" % label, false)
			continue
		var parts := _part_meshes(car)
		var still: Array = parts[0]
		var turning: Array = parts[1]
		var held := _surfaces(still) + _surfaces(turning)
		var drawn := _surfaces(whole.made) + _surfaces(turning)
		var hidden: bool = still.all(func(mi): return mi.layers == 0)
		_check("B1 %s: drawn in %d surfaces, its parts hold %d (under half wanted); parts off the layers %s" % [label, drawn, held, hidden], drawn * 2 < held and hidden)
		var a := _box(car.figure, still)
		var b := _box(car.figure, whole.made)
		_check("B2 %s: triangles %d whole, %d in parts; boxes %s and %s" % [label, _tris(whole.made), _tris(still), b, a],
			_tris(whole.made) == _tris(still) and a.position.distance_to(b.position) < 0.02 and a.size.distance_to(b.size) < 0.02)
		var own: Array = car.figure.roles.values()
		var theirs := true
		for mi: MeshInstance3D in whole.made:
			for s in mi.mesh.get_surface_count():
				theirs = theirs and mi.get_active_material(s) in own
		_check("B3 %s: the whole body wears its own car's materials %s" % [label, theirs], theirs)
	_check("B4 one shape made for two saloons (%d)" % CarBody._made.size(), CarBody._made.size() == 1)
	# B6: seen from far off (core/far_car.gd) the wheels and sills are dark and the body its colour
	var far := FarCar.new(red)
	far._build()
	var both := GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	var whole_casts: bool = not red.car_body.made.is_empty() and red.car_body.made[0].cast_shadow == both
	var part_casts: bool = (red.figure.parts["chassis"] as MeshInstance3D).cast_shadow == both
	var far_casts: bool = far.far != null and far.far.cast_shadow == both
	_check("B7 casts from both sides: whole body %s, chassis %s, far off %s" % [whole_casts, part_casts, far_casts],
		whole_casts and part_casts and far_casts)
	var low := Vector3.ZERO
	var high := Vector3.ZERO
	var n_low := 0
	var n_high := 0
	if far.far != null:
		var arrays: Array = far.far.mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var cols: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		for i in verts.size():
			var rgb := Vector3(cols[i].r, cols[i].g, cols[i].b)
			if verts[i].y < 0.4:
				low += rgb
				n_low += 1
			elif verts[i].y > 1.45:
				high += rgb
				n_high += 1
		low /= maxi(n_low, 1)
		high /= maxi(n_high, 1)
		far.far.queue_free()
		far.parts.clear()
	_check("B6 far off: low down (wheels, sills) %s, roof %s (low under 0.2 each, roof red)" % [low, high],
		n_low > 0 and n_high > 0 and low.x < 0.2 and low.y < 0.2 and low.z < 0.2 and high.x > 2.0 * high.y and high.x > 0.08)
	var held_red: Array = _part_meshes(red)[0]
	red.hurt(35.0, 1, {"part": "bonnet"})
	await _wait(0.5)
	var back: bool = held_red.all(func(mi): return not is_instance_valid(mi) or mi.layers != 0)
	var gone: bool = red.car_body.made.is_empty() and red.figure.find_child("Body", false, false) == null
	_check("B5 the red one hurt ('%s'): whole body gone %s, parts drawn %s; blue still whole %s" % [red.marks, gone, back, blue.car_body.made.size() == 2],
		red.marks != "" and gone and back and blue.car_body.made.size() == 2)
	print("CARBODY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _host(home: Vector3) -> void:
	var car: Node = _spawn(home + Vector3(7, 0, 0), "#c0392b")
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	if main.players.get_child_count() < 2:
		print("CARBODY host: FAIL (no guest)")
		main.quit_quietly()
		return
	await _wait(20.0)
	car.hurt(35.0, 0, {"part": "bonnet"})
	print("CARBODY host: hurt the saloon, marks '%s'" % car.marks)
	waited = 0.0
	while main.players.get_child_count() >= 2 and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	print("CARBODY host: %s" % ("done (the guest judges)" if waited < 90.0 else "FAIL (the guest never left)"))
	main.quit_quietly()


## The host's red saloon, as this copy draws it.
func _guest() -> void:
	var car: Node = null
	var t := Time.get_ticks_msec() + 60000
	while car == null and Time.get_ticks_msec() < t:
		await get_tree().process_frame
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.get("car_body") != null and v.marks == "" and not v._body_mats.is_empty() and (v._body_mats[0].get_shader_parameter("albedo") as Color).is_equal_approx(Color("#c0392b")):
				car = v
	if car == null:
		_check("G1 the guest never saw the host's red saloon", false)
	else:
		_check("G1 the guest draws it whole (%d meshes)" % car.car_body.made.size(), car.car_body.made.size() == 2)
		var held: Array = _part_meshes(car)[0]
		t = Time.get_ticks_msec() + 60000
		while car.marks == "" and Time.get_ticks_msec() < t:
			await get_tree().process_frame
		await _wait(0.5)
		var back: bool = held.all(func(mi): return not is_instance_valid(mi) or mi.layers != 0)
		_check("G2 the host's dent arrived ('%s'): whole body gone %s, parts drawn %s" % [car.marks, car.car_body.made.is_empty(), back],
			car.marks != "" and car.car_body.made.is_empty() and back)
	print("CARBODY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _spawn(at: Vector3, colour: String) -> Node:
	return main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(Vector3(at.x, 0.6, at.z))), "transient": true, "color": colour})


## [the meshes of the parts that stay still, the meshes of the wheels]
func _part_meshes(car: Node) -> Array:
	var still: Array = []
	var turning: Array = []
	var wheels: Dictionary = car.figure.def.get("wheels", {})
	for part_name: String in car.figure.parts:
		var part: Node = car.figure.parts[part_name]
		if part is MeshInstance3D:
			(turning if wheels.has(part_name) else still).append(part)
	return [still, turning]


func _surfaces(meshes: Array) -> int:
	return meshes.reduce(func(n, mi): return n + mi.mesh.get_surface_count(), 0)


func _tris(meshes: Array) -> int:
	var n := 0
	for mi: MeshInstance3D in meshes:
		for s in mi.mesh.get_surface_count():
			var arrays: Array = mi.mesh.surface_get_arrays(s)
			var index = arrays[Mesh.ARRAY_INDEX]
			n += (index.size() if index != null and index.size() > 0 else arrays[Mesh.ARRAY_VERTEX].size()) / 3
	return n


func _box(figure: Node3D, meshes: Array) -> AABB:
	var out := AABB()
	var first := true
	for mi: MeshInstance3D in meshes:
		var box: AABB = (figure.global_transform.affine_inverse() * mi.global_transform) * mi.get_aabb()
		out = box if first else out.merge(box)
		first = false
	return out


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(label: String, good: bool) -> void:
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])
