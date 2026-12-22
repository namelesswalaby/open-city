extends Node
## Check (item 300): planes overhead, flown by a pilot that sees what is ahead (core/pilot.gd,
## core/flybys.gd, mods/base/traffic/air.json). The pilots are flown with no frames between steps
## (they are only a place, a heading and a speed), with the wind at full, and every step is judged
## by this tool's own look at the map, not the pilot's: the plane's wingtips, nose and tail
## against the land, each building's box and the water.
##   F0 wings    a strip swept beside a made mast: the wingtip sees it, the middle does not (lesson 1)
##   F1 flights  500 flybys over the city's centre, the highest hills and the quarry town, the
##               engine failed on purpose on every 25th small plane:
##               no plane touches land, a building or water but those chosen; none begins inside
##               anything, under water, in a tunnel or over the ceiling; each looks as it is made
##               (lesson 2), never flips its side (3), meets dead ends by climbing (4), never runs a
##               take-off in the air (5); with the wind it holds its line (8); a chosen one glides
##               down in a field and rolls to a stop there
##   F2 timer    held while indoors, raised to 8 s on leaving, kept with the world (lesson 7)
##   F3 frames   two in the air cost under 0.3 ms a frame (their own time, without drawing)
##     -- --host --flybys --port=24661
##     ... --flybys-break=dot     the wings unswept: F0 must FAIL
##     ... --flybys-break=fixed   a fixed height lower than the hills: F1 must FAIL
##     ... --flybys-break=late    the first look only after 700 m: F1 must FAIL
##     ... --flybys-break=spawn   a fixed low start, unchecked: F1 must FAIL
##     ... --flybys-break=nokeep  the answers not kept: F4 must FAIL
##     ... --flybys-break=timer   the timer runs down indoors: F2 must FAIL
##     ... --flybys-break=climbline  starts whose line meets land too steep to climb allowed (item 804): F1 must FAIL
## Ends FLYBYS: PASS or FLYBYS: FAIL (n).

const Pilot := preload("res://core/pilot.gd")
const Weather := preload("res://core/weather.gd")

const DT := 0.1
const COUNT := 500
const MOST_S := 420.0

var main: Node
var fb: Node
var city: Node
var failed := 0
var brk := ""
var _boxes: Dictionary = {}      # city square -> [[centre, half sizes, top]] (this tool's own look)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--flybys-break="):
			brk = a.get_slice("=", 1)
	fb = main.flybys
	city = main.city
	fb.clear()
	fb.due = 1.0e9
	fb.visuals = false
	fb.wind_override = 1.0
	fb.break_mode = brk
	if brk == "nokeep":
		fb.keep_secs = 0.0
	fb.rng.seed = 300
	await get_tree().physics_frame
	_wings()
	_flights()
	await _timer()
	await _frames()
	await _asks()
	print("FLYBYS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("FLYBYS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0


# --- F0 ---

func _wings() -> void:
	var p = Pilot.new()
	p.city = city
	p.span = 10.4
	p.break_mode = brk
	Pilot.top_map(city, fb.conf)
	var at := Vector3(3105.0, 0.0, 2105.0)        # (the middle of a GRID square, out in the country)
	var base := Pilot.top_at(city, at.x, at.z)
	var g := Vector2i(floori(at.x / Pilot.GRID), floori(at.z / Pilot.GRID))
	Pilot._tops[g] = base + 300.0                  # a made mast in that one square
	var beside: float = p.strip_top(at + Vector3(Pilot.GRID, 0.0, -60.0), Vector3(0, 0, 1), 120.0)
	Pilot._tops.erase(g)
	_check("a strip swept with its middle a square beside a 300 m mast sees the mast under a wingtip (%.0f m over the land's %.0f)" % [beside - base, base], beside > base + 250.0)


# --- F1 ---

func _places() -> Array:
	var cs: float = city.cell_size
	var high := Vector3.ZERO
	var best := -INF
	for x in range(-120, 121, 3):
		for z in range(-120, 121, 3):
			var h: float = city.height(x * cs, z * cs)
			if h > best and city.cell_at(Vector2i(x, z)) != null:
				best = h
				high = Vector3(x * cs, h, z * cs)
	return [["city", Vector3(-250.0, 0.0, -450.0)], ["hills", high], ["quarry", Vector3(73.5 * cs, 0.0, 53.0 * cs)]]


func _flights() -> void:
	var places := _places()
	var kinds: Array = fb.conf.get("kinds", {}).keys()
	var hits: Array = []
	var bad_spawns: Array = []
	var late_looks := 0
	var flips := 0
	var air_takeoffs := 0
	var climbs := 0
	var refused := 0
	var chosen := 0
	var down_ok := 0
	var down_bad: Array = []
	var drift_most := 0.0
	var line_held := 0
	var crabs := 0.0
	var made := 0
	var highest_land := 0.0
	var began := Time.get_ticks_msec()
	for i in COUNT:
		var place: Array = places[i % places.size()]
		var near: Vector3 = place[1]
		var kind: String = "small" if i % 3 != 2 or not kinds.has("airliner") else "airliner"
		var force := 1 if (kind == "small" and i % 25 == 7) else 0
		var f: Dictionary = fb.spawn_near(near, kind, force)
		if f.is_empty():
			refused += 1
			continue
		made += 1
		var p = f["pilot"]
		var sf := _touch(p, true)
		if sf != "":
			bad_spawns.append("%s %s #%d at %s: %s" % [place[0], kind, i, str(p.pos.round()), sf])
		if p.first_look_m != 0.0:
			late_looks += 1
		var wind: Vector3 = fb.wind_now()
		var t := 0.0
		var hit := ""
		var detoured := false
		while t < MOST_S:
			fb.advance(f, DT, wind)
			t += DT
			highest_land = maxf(highest_land, city.height(p.pos.x, p.pos.z))
			# (the wind's own drift: only a flight that has never left its line for anything else)
			if not p.engine or not p.on_line or p.side != 0 or p.climbs_over > 0:
				detoured = true
			if not detoured and t > 10.0:
				drift_most = maxf(drift_most, absf((p.pos - p.line_at).dot(Pilot.right(p.aim))))
				crabs = maxf(crabs, absf(wrapf(p.heading - p.course, -PI, PI)))
				line_held += 1
			if p.stopped:
				break
			var w := _touch(p, false)
			if w != "" and hit == "":
				hit = w
				hits.append("%s %s #%d at %s after %.0f s%s: %s" % [place[0], kind, i, str(p.pos.round()), t, (" (engine failed, going down at %s, final %s, wheels %s, land under %.1f, land here %.1f, heading %.2f)" % [str(p.down_at), str(p._final), str(p.on_wheels), p.land_under(), city.height(p.pos.x, p.pos.z), p.heading]) if not p.engine else "", w])
				break
			if Vector2(p.pos.x - near.x, p.pos.z - near.z).length() > float(fb.conf.get("gone", 2600.0)) and t > 30.0:
				break
		flips += p.flips
		air_takeoffs += p.air_takeoffs
		climbs += p.climbs_over
		if f["failed"]:
			chosen += 1
			var at: Vector3 = p.touch_at if p.touch_at != null else p.pos
			var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
			var landed_in: String = p._down_kind(k, fb.conf.get("land_on", ["base:field", "base:farm", "base:moor", "base:sports_ground", "base:airfield"]))
			if p.landed and p.stopped and landed_in != "" and hit == "":
				down_ok += 1
			else:
				down_bad.append("#%d at %s: landed %s, in '%s', stopped %s, %s" % [i, str(p.pos.round()), str(p.landed), landed_in, str(p.stopped), hit])
		fb.flying.erase(f)
	print("FLYBYS %d flybys made in %.1f s (%d refused starts in all, %d with no start at all), highest land flown over %.0f m, %d dead ends climbed" % [made, (Time.get_ticks_msec() - began) / 1000.0, int(fb.stats["refused"]), refused, highest_land, climbs])
	for h in hits.slice(0, 8):
		print("FLYBYS   hit: ", h)
	for h in bad_spawns.slice(0, 8):
		print("FLYBYS   begun inside: ", h)
	for h in down_bad.slice(0, 8):
		print("FLYBYS   chosen one: ", h)
	_check("%d of %d flybys begun (a start refused is tried again elsewhere)" % [made, COUNT], made >= COUNT * 0.95)
	_check("no plane touched land, a building or water but those chosen to (%d did)" % hits.size(), hits.is_empty())
	_check("none began inside anything, under water, in a tunnel or over the ceiling (%d did)" % bad_spawns.size(), bad_spawns.is_empty())
	_check("each looked the moment it was made (%d did not)" % late_looks, late_looks == 0)
	_check("none flipped the side it chose round a no-fly square (%d flips)" % flips, flips == 0)
	_check("no take-off logic ran in the air (%d times)" % air_takeoffs, air_takeoffs == 0)
	_check("with a %.0f m/s wind each crabbed into it (most %.1f degrees) and held its line within 150 m (most %.0f m, over %d steps of flights that kept to their line)" % [fb.wind_now().length(), rad_to_deg(crabs), drift_most, line_held], crabs > deg_to_rad(3.0) and drift_most < 150.0 and line_held > 1000)
	_check("the engines chosen to fail did (%d of %d small ones asked)" % [chosen, COUNT / 25], chosen >= COUNT / 25 / 2)
	_check("each chosen one glided down in a field and rolled to a stop there (%d of %d)" % [down_ok, chosen], down_ok == chosen and chosen > 0)


## This tool's own judgement of a plane's place: "" when nothing of it is in anything.
func _touch(p, at_spawn: bool) -> String:
	if p.pos.y > float(fb.conf.get("ceiling", 900.0)) + 0.5:
		return "over the ceiling"
	if not (city.under_at(p.pos) as Dictionary).is_empty():
		return "in a tunnel"
	var r: Vector3 = Pilot.right(p.heading)
	var f: Vector3 = Pilot.fwd(p.heading)
	var half: float = p.span * 0.5
	var tips := [p.pos, p.pos + r * half + Vector3.UP * sin(p.bank) * half, p.pos - r * half - Vector3.UP * sin(p.bank) * half, p.pos + f * half * 0.7, p.pos - f * half * 0.7]
	var down_ok: bool = not p.engine and (p.on_wheels or p.landed)
	for q: Vector3 in tips:
		var land: float = city.height(q.x, q.z)
		if q.y < land - 0.3 and not down_ok:
			return "in the land (%.1f m under it)" % (land - q.y)
		if city.water_over(q) > q.y + 0.1 and not down_ok:
			return "in water"
		for b in _boxes_at(q):
			var c: Vector3 = b[0]
			var h: Vector3 = b[1]
			if absf(q.x - c.x) <= h.x and absf(q.z - c.z) <= h.z and q.y <= b[2] and q.y >= c.y - 1.0:
				return "inside a building (its top %.0f m, the plane at %.0f m)" % [b[2], q.y]
	if at_spawn and p.pos.y - city.height(p.pos.x, p.pos.z) < 30.0:
		return "begun %.0f m over the land" % (p.pos.y - city.height(p.pos.x, p.pos.z))
	return ""


## The building boxes of a point's square, as the map has them (walls' height, no roof: the
## tool's own reading, not the pilot's map of tops).
func _boxes_at(q: Vector3) -> Array:
	var cs: float = city.cell_size
	var k := Vector2i(roundi(q.x / cs), roundi(q.z / cs))
	if not _boxes.has(k):
		var out: Array = []
		if city.cell_at(k) != null:
			var o: Vector3 = city.origin(k)
			for b in city._on_land(k).get("buildings", []):
				var size: Array = b.get("size", [10, 4, 10])
				var pos: Array = b.get("pos", [0, 0, 0])
				var hw := maxf(float(size[0]), float(size[2])) * 0.5
				out.append([o + Vector3(float(pos[0]), float(pos[1]), float(pos[2])), Vector3(hw, 0, hw), o.y + float(pos[1]) + float(size[1])])
		_boxes[k] = out
	return _boxes[k]


# --- F2 ---

func _timer() -> void:
	# (stand in open country outside every no-fly square: the region's spawn is beside base:towers)
	var me: Node3D = main.local_player()
	var was_at: Vector3 = me.global_position
	me.global_position = Vector3(3105.0, Pilot.top_at(city, 3105.0, 2105.0) + 1.0, 2105.0)
	_check("the timer's spot is open sky outside every no-fly zone", Pilot.zone_top(city, 3105.0, 2105.0) == -INF and Weather.open_at(me.global_position + Vector3.UP) >= 0.5)
	fb.break_mode = brk
	fb.due = 5.0
	fb.hold_test = "indoors"
	await _wait(3.0)
	var held: float = fb.due
	fb.hold_test = ""
	await get_tree().physics_frame
	await get_tree().physics_frame
	var out: float = fb.due
	_check("the timer is held indoors (5.0 s before 3 s inside, %.2f s after)" % held, absf(held - 5.0) < 0.05)
	_check("on leaving the door the next is at least 8 s off (%.2f s)" % out, out > 7.5)
	fb.due = 123.0
	var k: Dictionary = fb.kept()
	fb.due = 1.0
	fb.keep_from(k)
	_check("the timer is kept with the world (%s read back as %.1f)" % [str(k), fb.due], absf(fb.due - 123.0) < 0.1)
	var d := {}
	main._keep_world(d)
	_check("the world's file carries it (\"flybys\" %s)" % str(d.get("flybys")), d.get("flybys") is Dictionary)
	fb.due = 1.0e9
	me.global_position = was_at


# --- F4: the weather is asked for at most three times a second ---

func _asks() -> void:
	fb.clear()
	fb.wind_override = -1.0
	fb.weather_asks = 0
	await _wait(4.0)
	var per_s: float = fb.weather_asks / 4.0
	fb.wind_override = 1.0
	_check("the weather and the hold are asked for %.1f times a second (at most 3)" % per_s, per_s <= 3.0)


# --- F3 ---

func _frames() -> void:
	fb.break_mode = ""
	fb.visuals = true
	fb.clear()
	var me: Node3D = main.local_player()
	fb.cost_usec = 0
	fb.cost_frames = 0
	var t0 := Time.get_ticks_usec()
	await _wait(2.0)
	var none_ms := (Time.get_ticks_usec() - t0) / 1000.0 / 120.0
	var a: Dictionary = fb.spawn_near(me.global_position, "small", 0)
	var b: Dictionary = fb.spawn_near(me.global_position, "airliner" if fb.conf.get("kinds", {}).has("airliner") else "small", 0)
	fb.cost_usec = 0
	fb.cost_frames = 0
	t0 = Time.get_ticks_usec()
	await _wait(4.0)
	var two_ms := (Time.get_ticks_usec() - t0) / 1000.0 / 240.0
	var own: float = fb.cost_usec / 1000.0 / maxf(1.0, fb.cost_frames)
	var drawn: int = 0
	for f in fb.flying:
		if f["node"] != null and (f["node"] as Node3D).get_child_count() > 0:
			drawn += 1
	print("FLYBYS frames: %.2f ms a frame with none, %.2f ms with two (headless: nothing drawn, so this is scripts and physics)" % [none_ms, two_ms])
	_check("two in the air (%d begun, %d dressed) cost %.3f ms a frame of their own" % [fb.flying.size(), drawn, own], not a.is_empty() and not b.is_empty() and own < 0.3)
	fb.clear()
