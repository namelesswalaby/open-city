extends Node
## Check: at night a player inside Gully's is lit like the room, not left in the street's night shading
## (walaby, 2026-12-21: "going into gullys at night time still shows a players night time texture?";
## mods/base/scripts/gullys_night.gd). In the real game, drawn (not headless), at 1920 x 1080, with Windows
## 622's camera from the door toward the counter and the player standing in frame:
##   N1 at night the player's shirt in Gully's reads at least RATIO times as bright as the same player's in
##      the unchanged kit cafe of oxgate_strip_1e, at the same camera (Windows 622: equal, 31/34/52 both);
##   N2 the lamps do not reach the street: the paving outside Gully's door changes by at most SPILL in luma
##      with the lamps on and off;
##   N3 by day (the street lamps off) Gully's lamps are off too;
##   and it prints the lamps' cost: GPU and frame time for the same paused view, lamps on and off in turn.
##     godot --path . --disable-vsync tools/gullys_night.tscn -- --solo --map=base:region --weather=rain --time=22
## Ends with GULLYS_NIGHT: PASS or FAIL. To see it fail: --break takes the lamps away (N1 and N2 fail),
## --gullys-night-noref leaves the plain cafe out (N1 has nothing to compare with), --gullys-night-relit lets the lamps
## come back on before the picture without them (N2). Pictures go to .test/gullys_night/.

const Daylight := preload("res://core/daylight.gd")
const GULLYS := Vector2i(-64, 78)
const PLAIN := Vector2i(-64, 76)
const RATIO := 1.8
const SPILL := 2.0
const LEAST := 8.0          # the least luma a shirt in the plain cafe can have and still be a reading (Windows 622: 34)

var main: Node
var cam: Camera3D
var me: Node3D
var failed := 0
var out := "res://.test/gullys_night/"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("GULLYS_NIGHT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s, true).timeout


func _cafe(k: Vector2i, name: String) -> Node3D:
	var root = main.city.cells.get(k, {}).get("root")
	return (root as Node).find_child(name, true, false) as Node3D if root != null else null


func _go(k: Vector2i, name: String) -> Node3D:
	var p := Vector3(k.x * 100.0, 0.0, k.y * 100.0)
	p.y = main.city.stand_on(p) + 2.0
	me.teleport(p)
	var t := 0.0
	var c: Node3D = null
	while t < 90.0:
		c = _cafe(k, name)
		if c != null and main.city.is_loaded(k):
			break
		await _wait(0.5)
		t += 0.5
	return c


func _place(c: Node3D, from: Vector3, at: Vector3) -> void:
	cam.global_position = c.global_transform * from
	cam.look_at(c.global_transform * at, Vector3.UP)


## The mean colour (0..255) of a square of the picture round a point of the world.
func _sample(img: Image, world: Vector3, half: int) -> Color:
	var s := cam.unproject_position(world)
	var sum := Color(0, 0, 0)
	var n := 0
	for y in range(int(s.y) - half, int(s.y) + half + 1):
		for x in range(int(s.x) - half, int(s.x) + half + 1):
			if x >= 0 and y >= 0 and x < img.get_width() and y < img.get_height():
				var p := img.get_pixel(x, y)
				sum += Color(p.r, p.g, p.b)
				n += 1
	return Color(sum.r / n * 255.0, sum.g / n * 255.0, sum.b / n * 255.0) if n > 0 else Color()


## The mean colour (0..255) of a square of the picture round a pixel.
func _at(img: Image, s: Vector2i, half: int) -> Color:
	var sum := Color(0, 0, 0)
	var n := 0
	for y in range(s.y - half, s.y + half + 1):
		for x in range(s.x - half, s.x + half + 1):
			var p := img.get_pixel(x, y)
			sum += Color(p.r, p.g, p.b)
			n += 1
	return Color(sum.r / n * 255.0, sum.g / n * 255.0, sum.b / n * 255.0)


func _luma(c: Color) -> float:
	return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b


func _rgb(c: Color) -> String:
	return "%d/%d/%d (luma %.1f)" % [roundi(c.r), roundi(c.g), roundi(c.b), _luma(c)]


func _shot(name: String) -> Image:
	await get_tree().process_frame
	await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(out + name + ".png")
	return img


## The view inside, Windows 622's: the player at (0.9, 0.3, 5.2) of the cafe, the camera at the door.
func _inside(c: Node3D, name: String) -> Color:
	me.teleport(c.global_transform * Vector3(0.9, 0.3, 5.2))
	_place(c, Vector3(0.0, 1.6, 8.3), Vector3(0.0, 1.35, -3.0))
	await _wait(8.0)
	var img: Image = await _shot(name)
	var shirt := _at(img, Vector2i(1230, 600), 6)      # the shirt's middle in this fixed view (Windows 622's picture)
	var wall := _sample(img, c.global_transform * Vector3(-5.8, 1.7, 2.0), 6)
	var floor := _sample(img, c.global_transform * Vector3(-1.0, 0.1, 6.0), 6)
	print("GULLYS_NIGHT %s: shirt %s, left wall %s, floor %s, picture %s" % [name, _rgb(shirt), _rgb(wall), _rgb(floor), img.get_size()])
	return shirt


func _lamps() -> Node3D:
	return get_tree().root.find_child("GullysNight", true, false) as Node3D


## GPU and frame time of the paused view, lamps on and off in turn, four 1.5 s samples each.
func _cost() -> void:
	var lamps := _lamps()
	if lamps == null:
		print("GULLYS_NIGHT cost: no lamps to time")
		return
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	get_tree().paused = true
	var sums := {true: [0.0, 0.0, 0], false: [0.0, 0.0, 0]}
	for i in 8:
		var on := i % 2 == 0
		lamps.visible = on
		await _wait(0.5)
		var t0 := Time.get_ticks_usec()
		var frames := 0
		var gpu := 0.0
		while Time.get_ticks_usec() - t0 < 1500000:
			await get_tree().process_frame
			frames += 1
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		sums[on][0] += gpu
		sums[on][1] += (Time.get_ticks_usec() - t0) / 1000.0
		sums[on][2] += frames
	get_tree().paused = false
	lamps.visible = Daylight.lamps
	for on in [true, false]:
		print("GULLYS_NIGHT cost: lamps %s: GPU %.3f ms, frame %.3f ms (%d frames)" % ["on " if on else "off", sums[on][0] / sums[on][2], sums[on][1] / sums[on][2], sums[on][2]])


func run() -> void:
	main = get_parent()
	get_tree().create_timer(300.0, true).timeout.connect(func():
		print("GULLYS_NIGHT: FAIL (timed out)")
		get_tree().quit(1))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var broken := "--break" in OS.get_cmdline_user_args()
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_position(Vector2i(0, 0))
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	cam = Camera3D.new()
	cam.fov = 60.0
	cam.far = 4000.0
	main.add_child(cam)
	cam.current = true
	for n in main.find_children("*", "CanvasLayer", true, false):
		n.visible = false
	if main.get("hud") != null:
		main.hud.visible = false
	var c := await _go(GULLYS, "OutFastFoodGullys")
	if c == null:
		print("GULLYS_NIGHT: FAIL (Gully's did not load)")
		get_tree().quit(1)
		return
	await _wait(1.0)
	if broken:
		var l := _lamps()
		print("GULLYS_NIGHT --break: the lamps %s" % ("taken away" if l != null else "not found"))
		if l != null:
			l.free()
	var night := Daylight.lamps
	print("GULLYS_NIGHT the street lamps are %s; Gully's lamps %s" % ["on" if night else "off", "none" if _lamps() == null else ("shown" if _lamps().visible else "hidden")])
	var lit := await _inside(c, "gullys_%s" % ("night" if night else "day"))
	await _cost()
	# The street outside the door: the paving, lamps on and off.
	me.teleport(c.global_transform * Vector3(-6.0, 0.3, 30.0))
	_place(c, Vector3(-3.0, 1.8, 17.0), Vector3(0.0, 0.0, 10.0))
	await _wait(3.0)
	var lamps := _lamps()
	var paving := [Vector3(0.0, 0.05, 9.6), Vector3(1.5, 0.05, 10.5), Vector3(-2.5, 0.05, 9.8)]
	var with_lamps := 0.0
	var without := 0.0
	var img: Image = await _shot("street_%s" % ("night" if night else "day"))
	for p in paving:
		with_lamps += _luma(_sample(img, c.global_transform * p, 4))
	# The lamps' own script puts them back on once a second, so it is held while they are off.
	var keeper: Node = lamps.get_parent() if lamps != null else null
	if lamps != null:
		if not "--gullys-night-relit" in OS.get_cmdline_user_args():
			keeper.set_process(false)
		lamps.visible = false
		await _wait(1.2)
	img = await _shot("street_lamps_off")
	var were_off := lamps != null and not lamps.visible
	for p in paving:
		without += _luma(_sample(img, c.global_transform * p, 4))
	if lamps != null:
		lamps.visible = Daylight.lamps
		keeper.set_process(true)
	with_lamps /= paving.size()
	without /= paving.size()
	# The plain cafe, the same view.
	var plain := await _go(PLAIN, "OutFastFood") if not "--gullys-night-noref" in OS.get_cmdline_user_args() else null
	var dark := Color()
	if plain != null:
		dark = await _inside(plain, "plain_cafe_%s" % ("night" if night else "day"))
	if night:
		# With nothing to compare with, neither number says anything: that is a failure, not a pass.
		_say(plain != null and _luma(dark) >= LEAST, "N1 the plain cafe gave a picture to compare with: shirt luma %.1f (at least %.1f wanted)" % [_luma(dark), LEAST])
		_say(were_off, "N2 Gully's lamps were off when the paving was taken without them")
		_say(_luma(lit) >= RATIO * _luma(dark), "N1 the player's shirt in Gully's %s against %s in the plain cafe: %.2f times (at least %.1f wanted)" % [_rgb(lit), _rgb(dark), _luma(lit) / maxf(_luma(dark), 0.01), RATIO])
		_say(absf(with_lamps - without) <= SPILL, "N2 the paving outside the door: luma %.1f with the lamps, %.1f without (at most %.1f apart)" % [with_lamps, without, SPILL])
	else:
		_say(lamps == null or not lamps.visible, "N3 by day Gully's lamps are off (the street lamps off): %s" % ("none" if lamps == null else ("shown" if lamps.visible else "hidden")))
		print("GULLYS_NIGHT by day: shirt in Gully's %s, in the plain cafe %s; paving %.1f / %.1f" % [_rgb(lit), _rgb(dark), with_lamps, without])
	print("GULLYS_NIGHT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
