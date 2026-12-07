extends Node
## Sluices: the use key at a lever stops and starts a mill's wheel (item 107; the lever is
## core/blocks/sluice.gd, the mill's in mods/base/blocks/mill.tscn). One node, "Sluice" under
## main, the same path on every machine for its RPCs.
##
## The host decides. A machine asks (request_flip, the lever's id); the host flips it only if
## the asker's body, as the host sees it, is on foot, alive and within the lever's reach, and
## not more than once a second for each player. Every machine is told which sluices are shut
## in Net.shared["sluices"] (id -> false while shut; a sluice not listed is open, so the wheel
## turns as it always did), which a guest who joins late is sent with the rest.
##
## What follows a sluice is any node with the metadata "sluice" = its id (put in the group
## "sluice_followers" by core/block_scene.gd as the block's pieces are made): a node with a
## `run` value (core/blocks/turn.gd) is given 0 to 1, easing over the lever's ease_seconds; an
## AudioStreamPlayer3D fades by the same amount and is paused once still; particles emit only
## while the water is on.

const DEFAULT_EASE := 2.5

var main: Node
var no_reach := false           # tools/sluice.gd --sluice-break=reach: the reach check off (S5 must FAIL)
var flips := 0                  # host: sluices flipped (for the checks)
var last_answer: Dictionary = {}    # host: peer -> what it said to their last request ("" = done)
var _asked: Dictionary = {}     # host: peer -> the time of their last request that was heard (ms)
var _tap := false
var _prompt: Label


func setup(m: Node) -> void:
	main = m
	no_reach = "--sluice-break=reach" in OS.get_cmdline_user_args()
	var layer := CanvasLayer.new()
	layer.layer = 3
	add_child(layer)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 150
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)


## Is the water on to this sluice's wheel? (What every machine was last told.)
func running(id: String) -> bool:
	return bool((Net.shared.get("sluices", {}) as Dictionary).get(id, true))


## The levers of this sluice standing in the world on this machine.
func levers(id: String) -> Array:
	return get_tree().get_nodes_in_group("sluice_levers").filter(func(n): return is_instance_valid(n) and n.is_inside_tree() and str(n.id) == id)


## The nearest lever of any sluice within its reach of `at`, or null.
func lever_near(at: Vector3) -> Node3D:
	var best: Node3D = null
	var best_d := INF
	for n in get_tree().get_nodes_in_group("sluice_levers"):
		if not is_instance_valid(n) or not n.is_inside_tree():
			continue
		var d: float = (n as Node3D).global_position.distance_to(at)
		if d <= float(n.reach) and d < best_d:
			best = n
			best_d = d
	return best


## Press the use key at a lever, as this machine's player (the host's own goes the same way).
func press(id: String) -> void:
	request_flip.rpc_id(1, id)


@rpc("any_peer", "call_local", "reliable")
func request_flip(id: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	var now := Time.get_ticks_msec()
	if _asked.has(who) and now - int(_asked[who]) < 1000:
		last_answer[who] = "too often"
		return                  # (once a second at most: not even answered)
	_asked[who] = now
	id = str(id).left(64)
	_answer(who, try_flip(who, id), id)


## The host's ruling: "" when flipped, else why not.
func try_flip(peer: int, id: String) -> String:
	var list := levers(id)
	if list.is_empty():
		return "There is no such sluice here."
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer) or body.get("vehicle") != null:
		return "You are not there."
	var near := no_reach
	for n in list:
		if (n as Node3D).global_position.distance_to(body.global_position) <= float(n.reach):
			near = true
	if not near:
		return "Stand at the sluice lever."
	var all: Dictionary = (Net.shared.get("sluices", {}) as Dictionary).duplicate()
	if running(id):
		all[id] = false
	else:
		all.erase(id)           # (open is the default: not listed)
	Net.share("sluices", all)
	flips += 1
	return ""


func _answer(who: int, why: String, id: String) -> void:
	last_answer[who] = why
	var text := why
	if why == "":
		text = "The water is on: the wheel turns." if running(id) else "The sluice is shut: the wheel stops."
	if who == multiplayer.get_unique_id():
		if main.has_method("toast"):
			main.toast(text)
	else:
		_told.rpc_id(who, text)


@rpc("authority", "call_remote", "reliable")
func _told(text: String) -> void:
	if main.has_method("toast"):
		main.toast(text)


func _process(delta: float) -> void:
	_follow(delta)
	if main == null or not main.in_game:
		_prompt.hide()
		return
	var me: Node3D = main.local_player()
	var n: Node3D = null
	if me != null and me.get("vehicle") == null and not Net.ui_open:
		n = lever_near(me.global_position)
	if n == null:
		_prompt.hide()
		_tap = InputMap.has_action("use") and Input.is_action_pressed("use")
		return
	var on := running(str(n.id))
	_prompt.text = "Sluice lever. Press Use to shut the water off the wheel." if on else "Sluice lever. Press Use to let the water on to the wheel."
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		press(str(n.id))
	_tap = down


## Every follower eases to its sluice's state.
func _follow(delta: float) -> void:
	var eases: Dictionary = {}
	for n in get_tree().get_nodes_in_group("sluice_levers"):
		if is_instance_valid(n):
			eases[str(n.id)] = maxf(0.05, float(n.ease_seconds))
	for node in get_tree().get_nodes_in_group("sluice_followers"):
		if not is_instance_valid(node) or not node.is_inside_tree():
			continue
		var id := str(node.get_meta("sluice", ""))
		var target := 1.0 if running(id) else 0.0
		var f := float(node.get_meta("sluice_run", target))     # (first seen: as the sluice stands, so a late joiner's wheel does not spin down)
		f = move_toward(f, target, delta / float(eases.get(id, DEFAULT_EASE)))
		node.set_meta("sluice_run", f)
		if "run" in node:
			node.set("run", f)
		elif node is AudioStreamPlayer3D:
			var p := node as AudioStreamPlayer3D
			if not node.has_meta("sluice_db"):
				node.set_meta("sluice_db", p.volume_db)
			p.volume_db = float(node.get_meta("sluice_db")) + linear_to_db(maxf(f, 0.001))
			p.stream_paused = f <= 0.001
		elif node is CPUParticles3D or node is GPUParticles3D:
			node.set("emitting", target > 0.5)
