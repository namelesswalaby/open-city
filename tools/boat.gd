extends Node
## Development tool, both halves: the motorboat (mods/base/vehicles/motorboat.json, core/buoyancy.gd).
##     -- --host --boat --port=24611                  and, beside it,
##     -- --join=127.0.0.1 --boat --port=24611        (the guest does what the host tells it)
##     -- --host --boat --boat-alone                  the host's checks only (the guest's fail)
##     -- --host --boat --boat-break                  the water lifts nothing: it must sink, and FAIL
##     -- --host --boat --boat-past-edge             a made fault: the check's own boat put past the map's edge, as before: its beam draws it out of the water, FAIL
##     -- --host --boat --boat-aground               a made fault: every boat of the check's own is put on the shore behind its place: B2 and B3 must FAIL
## In the map's own sea (found as tools/swim.gd finds it). Checks:
##   B1 asked for from the spawn menu while standing on land, it is put on the nearest water deep enough
##   B1b and there it stays, the map edge's beam on, and the host gets in
##   B2 left alone in deep water it floats at its "draft": its bottom that far under the surface, level, still
##   B3 at full throttle out to sea it reaches 85% of its "top_speed", the bow lifted (it planes)
##   B4 full lock turns it
##   B5 driven at the shore at full throttle it never leaves the water (its middle never over dry
##      land, never lifted more than 0.6 m) ...
##   B6 ... and it stops on the shoal there, aground, the throttle still open
##   B7 the brake is reverse: it backs off
##   B8 E puts the driver out into the water (swimming) and E from the water puts them back in
##   B9 holed (out of health), it sinks: under the surface, the engine flooded
##   G1 a guest who swims to a boat and presses E is at its wheel
##   G2 the host takes the seat beside them (a passenger)
##   G3 the guest drives it: it goes where the guest steers, on the host
##   G4 stopped, the guest's own copy is where the host says (within 0.5 m)
## Ends with BOAT: PASS or FAIL.

const ID := "base:motorboat"
const INSIDE := 40.0                  # metres: the runs keep this far inside the map's edge (its beam takes a boat 15 m from it)
const Buoyancy := preload("res://core/buoyancy.gd")

var main: Node
var me: Node3D
var city: Node
var failed := 0
var level := 0.0
var b: Dictionary = {}                # the boat's section, filled in
var guest_seen: Dictionary = {}       # what the guest last reported
var _spawned: Array = []


func run(m: Node) -> void:
	main = m
	name = "BoatTool"                 # (the same path on both copies, for the rpcs)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if not multiplayer.is_server():
		await _wait(200.0)            # the host ends it; this is only a time limit
		_end()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("entity_spawned", func(info): _spawned.append(info["entity"]))
	var def: Dictionary = Mods.defs.get(ID, {})
	if def.is_empty() or not def.get("boat") is Dictionary:
		_say(false, "%s is a vehicle with a \"boat\" section" % ID)
		_end()
		return
	level = float(city.water_level)
	var breaking := "--boat-break" in OS.get_cmdline_user_args()

	# Where the sea is: the nearest water at least 4 m deep (and still that deep 80 m further out), looking out eight ways from the middle.
	var deep := Vector3.ZERO
	var out_dir := Vector3.ZERO
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if out_dir == Vector3.ZERO and city.height(p.x, p.z) < level - 4.0 and city.height(p.x + d.x * 80.0, p.z + d.z * 80.0) < level - 4.0:
				deep = p + d * 40.0
				out_dir = d
		if out_dir != Vector3.ZERO:
			break
	if out_dir == Vector3.ZERO:
		_say(false, "deep water in the map")
		_end()
		return
	# The shore on that line: walking back towards the middle until the water is under 0.3 m.
	var shore := deep
	for i in 400:
		var p := deep - out_dir * i * 1.0
		if level - float(city.height(p.x, p.z)) < 0.3:
			shore = p
			break
	print("BOAT the sea: %.0f m deep water at %s, the shore %.0f m in from it" % [level - city.height(deep.x, deep.z), deep.snapped(Vector3.ONE), deep.distance_to(shore)])

	# B1: from the spawn menu, standing on dry land 30 m in from the shore.
	var land := shore - out_dir * 30.0
	_stand(Vector3(land.x, city.surface(land.x, land.z) + 0.3, land.z))
	await _wait(3.0)
	_spawned.clear()
	main.rpc_id(1, "request_spawn", ID, me.spawn_transform())
	await _wait(1.0)
	var v: Node3D = _spawned[0] if not _spawned.is_empty() else null
	if v == null:
		_say(false, "B1 the boat can be spawned from the menu")
		_end()
		return
	b = v.boat
	var w: Vector2 = Buoyancy.water(city, v.global_position.x, v.global_position.z)
	_say(w.x != -INF and w.x - w.y >= float(b["spawn_depth"]) - 0.01 and v.global_position.distance_to(land) < 60.0,
		"B1 spawned from the menu on dry land (%.1f m above the water), it is put on the nearest water deep enough: %.1f m deep (spawn_depth %.1f), %.1f m from the player" % [
			city.surface(land.x, land.z) - level, w.x - w.y, b["spawn_depth"], v.global_position.distance_to(land)])
	# B1b: and there, with the map edge's beam on as a player has it, it stays: nobody touches it for 6 s, then the host gets in.
	var beam: Node = Hooks.get_node_or_null("base_perimeter")
	var in_from := float(beam.edge_dist(v.global_position)) if beam != null else INF
	print("BOAT the menu's boat is at (%.1f, %.1f), %.1f m inside the map's edge, the beam %s; the deep water found first is at (%.1f, %.1f), %.1f m inside it" % [
		v.global_position.x, v.global_position.z, in_from, "on" if Rules.get_value("base:perimeter") else "OFF", deep.x, deep.z, float(beam.edge_dist(deep)) if beam != null else INF])
	var put: Vector3 = v.global_position
	await _wait(6.0)
	var off: float = v.global_position.y - (level - float(b["draft"]) - float(b["hull"][0].y))
	var moved: float = Vector2(v.global_position.x - put.x, v.global_position.z - put.z).length()
	var lean: float = rad_to_deg(acos(clampf(v.global_basis.y.dot(Vector3.UP), -1.0, 1.0)))
	_stand(v.to_global(Vector3(-2.6, 0.5, 0.0)))
	await _wait(0.5)
	me._use()
	await _wait(0.6)
	var aboard: bool = me.vehicle == v and v.driver_id == 1
	_say(absf(off) < 0.06 and moved < 1.0 and lean < 3.0 and aboard and Rules.get_value("base:perimeter"),
		"B1b left alone there for 6 s with the map edge's beam on, %.1f m inside the edge, it is %.2f m off its waterline, %.1f m from where it was put, leaning %.1f degrees; the host %s" % [
			in_from, off, moved, lean, "gets in to drive" if aboard else "CANNOT get in"])
	if aboard:
		me._use()
		await _wait(0.6)
	v.queue_free()
	# From here on the check puts its own boats in deep water and drives them 200 m and more. On the city's own map the deep water found above is past the
	# map's south edge (z 750), and since Iteration 1079 the perimeter's beam draws a boat back from there, up out of the water. So: deep water with room
	# for the runs well inside the edge. --boat-past-edge (a made fault) keeps the old place: B2 and B3 must FAIL. The beam is on throughout.
	if beam != null and not _roomy(beam, deep, out_dir, 4.0) and not OS.get_cmdline_user_args().has("--boat-past-edge"):
		var found := _inside(beam)
		if found.is_empty():
			_say(false, "deep water with room to drive, %.0f m inside the map's edge" % INSIDE)
			_end()
			return
		deep = found[0]
		out_dir = found[1]
		shore = deep
		for i in 400:
			var p := deep - out_dir * i * 1.0
			if level - float(city.height(p.x, p.z)) < 0.3:
				shore = p
				break
	print("BOAT the check's own boats: %.0f m deep water at %s, %.0f m inside the map's edge, driven towards %s, the shore %.0f m behind" % [
		level - city.height(deep.x, deep.z), deep.snapped(Vector3.ONE), float(beam.edge_dist(deep)) if beam != null else INF, out_dir.snapped(Vector3.ONE * 0.01), deep.distance_to(shore)])

	# B2: left alone in deep water, it floats at its draft.
	v = await _boat_at(deep, out_dir)
	if breaking:
		v.buoyancy_off = true
		print("BOAT --boat-break: the water lifts nothing")
	await _wait(6.0)
	var ys: Array = []
	var tilt := 0.0
	var vy := 0.0
	for i in 120:
		await get_tree().physics_frame
		ys.append(v.global_position.y)
		tilt = maxf(tilt, rad_to_deg(acos(clampf(v.global_basis.y.dot(Vector3.UP), -1.0, 1.0))))
		vy = maxf(vy, absf(v.linear_velocity.y))
	var mean := 0.0
	for y in ys:
		mean += y
	mean /= ys.size()
	var rest := level - float(b["draft"]) - float(b["hull"][0].y)
	_say(absf(mean - rest) < 0.06 and tilt < 3.0 and vy < 0.3,
		"B2 left alone it floats with its bottom %.2f m under the surface (draft %.2f), leaning %.1f degrees at most, rising or falling %.2f m/s at most (chop %.2f m)" % [
			level - mean + float(b["hull"][0].y), b["draft"], tilt, vy, b["chop"]])
	if breaking:
		print("BOAT the break is shown (the boat is %.1f m under the surface); the rest is not run" % (level - v.global_position.y))
		_end()
		return

	# B3: full throttle out to sea.
	_stand(v.to_global(Vector3(-2.6, 0.5, 0.0)))
	await _wait(0.5)
	me._use()
	await _wait(0.6)
	var seated: bool = me.vehicle == v and v.driver_id == 1
	if not seated:
		_say(false, "B3 the host gets in to drive (in %s, driver %d)" % [me.vehicle, v.driver_id])
		_end()
		return
	me.auto_drive = Vector3(1, 0, 0)
	var top := 0.0
	var bow := 0.0
	var start: Vector3 = v.global_position
	for i in 60 * 14:
		await get_tree().physics_frame
		var s: float = v.linear_velocity.dot(v.global_basis.z)
		if s > top:
			top = s
			bow = rad_to_deg(asin(clampf(v.global_basis.z.y, -1.0, 1.0)))
	var top_speed := float(b["top_speed"])
	_say(top >= top_speed * 0.85 and top <= top_speed * 1.1 and bow > 0.5 and float(v.afloat_stats.get("wet", 0.0)) > 0.5,
		"B3 full throttle: %.1f m/s (top_speed %.0f; 85%% is %.1f), %.0f m in 14 s, the bow up %.1f degrees at the top speed, %.0f%% of the hull in the water" % [
			top, top_speed, top_speed * 0.85, start.distance_to(v.global_position), bow, 100.0 * float(v.afloat_stats.get("wet", 0.0))])

	# B4: full lock.
	var h0: Vector3 = v.global_basis.z
	me.auto_drive = Vector3(1, 1, 0)
	await _wait(4.0)
	var turned := rad_to_deg(Vector2(h0.x, h0.z).angle_to(Vector2(v.global_basis.z.x, v.global_basis.z.z)))
	_say(absf(turned) > 60.0, "B4 full left lock at full throttle turns it %.0f degrees in 4 s" % absf(turned))

	# B5, B6: at the shore, full throttle.
	me.auto_drive = Vector3(0, 0, 0)
	await _wait(0.2)
	var run_from := shore + out_dir * 70.0
	v.global_transform = Transform3D(Basis.looking_at(out_dir, Vector3.UP), Vector3(run_from.x, rest, run_from.z))     # (facing the shore: +Z is the front, looking_at points -Z)
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO
	await _wait(1.0)
	me.auto_drive = Vector3(1, 0, 0)
	var dry := 0
	var rise := 0.0
	var fastest := 0.0
	for i in 60 * 20:
		await get_tree().physics_frame
		var here: Vector2 = Buoyancy.water(city, v.global_position.x, v.global_position.z)
		if here.x == -INF:
			dry += 1
		rise = maxf(rise, v.global_position.y - rest)
		fastest = maxf(fastest, v.linear_velocity.length())
	var at_end: Vector2 = Buoyancy.water(city, v.global_position.x, v.global_position.z)
	var from_shore: float = (v.global_position - shore).dot(out_dir)
	_say(dry == 0 and rise < 0.6, "B5 driven at the shore at full throttle (up to %.1f m/s) its middle was over dry land in %d of 1200 steps and rose %.2f m at most; it ended %.1f m out from where the water is 0.3 m deep, in %.2f m of water" % [
		fastest, dry, rise, from_shore, at_end.x - at_end.y if at_end.x != -INF else -1.0])
	var speed: float = v.linear_velocity.length()
	_say(speed < 0.5 and float(v.afloat_stats.get("aground", 0.0)) > 0.0 and fastest > 8.0,
		"B6 on the shoal it has stopped: %.2f m/s with the throttle open, %.0f%% of its hull points on the bed, the propeller %s" % [
			speed, 100.0 * float(v.afloat_stats.get("aground", 0.0)), "in the water" if v.afloat_stats.get("prop", false) else "out of it (or in the bed)"])

	# On the shoal, astern (not judged: how far up it ran decides whether it can back off).
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(5.0)
	print("BOAT (not judged) astern on the shoal for 5 s: %.1f m back off it, the propeller %s" % [
		(v.global_position - shore).dot(out_dir) - from_shore, "in the water" if v.afloat_stats.get("prop", false) else "out of it"])

	# B7: the brake is reverse, in open water from a standstill.
	me.auto_drive = Vector3(0, 0, 0)
	v.global_transform = Transform3D(Basis.looking_at(-out_dir, Vector3.UP), Vector3(deep.x, rest, deep.z))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO
	await _wait(2.0)
	var still: Vector3 = v.global_position
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(5.0)
	var back: float = v.linear_velocity.dot(v.global_basis.z)
	var astern: float = -(v.global_position - still).dot(v.global_basis.z)
	_say(back < -1.0 and astern > 3.0, "B7 the brake (Space) is reverse: %.1f m/s astern after 5 s, %.1f m gone backwards" % [back, astern])
	me.auto_drive = Vector3(0, 0, 0)
	await _wait(3.0)

	# B8: out into the water, and back in from it.
	v.global_transform = Transform3D(Basis(), Vector3(deep.x, rest, deep.z))
	v.linear_velocity = Vector3.ZERO
	await _wait(2.0)
	me.auto_drive = null
	me._use()
	await _wait(2.0)
	var out_ok: bool = me.vehicle == null and v.driver_id == 0 and me.stance == "swim"
	var swim_d: float = me.global_position.distance_to(v.global_position)
	me._use()
	await _wait(1.0)
	_say(out_ok and me.vehicle == v and v.driver_id == 1,
		"B8 E puts the driver out into the water (%s, %.1f m from the boat) and E from the water puts them back at the wheel (driver %d)" % [
			"swimming" if out_ok else "stance '%s', in %s" % [me.stance, me.vehicle], swim_d, v.driver_id])
	me._use()
	await _wait(1.0)

	# The guest's part, with a boat of its own.
	await _guest_part(deep, out_dir, rest)

	# B9: holed, it sinks (sink_time cut short for the test).
	v.boat["sink_time"] = 4.0
	v.hurt(5000.0, 0, {})
	await _wait(10.0)
	_say(v.wrecked and v.flooded and v.global_position.y < level - 1.0,
		"B9 holed (out of health) it sinks: %.1f m under the surface after 10 s (sink_time cut to 4 s), wrecked %s, flooded %s" % [level - v.global_position.y, v.wrecked, v.flooded])
	_end()


## Whether there is water `need` m deep, INSIDE m or more from the map's edge, everywhere the check's boats go from `at`: 40 m back, 220 m on along `way`, and
## to the side where the guest's boat is put.
func _roomy(beam: Node, at: Vector3, way: Vector3, need: float) -> bool:
	var side := way.cross(Vector3.UP)
	for a in range(-40, 221, 20):
		for c in range(-20, 71, 15):
			var p := at + way * a + side * c
			if beam.edge_dist(p) < INSIDE or city.height(p.x, p.z) > level - (need if a >= 0 else 1.5):
				return false
	return true


## The nearest such place to the map's middle, looked for every 25 m: [at, way], or [] where there is none within 1.5 km.
func _inside(beam: Node) -> Array:
	var best: Array = []
	var near := INF
	for x in range(-1500, 1501, 25):
		for z in range(-1500, 1501, 25):
			var at := Vector3(x, 0.0, z)
			if at.length() >= near or beam.edge_dist(at) < INSIDE or city.height(at.x, at.z) > level - 4.0:
				continue
			for way in 8:
				var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
				if _roomy(beam, at, d, 4.0):
					near = at.length()
					best = [at, d]
					break
	return best


## A boat put down on the water at `at`, facing `dir`, settled.
func _boat_at(at: Vector3, dir: Vector3) -> Node3D:
	_spawned.clear()
	var high := level + 0.3
	if OS.get_cmdline_user_args().has("--boat-aground"):
		for i in 400:
			high = maxf(high, float(main.city.height(at.x, at.z)) + 0.6)
			if high > level + 1.2:
				break
			at -= dir
	var v: Node3D = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, high, at.z)), "transient": true})
	await _wait(0.5)
	return v


func _guest_part(deep: Vector3, out_dir: Vector3, rest: float) -> void:
	if "--boat-alone" in OS.get_cmdline_user_args():
		print("BOAT the guest's half skipped (--boat-alone)")
		failed += 4
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "G1 a guest joins (none after %.0f s)" % waited)
		failed += 3
		return
	var guest: int = multiplayer.get_peers()[0]
	var spot := deep + out_dir.cross(Vector3.UP) * 40.0
	var v := await _boat_at(spot, out_dir)
	await _wait(3.0)                  # its player arrives, the boat settles
	guest_do.rpc_id(guest, "stand", v.to_global(Vector3(-2.6, 0.3, 0.0)), Vector3.ZERO)
	await _wait(1.5)
	var was: String = str(guest_seen.get("stance", "?"))
	guest_do.rpc_id(guest, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(2.0)
	_say((was == "swim" or was == "dive") and v.driver_id == guest and bool(guest_seen.get("in_car", false)),
		"G1 a guest swimming beside a boat (stance '%s') presses E and is at its wheel (driver %d, guest %d, it says %s)" % [was, v.driver_id, guest, guest_seen])
	_stand(v.to_global(Vector3(2.6, 0.3, 0.0)))
	await _wait(0.6)
	me._use()
	await _wait(0.8)
	_say(me.vehicle == v and me.riding >= 0 and v.driver_id == guest,
		"G2 the host, swimming at the other side, takes a seat as a passenger (seat %d, riders %s)" % [me.riding, v.riders])
	var from: Vector3 = v.global_position
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0.3, 0))
	await _wait(8.0)
	var went: float = from.distance_to(v.global_position)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(0, 0, 0))
	var drift := 0.0
	while drift < 20.0 and (drift < 4.0 or v.linear_velocity.length() > 0.05):      # it drifts to a stop
		await _wait(0.5)
		drift += 0.5
	var host_speed: float = v.linear_velocity.length()
	guest_do.rpc_id(guest, "report", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.5)
	_say(went > 40.0 and float(guest_seen.get("speed", 9.0)) < 9.0, "G3 the guest drives it, the host aboard: %.0f m in 8 s on the host" % went)
	var gp: Vector3 = guest_seen.get("boat", Vector3.INF)
	var host_at: Vector3 = v.global_position
	_say(gp != Vector3.INF and gp.distance_to(host_at) < 0.5 and bool(guest_seen.get("predicting", false)),
		"G4 stopped (%.1f s drifting; %.2f m/s on the host), the guest's own copy of its boat is %.2f m from where the host has it (it was predicting it: %s; its replies %s)" % [
			drift, host_speed, gp.distance_to(host_at) if gp != Vector3.INF else -1.0, guest_seen.get("predicting", false), guest_seen.get("stats", {})])
	me._use()
	guest_do.rpc_id(guest, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.0)
	guest_do.rpc_id(guest, "end", Vector3.ZERO, Vector3.ZERO)
	await _wait(0.5)


## Guest: the host's word. "stand" at a spot, "use" (E), "drive" with controls, "report", "end".
@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3, controls: Vector3) -> void:
	if what == "stand":
		me.velocity = Vector3.ZERO
		me.global_position = at
	elif what == "use":
		me._use()
	elif what == "drive":
		me.auto_drive = controls
		return
	elif what == "end":
		_end()
		return
	for i in 50:                      # a second, then say how it is
		await get_tree().physics_frame
	var v: Node3D = me.vehicle
	guest_state.rpc_id(1, {"in_car": me.in_car, "stance": me.stance, "boat": v.global_position if v else Vector3.INF,
		"speed": v.linear_velocity.length() if v else -1.0, "predicting": v.predicting if v else false,
		"stats": {"replies": v.predict_stats["replies"], "snaps": v.predict_stats["snaps"], "worst": snappedf(v.predict_stats["worst"], 0.01)} if v else {}})


@rpc("any_peer", "call_remote", "reliable")
func guest_state(seen: Dictionary) -> void:
	guest_seen = seen


func _stand(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at


func _say(ok: bool, what: String) -> void:
	print("BOAT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	if multiplayer.is_server():
		print("BOAT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
