extends Node
## Freight trains on open ground (item 790, for Oxgate). Node "Freight", a child of main, the same
## path on every machine.
##
## A line is placed by a map file, on every machine alike, with place(def) (mods/base/freight/
## README.md, "Placing a line"): a track given as points, the kind of train (mods/base/freight/
## <kind>.json: its engine, its cars, its speeds, its stop), where the engine stops at the red
## signal each way, and the road crossings it shuts. The train comes up the line from the track's
## first point (the whole train beyond it at first), brakes to a stand with its nose at `stop`,
## stands `dwell` (75 s), goes on until the whole train is past the last point, is away `away`
## seconds, then comes back the same way (the engine leading again: it ran round out of sight),
## stands at `stop_back` and goes off past the first point. Away again; and round.
##
## Everything is worked out from the trains' clock (core/trains.gd now(): the host's, a guest's
## kept within a few milliseconds of it), so a guest sees the same train as the host with nothing
## sent: a line's place at time t is train_at(name, t). Its engine and cars are AnimatableBody3D
## posed by the clock each physics step before the players move, walkable (core/aboard.gd), so a
## player climbs on and rides; they are made when this machine's player comes within the kind's
## `reach` and freed past it, and while the train is away.
##
## The host sweeps `sweep` metres ahead of the leading end of a moving train: a person in its way
## is knocked down, or killed at `kills_at` and more (core/trains.gd _strike, the metro's rule); a
## car or a prop is thrown aside. Nothing holds a freight train.
##
## Crossings. Each crossing a line names ({"name", "at", "half"}) is shut from `warn` seconds
## before any part of the train is within `half` of it until `after` seconds after the last of it
## has gone, standing trains included: crossing_shut(name) says so on any machine, and the signal
## crossing_changed(name, shut) is given when it changes (looked at ten times a second). Item 789's
## gates and lights listen for it.

signal crossing_changed(crossing: String, shut: bool)

const Aboard := preload("res://core/aboard.gd")
const PREFIX := "Freight_"
const DEFAULT := {"title": "Freight train", "cars": 8, "gap": 1.2, "speed": 11.0, "accel": 0.3, "brake": 0.5,
	"dwell": 75.0, "away": 120.0, "warn": 20.0, "after": 3.0, "reach": 600.0, "sweep": 8.0,
	"engine": {"length": 18.0, "width": 3.0, "height": 4.3, "floor": 1.2, "hood": 2.2, "cab": 4.0, "color": "#2e4a66"},
	"car": {"length": 15.0, "width": 2.9, "height": 3.9, "floor": 1.1, "hood": 2.5, "cab": 11.0, "color": "#7a3d2b"}}

var main: Node
## name -> {name, kind (the file merged over DEFAULT), pts: [Vector3], cum: [float], len, stop, stop_back,
##   offset, crossings: [{name, at, half}], parts: [[length, form]] engine first, span (the whole train),
##   segs: [{t, dur, kind ("run"|"dwell"|"away"), leg ("out"|"back"), x0, x1, prof ("in"|"out"|"through")}], period}
var lines: Dictionary = {}
var shown: Dictionary = {}          # name -> [bodies], engine first
var shut: Dictionary = {}           # crossing name -> bool (as last looked)
var stats := {"struck": 0, "thrown": 0}
var break_stop := 0.0               # made fault (--freight-break=stop): the train stands this many metres past its stop (tools/freight.gd's S1 must FAIL)
var break_guest := false            # made fault (--freight-break=guest): a guest's train runs on its own machine's clock, not the host's (G1 must FAIL)
var break_invert := false           # made fault (--freight-break=invert): a guest's crossing signal says shut when it opens and open when it shuts, on the right times (G1 must FAIL)
var posed_t := 0.0                  # the clock time the bodies were last posed for
var posed_shared := 0.0             # the trains' clock itself at that moment (tests: the same as posed_t but under --freight-break=guest)
var _look_in := 0.0
var _mats: Dictionary = {}
var _struck: Dictionary = {}


func _ready() -> void:
	name = "Freight"
	process_physics_priority = -99          # (with the metro's cars: posed before the players move; core/aboard.gd carries riders after)
	for arg in OS.get_cmdline_user_args():
		if arg == "--freight-break=stop":
			break_stop = 6.0
		elif arg == "--freight-break=guest":
			break_guest = true
		elif arg == "--freight-break=invert":
			break_invert = true


func setup(m: Node) -> void:
	main = m


## Seconds on the trains' clock (the host's).
func now() -> float:
	if break_guest and not multiplayer.is_server():
		return main.trains.now() + 1.0
	return main.trains.now()


func clock_known() -> bool:
	return main.trains.clock_known()


func kind_of(id: String) -> Dictionary:
	var file: Dictionary = Mods.data("freight").get(id if id.contains(":") else "base:" + id, {})
	var k := DEFAULT.duplicate(true)
	for key: String in file:
		if file[key] is Dictionary and k.get(key) is Dictionary:
			for kk: String in file[key]:
				k[key][kk] = file[key][kk]
		else:
			k[key] = file[key]
	return k


## Places a line (every machine, the same def). "" when placed, else why not.
func place(def: Dictionary) -> String:
	var lname := str(def.get("name", ""))
	if lname == "" or lines.has(lname):
		return "a line needs a name of its own"
	var pts: Array = []
	for p in def.get("track", []):
		if p is Array and p.size() == 3:
			pts.append(Vector3(float(p[0]), float(p[1]), float(p[2])))
	if pts.size() < 2:
		return "a track needs two points or more"
	var cum: Array = [0.0]
	for i in range(1, pts.size()):
		cum.append(float(cum[i - 1]) + (pts[i] as Vector3).distance_to(pts[i - 1]))
	var length: float = cum[-1]
	var kind := kind_of(str(def.get("kind", "base:freight")))
	var parts: Array = [[float(kind["engine"]["length"]), kind["engine"]]]
	for i in int(kind["cars"]):
		parts.append([float(kind["car"]["length"]), kind["car"]])
	var span := 0.0
	for p: Array in parts:
		span += float(p[0])
	span += float(kind["gap"]) * (parts.size() - 1)
	var stop := float(def.get("stop", -1.0))
	if stop < 0.0 or stop > length:
		return "its stop is not on the track"
	var stop_back = def.get("stop_back")
	if stop_back != null and (float(stop_back) < 0.0 or float(stop_back) > length):
		return "its stop_back is not on the track"
	var crossings: Array = []
	for c in def.get("crossings", []):
		crossings.append({"name": str(c.get("name", "")), "at": float(c.get("at", 0.0)), "half": float(c.get("half", 5.0))})
	var line := {"name": lname, "kind": kind, "pts": pts, "cum": cum, "len": length, "stop": stop + break_stop,
		"stop_back": (float(stop_back) - break_stop) if stop_back != null else null, "offset": float(def.get("offset", 0.0)),
		"crossings": crossings, "parts": parts, "span": span}
	_plan(line)
	lines[lname] = line
	for c: Dictionary in crossings:
		shut[c["name"]] = false
	print("FREIGHT placed %s: %.0f m of track, %d cars, %.0f m long, a round trip of %.0f s" % [lname, length, parts.size() - 1, span, line["period"]])
	return ""


## The timetable of one round trip, from the time the nose comes onto the track's first point.
func _plan(line: Dictionary) -> void:
	var k: Dictionary = line["kind"]
	var length: float = line["len"]
	var span: float = line["span"]
	var segs: Array = []
	var add := func(kind: String, leg: String, x0: float, x1: float, prof: String, dur: float) -> void:
		var t0: float = 0.0 if segs.is_empty() else float(segs[-1]["t"]) + float(segs[-1]["dur"])     # (a lambda keeps its own copy of a number: the time is read from the list)
		segs.append({"t": t0, "dur": dur, "kind": kind, "leg": leg, "x0": x0, "x1": x1, "prof": prof})
	# out: in from the south, stand, on past the north end
	add.call("run", "out", 0.0, line["stop"], "in", _run_time(k, absf(float(line["stop"])), "in"))
	add.call("dwell", "out", line["stop"], line["stop"], "", float(k["dwell"]))
	add.call("run", "out", line["stop"], length + span, "out", _run_time(k, length + span - float(line["stop"]), "out"))
	add.call("away", "out", length + span, length + span, "", float(k["away"]))
	# back: the engine leading south
	if line["stop_back"] != null:
		var sb: float = line["stop_back"]
		add.call("run", "back", length, sb, "in", _run_time(k, length - sb, "in"))
		add.call("dwell", "back", sb, sb, "", float(k["dwell"]))
		add.call("run", "back", sb, -span, "out", _run_time(k, sb + span, "out"))
	else:
		add.call("run", "back", length, -span, "through", (length + span) / float(k["speed"]))
	add.call("away", "back", -span, -span, "", float(k["away"]))
	line["segs"] = segs
	line["period"] = float(segs[-1]["t"]) + float(segs[-1]["dur"])


func _rates(k: Dictionary, d: float, prof: String) -> Array:
	var v := float(k["speed"])
	var a := float(k["accel"]) if prof == "out" else float(k["brake"])
	if v * v / (2.0 * a) > d:          # (too short to reach full speed or stop from it: the slope that fits)
		a = v * v / (2.0 * maxf(d, 0.01))
	return [v, a]


func _run_time(k: Dictionary, d: float, prof: String) -> float:
	if prof == "through":
		return d / float(k["speed"])
	var r := _rates(k, d, prof)
	var v: float = r[0]
	var a: float = r[1]
	return (d - v * v / (2.0 * a)) / v + v / a


## Metres gone, and the speed, tau seconds into a run of d metres.
func _run_at(k: Dictionary, d: float, prof: String, tau: float) -> Vector2:
	if prof == "through":
		return Vector2(minf(float(k["speed"]) * tau, d), float(k["speed"]))
	var r := _rates(k, d, prof)
	var v: float = r[0]
	var a: float = r[1]
	var ta := v / a
	var cruise := d - v * v / (2.0 * a)
	if prof == "out":                   # from a stand: speed up, then run
		if tau < ta:
			return Vector2(a * tau * tau / 2.0, a * tau)
		return Vector2(minf(v * v / (2.0 * a) + v * (tau - ta), d), v)
	var tc := cruise / v                 # "in": run, then brake to a stand at the end
	if tau < tc:
		return Vector2(v * tau, v)
	var b := minf(tau - tc, ta)
	return Vector2(cruise + v * b - a * b * b / 2.0, maxf(v - a * b, 0.0))


## Where the line's train is at time t (the trains' clock; now() if not given): head (the engine's
## nose, metres along the track), dir (+1 running towards the last point, -1 back), v, kind, leg.
func train_at(lname: String, t: float = NAN) -> Dictionary:
	var line: Dictionary = lines[lname]
	if is_nan(t):
		t = now()
	var p := fposmod(t - float(line["offset"]), float(line["period"]))
	var segs: Array = line["segs"]
	for i in segs.size():
		var s: Dictionary = segs[i]
		if p < float(s["t"]) + float(s["dur"]) or i == segs.size() - 1:
			var dir := 1.0 if s["leg"] == "out" else -1.0
			if s["kind"] != "run":
				return {"head": float(s["x0"]), "dir": dir, "v": 0.0, "kind": s["kind"], "leg": s["leg"], "phase": p}
			var d := absf(float(s["x1"]) - float(s["x0"]))
			var g := _run_at(line["kind"], d, str(s["prof"]), p - float(s["t"]))
			return {"head": float(s["x0"]) + dir * g.x, "dir": dir, "v": g.y, "kind": "run", "leg": s["leg"], "phase": p}
	return {}


## The time (line's own, from the period's start) of each stand: [[leg, start, end, head]].
func stands(lname: String) -> Array:
	var out: Array = []
	for s: Dictionary in lines[lname]["segs"]:
		if s["kind"] == "dwell":
			out.append([s["leg"], float(s["t"]), float(s["t"]) + float(s["dur"]), float(s["x0"])])
	return out


## A point of the track x metres along (straight on beyond either end).
func track_point(lname: String, x: float) -> Vector3:
	var line: Dictionary = lines[lname]
	var pts: Array = line["pts"]
	var cum: Array = line["cum"]
	var i := 0
	if x >= float(cum[-1]):
		i = pts.size() - 2
	elif x > 0.0:
		i = cum.bsearch(x, true) - 1
		i = clampi(i, 0, pts.size() - 2)
	var a: Vector3 = pts[i]
	var b: Vector3 = pts[i + 1]
	var seg := float(cum[i + 1]) - float(cum[i])
	return a.lerp(b, (x - float(cum[i])) / maxf(seg, 0.001))


## Metres from a point to the track (in plan and height alike), and how far along it is.
func off_track(lname: String, p: Vector3) -> Vector2:
	var pts: Array = lines[lname]["pts"]
	var cum: Array = lines[lname]["cum"]
	var best := Vector2(INF, 0.0)
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var ab := b - a
		var f := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		var d := p.distance_to(a + ab * f)
		if d < best.x:
			best = Vector2(d, float(cum[i]) + f * ab.length())
	return best


## Car k's (0 the engine) middle along the track, and its two bogies' places, at `at`.
func part_span(lname: String, at: Dictionary, k: int) -> Array:
	var line: Dictionary = lines[lname]
	var gap := float(line["kind"]["gap"])
	var back := 0.0
	for i in k:
		back += float(line["parts"][i][0]) + gap
	var plen := float(line["parts"][k][0])
	var mid := float(at["head"]) - float(at["dir"]) * (back + plen / 2.0)
	var bogie := plen / 2.0 - 2.5
	return [mid, mid - bogie, mid + bogie]


func part_transform(lname: String, at: Dictionary, k: int) -> Transform3D:
	var s := part_span(lname, at, k)
	var a := track_point(lname, float(s[1]))
	var b := track_point(lname, float(s[2]))
	var fwd := (b - a) * float(at["dir"])
	if fwd.length() < 0.01:
		fwd = Vector3.FORWARD
	return Transform3D(Basis.looking_at(fwd.normalized(), Vector3.UP), (a + b) / 2.0)


## Is this crossing shut (any machine)?
func crossing_shut(cname: String) -> bool:
	return bool(shut.get(cname, false))


## Is any part of the line's train within `half` of `at` at time t?
func occupied(lname: String, cx: float, half: float, t: float) -> bool:
	var at := train_at(lname, t)
	if at["kind"] == "away":
		return false
	var span: float = lines[lname]["span"]
	var lo := float(at["head"]) - (span if at["dir"] > 0.0 else 0.0)
	var hi := lo + span
	return hi >= cx - half and lo <= cx + half


func _crossing_now(line: Dictionary, c: Dictionary, t: float) -> bool:
	var k: Dictionary = line["kind"]
	var warn := float(k["warn"])
	var after := float(k["after"])
	var step := 0.5
	var tt := t - after
	while tt <= t + warn:
		if occupied(line["name"], c["at"], c["half"], tt):
			return true
		tt += step
	return false


func _physics_process(delta: float) -> void:
	if main == null or not main.in_game or lines.is_empty() or not clock_known():
		return
	var t := now()
	posed_t = t
	posed_shared = main.trains.now()
	var me: Node3D = main.local_player()
	var eye := me.global_position if me != null else Vector3(INF, INF, INF)
	for lname: String in lines:
		var line: Dictionary = lines[lname]
		var at := train_at(lname, t)
		var near := false
		if at["kind"] != "away":
			var mid := track_point(lname, float(at["head"]) - float(at["dir"]) * float(line["span"]) / 2.0)
			near = mid.distance_to(eye) < float(line["kind"]["reach"]) + float(line["span"]) / 2.0
		if near and not shown.has(lname):
			shown[lname] = _make_train(lname)
		elif not near and shown.has(lname):
			for b: Node in shown[lname]:
				b.queue_free()
			shown.erase(lname)
		if shown.has(lname):
			var bodies: Array = shown[lname]
			for k in bodies.size():
				(bodies[k] as Node3D).global_transform = part_transform(lname, at, k)
		if multiplayer.is_server() and at["kind"] == "run" and float(at["v"]) > 0.3 and _anyone_near(lname, at):
			_sweep(lname, at, t)
	_look_in -= delta
	if _look_in <= 0.0:
		_look_in = 0.1
		for lname: String in lines:
			for c: Dictionary in lines[lname]["crossings"]:
				var s := _crossing_now(lines[lname], c, t)
				if s != bool(shut.get(c["name"], false)):
					shut[c["name"]] = s
					print("FREIGHT crossing %s %s" % [c["name"], "shut" if s else "open"])
					crossing_changed.emit(c["name"], s != (break_invert and not multiplayer.is_server()))


func _anyone_near(lname: String, at: Dictionary) -> bool:
	var nose := track_point(lname, float(at["head"]))
	var reach := float(lines[lname]["kind"]["reach"])
	for p in main.players.get_children():
		if p is Node3D and (p as Node3D).global_position.distance_to(nose) < reach:
			return true
	return false


# --- the train meets things (the host's) ---

func _sweep(lname: String, at: Dictionary, t: float) -> void:
	var line: Dictionary = lines[lname]
	var k: Dictionary = line["kind"]
	var eng: Dictionary = k["engine"]
	var dir := float(at["dir"])
	var head := float(at["head"])
	var look := float(k["sweep"])
	var p0 := track_point(lname, head)
	var fwd := (track_point(lname, head + dir) - p0)
	fwd = Vector3.FORWARD if fwd.length() < 0.01 else fwd.normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var box := BoxShape3D.new()
	box.size = Vector3(float(eng["width"]) + 0.4, float(eng["height"]) - 0.2, look)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collide_with_areas = false
	var mid := track_point(lname, head + dir * look / 2.0)
	q.transform = Transform3D(Basis.looking_at(fwd, Vector3.UP), mid + Vector3.UP * (0.2 + box.size.y / 2.0))
	var space := get_viewport().world_3d.direct_space_state
	for hit: Dictionary in space.intersect_shape(q, 32):
		var body = hit.get("collider")
		if body == null or not is_instance_valid(body) or body is StaticBody3D or body is AnimatableBody3D:
			continue
		if not (body is RigidBody3D or body is CharacterBody3D):
			continue
		if body.get("aboard") is String and str(body.get("aboard")).begins_with(PREFIX):
			continue           # (riding this or another freight train: its own)
		if body.get("in_car") == true:
			continue
		var id: int = body.get_instance_id()
		if t - float(_struck.get(id, -INF)) < 2.0:
			continue
		_struck[id] = t
		stats["thrown" if body is RigidBody3D and not body.is_in_group("npcs") else "struck"] += 1
		main.trains._strike(body, p0, fwd, right, float(at["v"]), k, lname, t)


# --- the bodies: boxes until models come ---

func _mat(color: String) -> StandardMaterial3D:
	if not _mats.has(color):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(color)
		_mats[color] = m
	return _mats[color]


func _make_train(lname: String) -> Array:
	var line: Dictionary = lines[lname]
	var out: Array = []
	for k in line["parts"].size():
		var body := _make_part(line["parts"][k][1], k == 0)
		body.name = "%s%s_%d" % [PREFIX, lname, k]
		main.entities.add_child(body)
		out.append(body)
	return out


## One engine or car: a deck at `floor` on an underframe down to the rails, and on it a box `hood`
## wide (the engine's hood and cab, a car's load) `cab` long, `height` over the rail, centred (the
## engine's at its back end). A body stands on the deck round it or on top; the deck is reached
## from the ground by the climb (0.55 to 2.4 m: core/player.gd).
func _make_part(f: Dictionary, engine: bool) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	var w := float(f["width"])
	var l := float(f["length"])
	var fl := float(f["floor"])
	var hood := float(f["hood"])
	var cab := float(f["cab"])
	var h := float(f["height"])
	var cz := (l / 2.0 - cab / 2.0 - 1.0) if engine else 0.0     # (+z is the back: the engine's cab sits behind its nose deck)
	var boxes := [
		[Vector3(w, 0.25, l), Vector3(0, fl - 0.125, 0)],                       # the deck
		[Vector3(w * 0.7, fl - 0.55, l - 4.0), Vector3(0, 0.3 + (fl - 0.55) / 2.0, 0)],   # the underframe (nobody passes under)
		[Vector3(hood, h - fl, cab), Vector3(0, fl + (h - fl) / 2.0, cz)],        # the hood or the load
	]
	for bx: Array in boxes:
		var shape := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = bx[0]
		shape.shape = b
		shape.position = bx[1]
		body.add_child(shape)
		var mi := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = bx[0]
		mi.mesh = mesh
		mi.position = bx[1]
		mi.material_override = _mat(str(f["color"]) if bx != boxes[1] else "#2a2a2a")
		body.add_child(mi)
	for side in [-1.0, 1.0]:              # the wheels, to be seen (no solid)
		for z in [-l / 2.0 + 2.5, l / 2.0 - 2.5]:
			var mi := MeshInstance3D.new()
			var mesh := BoxMesh.new()
			mesh.size = Vector3(0.2, 0.8, 2.6)
			mi.mesh = mesh
			mi.position = Vector3(side * 0.72, 0.4, z)
			mi.material_override = _mat("#1c1c1c")
			body.add_child(mi)
	body.set_meta("inside", AABB(Vector3(-w / 2.0, fl - 0.1, -l / 2.0), Vector3(w, h - fl + 2.4, l)))
	body.add_to_group("walkable")
	body.set_meta("posed_ahead", true)     # (core/aboard.gd: carried after the rider's own move, as the metro's cars)
	return body
