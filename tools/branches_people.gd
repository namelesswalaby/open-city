extends "res://tools/branches_w1.gd"
## Launch tools/branches_people.tscn in the live region as host or guest.
## Use --portraits in a rendered host for a moving view of the resident.
## For a playable visit use --solo --map=base:region --visit after --.
var lens: Camera3D
var portraits := false


func _person(number: int):
	for actor in main.entities.get_children():
		if actor.get_meta("data",{}).get("branches",0)==number:
			return actor
	return null


func _camera() -> void:
	lens = Camera3D.new()
	add_child(lens)
	lens.fov = 48
	lens.current = true
	for layer in get_tree().root.find_children("*","CanvasLayer",true,false):
		layer.visible = false


func _shot(actor, label: String, dir: Vector3, distance: float, eye: float, focus: float) -> void:
	var p: Vector3 = actor.global_position
	lens.look_at_from_position(p+dir.normalized()*distance+Vector3.UP*eye,p+Vector3.UP*focus)
	for i in 5:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://.test/bay/"+label+".png")
	print("SHOT ",label)


func _first() -> void:
	var p := _court(-32,8.5)
	main.city.extra_anchors.append(p)
	main.city.refresh()
	for i in 1800:
		await get_tree().physics_frame
		if main.city.ground_ready(p) and not _hit(p+Vector3.UP,p-Vector3.UP).is_empty():
			break
	await _drop(p)
	for i in 1800:
		if _person(1)!=null:
			break
		await get_tree().physics_frame
	var actor = _person(1)
	_check(actor!=null,"resident on the west cross walk")
	if failed:
		return
	if portraits:
		_camera()
		_check(actor.figure.human!=null,"human skin")
		if failed:
			return
	var start: Vector3 = actor.global_position
	var low := 1000.0
	var high := -1000.0
	var pause := 0
	var reached: Dictionary = {}
	for i in 9600:
		await get_tree().physics_frame
		if not is_instance_valid(actor):
			_check(false,"resident lost")
			return
		var pos: Vector3 = actor.global_position
		var feet: float = pos.y-.85
		low = minf(low,feet)
		high = maxf(high,feet)
		if portraits and i==100:
			await _shot(actor,"ivorywalk",X-Z*.42,3.05,.57,.10)
			await _shot(actor,"ivoryfar",X-Z*.53,16.8,.88,.03)
			_check(actor.figure.human.distant,"distant walking skin")
			await _shot(actor,"ivoryside",X*.28+Z,2.87,.61,.02)
			_check(not actor.figure.human.distant,"close walking skin")
		if pos.distance_to(_court(-7.9,.6,GARDEN+.85))<1.25 and actor.linear_velocity.length()<.2:
			pause += 1
			if portraits and pause==45:
				await _shot(actor,"ivory",X+Z*.18,2.79,.59,.07)
				await _shot(actor,"ivoryface",X+Z*.34,1.42,.69,.47)
				await _shot(actor,"ivorypond",Z-X*.84,4.36,.71,.12)
				await _shot(actor,"ivoryback",Z-X*.84,3.96,.71,.12)
		for j in actor.path.size():
			if not reached.has(j) and pos.distance_to(actor.path[j])<1.10:
				reached[j] = true
				print("BAY544 resident passed ",j," at ",pos)
		if portraits and pause>100:
			break
		if not portraits and reached.size()==actor.path.size() and pos.distance_to(start)<1.0 and i>500:
			break
	_check(low>GARDEN-.10 and high<GARDEN+.14,"feet %.3f to %.3f" % [low,high])
	_check(pause>=90,"paused at pond %d steps" % pause)
	if not portraits:
		_check(reached.size()==actor.path.size() and actor.global_position.distance_to(start)<1.0,
				"circuit %d of %d, back to start" % [reached.size(),actor.path.size()])


func _nearby(numbers: Array, point: Vector3) -> void:
	main.city.extra_anchors.append(point)
	main.city.refresh()
	for i in 1800:
		await get_tree().physics_frame
		if main.city.ground_ready(point) and not _hit(point+Vector3.UP,point-Vector3.UP).is_empty():
			break
	await _drop(point)
	for i in 1800:
		if numbers.all(func(n):return _person(n)!=null):
			return
		await get_tree().physics_frame
	_check(false,"residents missing from %s" % [numbers])


func _meet() -> void:
	await _nearby([1,2],_court(-32,8.5))
	var a = _person(1)
	var b = _person(2)
	_check(a!=null and b!=null,"two walkers from West 1")
	if failed:
		return
	if portraits:
		_camera()
		_check(a.figure.human.style==1 and b.figure.human.style==2,"two outfits")
	var pause := 0
	var close := 1000.0
	var gate := false
	var home := false
	var shared := false
	for i in 13200:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"walkers lost")
			return
		var left: Vector3 = a.global_position
		var right: Vector3 = b.global_position
		if absf(right.y-GARDEN-.85)>.11 or absf(left.y-GARDEN-.85)>.11:
			_check(false,"feet on deck %s and %s" % [left,right])
			return
		if portraits and i==440:
			await _shot(b,"copperwalk",X+Z*.44,3.09,.52,.07)
			await _shot(b,"copperprofile",X+Z*.86,2.27,.54,.29)
		close = minf(close,left.distance_to(right))
		if right.distance_to(_court(-8.05,-.92,GARDEN+.85))<1.3 and b.linear_velocity.length()<.2:
			pause += 1
			if left.distance_to(right)<2.5:
				shared = true
			if portraits and pause==5:
				await _shot(b,"copper",X+Z*.3,2.94,.61,.07)
				await _shot(b,"copperface",X-Z*.34,1.61,.59,.43)
				await _shot(b,"bothresidents",X-Z*.19,4.12,.49,.09)
				await _shot(b,"overlook",Z*.93-X,4.67,.76,.095)
				break
		if not gate and right.distance_to(_court(-.8,-38,GARDEN+.85))<1.1:
			gate = true
			print("BAY544 north doorway ",right)
		if gate and right.distance_to(_court(-32,-2.8,GARDEN+.85))<1.12:
			home = true
			break
	_check(pause>0 and shared,"stood together overlooking pond")
	_check(close>.50,"nearest pass %.3f m" % close)
	if not portraits:
		_check(gate and home,"gate and return")


func _circuits(numbers: Array, limit: int, margin := .135) -> void:
	# Observe replicated transforms as well as the host. Visiting each successive
	# waypoint catches a skipped goal when a shelf or another walker is in the way.
	var steps := {}
	var least := 50.0
	var count := 0
	var worst := 0.0
	for n in numbers:
		steps[n] = 1
	for frame in limit:
		await get_tree().physics_frame
		var watching := []
		for n in numbers:
			var actor = _person(n)
			if actor==null or actor.path.size()<2:
				_check(false,"missing on walk %d" % n)
				return
			var p: Vector3 = actor.global_position
			for q in watching:
				least = minf(least,p.distance_to(q))
			watching.append(p)
			var step: int = steps[n]
			var path: Array = actor.path
			worst = maxf(worst,absf(p.y-path[0].y))
			if step<=path.size() and p.distance_to(path[step%path.size()])<1.16:
				steps[n] += 1
				if step==path.size():
					print("BAY544 resident ",n," back from ",step," stops in ",frame," ticks")
					count += 1
		if count==numbers.size():
			break
	_check(worst<margin,"walk height variation below %.3f m, saw %.3f" % [margin,worst])
	_check(least>.49,"closest pair %.3f m" % least)
	_check(count==numbers.size(),"closed walks %d/%d, next points %s" % [count,numbers.size(),steps])


func _shops() -> void:
	var ids := [3,4]
	await _nearby(ids,_court(-23.58,92.9))
	if failed:
		return
	if not portraits:
		await _circuits(ids,11800)
		return
	_camera()
	var a = _person(3)
	var b = _person(4)
	_check(a.figure.human.style==3 and b.figure.human.style==4,"café and market outfits")
	var seen := {}
	for i in 7000:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"shoppers lost")
			return
		if i==240:
			await _shot(a,"plum",-X+Z*.55,3.35,.67,.07)
			await _shot(b,"mint",X-Z*.45,3.2,.62,.08)
		if i==950:
			await _shot(a,"grocerwalk",-Z+X*.3,3.11,.57,.05)
			await _shot(b,"cafewalk",Z-X*.32,3.36,.59,.08)
		if b.arrived and b.path_i==3 and not seen.has("coffee"):
			seen.coffee = true
			await _shot(b,"coffeeorder",-Z+X*.64,3.44,.62,.08)
			await _shot(b,"coffeecounter",Z-X*.38,3.15,.76,.22)
		if a.arrived and a.path_i==3 and not seen.has("bread"):
			seen.bread = true
			await _shot(a,"breadorder",Z+X*.56,3.29,.60,.14)
			await _shot(a,"breadcounter",-Z+X*.55,3.34,.71,.24)
		if a.path_i==4 and not seen.has("shelf"):
			seen.shelf = true
			await _shot(a,"plumaisle",Z+X*.3,3.56,.61,.14)
		if a.arrived and a.path_i==8 and not seen.has("tables"):
			seen.tables = true
			await _shot(a,"plumcoffee",-X+Z*.38,3.47,.62,.13)
			break
	_check(seen.size()==4,"counter stops and turns %s" % [seen])


func _river_room() -> void:
	var ids := [5,6]
	await _nearby(ids,Vector3(6441.47,GARDEN,-5211.91))
	if failed:
		return
	if not portraits:
		await _circuits(ids,15600)
		return
	_camera()
	var a = _person(5)
	var b = _person(6)
	var x := Vector3.RIGHT
	var z := Vector3.BACK
	_check(a.figure.human.style==5 and b.figure.human.style==6,"clothes on the crossing")
	var seen := {}
	for i in 7160:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"lounge residents lost")
			return
		if i==226:
			await _shot(a,"jadewalk",x-z*.25,3.34,.55,.1)
			await _shot(b,"linenwalk",-x-z*.28,3.29,.45,.08)
		if a.path_i==3 and a.global_position.z>-5196 and not seen.has("door"):
			seen.door = true
			await _shot(a,"loungedoor",z-x*.19,4.64,.67,.04)
			await _shot(b,"linen",z-x*.34,3.09,.58,.06)
		if a.arrived and a.path_i==4 and not seen.has("glass"):
			seen.glass = true
			for t in 36:
				await get_tree().physics_frame
			await _shot(a,"rivergaze",-z+x*.53,3.13,.58,.14)
			await _shot(a,"jade",x+z*.21,2.97,.59,.12)
		if b.arrived and b.path_i==5 and not seen.has("table"):
			seen.table = true
			for t in 36:
				await get_tree().physics_frame
			await _shot(b,"linenlibrary",-z+x*.27,3.09,.58,.08)
			await _shot(b,"linenreader",x-z*.42,2.97,.54,.07)
		if seen.size()==3:
			break
	_check(seen.size()==3,"from the two private landings to the window and table")


func _upper() -> void:
	var ids := [7,8]
	var eye := Vector3(6501.69+6.5,GARDEN+25.4,-4890+2.11)
	await _nearby(ids,eye)
	if failed:
		return
	if not portraits:
		await _circuits(ids,19100)
		return
	_camera()
	var a = _person(7)
	var b = _person(8)
	var x := Vector3.RIGHT
	var z := Vector3.BACK
	_check(a.figure.human.style==7 and b.figure.human.style==8,"top gallery outfits")
	var seen := {}
	for i in 8800:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"top floor residents lost")
			return
		if i==220:
			await _shot(a,"poppy",-x+z*.39,3.22,.51,.04)
			await _shot(b,"port",x+z*.35,3.08,.47,.05)
		if a.path_i==2 and a.global_position.z<eye.z-14 and not seen.has("door"):
			seen.door = true
			await _shot(a,"sixthdoor",-z+x*.36,3.58,.61,.08)
		if b.arrived and b.path_i==3 and not seen.has("window"):
			seen.window = true
			for t in 35:
				await get_tree().physics_frame
			await _shot(b,"portglass",z-x*.8,4.57,.68,.01)
			await _shot(b,"portside",x-z*.24,3.16,.52,.1)
		if a.arrived and a.path_i==5 and not seen.has("poppy"):
			seen.poppy = true
			for t in 35:
				await get_tree().physics_frame
			await _shot(a,"poppyglass",z+x*.46,3.83,.58,.11)
			await _shot(a,"poppyside",x-z*.25,3.41,.55,.12)
		if b.arrived and b.path_i==8 and not seen.has("table"):
			seen.table = true
			await _shot(b,"porttable",z-x*.35,3.14,.61,.07)
			break
	_check(seen.size()==4,"sixth floor from gallery to north view and table %s" % [seen])


func _east_court() -> void:
	var ids := [9,10]
	await _nearby(ids,_court(32.96,7.8)+Vector3.RIGHT*500)
	if failed:
		return
	if not portraits:
		await _circuits(ids,16400)
		return
	_camera()
	var a = _person(9)
	var b = _person(10)
	_check(a.figure.human.style==9 and b.figure.human.style==10,"east garden outfits")
	for i in 2100:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"east garden residents lost")
			return
		if i==115:
			await _shot(b,"court",-Z-X*.45,3.06,.50,.08)
			await _shot(b,"courtside",-Z+X*.71,3.55,.43,.09)
			await _shot(a,"silk",-X+Z*.45,3.21,.52,.04)
		if a.arrived and a.path_i==2:
			for j in 40:
				await get_tree().physics_frame
			await _shot(a,"pearls",-X-Z*.32,2.85,.62,.10)
			await _shot(a,"resort",Z+X*.53,4.54,.53,.09)
			await _shot(a,"resortpond",Z+X*.68,7.91,1.85,.23)
			return
	_check(false,"missed the pond")


func _east_market() -> void:
	var ids := [11,12]
	await _nearby(ids,_court(24.5,92.9)+Vector3.RIGHT*500)
	if failed:
		return
	if not portraits:
		await _circuits(ids,9000)
		return
	_camera()
	var a = _person(11)
	var b = _person(12)
	_check(a.figure.human.style==11 and b.figure.human.style==12,"east shop outfits")
	var seen := {}
	for i in 5180:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"east shoppers lost")
			return
		if i==218:
			await _shot(a,"cloud",-X+Z*.49,3.32,.52,.04)
			await _shot(b,"honey",X+Z*.46,3.18,.57,.06)
		if a.arrived and a.path_i==3 and not seen.has("grocery"):
			seen.grocery = true
			await _shot(a,"cloudorder",Z+X*.63,3.54,.53,.09)
		if b.arrived and b.path_i==3 and not seen.has("coffee"):
			seen.coffee = true
			await _shot(b,"honeyorder",-Z+X*.49,3.64,.62,.08)
			await _shot(b,"honeycounter",Z-X*.37,3.22,.68,.19)
		if a.arrived and a.path_i==5 and not seen.has("shelf"):
			seen.shelf = true
			await _shot(a,"cloudaisle",X+Z*.31,3.58,.52,.07)
			await _shot(a,"cloudshelf",-X+Z*.43,3.42,.62,.13)
		if b.arrived and b.path_i==5 and not seen.has("table"):
			seen.table = true
			await _shot(b,"honeytable",X-Z*.35,3.67,.54,.05)
			await _shot(b,"honeywindow",-X+Z*.18,3.54,.63,.12)
		if seen.size()==4:
			break
	_check(seen.size()==4,"both counters, aisle and table %s" % [seen])


func _from_home() -> void:
	var ids := [13,14]
	var mid := _court(8.11,310)
	await _nearby(ids,mid)
	if failed:
		return
	if not portraits:
		await _circuits(ids,24300)
		return
	_camera()
	var a = _person(13)
	var b = _person(14)
	_check(a.figure.human.style==13 and b.figure.human.style==14,"two neighbours in West 3")
	var seen := {}
	for i in 11520:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"lost resident leaving home")
			return
		if i==8:
			await _shot(a,"guavadoor",-X+Z*.08,3.64,.64,.11)
			await _shot(b,"irisdoor",-X+Z*.045,5.06,.55,.12)
		if i==590:
			await _shot(a,"guava",-Z+X*.51,3.07,.55,.06)
			await _shot(b,"iris",Z-X*.49,3.14,.57,.07)
		if b.path_i==5 and not seen.has("path"):
			seen.path = true
			await _shot(b,"iristrees",X-Z*.38,3.52,.42,.11)
		if a.path_i==6 and not seen.has("path2"):
			seen.path2 = true
			await _shot(a,"guavapath",Z+X*.48,3.23,.58,.09)
		if a.arrived and a.path_i==8 and b.arrived and b.path_i==8 and not seen.has("pond"):
			seen.pond = true
			await _shot(a,"guavapond",X-Z*.48,3.28,.58,.1)
			await _shot(a,"opposite",-X+Z*.52,4.71,.61,.08)
			await _shot(b,"irissilk",-X-Z*.51,3.02,.68,.12)
			await _shot(b,"irispond",X-Z*.76,4.92,.76,.18)
			break
	_check(seen.size()==3,"home to the trees and pond %s" % [seen])


func _friends() -> void:
	var ids := [15,16]
	await _nearby(ids,_court(-28,290)+Vector3.RIGHT*500)
	if failed:
		return
	var a = _person(15)
	var b = _person(16)
	if portraits:
		_camera()
		_check(a.figure.human.style==15 and b.figure.human.style==16,"two tracksuits")
	var corner := 1
	var steps := 0
	var close := 0
	var first_talk := -1
	var worst := 0.0
	var gap := 0.0
	var host := multiplayer.is_server()
	for frame in 21400:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"missing friend")
			return
		var p: Vector3 = a.global_position
		var q: Vector3 = b.global_position
		var d := p.distance_to(q)
		worst = maxf(worst,maxf(absf(p.y-GARDEN-.85),absf(q.y-GARDEN-.85)))
		gap = maxf(gap,d)
		steps += 1
		if d<1.42:
			close += 1
		if portraits and frame==259:
			await _shot(a,"trackpair",-Z+X*.36,4.03,.54,.08)
			await _shot(b,"trackside",-Z-X*.45,3.48,.57,.12)
		if first_talk<0 and a.pose=="talk" and b.pose=="talk":
			first_talk = frame
			if portraits:
				for t in 60:
					await get_tree().physics_frame
				var side: Vector3 = b.global_position-a.global_position
				side.y = 0
				var ahead := Vector3.UP.cross(side.normalized())
				await _shot(a,"trackchat",ahead+side*.31,3.21,.56,.12)
				await _shot(b,"tracktalk",-ahead-side*.61,3.38,.62,.15)
				break
		var i: int = corner%a.path.size()
		if p.distance_to(a.path[i])<1.16 and q.distance_to(b.path[i])<1.84:
			corner += 1
			if corner>a.path.size():
				break
	if host:
		_check(b.party_leader==a,"still together")
	_check(first_talk>=0,"conversation at tick %d" % first_talk)
	_check(worst<.135 and gap<2.6,"height %.3f m, gap %.3f m" % [worst,gap])
	_check(close>.94*steps,"beside each other %d of %d" % [close,steps])
	if not portraits:
		_check(corner>a.path.size(),"full lap, next point %d" % corner)


func _west_arcade() -> void:
	var ids := [17,18]
	await _nearby(ids,_court(-3,388))
	if failed:
		return
	if not portraits:
		await _circuits(ids,24100)
		return
	_camera()
	var a = _person(17)
	var b = _person(18)
	_check(a.figure.human.style==17 and b.figure.human.style==18,"the west arcade")
	var seen := {}
	for i in 11400:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"lost an arcade walker")
			return
		if i==10:
			await _shot(a,"foliohome",X+Z*.04,4.86,.58,.10)
			await _shot(b,"claret",Z+X*.32,3.16,.54,.09)
		if i==672:
			await _shot(a,"moss",-Z+X*.48,3.22,.6,.09)
			await _shot(b,"winestore",Z-X*.38,3.47,.56,.13)
		if b.path_i==5 and not seen.has("exit"):
			seen.exit = true
			await _shot(b,"claretwalk",Z-X*.49,3.62,.62,.09)
		if a.arrived and a.path_i==5 and not seen.has("coffee"):
			seen.coffee = true
			await _shot(a,"foliobar",-Z+X*.61,4.19,.69,.07)
			await _shot(a,"folio",-X+Z*.52,3.12,.59,.12)
		if a.arrived and a.path_i==7 and not seen.has("seat"):
			seen.seat = true
			await _shot(a,"foliobook",-X+Z*.27,3.63,.56,.04)
		if b.arrived and b.path_i==9 and not seen.has("water"):
			seen.water = true
			print("BAY544 pond from the grocer in ",i," ticks")
			await _shot(b,"claretpond",-X-Z*.24,3.13,.57,.12)
			await _shot(b,"claretview",Z+X*.76,4.1,.61,.11)
		if seen.size()==4:
			break
	_check(seen.size()==4,"both west doors and stops %s" % [seen])


func _east_arcade() -> void:
	var ids := [19,20]
	await _nearby(ids,_court(3,388)+Vector3.RIGHT*500)
	if failed:
		return
	if not portraits:
		await _circuits(ids,24700)
		return
	_camera()
	var a = _person(19)
	var b = _person(20)
	_check(a.figure.human.style==19 and b.figure.human.style==20,"two east suits")
	var seen := {}
	for i in 12100:
		await get_tree().physics_frame
		if not is_instance_valid(a) or not is_instance_valid(b):
			_check(false,"lost a resident from East 4")
			return
		if i==8:
			await _shot(a,"duskdoor",X+Z*.06,3.93,.6,.09)
			await _shot(b,"sandpond",-X+Z*.43,3.31,.57,.05)
			await _shot(b,"sandleave",Z-X*.28,4.28,.59,.08)
		if i==640:
			await _shot(a,"dusk",-Z-X*.42,3.29,.59,.11)
			await _shot(b,"sand",-X+Z*.41,3.15,.58,.11)
		if a.arrived and a.path_i==5 and not seen.has("east"):
			seen.east = true
			await _shot(a,"duskcoffee",-Z-X*.57,4.11,.59,.08)
			await _shot(a,"duskbar",X+Z*.47,3.01,.62,.15)
		if a.arrived and a.path_i==7 and not seen.has("table"):
			seen.table = true
			await _shot(a,"duskbook",X+Z*.17,3.31,.52,.1)
			await _shot(a,"dusktable",-X-Z*.38,3.54,.62,.06)
		if b.arrived and b.path_i==9 and not seen.has("west"):
			seen.west = true
			await _shot(b,"sandbar",Z-X*.38,3.04,.62,.16)
			await _shot(b,"sandbook",-X+Z*.47,3.54,.56,.09)
		if seen.size()==3:
			break
	_check(seen.size()==3,"east and west café stops %s" % [seen])


func _ready() -> void:
	if "--visit-check" in OS.get_cmdline_user_args():
		get_node("/root/Net").no_capture = true
	super()


func _visit(check: bool, hall = null) -> void:
	# Entry point for local review. Keep the game's own player, input and
	# camera. Once the court is live only the player keeps it loaded.
	var point := Vector3(6255.6,59.75,-5208.7) if hall else _court(-32.88,-4.33)
	await _nearby([] if hall else [1,2],point)
	main.city.extra_anchors.erase(point)
	main.city.refresh()
	if failed:
		return
	var ahead := -X if hall else (X+Z*.181).normalized()
	me.rotation.y = atan2(-ahead.x,-ahead.z)
	me.pitch = -.032
	if me.pivot!=null:
		me.pivot.rotation.x = me.pitch
	if not check:
		return
	if hall:
		await preload("res://tools/branches_hall_test.gd").new().run(self,hall)
		return
	for step in 90:
		await get_tree().physics_frame
	_check(not me.auto_move and me.is_on_floor(),"ready on garden path")
	_check(main.city.extra_anchors.is_empty(),"review anchor released")
	_check(not main.world_save.keep,"preview has no persistent world")
	if me.cam!=null:
		_check(get_viewport().get_camera_3d()==me.cam,"normal player camera")
		for i in 8:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://.test/bay/visit.png")
		print("SHOT visit")
	if not failed:
		await _walk_to(_court(-8.12,.15),"walk past the two neighbours to the water")


func _tap_button(code: Key) -> void:
	var key := InputEventKey.new()
	key.keycode = code
	key.pressed = true
	Input.parse_input_event(key)
	await get_tree().physics_frame
	key = key.duplicate()
	key.pressed = false
	Input.parse_input_event(key)
	await get_tree().physics_frame


func _wait_landing(visit, floor_id: int, label: String) -> void:
	var peak := -120.0
	var bus := AudioServer.get_bus_index("Foley")
	for tick in 2700:
		await get_tree().physics_frame
		if visit.opening>0 and visit.level==floor_id and bus!=-1:
			peak = maxf(peak,maxf(AudioServer.get_bus_peak_volume_left_db(bus,0),
					AudioServer.get_bus_peak_volume_right_db(bus,0)))
		if visit.level==floor_id and visit.opening==1:
			break
	_check(is_instance_valid(visit.cab) and visit.level==floor_id and visit.opening==1,
			"%s open, Foley peak %.1f dB" % [label,peak])


func _visit_links(visit) -> void:
	# Call both west cars in succession. The abandoned call must not
	# unlock unattended doors or monopolise the second arrival.
	var y := GARDEN+2*5.08
	var landing := _court(-55.5,-51.65,y)
	await _nearby([],landing)
	main.city.extra_anchors.erase(landing)
	if failed:
		return
	var first = visit.cab
	_check(is_instance_valid(first) and visit.trips.has(first),"west A summoned from floor 3")
	if failed:
		return
	await _walk_to(_court(-55.5,-46.35,y),"change queues on 3")
	_check(visit.trips.size()==2 and visit.cab!=first,"B responds while A is coming")
	if failed:
		return
	await _wait_landing(visit,3,"west B")
	_check(absf(first.car.global_position.y-y)<.03 and
			first.doors.all(func(d):return not d.shape.disabled),"A parked on 3 with every door closed")
	await _walk_to(_court(-50.65,-46.35,y),"step into B")
	if failed:
		return
	for press in 3:
		await _tap_button(KEY_DOWN)
	await _tap_button(KEY_ENTER)
	await _wait_landing(visit,0,"station")
	await _walk_to(_court(-55.5,-46.35,PLATFORM),"out at station")
	if failed:
		return

	# North crossing, west estate. The gallery has a door only at 1.
	var private_car := Vector3(6446.47-58,GARDEN,-5210+4.5)
	var entry := private_car-Vector3.BACK*4.5-Vector3.RIGHT*6
	await _nearby([],entry)
	main.city.extra_anchors.erase(entry)
	if failed:
		return
	await _walk_to(private_car-Vector3.BACK*4.5,"along north crossing")
	if failed:
		return
	await _walk_to(private_car-Vector3.BACK*2.2,"approach from gallery")
	await _wait_landing(visit,0,"estate")
	if failed:
		return
	_check(visit.cab.through_car and not visit.cab.has_node("Door5"),"no upper gallery door")
	await _walk_to(private_car,"board from shared gallery")
	if failed:
		return
	await _tap_button(KEY_DOWN)
	await _tap_button(KEY_ENTER)
	await _wait_landing(visit,5,"estate foyer")
	if failed:
		return
	var top := private_car+Vector3.UP*25.4
	var at := top+Vector3.UP*1.1
	_check(not _hit(at,at-Vector3.BACK*1.75).is_empty() and
			_hit(at,at+Vector3.BACK*2.1).is_empty(),"solid rear, foyer only")
	await _walk_to(top+Vector3.BACK*3.5,"step into private foyer on 6")
	for p: Vector2 in [Vector2(-58,12.7),Vector2(-46,12.7),Vector2(-46,9),Vector2(-45.3,9),
			Vector2(-45.3,0),Vector2(-148.5,0),Vector2(-148.5,8.8)]:
		if failed:
			return
		await _walk_to(Vector3(6446.47+p.x,top.y,-5210+p.y),"walk to shared lift")
	if failed:
		return
	await _wait_landing(visit,5,"shared lift on 6")
	if failed:
		return
	var shared := Vector3(6446.47-148.5,top.y,-5210+11.19)
	await _walk_to(shared,"board from upper landing")
	if failed:
		return
	await _tap_button(KEY_UP)
	await _tap_button(KEY_ENTER)
	await _wait_landing(visit,0,"shared lift on 1")
	if failed:
		return
	await _walk_to(Vector3(shared.x,GARDEN,-5210+7),"walk out to shared gallery")


func _check_visit(visit) -> void:
	# Cross the pond under the actual movement rules and leave without jumping.
	_check(main.city.water_depth_at(_court(0,0,PLATFORM))<0,"station below pond dry")
	_check(absf(main.city.water_depth_at(_court(0,0,48.69))-.81)<.005,"81 cm at liner")
	_check(main.city.water_depth_at(_court(7.1,0,48.69))<0,"dry beyond basin")
	if failed:
		return
	var low := GARDEN
	var deepest := 0.0
	var wake := false
	me.rotation.y = atan2(-X.x,-X.z)
	me.auto_move = true
	for tick in 1100:
		await get_tree().physics_frame
		low = minf(low,me.global_position.y)
		deepest = maxf(deepest,me.water_depth())
		wake = wake or visit.wet and visit.wave!=null
		if X.dot(me.global_position-_court(0,0))>7.85:
			break
	me.auto_move = false
	_check(absf(low-48.69)<.05 and absf(deepest-.81)<.05 and wake,"wade across pond and disturb water")
	_check(me.global_position.distance_to(_court(7.9,.15))<.22 and not visit.wet,"walk out on opposite path")
	if failed:
		return
	await _drop(_court(-55.5,-51.65))
	for step in 180:
		await get_tree().physics_frame
		if visit.opening>=1:
			break
	_check(visit.opening>=1 and visit.level==1,"garden lift opens on approach, wait %.2f s" % visit.travel)
	_check(visit.travel<.01,"car parks at garden after streaming")
	if failed:
		return
	await _walk_to(_court(-50.65,-51.65),"walk into northwest A")
	_check(visit._inside(),"inside car")
	if failed:
		return
	for i in 11:
		await _tap_button(KEY_UP)
	await _tap_button(KEY_ENTER)
	_check(visit.target==12 and visit.riding,"request top floor")
	if failed:
		return
	var separation := 0.0
	for step in 2800:
		await get_tree().physics_frame
		separation = maxf(separation,absf(me.global_position.y-visit.cab.car.global_position.y))
		if visit.level==12 and visit.opening>=1:
			break
	_check(visit.level==12 and visit.opening>=1 and separation<.15,"arrived L12, max separation %.3f m" % separation)
	if failed:
		return
	var back := _court(-50.65,-51.65,106.47)
	_check(not _hit(back,back+X*1.6).is_empty(),"rear wall solid")
	_check(visit.cab.doors.filter(func(d):return not d.shape.disabled).size()==visit.cab.doors.size()-1,"only landing door released")
	await _walk_to(_court(-55.5,-51.65,105.47),"walk onto L12")
	# Check both sill approaches on each side of the new planting.
	var clear := 0
	for side in [-1,1]:
		for end in [-1,1]:
			for i in 12:
				var y := GARDEN+5.08*i
				var pier := _court(side*55,end*49,y+.38)
				if _hit(pier,pier-X*side*.75).is_empty():
					continue
				for z in [46.35,51.65]:
					var p := _court(side*56,end*z,y+1)
					if _hit(p,p-X*side*2.25).is_empty():
						clear += 1
	_check(clear==96,"West 1 planting present and %d clear approaches" % clear)
	if me.cam!=null:
		var eye := Camera3D.new()
		add_child(eye)
		eye.make_current()
		for floor_id: int in [1,12]:
			var height := GARDEN+5.08*(floor_id-1)+1.63
			# The upper apartment wall steps in to u=-57.
			var camera_point := _court(-56.74 if floor_id==12 else -59.7,-50.25,height)
			var focus := _court(-54.45,-49,height)
			_check(_hit(camera_point,focus).is_empty(),"line of sight to lift planting on %d" % floor_id)
			eye.look_at_from_position(camera_point,focus)
			for i in 6:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("res://.test/bay/living_pier_%d.png" % floor_id)
		me.cam.make_current()
		eye.queue_free()
	var landing := _court(55.5,131,105.47)
	await _nearby([],landing)
	main.city.extra_anchors.erase(landing)
	for v in [126.8,131.65,134.65]:
		var a := _court(55.5,v,106.02)
		_check(not _hit(a,a+2*X).is_empty(),"river guard %.2f" % v)
	var turn := _court(55.5,121,106.02)
	_check(not _hit(turn,turn-2*Z).is_empty(),"transverse guard at setback")
	_check(_hit(turn,turn+15*Z).is_empty(),"landing passage clear")


func _view(label: String, at: Vector3, towards: Vector3) -> void:
	lens.look_at_from_position(at,towards)
	for i in 8:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://.test/bay/"+label+".png")
	print("SHOT ",label)


func _tour_visit() -> void:
	var point := _court(-60,-19)
	await _nearby([21,22],point)
	main.city.extra_anchors.erase(point)
	if failed:
		return
	_check(_person(21).has_node("ServiceMotor") and _person(22).has_node("ServiceMotor"),"service androids in West 1")
	if me.cam!=null:
		_camera()
		lens.fov = 65
		await _view("porch",_court(-60,-15,51.32),_court(-55,-10.6,50.85))
		await _view("sunroom",_inside("A",Vector2(8.1,9.6))+Vector3.UP*1.58,
				_inside("A",Vector2(11.2,15))+Vector3.UP*1.17)
		await _view("stairs",_court(-45.94,-53.75,51.15),_court(-45.94,-47.4,52.06))
		await _view("bank",_court(-14,1,51.23),_court(1,-12,49.65))
		await _view("cedar",_court(-11,-30,51.22),_court(1,-40,52.4))
	await _walk_to(_court(-60,-10.6),"along west porches")
	await _walk_to(_court(-52,-10.6),"through garden home entry")
	await _walk_to(_court(-60,-10.6),"back out to gallery")
	if failed:
		return
	await _circuits([21,22],5300)
	if me.cam!=null and not failed:
		var east := 500*Vector3.RIGHT
		# The HUD rounds to metres. Its displayed point is 3 cm
		# inside the glass itself. Approach from the floor as a player does.
		var edge := _court(1.236,575.058,74.99)+east
		point = edge-Vector3.BACK*1.5
		await _nearby([],point)
		main.city.extra_anchors.erase(point)
		_check(not _hit(point+Vector3.UP*.6,edge+Vector3.UP*.6+Vector3.BACK).is_empty(),"East 4 terrace rail")
		me.rotation.y = PI
		me.auto_move = true
		for i in 60:
			await get_tree().physics_frame
		me.auto_move = false
		var inset: float = edge.z-me.global_position.z
		_check(inset>.20 and inset<.6 and absf(me.global_position.y-edge.y)<.03,
				"walk against rail at 6778, -4744 and stay on deck, inset %.2f m" % inset)
		for i in 24:
			await get_tree().physics_frame
		# Offset the review lens past the shoulder. The normal player
		# camera handles hiding the head itself.
		await _view("bend",me.global_position+Vector3.LEFT*.65+Vector3.UP*1.6,_court(-9,583,74.99)+east)
		await _view("terrace",_court(-12,568,76.55)+east,_court(-2,575,75.87)+east)
		await _view("seat",_court(1.2,573.4,76.55)+east,_court(-2.06,570.65,75.61)+east)


var observed := {}
var walked := 0.0


func _part(label: String, points: Array, expected: Array, east := false) -> void:
	for point in points:
		if failed:
			return
		var destination: Vector3 = point if point is Vector3 else _court(point.x,point.y)
		if east and point is Vector2:
			destination += Vector3.RIGHT*500
		walked += destination.distance_to(me.global_position)
		await _walk_to(destination,label)
	if failed:
		return
	for frame in 180:
		await get_tree().physics_frame
		if expected.all(func(n):return _person(n)!=null):
			break
	var here := {}
	for npc in main.entities.get_children():
		var id: int = npc.get_meta("data",{}).get("branches",0)
		if not id or npc.is_queued_for_deletion():
			continue
		if here.has(id):
			_check(false,"duplicate resident %d in %s" % [id,label])
			return
		here[id] = npc.get_instance_id()
		observed[id] = true
	_check(expected.all(func(n):return here.has(n)),"residents at %s %s" % [label,here.keys()])


func _round_trip() -> void:
	# No extra anchors beyond the initial spawn. Walk the public circuit
	# around the river and visit all eight courts on the way.
	await _visit(false)
	if failed:
		return
	var original: int = _person(1).get_instance_id()
	await _part("West 1",[Vector2(-32.88,31.46),Vector2(0,31.46)],[1,2])
	await _part("school",[Vector2(0,90),Vector2(0,148)],[3,4])
	await _part("West 3",[Vector2(31,148),Vector2(31,212),Vector2(0,212),
			Vector2(0,268),Vector2(31,268),Vector2(31,332)],[13,14])
	await _part("West 4",[Vector2(0,332),Vector2(0,390),Vector2(0,448)],[17,18])
	await _part("south arch",[Vector2(0,422.25),Vector2(60,422.25),Vector2(60,437.022),
			Vector3(6501.69,GARDEN,-4890)],[7,8])
	await _part("East 4",[Vector2(-60,416.382),Vector2(-60,422.25),Vector2(0,422.25),
			Vector2(0,448)],[19,20],true)
	await _part("East 3",[Vector2(0,390),Vector2(0,332),Vector2(30.83,332),
			Vector2(30.83,268)],[15,16],true)
	await _part("East 2",[Vector2(0,268),Vector2(0,212),Vector2(-31,212),
			Vector2(-31,148),Vector2(0,148),Vector2(0,90)],[11,12],true)
	await _part("East 1",[Vector2(0,32)],[9,10],true)
	await _part("north arch",[Vector2(0,89.88),Vector2(-60,89.88),Vector2(-60,91.683),
			Vector3(6446.47,GARDEN,-5210)],[5,6],true)
	await _part("return to West 1",[Vector2(60,112.323),Vector2(60,62.5),Vector2(0,62.5),
			Vector2(0,32),Vector2(-32.88,32),Vector2(-32.88,-4.33)],[1,2])
	if failed:
		return
	_check(main.city.extra_anchors.is_empty(),"only player streaming")
	_check(_person(1).get_instance_id()!=original,"West 1 unloaded and returned")
	_check(observed.size()==20,"%d residents over %.2f m on foot" % [observed.size(),walked])


func _listen() -> void:
	# Record the game's own stereo mix at the normal camera. No system input.
	var recorder := AudioEffectRecord.new()
	var slot := AudioServer.get_bus_effect_count(0)
	AudioServer.add_bus_effect(0,recorder)
	var garden = main.find_child("GardenSound",true,false)
	_check(garden!=null and garden.walkers.size()==4,"West 1 has four local walkers")
	if failed:
		AudioServer.remove_bus_effect(0,slot)
		return
	var sites := {"garden":_court(-32.88,-4.33), "home":_court(-59,-15.8),
		"lift":_court(-56.7,-51.65), "upper":_court(-60,-10.6,59.75),
		"staff":_court(-61.15,-10.6)}
	for label in sites:
		if failed:
			break
		if label!="garden":
			await _drop(sites[label])
		if failed:
			break
		me.rotation.y = atan2(-X.x,-X.z)
		await get_tree().physics_frame
		if label=="staff":
			# The steward walks a circuit and pauses at the two doorways.
			var worker = garden.walkers[2].route
			for i in 3200:
				if is_instance_valid(worker.actor) and worker.wait<=0 and worker.target in [0,1] and \
						worker.actor.global_position.distance_to(_court(-57,-10.6))<2.6:
					break
				await get_tree().physics_frame
			_check(is_instance_valid(worker.actor) and worker.target in [0,1],
					"steward returning to porch, stop %d" % worker.target)
		recorder.set_recording_active(true)
		match label:
			"garden":
				await get_tree().create_timer(2.5).timeout
				await _walk_to(_court(-8.12,.15),"pass neighbours by the pond")
				_check(me.footsteps.last=="branches_stone","garden footfall "+me.footsteps.last)
			"home":
				await _walk_to(_court(-59,-10.6),"approach the porch")
				await get_tree().create_timer(3.5).timeout
				await _walk_to(_court(-52,-10.6),"enter garden home")
				_check(me.footsteps.last=="branches_wood","apartment footfall "+me.footsteps.last)
			"lift":
				await _walk_to(_court(-54.5,-51.65),"call the west car")
				await get_tree().create_timer(1.3).timeout
				await _walk_to(_court(-50.65,-51.65),"enter lift")
				var floor_type: String = me.footsteps.get_script().surface_at(
						main,me.get_world_3d().direct_space_state,me.global_position,me)
				_check(floor_type=="branches_stone","car footfall "+floor_type)
				await _tap_button(KEY_UP)
				await _tap_button(KEY_ENTER)
				await get_tree().create_timer(1.65).timeout
				var car = main.find_child("LiftDrive",true,false)
				_check(car!=null and car.playing,"lift motor on during travel")
				await get_tree().create_timer(3.6).timeout
				_check(car!=null and not car.playing and absf(me.global_position.y-54.67)<.08,
						"lift motor off at 2")
			"staff":
				var cue := false
				var mods := get_node("/root/Mods")
				var work: AudioStream = mods.sound(mods.dir_of("base").path_join("sounds/branches/branches_service.wav"))
				for i in 260:
					await get_tree().physics_frame
					for voice in garden.get_children():
						if voice is AudioStreamPlayer3D and voice.stream==work and voice.playing:
							cue = true
				_check(cue and garden.walkers[2].paused,"work sound while steward pauses at porch")
		if label!="staff":
			await get_tree().create_timer(5.0 if label in ["home","garden"] else 2.0).timeout
		if label=="upper":
			_check(garden.sources.all(func(s):return not s.voice.playing),"garden muted above the floor")
		recorder.set_recording_active(false)
		var take := recorder.get_recording()
		_check(take!=null and take.get_length()>1 and
				take.save_to_wav(ProjectSettings.globalize_path("res://.test/bay/"+label+".wav"))==OK,
				"record listener at "+label)
	AudioServer.remove_bus_effect(0,slot)


func _run() -> void:
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	me = main.local_player()
	portraits = "--portraits" in OS.get_cmdline_user_args()
	if "--round-trip" in OS.get_cmdline_user_args():
		await _round_trip()
	elif "--visit" in OS.get_cmdline_user_args():
		var check := "--visit-check" in OS.get_cmdline_user_args()
		var visit
		var hall
		if "--solo" in OS.get_cmdline_user_args():
			visit = preload("res://tools/branches_visit.gd").new()
			add_child(visit)
			visit.start(main,me)
			# The block carries the hall crowd now (branches_w1.tscn, Hall). Use it
			# when it has loaded, so there is never a second crowd.
			var gathering = get_tree().get_first_node_in_group("branches_hall")
			if gathering == null:
				gathering = preload("res://mods/base/sets/branches_hall.gd").new()
				add_child(gathering)
				gathering.global_transform = Transform3D(Basis(X,Vector3.UP,Z),_court(0,90,59.75))
			gathering.player = me
			if "--visit-hall" in OS.get_cmdline_user_args():
				hall = gathering
		var listen := check and "--visit-sound" in OS.get_cmdline_user_args()
		if "--visit-shore" in OS.get_cmdline_user_args() or "--visit-river" in OS.get_cmdline_user_args():
			await preload("res://tools/branches_shore_test.gd").new().run(self,check,"--visit-river" in OS.get_cmdline_user_args())
		else:
			await _visit(check and not listen,hall)
		if listen and not failed:
			await _listen()
		if check and "--solo" in OS.get_cmdline_user_args():
			_check(get_node("/root/Rules").get_value("base:teleport",false),"map teleport available")
			if main.night_look!=null:
				_check(not main.night_look.shimmer.visible,"heat shimmer off")
			if not failed and "--visit-lift" in OS.get_cmdline_user_args():
				await _check_visit(visit)
			if not failed and "--visit-links" in OS.get_cmdline_user_args():
				await _visit_links(visit)
			if not failed and "--visit-tour" in OS.get_cmdline_user_args():
				await _tour_visit()
		if not check:
			return
	elif "--east-end" in OS.get_cmdline_user_args():
		await _east_arcade()
	elif "--west-end" in OS.get_cmdline_user_args():
		await _west_arcade()
	elif "--friends" in OS.get_cmdline_user_args():
		await _friends()
	elif "--neighbours" in OS.get_cmdline_user_args():
		await _from_home()
	elif "--market" in OS.get_cmdline_user_args():
		await _east_market()
	elif "--east" in OS.get_cmdline_user_args():
		await _east_court()
	elif "--upper" in OS.get_cmdline_user_args():
		await _upper()
	elif "--lounge" in OS.get_cmdline_user_args():
		await _river_room()
	elif "--shops" in OS.get_cmdline_user_args():
		await _shops()
	elif "--pair" in OS.get_cmdline_user_args():
		await _meet()
	else:
		await _first()
	print("BAY544: %s" % ("PASS" if failed==0 else "FAIL"))
	get_tree().quit(0 if failed==0 else 1)
