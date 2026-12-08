extends Node
## Check: the metro's L8 (core/trains.gd, "people aboard, and the police"; DEVLOG, Iteration 228,
## the metro, Part 7, L8). On the lines tool's map (tools/lines.gd: a 1.48 km line, open, a deck,
## open, then 500 m under the town with a stand-in station 240 m in). Both copies:
##     -- --host --metropeople --port=24611
##     -- --join=127.0.0.1 --metropeople --port=24611
## Verdicts (the host's):
##   card      the host's player walks into the station's hall: its name ("Tool Station") goes up
##             on the card, once; the map lists the station by that name
##   riders    every car of a train made near the host carries `each_car` people; over the
##             host's ride, while the train runs at 20 m/s or more, every one of them stays inside
##             their car (in its own space, 0 m outside `inside`) at every look
##   street    two of them do as people in the street do: one shot dead lies on the car's floor,
##             still inside it 3 s later at speed; one who hears a shot runs from it, and stays inside
##   police    the host's player rides with wanted level 1: officers are stood on the platform of
##             the train's next stop within 1 s, standing there (within 0.4 m of its floor) when the
##             train comes in, and one is within 12 m of the rider by 2 s after its doors open
##   apart     item 204: every two people standing in a car at least 0.7 m apart (a body's width):
##             the spots core/trains.gd gives every car of every line made here (rider_spots), the
##             riders of the host's train when it stands at the station, again once the host has
##             stepped aboard (the host counted too), and at the end of the ride (after the scared
##             one's run); and no car given more people than it has spots
##   guest     the guest's looks at the riders, while their train runs at 20 m/s or more: each in
##             their car's space, at worst 0 m outside its inside; the station's card on the guest
## Made fault: --lines-break=police (the host): no officer is placed; police FAILS.
## Made fault: --lines-break=stands (the host): riders stood by the formula before item 204; apart FAILS.
## Ends with METROPEOPLE: PASS or METROPEOPLE: FAIL.

const NAME := "tool_line"
const STATION := "tool_station"
const TITLE := "Tool Station"
const VERDICTS := 6

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var guest_info: Dictionary = {}
var watching := false
var looks := {"n": 0, "worst": 0.0, "slow": 0, "fast_looks": 0, "drawn_off": 0.0}


func _ready() -> void:
	name = "MetroPeopleCheck"           # (the same path on both machines)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	if trains.circuits.is_empty():
		print("METROPEOPLE: FAIL (no line came up)")
		get_tree().quit()
		return
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


## Both: each rider in a car that runs fast, looked at in its car's space.
func _physics_process(_delta: float) -> void:
	if not watching or trains == null or trains.circuits.is_empty():
		return
	for npc in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(npc) or not str(npc.get("aboard")).begins_with("Train_"):     # (a bus's riders are aboard too)
			continue
		var car: Node3D = Aboard.find(get_tree(), str(npc.aboard))
		if car == null:
			continue
		var bits := str(npc.aboard).trim_prefix("Train_").rsplit("_", true, 2)
		var at: Dictionary = trains.train_at(bits[0], int(bits[1]))
		if absf(float(at["v"])) < 20.0:
			looks["slow"] += 1
			continue
		var local: Vector3 = car.global_transform.affine_inverse() * (npc as Node3D).global_position
		var feet := local - Vector3.UP * (0.25 if npc.limp else (float(npc.aboard_sit) if npc.sitting and float(npc.aboard_sit) > 0.0 else float(npc._half)))      # (item 210: their own half-height; 0.95 before. Item 205: seated, aboard_sit)
		looks["n"] += 1
		looks["worst"] = maxf(float(looks["worst"]), Aboard.reach_local(car, feet))
		looks["drawn_off"] = maxf(float(looks["drawn_off"]), feet.distance_to(npc.aboard_at) if not npc.limp else 0.0)

const Aboard := preload("res://core/aboard.gd")


# --- the host ---

func _host() -> void:
	var c: Dictionary = trains.circuits[NAME]
	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
	print("METROPEOPLE: a circuit of %.1f s, %d trains %.1f s apart; the guest %s" % [c["period"], c["n"], c["headway"], "is in" if not multiplayer.get_peers().is_empty() else "never came"])
	await _card(c)
	await _ride(c)
	_tell_send.rpc()
	await _until(func(): return not guest_info.is_empty(), 30.0)
	_judge_guest()
	_finish()


func _platform(leg: String, k: int) -> Transform3D:
	var s: Dictionary = trains.lines.list[NAME]["stations"][0]
	var x := 0.0
	for seg: Dictionary in trains.circuits[NAME]["segs"]:
		if seg["kind"] == "dwell" and seg["station"] == STATION and seg["leg"] == leg:
			x = float(seg["x0"])
	return trains.platform_spot(NAME, {"x": x, "leg": leg}, k)


func _card(_c: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var street := _platform("out", 1).origin
	street.y = float(main.city.height(street.x, street.z)) + 0.2
	_stand(me, street)
	await _wait(3.0)
	var before: int = trains.station_cards.size()
	_stand(me, _platform("out", 1).origin + Vector3.UP * 0.1)
	await _wait(1.5)
	var up_text: String = main.lore.card_text() if main.get("lore") != null else ""
	var shown: Array = trains.station_cards.slice(before)
	var marks: Array = trains.station_marks().filter(func(m): return m["name"] == TITLE)
	_verdict("card", shown == [TITLE] and up_text.begins_with(TITLE) and marks.size() == 1, "walked from the street over it into %s's hall (here: '%s'): cards %s, the card reads '%s'; the map marks %d station(s) named %s" % [
		STATION, trains.here_station, str(shown), up_text, marks.size(), TITLE])


func _ride(c: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var car: Dictionary = c["car"]
	var cops: Node = Hooks.get_node_or_null("base_police")
	# A train standing at the station on the out leg with its doors open: step into its middle car.
	var n := -1
	var at: Dictionary = {}
	var t := 0.0
	while t < 150.0 and n < 0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for k in int(c["n"]):
			var a: Dictionary = trains.train_at(NAME, k)
			if a["station"] == STATION and a["leg"] == "out" and float(a["door"]) >= 1.0 and a.has("u") and float(a["u"]) < 3.0:
				n = k
				at = a
	if n < 0 or cops == null:
		for v in ["riders", "street", "police", "apart"]:
			_verdict(v, false, "no train stood at the station in 150 s" if n < 0 else "no police script")
		return
	var key := "%s/%d" % [NAME, n]
	var bodies: Array = trains.shown.get(key, [])
	var made: Array = trains.riders.get(key, [])
	var each := int(trains.lines.list[NAME]["form"]["aboard"]["each_car"])
	var mid: Node3D = bodies[1] if bodies.size() > 1 else null
	if mid == null:
		for v in ["riders", "street", "police", "apart"]:
			_verdict(v, false, "train %d has no cars made" % n)
		return
	var length := float(car["length"])
	var doors := int(car["doors"])
	var gap_z := length * 1.0 / doors - length / 2.0 + 0.6        # (between the first two doorways, off the riders' spots)
	var apart_start := _worst_apart(made, null)
	_stand(me, mid.global_transform * Vector3(0.0, float(car["floor"]) + 0.1, gap_z))
	await _until(func(): return str(me.aboard) == String(mid.name), 3.0)
	var aboard_ok := str(me.aboard) == String(mid.name)
	var apart_boarded := _worst_apart(made, me)
	# Wanted, and kept wanted (the police script lets heat drain where no officer is near).
	var level_heat := float(cops.response["level_at"][0]) + 0.5
	cops.heat[1] = level_heat
	var sent_at: float = trains.now()
	var rec: Dictionary = {}
	var placed_in := -1.0
	var arrive := -1.0
	var stood := INF
	var met_in := -1.0
	var killed: Node3D = null
	var scared: Node3D = null
	var street_done := false
	var dead_inside := false
	var was_dead := false
	var ran := 0.0
	var scared_inside := true
	watching = true
	t = 0.0
	while t < 150.0 and (met_in < 0.0 or not street_done):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		cops.heat[1] = maxf(float(cops.heat.get(1, 0.0)), level_heat)
		var now_t: float = trains.now()
		if rec.is_empty() and trains.sent.has(1):
			rec = trains.sent[1]
			placed_in = float(rec["placed"]) - sent_at if float(rec["placed"]) >= 0.0 else -1.0
			_officers_later(rec)
		var a: Dictionary = trains.train_at(NAME, n)
		# the street's two, once the train runs fast
		var fast: Array = [] if street_done else _fast_riders()      # (any train at speed near the host: the rider's own does not reach 20 m/s before the line's end)
		if fast.size() >= 2:
			street_done = true
			killed = fast[0]
			scared = fast[fast.size() - 1]
			main.combat.damage(killed, 1000.0, 0, {})
			var z0: float = scared.aboard_at.z
			var scar0: Node3D = Aboard.find(get_tree(), str(scared.aboard))
			scared.hear_shot(scar0.global_transform * Vector3(0, 1.5, z0 - 3.0 if z0 > 0.0 else z0 + 3.0), 60.0, 0)     # (a shot 3 m from them, towards the car's middle: they run to its end)
			var start: Vector3 = scared.aboard_at
			print("METROPEOPLE: shot %s (car %s, valid %s): health %.0f, dead %s; the frightened one %s (car %s): scared %.1f, nerve %.2f, angry %.1f, flees %s, freeze %s" % [killed.name, killed.aboard, is_instance_valid(killed), float(killed.health), killed.dead,
				scared.name, scared.aboard, float(scared.scared), float(scared.nerve), float(scared.angry), scared.flees, scared.freeze])
			await _wait(3.0)
			t += 3.0
			var kcar: Node3D = Aboard.find(get_tree(), str(killed.aboard))
			was_dead = killed.dead
			dead_inside = killed.dead and kcar != null and Aboard.reach_local(kcar, kcar.global_transform.affine_inverse() * killed.global_position - Vector3.UP * 0.25) <= 0.01
			ran = (scared.aboard_at as Vector3).distance_to(start)
			var scar: Node3D = Aboard.find(get_tree(), str(scared.aboard))
			scared_inside = scar != null and Aboard.reach_local(scar, scar.global_transform.affine_inverse() * scared.global_position - Vector3.UP * float(scared._half)) <= 0.01
		if not rec.is_empty() and a["station"] == str(rec["station"]) and a["leg"] == str(rec["leg"]):
			if arrive < 0.0:
				arrive = now_t
				for o in rec["officers"]:
					if is_instance_valid(o):
						var fl: float = trains.platform_spot(NAME, {"x": rec["x"], "leg": rec["leg"]}, 0).origin.y
						var off := absf((o as Node3D).global_position.y - 0.95 - fl)
						stood = off if stood == INF else maxf(stood, off)
			if float(a["door"]) >= 1.0:
				for o in rec["officers"]:
					if is_instance_valid(o) and (o as Node3D).global_position.distance_to(me.global_position) <= 12.0:
						met_in = now_t - arrive
	watching = false
	_verdict("riders", made.size() == bodies.size() * each and int(looks["n"]) > 200 and float(looks["worst"]) <= 0.001, "train %d: %d people in its %d cars (%d each); %d looks at them at 20 m/s or more, at worst %.4f m outside their car (0.001), at worst %.4f m from their place in it while standing; %d looks while slow left out" % [
		n, made.size(), bodies.size(), each, looks["n"], looks["worst"], looks["drawn_off"], looks["slow"]])
	_verdict("street", street_done and was_dead and dead_inside and ran >= 1.0 and scared_inside, "one shot dead: dead %s, on the car's floor inside it 3 s later at speed %s; one who heard a shot ran %.1f m along the car (1.0) and is inside it %s" % [
		was_dead, dead_inside, ran, scared_inside])
	var apart_end := _worst_apart(made, null)
	var data_apart := _data_apart()
	_verdict("apart", float(data_apart[0]) >= 0.7 and int(data_apart[2]) == 0 and float(apart_start[0]) >= 0.7 and int(apart_start[1]) > 0 and float(apart_boarded[0]) >= 0.7 and float(apart_end[0]) >= 0.7, "two people in one car at least 0.7 m apart: the spots of every car of every line, at worst %.2f m (%d pairs; %d cars given more people than spots); train %d's riders at the station %.2f m (%d pairs), with the host aboard %.2f m (%d pairs), at the ride's end %.2f m (%d pairs, the dead and the scared one included)" % [
		data_apart[0], data_apart[1], data_apart[2], n, apart_start[0], apart_start[1], apart_boarded[0], apart_boarded[1], apart_end[0], apart_end[1]])
	var count: int = rec.get("officers", []).size() if not rec.is_empty() else 0
	_verdict("police", aboard_ok and count >= 1 and placed_in >= 0.0 and placed_in <= 1.0 and stood <= 0.4 and met_in >= 0.0 and met_in <= 2.0, "the host aboard %s %s, wanted at level %d: %d officer(s) on %s's platform (%s), placed %.2f s after (1.0); the train there %.1f s later; at its arrival they stood at worst %.2f m off the platform's floor (0.4); one within 12 m of the rider %.2f s after it came in (2.0); %d set on the rider" % [
		String(mid.name), aboard_ok, int(cops.level_of(1)), count, rec.get("station", "?"), rec.get("leg", "?"), placed_in, arrive - sent_at if arrive >= 0.0 else -1.0, stood, met_in, int(trains.police_stats["set_on"])])
	cops.heat.erase(1)


## Item 204: [the least distance (m, across the floor) between two people in one car, pairs
## looked at]: the riders `made` (in their car's space, aboard_at), and `me` too when given.
func _worst_apart(made: Array, me: Node3D) -> Array:
	var by_car: Dictionary = {}
	for r in made:
		if is_instance_valid(r):
			var at: Vector3 = r.aboard_at
			by_car.get_or_add(str(r.aboard), []).append(Vector2(at.x, at.z))
	if me != null and str(me.aboard) != "":
		var car: Node3D = Aboard.find(get_tree(), str(me.aboard))
		if car != null:
			var at: Vector3 = car.global_transform.affine_inverse() * me.global_position
			by_car.get_or_add(str(me.aboard), []).append(Vector2(at.x, at.z))
	var worst := INF
	var pairs := 0
	for key: String in by_car:
		var ps: Array = by_car[key]
		for i in ps.size():
			for j in range(i + 1, ps.size()):
				worst = minf(worst, (ps[i] as Vector2).distance_to(ps[j]))
				pairs += 1
	return [worst, pairs]


## Item 204: [the least distance between two spots core/trains.gd gives one car, pairs, cars
## given more people than they have spots], over every car of every line made here.
func _data_apart() -> Array:
	var worst := INF
	var pairs := 0
	var over := 0
	for line: String in trains.circuits:
		var car: Dictionary = trains.circuits[line]["car"]
		var form: Dictionary = trains.lines.list[line]["form"]
		var each := int(form["aboard"].get("each_car", 0)) if form.get("aboard") is Dictionary else 0
		var room: int = trains.stand_spots(car).size()
		for k in int(form.get("cars", 1)):
			var ps: Array = trains.rider_spots(car, each, k, trains.break_stands)
			if ps.size() > room:
				over += 1
			for i in ps.size():
				for j in range(i + 1, ps.size()):
					worst = minf(worst, (ps[i] as Vector2).distance_to(ps[j]))
					pairs += 1
	return [worst, pairs, over]


## Living riders of a train made near the host that runs at 20 m/s or more, [] when none does.
func _fast_riders() -> Array:
	for key: String in trains.riders:
		var bits := key.split("/")
		if absf(float(trains.train_at(bits[0], int(bits[1]))["v"])) < 20.0:
			continue
		var alive: Array = trains.riders[key].filter(func(r): return is_instance_valid(r) and not r.dead)
		if alive.size() >= 2:
			return alive
	return []


func _officers_later(rec: Dictionary) -> void:
	await _wait(4.0)
	var fl: float = trains.platform_spot(NAME, {"x": rec["x"], "leg": rec["leg"]}, 0).origin.y
	var offs: Array = []
	for o in rec["officers"]:
		if is_instance_valid(o):
			offs.append("%.2f%s" % [(o as Node3D).global_position.y - 0.95 - fl, " frozen" if o.freeze else ""])
	print("METROPEOPLE: 4 s after they were placed the officers stand %s m over the platform's floor (%.2f)" % [", ".join(offs), fl])


func _judge_guest() -> void:
	if guest_info.is_empty():
		_verdict("guest", false, "the guest sent nothing in time")
		return
	var ok: bool = int(guest_info.get("n", 0)) > 200 and float(guest_info.get("worst", 1.0)) <= 0.001 and float(guest_info.get("drawn_off", 1.0)) <= 0.05 and TITLE in guest_info.get("cards", [])
	_verdict("guest", ok, "%d of the guest's looks at the riders at 20 m/s or more: at worst %.4f m outside their car (0.001), %.4f m from their place in it (0.05); cards on the guest %s" % [
		int(guest_info.get("n", 0)), float(guest_info.get("worst", -1.0)), float(guest_info.get("drawn_off", -1.0)), str(guest_info.get("cards", []))])


# --- the guest ---

var _send_now := false


@rpc("authority", "call_remote", "reliable")
func _tell_send() -> void:
	_send_now = true


func _guest() -> void:
	var me: Node3D = main.local_player()
	var street := _platform("back", 1).origin
	street.y = float(main.city.height(street.x, street.z)) + 0.2
	_stand(me, street)
	await _wait(3.0)
	_stand(me, _platform("back", 1).origin + Vector3.UP * 0.1)
	watching = true
	var t := 0.0
	while not _send_now and t < 600.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.global_position.y < _platform("back", 1).origin.y - 2.0:      # (the platform is built round the host; until then hold the guest on it)
			_stand(me, _platform("back", 1).origin + Vector3.UP * 0.1)
	watching = false
	var info := {"n": looks["n"], "worst": looks["worst"], "drawn_off": looks["drawn_off"], "cards": trains.station_cards}
	print("METROPEOPLE guest: ", str(info))
	_info.rpc_id(1, info)
	await _wait(3.0)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _info(info: Dictionary) -> void:
	guest_info = info


# --- both ---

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
	print("CHECK %s: metropeople %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: metropeople: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("METROPEOPLE: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await _wait(0.5)
	get_tree().quit()
