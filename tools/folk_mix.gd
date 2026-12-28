extends Node
## Development tool: who people are follows the place (item 571; walaby, 2026-12-16: "we're more
## likely to see racial diversity in the city than the countryside", and for a town "About 1 in 10").
##     -- --host --folkmix --map=base:region --port=N      (needs no window; about three minutes)
##     ... --folkmix-break=same   Oxgate is given the capital's data (no looks, no names of its own,
##                                as before item 571): the Oxgate verdicts must FAIL
## Uses the game's own bubble: real walkers live within the far crowd's WALK_FROM (110 m) of a player.
## The player is stood in the capital's downtown, then in Oxgate, at a few places in each, and every
## walker the street puts on inside that bubble in that district is tallied: the skin it was drawn
## with (core/npc.gd skin_color) and, for a resident, their family name. The far crowd's people in the
## district (core/far_crowd.gd census, its skins) are tallied too. What each is held to is read here
## from the files' text (mods/base/npcs/pedestrian.json, mods/base/districts/), never asked of the game:
## a district's "settlers" "people" "looks" "skin" (weights) for all but its "incomers" share, who
## draw from the pedestrian's own list evenly, as does a district with no looks (the capital).
## Verdicts (each a total variation distance between the tally and the data, within MARGIN):
##   M1 capital walkers   M2 capital far crowd   M3 capital names (in people/names.json, none of Oxgate's)
##   M4 Oxgate walkers    M5 Oxgate far crowd    M6 Oxgate names (the town's own: 1 - incomers, within NAME_MARGIN)
## Ends with FOLKMIX: PASS or FOLKMIX: FAIL.

const People := preload("res://core/people.gd")
const TOWN := "base:farm_town"
const CAPITAL := "base:downtown"
const MARGIN := 0.15          # the tally's distance from the data, at most (a break moves Oxgate's about 0.45)
const FAR_MARGIN := 0.2       # the far crowd's (fewer of them inside one district)
const NAME_MARGIN := 0.12
const LEAST := 40             # people tallied, at the least, for a verdict to be judged
const SPOTS := 5              # places stood at in each district
const STAY := 14.0            # seconds at each

var main: Node
var failed := 0


func _verdict(name: String, ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("FOLKMIX %s: %s. %s" % [name, "ok" if ok else "FAIL", what])


func _read(rel: String) -> Dictionary:
	var got: Variant = JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join(rel)))
	return got if got is Dictionary else {}


static func _hex(c: Variant) -> String:
	return Color.from_string(str(c), Color.BLACK).to_html(false)


## tone -> share the data gives a district's people.
func _expected(own: Dictionary, wider: Array) -> Dictionary:
	var out := {}
	var looks: Variant = own.get("looks", {}).get("skin", {}) if own.get("looks") is Dictionary else {}
	var inc := clampf(float(own.get("incomers", 0.0)), 0.0, 1.0)
	var weights := {}
	if looks is Dictionary:
		weights = looks
	elif looks is Array:
		for c in looks:
			weights[c] = 1
	var total := 0.0
	for c in weights:
		total += float(weights[c])
	if total <= 0.0:
		inc = 1.0
	for c in wider:
		out[_hex(c)] = float(out.get(_hex(c), 0.0)) + inc / wider.size()
	for c in weights:
		out[_hex(c)] = float(out.get(_hex(c), 0.0)) + (1.0 - inc) * float(weights[c]) / total
	return out


static func _distance(tally: Dictionary, want: Dictionary) -> float:
	var n := 0
	for k in tally:
		n += int(tally[k])
	var d := 0.0
	var keys := {}
	keys.merge(tally)
	keys.merge(want)
	for k in keys:
		d += absf((float(tally.get(k, 0)) / maxf(1.0, n)) - float(want.get(k, 0.0)))
	return d * 0.5


static func _count(tally: Dictionary) -> int:
	var n := 0
	for k in tally:
		n += int(tally[k])
	return n


static func _shares(tally: Dictionary) -> String:
	var n := maxf(1.0, _count(tally))
	var keys: Array = tally.keys()
	keys.sort()
	return ", ".join(keys.map(func(k): return "%s %.2f" % [k, float(tally[k]) / n]))


## Stand at a few places in `district`, tally the walkers put on there and the far crowd's.
func _visit(district: String, me: Node3D) -> Dictionary:
	var city: Node = main.city
	var squares: Array = []
	for k: Vector2i in city.cells:
		if str(city.districts.of_square(k)) == district:
			squares.append(k)
	squares.sort_custom(func(a: Vector2i, b: Vector2i): return a.x < b.x or (a.x == b.x and a.y < b.y))
	var ambient: Node = Hooks.get_node("base_ambient")
	var far: Node = main.far_crowd
	var seen := {}
	var skins := {}
	var names := []
	var far_skins := {}
	var far_seen := {}
	var mismatched := 0
	for s in SPOTS:
		if squares.is_empty():
			break
		var k: Vector2i = squares[int(float(s) / SPOTS * squares.size())]
		var at: Vector3 = city.origin(k) + Vector3(float(city.cell_size) * 0.5, 0.0, 0.0)
		me.global_position = city.ground(Vector3(at.x, 0.3, at.z))
		# (the walkers of the last place are gone from here: the street puts on new ones)
		for w in ambient.walkers.duplicate():
			if is_instance_valid(w["node"]):
				w["node"].queue_free()
		ambient.walkers.clear()
		var wait := 0.0
		while not city.ground_ready(at) and wait < 40.0:      # (a far jump: the place is built first)
			await get_tree().create_timer(0.5).timeout
			wait += 0.5
			me.global_position = city.ground(Vector3(at.x, 0.3, at.z))
		var t := 0.0
		var here := {}
		while t < STAY:
			await get_tree().create_timer(0.25).timeout
			t += 0.25
			me.global_position = city.ground(Vector3(at.x, 0.3, at.z))
			for w in ambient.walkers:
				var node: Node = w["node"]
				if not is_instance_valid(node) or seen.has(node.get_instance_id()):
					continue
				seen[node.get_instance_id()] = true
				var p: Vector3 = node.global_position
				var their := str(city.districts.at(p))
				here[their] = int(here.get(their, 0)) + 1
				if Vector2(p.x - at.x, p.z - at.z).length() > far.WALK_FROM or their != district:
					continue
				var tone := (node.get("skin_color") as Color).to_html(false)
				skins[tone] = int(skins.get(tone, 0)) + 1
				if int(w.get("who", 0)) > 0:
					names.append(str(People.describe(int(w["who"]))["last"]))
					var born := str(People.looks_for(int(w["who"]), district).get("skin", ""))
					if born != "" and _hex(born) != tone and mismatched < 6:
						mismatched += 1
						var dd := People.describe(int(w["who"]))
						print("FOLKMIX not as born: %d, %s of %s (incomer %s), drawn %s, born %s, its spawn data's colours %s" % [int(w["who"]), dd.get("name"), dd.get("district", "-"), dd.get("incomer", false), tone, born, node.get_meta("folk_colors", "?")])
		print("FOLKMIX at %s in %s (built after %.1f s): walkers put on by district %s; wanted %s, crowd %s, loops within 110 m %d, on foot %d" % [k, district, wait, here,
				ambient.stats.get("people_wanted"), ambient.stats.get("crowd"), city.pavement_loops().filter(func(l): return Vector2(l[0].x - at.x, l[0].z - at.z).length() < 110.0).size(), ambient.walkers.size()])
		# The far crowd round this place, from the shared clock.
		for l: String in far.census(at, main.radio.now(), [at])["lines"]:
			var parts := l.split(" ")
			if parts[0] != "p" or parts.size() < 6 or far_seen.has(parts[1] + " " + parts[2]):
				continue
			far_seen[parts[1] + " " + parts[2]] = true
			var p := Vector3(float(parts[4]), 0.0, float(parts[5]))
			if str(city.districts.at(p)) != district:
				continue
			var tone := _hex(far._skins[int(parts[3])])
			far_skins[tone] = int(far_skins.get(tone, 0)) + 1
	return {"skins": skins, "names": names, "far": far_skins, "squares": squares.size()}


func run(m: Node) -> void:
	main = m
	var args := Array(OS.get_cmdline_user_args())
	get_tree().create_timer(330.0).timeout.connect(func():
		print("FOLKMIX: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var people: Node = Hooks.get_node("base_people")
	people._census()
	if args.has("--folkmix-break=same"):
		# Oxgate given the capital's data: no looks and no names of its own (the dictionaries the game
		# reads, People's and the far crowd's, are the same ones).
		for key in ["looks", "incomers", "first", "last"]:
			(People.settled.get(TOWN, {}) as Dictionary).erase(key)
			(main.far_crowd._settled_of.get(TOWN, {}) as Dictionary).erase(key)
		People._known = {}
	var wider: Array = _read("npcs/pedestrian.json").get("looks", {}).get("skin", [])
	var town_file: Dictionary = _read("districts/farm_town.json")
	var town_own: Dictionary = town_file.get("settlers", {}).get("people", {})
	var capital_own: Dictionary = _read("districts/downtown.json").get("settlers", {}).get("people", {})
	var global_last: Array = _read("people/names.json").get("last", [])
	var me: Node3D = main.local_player()
	me.set_physics_process(false)

	var cap := await _visit(CAPITAL, me)
	var want := _expected(capital_own, wider)
	var d := _distance(cap["skins"], want)
	_verdict("M1 capital walkers", _count(cap["skins"]) >= LEAST and d <= MARGIN,
		"%d tallied in %d squares, %.2f from the data (at most %.2f): %s" % [_count(cap["skins"]), cap["squares"], d, MARGIN, _shares(cap["skins"])])
	d = _distance(cap["far"], want)
	_verdict("M2 capital far crowd", _count(cap["far"]) >= LEAST and d <= FAR_MARGIN,
		"%d tallied, %.2f from the data (at most %.2f): %s" % [_count(cap["far"]), d, FAR_MARGIN, _shares(cap["far"])])
	var in_global := 0
	var in_town := 0
	for n in cap["names"]:
		in_global += 1 if global_last.has(n) else 0
		in_town += 1 if (town_own.get("last", []) as Array).has(n) else 0
	_verdict("M3 capital names", cap["names"].size() >= LEAST / 2 and in_town == 0 and in_global >= cap["names"].size() * 0.95,
		"%d residents named, %d from people/names.json, %d from Oxgate's own" % [cap["names"].size(), in_global, in_town])

	var town := await _visit(TOWN, me)
	want = _expected(town_own, wider)
	d = _distance(town["skins"], want)
	_verdict("M4 Oxgate walkers", _count(town["skins"]) >= LEAST and d <= MARGIN,
		"%d tallied in %d squares, %.2f from the data (at most %.2f): %s; the data: %s" % [_count(town["skins"]), town["squares"], d, MARGIN, _shares(town["skins"]), _shares(want)])
	# (Oxgate's blocks have no pavement ring, so the far crowd draws nobody on them: what it would
	# give a far person there is asked of the far crowd's own choice instead, 300 on each square.)
	var far_town: Dictionary = (town["far"] as Dictionary).duplicate()
	if _count(far_town) < LEAST:
		far_town = {}
		for k: Vector2i in main.city.cells:
			if str(main.city.districts.of_square(k)) == TOWN:
				for i in 300:
					var tone := _hex(main.far_crowd._skins[main.far_crowd._tone_of(k, (k.x * 4099 + k.y) * 131 + i, main.far_crowd._h(k.x * 4099 + k.y, i, 10))])
					far_town[tone] = int(far_town.get(tone, 0)) + 1
	d = _distance(far_town, want)
	_verdict("M5 Oxgate far crowd", _count(far_town) >= LEAST and d <= FAR_MARGIN,
		"%d tallied (%d drawn in the town; else the far crowd's choice for its squares), %.2f from the data (at most %.2f): %s" % [_count(far_town), _count(town["far"]), d, FAR_MARGIN, _shares(far_town)])
	var own_names := 0
	for n in town["names"]:
		own_names += 1 if (town_own.get("last", []) as Array).has(n) else 0
	var share := float(own_names) / maxf(1.0, town["names"].size())
	var settled := 1.0 - clampf(float(town_own.get("incomers", 0.0)), 0.0, 1.0)
	_verdict("M6 Oxgate names", town["names"].size() >= LEAST / 2 and absf(share - settled) <= NAME_MARGIN,
		"%d residents named, %.2f of them the town's own families (the data: %.2f, within %.2f)" % [town["names"].size(), share, settled, NAME_MARGIN])
	print("FOLKMIX: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0)
