extends RefCounted
## Mood and bad days (item 318; docs/people.md; mods/base/people/moods.json).
##
## A person's mood is a base plus the sum of small dated **thoughts** ("heard a shot -8 for two
## minutes, stacks twice"), each weighed by their traits when it is felt: temper makes a bad one
## worse, nerve shrugs it off. The mood shown moves toward that sum, so it does not jump. It is
## kept only while a player is near ("near" metres): out of sight nothing is worked out, and a
## thought that runs out while nobody looks is simply gone at the next look.
##
## Each person has a **break line** (their nerve deepens it, their temper raises it). A mood below
## minus the line, times a tier's "at", is in that tier; at each look ("look_every" seconds) a
## person in a tier breaks with the chance look_every / the tier's "every" (a mean time between
## breaks). The break is picked by weight from the tier's list, by their traits and kind, and run
## by core/npc.gd (_break_step). When it ends they get the "after" thought: the steam let off.
##
## A person comes into the street with a mood already made from their day ("start"): a spread
## drawn from their number, their kind's and manner's "mood", the hour, the rain, and the shots
## fired near where they appear in the last "street_secs" seconds.
##
## Everything here works on the person's own fields (npc.gd: mood, _thoughts, ...); nothing is a
## node. Host only.

const People := preload("res://core/people.gd")
const Figure := preload("res://core/figure.gd")

static var _shots: Array = []          # [where, when]: shots fired lately, for the street's mood ("street")
static var tiers_ignored := false      # tests only (tools/mood.gd --mood-break=deaf): nobody ever breaks, the break
static var nerve_ignored := false      # tests only (--mood-break=nerve): traits weigh nothing, the break


static func conf() -> Dictionary:
	return People.moods


static func now() -> float:
	return Time.get_ticks_msec() / 1000.0


## The mood they bring into the street (setup).
static func start(n: Node, def: Dictionary, at: Vector3) -> float:
	var c := conf()
	var s: Dictionary = c.get("start", {})
	var share := float(Figure.number_for(n.person, "mood") % 1000) / 999.0
	var m: float = n._span(s.get("spread", [-20, 10]), share) + float(def.get("mood", 0.0)) + float(n._manner.get("mood", 0.0))
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var small: Array = s.get("small_hours", [0, 5])
	if small.size() >= 2 and hour >= float(small[0]) and hour < float(small[1]):
		m += float(s.get("small_hours_mood", 0.0))
	if float(n.weather().get("rain", 0.0)) >= float(s.get("rain_from", 0.3)):
		m += float(s.get("rain_mood", 0.0))
	var within := float(s.get("street_within", 0.0))
	var t := now()
	var secs := float(s.get("street_secs", 600.0))
	var count := 0
	for shot in _shots:
		if t - float(shot[1]) <= secs and at.distance_to(shot[0]) <= within:
			count += 1
	m += float(s.get("street_shot", 0.0)) * mini(count, int(s.get("street_most", 4)))
	return m


## A shot fired at `at` (core/npc.gd hear_shot calls this once a shot, through the first hearer).
static func note_shot(at: Vector3) -> void:
	var t := now()
	if not _shots.is_empty() and t - float(_shots[-1][1]) < 0.5 and at.distance_to(_shots[-1][0]) < 5.0:
		return                       # (one shot heard by many is one shot)
	_shots.append([at, t])
	if _shots.size() > 32:
		_shots.pop_front()


## Their break line: how far below nothing their mood must go before a minor break.
static func line(n: Node) -> float:
	var c := conf()
	var ln: float = n._span(c.get("line", [30, 70]), 0.5 if nerve_ignored else n.nerve)
	ln += float(c.get("line_temper", 0.0)) * ((0.0 if nerve_ignored else n.temper) - 0.5) * 2.0
	return maxf(1.0, ln)


## A thought's value for this person: a bad one is made worse by temper and lighter by nerve.
static func weigh(n: Node, value: float, row: Dictionary) -> float:
	if value >= 0.0 or nerve_ignored:
		return value
	var w: Dictionary = conf().get("weigh", {})
	var t := float(row.get("temper", w.get("temper", 0.0)))
	var v := float(row.get("nerve", w.get("nerve", 0.0)))
	return value * maxf(0.0, 1.0 + t * (n.temper - 0.5) * 2.0) * maxf(0.05, 1.0 - v * (n.nerve - 0.5) * 2.0)


## They feel the thought named `what` (a key of "thoughts"). Only while a player is near.
static func feel(n: Node, what: String) -> void:
	if not n.mood_on:
		return
	var row: Variant = conf().get("thoughts", {}).get(what)
	if not row is Dictionary:
		return
	var t := now()
	var stack := int(row.get("stack", 1))
	var same := 0
	var oldest := -1
	for i in n._thoughts.size():
		var th: Array = n._thoughts[i]
		if th[0] == what and float(th[2]) > t:
			same += 1
			if oldest < 0 or float(th[2]) < float(n._thoughts[oldest][2]):
				oldest = i
	var entry := [what, weigh(n, float(row.get("value", 0.0)), row), t + float(row.get("secs", 60.0))]
	if same >= stack and oldest >= 0:
		n._thoughts[oldest] = entry       # (a stack full: the newest replaces the oldest)
	else:
		n._thoughts.append(entry)
	n.felt += 1
	Hooks.emit("npc_thought", {"entity": n, "thought": what, "value": float(entry[1])})


## The sum their mood moves toward: the base and every thought still running.
static func target(n: Node) -> float:
	var t := now()
	var sum: float = n.mood_base
	var i: int = n._thoughts.size() - 1
	while i >= 0:
		if float(n._thoughts[i][2]) <= t:
			n._thoughts.remove_at(i)
		else:
			sum += float(n._thoughts[i][1])
		i -= 1
	return sum


## The tier their mood is in now ("" for none).
static func tier_of(n: Node) -> Dictionary:
	var ln := line(n)
	var found: Dictionary = {}
	for tier in conf().get("tiers", []):
		if tier is Dictionary and n.mood <= -ln * float(tier.get("at", 1.0)):
			if found.is_empty() or float(tier.get("at", 1.0)) > float(found.get("at", 1.0)):
				found = tier
	return found


## One look (every "look_every" seconds, host): are they near a player; the ongoing thoughts (the
## rain, the small hours); the mood moved toward its sum; and perhaps a break. Returns the break
## row to start, or {}.
static func look(n: Node, every: float) -> Dictionary:
	if n.get("robot") is Dictionary and not (n.robot as Dictionary).is_empty():
		n.mood_on = false
		return {}                    # (a robot keeps no mood: its bad day is a malfunction, core/robot.gd)
	var c := conf()
	var near := float(c.get("near", 60.0))
	var on := false
	var scene := n.get_tree().current_scene
	var players: Node = scene.get("players") if scene != null else null
	if players != null:
		for p in players.get_children():
			if p is Node3D and (p as Node3D).global_position.distance_squared_to(n.global_position) <= near * near:
				on = true
				break
	if on and not n.mood_on:
		n.mood_on = true
	elif not on:
		n.mood_on = false
		return {}
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var s: Dictionary = c.get("start", {})
	var small: Array = s.get("small_hours", [0, 5])
	if small.size() >= 2 and hour >= float(small[0]) and hour < float(small[1]):
		_ongoing(n, "small_hours")
	if float(n.weather().get("rain", 0.0)) >= float(s.get("rain_from", 0.3)) and not n.umbrella and n.cover == null:
		_ongoing(n, "rain")
	var goal := target(n)
	var step := float(c.get("follow", 3.0)) * every
	n.mood = move_toward(n.mood, goal, step)
	if n.breaking != "" or tiers_ignored or n.scared > 0.0 or n.angry > 0.0 or n.knocked > 0.0:
		return {}
	var tier := tier_of(n)
	if tier.is_empty():
		return {}
	if randf() >= every / maxf(0.01, float(tier.get("every", 60.0))):
		return {}
	var row := pick(n, str(tier.get("name", "")))
	if not row.is_empty():
		row = row.duplicate()
		row["tier"] = str(tier.get("name", ""))
	return row


## An ongoing thought (the rain): felt again only when the last one is nearly run out.
static func _ongoing(n: Node, what: String) -> void:
	var t := now()
	for th in n._thoughts:
		if th[0] == what and float(th[2]) - t > 2.0:
			return
	feel(n, what)


## A break from the tier's list, by weight: each row's "weight", plus "temper" times their temper
## and "nerve" times (1 - nerve); a row may keep to "kinds" or leave out "not_kinds" (kind ids),
## and ask "fighter": true. {} when none fits.
static func pick(n: Node, tier: String) -> Dictionary:
	var list: Variant = conf().get("breaks", {}).get(tier, [])
	if not list is Array:
		return {}
	var rows: Array = []
	var weights: Array = []
	var total := 0.0
	for row in list:
		if not row is Dictionary:
			continue
		if row.has("kinds") and not (row["kinds"] as Array).has(n.def_id):
			continue
		if row.has("not_kinds") and (row["not_kinds"] as Array).has(n.def_id):
			continue
		if bool(row.get("fighter", false)) and not n.fighter:
			continue
		var w: float = float(row.get("weight", 1.0)) + float(row.get("temper", 0.0)) * n.temper + float(row.get("nerve", 0.0)) * (1.0 - n.nerve)
		if w <= 0.0:
			continue
		rows.append(row)
		weights.append(w)
		total += w
	if rows.is_empty():
		return {}
	var r := randf() * total
	for i in rows.size():
		r -= float(weights[i])
		if r <= 0.0:
			return rows[i]
	return rows[-1]


# --- Kept thoughts (docs/people.md section 13 part C, item 456) ---
# A thought marked "keep_hours" in moods.json outlasts the body: mods/base/scripts/people.gd writes it
# into the person's cast record as {id, value, until_hour} (the game's own hours: day x 24 + the hour),
# at most "kept"."most" of them, and reads them back when the person is put out again. Pruned only
# when read: nothing is ticked, on or off screen. Their sum, held to +/- "kept"."limit", moves the nerve
# and temper a reaction is looked up with by at most "kept"."nerve" and "kept"."temper" (core/npc.gd
# felt_nerve, felt_temper): a bad lot makes them jumpier and shorter.
static var kept_break := ""            # tests only (tools/kept.gd): "unbounded" (no cap, no limit), "forget" (never kept)


## The game's own hour count: days since the world began times 24, plus the hour (host and guest alike).
static func game_hour() -> float:
	return float(Net.shared.get("day", 0)) * 24.0 + float(Rules.get_value("base:time_of_day", 13.0))


static func kept_conf() -> Dictionary:
	return conf().get("kept", {}) if conf().get("kept") is Dictionary else {}


## How many hours the thought `what` is kept for (0: not kept).
static func keep_hours(what: String) -> float:
	var row: Variant = conf().get("thoughts", {}).get(what)
	return float(row.get("keep_hours", 0.0)) if row is Dictionary else 0.0


## The thoughts in `list` that have run out by `hour` are taken out (the read's prune). Returns `list`.
static func prune(list: Array, hour: float) -> Array:
	var i := list.size() - 1
	while i >= 0:
		if not list[i] is Dictionary or float(list[i].get("until_hour", 0.0)) <= hour:
			list.remove_at(i)
		i -= 1
	return list


## `what` (felt as `value`) into the kept `list` at `hour`, if moods.json marks it kept. The same
## thought again is one thought: the worse value, the later end. Past "most", the one that would end
## first goes. Returns whether it was kept.
static func keep(list: Array, what: String, value: float, hour: float) -> bool:
	var hours := keep_hours(what)
	if hours <= 0.0 or kept_break == "forget":
		return false
	prune(list, hour)
	for th in list:
		if str(th["id"]) == what:
			if absf(value) >= absf(float(th["value"])):
				th["value"] = value
			th["until_hour"] = maxf(float(th["until_hour"]), hour + hours)
			return true
	list.append({"id": what, "value": value, "until_hour": hour + hours})
	var most := int(kept_conf().get("most", 4))
	while list.size() > most and kept_break != "unbounded":
		var first := 0
		for i in list.size():
			if float(list[i]["until_hour"]) < float(list[first]["until_hour"]):
				first = i
		list.remove_at(first)
	return true


## What the kept thoughts in `list` do to nerve and temper at `hour`: Vector2(nerve's, temper's), each
## within +/- "kept"."nerve" / "temper". Prunes `list` (a read).
static func kept_offset(list: Array, hour: float) -> Vector2:
	prune(list, hour)
	var c := kept_conf()
	var limit := maxf(1.0, float(c.get("limit", 50.0)))
	var sum := 0.0
	for th in list:
		sum += float(th["value"])
	var f := sum / limit if kept_break == "unbounded" else clampf(sum / limit, -1.0, 1.0)
	return Vector2(float(c.get("nerve", 0.0)) * f, -float(c.get("temper", 0.0)) * f)


## What this person thinks of the player `peer` is moved by the deed `what` (a key of "regard":
## hurt, knocked_down, bumped). Kept on the person while they live (host).
static func regard_by(n: Node, peer: int, what: String) -> void:
	var by_deed: Dictionary = conf().get("regard", {})
	if peer == 0 or not by_deed.has(what):
		return
	n.regard[peer] = float(n.regard.get(peer, 0.0)) + float(by_deed[what])


## An officer the force has stood down keeps after the player `peer` (core/npc.gd calm): one of
## the kinds in "rogue"."kinds", with temper of "temper_from" or more, whose regard for that player
## is at "regard_below" or lower. The same rule as any person's, not police code.
static var rogue_ignored := false      # tests only (tools/mood.gd --mood-break=loyal): nobody goes rogue, the break
static func goes_rogue(n: Node, peer: int) -> bool:
	var r: Dictionary = conf().get("rogue", {})
	if r.is_empty() or rogue_ignored or n.dead or n.legless:
		return false
	if not (r.get("kinds", []) as Array).has(n.def_id):
		return false
	return n.temper >= float(r.get("temper_from", 2.0)) and float(n.regard.get(peer, 0.0)) <= float(r.get("regard_below", -INF))
