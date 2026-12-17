extends Node3D
## Rendered regression for the combat crash. Also check the engine log for
## "indexing did not unpair" even on exit 0. Headless omits the human rig.
const Figure := preload("res://core/figure.gd")
var errors := 0


class PairLog extends Logger:
	var test: Node

	func _log_error(_function: String, _file: String, _line: int, code: String, reason: String, _notify: bool, _kind: int, _stack: Array) -> void:
		if (code + reason).contains("did not unpair geometries from light"):
			test.call_deferred("_unpaired")

	func _log_message(_message: String, _error: bool) -> void:
		pass


func _unpaired() -> void:
	errors += 1


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Light pairing needs a renderer")
		get_tree().quit(2)
		return
	var camera := Camera3D.new()
	add_child(camera)
	camera.position = Vector3(0, 1, 4)
	camera.current = true
	call_deferred("_run")


func _frames() -> void:
	for i in 5:
		await RenderingServer.frame_post_draw


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var monitor := PairLog.new()
	monitor.test = self
	OS.add_logger(monitor)
	for mode in ["steady", "detach", "switch", "both"]:
		for i in 3:
			var figure := Figure.new()
			add_child(figure)
			if not figure.build("base:person", {}, {"street_looks": true, "pick": 1200+i}) or figure.human == null:
				push_error("Missing human rig")
				get_tree().quit(2)
				return
			figure.set_process(false)
			var rig = figure.human
			var light := OmniLight3D.new()
			light.position = Vector3.UP
			light.omni_range = 9
			light.visible = "--no-lamp" not in args
			add_child(light)
			rig.show_original(true)
			await _frames()
			var loose: RigidBody3D
			if mode in ["detach", "both"]:
				loose = figure.sever("forearm_l")
				if not loose or not loose.get_child(1).is_visible_in_tree():
					push_error("Missing loose part")
					get_tree().quit(2)
					return
			if mode in ["switch", "both"]:
				rig.show_original(false)
			if loose:
				for mesh in loose.find_children("*", "MeshInstance3D", true, false):
					if mesh.layers == 0:
						push_error("Detached mesh hidden")
						get_tree().quit(2)
						return
			for mesh in rig.original:
				if mesh.layers != (rig.original[mesh] if rig.pose_only else 0):
					push_error("Wrong body visibility")
					get_tree().quit(2)
					return
			await _frames()
			print("PAIR ", mode, " ", i, " removing light")
			light.queue_free()
			await _frames()
			figure.queue_free()
			if loose:
				loose.queue_free()
			await _frames()
	OS.remove_logger(monitor)
	print("PAIR ", "PASS" if errors == 0 else "FAIL", " unpair errors ", errors)
	get_tree().quit(0 if errors == 0 else 2)
