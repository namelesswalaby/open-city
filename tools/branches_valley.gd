extends "res://tools/branches_w1.gd"
## Sheet 03. Run tools/branches_valley.tscn in the region as host and guest.
## Survey coordinates below use the West 1 pond, looking downstream.

var south := false
var east_estate := false
var span_flat := false


func _inside(flat: String, p: Vector2, y: float = GARDEN) -> Vector3:
	if span_flat and flat=="B":
		var d := -1 if east_estate else 1
		return _bridge(d*(p.x-114),d*(p.y+11),y+5*5.08)
	return super._inside(flat,p,y)


func _span_family() -> void:
	var door := _inside("B",Vector2(13.6,-11))
	await _drop(door)
	await _family_rooms()
	if not failed:
		await _walk_to(door,"family to crossing gallery")


func _path(points: Array, label: String) -> void:
	for point: Vector2 in points:
		if failed:
			return
		await _walk_to(_court(point.x,point.y),label)


func _pads(site: String) -> void:
	var f := FileAccess.open("res://staging/chatgpt/branches_foundation_pads.csv", FileAccess.READ)
	if f == null:
		_check(false,"cannot read survey")
		return
	var count := 0
	while not f.eof_reached():
		var r := f.get_csv_line()
		if r.size() != 9 or r[0] != site:
			continue
		var p := Vector3(float(r[4]),0,float(r[5])) + X
		var low := float(r[8])
		var pad := _hit(p+Vector3.UP*(low-.25),p+Vector3.UP*(low+.15))
		var top := _hit(p+Vector3.UP*34.70,p+Vector3.UP*34.0)
		if absf(pad.get("position",D6).y-low) < .008 and absf(top.get("position",D6).y-PLATFORM) < .006:
			count += 1
		else:
			_check(false,"bearing "+r[1])
	_check(count==45,"%s %d pads and hall floor" % [site,count])


func _school() -> void:
	_pads("W2")
	var wall := _court(2,90,GARDEN+1.5)
	var end := _hit(wall,wall+X*4)
	_check(absf(X.dot(end.get("position",D6)-wall)-2)<.01,"old shop passage closed at clinic")
	for p: Vector2 in [Vector2(8.2,115),Vector2(11.8,115),Vector2(4,77.2),Vector2(4,80.8)]:
		var axis := X if p.x==4 else Z
		var point := _court(p.x,p.y,GARDEN+1)
		_check(_hit(point-axis,point+axis).is_empty(),"clear entrance %s" % p)
	if failed:
		return
	# No teleport between the two ponds. Enter all four premises from their
	# appointed sides, then make a complete circuit around the enlarged clinic.
	await _drop(_court(0,32))
	await _path([Vector2(0,79),Vector2(13.98,79),Vector2(10,79),Vector2(10,89),
		Vector2(10,87),Vector2(50.5,87),Vector2(50.5,73.1)],"W1 to clinic")
	await _path([Vector2(40.61,73.1),Vector2(40.61,69.52),Vector2(37.82,69.52),
		Vector2(40.61,69.52),Vector2(40.61,73.1),Vector2(10,73.1),
		Vector2(10,79),Vector2(0,79),Vector2(0,90)],"consulting bay to red walk")
	await _path([Vector2(-28.5,90),Vector2(-28.5,71.86),Vector2(-40.3,71.86),
		Vector2(-40.3,79.94),Vector2(-16.7,79.94),Vector2(-16.7,71.86),
		Vector2(-28.5,71.86),Vector2(-28.5,97)],"grocer to cafe")
	await _path([Vector2(-28.5,100.49),Vector2(-42.32,100.49),Vector2(-42.32,107.55),
		Vector2(-28.5,107.55),Vector2(-28.5,109.12),Vector2(-28.5,107.55),
		Vector2(-14.55,107.55),Vector2(-14.55,100.49),Vector2(-28.5,100.49),
		Vector2(-28.5,90),Vector2(0,90)],"cafe to gallery")
	await _path([Vector2(0,62.5),Vector2(60,62.5),Vector2(60,122.25),
		Vector2(0,122.25),Vector2(0,148)],"both end walks to W2")
	await _path([Vector2(0,122.25),Vector2(10,122.25),Vector2(10,115)],"43 m school approach")
	await _path([Vector2(10,109),Vector2(37,109),Vector2(42.99,109),Vector2(42.99,100.74),
		Vector2(47.63,100.74),Vector2(13.97,100.74),Vector2(13.97,109),
		Vector2(20.64,109),Vector2(20.64,113.71),Vector2(20.64,109),
		Vector2(10,109),Vector2(10,122.25),
		Vector2(0,122.25),Vector2(0,148)],"school to garden")


func _retail(v: float,shift: Vector3) -> void:
	# Each pair faces across the gallery. Find the two service counters
	# from the arcade, then walk from the bread counter to the coffee bar.
	for x in [-28.5,28.5]:
		for q: Vector2 in [Vector2(-19.974,.926),Vector2(20.51,1.014)]:
			var p := _court(x+(1.21 if q.x>0 else 0),v+q.x)+shift
			var counter := _hit(p+Vector3.UP*1.29,p+Vector3.UP*.09)
			_check(absf(counter.get("position",D6).y-GARDEN-q.y)<.012,
					"counter %.1f at %.1f" % [x,v+q.x])
		for dz in [0,-18.14,19.12,0]:
			if failed:
				return
			await _walk_to(_court(x,v+dz)+shift,"shop to cafe")
	if not failed:
		await _walk_to(_court(0,v)+shift,"back to garden path")


func _east() -> void:
	_pads("E1")
	_pads("E2")
	# Rise above the upper corner of the east shelf. Check the game terrain
	# directly beneath the shell at the high point as well as its walking floor.
	var test := _court(81,-23,PLATFORM)+Vector3.RIGHT*500
	var top := _hit(test+Vector3.UP*.5,test-Vector3.UP*.25)
	var bank := _hit(test-Vector3.UP*.44,test-Vector3.UP*4)
	_check(absf(top.get("position",D6).y-PLATFORM)<.006,"east hall on the hillside")
	_check(not bank.is_empty() and bank["position"].y<=33.55,"east cut %s" % bank.get("position",D6))
	# Across the strip nearest the dam road the natural bank beds into the
	# underside by 50 mm. Make sure it never comes through the walking floor.
	for u in [72,80,83]:
		for v in [-59,-54,-50]:
			var edge := _court(u,v,PLATFORM)+Vector3.RIGHT*500
			var floor_at := _hit(edge+Vector3.UP,edge-Vector3.UP*.3)
			_check(absf(floor_at.get("position",D6).y-PLATFORM)<.006,"shore strip %d,%d" % [u,v])
	if failed:
		return
	await _drop(_court(0,32)+Vector3.RIGHT*500)
	await _walk_to(_court(0,90)+Vector3.RIGHT*500,"E1 to shops")
	if not failed:
		await _retail(90,Vector3.RIGHT*500)
	for p: Vector2 in [Vector2(0,148),Vector2(-32,148),Vector2(-32,180),
			Vector2(-7.8,180)]:
		if failed:
			break
		await _walk_to(_court(p.x,p.y)+Vector3.RIGHT*500,"E1 to E2")


func _bridge(x: float,z: float,y: float=GARDEN) -> Vector3:
	if south:
		return Vector3(6501.69+x,y,-4890+z)
	return Vector3(6446.47+x,y,-5210+z)


func _lounge() -> void:
	# Study 13. Walk to the same viewpoint as the unfurnished crossing,
	# then along the glass, around the bench and past the shared table.
	var side := -1 if "--upstream" in OS.get_cmdline_user_args() else 1
	var y := GARDEN+5*5.08 if "--upper-room" in OS.get_cmdline_user_args() else GARDEN
	for probe: Vector3 in [Vector3(-8.6,.45,17.8), Vector3(21.84,.785,4.99),
			Vector3(-10.9,2.5,.4), Vector3(8.61,.53,15.98)]:
		var point := _bridge(side*probe.x,side*(7+probe.z),y)
		var top := _hit(point+Vector3.UP*3,point-Vector3.UP*.1)
		_check(absf(top.get("position",D6).y-y-probe.y)<.01,
				"lounge furniture at %s" % probe)
	for band: Vector2 in [Vector2(10.2,12.6), Vector2(18.95,20.95)]:
		var clear := true
		for i in 21:
			var z := 7+lerpf(band.x+.01,band.y-.01,i/20.0)
			for h in [.24,.41,.67,1.1,1.7]:
				if not _hit(_bridge(-30.7,side*z,y+h),_bridge(30.7,side*z,y+h)).is_empty():
					clear = false
		_check(clear,"%.2f m across lounge" % (band.y-band.x))
	if failed:
		return
	await _drop(_bridge(0,0,y))
	for p: Vector2 in [Vector2(0,7),Vector2(0,26.8),Vector2(-25,26.8),
			Vector2(-12,26.8),Vector2(-12,18.4),Vector2(25,18.4),
			Vector2(25,11.99),Vector2(26.6,11.99),Vector2(26.6,18.4),
			Vector2(0,18.4),Vector2(0,0)]:
		if failed:
			return
		await _walk_to(_bridge(side*p.x,side*p.y,y),"river lounge")


func _estate_point(x: float,z: float,height: float=0.0) -> Vector3:
	return _bridge(82-x if east_estate else x-82,z+6,GARDEN+height)


func _rooms(waypoints: Array,label: String) -> void:
	for p: Vector2 in waypoints:
		if failed:
			return
		await _walk_to(_estate_point(p.x,p.y),label)


func _foyer() -> void:
	# Walk both sides of the service entrance and turn into the 1 m pantry
	# door beside the clipped cabinet. At the separate foyer try both doors.
	for p: Vector3 in [Vector3(31.45,.3,.92),Vector3(33.1,2.45,.92),
			Vector3(26.65,2,.45),Vector3(19.28,4.86,2.05)]:
		var q := _estate_point(p.x,p.y)
		var top := _hit(q+Vector3.UP*(p.z+.30),q-Vector3.UP*.1)
		var high: float = top.get("position",D6).y-GARDEN
		_check(absf(high-p.z)<.004,"fitting at %s, measured %.3f m" % [p,high])
	var cut := _estate_point(31.38,.72)
	_check(_hit(cut+Vector3.UP*1.1,cut+Vector3.UP*.12).is_empty(),"prep cabinet corner cut")
	if failed:
		return
	await _drop(_estate_point(36.7,-6))
	await _rooms([Vector2(36.7,1.48),Vector2(31.94,1.48),Vector2(31.24,1.20),
			Vector2(30.78,1.13),Vector2(29.40,1.13),Vector2(29.04,1.56),
			Vector2(29.40,1.13),Vector2(30.78,1.13),Vector2(31.24,1.20),
			Vector2(31.94,1.48),Vector2(36.70,1.48)],"pantry turn")
	await _rooms([Vector2(36.7,3.84),Vector2(32,3.84),Vector2(31.50,4),
			Vector2(29.58,4),Vector2(31.5,4),Vector2(32,3.84),
			Vector2(36,3.84),Vector2(36,7.37),Vector2(31.12,7.37),
			Vector2(24,6.82)],"laundry via prep")
	await _rooms([Vector2(24,1.3),Vector2(19.59,1.3),Vector2(19.48,1.59),
			Vector2(19.59,1.3),Vector2(24,1.3),Vector2(24,4),Vector2(20.21,4),
			Vector2(19.68,3.87),Vector2(19.46,3.68),Vector2(18.7,3.64),
			Vector2(18.7,4.16)],"foyer, coats and screen")


func _tables() -> void:
	# View and service paths use the local coordinates on study 22.
	for z in [9,11]:
		var p := _estate_point(31.12,z,.6)
		var l := _hit(p,p-Vector3.RIGHT*2)
		var r := _hit(p,p+Vector3.RIGHT*2)
		var d: float = r.get("position",D6).x-l.get("position",D6).x
		_check(d>=2.45,"sideboard aisle %.3f m" % d)
	for z in [14.64,21.0]:
		var x := 33.19 if z==14.64 else 33.69
		for offset in [-2.95,2.95,0.0]:
			var q := _estate_point(x+offset,z)
			var h: float = _hit(q+Vector3.UP*1.2,q).get("position",D6).y-GARDEN
			var expected := .78 if offset==0.0 else .49
			_check(absf(h-expected)<.005,"dining surface %.3f expected %.3f" % [h,expected])
	if failed:
		return
	await _drop(_estate_point(36.7,-.65))
	await _rooms([Vector2(36.7,1.48),Vector2(36.7,3.84),Vector2(36,3.84),
			Vector2(36,7.37),Vector2(31.12,7.37),Vector2(31.12,12.68),
			Vector2(32.97,12.68),Vector2(37.17,12.68),Vector2(37.17,16.62),
			Vector2(34.4,16.62),Vector2(34.4,19.08)],"service to both tables")
	await _rooms([Vector2(29.4,19.08),Vector2(24.55,19.08),Vector2(24.55,23.24),
			Vector2(24.55,11.5),Vector2(24,8),Vector2(24,1)],"great room to private lift")


func _club() -> void:
	# Study 19. Check the picture angle from each eye and walk through all
	# three one-metre doors, including the rear aisle of the screening room.
	var a := _estate_point(13.08,.66,1.76)
	var b := _estate_point(16.92,.66,1.76)
	for x in [13.90,14.95,16.0]:
		var eye := _estate_point(x,3.53,1.15)
		var flat := Vector3(1,0,1)
		var angle := rad_to_deg(((a-eye)*flat).angle_to((b-eye)*flat))
		var target := 68.0 if x==14.95 else (62.0 if x<14 else 63.0)
		_check(absf(angle-target)<.6 and _hit(eye,a).is_empty() and _hit(eye,b).is_empty(),
				"screen from %.2f, %.1f degrees" % [x,angle])
	var rail := _estate_point(3,.35)
	_check(absf(_hit(rail+Vector3.UP*1.3,rail).get("position",D6).y-GARDEN-1.05)<.006,
			"gym rail 1.05 m")
	if failed:
		return
	await _drop(_estate_point(24,6.82))
	await _rooms([Vector2(16.92,6.82),Vector2(16.92,4.33),Vector2(12.79,4.33),
			Vector2(16.92,4.33),Vector2(16.92,6.82)],"screening room")
	await _rooms([Vector2(9.70,6.82),Vector2(9.70,4.33),Vector2(10.62,4.33),
			Vector2(10.62,1.82),Vector2(10.62,4.33),Vector2(9.70,4.33),
			Vector2(9.70,6.82)],"library to desk")
	await _rooms([Vector2(4.75,6.82),Vector2(4.75,4.33),Vector2(4.75,3.72),
			Vector2(1.45,3.72),Vector2(1.45,1.30),Vector2(1.45,3.72),
			Vector2(4.75,3.72),Vector2(4.75,6.82)],"gym to gallery")


func _guest_suites() -> void:
	# Study 18. Follow the turn at the bedside cabinet, not a straight
	# diagonal from the gallery. Come back through the second room.
	for a in [0,6,12]:
		var p := _estate_point(a+3.51,13.34)
		var top := _hit(p+Vector3.UP*1.5,p)
		_check(absf(top.get("position",D6).y-GARDEN-.615)<.006,"guest bed %d" % (a/6))
	if failed:
		return
	await _drop(_estate_point(24,6.82))
	for a in [0,6,12]:
		var route := [Vector2(1.55,6.82),Vector2(1.55,10.4),Vector2(1.55,10.95),
				Vector2(4.04,10.95),Vector2(1.55,10.95),Vector2(1.16,11.90),
				Vector2(1.16,13.14),Vector2(1.6,14.36),Vector2(1.6,23.24)]
		if a==6:
			route.reverse()
		for p: Vector2 in route:
			if failed:
				return
			await _walk_to(_estate_point(a+p.x,p.y),"guest route %d" % a)
	await _rooms([Vector2(24.55,23.24),Vector2(24.55,11.5),
			Vector2(24,8),Vector2(24,6.82)],"daybed to gallery")


func _main_suite() -> void:
	# Study 17. Stop either side of the fixed glazing, a solid clear mesh.
	# From both pillows the crown must clear the sofa and the terrace.
	for x in [41.95,43.25]:
		var eye := _estate_point(x,9.65,1.05)
		var aim := _bridge(50.03,290,41)
		var d := (aim-eye)/274.35
		var glass := _hit(eye,eye+d*8.37)
		var z: float = glass.get("position",D6).z-eye.z
		var deck := _hit(eye+d*8.42,eye+d*14.2)
		if east_estate and x < 42:
			_check(glass.is_empty(),"pillow %.2f through open slider" % x)
		else:
			_check(absf(z-8.31)<.02,"pillow %.2f to pane %.3f m" % [x,z])
		_check(deck.is_empty(),"pillow %.2f over terrace" % x)
	for p: Vector3 in [Vector3(39.63,2.4,9.3),Vector3(42.6,1.47,9.1),
			Vector3(44.65,.72,13.59),Vector3(44.33,.45,20.63)]:
		var q := _estate_point(p.x,p.z)
		var high: float = _hit(q+Vector3.UP*2.9,q).get("position",D6).y-GARDEN
		_check(absf(high-p.y)<.005,"suite height %.3f m" % high)
	if failed:
		return
	await _drop(_estate_point(24,6.82))
	await _rooms([Vector2(34.5,6.82),Vector2(36,7.43),Vector2(36.93,7.51),
			Vector2(37.23,7.88),Vector2(37.81,8.65),Vector2(38.89,8.65),
			Vector2(38.89,11.98),Vector2(40.23,11.98)],"suite screen")
	await _rooms([Vector2(40.23,8.28),Vector2(40.9,8.28),Vector2(40.9,5.64),
			Vector2(40.9,8.28),Vector2(45,8.28),Vector2(45,5.64),Vector2(45,8.28),
			Vector2(40.23,8.28),Vector2(40.23,11.98)],"behind the bed")
	await _rooms([Vector2(41.25,11.98),Vector2(41.25,23.24),Vector2(24.55,23.24),
			Vector2(24.55,11.50),Vector2(24,8),Vector2(24,6.82)],"suite slider to gallery")


func _span_walk() -> void:
	# Survey the crown and both spring lines on three separate sections.
	for z in [-29,0,29]:
		for x in [-156,-60,0,60,156]:
			var h := 41.0-32.0*pow(x/160.0,2)
			var p := _bridge(x+z*.173,z,h)
			var arch := _hit(p-Vector3.UP,p+Vector3.UP)
			_check(absf(arch.get("position",D6).y-h)<.018,"arch at %d,%d" % [x,z])
	for i in 6:
		var y := GARDEN+5.08*i
		for x in [-58,58]:
			var p := _bridge(x+1,0,y+1.3)
			var a := _hit(p,p+Vector3.BACK*4)
			var b := _hit(p,p+Vector3.FORWARD*4)
			var width: float = a.get("position",D6).z-b.get("position",D6).z
			_check(absf(width-6.0)<.01,"walk on L%d at %d, %.3f m" % [i+1,x,width])
	if failed:
		return
	# Walk without interruption from the west garden through both joints.
	var pond := 448.0 if south else 148.0
	var lobby := pond-25.75
	await _drop(_court(0,pond))
	await _path([Vector2(0,lobby),Vector2(60,lobby),
		Vector2(60,437.022 if south else 112.323)],"west turn")
	for p: Vector3 in [_bridge(0,0),_bridge(0,7),_bridge(0,26.8),_bridge(0,0),
			_court(-60,416.382 if south else 91.683)+Vector3.RIGHT*500,
			_court(-60,lobby)+Vector3.RIGHT*500,
			_court(0,lobby)+Vector3.RIGHT*500,_court(0,pond)+Vector3.RIGHT*500]:
		if failed:
			return
		await _walk_to(p,"lounge and east bank")


func _cross_lift(lift: Node3D, floor_no: int, exit_at: int, lobby: Vector3, destination: Vector3) -> void:
	if failed:
		return
	var p := lift.global_position
	p.y += floor_no*5.08
	await _walk_to(lobby,"wait outside lift")
	if failed:
		return
	var ready := false
	for frame in (14500 if exit_at==12 else 6500):
		var t: float = lift.now()
		if lift.open_at(t,floor_no)==1 and lift.open_at(t+2.1,floor_no)==1:
			ready = true
			break
		await get_tree().physics_frame
	var tower: bool = lift.hall
	_check(ready,"boarding in station hall" if tower else "boarding at L%d" % (floor_no+1))
	if failed:
		return
	await _walk_to(p,"into "+lift.name)
	if failed:
		return
	var arrived := false
	var hitch := "--lift-hitch" in OS.get_cmdline_user_args()
	var previous: float = lift.now()
	var worst := 0.0
	var slowest := 0.0
	for frame in (8600 if exit_at==12 else 6200):
		await get_tree().physics_frame
		var clock: float = lift.now()
		slowest = maxf(slowest,clock-previous)
		previous = clock
		worst = maxf(worst,absf(me.global_position.y-lift.car.global_position.y))
		if worst>.22:
			break
		# One slow frame near peak speed, with the player already on board.
		if hitch and absf(lift.car.global_position.y-p.y)>(6.5 if tower else 2.1):
			hitch = false
			OS.delay_msec(140)
		if absf(me.global_position.y-destination.y)<.035 and lift.open_at(clock,exit_at)==1:
			arrived = true
			break
	_check(arrived and not hitch,"ride to L%d, feet %.3f, car %.3f, worst gap %.3f m, longest tick %.3f s" %
			[exit_at if tower else exit_at+1,me.global_position.y,lift.car.global_position.y,worst,slowest])
	if not failed:
		await _walk_to(destination,"out of "+lift.name)


func _estates() -> void:
	var bridge: Node
	for car in main.find_children("Down1WestPrivate","Node3D",true,false):
		if car.global_position.distance_to(_bridge(-58,4.5))<.03:
			bridge = car.get_parent()
			break
	var private_car: Node3D = bridge.find_child("Down1WestPrivate",true,false) if bridge else null
	var shared: Node3D = bridge.find_child("Down1WestShared",true,false) if bridge else null
	_check(private_car!=null and shared!=null,"shared and private cars present")
	if failed:
		return
	var top := GARDEN+5*5.08
	await _drop(_bridge(-68,0))
	for side in [-1,1]:
		for out in [-1,1]:
			var seat := _bridge(61*side,5.6*out)
			var edge := _hit(seat+Vector3.UP*.82,seat+Vector3.UP*.1)
			_check(absf(edge.get("position",D6).y-GARDEN-.46)<.01,
					"oak bench %s" % seat)
			var plate := _bridge(59.5*side,3.45*out,GARDEN+1.10)
			edge = _hit(plate+Vector3.RIGHT*side,plate)
			_check(absf(absf(edge.get("position",D6).x-plate.x)-.042)<.005,
					"bronze call plate %s" % plate)
	for p: Vector2 in [Vector2(-64.39,3.45),Vector2(-61,4.78),Vector2(-60.27,3.45),
			Vector2(-60.27,2.20),Vector2(-58,2.20)]:
		if failed:
			return
		await _walk_to(_bridge(p.x,p.y),"approach from garden")
	await _cross_lift(private_car,0,5,_bridge(-58,2.3),_bridge(-58,8,top))
	for p: Vector2 in [Vector2(-58,12.7),Vector2(-57.45,16),Vector2(-57.45,27),
			Vector2(-57.45,12.7),Vector2(-46,12.7),Vector2(-46,9),Vector2(-45.3,9),
			Vector2(-45.3,0),Vector2(-148.5,0)]:
		if failed:
			return
		await _walk_to(_bridge(p.x,p.y,top),"private gallery, terrace and prep door")
	await _cross_lift(shared,5,0,_bridge(-148.5,8.8,top),_bridge(-148.5,7))
	if failed:
		return
	await _walk_to(_bridge(-153.7,7),"to return stair")
	for i in 10:
		if failed:
			return
		var x := -153.7 if i%2==0 else -151.3
		var a := 8.04 if i%2==0 else 15.84
		var b := 15.84 if i%2==0 else 8.04
		await _walk_to(_bridge(x,a,GARDEN+2.54*i),"shared landing",true)
		if not failed:
			await _walk_to(_bridge(x,b,GARDEN+2.54*(i+1)),"shared flight",true)
	if not failed:
		await _walk_to(_bridge(-151.3,0,top),"sixth floor walk")


func _lower(east_side: bool) -> void:
	var shift := Vector3.RIGHT*(500 if east_side else 0)
	_pads("E3" if east_side else "W3")
	_pads("E4" if east_side else "W4")
	if failed:
		return
	await _drop(_court(0,212)+shift)
	# W2 and W3 share a wall line at station 240. Use the 4 m thresholds
	# and the west garden loop, then continue through the last retail gallery.
	for p: Vector2 in [Vector2(0,268),Vector2(-32,268),Vector2(-32,332),Vector2(0,332),
			Vector2(0,390),Vector2(0,448),Vector2(32,448),Vector2(32,480),Vector2(7.8,480)]:
		if failed:
			return
		await _walk_to(_court(p.x,p.y)+shift,"gardens 2 to 4")
		if not failed and p.y==390:
			await _retail(390,shift)


func _terraces() -> void:
	# Survey at the third west pond. Measure the changes in width at all
	# twelve levels, on either side of both galleries, at room height.
	var forest := [84.0,81.5,78.75,76.0]
	var river := [84.0,76.0,67.0,58.5]
	var checks := 0
	for i in 12:
		var ring := floori(i/3.0)
		var h := GARDEN+i*5.08
		for side in [-1,1]:
			var face: float = (forest if side<0 else river)[ring]
			var p := _court(side*(face-24),306,h+1.35)
			var a := _hit(p,p-X*side*6)
			var b := _hit(p,p+X*side*6)
			var w := absf(X.dot(a.get("position",D6)-b.get("position",D6)))
			if absf(w-10)>.015:
				_check(false,"gallery L%d at %d measured %.3f" % [i+1,side,w])
			else:
				checks += 1
			var gap: float = (face if side<0 else (84.0 if i<3 else 76.0))-19-54
			p = _court(side*(54+gap*.5),251,h+1.30)
			var lift := _hit(p,p-X*side*7)
			var family := _hit(p,p+X*side*7)
			w = absf(X.dot(lift.get("position",D6)-family.get("position",D6)))
			if absf(w-gap)>.015:
				_check(false,"core L%d at %d measured %.3f" % [i+1,side,w])
			else:
				checks += 1
	_check(checks==48,"48 gallery and fixed core widths, L1 to L12")
	if failed:
		return
	# The two cars are half a cycle apart. Use the next one at the station.
	var car: Node3D
	var wait := INF
	for pair in main.find_children("WestNorth","Node3D",true,false):
		if pair.global_position.distance_to(_court(-50.65,251,PLATFORM))>.1:
			continue
		for cab in pair.get_children():
			var eta: float = cab.until_open(cab.now()+3.0,0)
			if eta<wait:
				wait = eta
				car = cab
	_check(car!=null,"West 3 northwest lifts")
	if failed:
		return
	var v := Z.dot(car.global_position-_court(0,0,PLATFORM))
	var top := GARDEN+11*5.08
	await _drop(_court(-55.5,v,PLATFORM))
	await _cross_lift(car,0,12,_court(-53.2,v,PLATFORM),_court(-55.5,v,top))
	if failed:
		return
	# NW recess, through the 3 m pinch point, then into a family home
	# and across the gallery to the first garden home and its open slider.
	var suite := [Vector2(-55.5,269.4),Vector2(-43.52,269.4),Vector2(-42.87,268.96),Vector2(-42.296,268.6),Vector2(-41.9,267.84),
			Vector2(-39.73,267.84),Vector2(-39.73,272.76),Vector2(-41.72,272.76),
			Vector2(-41.72,274.64),Vector2(-38.28,274.64),
			Vector2(-38.28,275.9),Vector2(-33.4,275.9)]
	var trace := [Vector2(-55.5,253.6),Vector2(-60,253.6),Vector2(-55.5,253.6)]
	trace.append_array(suite)
	suite.pop_back()
	suite.reverse()
	trace.append_array(suite)
	trace.append_array([Vector2(-55.5,242.4),Vector2(-43.44,242.4),Vector2(-43.44,247)])
	for p: Vector2 in trace:
		if failed:
			return
		await _walk_to(_court(p.x,p.y,top),"L12 landing, family and garden terrace")
	if failed:
		return
	for i in 22:
		var u := -43.44 if i%2==0 else -45.94
		var start := 247.0 if i%2==0 else 254.8
		var finish := 254.8 if i%2==0 else 247.0
		if i:
			await _walk_to(_court(u,start,top-i*2.54),"W3 turn",true)
		if failed:
			return
		await _walk_to(_court(u,finish,top-(i+1)*2.54),"W3 stair "+str(i+1),true)
		if failed:
			return
	await _walk_to(_court(-45.94,242.4),"garden link")


const WALK_LINE := [
	Vector2(6285.451,-5320.000), Vector2(6287.389,-5308.757), Vector2(6289.335,-5297.498),
	Vector2(6291.281,-5286.247), Vector2(6293.227,-5275.004), Vector2(6295.173,-5263.745),
	Vector2(6297.119,-5252.502), Vector2(6299.065,-5241.243), Vector2(6301.011,-5230.000),
	Vector2(6302.956,-5218.757), Vector2(6304.902,-5207.498), Vector2(6306.841,-5196.247),
	Vector2(6308.787,-5184.996), Vector2(6310.733,-5173.745), Vector2(6312.678,-5162.502),
	Vector2(6314.624,-5151.243), Vector2(6316.570,-5140.000), Vector2(6318.516,-5128.757),
	Vector2(6320.462,-5117.498), Vector2(6322.408,-5106.247), Vector2(6324.346,-5094.996),
	Vector2(6326.292,-5083.745), Vector2(6328.238,-5072.502), Vector2(6330.184,-5061.243),
	Vector2(6332.130,-5050.000), Vector2(6334.076,-5038.757), Vector2(6336.022,-5027.498),
	Vector2(6337.976,-5016.247), Vector2(6339.906,-5005.004), Vector2(6341.845,-4993.745),
	Vector2(6343.783,-4982.502), Vector2(6345.721,-4971.243), Vector2(6347.651,-4960.000),
	Vector2(6349.590,-4948.749), Vector2(6351.520,-4937.498), Vector2(6353.458,-4926.247),
	Vector2(6355.397,-4915.004), Vector2(6357.335,-4903.745), Vector2(6359.265,-4892.502),
	Vector2(6361.204,-4881.243), Vector2(6363.134,-4870.000), Vector2(6365.065,-4858.749),
	Vector2(6367.003,-4847.498), Vector2(6368.941,-4836.247), Vector2(6370.872,-4824.996),
	Vector2(6372.810,-4813.745), Vector2(6374.740,-4802.502), Vector2(6376.671,-4791.243),
	Vector2(6378.609,-4780.000), Vector2(6380.532,-4768.749), Vector2(6382.447,-4757.498),
	Vector2(6384.370,-4746.247), Vector2(6386.277,-4735.004), Vector2(6388.200,-4723.745),
	Vector2(6390.115,-4712.502), Vector2(6392.038,-4701.243), Vector2(6393.945,-4690.000),
	Vector2(6395.868,-4678.749), Vector2(6396.161,-4676.996),
]


func _survey_walks() -> void:
	# Trace the centres on sheet 03, including the small change in direction
	# where the river leaves the second crossing. Measure game collision at
	# the two edges as well as the centre. No terrain edit is needed.
	var file := FileAccess.open("res://.test/bay/walk_survey.csv",FileAccess.WRITE)
	if not file:
		_check(false,"cannot open survey")
		return
	file.store_line("bank,sample,x,z,west_m,centre_m,east_m")
	var probes := 0
	for side in ["W","E"]:
		var offset := 284.0 if side=="E" else 0.0
		var i := 0
		for pair in WALK_LINE.size():
			var p: Vector2 = WALK_LINE[pair]
			var q: Vector2 = WALK_LINE[mini(pair+1,WALK_LINE.size()-1)]
			for part in (4 if pair<WALK_LINE.size()-1 else 1):
				var cut := p.lerp(q,part*.25)
				var line := "%s,%d,%.4f,%.4f" % [side,i,cut.x+offset,cut.y]
				for du in [-2,0,2]:
					var point := Vector3(cut.x+offset+du,0,cut.y)
					var result := _hit(point+Vector3.UP*12,point-Vector3.UP*10)
					if result.is_empty():
						_check(false,"terrain missing at "+str(point))
						return
					line += ",%.4f" % result["position"].y
					probes += 1
				file.store_line(line)
				i += 1
	file.close()
	print("BAY544 river walk ground samples ",probes)


func _turns(upstream: bool, west: bool, y: float, bend: bool) -> Array[Vector3]:
	var x := 52 if west else -52
	var st := (100.527 if upstream else 420.527)
	var offset := Vector3.RIGHT*(0 if west else 500)
	var line: Array[Vector3] = []
	if bend:
		line.append(_court(52,441.521,y))
		line.append(_court(57,441.521,y))
		line.append(_court(70,438.742,y))
	elif not upstream and west:
		# The first ring approaches along the 55..65 gallery, as on L1.
		line.append(_court(60,422.25,y))
		line.append(_court(60,437.022,y))
	else:
		line.append(_court(x,(st+.169510871*x)/.985528318,y)+offset)
	line.append(_bridge(-142 if west else 142,0,y))
	return line


func _joints() -> void:
	if "--survey" in OS.get_cmdline_user_args():
		_survey_walks()
	for tree: Vector2 in [Vector2(24.5,128.5),Vector2(30.35,130.15),Vector2(18.5,132)]:
		var lawn := _court(tree.x,tree.y)
		var lid := _hit(lawn+Vector3.UP*4.85,lawn+Vector3.UP*10)
		_check(absf(lid.get("position",D6).y-GARDEN-8.88)<.02,"school canopy "+str(tree))
	var count := 0
	for upstream in [true,false]:
		south = not upstream
		for i in range(1,6):
			var y := GARDEN+i*5.08
			for west in [true,false]:
				var line := _turns(upstream,west,y,not upstream and west and i>=3)
				var clear := true
				for j in range(1,line.size()):
					var a := line[j-1]
					var b := line[j]
					var cross := (b-a).normalized().cross(Vector3.UP)
					var steps := ceili(a.distance_to(b))
					for step in range(steps+1):
						var p := a.lerp(b,float(step)/steps)
						for delta in [-2.99,0,2.99]:
							var point: Vector3 = p+cross*delta
							var hit := _hit(point+Vector3.UP*3.2,point-Vector3.UP*.35)
							if absf(hit.get("position",D6).y-y)>.025:
								_check(false,"crossing L%d floor or obstruction near %s" % [i+1,point])
								clear = false
								break
						if not clear:
							break
					if not clear:
						break
				if clear:
					count += 1
	_check(count==20,"20 upper bank approaches through L6")
	if failed:
		return
	var h := GARDEN+5*5.08
	await _drop(_court(52,456,h))
	var targets := _turns(false,true,h,true)
	var east := _turns(false,false,h,false)
	east.reverse()
	targets.append_array(east)
	targets.append(_court(-52,422.25,h)+Vector3.RIGHT*500)
	targets.append(_court(-55.5,422.25,h)+Vector3.RIGHT*500)
	targets.append(_court(-55.5,456,h)+Vector3.RIGHT*500)
	for p in targets:
		if failed:
			return
		await _walk_to(p,"L6 W4 bend through to E4")


func _roof() -> void:
	var count := 0
	for shift: int in [0,500]:
		for v: int in [0,180,300,480]:
			# On the pond axis a high ray reaches the glass first, then
			# travels down the whole atrium to water level without a lid.
			var p := _court(0,v,110.55)+Vector3.RIGHT*shift
			var hit := _hit(p+Vector3.UP,p-Vector3.UP)
			var below := _hit(p-Vector3.UP,p-Vector3.UP*60.7)
			var surface: Vector3 = hit.get("position",D6)
			if absf(surface.y-110.45)<.03 and below.is_empty():
				count += 1
			else:
				_check(false,"roof or atrium at %s, top %s, below %s" %
					[p,surface,below.get("position",D6)])
			# Inside the last 11.4 metres the glass gives way to stone.
			var e := _court(0,v+48,110.55)+Vector3.RIGHT*shift
			var edge := _hit(e+Vector3.UP,e-Vector3.UP)
			_check(absf(edge.get("position",D6).y-110.55)<.02,"solid end roof %d/%d" % [v,shift])
	_check(count==8,"eight openings through to the gardens")
	for downstream in [false,true]:
		south = downstream
		for x in [-150,-58,0,58,150]:
			var q := _bridge(x,0,80.07)
			var top := _hit(q+Vector3.UP,q-Vector3.UP)
			_check(absf(top.get("position",D6).y-80.07)<.02,"span roof %d south %s" % [x,downstream])


func _public_walk(east: bool) -> void:
	var offset := Vector3.RIGHT*(284 if east else 0)
	var turns := {}
	if not east:
		var file := FileAccess.open("res://staging/chatgpt/branches_west_turn.csv",FileAccess.READ)
		file.get_csv_line()
		while not file.eof_reached():
			var row := file.get_csv_line()
			if row.size()==4:
				turns[int(row[0])] = Vector2(float(row[1]),float(row[2]))
	var points: Array[Vector3] = []
	var station := 0
	for p: Vector2 in WALK_LINE:
		for part in (4 if station<WALK_LINE.size()-1 else 1):
			var here := p.lerp(WALK_LINE[mini(station+1,WALK_LINE.size()-1)],part*.25)
			if turns.has(points.size()):
				here = turns[points.size()]
			var ray := Vector3(here.x,0,here.y)+offset
			var hit := _hit(ray+Vector3.UP*12,ray-Vector3.UP)
			if hit.is_empty():
				_check(false,"river walk missing at "+str(ray))
				return
			points.append(hit.position)
		station += 1
	_check(points.size()==233,"all public walk samples")
	for downstream in [false,true]:
		south = downstream
		var point := _bridge(142 if east else -142,0,0)
		var paving := _hit(point+Vector3.UP*10,point-Vector3.UP)
		var vault := _hit(point+Vector3.UP*10,point+Vector3.UP*30)
		var clear: float = vault.get("position",D6).y-paving.get("position",D6).y
		_check(clear>10,"above public walk %.2f m" % clear)
	if failed:
		return
	await _drop(points[0])
	if failed:
		return
	me.auto_move = true
	var length := 0.0
	var flat := Vector3(1,0,1)
	for i in range(1,points.size()):
		var next := points[i]
		var last := points[i-1]
		var dir := ((next-last)*flat).normalized()
		for frame in 180:
			var left: Vector3 = (next-me.global_position)*flat
			if left.length()<.09:
				break
			me.rotation.y = atan2(-left.x,-left.z)
			await get_tree().physics_frame
			var feet: Vector3 = me.global_position
			var delta := (feet-last)*flat
			var fraction := clampf(delta.dot(dir)/((next-last)*flat).length(),0,1)
			if not me.is_on_floor() or absf(feet.y-lerpf(last.y,next.y,fraction))>.13 or absf(dir.cross(delta).y)>.22 or frame==179:
				me.auto_move = false
				_check(false,"public walk segment %d near %s" % [i,feet])
				return
		length += last.distance_to(next)
		if i%40==0:
			print("BAY544 river bank ",i," ",me.global_position)
	me.auto_move = false
	_check(length>650 and me.global_position.distance_to(points[-1])<.15,
			"both arches on foot, %.2f m" % length)


func _run() -> void:
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	me = main.local_player()
	var east := "--east" in OS.get_cmdline_user_args()
	var lower := "--lower" in OS.get_cmdline_user_args()
	var terraces := "--terraces" in OS.get_cmdline_user_args()
	var joints := "--joints" in OS.get_cmdline_user_args()
	var roofs := "--roof" in OS.get_cmdline_user_args()
	var bank := "--river" in OS.get_cmdline_user_args()
	var centre := _court(0,90)+Vector3.RIGHT*(500 if east else 0)
	if terraces:
		centre = _court(-55.5,251)
	if bank or joints or roofs:
		for v in [90,450]:
			for shift in [0,500]:
				main.city.extra_anchors.append(_court(0,v)+Vector3.RIGHT*shift)
		main.city.extra_anchors.append(_bridge(0,0))
		south = true
		centre = _bridge(0,0)
	if lower:
		centre += Z*300
		main.city.extra_anchors.append(centre-Z*180)
		main.city.extra_anchors.append(centre+Z*90)
	var estates := "--estates" in OS.get_cmdline_user_args()
	south = "--south" in OS.get_cmdline_user_args()
	var reading := "--reading" in OS.get_cmdline_user_args()
	var rooms := {"--foyer":_foyer, "--tables":_tables, "--club":_club,
			"--guest-rooms":_guest_suites, "--main-suite":_main_suite}
	var tours: Array[Callable] = []
	for option in rooms:
		if option in OS.get_cmdline_user_args() or "--estate-tour" in OS.get_cmdline_user_args():
			tours.append(rooms[option])
	east_estate = east
	span_flat = "--span-flat" in OS.get_cmdline_user_args()
	var crossing := "--north" in OS.get_cmdline_user_args() or estates or south or reading or span_flat or not tours.is_empty()
	if crossing:
		centre = _bridge(0,0)
		var v := 450 if south else 90
		main.city.extra_anchors.append(_court(0,v))
		main.city.extra_anchors.append(_court(0,v)+Vector3.RIGHT*500)
	main.city.extra_anchors.append(centre)
	main.city.refresh()
	for i in 1800:
		await get_tree().physics_frame
		var p := centre
		if (bank or joints or roofs) and not main.city.idle():
			continue
		if main.city.ground_ready(p) and not _hit(p+Vector3.UP,p-Vector3.UP).is_empty():
			break
	if bank:
		await _public_walk(east)
	elif roofs:
		_roof()
		await _joints()
	elif joints:
		await _joints()
	elif terraces:
		await _terraces()
	elif lower:
		await _lower(east)
	elif not tours.is_empty():
		for walk in tours:
			await walk.call()
			if failed:
				break
	elif reading:
		await _lounge()
	elif estates:
		await _estates()
	elif span_flat:
		await _span_family()
	elif crossing:
		await _span_walk()
	elif east:
		await _east()
	else:
		await _school()
	# Finish any cell the player crossed into before tearing the region down.
	for i in 720:
		await get_tree().process_frame
		if i>=15 and main.city.idle():
			break
	print("BAY544: %s" % ("PASS" if failed==0 else "FAIL"))
	get_tree().quit(0 if failed==0 else 1)
