extends Node
## Development tool: the water against the bar (pool item P70): swimming, diving and drowning in
## the region's own waters, not the test town's sea (tools/swim.gd has that).
##     -- --host --waterbar --map=base:region --port=24641
##     -- --join=127.0.0.1 --waterbar --port=24641          (the guest does what the host tells it)
##     -- --host --waterbar --map=base:region --waterbar-alone   the host's checks only (W7 fails)
##     -- --host --waterbar --map=base:region --waterbar-break   no sheet holds water (core/held_water.gd
##                                                              off): W5, W6 and W7 must FAIL
## Keeps the mill's square on the Wend and the quarry's slip built (extra anchors), then:
##   W1 the Wend below the mill's dam: a person put in floats at the swimmer's depth; swims at the
##      speed set and faster with the run key held (movement/on_foot.json, "swim")
##   W2 diving in the Wend: C takes them down, the breath runs, Space brings them up
##   W3 out at the Wend's east bank: swimming at it tapping Space, they climb out and stand on it, dry
##      (the west bank, a 73-degree embankment, is printed, not judged)
##   W4 the Sump (the quarry's flooded pit): water at its level, a swimmer floats there; swimming at
##      the slip tapping Space, they get out onto its sloped edge, dry
##   W5 the mill's race: its drawn water is water (0.3 m of it), and a person in it wades, not swims
##   W6 a car let into the pool behind the dam with its driver: it floats some seconds, floods and sinks
##      to the bed (between 4 and 16 s),
##      the driver's breath runs inside; with none left the driver is put out and comes up swimming
##   W7 a guest put in the pool: its own copy swims at the pool's surface, the host sees it swim, and
##      a guest under water too long is drowned by the host (its health falls on the host)
## Prints, not judged: whether the Wend carries a swimmer, the ladders, how deep each water is.
## Ends with WATERBAR: PASS or FAIL.

const HeldWater := preload("res://core/held_water.gd")
const Movement := preload("res://core/movement.gd")
const MILL := Vector2i(-64, -67)
const SLIP := Vector2i(76, 55)
const POOL := 2.62                 # the pool's sheet over the set's zero (mods/base/sets/mill_falls.tscn)
const RACE := 2.55                 # the race's drawn water over the set's zero
const RACE_AT := Vector2(46.8, 3.15)
const SUMP := 37.0                 # the Sump's level ("waters" in mods/base/maps/region.json)
const CAR := "base:sedan"
var TRACE := "--waterbar-trace" in OS.get_cmdline_user_args()

var main: Node
var me: Node3D
var city: Node
var failed := 0
var zero := Vector3.ZERO
var along := Vector3.FORWARD
var across := Vector3.RIGHT
var s: Dictionary = {}
var guest_seen: Dictionary = {}
var _spawned: Array = []


func run(m: Node) -> void:
	main = m
	name = "WaterBarTool"             # (the same path on both copies, for the rpcs)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	s = Movement.conf()["swim"]
	var args := OS.get_cmdline_user_args()
	if "--waterbar-break" in args:
		HeldWater.off = true
	if not multiplayer.is_server():
		await _wait(400.0)            # the host ends it; this is only a time limit
		_end()
		return
	if "--waterbar-break" in args:
		print("WATERBAR --waterbar-break: no sheet holds water")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("entity_spawned", func(info): _spawned.append(info["entity"]))
	var pace := float(Rules.get_value("base:player_speed", 1.0))

	city.extra_anchors = [city.origin(MILL), city.origin(SLIP)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 120000 and not (city.is_loaded(MILL) and city.is_live(MILL) and city.is_loaded(SLIP) and city.is_live(SLIP)):
		await get_tree().process_frame
	var root: Node3D = city.cells[MILL].get("root") if city.cells.has(MILL) else null
	var set_node: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	var slip_root: Node3D = city.cells[SLIP].get("root") if city.cells.has(SLIP) else null
	var slip: Node3D = slip_root.find_child("Slip", true, false) as Node3D if slip_root != null else null
	if set_node == null or slip == null:
		_say(false, "the mill's set and the quarry's slip stand on their squares (mill %s, slip %s, %.0f s)" % [set_node != null, slip != null, (Time.get_ticks_msec() - began) / 1000.0])
		_end()
		return
	zero = set_node.global_position
	along = set_node.global_basis.z.normalized()
	across = set_node.global_basis.x.normalized()
	var pool_y := zero.y + POOL

	# W1: the Wend below the dam.
	var creek := _at(0.0, 30.0)
	var wend: float = city.water_at(creek.x, creek.z)
	await _put(Vector3(creek.x, wend - 0.5, creek.z), along)
	await _wait(2.5)
	var float_depth: float = me.water_depth()
	var stance0: String = me.stance
	Input.action_press("move_fwd")
	await _wait(1.5)
	var from: Vector3 = me.global_position
	await _wait(3.0)
	var cruise: float = _flat(me.global_position - from) / 3.0
	Input.action_press("sprint")
	await _wait(1.5)
	from = me.global_position
	await _wait(2.0)
	var fast: float = _flat(me.global_position - from) / 2.0
	Input.action_release("sprint")
	Input.action_release("move_fwd")
	_say(stance0 == "swim" and absf(float_depth - float(s["float"])) < 0.15 and absf(cruise - float(s["speed"]) * pace) < 0.3 and absf(fast - float(s["fast"]) * pace) < 0.4,
		"W1 in the Wend 30 m below the dam (water %.2f, %.1f m deep): '%s', feet %.2f m under (%.2f set); swims %.2f m/s (%.2f set), %.2f m/s running (%.2f set)" % [
			wend, wend - city.height(creek.x, creek.z), stance0, float_depth, s["float"], cruise, float(s["speed"]) * pace, fast, float(s["fast"]) * pace])
	# Not judged: does the river carry a swimmer left alone?
	await _put(Vector3(creek.x, wend - float(s["float"]), creek.z), along)
	var still: Vector3 = me.global_position
	await _wait(4.0)
	print("WATERBAR (not judged) a swimmer left alone in the Wend for 4 s drifts %.2f m (%.2f m downstream): the river %s" % [
		_flat(me.global_position - still), (me.global_position - still).dot(along), "carries them" if (me.global_position - still).dot(along) > 1.0 else "has no current"])

	# W2: diving in the Wend.
	await _put(Vector3(creek.x, wend - float(s["float"]), creek.z), along)
	await _wait(1.0)
	var breath0: float = me.breath
	Input.action_press("crouch")
	var deepest := 0.0
	var dived_stance := ""
	var t := 0.0
	while t < 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		deepest = maxf(deepest, me.water_depth())
		if me.stance == "dive":
			dived_stance = "dive"
	Input.action_release("crouch")
	var breath_down: float = me.breath
	Input.action_press("jump")
	await _until(func(): return me.stance == "swim", 6.0)
	Input.action_release("jump")
	var up_stance: String = me.stance
	var bed_depth: float = wend - city.height(creek.x, creek.z)
	_say(dived_stance == "dive" and deepest > float(s["float"]) + 0.8 and breath_down < breath0 - 0.5 / float(s["breath"]) and up_stance == "swim",
		"W2 C in the Wend takes them down to %.2f m (the bed %.1f m down), stance '%s'; breath %.2f to %.2f; Space brings them up: '%s'" % [
			deepest, bed_depth, dived_stance, breath0, breath_down, up_stance])

	# W3: out at the west bank, then the east (only printed).
	var outs: Array = []
	for side in [-1.0, 1.0]:
		await _put(Vector3(creek.x, wend - float(s["float"]), creek.z), across * side)
		await _wait(0.5)
		Input.action_press("move_fwd")
		Input.action_press("jump")
		var took := 0.0
		var climbed := false
		while took < 40.0 and not (me.stance == "" and me.is_on_floor() and me.water_depth() < 0.0):
			await get_tree().physics_frame
			took += 1.0 / 60.0
			climbed = climbed or me.stance == "climb"
			_pulse_jump(took)
		Input.action_release("jump")
		Input.action_release("move_fwd")
		outs.append({"out": me.stance == "" and me.water_depth() < 0.0, "took": took, "climbed": climbed, "above": -me.water_depth(), "went": _flat(me.global_position - creek), "bank": _bank(across * side, wend)})
	# Judged at the east bank (the mill's side). The west bank there is an embankment too steep to climb
	# (73 degrees, the PC's banks: asked in NOW.md), so it is printed, not judged.
	_say(bool(outs[1]["out"]) and bool(outs[1]["climbed"]) and outs[1]["took"] < 30.0,
		"W3 swimming at the Wend's east bank, tapping Space: out on the bank, dry: %s, after %.1f s, %.0f m from where they set off, %s, standing %.2f m over the water (the west bank, not judged: out %s after %.1f s, %s)" % [
			outs[1]["out"], outs[1]["took"], outs[1]["went"], "climbing out" if outs[1]["climbed"] else "wading out", outs[1]["above"], outs[0]["out"], outs[0]["took"], "climbing" if outs[0]["climbed"] else "wading"])
	print("WATERBAR (not judged) the banks where the swimmer stopped: west %s; east %s (a swimmer reaches %.2f m over the water: climb_out)" % [outs[0]["bank"], outs[1]["bank"], float(s["climb_out"])])

	# W4: the Sump, and out up the slip.
	var sx: Transform3D = slip.global_transform
	var in_sump: Vector3 = sx * Vector3(7.0, 0.0, 5.0)
	var shore_z := INF
	for i in 70:                      # down the slip's line, the first point with 3 m of water
		var p: Vector3 = sx * Vector3(7.0, 0.0, -30.0 + i * 2.0)
		if shore_z == INF and city.water_at(p.x, p.z) > city.height(p.x, p.z) and city.water_at(p.x, p.z) - city.height(p.x, p.z) > 0.0:
			shore_z = -30.0 + i * 2.0
		if city.water_at(p.x, p.z) - city.height(p.x, p.z) > 3.0:
			in_sump = sx * Vector3(7.0, 0.0, -30.0 + i * 2.0 + 4.0)
			break
	print("WATERBAR (not judged) down the slip's line (x 7): the water's edge at z %.0f, a swimmer put in at %s" % [shore_z, str(sx.affine_inverse() * in_sump)])
	var sump_w: float = city.water_at(in_sump.x, in_sump.z)
	await _put(Vector3(in_sump.x, SUMP - 0.5, in_sump.z), -sx.basis.z)
	await _wait(2.5)
	var sump_stance: String = me.stance
	var sump_depth: float = me.water_depth()
	Input.action_press("move_fwd")
	Input.action_press("jump")
	var took4 := 0.0
	while took4 < 40.0 and not (me.stance == "" and me.is_on_floor() and me.water_depth() < 0.0):
		await get_tree().physics_frame
		took4 += 1.0 / 60.0
		_pulse_jump(took4)
	var slip_bank := _bank(-sx.basis.z, SUMP)
	var slip_end: Vector3 = sx.affine_inverse() * me.global_position
	Input.action_release("jump")
	Input.action_release("move_fwd")
	var sump_out: bool = me.stance == "" and me.water_depth() < 0.0
	_say(absf(sump_w - SUMP) < 0.05 and sump_stance == "swim" and absf(sump_depth - float(s["float"])) < 0.15 and sump_out,
		"W4 the Sump: water at %.2f (%.1f set), %.1f m deep there; a person in it '%s', feet %.2f m under; swimming at the slip tapping Space, out and dry: %s after %.1f s, %.2f m over the water" % [
			sump_w, SUMP, sump_w - city.height(in_sump.x, in_sump.z), sump_stance, sump_depth, sump_out, took4, -me.water_depth()])
	print("WATERBAR (not judged) at the slip the swimmer ended at %s in the slip's frame: %s" % [str(slip_end.snapped(Vector3.ONE * 0.1)), slip_bank])

	# W5: the mill's race.
	var race := _at(RACE_AT.x, RACE_AT.y)
	var race_w: float = city.water_at(race.x, race.z)
	await _put(Vector3(race.x, zero.y + RACE + 0.3, race.z), along)
	await _wait(2.0)
	var race_depth: float = me.water_depth()
	_say(absf(race_w - (zero.y + RACE)) < 0.05 and race_depth > 0.15 and race_depth < 0.7 and me.stance == "",
		"W5 the mill's race: the water there %.2f (its drawn sheet %.2f); a person stood in it has %.2f m of water over their feet, stance '%s' (wading)" % [
			race_w, zero.y + RACE, race_depth, me.stance])

	# W6: a car into the pool with its driver.
	var mid := _at(8.0, -45.0)
	var bed: float = city.height(mid.x, mid.z)
	_spawned.clear()
	var car: Node3D = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis.looking_at(-along, Vector3.UP), Vector3(mid.x, pool_y + 1.5, mid.z)), "transient": true})
	await get_tree().physics_frame
	(car as RigidBody3D).freeze = true
	await _put(car.to_global(Vector3(-2.0, 0.0, 0.0)), along)
	me._use()
	await _wait(0.5)
	(car as RigidBody3D).freeze = false
	var seated: bool = me.vehicle == car
	var under_at := -1.0
	var sank_at := -1.0
	t = 0.0
	while t < 24.0 and me.vehicle == car:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if TRACE and fmod(t, 0.25) < 1.0 / 60.0 and t < 4.0:
			print("WATERBAR trace %.2f s: over the bed %.2f, vy %.2f, wet %.2f for %.2f, sink %s, mass %.0f, gscale %.2f, damp %.2f" % [t, car.global_position.y - bed, car.linear_velocity.y, car.get("_wet"), car.get("_wet_for"), car.sink, car.mass, car.gravity_scale, car.linear_damp])
		if under_at < 0.0 and car.flooded:
			under_at = t
		if sank_at < 0.0 and car.global_position.y < bed + 0.8 and (car as RigidBody3D).linear_velocity.length() < 0.5:
			sank_at = t
		if sank_at > 0.0 and t > sank_at + 5.0:
			break
	var breath_in: float = me.breath
	var car_low: float = car.global_position.y
	# It floats a few seconds as the water comes in, then goes down (the vehicle's "sink"); before P70 it
	# dropped to the bed in 1.6 s.
	_say(seated and car.flooded and sank_at > 4.0 and sank_at < 16.0 and breath_in < 0.95 and me.vehicle == car,
		"W6 a %s with its driver let into the pool (%.1f m deep): seated %s; flooded after %.1f s; on the bed after %.1f s (its middle %.2f m over the bed); still in after %.0f s, the driver's breath %.2f" % [
			CAR, pool_y - bed, seated, under_at, sank_at, car_low - bed, t, breath_in])
	me.breath = 0.03
	var waited := 0.0
	while waited < 2.0 and me.vehicle != null:
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	var put_out: bool = me.vehicle == null
	if me.vehicle != null:
		me._use()
	me.breath = 1.0
	waited = 0.0
	while waited < 15.0 and not (me.stance == "swim" and absf(pool_y - me.global_position.y - float(s["float"])) < 0.3):
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	_say(put_out and me.stance == "swim" and not me.dead,
		"W6 with no breath left the driver is put out (%s) and comes up from the bed hands off: swimming at the surface %.1f s later (feet %.2f m under), alive %s" % [
			put_out, waited, pool_y - me.global_position.y, not me.dead])

	# Not judged: ladders.
	var ladders := 0
	for n in get_tree().root.find_children("*adder*", "", true, false):
		ladders += 1
	print("WATERBAR (not judged) nodes named for a ladder in the built world: %d" % ladders)

	await _guest_part(pool_y, mid)
	_end()


func _guest_part(pool_y: float, mid: Vector3) -> void:
	if "--waterbar-alone" in OS.get_cmdline_user_args():
		_say(false, "W7 the guest's half skipped (--waterbar-alone)")
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "W7 a guest joins (none after %.0f s)" % waited)
		return
	var guest: int = multiplayer.get_peers()[0]
	var at := Vector3(mid.x + 3.0, pool_y - 0.4, mid.z)
	me.global_position = at + across * 6.0      # (the host near, so the square stays built for it too)
	guest_seen = {}
	var tries := 0
	while tries < 20:
		guest_do.rpc_id(guest, "stand", at)
		await _wait(2.5)
		if absf(float(guest_seen.get("water", -INF)) - pool_y) < 0.05:
			break
		tries += 1
	await _wait(1.0)
	guest_do.rpc_id(guest, "report", at)
	await _wait(1.5)
	var body: Node3D = main.players.get_node_or_null(str(guest))
	var host_sees: String = str(body.get("stance")) if body != null else "?"
	var g_depth: float = float(guest_seen.get("depth", -9.0))
	_say(str(guest_seen.get("stance", "")) == "swim" and absf(g_depth - float(s["float"])) < 0.2 and host_sees == "swim" and body != null and absf(pool_y - body.global_position.y - float(s["float"])) < 0.4,
		"W7 a guest put in the pool: its own copy has the water at %.2f (the sheet %.2f), '%s', feet %.2f m under; the host sees it '%s', %.2f m under (%d tries)" % [
			float(guest_seen.get("water", -INF)), pool_y, guest_seen.get("stance", "?"), g_depth, host_sees, pool_y - body.global_position.y if body != null else -9.0, tries])
	var health0: float = main.combat.health_of(guest)
	guest_do.rpc_id(guest, "drown", at)
	await _wait(5.0)
	var health1: float = main.combat.health_of(guest)
	guest_do.rpc_id(guest, "surface", at)
	await _wait(1.0)
	_say(health1 < health0 and str(guest_seen.get("stance", "")) == "dive",
		"W7 the guest held under with no breath: its health on the host %.0f to %.0f in 5 s (stance '%s', breath %.2f)" % [health0, health1, guest_seen.get("stance", "?"), float(guest_seen.get("breath", -1.0))])
	guest_do.rpc_id(guest, "end", at)
	await _wait(0.5)


## Guest: the host's word. "stand" in the water, "report", "drown" (no breath, held down), "surface", "end".
@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3) -> void:
	if what == "stand":
		me.velocity = Vector3.ZERO
		me.global_position = at
	elif what == "drown":
		me.breath = 0.0
		Input.action_press("crouch")
	elif what == "surface":
		Input.action_release("crouch")
		me.breath = 1.0
	elif what == "end":
		_end()
		return
	for i in 60:
		await get_tree().physics_frame
	guest_state.rpc_id(1, {"stance": me.stance, "depth": me.water_depth(), "breath": me.breath,
		"water": float(city.water_at(me.global_position.x, me.global_position.z))})


@rpc("any_peer", "call_remote", "reliable")
func guest_state(seen: Dictionary) -> void:
	guest_seen = seen


## What stopped a swimmer facing `dir`: the face in front of the chest and its top over the water.
func _bank(dir: Vector3, water: float) -> String:
	var space := me.get_world_3d().direct_space_state
	var chest: Vector3 = me.global_position + Vector3.UP * 1.3
	var q := PhysicsRayQueryParameters3D.create(chest, chest + dir * 4.0)
	q.exclude = [me.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return "nothing solid within 4 m ahead (the ground %.2f over the water there)" % [city.height(chest.x + dir.x * 2.0, chest.z + dir.z * 2.0) - water]
	var face: Vector3 = hit["position"] + dir * 0.3
	var down := PhysicsRayQueryParameters3D.create(Vector3(face.x, water + 30.0, face.z), Vector3(face.x, water - 5.0, face.z))
	down.exclude = [me.get_rid()]
	var top := space.intersect_ray(down)
	var why := ""
	if not top.is_empty():
		var into := -Vector3(hit["normal"].x, 0.0, hit["normal"].z).normalized()
		var onto: Vector3 = Vector3(face.x, float(top["position"].y) + 0.05, face.z) + into * 0.5
		why = "; the face leans %.0f degrees from upright, its top slopes %.0f degrees, room to rise where the swimmer is: %s, room on top: %s; the ledge finder says %s" % [
			rad_to_deg(asin(clampf(absf(hit["normal"].y), 0.0, 1.0))), rad_to_deg(acos(clampf(top["normal"].y, -1.0, 1.0))),
			me._room_at(Vector3(me.global_position.x, float(top["position"].y) + 0.05, me.global_position.z)), me._room_at(onto), me.find_ledge()]
	var walls: Array = []
	var ahead: Vector3 = -me.global_basis.z
	ahead.y = 0.0
	for h in [0.35, 0.9, 1.4, 1.9, 2.4]:
		var f: Vector3 = me.global_position + Vector3.UP * h
		var wq := PhysicsRayQueryParameters3D.create(f, f + ahead.normalized() * 1.0)
		wq.exclude = [me.get_rid()]
		var wh := space.intersect_ray(wq)
		walls.append("%.2f" % wh["normal"].y if not wh.is_empty() else "-")
	var feet: Vector3 = me.global_position
	var into2 := -Vector3(hit["normal"].x, 0.0, hit["normal"].z).normalized()
	var steps: Array = []
	for inset in [0.08, 0.3, 0.55]:
		var a: Vector3 = Vector3(hit["position"].x, feet.y + 2.65, hit["position"].z) + into2 * float(inset)
		var dq := PhysicsRayQueryParameters3D.create(a, Vector3(a.x, feet.y + 0.3, a.z))
		dq.exclude = [me.get_rid()]
		var dh := space.intersect_ray(dq)
		if dh.is_empty():
			steps.append("in %.2f: nothing" % inset)
			continue
		var tg: Vector3 = Vector3(hit["position"].x, float(dh["position"].y) + 0.05, hit["position"].z) + into2 * 0.5
		steps.append("in %.2f: top %.2f over the feet, normal y %.2f, room to rise %s, room 0.5 in at the top %s, 0.4 higher %s" % [inset, float(dh["position"].y) - feet.y, dh["normal"].y,
			me._room_at(Vector3(feet.x, float(dh["position"].y) + 0.05, feet.z)), me._room_at(tg), me._room_at(tg + Vector3.UP * 0.4)])
	why += "; the top, looked for as the finder does: %s" % " | ".join(steps)
	why += "; the swimmer faces %.0f degrees off the face, the wall rays' normals (y) at five heights within reach: %s" % [rad_to_deg(ahead.normalized().angle_to(-Vector3(hit["normal"].x, 0, hit["normal"].z).normalized())), ", ".join(walls)]
	return "a face %.1f m ahead (%s), its top %.2f m over the water%s" % [chest.distance_to(hit["position"]), str(hit["collider"].name) if hit["collider"] != null else "?", (float(top["position"].y) - water) if not top.is_empty() else -99.0, why]


## A point in the mill set's own ground plan (x across, z downstream), at the set's zero height.
func _at(x: float, z: float) -> Vector3:
	return zero + across * x + along * z


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


## Put the player at a point, facing a way, and hold them there until the ground around is built.
func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


## Space pressed afresh twice a second (a player at a bank taps it; holding it only rises).
func _pulse_jump(t: float) -> void:
	if fmod(t, 0.5) < 1.0 / 60.0:
		Input.action_release("jump")
	elif fmod(t, 0.5) < 2.0 / 60.0:
		Input.action_press("jump")


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	print("WATERBAR %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	if multiplayer.is_server():
		print("WATERBAR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
