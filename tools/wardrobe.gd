extends Node
## Check: player homes, step H5, the wardrobe (DEVLOG Iteration 216, S1, S7 rule 9, Part 4 H5;
## core/wardrobe.gd, core/figure.gd, core/player.gd). Both copies run it, the host and one guest:
##     host:  -- --host --wardrobe
##     guest: -- --join=127.0.0.1 --wardrobe --player-secret=wardrobe-guest --look-file=wardrobe-guest
## The guest keeps its look in a file of its own (user://looks_test/wardrobe-guest.cfg), written by the
## check before it joins as a wardrobe would have left it.
##   W1  the guest's look, sent on joining, is taken by the host whole.
##   W2  the host sees it: the guest's body on the host wears its pieces and its shirt colour.
##   W3  the guest sees the host's look (chosen at the host's wardrobe), and the host its own.
##   W4  the guest's own body wears its look as the host took it.
##   W5  a piece not in the data, a part nobody has and a colour not in the list (sent raw by the
##       guest) are left out by the host: those parts are the default, the good parts are kept.
##   W6  the guest's own machine shows that default too (the host decides, not the sender).
##   W7  the guest changes its look on the wardrobe's screen: kept in its file, and the host has it.
##   W8  the guest leaves the game and joins again (a new copy of the game, which reads the file at
##       its start): the host takes the look it kept in W7.
## Break, on the host: `--wardrobe-break=unchecked` (the host takes a look as sent: W5 and W6 must FAIL).

const Look := preload("res://core/look.gd")
const Figure := preload("res://core/figure.gd")
const CHECKS := 8
const GUEST_FIRST := {"pieces": {"hair": "hair_long", "beard": "beard"}, "colours": {"shirt": "#a5463b", "trousers": "#28452f"}}
const HOST_LOOK := {"pieces": {"hair": "hat", "beard": ""}, "colours": {"shirt": "#4f8a4a"}}
const BAD := {"pieces": {"hair": "hair_mohawk", "beard": "beard", "wings": "big"}, "colours": {"shirt": "#00ff00", "skin": "#C68E62"}}
const BAD_KEPT := {"pieces": {"beard": "beard"}, "colours": {"skin": "#c68e62"}}

var main: Node
var wardrobe: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	wardrobe = main.wardrobe
	if not multiplayer.is_server():
		if OS.get_cmdline_user_args().has("--wardrobe-again"):
			await _guest_again()
		else:
			await _guest()
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	wardrobe.choose(HOST_LOOK.duplicate(true))       # the host's own wardrobe

	var guest := await _guest_body(0, 60.0)
	if guest == null:
		_check(false, "a guest joined")
		_end()
		return
	var gid: int = guest.peer_id
	await _until(func(): return wardrobe.looks.has(gid), 10.0)
	await _wait(1.0)

	# W1: taken whole.
	var took: Dictionary = wardrobe.looks.get(gid, {})
	_check(took == GUEST_FIRST, "W1 the guest's look, sent on joining, taken by the host whole: %s" % JSON.stringify(took))

	# W2: the host sees it.
	var seen := _wears(guest)
	_check(seen["hair"] == "hair_long" and seen["beard"] == "beard" and seen["shirt"] == "a5463b" and seen["trousers"] == "28452f", "W2 the host sees the guest's look on its body: %s" % JSON.stringify(seen))

	# W3: the guest sees the host's, and the host its own.
	var told = await _step("see_host")
	var own := _wears(main.local_player())
	_check(told is Dictionary and told.get("hair") == "hat" and told.get("beard") == "" and told.get("shirt") == "4f8a4a" and own["hair"] == "hat" and own["shirt"] == "4f8a4a", "W3 the guest sees the host's look %s; the host its own %s" % [JSON.stringify(told), JSON.stringify(own)])

	# W4: the guest's own body.
	told = await _step("see_self")
	_check(told is Dictionary and told.get("hair") == "hair_long" and told.get("beard") == "beard" and told.get("shirt") == "a5463b", "W4 the guest's own body wears its look as the host took it: %s" % JSON.stringify(told))

	# W5: a look the data does not allow.
	var dropped_before: int = wardrobe.dropped
	told = await _step("bad")
	await _wait(0.6)
	took = wardrobe.looks.get(gid, {})
	seen = _wears(guest)
	var hairs: Array = Mods.data("figures").get("base:person", {}).get("variants", {}).get("hair", [])
	var default_hair := str(hairs[Figure.number_for(gid, "hair") % hairs.size()]) if not hairs.is_empty() else "?"
	var own_shirt := Color.from_hsv(fmod(float(gid) * 0.61803, 1.0), 0.65, 0.9).to_html(false)
	_check(took == BAD_KEPT and seen["hair"] == default_hair and seen["shirt"] == own_shirt and seen["beard"] == "beard" and seen["skin"] == "c68e62", "W5 a piece not in the data, a part nobody has and a colour not listed: the host took %s (left out %d parts); the guest's body on the host: hair %s (its default %s), shirt %s (its default %s), skin %s" % [JSON.stringify(took), wardrobe.dropped - dropped_before, seen["hair"], default_hair, seen["shirt"], own_shirt, seen["skin"]])

	# W6: the guest's own machine shows the default.
	_check(told is Dictionary and told.get("hair") == default_hair and told.get("shirt") == own_shirt and told.get("skin") == "c68e62", "W6 the guest's own machine shows the default for what was left out: %s" % JSON.stringify(told))

	# W7: the screen.
	told = await _step("change")
	await _until(func(): return told is Dictionary and wardrobe.looks.get(gid, {}) == told.get("kept"), 3.0)
	var kept = told.get("kept") if told is Dictionary else null
	_check(told is Dictionary and kept is Dictionary and kept == told.get("file") and kept != GUEST_FIRST and kept != BAD_KEPT and wardrobe.looks.get(gid, {}) == kept, "W7 the guest changed its look on the wardrobe's screen: kept %s, in its file %s, the host has %s" % [JSON.stringify(kept), JSON.stringify(told.get("file") if told is Dictionary else null), JSON.stringify(wardrobe.looks.get(gid, {}))])

	# W8: leaves and joins again.
	_n += 1
	Net.share("wardrobecheck", {"step": "again", "n": _n})
	await _until(func(): return not wardrobe.looks.has(gid), 15.0)
	var left: bool = not wardrobe.looks.has(gid)
	var again := await _guest_body(gid, 60.0)
	var again_id: int = again.peer_id if again != null else 0
	if again != null:
		await _until(func(): return wardrobe.looks.has(again_id), 10.0)
	_check(left and again != null and kept is Dictionary and wardrobe.looks.get(again_id, {}) == kept, "W8 the guest left (its look forgotten by the host: %s) and joined again as a new copy (%s): the host took %s, kept %s" % [left, again_id, JSON.stringify(wardrobe.looks.get(again_id, {})), JSON.stringify(kept)])
	_n += 1
	Net.share("wardrobecheck", {"step": "done", "n": _n})
	await _wait(0.5)
	_end()


## What a body wears: its pieces and its colours (lower-case hex, no #).
func _wears(p: Node) -> Dictionary:
	var out := {"hair": "?", "beard": "?", "shirt": "?", "trousers": "?", "skin": "?"}
	if p == null or p.get("figure") == null:
		return out
	var fig: Node3D = p.figure
	out["hair"] = str(fig.look.get("hair", "?"))
	out["beard"] = str(fig.look.get("beard", "?"))
	for role in ["shirt", "trousers", "skin"]:
		if fig.roles.has(role):
			out[role] = Look.color_of(fig.roles[role]).to_html(false)
	return out


## A guest's body other than `not_id`, waited for.
func _guest_body(not_id: int, limit: float) -> Node3D:
	var t := 0.0
	while t < limit:
		for p in main.players.get_children():
			if not p.is_local and p.peer_id != not_id and not p.is_queued_for_deletion():
				return p
		await _wait(0.25)
		t += 0.25
	return null


# --- talking to the guest ---

var _from_guest: Dictionary = {}
var _n := 0


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _step(step: String) -> Variant:
	_n += 1
	_from_guest.erase(step)
	Net.share("wardrobecheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	# The look as a wardrobe would have left it, in this copy's own file, before it is sent.
	wardrobe.save_look(GUEST_FIRST.duplicate(true))
	wardrobe.mine = wardrobe.load_look()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("wardrobecheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"see_host":
				var host: Node3D = main.players.get_node_or_null("1")
				await _until(func(): return host != null and _wears(host)["shirt"] == "4f8a4a", 3.0)
				report = _wears(host)
			"see_self":
				report = _wears(me)
			"bad":
				wardrobe.send_look.rpc_id(1, BAD.duplicate(true))        # as a changed game would send it
				await _wait(0.4)
				await _until(func(): return Net.shared.get("looks", {}).get(me.peer_id, {}) == BAD_KEPT, 3.0)
				await _wait(0.6)                                         # (bodies are dressed four times a second)
				report = _wears(me)
			"change":
				await _wait(0.6)                                         # (two looks a second at most)
				wardrobe.open_screen()
				wardrobe._step("pieces", "hair", 1)
				wardrobe._step("pieces", "hair", 1)
				wardrobe._step("colours", "shirt", -1)
				wardrobe._step("colours", "hat", 1)
				wardrobe.close_screen(true)
				report = {"kept": wardrobe.mine.duplicate(true), "file": wardrobe.load_look()}
			"again":
				# Leave, and join again as a new copy of the game: it reads the file at its start.
				# Headless when this copy is (OS.get_cmdline_args() comes back without --headless and --path, so
				# the copy joining again opened a window: Iteration 293, pool P18), and this project, said outright.
				var args := PackedStringArray(["--path", ProjectSettings.globalize_path("res://")])
				if DisplayServer.get_name() == "headless":
					args.insert(0, "--headless")
				args.append("--")
				for a in OS.get_cmdline_user_args():
					args.append(a)
				args.append("--wardrobe-again")
				OS.create_process(OS.get_executable_path(), args)
				get_tree().quit()
				return
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


## The second copy: it only joins (its look sent from the file at its start) and waits for the end.
func _guest_again() -> void:
	get_tree().create_timer(60.0).timeout.connect(func(): get_tree().quit())
	while true:
		var st: Dictionary = Net.shared.get("wardrobecheck", {})
		if str(st.get("step", "")) == "done":
			break
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await get_tree().physics_frame
	get_tree().quit()


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": wardrobe, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: wardrobe, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("WARDROBE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
