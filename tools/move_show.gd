extends Node3D
## People doing recorded moves side by side on a plain floor, without the city, saved as pictures for a video.
##     godot --path . --audio-driver Dummy res://tools/move_show.tscn -- --moves=DIR/walk.json:30,DIR/dance.json:07 --out=DIR [--seconds=4 --turn=35 --sun=1 --fill=0.55]
## Each item is a move and the street design (01 to 45) who does it; a path of "now" is the game's own walk, and "stand" its own standing.
## Ends MOVESHOW: PASS (n pictures), or MOVESHOW: FAIL saying why.
const Figure := preload("res://core/figure.gd")
const Moves := preload("res://core/moves.gd")
const FPS := 24


func arg(key: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return a.split("=", true, 1)[1]
	return fallback


## The first pick whose street design is this one (a painted person, where one has taken its place).
func pick_for(number: int) -> int:
	var count := int(Mods.data("figures")["base:person"]["human_rig"]["count"])
	for pick in range(1, 20000):
		if 1 + Figure.number_for(pick, "street body") % count == number:
			return pick
	return -1


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	var people := []
	var items := arg("moves", "").split(",", false)
	for n in items.size():
		var cut := items[n].rsplit(":", true, 1)
		var move: Dictionary = {} if cut[0] in ["now", "stand"] else Moves.read(cut[0])
		var f := Figure.new()
		var pick := pick_for(int(cut[1]))
		add_child(f)
		if pick < 0 or not f.build("base:person", {}, {"pick": pick, "street_looks": true}) or (move.is_empty() and not cut[0] in ["now", "stand"]):
			print("MOVESHOW: FAIL cannot read ", items[n])
			get_tree().quit(1)
			return
		for i in 600:            # (its body is worked out on another thread)
			if f.human != null:
				break
			await get_tree().process_frame
		if f.human == null:
			print("MOVESHOW: FAIL no body for ", items[n])
			get_tree().quit(1)
			return
		f.process_mode = Node.PROCESS_MODE_DISABLED     # (from here the move alone turns it)
		f.position.x = (n - (items.size() - 1) * 0.5) * 1.35
		f.rotation.y = deg_to_rad(float(arg("turn", "35")))
		people.append([f.human, move, cut[0]])
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.66, 0.7)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = float(arg("fill", "0.55"))
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.light_energy = float(arg("sun", "1"))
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
	var view := get_viewport().get_visible_rect().size
	var high := maxf(2.15, (1.35 * items.size() + 0.2) * view.y / view.x)     # everybody whole, in any shape of picture
	cam.look_at_from_position(Vector3(0, 1.25, high * 0.5 / tan(deg_to_rad(8.5))), Vector3(0, 0.92, 0))
	get_viewport().msaa_3d = Viewport.MSAA_8X
	var out := arg("out", "user://move_show")
	DirAccess.make_dir_recursive_absolute(out)
	var count := int(float(arg("seconds", "4")) * FPS)
	var low := INF
	for i in count:
		var t := float(i) / FPS
		for p in people:
			if p[1].is_empty():
				p[0].clock = t
				p[0].walk(t * 1.3 / (2.0 * p[0].step_length) if p[2] == "now" else 0.0, 1.0 if p[2] == "now" else 0.0, false)
			else:
				Moves.pose(p[0], p[1], t)
				low = minf(low, minf(p[0].pos("shoe_l").y, p[0].pos("shoe_r").y))
			p[0].apply_pose(p[0].frames)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("%04d.png" % i))
	print("MOVESHOW lowest ankle %.3f m (standing is 0.080)" % low)
	print("MOVESHOW: PASS (%d pictures)" % count)
	get_tree().quit()
