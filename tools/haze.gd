extends Node
## Check: haze by height (Ada's design, iteration 135, Part 1, 4; core/haze.gd).
##     -- --host --haze --map=base:region            (no window; under a minute)
##     ... --haze-break=flat    the haze kept as on the ground at every height: must FAIL
##     ... --haze-break=sea     the eye's height read from sea level, not the ground: must FAIL
## A camera of the check's own is made the current one and set at heights above the ground
## at a place on the map; after two drawn frames the Environment's haze is read, as the game
## left it (the live path: core/haze.gd's _process reads the viewport's camera).
##   1. ground: 2 m and 30 m up, the haze ends at R - 5 and hides THICK at its thickest;
##   2. air: 300 m up it ends at FAR x R (or short of the camera's clip) and hides THIN_AIR;
##   3. between: 120 m up both are strictly between, and from 0 to 300 m in 20 m steps the
##      end never comes in and the thickest never thickens;
##   4. from the ground, not the sea: over the highest ground found, 20 m above it, the
##      haze is the ground's (needs ground over 60 m, so that read from the sea the eye
##      would be past LOW; said if there is none);
##   5. the rule: at a view distance of 400 m the haze begins at 100 m, ends at 395 m on the
##      ground and 1200 m in the air;
##   6. the player's own camera reaches past the haze's end in the air at the default view
##      (in a window only: without one a player has no camera).
##   7. the seam (item 28): every edge of the far sheet of open country stands less above the
##      real ground than its skirt is deep, so no sea shows through where a square is built
##      next to it (--far-skirt-fault, no skirt: must FAIL).
##     ... --haze-shots   (in a window) then, as the design asks to judge it: the eye at 300 m
##      over the ring at 130 m/s, the city's anchor under it, a picture each second for
##      SHOT_SECS s, into .test/haze_shots/ ("after_NN.png"; "before_NN.png" with
##      --haze-break=flat, the haze as it was). Never committed: they are for looking at.
##      The anchor is at the eye's height, so the city takes it as in the air (it wakes
##      nothing, as the real jet does). --haze-speed=N flies at N m/s instead (the pictures
##      are then "after_N_NN.png"); each picture's line says how far ahead along the heading
##      the first square with no shell is, against the city's reach and lead at that speed.
## Ends with HAZE: PASS or HAZE: FAIL.

const Haze := preload("res://core/haze.gd")

const SHOT_FROM := Vector3(3560.0, 300.0, -700.0)   # over the ring's east side, flying north along it
const SHOT_SPEED := 130.0      # m/s: the jet's
const SHOT_SECS := 10
const NEAR := 0.5              # metres: how close an end must be to the one expected
const NEAR_THICK := 0.005
const SEAM_SAMPLES := 5        # places along each far square's edge where its step to the real ground is measured

var main: Node
var haze: Node
var cam: Camera3D
var failed: Array = []
var said := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	haze = main.haze
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:view_distance", 800.0)
	var broken := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--haze-break="):
			broken = arg.get_slice("=", 1)
	if broken == "flat":
		haze.far = 1.0
		haze.thin_air = Haze.THICK
	elif broken == "sea":
		haze.city = null
	var player_cam: Camera3D = main.local_player().cam
	cam = Camera3D.new()
	cam.far = player_cam.far if player_cam else 2500.0
	main.add_child(cam)
	cam.make_current()
	var city: Node = main.city
	var spot := Vector2(main.local_player().global_position.x, main.local_player().global_position.z)
	var r := 800.0
	var air_end := minf(r * Haze.FAR, cam.far - Haze.CLIP_ROOM)
	print("HAZE: map %s, view %.0f m, camera clip %.0f m, low %.0f high %.0f far %.1f thin air %.2f, at (%.0f, %.0f), ground %.1f m" % [main.map_id, r, cam.far, haze.low, haze.high, haze.far, haze.thin_air, spot.x, spot.y, city.height(spot.x, spot.y)])

	# 1. On the ground.
	for up in [2.0, 30.0]:
		var got: Array = await _at(spot, up)
		_verdict("ground %.0f m" % up, absf(got[0] - (r - 5.0)) < NEAR and absf(got[1] - Haze.THICK) < NEAR_THICK,
				"ends at %.1f m (want %.1f), thickest %.3f (want %.2f)" % [got[0], r - 5.0, got[1], Haze.THICK])
	# 2. In the air.
	var high: Array = await _at(spot, 300.0)
	_verdict("air 300 m", absf(high[0] - air_end) < NEAR and absf(high[1] - Haze.THIN_AIR) < NEAR_THICK,
			"ends at %.1f m (want %.1f), thickest %.3f (want %.2f)" % [high[0], air_end, high[1], Haze.THIN_AIR])
	# 3. Between, and never the wrong way.
	var mid: Array = await _at(spot, 120.0)
	_verdict("between 120 m", mid[0] > r - 5.0 + 1.0 and mid[0] < air_end - 1.0 and mid[1] < Haze.THICK - 0.01 and mid[1] > Haze.THIN_AIR + 0.01,
			"ends at %.1f m, thickest %.3f" % [mid[0], mid[1]])
	var last_end := -INF
	var last_thick := INF
	var wrong := []
	var line := []
	for i in 16:
		var got: Array = await _at(spot, i * 20.0)
		line.append("%d:%.0f/%.2f" % [i * 20, got[0], got[1]])
		if got[0] < last_end - 0.01 or got[1] > last_thick + 0.0001:
			wrong.append(i * 20)
		last_end = got[0]
		last_thick = got[1]
	_verdict("steady with height", wrong.is_empty(), "end/thickest by metres up: %s%s" % [" ".join(line), "" if wrong.is_empty() else "; wrong way at %s" % str(wrong)])
	# 4. From the ground, not the sea.
	var top := spot
	var top_h: float = city.height(spot.x, spot.y)
	for gx in range(-40, 41):
		for gz in range(-40, 41):
			var p := Vector2(gx * 150.0, gz * 150.0)
			var h: float = city.height(p.x, p.y)
			if h > top_h:
				top_h = h
				top = p
	if top_h < 60.0:
		_verdict("from the ground", true, "no ground over 60 m found (highest %.1f m at (%.0f, %.0f)): not looked at" % [top_h, top.x, top.y])
	else:
		var hill: Array = await _at(top, 20.0)
		_verdict("from the ground", absf(hill[0] - (r - 5.0)) < NEAR and absf(hill[1] - Haze.THICK) < NEAR_THICK,
				"20 m above ground %.1f m high at (%.0f, %.0f): ends at %.1f m (want %.1f), thickest %.3f" % [top_h, top.x, top.y, hill[0], r - 5.0, hill[1]])
	# 5. The view distance rule.
	Rules.set_value("base:view_distance", 400.0)
	var low4: Array = await _at(spot, 2.0)
	var high4: Array = await _at(spot, 300.0)
	var begin: float = main.env.fog_depth_begin
	_verdict("view 400 m", absf(begin - 100.0) < NEAR and absf(low4[0] - 395.0) < NEAR and absf(high4[0] - 1200.0) < NEAR,
			"begins at %.1f m (want 100), ends at %.1f m on the ground (want 395) and %.1f m in the air (want 1200)" % [begin, low4[0], high4[0]])
	Rules.set_value("base:view_distance", 800.0)
	# 6. The player's camera reaches past the haze.
	if player_cam == null:
		print("HAZE: camera reaches: not looked at (a player has a camera only in a window)")
	else:
		_verdict("camera reaches", player_cam.far >= air_end + Haze.CLIP_ROOM - 0.01,
				"the player's camera clips at %.0f m, the haze ends at %.1f m in the air" % [player_cam.far, air_end])

	# 7. Item 28: the far sheet's skirts hide the step to the real ground.
	_seam(city)

	if "--haze-shots" in OS.get_cmdline_user_args():
		await _shots(broken)
	cam.queue_free()
	print("HAZE: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## The haze's end and thickest with the eye `up` metres above the ground at a place.
func _at(p: Vector2, up: float) -> Array:
	cam.global_position = Vector3(p.x, main.city.height(p.x, p.y) + up, p.y)
	await get_tree().process_frame
	await get_tree().process_frame
	return [main.env.fog_depth_end, main.env.fog_density]


## Item 28 (Windows 56: "a thin blue line traces the stepped outline of the built squares"):
## along every edge of every square of the far sheet of open country, at SEAM_SAMPLES places,
## how far the sheet's edge (a straight line between its corners, as drawn) stands above the
## real ground there (city.height, which the built square's ground follows). Built next to it,
## that step faces a camera inside the built squares, and the sea plane showed through it. The
## far square's skirt (city.far_skirt deep) must reach below the real ground at every place.
## (A step the other way faces away from such a camera.) --far-skirt-fault builds no skirt:
## must FAIL. Where an earthwork cuts the real ground deeper than the skirt (the quarry's pit),
## the square's skirt hangs deeper (city.far_skirt_of, item 117); --far-skirt-fault=earth makes
## none deeper: must FAIL there.
func _seam(city: Node) -> void:
	if not city.has_country or not city.map.get("far_view", true):
		print("HAZE: seam: not looked at (no far sheet of open country on this map)")
		return
	var size: float = city.cell_size
	var sb: float = city.seabed
	var worst := 0.0
	var where := Vector2.ZERO
	var worst_skirt: float = city.far_skirt
	var short := -INF          # the most any step stands below its square's skirt's foot (must stay below 0)
	var short_at := Vector2.ZERO
	var edges := 0
	var stepped := 0
	for j in range(city._ext_lo.y, city._ext_hi.y + 1):
		for i in range(city._ext_lo.x, city._ext_hi.x + 1):
			var k := Vector2i(i, j)
			if city.cells.has(k):
				continue
			var h: Array = [city.corner_h.get(k, sb), city.corner_h.get(k + Vector2i(1, 0), sb), city.corner_h.get(k + Vector2i(1, 1), sb), city.corner_h.get(k + Vector2i(0, 1), sb)]
			if maxf(maxf(h[0], h[1]), maxf(h[2], h[3])) <= sb + 0.01:
				continue
			var x0 := (i - 0.5) * size
			var z0 := (j - 0.5) * size
			var c: Array = [Vector2(x0, z0), Vector2(x0 + size, z0), Vector2(x0 + size, z0 + size), Vector2(x0, z0 + size)]
			var skirt: float = city.far_skirt_of.get(k, city.far_skirt)     # (deeper where an earthwork cuts the ground: city._far_skirt_for)
			for n in 4:
				edges += 1
				var any := false
				for m in SEAM_SAMPLES:
					var t := (m + 0.5) / SEAM_SAMPLES
					var p: Vector2 = (c[n] as Vector2).lerp(c[(n + 1) % 4], t)
					var step: float = lerpf(h[n], h[(n + 1) % 4], t) - city.height(p.x, p.y)
					if step > 0.05:
						any = true
					if step > worst:
						worst = step
						where = p
						worst_skirt = skirt
					if step - skirt > short:
						short = step - skirt
						short_at = p
				if any:
					stepped += 1
	var detail := "%d far squares' edges, %d stand above the real ground somewhere; the highest by %.2f m at (%.0f, %.0f), the skirt there %.1f m deep (%.1f elsewhere; %d squares' deeper where an earthwork cuts the ground)" % [edges, stepped, worst, where.x, where.y, worst_skirt, city.far_skirt, city.far_skirt_of.size()]
	if short >= 0.0:
		detail += "; the skirt falls %.2f m short at (%.0f, %.0f)" % [short, short_at.x, short_at.y]
	_verdict("seam", short < 0.0, detail)


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("HAZE %s: %s: %s" % ["ok" if ok else "FAIL", name, detail])
	if not ok:
		failed.append(name)


## Pictures from the jet's height and speed over the ring, one a second.
func _shots(broken: String) -> void:
	var city: Node = main.city
	var dir := Vector3(0.0, 0.0, 1.0)
	var at := SHOT_FROM
	var speed := SHOT_SPEED
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--haze-speed="):
			speed = float(a.get_slice("=", 1))
	var y: float = city.height(at.x, at.z) + SHOT_FROM.y
	city.extra_anchors.clear()
	city.extra_anchors.append(Vector3(at.x, y, at.z))
	cam.global_position = Vector3(at.x, y, at.z)
	cam.look_at(cam.global_position + dir * 100.0 + Vector3(0.0, -45.0, 0.0))
	var began := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - began) < 40000 and not city._to_build.is_empty():
		await get_tree().process_frame
	for i in 30:
		await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/haze_shots"))
	var kind := "before" if broken == "flat" else "after"
	if speed != SHOT_SPEED:
		kind += "_%d" % int(speed)
	var reach: float = city.call("ahead_reach", speed) if city.has_method("ahead_reach") else float(city.shell_within)
	var lead: float = city.call("ahead_lead", speed) if city.has_method("ahead_lead") else 0.0
	var t := 0.0
	var next := 0.0
	var n := 0
	while n <= SHOT_SECS:
		var dt := get_process_delta_time()
		t += dt
		at += dir * speed * dt
		city.extra_anchors[0] = Vector3(at.x, y, at.z)
		cam.global_position = Vector3(at.x, y, at.z)
		if t >= next:
			await RenderingServer.frame_post_draw
			var path := "res://.test/haze_shots/%s_%02d.png" % [kind, n]
			get_viewport().get_texture().get_image().save_png(path)
			print("HAZE shot: %s at (%.0f, %.0f), %.0f m/s, %.0f m up, haze ends %.0f m, thickest %.2f, %d squares waiting, built ahead %.0f m (reach %.0f, lead %.0f), %.1f fps" % [path, at.x, at.z, speed, haze.lift, main.env.fog_depth_end, main.env.fog_density, city._to_build.size(), _built_ahead(city, at, dir), reach, lead, Engine.get_frames_per_second()])
			n += 1
			next += 1.0
		await get_tree().process_frame
	city.extra_anchors.clear()


## How far ahead along the heading the first square with no shell is (as tools/ahead.gd's).
func _built_ahead(city: Node, at: Vector3, dir: Vector3) -> float:
	var d := 0.0
	var far: float = city.shell_beyond + 300.0
	while d <= far:
		var k: Vector2i = city.cell_of(at + dir * d)
		if not city.in_map(k):
			return far
		if not city.is_loaded(k):
			return d
		d += 25.0
	return far
