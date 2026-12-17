@tool
extends "res://core/blocks/lift.gd"
## Study 31. The crossing uses the same train clock, moving body and door logic
## as the station. Stops run 1,2,...,6,5,...,2. The private gallery only boards at 1.

@export var floors := 6
@export var pitch := 5.08
@export var through_car := false
## The wings skip the two beam levels above the station floor.
@export var hall := false
@export var alternate := false

var _ride_time := 0.0


func _height(i: int) -> float:
	return (travel+(i-1)*pitch) if hall and i>0 else i*pitch


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var visit := "--visit" in args and "--solo" in args
	car = AnimatableBody3D.new()
	car.name = "Car"
	add_child(car)
	car.add_child(car_model.instantiate())
	var w := car_size.x
	var l := car_size.z
	var h := car_size.y
	_box(car,Vector3(0,-.06,0),Vector3(w,.12,l))
	_box(car,Vector3(0,h-.04,0),Vector3(w,.08,l))
	for side in [-1,1]:
		_box(car,Vector3(0,h*.5,(l*.5-.03)*side),Vector3(w,h,.06))
	if not through_car:
		_box(car,Vector3(w*.5-.03,h*.5,0),Vector3(.06,h,l))
	for i in floors:
		if not through_car or i==0:
			_door(i,door_x)
		if through_car:
			_door(i,-door_x)
	# The solo walk has a local call panel. Network visits retain the
	# host's timetable, including late joins.
	if visit:
		car.set_meta("step","branches_stone" if hall else "branches_wood")
		if not hall and not through_car:
			# The estate car has two openings. Line its fixed rear
			# partition when the same model serves the shared stairs.
			var back := MeshInstance3D.new()
			var panel := BoxMesh.new()
			panel.size = Vector3(.06,h-.08,l-.12)
			var walnut := StandardMaterial3D.new()
			walnut.albedo_color = Color("#694634")
			panel.material = walnut
			back.mesh = panel
			back.position = Vector3(w*.5-.03,(h-.08)*.5,0)
			car.add_child(back)
		set_physics_process(false)
		# The garden's parent sets its absolute elevation after children
		# are ready. Park the physics body in the final shaft transform.
		await get_tree().physics_frame
		car.position = Vector3(0,_height(1 if hall else 0),0)
		add_to_group("branches_visit_lifts")
		return
	if not Engine.is_editor_hint():
		add_to_group("branches_calls")
	_ride_time = now()
	_place(_ride_time)


func dock(level: int, opening: float) -> void:
	car.position.y = _height(level)
	for door: Dictionary in doors:
		var fraction := opening if door.level==level else 0.0
		door.leaf.position.z = door_width*1.05*fraction
		door.shape.disabled = fraction>.90


func _physics_process(delta: float) -> void:
	# The train clock advances during a slow frame. Keep the floor and doors
	# together while the passenger catches up, at most 1.5 ticks per step.
	var t := now()
	if absf(t-_ride_time) >= dwell:
		# A new guest can learn a host clock many stops away.
		_ride_time = t
	else:
		_ride_time = clampf(t,_ride_time,_ride_time+1.5*delta)
	if Engine.is_editor_hint():
		_place(_ride_time)
	else:
		var plan: Dictionary = Net.shared.get("branches_calls",{}).get(service_id(),{})
		serve(_ride_time,plan)


# The block root moves after _ready. Shaft centres survive streaming and late joins.
func service_id() -> String:
	var pos := global_position * 10.0
	return "%d,%d,%d" % [roundi(pos.x),roundi(pos.y),roundi(pos.z)]


func landing(at: Vector3) -> Dictionary:
	var here := to_local(at)
	if absf(here.z)>door_width*.5+.6 or absf(here.x)<absf(door_x)-.12 or absf(here.x)>absf(door_x)+2.1:
		return {}
	for d: Dictionary in doors:
		var v: Vector3 = here-d.body.position
		if absf(v.y)<1.25 and Vector2(v.x,v.z).length()<2.1 and signf(here.x)==signf(d.body.position.x):
			return d
	return {}


# Finish a moving leg and its stop. Run directly to the caller with doors
# shut, then resume the automatic route at the start of that landing's dwell.
func dispatch(level: int, t: float, old: float) -> Dictionary:
	var trip := _step(t+old)
	var source := _floor_at(int(trip.x))
	var start := t+dwell-trip.y
	if trip.y>dwell:
		var next := _floor_at(int(trip.x)+1)
		start += absf(_height(source)-_height(next))/speed+dwell
		source = next
	var arrival := start+absf(_height(source)-_height(level))/speed
	var phase := level*(dwell+move_seconds())
	if hall and level>0:
		phase += (travel-pitch)/speed
	if alternate:
		phase -= cycle()*.5
	return {"old":old,"start":start,"source":source,"arrival":arrival,
			"target":level,"shift":phase-arrival}


func serve(t: float, plan: Dictionary) -> void:
	if plan.is_empty() or t<plan.start:
		_place(t+float(plan.get("old",0.0)))
	elif t>=plan.arrival:
		_place(t+plan.shift)
	else:
		dock(plan.source,0.0)
		car.position.y = lerpf(_height(plan.source),_height(plan.target),smoothstep(plan.start,plan.arrival,t))


func _door(i: int, x: float) -> void:
	var body := StaticBody3D.new()
	body.name = ("Foyer" if x>0 else "Door")+str(i)
	body.position = Vector3(x,_height(i),0)
	add_child(body)
	var shape := _box(body,Vector3(0,door_height/2,0),Vector3(.1,door_height,door_width))
	var leaf := door_model.instantiate()
	body.add_child(leaf)
	doors.append({"body":body,"shape":shape,"leaf":leaf,"level":i})


func move_seconds() -> float:
	return pitch/speed


func cycle() -> float:
	var hall_time := (travel-pitch)/speed if hall else 0.0
	return 2*((floors-1)*(dwell+move_seconds())+hall_time)


func _floor_at(step: int) -> int:
	return floors-1-absi(floors-1-step)


## Keep the extra journey time at platform level and on its return.
func _step(t: float) -> Vector2:
	var span := dwell+move_seconds()
	var period := cycle()
	var p := fposmod(t+(.5*period if alternate else 0.0),period)
	if hall:
		var extra := (travel-pitch)/speed
		if p<span+extra:
			return Vector2(0,p)
		p -= extra
	var step := mini(floori(p/span),2*floors-3)
	return Vector2(step,p-step*span)


func height_at(t: float) -> float:
	var trip := _step(t)
	var a := _height(_floor_at(int(trip.x)))
	var b := _height(_floor_at(int(trip.x)+1))
	return lerpf(a,b,smoothstep(dwell,dwell+absf(b-a)/speed,trip.y))


func open_at(t: float, level: int) -> float:
	var trip := _step(t)
	if _floor_at(int(trip.x))!=level:
		return 0.0
	var p := trip.y
	return clampf(minf(p,dwell-p)/door_seconds,0.0,1.0)
