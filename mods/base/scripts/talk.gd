extends Node
## Talking to people (item 177, walaby 2026-12-07: "even if they just pop up some text box
## when you come up to them"). An ordinary script mod. The words are data:
## mods/base/talk/talk.json, and mods/base/talk/README.md has every key.
##
## ON EVERY MACHINE, for its own player on foot: somebody within "reach" metres whom the
## player faces (within "facing" degrees of where the body looks) has a prompt at the foot of
## the screen, "[T] Talk", the key read from the bindings (the "talk" control,
## mods/base/controls/default.json). Talking is one of the use key's offers (core/offers.gd,
## objects job 5): this script offers the person (offers_for), the one prompt is the offers', and the
## talk key or the use key (a pad's only way: talk has no button there) asks only when talking is the
## offer that wins, so a car or a seat nearer in front is not talked over. Pressing it asks the host, talk_to(path); the host's
## answer, said(path, answer), opens a box with the person's name and what they say. The same
## key closes it, and so does walking more than "close_at" metres off, getting into a car,
## or the person dying. Nothing stops: the world goes on, and only the player who spoke sees
## the box (the answer is sent to that peer alone).
##
## ON THE HOST: line_for(body, peer) is the answer. It reads the person's role (the body's
## "role" meta, set by core/hours_keeper.gd for a shop's keeper, else the kind's entry in
## "roles", else "person"), their name and job (core/people.gd, the same as the card), their
## mood ("moods": the first whose bounds their nerve and temper meet), their manner (the
## drunk), the hour, the weather (core/weather.gd's state), and what they saw lately (a crime,
## a crash, a fire, a fright: heard here from the game's events within "hears" metres, kept for
## "lately" seconds). Every line whose conditions all hold is a candidate, a line weighing more
## the more conditions it names, so a line about the rain beats a plain one in the rain; which
## candidate is drawn comes from the person's number and how often they have been spoken to,
## so two people differ and the same person does not say the same thing twice running.
## Somebody frightened, angry, holding a gun, down or dead does not stop: the answer is
## "declined", with one of the "declines" lines for why. Somebody who talks stops and faces the
## speaker for "stops_for" seconds (the stance core/npc.gd keeps for watching a fight).
##
## HOW IT IS MEANT TO GROW (none of it built): a line's "then" record is passed to the
## speaker's machine untouched as the answer's "then". Planned keys: choices (a short list
## of replies, each naming the line it leads to), favour (a job the person asks for, an id
## in a favours/ folder), shop (the keeper's goods: a shops/ id), lead (a place or a
## person to look for, marked on the map). talk.gd shows none of them yet.
##
## For tools and script mods, through Hooks.get_node_or_null("base_talk"):
##     target        the person this machine's player could talk to now, or null
##     open          the answer in the box ({} when none): {who, name, role, mood, text, declined, why, line, then}
##     line_for(body, peer)   (host) the answer, without sending it
##     press()       as if the talk key were pressed (a tool has no fingers)
##     seen          (host) who -> {what: [when, more]}: what each person saw lately
##     stats         {asked, declined, said}
##     sent          (host) peer -> the last answer sent to that machine
## Events: person_talked {entity, peer, line, declined} (host).

const People := preload("res://core/people.gd")
const Weather := preload("res://core/weather.gd")
const Ui := preload("res://core/ui.gd")
const Controls := preload("res://core/controls.gd")

const ACTION := "talk"
const LOOK_EVERY := 0.1
const SEEN_MOST := 256

var conf: Dictionary = {}           # the merged file's settings
var lines: Array = []               # every line, base first, a later mod's replacing by id
var declines: Dictionary = {}
var target: Node3D = null
var open: Dictionary = {}
var open_path := NodePath()
var seen: Dictionary = {}
var spoken: Dictionary = {}         # (host) who -> how often they have been spoken to
var _last: Dictionary = {}          # (host) who -> the id of the line they said last
var _said: Dictionary = {}          # (host) who -> {line id: when (ms)}: what they said to a player lately (item 298)
var stats := {"asked": 0, "declined": 0, "said": 0, "worn_out": 0}
var sent: Dictionary = {}           # (host) peer -> the last answer sent to them (for the checks)
var fault := ""                     # tools/talk.gd --talk-break: "off" answers nothing, "same" always the first line, "brave" nobody declines, "repeat" no memory of what was said (item 298)
var _look_left := 0.0
var _layer: CanvasLayer
var _prompt: PanelContainer
var _prompt_text: Label
var _box: PanelContainer
var _box_name: Label
var _box_text: Label


func _ready() -> void:
	_read()
	add_to_group("offer_providers")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--talk-break="):
			fault = arg.get_slice("=", 1)
	Hooks.on("crime_committed", _crime)
	Hooks.on("vehicle_crashed", _crash)
	Hooks.on("vehicle_exploded", func(i): _heard_at(_pos(i.get("vehicle")), "fire"))
	Hooks.on("explosion", func(i): _heard_at(i.get("at", Vector3.INF), "fire"))
	Hooks.on("npc_scared", func(i): _note(i.get("entity"), "fright"))
	_layer = CanvasLayer.new()
	_layer.layer = 5
	add_child(_layer)
	_prompt = Ui.panel(10, 5)
	_prompt.name = "TalkPrompt"
	_prompt_text = Ui.label("", Ui.SIZE, Ui.TEXT)
	_prompt.add_child(_prompt_text)
	_layer.add_child(_prompt)
	_prompt.hide()
	_box = Ui.panel(14, 10)
	_box.name = "TalkBox"
	var rows := VBoxContainer.new()
	_box.add_child(rows)
	_box_name = Ui.label("", Ui.SIZE, Ui.GOLD)
	rows.add_child(_box_name)
	_box_text = Ui.label("", Ui.SIZE, Ui.TEXT)
	_box_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box_text.custom_minimum_size = Vector2(420, 0)
	rows.add_child(_box_text)
	_layer.add_child(_box)
	_box.hide()


func _read() -> void:
	conf = {"reach": 2.6, "facing": 55.0, "close_at": 4.5, "stops_for": 8.0, "lately": 300.0, "crash_speed": 9.0, "fresh_secs": 900.0,
		"hears": {}, "roles": {}, "moods": []}
	lines = []
	declines = {}
	var keys: Array = Mods.data("talk").keys()
	keys.sort_custom(func(a, b): return (0 if str(a).begins_with("base:") else 1) < (0 if str(b).begins_with("base:") else 1))
	for k in keys:
		var f: Dictionary = Mods.data("talk")[k]
		for key in f:
			if key == "lines" and f[key] is Array:
				for l in f[key]:
					if not l is Dictionary or str(l.get("text", "")) == "":
						continue
					var at := -1
					for i in lines.size():
						if l.has("id") and str(lines[i].get("id", "")) == str(l["id"]):
							at = i
					if at >= 0:
						lines[at] = l
					else:
						lines.append(l)
			elif key == "declines" and f[key] is Dictionary:
				for why in f[key]:
					declines[why] = (declines.get(why, []) as Array) + (f[key][why] as Array)
			elif (key == "roles" or key == "hears") and f[key] is Dictionary:
				conf[key].merge(f[key], true)
			elif key != "about":
				conf[key] = f[key]


# --- what people saw lately (host) ---

func _key(body: Variant) -> int:
	if body == null or not is_instance_valid(body) or not body is Node or not (body as Node).is_in_group("npcs"):
		return 0
	return int(body.get("person")) if body.get("person") != null else 0


func _pos(n: Variant) -> Vector3:
	return (n as Node3D).global_position if n != null and is_instance_valid(n) and n is Node3D else Vector3.INF


func _note(body: Variant, what: String, more: String = "") -> void:
	var who := _key(body)
	if who == 0 or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var rec: Dictionary = seen.get(who, {})
	rec[what] = [_now(), more]
	seen[who] = rec
	if seen.size() > SEEN_MOST:
		seen.erase(seen.keys()[0])


func _heard_at(at: Variant, what: String, more: String = "") -> void:
	if not at is Vector3 or not (at as Vector3).is_finite() or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var r := float(conf["hears"].get(what, 40.0))
	for body in get_tree().get_nodes_in_group("npcs"):
		if not bool(body.get("dead")) and (body as Node3D).global_position.distance_to(at) <= r:
			_note(body, what, more)


func _crime(info: Dictionary) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("players") == null:
		return
	var player: Node3D = main.players.get_node_or_null(str(int(info.get("by", 0))))
	var crime: Variant = info.get("crime", {})
	_heard_at(_pos(player), "crime", str(crime.get("name", "")) if crime is Dictionary else "")


func _crash(info: Dictionary) -> void:
	if float(info.get("speed", 0.0)) >= float(conf["crash_speed"]):
		_heard_at(_pos(info.get("vehicle")), "crash")


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


# --- the answer (host) ---

## Any machine asks the host what the person at `path` says to its player.
@rpc("any_peer", "call_local", "reliable")
func talk_to(path: NodePath) -> void:
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	var main := get_tree().current_scene
	var body: Node = get_node_or_null(path)
	var player: Node3D = main.players.get_node_or_null(str(peer)) if main != null and main.get("players") != null else null
	if _key(body) == 0 or player == null or player.global_position.distance_to((body as Node3D).global_position) > float(conf["close_at"]) + 1.0:
		return
	if fault == "off":
		return
	var answer := line_for(body, peer, player)
	if not bool(answer["declined"]) and body.get("watching") != null:
		body.set("watching", maxf(float(body.get("watching")), float(conf["stops_for"])))
		body.set("_watch_at", player.global_position)
	sent[peer] = answer
	said.rpc_id(peer, path, answer)


## The host's answer, to the one machine that asked.
@rpc("authority", "call_local", "reliable")
func said(path: NodePath, answer: Dictionary) -> void:
	open = answer
	open_path = path
	_box_name.text = str(answer.get("name", ""))
	_box_text.text = str(answer.get("text", ""))
	_box.show()
	# The answer already goes to the person asking. Acknowledge them on that screen
	# without changing either character's path, or sending a second network message.
	var person := get_node_or_null(path) as Node3D
	var main := get_tree().current_scene
	var me: Node3D = main.local_player() if main != null and main.has_method("local_player") else null
	if person != null and me != null and not bool(answer.get("declined", false)):
		for body in [person, me]:
			var fig: Node = body.get("figure")
			if is_instance_valid(fig) and fig.get("motion") != null:
				fig.motion.attend(me if body == person else person, body == person)


## What `body` says to `peer`, worked out here (the host).
func line_for(body: Node, peer: int, speaker: Node3D = null) -> Dictionary:
	var who := _key(body)
	var people: Node = Hooks.get_node_or_null("base_people")
	var card: Dictionary = people.card_for(body, peer) if people != null else {"name": "", "job": ""}
	var d := People.describe(who, str(card.get("job", "")))
	var def_id := str(body.get("def_id")) if body.get("def_id") != null else ""
	var role_rec: Dictionary = conf["roles"].get(def_id, {})
	var role := str(body.get_meta("role")) if body.has_meta("role") else str(role_rec.get("role", "person"))
	var name := str(card.get("name", d.get("name", "")))
	if role_rec.has("job"):
		card["job"] = str(role_rec["job"])        # (an officer's trade is the uniform, whatever the census gave the number)
	if role_rec.has("name"):
		name = str(role_rec["name"]).replace("{first}", str(d.get("first", ""))).replace("{last}", str(d.get("last", "")))
	var mood := _mood(body)
	var answer := {"who": who, "name": name, "job": str(card.get("job", "")), "role": role, "mood": mood,
		"text": "", "declined": false, "why": "", "line": "", "then": {}}
	stats["asked"] += 1
	var why := _why_not(body)
	var staff: Dictionary = body.get_meta("data", {}).get("shopkeeper", {})
	if not staff.is_empty() and speaker != null:
		var shops: Node = Hooks.get_node_or_null("base_shopkeepers")
		if shops != null:
			shops.reply(body, speaker, peer, answer, why)
			stats["declined" if answer["declined"] else "said"] += 1
			Hooks.emit("person_talked", {"entity": body, "peer": peer, "line": answer["line"], "declined": answer["declined"]})
			return answer
	if body.has_meta("baker") and speaker != null:
		var bakers: Node = Hooks.get_node_or_null("base_bakers")
		if bakers != null:
			bakers.reply(body, speaker, peer, answer, why)
			stats["declined" if answer["declined"] else "said"] += 1
			Hooks.emit("person_talked", {"entity": body, "peer": peer, "line": answer["line"], "declined": answer["declined"]})
			return answer
	if why != "":
		var say: Array = declines.get(why, ["..."])
		answer["declined"] = true
		answer["why"] = why
		answer["text"] = str(say[(who + int(spoken.get(who, 0))) % say.size()]) if not say.is_empty() else "..."
		spoken[who] = int(spoken.get(who, 0)) + 1
		stats["declined"] += 1
		Hooks.emit("person_talked", {"entity": body, "peer": peer, "line": "", "declined": true})
		return answer
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	# Item 303: somebody at a gate the map closes says why, and what would change it (mods/base/scripts/gates.gd).
	if body.has_meta("gate"):
		var gates: Node = Hooks.get_node_or_null("base_gates")
		var gate := str(body.get_meta("gate"))
		var words: String = gates.words_for(gate, hour) if gates != null else ""
		if words != "":
			var title: String = gates.title_for(gate, str(d.get("first", "")), str(d.get("last", "")))
			if title != "":
				answer["name"] = title
			answer["text"] = words
			answer["line"] = "gate:" + gate
			stats["said"] += 1
			Hooks.emit("person_talked", {"entity": body, "peer": peer, "line": answer["line"], "declined": false})
			return answer
	var weather := str(Weather.now().get("state", "clear"))
	var lately := _lately(who)
	var traits: Array = body.traits() if body.has_method("traits") else []
	var edge := edge_distance(get_tree().current_scene, (body as Node3D).global_position)
	var picks: Array = []
	var total := 0
	for l in lines:
		var w := _weight(l, role, mood, answer["job"], str(body.get("manner")) if body.get("manner") != null else "", hour, weather, lately, traits, edge)
		if w > 0:
			picks.append([l, w])
			total += w
	if picks.is_empty():
		answer["text"] = "..."
		return answer
	# Item 298: a person does not say again what they said lately ("fresh_secs"), while they have
	# something else to say; when everything has been said, the longest ago comes round first.
	if fault != "same" and fault != "repeat":
		var memory: Dictionary = _said.get(who, {})
		var now_ms := Time.get_ticks_msec()
		var fresh := picks.filter(func(p): return now_ms - int(memory.get(str(p[0].get("id", "")), -10000000)) > int(float(conf.get("fresh_secs", 900.0)) * 1000.0))
		if fresh.is_empty():
			stats["worn_out"] += 1
			var oldest = picks[0]
			for p in picks:
				if int(memory.get(str(p[0].get("id", "")), 0)) < int(memory.get(str(oldest[0].get("id", "")), 0)):
					oldest = p
			fresh = [oldest]
		if fresh.size() < picks.size():
			picks = fresh
			total = 0
			for p in picks:
				total += int(p[1])
	var n := int(spoken.get(who, 0))
	spoken[who] = n + 1
	var roll := 0 if fault == "same" else absi(hash([who, n])) % total
	var chosen: Dictionary = picks[0][0]
	if fault != "same":
		for p in picks:
			roll -= int(p[1])
			if roll < 0:
				chosen = p[0]
				break
	# The same line twice running is drawn again once, from the rest (a person is not a record).
	if fault != "same" and picks.size() > 1 and str(chosen.get("id", "")) != "" and str(chosen.get("id", "")) == str(_last.get(who, "")):
		chosen = picks[(picks.find_custom(func(p): return p[0] == chosen) + 1 + absi(hash([who, n, 1])) % (picks.size() - 1)) % picks.size()][0]
	_last[who] = str(chosen.get("id", ""))
	if not _said.has(who):
		_said[who] = {}
	_said[who][str(chosen.get("id", ""))] = Time.get_ticks_msec()
	var crime := str(lately.get("crime", ["", ""])[1]) if lately.has("crime") else ""
	answer["text"] = str(chosen["text"]).replace("{first}", str(d.get("first", ""))).replace("{name}", name) \
		.replace("{job}", str(answer["job"]).to_lower()).replace("{crime}", crime.to_lower() if crime != "" else "thing")
	answer["line"] = str(chosen.get("id", ""))
	answer["then"] = chosen.get("then", {}) if chosen.get("then") is Dictionary else {}
	stats["said"] += 1
	Hooks.emit("person_talked", {"entity": body, "peer": peer, "line": answer["line"], "declined": false})
	return answer



## Why somebody will not stop, "" when they will.
func _why_not(body: Node) -> String:
	if fault == "brave":
		return ""
	if bool(body.get("dead")) or float(body.get("knocked")) > 0.0 or bool(body.get("limp")):
		return "down"
	if str(body.get("drawn")) != "":
		return "armed"
	if float(body.get("angry")) > 0.0:
		return "angry"
	if float(body.get("scared")) > 0.0:
		return "afraid"
	return ""


func _mood(body: Node) -> String:
	var nerve := float(body.get("nerve")) if body.get("nerve") != null else 0.5
	var temper := float(body.get("temper")) if body.get("temper") != null else 0.5
	for m in conf["moods"]:
		if m.has("temper_over") and temper <= float(m["temper_over"]):
			continue
		if m.has("temper_under") and temper >= float(m["temper_under"]):
			continue
		if m.has("nerve_over") and nerve <= float(m["nerve_over"]):
			continue
		if m.has("nerve_under") and nerve >= float(m["nerve_under"]):
			continue
		return str(m.get("mood", "plain"))
	return "plain"


func _lately(who: int) -> Dictionary:
	var out := {}
	var rec: Dictionary = seen.get(who, {})
	for what in rec:
		if _now() - float(rec[what][0]) <= float(conf["lately"]):
			out[what] = rec[what]
	return out


## Metres from `at` to the nearest edge of the map (its squares and open country: the city's lo
## and hi), INF on a map without them. The perimeter runs along that edge (mods/base/scripts/perimeter.gd).
static var edge_break := OS.get_cmdline_user_args().has("--edge-break=off")    # made fault: "edge_within" and "edge_beyond" are ignored
func edge_distance(main: Node, at: Vector3) -> float:
	var city = main.get("city") if main != null else null
	if city == null or city.get("lo") == null:
		return INF
	var cs := float(city.cell_size)
	var west := (float(city.lo.x) - 0.5) * cs
	var east := (float(city.hi.x) + 0.5) * cs
	var north := (float(city.lo.y) - 0.5) * cs
	var south := (float(city.hi.y) + 0.5) * cs
	return maxf(0.0, minf(minf(at.x - west, east - at.x), minf(at.z - north, south - at.z)))


## How heavily a line weighs for this person now: 0 when any of its conditions does not hold.
func _weight(l: Dictionary, role: String, mood: String, job: String, manner: String, hour: float, weather: String, lately: Dictionary, traits: Array = [], edge: float = INF) -> int:
	if str(l.get("role", "person")) != role:
		return 0
	# Item 624 (walaby, 2026-12-18: "the further you are from the perimeter the easier it is to pretend"):
	# how far the speaker stands from the map's edge, and a line's chance to be in the draw at all.
	if l.has("edge_within") and not edge_break and edge > float(l["edge_within"]):
		return 0
	if l.has("edge_beyond") and not edge_break and edge <= float(l["edge_beyond"]):
		return 0
	if l.has("chance") and randf() >= float(l["chance"]):
		return 0
	var named := 0
	if l.has("mood"):
		if not (l["mood"] as Array).has(mood):
			return 0
		named += 1
	if l.has("job"):
		if not (l["job"] as Array).has(job):
			return 0
		named += 2
	if l.has("manner"):
		if str(l["manner"]) != manner:
			return 0
		named += 2
	if l.has("trait"):               # (one trait or a list: any of the person's, core/people.gd traits())
		var wants: Array = l["trait"] if l["trait"] is Array else [l["trait"]]
		if not wants.any(func(t): return traits.has(str(t))):
			return 0
		named += 2
	if l.has("hours"):
		if not People.in_hours(l["hours"], hour):
			return 0
		named += 1
	if l.has("weather"):
		if not (l["weather"] as Array).has(weather):
			return 0
		named += 1
	if l.has("saw"):
		if not lately.has(str(l["saw"])):
			return 0
		named += 3
	return maxi(1, int(l.get("weight", 1))) * (1 + 2 * named)


# --- the prompt and the box (every machine, its own player) ---

func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	var me: Node3D = main.local_player() if main != null and main.has_method("local_player") and main.get("in_game") == true else null
	if me == null or me.get("vehicle") != null or bool(me.get("dead")):
		target = null
		_prompt.hide()
		_close()
		return
	if not open.is_empty():
		var body := get_node_or_null(open_path) as Node3D
		if body == null or bool(body.get("dead")) or body.global_position.distance_to(me.global_position) > float(conf["close_at"]):
			_close()
	_look_left -= delta
	if _look_left <= 0.0:
		_look_left = LOOK_EVERY
		target = _faced(me)
	var show_prompt := target != null and open.is_empty() and not Net.ui_open and main.get("offers") == null
	if show_prompt:                    # (only with no core/offers.gd, which draws the one prompt)
		_prompt_text.text = "[%s] Talk" % (Controls.bound_text(ACTION, "buttons") if Controls.pad else Controls.bound_text(ACTION, "keys"))
		_prompt.reset_size()
		var view := get_viewport().get_visible_rect().size
		_prompt.position = Vector2((view.x - _prompt.size.x) * 0.5, view.y * 0.72)
	_prompt.visible = show_prompt
	if _box.visible:
		_box.reset_size()
		var view := get_viewport().get_visible_rect().size
		_box.position = Vector2((view.x - _box.size.x) * 0.5, view.y * 0.72 - _box.size.y - 8.0)


func _unhandled_input(event: InputEvent) -> void:
	if InputMap.has_action(ACTION) and event.is_action_pressed(ACTION) and not event.is_echo() and not Net.ui_open:
		press()


## The talk key: closes the box that is open, or asks the person faced, when talking is the offer
## that wins (core/offers.gd).
func press() -> void:
	if not open.is_empty():
		_close()
		return
	var main := get_tree().current_scene
	var me: Node3D = main.local_player() if main != null and main.has_method("local_player") else null
	if main != null and main.get("offers") != null and me != null:
		main.offers.press(me, ACTION)
		return
	if target != null and is_instance_valid(target):
		talk_to.rpc_id(1, target.get_path())


## core/offers.gd asks: the person `me` could talk to now, as an offer. (With the box open, the use
## key shuts it, as the talk key does, so it is not left open behind a car's door.)
func offers_for(me: Node3D) -> Array:
	if me.get("vehicle") != null or bool(me.get("dead")):
		return []
	if not open.is_empty():
		return [{"verb": "talk", "label": "Stop talking", "action": ACTION, "at": me.global_position, "d": 0.0,
			"faced": true, "thing": get_node_or_null(open_path), "do": _close}]
	var body := _faced(me)
	if body == null:
		return []
	return [{"verb": "talk", "label": "Talk", "action": ACTION, "at": body.global_position, "faced": true,
		"thing": body, "do": _ask.bind(body.get_path())}]


func _ask(path: NodePath) -> void:
	talk_to.rpc_id(1, path)


func _close() -> void:
	open = {}
	open_path = NodePath()
	if _box.visible:
		_box.hide()


## The person nearest within reach whom `me` faces, or null.
func _faced(me: Node3D) -> Node3D:
	var ahead := -me.global_transform.basis.z
	ahead.y = 0.0
	if ahead.length() < 0.01:
		return null
	ahead = ahead.normalized()
	var cos_most := cos(deg_to_rad(float(conf["facing"])))
	var best: Node3D = null
	var best_d := float(conf["reach"])
	for body in get_tree().get_nodes_in_group("npcs"):
		if bool(body.get("dead")):
			continue
		var to: Vector3 = (body as Node3D).global_position - me.global_position
		to.y = 0.0
		var d := to.length()
		if d < best_d and d > 0.05 and ahead.dot(to / d) >= cos_most:
			best = body
			best_d = d
	return best
