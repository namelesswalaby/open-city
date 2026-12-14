extends Node
## Check: what you carry is lost when you are caught or killed; the bank keeps the rest (item 497;
## core/purse_loss.gd, core/bank.gd died() and busted(), mods/base/economy/bank.json "arrest").
##     host:  -- --host --purseloss --port=N
##     guest: -- --join=127.0.0.1 --purseloss --port=N      (started within 30 s of the host)
## Host, the Money rule on, with the guest:
##   P1 the guest banks some and dies: the account is all there, the purse is down by death.drops,
##      and the share lies as cash where they fell;                                        (=calls must FAIL)
##   P2 the host's own player walks over it and picks it up: its purse up by the share, the pile gone;
##   P3 the guest is arrested: the account is all there, the purse down by arrest.takes, to the police;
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


func run(m: Node) -> void:
	main = m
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
	var drops := float(e.money("death", {}).get("drops", 0.25))
	var takes := float(b.cfg().get("arrest", {}).get("takes", 1.0))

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
	var purse1: int = e.purse(gk)
	var police0: int = e.balance(str(b.cfg().get("arrest", {}).get("to", "police")))
	Hooks.emit("player_busted", {"id": gid})
	await _wait(0.5)
	var took := int(floor(purse1 * takes))
	var police1: int = e.balance(str(b.cfg().get("arrest", {}).get("to", "police")))
	_say(b.account(gk) == 80 and e.purse(gk) == purse1 - took and police1 == police0 + took and took > 0,
		"P3 arrested: account %d (want 80), purse %d from %d (want %d, arrest.takes %.2f), the police %d from %d" % [b.account(gk), e.purse(gk), purse1, purse1 - took, takes, police1, police0])
	Net.share("purseloss_expect", {"purse": e.purse(gk), "account": b.account(gk)})
	await _wait(2.0)

	# --- P4: the Money rule off ---
	Rules.set_value("base:money", 0)
	await _wait(0.5)
	e.move(e.TOWN, "purse:peer 1", 100, "test")
	var my0: int = e.purse("peer 1")
	var acc0: int = b.account("peer 1")
	var g0: int = e.purse(gk)
	main.combat.damage(me, 100000.0)
	Hooks.emit("player_busted", {"id": gid})
	await _wait(1.0)
	_say(e.purse("peer 1") == my0 and b.account("peer 1") == acc0 and e.purse(gk) == g0 and main.purse_loss.piles.is_empty(),
		"P4 rule off: host purse %d (was %d), guest purse %d (was %d), piles %d" % [e.purse("peer 1"), my0, e.purse(gk), g0, main.purse_loss.piles.size()])
	await _wait(4.0)        # (the guest gives its verdicts)
	_end()


func _guest() -> void:
	Hooks.on("purse_told", func(info): told.append(str(info.text)))
	var most := 0
	var began := _now()
	while _now() - began < 90.0 and not Net.shared.has("purseloss_expect"):
		most = maxi(most, main.purse_loss.drawn())
		await get_tree().physics_frame
	await _wait(1.0)
	var want: Dictionary = Net.shared.get("purseloss_expect", {})
	var mine: Array = Net.shared.get("purses", {}).get(str(multiplayer.get_unique_id()), [])
	var died := told.filter(func(t): return t.begins_with("You died"))
	var bust := told.filter(func(t): return t.begins_with("Arrested"))
	_say(died.size() == 1 and bust.size() == 1, "G1 guest: told once on dying and once on the arrest: %s" % str(told))
	_say(most >= 1 and main.purse_loss.drawn() == 0, "G2 guest: drew the pile (most %d), gone once picked up (now %d)" % [most, main.purse_loss.drawn()])
	_say(not want.is_empty() and mine.size() == 2 and int(mine[0]) == int(want["purse"]) and int(mine[1]) == int(want["account"]),
		"G3 guest: its shared purse and account %s, the host's %s" % [str(mine), str(want)])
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
