extends Node
## Trains on a map's lines, worked out from a shared clock (DEVLOG, Iteration 228, the metro:
## M7 and Part 4; step L5). Node "Trains", a child of main, the same path on every machine.
##
## The circuit. A train goes out along one track (the right of the run's way), crosses over
## in the kind's `tail` before the far end, stops there, comes back on the other track and
## crosses back before the near end. That closed path, with a stop of `dwell` at every station
## each way and at each end, is worked out once from the line's record into a table of time
## against distance (`circuits`). Train n of N is at the table's place for the clock's time,
## less n headways, less its own lateness. N is the circuit's time over the line's headway,
## rounded, so the trains are evenly spaced round it. A car's two ends are alike: a train
## never turns round, its cars face the run's way on both legs.
##
## Trains as numbers: a train nobody is near has no node at all. Its cars (AnimatableBody3D,
## moved by the clock, never by physics) are made when this machine's player comes within the
## car file's `reach` and freed when they go beyond it. Doors open and shut by the phase of a
## station's stop, on the right of the way the train goes (the platform side of a side
## platform; L4's stations decide where platforms are). A board at each station counts down to
## the next train each way.
##
## The clock. The host's own (seconds since it started). A guest asks the time every half
## second at first, then every two, and keeps the answer with the shortest round trip of the
## last twelve: the host's time plus half that round trip. With a symmetric link that is right
## to a few milliseconds whatever the lag; at 22 m/s 0.5 m is 23 ms. (--lag= is honoured: the
## question and the answer each wait half of it.)
##
## What the host shares (Net.share "trains", late joiners get it with the rest): each line's
## list of [lateness, held since (-1: running)]. Nothing streams. hold() / release() /
## set_late() are the host's (Part 4's obstacles, L7).
##
## The car's numbers are data: mods/<mod>/trains/<car>.json, named by the line's kind file.

const DEFAULT_CAR := {"length": 19.5, "width": 2.9, "height": 3.4, "floor": 1.0, "gap": 1.0, "wall": 0.12,
	"doors": 3, "door_width": 1.3, "door_height": 2.0, "door_move": 1.0, "accel": 1.0, "brake": 1.1,
	"reach": 450.0, "color": "#8c8f94", "door_color": "#b8a24a", "window_color": "#30353b"}

var main: Node
var lines = null                    # core/lines.gd (the city's ways read it)
## line name -> {name, length, segs: [{t, dur, kind ("run"|"dwell"), leg ("out"|"back"),
##   x0, x1, v, ta, tc, tb, a, b, station ("" at an end)}], period, n (trains), headway,
##   h (half a train), cars, car (the car file), apart (track to track), tail, z0, z1}
var circuits: Dictionary = {}
var shown: Dictionary = {}          # "line/n" -> [car bodies]
var boards: Array = []              # [Label3D, line, station name]
var break_clock := 0.0              # made fault (--trains-break=clock): this machine's clock this far out

# --- the clock ---
var clock_off := 0.0                # a guest: the host's clock less this machine's
var clock_rtt := INF                # the round trip of the answer kept
var clock_words := 0
var _samples: Array = []            # [round trip, offset]
var _ask_in := 0.0
var _board_in := 0.0
var _mats: Dictionary = {}
var _due: Array = []                # [local time, what] (--lag)
## When the cars were last put where they are: this machine's system time and the clock's
## (the check compares a guest's cars with the host's at the same instant).
var posed_unix := 0.0
var posed_t := 0.0


func _ready() -> void:
	name = "Trains"
	process_physics_priority = -100         # the cars move before the players do (aboard carries them by it)
	for arg in OS.get_cmdline_user_args():
		if arg == "--trains-break=clock":
			break_clock = 1.0


func setup(m: Node) -> void:
	main = m


func local_s() -> float:
	return Time.get_ticks_usec() / 1000000.0


## Seconds on the trains' clock: the host's.
func now() -> float:
	if multiplayer.is_server():
		return local_s() + break_clock
	return local_s() + clock_off + break_clock


func clock_known() -> bool:
	return multiplayer.is_server() or clock_words > 0


func _ask() -> void:
	_ping.rpc_id(1, local_s())


@rpc("any_peer", "call_remote", "unreliable")
func _ping(sent: float) -> void:
	if not multiplayer.is_server():
		return
	var who := multiplayer.get_remote_sender_id()
	_later(func(): _pong.rpc_id(who, sent, local_s()))


@rpc("authority", "call_remote", "unreliable")
func _pong(sent: float, host_t: float) -> void:
	_later(func(): _answer(sent, host_t))


## --lag= (testing): a word is dealt with half the lag after it came. Kept by the clock, not
## by a timer: a timer made in the middle of a frame is counted down by that whole frame, so
## it went off up to a frame early and the two halves were not alike (a round trip of 136 ms
## at 150 of lag, and the guest's clock 70 ms out).
func _later(what: Callable) -> void:
	if Net.lag <= 0.0:
		what.call()
	else:
		_due.append([local_s() + Net.lag / 2.0, what])


func _answer(sent: float, host_t: float) -> void:
	var back := local_s()
	var rtt := back - sent
	_samples.append([rtt, host_t + rtt / 2.0 - back])
	if _samples.size() > 12:
		_samples.pop_front()
	var best: Array = _samples[0]
	for s: Array in _samples:
		if s[0] < best[0]:
			best = s
	clock_rtt = best[0]
	clock_off = best[1]
	clock_words += 1


# --- the table ---

func _car_of(form: Dictionary) -> Dictionary:
	var car := DEFAULT_CAR.duplicate()
	var cars: Dictionary = Mods.data_by_id("trains")
	var id := str(form.get("car", ""))
	var file: Dictionary = cars.get(id, {})
	if file.is_empty():
		for k: String in cars:
			if k.get_slice(":", 1) == id.get_slice(":", id.get_slice_count(":") - 1):
				file = cars[k]
	for k: String in file:
		car[k] = file[k]
	return car


## The line's circuit, worked out once. Public for the check.
func circuit_of(line: Dictionary) -> Dictionary:
	var form: Dictionary = line["form"]
	var car := _car_of(form)
	var cars := int(form.get("cars", 3))
	var h := (cars * float(car["length"]) + (cars - 1) * float(car["gap"])) / 2.0
	var length: float = line["length"]
	var a0 := h + 1.0
	var a1 := length - h - 1.0
	var stops: Array = []
	for s: Dictionary in line["stations"]:
		var d := clampf(float(s["dist"]), a0, a1)
		if d - a0 > 1.0 and a1 - d > 1.0:
			stops.append([d, s["name"]])
	stops.sort_custom(func(p, q): return p[0] < q[0])
	var dwell := float(form.get("dwell", 10.0))
	var v: float = line["speed"]
	var c := {"name": line["name"], "length": length, "segs": [], "h": h, "cars": cars, "car": car,
		"apart": float(form.get("track_apart", 3.6)), "tail": float(form.get("tail", 60.0)), "a0": a0, "a1": a1}
	c["z0"] = a0 + h
	c["z1"] = a1 - h
	var t := 0.0
	var out: Array = [[a0, ""]] + stops + [[a1, ""]]
	var back: Array = out.duplicate()
	back.reverse()
	for leg_pts: Array in [["out", out], ["back", back]]:
		var leg: String = leg_pts[0]
		var pts: Array = leg_pts[1]
		for i in pts.size():
			if i > 0:
				t = _run(c, t, leg, float(pts[i - 1][0]), float(pts[i][0]), v, float(car["accel"]), float(car["brake"]))
			if i < pts.size() - 1:
				# A stop: at a station, or the end the leg starts from.
				c["segs"].append({"t": t, "dur": dwell, "kind": "dwell", "leg": leg, "x0": pts[i][0], "x1": pts[i][0], "v": 0.0, "station": pts[i][1]})
				t += dwell
	c["period"] = t
	c["n"] = maxi(1, roundi(t / maxf(float(line["headway"]), 1.0)))
	c["headway"] = t / float(c["n"])
	return c


func _run(c: Dictionary, t: float, leg: String, x0: float, x1: float, v: float, a: float, b: float) -> float:
	var d := absf(x1 - x0)
	var ta := v / a
	var tb := v / b
	var da := v * v / (2.0 * a)
	var db := v * v / (2.0 * b)
	var tc := 0.0
	if da + db <= d:
		tc = (d - da - db) / v
	else:
		v = sqrt(2.0 * d * a * b / (a + b))
		ta = v / a
		tb = v / b
	c["segs"].append({"t": t, "dur": ta + tc + tb, "kind": "run", "leg": leg, "x0": x0, "x1": x1, "v": v, "ta": ta, "tc": tc, "tb": tb, "a": a, "b": b, "station": ""})
	return t + ta + tc + tb


## [lateness, held since] of train n of a line, as the host shared it.
func _late_of(line: String, n: int) -> Array:
	var all: Dictionary = Net.shared.get("trains", {})
	var l: Array = all.get(line, [])
	return l[n] if n < l.size() else [0.0, -1.0]


## Where train n of a line is at a time on the clock (now, when t is NAN): {x (metres along
## the run of its middle), leg, v (m/s, signed along the run), seg (index), door (0 shut to 1
## open), station (stopped at, or "")}. The one function every machine and the check use.
## (`late`: the check's, a lateness of its own instead of the host's word.)
func train_at(line: String, n: int, t: float = NAN, late: float = NAN) -> Dictionary:
	var c: Dictionary = circuits[line]
	if is_nan(t):
		t = now()
	var lh := _late_of(line, n) if is_nan(late) else [late, -1.0]
	if float(lh[1]) >= 0.0:
		t = minf(t, float(lh[1]))
	var tm := fposmod(t - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
	var segs: Array = c["segs"]
	var lo := 0
	var hi := segs.size() - 1
	while lo < hi:
		var mid := (lo + hi + 1) / 2
		if float(segs[mid]["t"]) <= tm:
			lo = mid
		else:
			hi = mid - 1
	var s: Dictionary = segs[lo]
	var u := tm - float(s["t"])
	if s["kind"] == "dwell":
		var move := float(c["car"]["door_move"])
		var door := 0.0 if s["station"] == "" else clampf((minf(u, float(s["dur"]) - u) - 0.5) / move, 0.0, 1.0)
		return {"x": s["x0"], "leg": s["leg"], "v": 0.0, "seg": lo, "door": door, "station": s["station"]}
	var dist := 0.0
	var speed := 0.0
	var ta: float = s["ta"]
	var tc: float = s["tc"]
	if u < ta:
		dist = 0.5 * s["a"] * u * u
		speed = s["a"] * u
	elif u < ta + tc:
		dist = 0.5 * s["a"] * ta * ta + s["v"] * (u - ta)
		speed = s["v"]
	else:
		var left := maxf(float(s["dur"]) - u, 0.0)
		dist = absf(s["x1"] - s["x0"]) - 0.5 * s["b"] * left * left
		speed = s["b"] * left
	var dir := signf(s["x1"] - s["x0"])
	return {"x": s["x0"] + dir * dist, "leg": s["leg"], "v": dir * speed, "seg": lo, "door": 0.0, "station": ""}


## Metres right of the run's middle line for a leg at a distance along it: out on the right
## track, back on the left, the crossovers in the tail before each end.
func offset_at(c: Dictionary, leg: String, x: float) -> float:
	var half := float(c["apart"]) / 2.0
	var tail: float = c["tail"]
	if leg == "out":
		return lerpf(half, -half, smoothstep(float(c["z1"]) - tail, float(c["z1"]), x))
	return lerpf(half, -half, smoothstep(float(c["z0"]), float(c["z0"]) + tail, x))


## The rail's floor under a leg's track at a distance along the run, in the world.
func track_point(line: String, leg: String, x: float) -> Vector3:
	var c: Dictionary = circuits[line]
	var p: Vector3 = lines.place_at(line, x)
	var q: Vector3 = lines.place_at(line, minf(x + 1.0, float(c["length"])))
	var r: Vector3 = lines.place_at(line, maxf(x - 1.0, 0.0))
	var f := Vector2(q.x - r.x, q.z - r.z).normalized()
	return p + Vector3(-f.y, 0.0, f.x) * offset_at(c, leg, x)


## Car k's place (its floor's middle at the rail's floor) and facing (-z along the run).
func car_transform(line: String, at: Dictionary, k: int) -> Transform3D:
	var c: Dictionary = circuits[line]
	var car: Dictionary = c["car"]
	var step := float(car["length"]) + float(car["gap"])
	var mid := float(at["x"]) + (k - (int(c["cars"]) - 1) / 2.0) * step
	var bogie := float(car["length"]) * 0.35
	var pf := track_point(line, at["leg"], mid + bogie)
	var pb := track_point(line, at["leg"], mid - bogie)
	var fwd := pf - pb
	if fwd.length() < 0.01:
		fwd = Vector3.FORWARD
	return Transform3D(Basis.looking_at(fwd.normalized(), Vector3.UP), (pf + pb) / 2.0)


## Seconds until the next train stops at a station on a leg (0 while one stands there).
func next_at(line: String, station: String, leg: String) -> float:
	var c: Dictionary = circuits[line]
	var ts := -1.0
	var dur := 0.0
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] == station and s["leg"] == leg:
			ts = s["t"]
			dur = s["dur"]
	if ts < 0.0:
		return INF
	var best := INF
	var t := now()
	for n in int(c["n"]):
		var lh := _late_of(line, n)
		var te := t if float(lh[1]) < 0.0 else minf(t, float(lh[1]))
		var tm := fposmod(te - n * float(c["headway"]) - float(lh[0]), float(c["period"]))
		if tm >= ts and tm < ts + dur:
			return 0.0
		best = minf(best, fposmod(ts - tm, float(c["period"])))
	return best


# --- the host's word on lateness ---

func _lates(line: String) -> Array:
	var all: Dictionary = Net.shared.get("trains", {}).duplicate(true)
	var l: Array = all.get(line, [])
	while l.size() < int(circuits[line]["n"]):
		l.append([0.0, -1.0])
	return l


func _send(line: String, l: Array) -> void:
	var all: Dictionary = Net.shared.get("trains", {}).duplicate(true)
	all[line] = l
	Net.share("trains", all)


func set_late(line: String, n: int, seconds: float) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	l[n] = [seconds, l[n][1]]
	_send(line, l)


func hold(line: String, n: int) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	if float(l[n][1]) < 0.0:
		l[n] = [l[n][0], now()]
		_send(line, l)


## A held train goes on as late as it was held; a late train stays late (Part 4).
func release(line: String, n: int) -> void:
	if not multiplayer.is_server():
		return
	var l := _lates(line)
	if float(l[n][1]) >= 0.0:
		l[n] = [float(l[n][0]) + now() - float(l[n][1]), -1.0]
		_send(line, l)


# --- each step ---

func _physics_process(delta: float) -> void:
	while not _due.is_empty() and local_s() >= float(_due[0][0]):
		(_due.pop_front()[1] as Callable).call()
	if main == null or not main.in_game:
		return
	if lines == null:
		var ways = main.city.ways if main.city != null else null
		if ways == null or ways.lines == null or ways.lines.list.is_empty():
			return
		lines = ways.lines
		for name: String in lines.list:
			circuits[name] = circuit_of(lines.list[name])
			_make_boards(name)
	if not multiplayer.is_server():
		_ask_in -= delta
		if _ask_in <= 0.0:
			_ask_in = 0.5 if clock_words < 12 else 2.0
			_ask()
		if not clock_known():
			return
	posed_unix = Time.get_unix_time_from_system()
	posed_t = now()
	var me: Node3D = main.local_player()
	var eye := me.global_position if me != null else Vector3(INF, INF, INF)
	for line: String in circuits:
		var c: Dictionary = circuits[line]
		var reach := float(c["car"]["reach"]) + float(c["h"])
		for n in int(c["n"]):
			var key := "%s/%d" % [line, n]
			var at := train_at(line, n, posed_t)
			var near: bool = lines.place_at(line, at["x"]).distance_to(eye) < reach
			if near and not shown.has(key):
				shown[key] = _make_train(line, n)
			elif not near and shown.has(key):
				for body: Node in shown[key]:
					body.queue_free()
				shown.erase(key)
			if shown.has(key):
				_pose(line, at, shown[key])
	_board_in -= delta
	if _board_in <= 0.0:
		_board_in = 0.25
		for b: Array in boards:
			_board_text(b)


func _pose(line: String, at: Dictionary, bodies: Array) -> void:
	var c: Dictionary = circuits[line]
	var car: Dictionary = c["car"]
	var right_side := 1.0 if at["leg"] == "out" else -1.0
	var slide := float(car["door_width"]) / 2.0 * float(at["door"])
	for k in bodies.size():
		var body: AnimatableBody3D = bodies[k]
		body.global_transform = car_transform(line, at, k)
		body.set_meta("door", at["door"])
		# The leaves: on the platform side they slide apart by the door's phase; the other side stays shut.
		for leaf: Node3D in body.get_meta("leaves"):
			var s: float = leaf.get_meta("side")
			var sign_z: float = leaf.get_meta("sign")
			var z0: float = leaf.get_meta("z0")
			leaf.position.z = z0 + (sign_z * slide if s == right_side else 0.0)


# --- the stand-in cars: plain grey boxes ---

func _mat(color: String) -> StandardMaterial3D:
	if not _mats.has(color):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(color)
		_mats[color] = m
	return _mats[color]


func _make_train(line: String, n: int) -> Array:
	var c: Dictionary = circuits[line]
	var out: Array = []
	for k in int(c["cars"]):
		var body := _make_car(c["car"])
		body.name = "Train_%s_%d_%d" % [line, n, k]       # the same on every machine (aboard finds it by name)
		add_child(body)
		out.append(body)
	return out


func _make_car(car: Dictionary) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false        # (moved in this step, before the players: their floor's move is known when they move)
	var length: float = car["length"]
	var width: float = car["width"]
	var height: float = car["height"]
	var fl: float = car["floor"]
	var wall: float = car["wall"]
	var doors := int(car["doors"])
	var dw: float = car["door_width"]
	var dh: float = car["door_height"]
	var pieces: Array = []          # [size, centre]
	pieces.append([Vector3(width, 0.2, length), Vector3(0, fl - 0.1, 0)])                       # the floor
	pieces.append([Vector3(width * 0.8, fl - 0.5, length - 2.0), Vector3(0, (fl - 0.2) / 2.0 + 0.2, 0)])   # the frame under it
	pieces.append([Vector3(width, wall, length), Vector3(0, height - wall / 2.0, 0)])           # the roof
	for e in [-1.0, 1.0]:
		pieces.append([Vector3(width, height - fl, wall), Vector3(0, (height + fl) / 2.0, e * (length - wall) / 2.0)])
	var door_z: Array = []
	for i in doors:
		door_z.append(length * (i + 0.5) / doors - length / 2.0)
	for side in [-1.0, 1.0]:
		var x: float = side * (width - wall) / 2.0
		var from := -length / 2.0
		for z: float in door_z:
			pieces.append([Vector3(wall, height - fl, z - dw / 2.0 - from), Vector3(x, (height + fl) / 2.0, (from + z - dw / 2.0) / 2.0)])
			pieces.append([Vector3(wall, height - fl - dh, dw), Vector3(x, fl + dh + (height - fl - dh) / 2.0, z)])     # over the doorway
			from = z + dw / 2.0
		pieces.append([Vector3(wall, height - fl, length / 2.0 - from), Vector3(x, (height + fl) / 2.0, (from + length / 2.0) / 2.0)])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var box := BoxMesh.new()
	for p: Array in pieces:
		box.size = p[0]
		st.append_from(box, 0, Transform3D(Basis(), p[1]))
		var shape := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = p[0]
		shape.shape = b
		shape.position = p[1]
		body.add_child(shape)
	var mesh := MeshInstance3D.new()
	mesh.mesh = st.commit()
	mesh.material_override = _mat(str(car["color"]))
	body.add_child(mesh)
	# The door leaves, two to a doorway each side; each a mesh and a solid that move together.
	var leaves: Array = []
	var leaf_mesh := BoxMesh.new()
	leaf_mesh.size = Vector3(wall * 0.8, dh, dw / 2.0)
	var leaf_shape := BoxShape3D.new()
	leaf_shape.size = leaf_mesh.size
	for side in [-1.0, 1.0]:
		for z: float in door_z:
			for sgn in [-1.0, 1.0]:
				var leaf := CollisionShape3D.new()
				leaf.shape = leaf_shape
				var z0: float = z + sgn * dw / 4.0
				leaf.position = Vector3(side * (width - wall) / 2.0, fl + dh / 2.0, z0)
				leaf.set_meta("side", side)
				leaf.set_meta("sign", sgn)
				leaf.set_meta("z0", z0)
				var lm := MeshInstance3D.new()
				lm.mesh = leaf_mesh
				lm.material_override = _mat(str(car["door_color"]))
				leaf.add_child(lm)
				body.add_child(leaf)
				leaves.append(leaf)
	body.set_meta("leaves", leaves)
	body.set_meta("inside", AABB(Vector3(-width / 2.0 + wall, fl, -length / 2.0 + wall), Vector3(width - 2.0 * wall, height - fl - wall, length - 2.0 * wall)))
	body.add_to_group("walkable")
	return body


# --- the boards ---

func _make_boards(line: String) -> void:
	for s: Dictionary in lines.list[line]["stations"]:
		var label := Label3D.new()
		label.name = "Board_%s_%s" % [line, s["name"]]
		label.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		label.font_size = 48
		label.pixel_size = 0.01
		label.modulate = Color("#ffb347")
		add_child(label)
		label.global_position = lines.place_at(line, float(s["dist"])) + Vector3.UP * 3.6
		var b := [label, line, s["name"], str(s["title"])]
		boards.append(b)
		_board_text(b)


static func countdown(seconds: float) -> String:
	if seconds <= 0.0:
		return "now"
	if is_inf(seconds):
		return "--"
	var whole := ceili(seconds)
	return "%d:%02d" % [whole / 60, whole % 60]


func _board_text(b: Array) -> void:
	if not clock_known():
		return
	(b[0] as Label3D).text = "%s\n>  %s\n<  %s" % [b[3], countdown(next_at(b[1], b[2], "out")), countdown(next_at(b[1], b[2], "back"))]
