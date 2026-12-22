extends Node
## Development tool: the people of the town, as a player meets them. (Iteration 242.)
##     -- --host --walkabout             the audit: walk, shoot, run one down, kill one quietly
##     -- --host --walkabout=crowd       the population in steps, with a guest's bandwidth
##     -- --join=... --walkabout=guest   the guest of the crowd run: what it receives
##     -- --host --walkabout --walkabout-hour=23.5   the audit at another hour (the drunk, T6)
## The host's player walks a street of the middle of town while everybody on foot is
## watched twice a second, and each thing a player does to them is done once and what
## they did about it measured: who is stuck, who walked through a wall or stands in the
## road, who fell through the ground, who appeared in plain view, who ran from a shot,
## who got up after being run down, who noticed a body. Each line is "WALK ok" or
## "WALK FAIL"; it ends with WALKABOUT: PASS or FAIL.

const WALL_MASK := 1                 # the town's walls and ground are on the first layer
const SAMPLE := 0.5                  # seconds between looks
const STUCK_FOR := 6.0               # seconds with under a metre walked, on a walk, is stuck
const IN_ROAD := 4.0                 # metres from a road's middle line, away from a junction: in the carriageway
const JUNCTION_ROOM := 13.0          # ...a junction's middle this near is a crossing, not the road
const SEEN_POP := 60.0               # somebody appearing nearer than this, in plain view, popped up
const CROWD_STEPS_PAST := [60, 150, 300, 450, 600, 800]   # the crowd run's steps (P25: past the rule's top)
# What a step must hold to count (P25, Iteration 294). A frame at 60 a second is 16.7 ms; the
# processor's work on it (the scripts' step and the physics' step) is kept to 10 ms on the mean,
# so the rest is left for drawing (which a headless run does not do), and to 16.7 ms on the
# worst frame in a hundred. A guest's line: 512 kB/s (4 Mbit/s) a guest. And at least 90% of
# the number asked for must actually be there.
const CAP_CPU_MEAN := 10.0
const CAP_CPU_WORST := 16.7
const CAP_GUEST_KBS := 512.0
const CAP_SPAWNED := 0.9
const FrameMarks := preload("res://tools/frame_marks.gd")
const StreetErrand := preload("res://core/street_errand.gd")

var main: Node
var city: Node
var ambient: Node
var failed := 0
var marks := {}                      # body -> {"last": position, "walked_at": [[time, walked]], "born": time}
var t := 0.0
var counts := {"looks": 0, "through_wall": 0, "in_road": 0, "fell": 0, "stuck": 0, "overlap": 0, "popped": 0, "appeared": 0, "people_looks": 0}
var stuck_ones := {}
var break_party_wait := false       # made fault (item 533): every follower or talker beside a standing leader counted stuck
var break_errand_wait := false      # made fault (item 476): stood about on an errand counted stuck, errands every 1 to 3 s
var kerb_waits: Array = []            # seconds of each wait at a kerb seen through (item 343)
const KERB_LONG := 8.0                # a wait at a kerb this long is a long one
const KERB_LONG_SHARE := 0.25         # ...and at most this share of the waits may be long ones
var road_ones := {}
var wall_ones := {}
var people_asked := 0
var primed := false                  # the first look has been taken: anybody new after it has appeared


func run(m: Node, mode: String = "") -> void:
	main = m
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if mode == "guest":
		await _guest()
		return
	Rules.set_value("base:police", 0)
	var hour := 13.0
	for arg: String in OS.get_cmdline_user_args():
		if arg == "--walkabout-party-break":
			break_party_wait = true
		if arg == "--walkabout-errand-break":
			break_errand_wait = true
			StreetErrand.data()["every"] = [1, 3]
		if arg.begins_with("--walkabout-hour="):          # (the people's day T6: the audit at 23:30, the drunk among them)
			hour = float(arg.get_slice("=", 1))
	Rules.set_value("base:time_of_day", hour)
	if hour != 13.0:
		print("WALK at %05.2f by the clock" % hour)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(38, 1.0, 38)) + Vector3.UP
	me.rotation.y = PI * 0.25
	city.refresh()
	if mode.is_valid_int():
		people_asked = int(mode)
	if mode == "crowd":
		await _crowd()
	else:
		await _audit()
	print("WALKABOUT drunk: %d of the %d people still watched at the end had the manner" % [marks.keys().filter(func(n): return is_instance_valid(n) and str(n.get("manner")) == "drunk").size(), marks.size()])
	print("WALKABOUT ambient: ", ambient.stats)
	print("WALKABOUT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


# --- the audit ---

func _audit() -> void:
	var me: Node3D = main.local_player()
	var want := int(Rules.get_value("base:pedestrians", 30))
	if people_asked > 0:                                 # (--walkabout=90: the audit with a bigger crowd)
		Rules.set_value("base:pedestrians", people_asked)
		want = people_asked
	await _fill(want, 30.0)
	print("WALK %d people on foot with the rule at %d" % [ambient.walkers.size(), want])
	# 1. A walk: 40 s along the street and back, watching everybody.
	var from: Vector3 = me.global_position
	var to: Vector3 = main.ground(from + Vector3(70, 0, 0)) + Vector3.UP
	var began := t
	while t - began < 40.0:
		var k: float = pingpong((t - began) / 20.0, 1.0)
		me.global_position = from.lerp(to, k)
		me.rotation.y = atan2(-(to - from).x, -(to - from).z) if (t - began) < 20.0 else atan2(-(from - to).x, -(from - to).z)
		await _look()
	_report_walk("on a walk")
	# 2. A shot into the air: who is near enough runs, away from it, and walks again after.
	# Go to where the most people are, as a player looking for trouble would.
	var crowded: Node3D = null
	var most := -1
	for n in _on_foot():
		var c := _on_foot().filter(func(o): return o.global_position.distance_to(n.global_position) < 12.0).size()
		if c > most and n.global_position.distance_to(me.global_position) < 90.0:
			most = c
			crowded = n
	if crowded != null:
		me.global_position = crowded.global_position + Vector3(2, 0.2, 0)
		await _wait(0.5)
	var shot_at: Vector3 = me.global_position
	var near: Array = _on_foot().filter(func(n): return n.global_position.distance_to(shot_at) < 18.0 and n.flees and n.carries == "")
	var dist0 := {}
	for n in near:
		dist0[n] = n.global_position.distance_to(shot_at)
	var fired: bool = main.combat.fire(me.peer_id, "base:pistol", shot_at + Vector3(0, 30, 5))
	await _wait(0.6)
	var ran := near.filter(func(n): return is_instance_valid(n) and n.scared > 0.0).size()
	await _wait(4.0)
	var away := 0
	var into_road := 0
	for n in near:
		if is_instance_valid(n) and n.global_position.distance_to(shot_at) > float(dist0[n]) + 4.0:
			away += 1
		if is_instance_valid(n) and _in_road(n.global_position):
			into_road += 1
	print("WALK a shot (fired %s): %d of %d people within 18 m ran at once, %d were 4 m further off 4.6 s later, %d of them in the road" % [fired, ran, near.size(), away, into_road])
	_say(near.size() < 3 or ran >= near.size() * 0.8, "people near a shot run from it (%d of %d)" % [ran, near.size()])
	_say(near.size() < 3 or away >= near.size() * 0.6, "and get away from it (%d of %d)" % [away, near.size()])
	# ...and once they calm down they walk on: nobody left stood where the fright ended.
	_reset_marks()
	began = t
	while t - began < 22.0:
		await _look()
	var frightened_stuck := 0
	for n in near:
		if is_instance_valid(n) and stuck_ones.has(n):
			frightened_stuck += 1
	var ran_into_road := near.filter(func(n): return road_ones.has(n)).size()
	print("WALK after the shot: %d of the %d who ran were in the road at some look, as they calmed down and went back (%s)" % [ran_into_road, near.size(), _names(road_ones)])
	# (A note, not a check: somebody who ran across a road has to cross it again. The short
	# way back is checked on its own, with no traffic, below.)
	print("WALK after the shot: %d of the %d who ran were stuck somewhere for %.0f s or more in the 22 s after" % [frightened_stuck, near.size(), STUCK_FOR])
	_say(frightened_stuck <= maxi(1, int(near.size() * 0.15)), "people who ran from a shot walk again after (%d of %d stuck)" % [frightened_stuck, near.size()])
	_report_walk("after the shot")
	await _fright_end()
	# 3. Run down: a car into somebody at 14 m/s. They go down, they get up, they walk on.
	await _run_down(me)
	# 4. A body: somebody killed without a sound. Do those who see it react?
	await _quiet_kill(me)


## One walker, put 9 m off their round of the pavement (out from the block, as somebody
## who ran from a shot ends up), calms down there: how far do they walk before they are on
## their own pavement again? The shortest way is about 9 m.
func _fright_end() -> void:
	var traffic := int(Rules.get_value("base:traffic", 10))
	Rules.set_value("base:traffic", 0)                  # (nobody run down on the way: that is another check)
	await _wait(1.5)
	await _fright_end_now()
	Rules.set_value("base:traffic", traffic)


func _fright_end_now() -> void:
	var who: Node3D = null
	for n in _on_foot():
		if n.knocked <= 0.0 and n.scared <= 0.0 and n.angry <= 0.0 and n.path.size() >= 3 and not n.dead and n.global_position.distance_to(main.local_player().global_position) < 60.0:
			who = n
			break
	if who == null:
		_say(false, "somebody to frighten")
		return
	var middle := Vector3.ZERO
	for q in who.path:
		middle += q
	middle /= who.path.size()
	var a: Vector3 = who.path[who.path_i]
	var b: Vector3 = who.path[(who.path_i + 1) % who.path.size()]
	var on: Vector3 = a.lerp(b, 0.5)
	var out: Vector3 = ((on - middle) * Vector3(1, 0, 1)).normalized()
	var turn_to: int = (who.path_i + 2) % who.path.size()      # (making for a point round the far side, as somebody often is)
	if who.one_way:
		# (an errand's route, item 292, is no loop round a block: its middle says nothing of which side
		# the street is, and "out" from it could be into a building. Item 343: square off a stretch of
		# it, to the side nearer the road's middle, as out from a block's loop is, and one where the
		# whole route is 9 m off, not a bend of it nearer)
		var best_off := -1.0
		for j in who.path.size() - 1:
			var k: int = (who.path_i + j) % (who.path.size() - 1)
			var a1: Vector3 = who.path[k]
			var b1: Vector3 = who.path[k + 1]
			if a1.distance_to(b1) < 0.5:
				continue
			var side: Vector3 = ((b1 - a1) * Vector3(1, 0, 1)).normalized().cross(Vector3.UP)
			var on1: Vector3 = a1.lerp(b1, 0.5)
			var r1: Dictionary = city.on_road(on1 + side * 9.0)
			var r2: Dictionary = city.on_road(on1 - side * 9.0)
			var out1: Vector3 = side if float(r1.get("off", INF)) <= float(r2.get("off", INF)) else -side
			for o in [out1, -out1]:          # (the road's side first; the other if a bend of the route is near it)
				var off1 := _off_route(on1 + o * 9.0, who.path) + (0.0 if o == out1 else -0.5)
				if off1 > best_off:
					best_off = off1
					on = on1
					out = o
					turn_to = mini(k + 2, who.path.size() - 1)
			if best_off > 8.5:
				break
	var start: Vector3 = on + out * 9.0
	start.y = city.surface(start.x, start.z) + 0.95
	who.global_position = start
	who.linear_velocity = Vector3.ZERO
	who.path_i = turn_to
	who.scared = 0.05
	who.set("_danger", start - out)
	var w0: float = who.walked
	var back_after := -1.0
	var in_road := 0
	var waited := 0.0
	var trace: Array = ["%s, %d points, %.1f off at %.0f,%.0f" % ["on an errand" if who.one_way else "round their block", who.path.size(), _off_loop(who), start.x, start.z]]
	while waited < 14.0 and is_instance_valid(who):
		await _wait(0.25)
		waited += 0.25
		if not is_instance_valid(who):
			print("WALK a fright's end: the walker was taken off the street after %.2f s (freed: not this check's doing)" % waited)
			break
		if _in_road(who.global_position):
			in_road += 1
		if int(waited * 4.0) % 4 == 0:
			trace.append("%.0f,%.0f %.1f off%s%s" % [who.global_position.x, who.global_position.z, _off_loop(who), " for %.0f,%.0f" % [who._back_to.x, who._back_to.z] if who._back_to != null else "", " turned %.2f" % who._lane_turn if who._lane_turn != 0.0 else ""] + (" breaking '%s'" % who.breaking if str(who.breaking) != "" else "") + (" watching" if who.watching > 0.0 else "") + (" sitting" if who.sitting else ""))
		if _off_loop(who) < 1.2:
			back_after = who.walked - w0
			break
	# ...and then walks along it, not on across it towards wherever they were making for.
	var strayed := 0.0
	waited = 0.0
	while back_after >= 0.0 and waited < 6.0 and is_instance_valid(who):
		await _wait(0.25)
		waited += 0.25
		if is_instance_valid(who):
			strayed = maxf(strayed, _off_loop(who))
	if is_instance_valid(who) and back_after < 0.0:
		print("WALK a fright's end: never back; at the end %.1f m off it, knocked %.1f, scared %.1f, angry %.1f, walked %.1f m; speed %.2f m/s, path %d points, making for %d, %.1f m from the player" % [_off_loop(who), who.knocked, who.scared, who.angry, who.walked - w0,
			Vector2(who.linear_velocity.x, who.linear_velocity.z).length(), who.path.size(), who.path_i, who.global_position.distance_to(main.local_player().global_position)])
	print("WALK a fright's end, each second: %s" % "; ".join(trace))
	print("WALK a fright's end: 9 m off their pavement, back on it after walking %s (%d looks in the road on the way), then at most %.1f m off it in the next 6 s" % [("%.1f m" % back_after) if back_after >= 0.0 else "never, in 14 s", in_road, strayed])
	_say(back_after >= 0.0 and back_after < 13.0 and strayed < 2.0, "somebody calming down goes back to their own pavement the short way and walks on along it (%.1f m for 9 m off, then %.1f m off it)" % [back_after, strayed])


## How far `p` is from an errand's route (open: no stretch from its end back to its start).
func _off_route(p: Vector3, path: Array) -> float:
	var here := Vector2(p.x, p.z)
	var best := INF
	for i in path.size() - 1:
		var a2 := Vector2(path[i].x, path[i].z)
		var along := Vector2(path[i + 1].x, path[i + 1].z) - a2
		var k := clampf((here - a2).dot(along) / maxf(along.length_squared(), 0.001), 0.0, 1.0)
		best = minf(best, here.distance_to(a2 + along * k))
	return best


func _off_loop(n: Node3D) -> float:
	var here := Vector2(n.global_position.x, n.global_position.z)
	var best := INF
	for i in n.path.size():
		var a: Vector3 = n.path[i]
		var b: Vector3 = n.path[(i + 1) % n.path.size()]
		var a2 := Vector2(a.x, a.z)
		var along := Vector2(b.x, b.z) - a2
		var k := clampf((here - a2).dot(along) / maxf(along.length_squared(), 0.001), 0.0, 1.0)
		best = minf(best, here.distance_to(a2 + along * k))
	return best


func _run_down(me: Node3D) -> void:
	# Knocked down and up again is the walk's to check, with the rule "Cars hurt people"
	# off: since Iteration 297 a hit at 14 m/s also hurts and takes a leg, and that is
	# --gorebar's to check (item 128: this step went red when the rule came in).
	var hurts = Rules.get_value("base:run_down", true)
	Rules.set_value("base:run_down", false)
	var tried := {}
	for attempt in 3:
		if await _run_down_once(me, tried):
			break
	Rules.set_value("base:run_down", hurts)


func _run_down_once(me: Node3D, tried: Dictionary) -> bool:
	var target: Node3D = null
	for n in _on_foot():
		if n.knocked <= 0.0 and n.scared <= 0.0 and not tried.has(n) and n.global_position.distance_to(me.global_position) < 60.0:
			target = n
			tried[n] = true
			break
	if target == null:
		_say(false, "somebody to run down")
		return true
	var car_kinds: Array = ambient._ids("vehicle")
	var at: Vector3 = target.global_position + Vector3(-12, 0.3, 0)
	var car: Node = main.spawn_entity({"id": car_kinds[0], "xform": Transform3D(Basis.looking_at(Vector3.LEFT, Vector3.UP), at), "transient": true})
	var lookers := _on_foot().filter(func(n): return n != target and n.global_position.distance_to(target.global_position) < 15.0)
	for i in 120:
		if not is_instance_valid(car) or not is_instance_valid(target):
			break
		var to: Vector3 = (target.global_position - car.global_position) * Vector3(1, 0, 1)
		car.linear_velocity = to.normalized() * 14.0 + Vector3(0, car.linear_velocity.y, 0)
		await get_tree().physics_frame
		if target.knocked > 0.0:
			break
	var went_down: bool = is_instance_valid(target) and target.knocked > 0.0
	if not went_down and tried.size() < 3:
		if is_instance_valid(car):
			car.queue_free()
		print("WALK run down: the car missed %s; another" % (target.name if is_instance_valid(target) else "them"))
		return false
	await _wait(1.0)
	var saw := lookers.filter(func(n): return is_instance_valid(n) and n.scared > 0.0).size()
	if is_instance_valid(car):
		car.queue_free()
	await _wait(9.0)
	var up: bool = is_instance_valid(target) and not target.dead and target.knocked <= 0.0
	var w0: float = target.walked if is_instance_valid(target) else 0.0
	await _wait(5.0)
	var walks: bool = is_instance_valid(target) and target.walked - w0 > 2.0
	print("WALK run down: went down %s, up again after 10 s %s, walking on %s (the rule \"Cars hurt people\" off for it); %d of %d people within 15 m reacted" % [went_down, up, walks, saw, lookers.size()])
	_say(went_down, "a car at 14 m/s knocks somebody down")
	_say(not went_down or (up and walks), "and they get up and walk on")
	_say(lookers.size() < 2 or saw >= 1, "somebody nearby reacts to a person being run down (%d of %d)" % [saw, lookers.size()])
	return true


func _quiet_kill(me: Node3D) -> void:
	var target: Node3D = null
	var best := 0
	for n in _on_foot():
		if n.knocked > 0.0 or n.scared > 0.0:
			continue
		var c := _on_foot().filter(func(o): return o != n and o.global_position.distance_to(n.global_position) < 15.0).size()
		if c > best:
			best = c
			target = n
	if target == null:
		_say(false, "somebody to kill quietly with others near")
		return
	var lookers := _on_foot().filter(func(n): return n != target and n.global_position.distance_to(target.global_position) < 15.0 and _clear(n.global_position, target.global_position))
	target.hurt(500.0, me.peer_id, {"weapon": "base:knife"})
	await _wait(2.0)
	var saw := lookers.filter(func(n): return is_instance_valid(n) and n.scared > 0.0).size()
	print("WALK a quiet killing: dead %s; %d of %d people within 15 m with a clear sight of it reacted" % [target.dead, saw, lookers.size()])
	_say(lookers.size() < 2 or saw >= int(lookers.size() * 0.5), "people who see somebody killed react (%d of %d)" % [saw, lookers.size()])


func _report_walk(when: String) -> void:
	var people := maxi(1, counts["people_looks"])
	print("WALK %s: %d looks at %d people; stuck %d (%s); through a wall %d (%s); in the road %d (%s); fell through %d; pressed into each other %d pairs; appeared %d, %d of them nearer than %.0f m in plain view" % [
		when, counts["looks"], marks.size(), counts["stuck"], _names(stuck_ones), counts["through_wall"], _names(wall_ones), counts["in_road"], _names(road_ones), counts["fell"], counts["overlap"], counts["appeared"], counts["popped"], SEEN_POP])
	_say(counts["stuck"] <= maxi(1, int(marks.size() * 0.1)), "%s: people keep walking (%d stuck of %d)" % [when, counts["stuck"], marks.size()])
	_say(counts["through_wall"] == 0, "%s: nobody walks through a wall (%d)" % [when, counts["through_wall"]])
	if when == "on a walk":
		var waits := kerb_waits.duplicate()
		for n in marks:                       # (waits still going count as long as they have been)
			if is_instance_valid(n) and float(marks[n].get("kerb", 0.0)) > 0.0:
				waits.append(float(marks[n]["kerb"]))
		waits.sort()
		var long := waits.filter(func(w): return w >= KERB_LONG).size()
		var most: float = waits.back() if not waits.is_empty() else 0.0
		print("WALK kerb waits %s: %d (the longest %.1f s, %d of them %.0f s or more): %s" % [when, waits.size(), most, long, KERB_LONG, ", ".join(waits.map(func(w): return "%.1f" % w))])
		_say(most <= 21.0 and long <= maxi(1, int(waits.size() * KERB_LONG_SHARE)), "%s: people wait at a kerb only a while (%d of %d waits %.0f s or more, the longest %.1f s)" % [when, long, waits.size(), KERB_LONG, most])
	if when == "on a walk":
		_say(counts["in_road"] * 100 <= people * 2, "%s: people keep out of the road (%d of %d looks)" % [when, counts["in_road"], people])
	_say(counts["fell"] == 0, "%s: nobody falls through the ground (%d)" % [when, counts["fell"]])
	_say(counts["popped"] <= maxi(1, int(counts["appeared"] * 0.1)), "%s: nobody appears in plain view near the player (%d of %d)" % [when, counts["popped"], counts["appeared"]])


func _reset_marks() -> void:
	for k in counts:
		counts[k] = 0
	stuck_ones.clear()
	kerb_waits.clear()
	road_ones.clear()
	wall_ones.clear()
	for n in marks:
		if is_instance_valid(n):
			marks[n]["walked_at"] = [[t, n.walked]]
			marks[n]["kerb"] = 0.0


## One look at everybody on foot.
func _look() -> void:
	await _wait(SAMPLE)
	counts["looks"] += 1
	var me: Node3D = main.local_player()
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var all := _on_foot()
	for n in all:
		var p: Vector3 = n.global_position
		counts["people_looks"] += 1
		if not marks.has(n):
			marks[n] = {"last": p, "walked_at": [[t, n.walked]], "born": t}
			if primed:
				counts["appeared"] += 1
				if ambient._in_view(main, p) < SEEN_POP:
					counts["popped"] += 1
			continue
		var mk: Dictionary = marks[n]
		var busy: bool = n.dead or n.knocked > 0.0 or n.scared > 0.0 or n.angry > 0.0 or n.holder != 0 or n.freeze or n.arrived or n.watching > 0.0      # (arrived: stood at the end of an errand a while, item 292, not stuck; watching: stood watching a fight or a shot, 6 to 10 s, see_fight, item 343)
		# At a kerb, held by the traffic (item 343): waiting, not stuck, for as long as the wait's limit
		# allows; the wait is timed and judged on its own (_report_walk).
		# Stood about on a street errand's wait (item 476: Iteration 616's errands lean outside the pub 30 to
		# 90 s, look round a shop, stand aside): meant, not stuck. A "go" step that stalls still counts.
		busy = busy or (_errand_wait(n) and not break_errand_wait)
		# ...and a bad day's sulk or cry (item 318, moods.json: 15 to 30 s stood still) is meant too.
		busy = busy or ((str(n.get("breaking")) == "sulk" or str(n.get("breaking")) == "cry") and not break_errand_wait)
		# Stood talking (a party's leader, 8 to 20 s, _talk_step) or stood beside a leader who is: the leader
		# talking, sat, or at the end of an errand, and this one within 1.6 m of them (item 533). A follower
		# further off, or beside a leader who is walking, is not excused: that one is held up.
		busy = busy or (_stands_with_party(n) and not break_party_wait)
		var kerb: bool = n.has_method("at_kerb") and n.at_kerb()
		if kerb:
			mk["kerb"] = maxf(float(mk.get("kerb", 0.0)), float(n.kerb_waited))
			busy = busy or float(n.kerb_waited) <= float(n.KERB_MOST) + 1.0
		elif float(mk.get("kerb", 0.0)) > 0.0:
			kerb_waits.append(float(mk["kerb"]))
			mk["kerb"] = 0.0
		# Through a wall: something static between where they were and where they are.
		if not busy:
			var q := PhysicsRayQueryParameters3D.create(mk["last"] + Vector3.UP * 0.2, p + Vector3.UP * 0.2, WALL_MASK, [n.get_rid()])
			q.collide_with_areas = false
			var hit: Dictionary = space.intersect_ray(q)
			if not hit.is_empty() and hit.collider is StaticBody3D and (mk["last"] as Vector3).distance_to(p) < 5.0 and _wall_all_along(space, n, mk["last"], p):
				counts["through_wall"] += 1
				wall_ones[n] = true
				# Item 677: say who, through what, and how they sat at the look before (a stand-up's spot
				# is tested for room, not for sight of the seat: core/seats.gd stand_spot).
				var was: Dictionary = mk.get("was", {})
				print("WALK through a wall: %s from %.1f,%.1f to %.1f,%.1f through %s; the look before: sitting %s, seat '%s', stood for '%s', sat last on '%s'; now: sitting %s, seat '%s', stood for '%s', sat last on '%s'" % [
					n.name, (mk["last"] as Vector3).x, (mk["last"] as Vector3).z, p.x, p.z, _wall_name(hit.collider),
					str(was.get("sitting")), str(was.get("seat")), str(was.get("stood_for")), str(was.get("sit_last")),
					str(n.get("sitting")), str(n.get("seat")), str(n.get("stood_for")), str(n.get("_sit_last"))])
		mk["last"] = p
		mk["was"] = {"sitting": n.get("sitting"), "seat": n.get("seat"), "stood_for": n.get("stood_for"), "sit_last": n.get("_sit_last")}
		# Fell through: well under the ground.
		if p.y < city.surface(p.x, p.z) - 0.6 and not _floor_under(space, n):          # (their middle stands 0.95 m over the ground; under it on a floor, a station's or an underpass's, is not fallen: item 343)
			counts["fell"] += 1
			if not mk.has("fell"):
				mk["fell"] = true
				print("WALK fell: %s at %.1f,%.1f,%.1f, the ground %.1f there; %s" % [n.name, p.x, p.y, p.z, city.surface(p.x, p.z), _why_stuck(n)])
		if not busy and _in_road(p):
			counts["in_road"] += 1
			road_ones[n] = true
		# Stuck: on a walk and under a metre in STUCK_FOR seconds.
		var hist: Array = mk["walked_at"]
		hist.append([t, n.walked])
		while hist.size() > 2 and t - float(hist[1][0]) >= STUCK_FOR:
			hist.pop_front()
		if busy:
			mk["walked_at"] = [[t, n.walked]]
		elif t - float(hist[0][0]) >= STUCK_FOR and n.walked - float(hist[0][1]) < 1.0 and not stuck_ones.has(n):
			counts["stuck"] += 1
			stuck_ones[n] = true
			print("WALK stuck: %s" % _why_stuck(n))
	for i in all.size():
		for j in range(i + 1, all.size()):
			if all[i].global_position.distance_to(all[j].global_position) < 0.35 and not all[i].dead and not all[j].dead:
				counts["overlap"] += 1
	for n in marks.keys():
		if not is_instance_valid(n):
			marks.erase(n)
	primed = true


## A wall's name for the through-a-wall line: the body and the two above it (a street thing's panel
## is a shape under its block's body).
func _wall_name(c: Object) -> String:
	var node := c as Node
	if node == null:
		return str(c)
	var s := str(node.name)
	var up := node.get_parent()
	for i in 2:
		if up == null:
			break
		s = "%s/%s" % [up.name, s]
		up = up.get_parent()
	return s


## A step that clips the end of a wall (somebody going round a panel's corner, item 533: the chord of two
## looks 0.5 s apart cuts the corner) is not through it: the same step 0.35 m to either side must hit a
## wall too, as a step through a wall's middle does.
func _wall_all_along(space: PhysicsDirectSpaceState3D, n: Node3D, a: Vector3, b: Vector3) -> bool:
	var along := (b - a) * Vector3(1, 0, 1)
	if along.length() < 0.01:
		return true
	var side := along.normalized().cross(Vector3.UP) * 0.35
	for sgn in [1.0, -1.0]:
		var q := PhysicsRayQueryParameters3D.create(a + side * sgn + Vector3.UP * 0.2, b + side * sgn + Vector3.UP * 0.2, WALL_MASK, [n.get_rid()])
		q.collide_with_areas = false
		var h: Dictionary = space.intersect_ray(q)
		if h.is_empty() or not h.collider is StaticBody3D:
			return false
	return true


## Something of the town's (layer 1) under their feet: a floor below the street (a station, an
## underpass) that city.surface does not know of.
func _floor_under(space: PhysicsDirectSpaceState3D, n: Node3D) -> bool:
	var q := PhysicsRayQueryParameters3D.create(n.global_position, n.global_position + Vector3.DOWN * 2.0, WALL_MASK, [n.get_rid()])
	return not space.intersect_ray(q).is_empty()


func _in_road(p: Vector3) -> bool:
	var r: Dictionary = city.on_road(p)
	if r.is_empty() or float(r["off"]) > IN_ROAD:
		return false
	var flat := Vector2(p.x, p.z)
	for j in r["ends"]:
		if flat.distance_to(city.corner_flat(j)) < JUNCTION_ROOM:
			return false
	return absf(float(r["point"].y) - p.y) < 3.0          # (a bridge over the road, or a road over you, is not in it)


func _clear(a: Vector3, b: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 0.6, b + Vector3.UP * 0.3, WALL_MASK)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)


func _on_foot() -> Array:
	return get_tree().get_nodes_in_group("npcs").filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())


## Whether `n` stands on purpose with their party (item 533): talking as its leader, or within 1.6 m of a
## leader who is stood talking, sat down or at an errand's end. Not one held up while the leader walks.
func _stands_with_party(n: Node) -> bool:
	if str(n.get("party")) == "":
		return false
	if float(n.get("talking")) > 0.0:
		return true
	var lead = n.get("party_leader")
	if lead == null or not is_instance_valid(lead) or n.global_position.distance_to(lead.global_position) > 1.6:
		return false
	return float(lead.talking) > 0.0 or bool(lead.arrived) or bool(lead.get("sitting")) or lead.scared > 0.0 or lead.knocked > 0.0 or lead.angry > 0.0


## Whether `n` is on a street errand's wait step (core/street_errand.gd: {"wait": [a, b]}), stood on purpose.
func _errand_wait(n: Node) -> bool:
	var e = n.get("errand")
	if not (e is Dictionary) or (e as Dictionary).is_empty():
		return false
	var i := int(e.get("i", -1))
	var steps: Array = e.get("steps", [])
	return i >= 0 and i < steps.size() and (steps[i] as Dictionary).has("wait")


## Where a walker counted stuck stands and what they were doing (item 343: the kerb wait).
func _why_stuck(n: Node) -> String:
	var p: Vector3 = n.global_position
	var r: Dictionary = city.on_road(p)
	var s := "%s at %.0f,%.0f (%.1f m from the road's middle)" % [n.name, p.x, p.z, float(r.get("off", -1.0))]
	var path: Array = Array(n.get("path")) if n.get("path") != null else []
	var i: int = int(n.get("path_i")) if n.get("path_i") != null else 0
	s += ", %s, point %d of %d" % ["on an errand" if n.get("one_way") else "round their block", i, path.size()]
	if i < path.size():
		s += ", %.1f m from it" % Vector2(p.x - path[i].x, p.z - path[i].z).length()
	if n.get("crossings") != null and (n.crossings as PackedInt32Array).has(i):
		s += ", at a crossing: waited %.1f s, %s" % [float(n.get("kerb_waited")), str(n.get("kerb_for"))]
	s += ", speed %.1f m/s, sitting %s, watching %.1f s, breaking '%s', back to %s, stopped %.1f s, reaction '%s'" % [Vector2(n.linear_velocity.x, n.linear_velocity.z).length(), str(n.get("sitting")),
		float(n.get("watching")), str(n.get("breaking")), str(n.get("_back_to")), float(n.get("_stop_left")), str(n.get("reaction"))]
	var vel := Vector3(n.linear_velocity.x, 0, n.linear_velocity.z)
	if vel.length() > 0.3:
		var q := PhysicsRayQueryParameters3D.create(p, p + vel.normalized() * 1.2, 0xFFFFFFFF, [n.get_rid()])
		var hit: Dictionary = n.get_world_3d().direct_space_state.intersect_ray(q)
		s += ", ahead: %s" % ("nothing within 1.2 m" if hit.is_empty() else "%s %s (shape %s, at %s, %s) at %.1f m" % [hit.collider.get_class(), hit.collider.get_path(), _shape_name(hit), str(hit.position), str(hit.collider.global_transform.origin), p.distance_to(hit.position)])
	var pl = n.get("party_leader")
	if str(n.get("party")) != "":
		s += ", party '%s' slot %d talking %.1f" % [str(n.get("party")), int(n.get("party_slot")), float(n.get("talking"))]
		if pl != null and is_instance_valid(pl):
			s += ", leader %s %.1f m away, speed %.1f, talking %.1f, arrived %s, sitting %s, scared %.1f" % [pl.name, n.global_position.distance_to(pl.global_position), Vector2(pl.linear_velocity.x, pl.linear_velocity.z).length(), float(pl.talking), str(pl.arrived), str(pl.get("sitting")), float(pl.scared)]
		else:
			s += ", leader of it (or none)"
	var e = n.get("errand")
	if e is Dictionary and not (e as Dictionary).is_empty():
		s += ", street errand '%s' step %d" % [str(e.get("name", "")), int(e.get("i", -1))]
	return s


## The name of the shape a ray hit (and its parent), to say what blocks a walker.
func _shape_name(hit: Dictionary) -> String:
	var body = hit.collider
	if body is CollisionObject3D:
		var owner_id: int = body.shape_find_owner(int(hit.shape))
		var node = body.shape_owner_get_owner(owner_id)
		if node != null:
			var sh = node.shape if node is CollisionShape3D else null
			return "%s/%s %s at %s" % [node.get_parent().name if node.get_parent() != null else "", node.name, str(sh.size) if sh is BoxShape3D else str(sh), str(node.global_position)]
	return "?"


func _names(d: Dictionary) -> String:
	var out: Array = []
	for n in d:
		if is_instance_valid(n) and out.size() < 4:
			var r: Dictionary = city.on_road(n.global_position)
			out.append("%s at %.0f,%.0f (%.1f m from the road's middle, %.1f m off their pavement, scared %.1f)" % [n.name, n.global_position.x, n.global_position.z, float(r.get("off", -1.0)), _off_loop(n) if n.get("path") != null and n.path.size() > 1 else -1.0, n.scared])
	return ", ".join(out) if not out.is_empty() else "-"


func _fill(want: int, most: float) -> void:
	var waited := 0.0
	while waited < most and ambient.walkers.size() < want:
		await _wait(1.0)
		waited += 1.0
	await _wait(2.0)


# --- the population, in steps ---

func _crowd() -> void:
	var me: Node3D = main.local_player()
	var peer: ENetMultiplayerPeer = multiplayer.multiplayer_peer as ENetMultiplayerPeer
	# P25 (Iteration 294): the steps go past the rule's top, the player stands in the busiest
	# square, the processor's cost is measured as well as the frame, and the run ends with a
	# verdict on the rule's top: CROWD_CAP: PASS when the top holds the budget (CAP_*).
	#   --crowd-steps=60,300,600   the steps (the default is CROWD_STEPS_PAST; =top: the rule's top alone, the sweep's)
	#   --crowd-top=N              judge N as though it were the rule's top (to show the check can fail)
	var steps: Array = CROWD_STEPS_PAST.duplicate()
	var rule_top := int(Mods.rules["base:pedestrians"].get("max", 300))
	var top := rule_top
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--crowd-steps="):
			steps = [] if arg.get_slice("=", 1) == "top" else Array(arg.get_slice("=", 1).split(",")).map(func(x): return int(x))
		elif arg.begins_with("--crowd-top="):
			top = int(arg.get_slice("=", 1))
	if not steps.has(top):
		steps.append(top)
		steps.sort()
	# Wait for the guest, if one was started beside this.
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 40.0:
		await _wait(1.0)
		waited += 1.0
	print("WALK crowd: %d guest(s); the rule's top %d, judged at %d; steps %s" % [multiplayer.get_peers().size(), rule_top, top, steps])
	Rules.set_value("base:traffic", 10)
	var placed := false
	var clock: Node = FrameMarks.new()
	add_child(clock)
	var results := {}
	for want in steps:
		if want <= rule_top:
			Rules.set_value("base:pedestrians", want)
		else:                                          # (past the rule's own top: set straight in, for the measure only)
			Rules.values["base:pedestrians"] = want
		await _fill(want, 30.0 + want / 8.0)
		if not placed:
			# The busiest square: the one where most people on foot are, once the first step has filled.
			var in_cell := {}
			for w in ambient.walkers:
				if is_instance_valid(w["node"]):
					var k: Vector2i = city.cell_of(w["node"].global_position)
					if not in_cell.has(k):
						in_cell[k] = []
					in_cell[k].append(w["node"])
			var best := Vector2i(1 << 20, 0)
			for k in in_cell:
				if not in_cell.has(best) or in_cell[k].size() > in_cell[best].size():
					best = k
			if in_cell.has(best):
				me.global_position = in_cell[best][0].global_position + Vector3(1.5, 0.3, 0)
				city.refresh()
				print("WALK crowd: the player stands in the busiest square %s (%d of %d on foot there)" % [best, in_cell[best].size(), ambient.walkers.size()])
			placed = true
			await _fill(want, 20.0)
		await _wait(3.0)
		if peer != null and peer.host != null:
			peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		# The processor's cost, frame by frame, from tools/frame_marks.gd (the engine's own
		# Performance.TIME_PROCESS and TIME_PHYSICS_PROCESS are each the worst of the last second,
		# so a mean of them is not a mean). A frame at 60 a second is one turn of the scripts and
		# one physics step: its cost is the scripts' turn of a frame plus the physics of a step
		# (the scripts' and the engine's). A headless run goes faster than 60, with a physics step
		# in some frames and none in others, so the two are measured apart and added.
		var frames: Array = []
		var scripts := 0.0
		var physics := 0.0
		var steps_seen := 0
		var counted := 0
		var cpu: Array = []                            # frames with exactly one physics step: scripts + physics, ms
		var seen: Dictionary = clock.frames[-1] if not clock.frames.is_empty() else {}
		var began := Time.get_ticks_msec()
		var last := Time.get_ticks_usec()
		while Time.get_ticks_msec() - began < 8000:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			frames.append((now - last) / 1000.0)
			last = now
			if clock.frames.is_empty() or is_same(clock.frames[-1], seen):
				continue
			var f: Dictionary = clock.frames[-1]
			seen = f
			counted += 1
			var ph: float = f["physics_scripts"] + f["physics_engine"]
			scripts += f["scripts"]
			physics += ph
			steps_seen += int(f["steps"])
			if int(f["steps"]) == 1:
				cpu.append(f["scripts"] + ph)
		var secs := (Time.get_ticks_msec() - began) / 1000.0
		var sent := 0
		if peer != null and peer.host != null:
			sent = peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		frames.sort()
		cpu.sort()
		var mean := 0.0
		for fr in frames:
			mean += fr
		mean /= maxf(1.0, frames.size())
		var process := scripts / maxf(1.0, counted)
		var physics_step := physics / maxf(1.0, steps_seen)
		var cpu_mean := process + physics_step
		var worst: float = frames[int(frames.size() * 0.99)]
		var cpu_worst: float = cpu[int(cpu.size() * 0.99)] if not cpu.is_empty() else INF
		var bodies := 0                                # (the engine's own count of awake bodies reads 0 with Jolt: they are counted here)
		for e in main.entities.get_children():
			if e is RigidBody3D and not e.freeze:
				bodies += 1
		var cells := {}
		var near := 0
		for n in ambient.walkers:
			if is_instance_valid(n["node"]):
				cells[city.cell_of(n["node"].global_position)] = true
				if n["node"].global_position.distance_to(me.global_position) < 60.0:
					near += 1
		var guests := maxi(1, multiplayer.get_peers().size())
		var kbs: float = sent / secs / 1024.0 / guests
		var far: int = int(main.far_crowd.stats.get("people", 0)) if main.far_crowd != null else 0
		print("WALK step %d: %d on foot over %d squares (%.1f a square, %d within 60 m of the player), %d far stand-ins drawn; frame %.1f ms mean, %.1f ms worst 1 in 100; the processor %.1f ms a frame mean (scripts %.1f, physics %.1f), %.1f ms worst 1 in 100; %d moving solid bodies in the world (people, cars, loose things); the host sends %.1f kB/s to each guest" % [
			want, ambient.walkers.size(), cells.size(), ambient.walkers.size() / maxf(1.0, cells.size()), near, far, mean, worst, cpu_mean, process, physics_step, cpu_worst, bodies, kbs])
		print("WALKSTEP %d %d %.2f %.2f %.2f %d %.1f %.2f %.2f %d" % [want, ambient.walkers.size(), mean, worst, physics_step, bodies, kbs, cpu_mean, cpu_worst, far])
		results[want] = {"want": want, "spawned": ambient.walkers.size(), "cpu_mean": cpu_mean, "cpu_worst": cpu_worst, "kbs": kbs, "guests": multiplayer.get_peers().size()}
	Rules.set_value("base:pedestrians", int(Mods.rules["base:pedestrians"].get("default", 60)))
	# The cap: the most people whose step held the budget, and the verdict on the rule's top.
	var cap := 0
	for want in steps:
		if _holds(results[want]):
			cap = maxi(cap, want)
	var r: Dictionary = results[top]
	print("WALK crowd: the largest step that held the budget (the processor under %.1f ms a frame mean and %.1f ms worst 1 in 100, a guest under %.0f kB/s, at least %.0f%% of those asked for spawned) was %d" % [CAP_CPU_MEAN, CAP_CPU_WORST, CAP_GUEST_KBS, CAP_SPAWNED * 100.0, cap])
	_say(_holds(r), "the rule's top, %d, holds the budget: %d spawned, the processor %.1f ms mean and %.1f ms worst 1 in 100, %.0f kB/s a guest (%d guest(s))" % [top, r["spawned"], r["cpu_mean"], r["cpu_worst"], r["kbs"], r["guests"]])
	print("CROWD_CAP: %s" % ("PASS" if _holds(r) else "FAIL"))
	# Tell the guest to finish.
	await _wait(2.0)


## One step held the budget: 60 frames a second with room left to draw, a guest's line not
## swamped, and the number asked for actually there.
func _holds(r: Dictionary) -> bool:
	return r["cpu_mean"] <= CAP_CPU_MEAN and r["cpu_worst"] <= CAP_CPU_WORST and (r["guests"] == 0 or r["kbs"] <= CAP_GUEST_KBS) and r["spawned"] >= r["want"] * CAP_SPAWNED


func _guest() -> void:
	var waited := 0.0
	while (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED or main.local_player() == null) and waited < 60.0:
		await _wait(1.0)
		waited += 1.0
	var peer: ENetMultiplayerPeer = multiplayer.multiplayer_peer as ENetMultiplayerPeer
	var began := Time.get_ticks_msec()
	if peer != null and peer.host != null:
		peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	var last := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 600000 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(5.0)
		var now := Time.get_ticks_msec()
		var got := 0
		if peer != null and peer.host != null:
			got = peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
		# Somewhere else than the host: how far each body is from where the host last said.
		var off := 0.0
		var far := 0
		var all := _on_foot()
		for n in all:
			var nb: Node = n.get_node_or_null("NetBody")
			if nb != null:
				var d: float = n.position.distance_to(nb.net_pos)
				off = maxf(off, d)
				if d > 1.0:
					far += 1
		print("WALKGUEST %.0f s: %d on foot here, receiving %.1f kB/s, %d more than 1 m from where the host last put them (most %.2f m), frame %.1f ms" % [
			(now - began) / 1000.0, all.size(), got / ((now - last) / 1000.0) / 1024.0, far, off, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
		last = now
	print("WALKABOUT guest: done")
	get_tree().quit()


# --- small things ---

func _say(ok: bool, what: String) -> void:
	print("WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
	t += seconds
