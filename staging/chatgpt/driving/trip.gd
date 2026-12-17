extends "res://tools/north_arrivals.gd"
var tour_start := 0
var car1
var engaged := false
var travel := 0.0
var previous_pos := Vector3.ZERO
var start_hp := 0
var still := 0
var total_still := 0
var max_still := 0
var longest_pos := Vector3.ZERO
var counts := {}
var started := false

func _ready() -> void:
	Net.no_capture = true
	call_deferred("_tour")

func _follow_ground(path: PackedVector3Array) -> void:
	super._follow_ground(path)
	_line(path,948,-9662)
	for i in range(1,17):
		var angle = PI*i/32
		_line(path,938+10*cos(angle),-9662+10*sin(angle))
	_line(path,896,-9652)

func _tour() -> void:
	main = get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	station = Hooks.get_node("base_north_arrivals")
	me = main.local_player()
	tour_start = Engine.get_physics_frames()
	print("TOUR BEGIN ",me.global_position," ",main.map_id," traffic ",Rules.get_value("base:traffic",16)," pedestrians ",Rules.get_value("base:pedestrians",0))
	if not main.plays_only() or me.global_position.distance_to(station.RELEASE)>12:
		print("TOUR FAIL not a fresh player")
		get_tree().quit(1)
		return
	await _ready_site()
	if not station.keys.has(me.peer_id):
		print("TOUR FAIL no car")
		get_tree().quit(1)
		return
	car1 = station.stock[station.keys[me.peer_id]]
	start_hp = car1.health
	previous_pos = car1.global_position
	started = true
	for xz in [[843,102.6],[847,104.7],[853.6,104.45]]:
		if not await _walk(xz[0],xz[1]):
			print("TOUR FAIL door")
			get_tree().quit(1)
			return
	me._get_in(car1,false)
	await _wait(.9)
	print("TOUR car ",me.vehicle," ",car1.global_position)
	if not me.in_car:
		get_tree().quit(1)
		return
	await _drive(car1)
	me.auto_drive=null
	await _wait(.15)
	if me.cam==null:
		me.make_view()
	var dest := Vector3(219,main.city.surface(219,-850),-850)
	main.map_view.set_waypoint(dest)
	var n := InputEventKey.new()
	n.keycode=KEY_N
	n.physical_keycode=KEY_N
	n.pressed=true
	me._unhandled_input(n)
	engaged = me.self_drive!=null
	print("TOUR cruise ",engaged," ",car1.global_position," dest ",main.map_view.waypoint)
	if not engaged:
		get_tree().quit(1)
		return
	while me.self_drive!=null and Engine.get_physics_frames()-tour_start<72000:
		await get_tree().physics_frame
	print("TOUR END ",car1.global_position," hp ",start_hp," -> ",car1.health," travel ",travel," m. From cruise longest slow ",max_still/60.0," s at ",longest_pos," total ",total_still/60.0," s states ",counts)
	started=false
	await _wait(1.0)
	var race = Hooks.get_node("base_races")
	var car = car1
	var p: Vector3 = car.global_position
	print("PLAT arrived after ",(Engine.get_physics_frames()-tour_start)/60.0,"s state ",race.state," same car ",me.vehicle==car1," driving ",me.self_drive!=null," speed ",car.linear_velocity.length())
	if me.vehicle!=car or race.state!="near" or me.self_drive!=null:
		_fail("not lined up")
		return
	Input.action_press("horn")
	await get_tree().create_timer(.6).timeout
	Input.action_release("horn")
	if race.state!="grid":
		_fail("horn %s pos %s start %s"%[race.state,car.global_position,race.course.path[0]])
		return
	await get_tree().create_timer(3.05).timeout
	if race.state!="launch":
		_fail("countdown "+race.state)
		return
	var route: PackedVector2Array = race.course.path
	var points := PackedVector3Array()
	var bends := []
	var from := p+Vector3(2,0,0)
	from.y = 0
	for i in route.size()*race.course.laps+1:
		var goal := Vector3(route[i%route.size()].x,0,route[i%route.size()].y)
		var steps := maxi(1,roundi(from.distance_to(goal)))
		for k in steps:
			points.append(from.lerp(goal,float(k)/steps))
		if absf(race._tangent(i).angle_to(race._tangent(i+1)))>.65:
			bends.append(points.size())
		from = goal
	for k in 12:
		points.append(from-Vector3(k,0,0))
	var at := 0
	var hp: int = car.health
	var worst := 0.0
	for tick in 13200:
		if race.state=="result" or not me.in_car:
			break
		var face: Vector3 = car.global_basis.z
		var axle: Vector3 = car.global_position-face*1.3
		axle.y = 0
		while at+1<points.size() and axle.distance_squared_to(points[at+1])<axle.distance_squared_to(points[at]):
			at += 1
		worst = maxf(worst,axle.distance_to(points[at]))
		if worst>15 or (tick%600==0 and tick>0 and car.linear_velocity.length()<.1):
			break
		var speed: float = car.linear_velocity.dot(face)
		var aim := points[mini(at+maxi(5,roundi(speed*.63)),points.size()-1)]-axle
		var angle := wrapf(atan2(aim.x,aim.z)-atan2(face.x,face.z),-PI,PI)
		var steer: float = atan2(5.2*sin(angle),aim.length())/car.max_steer
		var target := 22.0
		for turn in bends:
			if at>turn-43 and at<turn+8:
				target = 6.0
		me.auto_drive = Vector3(clampf((target-speed)*.6,0,1),clampf(steer,-1,1),clampf((speed-target)*.6,0,1))
		if tick%600==0:
			print("PLAT ",tick/60.0," ",race.state," gate ",race.next," hp ",car.health," ",car.global_position)
		await get_tree().physics_frame
	me.auto_drive = Vector3(0,0,1)
	print("PLAT END ",race.state," ",race.result," gates ",race.next-1,"/",route.size()," hp ",hp," -> ",car.health," dev ",worst," time ",race.elapsed," car ",me.vehicle==car1," best ",race.best," failures ",failures)
	main.quit_quietly()

func _fail(why: String) -> void:
	print("PLAT FAIL ",why)
	get_tree().quit(1)

func _physics_process(_dt: float) -> void:
	if not started or not is_instance_valid(car1):
		return
	var t = Engine.get_physics_frames()-tour_start
	var mode = me.self_drive.state if me.self_drive!=null else ("OFF" if engaged else "exit")
	var p = car1.global_position
	travel+=p.distance_to(previous_pos)
	previous_pos=p
	counts[mode]=counts.get(mode,0)+1
	var speed = car1.linear_velocity.length()
	if engaged and speed<.45 and me.self_drive!=null:
		still+=1
		total_still+=1
		if still>max_still:
			max_still=still
			longest_pos=p
	else:
		still=0
	if t%1800==0:
		print("TOUR %3ds %s %s %.1f m/s hp %d total %d vehicles %d"%[int(t/60),mode,p.snappedf(.1),speed,car1.health,travel,get_tree().get_nodes_in_group("vehicles").size()])
