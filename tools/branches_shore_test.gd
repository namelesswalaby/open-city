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


## --solo --map=base:region --visit --visit-shore --visit-check --visit-film
func _key(code: Key, shift := false) -> void:
	for down in [true,false]:
		var key := InputEventKey.new()
		key.keycode = code
		key.physical_keycode = code
		key.shift_pressed = shift
		key.pressed = down
		Input.parse_input_event(key)
		await game.get_tree().process_frame


func _filming() -> void:
	var photo = game.main.photo
	var rules = game.get_node("/root/Rules")
	var keeper = game.main.weather_keeper
	await _key(KEY_F6)
	Input.action_press("jump")
	await game.get_tree().create_timer(1.8).timeout
	Input.action_release("jump")
	_look(Vector3(1,0,.45))
	if "--visit-film-break" not in OS.get_cmdline_user_args():
		await _key(KEY_F4)
	var hint = game.main.hud.get_node("VisitHint")
	game._check(not game.main.hud.visible and not hint.is_visible_in_tree(),"clean frame hides HUD and hover prompt")
	if game.failed:
		return
	rules.set_value("base:time_of_day",23.75)
	await _key(KEY_BRACKETRIGHT)
	game._check(rules.get_value("base:time_of_day")==0.0,"quarter hour across midnight")
	await _key(KEY_BRACKETLEFT,true)
	game._check(rules.get_value("base:time_of_day")==23.0,"shift back an hour")
	rules.set_value("base:time_of_day",19.25)
	await _picture("film_dusk")
	var place: Vector3 = me.global_position
	for state in ["overcast","drizzle","rain","storm","fog","clear"]:
		await _key(KEY_F2)
		await game.get_tree().create_timer(.6).timeout
		game._check(keeper.record.state==state and me.global_position.distance_to(place)<.02,
				"hold %s without changing position" % state)
		if state=="rain":
			await game.get_tree().create_timer(4.0).timeout
			await _picture("film_rain")
	await _key(KEY_P)
	game._check(photo.active and not photo._panel.visible,"clean frame follows photo camera")
	await game.get_tree().process_frame
	var framing: Transform3D = photo.cam.global_transform
	await _key(KEY_F2,true)
	await _key(KEY_BRACKETRIGHT,true)
	await game.get_tree().create_timer(.6).timeout
	game._check(keeper.record.state=="fog" and rules.get_value("base:time_of_day")==20.25,"reverse weather and advance hour in photo mode")
	game._check(photo.cam.global_transform.is_equal_approx(framing),"photo camera stays framed")
	await _key(KEY_F4)
	game._check(photo._panel.visible and not game.main.hud.visible,"show photo controls only")
	await _key(KEY_F4)
	await _key(KEY_ESCAPE)
	game._check(not photo.active and not game.main.hud.visible,"leave photo mode clean")
	await _key(KEY_F4)
	game._check(game.main.hud.visible and hint.is_visible_in_tree(),"restore HUD and hover prompt")
	await _picture("film_controls")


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
	if "--visit-film" in OS.get_cmdline_user_args():
		await _filming()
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
