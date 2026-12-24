extends Node
## Check: the pistol hits what the crosshair is on (card Q11; a play report of 2026-12-12 said the pistol
## aims wrong, not how). Nothing is worked out beside the game: the mark is where a line through the
## middle of the player's own screen lands, and each shot is a click through the player's own input
## (core/player.gd _primary, _fire; core/combat.gd aim_along, pull_trigger).
##     -- --host --pistolaim                                       the host's own pistol
##     -- --host --pistolaim=guest  and  -- --join=127.0.0.1 --pistolaim=guest     a guest's
## On a floor of its own high over the map, 30 shots each at a mark 5, 20 and 50 m off, from the hip, down
## the sights, crouched and in first person; then 20 m off looking up and down, and while walking sideways.
##   worst  every shot is inside the pistol's own cone (its file's "spread", less when crouched or aimed)
##          and 5 cm of the crosshair
##   mean   the middle of the 30 is within 10 cm of it, or a quarter of the cone if that is more
##   guest  the same worst, and the host's hit is where the guest's own picture of the shot ended
## The shot leaves the body; the view is 0.5 m to the side of it and higher. So a wall's edge or a low wall
## near the player can stop a shot at a mark the crosshair is clear on. A line for each view says where.
##   mark   the crosshair then says so (core/player.gd shot_stopped, hud/crosshair.json "blocked"): over all
##          those edges up to 2 m ahead the mark is up when the shot stops short, and only then; it is never up
##          in the open; a person standing close by sets it like a wall; it does not flicker at the band's end
##   states ...and it goes when the player sits, is thrown down, climbs, swims or is downed (=states: that alone)
## A line with no verdict says what trying that line costs.
## `-- --host --map=base:region --pistolaim=look` is for the eye, with a window: it finds a real corner near the
## start of the map where the shot is stopped and the crosshair is clear, prints the place, and saves pictures of
## the mark up and down in .test/pistolaim/ (the game alone; no verdict but that it found one).
## Made fault, `--pistolaim-break=side`: the shot leaves half a metre to the side, parallel to the view;
## the worst and mean lines must FAIL. `--pistolaim-break=nocast`: the line is not tried, so the mark never
## comes up; the mark lines must FAIL. `--pistolaim-break=stays`: it is not taken down where nothing can be fired;
## the state lines must FAIL. Ends PISTOLAIM: PASS or FAIL (n) (PISTOLAIM_GUEST with a guest).

const SHOTS := 30
const GUEST_SHOTS := 12
const OVER := 300.0                 # the floor's height
const LANE := 40.0                  # metres between one mark's lane and the next
const WAYS := ["hip", "sights", "crouched", "first person"]
const FAR := [5.0, 20.0, 50.0]

var gun := "base:pistol"
var main: Node
var combat: Node
var me: Node3D
var part := ""
var side := false                   # the made fault
var failed := 0
var verdicts := 0
var guest := 0
var _fired: Array = []              # this player's shots, each with the view as it was in that very step
var _theirs := {}                   # number -> where the host's word of a guest's shot ended
var _told := {}                     # number -> [cell, crosshair's point, the guest's own end, cone]
var _open := 0                      # shots in the open with the mark down
var _seed := -1                     # the game's dice are set to this before each step a shot is awaited in: the same 30 spreads for every mark, every run
var _guest_go := false
var _guest_done := false


func run(m: Node, which: String = "") -> void:
	main = m
	combat = m.combat
	part = which
	process_physics_priority = -1000          # (the made fault moves the view before the player's own step)
	side = "--pistolaim-break=side" in OS.get_cmdline_user_args()
	var no_cast := "--pistolaim-break=nocast" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	me.stopped_off = no_cast
	Net.ui_open = false
	if me.cam == null:
		me.make_view()                        # (a headless copy makes none, and takes no clicks without)
	if part == "look":
		await _look_place()
		return
	_stage()
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("weapon_fired", func(info: Dictionary):
		if int(info.by) == me.peer_id:
			var s := _view()
			s["from"] = info.from
			s["end"] = info.ends[0] if info.has("ends") else info.from      # (a launcher's shell: tools/launcher_aim.gd)
			_fired.append(s)
		elif info.get("ends", []).size() > 0:
			_theirs[int(info.number)] = info.ends[0])
	if part == "guest":
		await _guest_part()
	elif part == "states":
		await _states()
	else:
		await _own_part()
	print("%s%s: %s (%d verdicts)" % [_title(), "_GUEST" if part == "guest" else "", "PASS" if failed == 0 else "FAIL (%d)" % failed, verdicts])
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _title() -> String:
	return "PISTOLAIM"


func _physics_process(_delta: float) -> void:
	if side and me != null and me.cam != null:
		me.cam.h_offset = -0.5
	if _seed >= 0:
		seed(_seed)


# --- the stage: the same on both machines ---

## A lane for each mark: the player's spot at its near end, the mark's plate across its far end.
func _stage() -> void:
	_box(Vector3(0, OVER - 0.5, 0), Vector3(500, 1, 200))
	for i in FAR.size():
		_box(_spot(i) + Vector3(0, 1.6, -FAR[i] - 0.15), Vector3(4, 3, 0.3))
	var up := _spot(3)                        # looking up at one plate and down, past the edge of a tower, at another
	_box(up + Vector3(0, -10.0, 0), Vector3(3, 20, 3))
	for tilt in [20.0, -20.0]:
		_box(_tilted(tilt), Vector3(4, 4, 0.3))
	_box(_spot(4) + Vector3(0, 2.0, -20.15), Vector3(60, 4, 0.3))
	_box(_spot(5) + Vector3(0, 2.0, -20.15), Vector3(8, 4, 0.3))        # and a wall's edge 1 m ahead of the last spot
	_box(_spot(5) + Vector3(0.2 - 2.0, 1.5, -1.15), Vector3(4, 3, 0.3))


func _spot(lane: int) -> Vector3:
	return Vector3((lane - 2) * LANE, OVER + (20.0 if lane == 3 else 0.0), 40)


func _tilted(tilt: float) -> Vector3:
	return _spot(3) + Vector3(0, 1.6, 0) + Vector3(0, sin(deg_to_rad(tilt)), -cos(deg_to_rad(tilt))) * 20.0


func _box(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at
	return body


# --- the host's own pistol ---

func _own_part() -> void:
	await _wait(0.4)
	for way in WAYS:
		for i in FAR.size():
			await _take(way, _spot(i), _spot(i) + Vector3(0, 1.6, -FAR[i]))
			_judge("%s, %.0f m" % [way, FAR[i]], await _volley(SHOTS))
	for tilt in [20.0, -20.0]:
		await _take("hip", _spot(3), _tilted(tilt) + Vector3(0, 0, 0.15))
		_judge("hip, 20 m, looking %s" % ("up" if tilt > 0.0 else "down"), await _volley(SHOTS))
	await _take("hip", _spot(4) + Vector3(-15, 0, 0), _spot(4) + Vector3(-15, 1.6, -20))
	Input.action_press("move_right")
	await _wait(0.3)
	var before := me.global_position
	var walked := await _volley(SHOTS)
	Input.action_release("move_right")
	_judge("hip, 20 m, walking %.1f m sideways" % before.distance_to(me.global_position), walked)
	_say(before.distance_to(me.global_position) > 3.0, "(it did walk)")
	_say(_open == SHOTS * (WAYS.size() * FAR.size() + 3), "in the open the crosshair says clear for every shot (%d)" % _open)
	print("PISTOLAIM      where an edge stops a shot at a mark 20 m off that the crosshair is clear on (its line, without the spread):")
	for way in WAYS:
		await _edges(way)
	await _somebody()
	await _steady_mark()
	await _states()
	_cost()


## Stand somewhere, in one of the four ways, with the crosshair on a point.
func _take(way: String, at: Vector3, to: Vector3) -> void:
	me.first_person = way == "first person"
	me._update_camera()
	if me.weapon != gun:
		me.weapon = gun
	me.aim_test = 1.0 if way == "sights" else 0.0
	me.stance = "crouch" if way == "crouched" else ""
	me.global_position = at + Vector3.UP * 0.02
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.pitch = 0.0
	await _wait(0.7)
	await _look(to)


## Turn as the mouse does (the body round, the view up and down) until the crosshair is on the point.
func _look(to: Vector3) -> void:
	for i in 14:
		await get_tree().physics_frame
		var v := _view()
		var want: Vector3 = to - v.eye
		me.rotate_y(atan2(-want.x, -want.z) - atan2(-v.look.x, -v.look.z))
		me.pitch = clampf(me.pitch + asin(want.normalized().y) - asin(v.look.y), -1.4, 1.2)
		me.pivot.rotation.x = me.pitch
	await _wait(0.1)


## The line through the crosshair, as this player's camera draws it.
func _view() -> Dictionary:
	if side:
		me.cam.h_offset = -0.5
	var mid: Vector2 = get_viewport().get_visible_rect().size * 0.5
	return {"eye": me.cam.project_ray_origin(mid), "look": me.cam.project_ray_normal(mid), "me": me.global_position, "steady": me.steadiness(), "stopped": me.shot_stopped}


## What the crosshair is on: the first thing on that line from beside the player on. {} for the sky.
func _on(v: Dictionary) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(v.eye, v.eye + v.look * 300.0)
	q.exclude = [me.get_rid()]
	return main.get_world_3d().direct_space_state.intersect_ray(q)


func _click(down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.position = get_viewport().get_visible_rect().size * 0.5
	e.global_position = e.position
	Input.parse_input_event(e)


## So many clicks, each its own shot. Every shot comes back with where the crosshair was ("on") and where it ended.
func _volley(count: int) -> Array:
	var out: Array = []
	for i in count:
		_fired.clear()
		combat._next_shot[me.peer_id] = 0.0
		me._next_fire = 0.0
		_seed = 4000 + i
		_click(true)
		for k in 10:
			await get_tree().physics_frame
			if not _fired.is_empty():
				break
		_seed = -1
		_click(false)
		await get_tree().physics_frame
		if not _fired.is_empty():
			var s: Dictionary = _fired[0]
			var hit := _on(s)
			s["on"] = hit.get("position", Vector3.INF)
			s["what"] = hit.get("collider")
			out.append(s)
	return out


func _judge(what: String, shots: Array) -> void:
	var worst := 0.0
	var sum := Vector3.ZERO
	var cone := 0.0
	var good := 0
	for s in shots:
		if s.on == Vector3.INF:
			continue
		good += 1
		cone = maxf(cone, _cone(s.on, s.me, s.steady))
		worst = maxf(worst, (s.end as Vector3).distance_to(s.on))
		sum += s.end - s.on
	var mean := (sum / maxf(1.0, good)).length()
	_say(good == SHOTS and worst <= cone + 0.05, "%s: %d shots, the worst %.3f m from the crosshair (the pistol's own cone is %.3f m there)" % [what, good, worst, cone])
	_say(good == SHOTS and mean <= maxf(0.10, cone * 0.25), "%s: their middle is %.3f m from it" % [what, mean])
	var marked := shots.filter(func(s): return s.stopped).size()
	if marked > 0:
		_say(false, "%s: nothing is in the way, and the crosshair said so for all but %d" % [what, marked])
	_open += shots.size() - marked


## How wide the pistol may throw a shot at this distance, on a flat plate met at this slant.
func _cone(on: Vector3, body: Vector3, steady: float) -> float:
	var line: Vector3 = on - body - Vector3.UP * me.shot_height()
	var slant := maxf(0.2, absf(line.normalized().z))
	return tan(deg_to_rad(float(combat.weapons[gun].get("spread", 0.0)) * steady)) * line.length() / slant


## No verdict: a wall's edge beside the player, or a low wall ahead, that the crosshair clears and the shot,
## which leaves the body, does not. Where such an edge can be, at each distance ahead, to 5 cm.
func _edges(way: String) -> void:
	var lane := _spot(4)
	await _take(way, lane, lane + Vector3(0.5, 1.6, -20.0))
	var file: Dictionary = combat.weapons[gun]
	var spread = file.get("spread", 0.0)
	file["spread"] = 0.0                      # (the line itself: with its spread, a shot within its cone of an edge goes either way)
	var wrong: Array = []
	var up := 0
	var down := 0
	for ahead in [0.6, 1.0, 2.0, 4.0, 8.0]:
		var said := "PISTOLAIM      %s, %.1f m ahead: " % [way, ahead]
		for low in [false, true]:
			var bad: Array = []
			var short := 0.0
			for step in 21:
				var edge: float = (0.82 if low else -0.28) + step * 0.05      # a low wall's top over the floor; a wall's end, metres to the right of the player's middle
				var wall := _box(lane + (Vector3(0, edge * 0.5, -ahead - 0.15) if low else Vector3(edge - 2.0, 1.5, -ahead - 0.15)), Vector3(6, edge, 0.3) if low else Vector3(4, 3, 0.3))
				await _wait(0.03)
				var got := await _volley(1)
				if got.is_empty():
					wrong.append("no shot")
				elif ahead <= 2.0:
					var struck: bool = (got[0].end as Vector3).distance_to(got[0].on) > 1.0
					up += int(struck and got[0].stopped)
					down += int(not struck and not got[0].stopped)
					if struck != got[0].stopped:
						wrong.append("%s %.2f at %.1f m: the shot %s, the mark %s" % ["top" if low else "edge", edge, ahead, "stops short" if struck else "gets there", "up" if got[0].stopped else "down"])
				if not got.is_empty() and got[0].what != wall and (got[0].end as Vector3).distance_to(got[0].on) > 1.0:
					bad.append(edge)
					short = maxf(short, (got[0].end as Vector3).distance_to(got[0].on))
				wall.queue_free()
				await get_tree().physics_frame
			var named := "a low wall's top" if low else "a wall's edge"
			if bad.is_empty():
				said += "%s nowhere%s" % [named, "." if low else "; "]
			else:
				said += "%s %.2f to %.2f m %s (the shot stops %.0f m short)%s" % [named, bad[0], bad.back(), "high" if low else "right of the body's middle", short, "." if low else "; "]
		print(said)
	file["spread"] = spread
	_say(wrong.is_empty() and down > 20 and up > (4 if way == "first person" else 20), "%s: up to 2 m ahead the mark is up when the shot stops short (%d) and down when it gets there (%d); wrong: %s" % [way, up, down, wrong])


## Somebody standing close: in front of the body and beside the crosshair's line, and then under the crosshair.
func _somebody() -> void:
	var lane := _spot(4)
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), lane + Vector3(-0.05, 0.95, -1.2)), "path": [lane + Vector3(-0.05, 0.95, -1.2)], "transient": true})
	who.health = 10000.0
	who.flees = false
	await _take("hip", lane, lane + Vector3(0.5, 1.6, -20.0))
	var beside := await _volley(1)
	var hit_them: bool = not beside.is_empty() and (beside[0].end as Vector3).distance_to(beside[0].on) > 1.0
	_say(hit_them and beside[0].stopped, "somebody 1.2 m ahead, beside the crosshair: the shot meets them (%s) and the mark is up (%s)" % [hit_them, not beside.is_empty() and beside[0].stopped])
	who.global_position = lane + Vector3(0.4, 0.95, -1.6)
	who.linear_velocity = Vector3.ZERO
	await _wait(0.1)
	await _look(who.global_position + Vector3(0, 0.3, 0))
	var on_them := await _volley(1)
	_say(not on_them.is_empty() and on_them[0].what == who and not on_them[0].stopped, "the crosshair on somebody close: no mark")
	who.queue_free()
	await _wait(0.1)


## The mark is up, and then the player does something in which nothing can be fired, each by the game's own way into
## it: it must go at once (within three steps), and not come back while it lasts.
func _states() -> void:
	var lane := _spot(4)
	for which in ["sitting down", "thrown to the ground", "climbing", "swimming", "downed"]:
		var bench: Node3D = null
		if which == "sitting down":
			bench = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(), lane + Vector3(0, 0.05, 3.0)), "transient": true})
			bench.freeze = true
		var low: bool = which == "climbing"
		var wall := _box(lane + (Vector3(0, 0.75, -0.75) if low else Vector3(-2.0, 1.5, -1.15)), Vector3(6, 1.5, 0.3) if low else Vector3(4, 3, 0.3))
		await _take("hip", lane, lane + Vector3(0.5, 1.6, -20.0))
		var up: bool = me.shot_stopped
		var there := false
		match which:
			"sitting down":
				me.weapon = ""
				there = me.sit("p:%s:0" % bench.name)
			"thrown to the ground":
				me.knock_down(Vector3(0, 1.0, 0))
				there = me.stance == "bail"
			"climbing":
				there = me.try_climb()
			"swimming":
				var wet: Vector3 = preload("res://core/buoyancy.gd").find_water(main.city, Vector3(me.global_position.x, 0, me.global_position.z), 3.0, 3000.0)
				if wet != Vector3.INF:
					me.global_position = wet + Vector3.DOWN * 1.2
				there = wet != Vector3.INF
			"downed":
				combat.bodies[me.peer_id] = preload("res://core/body_health.gd").fresh()
				preload("res://core/body_health.gd").go_down(combat.bodies[me.peer_id])
				combat._share()
				await get_tree().physics_frame
				there = me.downed_now()
		for i in 3:
			await get_tree().physics_frame
		var ups := 0
		var lasts := 0
		for i in 20:
			var on: bool = {"sitting down": me.seat != "", "thrown to the ground": me.stance == "bail", "climbing": not me._climb.is_empty(), "swimming": me._swim, "downed": me.downed_now()}[which]
			lasts += int(on)
			ups += int(on and me.shot_stopped)
			await get_tree().physics_frame
		_say(up and there and lasts > 5 and ups == 0, "%s with the mark up (%s): it goes (up in %d of %d steps of it)" % [which, up, ups, lasts])
		if which == "sitting down":
			me.unseat()
			bench.queue_free()
		if which == "downed":
			combat.heal(me.peer_id)
		wall.queue_free()
		var t := 0.0
		while t < 6.0 and (me.stance == "bail" or not me._climb.is_empty()):
			await _wait(0.1)
			t += 0.1
		me.weapon = gun
		me.global_position = lane + Vector3.UP * 0.02
		await _wait(0.4)


## The mark at the ends of the band: still while the player is still, and once up and once down walking past.
func _steady_mark() -> void:
	var lane := _spot(4)
	await _take("hip", lane, lane + Vector3(0.5, 1.6, -20.0))
	var blinks := 0
	for step in 80:
		var wall := _box(lane + Vector3((0.0 if step < 40 else 0.42) + (step % 40) * 0.002 - 2.0, 1.5, -1.15), Vector3(4, 3, 0.3))
		await _wait(0.05)
		var was: bool = me.shot_stopped
		for k in 12:
			await get_tree().physics_frame
			if me.shot_stopped != was:
				blinks += 1
				was = me.shot_stopped
		wall.queue_free()
		await get_tree().physics_frame
	_say(blinks == 0, "standing still with an edge anywhere within 4 cm of the band's ends, the mark does not blink (%d)" % blinks)
	var wall := _box(lane + Vector3(-2.0, 1.5, -1.15), Vector3(4, 3, 0.3))
	await _take("hip", lane + Vector3(-1.2, 0, 0), lane + Vector3(-1.2 + 0.5, 1.6, -20.0))
	Input.action_press("move_right")
	var drawn := [0]
	var count := func(): drawn[0] += 1
	main.crosshair.draw.connect(count)
	var changes := 0
	var was: bool = me.shot_stopped
	for k in 60:
		await get_tree().physics_frame
		if me.shot_stopped != was:
			changes += 1
			was = me.shot_stopped
	Input.action_release("move_right")
	await get_tree().process_frame
	main.crosshair.draw.disconnect(count)
	wall.queue_free()
	_say(changes == 2 and not was and drawn[0] >= 2, "walking out from behind a wall, the mark comes up once and goes once (%d changes), and the crosshair is drawn afresh each time (%d)" % [changes, drawn[0]])


## No verdict: what the line costs a step, in millionths of a second.
func _cost() -> void:
	var t := Time.get_ticks_usec()
	for i in 5000:
		me._would_stop()
	print("PISTOLAIM      trying the line costs %.1f microseconds a step here, high over the map (a step is 16,667)" % ((Time.get_ticks_usec() - t) / 5000.0))

# --- a real corner, for the eye ---

func _look_place() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(6.0)
	var home := me.global_position
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var ray := func(a: Vector3, b: Vector3) -> Dictionary:
		var q := PhysicsRayQueryParameters3D.create(a, b)
		q.exclude = [me.get_rid()]
		return space.intersect_ray(q)
	for ring in range(3, 70):
		for turn in range(0, 360, 6):
			var flat := home + Vector3(ring, 0, 0).rotated(Vector3.UP, deg_to_rad(turn))
			var floor_hit: Dictionary = ray.call(flat + Vector3.UP * 2.5, flat - Vector3.UP * 3.0)
			if floor_hit.is_empty() or not (floor_hit.collider is StaticBody3D):
				continue
			var at: Vector3 = floor_hit.position
			for yaw in range(0, 360, 15):
				var way := Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(yaw))
				var right := Vector3.RIGHT.rotated(Vector3.UP, deg_to_rad(yaw))
				var view: Vector3 = at + Vector3.UP * 1.6
				var far: Dictionary = ray.call(view + right * 0.5, view + right * 0.5 + way * 70.0)
				if far.is_empty() or view.distance_to(far.position) < 10.0:
					continue
				var met: Dictionary = ray.call(at + Vector3.UP * 1.4, far.position)
				if met.is_empty() or view.distance_to(met.position) > 1.7 or view.distance_to(met.position) < 0.7:
					continue
				if not ray.call(view, view + right * 0.8).is_empty() or not ray.call(view + right * 0.5, view + right * 0.5 - way * 4.5).is_empty():
					continue
				await _take("sights", at, far.position)
				if not me.shot_stopped:
					continue
				print("PISTOLAIM look: at %.1f, %.1f, %.1f, turned %.0f degrees: the crosshair is on something %.0f m off and the shot stops %.1f m ahead" % [at.x, at.y, at.z, rad_to_deg(me.rotation.y), view.distance_to(far.position), view.distance_to(met.position)])
				await _picture("1_sights_blocked")
				me.aim_test = 0.0
				await _wait(0.6)
				await _picture("2_hip_%s" % ("blocked" if me.shot_stopped else "clear"))
				me.global_position += right * 0.6
				me.aim_test = 1.0
				await _wait(0.6)
				await _picture("3_a_step_right_%s" % ("blocked" if me.shot_stopped else "clear"))
				print("PISTOLAIM look: PASS")
				get_tree().quit(0)
				return
	print("PISTOLAIM look: FAIL, no such corner within 70 m of the start")
	get_tree().quit(1)


func _picture(file: String) -> void:
	if DisplayServer.get_name() == "headless":
		print("PISTOLAIM look: (no window) %s" % file)
		return
	await RenderingServer.frame_post_draw
	var dir := ProjectSettings.globalize_path("res://.test/pistolaim")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
	print("PISTOLAIM look: saved .test/pistolaim/%s.png" % file)


# --- a guest's pistol ---

func _guest_part() -> void:
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != me.peer_id:
			guest = int(p.peer_id)
	_say(guest != 0, "a guest joined (after %.0f s)" % waited)
	if guest == 0:
		return
	me.global_position = _spot(4)             # (out of the lanes)
	await _wait(1.0)
	_go.rpc_id(guest)
	waited = 0.0
	while not _guest_done and waited < 120.0 and guest in multiplayer.get_peers():
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	_say(_guest_done, "the guest fired all its shots (%.0f s)" % waited)
	for way in WAYS:
		for far in FAR:
			var cell := "%s, %.0f m" % [way, far]
			var count := 0
			var worst := 0.0
			var apart := 0.0
			var cone := 0.0
			for number in _told:
				var t: Array = _told[number]
				if t[0] != cell or not _theirs.has(number):
					continue
				count += 1
				cone = maxf(cone, t[3])
				worst = maxf(worst, (_theirs[number] as Vector3).distance_to(t[1]))
				apart = maxf(apart, (_theirs[number] as Vector3).distance_to(t[2]))
			_say(count == GUEST_SHOTS and worst <= cone + 0.05, "guest, %s: %d of its shots hit on the host, the worst %.3f m from the guest's crosshair (cone %.3f m)" % [cell, count, worst, cone])
			_say(count == GUEST_SHOTS and apart <= 0.05, "guest, %s: the host's hit is %.3f m at most from where the guest saw it" % [cell, apart])
	var met := 0
	var marks := 0
	var clear := 0
	for number in _told:
		var t: Array = _told[number]
		if t[0] == "edge":
			met += int(_theirs.has(number) and (_theirs[number] as Vector3).distance_to(t[2]) <= 0.05 and (_theirs[number] as Vector3).distance_to(t[1]) > 1.0)
			marks += int(t[4])
		else:
			clear += int(not t[4])
	_say(met == 3 and marks == 3, "guest, a wall's edge 1 m ahead: the host stops all 3 shots in the wall where the guest saw it (%d), and the guest's crosshair said so (%d)" % [met, marks])
	_say(clear == GUEST_SHOTS * WAYS.size() * FAR.size(), "guest, in the open: its crosshair said clear for every shot (%d)" % clear)


@rpc("authority", "reliable")
func _go() -> void:
	_guest_go = true


@rpc("any_peer", "reliable")
func _tell(number: int, cell: String, on: Vector3, end: Vector3, cone: float, stopped: bool) -> void:
	if multiplayer.is_server():
		_told[number] = [cell, on, end, cone, stopped]


@rpc("any_peer", "reliable")
func _finished() -> void:
	if multiplayer.is_server():
		_guest_done = true


func _guest_half() -> void:
	var waited := 0.0
	while not _guest_go and waited < 120.0 and _joined():
		await _wait(0.25)
		waited += 0.25
	var sent := 0
	var cells: Array = []
	for way in WAYS:
		for i in FAR.size():
			cells.append([way, "%s, %.0f m" % [way, FAR[i]], _spot(i), _spot(i) + Vector3(0, 1.6, -FAR[i]), GUEST_SHOTS])
	cells.append(["hip", "edge", _spot(5), _spot(5) + Vector3(0.5, 1.6, -20.0), 3])
	for cell in cells:
		if not _guest_go or not _joined():
			break
		await _take(cell[0], cell[2], cell[3])
		await _wait(0.5)                  # (the host has heard where it stands and how it aims)
		for n in int(cell[4]):
			var last: int = int(combat.last_own_shot.get("number", 0))
			_click(true)
			for k in 30:
				await get_tree().physics_frame
				if int(combat.last_own_shot.get("number", 0)) != last:
					break
			_click(false)
			var s: Dictionary = combat.last_own_shot
			var v := _view()
			if int(s.get("number", 0)) != last:
				sent += 1
				var on: Vector3 = _on(v).get("position", Vector3.INF)
				_tell.rpc_id(1, int(s.number), cell[1], on, s.ends[0], _cone(on, v.me, v.steady), v.stopped)
			await _wait(0.32)             # (the pistol's own rate, which the host holds it to)
	if _joined():
		_finished.rpc_id(1)
	print("PISTOLAIM guest: %s (%d shots)" % ["done" if sent == WAYS.size() * FAR.size() * GUEST_SHOTS + 3 else "short", sent])
	while _joined() and waited < 200.0:
		await _wait(0.5)
		waited += 0.5
	get_tree().quit(0)


func _joined() -> bool:
	return multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


# --- small things ---

func _say(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("%s %s %s" % [_title(), "ok  " if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
