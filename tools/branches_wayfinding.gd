extends Node
## Eye-level pictures of West 1's way from the lifts to the garden (item 577): the signs, the brass line,
## the banners and the trees, in clear weather then fog, into .test/signs/. In a window:
##     godot --path . --disable-vsync --audio-driver Dummy --resolution 1920x1080 res://tools/branches_wayfinding.tscn -- --solo --map=base:region --no-capture
const Weather := preload("res://core/weather.gd")
const D6 := Vector3(6198.73744, 0, -5303.72271)
const X := Vector3(0.985528318, 0, -0.169510871)
const Z := Vector3(0.169510871, 0, 0.985528318)
const GARDEN := 49.59
const PLATFORM := 34.35
var main: Node
var cam := Camera3D.new()


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func court(u: float, v: float, y: float) -> Vector3:
	return D6 + X * (u - 18.0) + Z * (v - 10.0) + Vector3.UP * y


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func shot(name: String, eye: Vector3, look: Vector3) -> void:
	cam.look_at_from_position(eye, look)
	await frames(20)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/signs"))
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://.test/signs/%s.jpg" % name), 0.9)
	print("SHOT ", name)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	for i in 60:
		me.global_position = court(-20, -57.75, GARDEN + 1.0)
		await get_tree().create_timer(0.5).timeout
		if main.city.idle() and i > 6:
			break
	me.visible = false
	for n in ["Hud", "HUD", "hud"]:
		var h = main.get_node_or_null(n)
		if h != null:
			h.visible = false
	var ui = main.get("hud")
	if ui is CanvasItem or ui is CanvasLayer:
		ui.visible = false
	add_child(cam)
	cam.current = true
	cam.fov = 70
	for weather in ["clear", "fog"]:
		Rules.set_value(Weather.RULE, true)
		Rules.set_value(Weather.HOLD, Weather.hold_number(weather))
		await get_tree().create_timer(3.0).timeout
		await shot(weather + "_1_gallery", court(-40, -57.6, GARDEN + 1.6), court(-4, -55.5, GARDEN + 2.2))
		await shot(weather + "_2_entrance", court(-10, -58.5, GARDEN + 1.6), court(-2, -55.5, GARDEN + 2.3))
		await shot(weather + "_3_lift_garden", court(-60, -46.35, GARDEN + 1.6), court(-52, -46.35, GARDEN + 2.4))
		await shot(weather + "_4_lift_station", court(-60, -46.35, PLATFORM + 1.6), court(-52, -46.35, PLATFORM + 2.6))
	print("SHOTS done")
	main.quit_quietly()
