extends Node
## Any building a bank branch (item 794): the counters in the world, on every machine ("BankBranches").
## The money is core/bank.gd's ("(e) branches"); the data is mods/base/economy/branches.json.
##
## Placing one: any Node3D, in a block scene or put in by a map's code, with the metadata
## "bank_branch" set to a branch's id in branches.json. Its counter, vault, staff and alarm are stood
## as children where the data says, in that node's frame ("Counter", "Vault", "Alarm", "Staff1_teller"
## ...: Marker3D, for the building's own models and the people system to find). Placed the same on
## every machine (the scene is), nothing about it is sent.
##
## At a counter the use key offers one thing (core/offers.gd, group "offer_providers"): with a weapon in
## hand, a hold-up; else paying in the whole purse; with an empty purse, drawing out "use.withdraw".
## A guest asks the host (_ask); the host checks the asker stands at that branch's counter and that it
## is open, moves the money (core/bank.gd), tells the asker in one line, and shares:
##     Net.shared["bank_branches"]  {id: [drawer, vault open, alarms rung]}
## (the purse and account go out as Net.shared["purses"], core/purse_loss.gd).

const Economy := preload("res://core/economy.gd")

var main: Node
var placed: Dictionary = {}          # id -> Node3D (the newest placing of it)
var told: Array = []                 # what this machine's player was told, newest last (for tools)
var _sent: Dictionary = {}
var _tick := 0.0
var _file: Dictionary = {}
var allow_test := false              # a branch marked "test" in branches.json is placed only by a check (tools/bank_branches.gd)


func setup(m: Node) -> void:
	main = m
	add_to_group("offer_providers")
	get_tree().node_added.connect(_seen)


## branches.json whole (the host's from its economy; a guest reads the mods).
func file() -> Dictionary:
	if main != null and main.bank != null:
		return main.bank.branch_file()
	if _file.is_empty():
		_file = Economy._from_mods().get("branches", {})
	return _file


func cfg_of(id: String) -> Dictionary:
	if main != null and main.bank != null:
		return main.bank.branch_cfg(id)
	return file().get("branches", {}).get(id, {})


func _seen(n: Node) -> void:
	if n is Node3D and n.has_meta("bank_branch"):
		place(n)


## Stands a branch's places under `n` (its metadata "bank_branch" names it). Returns whether it is a branch.
func place(n: Node3D) -> bool:
	var id := str(n.get_meta("bank_branch", ""))
	var c := cfg_of(id)
	if c.is_empty() and id != "bank":
		push_warning("bank_branch: no branch '%s' in economy/branches.json" % id)
		return false
	if bool(c.get("test", false)) and not allow_test:
		push_warning("bank_branch: '%s' is a test fixture, placed only by tools/bank_branches.gd" % id)
		return false
	placed[id] = n
	_mark(n, "Counter", c.get("counter", {}).get("at", [0, 0, -2]), 0.0)
	_mark(n, "Vault", c.get("vault_at", {}).get("at", [0, 0, -6]), 0.0)
	_mark(n, "Alarm", c.get("alarm_at", [0, 2.5, -3]), 0.0)
	var i := 0
	for s: Dictionary in c.get("staff", []):
		i += 1
		_mark(n, "Staff%d_%s" % [i, str(s.get("job", "staff"))], s.get("at", [0, 0, 0]), float(s.get("yaw", 0)))
	return true


func _mark(n: Node3D, what: String, at: Array, yaw: float) -> void:
	var m: Node3D = n.get_node_or_null(what)
	if m == null:
		m = Marker3D.new()
		m.name = what
		n.add_child(m)
	m.position = Vector3(float(at[0]), float(at[1]), float(at[2]))
	m.rotation_degrees.y = yaw


## The branches standing in the world now: only these are ticked, funded and shared (an unplaced
## branch costs the town nothing).
func live() -> Array:
	var out: Array = []
	var every: bool = main.bank != null and main.bank.breaks.has("fund")
	for id: String in (main.bank.branches() if every else placed):
		if main.bank.is_branch(id) and (every or (is_instance_valid(placed[id]) and placed[id].is_inside_tree())):
			out.append(id)
	return out


## The branch whose counter `body` stands at ("" for none).
func counter_at(body: Node3D) -> String:
	if body == null:
		return ""
	for id: String in placed:
		var n: Node3D = placed[id]
		if not is_instance_valid(n) or not n.is_inside_tree():
			continue
		var c: Node3D = n.get_node_or_null("Counter")
		if c == null:
			continue
		var d := c.global_position - body.global_position
		if absf(d.y) < 2.0 and Vector2(d.x, d.z).length() <= float(cfg_of(id).get("counter", {}).get("reach", 2.2)):
			return id
	return ""


## What the use key does at a counter.
func want_of(body: Node3D) -> String:
	if str(body.get("weapon")) != "":
		return "hold_up"
	var mine: Array = Net.shared.get("purses", {}).get(str(int(body.get("peer_id"))), [])
	var purse: int = main.economy.purse("peer %d" % int(body.get("peer_id"))) if main.economy != null else (int(mine[0]) if mine.size() > 0 else 0)
	return "deposit" if purse > 0 else "withdraw"


func offers_for(me: Node3D) -> Array:
	var id := counter_at(me)
	if id == "":
		return []
	var what := want_of(me)
	var label: String = {"hold_up": "Hold up the teller", "deposit": "Pay in your purse", "withdraw": "Draw out %s" % _shown(int(file().get("use", {}).get("withdraw", 100)))}[what]
	return [{"verb": "bank", "label": label, "at": (placed[id].get_node("Counter") as Node3D).global_position, "thing": placed[id], "do": ask.bind(id, what)}]


## This machine's player asks at a counter: the host answers.
func ask(id: String, what: String) -> void:
	if multiplayer.is_server():
		serve(multiplayer.get_unique_id(), id, what)
	else:
		_ask.rpc_id(1, id, what)


@rpc("any_peer", "call_remote", "reliable")
func _ask(id: String, what: String) -> void:
	if multiplayer.is_server():
		serve(multiplayer.get_remote_sender_id(), id, what)


## The host: `peer` asks `what` at branch `id`. Returns what moved (-1 refused).
func serve(peer: int, id: String, what: String) -> int:
	if main.bank == null or main.economy == null or not main.economy.on() or not main.bank.is_branch(id):
		return -1
	var b = main.bank
	var e = main.economy
	var body: Node3D = main.players.get_node_or_null(str(peer))
	var title: String = b.branch_title(id)
	var key := "peer %d" % peer
	if body == null or counter_at(body) != id:
		_tell(peer, _words("far", {"title": title}))
		return -1
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var open: bool = b.is_open(hour) if id == b.HOME else b.branch_open(id, hour)
	var use: Dictionary = file().get("use", {})
	var n := 0
	match what:
		"hold_up":
			if str(body.get("weapon")) == "" and not b.breaks.has("unarmed"):
				_tell(peer, _words("unarmed", {"title": title}))
				return -1
			if not open:
				_tell(peer, _words("shut", {"title": title, "opens": int(b.branch_cfg(id).get("hours", [9, 16])[0])}))
				return -1
			n = b.hold_up_at(id, key, float(use.get("hold_secs", 3.0)))
			var alarm: Node3D = placed[id].get_node_or_null("Alarm")
			var at: Vector3 = (placed[id] as Node3D).global_position if alarm == null or b.breaks.has("alarm") else alarm.global_position
			Hooks.emit("bank_alarm", {"branch": id, "peer": peer, "at": at})
			_tell(peer, _words("hold_up" if n > 0 else "drawer_dry", {"title": title, "amount": e.shown(n)}))
		"deposit", "withdraw":
			if not open:
				_tell(peer, _words("shut", {"title": title, "opens": int(b.branch_cfg(id).get("hours", [9, 16])[0])}))
				return -1
			n = b.deposit_at(id, key, e.purse(key)) if what == "deposit" else b.withdraw_at(id, key, int(use.get("withdraw", 100)))
			_tell(peer, _words(what if n > 0 else "empty", {"title": title, "amount": e.shown(n), "account": e.shown(b.account_at(id, key))}))
		_:
			return -1
	print("BRANCH %s: player %d %s %d; purse %d, account %d, drawer %d" % [id, peer, what, n, e.purse(key), b.account_at(id, key), e.balance(b.drawer_of(id))])
	_share()
	return n


func _physics_process(delta: float) -> void:
	if main == null or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server() or main.bank == null:
		return
	_tick += delta
	if _tick < 0.5:
		return
	_tick = 0.0
	if not main.economy.on():
		return
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	for id: String in live():
		main.bank.branch_tick(id, hour)
	_share()


func _share() -> void:
	var out := {}
	for id: String in live():
		out[id] = [main.economy.balance(main.bank.drawer_of(id)), main.bank.vault_open_at(id), main.bank.alarms_at(id).size()]
	if out != _sent:
		_sent = out
		Net.share("bank_branches", out)


func _words(key: String, fill: Dictionary) -> String:
	return str(file().get("words", {}).get(key, "")).format(fill)


func _shown(n: int) -> String:
	return main.economy.shown(n) if main.economy != null else "$%d" % n


func _tell(peer: int, text: String) -> void:
	if text == "":
		return
	if peer == multiplayer.get_unique_id():
		_told(text)
	elif multiplayer.get_peers().has(peer):
		_told.rpc_id(peer, text)


@rpc("authority", "call_remote", "reliable")
func _told(text: String) -> void:
	print("BRANCH told: %s" % text)
	told.append(text)
	if main.has_method("toast"):
		main.toast(text)
