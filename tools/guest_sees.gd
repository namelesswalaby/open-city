extends Node
## Check: what a guest sees, eleven things (pool P99). On the region map, both halves:
##     host:  -- --host --map=base:region --guestsees --port=N
##     guest: -- --join=127.0.0.1 --map=base:region --guestsees --port=N
##     break: --guestsees-break=<thing> on the host (or =all): the guest's reading of that thing is
##            frozen at what it first saw, as if the word never came; that thing must FAIL.
##            --guestsees-break=late: every word from the guest 1.5 s late; every thing must FAIL.
## The host does eleven things, one at a time, with the guest stood beside it, and for each reads the
## thing on its own machine and has the guest read the same on its own (the same reader on both: what
## is drawn where there is something drawn, else what that machine's own code goes by). The guest
## sends each reading when it changes; the host notes when the guest's first equals its own after
## the deed. Each thing has a verdict line, GUESTSEES <thing>: PASS or FAIL, PASS when the guest saw
## the same within LIMIT (1 s) of the host doing it:
##   door      a bus's doors opened (doors_open, and its door panels not drawn)
##   lights    a car's lights at night, once the game drives it (lights_on and the beam drawn)
##   seat      a police car's driver got out, the car still the game's (nobody drawn at its wheel)
##   fire      a car out of health, alight (fire 1)
##   limb      the host's own forearm cut off by two blows (its figure without the part on both)
##   weather   the weather held to a storm (Weather.sync_text(): the state, the wet, the fingerprint)
##   train     a running metro train held (train_at: stopped, and where, within 1 m)
##   shutter   a shut shop's shutter broken (the door box open and the shutter not drawn)
##   lock      the host's home's door opened from locked (is_locked)
##   boat      a motorboat moved 15 m along the water (its place within 1 m)
##   wanted    the guest made wanted at three (the level its own wanted line reads)
## Ends with GUESTSEES: PASS or FAIL (the host's).

const Weather := preload("res://core/weather.gd")
const LIMIT := 1.0                 # seconds: the guest must see it within this of the host doing it
const WAIT := 4.0                  # how long the host waits for the guest at all (a late sight is still reported)
const THINGS := ["door", "lights", "seat", "fire", "limb", "weather", "train", "shutter", "lock", "boat", "wanted"]
const HOME := "_guestsees_home"

var main: Node
var failed := 0
var passed := 0
var _subject := {}                 # both: thing -> what it is about (a node path, a key, a line and number)
var _guest_val := {}               # host: thing -> the guest's last reading
var _guest_at := {}                # host: thing -> msec it came
var _sent := {}                    # guest: thing -> the last reading sent
var _frozen := {}                  # guest, the break: thing -> the first reading, kept
var _send_in := 0.0
var _guest_id := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- every machine: the readers ---------------------------------------------------------------

func _node(thing: String) -> Node:
	var p = _subject.get(thing, "")
	return main.get_node_or_null(NodePath(str(p))) if str(p) != "" else null


## The thing as this machine shows it, as text ("" while there is nothing to read yet).
func read(thing: String) -> String:
	if not _subject.has(thing):
		return ""
	match thing:
		"door":
			var v: Node = _node(thing)
			if v == null:
				return ""
			var shown := 0
			for p in v._door_panels:
				if is_instance_valid(p) and p.visible:
					shown += 1
			return "open=%s panels_drawn=%d" % [v.doors_open, shown]
		"lights":
			var v: Node = _node(thing)
			if v == null:
				return ""
			return "lights=%s beam=%s" % [v.lights_on, v._beam.visible if v._beam != null else "none"]
		"seat":
			var v: Node = _node(thing)
			return "" if v == null else "at_wheel=%d" % int(v.driver_seen()["who"])
		"fire":
			var v: Node = _node(thing)
			return "" if v == null else "fire=%d" % int(v.fire)
		"limb":
			var p: Node = main.players.get_node_or_null(str(_subject[thing]))
			if p == null or p.figure == null:
				return ""
			return "forearm_r=%s" % ("on" if p.figure.parts.has("forearm_r") else "off")
		"weather":
			return Weather.sync_text()
		"train":
			var s: Array = _subject[thing]
			if main.trains == null or not main.trains.circuits.has(s[0]) or not main.trains.clock_known():
				return ""
			var now: float = main.trains.now()
			var a: Dictionary = main.trains.train_at(s[0], int(s[1]), now)
			var b: Dictionary = main.trains.train_at(s[0], int(s[1]), now + 5.0)
			return "stopped=%s x=%.2f" % [absf(float(b["x"]) - float(a["x"])) < 0.01, float(a["x"])]
		"shutter":
			var d: Dictionary = main.hours_keeper.doors.get(str(_subject[thing]), {})
			if d.is_empty():
				return ""
			var box: Dictionary = d["box"]
			return "solid=%s drawn=%s" % [box["shut"], (box["mesh"] as Node3D).visible]
		"lock":
			if not main.homes.places.has(HOME):
				return ""
			return "locked=%s" % main.homes.is_locked(HOME)
		"boat":
			var v: Node3D = _node(thing)
			return "" if v == null else "%.2f,%.2f" % [v.global_position.x, v.global_position.z]
		"wanted":
			return "level=%d" % int(Net.shared.get("heat", {}).get(int(_subject[thing]), 0))
	return ""


## Do two readings show the same? Places within a metre; the rest to the letter.
static func same(thing: String, a: String, b: String) -> bool:
	if a == "" or b == "":
		return false
	if thing == "boat":
		var pa := a.split(",")
		var pb := b.split(",")
		return Vector2(float(pa[0]), float(pa[1])).distance_to(Vector2(float(pb[0]), float(pb[1]))) <= 1.0
	if thing == "train":
		var ta := a.split(" ")
		var tb := b.split(" ")
		return ta[0] == tb[0] and absf(float(ta[1].trim_prefix("x=")) - float(tb[1].trim_prefix("x="))) <= 1.0
	return a == b


# --- the guest ---------------------------------------------------------------------------------

@rpc("authority", "call_remote", "reliable")
func watch(thing: String, subject: Variant) -> void:
	_subject[thing] = subject
	_sent.erase(thing)
	_frozen.erase(thing)
	if thing == "lock":
		for e in Net.shared.get("guestsees_home", []):
			if not main.homes.places.has(str(e["id"])):
				main.homes.place(e)


func _guest() -> void:
	print("GUESTSEES guest: in the game")
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await get_tree().physics_frame
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break       # the host left during the frame (item 205: reading the trains' clock then prints an ERROR)
		_send_in -= get_physics_process_delta_time()
		if _send_in > 0.0:
			continue
		_send_in = 0.05
		var brk := str(Net.shared.get("guestsees_break", ""))
		for thing in _subject:
			var r := read(thing)
			if r != "" and (brk == thing or brk == "all"):     # the break: the first reading, for ever
				if not _frozen.has(thing):
					_frozen[thing] = r
				r = _frozen[thing]
			if r != str(_sent.get(thing, "<none>")):
				_sent[thing] = r
				if brk == "late":         # the break: every word 1.5 s late (the limit must FAIL it)
					var say := func(t: String, v: String): saw.rpc_id(1, t, v)
					get_tree().create_timer(1.5).timeout.connect(say.bind(thing, r))
				else:
					saw.rpc_id(1, thing, r)
	print("GUESTSEES guest: done")
	get_tree().quit(0)


# --- the host ----------------------------------------------------------------------------------

@rpc("any_peer", "call_remote", "reliable")
func saw(thing: String, value: String) -> void:
	if not multiplayer.is_server() or multiplayer.get_remote_sender_id() != _guest_id:
		return
	_guest_val[thing] = value
	_guest_at[thing] = Time.get_ticks_msec()


func _host() -> void:
	var brk := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--guestsees-break="):
			brk = a.get_slice("=", 1)
	Net.share("guestsees_break", brk)
	if brk != "":
		print("GUESTSEES: the break: the guest's reading of '%s' frozen at its first (that must FAIL)" % brk)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:bleeding", 0)           # (a cut forearm bled the host to death, and the comeback moved it)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 22.5)          # night: lamps lit, shops shut
	var me: Node3D = main.local_player()
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var waited := 0.0
	var guest: Node3D = null
	while guest == null and waited < 90.0:
		for p in main.players.get_children():
			if not p.is_local:
				guest = p
		await _wait(0.25)
		waited += 0.25
	if guest == null:
		_verdict("joined", false, "no guest joined in 90 s")
		_end()
		return
	_guest_id = int(guest.peer_id)
	print("GUESTSEES: a guest (%d) joined after %.1f s" % [_guest_id, waited])
	await _wait(3.0)

	# the vehicles' things, on open ground by the spawn
	var here: Vector3 = _on(spawn)
	await _stand(me, guest, here)
	var bus: Node = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), _on(here + Vector3(12, 0, 0)) + Vector3.UP)})
	var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(here + Vector3(-10, 0, 8)) + Vector3.UP)})
	var car2: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(here + Vector3(-40, 0, -30)) + Vector3.UP)})     # (far off: it bursts 6 s later)
	await _wait(2.0)
	if bus != null:
		await _thing("door", main.get_path_to(bus), func(): bus.doors_open = true)
	else:
		_verdict("door", false, "no bus could be spawned")
	if car != null:
		await _thing("lights", main.get_path_to(car), func(): car.autopilot = true)
		car.autopilot = false
	else:
		_verdict("lights", false, "no car could be spawned")
	var cruiser: Node = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), _on(here + Vector3(-10, 0, 18)) + Vector3.UP)})
	if cruiser != null:
		cruiser.autopilot = true
		await _thing("seat", main.get_path_to(cruiser), func(): cruiser.seat_left = true, "at_wheel=0")
		cruiser.autopilot = false
	else:
		_verdict("seat", false, "no police car could be spawned")
	if car2 != null:
		await _thing("fire", main.get_path_to(car2), func(): car2.hurt(1.0e6, 0, {}))
	else:
		_verdict("fire", false, "no car could be spawned")


	# the weather held to a storm
	var storm := func():
		Rules.set_value(Weather.RULE, true)
		Rules.set_value(Weather.HOLD, Weather.hold_number("storm"))
	await _thing("weather", "", storm)
	Rules.set_value(Weather.RULE, false)

	# a running train held
	var pick := _running_train()
	if pick.is_empty():
		_verdict("train", false, "no train running on this map's lines (%d lines)" % (main.trains.circuits.size() if main.trains else 0))
	else:
		await _thing("train", pick, func(): main.trains.hold(pick[0], int(pick[1])))
		main.trains.release(pick[0], int(pick[1]))

	# a shut shop's shutter broken
	var shop := _shop_near(spawn)
	if shop.is_empty():
		_verdict("shutter", false, "no registered shop with a door on this map (the fixture is missing)")
	else:
		await _stand(me, guest, shop["aside"])
		var t := 0.0
		while (not main.hours_keeper.doors.has(shop["key"]) or not main.hours_keeper.is_shut(main.hours_keeper.doors[shop["key"]])) and t < 5.0:
			await _wait(0.25)
			t += 0.25
		await _thing("shutter", shop["key"], func(): main.hours_keeper.break_lock(shop["key"], 0))

	# the host's home, its door opened from locked
	var at: Vector3 = spawn + Vector3(-16, 0, 0)
	var g: float = _on(at).y
	var entries := [{"id": HOME, "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65}]
	await _stand(me, guest, _on(spawn))
	if main.homes.place(entries[0]) != "":
		_verdict("lock", false, "the home could not be stood")
	else:
		Net.share("guestsees_home", entries)
		var key := str(main.world_save.keys.get(1, ""))
		if key == "":
			_verdict("lock", false, "the host has no record to hold a home in")
		else:
			main.world_save.data["players"][key]["home"] = HOME
			main.world_save.data["players"][key]["door"] = "locked"
			main.world_save.changed()
			main.homes._publish()
			var open_door := func():
				main.world_save.data["players"][key]["door"] = "open"
				main.world_save.changed()
				main.homes._publish()
			await _thing("lock", HOME, open_door, "locked=true")

	# a boat moved along the water
	var wet: Vector3 = _water(spawn, 2500.0)
	var boat: Node3D = null
	var to := Vector3.INF
	if wet != Vector3.INF:
		await _stand(me, guest, wet)          # (in the water beside it: a swim)
		boat = main.spawn_entity({"id": "base:motorboat", "xform": Transform3D(Basis(), wet)})
		for way in [Vector3(15, 0, 0), Vector3(-15, 0, 0), Vector3(0, 0, 15), Vector3(0, 0, -15), Vector3(10, 0, 10), Vector3(-10, 0, -10), Vector3(10, 0, -10), Vector3(-10, 0, 10)]:
			var w := _water(wet + way, 4.0)
			if w != Vector3.INF and Vector2(w.x - wet.x, w.z - wet.z).length() >= 10.0:
				to = w
				break
	if boat == null or to == Vector3.INF:
		_verdict("boat", false, "no water to put a boat on near the spawn (%s)" % wet)
	else:
		await _wait(3.0)
		var move := func():
			boat.linear_velocity = Vector3.ZERO
			boat.global_position = Vector3(to.x, boat.global_position.y, to.z)
		await _thing("boat", main.get_path_to(boat), move)

	await _stand(me, guest, _on(spawn))
	# a forearm off, the host's own
	var cut := func():
		if me.figure == null or not me.figure.parts.has("forearm_r"):
			return
		var hand_at: Vector3 = me.figure.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
		main.combat.damage(me, 20.0, 0, {"at": hand_at})
		main.combat.damage(me, 20.0, 0, {"at": hand_at})
	print("GUESTSEES limb: the host's health %.0f, dead %s, figure %s, in a car %s" % [main.combat.health_of(1), main.combat.is_dead(1), me.figure != null, me.in_car])
	await _thing("limb", 1, cut)
	main.combat.heal(1)
	# the guest wanted at three
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops == null:
		_verdict("wanted", false, "no police script")
	else:
		var lv: Array = cops.response["level_at"]
		await _thing("wanted", _guest_id, func(): cops.heat[_guest_id] = float(lv[2]) + 0.5)
		cops.heat.erase(_guest_id)
	_end()


## One thing: the guest told what to read, the deed done, then the host's reading against the guest's.
## `before` (optional): what the host's reading must be before the deed (else it is waited for).
func _thing(thing: String, subject: Variant, deed: Callable, before: String = "") -> void:
	_subject[thing] = subject
	_guest_val.erase(thing)
	watch.rpc_id(_guest_id, thing, subject)
	# both readings settled and the same before the deed (else the check would not mean much)
	var t := 0.0
	while t < 6.0 and not (same(thing, read(thing), str(_guest_val.get(thing, ""))) and (before == "" or read(thing) == before)):
		await _wait(0.05)
		t += 0.05
	var mine0 := read(thing)
	var theirs0 := str(_guest_val.get(thing, ""))
	deed.call()
	var t0 := Time.get_ticks_msec()
	var mine := read(thing)
	var changed_at := -1
	var seen_at := -1
	while Time.get_ticks_msec() - t0 < int(WAIT * 1000.0):
		await get_tree().physics_frame
		mine = read(thing)
		if changed_at < 0 and mine != "" and not same(thing, mine, mine0):
			changed_at = Time.get_ticks_msec()
		if changed_at >= 0 and same(thing, mine, str(_guest_val.get(thing, ""))):
			seen_at = int(_guest_at.get(thing, Time.get_ticks_msec()))
			seen_at = maxi(seen_at, changed_at)
			break
	var took := (seen_at - t0) / 1000.0 if seen_at >= 0 else INF
	var why := "before: host '%s', guest '%s'; after: host '%s', guest '%s'; health: host %.0f, guest %.0f" % [mine0, theirs0, mine, str(_guest_val.get(thing, "")),
		main.combat.health_of(1), main.combat.health_of(_guest_id)]
	if changed_at < 0:
		_verdict(thing, false, "the host's own reading never changed (%s)" % why)
	elif seen_at < 0:
		_verdict(thing, false, "the guest never saw the same in %.0f s (%s)" % [WAIT, why])
	else:
		_verdict(thing, took <= LIMIT, "the guest saw the same after %.2f s (%.1f at most; %s)" % [took, LIMIT, why])


## Host and guest stood a few metres apart at a place, and a moment for the world near it to be stood.
func _stand(me: Node3D, guest: Node3D, at: Vector3) -> void:
	me.teleport(at + Vector3.UP)
	guest.teleport.rpc_id(_guest_id, at + Vector3(3, 1, 0))
	await _wait(2.5)


## A train of a line that is running now and will be for the next five seconds: [line, n].
func _running_train() -> Array:
	if main.trains == null:
		return []
	for line in main.trains.circuits:
		for n in int(main.trains.circuits[line]["n"]):
			var now: float = main.trains.now()
			var a: Dictionary = main.trains.train_at(line, n, now)
			var b: Dictionary = main.trains.train_at(line, n, now + 5.0)
			if absf(float(a["v"])) > 3.0 and absf(float(b["x"]) - float(a["x"])) > 5.0:
				return [line, n]
	return []


## The nearest registered shop with a door to the spawn, wherever on the map it stands: {key, aside}. (As tools/hours.gd finds one.)
func _shop_near(spawn: Vector3) -> Dictionary:
	var keeper: Node = main.hours_keeper
	var cs: float = main.city.cell_size
	var best := {}
	var best_d := INF
	var sp := Vector2(spawn.x, spawn.z)
	for k: Vector2i in main.city.cells:
		var cell: Dictionary = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if not keeper.places.has(block_id):
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			if keeper.trade_of(block_id, b) != "shop":
				continue
			var p: Array = b["pos"]
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			if c.distance_to(sp) >= best_d:
				continue
			var list: Array = keeper.doors_of(b, Vector3(c.x, main.city.surface(c.x, c.y), c.y))
			if list.is_empty():
				continue
			best_d = c.distance_to(sp)
			var door: Vector3 = list[0]["at"]
			var out := Vector2(door.x - c.x, door.z - c.y).normalized()
			var aside := Vector2(door.x, door.z) + out * 4.0 + Vector2(out.y, -out.x) * 3.0
			best = {"key": "%d,%d:%d:0" % [k.x, k.y, i], "aside": Vector3(aside.x, main.city.surface(aside.x, aside.y), aside.y)}
	return best


## The land's top under a point (city.ground adds the height to the point's own y: the y here is 0).
func _on(at: Vector3) -> Vector3:
	return main.ground(Vector3(at.x, 0.0, at.z))


func _water(at: Vector3, reach: float = 400.0) -> Vector3:
	return preload("res://core/buoyancy.gd").find_water(main.city, at, 1.2, reach)


func _verdict(name: String, ok: bool, text: String) -> void:
	if ok:
		passed += 1
	else:
		failed += 1
	print("GUESTSEES %s: %s: %s" % [name, "PASS" if ok else "FAIL", text])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _end() -> void:
	print("GUESTSEES: %s (%d of %d things the same on the guest within %.0f s)" % ["PASS" if failed == 0 and passed == THINGS.size() else "FAIL", passed, THINGS.size(), LIMIT])
	await _wait(0.5)
	get_tree().quit(0)
