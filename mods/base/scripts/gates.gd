extends Node
## A gate tells you why (item 303, part 1; walaby, 2026-12-08, from a video on what an older game cut
## from its city: places closed with no word of why). Every place the map closes (a works' barrier, a
## prison's gatehouse, a pit's gateway) has somebody at its gate who says, when talked to, why it is
## closed and what would change that: a pass, a job, an hour. The gates and their words are data:
## mods/<mod>/gates/*.json (base's gates.json says what every key does).
##
## On the host, once a second: each gate whose block is built has its guard, stood by the node the
## gate names, on the first clear spot round it; a block taken down takes its guard with it. A guard
## carries the meta "gate" (the gate's key) and "role" "guard": mods/base/scripts/talk.gd asks
## words_for(key, hour) for what they say, in place of a line from talk.json. A guard is an ordinary
## person of their kind otherwise (put on with spawn_entity, so every guest sees them).
##
## For tools: gates (key -> record), guards (key -> node), put_guard(key, at), words_for(key, hour),
## stats. Made fault: --gates-break=mute (a guard says no more than anybody: tools/gates.gd must FAIL).

var gates: Dictionary = {}
var guards: Dictionary = {}       # host: gate key -> the guard
var stats := {"put": 0, "taken": 0, "no_room": 0, "asked": 0}
var mute := OS.get_cmdline_user_args().has("--gates-break=mute")
var _tick := 0.0
var _cells: Dictionary = {}       # gate key -> the map's squares of its block (found once)
var _found := false


func _ready() -> void:
	var files: Dictionary = Mods.data("gates")
	for id in files:
		var g = files[id].get("gates")
		if g is Dictionary:
			gates.merge(g, true)


## What the guard at this gate says now: why, then what would change it; within its hours, its in_hours.
## "" for no such gate (and under the made fault).
func words_for(key: String, hour: float) -> String:
	var g: Dictionary = gates.get(key, {})
	if g.is_empty() or mute:
		return ""
	stats["asked"] += 1
	var hours = g.get("hours")
	if hours is Array and hours.size() == 2 and str(g.get("in_hours", "")) != "":
		var a := float(hours[0])
		var b := float(hours[1])
		var inside := (hour >= a and hour < b) if a <= b else (hour >= a or hour < b)
		if inside:
			return str(g["in_hours"])
	return (str(g.get("why", "")) + " " + str(g.get("changes", ""))).strip_edges()


## The talk box's name for this gate's guard, from their first and last names; "" to keep their own.
func title_for(key: String, first: String, last: String) -> String:
	var t := str(gates.get(key, {}).get("title", ""))
	return t.replace("{first}", first).replace("{last}", last)


func _physics_process(delta: float) -> void:
	if not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 1.0
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true or main.get("city") == null:
		return
	var city: Node = main.city
	if not _found:
		_found = true
		for key in gates:
			_cells[key] = []
			for k in city.cells:
				if str(city.cells[k].get("block_id", "")) == str(gates[key].get("block", "")):
					_cells[key].append(k)
	for key in gates:
		var anchor: Node3D = null
		for k in _cells.get(key, []):
			var root = city.cells[k].get("root")
			if is_instance_valid(root) and bool(city.cells[k].get("live", false)):
				anchor = anchor_in(root, str(gates[key].get("at", "")))
				break
		var g = guards.get(key)
		if anchor == null:
			if is_instance_valid(g):
				g.queue_free()
				stats["taken"] += 1
			guards.erase(key)
		elif not is_instance_valid(g) or g.dead:
			if is_instance_valid(g) and g.dead:
				continue                     # (a guard who was killed stays down until the block goes)
			put_guard(key, anchor.global_position)


## The node a gate names in its block, wherever the block's scene sits under the square's root (the
## root itself when it has no such node).
func anchor_in(root: Node, at: String) -> Node3D:
	var n := root.get_node_or_null(at)
	if n == null:      # (a block scene is taken apart into its square: its nodes stand under the root by their own names)
		n = root.find_child(at.get_file(), true, false)
	if n == null:
		for child in root.get_children():
			n = child.get_node_or_null(at)
			if n != null:
				break
	return (n if n is Node3D else root) as Node3D


## Stands the gate's guard on the first clear spot round `at`. Returns them, or null.
func put_guard(key: String, at: Vector3) -> Node:
	var main := get_tree().current_scene
	var g: Dictionary = gates.get(key, {})
	if g.is_empty():
		return null
	var space := get_viewport().world_3d.direct_space_state
	var spot = null
	for r in [2.2, 3.2, 4.5, 6.0, 8.0]:
		for i in 8:
			var p: Vector3 = at + Vector3(r, 0, 0).rotated(Vector3.UP, i * PI / 4.0)
			var top: float = maxf(p.y, main.city.height(p.x, p.z)) + 4.0      # (from the ground there as well as the node: item 387)
			var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, top, p.z), Vector3(p.x, top - 10.0, p.z), 1))
			if down.is_empty():
				continue
			var q := PhysicsShapeQueryParameters3D.new()
			var cap := CapsuleShape3D.new()
			cap.radius = 0.4
			cap.height = 1.7
			q.shape = cap
			q.transform = Transform3D(Basis(), down.position + Vector3.UP * 1.0)
			q.collision_mask = 1
			if space.intersect_shape(q, 1).is_empty():
				spot = down.position
				break
		if spot != null:
			break
	if spot == null:
		stats["no_room"] += 1
		return null
	var face: Vector3 = at - spot
	var kind := str(g.get("guard", "base:pedestrian"))
	var half := float(Mods.defs.get(kind, {}).get("height", 1.7)) * 0.5      # (a person's middle is their origin, core/npc.gd: their feet on the spot, not half of them in the floor, item 387)
	var who: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(Vector3.UP, atan2(-face.x, -face.z) + PI), spot + Vector3.UP * (half + 0.1)),
		"path": [spot], "transient": true, "armed": false})
	if who == null:
		return null
	who.set_meta("gate", key)
	who.set_meta("role", "guard")
	if who.get("hold_fire") != null:
		who.hold_fire = true
	guards[key] = who
	stats["put"] += 1
	return who
