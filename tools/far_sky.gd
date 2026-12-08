extends Node
## Check (item 266; walaby, 2026-12-08, in the helicopter: "I was just flying over the highway and
## cars disappeared as I got closer to them"): far stand-in cars (core/far_crowd.gd) seen from the air.
##     -- --host --map=base:region --farsky                (needs no window; about a minute)
##     -- --host --map=base:region --farsky --farsky-old   the break: the far crowd as before (must FAIL)
##     guest:  host  -- --host --map=base:region --farsky=host   and   -- --join=127.0.0.1 --map=base:region --farsky
##             (the guest hovers and judges what it sees; the host stands far off and waits)
## The player hovers over the east-west motorway at 30, 60 and 100 m. Every LOOK seconds the far
## crowd is worked out as the game draws it (census, with every player as an anchor), and for each far
## car how much of it the shader draws (its near fade, the camera's height, a real car beside it).
## Printed for each height: far cars drawn, those inside CAR_FROM, those of them on the motorway, and
## the real vehicles inside CAR_FROM and on the motorway. Verdicts, at each height:
##   gone:   no far car within VIEW_NEAR of the player goes from drawn half or more to less (or out)
##           with no real vehicle within HANDED of where it was (it would simply blink out);
##   filled: the motorway inside CAR_FROM carries at least FILL_LEAST cars on average, far or real.
## Ends FARSKY: PASS or FAIL (the guest's: FARSKY_GUEST).

const HEIGHTS := [30.0, 60.0, 100.0]
const AT_X := -3000.0        # where on the east-west motorway to hover
const SETTLE := 8.0          # seconds at a height before judging (the traffic fills in)
const WATCH := 10.0          # seconds judged at each height
const LOOK := 0.1
const CAM_UP := 4.0          # the camera over the player (the helicopter's camera rides above and behind)
const VIEW_NEAR := 270.0     # far cars judged within this of the player (past it, the far edge at CAR_TO is another matter)
const HANDED := 25.0         # a real vehicle this near a far car's last place: it was handed over, not lost
const ON_ROAD := 22.0        # metres from the motorway's middle that count as on it
const FILL_LEAST := 3.0

var main: Node
var city: Node
var far: Node
var me: Node3D
var tag := "FARSKY"
var failed: Array = []
var line: PackedVector3Array = PackedVector3Array()


func run(m: Node) -> void:
	main = m
	var guest := not multiplayer.is_server()
	tag = "FARSKY_GUEST" if guest else "FARSKY"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	far = main.far_crowd
	me = main.local_player()
	me.set_physics_process(false)
	if not guest:
		Rules.set_value("base:pedestrians", 0)
		Rules.set_value("base:police", 0)
		if OS.get_cmdline_user_args().has("--farsky=host"):
			await _host_for_guest()
			return
	line = _motorway()
	if line.size() < 2:
		print("%s: FAIL (no east_west motorway on this map: run with --map=base:region)" % tag)
		main.quit_quietly()
		return
	var at := _nearest_on_line(Vector3(AT_X, 0.0, 0.0))
	print("%s hovering over the motorway at (%.0f, %.0f)%s" % [tag, at.x, at.z, " (--farsky-old: the far crowd as before item 266)" if far.sky_old else ""])
	for up: float in HEIGHTS:
		await _height(at, up)
	print("%s: %s" % [tag, "PASS (%d verdicts)" % (HEIGHTS.size() * 2) if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), ", ".join(failed)]])
	await get_tree().create_timer(0.3).timeout
	main.quit_quietly()


func _host_for_guest() -> void:
	var waited := 0.0
	var park: Vector3 = main.ground(Vector3(3000.0, 0.0, -6000.0)) + Vector3.UP
	while main.players.get_child_count() < 2 and waited < 60.0:
		me.global_position = park
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	var joined: bool = main.players.get_child_count() >= 2
	print("%s host: a guest %s" % [tag, "joined" if joined else "never came"])
	while main.players.get_child_count() >= 2 and waited < 200.0:
		me.global_position = park
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	print("%s host: %s" % [tag, "done (the guest judges)" if joined and waited < 200.0 else "FAIL (no guest, or it never left)"])
	main.quit_quietly()


func _height(at: Vector3, up: float) -> void:
	var clock := 0.0
	var prev: Dictionary = {}          # far car -> [share drawn, place]
	var vanished: Array = []           # [metres from the player, share before]
	var handed := 0
	var looks := 0
	var sums := {"far": 0.0, "inner": 0.0, "inner_road": 0.0, "real": 0.0, "real_road": 0.0, "faded": 0.0}
	while clock < SETTLE + WATCH:
		me.global_position = main.ground(at) + Vector3.UP * up
		me.velocity = Vector3.ZERO
		await get_tree().create_timer(LOOK).timeout
		clock += LOOK
		if clock < SETTLE:
			continue
		looks += 1
		var eye: Vector3 = me.global_position + Vector3.UP * CAM_UP
		var anchors: Array = []
		for p in main.players.get_children():
			anchors.append(p.global_position)
		var real: Array = []
		for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
			if not v.is_queued_for_deletion():
				real.append(v.global_position)
		far.census(eye, main.radio.now(), anchors)
		var now: Dictionary = {}
		for s: Array in far.sky_lines:
			var p: Vector3 = s[2]
			var flat := Vector2(p.x - eye.x, p.z - eye.z).length()
			var share := _share(flat, eye.y - p.y, int(s[1]))
			now[s[0]] = [share, p]
			sums["far"] += 1
			if flat < far.CAR_FROM:
				sums["inner"] += 1
				sums["faded"] += 1 if int(s[1]) > 0 else 0
				if _off_line(p) < ON_ROAD:
					sums["inner_road"] += 1
		for r: Vector3 in real:
			if Vector2(r.x - at.x, r.z - at.z).length() < far.CAR_FROM:
				sums["real"] += 1
				if _off_line(r) < ON_ROAD:
					sums["real_road"] += 1
		for id in prev:
			var was: float = prev[id][0]
			var p: Vector3 = prev[id][1]
			var still: float = now[id][0] if now.has(id) else 0.0
			if was < 0.5 or still >= 0.5 or Vector2(p.x - eye.x, p.z - eye.z).length() > VIEW_NEAR:
				continue
			var near_real := real.any(func(r: Vector3): return r.distance_to(p) < HANDED)
			if near_real:
				handed += 1
			else:
				vanished.append([Vector2(p.x - eye.x, p.z - eye.z).length(), was])
		prev = now
	var n := maxf(1.0, looks)
	print("%s %.0f m up, on average a look (%d looks): %.1f far cars drawn, %.1f inside %.0f m (%.1f of them faded by a real car beside them), %.1f of those on the motorway; real vehicles inside %.0f m %.1f, on the motorway %.1f" % [
		tag, up, looks, sums["far"] / n, sums["inner"] / n, far.CAR_FROM, sums["faded"] / n, sums["inner_road"] / n, far.CAR_FROM, sums["real"] / n, sums["real_road"] / n])
	vanished.sort_custom(func(a, b): return a[0] < b[0])
	_verdict("gone %.0f m" % up, vanished.is_empty() and looks > 20,
		"%d far cars went out of sight with no real vehicle within %.0f m (metres from the player / share drawn before: %s), %d faded out beside a real one" % [
		vanished.size(), HANDED, " ".join(vanished.slice(0, 12).map(func(v): return "%.0f/%.1f" % [v[0], v[1]])), handed])
	var filled: float = (sums["inner_road"] + sums["real_road"]) / n
	_verdict("filled %.0f m" % up, filled >= FILL_LEAST, "%.1f cars on the motorway inside %.0f m on average, far or real (at least %.1f)" % [filled, far.CAR_FROM, FILL_LEAST])


## How much of a far car the shader draws (core/far_crowd.gd's SHADER, worked out the same way).
func _share(flat: float, high: float, gone: int) -> float:
	var a := clampf((flat - far.CAR_FROM) / far.CAR_FADE, 0.0, 1.0)
	if not far.sky_old:
		a = lerpf(a, 1.0, clampf((high - far.SKY_FROM) / far.SKY_BAND, 0.0, 1.0))
	return a * (1.0 - gone / 15.0)


func _motorway() -> PackedVector3Array:
	var out := PackedVector3Array()
	for w in city.ways.list:
		if str(w["name"]) == "east_west":
			for k in w["keys"]:
				var p: Vector3 = city.ways.pos(k)
				out.append(Vector3(p.x, 0.0, p.z))
	return out


func _nearest_on_line(p: Vector3) -> Vector3:
	var best := line[0]
	for i in line.size() - 1:
		var q := Geometry3D.get_closest_point_to_segment(Vector3(p.x, 0, p.z), line[i], line[i + 1])
		if q.distance_to(Vector3(p.x, 0, p.z)) < best.distance_to(Vector3(p.x, 0, p.z)):
			best = q
	return best


func _off_line(p: Vector3) -> float:
	var flat := Vector3(p.x, 0.0, p.z)
	return flat.distance_to(_nearest_on_line(flat))


func _verdict(name: String, ok: bool, said: String) -> void:
	print("%s %s: %s (%s)" % [tag, name, "ok" if ok else "FAILED", said])
	if not ok:
		failed.append(name)
