extends Node
## Drive every way: a route test (item 648; walaby, 2026-12-18 night: "there seems to be a lot of issues that
## could be sorted out if we had some kind of script that could do pathway diagnosis and testing").
##     -- --host --drivenet --map=base:region --rule=base:traffic=0 [--drivenet-section=<name>]
##     --drivenet-section=S   only the routes of section S of tools/map_sections.json: a road section (the ring,
##                            a motorway) by its ways and the ramps named after them, any other by its squares
##     --drivenet-only=TEXT   only the routes whose name holds TEXT (e.g. plat_to_north_south, "end east_west")
##     --drivenet-limit=N     the first N routes only
##     --drivenet-break       the fault: a wall across the middle of the first ramp driven; its route must FAIL
## The routes, from the road graph (city.roads, city.ways): every ramp and slip road, driven from 150 m before
## it to 150 m past; every motorway end, into it and on 150 m; and every way through each junction on a
## motorway or avenue (each road in, each road out). A sedan is put 150 m before the place, in its lane, and
## driven by self-drive (core/self_drive.gd, the player's own, on this exact line of junctions) to 150 m past.
## A route FAILS, with its place, when the car:
##     does not arrive (in the time 300 m takes at 5 m/s, or self-drive gives up: "lost the road")
##     stands still more than 5 s (not at a stop line or a red light)
##     strikes something hard (the car's health falls, or it loses more than 20 m/s² of speed)
##     has no road surface under it for more than a metre (core/ways.gd paved_at), or rides the pavement
##     drops more than a metre (its height over what is under it grows by a metre: off the end of a deck)
##     brakes far below the road's speed (under 45%) for a bend whose shape would take 80% of it
## One line a route; ends DRIVENET: PASS or FAIL (n of m). In a window it also saves a picture of each
## failure to .test/drivenet/.

const SelfDrive := preload("res://core/self_drive.gd")
const LEAD := 150.0           # metres before and after the place
const STILL := 5.0            # seconds standing that fail
const DROP := 1.0
const OFF := 1.0              # metres off the road surface that fail
const SLAM := 20.0            # m/s² of speed lost that only a blow explains (the brakes give 6 to 9)
const SLOW := 0.45            # share of the road's speed that is "far below"
const BEND_OK := 0.8          # ... where the bend's own shape would take this share
const STREET_HALF := 6.0     # half a city street (not a way): its lanes and kerb
const GROUND_WAIT := 30.0     # seconds in all a route may wait for the ground ahead to be built
const SIDE_G := 4.0         # m/s² sideways a bend is taken at, to say what speed it allows

var main: Node
var city: Node
var me: Node
var car: Node3D
var into := {}                # corner -> corners that drive into it
var failed := 0
var section := ""
var only := ""
var limit := 0
var breaking := false
var _wall: StaticBody3D
var _shots := 0
var _claims: Array = []       # the sections with squares, in the file's order (the first to list a square has it)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--drivenet-section="):
			section = a.get_slice("=", 1)
		elif a.begins_with("--drivenet-only="):
			only = a.get_slice("=", 1)
		elif a.begins_with("--drivenet-limit="):
			limit = int(a.get_slice("=", 1))
		elif a == "--drivenet-break":
			breaking = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	if city.ways == null or city.ways.list.is_empty():
		print("DRIVENET: FAIL (no ways: run with --map=base:region)")
		get_tree().quit(1)
		return
	for u in city.roads:
		for v in city.roads[u]:
			if not into.has(v):
				into[v] = []
			into[v].append(u)
	if "--drivenet-list" in OS.get_cmdline_user_args():
		var f := FileAccess.open("res://tools/map_sections.json", FileAccess.READ)
		var data = JSON.parse_string(f.get_as_text())
		for sec in data.sections:
			section = str(sec.name)
			print("DRIVENET list %s: %d routes" % [section, _routes().size()])
		section = ""
		print("DRIVENET list all: %d routes" % _routes().size())
		get_tree().quit(0)
		return
	var routes := _routes()
	if routes.is_empty():
		print("DRIVENET: FAIL (no routes%s)" % ((" in section " + section) if section != "" else ""))
		get_tree().quit(1)
		return
	print("DRIVENET: %d routes%s%s%s" % [routes.size(), (" in section " + section) if section != "" else "",
		(" holding '" + only + "'") if only != "" else "", " (BREAK: a wall across the first ramp)" if breaking else ""])
	var n := 0
	for r: Dictionary in routes:
		n += 1
		var why: String = await _drive(r)
		if why != "":
			failed += 1
		print("DRIVENET route %d %s: %s" % [n, r.name, why if why != "" else "ok " + str(r.get("said", ""))])
	print("DRIVENET: %s (%d of %d routes failed)" % ["PASS" if failed == 0 else "FAIL", failed, routes.size()])
	get_tree().quit(0 if failed == 0 else 1)


# ---------------------------------------------------------------- the routes

func _len(u: Vector2i, v: Vector2i) -> float:
	return (city.corner_pos(v) - city.corner_pos(u)).length()


func _dir(u: Vector2i, v: Vector2i) -> Vector3:
	return ((city.corner_pos(v) - city.corner_pos(u)) * Vector3(1, 0, 1)).normalized()


func _same(u: Vector2i, v: Vector2i, p: Vector2i, q: Vector2i) -> bool:
	var w = city.way_of(u, v)
	var x = city.way_of(p, q)
	return w != null and x != null and w.index == x.index


## The corner that leads into u (driving on to v): the same way first, else the straightest.
func _pred(u: Vector2i, v: Vector2i):
	var best = null
	var score := -INF
	for p: Vector2i in into.get(u, []):
		if p == v or city.traffic_closed(p, u):
			continue
		var s := _dir(p, u).dot(_dir(u, v)) + (3.0 if _same(p, u, u, v) else 0.0)
		if s > score:
			score = s
			best = p
	return best


## The corner after v (coming from u): the same way first, else the straightest.
func _next(u: Vector2i, v: Vector2i):
	var best = null
	var score := -INF
	for n: Vector2i in city.roads.get(v, []):
		if n == u or city.traffic_closed(v, n):
			continue
		var s := _dir(u, v).dot(_dir(v, n)) + (3.0 if _same(u, v, v, n) else 0.0)
		if s > score:
			score = s
			best = n
	return best


## A route through `core` (corners in driving order, at least two): LEAD metres of road before its first
## corner and after its last. {} when the core is not drivable.
func _route(name: String, core: Array) -> Dictionary:
	for i in core.size() - 1:
		if not city.roads.get(core[i], []).has(core[i + 1]) or city.traffic_closed(core[i], core[i + 1]):
			return {}
	var corners := core.duplicate()
	var back := 0.0
	while back < LEAD and corners.size() < 60:
		var p = _pred(corners[0], corners[1])
		if p == null or corners.has(p):
			break
		back += _len(p, corners[0])
		corners.push_front(p)
	var on := 0.0
	var short := ""
	while on < LEAD and corners.size() < 90:
		var n = _next(corners[-2], corners[-1])
		if n == null or corners.has(n):
			short = "the road ends %.0f m past" % on
			break
		on += _len(corners[-1], n)
		corners.append(n)
	# Where the car starts: LEAD before the core's first corner (or 3 m into the road, if there is less).
	var first := corners.find(core[0])
	var s := maxf(3.0, back - LEAD)
	var i := 0
	while i < first - 1 and s > _len(corners[i], corners[i + 1]) - 1.0:
		s -= _len(corners[i], corners[i + 1])
		i += 1
	s = minf(s, maxf(1.0, _len(corners[i], corners[i + 1]) - 1.0))
	# Where it ends: LEAD past the core's last corner (or 3 m short of the road's end).
	var last := corners.find(core[-1])
	var e := minf(on, LEAD)
	var j := last
	if last >= corners.size() - 1:          # nothing past the core: to 3 m short of its last corner
		j = corners.size() - 2
		e = _len(corners[j], corners[j + 1]) - 3.0
	while j < corners.size() - 2 and e > _len(corners[j], corners[j + 1]):
		e -= _len(corners[j], corners[j + 1])
		j += 1
	e = clampf(e, 1.0, _len(corners[j], corners[j + 1]) - (3.0 if j == corners.size() - 2 and short != "" else 0.0))
	return {"name": name, "corners": corners.slice(i, j + 2), "from": s, "to": e, "short": short,
		"place": city.corner_pos(core[0])}


func _routes() -> Array:
	var spec := {}
	var order: Array = []
	_claims.clear()
	if section != "":
		var f := FileAccess.open("res://tools/map_sections.json", FileAccess.READ)
		var data = JSON.parse_string(f.get_as_text()) if f != null else null
		for sec in (data.get("sections", []) if data is Dictionary else []):
			if sec is Dictionary and sec.get("ways") is Array:
				order.append(sec)
			elif sec is Dictionary and sec.get("squares") is Array:
				_claims.append(sec)
			if sec is Dictionary and str(sec.get("name", "")) == section:
				spec = sec
		if spec.is_empty():
			return []
	var out: Array = []
	var seen := {}
	for w: Dictionary in city.ways.list:
		var keys: Array = w.get("keys", [])
		if keys.size() < 2:
			continue
		var kind := str(w.kind)
		if kind == "ramp":
			if not _ramp_in(w, spec, order):
				continue
			for dirn in [1, -1]:
				var core := keys.duplicate()
				if dirn < 0:
					core.reverse()
				var r := _route("ramp %s%s" % [w.name, "" if dirn > 0 else " (back)"], core)
				if not r.is_empty():
					r["ramp"] = true
					out.append(r)
		elif kind == "motorway":
			if not _way_in(w, spec, order, keys[0]) and not _way_in(w, spec, order, keys[-1]):
				continue
			for at in [0, keys.size() - 1]:
				if not _way_in(w, spec, order, keys[at]):
					continue
				var inner: Vector2i = keys[1] if at == 0 else keys[-2]
				var end: Vector2i = keys[at]
				var label := "end %s %s" % [w.name, "first" if at == 0 else "last"]
				for core in [[inner, end], [end, inner]]:
					var r := _route(label + (" in" if core[1] == end else " out"), core)
					if not r.is_empty():
						out.append(r)
	# Every way through each junction on a motorway or avenue.
	for w: Dictionary in city.ways.list:
		if not (str(w.kind) in ["motorway", "avenue"]):
			continue
		for v: Vector2i in w.get("keys", []):
			var arms := {}
			for n in city.roads.get(v, []):
				arms[n] = true
			for u in into.get(v, []):
				arms[u] = true
			if arms.size() < 3 or seen.has(v) or not _way_in(w, spec, order, v):
				continue
			seen[v] = true
			for u: Vector2i in into.get(v, []):
				for n: Vector2i in city.roads.get(v, []):
					if n == u or city.traffic_closed(u, v) or city.traffic_closed(v, n):
						continue
					var a = city.way_of(u, v)
					var b = city.way_of(v, n)
					var p: Vector3 = city.corner_pos(v)
					var r := _route("junction %s at %.0f,%.0f: %s %s to %s %s" % [w.name, p.x, p.z,
						a.name if a != null else "street", _heading(u, v), b.name if b != null else "street", _heading(v, n)], [u, v, n])
					if not r.is_empty():
						out.append(r)
	if only != "":
		out = out.filter(func(r): return only in str(r.name))
	if limit > 0 and out.size() > limit:
		out = out.slice(0, limit)
	return out


## Is p in this section's squares? A square two sections list is the first one's (map_sections.json's order).
func _in_squares(spec: Dictionary, p: Vector3) -> bool:
	for sec: Dictionary in _claims:
		for sq in sec.squares:
			if p.x >= (sq[0] - 0.5) * 100.0 and p.x < (sq[2] + 0.5) * 100.0 and p.z >= (sq[1] - 0.5) * 100.0 and p.z < (sq[3] + 0.5) * 100.0:
				return str(sec.name) == str(spec.name)
	return false


## The road section a ramp belongs to: the first whose way it is named after (the ring before the motorways).
func _ramp_owner(name: String, order: Array) -> String:
	for sec: Dictionary in order:
		for w in sec.ways:
			if name.begins_with(str(w) + "_to_") or ("_to_" + str(w) + "_") in name:
				return str(sec.name)
	return ""


func _ramp_in(w: Dictionary, spec: Dictionary, order: Array) -> bool:
	if spec.is_empty():
		return true
	if spec.get("ways") is Array:
		return _ramp_owner(str(w.name), order) == str(spec.name)
	return _ramp_owner(str(w.name), order) == "" and _in_squares(spec, city.corner_pos(w.keys[0]))


func _way_in(w: Dictionary, spec: Dictionary, order: Array, at: Vector2i) -> bool:
	if spec.is_empty():
		return true
	if spec.get("ways") is Array:
		return spec.ways.has(str(w.name))
	for sec: Dictionary in order:
		if sec.ways.has(str(w.name)):
			return false              # a road section's own: driven there
	return _in_squares(spec, city.corner_pos(at))


# ---------------------------------------------------------------- driving one

func _at(u: Vector2i, v: Vector2i, along: float, drive) -> Transform3D:
	var fwd := _dir(u, v)
	var side := fwd.cross(Vector3.UP)
	var p: Vector3 = city.corner_pos(u) + fwd * along + side * drive._lane(u, v)
	p.y = city.road_height(u, v, p.x, p.z) + 0.9
	return Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), p)


func _ground_wait(p: Vector3) -> void:
	city.refresh(true)
	for f in 60 * 40:
		if city.ground_ready(p) and city.solid_at(p):
			break
		await get_tree().physics_frame


func _fresh_car(xf: Transform3D) -> void:
	if me.vehicle != null:
		me._use()
		for f in 30:
			await get_tree().physics_frame
	if is_instance_valid(car):
		car.queue_free()
	me.global_position = xf.origin + xf.basis.x * 3.0 + Vector3.UP
	city.note_teleport(me)
	await _ground_wait(xf.origin)
	car = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
	for f in 45:
		await get_tree().physics_frame
	me.global_position = car.global_position + xf.basis.x * 2.3
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	for f in 30:
		await get_tree().physics_frame


func _put(xf: Transform3D) -> void:
	car.freeze = true
	car.linear_velocity = Vector3.ZERO
	car.angular_velocity = Vector3.ZERO
	car.global_transform = xf
	city.note_teleport(me)
	await _ground_wait(xf.origin)
	car.global_transform = xf
	car.freeze = false
	for f in 20:
		await get_tree().physics_frame


## The speed a corner's bend allows (its turn over half the shorter of its two stretches).
func _bend_allows(p: Vector2i, c: Vector2i, n: Vector2i) -> float:
	var turn := acos(clampf(_dir(p, c).dot(_dir(c, n)), -1.0, 1.0))
	if turn < 0.01:
		return INF
	var r := 0.5 * minf(_len(p, c), _len(c, n)) / tan(turn * 0.5)
	return sqrt(SIDE_G * r)


func _drive(r: Dictionary) -> String:
	var corners: Array = r.corners
	var drive = SelfDrive.new()
	drive.use_profile(SelfDrive.default_profile())
	drive.city = city
	var xf := _at(corners[0], corners[1], r.from, drive)
	var last_u: Vector2i = corners[-2]
	var last_v: Vector2i = corners[-1]
	var end: Vector3 = _at(last_u, last_v, r.to, drive).origin
	var length := 0.0
	for i in corners.size() - 1:
		length += _len(corners[i], corners[i + 1])
	length -= r.from + (_len(last_u, last_v) - r.to)
	if car == null or not is_instance_valid(car) or car.wrecked or me.vehicle != car or car.health < car.full_health * 0.6:
		await _fresh_car(xf)
	else:
		await _put(xf)
	if me.vehicle != car:
		return "FAIL could not get into a car at %s" % _where(xf.origin)
	if breaking and r.get("ramp", false) and _wall == null:
		_lay_wall(corners)
	drive.start(city, car, end)
	drive.ended = ""
	drive.target = end
	drive.finish = end
	drive.a = corners[0]
	drive.b = corners[1]
	drive.path = corners.slice(1)
	drive.index = 0
	drive._new_edge()
	var dt := 1.0 / Engine.physics_ticks_per_second
	var t := 0.0
	var still := 0.0
	var unbuilt := 0.0
	var off := 0.0
	var kerb := 0.0
	var high := 0.0
	var base_h := NAN
	var health: float = car.health
	var speeds: Array = []
	var prev := car.global_position
	var low := INF
	var why := ""
	var time_out := 20.0 + length / 5.0
	if r.short != "":
		why = "FAIL %s at %s" % [r.short, _where(city.corner_pos(last_v))]
	while why == "" and t < time_out:
		var controls: Vector3 = drive.step(dt, end)
		me.auto_drive = controls
		await get_tree().physics_frame
		t += dt
		if not is_instance_valid(car) or me.vehicle != car:
			why = "FAIL lost the car at %s" % _where(prev)
			break
		var pos := car.global_position
		var moved := (pos - prev).length()
		prev = pos
		var speed: float = (car.linear_velocity * Vector3(1, 0, 1)).length()
		if drive.ended == "Waypoint reached" or (pos.distance_to(end) < 8.0 and speed < 1.0):
			break
		if drive.ended != "":
			why = "FAIL self-drive: %s (on %s, %s) at %s" % [drive.ended, _on(drive), "closed ahead, replanned" if drive.onward != null and city.traffic_closed(drive.b, drive.onward) else "on the route", _where(pos)]
			break
		# Standing still, not at a line, nor waiting for the ground ahead to be built (that is the loader's, and
		# fails on its own after GROUND_WAIT).
		var built: bool = city.solid_at(pos + drive._dir(drive.a, drive.b) * maxf(10.0, speed * 1.5))
		unbuilt = unbuilt + dt if not built else unbuilt
		if unbuilt > GROUND_WAIT:
			why = "FAIL the ground ahead was not built in %.0f s at %s" % [GROUND_WAIT, _where(pos)]
			break
		still = still + dt if speed < 0.5 and drive.state != "STOP" and built else 0.0
		if still > STILL:
			why = "FAIL stood still %.0f s (%s%s) at %s" % [STILL, drive.state, (", something %.0f m ahead" % drive._room) if drive._room < 60.0 else "", _where(pos)]
			break
		# A blow.
		speeds.append(speed)
		if speeds.size() > 6:
			speeds.pop_front()
			if (speeds[0] - speed) / (5.0 * dt) > SLAM:
				why = "FAIL struck something at %.0f m/s (%.0f m/s² lost) at %s" % [speeds[0], (speeds[0] - speed) / (5.0 * dt), _where(pos)]
				break
		if car.health < health - 1.0:
			why = "FAIL struck something hard (health %.0f to %.0f) at %s" % [health, car.health, _where(pos)]
			break
		# The surface under it.
		# First the route's own stretches (the last, this, the next): within its way's width is on the road,
		# whatever paved_at's nearest middle says where two ways lie over each other or side by side.
		var paved: Dictionary = {"part": "road"} if _within(corners, drive, pos) else city.ways.paved_at(pos.x, pos.z)
		if paved.is_empty():
			# The city's own streets (not ways) are not in paved_at: on one of those, its width says.
			var st: Dictionary = city.on_road(pos)
			if not st.is_empty() and not city.is_way(st.ends[0], st.ends[1]) and float(st.off) < STREET_HALF:
				paved = {"part": "road", "kind": "street"}
		off = off + moved if paved.is_empty() else 0.0
		kerb = kerb + moved if str(paved.get("part", "")) == "pavement" else 0.0
		if off > OFF:
			why = "FAIL no road under it for %.0f m (on %s) at %s" % [OFF, _on(drive), _where(pos)]
			break
		if kerb > OFF:
			why = "FAIL on the pavement of %s for %.0f m (on %s) at %s" % [paved.get("kind", "?"), OFF, _on(drive), _where(pos)]
			break
		# A drop.
		var h := _height_over(pos)
		if is_nan(base_h) and t > 0.5:
			base_h = h
		if not is_nan(base_h):
			high = high + dt if h > base_h + DROP else 0.0
			if high > 0.15:
				why = "FAIL dropped (%.1f m over what is under it) at %s" % [h, _where(pos)]
				break
		# Braking far below the road's speed for a bend that would take it.
		var cruise: float = drive._cruise(drive.a, drive.b)
		# (Not the stop at the route's end, nor slowing for ground ahead the loader has not built yet.)
		if t > 6.0 and speed < SLOW * cruise and controls.z > 0.1 and drive._room == INF and city.line_at(drive.a, drive.b) == "" \
				and drive.state != "STOP" and pos.distance_to(end) > cruise * cruise / 6.0 + 30.0 and _built_ahead(pos, drive):
			var allows := _allows_near(corners, drive)
			if allows > BEND_OK * cruise:
				why = "FAIL braked to %.0f m/s on a %.0f m/s road where the bend takes %.0f (%s, on %s) at %s" % [speed, cruise, minf(allows, 99.0), drive.state, _on(drive), _where(pos)]
				break
		if t > 6.0 and pos.distance_to(end) > cruise * cruise / 6.0 + 30.0:
			low = minf(low, speed)
	me.auto_drive = Vector3(0, 0, 1)
	if why == "" and t >= time_out:
		why = "FAIL did not arrive in %.0f s (%.0f m short) at %s" % [time_out, car.global_position.distance_to(end), _where(car.global_position)]
	if why != "":
		await _picture(r)
	else:
		r["said"] = "%.0f m in %.1f s, slowest %.1f m/s between the start and the stop at its end" % [length, t, low if low < INF else 0.0]
	for f in 10:
		await get_tree().physics_frame
	me.auto_drive = null
	return why


## The least speed any bend allows from the corner behind to those within its braking distance ahead.
func _allows_near(corners: Array, drive) -> float:
	var i := corners.find(drive.b)
	var least := INF
	var reach: float = drive._cruise(drive.a, drive.b) ** 2 / 6.0 + 30.0
	var gone: float = (city.corner_pos(drive.b) - car.global_position).length()
	for k in range(maxi(1, i - 1), corners.size() - 1):
		if k > i and gone > reach:
			break
		least = minf(least, _bend_allows(corners[k - 1], corners[k], corners[k + 1]))
		if k >= i:
			gone += _len(corners[k], corners[k + 1])
	return least


func _built_ahead(pos: Vector3, drive) -> bool:
	var fwd: Vector3 = drive._dir(drive.a, drive.b)
	for k in range(1, 8):
		if not city.solid_at(pos + fwd * 25.0 * k):
			return false
	return true


func _within(corners: Array, drive, pos: Vector3) -> bool:
	var i := corners.find(drive.b)
	for k in range(maxi(1, i - 1), mini(corners.size(), i + 2)):
		var u: Vector2i = corners[k - 1]
		var v: Vector2i = corners[k]
		var w = city.way_of(u, v)
		if w == null:
			continue
		var a: Vector3 = city.corner_pos(u)
		var d: Vector3 = (city.corner_pos(v) - a) * Vector3(1, 0, 1)
		var t := clampf(((pos - a) * Vector3(1, 0, 1)).dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 1.0)
		if ((a + d * t - pos) * Vector3(1, 0, 1)).length() <= float(w.width) * 0.5 + 0.5:
			return true
	return false


func _height_over(pos: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.5, pos + Vector3.DOWN * 60.0, 0xFFFFFFFF, [car.get_rid()])
	var hit := car.get_world_3d().direct_space_state.intersect_ray(q)
	return 60.0 if hit.is_empty() else pos.y - float(hit.position.y)


func _heading(u: Vector2i, v: Vector2i) -> String:
	var d := _dir(u, v)
	return ["south", "south-east", "east", "north-east", "north", "north-west", "west", "south-west"][posmod(roundi(atan2(d.x, d.z) / (PI / 4.0)), 8)] + "bound"


func _on(drive) -> String:
	return drive.way_name if drive.way_name != "" else "a street"


func _where(p: Vector3) -> String:
	return "x %.0f z %.0f (y %.1f)" % [p.x, p.z, p.y]


## The fault: a wall across the ramp's middle, as a ramp cut short ends.
func _lay_wall(corners: Array) -> void:
	var k := corners.size() / 2
	var u: Vector2i = corners[k - 1]
	var v: Vector2i = corners[k]
	var fwd := _dir(u, v)
	var mid: Vector3 = city.corner_pos(u).lerp(city.corner_pos(v), 0.5)
	mid.y = city.road_height(u, v, mid.x, mid.z) + 1.5
	_wall = StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(30.0, 3.0, 1.0)
	shape.shape = box
	_wall.add_child(shape)
	city.add_child(_wall)
	_wall.global_transform = Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), mid)
	print("DRIVENET break: a wall across %s at %s" % [str(city.way_of(u, v).name) if city.way_of(u, v) != null else "the road", _where(mid)])


func _picture(r: Dictionary) -> void:
	if DisplayServer.get_name() == "headless":
		return
	if me.cam == null:
		me.make_view()
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/drivenet"))
	_shots += 1
	var file := "res://.test/drivenet/%02d_%s.png" % [_shots, str(r.name).validate_filename().replace(" ", "_").left(60)]
	get_viewport().get_texture().get_image().save_png(file)
	print("DRIVENET picture: %s" % file.trim_prefix("res://"))
