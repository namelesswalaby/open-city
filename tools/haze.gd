extends Node
## Check: haze by height (Ada's design, iteration 135, Part 1, 4; core/haze.gd).
##     -- --host --haze --map=base:region            (no window; under a minute)
##     ... --haze-break=flat    the haze kept as on the ground at every height: must FAIL
##     ... --haze-break=sea     the eye's height read from sea level, not the ground: must FAIL
##     ... --haze-break=under   the height from the ground under the eye alone: must FAIL (verdict 8)
##     ... --haze-break=clip    the camera's clip never moved out: must FAIL (verdict 9)
##     ... --haze-break=old     both of those, the haze as it was before them: for a picture to compare
##     ... --haze-break=stale   the moved-out clip kept as the camera's own: must FAIL (verdict 11)
##   8. flying over a hill (walaby's place, 2026-12-26): the haze is the air's, not the ground's;
##  10. the apron of coarse land meets the far ring on every side.
##   9. very high: at 1500 m the end and the camera's clip are both past all the land, the apron is built, and back on the
##      ground the camera has its own clip again.
##  11. nothing of the flight left behind: down again in steps, to another camera and back, and put down on the hill from
##      1500 m; the clip is never short of the haze's end, and on the ground the haze and each camera's own clip are back.
##     ... --haze-high     (in a window) a picture from walaby's place and one from 1500 m over it,
##      into .test/haze_shots/ ("high_<break>_N.png"), with the GPU's time for each.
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
##      A lake bank's square is read from the triangles that were built: its ground covers each half of
##      each 5 m piece once with every vertex on the real ground, and each edge's skirt is deeper than its step down
##      to the ground, or to a flat far square beside it. Must each FAIL: --haze-break=bank (a vertex
##      5 m up), =bank_skirt (an edge with no skirt), =bank_half (a skirt with half its triangles), =bank_hole (a
##      piece of ground missing), =bank_swap (that piece missing and the one beside it drawn twice), =bank_dip (a
##      narrow cut in the ground between two vertices, deeper than the skirt).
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
const HILL := Vector3(6801.0, 419.0, -7088.0)   # where the helicopter was when the map went (2026-12-26)
const HILL_LOOK := 161.0       # ...and the compass heading it was looking
const SHOT_SPEED := 130.0      # m/s: the jet's
const SHOT_SECS := 10
const NEAR := 0.5              # metres: how close an end must be to the one expected
const NEAR_THICK := 0.005
const NEAR_SLACK := 0.04      # how much more may be hidden at 800 m a step higher (the air's curve leaves about 0.03 there, more than halfway up does)
const SEAM_SAMPLES := 5        # places along each far square's edge where its step to the real ground is measured
const BANK_OFF := 0.05         # metres: how far a lake bank's drawn vertex may be from the ground under it
const BANK_STEP := 2.5         # metres between the places looked at along a bank's edges: each vertex and halfway between
const BANK_BARE := 1.0         # square metres of a bank's square that may be left undrawn, or drawn twice (rounding)

var breaking := ""             # --haze-break=
var _bank_spoilt := Vector2i.MAX      # the bank a --haze-break=bank... spoils (the first one looked at)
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
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--haze-break="):
			breaking = arg.get_slice("=", 1)
	if breaking == "flat":
		haze.as_before = true
		haze.far = 1.0
		haze.thin_air = Haze.THICK
	elif breaking == "sea":
		haze.city = null
	elif breaking == "under":
		haze.break_under = true
	elif breaking == "clip":
		haze.break_clip = true
	elif breaking == "old":
		haze.as_before = true
	var player_cam: Camera3D = main.local_player().cam
	cam = Camera3D.new()
	cam.far = player_cam.far if player_cam else 2500.0
	var own_clip := cam.far
	main.add_child(cam)
	cam.make_current()
	var city: Node = main.city
	var spot := Vector2(main.local_player().global_position.x, main.local_player().global_position.z)
	var r := 800.0
	var air_end := Haze.WHOLE
	print("HAZE: map %s, view %.0f m, camera clip %.0f m, low %.0f high %.0f whole %.0f thin air %.2f, at (%.0f, %.0f), ground %.1f m" % [main.map_id, r, cam.far, haze.low, haze.high, haze.whole, haze.thin_air, spot.x, spot.y, city.height(spot.x, spot.y)])

	# 1. On the ground.
	for up in [2.0, 30.0]:
		var got: Array = await _at(spot, up)
		_verdict("ground %.0f m" % up, absf(got[0] - (r - 5.0)) < NEAR and absf(got[1] - Haze.THICK) < NEAR_THICK,
				"ends at %.1f m (want %.1f), thickest %.3f (want %.2f)" % [got[0], r - 5.0, got[1], Haze.THICK])
	# 2. In the air.
	var high: Array = await _at(spot, 300.0)
	_verdict("air 300 m", absf(high[0] - air_end) < NEAR and absf(high[1] - Haze.THICK_HIGH) < NEAR_THICK,
			"ends at %.1f m (want %.1f), thickest %.3f (want %.2f)" % [high[0], air_end, high[1], Haze.THICK_HIGH])
	# 3. Between, and never the wrong way.
	var mid: Array = await _at(spot, 120.0)
	_verdict("between 120 m", mid[0] > r - 5.0 + 1.0 and mid[0] < air_end - 1.0 and mid[1] < Haze.THICK - 0.01 and mid[1] > Haze.THIN_AIR + 0.01,
			"ends at %.1f m, thickest %.3f" % [mid[0], mid[1]])
	var last_end := -INF
	var last_near := INF
	var wrong := []
	var line := []
	for i in 16:
		var got: Array = await _at(spot, i * 20.0)
		line.append("%d:%.0f/%.2f" % [i * 20, got[0], got[1]])
		var near := _hidden(800.0)
		if got[0] < last_end - 0.01 or near > last_near + NEAR_SLACK:
			wrong.append(i * 20)
		last_end = got[0]
		last_near = near
	_verdict("steady with height", wrong.is_empty(), "end/thickest by metres up (the end never comes in, what is hidden at 800 m never grows by more than a few hundredths): %s%s" % [" ".join(line), "" if wrong.is_empty() else "; wrong way at %s" % str(wrong)])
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
	_verdict("view 400 m", absf(begin - 100.0) < NEAR and absf(low4[0] - 395.0) < NEAR and absf(high4[0] - Haze.WHOLE) < NEAR,
			"begins at %.1f m (want 100), ends at %.1f m on the ground (want 395) and %.1f m in the air (want %.0f)" % [begin, low4[0], high4[0], Haze.WHOLE])
	Rules.set_value("base:view_distance", 800.0)
	# 8. Flying over a hill: the plain below is what is looked at.
	var hill_at := Vector2(HILL.x, HILL.z)
	var over: float = HILL.y - city.height(HILL.x, HILL.z)
	var flown: Array = await _at(hill_at, over)
	_verdict("flying over a hill", flown[0] > air_end - 1.0 and cam.far > air_end,
			"%.0f m over the ground at (%.0f, %.0f), height %.0f: ends at %.1f m (want over %.0f), thickest %.3f" % [over, HILL.x, HILL.z, HILL.y, flown[0], air_end - 1.0, flown[1]])
	# 9. Very high, and down again.
	var up15: Array = await _at(spot, 1500.0)
	var clip15 := cam.far
	await _at(spot, 2.0)
	_verdict("very high", absf(up15[0] - Haze.WHOLE) < NEAR and city.find_child("FarApron", true, false) != null and clip15 >= up15[0] + Haze.CLIP_ROOM - 0.01 and is_equal_approx(cam.far, 2500.0),
			"at 1500 m ends at %.0f m, clip %.0f m; back on the ground the clip is %.0f m" % [up15[0], clip15, cam.far])
	if "--haze-high" in OS.get_cmdline_user_args():
		await _high_shots()
	# 10. The apron meets the ring on every side: no strip of bare sea between them.
	var bare := _apron_gaps(city)
	_verdict("apron meets ring", bare.is_empty(), "no land within 50 m past the ring at: %s" % (", ".join(bare.slice(0, 6)) if not bare.is_empty() else "none"))
	# 11. Down again, another camera, and put down on the hill.
	await _recovery(spot, hill_at, r, own_clip)
	# 6. The player's camera reaches past the haze.
	if player_cam == null:
		print("HAZE: camera reaches: not looked at (a player has a camera only in a window)")
	else:
		_verdict("camera reaches", player_cam.far >= r,
				"the player's camera clips at %.0f m, past the haze's end on the ground (%.0f m)" % [player_cam.far, r - 5.0])

	# 7. Item 28: the far sheet's skirts hide the step to the real ground.
	_seam(city)

	if "--haze-shots" in OS.get_cmdline_user_args():
		await _shots(breaking)
	cam.queue_free()
	print("HAZE: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## Verdict 11: what a flight leaves behind. `own` is the camera's clip as it was before the haze saw it.
## --haze-break=stale gives the first camera the moved-out clip as its own (what a stale clip would be),
## so it stays out on the ground: all three must FAIL.
func _recovery(spot: Vector2, hill_at: Vector2, r: float, own: float) -> void:
	var first := cam
	await _at(spot, 1500.0)
	if breaking == "stale":
		first.set_meta("haze_far", first.far)      # the moved-out clip taken for the camera's own
	# Down in steps.
	var cut := []
	var got: Array = []
	for up in [1500.0, 600.0, 300.0, 200.0, 120.0, 60.0, 30.0, 2.0]:
		got = await _at(spot, up)
		if cam.far < got[0] + Haze.CLIP_ROOM - 0.01:
			cut.append("%.0f m" % up)
	_verdict("down again", cut.is_empty() and _grounded(got, r, own),
			"clip short of the haze's end at: %s; on the ground ends at %.1f m, thickest %.3f, curve %.2f, clip %.0f m (want %.0f)" % [", ".join(cut) if not cut.is_empty() else "no height", got[0], got[1], main.env.fog_depth_curve, cam.far, own])
	# Another camera taken up while the first is very high, brought down, and the first one again.
	await _at(spot, 1500.0)
	var second := Camera3D.new()
	var second_own := own - 500.0          # not the first's, so that one passed to the other shows
	second.far = second_own
	main.add_child(second)
	second.make_current()
	cam = second
	var up2: Array = await _at(spot, 1500.0)
	var clip_up := second.far
	var down2: Array = await _at(spot, 2.0)
	var second_ok := _grounded(down2, r, second_own)
	var clip_down := second.far
	first.make_current()
	cam = first
	var back: Array = await _at(spot, 2.0)
	second.queue_free()
	_verdict("camera change", absf(up2[0] - Haze.WHOLE) < NEAR and clip_up >= up2[0] + Haze.CLIP_ROOM - 0.01 and second_ok and _grounded(back, r, own),
			"second camera at 1500 m ends at %.0f m, clip %.0f m; on the ground clip %.0f m (want %.0f); first camera back: ends at %.1f m, clip %.0f m (want %.0f)" % [up2[0], clip_up, clip_down, second_own, back[0], first.far, own])
	# Put down on the hill from very high, in one move.
	await _at(spot, 1500.0)
	var landed: Array = await _at(hill_at, 2.0)
	_verdict("put down on the hill", _grounded(landed, r, own),
			"ends at %.1f m (want %.1f), thickest %.3f, curve %.2f, clip %.0f m (want %.0f)" % [landed[0], r - 5.0, landed[1], main.env.fog_depth_curve, cam.far, own])
	if breaking == "stale":
		first.set_meta("haze_far", own)
		first.far = own


## Are the haze and the current camera's clip the ground's again?
func _grounded(got: Array, r: float, own: float) -> bool:
	return absf(got[0] - (r - 5.0)) < NEAR and absf(got[1] - Haze.THICK) < NEAR_THICK \
			and is_equal_approx(main.env.fog_depth_curve, Haze.CURVE) and is_equal_approx(cam.far, own)


func _high_shots() -> void:
	var rid := main.get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/haze_shots"))
	var n := 0
	for y in [HILL.y, 1500.0]:
		var eye := Vector3(HILL.x, y, HILL.z)
		cam.global_position = eye
		cam.look_at(eye + Vector3(sin(deg_to_rad(HILL_LOOK)), -0.22, -cos(deg_to_rad(HILL_LOOK))))
		for i in 600:
			await get_tree().process_frame
		var gpu := 0.0
		for i in 120:
			await get_tree().process_frame
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		await RenderingServer.frame_post_draw
		var path := "res://.test/haze_shots/high_%s_%d.png" % [breaking if breaking != "" else "fixed", n]
		main.get_viewport().get_texture().get_image().save_png(path)
		print("HAZE: picture %s: height %.0f, ends at %.0f m, clip %.0f m, gpu %.2f ms" % [path, y, main.env.fog_depth_end, cam.far, gpu / 120.0])
		n += 1


## Places 50 m past the far ring's edge, along all four sides, that no triangle of the apron covers.
func _apron_gaps(city: Node) -> Array:
	var apron: MeshInstance3D = city.find_child("FarApron", true, false)
	if apron == null:
		return ["no apron"]
	var arrays: Array = apron.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var ring := int(city.map.get("far_ring", 30))
	var cs: float = city.cell_size
	var lo := (Vector2(city._ext_lo - Vector2i(ring, ring)) - Vector2(0.5, 0.5)) * cs
	var hi := (Vector2(city._ext_hi + Vector2i(ring + 1, ring + 1)) - Vector2(0.5, 0.5)) * cs
	var spots: Array = []
	for i in 9:
		var f := (i + 0.5) / 9.0
		spots.append_array([Vector2(lo.x - 50.0, lerpf(lo.y, hi.y, f)), Vector2(hi.x + 50.0, lerpf(lo.y, hi.y, f)),
			Vector2(lerpf(lo.x, hi.x, f), lo.y - 50.0), Vector2(lerpf(lo.x, hi.x, f), hi.y + 50.0)])
	var bare: Array = []
	for q: Vector2 in spots:
		var found := false
		for t in range(0, ix.size(), 3):
			var a := Vector2(v[ix[t]].x, v[ix[t]].z)
			var b := Vector2(v[ix[t + 1]].x, v[ix[t + 1]].z)
			var c := Vector2(v[ix[t + 2]].x, v[ix[t + 2]].z)
			if absf((b - a).cross(c - a)) > 1.0 and Geometry2D.point_is_inside_triangle(q, a, b, c):
				found = true
				break
		if not found:
			bare.append("(%.0f, %.0f)" % [q.x, q.y])
	return bare


## How much the haze hides at a distance, as the Environment stands.
func _hidden(d: float) -> float:
	return main.env.fog_density * pow(smoothstep(main.env.fog_depth_begin, main.env.fog_depth_end, d), main.env.fog_depth_curve)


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
	var banks := 0             # squares drawn as their banks are (item 685)
	var bare := 0.0            # the most of a bank's square that is not drawn, or drawn twice
	var bare_at := Vector2i.ZERO
	var off := 0.0             # the most a bank's drawn vertex is from the ground under it
	var off_at := Vector2.ZERO
	var tiles := {}            # Vector2i bank square -> its triangles as built (_bank_tiles)
	_bank_tiles(city, tiles)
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
			if city._lake_banks.has(k):          # drawn as its banks are, not as four corners: read from what was built
				banks += 1
				edges += 4
				var b := _bank(city, k, tiles)
				stepped += int(b["stepped"])
				if float(b["bare"]) > bare:
					bare = b["bare"]
					bare_at = k
				if float(b["off"]) > off:
					off = b["off"]
					off_at = b["off_at"]
				if float(b["step"]) > worst:
					worst = b["step"]
					where = b["where"]
					worst_skirt = b["skirt"]
				if float(b["short"]) > short:
					short = b["short"]
					short_at = b["short_at"]
				continue
			var skirt: float = city.far_skirt_of.get(k, city.far_skirt)     # (deeper where an earthwork cuts the ground: city._far_skirt_for)
			for n in 4:
				edges += 1
				var any := false
				for m in SEAM_SAMPLES:
					var t := (m + 0.5) / SEAM_SAMPLES
					var p: Vector2 = (c[n] as Vector2).lerp(c[(n + 1) % 4], t)
					var top: float = lerpf(h[n], h[(n + 1) % 4], t)
					if city.far_cut.has(k):      # drawn from the real ground on a lattice (city._far_cut): its edge is that lattice's
						var along: float = t * city.cell_size / city.FAR_CUT_STEP
						var q0: Vector2 = (c[n] as Vector2).lerp(c[(n + 1) % 4], floorf(along) * city.FAR_CUT_STEP / city.cell_size)
						var q1: Vector2 = (c[n] as Vector2).lerp(c[(n + 1) % 4], minf(floorf(along) + 1.0, city.cell_size / city.FAR_CUT_STEP) * city.FAR_CUT_STEP / city.cell_size)
						top = lerpf(city.height(q0.x, q0.y), city.height(q1.x, q1.y), along - floorf(along))
					var step: float = top - city.height(p.x, p.y)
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
	detail += "; %d squares drawn as their banks, no vertex more than %.2f m off the ground" % [banks, off]
	if short >= 0.0:
		detail += "; the skirt falls %.2f m short at (%.0f, %.0f)" % [short, short_at.x, short_at.y]
	if off > BANK_OFF:
		detail += "; a bank's vertex is %.2f m off the ground at (%.0f, %.0f)" % [off, off_at.x, off_at.y]
	if bare > BANK_BARE:
		detail += "; %.1f m2 of bank %s is not drawn, or drawn twice" % [bare, bare_at]
	_verdict("seam", short < 0.0 and off <= BANK_OFF and bare <= BANK_BARE, detail)


## The triangles of every lake bank's square, three corners after another, out of the far sheet's own meshes
## (each vertex's UV is its square's middle). The --haze-break=bank... faults spoil the first bank's
## triangles here, as they are read: bank lifts a vertex inside it 5 m, bank_skirt takes one edge's skirt out,
## bank_half the lower triangle of each piece of it, bank_hole one 5 m piece of its ground,
## bank_swap the same piece with the one beside it drawn twice.
func _bank_tiles(city: Node, tiles: Dictionary) -> void:
	var size: float = city.cell_size
	for piece in city.get_node("FarCountry").get_children():
		var words := str(piece.name).split("_")
		if words.size() != 3 or words[0] != "Far" or not piece is MeshInstance3D:
			continue
		var from := Vector2i(int(words[1]), int(words[2]))
		var some := false
		for j in city.FAR_COUNTRY_TILE:
			for i in city.FAR_COUNTRY_TILE:
				some = some or city._lake_banks.has(from + Vector2i(i, j))
		if not some:
			continue
		var arrays: Array = (piece as MeshInstance3D).mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for t in range(0, indices.size(), 3):
			var k := Vector2i((uvs[indices[t]] / size).round())
			if not city._lake_banks.has(k):
				continue
			var tri := [verts[indices[t]], verts[indices[t + 1]], verts[indices[t + 2]]]
			if breaking.begins_with("bank") and (_bank_spoilt == Vector2i.MAX or _bank_spoilt == k):
				_bank_spoilt = k
				var mid := Vector2(k) * size
				var inside := false
				var north := true          # all of it on the square's north edge
				var close := true          # all of it within 5 m of the middle
				var next := true           # all of it in the 5 m piece beside that one
				for n in 3:
					var q := Vector2(tri[n].x, tri[n].z) - mid
					inside = inside or q.length() < 0.01
					north = north and absf(q.y + size * 0.5) < 0.01
					close = close and q.x > -0.01 and q.y > -0.01 and q.length() < 7.2
					next = next and q.x > 4.99 and q.x < 10.01 and q.y > -0.01 and q.y < 5.01
					if breaking == "bank" and q.length() < 0.01:
						tri[n].y += 5.0
				var low := 0              # how many of a skirt's triangle's corners are its foot
				for v: Vector3 in tri:
					low += int(v.y < city.height(v.x, v.z) - 1.0)
				if north and (breaking == "bank_skirt" or (breaking == "bank_half" and low == 2)) or (breaking in ["bank_hole", "bank_swap"] and inside and close):
					continue
				if breaking == "bank_swap" and next:
					tiles.get_or_add(k, PackedVector3Array()).append_array(PackedVector3Array(tri))
			if not tiles.has(k):
				tiles[k] = PackedVector3Array()
			tiles[k].append_array(PackedVector3Array(tri))


## One bank's square as its triangles draw it. Its ground must cover each half of each 5 m piece once, every vertex of it on the
## real ground. Each edge is looked at every BANK_STEP m: how high it stands above the ground there, or above
## the straight edge of a far square beside it if that is lower, against how deep its skirt hangs: from the
## edge as drawn down to the foot, the shallower of a piece's two ends, and none at all unless the piece
## is whole, both faces of it. --haze-break=bank_dip makes a cut in the ground narrower than
## the drawing's pieces, between two vertices.
func _bank(city: Node, k: Vector2i, tiles: Dictionary) -> Dictionary:
	var size: float = city.cell_size
	var sb: float = city.seabed
	var out := {"stepped": 0, "off": 0.0, "off_at": Vector2.ZERO, "step": -INF, "where": Vector2.ZERO, "skirt": 0.0, "short": -INF, "short_at": Vector2.ZERO, "bare": 0.0}
	var lo := (Vector2(k) - Vector2.ONE * 0.5) * size
	var tris: PackedVector3Array = tiles.get(k, PackedVector3Array())
	var seen := {}
	var tops: Array = [{}, {}, {}, {}]           # each edge: metres along it -> the ground's height as drawn
	var hangs: Array = [{}, {}, {}, {}]          # each edge: where a piece of skirt begins -> [its area, its top and foot at that end, its top and foot at the other]
	var covered := {}            # each half of each 5 m piece (core/city.gd _far_bank) -> the square metres drawn on it
	var piece := size / 20.0
	for t in range(0, tris.size(), 3):
		var a := tris[t]
		var b := tris[t + 1]
		var c := tris[t + 2]
		var plan := ((b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x)) * 0.5      # (below nothing: it faces down, and is not seen from above)
		if absf(plan) > 0.01:
			var mid := Vector2((a.x + b.x + c.x) / 3.0, (a.z + b.z + c.z) / 3.0) - lo
			var half := Vector3i(floori(mid.x / piece), floori(mid.y / piece), int(fposmod(mid.x, piece) > fposmod(mid.y, piece)))
			covered[half] = float(covered.get(half, 0.0)) + plan
			for v: Vector3 in [a, b, c]:
				if seen.has(v):
					continue
				seen[v] = true
				var q := Vector2(v.x, v.z)
				var off := absf(v.y - city.height(q.x, q.y))
				if off > float(out["off"]):
					out["off"] = off
					out["off_at"] = q
				for n in 4:
					if absf(q[1 - n % 2] - _bank_line(lo, size, n)) < 0.01:
						tops[n][snappedf(q[n % 2] - lo[n % 2], 0.01)] = v.y
			continue
		for n in 4:
			var line := _bank_line(lo, size, n)
			var on := true
			for v: Vector3 in [a, b, c]:
				on = on and absf(Vector2(v.x, v.z)[1 - n % 2] - line) < 0.01
			if not on:
				continue
			var u := [a, b, c].map(func(v: Vector3): return Vector2(v.x, v.z)[n % 2] - lo[n % 2])
			var at := snappedf(float(u.min()), 0.01)
			if not hangs[n].has(at):
				hangs[n][at] = [0.0, -INF, INF, -INF, INF]
			var hang: Array = hangs[n][at]
			hang[0] += (b - a).cross(c - a).length() * 0.5
			for m in 3:
				var end := 1 if u[m] < at + 0.01 else 3
				hang[end] = maxf(hang[end], [a, b, c][m].y)
				hang[end + 1] = minf(hang[end + 1], [a, b, c][m].y)
	# (Added up over the whole square, a piece left out was hidden by one drawn twice: Codex, 2026-12-23.)
	for i in 20:
		for j in 20:
			for m in 2:
				var h := Vector3i(i, j, m)
				var wrong := absf(float(covered.get(h, 0.0)) - piece * piece * 0.5)
				covered.erase(h)
				if wrong > 0.1:         # (corners are kept to about a millimetre: a hundredth of a square metre here)
					out["bare"] += wrong
	for h in covered:                   # drawn outside the square
		out["bare"] += absf(covered[h])
	for n in 4:
		var places: Array = tops[n].keys()
		places.sort()
		if places.size() < 2 or places[0] > 0.01 or places[-1] < size - 0.01:
			out["bare"] = size * size
			continue
		var beside := k + [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)][n] as Vector2i
		var c0 := k + [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(0, 0)][n] as Vector2i      # the edge's two corners, as `places` runs
		var h0: float = city.corner_h.get(c0, sb)
		var h1: float = city.corner_h.get(c0 + (Vector2i(1, 0) if n % 2 == 0 else Vector2i(0, 1)), sb)
		var high := sb             # (a far square is drawn if any of its corners is above the seabed)
		for q in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			high = maxf(high, city.corner_h.get(beside + q, sb))
		var flat: bool = not city.cells.has(beside) and not city._lake_banks.has(beside) and high > sb + 0.01
		var any := false
		var i := 0
		for m in int(size / BANK_STEP) + 1:
			var at := m * BANK_STEP
			while i < places.size() - 2 and places[i + 1] <= at:
				i += 1
			var p := lo
			p[1 - n % 2] = _bank_line(lo, size, n)
			p[n % 2] += at
			var drawn := lerpf(tops[n][places[i]], tops[n][places[i + 1]], (at - places[i]) / (places[i + 1] - places[i]))
			var ground: float = city.height(p.x, p.y)
			if breaking == "bank_dip" and _bank_spoilt == k and n == 0 and is_equal_approx(at, size * 0.5 + BANK_STEP):
				ground -= 20.0
			var skirt := 0.0
			if hangs[n].has(places[i]):
				var hang: Array = hangs[n][places[i]]
				var d0: float = tops[n][places[i]] - hang[2]
				var d1: float = tops[n][places[i + 1]] - hang[4]
				var whole: float = (d0 + d1) * (places[i + 1] - places[i])      # both faces
				if absf(hang[1] - tops[n][places[i]]) < 0.01 and absf(hang[3] - tops[n][places[i + 1]]) < 0.01 and absf(float(hang[0]) - whole) < 0.1:
					skirt = maxf(0.0, minf(d0, d1))
			var step := drawn - ground
			any = any or step > 0.05
			if flat:
				step = maxf(step, drawn - lerpf(h0, h1, at / size))
			if step > float(out["step"]):
				out["step"] = step
				out["where"] = p
				out["skirt"] = skirt
			if step - skirt > float(out["short"]):
				out["short"] = step - skirt
				out["short_at"] = p
		out["stepped"] += int(any)
	return out


## Where edge n of a square lies: its z for the north and south edges (0 and 2), its x for the east and west.
func _bank_line(lo: Vector2, size: float, n: int) -> float:
	return lo[1 - n % 2] + (size if n == 1 or n == 2 else 0.0)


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
