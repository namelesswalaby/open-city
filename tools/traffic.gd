extends Node
## Development tool: watch the traffic.
##     -- --host --traffic            (add --for=150 seconds, --cars=14, --at=x,z to stand somewhere else,
##                                     --lights to stand at the nearest junction with traffic lights)
## The host's player stands on a street corner with the traffic rule turned up, and every
## traffic car is watched for a while:
##   - how fast each one cruises, as a share of its road's speed, by kind of driver;
##   - what happened at stop lines: how many cars stood, how many rolled through, how many
##     gave up waiting and went, and how far past a line the worst of them stopped;
##   - what happened at give-way lines (side streets meeting a main road), and how fast
##     cars with the right of way went straight through junctions;
##   - whether two cars were ever moving through one stop-line junction at once;
##   - at traffic lights: what was showing as each car crossed the line, how many stood
##     at red and for how long, and whether cars from both roads were ever moving through
##     the junction together; and what cars turning across oncoming traffic did;
##   - crashes: traffic into traffic, and traffic into anything else;
##   - cars that had to back up and go round something, and cars that were given up on.
## With a window it saves a picture from above the nearest junction every twenty seconds
## (.test/traffic/). Ends with TRAFFIC: PASS or FAIL.

var main: Node
var city: Node
var ambient: Node
var failed := 0
var watching := false
var seen: Dictionary = {}          # car (instance id) -> {"driver", "kind", "share", "top", "road"}
var births: Array = []           # each car that appeared while watching: {away, in_sight, up, speed}
var together: Array = []           # [seconds, junction] each time two cars were moving through one junction
var hits_traffic: Array = []       # traffic into traffic: [seconds, where, speed]
var hits_other: Array = []         # traffic into anything else
var clock := 0.0
var _together_at: Dictionary = {}  # junction -> when it was last counted
var both_ways: Array = []          # [seconds, junction] each time cars from both roads were moving through one junction with lights
var _both_at: Dictionary = {}


func run(m: Node) -> void:
	main = m
	city = main.city
	var at := Vector2(38, 38)
	var length := 150.0
	var want := 14
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--at="):
			var xz := arg.trim_prefix("--at=").split(",")
			at = Vector2(float(xz[0]), float(xz[1]))
		elif arg.begins_with("--for="):
			length = float(arg.trim_prefix("--for="))
		elif arg.begins_with("--cars="):
			want = int(arg.trim_prefix("--cars="))
	if OS.get_cmdline_user_args().has("--lights") and not city.signals.is_empty():
		var best := INF
		var here := at
		for j: Vector2i in city.signals:
			var mid2: Vector3 = city.corner_pos(j)
			if Vector2(mid2.x, mid2.z).distance_to(here) < best:
				best = Vector2(mid2.x, mid2.z).distance_to(here)
				at = Vector2(mid2.x - 12.0, mid2.z - 12.0)       # on the corner pavement
	print("TRAFFIC junctions with lights: %s" % [city.signals.keys()])
	var windowed := DisplayServer.get_name() != "headless"
	var dir := ""
	if windowed:
		get_window().size = Vector2i(1280, 720)
		dir = ProjectSettings.globalize_path("res://.test/traffic")
		DirAccess.make_dir_recursive_absolute(dir)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 13.0)
	await get_tree().create_timer(1.5).timeout
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x, 1.0, at.y))
	city.refresh()
	ambient = Hooks.get_node("base_ambient")
	Rules.set_value("base:traffic", want)
	Hooks.on("vehicle_crashed", _crashed)
	# A camera above the nearest junction.
	var junction := Vector2i(roundi(at.x / city.cell_size + 0.5), roundi(at.y / city.cell_size + 0.5))
	var mid: Vector3 = city.corner_pos(junction)
	if windowed:
		var eye := Camera3D.new()
		main.add_child(eye)
		eye.far = 600.0
		eye.fov = 60.0
		eye.look_at_from_position(mid + Vector3(10, 42, 26), mid, Vector3.UP)
		eye.current = true
	await get_tree().create_timer(8.0).timeout          # let the streets fill
	watching = true
	if windowed and city.signals.has(junction):
		_close_ups(junction, dir)                       # (runs alongside the watching)
	var shots := 0
	while clock < length:
		await get_tree().create_timer(1.0).timeout
		if windowed and clock >= shots * 20.0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(dir.path_join("traffic_%02d.png" % shots))
			shots += 1
	watching = false

	# --- what was seen ---
	var by_driver: Dictionary = {}       # driver -> [count, least share, most share]
	var least := INF
	var most := 0.0
	var cruised := 0
	for id in seen:
		var s: Dictionary = seen[id]
		if s["share"] <= 0.0:
			continue
		cruised += 1
		least = minf(least, s["share"])
		most = maxf(most, s["share"])
		var d: Array = by_driver.get(s["driver"], [0, INF, 0.0])
		by_driver[s["driver"]] = [d[0] + 1, minf(d[1], s["share"]), maxf(d[2], s["share"])]
	var st: Dictionary = ambient.stats
	print("TRAFFIC watched %d cars for %.0f s at (%.0f, %.0f); %d got up to speed on a clear road" % [seen.size(), length, at.x, at.y, cruised])
	for driver in by_driver:
		print("TRAFFIC   %-14s %2d cars, cruising at %.2f to %.2f of the road's speed" % [driver, by_driver[driver][0], by_driver[driver][1], by_driver[driver][2]])
	var tops: Dictionary = {}            # road speed -> fastest seen on it
	for id in seen:
		var road: float = seen[id]["road"]
		if road > 0.0:
			tops[road] = maxf(float(tops.get(road, 0.0)), seen[id]["top"])
	for road in tops:
		print("TRAFFIC   on roads of %.0f m/s the fastest car did %.1f m/s" % [road, tops[road]])
	print("TRAFFIC stop lines: %d cars stood, %d rolled through, %d went without their turn, %d drivers who should stand did not; furthest past a line: %.2f m" % [
		st["stops"], st["rolled"], st["went_anyway"], st["ran_line"], maxf(0.0, st["past_line"])])
	if st.get("past_who", "") != "":
		print("TRAFFIC   the one furthest past a stop or give-way line: %s" % st["past_who"])
	var through_share: float = st["through_share"] / maxf(1.0, st["through"])
	print("TRAFFIC give-way lines: %d cars crossed one, %d of them had to stand first" % [st["gave_way"], st["gave_way_stood"]])
	print("TRAFFIC right of way: %d times a car went straight through a junction without having to slow, at %.2f of its cruising speed on average; the slowest did %.1f m/s" % [
		st["through"], through_share, st["through_slowest"] if st["through"] > 0 else 0.0])
	print("TRAFFIC two cars moving through one stop-line junction: %d times %s" % [together.size(), str(together.slice(0, 6)) if not together.is_empty() else ""])
	print("TRAFFIC lights: cars crossed the line on green %d times, on amber %d, on red %d; %d stood at red, %.1f s on average, %.1f s at most; furthest past the line: %.2f m; cars from both roads moving through together: %d times %s" % [
		st["lights_green"], st["lights_amber"], st["lights_red"], st["red_stops"], st["red_wait"] / maxf(1.0, st["red_stops"]), st["red_longest"], maxf(0.0, st["red_past"]),
		both_ways.size(), str(both_ways.slice(0, 6)) if not both_ways.is_empty() else ""])
	print("TRAFFIC   at red they first stood %.2f m short of the line on average; the most a car moved between first standing and its green: %.2f m (%s)" % [
		float(st.get("red_short_sum", 0.0)) / maxf(1.0, st["red_stops"]), st.get("red_crept", 0.0), st.get("red_crept_who", "nobody moved")])
	if st.get("red_worst", "") != "":
		print("TRAFFIC   the one furthest past the line: %s" % st["red_worst"])
	if not st.get("red_runs", []).is_empty():
		print("TRAFFIC   crossed on red: %s" % [st["red_runs"]])
	print("TRAFFIC turning across oncoming traffic: %d turns, %d waited for something, %d ran out of patience and went" % [st["across"], st["across_waited"], st["across_went_anyway"]])
	print("TRAFFIC crashes: traffic into traffic %d %s; traffic into anything else %d %s" % [
		hits_traffic.size(), str(hits_traffic.slice(0, 6)) if not hits_traffic.is_empty() else "", hits_other.size(), str(hits_other.slice(0, 6)) if not hits_other.is_empty() else ""])
	print("TRAFFIC backed up and went round %d times; given up on %d; drivers sent out: %s; kinds: %s; in a company's livery: %d" % [st["went_round"], st["gave_up"], st["drivers"], st.get("car_kinds", {}), int(st.get("liveried", 0))])
	print("TRAFFIC went round a wreck or a car left standing %d times (waited for the way to clear %d)" % [int(st.get("wreck_round", 0)), int(st.get("wreck_waited", 0))])
	var crossings: int = st["stops"] + st["rolled"]
	_say(seen.size() >= 6, "there is traffic to watch (%d cars)" % seen.size())
	var shown: Array = births.filter(func(b): return b["in_sight"])
	var nearest_shown: float = shown.map(func(b): return b["away"]).min() if not shown.is_empty() else INF
	var highest: float = births.map(func(b): return b["up"]).max() if not births.is_empty() else INF
	var slowest: float = births.map(func(b): return b["speed"]).min() if not births.is_empty() else 0.0
	_say(births.size() >= 6 and nearest_shown >= 100.0, "no car appears where the watcher is looking nearer than 100 m: of %d that appeared, %d were in sight, the nearest of those %.0f m off; the nearest out of sight %.0f m (%d places in plain view were passed over)" % [
		births.size(), shown.size(), nearest_shown, births.filter(func(b): return not b["in_sight"]).map(func(b): return b["away"]).min() if births.size() > shown.size() else INF, int(st.get("cars_not_shown", 0))])
	_say(births.size() >= 6 and highest <= 0.3 and highest >= -0.15 and slowest >= 3.0, "a new car is on the road and under way, not let down from the air: the highest %.2f m above the ground at first sight, the slowest doing %.1f m/s" % [highest, slowest])
	# What kinds of junction are near enough to have been used?
	var kinds := {"stop": 0, "give_way": 0, "light": 0, "": 0}
	for seg in city.road_segments_near([Vector3(at.x, 0, at.y)], 250.0):
		kinds[city.line_at(seg[0], seg[1])] += 1
		kinds[city.line_at(seg[1], seg[0])] += 1
	print("TRAFFIC lanes arriving at junctions within 250 m: %d with a stop line, %d with a give-way line, %d at traffic lights, %d with none" % [kinds["stop"], kinds["give_way"], kinds["light"], kinds[""]])
	if kinds["light"] >= 3:
		var crossed: int = st["lights_green"] + st["lights_amber"] + st["lights_red"]
		# (Enough to judge by. Over sixteen runs of 150 s, 9 to 19 cars crossed and 4 to 10 stood.)
		_say(crossed >= 6 and st["red_stops"] >= 3, "cars use the traffic lights (%d crossed a line, %d stood at red)" % [crossed, st["red_stops"]])
		_say(st["lights_red"] == 0, "nobody crosses the line on red (%d did)" % st["lights_red"])
		_say(st["red_past"] <= 1.0, "they stop at the line (worst %.2f m past it)" % maxf(0.0, st["red_past"]))
		_say(st["red_longest"] <= city.signal_times()[0] + city.signal_times()[1] + city.signal_times()[2] * 2.0 + 3.0, "nobody stands at a light for longer than a red lasts (%.1f s at most)" % st["red_longest"])
		_say(both_ways.size() <= 1, "the two roads do not move through the junction together (%d times)" % both_ways.size())
	if kinds["give_way"] >= 4:
		_say(st["gave_way"] >= 4, "cars use the give-way lines (%d crossings, %d after standing)" % [st["gave_way"], st["gave_way_stood"]])
		_say(st["through"] >= 6 and through_share >= 0.8, "cars with the right of way keep their speed straight through a junction (%d times, %.2f of cruising speed)" % [st["through"], through_share])
	if kinds["stop"] >= 4:
		_say(crossings >= 10, "cars use the stop lines (%d crossings)" % crossings)
		_say(st["ran_line"] == 0, "a driver who stops, stops")
		_say(st["past_line"] <= 1.0, "they stop at the line (worst %.2f m past it)" % maxf(0.0, st["past_line"]))
		_say(st["went_anyway"] <= maxi(1, crossings / 10), "they take turns (%d of %d went without theirs)" % [st["went_anyway"], crossings])
		_say(together.is_empty(), "one car at a time moves through a junction")
	_say(cruised >= 4 and most >= least * 1.2, "drivers differ (cruising from %.2f to %.2f of the road's speed)" % [least if least < INF else 0.0, most])
	_say(hits_traffic.size() <= 1, "traffic does not run into traffic (%d crashes)" % hits_traffic.size())
	_say(st["gave_up"] <= 1, "nobody is stuck for good (%d given up on)" % st["gave_up"])
	var ear: Dictionary = main.car_sound.stats
	print("TRAFFIC by ear: engines started %d times, tyres heard %d times, horns %d, crashes %d; drivers sounded their horns %d times" % [ear["starts"], ear["skids"], ear["horns"], ear["crashes"], Hooks.get_node("base_ambient").stats["honks"]])
	print("TRAFFIC: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _physics_process(delta: float) -> void:
	if not watching:
		return
	clock += delta
	var inside: Dictionary = {}          # junction -> traffic cars moving in it
	for c in ambient.cars:
		var v = c["node"]
		if not is_instance_valid(v):
			continue
		var id: int = v.get_instance_id()
		if not seen.has(id):
			seen[id] = {"driver": c["driver"], "kind": v.def_id, "share": 0.0, "top": 0.0, "road": 0.0}
			# Where it appeared, as the watcher would have seen it: worked out here, not taken from the game's word.
			if Time.get_ticks_msec() - int(c.get("born", 0)) < 150:
				var me: Node3D = main.local_player()
				var eye: Vector3 = me.global_position + Vector3.UP * 1.6
				var to: Vector3 = c["from"] + Vector3.UP * 1.0 - eye
				var flat := Vector3(to.x, 0.0, to.z)
				var facing: Vector3 = -me.global_basis.z
				facing.y = 0.0
				var q := PhysicsRayQueryParameters3D.create(eye, eye + to)
				q.exclude = [me.get_rid()]
				var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
				var in_sight: bool = rad_to_deg(facing.angle_to(flat)) <= 65.0 and (hit.is_empty() or not (hit.collider is StaticBody3D))
				births.append({"away": flat.length(), "in_sight": in_sight, "up": v.global_position.y - city.ground(v.global_position * Vector3(1, 0, 1)).y, "speed": v.linear_velocity.length()})
		var speed: float = v.linear_velocity.length()
		var from: Vector3 = city.corner_pos(c["a"])
		var to: Vector3 = city.corner_pos(c["b"])
		var along: float = Vector2(v.global_position.x - from.x, v.global_position.z - from.z).length()
		var left: float = Vector2(v.global_position.x - to.x, v.global_position.z - to.z).length()
		# Cruising: well clear of both junctions, nothing being dodged.
		if along > 30.0 and left > 45.0 and c["dodge"] <= 0.0 and c["back"] <= 0.0:
			var road: float = city.road_speed(c["a"], c["b"])
			seen[id]["share"] = maxf(seen[id]["share"], speed / road)
			if speed > seen[id]["top"]:
				seen[id]["top"] = speed
				seen[id]["road"] = road
		if speed > 1.0:
			for j: Vector2i in [c["a"], c["b"]]:
				var mid: Vector3 = city.corner_pos(j)
				if Vector2(v.global_position.x - mid.x, v.global_position.z - mid.z).length() < 7.5:
					inside[j] = int(inside.get(j, 0)) + 1
	# Lights: is anything from each of the two roads moving through the middle at once?
	var ways_in: Dictionary = {}         # junction with lights -> {true/false: came along north-south}
	for c in ambient.cars:
		var v2 = c["node"]
		if not is_instance_valid(v2) or not city.signals.has(c["a"]) or not c.has("came") or v2.linear_velocity.length() < 2.0:
			continue
		var j2: Vector2i = c["a"]
		var mid3: Vector3 = city.corner_pos(j2)
		if Vector2(v2.global_position.x - mid3.x, v2.global_position.z - mid3.z).length() < 6.0:
			if not ways_in.has(j2):
				ways_in[j2] = {}
			ways_in[j2][c["came"].x == j2.x] = true
	for j3: Vector2i in ways_in:
		if ways_in[j3].size() > 1 and clock - float(_both_at.get(j3, -10.0)) > 3.0:
			_both_at[j3] = clock
			both_ways.append([snappedf(clock, 0.1), j3])
	for j: Vector2i in inside:
		if inside[j] < 2 or clock - float(_together_at.get(j, -10.0)) < 3.0:
			continue
		var all_lined := true                # only junctions where every way in has a stop line
		for n in city.roads.get(j, []):
			if city.line_at(n, j) != "stop":
				all_lined = false
		if all_lined:
			_together_at[j] = clock
			together.append([snappedf(clock, 0.1), j])


## Pictures of the lights as a driver and as somebody on the pavement sees them, at two
## points in the round (.test/traffic/lights_*.png).
func _close_ups(junction: Vector2i, dir: String) -> void:
	var mid: Vector3 = city.corner_pos(junction)
	var n: Vector2i = city.roads[junction][0]
	var going: Vector3 = (mid - city.corner_pos(n)) * Vector3(1, 0, 1)
	going = going.normalized()
	var right: Vector3 = going.cross(Vector3.UP)
	var post: Node3D = city.get_node("Signals").get_node("Light %d %d from %d %d" % [junction.x, junction.y, n.x, n.y])
	var foot: Vector3 = post.global_position
	var front: Vector3 = post.global_basis.z            # the way the lamps face: back up the road
	var head: Vector3 = foot + Vector3.UP * 2.7
	var views := [
		["driver", foot + front * 18.0 - right * 4.5 + Vector3.UP * 1.4, head - right * 3.0, 55.0],
		["post", foot + front * 5.0 - right * 1.5 + Vector3.UP * 1.9, foot + Vector3.UP * 1.9, 50.0],
		["at_line", foot + front * 2.5 - right * 4.5 + Vector3.UP * 1.25, head, 75.0],
		["corner", mid - going * 13.0 - right * 13.0 + Vector3.UP * (3.0 + city.surface(mid.x, mid.z)), mid + Vector3.UP * (1.5 + city.surface(mid.x, mid.z)), 70.0],
	]
	var eye := Camera3D.new()
	main.add_child(eye)
	eye.far = 600.0
	var usual: Camera3D = get_viewport().get_camera_3d()
	for round_no in 2:
		for view in views:
			eye.fov = view[3]
			eye.look_at_from_position(view[1], view[2], Vector3.UP)
			eye.current = true
			await get_tree().create_timer(0.3).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(dir.path_join("lights_%s_%d_%s.png" % [view[0], round_no, city.light_for(n, junction)]))
		usual.current = true
		await get_tree().create_timer(9.0).timeout
	eye.queue_free()


func _crashed(info: Dictionary) -> void:
	if not watching:
		return
	var v = info.get("vehicle")
	if not is_instance_valid(v) or not v.get("autopilot"):
		return
	# The report names the other driver, not the other car (and traffic has no driver id),
	# so look for the traffic car it touched: the nearest one within a couple of car lengths.
	var entry := [snappedf(clock, 0.1), Vector2i(v.global_position.x, v.global_position.z), snappedf(float(info.get("speed", 0.0)), 0.1)]
	var mine := ""
	var nearest: Dictionary = {}
	var gap := 7.0
	for c in ambient.cars:
		if not is_instance_valid(c["node"]):
			continue
		if c["node"] == v:
			mine = _doing(c)
		elif c["node"].global_position.distance_to(v.global_position) < gap:
			gap = c["node"].global_position.distance_to(v.global_position)
			nearest = c
	if not nearest.is_empty():
		hits_traffic.append(entry + [mine, "with", _doing(nearest)])
	else:
		hits_other.append(entry + [mine, str(info.get("side", ""))])


## What a traffic car is up to, for a crash report: where from, where to, where next.
func _doing(c: Dictionary) -> String:
	var turn := "straight"
	if c["next"] - c["b"] != c["b"] - c["a"]:
		var w: Vector2i = c["b"] - c["a"]
		var t: Vector2i = c["next"] - c["b"]
		turn = "right" if w.x * t.y - w.y * t.x > 0 else "left"
	return "%s>%s then %s, %s line '%s', waited %.1f, %.1f m/s" % [c["a"], c["b"], turn, city.line_at(c["a"], c["b"]), c["line"], c["wait"], c["node"].linear_velocity.length()]


func _say(ok: bool, what: String) -> void:
	print("TRAFFIC %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
