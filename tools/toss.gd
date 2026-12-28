extends Node
## Check: the one throw (core/toss.gd) proved with skipping stones (mods/base/scripts/toys.gd), in the real game on the region map.
## The stones are picked up through the use key's own offers and thrown with the player's own button (core/player.gd _primary).
##     godot --headless --path . tools/toss.tscn -- --host
##     ... with a guest who throws: the host adds --toss-guest, the guest is
##     godot --headless --path . tools/toss.tscn -- --join=127.0.0.1
## It needs --map=base:region (the shale's place is there). Run without it, the scene starts itself again with it and
## ends as that copy ends: nothing of a player's is then read or written (with --map the game is not "plays_only":
## the world is kept in memory and the player's secret is made up, core/world_save.gd).
## T1 no stone on offer away from water; T2 one at a shore; T3 a rough stone thrown flat skips 1 to 3 times; T4 shale, at its one
## place, 10 or more; T5 thrown steeply it skips none; T6 on land none, and it lies there; T7 the 13th stone takes the first away;
## T8 a stone in deep water is taken away; T9 a loose stone is picked up again. G1 to G3: the guest throws, and both count the same.
## T10 the use key with nothing else offered puts it down at the feet; T11 a drawn weapon lets go of it; T12 so do a car,
## a knock-down and a death; T13 the thrower sees it in first person.
## G0 a guest who joins while stones lie sees them; G4 the limit is each player's own.
##     -- --host --map=base:region --toss-pics=<folder>, with a window: six pictures from play, then quit.
## Ends TOSS: PASS or FAIL. Made faults, each must FAIL: --toss-break=steep (a steep throw skips; T5),
## --toss-break=guest, on the guest (it counts for itself; G2), --toss-break=late on the host (a joiner sweeps the
## stones away; G0), --toss-break=limit on the host (one limit for everybody; G4).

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


const MAP_ARG := "--map=base:region"
const CHILD_MOST := 900000       # ms the copy started with the map is given


func _ready() -> void:
	Net.no_capture = true
	var args := OS.get_cmdline_user_args()
	if not Array(args).any(func(a): return a.begins_with("--map=")):
		_again(args)
		return
	if args.has("--toss-guest") or _arg("--join") != "":
		_wait_for_stones()
	call_deferred("run")


## The same run with the map named. This copy's game never starts: Main loses its script before it is ready.
func _again(args: PackedStringArray) -> void:
	get_parent().set_script(null)
	var line: Array = ["--path", ProjectSettings.globalize_path("res://"), "tools/toss.tscn", "--"]
	if DisplayServer.get_name() == "headless":
		line.push_front("--headless")
	var pid := OS.create_process(OS.get_executable_path(), line + Array(args) + [MAP_ARG])
	var began := Time.get_ticks_msec()
	while pid > 0 and OS.is_process_running(pid) and Time.get_ticks_msec() - began < CHILD_MOST:
		OS.delay_msec(200)
	if pid > 0 and OS.is_process_running(pid):
		OS.kill(pid)
		print("TOSS: FAIL (the copy with the map did not end)")
	get_tree().quit.call_deferred(1 if pid <= 0 else OS.get_process_exit_code(pid))


func _arg(key: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(key + "="):
			return a.get_slice("=", 1)
	return ""


## The guest joins late: it holds until the host says its stones lie (a file under .test/), so that it joins a game
## with stones already on the ground. A file left from an earlier run is not believed (a host slow to start may not
## have taken it away yet): it must have been written since this guest started, and the host removes it once used.
func _flag() -> String:
	return ProjectSettings.globalize_path("res://.test/toss_laid_%s" % _arg("--port"))


func _wait_for_stones() -> void:
	if _arg("--join") == "":
		DirAccess.make_dir_recursive_absolute(_flag().get_base_dir())
		DirAccess.remove_absolute(_flag())
		return
	var t := 0
	var began := int(Time.get_unix_time_from_system()) - 10
	while (not FileAccess.file_exists(_flag()) or FileAccess.get_modified_time(_flag()) < began) and t < 6000:
		OS.delay_msec(100)
		t += 1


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
	if _arg("--toss-pics") != "":
		await _pictures(_arg("--toss-pics"))
		get_tree().quit()
		return
	var with_guest := OS.get_cmdline_user_args().has("--toss-guest")
	if with_guest:
		await _late_guest()
	await _host()
	await _hands()
	if with_guest and guest != 0:
		await _guest_part()
		await _limit_each()
	_finish()


## (how many verdicts a whole run says: one that stopped half way, at a script error, is no PASS)
const ALONE := 16
const WITH_GUEST := 27


func _finish() -> void:
	var want := WITH_GUEST if OS.get_cmdline_user_args().has("--toss-guest") else ALONE
	if said < want:
		_say(false, "only %d of %d verdicts were reached" % [said, want])
	var ok := failed == 0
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

## Stones laid before the guest is in; then it joins, and is asked what lies.
func _late_guest() -> void:
	var at := _shore(PARK_Z) + Vector3(4.0, 0.0, 0.0)
	await _stand(at, EAST)
	var alone := multiplayer.get_peers().is_empty()
	var names := []
	for i in 3:
		me.rotation.y = EAST + (i - 1) * 0.8
		names.append(await _put_down(me.peer_id))
	await _wait(1.0)
	FileAccess.open(_flag(), FileAccess.WRITE).store_string("laid")
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 480.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "G0 no guest joined")
		return
	guest = int(multiplayer.get_peers()[0])
	DirAccess.remove_absolute(_flag())
	await _wait(3.0)
	var theirs = await _ask("lying", [], 60.0)
	var same := 0
	for n: String in names:
		var s := _stone(n)
		if theirs != null and s != null and theirs.has(n) and s.global_position.distance_to(theirs[n]) < 0.5:
			same += 1
	_say(alone and same == 3, "G0 a guest who joined after 3 stones were laid sees %d of them where they lie%s" % [same, "" if alone else " (it was in too early)"])


## Put a stone in this player's hand and have it put down by the use key: the stone's name, "" if none came.
func _put_down(peer: int) -> String:
	toss.give(peer, "rough")
	await _wait(0.2)
	var before := _mine(peer)
	if peer == me.peer_id:
		main.offers.press(me, "use")
	else:
		await _ask("use", [])
	await _wait(0.3)
	for n: String in _mine(peer):
		if not before.has(n):
			return n
	return ""


func _mine(peer: int) -> Array:
	return (toys.loose.get(peer, []) as Array).filter(func(s): return is_instance_valid(s) and not s.is_queued_for_deletion()).map(func(s): return str(s.name))


## The limit is each player's own: the host has 12 lying, the guest puts down 13.
func _limit_each() -> void:
	toys.clear_loose()
	var at := _shore(PARK_Z) + Vector3(4.0, 0.0, 0.0)
	await _stand(at, EAST)
	var gp: Node3D = main.players.get_node(str(guest))
	at.z += 6.0
	at.y = city.height(at.x, at.z) + 0.3
	gp.teleport.rpc_id(guest, at)
	await _wait(2.0)
	# (held as the stones themselves, not by name: a name that is let go is taken by the next stone made)
	for i in 12:
		me.rotation.y = EAST + (i - 6) * 0.25
		await _put_down(me.peer_id)
	var hosts: Array = (toys.loose.get(me.peer_id, []) as Array).duplicate()
	var first: Node = null
	var put := 0
	for i in 13:
		put += 0 if await _put_down(guest) == "" else 1
		if i == 0 and not (toys.loose.get(guest, []) as Array).is_empty():
			first = toys.loose[guest][0]
	await _wait(0.5)
	var h := hosts.filter(_lying).size()
	var g := (toys.loose.get(guest, []) as Array).filter(_lying).size()
	_say(hosts.size() == 12 and h == 12 and g == 12 and put == 13 and not _lying(first),
		"G4 the limit is each player's: of the host's 12 %d lie, of the guest's %d %d lie, the guest's first %s" % [h, put, g, "still there" if _lying(first) else "gone"])


func _lying(s: Variant) -> bool:
	return is_instance_valid(s) and not (s as Node).is_queued_for_deletion()


# ---- what takes a stone out of the hand --------------------------------------------------------------------------------

## Held at the park's shore: is the hand empty, and a stone of ours lying within 1.5 m of where we stood?
func _let_go_of(what: Callable, undo: Callable) -> String:
	await _stand(_shore(PARK_Z) + Vector3(2.0, 0.0, 0.0), WEST)
	toys.clear_loose()
	toss.give(me.peer_id, "rough")
	await _wait(0.4)
	var stood := me.global_position
	await what.call()
	await _wait(0.6)
	var held := str(toss.holding(me.peer_id))
	var near := _mine(me.peer_id).filter(func(n): return _stone(n).global_position.distance_to(stood) < 1.5).size()
	await undo.call()
	return "" if held == "" and near == 1 else "in hand '%s', %d stone(s) at the feet" % [held, near]


func _hands() -> void:
	var label := [""]
	var why := await _let_go_of(func():
		label[0] = str(_offer().get("label", "none"))
		main.offers.press(me, "use"), func(): pass)
	_say(why == "" and label[0] == "Put the stone down", "T10 the use key puts it down: offered '%s'%s" % [label[0], "" if why == "" else ", " + why])
	why = await _let_go_of(func(): me._select(1), func(): me._select(0))
	_say(why == "", "T11 a drawn weapon lets go of it%s" % ("" if why == "" else ": " + why))

	var car: Array = [null]
	why = await _let_go_of(func():
		car[0] = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3(3.0, 0.8, 0.0))})
		await _wait(1.0)
		me._get_in(car[0], false)
		await _wait(0.5), func():
		me._use(true)
		await _wait(0.5)
		car[0].queue_free())
	_say(why == "", "T12 getting into a car lets go of it%s" % ("" if why == "" else ": " + why))
	why = await _let_go_of(func(): me.knock_down(Vector3.ZERO), func(): await _wait(5.0))
	_say(why == "", "T12 being knocked down lets go of it%s" % ("" if why == "" else ": " + why))
	why = await _let_go_of(func(): main.combat._hurt_player(me.peer_id, 10000.0, 0, {}), func(): await _wait(8.0))
	_say(why == "", "T12 dying lets go of it%s" % ("" if why == "" else ": " + why))

	await _stand(_shore(PARK_Z), WEST)
	me.pitch = 0.0
	toss.give(me.peer_id, "rough")
	me.make_view()                  # (a headless copy makes no camera of its own: core/player.gd)
	var was: bool = me.first_person
	me.first_person = true
	me._update_camera()
	await _wait(0.6)
	var held: Node3D = toys.drawn(me.peer_id)
	var seen: bool = held != null and held.is_visible_in_tree() and me.cam.is_position_in_frustum(held.global_position)
	var hand: bool = seen and held.get_parent().has_node("Hand")
	_say(seen and hand, "T13 in first person the thrower sees the stone, on a hand: %s" % (("in the view" + ("" if hand else ", with no hand")) if seen else ("not drawn" if held == null else "out of the view")))
	me.first_person = was
	me._update_camera()
	toss.give(me.peer_id, "")


# ---- pictures, from play, with a window --------------------------------------------------------------------------------

func _shot(folder: String, file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(folder.path_join(file + ".png"))
	print("TOSS PICTURE %s" % file)


func _pictures(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	var shelf := _shore(SHELF_Z)
	await _stand(shelf, WEST)
	me.pitch = -0.22
	await _wait(6.0)
	await _shot(folder, "1_picking_up")
	await _take()
	me.first_person = true
	me._update_camera()
	await _wait(1.0)
	await _shot(folder, "2_in_hand")
	me.first_person = false       # (and as others see it, in the body's hand, from a little to the side)
	me._update_camera()
	me.rotation.y = WEST + 0.9
	await _wait(1.0)
	await _shot(folder, "2b_in_hand_from_behind")
	me.rotation.y = WEST
	me.first_person = true
	me._update_camera()
	me.pitch = -0.1
	me._primary(true)
	await _wait(0.6)
	await _shot(folder, "3_charge")
	await _wait(0.7)
	me._primary(false)
	var t := 0.0
	var skips := 0
	while t < 5.0 and skips < 1:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for f: Dictionary in toss.flying.values():
			skips = maxi(skips, int(f["skips"]))
	await _wait(0.2)
	await _shot(folder, "4_skip")
	var before: int = toss.results.size()
	while toss.results.size() == before and t < 30.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(0.2)
	await _shot(folder, "5_count")
	# (a stone put down, seen from a step and a half behind it, looking down)
	var park := _shore(PARK_Z) + Vector3(3.0, 0.0, 0.0)
	await _stand(park, EAST)
	toys.clear_loose()
	var named := await _put_down(me.peer_id)
	await _wait(3.0)
	var lies := _stone(named)
	if lies != null:
		await _stand(lies.global_position + Vector3(-1.4, 0.0, 0.0), EAST)
		me.pitch = -0.85
		me._update_camera()
		await _wait(5.0)
	await _shot(folder, "6_lying_on_land")


func _guest_part() -> void:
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
		_say(int(theirs["came"]) == 1 and (steep or int(theirs["seen"]) > 5) and str(theirs["told"]) == ("No skips" if n == 0 else ("1 skip" if n == 1 else "%d skips" % n)),
			"G3 the guest gets the stone (%d, seen over %d m) and is told '%s'" % [int(theirs["came"]), int(theirs["seen"]), theirs["told"]])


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
	if what == "throw":
		_ans.rpc_id(1, await _guest_throw(float(args[0]), float(args[1]), float(args[2])))
		return
	var r := {}
	if what == "use":
		main.offers.press(me, "use")
	elif what == "lying":
		for e in main.entities.get_children():
			if str(e.get("def_id")).begins_with("base:stone_"):
				r[str(e.name)] = (e as Node3D).global_position
	_ans.rpc_id(1, r)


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
	var came := [0]                  # (a stone that sinks at the feet can come and go between two looks)
	var count := func(e: Node):
		if str(e.get("def_id")).begins_with("base:stone_"):
			came[0] += 1
	main.entities.child_entered_tree.connect(count)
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
	main.entities.child_entered_tree.disconnect(count)
	var r: Dictionary = toss.results[before] if toss.results.size() > before else {}
	return {"came": came[0], "got": got, "skips": int(r.get("skips", -1)), "stone": str(r.get("stone", "")), "seen": int(far), "told": toss.shown}
