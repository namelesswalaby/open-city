extends Node
## Respawn window regression: real host and real guest, base:city, on foot.
## A blast at the death site must not hurt a fresh life that was moved away,
## and a respawn at the same place must be hittable as soon as the guest confirms it.
## Exit 0 = PASS, 2 = FAIL (a "HARNESS FAIL" line means the test could not run its course).

const START := Vector3(-34.0, 0.0, 53.5)      # the east-going lane of a straight road
const DEST := START + Vector3(25.0, 0.0, 0.0)
const HOST_AT := START + Vector3(65.0, 0.0, 0.0)
const OFF := Vector3(0.5, 0.9, 0.0)
const EXPECTED_CHECKS := 9
const TOTAL_TIMEOUT := 150.0
const BLAST := {
	"radius": 3.0, "damage": 6.0, "people": {"radius": 3.0, "damage": 6.0},
	"throw": 0.0, "push": 0.0, "lift": 0.0, "noise": 0.0,
	"pulps_within": -1.0, "tears_within": -1.0, "opens_within": -1.0,
}

var main: Node
var combat: Node
var me: Node3D
var gp: Node3D

var _deadline := 0.0
var _done := false
var _harness := false
var _checks := 0
var _failed := 0

var _gid := 0
var _nonce := 0
var _reply: Dictionary = {}
var _bye_got := false
var _bye_ok := false

var _guest_ready := false
var _was_dead := false
var _deaths := 0
var _lives := 0
var _end_code := -1
var _finish_at := INF

var _label := ""
var _armed := false
var _came := 0
var _spawned := 0
var _dest := Vector3.ZERO
var _site := Vector3.ZERO
var _hook: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	main = get_parent()
	_deadline = _now() + TOTAL_TIMEOUT
	Net.no_capture = true
	call_deferred("_run")


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _process(_delta: float) -> void:
	if _now() > _finish_at:
		get_tree().quit(_end_code)
		return
	if _now() > _deadline:
		print("RESPAWNWINDOW: HARNESS FAIL: watchdog timeout, case '%s', %d checks" % [_label, _checks])
		_deadline = INF
		get_tree().quit(2)


func _physics_process(_delta: float) -> void:
	if not _guest_ready:
		return
	var dead_now: bool = combat.is_dead(multiplayer.get_unique_id())
	if dead_now != _was_dead:
		_was_dead = dead_now
		if dead_now:
			_deaths += 1
		else:
			_lives += 1


func _run() -> void:
	while not bool(main.get("in_game")) or main.call("local_player") == null:
		await get_tree().physics_frame
	me = main.call("local_player")
	combat = main.get("combat")
	Net.ui_open = false
	if multiplayer.is_server():
		await _host()
	else:
		multiplayer.server_disconnected.connect(_on_server_left)
		_was_dead = combat.is_dead(multiplayer.get_unique_id())
		_guest_ready = true
		_hello.rpc_id(1)


# --- reliable test channel ---

@rpc("any_peer", "call_remote", "reliable")
func _hello() -> void:
	if multiplayer.is_server() and _gid == 0:
		_gid = multiplayer.get_remote_sender_id()


@rpc("authority", "call_remote", "reliable")
func _ask(nonce: int) -> void:
	if not _guest_ready:
		return
	var id: int = multiplayer.get_unique_id()
	var hp: float = combat.health_of(id)
	var state: Dictionary = {
		"deaths": _deaths, "lives": _lives, "hp": hp, "pos": me.global_position,
		"dead": combat.is_dead(id) or bool(me.get("dead")),
		"floor": bool(me.call("is_on_floor")), "foot": me.get("vehicle") == null,
	}
	_tell.rpc_id(1, nonce, state)


@rpc("any_peer", "call_remote", "reliable")
func _tell(nonce: int, state: Dictionary) -> void:
	if multiplayer.get_remote_sender_id() == _gid and nonce == _nonce:
		_reply = state


@rpc("authority", "call_remote", "reliable")
func _end_guest(code: int) -> void:
	_done = true
	var ok: bool = code == 0 and _deaths == 2 and _lives == 2
	_end_code = 0 if ok else 2
	print("RESPAWNWINDOW guest: deaths=%d lives=%d %s" % [_deaths, _lives, "PASS" if ok else "FAIL"])
	_bye.rpc_id(1, ok)
	_finish_at = _now() + 2.0


@rpc("any_peer", "call_remote", "reliable")
func _bye(ok: bool) -> void:
	if multiplayer.get_remote_sender_id() == _gid:
		_bye_got = true
		_bye_ok = ok


func _on_server_left() -> void:
	_guest_ready = false
	if _end_code < 0:
		print("RESPAWNWINDOW: HARNESS FAIL: the host left before its verdict")
		get_tree().quit(2)
	else:
		get_tree().quit(_end_code)


func _on_peer_left(id: int) -> void:
	if id == _gid and not _done:
		_abort("the guest disconnected")


func _query() -> Dictionary:
	_nonce += 1
	_reply = {}
	_ask.rpc_id(_gid, _nonce)
	var until: float = _now() + 3.0
	while not _done and _reply.is_empty() and _now() < until:
		await get_tree().physics_frame
	return {} if _done else _reply


func _poll(pred: Callable, seconds: float) -> Dictionary:
	var until: float = _now() + seconds
	while not _done and _now() < until:
		var s: Dictionary = await _query()
		if not s.is_empty() and bool(pred.call(s)):
			return s
	return {}


# --- host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:respawn_time", 1.0)
	Rules.set_value("base:health_regen", 0.0)
	print("RESPAWNWINDOW HOST READY")
	var until: float = _now() + 60.0
	while _gid == 0 and _now() < until:
		await get_tree().physics_frame
	if _gid == 0:
		_abort("no guest joined")
		return
	multiplayer.peer_disconnected.connect(_on_peer_left)
	gp = main.get("players").get_node_or_null(str(_gid))
	if gp == null:
		_abort("no player node for the guest")
		return
	Hooks.on("player_comes_back", _on_comes_back)
	Hooks.on("player_respawned", _on_respawned)
	me.rpc_id(1, "teleport", main.ground(HOST_AT) + Vector3.UP * 0.6)
	if not await _run_case("distant", 0):
		return
	if not await _run_case("same", 1):
		return
	_finish()


func _on_comes_back(info: Dictionary) -> void:
	if not _armed or int(info.get("id", 0)) != _gid or str(info.get("why", "")) != "died":
		return
	_came += 1
	_dest = main.ground(DEST) + Vector3.UP * 0.25 if _label == "distant" else gp.global_position
	info["at"] = _dest


func _on_respawned(info: Dictionary) -> void:
	if not _armed or int(info.get("id", 0)) != _gid:
		return
	_spawned += 1
	# Synchronous: the guest has had no chance to send its new movement yet.
	if _label == "distant":
		var shown: Vector3 = gp.global_position
		_hook = _blast(_site + OFF)
		_hook["shown"] = shown
		print("RESPAWNWINDOW window old=", _site, " host=", shown, " target=", _dest, " blast=", _hook)


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _blast(at: Vector3) -> Dictionary:
	var before: float = combat.health_of(_gid)
	var hits: int = combat.explode(at, BLAST.duplicate(true))
	var after: float = combat.health_of(_gid)
	return {"hits": hits, "before": before, "after": after}


func _below(s: Dictionary, limit: float) -> bool:
	return float(s["hp"]) < limit


func _expect_hit(what: String, at: Vector3) -> bool:
	var r: Dictionary = _blast(at)
	var seen: Dictionary = await _poll(_below.bind(ceilf(float(r["before"]))), 5.0)
	var ok: bool = int(r["hits"]) > 0 and 0.0 < float(r["after"]) and float(r["after"]) < float(r["before"]) \
		and not seen.is_empty() and float(seen["hp"]) == ceilf(float(r["after"]))
	_check(ok, "%s must hurt: hits=%d host %.2f->%.2f guest=%s" % [what, r["hits"], r["before"], r["after"], str(seen.get("hp", "no drop seen"))])
	return ok


func _settle(target: Vector3) -> bool:
	var until: float = _now() + 20.0
	var streak := 0
	while not _done and _now() < until:
		var s: Dictionary = await _query()
		var good := false
		if not s.is_empty():
			var at: Vector3 = s["pos"]
			var hp: float = combat.health_of(_gid)
			good = not bool(s["dead"]) and not bool(gp.get("dead")) and bool(s["foot"]) and bool(s["floor"]) \
				and _flat(at, target) < 1.0 and _flat(gp.global_position, target) < 1.0 \
				and gp.global_position.distance_to(at) < 0.25 and absf(float(s["hp"]) - ceilf(hp)) <= 1.0
		streak = streak + 1 if good else 0
		if streak >= 8:
			return true
	return false


func _acked(s: Dictionary, lives_before: int) -> bool:
	var at: Vector3 = s["pos"]
	return _came >= 1 and _spawned >= 1 \
		and int(s["deaths"]) == lives_before + 1 and int(s["lives"]) == lives_before + 1 \
		and not bool(s["dead"]) and not bool(gp.get("dead")) and not combat.is_dead(_gid) \
		and _flat(at, _dest) < 1.0 and _flat(gp.global_position, _dest) < 1.0 \
		and gp.global_position.distance_to(at) < 0.5 and bool(s["foot"]) \
		and float(s["hp"]) == ceilf(combat.health_of(_gid))


func _run_case(label: String, index: int) -> bool:
	_label = label
	_armed = false
	gp.rpc_id(_gid, "teleport", main.ground(START) + Vector3.UP * 0.6)
	if not await _settle(START):
		_abort("guest and host did not agree on START")
		return false
	if _flat(me.global_position, START) < 30.0 or _flat(me.global_position, DEST) < 30.0:
		_abort("the host is too near the guest, at %s" % str(me.global_position))
		return false
	_site = gp.global_position
	var old_boom: Vector3 = _site + OFF

	if not await _expect_hit("live positive control at the old spot", old_boom):
		_abort("no positive control")
		return false

	# Even a zero-throw blast may trigger the separate floors shove.
	# Reliable teleport follows that shove and clears its residual motion.
	gp.rpc_id(_gid, "teleport", _site)
	if not await _settle(_site) or gp.global_position.distance_to(_site) > 0.2:
		_abort("positive control moved the death site")
		return false
	print("RESPAWNWINDOW ", label, " kill at ", gp.global_position, " control at ", _site)
	var base: Dictionary = await _query()
	if base.is_empty() or int(base["deaths"]) != index or int(base["lives"]) != index:
		_abort("guest death count mismatch before the kill: %s" % str(base))
		return false
	_came = 0
	_spawned = 0
	_hook = {}
	_armed = true
	combat.damage(gp, 1000.0, 0, {"fire": true})
	if not combat.is_dead(_gid):
		_abort("the kill did not take")
		return false
	var ack: Dictionary = await _poll(_acked.bind(index), 20.0)
	var ack_ok: bool = not ack.is_empty() and _came == 1 and _spawned == 1
	_check(ack_ok, "death then life confirmed: comes_back=%d respawned=%d dest=%s guest=%s" % [_came, _spawned, str(_dest), str(ack)])
	_armed = false
	if not ack_ok:
		_abort("no fresh respawn acknowledgement, or a hook was skipped or repeated")
		return false

	var max_hp: float = combat.max_health()
	if label == "distant":
		if _hook.is_empty() or not is_equal_approx(float(_hook["before"]), max_hp) or _flat(_dest, _site) < 20.0:
			_abort("window probe missing, no health reset or insufficient separation")
			return false
		var missed: bool = is_equal_approx(float(_hook["after"]), max_hp) and float(ack["hp"]) == ceilf(max_hp)
		var shown: Vector3 = _hook.get("shown", Vector3.INF)
		_check(missed, "old-spot blast inside player_respawned must miss: host shows old=%s hits=%s host %s->%s guest=%.2f" % [
			str(_flat(shown, _site) < 1.0), str(_hook.get("hits")), str(_hook.get("before")), str(_hook.get("after")), ack["hp"]])
		var r: Dictionary = _blast(old_boom)
		var s: Dictionary = await _query()
		var still: bool = float(r["after"]) >= float(r["before"]) and not s.is_empty() and float(s["hp"]) >= float(ack["hp"])
		_check(still, "old-spot blast after the ack must miss: hits=%d host %.2f->%.2f guest=%s" % [r["hits"], r["before"], r["after"], str(s.get("hp", "no reply"))])
		await _expect_hit("blast at the new place", gp.global_position + OFF)
	else:
		_check(_dest.distance_to(_site) < 0.25 and float(ack["hp"]) == ceilf(max_hp), "destination unchanged: death %s, back %s" % [str(_site), str(_dest)])
		await _expect_hit("immediate blast at the same place after the ack", old_boom)
	return not _done


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": respawnwindow, [", _label, "] ", what)


func _abort(what: String) -> void:
	if _done:
		return
	_harness = true
	print("RESPAWNWINDOW: HARNESS FAIL: [%s] %s" % [_label, what])
	_finish()


func _finish() -> void:
	if _done:
		return
	_done = true
	_armed = false
	var passed: bool = not _harness and _failed == 0 and _checks == EXPECTED_CHECKS
	if _gid != 0 and multiplayer.get_peers().has(_gid):
		_end_guest.rpc_id(_gid, 0 if passed else 2)
		var until: float = _now() + 5.0
		while not _bye_got and _now() < until:
			await get_tree().process_frame
	if passed and not (_bye_got and _bye_ok):
		passed = false
		print("CHECK FAIL: respawnwindow, the guest did not confirm two deaths and two lives")
	print("RESPAWNWINDOW: %s (%d/%d checks, %d failed%s)" % [
		"PASS" if passed else "FAIL", _checks, EXPECTED_CHECKS, _failed, ", harness failure" if _harness else ""])
	get_tree().quit(0 if passed else 2)
