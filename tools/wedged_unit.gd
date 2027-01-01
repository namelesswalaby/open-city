extends Node
## Check: a police car beside a wall, with its quarry on that side and behind, gets clear of it and goes on (mods/base/scripts/police.gd
## _against). It used to turn on into the wall, back and forth in one place: in `wanted` a unit now and then never came (Windows 859).
## W1 the street corner where it was seen, (-32, -37) in the old town, black SPI car, the player at the start place: in two
##    headings it is CLEAR_M from there within CLEAR_S, and its crew get out by the player within 12 s;
## W2 on a pad in the air, the corner of a block against its left side, then its right: the same, CLEAR_M within CLEAR_S.
##     godot --headless --path . tools/wedged_unit.tscn -- --host --map=base:city
## Ends with WEDGED_UNIT: PASS or FAIL. Made fault: --unit-break=wedged (as before).

const CLEAR_M := 4.0
const CLEAR_S := 4.0
const CORNER := Vector3(-32.2, 0.0, -37.3)

var main: Node
var cops: Node
var me: Node3D
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("WEDGED_UNIT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(3.0)
	var home: Vector3 = me.global_position
	for yaw in [-68.5, -50.0]:
		var got := await _drive(main.ground(CORNER) + Vector3.UP * 0.8, yaw, home, true)
		_say(got[0] <= CLEAR_S and got[1] <= 12.0, "W1 at the street corner, heading %.0f: %.0f m clear of it after %.1f s (within %.0f), its crew out by the player after %.1f s" % [yaw, CLEAR_M, got[0], CLEAR_S, got[1]])
	var pad := home + Vector3(0, 60, 0)
	_block(pad - Vector3.UP * 0.5, Vector3(120, 1, 120))
	for side in [1.0, -1.0]:
		var wall := _block(pad + Vector3(side * 3.02, 1.5, -1.0), Vector3(4, 3, 4))      # (its front corner by the car's doors)
		var got := await _drive(pad + Vector3.UP * 0.8, 0.0, pad + Vector3(side * 30.0, 1.0, -5.0), false)
		_say(got[0] <= CLEAR_S, "W2 on the pad, a block's corner against its %s side: %.0f m clear of it after %.1f s (within %.0f)" % ["left" if side > 0.0 else "right", CLEAR_M, got[0], CLEAR_S])
		wall.queue_free()
	print("WEDGED_UNIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _block(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at
	return body


## A unit put down there, its quarry held at `to`. Returns [seconds until it was CLEAR_M away, seconds until its crew got out].
func _drive(at: Vector3, yaw: float, to: Vector3, to_the_end: bool) -> Array:
	cops.units.clear()
	var v: Node3D = main.spawn_entity({"id": "base:spi_car", "xform": Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), at), "transient": true})
	v.autopilot = true
	var u := {"node": v, "target": 1, "row": cops.row_of(5), "crew_in": 4, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false}
	cops.units.append(u)
	var clear := INF
	var out := INF
	var t := 0.0
	while t < 14.0 and (clear == INF or (to_the_end and out == INF)):
		cops.heat[1] = float(cops.response["level_at"][4]) + 0.5
		cops._last_crime[1] = cops._now()
		cops._last_unit[1] = cops._now()      # (no other is sent)
		main.combat.heal(1)
		me.global_position = to
		if not to_the_end:
			u["path"] = PackedVector3Array()      # (straight for them: the routes are down on the streets)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if clear == INF and Vector2(v.global_position.x - at.x, v.global_position.z - at.z).length() > CLEAR_M:
			clear = t
		if out == INF and int(u["crew_in"]) < 4 and not v.wrecked and v.global_position.distance_to(to) < float(cops.response["dismount_at"]) + 2.0:      # (there, not put out of a wreck on the way)
			out = t
	for o in u["crew"]:
		if is_instance_valid(o):
			o.queue_free()
	cops.units.clear()
	v.queue_free()
	await _wait(0.5)
	return [clear, out]
