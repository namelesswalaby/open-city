extends Node
## Check (item 266; walaby, 2026-12-08, in the helicopter: "I was just flying over the highway and
## cars disappeared as I got closer to them"): far stand-in cars (core/far_crowd.gd) seen from the air.
##     -- --host --map=base:region --farsky                (needs no window; about a minute)
##     -- --host --map=base:region --farsky --farsky-old   the break: the far crowd as before (must FAIL)
##     guest:  host  -- --host --map=base:region --farsky=host   and   -- --join=127.0.0.1 --map=base:region --farsky
##             (the guest hovers and judges what it sees; the host stands far off and waits)
## The player hovers over the east-west motorway at 30, 60 and 100 m. Every LOOK seconds the far
## crowd is worked out as the game draws it (census, with every player as an anchor), and for each far
## car how much of it the shader draws (its near fade, the camera's height, a real car beside it).
## Printed for each height: far cars drawn, those inside CAR_FROM, those of them on the motorway, and
## the real vehicles inside CAR_FROM and on the motorway. Verdicts, at each height:
##   gone:   no far car within VIEW_NEAR of the player goes from drawn half or more to less (or out)
##           with no real vehicle within HANDED of where it was (it would simply blink out);
##   filled: the motorway inside CAR_FROM carries at least FILL_LEAST cars on average, far or real.
## Item 291 (walaby, 2026-12-08: "when airborne some cars appear as a series of dots and cars are still
## disappearing while in view"). The camera rides CAM_BACK behind and CAM_UP above the player, looks
## CAM_DOWN degrees down, and turns right round once in each WATCH, on a 21:9 screen at FOV degrees; the
## player shares it (core/player.gd view_*: a guest's reaches the host) and the far crowd is given it.
##   cone (first): core/view_cone.gd agrees with the engine's own camera (Camera3D in a SubViewport of
##           that shape: is_position_in_frustum) on CONE_POINTS points, at 16:9, 21:9 and 4:3;
## and at each height:
##   real:   no real vehicle on screen at one look is gone at the next (taken away in plain view);
##   added:  no real vehicle appears on screen within ADDED_NEAR unless it is a far car's twin;
##   dither: no far car is drawn partly (the shader's fades all off for cars, none faded by a real one).
## The break: --view-old (the body's facing, 65 degrees, the dither and the fades) must FAIL.

const HEIGHTS := [30.0, 60.0, 100.0]
const AT_X := -3000.0        # where on the east-west motorway to hover
const SETTLE := 8.0          # seconds at a height before judging (the traffic fills in)
const WATCH := 10.0          # seconds judged at each height
const LOOK := 0.1
const CAM_UP := 4.0          # the camera over the player (the helicopter's camera rides above and behind)
const VIEW_NEAR := 270.0     # far cars judged within this of the player (past it, the far edge at CAR_TO is another matter)
const HANDED := 25.0         # a real vehicle this near a far car's last place: it was handed over, not lost
const ON_ROAD := 22.0        # metres from the motorway's middle that count as on it
const FILL_LEAST := 3.0
const ViewCone := preload("res://core/view_cone.gd")
const FOV := 70.0
const ASPECT := 21.0 / 9.0
const CAM_BACK := 9.0
const CAM_DOWN := 25.0
const CONE_POINTS := 4000
const ADDED_NEAR := 300.0

var main: Node
var city: Node
var far: Node
var me: Node3D
var tag := "FARSKY"
var failed: Array = []
var line: PackedVector3Array = PackedVector3Array()


func run(m: Node) -> void:
	main = m
	var guest := not multiplayer.is_server()
	tag = "FARSKY_GUEST" if guest else "FARSKY"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	far = main.far_crowd
	me = main.local_player()
	me.set_physics_process(false)
	me.set_process(false)            # (its own camera would share itself over the one set here)
	if not guest:
		Rules.set_value("base:pedestrians", 0)
		Rules.set_value("base:police", 0)
		if OS.get_cmdline_user_args().has("--farsky=host"):
			await _host_for_guest()
			return
	line = _motorway()
	if line.size() < 2:
		print("%s: FAIL (no east_west motorway on this map: run with --map=base:region)" % tag)
		main.quit_quietly()
		return
	var at := _nearest_on_line(Vector3(AT_X, 0.0, 0.0))
	print("%s hovering over the motorway at (%.0f, %.0f)%s" % [tag, at.x, at.z, " (--farsky-old: the far crowd as before item 266)" if far.sky_old else ""])
	await _cone()
	for up: float in HEIGHTS:
		await _height(at, up)
	print("%s: %s" % [tag, "PASS (%d verdicts)" % (HEIGHTS.size() * 5 + 1) if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), ", ".join(failed)]])
	await get_tree().create_timer(0.3).timeout
	main.quit_quietly()


func _host_for_guest() -> void:
	var waited := 0.0
	var park: Vector3 = main.ground(Vector3(3000.0, 0.0, -6000.0)) + Vector3.UP
	while main.players.get_child_count() < 2 and waited < 60.0:
		me.global_position = park
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	var joined: bool = main.players.get_child_count() >= 2
	print("%s host: a guest %s" % [tag, "joined" if joined else "never came"])
	while main.players.get_child_count() >= 2 and waited < 200.0:
		me.global_position = park
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	print("%s host: %s" % [tag, "done (the guest judges)" if joined and waited < 200.0 else "FAIL (no guest, or it never left)"])
	main.quit_quietly()


func _height(at: Vector3, up: float) -> void:
	var clock := 0.0
	var prev: Dictionary = {}          # far car -> [share drawn, place]
	var vanished: Array = []           # [metres from the player, share before]
	var handed := 0
	var looks := 0
	var sums := {"far": 0.0, "inner": 0.0, "inner_road": 0.0, "real": 0.0, "real_road": 0.0, "faded": 0.0}
	var seen_before: Dictionary = {}   # real vehicle -> its place, on screen at the last look
	var known: Dictionary = {}         # real vehicles there at the last look
	var lost_seen: Array = []          # [metres from the camera] of real vehicles gone while on screen
	var added_seen: Array = []         # [metres] of real vehicles new on screen that were not twins
	var twins_new := 0
	var dithered := 0
	while clock < SETTLE + WATCH:
		me.global_position = main.ground(at) + Vector3.UP * up
		me.velocity = Vector3.ZERO
		# The camera: turning right round once in WATCH (from the start of SETTLE, so it moves throughout).
		var yaw := TAU * clock / WATCH
		var flat_dir := Vector3(sin(yaw), 0.0, cos(yaw))
		var look_dir := (flat_dir * cos(deg_to_rad(CAM_DOWN)) + Vector3.DOWN * sin(deg_to_rad(CAM_DOWN))).normalized()
		me.view_at = me.global_position + Vector3.UP * CAM_UP - flat_dir * CAM_BACK
		me.view_dir = look_dir
		me.view_lens = Vector2(FOV, ASPECT)
		far.view = [me.view_at, look_dir, FOV, ASPECT]
		await get_tree().create_timer(LOOK).timeout
		clock += LOOK
		var cam_at: Vector3 = me.view_at
		var on_screen: Dictionary = {}
		var now_known: Dictionary = {}
		for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
			if v.is_queued_for_deletion():
				continue
			now_known[v] = true
			if ViewCone.sees(cam_at, look_dir, FOV, ASPECT, v.global_position + Vector3.UP * 0.8, 0.0):
				on_screen[v] = [v.global_position, str(v.get("def_id")), str(v.get("far_id"))]
				if clock >= SETTLE and not known.is_empty() and not known.has(v) and v.global_position.distance_to(cam_at) < ADDED_NEAR:
					if str(v.get("far_id")) != "":
						twins_new += 1
					else:
						added_seen.append(v.global_position.distance_to(cam_at))
		if clock >= SETTLE:
			for v in seen_before:
				# (on screen at the last look, and still on it as the camera stood when it went: the camera turns)
				if (not is_instance_valid(v) or not now_known.has(v)) and ViewCone.sees(cam_at, look_dir, FOV, ASPECT, seen_before[v][0] + Vector3.UP * 0.8, 0.0):
					lost_seen.append("%.0f %s%s (%s)" % [(seen_before[v][0] as Vector3).distance_to(cam_at), seen_before[v][1], " twin" if seen_before[v][2] != "" else "", _why_gone(seen_before[v][0])])
		seen_before = on_screen
		known = now_known
		if clock < SETTLE:
			continue
		looks += 1
		var eye: Vector3 = cam_at
		var anchors: Array = []
		for p in main.players.get_children():
			anchors.append(p.global_position)
		var real: Array = []
		for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
			if not v.is_queued_for_deletion():
				real.append(v.global_position)
		far.census(eye, main.radio.now(), anchors)
		var now: Dictionary = {}
		for s: Array in far.sky_lines:
			var p: Vector3 = s[2]
			var flat := Vector2(p.x - eye.x, p.z - eye.z).length()
			var share := _share(flat, eye.y - p.y, int(s[1]))
			now[s[0]] = [share, p]
			if share > 0.0 and share < 1.0:
				dithered += 1
			sums["far"] += 1
			if flat < far.CAR_FROM:
				sums["inner"] += 1
				sums["faded"] += 1 if int(s[1]) > 0 else 0
				if _off_line(p) < ON_ROAD:
					sums["inner_road"] += 1
		for r: Vector3 in real:
			if Vector2(r.x - at.x, r.z - at.z).length() < far.CAR_FROM:
				sums["real"] += 1
				if _off_line(r) < ON_ROAD:
					sums["real_road"] += 1
		for id in prev:
			var was: float = prev[id][0]
			var p: Vector3 = prev[id][1]
			var still: float = now[id][0] if now.has(id) else 0.0
			if was < 0.5 or still >= 0.5 or Vector2(p.x - eye.x, p.z - eye.z).length() > VIEW_NEAR:
				continue
			var near_real := real.any(func(r: Vector3): return r.distance_to(p) < HANDED)
			if near_real:
				handed += 1
			else:
				vanished.append([Vector2(p.x - eye.x, p.z - eye.z).length(), was])
		prev = now
	var n := maxf(1.0, looks)
	print("%s %.0f m up, on average a look (%d looks): %.1f far cars drawn, %.1f inside %.0f m (%.1f of them faded by a real car beside them), %.1f of those on the motorway; real vehicles inside %.0f m %.1f, on the motorway %.1f" % [
		tag, up, looks, sums["far"] / n, sums["inner"] / n, far.CAR_FROM, sums["faded"] / n, sums["inner_road"] / n, far.CAR_FROM, sums["real"] / n, sums["real_road"] / n])
	vanished.sort_custom(func(a, b): return a[0] < b[0])
	_verdict("gone %.0f m" % up, vanished.is_empty() and looks > 20,
		"%d far cars went out of sight with no real vehicle within %.0f m (metres from the player / share drawn before: %s), %d faded out beside a real one" % [
		vanished.size(), HANDED, " ".join(vanished.slice(0, 12).map(func(v): return "%.0f/%.1f" % [v[0], v[1]])), handed])
	added_seen.sort()
	_verdict("real %.0f m" % up, lost_seen.is_empty() and looks > 20, "%d real vehicles taken away while on the %.0f-degree %s screen (metres from the camera: %s)" % [
		lost_seen.size(), FOV, "21:9", ", ".join(lost_seen.slice(0, 12))])
	_verdict("added %.0f m" % up, added_seen.is_empty(), "%d real vehicles appeared on screen within %.0f m that were not far cars handed over (metres: %s); %d were twins of far cars" % [
		added_seen.size(), ADDED_NEAR, " ".join(added_seen.slice(0, 12).map(func(d): return "%.0f" % d)), twins_new])
	_verdict("dither %.0f m" % up, dithered == 0, "%d far car looks drawn partly (dithered)" % dithered)
	var filled: float = (sums["inner_road"] + sums["real_road"]) / n
	_verdict("filled %.0f m" % up, filled >= FILL_LEAST, "%.1f cars on the motorway inside %.0f m on average, far or real (at least %.1f)" % [filled, far.CAR_FROM, FILL_LEAST])


## How much of a far car the shader draws (core/far_crowd.gd's SHADER, worked out the same way).
## (Item 291: read from the cars' material itself, so a fade left on shows.)
func _share(flat: float, high: float, gone: int) -> float:
	var mat: ShaderMaterial = far._mats[1]
	var near_from := float(mat.get_shader_parameter("near_from") if mat.get_shader_parameter("near_from") != null else 0.0)
	var near_band := float(mat.get_shader_parameter("near_band") if mat.get_shader_parameter("near_band") != null else 0.0)
	var sky_from := float(mat.get_shader_parameter("sky_from") if mat.get_shader_parameter("sky_from") != null else 0.0)
	var sky_band := float(mat.get_shader_parameter("sky_band") if mat.get_shader_parameter("sky_band") != null else 0.0)
	var a := clampf((flat - near_from) / near_band, 0.0, 1.0) if near_band > 0.0 else 1.0
	if sky_band > 0.0:
		a = lerpf(a, 1.0, clampf((high - sky_from) / sky_band, 0.0, 1.0))
	return a * (1.0 - gone / 15.0)


## Item 291: core/view_cone.gd against the engine's own camera, on screens of three shapes.
func _cone() -> void:
	var bad: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 291
	for shape: Vector2i in [Vector2i(1920, 1080), Vector2i(2560, 1080), Vector2i(1600, 1200)]:
		var vp := SubViewport.new()
		vp.size = shape
		vp.disable_3d = false
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(vp)
		var cam := Camera3D.new()
		cam.fov = FOV
		vp.add_child(cam)
		cam.global_transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(-CAM_DOWN), 0.7, 0.0)), Vector3(10, 40, -5))
		await get_tree().process_frame
		var aspect := 16.0 / 9.0 if OS.get_cmdline_user_args().has("--farsky-break=aspect") else float(shape.x) / shape.y      # (the break: every screen taken for 16:9)
		var wrong := 0
		var inside := 0
		for i in CONE_POINTS:
			var p := cam.global_position + Vector3(rng.randf_range(-300, 300), rng.randf_range(-120, 60), rng.randf_range(-300, 300))
			var engine := cam.is_position_in_frustum(p) and (p - cam.global_position).dot(-cam.global_basis.z) > cam.near
			var ours := ViewCone.sees(cam.global_position, -cam.global_basis.z, FOV, aspect, p, 0.0)
			if engine:
				inside += 1
			if engine != ours:
				wrong += 1
		print("%s cone %dx%d: %d of %d points on screen by the engine's camera, %d judged otherwise (horizontal field %.1f degrees)" % [tag, shape.x, shape.y, inside, CONE_POINTS, wrong, ViewCone.fov_h(FOV, aspect)])
		if wrong > CONE_POINTS / 200 or inside < CONE_POINTS / 50:
			bad.append("%dx%d" % [shape.x, shape.y])
		vp.queue_free()
	_verdict("cone", bad.is_empty(), "the view test against the engine's camera; wrong on: %s" % (", ".join(bad) if not bad.is_empty() else "none"))


func _motorway() -> PackedVector3Array:
	var out := PackedVector3Array()
	for w in city.ways.list:
		if str(w["name"]) == "east_west":
			for k in w["keys"]:
				var p: Vector3 = city.ways.pos(k)
				out.append(Vector3(p.x, 0.0, p.z))
	return out


func _nearest_on_line(p: Vector3) -> Vector3:
	var best := line[0]
	for i in line.size() - 1:
		var q := Geometry3D.get_closest_point_to_segment(Vector3(p.x, 0, p.z), line[i], line[i + 1])
		if q.distance_to(Vector3(p.x, 0, p.z)) < best.distance_to(Vector3(p.x, 0, p.z)):
			best = q
	return best


func _off_line(p: Vector3) -> float:
	var flat := Vector3(p.x, 0.0, p.z)
	return flat.distance_to(_nearest_on_line(flat))


func _verdict(name: String, ok: bool, said: String) -> void:
	print("%s %s: %s (%s)" % [tag, name, "ok" if ok else "FAILED", said])
	if not ok:
		failed.append(name)


## Item 291: why the traffic took a vehicle away near `at` (the host's ambient.gd gone_log), or "?".
func _why_gone(at: Vector3) -> String:
	var amb := _ambient()
	if amb == null or amb.get("gone_log") == null:
		return "?"
	var why := "?"
	var best := 40.0
	for g: Array in amb.gone_log:
		var d := (g[0] as Vector3).distance_to(at)
		if d < best:
			best = d
			why = str(g[1])
	return why


func _ambient() -> Node:
	for n in Hooks.get_children():
		if n.get_script() and str(n.get_script().resource_path).ends_with("ambient.gd"):
			return n
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() and str(n.get_script().resource_path).ends_with("scripts/ambient.gd"):
			return n
	return null

