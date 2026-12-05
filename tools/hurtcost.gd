extends Node
## Development tool: what it costs when the host's own player is hurt.
##     -- --host --hurtcost
## The two-copy test's STALL lines showed frames of 65 to 98 ms on the host when its player
## took three or four hurts in one frame (2026-12-05). This hurts the player in the same
## ways, many times over, and times the calls and the frames after them:
##     HURTCOST plain x3: calls 0.21 ms (worst 0.40), the frame after 16.7 ms (worst 17.1), ...
## Ends with HURTCOST: PASS if no frame took over LONG ms, or FAIL.

const LONG := 40.0
const ROUNDS := 12

var main: Node
var combat: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	var usual := {}
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		usual[rule] = Rules.get_value(rule)
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(2.5)                     # the blocks round the spawn finish building
	var ahead: Vector3 = me.global_position + me.global_basis * Vector3(0, 0, -5)
	for busy in [false, true]:
		var town := "an empty town" if not busy else "people, traffic and police about"
		if busy:
			for rule in ["base:pedestrians", "base:traffic", "base:police"]:
				Rules.set_value(rule, usual[rule])
			await _wait(8.0)             # they turn up
			print("HURTCOST with %d people and %d vehicles about" % [get_tree().get_nodes_in_group("npcs").size(), get_tree().get_nodes_in_group("vehicles").size()])
		await _case("%s, plain x1" % town, 1, func(): return {"from": ahead})
		await _case("%s, plain x3" % town, 3, func(): return {"from": ahead})
		await _case("%s, nowhere x3" % town, 3, func(): return {})
		await _case("%s, on the chest x3" % town, 3, func(): return {"from": ahead, "at": me.global_position + Vector3.UP * 1.2, "sever": false})
		await _case("%s, on the forearm x3 (it comes off)" % town, 3, func(): return {"from": ahead, "at": (me.figure.parts["forearm_r"].global_position if me.figure.parts.has("forearm_r") else me.global_position + Vector3.UP) + Vector3.DOWN * 0.15}, 20.0)
	print("HURTCOST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _case(what: String, hurts: int, info: Callable, amount := 4.0) -> void:
	var calls: Array = []
	var frames: Array = []
	var first_call := 0.0
	var first_frame := 0.0
	for round in ROUNDS:
		combat.heal(1)
		await _wait(0.5)
		await get_tree().process_frame
		var t0 := Time.get_ticks_usec()
		for i in hurts:
			combat.damage(me, amount, 0, info.call())
		var t1 := Time.get_ticks_usec()
		var worst := 0.0
		var last := t1
		for f in 4:                      # whatever was put off lands in one of the next frames
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			worst = maxf(worst, (now - last) / 1000.0)
			last = now
		if round == 0:
			first_call = (t1 - t0) / 1000.0
			first_frame = worst
		else:
			calls.append((t1 - t0) / 1000.0)
			frames.append(worst)
	var slow: float = maxf(first_frame, frames.max())
	print("HURTCOST %s %s: the first time the calls took %.2f ms and the slowest frame after %.1f ms; after that the calls %.2f ms on average (worst %.2f), the slowest frame after %.1f ms on average (worst %.1f)" % [
		"ok" if slow <= LONG and maxf(first_call, calls.max()) <= LONG else "FAIL", what, first_call, first_frame,
		calls.reduce(func(a, b): return a + b) / calls.size(), calls.max(), frames.reduce(func(a, b): return a + b) / frames.size(), frames.max()])
	if slow > LONG or maxf(first_call, calls.max()) > LONG:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
