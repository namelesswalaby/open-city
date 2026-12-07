extends Node
## Check: a train you can see out of and walk through (item 174; walaby, 2026-12-07 13:40: "the
## train car feels tight because you can't see out or go to the other cars"). The host alone:
##     -- --host --trainwalk --port=24611
## Six real metro cars (core/trains.gd's _make_car, from mods/base/trains/metro_car.json and its
## model), coupled as a train makes them (each inner end an open gangway, the two outer ends
## shut), run round a 300 m bend high over the map, set off from standing and held at 30 m/s.
## The player stands at the back of car 0 and walks (5 m/s) to the front of car 5, on into its
## shut end, then back to the back of car 0, steering only by its own facing. Verdicts:
##   W1 forward   it reaches the front of car 5, through the five gangways in order, and is never
##                outside the train (more than 0.3 m out of every car's inside) nor under its floor
##   W2 back      the same, back to car 0
##   W3 closed    walking on into car 5's front end and car 0's back end, it stays in the car
##   W4 carried   what every other machine draws (the car it says it is aboard, times its place in
##                that car's space: core/aboard.gd) is within 5 cm of where it is, every step, the
##                steps it passes from one car's frame to the next included; it is aboard each car
##                in turn (ten handovers), and its speed along the way stays the train's (no step
##                more than 1 m/s off it, against 30 m/s)
##   W5 window    a ray across car 2 at a window's height from its aisle reaches 3 m outside the
##                side (both sides, at every window), a ray under the sill does not, and the
##                model's glass is see-through (alpha under 1)
##   W6 ends      the model shows the shut gangway door only at the train's two ends and the open
##                gangway only between cars
## Made faults: --trainwalk-break=old: the cars as they were before item 174 (shut ends, solid
## sides, no model): every verdict FAILs. --trainwalk-before: riders carried before their own
## move, as before item 174 (core/aboard.gd): W3 FAILs, the body stopping 0.5 m short of the
## leading end and 0.15 m out through the trailing one (the physics engine puts a car where it
## is set only in the step after). Ends with TRAINWALK: PASS or FAIL.

const Aboard := preload("res://core/aboard.gd")

const AT := Vector3(-300.0, 420.0, 300.0)   # the bend's middle: high over the map, out of the city's way
const R := 300.0
const V := 30.0
const ACCEL := 3.0
const CARS := 6
const WALK_AT := 12.0                       # seconds after setting off (at full speed by 10 s)
const OUT_BAR := 0.3
const DRAW_BAR := 0.05
const SPEED_BAR := 1.0
const WALK_MOST := 5.0                      # the walk's speed (mods/base/movement/on_foot.json "walk")

var main: Node
var trains: Node
var me: Node3D
var car: Dictionary
var cars: Array = []
var t := 0.0
var started := false
var failed := 0
var broken := false


func _ready() -> void:
	name = "TrainWalkCheck"
	process_physics_priority = -100           # the cars move before the players do


func run(m: Node) -> void:
	main = m
	trains = main.trains
	broken = "--trainwalk-break=old" in OS.get_cmdline_user_args()
	trains.break_cars = broken
	if "--trainwalk-before" in OS.get_cmdline_user_args():
		Aboard.after_off = true          # (riders carried before their move, as before item 174: W3 must FAIL)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	car = trains._car_of({"car": "base:metro_car"})
	var plate := StaticBody3D.new()
	var ps := CollisionShape3D.new()
	var pb := BoxShape3D.new()
	pb.size = Vector3(2.0 * R + 200.0, 1.0, 2.0 * R + 200.0)
	ps.shape = pb
	plate.add_child(ps)
	main.add_child(plate)
	plate.global_position = AT + Vector3(0, -0.5, 0)
	var began := Time.get_ticks_usec()
	for k in CARS:
		var body: AnimatableBody3D = trains._make_car(car, k < CARS - 1 and not broken, k > 0 and not broken)
		body.name = "TrainWalk_%d" % k
		main.add_child(body)
		cars.append(body)
	print("TRAINWALK: %d cars made in %.1f ms%s" % [CARS, (Time.get_ticks_usec() - began) / 1000.0, " (made fault: the old cars)" if broken else ""])
	_pose()
	await _window()
	await _ends()
	# Into car 0 at its back (its +z end), facing car 1.
	_place(cars[0], Vector3(0, 0.05, float(car["length"]) / 2.0 - 1.2))
	for i in 30:
		await get_tree().physics_frame
	started = true
	while t < WALK_AT:
		await get_tree().physics_frame
	var fwd := await _walk(CARS - 1, -1.0, "forward")
	_verdict("W1 forward", fwd["ok"], fwd["say"])
	var c1 := await _push_on(CARS - 1, -1.0)
	var back := await _walk(0, 1.0, "back")
	_verdict("W2 back", back["ok"], back["say"])
	var c2 := await _push_on(0, 1.0)
	_verdict("W3 closed", c1["ok"] and c2["ok"], "into car 5's front end: %s; into car 0's back end: %s" % [c1["say"], c2["say"]])
	var hand: int = fwd["handovers"] + back["handovers"]
	var drawn := maxf(fwd["drawn"], back["drawn"])
	var sp := maxf(fwd["speed"], back["speed"])
	_verdict("W4 carried", hand == 2 * (CARS - 1) and drawn <= DRAW_BAR and sp <= SPEED_BAR,
		"%d handovers from one car's frame to the next (want %d); drawn by the aboard state at most %.3f m from the body (bar %.2f); speed along the way at most %.2f m/s off the train's %.0f (bar %.1f)"
		% [hand, 2 * (CARS - 1), drawn, DRAW_BAR, sp, V, SPEED_BAR])
	print("TRAINWALK: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


func _verdict(what: String, ok: bool, detail: String) -> void:
	if not ok:
		failed += 1
	print("TRAINWALK %s: %s (%s)" % [what, "pass" if ok else "FAIL", detail])


# --- the train ---

func _physics_process(delta: float) -> void:
	if cars.is_empty():
		return
	if started:
		t += delta
	_pose()


## Metres along the bend the train's middle has gone.
func _along() -> float:
	var ramp := V / ACCEL
	if t <= ramp:
		return 0.5 * ACCEL * t * t
	return 0.5 * ACCEL * ramp * ramp + V * (t - ramp)


func _point(s: float) -> Vector3:
	var a := s / R
	return AT + Vector3(R * cos(a), float(0.0), R * sin(a))


## As core/trains.gd's car_transform: car k's middle (k - 2.5) cars along from the train's, its
## -z looking along the way (towards car k + 1), set on its two bogies' points on the bend.
func _pose() -> void:
	var step := float(car["length"]) + float(car["gap"])
	var bogie := float(car["length"]) * 0.35
	for k in cars.size():
		var mid := _along() + (k - (CARS - 1) / 2.0) * step
		var pf := _point(mid + bogie)
		var pb := _point(mid - bogie)
		cars[k].global_transform = Transform3D(Basis.looking_at((pf - pb).normalized(), Vector3.UP), (pf + pb) / 2.0)


func _place(body: Node3D, at: Vector3) -> void:
	me.global_position = body.global_transform * at
	me.rotation.y = Aboard.yaw_of(body.global_basis)
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")


## The car whose inside holds the body (or the nearest), and how far out of it the body is.
func _where() -> Array:
	var best := -1
	var out := INF
	for k in cars.size():
		var d := Aboard.reach(cars[k], me.global_position + Vector3.UP * 0.1)
		if d < out:
			out = d
			best = k
	return [best, out]


## Walks (auto_move) towards the far end of car `goal`, steering by its facing along the car it
## is in (`dir` -1 towards car 5, +1 towards car 0), until it is 1.5 m from that car's end, or
## 40 s. Measures W1/W2 and W4's numbers on the way.
func _walk(goal: int, dir: float, what: String) -> Dictionary:
	var length := float(car["length"])
	var fl := float(car["floor"])
	var seen: Array = []
	var worst_out := 0.0
	var under := 0
	var drawn := 0.0
	var speed := 0.0
	var handovers := 0
	var last_aboard := str(me.aboard)
	var last_pos: Vector3 = me.global_position
	var last_mid := _along()
	var began := t
	me.auto_move = true
	var done := false
	while t - began < 40.0 and not done:
		await get_tree().physics_frame
		var w := _where()
		var k: int = w[0]
		worst_out = maxf(worst_out, w[1])
		var body: Node3D = cars[k]
		var local: Vector3 = body.global_transform.affine_inverse() * me.global_position
		if local.y < fl - 0.5:
			under += 1
		if seen.is_empty() or seen[-1] != k:
			seen.append(k)
		# steer: along the car, back towards its middle line
		var want := Vector3(-local.x * 0.6, 0, dir).normalized()
		me.rotation.y = Aboard.yaw_of(body.global_basis) + atan2(-want.x, -want.z)
		# W4: what the others draw, and the speed along the way
		var on := Aboard.find(get_tree(), str(me.aboard))
		if on != null:
			drawn = maxf(drawn, (on.global_transform * Vector3(me.aboard_at)).distance_to(me.global_position))
		if str(me.aboard) != last_aboard and last_aboard != "" and str(me.aboard) != "":
			handovers += 1
			print("TRAINWALK %s: handed from %s to %s at %.1f s (drawn %.3f m from the body)" % [what, last_aboard, me.aboard, t,
				(on.global_transform * Vector3(me.aboard_at)).distance_to(me.global_position) if on != null else -1.0])
		last_aboard = str(me.aboard)
		var dt := 1.0 / float(Engine.physics_ticks_per_second)
		var v_train := (_along() - last_mid) / dt
		var tangent := Vector3(-sin(_along() / R), 0, cos(_along() / R))
		var v_body := (me.global_position - last_pos).dot(tangent) / dt
		# (its own walk along the car adds up to WALK_MOST: what is beyond that is the train's carrying gone wrong)
		speed = maxf(speed, absf(v_body - v_train) - WALK_MOST)
		last_pos = me.global_position
		last_mid = _along()
		if k == goal and (local.z * dir) > length / 2.0 - 1.5:
			done = true
	me.auto_move = false
	var order_ok := seen == (range(0, CARS) if dir < 0.0 else range(CARS - 1, -1, -1))
	var ok := done and order_ok and worst_out <= OUT_BAR and under == 0
	return {"ok": ok, "drawn": drawn, "speed": maxf(speed, 0.0), "handovers": handovers,
		"say": "%s in %.1f s; cars in turn %s; at most %.2f m out of the train (bar %.1f); %d steps under the floor"
			% ["reached the end" if done else "did NOT reach the end of car %d" % goal, t - began, str(seen), worst_out, OUT_BAR, under]}


## Walks on for 2 s into the shut end of car `k`: still inside it after.
func _push_on(k: int, dir: float) -> Dictionary:
	var length := float(car["length"])
	me.auto_move = true
	var worst := 0.0
	var most := 0.0
	for i in 120:
		await get_tree().physics_frame
		var body: Node3D = cars[k]
		var local: Vector3 = body.global_transform.affine_inverse() * me.global_position
		me.rotation.y = Aboard.yaw_of(body.global_basis) + (0.0 if dir < 0.0 else PI)
		worst = maxf(worst, Aboard.reach(body, me.global_position + Vector3.UP * 0.1))
		most = maxf(most, local.z * dir)
		if i % 30 == 0:
			var q := PhysicsRayQueryParameters3D.create(body.global_transform * Vector3(0.8, 1.5, dir * 7.0), body.global_transform * Vector3(0.8, 1.5, dir * 11.0))
			q.exclude = [me.get_rid()]
			var hit := body.get_world_3d().direct_space_state.intersect_ray(q)
			print("TRAINWALK end wall seen by a ray at %.3f in the car's space (its inner face %.3f); the body at %.3f, on floor %s, aboard %s" % [
				(body.global_transform.affine_inverse() * Vector3(hit["position"])).z * dir if not hit.is_empty() else INF, float(car["length"]) / 2.0 - float(car["wall"]), local.z * dir, me.is_on_floor(), me.aboard])
	me.auto_move = false
	return {"ok": worst <= 0.05 and most < length / 2.0, "say": "%.2f m from the end's middle at most (the end at %.2f), %.2f m out of the car" % [most, length / 2.0, worst]}


# --- W5, W6: what can be seen through ---

func _window() -> void:
	for i in 5:                       # (a body set somewhere is put there by the physics engine in the step after)
		await get_tree().physics_frame
	var body: Node3D = cars[2]
	var fl := float(car["floor"])
	var width := float(car["width"])
	var sill := fl + float(car.get("window_sill", 0.85))
	var head := fl + float(car.get("window_head", 1.75))
	var space := (body as Node3D).get_world_3d().direct_space_state
	var through := 0
	var rays := 0
	var below_hit := 0
	var spans: Array = trains.window_spans(car)
	if spans.is_empty():
		spans = [[-1.0, 1.0]]
	for w: Array in spans:
		var z: float = (float(w[0]) + float(w[1])) / 2.0
		for side in [-1.0, 1.0]:
			rays += 1
			var from: Vector3 = body.global_transform * Vector3(0, (sill + head) / 2.0, z)
			var to: Vector3 = body.global_transform * Vector3(side * (width / 2.0 + 3.0), (sill + head) / 2.0, z)
			var q := PhysicsRayQueryParameters3D.create(from, to)
			q.exclude = [me.get_rid()]
			if space.intersect_ray(q).is_empty():
				through += 1
			var lo := PhysicsRayQueryParameters3D.create(body.global_transform * Vector3(0, fl + 0.4, z), body.global_transform * Vector3(side * (width / 2.0 + 3.0), fl + 0.4, z))
			lo.exclude = [me.get_rid()]
			if not space.intersect_ray(lo).is_empty():
				below_hit += 1
	var glass_alpha := 1.0
	var panes := 0
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(i)
			if src != null and src.resource_name == "glass":
				panes += 1
				var m := mi.get_surface_override_material(i)
				var c = m.get_shader_parameter("albedo") if m is ShaderMaterial else null
				glass_alpha = maxf(glass_alpha if panes > 1 else 0.0, (c as Color).a if c is Color else 1.0)      # (the most opaque)
	var ok := spans.size() > 0 and through == rays and below_hit == rays and panes > 0 and glass_alpha < 1.0
	_verdict("W5 window", ok, "%d of %d rays at a window's height reach 3 m outside, %d of %d under the sill stop at the wall; %d glass surfaces, the most opaque alpha %.2f"
		% [through, rays, below_hit, rays, panes, glass_alpha])


func _ends() -> void:
	var good := 0
	var wrong: Array = []
	for k in cars.size():
		var body: Node3D = cars[k]
		var want_open := [k < CARS - 1, k > 0]
		for e in 2:
			var tag: String = ["a", "b"][e]
			var door := body.find_child("gangway_door_" + tag, true, false) as Node3D
			var way := body.find_child("gangway_" + tag, true, false) as Node3D
			if door != null and way != null and door.visible == not want_open[e] and way.visible == want_open[e]:
				good += 1
			else:
				wrong.append("%d%s" % [k, tag])
	_verdict("W6 ends", wrong.is_empty(), "%d of %d car ends show the right part (a shut door at the train's two ends, the open gangway between cars)%s"
		% [good, 2 * CARS, (": wrong " + ", ".join(wrong.slice(0, 4))) if not wrong.is_empty() else ""])
