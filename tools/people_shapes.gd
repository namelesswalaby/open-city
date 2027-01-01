extends Node3D
## Run the existing checks with a temporary substitution in the loaded cast.
const Figure := preload("res://core/figure.gd")
const PaintedRig := preload("res://core/painted_rig.gd")
const FILE := "res://art/data/people_shapes.json"


func fail(reason: String) -> void:
	print("PEOPLE_SHAPES: FAIL ", reason)
	get_tree().quit(1)


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not data is Dictionary or not data.get("bodies", {}).has("heavy"):
		fail("missing heavy fitting")
		return
	var heavy: Dictionary = data.bodies.heavy
	var name_: String = heavy.model
	var path := "res://mods/base/models/people_painted/%s.json" % name_
	if not FileAccess.file_exists(path):
		fail("missing " + path)
		return
	var skin = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not PaintedRig._whole(skin) or not skin.get("closed", {}).get("holds", {}).has_all(["fist", "trigger", "fore", "wide", "phone"]):
		fail("missing skin or hands for " + name_)
		return
	var conf: Dictionary = Mods.data("figures")["base:person"].human_rig
	var slot: String = heavy.slot
	if not conf.painted.has(slot) or not conf.forms.has(slot):
		fail("expected a painted woman's design at " + slot)
		return
	var args := OS.get_cmdline_user_args()
	if "--shape-check" in args:
		var scene := "res://tools/painted_people.tscn"
		if "--limbmatch" in args:
			scene = "res://core/main.tscn"
		elif "--shape-moves" in args:
			scene = "res://tools/street_moves.tscn"
		conf.painted[slot] = {"name": name_, "tall": 1.0}
		print("PEOPLE_SHAPES design %s = %s" % [slot, name_])
		# Leave the root's ready callback before Godot removes this scene.
		open_check.call_deferred(scene)
		return
	if DisplayServer.get_name() == "headless":
		fail("a picture needs a window")
		return
	await preview(conf, slot, name_)


func open_check(scene: String) -> void:
	if get_tree().change_scene_to_file(scene) != OK:
		fail("could not open " + scene)


func preview(conf: Dictionary, slot: String, name_: String) -> void:
	var original: Dictionary = conf.painted[slot]
	var floor_ := StaticBody3D.new()
	var floor_shape := CollisionShape3D.new()
	floor_shape.shape = WorldBoundaryShape3D.new()
	floor_.add_child(floor_shape)
	add_child(floor_)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.68, 0.74)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.62, 0.66, 0.74)
	env.environment.ambient_light_energy = 0.8
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 32, 0)
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.light_energy = 1.25
	add_child(sun)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 2.12
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 0.93, 5), Vector3(0, 0.93, 0))
	cam.current = true
	var pick := 1
	while "%02d" % (1 + Figure.number_for(pick, "street body") % int(conf.count)) != slot:
		pick += 1
	for i in 2:
		conf.painted[slot] = original if i == 0 else {"name": name_, "tall": 1.0}
		var f := Figure.new()
		f.build("base:person", {}, {"pick": pick, "street_looks": true})
		add_child(f)
		f.position.x = i - 0.5
		if not f.human is PaintedRig or f.painted.get("name") != conf.painted[slot].name:
			fail("could not draw " + str(conf.painted[slot].name))
			return
	for i in 12:
		await RenderingServer.frame_post_draw
	var path := "res://.test/tmp/people_shapes_heavy.png"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path.get_base_dir()))
	if get_viewport().get_texture().get_image().save_png(path) != OK:
		fail("could not save " + path)
		return
	print("PEOPLE_SHAPES: PASS ", path)
	get_tree().quit()
