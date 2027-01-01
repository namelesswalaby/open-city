extends Node
## Check (NAM-180): finding a place for a walker costs little until the place will do, and the places are the same as ever.
##     -- --port=24643 --host --map=base:region --putwalkers          (headless; ends PUTWALKERS: PASS or FAIL)
## A pavement is some 300 places long, each asking which deck carries it. The whole line used to be worked out for every
## place tried, and most are turned down: 62 ms of one step on a drive through the town. Tried here at the start and beside
## a bridge people walk over, TRIES each:
## PW1: a place turned down works out two places of its pavement at most; one taken, its whole line once and those two.
##      --putwalkers-break=whole (mods/base/scripts/ambient.gd, the old way): PW1 must FAIL.
## PW2: the same throw of the dice gives the same answer, place, line and next step as the old way, decks included.
##      --putwalkers-break=dice (this tool: the old way thrown one different): PW2 must FAIL.
## PW3: driven along a street at FAST m/s, no step finds out about more than ROADS_MOST streets (whether each is broken: a
##      millisecond or more apiece; a step that put cars on new ones asked about twelve).
##      --putwalkers-break=roads (mods/base/scripts/ambient.gd, none asked about ahead): PW3 must FAIL.
## PW4: the walkers' map of a bridge's two footways alone, built a slice a step, has no slice of SLICE_MOST ms (one was 50 in play here, 75 on the Windows PC).
##      --putwalkers-break=sort (core/walk_net.gd, its pairs sorted by a function of ours, as before): PW4 must FAIL.

const WalkNet := preload("res://core/walk_net.gd")
const SLICE_MOST := 15.0
const FAST := 20.0
const ROADS_MOST := 2
const TRIES := 400
const SETTLE := 6.0

var main: Node
var ambient: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	ambient = Hooks.get_node_or_null("base_ambient")
	await _wait(SETTLE)
	var me: Node3D = main.local_player()
	await _at("the start", me)
	var decks: int = 0
	var walks: Array = main.city.bridge_walks()
	if not walks.is_empty():
		var route: Array = walks[0][1]
		me.global_position = (route[0] as Vector3) + Vector3.UP * 1.5
		await _wait(SETTLE)
		decks = await _at("a bridge", me)
	await _along(me)
	await _net()
	if decks == 0:
		failed.append("PW2")
		print("PUTWALKERS nobody was put on a deck, so the decks are not shown")
	print("PUTWALKERS: %s" % ("PASS" if failed.is_empty() else "FAIL " + " ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


## PW3, 15 s along a street that nobody has been near. (Two in one step: one asked ahead, and one a car turns into.)
func _along(me: Node3D) -> void:
	me.set_physics_process(false)
	me.global_position = Vector3(-1350.0, main.city.height(-1350.0, -450.0) + 1.5, -450.0)
	main.city.refresh(true)
	await _wait(SETTLE)
	var from := Engine.get_physics_frames()
	for i in 15 * Engine.physics_ticks_per_second:
		me.global_position.x += FAST / Engine.physics_ticks_per_second
		me.global_position.y = main.city.height(me.global_position.x, -450.0) + 1.5
		await get_tree().physics_frame
	var most := 0
	var all := 0
	for step: int in main.city.roads_found:
		if step >= from:
			most = maxi(most, main.city.roads_found[step])
			all += main.city.roads_found[step]
	print("PUTWALKERS PW3 %d streets found out about on the way, %d at most in one step (%d)" % [all, most, ROADS_MOST])
	if most > ROADS_MOST or all == 0:
		failed.append("PW3")


## PW4, over the two footways of a bridge with no other pavement out yet: some 300 places each, side by side all the way, and the longer
## second reach makes 29,000 pairs of them (a player coming along the street of PW3 has just that).
func _net() -> void:
	var net := WalkNet.new()
	var city: Node = main.city
	var loops: Array = city.bridge_walks().map(func(w: Array) -> Array: return w[1])
	await get_tree().physics_frame
	await net.build(city, loops, ambient.NET_STEP_USEC)
	var longest: float = net.longest / 1000.0
	print("PUTWALKERS PW4 the walkers' map of %d pavements, %d places, %d crossings, built in %d slices, the longest %.1f ms (under %.0f)" % [loops.size(), net.points.size(), net.crossings, net.slices, longest, SLICE_MOST])
	if longest >= SLICE_MOST or net.points.is_empty():
		failed.append("PW4")


## TRIES places tried around `me`, each both ways in the same step. Returns how many were put on a deck.
func _at(where: String, me: Node3D) -> int:
	var city: Node = main.city
	var loops: Array = city.pavement_loops().filter(func(l: Array) -> bool: return l.size() > 2)
	var kinds: Array = ambient._ids("npc")
	var old_way: bool = ambient.put_whole
	var dice := 1 if "--putwalkers-break=dice" in OS.get_cmdline_user_args() else 0
	var taken := 0
	var decks := 0
	var most_no := 0
	var over := 0
	var other := 0
	var spent := [0, 0]
	for i in TRIES:
		if i % 20 == 0:
			await get_tree().physics_frame
		var loop: Array = loops[(i * 7) % loops.size()]
		var near := 10.0 if i % 2 == 0 else float(ambient.WALKER_NEAR)
		var got: Array = []
		for way in 2:
			ambient.put_whole = old_way or way == 1
			seed(9000 + i + dice * way)
			var before: int = city.walk_line_points
			var began := Time.get_ticks_usec()
			var put: bool = ambient._put_walker(main, city, loop, [me.global_position], kinds, near, null, 0)
			spent[way] += Time.get_ticks_usec() - began
			var points: int = city.walk_line_points - before
			var said: Array = [put]
			if put:
				var node: Node3D = ambient.walkers.pop_back()["node"]
				said.append_array([node.global_position, node.path.duplicate(), node.path_i])
				if way == 0 and city.on_deck(node.global_position + Vector3.DOWN * 0.95):
					decks += 1
				node.free()
			if way == 0:
				taken += int(put)
				if put:
					over += int(points > loop.size() + 2)
				else:
					most_no = maxi(most_no, points)
			got.append(said)
		other += int(got[0] != got[1])
	ambient.put_whole = old_way
	print("PUTWALKERS at %s: %d pavements, %d places tried, %d taken (%d on a deck)" % [where, loops.size(), TRIES, taken, decks])
	print("PUTWALKERS at %s: PW1 a place turned down worked out %d places at most, %d taken ones worked out more than their line; PW2 %d answers differ from the old way; %.1f ms, the old way %.1f" % [where, most_no, over, other, spent[0] / 1000.0, spent[1] / 1000.0])
	if (most_no > 2 or over > 0 or taken == 0 or taken == TRIES) and not "PW1" in failed:
		failed.append("PW1")
	if other > 0 and not "PW2" in failed:
		failed.append("PW2")
	return decks
