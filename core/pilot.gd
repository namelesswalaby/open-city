extends RefCounted
## A pilot for an aircraft the game flies (item 300): the planes overhead (core/flybys.gd), and
## any AI aircraft after them (a police helicopter flies with this too, when there is one: it
## takes a kind with its own speed, wingspan and clearance). It flies a body that is only a
## place, a heading and a speed, so it costs nothing on screen or off.
##
## What it does comes from a study of an older game's random planes overhead, and why they
## crashed into hills, towers and each other. The lessons, each kept here:
##  1. The whole plane is checked, not a dot: every look sweeps its wingspan along the path
##     (strip_top), at spawn and in flight.
##  2. It looks the moment it exists, then every look_every_m metres flown (a faster plane looks
##     more often), as far as look_secs of its speed (a faster one further), from where it will be
##     (its track over the ground, wind and all), not from where its nose points.
##  3. It decides once: having chosen to turn left round something, it turns left until it is
##     clear, never flipping from one check to the next.
##  4. It climbs over, and never turns blind: when turning does not clear the way (a dead end), it
##     climbs above the highest thing near, read from the map, never to a fixed height.
##  5. No take-off in the air: its wheels are checked every step (on_wheels), seen or not, and
##     only a plane on its wheels runs take-off.
##  6. It is never spawned in a tunnel, under water, inside a building or above the ceiling
##     (spawn_fault, core/flybys.gd).
##  7. (The flybys' timer, core/flybys.gd.)
##  8. The wind moves it, and it crabs into the wind to hold its track.
## A crash is only ever on purpose: fail_engine() stops the engine, and the pilot glides to a
## field or a road it can reach and comes down there.

const BuildingDetail := preload("res://core/building_detail.gd")

const GRID := 10.0               # metres: the map of tops is kept on a grid this fine
const TREES := 22.0              # metres allowed above bare land for trees, masts, lamps, a parked lorry
const GEAR := 1.2                # metres: wheels this near the land are on it

## The map of tops: Vector2i (a GRID square) -> metres above the sea of the highest solid thing
## in it (land, a building's roof, trees). Shared by every pilot on one map (top_map()).
static var _tops: Dictionary = {}
static var _tops_city: Object = null
static var _filled: Dictionary = {}      # the city squares already put into _tops
static var _ready: Dictionary = {}       # the city squares whose eight neighbours are in _tops too
static var _built: Dictionary = {}       # Vector2i GRID square -> the highest roof in it (a glide's way down looks at roofs, not the trees allowed)
static var _zones: Dictionary = {}       # Vector2i city square -> metres above the sea a flyby keeps over it (no-fly)
static var _zones_conf: Dictionary = {}

var city: Object
var kind: Dictionary
var pos := Vector3.ZERO
var heading := 0.0               # radians round +y; the nose points along fwd(heading)
var course := 0.0                # the track over the ground it wants
var aim := 0.0                   # the planned path's bearing
var line_at := Vector3.ZERO      # a point on the planned path
var speed := 50.0
var vy := 0.0
var bank := 0.0
var want_alt := 0.0
var wind := Vector3.ZERO
var ceiling := 900.0
var span := 10.0
var clearance := 60.0
var cruise := 150.0
var climb := 0.12
var sink := 0.05
var turn_rate := 0.2             # radians a second
var look_secs := 8.0
var look_every_m := 60.0
var glide := 9.0

var side := 0                    # -1 left, +1 right: the way chosen round what is ahead; 0 when clear
var turned := 0.0                # radians turned on this side since it was chosen
var dead_end := false
var flown_since_look := 0.0
var looks := 0
var first_look_m := -1.0         # metres flown before its first look (0: it looked as it was made)
var flips := 0                   # a side changed while still blocked: lesson 3 says never
var climbs_over := 0             # dead ends met by climbing
var air_takeoffs := 0            # take-off run while not on its wheels: lesson 5 says never
var engine := true
var on_wheels := false
var on_line := false             # its course is the planned line's (tools/flybys.gd measures the wind's drift then)
var touch_at = null              # Vector3: where its wheels met the land, engine stopped
var _final := false              # over its field: holding the heading and putting it down
const STEEP := 3.0               # a glide down may be this many times steeper than its best (flaps, a slip)
var down_at = null               # Vector3: where a failed engine takes it down
var down_kind := ""              # "field" or "road"
var landed := false
var stopped := false
var break_mode := ""             # made faults for tools/flybys.gd: "dot", "late", "flip", "fixed"


func setup(c: Object, k: Dictionary, at: Vector3, bearing: float, conf: Dictionary) -> void:
	city = c
	kind = k
	pos = at
	aim = bearing
	course = bearing
	heading = bearing
	line_at = at
	speed = float(k.get("speed", 50.0))
	span = float(k.get("wingspan", 10.0))
	clearance = float(k.get("clearance", 60.0))
	cruise = float(k.get("cruise", 150.0))
	climb = float(k.get("climb", 0.12))
	sink = float(k.get("sink", 0.05))
	turn_rate = deg_to_rad(float(k.get("turn_deg_s", 10.0)))
	look_secs = float(k.get("look_secs", 8.0))
	look_every_m = float(k.get("look_every_m", 60.0))
	glide = float(k.get("glide", 9.0))
	ceiling = float(conf.get("ceiling", 900.0))
	want_alt = at.y
	top_map(c, conf)
	if break_mode != "late":
		look()                   # lesson 2: it looks the moment it exists


static func fwd(h: float) -> Vector3:
	return Vector3(-sin(h), 0.0, -cos(h))


static func right(h: float) -> Vector3:
	return Vector3(cos(h), 0.0, -sin(h))


static func bearing_of(v: Vector3) -> float:
	return atan2(-v.x, -v.z)


# --- the world as the pilot sees it ---

## Begins (or keeps) the map of tops for this city, and its no-fly squares from the data.
static func top_map(c: Object, conf: Dictionary) -> void:
	if _tops_city == c:
		return
	_tops_city = c
	_tops = {}
	_filled = {}
	_ready = {}
	_built = {}
	_zones = {}
	_zones_conf = conf.get("no_fly", {})
	var blocks: Array = _zones_conf.get("blocks", [])
	var top := float(_zones_conf.get("top", 250.0))
	var cs: float = c.cell_size
	for k: Vector2i in c.cells:
		if blocks.has(str(c.cells[k].get("block_id", ""))):
			_zones[k] = c.height(k.x * cs, k.y * cs) + top
	if bool(_zones_conf.get("bridges", false)):
		for seg in c.road_segments():
			var a: Vector3 = c.corner_pos(seg[0])
			var b: Vector3 = c.corner_pos(seg[1])
			var n := maxi(1, ceili(a.distance_to(b) / 25.0))
			for i in n + 1:
				var p := a.lerp(b, float(i) / n)
				if c.height(p.x, p.z) < float(c.water_level) - 0.5:
					var k := Vector2i(roundi(p.x / cs), roundi(p.z / cs))
					_zones[k] = maxf(float(_zones.get(k, -INF)), float(c.water_level) + top)


## Metres above the sea of the highest solid thing at a point (to GRID metres): land, roofs, trees.
static func top_at(c: Object, x: float, z: float) -> float:
	var cs: float = c.cell_size
	var k := Vector2i(roundi(x / cs), roundi(z / cs))
	if not _ready.has(k):            # (a building near a square's edge reaches into the next: all nine first)
		_ready[k] = true
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				if not _filled.has(k + Vector2i(dx, dz)):
					_fill(c, k + Vector2i(dx, dz))
	var g := Vector2i(floori(x / GRID), floori(z / GRID))
	var t = _tops.get(g)
	if t != null:
		return t
	t = _base(c, g)
	_tops[g] = t
	return t


## The land's highest corner of a GRID square, and trees on it.
static func _base(c: Object, g: Vector2i) -> float:
	var h := maxf(maxf(c.height(g.x * GRID, g.y * GRID), c.height(g.x * GRID + GRID, g.y * GRID)), maxf(c.height(g.x * GRID, g.y * GRID + GRID), c.height(g.x * GRID + GRID, g.y * GRID + GRID)))
	h = maxf(h, c.height(g.x * GRID + GRID * 0.5, g.y * GRID + GRID * 0.5)) + TREES
	return maxf(h, water_top(c, g.x * GRID + GRID * 0.5, g.y * GRID + GRID * 0.5) + 2.0)     # (a lake's or a reservoir's top, over its bed)


## The water's surface over a point (the sea's level where there is none nearer).
static func water_top(c: Object, x: float, z: float) -> float:
	var t: float = c.water_over(Vector3(x, 1.0e5, z))
	return t if t > -1.0e9 else -INF


## Puts a city square's buildings into the map of tops (each as its box turned either way, so a
## turned block is covered), roof and all.
static func _fill(c: Object, k: Vector2i) -> void:
	_filled[k] = true
	if c.cell_at(k) == null:
		return
	var o: Vector3 = c.origin(k)
	var land: Dictionary = c._on_land(k)
	for b in land.get("buildings", []):
		var size: Array = b.get("size", [10, 4, 10])
		var p: Array = b.get("pos", [0, 0, 0])
		var top: float = o.y + float(p[1]) + float(size[1]) + BuildingDetail.roof_height(b, Vector3(size[0], size[1], size[2])) + 1.0
		var r := maxf(float(size[0]), float(size[2])) * 0.5 + 2.0
		var cx: float = o.x + float(p[0])
		var cz: float = o.z + float(p[2])
		for gx in range(floori((cx - r) / GRID), floori((cx + r) / GRID) + 1):
			for gz in range(floori((cz - r) / GRID), floori((cz + r) / GRID) + 1):
				var g := Vector2i(gx, gz)
				var have = _tops.get(g)
				if have == null:
					have = _base(c, g)
				if top > have:
					_tops[g] = top
				if top > float(_built.get(g, -INF)):
					_built[g] = top


## The highest no-fly top within the zones' margin of a point, or -INF.
static func zone_top(c: Object, x: float, z: float) -> float:
	if _zones.is_empty():
		return -INF
	var cs: float = c.cell_size
	var m := float(_zones_conf.get("margin", 100.0)) + cs * 0.5
	var out := -INF
	var reach := ceili(m / cs)
	var k0 := Vector2i(roundi(x / cs), roundi(z / cs))
	for dx in range(-reach, reach + 1):
		for dz in range(-reach, reach + 1):
			var k := k0 + Vector2i(dx, dz)
			var t = _zones.get(k)
			if t != null and absf(x - k.x * cs) <= m and absf(z - k.y * cs) <= m:
				out = maxf(out, t)
	return out


## Lesson 1: the highest thing under the whole plane along a strip, from `from` along `dir` for
## `length` metres, as wide as the wings. Sampled every half GRID along and at most GRID across.
func strip_top(from: Vector3, dir: Vector3, length: float, half: float = -1.0) -> float:
	if half < 0.0:
		half = span * 0.5
	var side_v := Vector3(dir.z, 0.0, -dir.x).normalized() * -1.0
	var across := 0 if break_mode == "dot" else ceili(half / GRID)
	var out := -INF
	var n := maxi(1, ceili(length / (GRID * 0.5)))
	for i in n + 1:
		var p := from + dir * (length * i / n)
		for j in range(-across, across + 1):
			var q := p + side_v * (half * j / maxf(1.0, across))
			out = maxf(out, top_at(city, q.x, q.z))
	return out


## The first no-fly square along a strip at a height, as metres along it; INF when none.
func zone_along(from: Vector3, dir: Vector3, length: float, at_alt: float) -> float:
	var n := maxi(1, ceili(length / 25.0))
	for i in n + 1:
		var d := length * i / n
		var p := from + dir * d
		if zone_top(city, p.x, p.z) > at_alt - clearance * 0.5:
			return d
	return INF


# --- flying ---

func ground_vel() -> Vector3:
	return fwd(heading) * speed + wind


func step(dt: float) -> void:
	if stopped:
		return
	_wheels()                    # lesson 5: every step, seen or not
	if on_wheels:
		_roll(dt)
		return
	flown_since_look += speed * dt
	if break_mode == "late" and first_look_m < 0.0 and flown_since_look < 700.0:
		pass
	elif looks == 0 or flown_since_look >= look_every_m:
		look()
	_fly(dt)
	if not engine and pos.y - land_under() <= GEAR:
		pos.y = land_under()                     # (the wheels meet the land: down)
		on_wheels = true
		touch_at = pos


## The highest land under any part of it: its middle, wingtips, nose and tail.
func land_under() -> float:
	var r := right(heading) * span * 0.5
	var f := fwd(heading) * span * 0.35
	var h: float = city.height(pos.x, pos.z)
	for q: Vector3 in [pos + r, pos - r, pos + f, pos - f]:
		h = maxf(h, city.height(q.x, q.z))
	return h


## How high a glide's way down must keep at a point: over a roof by 3 m, over the land by 2.
func low_top_at(x: float, z: float) -> float:
	top_at(city, x, z)
	return maxf(maxf(float(_built.get(Vector2i(floori(x / GRID), floori(z / GRID)), -INF)) + 3.0, city.height(x, z) + 2.0), water_top(city, x, z) + 2.0)


## Lesson 2: where it will be is along its track over the ground, wind and all.
func look() -> void:
	if first_look_m < 0.0:
		first_look_m = flown_since_look
	looks += 1
	flown_since_look = 0.0
	var gv := ground_vel()
	var track := gv.normalized() if gv.length() > 1.0 else fwd(heading)
	var reach := speed * look_secs
	if not engine:
		_look_gliding(track, reach)
		return
	# Way round a no-fly square (lessons 3 and 4).
	var zone_d := zone_along(pos, track, reach, want_alt)
	if zone_d < INF and not dead_end:
		if side == 0 or break_mode == "flip":
			var was := side
			side = _clearer_side(reach)
			if was != 0 and was != side:
				flips += 1
			turned = 0.0
		if turned > PI * 0.75 or zone_d < speed * 3.0:
			_climb_over(reach)
	elif zone_d >= INF:
		side = 0
		turned = 0.0
		dead_end = false
	# The highest thing under its wings ahead: climb to clear it, never turn blind (lesson 4).
	var need := strip_top(pos, track, reach) + clearance
	var under := strip_top(pos, track, minf(reach, speed * 3.0))
	var steepest := need - pos.y
	if steepest > climb * reach * 0.8:
		_climb_over(reach)
		need = maxf(need, want_alt)
	var cruise_alt := under + cruise - TREES
	want_alt = minf(maxf(need, maxf(cruise_alt, want_alt if dead_end else -INF)), ceiling)
	if break_mode == "fixed":
		want_alt = cruise          # (made fault: a fixed height above the sea, lower than a hill)
	if dead_end and zone_d >= INF and steepest < 0.0:
		dead_end = false
	# Back to the planned path when the way along it is clear.
	on_line = false
	if side == 0:
		var back := _back_to_line()
		if zone_along(pos, fwd(back), reach, want_alt) >= INF:
			course = back
			on_line = true


## Lesson 4: a dead end is climbed out of, above the highest thing near, read from the map.
func _climb_over(reach: float) -> void:
	climbs_over += 1 if not dead_end else 0
	dead_end = true
	if break_mode == "fixed":
		want_alt = 80.0
		return
	var high := -INF
	for a in 8:
		high = maxf(high, strip_top(pos, fwd(a * TAU / 8.0), reach, span * 0.5))
	var zt := -INF
	for a in 8:
		var p := pos + fwd(a * TAU / 8.0) * reach * 0.5
		zt = maxf(zt, zone_top(city, p.x, p.z))
	want_alt = minf(maxf(maxf(high + clearance, zt + clearance), want_alt), ceiling)


func _clearer_side(reach: float) -> int:
	var best := -1
	var best_d := -1.0
	for s in [-1, 1]:
		var d := zone_along(pos, fwd(course - s * 0.6), reach, want_alt)     # (side -1 is left: a bigger bearing)
		if d > best_d + 1.0:
			best_d = d
			best = s
	return best


## Steers back onto the planned line: the course is the path's bearing, bent towards the line by
## how far it has drifted (by the wind, or round something).
func _back_to_line() -> float:
	var r := right(aim)
	var off := (pos - line_at).dot(r)
	return aim + clampf(off / 600.0, -0.5, 0.5)


func _fly(dt: float) -> void:
	if side != 0 and engine:
		var step_a := turn_rate * dt * side
		course -= step_a
		turned += absf(step_a)
	# Lesson 8: the heading that holds the course over the ground, crabbed into the wind.
	var cross := wind.dot(right(course))
	var crab := asin(clampf(cross / maxf(speed, 1.0), -0.6, 0.6))
	var want_h := course + crab
	var diff := wrapf(want_h - heading, -PI, PI)
	var turn := clampf(diff, -turn_rate * dt * 1.5, turn_rate * dt * 1.5)
	heading = wrapf(heading + turn, -PI, PI)
	var most_bank := 0.6 if engine else clampf((pos.y - city.height(pos.x, pos.z)) / span * 0.3, 0.0, 0.6)     # (wings kept level near the land)
	bank = lerpf(bank, clampf(-diff * 2.0, -most_bank, most_bank), minf(1.0, dt * 2.0))
	bank = clampf(bank, -most_bank, most_bank)
	if engine:
		var err := want_alt - pos.y
		vy = clampf(err * 0.3, -sink * speed, climb * speed)
	else:
		# A straight line down to the field it picked (checked clear in _pick_down): as steep as
		# its height over the field and the distance left say, within what it can glide.
		vy = -speed / glide
		if down_at != null:
			var to: Vector3 = down_at - pos
			to.y = 0.0
			var gs := maxf(10.0, ground_vel().length())
			if to.length() < 25.0 or _final:
				_final = true
				vy = -speed * STEEP / glide
			else:
				course = bearing_of(to)
				vy = -clampf(gs * (pos.y - down_at.y) / to.length(), speed / glide, speed * STEEP / glide)
	pos += fwd(heading) * speed * dt + wind * dt + Vector3.UP * vy * dt
	if pos.y > ceiling:
		pos.y = ceiling


## Lesson 5: the wheels, every step.
func _wheels() -> void:
	on_wheels = pos.y - land_under() <= GEAR


func _roll(dt: float) -> void:
	if engine and not landed:
		_take_off(dt)
		return
	if not landed:
		landed = true
		if touch_at == null:
			touch_at = pos
		vy = 0.0
	speed = maxf(0.0, speed - 12.0 * dt)
	pos += fwd(heading) * speed * dt
	bank = 0.0
	pos.y = land_under()
	if speed <= 0.0:
		stopped = true


## Only a plane on its wheels takes off (lesson 5): the run and the climb away.
func _take_off(dt: float) -> void:
	if not on_wheels:
		air_takeoffs += 1
		return
	pos += fwd(heading) * speed * dt
	pos.y = city.height(pos.x, pos.z) + GEAR + 0.5 + climb * speed * dt
	want_alt = maxf(want_alt, pos.y + cruise)


# --- an engine that fails, on purpose ---

## The engine stops: the pilot picks a field it can glide to, and goes there. False (and the
## engine kept) when there is none in reach: a failure is only ever chosen where it can end well.
func fail_engine(fields: Array) -> bool:
	_fields = fields
	_pick_down(fields)
	if down_at == null:
		return false
	engine = false
	side = 0
	dead_end = false
	speed *= 0.8
	return true


func _pick_down(fields: Array) -> void:
	var agl: float = pos.y - city.height(pos.x, pos.z)
	var reach := maxf(150.0, agl * glide * 0.75)
	var cs: float = city.cell_size
	var best = null
	var best_d := INF
	var k0 := Vector2i(roundi(pos.x / cs), roundi(pos.z / cs))
	var r := ceili(reach / cs)
	var ahead := fwd(heading)
	for dx in range(-r, r + 1):
		for dz in range(-r, r + 1):
			var k := k0 + Vector2i(dx, dz)
			var p := Vector3(k.x * cs, 0.0, k.y * cs)
			var d := Vector2(p.x - pos.x, p.z - pos.z).length()
			if d > reach:
				continue
			var what := _down_kind(k, fields)
			if what == "":
				continue
			p.y = city.height(p.x, p.z)
			if not approach_clear(p):
				continue
			var cost := d - (p - pos).normalized().dot(ahead) * 150.0
			if cost < best_d:
				best_d = cost
				best = p
				down_kind = what
	down_at = best
	_final = false
	if best != null:
		course = bearing_of(best - pos)


## Can it glide in a straight line from here to land at p, roll out and stop, touching nothing?
## The slope must lie between a little steeper than its best glide and STEEP times that; the line
## must keep over every roof and the land (low_top_at) across the wings; the roll (some 80 m on)
## must have no roof and fairly level land.
func approach_clear(p: Vector3) -> bool:
	var flat := Vector3(p.x - pos.x, 0.0, p.z - pos.z)
	var d := flat.length()
	if d < 60.0:
		return false
	var slope := (pos.y - p.y) / d
	var dir := flat / d
	var gs := maxf(speed * 0.3, speed + wind.dot(dir))      # (into the wind its ground runs short: a steeper line for the same glide)
	var flattest := speed / glide / gs
	if slope < flattest * 1.4 or slope > flattest * STEEP * 0.85:
		return false
	var side_v := Vector3(-dir.z, 0.0, dir.x) * span * 0.5
	var n := ceili(d / 10.0)
	for i in n:
		var u := float(i) / n
		var q := pos.lerp(p, u)
		for j in [-1.0, 0.0, 1.0]:
			var w: Vector3 = q + side_v * j
			if low_top_at(w.x, w.z) > q.y - (0.0 if u > 0.9 else 3.0):
				return false
	for i in 12:
		var q := p + dir * (i * 8.0 - 8.0)
		for j in [-1.0, 0.0, 1.0]:
			var w: Vector3 = q + side_v * j
			var land: float = city.height(w.x, w.z)
			if float(_built.get(Vector2i(floori(w.x / GRID), floori(w.z / GRID)), -INF)) > -INF or absf(land - p.y) > 6.0 or water_top(city, w.x, w.z) > land - 0.3:
				return false
	return true


## "field" or "road" if a failed engine may come down in square k, else "".
func _down_kind(k: Vector2i, fields: Array) -> String:
	var cell = city.cell_at(k)
	if cell == null:
		return ""
	if fields.has(str(cell.get("block_id", ""))):
		return "field"
	if city.has_method("is_open_country") and city.is_open_country(k):
		var cs: float = city.cell_size
		if city.height(k.x * cs, k.y * cs) > water_top(city, k.x * cs, k.y * cs) + 0.5:
			return "field"
	return ""


func _look_gliding(track: Vector3, reach: float) -> void:
	if down_at == null:
		return
	var to: Vector3 = down_at - pos
	to.y = 0.0
	if _final or to.length() < 120.0:
		return
	if not approach_clear(down_at):     # (the wind has carried it off the line: another field, if one)
		var was = down_at
		_pick_down(_fields)
		if down_at == null:
			down_at = was


var _fields: Array = []
