extends RefCounted
## Local driver assistance. Only the ordinary pedals and steering go over the
## network. The host still owns the vehicle, the traffic and the road rules.
const FLAT := Vector3(1, 0, 1)
const STOP := Vector3(0, 0, 1)
var car: Node3D
var city: Node
var a: Vector2i
var b: Vector2i
var onward = null
var target = null
var finish := Vector3.ZERO
var path: Array = []
var index := 0
var line_passed := false
var waited := 0.0
var state := ""
var ended := ""
var way_name := ""
var releasing_throttle := false
var _sense_in := 0.0
var _room := INF
var _leader := 0.0


static func eligible(v: Node, who: int) -> bool:
	return is_instance_valid(v) and v.driver_id == who and not v.wrecked and not v.flooded \
		and v.fly.is_empty() and v.boat.is_empty() and v.tank.is_empty() and v.bike.is_empty()


func start(world: Node, vehicle: Node3D, mark) -> bool:
	city = world
	car = vehicle
	var road: Dictionary = city.on_road(car.global_position)
	if road.is_empty() or road.off > 16.0:
		ended = "Move onto a road first"
		return false
	a = road.ends[0]
	b = road.ends[1]
	if not city.roads.get(a, []).has(b) or (_dir(a, b).dot(car.global_basis.z) < 0 and city.roads.get(b, []).has(a)):
		var swap := a
		a = b
		b = swap
	if _dir(a, b).dot(car.global_basis.z) < -0.25 or city.traffic_closed(a, b):
		ended = "Face along an open lane"
		return false
	target = mark
	state = "ROUTE" if mark != null else "CRUISE"
	path.clear()
	index = 0
	if mark != null:
		var points: PackedVector3Array = city.route(car.global_position, mark, false, path)
		if points.is_empty():
			ended = "No road route to waypoint"
			return false
		finish = points[-1]
		if path.is_empty():
			if (finish - road.point).dot(_dir(a, b)) < 0:
				path.assign([b, a])
			else:
				path.append(b)
		else:
			# A destination behind us is approached by turning at the junction.
			if path[0] == a:
				path.push_front(b)
			var dest: Dictionary = city.on_road(mark)
			if finish.distance_to(city.corner_pos(path[-1])) > 0.5:
				path.append(dest.ends[1] if dest.ends[0] == path[-1] else dest.ends[0])
		# On a divided loop, never follow a shorter route across the median.
		var w = city.way_of(a, b)
		if w != null and w.closed and path.size() > 1 and path[1] == a:
			var goal: Dictionary = city.on_road(mark)
			var dest_way = city.way_of(goal.ends[0], goal.ends[1])
			if dest_way != null and w.index == dest_way.index:
				var loop: Array = w["keys"]
				var count := loop.size() - 1
				var i := loop.find(b)
				var along := 1 if loop[posmod(i - 1, count)] == a else -1
				path.assign([b])
				for j in count:
					var n = loop[posmod(i + along, count)]
					path.append(n)
					if goal.ends.has(n) and goal.ends.has(loop[i]):
						break
					i = posmod(i + along, count)
			else:
				ended = "Face the route before starting"
				return false
	_new_edge()
	return true


func _dir(u: Vector2i, v: Vector2i) -> Vector3:
	return ((city.corner_pos(v) - city.corner_pos(u)) * FLAT).normalized()


func _lane(u: Vector2i, v: Vector2i) -> float:
	var w = city.way_of(u, v)
	if w == null:
		return city.LANE
	# Middle through lane on a three-lane carriageway, away from slip roads.
	return city.ways.lane_offset(w, 1 if city.ways.lanes_each_way(w) >= 3 else 0)


func _new_edge() -> void:
	var w = city.way_of(a, b)
	way_name = w.name if w != null else ""
	line_passed = false
	waited = 0.0
	onward = null
	if target != null:
		if index + 1 < path.size():
			onward = path[index + 1]
		return
	var best := -INF
	var incoming := _dir(a, b)
	for n: Vector2i in city.roads.get(b, []):
		if city.traffic_closed(b, n):
			continue
		var candidate = city.way_of(b, n)
		var score := incoming.dot(_dir(b, n))
		if n == a:
			score = -10.0
		elif w != null and candidate != null and candidate.index == w.index:
			score += 3.0
		if score > best:
			best = score
			onward = n


## Sample across the bonnet. The rays follow the body's pitch on slopes.
func _sense(speed: float, nose: float) -> void:
	_room = INF
	_leader = 0.0
	var space := car.get_world_3d().direct_space_state
	var reach := clampf(6.0 + speed * 0.6 + speed * speed / 7.0, 8.0, 78.0)
	var width: float = car.body_size.x * 0.44
	for x: float in [-width, 0.0, width]:
		var from := car.to_global(Vector3(x, 0.45, nose - 0.4))
		var q := PhysicsRayQueryParameters3D.create(from, from + car.global_basis.z * reach)
		q.exclude = [car.get_rid()]
		var hit := space.intersect_ray(q)
		if hit.is_empty() or hit.normal.y > 0.7:
			continue
		var gap := from.distance_to(hit.position)
		if gap < _room:
			_room = gap
			var other = hit.collider
			_leader = maxf(0.0, other.linear_velocity.dot(car.global_basis.z)) if other is RigidBody3D else 0.0


func step(dt: float, mark, advanced := false) -> Vector3:
	var pos := car.global_position
	# The map clears a reached pin within 15 m. Finish braking to its road
	# projection even when that happens before the car has come to rest.
	if mark != target and not (mark == null and target != null and ((target - pos) * FLAT).length() < 18.0):
		if not start(city, car, mark):
			return STOP
	var vel: Vector3 = car.net_vel if car.freeze and not car.multiplayer.is_server() else car.linear_velocity
	var speed := (vel * FLAT).length()
	var nose: float = car.body_size.z * 0.5
	var fwd := _dir(a, b)
	var end: Vector3 = city.corner_pos(b)
	var left := (end - pos).dot(fwd)
	var lane := _lane(a, b)
	var next := _dir(b, onward) if onward != null else fwd
	var turn := fwd.dot(next)
	var out_lane := _lane(b, onward) if onward != null else lane
	var exit_point := end + next.cross(Vector3.UP) * out_lane
	var exit_dist := (exit_point - pos).dot(next)
	if onward != null and left < 5.0 and (left <= 0.2 or (turn < 0.7 and exit_dist < 0.2 and car.global_basis.z.dot(next) > 0.35)):
		if advanced:
			ended = "Self-drive lost the road"
			return STOP
		a = b
		b = onward
		index += 1
		_new_edge()
		return step(dt, mark, true)
	var off := (pos - end).dot(fwd.cross(Vector3.UP)) - lane
	if absf(off) > 19.0 or car.global_basis.y.y < 0.4 or city.traffic_closed(a, b):
		ended = "Self-drive lost the road"
		return STOP
	var cruise := clampf(city.road_speed(a, b), 4.0, 21.0)
	var look := clampf(5.0 + speed * 0.62, 6.0, 19.0)
	var aim := end + fwd.cross(Vector3.UP) * lane + fwd * (look - left)
	var want := cruise
	state = "CRUISE" if target == null else "ROUTE"
	if onward != null:
		if city.traffic_closed(b, onward):
			ended = "Road closed ahead"
			return STOP
		var turn_speed := lerpf(4.5, cruise, smoothstep(0.45, 0.99, turn))
		want = minf(want, sqrt(turn_speed * turn_speed + 6.0 * maxf(0, left - 9.0)))
		if left < look + 4.0:
			var blend := 1.0 - smoothstep(0.0, look + 4.0, left)
			aim = aim.lerp(exit_point + next * maxf(5.0, look - left), blend)
	else:
		var remaining := (finish - pos).dot(fwd) if target != null else left - 5.0
		want = minf(want, sqrt(6.0 * maxf(0.0, remaining - 1.0)))
		if remaining <= 1.5:
			want = 0.0
			if speed < 0.35:
				ended = "Waypoint reached" if target != null else "End of road"
				return STOP
	var line: String = city.line_at(a, b)
	if line != "" and not line_passed:
		var setback := 11.6
		if city.ways != null and city.ways.half_width_at(b) > 0:
			setback = maxf(setback, city.ways.mouth(b, a) + 4.5)
		var to_line := left - setback - nose
		var light: String = city.light_for(a, b)
		if to_line < -1.0 or (light == "amber" and to_line < speed * speed / 8.0):
			line_passed = true
		elif line == "stop" or light == "red" or light == "amber":
			if line == "stop" and to_line < 1.5 and speed < 0.4:
				waited += dt
				line_passed = waited >= 0.65
			want = minf(want, sqrt(6.0 * maxf(0.0, to_line - 0.6)))
			if want < 0.5:
				state = "STOP"
		elif line == "give_way" and left < setback + 6.0:
			want = minf(want, 5.0)
	var local := car.to_local(Vector3(aim.x, pos.y, aim.z))
	var angle := atan2(local.x, local.z)
	var steer := clampf(angle * 1.65, -1.0, 1.0)
	if absf(angle) > 0.45:
		want = minf(want, 5.0)
	_sense_in -= dt
	if _sense_in <= 0:
		_sense_in = 0.085
		_sense(speed, nose)
	if _room < INF:
		var limit := minf(sqrt(_leader * _leader + 6.0 * maxf(0.0, _room - 3.0)), maxf(0.0, (_room - 2.5) / 1.2))
		if limit < want:
			state = "FOLLOW" if limit > 0.3 else "WAIT"
			want = limit
	if not city.solid_at(pos + fwd * maxf(10.0, speed * 1.5)):
		state = "WAIT"
		want = 0.0
	if want < 0.3:
		return STOP
	return Vector3(clampf((want - speed) * 0.55, 0, 1), steer, clampf((speed - want - 0.25) * 0.75, 0, 1))


## One file per activation. Flush at each wall-clock second so the preceding
## samples survive an engine fault. Use the existing play log's frame clock.
var _log: FileAccess
var _epoch := 0
var _sample_due := 0
var _metres := 0.0
var _prev := Vector3.ZERO
var _moving_at := 0


func record(main: Node) -> bool:
	var folder := "user://logs" if main.plays_only() and DisplayServer.get_name() != "headless" else "user://self_drive_checks"
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	_epoch = Time.get_ticks_msec()
	_moving_at = _epoch
	_prev = car.global_position
	var tag := Time.get_datetime_string_from_system(true).replace(":", "-")
	_log = FileAccess.open("%s/self_drive_%s_%d.csv" % [folder, tag, _epoch], FileAccess.WRITE)
	if _log == null:
		return false
	_log.store_line("utc,seconds,state,road,metres,x,y,z,kmh,stationary_s,hp,weather,hour,fps,worst_ms,draws,static_mb,vram_mb,queued,end")
	sample(main)
	return true


func sample(main: Node, reason := "") -> void:
	if _log == null:
		return
	var now := Time.get_ticks_msec()
	if now < _sample_due and reason == "":
		return
	_sample_due = now + 1000
	var live := is_instance_valid(car)
	var pos := car.global_position if live else _prev
	var distance := pos.distance_to(_prev)
	_metres += distance
	_prev = pos
	if distance > 0.5:
		_moving_at = now
	var info: Node = main.play_info
	var weather: Dictionary = main.weather_keeper.record if main.weather_keeper else {}
	_log.store_csv_line(PackedStringArray([Time.get_datetime_string_from_system(true), "%.1f" % ((now - _epoch) * .001),
		state, way_name, "%.1f" % _metres, "%.1f" % pos.x, "%.1f" % pos.y, "%.1f" % pos.z,
		"%.1f" % (car.linear_velocity.length() * 3.6 if live else 0.0), str((now - _moving_at) / 1000.0),
		str(car.health if live else 0), str(weather.get("state", "")), "%.3f" % float(Rules.get_value("base:time_of_day", 0)),
		"%.1f" % info.fps, "%.1f" % info.worst_ms, str(int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))),
		"%.1f" % (Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0),
		"%.1f" % (Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0),
		str(city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()), reason]))
	_log.flush()
	if reason != "":
		_log.close()
		_log = null
