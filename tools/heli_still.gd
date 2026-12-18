extends Node
## Check (item 356; walaby, 2026-12-09, playing 0.514: "when the helicopter is grounded, the ui
## containing the stats vibrates"). The helicopter is parked on the runway with its engine on and
## the rotor at full revs, the throttle let go, and watched for 5 s:
##   S1 rect    the flying instruments' panel keeps one size and one place (within 0.5 px)
##   S2 climb   the shown climb reads "0.0" the whole time, never "+0.0" or "-0.0" or more
##   S3 speed   the shown airspeed reads 0
##   S4 body    how much the body itself moves on its skids (fails over 2 cm, or over 0.05 m/s)
##     -- --host --helistill --port=24651          (no window needed)
##     ... --helistill-break                        the readout as before item 356: must FAIL
## Ends HELISTILL: PASS or HELISTILL: FAIL (n).

const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	# This check reads the readout's numbers in metric (item 601 made the default US units).
	if main.get("flight_view") != null:
		main.flight_view.conf.merge({"units": "m/s", "height_units": "m", "climb_units": "m/s"}, true)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:
		me.make_view()
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	if "--helistill-break" in OS.get_cmdline_user_args():
		main.flight_view.unsteady = true
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(3.0)
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", "base:helicopter", Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	craft = main.find_entity("base:helicopter", where, 6.0)
	if craft != null:
		me.pending_vehicle = craft
		craft.rpc_id(1, "request_enter")
		await _wait(1.0)
	if craft == null or me.vehicle != craft:
		_check("a helicopter is spawned and the player is at its controls", false)
		_end()
		return
	if main.flight_view.unsteady:
		craft.settle_parked = false
	var p0: Vector3 = craft.global_position
	await _wait(2.0)
	print("HELISTILL body before the engine: moved %s in 2 s, v %s, w %s, engine %s, brake %.1f, throttle %.2f, basis.y %s" % [str(craft.global_position - p0), str(craft.linear_velocity), str(craft.angular_velocity), str(craft.engine_on), craft.brake, craft.in_throttle, str(craft.global_basis.y)])
	if not bool(craft.engine_on):
		_key(KEY_N, true)
		await _wait(0.05)
		_key(KEY_N, false)
	var t := 0.0
	while float(craft.rotor_spin) < 0.99 and t < 15.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(1.0)
	var fv = main.flight_view
	var r0: Rect2 = fv.panel_rect()
	var moved := 0.0
	var sizes := {}
	var climbs := {}
	var speeds := {}
	var lo: Vector3 = craft.global_position
	var hi: Vector3 = lo
	var most_v := 0.0
	t = 0.0
	while t < 5.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		var r: Rect2 = fv.panel_rect()
		moved = maxf(moved, maxf((r.position - r0.position).length(), (r.size - r0.size).length()))
		sizes["%.1fx%.1f" % [r.size.x, r.size.y]] = true
		var words: String = fv.line
		climbs[words.get_slice("Climb ", 1).get_slice(" m/s", 0).strip_edges()] = true
		speeds[words.get_slice("Airspeed ", 1).strip_edges().get_slice(" ", 0)] = true
		var p: Vector3 = craft.global_position
		lo = Vector3(minf(lo.x, p.x), minf(lo.y, p.y), minf(lo.z, p.z))
		hi = Vector3(maxf(hi.x, p.x), maxf(hi.y, p.y), maxf(hi.z, p.z))
		most_v = maxf(most_v, craft.linear_velocity.length())
	_check("S0 the readout is up, engine on, rotor at %.0f%%: %s" % [float(craft.rotor_spin) * 100.0, fv.line], fv.showing and bool(craft.engine_on))
	_check("S1 the panel kept one size and place: it moved up to %.2f px, sizes seen %s" % [moved, str(sizes.keys())], moved <= 0.5)
	_check("S2 the shown climb stayed 0.0: seen %s" % str(climbs.keys()), climbs.size() == 1 and climbs.has("0.0"))
	_check("S3 the shown airspeed stayed 0: seen %s" % str(speeds.keys()), speeds.size() == 1 and speeds.has("0"))
	var spread := (hi - lo).length()
	print("HELISTILL body: spread x %.3f y %.3f z %.3f m; now v %s, w %s, sleeping %s, contacts %d" % [hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, str(craft.linear_velocity), str(craft.angular_velocity), str(craft.sleeping), craft.get_contact_count()])
	_check("S4 the body on its skids moved %.3f m at most, top speed %.3f m/s" % [spread, most_v], spread <= 0.02 and most_v <= 0.05)
	_end()


func _end() -> void:
	print("HELISTILL: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("HELISTILL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _key(code: Key, down: bool) -> void:
	var k := InputEventKey.new()
	k.physical_keycode = code
	k.keycode = code
	k.pressed = down
	Input.parse_input_event(k)
