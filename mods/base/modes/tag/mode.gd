extends Node
## Tag: one player is IT and glows red. Touch another player on foot to pass it on.
## A small complete example of a game mode.

const TAG_RANGE := 1.6      # metres
const IMMUNITY := 3.0       # seconds before IT can be passed again

var cooldown := 0.0


func _mode_start() -> void:
	if multiplayer.is_server():
		_pick_someone()


func _mode_end() -> void:
	for p in _players():
		_glow(p, false)


func _players() -> Array:
	return get_tree().current_scene.players.get_children()


func _pick_someone() -> void:
	var everyone := _players()
	if not everyone.is_empty():
		_make_it(everyone.pick_random().peer_id)


func _make_it(id: int) -> void:
	cooldown = IMMUNITY
	Modes.set_state("it", id)
	Modes.set_state("hud", "Player %d is IT" % id)
	Modes.announce("Player %d is IT!" % id)


func _physics_process(delta: float) -> void:
	var it_id := int(Modes.state.get("it", 0))
	# Every player's machine paints IT red.
	for p in _players():
		_glow(p, p.peer_id == it_id)
	if not multiplayer.is_server():
		return
	cooldown -= delta
	var it_player: Node3D = null
	for p in _players():
		if p.peer_id == it_id:
			it_player = p
	if it_player == null:
		_pick_someone()      # IT left the game
		return
	if cooldown > 0.0 or it_player.in_car:
		return
	for p in _players():
		if p != it_player and not p.in_car and p.global_position.distance_to(it_player.global_position) < TAG_RANGE:
			_make_it(p.peer_id)
			return


func _glow(player: Node, on: bool) -> void:
	player.set_glow(on, Color(1, 0.1, 0.1), 2.0)
