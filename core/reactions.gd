extends RefCounted
## How people answer what happens near them: the reactions table (docs/people.md section 4, Job 1;
## mods/base/people/reactions.json). Static: nothing is made of this script.
##     const Reactions := preload("res://core/reactions.gd")
##     Reactions.event("aimed_at", kind_table)          the event's keys and answers (a kind's own over the base's)
##     Reactions.answer("aimed_at", facts, kind_table)  the first answer whose conditions `facts` meets, or {}
##     Reactions.conditions_met(row, facts)             whether `facts` meets every condition `row` gives
## `facts` holds what is known of the one answering: nerve, temper, fighter, armed, manner, job, share
## (their own fixed number, 0..1), sitting, aboard, hour, knows (how they know the one it happened to:
## household, neighbour, workmate, party; "any" in a row is any of them), trait (their traits, a list:
## core/people.gd traits(); a row's "trait" holds when they have it, or any of a list). A key `facts` lacks fails a condition on it.
## Made faults: --aimed-break=first (the first answer always wins) and --aimed-break=blind (nobody is
## told an aim: core/npc.gd), for tools/aimed.gd; --friend-break=blind (nobody is told a friend was hurt), for
## tools/friend_hurt.gd; --body-break=blind (nobody finds a body) and --body-break=once (a body is looked at once, as
## before item 605: found or not, never again), for tools/body_found.gd.

const People := preload("res://core/people.gd")

static var break_first := OS.get_cmdline_user_args().has("--aimed-break=first")
static var break_blind := OS.get_cmdline_user_args().has("--aimed-break=blind")
static var break_friend := OS.get_cmdline_user_args().has("--friend-break=blind")     # nobody is told a friend was hurt (core/npc.gd; tools/friend_hurt.gd)
static var break_maimed := OS.get_cmdline_user_args().has("--maimed-break=blind")     # nobody sees a partner maimed (core/npc.gd; tools/cops_panic.gd)
static var break_body := OS.get_cmdline_user_args().has("--body-break=blind")         # nobody finds a body (core/npc.gd; tools/body_found.gd)
static var break_body_once := OS.get_cmdline_user_args().has("--body-break=once")     # a body is looked at once, nobody near or not (item 605)

static func event(name: String, kind_table: Dictionary = {}) -> Dictionary:
	if kind_table.get(name) is Dictionary:
		return kind_table[name]
	var e = People.reactions.get(name, {})
	return e if e is Dictionary else {}


## `given`: how many have given each answer ("do" -> count) to this one event; a row whose "most" is
## reached is passed over (body_found's one caller).
static func answer(name: String, facts: Dictionary, kind_table: Dictionary = {}, given: Dictionary = {}) -> Dictionary:
	for row in event(name, kind_table).get("answers", []):
		if row is Dictionary and row.has("most") and int(given.get(str(row.get("do", "")), 0)) >= int(row["most"]):
			continue
		if row is Dictionary and (break_first or conditions_met(row, facts)):
			return row
	return {}


static func conditions_met(row: Dictionary, facts: Dictionary) -> bool:
	for key in row:
		var k := str(key)
		var want = row[key]
		if k.ends_with("_below") or k.ends_with("_from"):
			var of := k.get_slice("_", 0)
			if not facts.has(of):
				return false
			if k.ends_with("_below") and float(facts[of]) >= float(want):
				return false
			if k.ends_with("_from") and float(facts[of]) < float(want):
				return false
		elif k in ["fighter", "armed", "sitting", "aboard"]:
			if bool(facts.get(k, false)) != bool(want):
				return false
		elif k in ["manner", "job"]:
			if str(facts.get(k, "")) != str(want):
				return false
		elif k == "trait":             # (one word, or a list: any of them; the person's traits are a list, People.traits)
			var have: Variant = facts.get("trait", [])
			var held: Array = have if have is Array else ([str(have)] if str(have) != "" else [])
			var wants: Array = want if want is Array else [want]
			if not wants.any(func(w): return held.has(str(w))):
				return false
		elif k == "knows":             # (how they know the one it happened to; "any": any way at all)
			var have := str(facts.get("knows", ""))
			if have == "" or (str(want) != "any" and have != str(want)):
				return false
		elif k == "share":
			if not facts.has("share") or float(facts["share"]) >= float(want):
				return false
		elif k == "hours":
			if not want is Array or want.size() < 2 or not facts.has("hour"):
				return false
			var h := float(facts["hour"])
			var a := float(want[0])
			var b := float(want[1])
			if not ((h >= a and h < b) if a <= b else (h >= a or h < b)):
				return false
	return true
