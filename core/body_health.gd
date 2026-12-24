extends RefCounted
## Health by body part, pain, shock and being downed (item 319; mods/base/people/body.json).
##
## Health stays one pool (a pedestrian's `health`, a player's in core/combat.gd), and the figure
## already counts the harm each part has taken (`wear`, core/figure.gd hit_part). On top of that:
##
## - **A hurt part works less well, in proportion.** A part's worn share is its wear over its
##   "health" in the figure file (or "part_health" here, for a part that never comes off). The
##   worst-worn leg takes up to "leg_loss" off the pace; the worst-worn arm up to "arm_loss" off
##   the hands (a person's aim spreads by one over it). A part at zero is cut off, as before.
## - **Wounds by kind** ("kinds"): bullet, cut, blunt, burn, blast, plain. Each point of harm of a
##   kind gives its "pain" in pain and its "bleed" in health a second of bleeding, and leaves a scar
##   with the chance "scar". That bleeding clots ("blood" "clots", a share a second) while they are
##   up; blood lost adds up, and past "weak_from" of "whole" it weakens them (up to "weakens").
## - **Pain** fades ("pain" "fades" a second). Past "dull_from" it dulls the whole person, up to
##   "dulls" off pace and hands at the shock line. The **shock line** is "shock", plus "nerve" for
##   a person of full nerve (minus for none), plus "temper" likewise: past it they go **down**.
## - **Downed** ("downed"): on the ground, alive, crawling ("crawl" m/s for "crawl_secs"), unable to
##   fight. They lose "bleed" a second on top of their wounds, which do not clot while they lie. A
##   friend (their party; an officer's partner), or a player standing within "help_reach" for
##   "help_secs", helps them up: wounds bound, pain set to "helped_pain", health raised to at least
##   "helped_health". Left alone, they come round when their pain (fading "fades" a second while
##   down) falls under "wake_pain", after "least_secs" at least, if they have not bled out first.
##   Someone fighting a player dies outright with the chance "dies_outright" as they go down.
##
## - **A medical history** ("history", item 434): written only when something happens, never ticked:
##   wounds counted by kind and part, scars by part, parts lost, times downed. It outlasts the
##   moment (a person's lasting record keeps a copy, mods/base/scripts/people.gd) and is shown on
##   the person card in the words of "history" in body.json (history_lines), worst first.
##
## The state of one body is a Dictionary (fresh()) kept by its owner: core/npc.gd for a person,
## core/combat.gd for each player. Host only; what a guest must see is shared by those owners.

const People := preload("res://core/people.gd")

static var pain_ignored := _broken("numb")     # tests only (tools/body_health.gd --bodyhealth-break=numb): no pain, nobody goes down, the break
static var unshared := _broken("unshared")     # tests only (--bodyhealth-break=unshared): downed and the caps are not sent to guests, the break
static var lastblow := _broken("lastblow")     # tests only (--bodyhealth-break=lastblow): bled out, whoever hit them last gets it, as before
static var unbound := _broken("unbound")       # tests only (--bodyhealth-break=unbound): help leaves an open wound bleeding
static var no_helper := OS.get_cmdline_user_args().has("--bodyhealth-break=nohelper")   # made fault: nobody is called to somebody downed
static var parts_ignored := _broken("whole")   # tests only (--bodyhealth-break=whole): a hurt part works as a whole one, the break
static var unrecorded := OS.get_cmdline_user_args().has("--medical-break")   # tests only (tools/medical.gd): nothing is written in the history, as before item 434


static func _broken(what: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--bodyhealth-break=") and str(a).contains(what):
			return true
	return false


static func conf() -> Dictionary:
	if People.body.is_empty():
		for file in Mods.data("people").values():
			if file.get("body") is Dictionary:
				People.body.merge(file["body"], true)
	return People.body


static func part(key: String) -> Dictionary:
	var d = conf().get(key, {})
	return d if d is Dictionary else {}


static func fresh() -> Dictionary:
	return {"pain": 0.0, "bleed": 0.0, "lost": 0.0, "scars": 0, "downed": false, "down_for": 0.0, "help": 0.0, "history": empty_history()}


## A medical history with nothing in it: {wounds: {kind: {part: n}}, scars: {part: n}, lost: [part], downed: n}.
static func empty_history() -> Dictionary:
	return {"wounds": {}, "scars": {}, "lost": [], "downed": 0}


static func _history(s: Dictionary) -> Dictionary:
	if not s.get("history") is Dictionary:
		s["history"] = empty_history()
	return s["history"]


## A part cut off, into the history.
static func note_lost(s: Dictionary, part_name: String) -> void:
	var h := _history(s)
	if not unrecorded and not h["lost"].has(part_name):
		h["lost"].append(part_name)


## What kind of wound a hurt makes, from its details and the weapon's file ("wound_kind" there wins).
static func kind_of(info: Dictionary, weapons: Dictionary) -> String:
	if info.has("bleeding") or info.has("drowning"):
		return ""
	var w: Dictionary = weapons.get(str(info.get("weapon", "")), {})
	if w.has("wound_kind"):
		return str(w["wound_kind"])
	if info.has("burn") or info.has("fire") or info.has("lightning"):
		return "burn"
	if info.has("blast") or info.has("pulp") or str(w.get("kind", "")) == "launcher":
		return "blast"
	if info.get("bleeds") is Dictionary:
		return "cut"
	if str(w.get("kind", "")) == "hitscan":
		return "bullet"
	if str(w.get("kind", "")) == "melee" or info.has("crash") or info.has("floors"):
		return "blunt"
	return "plain"


## The pain past which this person goes down.
static func shock_line(nerve: float, temper: float) -> float:
	var p := part("pain")
	return float(p.get("shock", 75.0)) + float(p.get("nerve", 30.0)) * (nerve - 0.5) * 2.0 + float(p.get("temper", 10.0)) * (temper - 0.5) * 2.0


## A hurt lands: pain and bleeding by its kind. Returns true if it puts them over their shock line.
## `at_part`: the part of the body it struck ("" for none), for the history.
static func on_hurt(s: Dictionary, amount: float, kind: String, line: float, at_part: String = "") -> bool:
	if kind == "" or amount <= 0.0:
		return false
	var k = part("kinds").get(kind, {})
	if not k is Dictionary:
		return false
	var h := _history(s)
	if not unrecorded:
		var by_part: Dictionary = h["wounds"].get_or_add(kind, {})
		by_part[at_part] = int(by_part.get(at_part, 0)) + 1
	if pain_ignored:
		return false
	s["pain"] = float(s["pain"]) + amount * float(k.get("pain", 0.0))
	s["bleed"] = float(s["bleed"]) + amount * float(k.get("bleed", 0.0))
	if randf() < float(k.get("scar", 0.0)):
		s["scars"] = int(s["scars"]) + 1
		if not unrecorded:
			h["scars"][at_part] = int(h["scars"].get(at_part, 0)) + 1
	return not bool(s["downed"]) and float(s["pain"]) >= line


## One step of time: pain fades, wounds clot (not while down), blood is lost. Returns the health
## lost this step (the caller takes it off and decides a death).
static func step(s: Dictionary, delta: float) -> float:
	var down := bool(s["downed"])
	var d := part("downed")
	var fades := float(d.get("fades", 0.8)) if down else float(part("pain").get("fades", 3.0))
	s["pain"] = maxf(0.0, float(s["pain"]) - fades * delta)
	var rate := float(s["bleed"]) + (float(d.get("bleed", 1.2)) if down else 0.0)
	if not down and float(s["bleed"]) > 0.0:
		s["bleed"] = maxf(0.0, float(s["bleed"]) * (1.0 - float(part("blood").get("clots", 0.2)) * delta) - 0.01 * delta)
	var loss := rate * delta * float(Rules.get_value("base:bleeding", 1.0))
	s["lost"] = float(s["lost"]) + loss
	if down:
		s["down_for"] = float(s["down_for"]) + delta
	return loss


## Left alone, are they ready to come round?
static func comes_round(s: Dictionary) -> bool:
	var d := part("downed")
	return bool(s["downed"]) and float(s["down_for"]) >= float(d.get("least_secs", 6.0)) and float(s["pain"]) < float(d.get("wake_pain", 30.0))


## Go down (the owner lays the body down).
static func go_down(s: Dictionary) -> void:
	s["downed"] = true
	s["down_for"] = 0.0
	s["help"] = 0.0
	if not unrecorded:
		_history(s)["downed"] = int(_history(s)["downed"]) + 1


## The wounds a body bleeds from, each with whose it is: {kind: "limb" (a stump), "open" (laid open) or "cut",
## rate: health a second, by: the player, who: the person}. A new cut takes the old one's place.
static func wound(wounds: Array, kind: String, rate: float, by: int, who: int = 0) -> void:
	if kind == "cut":
		for w in wounds.duplicate():
			if w["kind"] == "cut":
				wounds.erase(w)
	if rate > 0.0:
		wounds.append({"kind": kind, "rate": rate, "by": by, "who": who})


## Bound by whoever helps: what is laid open and what is cut. Returns what the stumps go on bleeding a second.
static func bind(wounds: Array) -> float:
	var left := 0.0
	for w in wounds.duplicate():
		if w["kind"] == "limb":
			left += float(w["rate"])
		else:
			wounds.erase(w)
	return left


## Whose it is if they bleed out now, [player, person], by the rule in the data (body.json "bled_out": whoever's
## wounds bleed the most, or whoever wounded them last). `by` and `who`, the last to do it, when no wound is known.
static func bleeder(wounds: Array, by: int, who: int = 0) -> Array:
	var rule := part("bled_out")
	if lastblow or str(rule.get("kill_to", "most")) == "last":
		return [by, who]
	var first := str(rule.get("ties", "last")) == "first"
	var sums: Dictionary = {}
	for w in wounds:
		var key := "%d %d" % [w["by"], w["who"]]
		sums[key] = float(sums.get(key, 0.0)) + float(w["rate"])
	var out := [by, who]
	var most := 0.0
	for w in wounds:
		var sum: float = sums["%d %d" % [w["by"], w["who"]]]
		if sum > most or (sum == most and not first):
			most = sum
			out = [int(w["by"]), int(w["who"])]
	return out


## Helped up: wounds bound, pain eased. Returns the health they should have at least.
static func help_up(s: Dictionary) -> float:
	var d := part("downed")
	s["downed"] = false
	s["bleed"] = 0.0
	s["help"] = 0.0
	s["pain"] = minf(float(s["pain"]), float(d.get("helped_pain", 35.0)))
	return float(d.get("helped_health", 25.0))


## Came round by themselves.
static func wake(s: Dictionary) -> void:
	s["downed"] = false
	s["help"] = 0.0


## The worn share (0 whole, 1 gone) of the worst of these parts.
static func worst(fig_def: Dictionary, wear: Dictionary, names: Array) -> float:
	if parts_ignored:
		return 0.0
	var spare: Dictionary = part("part_health")
	var w := 0.0
	for n in names:
		var h := float(fig_def.get("parts", {}).get(n, {}).get("health", spare.get(n, 0.0)))
		if h > 0.0:
			w = maxf(w, clampf(float(wear.get(n, 0.0)) / h, 0.0, 1.0))
	return w


## How dulled they are by pain and blood loss together (1 not at all).
static func dulled(s: Dictionary, line: float) -> float:
	var p := part("pain")
	var from := float(p.get("dull_from", 20.0))
	var f := 1.0 - float(p.get("dulls", 0.45)) * clampf((float(s["pain"]) - from) / maxf(1.0, line - from), 0.0, 1.0)
	var b := part("blood")
	var whole := maxf(1.0, float(b.get("whole", 100.0)))
	var weak_from := float(b.get("weak_from", 0.25))
	f *= 1.0 - float(b.get("weakens", 0.5)) * clampf((float(s["lost"]) / whole - weak_from) / maxf(0.01, 1.0 - weak_from), 0.0, 1.0)
	return f


## The share of their pace left (legs, pain, blood). Lost legs are the figure's speed_factor, apart.
static func move_cap(fig_def: Dictionary, wear: Dictionary, s: Dictionary, line: float) -> float:
	var legs: Array = conf().get("legs", [])
	return clampf((1.0 - float(conf().get("leg_loss", 0.65)) * worst(fig_def, wear, legs)) * dulled(s, line), 0.1, 1.0)


## The share of their hands left (arms, pain, blood): a person's aim spread is divided by it.
static func hand_cap(fig_def: Dictionary, wear: Dictionary, s: Dictionary, line: float) -> float:
	var arms: Array = conf().get("arms", [])
	return clampf((1.0 - float(conf().get("arm_loss", 0.75)) * worst(fig_def, wear, arms)) * dulled(s, line), 0.1, 1.0)


## A medical history in words, for the person card: the shortest true lines, worst first, at most
## "most" of them, none when there is nothing. The words are body.json's "history": "lost", "down"
## (with "down_once"), "scar", a line for each wound kind ("kinds"; a kind with none is left out),
## "times" for a count over one (put for "{times}"), "parts" naming each part, and "order", worst first.
static func history_lines(h: Variant) -> Array:
	if not h is Dictionary:
		return []
	var w: Dictionary = conf().get("history", {}) if conf().get("history") is Dictionary else {}
	var names: Dictionary = w.get("parts", {})
	var said: Array = []          # [rank, count, text]
	var order: Array = w.get("order", ["lost", "down", "bullet", "blast", "cut", "burn", "blunt", "scar", "plain"])
	var rank := func(what: String) -> int:
		var i := order.find(what)
		return i if i >= 0 else order.size()
	var times := func(text: String, n: int) -> String:
		return text.replace("{times}", "" if n <= 1 else str(w.get("times", ", {n} times")).replace("{n}", str(n)))
	var named := func(p: String) -> String:
		return str(names.get(p, p.replace("_", " ") if p != "" else "body"))
	for p in h.get("lost", []):
		said.append([rank.call("lost"), 1, str(w.get("lost", "Lost the {part}.")).replace("{part}", named.call(str(p)))])
	var downs := int(h.get("downed", 0))
	if downs == 1:
		said.append([rank.call("down"), 1, str(w.get("down_once", "Has been down once."))])
	elif downs > 1:
		said.append([rank.call("down"), downs, str(w.get("down", "Has been down {n} times.")).replace("{n}", str(downs))])
	var kinds: Dictionary = w.get("kinds", {})
	for kind in h.get("wounds", {}):
		if not kinds.has(kind):
			continue
		for p in h["wounds"][kind]:
			var n := int(h["wounds"][kind][p])
			said.append([rank.call(str(kind)), n, times.call(str(kinds[kind]).replace("{part}", named.call(str(p))), n)])
	for p in h.get("scars", {}):
		var n := int(h["scars"][p])
		said.append([rank.call("scar"), n, times.call(str(w.get("scar", "A scar on the {part}{times}.")).replace("{part}", named.call(str(p))), n)])
	said.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] > b[1]))
	var out: Array = []
	for x in said:
		if out.size() < int(w.get("most", 4)):
			out.append(x[2])
	return out
