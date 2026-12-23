extends "res://tools/oxwater_guest.gd"
## Check, both halves: Oxgate's smaller arm of water on a guest's screen, as far as it is dug. The lake's guest check
## (tools/oxwater_guest.gd) lends its two halves; the arm's line and its stairs are read by tools/oxgate_arm.gd.
##     -- --host --oxarmguest --map=base:region --bake-dir=A --port=N                    the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --oxarmguest --map=base:region --bake-dir=B --port=N          the guest, beside it
##   H1 the same ground and waterline on both, every 40 m along the arm: its middle, both edges and both banks
##   H2 the guest takes a motorboat of its own from the lake up the arm to 55 m from its end and back, never aground, and the host has it there
##   H3 the guest swims to a stair of the concrete walls and walks up it; the host has the guest on the walk
##   H4 at each closed end of a road the guest, walking at the barricades, is stopped by them
##   H5 the guest drives a car of its own over each bridge, one each way, on the deck all the way; the host has it where the guest does, rolling and at a stand
##     ... --oxarmguest-only=bridges   (on the host) H5 alone
## Ends with OXARMGUEST: PASS or FAIL. The lake check's two faults, on the guest alone, must FAIL here too:
##   --oxwaterguest-break=wet    the guest's waterline is 1 m high (H1)
##   --oxwaterguest-break=lift   the guest shows its boat and its body 3 m high (H2, H3)

const Arm := preload("res://tools/oxgate_arm.gd")

var arm: Node


func run(m: Node) -> void:
	main = m
	name = "OxArmGuest"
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
	arm = Arm.new()
	add_child(arm)
	arm.read_map(main)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty() or arm.mid.size() < 20:
		_say(false, "H0 a guest joined, and the map has the arm (%d peers, %d places)" % [multiplayer.get_peers().size(), arm.mid.size()])
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	await _wait(5.0)
	var only: bool = "--oxarmguest-only=bridges" in OS.get_cmdline_user_args()
	if not only:
		await _same()
		await _boat_up()
		if not arm.walls.is_empty():
			await _stair()
	for b: Dictionary in arm.bridges:
		await _over_bridge(b)
	for e: Array in ([] if only else arm.closed):
		await _closed_end(e[0], e[1])
	_finish()


func _finish() -> void:
	var want: int = 2 * arm.bridges.size() if "--oxarmguest-only=bridges" in OS.get_cmdline_user_args() else 4 + 2 * int(not arm.walls.is_empty()) + arm.closed.size() + 2 * arm.bridges.size()
	var ok := failed == 0 and said >= want
	print("OXARMGUEST: %s" % ("PASS" if ok else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if ok else 1)


func _same() -> void:
	var pts := PackedVector2Array()
	for i in range(0, arm.mid.size(), 8):
		var q: Array = arm.mid[i]
		for d in [0.0, q[1] / 2.0, -q[1] / 2.0, q[1] / 2.0 + 25.0, -q[1] / 2.0 - 25.0]:
			pts.append(q[0] + q[2] * d)
	var here := _probe(pts)
	var there = await _ask("water", [pts], 60.0)
	if there == null:
		_say(false, "H1 the guest answered")
		return
	var ground := 0.0
	var water := 0.0
	var wet := 0
	for i in pts.size():
		ground = maxf(ground, absf(float(here[i][0]) - float(there["r"][i][0])))
		water = maxf(water, absf(float(here[i][1]) - float(there["r"][i][1])))
		wet += int(float(here[i][0]) < float(here[i][1]))
	_say(wet > 20 and ground <= 0.02 and water <= 0.02, "H1 the same ground and waterline at %d places along the arm, %d of them wet: the ground differs %.3f m at most, the waterline %.3f m" % [pts.size(), wet, ground, water])


func _boat_up() -> void:
	var at: Vector2 = Arm.LAKE_AT[0]
	await _put_guest(Vector3(at.x - 6.0, 1.0, at.y))
	var made := _made_names()
	await _ask("spawn", [Arm.BOAT, Vector3(at.x, float(city.water_at(at.x, at.y)) + 0.3, at.y), PI])
	await _wait(2.0)
	var v := _new_vehicle(made)
	var inn = await _ask("enter", [str(v.name)]) if v != null else null
	_say(inn != null and inn["in"], "H2 the guest is at the helm of a motorboat it asked for, on the lake (%s)" % str(inn))
	if inn == null or not inn["in"]:
		return
	var up: Array = Arm.LAKE_AT.slice(1)
	for q in range(0, arm.mid.size(), 8):
		if arm.mid[q][3] < arm.length - Arm.STOP_SHORT - 20.0:
			up.append(arm.mid[q][0])
	var back := up.duplicate()
	back.reverse()
	back.append(at)
	var a = await _ask("drive_boat", [str(v.name), up, -INF], 420.0, str(v.name))
	await _wait(2.0)
	var near := Vector2(v.global_position.x, v.global_position.z).distance_to(arm.mid[-1][0])
	var b = await _ask("drive_boat", [str(v.name), back.slice(1), -INF], 420.0, str(v.name)) if a != null else null
	await _wait(2.0)
	if a == null or b == null:
		_say(false, "H2 the guest finished its two legs")
		return
	var seen = await _ask("where", [str(v.name)])
	_say(a["reached"] and b["reached"] and a["aground"] == 0 and b["aground"] == 0, "H2 the guest's boat up the arm, %.0f m, the host's copy at rest %.0f m from its end: %s in %.0f s, aground in %d steps, the least under the keel %.2f m; and back: %s in %.0f s, aground in %d steps, the least %.2f m" % [
		arm.length, near, "there" if a["reached"] else "SHORT at (%.0f, %.0f)" % [a["at"].x, a["at"].y], a["time"], a["aground"], a["least"], "there" if b["reached"] else "SHORT at (%.0f, %.0f)" % [b["at"].x, b["at"].y], b["time"], b["aground"], b["least"]])
	var off: float = v.global_position.distance_to(seen["vehicle"]) if seen != null else INF
	_say(near <= 120.0 and off <= 2.5 and v.global_basis.y.y > 0.8, "H2 the host's copy of the boat is %.2f m from the guest's, upright" % off)
	await _ask("exit", [])
	await _wait(1.0)
	v.queue_free()


func _stair() -> void:
	var at: Vector2 = arm.walls[arm.walls.size() / 2]
	var x := Arm.WALLS_X - (Arm.WALLS_HALF - 1.0)          # (the west wall's stair climbs north)
	var c := at.y + float(Arm.STAIR_AT[-1.0])
	var foot := Vector2(x, c + 8.0)
	var top := Vector2(x, c - 4.8)
	await _put_guest(Vector3(foot.x, -1.4, foot.y))
	var res = await _ask("climb", [foot, top, Vector2(0, -1)], 90.0)
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	if res == null or gp == null:
		_say(false, "H3 the guest climbed the stair")
		return
	var p := gp.global_position
	_say(res["top"] and res["at"].y > 3.5, "H3 the guest swims to the stair at (%.0f, %.0f) and walks up it: %s in %.0f s, %.1f m over the water" % [x, c, "at its head" if res["top"] else "SHORT", res["t"], res["at"].y])
	_say(p.distance_to(res["at"]) <= 2.0 and p.y > 3.5, "H3 the host has the guest %.2f m from where it says it is, %.1f m over the water" % [p.distance_to(res["at"]), p.y])


## The guest's own car over a bridge, one each way. The deck is the map's own line; the guest reads its car's height over it as it goes.
func _over_bridge(b: Dictionary) -> void:
	var back: Array = b["deck"].duplicate()
	back.reverse()
	for leg: Array in [["over", b["deck"]], ["back over", back]]:
		var deck: Array = leg[1]
		var dir := ((deck[-1] as Vector3) - (deck[0] as Vector3)).normalized()
		var on: Vector3 = (deck[0] as Vector3) - dir * 20.0
		await _put_guest(Vector3(on.x, _h(on.x, on.z) + 0.5, on.z + 4.0))
		var made := _made_names()
		await _ask("spawn", [OW.CAR, Vector3(on.x, _h(on.x, on.z) + 0.8, on.z), atan2(dir.x, dir.z)])
		await _wait(2.0)
		var car := _new_vehicle(made)
		var inn = await _ask("enter", [str(car.name)]) if car != null else null
		if inn == null or not inn["in"]:
			_say(false, "H5 the guest is in a car it asked for at the bridge's end on %s (%s)" % [b["way"], str(inn)])
			continue
		var seen: Array = []              # (the host's copy, each step: [the clock, its place]; the two programs share one machine's clock)
		var on_it := [true]
		_log_car(car, seen, on_it)
		var res = await _ask("cross", [str(car.name), deck], 120.0, str(car.name))
		await _wait(1.5)
		on_it[0] = false
		if res == null:
			_say(false, "H5 the guest finished its drive %s the bridge on %s" % [leg[0], b["way"]])
			continue
		var off: float = car.global_position.distance_to(res["end"])
		var roll := _rolling(res["track"], seen)
		_say(res["there"] and res["stood"] and res["least"] > -0.6 and res["most"] < 2.5 and off <= 1.0 and roll[0] > 50 and roll[1] <= 1.5, "H5 the guest drives its own car %s the bridge on %s: %s in %.0f s, %.2f to %.2f m over the deck's line; at %d moments of it the host has the car %.2f m from the guest's at most, at %.0f m/s, and %.2f m at a stand" % [
			leg[0], b["way"], "there" if res["there"] else "SHORT", res["t"], res["least"], res["most"], roll[0], roll[1], roll[2], off])
		await _ask("exit", [])
		await _wait(1.0)
		car.queue_free()


func _log_car(car: Node3D, seen: Array, on_it: Array) -> void:
	while on_it[0] and is_instance_valid(car):
		seen.append([Time.get_unix_time_from_system(), car.global_position])
		await get_tree().physics_frame


## How far the host's copy is from the guest's own car at the same moments while it rolls: [moments over 3 m/s, the farthest, the speed there].
func _rolling(track: Array, seen: Array) -> Array:
	var n := 0
	var got := [0, 0.0, 0.0]
	for g: Array in track:
		while n < seen.size() - 1 and float(seen[n][0]) < float(g[0]):
			n += 1
		if seen.is_empty() or float(g[2]) < 3.0 or absf(float(seen[n][0]) - float(g[0])) > 0.05:
			continue
		got[0] += 1
		var d: float = (seen[n][1] as Vector3).distance_to(g[1])
		if d > got[1]:
			got[1] = d
			got[2] = float(g[2])
	return got


## (on the guest) "cross": the car driven along a bridge's deck to its last place.
func _do(what: String, a: Array) -> Dictionary:
	if what != "cross":
		return await super(what, a)
	var car := _find(str(a[0]))
	var deck: Array = a[1]
	var got := {"there": false, "t": 0.0, "least": INF, "most": -INF, "end": Vector3.INF, "stood": false, "track": []}
	if car == null or me.vehicle != car:
		return got
	var next := 0
	var t := 0.0
	while t < 90.0 and next < deck.size():
		var pos := Vector2(car.global_position.x, car.global_position.z)
		var to := Vector2(deck[next].x, deck[next].z)
		if pos.distance_to(to) < 7.0:
			next += 1
			continue
		if next > 0:                      # (between two of the deck's places)
			var p: Vector3 = deck[next - 1]
			var q: Vector3 = deck[next]
			var leg := Vector2(q.x - p.x, q.z - p.z)
			var share := clampf((pos - Vector2(p.x, p.z)).dot(leg) / leg.length_squared(), 0.0, 1.0)
			var over: float = car.global_position.y + _lift() - lerpf(p.y, q.y, share)
			got["least"] = minf(got["least"], over)
			got["most"] = maxf(got["most"], over)
		var want := (to - pos).normalized()
		var err := atan2(want.dot(Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()), want.dot(Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()))
		if got["track"].size() < 300 and t >= got["track"].size() * 0.2:
			got["track"].append([Time.get_unix_time_from_system(), car.global_position, car.linear_velocity.length()])
		me.auto_drive = Vector3(0.5 if car.linear_velocity.length() < (11.0 if absf(err) < 0.5 else 4.0) else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	got["there"] = next >= deck.size()
	got["t"] = t
	me.auto_drive = Vector3(0, 0, 1)      # (braked to a stand: the host reads its copy a moment later)
	var still := 0.0
	while still < 1.0 and t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		still = still + 1.0 / 60.0 if car.linear_velocity.length() < 0.2 else 0.0
	got["stood"] = still >= 1.0
	me.auto_drive = Vector3.ZERO
	got["end"] = car.global_position + Vector3(0, _lift(), 0)
	return got


func _closed_end(c: Vector2, way: Vector2) -> void:
	var from := c - way * 12.0
	await _put_guest(Vector3(from.x, _h(from.x, from.y) + 0.2, from.y))
	var res = await _ask("climb", [from, c + way * 20.0, way], 90.0)
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	var on := (Vector2(gp.global_position.x, gp.global_position.z) - c).dot(way) if gp != null else INF
	_say(res != null and not res["top"] and on > -2.0 and on < 2.2, "H4 the guest walking at the barricades of the closed road at (%.0f, %.0f) is stopped %.1f m past the road's last place" % [c.x, c.y, on])


func _say(ok: bool, what: String) -> void:
	print("OXARMGUEST %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1
