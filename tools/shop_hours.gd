extends Node
## Check: the people's day, step T5, shops and the pub open and shut (DEVLOG Iteration 266, Part 4 and
## Part 9; core/hours_keeper.gd, core/door_box.gd, mods/base/hours/shops.json, crimes/trespass.json).
## Both copies run it, the host and one guest:
##     host:  -- --host --shophours --port=24611
##     guest: -- --join=127.0.0.1 --shophours --port=24611
## The check finds the nearest shop with a door to the spawn (from the blocks' records), brings both
## bodies there and sets the hour on the host (a rule: every guest has it). Walking is real: the body's
## own move_and_slide, on the machine that moves it, at 4 m/s straight at the doorway from 1.5 m out.
##   S1  12:00: the place is open on the host and as the guest sees it.
##   S2  12:00: the host walks in.            S3  12:00: the guest walks in, on its own machine.
##   S4  03:00: shut on the host and as the guest sees it, the shutter drawn on both.
##   S5  03:00: the host is stopped at the door.   S6  03:00: the guest is stopped, on its own machine.
##   S7  inside at closing (17:50, then 18:30): the host walks out, and was never moved (no step of
##       more than 0.5 m in one physics frame, before or after closing).
##   S8  the same for the guest, on its own machine.
##   S9  trespass unseen: the host inside the shut shop at 03:00, nobody about: "trespass" raised, no heat.
##   S10 trespass seen: a town person stood inside with the host: heat.
##   S11 the hours from the file: the pub open 11 to 23, the shop 8 to 18, the filling station always,
##       each at a dozen hours, against sums made here from the file's own text (not the keeper's reader);
##       the Plug and Feather's block keeps "pub".
##   S12 Part 9 (a): the keeper's doors are worked out from the block's record alone: the same doors
##       from the block's file read again and turned as the map turns it as from the square's record.
##   S13 Part 9 (b): the square's stamp (core/baked.gd) the same before and after the shop's hours are
##       changed; core/hours_keeper.gd is not one of the stamp's shapers.
## Break, on the host: `--shophours-break=hostonly` (shut on the host only: the guest never shuts, so
## S4 and S6 must FAIL: the guest walks in on its own screen); `--shophours-break=trap` (nobody inside is
## let through the shut door, on either machine: S7 and S8 must FAIL).
##   S14 the rule base:town_hours off at 03:00: open on the host and as the guest sees it.
## Not here: Part 9 (c), the room's lamp off (not built: see the DEVLOG entry).

const MapBuilder := preload("res://core/map_builder.gd")
const Baked := preload("res://core/baked.gd")
const CHECKS := 14
const WALK := 4.0

var main: Node
var keeper: Node
var failed := 0
var checks := 0
var place: Dictionary = {}       # {cell: [x, y], index, door: [x,y,z], out: [x,y,z], in: [x,y,z], floor}


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.is_server():
		main.combat._fall_of.clear()


func run(m: Node) -> void:
	main = m
	keeper = main.hours_keeper
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 12.0)
	var me: Node3D = main.local_player()

	place = _find_place()
	if place.is_empty():
		_check(false, "a shop with a door was found near the spawn")
		_end()
		return
	Net.share("shophourscheck_place", place)
	Net.share("shophourscheck_break", args.has("--shophours-break=hostonly"))
	Net.share("shophourscheck_trap", args.has("--shophours-break=trap"))
	keeper.no_let_out = args.has("--shophours-break=trap")
	me.teleport(_aside(1.0))
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node3D = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null:
		_check(false, "a guest joined")
		_end()
		return
	var ck := Vector2i(int(place["cell"][0]), int(place["cell"][1]))
	await _until(func(): return not _record().is_empty() and main.city.is_live(ck), 30.0)
	await _wait(1.5)
	print("SHOPHOURS note: the place is %s, building %s at %s, trade %s, floor %.2f" % [place["block"], place["building"], place["cell"], place["trade"], float(place["floor"])])

	# S1..S3: noon.
	var told = await _step("see")
	_check(not _shut_here() and told is Dictionary and told.get("shut", true) == false, "S1 12:00: open on the host (shut %s) and as the guest sees it (shut %s)" % [_shut_here(), _said(told, "shut")])
	var walked := await _walk(me, true)
	_check(walked["inside"], "S2 12:00: the host walked in (inside %s, moved %.2f m)" % [walked["inside"], walked["moved"]])
	me.teleport(_aside(1.0))
	await _wait(0.4)
	told = await _step("walk_in")
	_check(told is Dictionary and told.get("inside", false), "S3 12:00: the guest walked in on its own machine (inside %s, moved %s m)" % [_said(told, "inside"), _said(told, "moved")])
	told = await _step("out")

	# S4..S6: three in the morning.
	Rules.set_value("base:time_of_day", 3.0)
	await _wait(1.0)
	told = await _step("see")
	var drawn := _drawn_here()
	_check(_shut_here() and drawn and told is Dictionary and told.get("shut", false) and told.get("drawn", false), "S4 03:00: shut on the host (%s, shutter drawn %s) and as the guest sees it (%s, drawn %s)" % [_shut_here(), drawn, _said(told, "shut"), _said(told, "drawn")])
	walked = await _walk(me, true)
	_check(not walked["inside"] and walked["moved"] > 0.1, "S5 03:00: the host walked at the door and was stopped outside (inside %s, moved %.2f m)" % [walked["inside"], walked["moved"]])
	me.teleport(_aside(1.0))
	await _wait(0.4)
	told = await _step("walk_in")
	_check(told is Dictionary and not told.get("inside", true) and float(told.get("moved", 0.0)) > 0.1, "S6 03:00: the guest walked at the door and was stopped outside, on its own machine (inside %s, moved %s m)" % [_said(told, "inside"), _said(told, "moved")])
	told = await _step("out")

	# S7, S8: inside at closing, the host and then the guest (one at a time: they would meet in the door).
	Rules.set_value("base:time_of_day", 17.85)
	await _wait(1.0)
	var put_before: int = main.homes.put_out_count
	walked = await _walk(me, true)
	var in_before: bool = walked["inside"]
	var jumps: int = walked["jumps"]
	Rules.set_value("base:time_of_day", 18.5)
	await _wait(1.0)
	var shut_then := _shut_here()
	var still_in: bool = not keeper.place_at(me.global_position).is_empty()
	walked = await _walk(me, false)
	_check(in_before and shut_then and still_in and not walked["inside"] and walked["moved"] > 1.0 and jumps + walked["jumps"] == 0 and main.homes.put_out_count == put_before,
		"S7 inside at closing: the host walked in at 17:51 (%s), was still inside at 18:30 (%s) with the place shut (%s), and walked out (inside %s, moved %.2f m); never moved: %d steps of more than 0.5 m" % [in_before, still_in, shut_then, walked["inside"], walked["moved"], jumps + walked["jumps"]])
	me.teleport(_aside(1.0))
	Rules.set_value("base:time_of_day", 17.85)
	await _wait(1.0)
	told = await _step("walk_in")
	var g_in: bool = told is Dictionary and told.get("inside", false)
	var g_jumps := int(told.get("jumps", 9)) if told is Dictionary else 9
	Rules.set_value("base:time_of_day", 18.5)
	await _wait(1.0)
	told = await _step("walk_out")
	_check(g_in and told is Dictionary and not told.get("inside", true) and float(told.get("moved", 0.0)) > 1.0 and g_jumps + int(told.get("jumps", 9)) == 0 and bool(told.get("shut", false)),
		"S8 inside at closing: the guest walked in at 17:51 (%s), and at 18:30, shut on its machine (%s), walked out on its own machine (inside %s, moved %s m, %d steps of more than 0.5 m)" % [g_in, _said(told, "shut"), _said(told, "inside"), _said(told, "moved"), g_jumps + (int(told.get("jumps", 9)) if told is Dictionary else 9)])
	told = await _step("out")

	# S9, S10: trespass, unseen and seen.
	var cops: Node = Hooks.get_node_or_null("base_police")
	Rules.set_value("base:time_of_day", 3.0)
	await _wait(0.6)
	me.teleport(_v(place["in"]))
	await _wait(0.5)
	var raised: int = keeper.trespass_raised
	var heat0 := float(cops.heat.get(1, 0.0)) if cops != null else -1.0
	await _wait(2.2)
	var heat1 := float(cops.heat.get(1, 0.0)) if cops != null else -1.0
	var unseen := str(cops.stats.get("last_unseen", "")) if cops != null else ""
	_check(cops != null and keeper.trespass_raised > raised and is_equal_approx(heat1, heat0) and heat1 == 0.0 and unseen.begins_with("unseen"),
		"S9 trespass unseen: inside at 03:00 with nobody about, \"trespass\" raised %d times, heat %.1f to %.1f; the police said \"%s\"" % [keeper.trespass_raised - raised, heat0, heat1, unseen])
	var witness: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), _v(place["in"]) + _inward() * 1.5 + Vector3(0, 0.1, 0)), "path": [_v(place["in"])], "transient": true})
	await _wait(2.5)
	var heat2 := float(cops.heat.get(1, 0.0)) if cops != null else -1.0
	if heat2 < 1.0 or heat0 != 0.0:          # (what to look at when S9 or S10 fails: Iteration 289 found a keeper seeing the closing tick this way)
		for body: Node3D in get_tree().get_nodes_in_group("npcs"):
			print("SHOPHOURS note: S10 a person %s at %.1f m, dead %s, knocked %.1f, frozen %s, keeper %s" % [body.name, body.global_position.distance_to(me.global_position), body.dead, body.knocked, body.freeze, body.get_meta("keeper", "-")])
		print("SHOPHOURS note: S10 the keepers %s, the host at %s, inside %s" % [str(keeper.stats), me.global_position, not keeper.place_at(me.global_position).is_empty()])
	_check(witness != null and heat2 >= 1.0, "S10 trespass seen: a town person stood inside with the host: heat %.1f (at least 1); the witness %s m from the host; the police's last \"%s\"" % [heat2,
		("%.1f" % witness.global_position.distance_to(me.global_position)) if is_instance_valid(witness) else "gone", str(cops.stats.get("last_unseen", "")) if cops != null else ""])
	if cops != null:
		cops.heat.erase(1)
	if is_instance_valid(witness):
		witness.queue_free()
	Rules.set_value("base:police", 0)

	# S14: the rule "The town keeps hours" off (T1's base:town_hours): every door open, at 03:00 too.
	me.teleport(_aside(1.0))
	Rules.set_value("base:time_of_day", 3.0)
	await _wait(0.6)
	var shut_on := _shut_here()
	Rules.set_value("base:town_hours", 0)
	await _wait(1.0)
	told = await _step("see")
	_check(shut_on and not _shut_here() and told is Dictionary and told.get("shut", true) == false, "S14 the rule base:town_hours off at 03:00: shut before (%s), open on the host (shut %s) and as the guest sees it (shut %s)" % [shut_on, _shut_here(), _said(told, "shut")])
	Rules.set_value("base:town_hours", 1)

	# S11: the hours, from the file's own text.
	var text := FileAccess.get_file_as_string("res://mods/base/hours/shops.json")
	var raw = JSON.parse_string(text)
	var wrong: Array = []
	var asked := 0
	if raw is Dictionary:
		for trade in ["pub", "shop", "filling", "baker"]:
			var span: Array = raw["trades"][trade]["open"]
			var a := float(span[0])
			var b := float(span[1])
			for h in [0.0, 3.0, 4.99, 5.0, 7.99, 8.0, 10.99, 11.0, 12.5, 17.99, 18.0, 22.5, 22.99, 23.0, 23.5]:
				var want: bool = (h >= a and h < b) if a < b else (a > b and (h >= a or h < b))
				if b - a >= 24.0:
					want = true
				asked += 1
				if keeper.open_at(trade, h) != want:
					wrong.append("%s at %.2f: %s" % [trade, h, keeper.open_at(trade, h)])
	var pub_from_file: bool = raw is Dictionary and raw["trades"]["pub"]["open"] == [11.0, 23.0] or (raw is Dictionary and str(raw["trades"]["pub"]["open"]) == "[11, 23]")
	_check(raw is Dictionary and wrong.is_empty() and asked == 60 and pub_from_file and keeper.trade_of("base:stanehollow_pub", {"id": "x", "walk_in": true}) == "pub",
		"S11 the hours from the file: %d answers asked, %d wrong %s; the pub's span in the file %s; the Plug and Feather's block keeps \"%s\"" % [asked, wrong.size(), wrong.slice(0, 3), raw["trades"]["pub"]["open"] if raw is Dictionary else "?", keeper.trade_of("base:stanehollow_pub", {"id": "x", "walk_in": true})])

	# S12: the doors from the record alone, the same as from the file read again and turned.
	var k := Vector2i(int(place["cell"][0]), int(place["cell"][1]))
	var cell: Dictionary = main.city.cells[k]
	var b_rec: Dictionary = cell["block"]["buildings"][int(place["index"])]
	var file_block = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/blocks/%s.json" % str(place["block"]).get_slice(":", 1)))
	var same := false
	var why := "the block's file was not read"
	if file_block is Dictionary:
		var turned: Dictionary = MapBuilder.turned(file_block, int(cell.get("turn", 0)))
		var b_file: Dictionary = {}
		for b in turned.get("buildings", []):
			if str(b.get("id", "")) == str(b_rec.get("id", "?")):
				b_file = b
		var o := Vector3(1, 2, 3)
		var from_rec: Array = keeper.doors_of(b_rec, o)
		var from_file: Array = keeper.doors_of(b_file, o)
		same = not from_rec.is_empty() and str(from_rec) == str(from_file)
		why = "%d doors from the record, %d from the file, the same %s" % [from_rec.size(), from_file.size(), same]
	_check(same, "S12 Part 9 (a): a kept square shuts as a built one: the keeper's doors come from the block's record alone (%s)" % why)

	# S13: the stamp does not take the hours in.
	Baked.forget()
	var before := Baked.stamp_of(main.city, k)
	var shops: Dictionary = Mods.data("hours").get("base:shops", {})
	var was = shops.get("trades", {}).get("shop", {}).get("open", [8, 18])
	if shops.has("trades"):
		shops["trades"]["shop"]["open"] = [7, 19]
	Baked.forget()
	var after := Baked.stamp_of(main.city, k)
	if shops.has("trades"):
		shops["trades"]["shop"]["open"] = was
	Baked.forget()
	_check(shops.has("trades") and before == after and not Baked.SHAPERS.has("res://core/hours_keeper.gd"),
		"S13 Part 9 (b): the square %s's stamp is the same before and after the shop's hours changed (%s); the keeper is not a shaper (%s)" % [k, before == after, not Baked.SHAPERS.has("res://core/hours_keeper.gd")])

	Net.share("shophourscheck", {"step": "done", "n": 999})
	await _wait(0.5)
	_end()


## The nearest place to the spawn that keeps a trade and has a door, from the blocks' records.
func _find_place() -> Dictionary:
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector2(float(s[0]), float(s[2]))
	var cs: float = main.city.cell_size
	var best := {}
	var best_d := INF
	for k: Vector2i in main.city.cells:
		var cell: Dictionary = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if not keeper.places.has(block_id) or Vector2(k.x * cs, k.y * cs).distance_to(spawn) > 1500.0:
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			var trade: String = keeper.trade_of(block_id, b)
			if trade != "shop":
				continue
			var p: Array = b["pos"]
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			var floor_y: float = main.city.surface(c.x, c.y)
			var list: Array = keeper.doors_of(b, Vector3(c.x, floor_y, c.y))
			if list.is_empty() or c.distance_to(spawn) >= best_d:
				continue
			best_d = c.distance_to(spawn)
			var door: Vector3 = list[0]["at"]
			var way := Vector3(door.x - c.x, 0, door.z - c.y)
			way = Vector3(signf(way.x), 0, 0) if absf(way.x) > absf(way.z) and (list[0]["size"] as Vector3).x < (list[0]["size"] as Vector3).z else Vector3(0, 0, signf(way.z))
			var foot := Vector3(door.x, floor_y + 0.15, door.z)
			best = {"cell": [k.x, k.y], "index": i, "block": block_id, "building": str(b.get("id", "")), "trade": trade, "floor": floor_y,
				"door": [foot.x, foot.y, foot.z], "out": _a(foot + way * 1.5), "in": _a(foot - way * 3.0), "way": _a(way)}
	return best


func _a(v: Vector3) -> Array:
	return [v.x, v.y, v.z]


func _v(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


## A spot outside, beside the door and out of its line: `side` 1 for the host, -1 for the guest.
func _aside(side: float) -> Vector3:
	var way := _v(place["way"])
	return _v(place["out"]) + way * 1.0 + Vector3(way.z, 0, -way.x) * 2.5 * side


func _inward() -> Vector3:
	return -_v(place["way"])


## The keeper's record of the place's door on this machine, or {}.
func _record() -> Dictionary:
	var k := "%d,%d:%d:0" % [int(place["cell"][0]), int(place["cell"][1]), int(place["index"])]
	return keeper.doors.get(k, {})


func _shut_here() -> bool:
	var d := _record()
	return not d.is_empty() and keeper.is_shut(d)


func _drawn_here() -> bool:
	var d := _record()
	return not d.is_empty() and ((d["box"] as Dictionary)["mesh"] as MeshInstance3D).visible


## The body walked straight through the doorway, in (from 1.5 m outside) or out (from where it stands),
## with its own move_and_slide; steps of more than 0.5 m in one frame counted (a body moved, not walked).
func _walk(body: CharacterBody3D, inward: bool) -> Dictionary:
	if inward:
		var start := _v(place["out"])
		if body.is_local and multiplayer.is_server():
			body.teleport(start)
		else:
			body.global_position = start
		body.velocity = Vector3.ZERO
		await _wait(0.4)
	var way: Vector3 = _inward() if inward else _v(place["way"])
	if not inward:
		# (from inside, first to the doorway's line across, then straight out)
		var door := _v(place["door"])
		var at := body.global_position
		var side := Vector3(door.x - at.x, 0, door.z - at.z)
		side -= way * side.dot(way)
		body.set_physics_process(false)
		for i in int(Engine.physics_ticks_per_second * 1.0):
			if side.length() < 0.05:
				break
			body.velocity = side.normalized() * minf(WALK, side.length() * Engine.physics_ticks_per_second)
			body.move_and_slide()
			await get_tree().physics_frame
			at = body.global_position
			side = Vector3(door.x - at.x, 0, door.z - at.z)
			side -= way * side.dot(way)
		body.set_physics_process(true)
	body.set_physics_process(false)
	var from := body.global_position
	var last := from
	var jumps := 0
	for i in int(Engine.physics_ticks_per_second * 1.5):
		body.velocity = way * WALK
		body.move_and_slide()
		await get_tree().physics_frame
		if body.global_position.distance_to(last) > 0.5:
			jumps += 1
		last = body.global_position
	body.velocity = Vector3.ZERO
	body.set_physics_process(true)
	var end := body.global_position
	return {"inside": not keeper.place_at(end).is_empty(), "moved": snappedf(from.distance_to(end), 0.01), "jumps": jumps}


func _said(d, key: String) -> String:
	return "no answer" if not d is Dictionary else str(d.get(key, "?"))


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
	Net.share("shophourscheck", {"step": step, "n": _n})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("shophourscheck_place"):
		await get_tree().physics_frame
	place = Net.shared["shophourscheck_place"]
	keeper.shut_on_host_only = bool(Net.shared.get("shophourscheck_break", false))
	keeper.no_let_out = bool(Net.shared.get("shophourscheck_trap", false))
	var me: CharacterBody3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("shophourscheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"see":
				report = {"shut": _shut_here(), "drawn": _drawn_here(), "hour": keeper.hour_now()}
			"walk_in":
				report = await _walk(me, true)
			"walk_out":
				await _wait(0.3)
				report = await _walk(me, false)
				report["shut"] = _shut_here()
			"out":
				me.global_position = _aside(-1.0)
				me.velocity = Vector3.ZERO
				await _wait(0.4)
		guest_says.rpc_id(1, step, report)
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
	print("CHECK ", "ok" if ok else "FAIL", ": shophours, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: shophours, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("SHOPHOURS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
