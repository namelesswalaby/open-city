extends Node
## Development tool: shooting scenery brings no police (item 169; walaby, 2026-12-07, playing:
## "Shooting the fire hydrant produces a police response").
##     -- --host --sceneryshots [--port=N]
## On a stage of its own high over the map, every kind in the street/ folder (hydrant, bin,
## bench, post box, sign, fence, ...), then a glass pane, a litter bin and a sedan with nobody in
## it, is stood 8 m in front of the player one at a time and shot with a pistol:
##   (a) with nobody in earshot: the player's heat stays 0;
##   (b) with people who would phone the police standing off to the side, out of the line of
##       fire (two watchers 35 m behind, bold, who stop and look; two runners 15 m behind, timid,
##       who run; all four with temper 0, the quickest to call): heat stays 0 and nobody calls.
## Then the checks that show it can fail: a shot into the air calls nobody either; a shot that
## passes a metre from a person standing off to the side is a gun used on them, and is phoned in
## (heat at least the response file's called_heat); and what still counts, by walaby's rule of
## 2026-12-05 (a thing that is somebody's, broken where somebody sees it): a glass pane shot to
## pieces with a witness 8 m off is vandalism.
## The people's call times are shortened for the run (their "crowd" copy: call_secs 0.5,
## runner_calls 1.0) so thirty kinds take a minute, not five; who calls is unchanged.
## Break: --scenery-break=calls (every shot counts as at somebody, as before item 169) must FAIL.
## Ends with SCENERY: PASS or FAIL.

const AT := Vector3(400, 0, -400)
const FLOOR := 300.0
const KIND := "base:pedestrian"
const SPOT := Vector3(8, 0, 0)          # where each thing stands, from the player
const PROPS := ["base:glass_pane", "base:trash_can", "base:sedan"]

var main: Node
var combat: Node
var cops: Node
var me: Node3D
var failed := 0
var callers: Array = []                 # [node, where it stands]
var _spots: Dictionary = {}
var _crimes: Array = []                 # names of the crimes the police counted since the last clear
const STILL := ["Vandalism", "Destroyed a vehicle"]     # breaking a thing that is somebody's, seen (crimes/*.json "owned", "seen")
var still: Array = []                   # the kinds whose breaking was still a crime, and which


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node_or_null("base_police")
	_say(cops != null, "the police script is running")
	Hooks.on("crime_committed", func(info): _crimes.append(str(info.get("crime", {}).get("name", "?"))))
	if cops == null:
		_end()
		return
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = _on(Vector3.ZERO, -0.5)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3.ZERO, 0.05)
	await _wait(0.5)
	var crowd_def: Dictionary = Mods.defs[KIND].get("crowd", {})
	print("SCENERY the pedestrian's crowd: calls_below %s, shot_at_within %s" % [crowd_def.get("calls_below"), crowd_def.get("shot_at_within", "(none: every shot is phoned in)")])
	for spec in [[Vector3(-35, 0, 6), 0.95], [Vector3(-35, 0, -6), 0.95], [Vector3(-15, 0, 5), 0.05], [Vector3(-15, 0, -5), 0.05]]:
		var who: Node3D = await _someone(_on(spec[0], 0.95), {"fighter": false, "nerve": spec[1], "temper": 0.0})
		var c: Dictionary = who._crowd.duplicate(true)
		c["call_secs"] = 0.5
		c["runner_calls"] = 1.0
		who._crowd = c
		callers.append([who, spec[0]])
	var kinds: Dictionary = Mods.data("street")
	var ids: Array = kinds.keys()
	ids.sort()
	var quiet: Array = []
	var loud: Array = []
	for id: String in ids:
		var made := _stand_street(id, kinds[id])
		if made.is_empty():
			print("SCENERY skip %s: no solid to shoot" % id)
			continue
		await _wait(0.2)
		var r := await _try(id, made[0], made[1])
		(quiet if r else loud).append(id)
		made[0].queue_free()
		await get_tree().physics_frame
	for id: String in PROPS:
		if not Mods.defs.has(id):
			_say(false, "%s is in the game" % id)
			continue
		var thing: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), _on(SPOT, 0.1 if id != "base:sedan" else 0.8)), "transient": true})
		await _wait(0.6)
		if thing == null:
			_say(false, "%s was made" % id)
			continue
		var r := await _try(id, thing, thing.global_position + Vector3.UP * float({"base:glass_pane": 0.6, "base:sedan": 0.3}.get(id, 0.0)))
		(quiet if r else loud).append(id)
		if is_instance_valid(thing):
			thing.queue_free()
		await get_tree().physics_frame
	_say(loud.is_empty() and quiet.size() >= 20, "every scenery kind shot with people about: no police (%d quiet; raised: %s); still a crime when it broke where somebody saw: %s" % [quiet.size(), ", ".join(loud) if not loud.is_empty() else "none", ", ".join(still) if not still.is_empty() else "none"])
	await _controls()
	stage.queue_free()
	_end()


## One thing shot twice: with nobody in earshot, then with the callers about. True if neither
## raised heat nor brought a call.
func _try(id: String, thing: Node, aim: Vector3) -> bool:
	var from := me.global_position + Vector3.UP * 1.3
	var hit: Dictionary = combat.aim_along(combat.weapons["base:pistol"], from, aim - from, [me.get_rid()])
	var on_it: bool = hit.has("collider") and (hit["collider"] == thing or thing.is_ancestor_of(hit["collider"]))
	# (a) nobody in earshot
	_reset(Vector3(0, 0, 900))
	cops.heat.erase(1)
	var calls0 := int(cops.stats.get("calls", 0))
	combat.shoot("base:pistol", from, aim, 1, [me.get_rid()])
	await _wait(0.3)
	var alone := float(cops.heat.get(1, 0.0))
	# (b) the callers stand about, out of the line of fire
	_reset(Vector3.ZERO)
	await _wait(0.3)
	cops.heat.erase(1)
	_crimes.clear()
	combat.shoot("base:pistol", from, aim, 1, [me.get_rid()])
	await get_tree().physics_frame
	var heard := 0
	for c in callers:
		if c[0].reaction != "":
			heard += 1
	await _wait(1.6)
	var near := float(cops.heat.get(1, 0.0))
	var calls := int(cops.stats.get("calls", 0)) - calls0
	var other := _crimes.filter(func(c): return not STILL.has(c))
	if not _crimes.is_empty() and other.is_empty():
		still.append("%s (%s)" % [id, ", ".join(_crimes)])
	var ok := alone == 0.0 and calls == 0 and other.is_empty() and (near == 0.0 or not _crimes.is_empty())
	_say(ok and on_it, "%s shot (%s): heat alone %.1f, with people about %.1f (%d of 4 heard it and ran or watched), %d calls, crimes counted: %s" % [id, "the shot hit it" if on_it else "the shot MISSED it: %s" % str(hit.get("collider")), alone, near, heard, calls, ", ".join(_crimes) if not _crimes.is_empty() else "none"])
	return ok and on_it


## Stand one street kind at the spot, by the city's own builder. [its root, the point to aim at], or [].
func _stand_street(id: String, def: Dictionary) -> Array:
	var solids: Array = def.get("solid", [])
	if solids.is_empty():
		return []
	var root := Node3D.new()
	root.name = "Shot_" + id.get_slice(":", 1)
	main.add_child(root)
	root.global_position = _on(SPOT, 0.0)
	var xf := Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3.ZERO)      # its front to the player
	main.city._stand_street_things(Vector2i(-9000 - _spots.size(), -9000), root, [{"id": id, "xform": xf, "tint": 0}], "Shot")
	_spots[id] = true
	var s: Dictionary = solids[0]
	for o: Dictionary in solids:          # (the highest: a jetty's deck lies at the ground, its posts stand on it)
		if float((o.get("pos", [0, 0, 0]) as Array)[1]) > float((s.get("pos", [0, 0, 0]) as Array)[1]):
			s = o
	var size: Array = s.get("size", [0.4, 1.0, 0.4])
	var pos: Array = s.get("pos", [0, float(size[1]) * 0.5, 0])
	return [root, root.global_transform * (xf * Vector3(pos[0], minf(float(pos[1]), 1.2), pos[2]))]


func _controls() -> void:
	var called_heat := float(cops.response.get("called_heat", 1.0))
	var from := me.global_position + Vector3.UP * 1.3
	# into the air
	_reset(Vector3.ZERO)
	await _wait(0.3)
	cops.heat.erase(1)
	var calls0 := int(cops.stats.get("calls", 0))
	combat.shoot("base:pistol", from, from + Vector3(0.5, 60, 0), 1, [me.get_rid()])
	await _wait(1.6)
	_say(float(cops.heat.get(1, 0.0)) == 0.0 and int(cops.stats.get("calls", 0)) == calls0, "a shot into the air with the callers about: heat %.1f, %d calls" % [float(cops.heat.get(1, 0.0)), int(cops.stats.get("calls", 0)) - calls0])
	# somebody standing just beside the shooter, who would call, as he shoots the hydrant's spot on the ground
	var beside: Node3D = await _someone(_on(Vector3(0, 0, 1.5), 0.95), {"fighter": false, "nerve": 0.05, "temper": 0.0})
	var bc: Dictionary = beside._crowd.duplicate(true)
	bc["runner_calls"] = 1.0
	bc["call_secs"] = 0.5
	beside._crowd = bc
	_reset(Vector3.ZERO)
	await _wait(0.3)
	cops.heat.erase(1)
	calls0 = int(cops.stats.get("calls", 0))
	var ground_at := _on(SPOT, 0.0)
	var miss_beside: float = combat.missed_by(from, PackedVector3Array([ground_at]), [me.get_rid()]) if combat.has_method("missed_by") else -1.0
	combat.shoot("base:pistol", from, ground_at, 1, [me.get_rid()])
	await _wait(1.6)
	_say(float(cops.heat.get(1, 0.0)) == 0.0 and int(cops.stats.get("calls", 0)) == calls0 and beside.reaction != "", "somebody 1.5 m beside the shooter (%s) as he shoots the ground 8 m ahead: heat %.1f, %d calls (nearest to the shot's line, out in front: %.1f m)" % [beside.reaction if beside.reaction != "" else "did nothing", float(cops.heat.get(1, 0.0)), int(cops.stats.get("calls", 0)) - calls0, miss_beside])
	beside.queue_free()
	await _wait(0.3)
	# a gun used on somebody: a shot a metre past a person standing off to the side
	var target: Node3D = await _someone(_on(Vector3(10, 0, 12), 0.95), {"fighter": false, "nerve": 0.95, "temper": 0.9})
	target.flees = false
	_reset(Vector3.ZERO)
	await _wait(0.3)
	cops.heat.erase(1)
	calls0 = int(cops.stats.get("calls", 0))
	var past: Vector3 = target.global_position + Vector3(1.0, 0.3, 0).rotated(Vector3.UP, atan2(12.0, 10.0))
	var aim := from + (past - from) * 3.0
	var hp: float = target.health
	combat.shoot("base:pistol", from, aim, 1, [me.get_rid()])
	await _wait(1.6)
	var heat := float(cops.heat.get(1, 0.0))
	var calls := int(cops.stats.get("calls", 0)) - calls0
	_say(target.health == hp and calls >= 1 and heat >= called_heat, "a shot a metre past a person (missed by %.1f m, not hurt: %s): %d calls, heat %.1f (at least %.1f)" % [combat.missed_by(from, PackedVector3Array([aim]), [me.get_rid()]) if combat.has_method("missed_by") else -1.0, target.health == hp, calls, heat, called_heat])
	target.queue_free()
	# what still counts: a town's glass pane shot to pieces where somebody sees it
	_reset(Vector3(0, 0, 900))
	var witness: Node3D = await _someone(_on(Vector3(6, 0, 8), 0.95), {"fighter": false, "nerve": 0.95, "temper": 0.9})
	witness.flees = false
	cops.heat.erase(1)
	var pane: Node3D = main.spawn_entity({"id": "base:glass_pane", "xform": Transform3D(Basis(), _on(SPOT, 0.1)), "transient": true})
	await _wait(0.6)
	var crimes0 := int(cops.stats.get("crimes", 0))
	for i in 12:
		if not is_instance_valid(pane) or pane.is_queued_for_deletion() or pane.get("broken") == true:
			break
		combat.shoot("base:pistol", from, pane.global_position + Vector3.UP * 0.6, 1, [me.get_rid()])
		await _wait(0.25)
	await _wait(0.3)
	var vh := float(cops.heat.get(1, 0.0))
	_say(vh >= 1.0 and int(cops.stats.get("crimes", 0)) > crimes0, "still a crime, by the rule of 2026-12-05: the town's glass pane broken with a witness 8 m off is vandalism (heat %.1f; %s)" % [vh, cops.stats.get("last_unseen", "")])
	witness.queue_free()
	if is_instance_valid(pane):
		pane.queue_free()


## The callers back where they stand, `shift` from there, calm, nobody yet called.
func _reset(shift: Vector3) -> void:
	for c in callers:
		var who: Node3D = c[0]
		who.global_position = _on(c[1] + shift, 0.95)
		who.linear_velocity = Vector3.ZERO
		who.scared = 0.0
		who.watching = 0.0
		who.called = false
		who._call_in = -1.0
		who.reaction = ""
		who.angry = 0.0


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var data := {"id": KIND, "xform": Transform3D(Basis(), at), "path": [at], "transient": true}
	data.merge(more)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.4)
	who.health = 1000.0
	return who


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("SCENERY %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("SCENERY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()
