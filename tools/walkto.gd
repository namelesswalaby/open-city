extends Node
## Check, both halves (item 232; a playtester, clip 13:09: "I don't want to teleport there. I want
## to walk over there"): a pick on the big map sets a waypoint to walk or drive to, and moves
## nobody. Teleporting stays behind the cheat base:teleport (mods/base/rules/teleport.json), on by default since
## walaby asked (2026-12-19); the host turns it off for the picks, and on again for the last line.
##     host:  godot --headless --path . -- --host --walkto --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --walkto --port=24611
## Each half does the same on its own machine (the map is this machine's) and the guest sends its
## verdicts to the host, which prints them all:
##   default   (host) the cheat is on by default (walaby, 2026-12-19)
##   rule      the cheat is off once the host turns it off
##   pick      "go there" (middle mouse, Y on a pad: map_view.teleport_at) and a left click each set
##             the waypoint where they were made, with its waypoint_set event
##   marker    the waypoint is marked (a diamond kept on the corner map's rim), its column of light
##             stands in the world, and a route along the roads leads there
##   still     nobody was moved: the player is where they stood, and the host saw no teleport
##   arrive    standing at it clears it, as reached
##   cheat     (host) with the cheat on, "go there" does put the player there
## The last line is WALKTO: PASS or WALKTO: FAIL (n).
## --walkto-break: the host turns the cheat on before the picks, so "still" (and "rule") must fail.

const GOAL := Vector2(230.0, -330.0)     # a corner of the town the route check in core/main.gd also finds

var main: Node
var failed := 0
var guest := 0
var guest_said: Array = []               # [[ok, text]], from the guest
var guest_done := false
var teleports := 0                       # player_teleported, seen by the host


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest_half()
		return
	_say(bool(Rules.get_value("base:teleport", false)), "default: the teleport cheat is on by default")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:teleport", "--walkto-break" in OS.get_cmdline_user_args())     # off for the picks (on: the break)
	Hooks.on("player_teleported", func(_d): teleports += 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("WALKTO a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	await _wait(2.0)
	for v in await _picks("host"):
		_say(v[0], v[1])
	if guest:
		_go.rpc_id(guest)
		var t := 0.0
		while not guest_done and t < 60.0:
			await _wait(0.25)
			t += 0.25
		for v in guest_said:
			_say(v[0], v[1])
		_say(guest_done and teleports == 0, "guest: it reported (%s), and the host saw %d teleports through the guest's picks" % [guest_done, teleports])
	else:
		_say(false, "guest: no guest joined")
	# The cheat still works for whoever turns it on.
	var me: Node3D = main.local_player()
	var mv: Node = main.map_view
	Rules.set_value("base:teleport", true)
	var from := me.global_position
	mv.teleport_at(mv.to_sheet(GOAL.x, GOAL.y))
	await _wait(1.0)
	var moved := Vector2(me.global_position.x - GOAL.x, me.global_position.z - GOAL.y).length()
	Rules.set_value("base:teleport", false)
	_say(moved < 20.0 and from.distance_to(me.global_position) > 100.0, "cheat: with base:teleport on, \"go there\" puts the player there (%.1f m off it)" % moved)
	mv.clear_waypoint()
	print("WALKTO: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


## The picks on this machine's map; the verdicts, [[ok, text]], each text led by who.
func _picks(who: String) -> Array:
	var out := []
	var mv: Node = main.map_view
	var me: Node3D = main.local_player()
	if mv.sheet.size.x < 10.0:
		mv.sheet.size = Vector2(900, 600)      # (headless: the map is never opened, so its sheet has no size of its own)
	var cheat := bool(Rules.get_value("base:teleport", false))
	out.append([not cheat, "%s rule: the teleport cheat is %s" % [who, "on" if cheat else "off"]])
	mv.clear_waypoint()
	var stood := me.global_position
	var seen_before := teleports
	for how in ["go there", "left click"]:
		var sets := int(Hooks.counts.get("waypoint_set", 0))
		var at: Vector2 = mv.to_sheet(GOAL.x, GOAL.y)
		if how == "go there":
			mv.teleport_at(at)
		else:
			mv.clear_waypoint()
			mv.click(at)
		var wp = mv.waypoint
		var off := Vector2(wp.x - GOAL.x, wp.z - GOAL.y).length() if wp != null else 999.0
		out.append([wp != null and off < 2.0 and int(Hooks.counts.get("waypoint_set", 0)) == sets + 1,
			"%s pick: \"%s\" sets the waypoint %.1f m from where it was made" % [who, how, off]])
	await _wait(1.5)
	mv._find_route()
	var marks: Array = mv._marks_now(multiplayer.get_unique_id()).filter(func(k): return k["shape"] == "diamond" and k["edge"] and mv.waypoint != null and k["pos"].distance_to(mv.waypoint) < 0.01)
	var beam_ok: bool = is_instance_valid(mv.beam)
	out.append([marks.size() == 1 and beam_ok and mv.route.size() >= 2 and mv.route_length > 300.0,
		"%s marker: %d mark on the map and corner map, a column of light %s, a route of %d points, %.0f m along the roads" % [who, marks.size(), beam_ok, mv.route.size(), mv.route_length]])
	var moved := stood.distance_to(me.global_position)
	out.append([moved < 3.0 and teleports == seen_before, "%s still: the player moved %.1f m after the picks (standing), %d teleports" % [who, moved, teleports - seen_before]])
	var clears := int(Hooks.counts.get("waypoint_cleared", 0))
	var reached := [false]
	var on_clear := func(d): reached[0] = bool(d.get("reached", false))
	Hooks.on("waypoint_cleared", on_clear)
	if moved < 3.0:                          # (a teleport already took them there: arriving proves nothing)
		me.global_position = main.ground(Vector3(mv.waypoint.x, 0.0, mv.waypoint.z)) + Vector3(5.0, 1.0, 0.0)
		me.velocity = Vector3.ZERO
	await _wait(0.5)
	out.append([mv.waypoint == null and reached[0] and int(Hooks.counts.get("waypoint_cleared", 0)) == clears + 1 and moved < 3.0,
		"%s arrive: standing at it clears it (%s), as reached (%s)" % [who, mv.waypoint == null, reached[0]]])
	me.global_position = stood
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	return out


@rpc("authority", "call_remote", "reliable")
func _go() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var said := await _picks("guest")
	for v in said:
		print("WALKTO guest %s: %s" % ["ok" if v[0] else "FAIL", v[1]])
	var bad := 0
	for v in said:
		if not v[0]:
			bad += 1
	print("WALKTO guest: ", "PASS" if bad == 0 and not said.is_empty() else "FAIL (%d)" % bad)
	_report.rpc_id(1, said)


@rpc("any_peer", "call_remote", "reliable")
func _report(said: Array) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() == guest:
		guest_said = said
		guest_done = true


func _guest_half() -> void:
	var t := 0.0
	while t < 200.0:
		var peer := multiplayer.multiplayer_peer
		if peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			if t > 20.0:
				break
		await _wait(0.5)
		t += 0.5
	print("WALKTO guest: done")
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("WALKTO %s: %s" % ["ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
