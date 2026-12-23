extends RefCounted
## Open City Bank (item 325): where the town's takings go at closing, and what a player may keep
## out of a purse. Every amount moves through the economy's one mover (core/economy.gd), so the
## bank makes no money: what is in the vault came in the vans, out of the tills.
##
##     const Bank := preload("res://core/bank.gd")
##     var b = Bank.new(economy)
##     b.van_round("north", 19.0)            the van collects its stops' tills and banks them
##     b.deposit(key, 40) / b.withdraw(key, 40)   the counter or a cash machine
##     b.died(key)                           the purse drops its share; the account stays
##     b.busted(key)                         an arrest: the purse's 'arrest' share to the police; the account stays
##     b.hold_up(key, secs)                  a gun on a teller: the drawer, a little at a time
##     b.vault_try("time" | "drill" | "blow", hour, amount)   the vault opens only by its rules
##     b.van_hit("north", harm)              forcing the back doors; open, the cash spills
##
## The data is mods/base/economy/bank.json and work.json (their README says every key). The
## stores: "vault:bank", "drawer:bank", "till:bank" (the bank's own till, which pays its van
## crews), "van:<id>", "account:<record key>", and "cash:<n>" for money on the ground.
## What reaches the world (a van driven on the roads, cash things stood, the police called) goes
## out through the signals, for main and the police to act on.

signal spilled(van: String, bundles: Array)           # [{store, amount}]: cash to stand where the van is
signal alarm(level: int, why: String, silent: bool)    # the alarm: the police, at that level (silent: no bell in the hall)
signal paid(key: String, job: String, amount: int)

var e                                                  # the economy
var vans: Dictionary = {}                              # id -> {doors, open, round_day}
var vault := {"open": false, "drilled": 0.0, "blown": false}
var crews: Dictionary = {}                             # record key -> {job, van}
var alarms: Array = []                                 # [level, why]
var _drawer_frac := 0.0
var _cash_n := 0
var opened_day := -1
## Tests only (tools/bank.gd): "lockless" opens the vault at any hour; "keep" leaves the
## account to be taken on dying; "nospill" forces the doors and spills nothing.
var breaks: Dictionary = {}


func _init(economy) -> void:
	e = economy
	for v: Dictionary in cfg().get("vans", []):
		vans[str(v.get("id", ""))] = {"doors": float(v.get("doors", {}).get("health", 300)), "open": false, "round_day": -1}
	e.move(e.TOWN, "vault:bank", int(cfg().get("vault", {}).get("starts", 0)), "vault: what it held")
	# (item 794) another branch's vault is filled from the town only when a building places it
	# (core/bank_branches.gd), never for a branch the map does not use.


func cfg() -> Dictionary:
	return e.cfg.get("bank", {})


func title() -> String:
	return str(cfg().get("title", "Open City Bank"))


## The armed crew aboard a van: its 'crew' from data, less the players signed on to it.
func crew_of(id: String) -> int:
	var n := int(van_cfg(id).get("crew", 2))
	for key: String in crews:
		if crews[key].van == id:
			n -= 1
	return maxi(0, n)


func job_title(name: String) -> String:
	return str(job(name).get("name", name))


func job(name: String) -> Dictionary:
	return e.cfg.get("work", {}).get("work", {}).get(name, {})


func van_cfg(id: String) -> Dictionary:
	for v: Dictionary in cfg().get("vans", []):
		if str(v.get("id", "")) == id:
			return v
	return {}


func is_open(hour: float) -> bool:
	return e.HOURS.within(cfg().get("hours", [9, 16]), hour)


## The bank opens for the day: its drawer and its till filled to their floats from the town
## (the town's side, out of sight), once a day.
func open_for(hour: float) -> void:
	if opened_day == e.day or not is_open(hour):
		return
	opened_day = e.day
	var holds := int(cfg().get("drawer", {}).get("holds", 0))
	e.move(e.TOWN, "drawer:bank", maxi(0, holds - e.balance("drawer:bank")), "drawer: float")
	var flt := int(cfg().get("till", 0))
	e.move(e.TOWN, "till:bank", maxi(0, flt - e.balance("till:bank")), "till: float")
	vault.open = false


## Once a second on the host, the rule on (main._process): the day turned, the doors opened, the
## vans that are due sent round, the time lock shut out of hours. Returns the vans sent.
func tick(hour: float, day: int) -> Array:
	while e.day < day:
		e.new_day()
	open_for(hour)
	lock_check(hour)
	var sent := due(hour)
	for id: String in sent:
		van_round(id, hour)
	return sent


# --- (a) the armoured vans ----------------------------------------------------------------------

## The vans whose round falls due by `hour` today ('at', an hour after their stops have shut).
func due(hour: float) -> Array:
	var out: Array = []
	for v: Dictionary in cfg().get("vans", []):
		var id := str(v.get("id", ""))
		if vans.has(id) and vans[id].round_day != e.day and hour >= float(v.get("at", 20)):
			out.append(id)
	return out

## A van's round at `hour`: each stop's till banked into the van, then the van into the vault, and
## its signed-on crew paid out of the bank's till. A van robbed on the way (its doors open) brings
## nothing in. Returns what reached the vault. places: trade -> place ids on the round (a test or
## the map); a trade with none listed stands for one place named after it.
func van_round(id: String, hour: float, places: Dictionary = {}) -> int:
	var v: Dictionary = vans.get(id, {})
	var c := van_cfg(id)
	if v.is_empty() or v.round_day == e.day:
		return 0
	v.round_day = e.day
	var store := "van:" + id
	for t: String in c.get("stops", []):
		for place: String in places.get(t, [t]):
			e.bank_till(t, place, hour, store)
	if v.open:
		return 0
	var n: int = e.move(store, "vault:bank", e.balance(store), "bank: delivered")
	for key: String in crews:
		if crews[key].van == id:
			var w := job(crews[key].job)
			var got: int = e.move("till:" + str(w.get("from", "bank")), "purse:" + key, int(w.get("pay", 0)), "work: " + crews[key].job)
			paid.emit(key, crews[key].job, got)
	for key: String in crews.keys():
		if crews[key].van == id:
			crews.erase(key)
	return n


## Collecting only (the van out on its round, not yet at the bank): what a robber would find in it.
func van_collect(id: String, hour: float, places: Dictionary = {}) -> int:
	var store := "van:" + id
	var c := van_cfg(id)
	var n := 0
	for t: String in c.get("stops", []):
		for place: String in places.get(t, [t]):
			n += e.bank_till(t, place, hour, store)
	return n


## A hit on a van's back doors (a ram, a round, a bar): under 'least' it does nothing. Forced, the
## van spills what it carries as 'spill' bundles of cash, for main to stand on the road.
func van_hit(id: String, harm: float) -> Array:
	var v: Dictionary = vans.get(id, {})
	var d: Dictionary = van_cfg(id).get("doors", {})
	if v.is_empty() or v.open or harm < float(d.get("least", 20)):
		return []
	v.doors -= harm
	if v.doors > 0.0:
		return []
	v.open = true
	return spill(id)


func spill(id: String) -> Array:
	var store := "van:" + id
	var total: int = e.balance(store)
	var parts := maxi(1, int(van_cfg(id).get("spill", 6)))
	var out: Array = []
	if breaks.has("nospill"):
		return out
	for i in parts:
		var share := total / parts + (1 if i < total % parts else 0)
		if share <= 0:
			continue
		_cash_n += 1
		var cash := "cash:%s_%d" % [id, _cash_n]
		out.append({"store": cash, "amount": e.move(store, cash, share, "van spilled")})
	spilled.emit(id, out)
	return out


## Anybody picks up cash on the ground: all of it, into their purse.
func pick_up(key: String, cash: String) -> int:
	e.purse(key)
	return e.move(cash, "purse:" + key, e.balance(cash), "picked up")


# --- (c) the counter and the cash machines --------------------------------------------------------

func account(key: String) -> int:
	return e.balance("account:" + key)


func deposit(key: String, amount: int) -> int:
	e.purse(key)
	return e.move("purse:" + key, "account:" + key, amount, "deposit")


func withdraw(key: String, amount: int) -> int:
	e.purse(key)
	return e.move("account:" + key, "purse:" + key, amount, "withdraw")


## Dying drops money.json's death.drops of the purse as cash where the player fell; the account is
## the bank's to keep for them. Returns the cash store dropped ("" for none).
func died(key: String) -> String:
	var share := int(floor(e.purse(key) * float(e.money("death", {}).get("drops", 0.25))))
	if breaks.has("keep"):
		e.move("account:" + key, e.TOWN, account(key), "died")
	if share <= 0:
		return ""
	_cash_n += 1
	var cash := "cash:died_%d" % _cash_n
	e.move("purse:" + key, cash, share, "died")
	return cash


## An arrest: bank.json's arrest.takes of the purse goes to arrest.to (the police's store); the
## account is the bank's to keep for them. Returns what was taken.
func busted(key: String) -> int:
	var a: Dictionary = cfg().get("arrest", {})
	var share := int(floor(e.purse(key) * clampf(float(a.get("takes", 1.0)), 0.0, 1.0)))
	return e.move("purse:" + key, str(a.get("to", "chest:police")), share, "busted")


# --- (d) robbing it ---------------------------------------------------------------------------------

## A gun held on a teller for `secs`: the drawer comes out at 'rate' a second, and the alarm goes.
func hold_up(key: String, secs: float) -> int:
	e.purse(key)
	if alarms.is_empty() or alarms[-1][1] != "hold_up":
		raise("hold_up")
	_drawer_frac += float(cfg().get("drawer", {}).get("rate", 15)) * secs
	var n := int(floor(_drawer_frac))
	_drawer_frac -= n
	return e.move("drawer:bank", "purse:" + key, n, "robbed: drawer")


func raise(why: String) -> void:
	var a: Dictionary = cfg().get("alarm", {})
	alarms.append([int(a.get("level", 4)), why])
	alarm.emit(int(a.get("level", 4)), why, bool(a.get("silent", true)))


## The vault's door. "time": opens only within its time lock's hours. "drill": `amount` seconds of
## drilling added; opens at 'drill'. "blow": a blast of `amount` harm; opens at 'blow' or more. A
## drill or a blast sets off the silent alarm. Returns whether the door is open.
func vault_try(how: String, hour: float, amount: float = 0.0) -> bool:
	var v: Dictionary = cfg().get("vault", {})
	match how:
		"time":
			if breaks.has("lockless") or e.HOURS.inside(v.get("time_lock", [9, 16]), hour):
				vault.open = true
		"drill":
			raise("drill")
			vault.drilled += amount
			if vault.drilled >= float(v.get("drill", 90)):
				vault.open = true
		"blow":
			raise("blow")
			if amount >= float(v.get("blow", 400)):
				vault.open = true
				vault.blown = true
	return vault.open


## The time lock shuts the door again out of hours (a blown door stays open).
func lock_check(hour: float) -> void:
	var v: Dictionary = cfg().get("vault", {})
	if vault.open and not vault.blown and vault.drilled < float(v.get("drill", 90)) and not e.HOURS.inside(v.get("time_lock", [9, 16]), hour):
		vault.open = false


func vault_take(key: String, amount: int) -> int:
	if not vault.open:
		return 0
	e.purse(key)
	return e.move("vault:bank", "purse:" + key, amount, "robbed: vault")


# --- work: a van's crew -------------------------------------------------------------------------------

## Signing on, at the job's own place only (opt-in, never handed out). One job a player; a second
## replaces the first. Returns "" or why not.
func sign_on(key: String, name: String, at_place: String, van: String) -> String:
	var w := job(name)
	if w.is_empty():
		return "no such work"
	if str(w.get("place", "")) != at_place:
		return "not here"
	if str(w.get("kind", "")) == "round" and not vans.has(van):
		return "no such van"
	e.purse(key)
	crews[key] = {"job": name, "van": van}
	return ""


# --- (e) branches: any building a bank (item 794) ------------------------------------------------------
## mods/base/economy/branches.json names the branches: each one's money (hours, drawer, vault, alarm,
## the same keys as bank.json's) and where its counter, vault, staff and alarm stand in its building.
## "bank" is Open City Bank's own: its money stays bank.json's and the functions above, untouched.
## Another branch keeps "drawer:<id>" and "vault:<id>". An account is the player's, never a branch's:
## "account:<key>", paid in at one branch and out at any.
##     b.deposit_at(id, key, n) / b.withdraw_at(id, key, n)   the counter (its hours: core/bank_branches.gd)
##     b.hold_up_at(id, key, secs)        a gun on that branch's teller: its own drawer, its own alarm
##     b.vault_try_at(id, how, hour, amount) / b.vault_take_at(id, key, n)
## Tests only: breaks "own" keeps an account at each branch (so another branch cannot pay it out);
## "drawer" robs Open City Bank's drawer whichever branch is held up; core/bank_branches.gd reads
## "unarmed" (a hold-up with empty hands), "alarm" (the alarm sent at the building's origin) and "fund"
## (every branch in the file ticked and funded, placed or not).

const HOME := "bank"

signal branch_alarm(branch: String, level: int, why: String, silent: bool)

var branch: Dictionary = {}          # id -> {frac, opened_day, vault: {open, drilled, blown}, alarms: [[level, why]]}


func branches() -> Dictionary:
	return e.cfg.get("branches", {}).get("branches", {})


## branches.json whole: its "use" and "words" as well as its branches.
func branch_file() -> Dictionary:
	return e.cfg.get("branches", {})


## A branch's whole record: its places from branches.json; its money from there too, or bank.json's for "bank".
func branch_cfg(id: String) -> Dictionary:
	var where: Dictionary = branches().get(id, {})
	if id != HOME:
		return where
	var c: Dictionary = cfg().duplicate()
	c.merge(where, false)
	return c


func is_branch(id: String) -> bool:
	return id == HOME or branches().has(id)


func branch_title(id: String) -> String:
	return str(branch_cfg(id).get("title", title()))


func drawer_of(id: String) -> String:
	return "drawer:" + id


func vault_of(id: String) -> String:
	return "vault:" + id


func _account_at(id: String, key: String) -> String:
	if breaks.has("own") and id != HOME:
		return "account:%s:%s" % [id, key]
	return "account:" + key


func _state(id: String) -> Dictionary:
	if not branch.has(id):
		branch[id] = {"frac": 0.0, "opened_day": -1, "vault": {"open": false, "drilled": 0.0, "blown": false}, "alarms": []}
		e.move(e.TOWN, vault_of(id), int(branch_cfg(id).get("vault", {}).get("starts", 0)), "vault: what it held")
	return branch[id]


func branch_open(id: String, hour: float) -> bool:
	return e.HOURS.within(branch_cfg(id).get("hours", [9, 16]), hour)


## A branch's doors at `hour`: its drawer filled to its float once a day, its time lock shut out of
## hours. Open City Bank's own is left to tick() above.
func branch_tick(id: String, hour: float) -> void:
	if id == HOME or not branches().has(id):
		return
	var s := _state(id)
	var c := branch_cfg(id)
	if s.opened_day != e.day and branch_open(id, hour):
		s.opened_day = e.day
		var holds := int(c.get("drawer", {}).get("holds", 0))
		e.move(e.TOWN, drawer_of(id), maxi(0, holds - e.balance(drawer_of(id))), "drawer: float")
		s.vault.open = false
	var v: Dictionary = c.get("vault", {})
	if s.vault.open and not s.vault.blown and s.vault.drilled < float(v.get("drill", 90)) and not e.HOURS.inside(v.get("time_lock", [9, 16]), hour):
		s.vault.open = false


func deposit_at(id: String, key: String, amount: int) -> int:
	e.purse(key)
	return e.move("purse:" + key, _account_at(id, key), amount, "deposit: " + id)


func withdraw_at(id: String, key: String, amount: int) -> int:
	e.purse(key)
	return e.move(_account_at(id, key), "purse:" + key, amount, "withdraw: " + id)


func account_at(id: String, key: String) -> int:
	return e.balance(_account_at(id, key))


func hold_up_at(id: String, key: String, secs: float) -> int:
	if id == HOME:
		var a: Dictionary = cfg().get("alarm", {})
		var fresh: bool = alarms.is_empty() or alarms[-1][1] != "hold_up"
		var got := hold_up(key, secs)
		if fresh:
			branch_alarm.emit(HOME, int(a.get("level", 4)), "hold_up", bool(a.get("silent", true)))
		return got
	e.purse(key)
	var s := _state(id)
	if s.alarms.is_empty() or s.alarms[-1][1] != "hold_up":
		raise_at(id, "hold_up")
	s.frac += float(branch_cfg(id).get("drawer", {}).get("rate", 15)) * secs
	var n := int(floor(s.frac))
	s.frac -= n
	if breaks.has("short"):          # made fault (tools/bank_branches.gd B4): the teller hands over less than the rate says, the books balanced
		n = maxi(1, n - 5)
	return e.move(drawer_of(HOME if breaks.has("drawer") else id), "purse:" + key, n, "robbed: drawer " + id)


func raise_at(id: String, why: String) -> void:
	if id == HOME:
		raise(why)
		return
	var a: Dictionary = branch_cfg(id).get("alarm", {})
	_state(id).alarms.append([int(a.get("level", 4)), why])
	alarm.emit(int(a.get("level", 4)), why, bool(a.get("silent", true)))
	branch_alarm.emit(id, int(a.get("level", 4)), why, bool(a.get("silent", true)))


func alarms_at(id: String) -> Array:
	return alarms if id == HOME else _state(id).alarms


func vault_open_at(id: String) -> bool:
	return bool(vault.open) if id == HOME else bool(_state(id).vault.open)


func vault_try_at(id: String, how: String, hour: float, amount: float = 0.0) -> bool:
	if id == HOME:
		return vault_try(how, hour, amount)
	var v: Dictionary = branch_cfg(id).get("vault", {})
	var s: Dictionary = _state(id).vault
	match how:
		"time":
			if breaks.has("lockless") or e.HOURS.inside(v.get("time_lock", [9, 16]), hour):
				s.open = true
		"drill":
			raise_at(id, "drill")
			s.drilled += amount
			if s.drilled >= float(v.get("drill", 90)):
				s.open = true
		"blow":
			raise_at(id, "blow")
			if amount >= float(v.get("blow", 400)):
				s.open = true
				s.blown = true
	return s.open


func vault_take_at(id: String, key: String, amount: int) -> int:
	if id == HOME:
		return vault_take(key, amount)
	if not _state(id).vault.open:
		return 0
	e.purse(key)
	return e.move(vault_of(id), "purse:" + key, amount, "robbed: vault " + id)
