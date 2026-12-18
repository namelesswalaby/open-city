## North Arrivals. Only the host assigns keys. A saved entitlement outlives its temporary bay.
extends Node

const Look = preload("res://core/look.gd")
const Batch = preload("res://core/batch.gd")
const Station = preload("res://mods/base/ways/north_station.gd")
const RELEASE = Vector3(843,29.79,-10358)
const PHONE = Vector3(824,30.94,-10298.5)
const DESK = Vector3(833.9,30.68,-10360)
const CAR = "example_car:kestrel"
const COUNT = 18
var active := false
var site: Node3D
var fresh := {}
var stock := {}  # real vehicles, only for issued keys
var spares := {}
var parked_mesh: ArrayMesh
var parked_row: StaticBody3D
var drawn := []
var keys := {}
var emptied := {}
var calls := {}
var card: Label
var route_until := 0
var route_grace := 0
var waiting := {}
var next_update := 0
# Item 615: when the route card ends at the Plat, the race flags (mods/base/scripts/races.gd, PLAT RUN's start,
# approached from the east) are pinned on the map and one line says what is next, for NEXT_MS.
const FLAGS = Vector3(219,0,-850)
const NEXT_LINE = " THE PLAT    /    Race flags pinned on your map: stop before them, facing west "
const NEXT_MS = 12000
var next_until := 0
var card_said := ""   # the card's line as last worked out (for tools/north_arrivals.gd --north-plat; headless too)
var break_plat := OS.get_cmdline_user_args().has("--north-break=plat")   # made fault: the route ends with nothing next, as before

func _ready() -> void:
	Hooks.on("world_opened", _opened)
	Hooks.on("new_resident", _new)
	Hooks.on("player_comes_back", _start)
	Hooks.on("player_joined", _joined)
	Hooks.on("player_left", _left)
	Hooks.on("vehicle_entered", _collected)
	add_to_group("offer_providers")

func _opened(info) -> void:
	var args = OS.get_cmdline_user_args()
	active = info.map == "base:region" and (info.save.main.plays_only() or args.has("--north-check") or args.has("--north-arrivals"))
	info.save.wait_for_identity = active
	fresh.clear()

func _new(info) -> void:
	if not active:
		return
	var main = get_tree().current_scene
	if main.players.has_node(str(info.id)):
		return # a late mark after a visitor already entered the game
	info.record.arrival = "pending"
	fresh[info.id] = _spot(main)

func _spot(main) -> Vector3:
	for i in 36:
		var p = RELEASE + Vector3([0,-1,1,-2,-3,-4][i%6]*1.62,0,[0,-1,-2,1,-3,2][floori(i/6.0)]*1.7)
		var clear := true
		for body in main.players.get_children():
			if body.global_position.distance_to(p)<1.28:
				clear = false
		for other in fresh.values():
			if other.distance_to(p)<1.28:
				clear = false
		if clear:
			return p
	return RELEASE + Vector3(0,0,7)

func _start(info) -> void:
	if info.why == "join" and fresh.has(info.id):
		info.at = fresh[info.id]

func _joined(info) -> void:
	if fresh.erase(info.id):
		# Spawn the site and serve the player once physics is available.
		next_update = 0

func _left(info) -> void:
	fresh.erase(info.id)
	calls.erase(info.id)
	waiting.erase(info.id)
	if keys.has(info.id):
		var car = stock.get(keys[info.id])
		stock.erase(keys[info.id])
		if is_instance_valid(car):
			car.queue_free()
		keys.erase(info.id)
		_publish()

func _publish() -> void:
	var locks := {}
	for bay in stock:
		var car = stock[bay]
		if is_instance_valid(car):
			locks[str(car.name)] = car.reserved_for
	Net.share("north_keys",{"bays":keys.duplicate(),"locks":locks,"parked":spares.keys()})

func _collected(info) -> void:
	var bay = keys.get(info.driver,0)
	if not bay or stock.get(bay) != info.vehicle:
		return
	var main = get_tree().current_scene
	var rec: Dictionary = main.world_save.record(info.driver)
	if rec.get("arrival") != "pending":
		return
	rec.arrival = "collected"
	main.world_save.changed()
	info.vehicle.reserved_for = 0
	info.vehicle.freeze = false
	info.vehicle.sleeping = false
	stock.erase(bay)
	keys.erase(info.driver)
	emptied[bay] = Time.get_ticks_msec()+60000
	_publish()
	_show_route.rpc_id(info.driver)

@rpc("authority","call_local","reliable")
func _show_route() -> void:
	route_grace = Time.get_ticks_msec()+2500
	route_until = Time.get_ticks_msec()+900000

static func parking(bay: int) -> Vector3:
	return Vector3(853,29.54,-10344+4*(bay-1))

func _clear(main,at: Vector3) -> bool:
	for car in get_tree().get_nodes_in_group("vehicles"):
		var d: Vector3 = car.global_position-at
		if absf(d.x)<5.2 and absf(d.z)<3.75 and absf(d.y)<4:
			return false
	for p in main.players.get_children():
		if p.global_position.distance_to(at)<3:
			return false
	return true

# The unissued row uses one mesh and one collision body on each machine.
# Switching a bay from the batch to a full car happens only at key issue.
func _draw_row(bays: Array) -> void:
	if bays==drawn and (bays.is_empty() or is_instance_valid(parked_row)):
		return
	if is_instance_valid(parked_row):
		parked_row.queue_free()
	drawn = bays.duplicate()
	if bays.is_empty():
		return
	if parked_mesh==null:
		var model = Mods.model(Mods.dir_of("base").path_join("models/kestrel.glb"))
		if model==null:
			return
		parked_mesh = Batch.flatten(model,{"tinted":["paint"],"separate":["roof","glass"]})
		var spec: Dictionary = Mods.defs.get(CAR,{})
		parked_mesh.surface_set_material(1,Look.mat(spec.get("roof_color","#142927")))
		parked_mesh.surface_set_material(2,Look.mat(spec.get("glass_color","#8fb4c858")))
		model.free()
	parked_row = StaticBody3D.new()
	site.add_child(parked_row)
	var body := BoxShape3D.new()
	body.size = Vector3(4.22,1.28,1.83)
	var poses := []
	var paints := []
	var green := Color.from_string(str(Mods.defs.get(CAR,{}).get("color","#187358")),Color("187358"))
	for bay in bays:
		var pos := site.to_local(parking(bay))
		var bumper := CollisionShape3D.new()
		bumper.shape = body
		bumper.position = pos+Vector3.UP*.7
		parked_row.add_child(bumper)
		poses.append(Transform3D(Basis(Vector3.UP,PI/2),pos))
		paints.append(green)
	parked_row.add_child(Batch.many(parked_mesh,poses,paints))

func _issue(main,peer: int) -> bool:
	for bay in range(1,COUNT+1):
		if not spares.has(bay):
			continue
		var xf := Transform3D(Basis(Vector3.UP,PI/2),parking(bay))
		var car = main.spawn_entity({"id":CAR,"xform":xf,"transient":true,"arrival_bay":bay})
		if car==null:
			return false
		car.freeze = true
		car.reserved_for = peer
		stock[bay] = car
		spares.erase(bay)
		waiting.erase(peer)
		keys[peer] = bay
		return true
	return false

func _serve(main,now: int) -> void:
	var equipped := Mods.defs.has(CAR)
	var changed := false
	for bay in range(1,COUNT+1):
		if spares.has(bay):
			continue
		var car = stock.get(bay)
		if is_instance_valid(car) and not car.wrecked:
			continue
		if stock.has(bay):
			keys.erase(keys.find_key(bay))
			stock.erase(bay)
			changed = true
		if equipped and now>=emptied.get(bay,0) and _clear(main,parking(bay)):
			spares[bay] = true
			changed = true
	if active:
		for p in main.players.get_children():
			var peer = p.peer_id
			if keys.has(peer) or p.global_position.distance_to(RELEASE)>14:
				continue
			if main.world_save.record(peer).get("arrival") != "pending":
				continue
			if _issue(main,peer):
				changed = true
			elif not waiting.has(peer):
				waiting[peer] = true
				_notice.rpc_id(peer,"All bays occupied. Wait at the release desk." if equipped else "Your key is held. Kestrel requires the example_car mod.")
	if changed:
		_publish()

func _physics_process(_delta: float) -> void:
	var now := Time.get_ticks_msec()
	if now<next_update:
		return
	next_update = now+200
	var main = get_tree().current_scene
	if main == null or not main.get("in_game") or main.get("map_id") != "base:region":
		return
	var nearby := false
	var yard := false
	for p in main.players.get_children():
		var d = p.global_position.distance_to(Vector3(815,30,-10280))
		nearby = nearby or d<870
		yard = yard or d<335
	if nearby and not is_instance_valid(site):
		site = Station.new()
		main.world.add_child(site)
		site.build(main.city)
	elif not nearby and is_instance_valid(site):
		site.queue_free()
		site = null
	if multiplayer.is_server():
		if yard:
			_serve(main,now)
		elif not stock.is_empty() or not spares.is_empty():
			for v in stock.values():
				if is_instance_valid(v):
					v.queue_free()
			stock.clear()
			spares.clear()
			keys.clear()
			_publish()
	elif nearby:
		var locks = Net.shared.get("north_keys",{}).get("locks",{})
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.get_meta("data",{}).has("arrival_bay"):
				v.reserved_for = locks.get(str(v.name),0)
	if nearby:
		_draw_row(Net.shared.get("north_keys",{}).get("parked",[]))
	if nearby or route_until > 0 or (is_instance_valid(card) and card.visible):
		_update_card(main,now)

func _update_card(main,now: int) -> void:
	var peer = multiplayer.get_unique_id()
	var p = main.players.get_node_or_null(str(peer))
	var bay = Net.shared.get("north_keys",{}).get("bays",{}).get(peer,0)
	var message := ""
	if p and bay and p.global_position.distance_to(RELEASE)<145:
		message = " NORTH ARRIVALS     /     KEY %02d \n KESTREL     •     BAY %02d     •     $0.00 "%[bay,bay]
	elif p and now < route_until and p.in_car:
		var pos: Vector3 = p.global_position
		if pos.z < -9690:
			message = " THE PLAT    /    Turn right at the country road "
		elif pos.z < -9610 and pos.x > -32:
			message = " THE PLAT    /    Cross the bridge, then turn left "
		elif pos.x < 0 and pos.z < -8030:
			message = " THE PLAT    /    Turn left at the next crossroads "
		elif pos.z < -7630:
			message = " THE PLAT    /    Take the southbound ramp "
		elif pos.z > -2100 and pos.z < -1130:
			message = " THE PLAT    /    Exit right "
		elif pos.z > -1130:
			route_until = 0
			if not break_plat:
				_plat_next(main,now)
	elif route_until > 0 and now>route_grace:
		route_until = 0
	if message == "" and now < next_until:
		message = NEXT_LINE
	card_said = message
	if DisplayServer.get_name()=="headless" or OS.get_cmdline_user_args().has("--shots"):
		return
	if message != "" and not is_instance_valid(card):
		var layer := CanvasLayer.new()
		add_child(layer)
		card = Label.new()
		layer.add_child(card)
		card.position = Vector2(24,122)
		var paper := StyleBoxFlat.new()
		paper.bg_color = Color("e8d7a9")
		paper.border_color = Color("176054")
		paper.border_width_left = 8
		paper.content_margin_top = 6
		paper.content_margin_bottom = 6
		card.add_theme_stylebox_override("normal",paper)
		card.add_theme_color_override("font_color",Color("163b38"))
	if is_instance_valid(card):
		card.text = message
		card.visible = message != ""

## The route is over: the Plat's race flags pinned on this player's map, and the next line on the card.
func _plat_next(main,now: int) -> void:
	next_until = now+NEXT_MS
	if main.get("map_view") != null:
		main.map_view.set_waypoint(FLAGS)

func offers_for(p) -> Array:
	if not is_instance_valid(site):
		return []
	if p.global_position.distance_to(PHONE)<2.2:
		return [{"verb":"pickup_call","label":"Call for pickup","at":PHONE,"thing":self,"do":_use_phone}]
	if p.global_position.distance_to(DESK)<2.5:
		return [{"verb":"key","label":"Check vehicle key","at":DESK,"thing":self,"do":_use_desk}]
	return []

func _use_phone() -> void:
	_request.rpc_id(1,true)

func _use_desk() -> void:
	_request.rpc_id(1,false)

@rpc("any_peer","call_local","reliable")
func _request(phone: bool) -> void:
	if not multiplayer.is_server() or not is_instance_valid(site):
		return
	var main = get_tree().current_scene
	var id = Net.sender()
	var p = main.players.get_node_or_null(str(id))
	if p == null or p.global_position.distance_to(PHONE if phone else DESK)>3.3:
		return
	if phone:
		if Time.get_ticks_msec() < calls.get(id,0):
			return
		calls[id] = Time.get_ticks_msec()+30000
		_notice.rpc("Pickup requested at North Arrivals • West window" if multiplayer.get_peers().size() else "No other drivers are online.")
	elif keys.has(id):
		_notice.rpc_id(id,"Kestrel   /   Bay %02d   /   $0.00"%keys[id])
	elif main.world_save.record(id).get("arrival")=="pending":
		_notice.rpc_id(id,"Please wait here for the next available Kestrel." if Mods.defs.has(CAR) else "Your key is held. Kestrel requires the example_car mod.")
	else:
		_notice.rpc_id(id,"No outstanding keys.")

@rpc("authority","call_local","reliable")
func _notice(message: String) -> void:
	get_tree().current_scene.toast(message)
