extends Node
## Development tool: what a fall, the water and a car's burst do to a player, measured
## against the bar (the best PS2-era crime sandbox: a long fall hurts or kills, deep water
## saves you from a high one up to a point, drowning takes about a minute, a car's burst
## kills close by and still hurts at 10 m).
##     -- --host --harm        (needs no window; about two minutes of the game's time)
## Drops the host's own player 3, 10, 20 and 33 m onto a floor of its own, 3, 10, 20, 33
## and 75 m into the map's deep sea and 20 m into water about a metre deep; swims a minute
## on the surface; holds it under until it drowns; stands it 10 m and then 3 m from a car
## that bursts. Prints one HARM line per check, a table of what each did, and ends with
## HARM: PASS or FAIL. Rules: base:fall_harm (water_takes, water_deep), base:vehicle_fire
## (blast.people); movement/on_foot.json fall and swim.

const Movement := preload("res://core/movement.gd")
const AT := Vector3(0, 0, 0)       # the floor of its own, high over the map
const FLOOR := 300.0

var main: Node
var combat: Node
var city: Node
var me: Node3D
var failed := 0
var level := 0.0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	level = float(city.water_level)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding", "base:respawn_on_click"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:health_regen", 0.0)
	Rules.set_value("base:respawn_time", 3.0)      # (seconds of the clock: long enough to see the death before the player is back)
	var full: float = combat.max_health()
	var table: Array = []

	# Deep water: the nearest at least 6 m deep (the sea, a river, a pit), looking out sixteen
	# ways from the middle; then the nearest water of the same level 0.8 to 1.15 m deep.
	var deep := Vector3.ZERO
	var out_dir := Vector3.ZERO
	for ring in range(1, 600):
		for way in 16:
			var d := Vector3(sin(way * PI / 8.0), 0.0, cos(way * PI / 8.0))
			var p := d * ring * 12.0
			if out_dir == Vector3.ZERO and _depth(p) > 6.0 and _depth(p + Vector3(3, 0, 0)) > 6.0 and _depth(p - Vector3(3, 0, 0)) > 6.0 and _depth(p + Vector3(0, 0, 3)) > 6.0 and _depth(p - Vector3(0, 0, 3)) > 6.0:
				deep = p
				out_dir = d
		if out_dir != Vector3.ZERO:
			break
	level = float(city.water_at(deep.x, deep.z))
	var shallow := Vector3.ZERO
	for ring in range(1, 400):
		for way in 32:
			var p: Vector3 = deep + Vector3(sin(way * PI / 16.0), 0.0, cos(way * PI / 16.0)) * ring * 1.5
			if shallow == Vector3.ZERO and absf(float(city.water_at(p.x, p.z)) - level) < 0.01 and _depth(p) > 0.8 and _depth(p) < 1.15:
				shallow = p
		if shallow != Vector3.ZERO:
			break
	_say(out_dir != Vector3.ZERO and shallow != Vector3.ZERO, "deep water found %.0f m from the middle (%.1f m deep), shallow water %.0f m from it (%.2f m deep)" % [
		deep.length(), _depth(deep), deep.distance_to(shallow), _depth(shallow)])
	if out_dir == Vector3.ZERO or shallow == Vector3.ZERO:
		print("HARM: FAIL (no water)")
		get_tree().quit()
		return

	# --- into water ---
	var wet: Dictionary = {}
	for h in [3.0, 10.0, 20.0, 33.0]:
		wet[h] = await _drop(Vector3(deep.x, level, deep.z), h)
		table.append("deep water, %2.0f m: harm %3.0f (met at %.1f m/s, water took %.1f)" % [h, wet[h]["harm"], wet[h]["speed"], wet[h]["water"]])
	var puddle: Dictionary = await _drop(Vector3(shallow.x, city.height(shallow.x, shallow.z), shallow.z), 20.0)
	table.append("water %.2f m deep, 20 m: harm %3.0f (water took %.1f)" % [_depth(shallow), puddle["harm"], puddle["water"]])

	# --- onto the ground (a floor of its own) ---
	_floor()
	await _wait(0.3)
	var dry: Dictionary = {}
	for h in [3.0, 10.0, 20.0]:
		dry[h] = await _drop(_on(Vector3(0, 0, 40), 0.0), h)
		table.append("ground, %2.0f m: harm %3.0f (met at %.1f m/s)" % [h, dry[h]["harm"], dry[h]["speed"]])

	# --- a car's burst: 10 m off, then (it kills) 3 m off ---
	var far: Dictionary = await _burst_at(10.0)
	table.append("a car's burst 10 m off: harm %3.0f" % far["harm"])

	_say(wet[3.0]["harm"] == 0.0 and wet[10.0]["harm"] == 0.0 and wet[20.0]["harm"] == 0.0,
		"into deep water from 3, 10 and 20 m: unhurt (harm %.0f, %.0f, %.0f)" % [wet[3.0]["harm"], wet[10.0]["harm"], wet[20.0]["harm"]])
	_say(wet[33.0]["harm"] > 0.0 and wet[33.0]["harm"] < 30.0 and not wet[33.0]["dead"],
		"into deep water from 33 m (the quarry's Leap): it stings, %.0f of %.0f, and the player lives (water took %.1f m/s off %.1f)" % [wet[33.0]["harm"], full, wet[33.0]["water"], wet[33.0]["speed"] + wet[33.0]["water"]])
	_say(puddle["harm"] > dry[20.0]["harm"] * 0.25 and puddle["harm"] < dry[20.0]["harm"] and puddle["water"] > 0.0 and puddle["water"] < float(Mods.rules["base:fall_harm"].get("water_takes", 15.0)),
		"into water a metre deep from 20 m: barely softened, harm %.0f against %.0f on the ground (water took %.1f m/s)" % [puddle["harm"], dry[20.0]["harm"], puddle["water"]])
	_say(dry[3.0]["harm"] == 0.0 and dry[10.0]["harm"] > 10.0 and dry[10.0]["harm"] < 60.0 and dry[20.0]["harm"] > 50.0 and not dry[20.0]["dead"] and dry[20.0]["harm"] > dry[10.0]["harm"],
		"onto the ground: 3 m unhurt (%.0f), 10 m hurt (%.0f), 20 m badly hurt and alive (%.0f)" % [dry[3.0]["harm"], dry[10.0]["harm"], dry[20.0]["harm"]])
	_say(far["harm"] > 10.0 and not far["dead"],
		"a car bursting 10 m off hurts and does not kill: harm %.0f of %.0f" % [far["harm"], full])

	# --- a minute's swim on the surface: nothing lost ---
	await _put(Vector3(deep.x, level - float(Movement.conf()["swim"]["float"]), deep.z), -out_dir)
	combat.heal(me.peer_id)
	await _wait(1.0)
	Input.action_press("move_fwd")
	var swum := 0.0
	var start: Vector3 = me.global_position
	var low_breath := 1.0
	var was_dry := false
	while swum < 60.0:
		await get_tree().physics_frame
		swum += get_physics_process_delta_time()
		low_breath = minf(low_breath, me.breath)
		var ahead: Vector3 = me.global_position - me.global_basis.z * 4.0
		if _depth(ahead) < 3.0 or absf(float(city.water_at(ahead.x, ahead.z)) - level) > 0.01:
			me.rotation.y += PI * 0.75          # the bank ahead: turn back out into the deep

		if me.stance != "swim":
			was_dry = true
			break
	Input.action_release("move_fwd")
	_say(not was_dry and combat.health_of(me.peer_id) == full and low_breath > 0.99,
		"a minute's swim on the surface: %.0f m, health %.0f of %.0f, breath never under %.2f" % [Vector2(me.global_position.x - start.x, me.global_position.z - start.z).length(), combat.health_of(me.peer_id), full, low_breath])
	table.append("a minute's swim: harm %.0f" % (full - combat.health_of(me.peer_id)))

	# --- held under until drowned ---
	await _put(Vector3(deep.x, level - float(Movement.conf()["swim"]["float"]), deep.z), out_dir)
	combat.heal(me.peer_id)
	await _wait(3.5)              # breath back to full
	Input.action_press("crouch")
	var under := 0.0
	var first_harm := -1.0
	while under < 120.0 and not combat.is_dead(me.peer_id):
		await get_tree().physics_frame
		under += get_physics_process_delta_time()
		if first_harm < 0.0 and combat.health_of(me.peer_id) < full:
			first_harm = under
	Input.action_release("crouch")
	_say(combat.is_dead(me.peer_id) and under > 45.0 and under < 75.0 and first_harm > 35.0,
		"held under, the breath lasts %.0f s and the player drowns after %.0f s (about a minute)" % [first_harm, under])
	table.append("held under: breath out after %.0f s, drowned after %.0f s" % [first_harm, under])
	await _alive()

	# --- the killing falls and the close burst ---
	var leap: Dictionary = await _drop(Vector3(deep.x, level, deep.z), 75.0)
	table.append("deep water, 75 m: harm %3.0f (met at %.1f m/s, water took %.1f)" % [leap["harm"], leap["speed"] + leap["water"], leap["water"]])
	_say(leap["dead"], "into deep water from 75 m: dead (harm %.0f): water saves you only up to a point" % leap["harm"])
	await _alive()
	var high: Dictionary = await _drop(_on(Vector3(0, 0, 40), 0.0), 33.0)
	table.append("ground, 33 m: harm %3.0f (met at %.1f m/s)" % [high["harm"], high["speed"]])
	_say(high["dead"], "onto the ground from 33 m: dead (harm %.0f)" % high["harm"])
	await _alive()
	var near: Dictionary = await _burst_at(3.0)
	table.append("a car's burst 3 m off: harm %3.0f" % near["harm"])
	_say(near["dead"], "a car bursting 3 m off kills (harm %.0f)" % near["harm"])

	print("HARM table (health %.0f):" % full)
	for line in table:
		print("HARM   ", line)
	print("HARM: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Let the player fall `h` metres onto (or into) what is at `under`, from standing still.
## Returns {harm, speed (what the host took it at, after the water), water, dead}.
func _drop(under: Vector3, h: float) -> Dictionary:
	await _put(under + Vector3.UP * (h + 0.05), Vector3.FORWARD)
	combat.heal(me.peer_id)
	await get_tree().physics_frame
	var full: float = combat.health_of(me.peer_id)
	var taken: int = combat.falls["taken"]
	combat.falls["water"] = 0.0
	me.velocity = Vector3.ZERO
	# Down, and then settled: on the floor, or afloat, for a second.
	var t := 0.0
	var still := 0.0
	while t < 12.0 and still < 1.0 and not combat.is_dead(me.peer_id):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var settled: bool = (me.is_on_floor() or me.stance == "swim" or me.stance == "dive") and absf(me.velocity.y) < 1.5 and t > 0.3
		still = still + get_physics_process_delta_time() if settled else 0.0
	await _wait(0.6)            # (the host's harm comes through)
	return {"harm": full - combat.health_of(me.peer_id), "speed": float(combat.falls["speed"]) if combat.falls["taken"] > taken else 0.0,
		"water": float(combat.falls["water"]), "dead": combat.is_dead(me.peer_id)}


## A sedan on the floor of its own, the player standing `gap` m from its middle, and it bursts.
func _burst_at(gap: float) -> Dictionary:
	await _put(_on(Vector3(gap, 0, 0), 0.05), Vector3.LEFT)
	combat.heal(me.peer_id)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(Vector3.ZERO, 0.6)), "transient": true})
	await _wait(1.2)
	me.global_position = _on(Vector3(gap, 0, 0), 0.05)
	me.velocity = Vector3.ZERO
	await _wait(0.3)
	var full: float = combat.health_of(me.peer_id)
	var bursts: int = combat.blasts["count"]
	car.hurt(car.health + 1.0, 0, {})
	var t := 0.0
	while is_instance_valid(car) and int(combat.blasts["count"]) == bursts and t < 15.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	await _wait(0.8)
	var out := {"harm": full - combat.health_of(me.peer_id), "dead": combat.is_dead(me.peer_id)}
	if is_instance_valid(car):
		car.queue_free()
	return out


## How deep the water stands over the ground here (under 0: dry land).
func _depth(p: Vector3) -> float:
	return float(city.water_at(p.x, p.z)) - float(city.height(p.x, p.z))


func _alive() -> void:
	var peer: int = me.peer_id
	var t := 0.0
	while (combat.is_dead(peer) or combat._dead.has(peer) or not combat.health.has(peer) or main.local_player() == null) and t < 60.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(0.5)
	me = main.local_player()
	print("HARM   (back: dead %s, waiting %s, health %s, after %.1f s)" % [combat.is_dead(peer), combat._dead.has(peer), combat.health.get(peer, "none"), t])


func _floor() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)


## A point on the floor of its own: over `v`, `up` metres above it.
func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while (at.y < FLOOR - 50.0 and not city.ground_ready(at)) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	for i in 3:              # held still a moment, so the host's fall watch starts from here
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("HARM ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
