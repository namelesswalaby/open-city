extends RefCounted
## Local only. The worker gets an immutable snapshot of numbers and fixed labels.
const WINDOW := 60.0
const PERIOD := 0.1
var folder := "user://self_drive"
var frames: Array = []
var events: Array = []
var clock := 0.0
var due := 0.0
var still := 0.0
var contacts := {}
var bounds := {}
var jobs: Array[int] = []
var query := PhysicsShapeQueryParameters3D.new()
var corridor := BoxShape3D.new()
var peak_us := 0
var total_us := 0


func begin() -> void:
	frames.clear()
	events.clear()
	contacts.clear()
	bounds.clear()
	clock = 0.0
	due = 0.0
	still = 0.0
	peak_us = 0
	total_us = 0
	query.shape = corridor


static func point(p: Vector3) -> Array:
	return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]


static func kind(body: Node) -> String:
	if body is CharacterBody3D or body.is_in_group("npcs"):
		return "person"
	if body is VehicleBody3D:
		return "car"
	return "wall" if body is StaticBody3D else "object"


# A 6 m wide, 30 m long corridor along the current steering target.
# Distances are from the nose to the actor centre or closest point on a wall box.
func nearby(car: Node3D, aim: Vector3) -> Array:
	var nose: Vector3 = car.to_global(Vector3(0, 0.6, car.body_size.z * 0.5))
	var direction := (aim - car.global_position) * Vector3(1, 0, 1)
	if direction.length_squared() < 0.01:
		direction = car.global_basis.z
	direction = direction.normalized()
	corridor.size = Vector3(6, 1.0, 30)
	query.transform = Transform3D(Basis.looking_at(direction, Vector3.UP), nose + direction * 15)
	query.exclude = [car.get_rid()]
	var space := car.get_world_3d().direct_space_state
	var hits := space.intersect_shape(query, 64)
	var batch := hits
	while batch.size() == 64:
		var excluded := query.exclude
		for hit in batch:
			excluded.append(hit.rid)
		query.exclude = excluded
		batch = space.intersect_shape(query, 64)
		hits.append_array(batch)
	var closest := {}
	for hit in hits:
		var body: CollisionObject3D = hit.collider
		if body == null:
			continue
		var label := kind(body)
		if label == "object":
			continue
		var at := body.global_position
		if label == "wall":
			var owner := body.shape_find_owner(hit.shape)
			var shape := PhysicsServer3D.body_get_shape(body.get_rid(), hit.shape)
			var xf := body.global_transform * body.shape_owner_get_transform(owner)
			if PhysicsServer3D.shape_get_type(shape) == PhysicsServer3D.SHAPE_BOX:
				var half: Vector3 = PhysicsServer3D.shape_get_data(shape)
				at = xf * (xf.affine_inverse() * nose).clamp(-half, half)
			else:
				# Godot has no 3D closest-point query. Cache the local bounds
				# of each non-box shape once, as for the car's exit clearance.
				if not bounds.has(shape):
					for i in body.shape_owner_get_shape_count(owner):
						if body.shape_owner_get_shape_index(owner, i) == hit.shape:
							var resource := body.shape_owner_get_shape(owner, i)
							bounds[shape] = resource.get_debug_mesh().get_aabb()
							break
				if not bounds.has(shape):
					continue
				var box: AABB = bounds[shape]
				at = xf * (xf.affine_inverse() * nose).clamp(box.position, box.end)
		var distance := nose.distance_to(at)
		if not closest.has(hit.rid) or distance < closest[hit.rid].m:
			closest[hit.rid] = {"type": label, "m": snappedf(distance, 0.01), "at": point(at)}
	return closest.values()


func tick(drive, controls: Vector3, dt: float) -> void:
	var started := Time.get_ticks_usec()
	clock += dt
	while not frames.is_empty() and frames[0].s < clock - WINDOW:
		frames.pop_front()
	while not events.is_empty() and events[0].s < clock - WINDOW:
		events.pop_front()
	var car: Node3D = drive.car
	var speed: float = (car.net_vel if car.freeze and not car.multiplayer.is_server() else car.linear_velocity).length()
	var current := {}
	var state := PhysicsServer3D.body_get_direct_state(car.get_rid())
	if state:
		for i in state.get_contact_count():
			var other := state.get_contact_collider_object(i) as Node
			if other == null or car.is_ancestor_of(other) or absf(state.get_contact_local_normal(i).y) >= 0.6:
				continue
			var id := other.get_instance_id()
			if not contacts.has(id) and not current.has(id):
				mark("collision", kind(other), car)
			current[id] = true
	contacts = current
	if speed > 0.5 or drive.reason in ["stop sign", "signal red", "signal amber", "road not loaded"] or drive.ended != "":
		still = 0.0
	else:
		still += dt
		if still >= 5.0 and still - dt < 5.0:
			mark("stuck", drive.reason, car)
	if clock + 0.000001 >= due:
		due = maxf(due + PERIOD, clock + dt)
		frames.append({"s": clock, "at": point(car.global_position), "m_s": speed,
			"gas": controls.x, "steering": controls.y, "brake": controls.z,
			"aim": point(drive.aim), "mode": drive.state, "decision": drive.decision,
			"why": drive.reason, "near": nearby(car, drive.aim)})
	var elapsed := Time.get_ticks_usec() - started
	peak_us = maxi(peak_us, elapsed)
	total_us += elapsed


func mark(event: String, detail: String, car: Node3D) -> void:
	events.append({"s": clock, "event": event, "detail": detail, "at": point(car.global_position)})
	if event != "takeover":
		save(event)


func save(trigger: String) -> void:
	var data := {"trigger": trigger, "frames": frames.duplicate(), "events": events.duplicate()}
	var path := "%s/drive_%d_%d.json" % [folder, Time.get_unix_time_from_system(), Time.get_ticks_usec()]
	jobs.append(WorkerThreadPool.add_task(_write.bind(path, data)))


static func _write(path: String, data: Dictionary) -> void:
	if DirAccess.make_dir_recursive_absolute(path.get_base_dir()) != OK:
		return
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(data))
		file.close()


func reap(finish := false) -> void:
	for i in range(jobs.size() - 1, -1, -1):
		if finish or WorkerThreadPool.is_task_completed(jobs[i]):
			WorkerThreadPool.wait_for_task_completion(jobs[i])
			jobs.remove_at(i)


func copy_report() -> String:
	if frames.is_empty():
		return ""
	save("requested")
	var last: Dictionary = frames.back()
	var lines := PackedStringArray(["Open City self-drive · %.1f s · %d samples · %d events" % [
		last.s - frames[0].s, frames.size(), events.size()]])
	for i in range(maxi(0, events.size() - 4), events.size()):
		var e: Dictionary = events[i]
		lines.append("%.1f s %s (%s) at %s" % [e.s, e.event, e.detail, e.at])
	lines.append("%s at %s · %.1f km/h · %s (%s) · aim %s" % [
		last.mode, last.at, last.m_s * 3.6, last.decision, last.why, last.aim])
	var nearest := {}
	for item in last.near:
		if not nearest.has(item.type) or item.m < nearest[item.type]:
			nearest[item.type] = item.m
	for label in nearest:
		lines.append("Nearest %s %.1f m" % [label, nearest[label]])
	var report := "\n".join(lines)
	DisplayServer.clipboard_set(report)
	return report
