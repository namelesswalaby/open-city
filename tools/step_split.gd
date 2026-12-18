extends Node
## Development tool (perf/overnight): splits a frame's physics step into its parts, once a second.
##     -- --host --stepsplit [any tour, e.g. --stepcost]
## Godot's step runs: the physics server's sync and queries (areas' and bodies' signals), every node's
## _physics_process (the scripts), then navigation, the message queue, and the physics server's own step
## (Jolt). A mark before every script and one after every script, and one at the start of the next
## _process (which runs after the frame's steps), give per second:
##   STEPSPLIT: scripts_ms=S after_ms=A steps=N frames=F active=B pairs=P islands=I
## scripts: the mean time from the first script to the last in a step; after: the mean time from the
## last script of a frame's last step to the frame's first _process (navigation, messages, Jolt's step;
## with more than one step a frame it holds the other steps too, so read it with steps/frames).
## Measures, judges nothing; changes nothing in the game.

const FAR := 1000000
const Prof := preload("res://tools/prof.gd")

var _all_steps := 0
var _prof_clock := 0.0

var _t1 := 0
var _scripts := 0
var _after := 0
var _steps := 0
var _frames := 0
var _last_end := 0
var _clock := 0.0


class Mark extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()


func _ready() -> void:
	var first := Mark.new()
	first.process_physics_priority = -FAR
	first.on_step = func(): _t1 = Time.get_ticks_usec()
	var last := Mark.new()
	last.process_physics_priority = FAR
	last.on_step = func():
		var now := Time.get_ticks_usec()
		_scripts += now - _t1
		_steps += 1
		_all_steps += 1
		_last_end = now
	add_child(first)
	add_child(last)
	process_priority = -FAR


func _process(d: float) -> void:
	if _last_end > 0:
		_after += Time.get_ticks_usec() - _last_end
		_last_end = 0
		_frames += 1
	_clock += d
	_prof_clock += d
	if _prof_clock >= 5.0:
		Prof.dump(_all_steps)
		_prof_clock = 0.0
		_all_steps = 0
	if _clock >= 1.0 and _steps > 0:
		print("STEPSPLIT: scripts_ms=%.2f after_ms=%.2f steps=%d frames=%d active=%d pairs=%d islands=%d" % [
			_scripts / 1000.0 / _steps, _after / 1000.0 / maxi(1, _frames), _steps, _frames,
			PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_ACTIVE_OBJECTS),
			PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_COLLISION_PAIRS),
			PhysicsServer3D.get_process_info(PhysicsServer3D.INFO_ISLAND_COUNT)])
		_clock = 0.0
		_scripts = 0
		_after = 0
		_steps = 0
		_frames = 0
