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

const Hours := preload("res://core/hours.gd")
const People := preload("res://core/people.gd")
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
		var got := int(ambient.stats.get("walkers_wanted", -1))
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
	for i in 20:
		await _pause(0.1)
		_watch(ambient)
	_verdict("people fall", settled <= own03 and ambient.walkers.size() <= own03 and most_at_17 >= RULE_PEOPLE - 2 and past_midnight,
		"%d on foot at 17:00; the clock ran to 03:00 in %.1f s (%d on foot then); down to %d (wanted %d) %.1f s later, %d two seconds after" % [
			most_at_17, run, at_three, settled, own03, fell, ambient.walkers.size()])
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


func _pause(s: float) -> void:
	await get_tree().create_timer(s).timeout
