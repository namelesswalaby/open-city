extends Node
## Check: item 205, the metro cars' benches are seats (core/seats.gd's t:<car>:<i>; core/trains.gd
## car_seats, rider_seats; core/npc.gd sit_aboard; core/player.gd _seat_step). On the lines tool's map
## (tools/lines.gd). Both copies:
##     -- --host --trainseats --port=24611
##     -- --join=127.0.0.1 --trainseats --port=24611
## Verdicts (the host's):
##   riders    every train made near the host: each car's people sit first, one to a seat (no seat
##             named twice, the table's sitter on each is that person, no two within 0.4 m), as many
##             seated as min(each_car, seats) and the rest standing
##   player    the host's player, in a train standing at the station, is offered a t: seat facing it,
##             sits, and is still seated on it 30 s after the train has started, at speed: at every
##             look the seat is his by the table, his stance "sit", his feet within 0.05 m of the
##             seat's place on the moving car; the car went 100 m or more
##   guest     the guest, standing in the same car, sees him seated for those 30 s: the table, his
##             stance, his body within 0.15 m of the seat's place on the guest's own car
##   up        getting up (as the jump or use key does) on the move: stood in the car's aisle, inside
##             it and still aboard it 1 s later; the seat freed in the table
##   fright    a seated rider who hears a shot gets up off the seat (the table frees it) and stays
##             inside the car
## Made faults: --trainseats-break=riders (the riders all stand, as before item 205: riders FAILS);
##              --trainseats-break=carry (a car's seats stay where it first was: player FAILS).
## Ends with TRAINSEATS: PASS or TRAINSEATS: FAIL.

const Aboard := preload("res://core/aboard.gd")
const Seats := preload("res://core/seats.gd")
const NAME := "tool_line"
const STATION := "tool_station"
const VERDICTS := 5

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var guest_info: Dictionary = {}
var _watch_seat := ""
var _watch_car := ""
var _go_car := ""
var _go_at := Vector3.ZERO
var _send_now := false
var _seen_from := -1.0


func _ready() -> void:
	name = "TrainSeatsCheck"            # (the same path on both machines)
	process_priority = 1000             # (the guest looks after every body has been drawn this frame: what is seen)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	for a in OS.get_cmdline_user_args():
		if a == "--trainseats-break=riders":
			trains.break_seated = true
		elif a == "--trainseats-break=carry":
			main.seats.breaks["carry"] = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	if trains.circuits.is_empty():
		print("TRAINSEATS: FAIL (no line came up)")
		get_tree().quit()
		return
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the host ---

func _platform(leg: String, k: int) -> Transform3D:
	var x := 0.0
	for seg: Dictionary in trains.circuits[NAME]["segs"]:
		if seg["kind"] == "dwell" and seg["station"] == STATION and seg["leg"] == leg:
			x = float(seg["x0"])
	return trains.platform_spot(NAME, {"x": x, "leg": leg}, k)


func _host() -> void:
	var c: Dictionary = trains.circuits[NAME]
	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
	var me: Node3D = main.local_player()
	var street := _platform("out", 1).origin
	street.y = float(main.city.height(street.x, street.z)) + 0.2
	_stand(me, street)
	await _wait(2.0)
	_stand(me, _platform("out", 1).origin + Vector3.UP * 0.1)
	# A train standing at the station on the out leg, its doors open, just come in.
	var n := -1
	var t := 0.0
	while t < 150.0 and n < 0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for k in int(c["n"]):
			var a: Dictionary = trains.train_at(NAME, k)
			if a["station"] == STATION and a["leg"] == "out" and float(a["door"]) >= 1.0 and a.has("u") and float(a["u"]) < 3.0 and trains.shown.has("%s/%d" % [NAME, k]):
				n = k
	if n < 0:
		for v in ["riders", "player", "guest", "up", "fright"]:
			_verdict(v, false, "no train stood at the station in 150 s")
		_finish()
		return
	_judge_riders()
	var key := "%s/%d" % [NAME, n]
	var bodies: Array = trains.shown[key]
	var mid: Node3D = bodies[1] if bodies.size() > 1 else bodies[0]
	var seats: Array = mid.get_meta("seats", [])
	# A free seat near the car's middle: stand in the aisle before it, facing it.
	var pick := -1
	var best := INF
	for i in seats.size():
		var s_name := "t:%s:%d" % [mid.name, i]
		var z := absf(float(seats[i]["pos"][2]) - 3.0)
		if Seats.sitter(s_name) == 0 and z < best:
			best = z
			pick = i
	var want := "t:%s:%d" % [mid.name, pick]
	var seat_xf: Transform3D = main.seats.place(want) if pick >= 0 else Transform3D()
	var aisle: Vector3 = main.seats.stand_spot(want, me) if pick >= 0 else mid.global_position
	_stand(me, aisle + Vector3.UP * 0.05)
	var to := seat_xf.origin - aisle
	me.rotation.y = atan2(-to.x, -to.z)
	# The guest steps into the same car, at the far end of its aisle.
	_guest_go.rpc(String(mid.name), Vector3(0.0, Aboard.inside_of(mid).position.y + 0.1, -6.0))
	await _until(func(): return str(me.aboard) == String(mid.name) and me.is_on_floor(), 3.0)
	var offer: Array = main.seats.offer_for(me)
	var sat_ok: bool = str(offer[0]).begins_with("t:") and me.sit(str(offer[0]))
	var seat := str(offer[0])
	print("TRAINSEATS: train %d's car %s, seat %s wanted; offered '%s' (%.2f m), sat %s; the host aboard %s" % [n, mid.name, want, offer[0], float(offer[1]), sat_ok, me.aboard])
	_watch_seat = seat
	_watch_car = String(mid.name)
	_guest_watch.rpc(seat, String(mid.name))
	# Watch him on it from now until 30 s after the train has started.
	var looks := 0
	var bad := 0
	var worst := 0.0
	var started := -1.0
	var start_at := mid.global_position
	var went := 0.0
	var v_top := 0.0
	var ease := float(Seats.conf()["time"]) + 0.15        # (sitting down is eased over sit.time: judged from then on)
	t = 0.0
	while t < 120.0 and (started < 0.0 or t - started < 30.0):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var a: Dictionary = trains.train_at(NAME, n)
		if started < 0.0 and absf(float(a["v"])) > 0.5:
			started = t
		if not is_instance_valid(mid):
			bad += 1
			break
		var on = _true_body(seat) if sat_ok else null
		if t < ease:
			continue
		looks += 1
		var d: float = me.global_position.distance_to(on) if on != null else INF
		worst = maxf(worst, d)
		if not sat_ok or me.seat != seat or str(me.stance) != "sit" or Seats.sitter(seat) != 1 or d > 0.05:
			bad += 1
		went = maxf(went, mid.global_position.distance_to(start_at))
		v_top = maxf(v_top, absf(float(a["v"])))
	_verdict("player", sat_ok and started >= 0.0 and bad == 0 and looks > 1000 and went >= 100.0 and v_top >= 10.0, "sat on %s (offered: %s); %d looks from %.2f s after sitting (the ease onto it) to 30 s after the train started (it started %.1f s after he sat): %d not seated on it, his feet at worst %.3f m from the seat's place (0.05); the car went %.0f m (100), at most %.1f m/s (10)" % [
		seat, sat_ok, looks, ease, started, bad, worst, went, v_top])
	_tell_send.rpc()
	await _until(func(): return not guest_info.is_empty(), 20.0)
	var gi := guest_info
	_verdict("guest", int(gi.get("looks", 0)) > 1000 and int(gi.get("bad", 1)) == 0 and float(gi.get("worst", 1.0)) <= 0.15, "the guest's looks at him: %d, %d not seated by the table and his stance, his body at worst %.3f m from the seat's place on the guest's car (0.15)%s" % [
		int(gi.get("looks", 0)), int(gi.get("bad", -1)), float(gi.get("worst", -1.0)), "" if not gi.is_empty() else " (nothing came from the guest)"])
	# Up, at speed (still seated until the train runs at 5 m/s or more).
	await _until(func(): return absf(float(trains.train_at(NAME, n)["v"])) >= 5.0, 90.0)
	var seated_still: bool = me.seat == seat and str(me.stance) == "sit"
	me.unseat(true)
	await _wait(1.0)
	var local: Vector3 = mid.global_transform.affine_inverse() * me.global_position
	var inside := Aboard.reach_local(mid, local)
	_verdict("up", seated_still and absf(float(trains.train_at(NAME, n)["v"])) >= 3.0 and me.seat == "" and str(me.stance) != "sit" and inside <= 0.01 and str(me.aboard) == String(mid.name) and Seats.sitter(seat) == 0, "got up at %.1f m/s: seat '%s', stance '%s', 1 s later %.3f m outside the car (0.01), aboard '%s'; the seat's sitter now %d" % [
		absf(float(trains.train_at(NAME, n)["v"])), me.seat, me.stance, inside, me.aboard, Seats.sitter(seat)])
	# A seated rider frightened by a shot.
	var rider: Node3D = null
	for r in trains.riders.get(key, []):
		if is_instance_valid(r) and r.sitting and not r.dead:
			rider = r
			break
	if rider == null:
		_verdict("fright", false, "no seated rider in train %d" % n)
	else:
		var was: String = Seats.seat_of_person(String(rider.name))
		var rcar: Node3D = Aboard.find(get_tree(), str(rider.aboard))
		rider.hear_shot(rcar.global_transform * Vector3(0, 1.5, float(rider.aboard_at.z) + 2.0), 60.0, 0)
		await _wait(1.0)
		var rl: Vector3 = rcar.global_transform.affine_inverse() * rider.global_position - Vector3.UP * float(rider._half)
		var r_in := Aboard.reach_local(rcar, rl)
		_verdict("fright", was != "" and not rider.sitting and Seats.sitter(was) == 0 and r_in <= 0.01, "%s on %s heard a shot: sitting %s, the seat's sitter now %d, stood_for '%s', %.3f m outside the car (0.01)" % [
			rider.name, was, rider.sitting, Seats.sitter(was), rider.stood_for, r_in])
	_finish()


func _judge_riders() -> void:
	var cars := 0
	var wrong: Array = []
	var seated := 0
	var standing := 0
	var close := INF
	var form: Dictionary = trains.lines.list[NAME]["form"]
	var each := int(form["aboard"]["each_car"])
	var table: Dictionary = Net.shared.get("seats", {})
	for key: String in trains.riders:
		var by_car: Dictionary = {}
		for r in trains.riders[key]:
			if is_instance_valid(r):
				by_car.get_or_add(str(r.aboard), []).append(r)
		for car_name: String in by_car:
			cars += 1
			var car: Node3D = Aboard.find(get_tree(), car_name)
			var room: int = (car.get_meta("seats", []) as Array).size() if car != null else 0
			var names := {}
			var here_seated := 0
			var ps: Array = []
			for r in by_car[car_name]:
				ps.append(Vector2(r.aboard_at.x, r.aboard_at.z))
				if r.sitting:
					here_seated += 1
					var s := Seats.seat_of_person(String(r.name))
					if s == "" or names.has(s) or not s.begins_with("t:%s:" % car_name) or str(table.get(s, "")) != String(r.name):
						wrong.append("%s on '%s'" % [r.name, s])
					names[s] = true
				else:
					standing += 1
			seated += here_seated
			if here_seated != mini(each, room):
				wrong.append("%s: %d seated of %d (%d seats)" % [car_name, here_seated, by_car[car_name].size(), room])
			for i in ps.size():
				for j in range(i + 1, ps.size()):
					close = minf(close, (ps[i] as Vector2).distance_to(ps[j]))
	_verdict("riders", cars > 0 and wrong.is_empty() and close >= 0.4, "%d cars of riders made near the host: %d seated, %d standing (%d each car); wrong: %s; the nearest two in a car %.2f m apart (0.4)" % [
		cars, seated, standing, each, str(wrong.slice(0, 4)), close])


@rpc("authority", "call_remote", "reliable")
func _guest_go(car_name: String, at: Vector3) -> void:
	_go_car = car_name
	_go_at = at


@rpc("authority", "call_remote", "reliable")
func _guest_watch(seat: String, car_name: String) -> void:
	_watch_seat = seat
	_watch_car = car_name


@rpc("authority", "call_remote", "reliable")
func _tell_send() -> void:
	_send_now = true


@rpc("any_peer", "call_remote", "reliable")
func _info(info: Dictionary) -> void:
	guest_info = info


# --- the guest ---

func _guest() -> void:
	var me: Node3D = main.local_player()
	var street := _platform("out", 2).origin
	street.y = float(main.city.height(street.x, street.z)) + 0.2
	_stand(me, street)
	await _wait(2.0)
	_stand(me, _platform("out", 2).origin + Vector3.UP * 0.1)
	var t := 0.0
	while _go_car == "" and t < 300.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.global_position.y < _platform("out", 2).origin.y - 2.0:
			_stand(me, _platform("out", 2).origin + Vector3.UP * 0.1)
	await _until(func(): return Aboard.find(get_tree(), _go_car) != null, 10.0)
	var car: Node3D = Aboard.find(get_tree(), _go_car)
	if car != null:
		_stand(me, car.global_transform * _go_at)
	_g_on = true
	t = 0.0
	while not _send_now and t < 200.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_g_on = false
	var info := {"looks": _g["looks"], "bad": _g["bad"], "worst": _g["worst"], "me_aboard": str(me.aboard)}
	print("TRAINSEATS guest: ", str(info))
	_info.rpc_id(1, info)
	await _wait(3.0)
	get_tree().quit()


var _g_on := false
var _g := {"looks": 0, "bad": 0, "worst": 0.0, "t": 0.0}


## The guest's looks at the host on his seat: in _process, last of all (process_priority), so after
## every body has been drawn for this frame: what the guest's screen shows.
func _process(delta: float) -> void:
	if not _g_on or _watch_seat == "":
		return
	_g["t"] = float(_g["t"]) + delta
	var t: float = _g["t"]
	if t < 1.0:          # (the table and his stance reach the guest a moment after he sits)
		return
	var host: Node3D = main.players.get_node_or_null("1")
	var on = _true_body(_watch_seat)
	_g["looks"] = int(_g["looks"]) + 1
	var d: float = host.global_position.distance_to(on) if host != null and on != null else INF
	_g["worst"] = maxf(float(_g["worst"]), d)
	if host == null or Seats.seat_of(1) != _watch_seat or str(host.stance) != "sit" or d > 0.15:
		_g["bad"] = int(_g["bad"]) + 1
		if int(_g["bad"]) <= 6 or int(_g["bad"]) % 25 == 0:
			print("TRAINSEATS guest: not seated at %.2f s: table '%s', stance '%s', %.3f m off" % [t, Seats.seat_of(1), str(host.stance) if host != null else "?", d])


# --- both ---

## Where a sitter's feet go on seat t:<car>:<i>, worked out here from the car as it is now and its
## seats' list (not by core/seats.gd, whose place is what is being checked), or null.
func _true_body(seat: String) -> Variant:
	var car: Node3D = Aboard.find(get_tree(), seat.substr(2, seat.rfind(":") - 2))
	if car == null or not car.has_meta("seats"):
		return null
	var list: Array = car.get_meta("seats")
	var i := int(seat.substr(seat.rfind(":") + 1))
	if i < 0 or i >= list.size():
		return null
	var p: Array = list[i]["pos"]
	return car.global_transform * Vector3(float(p[0]), float(p[1]), float(p[2])) - Vector3.UP * float(Seats.conf()["drop"])


func _stand(me: Node3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: trainseats %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: trainseats: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("TRAINSEATS: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await _wait(0.5)
	get_tree().quit()
