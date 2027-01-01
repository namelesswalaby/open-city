extends Node
## Check: a guest is sent only the people near it (docs/people.md Job 13, item 446; core/net_body.gd,
## "Interest"). Both halves:
##     host:  -- --host --netinterest --port=N
##     guest: -- --join=127.0.0.1 --netinterest --port=N
##     break: --netinterest-break=all on the host: everyone is sent everywhere; N1 must FAIL.
## The host lets the crowd come out around it, then puts the guest FAR metres away and, over WINDOW
## seconds, notes the people near the host (within HOST_NEAR of it and past GUEST_FAR of the guest) who
## moved; the guest notes the people whose place it was sent in the same seconds, and the people it holds.
## Then the host puts the guest beside itself, and AFTER seconds later the guest reads where everyone
## within READ of it stands, and the host compares that with where they are.
##   N1  far: the guest was sent the moves of under SHARE of the far people who moved (and at least
##       MOST_FEW of them moved: fewer says nothing)
##   N2  far: the guest still holds every one of those people (the spawner's parity: not sent is not gone)
##   N3  near again: within AFTER of coming back, every person within READ of the guest stands where the
##       host has them, within OFF metres (none left gliding from where it last heard); and so does the one
##       far person who walked furthest while not sent and was then stood still by the host (frozen), whose
##       place is sent only when the guest comes near (Godot sends a synchronizer's whole state to a peer it is
##       shown to again); and no person is drawn more than OFF from where the host says for more than
##       GLIDE_MOST physics frames in a row (put there, not glided through walls: --netinterest-break=snap,
##       the guest's, must FAIL)
##   N4  far: the guest draws none of the far people whose moves it is not sent (item 471: they would stand
##       where they were last sent, frozen, to a guest looking at a far player; --netinterest-break=draw,
##       the guest's, must FAIL)
##   N5  loose: two people by the host are moved CARRIED metres while the guest is away, one lying down before
##       that ("carried") and one knocked down after it ("knocked"). When the guest comes back and their bodies
##       jump to where they are, no limb hangs more than LIMB from its body in any step, and no limb flies
##       faster than WHIP; all LIMBS of them are there as it jumps (made fault, the guest's: --limp-break=left, the limbs stay where they were, and =sweep, the body is swept there, must FAIL)
## The guest prints NETINTEREST far: kB/s received, far and near. Ends with NETINTEREST: PASS or FAIL.

const FAR := 600.0
const WINDOW := 4.0
const HOST_NEAR := 120.0
const GUEST_FAR := 250.0
const SHARE := 0.2
const MOST_FEW := 8
const AFTER := 1.0
const READ := 60.0
const OFF := 1.0
const CARRIED := 25.0
const LIMBS := 9               # the head, arms and legs of a person, each a body of its own when loose
const LIMB := 1.3              # metres from the middle of a body to the joint of a limb, lying any way (a hand or a foot is under 1.2)
const WHIP := 12.0             # metres a second (a fall from standing is under 5)
const GLIDE_MOST := 5          # physics frames: a twelfth of a second (a gap under core/net_body.gd SNAP closes in about 3)

var main: Node
var _guest_id := 0
var _report: Dictionary = {}         # host: what the guest sent last
var _watch_pos := {}                 # guest: person name -> net_pos at the window's start
var _follow := false                 # guest: counting glides, from just before it is put back
var _streak := {}                    # guest: person -> physics frames in a row drawn more than OFF from where the host says
var _longest := {}                   # guest: person -> the longest such run
var _loose := {}                     # guest: name -> which of N5's two
var _hung := {}                      # guest: which -> [steps seen loose, the furthest a limb hung, its fastest, steps over LIMB or WHIP, metres its body jumped, limbs loose the step before that, and after it, and last seen]
var _was_at := {}
var _kbs_from := 0                   # guest: msec the byte count began


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await multiplayer.server_disconnected
		print("NETINTEREST guest: done")
		get_tree().quit(0)


func _people() -> Array:
	return get_tree().get_nodes_in_group("npcs").filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _bytes() -> int:
	var peer = multiplayer.multiplayer_peer
	if peer is ENetMultiplayerPeer and peer.host != null:
		return int(peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA))
	return 0


# --- the guest -------------------------------------------------------------------------------------

@rpc("authority", "call_remote", "reliable")
func g_watch() -> void:
	_watch_pos.clear()
	for n in _people():
		var nb: Node = n.get_node_or_null("NetBody")
		if nb != null:
			_watch_pos[str(n.name)] = nb.net_pos
	_bytes()
	_kbs_from = Time.get_ticks_msec()


@rpc("authority", "call_remote", "reliable")
func g_tell_far() -> void:
	var moved := []
	var held := []
	var drawn := []
	for n in _people():
		held.append(str(n.name))
		if (n as Node3D).is_visible_in_tree():
			drawn.append(str(n.name))
		var nb: Node = n.get_node_or_null("NetBody")
		if nb != null and _watch_pos.has(str(n.name)) and (nb.net_pos as Vector3).distance_to(_watch_pos[str(n.name)]) > 0.05:
			moved.append(str(n.name))
	var kbs := _bytes() / 1024.0 / maxf(0.001, (Time.get_ticks_msec() - _kbs_from) / 1000.0)
	print("NETINTEREST far: the guest received %.1f kB/s" % kbs)
	h_report.rpc_id(1, {"moved": moved, "held": held, "drawn": drawn, "kbs": kbs})


@rpc("authority", "call_remote", "reliable")
func g_follow(loose: Dictionary) -> void:
	_follow = true
	_loose = loose


func _physics_process(_delta: float) -> void:
	if not _follow:
		return
	for n in _people():
		var nb: Node = n.get_node_or_null("NetBody")
		if nb == null:
			continue
		var k := str(n.name)
		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(nb.seen_pos) > OFF else 0
		_longest[k] = maxi(int(_longest.get(k, 0)), int(_streak[k]))
		if not _loose.has(k):
			continue
		var at: Vector3 = (n as Node3D).global_position
		var h: Array = _hung.get_or_add(_loose[k], [0, 0.0, 0.0, 0, 0.0, 0, 0, 0])
		var limbs: int = n._limp.bodies.size() if n._limp != null else 0
		var jump: float = at.distance_to(_was_at.get(k, at))
		if jump > h[4]:
			h[4] = jump
			h[5] = h[7]
			h[6] = limbs
		h[7] = limbs
		_was_at[k] = at
		if n._limp != null and not n._limp.bodies.is_empty():
			var far := 0.0
			var fast := 0.0
			for limb: RigidBody3D in n._limp.bodies.values():
				far = maxf(far, limb.global_position.distance_to(at))
				fast = maxf(fast, limb.linear_velocity.length())
			h[0] += 1
			h[1] = maxf(h[1], far)
			h[2] = maxf(h[2], fast)
			h[3] += 1 if far > LIMB or fast > WHIP else 0


@rpc("authority", "call_remote", "reliable")
func g_tell_near(subject: String) -> void:
	var me: Node3D = main.local_player()
	var at := {}
	for n in _people():
		if (n as Node3D).global_position.distance_to(me.global_position) <= READ or str(n.name) == subject:
			at[str(n.name)] = (n as Node3D).global_position
	var kbs := _bytes() / 1024.0 / maxf(0.001, (Time.get_ticks_msec() - _kbs_from) / 1000.0)
	print("NETINTEREST near: the guest received %.1f kB/s" % kbs)
	var glide := 0
	var who := ""
	for k in _longest:
		if int(_longest[k]) > glide:
			glide = int(_longest[k])
			who = k
	h_report.rpc_id(1, {"at": at, "kbs": kbs, "glide": glide, "glider": who, "hung": _hung})


# --- the host --------------------------------------------------------------------------------------

@rpc("any_peer", "call_remote", "reliable")
func h_report(r: Dictionary) -> void:
	_report = r


func _put_guest(to: Vector3) -> Vector3:
	var spot: Vector2 = main.city.free_spot(to.x, to.z)
	var at: Vector3 = main.ground(Vector3(spot.x, 0.0, spot.y))
	at.y = maxf(at.y, float(main.city.water_at(spot.x, spot.y))) + 1.0
	main.players.get_node(str(_guest_id)).teleport.rpc_id(_guest_id, at)
	return at


func _ask(call: Callable) -> Dictionary:
	_report = {}
	call.rpc_id(_guest_id)
	var t := 0.0
	while _report.is_empty() and t < 10.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return _report


## Somebody down for the rest of the check.
func _down(n: Node) -> void:
	n.knocked = 300.0
	n._upright(false)
	n.sleeping = false
	n.angular_velocity = Vector3(0.3, 0.1, 3.0)


func _host() -> void:
	var t := 0.0
	while multiplayer.get_peers().is_empty() or main.players.get_node_or_null(str(multiplayer.get_peers()[0])) == null:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t > 120.0:
			print("NETINTEREST: FAIL (no guest came)")
			main.get_tree().quit(1)
			return
	_guest_id = multiplayer.get_peers()[0]
	var me: Node3D = main.local_player()
	await _wait(10.0)                       # the crowd comes out around the host
	var home: Vector3 = me.global_position
	var loose := {}
	for which in ["carried", "knocked"]:
		var spot: Vector3 = main.ground(Vector3(home.x + 5.0, 0.0, home.z + (4.0 if which == "carried" else -4.0)))
		loose[which] = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3.UP * 0.95), "path": [spot], "pick": 1001, "transient": true})
	await _wait(1.0)
	_down(loose["carried"])
	await _wait(2.0)
	var far_at := _put_guest(home + Vector3(FAR, 0.0, 0.0))
	print("NETINTEREST: the guest put %.0f m away, at (%.0f, %.0f)" % [far_at.distance_to(home), far_at.x, far_at.z])
	await _wait(3.0)
	var guest: Node3D = main.players.get_node(str(_guest_id))
	var start := {}
	for n in _people():
		start[str(n.name)] = (n as Node3D).global_position
	g_watch.rpc_id(_guest_id)
	await _wait(WINDOW)
	var far_moved := []
	for n in _people():
		var p: Vector3 = (n as Node3D).global_position
		if start.has(str(n.name)) and p.distance_to(start[str(n.name)]) > 0.5 and p.distance_to(me.global_position) <= HOST_NEAR \
				and p.distance_to(guest.global_position) >= GUEST_FAR:
			far_moved.append(str(n.name))
	var hidden := 0
	for n in _people():
		var nb: Node = n.get_node_or_null("NetBody")
		if nb != null and nb.move != null and not nb._sent_to(_guest_id):
			hidden += 1
	print("NETINTEREST: the host sends the guest %d of %d people (%d hidden)" % [_people().size() - hidden, _people().size(), hidden])
	var subject: Node3D = null                # the one who walked furthest while not sent, now stood still: only a catch-up tells the guest where
	var walked := 3.0
	for x in far_moved:
		var n: Node3D = main.get_node_or_null("Entities/" + x)
		if n != null and str(n.get("aboard")) == "" and n.global_position.distance_to(start[x]) > walked:     # (not a rider: stood still, they are carried on by the bus on the guest alone)
			walked = n.global_position.distance_to(start[x])
			subject = n
	if subject != null:
		subject.freeze = true
		subject.set_physics_process(false)
		print("NETINTEREST: %s stood still, %.1f m from where they were when the window began" % [subject.name, walked])
	var far: Dictionary = await _ask(g_tell_far)
	var failed := 0
	if far.is_empty():
		print("NETINTEREST: FAIL (the guest did not report)")
		main.get_tree().quit(1)
		return
	var seen := far_moved.filter(func(x): return far["moved"].has(x))
	var share := float(seen.size()) / maxf(1.0, far_moved.size())
	var n1 := far_moved.size() >= MOST_FEW and share < SHARE
	print("NETINTEREST N1: %s (%d far people moved on the host; the guest was sent the moves of %d, %.0f%%; under %.0f%% wanted; %.1f kB/s received)" % [
		"PASS" if n1 else "FAIL", far_moved.size(), seen.size(), share * 100.0, SHARE * 100.0, float(far["kbs"])])
	failed += 0 if n1 else 1
	var missing := far_moved.filter(func(x): return not far["held"].has(x))
	print("NETINTEREST N2: %s (%d of the %d far people not held by the guest%s)" % ["PASS" if missing.is_empty() else "FAIL",
		missing.size(), far_moved.size(), (": " + ", ".join(missing.slice(0, 5))) if not missing.is_empty() else ""])
	failed += 0 if missing.is_empty() else 1
	var frozen := far_moved.filter(func(x): return not far["moved"].has(x) and far.get("drawn", []).has(x))
	var n4 := far_moved.size() >= MOST_FEW and frozen.is_empty()
	print("NETINTEREST N4: %s (%d of the %d far people whose moves the guest was not sent are drawn there, frozen%s)" % ["PASS" if n4 else "FAIL",
		frozen.size(), far_moved.size() - seen.size(), (": " + ", ".join(frozen.slice(0, 5))) if not frozen.is_empty() else ""])
	failed += 0 if n4 else 1

	for which in loose:
		var n: Node3D = loose[which]
		var to: Vector3 = main.ground(Vector3(n.global_position.x - CARRIED, 0.0, n.global_position.z))
		n.global_position = to + Vector3.UP * (0.5 if which == "carried" else 0.95)
	_down(loose["knocked"])
	await _wait(2.0)
	g_follow.rpc_id(_guest_id, {str(loose["carried"].name): "carried", str(loose["knocked"].name): "knocked"})
	_put_guest(home + Vector3(3.0, 0.0, 3.0))
	await _wait(AFTER)
	_report = {}
	g_tell_near.rpc_id(_guest_id, str(subject.name) if subject != null else "")
	var wait := 0.0
	while _report.is_empty() and wait < 10.0:
		await get_tree().physics_frame
		wait += get_physics_process_delta_time()
	var near: Dictionary = _report
	var off := []
	var worst := 0.0
	for k in near.get("at", {}):
		var n: Node3D = main.get_node_or_null("Entities/" + str(k))
		if n == null:
			continue
		var d: float = n.global_position.distance_to(near["at"][k])
		worst = maxf(worst, d)
		if d > OFF:
			off.append("%s %.1f m" % [k, d])
	var glide := int(near.get("glide", 0))
	var n3: bool = near.get("at", {}).size() >= 3 and off.is_empty() and subject != null and near.get("at", {}).has(str(subject.name)) and glide <= GLIDE_MOST
	print("NETINTEREST N3: %s (%d people within %.0f m of the guest %.1f s after it came back; %d off by more than %.1f m, the worst %.2f m; the longest glide %d frames (at most %d), %s%s)" % [
		"PASS" if n3 else "FAIL", near.get("at", {}).size(), READ, AFTER, off.size(), OFF, worst, glide, GLIDE_MOST, near.get("glider", ""), (": " + ", ".join(off.slice(0, 5))) if not off.is_empty() else ""])
	failed += 0 if n3 else 1
	var n5 := true
	var lines := []
	for which in ["carried", "knocked"]:
		var h: Array = near.get("hung", {}).get(which, [0, 0.0, 0.0, 0, 0.0, 0, 0, 0])
		n5 = n5 and int(h[0]) >= 30 and float(h[4]) > CARRIED * 0.5 and int(h[3]) == 0 \
				and int(h[6]) == LIMBS and int(h[7]) == LIMBS and (which == "knocked" or int(h[5]) == LIMBS)     # (one knocked down far off: the guest hears of the fall and the place at once)
		lines.append("%s: %d steps loose, the body jumped %.1f m with %d limbs loose the step before and %d after, a limb at most %.2f m from it and %.1f m/s, %d steps over" % [which, h[0], h[4], h[5], h[6], h[1], h[2], h[3]])
	print("NETINTEREST N5: %s (%s; at most %.1f m and %.0f m/s)" % ["PASS" if n5 else "FAIL", "; ".join(lines), LIMB, WHIP])
	failed += 0 if n5 else 1
	print("NETINTEREST: PASS" if failed == 0 else "NETINTEREST: FAIL (%d)" % failed)
	main.get_tree().quit(0)
