extends Node
## Development tool: Stanehollow's day, lived by its people (pool P35; Iteration 319).
##     -- --host --townday --map=base:region --port=N      (needs no window; about a minute)
##     ... --townday-break=homeless   nobody lives in the stone rows or the farm (People.homes_ignored,
##                                    the state before P35): D1, D2, D4 and D5 must FAIL
##     ... --townday-break=far        "only_near" ignored (People.near_ignored): the quarry's work goes
##                                    to the city's people too, so D3 must FAIL
## The census is core/people.gd's; what it is held to is worked out here from the text of the data
## files (homes.json, jobs.json, evenings.json) and the map's own cells, never asked of the reader.
## Verdicts:
##   D1 homes     the town's homes (each block of a kind homes.json gives a number) hold that number of
##                residents: the stone rows and the farm are lived in
##   D2 the day   at 10:00 the town's people are at its shops, its works, its farm or fields and its
##                quarry: each has somebody placed in it, and those at the farm and fields all live
##                within the jobs' reach of them; at 03:00 nobody is at the shops, the chapel
##                or the quarry
##   D3 quarry    every Quarryman (a job marked only_near) lives within the jobs' reach of a quarry
##                block; there are at least five; at 10:00 some are in the pit itself (the bench and
##                the crane, on the Old Hole's levels), not only at the gate, the yard and the crusher
##   D4 evening   at 20:00 the pub has its drinkers (at least five placed there, every one of them a
##                pub-goer or bar staff); at 19:00 the chapel has its people, all living within reach
##   D5 streets   the player stood at the cross: the walkers the game's own street filler puts out on
##                the pub's and the chapel's pavements at 20:00, and on the shops' and the works' at
##                10:00, are the town's residents (who_for gives somebody), and at least one of them
##                is where People.place says they are at that hour
## Ends with TOWNDAY: PASS or TOWNDAY: FAIL.

const People := preload("res://core/people.gd")
const Hours := preload("res://core/hours.gd")

const CROSS := Vector3(7150.0, 0.0, 5450.0)      # the town's cross (tools/town_traffic.gd)
const QUARRY := ["base:quarry_bench", "base:quarry_crane", "base:quarry_crusher", "base:quarry_yard", "base:quarry_gate"]
const PIT := ["base:quarry_bench", "base:quarry_crane"]
const SHOPS := "base:stanehollow_shops"
const WORKS := "base:stanehollow_works"
const FARM := ["base:stone_farm", "base:walled_field"]
const PUB := "base:stanehollow_pub"
const CHAPEL := "base:stanehollow_chapel"
const AREA := Rect2i(66, 49, 16, 12)              # the town and its quarry, in squares

var main: Node
var failed := 0
var said := 0


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("TOWNDAY %s: %s. %s" % [name, "ok" if ok else "FAIL", what])


func _data(file: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join("people").path_join(file)))


func _kind(cell: Variant) -> String:
	if cell == null:
		return ""
	return str(main.city.cells.get(cell, {}).get("block_id", ""))


func _cells_of(kinds: Array) -> Array:
	var out: Array = []
	for k: Vector2i in main.city.cells:
		if AREA.has_point(k) and kinds.has(_kind(k)):
			out.append(k)
	return out


func run(m: Node) -> void:
	main = m
	var args := Array(OS.get_cmdline_user_args())
	if args.has("--townday-break=homeless"):
		People.homes_ignored = ["base:stone_row", "base:stone_farm"]
	if args.has("--townday-break=far"):
		People.near_ignored = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var people: Node = Hooks.get_node("base_people")
	var ambient: Node = Hooks.get_node("base_ambient")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	people._ready_for = null           # (the census again, with a break's setting in)
	people._census()
	var all: Array = People.everyone()

	# D1: the homes, from homes.json's text and the map's cells.
	var homes_text: Dictionary = (_data("homes.json") as Dictionary).get("homes", {})
	var want := 0
	var got := 0
	var lived: Array = []
	for k: Vector2i in main.city.cells:
		if not AREA.has_point(k):
			continue
		var n := int(homes_text.get(_kind(k), 0))
		if n > 0:
			want += n
			got += People.residents_of(k)
			lived.append(k)
	var town_folk: Array = []
	for who in all:
		var d := People.describe(who)
		if AREA.has_point(d["home"]):
			town_folk.append(who)
	_verdict("D1 homes", want >= 100 and got == want and town_folk.size() == want,
		"%d of the town's squares are homes by homes.json; they should hold %d, the census has %d living there (%d counted one by one)" % [lived.size(), want, got, town_folk.size()])

	# D2: the day.
	var at10 := {}
	var at3 := {}
	var at20 := {}
	var at19 := {}
	for who in all:
		for pair in [[10.0, at10], [3.0, at3], [20.0, at20], [19.0, at19]]:
			var c: Variant = People.place(who, pair[0])
			if c != null and AREA.has_point(c):
				var k := _kind(c)
				pair[1][k] = (pair[1][k] as Array) + [who] if pair[1].has(k) else [who]
	var n10 := func(kinds: Array) -> int:
		var t := 0
		for k in kinds:
			t += (at10.get(k, []) as Array).size()
		return t
	var shops_n: int = n10.call([SHOPS])
	var works_n: int = n10.call([WORKS])
	var farm_n: int = n10.call(FARM)
	var quarry_n: int = n10.call(QUARRY)
	var night := 0
	for k in [SHOPS, CHAPEL] + QUARRY:
		night += (at3.get(k, []) as Array).size()
	# (The farm and its fields are worked from the town, not from the city 60 squares off: before
	# the job was the town's own, every Farmhand of the region with no farm near came here.)
	var farm_far := 0
	var reach0 := int((_data("jobs.json") as Dictionary).get("reach", 6))
	for k in FARM:
		for who in at10.get(k, []):
			var h: Vector2i = People.describe(who)["home"]
			var near := false
			for c: Vector2i in _cells_of(FARM):
				near = near or maxi(absi(c.x - h.x), absi(c.y - h.y)) <= reach0
			if not near:
				farm_far += 1
	_verdict("D2 the day", shops_n > 0 and works_n > 0 and farm_n > 0 and quarry_n > 0 and night == 0 and farm_far == 0,
		"at 10:00: %d at the shops, %d at the works, %d at the farm and fields (%d of them living beyond reach), %d at the quarry; at 03:00 %d at the shops, the chapel or the quarry" % [shops_n, works_n, farm_n, farm_far, quarry_n, night])

	# D3: the quarry's people.
	var jobs_text: Array = (_data("jobs.json") as Dictionary).get("jobs", [])
	var reach := int((_data("jobs.json") as Dictionary).get("reach", 6))
	var quarry_job := {}
	for j: Dictionary in jobs_text:
		if bool(j.get("only_near", false)) and Array(j.get("at", [])).any(func(k): return QUARRY.has(k)):
			quarry_job = j
	var qcells := _cells_of(QUARRY)
	var men := 0
	var far_men: Array = []
	var in_pit := 0
	for who in all:
		var d := People.describe(who)
		if quarry_job.is_empty() or d["job"] != str(quarry_job["name"]):
			continue
		men += 1
		var near := false
		for c: Vector2i in qcells:
			near = near or maxi(absi(c.x - d["home"].x), absi(c.y - d["home"].y)) <= reach
		if not near and far_men.size() < 40:
			far_men.append(d["home"])
		if PIT.has(_kind(People.place(who, 10.0))):
			in_pit += 1
	_verdict("D3 quarry", not quarry_job.is_empty() and men >= 5 and far_men.is_empty() and in_pit > 0 and in_pit < men,
		"job %s: %d hold it, %d living beyond %d squares of a quarry block%s; at 10:00 %d in the pit (the bench and the crane), %d at the gate, the yard or the crusher" % [quarry_job.get("name", "(none marked only_near at the quarry)"), men, far_men.size(), reach, (" (homes " + str(far_men.slice(0, 3)) + ")") if not far_men.is_empty() else "", in_pit, men - in_pit])

	# D4: the evening.
	var evenings_text: Array = (_data("evenings.json") as Dictionary).get("evenings", [])
	var pub_names: Array = []
	var chapel_name := ""
	for e: Dictionary in evenings_text:
		if Array(e.get("at", [])).has(PUB):
			pub_names.append(str(e["name"]))
		if Array(e.get("at", [])).has(CHAPEL):
			chapel_name = str(e["name"])
	var bar_jobs: Array = []
	for j: Dictionary in jobs_text:
		if Array(j.get("at", [])).has(PUB):
			bar_jobs.append(str(j["name"]))
	var pub_folk: Array = at20.get(PUB, [])
	var odd: Array = []
	for who in pub_folk:
		var d := People.describe(who)
		if not pub_names.has(d["evening"]) and not bar_jobs.has(d["job"]):
			odd.append("%s (%s, %s)" % [d["name"], d["job"], d["evening"]])
	var chapel_folk: Array = at19.get(CHAPEL, [])
	var chapel_far := 0
	var ccells := _cells_of([CHAPEL])
	for who in chapel_folk:
		var h: Vector2i = People.describe(who)["home"]
		if ccells.is_empty() or maxi(absi(ccells[0].x - h.x), absi(ccells[0].y - h.y)) > reach:
			chapel_far += 1
	_verdict("D4 evening", pub_folk.size() >= 5 and odd.is_empty() and chapel_name != "" and chapel_folk.size() > 0 and chapel_far == 0,
		"at 20:00, %d at the pub (%d neither drinkers there nor its staff %s); at 19:00, %d at the chapel (%s), %d of them living beyond reach" % [pub_folk.size(), odd.size(), odd.slice(0, 3), chapel_folk.size(), chapel_name if chapel_name != "" else "no pastime at the chapel", chapel_far])

	# D5: the streets, through the game's own street filler, the player at the cross.
	me.position = city.ground(CROSS + Vector3(0, 0, 6)) + Vector3.UP * 1.0
	city.refresh()
	for t in 240:
		await get_tree().physics_frame
	Rules.set_value("base:pedestrians", 60)
	var seen := {}
	for hour in [20.0, 10.0]:
		for fill in 3:
			for w in ambient.walkers:
				if is_instance_valid(w["node"]):
					w["node"].queue_free()
			ambient.walkers.clear()
			people.out.clear()
			await get_tree().physics_frame
			ambient._settling = 6
			for t in 300:
				Rules.set_value("base:time_of_day", hour)
				await get_tree().physics_frame
				if t > 60 and ambient.walkers.size() >= 40:
					break
			var by_body := {}
			for who in people.out:
				by_body[people.out[who]] = who
			for w in ambient.walkers:
				var c: Vector2i = city.cell_of(w["from"])
				var k := _kind(c)
				var key := "%s %02d" % [k.trim_prefix("base:"), int(hour)]
				if not seen.has(key):
					seen[key] = [0, 0, 0]
				seen[key][0] += 1
				var who := int(by_body.get(w["node"], 0))
				if who > 0:
					seen[key][1] += 1
					if People.place(who, hour) == c:
						seen[key][2] += 1
	var lines: Array = []
	for key in seen:
		lines.append("%s: %d put, %d residents, %d at their place" % [key, seen[key][0], seen[key][1], seen[key][2]])
	lines.sort()
	print("TOWNDAY streets: " + "; ".join(lines))
	var ok5 := true
	var miss: Array = []
	for key in ["stanehollow_pub 20", "stanehollow_shops 10", "stanehollow_works 10"]:
		var v: Array = seen.get(key, [0, 0, 0])
		if v[0] == 0 or v[1] < v[0] or v[2] == 0:
			ok5 = false
			miss.append(key)
	_verdict("D5 streets", ok5,
		"the pub's pavements at 20:00, the shops' and the works' at 10:00: every walker put there a resident and some at their own place (%s)" % ("all three" if miss.is_empty() else "short: " + ", ".join(miss)))

	print("TOWNDAY: %s (%d verdicts, %d failed)" % ["PASS" if failed == 0 else "FAIL", said, failed])
	await _hush()
	# Item 781 (run 2, Codex row 319): with --townday-probe the take quits with a WAV playing for
	# certain (through the pause too), whichever sounds the day left, so the quit's hush always has
	# a live playback to stop: the checks (tools/sweep.json, town_day_movie and _bare) require one.
	if OS.get_cmdline_user_args().has("--townday-probe"):
		var probe := AudioStreamPlayer3D.new()     # positional, as the quarry's and the metro's are
		probe.name = "TowndayProbe"
		probe.process_mode = Node.PROCESS_MODE_ALWAYS     # sounds through town_day's pause
		probe.stream = load("res://mods/base/sounds/quarry_belt.wav")     # loops (its .import)
		probe.volume_db = -20.0
		probe.bus = &"Ambience"     # the bus the quarry's, the mill's and the metro's sounds are on
		main.add_child(probe)
		var cam := get_viewport().get_camera_3d()
		if cam != null:
			probe.global_position = cam.global_position
		probe.play()
		await get_tree().create_timer(0.2, true).timeout
		print("TOWNDAY probe: %s sounding before the quit" % ("a WAV" if probe.playing and probe.has_stream_playback() else "NOTHING"))
	main.quit_quietly(0 if failed == 0 else 1)      # (item 781: the game's own quit, which hushes the metro and every player too)


## The quarry's drives (core/blocks/quarry_drive.gd) are at work when the day ends at 20:00 or
## so, and a game quit in the frame their crusher, belt and winch play leaves those playbacks
## with the audio server: "ERROR: 3 resources still in use at exit" (item 393). So: the tree
## paused (no drive starts them again), a moment, then main.quit_quietly stops every player and
## gives the server time to let go (item 781). `--townday-break=loud` skips the pause.
func _hush() -> void:
	if OS.get_cmdline_user_args().has("--townday-break=loud"):
		return
	get_tree().paused = true
	# (Item 781, run 2: the players are no longer stopped here. The pause holds them, playbacks and
	# all, and main.quit_quietly stops every one: so its cleanup is what the check tests, with the
	# pause and without it, and its made fault, --quit-hush-break, leaves the quarry's to leak.)
	await get_tree().create_timer(0.3, true).timeout
