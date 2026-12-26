extends Node
## What comes off in a crash or a fight lies where it fell while a player is near (card B01).
##
## A loose part (a cut-off limb, a chunk of a body, a car's door) used to go on a clock of its own,
## 25 s unless its figure's file said. Now that clock is "at least this long": after it, the part
## stays while any player is within `far` metres or can see it, and goes once it is far and unseen.
## Over the cap (`parts_most`) the farthest go first, then the unseen, then the oldest.
## The numbers are mods/base/wreckage/wreckage.json (a mod's own file with the same id replaces it).
##
## Every machine keeps its own loose parts by this rule (they are not sent). While anyone is wanted
## nothing here acts: the police's rule (mods/base/scripts/police.gd _clear_parts) holds, as before.
##
## Made faults, for tools/wreckage.gd: `--wreckage-break=clock` puts today's clocks back,
## `--wreckage-break=cap` ignores the cap.

const ViewCone := preload("res://core/view_cone.gd")

static var break_clock := OS.get_cmdline_user_args().has("--wreckage-break=clock")
static var break_cap := OS.get_cmdline_user_args().has("--wreckage-break=cap")
static var min_scale := 1.0                  # (tools/wreckage.gd shortens every clock, so a check need not wait 25 s)
static var _file: Dictionary = {}
static var _node: Node = null

var _since := 0.0
var stats := {"cleared": 0, "capped": 0}


## The numbers (the file's, or these when no file).
static func conf() -> Dictionary:
	if _file.is_empty():
		_file = {"far": 160.0, "look": 0.5, "parts_most": 200.0}
		var got: Dictionary = Mods.data_by_id("wreckage").get("base:wreckage", {})
		for k in _file:
			_file[k] = float(got.get(k, _file[k]))
	return _file


## `piece` (a loose body in the group "debris") stays at least `min_time` seconds, as its clock was.
static func keep(piece: Node3D, min_time: float) -> void:
	var tree := piece.get_tree()
	if tree == null:
		return
	min_time *= min_scale
	if break_clock:
		tree.create_timer(min_time).timeout.connect(piece.queue_free)
		return
	piece.set_meta("wreck_at", Time.get_ticks_msec())
	piece.set_meta("wreck_min", min_time)
	if _node == null or not is_instance_valid(_node):
		_node = load("res://core/wreckage.gd").new()
		_node.name = "Wreckage"
		var home: Node = tree.current_scene if tree.current_scene != null else tree.root
		home.add_child(_node)


## Is anyone wanted (the police's rule holds then)?
static func wanted(tree: SceneTree) -> bool:
	var cops: Node = Hooks.get_node_or_null("base_police")
	return cops != null and bool(cops.get("fight_on"))


## How far the nearest player is from `at` (INF when there are none), and whether any can see it.
static func reach_of(main: Node, at: Vector3, margin: float = 1.0) -> Array:
	var best := INF
	var seen := false
	var box: Variant = main.get("players")
	if box == null:
		return [best, seen]
	for p in (box as Node).get_children():
		if not (p is Node3D):
			continue
		best = minf(best, (p as Node3D).global_position.distance_to(at))
		var lens: Variant = p.get("view_lens")
		if not seen and lens is Vector2 and (lens as Vector2).x > 0.0 and ViewCone.sees(p.view_at, p.view_dir, (lens as Vector2).x + ViewCone.SPARE_FOV, (lens as Vector2).y, at, margin):
			seen = true
	return [best, seen]


## Which of `items` ([node, distance, seen, age] each) go first when there are too many: those past
## `far`, the farthest first; then those nobody sees; then the seen ones; the oldest first among equals.
static func order(items: Array, far: float) -> Array:
	var rank := func(e: Array) -> int:
		return 0 if float(e[1]) > far else (1 if not bool(e[2]) else 2)
	items.sort_custom(func(a, b):
		var ra: int = rank.call(a)
		var rb: int = rank.call(b)
		if ra != rb:
			return ra < rb
		if not is_equal_approx(float(a[1]), float(b[1])):
			return float(a[1]) > float(b[1])
		return float(a[3]) > float(b[3]))
	return items


func _process(delta: float) -> void:
	_since += delta
	if _since < float(conf()["look"]):
		return
	_since = 0.0
	_look_parts()


func _look_parts() -> void:
	if wanted(get_tree()):
		return
	var main := get_parent()
	if main.get("players") == null or (main.players as Node).get_child_count() == 0:
		return
	var far := float(conf()["far"])
	var now := Time.get_ticks_msec()
	var held: Array = []
	for piece in get_tree().get_nodes_in_group("debris"):
		if not is_instance_valid(piece) or piece.is_queued_for_deletion() or not piece.has_meta("wreck_at"):
			continue
		var age := float(now - int(piece.get_meta("wreck_at"))) / 1000.0
		var r := reach_of(main, (piece as Node3D).global_position)
		if age >= float(piece.get_meta("wreck_min", 0.0)) and float(r[0]) > far and not bool(r[1]):
			piece.queue_free()
			stats["cleared"] += 1
			continue
		held.append([piece, r[0], r[1], age])
	var over: int = held.size() - int(conf()["parts_most"])
	if over > 0 and not break_cap:
		for e in order(held, far):
			if over <= 0:
				break
			(e[0] as Node).queue_free()
			stats["capped"] += 1
			over -= 1
