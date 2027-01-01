extends Node
## Check: talking to people (item 177; mods/base/scripts/talk.gd, mods/base/talk/talk.json).
##     -- --host --talk --port=24641                  (alone: the guest's verdict fails)
##     -- --join=127.0.0.1 --talk --port=24641        (beside it: the guest's half)
##     -- --host --talk --talk-alone                  (the host's checks only)
## Headless is enough: the person faced is picked from the body's facing, not the camera.
## The host puts its player beside each of several people it stands on the street (townsfolk of
## different nerve and temper, an officer, a shop's keeper) facing them, and then:
##   prompt      the prompt comes up for the person faced, and names the talk key
##   asked       the talk key (its own key, as an input event) opens the box with an answer
##               that has the right fields: a name, a line, a role (police for the officer,
##               keeper for the keeper), a mood from the file's moods
##   differ      two people say different things (and have different names)
##   again       the same person asked eight times says no line again while another is left (item 298)
##   stops       somebody spoken to stands and faces the speaker (watching > 0)
##   declines    somebody frightened declines, with an "afraid" line, and is not stopped
##   saw         a crime by the player near somebody is what they saw lately, and their line
##               can speak of it
##   saying      "Wyn's your uncle" is among what people say (talk/sayings.json): with only the lines that
##               hold it left, somebody asked says it, and each is open to the jobs it names and to no other
##   closes      the talk key again closes the box; walking off closes it too
##   aside       somebody behind the player is not the one faced
##   guest       a guest beside one of them gets its line from the host, the same line the host
##               sent; the host's own box stays shut
## --talk-break=off     the host answers nothing: asked, differ, again, ... must fail
## --talk-break=same    everyone says the first line: differ and again must fail
## --talk-break=brave   nobody declines: declines must fail
## --talk-break=repeat  nobody remembers what they said (item 298): again may fail (it did when tried)
## Ends with TALK: PASS or FAIL.

const People := preload("res://core/people.gd")
const EXPECTED_ALONE := 10
const EXPECTED := 11

var main: Node
var talk: Node
var me: Node3D
var failed := 0
var said := 0
var alone := false
var guest_report: Dictionary = {}
var people: Array = []        # [body, what it is for]


func run(m: Node) -> void:
	main = m
	name = "TalkTool"
	alone = OS.get_cmdline_user_args().has("--talk-alone")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(1.0)
	talk = Hooks.get_node_or_null("base_talk")
	if talk == null:
		_say(false, "the talk script is not running (mods/base/scripts/talk.gd)")
		_end()
		return
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:traffic", "base:buses", "base:police"]:      # (a bus once ran the player over between two questions)
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	print("TALK fault: %s" % talk.fault if talk.fault != "" else "TALK on the host")
	await _stage()

	# prompt, asked: each person in turn, faced from 1.6 m.
	var answers: Array = []
	var prompt_ok := true
	var prompt_why := ""
	var fields_ok := true
	var fields_why := ""
	for pair in people:
		var body: Node3D = pair[0]
		var kind: String = pair[1]
		if kind == "afraid":
			continue
		await _face(body, 1.6)
		if talk.target != body or not _prompt().ends_with("] Talk") or not _prompt().contains("T"):
			prompt_ok = false
			prompt_why = "%s: target %s, prompt %s '%s'" % [kind, talk.target, _prompt() != "", _prompt()]
		var a: Dictionary = await _ask()
		answers.append([kind, a])
		var want_role := "police" if kind == "officer" else ("keeper" if kind == "keeper" else "person")
		var moods: Array = []
		for mo in talk.conf["moods"]:
			moods.append(str(mo.get("mood", "")))
		if a.is_empty() or str(a.get("name", "")) == "" or str(a.get("text", "")) == "" or str(a.get("role", "")) != want_role \
				or not moods.has(str(a.get("mood", ""))) or bool(a.get("declined", true)) or not a.has("then"):
			fields_ok = false
			fields_why += " %s: %s;" % [kind, a]
		print("TALK %s says: %s" % [kind, a])
		await _close()
	_say(prompt_ok, "the prompt comes up for the person faced, naming the key: %s" % (prompt_why if prompt_why != "" else "'%s' for all %d" % [_prompt(), answers.size()]))
	_say(fields_ok and answers.size() >= 5, "%d people asked with the talk key; each answer has a name, a line, the right role and a mood%s" % [answers.size(), (":" + fields_why) if fields_why != "" else ""])

	# differ
	var texts := {}
	var names := {}
	var folk := 0
	for pair in answers:
		if not pair[1].is_empty() and pair[0] != "officer" and pair[0] != "keeper":     # (townsfolk alone: roles have lines of their own)
			folk += 1
			texts[str(pair[1].get("text", ""))] = true
			names[str(pair[1].get("name", ""))] = true
	_say(texts.size() >= 3 and names.size() >= 3, "different townsfolk say different things: %d lines and %d names from %d of them" % [texts.size(), names.size(), folk])

	# again
	var first: Node3D = people[0][0]
	await _face(first, 1.6)
	var lines := {}
	var got: Array = []
	for i in 8:
		var a: Dictionary = await _ask()
		lines[str(a.get("line", ""))] = true
		got.append(str(a.get("line", "")))
		await _close()
	var worn: int = int(talk.stats.get("worn_out", 0))
	_say((lines.size() == 8 or (lines.size() >= 2 and worn > 0)) and not lines.has(""), "the same person asked 8 times: %d different lines, never one again while another was left (item 298; %d times all said) (%s)" % [lines.size(), worn, ", ".join(got)])

	# stops
	await _face(first, 1.6)
	await _ask()
	_say(float(first.get("watching")) > 0.0, "somebody spoken to stands and faces the speaker (watching %.1f s)" % float(first.get("watching")))
	await _close()

	# declines
	var afraid: Node3D = null
	for pair in people:
		if pair[1] == "afraid":
			afraid = pair[0]
	afraid.freeze = true
	afraid.set("scared", 30.0)
	await _face(afraid, 1.4)
	var d: Dictionary = await _ask()
	var afraid_lines: Array = talk.declines.get("afraid", [])
	_say(bool(d.get("declined", false)) and str(d.get("why", "")) == "afraid" and afraid_lines.has(str(d.get("text", ""))) and float(afraid.get("watching")) <= 0.0,
		"somebody frightened declines: %s" % d)
	await _close()

	# saw
	var witness: Node3D = people[1][0]
	await _face(witness, 1.6)
	Hooks.emit("crime_committed", {"by": int(me.peer_id), "crime": {"name": "Assault"}, "heat": 1})
	var saw_ok: bool = talk._lately(int(witness.get("person"))).has("crime")
	var spoke := ""
	for i in 12:                  # (they speak of other things too: of 6 answers about one run in 25 had none of it)
		var a: Dictionary = await _ask()
		await _close()
		if talk.lines.any(func(l): return str(l.get("saw", "")) == "crime" and str(l.get("id", "")) == str(a.get("line", "~"))):
			spoke = str(a.get("text", ""))
			break
	_say(saw_ok and spoke != "", "a crime by the player near somebody is what they saw lately, and they speak of it: %s" % (spoke if spoke != "" else "not in 12 asks (seen: %s)" % saw_ok))

	# saying
	var every: Array = talk.lines
	var sayings: Array = every.filter(func(l): return str(l.get("text", "")).contains("Wyn's your uncle"))
	var open_to := 0
	var jobs := {"say_wyn_quarryman": ["Quarryman"], "say_wyn_where_from": ["Quarryman", "Hill farmer"], "say_wyn_mechanic": ["Mechanic"], "say_wyn_baker": ["Baker"],
		"say_wyn_clerk": ["Clerk", "Council officer"], "say_wyn_welder": ["Welder", "Machinist"], "say_wyn_crossing": []}
	var kept := jobs.keys().filter(func(id): return every.any(func(l): return str(l.get("id", "")) == id and l.get("job", []) == jobs[id]))
	for l: Dictionary in sayings:
		var fits := func(job: String) -> bool: return talk._weight(l, "person", "plain", job, "", 12.0, "clear", {}) > 0
		if (l.get("job", ["Nurse"]) as Array).all(fits) and fits.call("Nurse") != l.has("job"):
			open_to += 1
	talk.lines = sayings
	await _face(people[0][0], 1.6)
	var heard: Dictionary = await _ask()
	await _close()
	talk.lines = every
	_say(kept.size() == jobs.size() and sayings.size() >= 5 and open_to == sayings.size() and str(heard.get("text", "")).contains("Wyn's your uncle"), "\"Wyn's your uncle\" is in %d lines, %d of them open to just the jobs they name, and all with their own jobs: %s; somebody asked says it: %s" % [sayings.size(), open_to, kept.size() == jobs.size(), heard.get("text", "")])

	# closes
	await _face(first, 1.6)
	var a1: Dictionary = await _ask()
	var shut_by_key: bool = await _close() and not talk._box.visible
	await _face(first, 1.6)
	await _ask()
	var was_open: bool = not talk.open.is_empty()
	me.global_position = first.global_position + (me.global_position - first.global_position).normalized() * 7.0
	await _wait(0.3)
	_say(not a1.is_empty() and shut_by_key and was_open and talk.open.is_empty() and not talk._box.visible,
		"the key again shuts the box (%s); walking 7 m off shuts it (open before %s, after %s)" % [shut_by_key, was_open, not talk.open.is_empty()])

	# aside
	await _face(first, 1.6)
	me.rotation.y += PI
	await _wait(0.3)
	_say(talk.target != first and not _prompt().ends_with("] Talk"), "somebody behind the player is not the one faced (target %s, the prompt '%s')" % [talk.target, _prompt()])

	# guest
	if not alone:
		await _guest_check()
	_end()


## Townsfolk of chosen nerve and temper, an officer and a keeper, stood 6 m apart beside the player.
func _stage() -> void:
	var kinds := [["base:pedestrian", "warm", 0.8, 0.1], ["base:pedestrian", "short", 0.6, 0.95], ["base:pedestrian", "jumpy", 0.1, 0.5],
		["base:pedestrian", "plain", 0.5, 0.5], ["base:officer", "officer", 0.8, 0.5], ["base:pedestrian", "keeper", 0.6, 0.2],
		["base:pedestrian", "afraid", 0.1, 0.5]]
	var start: Vector3 = me.global_position
	var side := me.global_transform.basis.x
	side.y = 0.0
	side = side.normalized()
	var cells: Array = People.home_cells()
	for i in kinds.size():
		var k: Array = kinds[i]
		# A resident of the town (their name, job and home from core/people.gd), as the street's walkers are.
		var pick: int = People.number(cells[(i * 7) % cells.size()], 0) if not cells.is_empty() else 7700 + i * 13
		var p: Vector3 = start + side * (6.0 * (i + 1))
		var at: Vector3 = main.ground(Vector3(p.x, 0.0, p.z)) + Vector3.UP * 0.95
		var n: Node = main.spawn_entity({"id": k[0], "xform": Transform3D(Basis(), at), "path": [at], "pick": pick,
			"armed": false, "fighter": false, "nerve": k[2], "temper": k[3], "transient": true})
		if n == null:
			_say(false, "could not stand %s on the street" % k[1])
			continue
		if k[1] == "keeper":
			n.set_meta("role", "keeper")
		people.append([n, k[1]])
	await _wait(1.0)
	for pair in people:
		pair[0].freeze = true          # (they stand where they are put: the check is about words, not walking)


## Put this player `dist` metres from `body`, facing it, and wait for the look.
func _face(body: Node3D, dist: float) -> void:
	var away: Vector3 = me.global_position - body.global_position
	away.y = 0.0
	if away.length() < 0.1:
		away = Vector3.RIGHT
	away = away.normalized()
	var at: Vector3 = body.global_position + away * dist
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(at.x, body.global_position.y + 0.1, at.z)
	me.rotation.y = atan2(away.x, away.z)        # (forward is -z: toward the body)
	await _wait(0.35)


## Press the talk key (its own binding, as an input event) and wait for the host's answer.
func _ask() -> Dictionary:
	talk._close()
	var e: InputEvent = _key()
	if e == null:
		return {}
	var down: InputEvent = e.duplicate()
	down.pressed = true
	Input.parse_input_event(down)
	Input.flush_buffered_events()
	var up: InputEvent = e.duplicate()
	up.pressed = false
	Input.parse_input_event(up)
	Input.flush_buffered_events()
	var waited := 0.0
	while waited < 2.0 and talk.open.is_empty():
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	return talk.open.duplicate()


## The key again: true when the box went.
func _close() -> bool:
	if talk.open.is_empty():
		return true
	var e: InputEvent = _key()
	var down: InputEvent = e.duplicate()
	down.pressed = true
	Input.parse_input_event(down)
	Input.flush_buffered_events()
	var up: InputEvent = e.duplicate()
	up.pressed = false
	Input.parse_input_event(up)
	Input.flush_buffered_events()
	await get_tree().physics_frame
	await get_tree().physics_frame
	return talk.open.is_empty()


func _key() -> InputEvent:
	for e in InputMap.action_get_events("talk") if InputMap.has_action("talk") else []:
		if e is InputEventKey:
			var k := InputEventKey.new()
			k.physical_keycode = e.physical_keycode
			k.keycode = e.keycode if e.keycode != 0 else e.physical_keycode
			return k
	return null


# --- the guest ------------------------------------------------------------------------------

func _guest_check() -> void:
	var waited := 0.0
	while waited < 60.0 and main.players.get_child_count() < 2:
		await _wait(0.5)
		waited += 0.5
	if main.players.get_child_count() < 2:
		_say(false, "guest: no guest joined in %.0f s" % waited)
		return
	var body: Node3D = people[3][0]
	talk.sent.clear()
	me.global_position += Vector3(0, 0, 30)     # (the host's own player out of the way)
	await _wait(2.0)
	go.rpc(body.get_path())
	waited = 0.0
	while waited < 25.0 and guest_report.is_empty():
		await _wait(0.5)
		waited += 0.5
	var peer := int(guest_report.get("peer", 0))
	var sent: Dictionary = talk.sent.get(peer, {})
	_say(not guest_report.is_empty() and str(guest_report.get("text", "")) != "" and str(guest_report.get("text", "")) == str(sent.get("text", "~")) and talk.open.is_empty(),
		"guest: its talk got the host's line (guest '%s', host sent '%s'); the host's own box %s" % [guest_report.get("text", "no report after %.0f s" % waited), sent.get("text", ""), "shut" if talk.open.is_empty() else "OPEN"])


@rpc("authority", "call_remote", "reliable")
func go(path: NodePath) -> void:
	var body: Node3D = get_node_or_null(path)
	var out := {"peer": multiplayer.get_unique_id(), "text": ""}
	if body != null:
		for i in 3:
			await _face(body, 1.5)
			await _wait(1.0)         # (the host sees the guest's body where it is now)
			var a: Dictionary = await _ask()
			if not a.is_empty():
				out["text"] = str(a.get("text", ""))
				out["name"] = str(a.get("name", ""))
				break
	print("TALK guest: %s" % out)
	report.rpc_id(1, out)


@rpc("any_peer", "call_remote", "reliable")
func report(out: Dictionary) -> void:
	guest_report = out


func _guest_half() -> void:
	print("TALK guest: in the game; waiting for the host to send it to somebody")
	var waited := 0.0
	while waited < 180.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(0.5)
		waited += 0.5
	get_tree().quit(0)


# --- verdicts -------------------------------------------------------------------------------

func _say(ok: bool, what: String) -> void:
	said += 1
	print("TALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## The one prompt on the screen (core/offers.gd draws it for every offer, talking too: objects job 5).
func _prompt() -> String:
	return main.offers.prompt_text()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _end() -> void:
	var want := EXPECTED_ALONE if alone else EXPECTED
	if said != want and failed == 0:
		print("TALK FAIL: %d verdicts, %d expected: a part did not run" % [said, want])
		failed += 1
	print("TALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
