extends Node
## Development tool: the charge sheet and the trial by machine on a bust (item 480; mods/base/scripts/police.gd,
## mods/base/police/court.json).
##     host:  -- --host --court --port=N
##     guest: -- --join=127.0.0.1 --court --port=N      (started within 30 s of the host)
## With a guest, first: the guest is charged (two murders, one vehicle theft), wanted at rung three and busted.
##   K1 (host) the guest's trial is not shown on the host's screen;
##   G1 (guest) its own sheet reached it while it was wanted;
##   G2 (guest) its own trial opened: its charges, the rung's force, the verdict, the sentence.
## Then the host, alone:
##   C1 the ledger counted the witnessed crimes by kind;            (--court-break=count must FAIL)
##   C2 the sheet was shared with that player;                       (=count)
##   C3 a bust at rung five opens the terminal: the charges, SPI, GUILTY IN ABSENTIA, the months;  (=forget)
##   C4 the ledger is gone with the streak after the bust;
##   C5 a key closes it;                                             (=key)
##   C6 a pad's button closes it;                                    (=key)
##   C7 left alone, it closes by itself after shows_for;
##   C8 at rung seven there is no trial.                             (=seven)
##   C9 a police car theft has its own line on the sentencing table, and costs more months than an ordinary car.
## With a guest, before the guest is charged:
##   K2 (host) a car taken with another player riding in it is a theft that was seen.   (=riders)
## (K1 FAILs with =others.) Ends with COURT: PASS or FAIL (host), COURT guest: PASS or FAIL (guest).

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var crimes := {}


func run(m: Node) -> void:
	main = m
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	var data: Dictionary = Mods.data("crimes")
	for id in data:
		crimes[str(data[id].get("name", ""))] = data[id]
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _host() -> void:
	await _wait(1.0)
	var court: Dictionary = cops.response.get("court", {})
	_say(not court.is_empty() and bool(court.get("on", false)), "the police's settings hold a court record, switched on (%d keys)" % court.size())
	cops.response["reinforce_every"] = 100000.0
	var steps: Array = cops.response["level_at"]

	var plain: int = cops.sentence_of({str(_crime_of("vehicle_stolen").get("name", "?")): 1})
	var police: String = str(_crime_of("police_car_stolen").get("name", "?"))
	var dear: int = cops.sentence_of({police: 1})
	_say((court.get("months_each", {}) as Dictionary).has(police) and dear > plain, "C9 '%s' has its own line and costs %d months, an ordinary car %d" % [police, dear, plain])

	# --- a guest, if one comes ---
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	if guest != null:
		var gid := int(guest.peer_id)
		await _wait(4.0)
		await _rider_saw(gid)
		_charge(gid, ["Murder", "Murder", "Vehicle theft"])
		await _hold(gid, float(steps[2]) + 0.5, 3.0)
		print("COURT guest %d sheet %s, rung %d" % [gid, cops.ledger.get(gid, {}), cops.level_of(gid)])
		cops._bust(main, gid, guest)
		await _wait(2.0)
		_say(cops.trial.is_empty(), "K1 the guest's trial is not on the host's screen (%s)" % [cops.trial])
		await _wait(6.0)
	else:
		print("COURT no guest came (the guest's verdicts are not run)")

	# --- the host's own ---
	_charge(1, ["Murder", "Murder", "Vehicle theft"])
	await _hold(1, float(steps[4]) + 0.5, 1.5)
	var want := {"Murder": 2, "Vehicle theft": 1}
	_say(cops.ledger.get(1, {}) == want, "C1 the ledger counted the witnessed crimes by kind: %s" % [cops.ledger.get(1, {})])
	_say(cops.own_charges == want, "C2 the sheet was shared with the player: %s" % [cops.own_charges])
	var rung: int = cops.level_of(1)
	var agency := str(cops.row_of(rung).get("name", ""))
	var months: int = cops.sentence_of(want)
	cops._bust(main, 1, me)
	await _wait(0.4 + float(court.get("line_every", 0.15)) * 14.0)
	var t: Dictionary = cops.trial
	var text := "\n".join(t.get("lines", []))
	var court_node: Node = main.hud.find_child("CourtTerminal", true, false)
	_say(bool(t.get("open", false)) and court_node != null and t.get("charges", {}) == want and str(t.get("agency", "")) == agency and agency.begins_with("SPI")
		and text.contains(str(court.get("verdict", "?"))) and str(court.get("verdict", "")).contains("GUILTY IN ABSENTIA") and text.contains(str(court.get("sentence", "%d")) % months)
		and text.contains("MURDER") and text.contains("VEHICLE THEFT"),
		"C3 a bust at rung %d opens the terminal: charges %s, agency '%s', %d months, on screen %s:\n%s" % [rung, t.get("charges", {}), t.get("agency", ""), int(t.get("months", 0)), court_node != null, text])
	_say(not cops.ledger.has(1) and not cops.heat.has(1), "C4 the ledger went with the streak (%s)" % [cops.ledger])
	var key := InputEventKey.new()
	key.keycode = KEY_SPACE
	key.physical_keycode = KEY_SPACE
	key.pressed = true
	Input.parse_input_event(key)
	await _wait(0.3)
	_say(not bool(cops.trial.get("open", true)), "C5 a key closes it (open: %s)" % cops.trial.get("open"))

	_charge(1, ["Assault"])
	await _hold(1, float(steps[0]) + 0.2, 1.0)
	cops._bust(main, 1, me)
	await _wait(float(court.get("close_after", 0.6)) + 0.3)
	var opened := bool(cops.trial.get("open", false))
	var pad := InputEventJoypadButton.new()
	pad.button_index = JOY_BUTTON_A
	pad.pressed = true
	Input.parse_input_event(pad)
	await _wait(0.3)
	_say(opened and not bool(cops.trial.get("open", true)), "C6 a pad's button closes it (open before %s, after %s; rung one, '%s')" % [opened, cops.trial.get("open"), cops.trial.get("agency", "")])

	_charge(1, ["Assault"])
	await _hold(1, float(steps[1]) + 0.2, 1.0)
	cops._bust(main, 1, me)
	await _wait(1.0)
	opened = bool(cops.trial.get("open", false))
	await _wait(float(court.get("shows_for", 8.0)))
	_say(opened and not bool(cops.trial.get("open", true)), "C7 left alone, it closes by itself after %.1f s (open at first %s, then %s)" % [float(court.get("shows_for", 8.0)), opened, cops.trial.get("open")])

	cops.trial = {}
	_charge(1, ["Murder"])
	await _hold(1, float(steps[steps.size() - 1]) + 1.0, 1.0)
	var top: int = cops.level_of(1)
	cops._bust(main, 1, me)
	await _wait(1.0)
	_say(top == steps.size() and cops.trial.is_empty() and main.hud.find_child("CourtTerminal", true, false) == null, "C8 at rung %d there is no trial (%s)" % [top, cops.trial])

	_clear()
	print("COURT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The crime file for one event.
## K2: the police's own witness test (not_a_crime) is asked about a car the host's player has taken, twice
## in the same instant: with the guest's number in one of the car's passenger seats, and with the seats
## empty. Nobody else may have seen for the asking: the distance the police and people see a crime from is
## 0 while it is asked, and the traffic and the people are off for this check. With the rider it must be
## seen (""), without it unseen. The car is a parked one made for this, and nobody is put into it: the
## test reads the car's seats and who is at the wheel, and both are put back as they were before a step passes.
func _rider_saw(gid: int) -> void:
	var theft := _crime_of("vehicle_stolen")
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3(0, 0.3, -6)), "transient": true})
	await _wait(1.0)
	if theft.is_empty() or not is_instance_valid(car) or car.riders.is_empty():
		_say(false, "K2 the theft's crime file (%s) and a parked car with a passenger seat (%s)" % [not theft.is_empty(), is_instance_valid(car)])
		return
	var info := {"vehicle": car, "by": 1}
	var kept_riders: PackedInt32Array = car.riders
	var kept_driver: int = car.driver_id
	var kept_within = cops.response.get("seen_within")
	cops.response["seen_within"] = 0.0
	car.driver_id = 1
	var seats := PackedInt32Array(kept_riders)
	seats[0] = gid
	car.riders = seats
	var with_rider: String = cops.not_a_crime(info, theft)
	car.riders = kept_riders
	var alone: String = cops.not_a_crime(info, theft)
	car.driver_id = kept_driver
	if kept_within == null:
		cops.response.erase("seen_within")
	else:
		cops.response["seen_within"] = kept_within
	_say(with_rider == "" and alone.begins_with("unseen"), "K2 a car taken with player %d riding in it was seen ('%s'), and with nobody in it and nobody near it was not ('%s')" % [gid, with_rider, alone])
	car.queue_free()
	await _wait(0.5)


func _crime_of(event: String) -> Dictionary:
	for n in crimes:
		if str(crimes[n].get("event", "")) == event:
			return crimes[n]
	return {}


## Crimes by their file's name, as the police take them (each passes their witness test: these need none).
## Each charge as a witnessed crime: the event carries no victim or place, so a crime file's
## "seen" is taken off here (murder's since item 604; who saw what is tools/police.gd's).
func _charge(peer: int, names: Array) -> void:
	for n in names:
		cops._crime_at.clear()
		var crime: Dictionary = (crimes[n] as Dictionary).duplicate()
		crime.erase("seen")
		cops._on_crime({"by": peer}, crime)


## The heat held at `h` for `seconds`, nobody sent.
func _hold(peer: int, h: float, seconds: float) -> void:
	var began := _now()
	while _now() - began < seconds:
		cops.heat[peer] = h
		cops._last_crime[peer] = cops._now()
		cops._last_unit[peer] = cops._now() + 100000.0
		_clear()
		await get_tree().physics_frame


# ---------------------------------------------------------------- the guest

func _guest() -> void:
	var sheet := {}
	var began := _now()
	while _now() - began < 90.0 and not bool(cops.trial.get("open", false)):
		if not cops.own_charges.is_empty():
			sheet = cops.own_charges.duplicate()
		await _wait(0.1)
		if not multiplayer.has_multiplayer_peer() or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
	await _wait(1.5)
	var want := {"Murder": 2, "Vehicle theft": 1}
	var court: Dictionary = cops.response.get("court", {})
	var t: Dictionary = cops.trial
	var text := "\n".join(t.get("lines", []))
	_say(sheet == want, "G1 guest: its own sheet reached it while it was wanted: %s" % [sheet])
	_say(t.get("charges", {}) == want and str(t.get("agency", "")) == "local armed response" and text.contains(str(court.get("verdict", "?"))) and int(t.get("months", 0)) == cops.sentence_of(want),
		"G2 guest: its own trial opened: %s, '%s', %d months:\n%s" % [t.get("charges", {}), t.get("agency", ""), int(t.get("months", 0)), text])
	print("COURT guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


# ---------------------------------------------------------------- helpers

func _clear() -> void:
	for u in cops.units:
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
	cops.units.clear()
	for s in cops.strays:
		if is_instance_valid(s[0]):
			s[0].queue_free()
	cops.strays.clear()


func _say(ok: bool, what: String) -> void:
	print("COURT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
