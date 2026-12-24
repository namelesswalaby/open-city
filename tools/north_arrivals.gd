extends Node
## 573. --north-check on a disposable region. Add --north-pair on two copies,
## then --north-return on both with the same isolated --world-folder and marks. --north-plat (item 615):
## the route card's end pins the Plat's race flags and says what is next.
var main
var me
var station
var failures := 0
var args := OS.get_cmdline_user_args()
var pair := args.has("--north-pair")
var returning := args.has("--north-return")
var other_ready := false
var shared_ok := false
var end_guest := false

func _check(ok: bool,what: String) -> void:
	print("573 ", "ok " if ok else "FAIL ",what)
	if not ok:
		failures += 1

func run(m: Node) -> void:
	main = m
	station = Hooks.get_node("base_north_arrivals")
	for i in 7200:
		if main.in_game and main.local_player()!=null:
			break
		await get_tree().physics_frame
	me = main.local_player()
	if me==null or main.map_id!="base:region":
		_check(false,"local player on region")
		get_tree().quit(1)
		return
	_check((me.global_position.distance_to(station.RELEASE)>1000)==returning,"spawn %s"%me.global_position)
	if multiplayer.is_server():
		for rule in ["base:traffic","base:pedestrians"]:
			Rules.set_value(rule,0)
	if "--north-plat" in args:
		await _plat()
	elif "--north-profile" in args:
		await _profile()
	elif pair:
		await _pair()
	else:
		await _solo()
	print("NORTH ARRIVALS: ", "PASS" if failures==0 else "FAIL (%d)"%failures)
	await main.quit_quietly(0 if failures==0 else 1)

## Item 615: the route card's end. In a car on the way in (z -1500) the card says "Exit right" and nothing is
## pinned; past z -1130 the route is over, the Plat's race flags are pinned on the map and the card says what
## is next, then nothing once NEXT_MS is up. Made fault --north-break=plat (as before): FAIL.
func _plat() -> void:
	var car = main.spawn_entity({"id":"base:sedan","xform":Transform3D(Basis(),Vector3(200,400,-1500)),"transient":true})
	await _wait(.5)
	car.freeze = true
	me._get_in(car,false)
	await _wait(.6)
	_check(me.in_car,"in a car")
	main.map_view.clear_waypoint()
	station._show_route()
	var now := Time.get_ticks_msec()+3000
	station._update_card(main,now)
	var before: String = station.card_said
	_check(before.contains("Exit right") and main.map_view.waypoint==null,"on the way in, the card says '%s' and nothing is pinned"%before.strip_edges())
	car.global_position = Vector3(200,400,-1100)
	await _wait(.3)
	station._update_card(main,now+200)
	var wp = main.map_view.waypoint
	var said: String = station.card_said
	_check(station.route_until==0 and wp!=null and Vector2(wp.x,wp.z).distance_to(Vector2(219,-850))<1.0 and said==station.NEXT_LINE,"the route over at z %.0f: the flags pinned at %s, the card says '%s'"%[me.global_position.z,str(wp),said.strip_edges()])
	station._update_card(main,now+200+station.NEXT_MS+100)
	_check(station.card_said=="","and the card is gone %d s later ('%s')"%[station.NEXT_MS/1000+1,station.card_said])
	main.map_view.clear_waypoint()

func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ready_site() -> void:
	for i in 2400:
		if is_instance_valid(station.site) and main.city.ground_ready(station.RELEASE) and station.stock.size()+station.spares.size()==18:
			break
		await get_tree().physics_frame
	_check(is_instance_valid(station.site) and station.stock.size()+station.spares.size()==18,"18 separate Kestrels, ground %s, player %s"%[main.city.ground_ready(station.RELEASE),me.global_position])

func _walk(x: float,z: float) -> bool:
	var at := Vector3(x,29.56,z-10450)
	me.auto_move = true
	for i in 1800:
		var dir: Vector3 = at-me.global_position
		if dir.length()<.51:
			break
		me.rotation.y = atan2(-dir.x,-dir.z)
		await get_tree().physics_frame
	me.auto_move = false
	await _wait(.22)
	var ok: bool = me.global_position.distance_to(at)<1.1
	_check(ok,"walked to %s, reached %s"%[at,me.global_position.snappedf(.01)])
	return ok

func _solo() -> void:
	await _ready_site()
	var id = me.peer_id
	var ws = main.world_save
	var bay = station.keys.get(id,0)
	_check(ws.record(id).get("arrival")=="pending" and bay==1,"first key issued to host")
	if not bay:
		return
	var car = station.stock[bay]
	_check(station.spares.has(2) and not station.stock.has(2) and not car._may_board(77665),"unissued and other people's cars refuse entry")
	_check(main.come_back_at(id,"died").distance_to(station.RELEASE)>1000,"ordinary respawn preserved")
	var mark := "private test identity".sha256_buffer()
	ws.take(57301,mark)
	var first: Vector3 = main.come_back_at(57301,"join")
	_check(first.distance_to(station.RELEASE)>1.3 and first.distance_to(station.RELEASE)<10,"next standing spot %s"%first)
	ws.take(57302,mark)
	_check(ws.is_visitor(57302) and not station.fresh.has(57302),"duplicate mark is a visitor")
	station._left({"id":57301})
	ws.left(57302)
	ws.left(57301)
	ws.take(57303,mark)
	_check(ws.record(57303).get("arrival")=="pending" and main.come_back_at(57303,"join").distance_to(first)>1000,"pending survives return, normal start")
	ws.left(57303)
	if not await _walk(843,102.6):
		return
	if not await _walk(847,104.7):
		return
	if not await _walk(853.6,104.45):
		return
	_check(car.reach_from(me.global_position)<3,"accessible driver door")
	me._get_in(car,false)
	await _wait(.9)
	_check(car.driver_id==id and me.in_car and ws.record(id).get("arrival")=="collected" and not station.keys.has(id),"driver owns Kestrel, key spent once")
	if not me.in_car:
		return
	await _drive(car)
	me.auto_drive = null
	car.request_exit()
	await _wait(.7)
	me.teleport(Vector3(843,30,-10348))
	await _wait(2)
	_check(not station.keys.has(id),"no second car at the station")
	for dest in [[843,147],[838,147],[825.65,147],[825.65,152.7],[824,152.6]]:
		if not await _walk(dest[0],dest[1]):
			return
	var offers = station.offers_for(me)
	_check(not offers.is_empty() and offers[0].verb=="pickup_call","pickup phone reached")
	if not offers.is_empty():
		offers[0]["do"].call()
		_check(station.calls.has(id),"phone request handled on host")
	if not await _walk(824,155.75):
		return
	_check(main.seats.near(Vector3(825.5,30.1,-10289.4),4).size()>=5,"five seats at the window")
	await _walk(825,158.68)
	var sat: bool = me.sit("fixed:north:0")
	await _wait(.75)
	_check(sat and me.seat=="fixed:north:0","sat at pickup window")
	me.unseat()
	await _wait(.4)
	await _walk(824,155.75)
	await _walk(818,155.75)
	if "--north-trip" in args:
		await _pickup()
	for xz in [[811,156],[755,150],[783,102],[806,317],[786,355],[950,790]]:
		var p = Vector3(xz[0],0,xz[1]-10450)
		print("573 ground ",p," height ",main.city.surface(p.x,p.z))

func _drive(car) -> void:
	var path := PackedVector3Array()
	for x in range(851,858):
		path.append(Vector3(x,0,106))
	for i in 14:
		var angle = PI*i/26
		path.append(Vector3(858+8*sin(angle),0,114-8*cos(angle)))
	for z in range(115,294):
		path.append(Vector3(866,0,z))
	for i in range(1,39):
		var angle = PI*i/76
		path.append(Vector3(842+24*cos(angle),0,293+24*sin(angle)))
	for x in range(841,795,-1):
		path.append(Vector3(x,0,317))
	for i in range(1,20):
		var angle = PI*i/38
		path.append(Vector3(796-12*sin(angle),0,329-12*cos(angle)))
	for z in range(330,778):
		var t = clampf((z-400)/300.0,0,1)
		path.append(Vector3(784+164*smoothstep(0,1,t),0,z))
	_follow_ground(path)
	if "--north-trip" in args:
		_to_plat(path)
	await _follow(car,path)

func _follow_ground(path: PackedVector3Array) -> void:
	for i in path.size():
		path[i].z -= 10450

func _follow(car,path: PackedVector3Array,van=false) -> void:
	var at := 0
	var worst := 0.0
	var hp = car.health
	for tick in 60000:
		if tick%600==0 and tick>0 and car.linear_velocity.length()<.05:
			print("573 stalled ",at," at ",car.global_position," contacts ",car.get_contact_count())
			break
		var face: Vector3 = car.global_basis.z
		var axle: Vector3 = car.global_position-face*1.3
		axle.y = 0
		while at+1<path.size() and axle.distance_squared_to(path[at+1])<axle.distance_squared_to(path[at]):
			at += 1
		worst = maxf(worst,axle.distance_to(path[at]))
		if at>=path.size()-5 or worst>5 or not me.in_car:
			break
		var speed = car.linear_velocity.dot(face)
		var aim = path[mini(at+maxi(5,roundi(speed*.6)),path.size()-1)]-axle
		var angle := wrapf(atan2(aim.x,aim.z)-atan2(face.x,face.z),-PI,PI)
		var steer = atan2(5.2*sin(angle),aim.length())/car.max_steer
		var target = 6.0 if at<25 or (at>176 and at<312) else 12.0
		if at>745:
			target = 24.0 if at>4050 and at<path.size()-575 else 16.0
			for turn in [778,1770,3370]:
				if at>turn-60 and at<turn+48:
					target = 5.3
			if tick%2400==0:
				print("573 road ",at," ",car.global_position)
		if at>3940 and at<4320:
			target = 12.0
		if van:
			target = minf(6.0,2.0+(path.size()-at)*.25)
		me.auto_drive = Vector3(clampf((target-speed)*.6,0,1),clampf(steer,-1,1),clampf((speed-target)*.6,0,1))
		await get_tree().physics_frame
	me.auto_drive = Vector3(0,0,1)
	await _wait(2)
	_check(at>=path.size()-5 and hp==car.health and worst<2.7,"drive %d/%d, max error %.2f m, health %s → %s, end %s"%[at,path.size(),worst,hp,car.health,car.global_position])

@rpc("any_peer","call_remote","reliable")
func _ready_other(ok: bool) -> void:
	other_ready = true
	shared_ok = ok

@rpc("authority","call_remote","reliable")
func _complete() -> void:
	end_guest = true

@rpc("authority","call_remote","reliable")
func _board_guest(vehicle_name: String,passenger: bool) -> void:
	var car = main.entities.get_node_or_null(vehicle_name)
	if car==null:
		_check(false,"guest sees offered car")
		return
	me.teleport(car.global_position+Vector3(1.7,.2,0) if passenger else car.global_position+Vector3(0,.2,-1.65))
	await _wait(1)
	me._get_in(car,passenger)
	await _wait(1.3)
	_check(me.in_car and (car.seat_of(me.peer_id)>=0 if passenger else car.driver_id==me.peer_id),"guest ride" if passenger else "returning guest drives")

func _pair() -> void:
	if not multiplayer.is_server():
		for i in 3600:
			var keys = Net.shared.get("north_keys",{}).get("bays",{})
			if (returning and i>180) or (keys.size()==2 and keys.has(me.peer_id)):
				_check(returning or keys[1]!=keys[me.peer_id],"guest key table %s"%str(keys))
				break
			await get_tree().physics_frame
		_ready_other.rpc_id(1,failures==0 and (returning or Net.shared.get("north_keys",{}).get("bays",{}).size()==2))
		for i in 15200:
			if end_guest:
				return
			await get_tree().physics_frame
		_check(false,"host signalled completion")
		return
	print("573 WAITING")
	for i in 15200:
		if other_ready:
			break
		await get_tree().physics_frame
	_check(shared_ok and main.players.get_child_count()==2,"host and guest agree")
	if not other_ready:
		return
	var guest = multiplayer.get_peers()[0]
	var friend = main.players.get_node(str(guest))
	var ws = main.world_save
	if returning:
		_check(not station.keys.has(1) and ws.record(1).get("arrival")=="collected","returning driver without duplicate")
		_check(ws.record(guest).get("arrival")=="pending","guest's original claim still pending")
		friend.teleport.rpc_id(guest,station.RELEASE)
		await _ready_site()
		_check(station.keys.has(guest) and station.keys.size()==1,"desk reissues only unclaimed key")
		if station.keys.has(guest):
			var owed = station.stock[station.keys[guest]]
			await _wait(2)
			_board_guest.rpc_id(guest,str(owed.name),false)
			await _wait(4.3)
			_check(owed.driver_id==guest and ws.record(guest).arrival=="collected" and station.keys.is_empty(),"returned claim spent once")
	else:
		_check(friend.global_position.distance_to(me.global_position)>1.25 and friend.global_position.distance_to(station.RELEASE)<10,"separate starts")
		_check(station.keys.size()==2 and station.keys[1]!=station.keys[guest],"different keys %s"%str(station.keys))
		var car = station.stock[station.keys[1]]
		me.teleport(car.global_position+Vector3(0,.2,-1.65))
		await _wait(.7)
		me._get_in(car,false)
		await _wait(1)
		_check(me.in_car and station.keys.size()==1 and station.keys.has(guest),"one claimed and one pending")
		car.request_exit()
		await _wait(1)
		await _pickup(guest)
		_check(ws.record(guest).get("arrival")=="pending","taking a lift preserves the key")
	_check(ws.save(),"isolated world saved")
	_complete.rpc()
	await _wait(.65)

func _line(path: PackedVector3Array,x: float,z: float) -> void:
	var start = path[-1]
	var end := Vector3(x,0,z)
	var count = roundi(start.distance_to(end))
	for i in count:
		path.append(start.lerp(end,float(i+1)/count))

func _road(id: String) -> Array:
	for way in main.map.ways:
		if way.name==id:
			return way.run
	return []

func _to_plat(path: PackedVector3Array) -> void:
	# Right off the station link, left south of the bridge, east for the slip road.
	_line(path,948,-9662)
	for i in range(1,17):
		var angle = PI*i/32
		_line(path,938+10*cos(angle),-9662+10*sin(angle))
	_line(path,-42,-9652)
	for i in range(1,17):
		var angle = PI*i/32
		_line(path,-42-10*sin(angle),-9642-10*cos(angle))
	_line(path,-52,-8058)
	for i in range(1,17):
		var angle = PI*i/32
		_line(path,-42-10*cos(angle),-8058+10*sin(angle))
	_line(path,405,-8048)
	for p in _road("row_-5_1_to_north_south_2"):
		_line(path,p[0]-(8.5 if p[1]>-7720 else 0.0),p[1])
	for p in _road("north_south"):
		if p[1] > -7700 and p[1] < -1203:
			_line(path,p[0]-8.5,p[1])
	for p in _road("north_south_to_plat_1"):
		_line(path,p[0]-clampf((-1146-p[1])/56.9,0,1)*8.5,p[1])

func _pickup(guest:=0) -> void:
	# Exercise the narrow marked pull-off and both halves of the visitors' loop.
	me.teleport(Vector3(789,30,-10164))
	await _wait(1.5)
	var van = main.spawn_entity({"id":"base:van","transient":true,
		"xform":Transform3D(Basis(Vector3.UP,PI),Vector3(788,30.1,-10165))})
	await _wait(.85)
	me._get_in(van,false)
	await _wait(.65)
	_check(me.in_car,"pickup van at the approach")
	if not me.in_car:
		return
	var path := PackedVector3Array([Vector3(788,0,287)])
	_line(path,788,260)
	for i in range(1,53):
		_line(path,788+23*smoothstep(0,52,i),260-i)
	_line(path,811,176)
	for i in range(1,16):
		_line(path,811+3.4*smoothstep(0,15,i),176-i)
	_line(path,814.4,156)
	_follow_ground(path)
	await _follow(van,path,true)
	_check(absf(van.global_position.x-814.4)<1.1 and absf(van.global_position.z+10294)<3.5,"stopped beside west window")
	if guest:
		_board_guest.rpc_id(guest,str(van.name),true)
		await _wait(3.5)
		_check(van.seat_of(guest)>=0,"guest boarded at the pickup window")
	path = PackedVector3Array([Vector3(814.4,0,161)])
	_line(path,814.4,152)
	for i in range(1,16):
		_line(path,814.4-3.4*smoothstep(0,15,i),152-i)
	_line(path,811,130)
	for i in range(1,89):
		var angle = PI*i/88
		_line(path,783+28*cos(angle),130-28*sin(angle))
	_line(path,755,219)
	for i in range(1,42):
		_line(path,755+29*smoothstep(0,41,i),219+i)
	_line(path,784,290)
	_follow_ground(path)
	await _follow(van,path,true)

func _profile() -> void:
	await _ready_site()
	if not station.site or DisplayServer.get_name()=="headless":
		_check(false,"profile requires a window")
		return
	await _wait(2.5)
	get_viewport().get_texture().get_image().save_png("res://.test/573-player.png")
	var camera := Camera3D.new()
	add_child(camera)
	camera.current = true
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp,true)
	for view in [[Vector3(846,31.2,-10358),Vector3(854,30.2,-10323)],[Vector3(918,115,-10202),Vector3(812,29,-10309)]]:
		camera.look_at_from_position(view[0],view[1])
		for layer in ["forest","station","fleet"]:
			station.site.visible = layer!="forest"
			station.parked_row.visible = layer=="fleet"
			for car in station.stock.values():
				car.visible = layer=="fleet"
			var gpu := 0.0
			var calls := 0.0
			var primitives := 0.0
			var began := 0
			for i in 100:
				await get_tree().process_frame
				if i==40:
					began = Time.get_ticks_usec()
				if i>=40:
					gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
					calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
					primitives += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
			print("573 meter ",view[0]," ",layer," gpu %.3f ms, %.1f draws, %.0f primitives"%[gpu/60,calls/60,primitives/60])
			if gpu<=0:
				print("573 GPU timing unavailable on this driver")
			var elapsed = (Time.get_ticks_usec()-began)/59000.0
			_check(calls>0 and elapsed>0,"%.2f ms per live frame"%elapsed)
