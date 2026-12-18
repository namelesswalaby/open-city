extends Node
## Check (item 619): the spawn limit says so. With the Object limit rule (base:prop_limit) at its least, 10,
## a player spawns ten barrels: all ten are made and nothing is said. The eleventh is refused, and the one who
## asked is told in one line: how many they have out, the limit, and how to clear things (core/main.gd
## request_spawn, tell). Undo takes one back and the next spawn is made again.
##     -- --host --spawnlimit [--port=N]
## Made fault --spawn-break=quiet (refused in silence, as before): SPAWNLIMIT: FAIL.
## Ends with SPAWNLIMIT: PASS or FAIL.

var main: Node
var failed := 0
var told: Array = []


func run(m: Node) -> void:
	main = m
	for rule in ["base:traffic", "base:pedestrians", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	await _wait(1.0)
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	var limit := 10
	Rules.set_value("base:prop_limit", limit)
	var at: Vector3 = me.global_position + Vector3(6, 0, 0)
	for i in limit:
		main.rpc_id(1, "request_spawn", "base:barrel", Transform3D(Basis(), main.ground(at + Vector3(0, 0, 1.2 * i)) + Vector3.UP * 0.6))
	await _wait(0.5)
	var mine := _mine()
	_say(mine == limit and told.is_empty(), "ten spawned under a limit of ten, and nothing said (%d out, %d told)" % [mine, told.size()])
	main.rpc_id(1, "request_spawn", "base:barrel", Transform3D(Basis(), main.ground(at + Vector3(3, 0, 0)) + Vector3.UP * 0.6))
	await _wait(0.5)
	var line: String = told[0] if not told.is_empty() else ""
	_say(_mine() == limit and told.size() == 1 and line.contains(str(limit)) and line.contains("[Z]") and not line.contains("<"), "the eleventh is refused, and the asker is told in one line: \"%s\"" % line)
	main.rpc_id(1, "request_undo")
	await _wait(0.3)
	main.rpc_id(1, "request_spawn", "base:barrel", Transform3D(Basis(), main.ground(at + Vector3(3, 0, 0)) + Vector3.UP * 0.6))
	await _wait(0.5)
	_say(_mine() == limit and told.size() == 1, "after an undo the next is made again (%d out, %d told)" % [_mine(), told.size()])
	Rules.set_value("base:prop_limit", 400)
	print("SPAWNLIMIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _mine() -> int:
	var n := 0
	for list in main.spawned_by.values():
		for e in list:
			if is_instance_valid(e) and not e.is_queued_for_deletion():
				n += 1
	return n


func _say(ok: bool, what: String) -> void:
	print("SPAWNLIMIT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
