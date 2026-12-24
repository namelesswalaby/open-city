extends Node
## Check, both halves (the gorge's guest half; Windows 741): Oxgate's gorge at Main and Main Street's bridge on a guest's screen.
##     -- --host --gorgeguest --map=base:region --bake-dir=A --port=N        the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --gorgeguest --map=base:region --bake-dir=B --port=N   the guest, beside it
##     ... --gorgeguest-only=water|car|bank|boat   one part
##   H1 the same ground and waterline: at ~110 places (the river's middle, both banks, the bridge's line, the park) the
##      guest's ground and waterline are the host's, to 2 cm
##   H2 the guest asks for a sedan on Main Street at the bridge's west end and drives it over the bridge east, then back
##      west: each time it gets across; the host's copy is within 3 m of the guest's at each end; and all the way the host's
##      copy is on the deck (not through it, not floating over it)
##   H3 the guest stands on the west bank's top and on the east bank's (Water Street's side): the host has it within 2.5 m
##      of where it says, on the ground, not through it, not floating
##   H4 the guest asks for a motorboat on the river beside the park, drives it south down the gorge and back to the bridge's
##      line: never aground, the host's copy within 4 m, upright; the host rides another boat the same way (as a second
##      boat on the water with the guest's, and sees the guest's)
## Ends with GORGEGUEST: PASS or FAIL (n). Made faults, on the guest alone, each must FAIL:
##   --gorgeguest-break=wet    the guest's waterline is 1 m high (H1)
##   --gorgeguest-break=short  (host) the sail back stops short of the bridge's span (H4's span line)
##   --gorgeguest-break=lift   the guest shows every vehicle and its own body 3 m high (H2 to H4)

const OG := preload("res://tools/oxgate_gorge.gd")

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var guest := 0
var only := ""
var _rep = null
var deck := {}


func run(m: Node) -> void:
	main = m
	name = "GorgeGuest"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gorgeguest-only="):
			only = a.get_slice("=", 1)
	if not multiplayer.is_server():
		await _guest_half()
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty():
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	if only in ["", "water"]:
		await _same_water()
	if only in ["", "car"]:
		await _bridge_car()
	if only in ["", "bank"]:
		await _banks()
	if only in ["", "boat"]:
		await _boats()
	_finish()


func _finish() -> void:
	var want := 16 if only == "" else 1
	print("GORGEGUEST: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 and said >= want else 1)


func _water_level() -> float:
	return float(city.water_at(-8300.0, OG.MAIN + 25.0))


func _places() -> PackedVector2Array:
	var pts := PackedVector2Array()
	for p: Vector2 in OG.MIDDLE:
		pts.append(p)
		pts.append(p + Vector2(-60, 0))
		pts.append(p + Vector2(60, 0))
		pts.append(p + Vector2(-120, 0))
		pts.append(p + Vector2(120, 0))
	for x in range(int(OG.WEST_TOP) - 20, int(OG.TOP) + 21, 20):
		pts.append(Vector2(x, OG.MAIN))
		pts.append(Vector2(x, OG.MAIN + 1.75))
	for p: Vector2 in OG.PROBES:
		pts.append(p)
	return pts


func _same_water() -> void:
	var pts := _places()
	var here := _probe(pts)
	var there = await _ask("water", [pts], 40.0)
	if there == null:
		_say(false, "H1 the guest answered")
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
	_say(wet > 15, "H1 the places include the river (%d of %d wet)" % [wet, pts.size()])
	_say(worst_g <= 0.02 and worst_w <= 0.02, "H1 the same ground and waterline at %d places: the ground differs %.3f m at most, the waterline %.3f m (worst near (%.0f, %.0f))" % [pts.size(), worst_g, worst_w, at.x, at.y])


## The deck's top along the road's south lane, read by the host from above, before any car is on it.
func _read_deck() -> void:
	await _put_host(Vector3(-8250.0, 40.0, OG.MAIN + 30.0))
	await _wait(2.0)
	for x in range(int(floor((OG.WEST_TOP - 40.0) / 10.0)) * 10, int(OG.TOP) + 41, 10):
		for lane: float in [1.75, -1.75]:
			var q := PhysicsRayQueryParameters3D.create(Vector3(x, 60.0, OG.MAIN + lane), Vector3(x, -10.0, OG.MAIN + lane))
			q.exclude = [me.get_rid()]
			var hit := me.get_world_3d().direct_space_state.intersect_ray(q)
			deck["%d_%.2f" % [x, lane]] = float(hit["position"].y) if not hit.is_empty() else -99.0


func _bridge_car() -> void:
	await _read_deck()
	var xs := PackedFloat32Array()
	for k in deck:
		xs.append(float(str(k).get_slice("_", 0)))
	var onbridge := 0
	for k in deck:
		if float(str(k).get_slice("_", 0)) > OG.WEST_TOP and float(str(k).get_slice("_", 0)) < OG.TOP and float(deck[k]) > _water_level() + 3.0:
			onbridge += 1
	_say(onbridge > 40, "H2 the host reads the deck over the gorge (%d lane places over the water)" % onbridge)
	for dir: float in [1.0, -1.0]:
		var lane := 1.75 * dir
		var x0 := (OG.WEST_TOP - 30.0) if dir > 0.0 else (OG.TOP + 30.0)
		var x1 := (OG.TOP + 30.0) if dir > 0.0 else (OG.WEST_TOP - 30.0)
		var start := Vector3(x0, _h(x0, OG.MAIN + lane) + 0.8, OG.MAIN + lane)
		await _put_guest(start + Vector3(0.0, 0.0, 4.0))
		var before := _made_names()
		await _ask("spawn", [OG_CAR, start, PI * 0.5 * dir])
		await _wait(2.0)
		var car := _new_vehicle(before)
		var what := "east" if dir > 0.0 else "west"
		if car == null:
			_say(false, "H2 %s: the guest's request made a sedan on Main Street" % what)
			continue
		var inn = await _ask("enter", [str(car.name)])
		if inn == null or not inn["in"]:
			_say(false, "H2 %s: the guest got in (%s)" % [what, str(inn)])
			car.queue_free()
			continue
		var watch := {"lo": INF, "hi": -INF, "lane": lane}
		var res = await _ask("drive_to", [str(car.name), Vector2(x1, OG.MAIN + lane), Vector2(x0, OG.MAIN + lane)], 120.0, str(car.name), watch)
		if res == null:
			_say(false, "H2 %s: the guest finished its drive" % what)
		else:
			var theirs: Vector3 = res["end"]
			var mine := car.global_position
			_say(res["reached"] and mine.distance_to(theirs) <= 3.0, "H2 %s over the bridge: %s in %.0f s; the host's car is %.2f m from the guest's at the end ((%.0f, %.1f, %.0f))" % [what, "across" if res["reached"] else "SHORT at (%.0f, %.0f)" % [res["at"].x, res["at"].y], res["time"], mine.distance_to(theirs), mine.x, mine.y, mine.z])
			_say(watch["lo"] > -0.6 and watch["hi"] < 2.2, "H2 %s: the host's car stays on the deck (%.2f to %.2f m over it, %d looks)" % [what, watch["lo"], watch["hi"], watch.get("n", 0)])
		await _ask("exit", [])
		await _wait(1.0)
		car.queue_free()


func _banks() -> void:
	for spot: Dictionary in [{"n": "west bank's top", "at": Vector3(OG.WEST_TOP - 6.0, 0.0, OG.MAIN + 25.0)}, {"n": "east bank's top", "at": Vector3(OG.TOP + 6.0, 0.0, OG.MAIN + 25.0)}, {"n": "park shore", "at": Vector3(OG.SHORE + 10.0, 0.0, OG.MAIN + 25.0)}]:
		var at: Vector3 = spot["at"]
		at.y = _h(at.x, at.z) + 0.3
		await _put_guest(at)
		await _wait(1.5)
		var res = await _ask("stand", [], 20.0)
		var gp: Node3D = main.players.get_node_or_null(str(guest))
		if res == null or gp == null:
			_say(false, "H3 the guest at the %s answered" % spot["n"])
			continue
		var mine := gp.global_position
		var dy := mine.y - _h(mine.x, mine.z)
		var theirs: Vector3 = res["at"]
		_say(mine.distance_to(theirs) <= 2.5 and dy > -0.5 and dy < 1.5, "H3 on the %s: the host has the guest %.2f m from where it says, %.2f m over the ground (%s)" % [spot["n"], mine.distance_to(theirs), dy, res["stance"]])


func _boats() -> void:
	var water := _water_level()
	var from := Vector2(-8290.0, 8040.0)
	await _put_guest(Vector3(from.x - 6.0, water + 0.5, from.y))
	var made := _made_names()
	await _ask("spawn", [OG.BOAT, Vector3(from.x, water + 0.3, from.y), 0.0])
	await _wait(2.0)
	var v := _new_vehicle(made)
	_say(v != null, "H4 the guest's request made a motorboat on the river")
	if v == null:
		return
	var inn = await _ask("enter", [str(v.name)])
	_say(inn != null and inn["in"], "H4 the guest is at the helm (%s)" % str(inn))
	if inn == null or not inn["in"]:
		return
	var south: Array = []
	for i in range(0, 5):
		south.append(OG.MIDDLE[i])
	var back: Array = south.duplicate()
	back.reverse()
	back.append(Vector2(-8290.0, 8000.0))
	var short := OS.get_cmdline_user_args().has("--gorgeguest-break=short")       # (the made fault: the sail back stops short of the span)
	if not short:
		back.append(Vector2(-8300.0, 7950.0))                  # (under Main Street's bridge: the deck is over the middle of the river here)
	if not short:
		back.append(Vector2(-8300.0, 7890.0))                  # (and out of the span, north of it)
	var res_s = await _ask("drive_boat", [str(v.name), south], 300.0, str(v.name))
	var res_b = await _ask("drive_boat", [str(v.name), back.slice(1)], 300.0, str(v.name))
	if res_s == null or res_b == null:
		_say(false, "H4 the guest finished its two legs")
		return
	var theirs: Vector3 = res_b["end"]
	_say(res_s["reached"] and res_b["reached"] and res_s["aground"] == 0 and res_b["aground"] == 0, "H4 south down the gorge and back to the bridge: %s and %s, aground in %d and %d steps, the least under the keel %.2f m (south leg at (%.0f, %.0f), back %.2f m at (%.0f, %.0f))" % [res_s["reached"], res_b["reached"], res_s["aground"], res_b["aground"], minf(res_s["least"], res_b["least"]), res_s["least_at"].x, res_s["least_at"].y, res_b["least"], res_b["least_at"].x, res_b["least_at"].y])
	_say(v.global_position.z < 7930.0 and v.global_position.x > OG.WEST_TOP and v.global_position.x < OG.TOP, "H4 and north through the bridge's span: the host's boat ends at (%.0f, %.0f), north of the deck at z 7950 and between its ends" % [v.global_position.x, v.global_position.z])
	_say(v.global_position.distance_to(theirs) <= 4.0 and absf(v.global_position.y - theirs.y) <= 1.0 and v.global_basis.y.dot(Vector3.UP) > 0.8, "H4 the host's boat is %.2f m from the guest's (%.2f m of it up or down) and upright (%.2f)" % [v.global_position.distance_to(theirs), v.global_position.y - theirs.y, v.global_basis.y.dot(Vector3.UP)])
	await _ask("exit", [])
	await _wait(1.0)
	v.queue_free()


const OG_CAR := "base:sedan"


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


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
	await _wait(0.5)
	await _ask("ground", [at], 40.0)
	gp.teleport.rpc_id(guest, at)
	await _wait(0.5)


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


## Asks the guest to do `what`; `watch` (a vehicle's name): the host's copy is looked at every 0.25 s, its height over the
## deck (lanes in `into["lane"]`) noted in `into` ("lo", "hi", "n").
func _ask(what: String, args: Array, secs := 20.0, watch := "", into := {}):
	_rep = null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.25)
		t += 0.25
		if watch != "" and into.has("lane"):
			for v in get_tree().get_nodes_in_group("vehicles"):
				if str(v.name) == watch and is_instance_valid(v):
					var p := (v as Node3D).global_position
					var key := "%d_%.2f" % [int(floor(p.x / 10.0)) * 10, float(into["lane"])]
					if deck.has(key) and float(deck[key]) > _water_level() + 3.0 and p.x > OG.WEST_TOP and p.x < OG.TOP:
						var d := p.y - float(deck[key])
						into["lo"] = minf(into["lo"], d)
						into["hi"] = maxf(into["hi"], d)
						into["n"] = int(into.get("n", 0)) + 1
	return _rep


# ---- both halves ----------------------------------------------------------------------------------------------------

func _probe(pts: PackedVector2Array) -> Array:
	var out := []
	var lift := 1.0 if (not multiplayer.is_server() and OS.get_cmdline_user_args().has("--gorgeguest-break=wet")) else 0.0
	for p in pts:
		out.append([_h(p.x, p.y), float(city.water_at(p.x, p.y)) + lift])
	return out


func _lift() -> float:
	return 3.0 if (not multiplayer.is_server() and OS.get_cmdline_user_args().has("--gorgeguest-break=lift")) else 0.0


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
	var least_at := Vector2.ZERO
	var next := 0
	var still := 0.0
	var last_pos := Vector2(v.global_position.x, v.global_position.z)
	var last_log := 0.0
	while next < places.size() and t < 400.0:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		if pos.x <= stop_x:
			next = places.size()
			me.auto_drive = Vector3(-1.0, 0.0, 0.0)
			await _wait(3.0)
			me.auto_drive = Vector3.ZERO
			break
		var target: Vector2 = places[next]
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
		if under < least:
			least = under
			least_at = Vector2(v.global_position.x, v.global_position.z)
		if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
			aground += 1
		if t - last_log >= 2.0:
			last_log = t
			if int(t) % 10 < 2:
				print("GORGEGUEST %s boat t %.0f (%.0f, %.0f) %.1f m/s heading (%.0f, %.0f) driver %s" % ["host" if multiplayer.is_server() else "guest", t, pos.x, pos.y, v.linear_velocity.length(), target.x, target.y, str(me.vehicle == v)])
			still = still + 2.0 if pos.distance_to(last_pos) < 3.0 else 0.0
			last_pos = pos
			if still >= 20.0:
				break
	me.auto_drive = Vector3.ZERO
	return {"reached": next >= places.size(), "time": t, "aground": aground, "least": least, "least_at": least_at, "at": Vector2(v.global_position.x, v.global_position.z), "end": v.global_position + Vector3(0, _lift(), 0)}


func _steer_to(car: Node3D, target: Vector2, from: Vector2) -> Dictionary:
	var t := 0.0
	var reached := false
	while t < 90.0:
		var pos := Vector2(car.global_position.x, car.global_position.z)
		if pos.distance_to(target) < 12.0:
			reached = true
			break
		# stay on the lane: aim at a point 25 m on along the lane's line
		var dir := (target - from).normalized()
		var along := (pos - from).dot(dir)
		var aim := from + dir * (along + 25.0)
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var side := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want := (aim - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(1.0 if speed < 20.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	me.auto_drive = Vector3(-1.0, 0.0, 0.0)
	await _wait(2.0)
	me.auto_drive = Vector3.ZERO
	return {"reached": reached, "time": t, "at": Vector2(car.global_position.x, car.global_position.z), "end": car.global_position + Vector3(0, _lift(), 0)}


func _do(what: String, a: Array) -> Dictionary:
	city = main.city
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
		"drive_to":
			var car := _find(str(a[0]))
			if car == null or me.vehicle != car:
				return {"reached": false, "time": 0.0, "at": Vector2.ZERO, "end": Vector3.INF}
			return await _steer_to(car, a[1], a[2])
		"stand":
			await _wait(1.0)
			return {"at": me.global_position + Vector3(0, _lift(), 0), "stance": str(me.stance)}
		"drive_boat":
			var bt := _find(str(a[0]))
			if bt == null or me.vehicle != bt:
				return {"reached": false, "time": 0.0, "aground": 0, "least": 0.0, "at": Vector2.ZERO, "end": Vector3.INF}
			return await _steer_boat(bt, a[1], -INF)
	return {}


# ---- the guest's half -----------------------------------------------------------------------------------------------

@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("GORGEGUEST guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _guest_half() -> void:
	print("GORGEGUEST guest: in")
	var t := 0.0
	while t < 1500.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("GORGEGUEST guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("GORGEGUEST %s [%.0f s] %s" % ["ok" if ok else "FAIL", Time.get_ticks_msec() / 1000.0, what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
