@tool
extends Node3D
## In a block or station scene (item 352, South Ditch's lift): a lift car that goes up and down a shaft between two
## landings, with a sliding glass door at each landing that is shut (and solid) unless the car stands there. Put the
## node at the bottom landing's floor, in the shaft's middle; the top landing is `travel` metres above it. The shaft,
## its walls and the box at the top are the scene's own models (art/metro_station.py station_lift); this node stands
## the car's model (`car_model`, its zero on its floor's top in its middle) on a moving body it makes solid with
## boxes, and a door's model (`door_model`, its zero at its foot's middle, its width across z) at each landing.
##
## The car keeps a timetable read from the clock, as core/blocks/turn.gd's wheels do, so every copy of the game has it
## at the same height without a word over the network: the trains' clock (core/trains.gd now(), the host's, which a
## guest learns), or this machine's own until that is known. It waits `dwell` seconds at the bottom with its door
## open, rises, waits at the top, comes down. No call buttons on that one: you wait for it, as for a train.
##
## `on_call` (item 793, an office lobby's lift): no timetable. The car waits at the landing it was last sent to and
## answers the use key: pressed at a landing's call button (`button`, beside that landing's door) it comes there and
## opens; pressed inside, it goes to the other landing. It answers at every hour, whatever the floors' hours are (the
## lobby's board, core/blocks/board.gd, says which floors are shut): a press is never met with nothing, and the
## pressed button lights at once on the presser's machine. The host decides: a guest's press is sent to it, and the
## run it starts is shared (Net.shared "lift:<the node's path>": {from, to, at}, `at` on the trains' clock), so
## every machine has the car at the same height with nothing else sent. A press while the car moves is kept and
## answered when it stops.
##
## Item 797, a tall outdoor lift (a bridge's pavement down to a park, 26 m; tools/tall_lift.gd): `kind` names a file
## in a mod's lifts/ folder (mods/base/lifts/README.md) whose numbers replace the node's. On call, a car sent away
## first shuts the door it stands at (the run's `c`, the moment it is shut) and sets off after; while that door
## shuts the host looks in the doorway, and if anyone or anything is in it (a player, a person, a body) the door opens
## again and the car stays, the press kept until the doorway is clear (`holds` counts it). `stays_open`: the door at
## the car's landing stays open while the car stands there, so it never shuts on anyone of itself. `car_gate`: the
## car's open side is solid unless it stands at an open landing, for a car out in the air with no shaft round it.

## How far the top landing is above the bottom one, metres.
@export var travel := 6.4
## Its speed at the middle of a run is 1.5 times this (it eases in and out), metres a second.
@export var speed := 1.0
## How long it stands at each landing, seconds (its door opens and shuts within this).
@export var dwell := 8.0
## How long a door takes to slide open or shut, seconds.
@export var door_seconds := 1.0
## The car's outside: across (x), high (y), along (z), metres. It is open on its -x side.
@export var car_size := Vector3(2.4, 2.5, 2.6)
## Where the landing doors stand across (x) from the shaft's middle, and how wide and high they are.
@export var door_x := -1.58
@export var door_width := 1.2
@export var door_height := 2.3
## No timetable: the car comes when called (item 793; above).
@export var on_call := false
## Where a landing's call button is from the middle of that landing's door at its foot (x across, y up, z along), metres.
@export var button := Vector3(-0.3, 1.1, 0.95)
## Item 797: the door at the car's landing stays open while it stands there (no dwell); on call only.
@export var stays_open := false
## Item 797: the car's open side is solid while it is not standing at an open landing.
@export var car_gate := false
## Item 797: the name of a file in a mod's lifts/ folder ("base:bridge_park") whose numbers this node takes.
@export var kind := ""
## Item 808: the car opens at its back (+x) too, at the top landing, onto a second door there (a lift you walk through: in
## at the bottom, out on the far side at the top). Off: the back is solid and no second door stands, as for every lift before.
@export var back_door := false
## Item 797, run 3: after a run, how long the car stands with its door fully open before it answers a call from the other
## landing (a press kept while it moved, or one made as it arrives), so its riders can step out first, seconds.
@export var alight := 3.0
@export var car_model: PackedScene
@export var door_model: PackedScene

var car: AnimatableBody3D
## Each landing door: {body, shape, leaf, level (0 bottom, 1 top)}.
var doors: Array = []
## tools/station.gd --station-break=liftdoor: the doors stay open whatever the car does (a walker falls down the shaft).
var doors_stuck_open := false
## On call: the run the car is on or last made {from, to, at} (the host's, shared).
var run := {"from": 0, "to": 0, "at": -1000.0}
## On call: presses made on this machine, and those the host has answered (for the checks).
var presses := 0
var answered := 0
## tools/lobby.gd --lobby-break=deaf: the host takes no press (the lift shut with the floors; the check must FAIL).
var deaf := false
## tools/lobby.gd --lobby-break=frozen: the clock still runs the timetable, but the car, its door leaves and their
## colliders are never moved (the check reads the real bodies, not the clock's sums, so it must FAIL).
var frozen := false
var _queued := -1
## Item 797: doors opened again for someone in the doorway (host), what was there last, and the made fault
## --tall-lift-break=blind (the host never looks in the doorway: tools/tall_lift.gd must FAIL).
var holds := 0
var held_by := ""
var blind := false
## tools/tall_lift.gd --tall-lift-break=hasty: a kept call is answered the moment the car stops (the rider is carried back).
var hasty := false
var _requeued := false
var _gate: CollisionShape3D
var _back: CollisionShape3D
## Item 808: the top landing's back door {body, shape, leaf} (made only with `back_door`).
var back: Dictionary = {}
var _lit := [0.0, 0.0]         # each landing's button: lit until this (this machine's seconds)
var _buttons: Array = []       # each landing's button mesh
var _button_on: StandardMaterial3D
var _button_off: StandardMaterial3D
const LEAD := 0.3              # a run starts this long after the press, so a guest is not shown it late


func _ready() -> void:
	if kind != "" and not Engine.is_editor_hint():
		_read_kind()
	car = AnimatableBody3D.new()
	car.name = "Car"
	add_child(car)
	if car_model != null:
		car.add_child(car_model.instantiate())
	var w := car_size.x
	var h := car_size.y
	var l := car_size.z
	_box(car, Vector3(0, -0.06, 0), Vector3(w, 0.12, l))                        # the floor
	_back = _box(car, Vector3(w * 0.5 - 0.03, h * 0.5, 0), Vector3(0.06, h, l))   # the back (+x)
	_box(car, Vector3(0, h * 0.5, -l * 0.5 + 0.03), Vector3(w, h, 0.06))        # the sides
	_box(car, Vector3(0, h * 0.5, l * 0.5 - 0.03), Vector3(w, h, 0.06))
	_box(car, Vector3(0, h - 0.04, 0), Vector3(w, 0.08, l))                     # the roof
	if car_gate:
		_gate = _box(car, Vector3(-w * 0.5 + 0.03, h * 0.5, 0), Vector3(0.06, h, l))   # the open side, while away
	for level in 2:
		var body := StaticBody3D.new()
		body.name = "Door%d" % level
		body.position = Vector3(door_x, travel * level, 0)
		add_child(body)
		var shape := _box(body, Vector3(0, door_height * 0.5, 0), Vector3(0.1, door_height, door_width))
		var leaf: Node3D = door_model.instantiate() if door_model != null else Node3D.new()
		body.add_child(leaf)
		doors.append({"body": body, "shape": shape, "leaf": leaf, "level": level})
	if back_door:
		var bb := StaticBody3D.new()
		bb.name = "BackDoor"
		bb.position = Vector3(-door_x, travel, 0)
		add_child(bb)
		var bshape := _box(bb, Vector3(0, door_height * 0.5, 0), Vector3(0.1, door_height, door_width))
		var bleaf: Node3D = door_model.instantiate() if door_model != null else Node3D.new()
		bleaf.rotation.y = PI
		bb.add_child(bleaf)
		back = {"body": bb, "shape": bshape, "leaf": bleaf}
	if on_call:
		_make_buttons()
		if not Engine.is_editor_hint():
			add_to_group("offer_providers")
	_place(now())


func _box(parent: Node3D, at: Vector3, size: Vector3) -> CollisionShape3D:
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	cs.position = at
	parent.add_child(cs)
	return cs


## The clock the timetable is read from: the trains' (the host's, shared) once known, else this machine's.
func now() -> float:
	if not Engine.is_editor_hint() and is_inside_tree():
		var main: Node = get_tree().root.get_node_or_null("Main")
		var trains: Node = main.get("trains") if main != null else null
		if trains != null and trains.has_method("clock_known") and trains.clock_known():
			return float(trains.now())
	return Time.get_ticks_usec() / 1000000.0


func move_seconds() -> float:
	return travel / maxf(speed, 0.01)


func cycle() -> float:
	return 2.0 * (dwell + move_seconds())


## The car's floor over the bottom landing at clock time t, metres.
func height_at(t: float) -> float:
	if on_call:
		var from := float(run["from"])
		var to := float(run["to"])
		var q := t - float(run["at"])
		if q <= 0.0:
			return travel * from
		return travel * lerpf(from, to, smoothstep(0.0, 1.0, q / maxf(_run_seconds(), 0.01)))
	var p := fposmod(t, cycle())
	var mv := move_seconds()
	if p < dwell:
		return 0.0
	p -= dwell
	if p < mv:
		return travel * smoothstep(0.0, 1.0, p / mv)
	p -= mv
	if p < dwell:
		return travel
	p -= dwell
	return travel * (1.0 - smoothstep(0.0, 1.0, p / mv))


## How open the door at a landing (0 bottom, 1 top) is at clock time t: 0 shut to 1 open.
func open_at(t: float, level: int) -> float:
	if on_call:
		if run.has("c") and int(run["from"]) == level and int(run["to"]) != level and t < float(run["c"]):
			return clampf((float(run["c"]) - t) / maxf(door_seconds, 0.01), 0.0, 1.0)     # shutting before it goes
		if int(run["to"]) != level:
			return 0.0
		var q := t - float(run["at"]) - _run_seconds()
		if q < 0.0 or (q > dwell and not stays_open):
			return 0.0
		if stays_open:
			return clampf(q / maxf(door_seconds, 0.01), 0.0, 1.0)
		return clampf(minf(q, dwell - q) / maxf(door_seconds, 0.01), 0.0, 1.0)
	var p := fposmod(t, cycle()) - (0.0 if level == 0 else dwell + move_seconds())
	if p < 0.0 or p > dwell:
		return 0.0
	return clampf(minf(p, dwell - p) / maxf(door_seconds, 0.01), 0.0, 1.0)


## Seconds from clock time t until the door at a landing is next fully open (0 if it is now).
func until_open(t: float, level: int) -> float:
	var step := 0.1
	var waited := 0.0
	while waited < cycle() + 1.0:
		if open_at(t + waited, level) >= 1.0:
			return waited
		waited += step
	return INF


func _physics_process(_delta: float) -> void:
	if on_call and not Engine.is_editor_hint():
		var got = Net.shared.get(_key())
		if got is Dictionary:
			run = got
		if multiplayer.is_server() and not blind:
			_mind_doorway(now())
		if _queued >= 0 and multiplayer.is_server() and not moving(now()) and (_queued == int(run["to"]) or now() >= ready_at()):
			var level := _queued
			_queued = -1
			_take(level, _requeued)
			_requeued = false
		_light_buttons()
	_place(now())


# --- on call (item 793) ----------------------------------------------------------------------------

func _key() -> String:
	return "lift:%s" % str(get_path())


## Seconds the run in hand takes (none when it calls the car where it stands).
func _run_seconds() -> float:
	return 0.0 if int(run["from"]) == int(run["to"]) else move_seconds()


## Is the car on its way at clock time t?
func moving(t: float) -> bool:
	return t >= float(run.get("p", float(run["at"]) - LEAD)) and t < float(run["at"]) + _run_seconds()


## Item 797, run 3: the clock time from which the car may leave the landing it went to (its door fully open for
## `alight` seconds after the run); before then a call from the other landing is kept.
func ready_at() -> float:
	if hasty or int(run["from"]) == int(run["to"]):
		return -INF
	return float(run["at"]) + _run_seconds() + door_seconds + alight


## The landing the car stands at, or is bound for.
func bound_for() -> int:
	return int(run["to"])


## A press, on the presser's machine: for `level` (0 the bottom landing, 1 the top). The button lights here at
## once; the host takes it, a guest sends it to the host.
func press(level: int) -> void:
	presses += 1
	_lit[clampi(level, 0, 1)] = Time.get_ticks_msec() / 1000.0 + 1.5
	if multiplayer.multiplayer_peer == null or multiplayer.is_server():
		_take(level)
	else:
		_ask.rpc_id(1, level)


@rpc("any_peer", "call_remote", "reliable")
func _ask(level: int) -> void:
	if multiplayer.is_server():
		_take(level)


## Host: a press taken. At its landing already: the door opens again; else the car goes there. While it moves: kept.
func _take(level: int, kept := false) -> void:
	if deaf:
		return
	level = clampi(level, 0, 1)
	var t := now()
	if moving(t) or (level != int(run["to"]) and t < ready_at()):
		_queued = level                          # (kept: on its way, or its riders still stepping out)
		return
	if not kept:
		answered += 1                            # (a press kept for a doorway is counted once)
	var here := int(run["to"])
	var o := open_at(t, here)
	if level == here and o > 0.0:
		run = {"from": here, "to": here, "at": t - o * door_seconds}         # open already: it opens on from there
	elif level != here and o > 0.0:
		var c := t + LEAD + o * door_seconds                                 # item 797: the door shuts first
		run = {"from": here, "to": level, "at": c + 0.3, "c": c, "p": t}
	else:
		run = {"from": here, "to": level, "at": t + LEAD}
	Net.share(_key(), run)


## The longest a press can take, from the press to the door at the other landing fully open, seconds.
func trip_seconds() -> float:
	return LEAD + door_seconds + 0.3 + move_seconds() + door_seconds


## Host, item 797: a door shutting before its car goes, with anyone or anything in its doorway, opens again; the car
## stays, and the press is kept until the doorway is clear.
func _mind_doorway(t: float) -> void:
	if not run.has("c") or t >= float(run["c"]):
		return
	var level := int(run["from"])
	if doorway_clear(level):
		return
	holds += 1
	_queued = int(run["to"])
	_requeued = true
	var o := open_at(t, level)
	run = {"from": level, "to": level, "at": t - o * door_seconds}
	Net.share(_key(), run)


## Is the doorway at a landing (from just outside its door to the car's edge, the door's width and height) empty of
## every body that moves: a player, a person on foot, a body, a loose thing?
func doorway_clear(level: int) -> bool:
	if not is_inside_tree():
		return true
	var x0 := door_x - 0.25
	var x1 := -car_size.x * 0.5 + 0.1
	var bx := BoxShape3D.new()
	bx.size = Vector3(absf(x1 - x0), door_height - 0.2, door_width + 0.1)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = bx
	q.transform = global_transform * Transform3D(Basis.IDENTITY, Vector3((x0 + x1) * 0.5, travel * level + 0.15 + bx.size.y * 0.5, 0))
	var skip: Array[RID] = [car.get_rid()]
	for d: Dictionary in doors:
		skip.append((d["body"] as CollisionObject3D).get_rid())
	q.exclude = skip
	for hit: Dictionary in get_world_3d().direct_space_state.intersect_shape(q, 16):
		var c = hit.get("collider")
		if c is CharacterBody3D or c is RigidBody3D or c is PhysicalBone3D:
			held_by = str((c as Node).name)
			return false
	return true


## Item 797: the numbers from the lifts/ file `kind` names (mods/base/lifts/README.md says each).
func _read_kind() -> void:
	var d: Dictionary = Mods.data("lifts").get(kind, {})
	if d.is_empty():
		push_warning("lift: no lifts/ file %s" % kind)
		return
	for key: String in ["travel", "speed", "dwell", "door_seconds", "door_x", "door_width", "door_height"]:
		if d.has(key):
			set(key, float(d[key]))
	for key: String in ["car_size", "button"]:
		if d.get(key) is Array and (d[key] as Array).size() == 3:
			set(key, Vector3(float(d[key][0]), float(d[key][1]), float(d[key][2])))
	for key: String in ["on_call", "stays_open", "car_gate", "back_door"]:
		if d.has(key):
			set(key, bool(d[key]))


## Every machine: what the use key offers here: a landing's call button within reach, or the other landing from inside.
func offers_for(me: Node3D) -> Array:
	var out: Array = []
	if not on_call or me == null or car == null:
		return out
	var pos := me.global_position
	for level in 2:
		var b := to_global(Vector3(door_x, travel * level, 0) + button)
		if absf(pos.y - (b.y - 1.1)) < 1.2 and Vector2(pos.x - b.x, pos.z - b.z).length() < 1.8:
			out.append({"verb": "lift", "label": "Call the lift", "action": "use", "at": b, "thing": self, "do": press.bind(level)})
	var local := to_local(pos) - car.position
	if absf(local.x) < car_size.x * 0.5 and absf(local.z) < car_size.z * 0.5 and local.y > -0.6 and local.y < car_size.y:
		var other := 0 if height_at(now()) > travel * 0.5 else 1
		out.append({"verb": "lift", "label": "Up" if other == 1 else "Down", "action": "use", "at": car.global_position + Vector3.UP,
			"d": 0.0, "faced": true, "thing": self, "do": press.bind(other)})
	return out


## Is a landing's button lit on this machine (pressed just now, or the car on its way to that landing)?
func button_lit(level: int) -> bool:
	return Time.get_ticks_msec() / 1000.0 < float(_lit[level]) or (moving(now()) and bound_for() == level)


func _make_buttons() -> void:
	_button_on = StandardMaterial3D.new()
	_button_on.albedo_color = Color(1.0, 0.85, 0.5)
	_button_on.emission_enabled = true
	_button_on.emission = Color(1.0, 0.8, 0.4)
	_button_on.emission_energy_multiplier = 2.0
	_button_off = StandardMaterial3D.new()
	_button_off.albedo_color = Color(0.55, 0.55, 0.52)
	for level in 2:
		var m := MeshInstance3D.new()
		m.name = "Button%d" % level
		var mesh := BoxMesh.new()
		mesh.size = Vector3(0.04, 0.12, 0.12)
		m.mesh = mesh
		m.position = Vector3(door_x, travel * level, 0) + button
		m.material_override = _button_off
		add_child(m)
		_buttons.append(m)


func _light_buttons() -> void:
	for level in _buttons.size():
		(_buttons[level] as MeshInstance3D).material_override = _button_on if button_lit(level) else _button_off


func _place(t: float) -> void:
	if car == null or frozen:
		return
	car.position = Vector3(0, height_at(t), 0)
	if _gate != null:
		var lv := 1 if car.position.y > travel * 0.5 else 0          # (open with the landing's door it stands at)
		_gate.disabled = absf(car.position.y - travel * lv) < 0.02 and open_at(t, lv) > 0.5
	if back_door and not back.is_empty():
		var bo := open_at(t, 1)
		(back["leaf"] as Node3D).position = Vector3(0, 0, -door_width * 1.05 * bo)
		(back["shape"] as CollisionShape3D).disabled = bo > 0.5
		_back.disabled = absf(car.position.y - travel) < 0.02 and bo > 0.5      # the car's back opens with that door
	for d: Dictionary in doors:
		var open := 1.0 if doors_stuck_open else open_at(t, int(d["level"]))
		(d["leaf"] as Node3D).position = Vector3(0, 0, door_width * 1.05 * open)
		(d["shape"] as CollisionShape3D).disabled = open > 0.5
