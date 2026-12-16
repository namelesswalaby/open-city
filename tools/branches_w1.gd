extends Node
## In the live region, with the normal player, after the Godot project import:
## godot --headless --path . tools/branches_w1.tscn -- --host --map=base:region --port=24644
## --bay-old-edge expects revision A and must fail. Station plan 35B and bay 36B.
## Add --core-trip for the four pairs of lifts and their return stairs.
## Add --trolleys for the seats, return bays and push around the corner.

const D6 := Vector3(6198.73744, 0, -5303.72271)
const X := Vector3(0.985528318, 0, -0.169510871)
const Z := Vector3(0.169510871, 0, 0.985528318)
const PLATFORM := 34.35
const GARDEN := 49.59
var failed := 0
var me
var main


func _ready() -> void:
	main = get_parent()
	call_deferred("_run")


func _at(x: float, y: float, z: float) -> Vector3:
	return D6 + X * x + Z * z + Vector3.UP * y


func _check(ok: bool, detail: String) -> void:
	print("BAY544 %s %s" % ["ok" if ok else "FAIL", detail])
	if not ok:
		failed += 1


func _hit(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, me.collision_mask, [me.get_rid()])
	return me.get_world_3d().direct_space_state.intersect_ray(q)


func _drop(point: Vector3) -> void:
	me.auto_move = false
	me.global_position = point + Vector3.UP * 0.28
	me.velocity = Vector3.ZERO
	for i in 40:
		await get_tree().physics_frame
	_check(me.is_on_floor() and me.global_position.distance_to(point) < .05,
			"stand at %s, feet %s" % [point, me.global_position])


func _walk(target: float) -> void:
	var start: Vector3 = me.global_position
	var dir: float = signf(target - Z.dot(start - D6))
	me.rotation.y = atan2(-dir * Z.x, -dir * Z.z)
	me.auto_move = true
	var clear := true
	for i in 420:
		await get_tree().physics_frame
		var pos: Vector3 = me.global_position - D6
		if absf(pos.y - PLATFORM) > .05 or absf(pos.dot(X) - 17.17) > .08 or not me.is_on_floor():
			clear = false
			break
		if (target - pos.dot(Z)) * dir < .012:
			break
	me.auto_move = false
	var stop: Vector3 = me.global_position
	_check(clear and absf(Z.dot(stop - D6) - target) < .10,
			"walk %.3f m to %.3f, y %.3f" % [stop.distance_to(start), Z.dot(stop - D6), stop.y])


func _foundations() -> void:
	for i in [61, 63]:
		var cell: Dictionary = main.city.cell_at(Vector2i(i, -53))
		_check(cell["block_id"] == "base:branches_w1_flank" and cell["rough"] == 2.5 and not cell["level"],
				"west bank square %d keeps the slope and stops field hedges" % i)
	# Absolute survey coordinates check the placement and rotation of the entire model.
	var f := FileAccess.open("res://staging/chatgpt/branches_foundation_pads.csv", FileAccess.READ)
	if f == null:
		_check(false, "cannot read pad schedule")
		return
	f.get_csv_line()
	var count := 0
	while not f.eof_reached():
		var r := f.get_csv_line()
		if r.size() != 9 or r[0] != "W1":
			continue
		var centre := Vector3(float(r[4]), 0, float(r[5]))
		var base := float(r[8])
		# Check the bearing and slab away from the column on each cap.
		var side := -1.0 if r[1].begins_with("W1-D") else 1.0
		var p := centre + X * side
		var cap := _hit(p + Vector3.UP * 34.10, p + Vector3.UP * 33.80)
		var pad := _hit(p + Vector3.UP * (base - .25), p + Vector3.UP * (base + .15))
		var ok := absf(cap.get("position", Vector3.ZERO).y - 33.95) < .005
		var floor_hit := _hit(p + Vector3.UP * 34.6, p + Vector3.UP * 34.2)
		ok = ok and absf(floor_hit.get("position", Vector3.ZERO).y - PLATFORM) < .005
		ok = ok and absf(pad.get("position", Vector3.ZERO).y - base) < .005
		var mid := centre + Vector3.UP * 24
		for axis: Vector3 in [X, Z, -X, -Z]:
			var face := _hit(mid + axis * 2, mid)
			ok = ok and absf(axis.dot(face.get("position", Vector3.ZERO) - mid) - .65) < .005
		if not ok:
			_check(false, "%s pad, pier or bearing" % r[1])
		else:
			count += 1
	_check(count == 45, "%d/45 scheduled footings and 1.30 m piers bearing at +33.95" % count)
	for u in [-84, -65, 65, 84]:
		var ok := true
		for v in [-59.9, 0.0, 59.9]:
			var p := _at(u - 18, 24, v - 10)
			var top := _hit(p + Vector3.UP * 10.10, p + Vector3.UP * 9)
			var floor_hit := _hit(p + Vector3.UP * 11, p + Vector3.UP * 10.20)
			ok = ok and absf(floor_hit.get("position", Vector3.ZERO).y - PLATFORM) < .005
			var face := _hit(p + X * 2, p)
			ok = ok and absf(top.get("position", Vector3.ZERO).y - 33.95) < .005
			ok = ok and absf(X.dot(face.get("position", Vector3.ZERO) - p) - .60) < .005
		_check(ok, "120 m wall on strip at %d" % u)
		if "--first-pair" not in OS.get_cmdline_user_args():
			for v in [-59.9, 0.0, 59.9]:
				var p := _at(u - 18, 42, v - 10)
				var wall := _hit(p + X * 2, p)
				var below := p - X * signf(u) * 1.2
				var slab := _hit(below, below + Vector3.UP*8)
				var fits := absf(X.dot(wall.get("position", D6) - p) - .6) < .005
				_check(fits and absf(slab.get("position", D6).y - 48.91) < .005,
						"residential bearing at %d,%.1f meets +48.91 slab" % [u,v])
	# The four plates in assembly 01 top out 400 mm above local centre grade.
	for core: Vector3 in [Vector3(-47.5, 13.278, -49), Vector3(47.5, 8.085, -49),
			Vector3(-47.5, 12.827, 49), Vector3(47.5, 5.817, 49)]:
		var p := _at(core.x - 18, core.y, core.z - 10)
		var shoulder := p + X * 6.25
		var hit := _hit(shoulder + Vector3.UP * .2, shoulder - Vector3.UP * .2)
		_check(absf(hit.get("position", Vector3.ZERO).y - core.y) < .005, "core base %s" % core)
		var centre := Vector3(p.x, 24, p.z)
		var face := _hit(centre + X * 7, centre)
		_check(absf(X.dot(face.get("position", D6) - centre) - 6) < .005, "core support %s" % core)


func _walk_to(finish: Vector3, label: String, stair := false) -> void:
	var start: Vector3 = me.global_position
	var flat := Vector3(1, 0, 1)
	var length := ((finish - start) * flat).length()
	var direction := ((finish - start) * flat).normalized()
	var clear := true
	var progress := 0.0
	me.auto_move = true
	for i in range(int(length * 42) + 120):
		var left: Vector3 = (finish - me.global_position) * flat
		if left.length() < .06:
			break
		me.rotation.y = atan2(-left.x, -left.z)
		await get_tree().physics_frame
		var pos: Vector3 = me.global_position
		var on_grade := pos.y > PLATFORM - .1 and pos.y < 36.4
		if finish.y >= GARDEN-.01:
			on_grade = absf(pos.y - finish.y) < .05
		if stair:
			var t := clampf(((pos-start).dot(direction)-1.65)/4.50,0,1)
			on_grade = absf(pos.y - lerpf(start.y,finish.y,t)) < .25
		if absf(direction.cross((pos - start) * flat).y) > .24 or not me.is_on_floor() or not on_grade:
			clear = false
			break
		if i % 120 == 119:
			var d := (pos-start).dot(direction)
			if d < progress + .5:
				break
			progress = d
	me.auto_move = false
	var stop: Vector3 = me.global_position
	_check(clear and stop.distance_to(finish) < .15,
			"%s %.2f m on plan, feet %s" % [label, length, stop])


func _station() -> void:
	for v in [-49, -25, 0, 49, 70]:
		var point := _at(17, PLATFORM, v - 10)
		var hit := _hit(point + Vector3.UP * .4, point - Vector3.UP * .4)
		_check(absf(hit.get("position", Vector3.ZERO).y - PLATFORM) < .005, "floor at row %d" % v)
	for v in [-49, 49]:
		var wall := _hit(_at(22.5, 35, v-10), _at(24, 35, v-10))
		var clear := X.dot(wall.get("position", D6) - D6) - 22.5
		_check(absf(clear - .50) < .005, "core at %d, %.3f m clear" % [v, clear])
	for v in [-65, 83]:
		var rail := _hit(_at(8.035, 34, v-10), _at(8.035, 33, v-10))
		_check(absf(rail.get("position", D6).y - 33.35) < .005, "rail at %d" % v)


func _trolleys() -> void:
	# A normal player walks into the middle cart from the handle end.
	await _drop(_court(46.7,-31.3,PLATFORM))
	# A visiting player brings this patch into range on the server.
	for i in 900:
		var count := 0
		for thing in main.entities.get_children():
			if thing.get("def_id")=="base:shopping_trolley" and thing.global_position.distance_to(me.global_position)<5:
				count += 1
		if count==3:
			break
		await get_tree().physics_frame
	var middle: Node3D
	for u in [45.5,46.7,47.9]:
		var bay := _court(u,-29.08,PLATFORM+.505)
		var cart: Node3D
		for thing in main.entities.get_children():
			if thing.get("def_id")=="base:shopping_trolley" and thing.global_position.distance_to(bay)<.1:
				cart = thing
				break
		_check(cart!=null,"station cart at %s" % bay)
		if u==46.7:
			middle = cart
	for v in [-35,-10,9,30,61]:
		var p := _court(39.81,v+.718,PLATFORM)
		var seat := _hit(p+Vector3.UP*.8,p)
		_check(absf(seat.get("position",D6).y-PLATFORM-.473)<.01,"platform seats at %d" % v)
	if failed:
		return
	var start := middle.global_position
	me.auto_move = true
	for i in 480:
		var ahead: Vector3 = middle.global_position-me.global_position
		me.rotation.y = atan2(-ahead.x,-ahead.z)
		await get_tree().physics_frame
		if Z.dot(middle.global_position-start)>3.66:
			break
	me.auto_move = false
	var travel := Z.dot(middle.global_position-start)
	_check(travel>3.62 and absf(middle.global_position.y-start.y)<.15,
			"push to cart spur %.2f m, cart at %s, player at %s" % [travel,middle.global_position,me.global_position])
	if failed:
		return
	for i in 90:
		await get_tree().physics_frame
	start = middle.global_position
	var centre := Vector3(start.x,PLATFORM,start.z)
	await _walk_to(centre+X*1.4-Z*1.18,"around handle")
	if not failed:
		await _walk_to(centre+X*1.4,"alongside cart")
	if failed:
		return
	me.auto_move = true
	for i in 660:
		var across: Vector3 = middle.global_position-me.global_position
		me.rotation.y = atan2(-across.x,-across.z)
		await get_tree().physics_frame
		if X.dot(start-middle.global_position)>5.36 or X.dot(start-me.global_position)>5.5:
			break
	me.auto_move = false
	for i in 90:
		await get_tree().physics_frame
	var pos := middle.global_position
	var offset := pos-_court(42.069,-25,PLATFORM)
	_check(X.dot(offset)<-.28 and X.dot(offset)>-3.0 and absf(Z.dot(offset))<1.50
			and absf(pos.y-PLATFORM-.505)<.15 and middle.global_basis.y.y>.9,
			"cart onto platform, cart at %s, player at %s" % [pos,me.global_position])


func _routes() -> void:
	# Follow the exact bend of the orange line on study 02 and retrace it.
	var start := Vector3(6214.046, PLATFORM, -5316)
	var bend := Vector3(6205, PLATFORM, -5364)
	await _drop(start)
	await _walk_to(bend, "platform to turn")
	if failed == 0:
		await _walk_to(Vector3(6205, 35.055, -5464), "turn to shore")
	if failed == 0:
		await _walk_to(bend, "shore to turn")
		await _walk_to(start, "return to platform")
	# Start a metre inside the dam gallery cut and take the right-angle spur.
	await _drop(_at(41, PLATFORM, -91.161))
	await _walk_to(_at(41, PLATFORM, -35), "cart lane")
	await _walk_to(_at(24.069, PLATFORM, -35), "cart spur")


func _court(u: float, v: float, y: float = GARDEN) -> Vector3:
	return _at(u - 18, y, v - 10)


func _deck() -> void:
	# Sample all four spans on each frame and both ends, just inside the columns.
	for v in range(-40, 41, 10):
		var ok := true
		for u in [-42, -31.5, -10, 9, 30.5, 42]:
			var beam := _hit(_court(u, v, 45), _court(u, v, 48))
			ok = ok and absf(beam.get("position", D6).y - 45.99) < .005
		_check(ok, "beam at %d, clear height 11.64 m" % v)
	for p: Vector2 in [Vector2(-12,-5), Vector2(-12,5), Vector2(12,-5), Vector2(12,5), Vector2(-10,5)]:
		var soffit := _hit(_court(p.x,p.y,45), _court(p.x,p.y,48))
		var cover := _hit(_court(p.x,p.y,50), _court(p.x,p.y,49))
		_check(absf(soffit.get("position", D6).y - 47.19) < .005 and
				absf(cover.get("position", D6).y - GARDEN) < .005, "service point between beams %s" % p)
	for u in [-20, 18]:
		for v in [-20, -10, 10, 20]:
			var soil := _hit(_court(u + 1,v,51), _court(u + 1,v,49))
			var trunk := _hit(_court(u + 1,v,51), _court(u,v,51))
			_check(absf(soil.get("position", D6).y - 50.08) < .005 and not trunk.is_empty(),
					"raised bed and trunk over %d,%d" % [u, v])
	for u in [-6.8, 0, 6.8]:
		for v in [-17.8, 0, 17.8]:
			var floor_hit := _hit(_court(u,v,50), _court(u,v,48))
			var rise := .3*maxf(absf(u)-3.84,0) if v==0 else 0.0
			_check(absf(floor_hit.get("position", D6).y - (48.69+rise)) < .005, "basin floor at %.1f,%.1f" % [u,v])


func _garden_walk() -> void:
	# Enter from the north, circle the court and take the west path to the water.
	await _drop(_court(0, -39))
	for p: Vector2 in [Vector2(0,-32), Vector2(32,-32), Vector2(32,32), Vector2(-32,32),
			Vector2(-32,-32), Vector2(0,-32), Vector2(-32,-32), Vector2(-32,0), Vector2(-7.8,0)]:
		if failed:
			break
		await _walk_to(_court(p.x, p.y), "garden to %s" % p)


func _check_homes(first_pair: bool) -> void:
	for side: int in [-1,1]:
		for i in 4:
			if first_pair and (i != 0 or side == 1):
				continue
			# Derive these independently from the two measured gallery frontages.
			for garden: bool in [true,false]:
				var face := 55 if garden else 65
				var v := (20*i - 30.6 if garden else 30*i - 46.4) if side == -1 else (20*i - 29.4 if garden else 30*i - 43.6)
				var d := -side if garden else side
				var at := side * face
				var near := _court(at - d, v, GARDEN+1.4)
				var far := _court(at + d, v, GARDEN+1.4)
				var panel := _hit(near + Z*1.2,far + Z*1.2)
				var ok := _hit(near,far).is_empty() and not panel.is_empty()
				var p := _court(at + d*8, v)
				var floor_hit := _hit(p + Vector3.UP*.5,p - Vector3.UP*.5)
				var ceiling := _hit(p + Vector3.UP*2.9,p + Vector3.UP*4.5)
				ok = ok and absf(floor_hit.get("position", D6).y - GARDEN) < .01
				ok = ok and absf(ceiling.get("position", D6).y - GARDEN - 3.80) < .01
				var front := _court(at+d*(15 if garden else 19),v,GARDEN+.7)
				ok = ok and not _hit(front-X,front+X).is_empty()
				_check(ok, "home at %d,%.1f entry, floor, ceiling and glass" % [at,v])
	var hall := _court(-60,-33,GARDEN+1.5)
	var west := _hit(hall,hall-X*7)
	var east := _hit(hall,hall+X*7)
	var width := X.dot(east.get("position",D6)-west.get("position",D6))
	_check(absf(width-10.0)<.005, "west gallery %.3f m clear" % width)
	var path := _court(0,-47,GARDEN+1.5)
	var left := _hit(path,path-X*3)
	var right := _hit(path,path+X*3)
	width = X.dot(right.get("position",D6)-left.get("position",D6))
	_check(absf(width-4.0)<.005, "north garden entrance %.3f m clear" % width)


# Study 32 is drawn from each entrance looking out. On the forest side,
# a garden home's frontage runs north, a family home's runs south.
func _inside(flat: String, p: Vector2, y: float = GARDEN) -> Vector3:
	if flat == "A":
		return _court(-55 + p.y, -20 - p.x, y)
	if flat == "B":
		return _court(-65 - p.y, -60 + p.x, y)
	return _court(p.x, p.y, y)


func _tour(flat: String, stops: Array, label: String) -> void:
	for p: Vector2 in stops:
		if failed:
			return
		await _walk_to(_inside(flat, p), label)


func _first_homes() -> void:
	# From the northwest lift recess, follow 09 to A, then 10 to the garden.
	await _drop(_court(-53.25,-46.35))
	var island := _inside("A",Vector2(7.815,2.584))
	var surface := _hit(island+Vector3.UP*1.4,island+Vector3.UP*.06)
	_check(absf(surface.get("position",D6).y-GARDEN-.964)<.012,"garden kitchen island")
	await _tour("", [Vector2(-60,-46.35), Vector2(-60,-30.6)], "lift to A")
	await _tour("A", [Vector2(10.6,1), Vector2(11.87,1.03), Vector2(12.18,1.36), Vector2(13.09,1.36), Vector2(12.18,1.36), Vector2(11.87,1.03),
			Vector2(10.6,1), Vector2(10.6,3.075), Vector2(11.92,3.11), Vector2(12.31,3.45), Vector2(13.13,3.45), Vector2(12.31,3.45),
			Vector2(11.92,3.11), Vector2(10.6,3.075), Vector2(10.6,2.17), Vector2(9.94,2.044), Vector2(9.269,1.48), Vector2(7.03,1.445),
			Vector2(9.269,1.48), Vector2(9.94,2.044), Vector2(10.6,2.17), Vector2(10.6,3.48), Vector2(11.04,4.13), Vector2(11.4,4.704), Vector2(12.16,5.1),
			Vector2(12.16,7.27),Vector2(7.24,7.27),Vector2(7.24,5.28)],"A laundry, WC and kitchen")
	for side: int in [0, 14]:
		var slider := 4.1 if side == 0 else 15.85
		var aisle := 5.36 if side == 0 else 14.64
		var lounge := 7.25 if side == 0 else 12.75
		await _tour("A", [Vector2(aisle,5.28), Vector2(aisle,4.98)], "A bedroom")
		for x in [side + 1.65, side + 4.35]:
			await _tour("A", [Vector2(x,4.98), Vector2(x,2), Vector2(x,4.98)], "A bath and dress")
		await _tour("A", [Vector2(aisle,4.98), Vector2(aisle,8.72),
				Vector2(slider,8.72), Vector2(slider,12.76),
				Vector2(lounge,12.76), Vector2(lounge,7.27)], "A terrace to sunroom")
		if side == 0:
			await _tour("A", [Vector2(12.89,7.27),Vector2(12.89,5.28)], "A living room")
	await _tour("A", [Vector2(12.89,5.28),Vector2(12.16,5.1),Vector2(11.4,4.704), Vector2(11.04,4.13),
			Vector2(10.6,3.48),Vector2(10.6,1)], "A foyer")
	await _tour("", [Vector2(-60,-30.6), Vector2(-60,-57.75), Vector2(0,-57.75),
			Vector2(0,-32), Vector2(-32,-32), Vector2(-32,0), Vector2(-7.8,0)], "A to pond")
	if failed:
		return
	await _drop(_court(-60,-46.4))
	await _family_rooms()
	await _tour("", [Vector2(-60,-46.4)], "B to gallery")


func _family_rooms() -> void:
	for p: Vector3 in [Vector3(10.03,.964,2.49),Vector3(11.73,.785,6.47),
			Vector3(3.5,.63,8.36),Vector3(21,.63,11.7),Vector3(27,.63,11.7),
			Vector3(6.8,.785,17.07)]:
		var floor_point := _inside("B",Vector2(p.x,p.z))
		var top := _hit(floor_point+Vector3.UP*1.4,floor_point+Vector3.UP*.06)
		_check(absf(top.get("position",D6).y-floor_point.y-p.y)<.012,"family furniture %s" % p)
	await _tour("B", [Vector2(13.6,1.1),Vector2(16.5,1.1),Vector2(13.6,1.1),
			Vector2(13.6,3),Vector2(15.22,3),Vector2(15.68,3.45),Vector2(16.45,3.45),Vector2(15.68,3.45),Vector2(15.22,3),
			Vector2(13.6,3),Vector2(13.6,4.97)],"B store and WC")
	for x in [19.6,22.45]:
		await _tour("B", [Vector2(x,4.97),Vector2(x,2.16),Vector2(x,4.97)],"B laundry and office")
	await _tour("B", [Vector2(27.2,4.97),Vector2(27.2,3.42),Vector2(29.46,3.42),
			Vector2(29.46,2.11),Vector2(27.52,2.11),Vector2(29.46,2.11),
			Vector2(29.46,3.42),Vector2(27.2,3.42),Vector2(27.2,4.97)],"B cinema")
	for x in [25.71,22.25]:
		var bath := 28.5 if x > 24 else 19.5
		var slider := 27.50 if x > 24 else 22.17
		var side := 24.65 if x > 24 else 23.34
		await _tour("B", [Vector2(x,4.97),Vector2(x,8.9),Vector2(bath,8.9),Vector2(x,8.9),
				Vector2(side,8.9),Vector2(side,13.42),Vector2(slider,13.42),Vector2(slider,16.03),
				Vector2(slider,13.42),Vector2(side,13.42),Vector2(side,8.9),
				Vector2(x,8.9),Vector2(x,4.97)], "B bedroom, bath and slider")
	await _tour("B", [Vector2(13.6,4.97),Vector2(13.6,2.32),Vector2(12.7,2.17),Vector2(12.17,1.456),Vector2(9.35,1.456),
			Vector2(12.17,1.456),Vector2(12.7,2.17),Vector2(13.6,2.32),Vector2(13.6,4.97),Vector2(8.61,4.97),Vector2(8.61,7.35),
			Vector2(6.35,7.35),Vector2(6.35,6.4),Vector2(5.25,6.4),Vector2(5.25,2),
			Vector2(5.25,6.4),Vector2(2.45,6.4),Vector2(2.45,2),Vector2(2.45,6.4),
			Vector2(6.35,6.4),Vector2(6.35,10.79),Vector2(3.67,10.79),Vector2(3.67,14.12),
			Vector2(3.45,15.54),Vector2(12.2,15.54),Vector2(12.2,14.3),
			Vector2(16.27,14.3),Vector2(16.27,4.97),Vector2(13.6,4.97),Vector2(13.6,1)],
			"B kitchen, suite, terrace and family room")


func _stairs(side: int, end: int, up: bool) -> void:
	# 1.65 m of level landing each side of a 4.50 m flight.
	var landing := 0 if up else 6
	for i in 6:
		if failed:
			break
		var flight := i if up else 5-i
		var u := side * (45.94 if flight%2 == 0 else 43.44)
		var v := end * (53.0 if landing%2 == 0 else 45.2)
		await _walk_to(_court(u,v,PLATFORM+2.54*landing), "return landing", true)
		landing += 1 if up else -1
		v = end * (53.0 if landing%2 == 0 else 45.2)
		if not failed:
			await _walk_to(_court(u,v,PLATFORM+2.54*landing), "flight to %d" % landing, true)


func _ride(pair: Node, side: int, v: float, up: bool) -> void:
	if failed:
		return
	var level := 0 if up else 1
	var from_y := PLATFORM if up else GARDEN
	var to_y := GARDEN if up else PLATFORM
	var entry := _court(side*50.65,v,from_y)
	var lift: Node3D = pair.get_child(0)
	if lift.global_position.distance_to(_court(side*50.65,v,PLATFORM)) > .02:
		lift = pair.get_child(1)
	_check(lift.global_position.distance_to(_court(side*50.65,v,PLATFORM)) < .01,
			"%s/%s centred" % [pair.name,lift.name])
	await _walk_to(_court(side*53.25,v,from_y), "recess")
	if failed:
		return
	# Board only with time to walk through. Probe the opposite landing while
	# the car is here, then stay on the moving body throughout the journey.
	for i in 14500:
		var t: float = lift.now()
		var correct_way: bool = up or lift.height_at(t+7)<GARDEN-PLATFORM
		if correct_way and lift.open_at(t,level) == 1.0 and lift.open_at(t+3,level) == 1.0:
			break
		await get_tree().physics_frame
	var other := _court(side*53.25,v,to_y+1.2)
	var door := _hit(other,other-X*side*2)
	_check(door.get("collider") == lift.get_node("Door%d" % (1-level)), "far door shut")
	await _walk_to(entry, "board")
	if failed:
		return
	var arrived := false
	var worst := 0.0
	for i in 1500:
		await get_tree().physics_frame
		var p: Vector3 = me.global_position
		worst = maxf(worst,absf(p.y-lift.car.global_position.y))
		if absf(p.y-to_y) < .04 and lift.open_at(lift.now(),1-level) == 1.0:
			arrived = true
			break
	_check(arrived and worst < .15, "ride to %.2f, maximum separation %.3f m" % [to_y,worst])
	if not failed:
		var hall := 55 if side > 0 and v < 0 and not up else 60
		await _walk_to(_court(side*hall,v,to_y), "leave car")


func _core_trip(side: int, end: int, name_tag: String) -> void:
	var pair: Node = main.find_child("Lifts"+name_tag,true,false)
	_check(pair != null, "lift pair "+name_tag)
	if failed:
		return
	if name_tag == "NW":
		# From the platform walk around the bumper, never through the track.
		await _drop(_court(35,-25,PLATFORM))
		for p: Vector2 in [Vector2(35,-70),Vector2(20,-70),Vector2(20,-57.75),Vector2(-45.94,-57.75)]:
			if failed:
				return
			await _walk_to(_court(p.x,p.y,PLATFORM), "platform to west hall")
	else:
		await _drop(_court(side*45.94,end*57.75,PLATFORM))
	await _stairs(side,end,true)
	if failed:
		return
	await _walk_to(_court(side*43.44,end*57.75), "stair to end link")
	await _stairs(side,end,false)
	if failed:
		return
	await _walk_to(_court(side*45.94,end*57.75,PLATFORM), "back in hall")
	# The northeast cart lane begins at u=56. Stay in the 2 m strip beside it.
	var hall := 55 if side > 0 and end < 0 else 60
	await _walk_to(_court(side*hall,end*57.75,PLATFORM), "past stair")
	await _walk_to(_court(side*hall,end*46.35,PLATFORM), "to lifts")
	await _ride(pair,side,end*46.35,true)
	if name_tag == "NW":
		await _tour("", [Vector2(-60,-30.6),Vector2(-54,-30.6),Vector2(-60,-30.6),
				Vector2(-60,-57.75),Vector2(0,-57.75),Vector2(0,-32),Vector2(0,-57.75),
				Vector2(-60,-57.75)], "lift via A and garden")
	if failed:
		return
	await _walk_to(_court(side*60,end*51.65), "other car")
	await _ride(pair,side,end*51.65,false)


func _check_connections() -> void:
	# Probe the full flight centres at both ends and halfway up. A leftover
	# floor finish over the stair opening would hide the incline on descent.
	for side: int in [-1,1]:
		for end: int in [-1,1]:
			var good := true
			for i in 6:
				var u := side*(45.94 if i%2 == 0 else 43.44)
				for fraction in [.05,.50,.95]:
					var v := end*lerpf(51.35,46.85,fraction if i%2 == 0 else 1.0-fraction)
					var p := _court(u,v,PLATFORM+2.54*(i+float(fraction)))
					var floor_hit := _hit(p+Vector3.UP*1.9,p-Vector3.UP*.15)
					if absf(floor_hit.get("position",D6).y-p.y) > .01:
						good = false
			_check(good,"six clear flights at %d,%d" % [side,end])


func _run() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	main.city.extra_anchors.append(_at(12, PLATFORM, 5))
	main.city.extra_anchors.append(Vector3(6205, PLATFORM, -5464))
	main.city.refresh()
	for i in 1800:
		await get_tree().physics_frame
		if main.city.ground_ready(_at(12, PLATFORM, 5)) and main.city.ground_ready(Vector3(6205, PLATFORM, -5464)) \
				and not _hit(_at(17, 36, 5), _at(17, 34, 5)).is_empty():
			break
	_foundations()
	_station()
	if "--trolleys" in OS.get_cmdline_user_args():
		await _trolleys()
		print("BAY544: %s" % ("PASS" if failed == 0 else "FAIL"))
		get_tree().quit(0 if failed == 0 else 1)
		return
	_deck()
	var first_pair := "--first-pair" in OS.get_cmdline_user_args()
	_check_homes(first_pair)
	_check_connections()
	if "--core-trip" in OS.get_cmdline_user_args():
		await _core_trip(-1,-1,"NW")
		if not failed:
			await _core_trip(-1,1,"SW")
		if not failed:
			await _core_trip(1,-1,"NE")
		if not failed:
			await _core_trip(1,1,"SE")
		print("BAY544: %s" % ("PASS" if failed == 0 else "FAIL"))
		get_tree().quit(0 if failed == 0 else 1)
		return
	var edge := 9.015 if "--bay-old-edge" in OS.get_cmdline_user_args() else 8.865
	for z in [-59.0, -35.0, 1.0, 5.0, 9.0, 39.0, 60.0]:
		var lip := _hit(_at(7.315, 34.20, z), _at(10, 34.20, z))
		var x := X.dot(lip.get("position", D6) - D6)
		_check(absf(x - edge) < .003, "sill gap %.3f m at z %.1f" % [x - 7.315 - 1.45, z])
		for rail in [7.315 - .72, 7.315 + .72]:
			var hit := _hit(_at(rail, 34, z), _at(rail, 33, z))
			_check(absf(hit.get("position", D6).y - 33.35) < .005, "rail %.3f at z %.1f" % [rail, z])
	for x in [0.0, 25.0]:
		for z in [0.0, 10.0]:
			var col := _hit(_at(x, 35, 5), _at(x, 35, z))
			var face := absf(Z.dot(col.get("position", D6) - D6) - z)
			_check(absf(face - .36) < .005, "column %.0f,%.0f face %.3f" % [x, z, face])
	if failed == 0:
		await _drop(_at(17.17, PLATFORM, 1))
		await _walk(9.0)
		await _walk(1.0)
		await _drop(_at(12.5, 49.59, 5))
	if failed == 0:
		await _first_homes()
	if failed == 0 and not first_pair:
		await _garden_walk()
		await _routes()
	print("BAY544: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)
