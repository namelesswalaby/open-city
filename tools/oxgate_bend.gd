extends Node
## Check: a car drives the farm road's bend at Station Street, both ways (tools/make_oxgate_north.py moved `farm_town_link`
## there). A real sedan, the game's own self drive, a pin on the map past the bend. One command, headless, about a minute:
##     godot --headless --path . tools/oxgate_bend.tscn -- --solo --map=base:region
## Each way: it reaches the pin, unhurt, never stands still, and its middle stays on the paving of the road it is on.
## Faults it must catch: --break=wall (a wall across the bend), --break=off (the paving counted 3 m narrower a side).
## Ends OXGATE_BEND: PASS or FAIL.
const SelfDrive := preload("res://core/self_drive.gd")
const Footsteps := preload("res://core/footsteps.gd")
const LAST := 5                                             # the corner of the road it drives to, well past the bend
var failed := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_BEND ", "ok: " if ok else "FAIL: ", what)
	failed += 0 if ok else 1


func _run() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var broke := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	var me: Node = main.local_player()
	var city: Node = main.city
	var way: Dictionary = {}
	for w: Dictionary in city.ways.list:
		if w.name == "farm_town_link":
			way = w
	var p: Array = []
	var keys: Array = (way["keys"] as Array).slice(0, LAST + 1)
	for k in keys:
		p.append(city.corner_pos(k))
	var lane: float = city.ways.lane_offset(way, 0)
	if broke == "wall":
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(14, 4, 14)
		body.add_child(shape)
		main.add_child(body)
		body.global_position = p[2] + Vector3.UP
	for back in [false, true]:
		var line: Array = p.duplicate()
		if back:
			line.reverse()
		var ka: Vector2i = keys[LAST] if back else keys[0]
		var kb: Vector2i = keys[LAST - 1] if back else keys[1]
		var name_ := "%s from (%.0f, %.0f) to (%.0f, %.0f)" % ["back" if back else "out", line[0].x, line[0].z, line[LAST].x, line[LAST].z]
		var along: Vector3 = ((line[1] - line[0]) * Vector3(1, 0, 1)).normalized()
		var side := along.cross(Vector3.UP)
		var at: Vector3 = line[0].lerp(line[1], 0.35) + side * lane
		at.y = city.road_height(ka, kb, at.x, at.z) + 0.9
		me.global_position = at + side * 2.3
		city.refresh(true)
		for frame in 3600:
			if city.ground_ready(at):
				break
			await get_tree().physics_frame
		await get_tree().create_timer(3.0).timeout
		me.global_position = at + side * 2.3
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), at), "transient": true})
		await get_tree().create_timer(1.0).timeout
		var stands: bool = absf(car.global_position.y - at.y) < 1.5 and car.linear_velocity.length() < 0.5
		_say(stands, "%s: the car stands on the road before it starts (put at %.2f, the land %.2f, now %.2f, %.1f m/s)" % [name_, at.y, city.height(at.x, at.z), car.global_position.y, car.linear_velocity.length()])
		if not stands:
			car.queue_free()
			continue
		me.global_position = car.global_position + side * 2.3
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await get_tree().create_timer(0.5).timeout
		if me.vehicle != car:
			_say(false, name_ + ": nobody in the seat")
			continue
		if me.cam == null:
			me.make_view()
		var health: float = car.health
		main.map_view.set_waypoint(line[LAST])
		if me.self_drive == null:
			me._toggle_drive()
		var drive = me.self_drive
		if drive == null:
			_say(false, name_ + ": the self drive does not start")
			continue
		var off := 0.0
		var where := Vector3.ZERO
		var still := 0
		var longest := 0
		var peak := 0.0
		var near_bend := INF
		var secs := 0.0
		for step in 60 * 120:
			await get_tree().physics_frame
			if me.self_drive == null:
				break
			secs += 1.0 / 60.0
			var c: Vector3 = car.global_position
			var speed: float = car.linear_velocity.length()
			peak = maxf(peak, speed)
			still = still + 1 if speed < 0.5 and secs > 5.0 else 0
			longest = maxi(longest, still)
			near_bend = minf(near_bend, Vector2(c.x - p[2].x, c.z - p[2].z).length())
			var d := INF
			for i in LAST:
				d = minf(d, Geometry2D.get_closest_point_to_segment(Vector2(c.x, c.z), Vector2(p[i].x, p[i].z), Vector2(p[i + 1].x, p[i + 1].z)).distance_to(Vector2(c.x, c.z)))
			if d > off:
				off = d
				where = c
		var gap := Vector2(car.global_position.x - line[LAST].x, car.global_position.z - line[LAST].z).length()
		var half: float = float(way["width"]) * 0.5 - (3.0 if broke == "off" else 0.0)
		_say(drive.ended == "Waypoint reached" and gap < 18.0, "%s: stopped %.1f m from its pin after %.0f s (%s)" % [name_, gap, secs, drive.ended])
		_say(near_bend < 6.0, "%s: it went by way of the bend, %.1f m from its middle" % [name_, near_bend])
		_say(car.health >= health and longest < 180, "%s: health %.0f of %.0f, at most %.1f m/s, stood still %.1f s" % [name_, car.health, health, peak, longest / 60.0])
		_say(off < half, "%s: at most %.1f m from the road's middle, at (%.0f, %.0f); its paving is %.1f m a side" % [name_, off, where.x, where.z, half])
		main.map_view.clear_waypoint()
		if me.self_drive != null:
			me._toggle_drive()
		car.rpc_id(1, "request_exit")
		await get_tree().create_timer(1.5).timeout
	# Every drawn junction on a squares' corner, map wide: a square there with no street on either side of the
	# corner has no crossing painted in it, so 5 m into it a step must not sound of the street's asphalt.
	var tried := 0
	var wrong: Array = []
	for key: Vector2i in city.ways.junctions.records:
		if not city.roads.has(key) or not city.ways.junctions.records[key].get("drawn", false):
			continue
		for q: Vector2i in [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)]:
			var k := key + Vector2i(0 if q.x > 0 else -1, 0 if q.y > 0 else -1)
			if city.cell_at(k) == null or city._side_has_road(k, 0 if q.x > 0 else 1) or city._side_has_road(k, 2 if q.y > 0 else 3):
				continue
			var at: Vector2 = (Vector2(key) - Vector2(0.5, 0.5)) * city.cell_size + Vector2(q) * 5.0
			if not city.ways.paved_at(at.x, at.y).is_empty():
				continue
			tried += 1
			if Footsteps.ground_at(main, at.x, at.y) == "asphalt":
				wrong.append(at)
	_say(tried > 0 and wrong.is_empty(), "%d built squares' corners with no street: a step sounds of asphalt at %d of them %s" % [tried, wrong.size(), str(wrong.slice(0, 4))])
	print("OXGATE_BEND: ", "PASS" if failed == 0 else "FAIL")
	get_tree().quit(0 if failed == 0 else 1)
