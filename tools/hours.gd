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
##
##     -- --host --hours=where      step T4: where people are (the draw and the evening)
##     -- --host --hours=where --hours-nodraw   the break: ambient.gd picks pavements at random,
##                                  as before T4 (must end HOURS: FAIL)
##   draw      hours/people.json's draw: every kind named is a block, every curve well made
##   night     nobody of the census is placed at an office (offices, the town hall) at 03:00
##   evenings  every pastime of people/evenings.json held, in its share (the tool's own count
##             from the file's text); each resident's evening place is of the pastime's kinds
##   pub       at 20:00 everybody whose evening is the pub and who is not at work is placed at
##             a block of the pub's kinds; on a map with base:stanehollow_pub, some are at it
##   haunts    who_for on a pub block at 20:00 gives a pub-goer of that block (the pub's people
##             are put on its pavement)
##   streets   the player stood where home pavements outnumber shop pavements; the walkers put
##             out at 13:00: more on the shops' pavements than the homes'; at 20:00 the other
##             way. (At random, the homes win at both hours: the break.)
##   census    the census fingerprint printed (HOURS census); the two-copy test compares it,
##             host and guest, in its SYNC people line

##
##     -- --host --hours=drunk --port=N  step T6: the drunk (mods/base/people/manners.json); with a
##     -- --join=127.0.0.1 --hours=drunk --port=N   guest for its guest verdict (waits 40 s for one)
##     -- --host --hours=drunk --hours-nomanner     the break: the manner never applied (must FAIL)
##   manner    every resident's manner at 23:30 and 13:00 against the tool's own rule from the
##             file's text (a drinker, in its hours, in its share by their number): some at 23:30,
##             none at 13:00
##   pub       the player by the block with the most of them; the streets filled five times at
##             23:30: at least one walker with the manner; three times at 13:00: none
##   walk      six of them put on that block's pavements, watched 25 s with this tool's own measure:
##             slower than their own pace sober, off their line (over 0.4 m from it at some look),
##             standing still now and then, and never in the road (tools/walkabout.gd's rule)
##   guest     the guest has as many walkers with the manner as the host, each leaning
##   shot      one of them and their 13:00 self, side by side: a shot at a distance their sober
##             nerve runs from sends the 13:00 self running and leaves the drunk where they are
##
## --hours=people (T2, people on foot by the hour; R5, R6), host and one guest:
##     host:  -- --host --hours=people --port=N        (ends HOURS: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --hours=people --port=N
##   wanted    the number of people on foot wanted at 03, 08, 13 and 22 (the script's own count)
##             against round(rule x on_foot) summed here from the file's text; the far crowd's
##             people at 03:00 against 13:00 in the same proportion
##   fall      the host's player stands still while the clock runs from 17:00 to 03:00 fast (a day
##             in 48 s): the crowd falls to 03:00's number within a minute...
##   in view   ...and nobody is freed where a player can see them (watched here, from every
##             player, with this tool's own look: 65 degrees either side, 150 m, nothing solid in
##             between)
##   guest     the guest's far crowd at 03:00, worked out on its own machine, is the host's
##   cost      what the host sends the guest a second at 03:00 against 13:00: less
## Breaks (on the host): --hours-flat (the curve ignored: wanted, fall and cost must fail) and
## --hours-free-in-view (the old way, those over the number freed at once: in view must fail).
##
## --hours=traffic (T3, traffic by the hour), host and one guest:
##     host:  -- --host --hours=traffic --port=N        (ends HOURS: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --hours=traffic --port=N
##   wanted    the cars wanted at 03, 08, 13 and 17 (the script's own count) against
##             min(round(rule x cars), the rule's most) summed here from the file's text
##   rush      more traffic cars near the players at 08:00 than at 13:00 (each settled)
##   guest     the guest's own count of cars near it at 08:00 against the host's
##   cost      what the host sends the guest a second at 08:00 against 13:00: the rush's extra
##             cars measured, and under 10 kB/s each
##   in view   the clock run from 08:00 to 13:00 and then set to 03:00: no traffic car leaves the
##             script's list where a player can see it (this tool's own look, as for people)
##   night     at 03:00 once settled, no more cars than the hour wants (and one: a car a player can see
##             is never taken off, it drives on), and that quiet but not empty:
##             at least one and at most four of the rule's ten (item 246 raised the night from 0.15,
##             two cars, to 0.35; until then this said no more than two)
## Breaks (on the host): --hours-flat (the curve ignored: wanted, rush and night must fail) and
## --hours-free-in-view (those over the number retired at once, faded where seen: in view must fail).
##
## --hours=police (T7, cruisers among the traffic and a patrol adopted), host only:
##     -- --host --hours=police --port=N                (ends HOURS: PASS or FAIL)
##   wanted    cruisers wanted at 00, 02, 13 and 22, with the odds' roll set either side: the
##             whole part of the share plus one if the roll is under its part of one, summed here
##             from the file's text
##   02:00     a patrol car among the traffic, the cars no more than the hour wants (within the rule)
##   seen      a window broken 20 m from the cruiser, nobody within 25 m: heat
##   unseen    the cruisers gone, the same 20 m from an ordinary car: no heat
##   sooner    the adopted patrol is there (within reach, or its crew out) sooner than a unit sent
##             for the same level with no patrol about
## Break: --hours-no-cruisers (the cruisers' curve ignored: wanted, 02:00, seen and sooner fail).
##
## --hours=keeper (T8b, a keeper in a shop, breaking in, and the bell), host and one guest, at the
## nearest shop with a door to the spawn, nobody else about (the rules' people and traffic at 0):
##     host:  -- --host --hours=keeper --port=N         (ends HOURS: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --hours=keeper --port=N
##   keeper at 12:00   the host's keeper for the shop alive, inside its floor, role "keeper", alone
##   guest sees        the guest's own machine: one person alive inside the shop, open
##   closing           the host inside at 17:54 with the keeper; at 18:30 shut, trespass raised, no
##                     heat (the keeper gone before the trespass is looked at), nobody left inside
##   gone at 03:00     no keeper on the host or on the guest's machine
##   heard             a 10 harm blow leaves the lock; two pistol rounds (combat.damage on the
##                     shutter, as a shot's hit) break it, a cruiser (a police car in "patrols")
##                     20 m off and nobody on foot within 45 m: heat
##   guest's door      the guest's own machine: shut, its lock broken, the box no longer solid
##   unheard           the lock whole again at 12:00 and solid at 03:00; rammed at 7 m/s with
##                     nobody, no cruiser and no unit about: broken, no heat
## Breaks (on the host): --hours-keeper-always (the keeper stays when the shop shuts: gone, heard
## and unheard fail) and --hours-bell-deaf (crimes/break_in.json's "heard" taken out: unheard fails).

const Hours := preload("res://core/hours.gd")
const People := preload("res://core/people.gd")
const ViewCone := preload("res://core/view_cone.gd")
const Figure := preload("res://core/figure.gd")
const Vehicle := preload("res://core/vehicle.gd")
const Daylight := preload("res://core/daylight.gd")
const RULE_PEOPLE := 60
const SEEN_HALF := 65.0
const SEEN_FAR := 150.0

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
	if OS.get_cmdline_user_args().has("--hours=people"):
		await _people()
		return
	if OS.get_cmdline_user_args().has("--hours=traffic"):
		await _traffic()
		return
	if OS.get_cmdline_user_args().has("--hours=police"):
		await _police()
		return
	if OS.get_cmdline_user_args().has("--hours=shift"):
		if not multiplayer.is_server():
			await _people_guest()
			return
		await _shift()
		return
	if OS.get_cmdline_user_args().has("--hours=keeper"):
		await _keeper()
		return
	if OS.get_cmdline_user_args().has("--hours=doors"):
		await _doors()
		return
	var mode := ""
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--hours="):
			mode = arg.get_slice("=", 1)
	Hours.steps = OS.get_cmdline_user_args().has("--hours-steps")
	if Hours.steps:
		print("HOURS: the break: curves read as steps")
	_read_text()
	if mode == "where":
		await _where()
	elif mode == "drunk":
		if not multiplayer.is_server():
			await _people_guest()
			return
		await _drunk()
	else:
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


# --- T2: people on foot by the hour (--hours=people) -----------------------------------------

var _guest_census: Dictionary = {}
var _watched: Dictionary = {}       # walker node -> true, once its leaving is watched
var _freed := 0
var _freed_seen: Array = []
var _guest_done := false
var _done := false


func _people() -> void:
	if not multiplayer.is_server():
		await _people_guest()
		return
	var args := OS.get_cmdline_user_args()
	for b in ["--hours-flat", "--hours-free-in-view"]:
		if args.has(b):
			print("HOURS: the break: %s" % b)
	_read_text()
	var on_foot: Array = text.get("people", {}).get("on_foot", [])
	var ambient: Node = Hooks.get_node("base_ambient")
	var me: Node3D = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:pedestrians", RULE_PEOPLE)
	me.position = main.ground(Vector3(38, 1.0, 38))       # (tools/crowd.gd's corner, looking down two streets)
	me.rotation.y = PI * 0.25
	main.city.refresh()
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _pause(0.5)
		waited += 0.5
	var guest_id := 0
	for id in multiplayer.get_peers():
		guest_id = id
	print("HOURS people: a guest %s after %.1f s (peer %d)" % ["joined" if guest_id != 0 else "did not join", waited, guest_id])

	# wanted
	var eye: Vector3 = me.global_position + Vector3.UP * 1.7
	var anchors := [me.global_position]
	var said: Array = []
	var right := true
	var far := {}
	for h: float in [3.0, 8.0, 22.0, 13.0]:
		Rules.set_value("base:time_of_day", h)
		await _pause(1.1)
		var own := mini(roundi(RULE_PEOPLE * _own(on_foot, h)), RULE_PEOPLE)
		var got := int(ambient.stats.get("people_wanted", -1))      # (the whole number: walkers_wanted has the bus service's riders taken off, item 259)
		right = right and got == own
		far[h] = int(main.far_crowd.census(eye, 5000.0, anchors)["people"])
		said.append("%02d:00 %d/%d (far %d)" % [int(h), got, own, far[h]])
	var own03 := mini(roundi(RULE_PEOPLE * _own(on_foot, 3.0)), RULE_PEOPLE)
	var far_share := float(far[3.0]) / maxf(1.0, far[13.0])
	var far_want := float(own03) / float(RULE_PEOPLE)
	_verdict("people wanted", right and on_foot.size() > 0, "wanted by the script / summed from the file: " + ", ".join(said))
	_verdict("people far", far[13.0] > 20 and absf(far_share - far_want) < 0.05,
		"the far crowd at 03:00 is %d of 13:00's %d (%.3f; the file says %.3f)" % [far[3.0], far[13.0], far_share, far_want])

	# 13:00, full, and what it costs the guest
	waited = 0.0
	while ambient.walkers.size() < RULE_PEOPLE and waited < 45.0:
		await _pause(0.5)
		waited += 0.5
	await _pause(2.0)
	var at13: int = ambient.walkers.size()
	var kb13 := await _sent(6.0, guest_id)
	print("HOURS people: 13:00, %d on foot after %.1f s; the host sends the guest %.1f kB/s" % [at13, waited, kb13])

	# fall: 17:00 to 03:00 fast, the player standing still
	Rules.set_value("base:time_of_day", 17.0)
	await _pause(1.0)
	_watch(ambient)
	var most_at_17: int = ambient.walkers.size()
	var want_17 := int(ambient.stats.get("walkers_wanted", RULE_PEOPLE))
	Rules.set_value("base:day_length", 0.8)       # a day in 48 real seconds: ten hours in 20
	var run := 0.0
	var past_midnight := false
	while run < 40.0:
		await _pause(0.1)
		run += 0.1
		_watch(ambient)
		var h := float(Rules.get_value("base:time_of_day", 0.0))
		if h < 12.0:
			past_midnight = true
		if past_midnight and h >= 3.0:
			break
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 3.0)
	var at_three: int = ambient.walkers.size()
	var fell := 0.0
	while ambient.walkers.size() > own03 and fell < 60.0:
		await _pause(0.1)
		fell += 0.1
		_watch(ambient)
	var settled: int = ambient.walkers.size()
	# Who stayed past the hour's number, and why. The game takes nobody off where a player can see
	# them (R6), so a walker in view at 03:00 stays until they walk out of it: on a long street watched
	# from its corner, that is more than a minute. What the hour must have cleared is the rest.
	var unseen := 0
	var stay: Array = []
	for w in ambient.walkers:
		var n: Node3D = w["node"]
		if not is_instance_valid(n):
			continue
		var seen: bool = ambient._in_view(main, n.global_position) != INF
		if not seen:
			unseen += 1
		var near := INF
		for p in main.players.get_children():
			near = minf(near, p.global_position.distance_to(n.global_position))
		stay.append("%.0f m%s" % [near, " seen" if seen else ""])
	if settled > own03:
		print("HOURS people: still out at 03:00: %s" % ", ".join(stay.slice(0, 16)))
	for i in 20:
		await _pause(0.1)
		_watch(ambient)
	# (Iteration 564: the walkers at 17:00 are measured against the script's own number, which has
	# the bus service's riders taken off since item 259; and above 03:00's number only walkers in a
	# player's view may stay. Looser than "settled <= own03", which the game cannot meet while a
	# player watches a street; still red with --hours-flat, where nobody unseen is taken off.)
	_verdict("people fall", (settled <= own03 or (unseen <= own03 and settled * 2 <= at_three)) and most_at_17 >= want_17 - 2 and past_midnight,
		"%d on foot at 17:00 (the script wanted %d); the clock ran to 03:00 in %.1f s (%d on foot then); down to %d (wanted %d, %d of them out of every player's view) %.1f s later, %d two seconds after" % [
			most_at_17, want_17, run, at_three, settled, own03, unseen, fell, ambient.walkers.size()])
	_verdict("people in view", _freed > 10 and _freed_seen.is_empty(),
		"%d walkers watched leave the world, %d of them where a player could see them%s" % [
			_freed, _freed_seen.size(), "" if _freed_seen.is_empty() else ": " + ", ".join(_freed_seen.slice(0, 6))])

	# guest: its far crowd at 03:00
	if guest_id != 0:
		await _pause(1.0)
		var mine: Dictionary = main.far_crowd.census(eye, 5000.0, anchors)
		_people_census.rpc_id(guest_id, eye, 5000.0, anchors)
		var t := 0.0
		while _guest_census.is_empty() and t < 15.0:
			await _pause(0.25)
			t += 0.25
		var theirs := "no answer in 15 s"
		if not _guest_census.is_empty():
			theirs = "%d (fingerprint %d, at %s)" % [_guest_census["people"], _guest_census["fingerprint"], _guest_census["hour"]]
		_verdict("people guest", not _guest_census.is_empty() and int(_guest_census.get("fingerprint", 0)) == int(mine["fingerprint"]) and int(_guest_census.get("people", -1)) == int(mine["people"]) and int(mine["people"]) < far[13.0],
			"at 03:00 the host's far crowd is %d people (fingerprint %d), the guest's %s" % [mine["people"], mine["fingerprint"], theirs])
	else:
		_verdict("people guest", false, "no guest joined")
	var kb03 := await _sent(6.0, guest_id)
	_verdict("people cost", guest_id != 0 and kb13 > 0.0 and kb03 < kb13 * 0.75,
		"the host sends the guest %.1f kB/s at 03:00 (%d on foot) against %.1f at 13:00 (%d on foot): %.1f kB/s less" % [kb03, ambient.walkers.size(), kb13, at13, kb13 - kb03])
	_done = true
	if guest_id != 0:
		_people_end.rpc_id(guest_id)
	await _pause(0.5)
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


## What the host sends a second over `secs`, in kB, with one guest.
func _sent(secs: float, guest_id: int) -> float:
	var peer := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if guest_id == 0 or peer == null or peer.host == null:
		return 0.0
	peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
	var began := Time.get_ticks_msec()
	await _pause(secs)
	return peer.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA) / ((Time.get_ticks_msec() - began) / 1000.0) / 1024.0


## Every walker of the script is watched as it leaves the world: was a player looking at it?
func _watch(ambient: Node) -> void:
	for w in ambient.walkers:
		var n: Node = w["node"]
		if is_instance_valid(n) and not _watched.has(n):
			_watched[n] = true
			n.tree_exiting.connect(_left.bind(n))


func _left(n: Node) -> void:
	if _done:
		return
	_freed += 1
	var seen := _seen(n)
	if seen != "":
		_freed_seen.append(seen)
		print("HOURS people: gone in view: %s, %s" % [seen, _why_left(n)])


## What the game made of a walker who left where this tool's look has them in view: were they at a
## place of their own (they go in, seen or not: item 610), and is the spot on any player's screen?
func _why_left(n: Node3D) -> String:
	var ambient: Node = Hooks.get_node("base_ambient")
	var out: Array = ["headed for '%s'" % n.get_meta("heading", ""), "arrived %s" % n.arrived, "dead %s" % n.dead,
		"at (%.0f, %.0f)" % [n.global_position.x, n.global_position.z], "hour %.2f" % float(Rules.get_value("base:time_of_day", 0.0)),
		"the game's own look %s" % ("sees them" if ambient._in_view(main, n.global_position) < INF else "does not")]
	for p: Node3D in main.players.get_children():
		var to: Vector3 = (n.global_position - p.global_position) * Vector3(1, 0, 1)
		var facing: Vector3 = -p.global_basis.z * Vector3(1, 0, 1)
		out.append("%.0f degrees off player %s's middle (half its screen %.0f, camera %.0f degrees off)" % [rad_to_deg(facing.angle_to(to)), p.name,
			ViewCone.fov_h(p.view_lens.x, p.view_lens.y) * 0.5 if p.view_lens.x > 0.0 else 0.0, rad_to_deg((p.view_dir * Vector3(1, 0, 1)).angle_to(to)) if p.view_dir != Vector3.ZERO else -1.0])
	return ", ".join(out)


## This tool's own look (not the script's): who could see `n`, as "player 1 at 41 m", or "".
func _seen(n: Node3D) -> String:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var at: Vector3 = n.global_position
	var i := 0
	for p: Node3D in main.players.get_children():
		i += 1
		var eye: Vector3 = p.global_position + Vector3.UP * 1.6
		var to: Vector3 = at + Vector3.UP * 1.0 - eye
		var flat := Vector3(to.x, 0.0, to.z)
		var facing: Vector3 = -p.global_basis.z
		facing.y = 0.0
		if flat.length() > SEEN_FAR or flat.length() < 0.1 or facing.length() < 0.01 or rad_to_deg(facing.angle_to(flat)) > SEEN_HALF:
			continue
		var q := PhysicsRayQueryParameters3D.create(eye, eye + to)
		var skip: Array[RID] = []
		if p is CollisionObject3D:
			skip.append(p.get_rid())
		if n is CollisionObject3D:
			skip.append(n.get_rid())
		q.exclude = skip
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty() or not (hit.collider is StaticBody3D):
			return "player %d at %.0f m" % [i, flat.length()]
	return ""


@rpc("authority", "call_remote", "reliable")
func _people_census(eye: Vector3, t: float, anchors: Array) -> void:
	var c: Dictionary = main.far_crowd.census(eye, t, anchors)
	var hour := float(Rules.get_value("base:time_of_day", -1.0))
	print("HOURS guest: far crowd at %.2f: %d people, fingerprint %d" % [hour, c["people"], c["fingerprint"]])
	_people_answer.rpc_id(1, {"people": c["people"], "fingerprint": c["fingerprint"], "hour": "%.2f" % hour})


@rpc("any_peer", "call_remote", "reliable")
func _people_answer(c: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_census = c


@rpc("authority", "call_remote", "reliable")
func _people_end() -> void:
	_guest_done = true


func _people_guest() -> void:
	var t := 0.0
	while not _guest_done and t < 400.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _pause(0.5)
		t += 0.5
	print("HOURS guest: done after %.0f s" % t)
	get_tree().quit(0)


# --- T3: traffic by the hour (--hours=traffic) ------------------------------------------------

const RULE_CARS := 10
var _car_list: Array = []           # the script's traffic cars at the last look
var _cars_left := 0
var _cars_left_seen: Array = []
var _guest_cars := -1


func _traffic() -> void:
	if not multiplayer.is_server():
		await _people_guest()
		return
	var args := OS.get_cmdline_user_args()
	for b in ["--hours-flat", "--hours-free-in-view"]:
		if args.has(b):
			print("HOURS: the break: %s" % b)
	_read_text()
	var curve: Array = text.get("traffic", {}).get("cars", [])
	var most := int(Mods.rules.get("base:traffic", {}).get("max", 40))
	var ambient: Node = Hooks.get_node("base_ambient")
	var me: Node3D = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)       # (so what the host sends is the cars')
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:traffic", RULE_CARS)
	me.position = main.ground(Vector3(38, 1.0, 38))
	me.rotation.y = PI * 0.25
	main.city.refresh()
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _pause(0.5)
		waited += 0.5
	var guest_id := 0
	for id in multiplayer.get_peers():
		guest_id = id
	print("HOURS traffic: a guest %s after %.1f s (peer %d)" % ["joined" if guest_id != 0 else "did not join", waited, guest_id])

	# wanted
	var said: Array = []
	var right := true
	for h: float in [3.0, 8.0, 17.0, 13.0]:
		Rules.set_value("base:time_of_day", h)
		await _pause(1.1)
		var own := mini(roundi(RULE_CARS * _own(curve, h)), most)
		var got := int(ambient.stats.get("cars_by_hour", -1))
		right = right and got == own
		said.append("%02d:00 %d/%d (%d after the roads' room)" % [int(h), got, own, int(ambient.stats.get("cars_wanted", -1))])
	_verdict("traffic wanted", right and curve.size() > 0, "wanted by the script / summed from the file: " + ", ".join(said))

	# 13:00 settled, and what it costs the guest
	var at13 := await _settle(ambient, 40.0)
	var kb13 := await _sent(6.0, guest_id)
	print("HOURS traffic: 13:00, %d cars; the host sends the guest %.1f kB/s" % [at13, kb13])
	# 08:00, the rush
	Rules.set_value("base:time_of_day", 8.0)
	var at08 := await _settle(ambient, 50.0)
	var kb08 := await _sent(6.0, guest_id)
	var room := int(ambient.stats.get("cars_wanted", -1))
	_verdict("traffic rush", at08 > at13 and at13 >= RULE_CARS - 1,
		"%d cars near at 08:00 against %d at 13:00 (the script wants %d at 08:00; the roads near have room for %d)" % [at08, at13, int(ambient.stats.get("cars_by_hour", -1)), room])
	if guest_id != 0:
		_guest_cars = -1
		var host_sees := _cars_near(_guest_body())
		_traffic_count.rpc_id(guest_id)
		var t := 0.0
		while _guest_cars < 0 and t < 15.0:
			await _pause(0.25)
			t += 0.25
		_verdict("traffic guest", _guest_cars >= 0 and absi(_guest_cars - host_sees) <= 1 and _guest_cars >= at13,
			"at 08:00 the guest counts %d cars within 200 m of itself on its own machine, the host %d near the guest" % [_guest_cars, host_sees])
	else:
		_verdict("traffic guest", false, "no guest joined")
	var extra := at08 - at13
	var each := (kb08 - kb13) / maxf(1.0, extra)
	_verdict("traffic cost", guest_id != 0 and kb13 > 0.0 and extra >= 2 and each < 10.0,
		"the host sends the guest %.1f kB/s at 08:00 (%d cars) against %.1f at 13:00 (%d cars): %.1f kB/s more, %.2f for each of the %d more cars" % [kb08, at08, kb13, at13, kb08 - kb13, each, extra])

	# the rush ends (08:00 to 13:00 in about 10 s), then the night: nothing taken off in view
	_car_list = ambient.cars.map(func(c): return c["node"])
	Rules.set_value("base:day_length", 0.8)
	var run := 0.0
	while run < 20.0 and float(Rules.get_value("base:time_of_day", 8.0)) < 13.0:
		await _pause(0.1)
		run += 0.1
		_look_cars(ambient)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	var after := 0.0
	while ambient.cars.size() > int(ambient.stats.get("cars_by_hour", 0)) and after < 30.0:
		await _pause(0.1)
		after += 0.1
		_look_cars(ambient)
	print("HOURS traffic: the clock ran 08:00 to 13:00 in %.1f s; %d cars then, down to %d (wanted %d) %.1f s later" % [run, at08, ambient.cars.size(), int(ambient.stats.get("cars_by_hour", 0)), after])
	Rules.set_value("base:time_of_day", 3.0)
	var night := 0.0
	var own03 := mini(roundi(RULE_CARS * _own(curve, 3.0)), most)
	while ambient.cars.size() > own03 and night < 60.0:
		await _pause(0.1)
		night += 0.1
		_look_cars(ambient)
	for i in 30:
		await _pause(0.1)
		_look_cars(ambient)
	_verdict("traffic in view", _cars_left >= 4 and _cars_left_seen.is_empty(),
		"%d traffic cars watched leave, %d of them where a player could see them%s" % [_cars_left, _cars_left_seen.size(), "" if _cars_left_seen.is_empty() else ": " + ", ".join(_cars_left_seen.slice(0, 6))])
	_verdict("traffic night", ambient.cars.size() <= own03 + 1 and own03 >= 1 and own03 <= 4,
		"%d cars at 03:00 (wanted %d), %.1f s after the clock was set there" % [ambient.cars.size(), own03, night])
	_done = true
	if guest_id != 0:
		_people_end.rpc_id(guest_id)
	await _pause(0.5)
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


## Waits until the script's cars stop changing in number (or `most` seconds); returns how many.
func _settle(ambient: Node, most: float) -> int:
	var t := 0.0
	var last := -1
	var still := 0.0
	while t < most:
		await _pause(0.5)
		t += 0.5
		var n: int = ambient.cars.size()
		still = still + 0.5 if n == last and n >= int(ambient.stats.get("cars_wanted", 0)) else 0.0
		last = n
		if still >= 3.0:
			break
	return ambient.cars.size()


## A car that has left the script's list since the last look: was a player looking at it?
## (Its node is looked at as it was dropped, before any fade runs out.)
## A car freed out of sight is gone before the next look, so each is also watched as it leaves
## the tree; a car counts once, at whichever comes first.
func _look_cars(ambient: Node) -> void:
	var now: Array = ambient.cars.map(func(c): return c["node"])
	for n in now:
		if is_instance_valid(n) and not _watched.has(n):
			_watched[n] = true
			n.tree_exiting.connect(_car_gone.bind(n))
	for n in _car_list:
		if not now.has(n) and is_instance_valid(n):
			_car_gone(n)
	_car_list = now


var _cars_counted: Dictionary = {}


func _car_gone(n: Node) -> void:
	if _done or _cars_counted.has(n) or n.get("driver_id") != 0 or n.get("dead") == true:
		return
	_cars_counted[n] = true
	_cars_left += 1
	var seen := _seen(n)
	if seen != "":
		_cars_left_seen.append(seen)


func _guest_body() -> Node3D:
	for p: Node3D in main.players.get_children():
		if p != main.local_player():
			return p
	return null


## Cars with nobody driving within 200 m of `body`, on this machine.
func _cars_near(body: Node3D) -> int:
	if body == null:
		return -1
	var n := 0
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if int(v.get("driver_id") if v.get("driver_id") != null else 0) == 0 and v.global_position.distance_to(body.global_position) < 200.0:
			n += 1
	return n


@rpc("authority", "call_remote", "reliable")
func _traffic_count() -> void:
	var n := _cars_near(main.local_player())
	print("HOURS guest: %d cars within 200 m at %.2f" % [n, float(Rules.get_value("base:time_of_day", -1.0))])
	_traffic_answer.rpc_id(1, n)


@rpc("any_peer", "call_remote", "reliable")
func _traffic_answer(n: int) -> void:
	if multiplayer.is_server():
		_guest_cars = n


func _pause(s: float) -> void:
	await get_tree().create_timer(s).timeout


# --- step T7: cruisers among the traffic, and a patrol adopted ---------------------------------

## Is a unit for the host's player there: its vehicle within reach of them, or its crew out?
func _unit_there(police: Node, me: Node3D, dismounts_before: int) -> bool:
	if int(police.stats.get("dismounts", 0)) > dismounts_before:
		return true
	for u in police.units:
		if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(me.global_position) <= float(police.response.get("dismount_at", 14.0)) + 2.0:
			return true
	return false


## Waits (at most `most` s) until a unit is there; returns how long it took, or INF.
func _time_to_unit(police: Node, me: Node3D, most: float) -> float:
	var before := int(police.stats.get("dismounts", 0))
	var t := 0.0
	while t < most:
		await _pause(0.1)
		t += 0.1
		if _unit_there(police, me, before):
			return t
		if fmod(t + 0.001, 1.0) < 0.1:
			var where: Array = []
			for u in police.units:
				if is_instance_valid(u["node"]):
					where.append("%.1f m at %.1f m/s, in %d" % [u["node"].global_position.distance_to(me.global_position), u["node"].linear_velocity.length(), int(u["crew_in"])])
			print("HOURS police: %.0f s: %s" % [t, ", ".join(where)])
	return INF


## People (not in a car) within `r` of `at`.
func _people_near(at: Vector3, r: float, not_police: bool = false) -> int:
	var n := 0
	for body: Node3D in get_tree().get_nodes_in_group("npcs"):
		if not_police and is_instance_valid(body) and body.has_meta("police_unit"):
			continue
		if is_instance_valid(body) and not body.dead and body.global_position.distance_to(at) <= r:
			n += 1
	return n


## Stands the host's player 20 m to one side of `car`, on the ground, and breaks a window there
## (the vandalism event, nobody's thing). Returns the heat it added.
func _break_window_by(police: Node, me: Node3D, car: Node3D, side: float) -> Array:
	var right: Vector3 = car.global_transform.basis.x * Vector3(1, 0, 1)
	right = right.normalized() if right.length() > 0.01 else Vector3.RIGHT
	var spot: Vector3 = car.global_position + right * 20.0 * side
	me.global_position = main.ground(Vector3(spot.x, car.global_position.y + 1.0, spot.z))
	me.set("velocity", Vector3.ZERO)
	var d := me.global_position.distance_to(car.global_position)
	var people := _people_near(me.global_position, 25.0)
	var before := float(police.heat.get(1, 0.0))
	var pane := Node3D.new()          # (nobody's window: not spawned by a player; the hooks' mods want a thing)
	pane.name = "Window"
	main.add_child(pane)
	pane.global_position = me.global_position
	Hooks.emit("prop_broken", {"entity": pane, "cause": null, "by": 1})
	pane.queue_free()
	return [float(police.heat.get(1, 0.0)) - before, d, people]


func _police() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--hours-no-cruisers"):
		print("HOURS: the break: --hours-no-cruisers (the cruisers' curve ignored)")
	_read_text()
	var curve: Array = text.get("police", {}).get("cruisers", [])
	var ambient: Node = Hooks.get_node("base_ambient")
	var police: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	Rules.set_value("base:police", 1)
	Rules.set_value("base:pedestrians", 0)       # nobody about
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:traffic", RULE_CARS)
	me.position = main.ground(Vector3(38, 1.0, 38))
	main.city.refresh()

	# wanted: the whole part always, the part of one by the odds (the roll set here, to read both sides)
	var said: Array = []
	var right := curve.size() > 0
	for h: float in [0.0, 2.0, 13.0, 22.0]:
		Rules.set_value("base:time_of_day", h)
		var s := _own(curve, h)
		for roll: float in [0.0, 0.999]:
			ambient._patrol_roll = roll
			var own := int(floor(s)) + (1 if roll < s - floor(s) else 0)
			if not _own_shift(h).is_empty():       # (22:00 is a shift change, T8c: "units" fewer)
				own = maxi(0, own + int(text["police"]["shift"].get("units", 0)))
			var got: int = ambient.cruisers_wanted()
			right = right and got == own
			said.append("%02d:00 roll %.3f %d/%d" % [int(h), roll, got, own])
	_verdict("cruisers wanted", right, "wanted by the script / summed from the file's text: " + ", ".join(said))

	# a cruiser among the traffic at 02:00, the cars within the rule
	Rules.set_value("base:time_of_day", 2.0)
	ambient._patrol_roll = 0.0
	var t := 0.0
	while ambient.patrols().is_empty() and t < 60.0:
		await _pause(0.5)
		t += 0.5
	await _settle(ambient, 20.0)
	var patrols: Array = ambient.patrols()
	var cars_by_hour := int(ambient.stats.get("cars_by_hour", -1))
	var traffic: int = ambient.cars.filter(func(c): return not c.has("bus")).size()      # (Iteration 564: a bus on its route is not one of the hour's cars; ambient.gd counts it apart)
	_verdict("cruiser at 02:00", patrols.size() >= 1 and traffic <= cars_by_hour and cars_by_hour <= RULE_CARS,
		"%d patrol car(s) among %d traffic cars and %d bus(es) after %.1f s (the hour wants %d cars, the rule %d; %d sent, %d made room)" % [patrols.size(), traffic, ambient.cars.size() - traffic, t, cars_by_hour, RULE_CARS, int(ambient.stats.get("cruisers_sent", 0)), int(ambient.stats.get("made_room_for_patrol", 0))])

	# a window broken 20 m from the cruiser with nobody about: heat
	var t_adopt := INF
	if not patrols.is_empty():
		var car: Node3D = patrols[0]
		var got: Array = _break_window_by(police, me, car, 1.0)
		_verdict("seen by the cruiser", got[0] > 0.0 and got[1] <= 25.0 and got[2] == 0,
			"heat %+.1f for a window broken %.1f m from the cruiser with %d people within 25 m" % [got[0], got[1], got[2]])
		# the patrol is the first unit, from where it is
		t_adopt = await _time_to_unit(police, me, 40.0)
		print("HOURS police: adopted %d, a unit there after %.1f s; %s" % [int(police.stats.get("adopted", 0)), t_adopt, ", ".join(police.stats["when"].slice(-4))])
	else:
		_verdict("seen by the cruiser", false, "no cruiser to stand by")

	# the slate cleaned, the cruisers gone: the same window, nobody saw
	police.heat.clear()
	police._crime_at.clear()
	ambient.no_cruisers = true
	for p in ambient.patrols():
		ambient.let_go(p)
		p.queue_free()
	t = 0.0
	while not police.units.is_empty() and t < 15.0:
		await _pause(0.5)
		t += 0.5
	await _pause(0.5)
	var any_car: Node3D = null
	for c in ambient.cars:
		if is_instance_valid(c["node"]):
			any_car = c["node"]
	if any_car != null:
		var got: Array = _break_window_by(police, me, any_car, 1.0)
		var patrols_left := get_tree().get_nodes_in_group("patrols").size()
		_verdict("unseen with the cruiser gone", got[0] == 0.0 and got[2] == 0 and patrols_left == 0 and police.units.is_empty(),
			"heat %+.1f for a window broken %.1f m from an ordinary car, %d people within 25 m, %d patrols, %d units (%s)" % [got[0], got[1], got[2], patrols_left, police.units.size(), str(police.stats.get("last_unseen", ""))])
	else:
		_verdict("unseen with the cruiser gone", false, "no traffic car to stand by")

	# a unit sent, for the same level, with no patrol about
	police.heat.clear()
	police._crime_at.clear()
	await _pause(0.6)
	police.heat[1] = 1.5
	police._last_crime[1] = police._now()
	var adopted_before := int(police.stats.get("adopted", 0))
	var t_sent: float = await _time_to_unit(police, me, 60.0)
	_verdict("adopted sooner", t_adopt < t_sent and int(police.stats.get("adopted", 0)) == adopted_before and adopted_before >= 1,
		"the adopted patrol was there after %.1f s, a unit sent after %.1f s (%d adopted in all)" % [t_adopt, t_sent, int(police.stats.get("adopted", 0))])
	police.heat.clear()
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()
# --- step T8c: the shift change, and the roof lights at night (--hours=shift) ------------------

var _guest_lights: Dictionary = {}


## The tool's own reading of the file's text: is `hour` within a shift change?
func _own_shift(hour: float) -> Dictionary:
	var sh = text.get("police", {}).get("shift")
	if not (sh is Dictionary):
		return {}
	var h := fposmod(hour, 24.0)
	for at in sh.get("at", []):
		var a := float(at)
		var b := a + float(sh.get("lasts", 0.0))
		if (h >= a and h < b) or (b > 24.0 and h < b - 24.0):
			return sh
	return {}


## What one car's roof lights do over a second: its beacons, the lamps seen lit and dark, the glow.
func _lights_of(car: Node) -> Dictionary:
	var lit := 0
	var dark := 0
	var glow := 0
	for i in 20:
		await _pause(0.05)
		if not is_instance_valid(car):
			return {"gone": true}
		for l in car._lamps:
			if l.visible:
				lit += 1
			else:
				dark += 1
		if car.beacon_glowing():
			glow += 1
	return {"beacons": bool(car.beacons), "lit": lit, "dark": dark, "glow": glow, "flashing": dark > 0 and lit > 0}


@rpc("authority", "call_remote", "reliable")
func _lights_ask(paths: Array) -> void:
	var out := {}
	for path: String in paths:
		var car := get_node_or_null(path)
		out[path] = {"gone": true} if car == null else await _lights_of(car)
	print("HOURS guest: the roof lights: %s" % str(out))
	_lights_answer.rpc_id(1, out)


@rpc("any_peer", "call_remote", "reliable")
func _lights_answer(c: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_lights = c


func _clock(h: float) -> String:
	var m := roundi(fposmod(h, 24.0) * 60.0)
	return "%02d:%02d" % [m / 60, m % 60]


func _shift() -> void:
	if Vehicle.beacons_always:
		print("HOURS: the break: --beacons-always (every roof light flashing)")
	_read_text()
	var curve: Array = text.get("police", {}).get("cruisers", [])
	var sh: Dictionary = text.get("police", {}).get("shift", {})
	var ambient: Node = Hooks.get_node("base_ambient")
	var police: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	Rules.set_value("base:police", 1)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:traffic", RULE_CARS)
	Rules.set_value("base:time_of_day", 2.0)
	me.position = main.ground(Vector3(38, 1.0, 38))
	main.city.refresh()
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _pause(0.5)
		waited += 0.5
	var guest_id := 0
	for id in multiplayer.get_peers():
		guest_id = id
	print("HOURS shift: a guest %s after %.1f s (peer %d)" % ["joined" if guest_id != 0 else "did not join", waited, guest_id])

	# the units wanted either side of each change, against the file's text (the roll taking the part of one)
	var said: Array = []
	var right := not sh.is_empty() and not curve.is_empty()
	var by_hour := {}
	for at in sh.get("at", []):
		for h: float in [float(at) - 1.0 / 6.0, float(at) + 1.0 / 6.0]:
			Rules.set_value("base:time_of_day", h)
			ambient._patrol_roll = 0.0
			var s := _own(curve, h)
			var own := int(floor(s)) + (1 if 0.0 < s - floor(s) else 0)
			if not _own_shift(h).is_empty():
				own = maxi(0, own + int(sh.get("units", 0)))
			var got: int = ambient.cruisers_wanted()
			by_hour[h] = got
			right = right and got == own
			said.append("%s %d/%d" % [_clock(h), got, own])
	var first := float(sh.get("at", [6])[0])
	var in_shift := first + 1.0 / 6.0
	var fewer: bool = int(by_hour.get(in_shift, 99)) < int(by_hour.get(first - 1.0 / 6.0, -1))
	_verdict("shift wanted", right and fewer, "cruisers wanted by the script / from the file's text: %s (fewer at %s than at %s: %s)" % [", ".join(said), _clock(in_shift), _clock(first - 1.0 / 6.0), fewer])

	# a patrol at 02:00, driving the streets: no lights
	Rules.set_value("base:time_of_day", 2.0)
	ambient._patrol_roll = 0.0
	var t := 0.0
	while ambient.patrols().is_empty() and t < 60.0:
		await _pause(0.5)
		t += 0.5
	await _pause(1.0)
	var idle: Node3D = null if ambient.patrols().is_empty() else ambient.patrols()[0]
	var night: bool = Daylight.lamps
	var idle_seen: Dictionary = {"gone": true} if idle == null else await _lights_of(idle)
	_verdict("idle cruiser dark", idle != null and night and not idle_seen.get("beacons", true) and not idle_seen.get("flashing", true) and int(idle_seen.get("glow", 1)) == 0,
		"after %.1f s, a patrol driving the streets at 02:00 (night: %s): %s" % [t, night, str(idle_seen)])

	# a unit chasing the host's player at 02:00: lights flashing and glowing
	var chase: Node3D = null
	police.heat[1] = 1.5
	police._last_crime[1] = police._now()
	t = 0.0
	while t < 20.0 and chase == null:
		await _pause(0.5)
		t += 0.5
		for u in police.units:
			if is_instance_valid(u["node"]):
				chase = u["node"]
	var chase_seen: Dictionary = {"gone": true} if chase == null else await _lights_of(chase)
	_verdict("chasing cruiser lit", chase != null and chase_seen.get("beacons", false) and chase_seen.get("flashing", false) and int(chase_seen.get("glow", 0)) > 0,
		"a unit after the host's player at 02:00 (%s, after %.1f s): %s" % ["the patrol adopted" if chase != null and chase == idle else "sent", t, str(chase_seen)])
	# a cruiser driving ordinarily the same night, while the other chases (put out now: the patrol may be the one adopted)
	var spare: Node3D = main.spawn_entity({"id": ambient.PATROL_CAR, "xform": Transform3D(Basis(), main.ground(me.global_position + Vector3(8, 0.5, 0))), "transient": true})
	if spare:
		spare.autopilot = true
	await _pause(1.0)
	var spare_seen: Dictionary = {"gone": true} if spare == null else await _lights_of(spare)
	_verdict("idle beside the chase", spare != null and not spare_seen.get("beacons", true) and not spare_seen.get("flashing", true) and int(spare_seen.get("glow", 1)) == 0,
		"a cruiser driving ordinarily at 02:00 while another chases: %s" % str(spare_seen))

	# what a guest sees of the two, on its own machine
	if guest_id != 0 and chase != null and spare != null:
		_guest_lights = {}
		var paths := [str(chase.get_path()), str(spare.get_path())]
		await _pause(1.0)
		_lights_ask.rpc_id(guest_id, paths)
		t = 0.0
		while _guest_lights.is_empty() and t < 15.0:
			await _pause(0.5)
			t += 0.5
		var g_chase: Dictionary = _guest_lights.get(paths[0], {})
		var g_spare: Dictionary = _guest_lights.get(paths[1], {})
		_verdict("lights guest", g_chase.get("flashing", false) and int(g_chase.get("glow", 0)) > 0 and not g_spare.get("flashing", true) and int(g_spare.get("glow", 1)) == 0,
			"on the guest's machine, the chasing unit %s, the idle cruiser %s" % [str(g_chase), str(g_spare)])
	elif guest_id != 0:
		_verdict("lights guest", false, "no chase or no idle cruiser to show the guest")

	# the response in the shift: its units further apart (and a unit short, never below one)
	Rules.set_value("base:time_of_day", in_shift)
	police.heat[1] = 1.5
	police._last_crime[1] = police._now()
	await _pause(1.5)
	var every_in := float(police.stats.get("shift_every", -1.0))
	Rules.set_value("base:time_of_day", 2.0)
	police.heat[1] = 1.5
	police._last_crime[1] = police._now()
	await _pause(1.5)
	var every_out := float(police.stats.get("shift_every", -1.0))
	var base_every := float(police.response.get("reinforce_every", 5.0))
	_verdict("shift response", is_equal_approx(every_out, base_every) and is_equal_approx(every_in, base_every * maxf(1.0, float(sh.get("reinforce", 1.0)))),
		"seconds between a response's units at %s %.1f, at 02:00 %.1f (police/response.json %.1f, the shift's reinforce %.1f)" % [_clock(in_shift), every_in, every_out, base_every, float(sh.get("reinforce", 1.0))])
	police.heat.clear()
	police._crime_at.clear()
	if is_instance_valid(spare):
		spare.queue_free()

	# the patrols go off the road for the change: one out at 02:00; at the change none wanted, and it goes
	t = 0.0
	while not police.units.is_empty() and t < 15.0:
		await _pause(0.5)
		t += 0.5
	ambient._patrol_roll = 0.0
	t = 0.0
	while ambient.patrols().is_empty() and t < 60.0:
		await _pause(0.5)
		t += 0.5
	var before: int = ambient.patrols().size()
	Rules.set_value("base:time_of_day", in_shift)
	t = 0.0
	while not ambient.patrols().is_empty() and t < 60.0:
		await _pause(0.5)
		t += 0.5
	_verdict("patrols off duty", before >= 1 and ambient.patrols().is_empty() and ambient.cruisers_wanted() == 0,
		"%d patrol(s) at 02:00; at %s none left after %.1f s (%d taken off, %d wanted)" % [before, _clock(in_shift), t, int(ambient.stats.get("patrols_off_duty", 0)), ambient.cruisers_wanted()])

	if guest_id != 0:
		_people_end.rpc_id(guest_id)
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


# --- step T4: where people are (the draw and the evening) --------------------------------------

const SHOPS := ["base:shops", "base:retail", "base:stanehollow_shops"]
const OFFICES := ["base:offices", "base:town_hall"]
const PUB := "base:stanehollow_pub"


func _wait(seconds: float) -> void:
	var until := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < until:
		await get_tree().physics_frame


func _kind(cell: Variant) -> String:
	if cell == null:
		return ""
	return str(main.city.cells.get(cell, {}).get("block_id", ""))


func _where() -> void:
	var city: Node = main.city
	var ambient: Node = Hooks.get_node("base_ambient")
	var people: Node = Hooks.get_node("base_people")
	ambient.draw_ignored = OS.get_cmdline_user_args().has("--hours-nodraw")
	if ambient.draw_ignored:
		print("HOURS: the break: pavements picked at random (the draw ignored)")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	people._census()

	# draw: the table as written
	var draw: Dictionary = text.get("people", {}).get("draw", {})
	var bad: Array = []
	var blocks := Mods.dir_of("base").path_join("blocks")
	for kind: String in draw:
		if kind != "else":
			var f := blocks.path_join(kind.get_slice(":", 1))
			if not FileAccess.file_exists(f + ".json") and not FileAccess.file_exists(f + ".tscn"):
				bad.append("no block " + kind)
		var v = draw[kind]
		if not (v is Array) or v.is_empty():
			bad.append("%s is not a curve" % kind)
			continue
		var last := -1.0
		for p in v:
			if not (p is Array and p.size() == 2 and float(p[0]) > last and float(p[0]) < 24.0 and float(p[1]) >= 0.0):
				bad.append("%s: %s" % [kind, p])
			else:
				last = float(p[0])
	_verdict("draw", bad.is_empty() and draw.size() >= 5 and draw.has("else"),
		"%d kinds and else; shops at 13:00 %.2f, at 20:00 %.2f; houses %.2f, %.2f%s" % [draw.size() - int(draw.has("else")),
		_own(draw.get("base:shops", [[0, 1]]), 13.0), _own(draw.get("base:shops", [[0, 1]]), 20.0),
		_own(draw.get("base:houses", [[0, 1]]), 13.0), _own(draw.get("base:houses", [[0, 1]]), 20.0), "" if bad.is_empty() else "; " + "; ".join(bad)])

	# night: nobody at an office at 03:00
	var all: Array = People.everyone()
	var office_3 := 0
	var office_13 := 0
	for who in all:
		if OFFICES.has(_kind(People.place(who, 3.0))):
			office_3 += 1
		if OFFICES.has(_kind(People.place(who, 13.0))):
			office_13 += 1
	_verdict("night", office_3 == 0 and office_13 > 0, "of %d residents, %d are at an office at 03:00 (%d at 13:00)" % [all.size(), office_3, office_13])

	# evenings: the shares, from the file's own text, and each place of the pastime's kinds
	var ev_path := Mods.dir_of("base").path_join("people").path_join("evenings.json")
	var ev_text = JSON.parse_string(FileAccess.get_file_as_string(ev_path))
	var pastimes: Array = ev_text.get("evenings", []) if ev_text is Dictionary else []
	var total := 0
	var at_of: Dictionary = {}
	var near_only := 0               # pastimes marked "only_near" (P35): held only near their blocks, judged apart
	for e: Dictionary in pastimes:
		at_of[str(e["name"])] = e.get("at", [])
		if bool(e.get("only_near", false)):
			near_only += 1
		else:
			total += int(e.get("share", 1))
	var counts: Dictionary = {}
	var wrong_kind: Array = []
	for who in all:
		var d: Dictionary = People.describe(who)
		counts[d["evening"]] = int(counts.get(d["evening"], 0)) + 1
		var kinds: Array = at_of.get(d["evening"], [])
		if kinds.is_empty() != (d["evening_at"] == null) or (d["evening_at"] != null and not kinds.has(_kind(d["evening_at"]))):
			if wrong_kind.size() < 4:
				wrong_kind.append("%s: %s at %s" % [d["name"], d["evening"], d["evening_at"]])
			else:
				wrong_kind.append("")
	var worst := 0.0
	var said: Array = []
	var held_plain := 0
	for e: Dictionary in pastimes:
		var got := int(counts.get(str(e["name"]), 0))
		if bool(e.get("only_near", false)):
			said.append("%s %d (only near)" % [e["name"], got])
			continue
		if got > 0:
			held_plain += 1
		var expect: float = all.size() * float(e.get("share", 1)) / maxf(total, 1.0)
		said.append("%s %d (%.0f)" % [e["name"], got, expect])
		if expect >= 40.0:
			worst = maxf(worst, absf(got - expect) / expect)
	_verdict("evenings", pastimes.size() >= 2 and held_plain == pastimes.size() - near_only and worst < 0.25 and wrong_kind.is_empty(),
		"%s; farthest from its share by %.0f%%; %d at a place not of their pastime's kinds%s" % [", ".join(said), worst * 100.0, wrong_kind.size(),
		"" if wrong_kind.is_empty() else " (" + ", ".join(wrong_kind.slice(0, 4)) + ")"])

	# pub: at 20:00 the pub's people are at the pub's blocks
	var pub_name := ""
	for e: Dictionary in pastimes:
		if bool(e.get("drinks", false)):
			pub_name = str(e["name"])
	var pub_kinds: Array = at_of.get(pub_name, [])
	var goers := 0
	var at_pub := 0
	var at_pub_block := 0
	var at_work := 0
	var astray := 0
	var cell_count: Dictionary = {}
	for who in all:
		var d: Dictionary = People.describe(who)
		if d["evening"] != pub_name:
			continue
		if People.in_hours(d["hours"], 20.0):
			at_work += int(People.place(who, 20.0) == d["work"])
			continue
		goers += 1
		var c: Variant = People.place(who, 20.0)
		if c != null and c == d["evening_at"] and pub_kinds.has(_kind(c)):
			at_pub += 1
			cell_count[c] = int(cell_count.get(c, 0)) + 1
			if _kind(c) == PUB:
				at_pub_block += 1
		else:
			astray += 1
	# (The pub itself: only somebody who lives within the jobs' reach of it goes there. On a map
	# where nobody does, its stand-ins, the shops, have its people; the verdict says so.)
	var pubs := 0
	var neighbours := 0
	for c: Vector2i in city.cells:
		if _kind(c) != PUB:
			continue
		pubs += 1
		for h: Vector2i in People.home_cells():
			if maxi(absi(h.x - c.x), absi(h.y - c.y)) <= People.reach:
				neighbours += People.residents_of(h)
	var pub_said := "not on this map" if pubs == 0 else ("%d people live within %d blocks of it" % [neighbours, People.reach])
	_verdict("pub", goers > 0 and astray == 0 and (at_pub_block > 0 or neighbours == 0),
		"%d go to %s and are free at 20:00: %d are at a block of its kinds (%d at %s itself: %s), %d elsewhere; %d more are behind a bar or at work" % [
		goers, pub_name, at_pub, at_pub_block, PUB, pub_said, astray, at_work])

	# haunts: who_for on the busiest pub block at 20:00 finds somebody whose place it is
	var busiest: Variant = null
	for c in cell_count:
		if busiest == null or cell_count[c] > cell_count[busiest]:
			busiest = c
	Rules.set_value("base:time_of_day", 20.0)
	var asked := 0
	var theirs := 0
	var goer_found := 0
	if busiest != null:
		for i in 20:
			var who: int = people.who_for(busiest)
			asked += 1
			if who > 0 and People.place(who, 20.0) == busiest:
				theirs += 1
				goer_found += int(People.describe(who)["evening"] == pub_name)
	_verdict("haunts", busiest != null and theirs == asked and goer_found > 0,
		"asked who walks %s (a %s block, %d pub-goers' evening) at 20:00 %d times: %d are placed there, %d of them pub-goers" % [
		busiest, _kind(busiest), int(cell_count.get(busiest, 0)), asked, theirs, goer_found])

	await _streets(city, ambient)

	print("HOURS census: %d residents, fingerprint %d" % [all.size(), People.fingerprint()])
	ambient.draw_ignored = false


## Stand the player where home pavements outnumber shop pavements and count where the walkers
## put out land, at 13:00 and at 20:00.
func _streets(city: Node, ambient: Node) -> void:
	var homes: Array = []
	for k in People.homes:
		if int(People.homes[k]) > 0:
			homes.append(k)
	# Corners (where four blocks meet) by how many shop and home blocks touch them, nearest first.
	var corners: Array = []
	for c: Vector2i in city.cells:
		if absi(c.x) > 12 or absi(c.y) > 12:
			continue
		var s := 0
		var h := 0
		for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			var k := _kind(c + o)
			s += int(SHOPS.has(k))
			h += int(homes.has(k))
		if s >= 1 and h > s:
			corners.append([c, c.length_squared()])
	corners.sort_custom(func(a, b): return a[1] < b[1])
	var me: Node3D = main.local_player()
	var cs: float = float(city.cell_size)
	var stood: Variant = null
	var best := 0.0
	var best_at := Vector3.ZERO
	var best_counts: Array = [0, 0]
	var loops_h := 0
	var loops_s := 0
	for cand in corners.slice(0, 10):
		var c: Vector2i = cand[0]
		var at: Vector3 = main.ground(Vector3((c.x + 0.5) * cs, 1.0, (c.y + 0.5) * cs))
		me.position = at
		city.refresh()
		for t in 40:
			await _wait(0.25)
			var ready := true
			for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				ready = ready and city.is_loaded(c + o)
			if ready:
				break
		await _wait(1.0)
		# How likely a pick of each loop is to be taken here: ambient.gd's _put_walker takes a
		# segment at random and a point along it, and keeps it if it is 10 to WALKER_FAR metres
		# from the player. Summed by kind, that is what picking at random would give.
		loops_h = 0
		loops_s = 0
		var take_h := 0.0
		var take_s := 0.0
		for loop: Array in city.pavement_loops():
			var k := _kind(city.cell_of(loop[0]))
			if not homes.has(k) and not SHOPS.has(k):
				continue
			var taken := 0.0
			for i in loop.size():
				for step in 8:
					var p: Vector3 = loop[i].lerp(loop[(i + 1) % loop.size()], (step + 0.5) / 8.0)
					var d := Vector2(p.x - at.x, p.z - at.z).length()
					taken += 1.0 if d >= 10.0 and d <= ambient.WALKER_FAR else 0.0
			taken /= loop.size() * 8.0
			if taken <= 0.0:
				continue
			if homes.has(k):
				loops_h += 1
				take_h += taken
			else:
				loops_s += 1
				take_s += taken
		var ratio := take_h / maxf(take_s, 0.001)
		print("HOURS streets: tried the corner by %s: %d home pavements, %d shop pavements within %.0f m; at random the homes would get %.2f times the shops' walkers" % [c, loops_h, loops_s, ambient.WALKER_FAR, ratio])
		# (The homes must win at random, so the 13:00 verdict is the draw's doing; and by less
		# than the draw gives the shops at 13:00 (about three times), so the draw can turn it.
		# Best is about 1.7, as far from losing one way as the other: stop at one near it.)
		if loops_s >= 2 and ratio >= 1.25 and ratio <= 2.4 and (stood == null or absf(ratio - 1.7) < absf(best - 1.7)):
			stood = c
			best = ratio
			best_at = at
			best_counts = [loops_h, loops_s]
		if stood != null and absf(best - 1.7) < 0.25:
			break
	if stood != null and me.position.distance_to(best_at) > 1.0:
		me.position = best_at
		city.refresh()
		await _wait(4.0)
	loops_h = int(best_counts[0])
	loops_s = int(best_counts[1])
	var got: Dictionary = {}
	# (Three fills at each hour, some 180 walkers, so that chance alone does not swing a verdict:
	# one fill of some 60 lost to the homes about one time in a hundred.)
	for hour in [13.0, 20.0]:
		var h := 0
		var s := 0
		var other := 0
		var put := 0
		for fill in 3:
			for w in ambient.walkers:
				if is_instance_valid(w["node"]):
					w["node"].queue_free()
			ambient.walkers.clear()
			await get_tree().physics_frame
			ambient._settling = 6
			var want := int(Rules.get_value("base:pedestrians", 0))
			for t in 30:
				Rules.set_value("base:time_of_day", hour)
				await _wait(0.5)
				if ambient.walkers.size() >= want:
					break
			Rules.set_value("base:time_of_day", hour)
			for w in ambient.walkers:
				var k := _kind(city.cell_of(w["from"]))
				if homes.has(k):
					h += 1
				elif SHOPS.has(k):
					s += 1
				else:
					other += 1
			put += ambient.walkers.size()
		got[hour] = [s, h, other]
		print("HOURS streets: at %02d:00, %d walkers put out in three fills: %d on shop pavements, %d on home pavements, %d elsewhere" % [int(hour), put, s, h, other])
	var g13: Array = got.get(13.0, [0, 0, 0])
	var g20: Array = got.get(20.0, [0, 0, 0])
	_verdict("streets", stood != null and g13[0] > g13[1] and g20[1] > g20[0],
		"stood by %s (%d home pavements, %d shop pavements near; at random the homes would get %.2f times the shops' walkers); 13:00: %d on shops' pavements, %d on homes'; 20:00: %d on shops', %d on homes'" % [
		stood, loops_h, loops_s, best, g13[0], g13[1], g20[0], g20[1]])


# --- step T6: the drunk (--hours=drunk) -------------------------------------------------------

## The tool's own rule, from manners.json's text: the manner somebody is in at `hour`, or "".
func _own_manner(who: int, hour: float, file: Dictionary) -> String:
	var d := People.describe(who)
	if not d["resident"]:
		return ""
	var names: Array = file.get("manners", {}).keys()
	names.sort()
	for mname in names:
		var w: Dictionary = file["manners"][mname].get("who", {})
		if bool(w.get("drinks", false)) and not bool(d["drinks"]):
			continue
		var a := fposmod(float(w["hours"][0]), 24.0)
		var b := fposmod(float(w["hours"][1]), 24.0)
		var h := fposmod(hour, 24.0)
		var inside := (h >= a and h < b) if a < b else (h >= a or h < b)
		if inside and Figure.number_for(who, "manner " + str(mname)) % 1000 < int(float(w.get("share", 1.0)) * 1000.0):
			return str(mname)
	return ""


func _clear_walkers(ambient: Node) -> void:
	for w in ambient.walkers:
		if is_instance_valid(w["node"]):
			w["node"].queue_free()
	ambient.walkers.clear()


## How far `p` is from the nearest leg of `path` (flat), in metres.
func _off_path(p: Vector3, path: Array) -> float:
	var best := INF
	var q := Vector2(p.x, p.z)
	for i in path.size():
		var a := Vector2(path[i].x, path[i].z)
		var b := Vector2(path[(i + 1) % path.size()].x, path[(i + 1) % path.size()].z)
		var ab := b - a
		var k := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		best = minf(best, q.distance_to(a + ab * k))
	return best


## tools/walkabout.gd's rule: within 4 m of a road's middle line, 13 m or more from a junction.
func _in_the_road(city: Node, p: Vector3) -> bool:
	var r: Dictionary = city.on_road(p)
	if r.is_empty() or float(r["off"]) > 4.0:
		return false
	var flat := Vector2(p.x, p.z)
	for j in r["ends"]:
		if flat.distance_to(city.corner_flat(j)) < 13.0:
			return false
	return absf(float(r["point"].y) - p.y) < 3.0


var _guest_drunks: Dictionary = {}


@rpc("authority", "call_remote", "reliable")
func _drunk_count() -> void:
	var n := 0
	var leaning := 0
	for npc in get_tree().get_nodes_in_group("npcs"):
		if str(npc.get("manner")) == "drunk":
			n += 1
			if npc.figure != null and absf(npc.figure.rotation.z) > 0.03:
				leaning += 1
	print("HOURS guest: %d walkers with the manner, %d leaning" % [n, leaning])
	_drunk_answer.rpc_id(1, {"drunk": n, "leaning": leaning})


@rpc("any_peer", "call_remote", "reliable")
func _drunk_answer(c: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_drunks = c


func _drunk() -> void:
	var city: Node = main.city
	var ambient: Node = Hooks.get_node("base_ambient")
	var people: Node = Hooks.get_node("base_people")
	var me: Node3D = main.local_player()
	People.manners_ignored = OS.get_cmdline_user_args().has("--hours-nomanner")
	if People.manners_ignored:
		print("HOURS: the break: the manner never applied")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:pedestrians", RULE_PEOPLE)
	people._census()
	var file: Variant = JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join("people/manners.json")))
	if not (file is Dictionary):
		file = {}
	var drunk_speed := float(file.get("manners", {}).get("drunk", {}).get("speed", 1.0))

	# manner: the reader against the tool's own rule
	var all: Array = People.everyone()
	var wrong := 0
	var at_night: Array = []
	var by_day := 0
	var drinkers := 0
	for who in all:
		var own := _own_manner(who, 23.5, file)
		if own != People.manner(who, 23.5) or _own_manner(who, 13.0, file) != People.manner(who, 13.0):
			wrong += 1
		if own == "drunk":
			at_night.append(who)
		if People.manner(who, 13.0) != "":
			by_day += 1
		drinkers += int(bool(People.describe(who)["drinks"]))
	_verdict("drunk manner", wrong == 0 and at_night.size() > 0 and by_day == 0,
		"of %d residents (%d who drink), %d drunk at 23:30 by this tool's rule, %d where the reader differs; %d in a manner at 13:00" % [all.size(), drinkers, at_night.size(), wrong, by_day])

	# pub: the block with the most of them at 23:30, the player by it
	var count: Dictionary = {}
	for who in at_night:
		var c: Variant = People.place(who, 23.5)
		if c != null:
			count[c] = int(count.get(c, 0)) + 1
	var pub: Variant = null
	var cs: float = float(city.cell_size)
	for c in count:
		if absi(c.x) <= 14 and absi(c.y) <= 14 and (pub == null or int(count[c]) > int(count[pub])):
			pub = c
	if pub == null:
		var ranked: Array = []
		for c in People.everyone().map(func(w): return People.describe(w)["evening_at"]):
			if c != null and not ranked.has(c):
				ranked.append(c)
		pub = ranked[0] if not ranked.is_empty() else Vector2i(0, 0)
		print("HOURS drunk: nobody by any block at 23:30; standing by %s, a pub-goers' block" % [pub])
	var at: Vector3 = main.ground(Vector3((pub.x + 1.0) * cs, 1.0, (pub.y + 1.0) * cs))
	me.position = at + Vector3.UP
	city.refresh()
	for t in 60:
		await _wait(0.25)
		if city.is_loaded(pub):
			break
	await _wait(2.0)
	print("HOURS drunk: by %s (%s), where %d are drunk at 23:30" % [pub, _kind(pub), int(count.get(pub, 0))])
	var got: Dictionary = {}
	for hour in [23.5, 13.0]:
		var drunk := 0
		var put := 0
		# (Five fills at 23:30: three gave 1 to 8 of them in seven runs, some 4 on average, so
		# none at all about one run in fifty by chance; five, about one in seven hundred.)
		for fill in (5 if hour == 23.5 else 3):
			_clear_walkers(ambient)
			await get_tree().physics_frame
			ambient._settling = 6
			for t in 30:
				Rules.set_value("base:time_of_day", hour)
				await _wait(0.5)
				if t > 4 and ambient.walkers.size() >= int(ambient.stats.get("walkers_wanted", RULE_PEOPLE)):
					break
			for w in ambient.walkers:
				if is_instance_valid(w["node"]) and str(w["node"].manner) == "drunk":
					drunk += 1
			put += ambient.walkers.size()
		got[hour] = [drunk, put]
		print("HOURS drunk: at %05.2f, %d walkers put out in %s fills, %d with the manner" % [hour, put, "five" if hour == 23.5 else "three", drunk])
	_verdict("drunk pub", int(got[23.5][0]) >= 1 and int(got[13.0][0]) == 0 and int(got[13.0][1]) > 0,
		"by %s at 23:30: %d of %d walkers drunk; at 13:00: %d of %d" % [pub, got[23.5][0], got[23.5][1], got[13.0][0], got[13.0][1]])

	# walk: six of them on the block's pavements, watched
	Rules.set_value("base:time_of_day", 23.5)
	Rules.set_value("base:pedestrians", 0)
	_clear_walkers(ambient)
	await get_tree().physics_frame
	# (The block's own pavements: a loop with a point in it; with none, any within 60 m. Taken out
	# of ambient.gd's list once out, so it neither counts them nor takes them off.)
	var loops: Array = city.pavement_loops().filter(func(l): return l.any(func(q): return city.cell_of(q) == pub))
	if loops.is_empty():
		loops = city.pavement_loops().filter(func(l): return l.any(func(q): return Vector2(q.x - at.x, q.z - at.z).length() < 60.0))
	print("HOURS drunk: %d pavements by %s to put them on" % [loops.size(), pub])
	var kinds: Array = ambient._ids("npc")
	# (The sober first, alone on those pavements for 15 s; then the drunk, alone, 25 s. Watched
	# together, a sober walker held up behind a drunk standing still strayed as far as the drunk.)
	var sober: Array = []
	var tries := 0
	while sober.size() < 6 and tries < 100 and not loops.is_empty():
		tries += 1
		if ambient._put_walker(main, city, loops.pick_random(), [me.global_position], kinds, 0.0, null, 0):
			sober.append(ambient.walkers.pop_back()["node"])
	var marks: Dictionary = {}
	for n in sober:
		marks[n] = {"max_off": 0.0, "off_sum": 0.0, "moving": 0, "still": 0, "road": 0, "walked": n.walked}
	await _watch_walk(city, marks, 15.0)
	var sober_off: Array = []
	for n in sober:
		if is_instance_valid(n) and int(marks[n]["moving"]) > 0:
			sober_off.append("%.2f" % (float(marks[n]["off_sum"]) / float(marks[n]["moving"])))
	for n in sober:
		if is_instance_valid(n):
			marks.erase(n)
			n.queue_free()
	await get_tree().physics_frame
	var mine: Array = []
	tries = 0
	var queue: Array = at_night.filter(func(w): return People.place(w, 23.5) == pub)
	while mine.size() < 6 and tries < 200 and not loops.is_empty() and not queue.is_empty():
		var who: int = queue[tries % queue.size()]
		tries += 1
		if people.out.has(who) and is_instance_valid(people.out[who]):
			continue
		if ambient._put_walker(main, city, loops.pick_random(), [me.global_position], kinds, 0.0, people, who):
			mine.append(ambient.walkers.pop_back()["node"])
	for n in mine:
		marks[n] = {"max_off": 0.0, "off_sum": 0.0, "moving": 0, "still": 0, "road": 0, "walked": n.walked}
	var t := 25.0
	await _watch_walk(city, marks, t)
	var slow := 0
	var swayed := 0
	var stood := 0
	var road := 0
	var said: Array = []
	var live: Array = mine.filter(func(n): return is_instance_valid(n))
	for n in live:
		var m: Dictionary = marks[n]
		var speed: float = (n.walked - float(m["walked"])) / t
		var sober_pace: float = n.walk_speed / maxf(0.01, drunk_speed) if n.manner == "drunk" else n.walk_speed
		slow += int(speed < sober_pace * 0.85)
		var mean_off: float = float(m["off_sum"]) / maxf(1.0, float(m["moving"]))
		m["mean_off"] = mean_off
		stood += int(int(m["still"]) >= 2)
		road += int(m["road"])
		said.append("%s %.2f m/s (sober %.2f), on average %.2f m off their line walking (at most %.2f), still %d, road %d" % [n.manner if n.manner != "" else "-", speed, sober_pace, mean_off, m["max_off"], m["still"], m["road"]])
	# (Off their line: on average, while walking, over 0.35 m and over 1.5 times the median of the
	# sober walkers' averages beside them. The most off at any look does not tell them apart: a
	# sober walker rounding a corner or somebody in the way strays a metre for a moment; and one
	# sober walker held up behind a drunk standing still can stray 0.7 m on average, so the median.)
	var avgs: Array = sober_off.map(func(x): return float(x))
	avgs.sort()
	var sober_mean: float = (float(avgs[(avgs.size() - 1) / 2]) + float(avgs[avgs.size() / 2])) * 0.5 if not avgs.is_empty() else 0.0
	for n in live:
		swayed += int(float(marks[n]["mean_off"]) > maxf(0.35, sober_mean * 1.5))
	var drunk_now := live.filter(func(n): return n.manner == "drunk").size()
	_verdict("drunk walk", live.size() >= 3 and drunk_now == live.size() and slow == live.size() and swayed == live.size() and stood * 2 >= live.size() and road == 0,
		"%d put out, %d with the manner: %d slower, %d off their line, %d stood still, %d looks in the road (sober walkers by them, on average off their line: %s, median %.2f): %s" % [
		live.size(), drunk_now, slow, swayed, stood, road, ", ".join(sober_off), sober_mean, "; ".join(said)])

	# guest: as many with the manner, leaning
	var guest_id := 0
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 40.0:
		await _pause(0.5)
		waited += 0.5
	for id in multiplayer.get_peers():
		guest_id = id
	if guest_id != 0:
		await _pause(4.0)
		_drunk_count.rpc_id(guest_id)
		var w2 := 0.0
		while _guest_drunks.is_empty() and w2 < 15.0:
			await _pause(0.5)
			w2 += 0.5
		var host_n := get_tree().get_nodes_in_group("npcs").filter(func(n): return str(n.get("manner")) == "drunk").size()
		_verdict("drunk guest", host_n > 0 and int(_guest_drunks.get("drunk", -1)) == host_n and int(_guest_drunks.get("leaning", -1)) == host_n,
			"the host has %d walkers with the manner; the guest %s" % [host_n, ("%d, %d leaning" % [_guest_drunks["drunk"], _guest_drunks["leaning"]]) if not _guest_drunks.is_empty() else "did not answer"])
		_people_end.rpc_id(guest_id)
	else:
		print("HOURS drunk: no guest joined in 40 s; the guest verdict not taken")

	# shot: one of them and their 13:00 self, side by side (20 m apart, nobody else about)
	_clear_walkers(ambient)
	for n in mine + sober:
		if is_instance_valid(n):
			n.queue_free()
	var shot_ok := false
	var shot_said := "no drunk whose sober self runs from a shot"
	var spot: Vector3 = main.ground(at) + Vector3.UP * 0.95
	for who in at_night.slice(0, 40):
		var d1 := {"id": kinds[who % kinds.size()], "transient": true, "pick": who, "xform": Transform3D(Basis(), spot + Vector3(-10, 0, 0)), "path": [spot + Vector3(-10, 0, 0)]}
		var d2 := {"id": kinds[who % kinds.size()], "transient": true, "pick": who, "xform": Transform3D(Basis(), spot + Vector3(10, 0, 0)), "path": [spot + Vector3(10, 0, 0)]}
		d2.merge(people.spawn_data(who))
		var day: Node = main.spawn_entity(d1)
		var night: Node = main.spawn_entity(d2)
		await _wait(0.3)
		if day == null or night == null:
			continue
		var ok_pair: bool = day.flees and day.nerve < 0.85
		if ok_pair:
			var radius := 30.0
			var away: float = radius * (1.5 - float(day.nerve) - 0.12)
			var p0: Vector3 = night.global_position
			day.hear_shot(day.global_position + Vector3(0, 0, away), radius, 0)
			night.hear_shot(night.global_position + Vector3(0, 0, away), radius, 0)
			await _wait(1.5)
			var moved := Vector2(night.global_position.x - p0.x, night.global_position.z - p0.z).length()
			shot_ok = day.scared > 0.0 and night.scared <= 0.0 and moved < 1.0 and night.manner == "drunk"
			shot_said = "person %d: at 13:00 nerve %.2f, %s; drunk (manner '%s') nerve %.2f, %s, moved %.2f m in 1.5 s (a shot %.1f m off, heard to %.0f m)" % [
				who, day.nerve, "runs" if day.scared > 0.0 else "stays", night.manner, night.nerve, "runs" if night.scared > 0.0 else "stays", moved, away, radius]
		day.queue_free()
		night.queue_free()
		if ok_pair:
			break
	_verdict("drunk shot", shot_ok, shot_said)
	People.manners_ignored = false


## Watch walkers twice a second for `secs`: how far off their line while walking, how often
## still, how often in the road (tools/walkabout.gd's rule). Into `marks`, per body.
func _watch_walk(city: Node, marks: Dictionary, secs: float) -> void:
	var t := 0.0
	while t < secs:
		await _wait(0.5)
		t += 0.5
		for n in marks:
			if not is_instance_valid(n) or n.is_queued_for_deletion():
				continue
			var m: Dictionary = marks[n]
			var off := _off_path(n.global_position, n.path)
			if t > 2.0:
				m["max_off"] = maxf(m["max_off"], off)
			if Vector2(n.linear_velocity.x, n.linear_velocity.z).length() < 0.1:
				m["still"] += 1
			elif t > 2.0:
				m["off_sum"] += off
				m["moving"] += 1
			if _in_the_road(city, n.global_position):
				m["road"] += 1


# --- step T8b: a keeper in a shop, breaking in, and the bell (--hours=keeper) ------------------

var _kplace: Dictionary = {}        # {key, block, building, trade, aside: [x, y, z], out: [x, z]}
var _kn := 0
var _kfrom_guest: Dictionary = {}


## Who (people not dead) are within `r` of `at`, by name, keeper or not, and how far.
func _who_near(at: Vector3, r: float) -> String:
	var out: Array = []
	for body: Node3D in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(body) and not body.dead and body.global_position.distance_to(at) <= r:
			out.append("%s %.1f m%s" % [body.name, body.global_position.distance_to(at), " (keeper)" if body.has_meta("keeper") else ""])
	return ", ".join(out)


## The nearest shop with a door to the spawn, from the blocks' records (host).
func _keeper_place(keeper: Node) -> Dictionary:
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector2(float(s[0]), float(s[2]))
	var cs: float = main.city.cell_size
	var best := {}
	var best_d := INF
	for k: Vector2i in main.city.cells:
		var cell: Dictionary = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if not keeper.places.has(block_id) or Vector2(k.x * cs, k.y * cs).distance_to(spawn) > 1500.0:
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			if keeper.trade_of(block_id, b) != "shop":
				continue
			var p: Array = b["pos"]
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			var list: Array = keeper.doors_of(b, Vector3(c.x, main.city.surface(c.x, c.y), c.y))
			if list.is_empty() or c.distance_to(spawn) >= best_d:
				continue
			best_d = c.distance_to(spawn)
			var door: Vector3 = list[0]["at"]
			var out := Vector2(door.x - c.x, door.z - c.y).normalized()
			var side := Vector2(out.y, -out.x)
			var aside := Vector2(door.x, door.z) + out * 4.0 + side * 3.0
			best = {"key": "%d,%d:%d:0" % [k.x, k.y, i], "block": block_id, "building": str(b.get("id", "")), "trade": "shop",
				"aside": [aside.x, main.city.surface(aside.x, aside.y) + 1.0, aside.y], "out": [out.x, out.y]}
	return best


## Town people alive inside the place's floor, on this machine (-1: the place is not stood here).
func _inside_place(keeper: Node) -> int:
	var d: Dictionary = keeper.doors.get(str(_kplace.get("key", "")), {})
	if d.is_empty():
		return -1
	var alive := 0
	for body: Node3D in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(body) and not body.dead and keeper._inside(d, body.global_position, 0.0):
			alive += 1
	return alive


## What this machine sees of the place: people inside, shut, broken, the box solid.
func _keeper_see(keeper: Node) -> Dictionary:
	var key := str(_kplace.get("key", ""))
	var d: Dictionary = keeper.doors.get(key, {})
	if d.is_empty():
		return {"stood": false}
	var shape: CollisionShape3D = (d["box"] as Dictionary)["shape"]
	return {"stood": true, "inside": _inside_place(keeper), "shut": keeper.is_shut(d), "broken": keeper.is_broken(key),
		"solid": not shape.disabled, "ringing": keeper.bell_ringing(key), "hour": keeper.hour_now()}


@rpc("any_peer", "call_remote", "reliable")
func keeper_guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_kfrom_guest[step] = report


func _kstep(step: String) -> Dictionary:
	_kn += 1
	_kfrom_guest.erase(step)
	Net.share("hourscheck_keeper_step", {"step": step, "n": _kn})
	var t := 0.0
	while not _kfrom_guest.has(step) and t < 15.0:
		await _pause(0.1)
		t += 0.1
	return _kfrom_guest.get(step, {})


func _keeper() -> void:
	var keeper: Node = main.hours_keeper
	if not multiplayer.is_server():
		await _keeper_guest(keeper)
		return
	var args := OS.get_cmdline_user_args()
	keeper.always_keeper = args.has("--hours-keeper-always")
	if keeper.always_keeper:
		print("HOURS: the break: --hours-keeper-always (the keeper stays when the shop shuts)")
	if args.has("--hours-bell-deaf"):
		print("HOURS: the break: --hours-bell-deaf (breaking in is a crime whoever is near: 'heard' taken out)")
		var crimes: Dictionary = Mods.data("crimes")
		for id in crimes:
			if str(crimes[id].get("event", "")) == "break_in":
				(crimes[id] as Dictionary).erase("heard")      # (the police hold the same dictionary)
	var police: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 1)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 12.0)
	_kplace = _keeper_place(keeper)
	if _kplace.is_empty():
		_verdict("a shop", false, "no shop with a door near the spawn")
		_keeper_end()
		return
	Net.share("hourscheck_keeper_place", _kplace)
	var aside := Vector3(float(_kplace["aside"][0]), float(_kplace["aside"][1]), float(_kplace["aside"][2]))
	me.teleport(aside)
	var t := 0.0
	while main.players.get_child_count() < 2 and t < 60.0:
		await _pause(0.25)
		t += 0.25
	if main.players.get_child_count() < 2:
		_verdict("a guest", false, "no guest joined in 60 s")
		_keeper_end()
		return
	t = 0.0
	while _inside_place(keeper) < 1 and t < 30.0:
		await _pause(0.25)
		t += 0.25
	await _pause(2.0)
	print("HOURS keeper: the place is %s, building %s, door %s" % [_kplace["block"], _kplace["building"], _kplace["key"]])
	var bk: String = keeper.building_key(_kplace["key"])

	# noon: the keeper behind the counter, on the host and as the guest sees it
	var n = keeper.keepers.get(bk)
	var here := _inside_place(keeper)
	var role := str(n.get_meta("role", "")) if is_instance_valid(n) else ""
	_verdict("keeper at 12:00", is_instance_valid(n) and not n.dead and here == 1 and role == "keeper",
		"keeper %s (role '%s'), %d alive inside the shop on the host (waited %.1f s)" % [n.name if is_instance_valid(n) else "none", role, here, t])
	var told := await _kstep("see")
	_verdict("guest sees the keeper", bool(told.get("stood", false)) and int(told.get("inside", 0)) == 1 and not bool(told.get("shut", true)),
		"the guest's own machine: %s" % str(told))

	# a shopper inside at closing, the keeper there until then: shut, trespass raised, nobody sees
	var rec: Dictionary = keeper.doors[_kplace["key"]]
	var mid: Vector2 = (rec["rect"] as Rect2).get_center()
	Rules.set_value("base:time_of_day", 17.9)
	await _pause(1.0)
	me.teleport(Vector3(mid.x, float(rec["floor"]) + 1.0, mid.y))
	await _pause(1.0)
	police.heat.clear()
	police._crime_at.clear()
	var with_keeper := _inside_place(keeper)
	var raised: int = keeper.trespass_raised
	Rules.set_value("base:time_of_day", 18.5)
	await _pause(2.5)
	var closing_heat := float(police.heat.get(1, 0.0))
	_verdict("shopper at closing", with_keeper == 1 and keeper.trespass_raised > raised and closing_heat == 0.0 and _inside_place(keeper) == 0,
		"inside with %d keeper at 17:54; at 18:30 shut %s, trespass raised %d times, heat %+.1f, %d left inside (%s)" % [with_keeper, keeper.is_shut(rec), keeper.trespass_raised - raised, closing_heat, _inside_place(keeper), str(police.stats.get("last_unseen", ""))])
	me.teleport(aside)
	police.heat.clear()
	police._crime_at.clear()
	await _pause(1.0)

	# three in the morning: gone
	Rules.set_value("base:time_of_day", 3.0)
	await _pause(2.0)
	here = _inside_place(keeper)
	told = await _kstep("see")
	_verdict("keeper gone at 03:00", not keeper.keepers.has(bk) and here == 0 and bool(told.get("shut", false)) and int(told.get("inside", -1)) == 0,
		"host: %d alive inside, keeper listed %s (in %d, out %d); the guest: %s" % [here, keeper.keepers.has(bk), int(keeper.stats["keepers_in"]), int(keeper.stats["keepers_out"]), str(told)])

	# the lock: a light blow does nothing; two pistol rounds break it, with a cruiser 20 m off
	var d: Dictionary = keeper.doors[_kplace["key"]]
	var body: Node = (d["box"] as Dictionary)["body"]
	var door: Vector3 = d["door_at"]
	var out := Vector3(float(_kplace["out"][0]), 0, float(_kplace["out"][1]))
	var car: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), main.ground(door + out * 20.0 + Vector3.UP)), "transient": true})
	if car != null:
		car.add_to_group("patrols")
		car.set_meta("patrol", true)
	await _pause(1.0)
	police.heat.clear()
	police._crime_at.clear()
	main.combat.damage(body, 10.0, 1, {"weapon": "base:fists"})
	var light_broke: bool = keeper.is_broken(_kplace["key"])
	main.combat.damage(body, 25.0, 1, {"weapon": "base:pistol", "at": door, "dir": -out})
	main.combat.damage(body, 25.0, 1, {"weapon": "base:pistol", "at": door, "dir": -out})
	await _pause(1.0)
	var heat := float(police.heat.get(1, 0.0))
	var people := _people_near(door, 45.0, true)       # (Iteration 564: the cruiser's own crew, out on foot once it is adopted, are the police who heard it, not people)
	var cdist: float = car.global_position.distance_to(door) if car != null else INF
	_verdict("break-in heard by a cruiser", not light_broke and keeper.is_broken(_kplace["key"]) and heat > 0.0 and cdist <= 45.0 and people == 0,
		"a 10 harm blow broke it %s; two rounds: broken %s, bells %d, heat %+.1f with a cruiser %.1f m from the door and %d people within 45 m [%s]" % [light_broke, keeper.is_broken(_kplace["key"]), int(keeper.stats["bells"]), heat, cdist, people, _who_near(door, 45.0)])
	told = await _kstep("see")
	var sound_path := Mods.dir_of("base").path_join(str(keeper.lock_def.get("sound", "")))
	var sound_read: bool = Mods.sound(sound_path) != null
	_verdict("guest's door open and its bell ringing after the break", bool(told.get("broken", false)) and not bool(told.get("solid", true)) and bool(told.get("shut", false))
		and bool(told.get("ringing", false)) and keeper.bell_ringing(_kplace["key"]) and sound_read,
		"the guest's own machine: %s; ringing on the host %s; the bell's sound %s read %s" % [str(told), keeper.bell_ringing(_kplace["key"]), keeper.lock_def.get("sound", ""), sound_read])

	# mended when it opens; then rammed at 03:00 with nobody near: no heat
	Rules.set_value("base:time_of_day", 12.0)
	await _pause(1.0)
	var mended: bool = not keeper.is_broken(_kplace["key"])
	var quiet: bool = not keeper.bell_ringing(_kplace["key"])
	if car != null:
		car.remove_from_group("patrols")
		for u in police.units.duplicate():
			if u["node"] == car:
				for o in u.get("crew", []):      # (its crew too: out on foot they stood at the door, and saw the ram below)
					if is_instance_valid(o):
						o.queue_free()
				police.units.erase(u)
		car.queue_free()
	police.heat.clear()
	police._crime_at.clear()
	Rules.set_value("base:time_of_day", 3.0)
	t = 0.0
	while not police.units.is_empty() and t < 15.0:
		await _pause(0.5)
		t += 0.5
	await _pause(2.0)
	police.heat.clear()
	var solid_again: bool = keeper.is_shut(d) and not ((d["box"] as Dictionary)["shape"] as CollisionShape3D).disabled
	var rammed: bool = body.rammed(-out * 7.0, 1)
	await _pause(1.0)
	heat = float(police.heat.get(1, 0.0))
	people = _people_near(door, 45.0)
	var patrols := get_tree().get_nodes_in_group("patrols").size()
	_verdict("break-in unheard with nobody near", mended and quiet and solid_again and rammed and keeper.is_broken(_kplace["key"]) and heat == 0.0 and people == 0 and patrols == 0 and police.units.is_empty(),
		"mended at 12:00 %s (the bell quiet %s), solid again at 03:00 %s; rammed at 7 m/s: broken %s, heat %+.1f, %d people within 45 m, %d patrols, %d units (%s) [%s]" % [mended, quiet, solid_again, keeper.is_broken(_kplace["key"]), heat, people, patrols, police.units.size(), str(police.stats.get("last_unseen", "")), _who_near(door, 45.0)])
	_keeper_end()


func _keeper_end() -> void:
	Net.share("hourscheck_keeper_step", {"step": "done", "n": _kn + 1})
	await _pause(0.5)
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


func _keeper_guest(keeper: Node) -> void:
	while not Net.shared.has("hourscheck_keeper_place"):
		await get_tree().physics_frame
	_kplace = Net.shared["hourscheck_keeper_place"]
	var me: Node3D = main.local_player()
	var aside := Vector3(float(_kplace["aside"][0]), float(_kplace["aside"][1]), float(_kplace["aside"][2]))
	var out := Vector3(float(_kplace["out"][0]), 0, float(_kplace["out"][1]))
	me.teleport(aside - Vector3(out.z, 0, -out.x) * 6.0)
	var done := 0
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		var st: Dictionary = Net.shared.get("hourscheck_keeper_step", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		if str(st["step"]) == "done":
			break
		var report := _keeper_see(keeper)
		print("HOURS guest: %s: %s" % [st["step"], str(report)])
		keeper_guest_says.rpc_id(1, str(st["step"]), report)
	print("HOURS guest: done")
	get_tree().quit(0)


# --- T8a: people come out of doors (--hours=doors) ---------------------------------------------
##
## --hours=doors (T8a, out of doors at the pub's closing and in the morning), host and one guest,
## on a map with base:stanehollow_pub (base:region):
##     host:  -- --host --hours=doors --map=base:region --port=N       (ends HOURS: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --hours=doors --port=N
##   closing   at 23:10 (the pub shut at 23 by shops.json; on for 'for' hours by people.json), the
##             player stood on a pavement 15 to 45 m from the pub, facing away: at least one walker
##             first seen within 2 m of a floor-level opening of the pub (this tool's own sum from
##             the building's record; a scene's pub has none in its record, so within 2 m of its
##             walls, outside them), and 3 m or more from where first seen 8 s later
##   morning   at 07:30 by a block of houses, the player facing them: at least one first seen
##             within 2 m of the wall of a building of a home block, who walks away the same
##   wall      no walker put at a door is inside a building at any look in those 8 s
##   noon      at 13:00, filled three times, nobody put at a door
##   popping   no walker put at a door was where a player could see it (this tool's own look) from
##             nearer than ambient.gd's WALKER_SEEN_NEAR, at the frame it appeared
##   guest     after the morning, every door walker still about was first seen by the guest within
##             2.5 m of where the host put it
## Breaks (on the host): --hours-door-random (put at a random pavement spot: closing and morning
## fail); --hours-door-in-view (the popping rule not kept for doors: popping fails).

var _door_first: Dictionary = {}    # door walker node -> where this tool first saw it (host)
var _door_order: Array = []         # the same nodes, in the order seen
var _door_seen: Array = []          # those a player could see as they appeared
var _door_inside: Array = []
var _guest_first: Dictionary = {}   # node name -> where this machine first saw it (guest)
var _guest_doors: Variant = null    # the guest's answer (host)


func _doors() -> void:
	if not multiplayer.is_server():
		await _doors_guest()
		return
	var city: Node = main.city
	var ambient: Node = Hooks.get_node("base_ambient")
	if ambient.door_random:
		print("HOURS: the break: --hours-door-random")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:pedestrians", RULE_PEOPLE)
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 45.0:
		await _pause(0.5)
		waited += 0.5
	var guest_id := 0
	for id in multiplayer.get_peers():
		guest_id = id
	print("HOURS doors: a guest %s after %.1f s" % ["joined" if guest_id != 0 else "did not join", waited])
	var cs: float = float(city.cell_size)
	var guest_said := "no guest joined"

	# closing: the shops at 18:10 (shops.json: shut at 18), then the pub at 23:10
	var shop_got := await _closing(ambient, ["base:shops"], 18.0 + 1.0 / 6.0, "the shops shut", false)
	_verdict("closing", shop_got["near"] >= 1 and shop_got["away"] >= 1, "18:10, the shops shut: " + shop_got["said"])

	# morning: houses
	var house: Variant = null
	for k: Vector2i in city.cells:
		if _kind(k) == "base:houses" and (house == null or k.length_squared() < (house as Vector2i).length_squared()):
			house = k
	var morn_got := {"put": 0, "near": 0, "away": 0, "said": "no houses on this map"}
	if house != null:
		await _stand_by(house, Vector2(house.x * cs, house.y * cs), false)      # (facing the houses: their doors in view are not used, so the popping verdict is tried)
		var walls: Array = []
		var home_kinds: Array = People.homes.keys()
		var k0: Vector2i = city.cell_of(main.local_player().position)
		for dx in range(-3, 4):
			for dz in range(-3, 4):
				if home_kinds.has(_kind(k0 + Vector2i(dx, dz))):
					for b in _buildings(k0 + Vector2i(dx, dz)):
						walls.append(b["rect"])
		morn_got = await _door_fill(ambient, 7.5, "the morning", _gap_to_rects.bind(walls))
		guest_said = await _ask_guest(guest_id, ambient)
	_verdict("morning", morn_got["near"] >= 1 and morn_got["away"] >= 1, "07:30 by the houses at %s: %s" % [house, morn_got["said"]])

	# noon: nobody out of a door
	var before := int(ambient.stats.get("door_spawns", 0))
	var put := 0
	for fill in 3:
		put += await _fill(ambient, 13.0)
	var noon := int(ambient.stats.get("door_spawns", 0)) - before
	_verdict("noon", noon == 0 and put > 20, "at 13:00, %d walkers put out in three fills, %d of them at a door" % [put, noon])

	# the pub last: it is far off on base:region, and a player stood there may come back by the spawn
	var pub_got := await _closing(ambient, [PUB], 23.0 + 1.0 / 6.0, "closing time", true)
	if pub_got["pavement"]:
		_verdict("pub", pub_got["near"] >= 1 and pub_got["away"] >= 1, "23:10, the pub's closing time: " + pub_got["said"])
	else:
		# (No pavement within reach of the pub, so nobody walks there at all, at any hour: the map's
		# to give it one. Said, not counted, until it has: then the verdict counts.)
		print("HOURS note: pub: not counted: " + pub_got["said"])
	var close_got := {"put": int(shop_got["put"]) + int(pub_got["put"])}
	_verdict("wall", _door_inside.is_empty() and int(close_got["put"]) + int(morn_got["put"]) > 0,
		"%d walkers put at a door watched for 8 s each; inside a building: %s" % [int(close_got["put"]) + int(morn_got["put"]), "none" if _door_inside.is_empty() else ", ".join(_door_inside.slice(0, 6))])
	_verdict("popping", _door_first.size() > 0 and _door_seen.is_empty(),
		"%d door walkers looked at as they appeared; seen from nearer than %.0f m: %s" % [_door_first.size(), ambient.WALKER_SEEN_NEAR, "none" if _door_seen.is_empty() else ", ".join(_door_seen.slice(0, 6))])

	_verdict("guest", guest_said.begins_with("ok "), guest_said.trim_prefix("ok "))
	if guest_id != 0:
		_people_end.rpc_id(guest_id)
	await _pause(0.5)
	if fails == 0:
		print("HOURS: PASS (%d verdicts)" % verdicts)
	else:
		print("HOURS: FAIL (%d of %d verdicts)" % [fails, verdicts])
	main.quit_quietly()


## The door walkers still about (put out in the last fills) against where the guest first saw them;
## "ok ..." when every one was first seen within 2.5 m of where the host put it.
func _ask_guest(guest_id: int, ambient: Node) -> String:
	if guest_id == 0:
		return "no guest joined"
	var mine := {}
	for n in _door_order:
		if is_instance_valid(n):
			mine[str(n.name)] = _door_first[n]
	_guest_doors = null
	_doors_ask.rpc_id(guest_id)
	var t := 0.0
	while _guest_doors == null and t < 15.0:
		await _pause(0.25)
		t += 0.25
	var theirs: Dictionary = _guest_doors if _guest_doors is Dictionary else {}
	var same := 0
	var off: Array = []
	for name: String in mine:
		if theirs.has(name) and (theirs[name] as Vector3).distance_to(mine[name]) <= 2.5:
			same += 1
		elif theirs.has(name):
			off.append("%s at %.1f m" % [name, (theirs[name] as Vector3).distance_to(mine[name])])
		else:
			off.append("%s not seen" % name)
	var said := "%d door walkers still about after the morning; the guest (%s) first saw %d within 2.5 m of where the host put them%s" % [
		mine.size(), "answered" if _guest_doors is Dictionary else "no answer in 15 s", same, "" if off.is_empty() else "; off: " + ", ".join(off.slice(0, 6))]
	return ("ok " if mine.size() > 0 and off.is_empty() else "") + said


## Closing time at the nearest square of one of `kinds`: the player stood by its building with a way
## in, the streets filled three times at `hour`, the door walkers of `entry` counted from its doors
## (this tool's own sum from the record) or, with none in the record, its walls. "pavement": whether
## any pavement loop comes within 50 m of that building (`needs_pavement`: none, nothing is put).
func _closing(ambient: Node, kinds: Array, hour: float, entry: String, needs_pavement: bool) -> Dictionary:
	var city: Node = main.city
	var cs: float = float(city.cell_size)
	var got := {"put": 0, "near": 0, "away": 0, "pavement": false, "said": "no square of %s on this map" % ", ".join(kinds)}
	var cell: Variant = null
	for k: Vector2i in city.cells:
		if kinds.has(_kind(k)) and (cell == null or k.length_squared() < (cell as Vector2i).length_squared()):
			cell = k
	if cell == null:
		return got
	await _stand_by(cell, Vector2(cell.x * cs, cell.y * cs))
	var openings: Array = []
	var rects: Array = []
	for b in _buildings(cell):
		if b["rec"].get("enterable", false) or b["rec"].get("walk_in", false):
			openings.append_array(_openings(b))
			rects.append(b["rect"])
	if rects.is_empty():
		got["said"] = "no building with a way in at %s" % cell
		return got
	var nearest := INF
	for loop: Array in city.pavement_loops():
		for i in loop.size():
			nearest = minf(nearest, _gap_to_rects(Geometry3D.get_closest_point_to_segment(Vector3((rects[0] as Rect2).get_center().x, 0, (rects[0] as Rect2).get_center().y), Vector3(loop[i].x, 0, loop[i].z), Vector3(loop[(i + 1) % loop.size()].x, 0, loop[(i + 1) % loop.size()].z)), rects))
	got["pavement"] = nearest <= 50.0
	var where := "at %s (%d doors in its record, %d buildings with a way in%s; the nearest pavement %.0f m from them)" % [
		cell, openings.size(), rects.size(), "" if not openings.is_empty() else ", so measured from their walls", nearest]
	if needs_pavement and not got["pavement"]:
		got["said"] = where
		return got
	await _stand_by(cell, openings[0] if not openings.is_empty() else (rects[0] as Rect2).get_center())
	var gap: Callable = _gap_to.bind(openings) if not openings.is_empty() else _gap_to_rects.bind(rects)
	var r: Dictionary = await _door_fill(ambient, hour, entry, gap)
	r["pavement"] = got["pavement"]
	r["said"] = where + ": " + str(r["said"])
	return r


## The buildings of a square, as this tool reads its record: [{rec, rect}].
func _buildings(k: Vector2i) -> Array:
	var cs: float = float(main.city.cell_size)
	var out: Array = []
	var cell: Dictionary = main.city.cells.get(k, {})
	var block: Variant = cell.get("block")
	if not block is Dictionary:
		return out
	for b in block.get("buildings", []):
		var p: Array = b.get("pos", [0, 0, 0])
		var s: Array = b.get("size", [10, 4, 10])
		out.append({"rec": b, "rect": Rect2(k.x * cs + float(p[0]) - float(s[0]) * 0.5, k.y * cs + float(p[2]) - float(s[2]) * 0.5, float(s[0]), float(s[2])).abs()})
	return out


## A building's floor-level openings without glass, each where its wall's face is (on the ground).
func _openings(b: Dictionary) -> Array:
	var r: Rect2 = b["rect"]
	var c := r.get_center()
	var out: Array = []
	for o in b["rec"].get("openings", []):
		if float(o.get("sill", 0.0)) > 0.05 or o.has("glass"):
			continue
		var along := float(o.get("center", 0.0))
		match str(o.get("wall", "south")):
			"south": out.append(Vector2(c.x + along, r.end.y))
			"north": out.append(Vector2(c.x + along, r.position.y))
			"east": out.append(Vector2(r.end.x, c.y + along))
			"west": out.append(Vector2(r.position.x, c.y + along))
	return out


func _gap_to(at: Vector3, points: Array) -> float:
	var best := INF
	for p: Vector2 in points:
		best = minf(best, p.distance_to(Vector2(at.x, at.z)))
	return best


## How far outside the nearest of `rects` (0 inside one).
func _gap_to_rects(at: Vector3, rects: Array) -> float:
	var best := INF
	var q := Vector2(at.x, at.z)
	for r: Rect2 in rects:
		var nearest := Vector2(clampf(q.x, r.position.x, r.end.x), clampf(q.y, r.position.y, r.end.y))
		best = minf(best, nearest.distance_to(q))
	return best


## The player stood on a pavement 15 to 60 m from `toward` (nearest 30), facing away from it, with
## the squares round loaded (a far square is waited for: stood on one not yet there, the player falls).
func _stand_by(k: Vector2i, toward: Vector2, facing_away := true) -> void:
	var me: Node3D = main.local_player()
	var cs: float = float(main.city.cell_size)
	var corner := Vector3(k.x * cs + cs * 0.5, 0.0, k.y * cs + cs * 0.5)
	var loops: Array = []
	for t in 120:
		me.position = main.ground(corner + Vector3.UP)
		me.set("velocity", Vector3.ZERO)
		if t == 0:
			main.city.refresh()
		_not_a_fall(me)
		await _wait(0.25)
		loops = main.city.pavement_loops().filter(func(l): return main.city.cell_of(l[0]) == k)
		if main.city.is_loaded(k) and not loops.is_empty() and t > 4:
			break
	var best := INF
	var at: Vector3 = me.position
	for loop: Array in main.city.pavement_loops():
		for i in loop.size():
			for step in 10:
				var p: Vector3 = (loop[i] as Vector3).lerp(loop[(i + 1) % loop.size()], step / 10.0)
				var d := Vector2(p.x, p.z).distance_to(toward)
				if d >= 15.0 and d <= 60.0 and absf(d - 30.0) < best:
					best = absf(d - 30.0)
					at = p
	me.position = main.ground(Vector3(at.x, 1.0, at.z))     # (a pavement point's y is already its height; ground() adds the land's to y, so at + UP stood the player that much up in the air: 7 m in the town, 40 m at Stanehollow, a deadly fall, item 183)
	var away := (Vector2(at.x, at.z) - toward) * (1.0 if facing_away else -1.0)
	me.rotation.y = atan2(-away.x, -away.y)
	_not_a_fall(me)
	main.city.refresh()
	await _wait(2.0)
	print("HOURS doors: stood at %s, %.0f m from %s, facing %s (%d pavement loops of the square)%s" % [me.position.snapped(Vector3.ONE * 0.1), Vector2(me.position.x, me.position.z).distance_to(toward), toward, "away" if facing_away else "it", loops.size(),
		"; DEAD, so not stood there at all" if main.combat.is_dead(me.peer_id) else ""])


## Being put somewhere by this tool is not a fall. The host's fall watcher (core/combat.gd
## _watch_falls) reads speed from heights, so putting the player 34 m down at a stroke (the pub's
## pavement to the middle of its square on base:region) read as a deadly fall: the player came back
## at the map's spawn 9 km off and nobody was counted at the pub (item 183). core/home.gd does the same.
func _not_a_fall(me: Node3D) -> void:
	me.set("velocity", Vector3.ZERO)
	main.combat._fall_of.erase(me.peer_id)


## The streets emptied and filled at `hour`; how many were put out. Door walkers are looked at
## on the frame they appear (_look_doors).
func _fill(ambient: Node, hour: float) -> int:
	for w in ambient.walkers:
		if is_instance_valid(w["node"]):
			w["node"].queue_free()
	ambient.walkers.clear()
	await get_tree().physics_frame
	ambient._settling = 6
	var want := int(Rules.get_value("base:pedestrians", 0))
	var wanted := mini(want, roundi(want * Hours.share("people", "on_foot", hour)))
	for t in 600:
		Rules.set_value("base:time_of_day", hour)
		await get_tree().physics_frame
		_look_doors(ambient)
		if t > 60 and ambient.walkers.size() >= wanted:
			break
	return ambient.walkers.size()


func _look_doors(ambient: Node) -> void:
	for d in ambient.door_spawns:
		var n = d["node"]
		if is_instance_valid(n) and not _door_first.has(n):
			_door_first[n] = (n as Node3D).global_position
			_door_order.append(n)
			var seen := _seen(n)
			if seen != "" and seen.get_slice(" at ", 1).to_int() < int(ambient.WALKER_SEEN_NEAR):
				_door_seen.append("%s: %s" % [n.name, seen])


## Three fills at `hour`; the door walkers of `entry` counted: put, first seen within 2 m by
## `gap` (this tool's own measure), and 3 m further from their door 8 s on; inside a building watched.
func _door_fill(ambient: Node, hour: float, entry: String, gap: Callable) -> Dictionary:
	var put := 0
	var near := 0
	var away := 0
	var gaps: Array = []
	for fill in 3:
		var before := _door_order.size()
		await _fill(ambient, hour)
		var mine: Array = []
		for d in ambient.door_spawns:
			var n = d["node"]
			if d["entry"] == entry and is_instance_valid(n) and _door_order.find(n) >= before and not mine.has(n):
				mine.append(n)
		var start := {}
		for n in mine:
			start[n] = float(gap.call(_door_first[n]))
			gaps.append("%.1f" % start[n])
			if start[n] <= 2.0:
				near += 1
		for t in 16:
			await _wait(0.5)
			Rules.set_value("base:time_of_day", hour)
			for n in mine:
				if is_instance_valid(n) and _in_building((n as Node3D).global_position):
					_door_inside.append("%s at %s" % [n.name, (n as Node3D).global_position.snapped(Vector3.ONE * 0.1)])
		for n in mine:
			if is_instance_valid(n) and start[n] <= 2.0 and (n as Node3D).global_position.distance_to(_door_first[n]) >= 3.0:
				away += 1
		put += mine.size()
	return {"put": put, "near": near, "away": away,
		"said": "%d put at a door in three fills (first seen %s m from it), %d within 2 m, %d of those 3 m or more from where they were first seen 8 s later" % [put, ", ".join(gaps.slice(0, 12)), near, away]}


func _in_building(at: Vector3) -> bool:
	for b in _buildings(main.city.cell_of(at)):
		var r: Rect2 = b["rect"]
		if r.size.x > 0.4 and r.size.y > 0.4 and r.grow(-0.15).has_point(Vector2(at.x, at.z)):
			return true
	return false


@rpc("authority", "call_remote", "reliable")
func _doors_ask() -> void:
	var out := {}
	for name in _guest_first:
		out[name] = _guest_first[name][1]
	_doors_answer.rpc_id(1, out)


@rpc("any_peer", "call_remote", "reliable")
func _doors_answer(first: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_doors = first


func _doors_guest() -> void:
	var t := 0.0
	while not _guest_done and t < 400.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for n in get_tree().get_nodes_in_group("npcs"):
			var was: Variant = _guest_first.get(str(n.name))
			if was == null or int(was[0]) != n.get_instance_id():      # (a name is used again by a later body)
				_guest_first[str(n.name)] = [n.get_instance_id(), (n as Node3D).global_position]
	print("HOURS guest: done after %.0f s, %d people seen" % [t, _guest_first.size()])
	get_tree().quit(0)
