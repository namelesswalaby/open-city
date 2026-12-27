extends Node
## People who are somebody, in a game. (An ordinary script mod; core/people.gd says how a
## person is worked out from their number.)
##
## The host does four things here, and any machine asks it one question.
##
## WHO IS ON WHICH STREET. The script that fills the pavements (ambient.gd) asks this one
## who to put on each: who_for(cell) gives a resident who belongs there, first somebody
## whose home, day's or evening's place the block is at this hour, then anybody of the block, then a
## neighbour. Nobody is on the street twice, and the dead are not on it at all.
##
## THE CAST. Most people are worked out when they are needed and forgotten when they are
## out of sight. The ones something happened to are kept: `cast` is who -> a record of
## their deeds (each with who did it and which players were there to see it), what they
## have lost, whether they are dead, and what they hold against whom. It is plain numbers,
## words and lists, so it can be written to a file (to_data, from_data) when the game has
## saves. Only so many are kept ("cast_most"); the ones with nothing held against anybody
## are forgotten first, the dead and the wronged last.
##
## COMING BACK. Somebody with a grudge is put back on their own street when a player
## comes near it again (due(), which ambient.gd asks first), with what they lost still
## lost. When they see the player they hold it against, the bold go for them and the rest
## run. Somebody who lost a leg stays at home.
##
## STRANGERS MOVE IN. A dead resident's place stands empty while the player who killed
## them is wanted and while any player is near. After that somebody new has it: a new
## number, so a new name and face, and no memory of anything.
##
## THE CARD. ask_about(path) from any machine: the host answers told(path, card) with the
## person's name, what they do, and the deeds that player was there to see, newest first.
## Their character is never in it. Their medical history is (item 434: wounds, scars, parts lost,
## times downed; core/body_health.gd, kept in the cast record as "history" and put back with them),
## as "medical" lines. core/person_card.gd follows the crosshair or stays on a locked person.
##
## The words are data: mods/base/people/deeds.json.
## Events (host): person_remembered {who}, person_moved_in {who, cell, slot, after}.

const People := preload("res://core/people.gd")
const Clothes := preload("res://core/clothes.gd")
const Weather := preload("res://core/weather.gd")
const BodyHealth := preload("res://core/body_health.gd")
const Mood := preload("res://core/mood.gd")
const StreetErrand := preload("res://core/street_errand.gd")
const Notice := preload("res://core/notice.gd")

const SEEN_WITHIN := 45.0        # a player this near, with nothing in between, saw what happened
const WITNESS_WITHIN := 25.0     # somebody this near a crime, with a clear sight of who did it, saw it
const WITNESSES_MOST := 4
const KNOWS_WITHIN := 14.0       # somebody with a grudge knows the player again from this far
const KNOWS_AGAIN_AFTER := 30.0  # seconds before the same person reacts to the same player again
var knew_trim_over := 64         # _knew is looked through for old reactions once it holds more than this (tools/soak.gd's --soak-break=knew: never)
const SAME_DEED_AFTER := 10.0   # the same deed by the same player within this long is one deed
const AWAY := 160.0              # no player this near a block: nobody is watching it
var break_card := OS.get_cmdline_user_args().has("--card-break=doing")      # made fault (item 608): the card says only Walking or Standing, as before
var mind_off := OS.get_cmdline_user_args().has("--card-break=mind")      # made fault (item 657): the card says nothing of how they feel or who they are
const DEFAULT_WORDS := {
	"deeds": {}, "parts": {}, "grudge": {"hurt": 1.0, "run_down": 1.0, "lost": 3.0, "put_out": 1.0},
	"you": "you", "other": "another player", "something": "something", "dead": "Dead.",
	"cast_most": 300, "deeds_kept": 12, "card_lines": 5,
}

var words: Dictionary = DEFAULT_WORDS.duplicate(true)
var gens: Dictionary = {}        # place key -> how many people have had that place before the one who has it now
var cast: Dictionary = {}        # who -> {who, name, deeds: [{what, by, at, seen, part, crime}], lost, dead, housebound, grudge: {peer: amount}, last, history, thoughts: [{id, value, until_hour}] (kept thoughts, item 456)}
var empty: Dictionary = {}       # place key -> {who, by, since}: a dead resident's place, waiting for a stranger
var out: Dictionary = {}         # who -> their body, while they are on the street
var haunts: Dictionary = {}      # cell -> the residents whose home or day's place it is
var stats := {"people": 0, "census_ms": 0.0, "named": 0, "anonymous": 0, "returned": 0, "moved_in": 0, "knew_again": 0, "forgotten": 0, "asked": 0}
var now := 0.0                   # seconds of this game, on the host
var answers: Dictionary = {}     # on every machine: the cards the host has sent it, by the person's path (the newest few)
var _ready_for: Node = null      # the city the census was taken for
var _tick := 0.0
var _knew: Dictionary = {}       # "who:peer" -> when they last reacted to that player
var _notice_in := 0.0            # seconds to the next look for players noticed (core/notice.gd, item 780)


func _ready() -> void:
	for file in Mods.data("people").values():
		if file.has("deeds"):
			for key in file:
				if words.get(key) is Dictionary and file[key] is Dictionary:
					words[key].merge(file[key], true)
				elif key != "about":
					words[key] = file[key]
	Hooks.on("npc_hurt", func(i): _did(i.get("entity"), "hurt", int(i.get("by", 0)), _bw(i)))
	Hooks.on("npc_knocked", func(i): _did(i.get("entity"), "run_down", int(i.get("by", 0))))
	Hooks.on("limb_severed", func(i): _did(i.get("entity"), "lost", int(i.get("by", 0)), _bw(i).merged({"part": str(i.get("part", ""))})))
	Hooks.on("npc_killed", _killed)
	Hooks.on("npc_scared", func(i): _did(i.get("entity"), "ran", 0))
	Hooks.on("npc_angry", func(i): _did(i.get("entity"), "drew" if str(i.get("why", "")) == "shots" else "went_for", int(i.get("at", 0)), _bw(i)))
	Hooks.on("npc_struck", _struck)
	Hooks.on("npc_fired", func(i): _did(i.get("entity"), "shot_at", int(i.get("at", 0)), _bw(i)))
	Hooks.on("driver_put_out", func(i): _did(i.get("driver"), "put_out", int(i.get("by", 0))))
	Hooks.on("crime_committed", _crime_seen)
	Hooks.on("npc_thought", func(i): _thought(i.get("entity"), str(i.get("thought", "")), float(i.get("value", 0.0))))


## The census, taken once a game when the city is there: who haunts which block.
func _census() -> bool:
	var main := get_tree().current_scene
	if main == null or main.get("city") == null or main.city.cells.is_empty():
		return false
	if is_same(_ready_for, main.city):
		return true
	var began := Time.get_ticks_usec()
	_ready_for = main.city
	People.learn_map(main.city.cells, main.city.get("districts"))
	haunts = {}
	var all: Array = People.everyone(gens)
	for who in all:
		_haunt(who)
	stats["people"] = all.size()
	stats["census_ms"] = (Time.get_ticks_usec() - began) / 1000.0
	return true


func _haunt(who: int, leave: bool = false) -> void:
	var d := People.describe(who)
	var cells: Array = [d["home"]]
	for c in [d["work"], d["evening_at"]]:      # (the evening's place too: the pub's people are found at the pub)
		if c != null and not cells.has(c):
			cells.append(c)
	for cell in cells:
		if not haunts.has(cell):
			haunts[cell] = []
		if leave:
			haunts[cell].erase(who)
		else:
			haunts[cell].append(who)


func _hour() -> float:
	return float(Rules.get_value("base:time_of_day", 13.0))


func alive(who: int) -> bool:
	return not (cast.has(who) and bool(cast[who]["dead"]))


## For the script that fills the streets: a resident to put on a pavement of `cell`, or 0
## when there is nobody to be had (the walker is then a stranger passing through, as
## everybody was before).
func who_for(cell: Vector2i) -> int:
	if not _census():
		return 0
	var hour := _hour()
	var here: Array = []
	var theirs: Array = []
	for who in haunts.get(cell, []):
		if out.has(who) or not alive(who) or (cast.has(who) and bool(cast[who]["housebound"])):
			continue
		theirs.append(who)
		if People.place(who, hour) == cell:
			here.append(who)
	if not here.is_empty():
		return here.pick_random()
	if not theirs.is_empty():
		return theirs.pick_random()
	var near: Array = []
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for who in haunts.get(cell + Vector2i(dx, dz), []):
				if not out.has(who) and alive(who) and not (cast.has(who) and bool(cast[who]["housebound"])):
					near.append(who)
	return near.pick_random() if not near.is_empty() else 0


## For the script that fills the streets (docs/people.md Job 3): up to `want_more` residents to walk
## out with `leader`, found among the people of `cell` and the blocks round it, not out already, alive
## and not housebound, each one the leader knows (People.knows): the household first, then the rest.
## Empty when nobody is to be had: the party is not made.
func party_for(leader: int, cell: Vector2i, want_more: int) -> Array:
	if leader <= 0 or want_more <= 0 or not _census():
		return []
	var home: Array = []
	var known: Array = []
	for dx in [0, -1, 1]:
		for dz in [0, -1, 1]:
			for who in haunts.get(cell + Vector2i(dx, dz), []):
				if who == leader or out.has(who) or home.has(who) or known.has(who) or not alive(who) or (cast.has(who) and bool(cast[who]["housebound"])):
					continue
				var k := People.knows(leader, who)
				if k == "household":
					home.append(who)
				elif k != "":
					known.append(who)
	home.shuffle()
	known.shuffle()
	return (home + known).slice(0, want_more)


## For the script that fills the streets: the people with something against a player who
## are not on the street, each [who, the block they are in at this hour].
func due() -> Array:
	var found: Array = []
	if not _census():
		return found
	var hour := _hour()
	for who in cast:
		var r: Dictionary = cast[who]
		if r["dead"] or r["housebound"] or r["grudge"].is_empty() or out.has(who):
			continue
		var cell: Variant = People.place(who, hour)
		if cell != null and int(People.parts(who)["gen"]) == int(gens.get(_key_of(who), 0)):
			found.append([who, cell])
	return found


## What to add to somebody's spawn data so that they are who they are: their number, whatever
## they have lost, and (given where they are put) what they wear there at this hour in this weather.
func spawn_data(who: int, at: Vector3 = Vector3.INF) -> Dictionary:
	var data := {"pick": who}
	if at.is_finite():
		data.merge(clothes_for(who, at))
	if cast.has(who) and str(cast[who]["lost"]) != "":
		data["lost"] = str(cast[who]["lost"])
	if cast.has(who) and cast[who].get("history") is Dictionary:
		data["history"] = cast[who]["history"].duplicate(true)
	if cast.has(who) and cast[who].get("thoughts") is Array:       # (their kept thoughts, read and so pruned: item 456)
		var push := Mood.kept_offset(cast[who]["thoughts"], Mood.game_hour())
		if push != Vector2.ZERO:
			data["kept"] = [push.x, push.y]
	if who > 0:
		var d := People.describe(who)          # (a settled district's people: its nerve and temper, item 279)
		for quality in ["nerve", "temper"]:
			if d.has(quality):
				data[quality] = float(d[quality])
	var manner := People.manner(who, _hour())        # (the drunk, late on: step T6; in the spawn data, so every machine knows)
	if manner != "":
		data["manner"] = manner
	return data


## What `who` wears put on the street at `at`, now (core/clothes.gd; item 166): {"colors", "pieces"}
## for the spawn data, worked out on the host and carried to every guest with it. Their job is
## People's; the district is the city's, the place the kind of block under them. For a stranger
## (no resident) `who` is the number core/npc.gd would give them from where they stand.
func clothes_for(who: int, at: Vector3) -> Dictionary:
	if Clothes.left_out:
		return {}
	var main := get_tree().current_scene
	var city: Node = main.get("city") if main != null else null
	if city == null:
		return {}
	var cell: Vector2i = city.cell_of(at)
	var district := str(city.districts.at(at)) if city.get("districts") != null else ""
	var place := str((city.cells.get(cell, {}) as Dictionary).get("block_id", ""))
	var job: Dictionary = {}
	if who > 0:
		var d := People.describe(who)
		if str(d.get("job", "")) != "":
			job = {"name": d["job"], "hours": d["hours"]}
	var worn := Clothes.dress(who, district, place, _hour(), float(Weather.now().get("rain", 0.0)), job)
	var out := {}
	if not (worn["colors"] as Dictionary).is_empty():
		out["colors"] = worn["colors"]
	if not (worn["pieces"] as Dictionary).is_empty():
		out["pieces"] = worn["pieces"]
	return out


## ambient.gd says who it has just put on the street.
func went_out(who: int, body: Node) -> void:
	if who <= 0 or body == null:
		stats["anonymous"] += 1
		return
	out[who] = body
	stats["named"] += 1
	if cast.has(who) and not cast[who]["grudge"].is_empty():
		stats["returned"] += 1


func _key_of(who: int) -> int:
	var p := People.parts(who)
	return People.place_key(p["cell"], int(p["slot"])) if not p.is_empty() else -1


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or not main.get("in_game"):
		return
	# The census is taken as the game begins, on every machine, not at the first thing that
	# needs it: it takes some 45 ms, and the two-copy test caught that as a stopped frame in
	# the middle of a driver being thrown out of a car.
	_census()
	if not multiplayer.is_server():
		return
	now += delta
	_notice_in -= delta
	if _notice_in <= 0.0:
		_notice_in = float(Notice.conf().get("every", 0.2))
		Notice.step(self, main)
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 0.5
	# Who is still on the street; and what the remembered ones among them have lost by now.
	for who in out.keys():
		var body: Variant = out[who]         # (not typed: somebody who has gone is a freed object, which a typed variable will not take)
		if not is_instance_valid(body) or body.is_queued_for_deletion():
			out.erase(who)
			Notice.went_away(cast.get(who))
		elif cast.has(who):
			cast[who]["lost"] = str(body.lost)
			cast[who]["housebound"] = bool(body.legless)
			_keep_history(cast[who], body)
	_know_again(main)
	_move_in(main)


## Somebody with a grudge sees the player it is against: the bold go for them, the rest run.
func _know_again(main: Node) -> void:
	# A reaction older than KNOWS_AGAIN_AFTER holds nobody back, so it is let go: kept, one for
	# every person and player that ever met, the list only grew (tools/soak.gd, pool P12).
	if _knew.size() > knew_trim_over:
		for key in _knew.keys():
			if now - float(_knew[key]) >= KNOWS_AGAIN_AFTER:
				_knew.erase(key)
	for who in out:
		if not cast.has(who) or cast[who]["grudge"].is_empty():
			continue
		var body: Variant = out[who]
		if not is_instance_valid(body) or body.dead or body.legless or body.knocked > 0.0 or body.angry > 0.0 or body.scared > 0.0 or body.freeze:
			continue
		for peer in cast[who]["grudge"]:
			var player: Node3D = main.players.get_node_or_null(str(peer))
			if player == null or body.global_position.distance_to(player.global_position) > KNOWS_WITHIN:
				continue
			var key := "%d:%d" % [who, peer]
			if now - float(_knew.get(key, -INF)) < KNOWS_AGAIN_AFTER or not _sees(player, body):
				continue
			_knew[key] = now
			stats["knew_again"] += 1
			if body.fighter and bool(Rules.get_value("base:fight_back", true)):
				_note(who, body, "knew_fought", int(peer))
				body.go_after(int(peer), body.anger_time)
				Hooks.emit("person_knew", {"entity": body, "by": int(peer), "do": "fight"})      # (a bark: core/barks.gd, item 617)
			else:
				_note(who, body, "knew_ran", int(peer))
				body.back_off(player.global_position, KNOWS_WITHIN * 2.0)
				body.scared = maxf(body.scared, 8.0)
				Hooks.emit("person_knew", {"entity": body, "by": int(peer), "do": "run"})
			break


## A dead resident's place is taken by a stranger once the player who killed them is no
## longer wanted and no player is near the block.
func _move_in(main: Node) -> void:
	if empty.is_empty():
		return
	var police: Node = Hooks.get_node_or_null("base_police")
	var heat: Dictionary = police.heat if police != null else {}
	for key in empty.keys():
		var e: Dictionary = empty[key]
		var by := int(e["by"])
		var wanted := false
		for peer in heat:
			if (by == 0 or int(peer) == by) and float(heat[peer]) > 0.0:
				wanted = true
		var p := People.parts(int(e["who"]))
		var cell: Vector2i = p["cell"]
		var middle: Vector3 = main.city.origin(cell)
		var watched := false
		for player in main.players.get_children():
			if (player.global_position - middle).length() < AWAY:
				watched = true
		if wanted or watched:
			continue
		empty.erase(key)
		gens[key] = int(gens.get(key, 0)) + 1
		var stranger := People.number(cell, int(p["slot"]), int(gens[key]))
		_haunt(int(e["who"]), true)
		_haunt(stranger)
		stats["moved_in"] += 1
		Hooks.emit("person_moved_in", {"who": stranger, "cell": cell, "slot": int(p["slot"]), "after": int(e["who"])})


# --- remembering ---

## The number of a person's body, 0 for anything that has none.
## The person who did it, when a person did (docs/people.md Job 2: a hook's "by_who", or the
## body it names as "who"), as a deed's extra: {} when it was a player or nothing.
func _bw(i: Dictionary) -> Dictionary:
	var n := int(i.get("by_who", 0))
	if n <= 0 and i.get("who") is Node3D:
		n = _who_is(i["who"])
	return {"by_who": n} if n > 0 else {}


func _who_is(body: Variant) -> int:
	if body == null or not is_instance_valid(body) or not body is Node or not body.is_in_group("npcs"):
		return 0
	return int(body.get("person")) if body.get("person") != null else 0


func _did(body: Variant, what: String, by: int, more: Dictionary = {}) -> void:
	if not multiplayer.is_server():
		return
	var who := _who_is(body)
	if who > 0:
		_note(who, body, what, by, more)


## Write a deed into somebody's record (making the record if this is the first).
func _note(who: int, body: Node3D, what: String, by: int, more: Dictionary = {}) -> void:
	var main := get_tree().current_scene
	# (Nobody can be named before the census is taken, and a deed can come before the
	# first pavement is filled: the two-copy test found that, on a street with nobody on it.)
	if main == null or main.get("players") == null or not _census():
		return
	var r := _record(who, body)
	# The same thing by the same player straight away is the same deed (a burst of blows).
	for d in r["deeds"]:
		if d["what"] == what and int(d["by"]) == by and int(d.get("by_who", 0)) == int(more.get("by_who", 0)) and now - float(d["at"]) < SAME_DEED_AFTER and str(d.get("part", "")) == str(more.get("part", "")) and str(d.get("crime", "")) == str(more.get("crime", "")):
			d["at"] = now
			for peer in _seen_by(main, body, by):
				if not d["seen"].has(peer):
					d["seen"].append(peer)
			return
	var deed := {"what": what, "by": by, "at": now, "seen": _seen_by(main, body, by)}
	deed.merge(more)
	r["deeds"].append(deed)
	while r["deeds"].size() > int(words["deeds_kept"]):
		r["deeds"].pop_front()
	r["last"] = now
	r["lost"] = str(body.lost)
	r["housebound"] = bool(body.legless)
	_keep_history(r, body)
	if by > 0 and words["grudge"].has(what):
		r["grudge"][by] = float(r["grudge"].get(by, 0.0)) + float(words["grudge"][what])
	_forget_some(who)


## Their cast record, made if this is the first thing kept of them.
func _record(who: int, body: Node3D) -> Dictionary:
	var r: Dictionary = cast.get(who, {})
	if r.is_empty():
		var def: Dictionary = Mods.defs.get(str(body.get("def_id")), {}) if body.get("def_id") != null else {}
		r = {"who": who, "name": People.describe(who, str(def.get("job", "")))["name"], "job": str(People.describe(who, str(def.get("job", "")))["job"]),
			"deeds": [], "lost": "", "dead": false, "housebound": false, "grudge": {}, "last": now}
		cast[who] = r
		Hooks.emit("person_remembered", {"who": who})
	return r


## The same for somebody who is not on the street (core/life.gd): theirs, made if they have none.
func record_of(who: int) -> Dictionary:
	if not cast.has(who):
		var d := People.describe(who)
		cast[who] = {"who": who, "name": d["name"], "job": d["job"], "deeds": [], "lost": "", "dead": false, "housebound": false, "grudge": {}, "last": now}
		Hooks.emit("person_remembered", {"who": who})
	return cast[who]


## A thought felt (core/mood.gd feel): one marked "keep_hours" in moods.json goes into their cast
## record's "thoughts" (core/mood.gd keep: at most "kept"."most", pruned as it is read), and its push
## on their nerve and temper is put on the body at once (docs/people.md section 13 part C, item 456).
func _thought(body: Variant, what: String, value: float) -> void:
	if not multiplayer.is_server() or Mood.keep_hours(what) <= 0.0:
		return
	var who := _who_is(body)
	var main := get_tree().current_scene
	if who <= 0 or main == null or main.get("players") == null or not _census():
		return
	var r := _record(who, body)
	if not r.get("thoughts") is Array:
		r["thoughts"] = []
	var hour := Mood.game_hour()
	if Mood.keep(r["thoughts"], what, value, hour):
		body.kept = Mood.kept_offset(r["thoughts"], hour)
		r["last"] = now
		_forget_some(who)


func _struck(info: Dictionary) -> void:
	if int(info.get("hits", 0)) > 0:
		_did(info.get("entity"), "hit", int(info.get("at", 0)), _bw(info))


func _killed(info: Dictionary) -> void:
	var body: Variant = info.get("entity")
	var who := _who_is(body)
	if who <= 0 or not multiplayer.is_server():
		return
	var by := int(info.get("by", 0))
	var more := _bw(info)
	_note(who, body, "killed" if by > 0 or not more.is_empty() else "died", by, more)
	if cast.has(who):        # (not there before the census is taken)
		cast[who]["dead"] = true
	var p := People.parts(who)
	if not p.is_empty() and _census() and int(p["slot"]) < People.residents_of(p["cell"]):
		empty[People.place_key(p["cell"], int(p["slot"]))] = {"who": who, "by": by, "since": now}


## A crime: the people near enough, with a clear sight of who did it, saw it.
func _crime_seen(info: Dictionary) -> void:
	var main := get_tree().current_scene
	var by := int(info.get("by", 0))
	if not multiplayer.is_server() or main == null or by <= 0:
		return
	var player: Node3D = main.players.get_node_or_null(str(by))
	if player == null:
		return
	var near: Array = []
	for body in get_tree().get_nodes_in_group("npcs"):
		if body.dead or body.knocked > 0.0 or _who_is(body) <= 0:
			continue
		var d: float = body.global_position.distance_to(player.global_position)
		if d <= WITNESS_WITHIN:
			near.append([d, body])
	near.sort_custom(func(a, b): return a[0] < b[0])
	var told := 0
	for pair in near:
		if told >= WITNESSES_MOST:
			break
		if _sees(player, pair[1]):
			told += 1
			_note(_who_is(pair[1]), pair[1], "saw", by, {"crime": str(info.get("crime", {}).get("name", ""))})


## The players who were there to see something happen to `body`: whoever did it, and
## everyone near enough with nothing in between.
func _seen_by(main: Node, body: Node3D, by: int) -> Array:
	var seen: Array = []
	for player in main.players.get_children():
		var peer := int(player.peer_id)
		if peer == by or (player.global_position.distance_to(body.global_position) <= SEEN_WITHIN and _sees(player, body)):
			seen.append(peer)
	return seen


## Nothing solid between a player's eyes and somebody's middle?
func _sees(player: Node3D, body: Node3D) -> bool:
	var not_these: Array = [body.get_rid()]
	if player is CollisionObject3D:
		not_these.append(player.get_rid())
	if player.get("vehicle") != null and is_instance_valid(player.vehicle):
		not_these.append(player.vehicle.get_rid())
	var from: Vector3 = player.global_position + Vector3.UP * 0.7
	var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, body.global_position, 0xFFFFFFFF, not_these))
	return hit.is_empty()


## Keep the cast to its size: the ones with nothing held against anybody and nothing lost
## go first (the longest unremarked first), then the wronged; the dead whose place is
## still empty are kept.
## `keep`: the one just written down, never the one forgotten for it (the chaos soak, Iteration 356:
## with everyone else on the street or kept, the newest went at once and _killed read a key that was gone).
func _forget_some(keep: int = -1) -> void:
	var most := int(words["cast_most"])
	if cast.size() <= most:
		return
	var order: Array = cast.keys()
	order.sort_custom(func(a, b):
		var ra := _weight(cast[a])
		var rb := _weight(cast[b])
		return ra < rb or (ra == rb and float(cast[a]["last"]) < float(cast[b]["last"])))
	for who in order:
		if cast.size() <= most:
			break
		if who == keep or out.has(who) or (cast[who]["dead"] and empty.has(_key_of(who))):
			continue
		cast.erase(who)
		stats["forgotten"] += 1


## The body's medical history, into its cast record (item 434; P9: the cast and nothing beside it).
## The same Dictionary, not a copy: the body writes it as things happen (a wound comes after the
## deed that made the record), and the record keeps it once the body has gone.
func _keep_history(r: Dictionary, body: Node) -> void:
	var b: Variant = body.get("body")
	if b is Dictionary and b.get("history") is Dictionary:
		r["history"] = b["history"]


func _weight(r: Dictionary) -> int:
	if r["dead"]:
		return 1                 # (a dead stranger's story is over; a dead resident whose place is empty is kept above)
	if not r["grudge"].is_empty() or str(r["lost"]) != "" or not (r.get("dates", []) as Array).is_empty():
		return 2
	return 0


# --- the card ---

## Any machine asks the host about the person at `path`.
@rpc("any_peer", "call_local", "reliable")
func ask_about(path: NodePath) -> void:
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	var main := get_tree().current_scene
	var body: Node = get_node_or_null(path)
	var player: Node3D = main.players.get_node_or_null(str(peer)) if main != null and main.get("players") != null else null
	if _who_is(body) <= 0 or player == null or player.global_position.distance_to(body.global_position) > 60.0:
		return
	stats["asked"] += 1
	told.rpc_id(peer, path, card_for(body, peer))


## The host's answer. `card`: {name, job, dead, lines, medical}.
@rpc("authority", "call_local", "reliable")
func told(path: NodePath, card: Dictionary) -> void:
	if answers.size() > 16:
		answers.clear()
	answers[str(path)] = card
	Hooks.emit("person_card", {"path": path, "card": card})


## The state the player can see, in words. Ask only for the person being inspected.
func _activity(body: Node, pace: float) -> String:
	if body.dead:
		return ""
	if body.get("downed"):
		return "Down"
	if body.get("limp"):
		return "On the ground"
	if body.get("sitting"):
		return "Sitting"
	if body.get("aboard"):
		return "Riding"
	if body.get("pose") == "talk":
		return "Talking"
	if body.get("pose") == "phone":
		return "On a call"
	var errand: Variant = body.get("errand")
	if errand is Dictionary and not errand.is_empty() and not break_card:      # a street errand in hand: its label (item 608)
		var label := str(StreetErrand.row(str(errand.get("name", ""))).get("label", ""))
		if label != "":
			return label
	if body.get("pose") == "lean":
		return "Leaning"
	if body.get("sheltered") and float(body.get("sheltered")) > 0.0 and pace < 0.25:
		return "Sheltering"
	if pace >= 0.25 and body.has_meta("heading") and not body.get("arrived") and float(body.get("scared")) <= 0.0 and float(body.get("angry")) <= 0.0 and not break_card:
		var way := _on_the_way(body, str(body.get_meta("heading")))      # on their way to a place of their own (item 608)
		if way != "":
			return way
	var doing := "Standing" if pace < 0.25 else ("Running" if pace >= 2.5 else "Walking")
	if body.get("party") and body.has_method("_party_near") and body._party_near() != null:
		doing += " together"
	return doing


## "On the way home", "On the way to work", or to their evening's place by its "going" in
## mods/base/people/evenings.json ("On the way to the pub"); "" when it cannot be said.
func _on_the_way(body: Node, heading: String) -> String:
	match heading:
		"home":
			return "On the way home"
		"work":
			return "On the way to work"
		"evening_at":
			var evening := str(People.describe(_who_is(body)).get("evening", ""))
			for e in People.evenings:
				if str(e.get("name", "")) == evening and str(e.get("going", "")) != "":
					return "On the way to %s" % e["going"]
	return ""


## What `peer` is told about somebody: their name, what they do, how they feel and who they are
## (item 657: "mood", "traits", "company", words of deeds.json's "mind", "" for none), and what
## that player was there to see, newest first.
func card_for(body: Node, peer: int) -> Dictionary:
	var who := _who_is(body)
	_census()
	var def: Dictionary = Mods.defs.get(str(body.get("def_id")), {}) if body.get("def_id") != null else {}
	var d := People.describe(who, str(def.get("job", "")))
	var card := {"who": who, "name": d["name"], "job": d["job"], "dead": bool(body.dead), "lines": []}
	var velocity: Vector3 = body.linear_velocity if body is RigidBody3D else Vector3.ZERO
	var pace := Vector2(velocity.x, velocity.z).length()
	card["speed"] = snappedf(pace, 0.1)
	card["activity"] = _activity(body, pace)
	if body.get("full_health") != null and body.get("health") != null:
		card["health"] = maxi(0, ceili(float(body.health)))
		card["full_health"] = ceili(float(body.full_health))
	var b: Variant = body.get("body")
	card["medical"] = BodyHealth.history_lines(b.get("history") if b is Dictionary else cast.get(who, {}).get("history"))
	var alive := not bool(body.dead) and not mind_off
	card["mood"] = _mood_words(body) if alive else ""
	card["traits"] = _trait_words(body) if alive else ""
	card["company"] = _company_words(body, who) if alive else ""
	if cast.has(who):
		var deeds: Array = cast[who]["deeds"]
		for i in range(deeds.size() - 1, -1, -1):
			if deeds[i]["seen"].has(peer) and card["lines"].size() < int(words["card_lines"]):
				card["lines"].append(line_for(deeds[i], peer))
	return card


## How they are, and the thought weighing most: "On edge · heard gunfire". "" for a robot.
func _mood_words(body: Node) -> String:
	var mind: Dictionary = words.get("mind", {}) if words.get("mind") is Dictionary else {}
	if body.get("mood") == null or (body.get("robot") is Dictionary and not (body.robot as Dictionary).is_empty()):
		return ""
	var says: Dictionary = mind.get("thoughts", {}) if mind.get("thoughts") is Dictionary else {}
	var worst: Array = []          # the bad thought weighing most, else the best good one with words
	var after := false
	var t := Mood.now()
	for th in body.get("_thoughts") if body.get("_thoughts") is Array else []:
		if float(th[2]) <= t:
			continue
		if str(th[0]) == "after":
			after = true
		elif says.has(str(th[0])) and (worst.is_empty() or (float(th[1]) < 0.0 and float(th[1]) < float(worst[1])) or (float(worst[1]) >= 0.0 and float(th[1]) > float(worst[1]))):
			worst = th
	var bands: Array = mind.get("bands", []) if mind.get("bands") is Array else []
	var ratio := float(body.mood) / maxf(1.0, Mood.line(body))
	var feel := ""
	var best_band := true
	for i in bands.size():
		if bands[i] is Dictionary and ratio >= float(bands[i].get("from", -INF)):
			feel = str(bands[i].get("says", ""))
			best_band = i == 0
			break
	var row: Dictionary = says.get(str(worst[0]), {}) if not worst.is_empty() and says.get(str(worst[0])) is Dictionary else {}
	if not worst.is_empty() and float(worst[1]) < 0.0 and str(row.get("feel", "")) != "" and not best_band:
		feel = str(row["feel"])
	if str(body.get("breaking")) != "":
		feel = str(mind.get("breaking", feel))
	elif after:
		feel = str(mind.get("after", feel))
	return _joined([feel, str(row.get("says", ""))])


## Their traits in words: "Hothead · Loyal".
func _trait_words(body: Node) -> String:
	if not body.has_method("traits"):
		return ""
	var named: Dictionary = words.get("mind", {}).get("traits", {}) if words.get("mind") is Dictionary else {}
	var out: Array = []
	for tr in body.traits():
		out.append(str(named.get(str(tr), str(tr).replace("_", " ").capitalize())))
	return _joined(out)


## Who they are with, if anyone: kneeling by somebody, else out with the one beside them.
func _company_words(body: Node, who: int) -> String:
	var mind: Dictionary = words.get("mind", {}) if words.get("mind") is Dictionary else {}
	var helping: Variant = body.get("_helping")
	if helping is Node3D and is_instance_valid(helping):
		var help: Dictionary = mind.get("helping", {})
		var officer := func(n: Node) -> bool: return n.has_meta("police_unit") or str(n.get("def_id")).contains("officer")
		if bool(helping.get("dead")):
			return str(help.get("body", ""))
		if officer.call(body) and officer.call(helping):
			return str(help.get("partner", help.get("other", "")))
		return str(help.get(People.knows(who, int(helping.get("person"))), help.get("other", "")))
	if str(body.get("party")) != "" and body.has_method("_party_near"):
		var mate: Node = body._party_near()
		if mate != null:
			var with: Dictionary = mind.get("company", {})
			return str(with.get(People.knows(who, int(mate.get("person"))), with.get("other", "")))
	return ""


## Words joined by " · ", the empty ones left out (no dangling dot).
static func _joined(parts: Array) -> String:
	return " · ".join(parts.filter(func(p): return str(p) != ""))


## A deed in words, as `peer` reads it.
func line_for(deed: Dictionary, peer: int) -> String:
	var by := int(deed["by"])
	var text := str(words["deeds"].get(deed["what"], str(deed["what"]).capitalize() + "."))
	var whom := str(words["you"]) if by == peer else (str(words["other"]) if by > 0 else str(words["something"]))
	if by == 0 and int(deed.get("by_who", 0)) > 0:
		var named := name_of(int(deed["by_who"]))      # a person did it: by their name (docs/people.md Job 2)
		whom = named if named != "" else str(words.get("someone", whom))
	var part := str(words["parts"].get(str(deed.get("part", "")), str(deed.get("part", "")).replace("_", " ")))
	text = text.replace("{by}", whom).replace("{who}", whom).replace("{part}", part).replace("{crime}", str(deed.get("crime", "")))
	return text.left(1).to_upper() + text.substr(1)


## Somebody's name, worked out on this machine from their number (any machine).
func name_of(who: int) -> String:
	return str(People.describe(who)["name"]) if _census() else ""


## For the tests: a line that must read the same on every machine. The census, and the
## name of everybody on foot here, each worked out on this machine from the number that
## came with them.
func sync_line() -> String:
	if not _census():
		return "no city"
	var on_foot: Array = []
	for body in get_tree().get_nodes_in_group("npcs"):
		on_foot.append("%s=%s" % [body.name, name_of(int(body.get("person")))])
	on_foot.sort()
	return "%d residents of %d blocks, fingerprint %d; on foot here: %s" % [People.everyone().size(), People.home_cells().size(), People.fingerprint(), ", ".join(on_foot)]


# --- for the day the game has saves ---

## Everything this script would have to remember between two sittings, as plain data. `key_of`: a player's
## number -> what stands for them in the file, null for one who is not kept (core/life.gd); none: the number.
func to_data(key_of := Callable()) -> Dictionary:
	var data := {"gens": gens.duplicate(true), "cast": cast.duplicate(true), "empty": empty.duplicate(true), "now": now}
	if key_of.is_valid():
		_swap(data["cast"], data["empty"], key_of)
	return data


## Take it back. JSON turns every whole number into a decimal and every key into words:
## they are put right here. `number_of`: what to_data's `key_of` gave -> the player's number now.
func from_data(data: Dictionary, number_of := Callable()) -> void:
	data = data.duplicate(true)
	if number_of.is_valid():
		_swap(data.get("cast", {}), data.get("empty", {}), number_of)
	gens = {}
	for key in data.get("gens", {}):
		gens[int(key)] = int(data["gens"][key])
	empty = {}
	for key in data.get("empty", {}):
		var e: Dictionary = data["empty"][key]
		empty[int(key)] = {"who": int(e["who"]), "by": int(e["by"]), "since": float(e["since"])}
	cast = {}
	for key in data.get("cast", {}):
		var r: Dictionary = data["cast"][key]
		r["who"] = int(r["who"])
		var grudge: Dictionary = {}
		for peer in r.get("grudge", {}):
			grudge[int(peer)] = float(r["grudge"][peer])
		r["grudge"] = grudge
		for d in r.get("deeds", []):
			d["by"] = int(d["by"])
			if d.has("by_who"):
				d["by_who"] = int(d["by_who"])
			d["seen"] = d["seen"].map(func(p): return int(p))
		for part in ["thoughts", "dates"]:
			for th in r.get(part, []):
				if th.has("by"):
					th["by"] = int(th["by"])
		cast[int(key)] = r
	now = float(data.get("now", 0.0))
	out = {}
	_ready_for = null            # (the census is taken again, with the strangers in their places)


## A player is known by another number from now on (somebody back after leaving: core/life.gd).
func renumber(to: Callable) -> void:
	_swap(cast, empty, to)


## Every player named in the cast and the empty places, as `to` gives them. One it gives null for is not
## kept: what they did goes with them. 0 (nobody) stays 0.
func _swap(people_cast: Dictionary, places: Dictionary, to: Callable) -> void:
	var other := func(n: Variant) -> Variant: return n if str(n) in ["0", "0.0"] else to.call(n)
	for who in people_cast:
		var r: Dictionary = people_cast[who]
		var grudge: Dictionary = {}
		for peer in r.get("grudge", {}):
			if other.call(peer) != null:
				grudge[other.call(peer)] = r["grudge"][peer]
		r["grudge"] = grudge
		for part in ["deeds", "thoughts", "dates"]:
			if r.get(part) is Array:
				r[part] = r[part].filter(func(d): return not d.has("by") or other.call(d["by"]) != null)
				for d in r[part]:
					if d.has("by"):
						d["by"] = other.call(d["by"])
					if d.get("seen") is Array:
						d["seen"] = d["seen"].map(other).filter(func(p): return p != null)
	for key in places:
		var by: Variant = other.call(places[key].get("by", 0))
		places[key]["by"] = by if by != null else 0
