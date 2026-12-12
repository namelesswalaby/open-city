extends Node
## Check: a person's traits (docs/people.md section 13, part A; core/people.gd traits(),
## mods/base/people/traits.json).
##     -- --host --traits                 the host alone
##     -- --host --traits=guest   with   -- --join=127.0.0.1 --traits=guest   beside it
## The host works out the traits of every resident and of 3000 other numbers, each with nerve and
## temper on a grid, and holds: the same answer twice; skittish exactly below the nerve's 'below',
## brave exactly from its 'from', mild and hothead the same by temper; never both of a pair; 0 to 2
## flavour traits, and none, one and two all given; every word of every pair given to somebody.
## Then the `trait` condition: core/reactions.gd (one word, a list, a person without it), and the
## talk script's line weight. Then the people in the street: each body's traits() are its number's.
## With =guest the host sends the guest, by name, the traits of every body it has; the guest works
## out its own for the same bodies and they must be the same (TRAITS guest: PASS on the guest).
## Made faults: --traits-break=pairs (a pair can be drawn twice, so both of it come together),
## --traits-break=local (drawn by this machine's dice: the guest disagrees).
## Ends with TRAITS: PASS or FAIL (TRAITS_GUEST: on =guest).

const People := preload("res://core/people.gd")
const Reactions := preload("res://core/reactions.gd")

var main: Node
var failed := 0
var tag := "TRAITS"
var _host_says: Dictionary = {}
var _told := false


func run(m: Node, mode: String = "") -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--traits-break="):
			People.traits_break = str(a).get_slice("=", 1)
	if mode == "guest":
		Net.no_capture = true
		tag = "TRAITS_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	Rules.set_value("base:time_of_day", 9.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var bodies := await _bodies(10)       # (people in the street: the census has taken in the map)
	_pure()
	_conditions()
	_say(bodies.size() >= 10, "%d people in the street to look at" % bodies.size())
	var same := 0
	var given := {}
	for b in bodies:
		var t: Array = b.traits()
		if t == People.traits(int(b.person), float(b.nerve), float(b.temper)):
			same += 1
		for w in t:
			given[w] = int(given.get(w, 0)) + 1
	_say(same == bodies.size(), "every body's traits are its number's (%d of %d): %s" % [same, bodies.size(), str(given)])
	if mode == "guest":
		var guest_peer := 0
		var waited := 0.0
		while guest_peer == 0 and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
			for p in main.players.get_children():
				if p.get("peer_id") != null and int(p.peer_id) != 1:
					guest_peer = int(p.peer_id)
		_say(guest_peer != 0, "a guest joined (%.0f s)" % waited)
		if guest_peer != 0:
			await _wait(4.0)
			var says := {}
			for b in await _bodies(1):
				says[str(b.name)] = b.traits()
			_hear.rpc_id(guest_peer, says)
			print("TRAITS ok: told the guest the traits of %d bodies" % says.size())
			await _wait(6.0)                  # (the guest's verdict is in its own log; the sweep reads it)
	_end()


## Every resident, and 3000 other numbers, on a grid of nerve and temper.
func _pure() -> void:
	var conf: Dictionary = People.traits_conf
	var pairs: Array = conf.get("pairs", [])
	var nerve: Dictionary = conf.get("nerve", {})
	var temper: Dictionary = conf.get("temper", {})
	_say(pairs.size() >= 3 and not nerve.is_empty() and not temper.is_empty(), "traits.json read: %d pairs, nerve %s, temper %s" % [pairs.size(), str(nerve), str(temper)])
	var numbers: Array = People.everyone()
	_say(numbers.size() > 0, "%d residents, and 3000 other numbers" % numbers.size())
	for i in 3000:
		numbers.append(7 + i * 7919)
	var counts := [0, 0, 0]
	var words := {}
	var twice := 0
	var both := 0
	var wrong_word := 0
	var too_many := 0
	var grid := [0.0, 0.1, 0.279, 0.28, 0.5, 0.719, 0.72, 0.9, 1.0]
	for i in numbers.size():
		var who := int(numbers[i])
		var n: float = grid[i % grid.size()]
		@warning_ignore("integer_division")
		var t_: float = grid[(i / grid.size()) % grid.size()]
		var t: Array = People.traits(who, n, t_)
		if t != People.traits(who, n, t_):
			twice += 1
		var want: Array = []
		for q in [[nerve, n], [temper, t_]]:
			if q[1] < float(q[0].get("below", 0.0)):
				want.append(str(q[0]["low"]))
			elif q[1] >= float(q[0].get("from", 2.0)):
				want.append(str(q[0]["high"]))
		var flavour := t.slice(want.size())
		if t.slice(0, want.size()) != want:
			wrong_word += 1
		if flavour.size() > 2:
			too_many += 1
		else:
			counts[flavour.size()] += 1
		for p in pairs:
			if t.has(str(p[0])) and t.has(str(p[1])):
				both += 1
		for w in t:
			words[w] = true
	_say(twice == 0, "the same answer twice for every one of %d numbers" % numbers.size())
	_say(wrong_word == 0, "the nerve and temper words are their numbers' (%d wrong)" % wrong_word)
	_say(both == 0, "never both of a pair (%d had both)" % both)
	_say(too_many == 0 and counts[0] > 0 and counts[1] > 0 and counts[2] > 0, "0 to 2 flavour traits: none %d, one %d, two %d, more %d" % [counts[0], counts[1], counts[2], too_many])
	var missing: Array = []
	for p in pairs:
		for w in p:
			if not words.has(str(w)):
				missing.append(w)
	for w in [nerve.get("low"), nerve.get("high"), temper.get("low"), temper.get("high")]:
		if not words.has(str(w)):
			missing.append(w)
	_say(missing.is_empty(), "every word given to somebody (missing %s)" % str(missing))


## The `trait` condition: in reactions and barks (core/reactions.gd) and in talk.
func _conditions() -> void:
	var ok := Reactions.conditions_met({"trait": "nosy"}, {"trait": ["brave", "nosy"]}) \
		and not Reactions.conditions_met({"trait": "nosy"}, {"trait": ["brave", "gossip"]}) \
		and Reactions.conditions_met({"trait": ["gossip", "nosy"]}, {"trait": ["nosy"]}) \
		and not Reactions.conditions_met({"trait": "nosy"}, {}) \
		and Reactions.conditions_met({"trait": "nosy"}, {"trait": "nosy"})
	_say(ok, "reactions: a row's trait holds for one who has it, or any of a list, and for nobody else")
	var talk: Node = load("res://mods/base/scripts/talk.gd").new()
	var line := {"text": "x", "trait": "nosy"}
	var has: int = talk._weight(line, "person", "plain", "", "", 12.0, "clear", {}, ["loyal", "nosy"])
	var lacks: int = talk._weight(line, "person", "plain", "", "", 12.0, "clear", {}, ["loyal"])
	var plain: int = talk._weight({"text": "x"}, "person", "plain", "", "", 12.0, "clear", {}, ["nosy"])
	talk.free()
	_say(has > plain and plain > 0 and lacks == 0, "talk: a line with a trait weighs %d for one who has it, %d for one who has not (a plain line %d)" % [has, lacks, plain])


## People in the street with a number, at least `least` of them (waits up to 40 s).
func _bodies(least: int) -> Array:
	var out: Array = []
	var waited := 0.0
	while waited < 40.0:
		out = []
		for e in main.entities.get_children():
			if e.is_in_group("npcs") and e.has_method("traits") and int(e.get("person")) > 0 and not bool(e.get("dead")):
				out.append(e)
		if out.size() >= least:
			break
		await _wait(0.5)
		waited += 0.5
	return out


## The guest: told the host's traits by body, it works out its own for the same bodies.
@rpc("authority", "call_remote", "reliable")
func _hear(says: Dictionary) -> void:
	_host_says = says
	_told = true


func _guest() -> void:
	var waited := 0.0
	while not _told and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	print("TRAITS guest %s: told the host's traits (%.0f s)" % ["ok" if _told else "FAIL", waited])
	var same := 0
	var seen := 0
	var differ: Array = []
	for name_ in _host_says:
		var b: Node = main.entities.get_node_or_null(NodePath(str(name_)))
		if b == null or not b.has_method("traits"):
			continue
		seen += 1
		var mine: Array = b.traits()
		if mine == _host_says[name_]:
			same += 1
		elif differ.size() < 4:
			differ.append("%s host %s guest %s" % [name_, str(_host_says[name_]), str(mine)])
	var ok := _told and seen >= 5 and same == seen
	print("TRAITS guest %s: %d of %d bodies the same as the host's (of %d told) %s" % ["ok" if ok else "FAIL", same, seen, _host_says.size(), str(differ)])
	print("TRAITS guest: %s" % ("PASS" if ok else "FAIL"))
	main.quit_quietly()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("TRAITS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
