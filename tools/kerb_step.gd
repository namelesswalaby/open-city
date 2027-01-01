extends Node
## Check: somebody on foot sent across a road at a crossing gets up the far kerb and on to the
## pavement, without stopping at its foot and twitching there (item 388; walaby, 2026-12-09, a
## picture by a house plot near a crossing: "these npcs cant get over the curb and are twtiching out").
##     -- --host --kerbstep                 (no window; about a minute): the town map's crossings near the spawn
##     ... --kerbstep-at=261,-635 --map=base:region --kerbstep-watch     walaby's place (sweep: kerbstep_plot)
##     ... --kerbstep-break                 core/npc.gd as before item 388 (on a crossing the lane guard
##                                          turns them and a car's ask sends them sideways): the watch must FAIL
## With nobody else on foot, no traffic and no police, the crossings of the walkers' own network
## (core/walk_net.gd: joins between two blocks' pavements) nearest the place that go up a kerb (the
## far end RISE_LEAST m or more over the road between) or through a road's driving lanes are walked
## one at a time by a pedestrian put down on the near pavement and given the two points as an
## errand whose stretch is a crossing. Each must:
##   reach the far point within its length over the walking pace times SLACK plus SLACK_SECS s;
##   where there is a kerb, end with their height at least RISE_LEAST over the lowest on the way;
##   never fall back along the way by more than BACK_MOST m from the farthest they had got, nor
##   turn their speed along it round more than FLIPS_MOST times (the twitch at the kerb's foot).
## --kerbstep-watch then lets the town's own walkers and traffic loose there for WATCH s: a walker
## whose speed turned round 3 times or more in 3 s while they went under 1 m is a twitch, printed
## with what was steering them; more than TWITCH_MOST fails (before item 388: 2 to 7 a run).
## Ends KERBSTEP: PASS or FAIL.

const WalkNet := preload("res://core/walk_net.gd")
const Npc := preload("res://core/npc.gd")
const CROSSINGS := 8
const RISE_LEAST := 0.08
const SLACK := 1.6
const SLACK_SECS := 4.0
const BACK_MOST := 0.3
const FLIPS_MOST := 2
const WATCH := 70.0
const TWITCH_MOST := 0
var NEAR := Vector3(38, 0, 38)

var main: Node
var city: Node
var failed := 0
var twitches := 0


func run(m: Node) -> void:
	main = m
	city = main.city
	if "--kerbstep-light" in OS.get_cmdline_user_args():
		NEAR = Vector3(-250, 0, -950)
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--kerbstep-at="):         # (the crossings near another place: --kerbstep-at=261,-635)
			NEAR = Vector3(float(arg.get_slice("=", 1).get_slice(",", 0)), 0, float(arg.get_slice("=", 1).get_slice(",", 1)))
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	me.position = main.ground(NEAR + Vector3.UP) + Vector3.UP
	city.refresh()
	await _wait(3.0)
	for i in 40:                          # (the blocks round the place loaded: a pavement within 60 m of it)
		if city.pavement_loops().any(func(l): return (l as Array).any(func(q): return Vector2(q.x - NEAR.x, q.z - NEAR.z).length() < 60.0)):
			break
		city.refresh()
		await _wait(0.5)
	await _wait(2.0)                      # (and the streets' bodies built)
	var net = WalkNet.new()
	net.build(city, city.pavement_loops())
	if "--kerbstep-light" in OS.get_cmdline_user_args():
		await light_crossing(net)
		return
	var picks: Array = []                 # [distance from the place, a, b, the kerb's height]
	for a in net.points.size():
		for b: int in net.adj[a]:
			if net.loop_of[a] == net.loop_of[b]:
				continue
			var pa: Vector3 = _floor(net.points[a])
			var pb: Vector3 = _floor(net.points[b])
			var mid: Vector3 = _floor(pa.lerp(pb, 0.5))
			var length := Vector2(pb.x - pa.x, pb.z - pa.z).length()
			var kerb := pb.y - mid.y
			var lanes := false               # (any of the way through a road's lanes, a walker's lane offset to either side)
			var side := Vector3(pb.z - pa.z, 0, pa.x - pb.x).normalized()
			for k in int(length):
				for off in [-1.0, 0.0, 1.0]:
					lanes = lanes or (city.lane_guard and city.in_lanes(pa.lerp(pb, (k + 0.5) / length) + side * off + Vector3.UP * 0.1))
			if length < 6.0 or length > 26.0 or kerb > 0.4 or (kerb < RISE_LEAST and not lanes):
				continue                  # (a crossing up a kerb, or across a road's driving lanes)
			picks.append([Vector2(pa.x - NEAR.x, pa.z - NEAR.z).length(), pa, pb, kerb])
	picks.sort_custom(func(x, y): return x[0] < y[0])
	var done := 0
	var used: Array = []
	for p in picks:
		if done >= CROSSINGS:
			break
		if used.any(func(u): return (u[0] as Vector3).distance_to(p[1]) < 3.0 and (u[1] as Vector3).distance_to(p[2]) < 3.0 or (u[0] as Vector3).distance_to(p[2]) < 3.0 and (u[1] as Vector3).distance_to(p[1]) < 3.0):
			continue                      # (each crossing once, not both ways)
		used.append([p[1], p[2]])
		await _cross(p[1], p[2], p[3])
		done += 1
	if OS.get_cmdline_user_args().has("--kerbstep-watch"):
		await _watch()
		print("KERB %s %d twitches seen among the walkers in %.0f s" % ["ok" if twitches <= TWITCH_MOST else "FAIL", twitches, WATCH])
		if twitches > TWITCH_MOST:
			failed += 1
	if done == 0:
		var seen: Array = []
		for a in net.points.size():
			for b: int in net.adj[a]:
				var mm: Vector3 = _floor(net.points[a].lerp(net.points[b], 0.5)) + Vector3.UP * 0.1
				if net.loop_of[a] != net.loop_of[b] and seen.size() < 10 and Vector2(mm.x - NEAR.x, mm.z - NEAR.z).length() < 120.0:
					seen.append("(%.0f,%.0f)>(%.0f,%.0f) lanes %s nofoot %s" % [net.points[a].x, net.points[a].z, net.points[b].x, net.points[b].z, city.in_lanes(mm), city.no_foot(mm) if city.has_method("no_foot") else "?"])
		print("KERB joins near, guard %s: %s" % [city.lane_guard, seen])
		print("KERB FAIL no crossing up a kerb or across lanes found near (%.0f, %.0f) (%d points looked at)" % [NEAR.x, NEAR.z, net.points.size()])
		failed += 1
	print("KERBSTEP: %s" % ("PASS" if failed == 0 else "FAIL (%d of %d)" % [failed, maxi(done, 1)]))
	get_tree().quit()


## The slowest of the same 401 people, on a real crossing. The city's clock runs on its own.
func light_crossing(net) -> void:
	var def: Dictionary = Mods.data("npcs")["base:pedestrian"].duplicate()
	def["id"] = "base:pedestrian"
	var slow := INF
	var pick := -1
	for n in 401:
		var person := Npc.new()
		person.setup(def, {"pick": n, "body_later": true})
		if person.walk_speed < slow:
			slow = person.walk_speed
			pick = n
		person.free()
	var best := INF
	var a := Vector3.ZERO
	var b := Vector3.ZERO
	var arm := Vector2i.ZERO
	var junction := Vector2i.ZERO
	for i in net.points.size():
		for j: int in net.adj[i]:
			if net.loop_of[i] == net.loop_of[j]:
				continue
			var start: Vector3 = net.points[i]
			var end: Vector3 = net.points[j]
			var length := Vector2(end.x - start.x, end.z - start.z).length()
			if absf(length - 18.0) > 0.05:
				continue
			var mid := (start + end) * 0.5
			var road: Dictionary = city.on_road(mid)
			if road.is_empty() or minf(road.t, 1.0 - road.t) * road.length > city.STOP_LINE_AT:
				continue
			var k := 0 if road.t < 0.5 else 1
			if not city.signals.has(road.ends[k]) or mid.distance_to(NEAR) >= best:
				continue
			best = mid.distance_to(NEAR)
			a = _floor(start)
			b = _floor(end)
			arm = road.ends[1 - k]
			junction = road.ends[k]
	if best == INF:
		print("HURRY: FAIL no 18 m crossing under a light")
		get_tree().quit(1)
		return
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "pick": pick, "xform": Transform3D(Basis(), a + Vector3.UP * 0.9),
		"path": [a, b, b + (b - a).cross(Vector3.UP).normalized() * 4.0], "transient": true, "armed": false, "fighter": false, "sits": 0.0})
	who._mood_look = 1.0e9
	who.minds_rain = false
	who.one_way = true
	who.crossings = PackedInt32Array([0])
	var phase: int = city.signal_phase(arm, junction)
	var turns := 3 if city.signal_ways.has(junction) else 2
	var allowed := (phase + 1) % turns * 3
	var elapsed := 0.0
	var began := false
	var peak := 0.0
	var cleared := -1.0
	var resumed := false
	var in_road := false
	var along := (b - a) * Vector3(1, 0, 1)
	var dir := along.normalized()
	var waited := 0.0
	while waited < 110.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		waited += dt
		var tick: int = city.signal_step % (turns * 3)
		if not began and tick == allowed and city._signal_time < 0.05:
			began = true
		if not began:
			continue
		elapsed += dt
		var progress := (who.global_position - a).dot(dir)
		var speed: float = (who.linear_velocity * Vector3(1, 0, 1)).length()
		peak = maxf(peak, speed)
		if progress >= along.length() - 0.7 and cleared < 0.0:
			cleared = elapsed
		if cleared >= 0.0 and who.path_i == 2 and absf(speed - slow) < 0.05:
			resumed = true
		if tick == phase * 3:
			in_road = progress > 0.7 and progress < along.length() - 0.7
			break
	var ok: bool = began and waited < 110.0 and cleared > 0.0 and cleared <= city.signal_times()[0] and peak <= 1.9 and resumed and not in_road
	print("HURRY: %s pick %d pace %.3f crossing %.1f m at %s peak %.3f cleared %.2f s resumed %s in road at green %s" % [
		"PASS" if ok else "FAIL", pick, slow, along.length(), junction, peak, cleared, resumed, in_road])
	get_tree().quit(0 if ok else 1)


func _cross(a: Vector3, b: Vector3, kerb: float) -> void:
	var start := a + Vector3.UP * 0.9
	var who: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), start), "path": [a, b], "transient": true, "armed": false, "fighter": false, "sits": 0.0, "manner": ""})
	if who == null:
		print("KERB FAIL no pedestrian could be put down at %s" % str(a))
		failed += 1
		return
	who.set("_mood_look", 1.0e9)          # (no bad day mid-crossing)
	who.set("minds_rain", false)
	who.one_way = true
	who.crossings = PackedInt32Array([0])     # (the stretch to b crosses a road, as an errand's route says: ambient.gd _send_on)
	who.path_i = 1
	who.arrived = false
	var along := Vector3(b.x - a.x, 0, b.z - a.z)
	var length := along.length()
	along /= length
	var limit := length / maxf(float(who.walk_speed), 0.5) * SLACK + SLACK_SECS
	var t := 0.0
	var far := -INF
	var back := 0.0
	var low := INF
	var flips := 0
	var last_sign := 0
	var up_at := 0.0
	while t < limit and is_instance_valid(who) and not who.arrived:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t < 0.6:
			continue                       # (put down: let them settle on their feet)
		var p: Vector3 = who.global_position
		var s := (p - a).dot(along)
		far = maxf(far, s)
		back = maxf(back, far - s)
		low = minf(low, p.y)
		var v: float = (who.linear_velocity as Vector3).dot(along)
		var sg := 0 if absf(v) < 0.3 else (1 if v > 0.0 else -1)
		if sg != 0 and last_sign != 0 and sg != last_sign:
			flips += 1
		if sg != 0:
			last_sign = sg
	var reached: bool = is_instance_valid(who) and who.arrived
	var end_y: float = who.global_position.y if is_instance_valid(who) else 0.0
	var rise := end_y - low
	var ok := reached and (rise >= RISE_LEAST or kerb < RISE_LEAST) and back <= BACK_MOST and flips <= FLIPS_MOST
	var at: Vector3 = who.global_position if is_instance_valid(who) else Vector3.ZERO
	print("KERB %s from (%.0f, %.0f) to (%.0f, %.0f), %.1f m, kerb %.2f m: %s in %.1f s (limit %.1f), rose %.2f m, fell back %.2f m, turned %d times; at (%.1f, %.2f, %.1f), %.1f m short" % [
		"ok" if ok else "FAIL", a.x, a.z, b.x, b.z, length, kerb, "reached" if reached else "not reached", t, limit, rise, back, flips, at.x, at.y, at.z, Vector2(b.x - at.x, b.z - at.z).length()])
	if not ok:
		failed += 1
	if is_instance_valid(who):
		who.queue_free()
	await _wait(0.3)


## What is underfoot at `p` (the kerbs and pavements are bodies of their own, not the ground's heights).
func _floor(p: Vector3) -> Vector3:
	var g: float = main.ground(Vector3(p.x, 0.0, p.z)).y             # (a loop's points may be at 0; and the ground's heights are not always where its body is)
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, g + 20.0, p.z), Vector3(p.x, g - 20.0, p.z), 1)
	q.exclude = [main.local_player().get_rid()]
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"] if not hit.is_empty() else main.ground(p)


## Development: the town's own walkers let loose round the place for a minute; anybody whose speed
## turns round again and again while they get nowhere is reported, with what is just ahead of them.
func _watch() -> void:
	Rules.set_value("base:pedestrians", 40)
	Rules.set_value("base:traffic", 12)
	var tracks := {}                      # body -> [[t, pos, vel]]
	var told := {}
	var t := 0.0
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	while t < WATCH:
		await _wait(0.1)
		t += 0.1
		for n in get_tree().get_nodes_in_group("npcs"):
			if not (n is RigidBody3D) or n.get("dead") or n.get("knocked") > 0.0:
				continue
			var tr: Array = tracks.get(n, [])
			tr.append([t, n.global_position, n.linear_velocity, int(n.get("kept_off")), int(n.get("lane_turns"))])
			if tr.size() > 30:
				tr.pop_front()
			tracks[n] = tr
			if tr.size() < 30 or told.get(n, -99.0) > t - 5.0:
				continue
			var flips := 0
			for i in range(1, tr.size()):
				var a: Vector3 = tr[i - 1][2]
				var b: Vector3 = tr[i][2]
				if Vector2(a.x, a.z).length() > 0.3 and Vector2(b.x, b.z).length() > 0.3 and Vector2(a.x, a.z).dot(Vector2(b.x, b.z)) < 0.0:
					flips += 1
			var moved := Vector2(tr[-1][1].x - tr[0][1].x, tr[-1][1].z - tr[0][1].z).length()
			if flips >= 3 and moved < 1.0:
				told[n] = t
				var p: Vector3 = n.global_position
				var goal = n.path[n.path_i] if n.get("path") is Array and not (n.path as Array).is_empty() else p
				var dir := Vector3(goal.x - p.x, 0, goal.z - p.z).normalized()
				var ahead := []
				for h in [-0.8, -0.7, -0.6, -0.4, 0.0]:
					var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * h, p + Vector3.UP * h + dir * 1.0, 0xFFFFFFFF)
					q.exclude = [n.get_rid()]
					var hit: Dictionary = space.intersect_ray(q)
					ahead.append("%.1f:%s" % [h, "-" if hit.is_empty() else "%s %.2f m n%s" % [hit["collider"].name, (hit["position"] - p).length(), str(hit["normal"].snapped(Vector3.ONE * 0.01))]])
				twitches += 1
				var why := "aside %.1f, kept off %d, lane turns %d, at kerb %s, scared %.1f, watching %.1f, breaking '%s', back_to %s" % [float(n.get("_aside_left")), int(n.get("kept_off")) - int(tr[0][3]), int(n.get("lane_turns")) - int(tr[0][4]), n.call("at_kerb"), float(n.get("scared")), float(n.get("watching")), str(n.get("breaking")), str(n.get("_back_to"))]
				print("KERB twitch %s at (%.1f, %.2f, %.1f), %d turns, %.2f m in 3 s, to (%.1f, %.1f) %.1f m off, stuck %.1f, crossings %s, on one %s: %s" % [n.name, p.x, p.y, p.z, flips, moved, goal.x, goal.z, Vector2(goal.x - p.x, goal.z - p.z).length(), float(n.get("_stuck")), str(n.get("crossings")), n.call("on_crossing") if n.has_method("on_crossing") else "?", " | ".join(ahead)])
				print("KERB   why: ", why, "; seat '%s' going %.1f sit_rest %.1f path_i %d of %d, errand %s, role %s, id %s" % [str(n.get("seat")), float(n.get("_sit_going")), float(n.get("_sit_rest")), int(n.get("path_i")), (n.path as Array).size(), str(n.get("errand")), str(n.get_meta("role", "")), str(n.get_meta("keeper", "")) + " " + str(n.get("id"))])


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout
