extends Node
## Development tool: does the ground hold? So far a PROBE, not a check: it was put down
## half made on 2026-12-05 (the DEVLOG's direction note of that night says what it found).
##     -- --host --ground        (needs no window; about four minutes)
## It drives the host's player across the map in a car with the usual traffic and people
## about, and prints a PROBE UNDER line for every person, car or player found more than
## 2 m under the land, with the state of the block they are in and what a ray down there
## hits. It ends by counting the collision bodies in the tree.
##     OC_ANCHORS="1500,-200;600,-1800"   (in the environment) pretends that more players
## stand at those places (x,z), and first prints how many blocks and bodies that makes.
## Jolt holds 10,240 bodies; past that it prints "Failed to create underlying Jolt Physics
## body" and whatever is built next holds nothing up. With those two anchors: 16,046.
## Its GROUND: PASS line means only that nothing was seen under the ground in that run.

var main: Node
var me: Node3D
var city: Node
var seen := {}


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	Rules.set_value("base:police", 0)
	if OS.get_environment("OC_ANCHORS") != "":
		for pair in OS.get_environment("OC_ANCHORS").split(";"):
			city.extra_anchors.append(Vector3(float(pair.get_slice(",", 0)), 0, float(pair.get_slice(",", 1))))
		for step in 40:
			await get_tree().create_timer(1.0).timeout
			print("PROBE with %d more anchors, %d s: %d blocks built, %d collision bodies" % [city.extra_anchors.size(), step, city.loaded_count(), main.find_children("*", "CollisionObject3D", true, false).size()])
			if city._to_build.is_empty() and step > 3:
				break
	await get_tree().create_timer(3.0).timeout
	print("PROBE rules: pedestrians %s, traffic %s, view %s; shell within %.0f" % [Rules.get_value("base:pedestrians"), Rules.get_value("base:traffic"), Rules.get_value("base:view_distance"), city.shell_within])
	var start: Vector3 = me.global_position
	var road: Dictionary = city.on_road(start)
	var stops: Array = [Vector3(1500, 0, -200), Vector3(600, 0, -1800), Vector3(-200, 0, -900), Vector3(900, 0, 300), Vector3(0, 0, 0)]
	var car: Node3D = null
	var began := Time.get_ticks_msec()
	var most_bodies := 0
	for stop in stops:
		var way: PackedVector3Array = city.route(me.global_position, stop)
		print("PROBE to %s: %d points" % [stop, way.size()])
		if way.size() < 2:
			continue
		if car == null or not is_instance_valid(car):
			var first: Vector3 = way[0]
			var dir: Vector3 = (way[1] - way[0]).normalized()
			car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), city.ground(Vector3(first.x, 0.6, first.z))), "transient": true})
			await get_tree().create_timer(0.5).timeout
			me.pending_vehicle = car
			car.request_enter()
			await get_tree().create_timer(0.5).timeout
		var i := 1
		var stuck := 0.0
		var tick := 0.0
		while i < way.size() and Time.get_ticks_msec() - began < 240000:
			await get_tree().physics_frame
			var dt := get_physics_process_delta_time()
			if not is_instance_valid(car):
				break
			var pos: Vector3 = car.global_position
			var to: Vector3 = way[i] - pos
			to.y = 0
			if to.length() < 9.0:
				i += 1
				continue
			var dir2: Vector3 = to.normalized()
			var heading: float = car.global_transform.basis.z.dot(dir2.cross(Vector3.UP))
			var facing: float = car.global_transform.basis.z.dot(dir2)
			var speed: float = car.linear_velocity.length()
			var slow: bool = absf(heading) > 0.25 and speed > 9.0
			me.auto_drive = Vector3(0.0 if slow else 1.0, clampf(heading * 1.6, -0.7, 0.7) if facing > -0.2 else 0.7, 0.6 if slow else 0.0)
			stuck = stuck + dt if speed < 1.0 else 0.0
			if stuck > 5.0 or pos.y < city.height(pos.x, pos.z) - 2.0:
				if pos.y < city.height(pos.x, pos.z) - 2.0:
					_under(car, "the player's car")
				var back: Vector3 = way[i]
				car.global_transform = Transform3D(Basis.looking_at(-(way[mini(i + 1, way.size() - 1)] - way[i]).normalized() if i + 1 < way.size() else Vector3.FORWARD, Vector3.UP), city.ground(Vector3(back.x, 0.8, back.z)))
				car.linear_velocity = Vector3.ZERO
				car.angular_velocity = Vector3.ZERO
				stuck = 0.0
			tick += dt
			if tick >= 0.25:
				tick = 0.0
				for n in get_tree().get_nodes_in_group("npcs"):
					_look(n, "person")
				for v in get_tree().get_nodes_in_group("vehicles"):
					if not is_same(v, car):
						_look(v, "car")
				_look(me, "player")
		me.auto_drive = null
	var bodies := 0
	for n in main.find_children("*", "CollisionObject3D", true, false):
		bodies += 1
	most_bodies = bodies
	print("PROBE done after %.0f s: %d things were under the ground; %d collision bodies in the tree at the end; city stats %s" % [(Time.get_ticks_msec() - began) / 1000.0, seen.size(), most_bodies, {"hurries": city.stats.get("hurries"), "unloads": city.stats.get("unloads"), "loaded": city.loaded_count()}])
	print("GROUND: %s" % ("PASS" if seen.is_empty() else "FAIL"))
	main.quit_quietly()


func _look(n: Node3D, what: String) -> void:
	if not is_instance_valid(n) or seen.has(n.get_instance_id()):
		return
	var p: Vector3 = n.global_position
	if p.y < city.height(p.x, p.z) - 2.0:
		_under(n, what)


func _under(n: Node3D, what: String) -> void:
	if seen.has(n.get_instance_id()):
		return
	seen[n.get_instance_id()] = true
	var p: Vector3 = n.global_position
	var k: Vector2i = city.cell_of(p)
	var cell: Dictionary = city.cells.get(k, {})
	var h: float = city.height(p.x, p.z)
	var hit: Dictionary = n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, h + 30.0, p.z), Vector3(p.x, h - 3.0, p.z)))
	print("PROBE UNDER %s %s at %s (ground %.1f), %.0f m from the player; block %s %s: built %s, building %s, live %s; a ray down there hits %s at %s" % [
		what, n.name, p.round(), h, p.distance_to(me.global_position), k, cell.get("block_id", "none"), cell.get("root") != null, cell.get("building", {}).get("stage", "-") if cell.has("building") else "-", cell.get("live", "-"),
		hit.get("collider").name if not hit.is_empty() else "nothing", hit.get("position", Vector3.ZERO).round() if not hit.is_empty() else "-"])
