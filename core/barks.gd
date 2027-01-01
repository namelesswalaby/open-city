extends Node
## Barks: lines people say unasked, shown as words over the head (docs/people.md section 5 and Job 7;
## mods/base/talk/barks.json, and mods/base/talk/README.md has every key; tools/barks.gd checks it).
## Made by core/main.gd on every machine as the child "Barks", so the host's call reaches the same node.
##
## The host decides. It is told what happens to people by the hooks they already send:
##     person_reacted  aimed_at, friend_hurt, body_found (with the answer they gave: `do`)
##     npc_answered    bumped (the bump's answer)
##     npc_scared      car_close, when what scared them was a car coming at them (npc._why "car")
##     npc_watching    person_fights, when the fight they stopped to watch is a person's (`by` 0)
##     npc_break       break, a bad day begun (moods.json; `do` is the break: sulk, cry, smash...) (item 609)
##     person_knew     knew_you, somebody with a grudge knows the player again (`do`: fight or run) (item 617)
##     person_noticed  honked_at, driven_at, walked_up, and noticed_again (`do`: the thought kept) (core/notice.gd, item 780)
## and once a second it looks for two residents who know each other (core/people.gd knows) within
## "greet_within" of each other, near a player: one greets the other by name ("greeting").
## gun_seen's lines wait in the data: nobody is told gun_seen yet (docs/people.md section 4).
## What is offered in one frame is taken nearest a player first, and said only if: a player is in
## earshot; that person has not barked for "bark_every" s; and no bark was heard within the earshot
## of any player near them for "earshot_every" s. The line is drawn from the event's lines whose
## conditions hold. It is shown over the head on the host if its player is in earshot, and sent to
## each guest whose player is (`heard`), and to nobody else.
## Events (host, and on a guest when it hears one): npc_barked {entity, event, line}.
## Made faults: --barks-break=deaf (nothing is said), --barks-break=rate (the rates are not held),
## --barks-break=nobreak (a bad day is not heard, as before item 609), --barks-break=noknew (a grudge
## known again is not heard, as before item 617).

const People := preload("res://core/people.gd")
const Reactions := preload("res://core/reactions.gd")
const Weather := preload("res://core/weather.gd")
const Figure := preload("res://core/figure.gd")

static var break_deaf := OS.get_cmdline_user_args().has("--barks-break=deaf")
static var break_rate := OS.get_cmdline_user_args().has("--barks-break=rate")
static var break_nobreak := OS.get_cmdline_user_args().has("--barks-break=nobreak")
static var break_noknew := OS.get_cmdline_user_args().has("--barks-break=noknew")

var main: Node
var conf := {}
var lines := {}                  # event -> [line records]
var said := 0                    # barks said (host)
var refused := 0                 # barks offered and not said (host; the rates, or nobody near)
var _offers: Array = []          # this frame's offers: {who, event, do, other, knows}
var _person_at := {}             # host: npc instance id -> when it last barked (seconds)
var _player_at := {}             # host: peer -> when a bark was last heard within its earshot
var _greeted := {}               # host: "a:b" -> when a greeted b
var _greet_in := 1.0
var _shown: Array = []           # the Label3Ds over heads on this machine (each with its meta "until")


func setup(m: Node) -> void:
	main = m
	_read()
	Hooks.on("person_reacted", func(i):
		var ev := str(i.get("event", ""))
		if ev in ["aimed_at", "friend_hurt", "body_found"]:
			var other = i.get("about", i.get("body"))
			offer(i.get("entity"), ev, str(i.get("do", "")), other if other is Node3D else null, str(i.get("knows", ""))))
	Hooks.on("npc_answered", func(i): offer(i.get("entity"), "bumped", str(i.get("answer", ""))))
	Hooks.on("npc_scared", func(i):
		var e = i.get("entity")
		if is_instance_valid(e) and str(e.get("_why")) == "car":
			offer(e, "car_close"))
	Hooks.on("npc_watching", func(i): if int(i.get("by", 0)) == 0: offer(i.get("entity"), "person_fights"))
	Hooks.on("npc_break", func(i): if not break_nobreak: offer(i.get("entity"), "break", str(i.get("do", ""))))
	Hooks.on("person_knew", func(i): if not break_noknew: offer(i.get("entity"), "knew_you", str(i.get("do", ""))))
	Hooks.on("person_noticed", func(i): offer(i.get("entity"), str(i.get("event", "")), str(i.get("do", ""))))


func _read() -> void:
	conf = {"earshot": 22.0, "bark_every": 8.0, "earshot_every": 3.0, "shown_for": 3.2, "above": 0.45, "greet_within": 3.5, "greet_again": 90.0}
	lines = {}
	var all: Dictionary = Mods.data("talk")
	var keys: Array = all.keys()
	keys.sort_custom(func(a, b): return (0 if str(a).begins_with("base:") else 1) < (0 if str(b).begins_with("base:") else 1))
	for k in keys:
		var f = all[k]
		if not f is Dictionary or not f.get("barks") is Dictionary:
			continue
		for key in ["earshot", "bark_every", "earshot_every", "shown_for", "above", "greet_within", "greet_again"]:
			if f.has(key):
				conf[key] = float(f[key])
		for ev in f["barks"]:
			if not lines.has(ev):
				lines[ev] = []
			for l in f["barks"][ev]:
				if l is Dictionary and str(l.get("text", "")) != "":
					lines[ev].append(l)


## Something happened to `who` worth a word (host). `other`: the one it is about (a friend, a body,
## the one greeted), for {other} in the line.
func offer(who, event: String, answer: String = "", other: Node3D = null, knows: String = "") -> void:
	if not multiplayer.is_server() or not is_instance_valid(who) or not who.is_in_group("npcs") or not lines.has(event):
		return
	_offers.append({"who": who, "event": event, "do": answer, "other": other, "knows": knows})


func _physics_process(delta: float) -> void:
	if main == null or multiplayer.multiplayer_peer == null:
		return
	var now := Time.get_ticks_msec() / 1000.0
	for i in range(_shown.size() - 1, -1, -1):
		var label: Label3D = _shown[i] if is_instance_valid(_shown[i]) else null
		if label == null or now > float(label.get_meta("until", 0.0)):
			if label != null:
				label.queue_free()
			_shown.remove_at(i)
	if not multiplayer.is_server():
		return
	_greet_in -= delta
	if _greet_in <= 0.0:
		_greet_in = 1.0
		_look_for_greetings(now)
	if _offers.is_empty():
		return
	var ears := _ears()
	var earshot := float(conf["earshot"])
	for o in _offers:
		o["d"] = _nearest(o["who"], ears) if is_instance_valid(o["who"]) else INF
	_offers.sort_custom(func(a, b): return float(a["d"]) < float(b["d"]))
	var offers := _offers
	_offers = []
	for o in offers:
		var who = o["who"]
		if not is_instance_valid(who) or bool(who.get("dead")) or float(o["d"]) > earshot or break_deaf:
			refused += 1
			continue
		var id: int = who.get_instance_id()
		var near: Array = ears.filter(func(e): return (e[1] as Vector3).distance_to(who.global_position) <= earshot)
		if not break_rate:
			if now - float(_person_at.get(id, -1000.0)) < float(conf["bark_every"]) or near.any(func(e): return now - float(_player_at.get(e[0], -1000.0)) < float(conf["earshot_every"])):
				refused += 1
				continue
		var line := pick(who, str(o["event"]), str(o["do"]), o["other"], str(o["knows"]))
		if line == "":
			refused += 1
			continue
		_person_at[id] = now
		for e in near:
			_player_at[e[0]] = now
		said += 1
		var me := multiplayer.get_unique_id()
		var path := str(main.get_path_to(who))
		for e in near:
			if int(e[0]) == me:
				_show(who, line, str(o["event"]))
			else:
				heard.rpc_id(int(e[0]), path, line, str(o["event"]))
		Hooks.emit("npc_barked", {"entity": who, "event": o["event"], "line": line})


## Every player on the map: [peer, where].
func _ears() -> Array:
	var out: Array = []
	for p in main.players.get_children():
		if p is Node3D and p.get("peer_id") != null:
			out.append([int(p.peer_id), (p as Node3D).global_position])
	return out


func _nearest(who: Node3D, ears: Array) -> float:
	var best := INF
	for e in ears:
		best = minf(best, (e[1] as Vector3).distance_to(who.global_position))
	return best


## The line `who` says for `event` (their answer `answer`), "" when none fits. Every line whose
## conditions hold is a candidate; one that names more weighs more (as talk.json's do).
func pick(who: Node3D, event: String, answer: String = "", other: Node3D = null, knows: String = "") -> String:
	var person := int(who.get("person")) if who.get("person") != null else 0
	var d: Dictionary = People.describe(person) if person > 0 else {}
	var facts := {"nerve": float(who.get("nerve")) if who.get("nerve") != null else 0.5,
		"temper": float(who.get("temper")) if who.get("temper") != null else 0.5,
		"fighter": bool(who.get("fighter")), "armed": str(who.get("carries")) not in ["", "<null>"],
		"manner": str(who.get("manner")) if who.get("manner") != null else "", "job": str(d.get("job", "")),
		"share": (Figure.number_for(person, "share") % 1000) / 999.0, "knows": knows,
		"hour": float(Rules.get_value("base:time_of_day", 12.0))}
	if who.has_method("traits"):
		facts["trait"] = who.traits()
	var weather := str(Weather.now().get("state", "clear"))
	var fits: Array = []
	var total := 0
	for l in lines.get(event, []):
		var cond := {}
		var ok := true
		for k in l:
			if k in ["text", "id", "weight", "sound"]:
				continue
			if k == "do":
				ok = ok and (answer in l[k] if l[k] is Array else answer == str(l[k]))
			elif k == "weather":
				ok = ok and l[k] is Array and weather in l[k]
			elif k in ["job", "manner"] and l[k] is Array:
				ok = ok and facts[k] in l[k]
			else:
				cond[k] = l[k]
		if not ok or not Reactions.conditions_met(cond, facts):
			continue
		var w: int = int(l.get("weight", 1)) * (1 + l.size() - (2 if l.has("weight") else 1))
		fits.append([l, w])
		total += w
	if fits.is_empty():
		return ""
	var at := randi() % total
	var l: Dictionary = fits[-1][0]
	for f in fits:
		at -= int(f[1])
		if at < 0:
			l = f[0]
			break
	var text := str(l["text"])
	if text.contains("{other}"):
		var name := "you"
		if other != null and is_instance_valid(other) and int(other.get("person") if other.get("person") != null else 0) > 0:
			name = str(People.describe(int(other.person)).get("first", "you"))
		text = text.replace("{other}", name)
	return text.replace("{first}", str(d.get("first", ""))).left(160)


## Two residents near a player who know each other and meet: one greets the other (host, once a second).
func _look_for_greetings(now: float) -> void:
	if not lines.has("greeting"):
		return
	var ears := _ears()
	var near: Array = []
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.get("person") == null or n.get("party") == null or int(n.person) <= 0 or n.dead or n.scared > 0.0 or n.angry > 0.0 or n.aboard != "" or n.sitting:
			continue
		if _nearest(n, ears) <= float(conf["earshot"]):
			near.append(n)
	var within := float(conf["greet_within"])
	for i in near.size():
		for j in range(i + 1, near.size()):
			var a: Node3D = near[i]
			var b: Node3D = near[j]
			if a.global_position.distance_to(b.global_position) > within or (a.party != "" and a.party == b.party):
				continue
			var key := "%d:%d" % [mini(a.person, b.person), maxi(a.person, b.person)]
			if now - float(_greeted.get(key, -1000.0)) < float(conf["greet_again"]):
				continue
			var knows := People.knows(a.person, b.person)
			if knows == "":
				continue
			_greeted[key] = now           # (once offered: one who is refused by the rate does not try every second)
			offer(a, "greeting", "", b, knows)


## On a guest: a bark the host says its player hears.
@rpc("authority", "call_remote", "reliable")
func heard(path: String, line: String, event: String = "") -> void:
	if path.contains("..") or line.length() > 160 or event.length() > 40:
		return
	var who := main.get_node_or_null(NodePath(path)) if main != null else null
	if who is Node3D and who.is_in_group("npcs"):
		_show(who, line, event)
		Hooks.emit("npc_barked", {"entity": who, "event": "", "line": line})


## The words over the head, on this machine, for "shown_for" seconds, and the move that goes with them (a wave with a greeting).
func _show(who: Node3D, line: String, event: String = "") -> void:
	var figure = who.get("figure")
	if figure != null and is_instance_valid(figure) and figure.get("human") != null:
		figure.human.moves.said(event)
	var label := who.get_node_or_null("Bark") as Label3D
	if label == null:
		label = Label3D.new()
		label.name = "Bark"
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.fixed_size = false
		label.pixel_size = 0.0035
		label.font_size = 40
		label.outline_size = 10
		label.modulate = Color(1, 1, 0.92)
		label.outline_modulate = Color(0, 0, 0, 0.85)
		label.width = 900.0
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		who.add_child(label)
	label.position = Vector3(0, 1.0 + float(conf.get("above", 0.45)), 0)
	label.text = line
	label.set_meta("until", Time.get_ticks_msec() / 1000.0 + float(conf.get("shown_for", 3.2)))
	if not _shown.has(label):
		_shown.append(label)
