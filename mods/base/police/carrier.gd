extends Node3D
## One replicated carrier. Only the police host can put combatants in the world.
var peer := 0
var spec: Dictionary
var elapsed := 0.0
var opening := 0.0
var heavy := false
var tracked: Vector3
var doors := {}
var engine: AudioStreamPlayer3D
var hull: Node3D
var shake := 0.0
var last_shift := 0.0
var lens: Camera3D


func setup(settings: Dictionary, state: Dictionary) -> void:
	spec = settings
	peer = state.peer
	heavy = state.heavy
	elapsed = state.age
	tracked = state.at
	global_position = tracked + Vector3.UP * spec.start
	if DisplayServer.get_name() == "headless":
		return
	var path := Mods.dir_of("base").path_join(str(spec.model))
	Mods.model_request(path)
	Mods.model_request(Mods.dir_of("base").path_join("models/steward_mech.glb"))
	engine = _sound(self, spec.engine, .48, 125.0, true)


func _process(delta: float) -> void:
	elapsed += delta
	var main := get_tree().current_scene
	if main == null or not is_instance_valid(main.players):
		return
	var player: Node3D = main.players.get_node_or_null(str(peer))
	if player != null:
		# Follow without inheriting road bumps or steering yaw.
		var goal := player.global_position
		tracked = tracked.lerp(goal, 1.0 - exp(-delta * 2.0))
	var t := clampf(elapsed / float(spec.descend), 0, 1)
	global_position = tracked + Vector3.UP * lerpf(spec.start, spec.height, 1.0 - pow(1.0 - t, 3))
	opening = move_toward(opening, 1.0 if heavy else 0.0, delta / 1.8)
	if DisplayServer.get_name() == "headless":
		return
	if hull == null:
		var path := Mods.dir_of("base").path_join(str(spec.model))
		if Mods.model_ready(path):
			hull = Mods.model(path)
			if hull != null:
				add_child(hull)
				for piece in hull.find_children("*", "MeshInstance3D", true, false):
					if piece.name == &"BayL" or piece.name == &"BayR":
						doors[piece] = piece.position.x
					for i in piece.mesh.get_surface_count():
						var mat: Material = piece.mesh.surface_get_material(i)
						if mat and mat.resource_name in ["arc", "warning"]:
							var glow := mat.duplicate() as StandardMaterial3D
							if glow:
								glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
								piece.set_surface_override_material(i, glow)
	for door in doors:
		door.position.x = float(doors[door]) * (1.0 + smoothstep(0, 1, opening))
	if engine:
		engine.pitch_scale = lerpf(.54, .32, t) + .014 * sin(elapsed * 1.2)
		engine.volume_db = -8.0 if heavy else lerpf(-2.0, -13.0, t)
	_unshift()
	if shake > 0:
		shake = maxf(0, shake - delta * 2.8)
		lens = get_viewport().get_camera_3d()
		if lens:
			last_shift = sin(elapsed * 81) * .085 * shake
			lens.v_offset += last_shift


func _unshift() -> void:
	if is_instance_valid(lens) and last_shift != 0:
		lens.v_offset -= last_shift
	last_shift = 0.0


func _exit_tree() -> void:
	_unshift()


func _sound(root: Node3D, file: String, pitch: float, reach: float, loop := false) -> AudioStreamPlayer3D:
	var clip := Mods.sound(Mods.dir_of("base").path_join(file)) as AudioStreamWAV
	if clip == null:
		return null
	var player := AudioStreamPlayer3D.new()
	if loop:
		clip = clip.duplicate()
		clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
		clip.loop_end = int(clip.get_length() * clip.mix_rate)
	player.stream = clip
	player.unit_size = reach
	player.max_distance = reach * 12
	player.pitch_scale = pitch
	player.bus = "Effects"
	root.add_child(player)
	player.play()
	return player


# Transient FX are children of the pursuit. No dynamic lights or simulated debris.
func _shape(root: Node3D, mesh: Mesh, colour: Color) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = colour
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	n.material_override = m
	root.add_child(n)
	return n


func _ring(root: Node3D, colour: Color) -> MeshInstance3D:
	var ring := TorusMesh.new()
	ring.inner_radius = .83
	ring.outer_radius = 1.0
	ring.rings = 24
	ring.ring_segments = 6
	return _shape(root, ring, colour)


func burst(at: Vector3, impact: bool, audible: bool) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var root := Node3D.new()
	add_child(root)
	root.top_level = true
	root.global_position = at
	var colour := Color("ffac51") if impact else Color("85faff")
	var ring := _ring(root, colour)
	ring.position.y = .15
	var tw := root.create_tween().set_parallel()
	tw.tween_property(ring, "scale", Vector3(13 if impact else 2.6, .7, 13 if impact else 2.6), .54)
	tw.tween_property(ring, "transparency", 1.0, .55)
	if impact:
		_sound(root, spec.impact, .61, 48)
		var viewer := get_viewport().get_camera_3d()
		if viewer:
			shake = maxf(shake, clampf(1 - viewer.global_position.distance_to(at) / 95.0, 0, 1))
		var dust := SphereMesh.new()
		dust.radial_segments = 7
		dust.rings = 3
		for i in 12:
			var puff := _shape(root, dust, Color(.62, .54, .43, .65))
			var out := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 12)
			tw.tween_property(puff, "position", out * (4 + i % 4) + Vector3.UP * (1 + i % 3), .8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(puff, "scale", Vector3(4, 2, 4), .75)
			tw.tween_property(puff, "transparency", 1.0, .85)
	else:
		if audible:
			_sound(root, spec.arrival, 1.6, 26)
		var beam := CylinderMesh.new()
		beam.radial_segments = 10
		beam.height = clampf(global_position.y - at.y - 21.0, 12, spec.height)
		beam.top_radius = .15
		beam.bottom_radius = .8
		var flash := _shape(root, beam, Color(.43, .95, 1, .68))
		flash.position.y = beam.height * .5
		tw.tween_property(flash, "scale", Vector3(.02, 1, .02), .65)
		tw.tween_property(flash, "transparency", 1.0, .68)
	tw.chain().tween_interval(1.0)
	tw.chain().tween_callback(root.queue_free)
