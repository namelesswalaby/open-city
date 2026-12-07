extends Node
## Check: people on a moving train walk at the car's pace, not the world's (item 173; walaby,
## 2026-12-07 13:40, watching a guest ride: "When riding the train, NPCs and players are running
## really fast in place."). The host alone:
##     -- --host --ridestride --port=24611
## Six real metro cars (core/trains.gd's _make_car), coupled and posed round a 300 m bend high
## over the map as tools/train_walk.gd does. Three bodies are watched, each wearing a figure
## (core/figure.gd), whose walk cycle (its `_stroke`, wound on by stride()) is read every frame:
##   host    the host's own player, standing, walking (5 m/s) and running (8.5 m/s) along car 0
##   drawn   a body drawn as a guest draws the host (the car it says it is aboard, times its place
##           in that car's space, every frame: core/aboard.gd), with its own `aboard`
##   npc     a real person (base:pedestrian) aboard car 2 (core/npc.gd "aboard"), standing, then
##           its place in the car moved at 1.5 m/s and at its run_speed, as the host does a
##           frightened rider
## Each does its three paces first in the cars standing still, then with the train at 15, 30 and
## 40 m/s (the old fault shows two ways: under 30 m/s the legs race, the world's speed taken for a
## stride; over it they freeze, taken for a teleport). Verdicts (each pace's cycle rate, radians a
## second, at speed against at rest):
##   R0 measured  at rest the cycle is still standing, and faster running than walking (the
##                measure means something)
##   R1 host      at each speed each pace within 10% of its rate at rest (standing: under 0.5 rad/s)
##   R2 drawn     the same, for the body a guest draws
##   R3 npc       the same, for the person aboard
## Made fault: --ridestride-break (core/figure.gd break_world: the walk measured in the world, as
## before item 173): R1, R2 and R3 FAIL. Headless, a figure draws no limbs, so this calls each
## figure's stride() itself every frame (with a window the figures do it). Ends with RIDESTRIDE:
## PASS or FAIL.

const Aboard := preload("res://core/aboard.gd")
const Figure := preload("res://core/figure.gd")

const AT := Vector3(300.0, 430.0, 300.0)    # the bend's middle: high over the map, away from tools/train_walk.gd's
const R := 300.0
const SPEEDS := [15.0, 30.0, 40.0]         # the train's speeds measured at, m/s (40: the Quarry Branch)
const ACCEL := 3.0
const CARS := 6
const HOLD := 1.0                           # seconds at a speed before its paces
const SETTLE := 0.5                         # seconds into a pace before measuring
const MEASURE := 1.6                        # seconds measured
const BAR := 0.10                           # at speed within 10% of at rest
const STAND_BAR := 0.5                      # standing: under this, rad/s
const NPC_WALK := 1.5

var main: Node
var me: Node3D
var car: Dictionary
var cars: Array = []
var along := 0.0                            # metres the train's middle has gone
var v_now := 0.0                            # its speed
var target := 0.0                           # the speed it is going to
var failed := 0
var drawn: Node3D                           # the body a guest would draw of the host
var npc: Node3D
var npc_v := 0.0                            # its pace along its car, m/s (+z)
var watch := {}                             # who -> {fig, last, sum, time, on}
var headless := false


func _ready() -> void:
	name = "RideStrideCheck"
	process_physics_priority = -100           # the cars move before the players do


func run(m: Node) -> void:
	main = m
	headless = DisplayServer.get_name() == "headless"
	if "--ridestride-break" in OS.get_cmdline_user_args():
		Figure.break_world = true
		print("RIDESTRIDE: made fault: the walk measured in the world's space (as before item 173)")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	var trains: Node = main.trains
	car = trains._car_of({"car": "base:metro_car"})
	var plate := StaticBody3D.new()
	var ps := CollisionShape3D.new()
	var pb := BoxShape3D.new()
	pb.size = Vector3(2.0 * R + 200.0, 1.0, 2.0 * R + 200.0)
	ps.shape = pb
	plate.add_child(ps)
	main.add_child(plate)
	plate.global_position = AT + Vector3(0, -0.5, 0)
	for k in CARS:
		var body: AnimatableBody3D = trains._make_car(car, k < CARS - 1, k > 0)
		body.name = "RideStride_%d" % k
		main.add_child(body)
		cars.append(body)
	_pose()
	# The body a guest draws: a node with `aboard`, as a player has, and a figure.
	var gs := GDScript.new()
	gs.source_code = "extends Node3D\nvar aboard := \"\"\n"
	gs.reload()
	drawn = Node3D.new()
	drawn.set_script(gs)
	drawn.name = "RideStrideDrawn"
	main.add_child(drawn)
	var df: Node3D = Figure.new()
	if not df.build("base:person", {}):
		df.free()
		_verdict("R0 measured", false, "no base:person figure to watch")
		_end()
		return
	drawn.add_child(df)
	# The person aboard car 2, as core/trains.gd puts one there.
	var floor_y := Aboard.inside_of(cars[2]).position.y
	var npc_at := Vector3(0.55, floor_y, -float(car["length"]) / 2.0 + 1.5)
	npc = main.spawn_entity({"id": "base:pedestrian", "xform": cars[2].global_transform * Transform3D(Basis.IDENTITY, npc_at + Vector3.UP * 0.95),
		"path": [], "pick": 4242, "aboard": String(cars[2].name), "aboard_at": npc_at, "aboard_yaw": PI})
	await get_tree().physics_frame
	var host_fig: Node3D = me.get("figure")
	var npc_fig: Node3D = npc.get("figure") if npc != null else null
	if host_fig == null or npc_fig == null:
		_verdict("R0 measured", false, "a figure is missing: host %s, person %s" % [host_fig != null, npc_fig != null])
		_end()
		return
	watch = {"host": {"fig": host_fig}, "drawn": {"fig": df}, "npc": {"fig": npc_fig}}
	var rest := await _paces("at rest")
	var goings := []
	for v in SPEEDS:
		target = v
		while absf(v_now - target) > 0.01:
			await get_tree().physics_frame
		var held := 0.0
		while held < HOLD:
			await get_tree().physics_frame
			held += get_physics_process_delta_time()
		goings.append(await _paces("at %.0f m/s" % v))
	var ok0: bool = rest["host"][0] < STAND_BAR and rest["host"][2] > rest["host"][1] * 1.2 and rest["host"][1] > 3.0 \
		and rest["npc"][0] < STAND_BAR and rest["npc"][2] > rest["npc"][1] * 1.2 and rest["npc"][1] > 1.0
	_verdict("R0 measured", ok0, "at rest, rad/s stand/walk/run: host %s, drawn %s, person %s" % [_fmt(rest["host"]), _fmt(rest["drawn"]), _fmt(rest["npc"])])
	var n := 1
	for who in ["host", "drawn", "npc"]:
		var a: Array = rest[who]
		var ok := true
		var say := []
		for j in SPEEDS.size():
			var b: Array = goings[j][who]
			ok = ok and float(b[0]) < STAND_BAR
			for i in [1, 2]:
				ok = ok and absf(float(b[i]) - float(a[i])) <= BAR * float(a[i])
			say.append("%.0f m/s %s" % [SPEEDS[j], _fmt(b)])
		_verdict("R%d %s" % [n, who], ok, "rad/s stand/walk/run %s, against at rest %s (each within %d%%, standing under %.1f)" % [", ".join(say), _fmt(a), int(BAR * 100), STAND_BAR])
		n += 1
	_end()


func _end() -> void:
	Input.action_release("sprint")
	print("RIDESTRIDE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


func _fmt(a: Array) -> String:
	return "%.2f/%.2f/%.2f" % [a[0], a[1], a[2]]


func _verdict(what: String, ok: bool, detail: String) -> void:
	if not ok:
		failed += 1
	print("RIDESTRIDE %s: %s (%s)" % [what, "pass" if ok else "FAIL", detail])


## The three paces, each body's cycle rate in each: {who: [stand, walk, run]}.
func _paces(when: String) -> Dictionary:
	var out := {"host": [], "drawn": [], "npc": []}
	for pace in ["stand", "walk", "run"]:
		_place(cars[0], Vector3(0, 0.05, float(car["length"]) / 2.0 - 1.2))
		_place_npc()
		me.auto_move = false
		Input.action_release("sprint")
		npc_v = 0.0
		for i in 10:
			await get_tree().physics_frame
		if pace != "stand":
			me.auto_move = true
			npc_v = NPC_WALK
		if pace == "run":
			Input.action_press("sprint")
			npc_v = float(npc.get("run_speed"))
		var clock := 0.0
		while clock < SETTLE:
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
		for who in watch:
			watch[who]["sum"] = 0.0
			watch[who]["time"] = 0.0
			watch[who]["on"] = true
		clock = 0.0
		while clock < MEASURE:
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
		for who in watch:
			watch[who]["on"] = false
			out[who].append(float(watch[who]["sum"]) / maxf(float(watch[who]["time"]), 0.001))
		print("RIDESTRIDE %s, %s: host %.2f rad/s (speed %.2f, aboard '%s'), drawn %.2f, person %.2f (speed %.2f)" % [when, pace,
			out["host"][-1], float(watch["host"]["fig"].speed), me.aboard, out["drawn"][-1], out["npc"][-1], float(watch["npc"]["fig"].speed)])
		me.auto_move = false
		Input.action_release("sprint")
		npc_v = 0.0
	return out


func _place(body: Node3D, at: Vector3) -> void:
	me.global_position = body.global_transform * at
	me.rotation.y = Aboard.yaw_of(body.global_basis)
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")


func _place_npc() -> void:
	if npc != null:
		npc.aboard_at.z = -float(car["length"]) / 2.0 + 1.5
		npc.aboard_yaw = PI


# --- the train ---

func _physics_process(delta: float) -> void:
	if cars.is_empty():
		return
	v_now = move_toward(v_now, target, ACCEL * delta)
	along += v_now * delta
	_pose()
	if npc != null and is_instance_valid(npc) and npc_v != 0.0:
		var box := Aboard.inside_of(cars[2])
		npc.aboard_at.z = minf(npc.aboard_at.z + npc_v * delta, box.end.z - 0.5)
		npc.aboard_yaw = PI                    # (facing +z, the way it goes)


func _process(delta: float) -> void:
	if drawn == null or me == null:
		return
	# Drawn as a guest draws the host: the car it is aboard, times its place in that car's space.
	var c: Node3D = Aboard.find(get_tree(), str(me.aboard))
	drawn.set("aboard", str(me.aboard))
	if c != null:
		drawn.global_transform = c.global_transform * Transform3D(Basis(Vector3.UP, float(me.aboard_yaw)), me.aboard_at)
	else:
		drawn.global_transform = me.global_transform
	for who in watch:
		var w: Dictionary = watch[who]
		var f: Node3D = w["fig"]
		if not is_instance_valid(f):
			continue
		var was := float(f.get("_stroke"))
		if headless:
			f.stride(delta)
		var d := fposmod(float(f.get("_stroke")) - was, TAU * 100.0)
		if w.get("on", false):
			w["sum"] = float(w["sum"]) + d
			w["time"] = float(w["time"]) + delta


## As tools/train_walk.gd (and core/trains.gd's car_transform): car k on its two bogies' points.
func _pose() -> void:
	var step := float(car["length"]) + float(car["gap"])
	var bogie := float(car["length"]) * 0.35
	for k in cars.size():
		var mid := along + (k - (CARS - 1) / 2.0) * step
		var pf := _point(mid + bogie)
		var pb := _point(mid - bogie)
		cars[k].global_transform = Transform3D(Basis.looking_at((pf - pb).normalized(), Vector3.UP), (pf + pb) / 2.0)


func _point(s: float) -> Vector3:
	var a := s / R
	return AT + Vector3(R * cos(a), 0.0, R * sin(a))
