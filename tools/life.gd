extends Node
## Check: a life already under way (core/life.gd, mods/base/lives/): an Oxgate regular's week.
##     godot --headless --path . tools/life.tscn -- --host
## Its worlds are its own (user://worlds/_test_life_*/), taken away at the end: no played world is written.
##   L1 days    core/calendar.gd weekday(): day 0 (1 June 2030) a Saturday, the last day of 2030 a Tuesday
##              and the next a Wednesday, 29 February 2032 a Sunday
##   L2 lot     where the life's file puts the home: nothing solid in the ground the house and its drive
##              take, no tree within TREE_ROOM of it, and level
##   L3 start   the title offers it; the home stood there and his, his car on the drive, the three people real residents
##   L11 card   his week is on the screen, Esc puts it away, and it is beside the open map
##   L4 kept    there in the hours: all three keep "kept_date" about him, and one near him says so
##   L5 horns   ten horns later the kept date is still remembered
##   L6 missed  away for the hours: "no_show", and a line
##   L7 grid    three misses in a row: "off_grid", and a line
##   L8 saved   saved, closed and opened again: the same thoughts about the same player
##   L9 number  a guest with a mark leaves and is back under a new number: the same person; a visitor's
##              deeds are in no file; the file holds no network number
##   L10 plain  an ordinary world's file has neither "life" nor "people"
## Ends LIFE: PASS or LIFE: FAIL. Made faults (with --map=base:region), each to FAIL on its own line:
##     --life-break=nolog  a date kept or missed is written nowhere (L4)
##     --life-break=peer   memories are saved under the network number (L9)

const Calendar := preload("res://core/calendar.gd")
const People := preload("res://core/people.gd")
const WorldSave := preload("res://core/world_save.gd")
const ID := "base:oxgate_regular"
const FILE := "res://mods/base/lives/oxgate_regular.json"
const EXPECTED := 11
const FOOT := Rect2(-6, -7, 18, 17)      # the house and its drive, metres from its middle, its door to +y
const TREE_ROOM := 1.5                   # metres from that to the nearest trunk
const GUEST := 501
const GUEST_AGAIN := 777
const VISITOR := 888

var main: Node
var save: Node
var life: Node
var people: Node
var me: Node3D
var def: Dictionary = {}
var fails := 0
var verdicts := 0
var heard: Array = []                    # [who, event, do, by] of every person_noticed
var spoken: Array = []                   # [who, line] of every line said over a head


func _ready() -> void:
	Hooks.on("world_opened", func(i): if not str(i["save"].folder).contains("_test_life_"): i["save"].set_deferred("keep", false))
	run.call_deferred()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("LIFE ", "ok" if ok else "FAIL", ": ", what)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(280.0).timeout.connect(func():
		print("LIFE: FAIL (out of time after %d verdicts)" % verdicts)
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	save = main.world_save
	save.keep = false
	me = main.local_player()
	people = Hooks.get_node_or_null("base_people")
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:day_length"]:
		Rules.set_value(rule, 0)
	life = main.get("life")
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
	def = parsed if parsed is Dictionary else {}
	_days()
	if main.map_id != str(def.get("map", main.map_id)):
		_verdict(false, "this is %s: with any switch but --host, add --map=%s" % [main.map_id, def["map"]])
	elif life == null or def.is_empty():
		_verdict(false, "there is no life to start as (core/life.gd %s, %s %s)" % ["there" if life != null else "missing", FILE.get_file(), "read" if not def.is_empty() else "missing"])
	else:
		await _lot()
		await _plain()
		await _start()
		await _card()
		await _week()
		await _again()
		await _number()
	save.keep = false
	for n in ["plain", "life"]:
		_rm("user://worlds/_test_life_%s/" % n)
	var good := fails == 0 and verdicts == EXPECTED
	print("LIFE: %s (%d verdicts of %d, %d failed)" % ["PASS" if good else "FAIL", verdicts, EXPECTED, fails])
	main.quit_quietly(0 if good else 1)


func _rm(dir: String) -> void:
	if DirAccess.dir_exists_absolute(dir):
		for f in DirAccess.get_files_at(dir):
			DirAccess.remove_absolute(dir + f)
		DirAccess.remove_absolute(dir)


func _days() -> void:
	var cal: RefCounted = Calendar.new()
	if not cal.has_method("weekday"):
		_verdict(false, "L1 days: core/calendar.gd has no weekday()")
		return
	var from := [2030, 6, 1]
	var got: Array = [0, 213, 214, 638].map(func(d): return "%s %s" % [cal.date_of(d, from)["text"], cal.call("weekday", d, from)])
	_verdict(got == ["1 June 2030 Saturday", "31 December 2030 Tuesday", "1 January 2031 Wednesday", "29 February 2032 Sunday"], "L1 days: %s" % ", ".join(got))


func _live(at: Vector3) -> void:
	me.teleport(main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP)      # (ground() lifts the y it is given)
	await _wait(0.3)
	main.city.refresh()
	var t := 0.0
	while t < 60.0 and not (main.city.is_live(main.city.cell_of(at)) and main.city.idle()):
		await _wait(0.25)
		t += 0.25


## Measured before the home stands: what is in its place that is not the home.
func _lot() -> void:
	var entry: Dictionary = def["home"]
	var turn := Basis(Vector3.UP, deg_to_rad(float(entry["yaw"])))
	var at: Vector3 = main.ground(Vector3(entry["at"][0], 0.0, entry["at"][1]))
	await _live(at + turn * Vector3(0, 0, 14))
	var low := INF
	var high := -INF
	for x in range(int(FOOT.position.x), int(FOOT.end.x) + 1):
		for z in range(int(FOOT.position.y), int(FOOT.end.y) + 1):
			var p: Vector3 = at + turn * Vector3(x, 0, z)
			var y: float = main.ground(Vector3(p.x, 0.0, p.z)).y
			low = minf(low, y)
			high = maxf(high, y)
	var box := BoxShape3D.new()
	box.size = Vector3(FOOT.size.x, 8.0, FOOT.size.y)
	var mid := FOOT.get_center()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.transform = Transform3D(turn, Vector3(at.x, high + 4.3, at.z) + turn * Vector3(mid.x, 0, mid.y))
	q.exclude = [me.get_rid()]
	var there := {}
	for hit in main.get_world_3d().direct_space_state.intersect_shape(q, 32):
		there[str((hit["collider"] as Node).name)] = true
	var nearest := INF
	var trees := 0
	for cell in main.city.cells.values():
		if cell.get("root") == null:
			continue
		for trunk in cell["root"].find_children("*", "CollisionShape3D", true, false):
			if not str(trunk.get_parent().name).begins_with("Trees"):
				continue
			trees += 1
			var l: Vector3 = turn.inverse() * (trunk.global_position - at)
			nearest = minf(nearest, Vector2(maxf(maxf(FOOT.position.x - l.x, l.x - FOOT.end.x), 0.0), maxf(maxf(FOOT.position.y - l.z, l.z - FOOT.end.y), 0.0)).length())
	_verdict(there.is_empty() and trees > 0 and nearest >= TREE_ROOM and high - low <= 0.5, "L2 lot: at %s, in its way: %s; the nearest of %d trees %.1f m off; %.2f m out of level" % [
		entry["at"], ", ".join(there.keys()) if not there.is_empty() else "nothing", trees, nearest, high - low])


## A world of this check's own, begun as `as_life` ("" for an ordinary one).
func _open(name_: String, as_life: String) -> void:
	for k in main.home_berth.stood.keys():      # (a car long gone from this process: a game is opened once in a real one)
		if not is_instance_valid(main.home_berth.stood[k]):
			main.home_berth.stood.erase(k)
	save.folder = "user://worlds/_test_life_%s/" % name_
	life.chosen = as_life
	save.restart(main.map_id)
	save.keep = true
	main.begin_clock()
	main.keep_back()
	life.begin()
	await _wait(0.5)


func _file() -> Dictionary:
	save.save()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(save.folder + "world.json"))
	return d if d is Dictionary else {}


func _plain() -> void:
	_rm("user://worlds/_test_life_plain/")
	await _open("plain", "")
	var d := _file()
	var none: bool = not d.is_empty() and not d.has("people") and (d["players"] as Dictionary).values().all(func(r): return not r.has("life"))
	_verdict(none and not life.on(), "L10 plain: an ordinary world's file holds %s" % ", ".join(d.keys()))


func _start() -> void:
	_rm("user://worlds/_test_life_life/")
	Hooks.on("person_noticed", func(i): heard.append([int(i["entity"].person), str(i["event"]), str(i["do"]), int(i["by"])]))
	Hooks.on("npc_barked", func(i): spoken.append([int(i["entity"].person), str(i["line"])]))
	await _open("life", ID)
	await _wait(1.0)
	var pid := str(def["home"]["id"])
	var car: Variant = main.home_berth.stood.get(pid + "/drive")
	var known: Array = life.people_of()
	var wakes: Vector3 = main.come_back_at(1, "join")
	var far: float = Vector2(wakes.x - float(def["home"]["at"][0]), wakes.z - float(def["home"]["at"][1])).length()
	var real: Array = known.filter(func(w): return People.everyone().has(w))
	var line: Node = main.start_menu.find_child("LifeButton_*", true, false)      # (the title's own line for it)
	_verdict(line is Button and line.text == str(def["start"]) and far < 5.0 and not save.record(1).has("arrival") and main.homes.places.has(pid) and main.homes.owner_key(pid) == str(save.keys.get(1, "-")) and car != null and is_instance_valid(car) and known.size() == 3 and real.size() == 3,
		"L3 start: the title's line \"%s\"; he begins %.1f m from its middle; the home %s and %s, %s on the drive, he knows %s" % [line.text if line is Button else "missing", far, "stands" if main.homes.places.has(pid) else "is not there", "his" if main.homes.owner_key(pid) == str(save.keys.get(1, "-")) else "not his",
		str(car.def_id) if car != null and is_instance_valid(car) else "nothing", ", ".join(known.map(func(w): return People.describe(w)["name"]))])


func _card() -> void:
	if main.howto != null:
		main.howto.hide_card()
	await _wait(0.3)
	var words := " / ".join(life._rows.get_children().map(func(l): return l.text))
	var up: bool = life._card.visible
	var esc := InputEventAction.new()
	esc.action = "pause"
	esc.pressed = true
	life._input(esc)
	await _wait(0.2)
	var away: bool = not life._card.visible
	main.map_view.toggle()
	await _wait(0.2)
	var beside: bool = life._card.visible
	main.map_view.close()
	var whole: bool = def["week"].all(func(d): return words.contains(str(d["name"]))) and not words.contains("<")
	_verdict(up and away and beside and whole, "L11 card: %s, %s, %s: %s" % ["up" if up else "not up", "put away" if away else "not put away", "beside the map" if beside else "not beside the map", words])


## What each of the three keeps about player `peer`.
func _kept(peer: int) -> Array:
	return life.people_of().map(func(w): return life.remembered(people, w, peer))


## The first day from `day` on that the date `date` is on.
func _next(date: Dictionary, day: int) -> int:
	while not (date["days"] as Array).has(Calendar.new().call("weekday", day)):
		day += 1
	return day


## Through one date's hours, there or not, looking once a game minute as the game does.
func _through(date: Dictionary, day: int, there: bool) -> void:
	Rules.set_value("base:time_of_day", float(date["hours"][0]) - 0.1)      # (the hour first: the game itself looks as well)
	Net.share("day", day)
	me.teleport(main.ground(Vector3(date["at"][0], 0, date["at"][1]) + (Vector3.ZERO if there else Vector3(400, 0, 0))) + Vector3.UP)
	await _wait(0.2)
	var hour := float(date["hours"][0]) - 0.1
	while hour < float(date["hours"][1]) + 0.1:
		Rules.set_value("base:time_of_day", hour)
		life.look()
		hour += 1.0 / 60.0


## One of the three stood in front of him: what they say.
func _meets(who: int) -> Array:
	if is_instance_valid(people.out.get(who)):      # (the one who waited for him, sent off first)
		people.out[who].queue_free()
		await _wait(0.7)
	heard.clear()
	spoken.clear()
	main.barks._person_at.clear()        # (nobody has just spoken: the rates are tools/barks.gd's to check)
	main.barks._player_at.clear()
	var data: Dictionary = {"id": "base:pedestrian", "xform": Transform3D(Basis(), me.global_position + Vector3(4, 0.2, 0))}
	data.merge(people.spawn_data(who, me.global_position))
	var body: Node = main.spawn_entity(data)
	people.went_out(who, body)
	await _wait(1.2)
	var said := heard.filter(func(h): return h[0] == who and h[1] == "noticed_again")
	if is_instance_valid(body):
		body.set_meta("said", said)
	return [said, body]


## The line they say on meeting him, when it is one of `what`'s and about him; "" otherwise.
func _says(who: int, what: String) -> String:
	var got: Array = await _meets(who)
	if is_instance_valid(got[1]):
		got[1].queue_free()
	await _wait(0.7)
	var its: Array = main.barks.lines.get("noticed_again", []).filter(func(l): return str(l.get("do", "")) == what).map(func(l): return str(l["text"]))
	var said: Array = spoken.filter(func(l): return l[0] == who and its.has(l[1]))
	return str(said[0][1]) if not said.is_empty() and got[0].any(func(h): return h[2] == what and h[3] == 1) else ""


func _week() -> void:
	var who: int = life.people_of()[0]
	var shift: Dictionary = def["week"][0]
	var day := _next(shift, 1)
	await _through(shift, day, true)
	var kept := _kept(1)
	var said: String = await _says(who, "kept_date")
	_verdict(kept == ["kept_date", "kept_date", "kept_date"] and said != "", "L4 kept: at \"%s\", they keep %s; %s" % [shift["name"], kept, "said: " + said if said != "" else "nothing said"])
	var out_: Array = await _meets(who)
	for i in 10:
		people.Notice._last.clear()
		people.Notice._react(people, who, out_[1], 1, "honked_at", me.global_position, people.Notice.conf())
	var after: String = life.remembered(people, who, 1)
	out_[1].queue_free()
	await _wait(0.7)
	_verdict(after == "kept_date", "L5 horns: after ten horns the thought kept is \"%s\"" % after)
	day = _next(shift, day + 1)
	await _through(shift, day, false)
	kept = _kept(1)
	said = await _says(who, "no_show")
	_verdict(kept == ["no_show", "no_show", "no_show"] and said != "", "L6 missed: they keep %s; %s" % [kept, "said: " + said if said != "" else "nothing said"])
	for i in 2:
		day = _next(shift, day + 1)
		await _through(shift, day, false)
	kept = _kept(1)
	said = await _says(who, "off_grid")
	_verdict(kept == ["off_grid", "off_grid", "off_grid"] and said != "", "L7 grid: three missed, they keep %s; %s" % [kept, "said: " + said if said != "" else "nothing said"])


## His dates done and missed, as words (JSON gives whole numbers back as decimals).
func _past() -> String:
	var l: Dictionary = save.record(1).get("life", {})
	var done: Array = (l.get("done", {}) as Dictionary).keys().map(func(k): return "%s %d" % [k, int(l["done"][k])])
	done.sort()
	return "%s, missed %d" % [", ".join(done), int(l.get("missed", -1))]


func _again() -> void:
	var before := _kept(1)
	var lifes := _past()
	_file()
	people.cast.clear()
	await _open("life", "")
	var after := _kept(1)
	var same: bool = _past() == lifes
	_verdict(life.on() and before == after and str(before[0]) != "" and same, "L8 saved: before %s, opened again %s, his week %s (%s)" % [before, after, "the same" if same else "not the same, now " + _past(), lifes])


## A guest by their mark, as the network brings one (world_save.gd take and left).
func _number() -> void:
	var who: int = life.people_of()[1]
	var other: int = life.people_of()[2]
	var mark: PackedByteArray = "life-guest".sha256_buffer()
	save.take(GUEST, mark)
	save._visits(VISITOR)
	var r: Dictionary = people.record_of(who)
	r["grudge"][GUEST] = 2.0
	r["deeds"].append({"what": "hurt", "by": GUEST, "at": 1.0, "seen": [GUEST, 1]})
	r["thoughts"] = [{"id": "honked_at", "value": -4.0, "until_hour": 1.0e9, "by": GUEST}]
	people.record_of(other)["grudge"][VISITOR] = 1.0
	save.left(GUEST)
	var text := JSON.stringify(_file().get("people", {}))
	var key := WorldSave.key_for(mark)
	people.cast.clear()
	await _open("life", "")
	save.take(GUEST_AGAIN, mark)
	await _wait(0.2)
	r = people.cast.get(who, {})
	var deeds: Array = (r.get("deeds", []) as Array).filter(func(d): return int(d["by"]) == GUEST_AGAIN and d["seen"].has(GUEST_AGAIN) and d["seen"].has(1))
	var thoughts: Array = (r.get("thoughts", []) as Array).filter(func(t): return int(t.get("by", 0)) == GUEST_AGAIN)
	var known: bool = (r.get("grudge", {}) as Dictionary).has(GUEST_AGAIN) and deeds.size() == 1 and thoughts.size() == 1
	# And while the world runs: gone and back again, under the first number.
	save.left(GUEST_AGAIN)
	save.take(GUEST, mark)
	var live: bool = (people.cast.get(who, {}).get("grudge", {}) as Dictionary).has(GUEST)
	var clean: bool = text.contains(key) and not text.contains(str(GUEST)) and not text.contains(str(VISITOR))
	_verdict(known and live and clean, "L9 number: back as %d they are %s; back while it runs %s; the file has %s" % [GUEST_AGAIN,
		"the same person" if known else "somebody else", "the same" if live else "somebody else", "their key and no network number" if clean else "a network number, or not their key"])
	save.left(GUEST)
	save.left(VISITOR)
