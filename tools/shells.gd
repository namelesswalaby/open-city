extends Node
## Development tool: does the tank's shell harm what it is aimed at? (core/vehicle.gd
## fire_gun, core/combat.gd explode)
##     -- --host --shells [--port=24611]
## A tank stands in the town. A hundred times over, a person, a car or a loose thing is put
## in front of it, at a range from point-blank to 300 m and at a bearing round the hull, the
## gun is laid on its middle (as the driver's view lays it) and one shell is fired. Each
## shell that did nothing is printed with why: the gun could not be laid on it, the shell
## left the muzzle beyond it (it was inside the gun's length), it met something else first,
## or it burst on the thing and still did no harm. Ends with SHELLS: PASS or FAIL.

const PLACE := Vector3(1900.0, 0.0, -400.0)   # the airport's runway: open ground every way
const KINDS := ["base:pedestrian", "base:sedan", "base:dumpster"]
const RANGES := [5.0, 6.5, 8.0, 10.0, 13.0, 17.0, 24.0, 35.0, 60.0, 110.0]   # metres from the hull's middle to the target's

var main: Node
var combat: Node
var tank: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	await _wait(3.0)
	var me: Node3D = main.local_player()
	me.global_position = main.ground(PLACE + Vector3(0, 1, 30))
	await _wait(3.0)               # (the ground there is built round the player)
	var home: Vector3 = main.ground(PLACE + Vector3(0, 1, 0))
	# A clear place: the open side of where the player stood, the tank facing the longest clear way.
	tank = main.spawn_entity({"id": "base:tank", "xform": Transform3D(Basis(Vector3.UP, _open_bearing(home)), home + Vector3.UP * 0.6), "transient": true})
	me.global_position = home + Vector3(0, 40, 0)      # out of the way, held up there
	me.set_physics_process(false)
	await _wait(3.0)
	print("SHELLS tank at %s, facing %.0f degrees, gun pivot %.2f m up, muzzle %.2f m from the hull's middle" % [
		str(tank.global_position.snapped(Vector3.ONE * 0.1)), rad_to_deg(tank.global_rotation.y),
		tank.gun_pivot().origin.y - tank.global_position.y, _flat(tank.muzzle().origin - tank.global_position)])
	for ta in [Vector2(0, 0), Vector2(0.8, 0), Vector2(0, 0.2), Vector2(-1.5, 0.1), Vector2(2.5, -0.1)]:
		tank.turret_at = ta
		var g: Transform3D = tank.muzzle()
		var p: Vector3 = tank.gun_pivot().origin
		var d: Vector3 = g.basis.z.normalized()
		var meant: Vector3 = (tank.gun_pivot().basis * Basis(Vector3.UP, ta.x) * Basis(Vector3.RIGHT, -ta.y)).z.normalized()
		var rel := p - g.origin
		var miss := (rel - d * rel.dot(d))
		print("SHELLS gun at %s: its line passes %.3f m from the pivot (%s in the hull's frame); %.2f degrees off the way meant" % [str(ta), miss.length(), str((tank.global_basis.orthonormalized().inverse() * miss).snapped(Vector3.ONE * 0.01)), rad_to_deg(d.angle_to(meant))])
	var probe: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), main.ground(tank.global_position + tank.global_basis.z * 30.0 + Vector3.UP * 2.0) + Vector3.UP * 0.8), "transient": true})
	for k in 8:
		print("SHELLS a person standing 30 m off, t=%.1f s: %s" % [k * 0.2, str(probe.global_position.snapped(Vector3.ONE * 0.01))])
		await _wait(0.2)
	var shapes: Array = []
	for c in probe.find_children("*", "CollisionShape3D", true, false):
		shapes.append("%s %s%s at %s" % [c.name, c.shape.get_class() if c.shape else "none", " (off)" if c.disabled else "", str(c.position)])
	print("SHELLS the person: layer %d, mask %d, freeze %s, sleeping %s, shapes %s" % [probe.collision_layer, probe.collision_mask, str(probe.freeze), str(probe.sleeping), str(shapes)])
	var pq := PhysicsRayQueryParameters3D.create(probe.global_position + Vector3(0, 0, -3), probe.global_position + Vector3(0, 0, 3))
	var ph: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(pq)
	print("SHELLS a ray through the person's middle meets: %s" % ("nothing" if ph.is_empty() else str(ph.collider.name)))
	probe.queue_free()
	var fired := 0
	var harmed := 0
	var low := 0
	var low_harmed := 0
	var why: Dictionary = {}
	var by_kind: Dictionary = {}
	var shot := 0
	for r in RANGES:
		for i in 10:
			var kind: String = KINDS[shot % KINDS.size()]
			var bearing := deg_to_rad(-60.0 + 120.0 * float(i) / 9.0) + (PI if shot % 2 == 1 and r < 30.0 else 0.0)
			shot += 1
			var out: Dictionary = await _one(kind, r, bearing)
			if out.is_empty():
				continue
			if out["why"] == "below the gun's travel":
				low += 1
				low_harmed += 1 if out["harmed"] else 0
				print("SHELLS (below the gun's travel) %s: %s at %.1f m, bearing %.0f: %s" % ["harm" if out["harmed"] else "nothing", kind, r, rad_to_deg(bearing), out["detail"]])
				continue
			fired += 1
			if not by_kind.has(kind):
				by_kind[kind] = [0, 0]
			by_kind[kind][1] += 1
			if out["harmed"]:
				harmed += 1
				by_kind[kind][0] += 1
			else:
				why[out["why"]] = int(why.get(out["why"], 0)) + 1
			print("SHELLS %s: %s at %.1f m, bearing %.0f: %s" % ["harm" if out["harmed"] else "NOTHING", kind, r, rad_to_deg(bearing), out["detail"]])
	print("SHELLS by kind (harmed / fired): %s" % str(by_kind))
	print("SHELLS why nothing: %s" % str(why))
	print("SHELLS %d more stood too close and too low for the gun to dip to (pressed against the hull); %d of them were harmed anyway" % [low, low_harmed])
	_say(fired >= 50 and fired + low >= 95, "%d shells fired at something the gun could be laid on, %d at something it could not (of %d tried)" % [fired, low, shot])
	_say(harmed + low_harmed >= (fired + low) * 0.95, "in all, %d of %d shells did harm" % [harmed + low_harmed, fired + low])
	_say(harmed == fired, "%d of %d shells laid on a person, a car or a dumpster harmed it (a person or a car killed, a dumpster thrown)" % [harmed, fired])
	print("SHELLS: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	main.quit_quietly()


## One shell at one thing. Empty if nothing could be put there.
func _one(kind: String, r: float, bearing: float) -> Dictionary:
	var space := tank.get_world_3d().direct_space_state
	var mid0: Vector3 = tank.global_position
	var way: Vector3 = tank.global_basis.orthonormalized() * Vector3(sin(bearing), 0, cos(bearing))
	way.y = 0.0
	way = way.normalized()
	# Shorten the range to the first wall or kerb in the way (a shell into a wall is a wall's business).
	var probe := PhysicsRayQueryParameters3D.create(mid0 + Vector3.UP * 1.0, mid0 + Vector3.UP * 1.0 + way * (r + 3.0))
	probe.exclude = [tank.get_rid()]
	var wall: Dictionary = space.intersect_ray(probe)
	if not wall.is_empty() and (wall.position - probe.from).length() < r + 3.0:
		return {}
	var spot: Vector3 = main.ground(mid0 + way * r + Vector3.UP * 2.0)
	var thing: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(Vector3.UP, bearing + 0.4), spot + Vector3.UP * 0.8), "path": [spot], "transient": true})
	if thing == null:
		return {}
	if kind == "base:pedestrian":
		thing.flees = false
	# Let it land and stand still (the ground's height is known only roughly off the town).
	var waited := 0.0
	while waited < 4.0 and is_instance_valid(thing) and (waited < 0.8 or thing.linear_velocity.length() > 0.3):
		await _wait(0.1)
		waited += 0.1
	if not is_instance_valid(thing):
		return {}
	var mid: Vector3 = _middle(thing)
	var health0 = thing.get("health")
	var at0: Vector3 = thing.global_position
	# Lay the gun on its middle, as core/player.gd does from the view.
	# (The gun's hinge is off the turret's axis, so the pivot moves as the turret turns: the
	# driver's view lays it again every frame; here it is laid until it stops moving.)
	var want := Vector2.ZERO
	var lim: Array = tank.tank.get("lift", [-0.12, 0.35])
	for k in 4:
		var l: Vector3 = tank.gun_pivot().affine_inverse() * mid
		want = Vector2(atan2(l.x, l.z), atan2(l.y, Vector2(l.x, l.z).length()))
		tank.aim = want
		tank.turret_at = Vector2(want.x, clampf(want.y, float(lim[0]), float(lim[1])))
		tank.muzzle()
	tank._reload = 0.0
	var m: Transform3D = tank.muzzle()
	var dir: Vector3 = m.basis.z.normalized()
	var q := PhysicsRayQueryParameters3D.create(m.origin - dir * float(tank.tank.get("muzzle", 4.9)), m.origin + dir * float(tank.tank.get("range", 600.0)))      # (as fire_gun: from the gun's hinge)
	q.exclude = [tank.get_rid()]
	var first: Dictionary = space.intersect_ray(q)
	var hurt0: int = combat.blasts["hurt"]
	var count0: int = combat.blasts["count"]
	tank.fire_gun(1)
	var burst: bool = combat.blasts["count"] > count0
	var hurt: int = combat.blasts["hurt"] - hurt0
	var seen_by_blast := ""
	if burst and not first.is_empty():
		var ball := SphereShape3D.new()
		ball.radius = float(tank.tank.get("blast", {}).get("radius", 8.0))
		var sq := PhysicsShapeQueryParameters3D.new()
		sq.shape = ball
		sq.transform = Transform3D(Basis.IDENTITY, first.position - dir * 0.2)
		var found: Array = space.intersect_shape(sq, 128)
		var bodies := {}
		for f in found:
			bodies[f.collider] = true
		seen_by_blast = "; a plain query of the burst's ball (at most 128) finds %d shapes on %d bodies, the target %s" % [found.size(), bodies.size(), "among them" if bodies.has(thing) else "NOT among them"]
	await _wait(0.4)
	var out := {"harmed": false, "why": "", "detail": ""}
	if is_instance_valid(thing):
		var h = thing.get("health")
		var moved: float = thing.global_position.distance_to(at0)
		out["harmed"] = thing.get("dead") == true or thing.get("wrecked") == true or (kind == "base:dumpster" and moved > 0.3)
		var met: String = "nothing" if first.is_empty() else ("the target" if first.collider == thing else str(first.collider.name) + " (" + first.collider.get_class() + ")")
		var past: float = (mid - m.origin).dot(dir)           # how far ahead of the muzzle the target's middle is
		var off_line: float = ((mid - m.origin) - dir * past).length()
		if want.y < float(lim[0]) - 0.005:
			out["why"] = "below the gun's travel"
		elif past < 0.5:
			out["why"] = "inside the gun's length"
		elif first.is_empty():
			out["why"] = "met nothing"
		elif first.collider != thing:
			out["why"] = "met something else first"
		else:
			out["why"] = "burst on it, no harm"
		out["detail"] = "%s; laid %.1f deg (gun at %.1f), target %.1f m ahead of the muzzle and %.2f m off its line; shell met %s %.1f m out; burst %s, %d hurt; health %s -> %s, moved %.2f m%s" % [
			out["why"], rad_to_deg(want.y), rad_to_deg(tank.turret_at.y), past, off_line, met,
			(first.position - m.origin).length() if not first.is_empty() else 0.0, str(burst), hurt, str(health0), str(h), moved, seen_by_blast]
		thing.queue_free()
	else:
		out["harmed"] = true            # (blown away entirely)
	await _wait(0.2)
	if is_instance_valid(tank) and tank.health < 1500.0:
		tank.health = 1500.0
	return out


func _middle(thing: Node3D) -> Vector3:
	var size = thing.get("body_size")
	if size is Vector3:
		return thing.global_position + thing.global_basis.y * size.y * 0.5
	return thing.global_position          # (a person's zero is the middle of their body)


## The bearing (world yaw) with the most open ground round `at`.
func _open_bearing(at: Vector3) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var best := 0.0
	var best_len := -1.0
	for i in 24:
		var yaw := TAU * float(i) / 24.0
		var w := Vector3(sin(yaw), 0, cos(yaw))
		var room := 0.0
		for side in [w, -w]:
			var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.UP + side * 150.0)
			var hit: Dictionary = space.intersect_ray(q)
			room += 150.0 if hit.is_empty() else (hit.position - q.from).length()
		if room > best_len:
			best_len = room
			best = yaw
	return best


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _say(ok: bool, what: String) -> void:
	print("SHELLS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
