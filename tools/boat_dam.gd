extends Node
## Development tool: boats and swimmers at the mill's dam on the Wend (P43, Iteration 320).
##     -- --host --boatdam --map=base:region --port=24611       (--boatdam-log: the hull's log at the crest too)
##     -- --host --boatdam --map=base:region --boatdam-break   the pool's sheet holds nothing (as before
##                                                              P43): D1, D2, D3 and D6 must FAIL
## The set at the falls (mods/base/blocks/mill_falls.tscn) draws a pool behind its dam, 2.62 m over
## the set's zero, where the river below stands 0.3 m over it. Its sheet is a piece with the metadata
## "water_level", which core/held_water.gd makes water. Keeps the square built (as tools/mill_place.gd
## does), then:
##   D1 the pool is water at its sheet's height, and the creek below the dam is still the river's
##   D2 a person put in the pool swims at the pool's surface (not on its bed under the sheet)
##   D3 a motorboat put on the pool floats there at its draft
##   D4 driven downstream at the dam at full throttle: its crest is 0.08 m over the pool (a weir), so
##      either the dam stops it (lifted under 0.6 m, at rest against it, the throttle open) or it goes
##      over and lands in the creek below, afloat and the right way up; never perched on the crest
##   D5 driven across the pool at a bank at full throttle, it stays in the water, upright
##   D6 E out of the boat on the pool: the driver swims at the pool's surface
##   D7 the inlet rises continuously and can be crossed under power without capsizing.
##   D8 at full throttle over the pool, it goes over the weir every time: nine drives down the boats' channel, at
##      its middle and up to 5 m either side, each ending below it afloat and upright, and four more along the crest (card Q10; D4 alone also
##      takes a boat the dam stops). --boatdam-break=bow gives the boat its old square bow: D8 and D9's
##      first line must FAIL (that run stops there)
##   D9 the motorboat's box is cut under its front end by its file's own numbers and square at its stern
##      (--boatdam-break=stern turns it about: must FAIL); that slope is its own: the houseboat's box is still a box, a car's still
##      cut the same at both its ends
##   D10 nine starts near the dam, over the crest every time and in the water every time. How many ended upright is
##      a line of its own, BOATDAM RATE, and not judged: from 4.7 m off it comes down on the dam's own ledge and turned
##      over once in 15 (Iteration 1097). --boatdam-rate=N measures that start N times and nothing after D3
## Then prints the depth below the dam.
## Ends with BOATDAM: PASS or FAIL.

const ID := "base:motorboat"
const CELL := Vector2i(-64, -67)
const POOL := 2.62                 # the pool's sheet over the set's zero (mods/base/sets/mill_falls.tscn)
const TAIL := 0.3                  # the creek below the dam
const Buoyancy := preload("res://core/buoyancy.gd")
const RAKED := "if rake is Array and rake.size() >= 2 else"
const HeldWater := preload("res://core/held_water.gd")

var main: Node
var me: Node3D
var city: Node
var failed := 0
var zero := Vector3.ZERO
var along := Vector3.FORWARD
var across := Vector3.RIGHT
var _spawned: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	if "--boatdam-break=bow" in OS.get_cmdline_user_args():      # (made fault, put into the running script from here: the game's own code has no switch for it)
		var hull: GDScript = load("res://core/vehicle.gd")
		_say(hull.source_code.contains(RAKED), "the made fault finds its place: %s" % RAKED)
		hull.source_code = hull.source_code.replace(RAKED, "if false else")
		_say(hull.reload(true) == OK, "the made fault is in")
	Hooks.on("entity_spawned", func(info): _spawned.append(info["entity"]))
	if "--boatdam-break" in OS.get_cmdline_user_args():
		HeldWater.off = true
		print("BOATDAM --boatdam-break: the pool's sheet holds nothing")

	# The square kept built, as a far guest would; the player taken there so that it stays near.
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 90000 and not (city.is_loaded(CELL) and city.is_live(CELL)):
		await get_tree().process_frame
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var set_node: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	if set_node == null:
		_say(false, "the mill's set stands on its square (%.0f s)" % ((Time.get_ticks_msec() - began) / 1000.0))
		_end()
		return
	zero = set_node.global_position
	along = set_node.global_basis.z.normalized()
	across = set_node.global_basis.x.normalized()
	var pool_y := zero.y + POOL
	var mid := _at(8.0, -45.0)
	_stand(Vector3(mid.x, pool_y + 0.5, mid.z))
	await _wait(3.0)

	# D1: the pool is water at its sheet; below the dam the river's.
	var w_pool: float = city.water_at(mid.x, mid.z)
	var below := _at(0.0, 25.0)
	var w_below: float = city.water_at(below.x, below.z)
	var bed: float = city.height(mid.x, mid.z)
	_say(absf(w_pool - pool_y) < 0.05 and absf(w_below - (zero.y + TAIL)) < 0.05 and bed < pool_y - 1.5,
		"D1 the pool is water at %.2f (its sheet %.2f; %d sheet(s) held), its bed %.2f there (%.1f m deep); below the dam the water is %.2f (the creek %.2f)" % [
			w_pool, pool_y, HeldWater.count(), bed, w_pool - bed, w_below, zero.y + TAIL])

	# D2: a person in the pool swims at its surface.
	_stand(Vector3(mid.x, pool_y - 0.3, mid.z))
	await _wait(3.0)
	var float_at := float((JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/movement/on_foot.json")) as Dictionary)["swim"]["float"])
	_say(me.stance == "swim" and absf(pool_y - me.global_position.y - float_at) < 0.25,
		"D2 a person put in the pool is '%s', their feet %.2f m under the pool's sheet (a swimmer floats with them %.2f under; the bed %.1f m under it)" % [me.stance, pool_y - me.global_position.y, float_at, pool_y - bed])

	# D3: a boat on the pool floats at its draft.
	var v := await _boat(mid, along)
	await _wait(6.0)
	var b: Dictionary = v.boat
	var bottom: float = v.global_position.y + float(b["hull"][0].y)
	_say(absf(pool_y - bottom - float(b["draft"])) < 0.08 and float(v.afloat_stats.get("wet", 0.0)) > 0.5,
		"D3 a motorboat on the pool floats with its bottom %.2f m under the pool's sheet (draft %.2f), %.0f%% of its hull wet" % [
			pool_y - bottom, b["draft"], 100.0 * float(v.afloat_stats.get("wet", 0.0))])
	var rest_y: float = v.global_position.y

	# D4: at the dam, full throttle downstream.
	_put(v, _at(-12.0, -70.0), along, rest_y)
	await _wait(1.0)
	_stand(v.to_global(Vector3(-2.6, 0.5, 0.0)))
	await _wait(0.5)
	me._use()
	await _wait(0.8)
	if not (me.vehicle == v and v.driver_id == 1):
		_say(false, "D4 the host gets in to drive (in %s)" % [me.vehicle])
		_end()
		return
	if "--boatdam-break=bow" in OS.get_cmdline_user_args() or "--boatdam-break=stern" in OS.get_cmdline_user_args():
		await _weir(v, rest_y, [0.0, 3.0])           # (a fault in the bow: the lines that guard it, and no more of the ten minutes)
		_bow(v)
		_end()
		return
	var health0: float = v.health
	me.auto_drive = Vector3(1, 0, 0)
	var furthest := -INF
	var rise := 0.0
	var fastest := 0.0
	var upright := 1.0
	var over_at := -1.0
	var log: Array = []               # ten times a second (printed: all of it if D4 fails, else its last five seconds with --boatdam-log)
	for i in 60 * 18:
		await get_tree().physics_frame
		if i % 6 == 0:
			log.append(_hull_line(v, i / 60.0))
		var z: float = (v.global_position - zero).dot(along)
		furthest = maxf(furthest, z)
		if z > 3.0 and over_at < 0.0:
			over_at = i / 60.0
			me.auto_drive = Vector3(0, 0, 0)         # (over the weir: hands off, to see how it lands)
		if over_at < 0.0:
			rise = maxf(rise, v.global_position.y - rest_y)
		fastest = maxf(fastest, v.linear_velocity.length())
		upright = minf(upright, v.global_basis.y.dot(Vector3.UP))
	var speed: float = v.linear_velocity.length()
	var end_z: float = (v.global_position - zero).dot(along)
	var end_up: float = v.global_basis.y.dot(Vector3.UP)
	var wet := float(v.afloat_stats.get("wet", 0.0))
	# The crest stands 0.08 m over the pool (a weir, the falls pour over it): stopped against it, or over
	# it and down into the creek, afloat and the right way up, are both fair. Perched on the crest, or
	# upside down, or out of the water, is not.
	var stopped := over_at < 0.0 and furthest < 0.0 and rise < 0.6 and speed < 1.0
	var went_over := over_at >= 0.0 and end_z > 3.0 and wet > 0.5 and end_up > 0.9
	_say((stopped or went_over) and fastest > 8.0,
		"D4 at the dam at full throttle (up to %.1f m/s): %s; leaned to %.0f degrees at most on the way, %.0f at the end, %.0f%% of its hull wet, %.2f m/s; health %.0f of %.0f" % [
			fastest, ("stopped against it, its middle %.1f m short of the crest's line, lifted %.2f m at most" % [-furthest, rise]) if over_at < 0.0
				else ("over the weir after %.1f s (lifted %.2f m before it), and %.1f m below the crest at the end" % [over_at, rise, end_z]),
			rad_to_deg(acos(clampf(upright, -1.0, 1.0))), rad_to_deg(acos(clampf(end_up, -1.0, 1.0))), 100.0 * wet, speed, v.health, health0])

	if not (stopped or went_over) or "--boatdam-log" in OS.get_cmdline_user_args():
		print("BOATDAM D4 log (heights over the set's zero; the crest is 2.70 at z -1.2 to -0.3):\n%s" % "\n".join(log.slice(0 if not (stopped or went_over) else -50)))

	# D5: across the pool at the west bank, full throttle.
	me.auto_drive = Vector3(0, 0, 0)
	_put(v, _at(10.0, -60.0), -across, rest_y)
	await _wait(1.5)
	me.auto_drive = Vector3(1, 0, 0)
	var dry := 0
	rise = 0.0
	fastest = 0.0
	upright = 1.0
	var westmost := INF
	for i in 60 * 15:
		await get_tree().physics_frame
		if Buoyancy.water(city, v.global_position.x, v.global_position.z).x == -INF:
			dry += 1
		rise = maxf(rise, v.global_position.y - rest_y)
		fastest = maxf(fastest, v.linear_velocity.length())
		upright = minf(upright, v.global_basis.y.dot(Vector3.UP))
		westmost = minf(westmost, (v.global_position - zero).dot(across))
	_say(dry == 0 and rise < 0.6 and upright > 0.7 and fastest > 8.0,
		"D5 at the west bank at full throttle (up to %.1f m/s): its middle over dry land in %d of 900 steps, rose %.2f m at most, leaned to %.0f degrees at most; it got to %.1f m west of the set's middle, %.2f m/s at the end" % [
			fastest, dry, rise, rad_to_deg(acos(clampf(upright, -1.0, 1.0))), -westmost, v.linear_velocity.length()])

	# D6: out of the boat on the pool.
	me.auto_drive = Vector3(0, 0, 0)
	_put(v, mid, along, rest_y)
	await _wait(2.0)
	me.auto_drive = null
	me._use()
	await _wait(2.5)
	_say(me.vehicle == null and me.stance == "swim" and absf(pool_y - me.global_position.y - float_at) < 0.25,
		"D6 E out of the boat on the pool: '%s', feet %.2f m under the pool's sheet (%.2f wanted)" % [me.stance, pool_y - me.global_position.y, float_at])
	me._use()                         # (back in, for the crossing below)
	await _wait(1.0)

	var rate := 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--boatdam-rate="):
			rate = int(a.get_slice("=", 1))
	if rate > 0:
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
		await _wait(1.0)
		var starts: Array = []
		starts.resize(rate)
		starts.fill(-8.5)
		await _starts(v, starts, rest_y)
		_end()
		return

	# D7. Sample both seams as well as the full-throttle trip. The old
	# 2.32 m step threw a boat out of the water on entering the pool.
	var max_error := 0.0
	for i in range(-126,-75):
		var sample := _at(8.0,float(i))
		var level := lerpf(zero.y+TAIL,pool_y,clampf((i+125)/48.0,0.0,1.0))
		max_error = maxf(max_error,absf(city.water_at(sample.x,sample.z)-level))
	_put(v, _at(8.0, -165.0), along, zero.y + 0.6)
	await _wait(2.0)
	var low_y: float = v.global_position.y
	me.auto_drive = Vector3(1, 0, 0)
	rise = 0.0
	upright = 1.0
	var most_z := -INF
	for i in 60 * 10:
		await get_tree().physics_frame
		rise = maxf(rise, v.global_position.y - low_y)
		upright = minf(upright, v.global_basis.y.dot(Vector3.UP))
		most_z = maxf(most_z, (v.global_position - zero).dot(along))
	me.auto_drive = Vector3(0, 0, 0)
	_say(max_error<.04 and most_z>=-77.0 and upright>.5 and me.vehicle==v,
		"D7 river to pool under power, level error %.3f m, reached z %.1f m, least up %.2f" % [max_error,most_z,upright])
	print("BOATDAM from the river 40 m above the pool's end, full throttle downstream for 10 s: it got to %.0f m from the crest (the sheet ends at -125), rose %.2f m at most over the river, leaned to %.0f degrees, now %.2f m higher than it floated on the river, in %s, health %.0f" % [
		most_z, rise, rad_to_deg(acos(clampf(upright, -1.0, 1.0))), v.global_position.y - low_y, "the boat" if me.vehicle == v else "no boat", v.health])

	await _weir(v, rest_y, [0.0, 0.0, 0.0, -5.0, -3.0, -1.5, 1.5, 3.0, 5.0, -20.0, -12.0, 16.0, 26.0])
	# D10: from nearer and slower.
	await _starts(v, [-4.3, -5.0, -5.5, -6.0, -7.0, -8.5, -10.0, -15.0, -25.0], rest_y)
	me._use()
	await _wait(1.0)

	_bow(v)
	var house := await _boat(_at(20.0, -60.0), across, "base:houseboat")
	var car := await _boat(_at(20.0, -30.0), across, "base:sedan")
	var hs: Shape3D = _hull_shape(house)
	var cs: Shape3D = _hull_shape(car)
	var want: Array = []                 # a car's box as it was: 0.2 m high and 0.8 m long cut under both ends
	var h: Vector3 = car.body_size * 0.5
	for x in [-h.x, h.x]:
		for z in [-h.z, h.z]:
			want.append_array([Vector3(x, h.y, z), Vector3(x, -h.y + minf(0.2, h.y * 0.9), z), Vector3(x, -h.y, z - signf(z) * 0.8)])
	var same: bool = cs is ConvexPolygonShape3D and cs.points.size() == want.size()
	for q: Vector3 in want:
		same = same and Array(cs.points).any(func(o: Vector3): return o.distance_to(q) < 0.001)
	_say(hs is BoxShape3D and hs.size.is_equal_approx(house.body_size) and same,
		"D9 the houseboat's hull is %s, %s; the sedan's body is cut as before at both ends: %s" % [hs.get_class(), hs.size if hs is BoxShape3D else "?", same])
	house.queue_free()
	car.queue_free()

	# Below the dam, and the water levels along the channel.
	var v2 := await _boat(below, along)
	await _wait(6.0)
	var wb: Vector2 = Buoyancy.water(city, below.x, below.z)
	print("BOATDAM (not judged) a boat put on the creek 25 m below the dam: the water %.2f m deep there (draft %.2f), %.0f%% of its hull wet, %.0f%% on the bed" % [
		wb.x - wb.y if wb.x != -INF else -1.0, b["draft"], 100.0 * float(v2.afloat_stats.get("wet", 0.0)), 100.0 * float(v2.afloat_stats.get("aground", 0.0))])
	var line: Array = []
	for z in [-110.0, -120.0, -124.0, -126.0, -130.0, -140.0]:
		var p := _at(8.0, z)
		line.append("z %.0f: water %.2f ground %.2f" % [z, city.water_at(p.x, p.z), city.height(p.x, p.z)])
	print("BOATDAM (not judged) the pool's upstream end, along the set's middle: %s" % "; ".join(line))
	_end()


## D8: over the weir, every time, from each of these places across it. The boats' channel (the dressing's `clear`
## keeps x -6 to 6 free of its rocks; what the scan finds is the dam's own apron and ledges, to z 15) is judged to
## CHANNEL m either side of its middle; at the others, along the crest, the creek's ledges and boulders may ground
## the boat, or turn it over, once it is down.
const CHANNEL := 5.0
func _weir(v: Node3D, rest_y: float, from: Array) -> void:
	var rocks := PackedStringArray()
	for rz in range(4, 44):
		for rx: float in [-1.5, 0.0, 1.5]:
			var p := _at(rx, float(rz))
			var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, zero.y + 4.0, p.z), Vector3(p.x, zero.y - 0.6, p.z), 0xFFFFFFFF, [v.get_rid(), me.get_rid()])
			var hit: Dictionary = v.get_world_3d().direct_space_state.intersect_ray(q)
			if not hit.is_empty():
				rocks.append("x %.1f z %d (%.2f m)" % [rx, rz, hit.position.y - zero.y])
	print("BOATDAM the channel below the dam, x -1.5 to 1.5, z 4 to 43: %s" % ("nothing solid in the top 0.9 m of its water" if rocks.is_empty() else "solid at " + ", ".join(rocks)))
	var over := 0
	var down := 0
	var told: Array = []
	var across_it := 0                    # drives down the channel
	for x: float in from:
		var r := await _over(v, x, -70.0, rest_y)
		over += int(r["over"])
		down += int(absf(x) <= CHANNEL and r["over"] and r["afloat"])
		across_it += int(absf(x) <= CHANNEL)
		told.append("at x %.1f %s" % [x, r["line"]])
	_say(over == from.size() and down == across_it, "D8 at full throttle over the weir %d times of %d, afloat and upright below it %d times of the %d down the channel (to %.0f m either side of its middle): %s" % [over, from.size(), down, across_it, CHANNEL, "; ".join(told)])


## D9: the slope is where the file puts it on this boat.
func _bow(v: Node3D) -> void:
	var bs: Shape3D = _hull_shape(v)
	var half: Vector3 = v.body_size * 0.5
	var rake: Array = Mods.defs[ID]["boat"]["bow"]
	var keel: Array = []                 # (ahead is +Z, the way it drives)
	for x in [-half.x, half.x]:
		keel.append_array([Vector3(x, half.y, half.z), Vector3(x, half.y, -half.z), Vector3(x, -half.y, -half.z), Vector3(x, -half.y + float(rake[0]), half.z), Vector3(x, -half.y, half.z - float(rake[1]))])
	var cut: bool = bs is ConvexPolygonShape3D and bs.points.size() == keel.size()
	for q: Vector3 in keel:
		cut = cut and Array(bs.points).any(func(o: Vector3): return o.distance_to(q) < 0.001)
	_say(cut and float(rake[0]) > 0.0 and float(rake[1]) > 0.0, "D9 the motorboat's hull, cut %.2f m up and %.2f m back under its front end alone: %s %s" % [rake[0], rake[1], bs.get_class(), bs.points if bs is ConvexPolygonShape3D else bs.size])


## Full throttle from a standstill at each of these places up the channel. Over the crest and in the water: judged.
## Upright: counted, and said as the rate it is.
func _starts(v: Node3D, from: Array, rest_y: float) -> void:
	var over := 0
	var wet := 0
	var up := 0
	var told: Array = []
	for z: float in from:
		var r := await _over(v, 0.0, z, rest_y)
		over += int(r["over"])
		wet += int(r["wet"])
		up += int(r["up"])
		told.append("from %.1f m off %s%s" % [-z - 0.5 * v.body_size.z - 1.2, r["line"], "" if r["up"] else " UPSIDE DOWN OR ON ITS SIDE"])
	_say(over == from.size() and wet == from.size(), "D10 from a standstill near the dam, full throttle: over the crest %d times of %d, in the water at the end %d times of %d: %s" % [over, from.size(), wet, from.size(), "; ".join(told)])
	print("BOATDAM RATE: upright at the end %d of %d (not judged)" % [up, from.size()])


## One drive at the dam, from a standstill at (x, z), full throttle until it is over (then hands off) or 14 s
## have gone: did it get over, does it lie afloat and upright below, and how fast its bow met the dam.
func _over(v: Node3D, x: float, z: float, rest_y: float) -> Dictionary:
	me.auto_drive = Vector3.ZERO
	v.health = v.full_health
	_put(v, _at(x, z), along, rest_y)
	await _wait(1.0)
	me.auto_drive = Vector3(1, 0, 0)
	var met := -1.0
	var over_at := -1.0
	var lean := 1.0
	for i in 60 * 14:
		await get_tree().physics_frame
		var at: float = (v.global_position - zero).dot(along)
		if met < 0.0 and at > -1.3 - v.body_size.z * 0.5:
			met = v.linear_velocity.dot(along)
		lean = minf(lean, v.global_basis.y.dot(Vector3.UP))
		if at > 3.0 and over_at < 0.0:
			over_at = i / 60.0
			me.auto_drive = Vector3.ZERO
		if over_at >= 0.0 and i / 60.0 > over_at + 5.0:
			break
	var end: float = (v.global_position - zero).dot(along)
	var wet := float(v.afloat_stats.get("wet", 0.0))
	var up: float = v.global_basis.y.dot(Vector3.UP)
	return {"over": over_at >= 0.0, "afloat": end > 3.0 and wet > 0.5 and up > 0.9, "wet": wet > 0.5, "up": up > 0.9, "line": "(%.1f m/s at the dam) %s, at %.1f m, %.0f%% wet, leaned %.0f degrees at most, health %.0f%s" % [
		met, "over in %.1f s" % over_at if over_at >= 0.0 else "NOT over", end, 100.0 * wet, rad_to_deg(acos(clampf(lean, -1.0, 1.0))), v.health, "" if wet > 0.5 and up > 0.9 else " [" + _hull_line(v, 0.0).strip_edges() + "]"]}


## The shape of a vehicle's body: the first it was given.
func _hull_shape(v: Node3D) -> Shape3D:
	for c in v.get_children():
		if c is CollisionShape3D:
			return c.shape
	return null


## One line of D4's log: where the boat is, and at its bow, middle and stern the hull's bottom, the water
## there and the first solid thing under it.
func _hull_line(v: Node3D, t: float) -> String:
	var parts: Array = []
	var half: float = v.body_size.z * 0.46
	for end in [["bow", half], ["mid", 0.0], ["stern", -half]]:
		var p: Vector3 = v.to_global(Vector3(0.0, float(v.boat["hull"][0].y), end[1]))
		var w: float = Buoyancy.water(city, p.x, p.z, p.y).x
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.3, p + Vector3.DOWN * 4.0, 0xFFFFFFFF, [v.get_rid(), me.get_rid()])
		var hit: Dictionary = v.get_world_3d().direct_space_state.intersect_ray(q)
		parts.append("%s z %.2f bottom %.2f water %s solid %s" % [end[0], (p - zero).dot(along), p.y - zero.y,
			"%.2f" % (w - zero.y) if w != -INF else "none", "%.2f %s" % [hit.position.y - zero.y, hit.collider.get_parent().name] if not hit.is_empty() else "none"])
	return "  %5.1f s  z %6.2f y %5.2f  %5.2f m/s ahead, bow %5.1f deg, propeller %s, %.0f%% wet, %.0f%% on the bed | %s" % [t, (v.global_position - zero).dot(along), v.global_position.y - zero.y,
		v.linear_velocity.dot(v.global_basis.z), rad_to_deg(asin(clampf(v.global_basis.z.y, -1.0, 1.0))), "wet" if v.afloat_stats.get("prop", false) else "dry",
		100.0 * float(v.afloat_stats.get("wet", 0.0)), 100.0 * float(v.afloat_stats.get("aground", 0.0)), " | ".join(parts)]


## A point in the set's own ground plan (x across, z downstream), at the set's zero height.
func _at(x: float, z: float) -> Vector3:
	return zero + across * x + along * z


func _boat(at: Vector3, dir: Vector3, id := ID) -> Node3D:
	_spawned.clear()
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.z)) + 0.3, at.z)), "transient": true})
	if "--boatdam-break=stern" in OS.get_cmdline_user_args() and id == ID:      # (made fault: the slope is under the stern, as a wrong sign would put it)
		var s: ConvexPolygonShape3D = _hull_shape(v)
		var about := PackedVector3Array()
		for q in s.points:
			about.append(Vector3(q.x, q.y, -q.z))
		s.points = about
	await _wait(0.5)
	return v


func _put(v: Node3D, at: Vector3, dir: Vector3, y: float) -> void:
	v.global_transform = Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, y, at.z))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO


func _stand(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at


func _say(ok: bool, what: String) -> void:
	print("BOATDAM %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	print("BOATDAM: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
