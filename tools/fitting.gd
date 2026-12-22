extends Node
## Check: try on clothes in a shop, and change your hair (item 792; core/wardrobe.gd, its shop part;
## core/homes/wardrobe.gd, the marker; mods/base/fittings/*.json, each shop's list and prices).
## Both copies run it, the host and one guest:
##     host:  -- --host --fitting
##     guest: -- --join=127.0.0.1 --fitting --player-secret=fitting-guest --look-file=fitting-guest
## A small test place of its own: the host sets a fitting room and a hairdresser's chair (markers with
## a `shop`) where the guest stands, and gives the guest's purse a known sum. The guest owns OWN.
##   F1  the guest tries a shirt on in the fitting room: the host has it, and its body on the host and
##       on the guest's own machine wears it.
##   F2  the guest puts it back unpaid: its own shirt again on both machines, nothing paid.
##   F3  the guest has a cut in the chair and pays: the purse is less by the chair's price (data), the
##       host keeps the hair, the guest's file has it and its own machine shows the purse.
##   F4  a part the chair does not sell (a shirt), sent raw by the guest: the host leaves it as owned,
##       and takes the hair it does sell.
##   F5  the guest tries a shirt on and walks out of the shop: the host puts back its own.
##   F7  the guest changes its cut quickly and pays at once (item 792, run 2): one cut sent, two more
##       steps and Pay within a fifth of a second. The host charges for the cut the screen showed, the
##       guest's file and both machines' bodies have it, and the purse is less by its price.
##   F8  the guest chooses a first cut and pays in the same frame (item 792, run 3): no try was ever
##       sent, so Pay carries the shop with the look; the host checks both against a marker near the
##       body, charges the cut's price, and the guest's file and purse have it.
##   F9  a Pay sent raw from 12 m away, with no try before it: the host finds no marker of that shop
##       near the body, charges nothing and keeps the look owned.
##   F6  the guest cannot pay (a purse of 5): refused, its own look put back, the purse as it was.
## The host's copy exits 1 when a verdict FAILs (and the sweep fails a SCRIPT ERROR on either copy).
## F9 faults, host only (item 800): `--fitting-break=charge` (20 debited before F9), `=nopay` (the guest sends no
## Pay), `=nostep` (the step is never asked). Each must FAIL F9 and nothing else.
## Break, on the host: `--fitting-break=free` (the host never puts a look back: F2, F5 and F6 must FAIL).

const Look := preload("res://core/look.gd")
const Mark := preload("res://core/homes/wardrobe.gd")
const CHECKS := 9
const OWN := {"pieces": {"hair": "hat", "beard": "beard"}, "colours": {"shirt": "#b3672d", "trousers": "#28452f"}}   # (none of it on the shops' lists: a step goes to the first)
const START := 200

var main: Node
var wardrobe: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	wardrobe = main.wardrobe
	if not multiplayer.is_server():
		await _guest()
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:money", 1)
	var guest := await _guest_body(60.0)
	if guest == null:
		_check(false, "a guest joined")
		_end()
		return
	var gid: int = guest.peer_id
	await _until(func(): return wardrobe.looks.has(gid), 10.0)
	await _wait(1.0)
	# The test place: a fitting room and a chair where the guest stands (the map places them in a block's scene).
	for s in [["base:fitting_room", Vector3(0.8, 0, 0)], ["base:hairdresser", Vector3(-0.8, 0, 0)]]:
		var mk: Node3D = Node3D.new()
		mk.set_script(Mark)
		mk.set("shop", s[0])
		main.add_child(mk)
		mk.global_position = guest.global_position + s[1]
	var e = main.economy
	var key := "peer %d" % gid
	e.purse(key)
	e.move("town", "purse:" + key, START, "test")
	e.move("purse:" + key, "town", e.balance("purse:" + key) - START, "test")
	main.purse_loss._share_purses()
	var cut: int = wardrobe.price_of("base:hairdresser", "pieces", "hair", "hair_short")

	# F1: a shirt tried on.
	var told = await _step("try_shirt")
	await _until(func(): return _wears(guest)["shirt"] == "3b6ea5", 3.0)
	var seen := _wears(guest)
	_check(told is Dictionary and told.get("shirt") == "3b6ea5" and seen["shirt"] == "3b6ea5" and seen["hair"] == "hat", "F1 the guest tries a shirt on: the host sees %s, the guest its own %s" % [JSON.stringify(seen), JSON.stringify(told)])

	# F2: put back unpaid.
	told = await _step("put_back")
	await _until(func(): return _wears(guest)["shirt"] == "b3672d", 3.0)
	seen = _wears(guest)
	_check(told is Dictionary and told.get("shirt") == "b3672d" and seen["shirt"] == "b3672d" and e.balance("purse:" + key) == START and wardrobe.looks.get(gid) == OWN, "F2 put back unpaid: the host sees %s, the guest %s, purse %d of %d" % [JSON.stringify(seen), JSON.stringify(told), e.balance("purse:" + key), START])

	# F3: a cut, paid for.
	told = await _step("cut_pay")
	seen = _wears(guest)
	var kept: Dictionary = OWN.duplicate(true)
	kept["pieces"]["hair"] = "hair_short"
	_check(cut > 0 and told is Dictionary and told.get("hair") == "hair_short" and told.get("file") == kept and int(told.get("purse", -1)) == START - cut and seen["hair"] == "hair_short" and e.balance("purse:" + key) == START - cut and wardrobe.paid.get(gid) == kept, "F3 a cut paid for (%d): the host sees %s, purse %d; the guest %s" % [cut, JSON.stringify(seen), e.balance("purse:" + key), JSON.stringify(told)])

	# F4: a part the chair does not sell.
	told = await _step("sneak")
	var took: Dictionary = wardrobe.looks.get(gid, {})
	_check(took.get("colours", {}).get("shirt") == "#b3672d" and took.get("pieces", {}).get("hair") == "hair_bun", "F4 a shirt sent raw at the hairdresser's is left as owned, the hair taken: %s" % JSON.stringify(took))
	await _step("raw_back")

	# F5: walks out wearing it.
	var before: int = e.balance("purse:" + key)
	told = await _step("walk_out")
	await _until(func(): return _wears(guest)["shirt"] == "b3672d", 3.0)
	seen = _wears(guest)
	_check(told is Dictionary and told.get("tried") == "3b6ea5" and told.get("shirt") == "b3672d" and not bool(told.get("open", true)) and seen["shirt"] == "b3672d" and e.balance("purse:" + key) == before and not wardrobe.trying.has(gid), "F5 walked out of the shop wearing it: put back; the host sees %s, the guest %s" % [JSON.stringify(seen), JSON.stringify(told)])

	# F7: a quick change of cut, then Pay at once: the last cut is the one bought.
	before = e.balance("purse:" + key)
	var top: int = wardrobe.price_of("base:hairdresser", "pieces", "hair", "hair_top")
	var long_: int = wardrobe.price_of("base:hairdresser", "pieces", "hair", "hair_long")
	told = await _step("quick_pay")
	await _until(func(): return _wears(guest)["hair"] == "hair_top", 3.0)
	seen = _wears(guest)
	var topped: Dictionary = kept.duplicate(true)
	topped["pieces"]["hair"] = "hair_top"
	_check(top != long_ and told is Dictionary and _pay_sum(str(told.get("shown", ""))) == top and told.get("hair") == "hair_top" and told.get("file") == topped and int(told.get("purse", -1)) == before - top and seen["hair"] == "hair_top" and e.balance("purse:" + key) == before - top and wardrobe.paid.get(gid) == topped, "F7 a quick change then Pay: the screen showed %s; the host sees %s, purse %d of %d (the cut %d, the one before it %d); the guest %s" % [str(told.get("shown", "?")) if told is Dictionary else "?", JSON.stringify(seen), e.balance("purse:" + key), before, top, long_, JSON.stringify(told)])

	# F8: a first cut chosen and paid for at once, before any try reaches the host.
	before = e.balance("purse:" + key)
	var bun: int = wardrobe.price_of("base:hairdresser", "pieces", "hair", "hair_bun")
	told = await _step("pay_first")
	await _until(func(): return _wears(guest)["hair"] == "hair_bun", 3.0)
	seen = _wears(guest)
	var bunned: Dictionary = topped.duplicate(true)
	bunned["pieces"]["hair"] = "hair_bun"
	_check(bun > 0 and bun != top and told is Dictionary and _pay_sum(str(told.get("shown", ""))) == bun and told.get("hair") == "hair_bun" and told.get("file") == bunned and int(told.get("purse", -1)) == before - bun and seen["hair"] == "hair_bun" and e.balance("purse:" + key) == before - bun and wardrobe.paid.get(gid) == bunned and not wardrobe.trying.has(gid), "F8 a first cut paid for in the same frame: the screen showed %s; the host sees %s, purse %d of %d (the cut %d); the guest %s" % [str(told.get("shown", "?")) if told is Dictionary else "?", JSON.stringify(seen), e.balance("purse:" + key), before, bun, JSON.stringify(told)])

	# F9: a raw Pay far from the shop, no try before it.
	before = e.balance("purse:" + key)
	var fault := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fitting-break="):
			fault = a.substr(16)
	if fault == "charge":        # (harness only: the shop's rejection is untouched; 20 goes out of the purse first)
		e.move("purse:" + key, "town", 20, "test")
		main.purse_loss._share_purses()
	told = await _step("pay_far", fault == "nopay") if fault != "nostep" else null
	var left_words := str(wardrobe.shop_def("base:hairdresser").get("words", {}).get("left", ""))
	var heard := str(told.get("heard", "")) if told is Dictionary else ""
	_check(left_words != "" and heard == left_words and e.balance("purse:" + key) == before and wardrobe.paid.get(gid) == bunned and wardrobe.looks.get(gid) == bunned and not wardrobe.trying.has(gid), "F9 a raw Pay from 12 m away: the guest was told %s (wanted %s), purse %d of %d, the host keeps %s" % [JSON.stringify(heard), JSON.stringify(left_words), e.balance("purse:" + key), before, JSON.stringify(wardrobe.paid.get(gid))])

	# F6: cannot pay.
	e.move("purse:" + key, "town", e.balance("purse:" + key) - 5, "test")
	main.purse_loss._share_purses()
	told = await _step("too_dear")
	await _until(func(): return _wears(guest)["trousers"] == "28452f", 3.0)
	seen = _wears(guest)
	_check(told is Dictionary and told.get("tried") == "6b5d4d" and told.get("trousers") == "28452f" and seen["trousers"] == "28452f" and e.balance("purse:" + key) == 5 and wardrobe.paid.get(gid) == wardrobe.looks.get(gid), "F6 too dear: put back; the host sees %s, purse %d; the guest %s" % [JSON.stringify(seen), e.balance("purse:" + key), JSON.stringify(told)])

	_n += 1
	Net.share("fittingcheck", {"step": "done", "n": _n})
	await _wait(0.5)
	_end()


func _wears(p: Node) -> Dictionary:
	var out := {"hair": "?", "beard": "?", "shirt": "?", "trousers": "?"}
	if p == null or p.get("figure") == null:
		return out
	var fig: Node3D = p.figure
	out["hair"] = str(fig.look.get("hair", "?"))
	out["beard"] = str(fig.look.get("beard", "?"))
	for role in ["shirt", "trousers"]:
		if fig.roles.has(role):
			out[role] = Look.color_of(fig.roles[role]).to_html(false)
	return out


func _guest_body(limit: float) -> Node3D:
	var t := 0.0
	while t < limit:
		for p in main.players.get_children():
			if not p.is_local and not p.is_queued_for_deletion():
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


func _step(step: String, skip_pay := false) -> Variant:
	_n += 1
	_from_guest.erase(step)
	Net.share("fittingcheck", {"step": step, "n": _n, "skip_pay": skip_pay})
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	wardrobe.save_look(OWN.duplicate(true))
	wardrobe.mine = wardrobe.load_look()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var done := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("fittingcheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"try_shirt":
				wardrobe.open_screen("base:fitting_room")
				wardrobe._step("colours", "shirt", 1)
				await _until(func(): return _wears(me)["shirt"] == "3b6ea5", 3.0)
				report = _wears(me)
			"put_back":
				wardrobe.close_screen(false)
				await _until(func(): return _wears(me)["shirt"] == "b3672d", 3.0)
				report = _wears(me)
			"cut_pay":
				wardrobe.open_screen("base:hairdresser")
				wardrobe._step("pieces", "hair", 1)
				await _until(func(): return _wears(me)["hair"] == "hair_short", 3.0)
				wardrobe.close_screen(true)
				await _until(func(): return wardrobe.mine.get("pieces", {}).get("hair") == "hair_short", 3.0)
				await _wait(0.5)
				report = _wears(me)
				report["file"] = wardrobe.load_look()
				report["purse"] = int((Net.shared.get("purses", {}).get(str(me.peer_id), [-1]) as Array)[0])
			"sneak":
				var raw: Dictionary = wardrobe.mine.duplicate(true)
				raw["pieces"]["hair"] = "hair_bun"
				raw["colours"]["shirt"] = "#2f2f35"
				await _wait(0.3)
				wardrobe.try_on.rpc_id(1, "base:hairdresser", raw)      # as a changed game would send it
				await _wait(0.6)
			"raw_back":
				wardrobe.put_back.rpc_id(1)
				await _until(func(): return _wears(me)["hair"] == "hair_short", 3.0)
			"walk_out":
				wardrobe.open_screen("base:fitting_room")
				wardrobe._step("colours", "shirt", 1)
				await _until(func(): return _wears(me)["shirt"] == "3b6ea5", 3.0)
				report["tried"] = _wears(me)["shirt"]
				var from := me.global_position
				me.global_position = from + Vector3(12, 0, 0)
				await _until(func(): return not wardrobe._screen.visible and _wears(me)["shirt"] == "b3672d", 4.0)
				report["shirt"] = _wears(me)["shirt"]
				report["open"] = wardrobe._screen.visible
				me.global_position = from
				await _wait(0.5)
			"quick_pay":
				wardrobe.open_screen("base:hairdresser")
				wardrobe._step("pieces", "hair", 1)            # (hair_long: sent on the next frame)
				await get_tree().process_frame
				await get_tree().process_frame
				await _wait(0.05)
				wardrobe._step("pieces", "hair", 1)            # (hair_bun, then hair_top: still waiting to be sent)
				wardrobe._step("pieces", "hair", 1)
				await _wait(0.05)
				report["shown"] = _pay_label()
				wardrobe.close_screen(true)
				await _until(func(): return wardrobe.mine.get("pieces", {}).get("hair") != "hair_short", 3.0)
				await _until(func(): return _wears(me)["hair"] == str(wardrobe.mine.get("pieces", {}).get("hair")), 3.0)
				await _wait(0.5)
				var w := _wears(me)
				report["hair"] = w["hair"]
				report["file"] = wardrobe.load_look()
				report["purse"] = int((Net.shared.get("purses", {}).get(str(me.peer_id), [-1]) as Array)[0])
			"pay_first":
				await _wait(0.3)
				wardrobe.open_screen("base:hairdresser")
				wardrobe._step("pieces", "hair", -1)           # (hair_top owned: one back is hair_bun)
				report["shown"] = _pay_label()
				wardrobe.close_screen(true)                    # (the same frame: no try has been sent)
				await _until(func(): return wardrobe.mine.get("pieces", {}).get("hair") == "hair_bun", 3.0)
				await _until(func(): return _wears(me)["hair"] == "hair_bun", 3.0)
				await _wait(0.5)
				report["hair"] = _wears(me)["hair"]
				report["file"] = wardrobe.load_look()
				report["purse"] = int((Net.shared.get("purses", {}).get(str(me.peer_id), [-1]) as Array)[0])
			"pay_far":
				var from := me.global_position
				me.global_position = from + Vector3(12, 0, 0)
				await _wait(0.5)
				var raw: Dictionary = wardrobe.mine.duplicate(true)
				raw["pieces"]["hair"] = "hair_long"
				main.toast_label.text = ""
				if not st.get("skip_pay", false):         # (--fitting-break=nopay: the request is taken out)
					wardrobe.pay_for.rpc_id(1, "base:hairdresser", raw)      # (as a changed game would send it)
				await _wait(0.6)
				report["heard"] = str(main.toast_label.text)         # (the shop's "left" words, fresh for this attempt)
				me.global_position = from
				await _wait(0.5)
			"too_dear":
				await _wait(0.3)
				wardrobe.open_screen("base:fitting_room")
				wardrobe._step("colours", "trousers", -1)       # (the last in its list, the dearest)
				await _until(func(): return _wears(me)["trousers"] == "6b5d4d", 3.0)
				report["tried"] = _wears(me)["trousers"]
				wardrobe.close_screen(true)
				await _until(func(): return _wears(me)["trousers"] == "28452f", 3.0)
				report["trousers"] = _wears(me)["trousers"]
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


## The Pay button's words on the open screen ("" when there is none; a row being freed is not on it).
func _pay_label() -> String:
	var out := ""
	for b in wardrobe._rows.find_children("*", "Button", true, false):
		var gone := false
		var n: Node = b
		while n != null and n != wardrobe._rows:
			gone = gone or n.is_queued_for_deletion()
			n = n.get_parent()
		if not gone and str(b.text).begins_with("Pay"):
			out = str(b.text)
	return out


## The sum on a Pay button, the whole number after its sign ("Pay $125" is 125, never 25); -1 for none.
static func _pay_sum(label: String) -> int:
	var r := RegEx.create_from_string("^Pay \\D*(\\d+)$")
	var m := r.search(label)
	return int(m.get_string(1)) if m != null else -1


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
	print("CHECK ", "ok" if ok else "FAIL", ": fitting, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: fitting, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("FITTING: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(0 if failed == 0 else 1)
