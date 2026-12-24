extends Node
## Check, both halves: the engine's places for per-instance shader values do not run out in Oxgate.
##     -- --host --shaderplaces --map=base:region          (a guest beside it: --join=127.0.0.1 --shaderplaces --map=base:region)
## A shader with an `instance uniform` (a painted model's wall tint, a broken window, a body, the far forest) costs every
## mesh node that wears it one place in ONE buffer of the engine's, used or not: 16 values, 256 bytes. The project setting
## rendering/limits/global_shader_variables/buffer_size is that buffer in values, so it holds a sixteenth of it in nodes
## (the engine's own 65536 is 4,096). A node with no place draws with another's values, and the engine writes an error for it
## again and again. Squares taken down but kept in memory (core/city.gd, _keep) hold their places too, so the count grows with the drive.
## The renderer of a headless copy gives no places out, so this counts the nodes itself, in the tree and out of it, the way the engine
## does: at the town's middle, the campus and Main Street; after the whole town was built square by square; and again with what
## is kept let go; and between those, at every frame. Prints SHADERPLACES lines and ends SHADERPLACES: PASS, or FAIL when the most at once is over MARK of the limit,
## when places are not given back, or when a stop's squares were never built.
## Fails too when the town is not there: a square of its near a stop that does not stand, or too few places taken at the first three stops.
## Made faults, one a run (each must FAIL for its own reason): --shaderplaces-break=limit judges by the engine's own 65536 (the fault as walaby
## met it); =passing puts more than MARK of the limit up on the way to the campus and takes it down again before anything settles; =leak holds
## the squares that are let go; =missing takes the square at the stop away as it is looked at.
## --shaderplaces-probe (in a window only) asks the engine: made panes are added until it refuses one, and what it had
## left is held against the count.  --shaderplaces-quick: the three stops, no tour (enough for the made faults).
## Measurements, in a window: --shaderplaces-trip, --shaderplaces-picture=FILE (with --shaderplaces-stay: what is kept is not let go first),
## --shaderplaces-seen=FILE beside the probe (what a node with no place looks like).

const SETTING := "rendering/limits/global_shader_variables/buffer_size"
const EACH := 16                       # values a node takes (the engine's MAX_INSTANCE_UNIFORM_INDICES)
const ENGINE_OWN := 65536
const MARK := 0.6
const STOPS := [["middle", Vector2(-6200, 7700)], ["campus", Vector2(-7000, 7750)], ["main_street", Vector2(-6600, 7920)]]
const STEP := 700.0                    # the tour's stops are this far apart, under the 800 m squares are built to
const WAIT_MS := 420000
const SURE := 600.0                    # every square of the town's nearer a stop than this must stand (they are built to 800 m)
const LEAST_SQUARES := 400             # what stands at each of the three stops at the least: 472 to 474 measured...
const LEAST_PLACES := 2400             # ...and 3,064 to 3,205 places taken in the tree
const AIR := Vector3(-6200, 400, 7700)  # where --shaderplaces-seen stands its samples, clear of the town

var main: Node
var fails: Array = []
var most := 0
var most_at := ""
var faults: Array = []                 # the made faults asked for, each by its own switch
var who := "host"
var refused := 0                       # nodes the engine had no place for
var again := 0                         # ...and the times it was asked again for one of them
var excused := 0                       # refusals the probe brought about itself
var frames := 0
var _new: Array = []                   # nodes that came into the tree this frame, by id
var _holding := {}                     # nodes that hold a place, by id
var _going := ""
var _said := 0
var _squares: Array = []
var _uses := {}                        # shader id -> "" (none) or the kind's name
var _line := RegEx.create_from_string("(?m)^[ \\t]*instance[ \\t]+uniform")


class Catch extends Logger:
	var tool: Node
	func _log_error(_function: String, _file: String, _at: int, code: String, rationale: String, _notify: bool, _type: int, _trace: Array) -> void:
		if (code + rationale).contains("Too many instances using shader instance variables"):
			tool.refused += 1
		elif code.contains("instance_buffer_pos.has("):
			tool.again += 1
	func _log_message(_message: String, _error: bool) -> void:
		pass


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--shaderplaces-break="):
			faults.append(a.get_slice("=", 1))
	var catch := Catch.new()
	catch.tool = self
	OS.add_logger(catch)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	who = "host" if multiplayer.is_server() else "guest"
	var values := ENGINE_OWN if faults.has("limit") else int(ProjectSettings.get_setting(SETTING, ENGINE_OWN))
	var limit := values / EACH
	print("SHADERPLACES %s: the buffer is %d values, %d places, %.1f MB on the card; the mark is %d" % [who, values, limit, values * 16 / 1048576.0, int(limit * MARK)])
	if args.has("--shaderplaces-trip"):
		await _trip()
		OS.remove_logger(catch)
		main.quit_quietly()
		return
	var city: Node = main.city
	city.forced_budget_usec = 60000
	var first := {}
	_watch()
	for stop: Array in STOPS:
		await _stand(stop[1], str(stop[0]))
		var c := _say(str(stop[0]))
		if int(c["in_tree"]) < LEAST_PLACES or city.loaded_count() < LEAST_SQUARES:
			fails.append("%s: the town is not there: %d places taken in the tree by %d squares, at least %d and %d are wanted" % [stop[0], c["in_tree"], city.loaded_count(), LEAST_PLACES, LEAST_SQUARES])
		if first.is_empty():
			first = c
	if not args.has("--shaderplaces-quick"):
		var lots := {}                # the tour's stops: each STEP by STEP piece of the land with a square of the town's in it
		for k: Vector2i in _town():
			lots[Vector2i((Vector2(k) * float(city.cell_size) / STEP).floor())] = true
		var stops: Array = lots.keys()
		stops.sort()
		for i in stops.size():
			var at := (Vector2(stops[i]) + Vector2(0.5, 0.5)) * STEP
			await _stand(at, "tour %d" % (i + 1))
			_say("tour_%d_of_%d" % [i + 1, stops.size()])
	if not args.has("--shaderplaces-stay"):
		await _let_go(int(first["all"]))
	for a in args:
		if a.begins_with("--shaderplaces-picture="):
			await _picture(a.get_slice("=", 1))
	if args.has("--shaderplaces-probe"):
		await _probe(limit)
	if most > int(limit * MARK):
		fails.append("%d places taken at %s, over the mark %d (%.0f%% of the limit %d): raise %s, or let fewer nodes wear an instance uniform" % [most, most_at, int(limit * MARK), MARK * 100.0, limit, SETTING])
	if refused > excused:
		fails.append("the engine refused a place %d times" % (refused - excused))
	if not fails.is_empty() and values <= ENGINE_OWN:
		fails.append("the buffer is the engine's own %d values: is %s lost from project.godot?" % [values, SETTING])
	OS.remove_logger(catch)
	print("SHADERPLACES %s: the most at once %d of %d (%.0f%%), at %s, in %d frames looked at; the engine refused %d" % [who, most, limit, 100.0 * most / limit, most_at, frames, refused - excused])
	print("SHADERPLACES: %s" % ("PASS" if fails.is_empty() else "FAIL (" + "; ".join(fails) + ")"))
	var until := Time.get_ticks_msec() + 900000
	while who == "host" and not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() < until:      # (a guest counts its own squares: it is not left in the middle of them)
		await get_tree().create_timer(1.0).timeout
	main.quit_quietly()


## Back at the first stop, with every square that is only kept let go: the count must come back to what it was there.
func _let_go(first: int) -> void:
	var city: Node = main.city
	await _stand(STOPS[0][1], "middle again")
	_say("middle_again")
	var held: Array = []
	for k: Vector2i in city._kept.keys():
		var root: Node3D = city._unkeep(k)
		if faults.has("leak"):
			held.append(root)
		else:
			root.free()
	var was: float = city.stream["keep_mb"]
	city.stream["keep_mb"] = 0.0
	await get_tree().create_timer(2.0).timeout
	var after: int = _say("middle_let_go")["all"]
	city.stream["keep_mb"] = was
	if after > first * 1.1 + 50:
		fails.append("places are not given back: %d at the middle at first, %d there once what was seen since was let go" % [first, after])
	for root: Node in held:
		root.free()


## The squares round this place are wanted, and are built.
func _stand(at: Vector2, name_: String) -> void:
	var city: Node = main.city
	_going = name_
	city.extra_anchors.clear()
	city.extra_anchors.append(Vector3(at.x, city.height(at.x, at.y), at.y))
	if faults.has("passing") and name_ == "campus":      # (more than the mark while the squares change over, gone again before anything settles)
		var crowd := _made(int(int(ProjectSettings.get_setting(SETTING, ENGINE_OWN)) / EACH * MARK))
		for i in 5:
			await get_tree().process_frame
		for mi: Node in crowd:
			mi.free()
	var began := Time.get_ticks_msec()
	var empty_since := began
	while Time.get_ticks_msec() - began < WAIT_MS:
		await get_tree().process_frame
		if not city._to_build.is_empty() or not city._to_free.is_empty():
			empty_since = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - empty_since > 1200:
			if faults.has("missing"):
				city._unload(city.cell_of(Vector3(at.x, 0.0, at.y)))
			var gone: Array = _town().filter(func(k: Vector2i) -> bool: return (Vector2(k) * float(city.cell_size)).distance_to(at) < SURE and not city.is_loaded(k))
			if not gone.is_empty():
				fails.append("%s: %d of the town's squares within %.0f m do not stand, the first %s" % [name_, gone.size(), SURE, gone[0]])
			return
	fails.append("%s: %d squares never built" % [name_, city._to_build.size()])


## Oxgate's squares, from the map.
func _town() -> Array:
	if _squares.is_empty():
		for e: Dictionary in main.city.map["cells"]:
			if str(e["block"]).contains("oxgate"):
				_squares.append(Vector2i(int(e["at"][0]), int(e["at"][1])))
	return _squares


## From here on the nodes that hold a place are counted at every frame too: squares coming and squares going hold theirs together
## for a while. A node is looked at once it has been a frame in the tree, and counts until it is freed, in the tree or out of it.
func _watch() -> void:
	get_tree().node_added.connect(func(n: Node) -> void:
		if n is GeometryInstance3D:
			_new.append(n.get_instance_id()))
	get_tree().process_frame.connect(_frame)


func _frame() -> void:
	for id: int in _new:
		var g := instance_from_id(id) as GeometryInstance3D if is_instance_id_valid(id) else null
		if g != null and _kind(g) != "":
			_holding[id] = true
	_new.clear()
	for id: int in _holding.keys():
		if not is_instance_id_valid(id):
			_holding.erase(id)
	frames += 1
	if _holding.size() > most:
		most = _holding.size()
		most_at = "a frame on the way %s" % ("to " + _going if _going != "" else "")


func _say(at: String) -> Dictionary:
	_frame()
	var running := _holding.size()
	_holding.clear()                           # (counted again from nothing, by the walk below)
	var c := {"all": 0, "in_tree": 0, "kept": 0, "tinted": 0, "idle": 0, "kinds": {}}
	_count_under(get_tree().root, c, true)
	for id in Node.get_orphan_node_ids():      # (a node out of the tree keeps its place: a square kept in memory, a model held to be copied)
		var o := instance_from_id(id) as Node
		if o is GeometryInstance3D:
			_one(o, c, false)
	if c["all"] > most:
		most = c["all"]
		most_at = at
	if running < int(c["all"]) * 0.98 - 20 and _said > 0:
		fails.append("%s: the count kept frame by frame (%d) had missed some of the %d that hold a place" % [at, running, c["all"]])
	_said += 1
	var kinds: Array = c["kinds"].keys()
	kinds.sort_custom(func(a, b): return c["kinds"][a] > c["kinds"][b])
	print("SHADERPLACES %s %s: %d places, %d in the tree, %d out of it; %s; %d wear a wall tint of their own, %d painted ones have no wall that could; %d squares stand, %d kept (%.0f MB); frame by frame %d, the most so far %d" % [who, at, c["all"], c["in_tree"], c["kept"],
		", ".join(kinds.map(func(k): return "%s %d" % [k, c["kinds"][k]])), c["tinted"], c["idle"], main.city.loaded_count(), main.city._kept.size(), main.city.kept_mb, running, most])
	return c


func _count_under(n: Node, c: Dictionary, in_tree: bool) -> void:
	if n is GeometryInstance3D:
		_one(n, c, in_tree)
	for ch in n.get_children(true):
		_count_under(ch, c, in_tree)


func _one(g: GeometryInstance3D, c: Dictionary, in_tree: bool) -> void:
	var kind := _kind(g)
	if kind == "":
		return
	c["all"] += 1
	_holding[g.get_instance_id()] = true
	c["in_tree" if in_tree else "kept"] += 1
	c["kinds"][kind] = int(c["kinds"].get(kind, 0)) + 1
	var tint = g.get_instance_shader_parameter("wall_tint")
	if tint is Color and tint.a > 0.5:
		c["tinted"] += 1
	elif kind == "painted" and not _takes_tint(g):
		c["idle"] += 1


## Which shader with an instance uniform this node wears, "" for none: the materials the engine reads for it.
func _kind(g: GeometryInstance3D) -> String:
	var mats: Array = []
	if g.material_override != null:
		mats.append(g.material_override)
	elif g is MeshInstance3D:
		var mesh := (g as MeshInstance3D).mesh
		if mesh != null:
			for s in mesh.get_surface_count():
				mats.append((g as MeshInstance3D).get_active_material(s))
	elif g is MultiMeshInstance3D:
		var mm := (g as MultiMeshInstance3D).multimesh
		if mm != null and mm.mesh != null:
			for s in mm.mesh.get_surface_count():
				mats.append(mm.mesh.surface_get_material(s))
	elif g is GPUParticles3D:
		for p in (g as GPUParticles3D).draw_passes:
			var pass_mesh: Mesh = g.get_draw_pass_mesh(p)
			if pass_mesh != null:
				for s in pass_mesh.get_surface_count():
					mats.append(pass_mesh.surface_get_material(s))
	mats.append(g.material_overlay)
	for m: Material in mats:
		while m != null:
			if m is ShaderMaterial and (m as ShaderMaterial).shader != null:
				var k := _uses_places((m as ShaderMaterial).shader)
				if k != "":
					return k
			m = m.next_pass
	return ""


## Has it a surface whose role takes a wall tint at all (core/look.gd, TINTED_ROLES)?
func _takes_tint(g: GeometryInstance3D) -> bool:
	if g is MeshInstance3D and (g as MeshInstance3D).mesh != null:
		for s in (g as MeshInstance3D).mesh.get_surface_count():
			var m := (g as MeshInstance3D).get_active_material(s)
			if m is ShaderMaterial and m.get_shader_parameter("take_tint") == 1.0:
				return true
	return false


func _uses_places(s: Shader) -> String:
	var id := s.get_instance_id()
	if not _uses.has(id):
		var code := s.code
		var k := ""
		if _line.search(code) != null:
			k = "painted" if code.contains("wall_tint") else "broken_window" if code.contains("vec3 glass") else "body" if code.contains("hide_head") else "far_forest" if code.contains("corners") else "other"
		_uses[id] = k
	return _uses[id]


func _made(n: int, own: bool = true) -> Array:
	var shader := Shader.new()
	shader.code = "shader_type spatial;\n" + ("instance " if own else "") + "uniform float made = 0.0;\nvoid fragment() { ALBEDO = vec3(made); }\n"
	var mat := ShaderMaterial.new()
	mat.shader = shader
	var mesh := QuadMesh.new()
	mesh.material = mat
	var out: Array = []
	for i in n:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.position = Vector3(0, -500, 0)
		add_child(mi)
		out.append(mi)
	return out


## In a window: the player arrives west of the campus, stays 30 s, and arrives in the town's middle, with the game loading at
## its own pace. For the 30 s after: every frame's length, and how many errors of this kind fell in it. Run it with the buffer
## small and large: what differs is what the shortage costs.
func _trip() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:police", 0)
	var me: Node3D = main.local_player()
	for leg: Array in [["first", Vector2(-7048.6, 7951.3)], ["second", Vector2(-6343, 7800)]]:
		me.global_position = main.ground(Vector3(leg[1].x, 0.0, leg[1].y)) + Vector3.UP * 0.3
		var began := Time.get_ticks_usec()
		var was := began
		var errors := refused + again
		var with: Array = []           # the frames with an error in them, ms
		var without: Array = []
		var at_errors := 0.0
		while was - began < 30000000:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			var ms := (now - was) / 1000.0
			var e := refused + again - errors
			errors += e
			at_errors += e
			(with if e > 0 else without).append(ms)
			was = now
		var c := _say("trip_" + str(leg[0]))
		print("SHADERPLACES trip %s: %d frames in 30 s; with an error in them %s; without %s; %d errors (refused %d, asked again %d in all); %d places counted" % [leg[0], with.size() + without.size(), _spread(with), _spread(without), at_errors, refused, again, c["all"]])


func _spread(ms: Array) -> String:
	if ms.is_empty():
		return "none"
	ms.sort()
	var sum := 0.0
	var long := 0
	for x: float in ms:
		sum += x
		long += int(x > 50.0)
	return "%d frames, mean %.1f ms, middle %.1f, the longest %.0f, over 50 ms %d" % [ms.size(), sum / ms.size(), ms[ms.size() / 2], ms[-1], long]


## In a window: Main Street from 9 m up, looking west, and what ten seconds there cost.
func _picture(path: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var cam := Camera3D.new()
	add_child(cam)
	cam.far = 2500.0
	var from := Vector3(-6600.0, main.city.height(-6600.0, 7950.0) + 9.0, 7950.0)
	cam.look_at_from_position(from, from + Vector3(-100.0, -4.0, -12.0), Vector3.UP)
	cam.make_current()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await get_tree().create_timer(3.0).timeout
	var r0 := refused
	var a0 := again
	var f0 := Engine.get_process_frames()
	await get_tree().create_timer(10.0).timeout
	var frames := Engine.get_process_frames() - f0
	print("SHADERPLACES picture: %d frames in 10 s, %.1f ms each; in them the engine refused %d and was asked again %d times (%d and %d in all)" % [frames, 10000.0 / frames, refused - r0, again - a0, refused, again])
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)


## One of each thing whose look hangs on a value of its own: a painted wall tinted blue, a broken pane 1.5 m by 1.5 with green
## glass, and a piece of a body that is a head to be hidden (core/human_geometry.gd: a corner's UV.x over 15.5).
func _samples(x: float) -> void:
	var white := Image.create(4, 4, false, Image.FORMAT_RGB8)
	white.fill(Color.WHITE)
	var wall_mesh := QuadMesh.new()
	wall_mesh.size = Vector2(1.5, 1.5)
	wall_mesh.material = preload("res://core/look.gd").mat(Color(0.75, 0.6, 0.45), {"image": ImageTexture.create_from_image(white), "tint": true})
	var wall := MeshInstance3D.new()
	wall.mesh = wall_mesh
	wall.set_instance_shader_parameter("wall_tint", Color(0.1, 0.25, 0.8, 1.0))
	var pane := MeshInstance3D.new()
	var pane_mesh := QuadMesh.new()
	pane_mesh.size = Vector2(1.5, 1.5)
	var broken := ShaderMaterial.new()
	broken.shader = Shader.new()
	broken.shader.code = preload("res://core/look.gd").with_snap(preload("res://core/windows.gd").SHADER)
	pane_mesh.material = broken
	pane.mesh = pane_mesh
	pane.set_instance_shader_parameter("seed", 12.0)
	pane.set_instance_shader_parameter("glass", Vector3(0.1, 0.5, 0.15))
	pane.set_instance_shader_parameter("size", Vector2(1.5, 1.5))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]:
		st.set_color(Color(0.9, 0.5, 0.4))
		st.set_uv(Vector2(16.0, 1.0))
		st.set_normal(Vector3.BACK)
		st.add_vertex(Vector3(c.x, c.y, 0.0) * 0.75)
	var head := MeshInstance3D.new()
	head.mesh = st.commit()
	head.material_override = preload("res://core/human_geometry.gd").material({}, true)
	head.set_instance_shader_parameter("hide_head", true)
	var y := 2.0
	for mi: MeshInstance3D in [wall, pane, head]:
		mi.position = AIR + Vector3(x, y, 0)
		add_child(mi)
		y -= 2.0


## In a window: made panes are added a few at a time until the engine refuses one. What it had left and the count must make the limit.
func _probe(limit: int) -> void:
	if DisplayServer.get_name() == "headless":
		fails.append("--shaderplaces-probe needs a window: a headless renderer gives no places out")
		return
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	await get_tree().create_timer(3.0).timeout
	var c := _say("probe")
	var before := refused
	var fitted := 0
	get_tree().process_frame.disconnect(_frame)      # (what the probe adds itself is not the town's)
	if before == 0:
		for many in [500]:      # (what giving out places costs a frame with this many taken, against the same nodes with no such value)
			var ms := []
			for own in [false, true, false, true]:
				var t := Time.get_ticks_usec()
				var lot := _made(many, own)
				await RenderingServer.frame_post_draw
				ms.append((Time.get_ticks_usec() - t) / 1000.0)
				for mi: Node in lot:
					mi.free()
				for i in 5:
					await get_tree().process_frame
			print("SHADERPLACES probe: %d panes made in one frame, ms without a value of their own, with, without, with: %s" % [many, ms])
		_samples(-1.6)
		await get_tree().create_timer(0.5).timeout
		while fitted < limit + 64 and refused == before:
			_made(32)
			fitted += 32
			for i in 2:
				await get_tree().process_frame
	var over := refused - before
	print("SHADERPLACES probe: counted %d; the engine then took about %d more before it refused (%d refused, in steps of 32); together %d of %d" % [c["all"], fitted - over, over, int(c["all"]) + fitted - over, limit])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shaderplaces-seen=") and before == 0:
			_samples(1.6)
			var cam := Camera3D.new()
			add_child(cam)
			cam.look_at_from_position(AIR + Vector3(0, 0, 7), AIR, Vector3.UP)
			cam.fov = 60.0
			cam.make_current()
			await get_tree().create_timer(1.0).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(a.get_slice("=", 1))
			print("SHADERPLACES seen: on the left, with places: a blue-tinted wall, a broken pane of green glass, and a square that hides its head (so nothing); on the right the same three made when no place was left")
	excused = refused - before
	if before == 0 and absi(int(c["all"]) + 3 + fitted - over - limit) > limit * 0.02 + 32:
		fails.append("the count (%d) and what the engine had left (%d) do not make the limit %d" % [c["all"], fitted - over, limit])
