extends Node
## THE NOON BUILD OF 2026-12-22 ONLY (New Crucible row 689): never to be merged. Whoever joins starts on Main Street, Oxgate, on
## the north sidewalk a block west of the highway, looking west down Main. The name begins with zz so that it answers last: it
## has the last word over North Arrivals (a new player) and over a saved home. Dying and being arrested are left as they were.
const AT := Vector3(-6578.0, 1.0, 7940.6)

func _ready() -> void:
	if OS.get_environment("OC_START_OFF") != "1":         # (the made fault: nobody sent to Oxgate)
		Hooks.on("player_comes_back", _start)
	if OS.get_environment("OC_START_CHECK") != "":       # (the check of this build only: where everyone really stands, every 5 s)
		_report()

func _start(info) -> void:
	var main := get_tree().current_scene
	if info.why != "join" or main == null or main.get("map_id") != "base:region":
		return
	info.at = main.ground(AT + Vector3(-1.6 * main.players.get_child_count(), 0, 0))
	print("OXGATE START player %d at %s" % [info.id, info.at])

func _report() -> void:
	var shot := OS.get_environment("OC_START_SHOT")
	if shot != "":
		Net.no_capture = true
	for i in 60:
		await get_tree().create_timer(5.0).timeout
		var main := get_tree().current_scene
		if main == null or not main.get("in_game"):
			continue
		for p in main.players.get_children():
			print("OXGATE STANDS %d s: %s sees player %s at %.1f %.2f %.1f, ground %.2f, facing %.0f" % [(i + 1) * 5, "host" if multiplayer.is_server() else "guest", p.name,
				p.global_position.x, p.global_position.y, p.global_position.z, main.ground(Vector3(p.global_position.x, 0, p.global_position.z)).y, rad_to_deg(p.rotation.y)])
		if shot != "" and i == 7:
			get_viewport().get_texture().get_image().save_png(shot)
			print("OXGATE SHOT ", shot)
