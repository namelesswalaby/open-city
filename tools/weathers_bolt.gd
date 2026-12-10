extends Node
## Check: lightning (Ada's design, Iteration 287, Part 10 and Part 4's flash; WS7), both halves,
## started by tools/weathers.gd for --weathers=bolt:
##     host:  -- --host --weathers=bolt --seed=1 --port=P
##     guest: -- --join=127.0.0.1 --weathers=bolt --port=P   (a few seconds after the host)
## In the tests' town, people, traffic and police off; the guest stands 8 m from the host. The host
## waits for the guest and for its clock (the trains', which the strikes are worked by), then:
##   B0 none in clear: the rule on, the hold at clear, 8 s: no strike on either machine; and worked
##      by hand, a thousand ticks of the nine cells under clear's record: none
##   B1 sixty seconds of a held storm: the same strikes on host and guest, each within 1 m and 0.1 s
##      (the moment each machine flashed it, by the one system clock both share), none on one only;
##      some at all
##   B2 never four flashes in a second: on both, over the minute; and worked by hand at 60 strikes a
##      minute a cell (a strike in every cell every tick), uncapped some second has four or more and
##      capped none has, with strikes dropped; the host's light jumped (its flash over 0)
##   B3 the rule off, a storm, aims every 2 s at odds 1: in 12 s the host's player, in the open, is
##      unhurt and nothing is aimed; meanwhile the option "Lightning flashes: off" keeps the flash at 0
##      with strikes falling
##   B4 the rule on, the same numbers: in 12 s the host's player, in the open, is struck (its health
##      falls), and the guest, under a slab the host lays 4 m over it, is never struck nor aimed at;
##      a strike aimed by hand at the guest's feet lands on the slab and hurts nobody
##   B5 a car spawned in the open 14 m off, a strike aimed by hand at it: its health falls
##   G1 the guest drew each aimed strike where the host put it (the same places, within 0.01 m, and
##      flashed them)
## `--weathers-break=clock` on the host (which tells the guest) puts the guest's clock a second out
## (core/trains.gd break_clock): B1 must FAIL. `--weathers-break=roof` lets the host aim at a player
## under a roof (core/lightning.gd break_roof): B4's guest verdict must FAIL. The sweep gives both
## at once: `--weathers-break=clock,roof`.

const Weather := preload("res://core/weather.gd")
const Lightning := preload("res://core/lightning.gd")
const Options := preload("res://core/options.gd")

var main: Node
var brk := ""
var failed := 0
var checks := 0
var _go := false                     # guest: the host has said where to stand
var _guest_report: Array = []        # host: [made, aimed, place, cells, clock known, rtt]
var _guest_place = null              # host: where the guest stands
var _cleared := false


func run(m: Node, brk_arg: String) -> void:
	main = m
	brk = brk_arg
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("WEATHERS %s %s" % [what, "PASS" if ok else "FAILED"])


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _bolt() -> Node:
	return main.weather_keeper.lightning if main.weather_keeper else null


func _hold(state: String) -> void:
	Rules.set_value(Weather.RULE, 1)
	Rules.set_value(Weather.HOLD, Weather.hold_number(state))


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value(Lightning.RULE, 0)
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "G0 no guest came in 60 s")
		_end()
		return
	var guest: int = multiplayer.get_peers()[0]
	var me: Node3D = main.local_player()
	var feet := _open_place(me)
	me.position = feet + Vector3.UP * 0.2
	print("WEATHERS bolt the host stands at %s, the sky open over it: %s" % [feet.snapped(Vector3.ONE * 0.1), Weather.open_at(feet, [me.get_rid()])])
	_hold("clear")
	_stand.rpc_id(guest, feet + Vector3(8.0, 0.0, 0.0), brk)
	started = Time.get_ticks_msec()
	while _guest_place == null and Time.get_ticks_msec() - started < 30000:
		await get_tree().physics_frame
	await _wait(2.0)
	while _bolt() == null:
		await get_tree().physics_frame
	var bolt := _bolt()
	bolt.break_roof = "roof" in brk.split(",")
	var c: Dictionary = bolt.conf if not bolt.conf.is_empty() else Lightning.read_conf()
	var seed := int(Net.shared.get("seed", {}).get("seed", 0))
	var cells: Array = bolt.cells_round(Vector2(feet.x, feet.z))
	# B0: clear.
	_clear_all(guest)
	await _wait(8.0)
	var host_clear: int = bolt.made.size()
	var g := await _ask(guest)
	var worked := Lightning.strikes(seed, cells, 0, 999, float(Weather.now()["thunder"]), c)
	_check(host_clear == 0 and not g.is_empty() and (g[0] as Array).is_empty() and (worked["kept"] as Array).is_empty() and float(Weather.now()["thunder"]) == 0.0,
		"B0 none in clear: %d strikes on the host and %s on the guest in 8 s; %d worked by hand over 1,000 ticks of the nine cells (thunder %s)" % [host_clear, (g[0] as Array).size() if not g.is_empty() else -1, (worked["kept"] as Array).size(), Weather.now()["thunder"]])
	print("WEATHERS bolt the guest's clock: known %s, round trip %s s" % [g[4] if not g.is_empty() else "?", g[5] if not g.is_empty() else "?"])
	# B1, B2: a minute of storm.
	_hold("storm")
	await _wait(1.0)
	_clear_all(guest)
	var t0 := Time.get_unix_time_from_system()
	await _wait(60.0)
	var t1 := Time.get_unix_time_from_system()
	var host_made: Array = bolt.made.duplicate()
	var peak: float = bolt.flash_peak
	g = await _ask(guest)
	var guest_made: Array = g[0] if not g.is_empty() else []
	var guest_cells: Array = g[3] if not g.is_empty() else []
	var by_key := {}
	for e: Dictionary in guest_made:
		by_key[e["key"]] = e
	var compared := 0
	var matched := 0
	var worst_m := 0.0
	var worst_s := 0.0
	var missing: Array = []
	for e: Dictionary in host_made:
		if float(e["unix"]) < t0 + 2.0 or float(e["unix"]) > t1 - 2.0:
			continue
		var k: String = e["key"]
		if not Vector2i(int(k.get_slice("/", 0)), int(k.get_slice("/", 1))) in guest_cells:
			continue
		compared += 1
		var o = by_key.get(k)
		if o == null:
			missing.append(k)
			continue
		var dm := Vector2(float(e["x"]) - float(o["x"]), float(e["z"]) - float(o["z"])).length()
		var ds := absf(float(e["unix"]) - float(o["unix"]))
		worst_m = maxf(worst_m, dm)
		worst_s = maxf(worst_s, ds)
		if dm <= 1.0 and ds <= 0.1:
			matched += 1
	var extra := 0                    # on the guest only
	var host_keys := {}
	for e: Dictionary in host_made:
		host_keys[e["key"]] = true
	for e: Dictionary in guest_made:
		if float(e["unix"]) > t0 + 2.0 and float(e["unix"]) < t1 - 2.0 and not host_keys.has(e["key"]):
			var k: String = e["key"]
			if Vector2i(int(k.get_slice("/", 0)), int(k.get_slice("/", 1))) in cells:
				extra += 1
	print("WEATHERS bolt the host's strikes: %s" % [host_made.map(func(e): return "%s at (%.0f, %.0f) %.3f" % [e["key"], e["x"], e["z"], float(e["unix"]) - t0])])
	_check(compared >= 5 and matched == compared and extra == 0,
		"B1 a minute of storm: %d of the host's %d strikes compared (%d on the guest), %d the same on both within 1 m and 0.1 s (the worst %.3f m, %.3f s); %d on the host only %s, %d on the guest only" % [compared, host_made.size(), guest_made.size(), matched, worst_m, worst_s, missing.size(), missing.slice(0, 4), extra])
	var host_most := Lightning.most_in_a_second(host_made.map(func(e): return float(e["unix"])))
	var guest_most := Lightning.most_in_a_second(guest_made.map(func(e): return float(e["unix"])))
	var raw := Lightning.strikes(seed, cells, 0, 149, 60.0, c, false)
	var capped := Lightning.strikes(seed, cells, 0, 149, 60.0, c, true)
	var raw_most := Lightning.most_in_a_second((raw["kept"] as Array).map(func(e): return float(e["t"])))
	var cap_most := Lightning.most_in_a_second((capped["kept"] as Array).map(func(e): return float(e["t"])))
	_check(host_most <= 3 and guest_most <= 3 and raw_most >= 4 and cap_most <= 3 and int(capped["dropped"]) > 0 and peak > 0.0,
		"B2 never four flashes in a second: the most in one second %d on the host, %d on the guest; at 60 a minute a cell by hand %d uncapped, %d capped (%d of %d dropped); the host's flash rose to %.2f" % [host_most, guest_most, raw_most, cap_most, capped["dropped"], (raw["kept"] as Array).size(), peak])
	# B3: the rule off.
	var r: Dictionary = Mods.rules.get(Lightning.RULE, {})
	var kept_rule := r.duplicate()
	r["aim_every"] = 2.0
	r["odds"] = 1.0
	Rules.set_value(Lightning.RULE, 0)
	var health0: float = main.combat.health_of(1)
	var aims0: int = bolt.aims
	Options.set_flashes("off", false)
	bolt.flash_peak = 0.0
	var made0: int = bolt.made.size()
	await _wait(12.0)
	var off_peak: float = bolt.flash_peak
	var off_made: int = bolt.made.size() - made0
	Options.set_flashes("full", false)
	_check(main.combat.health_of(1) == health0 and bolt.aims == aims0 and health0 > 0.0 and off_made > 0 and off_peak == 0.0,
		"B3 the rule off: the host's player in the open for 12 s of storm has %.0f health of %.0f, %d aimed; with flashes off %d strikes fell and the flash stayed %.2f" % [main.combat.health_of(1), health0, bolt.aims - aims0, off_made, off_peak])
	# B4: the rule on; the guest under a slab.
	var gp: Vector3 = _guest_place if _guest_place is Vector3 else feet + Vector3(8, 0, 0)
	var gbody: Node3D = main.players.get_node_or_null(str(guest))
	if gbody:
		gp = gbody.global_position
	var slab := StaticBody3D.new()
	slab.name = "TestRoof"
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6, 0.6, 6)
	shape.shape = box
	slab.add_child(shape)
	main.add_child(slab)
	slab.global_position = gp + Vector3(0, 4.3, 0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var guest_open := Weather.open_at(gp + Vector3.UP * 0.1, [gbody.get_rid()] if gbody else [])
	var ghealth0: float = main.combat.health_of(guest)
	bolt.aimed.clear()
	Rules.set_value(Lightning.RULE, 1)
	var struck: float = health0              # the least each had in the window (a player killed comes back after base:respawn_time, 3 s)
	var guest_least: float = ghealth0
	var window := Time.get_ticks_msec()
	while Time.get_ticks_msec() - window < 12000:
		await get_tree().physics_frame
		struck = minf(struck, main.combat.health_of(1))
		guest_least = minf(guest_least, main.combat.health_of(guest))
	var aimed_on: Array = bolt.aimed.duplicate()
	var at_guest := 0
	# (with odds 1 a strike aimed at a player falls within 1 m of its feet; the host stands about 8 m
	# off and is thrown when struck, so a ring of 6 m caught the host's strikes: item 402)
	for e: Dictionary in aimed_on:
		if Vector2(e["at"].x - gp.x, e["at"].z - gp.z).length() < 2.0:
			at_guest += 1
	Rules.set_value(Lightning.RULE, 0)
	var by_hand: Dictionary = bolt.aim_at(gp)
	await _wait(0.5)
	print("WEATHERS bolt aimed with the rule on: %s" % [aimed_on.map(func(e): return "(%.1f, %.1f, %.1f) hurt %s" % [e["at"].x, e["at"].y, e["at"].z, e["hurt"]])])
	print("WEATHERS bolt aimed by hand at the guest's feet %s: %s" % [gp.snapped(Vector3.ONE * 0.1), by_hand])
	_check(struck < health0 and not aimed_on.is_empty() and "1" in (aimed_on[0]["hurt"] as Array),
		"B4 the rule on: the host's player in the open was struck (%d aimed in 12 s; its health fell to %.0f, from %.0f)" % [aimed_on.size(), struck, health0])
	var hand_at: Vector3 = by_hand.get("at", Vector3.ZERO)
	_check(guest_open == 0.0 and guest_least == ghealth0 and main.combat.health_of(guest) == ghealth0 and at_guest == 0 and by_hand.get("hit", "") == "TestRoof" and hand_at.y > gp.y + 3.0 and (by_hand.get("hurt", ["?"]) as Array).is_empty(),
		"B4 the guest under the slab (open %s): never aimed at (%d near it), health %.0f of %.0f at its least; the strike aimed by hand landed on %s at %.1f m over its feet and hurt %s" % [guest_open, at_guest, guest_least, ghealth0,by_hand.get("hit", "?"), hand_at.y - gp.y, by_hand.get("hurt", [])])
	# B5: a car in the open, struck by hand.
	var car_at: Vector3 = main.ground(feet + Vector3(-14.0, 1.0, 0.0))
	main.request_spawn("base:sedan", Transform3D(Basis(), car_at))
	var car: Node3D = null
	for attempt in 30:
		await _wait(0.1)
		car = main.find_entity("base:sedan", car_at, 3.0)
		if car != null:
			break
	var car_before := float(car.get("health")) if car else -1.0
	var car_open := Weather.open_at(car.global_position, [car.get_rid()]) if car else -1.0
	var car_hit: Dictionary = bolt.aim_at(car.global_position) if car else {}
	await _wait(0.3)
	var car_after := float(car.get("health")) if car and is_instance_valid(car) else -1.0
	_check(car != null and car_open > 0.0 and car_after < car_before and str(car.name) in (car_hit.get("hurt", []) as Array),
		"B5 a car in the open (the sky open over it: %s) struck by hand: its health %.0f from %.0f, struck %s" % [car_open, car_after, car_before, car_hit.get("hurt", [])])
	# G1: what the guest drew.
	g = await _ask(guest)
	var gaimed: Array = g[1] if not g.is_empty() else []
	var host_aimed: Array = bolt.aimed
	var same := gaimed.size() == host_aimed.size() and not host_aimed.is_empty()
	var worst := 0.0
	for i in mini(gaimed.size(), host_aimed.size()):
		var d: float = (gaimed[i]["at"] as Vector3).distance_to(host_aimed[i]["at"])
		worst = maxf(worst, d)
		if d > 0.01:
			same = false
	var drawn := 0
	for e: Dictionary in (g[0] if not g.is_empty() else []):
		if e.get("aimed", false):
			drawn += 1
	_check(same and drawn >= gaimed.size(),
		"G1 the guest drew %d aimed strikes, the host sent %d, each where the host put it (the worst %.4f m apart), and flashed %d" % [gaimed.size(), host_aimed.size(), worst, drawn])
	for k in kept_rule:
		r[k] = kept_rule[k]
	slab.queue_free()
	_end()


## A place under the open sky near the player (the spawn first, then round it).
func _open_place(me: Node3D) -> Vector3:
	var base: Vector3 = me.global_position
	for ring in [0.0, 6.0, 12.0, 20.0, 30.0]:
		for a in 8:
			var p: Vector3 = main.ground(base + Vector3(cos(a * TAU / 8.0), 0, sin(a * TAU / 8.0)) * ring + Vector3.UP * 2.0)
			if Weather.open_at(p + Vector3.UP * 0.1, [me.get_rid()]) > 0.0 and Weather.open_at(p + Vector3(8, 0.1, 0)) > 0.0:
				return p
			if ring == 0.0:
				break
	return base


func _clear_all(guest: int) -> void:
	var bolt := _bolt()
	if bolt:
		bolt.clear_seen()
	_clear.rpc_id(guest)


func _ask(guest: int) -> Array:
	_guest_report = []
	_report_please.rpc_id(guest)
	var started := Time.get_ticks_msec()
	while _guest_report.is_empty() and Time.get_ticks_msec() - started < 10000:
		await get_tree().physics_frame
	return _guest_report


func _end() -> void:
	print("WEATHERS: %s (%d verdicts%s)" % ["PASS" if failed == 0 else "FAIL", checks, "" if failed == 0 else ", %d failed" % failed])
	for peer in multiplayer.get_peers():
		_quit.rpc_id(peer)
	await _wait(0.5)
	main.quit_quietly()


@rpc("authority", "reliable")
func _quit() -> void:
	main.quit_quietly()


@rpc("any_peer", "reliable")
func _stood(place: Vector3) -> void:
	_guest_place = place


@rpc("any_peer", "reliable")
func _report(made: Array, aimed: Array, place: Vector3, cells: Array, known: bool, rtt: float) -> void:
	_guest_report = [made, aimed, place, cells, known, rtt]


# --- the guest ---

@rpc("authority", "reliable")
func _stand(place: Vector3, host_brk: String) -> void:
	if "clock" in host_brk.split(","):              # (the break is the host's switch; the sweep gives it to the host alone)
		main.trains.break_clock = 1.0
	var me: Node3D = main.local_player()
	me.position = place + Vector3.UP * 0.2
	_go = true


@rpc("authority", "reliable")
func _clear() -> void:
	var bolt := _bolt()
	if bolt:
		bolt.clear_seen()


@rpc("authority", "reliable")
func _report_please() -> void:
	var bolt := _bolt()
	var me: Node3D = main.local_player()
	var at := Vector2(me.global_position.x, me.global_position.z)
	var eye = main.weather_keeper.eye()
	if eye != null:
		at = eye
	_report.rpc_id(1, bolt.made.duplicate() if bolt else [], bolt.aimed.duplicate() if bolt else [], me.global_position,
		bolt.cells_round(at) if bolt else [], main.trains.clock_known(), main.trains.clock_rtt)


func _guest() -> void:
	while not _go:
		await get_tree().physics_frame
	await _wait(1.0)
	_stood.rpc_id(1, main.local_player().global_position)
	while true:                          # (the host says when to quit)
		await _wait(1.0)
