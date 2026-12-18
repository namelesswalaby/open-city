extends Node
## Check (item 618): the flamethrower's burn lasts, and the burned run. On a floor of its own, high over the
## map, the player gives one pulse of the Flamethrower (example_weapon:rivet_gun) to an armed fighter 5 m off
## who would otherwise come at them. Then: they run from the player (scared, not angry); they go on losing
## health for the seconds of the file's "bleeds" with no more fire; and it stops after.
##     -- --host --afterburn [--port=N]
## Made faults: --burn-break=stay (the burned answer as before: an armed fighter fights) and
## --rule=base:bleeding=0 (no afterburn): AFTERBURN: FAIL. Ends with AFTERBURN: PASS or FAIL.

const ID := "example_weapon:rivet_gun"
const FLOOR := 340.0

var main: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var def: Dictionary = main.combat.weapons.get(ID, {})
	_say(def.get("bleeds") is Dictionary and def.get("scares") is Array, "the Flamethrower's file has an afterburn (%s) and scares (%s)" % [def.get("bleeds"), def.get("scares")])
	_stage()
	me.global_position = _on(Vector3(0, 0, 0), 0.1)
	me.velocity = Vector3.ZERO
	var at := _on(Vector3(0, 0, -5), 0.95)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "fighter": true, "armed": true, "nerve": 0.9, "temper": 0.9})
	await _wait(0.6)
	p.health = 1000.0
	p.angry = 0.0
	p.scared = 0.0
	me.rotation.y = 0.0
	me.weapon = ID
	await _wait(0.2)
	var before: float = p.health
	main.combat._next_shot[1] = 0.0
	main.combat.pull_trigger(ID, p.global_position + Vector3.UP * 0.4)
	await _wait(0.3)
	var hit: float = before - p.health
	var least := float(def.get("scares", [5, 8])[0]) - 0.5
	var ran: bool = p.scared >= least and p.angry <= 0.0
	var scared_then: float = p.scared
	var angry_then: float = p.angry
	var just_after: float = p.health
	await _wait(2.0)
	var two_s: float = just_after - p.health
	var time := float(def.get("bleeds", {}).get("time", 5.0))
	await _wait(time)
	var settled: float = p.health
	await _wait(1.0)
	_say(hit > 0.0 and ran, "one pulse hits an armed fighter (%.1f health) and they run (0.3 s after: scared %.1f s, at least %.1f wanted; angry %.1f; carries '%s')" % [hit, scared_then, least, angry_then, p.carries])
	_say(two_s > 1.0 and is_equal_approx(settled, p.health), "the burn lasts: %.1f health more over the next 2 s with no more fire, and none once its %.0f s are up" % [two_s, time])
	me.weapon = ""
	p.queue_free()
	print("AFTERBURN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _stage() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = Vector3(0, FLOOR - 0.5, 0)


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("AFTERBURN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
