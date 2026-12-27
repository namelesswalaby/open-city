extends RefCounted
## Noticing the player (item 780): a person the player sounds a horn at, drives close by, or walks up
## to turns, looks, steps aside and says something (a bark), and keeps it as a thought about that
## player (core/mood.gd keep: docs/people.md section 13 part C) that outlasts the body. Put out again
## while it is still kept, they know that player when they see them, look at them and say so.
## Only where mods/base/people/notice.json "notice"."blocks" says (Oxgate's crossroads strip and
## Gully's for now). The host runs it, from mods/base/scripts/people.gd (step), over the residents it
## has on the street; every number is the data file's. Nothing is ticked out of sight: the kept
## thought is read (and so pruned) only when the person is out again.
## Events (host): person_noticed {entity, event, do, by} (core/barks.gd says the bark).
## Made faults (tools/oxgate_reactions.gd must FAIL on each):
##     --oxgate-reactions-break=drop   the kept notice thoughts are dropped when the body goes
##     --oxgate-reactions-break=by     "by" is written on every kept thought of that name, the old one
##                                     about another player too (the mend of run 2 undone)
##     --oxgate-reactions-break=last   the times of the last reactions are kept over a change of city

const Mood := preload("res://core/mood.gd")
const Life := preload("res://core/life.gd")

const THOUGHTS := ["honked_at", "driven_at", "walked_up"]

static var break_drop := OS.get_cmdline_user_args().has("--oxgate-reactions-break=drop")
static var break_by := OS.get_cmdline_user_args().has("--oxgate-reactions-break=by")
static var break_last := OS.get_cmdline_user_args().has("--oxgate-reactions-break=last")
static var stats := {"honked_at": 0, "driven_at": 0, "walked_up": 0, "noticed_again": 0, "dropped": 0}
static var _conf: Dictionary = {}
static var _place_of: Dictionary = {}    # cell -> whether it is one of the places (for the city it was worked out on)
static var _place_city: Object = null
static var _last: Dictionary = {}        # "who:peer:event" -> people.now when they last reacted to it


static func conf() -> Dictionary:
	if _conf.is_empty():
		_conf = {"blocks": [], "around": 1, "every": 0.2}
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("notice") is Dictionary:
				_conf.merge(file["notice"], true)
	return _conf


## Is `at` on or beside one of the places this works in?
static func in_place(city: Node, at: Vector3) -> bool:
	if city == null:
		return false
	if not is_same(_place_city, city):
		_place_city = city
		_place_of = {}
		if not break_last:
			_last = {}                   # (a person's number in another city is somebody else)
	var cell: Vector2i = city.cell_of(at)
	if _place_of.has(cell):
		return _place_of[cell]
	var c := conf()
	var around := int(c.get("around", 1))
	var yes := false
	for dx in range(-around, around + 1):
		for dz in range(-around, around + 1):
			var id := str((city.cells.get(cell + Vector2i(dx, dz), {}) as Dictionary).get("block_id", ""))
			for prefix in c.get("blocks", []):
				if id != "" and id.begins_with(str(prefix)):
					yes = true
	_place_of[cell] = yes
	return yes


## Host, every "every" seconds: each resident on the street in a place, against each player near.
static func step(people: Node, main: Node) -> void:
	var c := conf()
	if (c.get("blocks", []) as Array).is_empty() or main.get("players") == null:
		return
	var see := float(c.get("see_within", 30.0))
	for who in people.out:
		var body: Variant = people.out[who]
		if not is_instance_valid(body) or body.dead or body.legless or body.knocked > 0.0 or body.angry > 0.0 or body.freeze:
			continue
		if not in_place(main.city, body.global_position) and not (main.get("life") != null and main.life.expects(int(who))):      # (a preset life's people know him anywhere)
			continue
		for player in main.players.get_children():
			var peer := int(str(player.name)) if str(player.name).is_valid_int() else 0
			if peer == 0 or body.global_position.distance_to(player.global_position) > see:
				continue
			_look_at(people, int(who), body, player, peer, c)


static func _look_at(people: Node, who: int, body: Node3D, player: Node3D, peer: int, c: Dictionary) -> void:
	var v: Variant = player.get("vehicle")
	var car: Node3D = v if v != null and is_instance_valid(v) else null
	if car != null and int(car.get("driver_id")) == peer:
		var d := car.global_position.distance_to(body.global_position)
		if bool(car.get("horn")) and d <= float(c.get("honk_within", 18.0)):
			_react(people, who, body, peer, "honked_at", car.global_position, c)
		elif d <= float(c.get("drive_within", 6.0)) and (car as Variant).linear_velocity.length() >= float(c.get("drive_speed", 4.0)):
			var side: Vector3 = body.global_position - car.global_position
			var line: Vector3 = (car as Variant).linear_velocity
			side -= line.normalized() * side.dot(line.normalized())      # (off the car's line, on their side of it)
			_react(people, who, body, peer, "driven_at", car.global_position, c, side)
	elif car == null and body.global_position.distance_to(player.global_position) <= float(c.get("walk_within", 3.0)):
		_react(people, who, body, peer, "walked_up", player.global_position, c)
	# Somebody out again with a thought still kept about this player knows them (once this life).
	var seen: Dictionary = body.get_meta("noticed", {})
	if not seen.has(peer) and body.global_position.distance_to(player.global_position) <= float(c.get("again_within", 14.0)):
		var about := remembered(people, who, peer)
		if about != "":
			seen[peer] = true
			body.set_meta("noticed", seen)
			stats["noticed_again"] += 1
			_turn(body, player.global_position, float(c.get("look_secs", 3.0)))
			Hooks.emit("person_noticed", {"entity": body, "event": "noticed_again", "do": about, "by": peer})


## What `who` still keeps about player `peer` (the thought's name), "" for nothing. A read: prunes.
static func remembered(people: Node, who: int, peer: int) -> String:
	var word := Life.remembered(people, who, peer)      # (his word kept or broken comes before a horn: core/life.gd)
	if word != "":
		return word
	var r: Dictionary = people.cast.get(who, {})
	if not r.get("thoughts") is Array:
		return ""
	Mood.prune(r["thoughts"], Mood.game_hour())
	for th in r["thoughts"]:
		if THOUGHTS.has(str(th.get("id", ""))) and int(th.get("by", 0)) == peer:
			return str(th["id"])
	return ""


static func _react(people: Node, who: int, body: Node3D, peer: int, event: String, from: Vector3, c: Dictionary, side: Vector3 = Vector3.ZERO) -> void:
	var key := "%d:%d:%s" % [who, peer, event]
	if float(people.now) - float(_last.get(key, -INF)) < float(c.get("again_after", 20.0)):
		return
	_last[key] = float(people.now)
	if _last.size() > 256:          # (old ones hold nobody back: let them go)
		for k in _last.keys():
			if float(people.now) - float(_last[k]) >= float(c.get("again_after", 20.0)):
				_last.erase(k)
	if event == "driven_at" and side.length() > 0.01:
		body.step_aside(side, float(c.get("aside_secs", 1.2)))
	else:
		_turn(body, from, float(c.get("look_secs", 3.0)))
	stats[event] += 1
	body.mood_on = true              # (a player is within "see_within", well inside the mood's "near")
	# The same thought about another player is set aside while this one is kept (core/mood.gd keep
	# makes one thought of a name), so it is neither merged with this one nor said to be about them.
	var r: Dictionary = people.cast.get(who, {})
	var others: Array = []
	var had: Array = []
	if r.get("thoughts") is Array and not break_by:
		var list: Array = r["thoughts"]
		for i in range(list.size() - 1, -1, -1):
			if str(list[i].get("id", "")) == event and list[i].has("by") and int(list[i]["by"]) != peer:
				others.append(list[i])
				list.remove_at(i)
		had = list.duplicate()           # (the same dictionaries: what is new after the feel is this one)
	Mood.feel(body, event)           # (kept by people.gd _thought, with its hours from moods.json)
	r = people.cast.get(who, {})
	if r.get("thoughts") is Array:
		var list: Array = r["thoughts"]
		for th in list:
			if str(th.get("id", "")) == event and (break_by or not th.has("by") or not had.any(func(o): return is_same(o, th))):
				th["by"] = peer            # (the one just kept: about this player)
		for th in others:
			list.append(th)              # (put back as they were; past "most" the one ending first goes)
		var most := int(Mood.kept_conf().get("most", 4))
		while list.size() > most:
			var first := 0
			for i in list.size():
				if float(list[i]["until_hour"]) < float(list[first]["until_hour"]):
					first = i
			list.remove_at(first)
		if not others.is_empty():
			body.kept = Mood.kept_offset(list, Mood.game_hour())    # (their push, with the ones put back)
	var seen: Dictionary = body.get_meta("noticed", {})
	seen[peer] = true                # (met in this life: not "again")
	body.set_meta("noticed", seen)
	Hooks.emit("person_noticed", {"entity": body, "event": event, "do": "", "by": peer})


## They stop and face `at` for `secs` (the stance of one watching: core/npc.gd), unless busier.
static func _turn(body: Node3D, at: Vector3, secs: float) -> void:
	if body.scared > 0.0 or body.angry > 0.0 or body.sitting or body.aboard != "":
		return
	body.watching = maxf(body.watching, secs)
	body._watch_at = at


## people.gd, as a body leaves the street: the made fault drops what it kept of the player.
static func went_away(record: Variant) -> void:
	if not break_drop or not record is Dictionary or not record.get("thoughts") is Array:
		return
	var list: Array = record["thoughts"]
	for i in range(list.size() - 1, -1, -1):
		if THOUGHTS.has(str(list[i].get("id", ""))):
			list.remove_at(i)
			stats["dropped"] += 1
