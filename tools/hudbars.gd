extends Node
## Test: the player's and the vehicle's bars hide themselves (item 457; core/combat.gd's
## _health_hud, core/drive_hud.gd's _bar_seen, the option Options.hud_bars).
##     -- --host --hudbars [--port=N]                          (needs no window)
## On foot, the option on Auto, regen and the police off:
##   H1 at full health, calm, hands down and not wanted, the health bar is hidden
##   H2 harm brings it in
##   H3 it never fades while under full health (6 s on)
##   H4 healing to full brings it in, and it fades once the linger is over
##   H5 combat (fists up) brings it in
##   H6 wanted heat brings it in; it fades once the heat is gone
##   H7 Always: seen at full and calm; Off: no bar at all, even hurt
## At the wheel of a sedan on the airport's runway:
##   V1 a whole sedan's bar is hidden when you get in, and stays hidden driving
##   V2 a hit brings it in, and it stays while the car is damaged (6 s on)
##   V3 mended whole, it is still seen at 3 s and gone after the 5 s linger and its fade
##   V4 getting into a damaged car, the bar is seen at once
##   V5 Always: seen on a whole car; Off: hidden on a damaged one
## Ends HUDBARS: PASS or FAIL. `--hudbars-break` lets the health bar fade while still hurt:
## H3 must FAIL.

const ROAD_Z := -400.0      # the airport's runway (as tools/drivehud.gd)
const RUNWAY_WEST := 1262.0
const Options := preload("res://core/options.gd")

var main: Node
var combat: Node
var hud: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	hud = m.drive_hud
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic", "base:health_regen", "base:stamina"]:
		Rules.set_value(rule, 0)
	Options.hud_bars = "auto"
	await _on_foot()
	await _driving()
	Options.hud_bars = "auto"
	print("HUDBARS: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _calm(me: Node) -> void:
	combat.hands_chosen[me.peer_id] = false
	combat.hands_auto.erase(me.peer_id)
	Net.share("heat", {})


func _on_foot() -> void:
	var me: Node3D = main.local_player()
	var pid: int = me.peer_id
	var full: float = combat.max_health()
	combat.health[pid] = full
	_calm(me)
	await _wait(5.0)
	var mode: String = combat.health_mode_now()
	_verdict(mode == "relevant" and combat.health_shown == 0.0 and not combat.health_wanted,
		"H1 full and calm on Auto (mode %s): the health bar is hidden (shown %.2f)" % [mode, combat.health_shown])
	combat.health[pid] = full * 0.6
	await _wait(0.5)
	_verdict(combat.health_shown >= 0.99, "H2 harm (to 60%%): the bar comes in (shown %.2f)" % combat.health_shown)
	await _wait(6.0)
	_verdict(combat.health_shown >= 0.99 and combat.health_wanted,
		"H3 6 s on at 60%%: the bar has not faded (shown %.2f, wanted %s)" % [combat.health_shown, combat.health_wanted])
	combat.health[pid] = full
	await _wait(0.5)
	var healed: float = combat.health_shown
	await _wait(4.5)
	_verdict(healed >= 0.99 and combat.health_shown == 0.0,
		"H4 healed to full: seen (%.2f), then gone once the linger is over (%.2f)" % [healed, combat.health_shown])
	combat.hands_chosen[pid] = true
	await _wait(0.5)
	var fists: float = combat.health_shown
	_calm(me)
	await _wait(4.5)
	_verdict(fists >= 0.99 and combat.health_shown == 0.0, "H5 fists up: seen (%.2f); hands down, gone (%.2f)" % [fists, combat.health_shown])
	Net.share("heat", {pid: 2})
	await _wait(0.5)
	var hot: float = combat.health_shown
	_calm(me)         # (the heat gone; and the chase's forced combat, core/combat.gd _hands_step, ended too)
	await _wait(4.5)
	_verdict(hot >= 0.99 and combat.health_shown == 0.0, "H6 wanted: seen (%.2f); the heat gone, gone (%.2f)" % [hot, combat.health_shown])
	Options.hud_bars = "always"
	await _wait(0.5)
	var always: float = combat.health_shown
	Options.hud_bars = "off"
	combat.health[pid] = full * 0.5
	await _wait(0.5)
	var off_bar: bool = combat._health_bar == null and main.vitals.find_child("HealthBar", true, false) == null
	Options.hud_bars = "auto"
	await _wait(0.5)
	var back: bool = combat._health_bar != null and combat.health_shown >= 0.99
	_verdict(always >= 0.99 and off_bar and back,
		"H7 Always: seen full and calm (%.2f); Off: no bar though hurt (%s); Auto again: back and seen hurt (%s)" % [always, off_bar, back])
	combat.health[pid] = full


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.2)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		return null
	await _enter(car)
	return car if me.vehicle == car else null


func _enter(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)


func _leave() -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me._use()
	await _wait(1.0)


func _driving() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.0)
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "a sedan could be spawned and got into")
		return
	var full: float = float(car.full_health)
	await get_tree().process_frame
	await get_tree().process_frame
	var at_first: float = hud.bar_shown
	me.auto_drive = Vector3(0.6, 0, 0)
	await _wait(2.0)
	me.auto_drive = Vector3(0, 0, 0)
	_verdict(hud.panel != null and at_first == 0.0 and hud.bar_shown == 0.0 and not hud._health_row.visible,
		"V1 a whole sedan: the bar hidden getting in (%.2f) and driving (%.2f)" % [at_first, hud.bar_shown])
	car.health = full * 0.7
	await _wait(0.5)
	var hit: float = hud.bar_shown
	await _wait(6.0)
	_verdict(hit >= 0.99 and hud.bar_shown >= 0.99 and hud._health_row.visible,
		"V2 a hit (to 70%%): seen (%.2f), and still seen 6 s on (%.2f)" % [hit, hud.bar_shown])
	car.health = full
	await _wait(3.0)
	var lingering: float = hud.bar_shown
	await _wait(3.5)
	_verdict(lingering >= 0.99 and hud.bar_shown == 0.0,
		"V3 mended whole: still seen at 3 s (%.2f), gone after the 5 s linger (%.2f)" % [lingering, hud.bar_shown])
	await _leave()
	car.health = full * 0.5
	await _wait(0.5)
	await _enter(car)
	var inside: bool = me.vehicle == car
	await get_tree().process_frame
	await get_tree().process_frame
	_verdict(inside and hud.bar_shown > 0.0 and hud.bar_wanted,
		"V4 into a damaged car (50%%): the bar is seen at once (in %s, shown %.2f)" % [inside, hud.bar_shown])
	Options.hud_bars = "off"
	await _wait(1.0)
	var off_shown: float = hud.bar_shown
	var off_row: bool = hud._health_row.visible
	car.health = full
	Options.hud_bars = "always"
	await _wait(6.5)
	_verdict(off_shown == 0.0 and not off_row and hud.bar_shown >= 0.99,
		"V5 Off: hidden on a damaged car (%.2f, row %s); Always: seen on a whole one 6.5 s on (%.2f)" % [off_shown, off_row, hud.bar_shown])
	await _leave()
