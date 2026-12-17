extends Node
## Development tool: boats and swimmers at the mill's dam on the Wend (P43, Iteration 320).
##     -- --host --boatdam --map=base:region --port=24611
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
## Then prints the depth below the dam.
## Ends with BOATDAM: PASS or FAIL.

const ID := "base:motorboat"
const CELL := Vector2i(-64, -67)
const POOL := 2.62                 # the pool's sheet over the set's zero (mods/base/sets/mill_falls.tscn)
const TAIL := 0.3                  # the creek below the dam
const Buoyancy := preload("res://core/buoyancy.gd")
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
	var health0: float = v.health
	me.auto_drive = Vector3(1, 0, 0)
	var furthest := -INF
	var rise := 0.0
	var fastest := 0.0
	var upright := 1.0
	var over_at := -1.0
	for i in 60 * 18:
		await get_tree().physics_frame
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
	me._use()
	await _wait(1.0)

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


## A point in the set's own ground plan (x across, z downstream), at the set's zero height.
func _at(x: float, z: float) -> Vector3:
	return zero + across * x + along * z


func _boat(at: Vector3, dir: Vector3) -> Node3D:
	_spawned.clear()
	var v: Node3D = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.z)) + 0.3, at.z)), "transient": true})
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
