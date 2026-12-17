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
var _ahead: Node3D
var _stationary := 0.0
var _pass_lane := 0.0
var _passing: Node3D
var _pass_start := Vector3.ZERO
var _pass_fwd := Vector3.ZERO
var _returning := false
var _blocked := false
var _scan := 0.0
var _box := BoxShape3D.new()
var _query := PhysicsShapeQueryParameters3D.new()


static func eligible(v: Node, who: int) -> bool:
	return is_instance_valid(v) and v.driver_id == who and not v.wrecked and not v.flooded \
		and v.fly.is_empty() and v.boat.is_empty() and v.tank.is_empty() and v.bike.is_empty()


func start(world: Node, vehicle: Node3D, mark) -> bool:
	_pass_lane = 0.0
	_stationary = 0.0
	_passing = null
	_ahead = null
	_sense_in = 0
	city = world
	car = vehicle
	var origin := car.global_position
	# Setting a pin in a through lane at a fork must not snap us onto the
	# diverging ramp just because its centre is nearer than the median.
	if way_name != "" and _limit(a, b) > 21:
		var fwd := _dir(a, b)
		var first: Vector3 = city.corner_pos(a)
		var length: float = (city.corner_pos(b) - first).dot(fwd)
		var along := (origin - first).dot(fwd)
		var off := (origin - first).dot(fwd.cross(Vector3.UP)) - _lane(a, b)
		if absf(off) < 2 and along >= 0 and along <= length and car.global_basis.z.dot(fwd) > 0.95:
			origin = first + fwd * clampf(along, 0.1, length - 0.1)
	var road: Dictionary = city.on_road(origin)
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
		var points: PackedVector3Array = city.route(origin, mark, false, path)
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
	onward = _continuation(a, b)


func _continuation(u: Vector2i, v: Vector2i):
	var w = city.way_of(u, v)
	var choice = null
	var best := -INF
	var incoming := _dir(u, v)
	for n: Vector2i in city.roads.get(v, []):
		if city.traffic_closed(v, n):
			continue
		var candidate = city.way_of(v, n)
		var score := incoming.dot(_dir(v, n))
		if n == u:
			score = -10.0
		elif w != null and candidate != null and candidate.index == w.index:
			score += 3.0
		if score > best:
			best = score
			choice = n
	return choice


func _limit(u: Vector2i, v: Vector2i) -> float:
	var w = city.way_of(u, v)
	return clampf(city.road_speed(u, v), 4.0, 31.0 if w != null and w.kind == "motorway" else 21.0)


func _setback(u: Vector2i, v: Vector2i) -> float:
	return maxf(11.6, city.ways.mouth(v, u) + 4.5) if city.ways != null and city.ways.half_width_at(v) > 0 else 11.6


# 31 m/s at 3 m/s² needs 160 m plus sampling time and following gap.
# Walk the selected route without advancing the driver's actual junction state.
var _preview_limit := INF


func _preview(nose: float, reach: float) -> float:
	var u := a
	var v := b
	var distance := 0.0
	var limit := INF
	var pos := car.global_position
	var space := car.get_world_3d().direct_space_state
	for i in 16:
		var fwd := _dir(u, v)
		var side := fwd.cross(Vector3.UP)
		var end: Vector3 = city.corner_pos(v) + side * _lane(u, v)
		var length := maxf(0, (end - pos).dot(fwd))
		var start := end - fwd * length
		var along := 0.0
		# Follow the road surface over crests and bends rather than projecting
		# the current pitch and heading through several different road cells.
		var span := minf(length, reach - distance)
		while along < span:
			var to := minf(along + 25.0, span)
			var q := start + fwd * to
			if not city.solid_at(q):
				return minf(limit, sqrt(6.0 * maxf(0, distance + along - nose - 5.0)))
			var p := start + fwd * along
			p.y = city.road_height(u, v, p.x, p.z) + 0.85
			q.y = city.road_height(u, v, q.x, q.z) + 0.85
			var width: float = car.body_size.x * 0.44
			for x: float in [-width, 0.0, width]:
				var ray := PhysicsRayQueryParameters3D.create(p + side * x, q + side * x, 0xFFFFFFFF, [car.get_rid()])
				var hit := space.intersect_ray(ray)
				if hit.is_empty() or hit.normal.y > 0.7:
					continue
				var gap := distance + along + (p + side * x).distance_to(hit.position) - nose
				if gap < _room:
					_room = maxf(0, gap)
					var other = hit.collider
					_ahead = other if other is VehicleBody3D else null
					_leader = maxf(0, other.linear_velocity.dot(fwd)) if other is RigidBody3D else 0.0
			along = to
		distance += length
		var n = onward if i == 0 else null
		if i > 0:
			if target == null:
				n = _continuation(u, v)
			elif index + i + 1 < path.size():
				n = path[index + i + 1]
		if n == null:
			var remaining := distance - ((end - finish).dot(fwd) if target != null else 5.0)
			return minf(limit, sqrt(6.0 * maxf(0, remaining - 1.0)))
		if i > 0 or not line_passed:
			var line: String = city.line_at(u, v)
			if i > 0 and (line == "stop" or (line != "" and city.light_for(u, v) in ["red", "amber"])):
				limit = minf(limit, sqrt(6.0 * maxf(0, distance - _setback(u, v) - nose - 1.0)))
			elif line == "give_way":
				limit = minf(limit, sqrt(25.0 + 6.0 * maxf(0, distance - _setback(u, v) - 6.0)))
		if distance >= reach:
			break
		var turn := fwd.dot(_dir(v, n))
		var cap := minf(_limit(v, n), lerpf(4.5, _limit(u, v), smoothstep(0.45, 0.99, turn)))
		if city.traffic_closed(v, n):
			cap = 0.0
		limit = minf(limit, sqrt(cap * cap + 6.0 * maxf(0, distance - 9.0)))
		if turn < 0.7 or cap == 0.0:
			break
		pos = end
		u = v
		v = n
	return limit


## Sample across the bonnet. The rays follow the body's pitch on slopes.
func _sense(speed: float, nose: float) -> void:
	var last := _ahead
	_ahead = null
	_room = INF
	_leader = 0.0
	var space := car.get_world_3d().direct_space_state
	var reach := clampf(15.0 + speed * 0.6 + speed * speed / 7.0, 16.0, 78.0)
	var width: float = car.body_size.x * 0.44
	for x: float in [-width, 0.0, width]:
		var from := car.to_global(Vector3(x, 0.45, nose - 0.4))
		var q := PhysicsRayQueryParameters3D.create(from, from + car.global_basis.z * reach)
		q.exclude = [car.get_rid(), _passing.get_rid()] if is_instance_valid(_passing) else [car.get_rid()]
		var hit := space.intersect_ray(q)
		if hit.is_empty() or hit.normal.y > 0.7:
			continue
		var gap := from.distance_to(hit.position)
		if gap < _room:
			_room = gap
			var other = hit.collider
			_ahead = other if other is VehicleBody3D else null
			_leader = maxf(0.0, other.linear_velocity.dot(car.global_basis.z)) if other is RigidBody3D else 0.0

	# A high bonnet or a dip can send all three rays over a low car.
	# Check nearby vehicles in the same road plane, including frozen guest cars.
	var forward := (car.global_basis.z * FLAT).normalized()
	var side := forward.cross(Vector3.UP)
	for v in car.get_tree().get_nodes_in_group("vehicles"):
		if v == car or (is_instance_valid(_passing) and v == _passing) or car.global_position.distance_squared_to(v.global_position) > (reach+10.0)**2:
			continue
		var offset: Vector3 = v.global_position-car.global_position
		var ahead := offset.dot(forward)
		if ahead <= 0.0 or absf(offset.dot(car.global_basis.y))>2.0:
			continue
		var radius := absf(side.dot(v.global_basis.x))*float(v.body_size.x)*0.5 + absf(side.dot(v.global_basis.z))*float(v.body_size.z)*0.5
		if absf(offset.dot(side)) > width+radius:
			continue
		var depth := absf(forward.dot(v.global_basis.z))*float(v.body_size.z)*0.5 + absf(forward.dot(v.global_basis.x))*float(v.body_size.x)*0.5
		var gap := maxf(0.0,ahead - nose - depth)
		if gap < _room and gap < reach:
			_room = gap
			_ahead = v
			var vel: Vector3 = v.net_vel if v.freeze and not v.multiplayer.is_server() else v.linear_velocity
			_leader = maxf(0.0,vel.dot(forward))
	_preview_limit = INF
	if (_limit(a, b) > 21 or speed > 21) and _pass_lane == 0:
		_preview_limit = _preview(nose, 25.0 + maxf(speed, 31.0) ** 2 / 6.0)
	if _ahead != last:
		_stationary = 0.0


# A swept lane-sized volume, including the blind spot. Never count the car
# being passed as empty space in a neighbouring lane (it may straddle both).
func _empty(fwd: Vector3, side: float, back: float, front: float) -> bool:
	# Follow the carriageway, not suspension pitch. A long query cast
	# from the bonnet would cut through the asphalt under braking.
	var along: Vector3 = (city.corner_pos(b)-city.corner_pos(a)).normalized()
	var at := car.global_position + fwd.cross(Vector3.UP)*side + along*((front-back)*0.5)
	at.y = city.road_height(a,b,car.global_position.x,car.global_position.z) + 0.95 + along.y*((front-back)*0.5)
	_box.size = Vector3(car.body_size.x+0.65, 0.86, front+back)
	_query.shape = _box
	_query.transform = Transform3D(Basis.looking_at(along, Vector3.UP), at)
	_query.exclude = [car.get_rid()]
	return car.get_world_3d().direct_space_state.intersect_shape(_query,1).is_empty()


func _stationary_car() -> bool:
	if not is_instance_valid(_ahead):
		return false
	var v: Vector3 = _ahead.net_vel if _ahead.freeze and not _ahead.multiplayer.is_server() else _ahead.linear_velocity
	return v.length() < 0.5


func _overtake(dt: float, fwd: Vector3, off: float, lane: float, left: float, turn: float, speed: float) -> void:
	_scan -= dt
	if _pass_lane == 0.0:
		if not _stationary_car() or _room > 14.0 or _room < 6.5 or speed > 3.5:
			_stationary = 0.0
			return
		_stationary += dt
		if _stationary < 1.6 or _scan > 0.0:
			return
		_scan = 0.25
		var w = city.way_of(a, b)
		# No borrowing the opposing lane, cutting a queue at a signal or
		# passing into an exit. Short spans may continue on the same road.
		if w == null or city.ways.lanes_each_way(w)<2 or turn<0.985 or absf(off)>0.9 or car.body_size.x>2.4:
			return
		if left < 48.0:
			if onward == null or city.line_at(a,b)!="" or city.traffic_closed(b,onward):
				return
			var next = city.way_of(b,onward)
			if next == null or next.index != w.index or city.arms(b).size() > 2:
				return
		if target != null and car.global_position.distance_to(finish) < 55.0:
			return
		if not city.solid_at(car.global_position+fwd*38.0) or not _empty(fwd,-off,-22,38):
			return
		for i in range(city.ways.lanes_each_way(w)-1,-1,-1):
			var shift: float = city.ways.lane_offset(w,i)-lane
			if absf(shift)<2.8 or absf(shift)>4.0 or not _empty(fwd,shift-off,30.0,39.0):
				continue
			_pass_lane = shift
			_pass_start = _ahead.global_position
			_pass_fwd = fwd
			_passing = _ahead
			_returning = false
			_sense_in = 0.0
			_blocked = false
			return
		return
	var passed := (car.global_position-_pass_start).dot(_pass_fwd)
	if is_instance_valid(_passing):
		var lead := (_passing.global_position-car.global_position).dot(fwd)
		# If the queue moves off, reacquire the leader and merge back behind it.
		if lead > 22.0 and not _returning:
			_passing = null
			_sense_in = 0.0
			_returning = _empty(fwd,-off,6,20)
		else:
			passed = minf(passed, -lead)
	if _returning and absf(off)<0.38:
		_pass_lane = 0.0
		_passing = null
		_stationary = 0
		_sense_in = 0
	elif _scan <= 0.0:
		_scan = 0.1
		if not _returning and passed > 10.5 and _empty(fwd,-off,6,20):
			_returning = true
		_blocked = not _empty(fwd, -off if _returning else _pass_lane-off, 2.8, 12.0)
		if not _returning and passed > 20.0:
			_blocked = true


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
	var cruise := _limit(a, b)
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
		var setback := _setback(a, b)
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
	_overtake(dt, fwd, off, lane, left, turn, speed)
	if _pass_lane != 0:
		state = "MERGE" if _returning else "PASS"
		want = minf(want, 5.5 if absf(off) < 2.8 else 8.0)
		if _blocked:
			state = "WAIT"
			return STOP
		if not _returning:
			aim += fwd.cross(Vector3.UP) * _pass_lane
	var local := car.to_local(Vector3(aim.x, pos.y, aim.z))
	var angle := atan2(local.x, local.z)
	var steer := clampf(angle * 1.65, -1.0, 1.0)
	if absf(angle) > 0.45:
		want = minf(want, 5.0)
	_sense_in -= dt
	if _sense_in <= 0:
		_sense_in = 0.085
		_sense(speed, nose)
	want = minf(want, _preview_limit)
	if _room < INF:
		var gap := 2.5
		if _pass_lane == 0.0 and _stationary_car():
			var w = city.way_of(a,b)
			if w != null and city.ways.lanes_each_way(w) >= 2:
				gap = 10.0
		var limit := minf(sqrt(_leader * _leader + 6.0 * maxf(0.0, _room - gap - 0.5)), maxf(0.0, (_room - gap) / 1.2))
		if limit < want:
			state = "FOLLOW" if limit > 0.3 else "WAIT"
			want = limit
	if not city.solid_at(pos + fwd * maxf(10.0, speed * 1.5)):
		state = "WAIT"
		want = 0.0
	if want < 0.3:
		return STOP
	# Near motorway cruise the sedan needs more pedal to balance drag.
	# Leave the braking controller and lower speed manoeuvres alone.
	var gain := 2.0 if want > 21.0 and want == cruise else 0.55
	return Vector3(clampf((want - speed) * gain, 0, 1), steer, clampf((speed - want - 0.25) * 0.75, 0, 1))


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
