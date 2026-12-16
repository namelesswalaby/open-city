extends Node3D
## A walker on this floor of The Branches. The route is in deck metres.
## The host supplies the person and ordinary NPC movement to both players.
const Figure := preload("res://core/figure.gd")
@export var number := 0
@export var outfit := 1
@export var steward := false
@export var group_lead := 0
@export var stops: PackedVector3Array
@export var pauses: Dictionary
var actor
var check_in := 0.0
var target := 1
var wait := 0.0


func _ready() -> void:
	set_physics_process(multiplayer.is_server() and stops.size()>=2)
	var args := OS.get_cmdline_user_args()
	if number==1 and "--visit" in args and "--solo" in args and DisplayServer.get_name()!="headless":
		# This node is at the West 1 pond centre and leaves with its block.
		add_child(preload("res://mods/base/sets/branches_sound.gd").new())


func _exit_tree() -> void:
	if is_instance_valid(actor):
		actor.queue_free()


func _arrive(main: Node) -> void:
	# Preserve the ordinary street rig's deterministic selection on every peer.
	var count := int(Mods.data("figures")["base:branches_resident"].human_rig.count)
	if outfit<1 or outfit>count:
		set_physics_process(false)
		return
	var pick := 5440000+number*1000
	while 1+Figure.number_for(pick,"street body")%count!=outfit:
		pick += 1
	var path := []
	for point in stops:
		path.append(to_global(point)+Vector3.UP*.87)
	var dir: Vector3 = path[1]-path[0]
	target = 1
	wait = 0.0
	var data := {"id":"base:robot" if steward else "base:branches_resident","pick":pick,
			"xform":Transform3D(Basis(Vector3.UP,atan2(dir.x,dir.z)),path[0]),
			"path":path,"path_i":1,"transient":true,"branches":number,"sits":0.0}
	# Use the city's ordinary parties. A companion keeps their own route
	# to fall back on if the two are separated.
	var lead
	if group_lead>0:
		var group := "branches_%d" % group_lead
		if group_lead==number:
			data.party = group
		else:
			var node = get_node_or_null("../Resident%d" % group_lead)
			if node!=null and is_instance_valid(node.actor) and node.actor.party==group:
				lead = node.actor
				data.party = group
	actor = main.spawn_entity(data)
	if steward and is_instance_valid(actor):
		var motor := AudioStreamPlayer3D.new()
		var args := OS.get_cmdline_user_args()
		var hum: AudioStreamWAV = preload("res://mods/base/sounds/beam_hum.wav")
		if "--visit" in args and "--solo" in args:
			var local := Mods.sound(Mods.dir_of("base").path_join("sounds/branches/branches_motor.wav"))
			if local is AudioStreamWAV:
				hum = local
		hum = hum.duplicate() as AudioStreamWAV
		hum.loop_end = roundi(hum.get_length()*hum.mix_rate)
		hum.loop_mode = AudioStreamWAV.LOOP_FORWARD
		motor.stream = hum
		motor.bus = "Foley"
		motor.volume_db = -24
		motor.unit_size = 2.0
		motor.max_distance = 9
		motor.pitch_scale = 1.36
		motor.name = "ServiceMotor"
		actor.add_child(motor)
		motor.play()
	if is_instance_valid(lead) and is_instance_valid(actor):
		actor.party_leader = lead
		actor.party_slot = 1


func _physics_process(dt: float) -> void:
	check_in -= dt
	if check_in<=0.0:
		var main := get_tree().current_scene
		if main.get("city")==null or not main.in_game:
			return
		var live := is_instance_valid(actor)
		check_in = .65 if live else 1.25
		var close := false
		for p in main.players.get_children():
			if p.global_position.distance_to(global_position)<(135 if live else 100):
				close = true
				break
		if not close:
			if live:
				actor.queue_free()
			return
		if not live and main.city.ground_ready(to_global(stops[0])):
			_arrive(main)
	if not is_instance_valid(actor) or actor.dead:
		if steward and is_instance_valid(actor) and actor.has_node("ServiceMotor"):
			actor.get_node("ServiceMotor").stop()
		return
	if wait>0.0:
		wait -= dt
		if wait<=0.0:
			actor.arrived = false
	if actor.path_i!=target:
		var previous := target
		target = actor.path_i
		if pauses.has(previous) and actor.global_position.distance_to(actor.path[previous])<1.2:
			wait = float(pauses[previous])
			actor.arrived = true
