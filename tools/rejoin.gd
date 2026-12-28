extends Node
## Check: a guest drops out in the middle of something and comes back, and the host never restarts.
##     -- --host --rejoin [--port=N] [--rejoin-only=drive,carry] [--rejoin-ways=quit,kill,ghost] [--rejoin-break=NAME]
## The host starts its own guests, each a headless copy of this project: a witness, who stays, and one
## player with a secret of their own, who leaves in the middle of each of CASES and joins again as the
## same player. (tools/churn.gd asks what many guests leave behind over time; this asks what one leaves
## in the middle of each thing, whether the others can go on with it, and what they find on their return.)
## Three ways of leaving:
##   quit   the program ends (the link closes by itself)
##   kill   the process is killed: the host only finds out when the link times out
##   ghost  the process is killed once the same player's new copy is already joining: the host still
##          holds the old one when the new one's mark arrives
## The verdicts of each round:
##   H  the host is clean: no body, wheel, seat, carried thing, board, bench or mark still theirs, no
##      control still pressed, a carried thing loose and lying still
##   K  their network id is in no script's variables under the game, and in nothing shared (but for NOT_IDS,
##      NEWEST below)
##   S  (kill, at the wheel) the controls were let go within SILENT s of the last word from them
##   O  the witness sees what the host sees, and can use what the leaver had
##   R  the returned player sees what the host sees, is alive, and has the record they had before
##   A  ...and can use it themselves
## before them T: a second copy with the secret of someone who is in and well is a visitor, as it was;
## and at the end E: no engine or script error on the host, the witness or any guest that could still say so.
## Two more before the rounds, by themselves with --rejoin-only=mark or =regrab (and T with =twin):
##   M  a map that waits for the mark before it gives a body (north_arrivals), and the dead link outlasting
##      that wait: the returning player still comes in as themselves, never first as a visitor
##   G  a pick-up refused, let go and tried again: the late no to the first does not end the second
## A run with nothing to do, or a name it does not know, is a FAIL; so is a guest that does not answer when
## asked for its errors.
## Breaks (each must FAIL): --rejoin-break=hurry (a body once the wait is over, whoever they are: M), =stale (any
## no ends any carry: G), =mute (no guest answers for its errors: E), =cry (whoever came back has an error, the last
## of them too, who never leaves: E; with --rejoin-only=drive --rejoin-ways=quit there is only that last one), =police (police.gd keeps the leaver's number: K),
## and =left (main's cleanup of a leaver skipped: H), =keep (their body
## kept: H), =silent (a silent driver's controls kept: S), =ghost (a mark still held by a dead link makes
## the returning player a visitor for good: R), =ids (the ids of who has left are not forgotten: K), =radio
## (a passing car's radio asks where a car is that has just been taken away: E).
## Prints REJOIN lines, then REJOIN: PASS or FAIL.

const Vehicle := preload("res://core/vehicle.gd")
const Prop := preload("res://core/prop.gd")
const CASES := ["drive", "ride", "boat", "heli", "carry", "body", "throw", "dead", "down", "wanted", "sit", "board", "fists"]
const WAYS := ["quit", "kill"]                 # each case is left in both; GHOSTS are the cases left in the third way as well
const GHOSTS := ["drive"]
const FIRST := ["twin", "mark", "regrab"]      # before the rounds
const SILENT := 3.0
const NO_WORD := "no answer when asked for its errors"
## Not a leaver's leavings: said for the checks only, one value, written over by the next; and what the
## town's people remember of who did what in front of whom (people.gd "cast", at most "deeds_kept" each).
const NOT_IDS := ["last_come_back", "last_struck", "combat_test", "cast"]
## The same, by place: the newest answer or arrest, one value, written over by the next.
const NEWEST := ["base_wake_places.last[", "Net.shared[busted]"]

class Ear extends Logger:
	var heard: Array = []
	var lock := Mutex.new()

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array) -> void:
		if error_type == ERROR_TYPE_WARNING:
			return
		lock.lock()
		heard.append("%s (%s:%d %s)" % [(rationale if rationale != "" else code).left(160), file.get_file(), line, function])
		lock.unlock()

	func take() -> Array:
		lock.lock()
		var out := heard.duplicate()
		lock.unlock()
		return out


var main: Node
var ear := Ear.new()
var port := 0
var brk := ""
var only: Array = []
var ways: Array = []
var failed := 0
var checks := 0
var next_n := 0
var pids: Dictionary = {}                 # n -> process id
var peers: Dictionary = {}                # n -> peer
var said: Dictionary = {}                 # "n/step" -> what the guest answered
var left_at: Dictionary = {}              # peer -> msec
var gone: Array = []
var errors: Dictionary = {}               # who -> [errors]
var witness := -1
var home := Vector3.ZERO


func run(m: Node) -> void:
	main = m
	name = "RejoinCheck"                    # (the same path on every machine: they talk through it)
	OS.add_logger(ear)
	port = Net.PORT
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
		elif arg.begins_with("--rejoin-only="):
			only = Array(arg.get_slice("=", 1).split(",", false))
		elif arg.begins_with("--rejoin-ways="):
			ways = Array(arg.get_slice("=", 1).split(",", false))
		elif arg.begins_with("--rejoin-break="):
			brk = arg.get_slice("=", 1)
		elif arg.begins_with("--rejoin-n="):
			my_n = int(arg.get_slice("=", 1))
	if not multiplayer.is_server():
		Net.troll_hole = brk
		await _guest()
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in [["base:police", 0], ["base:traffic", 0], ["base:pedestrians", 0], ["base:buses", 0], ["base:fall_harm", false], ["base:respawn_on_click", true]]:
		Rules.set_value(r[0], r[1])
	if brk != "":
		Net.troll_hole = brk
	multiplayer.peer_disconnected.connect(func(id):
		left_at[id] = Time.get_ticks_msec()
		gone.append(id)
		print("REJOIN left: peer %d, guest %s%s" % [id, peers.find_key(id), ", THE WITNESS" if id == peers.get(witness, -1) else ""]))
	home = main.local_player().global_position
	var rounds: Array = []
	for c in CASES:
		if not only.is_empty() and not only.has(c):
			continue
		for w in WAYS + (["ghost"] if GHOSTS.has(c) else []):
			if ways.is_empty() or ways.has(w):
				rounds.append([c, w])
	var firsts := FIRST.filter(func(f): return only.is_empty() or only.has(f))
	var unknown := only.filter(func(o): return not CASES.has(o) and not FIRST.has(o)) + ways.filter(func(w): return not WAYS.has(w) and w != "ghost")
	if not unknown.is_empty() or (rounds.is_empty() and firsts.is_empty()):
		_check(false, "nothing to run, or a name that is not one of its own: %s" % [unknown])
		_end()
		return
	get_tree().create_timer(120.0 + 100.0 * (rounds.size() + firsts.size())).timeout.connect(func():
		_check(false, "out of time")
		_end())
	witness = await _bring("witness")
	var me := await _bring("player")
	if witness < 0 or me < 0:
		_check(false, "the first two guests came in")
		_end()
		return
	if firsts.has("twin"):
		var twin := await _bring("witness")
		await _until(func(): return main.world_save.keys.has(peers.get(twin, 0)), 8.0)
		_check(twin >= 0 and main.world_save.is_visitor(peers[twin]) and main.world_save.keys.get(peers[witness], "") != "",
			"T a second copy with the same secret, the first still in: a visitor")
		if twin >= 0:
			await _ask_errors(twin)
			do_step.rpc_id(peers[twin], "quit", {})
			await _until(func(): return left_at.has(peers[twin]), 20.0)
	if firsts.has("mark"):
		me = await _late_mark(me)
	if firsts.has("regrab") and me >= 0:
		await _regrab(me)
	for r in rounds:
		if me < 0:
			break
		me = await _round(r[0], r[1], me)
		if me < 0:
			break
	_end()


## M: the map waits for a mark before it gives a body, and stops waiting while the old link is still dying.
func _late_mark(me: int) -> int:
	var save: Node = main.world_save
	var key: String = save.keys.get(peers[me], "")
	var came_as := {}
	Hooks.on("player_joined", func(info): came_as[info.id] = save.keys.get(info.id, "nobody yet"))
	save.wait_for_identity = true
	main.mark_patience = 1.0
	await _ask_errors(me)
	var old: int = peers[me]
	var before := multiplayer.get_peers().size()
	var after := _start("player")
	await _until(func(): return multiplayer.get_peers().size() > before, 90.0)
	var t0 := Time.get_ticks_msec()
	OS.kill(pids[me])
	pids.erase(me)
	var is_in: bool = await _in(after)
	await _until(func(): return left_at.has(old), 40.0)          # (with the fault they are in before the old link ends)
	save.wait_for_identity = false
	main.mark_patience = 15.0
	var took: float = (int(left_at.get(old, t0)) - t0) / 1000.0
	_check(left_at.has(old) and took > 1.5, "M staged: the dead link lasted %.1f s, the wait for a mark 1.0 s" % took)
	var got: String = came_as.get(peers.get(after, 0), "no body")
	_check(is_in and key != "" and got == key, "M they come in as themselves: %s" % ("yes" if got == key else "as '%s'" % got))
	return after if is_in else -1


## G: the host holds a crate, refuses the guest's pick-up and lets go; the guest, a second's lag away, has let
## go and picked it up again before that no arrives.
func _regrab(me: int) -> void:
	var c: Node = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(home + Vector3(6, 0, 8)) + Vector3.UP * 0.6)})
	await _wait(1.0)
	await _put(me, main.ground(c.global_position + Vector3(0, 0, 3)))
	c.grab_begin()
	said.erase("%d/asked" % me)
	said.erase("%d/regrab" % me)
	do_step.rpc_id(peers[me], "regrab", {"name": str(c.name)})
	var asked: bool = await _until(func(): return said.has("%d/asked" % me), 10.0)
	var refused_first: bool = c.holder == 1
	c.grab_end(false)
	await _until(func(): return said.has("%d/regrab" % me), 10.0)
	var a: Dictionary = said.get("%d/regrab" % me, {})
	_check(asked and refused_first and a.get("again", false), "G staged: refused once, tried again before the no came (%s)" % [a])
	_check(a.get("held", false) and int(a.get("refused", -1)) == 0 and c.holder == peers[me],
		"G the second pick-up stands: held there %s, given up %s times, the host says held by %d (they are %d)" % [a.get("held"), a.get("refused"), c.holder, peers[me]])
	await _ask(me, "drop", {})
	await _until(func(): return c.holder == 0, 3.0)
	await _wait(1.0)
	c.queue_free()


## A guest is asked just before it goes, and whoever is still in at the end is asked there.
func _ask_errors(n: int) -> void:
	errors["guest %d" % n] = (await _ask(n, "errors", {}, 5.0)).get("errors", [NO_WORD])


func _end() -> void:
	for n in peers.keys():
		if is_inside_tree() and n != witness and multiplayer.get_peers().has(peers[n]):
			await _ask_errors(n)
	if is_inside_tree() and witness >= 0 and peers.has(witness):
		var v: Dictionary = await _ask(witness, "errors", {}, 10.0)
		errors["the witness"] = v.get("errors", ["not there to the end (a guest who only watched must not be lost)"])
	errors["the host"] = ear.take()
	var bad: Array = []
	for who in errors:
		for e in errors[who]:
			bad.append("%s: %s" % [who, e])
	_check(bad.is_empty(), "E no error in any log (%d, %d copies asked)%s" % [bad.size(), errors.size(), "" if bad.is_empty() else ": " + "; ".join(bad.slice(0, 6))])
	for n in pids:
		if OS.is_process_running(pids[n]):
			OS.kill(pids[n])
	print("REJOIN: ", "PASS" if failed == 0 else "FAIL (%d of %d)" % [failed, checks], " (%d verdicts)" % checks)
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": rejoin, ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(what: Callable, most: float) -> bool:
	var end := Time.get_ticks_msec() + int(most * 1000.0)
	while Time.get_ticks_msec() < end:
		if what.call():
			return true
		await get_tree().physics_frame
	return what.call()


# --- the host's guests ---

## A new copy, as `secret`. Its number once it is in the game and has a body, or -1.
func _start(secret: String) -> int:
	var n := next_n
	next_n += 1
	pids[n] = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--",
		"--join=127.0.0.1", "--port=%d" % port, "--rejoin", "--rejoin-n=%d" % n, "--player-secret=rejoin-%d-%s" % [port, secret], "--bake=off", "--rejoin-break=" + brk])
	return n


func _bring(secret: String) -> int:
	var n := _start(secret)
	return n if await _in(n) else -1


func _in(n: int) -> bool:
	await _until(func(): return said.has("%d/in" % n), 90.0)
	return peers.has(n) and await _until(func(): return _body(n) != null, 5.0)


func _body(n: int) -> Node3D:
	return main.players.get_node_or_null(str(peers.get(n, 0))) as Node3D


func _ask(n: int, step: String, arg: Dictionary = {}, most := 10.0) -> Dictionary:
	var key := "%d/%s" % [n, step]
	said.erase(key)
	if not peers.has(n) or not multiplayer.get_peers().has(peers[n]):
		return {}
	do_step.rpc_id(peers[n], step, arg)
	await _until(func(): return said.has(key), most)
	return said.get(key, {})


@rpc("any_peer", "call_remote", "reliable")
func says(n: int, step: String, answer: Dictionary) -> void:
	if multiplayer.is_server():
		peers[n] = multiplayer.get_remote_sender_id()
		said["%d/%s" % [n, step]] = answer


func _put(n: int, at: Vector3) -> void:
	var b := _body(n)
	if b != null:
		b.teleport.rpc_id(peers[n], at)
		await _until(func(): return is_instance_valid(b) and b.global_position.distance_to(at) < 1.5, 3.0)
		await _wait(0.3)


## A board is small and rolls: put still before their feet each time it is wanted.
func _to_feet(b: Node, n: int) -> void:
	b.linear_velocity = Vector3.ZERO
	b.angular_velocity = Vector3.ZERO
	b.global_transform = Transform3D(Basis(), _body(n).global_position + Vector3(0, 0.1, -0.6))
	await _wait(0.2)


# --- one round ---

func _round(what: String, how: String, me: int) -> int:
	var tag := "%s/%s" % [what, how]
	var peer: int = peers[me]
	var key: String = main.world_save.keys.get(peer, "")
	var after := -1
	if main.combat.is_dead(peers[witness]):          # (an officer's shot meant for the other: back up, by their own click)
		await _ask(witness, "back", {})
		if not await _until(func(): return not main.combat.is_dead(peers[witness]), 15.0):
			_check(false, "%s staged: the witness is dead and does not come back" % tag)
	await _put(witness, main.ground(home + Vector3(-3, 0, 5)))          # (near: people further off than 175 m are not sent to a guest, core/net_body.gd)
	var thing := await _stage(what, me)
	if thing.has("not"):
		_check(false, "%s staged: %s" % [tag, thing["not"]])
	var e = thing.get("node")
	var at_kill: Vector3 = e.global_position if e is Node3D and is_instance_valid(e) else Vector3.ZERO
	if how == "ghost":
		var before := multiplayer.get_peers().size()
		after = _start("player")
		await _until(func(): return multiplayer.get_peers().size() > before, 90.0)          # (linked, and not yet asked for its mark)
	var t0 := Time.get_ticks_msec()
	if how == "quit":
		await _ask_errors(me)
		do_step.rpc_id(peer, "quit", {})
	else:
		await _ask_errors(me)
		OS.kill(pids[me])
		pids.erase(me)
	# How long the controls stay pressed with nobody there.
	var held_for := 0.0
	while not left_at.has(peer) and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
		if e is Vehicle and is_instance_valid(e) and absf(e.in_throttle) + absf(e.in_steer) > 0.01:
			held_for = (Time.get_ticks_msec() - t0) / 1000.0
	var took := (Time.get_ticks_msec() - t0) / 1000.0
	print("REJOIN %s: the host saw them go after %.1f s; controls pressed until %.1f s, the thing moved %.1f m meanwhile" % [tag, took, held_for,
		e.global_position.distance_to(at_kill) if e is Node3D and is_instance_valid(e) else 0.0])
	if how != "quit" and what in ["drive", "boat", "heli"]:
		_check(held_for <= SILENT, "S %s a driver gone silent lets go of the controls (pressed for %.1f s, under %.0f)" % [tag, held_for, SILENT])
	await _wait(1.0)
	await _judge_host(tag, peer, e)
	var began := Time.get_ticks_msec()
	var ids := _ids_of(peer)
	print("REJOIN %s: looked for their id in %d ms" % [tag, Time.get_ticks_msec() - began])
	ids = ids.filter(func(i): return not NEWEST.any(func(k): return str(i).begins_with(k)))
	_check(ids.is_empty(), "K %s nothing kept under their id: %s" % [tag, "nothing" if ids.is_empty() else ", ".join(ids.slice(0, 12))])
	await _judge_seen("O %s the witness sees what the host sees" % tag, witness)
	await _judge_use("O %s the witness can use it" % tag, witness, what, e)
	# ...and back again.
	if after < 0:
		after = _start("player")
	if not await _in(after):
		_check(false, "R %s they come back" % tag)
		return -1
	var now: int = peers[after]
	await _until(func(): return main.world_save.keys.get(now, "") != "", 8.0)
	var b := _body(after)
	_check(key != "" and main.world_save.keys.get(now, "") == key, "R %s the same player: %s" % [tag,
		"their own record" if main.world_save.keys.get(now, "") == key else ("a visitor, with none" if main.world_save.is_visitor(now) else "no mark taken")])
	_check(b != null and main.combat.health_of(now) >= main.combat.max_health() and not main.combat.lost.has(now), "R %s back alive and whole (health %.0f)" % [tag, main.combat.health_of(now)])
	await _judge_seen("R %s they see what the host sees" % tag, after)
	await _judge_use("A %s they can use it" % tag, after, what, e)
	if is_instance_valid(e):
		e.queue_free()
	for extra in thing.get("extra", []):
		if is_instance_valid(extra):
			extra.queue_free()
	if what == "wanted":
		Rules.set_value("base:police", 0)
	await _wait(0.5)
	return after


## Put this guest in the middle of it. {"node": the thing, "extra": [others to take away]}, "not" with why if it could not be.
func _stage(what: String, me: int) -> Dictionary:
	var peer: int = peers[me]
	var at: Vector3 = main.ground(home + Vector3(6, 0, 8))
	var out := {}
	match what:
		"drive", "ride", "boat", "heli":
			var id: String = {"boat": "base:motorboat", "heli": "base:helicopter"}.get(what, "base:sedan")
			var up := 0.8
			if what == "boat":
				at = main.Buoyancy.find_water(main.city, at, 1.5, 3000.0)
				if at == Vector3.INF:
					return {"not": "no water"}
			var v: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at + Vector3.UP * up)})
			out["node"] = v
			await _wait(1.5)
			if what == "boat":               # (the witness swims beside it: with nobody near, its square and all on it are put away)
				await _put(witness, v.global_position + v.global_basis.z * 9.0)
			if what == "ride":
				await _put(witness, v.global_position + v.global_basis.x * 2.5)
				await _ask(witness, "enter", {"car": str(v.name), "seat": false, "throttle": 0.0})
			await _put(me, v.global_position + v.global_basis.x * 2.5 + (Vector3.UP * 0.5 if what == "boat" else Vector3.ZERO))
			await _ask(me, "enter", {"car": str(v.name), "seat": what == "ride", "throttle": 0.0 if what == "ride" else (1.0 if what == "heli" else 0.4)})
			await _wait(6.0 if what == "heli" else 2.0)
			if what == "ride" and v.seat_of(peer) < 0 or what != "ride" and (v.driver_id != peer or v.in_throttle < 0.3):
				out["not"] = "driver %d, riders %s, throttle %.1f (they are %d)" % [v.driver_id, v.riders, v.in_throttle, peer]
			if what == "heli" and v.leave_hold() <= 0.0:
				out["not"] = "not in the air"
		"carry", "body", "throw":
			var p: Node = main.spawn_entity({"id": "base:pedestrian" if what == "body" else "base:crate", "xform": Transform3D(Basis(), at + Vector3.UP * 0.6), "path": [at]})
			out["node"] = p
			await _wait(1.0)
			if what == "body":
				main.combat.damage(p, 100000.0, 0, {})
				await _wait(1.5)
			await _put(me, main.ground(p.global_position + Vector3(0, 0, 3)))
			await _ask(me, "carry", {"name": str(p.name)})
			await _wait(1.0)
			if p.holder != peer:
				out["not"] = "held by %d (they are %d)" % [p.holder, peer]
			if what == "throw":
				await _ask(me, "throw", {})
		"dead":
			main.combat.damage(main.players.get_node(str(peer)), 100000.0, 0, {})
			await _wait(1.0)
			if not main.combat.is_dead(peer):
				out["not"] = "still alive"
		"down":
			# Hurt, bleeding and with a car's knock and a fall behind them: everything combat keeps about a player.
			main.players.get_node(str(peer)).knock_down.rpc_id(peer, Vector3(3, 3, 0))
			main.combat._hurt_player(peer, 30.0, 1, {"weapon": "base:fists", "from": home})
			main.combat._cuts[peer] = [1.0, main.combat._now() + 30.0, 1]
			main.combat._hit_at[peer] = main.combat._now()
			await _wait(0.4)
			if main.combat.health_of(peer) >= main.combat.max_health():
				out["not"] = "not hurt"
		"wanted":
			Rules.set_value("base:police", 1)
			var police: Node = Hooks.get_node_or_null("base_police")
			if police == null or police.raise_rungs(peer, 2, 2, "theft") < 2:
				out["not"] = "not wanted"
			await _wait(1.5)
		"sit":
			var bench: Node = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(), at + Vector3.UP * 0.3)})
			out["node"] = bench
			await _wait(1.5)
			await _put(me, main.ground(bench.global_position + Vector3(0, 0, -0.9)))
			var told: Dictionary = await _ask(me, "sit", {"seat": "p:%s:0" % bench.name})
			await _wait(0.8)
			if main.seats.seat_of(peer) == "":
				out["not"] = "no seat given: %s" % [told]
		"board":
			var b: Node = main.spawn_entity({"id": "base:skateboard", "xform": Transform3D(Basis(), at + Vector3.UP * 0.3)})
			out["node"] = b
			await _wait(1.0)
			await _put(me, at)
			await _to_feet(b, me)
			var told: Dictionary = await _ask(me, "board", {"name": str(b.name)})
			await _wait(0.8)
			if b.rider != peer:
				out["not"] = "ridden by %d; %s; the board at %s, %s" % [b.rider, told, b.global_position, b.board_stats]
		"fists":
			await _ask(me, "fists", {})
			await _wait(0.5)
			if not main.combat.last_move.has(peer):
				out["not"] = "no blow struck"
	return out


func _judge_host(tag: String, peer: int, e) -> void:
	var bad: Array = []
	if main.players.get_node_or_null(str(peer)) != null:
		bad.append("their body is still there")
	for n in main.entities.get_children():
		if n is Vehicle:
			if n.driver_id == peer:
				bad.append("%s still driven by them" % n.name)
			if n.seat_of(peer) >= 0:
				bad.append("%s still has them in a seat" % n.name)
		elif n is Prop:
			if n.holder == peer:
				bad.append("%s still carried by them" % n.name)
			if n.rider == peer:
				bad.append("%s still ridden by them" % n.name)
	if is_instance_valid(e) and e is Vehicle and e.driver_id == 0 and (e.in_throttle != 0.0 or e.in_steer != 0.0 or e.horn or e.engine_force != 0.0):
		bad.append("a control still pressed (throttle %.1f, steer %.1f, horn %s, engine %.0f)" % [e.in_throttle, e.in_steer, e.horn, e.engine_force])
	if is_instance_valid(e) and e is Prop:
		if e.collision_layer == 0:
			bad.append("it touches nothing")
		await _until(func(): return not is_instance_valid(e) or e.linear_velocity.length() < 0.3, 8.0)
		if is_instance_valid(e):
			var over: float = e.global_position.y - main.ground(e.global_position).y
			if (e.freeze and not e.get("dead")) or over > 1.6 or e.linear_velocity.length() >= 0.3:
				bad.append("it does not lie loose on the ground (frozen %s, %.1f m up, %.1f m/s)" % [e.freeze, over, e.linear_velocity.length()])
	if main.seats.seat_of(peer) != "":
		bad.append("their seat is still taken")
	if main.world_save.keys.has(peer):
		bad.append("their mark is still held")
	_check(bad.is_empty(), "H %s the host is clean: %s" % [tag, "yes" if bad.is_empty() else "; ".join(bad)])


## Does the guest see what the host sees? Asked again for a few seconds, as things settle.
func _judge_seen(label: String, n: int) -> void:
	var off: Array = ["no answer"]
	for i in 10:
		var v: Dictionary = await _ask(n, "view", {}, 5.0)
		off = _off(v, view()) if not v.is_empty() else ["no answer"]
		if off.is_empty():
			break
		await _wait(0.5)
	_check(off.is_empty(), "%s%s" % [label, "" if off.is_empty() else ": " + "; ".join(off.slice(0, 6))])


## What this machine sees: everybody, everything, and all that is shared.
func view() -> Dictionary:
	var v := {"players": {}, "things": {}, "shared": {}}
	for p in main.players.get_children():
		if not p.is_queued_for_deletion():
			v["players"][str(p.name)] = [p.global_position, p.in_car]
	for e in main.entities.get_children():
		if e.is_queued_for_deletion() or not e is RigidBody3D:
			continue
		var row := {"at": e.global_position}
		for k in ["def_id", "driver_id", "riders", "holder", "rider", "wrecked", "autopilot", "horn", "limp", "lost", "downed"]:
			if e.get(k) != null:
				row[k] = Array(e.get(k)) if k == "riders" else e.get(k)
		v["things"][str(e.name)] = row
	for k in Net.shared:
		if k != "trains":                   # (a held train's lateness grows as it waits: churn judges it)
			v["shared"][k] = var_to_str(Net.shared[k])
	return v


func _off(g: Dictionary, h: Dictionary) -> Array:
	var off: Array = []
	for part in ["players", "things", "shared"]:
		for k in h[part]:
			if not g[part].has(k):
				off.append("%s %s not seen" % [part, k])
			elif part == "players":
				if (g[part][k][0] as Vector3).distance_to(h[part][k][0]) > 1.5 or g[part][k][1] != h[part][k][1]:
					off.append("player %s at %s, the host's %s" % [k, g[part][k], h[part][k]])
			elif part == "things":
				for f in h[part][k]:
					var a = g[part][k].get(f)
					var b = h[part][k][f]
					if (a as Vector3).distance_to(b) > 0.75 if f == "at" else a != b:
						off.append("%s %s %s, the host's %s" % [k, f, a, b])
			elif g[part][k] != h[part][k]:
				off.append("shared %s %s, the host's %s" % [k, str(g[part][k]).left(80), str(h[part][k]).left(80)])
		for k in g[part]:
			if not h[part].has(k):
				off.append("%s %s only on the guest" % [part, k])
	return off


## Can this guest take what the leaver had, and put it down again?
func _judge_use(label: String, n: int, what: String, e) -> void:
	if typeof(e) == TYPE_NIL:
		return
	if not is_instance_valid(e):
		_check(false, "%s: it is gone" % label)
		return
	var peer: int = peers[n]
	var ok := false
	var why := ""
	if e is Vehicle:
		if e.wrecked or e.flooded:
			print("REJOIN %s: %s, so nobody gets in" % [label, "a wreck" if e.wrecked else "flooded"])
			return
		await _until(func(): return not is_instance_valid(e) or e.linear_velocity.length() < 0.5, 20.0)
		if what == "ride" and n == witness:              # (they are at the wheel already: is the seat free for another?)
			_check(e.driver_id == peer and Array(e.riders).all(func(r): return r == 0), "%s: at the wheel %s, the seats %s" % [label, e.driver_id == peer, e.riders])
			return
		var seat: bool = what == "ride"
		await _put(n, e.global_position + e.global_basis.x * 2.5 + (Vector3.UP * 0.5 if what == "boat" else Vector3.ZERO))
		await _ask(n, "enter", {"car": str(e.name), "seat": seat, "throttle": 0.0})
		ok = await _until(func(): return e.seat_of(peer) >= 0 if seat else e.driver_id == peer, 3.0)
		why = "driver %d, riders %s" % [e.driver_id, e.riders]
		await _ask(n, "out", {})
		ok = await _until(func(): return e.seat_of(peer) < 0 and e.driver_id != peer, 3.0) and ok
		if seat:
			await _ask(witness, "out", {})
	elif what == "sit":
		await _put(n, main.ground(e.global_position + Vector3(0, 0, -0.9)))
		var told: Dictionary = await _ask(n, "sit", {"seat": "p:%s:0" % e.name})
		ok = await _until(func(): return main.seats.seat_of(peer) != "", 3.0)
		why = str(told)
		await _ask(n, "stand", {})
		ok = await _until(func(): return main.seats.seat_of(peer) == "", 3.0) and ok
	elif what == "board":
		await _put(n, main.ground(home + Vector3(6, 0, 8)))
		await _to_feet(e, n)
		var told: Dictionary = await _ask(n, "board", {"name": str(e.name)})
		ok = await _until(func(): return e.rider == peer, 3.0)
		why = "ridden by %d; %s; the board at %s, %s" % [e.rider, told, e.global_position, e.board_stats]
		await _ask(n, "off", {})
		ok = await _until(func(): return e.rider == 0, 3.0) and ok
	else:
		await _put(n, main.ground(e.global_position + Vector3(0, 0, 3)))
		var from: float = e.global_position.y
		await _ask(n, "carry", {"name": str(e.name)})
		ok = await _until(func(): return e.holder == peer and e.global_position.y > from + 0.3, 3.0)
		why = "held by %d, lifted %.1f m" % [e.holder, e.global_position.y - from]
		await _ask(n, "drop", {})
		ok = await _until(func(): return e.holder == 0, 3.0) and ok
	_check(ok, "%s%s" % [label, "" if ok else ": no (%s)" % why])


## Everywhere under the game where a network id is still written: in a script's variable, however deep in
## its lists and dictionaries, as a number, in a key or in a text.
func _ids_of(peer: int) -> Array:
	var found: Array = []
	var nodes: Array = []
	var stack: Array = [main]
	for c in get_tree().root.get_children():
		if c != main:
			stack.append(c)
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		if nd == self or nd.is_queued_for_deletion():
			continue
		nodes.append(nd)
		stack.append_array(nd.get_children())
	for nd in nodes:
		if nd.get_script() == null:
			continue
		var keeper: bool = nd.get_parent() == main or nd.get_parent() == get_tree().root or nd.get_parent() == Hooks or nd.get_parent() == Modes
		for prop in nd.get_property_list():
			if (int(prop["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE) and int(prop["type"]) in [TYPE_NIL, TYPE_INT, TYPE_STRING, TYPE_ARRAY, TYPE_DICTIONARY, TYPE_PACKED_INT32_ARRAY] \
					and not str(prop["name"]) in NOT_IDS:
				_looks = 0 if keeper else LOOKS - 60          # (a building or a car, of thousands: its own few numbers, not the files it points to)
				var where := _find(nd.get(prop["name"]), peer, str(peer), 0)
				if where != "-":
					found.append("%s.%s%s" % [nd.name, prop["name"], where])
	return found


## (A variable of more than LOOKS values is somebody's drawing or the city's plan, not a list of players.)
const LOOKS := 5000
var _looks := 0
func _find(v, peer: int, text: String, deep: int) -> String:
	_looks += 1
	if _looks > LOOKS:
		return "-"
	match typeof(v):
		TYPE_INT:
			return "" if v == peer else "-"
		TYPE_STRING, TYPE_STRING_NAME:
			return "" if str(v).contains(text) else "-"
		TYPE_PACKED_INT32_ARRAY:
			return "[]" if v.has(peer) else "-"
		TYPE_ARRAY:
			if deep < 5 and not (v.is_typed() and v.get_typed_builtin() in [TYPE_FLOAT, TYPE_OBJECT, TYPE_VECTOR3, TYPE_VECTOR2]):
				for x in v:
					if _looks > LOOKS:
						break
					var w := _find(x, peer, text, deep + 1)
					if w != "-":
						return "[]" + w
		TYPE_DICTIONARY:
			if deep < 5:
				for k in v:
					if _looks > LOOKS:
						break
					if _find(k, peer, text, 5) != "-":
						return "[their id]"
					var w := _find(v[k], peer, text, deep + 1)
					if w != "-":
						return "[%s]%s" % [str(k).left(30), w]
	return "-"


# --- the guest ---

var my_n := -1
var carrying: Node                        # what this guest carries: a copy with no window has no camera to carry it by
var lift := LIFT
const LIFT := Vector3(0, 1.8, -2.5)

func _physics_process(_delta: float) -> void:
	if is_instance_valid(carrying) and main.local_player() != null:
		carrying.carry(main.local_player().global_position + lift)


func _guest() -> void:
	var up := multiplayer.multiplayer_peer
	get_tree().create_timer(1800.0).timeout.connect(func(): get_tree().quit())
	while up.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTING:
		await get_tree().process_frame
	says.rpc_id(1, my_n, "joined", {})
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	if Net.hole("cry") and my_n > 1:
		push_error("made: the one who came back has an error")
	says.rpc_id(1, my_n, "in", {})


@rpc("authority", "call_remote", "reliable")
func do_step(step: String, arg: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var answer := {}
	match step:
		"view":
			answer = view()
		"errors":
			if Net.hole("mute"):
				return
			answer = {"errors": ear.take()}
		"enter":
			var car: Node = await _named(arg["car"])
			me._get_in(car, bool(arg["seat"]))
			await _until(func(): return me.vehicle == car, 3.0)
			if float(arg["throttle"]) != 0.0:
				me.auto_drive = Vector3(float(arg["throttle"]), 0.0 if car.fly.has("rotor") else 1.0, 0.0)      # (round in a circle: it stays near)
		"out":
			me.auto_drive = null
			if me.vehicle != null:
				me._use(true)
		"carry":
			var p: Node = await _named(arg["name"])
			me.held = p
			carrying = p
			p.pick_up()
		"regrab":
			var p: Node = await _named(arg["name"])
			Net.lag = 1.0                     # (what this copy asks leaves it half a second late)
			p.pick_up()
			await _wait(0.05)
			p.let_go(false)
			await _wait(0.25)
			var had: int = int(p.carry_stats["refused"])
			me.held = p
			carrying = p
			p.pick_up()
			var again: bool = not p._outbox.is_empty() and p._outbox[0][1] == "grab_begin"      # (the first has not even gone yet)
			await _until(func(): return not p._outbox.any(func(o): return o[1] == "grab_begin" and o[2][0] < p._grab_n), 3.0)
			says.rpc_id(1, my_n, "asked", {})
			await _wait(1.5)
			answer = {"again": again, "held": p.carried_here, "refused": int(p.carry_stats["refused"]) - had}
			carrying = null
			Net.lag = 0.0
			await _until(func(): return p._outbox.is_empty(), 3.0)          # (nothing of this still on its way once the crate has gone)
		"drop":
			carrying = null
			me._release(false)
		"throw":
			lift = Vector3(0, 6, -6)
			await _wait(0.15)
			carrying = null
			me._release(false)
		"sit":
			await _until(func(): return me.can_sit() and main.seats.place(arg["seat"]) != null, 3.0)
			answer = _how(me)
			answer["sat"] = me.sit(str(arg["seat"]))
			answer["place"] = main.seats.place(arg["seat"]) != null
		"back":
			for i in 40:                     # (heard only once the respawn time is past)
				if not me.dead:
					break
				main.combat.ask_back.rpc_id(1)
				await _wait(0.25)
		"stand":
			me.unseat(true)
		"board":
			var b: Node = await _named(arg["name"])
			await _until(func(): return me.is_on_floor(), 3.0)
			answer = _how(me)
			answer["asked"] = me.mount(b)
		"off":
			await _until(func(): return me.board != null, 3.0)          # (the host's yes takes a moment to come)
			me.dismount()
		"fists":
			for i in 2:                      # (not me._punch(): that aims by the camera, which a copy with no window has not)
				main.combat.request_hands.rpc_id(1, true)
				main.combat.pull_trigger(main.combat.bare, me.global_position + Vector3.UP - me.global_basis.z * 2.0, false)
				await _wait(0.6)
		"quit":
			get_tree().quit()
			return
	says.rpc_id(1, my_n, step, answer)


## What a player's own machine says of them: why they could not.
func _how(me: Node3D) -> Dictionary:
	return {"weapon": me.weapon, "stance": me.stance, "seat": me.seat, "floor": me.is_on_floor(), "at": me.global_position, "dead": me.dead, "swim": me._swim,
		"held": me.held != null, "vehicle": me.vehicle != null, "board": me.board != null, "climb": not me._climb.is_empty()}


func _named(thing: String) -> Node:
	await _until(func(): return main.entities.get_node_or_null(thing) != null, 5.0)
	return main.entities.get_node_or_null(thing)
