extends Node
## Reference photos of street people for a video model: one person per picture, standing, on a plain grey floor
## and backdrop, side (facing right), front and three-quarter. Built on figure_lineup.gd's way of picking a person
## by design number, but with its own grey room (high above the city, so nothing else is in view), light and camera.
## In a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/npc_refs.tscn -- --solo --map=base:region --no-capture \
##         --refs=woman_young_1:01,man_heavy_1:05 [--refs-size=1080x1920] [--refs-build=0] [--refs-out=res://pictures/npc_refs]
## --refs-kind=base:town_woman picks another kind of person (pick 1); --refs-stride=N walks N frames then stops mid-stride, side shot only.
## --refs-flat paints everything one unlit dark grey (a silhouette, no back view).
## --refs=name:design,... (design 1..45, person.json human_rig). Pictures: <name>_side|front|threequarter.png.
## Ends NPCREFS: DONE (n people), or NPCREFS: FAIL saying why.
const Weather := preload("res://core/weather.gd")
const Figure := preload("res://core/figure.gd")
const ROOM := Vector3(0, 400, 0)

var main: Node


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("NPCREFS: a window is needed")
		get_tree().quit(2)
		return
	Net.no_capture = true
	call_deferred("run")


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func arg(name: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % name):
			return a.split("=", true, 1)[1]
	return fallback


func pick_for(style: int, count: int, build: int, builds: int) -> int:
	for p in 400000:
		if 1 + Figure.number_for(p, "street body") % count != style:
			continue
		if builds > 0 and Figure.number_for(p, "street build") % builds != build:
			continue
		return p
	return -1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var conf: Dictionary = Mods.data("figures").get("base:person", {}).get("human_rig", {})
	var count := int(conf.get("count", 45))
	var build := int(arg("refs-build", "0"))
	var out := arg("refs-out", "res://pictures/npc_refs")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var dims := arg("refs-size", "1080x1920").split("x")
	var size := Vector2i(int(dims[0]), int(dims[1]))
	var kind := arg("refs-kind", "base:pedestrian")
	var stride := int(arg("refs-stride", "0"))     # frames of walking before the person is stopped mid-stride (side shot only)
	var flat := "--refs-flat" in OS.get_cmdline_user_args()       # every surface one flat dark grey, unlit: the outline alone
	var people := []
	for item in arg("refs", "").split(",", false):
		var kv := item.split(":")
		people.append([kv[0], int(kv[1])])
	if people.is_empty():
		print("NPCREFS: FAIL no --refs")
		main.quit_quietly()
		return
	main.local_player().visible = false
	# Only our light: the city's sun and any other directional light are put out.
	for n in main.find_children("*", "DirectionalLight3D", true, false):
		n.visible = false
	# The room: a grey floor with a collision, and nothing else.
	var floor_body := StaticBody3D.new()
	floor_body.position = ROOM + Vector3(0, -0.5, 0)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(60, 1, 60)
	shape.shape = box
	floor_body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(60, 1, 60)
	mesh.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.36, 0.36, 0.36)
	mat.roughness = 1.0
	mesh.material_override = mat
	floor_body.add_child(mesh)
	add_child(floor_body)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.2
	sun.shadow_enabled = true
	sun.shadow_blur = 3.0
	sun.rotation_degrees = Vector3(-60, 20, 0)
	add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.49, 0.478, 0.459)      # what the lit floor comes out as, so floor and backdrop meet without a line
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.3
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.fog_enabled = false
	var vp := SubViewport.new()
	vp.size = size
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	add_child(vp)
	var cam := Camera3D.new()
	cam.environment = env
	cam.fov = 30
	cam.far = 100
	vp.add_child(cam)
	cam.current = true
	var done := 0
	for person in people:
		var style: int = person[1]
		var builds: Array = conf.get("builds", {}).get("%02d" % style, [])
		var p := (1 if kind != "base:pedestrian" else pick_for(style, count, build % maxi(1, builds.size()), builds.size()))
		if p < 0:
			print("NPCREFS: FAIL no pick for design %02d" % style)
			main.quit_quietly()
			return
		var origin := ROOM + Vector3(0, 0.86, 0)
		var w: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), origin),
			"path": [origin, origin + Vector3.BACK * (40.0 if stride > 0 else 0.001)], "pick": p, "nerve": 1.0, "temper": 0.0, "fighter": false,
			"armed": false, "transient": true})
		await frames(stride if stride > 0 else 30)
		if stride > 0:
			# on until the legs are furthest apart: the stride's phase at a quarter turn, at walking speed
			for i in 600:
				if w.figure.speed > 0.8 and absf(sin(w.figure._phase)) > 0.97:
					break
				await frames(1)
			print("NPCREFS stopped at speed ", w.figure.speed, " phase ", w.figure._phase)
		w.process_mode = Node.PROCESS_MODE_DISABLED
		if stride == 0:
			w.global_transform = Transform3D(Basis(), origin)
		if flat:
			var grey := StandardMaterial3D.new()
			grey.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			grey.albedo_color = Color(0.2, 0.2, 0.2)
			for m in w.find_children("*", "MeshInstance3D", true, false):
				m.material_override = grey
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		await frames(4)
		var c: Vector3 = (w.global_position - Vector3(0, 0.86, 0)) + Vector3(0, 0.95, 0)
		# The person faces +Z. Side: seen from -X, so they face the picture's right.
		var views := {"front": Vector3(0, 0, 1), "side": Vector3(-1, 0, 0), "threequarter": Vector3(-1, 0, 1).normalized(), "back": Vector3(0, 0, -1)}
		if flat:
			views.erase("back")
		if stride > 0:
			views = {"stride_side": Vector3(-1, 0, 0)}
		for v in views:
			cam.look_at_from_position(c + views[v] * 5.2, c)
			await frames(6)
			var img := vp.get_texture().get_image()
			img.save_png(ProjectSettings.globalize_path(out.path_join("%s_%s.png" % [person[0], v])))
			print("NPCREFS picture ", person[0], " ", v)
		w.queue_free()
		await frames(3)
		done += 1
	print("NPCREFS: DONE (%d people)" % done)
	main.quit_quietly()
