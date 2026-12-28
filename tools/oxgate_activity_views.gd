extends "res://tools/arcade.gd"
## OC139. Real streamed shops, local player camera and actual offer labels.
## One location per guarded run. No example scene placement or guitar performance.

var site := ""
var output := ""
var staged := false
var revisit := false
var keeper: Node
var anchor: Node3D
var address := ""
var cell: Vector2i
var pavement: Vector3
var door: Vector3
var station: Vector3
var tag := ""
var verb := ""
var key_id := ""
var eye: Camera3D
var done := false


func _ready() -> void:
	var flags := OS.get_cmdline_user_args()
	if "--solo" in flags and "--map=base:region" in flags and "--arcade-check" in flags and "--no-capture" in flags and ("--oc139=strickland" in flags or "--oc139=vault" in flags):
		var probe: Dictionary = Mods.maps["base:region"].duplicate()
		probe["far_view"] = false
		Mods.maps["base:region"] = probe
		print("OC156 begin_ms=", Time.get_ticks_msec())
	AudioServer.set_bus_mute(0, true)
	Net.no_capture = true
	super()


func _finish() -> void:
	if done:
		return
	done = true
	Input.action_release("move_fwd")
	Input.action_release("move_left")
	Input.action_release("use")
	print("SHOPVIEW ", site, " mode=", "staged" if staged else "walk", " revisit=", revisit)
	print("SHOPVIEW: ", "PASS" if failed == 0 else "FAIL")
	main.quit_quietly(0 if failed == 0 else 1)


func _timeout() -> void:
	if not done:
		_say(false, "bounded visual trial timed out")
		_finish()


func run() -> void:
	main = get_parent()
	get_tree().create_timer(110.0).timeout.connect(_timeout)
	var trial := ""
	var args := OS.get_cmdline_user_args()
	for arg in args:
		if arg.begins_with("--oc139="):
			site = arg.trim_prefix("--oc139=")
		if arg.begins_with("--oc139-trial="):
			trial = arg.trim_prefix("--oc139-trial=")
	staged = "--oc139-stage" in args
	revisit = "--oc139-return" in args
	_say(site in ["vault", "strickland"] and not (staged and revisit) and trial.is_valid_identifier() and trial.length() <= 48, "site, mode and unique trial name")
	_say("--solo" in args and "--map=base:region" in args and "--arcade-check" in args and "--no-capture" in args and DisplayServer.get_name() != "headless", "isolated region and window")
	_say(RenderingServer.get_current_rendering_driver_name().to_lower() == "d3d12" and AudioServer.get_driver_name() == "Dummy", "Windows D3D12 and dummy audio")
	if failed > 0:
		_finish()
		return
	output = ProjectSettings.globalize_path("res://.test/OC139-frames/" + trial)
	_say(not DirAccess.dir_exists_absolute(output) and DirAccess.make_dir_recursive_absolute(output) == OK, "fresh output folder")
	if failed > 0:
		_finish()
		return
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	eye = me.cam
	arc = get_node_or_null("/root/Hooks/base_arcade")
	gtr = get_node_or_null("/root/Hooks/base_guitar")
	_say(multiplayer.is_server() and arc != null and gtr != null and arc.checking and eye != null, "private solo host, player camera and both keepers")
	if failed > 0:
		_finish()
		return
	Net.ui_open = false
	AudioServer.set_bus_mute(0, true)
	main.economy.force = 1
	Rules.set_value("base:time_of_day", 14.0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:weather", false)
	get_window().size = Vector2i(1920,1080)
	me.first_person = true
	me._update_camera()
	if site == "vault":
		keeper = arc
		address = "The Vault"
		cell = Vector2i(-78,80)
		pavement = Vector3(-7837.6,0,7959.6)
		station = Vector3(-7834.2,0,7966.5)
		verb = "arcade"
	else:
		keeper = gtr
		address = "Strickland Guitars"
		cell = Vector2i(-73,80)
		pavement = Vector3(-7332.25,0,7959.5)
		station = Vector3(-7327.44,0,7968.0)
		verb = "guitar"
	door = Vector3(pavement.x, 0, 7962.5)
	tag = site + ("_staged_" if staged else "_walk_")
	print("SHOPVIEW start ",tag," return=",revisit," renderer=",RenderingServer.get_current_rendering_driver_name())
	await _arrive()
	if failed == 0:
		await _enter()
	if failed == 0:
		if site == "vault":
			await _game()
		else:
			await _take()
	if failed == 0 and not staged:
		await _leave()
	if failed == 0 and revisit:
		await _again()
	_finish()


func _nodes() -> Array[Node3D]:
	var found: Array[Node3D] = []
	for n in get_tree().get_nodes_in_group(verb + "_places"):
		if n is Node3D and n.is_inside_tree() and not n.is_queued_for_deletion() and n.get_parent().get_meta("about","") == address:
			found.append(n)
	return found


func _arrive() -> void:
	pavement.y = main.city.stand_on(pavement) + 0.6
	me.teleport(pavement)
	var ready_shop := func() -> bool:
		return main.city.is_loaded(cell) and not _nodes().is_empty() and not keeper.places.is_empty() and me.is_on_floor()
	await _until(ready_shop, 65.0)
	await _wait(0.35)
	var found := _nodes()
	_say(found.size() == 1 and ready_shop.call() and _xz(me.global_position - pavement).length() < 0.8, "one shop at street spawn, grounded on pavement")
	if failed > 0:
		return
	anchor = found[0]
	print("OC156 arrival_ms=", Time.get_ticks_msec(), " far_view=", main.city.map.get("far_view", true), " far_cells=", main.city.far.size(), " far_ways=", main.city.far_ways.size())
	print("OC156 address=", address, " anchor=", anchor.global_transform, " building=", anchor.get_parent().global_transform)
	for neighbour in [cell,cell + Vector2i.UP,cell + Vector2i.LEFT,cell + Vector2i.RIGHT]:
		if main.city.is_loaded(neighbour):
			var block: Dictionary = main.city.cell_at(neighbour)
			var levels := PackedFloat32Array()
			for pad in block.get("pads", []):
				levels.append(pad[4])
			print("OC156 cell=", neighbour, " id=", block["block_id"], " pad_y=", levels)
	var id := "test_" + verb
	key_id = keeper.key_of(id,anchor.global_position)
	var expected := Vector3.FORWARD if site == "vault" else Vector3.LEFT
	_say(str(anchor.get_meta(verb, "")) == id and _xz(anchor.global_position - station).length() < 0.02 and anchor.global_basis.z.dot(expected) > 0.999, "real placement and face")
	_say(keeper.places.has(key_id) and keeper.places[key_id]["node"] == anchor and keeper.offers_for(me).is_empty(), "registered with no pavement offer")
	if failed > 0:
		return
	if site == "vault":
		# Silence this one local cabinet without changing mod definitions or artwork.
		var local_conf: Dictionary = arc.places[key_id]["conf"].duplicate(true)
		local_conf["sounds"] = {}
		arc.places[key_id]["conf"] = local_conf
	_aim_at(Vector3(door.x,anchor.global_position.y+1.55,door.z))
	await _shot("entrance")


func _xz(v: Vector3) -> Vector3:
	return Vector3(v.x,0,v.z)


func _aim_at(at: Vector3) -> void:
	var flat := _xz(at-me.global_position)
	me.global_basis = Basis.looking_at(flat.normalized(),Vector3.UP)
	me.pitch = atan2(at.y - me.pivot.global_position.y,flat.length())
	me._update_camera()


# Physics-frame steering from branches_w1 and handplay, using the actual move action.
func _walk(to: Vector3, segment: String) -> void:
	if failed > 0:
		return
	var start := me.global_position
	var last := start
	var drift := 0.0
	var stride := 0.0
	var direction := _xz(to-start).normalized()
	me.pitch = -0.08
	me._update_camera()
	for frame in 250:
		var delta_xz := _xz(to-me.global_position)
		if delta_xz.length() < 0.05:
			break
		me.rotation.y = atan2(-delta_xz.x,-delta_xz.z)
		Input.action_press("move_fwd", clampf(delta_xz.length()*2.5,0.55,1.0))
		await get_tree().physics_frame
		var here := me.global_position
		stride = maxf(stride,_xz(here-last).length())
		drift = maxf(drift,direction.cross(_xz(here-start)).length())
		last = here
	Input.action_release("move_fwd")
	await _wait(0.18)
	_say(not Net.ui_open and me.is_on_floor() and drift < 0.22 and stride < 0.22 and _xz(me.global_position - to).length() < 0.10,
		"WALK %s from %s to %s actual %s lateral %.3f max_step %.3f" % [segment,start,to,me.global_position,drift,stride])


func _spot(dist: float) -> Vector3:
	return anchor.global_transform * Vector3(0,0,dist)


func _cross() -> Vector3:
	return Vector3(door.x,0,_spot(1.9).z)


func _enter() -> void:
	if staged:
		await _stand(anchor,Vector3(0,0,1.9),Vector3.ZERO)
	else:
		await _walk(door,"through entrance")
		if failed == 0:
			_aim_at(Vector3(door.x,anchor.global_position.y+1.45,_cross().z))
			await _shot("doorway")
		await _walk(_cross(),"inside aisle")
		if failed == 0:
			_aim_at(anchor.to_global(Vector3(0,1.28,0)))
			await _shot("aisle")
		await _walk(_spot(1.9),"approach")
	if failed > 0:
		return
	_aim_at(anchor.to_global(Vector3(0,1.04,0.3)) if site == "vault" else anchor.to_global(Vector3(0,1.31,0)))
	await _shot("cabinet" if site == "vault" else "stand")
	var dist := 1.12 if site == "vault" else 0.90
	if staged:
		await _stand(anchor,Vector3(0,0,dist),Vector3.ZERO)
	else:
		await _walk(_spot(dist),"offer")
	if failed > 0:
		return
	_aim_at(anchor.to_global(Vector3(0,1.49,0.36)) if site == "vault" else anchor.to_global(Vector3(0,1.34,0)))
	await _wait(0.35)
	var winner: Dictionary = main.offers.look(me)
	var prompt: String = main.offers.prompt_text()
	var label := str(winner.get("label",""))
	_say(winner.get("thing") == keeper and str(winner.get("verb","")) == verb and not label.is_empty() and prompt.contains(label), "live prompt " + prompt)
	_say(eye.global_basis.z.dot(anchor.global_basis.z) > 0.90 and absf(me.global_position.y-anchor.global_position.y)<0.15,"player facing activity on shop floor")
	await _shot("prompt")


func _leave() -> void:
	await _walk(_spot(1.9),"step back")
	await _walk(_cross(),"across aisle")
	await _walk(door,"to entrance")
	await _walk(pavement,"leave on foot")
	if failed > 0:
		return
	_say(keeper.offers_for(me).is_empty(),"no shop offer outside on return")
	_aim_at(Vector3(door.x,anchor.global_position.y+1.55,door.z))
	await _shot("outside")


func _again() -> void:
	var previous := key_id
	# Use the region's published spawn, well outside both local streaming discs.
	var far := Vector3(-200,0,-559)
	far.y = main.city.stand_on(far)+0.6
	me.teleport(far)
	var gone := func() -> bool:
		return not main.city.is_loaded(cell) and _nodes().is_empty() and not keeper.places.has(previous)
	await _until(gone,18.0)
	_say(gone.call(),"shop cell unloaded, group and keeper absent")
	if failed > 0:
		return
	tag = site+"_revisit_"
	await _arrive()
	if failed == 0:
		var idle := int(_arec(key_id).get("player",-1)) == 0 if site == "vault" else int(_grec(key_id).get("holder",-1)) == 0
		_say(previous == key_id and idle,"same idle activity key after streaming")
		if failed == 0:
			await _enter()


func _game() -> void:
	var peer := int(me.get("peer_id"))
	var wallet := "peer %d" % peer
	var before: int = main.economy.purse(wallet)
	var old_picture: String = arc.shown_sig(key_id)
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	_say(Net.ui_open and arc.mine.get("k","") == key_id and int(_arec(key_id).get("player",0)) == peer and main.economy.purse(wallet) == before-1, "live game, one coin")
	if failed > 0:
		return
	await _key("move_left")
	await _until(func(): return int(arc.mine.get("tick",0)) >= 8, 3.5)
	await _shot("playing")
	_say(old_picture != arc.shown_sig(key_id) and not arc.places[key_id]["sound"].playing, "changed from idle, no cabinet sound")
	await _key("use")
	await _until(func(): return int(_arec(key_id).get("player",-1)) == 0 and not Net.ui_open, 3.0)
	_say(arc.mine.is_empty() and int(_arec(key_id).get("player",-1)) == 0 and not Net.ui_open and str(_arec(key_id).get("line","")).begins_with("Walked off"), "Use ended game and released player")


func _quiet() -> bool:
	return int(_grec(key_id).get("notes",-1)) == 0 and int(gtr.heard_count.get(key_id,0)) == 0 and not gtr.places[key_id]["sound"].playing


func _take() -> void:
	var body: Node3D = gtr.places[key_id]["body"]
	var hook := anchor.to_global(Vector3(0,1.5,0))
	_say(body.is_visible_in_tree() and body.global_position.distance_to(hook)<0.05,"visible instrument at wall hook")
	if failed > 0:
		return
	main.offers.press(me, "use")
	await _until(func(): return gtr.held == key_id and Net.ui_open,3.0)
	await _wait(0.35)
	var hands := me.to_global(Vector3(0,1.15,-0.35))
	_say(gtr.held == key_id and int(_grec(key_id).get("holder",0)) == int(me.get("peer_id")) and _quiet() and body.global_position.distance_to(hands)<0.04, "silent pickup at hands " + str(body.global_position))
	if failed > 0:
		return
	_aim_at(hands)
	await _shot("pickup")
	await _key("use")
	await _until(func(): return gtr.held == "" and not Net.ui_open,3.0)
	await _wait(0.35)
	_say(gtr.held == "" and int(_grec(key_id).get("holder",-1)) == 0 and not Net.ui_open and _quiet() and body.global_position.distance_to(hook)<0.05,"Use returned instrument to wall, zero notes")
	_aim_at(anchor.to_global(Vector3(0,1.34,0)))
	await _shot("returned")


func _shot(label: String) -> void:
	if failed > 0 or done:
		return
	for i in 3:
		await get_tree().physics_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	if label == "playing":
		# The keeper redraws at 4 Hz. Read the frame on a matching live tick.
		for i in 45:
			if arc.mine.is_empty() or int(arc.mine["tick"]) > 12 or arc.shown_sig(key_id) == arc.sig_of(key_id,arc.state_of(key_id)):
				break
			await RenderingServer.frame_post_draw
	var view := get_viewport()
	var pic := view.get_texture().get_image()
	_say(eye == view.get_camera_3d() and me.first_person and eye.global_position.distance_to(me.pivot.global_position)<0.10 and pic != null and pic.get_size()==Vector2i(1920,1080),"1920x1080 first-person frame " + label)
	if failed > 0 or done:
		return
	_say(AudioServer.is_bus_mute(0), "master muted")
	var prompt: String = main.offers.prompt_text()
	var file := tag+label+".png"
	_say(pic.save_png(output.path_join(file))==OK,"saved " + file)
	print("SHOPVIEW frame=",file," key=",key_id," feet=",me.global_position," eye=",eye.global_position," look=",-eye.global_basis.z," fov=",eye.fov," prompt=",prompt)
	if label == "prompt":
		var won: Dictionary = main.offers.look(me)
		_say(won.get("thing") == keeper and not prompt.is_empty() and prompt.contains(str(won.get("label",""))),"prompt at capture")
	if label == "playing":
		_screen(pic)
	if label == "pickup":
		var body: Node3D = gtr.places[key_id]["body"]
		_say(gtr.held == key_id and _quiet() and eye.is_position_in_frustum(body.to_global(Vector3(0,-0.45,0))) and eye.is_position_in_frustum(body.to_global(Vector3(0,0.29,0))),"body and head in frame, no notes")


func _screen(pic: Image) -> void:
	var tick := int(arc.mine.get("tick",-1))
	var current: String = arc.shown_sig(key_id)
	_say(Net.ui_open and tick >= 8 and tick <= 12 and int(arc.mine.get("lane",-1)) == 0 and current == arc.sig_of(key_id,arc.state_of(key_id)), "steered left on live tick %d, texture %s" % [tick,current])
	var quad: MeshInstance3D = arc.places[key_id]["screen"]
	var scale := Vector2(pic.get_size()) / get_viewport().get_visible_rect().size
	var corners: Array[Vector2] = []
	for off in [Vector3(-0.21,0.30,0),Vector3(0.21,0.30,0),Vector3(-0.21,-0.30,0),Vector3(0.21,-0.30,0)]:
		var world := quad.to_global(off)
		_say(eye.is_position_in_frustum(world),"cabinet screen corner visible to camera")
		corners.append(eye.unproject_position(world)*scale)
	print("SHOPVIEW screen TL TR BL BR ",corners)
	var x0 := ceili(maxf(corners[0].x,corners[2].x))
	var x1 := floori(minf(corners[1].x,corners[3].x))
	var y0 := ceili(maxf(corners[0].y,corners[1].y))
	var y1 := floori(minf(corners[2].y,corners[3].y))
	_say(x1-x0 >= 280 and y1-y0 >= 420 and x0>=0 and y0>=0 and x1<=pic.get_width() and y1<=pic.get_height(),"upright screen interior at least 280x420 px")
	if failed > 0:
		return
	var car := 0
	var cones := 0
	for y in range(y0,y1,3):
		for x in range(x0,x1,3):
			var c := pic.get_pixel(x,y)
			if x < x0+(x1-x0)*0.4 and y > y0+(y1-y0)*0.8 and c.b > c.r+0.18 and c.g > c.r+0.15:
				car += 1
			if y < y0+(y1-y0)*0.8 and c.r > c.g+0.08 and c.g > c.b+0.10:
				cones += 1
	_say(car >= 20 and cones >= 20, "viewport samples, cyan car lower left %d, orange cones above %d" % [car,cones])
