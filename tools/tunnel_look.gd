extends Node
## Check: the metro tunnel's look (the PC's P3; DEVLOG, Iteration 228, the metro, Part 7). On the
## lines tool's own map (tools/lines.gd): its line runs under the town from a portal at x -420
## to x 80, with a station 240 m in.
##     -- --host --tunnel-look --port=24611          (no window needed; well under a minute)
##     -- --host --tunnel-look --tunnel-look-break   (the look names no models: bays and portal must FAIL)
## With a window it also saves pictures in .test/tunnel_look/: down the stair, the platform, the
## track both ways, the portal from the cut. --time=HOUR stands the clock at another hour.
## Verdicts:
##   bays      every square over the box built; the look's bay (mods/base/lines/metro.json,
##             art/tunnel.py) laid along it: 6 m apart, as many as the box's length outside the
##             hall holds (within two of it), their lamps a surface that glows
##   hall      no bay reaches into the station's hall (the station is its own)
##   portal    the portal's square draws the headwall model (a "Portal" batch whose lamps glow),
##             not the grey stand-in, and the headwall's three solids are still there
##   dark      the box and its bays on core/lines.gd's UNDER_LAYER, which the sun and the moon leave
##             out (their shadows do not reach under the land, so they lit it as a room); the look's
##             "fill" (the sky's fill light let in) 0.5 or less; and the lining's colours stay dark enough that the sky's fill light does not make the
##             box read as a lit room: wall and bed below 0.25 and 0.2 in luminance (judged in pictures, Windows 94)

const LinesTool := preload("res://tools/lines.gd")
const Batch := preload("res://core/batch.gd")
const SHOTS := ".test/tunnel_look"

var main: Node
var said := 0
var failed: Array = []
var breaking := OS.get_cmdline_user_args().has("--tunnel-look-break")


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var lines = LinesTool.lines_of(city)
	var line: Dictionary = lines.list.get(LinesTool.NAME, {})
	if line.is_empty():
		_verdict("bays", false, "the tool line was not read")
		_end()
		return
	var form: Dictionary = line["form"]
	if breaking:                         # (the made fault: the look names no models)
		form["look"] = (form["look"] as Dictionary).duplicate()
		form["look"].erase("bay")
		form["portal"] = (form["portal"] as Dictionary).duplicate()
		form["portal"].erase("model")
		main.sun.light_cull_mask = 0xFFFFF
		form["look"]["fill"] = 1.0
	# Every square over the box, built afresh (so the fault, if any, is in it), each batch keeping
	# its places (a headless copy's multimesh gives none back).
	Batch.keep_places = true
	lines.bays = 0
	for k: Vector2i in LinesTool.BOX_CELLS:
		if city.cell_at(k) == null:
			continue
		if city.is_loaded(k):
			city._unload(k)
		city._load(k)
		await get_tree().physics_frame
	var bays: Array = []                 # world places of every bay
	var glowing := 0
	var batches := 0
	var portal_drawn := 0
	var portal_grey := 0
	var portal_solids := 0
	for k: Vector2i in LinesTool.BOX_CELLS:
		var root: Node3D = city.cell_at(k)["root"] if city.cell_at(k) != null else null
		var h: Node = root.get_node_or_null("Lines") if root != null else null
		if h == null:
			continue
		for c in h.get_children():
			if c is MultiMeshInstance3D and c.name.begins_with("Bays"):
				batches += 1
				glowing += 1 if _glows(c) else 0
				var buf: PackedFloat32Array = c.get_meta("places", PackedFloat32Array())
				for i in buf.size() / 16:
					bays.append((c as Node3D).global_transform * Vector3(buf[i * 16 + 3], buf[i * 16 + 7], buf[i * 16 + 11]))
			elif c is MultiMeshInstance3D and c.name.begins_with("Portal"):
				portal_drawn += 1 if _glows(c) else 0
			elif c is MeshInstance3D and c.name.begins_with("Portal"):
				portal_grey += 1
			elif c is StaticBody3D and c.name.begins_with("PortalWall"):
				portal_solids += c.get_child_count()
	# How many the box holds: its length outside the hall, in whole bays (the ends' part-bays are left).
	var every := float((form["look"] as Dictionary).get("bay", {}).get("every", 6.0))
	var s := LinesTool._station(lines)
	var hall_len := float(s["stand"]["hall"].z) if not s.is_empty() and not s["stand"].is_empty() else 80.0
	var box_len := float(line["length"]) - float(line["dist"][LinesTool.UNDER])
	var expect := floori((box_len - hall_len) / every)
	var apart_ok := true
	var xs: Array = []
	for b: Vector3 in bays:
		xs.append(b.x)
	xs.sort()
	if OS.get_cmdline_user_args().has("--tunnel-look-list"):
		print("TUNNEL_LOOK_LIST ", ", ".join(xs.map(func(v): return "%.1f" % v)))
	for i in range(1, xs.size()):
		var gap: float = xs[i] - xs[i - 1]
		if gap < every - 0.05 or (gap > every + 0.05 and gap < hall_len):
			apart_ok = false
	_verdict("bays", bays.size() >= expect - 2 and bays.size() <= expect and apart_ok and batches > 0 and glowing == batches,
		"%d bays in %d batches (%d with glowing lamps), %.0f m of box outside the %.0f m hall holds %d; spaced %.1f m: %s" % [
			bays.size(), batches, glowing, box_len - hall_len, hall_len, expect, every, "yes" if apart_ok else "NO"])
	# hall: none inside the station's hall, a bay's half-length included.
	var inside := 0
	var where: Array = []
	if not s.is_empty():
		var inv: Transform3D = (s["xf"] as Transform3D).affine_inverse()
		for b: Vector3 in bays:
			if absf((inv * b).z) < hall_len * 0.5 + every * 0.5 - 0.01:
				inside += 1
				where.append("%.1f" % (inv * b).z)
	_verdict("hall", not s.is_empty() and inside == 0 and not bays.is_empty(), "%d of %d bays reach into the station's hall%s" % [
		inside, bays.size(), (" (at %s m from its middle)" % ", ".join(where)) if inside > 0 else ""])
	_verdict("portal", portal_drawn == 1 and portal_grey == 0 and portal_solids == 3,
		"headwall model drawn with glowing lamps: %d; grey stand-in drawn: %d; solids: %d of 3" % [portal_drawn, portal_grey, portal_solids])
	var look: Dictionary = form["look"]
	var wall := Color(str(look.get("wall_color", "#ffffff"))).get_luminance()
	var bed := Color(str(look.get("bed_color", "#ffffff"))).get_luminance()
	var under: int = load("res://core/lines.gd").UNDER_LAYER
	var on_layer := 0
	var drawn := 0
	for k: Vector2i in LinesTool.BOX_CELLS:
		var root: Node3D = city.cell_at(k)["root"] if city.cell_at(k) != null else null
		var h: Node = root.get_node_or_null("Lines") if root != null else null
		for c in (h.get_children() if h != null else []):
			if c is GeometryInstance3D and (c.name.begins_with("Box") or c.name.begins_with("Bays")):
				drawn += 1
				on_layer += 1 if c.layers == under else 0
	var unlit := int(main.sun.light_cull_mask) & under == 0 and int(main.moon.light_cull_mask) & under == 0
	var fill := float(look.get("fill", 1.0))
	_verdict("dark", wall < 0.25 and bed < 0.2 and fill <= 0.5 and drawn > 0 and on_layer == drawn and unlit,
		"wall %.2f (under 0.25), bed %.2f (under 0.2), the sky's fill let in %.2f (0.5 or less); %d of %d box and bay meshes on the under layer; the sun and moon leave it out: %s" % [
			wall, bed, fill, on_layer, drawn, "yes" if unlit else "NO"])
	if DisplayServer.get_name() != "headless" and not s.is_empty() and not s["stand"].is_empty():     # (the pictures' places are the stand-in's)
		await _pictures(lines, s)
	_end()


## A batch whose second surface (the lamps) has a material that glows.
static func _glows(mmi: MultiMeshInstance3D) -> bool:
	var mesh: Mesh = mmi.multimesh.mesh
	if mesh == null or mesh.get_surface_count() < 2:
		return false
	var mat = mesh.surface_get_material(1)
	return mat is ShaderMaterial and float(mat.get_shader_parameter("glow_power")) > 0.0


## Pictures of the walk: a camera of its own at each place, the player stood there so its squares load.
func _pictures(lines, s: Dictionary) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	var city: Node = main.city
	var me: Node = main.local_player()
	var t: Node = main.get("trains")
	var xf: Transform3D = s["xf"]
	var sr: Dictionary = s["stand"]["stair"]
	var sx: float = (float(sr["x0"]) + float(sr["x1"])) * 0.5
	var top: float = float(sr["top"])
	var pxf: Transform3D = lines.portals[0]["xf"]
	var at := func(f: Transform3D, x: float, y: float, z: float) -> Vector3: return f * Vector3(x, y, z)
	var spots: Array = [         # [name, eye, looking at]
		["1_stair_top", at.call(xf, sx, top + 1.7, float(sr["z1"]) + 3.0), at.call(xf, sx, 1.0, float(sr["z0"]) - 6.0)],
		["2_platform", at.call(xf, 5.2, 2.6, 30.0), at.call(xf, 4.6, 1.8, -35.0)],
		["3_track_to_portal", at.call(xf, 1.8, 1.7, -float(s["stand"]["hall"].z) * 0.5 - 20.0), at.call(pxf, 0.0, 1.5, 0.0)],
		["4_track_deep", at.call(xf, -1.8, 1.7, float(s["stand"]["hall"].z) * 0.5 + 12.0), at.call(xf, -1.0, 1.5, 120.0)],
		["5_portal_from_cut", at.call(pxf, 1.0, 2.2, -30.0), at.call(pxf, 0.0, 3.0, 0.0)],
		["6_portal_inside_out", at.call(pxf, -1.8, 1.7, 40.0), at.call(pxf, -1.8, 1.7, -20.0)],
	]
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	for sp: Array in spots:
		if t != null:
			t.process_mode = Node.PROCESS_MODE_DISABLED
		me.global_position = sp[1]
		var held := 0
		var waited := 0
		while waited < 600 and held < 30:
			me.global_position = sp[1]
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
			waited += 1
			if city.is_loaded(city.cell_of(sp[1])):
				held += 1
		me.visible = false                  # (out of its own picture)
		cam.global_position = sp[1]
		cam.look_at(sp[2], Vector3.UP)
		cam.make_current()
		for i in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := "%s/%s.png" % [SHOTS, sp[0]]
		get_viewport().get_texture().get_image().save_png("res://" + path)
		print("TUNNEL_LOOK picture %s" % path)
	cam.queue_free()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("TUNNEL_LOOK %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _end() -> void:
	print("TUNNEL_LOOK: %s (%d verdicts%s)" % ["PASS" if failed.is_empty() else "FAIL", said, "" if failed.is_empty() else ", failed: " + ", ".join(failed)])
	get_tree().quit(0 if failed.is_empty() else 1)
