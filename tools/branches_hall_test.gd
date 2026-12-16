extends RefCounted
## One real camera and one live region throughout the crowd sweep. Run with
## --solo --map=base:region --visit --visit-check --visit-hall.
var hall
var visit
var vp: RID
var frames := PackedFloat64Array()
var tick := 0


func _frame() -> void:
	var now := Time.get_ticks_usec()
	frames.append((now-tick)*.001)
	tick = now


func _live() -> int:
	var count := 0
	for route in hall.get_children():
		if is_instance_valid(route.actor) and not route.actor.dead:
			count += 1
	return count


func _settle(count: int) -> void:
	hall.limit = count
	for i in 900:
		await visit.get_tree().physics_frame
		if _live()==count and visit.main.city.idle():
			break
	await visit.get_tree().create_timer(2.0).timeout
	visit._check(_live()==count and visit.main.city.idle(),"hall ready with %d of %d" % [_live(),count])


func _measure(count: int, label: String) -> void:
	var deltas := PackedFloat64Array()
	var slow := 0
	var gpu := 0.0
	var physics := 0.0
	var draws := 0.0
	var ticks := Time.get_ticks_usec()
	var begin := ticks
	while ticks-begin<5000000:
		await RenderingServer.frame_post_draw
		var end := Time.get_ticks_usec()
		var step := (end-ticks)*.001
		deltas.append(step)
		if step>20:
			slow += 1
		ticks = end
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		physics += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000
		draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	deltas.sort()
	var n := deltas.size()
	var in_view := 0
	var chatting := 0
	var moving := 0
	for route in hall.get_children():
		var a = route.actor
		if not is_instance_valid(a):
			continue
		if visit.me.cam.is_position_in_frustum(a.global_position):
			in_view += 1
		if a.pose=="talk":
			chatting += 1
		if a.linear_velocity.length()>.35:
			moving += 1
	visit._check(_live()==count and visit.me.is_on_floor(),"same player, %d live" % _live())
	print("CROWD %s n=%d view=%d talking=%d moving=%d frames=%d fps=%.2f p50=%.2f p95=%.2f p99=%.2f worst=%.2f >20ms=%d gpu=%.2f physics=%.2f draws=%.0f" %
			[label,count,in_view,chatting,moving,n,n*1e6/(ticks-begin),deltas[n>>1],deltas[floori(n*.95)],
			deltas[floori(n*.99)],deltas[-1],slow,gpu/n,physics/n,draws/n])
	var shot: Image = visit.get_viewport().get_texture().get_image()
	print("CROWD image ",shot.get_size()," window ",DisplayServer.window_get_size())
	shot.resize(1440,roundi(1440.0*shot.get_height()/shot.get_width()),Image.INTERPOLATE_LANCZOS)
	shot.save_png("res://.test/bay/hall_%s_%d.png" % [label,count])


func run(review: Node, gathering: Node3D) -> void:
	visit = review
	hall = gathering
	var view: Viewport = visit.get_viewport()
	vp = view.get_viewport_rid()
	visit._check(view.get_camera_3d()==visit.me.cam and visit.main.city.extra_anchors.is_empty(),
			"player camera, no preload anchor")
	print("CROWD viewport ",view.get_texture().get_size()," vsync ",DisplayServer.window_get_vsync_mode()," cap ",Engine.max_fps)
	RenderingServer.viewport_set_measure_render_time(vp,true)
	var mode := DisplayServer.window_get_vsync_mode()
	var cap := Engine.max_fps
	var normal: int = hall.limit
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for count in [0,20,32,40,0]:
		await _settle(count)
		if visit.failed:
			break
		await _measure(count,"free")
	DisplayServer.window_set_vsync_mode(mode)
	Engine.max_fps = cap
	await _settle(normal)
	if not visit.failed:
		await _measure(normal,"play")
		var floor_y: float = hall.global_position.y
		var start: Vector3 = visit.me.global_position
		tick = Time.get_ticks_usec()
		RenderingServer.frame_post_draw.connect(_frame)
		await visit._walk_to(visit._court(0,102,floor_y),"walk into the gathering")
		await visit._walk_to(visit._court(0,113,floor_y),"cross the brass margins")
		await visit._walk_to(visit._court(0,102,floor_y),"rejoin the crossing")
		await visit._walk_to(visit._court(-56,102-.172*56,floor_y),"walk to the far end")
		await visit._walk_to(visit._court(0,102,floor_y),"return through the gathering")
		await visit._walk_to(start,"return to the original landing")
		RenderingServer.frame_post_draw.disconnect(_frame)
		frames.remove_at(0) # exclude the readback before the walk
		frames.sort()
		var hitches := 0
		for ms in frames:
			if ms>60:
				hitches += 1
		print("CROWD walk frames=%d fps=%.2f p95=%.2f worst=%.2f >60ms=%d" % [frames.size(),
				frames.size()*1000.0/Array(frames).reduce(func(a,b):return a+b,0.0),
				frames[floori(frames.size()*.95)],frames[-1],hitches])
		visit._check(_live()==normal,"crowd still present across the hall")
		var on_deck := 0
		for route in hall.get_children():
			if is_instance_valid(route.actor) and absf(route.actor.global_position.y-floor_y-.87)<.35:
				on_deck += 1
		visit._check(on_deck==normal,"%d of %d residents on this floor" % [on_deck,normal])
		await visit._drop(visit._court(0,113,54.67))
		await visit.get_tree().create_timer(.8).timeout
		visit._check(_live()==0 and not visit._person(23),"leave the floor and release the hall")
		await visit._drop(visit._court(0,113,floor_y))
		await _settle(normal)
		await _hover()


func _hover() -> void:
	var walker = visit.me
	var start: Vector3 = walker.global_position
	await visit._tap_button(KEY_F6)
	Input.action_press("jump")
	for i in 32:
		await visit.get_tree().physics_frame
	Input.action_release("jump")
	var up: Vector3 = walker.global_position
	for i in 12:
		await visit.get_tree().physics_frame
	visit._check(up.y-start.y>1.0 and up.y-start.y<2.5 and up.distance_to(walker.global_position)<.02,"rise, stop at ceiling and hold altitude")
	Input.action_press("move_fwd")
	for i in 15:
		await visit.get_tree().physics_frame
	Input.action_release("move_fwd")
	visit._check(up.distance_to(walker.global_position)>1.0,"hover forward")
	await visit._tap_button(KEY_F6)
	for i in 40:
		await visit.get_tree().physics_frame
	visit._check(walker.is_physics_processing() and walker.is_on_floor() and absf(walker.global_position.y-start.y)<.05,"land safely on F6")
	await visit._walk_to(start,"walk after hover")
