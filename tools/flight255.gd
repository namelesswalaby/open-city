extends Node
## OC255. Observe the unmodified heli_frames.gd replay. No gameplay or camera writes.
const ROOT := "res://.test/OC255/"
const SHOTS := {"02":"low", "05":"hill", "08":"high", "11":"back_hill", "14":"back_low"}
var plane: Node
var frames := {}
var last_leg := ""
var finished := false
var main: Node

func _ready() -> void:
	main = get_parent()
	process_mode = Node.PROCESS_MODE_ALWAYS
	if DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(ROOT)):
		print("OC255 ERROR output exists")
		finished = true
		return
	if DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(ROOT)) != OK:
		print("OC255 ERROR output directory")
		finished = true
		return
	RenderingServer.frame_post_draw.connect(_observe)

func _process(_dt: float) -> void:
	if finished:
		return
	if not is_instance_valid(plane):
		for child in main.get_children():
			var script: Script = child.get_script()
			if script != null and script.resource_path == "res://tools/heli_frames.gd":
				plane = child
				break
		return
	if not last_leg.is_empty() and not plane.logging:
		_flush()

func _coords(v: Vector3) -> Array:
	return [v.x, v.y, v.z]

func _observe() -> void:
	if finished or not is_instance_valid(plane) or not plane.logging:
		return
	var label := str(plane.leg)
	if label.is_empty() or label == last_leg:
		return
	last_leg = label
	var me: Node3D = main.local_player()
	var car: Node3D = plane.craft
	var cam: Camera3D = get_viewport().get_camera_3d()
	if me == null or cam == null or not is_instance_valid(car):
		print("OC255 ERROR missing actor or camera ", label)
		return
	var eye := cam.global_position
	var look := -cam.global_basis.z
	var floor_y: float = main.city.height(eye.x, eye.z)
	var z: Node = main.haze
	var info := {
		"leg":label, "route":plane.replay, "map":main.map_id,
		"ms":Time.get_ticks_msec(), "driver":RenderingServer.get_current_rendering_driver_name(),
		"craft":_coords(car.global_position), "eye":_coords(eye), "look":_coords(look),
		"heading":fposmod(rad_to_deg(atan2(look.x, -look.z)), 360.0),
		"pitch":rad_to_deg(asin(clampf(look.y, -1.0, 1.0))), "fov":cam.fov, "near":cam.near,
		"chase":me.in_car and me.vehicle == car and me.cam == cam and cam.current and not me.first_person,
		"eye_agl":eye.y - floor_y, "lift":z.lift, "view":z.view, "held":z.held,
		"air":z.air, "far":cam.far, "fog":main.env.fog_depth_end,
		"density":main.env.fog_density, "curve":main.env.fog_depth_curve,
		"loaded":main.city.loaded_count(), "waiting":main.city._to_build.size(),
		"hour":Rules.get_value("base:time_of_day", -1.0)
	}
	if SHOTS.has(label):
		var name255: String = SHOTS[label]
		info["apron"] = main.city.find_child("FarApron", true, false) != null
		var image := get_viewport().get_texture().get_image()
		if image == null or image.is_empty():
			print("OC255 ERROR framebuffer ", label)
		else:
			frames[name255] = image
			info["shot"] = name255
			info["size"] = [image.get_width(), image.get_height()]
	print("OC255 ROW ", JSON.stringify(info))

func _flush() -> void:
	if finished:
		return
	finished = true
	# PNG compression after the stock logger has closed. Preserve every verdict.
	for label in frames:
		var im: Image = frames[label]
		var err := im.save_png(ROOT + label + ".png")
		print("OC255 PNG ", label, " ", err)
	print("OC255 COUNT ", frames.size())

func _exit_tree() -> void:
	if not finished:
		_flush()
