extends RefCounted
## The economy's core (docs/economy.md, rules E1 to E4; item 325): money is in places, and one
## mover moves it.
##
##     const Economy := preload("res://core/economy.gd")
##     var e = Economy.new()            # reads mods' economy/*.json (or e.setup(files) in a test)
##     e.move("town", "till:baker_3", 40, "float")   -> 40, a line in the ledger
##     e.purse("ab12...")              what a player carries (begun at money.json's 'start')
##
## Stores are named "<kind>:<id>": purse, till, pocket, cash, chest, account, van, vault, drawer.
## Every one is counted except "town", the honest name for what is out of sight (where takings
## come from, where fines go). Nothing but move() writes a store, so the sum of every counted
## store plus what has gone to the town, net, is fixed from the moment a world begins (E11):
## sum_kept() is that sum, and a check compares it with the start.
##
## E3, one gate: on() reads the rule base:money and nothing else does. Off, charge() answers yes
## and moves nothing.

const RULE := "base:money"
const FOLDER := "economy"
const TOWN := "town"
const HOURS := preload("res://core/hours.gd")

signal money_moved(from: String, to: String, amount: int, why: String)

var cfg: Dictionary = {}          # money.json, trades.json, bank.json, work.json, merged: {"money": {...}, ...}
var stores: Dictionary = {}       # store name -> int (counted stores only)
var to_town := 0                  # net sent to "town" (taken from it counts below nought)
var ledger: Array = []            # the last N moves: [from, to, amount, why]
var force := -1                   # tests: 1 or 0 decides on() without the Rules node
var shop_hours: Dictionary = {}   # trade -> [from, until]: hours/shops.json's 'open' (setup() or the mods)
var day := 0                      # the world's day; a till's note is dropped when it turns
var collected: Dictionary = {}    # till store -> [amount banked today, day]
## Tests only: tools/bank.gd --bank-break=mint makes a move put money in without taking it out.
var break_mint := false
## Tests only: --bank-break=full makes a move into a full store take it all and put in what fits, as before.
var break_full := false


func _init(files: Dictionary = {}) -> void:
	setup(files if not files.is_empty() else _from_mods())


## files: {"money": {...}, "trades": {...}, "bank": {...}, "work": {...}, "shops": hours/shops.json}
func setup(files: Dictionary) -> void:
	cfg = files
	shop_hours = {}
	var trades: Dictionary = files.get("shops", {}).get("trades", {})
	for t: String in trades:
		shop_hours[t] = trades[t].get("open", [0, 24])


static func _from_mods() -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var mods: Node = tree.root.get_node_or_null("Mods") if tree else null
	var out := {"money": {}, "trades": {}, "bank": {}, "branches": {}, "work": {}, "shops": HOURS.file("shops")}
	if mods == null:
		return out
	var all: Dictionary = mods.data(FOLDER)
	for k: String in all:             # base first, a later mod's key replacing the earlier one's whole
		var subject := k.get_slice(":", 1)
		if out.has(subject) and all[k] is Dictionary:
			for key in all[k]:
				if key == "work" and out[subject].has("work"):
					out[subject]["work"].merge(all[k][key], true)   # a mod's job adds, or replaces one of its name
				else:
					out[subject][key] = all[k][key]
	return out


func money(key: String, fallback = null):
	return cfg.get("money", {}).get(key, fallback)


## An amount as the screen shows it, with the money's sign.
func shown(n: int) -> String:
	return "%s%d" % [str(money("sign", "$")), n]


## The steps a player may drop cash in (a request naming another is refused).
func drop_steps() -> Array:
	return cfg.get("money", {}).get("drop", [5, 20, 100])


## E3: the one place the rule is read.
func on() -> bool:
	if force >= 0:
		return force == 1
	var tree := Engine.get_main_loop() as SceneTree
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	return rules != null and float(rules.get_value(RULE, 0.0)) != 0.0


# Existing counters ask for "peer N". Resolve that name at the mover so every
# counter uses the same resident balance, even when the player reconnects.
var residents: Dictionary = {}


func _store(name: String) -> String:
	if name.begins_with("purse:") or name.begins_with("account:"):
		var key := name.get_slice(":", name.get_slice_count(":") - 1)
		if residents.has(key):
			return name.trim_suffix(key) + str(residents[key])
	return name


func bind_player(peer: int, key: String) -> void:
	var old := "peer %d" % peer
	if key == "":
		unbind_player(peer)
		stores["purse:" + old] = 0
		return
	if peer != 1:
		unbind_player(peer)
	residents[old] = key
	# Only the host's old peer number has a known owner.
	if peer == 1:
		for name: String in stores.keys():
			var target := _store(name)
			if target != name and not stores.has(target):
				stores[target] = stores[name]
				stores.erase(name)


func unbind_player(peer: int) -> void:
	var old := "peer %d" % peer
	residents.erase(old)
	for name: String in stores.keys():
		if name.ends_with(":" + old) and (name.begins_with("purse:") or name.begins_with("account:")):
			move(name, TOWN, balance(name), "visitor left")
			stores.erase(name)


func balance(store: String) -> int:
	store = _store(store)
	return int(stores.get(store, 0))


## What a store can still take in ("town" is never full).
func room(store: String) -> int:
	return 1 << 62 if store == TOWN else maxi(0, int(money("most", 9999999)) - balance(store))


## E1, the one mover: takes up to `amount` from `from` and puts exactly that into `to`; returns
## what moved. "town" never runs dry. Whole numbers only (E2), never below nought. A store holds
## money.json's 'most': no more is taken than it has room for, and the rest stays where it was.
func move(from: String, to: String, amount: int, why: String) -> int:
	from = _store(from)
	to = _store(to)
	if amount <= 0 or from == to or from == "" or to == "":
		return 0
	var n := amount if from == TOWN else mini(amount, balance(from))
	if not break_full:
		n = mini(n, room(to))
	if n <= 0:
		return 0
	if from == TOWN:
		to_town -= n
	elif not (break_mint and why.begins_with("bank")):
		stores[from] = balance(from) - n
	if to == TOWN:
		to_town += n
	else:
		stores[to] = mini(balance(to) + n, int(money("most", 9999999)))
	ledger.append([from, to, n, why])
	if ledger.size() > int(money("ledger", 500)):
		ledger.pop_front()
	money_moved.emit(from, to, n, why)
	return n


## Every counted store plus the net sent to the town: fixed for a world's life (E11).
func sum_kept() -> int:
	var s := to_town
	for k: String in stores:
		s += int(stores[k])
	return s


## A player's purse, begun at 'start' the first time it is asked for (a visitor's the same, in memory).
func purse(key: String) -> int:
	var store := _store("purse:" + key)
	if not stores.has(store):
		stores[store] = 0
		move(TOWN, store, int(money("start", 50)), "start")
	return balance(store)


## A price paid by a player. Off (E3): yes, and nothing moves. On: all of it or nothing.
func charge(key: String, amount: int, to: String, why: String) -> bool:
	if not on():
		return true
	if purse(key) < amount or (not break_full and room(to) < amount):      # (a till with no room: nothing is sold, nothing taken)
		return false
	return move("purse:" + key, to, amount, why) == amount


# --- Tills by the hour (docs/economy.md, section 4) ---------------------------------------------

func trade(t: String) -> Dictionary:
	return cfg.get("trades", {}).get("trades", {}).get(t, {})


## Hours a trade has been open today by `hour` (a span past midnight counts from its start).
func open_hours(t: String, hour: float) -> float:
	var span: Array = shop_hours.get(t, [0, 24])
	var a := float(span[0])
	var b := float(span[1])
	if b <= a:
		b += 24.0
	var h := hour if hour >= a else hour + 24.0
	if h < a:
		return 0.0
	return clampf(h, a, b) - a


## What the town's side has put through a trade's till today by `hour` (takings only, no float).
func takings(t: String, hour: float) -> int:
	return int(floor(float(trade(t).get("takings", 0)) * open_hours(t, hour)))


## What a till holds: its float and today's takings, less what the van banked, plus the note.
func holds(t: String, place: String, hour: float) -> int:
	var store := "till:" + place
	var banked: int = collected[store][0] if collected.has(store) and collected[store][1] == day else 0
	return maxi(0, int(trade(t).get("float", 0)) + takings(t, hour) - banked + balance(store))


## The share a van takes away at `hour`: today's takings so far less the night share and what it
## has already banked today.
func bankable(t: String, place: String, hour: float) -> int:
	var store := "till:" + place
	var banked: int = collected[store][0] if collected.has(store) and collected[store][1] == day else 0
	var keep := float(trade(t).get("night", 0.2))
	return maxi(0, int(floor(takings(t, hour) * (1.0 - keep))) - banked)


## A van at a till: the town's side made concrete in the till, then carried off. Returns what went.
func bank_till(t: String, place: String, hour: float, van_store: String) -> int:
	var n := bankable(t, place, hour)
	var store := "till:" + place
	if n <= 0:
		return 0
	move(TOWN, store, n, "takings")
	var went := move(store, van_store, n, "bank: collected")
	var before: int = collected[store][0] if collected.has(store) and collected[store][1] == day else 0
	collected[store] = [before + went, day]
	return went


## What the world file keeps (its top part "money", main._keep_world): every counted store (a
## player's purse and account under their record's key), the town's net, the day and what the vans
## banked today. Cash on the ground is a store too, so the sum still holds when it is read back.
func kept() -> Dictionary:
	var c := {}
	for k: String in collected:
		c[k] = [int(collected[k][0]), int(collected[k][1])]
	var saved := stores.duplicate()
	var net := to_town
	for name: String in stores:
		if name.contains(":peer ") and (name.begins_with("purse:") or name.begins_with("account:")):
			net += int(saved[name])
			saved.erase(name)
	return {"stores": saved, "to_town": net, "day": day, "collected": c}


## Read back from the world file (main.keep_back). A part that is not right is left out whole and
## the money begins as a new world's would; returns whether it was used.
func keep_from(d) -> bool:
	if not (d is Dictionary) or not (d.get("stores") is Dictionary):
		return false
	var s := {}
	for k in d["stores"]:
		var v = d["stores"][k]
		if k is String and k == "police":
			k = "chest:police"  # an old save's bare police store (item 690)
		if not (k is String) or k.get_slice(":", 0) == k or not (v is float or v is int) or int(v) < 0:
			return false
		s[k] = int(s.get(k, 0)) + int(v)
	var t = d.get("to_town", 0)
	var dy = d.get("day", 0)
	if not (t is float or t is int) or not (dy is float or dy is int):
		return false
	stores = s
	to_town = int(t)
	day = int(dy)
	collected = {}
	if d.get("collected") is Dictionary:
		for k in d["collected"]:
			var c = d["collected"][k]
			if k is String and c is Array and c.size() == 2:
				collected[k] = [int(c[0]), int(c[1])]
	return true


## The day turns: every till's note goes back to the town (E4), against the ledger.
func new_day() -> void:
	day += 1
	for k: String in stores.keys():
		if k.begins_with("till:"):
			if balance(k) > 0:
				move(k, TOWN, balance(k), "note dropped")
			elif balance(k) < 0:
				move(TOWN, k, -balance(k), "note dropped")
