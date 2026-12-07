extends Node
## Development tool: the town's hours, read right (Iteration 266, the people's day, step T1).
##     -- --host --hours            (needs no window; ends HOURS: PASS or FAIL)
##     -- --host --hours --hours-steps   the break: core/hours.gd reads each curve as steps, not
##                                  straight lines (must end HOURS: FAIL)
##
## What is checked against what. The expected numbers are worked out here, from the text of
## the files in mods/base/hours/ (read and parsed by this tool, with its own sum for a curve),
## never through core/hours.gd, the reader under test (Iteration 222's lesson: a check that asks
## the reader what the reader says passes whatever the reader does).
##   shape     every curve's hours rise from 0 to under 24 and its values are numbers, every
##             span is two hours; on_foot never goes above 1.0 (R5)
##   hours     on_foot, cars, cruisers and beat at eight hours, the reader against the sum here
##   wrap      past midnight: an hour, 24 after and 24 before read the same; 23:59 runs on to
##             00:00 with no jump; 23:30 is between the last point and the first
##   span      a night span ([22, 6]) open at 22, 23 and 03, shut at 06 and 12; [0, 24] always
##             open; every job's and trade's span the same as People.in_hours at 96 times
##   thirteen  13:00 reads exactly 1.0 for on_foot and cars, in the text and through the reader
##   mod       a mod's people.json naming only on_foot replaces that key and nothing else
##   rule      the rule base:town_hours off: on_foot and cars read 1 and every span is open; on
##             again, the curve again
##   places    every building named in shops.json's places is in its block's file, and every
##             kind of block named in hours/ exists

const Hours := preload("res://core/hours.gd")
const People := preload("res://core/people.gd")

const EIGHT := [0.5, 2.0, 4.25, 7.25, 8.75, 13.0, 19.75, 23.5]
const CURVES := {"people": ["on_foot"], "traffic": ["cars"], "police": ["cruisers", "beat"]}

var main: Node
var fails := 0
var verdicts := 0
var text := {}      # subject -> the file as this tool parsed it


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Hours.steps = OS.get_cmdline_user_args().has("--hours-steps")
	if Hours.steps:
		print("HOURS: the break: curves read as steps")
	_read_text()
	_shape()
	_hours()
	_wrap()
	_span()
	_thirteen()
	_mod()
	_rule()
	_places()
	Hours.steps = false
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


func _verdict(name: String, ok: bool, said: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("HOURS %s: %s: %s" % ["ok" if ok else "FAIL", name, said])


## The base game's hours files, read from disk and parsed here.
func _read_text() -> void:
	var dir := Mods.dir_of("base").path_join("hours")
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() != "json":
			continue
		var parsed = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f)))
		text[f.get_basename()] = parsed if parsed is Dictionary else {}
	print("HOURS read: %s" % ", ".join(text.keys()))


## The tool's own sum for a curve: the points laid out over three days, the pair either side of
## the hour found, a straight line between them. (Written apart from core/hours.gd on purpose.)
func _own(points: Array, hour: float) -> float:
	var h := fposmod(hour, 24.0) + 24.0
	var laid: Array = []
	for day in 3:
		for p: Array in points:
			laid.append([float(p[0]) + 24.0 * day, float(p[1])])
	for i in range(laid.size() - 1):
		var a: Array = laid[i]
		var b: Array = laid[i + 1]
		if h >= a[0] and h <= b[0]:
			if b[0] == a[0]:
				return a[1]
			return a[1] + (b[1] - a[1]) * (h - a[0]) / (b[0] - a[0])
	return NAN


func _shape() -> void:
	var bad: Array = []
	var curves := 0
	var spans := 0
	for subject: String in text:
		for key: String in text[subject]:
			var v = text[subject][key]
			if v is Array and not v.is_empty() and v[0] is Array:
				curves += 1
				var last := -1.0
				for p in v:
					if not (p is Array and p.size() == 2 and (p[0] is float or p[0] is int) and (p[1] is float or p[1] is int)):
						bad.append("%s.%s: %s is not [hour, value]" % [subject, key, p])
						continue
					if float(p[0]) <= last or float(p[0]) < 0.0 or float(p[0]) >= 24.0:
						bad.append("%s.%s: hour %s out of order or past 24" % [subject, key, p[0]])
					last = float(p[0])
	var trades: Dictionary = text.get("shops", {}).get("trades", {})
	for t: String in trades:
		var s = trades[t].get("open")
		spans += 1
		if not (s is Array and s.size() == 2 and float(s[0]) >= 0.0 and float(s[1]) <= 24.0):
			bad.append("shops.trades.%s.open: %s is not [from, until]" % [t, s])
	var most := 0.0
	for p: Array in text.get("people", {}).get("on_foot", []):
		most = maxf(most, float(p[1]))
	if most > 1.0:
		bad.append("people.on_foot goes to %.2f, above 1.0 (R5)" % most)
	_verdict("shape", bad.is_empty() and curves >= 4 and spans >= 4,
		"%d curves, %d spans; on_foot at most %.2f%s" % [curves, spans, most, "" if bad.is_empty() else "; " + "; ".join(bad)])


func _hours() -> void:
	for subject: String in CURVES:
		for key: String in CURVES[subject]:
			var points: Array = text.get(subject, {}).get(key, [])
			var said: Array = []
			var worst := 0.0
			for h: float in EIGHT:
				var want := _own(points, h)
				var got := Hours.share(subject, key, h)
				worst = maxf(worst, absf(want - got))
				said.append("%05.2f %.4f/%.4f" % [h, got, want])
			_verdict("hours " + key, not points.is_empty() and worst < 0.0001,
				"read/sum: %s (worst %.4f off)" % [", ".join(said), worst])


func _wrap() -> void:
	var worst := 0.0
	var jump := 0.0
	var between := 0.0
	var said: Array = []
	for subject: String in CURVES:
		for key: String in CURVES[subject]:
			var points: Array = text.get(subject, {}).get(key, [])
			for h: float in EIGHT:
				var a := Hours.curve(points, h)
				worst = maxf(worst, maxf(absf(a - Hours.curve(points, h + 24.0)), absf(a - Hours.curve(points, h - 24.0))))
			var late := Hours.curve(points, 23.999)
			var early := Hours.curve(points, 0.0)
			jump = maxf(jump, absf(late - early) if float(points[0][0]) == 0.0 else 0.0)
			var lastp: Array = points[points.size() - 1]
			var firstp: Array = points[0]
			var mid := (23.5 - float(lastp[0])) / (24.0 + float(firstp[0]) - float(lastp[0]))
			var want := float(lastp[1]) + (float(firstp[1]) - float(lastp[1])) * mid
			between = maxf(between, absf(Hours.curve(points, 23.5) - want))
			said.append("%s 23:30 %.4f (%.4f between %s and %s)" % [key, Hours.curve(points, 23.5), want, lastp, firstp])
	_verdict("wrap", worst < 0.0001 and jump < 0.01 and between < 0.0001,
		"an hour, +24 and -24 at most %.5f apart; 23:59 to 00:00 jumps at most %.4f; 23:30 at most %.4f off the line from the last point to the first: %s" % [worst, jump, between, "; ".join(said)])


func _span() -> void:
	var night := [22, 6]
	var want := {21.99: false, 22.0: true, 23.0: true, 3.0: true, 5.99: true, 6.0: false, 12.0: false}
	var wrong: Array = []
	for h: float in want:
		if Hours.inside(night, h) != want[h]:
			wrong.append("[22, 6] at %.2f read %s" % [h, Hours.inside(night, h)])
	for h in [0.0, 5.5, 12.0, 23.99]:
		if not Hours.inside([0, 24], h):
			wrong.append("[0, 24] shut at %.2f" % h)
	if Hours.inside([8, 18], 18.0) or not Hours.inside([8, 18], 8.0) or Hours.inside([5, 5], 5.0):
		wrong.append("[8, 18] or [5, 5] read wrong at its edge")
	var spans: Array = []
	for t in text.get("shops", {}).get("trades", {}).values():
		spans.append(t["open"])
	var jobs = Mods.read_json(Mods.dir_of("base").path_join("people/jobs.json")).get("jobs", [])
	for j in jobs:
		if j.has("hours"):
			spans.append(j["hours"])
	var differ := 0
	for s: Array in spans:
		for i in 96:
			var h := i * 0.25
			if Hours.inside(s, h) != People.in_hours(s, h):
				differ += 1
	_verdict("span", wrong.is_empty() and differ == 0 and spans.size() > 4,
		"[22, 6]: open at 22, 23, 03, 05:59, shut at 21:59, 06, 12; %d spans (trades and jobs) at 96 times each, %d differ from People.in_hours%s" % [spans.size(), differ, "" if wrong.is_empty() else "; " + "; ".join(wrong)])


func _thirteen() -> void:
	var said: Array = []
	var ok := true
	for pair in [["people", "on_foot"], ["traffic", "cars"]]:
		var own := _own(text.get(pair[0], {}).get(pair[1], []), 13.0)
		var got := Hours.share(pair[0], pair[1], 13.0)
		ok = ok and own == 1.0 and got == 1.0
		said.append("%s %s in the text, %s read" % [pair[1], own, got])
	_verdict("thirteen", ok, "13:00: " + "; ".join(said))


## A mod's people.json that names only on_foot, laid in where Mods.data keeps the hours files
## (after base, as a mod loaded after it would be), and taken out again.
func _mod() -> void:
	var all: Dictionary = Mods.data("hours")
	var theirs := {"on_foot": [[0, 0.6], [6, 0.4], [13, 1.0], [20, 0.9]]}
	all["zz_test:people"] = theirs
	var on_foot = Hours.table("people", "on_foot")
	var about := str(Hours.table("people", "about"))
	var cars = Hours.table("traffic", "cars")
	var at3 := Hours.share("people", "on_foot", 3.0)
	all.erase("zz_test:people")
	var back := Hours.share("people", "on_foot", 3.0)
	var base_about := str(text.get("people", {}).get("about", ""))
	var want3 := _own(theirs["on_foot"], 3.0)
	var ok: bool = on_foot == theirs["on_foot"] and about == base_about and cars == text.get("traffic", {}).get("cars") \
		and absf(at3 - want3) < 0.0001 and absf(back - _own(text["people"]["on_foot"], 3.0)) < 0.0001
	_verdict("mod", ok, "with a mod's on_foot, 03:00 reads %.3f (its own %.3f), about kept %s, cars kept %s; the mod gone, 03:00 reads %.3f" % [
		at3, want3, about == base_about, cars == text.get("traffic", {}).get("cars"), back])


func _rule() -> void:
	var was = Rules.get_value(Hours.RULE, 1.0)
	var listed := Mods.rules.has(Hours.RULE)
	Rules.set_value(Hours.RULE, 0)
	# (Only the shares: police.json's cruisers and beat are counts, and what "off" means for them
	# is T7's to say: today's game has no patrol, so off should read none there, not 1.)
	var off := [Hours.share("people", "on_foot", 3.0), Hours.share("traffic", "cars", 8.0)]
	var open := Hours.within([8, 18], 3.0) and Hours.within([22, 6], 12.0)
	var keeps_off := Hours.keeps()
	Rules.set_value(Hours.RULE, 1)
	var on := Hours.share("people", "on_foot", 3.0)
	var shut := not Hours.within([8, 18], 3.0)
	Rules.set_value(Hours.RULE, was)
	var ok: bool = listed and float(was) == 1.0 and off == [1.0, 1.0] and open and not keeps_off \
		and absf(on - _own(text["people"]["on_foot"], 3.0)) < 0.0001 and shut
	_verdict("rule", ok, "the rule listed %s, on by default %s; off: on_foot 03:00 %s, cars 08:00 %s, spans open %s; on again: on_foot 03:00 %.3f, [8, 18] shut at 03:00 %s" % [
		listed, float(was) == 1.0, off[0], off[1], open, on, shut])


func _places() -> void:
	var blocks := Mods.dir_of("base").path_join("blocks")
	var missing: Array = []
	var named := 0
	var places: Dictionary = text.get("shops", {}).get("places", {})
	var kinds: Array = places.keys() + text.get("police", {}).get("beat_at", [])
	for kind: String in kinds:
		var f := blocks.path_join(kind.get_slice(":", 1))
		if not FileAccess.file_exists(f + ".json") and not FileAccess.file_exists(f + ".tscn"):
			missing.append("no block " + kind)
	for kind: String in places:
		var f := blocks.path_join(kind.get_slice(":", 1) + ".json")
		var body := FileAccess.get_file_as_string(f) if FileAccess.file_exists(f) else ""
		for b: String in places[kind]:
			if b == "*":
				continue
			named += 1
			if not body.contains("\"%s\"" % b):
				missing.append("%s has no building %s" % [kind, b])
		for trade in places[kind].values():
			if not text["shops"].get("trades", {}).has(trade):
				missing.append("%s names a trade %s that is not in trades" % [kind, trade])
	_verdict("places", missing.is_empty(), "%d kinds of block, %d buildings named%s" % [kinds.size(), named, "" if missing.is_empty() else "; " + "; ".join(missing)])
