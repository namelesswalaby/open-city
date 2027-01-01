extends Node
## What you carry is lost when you are caught or killed; the bank keeps the rest (item 497).
## With the Money rule on (core/economy.gd, "base:money"), on the host:
##   player_killed -> bank.died("peer N"): money.json's death.drops of the purse lies as cash where
##                    they fell, for anybody to walk over and pick up;
##   player_busted -> bank.busted("peer N"): up to the peak fine goes to the police.
## The account is never touched. The player is told in one line (bank.json "words").
## The same node on every machine ("PurseLoss"): the host decides and sends
##   Net.shared["cash_lying"]  {store: [x, y, z, amount]}   drawn on every machine;
##   Net.shared["purses"]      {"N": [purse, account]}      the local player only.
## The look and reach of a pile are bank.json's "dropped".

var main: Node
var piles: Dictionary = {}          # store -> [Vector3, amount, laid at]  (host)
var _drawn: Dictionary = {}         # store -> MeshInstance3D  (every machine)
var _tick := 0.0
var _purses_sent: Dictionary = {}
var _last_bust: Dictionary = {}
var _visitors: Dictionary = {}
var _credit_sent: Dictionary = {}
const NO_BULL := "base:no_bull"
var _guest_look: Dictionary = {}
const Economy := preload("res://core/economy.gd")
## Tests only (tools/purse_loss.gd): "calls" leaves the purse alone on a death or an arrest.
var break_calls := false


func setup(m: Node) -> void:
	main = m
	Net.shared_changed.connect(_on_shared)
	Hooks.on("player_killed", _on_killed)
	Hooks.on("player_busted", _on_busted)
	Hooks.on("player_joined", _joined)
	Hooks.on("player_left", _left)
	Modes.mode_changed.connect(_mode_changed)


func _joined(info: Dictionary) -> void:
	if not multiplayer.is_server() or main.economy == null:
		return
	var ws: Node = main.world_save
	if not ws.joined.is_connected(_identified):
		ws.joined.connect(_identified)
	var peer := int(info.id)
	if ws.keys.has(peer) and not main.economy.residents.has("peer %d" % peer):
		_identified(peer, ws.keys[peer])


func _identified(peer: int, key: String) -> void:
	main.economy.bind_player(peer, key)
	_purses_sent.erase(str(peer))


func _left(info: Dictionary) -> void:
	var peer := int(info.id)
	_last_bust.erase(peer)
	_visitors.erase(peer)
	_credit_sent.erase(peer)
	_purses_sent.erase(str(peer))
	if multiplayer.is_server() and main.economy != null:
		main.economy.unbind_player(peer)


func _cfg() -> Dictionary:
	if main.bank != null:
		return main.bank.cfg()
	return {}


func _live() -> bool:
	return multiplayer.is_server() and main.bank != null and main.economy != null and main.economy.on()


func _words(key: String, fill: Dictionary) -> String:
	return str(_cfg().get("words", {}).get(key, "")).format(fill)


func _on_killed(info: Dictionary) -> void:
	if not _live() or break_calls:
		return
	var peer := int(info.get("id", 0))
	var p: Node3D = main.players.get_node_or_null(str(peer))
	if p == null:
		return
	var key := "peer %d" % peer
	var cash: String = main.bank.died(key)
	var lost: int = main.economy.balance(cash) if cash != "" else 0
	if cash != "":
		piles[cash] = [p.global_position, lost, _now()]      # (where their feet were: ground() can find a roof over them)
		_share_piles()
	print("PURSE player %d died: %d dropped, purse %d, account %d" % [peer, lost, main.economy.purse(key), main.bank.account(key)])
	_tell(peer, _words("died", {"lost": main.economy.shown(lost), "account": main.economy.shown(main.bank.account(key))}))
	_share_purses()


func _on_busted(info: Dictionary) -> void:
	if not multiplayer.is_server() or break_calls:
		return
	var peer := int(info.get("id", 0))
	var n := int(info.get("n", 0))
	var peak := int(info.get("peak", 0))
	var cops: Node = Hooks.get_node("base_police")
	if cops == null or peak <= 0 or peak >= int(cops.response["no_arrest_from"]):
		return
	if n <= int(_last_bust.get(peer, 0)):
		return
	_last_bust[peer] = n
	var receipt := ""
	if Modes.current_id == NO_BULL:
		var credit := _credit(peer, cops)
		if not credit.is_empty():
			var before := int(credit.points)
			credit.points = maxi(0, before - int(cops.row_of(peak).get("credit_loss", 0)))
			if not main.world_save.is_visitor(peer):
				main.world_save.changed()
			_send_credit(peer, credit.points)
			receipt = "Social credit %d   (-%d)" % [credit.points, before - int(credit.points)]
	if not _live():
		if receipt != "":
			_tell(peer, receipt, true)
		return
	var key := "peer %d" % peer
	var lost: int = main.bank.busted(key, int(cops.row_of(peak).get("fine", 0)))
	var fine := _words("busted", {"lost": main.economy.shown(lost), "left": main.economy.shown(main.economy.purse(key))})
	_tell(peer, fine + ("\n" + receipt if receipt != "" else ""), true)
	_share_purses()


func _physics_process(delta: float) -> void:
	if not multiplayer.has_multiplayer_peer() or not multiplayer.is_server() or main == null:
		return
	if Modes.current_id == NO_BULL and main.in_game:
		_recover(delta)
	_tick += delta
	if _tick < 0.25:
		return
	_tick = 0.0
	if not piles.is_empty() and main.bank != null:
		var d: Dictionary = _cfg().get("dropped", {})
		var reach := float(d.get("reach", 1.6))
		var settle := float(d.get("settle", 1.0))
		for cash: String in piles.keys():
			var pile: Array = piles[cash]
			if _now() - float(pile[2]) < settle:
				continue
			for p in main.players.get_children():
				var peer := int(p.peer_id)
				if main.combat != null and main.combat.is_dead(peer):
					continue
				if p.global_position.distance_to(pile[0]) <= reach:
					var got: int = main.bank.pick_up("peer %d" % peer, cash)
					piles.erase(cash)
					print("PURSE player %d picked up %d" % [peer, got])
					_tell(peer, _words("picked", {"amount": main.economy.shown(got)}))
					_share_piles()
					break
	if main.economy != null and main.economy.on():
		_share_purses()


func _share_piles() -> void:
	var out := {}
	for cash: String in piles:
		var at: Vector3 = piles[cash][0]
		out[cash] = [at.x, at.y, at.z, int(piles[cash][1])]
	Net.share("cash_lying", out)


## Only the owner gets the balance. A late arrival gets no table of other players' money.
func _share_purses() -> void:
	for p in main.players.get_children():
		var peer := int(p.peer_id)
		if not main.world_save.keys.has(peer):
			continue
		var key := "peer %d" % peer
		var amounts := [main.economy.purse(key), main.bank.account(key)]
		if _purses_sent.get(str(peer)) == amounts:
			continue
		_purses_sent[str(peer)] = amounts
		if peer != multiplayer.get_unique_id() and multiplayer.get_peers().has(peer):
			_balance.rpc_id(peer, amounts)


@rpc("authority", "call_remote", "reliable")
func _balance(amounts: Array) -> void:
	Net.shared["purses"] = {str(multiplayer.get_unique_id()): amounts}


func _mode_changed(_id: String) -> void:
	_credit_sent.clear()
	if main._status_lines.has("social_credit"):
		main.status_line("social_credit", "")


func _credit(peer: int, cops: Node) -> Dictionary:
	var ws: Node = main.world_save
	if not ws.keys.has(peer):
		return {}
	var record: Dictionary = _visitors if ws.is_visitor(peer) else ws.record(peer)
	var field = peer if ws.is_visitor(peer) else "social_credit"
	var cfg: Dictionary = cops.response.get("credit", {})
	if float(cfg.get("seconds", 0)) <= 0 or int(cfg.get("recover", 0)) <= 0 or not cfg.has("start"):
		return {}
	var credit = record.get(field)
	if not credit is Dictionary or not Net.finite(credit.get("points")) or not Net.finite(credit.get("seconds")):
		credit = {"points": int(cfg.start), "seconds": 0.0}
		record[field] = credit
		if not ws.is_visitor(peer):
			ws.changed()
	credit.points = clampi(int(credit.points), 0, int(cfg.start))
	credit.seconds = maxf(float(credit.seconds), 0.0)
	return credit


func _recover(delta: float) -> void:
	var cops: Node = Hooks.get_node("base_police")
	if cops == null:
		return
	var cfg: Dictionary = cops.response.get("credit", {})
	for player in main.players.get_children():
		var peer := int(player.peer_id)
		var credit := _credit(peer, cops)
		if credit.is_empty():
			continue
		if int(credit.points) < int(cfg.start) and cops._stars(peer) == 0 and not main.combat.is_dead(peer):
			credit.seconds += delta
			var periods := floori(float(credit.seconds) / float(cfg.seconds))
			credit.seconds -= periods * float(cfg.seconds)
			credit.points = mini(int(cfg.start), int(credit.points) + periods * int(cfg.recover))
			if credit.points == cfg.start:
				credit.seconds = 0.0
			if not main.world_save.is_visitor(peer):
				main.world_save.changed()
		_send_credit(peer, credit.points)


func _send_credit(peer: int, points: int) -> void:
	if _credit_sent.get(peer) == points:
		return
	_credit_sent[peer] = points
	if peer == multiplayer.get_unique_id():
		_show_credit(points)
	elif multiplayer.get_peers().has(peer):
		_show_credit.rpc_id(peer, points)


@rpc("authority", "call_remote", "reliable")
func _show_credit(points: int) -> void:
	if Modes.current_id == NO_BULL:
		main.status_line("social_credit", "Social credit  %d" % points)


func _tell(peer: int, text: String, arrest := false) -> void:
	if text == "":
		return
	if peer == multiplayer.get_unique_id():
		_told(text, arrest)
	elif multiplayer.get_peers().has(peer):
		_told.rpc_id(peer, text, arrest)


@rpc("authority", "call_remote", "reliable")
func _told(text: String, arrest: bool) -> void:
	print("PURSE told: %s" % text)
	Hooks.emit("purse_told", {"text": text})
	if arrest:
		var cops: Node = Hooks.get_node("base_police")
		if cops != null:
			cops.receipt(text)
	if main.has_method("toast"):
		main.toast(text)


# --- the piles, drawn on every machine ----------------------------------------------------------

func _on_shared(key: String, value) -> void:
	if key != "cash_lying" or not value is Dictionary:
		return
	for cash: String in _drawn.keys():
		if not value.has(cash):
			if is_instance_valid(_drawn[cash]):
				_drawn[cash].queue_free()
			_drawn.erase(cash)
	for cash: String in value:
		if _drawn.has(cash):
			continue
		var v: Array = value[cash]
		var d: Dictionary = _look()
		_drawn[cash] = _pile_mesh(Vector3(float(v[0]), float(v[1]), float(v[2])), d)


## bank.json's "dropped" (on a guest, read from the mods: the guest has no bank of its own).
func _look() -> Dictionary:
	if main.bank != null:
		return _cfg().get("dropped", {})
	if _guest_look.is_empty():
		_guest_look = Economy._from_mods().get("bank", {}).get("dropped", {})
		_guest_look["read"] = true
	return _guest_look


func _pile_mesh(at: Vector3, d: Dictionary) -> MeshInstance3D:
	var size: Array = d.get("size", [0.32, 0.08, 0.2])
	var box := BoxMesh.new()
	box.size = Vector3(float(size[0]), float(size[1]), float(size[2]))
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(str(d.get("colour", "#3f8f46")))
	box.material = mat
	var m := MeshInstance3D.new()
	m.mesh = box
	m.name = "CashLying"
	add_child(m)
	m.global_position = at + Vector3.UP * box.size.y * 0.5
	return m


func drawn() -> int:
	return _drawn.size()


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
