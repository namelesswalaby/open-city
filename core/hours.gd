extends RefCounted
## The town's hours: what the town does by the hour, read from data (Iteration 266, "the
## people's day", R1, R2, R9). One reader for everything that goes by the clock.
##
##     const Hours := preload("res://core/hours.gd")
##     Hours.share("people", "on_foot", 3.0)     0.1: a share of the Pedestrians rule at 03:00
##     Hours.curve([[0, 0.3], [8, 1.4]], 4.0)    0.85: straight lines between the points
##     Hours.within([22, 6], 3.0)                true: a pair past midnight is a night span
##     Hours.table("shops", "trades")            a key of hours/shops.json, as the mods leave it
##     Hours.keeps()                             is the rule "The town keeps hours" on?
##
## Two shapes, both already in the game, and no third:
##   a CURVE is [[hour, value], ...], hours rising from 0 to under 24, read round the clock with
##     straight lines between the points (the last point runs on to the first at 24 + its hour);
##   a SPAN is [from, until], the hours of jobs.json: from <= hour < until, and a pair that runs
##     past midnight ([22, 6]) is a night span. The same hour twice is never; [0, 24] is always.
##
## The files are mods/base/hours/<subject>.json (people, traffic, shops, police; each has an
## "about", and the folder's README says what reads which). A mod's file of the same name
## replaces only the keys it names, in the order the mods load (base first).
##
## The rule base:town_hours off: every share reads 1 and every span is open (today's game,
## for hosts and for a tool that sets a night hour for another reason). Nothing here is sent
## over the network: every machine has the host's hour and the same files (R3).
## Not in core/baked.gd's SHAPERS, and no file in hours/ goes into a square's stamp (R7).

const RULE := "base:town_hours"
const FOLDER := "hours"

## Tests only (tools/hours.gd --hours-steps): read a curve as steps, each point's value held
## until the next point, not straight lines. The check must go red.
static var steps := false


## The value of `points` at `hour`, round the clock. No points: 1.
static func curve(points: Array, hour: float) -> float:
	if points.is_empty():
		return 1.0
	if points.size() == 1:
		return float(points[0][1])
	hour = fposmod(hour, 24.0)
	var n := points.size()
	# Before the first point the curve is still on its way from the last point to the first.
	var first_h := float(points[0][0])
	if hour < first_h:
		hour += 24.0
	for i in n:
		var a: Array = points[i]
		var b: Array = points[(i + 1) % n]
		var ha := float(a[0])
		var hb := float(b[0]) + (24.0 if i + 1 >= n else 0.0)
		if hour >= ha and hour < hb:
			if steps:
				return float(a[1])
			return lerpf(float(a[1]), float(b[1]), (hour - ha) / maxf(hb - ha, 0.0001))
	return float(points[n - 1][1])


## Is `hour` inside the span [from, until]? (The rule off: always.)
static func within(span: Array, hour: float) -> bool:
	if not keeps():
		return true
	return inside(span, hour)


## The police's shift change (hours/police.json's "shift": {"at": [hours], "lasts": game hours,
## "units": added to the patrols wanted and to a response, "reinforce": how many times longer
## between a response's units}): the shift's dictionary if `hour` is within one, else {}.
## The rule off, or no "shift": never. (Iteration 266, Part 5; built in T8c.)
static func shift_at(hour: float) -> Dictionary:
	if not keeps():
		return {}
	var s = file("police").get("shift")
	if not (s is Dictionary):
		return {}
	var lasts := float(s.get("lasts", 0.0))
	for at in s.get("at", []):
		if lasts > 0.0 and inside([float(at), fposmod(float(at) + lasts, 24.0)], hour):
			return s
	return {}


## As within(), whatever the rule says.
static func inside(span: Array, hour: float) -> bool:
	if span.size() < 2:
		return true
	var a := float(span[0])
	var b := float(span[1])
	hour = fposmod(hour, 24.0)
	if b - a >= 24.0:
		return true
	if a < b:
		return hour >= a and hour < b
	return a > b and (hour >= a or hour < b)


## Is the rule "The town keeps hours" on? (No such rule, as with a mod set without base: on.)
static func keeps() -> bool:
	var tree := Engine.get_main_loop() as SceneTree
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	if rules == null:
		return true
	return float(rules.get_value(RULE, 1.0)) != 0.0


## The share named `key` in hours/<subject>.json at `hour`. The rule off, or no such curve: 1.
static func share(subject: String, key: String, hour: float) -> float:
	if not keeps():
		return 1.0
	var points = table(subject, key)
	if not (points is Array) or points.is_empty():
		return 1.0
	return curve(points, hour)


## One key of hours/<subject>.json as the mods leave it (null if no mod names it).
static func table(subject: String, key: String) -> Variant:
	return file(subject).get(key)


## hours/<subject>.json with every mod's file of that name laid over it, a later mod's key
## replacing an earlier one's whole.
static func file(subject: String) -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var mods: Node = tree.root.get_node_or_null("Mods") if tree else null
	if mods == null:
		return {}
	var files: Array = []
	var all: Dictionary = mods.data(FOLDER)
	for k: String in all:            # (in mod order: Mods.data reads base first)
		if k.get_slice(":", 1) == subject:
			files.append(all[k])
	return merged(files)


## Files of one subject, in mod order, laid over each other key by key ("about" is kept from
## the first that has one).
static func merged(files: Array) -> Dictionary:
	var out: Dictionary = {}
	for f: Dictionary in files:
		for k in f:
			if k == "about" and out.has("about"):
				continue
			out[k] = f[k]
	return out
