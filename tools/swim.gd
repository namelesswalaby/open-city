extends Node
## Development tool: swimming, tried in the map's own sea.
##     -- --host --swim        (needs no window)
## Finds deep water by walking outwards from the middle of the map, drops the host's own
## player in, and tries: floating, swimming and swimming fast, diving and coming up,
## breath, drowning (the host takes the health, and refuses when it should), the rule
## switched off, swimming ashore and wading out, and climbing out onto a jetty.
## Prints one SWIM line per check and ends with SWIM: PASS or FAIL.

const Movement := preload("res://core/movement.gd")

var main: Node
var me: Node3D
var city: Node
var failed := 0
var level := 0.0
var _stances: Array = []
var _drownings: Array = []
var _under_seen: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	level = float(city.water_level)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("player_stance", func(info): _stances.append(str(info["stance"])))
	Hooks.on("player_drowning", func(info): _drownings.append(info))
	Hooks.on("view_under_water", func(info): _under_seen.append(bool(info["under"])))
	var s: Dictionary = Movement.conf()["swim"]
	var combat: Node = main.combat
	var pace := float(Rules.get_value("base:player_speed", 1.0))

	# Where the sea is: the nearest water at least 4 m deep, looking out eight ways from the middle.
	var deep := Vector3.ZERO
	var out_dir := Vector3.ZERO
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if out_dir == Vector3.ZERO and city.height(p.x, p.z) < level - 4.0:
				deep = p
				out_dir = d
		if out_dir != Vector3.ZERO:
			break
	_say(out_dir != Vector3.ZERO, "deep water found %.0f m from the middle of the map (the bottom there is %.1f m under the surface)" % [deep.length(), level - city.height(deep.x, deep.z)])
	if out_dir == Vector3.ZERO:
		print("SWIM: FAIL (no water)")
		get_tree().quit()
		return

	# 1. Dropped in from a metre and a half up: under, then up, and floating.
	await _put(Vector3(deep.x, level + 1.5, deep.z), out_dir)
	var deepest := 0.0
	for i in 200:
		await get_tree().physics_frame
		deepest = maxf(deepest, me.water_depth())
	var lie: float = me.body_mesh.rotation.x
	_say(me.stance == "swim" and absf(me.water_depth() - float(s["float"])) < 0.08 and absf(me.velocity.y) < 0.1 and me.swims == 1 and deepest > float(s["float"]) + 0.2
			and (me.figure == null or me.figure.pose == "swim") and absf(lie + float(s["tilt"])) < 0.05,
		"dropped in from 1.5 m: went %.2f m under, came up, and floats with the feet %.2f m under the surface (float %.2f), stance '%s', pose '%s', body lying %.2f rad forward, splashes %d" % [
			deepest, me.water_depth(), s["float"], me.stance, me.figure.pose if me.figure else "?", -lie, me.swims])

	# 2. Swimming, and swimming fast.
	var from: Vector3 = me.global_position
	Input.action_press("move_fwd")
	await _wait(3.0)
	var cruise := Vector2(me.velocity.x, me.velocity.z).length()
	var went := Vector2(me.global_position.x - from.x, me.global_position.z - from.z)
	Input.action_press("sprint")
	await _wait(2.0)
	var fast := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("sprint")
	Input.action_release("move_fwd")
	_say(absf(cruise - float(s["speed"]) * pace) < 0.15 and absf(fast - float(s["fast"]) * pace) < 0.2 and went.length() > float(s["speed"]) * pace * 3.0 * 0.85
			and went.normalized().dot(Vector2(out_dir.x, out_dir.z)) > 0.99 and me.stance == "swim" and absf(me.water_depth() - float(s["float"])) < 0.1,
		"swims the way it faces at %.2f m/s (set %.2f), %.2f with the run key (set %.2f); %.1f m in three seconds, still on the surface" % [cruise, float(s["speed"]) * pace, fast, float(s["fast"]) * pace, went.length()])
	await _wait(1.5)

	# 3. Diving, breath, and coming back up: left alone, and with the jump key.
	Input.action_press("crouch")
	await _wait(1.5)
	var dived: float = me.water_depth()
	var stance_down: String = me.stance
	var breath_down: float = me.breath
	var pose_down: String = me.figure.pose if me.figure else "?"
	Input.action_release("crouch")
	var began := Time.get_ticks_msec()
	await _until(func(): return me.stance == "swim", 15.0)
	var drifted := (Time.get_ticks_msec() - began) / 1000.0
	await _wait(float(s["breath_back"]) + 0.5)
	var breath_back: float = me.breath
	Input.action_press("crouch")
	await _wait(1.5)
	Input.action_release("crouch")
	Input.action_press("jump")
	began = Time.get_ticks_msec()
	await _until(func(): return me.stance == "swim", 15.0)
	var rose := (Time.get_ticks_msec() - began) / 1000.0
	Input.action_release("jump")
	_say(dived > float(s["float"]) + 1.5 and stance_down == "dive" and pose_down == "dive" and breath_down < 1.0 - 0.5 / float(s["breath"]) and breath_down > 1.0 - 2.0 / float(s["breath"]) and me.stance == "swim" and drifted > rose * 1.5
			and rose < 2.5 and breath_back > 0.999,
		"C dives: %.2f m down in a second and a half, stance '%s', breath %.3f; left alone it drifts up in %.1f s, with Space in %.1f s; at the surface the breath comes back (%.3f)" % [
			dived, stance_down, breath_down, drifted, rose, breath_back])
	await _wait(1.0)

	# 4. Drowning: with a one-second breath, held under. The host takes the health.
	var real_breath: float = s["breath"]
	s["breath"] = 1.0
	var health_before: float = combat.health_of(me.peer_id)
	var taken_before: int = combat.drowned["taken"]
	var refused_before: int = combat.drowned["refused"]
	var felt_before: int = main.hurt_view.stats["felt"]
	Input.action_press("crouch")
	await _wait(4.5)
	var view_under: bool = main.water_view.under
	var muffled: bool = main.water_view._muffle >= 0 and AudioServer.is_bus_effect_enabled(0, main.water_view._muffle)
	var bar: float = main.water_view.breath
	Input.action_release("crouch")
	Input.action_press("jump")
	await _until(func(): return me.stance == "swim", 15.0)
	Input.action_release("jump")
	var taken: int = combat.drowned["taken"] - taken_before
	var health_up: float = combat.health_of(me.peer_id)
	await _wait(1.5)
	var health_later: float = combat.health_of(me.peer_id)
	s["breath"] = real_breath
	_say(taken >= 5 and taken <= 14 and is_equal_approx(health_before - health_up, taken * float(s["drown"]) * 0.5) and combat.drowned["refused"] == refused_before and _drownings.size() == taken
			and health_later == health_up and view_under and muffled and bar < 0.01 and main.hurt_view.stats["felt"] - felt_before >= taken
			and not main.water_view.under and not AudioServer.is_bus_effect_enabled(0, main.water_view._muffle),
		"out of breath under water the host takes health: %d times in 4.5 s, %.0f to %.0f (%.0f a second), each one felt (%d); none once back up (%.0f); under there the view was washed (%s), the sound muffled (%s) and the bar empty (%.2f), and all three were back to normal on top" % [
			taken, health_before, health_up, s["drown"], main.hurt_view.stats["felt"] - felt_before, health_later, view_under, muffled, bar])
	combat.heal(me.peer_id)

	# 5. The host refuses drowning harm from someone who is not under water, and too often.
	refused_before = combat.drowned["refused"]
	health_before = combat.health_of(me.peer_id)
	combat.request_drown.rpc_id(1)
	await _wait(0.3)
	_say(combat.drowned["refused"] == refused_before + 1 and combat.health_of(me.peer_id) == health_before,
		"asked for from the surface, drowning harm is refused (refused %d, health %.0f)" % [combat.drowned["refused"] - refused_before, combat.health_of(me.peer_id)])

	# 6. The rule off: you sink, walk on the bottom, and keep your breath. On again: up you come.
	Rules.set_value("base:swimming", 0)
	await _until(func(): return me.is_on_floor(), 10.0)
	await _wait(0.5)
	var sunk: float = me.water_depth()
	var stance_sunk: String = me.stance
	Input.action_press("move_fwd")
	await _wait(1.5)
	var bottom_speed := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("move_fwd")
	var breath_sunk: float = me.breath
	Rules.set_value("base:swimming", 1)
	Input.action_press("jump")
	await _until(func(): return me.stance == "swim", 15.0)
	Input.action_release("jump")
	_say(sunk > 3.5 and stance_sunk == "" and breath_sunk > 0.999 and bottom_speed > 1.0 and bottom_speed < float(Movement.conf()["walk"]) * pace * float(s["wade"]) + 0.2 and me.stance == "swim",
		"with the rule off the player sinks (%.1f m down), stands on the bottom (stance '%s'), walks there at %.2f m/s (wading speed %.2f) and loses no breath (%.2f); switched back on, comes up and swims" % [
			sunk, stance_sunk, bottom_speed, float(Movement.conf()["walk"]) * pace * float(s["wade"]), breath_sunk])
	await _wait(float(s["breath_back"]) + 0.5)

	# 7. Ashore: swim back the way we came until the feet find the bottom, wade, and walk out dry.
	await _put(Vector3(deep.x, level - float(s["float"]), deep.z), -out_dir)
	await _wait(1.0)
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _until(func(): return me.stance == "" and me.is_on_floor(), 120.0)
	Input.action_release("sprint")
	var stood_at: float = me.water_depth()
	var ratios: Array = []
	var waded := 0.0
	while me.water_depth() > -0.2 and waded < 60.0:
		await get_tree().physics_frame
		waded += 1.0 / 60.0
		var d: float = me.water_depth()
		if d > 0.4 and d < float(s["deep"]) - 0.2 and me.is_on_floor():
			var expect: float = float(Movement.conf()["walk"]) * pace * lerpf(1.0, float(s["wade"]), clampf((d - 0.3) / (float(s["deep"]) - 0.3), 0.0, 1.0))
			ratios.append(Vector3(me.velocity.x, 0.0, me.velocity.z).length() / expect)
	await _wait(0.5)
	var dry_speed := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("move_fwd")
	ratios.sort()
	var middle: float = ratios[ratios.size() / 2] if not ratios.is_empty() else 0.0
	_say(stood_at < float(s["deep"]) and stood_at > float(s["deep"]) - 0.4 and me.water_depth() < 0.0 and me.stance == "" and middle > 0.9 and middle < 1.05 and absf(dry_speed - float(Movement.conf()["walk"]) * pace) < 0.4,
		"swimming ashore, the feet find the bottom with the water %.2f m deep (deep is %.2f) and the player stands; wading is slowed as set (%d readings, %.2f of what is expected in the middle); out of the water it walks at %.2f m/s, %.1f m above the surface" % [
			stood_at, s["deep"], ratios.size(), middle, dry_speed, -me.water_depth()])

	# 8. Out onto a jetty: Space at one 0.8 m above the surface climbs out; one 1.6 m above cannot be reached.
	var side := Vector3(-out_dir.z, 0.0, out_dir.x)
	_box(deep + out_dir * 2.6 + Vector3.UP * (level + 0.8 - 1.5), Vector3(4.0, 3.0, 4.0))
	_box(deep + side * 30.0 + out_dir * 2.6 + Vector3.UP * (level + 1.6 - 1.5), Vector3(4.0, 3.0, 4.0))
	await _put(Vector3(deep.x, level - float(s["float"]), deep.z) + side * 30.0, out_dir)
	await _wait(1.5)
	var high: Dictionary = me.find_ledge()
	await _put(Vector3(deep.x, level - float(s["float"]), deep.z), out_dir)
	await _wait(1.5)
	var jetty: Dictionary = me.find_ledge()
	Input.action_press("jump")
	await get_tree().physics_frame
	await get_tree().physics_frame
	await get_tree().physics_frame
	var stance_out: String = me.stance
	Input.action_release("jump")
	await _until(func(): return me.stance == "" and me.is_on_floor(), 5.0)
	await _wait(0.5)
	_say(high.is_empty() and not jetty.is_empty() and stance_out == "climb" and me.stance == "" and me.is_on_floor() and absf(me.global_position.y - (level + 0.8)) < 0.1 and me.breath > 0.999,
		"from the water, Space at a jetty 0.8 m above the surface climbs out (found %.2f m above the feet, stance '%s', now standing %.2f m above the water); one 1.6 m above is out of reach (found %s)" % [
			jetty.get("height", -1.0), stance_out, me.global_position.y - level, high])

	# 9. All of it was announced.
	_say(_stances.has("swim") and _stances.has("dive") and _stances.has("climb") and _stances.has("") and me.swims >= 3 and _under_seen.has(true) and _under_seen.has(false),
		"every change was announced: stances seen %s, into the water %d times, the view under water %d times" % [_unique(_stances), me.swims, _under_seen.count(true)])

	print("SWIM: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


func _unique(list: Array) -> Array:
	var out: Array = []
	for item in list:
		if not out.has(item):
			out.append(item)
	return out


## Put the player at a point, facing a way, and hold them there until the ground around is built.
func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = center


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("SWIM ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
