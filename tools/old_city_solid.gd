extends SceneTree
## Check (the PC's item 277): the old city's stone kit (art/old_city.py) is solid where a body meets
## it and open where it walks through. Run on its own, no game started:
##     godot --headless --path . -s tools/old_city_solid.gd [-- --break=fill|hollow]
## Stands one of each model apart on an empty world, waits two physics frames and casts rays:
##   A1 the Circle's arcade is open: a ray along it at shoulder height, between the piers and the
##      shops, runs the whole 72 m without meeting anything;
##   A2 the piers on the front line are solid, and the shops' wall behind the arcade (reached
##      between two piers) stands 3 m back;
##   A3 the arcade has a ceiling: straight up from inside it, the floors over it at 4.5 m;
##   T1 Clerks' Rows: the railing along the area is solid, and a door's steps carry a body over it;
##   H1 the hall: a column is solid, and between the middle two the ray reaches the wall 5 m back;
##   L1 the Walk's hall: its front is solid.
## Ends OLDSOLID: PASS or OLDSOLID: FAIL (n). --break=fill stands a wall in the arcade (A1 must
## fail); --break=hollow takes every solid body away (A2, A3, T1, H1, L1 must fail).

const AT := {"city_fronts_72_old": Vector3(0, 0, 0), "city_terrace_old": Vector3(200, 0, 0),
	"city_hall_old": Vector3(400, 0, 0), "city_library_old": Vector3(600, 0, 0)}

var fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _ray(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b)
	return root.get_world_3d().direct_space_state.intersect_ray(q)


func _verdict(name: String, ok: bool, what: String) -> void:
	if not ok:
		fails += 1
	print("%s %s: %s" % [name, "PASS" if ok else "FAIL", what])


func _hit_s(h: Dictionary) -> String:
	return "nothing" if h.is_empty() else "(%.2f, %.2f, %.2f)" % [h.position.x, h.position.y, h.position.z]


func _run() -> void:
	var brk := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			brk = a.trim_prefix("--break=")
	for model: String in AT:
		var packed: PackedScene = load("res://mods/base/models/%s.glb" % model)
		if packed == null:
			_verdict("LOAD", false, model + " not loaded (run godot --headless --path . --import)")
			continue
		var n: Node3D = packed.instantiate()
		root.add_child(n)
		n.position = AT[model]
	if brk == "fill":
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1, 3, 2)
		shape.shape = box
		body.add_child(shape)
		root.add_child(body)
		body.position = Vector3(10.0, 1.5, -1.6)
	if brk == "hollow":
		for b in root.find_children("*", "StaticBody3D", true, false):
			b.get_parent().remove_child(b)
			b.free()
	for i in 3:
		await physics_frame

	# The Circle's fronts (zero at the middle of the arcade's front line, the building to -z).
	var h := _ray(Vector3(-35.5, 1.6, -1.6), Vector3(35.5, 1.6, -1.6))
	_verdict("A1", h.is_empty(), "along the arcade, 71 m at 1.6 m: met %s" % _hit_s(h))
	var pier := _ray(Vector3(-40, 1.6, -0.45), Vector3(40, 1.6, -0.45))
	var wall := _ray(Vector3(1.8, 1.6, 5.0), Vector3(1.8, 1.6, -10.0))
	_verdict("A2", not pier.is_empty() and pier.position.x < -34.0 and not wall.is_empty() and absf(wall.position.z + 3.0) < 0.2,
		"the first pier at %s; the shops' wall between two piers at %s (wanted z -3.0)" % [_hit_s(pier), _hit_s(wall)])
	var up := _ray(Vector3(1.8, 1.0, -1.6), Vector3(1.8, 12.0, -1.6))
	_verdict("A3", not up.is_empty() and absf(up.position.y - 4.5) < 0.3, "the arcade's ceiling at %s (wanted y 4.5)" % _hit_s(up))

	# Clerks' Rows (zero at the middle of the front wall, the area and railings to +z).
	var t := AT["city_terrace_old"]
	var rail := _ray(t + Vector3(-7.0, 0.6, 5.0), t + Vector3(-7.0, 0.6, -1.0))
	var step := _ray(t + Vector3(-10.6, 5.0, 2.0), t + Vector3(-10.6, -1.0, 2.0))
	_verdict("T1", not rail.is_empty() and absf(rail.position.z - 1.9) < 0.15 and not step.is_empty() and step.position.y > 0.3 and step.position.y < 1.3,
		"the railing at %s (wanted z 1.9); the first step's top at %s" % [_hit_s(rail), _hit_s(step)])

	# The hall (zero at the middle of the steps' front, the building to -z).
	var c := AT["city_hall_old"]
	var col := _ray(c + Vector3(1.5, 5.0, 5.0), c + Vector3(1.5, 5.0, -10.0))
	var mid := _ray(c + Vector3(0.0, 5.0, 5.0), c + Vector3(0.0, 5.0, -10.0))
	_verdict("H1", not col.is_empty() and absf(col.position.z + 0.65) < 0.25 and not mid.is_empty() and absf(mid.position.z + 5.0) < 0.2,
		"a column at %s (wanted z -0.65); between the middle two the wall at %s (wanted z -5.0)" % [_hit_s(col), _hit_s(mid)])

	var l := AT["city_library_old"]
	var front := _ray(l + Vector3(-10.0, 3.0, 5.0), l + Vector3(-10.0, 3.0, -10.0))
	_verdict("L1", not front.is_empty() and absf(front.position.z) < 0.2, "the Walk's hall's front at %s (wanted z 0)" % _hit_s(front))

	print("OLDSOLID: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
