extends Node
## Development tool: the game's effects close and far (pool P85):
##     godot --headless --path . -- --host --fxlook --port=24601
## Fire (a car alight), smoke (a damaged car's), sparks (a grenade's burst), blood (a part torn
## open), spray (a splash in water) and dust (a round landing), each set off on a stage of its own.
## Headless it checks what each is drawn with: smoke, blood, spray and dust are lit by the scene
## (not drawn unshaded, which glows at full colour in the dark), and smoke fades out instead of
## vanishing at full size.
## Windowed it also photographs each at 2 m, 20 m and 100 m, by day and at night, into
## .test/fxlook/, and times the GPU's frame with each one going against the empty stage
## (FXLOOK cost lines). The last line is FXLOOK: PASS or FXLOOK: FAIL (n).

const Look := preload("res://core/look.gd")
const Player := preload("res://core/player.gd")

const EFFECTS := ["fire", "smoke", "sparks", "blood", "spray", "dust"]
const RANGES := [2.0, 20.0, 100.0]

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO
var cam: Camera3D
var dir := ""
var car: Node3D
var someone: Node3D
var going := ""          # the effect being set off over and over
var _beat := 0.0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:vehicle_fire"]:
		Rules.set_value(rule, 0 if rule != "base:vehicle_fire" else false)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(260, 1, 260)
	shape.shape = box
	floor_body.add_child(shape)
	var floor_look := MeshInstance3D.new()
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = box.size
	floor_look.mesh = floor_mesh
	floor_look.material_override = Look.mat("#6d6a63")
	floor_body.add_child(floor_look)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	var me: Node3D = main.local_player()
	me.global_position = spot + Vector3(0, 0.1, 60)
	me.velocity = Vector3.ZERO
	var windowed := DisplayServer.get_name() != "headless"
	if windowed:
		get_window().size = Vector2i(1280, 720)
		dir = ProjectSettings.globalize_path("res://.test/fxlook")
		DirAccess.make_dir_recursive_absolute(dir)
		cam = Camera3D.new()
		cam.fov = 50.0
		cam.far = 4000.0
		main.add_child(cam)
		cam.current = true
		me.visible = false
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)

	# --- what each is drawn with (both halves) ---
	_checks()
	if not windowed:
		_end()
		return

	car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), spot + Vector3(0, 0.6, 0)), "transient": true})
	someone = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3(0, 0.95, 0)), "path": [spot], "transient": true, "armed": false})
	await _wait(1.5)
	someone.freeze = true
	car.freeze = true
	_park()
	await _wait(0.5)
	var base := await _cost("none")
	for hour in [13.0, 23.0]:
		Rules.set_value("base:time_of_day", hour)
		await _wait(1.0)
		for fx in EFFECTS:
			if hour == 13.0:
				base = await _cost(fx)          # (the same view with the effect not going)
			_start(fx)
			await _wait(1.2)
			if hour == 13.0:
				var c := await _cost(fx)
				print("FXLOOK cost %s: GPU %.2f ms a frame against %.2f empty (+%.2f), %d draw calls against %d, %d primitives against %d" % [fx, c[0], base[0], c[0] - base[0], c[1], base[1], c[2], base[2]])
			for r in RANGES:
				var focus := _focus(fx)
				var from: Vector3 = focus + Vector3(r * 0.6, maxf(0.6, r * 0.25), r * 0.8).normalized() * r
				cam.look_at_from_position(from, focus, Vector3.UP)
				await _wait(0.35 if fx in ["sparks", "blood", "spray", "dust"] else 0.1)
				await _picture("fx_%s_%s_%03dm" % [fx, "day" if hour == 13.0 else "night", int(r)])
			_stop(fx)
			await _wait(0.6)
	_end()


## Headless and windowed: the materials each effect is made with.
func _checks() -> void:
	# Smoke: a car's, thick and dark.
	var puffs: CPUParticles3D = _smoke_like()
	var soot: Material = (puffs.mesh as SphereMesh).material if puffs else null
	_say(soot is StandardMaterial3D and (soot as StandardMaterial3D).shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED,
		"a car's smoke is lit by the scene, not drawn unshaded (it glowed grey in the dark)")
	var fades: bool = puffs != null and puffs.color_ramp != null and puffs.color_ramp.sample(1.0).a < 0.05 and puffs.color_ramp.sample(0.2).a > 0.3
	_say(fades and soot is StandardMaterial3D and (soot as StandardMaterial3D).vertex_color_use_as_albedo,
		"a car's smoke fades out over its life instead of vanishing at full size (ramp alpha %s at the start, %s at the end)" % [puffs.color_ramp.sample(0.2).a if fades else -1.0, puffs.color_ramp.sample(1.0).a if puffs and puffs.color_ramp else -1.0])
	if puffs:
		puffs.free()
	# A burst's smoke and sparks.
	var blast_smoke: CPUParticles3D = combat._blast_bits(Vector3.ZERO, 12, 2.4, Color(0.16, 0.16, 0.16, 0.45), 0.6, Vector3(0, 1.2, 0), 1.0, 2.0, false)
	var bm = (blast_smoke.mesh as SphereMesh).material
	_say(blast_smoke.color_ramp != null and blast_smoke.color_ramp.sample(1.0).a < 0.05 and bm is StandardMaterial3D and (bm as StandardMaterial3D).shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED,
		"a burst's smoke is lit and fades out over its life")
	blast_smoke.free()
	# Blood: lit, so a spray of it is dark red at night and not a glowing one.
	var fig = _a_figure()
	if fig:
		var drops: CPUParticles3D = fig._blood(10, 1.0, 3.0)
		var dm: Material = (drops.mesh as PrimitiveMesh).material
		_say(dm != null and not _unshaded(dm), "blood is lit by the scene, not drawn unshaded (it glowed red in the dark)")
		drops.free()
	# Dust where a round lands.
	_say(not _unshaded(combat._dust_mat()), "the dust where a round lands is lit by the scene, not drawn unshaded (it glowed white in the dark)")
	# A splash.
	var spray: CPUParticles3D = Player.splash_spray()
	_say(spray.material_override != null and not _unshaded(spray.material_override), "a splash is lit by the scene, not drawn unshaded")
	spray.free()


func _unshaded(m: Material) -> bool:
	if m is StandardMaterial3D:
		return (m as StandardMaterial3D).shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED
	if m is ShaderMaterial:
		return str((m as ShaderMaterial).shader.code).contains("unshaded")
	return false


func _smoke_like() -> CPUParticles3D:
	var Vehicle := load("res://core/vehicle.gd")
	return Vehicle.smoke_puffs(2)


func _a_figure():
	for n in get_tree().get_nodes_in_group("figures"):
		return n
	var p = main.local_player()
	return p.get("figure") if p else null


func _focus(fx: String) -> Vector3:
	match fx:
		"fire", "smoke":
			return car.global_position + Vector3(0, 1.0, 0)
		"blood":
			return spot + Vector3(3, 1.0, 0)
		"spray", "dust":
			return spot + Vector3(-3, 0.3, 0)
		_:
			return spot + Vector3(0, 1.0, -4)


func _park() -> void:
	car.global_transform = Transform3D(Basis(), spot + Vector3(0, 0.6, 0))
	someone.global_transform = Transform3D(Basis(), spot + Vector3(3, 0.95, 0))


func _start(fx: String) -> void:
	going = fx
	_beat = 0.0
	match fx:
		"fire":
			car.fire = 1
			car._show_fire()
		"smoke":
			car._smoke_node = car._add_smoke(2)


func _stop(fx: String) -> void:
	going = ""
	match fx:
		"fire":
			car.fire = 0
			car._show_fire()
		"smoke":
			if is_instance_valid(car._smoke_node):
				car._smoke_node.queue_free()


func _process(delta: float) -> void:
	if going == "" or car == null:
		return
	_beat -= delta
	if _beat > 0.0:
		return
	match going:
		"sparks":
			_beat = 1.4
			combat._exploded(spot + Vector3(0, 0.2, -4), 4.0, "base:grenade_launcher")
		"blood":
			_beat = 0.7
			var bleeder = someone.figure if is_instance_valid(someone) else main.local_player().figure      # (the stage's pedestrian can be gone by night)
			if bleeder == null:
				return
			var drops: CPUParticles3D = bleeder._blood(60, 0.95, 4.0)
			get_tree().current_scene.add_child(drops)
			drops.global_position = _focus("blood")
			drops.emitting = true
			get_tree().create_timer(2.0).timeout.connect(drops.queue_free)
		"spray":
			_beat = 0.5
			var s: CPUParticles3D = Player.splash_spray()
			main.add_child(s)
			s.global_position = spot + Vector3(-3, 0.0, 0)
			s.emitting = true
			get_tree().create_timer(1.6).timeout.connect(s.queue_free)
		"dust":
			_beat = 0.12
			var land := spot + Vector3(-3 + randf_range(-0.4, 0.4), 0.0, randf_range(-0.4, 0.4))
			combat._show_shot("base:pistol", land + Vector3(6, 1.4, 6), PackedVector3Array([land]), 0)


## The GPU's time for a frame, the draw calls and primitives, over 40 frames.
func _cost(_what: String) -> Array:
	var rid := get_viewport().get_viewport_rid()
	cam.look_at_from_position(_focus(_what if _what != "none" else "fire") + Vector3(1.2, 0.5, 1.6), _focus(_what if _what != "none" else "fire"), Vector3.UP)
	await _wait(0.5)
	var gpu := 0.0
	var calls := 0
	var prims := 0
	for i in 40:
		await RenderingServer.frame_post_draw
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		calls = maxi(calls, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		prims = maxi(prims, int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
	return [gpu / 40.0, calls, prims]


func _end() -> void:
	print("FXLOOK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(1 if failed else 0)


func _picture(file: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
	print("FXLOOK picture %s.png" % file)


func _say(ok: bool, what: String) -> void:
	print("FXLOOK %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
