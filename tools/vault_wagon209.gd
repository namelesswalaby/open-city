extends "res://tools/arcade.gd"
## OC209. Full regional host, single staged start, streamed shop, one transient wagon.
## Only the inherited waiting, key, record and reporting helpers are used.
const Mix220 := preload("res://core/options.gd")
const CELL := Vector2i(-78,80)
const ID := "base:wagon"
const PARK := Vector3(-7834.2,0.6,7955.7)
const START := Vector3(-7834.2,0,7958.45)
const PAVEMENT := Vector3(-7837.6,0,7959.6)
const DOOR := Vector3(-7837.6,0,7962.5)
var wagon: Node3D
var hud: Node
var cabinet: Node3D
var ident := ""
var peer := 0
var wallet := ""
var balance := 0
var money := []
var paid := false
var first_panel := 0
var stop_point := Vector3.ZERO
var foot_layer := 0
var foot_mask := 0
var stale := 0
var taken := 0
var made := 0
var freed := 0
var done209 := false
var began := 0

func _ready() -> void:
	AudioServer.set_bus_mute(0,true)
	Net.no_capture = true
	super()

func _end209() -> void:
	if done209:
		return
	done209 = true
	Input.action_release("move_fwd")
	Input.action_release("use")
	if is_instance_valid(me):
		me.auto_drive = null
		me.auto_hand = 0.0
	print("OC209 ", "PASS" if failed == 0 else "FAIL", " failures=",failed," ms=",Time.get_ticks_msec()-began)
	get_tree().quit(0 if failed == 0 else 1)

func _deadline209() -> void:
	if not done209:
		_say(false,"OC209 bounded host timeout")
		_end209()

func _money209(src: String, dest: String, amount: int, why: String) -> void:
	if src == "purse:" + wallet or dest == "purse:" + wallet:
		money.append([src,dest,amount,why])
		print("OC209 transfer ", JSON.stringify(money[-1]))

func _cost() -> bool:
	var wanted := [["purse:" + wallet,"town",1,"an arcade game"]] if paid else []
	return money == wanted and main.economy.purse(wallet) == balance - int(paid)

func _panels209() -> int:
	return main.vehicle_band.get_children().filter(func(c): return c.name == "DrivingHud" and not c.is_queued_for_deletion()).size()

func _clear209() -> bool:
	if not is_instance_valid(wagon) or me.in_car or me.vehicle != null or me.riding != -1 or me.pending_vehicle != null or me.pending_ride != null:
		return false
	if me.dead or me.stop_to_leave or me._stale_hold != stale or me.collision_layer != foot_layer or me.collision_mask != foot_mask:
		return false
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id == peer or v.seat_of(peer) >= 0:
			return false
	return wagon.driver_id == 0 and hud.panel == null and hud.shown_for == null and hud.read.is_empty() and _panels209() == 0

func _driver209() -> bool:
	return is_instance_valid(wagon) and me.vehicle == wagon and me.in_car and me.riding < 0 and wagon.driver_id == peer and wagon.seat_of(peer) < 0 and me.pending_vehicle == null and me.pending_ride == null and not Net.ui_open and not me.dead and me._stale_hold == stale and me.collision_layer == 0 and me.collision_mask == 0

func _panel209() -> bool:
	if not _driver209() or hud.driving() != wagon or hud.shown_for != wagon or hud.panel == null or not hud.panel.is_visible_in_tree() or _panels209() != 1:
		return false
	var r: Dictionary = hud.read
	return r.has("health") and r.has("speed_ms") and r.has("speed") and str(r.get("gear","")) != "" and hud._gear.text == str(r["gear"]) and hud._speed.text == "%d" % roundi(float(r["speed"])) and not bool(Rules.get_value("base:radio")) and r.get("station","") == "" and r.get("song","") == ""

func _mark209(stage: String) -> void:
	_say(AudioServer.is_bus_mute(0) and AudioServer.get_driver_name()=="Dummy","OC220 silent " + stage)
	var pos := me.global_position
	var wp := wagon.global_position
	print("OC209 state ",JSON.stringify({"stage":stage,"pos":[pos.x,pos.y,pos.z],"car":[wp.x,wp.y,wp.z],"vehicle_id":wagon.get_instance_id(),
		"peer":peer,"driver":wagon.driver_id,"riding":me.riding,"in_car":me.in_car,"held":Net.ui_open,"mask":me.collision_mask,
		"panel":hud.panel.get_instance_id() if hud.panel else 0,"panels":_panels209(),"made":int(hud.stats.made)-made,"freed":int(hud.stats.freed)-freed,
		"speed":wagon.linear_velocity.length(),"speed_ms":hud.read.get("speed_ms",-1),"speed_label":hud._speed.text if hud.panel else "",
		"label":main.offers.prompt_text(),"cash":main.economy.purse(wallet),"moves":money.size(),"stale":me._stale_hold-stale,
		"cleanup_clock":me._stale_seat,"tick":_arec(ident).get("tick",-1),"games":_arec(ident).get("games",0),"ms":Time.get_ticks_msec()-began}))

func _wait_frames209() -> void:
	await get_tree().process_frame
	await get_tree().process_frame

func _take209(number: int) -> void:
	_aim_at(wagon.global_position + Vector3.UP * 0.65)
	await _wait(0.22)
	var win: Dictionary = main.offers.look(me)
	var offered: String = main.offers.prompt_text()
	var ready: bool = _clear209() and not Net.ui_open and _cost() and me.is_on_floor() and win.get("verb") == "car" and win.get("thing") == wagon and offered.contains("Get in") and arc.offers_for(me).is_empty()
	_mark209("door%d" % number)
	_say(ready,"real wagon offer %d %s" % [number,offered])
	if not ready:
		return
	var picked: Dictionary = main.offers.press(me,"use")
	_say(picked.get("thing") == wagon and me.pending_vehicle == wagon and me._stale_seat == 0.0,"request wheel via winning offer and reset stale grant timer")
	await _until(func(): return _driver209(),2.0)
	await _wait_frames209()
	var correct: bool = _panel209() and _cost() and int(hud.stats.made) == made + number and int(hud.stats.freed) == freed + number - 1
	if correct and number == 1:
		first_panel = hud.panel.get_instance_id()
	elif correct:
		correct = hud.panel.get_instance_id() != first_panel
	_say(correct, "sole driver and fresh driving HUD %d" % number)
	_mark209("seat%d" % number)

func _drive209(number: int) -> void:
	var origin := wagon.global_position
	var peak := 0.0
	var limit := 2.0 if number == 1 else 1.45
	me.auto_drive = Vector3(1,0,0)
	for k in 180:
		await get_tree().physics_frame
		if not _driver209():
			break
		peak = maxf(peak,-wagon.linear_velocity.x)
		if origin.x - wagon.global_position.x >= limit:
			break
	me.auto_drive = Vector3.ZERO
	await _wait_frames209()
	var actual: float = wagon.linear_velocity.length()
	var shown := float(hud.read.get("speed_ms",-1.0))
	_mark209("rolling%d" % number)
	_say(_panel209() and _cost() and peak > 1.0 and actual > 1.0 and shown > 0.5 and absf(actual-shown) < 0.7 and int(hud._speed.text)>0 and origin.x-wagon.global_position.x >= limit,"wagon motion and displayed speed %d" % number)
	me.auto_drive = Vector3(0,0,1)
	for k in 120:
		await get_tree().physics_frame
		if wagon.linear_velocity.length() < 0.15:
			break
	await _wait(0.18)
	var now := wagon.global_position
	_say(_panel209() and _cost() and wagon.linear_velocity.length() < 0.25 and absf(now.z-PARK.z)<0.45 and now.x > -7845.0 and wagon.global_basis.y.y>0.9 and not wagon.wrecked,"stationary upright at Main curb %d" % number)
	_mark209("stopped%d" % number)
	me.auto_drive = null
	if number == 1:
		stop_point = now

func _foot209(to: Vector3, label: String) -> void:
	if failed:
		return
	await _walk(to,label)
	_say(_clear209() and not Net.ui_open and _cost() and _xz(wagon.global_position-stop_point).length()<0.45,"foot controls, wagon and cash stable " + label)
	_mark209(label)

func _visit209() -> void:
	me._use()
	await _until(func(): return _clear209() and me.is_on_floor(),2.0)
	await _wait(0.60)
	var outside := me.global_position
	_say(_clear209() and _cost() and not Net.ui_open and me.is_on_floor() and outside.z > stop_point.z + 1.2 and _xz(outside-stop_point).length()<2.8 and arc.offers_for(me).is_empty(),"normal driver exit on sidewalk side, no shop offer or stale assignment")
	_mark209("exit")
	var aisle := cabinet.to_global(Vector3(0,0,1.9))
	var cross := Vector3(DOOR.x,0,aisle.z)
	await _foot209(PAVEMENT,"pavement")
	await _foot209(DOOR,"entry")
	await _foot209(cross,"aisle")
	await _foot209(aisle,"approach")
	await _foot209(cabinet.to_global(Vector3(0,0,1.12)),"stand")
	if failed:
		return
	_aim_at(cabinet.to_global(Vector3(0,1.49,0.36)))
	await _wait(0.35)
	var win: Dictionary = main.offers.look(me)
	var label := str(win.get("label",""))
	var prompt: String = main.offers.prompt_text()
	_say(win.get("thing")==arc and win.get("verb")=="arcade" and label=="Play CONE RUN ($1)" and prompt.contains(label) and int(_arec(ident).get("player",-1))==0 and _cost() and _clear209(),"live Vault prompt " + prompt)
	_mark209("prompt")
	if failed:
		return
	main.offers.press(me,"use")
	paid = true
	await _until(func(): return int(arc.mine.get("tick",-1))>=2,2.0)
	_say(_cost() and Net.ui_open and arc.mine.get("k")==ident and int(_arec(ident).get("player",0))==peer and int(_arec(ident).get("games",0))==1 and int(_arec(ident).get("tick",0))>0 and _clear209() and not arc.places[ident]["sound"].playing and main.offers.prompt_text().is_empty(),"paid once, live tick, held at silent cabinet")
	_mark209("active")
	if failed:
		return
	await _key("use")
	await _until(func(): return int(_arec(ident).get("player",-1))==0 and not Net.ui_open,2.0)
	await _wait(0.20)
	_say(_cost() and _clear209() and not Net.ui_open and arc.mine.is_empty() and str(_arec(ident).get("line","")).begins_with("Walked off"),"Use releases player and leaves driving HUD clear")
	_mark209("released")
	await _foot209(aisle,"back")
	await _foot209(cross,"across")
	await _foot209(DOOR,"doorway")
	await _foot209(PAVEMENT,"outside")
	await _foot209(Vector3(stop_point.x,0,PARK.z+2.75),"return")

func run() -> void:
	main = get_parent()
	began = Time.get_ticks_msec()
	get_tree().create_timer(110.0).timeout.connect(_deadline209)
	# Deferred run starts after Main._ready has initialized the private shipped mix.
	var was_muted := AudioServer.is_bus_mute(0)
	var old_master := Mix220.value("master")
	Mix220.set_value("master",Mix220.LEAST,false)
	print("OC220 mix ",JSON.stringify({"before":was_muted,"db_before":old_master,"after":AudioServer.is_bus_mute(0),"db_after":Mix220.value("master")}))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	hud = main.drive_hud
	arc = get_node_or_null("/root/Hooks/base_arcade")
	peer = int(me.peer_id)
	var args := OS.get_cmdline_user_args()
	var session := args.has("--oc209") and args.has("--host") and args.has("--map=base:region") and args.has("--arcade-check") and args.has("--no-capture") and DisplayServer.get_name()=="headless" and AudioServer.get_driver_name()=="Dummy"
	_say(session and multiplayer.is_server() and multiplayer.get_peers().is_empty() and peer == 1 and arc != null and arc.checking and main.map_id=="base:region" and main.city.map.get("far_view",true),"private full region, host alone, real keeper")
	if failed:
		_end209()
		return
	Net.ui_open = false
	main.economy.force = 1
	for rule in ["base:pedestrians","base:traffic","base:police","base:day_length"]:
		Rules.set_value(rule,0)
	Rules.set_value("base:weather",false)
	Rules.set_value("base:radio",false)
	Rules.set_value("base:time_of_day",14.0)
	# Use the normal local camera rig for these three aims, including on a headless host.
	me.make_view()
	_say(is_instance_valid(me.pivot) and is_instance_valid(me.arm) and is_instance_valid(me.cam) and AudioServer.is_bus_mute(0),"OC220 real view and muted test mix")
	if failed:
		_end209()
		return
	me.first_person = true
	me._update_camera()
	var start := START
	start.y = main.city.stand_on(start)+0.6
	me.teleport(start)
	await _until(func(): return main.city.is_loaded(CELL) and not arc.places.is_empty() and me.is_on_floor(),55.0)
	await _wait(0.50)
	var hits: Array[Node3D] = []
	for n in get_tree().get_nodes_in_group("arcade_places"):
		if n is Node3D and n.get_parent().get_meta("about","") == "The Vault":
			hits.append(n)
	_say(main.city.is_loaded(CELL) and main.city.cell_at(CELL).get("block_id")=="base:oxgate_main_13s" and hits.size()==1 and _xz(me.global_position-START).length()<0.5 and me.is_on_floor(),"full streamed shop and one staged pedestrian start")
	if failed:
		_end209()
		return
	cabinet = hits[0]
	ident = arc.key_of("test_arcade",cabinet.global_position)
	_say(arc.places.has(ident) and arc.places[ident]["node"]==cabinet and cabinet.global_basis.z.dot(Vector3.FORWARD)>0.999 and _xz(cabinet.global_position-Vector3(-7834.2,0,7966.5)).length()<0.02 and arc.offers_for(me).is_empty(),"real street-facing Vault cabinet")
	if failed:
		_end209()
		return
	var conf: Dictionary = arc.places[ident]["conf"].duplicate(true)
	conf["sounds"] = {}
	arc.places[ident]["conf"] = conf
	wallet = "peer %d" % peer
	balance = main.economy.purse(wallet)
	main.economy.money_moved.connect(_money209)
	foot_layer = me.collision_layer
	foot_mask = me.collision_mask
	stale = me._stale_hold
	taken = main.offers.done.size()
	made = hud.stats.made
	freed = hud.stats.freed
	wagon = main.spawn_entity({"id":ID,"xform":Transform3D(Basis(Vector3.UP,-PI*0.5),main.ground(PARK)),"transient":true})
	await _wait(1.35)
	_say(is_instance_valid(wagon) and wagon.def_id == ID and wagon.figure != null and Mods.data("figures")[ID]["model"]=="models/wagon_painted.glb" and _xz(wagon.global_position-PARK).length()<0.35 and wagon.linear_velocity.length()<0.35 and foot_layer!=0 and foot_mask!=0 and stale==0 and balance==50 and _cost(),"catalog wagon settled in parking strip, clean purse and seat state")
	if failed==0:
		await _take209(1)
	if failed==0:
		await _drive209(1)
	if failed==0:
		await _visit209()
	if failed==0:
		await _take209(2)
	if failed==0:
		await _drive209(2)
	if failed==0:
		var actions := []
		for event in main.offers.done.slice(taken):
			actions.append(event[0])
		print("OC220 final ",JSON.stringify({"actions":actions==["car","arcade","car"],"driver":_driver209(),"panel":_panel209(),"cost":_cost(),
			"games":int(_arec(ident).get("games",0)),"player":int(_arec(ident).get("player",-1)),"mine_empty":arc.mine.is_empty(),
			"alone":multiplayer.get_peers().is_empty(),"muted":AudioServer.is_bus_mute(0)}))
		_say(actions==["car","arcade","car"] and _driver209() and _panel209() and _cost() and int(_arec(ident).get("games",0))==1 and int(_arec(ident).get("player",-1))==0 and arc.mine.is_empty() and multiplayer.get_peers().is_empty() and AudioServer.is_bus_mute(0),"only car, arcade, car taken. One charge and driver restored")
		print("OC209 offers ",JSON.stringify(actions))
	_end209()

func _xz(v: Vector3) -> Vector3:
	return Vector3(v.x,0,v.z)


func _aim_at(at: Vector3) -> void:
	var flat := _xz(at-me.global_position)
	me.global_basis = Basis.looking_at(flat.normalized(),Vector3.UP)
	me.pitch = atan2(at.y - me.pivot.global_position.y,flat.length())
	me._update_camera()
	print("OC220 aim ",JSON.stringify({"pivot":me.pivot.get_instance_id(),"camera":me.cam.get_instance_id(),"pitch":me.pitch,"range":flat.length()}))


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
