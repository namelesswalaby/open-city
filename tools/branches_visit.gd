extends Node
## Local, single-player Branches walkthrough. Doors open on approach.
## The passenger picks a floor before departure and can step back out.

const BELL := preload("res://mods/base/sounds/train_chime.wav")
const SLIDE := "sounds/branches/branches_slide.wav"
var main
var net
var player
var cab
var level := 0
var selected := 0
var target := 0
var opening := 0.0
var travel := 0.0
# Journeys belong to cars. Only the passenger's current doorway owns the
# prompt. A car left behind completes its call with the landing locked.
var trips := {}
var riding := false
var hint: Label
var search := 0.0
var wet := false
var wave: ShaderMaterial
var impact := Vector3.ZERO
var hovering := false
var landing := false


func start(game, passenger) -> void:
	main = game
	player = passenger
	net = get_node("/root/Net")
	get_node("/root/Rules").set_value("base:teleport",true)
	if main.night_look!=null:
		main.night_look.data["shimmer"] = {"strength":0.0}
		main.night_look.shimmer.tick(0.0,10.0)
	hint = Label.new()
	hint.name = "VisitHint"
	# Hover and lift prompts follow the HUD into and out of a clean take.
	main.hud.add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	hint.position.y = 84
	hint.add_theme_font_size_override("font_size",20)
	hint.add_theme_color_override("font_color",Color("#ffebbd"))
	var panel := StyleBoxFlat.new()
	panel.bg_color = Color("#122e29ed")
	panel.set_corner_radius_all(4)
	panel.set_content_margin_all(12)
	hint.add_theme_stylebox_override("normal",panel)
	hint.hide()


func _sound(stream: AudioStream, source: Node3D, gain: float) -> void:
	if not stream:
		return
	var emitter := AudioStreamPlayer3D.new()
	emitter.bus = "Foley"
	emitter.stream = stream
	emitter.volume_db = gain
	emitter.max_distance = 16
	emitter.unit_size = 3
	emitter.max_db = gain+2
	source.add_child(emitter)
	emitter.position.y = 1.9
	emitter.finished.connect(emitter.queue_free)
	emitter.play()


func _slide() -> void:
	var mods := get_node("/root/Mods")
	_sound(mods.sound(mods.dir_of("base").path_join(SLIDE)),cab.car,-12)


func _drive() -> AudioStreamPlayer3D:
	var existing := cab.car.get_node_or_null("LiftDrive") as AudioStreamPlayer3D
	if existing:
		return existing
	var mods := get_node("/root/Mods")
	var source := mods.sound(mods.dir_of("base").path_join("sounds/branches/branches_lift.wav")) as AudioStreamWAV
	if source==null:
		return null
	var loop := source.duplicate() as AudioStreamWAV
	loop.loop_end = roundi(loop.mix_rate*loop.get_length())
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	var drive := AudioStreamPlayer3D.new()
	drive.name = "LiftDrive"
	drive.stream = loop
	drive.bus = "Ambience"
	drive.unit_size = 4
	drive.max_distance = 12
	drive.volume_db = -65
	cab.car.add_child(drive)
	drive.position.y = 2.2
	return drive


func _pond(dt: float) -> void:
	if wave:
		impact.z += dt
		wave.set_shader_parameter("ripple",impact)
		if impact.z>1.5:
			wave = null
	if player.global_position.y<48.65 or player.global_position.y>=49.49:
		wet = false
		return
	for pond: MeshInstance3D in get_tree().get_nodes_in_group("branches_ponds"):
		var local := pond.to_local(player.global_position)
		if absf(local.x)>6.84 or absf(local.z)>17.84:
			continue
		if not wet:
			player._splash()
		if not wet or ((wave==null or impact.z>.52) and player.velocity.length()>.3):
			wave = pond.material_override as ShaderMaterial
			impact = Vector3(local.x,local.z,0)
		wet = true
		return
	wet = false


func _name_at(i: int) -> String:
	if cab.hall:
		if i==0:
			return "Station"
		return "Garden  1" if i==1 else "Floor %d" % i
	return "Garden  1" if i==0 else "Floor %d" % (i+1)


func _inside() -> bool:
	var p: Vector3 = cab.car.to_local(player.global_position)
	return absf(p.x)<cab.car_size.x*.5-.36 and absf(p.z)<cab.car_size.z*.5 and absf(p.y)<.25


func _approach() -> void:
	var nearest := INF
	for lift in get_tree().get_nodes_in_group("branches_visit_lifts"):
		if lift.global_position.distance_squared_to(player.global_position)>80.0*80.0:
			continue
		var p: Vector3 = lift.to_local(player.global_position)
		if absf(p.z)>1.25 or absf(p.x)>4.95 or (p.x>0 and not lift.through_car):
			continue
		var floor_id := 0 if p.y<1 else (roundi((p.y-lift.travel)/lift.pitch)+1 if lift.hall else roundi(p.y/lift.pitch))
		if floor_id<0 or floor_id>=lift.floors or absf(lift._height(floor_id)-p.y)>.3:
			continue
		if lift.through_car and floor_id>0 and p.x<0:
			continue # blank gallery wall above the estate entrance
		var d := p.x*p.x+p.z*p.z
		if d>=nearest:
			continue
		nearest = d
		cab = lift
		target = floor_id
	if is_instance_valid(cab):
		riding = false
		travel = _send()
		level = target if travel==0 else -1


func _send() -> float:
	if trips.has(cab) and trips[cab].floor_id==target:
		return trips[cab].duration-trips[cab].elapsed
	var start: float = cab.car.position.y
	var finish: float = cab._height(target)
	var duration: float = absf(finish-start)/cab.speed
	var drive := _drive() if duration>=.01 else cab.car.get_node_or_null("LiftDrive") as AudioStreamPlayer3D
	if duration<.01:
		if drive:
			drive.stop()
		trips.erase(cab)
		cab.dock(target,0)
		return 0
	if drive and not drive.playing:
		drive.play()
	trips[cab] = {"floor_id":target,"start":start,"finish":finish,"duration":duration,"elapsed":0.0,"drive":drive}
	return duration


func _advance(dt: float) -> void:
	if trips.is_empty():
		return
	for lift in trips.keys():
		if not is_instance_valid(lift) or not lift.is_inside_tree():
			trips.erase(lift)
			continue
		var trip: Dictionary = trips[lift]
		trip.elapsed = minf(trip.duration,trip.elapsed+dt)
		lift.car.position.y = lerpf(trip.start,trip.finish,smoothstep(0,trip.duration,trip.elapsed))
		if trip.drive:
			# Velocity of the same eased movement, normalised to peak speed.
			var u: float = trip.elapsed/trip.duration
			var speed := 4*u*(1-u)
			trip.drive.pitch_scale = .78+.41*speed
			trip.drive.volume_db = -15+linear_to_db(maxf(.003,speed))
			trip.drive.max_db = trip.drive.volume_db+1
		if trip.elapsed>=trip.duration:
			if trip.drive:
				trip.drive.stop()
			trips.erase(lift)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or net.ui_open or not event.pressed or event.echo:
		return
	if event.keycode==KEY_F6 and is_instance_valid(player) and main.in_game:
		if hovering:
			landing = not landing
		elif not riding and not player.dead and not player.in_car and not player.on_board() \
				and player.stance in ["","crouch","fall"] and player.held==null:
			player.auto_move = false
			player.velocity = Vector3.ZERO
			player.set_physics_process(false)
			hovering = true
		get_viewport().set_input_as_handled()
		return
	if hovering or not is_instance_valid(cab):
		return
	if not (opening>=1 and _inside() and not riding):
		return
	match event.keycode:
		KEY_UP,KEY_DOWN:
			selected = wrapi(selected+(1 if event.keycode==KEY_UP else -1),0,cab.floors)
		KEY_ENTER,KEY_KP_ENTER:
			if selected!=level:
				target = selected
				riding = true
				_slide()
		_:
			return
	get_viewport().set_input_as_handled()


func _end_hover() -> void:
	hovering = false
	landing = false
	player.velocity = Vector3.ZERO
	player.set_physics_process(true)
	hint.hide()


func _hover(dt: float) -> void:
	hint.visible = not net.ui_open
	if player.dead or player.in_car or player.on_board():
		_end_hover()
		return
	if net.ui_open:
		return
	hint.text = "Landing   ·   F6 to hold" if landing else "Hover   ·   Space ↑   Ctrl ↓   Shift fast   ·   F6 land"
	var stick := Input.get_vector("move_left","move_right","move_fwd","move_back")
	var rise := Input.get_axis("crouch","jump")
	var dir: Vector3 = player.global_basis*Vector3(stick.x,rise,stick.y)
	var speed := 28.0 if Input.is_action_pressed("sprint") else 7.0
	var motion := Vector3.DOWN*12.0*dt if landing else dir.limit_length()*speed*dt
	# Keep solid walls, floors and rails during inspection. Lower the body
	# onto the first support on exit, even if it is many storeys below.
	for i in 3:
		if motion.is_zero_approx():
			break
		var hit: KinematicCollision3D = player.move_and_collide(motion)
		if not hit:
			break
		if landing and hit.get_normal().y>.65:
			_end_hover()
			return
		motion = hit.get_remainder().slide(hit.get_normal())


func _physics_process(dt: float) -> void:
	if not is_instance_valid(player) or not main.in_game:
		hint.hide()
		return
	_pond(dt)
	_advance(dt)
	if hovering:
		_hover(dt)
		return
	if not is_instance_valid(cab):
		hint.hide()
		opening = 0.0
		search -= dt
		if search<=0:
			search = .12
			_approach()
		return
	var p: Vector3 = cab.to_local(player.global_position)
	var away: bool = absf(p.x)>5.35 or absf(p.z)>1.9 or absf(cab.car.position.y-p.y)>2.5
	hint.visible = not net.ui_open and not away
	if target!=level:
		if opening>0:
			# Do not close a door on someone walking back over the sill.
			if riding and not _inside():
				target = level
				riding = false
				return
			opening = maxf(0.0,opening-dt/cab.door_seconds)
			cab.dock(level,opening)
			if opening==0:
				travel = _send()
			return
		var left_landing: bool = absf(p.x)>5.35 or absf(p.z)>1.9 or absf(p.y-cab._height(target))>1.2
		if (not riding and left_landing) or (riding and away):
			cab = null
			riding = false
			hint.hide()
			return
		if trips.has(cab):
			var trip: Dictionary = trips[cab]
			hint.visible = not net.ui_open
			if riding:
				hint.text = "Elevator   ·   "+_name_at(target)
			else:
				hint.text = "Elevator arriving   ·   %d s" % ceili(trip.duration-trip.elapsed)
			return
		level = target
		riding = false
		return
	if away:
		if opening==1:
			_slide()
		opening = maxf(0.0,opening-dt/cab.door_seconds)
		cab.dock(level,opening)
		if opening==0:
			cab = null
		return
	if opening==0:
		selected = level
		_sound(BELL,cab.car,-16)
		_slide()
	if opening<1:
		opening = minf(1.0,opening+dt/cab.door_seconds)
		cab.dock(level,opening)
	if _inside() and opening>=1:
		if selected==level:
			hint.text = _name_at(level)+"    |    ↑ ↓   Choose a floor"
		else:
			hint.text = _name_at(level)+"    →    "+_name_at(selected)+"    |    Enter to ride"
	else:
		hint.text = _name_at(level)+("    ·    Step inside" if opening>=1 else "    ·    Opening")
