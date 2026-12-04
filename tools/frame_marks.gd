extends Node
## Development tool: where each frame's time goes, measured exactly.
##
## The engine's own figures (Performance.TIME_PROCESS and friends) are only brought up
## to date about once a second, so they cannot say what one long frame was made of.
## This puts a clock at the very start and the very end of the scripts' turn in each
## frame and in each physics step, and works the rest out from the gaps:
##
##     physics scripts   every _physics_process, added up over the frame's physics steps
##     physics engine    the rest of the physics steps: moving bodies, finding routes
##     scripts           every _process (and anything waiting on a timer or a signal)
##     tidying           from the end of the scripts to the start of drawing: calls that
##                       were put off to the end of the frame, and freeing what was removed
##     drawing           the renderer's turn, up to its "frame drawn" signal
##     after             from there to the start of the next frame
##     shaders           how many shader programs the graphics card had to build during the
##                       frame because something was drawn for the first time
## and, from the renderer's own clocks, what the drawing was made of:
##     draw_setup        taking in what changed since the last frame (new and moved things)
##     draw_cpu          working out what is in view and listing it for the graphics card
##     draw_gpu          the graphics card's time on the picture
##     objects, calls    how many things were in view, and in how many batches they went
##     memory            megabytes the graphics card holds for the game
##
##     const FrameMarks := preload("res://tools/frame_marks.gd")
##     var marks := FrameMarks.new()
##     add_child(marks)                 # adds its own second half
##     marks.frames[-1]                 # the frame just finished: {"total", "physics_scripts",
##                                      #   "physics_engine", "scripts", "tidying", "drawing", "after", "steps"} in ms, "shaders"
##     marks.told(marks.frames[-1])     # the same as a sentence
##
## Read it from a _process with an ordinary priority: by then the frame before is closed.

const KEEP := 8

var frames: Array = []            # finished frames, newest last
var _tail: Node                   # the half that runs after everything else
var _first: Node                  # (on the tail) the half that runs before everything else
var _start := 0                   # when this frame began (microseconds)
var _steps := 0
var _p0 := 0
var _step_scripts := 0
var _f0 := 0
var _f1 := 0
var _pre := 0
var _post := 0
var _shaders := 0
var _drawn := false               # the scripts' turn is over: the next mark starts a new frame


func _ready() -> void:
	if _first != null:
		return
	process_priority = -1000000
	process_physics_priority = -1000000
	_tail = Node.new()
	_tail.set_script(get_script())
	_tail._first = self
	_tail.process_priority = 1000000
	_tail.process_physics_priority = 1000000
	_tail.name = "Tail"
	add_child(_tail)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	RenderingServer.frame_pre_draw.connect(func(): _pre = Time.get_ticks_usec())
	RenderingServer.frame_post_draw.connect(func(): _post = Time.get_ticks_usec())
	_shaders = _built()


## Shader programs built so far, for any reason.
func _built() -> int:
	var n := 0
	for what in [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]:
		n += RenderingServer.get_rendering_info(what)
	return n


func _physics_process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _first != null:
		_first._step_scripts += now - _first._p0
		return
	_begin(now)
	_p0 = now
	_steps += 1


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _first != null:
		_first._f1 = now
		_first._drawn = true
		return
	_begin(now)
	_f0 = now


func _begin(now: int) -> void:
	if _start == 0:
		_start = now
		return
	if not _drawn:
		return
	var physics: int = (_f0 - _start) if _steps > 0 else 0
	var drew: bool = _pre >= _f1 and _post >= _pre
	var built := _built()
	frames.append({
		"total": (now - _start) / 1000.0,
		"physics_scripts": _step_scripts / 1000.0,
		"physics_engine": (physics - _step_scripts) / 1000.0,
		"scripts": (_f1 - _f0) / 1000.0,
		"tidying": ((_pre if drew else now) - _f1) / 1000.0,
		"drawing": ((_post - _pre) if drew else 0) / 1000.0,
		"after": ((now - _post) if drew else 0) / 1000.0,
		"shaders": built - _shaders,
		"draw_setup": RenderingServer.get_frame_setup_time_cpu(),
		"draw_cpu": RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()),
		"draw_gpu": RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()),
		"objects": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
		"calls": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"memory": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0,
		"steps": _steps,
	})
	if frames.size() > KEEP:
		frames.pop_front()
	_shaders = built
	_start = now
	_steps = 0
	_step_scripts = 0
	_drawn = false


func told(f: Dictionary) -> String:
	return "%.0f ms = physics scripts %.1f + physics engine %.1f (%d steps) + scripts %.1f + tidying %.1f + drawing %.1f + after %.1f; drawing by the renderer's clocks: setup %.1f, listing %.1f, graphics card %.1f; %d things in view in %d batches, %.0f MB held; %d shaders built (%d since the start)" % [
		f["total"], f["physics_scripts"], f["physics_engine"], f["steps"], f["scripts"], f["tidying"], f["drawing"], f["after"],
		f["draw_setup"], f["draw_cpu"], f["draw_gpu"], f["objects"], f["calls"], f["memory"], f["shaders"], _shaders]
