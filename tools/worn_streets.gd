extends Node
## Check: the streets and sidewalks the squares draw are worn (core/square.gd GROUND_SHADER, art/ground_worn.py):
##     -- --host --wornstreets [--wornstreets-break] --port=N
## Headless reads what is set (S1 to S3). D1 to D3 need a window: they draw one town square from above, clean and worn,
## into .test/worn/. Ends WORNSTREETS: PASS or FAIL, and says so when the drawn part was not run.
##   S1 every square standing is given its own place on the map, one square's size from its neighbour's, so the wear runs on across the seam.
##   S2 the wear's picture is the shader's own, in no square's material: a kept square's file (core/baked.gd) is as it was.
##   S3 a map that says "worn_streets": false has clean streets.
##   D1 the street is worn: its brightness varies over the asphalt at least three times as much as the clean one's.
##   D2 and is the same road by day: its average brightness is within a tenth of the clean one's.
##   D3 the grass and the lot inside the sidewalks are not touched.
## --wornstreets-break takes the wear off again: S1 and D1 must FAIL.

const SIDE := 1000      # the picture's width in pixels: a square is 100 m, so 10 to the metre

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	var breaking := "--wornstreets-break" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var wrong := 0
	var seen := 0
	var street := {}
	for k: Vector2i in city.cells:
		var look: Dictionary = city._ground_look(k, city.cells[k]["block"])
		if breaking:
			look.erase("worn")
		seen += 1
		if look.get("worn", Vector4()) != Vector4(k.x * city.cell_size, k.y * city.cell_size, 1.0, 0.0):
			wrong += 1
		if street.is_empty() and look["ring"] > 0.5 and float(look["lot_half"]) == city.LOT:
			street = look        # a town block: drawn with a street on every side and nothing painted on its lot
			street.merge({"sides": Vector4.ONE, "junctions": Vector4.ONE, "owned": Vector4(), "rect_count": 0, "lot": Color("77736b")}, true)
	_verdict("S1", seen > 0 and wrong == 0, "%d squares standing, %d without their own place in the wear" % [seen, wrong])
	var mat: ShaderMaterial = city._ground_material_of(city._ground_look(city.cells.keys()[0], city.cells.values()[0]["block"]))
	var tex = city._ground_shader.get_default_texture_parameter("worn_image")
	_verdict("S2", tex is Texture2D and mat.get_shader_parameter("worn_image") == null, "the shader holds the picture (%s), a square's material does not" % tex)
	var was = city.map.get("worn_streets")
	city.map["worn_streets"] = false
	var off: Vector4 = city._ground_look(city.cells.keys()[0], city.cells.values()[0]["block"]).get("worn", Vector4.ONE)
	if was == null:
		city.map.erase("worn_streets")
	else:
		city.map["worn_streets"] = was
	_verdict("S3", off.z == 0.0, "the map's switch off: %s" % off)
	var drawn := DisplayServer.get_name() != "headless"
	if drawn:
		await _draw(city, street)
	print("WORNSTREETS: %s%s%s" % ["PASS" if failed.is_empty() else "FAIL", "" if failed.is_empty() else " " + ", ".join(failed), "" if drawn else " (D1 to D3 not run: no window)"])
	get_tree().quit(0 if failed.is_empty() else 1)


func _draw(city: Node, look: Dictionary) -> void:
	if look.is_empty():
		_verdict("D1", false, "no town block with a sidewalk is standing")
		return
	var clean := look.duplicate()
	clean["worn"] = Vector4()
	var a := await _picture(city, clean, "clean")
	var b := await _picture(city, look, "worn")
	# The west street between its junctions, a metre off the line in the middle and a metre off the kerb.
	var road := Rect2i(10, 200, 50, 600)
	var ca := _tones(a, road)
	var cb := _tones(b, road)
	_verdict("D1", cb.y > 0.004 and cb.y > ca.y * 3.0, "the asphalt's brightness varies by %.4f, clean %.4f" % [cb.y, ca.y])
	_verdict("D2", absf(cb.x / maxf(ca.x, 0.001) - 1.0) < 0.1, "its average is %.3f, clean %.3f" % [cb.x, ca.x])
	var lot := Rect2i(150, 150, 700, 700)
	var most := 0.0
	for y in range(lot.position.y, lot.end.y, 7):
		for x in range(lot.position.x, lot.end.x, 7):
			most = maxf(most, absf(a.get_pixel(x, y).get_luminance() - b.get_pixel(x, y).get_luminance()))
	_verdict("D3", most < 0.006, "the lot differs by at most %.4f" % most)


func _picture(city: Node, look: Dictionary, name_: String) -> Image:
	var view := SubViewport.new()
	view.own_world_3d = true
	view.size = Vector2i(SIDE, SIDE)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	var flat := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(100, 100)
	flat.mesh = mesh
	var high := look.duplicate()
	high["water_y"] = -100.0
	flat.material_override = city._ground_material_of(high)
	view.add_child(flat)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-60, 20, 0)
	view.add_child(sun)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 100.0
	cam.position.y = 50.0
	cam.rotation_degrees.x = -90.0
	view.add_child(cam)
	cam.make_current()
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := view.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute("res://.test/worn")
	image.save_png("res://.test/worn/%s.png" % name_)
	view.queue_free()
	return image


## (the average brightness in a part of the picture, how much it varies)
func _tones(image: Image, part: Rect2i) -> Vector2:
	var sum := 0.0
	var squares := 0.0
	var n := 0
	for y in range(part.position.y, part.end.y, 3):
		for x in range(part.position.x, part.end.x, 3):
			var v := image.get_pixel(x, y).get_luminance()
			sum += v
			squares += v * v
			n += 1
	return Vector2(sum / n, sqrt(maxf(squares / n - (sum / n) * (sum / n), 0.0)))


func _verdict(name_: String, ok: bool, what: String) -> void:
	print("WORNSTREETS %s: %s. %s" % [name_, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name_)
