extends Node
## Test: the driving HUD (core/drive_hud.gd, mods/base/hud/driving.json).
##     host alone:   -- --host --drivehud [--port=N]                          (needs no window)
##     with a guest: -- --host --drivehud-host --port=N    and    -- --join=127.0.0.1 --port=N --drivehud
## Alone, on the airport's runway (nothing to hit), the player spawns a sedan and:
##   D1 the HUD node is not there on foot, is there once at the wheel, and is gone once out
##   D2 its speed reads the car's speed within ERR km/h at three speeds, the number on the
##      screen is that speed, and the bar is the speed over the sedan's own needle_top_kmh
##   D3 the units option (Options.speed_unit) turns the number into mph
##   D4 the handbrake light is lit while it is pulled and not after
##   D5 the radio part names the station the car is on, with the key (or, with a pad, the
##      pad's button) that turns the dial
##   D6 the health part falls when the car is shot (a pistol, by the host's combat)
##   D7 the gear: N standing, a number moving forward, R backing
##   D8 a plane: the HUD shows, with no gear and no handbrake light
##   D9 a car set burning: the warning says so and the health is empty
##   D11 removing a car while driving clears the HUD when the driver is back on foot
## As a guest (G1 to G3), the guest spawns its own sedan and drives it: the HUD reads its own
## (predicted) car's speed within ERR at two speeds; the host (--drivehud-host) shoots that
## car once a guest drives one, and the guest's health part falls (health is shared).
## Ends DRIVEHUD: PASS or FAIL (the host half, --drivehud-host, prints DRIVEHUD-HOST: DONE).
## `--drivehud-shot=FILE.png` (with a window) saves a picture of the HUD at 80 km/h.
## `--drivehud-break` leaves the HUD's speed in m/s labelled as km/h: D2 must FAIL.
## `--drivehud-break=freed` leaves a panel with no car up, as it was: D11 must FAIL.

const ROAD_Z := -400.0      # the airport's runway (see tools/flight.gd)
const RUNWAY_WEST := 1262.0
const ERR := 2.0            # km/h between the car's speed and what the HUD says, read at the same moment
const Options := preload("res://core/options.gd")
const Controls := preload("res://core/controls.gd")

var main: Node
var fails := 0
var verdicts := 0
var hud: Node


func run(m: Node) -> void:
	main = m
	hud = main.drive_hud
	if "--drivehud-host" in OS.get_cmdline_user_args():
		await _host_half()
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:police", "base:traffic"]:
			Rules.set_value(rule, 0)
		await _alone()
	else:
		await _guest()
	print("DRIVEHUD: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


func _speed_kmh(read: Dictionary) -> float:
	return float(read.get("speed", 0.0)) if str(read.get("units", "")) == "km/h" else float(read.get("speed", 0.0)) / 2.236936 * 3.6


func _panels() -> int:
	return main.vehicle_band.get_children().filter(func(c): return c.name == "DrivingHud" and not c.is_queued_for_deletion()).size()


## One drawn frame: the HUD has read the car (it runs in _process).
func _frame() -> void:
	await get_tree().process_frame
	await get_tree().process_frame


## Drive straight until the car is going about `kmh`, then read the HUD and the car on the same frame.
func _at_speed(car: Node3D, kmh: float, reverse: bool = false) -> Dictionary:
	var me: Node3D = main.local_player()
	var t := 0.0
	while car.linear_velocity.length() * 3.6 < kmh and t < 14.0:
		me.auto_drive = Vector3(-1.0 if reverse else 1.0, _straight(car), 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	me.auto_drive = Vector3(0, _straight(car), 0)
	await get_tree().process_frame
	var read: Dictionary = hud.read.duplicate()
	var real: float = car.linear_velocity.length() * 3.6
	return {"real": real, "hud": _speed_kmh(read), "read": read, "label": hud._speed.text if hud.panel else ""}


func _alone() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)
	await _frame()
	var before := _panels()
	var on_foot_null: bool = hud.panel == null
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "a sedan could be spawned and got into")
		return
	await _frame()
	_verdict(before == 0 and on_foot_null and _panels() == 1 and hud.panel != null and hud.panel.is_visible_in_tree(),
		"D1 the HUD is not there on foot (%d panels) and is there at the wheel (%d, shown %s)" % [before, _panels(), hud.panel != null and hud.panel.is_visible_in_tree()])
	# D7 standing: N
	await _wait(0.5)
	_verdict(str(hud.read.get("gear", "")) == "N", "D7 standing with no throttle the gear reads N (%s)" % hud.read.get("gear", ""))
	# D2 three speeds
	Options.speed_unit = "km/h"
	var top := float(Mods.data("vehicles")["base:sedan"]["hud"]["needle_top_kmh"])
	var gears: Array = []
	for kmh in [20.0, 50.0, 80.0]:
		var r: Dictionary = await _at_speed(car, kmh)
		var needle_ok: bool = absf(float(r["read"].get("needle", -1.0)) - r["real"] / top) < ERR / top + 0.01
		_verdict(absf(r["real"] - r["hud"]) <= ERR and r["label"] == "%d" % roundi(float(r["read"].get("speed", -1.0))) and needle_ok,
			"D2 at about %d km/h the HUD says %.1f km/h (the car %.1f; the screen \"%s\"; the bar %.3f of the sedan's %d)" % [kmh, r["hud"], r["real"], r["label"], float(r["read"].get("needle", -1.0)), top])
		gears.append(str(r["read"].get("gear", "")))
	for arg in OS.get_cmdline_user_args():      # `--drivehud-shot=FILE.png` (with a window): a picture of the HUD at speed
		if arg.begins_with("--drivehud-shot=") and DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(arg.get_slice("=", 1))
	_verdict(gears.all(func(g): return g.is_valid_int() and int(g) >= 1) and int(gears[2]) > int(gears[0]),
		"D7 moving forward the gear is a number, and higher at 80 than at 20 (%s)" % [gears])
	# D3 units
	var k: float = car.linear_velocity.length()
	Options.speed_unit = "mph"
	await _frame()
	var mph_read: Dictionary = hud.read.duplicate()
	var mph_ms: float = car.linear_velocity.length()
	_verdict(str(mph_read.get("units", "")) == "mph" and absf(float(mph_read.get("speed", 0.0)) - mph_ms * 2.236936) < 1.0 and hud._unit.text == "mph" and absf(float(mph_read.get("speed", 0.0)) - mph_ms * 3.6) > 5.0,
		"D3 with the option on mph the number is mph (%.1f %s for %.1f m/s; km/h would be %.1f)" % [float(mph_read.get("speed", 0.0)), mph_read.get("units", ""), mph_ms, k * 3.6])
	Options.speed_unit = ""
	# D4 handbrake
	me.auto_hand = 1.0
	await _wait(0.3)
	var lit: bool = bool(hud.read.get("hand", false))
	me.auto_hand = 0.0
	await _wait(0.3)
	_verdict(lit and not bool(hud.read.get("hand", true)), "D4 the handbrake light is lit while it is pulled (%s) and out after (%s)" % [lit, hud.read.get("hand", "")])
	# D5 radio
	var id: String = main.radio.station_of(car)
	var want_name: String = str(main.radio.stations[id]["name"]) if id != "" else ""
	var key_keys := str(hud.read.get("key", ""))
	Controls.pad = true
	await _frame()
	var key_pad := str(hud.read.get("key", ""))
	Controls.pad = false
	_verdict(id != "" and str(hud.read.get("station", "")) == want_name and key_keys.contains("[") and key_pad.contains("{"),
		"D5 the radio part names the car's station (\"%s\", the car's \"%s\"; the song \"%s\"), the dial's key %s, with a pad %s" % [hud.read.get("station", ""), want_name, hud.read.get("song", ""), key_keys, key_pad])
	# D6 shot
	await _stop(car)
	var h0 := float(hud.read.get("health", -1.0))
	var side: Vector3 = car.global_position + car.global_basis.x * 6.0 + Vector3.UP * 0.6
	var hits := 0
	for i in 3:
		hits += main.combat.shoot("base:pistol", side, car.global_position + Vector3.UP * 0.4, 0)
		await _wait(0.15)
	await _frame()
	var h1 := float(hud.read.get("health", -1.0))
	_verdict(h1 < h0 - 0.01 and absf(h1 - car.health / car.full_health) < 0.001,
		"D6 shot %d times (%d hits) the health part falls from %.3f to %.3f (the car %.0f of %.0f)" % [3, hits, h0, h1, car.health, car.full_health])
	# D7 reverse
	var rv: Dictionary = await _at_speed(car, 8.0, true)
	_verdict(str(rv["read"].get("gear", "")) == "R" and absf(rv["real"] - rv["hud"]) <= ERR, "D7 backing at %.1f km/h the gear reads R (%s; the HUD %.1f)" % [rv["real"], rv["read"].get("gear", ""), rv["hud"]])
	# D9 fire
	await _stop(car)
	car.hurt(car.health + 1.0, 0, {})
	await _wait(0.3)
	var fire_read: Dictionary = hud.read.duplicate()
	_verdict(str(fire_read.get("warn", "")) == "fire" and float(fire_read.get("health", 1.0)) == 0.0 and hud._warn.visible,
		"D9 burning: the warning is \"%s\" (shown %s), the health %.2f" % [fire_read.get("warn", ""), hud._warn.visible, float(fire_read.get("health", 1.0))])
	# D1 out
	await _leave(car)
	await _frame()
	_verdict(hud.panel == null and _panels() == 0 and hud.read.is_empty(), "D1 out of the car the HUD is gone (%d panels, made %d, freed %d)" % [_panels(), hud.stats["made"], hud.stats["freed"]])
	# D8 a plane
	var plane: Node3D = await _spawn("base:plane", Vector3(RUNWAY_WEST + 160.0, 0.6, ROAD_Z))
	if plane == null:
		_verdict(false, "D8 a plane could be spawned and got into")
		return
	await _wait(0.4)
	_verdict(hud.panel != null and str(hud.read.get("gear", "x")) == "" and not hud._gear.visible and not hud._hand.visible and hud.read.has("speed"),
		"D8 at a plane's controls the HUD shows the speed and health (%.2f), no gear (\"%s\") and no handbrake light" % [float(hud.read.get("health", -1.0)), hud.read.get("gear", "x")])
	await _leave(plane)
	await _teleport_from_wheel()
	await _removed_from_under()


## D11: the host removes the sedan its own player is driving, by the game's own request_remove.
## The player is put on foot by core/player.gd; the HUD must go too.
func _removed_from_under() -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me.auto_hand = 0.0
	me.position = main.ground(Vector3(RUNWAY_WEST + 26.0, 1.0, ROAD_Z - 12.0))      # (west of where the other checks leave their cars)
	await _wait(2.5)
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 30.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "D11 a sedan could be spawned and got into")
		return
	await _wait(0.5)
	await _frame()
	var at_wheel: bool = me.vehicle == car and me.in_car and int(car.driver_id) == multiplayer.get_unique_id()
	var shown: bool = hud.panel != null and hud.panel.is_visible_in_tree() and _panels() == 1
	var filled: bool = hud.shown_for == car and hud.read.has("speed") and hud.read.has("health") and hud.panel != null and hud._speed.text != ""
	_verdict(at_wheel and shown and filled,
		"D11 before the removal: at the wheel %s, the HUD shown %s (%d panels) and filled %s" % [at_wheel, shown, _panels(), filled])
	if not (at_wheel and shown and filled):
		return
	var freed_before: int = hud.stats["freed"]
	main.rpc_id(1, "request_remove", String(car.name))
	for i in 120:                        # at most two seconds: the car freed, then the player's own step puts them on foot
		await get_tree().physics_frame
		if not is_instance_valid(car) and me.vehicle == null and not me.in_car:
			break
	var freed: bool = not is_instance_valid(car)
	var on_foot: bool = me.vehicle == null and not me.in_car
	_verdict(freed and on_foot, "D11 the removal: the car freed %s, the player on foot %s" % [freed, on_foot])
	if not (freed and on_foot):
		return
	await _wait(0.3)
	await _frame()
	var there: bool = hud.panel != null
	_verdict(not there and _panels() == 0 and hud.read.is_empty() and int(hud.stats["freed"]) == freed_before + 1,
		"D11 the car gone from under its driver, the HUD is gone (there %s, shown %s, %d panels, read %d values, freed %d more)" % [there, there and hud.panel.is_visible_in_tree(), _panels(), hud.read.size(), int(hud.stats["freed"]) - freed_before])


## D10 (item 594; walaby's shot at the covered bridge, 2026-12-17): at the wheel at speed, the big
## map's teleport puts the player far off on foot. The HUD must go with the car, the body be drawn
## and the car be nobody's.
func _teleport_from_wheel() -> void:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "D10 a sedan could be spawned and got into")
		return
	await _at_speed(car, 40.0)
	me.auto_drive = null
	var was = Rules.get_value("base:teleport", false)
	Rules.set_value("base:teleport", true)
	var to := Vector2(RUNWAY_WEST + 400.0, ROAD_Z - 2500.0)
	main.request_teleport.rpc_id(1, to.x, to.y)
	for i in 120:                        # two seconds: the jump, the host's answer, the HUD's next frame
		await get_tree().physics_frame
		if i % 30 == 0:
			print("DRIVEHUD D10 at %s: vehicle %s, in_car %s, body %s, the car %s, HUD %s" % [me.global_position.snapped(Vector3.ONE), me.vehicle, me.in_car, me.body_mesh.visible, ("driven by %d" % int(car.driver_id)) if is_instance_valid(car) else "gone", hud.panel != null])
	await _frame()
	Rules.set_value("base:teleport", was)
	var far: bool = Vector2(me.global_position.x, me.global_position.z).distance_to(to) < 60.0
	var nobodys: bool = not is_instance_valid(car) or int(car.driver_id) != multiplayer.get_unique_id()
	_verdict(far and hud.panel == null and _panels() == 0 and me.vehicle == null and not me.in_car and me.body_mesh.visible and nobodys,
		"D10 teleported from the wheel at speed: put there %s, the HUD gone (%d panels), vehicle %s, in_car %s, the body drawn %s, the car nobody's %s" % [far, _panels(), me.vehicle, me.in_car, me.body_mesh.visible, nobodys])


func _guest() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_WEST + 356.0, 1.0, ROAD_Z - 12.0))
	await _wait(4.0)
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 360.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "G0 the guest could spawn a sedan and get in")
		return
	await _wait(0.5)
	var h0 := float(hud.read.get("health", -1.0))      # (before the host can have shot it: it waits for a stop after 50 km/h)
	_verdict(hud.panel != null and hud.shown_for == car and bool(car.predicting), "G1 the guest's HUD is up for its own car (predicted here: %s)" % car.predicting)
	for kmh in [25.0, 55.0]:
		var r: Dictionary = await _at_speed(car, kmh)
		_verdict(absf(r["real"] - r["hud"]) <= ERR and r["real"] > kmh * 0.8,
			"G2 the guest at about %d km/h: its HUD says %.1f, its own car %.1f" % [kmh, r["hud"], r["real"]])
	await _stop(car)
	var t := 0.0
	while float(hud.read.get("health", 1.0)) >= h0 - 0.01 and t < 12.0:
		await _wait(0.25)
		t += 0.25
	var h1 := float(hud.read.get("health", -1.0))
	_verdict(h1 < h0 - 0.01 and absf(h1 - car.health / car.full_health) < 0.001,
		"G3 the host shot the guest's car: the guest's health part fell from %.3f to %.3f (its copy's health %.0f) after %.2f s" % [h0, h1, car.health, t])
	await _leave(car)


## The host half: once a guest is driving a sedan and has stopped, shoot it, then wait for the guest to go.
func _host_half() -> void:
	while not main.in_game:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var t := 0.0
	var shot := false
	var had_guest := false
	while t < 150.0:
		await _wait(0.25)
		t += 0.25
		var guests: Array = multiplayer.get_peers()
		had_guest = had_guest or not guests.is_empty()
		if had_guest and guests.is_empty():
			break
		if shot:
			continue
		for car in get_tree().get_nodes_in_group("vehicles"):
			if car.def_id == "base:sedan" and int(car.driver_id) > 1 and car.linear_velocity.length() < 0.5 and car.get_meta("hud_seen_fast", false):
				var side: Vector3 = car.global_position + car.global_basis.x * 6.0 + Vector3.UP * 0.6
				var hits := 0
				for i in 3:
					hits += main.combat.shoot("base:pistol", side, car.global_position + Vector3.UP * 0.4, 0)
				print("DRIVEHUD-HOST shot the guest's car: %d hits, its health %.0f of %.0f" % [hits, car.health, car.full_health])
				shot = true
			elif car.def_id == "base:sedan" and int(car.driver_id) > 1 and car.linear_velocity.length() * 3.6 > 50.0:
				car.set_meta("hud_seen_fast", true)
	print("DRIVEHUD-HOST: DONE (shot %s)" % shot)
	main.quit_quietly()


func _stop(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	var t := 0.0
	while car.linear_velocity.length() > 0.3 and t < 8.0:
		me.auto_drive = Vector3(0, 0, 1)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	me.auto_drive = Vector3(0, 0, 0)
	await _wait(0.6)


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.2)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("DRIVEHUD ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != car:
		print("DRIVEHUD ", id, ": could not get in")
		return null
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me.auto_hand = 0.0
	me._use()
	await _wait(0.8)


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
