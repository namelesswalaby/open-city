extends Node
## Check: item 241, the far city lit at night (walaby, flying at 98 m at night, 2026-12-07: "the
## lights in the distance dont turn on when in the air").
##     -- --host --farlights --port=N                  (headless: F1 to F4)
##     -- --host --farlights --port=N --far-pictures   (in a window: F1 to F4, then pictures and frame times)
## Beyond the built squares the city is the far view's and the middle level's boxes
## (core/far_view.gd, core/middle.gd). At night they light their windows (an emissive in their
## shader, from the near walls' lamps) and stand each square's street-lamp heads in the near lamps'
## own material. Ends FARLIGHTS: PASS or FAIL.
##   F1 the far boxes' material lights windows: its shader writes the window glow, its share of a
##      bay is above 0, its mean lamp is not black.
##   F2 the far view's building boxes (FarView._box_list, square by square) carry a lit share (alpha below 0.5): at least half of the
##      boxes taller than far_view.gd's SMALLEST, and their mean share is the near facades' (0.1 to 0.6: several light 15 to 30%, and a
##      building drawn with no windows counts 0).
##   F3 the far view stands lamp heads, at least 4 a square on average over the squares with a
##      pavement ring, in the city's own lamp material.
##   F4 at 23:00 that material glows (city.set_lamps), and at 13:00 it does not.
## With --far-pictures (a window): at 23:00 over the player's start, at 100 m and 300 m, looking
## towards the middle of the map: a picture each (.test/farlights/), the mean frame time and the
## GPU's time over SECS seconds with vsync off, and the count of warm lit dots in the band of the
## picture where the far city is (rows 40 to 65%). Before them, one frame draws the middle level's
## windowed material (core/middle.gd), so that a fault in its shader prints SHADER ERROR.
## --far-lights-break (read by core/far_view.gd) builds the far view as before item 241: no lit
## share, no lamp heads. F2 and F3 must FAIL.

const FarView := preload("res://core/far_view.gd")
const Look := preload("res://core/look.gd")
const SECS := 3.0

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	var city: Node = main.city

	# F1
	var mat: ShaderMaterial = null
	var buildings := 0
	var lit := 0
	var share_sum := 0.0
	var heads := 0
	var head_mat: Material = null
	for g in city.far_groups:
		var whole: Node = city.far_groups[g][1]
		for c in whole.get_children():
			if not c is MultiMeshInstance3D:
				continue
			var mm: MultiMesh = c.multimesh
			if c.name == "Lamps":
				heads += mm.instance_count
				head_mat = c.material_override
				continue
			if mat == null:
				mat = c.material_override
	# (A headless run keeps no multimesh's instances, so the boxes are read from the list the far
	# view builds them from.)
	for k in city.cells:
		for b: Array in FarView._box_list(city, k):
			var x: Transform3D = b[0]
			if x.basis.y.length() >= FarView.SMALLEST and absf(x.basis.x.z) < 0.0001 and absf(x.basis.z.x) < 0.0001:
				buildings += 1
				var a: float = (b[1] as Color).a
				if a < 0.5:
					lit += 1
					share_sum += a * 2.0
	var code := mat.shader.code if mat != null and mat.shader != null else ""
	var ws = mat.get_shader_parameter("window_share") if mat != null else null
	var ml = mat.get_shader_parameter("mean_lamp") if mat != null else null
	_check("F1 the far boxes' material lights windows (glow in its shader %s, share of a bay %s, mean lamp %s)" % [code.contains("EMISSION = win_glow"), str(ws), str(ml)],
		code.contains("EMISSION = win_glow") and ws != null and float(ws) > 0.0 and ml is Vector3 and (ml as Vector3).length() > 0.1)
	var mean_share := share_sum / maxf(1.0, lit)
	_check("F2 far building boxes with a lit share: %d of %d upright boxes, mean share %.2f" % [lit, buildings, mean_share],
		buildings > 0 and lit * 2 >= buildings and mean_share >= 0.1 and mean_share <= 0.6)
	var ringed := 0
	for k in city.cells:
		if city.cells[k]["block"].get("pavement_ring", true):
			ringed += 1
	var own_mat: Material = city.lamp_material()
	_check("F3 far lamp heads: %d over %d squares with a pavement ring (%.1f a square), in the city's lamp material: %s" % [heads, ringed, heads / maxf(1.0, ringed), head_mat == own_mat],
		ringed > 0 and heads >= ringed * 4 and head_mat == own_mat)

	# F4
	_at(23.0)
	await _wait(1.5)
	var night_on := Look.is_glowing(own_mat)
	_at(13.0)
	await _wait(1.5)
	var day_on := Look.is_glowing(own_mat)
	_check("F4 the lamp material glows at 23:00 (%s) and not at 13:00 (%s)" % [night_on, day_on], night_on and not day_on)

	if OS.get_cmdline_user_args().has("--far-pictures") and DisplayServer.get_name() != "headless":
		await _pictures(city)
	print("FARLIGHTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _pictures(city: Node) -> void:
	get_window().size = Vector2i(1280, 720)
	var dir := "res://.test/farlights"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	var me: Node3D = main.local_player()
	var home: Vector3 = me.position
	var mid := Vector3.ZERO
	for k in city.cells:
		mid += city.origin(k)
	mid /= maxf(1.0, city.cells.size())
	var along := Vector3(mid.x - home.x, 0.0, mid.z - home.z)
	along = along.normalized() if along.length() > 200.0 else Vector3(1, 0, 0)
	var cam := Camera3D.new()
	cam.far = 4000.0
	main.add_child(cam)
	_at(23.0)
	var tag := "break" if OS.get_cmdline_user_args().has("--far-lights-break") else "lit"
	# The middle level's material with the windows put in (core/middle.gd), drawn for a moment in
	# front of the camera: this map has no kept tiles here, and a shader is compiled only when drawn
	# (a fault prints SHADER ERROR in the log).
	var probe := MeshInstance3D.new()
	probe.mesh = BoxMesh.new()
	var st: Dictionary = load("res://core/middle.gd").begin(city)
	if st.get("mats", []).size() > 1:
		probe.material_override = st["mats"][1]
	main.add_child(probe)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)     # (with it on, the frame is the screen's refresh: Windows 72)
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for up: float in [100.0, 300.0]:
		var from: Vector3 = main.ground(home) + Vector3.UP * up
		cam.look_at_from_position(from, from + along * 1000.0 - Vector3.UP * up * 0.6, Vector3.UP)
		cam.current = true
		probe.global_position = from + along * 6.0
		probe.visible = true
		me.visible = false
		city.refresh()
		await _wait(1.0)
		probe.visible = false
		await _wait(5.0)
		var frames := 0
		var gpu := 0.0
		var began := Time.get_ticks_usec()
		while Time.get_ticks_usec() - began < SECS * 1000000.0:
			await RenderingServer.frame_post_draw
			frames += 1
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		var ms := (Time.get_ticks_usec() - began) / 1000.0 / maxf(1.0, frames)
		var image := get_viewport().get_texture().get_image()
		image.save_png(ProjectSettings.globalize_path(dir.path_join("%s_%dm.png" % [tag, int(up)])))
		# Warm lit dots in the band from just above the horizon to below it (rows 40% to 65% of the
		# height, where the far city is in these views; the HUD's map and hints are outside it).
		var warm := 0
		var h := image.get_height()
		for y in range(int(h * 0.40), int(h * 0.65), 2):
			for x in range(0, image.get_width(), 2):
				var c := image.get_pixel(x, y)
				if c.get_luminance() > 0.3 and c.r > c.b + 0.1:
					warm += 1
		print("FARLIGHTS picture %s at %d m: mean frame %.2f ms, GPU %.2f ms (%d frames, vsync off), %d warm lit dots in the far band (every other dot counted)" % [tag, int(up), ms, gpu / maxf(1.0, frames), frames, warm])
	probe.queue_free()
	if st.has("holder"):
		st["holder"].queue_free()


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
