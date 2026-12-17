extends Node
## Drive real wheels through the horn, countdown, start, every gate and finish.
## Run tools/race_check.tscn -- --solo --map=base:region --no-capture --seed=716 --rule=base:traffic=0
## Add --pit for both laps of Old Pit. --race-photos saves the live game views in .test/race574.
var pit := "--pit" in OS.get_cmdline_user_args()
var photos := "--race-photos" in OS.get_cmdline_user_args()
var tag := "pit" if pit else "street"

func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")

func _photo(label: String) -> void:
	if not photos:
		return
	await RenderingServer.frame_post_draw
	var dest := "res://.test/race574/"+tag+"-"+label+".png"
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(dest))

func _fail(why: String) -> void:
	print("RACE FAIL ",tag," ",why)
	get_tree().quit(1)

func _view(me) -> void:
	var key := InputEventKey.new()
	key.physical_keycode = KEY_V
	key.keycode = KEY_V
	key.pressed = true
	me._unhandled_input(key)

func _run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().process_frame
	var me = main.local_player()
	var race = Hooks.get_node("base_races")
	var p := Vector3(6014,26.18,4630) if pit else Vector3(219,main.city.surface(219,-850)+.8,-850)
	me.teleport(p+Vector3(0,0,2))
	main.city.refresh(true)
	for frame in 1800:
		if main.city.ground_ready(p):
			break
		await get_tree().physics_frame
	await get_tree().create_timer(1.3).timeout
	var xf := Transform3D(Basis(Vector3.UP,-PI/2),p)
	var car = main.spawn_entity({"id":"example_car:kestrel","xform":xf,"transient":true})
	await get_tree().create_timer(.75).timeout
	me.teleport(car.global_position+Vector3(0,.1,2))
	me.pending_vehicle = car
	car.rpc_id(1,"request_enter")
	await get_tree().create_timer(.65).timeout
	if me.vehicle!=car or race.state!="near" or race.courses.size()!=2:
		_fail("start %s car %s at %s courses %s"%[race.state,me.vehicle,car.global_position,race.courses.size()])
		return
	if me.cam==null:
		me.make_view()
	if race.panel.position.x<0 or race.panel.get_rect().end.x>race.panel.get_viewport_rect().size.x:
		_fail("start card outside viewport "+str(race.panel.get_rect()))
		return
	_photo("grid")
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
	var views := ["tail", "apex", "boom", "pursuit"]
	var used := {}
	var take := ""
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
		var target := 17.0 if pit else 22.0
		for turn in bends:
			if at>turn-43 and at<turn+8:
				target = 6.0
		me.auto_drive = Vector3(clampf((target-speed)*.6,0,1),clampf(steer,-1,1),clampf((speed-target)*.6,0,1))
		if photos and tick==220:
			_view(me)
			_view(me)
			if not me.cine_on():
				_fail("view key did not enter cinema")
				return
		if photos and tick>=220 and me.cine_on():
			if take!="" and me._cine.shot.get("kind")==take:
				_photo(take)
				used[take]=true
				print("RACE CAMERA ",take)
				take=""
			if used.size()==views.size() and take=="" and tick%18==0:
				_view(me)
			elif tick%18==0:
				for kind in views:
					if used.has(kind):
						continue
					var candidate: Dictionary = me._cine.shot_at(kind,me._cine.subject(),true)
					if not candidate.has("why"):
						me._cine.shot = candidate
						me._cine.left = 1.0
						me._cine.cam.fov = candidate.lens
						take = kind
						break
		if tick in [160,435,1160]:
			_photo(str(tick))
		await get_tree().physics_frame
	me.auto_drive = Vector3(0,0,1)
	if photos and used.size()!=4:
		_fail("only these shots passed framing "+str(used))
		return
	if not race.best.has(race.course.title) or race.next!=route.size()*race.course.laps+1 or car.health!=hp:
		_fail("state %s %s at %s gate %d hp %s/%s path %d max dev %.2f"%[race.state,race.result,car.global_position,race.next,car.health,hp,at,worst])
		return
	print("RACE PASS ",race.course.title," ",race.result," ",race.elapsed," gates ",race.next-1," max deviation ",worst," hp ",car.health)
	await get_tree().create_timer(.35).timeout
	_photo("result")
	await get_tree().create_timer(.5).timeout
	# A shortcut or a teleport must not earn another finish or overwrite the time.
	var time: float = race.best[race.course.title]
	race.state="run"
	race.next=1
	race.previous=Vector2(car.global_position.x,car.global_position.z)+Vector2(8,0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	if race.state!="result" or race.result!="Off course" or race.best[race.course.title]!=time:
		_fail("shortcut was not rejected")
		return
	print("RACE shortcut rejected")
	if main.car_sound:
		main.car_sound.hush()
	await get_tree().create_timer(.5).timeout
	get_tree().quit()
