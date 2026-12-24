extends Node
## Development tool: pictures of the open water from a low camera on the lake, and which surface is which band.
##     -- --host --waterlook --map=base:region --port=N      (needs a window; saves .test/waterlook/*.png)
##     ... --waterlook-at=x:y:z:tx:ty:tz   the camera and where it looks (default: the lake south of the gorge, looking north)
##     ... --waterlook-dir=<folder>        where the pictures go
## Pictures: normal; the sea plane hidden ("Water"); the far view hidden ("FarView"); both; and the strip of ground
## sample points across the view's rows, as numbers: the mean colour of each row of the normal picture.
## Verdict "bands": no two neighbouring rows of the water part of the picture change mean brightness by more than
## BAND_MAX (the fog's own slope is far smaller). Ends with WATERLOOK: PASS or FAIL.

const BAND_MAX := 0.035
var main: Node
var cam: Camera3D
var dir := "res://.test/waterlook/"
var at := Vector3(-8200.0, 3.0, 10420.0)
var to := Vector3(-8240.0, 6.0, 9900.0)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--waterlook-dir="):
			dir = a.get_slice("=", 1).trim_suffix("/") + "/"
		elif a.begins_with("--waterlook-at="):
			var v := a.get_slice("=", 1).split(":")
			at = Vector3(float(v[0]), float(v[1]), float(v[2]))
			to = Vector3(float(v[3]), float(v[4]), float(v[5]))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 12.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var city: Node = main.city
	me.global_position = Vector3(at.x, 6.0, at.z)
	me.velocity = Vector3.ZERO
	city.refresh()
	for i in 1500:
		me.global_position = Vector3(at.x, 6.0, at.z)
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	cam = Camera3D.new()
	cam.fov = 70.0
	cam.far = 12000.0
	main.add_child(cam)
	cam.global_position = at
	cam.look_at(to)
	cam.make_current()
	for i in 120:
		await get_tree().process_frame
	var rows := await _shot("1_normal")
	var water: Node = _find(city, "Water")
	var far: Node = _find(city, "FarView")
	print("WATERLOOK nodes: Water %s, FarView %s" % [water != null, far != null])
	if water != null:
		water.visible = false
		await _shot("2_no_sea_plane")
		water.visible = true
	if far != null:
		far.visible = false
		await _shot("3_no_far_view")
		if water != null:
			water.visible = false
			await _shot("4_neither")
			water.visible = true
		far.visible = true
	var names := []
	for c in city.get_children():
		names.append(str(c.name))
	print("WATERLOOK city children: ", names)
	for nm in ["FarCountry", "Terrain", "Ground"]:
		var node: Node = _find(city, nm)
		if node != null and node is Node3D:
			water.visible = false
			(node as Node3D).visible = false
			await _shot("5_no_" + nm)
			(node as Node3D).visible = true
			water.visible = true
	var worst := 0.0
	var worst_at := 0
	for i in range(rows.size() - 1):
		var d := absf(rows[i + 1] - rows[i])
		if d > worst:
			worst = d
			worst_at = i
	var ok := worst <= BAND_MAX
	print("WATERLOOK bands: the biggest step between neighbouring rows is %.3f at row %d (at most %.3f)" % [worst, worst_at, BAND_MAX])
	print("WATERLOOK: %s" % ("PASS" if ok else "FAIL"))
	get_tree().quit(0 if ok else 1)


func _find(n: Node, name: String) -> Node:
	if n.name == name:
		return n
	for c in n.get_children():
		var f := _find(c, name)
		if f != null:
			return f
	return null


## Saves the picture; returns the mean brightness of each row from the horizon line to the foot of the far bank (every 8 px).
func _shot(label: String) -> Array:
	await get_tree().process_frame
	await get_tree().process_frame
	var img: Image = get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(dir + label + ".png"))
	var rows: Array = []
	var w := img.get_width()
	var h := img.get_height()
	for y in range(int(h * 0.55), int(h * 0.82), 8):
		var s := 0.0
		for x in range(0, w, 16):
			var c := img.get_pixel(x, y)
			s += (c.r + c.g + c.b) / 3.0
		rows.append(s / float(w / 16))
	print("WATERLOOK %s: %dx%d, %d rows" % [label, w, h, rows.size()])
	return rows
