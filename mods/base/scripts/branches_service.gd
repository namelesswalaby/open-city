extends Node
## Only the call travels over the network. A streamed shaft uses the shared
## train clock and the last dispatch even if it was absent when called.


func _ready() -> void:
	add_to_group("offer_providers")


func offers_for(player: Node3D) -> Array:
	var out := []
	for lift in get_tree().get_nodes_in_group("branches_calls"):
		var d: Dictionary = lift.landing(player.global_position)
		if d.is_empty() or d.shape.disabled:
			continue
		var key: String = lift.service_id()
		out.append({"verb":"call_lift","label":"Call elevator","at":d.body.global_position,
				"thing":lift,"do":_call.bind(key,d.level)})
	return out


func _call(key: String, level: int) -> void:
	request.rpc_id(1,key,level)


@rpc("any_peer","call_local","reliable")
func request(key: String, level: int) -> void:
	if not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	var id := Net.sender()
	var p := main.players.get_node_or_null(str(id)) as Node3D
	if p==null or p.in_car or main.combat.is_dead(id):
		return
	for lift in get_tree().get_nodes_in_group("branches_calls"):
		if lift.service_id()!=key:
			continue
		var door: Dictionary = lift.landing(p.global_position)
		if door.is_empty() or door.level!=level or door.shape.disabled:
			return
		var t: float = lift.now()
		var plans: Dictionary = Net.shared.get("branches_calls",{}).duplicate()
		var last: Dictionary = plans.get(key,{})
		if not last.is_empty() and t<last.arrival+lift.dwell:
			_notice.rpc_id(id,"Elevator on its way" if last.target==level else "Elevator busy · call again shortly")
			return
		for passenger in main.players.get_children():
			var at: Vector3 = lift.car.to_local(passenger.global_position)
			if absf(at.x)<lift.car_size.x*.5 and absf(at.z)<lift.car_size.z*.5 and absf(at.y)<1.5:
				_notice.rpc_id(id,"Elevator occupied · following regular stops")
				return
		plans[key] = lift.dispatch(level,t,last.get("shift",0.0))
		Net.share("branches_calls",plans)
		_notice.rpc_id(id,"Elevator called · arriving in %d s" % ceili(plans[key].arrival-t+lift.door_seconds))
		return


@rpc("authority","call_local","reliable")
func _notice(message: String) -> void:
	get_tree().current_scene.toast(message)
