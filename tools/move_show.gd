extends Node3D
## People doing recorded moves side by side on a plain floor, without the city, saved as pictures for a video.
##     godot --path . --audio-driver Dummy res://tools/move_show.tscn -- --moves=DIR/walk.json:30,DIR/dance.json:07 --out=DIR [--seconds=4]
## Each item is a move and the street design (01 to 45) who does it; a path of "now" is the game's own walk.
## Ends MOVESHOW: PASS (n pictures), or MOVESHOW: FAIL saying why.
const HumanRig := preload("res://core/human_rig.gd")
const Geometry := preload("res://core/human_geometry.gd")
const Moves := preload("res://core/moves.gd")
const FPS := 24


func arg(key: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return a.split("=", true, 1)[1]
	return fallback


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	var people := []
	var items := arg("moves", "").split(",", false)
	for n in items.size():
		var cut := items[n].rsplit(":", true, 1)
		var rig = HumanRig.new()
		rig.design = Geometry.load_design("res://mods/base/models/people", int(cut[1]), {})
		var move: Dictionary = {} if cut[0] == "now" else Moves.read(cut[0])
		if rig.design.is_empty() or (cut[0] != "now" and move.is_empty()):
			print("MOVESHOW: FAIL cannot read ", items[n])
			get_tree().quit(1)
			return
		rig.leg = float(rig.design.leg)
		rig.style = int(cut[1])
		add_child(rig)
		rig.build_skin(Geometry.material({}, false))
		rig.position.x = (n - (items.size() - 1) * 0.5) * 1.35
		rig.rotation.y = deg_to_rad(float(arg("turn", "35")))
		people.append([rig, move])
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.66, 0.7)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = 0.55
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	ground.mesh.size = Vector2(40, 40)
	ground.material_override = StandardMaterial3D.new()
	ground.material_override.albedo_color = Color(0.5, 0.5, 0.48)
	add_child(ground)
	var cam := Camera3D.new()
	cam.fov = 17
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 1.5, 2.2 + 1.55 * items.size()), Vector3(0, 0.9, 0))
	var out := arg("out", "user://move_show")
	DirAccess.make_dir_recursive_absolute(out)
	var count := int(float(arg("seconds", "4")) * FPS)
	var low := INF
	for i in count:
		var t := float(i) / FPS
		for p in people:
			if p[1].is_empty():
				p[0].clock = t
				p[0].walk(t * 1.3 / (2.0 * p[0].step_length), 1.0, false)
			else:
				Moves.pose(p[0], p[1], t)
				low = minf(low, minf(p[0].pos("shoe_l").y, p[0].pos("shoe_r").y))
			p[0].apply_pose(p[0].frames)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("%04d.png" % i))
	print("MOVESHOW lowest ankle %.3f m (standing is 0.080)" % low)
	print("MOVESHOW: PASS (%d pictures)" % count)
	get_tree().quit()
