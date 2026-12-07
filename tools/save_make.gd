extends Node
## The save maker (pool P47): plays a small world into a world file through the game's own calls and
## quits, so the file is written as that build writes it. It is run in THIS build by
## tools/save_compat.gd, and in an OLD build by tools/save_compat.py, which copies this file into a
## checkout of that iteration and adds one `--savemake=<folder>` line to its core/main.gd. So it
## uses only calls every build since Iteration 250 has (homes.place, try_take, try_door, the world
## file's record), and looks for the newer ones (begin_clock) before calling them.
##     -- --host --savemake=<folder> --player-secret=compat-host
## What it does: a houseboat stood near the spawn (the maps before Iteration 300 had no homes of
## their own), taken at its door, its door left open, a chest furnished and a car kept in its berth
## (as tools/world_keeps.gd does it), a second record for an old guest, and a part of the file no
## build knows (as a mod taken out leaves one). Then it quits; the file is written on quitting.

const PID := "_compat_boat"
const GUEST_WORD := "compat-guest"
const CHEST := [{"id": "base:barrel", "n": 3}, {"id": "base:chair", "n": 1}]
const BERTHS := {"deck": {"id": "base:sedan", "color": "#2a6fdb"}}

var main: Node


func run(m: Node, folder: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var ws: Node = main.world_save
	ws.folder = "user://worlds/" + folder + "/"
	ws.keep = true
	DirAccess.remove_absolute(ws.folder + "world.json")
	ws.restart(main.map_id)
	if main.has_method("begin_clock"):
		main.begin_clock()
	await get_tree().create_timer(1.0).timeout
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var at := Vector3(float(s[0]) + 14.0, float(s[1]), float(s[2]))
	var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
	var stood: String = main.homes.place({"id": PID, "home": "base:houseboat", "at": [at.x, at.z], "yaw": 0, "height": g + 0.65})
	var me: Node3D = main.local_player()
	var door: Node3D = main.homes.places[PID]["door"] if main.homes.places.has(PID) else null
	if door != null:
		me.global_position = door.global_position + Vector3(0, 0.3, 0)
	for i in 5:
		await get_tree().physics_frame
	var took: String = main.homes.try_take(1, PID)
	var opened: String = main.homes.try_door(1, PID, false)
	var rec: Dictionary = ws.record(1)
	rec["chest"] = CHEST.duplicate(true)
	rec["berths"] = BERTHS.duplicate(true)
	var guest_key: String = ws.key_for(ws.mark_for(GUEST_WORD.sha256_buffer(), str(ws.data["world"])))
	ws.data["players"][guest_key] = {"seen": "2026-12-01", "home": PID + "_gone", "door": "locked"}
	ws.data["_compat_mod"] = {"left_by": "a mod taken out", "n": 2}
	ws.changed()
	print("SAVEMAKE: %s (stood '%s', took '%s', opened '%s') written to %s" % ["PASS" if stood == "" and took == "" and opened == "" else "FAIL", stood, took, opened, ProjectSettings.globalize_path(ws.folder)])
	get_tree().quit()
