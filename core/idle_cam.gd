extends "res://core/cine_cam.gd"
## The local player's idle view uses the same cuts, obstruction checks and fallback as
## the ride camera. It owns only the shots it starts, never a manually selected view.

const Controls := preload("res://core/controls.gd")

var idle := 0.0
var _first := false
var _vehicle: Node
var _aboard := ""


func _ready() -> void:
	super._ready()
	name = "IdleCam"
	main = player._main
	stats["drifts"] = 0       # idle timeouts, including while watching a manual cinematic
	stats["back"] = 0


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadMotion and absf(event.axis_value) < 0.2:
		return
	if event is InputEventMouseMotion and event.relative.length() < 0.5:
		return
	if on and event.is_action_pressed("view"):
		get_viewport().set_input_as_handled()      # the press that wakes the view is not also a view change (Gemini's review 84)
	touched()


func touched() -> void:
	idle = 0.0
	if not on:
		return
	stop()
	stats["back"] += 1
	if _first and is_instance_valid(player):
		player.first_person = true
		player._update_camera()
	_first = false


func _process(delta: float) -> void:
	if not is_instance_valid(player) or player.pivot == null or player.dead or Net.ui_open:
		touched()
		return
	if on:
		if not cam.current or not allowed() or player.vehicle != _vehicle or player.aboard != _aboard:
			touched()
			return
		_step(delta)
		return
	var after := float(Controls.look.get("idle_after", 60.0))
	if idle >= after and idle > 0.0:
		return
	idle += delta
	if idle < after:
		return
	stats["drifts"] += 1
	if not player.cam.current or player.cine_on() or not allowed():
		return
	_vehicle = player.vehicle
	_aboard = player.aboard
	if subject().is_empty():
		return
	# Keep first-person hands out of exterior shots. Restore the view before the
	# same input reaches the player's normal controls.
	_first = player.first_person
	if _first:
		player.first_person = false
		player._update_camera()
	start()


func subject() -> Dictionary:
	if player.aboard != "" or player.vehicle != null:
		return super.subject()
	# The standard non-vehicle shots also frame a stationary person. No orbit:
	# the direction comes from the player, and cuts never write to the pivot.
	return {"train": false, "body": player, "mid": player.global_position,
		"fwd": -player.global_basis.z, "reach": 3.5, "length": 0.6, "half_w": 0.35,
		"speed": 0.0, "aim_height": 1.1}
