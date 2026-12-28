extends "res://tools/oxgate_trip.gd"
## OC231 uses the inherited normal Use, player pedals, steering and stop.
const Mix231 := preload("res://core/options.gd")
const START231 := Vector3(-6451.75,0.60,7769.5)
const GO231 := [[-6451.75,7776,4],[-6452.9,7780.1,3.8],[-6455.6,7783.0,3.8],[-6459,7784.1,3.8],[-6462,7784.1,4],[-6472,7780.6,4],[-6478.4,7780.3,3.7],[-6482.4,7781.38,3.6],[-6485.23,7784.3,3.6],[-6486.35,7788.3,3.6],[-6486.35,7809.5,4],[-6486.35,7817.5,3]]
const POSTS231 := [Vector2(-6489.7,7790.55),Vector2(-6489.7,7809.45)]
const POINTS231 := [Vector2(-6451.75,7773),Vector2(-6459,7784.1),Vector2(-6472,7780.6),Vector2(-6486.35,7790.55),Vector2(-6486.35,7809.45),Vector2(-6486.35,7815)]
var began231 := 0
var closed231 := false
var inventory231: Array = []
var seen231: Array = []
var lamps231: Array = []
var wheels231: Array = []
var frame231 := 0
var batch231 := []
var gate231 := 0
var last231 := Vector3.ZERO
var health231 := 0.0
var post_body231: StaticBody3D
var front231: Node3D
var signal231 := 0
var right231 := false
var left231 := false
var gas231 := false
var brake231 := false
var rolling231 := 0

func _ready() -> void:
	AudioServer.set_bus_mute(0,true)
	Net.no_capture = true
	call_deferred("run")

func _flush231() -> void:
	if not batch231.is_empty():
		print("OC231 steps ",JSON.stringify(batch231))
		batch231.clear()

func _finish231(reason: String) -> void:
	if closed231:
		return
	closed231 = true
	if is_instance_valid(me):
		me.auto_drive = null
	_flush231()
	print("OC231 end ",JSON.stringify({"verdict":"PASS" if reason=="" else "FAIL","why":reason,"n":frame231,"gate":gate231,"touches":signal231,
		"at":str(car.global_position) if is_instance_valid(car) else "unavailable","ms":Time.get_ticks_msec()-began231}))
	get_tree().quit(0 if reason=="" else 1)

func _contact231(_rid: RID, other: Node, other_shape: int, own_shape: int) -> void:
	if closed231:
		return
	signal231 += 1
	var part := ""
	if other is CollisionObject3D:
		var owner231 := (other as CollisionObject3D).shape_find_owner(other_shape)
		var node231 := (other as CollisionObject3D).shape_owner_get_owner(owner231) as Node3D
		if node231:
			part = str(node231.get_path()) + " at " + str(node231.global_position)
	print("OC231 contact ",JSON.stringify({"frame":Engine.get_physics_frames(),"path":str(other.get_path()),"index":other_shape,"part":part,"wagon_shape":own_shape,"step":frame231}))
	_finish231("body contact, inspect reported shape")

func _layout231() -> String:
	var cell: Dictionary = main.city.cells.get(Q_MOTORS,{})
	var root := cell.get("root") as Node3D
	if root == null or main.city.cell_at(Q_MOTORS).get("block_id")!="base:oxgate_strip_3w":
		return "missing streamed pad"
	post_body231 = root.get_node_or_null("Lamps") as StaticBody3D
	front231 = root.find_child("CarDealer",true,false) as Node3D
	if not post_body231 or not front231 or not root.find_child("CarDealerTrim",true,false):
		return "missing lamp or showroom node"
	var solids := 0
	for shape: CollisionShape3D in front231.find_children("*","CollisionShape3D",true,false):
		if not shape.disabled and shape.shape and shape.get_parent() is StaticBody3D and (shape.get_parent().collision_layer & car.collision_mask)!=0:
			solids += 1
	if solids==0 or (post_body231.collision_layer & car.collision_mask)==0 or car.get_collision_exceptions().has(post_body231):
		return "showroom or posts lack a collidable shape"
	for p: Vector2 in POSTS231:
		for n in post_body231.get_children():
			if n is CollisionShape3D and n.shape is BoxShape3D and not n.disabled and _flat(n.global_position).distance_to(p)<0.01:
				var size: Vector3 = n.shape.size
				if absf(size.x-0.22)<0.001 and absf(size.z-0.22)<0.001 and size.y>3.0:
					lamps231.append(n)
					print("OC231 post ",JSON.stringify([n.global_position.x,n.global_position.z,size.x,size.y,size.z]))
	if lamps231.size()!=2 or lamps231[0]==lamps231[1]:
		return "post shapes missing or ambiguous"
	for obj in get_tree().get_nodes_in_group("vehicles"):
		if obj==car:
			continue
		var pos: Vector3 = obj.global_position
		if absf(pos.z-7800)<16.5 and (absf(pos.x+6492.8)<1.1 or absf(pos.x+6480.4)<1.1):
			if obj.driver_id!=0 or (obj.collision_layer & car.collision_mask)==0 or car.get_collision_exceptions().has(obj):
				return "stock occupancy or collisions"
			inventory231.append([obj,pos,obj.global_basis.z])
			seen231.append([obj.get_instance_id(),obj.def_id,pos.x,pos.z,obj.global_basis.z.x])
	print("OC231 stock ",JSON.stringify(seen231))
	print("OC231 layout ",JSON.stringify({"solids":solids,"car":car.get_instance_id(),"model":car.def_id,"front":str(front231.get_path()),"ccd":car.continuous_cd,"contacts":car.max_contacts_reported}))
	if inventory231.size()!=12:
		return "stock count, compare placement"
	return ""

func _step231() -> void:
	if closed231:
		return
	if not is_instance_valid(car) or not is_instance_valid(front231) or me.vehicle!=car or car.driver_id!=1 or me.riding!=-1 or not me.in_car or car.autopilot or car.freeze or car.wrecked or me.dead or Net.ui_open:
		_finish231("lost scene, driver or normal control")
		return
	if not car.contact_monitor or not car.continuous_cd or car.max_contacts_reported!=16 or car.collision_mask==0 or car.health!=health231 or not car.get_colliding_bodies().is_empty():
		_finish231("collision, damage or lost monitor "+str(car.get_colliding_bodies()))
		return
	for i in 2:
		if not is_instance_valid(lamps231[i]) or lamps231[i].disabled or _flat(lamps231[i].global_position).distance_to(POSTS231[i])>=0.01:
			_finish231("post moved or unavailable")
			return
	var drift := 0.0
	for rec in inventory231:
		var v := rec[0] as Node3D
		if not is_instance_valid(v) or v.driver_id!=0 or v.global_basis.z.dot(rec[2])<0.9998:
			_finish231("stock missing, taken or rotated")
			return
		drift = maxf(drift,v.global_position.distance_to(rec[1]))
	if drift>0.05:
		_finish231("stock moved "+str(drift))
		return
	var supported := 0
	for w: VehicleWheel3D in wheels231:
		if w.is_in_contact():
			var under: Node = w.get_contact_body()
			if under==null or not under is StaticBody3D or (under.name!="Ground" and not (under.name=="WayThings" and under.has_meta("kerbs"))):
				_finish231("wheel contact requires review "+str(under.get_path() if under else "unidentified"))
				return
			supported += 1
	var pos := car.global_position
	var xy := _flat(pos)
	var nose := car.global_basis.z
	var speed: float = car.linear_velocity.length()
	var travel := pos.distance_to(last231)
	if not pos.is_finite() or travel>0.22 or car.global_basis.y.y<0.93 or speed>6.0:
		_finish231("trajectory discontinuity or attitude")
		return
	last231 = pos
	if gate231<POINTS231.size():
		var tol := 0.55 if gate231==0 else (1.30 if gate231>=3 else 2.25)
		var facing := -nose.x if gate231 in [1,2] else nose.z
		if xy.distance_to(POINTS231[gate231])<tol and facing>0.76 and speed>1 and supported>=2:
			gate231 += 1
	var applied := Vector3(car.in_throttle,car.in_steer,car.in_brake)
	gas231 = gas231 or (applied.x>0.2 and car.engine_force>0)
	right231 = right231 or (gate231==1 and applied.y < -0.15 and car.steering < -0.06)
	left231 = left231 or (gate231==3 and applied.y > 0.15 and car.steering > 0.06)
	brake231 = brake231 or (gate231==6 and applied.z>0.5 and car.brake>0)
	if supported>=2 and speed>1:
		rolling231 += 1
	frame231 += 1
	batch231.append([Engine.get_physics_frames(),pos.x,pos.y,pos.z,nose.x,nose.z,speed,applied.x,applied.y,applied.z,car.steering,car.engine_force,car.brake,supported,drift,gate231,car.global_basis.y.y])
	if batch231.size()>=8:
		_flush231()

# OC244. Observe the entire pre-drive interval, including settling before entry.
func _stance244() -> void:
	if closed231:
		return
	if not is_instance_valid(car):
		return _finish231("lost wagon during staging")
	var p := car.global_position
	var count := 0
	for wheel: VehicleWheel3D in wheels231:
		if wheel.is_in_contact():
			count += 1
	print("OC244 settle ",JSON.stringify([Engine.get_physics_frames(),p.x,p.y,p.z,car.linear_velocity.y,car.global_basis.y.y,count,car.health,car.driver_id]))
	if not car.contact_monitor or not car.continuous_cd or car.max_contacts_reported!=16 or car.collision_mask==0 or not car.get_colliding_bodies().is_empty() or car.health!=health231:
		_finish231("staging collision, damage or lost monitor")

func run() -> void:
	began231 = Time.get_ticks_msec()
	main = get_parent()
	var args := OS.get_cmdline_user_args()
	if args!=PackedStringArray(["--host","--map=base:region","--no-capture","--oc231"]) or DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		return _finish231("wrong private flags")
	Mix231.set_value("master",Mix231.LEAST,false)
	get_tree().create_timer(37.0).timeout.connect(func(): _finish231("insufficient time, incomplete"))
	while not main.in_game or main.local_player()==null or main.city==null:
		await get_tree().physics_frame
	me = main.local_player()
	if not multiplayer.is_server() or not multiplayer.get_peers().is_empty() or me.peer_id!=1 or main.map_id!="base:region" or not main.city.map.get("far_view",true):
		return _finish231("full region solo host required")
	Net.ui_open = false
	for key in ["base:traffic","base:pedestrians","base:police","base:day_length"]:
		Rules.set_value(key,0)
	Rules.set_value("base:weather",false)
	Rules.set_value("base:radio",false)
	Rules.set_value("base:time_of_day",23.0)
	me.teleport(main.ground(START231+Vector3(-2.75,0,0)))
	while not main.city.is_loaded(Q_MOTORS) or not me.is_on_floor():
		await get_tree().physics_frame
	await _wait(0.7)
	# Keep the pedestrian, XZ, orientation and route. Start wheels over the existing collision grid.
	var at244 := START231
	at244.y = main.city.surface(at244.x,at244.z)
	if not at244.is_finite() or absf(at244.y-31.6)>0.002:
		return _finish231("changed approach surface")
	car = main.spawn_entity({"id":"base:wagon","xform":Transform3D(Basis.IDENTITY,at244),"transient":true})
	if not is_instance_valid(car) or car.def_id!="base:wagon" or not car.contact_monitor:
		return _finish231("missing wagon or contact monitor")
	car.body_shape_entered.connect(_contact231)
	health231 = car.health
	wheels231 = car.find_children("*","VehicleWheel3D",true,false)
	var born244 := car.global_position
	print("OC244 spawn ",JSON.stringify([Engine.get_physics_frames(),born244.x,born244.y,born244.z,at244.y,main.ground(START231).y,car.health,car.get_instance_id()]))
	if wheels231.size()!=4 or born244.distance_to(at244)>0.002 or car.driver_id!=0:
		return _finish231("wrong starting pose or occupancy")
	get_tree().physics_frame.connect(_stance244)
	await _wait(1.45)
	if closed231:
		return
	var paths244 := []
	for wheel: VehicleWheel3D in wheels231:
		var under244: Node = wheel.get_contact_body() if wheel.is_in_contact() else null
		if not under244 is StaticBody3D or str(under244.get_path())!="/root/Main/World/Cell_-65_78/Ground":
			return _finish231("missing wheel support on expected approach")
		paths244.append(str(under244.get_path()))
	print("OC244 ready ",JSON.stringify([Engine.get_physics_frames(),paths244,car.driver_id,car.health]))
	var layout := _layout231()
	if layout!="":
		return _finish231(layout)
	wheels231 = car.find_children("*","VehicleWheel3D",true,false)
	if wheels231.size()!=4 or car.figure==null or absf(car.rear_extension-0.34)>0.001 or absf(car.max_steer-0.5)>0.001 or _flat(car.global_position-START231).length()>0.25 or car.linear_velocity.length()>0.25:
		return _finish231("catalog or staged approach mismatch")
	var d := _flat(car.global_position-me.global_position)
	me.rotation.y = atan2(-d.x,-d.y)
	await _wait(0.2)
	var win: Dictionary = main.offers.look(me)
	if win.get("thing")!=car or win.get("verb")!="car" or not main.offers.prompt_text().contains("Get in"):
		return _finish231("no live wagon prompt")
	health231 = car.health
	if not await _get_in("OC231 Get in"):
		return _finish231("wagon offer failed")
	get_tree().physics_frame.disconnect(_stance244)
	last231 = car.global_position
	get_tree().physics_frame.connect(_step231)
	await get_tree().physics_frame
	var why := await _drive(GO231)
	if why!="":
		return _finish231("drive evidence incomplete "+why)
	me.auto_drive = Vector3(0,0,1)
	await _wait(0.4)
	if gate231!=6 or not (right231 and left231 and gas231 and brake231) or rolling231<100:
		return _finish231("missed maneuver or insufficient control evidence")
	if car.linear_velocity.length()>=0.25 or absf(car.global_position.x+6486.35)>1.2 or absf(car.global_position.z-7817.5)>1.8 or car.global_basis.z.z<0.93:
		return _finish231("missed exit stop")
	if failed or not AudioServer.is_bus_mute(0) or not multiplayer.get_peers().is_empty() or Rules.get_value("base:time_of_day")!=23.0:
		return _finish231("session controls")
	_finish231("")
