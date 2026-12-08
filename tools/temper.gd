extends Node
## Development tool: what makes one person differ from another (core/npc.gd: nerve, temper).
##     -- --host --temper
## People of one kind are drawn different amounts of nerve and temper from the ranges in
## their file, the same person always the same; the ones who hit back are the boldest. A
## shot a street away sends the timid running and not the bold; closer, both run, the timid
## for longer. Someone armed and quick to anger goes for a player who fires near them, draws
## and shoots; someone armed and slow to anger stands; someone armed with little nerve runs.
## Nobody goes for a shot that no player fired, or with the rule base:fight_back off.
## Ends with TEMPER: PASS or FAIL.

const AT := Vector3(0, 0, 0)       # the stage: a floor of its own, high over the map
const FLOOR := 300.0
const KIND := "base:pedestrian"

var main: Node
var combat: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(260, 1, 260)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3.ZERO, 0.05)
	await _wait(0.5)
	var def: Dictionary = Mods.defs[KIND]
	if OS.get_cmdline_user_args().has("--temper-break=nerve"):   # P100: the file's span lost, one nerve for all (must FAIL)
		def["nerve"] = [0.5, 0.5]
	var nerve_span: Array = def["nerve"]
	var temper_span: Array = def["temper"]

	# --- who they are: drawn from the file, the same person always the same ---
	var crowd: Array = []
	for i in 60:
		crowd.append(main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), _on(Vector3(40 + (i % 10) * 2.0, 0, 40 + (i / 10) * 2.0), 0.95)), "path": [], "pick": i * 37 + 5, "transient": true}))
	var again: Node3D = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), _on(Vector3(70, 0, 40), 0.95)), "path": [], "pick": 7 * 37 + 5, "transient": true})
	await _wait(0.3)
	var nerves: Array = crowd.map(func(p): return p.nerve)
	var tempers: Array = crowd.map(func(p): return p.temper)
	var bold: Array = crowd.filter(func(p): return p.fighter and p.carries == "").map(func(p): return p.nerve)
	var meek: Array = crowd.filter(func(p): return not p.fighter).map(func(p): return p.nerve)
	var armed: Array = crowd.filter(func(p): return p.carries != "")
	_say(nerves.min() >= float(nerve_span[0]) and nerves.max() <= float(nerve_span[1]) and nerves.max() - nerves.min() > 0.6
		and tempers.min() >= float(temper_span[0]) and tempers.max() <= float(temper_span[1]) and tempers.max() - tempers.min() > 0.6,
		"60 people have nerve from %.2f to %.2f and temper from %.2f to %.2f, inside the file's %s and %s" % [nerves.min(), nerves.max(), tempers.min(), tempers.max(), nerve_span, temper_span])
	_say(is_equal_approx(again.nerve, crowd[7].nerve) and is_equal_approx(again.temper, crowd[7].temper), "the same person made twice has the same nerve (%.3f) and temper (%.3f)" % [again.nerve, again.temper])
	_say(not bold.is_empty() and not meek.is_empty() and bold.min() > meek.max(), "the %d who hit back are the boldest: their least nerve %.2f, the most among the other %d is %.2f" % [bold.size(), bold.min() if not bold.is_empty() else -1.0, meek.size(), meek.max() if not meek.is_empty() else -1.0])
	print("TEMPER note: of the 60, %d carry a gun; %d of those would go for someone shooting near them, %d of them would run from shots" % [armed.size(),
		armed.filter(func(p): return p.temper >= p.draws_at).size(), armed.filter(func(p): return p.flees).size()])
	for p in crowd + [again]:
		p.queue_free()
	await _wait(0.3)

	# --- a shot heard: how far off it frightens is a matter of nerve ---
	var noise := float(combat.weapons["base:pistol"].get("noise", 45.0))
	var timid_far: Node3D = await _someone(Vector3(-2, 0, -35), {"nerve": 0.1, "fighter": false})
	var bold_far: Node3D = await _someone(Vector3(2, 0, -35), {"nerve": 0.9, "fighter": false})
	var timid_near: Node3D = await _someone(Vector3(-2, 0, -15), {"nerve": 0.1, "fighter": false})
	var bold_near: Node3D = await _someone(Vector3(2, 0, -15), {"nerve": 0.9, "fighter": false})
	_shot(1)
	await get_tree().physics_frame
	_say(timid_far.scared > 0.0 and bold_far.scared == 0.0, "a pistol shot (heard to %.0f m) 35 m off: the one with nerve 0.1 runs (%.1f s), the one with 0.9 does not (%.1f)" % [noise, timid_far.scared, bold_far.scared])
	_say(bold_near.scared > 0.0 and timid_near.scared > bold_near.scared * 1.5, "15 m off both run, the timid for longer: %.1f s against %.1f s" % [timid_near.scared, bold_near.scared])
	for p in [timid_far, bold_far, timid_near, bold_near]:
		p.queue_free()
	await _wait(0.3)

	# --- armed: the quick to anger, the slow, and the one with no nerve ---
	var hot: Node3D = await _someone(Vector3(0, 0, -11), {"armed": true, "temper": 0.9, "nerve": 0.8})
	var cool: Node3D = await _someone(Vector3(5, 0, -13), {"armed": true, "temper": 0.2, "nerve": 0.8})
	var shaky: Node3D = await _someone(Vector3(-5, 0, -13), {"armed": true, "temper": 0.2, "nerve": 0.1})
	_say(hot.carries != "" and cool.carries != "" and shaky.carries != "" and not hot.flees and not cool.flees and shaky.flees,
		"three who carry a %s: the two with nerve 0.8 do not run from shots, the one with 0.1 does" % hot.carries)
	_shot(0)
	await get_tree().physics_frame
	_say(hot.angry == 0.0 and cool.angry == 0.0 and shaky.scared > 0.0, "a shot no player fired sets nobody on anyone (anger %.0f and %.0f); the one with no nerve runs (%.1f s)" % [hot.angry, cool.angry, shaky.scared])
	Rules.set_value("base:fight_back", false)
	_shot(1)
	await get_tree().physics_frame
	_say(hot.angry == 0.0, "with the rule base:fight_back off a player's shot sets nobody on them either (anger %.0f)" % hot.angry)
	Rules.set_value("base:fight_back", true)
	_shot(1)
	await get_tree().physics_frame
	var anger_hot: float = hot.angry
	_say(anger_hot > 0.0 and hot.foe == 1 and cool.angry == 0.0 and cool.scared == 0.0, "a player's shot 11 m off: the one with temper 0.9 is after them (for %.0f s), the one with 0.2 stands (anger %.0f, fear %.0f)" % [anger_hot, cool.angry, cool.scared])
	var waited := 0.0
	var drew: String = hot.drawn          # (they may have drawn and fired within the frame already)
	while hot.shots == 0 and waited < 5.0:
		await _wait(0.1)
		waited += 0.1
		if hot.drawn != "":
			drew = hot.drawn
	_say(drew != "" and hot.shots >= 1, "they draw (%s) and fire: %d shots within %.1f s; the player has %.0f health" % [drew, hot.shots, waited, combat.health_of(1)])
	hot.calm()
	combat.heal(1)

	# --- how long they stay at it is a matter of temper ---
	var base: float = float(def.get("anger_time", 20.0))
	combat.damage(cool, 5.0, 1, {"weapon": "base:pistol"})
	await get_tree().physics_frame
	_say(absf(anger_hot - base * 1.4) < 1.0 and absf(cool.angry - base * 0.7) < 1.0 and cool.foe == 1,
		"hurt, the slow to anger fires back too, but keeps it up for %.0f s where the quick does for %.0f (%.0f s for someone in the middle)" % [cool.angry, anger_hot, base])
	cool.calm()

	print("TEMPER: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A pistol fired into the sky from where the player stands. `by`: who fired it (0: nobody).
func _shot(by: int) -> void:
	var from := me.global_position + Vector3.UP * 1.3
	combat.shoot("base:pistol", from, from + Vector3(0.5, 60.0, 0.0), by, [me.get_rid()])


## Someone standing on the stage, with health to spare and whatever `more` settles about them.
func _someone(spot: Vector3, more: Dictionary) -> Node3D:
	var at := _on(spot, 0.95)
	var data := {"id": KIND, "xform": Transform3D(Basis(), at), "path": [at], "transient": true}
	data.merge(more)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.4)
	who.health = 1000.0
	return who


## A point on the stage: over `v`, `up` metres above the floor.
func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _say(ok: bool, what: String) -> void:
	print("TEMPER %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
