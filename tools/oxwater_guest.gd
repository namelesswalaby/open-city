extends Node
## Check, both halves (Iteration 935's owed guest half): Oxgate's open water on a guest's screen.
##     -- --host --oxwaterguest --map=base:region --bake-dir=A --port=N        the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --oxwaterguest --map=base:region --bake-dir=B --port=N   the guest, beside it
## The same places tools/oxgate_water.gd plays on the host alone (its constants are read from it), now with a guest:
##   G1 the same water: along the builder's routes, the shore and the ramp (every ~100 m, some 150 places) the
##      guest's ground and its waterline are the host's, to 2 cm
##   G2 a car: the guest asks for a sedan on the road above the ramp (the real request_spawn), gets in and drives it
##      down the ramp into the water; it never stops on dry ground, and the host's copy and the guest's end within
##      3 m of each other; on dry ground the host's copy stands on it (not through it, not floating)
##   G3 the host drives a motorboat west along piece 2's route with the guest riding in it: the host has the guest
##      in a seat, the guest says it is in the boat, both copies of the boat are within 4 m and the host's boat
##      is never aground
##   G4 the guest drives a motorboat of its own (asked for with request_spawn) west to within 55 m of the west end and
##      back, then out along the builder's route north: never aground, there, and both copies within 4 m
##   G5 the guest stands on the steepest bank: walks up from its foot to the top and stands there, and the host
##      has it within 2.5 m, on the ground (not through it, not floating)
## Ends with OXWATERGUEST: PASS or FAIL (n). Made faults, on the guest alone, each must FAIL:
##   --oxwaterguest-break=wet    the guest's waterline is 1 m high (G1)
##   --oxwaterguest-break=lift   the guest shows every vehicle and its own body 3 m high (G2 to G5)

const OW := preload("res://tools/oxgate_water.gd")

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var guest := 0
var only := ""
var _rep = null
var ramp: Array = []
var line := PackedVector2Array()
var face := 66.0


func run(m: Node) -> void:
	main = m
	name = "OxWaterGuest"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	_load()
	if not multiplayer.is_server():
		await _guest_half()
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty() or ramp.is_empty():
		_say(not ramp.is_empty(), "the map has the earthwork %s (map %s)" % [OW.NAME, main.map_id])
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxwaterguest-only="):
			only = a.get_slice("=", 1)
	if only in ["", "water"]:
		await _same_water()
	if only in ["", "car"]:
		await _guest_car()
	if only in ["", "hostboat"]:
		await _host_boat()
	if only in ["", "boat"]:
		await _guest_boat()
	if only in ["", "bank"]:
		await _bank()
	_finish()


func _load() -> void:
	city = main.city
	ramp = []
	line = PackedVector2Array()
	for e in city.map.get("earthworks", []):
		if str(e.get("name", "")) == OW.NAME:
			ramp = e["ramps"][0]["run"]
			face = float(e["face"])
			for p in e["levels"][0]["line"]:
				line.append(Vector2(float(p[0]), float(p[1])))


func _finish() -> void:
	print("OXWATERGUEST: %s" % ("PASS" if failed == 0 and said >= (18 if only == "" else 1) else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 and said >= (18 if only == "" else 1) else 1)


# ---- the host's half ----------------------------------------------------------------------------------------------

func _places() -> PackedVector2Array:
	var pts := PackedVector2Array()
	var runs: Array = [OW.ROUTE_W, OW.ROUTE, OW.SHORE_AT]
	for r: Array in runs:
		for i in r.size():
			pts.append(r[i])
			if i + 1 < r.size() and r != OW.SHORE_AT:
				var n := int(r[i].distance_to(r[i + 1]) / 100.0)
				for k in range(1, n):
					pts.append(r[i].lerp(r[i + 1], float(k) / n))
	for r in ramp:
		pts.append(Vector2(float(r[0]), float(r[1])))
	return pts


func _same_water() -> void:
	var pts := _places()
	var here := _probe(pts)
	var there = await _ask("water", [pts])
	if there == null:
		_say(false, "G1 the guest answered")
		return
	var worst_g := 0.0
	var worst_w := 0.0
	var at := Vector2.ZERO
	for i in pts.size():
		var dg := absf(float(here[i][0]) - float(there["r"][i][0]))
		var dw := absf(float(here[i][1]) - float(there["r"][i][1]))
		if dg > worst_g or dw > worst_w:
			at = pts[i]
		worst_g = maxf(worst_g, dg)
		worst_w = maxf(worst_w, dw)
	var wet := 0
	for h in here:
		wet += 1 if float(h[0]) < float(h[1]) else 0
	_say(wet > 20, "G1 the route's places include water (%d of %d wet)" % [wet, pts.size()])
	_say(worst_g <= 0.02 and worst_w <= 0.02, "G1 the same ground and waterline at %d places: the ground differs %.3f m at most, the waterline %.3f m (worst near (%.0f, %.0f))" % [pts.size(), worst_g, worst_w, at.x, at.y])


func _guest_car() -> void:
	var start := Vector2(OW.ROAD_END.x, OW.ROAD_END.y - 40.0)
	await _put_guest(Vector3(start.x - 4.0, _h(start.x - 4.0, start.y) + 0.5, start.y))
	var before := _made_names()
	await _ask("spawn", [OW.CAR, Vector3(start.x, _h(start.x, start.y) + 0.8, start.y), PI])
	await _wait(2.0)
	var car := _new_vehicle(before)
	_say(car != null, "G2 the guest's request made a sedan on the road above the ramp")
	if car == null:
		return
	var inn = await _ask("enter", [str(car.name)])
	_say(inn != null and inn["in"], "G2 the guest got in (%s)" % str(inn))
	if inn == null or not inn["in"]:
		return
	var watch := {"dy_min": INF, "dy_max": -INF, "wet": 0}
	var res = await _ask("drive_car", [str(car.name)], 90.0, str(car.name), watch)
	if res == null:
		_say(false, "G2 the guest finished its drive")
		return
	var theirs: Vector3 = res["end"]
	var mine := car.global_position
	_say(res["water"] > 0.0 and res["slowest_dry"] > 1.0, "G2 the guest drove down the ramp into the water (after %.1f s; slowest on dry ground past the road %.1f m/s)" % [res["water"], res["slowest_dry"]])
	_say(mine.distance_to(theirs) <= 3.0, "G2 the car's end: the host has it %.2f m from the guest's (host (%.0f, %.1f, %.0f), guest (%.0f, %.1f, %.0f))" % [mine.distance_to(theirs), mine.x, mine.y, mine.z, theirs.x, theirs.y, theirs.z])
	_say(watch["dy_min"] > -0.6 and watch["dy_max"] < 2.5, "G2 on dry ground the host's car stands on it, not through it or over it (%.2f to %.2f m over the ground, %d looks in the water)" % [watch["dy_min"], watch["dy_max"], watch["wet"]])
	await _ask("exit", [])
	await _wait(1.0)
	car.queue_free()


func _host_boat() -> void:
	var end := Vector2(float(ramp[-1][0]), float(ramp[-1][1]))
	var before := Vector2(float(ramp[-2][0]), float(ramp[-2][1]))
	var out := (end - before).normalized()
	var at := end + out * 4.0
	await _put_host(Vector3(at.x - 6.0, 1.0, at.y))
	var v: Node3D = main.spawn_entity({"id": OW.BOAT, "xform": Transform3D(Basis.looking_at(-Vector3(out.x, 0, out.y), Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.y)) + 0.3, at.y)), "transient": true})
	await _wait(2.0)
	_say(v != null, "G3 a motorboat is put at the ramp's wet end")
	if v == null:
		return
	for side in [-2.6, 2.6, -3.5, 3.5]:
		me.velocity = Vector3.ZERO
		me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(0.8)
		if me.vehicle == v:
			break
	_say(me.vehicle == v, "G3 the host drives the boat")
	if me.vehicle != v:
		return
	await _put_guest(v.to_global(Vector3(3.0, 1.0, 0.0)))
	var inn = await _ask("enter", [str(v.name)])
	_say(inn != null and inn["in"] and v.riders.has(guest), "G3 the guest rides in the host's boat (guest: %s; host's seats %s)" % [str(inn), str(v.riders)])
	var west: Array = OW.ROUTE_W.duplicate()
	var res: Dictionary = await _drive_boat(v, west, OW.EDGE_X + 55.0)
	await _wait(2.0)
	var seen = await _ask("where", [str(v.name)])
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	_say(res["reached"] and res["aground"] == 0, "G3 west with a guest aboard: %s, aground in %d steps, the least under the keel %.2f m" % ["there" if res["reached"] else "short at (%.0f, %.0f)" % [res["at"].x, res["at"].y], res["aground"], res["least"]])
	if seen != null and gp != null:
		var theirs: Vector3 = seen["vehicle"]
		_say(v.global_position.distance_to(theirs) <= 4.0 and seen["in"], "G3 the guest still rides, and its boat is %.2f m from the host's" % v.global_position.distance_to(theirs))
		_say(gp.global_position.distance_to(v.global_position) <= 6.0 and v.riders.has(guest), "G3 the host has the guest's body %.2f m from the boat, in its seat" % gp.global_position.distance_to(v.global_position))
	else:
		_say(false, "G3 the guest says where the boat is")
	await _ask("exit", [])
	me._use()
	await _wait(1.0)
	v.queue_free()


func _guest_boat() -> void:
	var end := Vector2(float(ramp[-1][0]), float(ramp[-1][1]))
	var before := Vector2(float(ramp[-2][0]), float(ramp[-2][1]))
	var out := (end - before).normalized()
	var at := end + out * 4.0
	await _put_guest(Vector3(at.x - 6.0, 1.0, at.y))
	var made := _made_names()
	await _ask("spawn", [OW.BOAT, Vector3(at.x, float(city.water_at(at.x, at.y)) + 0.3, at.y), 0.0])
	await _wait(2.0)
	var v := _new_vehicle(made)
	_say(v != null, "G4 the guest's request made a motorboat in the water")
	if v == null:
		return
	var inn = await _ask("enter", [str(v.name)])
	_say(inn != null and inn["in"], "G4 the guest is at the helm (%s)" % str(inn))
	if inn == null or not inn["in"]:
		return
	var west: Array = OW.ROUTE_W.duplicate()
	var wback: Array = OW.ROUTE_W.duplicate()
	wback.reverse()
	wback.append(end + out * 60.0)
	var res_w = await _ask("drive_boat", [str(v.name), west, OW.EDGE_X + 55.0], 400.0, str(v.name))
	var res_b = await _ask("drive_boat", [str(v.name), wback.slice(1), -INF], 400.0, str(v.name))
	var res_n = await _ask("drive_boat", [str(v.name), OW.ROUTE.duplicate(), -INF], 600.0, str(v.name))
	if res_w == null or res_b == null or res_n == null:
		_say(false, "G4 the guest finished its three legs")
		return
	var theirs: Vector3 = res_n["end"]
	_say(res_w["reached"] and res_b["reached"] and res_w["aground"] == 0 and res_b["aground"] == 0, "G4 west along piece 2 and 3 to within 55 m of the west end and back: %s and %s, aground in %d and %d steps" % [res_w["reached"], res_b["reached"], res_w["aground"], res_b["aground"]])
	_say(res_n["reached"] and res_n["aground"] == 0, "G4 north out along the builder's route: %s, aground in %d steps, the least under the keel %.2f m" % ["there" if res_n["reached"] else "SHORT at (%.0f, %.0f)" % [res_n["at"].x, res_n["at"].y], res_n["aground"], res_n["least"]])
	_say(v.global_position.distance_to(theirs) <= 4.0 and v.global_basis.y.dot(Vector3.UP) > 0.8, "G4 the host's boat is %.2f m from the guest's and upright (%.2f)" % [v.global_position.distance_to(theirs), v.global_basis.y.dot(Vector3.UP)])
	await _ask("exit", [])
	await _wait(1.0)
	v.queue_free()


func _bank() -> void:
	var best := 0
	for n in line.size():
		if line[n].distance_to(OW.STEEPEST) < line[best].distance_to(OW.STEEPEST):
			best = n
	var p: Vector2 = line[best]
	var tan := (line[(best + 1) % line.size()] - line[(best - 1 + line.size()) % line.size()]).normalized()
	var nrm := Vector2(-tan.y, tan.x)
	if _depth(p + nrm * 5.0) < 0.0:
		nrm = -nrm
	var foot := p
	var low := INF
	for d in range(0, int(face) + 1):
		var q := p + nrm * d
		var h := _h(q.x, q.y)
		if h < low - 0.01:
			low = h
			foot = q
	var top := p - nrm * 6.0
	var top_h := _h(top.x, top.y)
	await _put_guest(Vector3(foot.x, low + 0.2, foot.y))
	await _wait(1.0)
	var res = await _ask("climb", [foot, top, -nrm], 90.0)
	if res == null:
		_say(false, "G5 the guest climbed")
		return
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	var mine := gp.global_position if gp != null else Vector3.INF
	var theirs: Vector3 = res["at"]
	_say(res["top"], "G5 the guest walked up the steepest bank at (%.0f, %.0f) from its foot to the top %.0f m off (%.1f s)" % [p.x, p.y, foot.distance_to(top), res["t"]])
	var dy := mine.y - _h(mine.x, mine.z)
	_say(mine.distance_to(theirs) <= 2.5 and dy > -0.5 and dy < 2.0, "G5 standing there, the host has the guest %.2f m from where it says it is, %.2f m over the ground (the top is at %.1f m)" % [mine.distance_to(theirs), dy, top_h])


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _depth(p: Vector2) -> float:
	var best := INF
	var n := line.size()
	for i in n:
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % n])))
	var votes := 0
	for jit in [Vector2.ZERO, Vector2(0.37, 0.11), Vector2(-0.21, 0.29)]:
		votes += 1 if Geometry2D.is_point_in_polygon(p + jit, line) else 0
	return sqrt(best) if votes >= 2 else -sqrt(best)


func _put_host(at: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 30.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0


func _put_guest(at: Vector3) -> void:
	await _ask("exit", [])
	var gp: Node = main.players.get_node_or_null(str(guest))
	gp.teleport.rpc_id(guest, at)
	await _wait(1.0)
	await _ask("ground", [at], 40.0)
	gp.teleport.rpc_id(guest, at)
	await _wait(1.0)


func _made_names() -> Array:
	var out := []
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v):
			out.append(str(v.name))
	return out


func _new_vehicle(before: Array) -> Node3D:
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and not before.has(str(v.name)):
			return v
	return null


## The host's own boat run (the same as tools/oxgate_water.gd's _drive, less its logging).
func _drive_boat(v: Node3D, places: Array, stop_x: float) -> Dictionary:
	return await _steer_boat(v, places, stop_x)


## Asks the guest to do `what`; the answer, or null when it does not come in `secs`. `watch`: the host's own copy
## of the vehicle of that name is looked at every 0.25 s meanwhile, its height over the ground noted in `into`.
func _ask(what: String, args: Array, secs := 20.0, watch := "", into := {}):
	_rep = null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.25)
		t += 0.25
		if watch != "":
			for v in get_tree().get_nodes_in_group("vehicles"):
				if str(v.name) == watch and is_instance_valid(v):
					var p := (v as Node3D).global_position
					var g := _h(p.x, p.z)
					if p.y < float(city.water_at(p.x, p.z)):
						into["wet"] = int(into.get("wet", 0)) + 1
					elif into.has("dy_min"):
						into["dy_min"] = minf(into["dy_min"], p.y - g)
						into["dy_max"] = maxf(into["dy_max"], p.y - g)
	return _rep


# ---- both halves ----------------------------------------------------------------------------------------------------

func _probe(pts: PackedVector2Array) -> Array:
	var out := []
	var lift := 1.0 if (not multiplayer.is_server() and OS.get_cmdline_user_args().has("--oxwaterguest-break=wet")) else 0.0
	for p in pts:
		out.append([_h(p.x, p.y), float(city.water_at(p.x, p.y)) + lift])
	return out


func _lift() -> float:
	return 3.0 if (not multiplayer.is_server() and OS.get_cmdline_user_args().has("--oxwaterguest-break=lift")) else 0.0


func _find(vname: String) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if str(v.name) == vname and is_instance_valid(v):
			return v
	return null


func _steer_boat(v: Node3D, places: Array, stop_x: float) -> Dictionary:
	var b: Dictionary = v.boat
	var t := 0.0
	var aground := 0
	var least := INF
	var next := 0
	var braking := false
	var braked := 0
	var still := 0.0
	var last_pos := Vector2(v.global_position.x, v.global_position.z)
	var last_log := 0.0
	while (next < places.size() or braking) and t < 400.0:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		if pos.x <= stop_x and not braking:       # (as near the west end as asked: brake, and go on measuring: the boat comes to rest short of the shallows, and its last metres are the ones beside the bank)
			braking = true
			next = places.size()
			me.auto_drive = Vector3(-1.0, 0.0, 0.0)
		var target := Vector2.ZERO
		if not braking:
			target = places[next]
			if pos.distance_to(target) < 30.0:
				next += 1
				continue
			var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
			var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
			var want := (target - pos).normalized()
			var err := atan2(want.dot(side), want.dot(fwd))
			var thr := 1.0 if absf(err) < 0.7 else 0.45
			if stop_x > -INF and pos.x < stop_x + 150.0:
				thr = minf(thr, 0.15)
			me.auto_drive = Vector3(thr, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var under := INF
		for p_local: Vector3 in b["hull"]:
			var p: Vector3 = v.global_transform * p_local
			under = minf(under, p.y - _h(p.x, p.z))
		least = minf(least, under)
		if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
			aground += 1
		if braking:
			braked += 1
			if braked >= 180:      # (3 s of braking, every step of it measured above)
				me.auto_drive = Vector3.ZERO
				break
		if t - last_log >= 2.0:
			last_log = t
			if int(t) % 10 < 2:
				print("OXWATERGUEST %s boat t %.0f (%.0f, %.0f) %.1f m/s heading (%.0f, %.0f) driver %s" % ["host" if multiplayer.is_server() else "guest", t, pos.x, pos.y, v.linear_velocity.length(), target.x, target.y, str(me.vehicle == v)])
			still = still + 2.0 if pos.distance_to(last_pos) < 3.0 else 0.0
			last_pos = pos
			if still >= 20.0:
				break
	me.auto_drive = Vector3.ZERO
	return {"reached": next >= places.size(), "braked": braked, "time": t, "aground": aground, "least": least, "at": Vector2(v.global_position.x, v.global_position.z), "end": v.global_position + Vector3(0, _lift(), 0)}


func _steer_car(car: Node3D) -> Dictionary:
	var path: Array = []
	for r in ramp:
		path.append(Vector2(float(r[0]), float(r[1])))
	var end: Vector2 = path[-1]
	path.append(end + (end - path[-2]).normalized() * 40.0)
	var next := 0
	var t := 0.0
	var water := -1.0
	var slowest := INF
	while t < 60.0:
		var pos := Vector2(car.global_position.x, car.global_position.z)
		while next < path.size() - 1 and pos.distance_to(path[next]) < 8.0:
			next += 1
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var side := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want: Vector2 = (path[next] - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(0.5 if speed < 8.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var wet: bool = _h(pos.x, pos.y) < float(city.water_at(pos.x, pos.y))
		if t > 3.0 and not wet and speed < slowest and pos.distance_to(OW.ROAD_END) < 230.0 and pos.y > OW.ROAD_END.y:
			slowest = speed
		if wet and water < 0.0:
			water = t
		if water > 0.0 and t > water + 10.0:
			break
	me.auto_drive = Vector3.ZERO
	return {"water": water, "slowest_dry": slowest, "end": car.global_position + Vector3(0, _lift(), 0)}


func _do(what: String, a: Array) -> Dictionary:
	if main.city != city or ramp.is_empty():
		_load()
	match what:
		"water":
			return {"r": _probe(a[0])}
		"spawn":
			main.request_spawn.rpc(str(a[0]), Transform3D(Basis(Vector3.UP, float(a[2])), a[1]))
			return {"ok": true}
		"ground":
			var at: Vector3 = a[0]
			city.refresh()
			var waited := 0.0
			while not city.ground_ready(at) and waited < 30.0:
				await get_tree().physics_frame
				waited += 1.0 / 60.0
			return {"ready": city.ground_ready(at), "after": waited}
		"enter":
			var v := _find(str(a[0]))
			var waited := 0.0
			while v == null and waited < 8.0:
				await _wait(0.25)
				waited += 0.25
				v = _find(str(a[0]))
			if v == null:
				return {"in": false, "why": "no such vehicle here"}
			for side in [-1.8, 1.8, -2.4, 2.4, -2.6, 2.6, -3.5, 3.5]:
				me.velocity = Vector3.ZERO
				me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
				await _wait(0.5)
				me._use()
				await _wait(1.0)
				if me.vehicle == v:
					return {"in": true}
			return {"in": false, "why": "stayed outside"}
		"exit":
			if me.vehicle != null:
				me._use()
				await _wait(0.8)
			return {"in": me.vehicle != null}
		"where":
			var v2 := _find(str(a[0]))
			return {"in": me.vehicle != null and me.vehicle == v2, "vehicle": (v2.global_position + Vector3(0, _lift(), 0)) if v2 != null else Vector3.INF}
		"drive_car":
			var car := _find(str(a[0]))
			if car == null or me.vehicle != car:
				return {"water": -1.0, "slowest_dry": 0.0, "end": Vector3.INF}
			return await _steer_car(car)
		"drive_boat":
			var bt := _find(str(a[0]))
			if bt == null or me.vehicle != bt:
				return {"reached": false, "time": 0.0, "aground": 0, "least": 0.0, "at": Vector2.ZERO, "end": Vector3.INF}
			return await _steer_boat(bt, a[1], float(a[2]))
		"climb":
			var foot: Vector2 = a[0]
			var top: Vector2 = a[1]
			var dir: Vector2 = a[2]
			me.rotation.y = atan2(-dir.x, -dir.y)
			me.velocity = Vector3.ZERO
			await _wait(0.5)
			Input.action_press("move_fwd")
			var t := 0.0
			var got := false
			while t < 60.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
				var here := Vector2(me.global_position.x, me.global_position.z)
				if here.distance_to(foot) >= foot.distance_to(top) - 1.0:
					got = true
					break
			Input.action_release("move_fwd")
			await _wait(3.0)
			return {"top": got, "t": t, "at": me.global_position + Vector3(0, _lift(), 0)}
	return {}


# ---- the guest's half -----------------------------------------------------------------------------------------------

@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("OXWATERGUEST guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _guest_half() -> void:
	print("OXWATERGUEST guest: in")
	var t := 0.0
	while t < 1500.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("OXWATERGUEST guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("OXWATERGUEST %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
