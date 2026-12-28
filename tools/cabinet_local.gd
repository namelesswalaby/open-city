extends "res://tools/vault_score_views.gd"
## OC172. Visual-only shop neighborhood. Keep original cell records, heights,
## streets, activity, offers and camera. No change to host checks or map files.
func _ready() -> void:
	var flags := OS.get_cmdline_user_args()
	if "--oc139-stage" in flags and "--oc139=vault" in flags and "--solo" in flags and "--map=base:region" in flags and "--arcade-check" in flags and "--no-capture" in flags:
		var local: Dictionary = Mods.maps["base:region"].duplicate()
		var cells: Array = []
		for c in local["cells"]:
			var where: Array = c["at"]
			if absf(float(where[0])+78.0) <= 2.0 and absf(float(where[1])-80.0) <= 2.0:
				cells.append(c)
		local["cells"] = cells
		local["grid"] = {}
		local["extent"] = [-81,77,-75,83]
		local["spawn"] = [-7837.6,30.4,7959.6]
		local["lines"] = []
		local["main_roads"] = []
		local["roads"] = []
		local["tree_stands"] = []
		local["waters"] = []
		local["rivers"] = []
		local["canals"] = []
		local["earthworks"] = []
		# Local roads built from the original Main Street blocks remain.
		local["ways"] = []
		local["junctions"] = {}
		Mods.maps["base:region"] = local
		print("OC172 local cells=", cells.size(), " start_ms=", Time.get_ticks_msec())
	super()


func _state(active: bool, label: String) -> void:
	var pl: Dictionary = arc.places[key_id]
	var board: Label3D = pl["best"]
	var message: Label3D = pl["voice"]
	var price: Label3D = pl["score"]
	var material := (pl["screen"] as MeshInstance3D).material_override as StandardMaterial3D
	var expected := Color.WHITE if active else Color.WHITE.darkened(0.58)
	var actual: String = _arec(key_id).get("line","")
	print("OC172 ", label, " ms=", Time.get_ticks_msec(), " board=", board.visible, " rgb=", material.albedo_color, " list=", board.text.replace("\n","/"), " msg=", message.text, " score=", price.text)
	_say(board.visible != active and material.albedo_color.is_equal_approx(expected) and message.text == actual and not pl["sound"].playing, "real label and brightness " + label)
	if active:
		_say(not actual.is_empty() and price.text.begins_with("SCORE ") and message.position.x < -0.2, "active steering on bezel")
	else:
		_say(board.text.begins_with("HIGH SCORES") and price.text.contains("INSERT COIN"), "idle board and price " + label)


func _game() -> void:
	_say(main.city.cell_at(cell)["block_id"] == "base:oxgate_main_13s" and anchor.global_position.distance_to(Vector3(-7834.2,29.75356,7966.5)) < 0.01, "actual streamed Vault on original pad")
	_state(false, "idle")
	if failed > 0:
		return
	await super()
	if failed > 0:
		return
	_state(false, "winner")
	if failed > 0:
		return
	await _stand(anchor,Vector3(0,0,1.12),Vector3.ZERO)
	_aim_at(anchor.to_global(Vector3(0,1.49,0.36)))
	await _wait(0.35)
	await _play_again()
	if failed > 0:
		return
	await _wait(0.35)
	await _shot("walkoff")
	_state(false, "walkoff")


func _play_again() -> void:
	var peer := int(me.get("peer_id"))
	var wallet := "peer %d" % peer
	var before: int = main.economy.purse(wallet)
	var old_picture: String = arc.shown_sig(key_id)
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	_say(Net.ui_open and arc.mine.get("k","") == key_id and int(_arec(key_id).get("player",0)) == peer and main.economy.purse(wallet) == before-1, "live game, one coin")
	if failed > 0:
		return
	await _key("move_left")
	await _until(func(): return int(arc.mine.get("tick",0)) >= 8, 3.5)
	await _shot("playing")
	_state(true, "live")
	_say(old_picture != arc.shown_sig(key_id) and not arc.places[key_id]["sound"].playing, "changed from idle, no cabinet sound")
	await _key("use")
	await _until(func(): return int(_arec(key_id).get("player",-1)) == 0 and not Net.ui_open, 3.0)
	_say(arc.mine.is_empty() and int(_arec(key_id).get("player",-1)) == 0 and not Net.ui_open and str(_arec(key_id).get("line","")).begins_with("Walked off"), "Use ended game and released player")


