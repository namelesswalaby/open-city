extends SceneTree
## Open City Bank and the money under it (item 325): core/economy.gd and core/bank.gd, run on the
## base mod's data with no game around them.
##   godot --headless --path . -s tools/bank.gd                       -> BANK: PASS
##   ... -s tools/bank.gd -- --bank-break=mint       a move puts money in without taking it out
##   ... -- --bank-break=lockless                    the vault's time lock opens at any hour
##   ... -- --bank-break=keep                        dying takes the account too
##   ... -- --bank-break=full                        a move into a full store takes it all and puts in what fits
##   ... -- --bank-break=nospill                     a van's doors forced spill nothing
## Each fault must end BANK: FAIL.

const Economy := preload("res://core/economy.gd")
const Bank := preload("res://core/bank.gd")

var fails: Array = []
var brk := ""


func _ok(what: String, good: bool, said: String = "") -> void:
	print("  %s %s%s" % ["ok  " if good else "FAIL", what, (": " + said) if said != "" else ""])
	if not good:
		fails.append(what)


func _json(path: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if d is Dictionary else {}


func _files() -> Dictionary:
	return {"money": _json("res://mods/base/economy/money.json"), "trades": _json("res://mods/base/economy/trades.json"),
		"bank": _json("res://mods/base/economy/bank.json"), "work": _json("res://mods/base/economy/work.json"),
		"shops": _json("res://mods/base/hours/shops.json")}


func _fresh():
	var e = Economy.new(_files())
	e.force = 1
	if brk == "mint":
		e.break_mint = true
	e.set("break_full", brk == "full")      # (by name, so the check runs on the code as it was too)
	var b = Bank.new(e)
	if brk in ["lockless", "keep", "nospill"]:
		b.breaks[brk] = true
	return [e, b]


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bank-break="):
			brk = a.get_slice("=", 1)
	var f := _files()
	var trades: Dictionary = f.trades.get("trades", {})
	var shop_trades: Dictionary = f.shops.get("trades", {})

	# The data: every trade with a till is a trade with hours, every van stops at trades, every job pays from a till.
	var bad: Array = []
	for t: String in trades:
		if not shop_trades.has(t):
			bad.append("trade " + t)
	for v: Dictionary in f.bank.get("vans", []):
		for s in v.get("stops", []):
			if not trades.has(s):
				bad.append("van %s stop %s" % [v.get("id"), s])
	for j: String in f.work.get("work", {}):
		if str(f.work.work[j].get("from", "")) != "bank" and not trades.has(str(f.work.work[j].get("from", ""))):
			bad.append("work " + j)
	_ok("the data names only trades that keep hours, and vans that stop at them", bad.is_empty(), str(bad))

	# 1. A day's tills arrive in the vault, and nothing is made from nothing.
	var eb = _fresh()
	var e = eb[0]
	var b = eb[1]
	var start: int = e.sum_kept()
	var vault0: int = e.balance("vault:bank")
	var places := {"baker": ["baker_1", "baker_2"], "shop": ["shop_1", "shop_2", "shop_3"], "pub": ["pub_1"], "filling": ["filling_1"]}
	var expect := 0
	for v: Dictionary in f.bank.get("vans", []):
		var at := float(v.get("at", 20))
		for t: String in v.get("stops", []):
			var span: Array = shop_trades[t].get("open", [0, 24])
			var a := float(span[0])
			var z := float(span[1]) if float(span[1]) > a else float(span[1]) + 24.0
			var hours := clampf(at, a, z) - a
			var each := int(floor(int(floor(float(trades[t].get("takings", 0)) * hours)) * (1.0 - float(trades[t].get("night", 0.2)))))
			expect += each * places[t].size()
	_ok("no van is due at noon, both by midnight", b.due(12.0).is_empty() and b.due(23.9).size() == 2, str(b.due(23.9)))
	var got := 0
	for id: String in b.due(23.9):
		got += b.van_round(id, float(b.van_cfg(id).get("at", 20)), places)
	_ok("the day's tills reach the vault, by the form (%d expected)" % expect, got == expect and e.balance("vault:bank") - vault0 == expect, "%d delivered, vault %d -> %d" % [got, vault0, e.balance("vault:bank")])
	var collected := 0
	for l: Array in e.ledger:
		if l[3] == "bank: collected":
			collected += l[2]
	_ok("what the vans collected is what the vault gained", collected == expect, "%d collected" % collected)
	_ok("no money from nothing: the counted stores and the town's net are the same sum", e.sum_kept() == start, "%d -> %d" % [start, e.sum_kept()])
	_ok("a second round the same day banks nothing", b.van_round("north", 20.0, places) == 0)
	_ok("a shut baker's drawer keeps its float and the night share", e.holds("baker", "baker_1", 19.0) == int(trades.baker.float) + int(floor(trades.baker.takings * 8)) - int(floor(int(floor(trades.baker.takings * 8)) * 0.8)), str(e.holds("baker", "baker_1", 19.0)))

	# A store is full at 'most': only what fits leaves the payer, and a price is taken whole or not at all.
	eb = _fresh()
	e = eb[0]
	var most := int(f.money.get("most", 0))
	e.purse("full")
	e.move(e.TOWN, "purse:full", most - 1 - e.balance("purse:full"), "test")
	e.purse("payer")
	start = e.sum_kept()
	var had: int = e.balance("purse:payer")
	var went: int = e.move("purse:payer", "purse:full", 5, "test")
	_ok("a purse with room for 1 takes 1 of 5, and the payer keeps the 4", went == 1 and e.balance("purse:full") == most and e.balance("purse:payer") == had - 1, "%d moved, the payer %d -> %d" % [went, had, e.balance("purse:payer")])
	_ok("a full purse takes nothing, and the ledger has no line for it", e.move("purse:payer", "purse:full", 5, "again") == 0 and e.ledger[-1][3] != "again")
	e.move(e.TOWN, "till:full", most - 1, "test")
	had = e.balance("purse:payer")
	_ok("a price a till has no room for is refused, and nothing is taken", not e.charge("payer", 5, "till:full", "test") and e.balance("purse:payer") == had, "the payer %d -> %d" % [had, e.balance("purse:payer")])
	_ok("nothing is lost at the limit", e.sum_kept() == start, "%d -> %d" % [start, e.sum_kept()])

	# 2. A van robbed spills what it carries.
	eb = _fresh()
	e = eb[0]
	b = eb[1]
	start = e.sum_kept()
	var carried: int = b.van_collect("north", 19.0, places)
	_ok("the van carries the takings out on its round", carried > 0 and e.balance("van:north") == carried, str(carried))
	_ok("a light blow does not force the doors", b.van_hit("north", 10.0).is_empty() and not b.vans.north.open)
	var bundles: Array = []
	for i in 10:
		bundles.append_array(b.van_hit("north", 50.0))
	var spilt := 0
	for c: Dictionary in bundles:
		spilt += e.balance(c.store)
	_ok("forced, the van spills all it carried as cash on the ground", b.vans.north.open and spilt == carried and e.balance("van:north") == 0 and bundles.size() == int(b.van_cfg("north").get("spill", 6)), "%d spilt in %d bundles of %d" % [spilt, bundles.size(), carried])
	var vault1: int = e.balance("vault:bank")
	_ok("a robbed van brings nothing to the vault", b.van_round("north", 19.0, places) == 0 and e.balance("vault:bank") == vault1)
	if not bundles.is_empty():
		var picked: int = b.pick_up("robber", bundles[0].store)
		_ok("the spilt cash is picked up into a purse", picked == bundles[0].amount and e.purse("robber") == int(f.money.start) + picked)
	_ok("the robbery made no money either", e.sum_kept() == start, "%d -> %d" % [start, e.sum_kept()])

	# 3. A deposit survives dying; the purse drops its share.
	eb = _fresh()
	e = eb[0]
	b = eb[1]
	var s0: int = int(f.money.start)
	_ok("a new player has the start", e.purse("p1") == s0, str(e.purse("p1")))
	_ok("a deposit moves purse to account", b.deposit("p1", 40) == 40 and b.account("p1") == 40 and e.purse("p1") == s0 - 40)
	_ok("a deposit over the purse moves only what is there", b.deposit("p1", 1000) == s0 - 40 and e.purse("p1") == 0)
	b.withdraw("p1", 20)
	var cash: String = b.died("p1")
	var drop := int(floor(20 * float(f.money.death.drops)))
	_ok("dying drops the purse's share as cash", e.balance(cash) == drop and e.purse("p1") == 20 - drop, "%d dropped" % e.balance(cash))
	_ok("dying leaves the account whole", b.account("p1") == s0 - 20, str(b.account("p1")))
	_ok("with the rule off a price is yes and nothing moves", _off_charges())
	var sum_before: int = e.sum_kept()
	var back = Economy.new(_files())
	var read_ok: bool = back.keep_from(JSON.parse_string(JSON.stringify(e.kept())))
	_ok("the account is kept with the world file and read back whole", read_ok and back.balance("account:p1") == s0 - 20 and back.purse("p1") == 20 - drop and back.sum_kept() == sum_before, "%s, %d" % [read_ok, back.balance("account:p1")])
	_ok("a money part that is not right is left out", not back.keep_from({"stores": {"account:x": -5}}) and not back.keep_from({"stores": {"nokind": 5}}) and not back.keep_from("x"))

	# Item 690: an arrest with cash, kept and read back, loses nothing; old bare "police" reads too.
	b.withdraw("p1", 30)
	var held: int = e.purse("p1")
	var taken: int = b.busted("p1", held)
	var sum2: int = e.sum_kept()
	var back2 = Economy.new(_files())
	var ok2: bool = back2.keep_from(JSON.parse_string(JSON.stringify(e.kept())))
	_ok("an arrest with cash is kept and read back, the sum held", held > 0 and taken == held and ok2 and back2.sum_kept() == sum2 and back2.balance("account:p1") == e.balance("account:p1"), "%s %d/%d" % [ok2, taken, held])
	var legacy := {"stores": {"police": 7, "account:p1": 5, "chest:police": 3}}
	var back3 = Economy.new(_files())
	_ok("an old save's bare police store is read as the police's chest, mixed saves merged", back3.keep_from(legacy) and back3.balance("chest:police") == 10 and back3.balance("account:p1") == 5)

	# 4. The vault opens only by its rules.
	eb = _fresh()
	e = eb[0]
	b = eb[1]
	var lock: Array = f.bank.vault.time_lock
	_ok("out of hours the time lock holds the door", not b.vault_try("time", fposmod(float(lock[1]) + 3.0, 24.0)))
	_ok("nothing is taken from a shut vault", b.vault_take("thief", 500) == 0)
	_ok("in its hours the time lock opens", b.vault_try("time", float(lock[0]) + 1.0))
	b.lock_check(fposmod(float(lock[1]) + 1.0, 24.0))
	_ok("and shuts it again after them", not b.vault.open)
	var drill := float(f.bank.vault.drill)
	_ok("drilled short of its time, the door holds", not b.vault_try("drill", 2.0, drill * 0.6))
	_ok("a drill sets off the silent alarm at its level", not b.alarms.is_empty() and b.alarms[-1][0] == int(f.bank.alarm.level))
	_ok("drilled through, it opens at night", b.vault_try("drill", 2.0, drill * 0.5))
	var v0: int = e.balance("vault:bank")
	_ok("open, the vault can be emptied", b.vault_take("thief", v0) == v0 and e.balance("vault:bank") == 0)
	eb = _fresh()
	b = eb[1]
	_ok("a small charge does not blow it", not b.vault_try("blow", 2.0, float(f.bank.vault.blow) * 0.5))
	_ok("a big one does, and it stays open", b.vault_try("blow", 2.0, float(f.bank.vault.blow)) and (func(): b.lock_check(3.0); return b.vault.open).call())

	# 5. A gun on a teller: the drawer comes out a little at a time, and the police are called.
	eb = _fresh()
	e = eb[0]
	b = eb[1]
	b.open_for(10.0)
	var holds := int(f.bank.drawer.holds)
	var rate := float(f.bank.drawer.rate)
	var first: int = b.hold_up("gun", 1.0)
	_ok("one second of a hold-up brings the rate", first == int(rate), str(first))
	_ok("and raises the alarm", b.alarms.size() == 1 and b.alarms[0][1] == "hold_up")
	for i in 200:
		b.hold_up("gun", 1.0)
	_ok("the drawer gives what it holds and no more", e.purse("gun") == int(f.money.start) + holds and e.balance("drawer:bank") == 0, str(e.purse("gun")))

	# 6. Work: the van's crew, signed on at the bay, paid from the bank's own till.
	eb = _fresh()
	e = eb[0]
	b = eb[1]
	start = e.sum_kept()
	b.open_for(10.0)
	_ok("signing on anywhere but the bay is refused", b.sign_on("d", "van_driver", "shop_1", "north") == "not here")
	_ok("at the bay, the driver and the guard sign on", b.sign_on("d", "van_driver", "bank_bay", "north") == "" and b.sign_on("g", "van_guard", "bank_bay", "north") == "")
	var till0: int = e.balance("till:bank")
	b.van_round("north", 19.0, places)
	var pay: int = int(f.work.work.van_driver.pay) + int(f.work.work.van_guard.pay)
	_ok("the crew is paid per round", e.purse("d") == int(f.money.start) + int(f.work.work.van_driver.pay) and e.purse("g") == int(f.money.start) + int(f.work.work.van_guard.pay))
	_ok("out of the bank's till, which falls by the same", till0 - e.balance("till:bank") == pay, "%d -> %d" % [till0, e.balance("till:bank")])
	_ok("and the crew is off the job once paid", b.crews.is_empty())
	_ok("the wages made no money", e.sum_kept() == start, "%d -> %d" % [start, e.sum_kept()])

	print("BANK: %s%s" % ["PASS" if fails.is_empty() else "FAIL", "" if fails.is_empty() else " (" + ", ".join(fails) + ")"])
	quit(0 if fails.is_empty() else 1)


func _off_charges() -> bool:
	var e = Economy.new(_files())
	e.force = 0
	var n: int = e.ledger.size()
	return e.charge("q", 999999, "town", "test") and e.ledger.size() == n
