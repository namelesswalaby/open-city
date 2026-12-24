extends Node
## Check (item 192): the helicopter set down on everything a player could land it on stands
## on it, not in it. From a guest's recording: a helicopter put down on a roof sank into it.
##     -- --host --map=base:region --helland --port=24651          all of it (no window)
##     ... --helland=roofs,bridge                                   only those parts
##     ... --helland-kinds=towers,shops                             only those building kinds
## Parts:
##   ground   open ground (a park)
##   roofs    for each building kind on the map (the grid's letters and the placed blocks),
##            its nearest square to the start: every place on a 4 m grid where something is
##            drawn 3 m or more above the land is looked at twice, down onto the drawn
##            surfaces (the meshes' own triangles) and down onto the solids; where a flat drawn
##            top 5 m across has no solid within 0.3 m of it, that is a roof with no solid
##            (listed, the meshes named). Then the helicopter is let down onto the highest flat
##            drawn top of the kind, at its own sinking rate, throttle right back
##   slope    ground tilted 5 to 12 degrees
##   bridge   the middle of each bridge's deck
##   boat     a houseboat's roof, afloat
##   bus      a bus's roof, standing; and the bus driven along at 8 m/s under it
##   skids    twelve landings on each of two flat roofs (SKID_ROOFS), each from a millimetre or so higher,
##            so that the skids meet the roof at another moment of the physics step: none may end with a
##            skid through it (2026-12-23: 2 in 61 did, a skid 40 to 52 cm under the roof). A sweep line of its own
## Each landing is judged at rest: every corner of both skids within 5 cm of what is under it
## (the drawn surface, and the solid), moving under 0.3 m/s against what it stands on, and
## no part of its body inside a solid. A guest flying it (--join=... --helland=guest) does
## the ground, a roof and the bridge with its own predicted helicopter.
## Prints one HELLAND line for each, and ends HELLAND: PASS or HELLAND: FAIL with the list.

const ALL := ["ground", "slope", "roofs", "bridge", "boat", "bus"]
const NEAR := 0.05                    # how near the skids must stand to the surface (m)
## A known shortfall (Emmett, 2026-12-23): the road on a bridge's deck is drawn this far above the deck's solid
## (core/ways.gd, LIFT: as a road on the land is), so the skids stand this deep in it. A number of its own, not
## core/ways.gd's: a gap more than DECK_SLACK off it is a FAIL still, as is a skid off the solid.
const DECK_GAP := 0.08
const DECK_SLACK := 0.02
const SINK_MOST := 8.0                # (m/s) let down with the rotor turning it sinks slower than this; a free fall from 12 m is 15 (item 439)
const DEEP := 1.0                    # a skid this far under the place it was let down on went through it (m)
const FLAT := 2.6                    # half the width of the flat place a landing needs (m)
const SKID_ROOFS := {"the showroom (oxgate_mainnorth_c1)": Vector3(-6026, 0, 7902), "the library (oxgate_college_quad)": Vector3(-7014, 0, 7702)}
const SKIP_KINDS := ["base:park", "base:sports_ground", "base:village_green", "base:circle_green", "base:walled_field", "base:quarry_bench", "base:quarry_leap", "base:quarry_slip", "base:old_pit_track", "base:home_plot", "base:house_plot", "base:mill_falls"]

var main: Node
var me: Node3D
var craft: Node3D
var failed: Array = []
var said := 0
var _dt := 1.0 / 60.0
var _tri: Dictionary = {}             # Mesh -> TriangleMesh (cached)
var _guest := false


func run(m: Node, which: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_guest = not multiplayer.is_server()
	if OS.get_cmdline_user_args().has("--helland-break=engine"):
		me.auto_engine = false        # (shows the check fails: no script starts the engine, and it falls with the rotor still)
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:police", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:fall_harm", false)
	await _wait(3.0)
	if which == "guest":
		await _as_guest()
		return
	if which == "guesthost":
		await _for_guest()
		return
	var wanted: Array = Array(which.split(",", false)) if which != "" else ALL
	var kinds: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--helland-kinds="):
			for k in arg.get_slice("=", 1).split(","):
				kinds.append("base:" + k if not k.contains(":") else k)
	if not await _board():
		_end()
		return
	for part in wanted:
		match str(part):
			"ground":
				await _ground()
			"slope":
				await _slope()
			"roofs":
				await _roofs(kinds, which == "guest")
			"bridge":
				await _bridges(which == "guest")
			"skids":
				await _skids()
			"boat":
				await _boat()
			"bus":
				await _bus()
			_:
				_verdict("part " + str(part), false, "there is no part of that name")
	_end()


func _end() -> void:
	if not is_inside_tree():
		return
	print("HELLAND %s: %d landings judged" % ["guest" if _guest else "host", said])
	print("HELLAND: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()


# --- a guest flying it --------------------------------------------------------------------
# A guest's helicopter is its own to predict and the host's to put right, so the host moves it:
# the host (--helland=guesthost) holds the guest's helicopter 12 m over each place in turn and
# lets go; the guest (--helland=guest) has the throttle right back all the while, and judges
# each place it comes to rest on, as it sees it. Both judge, each from its own side.
const GUEST_PLACES := ["open ground", "towers roof", "bridge"]


func _as_guest() -> void:
	var where: Vector3 = main.ground(me.global_position + Vector3(10, 0, 0))
	craft = await _spawn("base:helicopter", where + Vector3(0, 0.6, 0), 0.0)
	if craft == null:
		_end()
		return
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.5)
	if me.vehicle != craft:
		_verdict("boarding", false, "the guest did not get into the helicopter")
		_end()
		return
	var last: Vector3 = craft.global_position
	var n := 0
	var took := 0.0
	var resting := 0.0
	while n < GUEST_PLACES.size() and took < 400.0:
		if not is_instance_valid(craft) or not is_instance_valid(me) or not multiplayer.has_multiplayer_peer() or multiplayer.get_peers().is_empty():
			_verdict("the guest's landings", false, "the helicopter, the player or the host went away after %d of %d places" % [n, GUEST_PLACES.size()])
			break
		_fly(-1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		resting = resting + _dt if _grounded() and craft.linear_velocity.length() < 0.2 else 0.0
		if resting > 3.0 and _flat(craft.global_position - last) > 30.0:
			var j := _judge(Vector3.ZERO, null)
			_verdict("the guest's own, on %s" % GUEST_PLACES[n], j["ok"], "skids over the drawn surface %s, over the solid %s; %s; moving %.2f m/s; inside a solid: %s; %.1f degrees from level; at %s; prediction %s" % [
					j["drawn"], j["solid"], j["note"], j["moving"], j["inside"], j["tilt"], str(craft.global_position.snapped(Vector3.ONE * 0.1)), str(craft.predict_stats.get("snaps", "?")) + " snaps"])
			last = craft.global_position
			n += 1
	if n < GUEST_PLACES.size():
		_verdict("the guest's landings", false, "only %d of %d places came in %.0f s" % [n, GUEST_PLACES.size(), took])
	_end()


func _for_guest() -> void:
	var took := 0.0
	while took < 150.0 and craft == null:
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.get("def_id") == "base:helicopter" and int(v.get("driver_id")) != 0 and int(v.get("driver_id")) != multiplayer.get_unique_id():
				craft = v
		await _wait(0.5)
		took += 0.5
	if craft == null:
		_verdict("the guest's helicopter", false, "no guest got into a helicopter in 150 s")
		_end()
		return
	await _wait(5.0)
	for place: String in GUEST_PLACES:
		var top := Vector3.INF
		match place:
			"open ground":
				top = await _find_open(main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2])) + Vector3(0, 0, 150), 80.0, 0.0, 2.0)
			"towers roof":
				var k = _nearest_cell("base:towers")
				if k != null:
					var mid: Vector3 = main.city.origin(k)
					await _hold_over(mid)
					top = _scan(mid, 50.0)["best"]
			"bridge":
				var ways = main.city.ways
				for way: Dictionary in (ways.list if ways != null else []):
					var keys: Array = way["keys"]
					for i in keys.size() - 1:
						if top == Vector3.INF and ways.is_deck(keys[i], keys[i + 1]):
							top = await _deck_spot(keys[i], keys[i + 1])
		if top == Vector3.INF:
			_verdict("the guest's, on %s" % place, false, "no such place found")
			continue
		await _hold_over(top)
		await _put(top + Vector3(0, 12.0, 0), 0.0)
		await _hold_still(3.0)
		var t := 0.0
		while t < 25.0:
			await get_tree().physics_frame
			t += _dt
			if t > 1.0 and _grounded() and craft.linear_velocity.length() < 0.2:
				break
		await _wait(3.0)
		var j := _judge(top, null)
		_verdict("the host's view of the guest's, on %s" % place, j["ok"], "down in %.1f s; skids over the drawn surface %s, over the solid %s; %s; moving %.2f m/s; inside a solid: %s; at %s" % [
				t, j["drawn"], j["solid"], j["note"], j["moving"], j["inside"], str(craft.global_position.snapped(Vector3.ONE * 0.1))])
		await _wait(5.0)                 # (the guest judges it too)
	await _wait(5.0)
	_end()


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


# --- the parts ---------------------------------------------------------------------------

func _ground() -> void:
	var k = _nearest_cell("base:park")
	var at := Vector3.INF
	if k != null:
		at = await _find_open(main.city.origin(k), 40.0, 0.0, 2.0)
	if at == Vector3.INF:
		at = await _find_open(main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2])), 60.0, 0.0, 2.0)
	if at == Vector3.INF:
		_verdict("open ground", false, "no flat open ground found")
		return
	await _land("open ground", at, null)


func _slope() -> void:
	# Found on the map's heights first (no building), then looked at with the solids.
	var from: Vector3 = main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2]))
	var city = main.city
	var at := Vector3.INF
	var r := 100.0
	var tries := 0
	while at == Vector3.INF and r < 4000.0 and tries < 8:
		var steps := int(r / 25.0) * 4
		for i in steps:
			var a := TAU * i / steps
			var p := from + Vector3(cos(a), 0, sin(a)) * r
			var gx: float = (city.height(p.x + 4.0, p.z) - city.height(p.x - 4.0, p.z)) / 8.0
			var gz: float = (city.height(p.x, p.z + 4.0) - city.height(p.x, p.z - 4.0)) / 8.0
			var deg := rad_to_deg(atan(Vector2(gx, gz).length()))
			if deg < 6.0 or deg > 11.0 or float(city.water_at(p.x, p.z)) > city.height(p.x, p.z) - 0.5:
				continue
			tries += 1
			at = await _find_open(p, 12.0, 5.0, 12.0)
			if at != Vector3.INF or tries >= 8:
				break
		r += 100.0
	if at == Vector3.INF:
		_verdict("tilted ground", false, "no ground tilted 5 to 12 degrees found")
		return
	await _land("tilted ground (%.0f degrees)" % _tilt_at(at), at, null)


func _roofs(only: Array, guest: bool) -> void:
	var kinds: Array = []
	for kind in _kinds_on_map():
		if (only.is_empty() or only.has(kind)) and not SKIP_KINDS.has(kind):
			kinds.append(kind)
	if guest:
		kinds = ["base:towers"] if only.is_empty() else only
	var no_room: Array = []
	# Every kind's square is scanned (a twentieth of a second). Flying there and setting down are what take the time
	# (3 s and 4 s), and there were 375 kinds on 2026-12-23, most of Oxgate's squares being one each: 900 s was not
	# enough. So the squares round one hover are scanned from it, and a model whose roof has been landed on is not
	# landed on again (the same mesh, with its solid at the same height against it).
	var at := {}                     # kind -> its square
	for kind: String in kinds:
		var c = _nearest_cell(kind)
		if c != null:
			at[kind] = c
	var order: Array = []
	var hovers := {}                 # kind -> the square to hover over before it
	while order.size() < at.size():
		var first = at.keys().filter(func(o): return not order.has(o))[0]
		var most: Array = []
		var over: Vector2i = at[first]
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				var c: Vector2i = at[first] + Vector2i(dx, dz)
				var round_it: Array = at.keys().filter(func(o): return not order.has(o) and maxi(absi(at[o].x - c.x), absi(at[o].y - c.y)) <= 1)
				if "--helland-own-hover" in OS.get_cmdline_user_args() and c != at[first]:
					continue         # (each square from over itself, to compare)
				if round_it.size() > most.size():
					most = round_it
					over = c
		hovers[most[0]] = over
		order.append_array(most)
	var landed := {}
	var again := 0
	for kind: String in order:
		var k: Vector2i = at[kind]
		var mid: Vector3 = main.city.origin(k)
		if hovers.has(kind):
			await _hold_over(main.city.origin(hovers[kind]))
		if not await _square_built(k):
			_verdict("%s roof solid" % kind.trim_prefix("base:"), false, "its square %s was not built in 60 s" % str(k))
			continue
		var scan := _scan(mid, 50.0)
		var bare: Array = scan["bare"]
		if not bare.is_empty():
			var one: Dictionary = bare[0]
			_verdict("%s roof solid" % kind.trim_prefix("base:"), false, "%d places 5 m across drawn %.1f m or more over the land have no solid at their top, e.g. at %s drawn at %.2f, the solid under it at %s (mesh %s)" % [
					bare.size(), 3.0, str(Vector3(one["at"].x, 0, one["at"].z).snapped(Vector3.ONE * 0.1)), one["at"].y, one["solid"], one["mesh"]])
		else:
			_verdict("%s roof solid" % kind.trim_prefix("base:"), true, "%d drawn tops looked at, every flat one has its solid" % scan["looked"])
		var top: Vector3 = scan["best"]
		if top == Vector3.INF and scan["tight"] > 0:
			no_room.append(kind.trim_prefix("base:"))
			print("HELLAND note: %s: no room to land here (%d flat places, each with something over 1 m high within 7 m behind it, where the tail goes)" % [kind, scan["tight"]])
			continue
		if top == Vector3.INF:
			print("HELLAND note: %s has no flat roof 5 m across (%d drawn tops looked at)" % [kind, scan["looked"]])
			continue
		if landed.has(scan["model"]):
			again += 1
			continue
		landed[scan["model"]] = kind
		await _land("%s roof" % kind.trim_prefix("base:"), top, null)
	print("HELLAND note: %d kinds of square looked at from %d hovers; %d roof models landed on, %d squares' highest roof a model landed on before" % [order.size(), hovers.size(), landed.size(), again])
	print("HELLAND note: no room to land on %d roofs: %s" % [no_room.size(), ", ".join(no_room)])


## Wait until a square is built to the end (its buildings, trees and the rest: core/city.gd BUILD_PIECES).
func _square_built(k: Vector2i) -> bool:
	var took := 0.0
	while took < 60.0:
		var cell = main.city.cell_at(k)
		if cell is Dictionary and not cell.has("building") and is_instance_valid(cell.get("root")) and cell["root"].visible:      # (core/city.gd _build_step: a finished square has its "root" shown and no "building" left)
			await _wait(1.0)
			return true
		await _wait(0.25)
		took += 0.25
	return false


func _bridges(guest: bool) -> void:
	var ways = main.city.ways
	if ways == null:
		_verdict("bridge", false, "the map has no ways")
		return
	var n := 0
	for way: Dictionary in ways.list:
		var keys: Array = way["keys"]
		var decks: Array = []
		for i in keys.size() - 1:
			if ways.is_deck(keys[i], keys[i + 1]):
				decks.append(i)
		if decks.is_empty():
			continue
		var i: int = decks[decks.size() / 2]
		var top := await _deck_spot(keys[i], keys[i + 1])
		if top == Vector3.INF:
			_verdict("bridge %s" % way["name"], false, "no flat place 5 by 7 m on its deck, clear of the barriers")
		else:
			await _land("bridge %s" % way["name"], top, null)
		n += 1
		if guest or n >= 2:
			break
	if n == 0:
		_verdict("bridge", false, "no bridge on the map")


## A place on a bridge's deck stretch a helicopter can stand on: the middle of the stretch, or
## a lane's width to either side of it (a road's middle can carry a barrier), where the solid
## top is flat over the whole footprint and within 0.3 m of the deck's height.
func _deck_spot(a, b) -> Vector3:
	var ways = main.city.ways
	var fa: Vector2 = ways.flat(a)
	var fb: Vector2 = ways.flat(b)
	var f := (fa + fb) * 0.5
	var side := (fb - fa).normalized().orthogonal()
	await _hold_over(Vector3(f.x, 0, f.y))
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var skip := _skip()
	for off in [0.0, 3.5, -3.5, 5.5, -5.5, 2.0, -2.0]:
		var g: Vector2 = f + side * off
		var deck: float = ways.height_on(a, b, g.x, g.y)
		var mid := _down(space, Vector3(g.x, deck + 20.0, g.y), skip, 40.0)
		if mid == Vector3.INF or absf(mid.y - deck) > 0.3:
			continue
		var flat := true
		for o in _footprint():
			var q := _down(space, Vector3(g.x + o.x, deck + 20.0, g.y + o.z), skip, 40.0)
			flat = flat and q != Vector3.INF and absf(q.y - mid.y) < 0.15
		if flat:
			return mid
	return Vector3.INF


func _skids() -> void:
	for place in SKID_ROOFS:
		var at: Vector3 = SKID_ROOFS[place]
		await _hold_over(at)
		var top := _drawn_down(Vector3(at.x, main.ground(at).y + 80.0, at.z), 100.0)
		if top == Vector3.INF or top.y < main.ground(at).y + 3.0:
			_verdict("skids on %s" % place, false, "no roof drawn at %s" % str(at))
			continue
		var bad: Array = []
		var deepest := 0.0
		for n in 12:
			await _put(top + Vector3(0, 12.0 + 0.0013 * n, 0), 0.0)
			await _hold_still(2.0)
			var t := 0.0
			while t < 25.0 and not (t > 1.0 and _grounded() and craft.linear_velocity.length() < 0.2):
				_fly(-1.0, 0.0, 0.0, 0.0)
				await get_tree().physics_frame
				t += _dt
			await _for(1.0, -1.0)
			var low := 0.0
			for c in _skid_corners():
				low = minf(low, craft.to_global(c).y - top.y)
			deepest = minf(deepest, low)
			if low < -NEAR or absf(craft.global_position.y - top.y) > 0.5:
				bad.append(n)
		_verdict("skids on %s" % place, bad.is_empty(), "12 landings, the lowest a skid ended %+.2f m from the roof (%.2f allowed); those that sank: %s" % [deepest, -NEAR, str(bad) if not bad.is_empty() else "none"])


func _boat() -> void:
	# The houseboat is a home, not in the spawn menu: one is moored at each place in the map's
	# homes list that names it (core/home.gd). The nearest to the one on the Wend.
	var from: Vector3 = Vector3(-1016, 0, -239)
	for h in main.city.map.get("homes", []):
		if str(h.get("vehicle", h.get("home", ""))) == "base:houseboat" and h.has("at"):
			from = Vector3(float(h["at"][0]), 0, float(h["at"][1]))
			break
	await _hold_over(from)
	var boat: Node3D = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("def_id") == "base:houseboat" and (boat == null or _flat(v.global_position - from) < _flat(boat.global_position - from)):
			boat = v
	if boat == null:
		_verdict("houseboat", false, "no houseboat moored on the map (looked near %s)" % str(from))
		return
	await _hold_over(boat.global_position)
	var top := _top_of(boat)
	if top == Vector3.INF:
		_verdict("houseboat", false, "nothing flat found on top of it")
		return
	await _land("houseboat's roof, afloat", top, boat)


func _bus() -> void:
	var from: Vector3 = main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2]))
	var at := await _find_open(from, 80.0, 0.0, 2.0)
	if at == Vector3.INF:
		_verdict("bus", false, "no flat place for the bus")
		return
	var bus := await _spawn("base:bus", at + Vector3(0, 0.5, 0), 0.0)
	if bus == null:
		return
	await _wait(3.0)
	var top := _top_of(bus)
	if top == Vector3.INF:
		_verdict("bus", false, "nothing flat found on its roof")
	else:
		await _land("bus's roof, standing", top, bus)
	_remove(bus)


# --- landing and judging -----------------------------------------------------------------

## Let the helicopter down onto a place from 12 m over it, throttle right back, and judge it.
## `mover`: what the place is on, if it is a vehicle (its velocity is what "at rest" is against).
func _land(what: String, top: Vector3, mover: Node3D) -> void:
	if not is_instance_valid(craft) or me.vehicle != craft:
		if not await _board():
			return
	var yaw := 0.0
	if is_instance_valid(mover):
		yaw = mover.global_rotation.y
	await _put(top + Vector3(0, 12.0, 0), yaw)
	await _hold_still(2.0)
	var took := 0.0
	var worst := 0.0
	var start_health: float = craft.health
	while took < 25.0:
		_fly(-1.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt
		worst = maxf(worst, -craft.linear_velocity.y)
		if took > 1.0 and _grounded() and craft.linear_velocity.length() < 0.2:
			break
	await _for(3.0, -1.0)
	var j := _judge(top, mover)
	# (the skids are asked about what is up to 2 m over them: a helicopter 5 m down inside a building stands well on its
	# floor. So where it was let down is asked as well; a slope takes the lower skid up to 0.5 m under that.)
	var under := -INF
	for c in _skid_corners():
		under = maxf(under, top.y - craft.to_global(c).y)
	if mover == null and under > DEEP:
		j["ok"] = false
		j["note"] = "it is %.1f m under the place it was let down on" % under
	var ok: bool = j["ok"] and craft.health >= start_health - 1.0 and worst < SINK_MOST
	_verdict(what, ok, "sank at most %.1f m/s, down in %.1f s; skids over the drawn surface %s, over the solid %s; %s; moving %.2f m/s against it; inside a solid: %s; %.1f degrees from level; health %.0f of %.0f; at %s; under it %s" % [
			worst, took, j["drawn"], j["solid"], j["note"], j["moving"], j["inside"], j["tilt"], craft.health, start_health, str(craft.global_position.snapped(Vector3.ONE * 0.1)), _under])


func _judge(top: Vector3, mover: Node3D) -> Dictionary:
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var skip := _skip()
	var drawn: Array = []
	var solid: Array = []
	var ok := true
	var note := "every corner within %.0f cm" % (NEAR * 100.0)
	var known := 0
	for c in _skid_corners():
		var p: Vector3 = craft.to_global(c)
		var s := _down(space, p + Vector3.UP * 2.0, skip, 12.0)
		var d := _drawn_down(p + Vector3.UP * 2.0, 12.0, mover)
		var gs: float = p.y - s.y if s != Vector3.INF else 99.0
		var gd: float = p.y - d.y if d != Vector3.INF else gs
		if c == _skid_corners()[0]:
			var h := _ray(space, p + Vector3.UP * 2.0, 12.0, skip)
			_under = "drawn: %s; solid: %s" % [_last_mesh, str(h["collider"].get_path()).right(70) if not h.is_empty() else "none"]
			if not h.is_empty() and OS.get_cmdline_user_args().has("--helland-say"):
				for sh in h["collider"].get_children():
					if sh is CollisionShape3D and sh.shape is BoxShape3D:
						var g: Transform3D = sh.global_transform
						var hs: Vector3 = sh.shape.size * 0.5
						var lp: Vector3 = g.affine_inverse() * p
						if absf(lp.x) < hs.x + 0.5 and absf(lp.z) < hs.z + 0.5:
							print("HELLAND say: shape %s size %s top %.2f (skid %.2f)" % [sh.name, str(sh.shape.size), (g * Vector3(0, hs.y, 0)).y, p.y])
				print("HELLAND say: drawn top %.2f by %s" % [_drawn_down(p + Vector3.UP * 2.0, 12.0).y, _last_mesh])
		solid.append("%+.2f" % gs)
		drawn.append("%+.2f" % gd)
		var foot := _ray(space, p + Vector3.UP * 2.0, 12.0, skip)
		if absf(gs) <= NEAR and absf(gd) > NEAR and not foot.is_empty() and (foot["collider"] as Node).name == "WayDecks" and absf(gs - gd - DECK_GAP) <= DECK_SLACK:
			known += 1
		elif absf(gs) > NEAR or absf(gd) > NEAR:
			ok = false
			note = "a corner out by more than %.0f cm" % (NEAR * 100.0)
	if known > 0 and ok:
		note = "known shortfall at %d corners: the deck's road is drawn %.0f cm over its solid" % [known, DECK_GAP * 100.0]
	var rel: Vector3 = craft.linear_velocity - (mover.linear_velocity if is_instance_valid(mover) and mover is RigidBody3D else Vector3.ZERO)
	var inside := _inside(space, skip)
	if rel.length() > 0.3 or not inside.is_empty():
		ok = false
	var b: Basis = craft.global_basis
	return {"ok": ok, "drawn": "[" + " ".join(drawn) + "]", "solid": "[" + " ".join(solid) + "]", "note": note,
			"moving": rel.length(), "inside": "none" if inside.is_empty() else ", ".join(inside), "tilt": rad_to_deg(acos(clampf(b.y.y, -1.0, 1.0)))}


## The four ends of the two skids' undersides, in the helicopter's own space (from its solids:
## the long thin ones lowest down).
func _skid_corners() -> Array:
	var out: Array = []
	for s in craft.get_children():
		if s is CollisionShape3D and (s.shape is BoxShape3D or s.shape is CapsuleShape3D):
			var size: Vector3 = s.shape.size if s.shape is BoxShape3D else Vector3(s.shape.radius * 2.0, s.shape.radius * 2.0, s.shape.height)
			if size.z > 2.0 and size.x < 0.3 and size.y < 0.3 and s.position.y < 0.5:
				for e in [-0.45, 0.45]:
					out.append(s.position + Vector3(0, -size.y * 0.5, size.z * e))
	return out


## Each of the helicopter's solids, a little smaller than it is, tested against the world:
## the names of what it is inside.
func _inside(space: PhysicsDirectSpaceState3D, skip: Array[RID]) -> Array:
	var out: Array = []
	for s in craft.get_children():
		if not (s is CollisionShape3D) or s.disabled or not (s.shape is BoxShape3D or s.shape is CapsuleShape3D):
			continue
		var small: Shape3D
		if s.shape is CapsuleShape3D:
			small = CapsuleShape3D.new()
			small.radius = maxf(s.shape.radius - 0.03, 0.01)
			small.height = s.shape.height - 0.06
		else:
			small = BoxShape3D.new()
			small.size = (s.shape.size - Vector3.ONE * 0.06).max(Vector3.ONE * 0.02)
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = small
		q.transform = s.global_transform
		q.exclude = skip
		q.collision_mask = craft.collision_mask
		for hit in space.intersect_shape(q, 4):
			var who = hit.get("collider")
			if who != null and not (who is Area3D):
				out.append("%s (%s)" % [str(who.name), s.name])
	return out


func _grounded() -> bool:
	for w in craft.get_children():
		if w is VehicleWheel3D and w.is_in_contact():
			return true
	return craft.get_contact_count() > 0 if craft.has_method("get_contact_count") else false


# --- finding places ----------------------------------------------------------------------

## Every building kind on the map: the grid's letters and the placed blocks.
func _kinds_on_map() -> Array:
	var out: Array = []
	var map: Dictionary = main.city.map
	var legend: Dictionary = map.get("legend", {})
	for row in map.get("grid", {}).get("rows", []):
		for ch in str(row):
			if legend.has(ch) and not out.has(legend[ch]):
				out.append(legend[ch])
	for c in map.get("cells", []):
		if not out.has(str(c.get("block", ""))):
			out.append(str(c.get("block", "")))
	return out


## The square of a kind nearest the start.
func _nearest_cell(kind: String):
	var map: Dictionary = main.city.map
	var legend: Dictionary = map.get("legend", {})
	var grid: Dictionary = map.get("grid", {})
	var o: Array = grid.get("origin", [0, 0])
	var spawn := Vector2(float(map["spawn"][0]), float(map["spawn"][2])) / float(main.city.cell_size)
	var best = null
	var best_d := INF
	var rows: Array = grid.get("rows", [])
	for r in rows.size():
		var row := str(rows[r])
		for c in row.length():
			if legend.get(row[c], "") == kind:
				var k := Vector2i(int(o[0]) + c, int(o[1]) + r)
				var d := Vector2(k).distance_to(spawn)
				if d < best_d:
					best_d = d
					best = k
	for c in map.get("cells", []):
		if str(c.get("block", "")) == kind:
			var k := Vector2i(int(c["at"][0]), int(c["at"][1]))
			var d := Vector2(k).distance_to(spawn)
			if d < best_d:
				best_d = d
				best = k
	return best


## A square's drawn tops against its solids. "bare": flat drawn tops 5 m across with no solid
## at them; "best": the highest flat drawn top 5 m across that has its solid... or not (a
## landing is made where a player would put it down: on what they see).
func _scan(mid: Vector3, half: float) -> Dictionary:
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var skip := _skip()
	var meshes := _meshes_near(mid, half + 10.0)
	var bare: Array = []
	var best := Vector3.INF
	var model := ""                  # the mesh of the best place, and how high its solid is against it
	var looked := 0
	var tight := 0
	var x := -half + 2.0
	while x < half:
		var z := -half + 2.0
		while z < half:
			var p := Vector3(mid.x + x, 0, mid.z + z)
			var land: float = main.city.height(p.x, p.z)
			var d := _drawn_down_in(meshes, Vector3(p.x, land + 300.0, p.z), 400.0)
			if d != Vector3.INF and d.y > land + 3.0:
				looked += 1
				var flat := true
				var no_solid := true
				var solid_y := INF
				var mesh_name := ""
				for o in _footprint():
					var q: Vector3 = p + o
					var dq := _drawn_down_in(meshes, Vector3(q.x, land + 300.0, q.z), 400.0)
					if dq == Vector3.INF or absf(dq.y - d.y) > 0.15:
						flat = false
						if OS.get_cmdline_user_args().has("--helland-why"):
							_drawn_down_in(meshes, Vector3(p.x, land + 300.0, p.z), 400.0)
							print("HELLAND why: (%.1f, %.1f) %s drawn at %.2f is not flat: %s at (%+.1f, %+.1f)" % [p.x, p.z, _last_mesh.right(60), d.y, "nothing" if dq == Vector3.INF else "%.2f" % dq.y, o.x, o.z])
						break
					var sq := _down(space, Vector3(q.x, d.y + 2.0, q.z), skip, 400.0)
					if o == Vector3.ZERO:
						solid_y = sq.y if sq != Vector3.INF else -INF
						mesh_name = _last_mesh
					if sq != Vector3.INF and absf(sq.y - dq.y) < 0.1:
						no_solid = false
				if flat and no_solid:
					bare.append({"at": d, "solid": "%.2f" % solid_y, "mesh": mesh_name})
				if flat and (best == Vector3.INF or d.y > best.y):
					if _tail_room(meshes, d, land):
						best = d
						_drawn_down_in(meshes, Vector3(p.x, land + 300.0, p.z), 400.0)
						model = "%d %.2f" % [_last_mi.mesh.get_instance_id(), solid_y - d.y]
					else:
						tight += 1
			z += 4.0
		x += 4.0
	return {"bare": bare, "best": best, "looked": looked, "tight": tight, "model": model}


## Room for the tail behind a landing place: it reaches 6.5 m back, its boom 1.4 m over the skids and its fin 1.15 m.
## On a roof wall higher than that the tail rests, and the helicopter stands nose down (18 roofs, 2026-12-23).
func _tail_room(meshes: Array, d: Vector3, land: float) -> bool:
	for i in range(-1, 2):
		for j in range(36, 70):
			var q := _drawn_down_in(meshes, Vector3(d.x + i * 0.45, land + 300.0, d.z - j * 0.1), 400.0)
			if q != Vector3.INF and q.y > d.y + 1.0:
				return false
	return true


## The places a landing needs flat: a grid over 5.2 by 7.2 m (the skids and the body over them).
func _footprint() -> Array:
	var out: Array = [Vector3.ZERO]
	for i in range(-2, 3):
		for j in range(-2, 3):
			if i != 0 or j != 0:
				out.append(Vector3(FLAT * i / 2.0, 0, 3.6 * j / 2.0))
	return out


var _last_mesh := ""
var _last_mi: MeshInstance3D = null
var _square_roots: Dictionary = {}      # the built squares' roots, by instance id
var _under := ""


## The meshes drawn near a point (shown, not far-view stand-ins, not huge sheets like water). A big mesh that stands
## in a block is a building's, whatever its size: The Branches' roof is one mesh 642 m long, and leaving it out read
## what is 13 cm under it (the top homes, the galleries) as the drawn roof.
func _meshes_near(mid: Vector3, reach: float) -> Array:
	var out: Array = []
	_square_roots.clear()
	for k: Vector2i in main.city._up:
		var cell = main.city.cell_at(k)
		if cell is Dictionary and is_instance_valid(cell.get("root")):
			_square_roots[cell["root"].get_instance_id()] = true
	var area := AABB(Vector3(mid.x - reach, -1000, mid.z - reach), Vector3(reach * 2.0, 3000, reach * 2.0))
	for mi: MeshInstance3D in main.world.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or not mi.is_visible_in_tree() or mi.visibility_range_begin > 0.0:
			continue
		if mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		var box: AABB = mi.global_transform * mi.get_aabb()
		if box.size.x > 400.0 or box.size.z > 400.0:
			if not _in_a_block(mi):
				continue
			# (--helland-break=bigroof lifts each such mesh 0.3 m off its solid, once: The Branches' roofs must FAIL)
			if OS.get_cmdline_user_args().has("--helland-break=bigroof") and not mi.has_meta("helland_lifted"):
				mi.set_meta("helland_lifted", true)
				mi.global_position.y += 0.3
				box = mi.global_transform * mi.get_aabb()
		if not box.intersects(area):
			continue
		if _is_vehicle_part(mi):
			continue
		out.append([mi, box])
	return out


## Does this stand in a built square (a building, a wall), and not with the land, the water or the far view?
func _in_a_block(n: Node) -> bool:
	var p := n
	while p != null and p != main.world:
		if _square_roots.has(p.get_instance_id()):
			return true
		p = p.get_parent()
	return false


func _is_vehicle_part(n: Node) -> bool:
	var p := n
	while p != null:
		if p is VehicleBody3D or p is CharacterBody3D or p is RigidBody3D:
			return true
		p = p.get_parent()
	return false


## The first drawn surface straight down from a point (any mesh shown in the world near it).
func _drawn_down(from: Vector3, length: float, mover: Node3D = null) -> Vector3:
	var meshes := _meshes_near(from, 6.0)
	if is_instance_valid(mover):          # (a vehicle's own meshes are left out of _meshes_near; the one landed on is put back)
		for mi: MeshInstance3D in mover.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh != null and mi.is_visible_in_tree():
				meshes.append([mi, mi.global_transform * mi.get_aabb()])
	return _drawn_down_in(meshes, from, length)


func _drawn_down_in(meshes: Array, from: Vector3, length: float) -> Vector3:
	var best := Vector3.INF
	for pair in meshes:
		var box: AABB = pair[1]
		if from.x < box.position.x or from.x > box.end.x or from.z < box.position.z or from.z > box.end.z:
			continue
		var mi: MeshInstance3D = pair[0]
		var tm: TriangleMesh = _tri.get(mi.mesh)
		if tm == null:
			tm = mi.mesh.generate_triangle_mesh()
			if tm == null:
				continue
			_tri[mi.mesh] = tm
		var inv: Transform3D = mi.global_transform.affine_inverse()
		var a: Vector3 = inv * from
		var b: Vector3 = inv * (from + Vector3.DOWN * length)
		var hit: Dictionary = tm.intersect_segment(a, b)
		if hit.is_empty():
			continue
		var at: Vector3 = mi.global_transform * Vector3(hit["position"])
		if best == Vector3.INF or at.y > best.y:
			best = at
			_last_mi = mi
			_last_mesh = "%s" % mi.get_path().get_concatenated_names().right(60)
	return best


## Flat open ground (a solid that is the land itself, tilted between lo and hi degrees) near a point.
func _find_open(p: Vector3, reach: float, lo: float, hi: float) -> Vector3:
	await _hold_over(p)
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var skip := _skip()
	var x := -reach
	while x <= reach:
		var z := -reach
		while z <= reach:
			var q := Vector3(p.x + x, 0, p.z + z)
			var land: float = main.city.height(q.x, q.z)
			var hit := _ray(space, Vector3(q.x, land + 60.0, q.z), 120.0, skip)
			if not hit.is_empty() and absf(hit["position"].y - land) < 0.6 and float(main.city.water_at(q.x, q.z)) < land - 0.5:
				var t := rad_to_deg(acos(clampf(hit["normal"].y, -1.0, 1.0)))
				if t >= lo and t <= hi:
					var clear := true
					for o in [Vector3(4, 0, 0), Vector3(-4, 0, 0), Vector3(0, 0, 5), Vector3(0, 0, -5), Vector3(4, 0, 5), Vector3(-4, 0, -5)]:
						var h2 := _ray(space, Vector3(q.x + o.x, land + 60.0, q.z + o.z), 120.0, skip)
						var l2: float = main.city.height(q.x + o.x, q.z + o.z)
						clear = clear and not h2.is_empty() and absf(h2["position"].y - l2) < 0.6 and absf(rad_to_deg(acos(clampf(h2["normal"].y, -1.0, 1.0))) - t) < 3.0
					# Equal inclinations can face different ways across a crease.
					# For the slope trial, require one plane under both skids.
					if clear and lo > 0.0:
						var plane := Plane(hit["normal"], hit["position"])
						for end in _skid_corners():
							var foot := _ray(space, hit["position"] + end + Vector3.UP * 5.0, 10.0, skip)
							if foot.is_empty() or absf(plane.distance_to(foot["position"])) > NEAR * 0.5:
								clear = false
								break
					if clear:
						return hit["position"]
			z += 6.0
		x += 6.0
	return Vector3.INF


func _tilt_at(p: Vector3) -> float:
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var hit := _ray(space, p + Vector3.UP * 5.0, 10.0, _skip())
	return rad_to_deg(acos(clampf(hit["normal"].y, -1.0, 1.0))) if not hit.is_empty() else -1.0


## The highest flat place on top of a vehicle (ray down at its middle, from above it).
func _top_of(v: Node3D) -> Vector3:
	var space: PhysicsDirectSpaceState3D = get_viewport().get_world_3d().direct_space_state
	var skip := _skip()
	var hit := _ray(space, v.global_position + Vector3.UP * 20.0, 30.0, skip)
	if hit.is_empty() or hit["collider"] != v:
		return Vector3.INF
	return hit["position"]


func _find_water(from: Vector3, deep: float) -> Vector3:
	var r := 20.0
	while r < 3000.0:
		var steps := maxi(8, int(r / 20.0) * 4)
		for i in steps:
			var a := TAU * i / steps
			var p := from + Vector3(cos(a), 0, sin(a)) * r
			if float(main.city.water_at(p.x, p.z)) - main.city.height(p.x, p.z) > deep:
				var ok := true
				for d in [Vector3(20, 0, 0), Vector3(-20, 0, 0), Vector3(0, 0, 20), Vector3(0, 0, -20)]:
					ok = ok and float(main.city.water_at(p.x + d.x, p.z + d.z)) - main.city.height(p.x + d.x, p.z + d.z) > deep
				if ok:
					return p
		r += 20.0
	return Vector3.INF


# --- helpers -----------------------------------------------------------------------------

func _board() -> bool:
	var where: Vector3 = await _find_open(main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2])), 80.0, 0.0, 3.0)
	if where == Vector3.INF:
		where = main.ground(Vector3(main.city.map["spawn"][0], 0, main.city.map["spawn"][2]))
	craft = await _spawn("base:helicopter", where + Vector3(0, 0.6, 0), 0.0)
	if craft == null:
		return false
	if OS.get_cmdline_user_args().has("--helland-break=squareskids"):     # (shows "skids" fails: the skids as they were, square bars 10 cm thick)
		for c in craft.get_children():
			if c is CollisionShape3D and c.shape is CapsuleShape3D and c.position.y < 0.5:
				var bar := BoxShape3D.new()
				bar.size = Vector3(0.1, 0.1, 3.4)
				c.shape = bar
				c.rotation = Vector3.ZERO
				c.position.y = 0.08
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != craft:
		_verdict("boarding", false, "the player did not get into the helicopter")
		return false
	await _for(3.0, 0.0)          # the rotor up to speed
	return true


func _spawn(kind: String, where: Vector3, yaw: float) -> Node3D:
	me.global_position = where + Vector3(6, 1, 0) if me.vehicle == null else me.global_position
	main.rpc_id(1, "request_spawn", kind, Transform3D(Basis(Vector3.UP, yaw), where))
	await _wait(3.0)
	var v: Node3D = main.find_entity(kind, where, 8.0)
	if v == null:
		_verdict("spawn " + kind, false, "a %s could not be spawned at %s" % [kind, str(where)])
	return v


func _remove(v: Node3D) -> void:
	if is_instance_valid(v):
		main.rpc_id(1, "request_remove", str(v.name))


## Hold the helicopter (and so the player and what is built round them) high over a place
## until the city is built under it.
func _hold_over(p: Vector3) -> void:
	if not is_instance_valid(craft):
		me.global_position = Vector3(p.x, main.city.height(p.x, p.z) + 3.0, p.z)
	else:
		craft.freeze = true
		craft.global_position = Vector3(p.x, main.city.height(p.x, p.z) + 120.0, p.z)
	var took := 0.0
	while took < 20.0 and not main.city.ground_ready(Vector3(p.x, 0, p.z)):
		await _wait(0.25)
		took += 0.25
	await _wait(3.0)
	if is_instance_valid(craft):
		craft.freeze = false


func _put(at: Vector3, yaw: float) -> void:
	craft.global_transform = Transform3D(Basis(Vector3.UP, yaw), at)
	craft.linear_velocity = Vector3.ZERO
	craft.angular_velocity = Vector3.ZERO
	await get_tree().physics_frame


func _hold_still(seconds: float) -> void:
	var at: Transform3D = craft.global_transform
	var took := 0.0
	while took < seconds:
		craft.global_transform = at
		craft.linear_velocity = Vector3.ZERO
		craft.angular_velocity = Vector3.ZERO
		if me.vehicle == craft:
			_fly(0.0, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt


func _skip() -> Array[RID]:
	var out: Array[RID] = []
	if is_instance_valid(craft):
		out.append(craft.get_rid())
	if me is CollisionObject3D:
		out.append(me.get_rid())
	return out


func _ray(space: PhysicsDirectSpaceState3D, from: Vector3, length: float, skip: Array[RID]) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * length)
	q.exclude = skip
	return space.intersect_ray(q)


func _down(space: PhysicsDirectSpaceState3D, from: Vector3, skip: Array[RID], length: float) -> Vector3:
	var hit := _ray(space, from, length, skip)
	return Vector3.INF if hit.is_empty() else hit["position"]


func _for(seconds: float, throttle: float) -> void:
	var took := 0.0
	while took < seconds:
		_fly(throttle, 0.0, 0.0, 0.0)
		await get_tree().physics_frame
		took += _dt


func _fly(throttle: float, roll: float, brake: float, pitch: float) -> void:
	me.auto_drive = Vector4(throttle, roll, brake, pitch)


func _verdict(what: String, ok: bool, detail: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("HELLAND %s %s: %s: %s" % ["guest" if _guest else "host", "ok" if ok else "FAIL", what, detail])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
