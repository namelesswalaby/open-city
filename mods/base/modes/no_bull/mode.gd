extends Node
## Money comes in a later piece. North Arrivals still issues the first car.

const Arrivals := preload("res://mods/base/scripts/north_arrivals.gd")
const COUNT_DISTANCE := 400.0

var main: Node
var counted := {}
var card := {}
var _late := OS.get_cmdline_user_args().has("--nobull-break=late")
var _station := OS.get_cmdline_user_args().has("--nobull-break=station")


func _mode_start() -> void:
	if not multiplayer.is_server():
		set_physics_process(false)
		return
	Hooks.on("player_killed", _killed)
	Hooks.on("player_comes_back", _come_back)
	Hooks.on("player_left", _left)


func _left(info: Dictionary) -> void:
	counted.erase(info.id)


func _physics_process(_delta: float) -> void:
	if main == null or not Net.link_up() or not multiplayer.is_server():
		return
	if not card.is_empty():
		if not Modes.state.has("ended") and main.world_save._end_written:
			_show_card()
		return
	_count()


func _count() -> void:
	for body in main.players.get_children():
		var peer: int = body.peer_id
		if body.is_queued_for_deletion() or main.combat.is_dead(peer):
			continue
		if _station or body.global_position.distance_to(Arrivals.RELEASE) > COUNT_DISTANCE:
			counted[peer] = true


func _killed(info: Dictionary) -> void:
	if not card.is_empty():
		return
	# A death can come between physics steps. Check the last position too.
	var peer: int = info.id
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body != null and (_station or body.global_position.distance_to(Arrivals.RELEASE) > COUNT_DISTANCE):
		counted[peer] = true
	_count()
	var was_counted := counted.erase(peer)
	var record: Dictionary = main.world_save.record(peer)
	if not record.is_empty():
		# Keep the dictionary itself. Other scripts hold it by reference.
		# Home ownership and the lock both come from this record.
		record.clear()
		record["arrival"] = "pending"
		main.world_save.changed()
		main.homes._publish()
	if not was_counted:
		return
	if not counted.is_empty():
		Modes.announce("%s is gone. %d of you left." % [Modes.player_label(peer), counted.size()])
		if counted.size() == 1:
			main.tell.rpc_id(int(counted.keys()[0]), "You’re the last one. Mind yourself.")
		return
	var day := int(Net.shared.get("day", 0))
	var minutes := int(float(Rules.get_value("base:time_of_day", 17.0)) * 60.0)
	var hour := floori(minutes / 60.0)
	var time := "%d:%02d %s" % [1 + (hour + 11) % 12, minutes % 60, "PM" if hour >= 12 else "AM"]
	var text := "PORT ACCORD, DAY %d. Nobody left.\n%s, %s, %s. The city starts over." % [
		day, Modes.player_label(peer), info.get("cause", "cause unknown"), time]
	card = {"day": day, "text": text}
	if not _late and not _write_end():
		return
	_show_card()


func _show_card() -> void:
	Modes.set_state("ended", card)
	if not multiplayer.get_peers().is_empty():
		main.city_ended_note.rpc(int(card.day))


func _write_end() -> bool:
	if main.world_save.end_city(card):
		return true
	main.toast("Could not save the end of this city. Check the save folder.")
	return false


func take_next_train() -> void:
	if _write_end():
		main.next_city.call_deferred()


func _come_back(info: Dictionary) -> void:
	if info.why == "died" and card.is_empty():
		info.at = Arrivals.RELEASE
	elif info.why == "join" and main.world_save.record(info.id).get("arrival") == "pending":
		# A player who left at the death screen has a new life waiting.
		if info.at == null:
			info.at = Arrivals.RELEASE
