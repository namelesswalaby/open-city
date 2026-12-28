extends Node
## Two local ghost races. These are player-side challenges on the existing roads.
## No spawned traffic, world edits or rewards. The one network record (item 620): each finish is told
## to the host, which keeps the course's best of the session and whose it is ("Record ... Player 2",
## shown at the flags; Net "race_best").
const Controls = preload("res://core/controls.gd")
const Drive = preload("res://core/self_drive.gd")
const INK = Color("09212b")
const GOLD = Color("ffcf51")
const MINT = Color("68ffdc")
const PAPER = Color("fff7e6")
const PLAT = [Vector2(205,-850),Vector2(-250,-850),Vector2(-250,-650),
	Vector2(-50,-650),Vector2(-50,-550),Vector2(250,-550),Vector2(250,-850)]
var courses := []
var course := {}
var marker: Node3D
var rabbit: Node3D
var panel: PanelContainer
var heading: Label
var detail: Label
var footer: Label
var ribbon: ColorRect
var gate_name: Label3D
var car
var state := ""
var elapsed := 0.0
var count := 0.0
var hold := 0.0
var previous := Vector2.ZERO
var next := 0
var best := {}
var result := ""
var result_time := 0.0
var wins := false
var main
var course_best := {}   # host: course title -> [seconds, player number], the session's best by anyone (item 620; shared as Net "race_best")
var break_record := OS.get_cmdline_user_args().has("--race-break=local")   # made fault: a finish is kept on its own machine only, as before
var break_seat := OS.get_cmdline_user_args().has("--race-break=seat")   # made fault: a car removed under its driver is not looked for, as before
var break_mark := OS.get_cmdline_user_args().has("--race-break=mark")   # made fault: the pit's start is put on the map only as the courses are built, as before
var pit_mark := {}      # the Old Pit's start on M, kept to be put on whichever map view there is

func _build() -> void:
	var loop := PackedVector2Array()
	for i in PLAT.size():
		var a: Vector2 = PLAT[i]
		var b: Vector2 = PLAT[(i+1)%PLAT.size()]
		var n := ceili(a.distance_to(b)/50.0)
		for j in n:
			loop.append(a.lerp(b,float(j)/n))
	_course("PLAT RUN",loop,1,16.5)
	# Enter from Quarry Road and turn west between the two original start cones.
	for way in main.map.ways:
		if way.name == "old_pit_track":
			var pit := PackedVector2Array()
			for i in way.run.size():
				var xy = way.run[posmod(1-i,way.run.size())]
				pit.append(Vector2(xy[0],xy[1]))
			_course("OLD PIT",pit,2,15.0)
			# The quarry mark is at the centre. Send a driver behind the start line instead.
			var grid := pit[0] - pit[-1].direction_to(pit[0]) * 14.0
			pit_mark = {"name": "Old Pit race", "at": [grid.x, grid.y], "kind": "race"}
			break

func _course(title: String, points: PackedVector2Array, laps: int, pace: float) -> void:
	var lengths := PackedFloat32Array([0.0])
	for i in points.size():
		lengths.append(lengths[-1]+points[i].distance_to(points[(i+1)%points.size()]))
	courses.append({"title":title, "path":points, "laps":laps, "pace":pace, "lengths":lengths,
		"distance":lengths[-1], "total":lengths[-1]*laps/pace})

func _show_block(root: Node3D, at: Vector3, size: Vector3, tint: Color) -> void:
	var inst := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = tint
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if tint.a < 1.0:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.material = mat
	inst.mesh = mesh
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(inst)
	inst.position = at

func _label(size: int, tint: Color) -> Label:
	var l := Label.new()
	l.add_theme_color_override("font_color",tint)
	l.add_theme_font_size_override("font_size",size)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l

func _make_art() -> void:
	marker = Node3D.new()
	add_child(marker)
	# Painted pennants outside the travel lane, with a gap for the existing cones.
	for side in [-1,1]:
		var x: float = side*5.85
		_show_block(marker,Vector3(x,1.85,0),Vector3(0.22,3.7,0.22),INK)
		_show_block(marker,Vector3(x,2.25,0),Vector3(0.26,2.6,0.26),GOLD)
		for i in 3:
			_show_block(marker,Vector3(x,3.3-i*0.29,0),Vector3(0.28,0.13,0.28),INK)
	gate_name = Label3D.new()
	gate_name.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	gate_name.font_size = 72
	gate_name.pixel_size = 0.012
	gate_name.outline_size = 17
	gate_name.modulate = GOLD
	gate_name.outline_modulate = INK
	gate_name.position.y = 4.6
	marker.add_child(gate_name)
	rabbit = Node3D.new()
	add_child(rabbit)
	# Translucent pace car, intentionally no body or collision.
	_show_block(rabbit,Vector3(0,0.62,0),Vector3(1.75,0.66,4.1),Color(0.12,0.95,0.87,0.32))
	_show_block(rabbit,Vector3(0,1.15,-0.18),Vector3(1.52,0.55,2.14),Color(0.12,0.95,0.87,0.3))
	_show_block(rabbit,Vector3(0,0.8,-2.07),Vector3(1.61,0.08,0.04),MINT)
	for x in [-0.87,0.87]:
		for z in [-1.3,1.3]:
			_show_block(rabbit,Vector3(x,0.34,z),Vector3(0.17,0.61,0.62),Color(0.11,0.32,0.34,0.65))
	rabbit.hide()
	var layer := CanvasLayer.new()
	add_child(layer)
	panel = PanelContainer.new()
	layer.add_child(panel)
	main.lore.priority_card = panel
	panel.custom_minimum_size.x = 380
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.025,0.092,0.115,0.94)
	bg.set_content_margin_all(9)
	bg.content_margin_left = 18
	bg.content_margin_right = 18
	bg.set_corner_radius_all(4)
	panel.add_theme_stylebox_override("panel",bg)
	var column := VBoxContainer.new()
	panel.add_child(column)
	heading = _label(13,GOLD)
	detail = _label(21,PAPER)
	footer = _label(14,MINT)
	for l in [heading,detail,footer]:
		column.add_child(l)
	ribbon = ColorRect.new()
	column.add_child(ribbon)
	ribbon.custom_minimum_size.y = 3
	ribbon.color = GOLD
	for c in [panel,column,heading,detail,footer,ribbon]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE

## Host: a player finished a course in `t` seconds; the session's best on it is kept with their short number.
@rpc("any_peer", "call_local", "reliable")
func _tell_best(title: String, t: float) -> void:
	if not multiplayer.is_server() or not (t > 1.0 and t < 3600.0):
		return
	var was = course_best.get(title)
	if was == null or t < float(was[0]):
		course_best[title] = [t, Modes.number_of(Net.sender())]
		Net.share("race_best", course_best.duplicate())


## "Record  1:02.34  Player 2", the course's best this session (any machine), or "".
func record_line(title: String) -> String:
	var r = Net.shared.get("race_best", {}).get(title)
	return "" if not (r is Array) else "Record  %s  Player %d" % [_clock(float(r[0])), int(r[1])]

func _card(title: String, body: String, note: String, frac := 1.0) -> void:
	heading.text = title
	detail.text = body
	footer.text = note
	ribbon.scale.x = clampf(frac,0.0,1.0)
	# The root lives on its own canvas. Centre in viewport coordinates even after resizing.
	panel.reset_size()
	panel.position = Vector2(roundf((panel.get_viewport_rect().size.x-panel.size.x)*.5),58)
	panel.visible = not main.map_view.is_open()

func _gate() -> void:
	var q: Vector2 = course.path[next%course.path.size()]
	marker.position = Vector3(q.x,main.city.surface(q.x,q.y),q.y)
	var f := _tangent(next)
	marker.rotation.y = atan2(f.x,f.y)
	gate_name.text = course.title if next==0 else ("FINISH" if next == course.path.size()*course.laps else _instruction())
	marker.visible = not main.local_player().cine_on()

func _tangent(i: int) -> Vector2:
	var path: PackedVector2Array = course.path
	return path[posmod(i-1,path.size())].direction_to(path[i%path.size()])

func _instruction() -> String:
	var turn := _tangent(next).angle_to(_tangent(next+1))
	if absf(turn)>0.65:
		return "LEFT" if turn<0 else "RIGHT"
	return "LAP 2" if next == course.path.size() else "◆"

func _clock(t: float) -> String:
	var cs := roundi(t*100)
	return "%d:%02d.%02d" % [cs/6000,(cs/100)%60,cs%100]

func _stop(what: String) -> void:
	state = "result"
	result = what
	result_time = 7.0
	rabbit.hide()
	marker.hide()

func _clear() -> void:
	if is_instance_valid(marker):
		marker.hide()
		rabbit.hide()
		panel.hide()
	state = ""
	next = 0
	hold = 0
	car = null

func _physics_process(dt: float) -> void:
	main = get_tree().current_scene
	if not is_instance_valid(main) or not main.get("in_game") or main.get("map_id")!="base:region":
		return
	var me = main.local_player()
	var fresh: bool = courses.is_empty()
	if fresh and main.map_view != null:
		_build()   # Both starting lines belong on M even before the player gets a car.
	# The courses are built once, but the map view belongs to the scene: a new one is given the mark again.
	if main.map_view != null and not pit_mark.is_empty() and (fresh or not break_mark):
		main.map_view.extra_places["base:old_pit_start"] = pit_mark
	if me == null or not me.in_car or me.dead or not (break_seat or is_instance_valid(me.vehicle)) or not Drive.eligible(me.vehicle,me.peer_id) or me.self_drive != null:
		if state!="":
			_clear()
		return
	var pos: Vector3 = me.vehicle.global_position
	var here := Vector2(pos.x,pos.z)
	if car != me.vehicle and state!="":
		_clear()
	if state=="":
		for c in courses:
			var origin: Vector2 = c.path[0]
			if here.distance_to(origin)>128 or absf(pos.y-main.city.surface(origin.x,origin.y))>12:
				continue
			course = c
			car = me.vehicle
			state = "near"
			if marker==null:
				_make_art()
			_gate()
			break
	if state=="":
		return
	# A curbside cinema cut can place a flag directly in front of the lens.
	# Keep the time and directions, leave the actual road clear for the shot.
	if state!="result":
		marker.visible = not me.cine_on()
	if state=="result":
		result_time -= dt
		var note := "Return to the flags to retry"
		if best.has(course.title):
			note = "Your best  " + _clock(best[course.title]) + "   •   " + note
		_card(course.title+"     /     "+_clock(elapsed),result,note)
		if result_time<=0:
			_clear()
		return
	var start: Vector2 = course.path[0]
	var gap := here.distance_to(start)
	var to_line := (start-here).dot(_tangent(0))
	var velocity: float = car.linear_velocity.length()
	if state=="near":
		if gap>135:
			_clear()
			return
		var face: Vector3 = car.global_basis.z
		var lined := Vector2(face.x,face.z).dot(_tangent(0))>0.78 and to_line>1.0 and to_line<27 and absf((start-here).cross(_tangent(0)))<6.4
		var hint := "Stop before flags  •  Face west"
		if lined and velocity<1.2:
			hint = Controls.say_keys("Hold horn <horn> to enter")
		var record := record_line(course.title)
		gate_name.text = course.title + ("\n" + record if record != "" else "")
		var target := "Course pace  " + _clock(course.total)
		if best.has(course.title):
			target += "   •   Your best  " + _clock(best[course.title])
		_card(course.title+"    /    "+("2 LAPS" if course.laps==2 else "1 LAP"),hint,target+("   •   "+record if record != "" else ""),hold/0.45)
		hold = hold+dt if lined and velocity<1.2 and Input.is_action_pressed("horn") else 0.0
		if hold>=0.45:
			state = "grid"
			elapsed = 0.0
			count = 3.0
			wins = false
			previous = here
		return
	if state=="grid":
		count -= dt
		if to_line<0 or gap>30:
			_stop("False start")
		elif count>0:
			_card(course.title,"Ready     %d"%ceili(count),"Wait behind the flags",1.0-count/3.0)
		else:
			state = "launch"
			_card(course.title,"GO","Cross the line to start")
		previous = here
		return
	var path: PackedVector2Array = course.path
	var n := path.size()
	var q := path[next%n]
	var tangent := _tangent(next)
	var along := (here-q).dot(tangent)
	var motion: Vector2 = here-previous
	var last := previous
	previous = here
	if state=="launch":
		count -= dt
		if count < -10 or gap>36:
			_stop("Missed start")
			return
	else:
		elapsed += dt
	var miss := here.distance_to(Geometry2D.get_closest_point_to_segment(here,path[posmod(next-1,n)],q))
	if motion.length()>6 or (state=="run" and (miss>14.0 or absf(pos.y-main.city.surface(here.x,here.y))>4.0)):
		_stop("Off course")
		return
	# Turning cars can clip the inside of a gate before crossing its centre plane.
	var corner := absf(tangent.angle_to(_tangent(next+1)))>0.65
	var inside := next>0 and corner and here.distance_to(q)<8.0 and motion.dot(tangent)>0.0
	if inside or (along>=0 and (last-q).dot(tangent)<0):
		if absf((here-q).cross(tangent))>10.5:
			_stop("Missed start" if next == 0 else "Missed gate %02d of %02d" % [next, n * course.laps])
			return
		next += 1
		state = "run"
		if next>n*course.laps:
			wins = elapsed<course.total
			var pb: bool = not best.has(course.title) or elapsed<best[course.title]
			if pb:
				best[course.title]=elapsed
			if not break_record:
				_tell_best.rpc_id(1, str(course.title), elapsed)      # (the host keeps the course's best of everyone's)
			_stop(("WIN" if wins else "FINISH")+("    •    New personal best" if pb else ""))
			return
		_gate()
	if state=="run":
		var lap := floori(float(next-1)/n)
		var distance: float = course.lengths[(next-1)%n+1] + lap*course.distance
		var left := here.distance_to(path[next%n])
		var split: float = elapsed-(distance-left)/course.pace
		var call := "Straight"
		for i in range(next,mini(next+7,n*course.laps+1)):
			if i == n*course.laps:
				call = "Finish"
				break
			var angle := _tangent(i).angle_to(_tangent(i+1))
			if absf(angle)>0.65:
				call = "Left" if angle<0 else "Right"
				break
			if course.laps>1:
				call = "Follow the oval"
				break
			left += path[i%n].distance_to(path[(i+1)%n])
		var pace := "%.2f s %s course pace" % [absf(split), "ahead of" if split < 0 else "behind"]
		_card("%s     /     LAP %d OF %d"%[course.title,lap+1,course.laps],"%s    %s   %d m"%[_clock(elapsed),call,roundi(left)],pace+"     •     Gate %02d / %02d"%[next,n*course.laps],float(next)/(n*course.laps))
		_ghost(here)

func _ghost(here: Vector2) -> void:
	var d := fmod(elapsed*float(course.pace),float(course.distance))
	var path: PackedVector2Array = course.path
	var i := 0
	while i+1 < path.size() and d>course.lengths[i+1]:
		i += 1
	var t := inverse_lerp(float(course.lengths[i]),float(course.lengths[i+1]),d)
	var p := path[i].lerp(path[(i+1)%path.size()],t)
	var gap := p.distance_to(here)
	rabbit.visible = elapsed < course.total and gap < 135 and gap>4.6
	if rabbit.visible:
		rabbit.position = Vector3(p.x,main.city.surface(p.x,p.y),p.y)
		# Turn the pace car continuously through bends instead of snapping its yaw.
		var f := _tangent(i+1)
		var heading := atan2(f.x,f.y)
		var half := minf(5.0, (course.lengths[i+1]-course.lengths[i])*.5)
		var before := _tangent(i)
		var after := _tangent(i+2)
		if d-course.lengths[i] < half:
			heading = lerp_angle(atan2(before.x,before.y), heading, .5+.5*(d-course.lengths[i])/half)
		elif course.lengths[i+1]-d < half:
			heading = lerp_angle(heading, atan2(after.x,after.y), .5-.5*(course.lengths[i+1]-d)/half)
		rabbit.rotation.y = heading
