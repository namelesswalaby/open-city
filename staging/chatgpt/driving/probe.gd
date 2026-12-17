extends Node
# Instrumented child of the shipped Main scene, with a disposable user directory.
var main
var me
var car
var t0 := 0
var prev := 0
var vp: RID
var bins := {}
var buses := {}
var counts := {}
var next_print := 0
var role := "solo"
var first_play := -1
var wanted := ""
var tuned := 0
var distance := 0.0
var last := Vector3.ZERO

func _ready() -> void:
	Net.no_capture=true
	process_mode=Node.PROCESS_MODE_ALWAYS
	call_deferred("_run")

func _until(second: float) -> void:
	while Time.get_ticks_usec()-t0 < second*1000000:
		await get_tree().process_frame

func _run() -> void:
	main=get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().process_frame
	me=main.local_player()
	t0=Time.get_ticks_usec()
	prev=t0
	vp=get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp,true)
	role="host" if "--host" in OS.get_cmdline_user_args() else ("guest" if not multiplayer.is_server() else "solo")
	for title in ["Master","Cars","Radio"]:
		buses[title]=AudioServer.get_bus_index(title)
	print("PROBE READY ",role," ",me.global_position," ",get_viewport().size," ",AudioServer.get_driver_name()," ",RenderingServer.get_video_adapter_name()," fps cap ",Engine.max_fps," buses ",buses)
	if role=="host":
		while multiplayer.get_peers().size()==0:
			await get_tree().create_timer(.1).timeout
		print("PROBE HOST connected")
		while multiplayer.get_peers().size()>0:
			await get_tree().create_timer(.2).timeout
		_done()
		return
	await _until(5.5)
	var pt:Vector3=main.ground(Vector3(me.global_position.x+3,0.6,me.global_position.z))
	main.rpc_id(1,"request_spawn","example_car:kestrel",Transform3D(Basis(),pt))
	await _until(7.0)
	car=main.find_entity("example_car:kestrel",pt,3.5)
	if not is_instance_valid(car):
		print("PROBE FAIL missing car ",pt)
		_done()
		return
	me.pending_vehicle=car
	car.rpc_id(1,"request_enter")
	await _until(9)
	if me.vehicle!=car:
		print("PROBE FAIL seating ",car.global_position," player ",me.global_position)
		_done()
		return
	var radio=main.radio
	wanted=radio.dial[0]
	for id in radio.dial:
		if radio.stations[id]["tracks"].size()>radio.stations[wanted]["tracks"].size():
			wanted=id
	print("PROBE SEAT ",car.global_position," station ",car.radio," tuning ",wanted," ",radio.stations[wanted]["tracks"].size())
	tuned=Time.get_ticks_usec()
	radio.ask(car,wanted)
	await _until(15.0)
	Input.action_press("horn")
	await _until(15.4)
	Input.action_release("horn")
	await _until(60)
	if OS.get_cmdline_user_args().has("--ring-replay"):
		await _stage_ring()
		return
	main.map_view.set_waypoint(Vector3(1900,main.city.surface(1900,0),0))
	var n:=InputEventKey.new()
	n.keycode=KEY_N
	n.physical_keycode=KEY_N
	n.pressed=true
	me._unhandled_input(n)
	print("PROBE CRUISE ",me.self_drive!=null," ",main.map_view.waypoint)
	await _until(300)
	_done()

func _process(_delta: float) -> void:
	if t0==0:
		return
	var now:=Time.get_ticks_usec()
	var sec:float=(now-t0)/1e6
	var ms:float=(now-prev)/1e3
	prev=now
	var phase:String="arrival" if sec<5.5 else ("seat" if sec<20 else ("idle" if sec<60 else "drive"))
	if control!="":
		phase=control
	if not bins.has(phase):
		bins[phase]={"ms":[],"gpu":[],"cpu":[],"hitches":0,"worst":Vector3.ZERO,"master":-200.0,"cars":-200.0,"radio":-200.0,"muted":0,"quiet":0.0,"quiet_total":0.0}
	var b:Dictionary=bins[phase]
	b.ms.append(ms)
	b.gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
	b.cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp)+RenderingServer.get_frame_setup_time_cpu())
	var pos:Vector3=car.global_position if is_instance_valid(car) else me.global_position
	if ms>60:
		b.hitches+=1
		if ms>b.get("maxMs",0):
			b.maxMs=ms
			b.worst=pos
		if role!="host" and (ms>100 or b.hitches<6 or control.begins_with("switch")):
			print("PROBE STALL %.2f at %s %.1fms GPU %.1f CPU %.1f"%[sec,pos.snappedf(1),ms,b.gpu.back(),b.cpu.back()])
	for title in buses:
		var idx:int=AudioServer.get_bus_index(title)
		if idx<0:
			continue
		var db:=maxf(AudioServer.get_bus_peak_volume_left_db(idx,0),AudioServer.get_bus_peak_volume_right_db(idx,0))
		var field:String=title.to_lower()
		b[field]=maxf(db,b[field])
		if idx==0:
			if AudioServer.is_bus_mute(0):
				b.muted+=1
			if db< -60:
				b.quiet+=ms
				b.quiet_total=maxf(b.quiet,b.quiet_total)
			else:
				b.quiet=0.0
	if tuned>0 and first_play==-1:
		var heard:Dictionary=main.radio.heard()
		if heard.playing and heard.station==wanted:
			first_play=now-tuned
			print("PROBE ON ",first_play/1000.0," ms")
	if is_instance_valid(car):
		if last!=Vector3.ZERO:
			distance+=pos.distance_to(last)
		last=pos
	if sec>=next_print:
		next_print+=30
		print("PROBE POS ",int(sec)," ",pos.snappedf(.1)," ",me.self_drive.state if me.self_drive!=null else "-", " hp ",car.health if is_instance_valid(car) else "-"," dist ",int(distance)," frames ",b.ms.size()," peak ",b.master," MB ",int(OS.get_static_memory_usage()/1e6))

func _done() -> void:
	t0=0
	for phase in bins:
		var b:Dictionary=bins[phase]
		b.ms.sort()
		b.gpu.sort()
		b.cpu.sort()
		var n:int=b.ms.size()
		var wall:float=b.ms.reduce(func(a,x):return a+x,0.0)
		print("PROBE RESULT %s %s N %d s %.2f FPS %.2f med %.2f p99 %.2f max %.1f >60 %d gpu50 %.2f gpu99 %.2f cpu50 %.2f cpu99 %.2f master %.1f cars %.1f radio %.1f muted %d maxQuietMs %.0f worst %s"%[role,phase,n,wall/1000,1000*n/wall,b.ms[n/2],b.ms[int(n*.99)],b.ms.back(),b.hitches,b.gpu[n/2],b.gpu[int(n*.99)],b.cpu[n/2],b.cpu[int(n*.99)],b.master,b.cars,b.radio,b.muted,b.quiet_total,b.worst])
	print("PROBE LAG ",main.lag_recorder.copy_text().left(1800))
	print("PROBE DONE")
	main.quit_quietly()

# Alternate controlled, parked and switching runs at the lag-report coordinates.
var control:=""
var changed:=0

func _stage_ring() -> void:
	control="relocation"
	me._use()
	await get_tree().create_timer(.65).timeout
	me.teleport(Vector3(1990,11.2,39))
	main.city.refresh(true)
	for i in 900:
		await get_tree().physics_frame
		if main.city.ground_ready(me.global_position):
			break
	await get_tree().create_timer(3.0).timeout
	var cars:=[]
	for pair in [["example_car:kestrel",Vector3(1992.1,10.0,35.85)],["base:borg_220",Vector3(1994.8,9.3,37.25)]]:
		var xf:=Transform3D(Basis(Vector3.UP,-.48),pair[1])
		var a=main.spawn_entity({"id":pair[0],"xform":xf,"transient":true})
		# Pin both vehicles to isolate seat and camera work from traffic impacts.
		a.freeze=true
		a.global_transform=xf
		PhysicsServer3D.body_set_state(a.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,xf)
		cars.append(a)
	await get_tree().create_timer(2).timeout
	print("PROBE RING ",cars[0].global_position," ",cars[1].global_position)
	var idx:=0
	car=cars[idx]
	me._get_in(car,false)
	await get_tree().create_timer(.9).timeout
	if me.vehicle!=car:
		print("PROBE FAIL initial ring entry")
		_done()
		return
	me.auto_drive=Vector3(0,0,1)
	await get_tree().create_timer(5.0).timeout
	for block in ["stationary_k","switch_1","stationary_b","switch_2"]:
		control=block
		var began:=Time.get_ticks_usec()
		for k in 5:
			if not is_instance_valid(car) or me.dead or me.vehicle!=car or car.health<=0:
				print("PROBE FAIL control lost at ", block, " ", k)
				_done()
				return
			if block.begins_with("switch"):
				changed=Time.get_ticks_usec()
				print("PROBE EXIT %.3f "%[(changed-t0)/1e6],car.def_id," ",car.global_position)
				me._use()
				await _until((began-t0)/1e6+k*4+.85)
				idx=1-idx
				car=cars[idx]
				if not is_instance_valid(car) or me.dead or me.vehicle!=null:
					print("PROBE FAIL target unavailable")
					_done()
					return
				changed=Time.get_ticks_usec()
				print("PROBE ENTER %.3f "%[(changed-t0)/1e6],car.def_id," ",car.global_position)
				me._get_in(car,false)
				await _until((began-t0)/1e6+k*4+1.55)
				me.auto_drive=Vector3(0,0,1)
			if not is_instance_valid(car) or me.dead or me.vehicle!=car:
				print("PROBE FAIL wrong seat in ",block," ",k)
				_done()
				return
			await _until((began-t0)/1e6+(k+1)*4)
		if not is_instance_valid(car) or me.dead or me.vehicle!=car or car.health<=0:
			print("PROBE FAIL control lost at ", block)
			_done()
			return
		print("PROBE CONTROL ",block," ",car.def_id," ",car.global_position," hp ",car.health)
	_done()
