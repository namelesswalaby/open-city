extends Node
## Check: kept thoughts (docs/people.md section 13 part C, item 456; core/mood.gd keep, kept_offset;
## mods/base/scripts/people.gd _thought, spawn_data; mods/base/people/moods.json "keep_hours", "kept").
##     -- --host --kept            the host alone
## K1 pure: the five kept thoughts into one list leave "most" (4), the one ending first gone; the same
##    thought twice is one; a thought not marked is not kept; a list of four bad ones pushes nerve and
##    temper by exactly "kept"."nerve"/"temper", no more; a list read after its hours is empty.
## K2 felt: a person in the street feels "saw_harm" and "knocked_down": both are in their cast record,
##    their reaction's nerve is lower and temper higher than their own, within the bound.
## K3 through a despawn: the body is freed and the same person put out again from spawn_data: the new
##    body has the same push (nothing ticked while nobody was there).
## K4 after keep_hours: the game's clock moved past the longest kept thought: spawn_data brings no push,
##    and reading the record pruned it to nothing.
## Made faults: --kept-break=forget (nothing is kept: K2, K3 fail), --kept-break=unbounded (no cap, no
## limit: K1 fails).
## Ends with KEPT: PASS or FAIL.

const Mood := preload("res://core/mood.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--kept-break="):
			Mood.kept_break = str(a).get_slice("=", 1)
			print("KEPT with a fault made on purpose: %s" % Mood.kept_break)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 10.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	_pure()
	var people: Node = Hooks.get_node_or_null("base_people")
	if people == null:
		_say(false, "the people script is running")
		_end()
		return
	var me: Node3D = main.local_player()
	var at: Vector3 = main.ground(me.global_position + Vector3(4, 0, 0)) + Vector3.UP * 0.95
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "nerve": 0.5, "temper": 0.5})
	await _wait(0.6)
	if someone == null or not is_instance_valid(someone) or int(someone.person) <= 0:
		_say(false, "a person was put out")
		_end()
		return
	var who := int(someone.person)
	someone.nerve = 0.5
	someone.temper = 0.5
	someone.mood_on = true            # (a player is beside them; set at once rather than at their next look)
	Mood.feel(someone, "saw_harm")
	Mood.feel(someone, "knocked_down")
	Mood.feel(someone, "saw_fight")     # (not marked: felt, not kept)
	var rec: Dictionary = people.cast.get(who, {})
	var ids: Array = (rec.get("thoughts", []) as Array).map(func(t): return str(t["id"]))
	ids.sort()
	var c := Mood.kept_conf()
	var dn: float = someone.felt_nerve() - someone.nerve
	var dt: float = someone.felt_temper() - someone.temper
	_say(ids == ["knocked_down", "saw_harm"], "K2 the record keeps the two marked thoughts and not the other: %s" % [ids])
	_say(dn < 0.0 and dn >= -float(c.get("nerve", 0.0)) - 0.0001 and dt > 0.0 and dt <= float(c.get("temper", 0.0)) + 0.0001,
		"K2 their reaction's nerve %+.3f and temper %+.3f, within %s" % [dn, dt, [c.get("nerve"), c.get("temper")]])
	var push: Vector2 = someone.kept
	someone.queue_free()
	await _wait(1.0)
	var data: Dictionary = people.spawn_data(who)
	data.merge({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true}, true)
	var again: Node = main._server_spawn(data)
	await _wait(0.6)
	var back: Vector2 = again.kept if again != null and is_instance_valid(again) else Vector2.INF
	_say(again != null and int(again.person) == who and back != Vector2.ZERO and back.is_equal_approx(push),
		"K3 put out again, the same person (%d) has the same push %s (before: %s)" % [who, back, push])
	main.clock_on(13.0)                # (past saw_harm's 12 hours and knocked_down's 6)
	var later: Dictionary = people.spawn_data(who)
	var left: Array = people.cast.get(who, {}).get("thoughts", [null])
	_say(not later.has("kept") and left.is_empty(), "K4 13 hours on: no push in the spawn data (%s), the record read down to %d thoughts" % [later.get("kept"), left.size()])
	_end()


func _pure() -> void:
	var c := Mood.kept_conf()
	var most := int(c.get("most", 4))
	var list: Array = []
	for what in ["heard_shot", "saw_harm", "knocked_down", "hurt", "friend_hurt"]:
		Mood.keep(list, what, -10.0, 100.0)
	var ids: Array = list.map(func(t): return str(t["id"]))
	_say(list.size() == most and not ids.has("heard_shot"), "K1 five kept thoughts leave %d, the soonest to end gone: %s" % [most, ids])
	Mood.keep(list, "hurt", -30.0, 101.0)
	var hurts := list.filter(func(t): return t["id"] == "hurt")
	_say(list.size() == most and hurts.size() == 1 and float(hurts[0]["value"]) == -30.0, "K1 the same thought again is one, with the worse value: %s" % [hurts])
	_say(not Mood.keep(list, "saw_fight", -10.0, 101.0), "K1 a thought not marked keep_hours is not kept")
	var bad: Array = []
	for what in ["saw_harm", "knocked_down", "hurt", "friend_hurt", "heard_shot"]:
		Mood.keep(bad, what, -100.0, 0.0)
	var off := Mood.kept_offset(bad, 1.0)
	_say(is_equal_approx(off.x, -float(c.get("nerve", 0.0))) and is_equal_approx(off.y, float(c.get("temper", 0.0))) and bad.size() <= most,
		"K1 bounded: %d thoughts of -100 push nerve %+.3f, temper %+.3f (at most %s, %s)" % [bad.size(), off.x, off.y, c.get("nerve"), c.get("temper")])
	var gone := Mood.kept_offset(bad, 30.0)
	_say(bad.is_empty() and gone == Vector2.ZERO, "K1 read after their hours: %d left, push %s" % [bad.size(), gone])


func _say(ok: bool, what: String) -> void:
	print("KEPT %s: %s" % ["ok" if ok else "FAILED", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("KEPT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
