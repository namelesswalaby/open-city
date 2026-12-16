extends Node3D
## The West 1 garden. All positions in pond coordinates, metres above the deck.
const Steps := preload("res://core/footsteps.gd")
const Hours := preload("res://core/hours_keeper.gd")
var sources := []
var walkers := []
var rng := RandomNumberGenerator.new()
var interval := 0.0
var floor_gain := 0.0


func _ready() -> void:
	name = "GardenSound"
	# The scene may still be entering the tree. Wait for the other residents.
	_setup.call_deferred()


func _setup() -> void:
	var court := get_parent().get_parent()
	for child in court.get_node("Soffit").get_children():
		if child.name in ["StationBay","Galleries","WestCores","EastCores"]:
			child.set_meta("step","branches_stone")
		elif child.name.begins_with("WestGarden") or child.name.begins_with("WestFamily") or \
				child.name.begins_with("EastGarden") or child.name.begins_with("EastFamily"):
			child.set_meta("step","branches_wood")
	for n in [1,2,21,22]:
		walkers.append({"route":court.get_node("Resident%d" % n),"foot":-1,"paused":false})
	# The larger canopies shelter the paths. Two water returns leave the
	# sound at the edge of the basin even when the listener turns away.
	for x in [-20,18]:
		_source("canopy",Vector3(x,5.8,-10),-14,11,36)
		_source("canopy",Vector3(x,5.8,10),-16,11,36)
	_source("water",Vector3(-6.6,.03,4.9),-15,5,22)
	_source("water",Vector3(6.6,.03,-6),-17,5,22)
	_source("birds",Vector3(-20,6,-10),-12,10,32,3,19,41)
	_source("birds",Vector3(18,6,10),-14,9,32,8,24,42)
	# Sound escapes through an open entry or reaches the path through glass.
	_source("cup",Vector3(-52.8,1,-10.6),-10,5,16,1.8,12,24)
	_source("neighbours",Vector3(-41,1.5,-8),-13,7,20,.2,7,17)
	_source("neighbours",Vector3(-62.4,1.5,-15.6),-17,6,16,3.3,10,24)
	_source("neighbours",Vector3(-53.6,1.6,9.4),-16,6,17,2,8,19)
	_source("cup",Vector3(-53.8,1,-30.6),-11,5,16,3,16,29)
	for v in [-50,-30,-10,10,30,50]:
		_source("air",Vector3(-58,3.5,v),-23,7,24)


func _source(clip: String, point: Vector3, gain: float, unit: float, reach: float,
		delay := 0.0, low := 0.0, high := 0.0) -> void:
	var path := "sounds/branches/branches_"+clip+".wav"
	var stream := Mods.sound(Mods.dir_of("base").path_join(path)) as AudioStreamWAV
	if stream==null:
		return
	if low==0:
		stream = stream.duplicate() as AudioStreamWAV
		stream.loop_end = roundi(stream.mix_rate*stream.get_length())
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	var voice := AudioStreamPlayer3D.new()
	add_child(voice)
	voice.position = point
	voice.bus = "Ambience"
	voice.unit_size = unit
	voice.max_distance = reach
	voice.stream = stream
	voice.volume_db = -65
	sources.append({"voice":voice,"gain":gain,"delay":delay,"low":low,"high":high,
			"home":clip in ["cup","neighbours","air"],"bird":clip=="birds"})


func _air(dt: float, p: Vector3) -> void:
	var hour := Hours.hour_now()
	var inside := absf(p.x)>40 or absf(p.z)>40
	for s in sources:
		var voice: AudioStreamPlayer3D = s.voice
		var in_range := p.distance_to(voice.position)<voice.max_distance+4
		var level := floor_gain if in_range else 0.0
		if s.bird and (hour<6 or hour>=19):
			level = 0
		if s.home and s.low>0 and (hour<7 or hour>=22):
			level = 0
		var db: float = s.gain
		if not s.home and inside:
			db -= 17
		elif s.home and p.x>-40:
			db -= 6
		if level<=.001:
			db = -68
		else:
			db += linear_to_db(level)
		voice.volume_db = move_toward(voice.volume_db,db,dt*64)
		voice.max_db = voice.volume_db+1.5
		if level<=.001:
			if voice.volume_db<=-66:
				voice.stop()
			continue
		if voice.playing:
			continue
		s.delay -= dt
		if s.delay<=0:
			voice.pitch_scale = rng.randf_range(.91,1.09)
			voice.play(rng.randf()*voice.stream.get_length() if s.low==0 else 0.0)
			s.delay = rng.randf_range(s.low,s.high)


func _once(clip: AudioStream, at: Vector3, db: float, pitch: float) -> void:
	if clip==null:
		return
	var sound := AudioStreamPlayer3D.new()
	sound.bus = "Foley"
	sound.stream = clip
	sound.unit_size = 3.5
	sound.max_distance = 15
	sound.volume_db = db
	sound.max_db = db+1.5
	sound.pitch_scale = pitch
	add_child(sound)
	sound.global_position = at
	sound.finished.connect(sound.queue_free)
	sound.play()


func _walker(state: Dictionary, feet: Vector3, dt: float) -> void:
	var route = state.route
	var actor = route.actor
	if not is_instance_valid(actor) or actor.dead or actor.figure==null:
		state.foot = -1
		state.paused = false
		return
	var figure = actor.figure
	var near := floor_gain>.5 and feet.distance_squared_to(actor.global_position)<225
	if route.steward:
		var motor := actor.get_node("ServiceMotor") as AudioStreamPlayer3D
		var moving := clampf(figure.speed/1.3,0,1)
		motor.pitch_scale = move_toward(motor.pitch_scale,.83+.33*moving,dt*.8)
		motor.volume_db = move_toward(motor.volume_db,-23+8*moving if near else -65,dt*65)
		motor.max_db = motor.volume_db+1.0
		if near and not state.paused and route.wait>0:
			var click := Mods.sound(Mods.dir_of("base").path_join("sounds/branches/branches_service.wav"))
			_once(click,actor.global_position,-13,.96 if route.number==21 else .8)
		state.paused = route.wait>0
	if not near or figure.human==null or figure.limp or figure.pose=="sit":
		state.foot = -1
		return
	# Match the supporting leg in human_rig.walk, including scaled bodies.
	var rig = figure.human
	var foot := floori(rig.distance/rig.step_length+.5)%2
	if state.foot>=0 and foot!=state.foot and figure.speed>.22:
		var takes := Steps.streams("branches_stone")
		if not takes.is_empty():
			var pitch := .83 if route.steward else (1.1 if route.number==1 else .94)
			_once(takes[rng.randi()%takes.size()],actor.global_position-Vector3.UP*.8,
					-19 if route.steward else -17,pitch*rng.randf_range(.94,1.06))
	state.foot = foot


func _physics_process(dt: float) -> void:
	var main := get_tree().current_scene
	var player = main.local_player() if main.in_game else null
	var p := to_local(player.global_position) if is_instance_valid(player) else Vector3.UP*100
	floor_gain = 1.0-smoothstep(1.2,4.6,absf(p.y))
	for state in walkers:
		_walker(state,to_global(p),dt)
	interval += dt
	if interval>=.08:
		_air(interval,p)
		interval = 0.0
