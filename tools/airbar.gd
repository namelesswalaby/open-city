extends Node
## Development tool: the aircraft against the bar (P42): what tools/flight.gd (the light
## aircraft's take-off, turn, stall, glide and landing) and tools/vehicles.gd (the jet, the
## airliner, the helicopter's hover and landing on the runway) do not try.
##     -- --host --airbar                 all of it (no window; about two minutes)
##     -- --host --airbar=roof,ditch      only those parts
##     ... --airbar-break=seabed          the seabed as it was (Jolt's 2 km world boundary): "ditch" must FAIL
##     ... --airbar-break=at_once         the light aircraft with no "at_once": "building" must FAIL
##   roof      the helicopter is flown up, over the old town to a flat roof found by looking
##             down on it, hovers there hands off, is let down onto it and sits; the pilot gets
##             out and stands on the roof
##   hard      the light aircraft put on its wheels sinking 2, 8 and 18 m/s: the first unhurt,
##             the second damaged but whole, the third wrecked
##   building  the light aircraft flown level at 45 m/s into the side of a building: it is
##             wrecked and bursts at once ("at_once" under "burn" in its file), and the pilot
##             inside dies
##   ditch     the light aircraft let down onto deep water, engine idle: the engine drowns,
##             it comes to rest on the bottom, not through it; inside, the pilot's breath runs
##             and, gone, puts them out; out, the pilot comes up and swims, alive
## And a guest riding in a helicopter someone else flies (a host with -- --host --airbar=pilot
## and a guest with --join=... --airbar=ride: "airbar_ride" in tools/sweep.json): the guest's seat goes up with it, it
## sees itself and the pilot where they sit, and it gets out on the ground.
## Prints one AIRBAR line per check with the numbers, and ends with AIRBAR: PASS or FAIL.

const RUNWAY_Z := -400.0
const RUNWAY_WEST := 1262.0
const RUNWAY_EAST := 2238.0
const TRACE := false
const TOWERS := Vector3(-520.0, 0.0, -100.0)      # the old town's tower blocks ("O" in mods/base/maps/city.json)
const ALL := ["roof", "hard", "ditch", "building"]      # (the building last: it kills the pilot)

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _dt := 1.0 / 60.0
var _break := ""                     # --airbar-break=: a fault put in on purpose, which must turn it red
var _roof_at := Vector3.INF          # the flat roof the helicopter found (the building part uses its building)


func run(m: Node, which: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if which == "ride":
		await _ride()
		return
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)          # (the player is moved by hand between the parts)
	# The perimeter's beam (Iteration 640) takes hold of an aircraft 15 m short of the map's edge and holds it at
	# its height: this check ditches one in the water there, and it never came down (four verdicts red). The
	# beam has a check of its own (tools/perimeter.gd; tools/vehicles.gd says more). --keep-perimeter: FAIL.
	if not OS.get_cmdline_user_args().has("--keep-perimeter"):
		Rules.set_value("base:perimeter", false)
	if which == "pilot":
		await _pilot()
		return
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--airbar-break="):
			_break = arg.get_slice("=", 1)
	if _break == "seabed":                 # the floor as it was: a WorldBoundaryShape3D, 2 km across under Jolt
		var bed: Node = main.city.get_node_or_null("Seabed")
		for c in (bed.get_children() if bed else []):
			if c is CollisionShape3D:
				c.shape = WorldBoundaryShape3D.new()
				c.position = Vector3.ZERO
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(3.0)
	var wanted: Array = Array(which.split(",", false)) if which != "" else ALL
	for part in wanted:
		match str(part):
			"roof":
				await _roof()
			"hard":
				for sink in [2.0, 8.0, 18.0]:
					await _hard(sink)
					if sink < 18.0:
						await _put_away()
			"building":
				await _building()
			"ditch":
				await _ditch()
			_:
				_check("there is a part called '%s'" % part, false)
		await _put_away()
	print("AIRBAR: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


# --- the parts ---------------------------------------------------------------------------

func _roof() -> void:
	if not await _board("base:helicopter"):
		return
	await _for(6.0, 1.0, 0.0, 0.0)                 # up off the runway
	# Over the old town, high, so that it is built under us; then look down for a flat roof.
	var over := TOWERS
	await _put(over + Vector3(0, _land(over) + 120.0, 0), 0.0)
	await _for(6.0, 0.0, 0.0, 0.0)
	_roof_at = _find_roof(craft.global_position, 160.0)
	if _roof_at == Vector3.INF:
		_check("a flat roof is found in the old town to land on", false)
		return
	var tall: float = _roof_at.y - _land(_roof_at)
	# 25 m over it, hands off: does it hold its place?
	await _put(_roof_at + Vector3(0, 25.0, 0), 0.0)
	await _for(2.0, 0.0, 0.0, 0.0)
	var held: Vector3 = craft.global_position
	await _for(4.0, 0.0, 0.0, 0.0)
	var drift: float = _flat(craft.global_position - held)
	_check("hovers over a roof %.0f m above the street: in 4 s hands off it drifts %.2f m sideways and %.2f m up or down" % [tall, drift, absf(craft.global_position.y - held.y)],
		drift < 2.0 and absf(craft.global_position.y - held.y) < 1.0)
	# Throttle back until it sits, then let go.
	var health: float = craft.health
	var took := 0.0
	var worst := 0.0
	while took < 40.0 and craft.global_position.y - _roof_at.y > 0.9:
		_fly(-1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		worst = maxf(worst, -craft.linear_velocity.y)
	await _for(3.0, 0.0, 0.0, 0.0)
	var on: float = craft.global_position.y - _roof_at.y
	var off: float = _flat(craft.global_position - _roof_at)
	_check("lands on the roof: down in %.0f s, never sinking faster than %.1f m/s; sits %.2f m over the roof, %.1f m from where it was let down, %.1f degrees from level, moving %.2f m/s, no harm (health %.0f of %.0f, lost '%s')" % [
			took, worst, on, off, rad_to_deg(maxf(absf(_nose()), absf(_bank()))), craft.linear_velocity.length(), craft.health, health, craft.lost],
		took < 39.0 and on > -0.5 and on < 0.9 and off < 4.0 and absf(_nose()) < deg_to_rad(6.0) and absf(_bank()) < deg_to_rad(6.0)
		and craft.linear_velocity.length() < 0.3 and craft.health >= health - 1.0 and craft.lost == "")
	# The pilot gets out onto the roof and stands there.
	me.auto_drive = null
	me._use()                          # (as the key does: the host is told, and the body put by the door)
	await _wait(2.5)
	_check("the pilot gets out and stands on the roof: %.2f m above it, %.1f m from the helicopter, in the vehicle: %s" % [
			me.global_position.y - _roof_at.y, _flat(me.global_position - craft.global_position), str(me.vehicle != null)],
		me.vehicle == null and me.global_position.y > _roof_at.y - 0.5 and me.global_position.y < _roof_at.y + 2.5)


## The light aircraft set just over the runway, wings level, flying at 1.3 times its stall
## speed and sinking `sink` m/s, engine idle, stick held where it was.
func _hard(sink: float) -> void:
	Rules.set_value("base:vehicle_fire", false)     # (a wreck that burst would be put away mid-check)
	if not await _board("base:plane"):
		return
	var stall: float = craft.fly.get("stall_speed", 25.0)
	var at := Vector3(RUNWAY_WEST + 300.0, 0.0, RUNWAY_Z)
	at.y = main.ground(at).y + 2.2
	await _put(at, PI * 0.5)
	craft.linear_velocity = Vector3(stall * 1.3, -sink, 0.0)
	var health: float = craft.health
	var mine: float = main.combat.health_of(me.peer_id)
	var took := 0.0
	while took < 6.0:
		_fly(0.0, _level_wings(), 0.0, 0.3 if sink < 5.0 else 0.0)
		await get_tree().physics_frame
		took += _dt
	var hurt: float = health - craft.health
	var line := "a landing sinking %.0f m/s: damage %.0f of %.0f, parts lost: %s, wrecked: %s; it ends %.1f degrees banked, moving %.1f m/s; the pilot's health %.0f of %.0f" % [
			sink, hurt, health, craft.lost if craft.lost != "" else "none", str(craft.wrecked), rad_to_deg(_bank()), craft.linear_velocity.length(), main.combat.health_of(me.peer_id), mine]
	if sink < 5.0:
		_check(line + " (a firm landing: unhurt)", hurt < 1.0 and not craft.wrecked)
	elif sink < 12.0:
		_check(line + " (a hard one: damaged, not wrecked)", hurt > 5.0 and not craft.wrecked)
	else:
		_check(line + " (flown into the ground: wrecked)", craft.wrecked)
	Rules.set_value("base:vehicle_fire", true)


func _building() -> void:
	me.position = main.ground(TOWERS + Vector3.UP)        # (the city is built round the player)
	await _wait(5.0)
	if _roof_at == Vector3.INF:
		_roof_at = _find_roof(TOWERS, 160.0)
	if _roof_at == Vector3.INF:
		_check("a building is found to fly into", false)
		return
	# A wall: from the roof's middle, look out level, at half its height, for its side.
	var mid := Vector3(_roof_at.x, (_land(_roof_at) + _roof_at.y) * 0.5, _roof_at.z)
	var wall := Vector3.INF
	var dir := Vector3.ZERO
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	for d in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(mid + d * 120.0, mid))
		if not hit.is_empty() and hit["normal"].dot(d) > 0.9:
			wall = hit["position"]
			dir = -d
			break
	if wall == Vector3.INF:
		_check("a wall is found to fly into", false)
		return
	if not await _board("base:plane"):
		return
	if _break == "at_once":                # as before "at_once": it burns for its seconds first
		craft.burn.erase("at_once")
	var start: Vector3 = wall - dir * 70.0
	print("AIRBAR note: a wall at %s (land %.1f, roof %.1f), the aircraft set off from %s going %s" % [str(wall.snapped(Vector3.ONE * 0.1)), _land(wall), _roof_at.y, str(start.snapped(Vector3.ONE * 0.1)), str(dir)])
	await _put(start, atan2(dir.x, dir.z))
	await _built_under()
	craft.linear_velocity = dir * 45.0
	var took := 0.0
	var hit_at := -1.0
	var wrecked_at := -1.0
	var burst_at := -1.0
	var fastest := 0.0
	while took < 12.0:
		if not is_instance_valid(craft):
			break
		_fly(1.0, _level_wings(), 0.0, 0.42)
		await get_tree().physics_frame
		took += _dt
		if not is_instance_valid(craft):
			print("AIRBAR note: the aircraft was taken away %.2f s after it set off" % took)
			break
		if TRACE and fmod(took, 0.25) < _dt:
			print("AIRBAR trace %.2f s: at %s, velocity %s, health %.0f, fire %d" % [took, str(craft.global_position.snapped(Vector3.ONE * 0.1)), str(craft.linear_velocity.snapped(Vector3.ONE * 0.1)), craft.health, craft.fire])
		fastest = maxf(fastest, craft.linear_velocity.length())
		if hit_at < 0.0 and craft.global_position.distance_to(start) > 40.0 and craft.linear_velocity.dot(dir) < 20.0:
			hit_at = took
		if wrecked_at < 0.0 and craft.wrecked:
			wrecked_at = took
		if burst_at < 0.0 and craft.fire == 2:
			burst_at = took
	var hp: float = main.combat.health_of(me.peer_id)
	_check("flown at %.0f m/s into a building: it struck at %.2f s, was wrecked at %.2f s and burst at %.2f s; the pilot, still inside, ends with health %.0f (dead: %s)" % [
			fastest, hit_at, wrecked_at, burst_at, hp, str(me.dead)],
		hit_at > 0.0 and wrecked_at > 0.0 and wrecked_at - hit_at < 0.5 and burst_at > 0.0 and burst_at - wrecked_at < 0.5 and me.dead)
	await _wait(1.0)


func _ditch() -> void:
	var sea := _find_water(Vector3(RUNWAY_EAST, 0, RUNWAY_Z), 4.0)
	if sea == Vector3.INF:
		_check("deep water is found near the airport", false)
		return
	if not await _board("base:plane"):
		return
	var stall: float = craft.fly.get("stall_speed", 25.0)
	var level: float = float(main.city.water_at(sea.x, sea.z))
	print("AIRBAR note: ditching at %s, in the map: %s" % [str(sea.snapped(Vector3.ONE)), str(main.city.in_map(main.city.cell_of(sea)))])
	await _put(Vector3(sea.x, level + 3.0, sea.z), PI * 0.5)
	await _built_under()
	craft.linear_velocity = Vector3(stall * 1.05, -1.5, 0.0)
	var took := 0.0
	var touched := -1.0
	var mine: float = main.combat.health_of(me.peer_id)
	while took < 12.0:
		_fly(0.0, _level_wings(), 0.0, 0.4)
		await get_tree().physics_frame
		took += _dt
		if touched < 0.0 and craft.global_position.y < level + 0.5:
			touched = took
		if TRACE and fmod(took, 1.0) < _dt:
			var hit := get_viewport().get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(craft.global_position + Vector3.UP * 20.0, craft.global_position + Vector3.DOWN * 200.0, 0xFFFFFFFF, [craft.get_rid()]))
			print("AIRBAR trace %.0f s: at %s, velocity %s, a ray down meets %s at %s; layer %d mask %d, sleeping %s, freeze %s" % [took, str(craft.global_position.snapped(Vector3.ONE * 0.1)), str(craft.linear_velocity.snapped(Vector3.ONE * 0.1)),
					str(hit.get("collider")), str(hit.get("position")), craft.collision_layer, craft.collision_mask, str(craft.sleeping), str(craft.freeze)])
	var sunk: float = level - craft.global_position.y
	var flooded: bool = craft.flooded
	var breath_in: float = me.breath
	_check("ditched in water %.0f m deep: touched at %.1f s, the engine drowned: %s, %.1f m under 12 s later (on the bottom, not through it), moving %.1f m/s; the pilot's health %.0f of %.0f, breath %.2f" % [
			level - main.city.height(sea.x, sea.z), touched, str(flooded), sunk, craft.linear_velocity.length(), main.combat.health_of(me.peer_id), mine, breath_in],
		touched > 0.0 and flooded and sunk < level - main.city.height(sea.x, sea.z) + 1.5 and craft.linear_velocity.length() < 1.0)
	# Stayed in, the breath runs out, and the body is put out of it (core/player.gd, P42).
	_check("in the wreck on the bottom the pilot's breath runs as a diver's: %.2f left after %.0f s under" % [breath_in, 12.0 - touched], breath_in < 0.9 and me.vehicle == craft)
	me.auto_drive = null
	me.breath = 0.03
	var waited := 0.0
	while waited < 2.0 and me.vehicle != null:
		await get_tree().physics_frame
		waited += _dt
	_check("with no breath left the pilot is put out of the sunk aircraft: after %.2f s, in the vehicle: %s" % [waited, str(me.vehicle != null)], me.vehicle == null)
	if me.vehicle != null:
		me._use()
	me.breath = 1.0                    # (from here, a pilot who got out with a full chest)
	waited = 0.0
	while waited < 15.0 and not (me.stance == "swim" and absf(me.global_position.y - level) < 1.6):
		await get_tree().physics_frame
		waited += _dt
	_check("the pilot gets out and comes up from the wreck on the bottom, hands off: at the surface swimming %.1f s later, stance '%s', %.2f m from the surface, breath left %.2f, alive: %s, in the vehicle: %s" % [
			waited, me.stance, me.global_position.y - level, me.breath, str(not me.dead), str(me.vehicle != null)],
		me.vehicle == null and me.stance == "swim" and not me.dead and absf(me.global_position.y - level) < 2.0 and me.breath > 0.5)


# --- a guest as a passenger (tools/airbar.sh) ----------------------------------------------

## The host: waits for a guest, spawns a helicopter on the runway, flies it, and keeps it
## up while the guest rides; then lands and waits for the guest to be done.
func _pilot() -> void:
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	var took := 0.0
	while took < 60.0 and main.players.get_child_count() < 2:
		await _wait(0.5)
		took += 0.5
	await _wait(4.0)
	if main.players.get_child_count() < 2:
		_check("a guest joins", false)
		_end()
		return
	if not await _board("base:helicopter"):
		_end()
		return
	var guest := _guest_id()
	var body: Node3D = main.players.get_node_or_null(str(guest))
	# The guest boards (it asks for a seat itself), then up, hover, forwards, hover, down.
	took = 0.0
	while took < 30.0 and craft.seat_of(guest) < 0:
		await _for(0.5, 0.0, 0.0, 0.0)
		took += 0.5
	var seat: int = craft.seat_of(guest)
	_check("the guest is given a seat on the host: seat %d after %.1f s" % [seat, took], seat >= 0)
	if seat < 0:
		_end()
		return
	var low: float = craft.global_position.y
	var worst := 0.0
	var unseen := 0
	var high := low
	for leg in [[8.0, 1.0, 0.0], [6.0, 0.0, 0.0], [5.0, 0.0, -1.0], [7.0, 0.0, 0.0]]:
		took = 0.0
		while took < float(leg[0]):
			_fly(float(leg[1]), 0.0, 0.0, float(leg[2]))
			await get_tree().physics_frame
			took += _dt
			high = maxf(high, craft.global_position.y)
			if is_instance_valid(body):
				worst = maxf(worst, body.global_position.distance_to(craft.global_transform * craft.seats[seat]))
			if craft.riders_seen()[seat]["who"] != guest:
				unseen += 1
	# What everyone sees of a passenger is the figure the vehicle draws in the seat (core/vehicle.gd
	# _show_riders); the guest's own body is hidden while in it and trails the seat by the guest's
	# reports (a note, not a verdict: about 2 m in a climb on this machine).
	print("AIRBAR note: the guest's hidden body was at most %.2f m from its seat on the host" % worst)
	_check("the host sees the guest ride: the helicopter rose %.0f m, the guest's figure in its seat all the way (%d steps without it)" % [high - low, unseen],
		high - low > 15.0 and unseen == 0)
	took = 0.0
	while took < 40.0 and _height() > 0.6:
		_fly(-1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
	took = 0.0
	while took < 30.0 and craft.seat_of(guest) >= 0:            # the guest gets out
		await _for(0.5, 0.0, 0.0, 0.0)
		took += 0.5
	await _for(2.0, 0.0, 0.0, 0.0)
	_check("down again, the guest leaves its seat: free on the host after %.1f s, its body %.1f m from the helicopter and %.2f m above the ground" % [
			took, _flat(body.global_position - craft.global_position) if is_instance_valid(body) else -1.0, body.global_position.y - _land(body.global_position) if is_instance_valid(body) else -1.0],
		craft.seat_of(guest) < 0 and is_instance_valid(body) and _flat(body.global_position - craft.global_position) < 8.0 and body.global_position.y - _land(body.global_position) < 1.5)
	await _wait(3.0)
	_end()


func _guest_id() -> int:
	for p in main.players.get_children():
		if int(str(p.name)) != multiplayer.get_unique_id():
			return int(str(p.name))
	return 0


## The guest: walks up to the helicopter, takes a seat, rides, gets out on the ground.
func _ride() -> void:
	var took := 0.0
	var heli: Node3D = null
	var near := Vector3(RUNWAY_EAST - 40.0, 0.0, RUNWAY_Z)
	while took < 60.0 and heli == null:
		await _wait(0.5)
		took += 0.5
		heli = main.find_entity("base:helicopter", Vector3(near.x, main.ground(near).y + 0.8, near.z), 10.0)
	if heli == null:
		_check("the guest sees the helicopter on the runway", false)
		_end()
		return
	while took < 60.0 and heli.driver_id == 0:
		await _wait(0.5)
		took += 0.5
	me.position = heli.global_position + heli.global_basis.x * 2.5
	await _wait(1.0)
	me.pending_ride = heli
	heli.rpc_id(1, "request_ride")
	await _wait(2.0)
	var mine: int = multiplayer.get_unique_id()
	var seat: int = heli.seat_of(mine)
	var seen: Array = heli.riders_seen()
	_check("the guest takes a seat in the helicopter: seat %d, seen there on its own screen: %s, the pilot seen at the controls: %s" % [
			seat, str(seat >= 0 and seen[seat]["who"] == mine), str(heli.driver_seen()["who"] == heli.driver_id)],
		seat >= 0 and me.vehicle == heli and seen[seat]["who"] == mine and heli.driver_seen()["who"] == heli.driver_id and heli.driver_id != 0)
	var low: float = heli.global_position.y
	var high := low
	var worst := 0.0
	took = 0.0
	while took < 24.0:
		await get_tree().physics_frame
		took += _dt
		high = maxf(high, heli.global_position.y)
		if seat >= 0:
			var want: Vector3 = heli.global_transform * heli.seats[seat]
			worst = maxf(worst, me.global_position.distance_to(want))
	_check("the guest rides up with it: the helicopter rose %.0f m as seen here; the guest was never more than %.2f m from its seat" % [high - low, worst],
		high - low > 15.0 and worst < 1.5)
	took = 0.0
	while took < 40.0 and (heli.global_position.y - _land(heli.global_position) > 0.6 or heli.linear_velocity.length() > 0.3):
		await _wait(0.5)
		took += 0.5
	me._use()                          # (in a passenger seat: asks the host to leave it)
	await _wait(2.5)
	_check("down again, the guest gets out and stands beside it: in the vehicle: %s, %.1f m from it, %.2f m above the ground, seat taken on the host's word: %s" % [
			str(me.vehicle != null), _flat(me.global_position - heli.global_position), me.global_position.y - _land(me.global_position), str(heli.riders.has(mine))],
		me.vehicle == null and not heli.riders.has(mine) and _flat(me.global_position - heli.global_position) < 8.0 and me.global_position.y - _land(me.global_position) < 1.5)
	_end()


func _end() -> void:
	print("AIRBAR: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


# --- helpers -----------------------------------------------------------------------------

func _board(kind: String) -> bool:
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", kind, Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	craft = main.find_entity(kind, where, 6.0)
	if craft == null:
		_check("a %s can be spawned" % kind, false)
		return false
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != craft:
		_check("the player gets into the %s (driver %d, the player's vehicle %s, pending %s, %.1f m away, dead %s, %d of its kind about)" % [kind, craft.driver_id, str(me.vehicle), str(me.pending_vehicle),
				me.global_position.distance_to(craft.global_position), str(me.dead), get_tree().get_nodes_in_group("vehicles").filter(func(v): return v.get("def_id") == kind).size()], false)
		return false
	return true


func _put_away() -> void:
	me.auto_drive = null
	if is_instance_valid(craft):
		if me.vehicle == craft:
			me._use()
			await _wait(0.5)
		main.rpc_id(1, "request_remove", str(craft.name))
		await _wait(0.5)
		if is_instance_valid(craft):
			craft.queue_free()
	craft = null
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(2.0)


## Move the aircraft (and the player in it) to a place, facing a way, still.
func _put(at: Vector3, yaw: float) -> void:
	craft.global_transform = Transform3D(Basis(Vector3.UP, yaw), at)
	craft.linear_velocity = Vector3.ZERO
	craft.angular_velocity = Vector3.ZERO
	await get_tree().physics_frame


## Moved by hand, the aircraft is held still where it is until the city is built under it
## (flown there, it would have been built as it came).
func _built_under() -> void:
	var at: Transform3D = craft.global_transform
	craft.freeze = true
	var took := 0.0
	while took < 15.0 and not main.city.ground_ready(at.origin):
		await _wait(0.25)
		took += 0.25
	await _wait(1.0)
	craft.freeze = false
	craft.global_transform = at


## A flat roof under a point: the highest place on a grid round it where the ground (what a
## ray going down meets) is 10 m or more above the street and level for 4 m every way.
func _find_roof(over: Vector3, reach: float) -> Vector3:
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var best := Vector3.INF
	var skip: Array[RID] = []
	if is_instance_valid(craft):
		skip.append(craft.get_rid())
	var x := -reach
	while x <= reach:
		var z := -reach
		while z <= reach:
			var p := Vector3(over.x + x, 400.0, over.z + z)
			var top := _down(space, p, skip)
			if top != Vector3.INF and top.y - _land(top) > 10.0 and (best == Vector3.INF or top.y > best.y):
				var flat := true
				for d in [Vector3(4, 0, 0), Vector3(-4, 0, 0), Vector3(0, 0, 4), Vector3(0, 0, -4), Vector3(4, 0, 4), Vector3(-4, 0, -4)]:
					var n := _down(space, p + d, skip)
					flat = flat and n != Vector3.INF and absf(n.y - top.y) < 0.15
				if flat:
					best = top
			z += 8.0
		x += 8.0
	return best


func _down(space: PhysicsDirectSpaceState3D, p: Vector3, skip: Array[RID]) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 500.0)
	q.exclude = skip
	var hit := space.intersect_ray(q)
	if hit.is_empty() or hit["normal"].y < 0.98:
		return Vector3.INF
	return hit["position"]


## Water at least `deep` m deep, the nearest found on a ring search from a point.
func _find_water(from: Vector3, deep: float) -> Vector3:
	var r := 100.0
	while r < 6000.0:
		var steps := int(r / 50.0) * 4
		for i in steps:
			var a := TAU * i / steps
			var p := from + Vector3(cos(a), 0, sin(a)) * r
			if float(main.city.water_at(p.x, p.z)) - main.city.height(p.x, p.z) > deep:
				# and deep for 40 m round it, so the aircraft does not run ashore
				var ok := true
				for d in [Vector3(40, 0, 0), Vector3(-40, 0, 0), Vector3(0, 0, 40), Vector3(0, 0, -40), Vector3(80, 0, 0)]:
					ok = ok and float(main.city.water_at(p.x + d.x, p.z + d.z)) - main.city.height(p.x + d.x, p.z + d.z) > deep
				if ok:
					return p
		r += 100.0
	return Vector3.INF


func _level_wings() -> float:
	return clampf(_bank() * 2.5 + (craft.global_basis.inverse() * craft.angular_velocity).z * 0.6, -1.0, 1.0)


func _for(seconds: float, throttle: float, roll: float, pitch: float) -> void:
	var took := 0.0
	while took < seconds:
		_fly(throttle, roll, 0.0, pitch)
		await get_tree().physics_frame
		took += _dt


func _fly(throttle: float, roll: float, brake: float, pitch: float) -> void:
	me.auto_drive = Vector4(throttle, roll, brake, pitch)


func _nose() -> float:
	return asin(clampf(craft.global_basis.z.y, -1.0, 1.0))


func _bank() -> float:
	return asin(clampf(craft.global_basis.x.y, -1.0, 1.0))


func _height() -> float:
	var p: Vector3 = craft.global_position
	return p.y - main.ground(Vector3(p.x, 0.0, p.z)).y


## The land's height under a point (main.ground() adds the point's own y to it).
func _land(p: Vector3) -> float:
	return main.city.height(p.x, p.z)


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _check(what: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("AIRBAR ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
