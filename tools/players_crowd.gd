extends Node
## Development tool (perf/overnight): how many players a session holds. Not a check: it judges nothing.
##   host:   godot --headless --path . -- --host --playercrowd --map=base:region --port=N
##   guest:  godot --headless --max-fps 20 --path . -- --join=127.0.0.1 --playercrowd --port=N --player-secret=crowd-K
## Every guest walks on by itself (the auto_move key) and turns a new way every few seconds, so the host has
## bodies to move, squares to build round each and their states to send. Every PRINT_EVERY seconds:
##   CROWD host: players=P fps=F frame_ms=M step_ms=S worst_frame_ms=W mem_mb=R
##   CROWD guest: in=true players=P fps=F frame_ms=M mem_mb=R at=(x, z)
## (frame_ms the mean of the frames in that time, step_ms Godot's physics monitor, mem the static memory.)

const PRINT_EVERY := 5.0
const TURN_EVERY := 4.0

var main: Node
var _clock := 0.0
var _turn := 0.0
var _frames := 0
var _sum_ms := 0.0
var _worst_ms := 0.0
var _last := 0
var _rng := RandomNumberGenerator.new()


func run(m: Node) -> void:
	main = m
	_rng.randomize()
	Net.no_capture = true


func _process(delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _last > 0:
		var ms := (now - _last) / 1000.0
		_frames += 1
		_sum_ms += ms
		_worst_ms = maxf(_worst_ms, ms)
	_last = now
	if main == null or not main.in_game:
		return
	var me: Node3D = main.local_player()
	if not multiplayer.is_server() and me != null:
		_turn -= delta
		if _turn <= 0.0:
			_turn = TURN_EVERY * _rng.randf_range(0.5, 1.5)
			me.set("auto_move", true)
			me.rotation.y = _rng.randf_range(-PI, PI)
	_clock += delta
	if _clock < PRINT_EVERY:
		return
	_clock = 0.0
	var players: int = main.players.get_child_count() if main.get("players") != null else -1
	var fps := _frames / PRINT_EVERY
	var mean := _sum_ms / maxi(1, _frames)
	var mem := Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0
	if multiplayer.is_server():
		print("CROWD host: players=%d fps=%.1f frame_ms=%.2f step_ms=%.2f worst_frame_ms=%.1f mem_mb=%.0f" % [players, fps, mean,
			Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, _worst_ms, mem])
	else:
		var at := me.global_position if me != null else Vector3.ZERO
		print("CROWD guest: in=true players=%d fps=%.1f frame_ms=%.2f mem_mb=%.0f at=(%.0f, %.0f)" % [players, fps, mean, mem, at.x, at.z])
	_frames = 0
	_sum_ms = 0.0
	_worst_ms = 0.0
