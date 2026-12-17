extends Node
var main
var me
var dealer: Node3D
var face: MeshInstance3D
var base_mesh: Mesh
var trial_mesh: Mesh
var by_name := {}
var cam: Camera3D
var vp: RID
var label := "rain" if OS.get_cmdline_user_args().has("--weather=rain") else "day"
var latest := false
var vehicles := []
var remap = {Vector2i(72,108):-13.5,Vector2i(72,135):-8.1,Vector2i(196,108):-13.5,Vector2i(196,0):5.4}
var moves := []
var source = "res://.test/dec17/"
var views := {
	"approach":[Vector3(32,1.25,42),Vector3(-3,3.2,8)],
	"street":[Vector3(-4,1.25,36),Vector3(-4,3.2,8)],
	"entrance":[Vector3(0,1.65,16),Vector3(0,1.55,4)],
	"inside":[Vector3(0,1.65,9),Vector3(2.2,1.20,3.8)],
	"bay":[Vector3(-11.5,1.25,18),Vector3(-11.5,1.30,2)],
	"forecourt":[Vector3(-11.5,2.0,30),Vector3(-11.5,1.5,5)],
	"across":[Vector3(12,1.55,56),Vector3(12,3.2,90)]}
func _ready() -> void:
	Net.no_capture=true
	process_mode=Node.PROCESS_MODE_ALWAYS
	call_deferred("_run")

func _swap(use_trial:bool) -> void:
	if use_trial==latest:
		return
	face.mesh=trial_mesh if use_trial else base_mesh
	for i in face.mesh.get_surface_count():
		face.set_surface_override_material(i,by_name[face.mesh.surface_get_material(i).resource_name])
	latest=use_trial

func _image(name1:String) -> void:
	await RenderingServer.frame_post_draw
	var img:=get_viewport().get_texture().get_image()
	var path:String=source+label+"-"+name1+".jpg"
	var ok:=img.save_jpg(ProjectSettings.globalize_path(path),.95)
	print("ELM PHOTO ",path," ",img.get_size()," ",ok)

func _measure(view:String) -> void:
	var start:Array=views[view]
	cam.look_at_from_position(dealer.to_global(start[0]),dealer.to_global(start[1]))
	print("ELM MEASURE ",view)
	for n in 4:
		var variant:bool=n==1 or n==2
		_swap(variant)
		for i in 16:
			await get_tree().process_frame
		var g:=[]
		var c:=[]
		var calls:=[]
		var prim:=[]
		var frametimes:=[]
		var prev:=Time.get_ticks_usec()
		for i in 36:
			await get_tree().process_frame
			var now:=Time.get_ticks_usec()
			frametimes.append((now-prev)/1000.0)
			prev=now
			g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			c.append(RenderingServer.viewport_get_measured_render_time_cpu(vp)+RenderingServer.get_frame_setup_time_cpu())
			calls.append(get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
			prim.append(get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
		g.sort()
		frametimes.sort()
		c.sort()
		calls.sort()
		prim.sort()
		print("ELM METRIC %s %s %d %d %.4f %.4f %d %d %.3f"%[label,view,n,int(variant),g[18],c[18],calls[18],prim[18],frametimes[18]])
		if n<=1:
			await _image(view+("-trial" if variant else "-current"))
		if view=="across":
			break

func _run() -> void:
	main=get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().process_frame
	me=main.local_player()
	var start:=Vector3(-6483,main.city.surface(-6483,7800)+1.0,7800)
	me.teleport(start)
	main.city.refresh(true)
	var cafe:Node3D
	for i in 1300:
		await get_tree().physics_frame
		for key in main.city.cells:
			var cell:Dictionary=main.city.cells[key]
			var root:Node=cell.get("root")
			if not is_instance_valid(root) or not root.is_inside_tree():
				continue
			if cell.get("block_id")=="base:oxgate_strip_3w":
				dealer=root.get_node_or_null("CarDealer")
			if cell.get("block_id")=="base:oxgate_strip_3e":
				cafe=root.get_node_or_null("OutFastFood")
		if is_instance_valid(dealer) and is_instance_valid(cafe) and main.city.ground_ready(start):
			break
	if not is_instance_valid(dealer) or not is_instance_valid(cafe):
		print("ELM STOP site ",dealer," ",cafe," player ",me.global_position," nodes ",main.find_children("CarDealer","",true,false))
		main.quit_quietly()
		return
	await get_tree().create_timer(6.0).timeout
	print("ELM SITE ",dealer.global_transform," cafe ",cafe.global_position," player ",me.global_position," viewport ",get_viewport().size)
	for item in get_tree().get_nodes_in_group("vehicles"):
		var local:Vector3=dealer.to_local(item.global_position)
		if absf(local.x)<20 and local.z>0 and local.z<38:
			print("ELM LOT ",item.def_id," ",local," width ",item.body_size.x)
			var slot=Vector2i(roundi((local.z-6)*10),roundi(-local.x*10))
			if remap.has(slot):
				moves.append([item,remap[slot],slot])
			if absf(local.x+11.5)<1.37+item.body_size.x/2:
				vehicles.append(item)
	face=dealer.find_children("*","MeshInstance3D",true,false)[0]
	base_mesh=face.mesh
	var trial=load(source+"trial.scn").instantiate()
	var node:MeshInstance3D=trial.find_children("*","MeshInstance3D",true,false)[0]
	trial_mesh=node.mesh
	print("ELM FACE ",face.name," ",face.transform," ",node.transform," ",base_mesh.get_surface_count()," vs ",trial_mesh.get_surface_count())
	trial.free()
	for i in base_mesh.get_surface_count():
		by_name[base_mesh.surface_get_material(i).resource_name]=face.get_active_material(i)
	for i in trial_mesh.get_surface_count():
		if not by_name.has(trial_mesh.surface_get_material(i).resource_name):
			print("ELM STOP material mismatch")
			main.quit_quietly()
			return
	me.visible=false
	cam=Camera3D.new()
	add_child(cam)
	cam.fov=60
	cam.current=true
	for ui in main.find_children("*","CanvasLayer",true,false):
		ui.visible=false
	main.hud.visible=false
	vp=get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp,true)
	cam.look_at_from_position(dealer.to_global(views.street[0]),dealer.to_global(views.street[1]))
	for revision in [false,true,true,false]:
		_swap(revision)
		for warmup in 18:
			await get_tree().process_frame
		var frametimes:=[]
		var prev:=Time.get_ticks_usec()
		for frame in 90:
			await get_tree().process_frame
			var now:=Time.get_ticks_usec()
			frametimes.append((now-prev)/1000.0)
			prev=now
		frametimes.sort()
		print("ELM LIVE ",label," ",int(revision)," ",frametimes[45]," ",frametimes[85]," ",frametimes[-1])
	get_tree().paused=true
	for v in views:
		await _measure(v)
	_swap(true)
	print("ELM OBSTRUCTIONS ",vehicles.size())
	get_tree().paused=false
	if label=="day":
		await _walk(false)
	print("ELM RESLOT ",moves.size())
	for move in moves:
		var v=move[0]
		var xf:Transform3D=v.global_transform
		xf.origin.z=dealer.global_position.z+move[1]
		print("ELM MOVE ",move[2]," to ",dealer.to_local(xf.origin))
		v.freeze=true
		v.global_transform=xf
		PhysicsServer3D.body_set_state(v.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,xf)
	await get_tree().create_timer(1).timeout
	get_tree().paused=true
	views["clear"]=views["bay"]
	views["open"]=views["forecourt"]
	await _measure("clear")
	await _measure("open")
	for after in [false,true]:
		_swap(after)
		for tick in 121:
			cam.look_at_from_position(dealer.to_global(Vector3(40-.4*tick,1.25,52)),dealer.to_global(Vector3(-4,3.2,8)))
			await get_tree().process_frame
			if tick in [0,50,100]:
				await _image("elm-"+str(tick)+("-trial" if after else "-current"))
	_swap(true)
	get_tree().paused=false
	if label=="day":
		await _walk(true)
		await _drive()
	print("ELM END ",label)
	main.quit_quietly()

func _walk(moved: bool) -> void:
	me.teleport(dealer.to_global(Vector3(0,.5,31 if moved else 16)))
	await get_tree().create_timer(.7).timeout
	for end in [6.0,30.0]:
		me.auto_move=true
		for i in 600:
			var d:Vector3=dealer.to_global(Vector3(0,0,end))-me.global_position
			if Vector2(d.x,d.z).length()<.4:
				break
			me.rotation.y=atan2(-d.x,-d.z)
			await get_tree().physics_frame
		me.auto_move=false
		await get_tree().create_timer(.4).timeout
		print("ELM WALK toward ",end," local ",dealer.to_local(me.global_position))

func _drive() -> void:
	var xf:=dealer.global_transform*Transform3D(Basis(Vector3.UP,PI),Vector3(-11.5,.7,31.0))
	var car=main.spawn_entity({"id":"base:borg_220","xform":xf,"transient":true})
	await get_tree().create_timer(.9).timeout
	me.teleport(car.global_position+Vector3(0,.15,1.7))
	me.pending_vehicle=car
	car.rpc_id(1,"request_enter")
	await get_tree().create_timer(.8).timeout
	print("ELM BORG driver ",me.vehicle==car," ",dealer.to_local(car.global_position)," hp ",car.health)
	if me.vehicle!=car:
		return
	cam.current=true
	cam.look_at_from_position(dealer.to_global(Vector3(-5.6,3.3,3)),dealer.to_global(Vector3(-11.5,1.25,9)))
	for sign1 in [1.0,-1.0]:
		var pic:=false
		var worst:=0.0
		for i in 1050:
			var p:Vector3=dealer.to_local(car.global_position)
			worst=maxf(worst,absf(p.x+11.5))
			if (sign1>0 and p.z<4.5) or (sign1<0 and p.z>30):
				break
			var speed:float=car.linear_velocity.dot(car.global_basis.z)*sign1
			me.auto_drive=Vector3(sign1*clampf((3.4-speed)*.5,0,1),0,clampf((speed-3.4)*.3,0,1))
			if absf(p.z-10)<.25 and not pic:
				pic=true
				_image("borg-in" if sign1>0 else "borg-out")
			await get_tree().physics_frame
		me.auto_drive=Vector3(0,0,1)
		await get_tree().create_timer(.9).timeout
		print("ELM BORG ",sign1," local ",dealer.to_local(car.global_position)," hp ",car.health," max lateral ",worst)
		if sign1>0:
			await _image("borg-parked")
