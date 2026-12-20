extends Node
## East 1. Walk the public trail both ways, or add --reservoir for the P1 lift and shore.
## godot --headless --path . tools/branches_trail.tscn -- --solo --map=base:region --no-capture
const O := Vector3(6679.303, 0, -5310.527)
const X := Vector3(.985528318, 0, -.169510871)
const Z := Vector3(.169510871, 0, .985528318)
const FLAT := Vector3(1, 0, 1)
var main: Node
var me: CharacterBody3D
var failed := false

func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")

func _at(u: float, v: float, y: float) -> Vector3:
	return O + X*u + Z*v + Vector3.UP*y

func _check(ok: bool, detail: String) -> void:
	print("BRTRAIL ", "ok " if ok else "FAIL ", detail)
	failed = failed or not ok

func _hit(p: Vector3, delta: Vector3) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(p, p+delta, me.collision_mask, [me.get_rid()])
	return me.get_world_3d().direct_space_state.intersect_ray(ray)

func _on_model(p: Vector3, part: String) -> bool:
	var hit := _hit(p+Vector3.UP*.35, Vector3.DOWN*.8)
	return not hit.is_empty() and ("/"+part+"/") in String(hit.collider.get_path())

func _go(p: Vector3) -> bool:
	var before := me.global_position
	me.set("auto_move", true)
	for tick in range(int(((p-before)*FLAT).length()*44)+180):
		var delta := (p-me.global_position)*FLAT
		if delta.length()<.095:
			me.set("auto_move", false)
			return true
		me.rotation.y = atan2(-delta.x,-delta.z)
		await get_tree().physics_frame
		if tick%120==119:
			if me.global_position.distance_to(before)<.4:
				break
			before = me.global_position
	me.set("auto_move", false)
	for index in me.get_slide_collision_count():
		var contact := me.get_slide_collision(index)
		print("BRTRAIL contact ", contact.get_collider().get_path(), " at ", contact.get_position(), " normal ", contact.get_normal())
	_check(false, "stuck at %s going to %s" % [me.global_position, p])
	return false

func _signs() -> void:
	# BlockScene converts surface materials when it streams a model. Inspect
	# the actual panels after conversion, including the two faces of each blade.
	var drawings := {}
	var readable := 0
	var proportions := true
	for panel: MeshInstance3D in get_tree().get_nodes_in_group("branches_trail_signs"):
		var paint := panel.get_active_material(0) as ShaderMaterial
		if paint == null:
			continue
		var ink := paint.get_shader_parameter("ink") as Texture2D
		if ink != null and ink.get_width() > 0 and ink.resource_path.ends_with(".svg"):
			var quad := panel.mesh as QuadMesh
			if quad == null or absf(quad.size.aspect() - float(ink.get_width()) / ink.get_height()) > .01:
				proportions = false
			drawings[ink.resource_path] = true
			readable += 1
	_check(proportions, "the lift and corridor panels keep their native proportions")
	_check(readable == 23 and drawings.size() == 19,
			"%d sign faces with %d SVGs after streaming" % [readable, drawings.size()])


func _stop_clear(at: Vector3, level: int) -> bool:
	if absf(at.y - (17.5 if level == 0 else 21.0)) > .01:
		return false
	if at.z < 68.5 and at.x > (39 if level == 0 else 30.75) and (level == 0 or at.x < 72):
		return false
	if at.z > 110 and at.x < 30.75:
		for centre in [10.125, 18.375, 26.625]:
			if absf(at.x-centre) < 2.275:
				return false
	return true


# Missing or distorted faces are easy to miss on a route that remains
# physically passable. Count the actual textured quads on both machines.
func _directions(parent: Node, expected: Dictionary) -> bool:
	if parent == null:
		return false
	for board in parent.get_children():
		for part: MeshInstance3D in board.find_children("*","MeshInstance3D",false,false):
			var face := part.mesh as QuadMesh
			if face == null:
				continue
			var paint := face.material as StandardMaterial3D
			if paint == null or paint.albedo_texture == null:
				return false
			var label := paint.albedo_texture.resource_path.get_file().get_basename()
			if not expected.has(label):
				continue
			if absf(face.size.aspect() - paint.albedo_texture.get_size().aspect()) > .01:
				return false
			if not String(board.name).begins_with(label) or not board.visible:
				return false
			expected[label] -= 1
	for n in expected.values():
		if n != 0:
			return false
	return true


func _garage() -> void:
	var garage := main.find_child("GarageFinish", true, false)
	if garage == null:
		_check(false, "missing East 1 parking fit-out")
		return
	_check(_directions(garage,{"garage_entry":1, "deck_split":1, "exit_ahead":1, "reservoir_l":2, "reservoir_r":1,
			"reservoir_ahead":1, "riverwalk_return":1, "residents_turn_r":1}), "garage and transfer directions")
	_check(_directions(main.world.get_node_or_null("BranchesDirections"),
			{"fields_second":1, "town_fourth":1, "service_turn_r":2, "approach_ahead":2, "lake_turn_l":1,
			"service_turn_l":1, "crossing":1, "reservoir_ahead":1, "parking_return":2, "water_arrival":1}),
			"Lake Road, crossing and shore directions")
	var decks := [0, 0]
	var clear := true
	# The headless renderer returns identity for MultiMesh transform reads.
	# Inspect the source sockets as well as the actual loaded batch sizes.
	for row: MultiMeshInstance3D in garage.find_children("Stops*", "MultiMeshInstance3D", true, false):
		var level := 0 if row.name.begins_with("Stops17_") else 1
		decks[level] += row.multimesh.instance_count
		if DisplayServer.get_name() != "headless":
			for i in row.multimesh.instance_count:
				var at := row.multimesh.get_instance_transform(i).origin
				if not _stop_clear(at, level):
					clear = false
	var planned := [0, 0]
	for socket: Node3D in garage.find_children("Stops_*", "Node3D", true, false):
		var level := 0 if socket.position.y < 20 else 1
		for i in String(socket.name).get_slice("_", 4).to_int():
			planned[level] += 1
			if not _stop_clear(socket.position + Vector3.RIGHT*i*2.75, level):
				clear = false
	_check(decks == [154,156] and decks == planned and clear, "wheel stops outside turns and transfer aisles on P1/P2 %s" % [decks])
	var plates := true
	for label in ["Height", "Level0", "Level1", "Van"]:
		var sign := garage.get_node_or_null(label) as MultiMeshInstance3D
		var expected := {"Height":3, "Level0":6, "Level1":6, "Van":12}
		if sign == null or sign.multimesh.instance_count != expected[label]:
			plates = false
			continue
		var mesh := sign.multimesh.mesh as QuadMesh
		var mat := mesh.material as StandardMaterial3D
		if mat == null or mat.albedo_texture == null or absf(mesh.size.aspect()-mat.albedo_texture.get_size().aspect()) > .01:
			plates = false
	_check(plates, "level, van and clearance artwork on all mounts")
	var lamps := garage.find_children("*", "SpotLight3D", true, false)
	_check(garage.get("lit") == 1 and lamps.size() == 94,
			"emissive diffusers and %d aisle, footway and ramp lights" % lamps.size())
	# Every shared transfer aisle joins the path in front of the cars.
	clear = true
	for y in [17.5,21.0]:
		for x in [10.125,18.375,26.625]:
			for dx in [-1.19,0.0,1.19]:
				for v in range(111,117):
					var p := _at(x+dx,v,y)
					if not _on_model(p,"Parking") or not _hit(p+Vector3.UP*.05,Vector3.UP*2.44).is_empty():
						clear = false
		for x in range(3,104 if y==17.5 else 86):
			for v in [115.89,116.48,117.07]:
				var p := _at(x,v,y)
				if not _on_model(p,"Parking") or not _hit(p+Vector3.UP*.10,Vector3.UP*2.3).is_empty():
					clear = false
	_check(clear, "six full-depth transfer aisles and both routes to the lift")
	clear = true
	for z in range(66,117):
		var p := _at(103.5,z,17.5)
		if not _on_model(p,"Parking") or not _hit(p+Vector3.UP*.21,Vector3.UP*2.3).is_empty():
			clear = false
	for v in [69.2,70.4,71.6,87.3,88.5,89.7,104.9,106.0,107.1]:
		for u in range(87,102):
			var p := _at(u,v,17.5)
			var floor_hit := _hit(p+Vector3.UP*1.2,Vector3.DOWN*1.6)
			if floor_hit.is_empty() or absf(floor_hit.position.y-17.5)>.06 or not _hit(p+Vector3.UP*.07,Vector3.UP*2.42).is_empty():
				clear = false
	_check(clear,"flat entry to all three aisles and continuous east sidewalk")
	# Walk the three crossings on both levels without losing headroom.
	clear = true
	for y in [17.5, 21.0]:
		for v in range(67, 112):
			var p := _at(2.88, v, y)
			if not _on_model(p, "Parking") or not _hit(p+Vector3.UP*.1, Vector3.UP*2.3).is_empty():
				clear = false
	_check(clear, "both pedestrian lanes have floor and headroom")
	clear = true
	for u in range(41, 70):
		for v in [63.0, 65.5, 68.0]:
			var p := _at(u, v, 21.0 - (u-40)*3.5/30.0)
			if not _on_model(p, "Parking") or not _hit(p+Vector3.UP*.1, Vector3.UP*2.4).is_empty():
				clear = false
	_check(clear, "internal ramp clear in both lanes")
	var wall := _hit(_at(57.0, 63.0, 20.6), -Z*.65)
	_check(not wall.is_empty() and "/GarageFinish/" in String(wall.collider.get_path()),
			"solid backing under the north ramp rail")


func _throat() -> void:
	# Sample both sides of the curved edge, including both flared corners.
	var joined := true
	for dz in [-2.75,-2.0,-1.0,0.0,1.0,2.0,2.75]:
		var x: float = 6587.0112 + dz*(.4864 if dz>0 else .4868)/2.8105
		var p := Vector3(x,4.2,-5230+dz)
		var a := _hit(p+Vector3(-.005,.3,0),Vector3.DOWN*.7)
		var b := _hit(p+Vector3(.005,.3,0),Vector3.DOWN*.7)
		if a.is_empty() or b.is_empty() or absf(a.position.y-b.position.y)>.002:
			joined = false
			print("BRTRAIL seam at ", p, " ", a.get("position"), " / ", b.get("position"))
	_check(joined,"both flares match the riverwalk within 2 mm")
	var clear := true
	for x in range(6603,6617):
		for dz in [-1.98,0.0,1.98]:
			var p := Vector3(x,7.75,-5229+dz)
			var h := _hit(p,Vector3.DOWN*3)
			if h.is_empty() or not _on_model(h.position,"Parking") or not _hit(h.position+Vector3.UP*.2,Vector3.UP*2.15).is_empty():
				print("BRTRAIL obstruction ",p," floor ",h.get("position"))
				clear = false
	_check(clear,"clear across the passage, including both jambs")


const DECKS := [10.5,17.5,21.0,34.35]
const TURNS := [10.5,14.0,17.5,21.0,24.3375,27.675,31.0125,34.35]


func _level(y: float, label: String) -> bool:
	await get_tree().create_timer(.18).timeout
	var good := absf(me.global_position.y-y)<.12
	_check(good,"%s at %s" % [label,me.global_position])
	return good


func _ride(lift: Node, start: int, end: int) -> bool:
	var door: Dictionary = lift.landing(me.global_position)
	if door.is_empty() or door.level!=start:
		_check(false,"no call point on landing %d at %s" % [start,me.global_position])
		return false
	var break_door := "--trail-break=door" in OS.get_cmdline_user_args()
	var plan: Dictionary
	for provider in get_tree().get_nodes_in_group("offer_providers"):
		if provider.get_script()!=null and provider.get_script().resource_path.ends_with("branches_service.gd"):
			for offer in provider.offers_for(me):
				if offer.thing==lift:
					offer["do"].call()
					await get_tree().physics_frame
					plan = Net.shared.get("branches_calls",{}).get(lift.service_id(),{})
					break
	if not plan.is_empty():
		_check(plan.target==start,"host accepted landing %d" % start)
	var aboard := false
	var stops := []
	for tick in range(60*108):
		await get_tree().physics_frame
		for d: Dictionary in lift.doors:
			var distance := absf(lift.car.global_position.y-DECKS[d.level])
			if break_door and distance>1.0:
				d.shape.disabled = true
			# Disabling the collision shape lets the player through the door.
			if d.shape.disabled:
				if distance>.035:
					_check(false,"door open with cab %.3f m away from %d" % [distance,d.level])
					return false
				if aboard and not stops.has(d.level):
					stops.append(d.level)
		if not aboard and door.shape.disabled:
			if not await _go(_at(-2,108.25,0)):
				return false
			aboard = true
			_check(absf(lift.car.to_local(me.global_position).x)<.3, "inside the car")
		elif aboard and lift.doors[end].shape.disabled:
			if absf(me.global_position.y-DECKS[end])>.15:
				_check(false,"car arrived without passenger at %s" % me.global_position)
				return false
			if not await _go(_at(.1,108.25,0)):
				return false
			_check(stops.has(1) and stops.has(2),"car opened at P1 and P2, visited %s" % str(stops))
			return await _level(DECKS[end],"lift exit")
	_check(false,"timed out riding at %s, stops %s" % [me.global_position,stops])
	return false


func _stairs(up: bool) -> bool:
	var indices := range(7) if up else range(6,-1,-1)
	for i in indices:
		var flight := [_at(-.22,112.48,0),_at(-6.78,112.48,0),_at(-6.78,113.92,0),_at(-.22,113.92,0)]
		if not up:
			flight.reverse()
		for p in flight:
			if not await _go(p):
				return false
		var y: float = TURNS[i+1 if up else i]
		if not await _level(y,"stair landing"):
			return false
		if y==17.5 or y==21.0:
			for p in [_at(.05,110.62,0),_at(6.2,110.62,0),_at(.05,110.62,0)]:
				if not await _go(p):
					return false
				if not await _level(y,"parking access"):
					return false
	return true


func _connection() -> void:
	var lift: Node
	for l in get_tree().get_nodes_in_group("branches_calls"):
		if l.name=="TrailLift":
			lift = l
	if lift==null:
		_check(false,"trail lift missing")
		return
	var fork := [_at(-15.92,90,0),_at(-15.92,110.62,0),_at(.05,110.62,0)]
	for p in fork:
		if not await _go(p):
			return
	if not await _level(10.5,"lower lobby"):
		return
	var reverse := "--stairs-up" in OS.get_cmdline_user_args()
	if reverse:
		if not await _stairs(true):
			return
	else:
		if not await _go(_at(.1,108.25,0)) or not await _ride(lift,0,3):
			return
	for p in [_at(.05,110.62,0),_at(6.0,110.62,0),_at(.05,110.62,0)]:
		if not await _go(p) or not await _level(34.35,"East 1 deck"):
			return
	if reverse:
		if not await _go(_at(.1,108.25,0)) or not await _ride(lift,3,0):
			return
	else:
		if not await _stairs(false):
			return
	fork.reverse()
	for p in fork:
		if not await _go(p):
			return
	_check(_on_model(me.global_position,"Parking"),"back at the trail junction")


func _trail() -> void:
	# Walk on to the actual promenade and turn along it. The previous check
	# stopped at x=6590.45, still on the feeder path east of a strip of grass.
	# Cross the flat stair landing before turning onto the diagonal
	# descent. Cutting the inside corner runs into the edge of the rail.
	var path := [_at(-14.72,90,0), _at(-16.75,90,0), Vector3(6676,0,-5220.03),
			Vector3(6650,0,-5225),Vector3(6615.5,0,-5229),
			Vector3(6603,0,-5229),Vector3(6585,0,-5230),Vector3(6586,0,-5224)]
	for p in path:
		if not await _go(p):
			return
	_check(_on_model(me.global_position,"EastRiverWalk"), "on EastRiverWalk at %s" % me.global_position)
	for i in range(path.size()-2,-1,-1):
		if not await _go(path[i]):
			return
	await _connection()
	if not failed and await _go(_at(10,90,17.5)):
		_check(absf(me.global_position.y-17.5)<.08 and _on_model(me.global_position,"Parking"),
				"back on P1 at %s" % me.global_position)

## Walk from the first transfer aisle to the lift, then out to the water.
## Only the initial spawn is placed. The same player crosses the service road.
func _reservoir() -> void:
	var road: Array[Vector3] = []
	for way: Dictionary in main.city.ways.list:
		if way.name == "branches_lake_ramp":
			for key in way.keys:
				road.append(main.city.corner_pos(key))
			break
	if road.size() < 2:
		_check(false, "missing reservoir ramp")
		return
	for p in [_at(10.125, 116.48, 17.5), _at(2.88, 116.48, 17.5), _at(2.88, 110.62, 17.5),
			_at(1.30, 110.62, 17.5), _at(2.88, 110.62, 17.5), _at(2.88, 116.48, 17.5),
			_at(103.50, 116.48, 17.5), _at(103.50, 65.30, 17.5)]:
		if not await _go(p):
			return
	_check(_on_model(me.global_position, "Parking"), "P1 lift to east footway")
	var back: Array[Vector3] = [_at(103.50,65.30,17.5)]
	# Walk the centre of the 1.4 m strip, following the mitres in
	# branches_lake_walk.py. The last nine metres are the junction.
	for i in range(road.size() - 1, -1, -1):
		var east := Vector3.ZERO
		for j in [i - 1, i]:
			if j >= 0 and j + 1 < road.size():
				east += Vector3.UP.cross(road[j + 1] - road[j]).normalized()
		var target := road[i] + east.normalized() * 5.4
		if i == 0:
			target += ((road[1] - road[0]) * FLAT).normalized() * 9.0
		if not await _go(target):
			return
		back.append(target)
		if i > 0 and i < road.size() - 1:
			_check(_on_model(me.global_position, "LakeWalk"), "on east sidewalk at bend %d" % i)
	for p in [Vector3(6759.09, 34.14, -5429.14), Vector3(6760.65, 34.94, -5438.91),
			Vector3(6760.70, 34.93, -5440)]:
		if not await _go(p):
			return
		back.append(p)
	for i in range(1, 8):
		var stone := Vector3(6760.7 + i, 30, -5440 - i * 20)
		if i < 7:
			back.append(stone)
		if not await _go(stone):
			return
		_check(_on_model(me.global_position, "LakeWalk"), "on stone path at %s" % me.global_position)
	_check(absf(me.global_position.y - 30.48) < .15, "at the bank above the 30 m reservoir")
	back.reverse()
	for p in back:
		if not await _go(p):
			return
	for p in [_at(103.5,116.48,17.5), _at(2.88,116.48,17.5), _at(2.88,110.62,17.5)]:
		if not await _go(p):
			return
	_check(_on_model(me.global_position, "Parking") and absf(me.global_position.y-17.5)<.15,
			"from the bank back to the P1 lift on foot")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player()==null or main.city==null:
		await get_tree().physics_frame
	me = main.local_player()
	var water := "--reservoir" in OS.get_cmdline_user_args()
	var start := _at(10.125, 111.5, 17.5) if water else _at(10, 90, 17.5)
	var join := Vector3(6588,4.15,-5229.93)
	for i in 100:
		me.global_position = start + Vector3.UP*.3
		me.velocity = Vector3.ZERO
		await get_tree().create_timer(.4).timeout
		if i>5 and main.city.idle() and _on_model(start,"Parking") and _on_model(Vector3(6585,4.15,-5230),"EastRiverWalk"):
			break
	_check(_on_model(start,"Parking"),"P1 loaded")
	_check(_on_model(join,"Parking") or _on_model(join,"EastRiverWalk"),"paved join at x=6588")
	_check(_on_model(Vector3(6585,4.15,-5230),"EastRiverWalk"),"promenade loaded")
	var high := Vector3(6614,6.04,-5229)
	_check(_on_model(high,"Parking") and _hit(high+Vector3.UP*.2,Vector3.UP*2.15).is_empty(),
			"paving and headroom in the passage")
	_signs()
	_garage()
	_throat()
	if not failed:
		if water:
			await _reservoir()
		else:
			await _trail()
	# The last turn brings new squares into range. Give the streamer
	# time to put down its pending meshes before the paused shutdown.
	for tick in 360:
		await get_tree().process_frame
		if tick > 2 and main.city.idle():
			break
	print("BRTRAIL: ", "FAIL" if failed else "PASS")
	main.quit_quietly()
