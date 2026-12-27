extends Node
## Check: the one throw (core/toss.gd) proved with skipping stones (mods/base/scripts/toys.gd), in the real game on the region map.
## The stones are picked up through the use key's own offers and thrown with the player's own button (core/player.gd _primary).
##     godot --headless --path . tools/toss.tscn -- --host --map=base:region --port=N
##     ... with a guest who throws: the host adds --toss-guest, the guest is
##     godot --headless --path . tools/toss.tscn -- --join=127.0.0.1 --map=base:region --port=N
## T1 no stone on offer away from water; T2 one at a shore; T3 a rough stone thrown flat skips 1 to 3 times; T4 shale, at its one
## place, 10 or more; T5 thrown steeply it skips none; T6 on land none, and it lies there; T7 the 13th stone takes the first away;
## T8 a stone in deep water is taken away; T9 a loose stone is picked up again. G1 to G3: the guest throws, and both count the same.
## Ends TOSS: PASS or FAIL. Made faults, each must FAIL: --toss-break=steep (a steep throw skips; T5),
## --toss-break=guest, on the guest (it counts for itself; G2).

const PARK_Z := 7920.0          # a shore with rough stones: the gorge's riverside park
const SHELF_Z := 8900.0         # the bend in the gorge: the shelf inside it, where the shale lies
const STEEP := -1.0             # pitch, radians: a throw at the feet
const DRY := Vector3(-8100.0, 0.0, 7920.0)

var main: Node
var city: Node
var me: Node3D
var toss: Node
var toys: Node
var failed := 0
var said := 0
var _rep = null
var guest := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	said += 1
	failed += 0 if ok else 1
	print("TOSS ", "ok: " if ok else "FAIL: ", what)


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	toss = get_tree().get_first_node_in_group("toss")
	toys = get_node_or_null("/root/Hooks/base_toys")
	if toss == null or toys == null:
		_say(false, "there is no throw (core/toss.gd) or no toys (mods/base/scripts/toys.gd) in the game")
		_finish()
		return
	if not multiplayer.is_server():
		print("TOSS guest: in")
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	await _host()
	if OS.get_cmdline_user_args().has("--toss-guest"):
		await _guest_part()
	_finish()


func _finish() -> void:
	var ok := failed == 0 and said > 0
	print("TOSS: %s" % ("PASS" if ok else "FAIL (%d of %d)" % [failed, said]))
	if guest != 0 and multiplayer.get_peers().has(guest):
		_cmd.rpc_id(guest, "bye", [])
		await _wait(1.0)
	get_tree().quit(0 if ok else 1)


# ---- places ------------------------------------------------------------------------------------------------------------

## The water's edge at z, going `step` from x until the ground is on the other side of the water's level.
func _edge(x: float, z: float, step: float) -> float:
	var wet: bool = city.height(x, z) < float(city.water_level)
	for n in 1200:
		if (city.height(x, z) < float(city.water_level)) != wet:
			return x
		x += step
	return NAN


## Stand a person there (by their own machine), with the ground built.
func _stand(at: Vector3, yaw: float) -> void:
	at.y = city.height(at.x, at.z) + 0.3
	me.rotation.y = yaw
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var t := 0.0
	while not city.ground_ready(at) and t < 60.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / 60.0
	me.global_position = at
	await _wait(1.5)


## A step inland of the water, which is to the west (-x) at both places: from the park's land, and from the river's middle.
func _shore(z: float) -> Vector3:
	var x := _edge(-8150.0, z, -0.25) if z == PARK_Z else _edge(-8483.0, z, 0.25)
	return Vector3.INF if is_nan(x) else Vector3(x + 1.2, 0.0, z)


func _offer() -> Dictionary:
	for o: Dictionary in main.offers.collect(me):
		if str(o["verb"]) == "stone":
			return o
	return {}


func _take() -> String:
	main.offers.press(me, "use")
	await _wait(0.4)
	return str(toss.holding(me.peer_id))


## Throw what is in hand, by the button: held `secs`, then let go. The result, or {} if none came.
func _throw(pitch: float, yaw: float, secs: float, patience := 15.0) -> Dictionary:
	me.rotation.y = yaw
	me.pitch = pitch
	var before: int = toss.results.size()
	me._primary(true)
	await _wait(secs)
	me._primary(false)
	var t := 0.0
	while toss.results.size() == before and t < patience:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	return toss.results[before] if toss.results.size() > before else {}


func _stone(name: String) -> Node3D:
	var e: Node = main.entities.get_node_or_null(NodePath(name)) if name != "" else null
	return null if e == null or e.is_queued_for_deletion() else e as Node3D


# ---- the host's own throws ---------------------------------------------------------------------------------------------

const WEST := PI * 0.5          # a yaw that faces -x
const EAST := -PI * 0.5


func _host() -> void:
	await _stand(DRY, EAST)
	_say(_offer().is_empty(), "T1 no stone on offer away from water (%s)" % _offer().get("label", "none"))
	var park := _shore(PARK_Z)
	await _stand(park, WEST)
	var o := _offer()
	var got := await _take()
	_say(str(o.get("label", "")) == "Pick up a stone" and got == "rough", "T2 at the park's shore (x %.1f): offered '%s', in hand '%s'" % [park.x, o.get("label", "none"), got])

	var counts := []
	for secs in [1.3, 0.75]:
		if toss.holding(me.peer_id) == "":
			await _take()
		var r := await _throw(0.0, WEST, secs)
		counts.append(int(r.get("skips", -1)))
		await _wait(0.8)
	_say(counts.all(func(n): return n >= 1 and n <= 3), "T3 a rough stone thrown flat skips 1 to 3 times: %s; told '%s'" % [counts, toss.shown])

	var shelf := _shore(SHELF_Z)
	await _stand(shelf, WEST)
	o = _offer()
	got = await _take()
	var r := await _throw(0.0, WEST, 1.3, 30.0)
	_say(got == "shale" and int(r.get("skips", -1)) >= 10, "T4 at the bend (x %.1f): offered '%s', '%s' thrown flat skips %d (10 or more)" % [shelf.x, o.get("label", "none"), got, int(r.get("skips", -1))])
	_say(toss.shown == "%d skips" % int(r.get("skips", -1)), "T4 the thrower is told: '%s'" % toss.shown)

	await _stand(park, WEST)
	await _take()
	r = await _throw(STEEP, WEST, 1.3)
	_say(int(r.get("skips", -1)) == 0 and str(r.get("how", "")) == "sank", "T5 a steep throw skips none: %d, %s" % [int(r.get("skips", -1)), r.get("how", "no end")])

	await _take()
	r = await _throw(0.1, EAST, 0.4)
	await _wait(1.0)
	var lies := _stone(str(r.get("stone", "")))
	_say(int(r.get("skips", -1)) == 0 and str(r.get("how", "")) == "landed" and lies != null and lies.global_position.y > float(city.water_level) + 0.3,
		"T6 a throw on land skips none and the stone lies there: %d, %s, %s" % [int(r.get("skips", -1)), r.get("how", "no end"), "there at %.2f m" % lies.global_position.y if lies != null else "gone"])

	await _take()
	r = await _throw(-0.05, WEST, 1.3)
	await _wait(2.0)
	_say(str(r.get("how", "")) == "sank" and _stone(str(r.get("stone", ""))) == null, "T8 a stone in deep water is taken away: %s, %s" % [r.get("how", "no end"), "gone" if _stone(str(r.get("stone", ""))) == null else "still there"])

	# (a fresh pile: the ones lying already are taken away first)
	toys.clear_loose()
	await _stand(DRY.lerp(park, 0.8), EAST)
	var names := []
	for i in 13:
		toss.give(me.peer_id, "rough")
		await _wait(0.1)
		r = await _throw(0.3, EAST + (i - 6) * 0.12, 0.3)
		names.append(str(r.get("stone", "")))
	await _wait(0.5)
	var there := names.filter(func(n): return _stone(n) != null).size()
	_say(there == 12 and _stone(names[0]) == null and _stone(names[12]) != null, "T7 the 13th stone takes the first away: %d of 13 lie, the first %s" % [there, "gone" if _stone(names[0]) == null else "still there"])

	var last := _stone(names[12])
	if last != null:
		await _stand(last.global_position + Vector3(0.5, 0.0, 0.0), WEST)
		o = _offer()
		got = await _take()
		_say(got == "rough" and _stone(names[12]) == null, "T9 a loose stone is picked up again: offered '%s', in hand '%s', on the ground %s" % [o.get("label", "none"), got, "still" if _stone(names[12]) != null else "no longer"])
	else:
		_say(false, "T9 a loose stone is picked up again: there is none")
	toss.give(me.peer_id, "")


# ---- with a guest ------------------------------------------------------------------------------------------------------

func _guest_part() -> void:
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 180.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "G1 no guest joined")
		return
	guest = int(multiplayer.get_peers()[0])
	await _wait(3.0)
	var gp: Node3D = main.players.get_node(str(guest))
	toys.clear_loose()
	for round in [["shale", SHELF_Z, 0.0, 1.3], ["rough", PARK_Z, 0.0, 1.3], ["rough", PARK_Z, STEEP, 1.3]]:
		var at := _shore(float(round[1]))
		await _stand(at + Vector3(0, 0, 3.0), WEST)          # (the host beside, so that both have the ground)
		at.y = city.height(at.x, at.z) + 0.3
		gp.teleport.rpc_id(guest, at)
		await _wait(0.5)
		var before: int = toss.results.size()
		var theirs = await _ask("throw", [float(round[2]), WEST, float(round[3])], 90.0)
		var mine: Dictionary = toss.results[before] if toss.results.size() > before else {}
		var steep: bool = float(round[2]) != 0.0
		var n := int(mine.get("skips", -1))
		var label := "G1 the guest picks up %s and throws it %s" % [round[0], "steeply" if steep else "flat"]
		if theirs == null:
			_say(false, label + ": it did not answer")
			return
		var right: bool = theirs["got"] == round[0] and int(mine.get("by", 0)) == guest and (n == 0 if steep else (n >= 10 if round[0] == "shale" else n >= 1 and n <= 3))
		_say(right, "%s: in hand '%s', the host counts %d" % [label, theirs["got"], n])
		_say(int(theirs["skips"]) == n and str(theirs["stone"]) == str(mine.get("stone", "?")),
			"G2 host and guest count the same skips: %d and %d" % [n, int(theirs["skips"])])
		_say(int(theirs["seen"]) >= (1 if steep else 5) and str(theirs["told"]) == ("No skips" if n == 0 else ("1 skip" if n == 1 else "%d skips" % n)),
			"G3 the guest sees the flight (its stone over %d m) and is told '%s'" % [int(theirs["seen"]), theirs["told"]])


func _ask(what: String, args: Array, secs := 30.0):
	_rep = null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.05)
		t += 0.05
	return _rep


@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	if what == "bye":
		print("TOSS guest: done")
		get_tree().quit(0)
		return
	_ans.rpc_id(1, await _guest_throw(float(args[0]), float(args[1]), float(args[2])))


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	_rep = r


func _guest_throw(pitch: float, yaw: float, secs: float) -> Dictionary:
	city.refresh()
	var t := 0.0
	while (not city.ground_ready(me.global_position) or _offer().is_empty()) and t < 60.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(0.5)
	var got := await _take()
	me.rotation.y = yaw
	me.pitch = pitch
	await _wait(0.3)
	var before: int = toss.results.size()
	var from := me.global_position
	var far := 0.0
	var old := {}                    # (stones already lying are not this throw's flight)
	for e in main.entities.get_children():
		old[e.name] = true
	me._primary(true)
	await _wait(secs)
	me._primary(false)
	t = 0.0
	while toss.results.size() == before and t < 30.0:
		for e in main.entities.get_children():
			if str(e.get("def_id")).begins_with("base:stone_") and not old.has(e.name):
				far = maxf(far, (e as Node3D).global_position.distance_to(from))
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var r: Dictionary = toss.results[before] if toss.results.size() > before else {}
	return {"got": got, "skips": int(r.get("skips", -1)), "stone": str(r.get("stone", "")), "seen": int(far), "told": toss.shown}
