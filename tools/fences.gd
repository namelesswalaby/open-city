extends Node
## Development tool: wooden fences that break (core/street_piece.gd, core/city.gd break_thing).
##     -- --host --fences
## Goes to the nearest block with a wooden fence ("base:fence", whose file says "breaks")
## and checks that each length of it has a body of its own; that pistol shots break one
## only when its health is spent, and then it is gone (drawn, solid, in what everyone is
## told, the hook heard); that blows break another at the count its health says; that a
## blast breaks one near it; that a car driven at one fast enough goes through and keeps
## most of its speed, and one that only nudges another does not break it; and that a
## block built again leaves the broken ones out. Ends with FENCES: PASS or FAIL.

const KIND := "base:fence"
const PISTOL := "base:pistol"

var main: Node
var city: Node
var me: Node3D
var failed := 0
var spec: Dictionary = {}
var _watched: Node3D            # the car being driven at a fence, and where it was knocked (vehicle_crashed)
var _knocked := ""
var _fence_at := Vector3.ZERO
var _way := Vector3.ZERO


func run(m: Node) -> void:
	main = m
	city = m.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Hooks.on("vehicle_crashed", func(info):
		if _watched != null and info.get("vehicle") == _watched:
			_knocked = ", knocked at %.1f m past the fence, touching %s" % [(_watched.global_position - _fence_at).dot(_way), _touching(_watched)])
	spec = Mods.data("street").get(KIND, {}).get("breaks", {})
	_say(not spec.is_empty() and float(spec.get("health", 0.0)) > 0.0 and float(spec.get("rammed", 0.0)) > 0.0,
		"the wooden fence's file says it breaks: %s" % [spec])
	# The nearest block with a run of wooden fence.
	var k := Vector2i.ZERO
	var best := INF
	var count := 0
	for c: Vector2i in city.cells:
		var n := 0
		for t in city.street_things(c):
			if t["id"] == KIND:
				n += 1
		var d: float = Vector2(c).distance_to(Vector2(city.cell_of(me.global_position)))
		if n >= 6 and d < best:
			best = d
			k = c
			count = n
	_say(count >= 6, "a block with wooden fence: %s, %d lengths of it" % [k, count])
	if count < 6:
		_end()
		return
	me.global_position = main.ground(city.origin(k) + Vector3(0, 1.5, 0))
	city.refresh(true)
	var waited := 0.0
	while not city.is_loaded(k) and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.0)
	var root: Node = city.cells[k]["root"]
	var pieces: Dictionary = root.get_meta("street_pieces", {}) if root != null else {}
	var shared_body: Node = root.get_node_or_null("Street") if root != null else null
	var in_shared := 0
	if shared_body != null:
		for cs in shared_body.get_children():
			if cs is CollisionShape3D and cs.shape is BoxShape3D and (cs.shape as BoxShape3D).size.is_equal_approx(Vector3(5.0, 1.1, 0.12)):
				in_shared += 1
	_say(pieces.size() == count and in_shared == 0,
		"each of the %d lengths of fence in %s has a body of its own (%d bodies; %d fence boxes left in the block's shared body; built in %.1f s)" % [count, k, pieces.size(), in_shared, waited])
	if pieces.size() < 6:
		_end()
		return
	var keys: Array = pieces.keys()
	keys.sort_custom(func(x, y): return int(x.get_slice(",", 2)) < int(y.get_slice(",", 2)))      # in the order they stand along a run
	var health := float(spec.get("health", 45.0))

	# --- shots ---
	var a: Node3D = pieces[keys[0]][2]
	var mm: MultiMesh = (pieces[keys[0]][0] as MultiMeshInstance3D).multimesh
	var copy := int(pieces[keys[0]][1])
	var mid_a := _mid(a)
	var face: Vector3 = a.global_basis.z
	var hooks_before := int(Hooks.counts.get("thing_broken", 0))
	if OS.get_cmdline_user_args().has("--fences-trace"):
		print("FENCES trace: copy %d drawn at %s before; the piece at %s" % [copy, mm.get_instance_transform(copy), a.position])
	var shots := 0
	var pistol := float(Mods.data("weapons").get(PISTOL, {}).get("damage", 25.0)) * float(Rules.get_value("base:damage", 1.0))
	var want_shots := ceili(health / pistol)
	var whole_after_one := false
	for i in 8:
		main.combat.shoot(PISTOL, mid_a + face * 4.0, mid_a, 1, [me.get_rid()])
		shots += 1
		await get_tree().physics_frame
		if i == 0:
			whole_after_one = is_instance_valid(a) and not a.is_queued_for_deletion() and not city.broken_things.has(keys[0])
		if city.broken_things.has(keys[0]):
			break
	await _wait(0.3)
	# (The headless renderer keeps no copies' places: every one reads as where it began, so
	# whether it is still drawn can only be told with a window.)
	var headless := DisplayServer.get_name() == "headless"
	var drawn_gone := headless or mm.get_instance_transform(copy).basis.get_scale().length() < 0.001
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var ray := space.intersect_ray(PhysicsRayQueryParameters3D.create(mid_a + face * 4.0, mid_a - face * 0.5, 0xFFFFFFFF, [me.get_rid()]))
	var solid_gone: bool = ray.is_empty() or ray.position.distance_to(mid_a) > 0.3
	var told: bool = (Net.shared.get("broken_things", {}) as Dictionary).has(keys[0])
	_say(whole_after_one == (want_shots > 1) and shots == want_shots and not is_instance_valid(a) and drawn_gone and solid_gone and told and int(Hooks.counts.get("thing_broken", 0)) == hooks_before + 1,
		"pistol shots (%.0f each) break a length of fence of %.0f health at the %d%s shot (wanted %d; whole after one: %s), and then it is gone: not drawn %s, not solid %s, in what everyone is told %s, the hook heard %d time" % [
			pistol, health, shots, _th(shots), want_shots, whole_after_one, "(headless: not read)" if headless else str(drawn_gone), solid_gone, told, int(Hooks.counts.get("thing_broken", 0)) - hooks_before])

	# --- blows ---
	var b: Node3D = pieces[keys[2]][2]      # (an entry is taken out of the block's list when it breaks)
	var blow := 15.0
	var want_blows := ceili(health / (blow * float(Rules.get_value("base:damage", 1.0))))
	var blows := 0
	for i in 10:
		main.combat.damage(b, blow, 1, {"weapon": "base:fists"})
		blows += 1
		await get_tree().physics_frame
		if city.broken_things.has(keys[2]):
			break
	_say(blows == want_blows and city.broken_things.has(keys[2]), "blows of %.0f break another at the %d%s (wanted %d)" % [blow, blows, _th(blows), want_blows])

	# --- a blast ---
	var c: Node3D = pieces[keys[4]][2]
	var mid_c := _mid(c)
	main.combat.explode(mid_c + c.global_basis.z * 1.5, {"radius": 5.0, "damage": 120.0}, 1)
	await _wait(0.3)
	_say(city.broken_things.has(keys[4]), "a blast 1.5 m from a third breaks it")

	# --- cars --- (at lengths with open ground for 12 m both sides, so nothing else stops the car)
	var open: Array = []
	for key: String in keys.slice(6):
		if pieces.has(key) and _clear_side(pieces[key][2]) != 0.0:
			open.append(key)
	_say(open.size() >= 3, "%d lengths of fence have open ground on both sides to drive a car at" % open.size())
	if open.size() < 3:
		_end()
		return
	var fast_key: String = open[open.size() - 1]
	var slow_key: String = open[0]
	var fast := await _drive_at(pieces[fast_key][2], 12.0, 10.0)
	_say(city.broken_things.has(fast_key) and fast["rammed"] >= 1 and fast["through"] and absf(fast["kept"] - (1.0 - float(spec.get("slows", 0.2)))) < 0.08 and fast["damage"] < 1.0,
		"a car at 12 m/s goes through a length of fence (broken %s, rammed %d, through %s, %.0f%% of its speed kept (%.0f%% wanted), %.0f damage to the car%s)" % [
			city.broken_things.has(fast_key), fast["rammed"], fast["through"], fast["kept"] * 100.0, (1.0 - float(spec.get("slows", 0.2))) * 100.0, fast["damage"], fast["stopped_by"]])
	var nudge := float(spec.get("rammed", 4.0)) * 0.5
	var slow := await _drive_at(pieces[slow_key][2], nudge, 0.4)
	_say(not city.broken_things.has(slow_key) and slow["rammed"] == 0 and not slow["through"] and slow["touched"],
		"a car that runs into another at %.1f m/s does not break it (touched %s, broken %s, rammed %d)" % [nudge, slow["touched"], city.broken_things.has(slow_key), slow["rammed"]])

	# --- built again ---
	var broken_here := 0
	for key: String in city.broken_things:
		if key.begins_with("%d,%d," % [k.x, k.y]):
			broken_here += 1
	var again := Node3D.new()
	city._stand_street_things(k, again)
	var again_pieces: Dictionary = again.get_meta("street_pieces", {})
	var left_out := true
	for key: String in city.broken_things:
		if again_pieces.has(key):
			left_out = false
	var again_drawn := 0
	var again_body: Node = again.get_node_or_null("Street")
	if again_body != null and again_body.get_node_or_null("fence") != null:
		again_drawn = (again_body.get_node("fence") as MultiMeshInstance3D).multimesh.instance_count
	again.free()
	_say(broken_here >= 4 and left_out and again_pieces.size() == count - broken_here and again_drawn == count - broken_here,
		"the block built again leaves the %d broken lengths out (%d bodies and %d drawn of %d)" % [broken_here, again_pieces.size(), again_drawn, count])
	_end()


## Which side of a length of fence has open ground for 12 m, with open ground on the other
## too (+1 or -1 along its front; 0 for neither).
func _clear_side(piece: Node3D) -> float:
	var mid := _mid(piece)
	var n: Vector3 = piece.global_basis.z
	n.y = 0.0
	n = n.normalized()
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.exclude = [me.get_rid(), piece.get_rid()]
	var turn := Basis(Vector3.UP, atan2(n.x, n.z))
	for s: float in [1.0, -1.0]:
		var ok := true
		for side_reach in [[s, 12.0], [-s, 8.0]]:     # a car's width, from knee to roof height
			box.size = Vector3(2.6, 1.1, side_reach[1])
			q.transform = Transform3D(turn, mid + Vector3.UP * 0.3 + n * float(side_reach[0]) * (float(side_reach[1]) * 0.5 + 0.2))
			if not space.intersect_shape(q, 1).is_empty():
				ok = false
		if ok:
			return s
	return 0.0


## Drive an empty car square on at a length of fence, its nose starting `gap` metres off,
## from the open side; what came of it.
func _drive_at(piece: Node3D, speed: float, gap: float) -> Dictionary:
	var mid := _mid(piece)
	var n: Vector3 = piece.global_basis.z
	n.y = 0.0
	n = n.normalized()
	var side := _clear_side(piece)
	var way := -n * side
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), main.ground(Vector3(mid.x, 0.6, mid.z) - way * 2.0)), "transient": true})
	var half: float = car.body_size.z * 0.5
	car.global_position = main.ground(Vector3(mid.x, 0.6, mid.z) - way * (half + gap + 0.06))
	await _wait(0.6)
	var health_before: float = car.health
	car.linear_velocity = way * speed
	car.set("_last_vel", way * speed)
	var top := 0.0
	var after := 0.0
	var crossed := false
	var nearest := -INF
	_watched = car
	_knocked = ""
	_fence_at = mid
	_way = way
	for i in 120:
		await get_tree().physics_frame
		var ahead: float = (car.global_position - mid).dot(way)
		nearest = maxf(nearest, ahead + half)
		if OS.get_cmdline_user_args().has("--fences-trace") and i % 4 == 0:
			print("FENCES trace %d: nose %.2f past, speed %.2f, rammed %d" % [i, ahead + half, car.linear_velocity.length(), int(car.stats_rammed)])
		# Its speed the step before it broke through, and the step after.
		if int(car.stats_rammed) == 0:
			top = car.linear_velocity.length()
		elif after == 0.0:
			after = car.linear_velocity.length()
		if ahead > half + 0.5 and not crossed:
			crossed = true
	_watched = null
	var out := {"rammed": int(car.stats_rammed), "through": crossed, "kept": after / maxf(top, 0.01), "damage": health_before - float(car.health),
		"touched": nearest > -0.25, "stopped_by": _knocked}
	car.queue_free()
	await _wait(0.2)
	return out


## What a car's body is touching (for saying what knocked it).
func _touching(car: RigidBody3D) -> String:
	var names: Array = []
	for other in car.get_colliding_bodies():
		names.append("%s (%s)" % [other.name, other.get_parent().name if other.get_parent() else ""])
	return ", ".join(names) if not names.is_empty() else "nothing"


func _mid(piece: Node3D) -> Vector3:
	return piece.global_transform * Vector3(0, piece.body_size.y * 0.5, 0)


func _th(n: int) -> String:
	return "st" if n == 1 else ("nd" if n == 2 else ("rd" if n == 3 else "th"))


func _end() -> void:
	print("FENCES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("FENCES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
