extends Node

const ID := "base:army_utility"
var failures := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> bool:
	print("ARMY_UTILITY ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1
	return ok


func _finish() -> void:
	print("ARMY_UTILITY: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)


func _run() -> void:
	if not _check(Mods.defs.has(ID), "menu vehicle registered"):
		_finish()
		return
	var main = load("res://core/main.tscn").instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	var car = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.IDENTITY, main.local_player().position + Vector3(4, 1, 0)), "transient": true})
	_check(car != null and car.figure != null, "spawn with figure")
	_finish()
