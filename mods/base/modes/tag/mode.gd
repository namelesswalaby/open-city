extends Node
## Tag: one player is IT and glows red. Touch another player on foot to pass it on.
## A small complete example of a game mode. Players are named by their short number ("Player 2",
## core/modes.gd player_label), and the host counts the seconds each has been IT: the HUD line says who
## is IT and the two longest (state "it_secs", peer -> seconds; item 620).

const TAG_RANGE := 1.6      # metres
const IMMUNITY := 3.0       # seconds before IT can be passed again

var cooldown := 0.0
var it_secs: Dictionary = {}     # host: peer -> seconds they have been IT
var _shown_in := 0.0


func _mode_start() -> void:
	if multiplayer.is_server():
		_pick_someone()


func _mode_end() -> void:
	# An ended mode is taken off at the end of the step, and a pick on the menu comes before the step: without this
	# Tag had one more, found nobody IT in the new mode, and picked somebody.
	# (--tag-break=awake: tools/tag_switch.gd's made fault, that step left in.)
	if not OS.get_cmdline_user_args().has("--tag-break=awake"):
		set_physics_process(false)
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
	_show(id)
	Modes.announce("%s is IT!" % Modes.player_label(id))


## The HUD line: who is IT, and the two who have been IT longest.
func _show(id: int) -> void:
	var line := "%s is IT" % Modes.player_label(id)
	if not Modes.break_numbers:
		var order: Array = it_secs.keys()
		order.sort_custom(func(a, b): return float(it_secs[a]) > float(it_secs[b]))
		var most: Array = []
		for peer in order.slice(0, 2):
			most.append("%s %d s" % [Modes.player_label(int(peer)), int(it_secs[peer])])
		if not most.is_empty():
			line += "     Longest IT: " + ", ".join(most)
		Modes.set_state("it_secs", it_secs.duplicate())
	Modes.set_state("hud", line)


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
	it_secs[it_id] = float(it_secs.get(it_id, 0.0)) + delta
	_shown_in -= delta
	if _shown_in <= 0.0:
		_shown_in = 1.0
		_show(it_id)
	if cooldown > 0.0 or it_player.in_car:
		return
	for p in _players():
		if p != it_player and not p.in_car and p.global_position.distance_to(it_player.global_position) < TAG_RANGE:
			_make_it(p.peer_id)
			return


func _glow(player: Node, on: bool) -> void:
	player.set_glow(on, Color(1, 0.1, 0.1), 2.0)
