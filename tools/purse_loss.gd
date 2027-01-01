extends Node
## Check: what you carry is lost when you are caught or killed; the bank keeps the rest (item 497;
## core/purse_loss.gd, core/bank.gd died() and busted(), mods/base/police/response.json).
##     host:  -- --host --purseloss --port=N
##     guest: -- --join=127.0.0.1 --purseloss --port=N      (started within 30 s of the host)
## Host, the Money rule on, with the guest:
##   P1 the guest banks some and dies: the account is all there, the purse is down by death.drops,
##      and the share lies as cash where they fell;                                        (=calls must FAIL)
##   P2 the host's own player walks over it and picks it up: its purse up by the share, the pile gone;
##   P3 the guest is arrested: the account is all there, the peak fine goes to the police once, the sum holds;
## Then the host alone, the Money rule off:
##   P4 a death and an arrest change no purse, no account, and lay no cash.
## Guest:
##   G1 it was told in one line each time (a death, an arrest), with what was lost;
##   G2 it drew the pile while it lay, and took it away once it was picked up;
##   G3 its shared purse and account are the host's numbers.
## Made fault: --purseloss-break=calls (the death and the arrest leave the purse alone).
## Ends with PURSELOSS: PASS or FAIL (host), PURSELOSS guest: PASS or FAIL.

var main: Node
var failed := 0
var told: Array = []
var fault := ""
var rejoin := "--busted-rejoin" in OS.get_cmdline_user_args()
var cops: Node


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node("base_police")
	Hooks.on("purse_told", func(info): told.append(str(info.text)))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--busted-break="):
			fault = arg.get_slice("=", 1)
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:money", 1)
	if "--purseloss-break=calls" in OS.get_cmdline_user_args():
		main.purse_loss.break_calls = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _host() -> void:
	var e = main.economy
	var b = main.bank
	var me: Node3D = main.local_player()
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	_say(guest != null, "a guest came")
	if guest == null:
		_end()
		return
	await _wait(4.0)
	var gid := int(guest.peer_id)
	var gk := "peer %d" % gid
	var ws: Node = main.world_save
	var key: String = ws.keys.get(gid, "")
	_say(key != "", "guest identified")
	var drops := float(e.money("death", {}).get("drops", 0.25))

	# --- P1: banked, then killed ---
	e.move(e.TOWN, "purse:" + gk, 200 - e.purse(gk), "test")
	b.deposit(gk, 80)
	var purse0: int = e.purse(gk)
	var fell: Vector3 = guest.global_position
	main.combat.damage(guest, 100000.0)
	await _wait(0.5)
	var drop := int(floor(purse0 * drops))
	var piles: Dictionary = main.purse_loss.piles
	var pile: Array = piles.values()[0] if piles.size() == 1 else []
	_say(b.account(gk) == 80 and e.purse(gk) == purse0 - drop and drop > 0,
		"P1 died: account %d (want 80), purse %d from %d (want %d, death.drops %.2f)" % [b.account(gk), e.purse(gk), purse0, purse0 - drop, drops])
	_say(not pile.is_empty() and int(pile[1]) == drop and Vector2(pile[0].x, pile[0].z).distance_to(Vector2(fell.x, fell.z)) < 2.0,
		"P1 the share lies where they fell: %s (want %d near %s)" % [str(pile), drop, str(fell.snapped(Vector3.ONE * 0.1))])

	# --- P2: another player picks it up ---
	var mine0: int = e.purse("peer 1")
	if not pile.is_empty():
		me.global_position = pile[0] + Vector3.UP * 0.3
	await _wait(2.0)
	_say(e.purse("peer 1") == mine0 + drop and main.purse_loss.piles.is_empty() and drop > 0,
		"P2 the host walked over it: purse %d from %d (want +%d), piles left %d" % [e.purse("peer 1"), mine0, drop, main.purse_loss.piles.size()])

	# --- P3: arrested ---
	await _wait(4.0)        # (back from the dead)
	# Give the guest enough for two fines, so a repeat can be seen.
	e.move(e.TOWN, "purse:" + gk, 200 - e.purse(gk), "test")
	var police0: int = e.balance("chest:police")
	var total: int = e.sum_kept()
	var event := {}
	Hooks.on("player_busted", func(info): event.merge(info, true))
	cops.raise_rungs(gid, 2, 2, "Test")
	cops.heat[gid] = cops.response.level_at[0]
	if fault in ["current", "all"]:
		cops._forget(gid)
		cops.raise_rungs(gid, 1, 1, "Test")
	cops._bust(main, gid, guest)
	_say(e.purse(gk) == 50 and e.balance("chest:police") == police0 + 150 and b.account(gk) == 80,
		"P3 two stars cooled to one, want $150 taken and $50 left, got $%d left" % e.purse(gk))
	if fault == "all":
		e.move(e.TOWN, "purse:" + gk, 50 - e.purse(gk), "reset peak fault")
		e.move("chest:police", e.TOWN, e.balance("chest:police") - police0 - 150, "reset peak fault")
		event.peak = 2
	if fault in ["twice", "all"]:
		event["n"] = int(event.get("n", 0)) + 1
	Hooks.emit("player_busted", event)
	_say(e.purse(gk) == 50 and e.balance("chest:police") == police0 + 150, "P3 repeat charged twice")
	if fault in ["total", "all"]:
		e.to_town += 1
	_say(e.sum_kept() == total, "P3 money total changed")
	_say(told.size() == 1 and told[0].begins_with("Picked up") and cops.trial.is_empty(), "P3 guest receipt private")
	e.move("purse:peer 1", e.TOWN, e.purse("peer 1") - 8, "test")
	cops.raise_rungs(1, 1, 1, "Test")
	cops._bust(main, 1, me)
	_say(e.purse("peer 1") == 0 and e.balance("chest:police") == police0 + 158 and "$8" in told[-1], "P3 host shortfall forgiven")
	cops.raise_rungs(1, 1, 1, "Test")
	cops._bust(main, 1, me)
	_say(e.purse("peer 1") == 0 and e.balance("chest:police") == police0 + 158, "P3 empty purse")
	Net.share("purseloss_expect", {"ready": true})
	await _wait(2.0)

	# --- P4: the Money rule off ---
	Rules.set_value("base:money", 0)
	await _wait(0.5)
	e.move(e.TOWN, "purse:peer 1", 100, "test")
	var my0: int = e.purse("peer 1")
	var acc0: int = b.account("peer 1")
	var g0: int = e.purse(gk)
	main.combat.damage(me, 100000.0)
	cops.raise_rungs(gid, 1, 1, "Test")
	cops._bust(main, gid, guest)
	await _wait(1.0)
	_say(e.purse("peer 1") == my0 and b.account("peer 1") == acc0 and e.purse(gk) == g0 and main.purse_loss.piles.is_empty(),
		"P4 rule off: host purse %d (was %d), guest purse %d (was %d), piles %d" % [e.purse("peer 1"), my0, e.purse(gk), g0, main.purse_loss.piles.size()])
	_say(cops.trial.get("lines", []).any(func(line): return "BUSTED" in line), "P4 BUSTED still shown")
	Net.share("busted_done", true)
	await _wait(1.0)
	if rejoin:
		await _returning(gid, key)
	else:
		var back = e.get_script().new(e.cfg)
		var saved: Dictionary = JSON.parse_string(JSON.stringify(e.kept()))
		_say(back.keep_from(saved) and back.purse(key) == 50 and back.balance("account:" + key) == 80 and back.sum_kept() == e.sum_kept(), "P5 resident balances and total saved")
	_end()


func _returning(gid: int, key: String) -> void:
	var ws: Node = main.world_save
	var until := _now() + 30.0
	while ws.keys.has(gid) and _now() < until:
		await get_tree().physics_frame
	print("BUSTED REJOIN")
	until = _now() + 45.0
	while _now() < until:
		var peer := int(ws.keys.find_key(key)) if ws.keys.values().has(key) else 0
		if peer > 1 and peer != gid:
			var gk := "peer %d" % peer
			_say(main.economy.purse(gk) == 50 and main.bank.account(gk) == 80, "P5 rejoined under a new number with $50 and $80")
			Rules.set_value("base:money", 1)
			await _wait(3.0)
			return
		await get_tree().physics_frame
	_say(false, "P5 guest did not return")


func _guest() -> void:
	if "--busted-back" in OS.get_cmdline_user_args():
		var until := _now() + 20.0
		while not Net.shared.has("purses") and _now() < until:
			await get_tree().physics_frame
		var mine: Array = Net.shared.get("purses", {}).get(str(multiplayer.get_unique_id()), [])
		_say(mine == [50, 80], "G4 own balance after returning")
		_end_guest()
		return
	var most := 0
	var began := _now()
	while _now() - began < 90.0 and not Net.shared.has("purseloss_expect"):
		most = maxi(most, main.purse_loss.drawn())
		await get_tree().physics_frame
	await _wait(1.0)
	var want: Dictionary = Net.shared.get("purseloss_expect", {})
	_say(Net.shared.get("purses", {}).size() == 1, "G3 only my balance arrived")
	_say(cops.trial.get("lines", []).any(func(line): return "$150" in line and "$50" in line), "G1 private receipt on court screen")
	var mine: Array = Net.shared.get("purses", {}).get(str(multiplayer.get_unique_id()), [])
	var died := told.filter(func(t): return t.begins_with("You died"))
	var bust := told.filter(func(t): return t.begins_with("Arrested"))
	_say(died.size() == 1 and bust.size() == 1 and "$150" in bust[0] and "$50" in bust[0], "G1 guest: told once on dying and once on the arrest: %s" % str(told))
	_say(most >= 1 and main.purse_loss.drawn() == 0, "G2 guest: drew the pile (most %d), gone once picked up (now %d)" % [most, main.purse_loss.drawn()])
	_say(not want.is_empty() and mine.size() == 2 and int(mine[0]) == 50 and int(mine[1]) == 80,
		"G3 guest: its shared purse and account %s, want [50, 80]" % str(mine))
	while not Net.shared.has("busted_done") and _now() - began < 90.0:
		await get_tree().physics_frame
	_say(Net.shared.has("busted_done") and "BUSTED" in str(cops.trial.get("lines", [])), "G4 Money off still shows BUSTED")
	_end_guest()


func _end_guest() -> void:
	print("PURSELOSS guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _end() -> void:
	print("PURSELOSS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("PURSELOSS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
