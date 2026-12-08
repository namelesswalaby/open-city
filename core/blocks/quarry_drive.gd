extends "res://core/blocks/mill_drive.gd"
## In a block scene: the quarry's machines (P55; "QuarryDrive" in mods/base/blocks/quarry_crane.tscn,
## quarry_crusher.tscn and quarry_bench.tscn, written by tools/make_quarry_pit.py and
## tools/make_quarry_works.py). The mill's drive (Iteration 316) done again for the pit: the same
## clock, the same record in core/sluice.gd, so a guest sees every part where the host does and
## nothing is sent while they move.
##
## It moves the parts it finds by their names within `reach` (in the PC's models or as nodes of
## the scene; a copy's number may follow: "quarry_belt_001", "quarry_belt.001"), and skips any
## that is not there:
##   quarry_jib       the derrick's jib, slewing to and fro about its own up axis (jib_swing
##                    degrees each way, one sweep there and back every jib_period seconds of run)
##   quarry_hook      the hook block, raised and lowered along its up axis (hook_travel metres)
##   quarry_jaw       the crusher's swing jaw, rocking about its own x (jaw_swing degrees, jaw_hz)
##   quarry_flywheel  the crusher's flywheel, turning about its own x at flywheel_rpm
##   quarry_roller    a belt's drum or idler, turning about its own x at roller_rpm
##   quarry_belt      a conveyor's surface: its meshes' uv offset scrolls (belt_uv_speed)
## Each moves from where it stood in the scene (its rest is kept): the PC sets the pivot.
##
## What drives it: the lever of the same id (core/blocks/sluice.gd with id "quarry", in the
## crusher's square) AND the working hours named by `hours` (mods/base/hours/works.json; 07 to
## 17 for "quarry"). Outside them, or with the lever off, everything coasts to rest; the rule
## base:town_hours off, the hours are any hour.
##
## Sounds, stand-ins on the Ambience bus, faded and lowered in pitch with the speed and stopped at
## rest: the crusher's rumble (at the jaw, else `crusher_at`), the belt's run (at the belt, else
## `belt_at`), the crane's winch (at the jib, else `winch_at`). Each block's drive names the ones
## it plays (an empty path plays nothing). Swap a file for a recording of the same name
## (tools/make_quarry_drive_sounds.py made them).

## The working hours, a name in hours/works.json's "works" ("" for none: the lever alone).
@export var hours := "quarry"
@export var jib_swing := 35.0
@export var jib_period := 40.0
@export var hook_travel := 3.0
@export var hook_period := 20.0
@export var jaw_swing := 4.0
@export var jaw_hz := 3.0
@export var flywheel_rpm := 90.0
@export var roller_rpm := 45.0
@export_file("*.wav", "*.ogg") var crusher_sound := ""
@export_file("*.wav", "*.ogg") var winch_sound := ""
@export var crusher_db := -4.0
@export var winch_db := -9.0
@export var crusher_at := Vector3.ZERO
@export var winch_at := Vector3.ZERO

const QUARRY_PARTS := ["quarry_jib", "quarry_hook", "quarry_jaw", "quarry_flywheel", "quarry_roller", "quarry_belt"]

var crusher: AudioStreamPlayer3D
var winch: AudioStreamPlayer3D


func _ready() -> void:
	add_to_group("quarry_drives")
	crusher = _sound("CrusherSound", crusher_sound, crusher_at) if crusher_sound != "" else null
	belt = _sound("BeltSound", belt_sound, belt_at) if belt_sound != "" else null
	winch = _sound("WinchSound", winch_sound, winch_at) if winch_sound != "" else null


func part_names() -> Array:
	return QUARRY_PARTS


## A turning part's angle now (radians), or a swinging one's (to and fro, from its rest).
func angle_of(key: String) -> float:
	var run := float(state["run"])
	match key:
		"quarry_flywheel":
			return fposmod(run * flywheel_rpm / 60.0 * TAU, TAU)
		"quarry_roller":
			return fposmod(run * roller_rpm / 60.0 * TAU, TAU)
		"quarry_jib":
			return deg_to_rad(jib_swing) * sin(run * TAU / maxf(0.1, jib_period))
		"quarry_jaw":
			return deg_to_rad(jaw_swing) * sin(run * TAU * jaw_hz)
	return 0.0


## The hook's drop below its rest now (metres).
func hook_drop() -> float:
	return hook_travel * (0.5 - 0.5 * cos(float(state["run"]) * TAU / maxf(0.1, hook_period)))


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
	_voice(crusher, crusher_db, speed, "quarry_jaw")
	_voice(belt, belt_db, speed, "quarry_belt")
	_voice(winch, winch_db, speed, "quarry_jib")


func _pose(key: String, n: Node3D) -> void:
	if not n.has_meta("drive_rest"):
		n.set_meta("drive_rest", n.transform)
	var rest: Transform3D = n.get_meta("drive_rest")
	match key:
		"quarry_jib":
			n.basis = rest.basis * Basis(Vector3.UP, angle_of(key))
		"quarry_hook":
			n.position = rest.origin - rest.basis.y.normalized() * hook_drop()
		"quarry_jaw", "quarry_flywheel", "quarry_roller":
			n.basis = rest.basis * Basis(Vector3.RIGHT, angle_of(key))
		"quarry_belt":
			_scroll(n, fposmod(float(state["run"]) * belt_uv_speed, 1.0))
