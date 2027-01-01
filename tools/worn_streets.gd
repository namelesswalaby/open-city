extends Node
## Check: the streets and sidewalks the squares draw are worn (core/square.gd GROUND_SHADER, art/ground_worn.py):
##     -- --host --wornstreets [--wornstreets-break] --port=N
## Headless reads what is set (S1 to S4). D1 to D6 need a window: they draw one town square from above, clean and worn,
## into .test/worn/. Ends WORNSTREETS: PASS or FAIL, and says so when the drawn part was not run.
##   S1 every square standing is given its own place on the map, one square's size from its neighbour's, so the wear runs on across the seam.
##   S2 the wear's picture is the shader's own, in no square's material: a kept square's file (core/baked.gd) is as it was.
##   S3 a map that says "worn_streets": false has clean streets.
##   S4 every building with a way in, on every square standing, is given to its square's ground as a floor to leave alone.
##   D1 the street is worn: its brightness varies over the asphalt at least three times as much as the clean one's.
##   D2 and is the same road by day: its average brightness is within a tenth of the clean one's.
##   D3 a lawn inside the sidewalks is not touched;
##   D4 nor is a forest's floor, nearly as gray as asphalt, while a lot laid in asphalt is worn;
##   D5 nor the sand where a beach lies over a sidewalk;
##   D6 nor a floor indoors: the concrete ground that is the floor of Oxgate's mall, and asphalt under a building with a way in.
## --wornstreets-cost (a window, a real graphics card, a quiet machine; with --map=base:region) measures instead, and judges nothing:
## the same street drawn at 1920x1080 and at true 3840x2160, whatever the window's size and the "3D size" option, its wear turned
## on and off TURNS times in the one run, so that only the wear differs. One WORNCOST line a view and size. --rendering-driver
## vulkan on a Mac: Metal gives no GPU time. The two 4K pictures of each view go in .test/worn/.
## --wornstreets-break takes the wear off again: S1 and D1 must FAIL.

const SIDE := 1000      # the picture's width in pixels: a square is 100 m, so 10 to the metre

const TURNS := 8        # times each way
const FRAMES := 40      # read each time, after SETTLE frames that are not
const SETTLE := 12
const COST_VIEWS := [["street", Vector3(862, 1.7, -247), Vector3(925, 3.5, -262)], ["crossing", Vector3(646, 1.8, -349), Vector3(760, 0, -349)], ["over", Vector3(822, 34, -232), Vector3(892, 0, -292)]]   # (heights over the ground)

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	var breaking := "--wornstreets-break" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	if "--wornstreets-cost" in OS.get_cmdline_user_args():
		await _cost(city)
		return
	var wrong := 0
	var seen := 0
	var street := {}
	var rooms := 0
	var left_out := 0
	for k: Vector2i in city.cells:
		var look: Dictionary = city._ground_look(k, city.cells[k]["block"])
		if breaking:
			look.erase("worn")
		seen += 1
		for b: Dictionary in city.cells[k]["block"].get("buildings", []):
			if b.get("enterable", false) or b.get("walk_in", false):
				rooms += 1
				var at := Vector4(b["pos"][0], b["pos"][2], b["size"][0] * 0.5, b["size"][2] * 0.5)
				left_out += 0 if at in Array(look.get("floors", PackedVector4Array())).slice(0, look.get("floor_count", 0)) else 1
		if look.get("worn", Vector4()) != Vector4(k.x * city.cell_size, k.y * city.cell_size, 1.0, 0.0):
			wrong += 1
		if street.is_empty() and look["ring"] > 0.5 and float(look["lot_half"]) == city.LOT:
			street = look        # a town block: drawn with a street on every side and a lawn for its lot
			street.merge({"sides": Vector4.ONE, "junctions": Vector4.ONE, "owned": Vector4(), "rect_count": 0, "lot": Color("5f6e48")}, true)
	_verdict("S1", seen > 0 and wrong == 0, "%d squares standing, %d without their own place in the wear" % [seen, wrong])
	_verdict("S4", rooms > 0 and left_out == 0, "%d buildings with a way in, %d not known to their ground" % [rooms, left_out])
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
	print("WORNSTREETS: %s%s%s" % ["PASS" if failed.is_empty() else "FAIL", "" if failed.is_empty() else " " + ", ".join(failed), "" if drawn else " (D1 to D6 not run: no window)"])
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
	var most := _apart(a, b, lot)
	_verdict("D3", most < 0.006, "the lawn differs by at most %.4f" % most)
	most = await _wear_on(city, look, {"lot": Color("3f5136")}, lot)
	var paved := await _wear_on(city, look, {"lot": Color("414144")}, lot)
	_verdict("D4", most < 0.006 and paved > 0.02, "a forest's floor differs by at most %.4f, an asphalt lot by %.4f" % [most, paved])
	most = await _wear_on(city, look, {"water_y": float(look["pad_y"])}, Rect2i(75, 200, 30, 600))
	_verdict("D5", most < 0.006, "sand over the west sidewalk differs by at most %.4f" % most)
	most = await _wear_on(city, look, {"lot": Color(0.62, 0.61, 0.58)}, lot)         # (Oxgate's mall: tools/make_oxgate_hospital.py, MallSlab)
	var floors := PackedVector4Array([Vector4(0, 0, 20, 20)])
	floors.resize(16)
	var room := await _wear_on(city, look, {"lot": Color("414144"), "floor_count": 1, "floors": floors}, Rect2i(310, 310, 380, 380))
	_verdict("D6", most < 0.006 and room < 0.006, "a concrete floor differs by at most %.4f, asphalt under a building by %.4f" % [most, room])


## How far a part of the picture is changed by the wear, on the same square with `other` laid over its look.
func _wear_on(city: Node, look: Dictionary, other: Dictionary, part: Rect2i) -> float:
	var worn := look.duplicate()
	worn.merge(other, true)
	var clean := worn.duplicate()
	clean["worn"] = Vector4()
	return _apart(await _picture(city, clean, "other_%d_clean" % other.hash(), other.get("water_y", -100.0)), await _picture(city, worn, "other_%d_worn" % other.hash(), other.get("water_y", -100.0)), part)


func _apart(a: Image, b: Image, part: Rect2i) -> float:
	var most := 0.0
	for y in range(part.position.y, part.end.y, 7):
		for x in range(part.position.x, part.end.x, 7):
			most = maxf(most, absf(a.get_pixel(x, y).get_luminance() - b.get_pixel(x, y).get_luminance()))
	return most


func _picture(city: Node, look: Dictionary, name_: String, water := -100.0) -> Image:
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
	high["water_y"] = water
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


func _grounds(city: Node) -> Array:
	var mats: Array = []
	for k in city.cells:
		var root = city.cells[k].get("root")
		for mi: MeshInstance3D in (root.get_node("Ground").find_children("*", "MeshInstance3D", true, false) if root is Node and root.has_node("Ground") else []):
			var m := mi.material_override as ShaderMaterial
			if m != null and m.shader == city._ground_shader and not mats.has(m):
				mats.append(m)
	return mats


func _cost(city: Node) -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var me: Node3D = main.local_player()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	DirAccess.make_dir_recursive_absolute("res://.test/worn")
	var read := 0
	for v: Array in COST_VIEWS:
		var at: Vector3 = v[1]
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 60000:
			me.global_position = city.ground(Vector3(at.x, 0, at.z)) + Vector3(0, 0.3, 6)
			await get_tree().process_frame
			if city._to_build.size() == 0 and Time.get_ticks_msec() - t0 > 4000:
				break
		var mats: Array = []
		for size: Vector2i in [Vector2i(1920, 1080), Vector2i(3840, 2160)]:
			var view := SubViewport.new()
			view.world_3d = main.get_world_3d()
			view.size = size
			view.msaa_3d = get_viewport().msaa_3d
			view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			add_child(view)
			var cam := Camera3D.new()
			cam.far = get_viewport().get_camera_3d().far if get_viewport().get_camera_3d() else 4000.0
			view.add_child(cam)
			cam.look_at_from_position(city.ground(Vector3(at.x, 0, at.z)) + Vector3.UP * at.y, city.ground(Vector3(v[2].x, 0, v[2].z)) + Vector3.UP * v[2].y)
			cam.make_current()
			RenderingServer.viewport_set_measure_render_time(view.get_viewport_rid(), true)
			var got := [[], []]
			for turn in TURNS * 2:
				var on: int = [0, 1, 1, 0][turn % 4]          # clean, worn, worn, clean: a machine that warms up favours neither
				mats = _grounds(city)                         # (asked again each time: a square can be built or swapped while this runs)
				for m: ShaderMaterial in mats:
					var w: Vector4 = m.get_shader_parameter("worn")
					w.z = on
					m.set_shader_parameter("worn", w)
				for i in SETTLE:
					await get_tree().process_frame
				var ms: Array = []
				for i in FRAMES:
					await get_tree().process_frame
					ms.append(RenderingServer.viewport_get_measured_render_time_gpu(view.get_viewport_rid()))
				ms.sort()
				got[on].append(ms[FRAMES / 2])
				if size.y == 2160 and turn < 2:
					await RenderingServer.frame_post_draw
					view.get_texture().get_image().save_png("res://.test/worn/cost_%s_%s.png" % [v[0], ["clean", "worn"][on]])
			for g: Array in got:
				g.sort()
			read += 1 if got[0][0] > 0.0 and not mats.is_empty() else 0
			print("WORNCOST %s %dx%d, %d grounds: clean %.2f ms (%.2f to %.2f), worn %.2f ms (%.2f to %.2f), the wear %+.2f ms" % [v[0], size.x, size.y, mats.size(),
				got[0][TURNS / 2], got[0][0], got[0][-1], got[1][TURNS / 2], got[1][0], got[1][-1], got[1][TURNS / 2] - got[0][TURNS / 2]])
			view.queue_free()
	print("WORNCOST: %s on %s" % ["read" if read == COST_VIEWS.size() * 2 else "NOT READ (no ground found, or no GPU time from this driver)", RenderingServer.get_video_adapter_name()])
	get_tree().quit(0 if read == COST_VIEWS.size() * 2 else 1)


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
