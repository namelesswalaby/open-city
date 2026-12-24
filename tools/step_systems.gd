extends Node
## Development tool (item 464): what each script costs a physics step, by script, in microseconds.
##
## Godot runs the _physics_process of every node in the order of process_physics_priority. When this is
## in the tree it gives every node that has a physics process a priority of its own script's (one band a
## script), and puts a mark between each band and the next; each mark reads the clock, so the gap between
## two marks is what one script's nodes cost in that step. Nothing in the game is changed while it is not
## in the tree, so it costs nothing when off. While on, nodes of the same priority run grouped by script
## rather than in tree order (the trains' -100 is kept first); measuring changes no result a player sees.
## Nodes found later (new cars, new walkers) run at 0, after every band, and are counted as "(new)"
## until the next look (every LOOK_STEPS steps) gives them their script's band.
##
##     var sys: Node = preload("res://tools/step_systems.gd").new()
##     add_child(sys)              # on from here
##     sys.reset()                 # start a window
##     sys.table()                 # [[script, nodes, mean µs a step], ...] dearest first
##     sys.step_ms                 # every step's whole script time (ms), this window
##     sys.worst                   # the slowest step: {"ms", "parts": {script: µs}}

const BASE := -50000            # the first band's priority (every game node's own is 0, or -100 for the trains)
const LOOK_STEPS := 30
const SKIP_FROM := 100000        # nodes with a priority this far out are other measuring tools (frame marks, the lag recorder)

var keys: Array = []             # band i's script
var _marks: Array = []           # mark i runs before band i; the last mark closes the last band
var _t: PackedInt64Array = []    # each mark's clock this step
var _end: Node                   # after the "(new)" nodes at 0
var _close: Node                 # after the last band
var _sum: Dictionary = {}        # script -> µs this window
var _nodes: Dictionary = {}      # script -> nodes in its band
var steps := 0
var odd := 0                     # steps left out: a new band came in the middle of one, and its clocks are not in order
var odd_ms := 0.0               # the longest of them, whole: long or not, what it went on is not known
var step_ms: Array = []
var worst := {"ms": 0.0, "parts": {}}
var slow_ms := 0.0               # > 0: every step at least this slow is kept in `slow` (its parts), the first 40
var slow: Array = []
var _since_look := LOOK_STEPS
var look_steps := LOOK_STEPS  # steps between looks for new nodes (the lag recorder looks less often: a look walks the whole tree)
var _orig: Dictionary = {}      # instance id -> the priority a node had before its band (put back when this leaves the tree)


class Mark extends Node:
	var head: Node
	var i := 0

	func _physics_process(_d: float) -> void:
		head._mark(i, Time.get_ticks_usec())


func _ready() -> void:
	_end = Mark.new()
	_end.head = self
	_end.i = -1
	_end.process_physics_priority = SKIP_FROM - 1
	add_child(_end)
	_close = Mark.new()
	_close.head = self
	_close.process_physics_priority = BASE
	add_child(_close)
	_t.resize(1)
	process_physics_priority = BASE - 10      # this node: the step's first clock, and the look for new nodes
	_look()


## Item 483: taken out of the tree (the lag recorder's look is over), every node gets its own priority back.
func _exit_tree() -> void:
	for id in _orig:
		var n = instance_from_id(id)
		if n != null and is_instance_valid(n):
			n.process_physics_priority = int(_orig[id])
	_orig.clear()


## The dearest `most` scripts of the window, as words: "vehicle.gd (40) 1.3 ms, npc.gd (78) 0.7 ms".
func top_words(most: int) -> String:
	var parts := PackedStringArray()
	for row in table().slice(0, most):
		parts.append("%s (%d) %.1f ms" % [row[0], int(row[1]), float(row[2]) / 1000.0])
	return ", ".join(parts)


func reset() -> void:
	_sum.clear()
	steps = 0
	odd = 0
	odd_ms = 0.0
	step_ms.clear()
	slow.clear()
	worst = {"ms": 0.0, "parts": {}}


func _key(n: Node) -> String:
	var s: Script = n.get_script()
	if s != null and s.resource_path != "":
		return s.resource_path.get_file()
	if s != null:
		return "(inner) " + n.get_class()
	return n.get_class()


func _band(key: String) -> int:
	var i := keys.find(key)
	if i >= 0:
		return i
	keys.append(key)
	var m := Mark.new()
	m.head = self
	m.i = _marks.size()
	m.name = "Mark%d" % m.i
	_marks.append(m)
	add_child(m)
	_t.resize(_marks.size() + 1)
	_relay()
	_close.i = keys.size()
	return keys.size() - 1


## The bands' priorities: the trains' band first (it kept its -100 before), then the order found.
func _relay() -> void:
	for i in _marks.size():
		_marks[i].process_physics_priority = BASE + 2 * i
	_close.process_physics_priority = BASE + 2 * _marks.size()


func _look() -> void:
	_since_look = 0
	_nodes.clear()
	var stack: Array = [get_tree().root]
	var found: Array = []
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n == self or n.get_parent() == self:
			continue
		if not (n.is_physics_processing() or n.is_physics_processing_internal()):
			continue
		if absi(n.process_physics_priority) >= SKIP_FROM:
			continue
		found.append(n)
	# the trains (priority -100) first, so they still move before everything else
	found.sort_custom(func(a, b): return a.process_physics_priority < b.process_physics_priority)
	for n in found:
		var k := _key(n)
		_band(k)
		_nodes[k] = int(_nodes.get(k, 0)) + 1
	var order: Array = keys.duplicate()
	for n in found:
		var id: int = n.get_instance_id()
		if not _orig.has(id):
			_orig[id] = n.process_physics_priority
		n.process_physics_priority = BASE + 2 * order.find(_key(n)) + 1


func _physics_process(_d: float) -> void:
	_t[0] = Time.get_ticks_usec()          # (mark 0, if any, runs just after this and sets it again)
	_since_look += 1
	if _since_look >= look_steps:
		_look()


func _mark(i: int, now: int) -> void:
	if i >= 0:
		_t[i] = now
		return
	# the end: every band's time (mark b to mark b + 1, the last mark closing the last band), and the
	# "(new)" nodes at 0 from the closing mark to here
	var n := keys.size()
	# A band made during a step moves the marks after it, and one of them has not run yet or ran early: such a
	# step gave one script 93 s and another less than nothing. It is left out, and counted.
	var last := _t[0]
	for b in range(1, n + 1):
		if _t[b] < last:
			odd += 1
			odd_ms = maxf(odd_ms, (now - _t[0]) / 1000.0)
			return
		last = _t[b]
	var parts := {}
	var whole := now - _t[0]
	for b in n:
		parts[keys[b]] = _t[b + 1] - _t[b]
	parts["(new)"] = now - _t[n]
	for k in parts:
		_sum[k] = int(_sum.get(k, 0)) + int(parts[k])
	steps += 1
	var ms := whole / 1000.0
	step_ms.append(ms)
	if ms > float(worst["ms"]):
		worst = {"ms": ms, "parts": parts}
	if slow_ms > 0.0 and ms >= slow_ms and slow.size() < 40:
		slow.append({"ms": ms, "step": steps, "parts": parts})


func table() -> Array:
	var rows: Array = []
	for k in _sum:
		rows.append([k, int(_nodes.get(k, 0)), float(_sum[k]) / maxi(1, steps)])
	rows.sort_custom(func(a, b): return a[2] > b[2])
	return rows


func median_ms() -> float:
	if step_ms.is_empty():
		return 0.0
	var s: Array = step_ms.duplicate()
	s.sort()
	return s[s.size() / 2]
