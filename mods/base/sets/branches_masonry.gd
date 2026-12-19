extends "res://core/blocks/glow.gd"
## Lamp sockets are in the model. Their heights follow the surveyed pads.

func _ready() -> void:
	roles = {"lamp": Color("ffd489")}
	power = 1.6
	super._ready()
	for socket: Node3D in find_children("Wash_*", "Node3D", true, false):
		var pool := OmniLight3D.new()
		pool.light_color = Color("ffcc83")
		pool.omni_range = 8.45
		pool.omni_attenuation = 0.72
		pool.light_energy = 2.65
		pool.distance_fade_enabled = true
		pool.distance_fade_begin = 52.0
		pool.distance_fade_length = 34.0
		socket.add_child(pool)
