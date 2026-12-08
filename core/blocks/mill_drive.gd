extends Node3D
## In a block scene: a water mill's drive (item 154; the mill's is "MillDrive" in
## mods/base/blocks/mill.tscn). walaby, 2026-12-07, how the real mill worked: water through a
## gate in the dam spun the wheel in the basement, the wheel a big upright pole with a belt
## round it, and the belt the millstones on the floor above.
##
## The drive turns the parts it finds by their names, within `reach` of this node, anywhere in
## the block (in the PC's models or as nodes of the scene): `mill_gate` (lifted by the sluice's
## opening), `mill_wheel`, `mill_shaft`, `mill_stone_runner` (each turned about an axis of its
## own at its rpm), `mill_belt` (its surface scrolls: the uv offset of its meshes' materials).
## A name may carry a copy's number ("mill_shaft_001", "mill_shaft.001"). A part that is not
## there is skipped: the drive works with any of them, or none.
##
## Everything follows the sluice with the same id (core/sluice.gd, the lever is
## core/blocks/sluice.gd): the gate opens over gate_seconds, the flow through it brings the
## wheel up to speed over up_seconds and lets it coast down over down_seconds, and the shaft
## and stones go as the wheel goes. Every angle is a part's rpm times the drive's "run", which
## core/sluice.gd's drive_at() works out from the host's flips and the host's clock, so a guest
## sees each part where the host does; nothing is sent while it turns.
##
## Two sounds, on the Ambience bus, faded and lowered in pitch with the speed and stopped at rest
## (nothing sounds with the sluice shut once it stands): the stones grinding, at the runner
## (or `grind_at`), and the belt's slap, at the belt (or `belt_at`, in the basement). Swap
## either file for a recording of the same name (tools/make_mill_drive_sounds.py made them).

## The sluice this drive follows (core/blocks/sluice.gd's `id`).
@export var id := "mill"
## How far from this node (metres) a part is taken as this drive's.
@export var reach := 40.0
## Seconds for the wheel to come up to speed once the water is on, and to coast to rest once off.
@export var up_seconds := 4.0
@export var down_seconds := 10.0
## Seconds for the gate to open or close, and how far it lifts (metres, along gate_axis).
@export var gate_seconds := 1.5
@export var gate_lift := 0.6
@export var gate_axis := Vector3.UP
## Turns a minute at full speed, and the axis each turns about in its own space.
@export var wheel_rpm := 6.0
@export var wheel_axis := Vector3.RIGHT
@export var shaft_rpm := 30.0
@export var shaft_axis := Vector3.UP
@export var stone_rpm := 120.0
@export var stone_axis := Vector3.UP
## The belt's surface: uv units a second at full speed (its texture's length round the pulleys is 1).
@export var belt_uv_speed := 1.5
## The sounds, their level at full speed and how near they are full (unit_size); placed at the
## runner and the belt when those exist, else at these points (this node's space).
@export_file("*.wav", "*.ogg") var grind_sound := "res://mods/base/sounds/mill_grind.wav"
@export_file("*.wav", "*.ogg") var belt_sound := "res://mods/base/sounds/mill_belt.wav"
@export var grind_db := -8.0
@export var belt_db := -10.0
@export var sound_unit_size := 3.0
@export var grind_at := Vector3(-4.5, 1.0, 28.0)
@export var belt_at := Vector3(-6.5, -2.0, 25.5)

const PARTS := ["mill_gate", "mill_wheel", "mill_shaft", "mill_belt", "mill_stone_runner"]

## What the drive last showed (the check reads them): the sluice's state from drive_at(), and
## each part key -> the nodes it turns.
var state: Dictionary = {"open": true, "gate": 1.0, "speed": 1.0, "run": 0.0}
var parts: Dictionary = {}
var grind: AudioStreamPlayer3D
var belt: AudioStreamPlayer3D
var _look_in := 0.0


func _ready() -> void:
	add_to_group("mill_drives")
	grind = _sound("GrindSound", grind_sound, grind_at)
	belt = _sound("BeltSound", belt_sound, belt_at)


func _sound(n: String, path: String, at: Vector3) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.name = n
	if ResourceLoader.exists(path):
		p.stream = load(path)
	p.bus = &"Ambience"              # (the options' "Ambience", item 238; never Master, which no slider but Master reaches: tools/options.gd)
	p.unit_size = sound_unit_size
	p.max_distance = 50.0
	p.position = at
	add_child(p)
	return p


## Which part a node's name makes it, or "" (a copy's number may follow the name).
static func part_of(node_name: String, names: Array = PARTS) -> String:
	for key: String in names:
		if node_name == key:
			return key
		if node_name.begins_with(key):
			var rest := node_name.substr(key.length())
			if rest.length() >= 2 and (rest[0] == "_" or rest[0] == ".") and rest.substr(1).is_valid_int():
				return key
	return ""


## The names this drive turns (core/blocks/quarry_drive.gd, which extends this, has its own).
func part_names() -> Array:
	return PARTS


## The parts within reach, looked for again each second (squares are built and put away).
func find_parts() -> void:
	parts = {}
	for n in get_tree().get_nodes_in_group("drive_parts"):
		if not is_instance_valid(n) or not n.is_inside_tree() or not (n is Node3D):
			continue
		var key := part_of(String(n.name), part_names())
		if key == "" or (n as Node3D).global_position.distance_to(global_position) > reach:
			continue
		if _another_drives(n):
			continue
		if not parts.has(key):
			parts[key] = []
		parts[key].append(n)


## Does a part belong to another drive's square? (Item 165: the quarry's three squares stand side by
## side, so within reach each drive found the others' parts too, 17 of them posed twice a frame, and
## a drive's sound could follow another square's belt.) A part in this drive's own square is its own;
## one in a square with a drive of its own is that drive's; one in a square with none is anyone's
## within reach, as before.
func _another_drives(n: Node) -> bool:
	var a := n.get_parent()
	while a != null:
		if a == get_parent():
			return false
		for c in a.get_children():
			if c != self and (c.is_in_group("mill_drives") or c.is_in_group("quarry_drives")):
				return true
		a = a.get_parent()
	return false


## A part's angle now (radians), from the drive's run.
func angle_of(key: String) -> float:
	var rpm: float = {"mill_wheel": wheel_rpm, "mill_shaft": shaft_rpm, "mill_stone_runner": stone_rpm}.get(key, 0.0)
	return fposmod(float(state["run"]) * rpm / 60.0 * TAU, TAU)


func _process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("sluice") == null:
		return
	var sl: Node = main.sluice
	state = sl.drive_at(id, {"up_seconds": up_seconds, "down_seconds": down_seconds, "gate_seconds": gate_seconds}, sl.clock())
	_look_in -= delta
	if _look_in <= 0.0:
		_look_in = 1.0
		find_parts()
	for key: String in parts:
		for n in parts[key]:
			if is_instance_valid(n):
				_pose(key, n as Node3D)
	var speed := float(state["speed"])
	_voice(grind, grind_db, speed, "mill_stone_runner")
	_voice(belt, belt_db, speed, "mill_belt")


func _pose(key: String, n: Node3D) -> void:
	if not n.has_meta("drive_rest"):
		n.set_meta("drive_rest", n.transform)
	var rest: Transform3D = n.get_meta("drive_rest")
	match key:
		"mill_gate":
			n.position = rest.origin + rest.basis * (gate_axis.normalized() * gate_lift * float(state["gate"]))
		"mill_wheel", "mill_shaft", "mill_stone_runner":
			var axis: Vector3 = {"mill_wheel": wheel_axis, "mill_shaft": shaft_axis, "mill_stone_runner": stone_axis}[key]
			n.basis = rest.basis * Basis(axis.normalized(), angle_of(key))
		"mill_belt":
			_scroll(n, fposmod(float(state["run"]) * belt_uv_speed, 1.0))


## The belt's surface moves on: each of its meshes' materials gets its own copy, its uv offset set.
func _scroll(n: Node, offset: float) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).material_override is BaseMaterial3D:
		# (item 69: a piece with its own material_override, as the mill's belt has, is drawn by it
		# over the game's look, which block_scene.gd puts on every surface; so that one scrolls)
		var mo := n as MeshInstance3D
		if not mo.has_meta("drive_own_override"):
			mo.material_override = mo.material_override.duplicate()
			mo.set_meta("drive_own_override", true)
		(mo.material_override as BaseMaterial3D).uv1_offset.x = offset
	elif n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.mesh != null:
			for i in mi.mesh.get_surface_count():
				var m := mi.get_surface_override_material(i)
				if m == null or not mi.has_meta("drive_own_%d" % i):
					var base := mi.get_active_material(i)
					if not (base is BaseMaterial3D):
						continue
					m = base.duplicate()
					mi.set_surface_override_material(i, m)
					mi.set_meta("drive_own_%d" % i, true)
				(m as BaseMaterial3D).uv1_offset.x = offset
	for c in n.get_children():
		_scroll(c, offset)


func _voice(p: AudioStreamPlayer3D, db: float, speed: float, at_part: String) -> void:
	if p == null or p.stream == null:
		return
	var list: Array = parts.get(at_part, [])
	if not list.is_empty() and is_instance_valid(list[0]):
		p.global_position = (list[0] as Node3D).global_position
	if speed <= 0.01:
		if p.playing:
			p.stop()
		return
	p.volume_db = db + linear_to_db(speed)
	p.pitch_scale = lerpf(0.6, 1.0, speed)
	if not p.playing:
		p.play()
