extends RefCounted
## Walk both ends of the station link and check the former open bay at grade.
const LAKE := Vector3(6205,36.13,-5458)
const RIM := [Vector2(0,0),Vector2(.9,-3.1),Vector2(3,-5.3),Vector2(6,-6),
		Vector2(12,-5.3),Vector2(19,-3),Vector2(25,-2),Vector2(31,-2.5),
		Vector2(39,-5),Vector2(47,-6),Vector2(54,-5),Vector2(61,-1.5),Vector2(66,2),
		Vector2(71,4),Vector2(76,4),Vector2(83,.4),Vector2(87,-1),Vector2(90,0),
		Vector2(91,3),Vector2(91,6)]
var game
var me


func _look(dir: Vector3) -> void:
	me.rotation.y = atan2(-dir.x,-dir.z)
	me.pitch = -.128
	me.pivot.rotation.x = me.pitch


func _picture(label: String) -> void:
	for i in 8:
		await RenderingServer.frame_post_draw
	game.get_viewport().get_texture().get_image().save_png("res://.test/bay/"+label+".png")


func _go(path: Array, label: String, sound: bool) -> void:
	var flat := Vector3(1,0,1)
	var distance := 0.0
	var steps: int = me.footsteps.counts.get("branches_stone",0)
	for target: Vector3 in path:
		var start: Vector3 = me.global_position
		var toward := (target-start)*flat
		var length := toward.length()
		if length<.1:
			continue
		me.auto_move = true
		for i in 360:
			var left: Vector3 = (target-me.global_position)*flat
			if left.length()<.08:
				break
			me.rotation.y = atan2(-left.x,-left.z)
			await game.get_tree().physics_frame
			if not me.is_on_floor() or absf(left.cross(toward.normalized()).y)>.38 or i==359:
				me.auto_move = false
				game._check(false,label+" stopped "+str(me.global_position)+" going to "+str(target))
				return
		distance += length
		if sound and distance>15 and distance-length<=15:
			me.auto_move = false
			await _picture(label)
	me.auto_move = false
	var heard: int = me.footsteps.counts.get("branches_stone",0)-steps
	game._check(heard>distance/3.0,"%s %.1f m, %d stone steps" % [label,distance,heard])


func run(visit: Node, check: bool, river: bool) -> void:
	game = visit
	me = game.me
	var bank := []
	var csv := FileAccess.open("res://staging/chatgpt/branches_west_turn.csv",FileAccess.READ)
	csv.get_csv_line()
	while not csv.eof_reached():
		var row := csv.get_csv_line()
		if row.size()==4:
			bank.append(Vector3(float(row[1]),float(row[3]),float(row[2])))
	var at: Vector3 = bank[0] if river else LAKE
	await game._nearby([],at)
	game.main.city.extra_anchors.erase(at)
	game.main.city.refresh()
	_look((bank[2]-bank[0]) if river else Vector3.FORWARD)
	if not check or game.failed:
		return
	for i in 1800:
		await game.get_tree().physics_frame
		if game.main.city.idle():
			break
	var path := [LAKE]
	for xy: Vector2 in RIM:
		var p := Vector3(6205+xy.x,0,-5464+xy.y)
		var hit: Dictionary = game._hit(p+Vector3.UP*38,p+Vector3.UP*31)
		if hit.is_empty():
			game._check(false,"missing ground at "+str(p))
			return
		path.append(hit.position)
	if not river:
		await _go(path,"lake_bend",true)
		if game.failed:
			return
		game._check(absf(me.global_position.y-34.035)<.05,"feet on west apron")
		path.reverse()
		await _go(path,"lake_return",true)
		if game.failed:
			return
		await game._drop(bank[0])
	await _go(bank,"river_bend",true)
	if game.failed:
		return
	bank.reverse()
	await _go(bank,"river_return",true)
	var here: Vector3 = game._court(74.5,66,0)
	var floor_hit: Dictionary = game._hit(here+Vector3.UP*11,here)
	if floor_hit.is_empty():
		game._check(false,"missing bank")
		return
	await game._drop(floor_hit.position)
	_look(-game.Z)
	await _picture("roots")
	me.auto_move = true
	for i in 120:
		await game.get_tree().physics_frame
	me.auto_move = false
	var v: float = (me.global_position-game._court(0,0,0)).dot(game.Z)
	game._check(v>=60 and v<61,"screen stops ground entry at %.2f m" % v)
