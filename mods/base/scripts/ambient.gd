extends Node
## Ambient life: pedestrians on the pavements and traffic on the roads.
## This is an ordinary script mod. It reads two rules (base:pedestrians and
## base:traffic) and keeps that many walkers and cars alive near the players.
## Set either rule to 0 to switch it off. Only the host runs the logic.
##
## Walkers use the pavement loops of the loaded blocks. Cars drive the road grid
## between blocks, keep right, and pick a new direction at each junction.
##
## Drivers are not all alike. Each car is given a driver from a mod's drivers/ folder
## (see mods/base/drivers/README.md): how fast they go for the road, how they take a
## corner, whether they stop dead at a stop line or roll up to it, how long they wait.
## The road says how fast is usual (a block file's "road_speed"), a vehicle file can say
## it is slower or quicker than most ("traffic_speed"). At a painted stop line cars stop,
## and cross one at a time in the order they arrived.
## Stealing a traffic car works: once a player is driving it, it stops being traffic.
## A car that cannot get past something backs up and goes round it; one that is stuck
## for good is quietly removed when no player is near.
##
## Ways (the roads of a map that lie anywhere: core/ways.gd) are driven too. A car keeps
## to one of its lanes (lane 0 is the kerb lane; a way's lanes, median and one-way are in
## its data), follows its bends from place to place without slowing for them, goes only
## in the order of a one-way run's places, and takes a ramp off and on as it takes any
## other turning. Where ways meet, the lesser road gives way (city.line_at says
## "give_way") and its line stands clear of the wider road. On a bridge it is put on the
## deck and looks along the deck: city.road_height() says how high the road is, where
## city.height() knows only the land.

const People := preload("res://core/people.gd")
const CORNER := 4.5             # metres per second through a junction
const LINE_AT := 11.6           # a stop line is this far from the middle of its junction (painted by core/city.gd)
const BOX := 9.5                # a car nearer the middle of a junction than this is in it
var wait_from_record := not OS.get_cmdline_user_args().has("--wait-old")   # (--wait-old: the line where it was before the junctions' records: 4.50 to 4.82 m outside the mouth on region.json, Iteration 189)
var wait_at_mouth := OS.get_cmdline_user_args().has("--wait-at-mouth")    # (--wait-at-mouth: a drawn junction's line at its mouth, a car waiting on its surface: tools/tighten.gd's "waiting" must fail)
const HAIRPIN_R := 6.0          # metres: the arc a car drives round a turning that doubles back (a way's 135-degree corner); its top touches the inside corner's kerb (5 was tried: the cars could not hold it)
const HAIRPIN_WIDE := 0.6       # metres left of its lane's middle a car comes up to such a turning, swinging wide as a driver does (the arc's top then clears the inside corner's kerb)
const HAIRPIN_LOOK := 6.0       # metres ahead along that arc it steers for
const CAR_HALF := 2.2          # metres from a car's middle to its nose: a longer vehicle is measured from its ends past this (_off)
const SLOWING := 2.2           # how hard a driver plans to slow, in metres a second each second
const SLOW_FROM := 22.0         # by this far from the middle of a junction a car is down to cornering speed
const WAIT_LIMIT := 9.0         # seconds at a stop line before going anyway (something has stopped in the junction)
const GIVE_WAY_LIMIT := 25.0    # ...and at a give-way line, where the main road can be busy for a while
const GAP := 3.5                # seconds: a car at a line does not pull out in front of traffic this near that will not stop
const AMBER_STOP := 3.0         # on amber a driver stops if slowing this hard (metres a second each second) is enough; otherwise carries on
const ACROSS_LIMIT := 12.0      # seconds a car turning across oncoming traffic waits for a gap before edging out anyway
const STRANDED_MOST := 9.0      # seconds from its light leaving green that a car left in the junction is waited for by the next green (amber 3 s and all red 1.5 s, then some 4 s of the green)
const STAY_ON := 3.0            # on a main road, carrying straight on is this many times likelier than each turning
const DRIVER := {"speed": [1.0, 1.0], "corner": 1.0, "stop": "full", "pause": [0.5, 1.0], "gap": 1.0, "wet": {"speed": 0.85, "gap": 1.4}, "temper": [0.0, 0.0], "rage": {}}     # when no mod has any drivers
const CAR_NEAR := 45.0          # cars appear at least this far from every player...
const CAR_SEEN_NEAR := 100.0    # ...and at least this far where a player is looking with nothing in between (nobody watches one appear)
const VIEW_HALF := 65.0         # degrees either side of where a player faces that count as looking
const CAR_STARTS_AT := 6.0      # metres a second a new car is already doing, along its road
const CAR_FAR := 140.0          # ...and no farther than this from one of them
const CAR_GONE := 175.0         # cars this far from every player are removed
const WALKER_NEAR := 28.0       # people appear at least this far from every player (nobody pops up beside you)...
const WALKER_FAR := 110.0       # ...and no farther than this from one of them
const WALKER_SEEN_NEAR := 60.0  # ...and at least this far where a player is looking with nothing in between (Iteration 242: they used to appear 28 m off in plain view)
const WALKER_GONE := 150.0
const CAR_SPACING := 80.0       # quiet roads stay quiet: at most one car for this many metres of road nearby
const STUCK_AFTER := 5.0        # seconds not moving before a car backs up and goes round
const HONK_AFTER := 2.0         # seconds held up by something that is not traffic before a driver may sound the horn
const GIVE_UP_AFTER := 30.0     # seconds not moving before a car nobody is near is removed
# Item 786: backing up looks behind. A wheel this near the asphalt's edge where it will be BACK_LOOK s on
# straightens the wheel; nearer than BACK_CUT, and getting nearer, the reverse ends. The dodge after keeps the
# car's side DODGE_MARGIN inside the asphalt.
const BACK_LOOK := 0.5
const BACK_STRAIGHT := 1.5
const BACK_CUT := 0.4
const DODGE_MARGIN := 0.4
# A wreck in the lane (or anything else standing there that is not traffic: a car left by a
# player, a van on its roof). A car sees it by where it lies on the road, not by a look along
# its own nose (which missed a van lying half over the middle line, and four cars ran into it).
const WRECK_LOOK := 70.0        # metres ahead along its stretch a car looks for one
const WRECK_SHORT := 8.0        # metres from its nose to the wreck a car waits, when it cannot go round yet (more than a car's length, and room to turn out)
const WRECK_PASS_FROM := 30.0   # metres short of it a car starts round, if the way is clear
const WRECK_CLEAR := 0.7        # metres it leaves between itself and the wreck as it goes by, at the least...
const WRECK_ROOMY := 1.5        # ...and this much where the road is wide enough
const WRECK_TURN_OUT := 2.4     # metres it needs ahead for each metre it must move aside, so it waits that far back (at least WRECK_SHORT)
const WRECK_ROUND_SPEED := 6.0  # metres a second going round
const WRECK_CREEP := 2.0        # ...and while it is still not out far enough to clear it, near it
const WRECK_ROUND_LOOK := 5.0   # metres ahead it steers for while going round (10 elsewhere): it turns out sooner
const WRECK_STILL := 1.5        # anything slower than this (m/s) counts as standing
const WRECK_LEFT := 4.0         # seconds a car that is not a wreck must have stood to be gone round (a player's stopping for a moment is waited behind)
const WRECK_QUEUE_ZONE := 30.0  # metres from the middle of the junction ahead in which a standing car that is not a wreck is queued behind, as at its line
var see_wrecks := not OS.get_cmdline_user_args().has("--wreck-blind")   # (--wreck-blind: the old way, a look along the nose only: tools/wreck.gd must fail)
# Where cars are put on and taken off (item 64): mods/base/traffic/reach.json, the constants
# above when no mod has one. --reach-old: as before item 64, fixed radii, no fading, a car in
# plain view taken away at CAR_GONE (tools/popin.gd must FAIL).
var reach_old := OS.get_cmdline_user_args().has("--reach-old")
var reach := {"near": CAR_NEAR, "seen_near": CAR_SEEN_NEAR, "far": CAR_FAR, "gone": CAR_GONE, "ahead_secs": 0.0, "most_speed": 0.0, "gone_seen": CAR_GONE, "fade_in": 0.0, "fade_out": 0.0, "wreck_secs": 60.0, "wrecks_most": 8.0, "ahead_from": 8.0, "ahead_picks": 4.0, "ahead_far": 100.0, "ahead_each": 2.0, "physics_from": 0.0, "physics_back": 0.0, "physics_lead": 1.0, "bus_far": CAR_FAR, "bus_gone": CAR_GONE, "think_far": 0.0, "think_every": 1.0, "think_junction": 25.0, "think_far2": 0.0, "think_every2": 1.0}
var _was_at: Dictionary = {}    # player -> where they were at the last look, for their speed
var _moving: Dictionary = {}    # player -> metres a second, flat, over the last look
var anchor_speed := 0.0         # the fastest player's speed at the last look, metres a second (what the radii grew by)
# Drivers ahead of a traveller (item 246; walaby, 2026-12-07: "id love to see more drivers"): a
# player going faster than reach.json's ahead_from has new cars put on the road the way they are
# going (the most ahead of ahead_picks stretches tried), up to ahead_far metres further out than
# elsewhere, and up to ahead_each a look; and a way's room for cars counts its lanes (a motorway of
# two each way has room for twice a street's). road_old: as before (tools/road_life.gd --roadlife-old).
var road_old := false
var anchor_heading := Vector3.ZERO      # the fastest player's way over the ground at the last look (unit, or zero)
var anchor_at := Vector3.ZERO           # ...and where they were

# People on foot by the hour (Iteration 266, the people's day, T2; core/hours.gd). Breaks for
# tools/hours.gd --hours=people: --hours-flat (the curve ignored: the number at 13:00 at every
# hour) and --hours-free-in-view (the old way: the ones over the number freed at once, in view).
const Hours := preload("res://core/hours.gd")
# And by the weather (Iteration 287, Part 8, WS5): the record's on_foot and cars times the hour's
# share, never over the rule's number (R5), nobody freed in view (R6, as for the hour). Clear is 1.
const Weather := preload("res://core/weather.gd")
const ViewCone := preload("res://core/view_cone.gd")
## Item 291: --view-old, the view test by the body's facing as before (tools/far_sky.gd must FAIL).
var view_old := OS.get_cmdline_user_args().has("--view-old")
const EYE_CLEAR := 2.0          # metres out from a camera that its line of sight starts (popin: a motorway lamp beside the camera hid every car ahead)
const HIDE_SHORT := 4.0         # metres: something solid this near the car (the road under it, a kerb beside it) does not hide it
# Item 342: from the jet over the motorway, a car put on below a way deck 500 m ahead showed under the
# deck's edge (lines to 1.0 and 2.4 m up met the deck, one to its wheels did not), and another 430 m
# ahead was "hidden" by a lamp post 8 m in front of it: each came in sight drawn whole. So lines to its
# wheels (LOW_LOOK up) and to its two sides (SIDE_LOOK out, across the line of sight) are tried too: a
# thin post cannot stand in front of both sides. --low-old: not (tools/popin.gd's staged cases FAIL).
const LOW_LOOK := 0.4
const SIDE_LOOK := 1.0
var low_old := OS.get_cmdline_user_args().has("--low-old")
const TAKE_EACH := 3            # at most this many taken off each look (every half second) when the hour wants fewer
const TAKE_LOOKS := 12          # ...out of this many, the farthest first, looked at to see whether a player can see them
var hours_flat := OS.get_cmdline_user_args().has("--hours-flat")
var free_in_view := OS.get_cmdline_user_args().has("--hours-free-in-view")
var blind_back := OS.get_cmdline_user_args().has("--traffic-break=blindback")     # made fault (item 786): a stuck car backs up blind and dodges its full 3.4 m, as before
var home_break := OS.get_cmdline_user_args().has("--home-break=view")      # made fault (item 610): nobody goes in at their own place in sight, as before
## Item 399: tools/alive.gd --alive=crowd --alive-break=crowd sets it: the districts' "crowd" unread,
## one number each for the whole map as before.
var crowd_old := false

# Cruisers by the hour (Iteration 266, Part 5, T7): of the traffic's cars, hours/police.json's
# "cruisers" at the clock's hour are patrol cars (its "cruiser" vehicle), out of the Traffic
# rule's number, not on top of it. The whole part of the share is always out; the part of one
# is the odds of one more, settled again only when the last patrol has left (not every tick).
# None with the Police rule at 0 or the rule base:town_hours off (today's game had no patrol).
# The police script makes a patrol that sees a crime the first unit of the response.
# Break for tools/hours.gd --hours=police: --hours-no-cruisers (the curve ignored: none).
var PATROL_CAR := "base:police_car"
var no_cruisers := OS.get_cmdline_user_args().has("--hours-no-cruisers")
var _patrol_roll := randf()

# Wrecks of traffic (pool P53, 2026-12-07): until then a wreck stayed until its block was put
# away, so a player who stayed in one block and kept setting traffic alight piled them up without
# end (tools/blaze.gd: 4 more a minute). Now reach.json's wreck_secs after it was wrecked, once
# burnt out, it is taken away when no player can see it; and over wrecks_most at once the oldest
# goes even in view, faded as traffic is. A wreck a player gets into is theirs, and stays.
# --wrecks-kept: the old way (tools/blaze.gd must FAIL B3).
var wrecks: Array = []          # [{node, at}] traffic cars wrecked, oldest first
var wrecks_kept := OS.get_cmdline_user_args().has("--wrecks-kept")

var walkers: Array = []         # [{node, from, age}]
var on_foot: Array = []         # drivers put out of their cars: people on foot who are not counted against the pedestrians rule
var cars: Array = []:           # [{node, a, b, from, wait}] (this and the four below: whoever asks waits for the drivers' thinking to be done, _settle)
	get:
		_settle()
		return cars
var join_lanes := true          # false only for tools/ramp_join.gd --rampjoin-break=ambient-lane (the old lane on a join, to show its check fails)
var join_aim := true            # false only for tools/ramp_join.gd --rampjoin-break=ambient-aim (a join's lane taken at the car, not its aim: item 730)
var stats := {"honks": 0, "walker_moved": 0.0, "car_moved": 0.0, "walkers_seen": 0, "cars_seen": 0, "walker_avg_speed": 0.0, "went_round": 0, "gave_up": 0,
	"stops": 0, "rolled": 0, "went_anyway": 0, "ran_line": 0, "past_line": 0.0, "drivers": {},
	"gave_way": 0, "gave_way_stood": 0, "through": 0, "through_slowest": INF, "through_share": 0.0,
	"lights_green": 0, "lights_amber": 0, "lights_red": 0, "red_stops": 0, "red_wait": 0.0, "red_longest": 0.0, "red_past": 0.0,
	"across": 0, "across_waited": 0, "across_went_anyway": 0,
	"way_cars_sent": 0, "deck_spawns": 0, "deck_spawn_off": 0.0, "wrong_way": 0, "against": 0, "under_deck": 0, "deck_low": INF}:
	get:
		_settle()
		return stats
var _at_lights: Dictionary = {}:  # cars (nodes) standing at a red light, or in the queue behind one: they are not stuck
	get:
		_settle()
		return _at_lights
var _queues: Dictionary = {}:   # junction -> the cars standing at its stop lines, first come first
	get:
		_settle()
		return _queues
var _crossing: Dictionary = {}: # junction -> the car that has been let across and is still in it
	get:
		_settle()
		return _crossing
var _xings: Node = null         # the railroad crossings (mods/base/scripts/crossings.gd, item 789), found at the first drive
var box_old := OS.get_cmdline_user_args().has("--lights-box-old")      # item 775's made fault: the old light hold (any car moving in the box holds a green car, 4 s then it goes anyway), for tools/junction_traffic.gd to fail on
var stranded_wait := not OS.get_cmdline_user_args().has("--lights-no-stranded")      # a car let go by a green light waits for one the last phase left in the junction (--lights-no-stranded turns it off, for tools/junction_traffic.gd to fail on)
var median_barriers := true     # no left turn across a median with a barrier (_choices; tools/way_traffic.gd turns it off to show its check fails)
var _timer := 0.0
var _warmup := 1.0
var draw_ignored := false       # tests only (tools/hours.gd --hours=where --hours-nodraw): pavements picked at random, the break
const PUT_STEP_USEC := 8000       # item 653: what one physics step may spend putting walkers out
var put_old := OS.get_cmdline_user_args().has("--walkers-put-old")     # (item 653's break: the whole batch in one step)
var _owed := 0
var _owed_ctx := {}
var _put_frame := -1            # item 653, run 2: the physics step the walker puts below were spent in
var _put_usec := 0              # and what putting walkers out has cost in that step so far, every put added up
var _settling := 6              # the first few ticks fill the streets at once, near and far, before anyone has looked round
var _sizes_of: Dictionary = {}  # junction -> (how far from its middle its lines are, how near its middle a car counts as in it)
# A single-lane roundabout (a way named roundabout_*, closed and one-way; item 774, the spec
# staging/claude_pc/spec_west_roundabouts.md): its places are 7 m apart round a 17.5 m lane, nearer than
# the 9 m a car moves on before a place and the 10 m it looks ahead, so it steered for the place after
# next, settled on a smaller circle and drove onto the island. On a ring a car aims RING_LOOK along the
# lane's own arc, moves on only once past a place, takes the exit it chose coming on, and dodges outward.
const RING_LOOK := 5.5          # metres along the ring's arc a car aims ahead of itself
const RING_DROP := 3.5          # m/s under its leader's pace a car overlapping it on a ring drops to, until there is room (item 774, run 8)
const RING_OUT_AT := 5.0        # metres before its exit's place a car turns off the ring onto its exit
var _rings: Dictionary = {}     # way index -> {"c": the ring's middle (x, z), "r": its lane's middle radius, "index"}
## `--bus-break=gap` (item 818): a bus ignores the traffic car in front, both the room to it and its look at it (tools/bus.gd --bus-lead, the sweep's `busside`, must FAIL)
var bus_gap_break := OS.get_cmdline_user_args().has("--bus-break=gap")
var turnin_break := OS.get_cmdline_user_args().has("--traffic-break=turnin")      # tests only (tools/bus.gd --bus-turn, item 830): a car at a give-way line turning into the road traffic is coming along takes no more room than one crossing it
var rbt_break: Array = []       # tests only (tools/roundabout_traffic.gd), every --rbt-break= given: "aim" drives the rings as before item 774; "lap" passes the chosen exit once; "look" starts _ahead's look at the stretch's height alone; "mouth" lets a car on from an arm with one leaving by it; "exit" turns a longer vehicle off the ring where a car turns off; "behind" steers by pure pursuit even with the ring's aim behind the car; "faceoff" lets a ring's leaver stand for the car held at its arm's entering line; "limit" lets the line's patience send a car on with a leaver in its mouth; "abreast" lets two cars level on a ring both lead (no tie, the old overlap floor, the follower only held to the leader's pace)


func _ready() -> void:
	_dice.seed = randi()
	_last_hook = AfterHooks.new()
	_last_hook.name = "TrafficThinks"
	_last_hook.then = _think_ahead
	Hooks.add_child.call_deferred(_last_hook)        # (deferred: after every script mod's node, so it steps after them and before the city)
	Hooks.on("driver_put_out", _took_to_the_street)
	Hooks.on("vehicle_crashed", _rammed)
	PATROL_CAR = str(Hours.file("police").get("cruiser", PATROL_CAR))
	if not reach_old:
		var file: Dictionary = Mods.data_by_id("traffic").get("base:reach", {})
		for key in reach:
			reach[key] = float(file.get(key, reach[key]))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rbt-break="):
			rbt_break.append(arg.get_slice("=", 1))
	if OS.get_cmdline_user_args().has("--think-all"):       # (perf/overnight's switch: every car decides every step, as before)
		reach["think_every"] = 1.0
	if OS.get_cmdline_user_args().has("--traffic-think-old"):     # (item 654's break: no far tier, and the blocker's full scan)
		reach["think_every2"] = 1.0
	if OS.get_cmdline_user_args().has("--reach-wide"):      # (item 373's break: the radii before it, 45 to 140 m made, 175 m removed)
		reach["near"] = CAR_NEAR
		reach["far"] = CAR_FAR
		reach["gone"] = CAR_GONE


## A radius of reach.json at the speed the fastest player is going.
func _r(key: String) -> float:
	return float(reach[key]) + float(reach["ahead_secs"]) * minf(anchor_speed, float(reach["most_speed"]))


## The patrol cars among the traffic now.
func patrols() -> Array:
	return cars.filter(func(c): return is_instance_valid(c["node"]) and c["node"].has_meta("patrol")).map(func(c): return c["node"])


## How many of the traffic's cars are to be patrols at the clock's hour (see PATROL_CAR above).
func cruisers_wanted() -> int:
	if no_cruisers or not Hours.keeps() or float(Rules.get_value("base:police", 1.0)) <= 0.0:
		return 0
	var share := maxf(0.0, Hours.share("police", "cruisers", float(Rules.get_value("base:time_of_day", 13.0))))
	var out := not patrols().is_empty()
	if _had_patrol and not out:
		_patrol_roll = randf()          # the last patrol has left: the odds are settled again
	_had_patrol = out
	var n := int(floor(share)) + (1 if _patrol_roll < share - floor(share) else 0)
	# The shift change (T8c): for the file's "lasts" after each of its hours, "units" fewer
	# (the patrols over the number drive off where nobody sees them, below).
	var shift := Hours.shift_at(float(Rules.get_value("base:time_of_day", 13.0)))
	if not shift.is_empty():
		n = maxi(0, n + int(shift.get("units", 0)))
	stats["cruisers_wanted"] = n
	stats["cruisers"] = patrols().size()
	return n


var _had_patrol := false


## A patrol taken out of the traffic by the police (it answers a crime now): no longer one of
## the traffic's cars, so it is neither driven nor put away from here, and a new one may come.
func let_go(node: Node) -> void:
	for c in cars.duplicate():
		if c["node"] == node:
			cars.erase(c)
	if is_instance_valid(node) and node.is_in_group("patrols"):
		node.remove_from_group("patrols")


## Takes a traffic car off the road: at once when no player can see it, or faded out on
## every machine when one can (the host frees it when the fade is done). Item 291: unless --view-old,
## a car a player can see is not taken off at all (false): it drives on until nobody sees it.
## Item 291, for the tests (tools/far_sky.gd): the last few traffic vehicles taken away, [place, why].
var gone_log: Array = []
var put_log: Array = []          # ...and the last few put on: [place, the view test's metres (inf: unseen), msec]
func note_gone(node: Node, why: String) -> void:
	if node is Node3D:
		gone_log.append([(node as Node3D).global_position, why])
		if gone_log.size() > 40:
			gone_log.pop_front()


func _retire(main: Node, c: Dictionary) -> bool:
	var node: Node = c["node"]
	if not view_old and not reach_old and _in_view(main, node.global_position) < INF:
		stats["kept_in_view"] = int(stats.get("kept_in_view", 0)) + 1
		return false
	cars.erase(c)
	if not view_old:
		note_gone(node, "retired")
		node.queue_free()
		return true
	if reach_old or float(reach["fade_out"]) <= 0.0 or _in_view(main, node.global_position) == INF or not node.has_method("fade_away"):
		node.queue_free()
		return true
	node.autopilot = false
	node.in_throttle = 0.0
	node.fade_away.rpc(float(reach["fade_out"]))
	stats["faded_out"] = int(stats.get("faded_out", 0)) + 1
	return true


## Wrecks of traffic taken away by their rule (see `wrecks` above): past wreck_secs and burnt
## out, when nobody can see it; over wrecks_most, the oldest burnt out one, faded if it is seen.
func _clear_wrecks(main: Node) -> void:
	wrecks = wrecks.filter(func(w): return is_instance_valid(w["node"]) and not w["node"].is_queued_for_deletion() and int(w["node"].driver_id) == 0 and w["node"].fade <= 0.0)
	stats["wrecks"] = wrecks.size()
	if wrecks_kept:
		return
	var now := Time.get_ticks_msec()
	var faded := false
	for w in wrecks.duplicate():
		var v: Node = w["node"]
		if v.fire == 1:
			continue                  # (alight: it bursts first)
		var over: bool = wrecks.size() > int(reach["wrecks_most"])
		if not over and now - int(w["at"]) < int(float(reach["wreck_secs"]) * 1000.0):
			continue
		if _in_view(main, v.global_position) == INF:
			wrecks.erase(w)
			v.queue_free()
			stats["wrecks_cleared"] = int(stats.get("wrecks_cleared", 0)) + 1
		elif over and not faded and v.has_method("fade_away") and float(reach["fade_out"]) > 0.0:
			faded = true              # (one a look: the oldest seen)
			wrecks.erase(w)
			v.fade_away.rpc(float(reach["fade_out"]))
			stats["wrecks_faded"] = int(stats.get("wrecks_faded", 0)) + 1


## A driver put out of their car (core/vehicle.gd) is somebody on foot from then on: once
## they have stopped running they walk the nearest pavement, and they are put away with
## everyone else when no player is near.
func _took_to_the_street(info: Dictionary) -> void:
	var person: Node = info.get("driver")
	var main := get_tree().current_scene
	if person == null or main == null or not multiplayer.is_server():
		return
	stats["put_out"] = int(stats.get("put_out", 0)) + 1
	var best: Array = []
	var best_i := 0
	var best_d := INF
	for loop: Array in main.city.pavement_loops():
		for i in loop.size():
			var d: float = (loop[i] - person.global_position).length()
			if d < best_d:
				best_d = d
				best = loop
				best_i = i
	if not best.is_empty():
		person.path = best.duplicate()
		person.path_i = best_i
	# Left to themselves they run straight away from where the car was, which, once they
	# have tumbled on along the road, is down the road in front of whatever is following.
	# So they make for the nearest pavement on the side they were thrown out on.
	var car: Node3D = info.get("vehicle")
	if car != null and person.has_method("make_for"):
		var side: Vector3 = (person.global_position - car.global_position) * Vector3(1, 0, 1)
		var kerb = null
		var kerb_d := INF
		for loop: Array in main.city.pavement_loops():
			for i in loop.size():
				var p: Vector3 = Geometry3D.get_closest_point_to_segment(person.global_position, loop[i], loop[(i + 1) % loop.size()])
				var to: Vector3 = (p - person.global_position) * Vector3(1, 0, 1)
				if to.dot(side) > 0.0 and to.length() < kerb_d:
					kerb_d = to.length()
					kerb = p
		if kerb != null and kerb_d < 40.0:
			person.make_for(kerb)
			stats["sent_to_the_kerb"] = int(stats.get("sent_to_the_kerb", 0)) + 1
	on_foot.append(person)


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	_may_think = false
	if main == null or not multiplayer.is_server() or not main.get("in_game"):
		_settle(false)
		return
	var settling := Time.get_ticks_usec()
	_settle()
	var settled := (Time.get_ticks_usec() - settling) / 1000.0
	if _warmup > 0.0:
		_warmup -= delta
		return
	_timer -= delta
	if _timer <= 0.0:
		_timer = 0.5
		var kept_began := Time.get_ticks_usec()
		_keep_population(main)
		stats["keep_ms"] = float(stats.get("keep_ms", 0.0)) + (Time.get_ticks_usec() - kept_began) / 1000.0      # what keeping the street full costs, for the tests (tools/longdrive.gd)
	if _owed > 0:
		_put_owed(main)
	var began := Time.get_ticks_usec()
	_ghosts(main, delta)
	stats["drive_ms"] = float(stats.get("drive_ms", 0.0)) + settled + (Time.get_ticks_usec() - began) / 1000.0      # what the driving costs the main thread, for the tests (with _think_ahead's)
	_may_think = true                # (the script mods after this one first; then _think_ahead)


# --- The drivers think on another core (item 374) ---
#
# What the drivers decide took 1.7 ms of every physics step on the one core every script shares. Now a step
# goes like this, on the host:
#   1. first thing, _settle: what the drivers decided since the last step is done. Their pedals and wheels are
#      set, their horns blown, a car that reached its junction is moved on to its next road.
#   2. the population is kept, and every other script mod has its step.
#   3. _think_ahead, last of the script mods: what the drivers can see is copied (each vehicle's place and speed
#      into a Seen, the people on foot into the grid, the roads each car is on into Roads, one look ahead along
#      each car's lane), and _think is given to a WorkerThreadPool thread.
#   4. the city, the trains, the cars and the people have their step on the main thread meanwhile.
# So a decision reaches the pedals one step (1/60 s) later than it did.
#
# The rule that keeps it safe: while the thread thinks, `cars` and its entries, `stats`, `_queues`, `_crossing` and
# `_at_lights` are the thread's. Anything on the main thread that asks for one of them (another script, a check) waits
# for it to finish (_settle in their getters), and what it decided is done first. The thread reads no node, no physics
# and nothing of the city: `node` in an entry is only compared, never read. What needs those (backing up, choosing a
# road, a person asked to step aside, giving up) is left in _orders for _settle. A bus asks its service as it drives,
# so buses are thought about on the main thread, before the others.
const AfterHooks := preload("res://core/after_hooks.gd")
var _last_hook: Node = null
var _may_think := false
var _task := -1                  # the WorkerThreadPool task thinking now, or -1
var _job: Dictionary = {}        # what it was given: {"who": entries, "all": Seens, "city": Roads, ...}
var _orders: Array = []          # what is left for the main thread, in order: [what, entry, ...]
var _seen: Dictionary = {}       # vehicle's instance id -> its Seen
var _roads := Roads.new()
var _dice := RandomNumberGenerator.new()     # (the thread's own: randf()'s is the main thread's)
var _think_frame := 0            # the physics step being thought about
var think_on_main := OS.get_cmdline_user_args().has("--traffic-think=main")     # tests: the same thinking, on the main thread
var think_stall := 0             # tests only: every thinking takes this many ms longer
var think_fault := false         # tests only (tools/traffic_thinks.gd --thinks-break=node): the thread reads the car itself, which may be gone


## A vehicle as the drivers see it: what _think reads of it, copied on the main thread, and what it decides.
class Seen:
	var node                     # the vehicle: for comparing with, never read on the thread
	var id := 0
	var frame := -1
	var kind := ""
	var def_id := ""
	var body_size = null
	var max_steer := 0.5
	var global_transform := Transform3D.IDENTITY
	var global_basis := Basis.IDENTITY
	var global_position := Vector3.ZERO
	var linear_velocity := Vector3.ZERO
	var autopilot := false
	var driver_id := 0
	var wrecked := false
	var wet_open := 0.0
	var _bumped := 0
	var moved_ms := 0            # when it last moved (_stopped_cars)
	var ahead = null             # what its look along the lane met (_ahead), and its instance id
	var ahead_id := 0
	var to_x := INF              # metres to a shut railroad crossing's line
	var in_steer := 0.0
	var in_throttle := 0.0
	var in_brake := 0.0
	var decided := false         # the three above are the driver's, to be given to the vehicle
	var honk := 0.0
	const NOWHERE := Vector2i(-99999, -99999)
	var ka := NOWHERE            # the roads last learnt for it (_learn_roads): from ka to kb, on to kn
	var kb := NOWHERE
	var kn := NOWHERE
	var look_at := Vector3.INF   # the place, way and reach of its last look, and that look's three points (_ahead)
	var look_z := Vector3.ZERO
	var look_reach := -1.0
	var look_pts := PackedVector3Array()
	func honk_for(secs: float) -> void:
		honk = secs


## What the drivers know of the roads: the city's own answers to the questions _think asks, under the same names, kept
## for the stretches the traffic is on (`learn`, main thread) and forgotten every ROADS_KEPT steps. (The city works many of
## them out when first asked and keeps them, so a thread may not ask it.)
const ROADS_KEPT := 300
class Roads:
	const ROAD_HALF := 7.0
	const LANE := 3.5
	var lane_guard := true
	var signals: Dictionary = {}        # junction with lights -> true
	var ways:                           # (is_join, join_lane and lane_offset are asked of city.ways)
		get:
			return self
	var legs: Dictionary = {}           # Vector4i(a, b) -> {"way", "line", "first", "speed", "is_way", "phase", "shows", "join"}
	var places: Dictionary = {}         # junction -> [its place, its place on the flat, its arms]
	var lit: Array = []                 # [its leg, a, b] of each with lights at its end
	var lit_step := -1
	var missed := 0                     # questions about a road never learnt: none, or _think_ahead forgot one

	func forget() -> void:
		legs.clear()
		places.clear()
		signals.clear()
		lit.clear()

	func learn_place(city: Node, j: Vector2i) -> void:
		if not places.has(j):
			places[j] = [city.corner_pos(j), city.corner_flat(j), city.arms(j)]
			if city.signals.has(j):
				signals[j] = true

	func learn(city: Node, a: Vector2i, b: Vector2i) -> void:
		var key := Vector4i(a.x, a.y, b.x, b.y)
		var leg = legs.get(key)
		if leg == null:
			learn_place(city, a)
			learn_place(city, b)
			var way = city.way_of(a, b)
			leg = {"way": way.duplicate() if way != null else null, "line": city.line_at(a, b), "first": city.right_of_way(a, b), "speed": city.road_speed(a, b),
				"is_way": city.is_way(a, b), "phase": city.signal_phase(a, b) if signals.has(b) else -1, "shows": "", "join": null}
			if city.ways != null and city.ways.is_join(a, b):
				leg["join"] = [city.ways.join_lane(a, b, 0.0), city.ways.join_lane(a, b, 1.0)]
			legs[key] = leg
			if int(leg["phase"]) >= 0:
				leg["shows"] = city.light_for(a, b)
				lit.append([leg, a, b])

	## What the lights show now (once a step, only when they have changed).
	func look_at_lights(city: Node) -> void:
		if city.signal_step == lit_step:
			return
		lit_step = city.signal_step
		for l: Array in lit:
			l[0]["shows"] = city.light_for(l[1], l[2])

	func _leg(a: Vector2i, b: Vector2i) -> Dictionary:
		var leg = legs.get(Vector4i(a.x, a.y, b.x, b.y))
		if leg == null:
			missed += 1
			return {"way": null, "line": "", "first": false, "speed": 9.0, "is_way": false, "phase": -1, "shows": "", "join": null}
		return leg

	func corner_pos(j: Vector2i) -> Vector3:
		if not places.has(j):
			missed += 1
			return Vector3.ZERO
		return places[j][0]

	func corner_flat(j: Vector2i) -> Vector2:
		if not places.has(j):
			missed += 1
			return Vector2.ZERO
		return places[j][1]

	func arms(j: Vector2i) -> Array:
		if not places.has(j):
			missed += 1
			return []
		return places[j][2]

	func way_of(a: Vector2i, b: Vector2i): return _leg(a, b)["way"]
	func line_at(a: Vector2i, b: Vector2i) -> String: return _leg(a, b)["line"]
	func right_of_way(a: Vector2i, b: Vector2i) -> bool: return _leg(a, b)["first"]
	func road_speed(a: Vector2i, b: Vector2i) -> float: return _leg(a, b)["speed"]
	func is_way(a: Vector2i, b: Vector2i) -> bool: return _leg(a, b)["is_way"]
	func light_for(a: Vector2i, b: Vector2i) -> String: return _leg(a, b)["shows"]
	func signal_phase(a: Vector2i, b: Vector2i) -> int: return _leg(a, b)["phase"]
	func is_join(a: Vector2i, b: Vector2i) -> bool: return _leg(a, b)["join"] != null
	func join_lane(a: Vector2i, b: Vector2i, t: float) -> float:
		var j: Array = _leg(a, b)["join"]
		return lerpf(j[0], j[1], clampf(t, 0.0, 1.0))
	func lane_offset(w: Dictionary, lane: int) -> float: return CityWays.lane_offset(w, lane)


const CityWays := preload("res://core/ways.gd")


## A vehicle as the drivers see it now. (A Seen is given back as it is.)
func _look_at(v) -> Seen:
	if v is Seen:
		return v
	var id: int = v.get_instance_id()
	var s: Seen = _seen.get(id)
	if s == null:
		s = Seen.new()
		s.node = v
		s.id = id
		s.kind = str(v.get_meta("kind", v.name))
		s.def_id = str(v.get("def_id"))
		s.body_size = v.get("body_size")
		s.max_steer = float(v.get("max_steer")) if v.get("max_steer") != null else 0.5
		_size_up(s.def_id)
		_reach_of(s)
		_seen[id] = s
	s.frame = _think_frame
	s.global_transform = v.global_transform
	s.global_basis = s.global_transform.basis
	s.global_position = s.global_transform.origin
	s.linear_velocity = v.linear_velocity
	s.autopilot = v.autopilot == true
	s.driver_id = v.driver_id
	s.wrecked = v.wrecked
	s.wet_open = v.wet_open
	s._bumped = v._bumped
	s.in_steer = v.in_steer
	s.in_throttle = v.in_throttle
	s.in_brake = v.in_brake
	s.decided = false
	s.honk = 0.0
	return s


var _dims: Dictionary = {}       # vehicle kind -> its body's [width, height with its cabin or roof, length]
func _size_up(def_id: String) -> void:
	if not _dims.has(def_id):
		var def: Dictionary = Mods.defs.get(def_id, {})
		var body: Array = def.get("body", [1.8, 0.7, 4.4])
		_dims[def_id] = [float(body[0]), float(body[1]) + (float(def["cabin"][1]) if def.get("cabin") is Array else 0.6), float(body[2])]


## A traffic entry's car as the drivers see it. (An entry put in the list since the last look, by a check, is looked at now.)
func _seen_of(o: Dictionary) -> Seen:
	var s = o.get("seen")
	return s if s != null else _look_at(o["node"])


func _exit_tree() -> void:
	_settle(false)                   # (none left thinking as the program quits)
	if is_instance_valid(_last_hook):
		_last_hook.queue_free()


## Wait for the drivers' thinking, if there is any, and do what they decided. The main thread's; the thinking thread asks
## for `cars` and the rest too, and goes straight through.
func _settle(act := true) -> void:
	if _task < 0 or OS.get_thread_caller_id() != OS.get_main_thread_id():
		return
	var task := _task
	_task = -1
	var began := Time.get_ticks_usec()
	WorkerThreadPool.wait_for_task_completion(task)
	stats["think_wait_ms"] = float(stats.get("think_wait_ms", 0.0)) + (Time.get_ticks_usec() - began) / 1000.0
	stats["think_ms"] = float(stats.get("think_ms", 0.0)) + float(_job["ms"])
	stats["think_steps"] = int(stats.get("think_steps", 0)) + 1
	stats["think_off_main"] = int(stats.get("think_off_main", 0)) + (1 if bool(_job["off_main"]) else 0)
	stats["roads_missed"] = _roads.missed
	if act:
		_do_as_decided(_job)
	_job = {}
	_orders = []


func _do_as_decided(j: Dictionary) -> void:
	var main := get_tree().current_scene
	var city = main.get("city") if main != null else null
	if city == null:
		return
	for c: Dictionary in j["who"]:
		var s: Seen = c["seen"]
		var v = c["node"]
		if not s.decided or not is_instance_valid(v) or v.driver_id != 0 or v.wrecked:
			continue                     # (taken by a player, wrecked or gone since)
		v.in_steer = s.in_steer
		v.in_throttle = s.in_throttle
		v.in_brake = s.in_brake
		if s.honk > 0.0:
			v.honk_for(s.honk)
	for o: Array in _orders:
		var c: Dictionary = o[1]
		var v = c["node"]
		if not is_instance_valid(v) or v.driver_id != 0 or v.wrecked:
			continue
		match str(o[0]):
			"on":
				_move_on(city, c, c["seen"], o[2])
			"back":
				_back_up(city, c, v)
			"give up":
				_give_up(main, c, v)
			"on foot":
				_mind_walker(city, c, v, o[2], o[3], o[4], o[5])


## The last of the script mods' step: see the note above.
func _think_ahead(delta: float) -> void:
	if not _may_think or not is_physics_processing():
		return
	_may_think = false
	var main := get_tree().current_scene
	if main == null or main.get("city") == null:
		return
	var began := Time.get_ticks_usec()
	_drive(main, delta)
	stats["drive_ms"] = float(stats.get("drive_ms", 0.0)) + (Time.get_ticks_usec() - began) / 1000.0
	stats["drive_steps"] = int(stats.get("drive_steps", 0)) + 1
	if _job.is_empty():
		return
	if think_on_main or fault_walkers:
		_think(_job)
		_task = WorkerThreadPool.add_task(func() -> void: pass)       # (settled the same way, a step later)
	else:
		_task = WorkerThreadPool.add_task(_think.bind(_job), true, "traffic")


## What only the main thread can ask for a car about to be thought about: its look ahead, the crossing, the watch on it.
func _look_out(city: Node, c: Dictionary, v: Node3D, s: Seen) -> void:
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	var way = city.way_of(a, b)
	if way != null:
		_watch_way(city, c, v, way)
	s.ahead = _ahead(v, s.linear_velocity.length() * float(c["gap"]) * lerpf(1.0, c["wet_gap"], s.wet_open), city, c if way != null or city.is_way(b, c["next"]) else {}, s)
	s.ahead_id = s.ahead.get_instance_id() if s.ahead != null else 0
	s.to_x = INF
	c["x_on"] = _xings != null and _xings.any() and not c.get("flee", false)
	if c["x_on"]:
		s.to_x = _xings.stop_for(v, c["half"], s.linear_velocity.length(), c)
	if c["in"] != null:
		_sizes(city, c["in"])
	if not c.has("wb"):
		var zs: Array = v.find_children("*", "VehicleWheel3D", true, false).map(func(w): return w.position.z)
		c["wb"] = clampf(zs.max() - zs.min(), 1.5, 8.0) if zs.size() >= 2 else 2.6


## The roads this car is on and going on to, learnt for the thread, and their junctions' sizes and rings.
func _learn_roads(city: Node, c: Dictionary, s: Seen) -> void:
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	var n: Vector2i = c["next"]
	if s.ka == a and s.kb == b and s.kn == n:
		return
	s.ka = a
	s.kb = b
	s.kn = n
	s.look_reach = -1.0
	_roads.learn(city, a, b)
	_roads.learn(city, b, n)
	if c.get("came") != null:
		_roads.learn(city, c["came"], a)
	_sizes(city, b, a)
	for j: Vector2i in [a, b]:
		for m: Vector2i in city.arms(j):
			_roads.learn(city, j, m)
			_ring(city, city.way_of(j, m))
	_ring(city, city.way_of(a, b))
	_ring(city, city.way_of(b, n))


## Item 485: within a clear-out round a player wanted at rung seven (police.gd's "clear_out") nobody on
## foot and no traffic is put down.
func _cleared(at: Vector3) -> bool:
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops != null and not (cops.clear_zones as Array).is_empty() and cops.cleared(at):
		stats["cleared_refused"] = int(stats.get("cleared_refused", 0)) + 1
		return true
	return false


func _keep_population(main: Node) -> void:
	var city = main.city
	var anchors: Array = []
	for p in main.players.get_children():
		anchors.append(p.global_position)
	if anchors.is_empty():
		return

	# --- walkers ---
	var part_began := Time.get_ticks_usec()
	var parts := {}                # what this keeping cost, by part (usec), for the tests (tools/longdrive.gd)
	on_foot = on_foot.filter(func(n): return is_instance_valid(n) and not n.dead)
	for n in on_foot.duplicate():
		if _nearest(n.global_position, anchors) > WALKER_GONE:
			n.queue_free()
			on_foot.erase(n)
	walkers = walkers.filter(func(w): return is_instance_valid(w["node"]) and not w["node"].dead)
	for w in walkers.duplicate():
		if _nearest(w["node"].global_position, anchors) > WALKER_GONE:
			w["node"].queue_free()
			walkers.erase(w)
	# How many by the hour (Iteration 266, the people's day, R5): the rule's number is the
	# number at 13:00, times hours/people.json's on_foot at the clock's hour, never above it.
	var rule_walkers := int(Rules.get_value("base:pedestrians", 0))
	var share := 1.0 if hours_flat else Hours.share("people", "on_foot", float(Rules.get_value("base:time_of_day", 13.0)))
	var sky := Weather.now()
	share *= float(sky.get("on_foot", 1.0))
	stats["weather_on_foot"] = float(sky.get("on_foot", 1.0))
	# And by the district the players are in (item 399): its "crowd" "walkers", which may go over the
	# rule's number in a busy one (the squares, the college), never over the busiest district's.
	var crowd := crowd_here(city, anchors)
	var crowd_top := crowd_most()
	stats["crowd"] = crowd
	var want_walkers := mini(roundi(rule_walkers * share * crowd.x), roundi(rule_walkers * maxf(1.0, crowd.x)))
	stats["walkers_share"] = share
	# The people a bus service has waiting at its stops or riding (mods/base/scripts/buses.gd) are
	# out on foot too, and count against the rule: the service makes room before it puts any.
	var carried := _carried()
	stats["people_wanted"] = want_walkers
	want_walkers = maxi(0, want_walkers - carried)
	_want_walkers = want_walkers
	# A host turning the rule down by hand: gone at once, as ever (R6 leaves that alone).
	while not walkers.is_empty() and walkers.size() > (want_walkers if free_in_view else maxi(0, roundi(rule_walkers * crowd_top.x) - carried)):
		walkers.pop_back()["node"].queue_free()
	# The hour turned and fewer are wanted (R6): those who walk out of range are not replaced,
	# and of the rest a few at a time are taken off, the farthest first, only where no player
	# can see them. Nobody vanishes in view because the clock moved.
	if walkers.size() > want_walkers:
		var far_first := walkers.duplicate()
		far_first.sort_custom(func(x, y): return _nearest(x["node"].global_position, anchors) > _nearest(y["node"].global_position, anchors))
		var taken := 0
		for w in far_first.slice(0, TAKE_LOOKS):
			if walkers.size() <= want_walkers or taken >= TAKE_EACH:
				break
			if _in_view(main, w["node"].global_position) == INF:
				walkers.erase(w)
				w["node"].queue_free()
				taken += 1
		stats["walkers_taken_off"] = int(stats.get("walkers_taken_off", 0)) + taken
	parts["walkers gone"] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	var loops: Array = city.pavement_loops()
	parts["pavement loops"] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	var kinds := _ids("npc")
	if errands_on and not loops.is_empty():
		_errands(main, city, anchors, loops)
	parts["errands"] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	# Who walks here: the people of these streets (people.gd), each one somebody. First
	# anybody with something against a player whose street this is: they are back on it.
	var people: Node = Hooks.get_node_or_null("base_people")
	if people != null and walkers.size() < want_walkers and not loops.is_empty() and not kinds.is_empty():
		for pair in people.due():
			if walkers.size() >= want_walkers:
				break
			var theirs: Array = loops.filter(func(l): return city.cell_of(l[0]) == pair[1])
			var due_began := Time.get_ticks_usec()
			var due_before := walkers.size()
			for attempt in (8 if not theirs.is_empty() else 0):
				if _put_walker(main, city, theirs.pick_random(), anchors, kinds, WALKER_NEAR, people, int(pair[0])):
					break
			_put_spent(Time.get_ticks_usec() - due_began, walkers.size() - due_before)
	parts["walkers due (%d)" % walkers.size()] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	# A few at a time, more when the streets are far short of the rule (after a fast drive,
	# or when the rule has just been turned up), so the number is reached in seconds.
	var short := want_walkers - walkers.size()
	var batch := 0
	if short > 0 and not loops.is_empty() and not kinds.is_empty():
		batch = 12 if _settling > 0 else clampi(ceili(short / 8.0), 1, 6)
	var near_limit := 10.0 if _settling > 0 else WALKER_NEAR
	_settling = maxi(0, _settling - 1)
	stats["walkers_wanted"] = want_walkers
	# Which pavement: by its block's draw at this hour (hours/people.json's "draw"; Iteration
	# 266, T4), not at random: shops by day, homes in the evening, the pub at night.
	var weights: Array = draw_weights(city, loops) if batch > 0 else []
	# Out of doors (T8a): at the pub's closing and in the morning, some of them come out of a door.
	var doors_now: Array = out_of_doors_now() if batch > 0 else []
	# Item 653: the slots are not all put in one step. A step puts slots until it has spent PUT_STEP_USEC, and
	# the rest are owed to the next physics steps (_put_owed), whole parties at a time.
	# Run 2 (Codex, Crucible row 840): not drained here. _physics_process drains once a step, after this, with
	# what is left of the step's budget once the comebacks above are paid for (run 1 drained here and again there).
	_owed = batch
	_owed_ctx = {"city": city, "loops": loops, "anchors": anchors, "kinds": kinds, "people": people, "near": near_limit, "weights": weights, "doors": doors_now}
	parts["walkers owed (%d)" % batch] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	# --- cars ---
	# How fast the fastest player is going: at speed cars are put on and kept further out
	# (the loader reaches further ahead the same way, Iteration 135).
	var fastest := 0.0
	var heading := Vector3.ZERO
	var heading_at := Vector3.ZERO
	for p in main.players.get_children():
		if _was_at.has(p):
			var moved: Vector3 = (p.global_position - _was_at[p]) * Vector3(1, 0, 1)
			_moving[p] = moved / 0.5 if moved.length() / 0.5 < 400.0 else Vector3.ZERO      # (item 291's hand-over: where they will be)
			if moved.length() / 0.5 > fastest:
				fastest = moved.length() / 0.5
				heading = moved.normalized()
				heading_at = p.global_position
		_was_at[p] = p.global_position
	var fast := not road_old and not reach_old and fastest >= float(reach["ahead_from"]) and fastest < 400.0
	anchor_heading = heading if fast else Vector3.ZERO
	anchor_at = heading_at
	for p in _was_at.keys():
		if not is_instance_valid(p):
			_was_at.erase(p)
	anchor_speed = fastest if fastest < 400.0 else anchor_speed      # (a teleport is not a speed)
	var gone := _r("gone") + (float(reach["ahead_far"]) if fast else 0.0)      # (a car put on ahead, further out, is not taken off before it is reached)
	cars = cars.filter(func(c): return is_instance_valid(c["node"]))
	# A bus (mods/base/scripts/buses.gd) drives with the traffic, by its rules, but is not counted
	# as traffic, nor taken off by it: its service keeps its own number and takes it off itself.
	var bus_cars: Array = cars.filter(func(c): return c.has("bus"))
	cars = cars.filter(func(c): return not c.has("bus"))
	for c in cars.duplicate():
		var d_car := _nearest(c["node"].global_position, anchors)
		if not city.is_loaded(city.cell_of(c["node"].global_position)):
			note_gone(c["node"], "no ground")
			c["node"].queue_free()      # (no ground under it: it would fall)
			cars.erase(c)
		elif d_car > maxf(gone, float(reach["gone_seen"])) or (d_car > gone and (reach_old or _in_view(main, c["node"].global_position) == INF)):
			_retire(main, c)            # (past `gone` and nobody can see it; or past gone_seen, faded)
	_clear_wrecks(main)
	parts["cars gone"] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	# How many by the hour (Iteration 266, the people's day, T3): the rule's number is the number
	# at 13:00, times hours/traffic.json's cars at the clock's hour; the rushes go above it, never
	# above the rule's most. --hours-flat: the curve ignored.
	var rule_cars := int(Rules.get_value("base:traffic", 0))
	var car_share := 1.0 if hours_flat else Hours.share("traffic", "cars", float(Rules.get_value("base:time_of_day", 13.0)))
	car_share *= float(sky.get("cars", 1.0))
	# And by the district (item 399): its "crowd" "cars", never above the rule's most.
	var want_cars := mini(roundi(rule_cars * car_share * crowd.y), _cars_most())
	stats["cars_share"] = car_share
	stats["cars_by_hour"] = want_cars
	# A host turning the rule down by hand: gone at once, as ever (the most any hour and district could want).
	var cars_cap := want_cars if free_in_view else mini(roundi(rule_cars * (1.0 if hours_flat else _cars_peak()) * crowd_top.y), _cars_most())
	# (Item 291: those nobody sees, from the newest back; one in sight stays until it is out of it.)
	var over := cars.size() - cars_cap
	if over > 0:
		var newest := cars.duplicate()
		newest.reverse()
		for c in newest:
			if cars.size() <= cars_cap:
				break
			_retire(main, c)
	# The rush ends and fewer are wanted: cars that drive out of range are not replaced, and of
	# the rest a few at a time are taken off, the farthest first, only where no player can see
	# them (a car in view is not even faded: it drives on until it is out of sight or range).
	if cars.size() > want_cars:
		var far_cars := cars.duplicate()
		far_cars.sort_custom(func(x, y): return _nearest(x["node"].global_position, anchors) > _nearest(y["node"].global_position, anchors))
		var taken_cars := 0
		for c in far_cars.slice(0, TAKE_LOOKS):
			if cars.size() <= want_cars or taken_cars >= TAKE_EACH:
				break
			if _in_view(main, c["node"].global_position) == INF:
				_retire(main, c)
				taken_cars += 1
		stats["cars_taken_off"] = int(stats.get("cars_taken_off", 0)) + taken_cars
	var segments: Array = city.road_segments_near(anchors, _r("far") + city.cell_size * 0.5)
	var car_kinds := _ids("vehicle")
	var room := 0.0                # metres of road nearby (a street of the squares is a square long; a stretch of a way is as long as it is)
	for s: Array in segments:
		var lanes := 1.0
		if not road_old and city.is_way(s[0], s[1]):
			var w = city.way_of(s[0], s[1])
			lanes = maxf(1.0, (city.ways.lanes_each_way(w) * (1 if w["one_way"] else 2)) / 2.0) if w != null else 1.0
		room += city.corner_flat(s[0]).distance_to(city.corner_flat(s[1])) * lanes      # (a street is a lane each way; a way of more counts them)
	# (Item 399: a busy district's roads are busier, its cars closer together: 80 m over its "cars".)
	want_cars = mini(want_cars, int(room / (CAR_SPACING / maxf(1.0, crowd.y))))
	stats["cars_wanted"] = want_cars          # the rule, or what the roads nearby have room for
	# A patrol wanted and the traffic full (T7): the farthest car nobody can see makes room for it.
	if want_cars > 0 and cars.size() >= want_cars and patrols().size() < cruisers_wanted() and Mods.defs.has(PATROL_CAR):
		var ordinary := cars.filter(func(c): return not c["node"].has_meta("patrol"))
		ordinary.sort_custom(func(x, y): return _nearest(x["node"].global_position, anchors) > _nearest(y["node"].global_position, anchors))
		for c in ordinary.slice(0, TAKE_LOOKS):
			if _in_view(main, c["node"].global_position) == INF:
				_retire(main, c)
				stats["made_room_for_patrol"] = int(stats.get("made_room_for_patrol", 0)) + 1
				break
	# More patrols out than the hour wants (the shift change, T8c; or the odds settled lower): the
	# farthest that nobody can see goes off the road, one a look.
	var on_road: Array = patrols()
	if on_road.size() > cruisers_wanted():
		on_road.sort_custom(func(x, y): return _nearest(x.global_position, anchors) > _nearest(y.global_position, anchors))
		for p: Node3D in on_road:
			if _in_view(main, p.global_position) == INF:
				for c in cars:
					if c["node"] == p:
						_retire(main, c)
						break
				stats["patrols_off_duty"] = int(stats.get("patrols_off_duty", 0)) + 1
				break
	parts["roads near (%d)" % segments.size()] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	if not view_old and not car_kinds.is_empty():
		_hand_over(main, city, anchors, want_cars + int(reach.get("hand_extra", 4)), car_kinds)
	var ahead := anchor_heading != Vector3.ZERO
	var spawn_from: Array = city.road_segments_near(anchors, _r("far") + float(reach["ahead_far"]) + city.cell_size * 0.5) if ahead else segments
	var put := 0
	var put_most := int(reach["ahead_each"]) if ahead else 1
	if not road_old and cars.size() < want_cars / 2:
		put_most = maxi(put_most, 3)      # (the start, or a player put somewhere new: the streets fill in a few looks, not one car a look)
	if cars.size() < want_cars and not spawn_from.is_empty() and not car_kinds.is_empty():
		for attempt in 30:
			if put >= put_most or cars.size() >= want_cars:
				break
			var seg: Array = spawn_from.pick_random()
			var far_ok := _r("far")
			if ahead:
				# The stretch most ahead of the traveller of a few tried; one well ahead may be further out.
				var best := -2.0
				for i in int(reach["ahead_picks"]):
					var cand: Array = seg if i == 0 else spawn_from.pick_random()
					var mid: Vector2 = city.corner_flat(cand[0]).lerp(city.corner_flat(cand[1]), 0.5)
					var to := Vector3(mid.x - anchor_at.x, 0.0, mid.y - anchor_at.z)
					var dot := to.normalized().dot(anchor_heading) if to.length() > 1.0 else -1.0
					if dot > best:
						best = dot
						seg = cand
				if best > 0.7:
					far_ok += float(reach["ahead_far"])
			var a: Vector2i = seg[0]
			var b: Vector2i = seg[1]
			if randf() < 0.5 and city.roads.get(b, []).has(a):      # (a one-way stretch is driven in the order of its run only)
				a = seg[1]
				b = seg[0]
			if city.traffic_closed(a, b):
				continue
			if city.road_broken(a, b):      # (item 268: a sheer drop in it, the metro cut by the ditch line's mouth: never started on)
				stats["broken_skipped"] = int(stats.get("broken_skipped", 0)) + 1
				continue
			var way = city.way_of(a, b)
			var lane := 0
			if way != null:
				lane = randi() % city.ways.lanes_each_way(way)
			var flat: Vector3 = (city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)
			var spot: Vector3 = Vector3(1, 0, 1) * city.corner_pos(a) + flat * randf_range(0.2, 0.8) + _right(flat.normalized()) * _lane_off(city, a, b, lane)
			var at := Vector3(spot.x, city.road_height(a, b, spot.x, spot.z) + 0.5, spot.z)      # (on a bridge, on its deck: the land is far below)
			var d := _nearest(at, anchors)
			if d < _r("near") or d > far_ok or not city.ground_ready(at) or not _space_is_clear(at, 22.0) or _cleared(at):
				continue
			if _xings != null and _xings.any() and not _xings.spawn_clear(at, flat, CAR_STARTS_AT):      # (a railroad crossing: never on it, nor too near to stop for it shut, item 789)
				stats["crossing_skipped"] = int(stats.get("crossing_skipped", 0)) + 1
				continue
			var watched := _in_view(main, at, ViewCone.CAR_MARGIN, ViewCone.SPARE_ADD)      # (item 291: well clear of the screen's edge, as the camera turns)
			if watched < _r("seen_near") or (not view_old and watched < INF):      # (item 291: only where nobody sees it)
				stats["cars_not_shown"] = int(stats.get("cars_not_shown", 0)) + 1      # (a place in plain view: try another)
				continue
			if watched < INF:
				stats["nearest_car_spawn_seen"] = minf(float(stats.get("nearest_car_spawn_seen", INF)), watched)
			else:
				stats["nearest_car_spawn_unseen"] = minf(float(stats.get("nearest_car_spawn_unseen", INF)), d)
			put_log.append([at, watched, Time.get_ticks_msec(), _view_why(main, at)])      # (tools/popin.gd: what the view test said when it was put on)
			if put_log.size() > 40:
				put_log.pop_front()
			# On the road, not above it (it used to be let down from half a metre up), and already under way.
			at.y -= 0.42
			# A vehicle's front is +Z, so look "backwards" along the road.
			var xform := Transform3D(Basis.looking_at(-flat.normalized(), Vector3.UP), at)
			var here_district := _district_file(city, at)
			var colour := "#" + aged_paint(Color.from_hsv(randf(), randf_range(0.2, 0.7), randf_range(0.4, 0.9)), randf(), here_district).to_html(false)
			var patrol := patrols().size() < cruisers_wanted() and Mods.defs.has(PATROL_CAR)
			var spec := {"id": PATROL_CAR if patrol else _pick_kind(car_kinds, here_district), "xform": xform, "transient": true, "fade_in": float(reach["fade_in"])}
			if not patrol:
				spec["color"] = colour
				var brand := livery_roll(Mods.defs[spec["id"]], randf())      # some vans in a company's livery (item 278)
				if brand != "":
					spec["livery"] = brand
					stats["liveried"] = int(stats.get("liveried", 0)) + 1
			var node: Node = main.spawn_entity(spec)
			if node and patrol:
				node.set_meta("patrol", true)
				node.add_to_group("patrols")
				stats["cruisers_sent"] = int(stats.get("cruisers_sent", 0)) + 1
			if node:
				var seen: Dictionary = stats.get("car_kinds", {})      # how many of each kind have been sent out
				seen[node.def_id] = int(seen.get(node.def_id, 0)) + 1
				stats["car_kinds"] = seen
				node.autopilot = true
				node.linear_velocity = flat.normalized() * CAR_STARTS_AT
				stats["cars_sent"] = int(stats.get("cars_sent", 0)) + 1
				var car := {"node": node, "a": a, "b": b, "next": _pick_next(city, a, b), "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": lane}
				car["next"] = _next_for(city, car)      # (on a roundabout: its exit, chosen now, item 774)
				if way != null:
					stats["way_cars_sent"] += 1
					if city.ways.is_deck(a, b):
						stats["deck_spawns"] += 1
						stats["deck_spawn_off"] = maxf(stats["deck_spawn_off"], absf(at.y - city.road_height(a, b, at.x, at.z)))
				car.merge(_new_driver(node))
				cars.append(car)
				if ahead and far_ok > _r("far"):
					stats["cars_put_ahead"] = int(stats.get("cars_put_ahead", 0)) + 1
			put += 1

	cars.append_array(bus_cars)       # (the buses back among the traffic it drives with)
	parts["cars put"] = Time.get_ticks_usec() - part_began
	part_began = Time.get_ticks_usec()
	for node in _at_lights.keys():
		if not is_instance_valid(node):
			_at_lights.erase(node)
	# Nobody keeps a place in a queue they have left.
	for j in _queues.keys():
		_queues[j] = _queues[j].filter(func(c): return is_instance_valid(c["node"]) and c["line"] == "held" and c["b"] == j)
		if _queues[j].is_empty():
			_queues.erase(j)

	stats["walkers_seen"] = maxi(stats["walkers_seen"], walkers.size())
	stats["cars_seen"] = maxi(stats["cars_seen"], cars.size())
	var total := 0.0
	for w in walkers:
		stats["walker_moved"] = maxf(stats["walker_moved"], w["node"].global_position.distance_to(w["from"]))
		total += w["node"].walked / maxf(0.001, w["age"])
		w["age"] += 0.5
	stats["walker_avg_speed"] = total / maxf(1.0, walkers.size())
	for c in cars:
		stats["car_moved"] = maxf(stats["car_moved"], c["node"].global_position.distance_to(c["from"]))
	parts["queues, stats"] = Time.get_ticks_usec() - part_began
	stats["keep_parts"] = parts
	# A slow keeping says so (Windows 372: walaby's lag report had a 430 ms physics step that named no script):
	# the watchdog's "doing" is what the lag recorder's moment of this frame says the game was doing.
	var whole := 0
	for k in parts:
		whole += int(parts[k])
	if whole / 1000.0 > float(stats.get("keep_worst_ms", 0.0)):      # item 653, run 2: the worst keeping's parts, for the flight check
		var top := parts.keys()
		top.sort_custom(func(a, b): return parts[a] > parts[b])
		stats["keep_worst_ms"] = whole / 1000.0
		stats["keep_worst"] = ", ".join(top.slice(0, 4).map(func(k): return "%s %.1f ms" % [k, parts[k] / 1000.0])) + \
			(" (the walking network built, %d ms)" % roundi(_net_ms_last) if _net_built_at == Engine.get_physics_frames() else "")
	if whole >= SAY_SLOW_US and main.get("watchdog") != null:
		var keys := parts.keys()
		keys.sort_custom(func(a, b): return parts[a] > parts[b])
		main.watchdog.doing = "the walkers and traffic kept, %d ms: %s%s" % [whole / 1000, ", ".join(keys.slice(0, 3).map(func(k): return "%s %d ms" % [k, parts[k] / 1000])),
			" (the walking network built, %d ms)" % roundi(_net_ms_last) if _net_built_at == Engine.get_physics_frames() else ""]


## How many people the bus service has out (waiting at its stops, or riding): 0 with no service.
## Item 653: puts the owed walker slots, one after another, until this step has spent its time (a slot is a
## walker with its party, about 24 ms: the spawn calls are most of it). The rest wait for the next step.
## Run 2: called once a step, from _physics_process only; the budget is what the step has left after the
## comebacks _keep_population put in the same step (_put_usec), and every put is added to the step's total.
func _put_owed(main: Node) -> void:
	if _owed <= 0:
		return
	if _put_frame == Engine.get_physics_frames() and _put_usec >= PUT_STEP_USEC and not put_old:
		return          # the step's budget is gone on comebacks: the owed wait for the next step
	var began := Time.get_ticks_usec()
	var spent_before := _put_usec if _put_frame == Engine.get_physics_frames() else 0
	var c := _owed_ctx
	var city = c["city"]
	if not is_instance_valid(city) or main.players.get_child_count() == 0:
		_owed = 0
		return
	var anchors: Array = []
	for p in main.players.get_children():
		anchors.append(p.global_position)
	var before := walkers.size()
	while _owed > 0:
		_owed -= 1
		var at_door := false
		for entry: Dictionary in c["doors"]:
			if randf() < float(entry.get("share", 0.0)) and _put_at_door(main, city, c["loops"], anchors, c["kinds"], c["people"], entry):
				at_door = true
				break
		if not at_door:
			for attempt in 8:
				if _put_walker(main, city, _drawn(c["loops"], c["weights"]), anchors, c["kinds"], c["near"], c["people"], 0):
					break
		if walkers.size() >= _want_walkers:
			_owed = 0
		if not put_old and spent_before + Time.get_ticks_usec() - began > PUT_STEP_USEC:
			break
	_put_spent(Time.get_ticks_usec() - began, walkers.size() - before)


## Item 653, run 2: what putting walkers out cost, added to this physics step's total. The worst is the worst step's
## whole total, every put in it (run 1 kept only the larger of two calls in one step); "put_steps" the steps that put
## anything, "put_added" the walkers (party mates too) that came of it.
func _put_spent(usec: int, added: int) -> void:
	var frame := Engine.get_physics_frames()
	if frame != _put_frame:
		_put_frame = frame
		_put_usec = 0
		stats["put_steps"] = int(stats.get("put_steps", 0)) + 1
	_put_usec += usec
	stats["put_added"] = int(stats.get("put_added", 0)) + maxi(0, added)
	stats["put_worst_ms"] = maxf(float(stats.get("put_worst_ms", 0.0)), _put_usec / 1000.0)


func _carried() -> int:
	var service: Node = Hooks.get_node_or_null("base_buses")
	return int(service.people_out()) if service != null and service.has_method("people_out") else 0


## Put one walker somewhere on `loop`, no nearer a player than `near_limit`. `who`: the
## person it is to be (somebody coming back to their street), or 0 for whoever belongs on
## this pavement (people.gd says who; with nobody to be had, a stranger). False if the
## place tried would not do.
## Each loop's share of the walkers put out now, summed as it goes (the last is the whole):
## its block's draw at this hour. The rule base:town_hours off, or draw_ignored: all alike.
func draw_weights(city: Node, loops: Array) -> Array:
	var table: Variant = Hours.table("people", "draw") if Hours.keeps() and not draw_ignored else null
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var sums: Array = []
	var total := 0.0
	var by_kind: Dictionary = {}
	for loop: Array in loops:
		var kind := str(city.cells.get(city.cell_of(loop[0]), {}).get("block_id", ""))
		if not by_kind.has(kind):
			by_kind[kind] = People.draw(kind, hour, table)
		total += float(by_kind[kind])
		sums.append(total)
	return sums


## One loop, picked by `weights` (draw_weights); at random when there are none.
func _drawn(loops: Array, weights: Array) -> Array:
	if weights.size() != loops.size() or weights.is_empty() or float(weights[-1]) <= 0.0:
		return loops.pick_random()
	var roll := randf() * float(weights[-1])
	return loops[clampi(weights.bsearch(roll, false), 0, loops.size() - 1)]


func _put_walker(main: Node, city: Node, loop: Array, anchors: Array, kinds: Array, near_limit: float, people: Node, who: int) -> bool:
	var route: Array = loop.duplicate()
	if randf() < 0.5:
		route.reverse()
	# Each walker keeps its own line on the pavement so they do not share one track.
	var lane := Vector3(randf_range(-0.9, 0.9), 0, randf_range(-0.9, 0.9))
	route = route.map(func(p): return p + lane)
	var k := randi() % route.size()
	var next := (k + 1) % route.size()
	var on: Vector3 = route[k].lerp(route[next], randf())
	var at: Vector3 = city.walk_ground(Vector3(on.x, 0, on.z), on.y) + Vector3.UP * 0.95     # (on a bridge's deck where its footway is: item 807)
	var d_walker := _nearest(at, anchors)
	if d_walker > WALKER_FAR or d_walker < near_limit or not city.is_loaded(city.cell_of(at)):
		return false
	if _cleared(at):
		return false
	if city.no_foot(at + Vector3.DOWN * 0.95):      # (never on a motorway or a ramp: pavement_loops leaves out loops that cross one, this is the place itself)
		stats["walkers_kept_off"] = int(stats.get("walkers_kept_off", 0)) + 1
		return false
	if near_limit >= WALKER_NEAR:
		if d_walker < WALKER_SEEN_NEAR and _in_view(main, at) < WALKER_SEEN_NEAR:
			stats["walkers_not_shown"] = int(stats.get("walkers_not_shown", 0)) + 1      # (in plain view: another place)
			return false
		stats["nearest_walker_spawn"] = minf(float(stats.get("nearest_walker_spawn", INF)), d_walker)
	var data := {"id": walker_kind(kinds, randf()), "xform": Transform3D(Basis(), at), "path": route, "path_i": next, "transient": true}
	if float(city.stream.get("things_fade", 0.0)) > 0.0:
		data["fade_in"] = float(city.stream["things_fade"])     # (comes in see-through, not snapping into sight: item 162)
	var mates: Array = []
	if people != null:
		if who == 0:
			who = int(people.who_for(city.cell_of(at)))
		if who > 0:
			# (The same person is the same kind of person each time they are seen.)
			data["id"] = walker_kind(kinds, float(who % 1000) / 1000.0)
			data.merge(people.spawn_data(who, at))
			mates = _party_mates(city, people, who, at)
			if not mates.is_empty():
				data["party"] = "p%d_%d" % [who, Time.get_ticks_msec()]
		else:
			data.merge(people.clothes_for(absi(int(at.x * 7.0 + at.z * 13.0)), at))      # (a stranger dresses for the place too, by the number core/npc.gd gives them)
	var node: Node = main.spawn_entity(data)
	if node:
		walkers.append({"node": node, "from": at, "age": 0.0, "who": who})
		if people != null:
			people.went_out(who, node)
		if not mates.is_empty():
			_put_party(main, city, node, data, mates, kinds, people)
	return true


## --- Out together (docs/people.md Job 3) ---
## A share of the residents put out (hours/people.json "together", by the hour) come out as a party of
## "party_size": the household first, else people they know (People.knows), else nobody and no party.
## The party is counted within the Pedestrians rule, never on top of it: only as many as there is room
## for. The first leads; the others keep a place beside them (core/npc.gd, party_leader).
var together_alone := OS.get_cmdline_user_args().has("--together-break=alone")   # --together-break=alone: nobody is put out together (tools/together.gd must FAIL)
var together_force := -1.0       # tests only (tools/together.gd): the share, in place of the curve's (-1: the curve's)
var _want_walkers := 0           # the walkers wanted at this keeping (_keep_population), so a party never goes over it


func together_share() -> float:
	if together_force >= 0.0:
		return together_force
	var points: Variant = Hours.table("people", "together")
	if not (points is Array) or (points as Array).is_empty():
		return 0.0
	return Hours.curve(points, float(Rules.get_value("base:time_of_day", 13.0)))


func _party_mates(city: Node, people: Node, who: int, at: Vector3) -> Array:
	if together_alone or not people.has_method("party_for"):
		return []
	var room := _want_walkers - walkers.size() - 1
	if room < 1 or randf() >= together_share():
		return []
	var sizes: Variant = Hours.table("people", "party_size")
	var least := 2
	var most := 3
	if sizes is Array and (sizes as Array).size() >= 2:
		least = maxi(2, int(sizes[0]))
		most = maxi(least, int(sizes[1]))
	var size := mini(room + 1, randi_range(least, most))
	return people.party_for(who, city.cell_of(at), size - 1)


func _put_party(main: Node, city: Node, leader: Node, data: Dictionary, mates: Array, kinds: Array, people: Node) -> void:
	var at: Vector3 = (data["xform"] as Transform3D).origin
	var route: Array = data["path"]
	var ahead: Vector3 = (route[int(data["path_i"]) % route.size()] as Vector3) - at
	ahead.y = 0.0
	ahead = ahead.normalized() if ahead.length() > 0.05 else Vector3.FORWARD
	var right := ahead.cross(Vector3.UP).normalized()
	for i in mates.size():
		var m := int(mates[i])
		var place: Vector3 = at + right * (0.8 if i == 0 else -0.8)
		if city.no_foot(place + Vector3.DOWN * 0.95) or (city.has_method("in_lanes") and city.in_lanes(place + Vector3.DOWN * 0.95)):
			place = at - ahead * 0.9 * (i + 1)        # (no room beside: behind, in file)
		place = city.ground(Vector3(place.x, 0, place.z)) + Vector3.UP * 0.95
		var md := {"id": walker_kind(kinds, float(m % 1000) / 1000.0), "xform": Transform3D(Basis(), place), "path": route.duplicate(),
			"path_i": data["path_i"], "transient": true, "party": data["party"]}
		if data.has("fade_in"):
			md["fade_in"] = data["fade_in"]
		md.merge(people.spawn_data(m, place))
		var mn: Node = main.spawn_entity(md)
		if mn == null:
			continue
		mn.party_leader = leader
		mn.party_slot = i + 1
		walkers.append({"node": mn, "from": place, "age": 0.0, "who": m, "lead": leader})
		people.went_out(m, mn)
		stats["together_put"] = int(stats.get("together_put", 0)) + 1
	stats["parties_put"] = int(stats.get("parties_put", 0)) + 1


## Whether this walker follows a leader now (their errands are the leader's).
func _following(w: Dictionary) -> bool:
	var lead: Variant = w.get("lead")
	if lead == null or not is_instance_valid(lead):
		return false
	var node: Node = w["node"]
	return node.party != "" and node.party_leader == lead and not lead.dead


## A leader taken off (gone in, or unseen and far): those following them go with them.
func _party_off(leader: Node) -> void:
	for w: Dictionary in walkers.duplicate():
		if w.get("lead") == leader and is_instance_valid(w["node"]) and w["node"].party_leader == leader:
			walkers.erase(w)
			w["node"].queue_free()


## --- Errands (item 292) ---
## walaby, 2026-12-08: "npcs seem to just be wandering without destinations, if you watch them long
## enough they just walk in circles on the same block". A walker is put on a pavement as before; the
## keeper then sends them somewhere: their own place at this hour if they are somebody (People.place:
## work by day, the pub of an evening, home at night), or a block drawn by the hour (hours/people.json
## "draw"), between errands.json's "near" and "far" off. They walk there by the walkers' network
## (core/walk_net.gd: the pavements joined where a person can cross), stay a while, and either go in
## (out of every player's sight: gone, and the keeper puts somebody new elsewhere) or are sent on.
## Someone out of every player's sight and far from them for a while is taken off too, as the older
## open-world games did, so nobody is watched long enough to be seen going round.
const WalkNet := preload("res://core/walk_net.gd")
var errands_on := not OS.get_cmdline_user_args().has("--errands-break")   # --errands-break: off, everybody round their own block as before
var _net = null                   # the walkers' network of the loops handed out now
var _net_sig := ""
var _net_loops: Array = []
var _net_at := 0
var _net_ms_last := 0.0             # the last walking network's build (ms), and the physics frame it was built in
var _net_built_at := -1
const SAY_SLOW_US := 100000         # a keeping at least this long (µs) tells the watchdog what it did (the lag report's "Doing")
const NET_EVERY_MS := 4000        # the network is built again for the blocks loaded at most this often (a stale one serves between)
const ROUTES_EACH := 4            # routes looked for at most each keeping (0.5 s)
const NET_STEP_USEC := 4000       # item 653, run 2: a network built again is built this long a physics step, the old one serving meanwhile
var net_at_once := OS.get_cmdline_user_args().has("--walknet-at-once")   # (item 653's break: built again in one step, as before)
var _net_next = null              # the network being built again, over steps; swapped in when done


func _walk_net(city: Node, loops: Array):
	var sig := "%d %s %s" % [loops.size(), str(loops[0][0]), str(loops[-1][0])]
	var now := Time.get_ticks_msec()
	if _net == null or (_net_next == null and sig != _net_sig and now - _net_at > NET_EVERY_MS):
		_net_at = now
		# The first is built at once (there is none to serve yet); one built again is spread over physics
		# steps (item 653, run 2: 79 to 107 ms in one step over Oxgate and downtown), and the old one serves
		# meanwhile, as it already did for the 4 s between builds.
		if _net == null or net_at_once:
			var began := Time.get_ticks_usec()
			var net = WalkNet.new()
			net.build(city, loops)
			_net_done(net, sig, loops, (Time.get_ticks_usec() - began) / 1000.0, 1)
		else:
			_net_next = WalkNet.new()
			_build_spread(_net_next, city, loops, sig)
	return _net


## Item 653, run 2: a network built again, a slice a physics step; swapped in when it is done.
func _build_spread(net, city: Node, loops: Array, sig: String) -> void:
	var began := Time.get_ticks_usec()
	await net.build(city, loops, NET_STEP_USEC)
	if _net_next == net:
		_net_next = null
		if net.done:
			_net_done(net, sig, loops, (Time.get_ticks_usec() - began) / 1000.0, net.slices)


func _net_done(net, sig: String, loops: Array, ms: float, slices: int) -> void:
	_net = net
	_net_sig = sig
	_net_loops = loops
	if slices == 1:          # (the keeping's slow note names a build that took one step; a spread one took many)
		_net_ms_last = ms
		_net_built_at = Engine.get_physics_frames()
	stats["walk_net_ms"] = maxf(float(stats.get("walk_net_ms", 0.0)), ms)
	stats["walk_net_builds"] = int(stats.get("walk_net_builds", 0)) + 1
	stats["walk_net_slices"] = maxi(int(stats.get("walk_net_slices", 0)), slices)


func _errands(main: Node, city: Node, anchors: Array, loops: Array) -> void:
	var c: Dictionary = WalkNet.conf()
	var net = null
	var routes := 0
	var weights: Array = []
	var stay: Array = c.get("stay", [4, 30])
	for w: Dictionary in walkers.duplicate():
		var node: Node = w["node"]
		if not is_instance_valid(node) or node.dead:
			continue
		var d := _nearest(node.global_position, anchors)
		# Out of sight and far off for long enough: taken off (the keeper puts somebody new in view's edge).
		if d > float(c["unseen_far"]) and _in_view(main, node.global_position) == INF:
			w["unseen"] = float(w.get("unseen", 0.0)) + 0.5
			if w["unseen"] >= float(c["unseen_secs"]):
				walkers.erase(w)
				node.queue_free()
				_party_off(node)
				stats["walkers_unseen_off"] = int(stats.get("walkers_unseen_off", 0)) + 1
				continue
		else:
			w["unseen"] = 0.0
		if node.angry > 0.0 or node.scared > 0.0 or node.seat != "" or _following(w):
			continue                 # (busy; or in a party behind a leader, whose errand it is)
		if node.arrived:
			var own_place := str(w.get("own", "")) != "" and not home_break
			if not w.has("stay"):
				var span: Array = c.get("own_stay", [1, 4]) if own_place else stay
				w["stay"] = randf_range(float(span[0]), float(span[1]))
				stats["errands_done"] = int(stats.get("errands_done", 0)) + 1
			w["stay"] = float(w["stay"]) - 0.5
			if w["stay"] > 0.0:
				continue
			w.erase("stay")
			if own_place:            # at their own place (home, work, their evening's): in they go, seen or not (item 610)
				walkers.erase(w)
				node.queue_free()
				_party_off(node)
				stats["errands_went_in"] = int(stats.get("errands_went_in", 0)) + 1
				stats["went_in_own"] = int(stats.get("went_in_own", 0)) + 1
				continue
			if randf() < float(c["go_in"]) and d > WALKER_NEAR and _in_view(main, node.global_position) == INF:
				walkers.erase(w)
				node.queue_free()
				_party_off(node)
				stats["errands_went_in"] = int(stats.get("errands_went_in", 0)) + 1
				continue
		elif node.one_way:
			continue                 # on their way
		elif float(w.get("age", 0.0)) < float(w.get("set_off", -1.0)):
			continue                 # a little while on the pavement they were put on first
		elif not w.has("set_off"):
			w["set_off"] = randf_range(0.0, 20.0)
			continue
		if routes >= ROUTES_EACH:
			continue
		routes += 1
		if net == null:
			net = _walk_net(city, loops)
			weights = draw_weights(city, _net_loops)
		var began := Time.get_ticks_usec()
		_send_on(city, net, _net_loops, weights, w, c)
		var us := Time.get_ticks_usec() - began
		stats["route_us_most"] = maxi(int(stats.get("route_us_most", 0)), us)
		stats["route_us_all"] = int(stats.get("route_us_all", 0)) + us


## Where a walker is headed, when it is one of their own places (items 608, 610): "work", "evening_at",
## "home", or "" (anywhere else). Kept on the walker's record (they go in when they get there, seen or
## not) and on the person as the meta "heading" (the person card says it).
func _set_heading(w: Dictionary, kind: String) -> void:
	var node: Node = w["node"]
	if kind == "":
		w.erase("own")
		if node.has_meta("heading"):
			node.remove_meta("heading")
	else:
		w["own"] = kind
		node.set_meta("heading", kind)


## A destination for this walker and the way there; true when they were given one.
func _send_on(city: Node, net, loops: Array, weights: Array, w: Dictionary, c: Dictionary) -> bool:
	var node: Node = w["node"]
	var from: int = net.nearest(node.global_position)
	if from < 0:
		return false
	var near := float(c["near"])
	var far := float(c["far"])
	var own = null
	var own_kind := ""
	var who := int(w.get("who", 0))
	if who > 0 and randf() < 0.6:
		var hour := float(Rules.get_value("base:time_of_day", 13.0))
		own = People.place(who, hour)
		own_kind = People.place_kind(who, hour)
	for attempt in 6:
		var li := -1
		var to_own := false
		if own is Vector2i and attempt < 2:
			for i in loops.size():
				if city.cell_of(loops[i][0]) == own:
					li = i
					to_own = true
					break
		if li < 0:
			var loop: Array = _drawn(loops, weights)
			li = loops.find(loop)
		if li < 0:
			continue
		var first: int = net.loop_first[li]
		var to: int = first + randi() % maxi(1, net.loop_first[li + 1] - first)
		var dist: float = net.points[to].distance_to(node.global_position)
		if (dist < near and not (own is Vector2i and attempt < 2)) or dist > far:
			continue
		var way: PackedInt32Array = net.route(from, to)
		if way.size() < 2:
			continue
		if not w.has("lane"):
			w["lane"] = Vector3(randf_range(-0.9, 0.9), 0, randf_range(-0.9, 0.9))
		var lane: Vector3 = w["lane"]
		var route: Array = []
		var crossings := PackedInt32Array()
		for k in way.size():
			route.append(net.points[way[k]] + lane)
			if k + 1 < way.size() and net.loop_of[way[k]] != net.loop_of[way[k + 1]]:
				crossings.append(k)          # (from one block's pavement to the next: across a road, so they look first)
		node.crossings = crossings
		node.path = route
		node.path_i = 0 if node.global_position.distance_to(route[0]) > 2.0 else 1
		node.one_way = true
		node.arrived = false
		node._back_to = null
		_set_heading(w, own_kind if to_own else "")
		stats["errands_given"] = int(stats.get("errands_given", 0)) + 1
		return true
	stats["errands_none"] = int(stats.get("errands_none", 0)) + 1
	return false


func _drive(main: Node, delta: float) -> void:
	var city = main.city
	if _xings == null:
		_xings = Hooks.get_node_or_null("base_crossings")
	_ghosts_wake_odd()
	_think_frame = Engine.get_physics_frames()
	if _think_frame % ROADS_KEPT == 0:
		_roads.forget()
		for id in _seen.keys():
			_seen[id].ka = Seen.NOWHERE
			if not is_instance_id_valid(id):
				_seen.erase(id)
	_roads.look_at_lights(city)
	_roads.lane_guard = city.lane_guard
	_road_sense()
	var all: Array = []
	for v in get_tree().get_nodes_in_group("vehicles"):
		all.append(_look_at(v))
	var who: Array = []           # who decides this step, the buses first: they are thought about here and now
	var buses := 0
	_orders = []
	for c in cars.duplicate():
		var v = c["node"]
		if not is_instance_valid(v):
			cars.erase(c)
			continue
		var s: Seen = _seen.get(v.get_instance_id())
		if s == null or s.frame != _think_frame:
			s = _look_at(v)
		c["seen"] = s
		if v.wrecked:                 # a wreck is no longer traffic; it is cleared by its own rule (wrecks, above)
			if v.fire == 1 and v.autopilot and v.driver_id == 0 and bool(Rules.get_value("base:drivers_put_out", true)):
				v.put_out_driver(0)       # alight: the driver is out of the door and running
				v.autopilot = false
				stats["bailed"] = int(stats.get("bailed", 0)) + 1
			cars.erase(c)
			wrecks.append({"node": v, "at": Time.get_ticks_msec()})
			continue
		_learn_roads(city, c, s)      # (one in a rage too: the others ask about its road)
		if float(c.get("rage", 0.0)) > 0.0 and v.driver_id == 0:      # hit by a player, and of a temper to answer it (item 298)
			_rage_step(main, c, v, delta)
			continue
		if v.driver_id != 0:          # a player took it: it is their car now
			v.autopilot = false
			_look_at(v)              # later drivers must see the newly player-controlled car
			v.set_meta("data", {"id": v.def_id, "xform": v.transform})    # no longer passing traffic
			Hooks.emit("vehicle_stolen", {"vehicle": v, "by": v.driver_id})
			cars.erase(c)
			continue
		# perf/overnight (docs/lessons/what_we_missed.md row 5, "cheap when far"): a car farther than reach.json's
		# think_far from every player decides on a beat (think_every steps), its controls held between; the time
		# it did not decide is given to its next decision. Nearer, or doing anything exact, it decides every step.
		if _thinks_later(main, c, v, delta):
			continue
		c["think_dt"] = delta + float(c.get("think_owed", 0.0))
		c["think_owed"] = 0.0
		_look_out(city, c, v, s)
		if c.has("bus"):
			who.insert(buses, c)
			buses += 1
		else:
			who.append(c)
	_walkers_grid = {}
	_walkers_built = false
	_build_walkers()
	_job = {"who": who, "all": all, "city": city, "horns": bool(Rules.get_value("base:traffic_horns", true)), "from": 0, "to": buses, "ms": 0.0,
		"off_main": false, "stall": think_stall}
	if buses > 0:
		_think(_job)
	_job["from"] = buses
	_job["to"] = who.size()
	_job["city"] = _roads
	_job["ms"] = 0.0


## What the drivers from j["from"] to j["to"] decide, one after another: each reads what the ones before it have settled.
## On a WorkerThreadPool thread, but for the buses. See the rule above "_last_hook": no node, no physics, not the city.
func _think(j: Dictionary) -> void:
	var began := Time.get_ticks_usec()
	if int(j["stall"]) > 0:
		OS.delay_msec(int(j["stall"]))
	j["off_main"] = OS.get_thread_caller_id() != OS.get_main_thread_id()
	var city = j["city"]
	var all_cars: Array = j["all"]
	var who: Array = j["who"]
	var obstacles: Array = []
	var scanned := false
	for at_i in range(int(j["from"]), int(j["to"])):
		var c: Dictionary = who[at_i]
		var v: Seen = c["seen"]
		var dt: float = c["think_dt"]
		if think_fault:
			v.wet_open = v.node.wet_open
		# On a wet road under the sky (the car's own wet_open, WS4) a driver goes slower and hangs back further.
		var wet_k: float = v.wet_open
		var wet_pace: float = c["speed"] * lerpf(1.0, c["wet_speed"], wet_k)
		# Steer for a point a little way ahead in its own lane, not for the far junction:
		# aiming at the junction made a turning car cut across the oncoming lane.
		var from: Vector3 = city.corner_pos(c["a"])
		var span: Vector3 = (city.corner_pos(c["b"]) - from) * Vector3(1, 0, 1)
		var dir: Vector3 = span.normalized()
		var done: float = ((v.global_position - from) * Vector3(1, 0, 1)).dot(dir)      # metres along this road
		var dist: float = span.length() - done                                          # metres to the junction ahead
		var way = city.way_of(c["a"], c["b"])       # null on a street of the squares
		var on_way: bool = way != null
		var sizes: Vector2 = _sizes(city, c["b"], c["a"])   # how far out the junction ahead has the line across this lane, and how near its middle is in it
		var bx: float = sizes.y
		c["dodge"] = maxf(0.0, c["dodge"] - dt)
		var aside: float = c["side"] * 3.4 if c["dodge"] > 0.0 else 0.0
		# A wreck in the lane ahead: going round it (decided below, when the way was clear), or not.
		var block: Dictionary = {}
		if see_wrecks:
			if c.get("round") != null and (not is_instance_valid(c["round"]) or c.get("round_ab") != [c["a"], c["b"]] or done > float(c["round_end"])):
				c["round"] = null
				stats["wreck_passed"] = int(stats.get("wreck_passed", 0)) + 1
			if c.get("round") != null:
				aside = float(c["round_aside"])
			else:
				if not scanned:
					obstacles = _stopped_cars(all_cars)
					scanned = true
				block = _blocker(c, v, from, dir, done, span.length(), obstacles, city)
		# The lane is taken where the car aims, not where it is: across a named join it slopes 10 m over
		# its 60 m (from the motorway's outer lane to the ramp's), and the lane at the car's own place,
		# 10 m short of the aim, put the aim 1.7 m outside it, and the car with it (item 730). Elsewhere
		# a lane is the same all along and this changes nothing.
		var look_on := WRECK_ROUND_LOOK if c.get("round") != null else 10.0
		var aim_at: float = clampf(done + look_on, 7.0, span.length())
		# (Item 786: a dodge keeps the car on the asphalt; going round a wreck, its own aside, is left as it was. -1 is "no clamp".)
		var dhw: float = float(c.get("hw", 1.0)) if c.get("round") == null else -1.0
		var lane: float = _dodge_lane(city, c["a"], c["b"], _lane_off(city, c["a"], c["b"], c["lane"], _lane_t(aim_at, done, span.length())), aside, dhw)
		var target: Vector3 = from + dir * aim_at + _right(dir) * lane
		if on_way:
			# A way bends at its places and is driven fast: look further ahead, and past the
			# place into the next stretch (in its own lane there), so the bend is followed.
			var look := maxf(look_on, v.linear_velocity.length() * 0.7)
			if done + look > span.length() and c["next"] != c["a"]:
				var there: Vector3 = city.corner_pos(c["b"])
				var onward: Vector3 = (city.corner_pos(c["next"]) - there) * Vector3(1, 0, 1)
				var onward_dir: Vector3 = onward.normalized()
				var past: float = done + look - span.length()
				target = there + onward_dir * past + _right(onward_dir) * _dodge_lane(city, c["b"], c["next"], _lane_off(city, c["b"], c["next"], c["lane"], _lane_t(past, 0.0, onward.length())), aside, dhw)
			else:
				var aim_way: float = clampf(done + look, 7.0, span.length())
				target = from + dir * aim_way + _right(dir) * _dodge_lane(city, c["a"], c["b"], _lane_off(city, c["a"], c["b"], c["lane"], _lane_t(aim_way, done, span.length())), aside, dhw)
		# On a roundabout, a point RING_LOOK along the lane's own arc from the car's place on it, not a
		# chord to the place after next (item 774). Its lane is taken outward or inward from the arc, and a
		# dodge goes outward only, never onto the island.
		var ring: Dictionary = _ring(city, way) if on_way and not rbt_break.has("aim") else {}
		if not ring.is_empty():
			var mid: Vector2 = ring["c"]
			var rel := Vector2(v.global_position.x, v.global_position.z) - mid
			var spin: float = signf(rel.cross(Vector2(dir.x, dir.z)))
			var out_side: float = signf(_right(dir).dot(Vector3(rel.x, 0.0, rel.y).normalized()))
			var off: float = _lane_off(city, c["a"], c["b"], c["lane"]) + (float(c["round_aside"]) if c.get("round") != null else 0.0)
			var radial: float = float(ring["r"]) + out_side * off + (3.4 if c["dodge"] > 0.0 and c.get("round") == null else 0.0)
			var ang: float = rel.angle() + (spin if spin != 0.0 else 1.0) * RING_LOOK / float(ring["r"])
			target = Vector3(mid.x + cos(ang) * radial, v.global_position.y, mid.y + sin(ang) * radial)
			c["side"] = out_side              # (backing up, it turns its tail outward too)
		# A turning that doubles back is begun well before the junction, round an arc.
		var hairpin: bool = c["next"] != c["a"] and dist < 45.0 and c["back"] <= 0.0 and _hairpin(city, c["a"], c["b"], c["next"])
		var round_done := 0.0
		if hairpin:
			var arc: Array = _hairpin_target(city, c, v.global_position, aside)
			target = arc[0]
			round_done = arc[1]
		var local: Vector3 = v.global_transform.affine_inverse() * Vector3(target.x, v.global_position.y, target.z)
		# Out of the junction it was let across: the next car may go.
		if c["in"] != null and c["a"] == c["in"] and done > _sizes(city, c["in"]).y + c["half"]:
			if _crossing.has(c["in"]) and is_same(_crossing[c["in"]], c):
				_crossing.erase(c["in"])
			c["in"] = null
		# (A longer vehicle turns left later by what it is longer than a car: an 11 m bus turning left from 9 m
		# swung its middle and back across the corner, into a car standing at its line on the road it turned
		# into. Not right: that turn is tight already, and begun later the bus swung wide into the oncoming
		# lane of the road it turned into, nose first into the cars at their line there. Item 257.)
		var turn_at := 9.0
		if float(c["half"]) > CAR_HALF and c["next"] != c["a"] and not _straight_on(city, c["a"], c["b"], c["next"]):
			var w1 := _heading(city, c["a"], c["b"])
			var w2 := _heading(city, c["b"], c["next"])
			if w1.x * w2.y - w1.y * w2.x <= 0:
				turn_at -= float(c["half"]) - CAR_HALF
		if not ring.is_empty():
			# On the ring it moves on once past the place; to leave, a little before its exit's place.
			var leaving: bool = _ring(city, city.way_of(c["b"], c["next"])).is_empty()
			# A longer vehicle turns off earlier by twice what it is longer than a car: at RING_OUT_AT a Borg 220
			# (5.9 m) swung wide onto the arm, its middle on the crown and its nose in the entering lane, against
			# the car held at the line there, and both stood (item 774's fourth pass, north ring place 8).
			turn_at = RING_OUT_AT + (2.0 * maxf(0.0, float(c["half"]) - CAR_HALF) if not rbt_break.has("exit") else 0.0) if leaving else 0.0
		if dist < turn_at or round_done > 0.5:      # at the junction (or half round a turning that doubles back, which never comes that near its middle): on to the road it chose on the way here, and choose the one after
			_orders.append(["on", c, wet_pace])
			continue
		var angle := atan2(local.x, local.z)      # positive = target is to the left
		var speed: float = v.linear_velocity.length()
		# Not moving for a while: back up, then go round, one side and then the other.
		# Behind another traffic car going the same way, it simply queues: only the car at
		# the front of a queue tries to get round whatever is stopping it.
		var thing = v.ahead               # (_look_out: the main thread's look)
		var ts: Seen = _seen.get(v.ahead_id)      # ...as a vehicle, or null if it is not one
		if bus_gap_break and c.has("bus") and thing != null and ts != null and ts.autopilot:
			thing = null                  # (--bus-break=gap, item 818: blind to the traffic car in front as well as to the room to it)
		if thing != null and ((c.get("round") != null and is_same(thing, c["round"])) or (not block.is_empty() and is_same(thing, block["node"]))):
			thing = null                  # the wreck it is going round, or coming up to: dealt with below, not by standing on the brakes where the look first met it
		# Leaving a ring's place by an arm, the look across the mouth meets the car standing at the entering line
		# of that arm, in the other lane, which waits for this one (the mouth rule): it is not in the way. At north's
		# place 8 a leaving pickup stood for it and the two waited on each other (item 774, run 5).
		if thing != null and ts != null and ts.autopilot and not rbt_break.has("faceoff") and _ring_place(city, c["a"]):
			for o in cars:
				if is_same(o["node"], thing):
					if o["a"] == c["b"] and o["b"] == c["a"] and o["line"] == "held":
						thing = null
					break
		var queued: bool = thing != null and ts != null and ts.autopilot and not ts.wrecked and ts.global_basis.z.dot(v.global_basis.z) > 0.5
		# The traffic car ahead in this lane of this stretch, by how far along the road it
		# is, not by a look along this car's nose (which misses a car round a bend, or one
		# that has stood at a line slightly askew): how much road there is to it.
		var leader: Dictionary = {}
		var room := INF
		var was_lead = c.get("lead") if c.get("lead_ring", false) else null     # (only a leader from a ring is carried onto the arm)
		var lead_ring := false
		# On a ring a stretch is 7 m: the car ahead is as often on the next stretch, or just turning off by
		# its exit, and the look along the nose misses it round the curve. There, any car on the ring's lane
		# ahead along its arc (item 774).
		var ring_mid := Vector2.INF
		var ring_at := 0.0
		var ring_spin := 1.0
		if not ring.is_empty():
			ring_mid = ring["c"]
			var me_rel := Vector2(v.global_position.x, v.global_position.z) - ring_mid
			ring_at = me_rel.angle()
			ring_spin = 1.0 if me_rel.cross(Vector2(dir.x, dir.z)) >= 0.0 else -1.0
		for o in cars:
			if ring_mid != Vector2.INF and not is_same(o, c) and is_instance_valid(o["node"]) and o["back"] <= 0.0:
				var o_at: Vector3 = o["seen"].global_position
				var o_rel := Vector2(o_at.x, o_at.z) - ring_mid
				if absf(o_rel.length() - float(ring["r"])) < 4.0:
					var arc: float = wrapf((o_rel.angle() - ring_at) * ring_spin, -PI, PI) * float(ring["r"])
					var ring_gap: float = arc - c["half"] - float(o["half"])
					# Two cars drawn level in the one lane (item 774, run 8; Codex rows 213 and 215): one leads and one yields,
					# always the same one. At exactly zero arc the older node leads; and a car on this ring's own lane that
					# overlaps this one is still its leader, however far it overlaps (before run 8 the floor ring_gap > -1 let
					# neither yield, and the two went round abreast). --rbt-break=abreast puts the old rule back.
					var ahead: bool = _ring_ahead(arc, o["seen"], v)
					var level: bool = ring_gap > -1.0 or (not rbt_break.has("abreast") and _on_ring_of(city, o, int(ring["index"])))
					if not rbt_break.has("abreast") and ring_gap < 0.0:
						# Once one of two overlapping cars yields, it keeps yielding to that one until they are clear, and the
						# other never yields back: a centimetre gained in a step does not swap them (item 774, run 8).
						# What o did last step, whichever of the two is stepped first this step (item 774, run 9: o's own fields
						# are this step's once o has been stepped, and the last step's before, so the yielder hung on the order).
						var o_lead = _ring_seen(o, "lead")
						var o_qby = _ring_seen(o, "q_by")
						var o_blocked: bool = is_same(o_qby, v.node) and not rbt_break.has("sticklook")
						# And the mirror (item 774, run 10; Codex row 248): this one's own look (as it was last step) stopped
						# by o's body means o goes first and this one yields. Without it, a level pair whose inner car kept a
						# stale q_by on the outer gave neither a leader on the first step, in both orders. Both looks on each
						# other: the arc alone decides (_ring_ahead, the same answer whichever is stepped first).
						var me_blocked: bool = is_same(_ring_seen(c, "q_by"), o["node"]) and not rbt_break.has("sticklook") and not rbt_break.has("nomirror")     # (--rbt-break=nomirror: run 9 as it was)
						if o_blocked and me_blocked:
							pass
						elif me_blocked:
							ahead = true
						elif o_blocked:
							ahead = false     # (its look is stopped by this one's body: this one goes first, even if it was yielding to o. Item 774, run 9: at south two runabouts stood level 25 s on stretch 4>5, the outer yielding to the inner, the inner's look on the outer's nose; then both backed out into each other. --rbt-break=sticklook puts run 8's order back)
						elif is_same(o["node"], was_lead) and arc > -float(c["half"]) - float(o["half"]):
							ahead = true
						elif (is_same(o_lead, v.node) and _ring_seen(o, "lead_ring")) or is_same(o_qby, v.node):
							ahead = false     # (it yields to this one, or its look is stopped by this one's body: at north a sedan's look met a Borg 220 that yielded to it by arc, and both stood)
					if ahead and level and ring_gap < room:
						room = ring_gap
						leader = o
						lead_ring = true
					continue
			if is_same(o, c) or o["a"] != c["a"] or o["b"] != c["b"] or o["lane"] != c["lane"] or not is_instance_valid(o["node"]) or o["back"] > 0.0:
				continue
			var gap_to: float = ((o["seen"].global_position - from) * Vector3(1, 0, 1)).dot(dir) - done - c["half"] - float(o["half"])
			# The car it yielded to on the ring, still level with it out on the arm, stays its leader until it is clear
			# (item 774, run 8: two cars drawn level just before their exit left the ring abreast and met on the arm).
			var kept_lead: bool = is_same(o["node"], was_lead) and not rbt_break.has("abreast") and gap_to >= -c["half"] - float(o["half"])
			if (gap_to > -1.0 or kept_lead) and gap_to < room:
				room = gap_to
				leader = o
				lead_ring = kept_lead
		if bus_gap_break and c.has("bus"):
			leader = {}
			room = INF
		if not leader.is_empty() and room < 14.0 and leader["seen"].linear_velocity.length() < 3.0:
			queued = true                 # (standing or creeping behind it: waiting in a queue, not stuck)
			thing = leader["node"] if thing == null else thing
		if int(c.get("seen_at", -1)) != _think_frame:     # (last step's, kept for the cars stepped after this one: _ring_seen)
			c["seen_at"] = _think_frame
			c["was_lead"] = c.get("lead")
			c["was_lead_ring"] = c.get("lead_ring", false)
			c["was_q_by"] = c.get("q_by")
		c["lead"] = leader["node"] if not leader.is_empty() else null     # (the car it follows: tools/roundabout_traffic.gd's abreast cases, item 774, run 8)
		c["lead_ring"] = lead_ring
		c["q_by"] = thing                 # (what it waits behind, and the room to it: tools/roundabout_traffic.gd's why lines)
		c["q_room"] = room
		# How fast for this road, this driver and this car; slowing in good time for the junction.
		var cruise: float = city.road_speed(c["a"], c["b"]) * wet_pace
		var corner: float = CORNER * c["corner"] * lerpf(1.0, c["wet_speed"], wet_k)
		# Going straight on where it has the right of way (or the road simply carries on),
		# a car keeps its speed. Otherwise it is down to cornering speed by the junction.
		var straight: bool = _straight_on(city, c["a"], c["b"], c["next"])
		var kind: String = city.line_at(c["a"], c["b"])
		if kind != "light" and (c["back"] > 0.0 or c["dodge"] > 0.0):
			kind = ""                 # going round something, a car forgets its place at a line (but never a red light)
		if c.get("flee", false):
			kind = ""                 # fleeing a police car (mods/base/scripts/chases.gd, item 303): it runs every line and light
		# A traffic light: stop at the line on red. On amber, stop if there is room to;
		# a car too near to stop carries on. On green it is as if there were no line, and
		# a car going straight on keeps its speed.
		var hold := false
		var stop_for := INF           # metres from the car's nose to a line it must stop at
		var waiting := false          # standing at a red light, or queued behind a car that is
		var shows := ""
		if kind == "light":
			shows = city.light_for(c["a"], c["b"])
			c["stranded"] = float(c.get("stranded", 0.0)) + dt if c.get("over", false) and shows != "green" else 0.0      # (over its line, its light no longer green: how long it has been left in the junction)
			var nose: float = dist - sizes.x - c["half"]
			if c["line"] == "held":
				c["held"] += dt
				c["past"] = maxf(c["past"], -nose)
				c["held_top"] = maxf(c.get("held_top", 0.0), speed)
				if v.get("_bumped") != null and int(v._bumped) > 0:
					c["held_touched"] = true
				waiting = true
				if shows == "green":
					c["pause"] -= dt           # a moment to notice, then away
					if c["pause"] <= 0.0 and not _box_busy(city, c, v, dt):
						c["line"] = "go"
						c["wait"] = 0.0
						stats["red_wait"] += c["held"]
						stats["red_longest"] = maxf(stats["red_longest"], c["held"])
						var crept: float = c["past"] - c.get("past_first", c["past"])
						if crept > float(stats.get("red_crept", 0.0)):
							stats["red_crept"] = crept
							stats["red_crept_who"] = "a %s that first stood %.2f m %s the line, at up to %.2f m/s, touched by something: %s" % [
								v.def_id, absf(c.get("past_first", 0.0)), "past" if c.get("past_first", 0.0) > 0.0 else "short of", c.get("held_top", 0.0), c.get("held_touched", false)]
						if c["past"] > stats["red_past"]:
							stats["red_past"] = c["past"]
							stats["red_worst"] = "%s in a %s, began to stop %s; stood %.2f m past the line, was %.2f m past when let go, and moved at up to %.2f m/s while standing (something touched it then: %s; giving way to cross traffic as it stopped: %s)" % [
								c["driver"], v.def_id, c.get("stop_from", "?"), c.get("past_first", 0.0), c["past"], c.get("held_top", 0.0), c.get("held_touched", false), c.get("gave_way_stopping", false)]
				if c["line"] == "held":
					hold = true
			elif not c.get("over", false):
				if c["line"] == "go" and shows != "green" and nose > 0.5:
					c["line"] = ""                # let go, but the green ran out before it got over the line
				# The choice made on amber is kept: a car that began to stop does not change its
				# mind a metre short, and one that carried on does not stand on its brakes.
				var was_stopping: bool = c.get("stopping", false)
				var must: bool = c["line"] == "" and shows != "green"
				if must and not was_stopping:
					if shows == "amber":
						must = nose > speed * speed / (2.0 * AMBER_STOP) + 2.0 and not c.get("amber_go", false)
						c["amber_go"] = not must
					else:
						must = nose > speed * speed / (2.0 * 3.5) + 1.0     # red, and no room left to stop even braking hard: through it goes
				if shows == "green":
					c["amber_go"] = false
				# (A car that was already stopping and has slid a little past the line still stops.)
				if shows != "green":
					c.erase("box_hold")           # (item 775: the hold for a busy box lasts only while the light stays green)
				if nose < (-1.5 if must and was_stopping else 0.0):      # the nose is over the line: what was showing?
					c.erase("box_hold")
					c["over"] = true
					stats["lights_" + shows] += 1
					if shows == "red":
						stats["red_runs"] = stats.get("red_runs", []) + ["%s>%s at %.1f m/s, was stopping: %s" % [c["a"], c["b"], speed, c.get("stopping", false)]]
				elif shows == "green" and _box_hold_step(c, nose, speed, was_stopping, func() -> bool: return _box_busy(city, c, v, dt)):
					stop_for = nose            # green, but a car let in on another phase is still moving through the middle: wait at the line
					waiting = true
				elif must:
					stop_for = nose
					if nose < 2.0 and speed < 0.5:
						c["line"] = "held"
						c["held"] = 0.0
						c["past"] = -nose
						c["past_first"] = -nose
						stats["red_short_sum"] = float(stats.get("red_short_sum", 0.0)) + nose
						c["held_top"] = 0.0
						c["held_touched"] = false
						c["pause"] = _dice.randf_range(0.2, 0.9)
						stats["red_stops"] += 1
						hold = true
						waiting = true
		var lit_go: bool = kind == "light" and stop_for == INF and not hold
		var through: bool = straight and (lit_go if kind == "light" else city.right_of_way(c["a"], c["b"]))
		c["through"] = through
		var want: float = cruise if through else minf(cruise, sqrt(corner * corner + 2.0 * SLOWING * maxf(0.0, dist - SLOW_FROM - (bx - BOX))))
		if on_way or city.is_way(c["b"], c["next"]):
			# Off a motorway onto a ramp, or off a ramp onto a slower road: down to the next
			# road's speed by the junction, as a driver slows for a sign.
			var next_speed: float = city.road_speed(c["b"], c["next"]) * wet_pace
			want = minf(want, sqrt(next_speed * next_speed + 2.0 * SLOWING * maxf(0.0, dist - 6.0)))
		if absf(angle) >= 0.3:
			want = minf(want, corner)
		if room < INF:                    # no faster than leaves room to stop 2.5 m behind the car ahead
			want = minf(want, leader["seen"].linear_velocity.length() + sqrt(2.0 * SLOWING * maxf(0.0, room - 2.5)))
			if room < 0.0 and lead_ring and not rbt_break.has("abreast"):
				# Overlapping the car ahead on a ring (drawn level with it): drop back, not just keep its pace, or the
				# overlap lasts the whole way round (item 774, run 8).
				# Its pace is read as a rate of turn (item 774, run 10): an inner follower at the outer leader's m/s turns
				# faster than it and so never drops back (the staged nose contact cleared in 12.6 s, against 2.6 s the
				# other way round). Only ever slower, never sped up for an outer follower.
				var lead_pace: float = leader["seen"].linear_velocity.length()
				if ring_mid != Vector2.INF:
					var my_r: float = (Vector2(v.global_position.x, v.global_position.z) - ring_mid).length()
					var its_r: float = (Vector2(leader["seen"].global_position.x, leader["seen"].global_position.z) - ring_mid).length()
					if its_r > 1.0:
						lead_pace *= clampf(my_r / its_r, 0.5, 1.0)
				want = minf(want, maxf(0.0, lead_pace - RING_DROP))
		# Somebody on foot on its line ahead (item 213; mods/base/people/road_sense.json): slower,
		# down to a walking pace beside them and to a stand short of one in front of it; a short
		# horn, once, for one standing in its lanes; and they are asked to step out of its way.
		var looked := Time.get_ticks_usec()
		var foot: Array = _walker_ahead(v, speed) if city.lane_guard else []
		stats["walkers_usec"] = int(stats.get("walkers_usec", 0)) + Time.get_ticks_usec() - looked      # (tools/longdrive.gd, item 265)
		if not foot.is_empty():
			var sense := _road_sense()
			var pid: int = foot[3]
			var gap: float = foot[1]
			var floor_speed: float = float(sense["pass_speed"]) if foot[2] else 0.0
			want = minf(want, floor_speed + sqrt(2.0 * float(sense["slow_plan"]) * maxf(0.0, gap - float(sense["stop_short"]))))
			if int(c.get("slowed_for", 0)) != pid:
				c["slowed_for"] = pid
				stats["walker_slowed"] = int(stats.get("walker_slowed", 0)) + 1
			if (gap < float(sense["honk_within"]) and int(c.get("honked_for", 0)) != pid and j["horns"]) or (not foot[2] and gap < float(sense["aside_within"])):
				_orders.append(["on foot", c, foot[0], gap, foot[2], pid])
		# A long body (the bus) setting off or crawling with somebody already alongside it, inside the
		# length _walker_ahead has passed: it holds still until they are by, at most FLANK_HOLD s a time
		# (item 491: a person at the bus's flank was touched at 1 to 3 m/s).
		if speed < 4.0 and v.body_size is Vector3 and v.body_size.z > 8.0 and city.lane_guard:
			var now := Time.get_ticks_msec()
			if _flank_person(v) != null:
				if not c.has("flank_from"):
					c["flank_from"] = now
				if now - int(c["flank_from"]) < int(FLANK_HOLD * 1000.0):
					want = 0.0
					stats["flank_holds"] = int(stats.get("flank_holds", 0)) + 1
				c["flank_seen"] = now
			elif c.has("flank_from") and now - int(c.get("flank_seen", now)) > 2000:
				c.erase("flank_from")
		if stop_for < INF and not c.get("stopping", false):
			c["stop_from"] = "%.1f m from the line at %.1f m/s on %s" % [stop_for, speed, shows]
		c["stopping"] = stop_for < INF
		if stop_for < INF:            # (aiming a good metre short: a car is still rolling a little when its plan says stop)
			want = minf(want, sqrt(2.0 * SLOWING * maxf(0.0, stop_for - 1.3 - 0.08 * speed)))
		if c.has("bus"):              # a bus: in to its stop, and standing there while its doors are open (mods/base/scripts/buses.gd)
			var to_stop: float = c["bus"].halt_for(c, done)
			if to_stop < INF:
				want = minf(want, sqrt(2.0 * SLOWING * maxf(0.0, to_stop - 0.3 - 0.08 * speed)))
			if c["bus"].holding(c):
				hold = true
				waiting = true
		# A railroad crossing shut ahead (mods/base/scripts/crossings.gd, item 789): to a stand short of
		# its line, waiting (not stuck) until its gates are up. A car fleeing the police runs it.
		c.erase("x_wait")
		c.erase("x_stop")
		if c["x_on"]:
			var to_x: float = v.to_x      # (_look_out)
			c["x_to"] = to_x                # (tools/crossing.gd's trace of a car that reached the track)
			if to_x < INF:
				c["x_stop"] = true          # (braked to the plan as at a red light, below: the soft brake let a car 16 m/s onto the track)
				want = minf(want, sqrt(2.0 * SLOWING * maxf(0.0, to_x - 1.0 - 0.08 * speed)))
				if to_x < 12.0 and speed < 1.0:
					waiting = true
					c["x_wait"] = true
					if to_x < 2.5:
						hold = true
		# The wreck: round it now if the way is clear and it is near enough; otherwise come
		# to a stand WRECK_SHORT m short of it and wait for the way to clear (not stuck: it
		# does not back up into the car behind).
		var wreck_wait := false
		if c.get("round") != null:
			want = minf(want, WRECK_ROUND_SPEED)
			var f: Array = _footprint(v, from, dir)
			var w_at: Array = c["round_lies"]
			var out_far: bool = f[2] > w_at[3] + 0.2 or f[3] < w_at[2] - 0.2
			if not out_far and w_at[0] - f[1] < 6.0:
				want = minf(want, WRECK_CREEP)      # not out far enough yet: slowly, turning out
		elif not block.is_empty():
			var to_wreck: float = float(block["near"]) - done - c["half"]
			var side_off = _round_side(c, v, from, dir, done, block, all_cars, city) if to_wreck < WRECK_PASS_FROM else null
			if side_off != null:
				c["round"] = block["node"]
				c["round_aside"] = side_off
				c["round_ab"] = [c["a"], c["b"]]
				c["round_end"] = float(block["far"]) + c["half"] + 3.0
				c["round_lies"] = [block["near"], block["far"], block["left"], block["right"]]
				stats["wreck_round"] = int(stats.get("wreck_round", 0)) + 1
				want = minf(want, WRECK_ROUND_SPEED)
			else:
				var hw: float = float(c.get("hw", 0.9))
				var edges: Vector2 = _road_edges(c, city, hw)
				var lane_mid: float = _lane_off(city, c["a"], c["b"], c["lane"])
				var shift := INF                  # how far aside it must go, the nearer way round
				for o in _round_options(block, hw, edges.x, edges.y):
					shift = minf(shift, absf(o - lane_mid))
				if shift == INF:
					shift = 0.0                   # no way round: it waits WRECK_SHORT back
				var wait_at: float = maxf(WRECK_SHORT, WRECK_TURN_OUT * shift + 2.0)       # (far enough back to turn out round it from a stand)
				want = minf(want, sqrt(2.0 * SLOWING * maxf(0.0, to_wreck - wait_at)))
				wreck_wait = to_wreck < wait_at + 4.0
				if wreck_wait and not c.get("wreck_waited", false):
					c["wreck_waited"] = true
					stats["wreck_waited"] = int(stats.get("wreck_waited", 0)) + 1
				waiting = waiting or wreck_wait       # (so the cars queued behind it are waiting too, not stuck)
		if queued and _at_lights.has(thing):
			waiting = true
		if waiting:
			_at_lights[v.node] = true
		else:
			_at_lights.erase(v.node)
		# A line across the lane: come up to it and cross when it is this car's turn. At a
		# stop line every driver stands (or rolls, if that is the driver); at a give-way
		# line nobody need stand if the way is clear.
		var lined: bool = kind != "" and kind != "light"
		var rolls: bool = c["roll"] or kind == "give_way"
		# Item 389: coming up to the line, keep to the plan closely, as at a red light. With the loose hold
		# a car with weak brakes for its weight (the Borg 220, item 378) that rolls came in at 3.5 m/s a
		# fifth of a metre short and stood 1.0 to 1.2 m past the line (tools/traffic.gd's "past_who").
		c["lining"] = false
		if lined and c["line"] != "go":
			var jn: Vector2i = c["b"]
			var to_line: float = dist - sizes.x - c["half"]        # from the car's nose to the line
			c["lining"] = c["line"] == "" and to_line < 25.0
			if c["line"] == "":
				var creep: float = 2.5 if rolls else 0.0           # a driver who rolls arrives still moving
				want = minf(want, sqrt(creep * creep + 2.0 * SLOWING * maxf(0.0, to_line - 0.5 - 0.08 * speed)))      # (a fast car plans a little short: brakes take a moment to bite)
				if to_line < 2.0 and speed < (3.5 if rolls else 0.5):
					c["line"] = "held"
					c["held"] = 0.0
					c["first_for"] = 0.0
					c["held_from"] = [to_line, speed]      # (where and how fast it was when held began: stats["past_who"])
					c["stood"] = false
					c["past"] = -INF
					c["pause"] = 0.0 if rolls else _dice.randf_range(float(c["pause_range"][0]), float(c["pause_range"][1]))
					if not _queues.has(jn):
						_queues[jn] = []
					_queues[jn].append(c)
			if c["line"] == "held":
				c["held"] += dt
				c["past"] = maxf(c["past"], -to_line)
				if speed < 0.3:
					c["stood"] = true
				var queue: Array = _queues.get(jn, [])
				var first: bool = queue.is_empty() or is_same(queue[0], c)
				# Item 389: patience runs out only on time spent first in the queue. Counted from the line, the
				# third or fourth car at a busy four-way stop (item 373 brought the traffic nearer: 9 to 13 of
				# 64 in tools/traffic.gd) waited out WAIT_LIMIT behind the others and went without its turn, two
				# cars in the junction at once. A junction blocked for good still frees: its first car goes.
				if first:
					c["first_for"] = float(c.get("first_for", 0.0)) + dt
				var turn: bool = first and _junction_free(jn, v, all_cars, city, sizes, c["a"], c.get("next"))
				# The line's patience never lets a car on from a ring's arm while one leaving by that arm is still in
				# the mouth: at north's place 8 it let the waiting car go into the leaver, nose to nose (item 774, run 5).
				var mouth: bool = not turn and not rbt_break.has("limit") and _mouth_busy(jn, v, city, sizes, c["a"])
				if (turn and c["held"] >= c["pause"]) or (not mouth and float(c.get("first_for", 0.0)) > (GIVE_WAY_LIMIT if kind == "give_way" else WAIT_LIMIT)):
					if not turn:
						stats["went_anyway"] += 1
					if kind == "give_way":
						stats["gave_way"] += 1
						if c["stood"]:
							stats["gave_way_stood"] += 1
					else:
						stats["stops" if c["stood"] else "rolled"] += 1
					if not c["stood"] and not rolls:
						stats["ran_line"] += 1          # a driver who should have stood went without standing
					if c["past"] > stats["past_line"]:
						var hf: Array = c.get("held_from", [0.0, 0.0])
						stats["past_who"] = "a %s%s, held from %.2f m short at %.1f m/s, for %.1f s (%.1f s first)%s" % [v.kind, " who rolls" if rolls else "",
							hf[0], hf[1], c["held"], float(c.get("first_for", 0.0)), ", gone without its turn" if not turn else ""]
					stats["past_line"] = maxf(stats["past_line"], c["past"])
					for n in queue.size():
						if is_same(queue[n], c):
							queue.remove_at(n)
							break
					c["line"] = "go"
					c["in"] = jn
					_crossing[jn] = c
					c["wait"] = 0.0
				else:
					hold = true
					waiting = true
					_at_lights[v.node] = true       # (standing at a line, as at a red light: the cars queued behind it are waiting, not stuck)
		c["still"] = c["still"] + dt * (0.2 if queued else 1.0) if speed < 0.5 and c["back"] <= 0.0 and not hold and not waiting and not wreck_wait else 0.0
		c["idle"] = c["idle"] + dt if speed < 0.5 and not hold and not waiting else 0.0
		if c["idle"] > GIVE_UP_AFTER:
			_orders.append(["give up", c])
		if c["still"] > STUCK_AFTER:
			c["still"] = 0.0
			c["wait"] = 0.0
			c["back"] = _dice.randf_range(1.2, 2.4)       # not all the same, or two cars dodge each other in step for ever
			c["dodge"] = 6.0
			c["side"] = -c["side"]
			stats["went_round"] += 1
			if on_way and way["one_way"]:
				stats["ramp_backed"] = int(stats.get("ramp_backed", 0)) + 1      # (backing up a few metres on a one-way road is going round something, not going the wrong way)
		c["since_back"] = 0.0 if c["back"] > 0.0 else float(c.get("since_back", 99.0)) + dt
		if c["back"] > 0.0:
			_orders.append(["back", c])      # (where its wheels are and where the asphalt ends: the main thread's, _back_up)
			continue
		# (Item 786: a reverse just ended, cut or run out, the car still rolling back is braked to a stand
		# before the dodge drives on: rolling on at 2.7 m/s with no throttle took it 1.75 m off the asphalt.)
		if not blind_back and float(c["since_back"]) < 2.0 and v.linear_velocity.dot(v.global_basis.z) < -0.3:
			v.in_steer = 0.0
			v.in_throttle = 0.0
			v.in_brake = 1.0
			v.decided = true
			continue
		v.decided = true
		v.in_steer = clampf(angle * 1.6, -1.0, 1.0)
		if not ring.is_empty() and not hairpin:
			# On a ring, the lock the arc to the aim needs from the back axle (pure pursuit), not a share of
			# the bearing: a share of it left a long car (the Borg 220's 8.3 m turning circle) short of the
			# lock a 17.5 m ring needs, and it settled 1.3 m outside the lane (item 774).
			var wb: float = c["wb"]
			var lz: float = local.z + wb * 0.5
			var ld2: float = maxf(1.0, local.x * local.x + lz * lz)
			# Only while the aim is ahead of the back axle. With it behind (a car pushed off the ring down an arm,
			# facing away), pure pursuit gives next to no lock, and the car drove straight on away from its ring:
			# a runabout shoved out at the south ring's place 8 was 48 m off at 34 s, still on its ring stretch
			# (item 774's fourth pass; north's runaway at 168 s the same). Then the bearing's full lock, above.
			if lz > 0.0 or rbt_break.has("behind"):
				v.in_steer = clampf(atan(wb * 2.0 * local.x / ld2) / maxf(0.05, float(v.max_steer)), -1.0, 1.0)
		if hold:
			v.in_throttle = 0.0
			v.in_brake = 1.0
			continue
		# Give way: where there is no line, do not drive into a junction another car is
		# already crossing. Traffic going straight along this same road, either way, is not
		# crossing anything: two cars pass each other on a main road without braking.
		# A car turning across the oncoming lane (traffic keeps right, so a left turn) waits
		# for oncoming traffic too: what is in the junction, and what will be in a moment.
		var junction: Vector3 = city.corner_pos(c["b"])
		var crossing := false
		var patience := 4.0
		# (Where a way only bends or carries on there is nothing to cross.)
		if dist > bx + 2.5 and dist < maxf(bx + 12.5, bx + 3.5 + speed * 1.6) and not lined and not (on_way and city.arms(c["b"]).size() <= 2):
			var my_way := _heading(city, c["a"], c["b"])
			var next_way := _heading(city, c["b"], c["next"])
			var across: bool = not straight and my_way.x * next_way.y - my_way.y * next_way.x <= 0
			var passing: Dictionary = {}          # traffic that is only going along this road
			for o in cars:
				if is_same(o, c):
					continue
				var way_o := _heading(city, o["a"], o["b"])
				var onward = o.get("next")
				var same: bool = way_o.dot(my_way) > 0.85
				var oncoming: bool = way_o.dot(my_way) < -0.85
				if (same or (oncoming and not across)) and (o["a"] == c["b"] or (o["b"] == c["b"] and onward != null and _straight_on(city, o["a"], o["b"], onward))):
					passing[o["seen"]] = true
				elif on_way and o["a"] == c["b"] and o.get("came") == c["a"]:
					passing[o["seen"]] = true         # (it came along this road ahead of me and has gone on, whichever way: it is not across my way)
				elif across and oncoming and o["b"] == c["b"] and o["line"] != "held" and is_instance_valid(o["node"]):
					# Oncoming, not yet in the junction. One turning across my road the other way is no trouble.
					var turns_across := false
					if onward != null and not _straight_on(city, o["a"], o["b"], onward):
						var its_turn := _heading(city, o["b"], onward)
						turns_across = way_o.x * its_turn.y - way_o.y * its_turn.x <= 0
					var pace: float = o["seen"].linear_velocity.length()
					# ...on a square grid. Where the turning is shallow (off an avenue onto a street at
					# 45 degrees), each crosses the other's lane in the middle: the nearer goes first.
					if turns_across and (my_way.dot(next_way) > 0.5 or way_o.dot(_heading(city, o["b"], onward)) > 0.5):
						var its_off: float = _off(o["seen"], junction)
						var my_off: float = _off(v, junction)
						if its_off < my_off - 0.5 or (absf(its_off - my_off) <= 0.5 and o["seen"].id < v.id):
							crossing = true
					elif not turns_across and pace > 1.0 and _off(o["seen"], junction) < bx + pace * GAP:
						crossing = true
			for other in all_cars:
				if other != v and not passing.has(other) and _off(other, junction) < bx and other.linear_velocity.length() > 0.5 \
						and (kind != "light" or box_old or not other.autopilot or not _off_my_path(_car_of(other.node), c, junction)):
					# (Item 775: under lights, not for a traffic car from my own arm, the one ahead of me, nor one past the
					# middle and leaving, away from my path. W's front car stood under its green for those.)
					crossing = true
			# Let go by a green light: not while a car the last phase let over its line is still in
			# the junction, standing there to turn across its oncoming lane. Where an avenue crosses a
			# corner of the squares the junction is 30 m across, more than the all-red gap clears, and
			# such a car set off on its red, once its oncoming traffic had stopped, into the cars let go
			# across it (Iteration 162). Only for STRANDED_MOST seconds from its light leaving green (the
			# amber and the all-red, and a few seconds of the new green): one that cannot go (the queue
			# on the road it is going into reaching back into the junction) held the green's whole
			# queue through round after round.
			if shows == "green" and stranded_wait:
				for o in cars:
					if not is_same(o, c) and o["b"] == c["b"] and o.get("over", false) and float(o.get("stranded", 0.0)) < STRANDED_MOST and is_instance_valid(o["node"]) and city.light_for(o["a"], o["b"]) != "green" \
							and _off(o["seen"], junction) < bx + 4.0:
						crossing = true
			if across:
				patience = ACROSS_LIMIT
				if not c.get("across_seen", false):
					c["across_seen"] = true
					stats["across"] += 1
				if crossing and not c.get("across_waited", false):
					c["across_waited"] = true
					stats["across_waited"] += 1
				if crossing and c["wait"] >= patience and c["wait"] - dt < patience:
					stats["across_went_anyway"] += 1
		if crossing and thing == null and c["wait"] < patience:
			c["still"] = 0.0          # waiting for a gap to cross in is not being stuck: it goes when the gap comes, or its patience runs out (counted as stuck, it backed into the car queued behind it: the slip road off a town corner, region.json)
		if (crossing or thing != null) and (c["wait"] < patience or queued) and c["dodge"] <= 0.0:
			c["wait"] += dt        # wait for the road to clear, but not forever
			if thing != null and not queued and c["wait"] >= HONK_AFTER and c["wait"] - dt < HONK_AFTER and _dice.randf() < 0.6 and j["horns"]:
				v.honk_for(_dice.randf_range(0.25, 0.7))
				stats["honks"] += 1
			v.in_throttle = 0.0
			v.in_brake = 1.0
			if thing == null and dist > bx + 4.0:   # nothing in the way yet: ease down to stop short of the junction, so nobody behind is caught out
				v.in_brake = clampf((speed - sqrt(2.0 * 3.0 * (dist - bx - 3.5)) + 0.3) * 0.8, 0.0, 1.0)
				# A red light as well: its line comes first. (Easing down to 13 m from the middle
				# puts a long vehicle's nose a metre over the line, which is 11.6 m from it.)
				if c["stopping"]:
					c["gave_way_stopping"] = true
					v.in_brake = maxf(v.in_brake, 1.0 if want < 0.2 else clampf((speed - want) * 1.5, 0.0, 1.0))
		else:
			if speed > 1.0:
				c["wait"] = 0.0
			v.in_throttle = clampf((want - speed) * 0.6, 0.0, 1.0)
			v.in_brake = 1.0 if want < 0.2 else clampf((speed - want - 0.4) * 0.6, 0.0, 1.0)
			if (c["stopping"] or c.get("lining", false) or c.get("x_stop", false)) and want >= 0.2:       # coming up to a red light or a line: keep to the plan closely, so the stop is at the line
				v.in_brake = clampf((speed - want) * 1.5, 0.0, 1.0)
	j["ms"] = float(j["ms"]) + (Time.get_ticks_usec() - began) / 1000.0


## A car at its junction goes on to the road it chose on the way here, and chooses the one after.
func _move_on(city, c: Dictionary, v: Seen, wet_pace: float) -> void:
	if c.get("through", false):       # it had the right of way and went straight on: how fast?
		stats["through"] += 1
		stats["through_slowest"] = minf(stats["through_slowest"], v.linear_velocity.length())
		stats["through_share"] += v.linear_velocity.length() / maxf(0.1, city.road_speed(c["a"], c["b"]) * wet_pace)
	var onward: Vector2i = c["next"]
	c["came"] = c["a"]            # (the tests ask which way a car in a junction came from)
	c["a"] = c["b"]
	c["b"] = onward
	c["next"] = c["bus"].next_of(c) if c.has("bus") else _next_for(city, c)      # (a bus keeps to its route)
	c["line"] = ""
	c["through"] = false
	c["over"] = false
	c["box_wait"] = 0.0
	c.erase("box_hold")
	c["stopping"] = false
	c["gave_way_stopping"] = false
	c["amber_go"] = false
	c["across_seen"] = false
	c["across_waited"] = false


## One decision of a car backing up (c["back"] seconds more of it).
func _back_up(city: Node, c: Dictionary, v: Node3D) -> void:
	c["back"] -= float(c["think_dt"])
	# Item 786: not blind. Each wheel where it will be in BACK_LOOK s: near the edge the wheel
	# straightens; at the edge, and going further over, the reverse stops there and the dodge begins.
	var steer: float = 0.8 * c["side"]
	if not blind_back:
		var look: Vector3 = v.linear_velocity * BACK_LOOK
		var turn: Vector3 = v.angular_velocity * BACK_LOOK
		var cut := false
		for w: Node3D in _wheels_of(c, v):
			var now_p: Vector3 = w.global_position
			var then_p: Vector3 = now_p + look + turn.cross(now_p - v.global_position)
			var then_past: float = _past_edge(city, then_p)
			if then_past > -BACK_CUT and then_past > _past_edge(city, now_p):
				cut = true
			elif then_past > -BACK_STRAIGHT:
				steer = 0.0
		if cut:
			c["back"] = 0.0
			stats["back_cut"] = int(stats.get("back_cut", 0)) + 1
			v.in_steer = 0.0
			v.in_throttle = 0.0
			v.in_brake = 1.0
			return
	v.in_steer = steer
	v.in_throttle = -1.0
	v.in_brake = 0.0


## A car that has got nowhere for GIVE_UP_AFTER seconds goes, once no player is near or can see it.
func _give_up(main: Node, c: Dictionary, v: Node3D) -> void:
	var near := INF
	for p in main.players.get_children():
		near = minf(near, p.global_position.distance_to(v.global_position))
	if near > 40.0 and (view_old or _in_view(main, v.global_position) == INF):      # (item 291: not while one can see it)
		stats["gave_up"] += 1
		note_gone(v, "gave up")
		v.queue_free()
		cars.erase(c)


## A short horn, once, for somebody on foot standing in this car's lanes ahead; and one in front of it is asked to step
## out of its way.
func _mind_walker(city: Node, c: Dictionary, v: Node3D, person, gap: float, beside: bool, pid: int) -> void:
	if not is_instance_valid(person):
		return
	var sense := _road_sense()
	if gap < float(sense["honk_within"]) and int(c.get("honked_for", 0)) != pid and city.in_lanes(person.global_position + Vector3.DOWN * 0.95) \
			and bool(Rules.get_value("base:traffic_horns", true)):
		c["honked_for"] = pid
		var hs: Array = sense["honk_secs"]
		v.honk_for(randf_range(float(hs[0]), float(hs[1])))
		stats["honks"] += 1
		stats["walker_honks"] = int(stats.get("walker_honks", 0)) + 1
	if not beside and gap < float(sense["aside_within"]) and person.has_method("step_aside"):
		# (one in front of it steps to its right, the near verge of its own side; one already
		# beside its line is left to walk on: sent "away from the car" they could cross its nose)
		person.step_aside(_right((v.global_basis.z * Vector3(1, 0, 1)).normalized()), float(sense["aside_secs"]))


## perf/overnight: does this car leave deciding to a later step? Only past reach.json's think_far from every player,
## on its own beat (its instance id spreads the cars over the steps). Never while it backs up, dodges, goes round a
## wreck, flees or has a temper up; and while it moves, never while it comes to a line or a light, waits, crosses or
## nears a junction (think_junction m). Standing on its brakes, it may wait its turn on the beat. Past think_far2
## (item 654) its beat is think_every2, and coming to a line or a junction it keeps think_every's (_think_every).
## The step it skips is owed to it (c["think_owed"]) and added to its next decision's time.
func _thinks_later(main: Node, c: Dictionary, v: Node3D, delta: float, probe: Dictionary = {}) -> bool:
	var every := _think_every(main, c, v, probe)
	if every <= 1 or (int(probe.get("frame", Engine.get_physics_frames())) + v.get_instance_id()) % every == 0:
		return false
	c["think_owed"] = float(c.get("think_owed", 0.0)) + delta
	stats["think_skipped"] = int(stats.get("think_skipped", 0)) + 1
	return true


## How many steps apart this car decides: 1 is every step. The exceptions are settled first and the beat is applied
## once, in _thinks_later (item 654, run 2: an early "on think_every's beat, decide" let a far car decide every second
## step on straight roads too, 30 decisions in 60 steps where think_every2 4 means 15). probe (the flight check's,
## tools/heli_frames.gd): "near2" for the nearest player's squared distance, "moving" and "to_junction" for the car's.
func _think_every(main: Node, c: Dictionary, v: Node3D, probe: Dictionary = {}) -> int:
	var every := int(reach["think_every"])
	if every <= 1 or float(reach["think_far"]) <= 0.0:
		return 1
	if float(c["back"]) > 0.0 or float(c["dodge"]) > 0.0 or c.get("round") != null or float(c.get("rage", 0.0)) > 0.0 or c.get("flee", false):
		return 1
	var near2 := INF
	if probe.has("near2"):
		near2 = float(probe["near2"])
	else:
		for p in main.players.get_children():
			near2 = minf(near2, (p as Node3D).global_position.distance_squared_to(v.global_position))
	if near2 < float(reach["think_far"]) * float(reach["think_far"]):
		return 1
	# Item 654: past think_far2 from every player (a helicopter's or a fast car's traffic, most of it, at downtown's
	# 31 m/s and 46 m up almost none was within think_far) a car decides every think_every2 steps as it drives,
	# and coming to a line or a junction every think_every steps, not every step: 4 and 2 steps are 67 and 33 ms
	# of held controls, under a metre at a city street's speed, seen from 120 m.
	var far2: float = float(reach["think_far2"])
	var every2: int = int(reach["think_every2"])
	var far_tier: bool = far2 > 0.0 and every2 > every and near2 >= far2 * far2
	# Standing on its brakes (at a light, a line, in a queue, waiting for a gap): its controls are the same next step
	# whatever it decides, but when it is to go; that waits a few steps at most, and its waiting is timed in full.
	var moving: bool = bool(probe["moving"]) if probe.has("moving") else \
			not (v.linear_velocity.length() < 0.5 and float(v.in_brake) >= 1.0 and float(v.in_throttle) <= 0.0)
	if moving:
		var exact: bool = c["line"] != "" or c.get("stopping", false) or c.get("lining", false) or c["in"] != null or c.get("over", false) \
				or float(c.get("wait", 0.0)) > 0.0 or (_at_lights.has(v) and probe.is_empty())
		if not exact:
			var to_junction: float = float(probe["to_junction"]) if probe.has("to_junction") else \
					((main.city.corner_pos(c["b"]) - v.global_position) * Vector3(1, 0, 1)).length()
			exact = to_junction < float(reach["think_junction"])
		if exact:
			return every if far_tier else 1
	return every2 if far_tier else every


## Item 298: drivers with a temper. A traffic car a player's vehicle hits ("by" in vehicle_crashed,
## at "from_speed" m/s or more) answers it by its driver's temper (drivers/: "temper" [least, most],
## each car a number between): with a chance of temper times "chance" it turns on that player for
## "secs" times (0.5 + temper) seconds, horn going, and drives at them at up to "speed" m/s to ram
## them back, giving up past "gives_up" metres. Then it goes back to its road. A wreck, or a player
## taking the car, ends it. --alive-break=meek: nobody answers (tools/alive.gd temper must FAIL).
const RAGE := {"chance": 0.9, "secs": 14.0, "speed": 16.0, "from_speed": 2.0, "gives_up": 90.0}
var meek := OS.get_cmdline_user_args().has("--alive-break=meek")
func _rammed(info: Dictionary) -> void:
	if not multiplayer.is_server() or meek:
		return
	var v = info.get("vehicle")
	var by := int(info.get("by", 0))
	if by == 0 or not is_instance_valid(v):
		return
	for c in cars:
		if c["node"] != v or c.has("bus") or float(c.get("rage", 0.0)) > 0.0:
			continue
		var conf: Dictionary = RAGE.duplicate()
		conf.merge(c.get("rage_conf", {}), true)
		var temper := float(c.get("temper", 0.0))
		if float(info.get("speed", 0.0)) < float(conf["from_speed"]) or randf() >= temper * float(conf["chance"]):
			stats["shrugged"] = int(stats.get("shrugged", 0)) + 1
			return
		c["rage"] = float(conf["secs"]) * (0.5 + temper)
		c["rage_at"] = by
		c["rage_speed"] = float(conf["speed"])
		c["rage_gives_up"] = float(conf["gives_up"])
		stats["rages"] = int(stats.get("rages", 0)) + 1
		v.honk_for(1.2)
		Hooks.emit("driver_enraged", {"vehicle": v, "at": by, "temper": temper})
		return


# Far cars without physics (item 373; docs/lessons/what_we_missed.md row 5: beyond about 20 m the old
# games ran a car on reduced physics with no collisions). A traffic car farther than reach.json's
# physics_from from every player is frozen (kinematic) and moved along its road by the same driver's
# controls (in_throttle, in_brake, in_steer) through a plain model of a car: speed, a turn by its
# steer, its height and pitch from the road under it. It gets its full physics back nearer than
# physics_back plus physics_lead seconds of the closing speed, so it is a real body before it can
# touch anything near a player (their mistake: far cars drove through walls). Not a bus, a patrol,
# a wreck, an angry driver or a stolen car. --physics-all: every car a full body at every distance,
# as before (the check's break: tools/cost_tour.gd --cost-tour-only=pickup).
var physics_all := OS.get_cmdline_user_args().has("--physics-all")
const GHOST_WHEELBASE := 2.7      # metres: the plain model's wheelbase
const GHOST_BRAKE := 8.0          # metres a second each second at full brake
const GHOST_DRAG := 0.04          # share of its speed lost each second, rolling and air
const GHOST_BACK_MOST := 3.0      # metres a second backing up


func _ghosts(main: Node, delta: float) -> void:
	var from := float(reach["physics_from"])
	if physics_all or from <= 0.0:
		return
	var city = main.city
	var people: Array = []          # [where, metres a second over the ground]
	for p in main.players.get_children():
		people.append([p.global_position, (_moving.get(p, Vector3.ZERO) as Vector3).length()])
	if people.is_empty():
		return
	var back := float(reach["physics_back"])
	var lead := float(reach["physics_lead"])
	var frozen := 0
	for c in cars:
		var v = c["node"]
		if not is_instance_valid(v) or c.has("bus") or v.has_meta("patrol") or v.wrecked or v.driver_id != 0 or float(c.get("rage", 0.0)) > 0.0:
			continue
		var at: Vector3 = v.global_position
		var ghost: bool = c.has("ghost_s")
		var pace: float = absf(float(c["ghost_s"])) if ghost else v.linear_velocity.length()
		var near := INF                 # metres to the nearest player, less what the two close in physics_lead
		var really := INF               # ...and not less it
		for pl: Array in people:
			var d: float = (pl[0] as Vector3).distance_to(at)
			really = minf(really, d)
			near = minf(near, d - (float(pl[1]) + pace) * lead)
		if ghost:
			stats["ghost_nearest"] = minf(float(stats.get("ghost_nearest", INF)), really)
			if near < back:
				_ghost_wake(c, v)
				stats["ghosts_woken"] = int(stats.get("ghosts_woken", 0)) + 1
				continue
			_ghost_step(city, c, v, delta)
			frozen += 1
		elif near > from:
			c["ghost_s"] = v.linear_velocity.dot(v.global_transform.basis.z)
			c["ghost_off"] = at.y - city.road_height(c["a"], c["b"], at.x, at.z)
			v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
			v.freeze = true
			stats["ghosts_made"] = int(stats.get("ghosts_made", 0)) + 1
			frozen += 1
	stats["ghosts"] = frozen
	stats["ghosts_most"] = maxi(int(stats.get("ghosts_most", 0)), frozen)


## A ghost that is to be a body again: its speed given back along its nose.
func _ghost_wake(c: Dictionary, v: Node) -> void:
	var s := float(c.get("ghost_s", 0.0))
	c.erase("ghost_s")
	c.erase("ghost_off")
	v.freeze = false
	v.linear_velocity = v.global_transform.basis.z * s
	v.angular_velocity = Vector3.ZERO


## Before the driving: a ghost wrecked, taken by a player or angered is a body again at once.
func _ghosts_wake_odd() -> void:
	for c in cars:
		var v = c["node"]
		if c.has("ghost_s") and is_instance_valid(v) and (v.wrecked or v.driver_id != 0 or float(c.get("rage", 0.0)) > 0.0):
			_ghost_wake(c, v)


## One step of a ghost: the driver's controls through a plain car, along the road under it.
func _ghost_step(city: Node, c: Dictionary, v: Node, delta: float) -> void:
	var s := float(c["ghost_s"])
	var power := float(v.engine_power) * float(Rules.get_value("base:vehicle_power", 1.0)) / maxf(float(v.mass), 1.0)
	s += float(v.in_throttle) * power * delta
	var stop := float(v.in_brake) * GHOST_BRAKE * delta + absf(s) * GHOST_DRAG * delta
	s = signf(s) * maxf(0.0, absf(s) - stop)
	s = maxf(s, -GHOST_BACK_MOST)
	var fwd: Vector3 = (v.global_transform.basis.z * Vector3(1, 0, 1)).normalized()
	var turn := s * tan(float(v.in_steer) * float(v.max_steer)) / GHOST_WHEELBASE
	fwd = fwd.rotated(Vector3.UP, turn * delta)
	var p: Vector3 = v.global_position + fwd * s * delta
	var ground: float = city.road_height(c["a"], c["b"], p.x, p.z)
	var rise: float = city.road_height(c["a"], c["b"], p.x + fwd.x * 1.5, p.z + fwd.z * 1.5) - city.road_height(c["a"], c["b"], p.x - fwd.x * 1.5, p.z - fwd.z * 1.5)
	p.y = ground + float(c["ghost_off"])
	var nose := (fwd * 3.0 + Vector3.UP * rise).normalized()
	v.global_transform = Transform3D(Basis.looking_at(-nose, Vector3.UP), p)
	v.linear_velocity = nose * s
	c["ghost_s"] = s


func _rage_step(main: Node, c: Dictionary, v: Node, delta: float) -> void:
	c["rage"] = float(c["rage"]) - delta
	var p: Node3D = main.players.get_node_or_null(str(int(c.get("rage_at", 0))))
	var there: Vector3 = (p.vehicle.global_position if is_instance_valid(p.get("vehicle")) else p.global_position) if p != null else Vector3.INF
	if p == null or bool(p.get("dead")) or v.global_position.distance_to(there) > float(c.get("rage_gives_up", 90.0)):
		c["rage"] = 0.0
	if float(c["rage"]) <= 0.0:
		c["rage"] = 0.0
		c["wait"] = 0.0
		c["still"] = 0.0
		stats["rage_ended"] = int(stats.get("rage_ended", 0)) + 1
		return
	var local: Vector3 = v.global_transform.affine_inverse() * Vector3(there.x, v.global_position.y, there.z)
	var angle := atan2(local.x, local.z)
	var speed: float = v.linear_velocity.length()
	if local.z < -2.0 and absf(angle) > 2.4 and speed < 3.0:      # right behind: back round first
		v.in_steer = -signf(angle) * 0.8
		v.in_throttle = -1.0
		v.in_brake = 0.0
		return
	v.in_steer = clampf(angle * 1.8, -1.0, 1.0)
	v.in_throttle = 1.0 if speed < float(c.get("rage_speed", 16.0)) else 0.0
	v.in_brake = 0.0
	if int(v.get("_bumped_by")) == int(c["rage_at"]) and int(v.get("_bumped")) > 0:
		stats["rage_hits"] = int(stats.get("rage_hits", 0)) + 1


## A driver for a new traffic car: one of the drivers/ files, commoner ones oftener, and
## what follows from it for this car. (Merged into the car's entry in `cars`.)
func _new_driver(v: Node) -> Dictionary:
	var all: Dictionary = Mods.data("drivers")
	var id := ""
	var total := 0.0
	for d in all:
		total += maxf(0.0, float(all[d].get("share", 1.0)))
	var roll := randf() * total
	for d in all:
		roll -= maxf(0.0, float(all[d].get("share", 1.0)))
		if roll <= 0.0:
			id = d
			break
	var driver: Dictionary = DRIVER.duplicate()
	driver.merge(all.get(id, {}), true)
	var tally: Dictionary = stats["drivers"]
	tally[id] = int(tally.get(id, 0)) + 1
	var def: Dictionary = Mods.defs.get(v.def_id, {})
	var body: Array = def.get("body", [1.8, 0.6, 4.4])
	var between: Array = driver["speed"]
	return {
		"driver": id,
		"speed": randf_range(float(between[0]), float(between[1])) * float(def.get("traffic_speed", 1.0)),
		"corner": float(driver["corner"]),
		"roll": str(driver["stop"]) == "roll",
		"pause_range": driver["pause"],
		"gap": float(driver["gap"]),
		"wet_speed": float((driver["wet"] as Dictionary).get("speed", 0.85)),    # shares of speed and following room on a road wet through
		"wet_gap": float((driver["wet"] as Dictionary).get("gap", 1.4)),
		"temper": randf_range(float(driver["temper"][0]), float(driver["temper"][1])) if driver["temper"] is Array and driver["temper"].size() == 2 else 0.0,
		"rage_conf": driver["rage"] if driver["rage"] is Dictionary else {},
		"half": float(body[2]) * 0.5,      # from the middle of the car to its nose
		"hw": float(body[0]) * 0.5,        # from the middle of the car to its side
		"line": "",                        # at a stop line: "" coming up to it, "held" standing at it, "go" let across
		"in": null,                        # the junction it has been let across and has not yet left
		"held": 0.0, "pause": 0.0, "stood": false, "past": 0.0,
	}


## Which road a car takes after the one it is on (from a into b): any way out of b but
## back the way it came, unless that is the only way. On a main road, carrying straight on
## along it is likelier than turning off; on a way, keeping to the same way is (so a ramp
## is taken now and then, not by every other car). `city.roads` lists only the roads that
## may be driven out of b, so a one-way stretch is never chosen against its run.
func _pick_next(city: Node, a: Vector2i, b: Vector2i) -> Vector2i:
	var options: Array = _choices(city, a, b)
	if options.is_empty():
		return a
	var rank: int = city.road_rank(a, b)
	var here = city.way_of(a, b)
	var total := 0.0
	var weights: Array = []
	for n in options:
		var w := STAY_ON if rank > 0 and n - b == b - a and city.road_rank(b, n) >= rank else 1.0
		if here != null or city.is_way(b, n):
			var there = city.way_of(b, n)
			w = STAY_ON if here != null and there != null and int(there["index"]) == int(here["index"]) else 1.0
		weights.append(w)
		total += w
	var roll := randf() * total
	for i in options.size():
		roll -= weights[i]
		if roll <= 0.0:
			return options[i]
	return options[-1]


## The single-lane roundabout a way is, or {} (item 774): named roundabout_*, closed and one-way, as
## tools/check_ways.py tells one. Its middle and its lane's middle radius are worked out once.
func _ring(city, way) -> Dictionary:
	if way == null or not bool(way.get("closed", false)) or not bool(way.get("one_way", false)) or not String(way["name"]).begins_with("roundabout_"):
		return {}
	var i: int = int(way["index"])
	if not _rings.has(i):
		_settle()                    # (as in _sizes)
		var pts: Array = []
		for k: Vector2i in way["keys"]:
			var f: Vector2 = city.corner_flat(k)
			if pts.is_empty() or (pts[0] as Vector2).distance_to(f) > 0.1:
				pts.append(f)
		var mid := Vector2.ZERO
		for f: Vector2 in pts:
			mid += f
		mid /= maxf(1.0, pts.size())
		var r := 0.0
		for f: Vector2 in pts:
			r += f.distance_to(mid)
		_rings[i] = {"c": mid, "r": r / maxf(1.0, pts.size()), "index": i}
	return _rings[i]


## The place after k round the ring, or k itself if there is none.
func _ring_on(city, ring: Dictionary, k: Vector2i) -> Vector2i:
	for n: Vector2i in city.roads.get(k, []):
		var w = city.way_of(k, n)
		if w != null and int(w["index"]) == int(ring["index"]) and not city.traffic_closed(k, n):
			return n
	return k


## The road a car takes on from its stretch's far end. Off a roundabout, _pick_next. Coming onto one
## (its stretch now on the ring), it chooses its exit once, by the same weight for every way off and
## none for staying on, as a driver does; on the ring it keeps round to that place and leaves there:
## at most one lap, never round and round as STAY_ON had it (item 774).
func _next_for(city: Node, c: Dictionary) -> Vector2i:
	_settle()                        # (as in _sizes)
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	var ring: Dictionary = {} if rbt_break.has("aim") else _ring(city, city.way_of(a, b))
	if ring.is_empty():
		c["rb_ring"] = -1
		return _pick_next(city, a, b)
	if int(c.get("rb_ring", -1)) != int(ring["index"]):
		c["rb_ring"] = int(ring["index"])
		c["rb_lapped"] = false
		var ways_off: Array = _ring_ways_off(city, ring, c)
		c["rb_exit"] = ways_off.pick_random() if not ways_off.is_empty() else []
	var out: Array = c.get("rb_exit", [])
	if not out.is_empty() and b == out[0]:
		if rbt_break.has("lap") and not bool(c.get("rb_lapped", false)):
			c["rb_lapped"] = true             # (the break: past its exit once, the extra lap RT3 must see)
		else:
			return out[1]
	var on := _ring_on(city, ring, b)
	return on if on != b else _pick_next(city, a, b)


## The ways off a ring a car just come onto it (its stretch a>b on the ring) may choose from: [place, arm] for each
## road off at each place round from b, never back down the arm it came by (tools/roundabout_traffic.gd's RT5 gives
## each car the least tried of these, item 774, run 9).
func _ring_ways_off(city: Node, ring: Dictionary, c: Dictionary) -> Array:
	var a: Vector2i = c["a"]
	var ways_off: Array = []
	var prev := a
	var k: Vector2i = c["b"]
	var seen := {}
	while not seen.has(k):
		seen[k] = true
		for n: Vector2i in _choices(city, prev, k):
			var w = city.way_of(k, n)
			if (w == null or int(w["index"]) != int(ring["index"])) and not (k == a and n == c.get("came", Vector2i(-99999, -99999))):
				ways_off.append([k, n])
		var on := _ring_on(city, ring, k)
		if on == k:
			break
		prev = k
		k = on
	return ways_off


## The roads a car coming from a into b may take on from b (tools/junction_traffic.gd asks
## the same). Never back. Where a way is one of the roads, not a turning that doubles back
## (sharper than 120 degrees: a ramp that leaves the other way is for the traffic going the
## other way; and where an avenue meets a street at 45 degrees, the 135-degree turning
## between them is too tight to make from its own lane) while there is another. Where every
## way on doubles back (an avenue ending in a corner of the town, between the two edge
## roads), the right-hand one only: it is driven on an arc inside the corner (_hairpin_target),
## where the left-hand one would cross the oncoming lanes and swing out past the far kerb.
##
## Nor, while there is another, a left turn across a way whose median has a barrier (its
## look's "pieces" put one "where": "median"): onto a motorway from a ramp that meets it
## square, or off it onto a ramp on the far side. A car that took one stood in the junction
## against the barrier, still counted as crossing, and every car behind it at the line
## waited out GIVE_WAY_LIMIT (Iteration 150).
##
## Nor a broken road (city.road_broken, item 268: a sheer drop in its carriageway). With no other
## way on, none: the car turns back where it is (_pick_next).
func _choices(city, a: Vector2i, b: Vector2i) -> Array:
	var options: Array = city.roads.get(b, []).filter(func(n): return n != a and not city.traffic_closed(b, n) and not city.road_broken(b, n))
	var gentle: Array = options.filter(func(n): return not (city.is_way(a, b) or city.is_way(b, n)) or not _hairpin(city, a, b, n))
	var out: Array = gentle
	if gentle.is_empty():
		var inside: Array = options.filter(func(n): return _turns_right(city, a, b, n))
		out = inside if not inside.is_empty() else options
	if not median_barriers:
		return out
	var kept: Array = out.filter(func(n): return not _across_median(city, a, b, n))
	return kept if not kept.is_empty() else out


## Does going from a through b to n turn left across a median with a barrier, on the road
## it leaves or the one it takes?
func _across_median(city: Node, a: Vector2i, b: Vector2i, n: Vector2i) -> bool:
	if _turns_right(city, a, b, n) or _heading(city, a, b).dot(_heading(city, b, n)) > 0.866:
		return false
	return _median_closed(city, a, b) or _median_closed(city, b, n)


## Has the way from a to b a barrier down its median (by its look)?
func _median_closed(city: Node, a: Vector2i, b: Vector2i) -> bool:
	var way = city.way_of(a, b)
	if way == null or float(way["median"]) <= 0.0:
		return false
	var look: Dictionary = city.ways.look_of(str(way["kind"]))
	for piece in look.get("pieces", []):
		if piece is Dictionary and str(piece.get("where", "")) == "median" and float(way["median"]) >= float(piece.get("median_min", 0.0)):
			return true
	return false


## Does going from a through b to n double back, sharper than 120 degrees?
func _hairpin(city, a: Vector2i, b: Vector2i, n: Vector2i) -> bool:
	return n != a and _heading(city, a, b).dot(_heading(city, b, n)) <= -0.5


## Is going from a through b to n a turn to the right (traffic keeps right; x east, y south)?
func _turns_right(city, a: Vector2i, b: Vector2i, n: Vector2i) -> bool:
	var h1 := _heading(city, a, b)
	var h2 := _heading(city, b, n)
	return h1.x * h2.y - h1.y * h2.x > 0.0


## Where a car steers for on a turning that doubles back (a way's 135-degree corner): along
## its own lane to where an arc of HAIRPIN_R metres, touching its lane and the next road's,
## begins (well before the junction's middle: from 9 m out, as on any other turning, it is
## too late, and the car overshoots into the oncoming lane), round the arc, and on along the
## next road's lane. Gives [target, how far round the arc (0 to 1, more once past it)].
func _hairpin_target(city, c: Dictionary, p: Vector3, aside: float) -> Array:
	var j: Vector2 = city.corner_flat(c["b"])
	var din := _heading(city, c["a"], c["b"])
	var dout := _heading(city, c["b"], c["next"])
	var rin := Vector2(-din.y, din.x)
	var rout := Vector2(-dout.y, dout.x)
	var li: float = _lane_off(city, c["a"], c["b"], c["lane"]) + aside - HAIRPIN_WIDE
	var lo: float = _lane_off(city, c["b"], c["next"], c["lane"], 0.0)
	# Where the two lane lines cross: j + din s + rin li = j + dout t + rout lo.
	var rhs: Vector2 = rout * lo - rin * li
	var det := din.x * -dout.y - din.y * -dout.x
	var s := (rhs.x * -dout.y - rhs.y * -dout.x) / det
	var x: Vector2 = j + din * s + rin * li
	var bend := acos(clampf(din.dot(dout), -1.0, 1.0))
	var tang := HAIRPIN_R * tan(bend * 0.5)
	var t1: Vector2 = x - din * tang
	var t2: Vector2 = x + dout * tang
	var sgn := 1.0 if din.x * dout.y - din.y * dout.x > 0.0 else -1.0
	var mid: Vector2 = t1 + rin * HAIRPIN_R * sgn
	var phi0 := (t1 - mid).angle()
	var at := Vector2(p.x, p.z)
	var before: float = (t1 - at).dot(din)
	var gone := 0.0
	if before <= 0.0:
		gone = maxf(0.0, wrapf((at - mid).angle() - phi0, -PI, PI) * sgn)
		if (at - t2).dot(dout) > 0.0:
			gone = bend + (at - t2).dot(dout) / HAIRPIN_R
	var look := HAIRPIN_LOOK
	var goal: Vector2
	if before > look:
		goal = j + din * ((at - j).dot(din) + look) + rin * li      # (along the lane line)
	else:
		var u: float = gone + (look - maxf(0.0, before)) / HAIRPIN_R
		if u < bend:
			goal = mid + Vector2.from_angle(phi0 + sgn * u) * HAIRPIN_R
		else:
			goal = t2 + dout * (u - bend) * HAIRPIN_R
	return [Vector3(goal.x, p.y, goal.y), gone / bend]


## Is a junction clear for the next car at its lines? Not while the last car let across
## is still in it, nor while anything else is moving through it, nor while something that
## will not stop is a few seconds away: traffic on a road with no line of its own (or one
## standing at the junction's mouth, waiting to turn across the road), or a player's car
## heading in at speed.
func _junction_free(j: Vector2i, me, all_cars: Array, city, sizes: Vector2, from_arm = null, into = null) -> bool:
	if not me is Seen:                   # (a check asks with the vehicles themselves)
		_settle()
		me = _look_at(me)
		all_cars = all_cars.filter(func(v): return is_instance_valid(v)).map(_look_at)
	var mid: Vector3 = city.corner_pos(j)
	var bx: float = sizes.y
	# At a ring's place, a car coming on from a two-way arm gives way to one leaving by that arm until the
	# leaver is past its line (RING_LEAVE_CLEAR beyond it): a long vehicle turning off swings across the
	# mouth, and the car let on met it head on there and both stood (item 774's third pass, RT4 and RT2).
	if _mouth_busy(j, me, city, sizes, from_arm):
		return false
	if _crossing.has(j):
		var other: Dictionary = _crossing[j]
		var node := _seen_of(other)
		if is_instance_valid(other["node"]) and node != me and other["in"] == j and not node.wrecked and node.driver_id == 0 \
				and _off(node, mid) < sizes.x + 6.0:
			return false
		_crossing.erase(j)
	for other in all_cars:
		if other != me and other.linear_velocity.length() > 0.5 \
				and _off(other, mid) < bx:
			return false
	for o in cars:                        # traffic coming in along a road with no line: it will not stop
		var node := _seen_of(o)
		if not is_instance_valid(o["node"]) or node == me or o["b"] != j or city.line_at(o["a"], j) != "":
			continue
		var pace: float = node.linear_velocity.length()
		var off: float = _off(node, mid)
		var near: float = bx + maxf(pace, 3.6) * GAP      # (however slowly: one that has slowed for something, or is waiting to turn across the road, sets off without warning)
		# Item 830: turning into the road it is going on along, this car is in front of it at a corner's pace, and it
		# closes at the difference for as long again: a Borg 220 let out from a give-way line 41 m ahead of a bus at
		# 8.2 m/s (GAP's 38 m and 3 more) was still at 3.7 m/s across its lane when the bus came up, and it touched.
		# Going straight goes first: the one turning in waits for that much more room. --traffic-break=turnin: not.
		if into != null and not turnin_break and o.get("next") == into and o["a"] != into:
			near += maxf(0.0, pace - CORNER) * GAP
		if off < near:
			return false
	# At a ring's place, ring traffic coming round to it, measured along the arc (item 774, run 10): a ring's stretch
	# is 7 m, so the rule above saw only the car on the last stretch before the place, and at south a Kestrel two
	# stretches back at 7 m/s (2 s away, GAP is 3.5) met a car let on at place 8. --rbt-break=merge: as before.
	if not rbt_break.has("merge"):
		var rg: Dictionary = {}
		for n: Vector2i in city.arms(j):
			rg = _ring(city, city.way_of(j, n))
			if not rg.is_empty():
				break
		if not rg.is_empty():
			var rmid: Vector2 = rg["c"]
			var at_j: float = (Vector2(mid.x, mid.z) - rmid).angle()
			for o in cars:
				var node := _seen_of(o)
				if not is_instance_valid(o["node"]) or node == me or node.wrecked or not _on_ring_of(city, o, int(rg["index"])):
					continue
				var rel := Vector2(node.global_position.x, node.global_position.z) - rmid
				if absf(rel.length() - float(rg["r"])) > 4.0:
					continue
				var spin: float = signf(wrapf((city.corner_flat(o["b"]) - rmid).angle() - (city.corner_flat(o["a"]) - rmid).angle(), -PI, PI))
				var behind: float = wrapf((at_j - rel.angle()) * spin, -PI, PI) * float(rg["r"])     # (arc metres it has to go to reach this place)
				if behind > 0.0 and behind < bx + node.linear_velocity.length() * GAP:
					return false
	for other in all_cars:                # a car somebody is driving, heading this way
		if other == me or other.autopilot:
			continue
		var going: Vector3 = other.linear_velocity * Vector3(1, 0, 1)
		var to: Vector3 = (mid - other.global_position) * Vector3(1, 0, 1)
		if going.length() > 3.0 and to.length() < bx + going.length() * GAP and going.dot(to) > 0.9 * going.length() * to.length():
			return false
	return true


const BOX_LEAVE_CLEAR := 6.0     # metres from the middle a car leaving by another arm than mine must be before I go on my green (item 775)
const BOX_WAIT_MOST := 12.0      # seconds a green car waits at its line for the box; past it, it goes (a car going round and round in the box)
## Has traffic car o passed the middle of c's junction and gone on out, BOX_LEAVE_CLEAR out and going away? Then it is
## off c's path (by c's own way out it is ahead of c, and c follows it). (Empty o, a car that is not traffic: no.)
func _leaving_away(o: Dictionary, c: Dictionary, mid: Vector3) -> bool:
	if o.is_empty() or o["a"] != c["b"] or not is_instance_valid(o["node"]):
		return false
	var node := _seen_of(o)
	return _off(node, mid) > BOX_LEAVE_CLEAR and node.linear_velocity.dot((node.global_position - mid) * Vector3(1, 0, 1)) > 0.0


## Is traffic car o no trouble to c coming into its junction: from c's own arm (ahead of it), or leaving, away?
func _off_my_path(o: Dictionary, c: Dictionary, mid: Vector3) -> bool:
	if o.is_empty():
		return false
	return (o["b"] == c["b"] and o["a"] == c["a"]) or _leaving_away(o, c, mid)


## The traffic record of a car's body, or {} if it is not one of ambient's.
func _car_of(node) -> Dictionary:
	for o in cars:
		if is_same(o["node"], node):
			return o
	return {}


## Item 775: may a car under a green light cross its line? Not while a traffic car let in on another phase is still
## moving in the junction's box: at the six-arm corner (-1, -5) the box is 30 m across, more than the all red clears,
## and cars of two phases moved within 10 m of the middle at once. One that has passed the middle and leaves by another
## arm than mine, BOX_LEAVE_CLEAR out and going away, is off my path. Before, any car moving in the box held a green
## car 4 s (one leaving by another arm too: W's front car stood under its green) and then it went whatever was there.
var box_hold_old := OS.get_cmdline_user_args().has("--box-hold-break")      # item 775, run 3: the old test (skipped while already stopping), for tools/junction_traffic.gd's hold fixture to fail on
## A car short of its line on green, a car of another phase still moving through the middle (busy: called only when
## needed). Its own mark, c["box_hold"] (item 775, run 3): set when it starts braking for the busy box, if it still has
## room to stop; kept while the box stays busy, so it brakes every tick to its line; cleared once the box clears, and
## then it goes. (The old test was skipped whenever the car was already stopping, so it braked every other tick.)
func _box_hold_step(c: Dictionary, nose: float, speed: float, was_stopping: bool, busy: Callable) -> bool:
	if box_hold_old:
		return not was_stopping and nose > speed * speed / (2.0 * 3.5) + 1.0 and busy.call()
	var holding: bool = c.get("box_hold", false)
	if not holding and (was_stopping or nose <= speed * speed / (2.0 * 3.5) + 1.0):
		return false              # no room to stop for it (or already stopping for something else): carry on as before
	if busy.call():
		c["box_hold"] = true
		return true
	c.erase("box_hold")
	return false


func _box_busy(city, c: Dictionary, v, dt: float) -> bool:
	if box_old:
		return false
	var j: Vector2i = c["b"]
	if not city.signals.has(j):
		return false
	var mid: Vector3 = city.corner_pos(j)
	var bx: float = _sizes(city, j, c["a"]).y
	var mine: int = city.signal_phase(c["a"], j)
	var busy := false
	for o in cars:
		var node := _seen_of(o)
		if is_same(o, c) or not is_instance_valid(o["node"]) or node.wrecked or node.linear_velocity.length() <= 0.5:
			continue
		var came = o["a"] if o["b"] == j else (o.get("came") if o["a"] == j else null)
		if came == null or city.signal_phase(came, j) == mine:
			continue
		var off: float = _off(node, mid)
		if off >= bx:
			continue
		if o["b"] == j and not o.get("over", false):
			continue                      # (not over its line yet: its own light holds it)
		if _leaving_away(o, c, mid):
			continue                      # leaving by another arm, away from my path
		busy = true
		c["box_by"] = "%s from %s, %.1f m from the middle at %.1f m/s" % [node.def_id, came, off, node.linear_velocity.length()]
		break
	if busy:                              # (kept until the car is let go: a stream of different cars does not start it afresh)
		c["box_wait"] = float(c.get("box_wait", 0.0)) + dt
	if busy and c["box_wait"] > BOX_WAIT_MOST:
		stats["box_went_anyway"] = int(stats.get("box_went_anyway", 0)) + 1 if c["box_wait"] - dt <= BOX_WAIT_MOST else int(stats.get("box_went_anyway", 0))
		return false
	if busy and c["box_wait"] <= dt:
		stats["box_waited"] = int(stats.get("box_waited", 0)) + 1
	return busy


const RING_LEAVE_CLEAR := 4.0    # metres past the line a car leaving a ring by an arm must be before one comes on from that arm
## Is a car leaving a ring's place j by the arm from_arm still in its mouth (the mouth rule above)?
func _mouth_busy(j: Vector2i, me, city, sizes: Vector2, from_arm = null) -> bool:
	if from_arm == null or rbt_break.has("mouth") or not _ring_place(city, j):
		return false
	var mid: Vector3 = city.corner_pos(j)
	for o in cars:
		var node := _seen_of(o)
		if is_instance_valid(o["node"]) and node != me and o["a"] == j and o["b"] == from_arm and _off(node, mid) < sizes.x + RING_LEAVE_CLEAR:
			return true
	return false


## On a ring, does the car o, arc metres ahead of v round the lane, lead it? Ahead leads; at exactly zero arc the
## older node (the lower instance id) leads, so of two level cars one yields, the same one whichever is stepped first
## (item 774, run 8; --rbt-break=abreast: neither, as before).
func _ring_ahead(arc: float, o, v) -> bool:
	return arc > 0.0 or (arc == 0.0 and _look_at(o).id < _look_at(v).id and not rbt_break.has("abreast"))


## A field of car o as it was at the end of the last step: if o has been stepped this physics step already, the
## value it had before (item 774, run 9), so two cars on a ring read each other the same whichever is stepped first.
## --rbt-break=order reads o's own field, as before run 9.
func _ring_seen(o: Dictionary, key: String):
	if not rbt_break.has("order") and int(o.get("seen_at", -1)) == _think_frame:
		return o.get("was_" + key, false if key == "lead_ring" else null)
	return o.get(key, false if key == "lead_ring" else null)


## Is a car's stretch on the ring way with this index (item 774, run 8)?
func _on_ring_of(city, o: Dictionary, index: int) -> bool:
	var w = city.way_of(o["a"], o["b"])
	return w != null and int(w["index"]) == index


## Is this junction a place on a roundabout (a ring way's stretch meets it)?
func _ring_place(city, j: Vector2i) -> bool:
	for n: Vector2i in city.arms(j):
		if not _ring(city, city.way_of(j, n)).is_empty():
			return true
	return false


## How far a vehicle is from the middle of a junction on the flat (item 257): from its middle for a car,
## and for a longer one (a bus, 11 m) from the nearest point of the line down its length, less a car's
## half. Measured from a bus's middle, its nose was 3.3 m nearer than a car's: a car turning in took
## the junction for clear with the bus's front already in it, and met its nose.
func _off(node, mid: Vector3) -> float:
	var flat := Vector2(node.global_position.x - mid.x, node.global_position.z - mid.z)
	var size = node.get("body_size")
	var extra: float = maxf(0.0, float(size.z) * 0.5 - CAR_HALF) if size is Vector3 else 0.0
	if extra <= 0.0:
		return flat.length()
	var fwd := Vector2(node.global_basis.z.x, node.global_basis.z.z).normalized()
	var along := clampf(-flat.dot(fwd), -extra, extra)
	return (flat + fwd * along).length()


## The right-hand side of a direction of travel.
func _right(dir: Vector3) -> Vector3:
	return dir.cross(Vector3.UP)


## Which way the road from junction a to junction b runs, on the flat (x east, y south), length 1.
func _heading(city, a: Vector2i, b: Vector2i) -> Vector2:
	return (city.corner_flat(b) - city.corner_flat(a)).normalized()


## Does a car going from a through b to n carry straight on? On the streets of the squares
## only dead straight counts (they meet square); where a way is one of the two roads, a
## bend of less than 30 degrees does (a way's places bend it by up to 20).
func _straight_on(city, a: Vector2i, b: Vector2i, n: Vector2i) -> bool:
	if not city.is_way(a, b) and not city.is_way(b, n):
		return n - b == b - a
	return n != a and _heading(city, a, b).dot(_heading(city, b, n)) > 0.866


## How far right of the middle of the road from a to b a car in lane `lane` drives: the
## streets' one lane each way, or the lane of a way (core/ways.gd, lane_offset).
## On a ramp's named join (core/ways.gd, item 707) the lane is the join's own, `t` of the way along it
## (0 at a, 1 at b), from the motorway's outer lane to the ramp's: never the streets' offset, which
## would aim at the motorway's middle line or its rail (item 713). A car merging gives way as any car
## does to the one ahead in its lane (no line is painted at a join).
## How far along a stretch of `length` m (0 to 1) to take its lane for a car aiming at `aim` m along it
## from `done` m along it: at the aim (item 730), or at the car's own place for
## tools/ramp_join.gd --rampjoin-break=ambient-aim, the old fault, to show its check fails.
func _lane_t(aim: float, done: float, length: float) -> float:
	return clampf((aim if join_aim else done) / maxf(length, 0.1), 0.0, 1.0)


## Item 786: how far a point is past the asphalt of the road nearest it (below 0 inside), as the road's own
## half-width measures it (tools/traffic_trap.gd's _wheels_off judges the same way). No road at all is INF.
func _past_edge(city: Node, p: Vector3) -> float:
	var r: Dictionary = city.on_road(p)
	if r.is_empty():
		return INF
	var w = city.way_of(r["ends"][0], r["ends"][1])
	return float(r["off"]) - (float(w["width"]) * 0.5 if w != null else float(city.ROAD_HALF))


func _wheels_of(c: Dictionary, v: Node) -> Array:
	if not c.has("wheels"):
		c["wheels"] = v.find_children("*", "VehicleWheel3D", true, false)
	return c["wheels"]


## Item 786: a lane's offset with a dodge's `aside` added, the car's side kept DODGE_MARGIN inside the
## asphalt of road a to b (a lane already outside that is not pushed further out).
func _dodge_lane(city, a: Vector2i, b: Vector2i, lane: float, aside: float, hw: float) -> float:
	if aside == 0.0 or blind_back or hw < 0.0:
		return lane + aside
	var w = city.way_of(a, b)
	var room: float = (float(w["width"]) * 0.5 if w != null else float(city.ROAD_HALF)) - hw - DODGE_MARGIN
	return clampf(lane + aside, minf(-room, lane), maxf(room, lane))


func _lane_off(city, a: Vector2i, b: Vector2i, lane: int, t: float = 0.5) -> float:
	if join_lanes and city.ways != null and city.ways.is_join(a, b):
		return city.ways.join_lane(a, b, t)
	var w = city.way_of(a, b)
	return city.LANE if w == null else city.ways.lane_offset(w, lane)


## A junction's size for traffic coming in from `from`: (how far from its middle the line
## across that lane is, how near its middle a car counts as in it). The streets' own where
## only streets meet. Where a way comes in, clear of the widest road (a motorway is 25 m
## across); and where a road joins another at a shallow angle (a ramp, at 18 degrees), far
## enough back that a car standing at the line is clear of the other road's edge, not
## parked across its lanes.
func _sizes(city, j: Vector2i, from = null) -> Vector2:
	var key := Vector4i(j.x, j.y, from.x, from.y) if from != null else Vector4i(j.x, j.y, 0, -1)
	var got = _sizes_of.get(key)
	if got == null:
		_settle()                    # (a tool or a mod asking while the drivers think: they read this table)
		var half: float = city.ways.half_width_at(j) if city.ways != null else 0.0
		# Ada's J5: the line is 4.5 m outside the arm's mouth (J3: where its kerbs begin), the
		# streets' own distance from a junction's edge. (The box keeps its old floor, the
		# widest road's half and a little: a car inside it still counts as in the junction.)
		var mouth: float = city.ways.mouth(j, from) if half > 0.0 and from != null else half
		got = Vector2(LINE_AT, BOX) if half <= 0.0 else Vector2(maxf(LINE_AT, mouth + 4.5), maxf(BOX, maxf(mouth, half + 1.5)))
		# A street as well as a way: where an avenue crosses a corner of the squares, each street
		# meets it at 45 degrees, and the avenue's lanes cross the street's mouth well past
		# the streets' own line. The line stands where a car in its own lane (which may be the
		# side nearer the other road) is clear of the other road's edge; and anything moving
		# that near the middle counts as in the junction, so nobody is let go across a car
		# that has just passed through it.
		# N10: a junction the ways draw has its own record; the line is its wait_at() (mouth +
		# 4.5, where the junction paints it), and the box its widest mouth. Its mouth is already
		# where no point across the arm lies in another arm's lanes (N5), so the shallow-angle
		# sum below is not wanted there.
		var rec: Dictionary = city.ways.junctions.records.get(j, {}) if city.ways != null and city.ways.junctions != null and wait_from_record else {}
		if rec.get("drawn", false) and from != null and city.ways.junctions.wait_at(j, from) > 0.0:
			var widest := 0.0
			for a: Dictionary in rec["arms"]:
				widest = maxf(widest, float(a["mouth"]))
			got = Vector2(city.ways.junctions.wait_at(j, from) - (city.ways.junctions.WAIT_PAST if wait_at_mouth else 0.0), maxf(BOX, widest))
			got.y = maxf(got.y, got.x - 3.0)
			half = 0.0                   # (nothing more to add)
		elif half > 0.0 and from != null:
			var back := _heading(city, j, from)
			var mine: float = absf(_lane_off(city, from, j, 0))
			for n: Vector2i in city.arms(j):
				if n == from:
					continue
				var w = city.way_of(j, n)
				var other_half: float = float(w["width"]) * 0.5 if w != null else city.ROAD_HALF
				var sine := absf(back.x * _heading(city, j, n).y - back.y * _heading(city, j, n).x)
				if back.dot(_heading(city, j, n)) > 0.0 and sine > 0.05:      # (a road on the same side as mine, at less than a right angle)
					got.x = maxf(got.x, minf(60.0, (other_half + 2.0 + mine) / sine))
			got.y = maxf(got.y, got.x - 3.0)
		_sizes_of[key] = got
	return got


## How high the road is under a place a car is looking at: on the stretch it is on, or the
## one it goes on to once past the junction. The land's height for a car on the streets.
func _road_y(city: Node, c: Dictionary, p: Vector3) -> float:
	if c.is_empty():
		return city.height(p.x, p.z)
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	var fa: Vector2 = city.corner_flat(a)
	var fb: Vector2 = city.corner_flat(b)
	if (Vector2(p.x, p.z) - fa).dot(fb - fa) > (fb - fa).length_squared():
		return city.road_height(b, c["next"], p.x, p.z)
	return city.road_height(a, b, p.x, p.z)


## What the tests ask of every car on a way, every step: that it is going the way its
## stretch may be driven, not backwards along a one-way run, and on a deck, not under it.
func _watch_way(city: Node, c: Dictionary, v: Node3D, way: Dictionary) -> void:
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	if not city.roads.get(a, []).has(b):
		stats["wrong_way"] += 1
		stats["wrong_way_what"] = "%s, from %s to %s" % [way["name"], a, b]
	elif way["one_way"] and c["back"] <= 0.0 and float(c.get("since_back", 99.0)) > 1.5 and Vector2(v.linear_velocity.x, v.linear_velocity.z).dot(_heading(city, a, b)) < -2.0 \
			and (Vector2(v.global_position.x, v.global_position.z) - city.corner_flat(a)).dot(_heading(city, a, b)) > 5.0:      # (past the junction it starts at: before it, a car turning on is still on the road it came along)
		stats["against"] += 1
		stats["against_what"] = "%s, from %s to %s at %.1f m/s" % [way["name"], a, b, v.linear_velocity.length()]
	if city.ways.is_deck(a, b):
		var low: float = v.global_position.y - city.road_height(a, b, v.global_position.x, v.global_position.z)
		stats["deck_low"] = minf(stats["deck_low"], low)
		if low < -1.5:
			stats["under_deck"] += 1
			stats["under_deck_what"] = "%s at %s, %.1f m below its deck" % [way["name"], v.global_position.round(), -low]


func _nearest(at: Vector3, anchors: Array) -> float:
	var best := INF
	for a in anchors:
		best = minf(best, a.distance_to(at))
	return best


## The road sense file (mods/*/people/*.json "road_sense", a later one's keys over an earlier's), read once.
var _sense = null
func _road_sense() -> Dictionary:
	if _sense == null:
		_sense = {"lane_loop_most": 6.0, "look_least": 26.0, "look_secs": 2.5, "margin": 1.0, "pass_speed": 4.0, "slow_plan": 2.0,
				"stop_short": 4.0, "honk_within": 28.0, "honk_secs": [0.35, 0.7], "aside_within": 22.0, "aside_secs": 1.2, "beside": 1.2}
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("road_sense") is Dictionary:
				_sense.merge(file["road_sense"], true)
	return _sense


## The nearest person on foot on this traffic car's line ahead (item 213): [them, metres from its
## nose to them, beside its line (true) or in front of it (false), their instance id], or [] if nobody is. In front of
## it is within its half width and road_sense's "margin" of its line, beside it "beside" metres more,
## out to "look_least" metres or "look_secs" at its speed.
func _walker_ahead(v, speed: float) -> Array:
	var sense := _road_sense()
	var fwd: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var half_len: float = v.body_size.z * 0.5 if v.get("body_size") is Vector3 else 2.2
	var half_w: float = v.body_size.x * 0.5 if v.get("body_size") is Vector3 else 0.9
	var look: float = maxf(float(sense["look_least"]), speed * float(sense["look_secs"]))
	var wide: float = half_w + float(sense["margin"]) + float(sense["beside"])
	var best: Array = []
	if not _walkers_built or fault_walkers:
		_build_walkers()
	# Only the grid's squares that its look can reach (item 265: every car looking at every person on
	# foot, every step, was 50 cars by 120 people and most of a frame's scripts on the bus's road).
	var reach: float = half_len + look + wide
	var o: Vector3 = v.global_position
	var lo := Vector2i(floori((o.x - reach) / WALKER_CELL), floori((o.z - reach) / WALKER_CELL))
	var hi := Vector2i(floori((o.x + reach) / WALKER_CELL), floori((o.z + reach) / WALKER_CELL))
	for gx in range(lo.x, hi.x + 1):
		for gz in range(lo.y, hi.y + 1):
			var cell: Array = _walkers_grid.get(Vector2i(gx, gz), [])
			for w: Array in cell:
				var r: Vector3 = w[1] - o
				if absf(r.y) > 2.5:
					continue
				var along: float = r.dot(fwd)
				if along <= half_len - 0.5 or along > half_len + look:
					continue
				var side: float = ((r - fwd * along) * Vector3(1, 0, 1)).length()
				if side >= wide:
					continue
				var gap: float = along - half_len
				if best.is_empty() or gap < float(best[1]):
					best = [w[0], gap, side >= half_w + float(sense["margin"]), w[2]]
	return best


const FLANK_HOLD := 5.0           # seconds a long vehicle waits for people alongside it before going on
## Somebody on foot within half a metre of a long vehicle's body (anywhere along it), or null.
func _flank_person(v):
	if not _walkers_built:
		_build_walkers()
	var inv: Transform3D = v.global_transform.affine_inverse()
	var hl: float = v.body_size.z * 0.5 + 0.5
	var hw: float = v.body_size.x * 0.5 + 0.5
	var o: Vector3 = v.global_position
	var lo := Vector2i(floori((o.x - hl) / WALKER_CELL), floori((o.z - hl) / WALKER_CELL))
	var hi := Vector2i(floori((o.x + hl) / WALKER_CELL), floori((o.z + hl) / WALKER_CELL))
	for gx in range(lo.x, hi.x + 1):
		for gz in range(lo.y, hi.y + 1):
			for w: Array in _walkers_grid.get(Vector2i(gx, gz), []):
				var l: Vector3 = inv * w[1]
				if absf(l.y) < 2.0 and absf(l.x) < hw and absf(l.z) < hl:
					return w[0]
	return null


## The people on foot a car may slow for, by WALKER_CELL squares: [node, position, instance id], once a step (item 265).
const WALKER_CELL := 24.0
var _walkers_grid := {}
var _walkers_built := false
var fault_walkers := false        # --longdrive-fault=walkers (tools/longdrive.gd): the grid built again for every car, as costly as before item 265

func _build_walkers() -> void:
	_walkers_grid = {}
	_walkers_built = true
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.get("dead") == true or n.get("aboard") not in [null, ""]:
			continue
		if n.get("knocked") != null and float(n.knocked) > 0.0:
			continue
		var p: Vector3 = n.global_position
		var k := Vector2i(floori(p.x / WALKER_CELL), floori(p.z / WALKER_CELL))
		if not _walkers_grid.has(k):
			_walkers_grid[k] = []
		_walkers_grid[k].append([n, p, n.get_instance_id()])


## What is in the road just ahead of this car (null if nothing). The road itself
## rising ahead at the foot of a hill does not count. `c`, the car's entry, is given on a
## way: then the looks hug the road (a bridge's deck), not the land under it.
const LOOK_FALL := 0.15          # the steepest a road falls, a metre along, for where _ahead's look may lie below the car
func _ahead(v: Node3D, speed: float, city: Node, c: Dictionary = {}, s: Seen = null) -> Object:
	# Look along the road, not along the car: at the top of a hill a car points at the sky,
	# and at the start of a drop it looks clean over whatever is below. Two straight looks,
	# each hugging the ground, follow a crest or a dip well enough.
	var forward: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var reach := maxf(4.0, speed * 1.1)
	var space := v.get_world_3d().direct_space_state
	var nose := 2.4                   # (from near the nose: a bus is long, and someone at its front was behind a look begun 2.4 m from its middle)
	if v.get("body_size") is Vector3:
		nose = maxf(2.4, v.body_size.z * 0.5 - 1.0)
	# Never below what the car itself stands on, less what a road could fall over the distance (LOOK_FALL a
	# metre): on the east end's link bridge (col_6_2_bridge) the stretch's height is the land's, 2 to 5 m
	# under the deck, and the look began inside the bank under it, met the ground and held the front car of
	# the queue from the south ring for good, with the road clear (item 774's third pass).
	# (--rbt-break=look: the look as before, from the stretch's height alone.)
	var floor_y: float = -INF if rbt_break.has("look") else v.global_position.y - 0.5
	# (Item 374: a car standing at a light looks along the same line every step: the road's heights there are kept.)
	var pts := PackedVector3Array()
	if s != null and s.look_reach == reach and s.look_at.distance_squared_to(v.global_position) < 0.0004 and s.look_z.distance_squared_to(forward) < 0.00001:
		pts = s.look_pts
	else:
		for part in 3:
			var ahead: float = nose + reach * part * 0.5
			var p: Vector3 = v.global_position + forward * ahead
			p.y = maxf(_road_y(city, c, p), floor_y - LOOK_FALL * ahead) + 0.7
			pts.append(p)
		if s != null:
			s.look_at = v.global_position
			s.look_z = forward
			s.look_reach = reach
			s.look_pts = pts
	for part in 2:
		var q := PhysicsRayQueryParameters3D.create(pts[part], pts[part + 1])
		q.exclude = [v.get_rid()]
		var hit: Dictionary = space.intersect_ray(q)
		if not hit.is_empty() and hit["normal"].y <= 0.7:
			return hit["collider"]
	return null


## Where a vehicle lies on a stretch of road, however it lies (on its wheels, its roof or its
## side): [nearest along, farthest along, leftmost, rightmost], in metres along the stretch from
## `from` and right of its line, from the corners of its body and cabin.
func _footprint(o, from: Vector3, dir: Vector3) -> Array:
	var kind := str(o.get("def_id"))
	_size_up(kind)
	var body: Array = _dims[kind]
	var tall: float = body[1]
	var b: Basis = o.global_basis
	var hx: Vector3 = b.x * float(body[0]) * 0.5
	var hy: Vector3 = b.y * tall * 0.5
	var hz: Vector3 = b.z * float(body[2]) * 0.5
	var right := _right(dir)
	var mid: Vector3 = o.global_position + b.y * tall * 0.25
	var out := [INF, -INF, INF, -INF]
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				var p: Vector3 = (mid + hx * sx + hy * sy + hz * sz - from) * Vector3(1, 0, 1)
				var along: float = p.dot(dir)
				var side: float = p.dot(right)
				out[0] = minf(out[0], along)
				out[1] = maxf(out[1], along)
				out[2] = minf(out[2], side)
				out[3] = maxf(out[3], side)
	return out


## The list of parked cars and wrecks is shared by the drivers in one physics step.
## Keep group order for ties. The distance, lane and footprint checks remain per driver.
func _stopped_cars(all_cars: Array) -> Array:
	var stopped: Array = []
	_obst_at = PackedVector3Array()
	_obst_r = PackedFloat32Array()
	_obst_list = stopped
	var now := Time.get_ticks_msec()
	for o in all_cars:
		if not o.wrecked and o.autopilot:
			continue                     # traffic, or police: followed as traffic, not gone round
		if o.linear_velocity.length() > WRECK_STILL:
			o.moved_ms = now
			continue
		if not o.wrecked and now - o.moved_ms < int(WRECK_LEFT * 1000.0):
			continue                     # a car (a player's) that has only just stopped: waited behind, as at a line
		stopped.append(o)
		_obst_at.append(o.global_position)
		_obst_r.append(_reach_of(o))
	return stopped


## Item 654: the stopped cars' places and reach, read once a step (they stand still, and nothing moves while the
## drivers decide) instead of once for every driver that looks. The reach is the farthest any corner `_footprint`
## takes can lie from the car's own place: half its body's diagonal (cabin or roof included) and the quarter of its
## height the footprint's middle is raised by. A stopped car whose reach cannot meet the lane ahead is passed by
## without its footprint; the footprint, and so the answer, is the same as before for every other.
var _obst_list: Array = []
var _obst_at := PackedVector3Array()
var _obst_r := PackedFloat32Array()
var _reach_by_def: Dictionary = {}
var blocker_full := OS.get_cmdline_user_args().has("--traffic-think-old")
func _reach_of(o: Seen) -> float:
	var id := o.def_id
	if _reach_by_def.has(id):
		return _reach_by_def[id]
	_size_up(id)
	var body: Array = _dims[id]
	var tall: float = body[1]
	var r: float = 0.5 * Vector3(float(body[0]), tall, float(body[2])).length() + 0.25 * tall + 0.05
	_reach_by_def[id] = r
	return r


## The nearest thing standing in this car's lane ahead on its stretch that is not traffic (a
## wreck, a car left there): {node, near, far, left, right} in the stretch's metres (as
## `_footprint`), or {} if the lane is clear. Traffic that has stopped is queued behind
## instead (`_drive`, "leader").
func _blocker(c: Dictionary, v: Seen, from: Vector3, dir: Vector3, done: float, length: float, obstacles: Array, city) -> Dictionary:
	var lane: float = _lane_off(city, c["a"], c["b"], c["lane"], clampf(done / maxf(length, 0.1), 0.0, 1.0))
	var hw: float = float(c.get("hw", 0.9)) + WRECK_CLEAR * 0.5
	var best: Dictionary = {}
	var cached: bool = is_same(obstacles, _obst_list) and _obst_at.size() == obstacles.size() and not blocker_full
	var me: Vector3 = v.global_position
	var right := _right(dir)
	for i in obstacles.size():
		var o: Seen = obstacles[i]
		if o == v:
			continue
		var at: Vector3 = _obst_at[i] if cached else o.global_position
		var d: Vector3 = (at - me) * Vector3(1, 0, 1)
		if d.length() > WRECK_LOOK + 6.0 or absf(at.y - me.y) > 4.0:
			continue
		if cached:                       # (item 654: what its footprint cannot pass, skipped before it is worked out)
			var r: float = _obst_r[i]
			var p: Vector3 = (at - from) * Vector3(1, 0, 1)
			var along: float = p.dot(dir)
			var side: float = p.dot(right)
			if along + r < done or along - r - done > WRECK_LOOK or along - r > length + 2.0 or side + r < lane - hw or side - r > lane + hw:
				continue
		var f: Array = _footprint(o, from, dir)
		if f[1] < done or f[0] - done > WRECK_LOOK or f[0] > length + 2.0:
			continue                     # behind its middle, or too far, or past the end of this stretch
		if f[3] < lane - hw or f[2] > lane + hw:
			continue                     # not in this car's way
		if not o.wrecked and f[0] > length - WRECK_QUEUE_ZONE:
			continue                     # a car standing near the junction ahead is queued behind (waiting at its line), not gone round
		if best.is_empty() or f[0] < best["near"]:
			best = {"node": o.node, "near": f[0], "far": f[1], "left": f[2], "right": f[3]}
	return best


## How far left (x) and right (y) of the road's middle line the middle of a car this wide may
## go, on the stretch it is on: not onto the pavement, not over a median.
func _road_edges(c: Dictionary, city, hw: float) -> Vector2:
	var w = city.way_of(c["a"], c["b"])
	var lo: float = -city.ROAD_HALF + hw + 0.3       # left edge of the road (across the middle line: the oncoming lane)
	var hi: float = city.ROAD_HALF - hw - 0.3        # right edge (the kerb)
	if w != null:
		var each: int = int(w["lanes"]) if w["one_way"] else maxi(1, int(w["lanes"]) / 2)
		if w["one_way"]:
			hi = each * city.LANE * 0.5 - hw - 0.2
			lo = -hi
		else:
			var med: float = float(w["median"]) * 0.5
			hi = med + each * city.LANE - hw - 0.2
			lo = med + hw + 0.2 if med > 0.4 else -hi      # a median is not driven over
	return Vector2(lo, hi)


## Where the middle of a car may drive to pass the wreck `block`, each side that the road has
## room for, roomily if it can.
func _round_options(block: Dictionary, hw: float, lo: float, hi: float) -> Array:
	var options: Array = []
	for clear in [WRECK_ROOMY, WRECK_CLEAR]:
		var go_left: float = float(block["left"]) - clear - hw
		if go_left >= lo:
			options.append(go_left)
			break
	for clear in [WRECK_ROOMY, WRECK_CLEAR]:
		var go_right: float = float(block["right"]) + clear + hw
		if go_right <= hi:
			options.append(go_right)
			break
	return options


## Which way round the wreck `block` this car can go now: how far right (+) or left (-) of
## its lane's middle to drive, or null when neither side is clear. A side is clear when
## the road is wide enough there (not over a median, not onto the pavement), and nothing is
## in that strip from a little behind the car to past the wreck, or coming the other way
## near enough to meet it there.
func _round_side(c: Dictionary, v: Seen, from: Vector3, dir: Vector3, done: float, block: Dictionary, all_cars: Array, city):
	var lane: float = _lane_off(city, c["a"], c["b"], c["lane"])
	var hw: float = float(c.get("hw", 0.9))
	var edges: Vector2 = _road_edges(c, city, hw)
	var lo: float = edges.x
	var hi: float = edges.y
	var options: Array = _round_options(block, hw, lo, hi)
	options.sort_custom(func(x, y): return absf(x - lane) < absf(y - lane))
	var end: float = float(block["far"]) + c["half"] + 4.0
	var takes: float = maxf(0.0, end - done) / WRECK_ROUND_SPEED + 2.0     # seconds to get by
	for at in options:
		var a_lo: float = minf(at, lane) - hw - 0.5
		var a_hi: float = maxf(at, lane) + hw + 0.5
		var clear := true
		for o in all_cars:
			if o == v or is_same(o.node, block["node"]):
				continue
			var d: Vector3 = (o.global_position - v.global_position) * Vector3(1, 0, 1)
			if d.length() > 160.0:
				continue
			var f: Array = _footprint(o, from, dir)
			if f[3] < a_lo or f[2] > a_hi:
				continue                 # not in the strip the car will drive
			var vel: float = o.linear_velocity.dot(dir)
			if f[1] < done - c["half"]:
				# Behind it: only what is coming up the other lane faster than it (the queue behind, in its own lane, does not count).
				var mid_side: float = (f[2] + f[3]) * 0.5
				if absf(mid_side - lane) > hw and vel > v.linear_velocity.dot(dir) + 1.0 and f[1] > done - c["half"] - 6.0 - vel * 2.0:
					clear = false
					break
				continue
			if f[0] < end + maxf(0.0, -vel) * takes:
				clear = false            # in the strip ahead before it is by, or coming the other way to meet it there
				break
		if clear:
			return at - lane
	return null


## How far the nearest player who can see this spot is from it: one facing it (within
## VIEW_HALF degrees) with no building or hill in between. INF if nobody can.
## The Traffic rule's most (its file's "max"): no hour wants more cars than that.
func _cars_most() -> int:
	var def = Mods.rules.get("base:traffic", {})
	return int(def.get("max", 40)) if def is Dictionary else 40


## The highest share hours/traffic.json's cars curve reaches (1 at least): the most any hour wants.
func _cars_peak() -> float:
	var most := 1.0
	var points = Hours.table("traffic", "cars")
	if points is Array:
		for p in points:
			if p is Array and p.size() == 2:
				most = maxf(most, float(p[1]))
	return most


# --- Out of doors (Iteration 266, the people's day, T8a) ---------------------------------------
# hours/people.json's "out_of_doors": moments when some of the walkers put out are put at a door
# instead of on a pavement, and walk from it to the nearest pavement (the npc's own way back to its
# round, core/npc.gd _rejoin). An entry names a "trade" of hours/shops.json (it is on for "for" hours
# from the trade's shutting) or block "kinds" and "hours" (a span). A building's doors are its
# openings at floor level (core/hours_keeper.gd doors_of); a building with none (a town house has no
# opening in its record) has its front: the middle of the wall nearest its block's pavement. The
# place is just outside the wall, never inside a building, and under the same popping rule as
# every walker: never within WALKER_SEEN_NEAR where a player is looking, never nearer than the
# entry's "near". Only the host puts anybody out; the walker goes out as a body, as before (R3).
# Breaks for tools/hours.gd --hours=doors: --hours-door-random (put at a random pavement spot) and
# --hours-door-in-view (the popping rule not kept for doors).
const HoursKeeper := preload("res://core/hours_keeper.gd")
const MapBuilder := preload("res://core/map_builder.gd")
const DOOR_OUT := 0.6           # metres outside the wall's face a person coming out is put
var door_random := OS.get_cmdline_user_args().has("--hours-door-random")
var door_in_view := OS.get_cmdline_user_args().has("--hours-door-in-view")      # (the break of the popping rule for doors)
var door_spawns: Array = []     # for the tests: [{node, at, cell, entry}] (the last 64)
var _door_places: Dictionary = {}   # "entry|cell" -> [Vector3 on the ground outside a door]


## The out_of_doors entries on at this hour (none with the rule base:town_hours off).
func out_of_doors_now() -> Array:
	if not Hours.keeps():
		return []
	var list: Variant = Hours.table("people", "out_of_doors")
	if not list is Array:
		return []
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var out: Array = []
	for entry in list:
		if entry is Dictionary and Hours.within(door_hours(entry), hour):
			out.append(entry)
	return out


## An entry's span: its "hours", or for a "trade" from the trade's shutting for "for" hours.
static func door_hours(entry: Dictionary) -> Array:
	if entry.has("trade"):
		var trade: Variant = Hours.file("shops").get("trades", {}).get(str(entry["trade"]))
		if not trade is Dictionary:
			return [0, 0]
		var shut := float((trade["open"] as Array)[1])
		return [shut, fmod(shut + float(entry.get("for", 0.5)), 24.0)]
	return entry.get("hours", [0, 0])


## The block kinds an entry's doors are in, and, for a trade, the buildings that keep it.
static func _door_kinds(entry: Dictionary) -> Dictionary:
	if not entry.has("trade"):
		var out := {}
		for k in entry.get("kinds", []):
			out[str(k)] = {}
		return out
	var places: Dictionary = Hours.file("shops").get("places", {})
	var out := {}
	for kind in places:
		var line: Dictionary = places[kind]
		for id in line:
			if str(line[id]) == str(entry["trade"]):
				if not out.has(kind):
					out[kind] = {}
				out[kind][id] = true
	return out


## Where people come out of the buildings of one square, for one entry: on the ground, outside.
func door_places(city: Node, k: Vector2i, entry: Dictionary, loops: Array) -> Array:
	var key := "%s|%d,%d" % [str(entry.get("name", "")), k.x, k.y]
	if _door_places.has(key):
		return _door_places[key]
	var out: Array = []
	var cell: Dictionary = city.cells.get(k, {})
	var ids: Variant = _door_kinds(entry).get(str(cell.get("block_id", "")))
	if not ids is Dictionary or not cell.get("block") is Dictionary:
		return out
	var cs: float = city.cell_size
	var rects: Array = []
	var bs: Array = cell["block"].get("buildings", [])
	for b in bs:
		var p: Array = b.get("pos", [0, 0, 0])
		var s: Array = b.get("size", [10, 4, 10])
		rects.append(Rect2(k.x * cs + float(p[0]) - float(s[0]) * 0.5, k.y * cs + float(p[2]) - float(s[2]) * 0.5, float(s[0]), float(s[2])).abs())
	var centre := Vector2(k.x * cs, k.y * cs)
	var mine: Array = loops.filter(func(l): return Vector2(l[0].x, l[0].z).distance_to(centre) < cs * 1.2)      # (its own square's pavement, or a neighbour's: a village square has none of its own)
	for i in bs.size():
		var b: Dictionary = bs[i]
		if not (ids as Dictionary).is_empty():
			if not (b.get("enterable", false) or b.get("walk_in", false)):
				continue
			if not ((ids as Dictionary).has(str(b.get("id", ""))) or (ids as Dictionary).has("*")):
				continue
		var r: Rect2 = rects[i]
		var c := r.get_center()
		var origin := Vector3(c.x, 0.0, c.y)
		var spots: Array = []
		for d in HoursKeeper.doors_of(b, origin):
			var at: Vector3 = d["at"]
			var out_dir := _wall_normal(r, Vector2(at.x, at.z))
			spots.append(Vector2(at.x, at.z) + out_dir * (MapBuilder.WALL * 0.5 + DOOR_OUT))
		if spots.is_empty() and not mine.is_empty():
			# No door in the record: its front, the middle of the wall nearest the pavement.
			var best := INF
			var front := Vector2.ZERO
			for e: Vector2 in [Vector2(c.x, r.end.y), Vector2(c.x, r.position.y), Vector2(r.end.x, c.y), Vector2(r.position.x, c.y)]:
				for l: Array in mine:
					var d := _to_loop(e, l)
					if d < best:
						best = d
						front = e + _wall_normal(r, e) * DOOR_OUT
			spots.append(front)
		for s: Vector2 in spots:
			var clear := true
			for other: Rect2 in rects:
				if other.grow(0.1).has_point(s):
					clear = false
			if clear:
				out.append(city.ground(Vector3(s.x, 0.0, s.y)) + Vector3.UP * 0.95)
	if not mine.is_empty():
		_door_places[key] = out      # (kept once the square's pavement is known: a block's record does not change)
	return out


## The outward direction of the wall of `r` that `at` is on (or nearest).
static func _wall_normal(r: Rect2, at: Vector2) -> Vector2:
	var gaps := [absf(at.y - r.end.y), absf(at.y - r.position.y), absf(at.x - r.end.x), absf(at.x - r.position.x)]
	var dirs := [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)]
	return dirs[gaps.find(gaps.min())]


static func _to_loop(at: Vector2, loop: Array) -> float:
	var best := INF
	for i in loop.size():
		var a := Vector2(loop[i].x, loop[i].z)
		var b := Vector2(loop[(i + 1) % loop.size()].x, loop[(i + 1) % loop.size()].z)
		best = minf(best, Geometry2D.get_closest_point_to_segment(at, a, b).distance_to(at))
	return best


## One walker put at a door of `entry` near a player, walking to the nearest pavement. False when
## there is no such door in reach out of every player's sight.
func _put_at_door(main: Node, city: Node, loops: Array, anchors: Array, kinds: Array, people: Node, entry: Dictionary) -> bool:
	var cs: float = city.cell_size
	var reach := int(ceil(WALKER_FAR / cs)) + 1
	var spots: Array = []
	var seen_cells := {}
	for a: Vector3 in anchors:
		var k0: Vector2i = city.cell_of(a)
		for dx in range(-reach, reach + 1):
			for dz in range(-reach, reach + 1):
				var k: Vector2i = k0 + Vector2i(dx, dz)
				if seen_cells.has(k) or not city.is_loaded(k):
					continue
				seen_cells[k] = true
				for s in door_places(city, k, entry, loops):
					spots.append([s, k])
	spots.shuffle()
	var near := float(entry.get("near", 10.0))
	for pair in spots.slice(0, 8):
		var at: Vector3 = pair[0]
		var d := _nearest(at, anchors)
		if d > WALKER_FAR or d < near or city.no_foot(at + Vector3.DOWN * 0.95):
			continue
		if d < WALKER_SEEN_NEAR and not door_in_view and _in_view(main, at) < WALKER_SEEN_NEAR:
			stats["door_not_shown"] = int(stats.get("door_not_shown", 0)) + 1      # (in plain view: another door)
			continue
		var loop: Array = []
		var best := INF
		for l: Array in loops:
			var gap := _to_loop(Vector2(at.x, at.z), l)
			if gap < best:
				best = gap
				loop = l
		if loop.size() < 2 or best > cs * 0.5:
			continue
		if _cleared(at):
			continue
		if door_random:       # (the break: a random spot of a pavement, not the door)
			var j := randi() % loop.size()
			at = city.ground(Vector3(1, 0, 1) * (loop[j] as Vector3).lerp(loop[(j + 1) % loop.size()], randf())) + Vector3.UP * 0.95
		var route: Array = loop.duplicate()
		if randf() < 0.5:
			route.reverse()
		var lane := Vector3(randf_range(-0.9, 0.9), 0, randf_range(-0.9, 0.9))
		route = route.map(func(p): return p + lane)
		var data := {"id": walker_kind(kinds, randf()), "xform": Transform3D(Basis(), at), "path": route, "path_i": 0, "transient": true}
		var who := 0
		if people != null:
			who = int(people.who_for(pair[1]))
			if who > 0:
				data["id"] = walker_kind(kinds, float(who % 1000) / 1000.0)
				data.merge(people.spawn_data(who, at))
			else:
				data.merge(people.clothes_for(absi(int(at.x * 7.0 + at.z * 13.0)), at))
		var node: Node = main.spawn_entity(data)
		if node == null:
			return false
		if node.has_method("_rejoin"):
			node._rejoin()      # (from the door the nearest way to their round of the pavement, then on along it)
		walkers.append({"node": node, "from": at, "age": 0.0, "who": who})
		if people != null:
			people.went_out(who, node)
		door_spawns.append({"node": node, "at": at, "cell": pair[1], "entry": str(entry.get("name", ""))})
		if door_spawns.size() > 64:
			door_spawns.pop_front()
		stats["door_spawns"] = int(stats.get("door_spawns", 0)) + 1
		return true
	return false


## Item 291: far stand-in cars (core/far_crowd.gd) about to cross into a player's ring, where a player
## can see them, become real traffic at the same place, heading, speed and colour, in one step: the
## real car carries the far car's id, and every machine stops drawing that far car the placing it
## exists. One nobody sees is left to go (the ring takes it). Up to `most` cars in all.
func _hand_over(main: Node, city: Node, anchors: Array, most: int, car_kinds: Array) -> void:
	var far = main.get("far_crowd")
	if far == null or not main.has_method("spawn_entity"):
		return
	var going: Array = []
	for p in main.players.get_children():
		going.append(_moving.get(p, Vector3.ZERO))
	for h: Array in far.hand_overs(anchors, main.radio.now(), going):
		if cars.size() >= most:
			stats["hand_full"] = int(stats.get("hand_full", 0)) + 1
			break
		var p: Vector3 = h[1]
		var dir: Vector3 = (h[2] as Vector3) * Vector3(1, 0, 1)
		var kept: bool = h.size() > 5 and h[5]      # (item 342: a far car already drawn inside the ring: handed over even where a wall hides it from here)
		if dir.length() < 0.01 or (not kept and _in_view(main, p, ViewCone.CAR_MARGIN, ViewCone.SPARE_ADD) == INF):
			continue
		var road := _road_at(city, p, dir.normalized())
		if road.is_empty() or not city.ground_ready(p) or not _space_is_clear(p, 6.0):
			stats["hand_skipped"] = int(stats.get("hand_skipped", 0)) + 1
			var why := "hand_no_road" if road.is_empty() else ("hand_no_ground" if not city.ground_ready(p) else "hand_no_room")
			stats[why] = int(stats.get(why, 0)) + 1      # (no room: a real car is already there, and the far car is let go into it: core/far_crowd.gd MERGE)
			continue
		var a: Vector2i = road[0]
		var b: Vector2i = road[1]
		var at := Vector3(p.x, city.road_height(a, b, p.x, p.z) + 0.08, p.z)
		if _cleared(at):
			continue
		if _xings != null and _xings.any() and not _xings.spawn_clear(at, dir, float(h[3])):      # (item 789: as the spawn)
			stats["crossing_skipped"] = int(stats.get("crossing_skipped", 0)) + 1
			continue
		var paint: Color = h[4]
		var spec := {"id": _pick_kind(car_kinds, _district_file(city, at)), "xform": Transform3D(Basis.looking_at(-dir.normalized(), Vector3.UP), at), "transient": true,
				"color": "#" + Color(paint.r, paint.g, paint.b).linear_to_srgb().to_html(false), "far_id": str(h[0])}
		var node: Node = main.spawn_entity(spec)
		if node == null:
			continue
		node.autopilot = true
		node.linear_velocity = dir.normalized() * float(h[3])
		var car := {"node": node, "a": a, "b": b, "next": _pick_next(city, a, b), "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": int(road[2])}
		car["next"] = _next_for(city, car)
		car.merge(_new_driver(node))
		cars.append(car)
		stats["handed_over"] = int(stats.get("handed_over", 0)) + 1
		stats["cars_sent"] = int(stats.get("cars_sent", 0)) + 1


## Item 291: the stretch of road a place is on, driven the way `dir` points: [a, b, lane], or [] if
## none near enough or that way is not allowed (a one-way stretch).
func _road_at(city: Node, p: Vector3, dir: Vector3) -> Array:
	var best := 16.0                 # (a wide way's outer lane is well off its middle line)
	var out: Array = []
	var flat := Vector3(p.x, 0.0, p.z)
	for seg: Array in city.road_segments_near([p], city.cell_size):
		var a: Vector2i = seg[0]
		var b: Vector2i = seg[1]
		var pa: Vector3 = city.corner_pos(a) * Vector3(1, 0, 1)
		var pb: Vector3 = city.corner_pos(b) * Vector3(1, 0, 1)
		if (pb - pa).dot(dir) < 0.0:
			var t := a
			a = b
			b = t
			var tp := pa
			pa = pb
			pb = tp
		var along := (pb - pa).normalized()
		if along.dot(dir) < 0.9 or not city.roads.get(a, []).has(b) or city.traffic_closed(a, b) or city.road_broken(a, b):
			continue
		var off := flat.distance_to(Geometry3D.get_closest_point_to_segment(flat, pa, pb))
		if off >= best:
			continue
		var lane := 0
		var way = city.way_of(a, b)
		if way != null:
			var side := (flat - pa).dot(_right(along))
			var nearest := INF
			for n in city.ways.lanes_each_way(way):
				var d := absf(side - _lane_off(city, a, b, n))
				if d < nearest:
					nearest = d
					lane = n
		best = off
		out = [a, b, lane]
	return out


func _in_view(main: Node, at: Vector3, margin: float = ViewCone.CAR_MARGIN, spare: float = ViewCone.SPARE_FOV) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var best := INF
	for p in main.players.get_children():
		var eye: Vector3 = p.global_position + Vector3.UP * 1.6
		var to: Vector3 = at + Vector3.UP * 1.0 - eye
		var flat := Vector3(to.x, 0.0, to.z)
		if flat.length() >= best:
			continue
		# Item 291: the player's own camera (where it is, which way, its field of view and the screen's
		# shape: core/view_cone.gd), from the air too. --view-old: the body's facing, 65 degrees, flat.
		var lens: Vector2 = p.get("view_lens") if p.get("view_lens") != null else Vector2.ZERO
		if not view_old and lens.x > 0.0:
			eye = p.view_at
			to = at + Vector3.UP * 1.0 - eye
			if not ViewCone.sees(eye, p.view_dir, lens.x + spare, lens.y, at + Vector3.UP * 0.8, margin):
				continue
			if to.length() > EYE_CLEAR * 2.0:      # (the line of sight starts a little out from the lens: a lamp post beside the camera hides nothing)
				eye += to.normalized() * EYE_CLEAR
				to = at + Vector3.UP * 1.0 - eye
		else:
			var facing: Vector3 = -p.global_basis.z
			facing.y = 0.0
			if flat.length() < 0.1 or facing.length() < 0.01 or rad_to_deg(facing.angle_to(flat)) > VIEW_HALF:
				continue
		var q := PhysicsRayQueryParameters3D.create(eye, eye + to)
		q.exclude = [p.get_rid()]
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty() or not (hit.collider is StaticBody3D):      # (a car in the way hides little)
			best = flat.length()
		elif not view_old and (_not_hiding(hit, eye + to) or _clear_to(space, p, eye, at + Vector3.UP * 2.4) or (not low_old and _shows_round(space, p, eye, at))):
			best = flat.length()       # (item 291: the road or a kerb beside it, or its roof shows over a wall; item 342: or its wheels show under a deck)
	return best


## Item 291, for tools/popin.gd: why the view test said what it did about `at`, for each player.
func _view_why(main: Node, at: Vector3) -> String:
	var out: Array = []
	for p in main.players.get_children():
		var lens: Vector2 = p.get("view_lens") if p.get("view_lens") != null else Vector2.ZERO
		var cone := ViewCone.sees(p.view_at, p.view_dir, lens.x + ViewCone.SPARE_ADD, lens.y, at + Vector3.UP * 0.8, ViewCone.CAR_MARGIN) if lens.x > 0.0 else false
		var q := PhysicsRayQueryParameters3D.create(p.view_at, at + Vector3.UP)
		q.exclude = [p.get_rid()]
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		out.append("lens %.0f/%.2f cone %s at %s dir %s; hit %s" % [lens.x, lens.y, cone, p.view_at.snapped(Vector3.ONE * 0.1), p.view_dir.snapped(Vector3.ONE * 0.01),
			"none" if hit.is_empty() else "%s %s n %s %.0f m short" % [hit.collider.get_class(), hit.collider.name, (hit.normal as Vector3).snapped(Vector3.ONE * 0.01), (hit.position as Vector3).distance_to(at + Vector3.UP)]])
	return " | ".join(out)


## Item 291: a hit that does not hide what is behind it: something right beside the car.
func _not_hiding(hit: Dictionary, target: Vector3) -> bool:
	return (hit.position as Vector3).distance_to(target) < HIDE_SHORT


## Item 342: whether a line from `from` reaches the wheels of a car at `at`, or either of its sides.
func _shows_round(space: PhysicsDirectSpaceState3D, p: Node, from: Vector3, at: Vector3) -> bool:
	if _clear_to(space, p, from, at + Vector3.UP * LOW_LOOK):
		return true
	var side := ((at - from) * Vector3(1, 0, 1)).cross(Vector3.UP).normalized() * SIDE_LOOK
	return _clear_to(space, p, from, at + Vector3.UP + side) or _clear_to(space, p, from, at + Vector3.UP - side)


func _clear_to(space: PhysicsDirectSpaceState3D, p: Node, from: Vector3, to: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.exclude = [p.get_rid()]
	var hit: Dictionary = space.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D) or _not_hiding(hit, to)


func _space_is_clear(at: Vector3, radius: float) -> bool:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.global_position.distance_to(at) < radius:
			return false
	return true


## One of these kinds at random. A vehicle file's "traffic_share" makes it commoner or
## rarer than the rest (1 if it does not say; 0.5 is half as common). Item 298: the district the car
## is put on in (its file, or {}) weighs each kind again by its "traffic" "kinds" (a kind it leaves out
## by "*", else 1): a farm town's pickups, the city's vans.
func _pick_kind(kinds: Array, district: Dictionary = {}) -> String:
	return pick_kind_at(kinds, district, randf())


static func pick_kind_at(kinds: Array, district: Dictionary, roll01: float) -> String:
	var total := 0.0
	for id in kinds:
		total += kind_weight(str(id), district)
	var roll := roll01 * total
	for id in kinds:
		roll -= kind_weight(str(id), district)
		if roll <= 0.0:
			return id
	return kinds[-1]


## How common a kind of traffic is in a district (its file, or {}): the vehicle's "traffic_share"
## times the district's "traffic" "kinds" weight for it.
static func kind_weight(id: String, district: Dictionary) -> float:
	var w := maxf(0.0, float(Mods.defs[id].get("traffic_share", 1.0)))
	var t = district.get("traffic")
	if t is Dictionary and t.get("kinds") is Dictionary and not mix_broken:
		w *= maxf(0.0, float(t["kinds"].get(id, t["kinds"].get("*", 1.0))))
	return w


## Item 298: an old car's paint. Of a district's traffic, "traffic" "old" (0 to 1) is old: its paint
## faded (less colour, a little lighter, greyer) by "fade" (0.5 if it does not say). `roll` 0 to 1.
static func aged_paint(c: Color, roll: float, district: Dictionary) -> Color:
	var t = district.get("traffic")
	if not (t is Dictionary) or mix_broken or roll >= float(t.get("old", 0.0)):
		return c
	var fade := clampf(float(t.get("fade", 0.5)), 0.0, 1.0)
	return Color.from_hsv(c.h, c.s * (1.0 - 0.7 * fade), lerpf(c.v, 0.62, fade * 0.6))


## --alive-break=mix: the districts' mix is not read (tools/alive.gd traffic must FAIL).
static var mix_broken := OS.get_cmdline_user_args().has("--alive-break=mix")
var _district_files: Dictionary = {}


## The file of the district a place is in, or {}.
func _district_file(city: Node, at: Vector3) -> Dictionary:
	if city == null or city.get("districts") == null:
		return {}
	var id := str(city.districts.at(at))
	if id == "":
		return {}
	if _district_files.is_empty():
		_district_files = Mods.data_by_id("districts")
	var f = _district_files.get(id, {})
	return f if f is Dictionary else {}


## Item 399: how many walk (x) and drive (y) where the players are, times the Pedestrians and
## Traffic rules: the mean over the players of their district's "crowd" (1 each where the map names
## no district, or its file says nothing). Busy roads downtown, people in the squares and the
## college, quiet homes (walaby, 2026-12-09: "maybe in some areas but not everywhere").
func crowd_here(city: Node, anchors: Array) -> Vector2:
	if crowd_old or anchors.is_empty():
		return Vector2.ONE
	var sum := Vector2.ZERO
	for a: Vector3 in anchors:
		sum += crowd_of(_district_file(city, a))
	return sum / anchors.size()


## A district file's "crowd": (walkers, cars), 1 each that it does not say, never below 0.
static func crowd_of(district: Dictionary) -> Vector2:
	var c = district.get("crowd")
	if not (c is Dictionary):
		return Vector2.ONE
	return Vector2(maxf(0.0, float(c.get("walkers", 1.0))), maxf(0.0, float(c.get("cars", 1.0))))


## The most any installed district asks for, 1 at least: what a rule turned down by hand is held to
## at once, so walking from a quiet district into a busy one takes nobody off in view (R6).
var _crowd_most := Vector2.ZERO
func crowd_most() -> Vector2:
	if crowd_old:
		return Vector2.ONE
	if _crowd_most == Vector2.ZERO:
		_crowd_most = Vector2.ONE
		for f in Mods.data_by_id("districts").values():
			if f is Dictionary:
				_crowd_most = _crowd_most.max(crowd_of(f))
	return _crowd_most


## The brand whose livery a traffic vehicle of this kind wears, for a roll from 0 to 1: its file's
## "livery" "brand" when the roll is under the livery's "traffic_share" (0 if it does not say), else ""
## (core/vehicle.gd, "A livery", item 278).
static func livery_roll(def: Dictionary, roll: float) -> String:
	var liv = def.get("livery")
	if not (liv is Dictionary) or str(liv.get("brand", "")) == "":
		return ""
	return str(liv["brand"]) if roll < clampf(float(liv.get("traffic_share", 0.0)), 0.0, 1.0) else ""


## Which kind of person on foot to put out, from `share` (0 to 1): each kind in npcs/ takes its
## "street_share" of the street (1 if left out; the base game's pedestrian is 1, so a mod's kind with
## 0.25 is about one walker in five beside it). A resident (`who`) is always the same kind.
static func walker_kind(kinds: Array, share: float) -> String:
	var total := 0.0
	for id in kinds:
		total += maxf(0.0, float(Mods.defs[id].get("street_share", 1.0)))
	if total <= 0.0:
		return str(kinds[int(share * kinds.size()) % kinds.size()])
	var roll := share * total
	for id in kinds:
		roll -= maxf(0.0, float(Mods.defs[id].get("street_share", 1.0)))
		if roll < 0.0:
			return str(id)
	return str(kinds[-1])


func _ids(kind: String) -> Array:
	var out: Array = []
	for id in Mods.defs:
		if Mods.defs[id]["kind"] == kind and not Mods.defs[id].get("no_ambient", false):
			out.append(id)
	return out
